r"""Step 7 of a Halo 2 port: the SOURCE game's crosshair, as the port's own one-image bitmap
(generalized from h2_saw_reticle.py, the SAW 2026-09-24 -- its notes stand: Halo 4 specifies a
reticle exactly in its .cui_screen (bitmap, left/top/width/height, flips, opacity); Halo 2
keeps its own colour convention (flat blue, the shape in the alpha, the widget tints it); the
port's own bitmap means every crosshair widget's sequence index becomes 0).

The config's `reticle` section:
    rel, donor, donor_sequence   the crosshairs folder, the shared sheet, the donor's sequence
    name, hud                    the port's bitmap name, the HUD repointed at it (every copy)
    footprint                    share of the donor's footprint the art fills (0.6 for the SAW)
    px_per_unit, canvas          (opt-in, Halo 4) reticle px per CUI unit instead of `footprint`, and the
                                 bitmap's square size when the art outgrows the donor's (the Storm Rifle)
    h4_art, layout               Halo 4 art folder + [(bitmap, left, top, w, h, flipx, flipy, opacity)]
    preview                      preview file name in %TEMP%
    h3_art                       a HALO 3 source instead (the AR, 2026-10-20): {'sheet': the H3
                                 chud sheet, 'sequence': the port's sprite, 'yardstick': the
                                 sprite of the weapon whose Halo 2 crosshair the donor's is (the
                                 same chud widget scale)} -- sized by the ratio rule: the port's
                                 sprite x (donor ink / yardstick sprite ink) (h3_compose);
                                 'kind': 'h1' reads a HALO 1 sheet instead (HCEEK, h1_sprite: the
                                 Flamethrower, S1); 'ring': N composes one arc into four, N chud
                                 units off the centre (Reach's Needle Rifle); 'inner': (N, s) a
                                 second ring of that arc at scale s, N units off (its centre circle);
                                 'mirror': {'stretch', 'drop'} Reach's 'mirror horizontal' widget:
                                 the sprite's right edge on the centre + its mirror (the Concussion Rifle);
                                 'layers': [(bitmap tag or (sheet, sequence), ratio)] further
                                 widgets centred on the same point (a sequence = a sprite: the DMR)
A Reach source: wave B's pilot adds its art reader. Every crosshair widget naming the port's
bitmap gets its three sequence indices set to 0 (a one-image bitmap; the SAW's were already 0).

`--section <name>` (opt-in, the Binary Rifle C6, 2026-12-20: Halo 4's reticle PAIR -- brackets unzoomed,
tightened ticks zoomed -- on Halo 2's zoom-gated widgets) reads another section of the same shape for a
SECOND one-image reticle; its `hud_from` (default `donor`) names the bitmap the HUD's widgets are repointed
FROM (every copy), e.g. the zoom-level widgets' own sheet; `widgets` (opt-in) [names] repoints only those
widgets' copies of `hud_from` (each its k-th copy in widget order, the last first -- h2_port_scope's
`carriers` rule), e.g. the zoom-level widgets left on h2_port_scope's blank. The default section `reticle`
runs as before.

    python h2_port_reticle.py <key> [--write] [--section reticle_zoomed]
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import h2_tagref  # noqa: E402
import ports_h2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

B = os.sep
H2EK = h2_tagref.H2EK
H4EK = os.path.join('F:' + B, 'SteamLibrary', 'steamapps', 'common', 'H4EK')
TAGS = os.path.join(H2EK, 'tags')
TEMP = os.environ.get('TEMP', '.')
# set from the config by setup()
REL = DONOR = NAME = PORT = HUD = H4_ART = PREVIEW = None
DONOR_SEQUENCE = FOOTPRINT = None
LAYOUT = []
H3_ART = {}
H4_SIZE = {}     # opt-in `px_per_unit` / `canvas` (the Storm Rifle, C1) -- see compose()


HUD_FROM = None    # opt-in `hud_from` (--section): the path the HUD's widgets are repointed from
ONLY = None        # opt-in `widgets` (--section): repoint only these widgets' copies


def setup(key, section='reticle'):
    global REL, DONOR, NAME, PORT, HUD, H4_ART, PREVIEW, DONOR_SEQUENCE, FOOTPRINT, LAYOUT, HUD_FROM, ONLY
    r = ports_h2.load(key).get(section) if section != 'reticle' else ports_h2.get(key, 'reticle')
    if r is None:
        raise SystemExit('ports_h2/%s.py has no %r section' % (key, section))
    REL, DONOR, NAME, HUD, H4_ART = r['rel'], r['donor'], r['name'], r['hud'], r.get('h4_art')
    HUD_FROM = r.get('hud_from') or DONOR
    ONLY = list(r['widgets']) if r.get('widgets') else None
    PORT = B.join([REL, NAME])
    DONOR_SEQUENCE, FOOTPRINT = r['donor_sequence'], r.get('footprint')
    H4_SIZE.clear()
    H4_SIZE.update({k: r[k] for k in ('px_per_unit', 'canvas') if k in r})
    LAYOUT = [tuple(x) for x in r.get('layout', ())]
    H3_ART.clear()
    H3_ART.update(r.get('h3_art') or {})
    PREVIEW = r.get('preview', NAME + '_preview.png')


def h4_art(name):
    """One of the Halo 4 reticle bitmaps, decoded to RGBA. A `name` with a path (opt-in; the Railgun, C7: its tick is
    `ui\\cui\\common\\white_pix`, outside the weapon's art folder) is taken from the tags root instead."""
    out = os.path.join(TEMP, 'h4_%s.png' % name.replace('\\', '_'))
    if '\\' in name:
        # a path name decodes through h4_tags (the Railgun's boot 1: 'the crosshair is missing a single line at the
        # bottom' -- white_pix is ONE a8r8g8b8 pixel, which h4_bitmap.py read as transparent)
        import h4_tags
        return h4_tags.bitmap_images(name + '.bitmap')[0].convert('RGBA')
    if not os.path.exists(out):
        tag = os.path.join(H4EK, 'tags', *([name + '.bitmap'] if '\\' in name else [H4_ART, name + '.bitmap']))
        meta = os.path.join(TEMP, 'h4_%s.xml' % name.replace('\\', '_'))
        subprocess.run([os.path.join(H4EK, 'tool.exe'), 'export-tag-to-xml', tag, meta],
                       cwd=H4EK, capture_output=True, text=True)
        x = open(meta, encoding='utf-8', errors='replace').read()
        w = int(re.search(r'name="width" value="(\d+)"', x).group(1))
        h = int(re.search(r'name="height" value="(\d+)"', x).group(1))
        fmt = re.search(r'name="format" value="([^"]+)"', x).group(1)
        mips = int(re.search(r'name="mipmap count" value="(\d+)"', x).group(1))
        subprocess.run([sys.executable, os.path.join(HERE, 'h4_bitmap.py'), tag,
                        str(w), str(h), fmt, str(max(mips, 1)), out],
                       capture_output=True, text=True)
    return Image.open(out).convert('RGBA')


def donor_image(index=None):
    """The reticle the port is replacing, for its size and its colour."""
    index = DONOR_SEQUENCE if index is None else index
    pre = os.path.join(TEMP, '_ret_')
    subprocess.run([os.path.join(H2EK, 'tool.exe'), 'export-bitmap-tga', DONOR, pre],
                   cwd=H2EK, capture_output=True, text=True)
    files = sorted(glob.glob(pre + os.path.basename(DONOR) + '_*.tga'))
    return Image.open(files[index]).convert('RGBA')


def compose(donor):
    """Halo 4's reticle, at the size and in the colour Halo 2 draws the donor's."""
    w, h = donor.size
    a = np.asarray(donor)
    ink = a[:, :, 3] > 0
    colour = a[:, :, :3][ink].mean(0) if ink.any() else np.array([0, 0, 202.0])

    # Halo 4 lays the reticle out in a box 72 units across (-36..+36). Scale that to the
    # donor's own footprint so the crosshair is the same size on screen as the one it
    # replaces -- the widget's box is not changing.
    scale = w * FOOTPRINT / 72.0 if FOOTPRINT else None
    if H4_SIZE.get('px_per_unit'):
        # (opt-in; the Storm Rifle, C1) `px_per_unit`: Halo 2 reticle pixels per CUI unit -- the CUI screen is
        # 1280 x 720 units, so 1.5 screen px a unit at 1080p, / 1.117 (B3's rule, Reach's ring) = 1.343 -- and
        # `canvas` (px, square) the bitmap's size when the art outgrows the donor's (Halo 4's 141-unit ring)
        scale = H4_SIZE['px_per_unit']
        w = h = H4_SIZE.get('canvas', w)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    cx, cy = w / 2.0, h / 2.0
    for name, left, top, bw, bh, fx, fy, opacity in LAYOUT:
        art = h4_art(name)
        if fx:
            art = art.transpose(Image.FLIP_LEFT_RIGHT)
        if fy:
            art = art.transpose(Image.FLIP_TOP_BOTTOM)
        art = art.resize((max(int(round(bw * scale)), 1), max(int(round(bh * scale)), 1)),
                         Image.LANCZOS)
        # Halo 4's art is white with the shape in the alpha; Halo 2's is flat blue with
        # the shape in the alpha. Keep the coverage, take the donor's colour.
        px = np.asarray(art).astype(float)
        px[:, :, 0], px[:, :, 1], px[:, :, 2] = colour[0], colour[1], colour[2]
        px[:, :, 3] *= opacity
        piece = Image.fromarray(px.astype('uint8'), 'RGBA')
        out.alpha_composite(piece, (int(round(cx + left * scale)),
                                    int(round(cy + top * scale))))
    return out


def _ink(img):
    a = np.asarray(img)[:, :, 3] > 8
    ys, xs = np.nonzero(a)
    return max(xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)


def h1_sprite(sheet, sequence):
    """(RGBA sprite, registration point px) of a HALO 1 HUD sheet's sequence (HCEEK, Reclaimer;
    its first sprite) -- the shape h3_hud_art.sprite hands back (the Flamethrower, S1)."""
    import port_env  # noqa: F401
    import h2_port_textures
    from reclaimer.hek.defs.bitm import bitm_def
    path = os.path.join(os.path.dirname(H2EK), 'HCEEK', 'tags', sheet + '.bitmap')
    sp = bitm_def.build(filepath=path).data.tagdata.sequences.STEPTREE[sequence].sprites.STEPTREE[0]
    img, _ = h2_port_textures.h1_decode(sheet, sp.bitmap_index)
    w, h = img.size
    box = (int(round(sp.left_side * w)), int(round(sp.top_side * h)),
           int(round(sp.right_side * w)), int(round(sp.bottom_side * h)))
    reg = (sp.registration_point_x * w - box[0], sp.registration_point_y * h - box[1])
    return img.crop(box), reg


def h3_compose(donor):
    """A Halo 3 chud sprite (white, the shape in the alpha) at Halo 2's size by the ratio rule,
    in the donor's colour, centred on its registration point."""
    import h3_hud_art
    a = np.asarray(donor)
    ink = a[:, :, 3] > 0
    colour = a[:, :, :3][ink].mean(0) if ink.any() else np.array([0, 0, 202.0])
    sprite = h1_sprite if H3_ART.get('kind') == 'h1' else h3_hud_art.sprite
    art, reg = sprite(H3_ART['sheet'], H3_ART['sequence'])
    if H3_ART.get('mirror'):
        # (opt-in; the Concussion Rifle, B5) `mirror` {'stretch': sx, 'drop': px}: Reach's chud 'mirror horizontal'
        # -- the sprite (x sx across, the widget's scale) drawn with its RIGHT edge on the centre and its mirror
        # image on the other side (#17: one crescent + half drop triangles, whole once mirrored); the registration
        # on that centre line, `drop` sprite px above the box centre (the crescent onto the aim point)
        mo = H3_ART['mirror']
        half = art.convert('RGBA').resize((max(1, int(round(art.width * mo.get('stretch', 1.0)))), art.height),
                                          Image.LANCZOS)
        both = Image.new('RGBA', (2 * half.width, half.height), (0, 0, 0, 0))
        both.alpha_composite(half, (0, 0))
        both.alpha_composite(half.transpose(Image.FLIP_LEFT_RIGHT), (half.width, 0))
        art, reg = both, (float(half.width), reg[1] - mo.get('drop', 0.0))
    if H3_ART.get('ring'):
        # `ring` N (the Needle Rifle): ONE arc on four chud widgets, N chud units off the centre -- the
        # sprite at the sheet's own density, mirrored and turned into one image
        arc = h3_hud_art.sprite(H3_ART['sheet'], H3_ART['sequence'], native=True)[0]
        off = int(round(H3_ART['ring'] * h3_hud_art.density(H3_ART['sheet'])))
        art = Image.new('RGBA', (2 * (off + max(arc.size)),) * 2, (0, 0, 0, 0))
        c = art.width // 2
        # `inner` (N, s) (the Needle Rifle, boot 1: 'missing the inner small circle' -- Reach's four
        # corner widgets draw the same arc small): a second ring of the arc at scale s, N chud units out
        rings = [(arc, off)]
        if H3_ART.get('inner'):
            n, s = H3_ART['inner']
            small = arc.resize((max(1, int(round(arc.width * s))), max(1, int(round(arc.height * s)))), Image.LANCZOS)
            rings.append((small, int(round(n * h3_hud_art.density(H3_ART['sheet'])))))
        for a, o in rings:
            art.alpha_composite(a, (c - o - a.width, c - a.height // 2))
            art.alpha_composite(a.transpose(Image.FLIP_LEFT_RIGHT), (c + o, c - a.height // 2))
            top = a.transpose(Image.ROTATE_270)
            art.alpha_composite(top, (c - top.width // 2, c - o - top.height))
            art.alpha_composite(top.transpose(Image.FLIP_TOP_BOTTOM), (c - top.width // 2, c + o))
        if H3_ART.get('inner'):
            # boot 2: 'the inner or the outer part is not centred' -- the halved odd sprite sizes put the outer
            # ring 0.2 px off the inner one: the rings are mirror-symmetric, so averaged with their mirrors
            px = np.asarray(art).astype(float)
            px = (px + px[:, ::-1] + px[::-1] + px[::-1, ::-1]) / 4.0
            art = Image.fromarray(np.clip(np.round(px), 0, 255).astype('uint8'), 'RGBA')
        reg = (c, c)
    if H3_ART.get('quad') or H3_ART.get('spokes'):
        # (the Plasma Repeater, B3) `quad` (cx, cy, gain): the sprite is ONE QUARTER of a ring (Reach's
        # plasma_carbine crosshair #3, its top-left arc) whose centre sits at (cx, cy) sprite px -- mirrored
        # four ways about that point, its alpha x gain (Reach draws the ring faint). `spokes` [(sequence,
        # scale, radius, [angles])]: a sprite of the same sheet whose tip points +x (#33, a wedge), scaled,
        # turned to point AT the centre and placed `radius` sprite px out at each angle (deg, 0 = right,
        # 90 = down) -- Halo 1's B3 reticle layers, all on one image before the ratio rule sizes it
        import math
        q = H3_ART.get('quad')
        parts = []
        if q:
            cx, cy, gain = q
            px = np.asarray(art.convert('RGBA')).astype(float)
            px[:, :, 3] *= gain
            quarter = Image.fromarray(np.clip(px, 0, 255).astype('uint8'), 'RGBA')
            w0, h0 = quarter.size
            parts += [(quarter, (-cx, -cy)), (quarter.transpose(Image.FLIP_LEFT_RIGHT), (cx - w0, -cy)),
                      (quarter.transpose(Image.FLIP_TOP_BOTTOM), (-cx, cy - h0)),
                      (quarter.transpose(Image.ROTATE_180), (cx - w0, cy - h0))]
        for seq, scale, radius, angles in H3_ART.get('spokes', ()):
            sp = sprite(H3_ART['sheet'], seq)[0].convert('RGBA')
            sp = sp.resize((max(1, int(round(sp.width * scale))), max(1, int(round(sp.height * scale)))),
                           Image.LANCZOS)
            for ang in angles:
                # the tip (+x) must point back at the centre: direction ang + 180; PIL turns counter-clockwise
                # on screen (y down), so a screen direction d is rotate(-d)
                rot = sp.rotate(-(ang + 180.0), resample=Image.BICUBIC, expand=True)
                ox = radius * math.cos(math.radians(ang)) - rot.width / 2.0
                oy = radius * math.sin(math.radians(ang)) - rot.height / 2.0
                parts.append((rot, (ox, oy)))
        half = int(math.ceil(max(max(abs(o[0]), abs(o[0] + im.width), abs(o[1]), abs(o[1] + im.height))
                                 for im, o in parts))) + 2 if parts else 0
        art = Image.new('RGBA', (2 * half, 2 * half), (0, 0, 0, 0))
        for im, (ox, oy) in parts:
            layer = im.transform((2 * half, 2 * half), Image.AFFINE, (1, 0, -(half + ox), 0, 1, -(half + oy)),
                                 Image.BILINEAR)
            art.alpha_composite(layer)
        reg = (half, half)
    yard, _ = sprite(H3_ART['sheet'], H3_ART['yardstick'])
    k = _ink(donor) / float(_ink(yard))
    if H3_ART.get('target_ink'):
        # an ON-SCREEN size measured in game instead (the AR, boot 2: Halo 3's 72 px at 1080p)
        k = H3_ART['target_ink'] / float(_ink(art))
    w, h = max(1, int(round(art.width * k))), max(1, int(round(art.height * k)))
    art = art.resize((w, h), Image.LANCZOS)
    # `layers` [(H3EK bitmap tag, widget scale / the main sprite's widget scale)]: further crosshair
    # WIDGETS Halo 3 draws centred on the same point (the Spartan Laser, A2 boot 2: #11 at 0.59 plus
    # the inner double ring `spartan_outerring` at 0.95 -- Halo 1's A8 reading), each a whole bitmap
    # A layer's path may be (sheet, sequence) instead: a SPRITE of a chud sheet (the DMR, B1 boot 1:
    # Reach's error_reticule_small #36 at 1.0 inside the #14 circle at 0.9 -- ratio 1 / 0.9)
    layers = []
    # A third value {'offset': (x, y)} (opt-in; the Grenade Launcher, B4: Reach's AUTO square 47 chud units left of
    # the crosshair) places a SPRITE layer's ink centre that many MAIN-sprite sheet px off the main sprite's
    # REGISTRATION point (not its ink, which the GL's drop marks pull down), the canvas grown to hold it
    # More opt-in keys (the GL's boot 1: 'missing some of the finer lines' = Reach's pitch ladder, falcon\pitch, a whole
    # 64 x 1024 bitmap drawn at the chud's 1.6 : 0.7): 'crop' (x0, y0, x1, y1) source px kept, 'stretch' (sx, sy) per
    # axis on top of the ratio, 'at' (x, y) a source px of the (cropped) layer pinned onto the main registration point
    # (+ 'offset'), its alpha stretched to full as a sprite's
    for row in H3_ART.get('layers', ()):
        path, ratio = row[:2]
        opt = row[2] if len(row) > 2 else {}
        img = sprite(*path)[0] if isinstance(path, tuple) else h3_hud_art.decode(path)[0]
        if opt.get('crop'):
            img = img.convert('RGBA').crop(tuple(opt['crop']))
        sx, sy = opt.get('stretch', (1.0, 1.0))
        lw, lh = max(1, int(round(img.width * k * ratio * sx))), max(1, int(round(img.height * k * ratio * sy)))
        if opt.get('at'):
            opt = dict(opt, _scale=(lw / float(img.width), lh / float(img.height)))
        img = img.convert('RGBA').resize((lw, lh), Image.LANCZOS)
        if isinstance(path, tuple) or opt.get('at'):
            # a thin sprite shrunk this far fades: its alpha stretched to full at its densest texel
            px = np.asarray(img).astype(float)
            px[:, :, 3] = np.clip(px[:, :, 3] * 255.0 / max(px[:, :, 3].max(), 1.0), 0, 255)
            img = Image.fromarray(px.astype('uint8'), 'RGBA')
        layers.append((img, isinstance(path, tuple), opt))
    side = max([w, h, donor.width, donor.height] + [max(i.size) for i, _s, _o in layers])
    for img, _s, opt in layers:
        if opt.get('offset') or opt.get('at'):
            off = max(abs(c) for c in opt.get('offset', (0.0, 0.0)))
            side = max(side, int(2 * (off * k + max(img.size))) + 4)
    side += side % 2
    out = Image.new('RGBA', (side, side), (0, 0, 0, 0))

    def tinted(img):
        px = np.asarray(img.convert('RGBA')).astype(float)
        px[:, :, 0], px[:, :, 1], px[:, :, 2] = colour[0], colour[1], colour[2]
        return Image.fromarray(px.astype('uint8'), 'RGBA')

    def centroid(img):
        al = np.asarray(img.convert('RGBA')).astype(float)[:, :, 3]
        yy, xx = np.mgrid[0:al.shape[0], 0:al.shape[1]]
        return (al * xx).sum() / al.sum(), (al * yy).sum() / al.sum()
    piece = tinted(art)
    at = (int(round(side / 2.0 - reg[0] * k)), int(round(side / 2.0 - reg[1] * k)))
    pc = centroid(piece)
    for img, is_sprite, opt in layers:
        if opt.get('at'):
            fx, fy = opt['_scale']
            ox, oy = opt.get('offset', (0.0, 0.0))
            dx = at[0] + (reg[0] + ox) * k - opt['at'][0] * fx
            dy = at[1] + (reg[1] + oy) * k - opt['at'][1] * fy
            moved = np.asarray(tinted(img).transform((side, side), Image.AFFINE, (1, 0, -dx, 0, 1, -dy),
                                                     Image.BILINEAR)).astype(float)
            moved[:, :, 3] = np.clip(moved[:, :, 3] * 255.0 / max(moved[:, :, 3].max(), 1.0), 0, 255)
            out.alpha_composite(Image.fromarray(moved.astype('uint8'), 'RGBA'))
            continue
        if is_sprite:
            # a sprite layer CENTRED ON THE MAIN SPRITE'S INK, sub-pixel (the DMR, boot 2: 'the inner or the
            # outer ring is off centre' -- the two registration points and the rounding put #36 0.3 / 0.5 px off)
            lc = centroid(img)
            dx, dy = at[0] + pc[0] - lc[0], at[1] + pc[1] - lc[1]
            if opt.get('offset'):
                dx = at[0] + (reg[0] + opt['offset'][0]) * k - lc[0]
                dy = at[1] + (reg[1] + opt['offset'][1]) * k - lc[1]
            moved = np.asarray(tinted(img).transform((side, side), Image.AFFINE, (1, 0, -dx, 0, 1, -dy),
                                                     Image.BILINEAR)).astype(float)
            moved[:, :, 3] = np.clip(moved[:, :, 3] * 255.0 / max(moved[:, :, 3].max(), 1.0), 0, 255)
            out.alpha_composite(Image.fromarray(moved.astype('uint8'), 'RGBA'))
            continue
        out.alpha_composite(tinted(img), (int(round((side - img.width) / 2.0)),
                                          int(round((side - img.height) / 2.0))))
    out.alpha_composite(piece, at)
    print('   source sprite %s #%d x %.3f (donor ink %d / yardstick #%d ink %d) -> %dx%d on %dx%d'
          % (H3_ART['sheet'], H3_ART['sequence'], k, _ink(donor), H3_ART['yardstick'],
             _ink(yard), w, h, side, side))
    return out


def sequence_indices(tag):
    """Every crosshair widget's three sequence index fields, as tool.exe reports them."""
    out = os.path.join(TEMP, '_hud_seq.xml')
    subprocess.run([os.path.join(H2EK, 'tool.exe'), 'export-tag-to-xml',
                    os.path.abspath(tag), out], cwd=H2EK, capture_output=True, text=True)
    x = open(out, encoding='utf-8', errors='replace').read()
    seg = x[x.index('<block name="bitmap widgets"'):]
    if '<block name="text widgets"' in seg:
        seg = seg[:seg.index('<block name="text widgets"')]
    rows = []
    for part in re.split(r'<element index="(\d+)"[^>]*>', seg)[1:]:
        nm = re.search(r'string id">([^<]+)<', part)
        ref = re.search(r'type="bitm">([^<]+)<', part)
        sq = re.findall(r'name="(fullscreen|halfscreen|quarterscreen) sequence index"'
                        r'[^>]*>(-?\d+)', part)
        if nm and ref and sq:
            rows.append((nm.group(1), ref.group(1), [int(v) for _k, v in sq]))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--section', default='reticle')
    a = ap.parse_args(argv)
    setup(a.key, a.section)

    donor = donor_image()
    art = h3_compose(donor) if H3_ART else compose(donor)
    d = np.asarray(donor)
    n = np.asarray(art)
    print('donor reticle %dx%d, %d ink pixels; the port\'s %d'
          % (donor.width, donor.height, int((d[:, :, 3] > 0).sum()),
             int((n[:, :, 3] > 0).sum())))

    # a dry run leaves the kit's source image alone: its picture goes to TEMP
    data = os.path.join(H2EK, 'data', REL) if a.write else TEMP
    os.makedirs(data, exist_ok=True)
    tif = os.path.join(data, NAME + '.tif')
    art.save(tif, compression=None)
    print('   wrote %s' % tif)
    png = os.path.join(TEMP, PREVIEW)
    Image.alpha_composite(Image.new('RGBA', art.size, (20, 20, 24, 255)), art).save(png)
    print('   preview %s' % png)
    if not a.write:
        print('(dry run -- pass --write)')
        return

    dest = os.path.join(TAGS, PORT + '.bitmap')
    if not os.path.exists(dest):
        shutil.copy(os.path.join(TAGS, DONOR + '.bitmap'), dest)
    p = subprocess.run([os.path.join(H2EK, 'tool.exe'), 'bitmaps', REL],
                       cwd=H2EK, capture_output=True, text=True)
    for line in ((p.stdout or '') + (p.stderr or '')).replace(chr(13), chr(10)).split(chr(10)):
        line = ' '.join(line.split())
        if NAME in line or 'bitmap created' in line:
            print('   | %s' % line)

    hud = os.path.join(TAGS, HUD + '.new_hud_definition')
    have = h2_tagref.references(hud)
    import h2_port_scope
    if ONLY:
        # `widgets`: those widgets only, each the k-th copy of HUD_FROM in widget order, the last first
        for idx, name, ref, _sq in reversed(h2_port_scope.widgets(hud)):
            if name not in ONLY or ref != HUD_FROM:
                continue
            nth = sum(1 for i, _n, r, _s in h2_port_scope.widgets(hud) if r == HUD_FROM and i < idx)
            h2_tagref.set_reference(hud, 'bitm', HUD_FROM, PORT, nth=nth)
    elif ('bitm', PORT) in have:
        print('   the HUD already points at the port reticle')
    else:
        try:
            h2_tagref.set_reference(hud, 'bitm', HUD_FROM, PORT, every=True)
        except ValueError:
            # every=True refuses when another record has the path's length (the Energy Blade's HUD:
            # crosshair + crosshair_friendly, and a third 47-character bitmap -- the Gravity Hammer,
            # 2026-10-29): one copy at a time, as h2_port_hud_plate does
            for _k in range(have.count(('bitm', HUD_FROM))):
                h2_tagref.set_reference(hud, 'bitm', HUD_FROM, PORT, nth=0)
    import h2_tagfield
    for idx, _name, ref, seq in h2_port_scope.widgets(hud):
        if ref == PORT and any(seq):
            for field in ('fullscreen', 'halfscreen', 'quarterscreen'):
                h2_tagfield.set_field(hud, field + ' sequence index', 0, 'bitmap widgets', idx)
    print('the crosshair widgets now read:')
    for name, ref, seq in sequence_indices(hud):
        if 'reticle' in ref or 'crosshair' in name:
            print('   %-22s %-46s %s' % (name, ref.split(B)[-1], seq))


if __name__ == '__main__':
    main()
