r"""Where does a Halo 2 HUD plate's weapon SYMBOL sit? (read-only)

    python h2_plate_box.py <plate bitmap tag> [--image 0] [--divider-min 40]
    e.g. python h2_plate_box.py ui\hud\bitmaps\new_hud\backgrounds\sniper_rifle_bkd

h2_port_hud_plate rebuilds the plate BEHIND the symbol by interpolating each row between the pixels either side of the
weapon box. A box narrower than the DONOR's own symbol takes the donor's drawing as those endpoints: its uncovered parts
stay and blue ramps run across the rows (the Binary Rifle, C6 boots 1-1c: 'the big HUD icon is smeared' through two
redraws -- the BR-sized fallback 105..191 sat inside the sniper's symbol, x 70..195). Run this on the donor plate and give
the port's `hud_plate` a `fallback_box` that covers what it prints.

A plate symbol is marked by BLUE (Bungie's ~215-235) at full alpha; green is the plate's own gradient. The symbol =
blue > 100 and alpha > 200, right of the left panel's divider (the first column, past --divider-min, that is blue
top to bottom), inside the border rows / columns. Exports the image with `tool export-bitmap-tga` into %TEMP%.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

H2EK = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'H2EK')


def export(tag):
    out = tempfile.mkdtemp(prefix='h2_plate_box_')
    subprocess.run([os.path.join(H2EK, 'tool.exe'), 'export-bitmap-tga', tag, out + os.sep],
                   cwd=H2EK, capture_output=True, text=True)
    files = sorted(glob.glob(os.path.join(out, '*.tga')))
    return out, files


def symbol_box(img, divider_min=40):
    a = np.asarray(img.convert('RGBA')).astype(int)
    h, w = a.shape[:2]
    blue, alpha = a[..., 2], a[..., 3]
    cols = [x for x in range(divider_min, w // 2) if (blue[4:h - 4, x] > 150).mean() > 0.9]
    x0 = (max(cols) + 1) if cols else divider_min
    ink = (blue > 100) & (alpha > 200)
    ink[:, :x0 + 2] = False
    ink[:5, :] = False
    ink[h - 5:, :] = False
    ink[:, w - 7:] = False
    ys, xs = np.nonzero(ink)
    if not len(xs):
        return x0, None
    rows = {}
    for y in range(h):
        r = np.nonzero(ink[y])[0]
        if len(r):
            rows[y] = (int(r.min()), int(r.max()))
    return x0, (int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()), rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tag')
    ap.add_argument('--image', type=int, default=0)
    ap.add_argument('--divider-min', type=int, default=40)
    a = ap.parse_args()
    out, files = export(a.tag)
    try:
        if len(files) <= a.image:
            raise SystemExit('tool exported %d image(s) of %s' % (len(files), a.tag))
        img = Image.open(files[a.image])
        x0, box = symbol_box(img, a.divider_min)
        print('%s image %d (%dx%d): left panel divider ends at x %d' % (a.tag, a.image, img.width, img.height, x0 - 1))
        if box is None:
            print('   no symbol found')
            return
        xa, xb, ya, yb, rows = box
        print('   symbol x %d..%d  y %d..%d' % (xa, xb, ya, yb))
        for y in sorted(rows)[::3]:
            print('      row %2d  x %3d..%3d' % (y, rows[y][0], rows[y][1]))
        print("   a port's `fallback_box` must cover it, e.g. (%d, %d, 5, %d)" % (xa - 2, xb + 2, img.height - 4))
    finally:
        shutil.rmtree(out, ignore_errors=True)


if __name__ == '__main__':
    main()
