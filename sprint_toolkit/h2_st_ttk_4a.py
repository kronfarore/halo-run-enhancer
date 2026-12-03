"""Step 4a / 5b for the Halo 2 STORM RIFLE (C1, 2026-12-03): Halo 4's heat automatic plasma (10 bolts a second, heat +
battery, no magazine). Every candidate set is fired under Halo 2's MEASURED 30 Hz reset rule (ttk_common.tick_shots:
heat drains every tick, so the gun cools while firing, as Halo 4's does -- Halo 2 has BOTH losses, so Halo 4's heat
carries without Halo 1's one-loss fit), legendary, body shots, each round through its damage group, shield first.
Also: the overheat from cold (round, time), the robustness check of B3 (heat x0.93 / x1.07), the vent, the battery.
Stock peers read from H2EK through h2_role_compare.read. Ratios from balance_port.py (Storm Rifle, <yardstick>, Halo 4,
Halo 2). Cited by reports/h2_storm_rifle_4a.md.

    python h2_st_ttk_4a.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_common as tc
import ttk_halo2 as t2
import h2_role_compare as rc

g = t2.Globals({})
T = rc.enemies(g)
GROUPS = ('plasma_fast', 'plasma_slow')
for label, sh, bo, shm, bom in T:
    print('%-12s shield %6.1f (%s)  body %6.1f (%s)' % (label, sh, shm, bo, bom))
    for grp in GROUPS:
        print('     %-12s shield x%-6g body x%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0,
                                                     g.multiplier((grp,), bom)[0]))


def auto(dmg, group, rate, heat, loss, oloss, thr=1.0, rec=0.1, age=0.006, rate_hi=None, accel=0.0):
    return {'rps': [rate, rate_hi or rate], 'accel': accel, 'shots per fire': [0.0, 0.0], 'fire recovery': 0.0,
            'heat per round': heat, 'overheated threshold': thr, 'heat recovery threshold': rec,
            'heat loss': loss, 'overheated heat loss': oloss, 'mag': 0, 'reload': 0.0,
            'upper': dmg, 'projectiles per shot': 1.0, 'general_damage': group, 'specific_damage': '',
            'age': age}


# Halo 4 (h3_weapon_values --kit h4): 8 plasma_fast, 10/s, heat 0.09, loss 0.55 / 0.3, recovery 0.1, threshold 1,
# battery 0.006, 50 wu/s, range 100, error 0.5 -> 2.75, min 0; aim (first struct) 2/25 5/25, (mode block) 5/15 10/20
H4 = auto(8.0, 'plasma_fast', 10.0, 0.09, 0.55, 0.3)
# (name, weapon dict, velocity, range, autoaim angle / range, magnetism angle / range)
SETS = [
    ('Halo 4 own (Original)', H4, 50, 100, (2, 25), (5, 25)),
    # Plasma Pistol (Halo 1's pick): damage 14 -> 7 (x0.5), heat 0.18 -> 0.16 (x0.889), losses x1, battery x0.2
    # (degenerate: 833 rounds -> Halo 4's own 0.006 kept, B5's rule), speed 20 -> 11 (x0.55), range x1
    ('Plasma Pistol ratio (prov.)', auto(4.0, 'plasma_fast', 10.0, 0.08, 0.55, 0.3), 27.5, 100, (3, 15),
     (5.625, 20)),
    # THE USER'S PICK (2026-12-03): the pistol's rows, damage by 1.5 pistols (x0.75): 6 a bolt; aim from the mode block
    ('PICK: PP rows, damage x0.75', auto(6.0, 'plasma_fast', 10.0, 0.08, 0.55, 0.3), 27.5, 100, (7.5, 9),
     (11.25, 16)),
    # the role twin, no ratio (Halo 4 has no plasma rifle): Halo 2's Plasma Rifle round on the Storm Rifle's
    # rate and heat -- what a plasma-rifle family row hands back
    ('Twin: H2 PR round', auto(10.0, 'plasma_slow', 10.0, 0.09, 0.55, 0.3), 14, 40, (6, 12), (9, 18)),
    # Needler: no damage / heat row in Halo 4 (Halo 4's needler has no such card targets) -> Halo 4's own; rate x0.667
    ('Needler ratio', auto(8.0, 'plasma_fast', 6.667, 0.09, 0.55, 0.3), 27.27, 96, (1.75, 19.23), (2.81, 19.23)),
    # Covenant Carbine: damage x1.1, rate 30 -> 15 (x0.5; both semi-auto), speed / range degenerate (a near-hitscan)
    ('Carbine ratio', auto(8.8, 'plasma_fast', 5.0, 0.09, 0.55, 0.3), 6.67, 16, (3, 42.5), (7.5, 52.5)),
    # Sentinel Beam: rate x1, heat 0.014 -> 0.04 (x2.86), loss x1.705 / overheated x0.7, battery x1.86; no damage row
    ('Sentinel Beam ratio', auto(8.0, 'plasma_fast', 10.0, 0.2571, 0.9378, 0.21, age=0.01116), 15, 25, (1, 30),
     (11.25, 45)),
]


def overheat(w, scale=1.0):
    ww = dict(w)
    ww['heat per round'] = w['heat per round'] * scale
    ticks, ev = tc.tick_shots(400, ww, limit_s=60.0)
    gap = max(2, int(round(30.0 / tc.tick_rate(w['rps'][0])))) + 1
    for i in range(1, len(ticks)):
        if ticks[i] - ticks[i - 1] > gap:
            return i, (ticks[i - 1] - ticks[0]) / 30.0
    return None, None


def show(name, w, vel, rng, aa, mg):
    n_oh, t_oh = overheat(w)
    lo, _ = overheat(w, 0.93)
    hi, _ = overheat(w, 1.07)
    vent = (w['overheated threshold'] - w['heat recovery threshold']) / w['overheated heat loss']
    rounds = int(round(1.0 / w['age'])) if w['age'] else 0
    fired = tc.tick_rate(w['rps'][0])
    print('\n%s: %g a round %s x %g/s (fires %g/s) = %g dps; overheat round %s at %s s (x0.93 %s, x1.07 %s); vent %.2f s; '
          'battery %d rounds = %.1f s; %g wu/s; range %g; autoaim %s; magnetism %s'
          % (name, w['upper'], w['general_damage'], w['rps'][0], fired, w['upper'] * fired, n_oh,
             None if t_oh is None else round(t_oh, 2), lo, hi, vent, rounds, rounds / fired, vel, rng, aa, mg))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s rounds  %s s' % (label, n, None if t is None else round(t, 2)))


for s in SETS:
    show(*s)

print('\n--- stock Halo 2 peers (h2_role_compare.read) ---')
for name in ('Plasma Pistol', 'Plasma Rifle', 'Brute Plasma Rifle', 'SMG', 'Needler', 'Covenant Carbine',
             'Sentinel Beam'):
    path, fp = rc.STOCK[name]
    if not path.startswith('objects'):
        path = rc.W + path
    w, ex = rc.read(name, path, (rc.FP + fp) if fp else None, None, False, {})
    print('\n%s: %g a round %s/%s, rate %s accel %s (fires %g/s), heat %g loss %g/%g thr %g, age %g, mag %s, '
          'vel %s, range %s, err %s, autoaim %s'
          % (name, w['upper'], w['general_damage'], w['specific_damage'], w['rps'], w['accel'],
             tc.tick_rate(w['rps'][0] or 1), w['heat per round'], w['heat loss'], w['overheated heat loss'],
             w['overheated threshold'], w.get('age', 0), w['mag'], ex['vel'], ex['range'], ex['err'], ex['aa']))
    if w['heat per round'] and w['rps'][0] >= 5:
        n_oh, t_oh = overheat(w)
        print('     overheat round %s at %s s' % (n_oh, None if t_oh is None else round(t_oh, 2)))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s rounds  %s s' % (label, n, None if t is None else round(t, 2)))
