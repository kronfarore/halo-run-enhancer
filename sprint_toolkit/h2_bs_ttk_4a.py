"""Step 4a for the Halo 2 BOLTSHOT (C3, 2026-12-13): Halo 4's Forerunner sidearm -- ONE latch-autofire trigger, a tap fires
barrel 0 (the BOLT), a 0.6 s charge fires barrel 1 (the BLAST: one projectile whose conical spread 5 x 3 = 15 pellets,
5 rounds a blast, heat 1.0 = an overheat after every blast). A ratio PER MODE: the bolt by its yardstick, the blast by
its own. Every candidate is fired under Halo 2's MEASURED 30 Hz reset rule (ttk_halo2.sim_player) for the bolt; the
blast is a derived pace (charge + the overheat's vent), legendary, body shots, every pellet hitting, shield first, a
reload whenever the magazine empties. Stock peers read from H2EK through h2_role_compare.read; the Mauler from the
'Halo 2' catalog. Cited by reports/h2_boltshot_4a.md.

    python -u h2_bs_ttk_4a.py"""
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
    for grp in ('bullet_slow', 'plasma_slow', 'emp'):
        print('     %-12s shield x%-6g body x%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0,
                                                     g.multiplier((grp,), bom)[0]))


def bolt(dmg, group, rate, mag, reload_s):
    return {'rps': [rate, rate], 'accel': 0.0, 'shots per fire': [0.0, 0.0], 'fire recovery': 0.0,
            'heat per round': 0.0, 'overheated threshold': 1.0, 'heat recovery threshold': 0.0,
            'heat loss': 0.0, 'overheated heat loss': 0.0, 'mag': mag, 'reload': reload_s,
            'upper': dmg, 'projectiles per shot': 1.0, 'general_damage': group, 'specific_damage': '',
            'age': 0.0}


def blast(pellet, pellets, group, charge, vent, recovery, blasts_per_mag, reload_s):
    """A charged blast: charge, fire, then the longer of the fire recovery and the overheat's vent
    (Halo 2 is assumed NOT to charge while overheated: the cycle = charge + vent). The first charge
    goes in front of the first blast (rc.ttk adds w['charge'])."""
    cycle = charge + max(recovery, vent)
    w = bolt(pellet, group, 1.0 / cycle, blasts_per_mag, reload_s)
    w.update({'projectiles per shot': float(pellets), 'fire rule': 'continuous', 'charge': charge,
              'cycle': cycle})
    return w


def read_stock(name):
    path, fp = rc.STOCK[name]
    path = path if path.startswith('objects') else rc.W + path
    return rc.read(name, path, (rc.FP + fp + '.model_animation_graph') if fp else None, None, False, {})


MAG_W, MAG_EX = read_stock('Magnum')
SG_W, SG_EX = read_stock('Shotgun')
PP_W, PP_EX = read_stock('Plasma Pistol')
H2_MAG_RELOAD = MAG_W['reload']
print('\nH2 Magnum reload %.2f s (%s)' % (H2_MAG_RELOAD, MAG_W.get('reload source')))

