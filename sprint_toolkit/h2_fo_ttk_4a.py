"""Step 4a / 5b for the Halo 2 FOCUS RIFLE (B7, 2026-12-02): a continuous instant beam on heat + battery. Every
candidate set is fired under Halo 2's MEASURED 30 Hz reset rule (ttk_common.tick_shots: heat drains every tick,
so the gun cools while firing, as Reach's does), legendary, body shots, each round through its damage group, shield
first. Also: the time to overheat from cold, its round, the robustness check of B3 (heat x0.93 / x1.07), the vent,
and the battery in rounds and seconds. Stock peers read from H2EK through h2_role_compare.read. Cited by
reports/h2_focus_rifle_4a.md.

    python h2_fo_ttk_4a.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_common as tc
import ttk_halo2 as t2
import h2_role_compare as rc

g = t2.Globals({})
T = rc.enemies(g)
GROUPS = ('plasma_fast', 'plasma_slow', 'bullet_fast', 'bullet_slow')
for label, sh, bo, shm, bom in T:
    print('%-12s shield %6.1f (%s)  body %6.1f (%s)' % (label, sh, shm, bo, bom))
    for grp in GROUPS:
        print('     %-12s shield x%-6g body x%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0,
                                                     g.multiplier((grp,), bom)[0]))


def beam(dmg, group, heat, loss, oloss, thr=1.0, rec=0.1, age=0.0016125, rate=30.0, specific=''):
    return {'rps': [rate, rate], 'accel': 0.0, 'shots per fire': [0.0, 0.0], 'fire recovery': 0.0,
            'heat per round': heat, 'overheated threshold': thr, 'heat recovery threshold': rec,
            'heat loss': loss, 'overheated heat loss': oloss, 'mag': 0, 'reload': 0.0,
            'upper': dmg, 'projectiles per shot': 1.0, 'general_damage': group, 'specific_damage': specific,
            'age': age}


# (name, weapon dict, range, autoaim angle / range, magnetism angle / range, zoom)
REACH = beam(3.0, 'plasma_fast', 0.025, 0.35, 0.23)
SETS = [
    ('Reach own (Original)', REACH, 120, (2, 10), (4, 10), '3.5 / 9.5'),
    # Halo 2's Plasma Rifle carries Reach's Plasma Rifle tag numbers (B3): x1 on every row but autoaim angle
    ('Plasma Rifle ratio (prov.)', REACH, 120, (2.4, 10), (4, 10), '3.5 / 9.5 (PR has none: kept)'),
    # Reach -> Halo 4 (the H4 port = Reach's own, x1) -> Halo 4 Sentinel Beam / Halo 2 Sentinel Beam
    ('Sentinel Beam via H4', beam(2.0, 'plasma_fast', 0.025 * 0.04 / 0.014, 0.35 * 0.8525 / 0.5,
                                  0.23 * 0.35 / 0.5, age=0.003), 30, (1, 12), (9, 18), 'none (SB has none)'),
    # the twin by ROLE, no source-side ratio: Reach's heat + battery TIMES, Halo 2's beam per round
    ('Twin: H2 SB per round', beam(2.0, 'plasma_fast', 0.025, 0.35, 0.23), 120, (2, 10), (4, 10), '3.5 / 9.5'),
    ('Plasma Pistol ratio', beam(3.0, 'plasma_fast', 0.025 * 0.16 / 0.14, 0.35, 0.23, age=0.0016125 * 0.4),
     120, (3, 6), (4.5, 8), 'none'),
]


def overheat(w, scale=1.0):
    ww = dict(w)
    ww['heat per round'] = w['heat per round'] * scale
    ticks, ev = tc.tick_shots(400, ww, limit_s=60.0)
    # the first overheat: the first gap longer than one tick's rate
    for i in range(1, len(ticks)):
        if ticks[i] - ticks[i - 1] > 2:
            return i, (ticks[i - 1] - ticks[0]) / 30.0
    return None, None


def show(name, w, rng, aa, mg, zoom):
    n_oh, t_oh = overheat(w)
    lo, _ = overheat(w, 0.93)
    hi, _ = overheat(w, 1.07)
    vent = (w['overheated threshold'] - w['heat recovery threshold']) / w['overheated heat loss']
    rounds = int(1.0 / w['age']) if w['age'] else 0
    dps = w['upper'] * tc.tick_rate(w['rps'][0])
    print('\n%s: %g a round %s x %g/s (fires %g/s) = %g dps; overheat round %s at %s s (x0.93 %s, x1.07 %s); vent %.2f s; '
          'battery %d rounds = %.1f s; range %g; autoaim %s; magnetism %s; zoom %s'
          % (name, w['upper'], w['general_damage'], w['rps'][0], tc.tick_rate(w['rps'][0]), dps, n_oh,
             None if t_oh is None else round(t_oh, 2), lo, hi, vent, rounds, rounds / tc.tick_rate(w['rps'][0]), rng,
             aa, mg, zoom))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s rounds  %s s' % (label, n, None if t is None else round(t, 2)))


for s in SETS:
    show(*s)

print('\n--- stock Halo 2 peers (h2_role_compare.read) ---')
for name in ('Sentinel Beam', 'Plasma Rifle', 'Beam Rifle', 'Sniper Rifle', 'Plasma Pistol'):
    path, fp = rc.STOCK[name]
    if not path.startswith('objects'):
        path = rc.W + path
    w, ex = rc.read(name, path, (rc.FP + fp) if fp else None, None, False, {})
    print('\n%s: %g a round %s/%s, rate %s (fires %g/s), heat %g loss %g/%g thr %g, range %s, autoaim %s'
          % (name, w['upper'], w['general_damage'], w['specific_damage'], w['rps'], tc.tick_rate(w['rps'][0] or 1),
             w['heat per round'], w['heat loss'], w['overheated heat loss'], w['overheated threshold'], ex['range'],
             ex['aa']))
    if w['heat per round'] and w['rps'][0] >= 10:
        n_oh, t_oh = overheat(w)
        print('     overheat round %s at %s s' % (n_oh, None if t_oh is None else round(t_oh, 2)))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s rounds  %s s' % (label, n, None if t is None else round(t, 2)))
