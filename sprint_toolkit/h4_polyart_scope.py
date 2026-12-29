r"""A Halo 4 polyart SCOPE (a .cui_screen's zoom-only 3D vector frame) as Halo 1 zoom-glyph quadrant
PNGs (the LightRifle, C4 2026-10-15; user: 'orange overlays'). Halo 1's zoom mask can only darken, so
the coloured frame is drawn as zoom-type crosshair overlays (h1_pickable_weapons `zoom_glyphs`
`image`), one per screen quadrant.

  1. every polyart piece rasterized through its own camera at 1920 x 1080 (h4_polyart): WIRES at
     `wire_alpha`, HOLO fills (translucent panels) at `fill_alpha`
  2. the fit to the source screenshot (the CUI's parallax / zoom-in animation moves the frame): scale
     x / y about the screen centre, then (dx, dy) px -- found by maximising the overlap with the
     screenshot's saturated orange (`--fit <screenshot>`), or given
  3. four quadrants, each downsampled by `down` (a sheet px = `down` screen px), registered at the
     screen centre (their inner corner)

    python h4_polyart_scope.py <out dir> <polyart folder> --wires a,b,.. --fills c,d,.. [--fit shot.png]
        [--xform sx,sy,dx,dy] [--down 2]

THE WHOLE SCREEN AS HALO 4 LISTS IT (2026-12-29; the pieces picked by hand above draw one flat colour, no dark surround):
    python h4_polyart_scope.py <out dir> <..._scope.cui_screen> --cui --xform sx,sy,dx,dy
Every visible polyart widget of the CUI screen with its OWN tint, opacity and scale. HOW HALO 4 DRAWS THEM, measured on the
user's three zoom screenshots (2026-12-29; LightRifle 4 / 1 / 2 levels of 255 off in R / G / B, Incineration Cannon no bias):
    screen = (world + sum of tint x opacity x coverage) x (1 - vignette)          all of it in SCREEN (gamma) space
  * blend 1 ADDS in gamma space (linear light, the first reading, is 10 - 35 levels too bright in green and turns the whole
    lens brown: the `screen_color` wash is weak, +0.05 .. +0.14 red)
  * overlapping triangles of one mesh add up: the holo panels are double sheets (h4_polyart.raster `add`)
  * blend 15 (the black `vignette`) lies over EVERYTHING, wherever the screen lists it
--xform moves the frame; the screen colour and the vignette stay centred. Writes scope_rgba.png (1920 x 1080, straight alpha:
laid over the world it gives Halo 4's picture within the error printed) and scope_vignette.png (the vignette alone, L).
--h1 writes the layers apart for Halo 1, which can add them: h1_frame.png, h1_wash.png, scope_vignette.png and their colours.
--vignette scales the darkness: Halo 4's own is too much in Halo 2's darker rooms (Binary Rifle 0.6, Cannon 0.78 there).
"""
import argparse
import multiprocessing
import os
import re
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h4_polyart  # noqa: E402

W, H = 1920, 1080


def render(folder, names, pad=0):
    acc = np.zeros((H + 2 * pad, W + 2 * pad), np.float32)
    for n in names:
        acc = np.maximum(acc, h4_polyart.raster(h4_polyart.load(folder + '\\' + n), W, H, pad=pad))
    return acc


def place(img, sx, sy, dx, dy, pad=0):
    """img scaled about the screen centre, then shifted (dx, dy) px. `pad`: img is the padded raster (render's
    `pad`, C9): the screen window is cut from it after the move, so art from beyond the screen fills the edges."""
    h, w = img.shape
    W2, H2 = int(w * sx), int(h * sy)
    r = np.array(Image.fromarray(img.astype(np.float32)).resize((W2, H2), Image.BILINEAR))
    canvas = np.zeros((h + 2 * 400, w + 2 * 400), np.float32)
    ox, oy = 400 + (w - W2) // 2, 400 + (h - H2) // 2
    canvas[oy:oy + H2, ox:ox + W2] = r
    return canvas[400 + pad - dy:400 + pad - dy + H, 400 + pad - dx:400 + pad - dx + W]


