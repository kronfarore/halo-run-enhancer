r"""A Halo 4 scope screen, drawn by Halo 1 as Halo 4 draws it (the Forerunner scopes redone, 2026-12-29). Run by
h1_pickable_weapons make_hud, HUD key `zoom_picture`; it replaces `zoom_glyphs` and `scope` `dark_bands` of a polyart scope.

HOW HALO 1 DRAWS A ZOOM OVERLAY, measured on the user's own test shots of October (LightRifle boots 4 and 6, Cannon boot 3):
    seen = sprite BRIGHTNESS x overlay colour + scene x (1 - sprite OPACITY)      brightness and opacity are independent
  * a white sprite with a faint opacity therefore ADDS its full colour ('MCC draws every non-zero texel near-opaque')
  * classic graphics read the grey a8y8 `hud_reticles`: one colour an overlay. The 32-bit `_r` twin is Anniversary's (its crosshairs
    hold white at opacity 0 all round, a solid square by this rule, never seen in classic), and Anniversary does not work in rebuilt
    levels (the user): these pictures' slots stay EMPTY there, two thirds of their size saved
  * the sprite is smoothed when magnified (simulated against boot 4: smoothed fits twice as well as pixel by pixel)
  * a HUD unit = 1.125 px at 1080p (1080 / 480 / 2), a sheet px = 0.5625 px x the overlay scale; the sprite sits CENTRED on
    960, 540 + offset x 1.125, its registration point ignored; offsets are whole units
So Halo 4's rule, screen = (world + frame + wash) x (1 - vignette), needs no fitting (Halo 2's one alpha blend does):
  * the vignette is the zoom MASK's darkness (it dims the world, not the HUD), `scope` `dark_picture`
  * frame and wash x (1 - vignette) are ADDED: opacity 1 / 255 where there is brightness (0 = the a8y8 writer clears it)
  * the frame has ONE tint; above 1 the red is full and only green grows (orange -> yellow): layer 1 = the tint x min(1, s),
    layer 2 = the green beyond it. h4_polyart_scope --cui --h1 writes both (h1_frame.png R / G) and the wash (h1_wash.png)
  * four sprites a layer, one a screen quarter, FADED into each other over 10 px: added pictures that share a seam sum up
    exactly, wherever the engine rounds them. The smooth wash is one stretched sprite.

    'zoom_picture': {'dir': <folder of the three PNGs>, 'colours': (tint, green, wash) RGB as printed, 'name': '<weapon> scope',
                     'index': [hud_reticles sequences: tl tr bl br, wash, tl2 tr2 bl2 br2 (, marks)], 'levels': zoom levels,
                     'marks': {'layout': [(art tag, left, top, w, h, flip x, flip y, opacity)], 'px_per_unit': 1.5}}
`marks`: crosshair art that Halo 4 shows only while zoomed, in the aim crosshair's own colour (CUI units from the centre).
"""
import copy
import os

import numpy as np
from PIL import Image

W, H = 1920, 1080
UNIT = 1.125                    # screen px a HUD unit
TEXEL = 0.5625                  # screen px a sheet px at overlay scale 1
SCALE = 1.95                    # the frame's overlay scale: 1.097 screen px a sheet px (a quarter fits 1024 x 512)
FADE = 5.0                      # px each side of the centre lines the quarters fade over
PARTS = ('tl', 'tr', 'bl', 'br', 'wash', 'tl2', 'tr2', 'bl2', 'br2', 'marks')


def read(folder, name):
    return np.asarray(Image.open(os.path.join(folder, name))).astype(np.float32) / 255


def sample(pic, cx, cy, w, h, kx, ky):
    """pic (screen px, its border going on beyond the screen) at the texel centres of a w x h sprite centred on (cx, cy)."""
    x = np.clip(cx + (np.arange(w) + .5 - w / 2.0) * kx - .5, 0, pic.shape[1] - 1)
    y = np.clip(cy + (np.arange(h) + .5 - h / 2.0) * ky - .5, 0, pic.shape[0] - 1)
    x0, y0 = np.minimum(x.astype(int), pic.shape[1] - 2), np.minimum(y.astype(int), pic.shape[0] - 2)
    fx, fy = (x - x0)[None, :], (y - y0)[:, None]
    g = lambda dy, dx: pic[np.ix_(y0 + dy, x0 + dx)]
    return (g(0, 0) * (1 - fx) + g(0, 1) * fx) * (1 - fy) + (g(1, 0) * (1 - fx) + g(1, 1) * fx) * fy


