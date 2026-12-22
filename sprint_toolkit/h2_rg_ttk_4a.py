"""Step 4a for the Halo 2 RAILGUN (C7, 2026-12-22): Halo 4's charged slug -- ONE `charge-with-magazine` trigger (primary
barrel 0 = an early release, NO projectile; secondary barrel 1 = the slug), charging 0.75 s, held charged up to 1.5 s
(_pve; MP 0.5) then `discharge`; magazine 1 (4 / 6), reload_empty 82 fr, fire recovery 0.6, heat 0.36 a round on the
early-release barrel only. The slug (storm_rail_gun_bolt_pve): 100 wu/s flat, no gravity, range 0 (unset); it STICKS
(material responses: default `attach`) and bursts 0.2 s later (timer 0.2). IMPACT 120 (`needle` category, no radius)
+ EXPLOSION 180 (`grenade`, radius 0.55 -> 1.0, AOE core 0.54, AI stun radius 2) = 300 on a direct hit. MP: 60 + 120,
radius 0.675 -> 1.0. The campaign twin is the source (Halo 1's C7: the _pve tag carries the AI entry).

Candidates side by side, the SLUG and the BLAST as separate rows (C3's per-mode way: one yardstick each if wanted):
  * Halo 4 own (Original);
  * ROCKET ratio (provisional, Halo 1's pick): slug x H2 rocket impact / H4 rocket impact (150 / 200), blast x
    explosion / explosion (200 / 240); pace, magazine and reload by the same pair;
  * FUEL ROD ratio (H2 Flak Cannon / H4 Fuel Rod Cannon): slug x 100 / 100, blast x 90 / 60;
  * SNIPER ratio for the slug (45 / 80) + the rocket's blast; BEAM RIFLE the same 45 / 80 (its group plasma_fast).
Peers: H2 Rocket Launcher, Sniper Rifle, Beam Rifle, Flak Cannon (Fuel Rod), the Spartan Laser port (Original +
Balanced).

Shots to kill: LEGENDARY, every hit DIRECT (slug on the unit + the full blast inside the core), shield first, the
breaking hit's overflow carried (ttk_common.shots_to_kill); the slug and the blast each through their own damage group.
HEAD: a slug in a group whose damage effect `can cause headshots` (the sniper's) kills on an empty shield at the head
(C6's assumption); Halo 4's slug has no headshot flag, the rocket's / fuel rod's damage none either -> head = body.
Time: the n-th shot lands at charge + (n-1) x (reload + charge) (a 1-round magazine reloads after every shot).

    python -u h2_rg_ttk_4a.py > reports/h2_railgun_4a.txt"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_common as tc
import ttk_halo2 as t2

g = t2.Globals({})
W = 'objects\\weapons\\'

# ---- targets: every rank the Railgun meets (character -> legendary vitality, the model's shield / body materials)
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
print('=========== targets (Legendary, matg dials) ===========')
for label, sh, bo, shm, bom in T:
    print('%-16s shield %6.1f (%s)  body %6.1f (%s)' % (label, sh, shm, bo, bom))
    for grp in (('explosion_large', ''), ('bullet_fast', 'sniper'), ('plasma_fast', 'sniper'), ('explosion_largw', '')):
        print('      %-24s shield x%-6g body x%g' % ('/'.join(x for x in grp if x),
                                                    g.multiplier(grp, shm)[0] if shm else 0, g.multiplier(grp, bom)[0]))

# ---- Halo 4 (h3_weapon_values --kit h4 + the H4EK exports, 2026-12-22)
H4 = {'Railgun': dict(slug=120.0, blast=180.0, charge=0.75, rec=0.6, mag=1, ammo=(4, 6), reload=82 / 30.0, vel=100.0,
                      radius=(0.55, 1.0), aim=(2.5, 25, 7.5, 25), err=(0.15, 0.8)),
      'Rocket': dict(slug=200.0, blast=240.0, rec=0.8, mag=2, ammo=(4, 6), reload=116 / 30.0, vel=(10.0, 20.0),
                     radius=(0.9, 2.5), aim=(5, 60, 10, 25)),
      'Fuel Rod': dict(slug=100.0, blast=60.0, rec=0.4, mag=5, ammo=(15, 20), reload=90 / 30.0, vel=(19.5, 8.45),
                       radius=(0.5, 2.25), aim=(4, 25, 8, 25)),
      'Sniper': dict(slug=80.0, rec=0.766667, mag=4, ammo=(12, 20), reload=86 / 30.0, vel=2799.0, aim=(1, 25, 2, 25)),
      'Beam Rifle': dict(slug=80.0, rec=0.4, vel=2799.0, aim=(1, 25, 2, 25))}
# ---- Halo 2 stock (H2EK, read 2026-12-22): direct hit = impact + detonation
H2 = {'Rocket': dict(slug=150.0, blast=200.0, sg=('explosion_large', ''), bg=('explosion_large', ''), rec=0.8, mag=2,
                     ammo=(4, 8), reload=5.0, vel=(8.0, 20.0), radius=(1.0, 2.0), aim=(5, 45, 0, 0)),
      'Fuel Rod': dict(slug=100.0, blast=90.0, sg=('explosion_large', ''), bg=('explosion_largw', ''), rec=0.4, mag=5,
                       ammo=(20, 30), reload=5.0, vel=(15.0, 6.5), radius=(0.5, 1.5), aim=(4, 25, 40, 1)),
      'Sniper': dict(slug=45.0, sg=('bullet_fast', 'sniper'), rec=0.5, mag=4, ammo=(12, 24), vel=1200.0),
      'Beam Rifle': dict(slug=45.0, sg=('plasma_fast', 'sniper'), rec=0.25, vel=1200.0)}
R = H4['Railgun']


def row(name, slug, sg, blast, bg, reload_s, note, head_ok=False, charge=0.75):
    return dict(name=name, slug=slug, sg=sg, blast=blast, bg=bg, reload=reload_s, note=note, head=head_ok,
                charge=charge)


ROWS = [row('Halo 4 own (Original)', R['slug'], ('explosion_large', ''), R['blast'], ('explosion_large', ''), R['reload'],
            '120 + 180 in the rocket\'s group; charge 0.75 s, hold 1.5 s; mag 1 (4 / 6); reload 2.73 s; 100 wu/s; '
            'radius 0.55-1.0; aim 2.5/25 7.5/25; error 0.15-0.8')]
r4, r2 = H4['Rocket'], H2['Rocket']
ks, kb = r2['slug'] / r4['slug'], r2['blast'] / r4['blast']
kr = r2['reload'] / r4['reload']
ROWS.append(row('ROCKET ratio (prov.)', R['slug'] * ks, r2['sg'], R['blast'] * kb, r2['bg'], R['reload'] * kr,
                'slug x%.3f (150/200), blast x%.4f (200/240); total %.1f (vs x350/440 on the sum: %.1f); recovery x1 '
                '(0.8/0.8); mag 1 x1; ammo 4 x4/4 = 4, 6 x8/6 = 8; reload x%.3f (5.0 s / 116 fr) = %.2f s; '
                'vel x1 (final 20/20); radius 0.55-1.0 x(1/0.9, 2/2.5) = 0.61-0.80 (inverted) -> x0.8 outer = '
                '0.44-0.80; autoaim range 25 x45/60 = 18.8; magnetism H2 rocket 0 (no ratio)' % (
                    ks, kb, R['slug'] * ks + R['blast'] * kb, 300 * 350 / 440.0, kr, R['reload'] * kr)))
f4, f2 = H4['Fuel Rod'], H2['Fuel Rod']
kfs, kfb, kfr = f2['slug'] / f4['slug'], f2['blast'] / f4['blast'], f2['reload'] / f4['reload']
ROWS.append(row('FUEL ROD ratio (alt.)', R['slug'] * kfs, f2['sg'], R['blast'] * kfb, ('explosion_large', ''),
                R['reload'] * kfr,
                'slug x%.2f (100/100), blast x%.2f (90/60); recovery x1 (0.4/0.4); reload x%.3f (5.0 s / 90 fr) = %.2f s; '
                'ammo 4 x20/15 = 5.3, 6 x30/20 = 9; radius x(1, 0.667) = 0.55-0.67. (H2 flak blast group is '
                'Bungie\'s typo explosion_largw: shown in the true group)' % (kfs, kfb, kfr, R['reload'] * kfr)))
s4, s2 = H4['Sniper'], H2['Sniper']
kss = s2['slug'] / s4['slug']
ROWS.append(row('SNIPER slug + ROCKET blast', R['slug'] * kss, s2['sg'], R['blast'] * kb, r2['bg'], R['reload'] * kr,
                'slug x%.4f (45/80) as a sniper bullet (headshots); blast x%.4f the rocket\'s; reload the rocket\'s' % (
                    kss, kb), head_ok=True))
ROWS.append(row('BEAM RIFLE slug + ROCKET blast', R['slug'] * kss, H2['Beam Rifle']['sg'], R['blast'] * kb, r2['bg'],
                R['reload'] * kr, 'slug x0.5625 (45/80) in plasma_fast / sniper; blast the rocket\'s', head_ok=True))
ROWS.append(row('SNIPER ratio on both (alt.)', R['slug'] * kss, s2['sg'], R['blast'] * kss, r2['bg'], R['reload'],
                'slug AND blast x0.5625 (45/80); reload x1 (H2 sniper reload by anim)', head_ok=True))


def per_hit(r, shm, bom):
    s_sh = r['slug'] * (g.multiplier(r['sg'], shm)[0] if shm else 0)
    s_bo = r['slug'] * g.multiplier(r['sg'], bom)[0]
    b_sh = r['blast'] * (g.multiplier(r['bg'], shm)[0] if shm else 0)
    b_bo = r['blast'] * g.multiplier(r['bg'], bom)[0]
    return s_sh + b_sh, s_bo + b_bo


def count(r, t):
    label, esh, ebo, shm, bom = t
    hs, hb = per_hit(r, shm if esh > 0 else None, bom)
    n, _ = tc.shots_to_kill(esh, ebo, hs, hb)
    head = n
    if r['head'] and esh > 0 and label.split()[0] in ('Elite', 'Brute', 'Grunt', 'Jackal'):
        k = int(math.ceil(esh / hs - 1e-9)) if hs > 0 else None
        head = k if (k is not None and k * hs - esh > 1e-6) else (k + 1 if k is not None else None)
        head = min(head, n) if n else head
    return n, head


def show(r):
    print('\n%s: slug %.2f %s + blast %.2f %s = %.2f a direct hit; charge %.2f s, reload %.2f s' % (
        r['name'], r['slug'], '/'.join(x for x in r['sg'] if x), r['blast'], '/'.join(x for x in r['bg'] if x),
        r['slug'] + r['blast'], r['charge'], r['reload']))
    print('   ' + r['note'])
    for t in T:
        n, head = count(r, t)
        tt = None if n is None else r['charge'] + (n - 1) * (r['reload'] + r['charge'])
        hs, hb = per_hit(r, t[3] if t[1] > 0 else None, t[4])
        print('     %-16s body %4s  head %4s  %7s s   (a hit: shield %.0f, body %.0f)' % (
            t[0], n, head, None if tt is None else '%.2f' % tt, hs, hb))


print('\n=========== CANDIDATES (direct hits) ===========')
for r in ROWS:
    show(r)

print('\n=========== BLAST ONLY (a near miss inside the core: the blast row alone) ===========')
for r in ROWS:
    print('%-32s' % r['name'] + '  '.join('%s %s' % (t[0].split(' (')[0][:12], count(dict(r, slug=0.0, head=False), t)[0])
                                         for t in T))

print('\n=========== stock Halo 2 peers (direct hits) ===========')
PEERS = [row('H2 Rocket Launcher', 150.0, ('explosion_large', ''), 200.0, ('explosion_large', ''), 5.0,
             '2 rockets 0.8 s apart, then reload 5.0 s; ammo 4 / 8; 8 -> 20 wu/s; radius 1-2', charge=0.0),
         row('H2 Flak Cannon (Fuel Rod)', 100.0, ('explosion_large', ''), 90.0, ('explosion_largw', ''), 5.0,
             '5 bolts 0.4 s apart; blast in Bungie\'s typo group explosion_largw (no table row = x1)', charge=0.0),
         row('H2 Sniper Rifle', 45.0, ('bullet_fast', 'sniper'), 0.0, ('', ''), 0.5, '4 rounds 0.5 s apart',
             head_ok=True, charge=0.0),
         row('H2 Beam Rifle', 45.0, ('plasma_fast', 'sniper'), 0.0, ('', ''), 0.25, 'heat 0.65 a shot', head_ok=True,
             charge=0.0),
         row('Spartan Laser port, Original', 570.0, ('explosion_large', 'all'), 0.0, ('', ''), 0.0,
             'Halo 3\'s 570 a beam, charge 2.5 s + vent 2.25 s', charge=2.5),
         row('Spartan Laser port, Balanced', 453.4, ('explosion_large', 'all'), 0.0, ('', ''), 0.0,
             'the Rocket ratio 453.4, charge 2.5 s + vent 2.25 s', charge=2.5)]
for r in PEERS:
    print('\n%s: %.1f + %.1f -- %s' % (r['name'], r['slug'], r['blast'], r['note']))
    print('     ' + '  '.join('%s %s/%s' % ((t[0][:14],) + count(r, t)) for t in T))

# ---- what a ONE-hit kill needs (explosion_large on both parts: shield x0.5, body x1; the overflow carried)
print('\n=========== a one-hit kill needs (direct hit, explosion_large, Legendary) ===========')
for t in T:
    label, esh, ebo, shm, bom = t
    ms = g.multiplier(('explosion_large', ''), shm)[0] if (shm and esh > 0) else 0
    mb = g.multiplier(('explosion_large', ''), bom)[0]
    need = (esh + ebo * ms / mb) / ms if ms else (ebo / mb if mb else float('inf'))
    print('%-16s >= %.1f a direct hit' % (label, need))
