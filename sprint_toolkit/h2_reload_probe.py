r"""Halo 2 live probe: MEASURE a held weapon's reload -- the magazine and the first-person animation, tick by tick
(the Scattershot, C5 2026-12-17: 'measure how Halo 2's Shotgun reloads shell by shell BEFORE building the FP reload';
Halo 1's lesson, h1_fp_state_probe / memory h1-shell-reload-mechanism).

READ-ONLY (h2_memscan's attach; runs from Claude's shell while the user plays). The player's unit is resolved the way
h2_memscan.resolve_unit does; its CHILD objects (+0x10 first child, +0xC next sibling: the held and stowed weapons) are
the weapons. The first-person record is found as Halo 1's was: every place in the game-state heap (RW regions within
+-512 MB of the object heap) that holds a weapon's datum.

    log      learn noise for --noise s (stand still, do not fire), then poll every ~2 ms: every 16-bit word that
             changes in each weapon object (+0 .. --size) and in each datum hit's window (-0x80 .. +0x180), as
             (t, where, offset, old, new) -> out/h2_reload_probe.raw.jsonl (large, git-ignored); --seconds or Ctrl-C
    analyse  from the last run: every word whose values stay small integers (0..4095) and step more than twice --
             a magazine count, a state, an animation index or frame -- as a time line; --where / --off filter;
             the summary appended to reports/h2_reload_probe.jsonl (the measured values, with --note)

    python sprint_toolkit\h2_reload_probe.py log --seconds 90 --note "stock shotgun: empty reload, then 4 shots + reload"
    python sprint_toolkit\h2_reload_probe.py analyse
"""
import argparse
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_memscan as M  # noqa: E402

LOG = os.path.join(HERE, 'out', 'h2_reload_probe.raw.jsonl')
SUMMARY = os.path.join(HERE, 'reports', 'h2_reload_probe.jsonl')
COND = 'Halo 2 MCC live, 16-bit words of the player weapons + their datum hits (h2_reload_probe)'


class Game:
    def __init__(self):
        pid = M.find_pid()
        if not pid:
            raise SystemExit('MCC-Win64-Shipping.exe is not running')
        self.h = M.k32.OpenProcess(M.PROCESS_QUERY_INFORMATION | M.PROCESS_VM_READ, False, pid)
        self.base, _ = M.module_base(pid, 'halo2.dll')
        if not (self.h and self.base):
            raise SystemExit('attach failed')

    def rd(self, a, n):
        return M.read(self.h, a, n) or b''

    def q(self, a):
        b = self.rd(a, 8)
        return struct.unpack('<Q', b)[0] if len(b) == 8 else 0

    def u32(self, a):
        b = self.rd(a, 4)
        return struct.unpack('<I', b)[0] if len(b) == 4 else 0xFFFFFFFF

    def heap(self):
        return (self.q(self.base + 0x18B7360) + 0x57) & ~0xF

    def obj(self, datum):
        if datum in (0, 0xFFFFFFFF):
            return 0
        tbl = self.q(self.base + 0x18B7398)
        raw = self.rd(tbl + self.q(tbl + 0x48) + (datum & 0xFFFF) * 12, 12)
        if len(raw) < 12:
            return 0
        salt, = struct.unpack_from('<H', raw, 0)
        off, = struct.unpack_from('<i', raw, 8)
        return self.heap() + off if off > 0 and salt == datum >> 16 else 0

    def unit(self):
        players = self.q(self.base + 0xE80A28)
        if not players:
            raise SystemExit('no players array -- load a level first')
        return self.u32(players + self.q(players + 0x48) + 0x2C)

    def children(self, datum):
        out, c = [], self.u32(self.obj(datum) + 0x10)
        while c != 0xFFFFFFFF and len(out) < 16:
            o = self.obj(c)
            if not o:
                break
            out.append((c, o, self.u32(o)))
            c = self.u32(o + 0xC)
        return out

    def find(self, datum, around, span=512 << 20):
        want = struct.pack('<I', datum)
        hits = []
        for a, size in M.all_regions(self.h, cap=(4 << 30), lo=max(0, around - span), hi=around + span):
            d = self.rd(a, size)
            k = d.find(want)
            while k >= 0:
                if k % 4 == 0:
                    hits.append(a + k)
                k = d.find(want, k + 1)
        return hits


