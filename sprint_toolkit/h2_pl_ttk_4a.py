"""Step 4a / 5b for the Halo 2 PLASMA LAUNCHER (B6, 2026-11-29): bolts to kill, Halo 2 legendary, each part through its
own damage group, shield first (h2_cr_ttk_4a.py's model). A FREE bolt = impact + the full free burst (the core); a
STUCK bolt = impact + the stuck damage on the victim. Paces: a TAP every `tap` seconds (the charged pair's barrel 0,
its recovery = Reach's single-bolt cycle 0.75 s hold + 0.2 s recovery), a VOLLEY = 4 bolts after the 3.0 s charge,
then the 4-bolt burst at the reset rule (4.75/s -> a bolt every ceil(30 / 4.75) = 7 ticks). Cited by
reports/h2_plasma_launcher_4a.md.

    python h2_pl_ttk_4a.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_halo2 as t2
import h2_role_compare as rc

g = t2.Globals({})
T = rc.enemies(g)

GROUPS = ('collision', 'explosion_small', 'explosion_attached', 'explosion_large', 'explosion_largw', 'bullet_fast')
for label, sh, bo, shm, bom in T:
    print('%-12s shield %6.1f (%s)  body %6.1f (%s)' % (label, sh, shm, bo, bom))
    for grp in GROUPS:
        print('     %-18s shield x%-6g body x%g' % (grp, g.multiplier((grp,), shm)[0] if shm else 0,
                                                     g.multiplier((grp,), bom)[0]))

hm = t2.Tag(r'objects\characters\hunter\hunter.model', {})
print('\nHunter materials (model):')
for i in range(hm.count('materials')):
    m = hm.s('materials/[%d]/global material name' % i, False)
    n = hm.s('materials/[%d]/material name' % i, False)
    print('   %-22s %-24s ' % (n, m) + '  '.join('%s x%g' % (grp, g.multiplier((grp,), m)[0])
                                                for grp in ('explosion_small', 'explosion_attached', 'explosion_large')))

# (name, impact, impact group, free blast, blast group, stuck parts [(dmg, group)], tap s, volley bolts)
# stuck parts = what the stuck victim takes besides the impact
SETS = [
    ('Reach own (Original)', 2.0, 'collision', 175.0, 'explosion_small', [(300.0, 'explosion_small')], 0.95, 4),
    ('PG + RL holes (prov.)', 0.0, 'collision', 84.0, 'explosion_small',
     [(84.0, 'explosion_small'), (342.86, 'explosion_attached')], 0.95, 4),
    ('PG, Reach groups', 0.0, 'collision', 84.0, 'explosion_small',
     [(84.0, 'explosion_small'), (342.86, 'explosion_small')], 0.95, 4),
    ('Rocket ratio', 1.5, 'collision', 145.83, 'explosion_small', [(250.0, 'explosion_small')], 0.95, 4),
    ('Fuel Rod ratio', 2.0, 'collision', 262.5, 'explosion_small', [(450.0, 'explosion_small')], 0.95, 4),
]
PEERS = [
    # (name, parts per shot, seconds a shot, magazine, reload s)
    ('Rocket (H2)', [(150, 'explosion_large'), (200, 'explosion_large')], 0.8, 2, 5.0),
    ('Fuel Rod (H2)', [(100, 'explosion_large'), (90, 'explosion_largw')], 0.4, 5, 5.0),
    ('Brute Shot (H2)', [(20, 'bullet_fast'), (50, 'explosion_small')], 0.3, 4, 2.0),
    ('Plasma grenade (H2) free', [(120, 'explosion_small')], None, 0, 0),
    ('Plasma grenade (H2) stuck', [(120, 'explosion_small'), (400, 'explosion_attached')], None, 0, 0),
]


def hits(sh, bo, shm, bom, parts):
    """parts: [(damage, group)] per hit; shield first, the overflow does not carry (Halo 2)."""
    n, s, b = 0, sh, bo
    while n < 80:
        n += 1
        for d, grp in parts:
            if s > 0 and shm:
                s -= d * g.multiplier((grp,), shm)[0]
                if s > 0:
                    continue
                s = 0
                continue
            b -= d * g.multiplier((grp,), bom)[0]
        if b <= 0:
            return n
    return None


def tick(x):
    return math.ceil(round(x * 30.0, 6)) / 30.0


def tap_s(n, tap):
    return None if n is None else (n - 1) * tick(tap)


def volley_s(n, bolts, charge=3.0, rate=4.75, recovery=0.2):
    """first volley released at `charge`; bolts 7 ticks apart; the next charge after the last bolt + recovery."""
    if n is None:
        return None
    step = tick(1.0 / rate)
    full, rest = divmod(n - 1, bolts)
    cycle = charge + (bolts - 1) * step + tick(recovery)
    return charge + full * cycle + rest * step


print()
hdr = ''.join('%18s' % t[0] for t in T)
print('%-28s' % 'FREE bolts to kill / tap s' + hdr)
for name, imp, ig, bl, bg, st, tap, vb in SETS:
    cells = []
    for _, sh, bo, shm, bom in T:
        n = hits(sh, bo, shm, bom, [(imp, ig), (bl, bg)])
        t = tap_s(n, tap)
        cells.append('%s / %s' % (n, '%.2f s' % t if t is not None else '-'))
    print('%-28s' % name + ''.join('%18s' % c for c in cells))
print('%-28s' % 'FREE bolts, as VOLLEYS (s)' + hdr)
for name, imp, ig, bl, bg, st, tap, vb in SETS:
    cells = []
    for _, sh, bo, shm, bom in T:
        n = hits(sh, bo, shm, bom, [(imp, ig), (bl, bg)])
        t = volley_s(n, vb)
        cells.append('%s / %s' % (n, '%.2f s' % t if t is not None else '-'))
    print('%-28s' % name + ''.join('%18s' % c for c in cells))
print('%-28s' % 'STUCK bolts to kill' + hdr)
for name, imp, ig, bl, bg, st, tap, vb in SETS:
    print('%-28s' % name + ''.join('%18s' % hits(sh, bo, shm, bom, [(imp, ig)] + st) for _, sh, bo, shm, bom in T))
print('%-28s' % 'PEERS hits / s' + hdr)
for name, parts, rec, mag, rl in PEERS:
    cells = []
    for _, sh, bo, shm, bom in T:
        n = hits(sh, bo, shm, bom, parts)
        if rec is None or n is None:
            cells.append('%s' % n)
            continue
        reloads = (n - 1) // mag
        t = (n - 1 - reloads) * tick(rec) + reloads * rl
        cells.append('%s / %.2f s' % (n, t))
    print('%-28s' % name + ''.join('%18s' % c for c in cells))
