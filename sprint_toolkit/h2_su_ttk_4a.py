"""Step 4a / 5b for the Halo 2 SUPPRESSOR (C2, 2026-12-08): Halo 4's Forerunner SMG (a magazine automatic, 48 rounds,
15 a second, a decelerating hardlight bolt 60 -> 15 wu/s, plasma_fast, no heat). Every candidate set is fired under
Halo 2's MEASURED 30 Hz reset rule (ttk_halo2.sim_player: 15/s = a shot every 2 ticks), legendary, body shots, each round
through its damage group, shield first, a reload whenever the magazine empties.
Stock peers read from H2EK through h2_role_compare.read; the SAW from the 'Halo 2' catalog. Ratios from balance_port.py
(Suppressor; the SMG chain --hop "Assault Rifle:Halo 4>Halo 3" --hop "SMG:Halo 3>Halo 2"; Needler and Sentinel Beam
direct Halo 4 > Halo 2). Cited by reports/h2_suppressor_4a.md.

    python h2_su_ttk_4a.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_common as tc
import ttk_halo2 as t2
import h2_role_compare as rc

g = t2.Globals({})
T = rc.enemies(g)
GROUPS = ('plasma_fast', 'bullet_slow')
for label, sh, bo, shm, bom in T:
    print('%-12s shield %6.1f (%s)  body %6.1f (%s)' % (label, sh, shm, bo, bom))
    for grp in GROUPS:
        print('     %-12s shield x%-6g body x%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0,
                                                     g.multiplier((grp,), bom)[0]))


def mag_auto(dmg, group, rate, mag, reload_s):
    return {'rps': [rate, rate], 'accel': 0.0, 'shots per fire': [0.0, 0.0], 'fire recovery': 0.0,
            'heat per round': 0.0, 'overheated threshold': 1.0, 'heat recovery threshold': 0.0,
            'heat loss': 0.0, 'overheated heat loss': 0.0, 'mag': mag, 'reload': reload_s,
            'upper': dmg, 'projectiles per shot': 1.0, 'general_damage': group, 'specific_damage': '',
            'age': 0.0}


# the H2 SMG (the chain's last leg and a peer): read once for its reload
SMG_W, SMG_EX = rc.read('SMG', rc.W + rc.STOCK['SMG'][0], rc.FP + rc.STOCK['SMG'][1] + '.model_animation_graph',
                        None, False, {})
# Halo 4 (h3_weapon_values --kit h4): 6.25 plasma_fast, 15/s, magazine 48 (192 / 336), reload_empty 68 frames, 60 -> 15
# wu/s, range 100, error 0 / 0.5 -> 3 (bloom dec 0.6), aim (first struct) 8/26 8/26, (MODE block) 7.5/15 10/20
H4_RELOAD = 68 / 30.0
H4 = mag_auto(6.25, 'plasma_fast', 15.0, 48, H4_RELOAD)
# the chain's reload (balance_port's Reload Animation legs, the SAW's reload_mult): H4 AR 68 f -> H3 AR 58 f, H3 SMG
# 50 f -> H2 SMG 50 f = x0.853 (68 -> 58 f)
CHAIN_RELOAD = H4_RELOAD * (58 / 68.0) * (50 / 50.0)
SETS = [
    ('Halo 4 own (Original)', H4, (60, 15), 100, (0, 0.5, 3), (7.5, 15), (10, 20)),
    # SMG via the SAW's chain (provisional): damage x0.95, rate x1, magazine x1, speed x0.0533 (DEGENERATE: Halo 3's AR
    # flies 80, its SMG 400), range x0.4, error min no ratio (H2 SMG's 1) / x0.533 / x1.25; aim on the mode block
    ('SMG chain (provisional)', mag_auto(5.938, 'plasma_fast', 15.0, 48, CHAIN_RELOAD), (3.2, 0.8), 40,
     (1, 0.267, 3.75), (9, 14.06), (10, 25)),
    # the SAW's two re-checks on the chain (its catalog notes): speed by the sibling (Suppressor / H4 AR x H2 SMG =
    # 60/1500 x 400) and the cone = Halo 4's own x the chain's Error Angle Max ratio 1.25 (the minimum error 0)
    ('SMG chain + SAW re-checks', mag_auto(5.938, 'plasma_fast', 15.0, 48, CHAIN_RELOAD), (16, 4), 40,
     (0, 0.625, 3.75), (9, 14.06), (10, 25)),
    # THE PICK (user 2026-12-08): the chain, the cone by the SAW's rule, Halo 4's own speed (60 -> 15 over 0..2.5 wu: the
    # sibling's 16 -> 4 is degenerate for a hardlight shard against a near-hitscan AR -- Halo 1's user call too)
    ('PICK: chain, SAW cone, H4 speed', mag_auto(5.938, 'plasma_fast', 15.0, 48, CHAIN_RELOAD), (60, 15), 40,
     (0, 0.625, 3.75), (9, 14.06), (10, 25)),
    # the same with the H2 SMG's damage group (bullet_slow: Brute flesh x0.5) instead of Halo 4's plasma_fast
    ('  same, bullet_slow', mag_auto(5.938, 'bullet_slow', 15.0, 48, CHAIN_RELOAD), (16, 4), 40,
     (0, 0.625, 3.75), (9, 14.06), (10, 25)),
    # Needler (direct H4 > H2): NO damage row in Halo 4 -> Halo 4's own 6.25; rate x0.667 (10/s), magazine x1.364 (65),
    # speed x0.545, range x0.96, error min 0.5 (no ratio) / x2 / x0.5; aim x0.875 / x0.769, magnetism x0.5625 / x0.769
    ('Needler ratio', mag_auto(6.25, 'plasma_fast', 10.0, 65, H4_RELOAD), (32.7, 8.2), 96, (0.5, 1.0, 1.5),
     (6.56, 11.5), (5.63, 15.4)),
    # Sentinel Beam (direct H4 > H2, Halo 4's AI-only beam): NO damage, NO magazine row (a battery beam); rate x1,
    # speed x0.3, range x0.25 -> Halo 4's own damage on a 25 wu gun: degenerate
    ('Sentinel Beam ratio', mag_auto(6.25, 'plasma_fast', 15.0, 48, H4_RELOAD), (18, 4.5), 25, (0, 0.5, 3),
     (3.75, 18), (22.5, 36)),
]


def show(name, w, vel, rng, err, aa, mg):
    fired = tc.tick_rate(w['rps'][0])
    print('\n%s: %g a round %s x %g/s (fires %g/s) = %.1f dps; magazine %d, reload %.2f s; %s wu/s; range %g; '
          'error %s; autoaim %s; magnetism %s'
          % (name, w['upper'], w['general_damage'], w['rps'][0], fired, w['upper'] * fired, w['mag'], w['reload'],
             vel, rng, err, aa, mg))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s rounds  %s s' % (label, n, None if t is None else round(t, 2)))


print('\nH2 SMG reload %.2f s; chain reload %.2f s' % (SMG_W['reload'], CHAIN_RELOAD))
for s in SETS:
    show(*s)

print('\n--- Halo 2 peers (h2_role_compare.read) ---')
cat = rc.catalog_ports()
for name in ('SMG', 'Plasma Rifle', 'Needler', 'SAW'):
    label, path, fp, entry = rc.resolve(name, cat)
    for bal in ((False, True) if entry else (False,)):
        w, ex = rc.read(label, path, fp, entry, bal, {})
        print('\n%s%s: %g a round %s/%s, rate %s (fires %g/s), heat %g, mag %s, reload %.2f, vel %s, range %s, err %s, '
              'autoaim %s, dual %s'
              % (label, ' BALANCED' if bal else '', w['upper'], w['general_damage'], w['specific_damage'], w['rps'],
                 tc.tick_rate(w['rps'][0] or 1), w['heat per round'], w['mag'], w['reload'], ex['vel'], ex['range'],
                 ex['err'], ex['aa'], ex['dual']))
        for lab, n, t in rc.ttk(g, T, w):
            print('     %-12s %4s rounds  %s s' % (lab, n, None if t is None else round(t, 2)))
