r"""Test map for the Incursion WIRING (species_swap.py, INCURSION_ALL_GAMES.md "ENHANCER WIRING"):
the real patch-time pass on a baseline, with shares high enough that most of the level converts,
so whatever the player meets is the pass's work. God shield, run x2 and the cheat weapon PLACED at
enhancer_marker1/2 (the test rules; h3_incursion_test.god_and_cheat).

    python incursion_cards_test.py 010_jungle cards      # Halo 3: Brute / Drone / Flood pure / Sentinel / Human
    python incursion_cards_test.py 010_jungle factions   # Halo 3: The Flood + Guardians of the Galaxy
    python incursion_cards_test.py sc120 odst            # ODST: Hunter / Elite / Sentinel / Flood combat / infection
    python incursion_cards_test.py m20 reach             # Reach: Engineer / Brute / Drone / Hunter / Skirmisher / Human
    python incursion_cards_test.py 020_base factions     # Halo 3 skulls: The Flood + Guardians of the Galaxy
    python incursion_cards_test.py sc100 skulls_odst     # ODST skulls: The Flood + Insurrection
    python incursion_cards_test.py m35 skulls_reach      # Reach skulls: The Great Journey + Insurrection
    sprint_toolkit\incursion_cards_test.cmd deploy halo3 010_jungle | restore halo3 010_jungle

The map is written beside the live one as <level>_cards_test.map; the .cmd keeps the live map as
<level>.map.pre_cards while the test is deployed. Measured values go to
reports/incursion_cards_test.jsonl.
"""
import argparse
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
GAMES = {'halo3': 'Halo 3', 'halo3odst': 'Halo 3: ODST', 'haloreach': 'Halo Reach'}


def level_folder(level):
    return 'halo3' if level[:1] in '01' else 'haloreach' if level[:1] == 'm' else 'halo3odst'
BASELINES = r'E:\HaloBaselines'
LIVE = os.path.join(os.path.dirname(ROOT), '%s', 'maps')
REPORT = os.path.join(HERE, 'reports', 'incursion_cards_test.jsonl')
#: variant -> (cards [(species, share)], faction skulls)
VARIANTS = {
    'cards': ([('brute', 0.15), ('drone', 0.15), ('flood pure', 0.15), ('sentinel', 0.15), ('human', 0.15)], []),
    'factions': ([], ['flood', 'sentinel']),
    # the faction skulls (2026-12-31): every enemy AND allied squad becomes a skull's faction; two
    # skulls split the squads and fight each other; allies stay on the player's side
    'skulls_odst': ([], ['flood', 'human']),
    # ODST crash hunt (2027-01-01): Insurrection alone -- do hostile Marines crash ODST?
    'skulls_odst_human': ([], ['human']),
    'hunt': ([], []),                       # HUNT: only the listed squads become infection forms
    'hunt3': ([], []),                      # HUNT: only Training 3's four squads become carriers
    'skulls_reach': ([], ['covenant', 'human']),
    # ODST: the species no ODST level fields
    'odst': ([('hunter', 0.08), ('elite', 0.08), ('sentinel', 0.08), ('flood combat', 0.08),
              ('flood infection', 0.08)], []),
    # Reach: the species Sword Base lacks or barely fields, Engineers with their airborne positions
    'reach': ([('engineer', 0.08), ('brute', 0.08), ('drone', 0.08), ('hunter', 0.08), ('skirmisher', 0.08),
               ('human', 0.08)], []),
}


#: ODST crash hunt (2027-01-02): ONLY these squads become Flood infection forms, everything else stays
#: native, every rule switched off -- the Grunts whose spawn points run cs_grunt_shooting (placement
#: script: cs_shoot_point at the pod) on Tayari Plaza
HUNT = {('sc100', 'hunt'): (('training05_squad01', 'training05_squad02', 'training05_squad03'), 'infection'),
        # 2nd suspect: the carriers of the build that crashed at the first door (08:34)
        ('sc100', 'hunt3'): (('training03_squad03', 'training03_squad06', 'training03_squad09',
                              'training03_squad10'), 'carrier')}


def hunt(m, hp, game, level, variant='hunt'):
    import random
    import species_swap as S
    S.NO_SWARM_GAMES = ()
    lv = S.Level(m, hp, game)
    lv.unit_scripted, lv.counted = set(), set()
    names, kind = HUNT[(level, variant)]
    picked = [sq for sq in lv.squads if lv.sq_name[sq] in names]
    for sq in picked:
        if 'cells' in lv.ts and not lv.privatize(sq):
            raise SystemExit('no room to privatize ' + lv.sq_name[sq])
    lv.refresh()
    wr = S.Writer(lv)
    rng = random.Random('hunt')
    lad = (S.LADDERS[game]['flood infection'] if kind == 'infection'
           else {r: [('count', S._CAR, 1)] for r in (1, 2, 3, 4)})
    for sq in picked:
        wr.convert_squad(sq, lambda src: lad, rng)
        wr.teams[sq] = S.TEAMS[game]['flood']
    rows = wr.write(None)
    rows.append({'effect': 'hunt', 'ok': True, 'field': 'squads',
                 'new': ', '.join(lv.sq_name[sq] for sq in picked) + ' -> ' +
                        ', '.join('%s x%d' % kv for kv in sorted(wr.moved.items()))})
    return rows


