r"""A Halo 2 level's squads in the order its SCRIPT places them -- the first fight for an Armed test.

    python h2_squads.py <level>            the deployed map (e.g. 04a_gasgiant)
    python h2_squads.py --path <map>       any built map (a test map, a backup)
    [--all]                                also the squads no reachable script places

The Scattershot (C5 boot 2b, 2026-12-18, user: 'None of the species early in the map. If we test them, you have to
replace the normal enemies. There is no reason to go through multiple encounters'): h2_armed_test.replace_start
picks squads by DISTANCE from the first player start, and on The Arbiter that is the Grunt Birthday Party Easter egg
(23 wu) while the first fight is ~180 wu away. This walks the startup scripts the way the level runs them -- each
`(wake X)` / static call followed at that point, once -- and lists every `ai_place` in that order with the squad's
distance, starting locations, characters, team and whether it spawns in a vehicle. The first enemy squads it lists are
what h2_armed_test.START_SQUADS wants for that level. ai_place counts are printed: `(ai_place sq 2)` places 2 of the
squad's locations, which is why START_SQUADS deals one species a squad. A squad placed from a script gated by a
trigger volume (the birthday party) appears where that script is WOKEN, so read the placing script's name.
Read-only.
"""
import argparse
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import halo_patch as hp                                          # noqa: E402
import h2_script_dump as SD                                      # noqa: E402

TOKEN = re.compile(r'\((wake|ai_place)\s+([^\s\)]+)(?:\s+([^\s\)]+))?|\(([A-Za-z0-9_]+)[\s\)]')


def squads(m):
    """{lower name: row} of the scenario's squads (distance from the first player start)."""
    import h2_enemy_weapons as E
    base = hp._scnr_base(m)
    ps = m.follow_all(base, [0x100], [0x34], 'all')
    p0 = struct.unpack_from('<fff', m.data, ps[0]) if ps else (0.0, 0.0, 0.0)
    cp = m.follow_all(base, [0x178], [0x8], 'all')
    cnames = [(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in cp]
    friends, char_team = E.side_of(m, hp, cp, hp._BETRAYAL['Halo 2'])
    out = {}
    for sq in m.follow_all(base, [0x160], [0x74], 'all'):
        nm = m.data[sq:sq + 0x20].split(b'\0')[0].decode('latin-1')
        locs = m.follow_all(sq, [0x48], [0x64], 'all')
        team = struct.unpack_from('<h', m.data, sq + 0x24)[0]
        sc = struct.unpack_from('<h', m.data, sq + 0x36)[0]
        veh = struct.unpack_from('<h', m.data, sq + 0x34)[0]
        chars = [sc] + [struct.unpack_from('<h', m.data, l + 0x20)[0] for l in locs]
        names = sorted({cnames[c].rsplit(chr(92), 1)[-1] for c in chars if 0 <= c < len(cnames)})
        t = team if team > 0 else (char_team[sc] if 0 <= sc < len(char_team) else team)
        d = min(math.dist(p0, struct.unpack_from('<fff', m.data, l + 4)) for l in locs) if locs else -1.0
        out[nm.lower()] = dict(name=nm, dist=d, locs=len(locs), chars=names, team=t,
                               friend=t in friends, vehicle=veh >= 0)
    return out


def placement_order(m):
    """[(squad name as written, count or None, placing script)] in the order the startup scripts reach them."""
    s = SD.Scripts(m)
    scripts = list(s.scripts())
    text = {sc['name'].lower(): s.render(sc['root']) for sc in scripts}
    kind = {sc['name'].lower(): (SD.SCRIPT_TYPE[sc['stype']] if sc['stype'] < len(SD.SCRIPT_TYPE) else '')
            for sc in scripts}
    order, seen = [], set()

    def visit(name):
        if name in seen or name not in text:
            return
        seen.add(name)
        for t in TOKEN.finditer(text[name]):
            if t.group(1) == 'ai_place':
                order.append((t.group(2), t.group(3), name))
            elif t.group(1) == 'wake':
                visit(t.group(2).lower())
            elif t.group(4) and kind.get(t.group(4).lower()) == 'static':
                visit(t.group(4).lower())
    for sc in scripts:
        if kind[sc['name'].lower()] == 'startup':
            visit(sc['name'].lower())
    return order


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('level', nargs='?')
    ap.add_argument('--path')
    ap.add_argument('--all', action='store_true')
    a = ap.parse_args()
    if not a.level and not a.path:
        ap.error('a level or --path')
    path = a.path or os.path.join(SD.MAPS, a.level + '.map')
    m = hp.open_map(path, 'Halo 2')
    sq = squads(m)
    print('%s: %d squads; ai_place in the startup scripts\' order (dist = wu from the first player start)'
          % (os.path.basename(path), len(sq)))
    placed = set()
    for k, (name, count, script) in enumerate(placement_order(m)):
        base = name.split('/')[0].lower()
        r = sq.get(base)
        placed.add(base)
        if r is None:
            print('  %3d  %-28s %-4s  (no squad of that name: a squad group or a location)  <- %s'
                  % (k + 1, name, count or '', script))
            continue
        side = 'ALLY' if r['friend'] else 'enemy'
        print('  %3d  %-28s %-4s %6.1f wu  locs %2d  %-5s team %2d%s  %-34s <- %s'
              % (k + 1, name, ('expr' if (count or '').startswith('(') else count) or 'all', r['dist'], r['locs'], side, r['team'],
                 ' vehicle' if r['vehicle'] else '', ','.join(r['chars'])[:34], script))
    if a.all:
        rest = sorted((r for b, r in sq.items() if b not in placed), key=lambda r: r['dist'])
        print('  never placed by a reachable script (%d):' % len(rest))
        for r in rest:
            print('       %-28s %6.1f wu  locs %2d  %s' % (r['name'], r['dist'], r['locs'], ','.join(r['chars'])))


if __name__ == '__main__':
    main()
