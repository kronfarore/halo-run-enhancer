r"""Live player position from a running MCC -- read-only, for finding where a level
really puts the player (debug; Options -> Interface -> Debug mode, then the
POSITION button).

Why: a level's own data says where it MEANS to start a player, not where they end up.
Kikowani Station starts you ~240 units from its Player Starting Location
(odst_poswatch.py proved it), and Mombasa Streets' level-select entries teleport the
player by script -- the enhancer markers there sit at Firefight's insertion points 7
and 8, which campaign never uses. The coordinates read here are where the next
markers go.

No pointer chain, no per-game offsets: the hunt is the move / stand-still narrowing
sprint_toolkit/odst_poswatch.py used (and the F7 / F8 hotkeys of h2_memscan.py), so
it works in every game without knowing anything about its memory layout.

  F8  after WALKING (the first F8: keep walking until the second beep -- it reads
      every region twice, 60 ms apart, and keeps the position-like float triples that
      changed in between)
  F7  while STANDING STILL (reads twice, half a second apart; keeps what did not move)
  F9  record the position (the median of the survivors) -- to reports/live_positions.jsonl
  F10 start over

Two or three F8 / F7 rounds leave only things that track the player (its position,
the camera, its nodes), all within about a unit of each other. Survivors persist
across a level reload only if the game puts the biped at the same address: when a
step leaves nothing, the next F8 scans afresh.

Never writes to the game.
"""
import ctypes
import ctypes.wintypes as w
import json
import math
import os
import subprocess
import threading
import time

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
STILL_ACTIVE = 259                  # GetExitCodeProcess: the process has not ended
MEM_COMMIT = 0x1000
PAGE_RW = (0x04, 0x40)              # PAGE_READWRITE, PAGE_EXECUTE_READWRITE

# A campaign level spans a few hundred world units; anything beyond this is not a
# position. A position has at least two substantial components: triples like
# (0, 0, 2.2) are velocities and up vectors, which also change while you walk.
LIMIT = 3000.0
AXIS_MIN, MIN_AXES = 1.0, 2
# The first (scanning) F8: a triple must move between the two reads, but not jump.
SCAN_GAP = 0.06                     # seconds between the two reads of a batch
SCAN_MOVE = (0.002, 3.0)
BATCH = 96 << 20                    # bytes read per batch (twice), keeps memory flat
REGION_CAP = 64 << 20               # bigger regions are reservations, not the heap
MOVED_EPS = 0.05                    # a later F8: moved at least this far since last step
STILL_EPS = 0.02                    # F7: moved at most this much during the half second
STILL_GAP = 0.5
MAX_CANDIDATES = 400000

k32 = ctypes.WinDLL('kernel32', use_last_error=True)


class _MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_ulonglong), ('AllocationBase', ctypes.c_ulonglong),
                ('AllocationProtect', w.DWORD), ('__a1', w.DWORD),
                ('RegionSize', ctypes.c_ulonglong), ('State', w.DWORD),
                ('Protect', w.DWORD), ('Type', w.DWORD), ('__a2', w.DWORD)]


def find_pid(name='MCC-Win64-Shipping.exe'):
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ' + name, '/FO', 'CSV',
                              '/NH'], capture_output=True, text=True,
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout
    except OSError:
        return None
    for line in out.splitlines():
        if name.lower() in line.lower():
            try:
                return int(line.split('","')[1].strip('"'))
            except (IndexError, ValueError):
                pass
    return None


def _read(h, addr, size):
    buf = ctypes.create_string_buffer(size)
    got = ctypes.c_size_t(0)
    if not k32.ReadProcessMemory(h, ctypes.c_void_p(addr), buf, size, ctypes.byref(got)):
        return None
    return buf.raw[:got.value]


def _regions(h):
    out, addr, mbi = [], 0, _MBI()
    while addr < 0x7FFFFFFFFFFF:
        if not k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi),
                                  ctypes.sizeof(mbi)):
            break
        size = int(mbi.RegionSize)
        if mbi.State == MEM_COMMIT and mbi.Protect in PAGE_RW and 0 < size <= REGION_CAP:
            out.append((int(mbi.BaseAddress), size))
        addr = int(mbi.BaseAddress) + max(size, 0x1000)
    return out


def _plausible(t):
    for v in t:
        if v != v or abs(v) > LIMIT:
            return False
    return sum(1 for v in t if abs(v) >= AXIS_MIN) >= MIN_AXES


def _beep(freq, ms):
    try:
        import winsound
        winsound.Beep(int(freq), int(ms))
    except Exception:
        pass