def reach_god_and_cheat(m, hp, report):
    """reach_incursion_test's god shield, run x2 and a cheat weapon no squad holds, PLACED at the
    enhancer markers."""
    import species_swap as S
    import h3_enemy_weapons as ew
    import reach_incursion_test as R
    ew.bind('Halo Reach', m, hp)
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(hp._scnr_base(m), [ew.WPAL], [ew.WPAL_ES], 'all')]
    lv = S.Level(m, hp, 'Halo Reach')
    held = {struct.unpack_from('<h', m.data, a)[0] for u in lv.units
            for a in list(u['weap_at']) + list(u.get('weap2_at') or ())}
    R.god_and_cheat(m, hp, held, wnames, report)
#: ODST: the Magnum (no squad carries it) x1000, placed at the markers (odst_incursion_test v2)
ODST_CHEAT = 'objects\\weapons\\pistol\\magnum\\magnum'
ODST_CHEAT_DAMAGE = 'objects\\weapons\\pistol\\magnum\\damage_effects\\magnum_bullet'


def odst_god_and_cheat(m, hp, report):
    """odst_armed_test's god shield and run x2; the cheat PLACED at the enhancer markers (the user's
    rule, 2026-12-18), never in a starting profile."""
    import odst_armed_test as O
    import ai_firing_profile as AF
    game = 'Halo 3: ODST'
    for leaf in O.PLAYER_MODELS:
        for _n, t in m.find_tags('hlmt', O.C + leaf):
            for e in m.follow_all(t, [O.HLMT_DAMAGE], [O.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in O.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                report.append('god shield: %s' % leaf)
    jpt = AF._plugins()(game).get('jpt!')
    f = {k: jpt.find(k, None, 0) for k in O.CHEAT_DAMAGE_FIELDS}
    for _n, t in m.find_tags('jpt!', ODST_CHEAT_DAMAGE):
        for k in O.CHEAT_DAMAGE_FIELDS:
            o = t + f[k]['offset']
            struct.pack_into('<f', m.data, o, struct.unpack_from('<f', m.data, o)[0] * 1000.0)
        hi = struct.unpack_from('<f', m.data, t + f['Damage Upper Bound']['offset'])[0]
        struct.pack_into('<f', m.data, t + f['Damage Lower Bound']['offset'], hi)
        report.append('cheat: magnum_bullet x1000, lower = upper = %.4g' % hi)
    for r in hp._apply_spawn_weapons(m, game, {'groups': [[ODST_CHEAT], [ODST_CHEAT]]}, AF._plugins()(game)):
        report.append('cheat placed: %s %s' % ('ok' if r.get('ok') else 'FAIL', r.get('new') or r.get('reason') or ''))
    for _n, t in m.find_tags('matg', 'globals\\globals'):
        for e in m.follow_all(t, [O.MATG_PLAYER], [O.MATG_PLAYER_ES], 'all'):
            for off in O.SPEED_FIELDS:
                v = struct.unpack_from('<f', m.data, e + off)[0]
                struct.pack_into('<f', m.data, e + off, v * 2.0)
            report.append('player run / sneak x2')


def build(level, variant):
    import halo_patch as hp
    import species_swap as S
    import h3_armed_test as A
    import h3_incursion_test as T
    folder = level_folder(level)
    game = GAMES[folder]
    src = os.path.join(BASELINES, folder, 'maps', level + '.map')
    out = os.path.join(LIVE % folder, level + '_cards_test.map')
    m = hp.open_map(src, game)
    cards, facs = VARIANTS[variant]
    rows = []
    if variant.startswith('hunt'):
        rows += hunt(m, hp, game, level, variant)
    if facs:
        rows += S.apply_factions(m, hp, game, facs)
    if cards:
        rows += S.apply(m, hp, game, [{'name': '%s Incursion' % c.title(), 'species': c, 'share': s}
                                      for c, s in cards])
    report = []
    if game == 'Halo 3':
        T.god_and_cheat(m, hp, A, report, marker=True)
    elif game == 'Halo Reach':
        reach_god_and_cheat(m, hp, report)
    else:
        odst_god_and_cheat(m, hp, report)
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
    ap.add_argument('--no-timeouts', action='store_true', help='leave the level script as it is')
    a = ap.parse_args()
    if a.no_timeouts:
        import species_swap
        species_swap.WAIT_TIMEOUTS = False
    build(a.level, a.variant)


if __name__ == '__main__':
    main()
