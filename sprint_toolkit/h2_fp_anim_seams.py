r"""Where a Halo 2 port's FP animations CUT: each source animation's last frame against the first frame of
the animation it hands over to, per species (the gun, both hands, and the node that moves most).

    python h2_fp_anim_seams.py <key> [--species dervish] [--gun-move 0.001] [--gun-turn 0.5]
    python h2_fp_anim_seams.py <key> --chain 'reload-enter:reload-continue-empty,reload-continue-empty:reload-exit'
        explicit hand-overs instead of the by-name successors ('a@frame:b@frame', default a@-1 = its last frame,
        b@0): a SHELL reload's enter -> loop -> loop -> exit chain never passes through idle (the Scattershot, C5).

Reach (and Halo 3 / 4) BLEND an animation into the next; Halo 2 CUTS. An animation that ends off its successor's
first frame jerks the whole gun at the cut. The Focus Rifle (B7, boots 4-5, 2026-12-03): 'a jerky movement at the
end of the overheat' -- o-h-exit ended 1.0 deg / 0.002 wu off idle f0 (fixed by h2_port_fp_anims `end_into`), and
Reach's Elite set turned r_thumb ~80 deg off the hand in four animations only (`hold_nodes`). Run it after every
h2_port_fp_anims --write, before a boot; rows over the thresholds are marked '<-- CUT'.

Successors by name (Halo 2's FP graph): overheating / ready-overheated / throw-overheated / overheated -> overheated,
put-away -> none (the gun leaves), idle -> idle (its loop), everything else -> idle. Reads the SOURCE animations
(.jmm / .jmo / .jmr) the import used, from h2_fp_hand_check.paths.
"""
import argparse
import glob
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_fp_hand_check as H  # noqa: E402

TO_OVERHEATED = ('overheating', 'ready-overheated', 'throw-overheated', 'overheated')


def successor(name):
    if name in TO_OVERHEATED:
        return 'overheated'
    if name == 'put-away':
        return None
    return 'idle'


def turn(a, b):
    return math.degrees(2 * math.acos(min(1.0, abs(sum(x * y for x, y in zip(a, b))))))


def frame(adir, name, which):
    p = H.anim_file(adir, name)
    _x, n = H.read_jma(p, 0)
    return H.read_jma(p, n - 1 if which == -1 else which)[0], n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('--species', choices=('masterchief', 'dervish'))
    ap.add_argument('--gun-move', type=float, default=0.001, help='wu')
    ap.add_argument('--gun-turn', type=float, default=0.5, help='degrees')
    ap.add_argument('--chain', help="'a[@frame]:b[@frame],...' explicit hand-overs (default a@-1 -> b@0)")
    a = ap.parse_args()
    for species in [a.species] if a.species else ['masterchief', 'dervish']:
        try:
            _arms, _gun, adir = H.paths(a.key, species)
        except SystemExit as e:
            print(species, 'skip:', e)
            continue
        names = sorted({os.path.splitext(os.path.basename(p))[0][len('first-person '):]
                        for p in glob.glob(os.path.join(adir, 'first-person *.jm[mor]'))})
        names = [n for n in names if not n.endswith(('overlays', 'pitch-and-turn', 'moving'))]   # overlays add, not cut
        print('== %s (%s)' % (species, adir))
        cuts = 0
        pairs = []
        if a.chain:
            for item in a.chain.split(','):
                x, y = item.split(':')
                xn, _s, xf = x.partition('@')
                yn, _s, yf = y.partition('@')
                pairs.append((xn.strip(), int(xf) if xf else -1, yn.strip(), int(yf) if yf else 0))
        else:
            pairs = [(name, -1, successor(name), 0) for name in names
                     if successor(name) is not None and successor(name) in names]
        for name, fa, nxt, fb in pairs:
            A, n = frame(adir, name, fa)
            B, _ = frame(adir, nxt, fb)
            if fa != -1:
                n = fa + 1
            common = [k for k in A if k in B]
            worst = max(common, key=lambda k: turn(A[k][0], B[k][0]))
            g = 'gun' if 'gun' in A and 'gun' in B else None
            gm = math.dist(A[g][1], B[g][1]) / 100.0 if g else 0.0
            gt = turn(A[g][0], B[g][0]) if g else 0.0
            hands = ' '.join('%s %.3f/%.1f' % (h, math.dist(A[h][1], B[h][1]) / 100.0, turn(A[h][0], B[h][0]))
                             for h in ('r_hand', 'l_hand') if h in A and h in B)
            bad = gm > a.gun_move or gt > a.gun_turn
            cuts += bad
            print('   %-18s f%-3d -> %-10s f%s  gun %.4f wu / %.2f deg  %s  most: %s %.1f deg%s' % (
                name, n - 1, nxt, fb, gm, gt, hands, worst, turn(A[worst][0], B[worst][0]), '   <-- CUT' if bad else ''))
        print('   %d cut(s) over %.4f wu / %.2f deg' % (cuts, a.gun_move, a.gun_turn))


if __name__ == '__main__':
    main()
