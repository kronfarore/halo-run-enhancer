r"""What a bitmap reads UNDER one material's UVs (read-only): the 10 / 50 / 90 % values of each channel over the texels
the material's triangles cover in a Halo 2 JMS. The LightRifle (C4, boot 2: 'the glow is not brighter'): the colour map
under the glow material read R 63 / 111 / 117 -- a 44 % self-illum (Halo 2 draws a self_illum_map as it is; Halo 4
multiplies by si 20) -> h2_port_textures ('levels', 0, (30, 110), 0.2, colour).

    python h2_uv_levels.py <model.jms> <material name> <bitmap image (.tif / .png)>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import h2_jms  # noqa: E402


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    j = h2_jms.read(sys.argv[1])
    names = [getattr(m, 'name', m) for m in j.materials]
    if sys.argv[2] not in names:
        raise SystemExit('no material %r (have %s)' % (sys.argv[2], names))
    mi = names.index(sys.argv[2])
    img = Image.open(sys.argv[3]).convert('RGBA')
    w, h = img.size
    mask = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(mask)
    for m, vs in j.tris:
        if m == mi:
            d.polygon([(j.verts[v].uvs[0][0] * w, (1 - j.verts[v].uvs[0][1]) * h) for v in vs], fill=255)
    a = np.asarray(img).astype(float)
    mk = np.asarray(mask) > 0
    print('%s: %d texels under %s' % (os.path.basename(sys.argv[3]), mk.sum(), sys.argv[2]))
    for k, c in enumerate('RGBA'):
        print('   %s  10 / 50 / 90 %%: %s' % (c, ' / '.join('%.0f' % v for v in np.percentile(a[mk][:, k], [10, 50, 90]))))


if __name__ == '__main__':
    main()
