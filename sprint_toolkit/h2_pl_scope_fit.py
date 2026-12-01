r"""Offline fit of the Halo 2 Plasma Launcher's Reach scope (B6, boot 1) against the user's Reach screenshot.

Bakes the lens quarter and the two pictures the way h2_port_scope does (h1_h3_scope.bake from Reach's chud
`ui\chud\plasma_launcher`), composites them as Halo 2 draws them (1.117 screen px a bitmap px, centred on the
crosshair) and lays the composite over the reference screenshot (reports/h2_plasma_launcher_reach_scope_ref.webp,
1080p). The numbers it settled are in ports_h2/plasma_launcher.py `scope` (span 903, stretch_x 1.07, rings x1.09
turned 180, pips x0.93).

    python h2_pl_scope_fit.py [SPAN] [STRETCH_X] [RING_SCALE]     -> out/h2_pl_scope_fit.png (+ _overlay.png)
    python h2_pl_scope_fit.py --built                               -> out/h2_pl_scope_built_overlay.png

--built composites the BUILT scope bitmaps (H2EK data ...\scope_masks\plasma_launcher_scope_*.tif) instead of a
fresh bake: the check after the build. Read-only; promoted from the session scratchpad at the B6 close-out.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CHUD = r'reach:ui\chud\plasma_launcher'
REF = os.path.join(HERE, 'reports', 'h2_plasma_launcher_reach_scope_ref.webp')
OUT = os.path.join(HERE, 'out')
MASKS = r'F:\SteamLibrary\steamapps\common\H2EK\data\ui\hud\bitmaps\new_hud\scope_masks'
W, H, CX, CY, K = 1914, 1079, 955.5, 540.0, 1.117      # the screenshot's screen; 1.117 screen px a bitmap px
QW, QH = 860, 484                                      # the lens quarter (the config's ring_quarter)

CELLS = {'scope_mask_top': {'zoom': True},
         'scope_mask_left': {'zoom': True, 'rotate': 120.0},
         'scope_mask_right': {'zoom': True, 'rotate': -120.0},
         'scope_mask_sm_bottom': {'zoom': True, 'mirror_local': True},
         'scope_mask_sm_left': {'zoom': True, 'mirror_local': True},
         'scope_mask_sm_right': {'zoom': True, 'mirror_local': True}}


def place(img, x0, y0):
    """img (float alpha) scaled xK, top-left at screen (x0, y0): its alpha on the screen"""
    im = Image.fromarray((img * 255).astype(np.uint8))
    im = im.resize((round(im.width * K), round(im.height * K)), Image.BILINEAR)
    a = np.zeros((H, W))
    arr = np.asarray(im) / 255.0
    X, Y = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + arr.shape[1]), min(H, Y + arr.shape[0])
    a[ya:yb, xa:xb] = arr[ya - Y:yb - Y, xa - X:xb - X]
    return a


def composite(ring, cells, blue):
    """the ring quarter mirrored four ways about the crosshair (the scope widget's mirror flags), the dark cells, the
    blue rings + pips, over a mid grey world"""
    h, w = ring.shape
    full = np.zeros((2 * h, 2 * w))
    full[:h, :w] = ring
    full[:h, w:] = ring[:, ::-1]
    full[h:, :w] = ring[::-1, :]
    full[h:, w:] = ring[::-1, ::-1]
    scr = np.full((H, W, 3), 110.0)
    for a in (place(full, CX - w * K, CY - h * K),
              place(cells, CX - cells.shape[1] * K / 2, CY - cells.shape[0] * K / 2)):
        scr *= (1 - a[..., None])
    aB = place(blue, CX - blue.shape[1] * K / 2, CY - blue.shape[0] * K / 2)
    scr = scr * (1 - aB[..., None]) + np.array([110, 190, 245]) * aB[..., None]
    return Image.fromarray(np.clip(scr, 0, 255).astype(np.uint8))


def bake(span, sx, ring_s):
    import h1_h3_scope as S
    ppu = 1080.0 / span / K
    xa = 1.0 / sx
    names = [n for n, _w in S.widgets(CHUD)]

    def only(keep):
        d = {n: {'drop': True} for n in names}
        d.update(keep)
        return d
    blue_w = {'outer_crosshair': {'zoom': True, 'scale': (-ring_s, -ring_s)},
              'inner_crosshair': {'zoom': True, 'scale': (-ring_s, -ring_s)},
              'outer_pips': {'zoom': True}}
    n = 2 * max(QW, QH)
    dark, _u = S.bake(CHUD, n, n / ppu, xa, only({'scope_mask': {'zoom': True, 'scale': (1.0, 1.0)}}))
    ring = dark[n // 2 - QH:n // 2, n // 2 - QW:n // 2]
    s = 1024
    cells, _u1 = S.bake(CHUD, s, s / ppu, xa, only(CELLS))
    blue, _u2 = S.bake(CHUD, s, s / ppu, xa, only(blue_w))
    return ring, cells, blue


def built():
    def ld(n):
        return np.asarray(Image.open(os.path.join(MASKS, n + '.tif')))[..., 3] / 255.0
    return ld('plasma_launcher_scope_mask'), ld('plasma_launcher_scope_cells'), ld('plasma_launcher_scope_bits')


def main():
    os.makedirs(OUT, exist_ok=True)
    ref = Image.open(REF).convert('RGB').resize((W, H))
    if '--built' in sys.argv:
        comp = composite(*built())
        p = os.path.join(OUT, 'h2_pl_scope_built_overlay.png')
        Image.blend(comp, ref, 0.5).resize((W // 2, H // 2)).save(p)
        print(p)
        return
    a = [float(x) for x in sys.argv[1:4]]
    span, sx, ring_s = (a + [903.0, 1.07, 1.09][len(a):])[:3]
    comp = composite(*bake(span, sx, ring_s))
    p = os.path.join(OUT, 'h2_pl_scope_fit.png')
    both = Image.new('RGB', (W, H * 2))
    both.paste(comp, (0, 0))
    both.paste(ref, (0, H))
    both.resize((W // 2, H)).save(p)
    Image.blend(comp, ref, 0.5).resize((W // 2, H // 2)).save(p.replace('.png', '_overlay.png'))
    print(p)


if __name__ == '__main__':
    main()
