"""How much of a Halo 2 port's first-person HAND is INSIDE the gun, by SURFACE -- and the smallest wrist move + finger
turns that free it (the Incineration Cannon, C9 boot 3, 2026-12-29: 'The Arbiters hands are currently inside the weapon').

    python h2_fp_hand_fit.py depth <key> <species> <anim> [<anim>@f1,f2 ...] [--hand l|r|both]
        per digit: share of its surface inside the gun / how deep (95th percentile, JMS units ~ cm), sampled on the
        TRIANGLES. h2_fp_hand_check counts VERTICES: the Elite's coarse hand cuts through a gun with whole faces and few
        vertices, so its count can read lower than the Chief's while the hand is visibly in the gun (C9: 1926 against 4147).
        Approved Dervish grips at idle (Railgun, Binary Rifle, LightRifle, Scattershot): left 0-2.1 %, right 8.4-16.6 %.
    python h2_fp_hand_fit.py fit <key> <species> --hand l|r
        a distance field of the gun round the hand, a sweep of wrist moves (gun frame, up to 0.6 / 0.9 cm) and per digit of
        turns about its low joint (26 axes, 10-30 deg), scored by surface inside, distance off the gun and size of the change;
        prints the best three and the config values: `finger_turn` (already COMPOSED with the config's own turns) and
        `retarget.hand_offset` (wu). About half a minute a hand. LOOK at the result (h2_fp_hand_check views / eye).
Read-only: it writes no file."""
import argparse, itertools, math, os, sys

import numpy as np

import h2_fp_hand_check as hc
import h2_jms

def inside_dir(P, T, ax):
    o = [a for a in (0, 1, 2) if a != ax]
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    out = np.zeros(len(P), int)
    e1, e2 = (B - A)[:, o], (C - A)[:, o]; det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; ok = np.abs(det) > 1e-9
    A, e1, e2, det, B, C = A[ok], e1[ok], e2[ok], det[ok], B[ok], C[ok]
    for i in range(0, len(P), 200):
        p = P[i:i + 200]; d = p[:, None, :][:, :, o] - A[None][:, :, o]
        u = (d[..., 0] * e2[:, 1] - d[..., 1] * e2[:, 0]) / det; v = (e1[:, 0] * d[..., 1] - e1[:, 1] * d[..., 0]) / det
        h = (u >= 0) & (v >= 0) & (u + v <= 1); z = A[:, ax] + u * (B - A)[:, ax] + v * (C - A)[:, ax]
        out[i:i + 200] = ((h & (z > p[:, None, ax])).sum(1)) % 2
    return out
