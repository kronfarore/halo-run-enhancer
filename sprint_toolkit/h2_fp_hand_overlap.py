r"""Read-only: a Halo 2 port's first-person HAND AGAINST HAND, and a digit's turn measured against the gun AND the other hand
(the Sticky Detonator, C8 boots 2 / 2b -- promoted at the close-out re-check). h2_fp_hand_check measures hands against the
GUN; on a two-handed PISTOL grip the Arbiter's hands met each other: the left hand in the right hand's grip, and the Elite's
RIGHT pinky (a second thumb at the palm's base) pointing straight out through the left hand.

    python h2_fp_hand_overlap.py overlap <key> <species> <anim> [--wrist dx,dy,dz ...] [--step 10]
        the LEFT hand's vertices (hand + digits) inside the RIGHT hand's triangles (ray parity, h2_fp_hand_check.inside),
        summed over every --step'th frame, per left digit; --wrist moves the left hand rigidly in the gun's frame first (JMS
        units = cm) -- a stand-in for the species' retarget `hand_offset` (C8: 0, 0, -0.75 -> 645 -> 180 at idle)
    python h2_fp_hand_overlap.py swing <key> <species> <anim> <frame> [--hand r] [--digit pinky]
        one digit turned about its LOW joint around each gun-frame axis, 0-90 deg: how far it reaches LEFT (gun-frame y max,
        cm), its vertices inside the gun and inside the OTHER hand, and each axis in the HAND's frame -- the (axis, deg)
        h2_port_fp_anims `finger_turn` takes (C8: r_pinky about +z 60 deg: reach 3.6 -> 2.2, other hand 56 -> 11, gun 0)

<anim> is the file stem after 'first-person ' (idle, fire-1 var1, ...). The arms are the config's fp_anims species 'arms'
JMS, the gun the weapon_dir's render\*.jms, the frames the port's written source animations. Parity against an OPEN
sub-mesh (one hand's triangles) is a relative measure: compare shifts and species, not absolute counts.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h2_fp_hand_check as H  # noqa: E402
import h2_jms  # noqa: E402


def overlap(a):
    arms_p, _gun_p, adir = H.paths(a.key, a.species)
    arms = h2_jms.read(arms_p)
    mk = H._main_keys(arms)
    path = H.anim_file(adir, a.anim)
    n = H.read_jma(path, 0)[1]
    rset = set(i for i, k in enumerate(mk) if H._digit_of(k, 'r'))
    left = [i for i, k in enumerate(mk) if H._digit_of(k, 'l')]
    rtris = [t for _m, t in arms.tris if all(i in rset for i in t)]
    shifts = [tuple(float(c) for c in w.split(',')) for w in (a.wrist or ['0,0,0'])]
    for sh in shifts:
        tally = {}
        for f in range(0, n, a.step):
            pose = H.read_jma(path, f)[0]
            pv = H.posed_verts(arms, pose)
            d = np.array(H.qrot(pose['gun'][0], sh)) if 'gun' in pose else np.array(sh)
            tris = np.array([[pv[i] for i in t] for t in rtris])
            pts = np.array([pv[i] for i in left]) + d
            for i, hit in zip(left, H.inside(pts, tris)):
                if hit:
                    g = H._digit_of(mk[i], 'l')
                    tally[g] = tally.get(g, 0) + 1
        print('%-12s %-16s wrist %+.2f %+.2f %+.2f  left inside right (%d frames): %5d  %s'
              % (a.species, a.anim, sh[0], sh[1], sh[2], len(range(0, n, a.step)), sum(tally.values()),
                 ' '.join('%s %d' % kv for kv in sorted(tally.items()))))


def swing(a):
    arms_p, gun_p, adir = H.paths(a.key, a.species)
    arms, gun = h2_jms.read(arms_p), h2_jms.read(gun_p)
    pose, n = H.read_jma(H.anim_file(adir, a.anim), a.frame)
    mk = H._main_keys(arms)
    av = H.to_gun(pose, [p if p is not None else (0.0, 0.0, 0.0) for p in H.posed_verts(arms, pose)])
    gv = H.to_gun(pose, H.posed_verts(gun, pose))
    gtris = np.array([[gv[i] for i in t] for _m, t in gun.tris])
    other = 'l' if a.hand == 'r' else 'r'
    oset = set(i for i, k in enumerate(mk) if H._digit_of(k, other))
    otris = np.array([[av[i] for i in t] for _m, t in arms.tris if all(i in oset for i in t)])
    idx = [i for i, k in enumerate(mk) if k.startswith('%s_%s' % (a.hand, a.digit))]
    j = H.to_gun(pose, [pose['%s_%s_low' % (a.hand, a.digit)][1]])[0]
    hq, gq = pose[a.hand + '_hand'][0], pose['gun'][0]
    pts = av[idx]
    print('%s %s %s f%d: %s_%s, %d vertices, low joint (gun frame) %.2f %.2f %.2f, reach left (y max) %.2f'
          % (a.key, a.species, a.anim, min(a.frame, n - 1), a.hand, a.digit, len(idx), j[0], j[1], j[2], pts[:, 1].max()))
    for axis in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        hand_ax = H.qrot((hq[0], -hq[1], -hq[2], -hq[3]), H.qrot(gq, axis))
        cells = []
        for deg in (0, 15, 30, 45, 60, 75, 90):
            q = (pts - j) @ H._axis_rot(axis, deg).T + j
            cells.append('%2d: y%4.1f g%3d o%3d' % (deg, q[:, 1].max(), int(H.inside(q, gtris).sum()),
                                                    int(H.inside(q, otris).sum()) if len(otris) else -1))
        print('   gun axis %-11s %s   hand-frame axis (%.4f, %.4f, %.4f)' % (axis, '  '.join(cells), *hand_ax))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    o = sub.add_parser('overlap')
    o.add_argument('key')
    o.add_argument('species')
    o.add_argument('anim')
    o.add_argument('--wrist', action='append')
    o.add_argument('--step', type=int, default=10)
    s = sub.add_parser('swing')
    s.add_argument('key')
    s.add_argument('species')
    s.add_argument('anim')
    s.add_argument('frame', type=int)
    s.add_argument('--hand', choices=('l', 'r'), default='r')
    s.add_argument('--digit', default='pinky')
    a = ap.parse_args()
    overlap(a) if a.cmd == 'overlap' else swing(a)


if __name__ == '__main__':
    main()