def fit(img, shot):
    s = np.array(Image.open(shot).convert('RGB').resize((W, H))).astype(float)
    R, G, B = s[..., 0], s[..., 1], s[..., 2]
    mask = ((R > 220) & (G > 70) & (G < 190) & (B < 110) & (R - G > 60)).astype(float)
    best = None
    for sx in np.arange(0.85, 1.2, 0.025):
        for sy in np.arange(0.85, 1.25, 0.025):
            for dy in range(-200, 41, 8):
                for dx in (-16, -8, 0, 8, 16):
                    c = place(img, sx, sy, dx, dy)[::4, ::4]
                    v = (c * mask[::4, ::4]).sum() / (c.sum() + 1e-6)
                    if best is None or v > best[0]:
                        best = (v, round(sx, 3), round(sy, 3), dx, dy)
    print('fit: overlap %.3f -> scale x %s y %s, shift %d %d px' % best)
    return best[1:]


def cui_pieces(rel, theme='resolution_widescreen theme_default'):
    """[(widget, polyart tag, tint (r, g, b), opacity, scale, blend mode)] of a .cui_screen, in its drawing order.
    A screen holds one overlay a resolution + theme (the scopes: six); the others hold other values: only `theme` is read.
    A tint of 0 / 0 / 0 is usually BOUND to another widget's (`property bindings`: the LightRifle's and Binary Rifle's
    layers all copy one): followed here."""
    import h4_tags
    t = open(h4_tags.export_xml(rel), encoding='utf-8', errors='replace').read()
    bound = {}
    i = t.find('<block name="property bindings"')
    for part in re.split(r'\n +<element index="\d+"', t[i:t.index('</block>', i)])[1:] if i >= 0 else ():
        v = re.findall(r'<field name="[^"]+" value="([^"]*)"', part)
        for k in range(len(v) - 3):
            if v[k + 1] == v[k + 3] == 'prop_tint_color':
                bound[v[k + 2]] = v[k]
    t = t[t.index('<block name="overlays"'):]
    t = t[t.index('name="%s">' % theme):]
    t = re.split(r'\n {12}</element>', t, maxsplit=1)[0]
    out, tints = [], {}
    for part in re.split(r'\n {20}<element index="\d+" name="', t)[1:]:
        props = dict(re.findall(r'<field name="name" value="prop_([^"]*)" type="string id"/>\s*'
                                r'<field name="value" value="([^"]*)"', part))
        name = part[:part.index('"')]
        tints[name] = tuple(float(x) for x in props.get('tint_color', '1,1,1,1').split(',')[1:])
        ref = props.get('polyart_reference')
        if not ref or props.get('visible', '1') == '0':
            continue
        out.append((name, ref.split(',')[0], None, float(props.get('opacity', 1)),
                    float(props.get('scale', 1)), int(props.get('alpha_blend_mode', 1))))
    if not out:
        raise SystemExit('no polyart widgets read from ' + rel)

    def tint(name, depth=0):
        return tint(bound[name], depth + 1) if name in bound and depth < 8 else tints[name]
    return [(r[0], r[1], tint(r[0])) + r[3:] for r in out]


def _piece(job):
    ref, ss, pad = job
    return h4_polyart.raster(h4_polyart.load(ref), W, H, ss=ss, pad=pad, add=True)