# --- Halo 4 (h3_weapon_values --kit h4 + the barrels read from the export, 2026-12-13)
# Boltshot: bolt 7.5 bullet_slow, recovery 0.1 (10/s), mag 10 (30 / 40), reload_full 51 fr, 2700 wu/s, range 40,
#   error 0.4 -> 2, aim (mode) 2.25/20 5/20. Blast: barrel 1, 5 rounds a shot, heat 1.0, recovery 1.0; projectile
#   charged_blast: conical spread 5 x 3 (3.5 deg) = 15 pellets, 10 (lower 6 over 2.5 -> 4 wu) bullet_slow / shotgun,
#   480 wu/s, range 5.5. Trigger: charge 0.6, charged 0.8 then DISCHARGE. Heat loss 0.6 / overheated 0.5,
#   recovery 0.1 -> vent (1 - 0.1) / 0.5 = 1.8 s.
# Magnum: 15 bullet_slow, recovery 0.2 (5/s), mag 8 (24 / 40), 3000, range 250, error 0.15 -> 1.75, reload 51 fr.
# Shotgun: 15 pellets (5 x 3, 3 deg) x 10.5 (lower 3 over 1.5 -> 3.75), recovery 1.0, mag 6, 480, range 6.5.
# Plasma Pistol (pve): bolt 14 plasma_slow, recovery 0.1, heat 0.14, 20 -> 30 wu/s, error 0.4 -> 2, aim 4/20 8/20;
#   charged: 200 emp + an aoe 36 plasma_slow (0.25 -> 0.5), heat 1.0, 12 wu/s homing; charge 0.8; overheated loss 0.45.
# --- Halo 2 (H2EK): Magnum 8 bullet_slow, recovery 0.1 (10/s), mag 12 (36 / 60), 400, range 40, error 0.25 -> 1.5,
#   aim 3/12 6/16. Shotgun 10 pellets x 16.5 (lower 5 over 5 -> 8 wu) bullet_slow, recovery 1.0, mag 12 shell by shell,
#   120 wu/s, range 8, error (single) min 2, 8 -> 10, aim 8/6. Plasma Pistol: bolt 7 (lower 4) plasma_slow, recovery
#   0.05 (20/s), heat 0.16, 11 wu/s; overcharge 1 emp, 5 wu/s homing 80 deg/s, heat 1.0; charge 0.6, overheated loss 0.45.
H4_RELOAD = 51 / 30.0
H4_VENT = (1.0 - 0.1) / 0.5

BOLTS = [
    ('Halo 4 own (Original)', bolt(7.5, 'bullet_slow', 10.0, 10, H4_RELOAD),
     '2700 wu/s, range 40, error 0.4-2, aim 2.25/20 5/20'),
    # PROVISIONAL: x H2 Magnum / H4 Magnum -- damage 8/15, rate 10/5, mag 12/8, ammo 36/24 + 60/40, reload x H2/H4,
    # speed 400/3000, range 40/250 (6.4: degenerate -> Halo 4's own 40, Halo 1's rule), error 0.25/0.15 + 1.5/1.75,
    # aim the same mode block on both Halo 4 sides -> x1 of H2's 3/12 6/16
    ('Magnum ratio (prov.)', bolt(7.5 * 8 / 15.0, 'bullet_slow', 20.0, 15, H4_RELOAD * H2_MAG_RELOAD / H4_RELOAD),
     '360 wu/s, range 40 (ratio 6.4 degenerate), error 0.67-1.71, aim 3/12 6/16'),
    # ALTERNATIVE: x H2 PP / H4 PP -- damage 7/14, rate 20/10 (recovery 0.05/0.1); no magazine on either PP: kept;
    # speed 11/20, range 40/40, error 0/0.4 (H2's PP has NO error: degenerate -> 0)
    ('Plasma Pistol ratio (alt.)', bolt(7.5 * 7 / 14.0, 'bullet_slow', 20.0, 10, H4_RELOAD),
     '1485 wu/s, range 40, error 0 (H2 PP has none), aim 3.4/12 5.6/16'),
]
BLASTS = [
    ('Halo 4 own (Original)', blast(10.0, 15, 'bullet_slow', 0.6, H4_VENT, 1.0, 2, H4_RELOAD),
     '15 pellets 10 (6 at 4 wu), 480 wu/s, range 5.5, cone 3.5, charge 0.6, vent 1.8 s, 5 rounds = 2 a mag'),
    # PROVISIONAL: x H2 Shotgun / H4 Shotgun -- pellet 16.5/10.5, lower 5/3, pellets 10/15, falloff 5/1.5 + 8/3.75,
    # speed 120/480, range 8/6.5, cone (single) 8-10 / 3, recovery 1/1. The charge has no shotgun twin: kept 0.6
    # (= H2's PP's own 0.6); vent Halo 4's own (no heat on either shotgun); magazine by the bolt's ratio 15 ->
    # 7 or 8 rounds a blast (two blasts a magazine, Halo 1's 7)
    ('Shotgun ratio (prov.)', blast(10.0 * 16.5 / 10.5, 10, 'bullet_slow', 0.6, H4_VENT, 1.0, 2, H2_MAG_RELOAD),
     '10 pellets 15.7 (10 at 8.5 wu), 120 wu/s, range 6.8, cone 9.3-11.7, charge 0.6, vent 1.8 s, 7 rounds of 15'),
    # ALTERNATIVE: x H2 PP overcharge / H4 PP charged -- damage 1 emp / (200 emp + 36 aoe): DEGENERATE (a shield
    # stripper, not a pellet blast) -> Halo 4's own pellets; what the pair DOES give: charge 0.6/0.8 x 0.6 = 0.45 s,
    # overheated loss 0.45/0.45 (vent x1), speed 5/12 (480 -> 200), heat 1.0 both
    ('PP pair (alt.)', blast(10.0, 15, 'bullet_slow', 0.45, H4_VENT, 1.0, 2, H4_RELOAD),
     '15 pellets 10 (Halo 4 own: the damage ratio is degenerate), 200 wu/s, charge 0.45, vent 1.8 s'),
]