def sprite(v):
    """Brightness 0..1 -> the added sprite (opacity 1 / 255 where there is any)."""
    b = np.clip(np.round(v * 255), 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([b, b, b, (b > 0).astype(np.uint8)]), 'RGBA')


def quarter(pic, q):
    """(sprite, offset) of one screen quarter of a layer: the smallest power-of-two sheet cell round what is lit there."""
    ramp = lambda n, c: np.clip((c + FADE - (np.arange(n) + .5)) / (2 * FADE), 0, 1).astype(np.float32)
    wx, wy = ramp(W, W / 2.0), ramp(H, H / 2.0)
    part = pic * (wx if q[1] == 'l' else 1 - wx)[None, :] * (wy if q[0] == 't' else 1 - wy)[:, None]
    lit = part > 0.5 / 255
    if not lit.any():
        return None
    k, box = SCALE * TEXEL, []
    for line, n in ((lit.any(0), W), (lit.any(1), H)):
        at = np.flatnonzero(line)
        lo, hi = at[0] - 3.0, at[-1] + 4.0                  # an empty rim; at the screen's edge 6 px beyond it
        lo, hi = (-6.0 if at[0] < 2 else lo), (n + 6.0 if at[-1] > n - 3 else hi)
        size = 1 << int(np.ceil(np.log2((hi - lo + 2 * UNIT) / k)))
        # spare room goes to the OUTER side: the sprite ends just past what is lit towards the middle
        c = hi + UNIT / 2 - size * k / 2 if hi <= n / 2.0 + 20 else lo - UNIT / 2 + size * k / 2
        box.append((size, int(round((c - n / 2.0) / UNIT))))
    (w, ox), (h, oy) = box
    v = sample(part, W / 2.0 + ox * UNIT, H / 2.0 + oy * UNIT, w, h, k, k)
    return sprite(v), (ox, oy), (SCALE, SCALE)


def pictures(Z):
    """[(part, sprite image, offset, (scale x, y), overlay RGB or None = the aim crosshair's)]"""
    frame, wash = read(Z['dir'], 'h1_frame.png'), read(Z['dir'], 'h1_wash.png')
    tint, green, washed = Z['colours']
    out = [('wash', sprite(sample(wash, W / 2.0, H / 2.0, 512, 512, 4.0, 2.25)), (0, 0), (4.0 / TEXEL, 2.25 / TEXEL), washed)]
    for layer, rgb, end in ((0, tint, ''), (1, green, '2')):
        for q in PARTS[:4]:
            r = quarter(frame[..., layer], q)
            if r:
                out.append((q + end,) + r + (rgb,))
    M = Z.get('marks')
    if M:
        import h4_tags
        k, w, h, ss = float(M['px_per_unit']), 256, 64, 8
        oy = -12                                            # HUD units: the brackets sit above the centre line
        cov = np.zeros((h * ss, w * ss), np.float32)
        for art, left, top, bw, bh, fx, fy, opacity in M['layout']:
            a = h4_tags.bitmap_images(art + '.bitmap')[0].convert('RGBA').getchannel('A')
            a = a.transpose(Image.FLIP_LEFT_RIGHT) if fx else a
            a = a.transpose(Image.FLIP_TOP_BOTTOM) if fy else a
            a = np.asarray(a.resize((int(bw * k * ss), int(bh * k * ss)), Image.LANCZOS)).astype(np.float32) / 255
            x, y = int(round((w / 2 + left * k) * ss)), int(round((h / 2 + top * k - oy * UNIT) * ss))
            if min(x, y) < 0 or x + a.shape[1] > w * ss or y + a.shape[0] > h * ss:
                raise SystemExit('zoom_picture marks: %s does not fit' % art)
            part = cov[y:y + a.shape[0], x:x + a.shape[1]]
            part += a * opacity * (1 - part)
        b = np.clip(cov.reshape(h, ss, w, ss).mean((1, 3)) * 255 + .5, 0, 255).astype(np.uint8)
        out.append(('marks', Image.fromarray(np.dstack([b] * 4), 'RGBA'), (0, oy), (1 / TEXEL,) * 2, None))
    return out