def cui_layers(rel, xf, pad=200, ss=2, vignette=1.0):
    """(frame, wash, vignette) of a scope .cui_screen on the 1920 x 1080 screen, float32: what Halo 4 ADDS (RGB, before the
    vignette dims it) as the frame's lines and panels and as the smooth `screen_color`, and the darkness 0..1 (`vignette`
    scales it, 1 = Halo 4's own)."""
    add, wash = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.float32)
    vig = np.zeros((H, W), np.float32)
    rows = cui_pieces(rel)
    with multiprocessing.Pool(3) as pool:                     # 23 pieces: 25 s one after the other
        drawn = pool.map(_piece, [(ref, ss, pad) for _n, ref, _t, _o, _s, _b in rows], chunksize=1)
    for (name, ref, tint, opacity, scale, blend), a in zip(rows, drawn):
        frame = blend == 1 and not ref.endswith('screen_color')
        x = xf if frame else (scale, scale, 0, 0)
        a = place(a, x[0], x[1], int(round(x[2])), int(round(x[3])), pad) * opacity
        print('   %-30s blend %-2d tint %.2f %.2f %.2f  opacity %.2f  scale %.2f' % ((name, blend) + tint + (opacity, scale)))
        if blend == 1:
            (add if frame else wash)[...] += a[..., None] * np.array(tint, np.float32)
        else:                                       # laid over everything, whatever its place in the list
            if max(tint) > 0:
                raise SystemExit('%s: a tint laid over is read as black only' % name)
            vig = np.maximum(vig, np.clip(a, 0, 1) * vignette)
    return add, wash, vig


def cui_picture(rel, xf, pad=200, ss=2, vignette=1.0):
    """(RGBA 0..1 straight alpha, vignette 0..1): cui_layers in one picture for an alpha blend (Halo 2)."""
    add, wash, vig = cui_layers(rel, xf, pad, ss, vignette)
    keep = 1 - vig
    add = (add + wash) * keep[..., None]
    rgba, err = one_texel(keep, add)
    print('   error of the one texel against the layers: mean %.3f, 99 %% below %.3f (0..1)' % (err.mean(), np.percentile(err, 99)))
    return rgba, vig


def one_texel(keep, add, worlds=(0.05, 0.13, 0.21, 0.3)):
    """The straight-alpha RGBA that, laid over the world, comes closest to world x keep + add (all in gamma space) over a
    range of worlds as dark as Halo 2's (its rooms measured 0.09 - 0.13 behind the scope; a brighter range, 0.1 - 0.4,
    mixed that brightness into the frame and turned Halo 4's orange pink). Opacity and colour are solved together: a colour
    above 1 cannot be drawn, so a weak opacity loses the red and the frame turns yellow (the first try, 2026-12-29).
    The opacity is searched on the picture's own 1/255 grid: 48 steps showed as faint bands across the lens."""
    h, w = keep.shape
    k, e = keep.reshape(-1), add.reshape(-1, 3)
    live = np.flatnonzero((k < 0.999) | (e.max(1) > 0.002))
    k, e = k[live], e[live]
    want = np.stack([np.clip(np.float32(x) * k[:, None] + e, 0, 1) for x in worlds]).astype(np.float32)
    mean, wm = want.mean(0), float(np.mean(worlds))
    best = np.full(len(live), np.inf, np.float32)
    A, C = np.zeros(len(live), np.float32), np.zeros((len(live), 3), np.float32)

    def attempt(a):                                         # one opacity for all texels, or one each
        c = np.clip((mean - (1 - a) * wm) / a, 0, 1)
        d = np.zeros(len(live), np.float32)
        for x, o in zip(worlds, want):
            d += ((x * (1 - a) + c * a - o) ** 2).sum(1)
        m = d < best
        best[m], A[m], C[m] = d[m], (a[m, 0] if np.ndim(a) else a), c[m]
    for n in range(5, 256, 5):
        attempt(np.float32(n / 255))
    coarse = A.copy()
    for n in (-4, -3, -2, -1, 1, 2, 3, 4):
        attempt(np.clip(coarse + np.float32(n / 255), np.float32(1 / 255), 1)[:, None])
    out, err = np.zeros((h * w, 4), np.float32), np.zeros(h * w, np.float32)
    out[live, :3], out[live, 3] = C, A
    err[live] = np.sqrt(best / (3 * len(worlds)))
    return out.reshape(h, w, 4), err.reshape(h, w)


