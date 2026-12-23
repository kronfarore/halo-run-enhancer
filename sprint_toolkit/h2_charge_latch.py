r"""Halo 2: a CHARGE trigger does not charge while its weapon RELOADS (weapon flags bit 13) --
the halo2.dll twin of Halo 1's h1_charge_latch.py.

THE BUG (user, the C7 Railgun boot 3 on Outskirts, 2026-12-23): "when charging up then firing, I
can now hold charging by not releasing, skipping the reload and firing again quicker." The
Railgun (ports_h2/railgun.py) uses the Boltshot's latch-autofire charge on a 1-round magazine.
Measured live (h2_reload_probe runs 1797963455 / 1798039436): a press during the reload starts
the charge DURING the reload (weapon +0x210 state 1 while magazine +0x228 is still 1), so the
charged slug leaves the moment the gun is ready and the 0.95 s charge is skipped. Halo 2's tag
data has no flag against it.

HOW HALO 2 RUNS A TRIGGER (halo2.dll of the current MCC build, rva at image base 0x180000000;
read 2026-12-23):
  * weapon object: trigger i at +0x210 + 0xC*i (+0 state byte: 0 idle / 1 charging / 2 charged /
    ..., +2 timer word, +4 flags dword); magazine i at +0x228 + 0x10*i (+0 STATE word: 0 idle,
    non-zero while the reload runs -- 1 from the shot, 5 / 6 at its end --, +6 reserve, +8
    loaded); +0x174 / +0x175 the analog trigger now / last tick, +0x176 latched value, +0x177
    pressed state, +0x178 HELD-TICKS byte (signed: past 127 it wraps negative).
  * weapon tag: +0x12C weapon flags (all 32 bits named in this build: 30 'prevents crouching',
    31 'uses 3rd person camera'; 13 / 14 are H2EK's 'unused13!' / 'unused14!', read nowhere in the
    dll), +0x2C0 magazines count, +0x2C8 / +0x2CC the
    triggers block (element 0x40: +0 FLAGS long -- only bit 0 'autofire single action only' is
    named and read, at +0x8ED6A8 --, +6 behavior, +8 / +0xA primary / secondary barrel, +0x18
    secondary action, +0x1A primary action, +0x1C charging time), +0x2D0 / +0x2D4 barrels.
  * the weapon update +0x8EDA30 switches on the trigger state (table +0x8EF768) and, idle, on the
    behavior (table +0x8EF788). latch-autofire idle (+0x8EE78A) asks +0x8ED4A0 for the hold: a
    held trigger past `autofire time` reports AUTOFIRE on every tick, unless trigger flags 0x10
    ('autofire done') is set; the caller sets 0x10 FIRST (+0x8EE8C9) and then, secondary action
    charge, calls the gate +0x8ED360 and on yes +0x8ECEC0 (state 1, timer = charging time).
  * THE GATE +0x8ED360 ('may this trigger start charging') checks only the secondary barrel's
    state and the heat -- never the magazine. Its four callers are every charge entry: the
    autofire hold (player, +0x8EE931), the AI's digital press (+0x8EE7C4, level-triggered), a
    tap with primary action charge (+0x8EE87C) and behavior `charge` (+0x8EE9BC). Firing itself
    is refused while the magazine state is non-zero (+0x8E3E12, the barrel can-fire test).

THE PATCH (opt-in per WEAPON: weapon flags bit 13 = 8192, 'unused13!' -- a NAMED bit, so H2EK keeps
it: tool masks UNNAMED flag bits on load (a raw 3 in trigger flags exported as 1; the first build of
this patch used trigger flags bit 1 and was moved here 2026-12-23, after the live test). A port sets
it with h2_port_numbers ('flags', '', 0, 2, <the weapon flags | 8192>).) At the gate, after the stock
`movzx edx, [trigger + 0xA]`:
  weapon opted in AND magazine 0 state != 0 (reloading)  ->  REFUSE: bl = 0 (the gate answers
     no), trigger flags 0x10 cleared (the held trigger reports autofire again next tick, so the
     charge is retried every tick) and the held-ticks byte +0x178 pinned at 126 ('held long
     enough', so it never wraps negative during a long reload and keeps retrying).
So a trigger held, or pressed, during the reload starts its FULL charge on the first tick the
magazine is idle again; the slug comes after the whole charge (0.75 s on the Railgun) and the
release. A weapon with no magazine keeps slot 0 idle: the patch does nothing for it (the Spartan
Laser port has 0 magazines). A release during the reload is a tap (the Railgun's primary barrel is
-1: nothing), the same as a quick tap there in stock. Every other trigger: the cave returns after
one test -- byte-identical behaviour.

  site +0x8ED3FB  0fb754080a  (movzx edx, word [rax+rcx+0xA])  ->  e8 call A
  A +0x8A07A1 (15)  movzx edx,[rax+rcx+0xA] ; test byte [r8+0x12D],0x20 ; jmp B
  B +0x8A07E1 (15)  je B-1 (a ret: not opted in) ; cmp byte [r9+0x228],r14b (r14 = 0 in the gate) ;
                    je B-1 ; xor ebx,ebx ; jmp C
  C +0x8A0821 (15)  lea r10,[rsi+rsi*2] (rsi = trigger index) ; and dword [r9+r10*4+0x214],~0x10 ;
                    jmp D
  D +0x8A0861 (15)  mov byte [r9+0x178],0x7E ; ret
r9 = the weapon object, r8 = its tag, rax = index << 6, rcx = the triggers block: the gate's own
registers at the site; r10 is dead in the gate; no stack use beyond the call's slot. The caves
are int3 padding after a `ret` (15 bytes each, halo2.dll has no run above 15), outside .pdata,
no relocation, unused by the other halo2.dll patches (h2_dll_patch, h2_supercombine_players,
h2_drops_flashlight, iron_live, sword_energy_live). Off = stock bytes, byte-identical.

LIVE + FILE through dll_tunables (verify-before-write, swap by rename while MCC maps the dll).
In co-op BOTH machines need it.

    python sprint_toolkit/h2_charge_latch.py --show
    python sprint_toolkit/h2_charge_latch.py --on            live + file
    python sprint_toolkit/h2_charge_latch.py --on --live     the running MCC only (a test)
    python sprint_toolkit/h2_charge_latch.py --off           back to stock (--restore)
TEST helper (the opt-in is TAG data, written live into the loaded level's tag; gone on reload):
    python sprint_toolkit/h2_charge_latch.py --flag                  the player's weapons
    python sprint_toolkit/h2_charge_latch.py --flag on|off           opt the held weapon in / out
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import death_penalty as dp  # noqa: E402
import dll_tunables as dt  # noqa: E402
from dll_tunables import H  # noqa: E402

MODULE = 'halo2.dll'
DLL = dt.find_dll('halo2', MODULE)
KEY = 'h2_charge_latch'
NAME = 'Charge weapons do not charge while reloading (Halo 2)'
OPT_BYTE, OPT_MASK = 0x12D, 0x20   # weap tag: weapon flags (+0x12C) bit 13, H2EK's 'unused13!'

SITE = 0x8ED3FB
CAVE_A, CAVE_B, CAVE_C, CAVE_D = 0x8A07A1, 0x8A07E1, 0x8A0821, 0x8A0861
CAVE = 15


def _rel32(next_ip, target):
    return struct.pack('<i', target - next_ip)


def _rel8(next_ip, target):
    d = target - next_ip
    assert -128 <= d <= 127, (hex(next_ip), hex(target))
    return struct.pack('<b', d)


CODE_A = (H('0fb754080a')                          # movzx edx, word [rax+rcx+0xA]  (the stock one)
          + H('41f6802d01000020')                  # test byte [r8+0x12D], 0x20     weapon flags bit 13?
          + H('eb') + _rel8(CAVE_A + 15, CAVE_B))      # (jmp keeps the flags)
CODE_B = (H('74') + _rel8(CAVE_B + 2, CAVE_B - 1)  # not opted in -> the ret before the cave
          + H('4538b128020000')                    # cmp byte [r9+0x228], r14b  magazine 0 idle?
          + H('74') + _rel8(CAVE_B + 11, CAVE_B - 1)   # yes -> ret (the stock gate goes on)
          + H('31db')                              # xor ebx, ebx                the gate says no
          + H('eb') + _rel8(CAVE_B + 15, CAVE_C))
CODE_C = (H('4c8d1476')                            # lea r10, [rsi+rsi*2]        trigger index * 3
          + H('4383a49114020000ef')                # and dword [r9+r10*4+0x214], ~0x10  retry
          + H('eb') + _rel8(CAVE_C + 15, CAVE_D))
CODE_D = (H('41c681780100007e')                    # mov byte [r9+0x178], 126    held, no wrap
          + H('c3'))
assert tuple(map(len, (CODE_A, CODE_B, CODE_C, CODE_D))) == (15, 15, 15, 9)

# (rva, context before, stock, context after); each cave's "after" is the next function's start
_NEXT = H('4883ec28833b')[:4]                      # sub rsp, 0x28 (all four neighbours)


def _cave(rva, code):
    return (rva, H('c3'), b'\xcc' * CAVE, _NEXT), code + b'\xcc' * (CAVE - len(code))


_CAVES = [_cave(CAVE_A, CODE_A), _cave(CAVE_B, CODE_B), _cave(CAVE_C, CODE_C), _cave(CAVE_D, CODE_D)]
SITES = [c[0] for c in _CAVES] + [(SITE, H('48c1e006'), H('0fb754080a'), H('6683faff'))]
PATCHED = [c[1] for c in _CAVES] + [H('e8') + _rel32(SITE + 5, CAVE_A)]


def _decode(cur):
    return True if cur == PATCHED else None


TUN = dt.Tunable(KEY, NAME, 'switch', False, SITES, lambda v: list(PATCHED), _decode)


def sync(on, path=DLL, quiet=True, live_only=False):
    """The enhancer's call shape: the running MCC (if it maps MCC's own halo2.dll) and the file.
    Rows; never raises."""
    return dt.sync([TUN], MODULE, {KEY: True if on else None}, path, DLL, quiet=quiet,
                   live_only=live_only)


def file_state(path=DLL):
    if not os.path.exists(path):
        return 'missing'
    s, v = TUN.read(dt.file_reader(path))
    return 'on' if v is True else 'off' if s == 'stock' else 'unknown'


def live_state():
    r = dt.live(MODULE, lambda h, base: TUN.read(dt.live_reader(h, base)))
    if r is None:
        return 'halo2.dll not loaded in a running MCC'
    if r[0] is False:
        return r[1]                                   # could not attach
    s, v = r
    return 'on' if v is True else 'off' if s == 'stock' else 'unknown'


# ---- the opt-in, live (a test helper: tag data of the loaded level) ---------------------------
# the gate's own tag lookups (+0x8ECF0C .. +0x8ECF58): tag instances (16-byte entries, +8 the
# data offset) and the tag data base; a block pointer v: -1 none, v < 0 -> (v & 0x7FFFFFFF) +
# [BLK_NEG], else v + [BLK_POS]. The player / object tables as h2_reload_probe reads them.
TAG_INST, TAG_DATA = 0x15E4B30, 0x15E4B38
BLK_NEG, BLK_POS = 0xE80AC0, 0xE80AB0
PLAYERS, OBJ_TABLE, OBJ_HEAP = 0xE80A28, 0x18B7398, 0x18B7360
# the instructions those come from, checked before anything is read
_LOOKUP_CTX = [(0x8ECF0C, H('488b0d1d7ccf00')), (0x8ECF21, H('488b0d107ccf00')),
               (0x8ECF45, H('48030d743b5900')), (0x8ECF51, H('48030d583b5900'))]
BEHAVIOR = ['spew', 'latch', 'latch-autofire', 'charge', 'latch-zoom', 'latch-rocketlauncher']


class _Live:
    def __init__(self, h, base):
        self.h, self.base = h, base
        for rva, want in _LOOKUP_CTX:
            if dp.read(h, base + rva, len(want)) != want:
                raise SystemExit('halo2.dll differs at +0x%X -- this MCC build is not the one read' % rva)

    def q(self, a):
        b = dp.read(self.h, a, 8)
        return struct.unpack('<Q', b)[0] if b and len(b) == 8 else 0

    def i32(self, a):
        b = dp.read(self.h, a, 4)
        return struct.unpack('<i', b)[0] if b and len(b) == 4 else -1

    def u16(self, a):
        b = dp.read(self.h, a, 2)
        return struct.unpack('<H', b)[0] if b and len(b) == 2 else 0xFFFF

    def obj(self, datum):
        if datum in (0, -1, 0xFFFFFFFF):
            return 0
        tbl = self.q(self.base + OBJ_TABLE)
        raw = dp.read(self.h, tbl + self.q(tbl + 0x48) + (datum & 0xFFFF) * 12, 12)
        if not raw or len(raw) < 12:
            return 0
        salt, = struct.unpack_from('<H', raw, 0)
        off, = struct.unpack_from('<i', raw, 8)
        heap = (self.q(self.base + OBJ_HEAP) + 0x57) & ~0xF
        return heap + off if off > 0 and salt == (datum >> 16) & 0xFFFF else 0

    def weapons(self):
        players = self.q(self.base + PLAYERS)
        if not players:
            raise SystemExit('no players array -- load a level first')
        unit = self.i32(players + self.q(players + 0x48) + 0x2C) & 0xFFFFFFFF
        out, c = [], self.i32(self.obj(unit) + 0x10) & 0xFFFFFFFF
        while c != 0xFFFFFFFF and len(out) < 8:
            o = self.obj(c)
            if not o:
                break
            out.append(o)
            c = self.i32(o + 0xC) & 0xFFFFFFFF
        return out

    def tag(self, obj):
        idx = self.u16(obj)
        return self.q(self.base + TAG_DATA) + self.i32(self.q(self.base + TAG_INST) + idx * 16 + 8)

    def block(self, v):
        if v == -1:
            return 0
        if v < 0:
            return (v & 0x7FFFFFFF) + self.q(self.base + BLK_NEG)
        return v + self.q(self.base + BLK_POS)


def live_flags(on=None):
    """Rows (weapon object, trigger, behavior, secondary action, charging time, magazines, opted
    in) for the player's weapons; with `on`, the HELD weapon (the first child) is opted in / out
    first (weapon flags bit 13)."""
    def go(h, base):
        g = _Live(h, base)
        rows = []
        for k, o in enumerate(g.weapons()):
            t = g.tag(o)
            mags = g.i32(t + 0x2C0)
            if on is not None and k == 0:
                b = dp.read(h, t + OPT_BYTE, 1)[0]
                ok, err = dp.write(h, t + OPT_BYTE, bytes([(b | OPT_MASK) if on else (b & ~OPT_MASK)]), 0x04)
                if not ok:
                    raise SystemExit('write failed: %s' % err)
            count, trig = g.i32(t + 0x2C8), g.block(g.i32(t + 0x2CC))
            for i in range(max(0, min(count, 2))):
                e = trig + 0x40 * i
                beh, sec = g.u16(e + 6), g.u16(e + 0x18)
                charge = struct.unpack('<f', dp.read(h, e + 0x1C, 4))[0]
                rows.append(('held' if k == 0 else 'stowed', i,
                             BEHAVIOR[beh] if beh < len(BEHAVIOR) else beh, sec, charge, mags,
                             bool(dp.read(h, t + OPT_BYTE, 1)[0] & OPT_MASK)))
        return rows
    return dt.live(MODULE, go)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument('--on', action='store_true')
    g.add_argument('--off', '--restore', dest='off', action='store_true')
    g.add_argument('--show', action='store_true')
    g.add_argument('--flag', nargs='?', const='', metavar='ON|OFF',
                   help="list the player's weapons' triggers and their opt-in, or opt the held one in / out (live)")
    ap.add_argument('--live', action='store_true', help='the running MCC only, not the file')
    ap.add_argument('--dll', default=DLL, help="a halo2.dll to act on (default: MCC's)")
    a = ap.parse_args(argv)
    if a.on or a.off:
        for r in sync(a.on, a.dll, quiet=False, live_only=a.live):
            print('%-16s %s %s' % (r['field'], 'OK  ' if r['ok'] else 'FAIL',
                                   r.get('note') or r.get('reason') or r.get('new')))
        return
    if a.flag is not None:
        on = None if a.flag == '' else a.flag.lower() in ('on', '1', 'true')
        r = live_flags(on)
        if r is None:
            print('MCC / halo2.dll not running')
            return
        if isinstance(r, tuple):
            print(r[1])
            return
        for where, i, beh, sec, charge, mags, opted in r:
            print('%-6s trigger %d  %-20s secondary action %d  charge %.2f s  magazines %d  reload-latch %s'
                  % (where, i, beh, sec, charge, mags, 'ON' if opted else 'off'))
        return
    print('file  %s  (%s)' % (file_state(a.dll), a.dll))
    print('live  %s' % live_state())


if __name__ == '__main__':
    main()
