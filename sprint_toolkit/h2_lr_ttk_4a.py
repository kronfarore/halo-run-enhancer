"""Step 4a for the Halo 2 LIGHTRIFLE (C4, 2026-12-15): Halo 4's Forerunner burst rifle -- ONE `latch-zoom` trigger,
primary barrel 0 (UNZOOMED: a 3-round burst, 5.33 plasma_fast a round at 30/s, recovery 0.3) and secondary barrel 1
(ZOOMED: ONE `_combined` shot of 23.5 plasma_fast for 3 ROUNDS, 2.5/s, recovery 0.4). C3's rule: ONE YARDSTICK PER
MODE -- the burst's ratio rows and the scoped shot's side by side, each candidate's H2 / H4 pair applied to the mode it
fits. Every row fires under Halo 2's MEASURED 30 Hz reset rule (ttk_halo2.sim_player), legendary, body shots, every
round hitting, shield first, a reload whenever the magazine empties. Stock Halo 2 rows read from H2EK
(h2_role_compare.read; the Carbine's REAL barrel is barrel 1, read here). Cited by reports/h2_lightrifle_4a.md.

    python -u h2_lr_ttk_4a.py"""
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
    for grp in ('bullet_fast', 'bullet_slow', 'plasma_fast', 'carbine', 'sniper'):
        print('     %-12s shield x%-6g body x%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0,
                                                     g.multiplier((grp,), bom)[0]))


def gun(dmg, group, rate, burst, recovery, mag_shots, reload_s):
    return {'rps': [rate, rate], 'accel': 0.0, 'shots per fire': [float(burst), float(burst)],
            'fire recovery': recovery, 'heat per round': 0.0, 'overheated threshold': 1.0,
            'heat recovery threshold': 0.0, 'heat loss': 0.0, 'overheated heat loss': 0.0, 'mag': mag_shots,
            'reload': reload_s, 'upper': dmg, 'projectiles per shot': 1.0, 'general_damage': group,
            'specific_damage': '', 'age': 0.0}


def read_stock(name, barrel=0):
    path, fp = rc.STOCK[name]
    path = path if path.startswith('objects') else rc.W + path
    w, ex = rc.read(name, path, (rc.FP + fp + '.model_animation_graph') if fp else None, None, False, {})
    tag = t2.Tag(path + '.weapon', {})
    ex['mag_aa'] = (tag.f('magnetism angle'), tag.f('magnetism range'))
    ex['zoom'] = (tag.f('magnification levels'), tag.pair('magnification range'))
    ex['ammo'] = (tag.f('magazines/[0]/rounds total initial'), tag.f('magazines/[0]/rounds total maximum'))
    if barrel:
        b = 'barrels/[%d]/' % barrel
        w['rps'] = tag.pair(b + 'rounds per second')
        w['shots per fire'] = tag.pair(b + 'shots per fire')
        w['fire recovery'] = tag.f(b + 'fire recovery time')
        if not (w['rps'][0] or w['rps'][1]) and w['fire recovery']:
            w['rps'] = [1.0 / w['fire recovery']] * 2
            w['fire recovery'] = 0.0
        w.pop('fire rule', None)       # barrel 1 is a latch pace: the 30 Hz rule (recovery in whole ticks)
        ex['err'] = tag.pair(b + "error angle'" if tag.raw(b + "error angle'") is not None else b + 'error angle')
    else:
        w.pop('fire rule', None)       # the Sniper / Carbine pace by recovery: whole ticks too
    return w, ex


BR_W, BR_EX = read_stock('Battle Rifle')
MG_W, MG_EX = read_stock('Magnum')
CC_W, CC_EX = read_stock('Covenant Carbine', barrel=1)
SN_W, SN_EX = read_stock('Sniper Rifle')
for n, w, ex in (('BR', BR_W, BR_EX), ('Magnum', MG_W, MG_EX), ('Carbine (barrel 1)', CC_W, CC_EX),
                 ('Sniper', SN_W, SN_EX)):
    print('\nH2 %s: %g %s, rate %s burst %s recovery %g, mag %s, ammo %s, reload %.2f s, vel %s, range %s, err %s, '
          'aim %s, zoom %s' % (n, w['upper'], w['general_damage'], w['rps'], w['shots per fire'],
                                         w['fire recovery'], w['mag'], ex['ammo'], w['reload'], ex['vel'], ex['range'],
                                         ex['err'], ex['aa'], ex['zoom']))