def show(name, w, note):
    fired = w['rps'][0] if w.get('fire rule') == 'continuous' else tc.tick_rate(w['rps'][0])
    per = w['upper'] * w['projectiles per shot']
    print('\n%s: %s x %g %s, %s %g/s (fires %g/s) = %.1f dps; mag %s, reload %.2f s; %s' % (
        name, w['upper'] if w['projectiles per shot'] == 1 else '%g pellets' % w['projectiles per shot'],
        w['upper'] if w['projectiles per shot'] > 1 else 1, w['general_damage'],
        'cycle %.2f s:' % w['cycle'] if 'cycle' in w else 'rate', w['rps'][0], fired, per * fired,
        w['mag'], w['reload'], note))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s %s  %s s' % (label, n, 'blasts' if 'cycle' in w else 'bolts', None if t is None else round(t, 2)))


print('\n=========== THE BOLT (tap) ===========')
for s in BOLTS:
    show(*s)
print('\n=========== THE BLAST (0.6 s charge) ===========')
for s in BLASTS:
    show(*s)

print('\n=========== stock Halo 2 peers ===========')
for name, w, ex in (('Magnum', MAG_W, MAG_EX), ('Shotgun', SG_W, SG_EX), ('Plasma Pistol (bolt)', PP_W, PP_EX)):
    fired = list(w['rps']) if w.get('fire rule') == 'continuous' else [tc.tick_rate(x) for x in w['rps']]
    print('\n%s: %g x %g %s, rate %s (fires %g/s), mag %s, reload %.2f s, vel %s, range %s, err %s, aim %s' % (
        name, w['upper'], w['projectiles per shot'], w['general_damage'], w['rps'], fired[0], w['mag'], w['reload'],
        ex['vel'], ex['range'], ex['err'], ex['aa']))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s  %s s' % (label, n, None if t is None else round(t, 2)))
# the PP's overcharge: 1 emp, then bolts (the classic strip-and-shoot); shield only
print('\nPlasma Pistol overcharge: 1 emp a shot')
for label, sh, bo, shm, bom in T:
    m = g.multiplier(('emp',), shm)[0] if sh > 0 else 0
    print('     %-12s shield %.1f: one overcharge deals %.1f to it (x%g)' % (label, sh, m, m))
cat = rc.catalog_ports()
if 'Mauler' in cat:
    _, path, fp, entry = rc.resolve('Mauler', cat)
    for bal in (False, True):
        w, ex = rc.read('Mauler', path, fp, entry, bal, {})
        fired = list(w['rps']) if w.get('fire rule') == 'continuous' else [tc.tick_rate(x) for x in w['rps']]
        print('\nMauler (port, %s): %g x %g %s, rate %s (fires %g/s), mag %s, reload %.2f s, vel %s, range %s' % (
            'Balanced' if bal else 'Original', w['upper'], w['projectiles per shot'], w['general_damage'], w['rps'],
            fired[0], w['mag'], w['reload'], ex['vel'], ex['range']))
        for label, n, t in rc.ttk(g, T, w):
            print('     %-12s %4s  %s s' % (label, n, None if t is None else round(t, 2)))
