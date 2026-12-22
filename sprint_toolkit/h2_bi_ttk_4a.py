"""Step 4a for the Halo 2 BINARY RIFLE (C6, 2026-12-20): Halo 4's Forerunner sniper -- ONE latch trigger, ONE barrel,
129 `sniper` a shot (storm_forerunner_sniper_rifle_bullet, a `headshot` label), recovery 1.0 s, magazine 2 (6 / 8),
reload 86 / 71 fr (empty / full), 2799 wu/s, range 500, zoom 2 levels (4x, 10x), error 4 deg hip / 0.4 scoped (`iron
sights modifiers` 0.1). Candidates side by side: Halo 4's own (Original), the SNIPER RIFLE ratio (provisional, Halo
1's pick: H2 value = H2 Sniper x Binary / H4 Sniper), the BEAM RIFLE ratio (alternative: H2 Beam Rifle x Binary / H4
Beam Rifle -- both heat weapons with no magazine, so the magazine has no ratio: the Sniper's rows), the ROCKET
LAUNCHER ratio (alternative: the explosion's damage, H2 rocket 150 / H4 rocket 240; pace and magazine by the same
pair). Stock peers: Sniper Rifle, Beam Rifle, Rocket Launcher, the Spartan Laser port (Original + Balanced).

Every row fires under Halo 2's MEASURED 30 Hz reset rule (ttk_halo2.sim_player), LEGENDARY, every shot hitting,
shield first. BODY shots by h2_role_compare.ttk (the breaking shot's overflow carries into the body). HEAD shots:
Halo 2's head damage section is `headshottable` (Elite, Brute, Grunt, Jackal) and the Sniper's / Beam Rifle's damage
effects `can cause headshots`: a head hit on an EMPTY shield kills at once (the stated assumption, not measured
here: the shot that breaks the shield counts as the kill only when it overflows). The Brute's helmet (its own
section, 10 %) comes off first. Cited by reports/h2_binary_rifle_4a.md.

    python -u h2_bi_ttk_4a.py > reports/h2_binary_rifle_4a.txt"""
import math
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
    for grp in (('bullet_fast', 'sniper'), ('plasma_fast', 'sniper'), ('explosion_large', '')):
        print('     %-26s shield x%-6g body x%g' % ('/'.join(grp), g.multiplier(grp, shm)[0] if shm else 0,
                                                    g.multiplier(grp, bom)[0]))


def gun(dmg, general, specific, recovery, mag, reload_s, heat=None):
    w = {'rps': [1.0 / recovery] * 2, 'accel': 0.0, 'shots per fire': [0.0, 0.0], 'fire recovery': 0.0,
         'heat per round': 0.0, 'overheated threshold': 1.0, 'heat recovery threshold': 0.0, 'heat loss': 0.0,
         'overheated heat loss': 0.0, 'mag': mag, 'reload': reload_s, 'upper': dmg, 'projectiles per shot': 1.0,
         'general_damage': general, 'specific_damage': specific, 'age': 0.0}
    if heat:
        w.update(heat)
        w['mag'], w['reload'] = 0, 0.0
    return w


def read_stock(name):
    path, fp = rc.STOCK[name]
    path = path if path.startswith('objects') else rc.W + path
    w, ex = rc.read(name, path, (rc.FP + fp + '.model_animation_graph') if fp else None, None, False, {})
    w.pop('fire rule', None)       # a latch pace: the 30 Hz rule (recovery in whole ticks)
    tag = t2.Tag(path + '.weapon', {})
    ex['zoom'] = (tag.f('magnification levels'), tag.pair('magnification range'))
    ex['mag_aa'] = (tag.f("magnetism angle'"), tag.f("magnetism range'"))
    ex['recovery'] = tag.f('barrels/[0]/fire recovery time')
    return w, ex


SN_W, SN_EX = read_stock('Sniper Rifle')
BR_W, BR_EX = read_stock('Beam Rifle')
RL_W, RL_EX = read_stock('Rocket Launcher')
for n, w, ex in (('Sniper', SN_W, SN_EX), ('Beam Rifle', BR_W, BR_EX), ('Rocket', RL_W, RL_EX)):
    print('\nH2 %s: %g %s/%s, recovery %g (rate %s), mag %s, ammo %s/%s, reload %.2f s (%s), heat %g loss %g/%g, '
          'vel %s, range %s, err %s, autoaim %s, magnetism %s, zoom %s' % (
              n, w['upper'], w['general_damage'], w['specific_damage'], ex['recovery'], w['rps'], w['mag'],
              ex['initial'], ex['carry'], w['reload'], w.get('reload source', '').split(' :: ')[-1].split(' ')[-1],
              w['heat per round'], w['heat loss'], w['overheated heat loss'], ex['vel'], ex['range'], ex['err'],
              ex['aa'], ex['mag_aa'], ex['zoom']))

