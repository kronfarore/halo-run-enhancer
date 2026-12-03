r"""A built Halo 2 map's squads: each squad's character, weapons and its starting locations' characters / weapons.

    python h2_squad_weapons.py <map> [--match sentinel] [--summary]

What an Armed test actually placed (h2_port_test_map / h2_armed_test write the squad weapon and the start layout's
characters), read back from the map. The Focus Rifle (B7, 2026-12-03): The Arbiter's own Sentinel squads are all
sentinel_aggressor_halo1 (a biped carrying a unit `weapon`, the aggressor beam), the test layout's start Sentinels the
plain sentinel_aggressor, Quarantine Zone's eliminators the plain biped; the first ones that kept their own beam were the
hangar helpers (squad weapon the welder), re-equipped by a level SCRIPT (unit_add_equipment ... swap -- see
h2_script_dump.py --grep unit_add_equipment), not by the biped. --match filters by character name; --summary counts
squads per character and squad weapon.
Read-only (halo_patch / h2_enemy_weapons offsets).
"""
import argparse
import os
import struct
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import halo_patch as hp  # noqa: E402
import h2_enemy_weapons as E  # noqa: E402

B = chr(92)


def short(path):
    return (path or '-').rsplit(B, 1)[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('map')
    ap.add_argument('--match', default='')
    ap.add_argument('--summary', action='store_true')
    a = ap.parse_args()
    m = hp.open_map(a.map, 'Halo 2', readonly=True)
    base = hp._scnr_base(m)
    cnames = [(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [0x178], [0x8], 'all')]
    wnames = []
    for e in m.follow_all(base, [E.WPAL], [E.WPAL_ES], 'all'):
        nm = None
        for o in range(0, E.WPAL_ES - 3, 4):
            nm = hp._tag_name_by_id(m, m.u32(e + o))
            if nm:
                break
        wnames.append(nm or '?')

    def cn(i):
        return short(cnames[i]) if 0 <= i < len(cnames) else '-'

    def wn(i):
        return short(wnames[i]) if 0 <= i < len(wnames) else '-'
    count = Counter()
    for sq in m.follow_all(base, [0x160], [0x74], 'all'):
        sc = struct.unpack_from('<h', m.data, sq + 0x36)[0]
        locs = m.follow_all(sq, [0x48], [0x64], 'all')
        lchars = [struct.unpack_from('<h', m.data, l + 0x20)[0] for l in locs]
        if a.match and not any(a.match.lower() in cn(c).lower() for c in [sc] + lchars):
            continue
        sw = struct.unpack_from('<hh', m.data, sq + E.SQUAD_WEAP)
        name = m.data[sq:sq + 0x20].split(b'\0')[0].decode('latin-1')
        count[(cn(sc), wn(sw[0]))] += 1
        if not a.summary:
            locs_txt = ', '.join('%s/%s' % (cn(c), wn(struct.unpack_from('<h', m.data, l + E.LOC_WEAP)[0]))
                                 for c, l in zip(lchars, locs))
            print('%-26s char %-30s weapon %s / %s  locations [%s]' % (name, cn(sc), wn(sw[0]), wn(sw[1]), locs_txt))
    if a.summary:
        for (c, w), n in sorted(count.items(), key=lambda kv: -kv[1]):
            print('%4d  %-32s weapon %s' % (n, c, w))


if __name__ == '__main__':
    main()