# --- Halo 4 (h3_weapon_values --kit h4 + the barrels read from out\h4_export, 2026-12-15)
# LightRifle: trigger latch-zoom, primary barrel 0 / secondary barrel 1.
#   barrel 0: 30/s, shots per fire 3, recovery 0.3, 1 round a shot, storm_forerunner_rifle 5.333 plasma_fast, error 0.15
#   barrel 1: 2.5/s, 1 shot, recovery 0.4, 3 ROUNDS a shot, _combined 23.5 plasma_fast, error 0.15 -> 0.5
#   both 3000 wu/s, range 250; mag 36, 108 / 144; reload_empty 73 fr, reload_full 64; zoom 1 level 3x; aim (mode)
#   2.25/20 5/20; ready 24 fr.
# BR (storm_br): latch-zoom 0 / 0 (no switch), 30/s x3, recovery 0.3, 5.833 bullet_fast, mag 36, 108 / 144, error
#   0.15 -> 0.5, 3000, 250, zoom 2x, aim 2.25/20 5/20, reload_empty 68 fr.
# Magnum: latch, 15 bullet_slow, recovery 0.2, mag 8, 24 / 40, error 0.15 -> 1.75, 3000, 250, zoom 2x, reload 50 fr.
# Carbine: latch, 10 plasma_fast, recovery 0.2, mag 18, 72 / 90, error 0.15 -> 0.65, 3000, 250, zoom 2x, aim 2.4/20 5/20.
# Sniper: latch, 80 sniper, recovery 0.767, mag 4, 12 / 20, error 0.05, 2799 wu/s, 500, zoom 2 (4x, 9x), aim 1/25 2/25,
#   reload_empty 86 fr.
H4 = {'BR': dict(dmg=5.8333, rate=30.0, rec=0.3, mag=36, ammo=(108, 144), reload=68 / 30.0),
      'Magnum': dict(dmg=15.0, rate=5.0, rec=0.2, mag=8, ammo=(24, 40), reload=50 / 30.0),
      'Carbine': dict(dmg=10.0, rate=5.0, rec=0.2, mag=18, ammo=(72, 90), reload=None),
      'Sniper': dict(dmg=80.0, rate=1 / 0.766667, rec=0.766667, mag=4, ammo=(12, 20), reload=86 / 30.0)}
H2 = {'BR': BR_W, 'Magnum': MG_W, 'Carbine': CC_W, 'Sniper': SN_W}
LR_RELOAD = 73 / 30.0


def h2_pace(w):
    """Halo 2's shot pace as the tick rule fires it (seconds a single shot / between bursts)."""
    return w['fire recovery'] or 1.0 / w['rps'][0]


BURSTS = [('Halo 4 own (Original)', gun(5.3333, 'plasma_fast', 30.0, 3, 0.3, 36, LR_RELOAD),
           '3000 wu/s, range 250, error 0.15 flat, aim 2.25/20 5/20, zoom 3x')]
SCOPED = [('Halo 4 own (Original)', gun(23.5, 'plasma_fast', 2.5, 1, 0.4, 12, LR_RELOAD),
           '3 rounds a shot (12 shots a magazine), error 0.15 -> 0.5')]