def three_colours(rgba, n=20000):
    """(min, max, foreground) RGB 0..255 that Halo 2's widget_gradient_flash mixes nearest to the picture
    (h2_port_scope `gradient`): min -> max, then max -> foreground; and the rms error (0..1)."""
    from scipy.optimize import minimize
    a, c = rgba[..., 3].ravel(), rgba[..., :3].reshape(-1, 3)
    m = np.flatnonzero(a > 0.03)
    c = c[np.random.default_rng(1).choice(m, n, p=a[m] / a[m].sum())]

    def off(p):
        lo, hi, fg = p.reshape(3, 3)
        g = np.clip(((c - lo) @ (hi - lo)) / (((hi - lo) ** 2).sum() + 1e-9), 0, 1)[:, None]
        b = np.clip(((c - hi) @ (fg - hi)) / (((fg - hi) ** 2).sum() + 1e-9), 0, 1)[:, None]
        return np.minimum(((lo + (hi - lo) * g - c) ** 2).sum(1), ((hi + (fg - hi) * b - c) ** 2).sum(1)).mean()

    r = minimize(off, [0, 0, 0, 1, .48, 0, 1, .8, .16], method='Powell', bounds=[(0, 1)] * 9,
                 options={'maxiter': 40, 'xtol': 1e-3, 'ftol': 1e-5})
    return [tuple(int(round(x * 255)) for x in r.x[i:i + 3]) for i in (0, 3, 6)], (r.fun / 3) ** 0.5


def h1_layers(rel, xf, pad=200, ss=2, vignette=1.0):
    """(frame H x W x 3 uint8, wash uint8, vignette, colours) for Halo 1, which adds pictures of one colour each
    (h1_zoom_picture): frame R = the tint's brightness, up to 1; frame G = the green beyond it; the wash."""
    add, wash, vig = cui_layers(rel, xf, pad, ss, vignette)
    keep = (1 - vig)[..., None]
    add, wash = add * keep, wash * keep
    if max(add[..., 2].max(), wash[..., 2].max()) > 0.002:
        raise SystemExit('a blue part: not one orange tint')
    ratio = float((add[..., 1] * add[..., 0]).sum() / (add[..., 0] ** 2).sum())
    one = np.clip(add[..., 0], 0, 1)
    rest = np.clip(add[..., 1] - ratio * one, 0, 1)
    top, low = float(rest.max()), float(wash[..., 0].max())
    frame = np.dstack([one, rest / top, np.zeros_like(one)])
    c = lambda *v: tuple(int(round(x * 255)) for x in v)
    return ((frame * 255 + 0.5).astype(np.uint8), (wash[..., 0] / low * 255 + 0.5).astype(np.uint8), vig,
            (c(1, ratio, 0), c(0, top, 0), c(low, low * float(wash[..., 1].sum() / wash[..., 0].sum()), 0)))