# --- Halo 4 (h3_weapon_values --kit h4, 2026-12-20; storm_* tags of H4EK)
# Binary Rifle: 129 sniper, recovery 1.0, mag 2 (6 / 8), reload_empty 86 fr / reload_full 71, 2799 wu/s, range 500,
#   zoom 2 (4, 10), aim struct 1/10 4/14 (mode block: unzoomed none, zoomed 1/25 1.6/25), error 4 (x0.1 zoomed).
# Sniper: 80 sniper, recovery 0.766667, mag 4 (12 / 20), reload_empty 86 fr, 2799, 500, zoom 2 (4, 9), aim 1/10 4/14,
#   error 0.05.
# Beam Rifle: 80 plasma_fast, recovery 0.4, heat 0.65 a round, loss 0.575 / 0.3 overheated, recovery threshold 0.1,
#   battery 0.1 a round (10 shots), 2799, 500, zoom 2 (3.5, 9.5), aim 5/15 10/20.
# Rocket Launcher: impact 200 collision + explosion 240 (radius 0.9 - 2.5), recovery 0.8, mag 2 (4 / 6), 10 -> 20
#   wu/s, range 175, zoom 1 (1.8).
H4 = {'Binary': dict(dmg=129.0, rec=1.0, mag=2, ammo=(6, 8), reload=86 / 30.0),
      'Sniper': dict(dmg=80.0, rec=0.766667, mag=4, ammo=(12, 20), reload=86 / 30.0),
      'Beam Rifle': dict(dmg=80.0, rec=0.4),
      'Rocket': dict(dmg=240.0, rec=0.8, mag=2, ammo=(4, 6))}
B = H4['Binary']

ROWS = []
ROWS.append(('Halo 4 own (Original)', gun(129.0, 'bullet_fast', 'sniper', 1.0, 2, B['reload']),
             '129 a shot in the H2 Sniper\'s groups (bullet_fast / sniper), 1.0 s, mag 2 (6/8), reload 2.87 s, '
             '2799 wu/s, range 500, zoom 4x / 10x, error 4 hip'))
# PROVISIONAL: x H2 Sniper / H4 Sniper on every value
s = H4['Sniper']
kd = SN_W['upper'] / s['dmg']
kp = SN_EX['recovery'] / s['rec']
mag = int(round(SN_W['mag'] * B['mag'] / float(s['mag'])))
ammo = (SN_EX['initial'] * B['ammo'][0] / s['ammo'][0], SN_EX['carry'] * B['ammo'][1] / s['ammo'][1])
rl = SN_W['reload'] * B['reload'] / s['reload']
zoom = (SN_EX['zoom'][1][0] * 4 / 4.0, SN_EX['zoom'][1][1] * 10 / 9.0)
ROWS.append(('Sniper ratio (prov.)', gun(B['dmg'] * kd, SN_W['general_damage'], SN_W['specific_damage'], B['rec'] * kp,
                                         mag, rl),
             'x%.4f damage = %.2f, recovery 1.0 x %g/%g = %.3f, mag %d (ammo %.1f / %.1f), reload %.2f s, vel %s x1, '
             'range %s x1, zoom %.2fx / %.2fx, aim the H2 Sniper\'s (H4 aim struct equal)' % (
                 kd, B['dmg'] * kd, SN_EX['recovery'], s['rec'], B['rec'] * kp, mag, ammo[0], ammo[1], rl,
                 SN_EX['vel'][0], SN_EX['range'], zoom[0], zoom[1])))
# ALTERNATIVE: x H2 Beam Rifle / H4 Beam Rifle -- damage and pace; NO magazine (both heat weapons): the Sniper's rows
b = H4['Beam Rifle']
kd_b = BR_W['upper'] / b['dmg']
kp_b = BR_EX['recovery'] / b['rec']
ROWS.append(('Beam Rifle ratio (alt.)', gun(B['dmg'] * kd_b, BR_W['general_damage'], BR_W['specific_damage'],
                                            B['rec'] * kp_b, mag, rl),
             'x%.4f damage = %.2f (%s), recovery 1.0 x %g/%g = %.3f; magazine: no ratio (heat on both sides) -> the '
             'Sniper ratio\'s %d, reload %.2f s' % (kd_b, B['dmg'] * kd_b, BR_W['general_damage'], BR_EX['recovery'],
                                                    b['rec'], B['rec'] * kp_b, mag, rl)))
# ALTERNATIVE: x H2 Rocket / H4 Rocket -- the explosion (150 / 240), pace 0.8 / 0.8, mag 2 / 2
r = H4['Rocket']
kd_r = RL_W['upper'] / r['dmg']
kp_r = RL_EX['recovery'] / r['rec']
mag_r = int(round(RL_W['mag'] * B['mag'] / float(r['mag'])))
ROWS.append(('Rocket ratio (alt.)', gun(B['dmg'] * kd_r, 'bullet_fast', 'sniper', B['rec'] * kp_r, mag_r, rl),
             'x%.4f damage = %.2f (the explosion 150/240; kept a sniper bullet), recovery x%.3f, mag %d' % (
                 kd_r, B['dmg'] * kd_r, kp_r, mag_r)))