def simulate(Z, world, dark):
    """What Halo 1 shows at 1080p over `world` (H x W x 3, 0..1), the rule above: the offline check."""
    aff = lambda im, ox, oy, sx, sy: np.asarray(Image.fromarray(im).transform((W, H), Image.AFFINE, (
        1 / (sx * TEXEL), 0, im.shape[1] / 2.0 - (W / 2.0 + ox * UNIT) / (sx * TEXEL),
        0, 1 / (sy * TEXEL), im.shape[0] / 2.0 - (H / 2.0 + oy * UNIT) / (sy * TEXEL)), Image.BILINEAR))
    out = world * (1 - dark[..., None])
    for _part, img, (ox, oy), (sx, sy), rgb in pictures(Z):
        a = np.asarray(img).astype(np.float32) / 255
        v, o = aff(a[..., 0], ox, oy, sx, sy), aff(a[..., 3], ox, oy, sx, sy)
        out = np.clip(v[..., None] * np.array(rgb or (120, 190, 255), np.float32) / 255 + out * (1 - o[..., None]), 0, 1)
    return out


MASK_X, MASK_Y = 1.5, 1.125     # screen px a mask texel: Halo 1 lays 1280 x 960 texels over the whole screen, whatever the mask's size


def dark_mask(path, n, power=1.0):
    """`scope` `dark_picture`: the vignette PNG (screen px) as a mask n texels tall and 2 n wide, the stock sniper's shape. 1024 x
    1024 ended at 192 and 1728 px, its last column repeated out to the screen's edge (seen by the user as 'a block to the left
    and right', boot 2); 2048 x 1024 covers the screen.
    `power` (`scope` `dark_power`): darker still, the light left ^ power -- the open lens stays open, nothing clips; the frame's
    pictures keep the brightness of the vignette they were rendered with."""
    v = np.asarray(Image.open(path)).astype(np.float32) / 255
    if 2 * n * MASK_X < W or n * MASK_Y < H:
        raise SystemExit('dark_picture: a mask of %d x %d texels does not cover the screen (size 1024)' % (2 * n, n))
    return 1 - (1 - sample(v, W / 2.0, H / 2.0, 2 * n, n, MASK_X, MASK_Y)) ** power


def add(d, Z, write):
    """The zoom crosshair with one overlay a sprite, appended to the HUD `d`; the sprites into both sheets."""
    import h1_add_reticle as AR
    import h1_hud_sheet
    xs = d.crosshairs.STEPTREE
    aim = [c for c in xs if c.crosshair_type.enum_name == 'aim'][0]
    xs.append(copy.deepcopy(aim))
    zc = xs[len(xs) - 1]
    zc.crosshair_type.set_to('zoom')
    zc.crosshair_bitmap.filepath = r'ui\hud\bitmaps\combined\hud_reticles'
    ovs = zc.crosshair_overlays.STEPTREE
    tmpl = copy.deepcopy(ovs[0])
    ovs[:] = []
    index = dict(zip(PARTS, Z['index']))
    blank = Image.new('RGBA', (4, 4), (0, 0, 0, 0))
    done = {p: [(blank, (2, 2))] for p in index}            # a part this weapon does not need: its slot emptied
    for part, img, (ox, oy), (sx, sy), rgb in pictures(Z):
        done[part] = [(blank, (2, 2))] + [(img, (img.width // 2, img.height // 2))] * Z.get('levels', 1)
        ovs.append(copy.deepcopy(tmpl))
        o = ovs[len(ovs) - 1]
        o.sequence_index = index[part]
        o.anchor_offset.x, o.anchor_offset.y = ox, oy
        o.width_scale, o.height_scale = sx, sy
        o.scaling_flags.data = 0
        # WITH an opacity byte: the aim crosshair's colour carries 0, which a zoom overlay may not draw (Needle Rifle, boot 4)
        o.default_color = (255 << 24) | ((rgb[0] << 16 | rgb[1] << 8 | rgb[2]) if rgb else o.default_color & 0xFFFFFF)
        o.type.data = 0
        print('   zoom picture %-5s #%-3d %4d x %-4d at %d, %d  colour %s' % (part, index[part], img.width, img.height, ox, oy,
                                                                             rgb or "the crosshair's"))
    if len(ovs) > 16:
        raise SystemExit('zoom_picture: %d overlays (a crosshair holds 16)' % len(ovs))
    if write:
        for sheet in ('hud_reticles', 'hud_reticles_r'):
            for part, frames in done.items():
                if sheet.endswith('_r'):
                    frames = [(blank, (2, 2))] * len(frames)
                h1_hud_sheet.put_frames(sheet, '%s %s' % (Z['name'], part), frames, AR.TEMPLATE_SEQ, index[part])
