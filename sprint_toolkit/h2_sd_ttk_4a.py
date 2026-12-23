"""Step 4a for the Halo 2 STICKY DETONATOR (C8, 2026-12-23): Halo 4's remote-detonated sticky charge -- ONE
`double-latch-tether` trigger (the press fires a charge, the NEXT press detonates it, stuck or in flight; arm 0.1 s,
tether 0.3 s, a stuck charge bursts by itself after 30 s), magazine 1 (4 / 6), fire recovery 1.0 s, reload_empty 58 fr,
error 0.15 / 0..0.4, aim 4/15 8/15. The charge sticks to everything (`attach`) but energy shields (bounce + burst at once).

MP vs _pve (H4EK, diffed 2026-12-23; the weapons differ only in the projectile, abandonment 12 / 10 s, the pickup sound):
                       MP storm_sticky_detonator           _pve storm_sticky_detonator_pve (every campaign map)
  flight               10 -> 15 wu/s                        24 -> 10 wu/s (accel range 10..15 wu), gravity 0.25, range 20
  impact               5 collision                          5 collision (shared tag)
  FREE burst           75..240 explosion_large, 0.4-2.5     75..500 explosion_small, 0.4-2.5 (core 0.4)
  ATTACHED burst       75..240 explosion_large, 0.4-2.5     50..500 explosion_small, 0.4-2.0 (core 0.4)
  attachments          + holiday 'celebration' sparks       --
In Halo 4 the stuck victim takes the ATTACHED burst; free and attached tops are the SAME (500 / 500, 240 / 240): sticking
gives no bonus in Halo 4. Halo 2's plasma grenade has a free burst (50..120 over 0.75-1.5) AND an attached slot (400,
radius 0, group explosion_attached); whether Halo 2 adds both to a stuck victim is NOT measured (B6 'probably').

Rows: the charge's IMPACT, its FREE burst (a near miss inside the core) and the STUCK victim as separate rows; every
target body beside its HEAD (no explosion here can headshot: head = body, shown for C6's layout).
  * Halo 4 _pve own (Original) and MP own;
  * PLASMA GRENADE ratio (provisional, the family rule): free x 120/250 (H2 PG free / H4 PG free); stuck by the STUCK kill
    (Halo 1's way): H2 PG stuck (120 + 400 if both apply, 400 if attached alone) / H4 PG attached 350;
  * ROCKET ratio: burst x 200/240 (explosion / explosion), impact x 150/200;
  * FUEL ROD ratio (H2 Flak / H4 Fuel Rod): burst x 90/60, impact x 100/100.
The HOLES by the Rocket ratio (H2 rocket / H4 rocket): recovery 0.8/0.8, magazine 2/2, ammo 4/4 + 8/6, reload 5.0 s /
116 fr, flight 8/10 + 20/20, range 175/175, autoaim range 45/60 (the angle kept: Halo 1's rule).
Shots to kill: LEGENDARY, shield first, the breaking hit's overflow carried (ttk_common.shots_to_kill). The n-th charge
bursts at (n-1) x (recovery + reload) + flight + fuse (the stick + fuse option: 0.5 s; Halo 4's fastest press ~0.4 s).

    python -u h2_sd_ttk_4a.py > reports/h2_sticky_detonator_4a.txt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_common as tc
import ttk_halo2 as t2

g = t2.Globals({})
W = 'objects\\weapons\\'

# ---- targets: every rank (C7 h2_rg_ttk_4a.py's list) (character -> legendary vitality, the model's shield / body materials)
CHARS = [('Elite minor', 'elite\\ai\\elite', 'armored_torso'), ('Elite major', 'elite\\ai\\elite_major', 'armored_torso'),
         ('Elite ultra', 'elite\\ai\\elite_ultra', 'armored_torso'), ('Elite zealot', 'elite\\ai\\elite_zealot', 'armored_torso'),
         ('Elite spec-ops', 'elite\\ai\\elite_specops', 'armored_torso'),
         ('Brute minor', 'brute\\ai\\brute', 'body'), ('Brute captain', 'brute\\ai\\brute_captain', 'body'),
         ('Grunt minor', 'grunt\\ai\\grunt', None), ('Jackal minor', 'jackal\\ai\\jackal', None),
         ('Hunter (armour)', 'hunter\\ai\\hunter', 'armor'), ('Hunter (skin)', 'hunter\\ai\\hunter', 'skin'),
         ('Flood Elite', 'floodcombat_elite\\ai\\floodcombat_elite', None),
         ('Drone', 'bugger\\ai\\bugger', None), ('Sentinel', 'sentinel_aggressor\\ai\\sentinel_aggressor', None)]


def targets():
    out = []
    for label, cp, bm in CHARS:
        try:
            chain = t2.char_chain('objects\\characters\\' + cp, {})
        except (Exception, SystemExit):
            continue
        vt, vp = t2.char_vitality(chain)
        model = t2.Tag(chain[0].s('unit') + '.biped', {}).s('model') + '.model'
        mt = t2.Tag(model, {})
        names = [mt.s('materials/[%d]/material name' % i, False) for i in range(mt.count('materials'))]
        pick = bm if bm in names else ([n for n in names if bm and bm in n] or
                                       ['body' if 'body' in names else names[0]])[0]
        em = t2.model_damage_info(model, {}, pick)
        shield = vt.f(vp + 'legendary shield vitality') if em['maximum shield vitality'] else 0.0
        out.append((label, shield * g.dial['enemy shield'], vt.f(vp + 'legendary body vitality') * g.dial['enemy vitality'],
                    em['global shield material name'], em['body material'] or pick))
    return out


T = targets()
GROUPS = ('collision', 'explosion_small', 'explosion_attached', 'explosion_large', 'explosion_largw', 'bullet_fast')

print('=========== targets (Legendary, matg dials) and the damage groups ===========')
for label, sh, bo, shm, bom in T:
    print('%-14s shield %6.1f (%s)  body %6.1f (%s)' % (label, sh, shm, bo, bom))
    print('      ' + '  '.join('%s %g/%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0, g.multiplier((grp,), bom)[0])
                                for grp in GROUPS))

# ---- Halo 4 (H4EK exports + h3_weapon_values --kit h4, 2026-12-23)
H4 = dict(recovery=1.0, mag=1, ammo=(4, 6), reload=58 / 30.0, vel=(24.0, 10.0), range=20.0, aim=(4, 15, 8, 15),
          err=(0.15, 0.0, 0.4), gravity=0.25)
H4_PG = dict(free=250.0, free_r=(0.3, 1.45), attached=350.0)
H4_RL = dict(impact=200.0, blast=240.0, radius=(0.9, 2.5), recovery=0.8, mag=2, ammo=(4, 6), reload=116 / 30.0,
             vel=(10.0, 20.0), range=175.0, aim=(5, 60, 10, 25))
H4_FR = dict(impact=100.0, blast=60.0, radius=(0.5, 2.25), recovery=0.4, mag=5, ammo=(15, 20), reload=90 / 30.0)
# ---- Halo 2 stock (H2EK)
H2_PG = dict(free=120.0, free_r=(0.75, 1.5), attached=400.0, fuse=1.5)
H2_RL = dict(impact=150.0, blast=200.0, radius=(1.0, 2.0), recovery=0.8, mag=2, ammo=(4, 8), reload=5.0,
             vel=(8.0, 20.0), range=175.0, aim=(5, 45, 0, 0))
H2_FR = dict(impact=100.0, blast=90.0, radius=(0.5, 1.5), recovery=0.4, mag=5, ammo=(20, 30), reload=5.0)

# the holes by the rocket ratio
KR = H2_RL['reload'] / H4_RL['reload']
HOLES = dict(recovery=H4['recovery'] * H2_RL['recovery'] / H4_RL['recovery'], mag=1,
             ammo=(H4['ammo'][0] * H2_RL['ammo'][0] / H4_RL['ammo'][0], H4['ammo'][1] * H2_RL['ammo'][1] / H4_RL['ammo'][1]),
             reload=H4['reload'] * KR,
             vel=(H4['vel'][0] * H2_RL['vel'][0] / H4_RL['vel'][0], H4['vel'][1] * H2_RL['vel'][1] / H4_RL['vel'][1]),
             range=H4['range'] * H2_RL['range'] / H4_RL['range'],
             aim=(4, 15 * 45 / 60.0, 8, 15 * 45 / 60.0))
FUSE = 0.5


def row(name, impact, ig, free, fg, stuck, note, radius, pace=None):
    """stuck: [(damage, group)] the stuck victim takes BESIDES the impact (Halo 2's engine: see the docstring)."""
    return dict(name=name, impact=impact, ig=ig, free=free, fg=fg, stuck=stuck, note=note, radius=radius,
                pace=pace or HOLES)


src = dict(H4, ammo=H4['ammo'])
kpg = H2_PG['free'] / H4_PG['free']
kpg_r = (H2_PG['free_r'][0] / H4_PG['free_r'][0], H2_PG['free_r'][1] / H4_PG['free_r'][1])
stuck_both = (H2_PG['free'] + H2_PG['attached']) / H4_PG['attached']
stuck_att = H2_PG['attached'] / H4_PG['attached']
krl_b, krl_i = H2_RL['blast'] / H4_RL['blast'], H2_RL['impact'] / H4_RL['impact']
kfr_b, kfr_i = H2_FR['blast'] / H4_FR['blast'], H2_FR['impact'] / H4_FR['impact']
R4 = (0.4, 2.5)

ROWS = [
    row('Halo 4 _pve own (Original)', 5.0, 'collision', 500.0, 'explosion_small', [(500.0, 'explosion_small')],
        'impact 5 + free 75..500 / attached 50..500 explosion_small; flight 24 -> 10; Halo 4 pace (1.0 s + 1.93 s)',
        R4, pace=src),
    row('Halo 4 MP own', 5.0, 'collision', 240.0, 'explosion_large', [(240.0, 'explosion_large')],
        'impact 5 + free / attached 75..240 explosion_large; flight 10 -> 15; Halo 4 pace', R4, pace=src),
    row('PLASMA GRENADE ratio, free (prov.)', 0.0, 'collision', 500.0 * kpg, 'explosion_small',
        [(500.0 * kpg, 'explosion_small')],
        'burst x%.2f (H2 PG free 120 / H4 PG free 250) = %.0f; impact 5 x 0/2 (H2 PG has none) = 0; attached slot EMPTY '
        '(the free burst at distance 0 IS the stuck kill: Halo 4 gives sticking no bonus); radius 0.4 x %.2f, 2.5 x %.3f'
        % (kpg, 500.0 * kpg, kpg_r[0], kpg_r[1]), (R4[0] * kpg_r[0], R4[1] * kpg_r[1])),
    row('PLASMA GRENADE ratio, STUCK kill', 0.0, 'collision', 500.0 * kpg, 'explosion_small',
        [(500.0 * stuck_both, 'explosion_small')],
        'Halo 1\'s way: the stuck victim takes 500 x (120 + 400) / 350 = %.1f (if Halo 2 adds both; %.1f = x400/350 if the '
        'attached slot alone); free burst x0.48 = 240 for bystanders' % (500.0 * stuck_both, 500.0 * stuck_att),
        (R4[0] * kpg_r[0], R4[1] * kpg_r[1])),
    row('ROCKET ratio (alt.)', 5.0 * krl_i, 'collision', 500.0 * krl_b, 'explosion_small',
        [(500.0 * krl_b, 'explosion_small')],
        'burst x%.4f (H2 RL 200 / H4 RL 240) = %.1f, kept in explosion_small; impact x0.75 = 3.75; radius by the rocket '
        '(1/0.9, 2/2.5) = 0.44-2.0' % (krl_b, 500.0 * krl_b), (R4[0] * 1 / 0.9, R4[1] * 2 / 2.5)),
    row('ROCKET ratio, explosion_large', 5.0 * krl_i, 'collision', 500.0 * krl_b, 'explosion_large',
        [(500.0 * krl_b, 'explosion_large')], 'the same in the rocket\'s group (Elite shields x0.5 in Halo 2)',
        (R4[0] * 1 / 0.9, R4[1] * 2 / 2.5)),
    row('FUEL ROD ratio (alt.)', 5.0 * kfr_i, 'collision', 500.0 * kfr_b, 'explosion_small',
        [(500.0 * kfr_b, 'explosion_small')],
        'burst x%.2f (H2 Flak 90 / H4 Fuel Rod 60) = %.0f; impact x1 = 5; radius x(1, 0.667)' % (kfr_b, 500.0 * kfr_b),
        (R4[0], R4[1] * 1.5 / 2.25)),
]


def parts_free(r):
    return [(r['impact'], r['ig']), (r['free'], r['fg'])]


def parts_stuck(r):
    return [(r['impact'], r['ig'])] + r['stuck']


def kill(parts, t):
    label, esh, ebo, shm, bom = t
    hs = sum(d * (g.multiplier((grp,), shm)[0] if (shm and esh > 0) else 0) for d, grp in parts)
    hb = sum(d * g.multiplier((grp,), bom)[0] for d, grp in parts)
    n, _ = tc.shots_to_kill(esh, ebo, hs, hb)
    return n


def when(n, p, fuse=FUSE):
    if n is None:
        return None
    flight = 10.0 / ((p['vel'][0] + p['vel'][1]) / 2.0)        # a 10 wu shot at the mean speed
    return (n - 1) * (p['recovery'] + p['reload']) + flight + fuse


print('\n=========== the HOLES by the ROCKET ratio (H2 rocket / H4 rocket) ===========')
print('recovery %.2f s (1.0 x 0.8/0.8); magazine 1 (x2/2); ammo %.0f / %.0f (4 x4/4, 6 x8/6); reload %.2f s (58 fr x %.3f); '
      'flight %.1f -> %.1f wu/s (x0.8, x1); range %.0f (x1); autoaim 4 / %.2f, magnetism 8 / %.2f (ranges x45/60, angles '
      'KEPT: the H2 rocket\'s magnetism 0 kills the red reticle, Halo 1\'s rule); error Halo 4\'s 0.15 / 0..0.4; gravity 0.25 '
      '(Halo 4\'s; the rocket has none)' % (HOLES['recovery'], HOLES['ammo'][0], HOLES['ammo'][1], HOLES['reload'], KR,
                                            HOLES['vel'][0], HOLES['vel'][1], HOLES['range'], HOLES['aim'][1],
                                            HOLES['aim'][3]))
print('Halo 4 own pace: recovery 1.0 s, reload 1.93 s, flight 24 -> 10 (_pve) / 10 -> 15 (MP)')

print('\n=========== CANDIDATES: charges to kill, LEGENDARY (body / head: no explosion headshots -> equal) ===========')
for r in ROWS:
    print('\n%s:  impact %.2f %s | free %.1f %s | stuck +%s | radius %.2f-%.2f' % (
        r['name'], r['impact'], r['ig'], r['free'], r['fg'], ' + '.join('%.1f %s' % s for s in r['stuck']),
        r['radius'][0], r['radius'][1]))
    print('   ' + r['note'])
    print('     %-14s %-22s %-22s %s' % ('', 'IMPACT alone', 'FREE burst (core)', 'STUCK victim'))
    for t in T:
        ni = kill([(r['impact'], r['ig'])], t) if r['impact'] else None
        nf, ns = kill(parts_free(r), t), kill(parts_stuck(r), t)
        tf, ts = when(nf, r['pace']), when(ns, r['pace'])
        print('     %-14s %-22s %-22s %s' % (
            t[0], '%s/%s' % (ni, ni) if ni else '-',
            '%s/%s  %s s' % (nf, nf, '%.2f' % tf if tf is not None else '-'),
            '%s/%s  %s s' % (ns, ns, '%.2f' % ts if ts is not None else '-')))

print('\n=========== stock Halo 2 peers (direct hits; charges or rounds / seconds) ===========')
PEERS = [('H2 Rocket Launcher', [(150, 'explosion_large'), (200, 'explosion_large')], 0.8, 2, 5.0),
         ('H2 Flak Cannon (Fuel Rod)', [(100, 'explosion_large'), (90, 'explosion_largw')], 0.4, 5, 5.0),
         ('H2 Brute Shot', [(20, 'bullet_fast'), (50, 'explosion_small')], 0.3, 4, 2.0),
         ('H2 plasma grenade, free', [(120, 'explosion_small')], None, 0, 0),
         ('H2 plasma grenade, stuck (both)', [(120, 'explosion_small'), (400, 'explosion_attached')], None, 0, 0),
         ('H2 plasma grenade, stuck (att.)', [(400, 'explosion_attached')], None, 0, 0)]
for name, parts, rec, mag, rl in PEERS:
    cells = []
    for t in T:
        n = kill(parts, t)
        if rec is None or n is None:
            cells.append('%s' % n)
            continue
        reloads = (n - 1) // mag
        cells.append('%s/%.2fs' % (n, (n - 1 - reloads) * rec + reloads * rl))
    print('%-32s ' % name + '  '.join('%s %s' % (t[0][:12], c) for t, c in zip(T, cells)))

print('\n=========== a ONE-charge kill needs (free burst at the core, Legendary) ===========')
for t in T:
    label, esh, ebo, shm, bom = t
    out = []
    for grp in ('explosion_small', 'explosion_large'):
        ms = g.multiplier((grp,), shm)[0] if (shm and esh > 0) else 0
        mb = g.multiplier((grp,), bom)[0]
        need = (esh + ebo * ms / mb) / ms if ms else (ebo / mb if mb else float('inf'))
        out.append('%s >= %.1f' % (grp, need))
    print('%-14s %s' % (label, '   '.join(out)))