def head(w):
    """Hits to a head kill: the shield first (body hits), then the head on an empty shield = 1 hit; the breaking
    hit counts as the kill when it overflows (stated assumption)."""
    groups = (w['general_damage'], w['specific_damage'])
    out = []
    for label, esh, ebo, shm, bom in T:
        if esh <= 0:
            out.append((label, 1))
            continue
        hit = w['upper'] * g.multiplier(groups, shm)[0]
        n = int(math.ceil(esh / hit - 1e-9))
        over = n * hit - esh > 1e-6
        out.append((label, n if over else n + 1))
    return out


def show(name, w, note):
    dt = max(w['fire recovery'], 1.0 / tc.tick_rate(w['rps'][0]))
    print('\n%s: %.2f %s/%s; a shot every %.3f s (%.2f/s), %.1f dps; mag %s, reload %.2f s; %s' % (
        name, w['upper'], w['general_damage'], w['specific_damage'], dt, 1 / dt, w['upper'] / dt, w['mag'],
        w['reload'], note))
    hd = dict(head(w))
    for label, n, t in rc.ttk(g, T, w):
        print('     %-12s body %4s shots  %6s s   head %s' % (label, n, None if t is None else round(t, 2),
                                                             hd[label]))


print('\n=========== CANDIDATES ===========')
for row in ROWS:
    show(*row)

print('\n=========== stock Halo 2 peers ===========')
for name, w in (('Sniper Rifle', SN_W), ('Beam Rifle', BR_W), ('Rocket Launcher (explosion only)', RL_W)):
    show(name, w, '(stock)')
cat = rc.catalog_ports()
if 'Spartan Laser' in cat:
    _, path, fp, entry = rc.resolve('Spartan Laser', cat)
    for bal in (False, True):
        w, ex = rc.read('Spartan Laser', path, fp, entry, bal, {})
        w.pop('fire rule', None)
        show('Spartan Laser (port, %s)' % ('Balanced' if bal else 'Original'), w, 'charge %s s, vel %s range %s' % (
            w.get('charge'), ex['vel'], ex['range']))


# ---- the one-hit kill per Elite rank (reports/h2_binary_rifle_4a.md's table; promoted from the 4a scratch work at the
# close-out re-check, 2026-12-22): body / head hits for Original 129, the Sniper ratio 72.5625 and the stock Sniper 45, and
# the damage one BODY shot needs (shield x the sniper groups' shield multiplier, the body's overflow carried)
print('\n=========== the one-hit kill per Elite rank (Legendary, bullet_fast / sniper) ===========')
_G = ('bullet_fast', 'sniper')
_MSH = g.multiplier(_G, 'energy_shield_thin_cov_elite')[0]
_MB = g.multiplier(_G, 'hard_metal_thin_cov_elite')[0]
for _c in ('elite', 'elite_major', 'elite_ultra', 'elite_specops', 'elite_stealth', 'elite_zealot', 'elite_honor_guard'):
    _ch = t2.char_chain('objects\\characters\\elite\\ai\\' + _c, {})
    _vt, _vp = t2.char_vitality(_ch)
    _sh = _vt.f(_vp + 'legendary shield vitality') * g.dial['enemy shield']
    _bo = _vt.f(_vp + 'legendary body vitality') * g.dial['enemy vitality']
    _cells = []
    for _d in (129.0, 72.5625, 45.0):
        _n, _ = tc.shots_to_kill(_sh, _bo, _d * _MSH, _d * _MB)
        _ns = int(math.ceil(_sh / (_d * _MSH) - 1e-9))
        _cells.append('%g: body %s head %s' % (_d, _n, _ns if _ns * _d * _MSH - _sh > 1e-6 else _ns + 1))
    print('%-18s shield %6.1f body %5.1f | %s | one body shot needs >= %.1f'
          % (_c, _sh, _bo, ' | '.join(_cells), (_sh + _bo * _MSH / _MB) / _MSH))

# the head sections the HEAD counts assume (each enemy model's `new damage info` damage sections)
print('\n=========== head damage sections (`headshottable`) ===========')
for _label, _cpath, _bm in rc.ENEMIES:
    _chain = t2.char_chain(_cpath, {})
    _model = t2.Tag(_chain[0].s('unit') + '.biped', {}).s('model') + '.model'
    _mt = t2.Tag(_model, {})
    _secs = []
    for _i in range(_mt.count('new damage info/[0]/damage sections')):
        _b = 'new damage info/[0]/damage sections/[%d]/' % _i
        _secs.append('%s (%s)' % (_mt.s(_b + 'name', False), _mt.s(_b + 'flags', False)))
    print('%-12s %s' % (_label, '; '.join(_secs)))
