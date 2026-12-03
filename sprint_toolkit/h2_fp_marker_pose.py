r"""A Halo 2 port's FP gun marker posed in the first-person view, against the posed front of the barrel.

    python h2_fp_marker_pose.py <key> [--marker primary_trigger] [--anims idle,fire-1 var1,posing var1] [--front 1.0]

Per species: the marker in view space (forward, left, up; wu -- what a barrel's `first person offset` is measured
in) for frame 0 of each source animation, and the extent / centre of the FP JMS vertices within --front JMS units
(cm) of the gun's front, posed the same way, with the nodes those vertices follow. From h2_fp_hand_check's pose.

The Focus Rifle (B7, 2026-12-03): primary_trigger sat dead centre on the barrel front (marker up -6.72 cm vs the
front -8.17 .. -4.62, both species, idle / fire / posing), yet the LIQUID arc drawn from it started 'a bit below the
muzzle' in game -- an engine-side offset of the arc, measured by poke (h2_map_poke.py) at +0.03 wu and given to the
arc's own marker (h2_port_geometry `marker_copies`). This tool proves the model side; it cannot see that offset.
The barrel's `first person offset` = the marker's posed view position: it starts the shot's trace, nothing drawn.
"""
import argparse
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_fp_hand_check as H  # noqa: E402
import h2_jms  # noqa: E402


def marker_pose(gun, keys, pose, mk):
    n = gun.nodes[mk.node]
    qb, tb = (n.rot[3], n.rot[0], n.rot[1], n.rot[2]), n.pos
    qp, tp = pose[keys[mk.node]]
    d = H.qrot(H.qmul(qp, (qb[0], -qb[1], -qb[2], -qb[3])), [mk.pos[j] - tb[j] for j in range(3)])
    return np.array([tp[j] + d[j] for j in range(3)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('--marker', default='primary_trigger')
    ap.add_argument('--anims', default='idle,fire-1 var1,posing var1')
    ap.add_argument('--front', type=float, default=1.0)
    a = ap.parse_args()
    for species in ('masterchief', 'dervish'):
        try:
            _arms, gun_p, adir = H.paths(a.key, species)
        except SystemExit as e:
            print(species, 'skip:', e)
            continue
        gun = h2_jms.read(gun_p)
        keys = [H.key(n.name) for n in gun.nodes]
        mks = [m for m in gun.markers if m.name == a.marker]
        if not mks:
            raise SystemExit('%s: no marker %r in %s' % (a.key, a.marker, gun_p))
        xs = np.array([v.pos[0] for v in gun.verts])
        front = [i for i, v in enumerate(gun.verts) if v.pos[0] > xs.max() - a.front]
        main_nodes = Counter(keys[max(gun.verts[i].influences, key=lambda t: t[1])[0]] for i in front)
        print('%s  %s (%d front vertices on %s)' % (species, os.path.basename(gun_p), len(front), dict(main_nodes)))
        for an in [s.strip() for s in a.anims.split(',') if s.strip()]:
            try:
                f = H.anim_file(adir, an)
            except SystemExit:
                print('   %-14s (no source animation)' % an)
                continue
            pose, _n = H.read_jma(f, 0)
            P = H.posed_verts(gun, pose)
            fp = np.array([P[i] for i in front])
            mw = marker_pose(gun, keys, pose, mks[0])
            c = (fp.min(0) + fp.max(0)) / 2
            print('   %-14s %s view (wu) %.3f %.3f %.3f | front up %.2f .. %.2f cm, centre %.2f; marker %+.2f cm from it'
                  % (an, a.marker, *(mw / 100.0), fp[:, 2].min(), fp[:, 2].max(), c[2], mw[2] - c[2]))


if __name__ == '__main__':
    main()
