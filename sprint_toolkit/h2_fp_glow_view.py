r"""How much of a Halo 2 port's gun GLOWS in the first-person view: the arms and the gun posed on a frame of its own FP
animation, drawn from the FP camera (horizontal FOV 70), every triangle whose material name holds `glow` in red.

    python h2_fp_glow_view.py <key> [<species>] [<anim>] [<frame>] [--out out\glow.png] [--cull]

Prints the gun's pixels, the glowing ones and their share. Written for the Incineration Cannon's boot 1 (C9, 2026-12-25, the
user: 'I can't see the red'): 1.26 % of its gun pixels glow, the Binary Rifle's 4.56 % -- a small lit area needs a brighter
rest colour. It shows WHERE and HOW MUCH, not how bright: colours, bloom and the glow map's own dark texels are not drawn.
--cull leaves the triangles facing away out. Read-only but for the picture.
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_fp_hand_check as hc  # noqa: E402
import h2_jms  # noqa: E402

W, H = 960, 540
F = (W / 2) / math.tan(math.radians(70) / 2)


def draw(key, species, anim, frame, cull=False):
    arms, gun, adir = hc.paths(key, species)
    pose, _n = hc.read_jma(hc.anim_file(adir, anim), frame)
    depth = np.full((H, W), 1e9)
    ids = np.zeros((H, W), int)                       # thousands: 1 arms, 2 gun, 3 glow; the rest = the shade
    for tag, path in ((1, arms), (2, gun)):
        m = h2_jms.read(path)
        verts = hc.posed_verts(m, pose)
        for mt, t in m.tris:
            T = np.array([verts[i] for i in t])
            if (T[:, 0] <= .5).any():
                continue
            X, Y = W / 2 - F * T[:, 1] / T[:, 0], H / 2 - F * T[:, 2] / T[:, 0]
            x0, x1 = max(0, int(X.min())), min(W - 1, int(X.max()) + 1)
            y0, y1 = max(0, int(Y.min())), min(H - 1, int(Y.max()) + 1)
            if x0 > x1 or y0 > y1:
                continue
            d = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
            if abs(d) < 1e-9 or (cull and tag == 2 and d >= 0):
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            a = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / d
            b = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / d
            c = 1 - a - b
            iz = a / T[0, 0] + b / T[1, 0] + c / T[2, 0]
            ok = (a >= 0) & (b >= 0) & (c >= 0) & (iz > 0)
            z = np.where(ok, 1 / np.where(iz > 0, iz, 1), 1e9)
            part = depth[y0:y1 + 1, x0:x1 + 1]
            near = z < part
            part[near] = z[near]
            n = np.cross(T[1] - T[0], T[2] - T[0])
            shade = int(60 + 150 * abs(np.dot(n, (.4, .5, .75))) / (np.linalg.norm(n) or 1))
            lit = tag == 2 and 'glow' in m.materials[mt].name
            ids[y0:y1 + 1, x0:x1 + 1][near] = (3000 if lit else tag * 1000) + shade
    return ids


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('species', nargs='?', default='masterchief')
    ap.add_argument('anim', nargs='?', default='idle')
    ap.add_argument('frame', nargs='?', type=int, default=0)
    ap.add_argument('--out')
    ap.add_argument('--cull', action='store_true')
    a = ap.parse_args()
    ids = draw(a.key, a.species, a.anim, a.frame, a.cull)
    g, s = ids // 1000, ids % 1000
    gun, glow = int((g >= 2).sum()), int((g == 3).sum())
    if a.out:
        im = np.zeros((H, W, 3), np.uint8) + 40
        im[g == 1] = np.stack([s, s * .8, s * .5], -1)[g == 1].astype(np.uint8)
        im[g == 2] = np.stack([s * .6, s * .8, s], -1)[g == 2].astype(np.uint8)
        im[g == 3] = (255, 40, 10)
        Image.fromarray(im).save(a.out)
    print('%s %s %s frame %d: gun %d px, glow %d px = %.2f %%' % (
        a.key, a.species, a.anim, a.frame, gun, glow, 100.0 * glow / max(1, gun)))


if __name__ == '__main__':
    main()
