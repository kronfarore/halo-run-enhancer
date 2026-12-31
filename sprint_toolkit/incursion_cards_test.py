r"""Test map for the Incursion WIRING (species_swap.py, INCURSION_ALL_GAMES.md "ENHANCER WIRING"):
the real patch-time pass on a baseline, with shares high enough that most of the level converts,
so whatever the player meets is the pass's work. God shield, run x2 and the cheat weapon PLACED at
enhancer_marker1/2 (the test rules; h3_incursion_test.god_and_cheat).

    python incursion_cards_test.py 010_jungle cards      # Halo 3: Brute / Drone / Flood pure / Sentinel / Human
    python incursion_cards_test.py 010_jungle factions   # Halo 3: The Flood + Guardians of the Galaxy
    sprint_toolkit\incursion_cards_test.cmd deploy halo3 010_jungle | restore halo3 010_jungle

The map is written beside the live one as <level>_cards_test.map; the .cmd keeps the live map as
<level>.map.pre_cards while the test is deployed. Measured values go to
reports/incursion_cards_test.jsonl.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
GAMES = {'halo3': 'Halo 3'}
LEVEL_GAME = {'0': 'halo3', '1': 'halo3'}
BASELINES = r'E:\HaloBaselines'
LIVE = os.path.join(os.path.dirname(ROOT), '%s', 'maps')
REPORT = os.path.join(HERE, 'reports', 'incursion_cards_test.jsonl')
#: variant -> (cards [(species, share)], faction skulls)
VARIANTS = {
    'cards': ([('brute', 0.15), ('drone', 0.15), ('flood pure', 0.15), ('sentinel', 0.15), ('human', 0.15)], []),
    'factions': ([], ['flood', 'sentinel']),
}


def build(level, variant):
    import halo_patch as hp
    import species_swap as S
    import h3_armed_test as A
    import h3_incursion_test as T
    folder = LEVEL_GAME[level[0]]
    game = GAMES[folder]
    src = os.path.join(BASELINES, folder, 'maps', level + '.map')
    out = os.path.join(LIVE % folder, level + '_cards_test.map')
    m = hp.open_map(src, game)
    cards, facs = VARIANTS[variant]
    rows = []
    if facs:
        rows += S.apply_factions(m, hp, game, facs)
    if cards:
        rows += S.apply(m, hp, game, [{'name': '%s Incursion' % c.title(), 'species': c, 'share': s}
                                      for c, s in cards])
    report = []
    T.god_and_cheat(m, hp, A, report, marker=True)
    m.save(out)
    for r in rows:
        print('%-5s %-28s %-22s %s' % ('ok' if r.get('ok') else 'FAIL', r.get('effect', ''), r.get('field', ''),
                                       (r.get('new') or r.get('reason') or '')[:400]))
    print('\n'.join(report))
    print('written', out, os.path.getsize(out))
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'a') as f:
        f.write(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M'), 'game': game, 'level': level,
                            'variant': variant, 'source': src, 'map': out, 'rows': rows,
                            'condition': 'test map built from the baseline, before the boot'}) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('level')
    ap.add_argument('variant', choices=sorted(VARIANTS))
    a = ap.parse_args()
    build(a.level, a.variant)


if __name__ == '__main__':
    main()
