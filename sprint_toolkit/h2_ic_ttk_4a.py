"""Step 4a for the Halo 2 INCINERATION CANNON (C9, 2026-12-24): Halo 4's cluster launcher. ONE plain `latch` trigger, no
charge; magazine 1 (4 / 6), fire recovery 0.8 s, reload_empty 90 fr = 3.0 s; zoom 1.8x. THE SHELL: 21 wu/s flat, no
gravity, range 175, bursts on contact: IMPACT 200 (`collision`, no radius) + BURST 40..240 explosion_large over 0.75 ->
2.0 (core 0.75). THE CLUSTER: 0.2 s after the burst its effect throws 5 BOMBLETS at 5 wu/s (gravity x5, range 7, timer
0.6-1.0 s; they bounce off the world, detonate on a unit): each IMPACT 200 (the shell's own impact tag) on a unit it
touches + BURST 30..120 explosion_large over 0.61 -> 1.25 (core 0.6). No burn. The `_knight` twin differs in recovery
(2.0 s), ammo (8) and cosmetics only: same projectile and damage.

The parts are separate rows (shell impact, shell burst, ONE bomblet); then the whole cluster at 0 / 1 / 3 / 5 bomblets.
Candidates: Halo 4 own (Original); ROCKET ratio per part (provisional, Halo 1's pick); FUEL ROD ratio (alternative).
Peers: Halo 2's Rocket Launcher, Flak Cannon (Fuel Rod), the Railgun port.

Shots to kill: LEGENDARY, shield first, every part through its own damage group and its overflow carried into the body
at the body multiplier. Neither part can headshot (as both games' rockets): head = body everywhere, printed once.

    python -u h2_ic_ttk_4a.py > reports/h2_incineration_cannon_4a.txt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_halo2 as t2

g = t2.Globals({})
XL = ('explosion_large', '')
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
        except (Exception, SystemExit) as e:
            print('SKIPPED %s: %s' % (label, e))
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
    print('%-16s shield %6.1f (%s)  body %6.1f (%s)   explosion_large: shield x%g body x%g' % (
        label, sh, shm, bo, bom, g.multiplier(XL, shm)[0] if shm and sh else 0, g.multiplier(XL, bom)[0]))


def cand(name, imp, burst, low, b_imp, b_burst, b_low, rad, b_rad, reload_s, rec, ammo, note, vel, rng, aim):
    return dict(name=name, imp=imp, burst=burst, low=low, b_imp=b_imp, b_burst=b_burst, b_low=b_low, rad=rad, b_rad=b_rad,
                reload=reload_s, rec=rec, ammo=ammo, note=note, vel=vel, rng=rng, aim=aim)


# Halo 4 (h3_weapon_values --kit h4, h4_projectile_summary); Halo 2 stock (h2_tag_dump, 2026-12-24)
H4RL = dict(imp=200.0, burst=240.0, rad=(0.9, 2.5), reload=116 / 30.0, rec=0.8, ammo=(4, 6), vel=(10.0, 20.0), aim=60.0)
H2RL = dict(imp=150.0, burst=200.0, rad=(1.0, 2.0), reload=5.0, rec=0.8, ammo=(4, 8), vel=(8.0, 20.0), aim=45.0)
H4FR = dict(imp=100.0, burst=60.0, rad=(0.5, 2.25), reload=90 / 30.0, rec=0.4, ammo=(15, 20), vel=(19.5, 8.45), aim=25.0)
H2FR = dict(imp=100.0, burst=90.0, rad=(0.5, 1.5), reload=5.0, rec=0.4, ammo=(20, 30), vel=(15.0, 6.5), aim=25.0)
OWN = cand('Halo 4 own (Original)', 200.0, 240.0, 40.0, 200.0, 120.0, 30.0, (0.75, 2.0), (0.61, 1.25), 3.0, 0.8, (4, 6),
           'Halo 4\'s numbers', 21.0, 175.0, 60.0)


def ratio(name, a, b, note):
    ki, kb, kr = b['imp'] / a['imp'], b['burst'] / a['burst'], b['reload'] / a['reload']
    r0, r1 = b['rad'][0] / a['rad'][0], b['rad'][1] / a['rad'][1]
    return cand(name, 200.0 * ki, 240.0 * kb, 40.0 * kb, 200.0 * ki, 120.0 * kb, 30.0 * kb,
                (0.75 * r0, 2.0 * r1), (0.61 * r0, 1.25 * r1), 3.0 * kr, 0.8 * b['rec'] / a['rec'],
                (4 * b['ammo'][0] / a['ammo'][0], 6 * b['ammo'][1] / a['ammo'][1]),
                note + ' -- impact x%.4f, burst x%.4f, radius x%.3f / x%.3f, reload x%.3f' % (ki, kb, r0, r1, kr),
                21.0 * b['vel'][1] / a['vel'][1], 175.0, 60.0 * b['aim'] / a['aim'])


ROWS = [OWN, ratio('ROCKET ratio (provisional)', H4RL, H2RL, 'H2 rocket / H4 rocket'),
        ratio('FUEL ROD ratio (alt.)', H4FR, H2FR, 'H2 Flak Cannon / H4 Fuel Rod')]


def shells(parts, t, limit=60):
    """Shells until the target dies; one shell = its parts in order [(damage, group)], overflow carried."""
    label, sh, bo, shm, bom = t
    s, b = float(sh), float(bo)
    for n in range(1, limit + 1):
        for dmg, grp in parts:
            ms = g.multiplier(grp, shm)[0] if (shm and sh > 0) else 0.0
            mb = g.multiplier(grp, bom)[0]
            if s > 1e-9:
                if ms <= 0:
                    continue
                if dmg * ms < s:
                    s -= dmg * ms
                    continue
                dmg -= s / ms
                s = 0.0
            b -= dmg * mb
            if b <= 1e-9:
                return n
    return None


def cell(n, r):
    return '-' if n is None else ('1' if n == 1 else '%d (%.1f s)' % (n, (n - 1) * max(r['reload'], r['rec'])))


print('\n=========== CANDIDATE VALUES (parts as separate rows) ===========')
for r in ROWS:
    print('\n%s: %s' % (r['name'], r['note']))
    print('   shell impact  %6.1f' % r['imp'])
    print('   shell burst   %6.1f .. %.1f over %.3f -> %.3f wu      = %.1f a direct hit' % (
        r['low'], r['burst'], r['rad'][0], r['rad'][1], r['imp'] + r['burst']))
    print('   ONE bomblet   %6.1f on a touched unit + %.1f .. %.1f over %.3f -> %.3f = %.1f touching, %.1f bursting beside' % (
        r['b_imp'], r['b_low'], r['b_burst'], r['b_rad'][0], r['b_rad'][1], r['b_imp'] + r['b_burst'], r['b_burst']))
    for k in (0, 1, 3, 5):
        print('   shell + %d bomblets  touching %7.1f   bursting beside %7.1f' % (
            k, r['imp'] + r['burst'] + k * (r['b_imp'] + r['b_burst']), r['imp'] + r['burst'] + k * r['b_burst']))
    print('   magazine 1 (%.1f / %.1f)  recovery %.2f s  reload %.2f s  speed %.1f wu/s  range %.0f  autoaim range %.0f' % (
        r['ammo'][0], r['ammo'][1], r['rec'], r['reload'], r['vel'], r['rng'], r['aim']))

for r in ROWS:
    sh, bu, bt = [(r['imp'], XL), (r['burst'], XL)], [(r['burst'], XL)], [(r['b_imp'], XL), (r['b_burst'], XL)]
    bb = [(r['b_burst'], XL)]
    print('\n=========== %s: SHELLS to kill (n-th shell at (n-1) x %.2f s) ===========' % (r['name'], max(r['reload'], r['rec'])))
    print('%-16s %-11s %-11s | %-11s %-11s %-11s | %-11s %-11s | %-9s %-9s' % (
        'body = head', 'shell hit', 'burst only', '+1 beside', '+3 beside', '+5 beside', '+1 touching', '+3 touching',
        '1 bombl.', '5 bombl.'))
    for t in T:
        print('%-16s %-11s %-11s | %-11s %-11s %-11s | %-11s %-11s | %-9s %-9s' % (
            (t[0],) + tuple(cell(shells(p, t), r) for p in (sh, bu, sh + bb, sh + bb * 3, sh + bb * 5, sh + bt, sh + bt * 3))
            + tuple(str(shells(p, t) or '-') for p in (bb, bb * 5))))
print('   (1 bombl. / 5 bombl. = volleys of that many bomblet BURSTS alone, no shell)')

print('\n=========== PEERS (direct hits, shots to kill) ===========')
for name, parts, note in (
        ('H2 Rocket Launcher', [(150.0, XL), (200.0, XL)], '2 a magazine 0.8 s apart, reload 5.0 s'),
        ('H2 Flak Cannon (Fuel Rod)', [(100.0, XL), (90.0, ('explosion_largw', ''))], '5 a magazine 0.4 s apart, reload 5.0 s'),
        ('Railgun port, Original', [(120.0, XL), (180.0, XL)], '1 a magazine, charge 0.75 s, reload 2.73 s'),
        ('Railgun port, Balanced', [(90.0, XL), (150.0, XL)], '1 a magazine, charge 0.75 s, reload 3.53 s')):
    print('%-28s %5.0f  %s' % (name, sum(p[0] for p in parts), note))
    print('      ' + '  '.join('%s %s' % (t[0], shells(parts, t)) for t in T))

print('\n=========== a one-shell kill needs (explosion_large, overflow carried) ===========')
for label, sh, bo, shm, bom in T:
    ms = g.multiplier(XL, shm)[0] if shm and sh > 0 else 0
    print('%-16s >= %.1f' % (label, (sh / ms if ms else 0) + bo / g.multiplier(XL, bom)[0]))
