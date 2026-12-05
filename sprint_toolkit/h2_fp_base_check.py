r"""Where a Halo 2 port's FP animations hold the arms' `base` node, against its bind -- per species, per animation.

    python h2_fp_base_check.py <key> [--species dervish]

Halo 2 hangs the FIRST-PERSON flashlight on the arms' `flashlight` marker, which sits on `base` (the Flamethrower,
2026-11-04; the Arbiter-flashlight work). Bungie's own graphs keep `base` at its bind. A source whose arms are rebuilt
(Halo 1's animations; Halo 4's kind 'h4' re-solve) can leave it far off: the Storm Rifle (C1, 2026-12-04, boot 2 'the
flashlight is not centred on the Arbiter') had it 27.5 deg / 7 cm off and 64 deg in the melee; the SAW 52 deg. The fix
is h2_port_fp_anims `pin_base`; afterwards every row reads 0 deg (the distance = the config's model_offset, which every
node but camera_control takes). Reads the SOURCE animations the import used (h2_fp_hand_check.paths). Read-only.
"""
import argparse
import glob
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_fp_hand_check as H  # noqa: E402
import h2_fp_anim_seams as S  # noqa: E402
import h2_port_fp_anims as F  # noqa: E402
import ports_h2  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('--species')
    a = ap.parse_args()
    species = [a.species] if a.species else list(ports_h2.get(a.key, 'fp_anims')['species'])
    for sp in species:
        arms, _gun, adir = H.paths(a.key, sp)
        bq, bt = F.jms_binds(arms)[0]['base'][1]
        print('== %s (%s)' % (sp, adir))
        worst_all = 0.0
        for p in sorted(glob.glob(os.path.join(adir, '*.jm[mr]'))):
            _x, n = H.read_jma(p, 0)
            worst = (0.0, 0.0, 0)
            for f in range(n):
                q, t = H.read_jma(p, f)[0]['base']
                d, ang = math.dist(t, bt), S.turn(q, bq)
                if ang > worst[1] or (ang == worst[1] and d > worst[0]):
                    worst = (d, ang, f)
            worst_all = max(worst_all, worst[1])
            print('   %-28s worst %6.2f units / %5.1f deg (frame %d)' % (
                os.path.basename(p)[len('first-person '):-4], worst[0], worst[1], worst[2]))
        print('   %s' % ('base at its bind (turn 0): the FP flashlight sits where Bungie\'s does' if worst_all < 0.05
                         else 'base TURNED up to %.1f deg: the FP flashlight swings -- h2_port_fp_anims pin_base' % worst_all))


if __name__ == '__main__':
    main()