def log(a):
    g = Game()
    u = g.unit()
    kids = g.children(u)
    print('unit %08X at 0x%X; children: %s' % (u, g.obj(u), ', '.join('%08X (tag %08X)' % (d, t) for d, _o, t in kids)))
    windows = []                     # (where, address, size)
    for d, o, t in kids:
        windows.append(('obj %08X tag %08X' % (d, t), o, a.size))
        for hit in g.find(d, g.heap()):
            if o <= hit < o + a.size or g.obj(u) <= hit < g.obj(u) + 0x800:
                continue             # the object's own self-reference / the unit's weapon slots
            windows.append(('hit %08X @0x%X' % (d, hit), hit - 0x80, 0x200))
    print('%d windows (%d datum hits)' % (len(windows), len(windows) - len(kids)))
    prev = [g.rd(addr, n) for _w, addr, n in windows]
    skip = [set() for _ in windows]
    print('learning noise for %.0f s -- stand still, do not fire or reload' % a.noise, flush=True)
    t1 = time.perf_counter()
    while time.perf_counter() - t1 < a.noise:
        for i, (_w, addr, n) in enumerate(windows):
            cur = g.rd(addr, n)
            if len(cur) == len(prev[i]):
                skip[i] |= {k for k in range(0, n - 1, 2) if cur[k:k + 2] != prev[i][k:k + 2]}
                prev[i] = cur
        time.sleep(0.002)
    print('noise: %d words skipped -- GO (fire, reload)' % sum(len(s) for s in skip), flush=True)
    run = int(time.time())
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    n_ch = 0
    t0 = time.perf_counter()
    with open(LOG, 'a', encoding='utf-8') as fh:
        fh.write(json.dumps({'run': run, 'start': time.strftime('%Y-%m-%d %H:%M:%S'), 'note': a.note,
                             'windows': [[w, '0x%X' % addr, n] for w, addr, n in windows], 'condition': COND}) + '\n')
        try:
            while a.seconds is None or time.perf_counter() - t0 < a.seconds:
                t = round(time.perf_counter() - t0, 4)
                for i, (w, addr, n) in enumerate(windows):
                    cur = g.rd(addr, n)
                    if len(cur) != len(prev[i]) or cur == prev[i]:
                        continue
                    for k in range(0, n - 1, 2):
                        if k not in skip[i] and cur[k:k + 2] != prev[i][k:k + 2]:
                            o_, = struct.unpack_from('<h', prev[i], k)
                            n_, = struct.unpack_from('<h', cur, k)
                            fh.write(json.dumps({'run': run, 't': t, 'w': i, 'off': k, 'old': o_, 'new': n_}) + '\n')
                            n_ch += 1
                    prev[i] = cur
                fh.flush()
                time.sleep(0.002)
        except KeyboardInterrupt:
            pass
    print('%d changes logged to %s (run %d)' % (n_ch, LOG, run))


def analyse(a):
    rows = [json.loads(x) for x in open(LOG, encoding='utf-8') if x.strip()]
    run = a.run or max(r['run'] for r in rows)
    head = next(r for r in rows if r['run'] == run and 'windows' in r)
    print('run %s (%s): %s' % (run, head['start'], head['note']))
    series = {}
    for r in rows:
        if r['run'] == run and 'off' in r:
            series.setdefault((r['w'], r['off']), []).append((r['t'], r['old'], r['new']))
    out = []
    for (w, off), s in sorted(series.items()):
        if a.where is not None and w != a.where:
            continue
        if a.off is not None and off != a.off:
            continue
        vals = [s[0][1]] + [n for _t, _o, n in s]
        if len(s) < 3 or not all(0 <= v <= 4095 for v in vals):
            continue
        if len(s) > a.max_steps:
            continue
        name = head['windows'][w][0]
        line = '  '.join('%.3f:%d' % (t, n) for t, _o, n in s)
        print('[%d] %s +0x%03X  start %d  (%d steps)  %s' % (w, name, off, s[0][1], len(s), line[:a.width]))
        out.append({'w': w, 'where': name, 'off': off, 'start': s[0][1], 'steps': [[t, n] for t, _o, n in s]})
    if a.save:
        os.makedirs(os.path.dirname(SUMMARY), exist_ok=True)
        with open(SUMMARY, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps({'run': run, 'note': head['note'], 'condition': COND, 'series': out}) + '\n')
        print('saved %d series to %s' % (len(out), SUMMARY))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=('log', 'analyse'))
    ap.add_argument('--size', type=lambda s: int(s, 0), default=0x400)
    ap.add_argument('--note', default='')
    ap.add_argument('--noise', type=float, default=3.0)
    ap.add_argument('--seconds', type=float)
    ap.add_argument('--run', type=int)
    ap.add_argument('--where', type=int)
    ap.add_argument('--off', type=lambda s: int(s, 0))
    ap.add_argument('--max-steps', type=int, default=400)
    ap.add_argument('--width', type=int, default=400)
    ap.add_argument('--save', action='store_true')
    a = ap.parse_args(argv)
    (log if a.mode == 'log' else analyse)(a)


if __name__ == '__main__':
    main()