class PositionHunt:
    """The hunt's state. Every public method is safe to call from a worker thread
    and touches no Qt; `status` is a one-line summary for the dialog to show."""

    def __init__(self):
        self.h = None
        self.addrs = []             # candidate addresses
        self.vals = {}              # address -> (x, y, z) at the last step
        self.steps = 0
        self.status = 'Not started: walk in the game and press F8.'
        self.lock = threading.Lock()

    # ---- process ----
    def _alive(self):
        """True while the process behind the handle runs. A handle outlives its process: every
        read through it fails then, which looked like "0 candidates" (review U8, P3)."""
        code = w.DWORD(0)
        return bool(self.h and k32.GetExitCodeProcess(self.h, ctypes.byref(code))
                    and code.value == STILL_ACTIVE)

    def _lost(self):
        """MCC ended: drop the handle and every candidate -- they belong to a process that is
        gone (a restarted MCC is another process, with its memory somewhere else). The
        caller holds the lock."""
        self.close()
        self.addrs, self.vals, self.steps = [], {}, 0
        self.status = ('MCC is gone (closed or restarted). Start the level again, then walk '
                       'and press F8.')

    def attach(self):
        if self.h:
            if self._alive():
                return True
            with self.lock:
                self._lost()
        pid = find_pid()
        if not pid:
            if not self.status.startswith('MCC is gone'):
                self.status = 'MCC is not running.'
            return False
        h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
        if not h:
            self.status = ('Could not open MCC for reading -- start the enhancer as '
                           'administrator.')
            return False
        self.h = h
        return True

    def close(self):
        if self.h:
            k32.CloseHandle(self.h)
        self.h = None

    def reset(self):
        with self.lock:
            # the handle too: after MCC was restarted the old one is dead, and starting
            # over is what the dialog tells the user to do then
            self.close()
            self.addrs, self.vals, self.steps = [], {}, 0
            self.status = 'Started over: walk and press F8.'

    # ---- reads ----
    def _read_many(self, addrs, n=3, page=0x10000):
        """{address: n floats} with one read per 64 KB page -- where that page can be read.

        A region does not begin or end on a 64 KB boundary, and ReadProcessMemory fails as a
        whole when any byte of the range is not readable: the read of a region's LAST 64 KB
        page (+ 64 bytes) runs past its end, and the page a region BEGINS in starts before
        it. Every candidate there, found by the scan's exact-size reads, was dropped at the
        next step as "no longer tracking" (review U8, P2). Such a page is now read in its 4 KB
        pieces, and a value no piece gives whole (it crosses into the next piece, or its
        piece is not readable) is read alone, 4 * n bytes."""
        import struct
        out, cache, small, fmt, size = {}, {}, {}, '<%df' % n, 4 * n
        for a in sorted(addrs):
            base = a & ~(page - 1)
            blob = cache.get(base)
            if blob is None:
                if len(cache) > 256:
                    cache.clear()
                    small.clear()
                blob = _read(self.h, base, page + 64) or b''
                cache[base] = blob
            off = a - base
            if off + size <= len(blob):
                out[a] = struct.unpack_from(fmt, blob, off)
                continue
            sb = a & ~0xFFF                         # the 64 KB read failed: 4 KB at a time
            piece = small.get(sb)
            if piece is None:
                piece = _read(self.h, sb, 0x1000) or b''
                small[sb] = piece
            if a - sb + size <= len(piece):
                out[a] = struct.unpack_from(fmt, piece, a - sb)
                continue
            one = _read(self.h, a, size)            # across two pieces, or an unreadable one
            if one is not None and len(one) == size:
                out[a] = struct.unpack(fmt, one)
        return out

    def _scan_moving(self):
        """First F8: every region read twice SCAN_GAP apart while the player walks;
        keep the plausible triples that moved a little in between."""
        import numpy as np
        regions = _regions(self.h)
        found = {}
        batch, size = [], 0
        lo, hi = SCAN_MOVE

        def run(batch):
            first = [(b, _read(self.h, b, s)) for b, s in batch]
            time.sleep(SCAN_GAP)
            for (b, s), (_b, one) in zip(batch, first):
                two = _read(self.h, b, s)
                if not one or not two:
                    continue
                n = min(len(one), len(two)) // 4 - 2
                if n <= 0:
                    continue
                f1 = np.frombuffer(one, dtype='<f4', count=n + 2)
                f2 = np.frombuffer(two, dtype='<f4', count=n + 2)
                with np.errstate(all='ignore'):
                    x2, y2, z2 = f2[0:n], f2[1:n + 1], f2[2:n + 2]
                    ok = np.isfinite(x2) & np.isfinite(y2) & np.isfinite(z2)
                    big = ((np.abs(x2) >= AXIS_MIN).astype(np.int8)
                           + (np.abs(y2) >= AXIS_MIN) + (np.abs(z2) >= AXIS_MIN))
                    ok &= (np.abs(x2) <= LIMIT) & (np.abs(y2) <= LIMIT) & (np.abs(z2) <= LIMIT)
                    ok &= big >= MIN_AXES
                    d2 = ((f2[0:n].astype(np.float64) - f1[0:n]) ** 2
                          + (f2[1:n + 1].astype(np.float64) - f1[1:n + 1]) ** 2
                          + (f2[2:n + 2].astype(np.float64) - f1[2:n + 2]) ** 2)
                    ok &= (d2 >= lo * lo) & (d2 <= hi * hi)
                # EVERY window is kept: the one-per-run collapse of odst_poswatch.py
                # kept the window a float BEFORE the position ((0, x, y) passes too),
                # so its answer read shifted. _estimate picks the right one.
                for i in np.flatnonzero(ok):
                    i = int(i)
                    found[b + 4 * i] = (float(x2[i]), float(y2[i]), float(z2[i]))
                    if len(found) >= MAX_CANDIDATES:
                        return
        for b, s in regions:
            batch.append((b, s))
            size += s
            if size >= BATCH:
                run(batch)
                batch, size = [], 0
                if len(found) >= MAX_CANDIDATES:
                    break
        if batch and len(found) < MAX_CANDIDATES:
            run(batch)
        return found

    # ---- steps ----
    def moved(self):
        """F8. The first one scans (keep walking until the second beep)."""
        if not self.attach():
            return
        with self.lock:
            if not self.addrs:
                self.status = 'Scanning -- keep walking until the second beep...'
                _beep(880, 120)
                found = self._scan_moving()
                _beep(1320, 220)
                self.addrs = sorted(found)
                self.vals = found
                self.steps = 1
                self.status = ('%d moving candidate(s). Stand still and press F7.'
                               % len(self.addrs))
                return
            cur = self._read_many(self.addrs)
            keep = [a for a in self.addrs
                    if a in cur and _plausible(cur[a])
                    and math.dist(cur[a], self.vals.get(a, cur[a])) > MOVED_EPS]
            self._commit(keep, cur, 'moved')
            _beep(1100, 90)

    def still(self):
        """F7: read twice STILL_GAP apart, keep what held still (and is plausible)."""
        if not self.attach():
            return
        with self.lock:
            if not self.addrs:
                if not self.status.startswith('MCC is gone'):
                    self.status = 'Nothing to filter yet: walk and press F8 first.'
                return
            one = self._read_many(self.addrs)
            time.sleep(STILL_GAP)
            two = self._read_many(self.addrs)
            keep = [a for a in self.addrs
                    if a in one and a in two and _plausible(two[a])
                    and math.dist(one[a], two[a]) <= STILL_EPS]
            self._commit(keep, two, 'still')
            _beep(700, 90)

    def _commit(self, keep, cur, step):
        before = len(self.addrs)
        self.addrs = keep
        self.vals = {a: cur[a] for a in keep}
        self.steps += 1
        if not keep:
            self.status = ('%s: %d -> 0. Nothing tracks the player any more (a level '
                           'reload moves it): walk and press F8 to scan again.'
                           % (step, before))
            return
        pos, near, n = self._estimate(self.vals)
        self.status = ('%s: %d -> %d candidate(s); %d within a unit of (%.2f, %.2f, %.2f)'
                       % (step, before, len(keep), near, pos[0], pos[1], pos[2]))

    # ---- answer ----
    def _estimate(self, vals):
        """(position, how many survivors lie within 1 unit of it, total).

        Every 4-byte window of a float array survives, so (0, x, y) and (y, z, a) ride
        along with the real (x, y, z). An OBJECT's position is followed by its forward
        and up vectors (unit length) in every Halo engine, which no shifted window is:
        the survivors with that signature win, the rest only when none has it. Their
        median is the answer (the biped, its weapon and nodes are all within a unit)."""
        pts = dict(vals)
        if not pts:
            return None, 0, 0
        pick = list(pts.values())
        try:
            more = self._read_many(list(pts), n=9) if self.h and len(pts) <= 5000 else {}
        except Exception:
            more = {}

        def unit(v):
            return abs(math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) - 1.0) < 0.02
        for need in (2, 1):
            good = [pts[a] for a, f in more.items() if a in pts and len(f) == 9
                    and unit(f[3:6]) + (need == 2 and unit(f[6:9])) >= need]
            if good:
                pick = good
                break
        med = tuple(sorted(p[i] for p in pick)[len(pick) // 2] for i in range(3))
        near = sum(1 for p in pts.values() if math.dist(p, med) <= 1.0)
        return med, near, len(pts)

    def current(self):
        """(position, near, total) right now, or (None, 0, 0). Cheap when converged."""
        if not self.h or not self.addrs or len(self.addrs) > 5000:
            return None, 0, len(self.addrs)
        with self.lock:
            cur = self._read_many(self.addrs)
            if not cur and not self._alive():
                self._lost()                    # nothing can be read: MCC has ended
                return None, 0, 0
        vals = {a: v for a, v in cur.items() if _plausible(v)}
        return self._estimate(vals)


def record(path, entry):
    """Append one measured position (the run's live-tools convention: value plus the
    condition it was read under) to a .jsonl file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')
