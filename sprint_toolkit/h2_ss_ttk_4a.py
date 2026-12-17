"""Step 4a for the Halo 2 SCATTERSHOT (C5, 2026-12-17): Halo 4's Forerunner shotgun -- ONE latch trigger, recovery
0.5 s, the BARREL fires 6 shards (projectiles per shot 6, a random 4 -> 7 deg cone, no conical spread), 12 bullet_slow a
shard (no falloff), 75 -> 10 wu/s, a 0.15-0.5 s fuse from the muzzle, shards BOUNCE off the world; magazine 5 (15 / 20)
loaded ONE shell at a time. Candidates side by side: Halo 4's own (Original), the SHOTGUN ratio (provisional, Halo 1's
pick: H2 value = H2 Shotgun x Scattershot / H4 Shotgun), the ENERGY BLADE ratio (alternative: damage only), the stock
Halo 2 Shotgun / Energy Blade and the Mauler port (Original + BALANCED, the other close-range port). Every row fires
under Halo 2's pace (a recovery-paced shot: rate 1 / recovery), legendary, body shots, EVERY PELLET HITTING, shield
first, a reload whenever the magazine empties. Cited by reports/h2_scattershot_4a.md.

    python -u h2_ss_ttk_4a.py > reports/h2_scattershot_4a.txt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_common as tc
import ttk_halo2 as t2
import h2_role_compare as rc

g = t2.Globals({})
T = rc.enemies(g)
for label, sh, bo, shm, bom in T:
    print('%-12s shield %6.1f (%s)  body %6.1f (%s)' % (label, sh, shm, bo, bom))
    for grp in ('bullet_slow', 'melee'):
        print('     %-12s shield x%-6g body x%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0,
                                                     g.multiplier((grp,), bom)[0]))


def gun(pellet, pellets, recovery, mag, reload_s, group='bullet_slow'):
    """A recovery-paced pellet gun: one shot every `recovery` s (Halo 2: rate 0, the recovery paces it)."""
    return {'rps': [1.0 / recovery] * 2, 'accel': 0.0, 'shots per fire': [0.0, 0.0], 'fire recovery': 0.0,
            'heat per round': 0.0, 'overheated threshold': 1.0, 'heat recovery threshold': 0.0, 'heat loss': 0.0,
            'overheated heat loss': 0.0, 'mag': mag, 'reload': reload_s, 'upper': pellet,
            'projectiles per shot': float(pellets), 'general_damage': group, 'specific_damage': '', 'age': 0.0,
            'fire rule': 'continuous'}


def read_stock(name):
    path, fp = rc.STOCK[name]
    path = path if path.startswith('objects') else rc.W + path
    w, ex = rc.read(name, path, (rc.FP + fp + '.model_animation_graph') if fp else None, None, False, {})
    tag = t2.Tag(path + '.weapon', {})
    ex['aim'] = (tag.f('autoaim angle'), tag.f('autoaim range'), tag.f('magnetism angle'), tag.f('magnetism range'))
    if tag.count('magazines'):
        ex['ammo'] = (tag.f('magazines/[0]/rounds total initial'), tag.f('magazines/[0]/rounds total maximum'))
        ex['per'] = tag.f('magazines/[0]/rounds reloaded')
        ex['reload_tag'] = tag.f('magazines/[0]/reload time')
    ex['min_err'] = tag.f('barrels/[0]/minimum error')
    return w, ex


SG_W, SG_EX = read_stock('Shotgun')
print('\nH2 Shotgun: %s' % {k: SG_EX.get(k) for k in ('ammo', 'per', 'reload_tag', 'min_err', 'err', 'aim', 'vel',
                                                         'range')})
print('H2 Shotgun read: pellet %g x %g, rps %s, mag %s, full reload %.2f s (%s)' % (
    SG_W['upper'], SG_W['projectiles per shot'], SG_W['rps'], SG_W['mag'], SG_W['reload'], SG_W.get('reload source')))
SHELL_H2 = SG_W['reload'] / SG_W['mag']          # seconds a shell (rc.read multiplies the per-shell time out)

# --- Halo 4 (h3_weapon_values --kit h4, 2026-12-17; the shard rows as ports_h1/scattershot.py's 4a record)
# Scattershot: 6 shards (the BARREL's: projectiles per shot 6, point cone 4 -> 7 deg, error decel 0.25), 12
#   bullet_slow (lower 0 = no falloff), recovery 0.5, mag 5 (15 / 20) ONE shell a reload (FP enter 14, continue_empty
#   21 a shell, chamber 39), 75 -> 10 wu/s, range 26 (a cap: the 0.15-0.5 s fuse ends a shard at ~3.2-6.7 wu), aim
#   (mode) 6/7 12/6.5, melee strike_melee 70. Super detonation: 6 stuck in one target within 0.1 s -> 250 attached +
#   40 area (high explosive).
# Shotgun: 15 pellets (5 x 3 grid, 3 deg conical spread on the PROJECTILE) x 10.5 (lower 3 over 1.5 -> 3.75 wu),
#   recovery 1.0, mag 6 (18 / 24) one shell a reload (enter 14, continue 16, chamber 34), 480 wu/s, range 6.5, aim
#   6/5.5 12/5.5, strike_melee.
# Energy Sword: dash_melee 250 (lunge + melee), strike_melee 70 empty; aim 6/2.25 12/4.5.
# --- Halo 2 (H2EK): Shotgun read above; Energy Blade dash_melee 150 (lunge), autoaim 6/6.
H4_SHELL = 21 / 30.0
H4_SG_SHELL = 16 / 30.0
SHELL_RATIO = SHELL_H2 * H4_SHELL / H4_SG_SHELL

ROWS = [
    ('Halo 4 own (Original)', gun(12.0, 6, 0.5, 5, 5 * H4_SHELL),
     '6 x 12, 0.5 s, mag 5 (15/20), shell 0.70 s, 75->10 wu/s, fuse 0.15-0.5 s (3.2-6.7 wu), cone 4-7, aim 6/7 12/6.5'),
    # PROVISIONAL: x H2 Shotgun / H4 Shotgun -- per SHOT 72 x 165/157.5 = 75.4; the shard count stays Halo 4's 6 (the
    # weapon's identity; the plain count ratio 10 x 6/15 = 4 shards x 18.86 deals the same per shot), recovery x1/1,
    # magazine 12 x 5/6 = 10, ammo x(15/18, 20/24), shell x21/16, cone H2 8-10 x (4/3, 7/3) (H4's shotgun cone is the
    # projectile's 3 deg grid), speed 120 x 75/480 = 18.75 DEGENERATE -> Halo 4's own curve (C2's rule), reach Halo 4's
    # fuse, aim ranges x7/5.5 6.5/5.5
    ('Shotgun ratio (prov.)', gun(12.0 * (16.5 * 10) / (10.5 * 15), 6, (1.0 / SG_W['rps'][0]) * 0.5 / 1.0, 10,
                                  10 * SHELL_RATIO),
     None),
    ('Shotgun ratio, plain pellet count', gun(12.0 * 16.5 / 10.5, 4, (1.0 / SG_W['rps'][0]) * 0.5 / 1.0, 10,
                                              10 * SHELL_RATIO),
     '4 shards x 18.86 (10 x 6/15): same per shot, fewer shards'),
    # ALTERNATIVE: x H2 Energy Blade / H4 Energy Sword -- damage only (dash_melee 150 / 250 = 0.6); nothing else has a
    # twin (no magazine, no rate, no projectile): Halo 4's own
    ('Energy Blade ratio (alt.)', gun(12.0 * 150 / 250.0, 6, 0.5, 5, 5 * H4_SHELL),
     '6 x 7.2, the rest Halo 4 own'),
]
ROWS[1] = (ROWS[1][0], ROWS[1][1], '6 x %.2f, 0.5 s, mag 10, shell %.2f s, cone 10.7-23.3, Halo 4 speed / fuse, '
           'aim x7/5.5 x6.5/5.5 of the H2 Shotgun' % (ROWS[1][1]['upper'], SHELL_RATIO))


def show(name, w, note):
    per = w['upper'] * w['projectiles per shot']
    print('\n%s: %g x %.2f %s, %.3f s a shot = %.1f a shot, %.1f dps; mag %s, full reload %.2f s; %s' % (
        name, w['projectiles per shot'], w['upper'], w['general_damage'], 1.0 / w['rps'][0], per,
        per * w['rps'][0], w['mag'], w['reload'], note))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s shots  %s s' % (label, n, None if t is None else round(t, 2)))


print('\n=========== CANDIDATES ===========')
for s in ROWS:
    show(*s)
print('\nshell: H2 Shotgun %.3f s, x %d/%d fr = %.3f s' % (SHELL_H2, 21, 16, SHELL_RATIO))

print('\n=========== stock Halo 2 peers ===========')
for name, w, ex in (('Shotgun', SG_W, SG_EX),):
    print('\n%s: %g x %g %s, rate %s, mag %s (ammo %s), reload %.2f s full (%.3f a shell), vel %s, range %s, err %s '
          '(min %s), aim %s' % (name, w['projectiles per shot'], w['upper'], w['general_damage'], w['rps'], w['mag'],
                                ex.get('ammo'), w['reload'], SHELL_H2, ex['vel'], ex['range'], ex['err'],
                                ex.get('min_err'), ex['aim']))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s  %s s' % (label, n, None if t is None else round(t, 2)))
print('\nEnergy Blade: lunge (dash_melee) 150 melee a hit, one swing')
for label, sh, bo, shm, bom in T:
    msh = g.multiplier(('melee',), shm)[0] if sh > 0 else 0
    n, _ = tc.shots_to_kill(sh, bo, 150 * msh, 150 * g.multiplier(('melee',), bom)[0])
    print('     %-12s %4s lunges' % (label, n))
cat = rc.catalog_ports()
if 'Mauler' in cat:
    _, path, fp, entry = rc.resolve('Mauler', cat)
    for bal in (False, True):
        w, ex = rc.read('Mauler', path, fp, entry, bal, {})
        per = w['upper'] * w['projectiles per shot']
        print('\nMauler (port, %s): %g x %g %s, rate %s (%.1f a shot, %.1f dps), mag %s, ammo %s/%s, reload %.2f s, '
              'vel %s, range %s, err %s, dual %s' % (
                  'Balanced' if bal else 'Original', w['projectiles per shot'], w['upper'], w['general_damage'],
                  w['rps'], per, per * w['rps'][0], w['mag'], ex['initial'], ex['carry'], w['reload'], ex['vel'],
                  ex['range'], ex['err'], ex['dual']))
        for label, n, t in rc.ttk(g, T, w):
            print('     %-12s %4s  %s s' % (label, n, None if t is None else round(t, 2)))