# PROVISIONAL, the BR (one hop, burst for burst): damage x 5.33/5.83 of H2 BR's, the burst spacing at H2's BR rate
# (15/s), recovery x H2 / H4 BR (0.26 / 0.3), mag 36 x 36/36, reload x H2 BR / H4 BR. The scoped shot by the SAME
# ratios (BR has no scoped mode: 23.5 x the damage ratio, recovery 0.4 x 0.26/0.3).
k = BR_W['upper'] / H4['BR']['dmg']
kr = BR_W['fire recovery'] / H4['BR']['rec']
kl = BR_W['reload'] / H4['BR']['reload']
BURSTS.append(('BR ratio (prov.)', gun(5.3333 * k, BR_W['general_damage'], BR_W['rps'][0], 3, 0.3 * kr,
                                     36 * BR_W['mag'] // 36, LR_RELOAD * kl),
               'x%.3f damage, %s, recovery x%.3f, reload x%.3f' % (k, BR_W['general_damage'], kr, kl)))
SCOPED.append(('BR ratio (prov.)', gun(23.5 * k, BR_W['general_damage'], 1 / (0.4 * kr), 1, 0.4 * kr,
                                     (36 * BR_W['mag'] // 36) // 3, LR_RELOAD * kl), 'the burst\'s ratios'))
# THE ONE-SHOT YARDSTICKS, per mode: a round / shot x H2 X / H4 X; the pace x H2's / H4's shot pace
for name in ('Magnum', 'Carbine', 'Sniper'):
    w2, h4 = H2[name], H4[name]
    kd = w2['upper'] / h4['dmg']
    kp = h2_pace(w2) / h4['rec']
    km = w2['mag'] / float(h4['mag'])
    mag = int(round(36 * km))
    BURSTS.append(('%s ratio (alt.)' % name, gun(5.3333 * kd, w2['general_damage'], 30.0, 3, 0.3 * kp, mag, LR_RELOAD),
                   'x%.3f damage, %s, recovery x%.3f, mag x%.2f' % (kd, w2['general_damage'], kp, km)))
    SCOPED.append(('%s ratio (alt.)' % name, gun(23.5 * kd, w2['general_damage'], 1 / (0.4 * kp), 1, 0.4 * kp,
                                                 mag // 3, LR_RELOAD),
                   'x%.3f damage, recovery x%.3f, mag %d = %d shots' % (kd, kp, mag, mag // 3)))


def show(name, w, note):
    fired = tc.tick_rate(w['rps'][0])
    b = int(w['shots per fire'][0])
    if b > 1:
        cycle = (b - 1) / fired + max(w['fire recovery'], 1.0 / fired)
        pace = 'burst %d at %g/s (fires %g/s) + recovery %.3f = cycle %.3f s, %.1f dps' % (
            b, w['rps'][0], fired, w['fire recovery'], cycle, w['upper'] * b / cycle)
    else:
        dt = max(w['fire recovery'], 1.0 / fired)
        pace = 'a shot every %.3f s (%.2f shots/s), %.1f dps' % (dt, 1 / dt, w['upper'] / dt)
    print('\n%s: %.2f %s; %s; mag %s shots, reload %.2f s; %s' % (name, w['upper'], w['general_damage'], pace,
                                                                 w['mag'], w['reload'], note))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s %4s rounds  %s s' % (label, n, None if t is None else round(t, 2)))


print('\n=========== THE BURST (unzoomed, barrel 0) ===========')
for s in BURSTS:
    show(*s)
print('\n=========== THE SCOPED SHOT (zoomed, barrel 1) ===========')
for s in SCOPED:
    show(*s)

print('\n=========== stock Halo 2 peers ===========')
for name, w in (('Battle Rifle', BR_W), ('Magnum', MG_W), ('Carbine (barrel 1)', CC_W), ('Sniper Rifle', SN_W)):
    show(name, w, '(stock)')
cat = rc.catalog_ports()
if 'DMR' in cat:
    _, path, fp, entry = rc.resolve('DMR', cat)
    for bal in (False, True):
        w, ex = rc.read('DMR', path, fp, entry, bal, {})
        w.pop('fire rule', None)
        show('DMR (port, %s)' % ('Balanced' if bal else 'Original'), w, 'vel %s range %s err %s' % (
            ex['vel'], ex['range'], ex['err']))