def cui_main(a):
    xf = [float(x) for x in a.xform.split(',')]
    os.makedirs(a.out, exist_ok=True)
    if a.h1:
        frame, wash, vig, colours = h1_layers(a.folder, xf, a.pad or 200, vignette=a.vignette)
        Image.fromarray(frame).save(os.path.join(a.out, 'h1_frame.png'))
        Image.fromarray(wash).save(os.path.join(a.out, 'h1_wash.png'))
        Image.fromarray((vig * 255 + 0.5).astype(np.uint8)).save(os.path.join(a.out, 'scope_vignette.png'))
        print("wrote h1_frame.png / h1_wash.png / scope_vignette.png in %s\nh1_zoom_picture 'colours': %s" % (a.out, colours))
        return
    rgba, vig = cui_picture(a.folder, xf, a.pad or 200, vignette=a.vignette)
    Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(a.out, 'scope_rgba.png'))
    Image.fromarray((vig * 255 + 0.5).astype(np.uint8)).save(os.path.join(a.out, 'scope_vignette.png'))
    print('wrote scope_rgba.png / scope_vignette.png in', a.out)
    print("h2_port_scope 'gradient': %s   (rms error %.3f)" % three_colours(rgba))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    ap.add_argument('folder')
    ap.add_argument('--wires')
    ap.add_argument('--cui', action='store_true', help='<folder> is a scope .cui_screen: every layer as Halo 4 lists it')
    ap.add_argument('--vignette', type=float, default=1.0,
                    help="--cui: the darkness outside the lens, 1 = Halo 4's (Halo 2's Binary Rifle: 0.6, user)")
    ap.add_argument('--h1', action='store_true', help='--cui: the layers for Halo 1 (h1_zoom_picture) instead of one RGBA')
    ap.add_argument('--fills', default='')
    ap.add_argument('--wire-alpha', type=float, default=1.0)
    ap.add_argument('--fill-alpha', type=float, default=0.35)
    ap.add_argument('--fit')
    ap.add_argument('--xform')
    ap.add_argument('--pad', type=int, default=0,
                    help='px rasterized beyond every screen edge (C9): a moved frame keeps its outer art')
    ap.add_argument('--down', type=int, default=2)
    ap.add_argument('--band', help='y0,ramp,alpha: an orange fill beyond y0 px from the centre')
    a = ap.parse_args()
    if a.cui:
        return cui_main(a)
    if not a.wires:
        ap.error('--wires is needed without --cui')
    wires = render(a.folder, a.wires.split(','), a.pad)
    fills = render(a.folder, [x for x in a.fills.split(',') if x], a.pad)
    img = np.maximum(wires * a.wire_alpha, fills * a.fill_alpha)
    sx, sy, dx, dy = (fit(np.maximum(wires, fills), a.fit) if a.fit else
                      [float(x) for x in a.xform.split(',')])
    img = place(img, sx, sy, int(dx), int(dy), a.pad)
    if a.band:
        # `--band y0,ramp,alpha` screen px (the LightRifle, boot 6, user: 'fill the top and bottom with
        # the same orange as a test'): the glyph filled beyond y0 px from the centre, ramping in over
        # `ramp` px to `alpha` (before the glyph's normalize ^1.6 / x alpha) -- the orange tint a Halo 1
        # mask cannot give
        y0, ramp, k = (float(x) for x in a.band.split(','))
        yy = np.abs(np.arange(H) + 0.5 - H / 2.0)[:, None] * np.ones((1, W))
        img = np.maximum(img, k * np.clip((yy - y0) / ramp, 0.0, 1.0))
    os.makedirs(a.out, exist_ok=True)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(a.out, 'full.png'))
    cx, cy = W // 2, H // 2
    for name, (x0, y0) in (('tl', (0, 0)), ('tr', (cx, 0)), ('bl', (0, cy)), ('br', (cx, cy))):
        q = img[y0:y0 + cy, x0:x0 + cx]
        q = np.array(Image.fromarray(q.astype(np.float32)).resize((cx // a.down, cy // a.down), Image.BOX))
        A = (np.clip(q, 0, 1) * 255).astype(np.uint8)
        # a faint alpha pixel in each corner: the glyph's crop (h1_pickable_weapons: the content's
        # bounding box) is then the WHOLE quadrant -- MCC draws a zoom overlay centred on its sprite
        # (the registration point is ignored: the LightRifle's boot 3), so the offsets need a known crop
        for yy, xx in ((0, 0), (0, -1), (-1, 0), (-1, -1)):
            A[yy, xx] = max(A[yy, xx], 10)        # 10: survives `normalize` (^1.6), invisible
        white = np.full_like(A, 255)
        Image.fromarray(np.dstack([white, white, white, A]), 'RGBA').save(os.path.join(a.out, name + '.png'))
        print('%s: %d x %d, registration at the screen centre (%s)' % (
            name, cx // a.down, cy // a.down, 'inner corner'))


if __name__ == '__main__':
    main()
