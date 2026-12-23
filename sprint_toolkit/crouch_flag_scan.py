r"""Read-only: which characters carry "Must Crouch To Shoot" in each game's shipped maps (the user's Jackal crouch rule,
2026-12-23 -- the shared notes' jackal_must_crouch_handoff.md).

Halo 2+ : character Weapons Properties, flags (first u32 of each element) bit 1; the weapon named per entry.
Halo 1  : actor (actr) flags +0x0 bit 9 -- per actor, not per weapon.

    python crouch_flag_scan.py [--all]      (--all: every character's entries, not only Jackals and flagged ones)
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
MCC = os.path.dirname(TOOL)
sys.path.insert(0, TOOL)

# (game, map, Weapons Properties block offset, element size, weapon datum offset in the element)
GAMES = [('Halo 2', r'halo2\h2_maps_win64_dx11\03a_oldmombasa.map', 0xCC, 0xCC, 0x8),   # H2 tagref = class + datum
         ('Halo 2', r'halo2\h2_maps_win64_dx11\06a_sentinelwalls.map', 0xCC, 0xCC, 0x8),
         ('Halo 3', r'halo3\maps\030_outskirts.map', 0x174, 0xE0, 0x10),
         ('Halo 3: ODST', r'halo3odst\maps\sc110.map.shipped', 0x198, 0xE0, 0x10),
         ('Halo Reach', r'haloreach\maps\m50.map.shipped', 0x1EC, 0xC4, 0x10),
         ('Halo 4', r'halo4\maps\m10_crash.map', 0x204, 0xCC, 0x10)]
H1_MAPS = (r'halo1\maps\a50.map', r'halo1\maps\b30.map', r'halo1\maps\c10.map')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    import halo_patch as hp
    for game, rel, off, es, wref in GAMES:
        path = os.path.join(MCC, rel)
        if not os.path.exists(path):
            print('%s %s: no map' % (game, rel))
            continue
        m = hp.open_map(path, game)
        flagged = 0
        for name, base in m.find_tags('char', '*'):
            n = m.i32(base + off)
            if n <= 0:
                continue
            b = hp._block_base(m, base + off)
            rows = []
            for i in range(n):
                e = b + i * es
                fl = m.u32(e)
                w = (hp._tag_name_by_id(m, m.u32(e + wref)) or '-').split('\\')[-1]
                flagged += bool(fl & 2)
                if a.all or fl & 2 or 'jackal' in name.lower():
                    rows.append(w + (' [CROUCH]' if fl & 2 else ''))
            if rows and (a.all or 'jackal' in name.lower() or any('CROUCH' in r for r in rows)):
                print('   %-12s %-55s %s' % (game, name, ', '.join(rows)))
        print('%s %s: %d entries with Must Crouch To Shoot' % (game, rel, flagged))
    for rel in H1_MAPS:
        path = os.path.join(MCC, rel)
        if not os.path.exists(path):
            continue
        m = hp.open_map(path, 'Halo 1')
        hits = [name for name, base in m.find_tags('actr', '*') if m.u32(base) & (1 << 9)]
        print('Halo 1 %s: actors with Must Crouch To Shoot: %s' % (rel, ', '.join(hits) or 'none'))


if __name__ == '__main__':
    main()