def inside3(P, T): return sum(inside_dir(P, T, a) for a in (0, 1, 2)) >= 2
def setup(key, species, side, anim, frame=0, n=1500, seed=1):
    ap, gp, ad = hc.paths(key, species); arms, gun = h2_jms.read(ap), h2_jms.read(gp)
    pose, _n = hc.read_jma(hc.anim_file(ad, anim), frame); main = hc._main_keys(arms)
    av = hc.to_gun(pose, [p if p is not None else (0, 0, 0) for p in hc.posed_verts(arms, pose)]); gv = hc.to_gun(pose, hc.posed_verts(gun, pose))
    tr = [(t, hc._digit_of(main[t[0]], side)) for _m, t in arms.tris]; tr = [(t, d) for t, d in tr if d]
    V = np.array([[av[i] for i in t] for t, _d in tr]); area = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1)
    rng = np.random.default_rng(seed); k = rng.choice(len(V), n, p=area / area.sum()); r = rng.random((n, 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]
    P = V[k, 0] + r[:, :1] * (V[k, 1] - V[k, 0]) + r[:, 1:] * (V[k, 2] - V[k, 0])
    T = np.array([[gv[i] for i in t] for _m, t in gun.tris])
    c = P.mean(0); near = np.linalg.norm(T.mean(1) - c, axis=1) < 40
    return P, np.array([tr[i][1] for i in k]), T, T[near], pose, av, gv, main
def surf(T, n=60000, seed=2):
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); rng = np.random.default_rng(seed)
    k = rng.choice(len(T), n, p=a / a.sum()); r = rng.random((n, 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]
    return T[k, 0] + r[:, :1] * (T[k, 1] - T[k, 0]) + r[:, 1:] * (T[k, 2] - T[k, 0])
def report(P, dig, T, S):
    from scipy.spatial import cKDTree
    ins = inside3(P, T); dep = np.zeros(len(P)); dep[ins] = cKDTree(S).query(P[ins])[0] if ins.any() else 0
    out = ['all %4.1f%% deep %.2f' % (100 * ins.mean(), np.percentile(dep[ins], 95) if ins.any() else 0)]
    for d in hc.DIGIT_RGB:
        m = dig == d
        if m.any(): out.append('%s %.0f%%/%.2f' % (d, 100 * ins[m].mean(), np.percentile(dep[m & ins], 95) if (m & ins).any() else 0))
    return '  '.join(out), ins, dep

from scipy.ndimage import distance_transform_edt, map_coordinates

H = 0.15
def field(T, lo, hi):
    n = np.ceil((hi - lo) / H).astype(int); g = [lo[a] + H * np.arange(n[a]) + 1e-4 * (a + 1) for a in range(3)]; vote = np.zeros(n, np.int8)
    for ax in range(3):
        o = [a for a in range(3) if a != ax]; cross = np.zeros([n[o[0]], n[o[1]], n[ax] + 1], np.int32)
        for t in T:
            q = t[:, o]; a0, a1 = q.min(0), q.max(0)
            i0, i1 = np.searchsorted(g[o[0]], [a0[0], a1[0]]); j0, j1 = np.searchsorted(g[o[1]], [a0[1], a1[1]])
            if i0 >= i1 or j0 >= j1: continue
            X, Y = np.meshgrid(g[o[0]][i0:i1], g[o[1]][j0:j1], indexing='ij'); e1, e2 = q[1] - q[0], q[2] - q[0]; det = e1[0] * e2[1] - e1[1] * e2[0]
            if abs(det) < 1e-9: continue
            dx, dy = X - q[0, 0], Y - q[0, 1]; u = (dx * e2[1] - dy * e2[0]) / det; v = (e1[0] * dy - e1[1] * dx) / det; h = (u >= 0) & (v >= 0) & (u + v <= 1)
            z = t[0, ax] + u * (t[1, ax] - t[0, ax]) + v * (t[2, ax] - t[0, ax]); I, J = np.nonzero(h)
            np.add.at(cross, (I + i0, J + j0, np.searchsorted(g[ax], z[h])), 1)          # points with g < z see it above
        above = cross.sum(2, keepdims=True) - np.cumsum(cross, 2)[:, :, :-1]            # crossings strictly above grid k
        vote += np.moveaxis((above % 2).astype(np.int8), 2, ax)
    ins = vote >= 2
    return (distance_transform_edt(~ins) - distance_transform_edt(ins)) * H
class Grip:
    def __init__(s, key, sp, side, anim='idle', frame=0, n=3000):
        P, s.dig, T, _Tn, s.pose, av, gv, main = setup(key, sp, side, anim, frame, n); s.P, s.side = P, side
        s.lo, hi = P.min(0) - 3, P.max(0) + 3; s.F = field(T, s.lo, hi)
        s.j = {d: hc.to_gun(s.pose, [s.pose['%s_%s_low' % (side, d)][1]])[0] for d in set(s.dig) - {'hand'}}
    def sdf(s, P): return map_coordinates(s.F, ((P - s.lo) / H).T, order=1, mode='nearest')
    def pts(s, d, w, turn=None):
        p = s.P[s.dig == d]
        if turn: p = (p - s.j[d]) @ hc._axis_rot(*turn).T + s.j[d]
        return p + np.asarray(w)
def cost(v): return np.maximum(-v, 0).mean() * 10 + 100 * (v < -0.1).mean() / 10
def near(v): return float(np.percentile(v, 15))
AX = [np.array(a, float) for a in itertools.product((-1, 0, 1), repeat=3) if any(a)]

def _q(ax, deg):
    v = np.array(ax, float) / np.linalg.norm(ax); h = math.radians(deg) / 2
    return (math.cos(h), *(math.sin(h) * v))


def config_values(key, sp, side, pose, w, turns):
    """The winner as config values: each turn's axis in the HAND's frame, composed onto the config's own finger_turn."""
    import importlib
    old = importlib.import_module('ports_h2.' + key).PORT['fp_anims']['species'][sp].get('finger_turn', {})
    hq, gq = pose[side + '_hand'][0], pose['gun'][0]
    for d, (ax, deg) in turns.items():
        n = '%s_%s' % (side, d)
        r = _q(hc.qrot((hq[0], -hq[1], -hq[2], -hq[3]), hc.qrot(gq, np.array(ax, float))), deg)
        if n in old:
            r = hc.qmul(r, _q(*old[n]))
        v = np.array(r[1:]) * (1 if r[0] >= 0 else -1); v /= np.linalg.norm(v)
        print("      finger_turn '%s': (%s, %.1f)," % (n, tuple(round(float(x), 4) for x in v), math.degrees(2 * math.acos(min(1.0, abs(r[0]))))))
    print("      retarget hand_offset '%s' ADD %s wu" % (side, tuple(round(x / 100.0, 4) for x in w)))


def fit(a):
    side = a.hand
    g = Grip(a.key, a.species, side)
    digs = [d for d in hc.DIGIT_RGB if (g.dig == d).any()]

    def show(t, G, w=(0, 0, 0), turns={}):
        print('%-26s' % t, '  '.join('%s %.0f%%/%.2f near %.2f' % (d, 100 * (v < 0).mean(), max(0, -v.min()), near(v))
              for d in hc.DIGIT_RGB if (G.dig == d).any() for v in [G.sdf(G.pts(d, w, turns.get(d)))]), flush=True)
    if a.species != 'masterchief':
        show('masterchief', Grip(a.key, 'masterchief', side))
    show(a.species + ' now', g)
    best = []
    for w in itertools.product(np.arange(-0.6, 0.61, 0.3), np.arange(-0.9, 0.91, 0.3), np.arange(-0.6, 0.61, 0.3)):
        v = g.sdf(g.pts('hand', w))
        tot, turns = cost(v) * 2 + 0.5 * np.linalg.norm(w) + 2 * max(0, near(v) - 0.15), {}
        for d in digs:
            if d == 'hand':
                continue
            opts = []
            for ax, dg in [(None, 0)] + [(x, k) for x in AX for k in (10, 20, 30)]:
                v = g.sdf(g.pts(d, w, (ax, dg) if dg else None))
                opts.append((cost(v) + 1.5 * max(0, near(v) - 0.15) + dg * 0.012, dg, None if ax is None else tuple(float(x) for x in ax)))
            b = min(opts, key=lambda t: t[0]); tot += b[0]
            if b[1]:
                turns[d] = (b[2], b[1])
        best.append((tot, tuple(round(float(x), 2) for x in w), turns))
    for t, w, tr in sorted(best, key=lambda t: t[0])[:3]:
        show('%.2f  wrist %s' % (t, w), g, w, tr)
        config_values(a.key, a.species, side, g.pose, w, tr)


def depth(a):
    for side in ('l', 'r') if a.hand == 'both' else (a.hand,):
        for an in a.anims or ['idle']:
            an, _s, fs = an.partition('@')
            for f in (fs or '0').split(','):
                P, dig, T, Tn, *_ = setup(a.key, a.species, side, an, int(f))
                print('%-12s %s %-16s f%-3s %s' % (a.species, side, an, f, report(P, dig, T, surf(Tn))[0]), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=('depth', 'fit')); ap.add_argument('key'); ap.add_argument('species'); ap.add_argument('anims', nargs='*')
    ap.add_argument('--hand', default='both', choices=('l', 'r', 'both'))
    a = ap.parse_args()
    if a.what == 'fit' and a.hand == 'both':
        ap.error('fit: one --hand at a time (l or r)')
    (fit if a.what == 'fit' else depth)(a)


if __name__ == '__main__':
    main()
