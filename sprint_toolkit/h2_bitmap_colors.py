r"""What COLOUR is a Halo 2 bitmap? (read-only) -- measure before you tint.

    python h2_bitmap_colors.py <bitmap tag> [<bitmap tag> ...] [--rings 5] [--keep <dir>]
    (tags H2EK tags-relative, without the .bitmap extension, e.g.
     effects\decals\bullet_holes\bitmaps\plasma_burn_inner_glow)

WHY (the Boltshot, C3, boot 5, 2026-12-15): a decal's -- and most effects' -- colour bounds MULTIPLY the bitmap.
Bungie's plasma_burn_inner_glow is CYAN (centre 98/140/150), so the port's orange tint came out olive GREEN on dirt
and glass; boot 4 had blamed a 'blue-white rim' on plasma_burn, which is plain GREY. The red Brute twin
(plasma_burn_inner_glow_brute, 146/100/105, same shape and alpha) took the orange. Reading the colour off a tag
name or a screenshot cost two boots; this reads it off the pixels.

HOW: `tool.exe export-bitmap-tga <tag> <dir>` (H2EK) writes each bitmap's first frame as <name>_00_00.tga; the mean
RGBA is printed in `--rings` radial bands from the centre (a decal or glow sprite is radial: the centre and the rim
can differ), plus the alpha-weighted mean of the whole image (what a tint multiplies where the decal shows).
Needs Pillow and numpy. Writes only into a temp folder (or --keep).
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_batch  # noqa: E402


def export(tag, out):
    """The bitmap's TGA files (first frame of each image) in `out`, by tool.exe export-bitmap-tga."""
    tag = tag[:-len('.bitmap')] if tag.lower().endswith('.bitmap') else tag
    name = tag.replace('/', '\\').rsplit('\\', 1)[-1]
    before = set(glob.glob(os.path.join(out, '*.tga')))
    subprocess.run([h2_batch.TOOL, 'export-bitmap-tga', tag, out + os.sep], cwd=h2_batch.H2EK,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    new = sorted(set(glob.glob(os.path.join(out, '*.tga'))) - before)
    return [f for f in new if os.path.basename(f).lower().startswith(name.lower())] or new


def measure(path, rings=5):
    """(mode, w, h, [(r0, r1, mean RGBA)], alpha-weighted mean RGB) of one TGA."""
    import numpy as np
    from PIL import Image
    im = Image.open(path)
    a = np.asarray(im.convert('RGBA'), dtype=float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[:h, :w]
    r = np.hypot(yy - h / 2 + .5, xx - w / 2 + .5) / (min(w, h) / 2)
    bands = []
    for k in range(rings):
        lo, hi = k / rings, (k + 1) / rings
        m = (r >= lo) & (r < hi)
        if m.any():
            bands.append((lo, hi, [round(v) for v in a[m].mean(0)]))
    wgt = a[..., 3:4] / 255.0
    tot = float(wgt.sum())
    aw = [round(v) for v in ((a[..., :3] * wgt).sum((0, 1)) / tot)] if tot > 0 else None
    return im.mode, w, h, bands, aw


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tags', nargs='+')
    ap.add_argument('--rings', type=int, default=5)
    ap.add_argument('--keep', help='export into this folder and keep the TGAs')
    a = ap.parse_args()
    out = os.path.abspath(a.keep) if a.keep else tempfile.mkdtemp(prefix='h2_bitmap_colors_')
    os.makedirs(out, exist_ok=True)
    try:
        for tag in a.tags:
            files = export(tag, out)
            if not files:
                print('%s: nothing exported (no such bitmap?)' % tag)
                continue
            for f in files:
                mode, w, h, bands, aw = measure(f, a.rings)
                print('%s  [%s %dx%d]  alpha-weighted RGB %s' % (os.path.basename(f), mode, w, h, aw))
                for lo, hi, m in bands:
                    print('   r %.1f-%.1f  RGBA %s' % (lo, hi, m))
    finally:
        if not a.keep:
            shutil.rmtree(out, ignore_errors=True)


if __name__ == '__main__':
    main()
