r"""Make Halo 1's enemy-only Energy Sword and Fuel Rod pickable (HCEEK kit tags).

Halo 1 SHIPS both weapons -- the Elites' `weapons\energy sword\energy sword` and the
Grunts' `weapons\fuel rod gun\fuel rod` -- but as enemy-only items: each carries the weapon
flag `detonates_when_dropped` (the sword disperses, the fuel rod blows up 1.75-3 s after
landing), and neither has a first-person model, first-person animations or (the fuel rod)
a HUD. The user's call (2026-10-05): pick up the ORIGINAL weapons, behaviour unchanged --
the fuel rod keeps its 4-round magazine, 1.25 s charge and rod projectile.

What this writes, all idempotent, every stock tag backed up once as <tag>.before_pickable:

  weapon tag     detonates_when_dropped cleared; first-person model + animations named
                 (h1_fp_retarget.py builds those from Halo 3's FP animations); the fuel rod
                 gets its own HUD and its own melee damage (Halo 1: every weapon owns one)
  FP animations  melee key frames (Halo 3's primary_keyframe) and the stock Halo 1 sounds
                 that fit: the Elite's sword swing, the fuel rod's own melee, the PC fuel
                 rod's ready sound. Reload stays silent until the port's own sounds (step 10).
  fuel rod HUD   the PC fuel rod's (`weapons\plasma_cannon`: its crosshair and pickup icon)
                 with the Assault Rifle's magazine readout -- child `ui\hud\master rounds`
                 and a 4-tick meter from ammo_meter.py -- instead of its heat display
  player biped   `characters\cyborg\cyborg` is taught the two labels: `fr` from the PC fuel
                 rod's `pc` (plasmacannon class), `fb` from the oddball's `b` (pistol class).
                 Without the label the third-person pose has no animations (enemy AI in
                 the same case fell back to its default weapon, halo1-enemy-weapon-teaching).

The sword gets no HUD and no trigger -- exactly the oddball's setup (`weapons\ball\ball`:
no HUD interface, no triggers, own melee). Its FP model is its own world model; the
retarget poses that directly (h1_fp_retarget.py, 'same_space').

Maps must be REBUILT afterwards (h1_rebuild_all.py): every change here is a kit tag.

    python h1_pickable_weapons.py            # show what it would do
    python h1_pickable_weapons.py --write
"""
import argparse
import math
import copy
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import port_env  # noqa: E402,F401
from reclaimer.hek.defs.weap import weap_def  # noqa: E402
from reclaimer.hek.defs.antr import antr_def  # noqa: E402
from reclaimer.hek.defs.wphi import wphi_def  # noqa: E402
from reclaimer.hek.defs.proj import proj_def  # noqa: E402
from reclaimer.hek.defs.jpt_ import jpt__def  # noqa: E402
from reclaimer.hek.defs.actv import actv_def  # noqa: E402
from reclaimer.hek.defs.bitm import bitm_def  # noqa: E402
from reclaimer.hek.defs.ustr import ustr_def  # noqa: E402
import ports_h1  # noqa: E402

TAGS = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'HCEEK', 'tags')
BACKUP = '.before_pickable'
CYBORG = r'characters\cyborg\cyborg'

# per weapon: ports_h1/<weapon>.py, section 'pickable' (the energy sword, fuel rod and
# Sentinel Beam carry the full record of what each key does and why). RESERVED holds each
# port's reservations (pickup message pair, icon / reticle sequence, label): a new port
# writes at ITS reserved index, so sessions never collide.
WEAPONS = ports_h1.section('pickable')
RESERVED = {k: p.get('reservations', {}) for k, p in ports_h1.all_ports()}
MESSAGES = r'ui\hud\hud_item_messages'
STOCK_MESSAGES = 47       # entries 0..46 ship with the game; ports append (the SAW is 47/48)
ICONS = r'ui\hud\bitmaps\combined\hud_msg_icons'


def path(rel, ext):
    return os.path.join(TAGS, rel + ext)


def backup(p):
    if os.path.exists(p) and not os.path.exists(p + BACKUP):
        shutil.copy2(p, p + BACKUP)


def save(tag, p, write):
    if write:
        backup(p)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        tag.serialize(filepath=p, temp=False, backup=False)


def icon_sequence(name):
    """hud_msg_icons sequence index of a pickup icon added by add_msg_icon.py."""
    d = bitm_def.build(filepath=path(ICONS, '.bitmap')).data.tagdata
    names = [q.sequence_name for q in d.sequences.STEPTREE]
    if name not in names:
        raise SystemExit('no %r icon in hud_msg_icons -- run add_msg_icon.py first' % name)
    return names.index(name)


def message_index(lines, write, reserved=None):
    """Index of an appended pickup-message PAIR (Halo 1 reads index and index + 1),
    appending it once. Appending never moves an entry (h1_port_messages.py).

    `reserved` (the port's reservation, H1_PORT_PLAN.md): the pair goes at exactly that
    index -- the list is padded with EMPTY lines up to it, and a slot holding other text is
    refused -- so ports written in any order keep their numbers."""
    t = ustr_def.build(filepath=path(MESSAGES, '.unicode_string_list'))
    strs = t.data.tagdata.strings.STEPTREE
    texts = [s.data for s in strs]
    if reserved is not None:
        if reserved < STOCK_MESSAGES:
            raise SystemExit('message %d is a stock line' % reserved)
        have = texts[reserved:reserved + 2]
        if have == list(lines):
            return reserved
        if any(x for x in have):
            raise SystemExit('messages %d/%d hold %r, not %r -- another port\'s reservation?'
                             % (reserved, reserved + 1, have, lines))
        while len(strs) < reserved + 2:
            strs.append()
            strs[-1].data = ''
        for k, line in enumerate(lines):
            strs[reserved + k].data = line
        save(t, path(MESSAGES, '.unicode_string_list'), write)
        return reserved
    for i in range(STOCK_MESSAGES, len(texts) - 1):     # never a stock line: MCC overrides those
        if texts[i] == lines[0] and texts[i + 1] == lines[1]:
            return i
    i = len(strs)
    for line in lines:
        strs.append()
        strs[-1].data = line
    save(t, path(MESSAGES, '.unicode_string_list'), write)
    return i


def make_hud(w, key, write):
    """The weapon's own HUD interface, from the donor named in its 'hud' entry."""
    h = w['hud']
    t = wphi_def.build(filepath=path(h['donor'], '.weapon_hud_interface'))
    d = t.data.tagdata
    if 'meter' in h:                     # fuel rod: magazine readout in the RL's frame
        import ammo_meter
        import h1_rocket_meter
        mag = 4
        ro = wphi_def.build(filepath=path(h['readout'], '.weapon_hud_interface')).data.tagdata
        d.child_hud.filepath = ro.child_hud.filepath              # master plasma -> rounds
        for name, field, suffix in (('static_elements', 'interface_bitmap', '_alphas'),
                                    ('meter_elements', 'meter_bitmap', '_meters')):
            dst = getattr(d, name).STEPTREE
            dst[:] = []
            for e in getattr(ro, name).STEPTREE:
                if e.state_attached_to.enum_name != 'loaded_ammo':
                    continue
                e = copy.deepcopy(e)
                getattr(e, field).filepath = h['meter'] + suffix
                e.sequence_index = h1_rocket_meter.SEQ
                if name == 'meter_elements':             # ammo_meter.plan: see saw_weapon
                    e.alpha_multiplier = ammo_meter.plan(mag)[3]
                    e.alpha_bias = 1
                    e.value_scale = 0
                dst.append(e)
        fc = d.flash_cutoffs
        fc.heat_cutoff = 0
        fc.loaded_ammo_cutoff = 1
        fc.total_ammo_cutoff = 4
        if write:
            h1_rocket_meter.build(mag, h['meter'], h.get('art', 'rockets'))
    if 'ammo_meter' in h:                # a MAGAZINE gun's tick readout (the SAW's recipe)
        # ammo_meter.py draws one sheet sequence per magazine size: sequence 0 = the
        # weapon's own (default) magazine, the next = its balanced one (balance rows select
        # it, as the SAW's). The AR's two loaded-ammo elements point at sequence 0.
        import ammo_meter
        sizes, base = h['ammo_meter']['sizes'], h['ammo_meter']['base']
        for name, field, suffix in (('static_elements', 'interface_bitmap', '_alphas'),
                                    ('meter_elements', 'meter_bitmap', '_meters')):
            for e in getattr(d, name).STEPTREE:
                if e.state_attached_to.enum_name != 'loaded_ammo':
                    continue
                getattr(e, field).filepath = base + suffix
                e.sequence_index = 0
                if name == 'meter_elements':
                    e.alpha_multiplier = ammo_meter.step(sizes[0])
                    e.alpha_bias = 1             # the comparison is strict (saw_weapon.py)
                    e.value_scale = 0
        fc = d.flash_cutoffs                  # low-ammo flash: the donor's (AR: 10 of 60)
        fc.loaded_ammo_cutoff = round(fc.loaded_ammo_cutoff * sizes[0] / float(h.get('flash_base', 60)))
        if write:
            ammo_meter.main(*([str(n) for n in sizes] + [base]), art=h['ammo_meter'].get('art'))
    if h.get('drop_crosshairs'):
        # the SNIPER donor (the DMR, wave B1): its zoom overlays are typed AIM, not zoom
        # (crosshairs2 / _sm / caption: only-when-zoomed overlays), so the scope step's
        # zoom-type drop keeps them -- dropped by the donor's index, before the reticle step
        xs = d.crosshairs.STEPTREE
        for i in sorted(h['drop_crosshairs'], reverse=True):
            xs.pop(i)
    for kind, states in h.get('drop_elements', {}).items():
        # donor readouts the port does not have (the sniper's zoom angle ticks on `age`, its
        # distance / elevation numbers): `static` / `meter` / `number` elements by state
        blk = getattr(d, kind + '_elements').STEPTREE
        for i in range(len(blk) - 1, -1, -1):
            if blk[i].state_attached_to.enum_name in states:
                blk.pop(i)
    if 'reticle' in h:                   # a Halo 3 reticle, into Halo 1's sheet
        import h1_add_reticle
        seq = (h1_add_reticle.add(*h['reticle'], index=RESERVED.get(key, {}).get('reticle'),
                                  thicken=h.get('reticle_thicken', 0),
                                  layers=h.get('reticle_layers', ()),
                                  prefilter=h.get('reticle_prefilter', 0),
                                  scale=h.get('reticle_scale', 1.0),
                                  pixel=h.get('reticle_pixel', 0),
                                  centre=h.get('reticle_centre', h1_add_reticle.CENTRE),
                                  mips=h.get('reticle_mips', False),
                                  hard=h.get('reticle_hard', 0),
                                  min_width=h.get('reticle_min_width', 0),
                                  split=h.get('reticle_split', 0),
                                  xform=h.get('reticle_xform'),
                                  supersample=h.get('reticle_supersample', 1))
               if write else -1)
        for c in d.crosshairs.STEPTREE:
            if c.crosshair_type.enum_name == 'aim':
                if h.get('reticle_bitmap'):
                    # a donor whose aim crosshair draws from its OWN sheet (the sniper's
                    # ui\hud\bitmaps\sniper\hud_reticles_scope): the shared sheet the
                    # reticle went into
                    c.crosshair_bitmap.filepath = h['reticle_bitmap']
                for o in c.crosshair_overlays.STEPTREE:
                    if 'reticle_scaling' in h:     # the sniper's dont_scale_size (2): the
                        o.scaling_flags.data = h['reticle_scaling']   # pistol / BR's 0
                    o.sequence_index = seq
                    if h.get('reticle_scale'):
                        # the art drawn SMALLER in the sheet and the overlay scaled UP: Halo 1
                        # then MAGNIFIES the sprite (no texel skipped) instead of minifying it
                        # with no mipmaps (the Spartan Laser's fizzle, test 3). `reticle_overlay`
                        # sets the overlay factor apart from the art's (test 4: Halo 3's size)
                        o.width_scale = o.height_scale = h.get('reticle_overlay', 1.0 / h['reticle_scale'])
    if 'zoom_glyphs' in h:
        # COLOURED scope symbols (the Needle Rifle, boot 2, 2026-10-11: Reach's red / teal
        # translucent side glyphs -- a Halo 1 zoom mask can only darken). Each glyph = its own
        # hud_reticles sequence (MCC draws crosshair overlays only from the stock sheets, the
        # Spartan Laser's lesson) at its reserved `index`, the source sprite's alpha x `alpha`
        # on white, drawn `scale` (x, y) sheet px a source px; ONE zoom-type crosshair with an
        # overlay per glyph: `offset` (x, y) Halo 1 HUD units from the centre, `rgb` 0-255
        import h1_add_reticle as AR
        import h1_hud_sheet
        from PIL import Image
        xs = d.crosshairs.STEPTREE
        aim = [c for c in xs if c.crosshair_type.enum_name == 'aim'][0]
        xs.append(copy.deepcopy(aim))
        zc = xs[len(xs) - 1]
        # a ZOOM crosshair: Halo 1 draws sprite N of its sequence at zoom level N (boot 3: one
        # sprite showed unzoomed and turned into another zoomed; boot 4/5: an aim crosshair
        # with 'show only when zoomed' overlays drew nothing) -> each glyph's sequence holds
        # an EMPTY sprite 0 (unzoomed) and the glyph as sprite 1 (the first zoom level)
        zc.crosshair_type.set_to('zoom')
        zc.crosshair_bitmap.filepath = h.get('reticle_bitmap', zc.crosshair_bitmap.filepath)
        ovs = zc.crosshair_overlays.STEPTREE
        tmpl = copy.deepcopy(ovs[0])
        ovs[:] = []
        for G in h['zoom_glyphs']:
            if write:
                # `levels` [png, ...] (the Binary Rifle, C6 boot 1: 'zoom stage 2 is missing' -- Halo 1 draws
                # sprite N at zoom level N, and the sequence held only sprite 1): further images, one a
                # further zoom level, each processed as `image` (same `reg`, scale, alpha). Opt-in
                blank = Image.new('RGBA', (4, 4), (255, 255, 255, 0))
                frames = [(blank, (2, 2))]
                for src in ([G['image']] + list(G.get('levels', ())) if 'image' in G else [None]):
                    if 'image' in G:
                        # `image` (the LightRifle, C4): a prepared RGBA PNG as the glyph (Halo 4's polyart
                        # scope frame, rasterized and fitted to the source screenshot), registered at
                        # `reg` px (default its centre)
                        art = Image.open(src).convert('RGBA')
                        rx, ry = G.get('reg', (art.width / 2.0, art.height / 2.0))
                    else:
                        art, (rx, ry) = AR.layer_art(*G['art'])
                    # `flip` 'x' / 'y' / 'xy': the art mirrored (the Plasma Launcher's scope rings:
                    # animated widgets, scale 0 in the chud -- in Reach they draw turned 180 deg)
                    if 'x' in G.get('flip', ''):
                        art, rx = art.transpose(Image.FLIP_LEFT_RIGHT), art.width - rx
                    if 'y' in G.get('flip', ''):
                        art, ry = art.transpose(Image.FLIP_TOP_BOTTOM), art.height - ry
                    if 'mirror4' in G:
                        # `mirror4` (dx, dy) art px: FOUR copies in one glyph -- the art centred at
                        # (dx, dy) from the glyph centre (y down), mirrored into the other quadrants (the
                        # Plasma Launcher's scope pips: one widget, 'mirror horizontal, vertical')
                        # (dx, dy) or (dx UPPER row, dy, dx LOWER row): the rows' own x (the Plasma
                        # Launcher, boot 7: 'the upper pips pushed outward, the lower ones perfect')
                        dx, dy, *dx_low = G['mirror4']
                        dx_low = dx_low[0] if dx_low else dx
                        W2 = 2 * (max(abs(int(dx)), abs(int(dx_low))) + art.width)
                        H2 = 2 * (abs(int(dy)) + art.height)
                        comp = Image.new('RGBA', (W2, H2), (255, 255, 255, 0))
                        for fx, fy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                            piece = art
                            if fx < 0:
                                piece = piece.transpose(Image.FLIP_LEFT_RIGHT)
                            if fy < 0:
                                piece = piece.transpose(Image.FLIP_TOP_BOTTOM)
                            layer = Image.new('RGBA', (W2, H2), (255, 255, 255, 0))
                            row_dx = dx if (fy * dy) <= 0 else dx_low      # dy < 0: the upper row
                            layer.paste(piece, (round(W2 / 2.0 + fx * row_dx - art.width / 2.0),
                                                round(H2 / 2.0 + fy * dy - art.height / 2.0)))
                            comp = Image.alpha_composite(comp, layer)
                        art, rx, ry = comp, W2 / 2.0, H2 / 2.0
                    sx, sy = G['scale']
                    a = art.split()[3].resize((round(art.width * sx), round(art.height * sy)), Image.LANCZOS)
                    if 'frame_alpha' in G:
                        # the glyph's grey FRAME faint, its coloured SYMBOL strong (boot 3: the
                        # whole sprite drew as a solid block): alpha x (frame + (1 - frame) x the
                        # source pixel's saturation)
                        import numpy as np
                        rgb = np.asarray(art.convert('RGB').resize(a.size, Image.LANCZOS)).astype(float)
                        sat = (rgb.max(2) - rgb.min(2)) / np.maximum(rgb.max(2), 1.0)
                        sat = sat / max(sat.max(), 1e-6)
                        k = G['frame_alpha'] + (1.0 - G['frame_alpha']) * sat
                        a = Image.fromarray(np.clip(np.asarray(a) * k, 0, 255).astype(np.uint8))
                    if G.get('normalize'):
                        # boot 6: Reach keeps these glyphs in ALPHA only and faint (max 98 / 255:
                        # symbol 50-98, frame 16-30, box fill ~16; RGB solid white) and MCC drew every
                        # non-zero texel near-opaque (solid boxes, the symbol dark) -> alpha / its max,
                        # ^`gamma` (the fill and frame fall away, the symbol stays), and the SAME
                        # intensity in RGB (whichever channel MCC weights)
                        import numpy as np
                        v = np.asarray(a).astype(float)
                        v = (v / max(v.max(), 1.0)) ** G.get('gamma', 1.0)
                        a = Image.fromarray(np.clip(np.round(v * 255), 0, 255).astype(np.uint8))
                    a = a.point(lambda v, k=G.get('alpha', 1.0): int(round(v * k)))
                    # the cell: the reticle's 256 px unless the glyph reaches past it (the LightRifle's
                    # quarter-screen frame pieces): then a square big enough, centred
                    SZ, CEN = AR.SIZE, AR.CENTRE
                    reach = max(rx * sx, a.width - rx * sx, ry * sy, a.height - ry * sy) + 4
                    if reach > min(CEN[0], CEN[1], SZ - CEN[0], SZ - CEN[1]):
                        SZ = 2 * int(reach + 1)
                        CEN = (SZ // 2, SZ // 2)
                    canvas = Image.new('L', (SZ, SZ), 0)
                    canvas.paste(a, (round(CEN[0] - rx * sx), round(CEN[1] - ry * sy)))
                    white = canvas if G.get('normalize') else Image.new('L', (SZ, SZ), 255)
                    img = Image.merge('RGBA', (white, white, white, canvas))
                    x0, y0, x1, y1 = canvas.getbbox()
                    x0, y0, x1, y1 = x0 - 2, y0 - 2, x1 + 2, y1 + 2
                    w2, h2 = 1 << (x1 - x0 - 1).bit_length(), 1 << (y1 - y0 - 1).bit_length()
                    crop = Image.new('RGBA', (w2, h2), (255, 255, 255, 0))
                    crop.paste(img.crop((x0, y0, x1, y1)), (0, 0))
                    frames.append((crop, (CEN[0] - x0, CEN[1] - y0)))
                for sheet in ('hud_reticles', 'hud_reticles_r'):
                    h1_hud_sheet.put_frames(sheet, G['name'], frames, AR.TEMPLATE_SEQ, G['index'])
            ovs.append(copy.deepcopy(tmpl))
            o = ovs[len(ovs) - 1]
            o.sequence_index = G['index']
            o.anchor_offset.x, o.anchor_offset.y = G['offset']
            if 'overlay' in G:
                # `overlay`: the overlay's width / height scale (the Plasma Launcher's scope RINGS,
                # ~312 px on the 1080p source screenshot: wider than a 256 px cell drawn at ~0.5
                # screen px a sheet px -- drawn smaller in the cell and magnified here)
                o.width_scale = o.height_scale = G['overlay']
            r, g, b = G['rgb']
            # ARGB WITH alpha (boot 4: alpha 0 drew nothing on an aim crosshair; the stock
            # sniper's zoom overlays carry 0xFF / 0x78) -- `a` 0-255, the sprite's own alpha on top
            o.default_color = (G.get('a', 255) << 24) | (r << 16) | (g << 8) | b
            o.type.data = 0                                      # not 'flashes when active'
    if 'zoom_picture' in h:
        # a Halo 4 scope screen as added layers (the Forerunner scopes, 2026-12-29): replaces zoom_glyphs
        import h1_zoom_picture
        h1_zoom_picture.add(d, h['zoom_picture'], write)
    if 'charge_crosshair' in h:
        # a CHARGE indicator (the Spartan Laser, test 1: Halo 3's triangle sweeping round the
        # reticle as it charges): Halo 1's `charge` crosshair type -- no stock HUD uses it --
        # on an own multi-frame bitmap (h1_add_reticle.orbit_frames), a copy of the aim
        # crosshair element repointed
        import h1_add_reticle
        C = h['charge_crosshair']
        if write:
            h1_add_reticle.orbit_frames(C['out'], *C['art'], n=C.get('frames', 16),
                                        prefilter=h.get('reticle_prefilter', 0),
                                        sheet_index=C.get('sheet_index'),
                                        art_scale=h.get('reticle_scale', 1.0), tight=C.get('tight', True),
                                        size=C.get('size', 512))
        xs = d.crosshairs.STEPTREE
        aim = [c for c in xs if c.crosshair_type.enum_name == 'aim'][0]
        xs.append(copy.deepcopy(aim))
        c = xs[len(xs) - 1]
        c.crosshair_type.set_to('charge')
        # `sheet_index`: the frames sit in hud_reticles (the aim's own sheet) at that index
        c.crosshair_bitmap.filepath = C['out'] if C.get('sheet_index') is None else aim.crosshair_bitmap.filepath
        for o in c.crosshair_overlays.STEPTREE:
            o.sequence_index = C.get('sheet_index') or 0
            o.frame_rate = C.get('frame_rate', 0)
            if h.get('reticle_scale'):
                o.width_scale = o.height_scale = 1.0 / h['reticle_scale']
    if 'scope' in h:                     # Halo 3's ZOOMED scope (h1_h3_scope.py): the BR, 2026-10-07
        # the whole zoom HUD replaced (user: the standard procedure): the screen-effect
        # mask = Halo 3's scope widgets baked, no blur, the donor's zoom crosshairs dropped
        import h1_h3_scope
        S = h['scope']
        if not d.screen_effect.STEPTREE and h.get('screen_effect_from'):
            # a donor HUD with NO zoom screen effect (the Beam Rifle: the plasma pistol's
            # heat + battery HUD) takes another HUD's (the sniper's: mask, convolution,
            # night vision) -- the mask itself is replaced below
            src = wphi_def.build(filepath=path(h['screen_effect_from'], '.weapon_hud_interface')).data.tagdata
            for se in src.screen_effect.STEPTREE:
                d.screen_effect.STEPTREE.append(copy.deepcopy(se))
        if write and 'chud' not in S:
            # NO chud (the LightRifle, C4: Halo 4's scope is polyart, drawn as coloured zoom_glyphs):
            # a CLEAR mask -- nothing darkened, alpha 0 (no blur: Halo 4's zoom has neither)
            import numpy as np
            n = S.get('size', 512)
            blur = None
            if S.get('blur_outside'):
                # `blur_outside` (rx, ry) texels (+ `blur_edge` texels): Halo 1's blur OUTSIDE an
                # ellipse round the lens (user, LightRifle boot 4: 'apply the H1 blur outside the
                # central circle') -- the mask's alpha, the donor's convolution
                rx, ry = S['blur_outside']
                wide = 2 * n if S.get('dark_picture') else n
                yy, xx = np.mgrid[0:n, 0:wide] + 0.5
                yy, xx = yy - n / 2.0, xx - wide / 2.0
                r = np.sqrt((xx / rx) ** 2 + (yy / ry) ** 2)
                edge = S.get('blur_edge', 12.0) / float(min(rx, ry))
                blur = np.clip((r - 1.0) / edge, 0.0, 1.0)
            dark = np.zeros((n, n))
            if S.get('dark_bands'):
                # `dark_bands` (y0, ramp texels, strength): the top and bottom of the view darkened
                # beyond y0 from the centre, ramping in over `ramp` (user, LightRifle boot 5: 'darken
                # the top and bottom area' -- Halo 4's visor shade above / below its scope frame)
                y0, ramp, k = S['dark_bands']
                yy = np.abs(np.mgrid[0:n, 0:n][0] + 0.5 - n / 2.0)
                dark = k * np.clip((yy - y0) / float(ramp), 0.0, 1.0)
            if S.get('dark_picture'):
                # `dark_picture`: the source's own vignette as a screen picture (h4_polyart_scope --cui --h1)
                import h1_zoom_picture
                dark = h1_zoom_picture.dark_mask(S['dark_picture'], n, S.get('dark_power', 1.0))
            h1_h3_scope.write(dark, S['out'], alpha=S.get('alpha', 0), blur=blur)
            print('   scope: clear mask (no chud)%s' % (', blurred outside %s' % (S['blur_outside'],)
                                                     if blur is not None else ''))
        elif write:
            dark, blur, used = h1_h3_scope.bake_maps(S['chud'], size=S.get('size', 512), span=S.get('span', 640.0),
                                                     aspect=S.get('aspect', 1.0), per_widget=S.get('per_widget'))
            h1_h3_scope.write(dark, S['out'], alpha=S.get('alpha', 255), blur=blur)
            print('   scope: ' + '; '.join(used))
        se = d.screen_effect.STEPTREE[0]
        se.mask.flags.only_when_zoomed = True
        se.mask.fullscreen_mask.filepath = S['out']
        se.mask.splitscreen_mask.filepath = S['out']
        for k in h.get('screen_effect_clear', ()):
            # a borrowed screen effect's extras switched off (the Beam Rifle took the sniper's:
            # its night vision and green desaturation; Halo 3's beam rifle has neither)
            blk = getattr(se, k)
            for f in blk.flags.NAME_MAP:
                setattr(blk.flags, f, False)
            blk.intensity = 0.0
        # the convolution stays the DONOR's: radius 0 smeared the zoomed view (BR tests 2-3)
        if 'blur_radius' in S:
            se.convolution.radius_out_bounds[0], se.convolution.radius_out_bounds[1] = S['blur_radius']
        xs = d.crosshairs.STEPTREE
        keep = len(xs) - 1 if 'zoom_glyphs' in h or 'zoom_picture' in h else None      # the glyphs' own (above)
        for i in range(len(xs) - 1, -1, -1):
            if xs[i].crosshair_type.enum_name == 'zoom' and i != keep:
                xs.pop(i)
    seq = icon_sequence(w['icon'])
    want = RESERVED.get(key, {}).get('icon')
    if want is not None and seq != want:
        raise SystemExit('%s: icon %r is hud_msg_icons #%d, reserved #%d' % (key, w['icon'], seq, want))
    d.messaging_information.sequence_index = seq
    # `fields` (dotted, opt-in, last): any HUD field (the Sticky Detonator, boot 1: the pistol's total-
    # ammo flash cutoff 13 flashed a 6-charge weapon -- the rocket launcher's 1)
    set_fields(d, h.get('fields', {}))
    save(t, path(h['out'], '.weapon_hud_interface'), write)
    return h['out']


def make_lunge(w, a, write):
    """The sword's fire button: a magazine and trigger in the plasma pistol's shape, firing
    an invisible short strike with the sword's own melee damage, and shoving the wielder.
    `strike` None: the trigger only -- the weapon's `bullet` entry builds the projectile (the
    Gravity Hammer: a strike that DETONATES with an area blast); `push` None: no shove."""
    L = w['lunge']
    tmpl = weap_def.build(filepath=path(L['template'], '.weapon')).data.tagdata.weap_attrs
    if L.get('strike'):
        # the strike: the AR bullet with everything visible or audible taken off
        pt = proj_def.build(filepath=path(L['strike_from'], '.projectile'))
        pd = pt.data.tagdata
        pd.obje_attrs.attachments.STEPTREE[:] = []
        ph = pd.proj_attrs.physics
        ph.initial_velocity = ph.final_velocity = L['velocity']
        ph.air_gravity_scale = 0.0
        ph.flyby_sound.filepath = ''
        if write:
            shutil.copy2(path(a.melee.player_damage.filepath, '.damage_effect'),
                         path(L['strike_damage'], '.damage_effect'))
        ph.impact_damage.filepath = L['strike_damage']                # = the melee's values
        pd.proj_attrs.detonation.maximum_range = L['range']
        hit = ''
        if L.get('hit_effect') and w.get('hit_sound'):
            from reclaimer.hek.defs.effe import effe_def
            src, hit = L['hit_effect']
            et = effe_def.build(filepath=path(src, '.effect'))
            parts = et.data.tagdata.events.STEPTREE[0].parts.STEPTREE
            for i in reversed(range(len(parts))):
                if parts[i].type.tag_class.enum_name != 'sound':
                    parts.pop(i)
            if len(parts) != 1:
                raise SystemExit('%s: want exactly one sound part' % src)
            parts[0].type.filepath = w['hit_sound']
            save(et, path(hit, '.effect'), write)
        for m in pd.proj_attrs.material_responses.STEPTREE:     # no bullet holes; the sword's hit
            m.effect.filepath = hit
            m.potential_response.effect.filepath = ''
            m.detonation_effect.filepath = ''
        save(pt, path(L['strike'], '.projectile'), write)
    if L.get('push'):
        # the shove: a zero-damage firing effect whose instantaneous acceleration is the lunge
        jt = jpt__def.build(filepath=path(L['push_from'], '.damage_effect'))
        dm = jt.data.tagdata.damage
        dm.instantaneous_acceleration = L['acceleration']
        dm.damage_lower_bound = L['push_damage']
        dm.damage_upper_bound[0] = dm.damage_upper_bound[1] = L['push_damage']
        mods = jt.data.tagdata.damage_modifiers
        for k in mods.desc['NAME_MAP']:
            setattr(mods, k, 1.0)
        save(jt, path(L['push'], '.damage_effect'), write)
    mags = a.magazines.STEPTREE
    mags[:] = []
    mags.append(copy.deepcopy(tmpl.magazines.STEPTREE[0]))        # all zero: no ammo
    trs = a.triggers.STEPTREE
    trs[:] = []
    trs.append(copy.deepcopy(tmpl.triggers.STEPTREE[0]))
    tr = trs[0]
    tr.flags.data = 0
    tr.flags.does_not_repeat_automatically = True
    tr.firing.rounds_per_second.__setitem__(0, L['rate'])
    tr.firing.rounds_per_second.__setitem__(1, L['rate'])
    tr.firing.error.__setitem__(0, 0.0)
    tr.firing.error.__setitem__(1, 0.0)
    tr.charging.charging_time = 0.0
    tr.charging.charge_hold_time = 0.0
    tr.charging.overcharged_action.set_to('none')
    tr.charging.charged_illumination = 0.0
    # a sword swing is not a gunshot: the plasma pistol template fires `loud`, which every
    # AI in earshot reacts to
    tr.firing.firing_noise.set_to('silent')
    tr.projectile.projectile.filepath = L.get('strike') or ''
    tr.projectile.error_angle.__setitem__(1, 0.0)
    tr.misc.heat_generated_per_round = 0.0
    tr.misc.age_generated_per_round = L['energy']
    tr.misc.illumination_recovery_time = 0.0
    for fe in tr.firing_effects.STEPTREE:
        fe.firing_effect.filepath = ''
        fe.misfire_effect.filepath = ''
        fe.empty_effect.filepath = ''
        fe.firing_damage.filepath = L.get('push') or ''
        fe.misfire_damage.filepath = ''
        fe.empty_damage.filepath = ''
    a.flags.cannot_fire_at_maximum_age = True
    a.age.misfire_start = 0.0
    a.age.misfire_chance = 0.0


def own_projectile(a, o, write):
    """Clone projectile -> detonation effect -> damage effect and repoint the chain, so the
    weapon fires tags nothing else names (verify the BUILT map: port_refs_audit idea)."""
    from reclaimer.hek.defs.effe import effe_def
    (p_src, p_own), (e_src, e_own), (j_src, j_own) = o['projectile'], o['effect'], o['damage']
    if write:
        shutil.copy2(path(j_src, '.damage_effect'), path(j_own, '.damage_effect'))
    et = effe_def.build(filepath=path(e_src, '.effect'))
    n = 0
    for ev in et.data.tagdata.events.STEPTREE:
        for part in ev.parts.STEPTREE:
            if part.type.filepath.lower() == j_src.lower():
                part.type.filepath = j_own
                n += 1
    if n != 1:
        raise SystemExit('%s: %d parts name %s' % (e_src, n, j_src))
    save(et, path(e_own, '.effect'), write)
    pt = proj_def.build(filepath=path(p_src, '.projectile'))
    det = pt.data.tagdata.proj_attrs.detonation
    if det.effect.filepath.lower() != e_src.lower():
        raise SystemExit('%s detonates %s, not %s' % (p_src, det.effect.filepath, e_src))
    det.effect.filepath = e_own
    save(pt, path(p_own, '.projectile'), write)
    for tr in a.triggers.STEPTREE:
        if tr.projectile.projectile.filepath.lower() == p_src.lower():
            tr.projectile.projectile.filepath = p_own


def set_fields(root, fields):
    """Fields by dotted path (a number indexes a block's elements); an enum by name, a
    bounds pair as a tuple."""
    for dotted, v in fields.items():
        *head, last = dotted.split('.')
        node = root
        for part in head:
            node = node.STEPTREE[int(part)] if part.isdigit() else getattr(node, part)
        if not hasattr(node, last):
            raise SystemExit('no field %s' % dotted)
        if isinstance(v, str) and hasattr(getattr(node, last), 'set_to'):
            getattr(node, last).set_to(v)
        elif isinstance(v, tuple):
            for i, x in enumerate(v):
                getattr(node, last)[i] = x
        else:
            setattr(node, last, v)


def scaled_particle_system(src, k, out_dir, write, tint=None):
    """An own copy of a particle system x k: each particle type's radius and each state's
    sprite scale (the Brute Shot's smaller explosion, test 1). `tint` {state name: (colour
    1 ARGB, colour 2 ARGB)}: those states recoloured (the Spartan Laser's red fire). Returns
    its path."""
    from reclaimer.hek.defs.pctl import pctl_def
    t = pctl_def.build(filepath=path(src, '.particle_system'))
    for pt in t.data.tagdata.particle_types.STEPTREE:
        pt.radius *= k
        # `@<type state>` (one ARGB): the TYPE-level state's colour MULTIPLIER (the Concussion
        # Rifle, boot 3: the fuel rod burst stayed green with every particle state violet --
        # its `birth` / `death` type states multiply by green)
        for st in pt.states.STEPTREE:
            argb = (tint or {}).get('@' + st.name)
            if argb:
                cm = st.color_multiplier
                cm.a, cm.r, cm.g, cm.b = argb
        for st in pt.particle_states.STEPTREE:
            st.scale[0], st.scale[1] = st.scale[0] * k, st.scale[1] * k
            for blk, argb in zip((st.color_1, st.color_2), (tint or {}).get(st.name, ())):
                blk.a, blk.r, blk.g, blk.b = argb
    own = out_dir + src.rsplit(os.sep, 1)[-1]
    save(t, path(own, '.particle_system'), write)
    return own


def add_particles(et, specs, write):
    """`add_particles` (own_explosion's, made a function for the Incineration Cannon's `reload_effect`):
    particle entries copied from other effects into effect `et` -- see own_explosion."""
    from reclaimer.hek.defs.effe import effe_def
    for A in specs:
        src = effe_def.build(filepath=path(A['from'], '.effect')).data.tagdata
        got = [q for ev in src.events.STEPTREE for q in ev.particles.STEPTREE
               if A['match'] in q.particle_type.filepath]
        if not got:
            raise SystemExit('%s: no particle matches %r' % (A['from'], A['match']))
        evs = et.data.tagdata.events.STEPTREE
        dst = evs[0].particles.STEPTREE
        if A.get('delay'):
            # a DELAYED ring (the Gravity Hammer's staggered rings): its own event, a copy of
            # event 0 without parts or particles, started `delay` s after the blast
            evs.append(copy.deepcopy(evs[0]))
            ev = evs[len(evs) - 1]
            ev.parts.STEPTREE[:] = []
            ev.particles.STEPTREE[:] = []
            ev.delay_bounds[0] = ev.delay_bounds[1] = A['delay']
            dst = ev.particles.STEPTREE
        for q in got:
            dst.append(copy.deepcopy(q))
            x = dst[len(dst) - 1]
            if 'count' in A:             # more of the same additive ring = brighter
                x.created_count[0] = x.created_count[1] = A['count']
            if 'offset' in A:            # in the LOCATION's frame (i = its direction)
                x.relative_offset.i, x.relative_offset.j, x.relative_offset.k = A['offset']
            if 'radius' in A:
                x.radius[0], x.radius[1] = A['radius']
            if 'location' in A:          # an index of THIS effect's locations (1 = 'gravity')
                x.location = A['location']
            if 'camera' in A:            # the Incineration Cannon's reload rings (boot 3: none seen in first person
                # -- a weapon effect spawns on the third-person weapon): 'first_person_if_possible' draws them on the
                # first-person gun, as the rocket's own FP firing smoke
                x.create_in_camera.set_to(A['camera'])
            if 'env' in A:               # the Grenade Launcher's EMP bolts (boot 3: 'air_only' ones
                # never showed at a ground detonation): 'any_environment'
                x.create_in_env.set_to(A['env'])
            if 'distribution' in A:      # boot 4: the plasma grenade's 'buildup_and_falloff' spreads
                # its bolts over ITS 2 s event -- in a 0 s explosion event none were created; 'start'
                x.distribution_function.set_to(A['distribution'])
            if 'particle' in A:
                # an OWN copy of the particle tag (the Gravity Hammer, boot 4: the stock ring
                # lives 0.1-0.2 s -- 3-6 frames, not seen): `lifespan` (lo, hi) s, `fade_out` s,
                # `radius_animation` (start, end) x the entry's radius
                from reclaimer.hek.defs.part import part_def
                Q = A['particle']
                qt = part_def.build(filepath=path(x.particle_type.filepath, '.particle'))
                qd = qt.data.tagdata
                if 'lifespan' in Q:
                    qd.lifespan[0], qd.lifespan[1] = Q['lifespan']
                if 'fade_out' in Q:
                    qd.fade_out_time = Q['fade_out']
                if 'radius_animation' in Q:
                    qd.rendering.radius_animation[0], qd.rendering.radius_animation[1] = Q['radius_animation']
                for name, on in Q.get('flags', {}).items():   # particle flags by name
                    setattr(qd.flags, name, on)
                if 'bitmap' in Q:
                    # its OWN sprite from a source game's MASK (the Grenade Launcher's EMP pulse:
                    # Reach's emp_mask, white in RGB, the mask in alpha; the entry's tint colours
                    # it): `mask` (a reach:/H3 bitmap path), `size` px, `out` the bitmap tag
                    import h1_hud_sheet
                    import h3_hud_art
                    from PIL import Image
                    M = Q['bitmap']
                    img, _ = h3_hud_art.decode(M['mask'])
                    a = img.getchannel('A').resize((M['size'], M['size']), Image.LANCZOS)
                    # `compile`: HCEEK's DXT5 (boot 9: a raw a8r8g8b8 particle sprite never drew),
                    # the mask PREMULTIPLIED (grey = alpha: right for additive and blended)
                    rgb = a if M.get('compile') else Image.new('L', a.size, 255)
                    # `opaque`: alpha 255 everywhere, the shape in the (premultiplied) colour on black
                    # -- the stock flash sprites' own form (boot 12: they decode fully opaque)
                    alpha = Image.new('L', a.size, 255) if M.get('opaque') else a
                    if write:
                        # `container`: another stock sheet to splice into (a larger one: the EMP's
                        # 128 px `shield charge rings`, one full-frame sprite)
                        h1_hud_sheet.sprite_bitmap(M.get('container', qd.bitmap.filepath),
                                                   Image.merge('RGBA', (rgb, rgb, rgb, alpha)), M['out'],
                                                   compile=M.get('compile', False))
                    qd.bitmap.filepath = M['out']
                if 'bitmap_copy' in Q:
                    # a byte COPY of an existing bitmap tag under an own path (a test: does Halo 1
                    # draw a particle sprite from a new path at all?)
                    src_b, dst_b = Q['bitmap_copy']
                    if write:
                        os.makedirs(os.path.dirname(path(dst_b, '.bitmap')), exist_ok=True)
                        shutil.copy2(path(src_b, '.bitmap'), path(dst_b, '.bitmap'))
                    qd.bitmap.filepath = dst_b
                save(qt, path(Q['out'], '.particle'), write)
                x.particle_type.filepath = Q['out']
            for bd in ((x.tint_lower_bound, x.tint_upper_bound) if 'tint' in A else ()):
                bd.a, bd.r, bd.g, bd.b = A['tint']
            if 'tint_bounds' in A:           # (lower ARGB, upper ARGB): a random tint per particle
                x.flags.tint_as_hsv = False
                for bd, c in zip((x.tint_lower_bound, x.tint_upper_bound), A['tint_bounds']):
                    bd.a, bd.r, bd.g, bd.b = c
            if 'spin' in A:                  # angular velocity bounds, deg/s
                x.angular_velocity[0], x.angular_velocity[1] = (math.radians(v) for v in A['spin'])


def own_explosion(pd, X, write, slot='detonation'):
    """An EXPLOSIVE projectile's own detonation (the Brute Shot, 2026-10-09: Halo 3's damage
    is the grenade's DETONATION damage, no impact damage): own copies of the template's
    detonation effect and of its damage part, the part repointed. The damage: `lower`,
    `upper` (two bounds), `radius` (inner, outer wu), `mods` {Halo 1 material: x} and
    `fields` (dotted, 4b); the effect: `swaps` {sound: own sound}, `drop_parts` (tag paths
    removed: the rocket's frag-grenade sound when the port brings its own).
    `part`: the effect's damage part to repoint when the effect is not the damage's own
    (the Brute Shot, test 1: the FRAG GRENADE's effect around the rocket's damage table) --
    matched by path AND class (the frag effect names a light of the same path).
    `scale`: a smaller (or larger) explosion -- every particle of the effect (radius,
    distribution radius) and an own copy of each particle-system part (each type's radius,
    each state's scale) under `out_dir`, x scale."""
    from reclaimer.hek.defs.effe import effe_def
    (e_src, e_own), (j_src, j_own) = X['effect'], X['damage']
    part_src = X.get('part', j_src)
    jt = jpt__def.build(filepath=path(j_src, '.damage_effect'))
    jd = jt.data.tagdata
    dm = jd.damage
    if 'lower' in X:
        dm.damage_lower_bound = X['lower']
    if 'upper' in X:
        dm.damage_upper_bound[0], dm.damage_upper_bound[1] = X['upper']
    if 'radius' in X:
        jd.radius[0], jd.radius[1] = X['radius']
    for mat, v in X.get('mods', {}).items():
        setattr(jd.damage_modifiers, mat, v)
    set_fields(jd, X.get('fields', {}))
    save(jt, path(j_own, '.damage_effect'), write)
    et = effe_def.build(filepath=path(e_src, '.effect'))
    n, found = 0, set()
    for ev in et.data.tagdata.events.STEPTREE:
        prts = ev.parts.STEPTREE
        for i in range(len(prts) - 1, -1, -1):
            if prts[i].type.filepath in X.get('drop_parts', ()):
                prts.pop(i)
            # `drop_classes`: every part of these classes (the Gravity Hammer, boot 5: only its
            # shockwave ring shows -- the plasma grenade's burst and light flash go; the light
            # shares its tag PATH with the damage part, so a path cannot name it)
            elif prts[i].type.tag_class.enum_name in X.get('drop_classes', ()):
                prts.pop(i)
        for part in prts:
            if (part.type.filepath.lower() == part_src.lower()
                    and part.type.tag_class.enum_name == 'damage_effect'):
                part.type.filepath = j_own
                n += 1
            new = X.get('swaps', {}).get(part.type.filepath)
            if new:
                found.add(part.type.filepath)
                part.type.filepath = new
            if X.get('scale') and part.type.tag_class.enum_name == 'particle_system':
                part.type.filepath = scaled_particle_system(part.type.filepath, X['scale'],
                                                            X['out_dir'], write, X.get('psys_tint'))
            if part.type.tag_class.enum_name == 'light' and X.get('light'):
                # an OWN recoloured copy of the explosion's light (the Spartan Laser: red)
                from reclaimer.hek.defs.ligh import ligh_def
                L = X['light']
                lt = ligh_def.build(filepath=path(part.type.filepath, '.light'))
                for bd in (lt.data.tagdata.color.color_lower_bound, lt.data.tagdata.color.color_upper_bound):
                    if bd.r or bd.g or bd.b:
                        bd.r, bd.g, bd.b = L['rgb']
                save(lt, path(L['out'], '.light'), write)
                part.type.filepath = L['out']
        # `drop_particles` (path substrings): the template explosion's own particles removed
        # (the Spartan Laser: the rocket's flare, gravel and smoke around a small beam splash)
        pts = ev.particles.STEPTREE
        for i in range(len(pts) - 1, -1, -1):
            if any(x in pts[i].particle_type.filepath for x in X.get('drop_particles', ())):
                pts.pop(i)
        # `particle_swaps` {old particle: new}: another particle type in place (the Spartan
        # Laser, test 4: the grenade's flare -> the energy flare of the charged plasma bolt)
        for q in pts:
            q.particle_type.filepath = X.get('particle_swaps', {}).get(q.particle_type.filepath,
                                                                       q.particle_type.filepath)
        # `particle_tint` (RGB) on the particles whose path holds one of `tint_match`
        for q in pts:
            if X.get('particle_tint') and any(x in q.particle_type.filepath for x in X.get('tint_match', ())):
                q.flags.tint_as_hsv = False
                for bd in (q.tint_lower_bound, q.tint_upper_bound):
                    bd.r, bd.g, bd.b = X['particle_tint']
        if X.get('scale'):
            for q in ev.particles.STEPTREE:
                q.radius[0], q.radius[1] = q.radius[0] * X['scale'], q.radius[1] * X['scale']
                dr = q.distribution_radius
                dr[0], dr[1] = dr[0] * X['scale'], dr[1] * X['scale']
    # `add_particles`: particle entries copied from ANOTHER effect into event 0, after the
    # scaling (the Gravity Hammer, boot 2: Halo 3's shockwave ring is a mesh particle Halo 1
    # does not have -- the Wraith mortar's own `light ring expand`, a ring lying perpendicular
    # to the effect's direction that grows x80): [{'from': effect, 'match': particle path
    # substring, 'radius': (lo, hi)[, 'tint': (a, r, g, b), 'location': index, 'count': n,
    # 'offset': (i, j, k), 'delay': s, 'particle': {own copy}]}]
    add_particles(et, X.get('add_particles', ()), write)
    # `add_damage`: further damage parts beside the explosion's (the Grenade Launcher's release:
    # Reach's tethered blast + its EMP) -- each an own copy of `from` (a damage effect) with
    # `lower`, `upper`, `radius`, `mods` (every Halo 1 material when `zero` is set: the rest 0)
    # and `fields`, appended to event 0 as a copy of the repointed damage part
    for A in X.get('add_damage', ()):
        at = jpt__def.build(filepath=path(A['from'], '.damage_effect'))
        ad = at.data.tagdata
        if 'lower' in A:
            ad.damage.damage_lower_bound = A['lower']
        if 'upper' in A:
            ad.damage.damage_upper_bound[0], ad.damage.damage_upper_bound[1] = A['upper']
        if 'radius' in A:
            ad.radius[0], ad.radius[1] = A['radius']
        if A.get('zero'):
            for mat in ad.damage_modifiers.desc['NAME_MAP']:
                setattr(ad.damage_modifiers, mat, 0.0)
        for mat, v in A.get('mods', {}).items():
            setattr(ad.damage_modifiers, mat, v)
        set_fields(ad, A.get('fields', {}))
        save(at, path(A['out'], '.damage_effect'), write)
        src_part = next(p for ev in et.data.tagdata.events.STEPTREE for p in ev.parts.STEPTREE
                        if p.type.filepath == j_own and p.type.tag_class.enum_name == 'damage_effect')
        prts = et.data.tagdata.events.STEPTREE[0].parts.STEPTREE
        prts.append(copy.deepcopy(src_part))
        prts[len(prts) - 1].type.filepath = A['out']
    # `add_projectiles`: a CLUSTER (the Incineration Cannon, C9: Halo 4's detonation effect spawns 5
    # submunitions 0.2 s after the burst; Halo 1's effect parts create projectiles too -- stock
    # `effects\bursts\ar burst` fires 6 AR bullets): [{'projectile': tag, 'count': n, 'velocity': (lo,
    # hi) wu PER TICK (measured, boot 3: 5 flew 154 wu/s), 'cone_deg': the random cone around the location's direction, 'delay': s, 'location':
    # index}] -- each its own event (a copy of event 0 without parts or particles), `count` parts
    for A in X.get('add_projectiles', ()):
        src_part = next(p for ev in et.data.tagdata.events.STEPTREE for p in ev.parts.STEPTREE
                        if p.type.filepath == j_own and p.type.tag_class.enum_name == 'damage_effect')
        evs = et.data.tagdata.events.STEPTREE
        evs.append(copy.deepcopy(evs[0]))
        ev = evs[len(evs) - 1]
        ev.parts.STEPTREE[:] = []
        ev.particles.STEPTREE[:] = []
        ev.delay_bounds[0] = ev.delay_bounds[1] = A.get('delay', 0.0)
        prts = ev.parts.STEPTREE
        for _ in range(A['count']):
            prts.append(copy.deepcopy(src_part))
            x = prts[len(prts) - 1]
            x.type.tag_class.set_to('projectile')
            x.type.filepath = A['projectile']
            x.velocity_bounds[0], x.velocity_bounds[1] = A['velocity']
            x.velocity_cone_angle = math.radians(A.get('cone_deg', 0.0))
            if 'location' in A:
                x.location = A['location']
    if n != 1:
        raise SystemExit('%s: %d parts name %s' % (e_src, n, part_src))
    if len(found) != len(X.get('swaps', {})):
        raise SystemExit('%s: %d of %d sound parts found' % (e_src, len(found), len(X['swaps'])))
    save(et, path(e_own, '.effect'), write)
    if slot == 'super':                  # the SUPERCOMBINE (the Needle Rifle): its own effect
        pd.super_detonation.filepath = e_own
    else:
        pd.detonation.effect.filepath = e_own


def own_beam(a, b, write):
    """The weapon's own projectile (a copy of `projectile[0]`, range set) and its own
    impact damage (a copy of `damage[0]`, damage + instantaneous acceleration set).
    The same for a BULLET (`bullet` key, the SMG): `velocity` sets initial = final speed
    (Reclaimer: world units per SECOND), and a value left out keeps the template's.
    `damage` None: no own impact damage (the Brute Shot: its damage is the `explosion`)."""
    p_src, p_own = b['projectile']
    if b.get('damage'):
        j_src, j_own = b['damage']
        jt = jpt__def.build(filepath=path(j_src, '.damage_effect'))
        dm = jt.data.tagdata.damage
        dm.damage_lower_bound = b['dmg']
        dm.damage_upper_bound[0] = dm.damage_upper_bound[1] = b['dmg']
        if 'acceleration' in b:
            dm.instantaneous_acceleration = b['acceleration']
        set_fields(jt.data.tagdata, b.get('fields', {}))  # step 4b on the damage effect (the BR)
        save(jt, path(j_own, '.damage_effect'), write)
    pt = proj_def.build(filepath=path(p_src, '.projectile'))
    pd = pt.data.tagdata.proj_attrs
    if b.get('damage'):
        pd.physics.impact_damage.filepath = j_own
    elif b.get('no_impact_damage'):
        # a projectile that deals NOTHING (the Spartan Laser's aiming tracer, Halo 3's
        # no-damage tracer: a copy of the sniper bullet, whose impact damage would ride along)
        pd.physics.impact_damage.filepath = ''
    if 'explosion' in b:
        own_explosion(pd, b['explosion'], write)
    if 'super_explosion' in b:
        # the SUPERCOMBINE (the Needle Rifle, wave B2): a Halo 1 projectile names its OWN
        # super_detonation effect (the needle: weapons\needler\effects\explosion, damage part
        # weapons\needler\explosion) -- own copies, the same keys as `explosion`. Only the
        # needle COUNT (7) is the engine's
        own_explosion(pd, b['super_explosion'], write, slot='super')
    if 'attached' in b:
        # the STUCK burst (the Plasma Launcher, wave B6): an own copy of `from` (a damage effect) as
        # the projectile's ATTACHED DETONATION DAMAGE -- Halo 1 deals it to the object the
        # projectile is stuck to, ON TOP of the area explosion (Reach: instead of it); `dmg`
        # (lower = upper unless `lower`), `mods` per material, `fields`
        A = b['attached']
        at = jpt__def.build(filepath=path(A['from'], '.damage_effect'))
        ad = at.data.tagdata
        ad.damage.damage_lower_bound = A.get('lower', A['dmg'])
        ad.damage.damage_upper_bound[0] = ad.damage.damage_upper_bound[1] = A['dmg']
        for mat, v in A.get('mods', {}).items():
            setattr(ad.damage_modifiers, mat, v)
        set_fields(ad, A.get('fields', {}))
        save(at, path(A['out'], '.damage_effect'), write)
        pd.physics.attached_detonation_damage.filepath = A['out']
    if 'range' in b:
        pd.detonation.maximum_range = b['range']
    for dotted, v in b.get('proj_fields', {}).items():   # step 4b on the projectile (the Beam Rifle)
        *head, last = dotted.split('.')
        node = pt.data.tagdata
        for part in head:
            node = getattr(node, part)
        if isinstance(v, str) and hasattr(getattr(node, last), 'set_to'):
            getattr(node, last).set_to(v)        # an enum by name (the Spike Rifle's timer start)
        elif isinstance(v, tuple):               # a bounds pair (the Spike Rifle's damage range)
            for i, x in enumerate(v):
                getattr(node, last)[i] = x
        else:
            setattr(node, last, v)
    if 'velocity' in b:
        if isinstance(b['velocity'], tuple):  # (initial, final): the Spike Rifle's slowing spike
            pd.physics.initial_velocity, pd.physics.final_velocity = b['velocity']
        else:
            pd.physics.initial_velocity = pd.physics.final_velocity = b['velocity']
    for resp, mats in b.get('default_responses', {}).items():
        # per Halo 1 material index, the DEFAULT response by name (the Spike Rifle's stuck
        # spike: 'attach', the needle's way; Halo 3's fizzles -> 'disappear')
        for i in mats:
            pd.material_responses.STEPTREE[i].response.set_to(resp)
    if 'model' in b:                         # a visible projectile (the stuck spike's gbxmodel)
        pt.data.tagdata.obje_attrs.model.filepath = b['model']
    for d_key in ('detonation_effect', 'started_effect'):
        if d_key not in b:
            continue
        # an OWN detonation effect copied from another projectile's (the Spike Rifle, test 2:
        # 'detonate like the needles, no damage' -- the needle's burst): particles whose path
        # holds one of `drop_particles` removed, the rest whose path holds one of `tint_match`
        # recoloured `tint` (RGB, not HSV); parts whose tag path is in `drop_parts` removed.
        # `started_effect`: the same for the projectile's DETONATION STARTED effect (the Plasma
        # Launcher: Halo 1 plays it when the fuse starts -- at rest / stuck: Reach's stick beep)
        from reclaimer.hek.defs.effe import effe_def
        D = b[d_key]
        et = effe_def.build(filepath=path(D['from'], '.effect'))
        for ev in et.data.tagdata.events.STEPTREE:
            pts = ev.particles.STEPTREE
            for i in range(len(pts) - 1, -1, -1):
                q = pts[i]
                if any(s in q.particle_type.filepath for s in D.get('drop_particles', ())):
                    pts.pop(i)
                else:
                    if D.get('tint') and any(s in q.particle_type.filepath for s in D.get('tint_match', ())):
                        q.flags.tint_as_hsv = False
                        for bound in (q.tint_lower_bound, q.tint_upper_bound):
                            bound.r, bound.g, bound.b = D['tint']
                    if D.get('scale'):           # every particle's radius (the spike's smaller burst)
                        q.radius[0], q.radius[1] = q.radius[0] * D['scale'], q.radius[1] * D['scale']
            prts = ev.parts.STEPTREE
            for i in range(len(prts) - 1, -1, -1):
                if prts[i].type.filepath in D.get('drop_parts', ()):
                    prts.pop(i)
            for q in prts:                       # `swaps` {part: own} (the Needle Rifle's burst sound)
                q.type.filepath = D.get('swaps', {}).get(q.type.filepath, q.type.filepath)
        save(et, path(D['out'], '.effect'), write)
        if d_key == 'started_effect':
            pd.physics.detonation_started.filepath = D['out']
        else:
            pd.detonation.effect.filepath = D['out']
    if 'reflect' in b:
        # a RICOCHET as the potential response (the Spike Rifle: Halo 3's spike bounces off
        # hard metal / rock / forerunner shields at 0-60 deg, chance 1): per Halo 1 material
        # index, potential response 'reflect', skip fraction 0 (Halo 1 SKIPS that fraction;
        # Halo 3 has a chance), impact angle (deg), optional impact velocity window, the
        # response's frictions and angular noise. The default response stays the template's
        # a LIST of such specs: one per angle group (the Needle Rifle: Reach's default 0-30,
        # hard terrain 0-75 and thick metal 0-85 deg)
        mr = pd.material_responses.STEPTREE
        for R, i in [(R, i) for R in (b['reflect'] if isinstance(b['reflect'], list) else [b['reflect']])
                     for i in R['materials']]:
            x = mr[i]
            pr = x.potential_response
            # `response`: another potential response by name (the Grenade Launcher: Reach's
            # grenade DETONATES on a steep fast hit and bounces otherwise)
            pr.response.set_to(R.get('response', 'reflect'))
            pr.skip_fraction = R.get('skip', 0.0)
            pr.impact_angle[0], pr.impact_angle[1] = (math.radians(a) for a in R['angle_deg'])
            pr.impact_velocity[0], pr.impact_velocity[1] = R.get('velocity', (0.0, 0.0))
            if R.get('effect_from_default', True):   # the template's impact effect on the bounce
                pr.effect.filepath = x.effect.filepath
            x.parallel_refriction = R.get('parallel_friction', x.parallel_refriction)
            x.perpendicular_friction = R.get('perpendicular_friction', x.perpendicular_friction)
            x.angular_noise = math.radians(R.get('noise_deg', 0.0))
    if 'keep_attachments' in b:
        # only these of the template projectile's attachments (indices; the Brute Shot keeps
        # the rocket's smoke contrail, drops its exhaust flame and its loop)
        att = pt.data.tagdata.obje_attrs.attachments.STEPTREE
        for i in range(len(att) - 1, -1, -1):
            if i not in b['keep_attachments']:
                att.pop(i)
    if b.get('drop_widgets'):
        # the template's object WIDGETS removed (the Brute Shot, test 5: the rocket's light-
        # volume exhaust streak rode the grenade, turning with the shot angle)
        pt.data.tagdata.obje_attrs.widgets.STEPTREE[:] = []
    if b.get('widget_tint'):
        # the template's LIGHT-VOLUME widget as an OWN recoloured copy (the Concussion Rifle, boot
        # 6: the fuel rod's `hunter fuel rod` volume IS its green glowing ball -- no attachment,
        # so every attachment colour test left it green): `out`, `hither` / `yon` ARGB on every
        # frame, `radius` x on both radii
        from reclaimer.hek.defs.mgs2 import mgs2_def
        W = b['widget_tint']
        for wd in pt.data.tagdata.obje_attrs.widgets.STEPTREE:
            if wd.reference.tag_class.enum_name != 'light_volume':
                continue
            vt = mgs2_def.build(filepath=path(wd.reference.filepath, '.light_volume'))
            # `map`: another sprite for the volume (the Incineration Cannon, boot 2: the fuel rod ball's `flares pr
            # overcharge` is cyan -- red 0.41 -- so no tint can make it orange; a MONOCHROME flare tints exactly)
            if 'map' in W:
                vt.data.tagdata.map.filepath = W['map']
                vt.data.tagdata.map_sequence_index = W.get('map_sequence', 0)
            for fr in vt.data.tagdata.frames.STEPTREE:
                for bd, argb in ((fr.tint_color_hither, W['hither']), (fr.tint_color_yon, W['yon'])):
                    bd.a, bd.r, bd.g, bd.b = argb
                fr.radius_hither *= W.get('radius', 1.0)
                fr.radius_yon *= W.get('radius', 1.0)
                # `length` x (the Incineration Cannon, boot 10: a light volume is a BEAM along the projectile's
                # direction -- the fuel rod's 0.55 wu -- on a bouncing bomblet it swung like a trail)
                fr.length *= W.get('length', 1.0)
            save(vt, path(W['out'], '.light_volume'), write)
            wd.reference.filepath = W['out']
    for i, spec in b.get('set_attachments', {}).items():
        # a kept attachment re-pointed (index AFTER keep_attachments): the Brute Shot's
        # trail = Halo 1's frag-grenade smoke effect in the rocket's exhaust-effect slot
        x = pt.data.tagdata.obje_attrs.attachments.STEPTREE[i]
        x.type.tag_class.set_to(spec['class'])
        x.type.filepath = spec['type']
        x.marker = spec.get('marker', x.marker)
        if 'copy' in spec:
            # an OWN copy of the attached effect, its particles `scale`d (radius) and
            # `count` x (the Brute Shot's trail, test 4: 'too fast to follow' -- bigger,
            # denser puffs read as a line)
            from reclaimer.hek.defs.effe import effe_def
            K = spec['copy']
            et = effe_def.build(filepath=path(spec['type'], '.effect'))
            for ev in et.data.tagdata.events.STEPTREE:
                for q in ev.particles.STEPTREE:
                    q.radius[0], q.radius[1] = q.radius[0] * K.get('scale', 1.0), q.radius[1] * K.get('scale', 1.0)
                    q.created_count[0] = int(round(q.created_count[0] * K.get('count', 1.0)))
                    q.created_count[1] = int(round(q.created_count[1] * K.get('count', 1.0)))
                    # `tint` (ARGB, RGB not HSV): every particle recoloured (the Concussion
                    # Rifle: the fuel rod's green trail sparks -> Reach's violet)
                    if 'tint' in K:
                        q.flags.tint_as_hsv = False
                        for bd in (q.tint_lower_bound, q.tint_upper_bound):
                            bd.a, bd.r, bd.g, bd.b = K['tint']
            save(et, path(K['out'], '.effect'), write)
            x.type.filepath = K['out']
    if 'hum' in b:                       # an own looping sound in flight (the Brute Shot)
        add_hum(pt.data.tagdata, b['hum'], write)
    if 'attachments_from' in b:          # e.g. a TRACER contrail (the BR takes the AR bullet's)
        src = proj_def.build(filepath=path(b['attachments_from'], '.projectile')).data.tagdata
        att = pt.data.tagdata.obje_attrs.attachments.STEPTREE
        att[:] = []
        for x in src.obje_attrs.attachments.STEPTREE:
            att.append(copy.deepcopy(x))
    if 'contrail' in b:                  # an OWN recoloured copy of the trail (the Beam Rifle)
        from reclaimer.hek.defs.cont import cont_def
        C = b['contrail']
        ct = cont_def.build(filepath=path(C['from'], '.contrail'))
        if 'velocity' in C:
            # the points' birth speed along the marker (the Brute Shot, test 1: the rocket's
            # 0..5 wu/s shot the trail off the grenade's arc -- 0 = it traces the path)
            pc = ct.data.tagdata.point_creation
            pc.velocity[0], pc.velocity[1] = C['velocity']
        for ps in ct.data.tagdata.point_states.STEPTREE:
            for bound in ((ps.color_lower_bound, ps.color_upper_bound) if 'rgb' in C else ()):
                bound.r, bound.g, bound.b = C['rgb']
            if 'width' in C:
                ps.width *= C['width']
            if C.get('no_physics'):          # a BEAM, not a vapour trail: the sniper's points
                ps.physics.filepath = ''     # ride smoke point physics and drift with the wind
        if 'blend' in C:                 # an ADDITIVE beam (the Spartan Laser: Halo 3's beam
            # systems glow; the sniper trail it copies is alpha-blended vapour)
            ct.data.tagdata.rendering.framebuffer_blend_function.set_to(C['blend'])
        contrail_look(ct, C)
        save(ct, path(C['out'], '.contrail'), write)
        n = 0
        atts = pt.data.tagdata.obje_attrs.attachments.STEPTREE
        for x in atts:
            if x.type.filepath.lower() == C['from'].lower():
                x.type.filepath = C['out']
                n += 1
                first = x
        if n != 1:
            raise SystemExit('%s: %d attachments name %s' % (p_own, n, C['from']))
        # `extra`: further contrails on the same marker (the Spartan Laser: a white-hot CORE
        # inside a wide red GLOW), each its own copy of `from` with the same keys
        for E in C.get('extra', ()):
            et = cont_def.build(filepath=path(E.get('from', C['from']), '.contrail'))
            for ps in et.data.tagdata.point_states.STEPTREE:
                if E.get('no_physics', C.get('no_physics')):
                    ps.physics.filepath = ''
            if 'blend' in E:
                et.data.tagdata.rendering.framebuffer_blend_function.set_to(E['blend'])
            contrail_look(et, E)
            save(et, path(E['out'], '.contrail'), write)
            if not any(x.type.filepath.lower() == E['out'].lower() for x in atts):
                atts.append(copy.deepcopy(first))
                atts[len(atts) - 1].type.filepath = E['out']
    if 'glow' in b:
        # a GLOWING projectile (the Brute Shot, test 1: 'the grenade is hard to see'; Halo 3
        # attaches a lens flare + light volume at fx_glow): own copies of a light and its
        # lens flare (the fuel rod's exhaust: radius 0 = the flare only), recoloured `rgb`,
        # the flare `flare_radius` wu, attached at `marker`
        from reclaimer.hek.defs.ligh import ligh_def
        from reclaimer.hek.defs.lens import lens_def
        G = b['glow']
        lt = ligh_def.build(filepath=path(G['light'][0], '.light'))
        ft = lens_def.build(filepath=path(lt.data.tagdata.lens_flare.filepath, '.lens_flare'))
        for r in ft.data.tagdata.reflections.STEPTREE:
            r.tint_color.a, r.tint_color.r, r.tint_color.g, r.tint_color.b = (1.0,) + tuple(G['rgb'])
            if 'flare_radius' in G:
                r.radius[0] = r.radius[1] = G['flare_radius']
                r.radius_scaled_by.set_to('none')
        save(ft, path(G['flare'], '.lens_flare'), write)
        ld = lt.data.tagdata
        for bound in (ld.color.color_lower_bound, ld.color.color_upper_bound):
            bound.a, bound.r, bound.g, bound.b = (1.0,) + tuple(G['rgb'])
        ld.lens_flare.filepath = G['flare']
        save(lt, path(G['light'][1], '.light'), write)
        att = pt.data.tagdata.obje_attrs.attachments.STEPTREE
        if not any(x.type.filepath == G['light'][1] for x in att):
            # `keep_attachments` () may have emptied the list (the Sticky Detonator, C8): a fresh entry
            if len(att):
                att.append(copy.deepcopy(att[0]))
            else:
                att.append()
            x = att[len(att) - 1]
            x.type.tag_class.set_to('light')
            x.type.filepath = G['light'][1]
            x.marker = G['marker']
            x.primary_scale.set_to('none')
            x.secondary_scale.set_to('none')
            x.change_color.set_to('none')
    if 'material_responses_from' in b:   # the impact effects per material (the Carbine: plasma)
        src = proj_def.build(filepath=path(b['material_responses_from'], '.projectile')).data.tagdata
        mr = pd.material_responses.STEPTREE
        mr[:] = []
        for x in src.proj_attrs.material_responses.STEPTREE:
            mr.append(copy.deepcopy(x))
    if 'material_effects_from' in b:
        # only the EFFECTS of another projectile's responses (the Beam Rifle close-out: Halo
        # 3's beam overpenetrates the same 11 materials as its sniper, but the plasma pistol
        # bolt's whole responses -- material_responses_from -- made them 'disappear'): the
        # template's response types stay, each material's effect / potential effect /
        # detonation effect come from `from` (same material index in Halo 1's fixed list)
        src = proj_def.build(filepath=path(b['material_effects_from'], '.projectile')).data.tagdata
        for x, y in zip(pd.material_responses.STEPTREE, src.proj_attrs.material_responses.STEPTREE):
            x.effect.filepath = y.effect.filepath
            x.potential_response.effect.filepath = y.potential_response.effect.filepath
            x.detonation_effect.filepath = y.detonation_effect.filepath
    if 'change_color' in b:
        # the projectile's CHANGE COLOUR A (the Beam Rifle, test 4: the impacts stayed
        # un-pink): `c generic` particles take their colour from the CREATING object's change
        # colour, here the projectile -- the plasma pistol bolt's runs magenta -> GREEN; the
        # sniper bullet has none. A copy of `from`'s block, both bounds `rgb`, RGB blend
        C = b['change_color']
        src = proj_def.build(filepath=path(C['from'], '.projectile')).data.tagdata
        ccs = pt.data.tagdata.obje_attrs.change_colors.STEPTREE
        ccs[:] = []
        cc = copy.deepcopy(src.obje_attrs.change_colors.STEPTREE[0])
        cc.flags.blend_in_hsv = False
        for bound in (cc.color_lower_bound, cc.color_upper_bound):
            bound.r, bound.g, bound.b = C['rgb']
        ccs.append(cc)
    if 'impact_tint' in b:
        # the impacts RECOLOURED (the Beam Rifle, test 3: 'green plasma on the ground, blue
        # smoke'): every response effect with a matching particle (path holds one of `match`)
        # or a `decals` swap gets an own copy under `out`, those particles tinted `rgb` (RGB,
        # not HSV: the stock tints blend in hue space), the decals swapped
        from reclaimer.hek.defs.effe import effe_def
        T = b['impact_tint']
        done = {}
        for x in pd.material_responses.STEPTREE:
            # `potential`: the POTENTIAL response's effect too (the Concussion Rifle, boot 4: the
            # fuel rod names each impact effect twice, and the untouched nested copy kept playing
            # the green burn); opt-in, the earlier ports keep their tags
            refs = [getattr(x, k) for k in x.desc['NAME_MAP']]
            if T.get('potential'):
                refs.append(x.potential_response.effect)
            for ref in refs:
                if not (hasattr(ref, 'filepath') and ref.filepath) or ref.tag_class.enum_name != 'effect':
                    continue
                src_e = ref.filepath
                if src_e not in done:
                    et = effe_def.build(filepath=path(src_e, '.effect'))
                    n = 0
                    for ev in et.data.tagdata.events.STEPTREE:
                        # `drop_particles` (path substrings, opt-in): the template's particles removed
                        # (the Sticky Detonator, boot 1: 'leftover plasma grenade effects' on a stick)
                        pts = ev.particles.STEPTREE
                        for i in range(len(pts) - 1, -1, -1):
                            if any(s in pts[i].particle_type.filepath for s in T.get('drop_particles', ())):
                                pts.pop(i)
                                n += 1
                        for q in ev.particles.STEPTREE:
                            if any(m in q.particle_type.filepath for m in T['match']):
                                q.flags.tint_as_hsv = False
                                for bound in (q.tint_lower_bound, q.tint_upper_bound):
                                    bound.r, bound.g, bound.b = T['rgb']
                                n += 1
                        for part in ev.parts.STEPTREE:
                            # `sounds` {stock sound: own}: the impact SOUND swapped too (the Plasma
                            # Repeater, boot 1: 'its own plasma impact sound' -- Reach's
                            # plasma_impacts_reach in place of Halo 1's plasmahit)
                            new = dict(T.get('decals', {}), **T.get('sounds', {})).get(part.type.filepath)
                            if new:
                                part.type.filepath = new
                                n += 1
                    if n:
                        own = T['out'] + src_e.rsplit('\\', 1)[-1]
                        save(et, path(own, '.effect'), write)
                        done[src_e] = own
                    else:
                        done[src_e] = src_e
                ref.filepath = done[src_e]
        print('   impacts: %d effect(s) recoloured' % sum(1 for k, v in done.items() if k != v))
    if 'impact_thin' in b:
        # the impact effect ON THE PLAYER, thinned (the Spike Rifle's Armed test: 'an impact
        # effect played on the player' at a high rate -- a hit plays the projectile's response
        # effect for the player's material, the AR's `impact cyborg shield` = 25 shield sparks
        # + a flash): per Halo 1 material index, an OWN copy of the response effect under
        # `out`, thinned and sized by THE HIT-EFFECT RULE (h1_hit_effect_load.thin_effect;
        # the SAW's own writer, saw_port_values.py, calls the same). LAST: after
        # material_responses_from / material_effects_from (the Carbine takes the plasma bolt's)
        import h1_hit_effect_load as HL
        for i in b['impact_thin']['materials']:
            x = pd.material_responses.STEPTREE[i]
            et, own, kept, total = HL.thin_effect(b['impact_thin'], x.effect.filepath)
            save(et, path(own, '.effect'), write)
            print('   impact on material %d: %s -> %s (%d of %d thinned particles kept)'
                  % (i, x.effect.filepath, own, kept, total))
            x.effect.filepath = own
    if b.get('clear_detonation_effects'):
        # no per-MATERIAL detonation effect (the Grenade Launcher, boot 5: its grenades are the
        # frag's, whose materials name their own -- `impact dirt` is a sound, `impact stone`
        # empty -- and a contact detonation showed none of the projectile's own explosion (the EMP
        # sparks); Halo 1's rocket leaves them empty and its own explosion plays)
        for x in pd.material_responses.STEPTREE:
            x.detonation_effect.filepath = ''
    if b.get('clear_response_effects'):
        # no impact effect on any material (the Spartan Laser's tracer: Halo 3's shows only a
        # faint glow; the sniper bullet's dust and sparks would read as a hit)
        for x in pd.material_responses.STEPTREE:
            x.effect.filepath = x.potential_response.effect.filepath = x.detonation_effect.filepath = ''
    save(pt, path(p_own, '.projectile'), write)
    # `triggers`: which triggers fire it (the Spartan Laser: trigger 0 the tracer a tap fires,
    # trigger 1 the beam a full charge fires); all of them by default
    trs = a.triggers.STEPTREE
    for i in b.get('triggers', range(len(trs))):
        trs[i].projectile.projectile.filepath = p_own


def contrail_look(ct, C):
    """A contrail's texture and point states (the Spartan Laser, test 1: 'thin and transparent,
    not epic'): `bitmap` (a solid beam texture instead of the sniper's vapour), `states`
    [{'duration': (lo, hi), 'transition': (lo, hi), 'width': wu, 'argb': (a, r, g, b)}] -- one
    per point state, the block resized to match (copies of its last state)."""
    d = ct.data.tagdata
    if 'bitmap' in C:
        d.rendering.bitmap.filepath = C['bitmap']
        # a SEQUENCED texture needs its sequence range (test 2: the plasma rifle contrail's
        # bitmap with the sniper's 0 / 0 drew NOTHING -- every stock contrail on it says 0 / 1)
        d.rendering.first_sequence_index, d.rendering.sequence_count = C.get('sequence', (0, 1))
    # `repeats` (u, v) texture repeats and `scroll` (u, v) texture animation -- a beam that MOVES
    # (the Focus Rifle, boot 3: 'the beam is a static image'; Reach scrolls its beam textures)
    if 'repeats' in C:
        d.rendering.texture_repeats_u, d.rendering.texture_repeats_v = C['repeats']
    if 'scroll' in C:
        d.rendering.texture_animation_u, d.rendering.texture_animation_v = C['scroll']
    # `secondary`: an ANIMATED SECONDARY MAP {'bitmap', 'anchor', 'function', 'period', 'scale'}
    # -- the Focus Rifle, boot 8 (user: 'the beam moves now'): the contrail's own u scroll drew
    # STATIC (every 30/s beam starts at the same phase); a map function with source 'none' runs on
    # GAME time, so a greyscale knot map sliding along the beam moves (it modulates the primary)
    if 'secondary' in C:
        S = C['secondary']
        sm = d.secondary_map
        sm.bitmap.filepath = S['bitmap']
        sm.anchor.set_to(S.get('anchor', 'with_primary'))
        sm.u_animation.source.set_to('none')
        sm.u_animation.function.set_to(S.get('function', 'slide'))
        sm.u_animation.period = S.get('period', 0.5)
        sm.u_animation.scale = S.get('scale', 1.0)
    if 'states' in C:
        sts = d.point_states.STEPTREE
        while len(sts) < len(C['states']):
            sts.append(copy.deepcopy(sts[len(sts) - 1]))
        while len(sts) > len(C['states']):
            sts.pop()
        for ps, S in zip(sts, C['states']):
            ps.state_duration[0], ps.state_duration[1] = S.get('duration', (0.0, 0.0))
            ps.state_transition_duration[0], ps.state_transition_duration[1] = S.get('transition', (0.0, 0.0))
            ps.width = S['width']
            for bd in (ps.color_lower_bound, ps.color_upper_bound):
                bd.a, bd.r, bd.g, bd.b = S['argb']


def add_hum(d, h, write):
    """An always-on looping sound on the weapon: a sound_looping cloned from `like`,
    its loop track naming our sound, attached unscaled at `marker`."""
    from reclaimer.hek.defs.lsnd import lsnd_def
    lt = lsnd_def.build(filepath=path(h['like'], '.sound_looping'))
    ld = lt.data.tagdata
    tr = ld.tracks.STEPTREE[0]
    tr.start.filepath = ''
    tr.loop.filepath = h['loop']
    tr.end.filepath = ''
    while len(ld.tracks.STEPTREE) > 1:
        ld.tracks.STEPTREE.pop()
    save(lt, path(h['tag'], '.sound_looping'), write)
    atts = d.obje_attrs.attachments.STEPTREE
    if any(x.type.filepath == h['tag'] for x in atts):
        return
    atts.append(copy.deepcopy(atts[0]))
    x = atts[len(atts) - 1]
    x.type.tag_class.set_to('sound_looping')
    x.type.filepath = h['tag']
    x.marker = h['marker']
    x.primary_scale.set_to('none')
    x.secondary_scale.set_to('none')
    x.change_color.set_to('none')


def rewire(d, r):
    """Re-lay a template's export inputs and object functions: `inputs` A..D, functions
    {new index: (source, scale by, usage)} -- source a template function index, or
    (weapon tag, index) to copy another weapon's -- and attachment scales renamed."""
    o = d.obje_attrs
    old = [copy.deepcopy(f) for f in o.functions.STEPTREE]
    for slot, inp in zip('ABCD', r['inputs']):
        getattr(d.weap_attrs, slot + '_in').set_to(inp)
    for i, (src, by, usage, *extra) in r['functions'].items():
        if isinstance(src, tuple):
            other = weap_def.build(filepath=path(src[0], '.weapon')).data.tagdata
            fn = copy.deepcopy(other.obje_attrs.functions.STEPTREE[src[1]])
        else:
            fn = copy.deepcopy(old[src])
        fn.scale_function_by.set_to(by)
        fn.usage = usage
        for k, v in (extra[0] if extra else {}).items():
            if k == 'turn_off_with':
                fn.turn_off_with = v
            else:
                setattr(fn.flags, k, v)
        o.functions.STEPTREE[i] = fn
    atts = o.attachments.STEPTREE
    for i in range(len(atts) - 1, -1, -1):
        sc = atts[i].primary_scale.enum_name
        if sc in r.get('drop_attachments_on', ()):
            atts.pop(i)
        elif sc in r.get('attach_scale', {}):
            atts[i].primary_scale.set_to(r['attach_scale'][sc])


def add_fire_loop(d, f, write):
    """A start/loop/end sound_looping (cloned from `like`) at `marker`, its primary scale
    the weapon's existing object function output `scale` (it plays while that is up)."""
    from reclaimer.hek.defs.lsnd import lsnd_def
    lt = lsnd_def.build(filepath=path(f['like'], '.sound_looping'))
    ld = lt.data.tagdata
    tr = ld.tracks.STEPTREE[0]
    tr.start.filepath, tr.loop.filepath, tr.end.filepath = f['start'], f['loop'], f['end']
    tr.gain = 1.0                 # the flamethrower's fire_ft says 0.0; the charging loop
                                  # that played in tests 2-3 says 1.0
    while len(ld.tracks.STEPTREE) > 1:
        ld.tracks.STEPTREE.pop()
    save(lt, path(f['tag'], '.sound_looping'), write)
    atts = d.obje_attrs.attachments.STEPTREE
    atts.append(copy.deepcopy(atts[0]))
    x = atts[len(atts) - 1]
    x.type.tag_class.set_to('sound_looping')
    x.type.filepath = f['tag']
    x.marker = f['marker']
    x.primary_scale.set_to(f['scale'])
    x.secondary_scale.set_to('none')
    x.change_color.set_to('none')


def add_charge_light(d, c, write):
    """`charge_light` [{'from', 'out', 'rgb', 'marker', 'scale'[, 'radius', 'flare_radius', 'alpha']}]
    (the Railgun, C7 Armed boot: 'no visible charge-up on the enemy'): an own recoloured copy of a
    light (`from`, e.g. the plasma pistol's charge light weapons\\plasma rifle\\overcharge) and its
    lens flare, attached at `marker` with its primary scale an existing weapon output (`scale`, e.g.
    'B_out' = primary charged). Halo 1 draws weapon attachments on the third-person gun: the Jackals'
    charged plasma pistol glow (its attachment 2, on D out)."""
    from reclaimer.hek.defs.ligh import ligh_def
    from reclaimer.hek.defs.lens import lens_def
    lt = ligh_def.build(filepath=path(c['from'], '.light'))
    ld = lt.data.tagdata
    for bound in (ld.color.color_lower_bound, ld.color.color_upper_bound):
        bound.r, bound.g, bound.b = c['rgb']
        if 'alpha' in c:
            bound.a = c['alpha']
    if 'radius' in c:
        ld.shape.radius = c['radius']
    if ld.lens_flare.filepath:
        ft = lens_def.build(filepath=path(ld.lens_flare.filepath, '.lens_flare'))
        for r in ft.data.tagdata.reflections.STEPTREE:
            r.tint_color.r, r.tint_color.g, r.tint_color.b = c['rgb']
            if 'flare_radius' in c:
                r.radius[0], r.radius[1] = 0.0, c['flare_radius']
        save(ft, path(c['out'], '.lens_flare'), write)
        ld.lens_flare.filepath = c['out']
    save(lt, path(c['out'], '.light'), write)
    atts = d.obje_attrs.attachments.STEPTREE
    if any(a.type.filepath == c['out'] for a in atts):
        return
    if len(atts):
        atts.append(copy.deepcopy(atts[0]))
    else:
        atts.append()
    x = atts[len(atts) - 1]
    x.type.tag_class.set_to('light')
    x.type.filepath = c['out']
    x.marker = c['marker']
    x.primary_scale.set_to(c['scale'])
    x.secondary_scale.set_to('none')
    x.change_color.set_to('none')


def add_charge_loop(d, c):
    """A looping sound attachment whose scale follows the weapon's charge."""
    o = d.obje_attrs
    funcs, atts = o.functions.STEPTREE, o.attachments.STEPTREE
    if any(a.type.filepath == c['sound'] for a in atts):
        return
    if len(funcs) >= 4:
        raise SystemExit('no free object function for the charge loop')
    tmpl = weap_def.build(filepath=path(r'weapons\plasma pistol\plasma pistol', '.weapon'))
    td = tmpl.data.tagdata.obje_attrs
    funcs.append(copy.deepcopy(td.functions.STEPTREE[3]))      # 'one' scaled by an input
    f = funcs[len(funcs) - 1]
    f.scale_function_by.set_to(c['input'])
    out = 'ABCD'[len(funcs) - 1] + '_out'
    loop = [a for a in td.attachments.STEPTREE if a.type.filepath == c['sound']][0]
    for ref in [c['sound']] + c.get('glow', []):
        atts.append(copy.deepcopy(loop))
        a = atts[len(atts) - 1]
        if ref != c['sound']:
            ext = 'light_volume' if os.path.exists(path(ref, '.light_volume')) else 'light'
            a.type.tag_class.set_to(ext)
        a.type.filepath = ref
        a.marker = c['marker']
        a.primary_scale.set_to(out)


def edit_weapon(key, write):
    w = WEAPONS[key]
    p = path(w['weapon'], '.weapon')
    if w.get('template'):                    # a NEW weapon: always rebuilt from its template
        src = path(w['template'], '.weapon')
    else:
        src = p + BACKUP if os.path.exists(p + BACKUP) else p
    t = weap_def.build(filepath=src)
    d = t.data.tagdata
    a = d.weap_attrs
    print('%s: flags before %s' % (key, [f for f in a.flags.NAME_MAP if a.flags.get(f)]))
    a.flags.detonates_when_dropped = False
    if w.get('melee_blocks_fire'):
        # the opt-in of h1_melee_blocks_fire.py (halo1.dll): weapon flags bit 31 -- no trigger
        # while the wielder's melee animation plays
        a.flags.data |= 1 << 31
    if w.get('charge_needs_release'):
        # the opt-in of h1_charge_latch.py (halo1.dll): weapon flags bit 30 -- a held charge trigger
        # fires one slug a press and charges again only after a release (the Railgun, C7)
        a.flags.data |= 1 << 30
    a.interface.first_person_model.filepath = w['fp_model']
    a.interface.first_person_animations.filepath = w['fp_anims']
    if 'melee' in w:
        donor, own = w['melee']
        if write:
            backup(path(own, '.damage_effect'))
            shutil.copy2(path(donor, '.damage_effect'), path(own, '.damage_effect'))
        if 'melee_dmg' in w:
            # the copy's damage MEAN set, its lower / upper spread kept (the Spike Rifle's blade:
            # Halo 3 cut_melee 72 against the H1 AR's 50..60): both upper bounds x mean / old
            jt = jpt__def.build(filepath=path(donor, '.damage_effect'))
            dm = jt.data.tagdata.damage
            k = w['melee_dmg'] / ((dm.damage_upper_bound[0] + dm.damage_upper_bound[1]) / 2.0)
            dm.damage_lower_bound *= k
            dm.damage_upper_bound[0], dm.damage_upper_bound[1] = (dm.damage_upper_bound[0] * k,
                                                                  dm.damage_upper_bound[1] * k)
            # step 4b on the melee copy (the Gravity Hammer: acceleration, screen flash)
            set_fields(jt.data.tagdata, w.get('melee_fields', {}))
            save(jt, path(own, '.damage_effect'), write)
            print('   melee %s: x%.3f -> %.1f..%.1f' % (own, k, dm.damage_upper_bound[0], dm.damage_upper_bound[1]))
        a.melee.player_damage.filepath = own
        a.melee.player_response.filepath = w['melee_response']
    if 'messages' in w:
        res = (RESERVED.get(key, {}).get('messages') or (None,))[0]
        d.item_attrs.message_index = message_index(w['messages'], write, res)
    if 'hud' in w:
        a.interface.hud_interface.filepath = make_hud(w, key, write)
    if 'lunge' in w:
        make_lunge(w, a, write)
    if 'own_projectile' in w:
        own_projectile(a, w['own_projectile'], write)
    if w.get('world_model'):
        d.obje_attrs.model.filepath = w['world_model']
    if w.get('label'):
        a.label = w['label']
    if 'keep_triggers' in w:
        # the template's EXTRA triggers dropped (the Beam Rifle on the plasma pistol: its
        # charged-shot trigger 1); the secondary trigger mode back to normal
        trs = a.triggers.STEPTREE
        while len(trs) > w['keep_triggers']:
            trs.pop()
    for i in w.get('add_triggers', ()):
        # a COPY of trigger i appended (the Grenade Launcher on the rocket: the plasma pistol's
        # CHARGED PAIR -- trigger 0 charges, a full charge fires trigger 1; an early release
        # fires trigger 0); per-trigger values go in `fields` ('weap_attrs.triggers.1. ...'),
        # its projectile by `projectiles` (`triggers`: [1])
        trs = a.triggers.STEPTREE
        trs.append(copy.deepcopy(trs[i]))
    if 'beam' in w:
        own_beam(a, w['beam'], write)
    if 'bullet' in w:
        own_beam(a, w['bullet'], write)
    for b in w.get('projectiles', ()):       # further own projectiles, each on its `triggers`
        own_beam(a, b, write)
    if 'magazine' in w:                     # magazine 0's fields (rounds, reload time s)
        m = a.magazines.STEPTREE[0]
        for k, v in w['magazine'].items():
            setattr(m, k, v)
    for k, v in w.get('error_deg', {}).items():     # Halo 1 stores angles in RADIANS
        for tr in a.triggers.STEPTREE:
            if k == 'error_angle':
                tr.projectile.error_angle[0], tr.projectile.error_angle[1] = (
                    math.radians(v[0]), math.radians(v[1]))
            else:
                setattr(tr.projectile, k, math.radians(v))
    for key, (src, out, swaps, *opt) in w.get('sound_effects', {}).items():
        # an OWN copy of a shared effect (the AR's `fire bullet` / `empty`) with its sound
        # parts renamed: the SAW's own-sounds recipe, as data (h1_saw_sounds.py). A key
        # `<field>@<n>` names a SECOND effect of the same field (the Plasma Repeater on the
        # plasma rifle: its upper and lower firing effects)
        field = key.split('@')[0]
        from reclaimer.hek.defs.effe import effe_def
        fl = opt[0] if opt else {}
        # `copy_from`: the copy starts from ANOTHER effect (the Carbine: the plasma pistol's
        # green `fire bolt`, no casing) -- `src` still names the template field repointed
        et = effe_def.build(filepath=path(fl.get('copy_from', src), '.effect'))
        # the MUZZLE FLASH of the copy (SMG test 1, 2026-10-07: the AR's flash is sized for
        # the AR's muzzle): particles whose tag path holds `match` -- off-axis ones (|y| or
        # |z| over `drop_off_axis` wu: the AR's muzzle-brake rings) removed, the rest
        # `scale`d (radius) and `shift`ed (wu, marker space: forward, left, up)
        for ev in (et.data.tagdata.events.STEPTREE if fl.get('match') else ()):
            pts = ev.particles.STEPTREE
            for i in range(len(pts) - 1, -1, -1):
                x = pts[i]
                if fl['match'] not in x.particle_type.filepath:
                    continue
                o = x.relative_offset
                # `keep_3p_off_axis` (the LightRifle, Armed boot 1: 'no muzzle effect visible on the
                # enemies' -- the off-axis drop meant for the FP flash took the pistol's third-person
                # side flashes too): the drop applies to FIRST-PERSON particles only; `scale_3p`: an
                # extra radius multiplier for the third-person ones
                tp = x.create_in_camera.enum_name == 'third_person_only'
                if (fl.get('drop_off_axis') is not None and max(abs(o.j), abs(o.k)) > fl['drop_off_axis']
                        and not (tp and fl.get('keep_3p_off_axis'))):
                    pts.pop(i)
                    continue
                k3 = fl.get('scale_3p', 1.0) if tp else 1.0
                x.radius[0], x.radius[1] = (x.radius[0] * fl.get('scale', 1.0) * k3,
                                            x.radius[1] * fl.get('scale', 1.0) * k3)
                dx, dy, dz = fl.get('shift', (0.0, 0.0, 0.0))
                o.i, o.j, o.k = o.i + dx, o.j + dy, o.k + dz
                # `own_particles` {'out': path prefix, 'lifespan': x, 'fade_out': s}: the matched
                # particle as an OWN copy living x times longer (the Boltshot, boot 5: 'increase
                # the duration of the muzzle flash slightly' -- the lifespan is in the PARTICLE
                # tag, shared by every weapon's flash)
                OP = fl.get('own_particles')
                if OP:
                    from reclaimer.hek.defs.part import part_def
                    src_p = x.particle_type.filepath
                    own_p = OP['out'] + src_p.rsplit('\\', 1)[-1]
                    pt_ = part_def.build(filepath=path(src_p, '.particle'))
                    qd = pt_.data.tagdata
                    qd.lifespan[0], qd.lifespan[1] = (qd.lifespan[0] * OP.get('lifespan', 1.0),
                                                      qd.lifespan[1] * OP.get('lifespan', 1.0))
                    if 'fade_out' in OP:
                        qd.fade_out_time = OP['fade_out']
                    save(pt_, path(own_p, '.particle'), write)
                    x.particle_type.filepath = own_p
        # `tint` (ARGB): every particle of the copy recoloured, RGB not HSV (the plasma
        # pistol's green flash IS a tint on a white sprite -- the Sentinel Beam's finding)
        # `tint_match` (path substrings, opt-in): only those particles (the Sticky Detonator, C8: its
        # kept smoke stays grey, the flash goes orange)
        for ev in (et.data.tagdata.events.STEPTREE if fl.get('tint') else ()):
            for x in ev.particles.STEPTREE:
                if 'tint_match' in fl and not any(m in x.particle_type.filepath for m in fl['tint_match']):
                    continue
                x.flags.tint_as_hsv = False
                for b in (x.tint_lower_bound, x.tint_upper_bound):
                    b.a, b.r, b.g, b.b = fl['tint']
        # `drop_particles` (path substrings) / `drop_parts` (tag paths): what the source weapon
        # does not have (the Spike Rifle: no casing, so the AR's casing particle and the
        # pistol's eject sound go -- otherwise a BORROW in port_sound_refs)
        for ev in et.data.tagdata.events.STEPTREE:
            pts = ev.particles.STEPTREE
            for i in range(len(pts) - 1, -1, -1):
                if any(s in pts[i].particle_type.filepath for s in fl.get('drop_particles', ())):
                    pts.pop(i)
            prts = ev.parts.STEPTREE
            for i in range(len(prts) - 1, -1, -1):
                if prts[i].type.filepath in fl.get('drop_parts', ()):
                    prts.pop(i)
        # `drop_event_parts` {event index: [tag paths]}: a part removed from ONE event (the
        # Brute Shot on the shotgun's flash: events 0 / 1 are its first- / third-person
        # particle sets, each with the fire sound -- one sound kept)
        for ei, paths in fl.get('drop_event_parts', {}).items():
            prts = et.data.tagdata.events.STEPTREE[ei].parts.STEPTREE
            for i in range(len(prts) - 1, -1, -1):
                if prts[i].type.filepath in paths:
                    prts.pop(i)
        # a sound may sit in SEVERAL events (the shotgun's `shotgun firing` plays its fire
        # sound twice, two identical events at 0 s -- the Mauler keeps that layering): every
        # swap must be found at least once
        found = set()
        for ev in et.data.tagdata.events.STEPTREE:
            for part in ev.parts.STEPTREE:
                new = swaps.get(part.type.filepath)
                if new:
                    found.add(part.type.filepath)
                    part.type.filepath = new
        if len(found) != len(swaps):
            raise SystemExit('%s: %d of %d sound parts found' % (src, len(found), len(swaps)))
        # `light`: a LIGHT part appended to event 0 (the Plasma Launcher: the muzzle light of
        # fire_effect's recipe on a copied flash -- a weapon attachment draws at the hidden
        # third-person gun in first person)
        if fl.get('light'):
            prts = et.data.tagdata.events.STEPTREE[0].parts.STEPTREE
            if not any(q.type.filepath == fl['light'] for q in prts):
                prts.append(copy.deepcopy(prts[0]))
                lp = prts[len(prts) - 1]
                lp.type.tag_class.set_to('light')
                lp.type.filepath = fl['light']
        save(et, path(out, '.effect'), write)
        for tr in a.triggers.STEPTREE:
            for fe in tr.firing_effects.STEPTREE:
                if getattr(fe, field).filepath.lower() == src.lower():
                    setattr(getattr(fe, field), 'filepath', out)
    for k, v in w.get('trigger', {}).items():
        for tr in a.triggers.STEPTREE:
            if k == 'rounds_per_second':
                lo, hi = v if isinstance(v, tuple) else (v, v)
                tr.firing.rounds_per_second[0], tr.firing.rounds_per_second[1] = lo, hi
            elif k == 'error_angle':
                tr.projectile.error_angle[0], tr.projectile.error_angle[1] = v
            elif k == 'first_person_offset':
                o = tr.projectile.first_person_offset
                o.x, o.y, o.z = v
            else:                            # whichever trigger struct holds the field
                sub = [s for s in tr if hasattr(s, 'NAME_MAP') and k in s.NAME_MAP]
                if not sub:
                    raise SystemExit('trigger field %s not found' % k)
                if isinstance(v, str):       # an enum by name (the BR's overcharged_action)
                    getattr(sub[0], k).set_to(v)
                else:
                    setattr(sub[0], k, v)
    for k, v in w.get('heat', {}).items():
        setattr(a.heat, k, v)
    if 'overheated_effect' in w:
        from reclaimer.hek.defs.effe import effe_def
        O = w['overheated_effect']
        et = effe_def.build(filepath=path(O['from'], '.effect'))
        for loc in et.data.tagdata.locations.STEPTREE:
            loc.marker_name = O['locations'].get(loc.marker_name, loc.marker_name)
        # the VENT's look (the Spartan Laser, test 1: 'looks like the fuel rod venting'): the
        # template's particle types swapped (`particles` {old path: new}: the plasma pistol's
        # green `plasma overheat` -> Halo 1's white `steam`), their count x `count`, and the
        # event `duration` (Halo 3 steams for 2.5 s)
        for P in O.get('own_particles', ()):
            # an OWN copy of a particle with another point physics (the Spartan Laser, test 7:
            # Halo 1's first-person smoke rides `warm smoke cloud` physics, which 'uses simple
            # wind' -- the vent steam drifted right with the level's wind whatever its
            # direction); swapped in like `particles`
            from reclaimer.hek.defs.part import part_def
            pt_ = part_def.build(filepath=path(P['from'], '.particle'))
            pt_.data.tagdata.physics.filepath = P['physics']
            save(pt_, path(P['out'], '.particle'), write)
        for ev in et.data.tagdata.events.STEPTREE:
            if 'duration' in O:
                ev.duration_bounds[0] = ev.duration_bounds[1] = O['duration']
            for q in ev.particles.STEPTREE:
                q.particle_type.filepath = O.get('particles', {}).get(q.particle_type.filepath,
                                                                      q.particle_type.filepath)
                if 'count' in O:
                    q.created_count[0] = int(round(q.created_count[0] * O['count']))
                    q.created_count[1] = int(round(q.created_count[1] * O['count']))
                if 'radius_scale' in O:      # the new particle's size (test 2: Halo 1's steam
                    # at the plasma sparks' 2-3 cm radius was invisible)
                    q.radius[0], q.radius[1] = q.radius[0] * O['radius_scale'], q.radius[1] * O['radius_scale']
                if 'direction' in O:         # (yaw, pitch) deg from the marker's forward: the
                    # Spartan Laser's ONE side vent points out of the gun (test 3: 'check the
                    # position' -- the plasma pistol's entries spray both ways, +-60..90 deg)
                    q.relative_direction.y, q.relative_direction.p = (math.radians(x) for x in O['direction'])
                if 'cone' in O:
                    q.velocity_cone_angle = math.radians(O['cone'])
                if 'offset' in O:            # marker space: x = out of the vent
                    q.relative_offset.i, q.relative_offset.j, q.relative_offset.k = O['offset']
                if 'distribution' in O:      # spread over the event ('constant': a plume)
                    q.distribution_function.set_to(O['distribution'])
                if 'tint' in O:              # RGB, not HSV
                    q.flags.tint_as_hsv = False
                    for bd in (q.tint_lower_bound, q.tint_upper_bound):
                        bd.r, bd.g, bd.b = O['tint']
        save(et, path(O['out'], '.effect'), write)
        a.heat.overheated.filepath = O['out']
    if 'misfire_effect' in w:                 # same marker fix for the misfire burst
        from reclaimer.hek.defs.effe import effe_def
        M = w['misfire_effect']
        et = effe_def.build(filepath=path(M['from'], '.effect'))
        for loc in et.data.tagdata.locations.STEPTREE:
            loc.marker_name = M['locations'].get(loc.marker_name, loc.marker_name)
        # `sounds`: its sound parts renamed (the Sentinel Beam's own overheat, 2026-10-08)
        n = 0
        for ev in et.data.tagdata.events.STEPTREE:
            for part in ev.parts.STEPTREE:
                new = M.get('sounds', {}).get(part.type.filepath)
                if new:
                    part.type.filepath = new
                    n += 1
        if M.get('sounds') and not n:
            raise SystemExit('%s: none of the sound parts %s found' % (M['from'], list(M['sounds'])))
        save(et, path(M['out'], '.effect'), write)
        for tr in a.triggers.STEPTREE:
            for fe in tr.firing_effects.STEPTREE:
                if fe.misfire_effect.filepath == M['from']:
                    fe.misfire_effect.filepath = M['out']
    if 'rewire' in w:
        rewire(d, w['rewire'])
    if 'change_color_a' in w:
        cc = d.obje_attrs.change_colors.STEPTREE[0]
        cc.flags.blend_in_hsv = False
        for b, rgb in zip((cc.color_lower_bound, cc.color_upper_bound), w['change_color_a']):
            b.r, b.g, b.b = rgb
    if 'change_colors' in w:
        # change colours BUILT, A.. in order (the Mauler, 2026-10-19: its glow dark at an empty
        # magazine): a model shader's self-illumination `color source` is the object's change
        # colour, and one with NO permutations runs lower -> upper by its `scale_by` (the
        # banshee: blue -> white by A in = driver seat power; the plasma rifle's wander) --
        # [{'scale_by', 'lower', 'upper'}], copies of the plasma rifle's block, RGB blend
        src = weap_def.build(filepath=path('weapons\\plasma rifle\\plasma rifle', '.weapon')).data.tagdata
        ccs = d.obje_attrs.change_colors.STEPTREE
        ccs[:] = []
        for C in w['change_colors']:
            cc = copy.deepcopy(src.obje_attrs.change_colors.STEPTREE[0])
            cc.flags.blend_in_hsv = False
            cc.darken_by.set_to('none')
            cc.scale_by.set_to(C['scale_by'])
            for b, rgb in zip((cc.color_lower_bound, cc.color_upper_bound), (C['lower'], C['upper'])):
                b.r, b.g, b.b = rgb
            ccs.append(cc)
    if 'own_light' in w:
        from reclaimer.hek.defs.ligh import ligh_def
        L = w['own_light']
        lt = ligh_def.build(filepath=path(L['shape'], '.light'))
        look = ligh_def.build(filepath=path(L['look'], '.light')).data.tagdata
        lt.data.tagdata.color = look.color
        lt.data.tagdata.lens_flare.filepath = look.lens_flare.filepath
        if 'radius' in L:
            lt.data.tagdata.shape.radius = L['radius']
        for bound in (lt.data.tagdata.color.color_lower_bound,
                      lt.data.tagdata.color.color_upper_bound):
            if 'argb' in L:
                bound.a, bound.r, bound.g, bound.b = L['argb']
        if 'duration' in L:
            lt.data.tagdata.effect_parameters.duration = L['duration']
        if L.get('no_flare'):
            lt.data.tagdata.lens_flare.filepath = ''
        if 'flare' in L:
            from reclaimer.hek.defs.lens import lens_def
            fl = L['flare']
            ft = lens_def.build(filepath=path(fl['from'], '.lens_flare'))
            for r in ft.data.tagdata.reflections.STEPTREE:
                r.radius[0] = r.radius[1] = fl['radius']
                r.brightness_scaled_by.set_to('none')
            save(ft, path(fl['out'], '.lens_flare'), write)
            lt.data.tagdata.lens_flare.filepath = fl['out']
        save(lt, path(L['out'], '.light'), write)
        # `attach`: a second light for the weapon ATTACHMENT (scaled by a function, alive the
        # whole time): the own light's colour as the UPPER bound over a black lower one, as the
        # stock muzzle flash, so scale 0 (idle) draws nothing; `own_light` stays the per-round
        # effect light (both bounds full -- an attachment with it shines at rest)
        if 'attach' in L:
            A = L['attach']
            at = copy.deepcopy(lt)
            ad = at.data.tagdata
            ad.shape.radius = A.get('radius', ad.shape.radius)
            ad.effect_parameters.duration = 0.0
            lo = ad.color.color_lower_bound
            lo.a, lo.r, lo.g, lo.b = A.get('lower_argb', (0.0, 0.0, 0.0, 0.0))
            save(at, path(A['out'], '.light'), write)
    if 'fire_effect' in w:
        from reclaimer.hek.defs.effe import effe_def
        F = w['fire_effect']
        et = effe_def.build(filepath=path(F['from'], '.effect'))
        evs = et.data.tagdata.events.STEPTREE
        while len(evs) > 1:                       # one event
            evs.pop()
        ev = evs[0]
        keep = F.get('keep_particles')            # particle tags whose path holds this
        pts = ev.particles.STEPTREE
        for i in range(len(pts) - 1, -1, -1):
            if not keep or not pts[i].particle_type.filepath.endswith(keep):
                pts.pop(i)
        for x in pts:
            if 'tint' in F:
                x.flags.tint_as_hsv = False
                for b in (x.tint_lower_bound, x.tint_upper_bound):
                    b.a, b.r, b.g, b.b = F['tint']
            if 'particle_offset' in F:
                o = x.relative_offset
                o.i, o.j, o.k = F['particle_offset']
        parts = ev.parts.STEPTREE
        if F['sound']:
            parts[0].type.filepath = F['sound']
            parts.append(copy.deepcopy(parts[0]))
        lp = parts[len(parts) - 1]
        lp.type.tag_class.set_to('light')
        lp.type.filepath = F['light']
        save(et, path(F['out'], '.effect'), write)
        for tr in a.triggers.STEPTREE:
            for fe in tr.firing_effects.STEPTREE:
                fe.firing_effect.filepath = F['out']
    if 'reload_effect' in w:
        # the MAGAZINE's reloading effect (Halo 1 plays it when a reload starts) as an own effect built from
        # `from` (the Incineration Cannon, boot 2: Halo 4's reload draws energy IN -- a contracting ring): every
        # part / particle of `from` cleared, then `add_particles` (own_explosion's keys, delays included)
        from reclaimer.hek.defs.effe import effe_def
        R = w['reload_effect']
        et = effe_def.build(filepath=path(R['from'], '.effect'))
        for ev in et.data.tagdata.events.STEPTREE:
            ev.parts.STEPTREE[:] = []
            ev.particles.STEPTREE[:] = []
        add_particles(et, R['add_particles'], write)
        save(et, path(R['out'], '.effect'), write)
        a.magazines.STEPTREE[0].reloading_effect.filepath = R['out']
    if 'charge_loop' in w:
        add_charge_loop(d, w['charge_loop'])
    if 'hum' in w:
        add_hum(d, w['hum'], write)
    if 'fire_loop' in w:
        add_fire_loop(d, w['fire_loop'], write)
    for C in w.get('charge_light', ()):
        add_charge_light(d, C, write)
    if 'obje_functions' in w:
        # the object FUNCTIONS (out N = function N, scaled by an export 'in'), rebuilt from
        # another weapon's (the BR, test 6: the on-gun counter reads A out, and the pistol
        # template's ONE function put the muzzle-flash LIGHT on A too -- a constant glow
        # once A carried the ammo; the AR keeps them apart: A out = ammo, B out = flash)
        fs = d.obje_attrs.functions.STEPTREE
        new = []
        for spec in w['obje_functions']:
            src = weap_def.build(filepath=path(spec['from'], '.weapon')).data.tagdata
            f = copy.deepcopy(src.obje_attrs.functions.STEPTREE[spec['index']])
            for k, v in spec.get('set', {}).items():
                getattr(f, k).set_to(v)
            # `flags` {name: bool} (the Incineration Cannon, boot 4: its reload glow = B in (primary ammunition)
            # INVERTED -- lit from the shot until the reload has loaded the round)
            for k, v in spec.get('flags', {}).items():
                setattr(f.flags, k, v)
            new.append(f)
        fs[:] = []
        for f in new:
            fs.append(f)
    for i, spec in w.get('attachments_set', {}).items():
        # an attachment of the TEMPLATE re-pointed in place (type, marker, scales): editing
        # an existing element; tool rejected FRESH elements appended with Reclaimer (Beam
        # Rifle gem-flare test: 'tag reference name length mismatch')
        x = d.obje_attrs.attachments.STEPTREE[i]
        if 'type' in spec:
            x.type.tag_class.set_to(spec.get('class', 'light'))
            x.type.filepath = spec['type']
        if 'marker' in spec:
            x.marker = spec['marker']
        if 'scale' in spec:
            x.primary_scale.set_to(spec['scale'])
    if 'drop_attachments' in w:
        # template attachments that do not apply (the Beam Rifle on the plasma pistol: the
        # charged shot's flare and charging sound); indices in the TEMPLATE's order
        att = d.obje_attrs.attachments.STEPTREE
        for i in sorted(w['drop_attachments'], reverse=True):
            att.pop(i)
    for i, (p_scale, s_scale) in w.get('attachment_scales', {}).items():
        x = d.obje_attrs.attachments.STEPTREE[i]
        x.primary_scale.set_to(p_scale)
        x.secondary_scale.set_to(s_scale)
    for x in d.obje_attrs.attachments.STEPTREE:
        x.marker = w.get('attach_markers', {}).get(x.marker, x.marker)
        x.type.filepath = w.get('attach_swap', {}).get(x.type.filepath, x.type.filepath)
    if 'hit_sound' in w:
        jp = path(a.melee.player_damage.filepath, '.damage_effect')
        # a weapon with its OWN melee copy (`melee`, the Gravity Hammer) reads that copy, just
        # written with `melee_dmg` -- its .before_pickable is the DONOR's values (the hammer's
        # first build came out at the sword's 151); a melee edited in place (the restored
        # sword) reads its stock backup
        own = 'melee' in w
        src = jp if own or not os.path.exists(jp + BACKUP) else jp + BACKUP
        if os.path.exists(src):
            jt = jpt__def.build(filepath=src)
            jt.data.tagdata.sound.filepath = w['hit_sound']
            save(jt, jp, write)
    if 'rounds_per_shot' in w:
        for tr in a.triggers.STEPTREE:
            tr.firing.rounds_per_shot = w['rounds_per_shot']
    for k, v in w.get('aiming', {}).items():
        if isinstance(v, tuple):             # a bounds pair (the Beam Rifle's zoom_ranges)
            for i, x in enumerate(v):
                getattr(a.aiming, k)[i] = x
        else:
            setattr(a.aiming, k, math.radians(v) if k.endswith('_angle') else v)
    # step 4b (port_field_audit.py --port <key>): fields NO card covers, by dotted path
    # from the tag data ('obje_attrs.bounding_radius'; a number indexes a block's elements:
    # 'weap_attrs.magazines.0.magazine_items.0.rounds'); values in Reclaimer units
    for dotted, v in w.get('fields', {}).items():
        *head, last = dotted.split('.')
        node = d
        for part in head:
            node = node.STEPTREE[int(part)] if part.isdigit() else getattr(node, part)
        if not hasattr(node, last):
            raise SystemExit('%s: no field %s' % (key, dotted))
        if isinstance(v, str) and hasattr(getattr(node, last), 'set_to'):
            getattr(node, last).set_to(v)        # an enum by name (the BR's B_in)
        elif isinstance(v, tuple):               # a bounds pair (the Beam Rifle's firing error)
            for i, x in enumerate(v):
                getattr(node, last)[i] = x
        else:
            setattr(node, last, v)
    print('   -> flags %s | fp %s | anims %s | hud %s | melee %s | message %d | triggers %d'
          % ([f for f in a.flags.NAME_MAP if a.flags.get(f)],
             a.interface.first_person_model.filepath,
             a.interface.first_person_animations.filepath,
             a.interface.hud_interface.filepath, a.melee.player_damage.filepath,
             d.item_attrs.message_index, len(a.triggers.STEPTREE)))
    t.filepath = p
    save(t, p, write)


def edit_palettes(key, write):
    """The weapon appended to each `palette_levels` scenario's weapons palette."""
    from reclaimer.hek.defs.scnr import scnr_def
    w = WEAPONS[key]
    for lvl in w.get('palette_levels', []):
        p = path('levels\\%s\\%s' % (lvl, lvl), '.scenario')
        t = scnr_def.build(filepath=p)
        pal = t.data.tagdata.weapons_palette.STEPTREE
        names = [e.name.filepath.lower() for e in pal]
        if w['weapon'].lower() in names:
            idx = names.index(w['weapon'].lower())
        else:
            pal.append()
            pal[-1].name.filepath = w['weapon']
            idx = len(pal) - 1
        # a palette entry ALONE is not built in (a10 test, 2026-10-06): tool keeps only
        # what a placement uses. Like the SAW: ONE placement, `not placed: automatically`
        # (never spawns, only makes the tag resident for the enhancer's own placements),
        # a copy of the SAW's
        places = t.data.tagdata.weapons.STEPTREE
        if any(x.type == idx for x in places):
            print('   %s: palette #%d + placement already there' % (lvl, idx))
            continue
        saw = names.index(r'weapons\saw\saw')
        src = [x for x in places if x.type == saw and x.not_placed.automatically]
        if not src:
            raise SystemExit('%s: no resident-only SAW placement to copy' % lvl)
        places.append(copy.deepcopy(src[0]))
        x = places[len(places) - 1]
        x.type = idx
        x.rounds_left = x.rounds_loaded = 0
        print('   %s: palette #%d + resident-only placement (the SAW\'s, at %s)'
              % (lvl, idx, tuple(round(c, 1) for c in x.position)))
        t.filepath = p
        save(t, p, write)


def edit_death_drop(key, write):
    """The weapon as a part of event 0 of each `death_drop` effect (an enemy that has no
    weapon to drop leaves one when it dies). The part copies the event's first part
    (location, velocity, cone), its type the weapon."""
    from reclaimer.hek.defs.effe import effe_def
    w = WEAPONS[key]
    for rel in w.get('death_drop', []):
        p = path(rel, '.effect')
        src = p + BACKUP if os.path.exists(p + BACKUP) else p
        t = effe_def.build(filepath=src)
        parts = t.data.tagdata.events.STEPTREE[0].parts.STEPTREE
        parts.append(copy.deepcopy(parts[0]))
        x = parts[len(parts) - 1]
        x.type.tag_class.set_to('weapon')
        x.type.filepath = w['weapon']
        x.angular_velocity_bounds[0] = x.angular_velocity_bounds[1] = 0.0
        print('   %s: + weapon part %s (%d parts)' % (rel, w['weapon'], len(parts)))
        t.filepath = p
        save(t, p, write)
    # an enemy whose coll has NO death effect to ride on (the Hunter): a NEW effect, the
    # template's stock tag cut down to its first part (now the weapon) on one marker, hooked
    # to the coll's effect slot
    from reclaimer.hek.defs.coll import coll_def
    for rel, d in w.get('death_effect', {}).items():
        tp = path(d['template'], '.effect')
        t = effe_def.build(filepath=tp + BACKUP if os.path.exists(tp + BACKUP) else tp)
        td = t.data.tagdata
        locs = td.locations.STEPTREE
        while len(locs) > 1:
            locs.pop()
        locs[0].marker_name = d['marker']
        events = td.events.STEPTREE
        while len(events) > 1:
            events.pop()
        parts = events[0].parts.STEPTREE
        while len(parts) > 1:
            parts.pop()
        x = parts[0]
        x.location = 0
        x.type.tag_class.set_to('weapon')
        x.type.filepath = w['weapon']
        x.angular_velocity_bounds[0] = x.angular_velocity_bounds[1] = 0.0
        p = path(rel, '.effect')
        print('   %s: NEW effect, weapon part %s on marker %r' % (rel, w['weapon'], d['marker']))
        t.filepath = p
        save(t, p, write)
        cp = path(d['coll'], '.model_collision_geometry')
        c = coll_def.build(filepath=cp + BACKUP if os.path.exists(cp + BACKUP) else cp)
        body = c.data.tagdata.body
        slot = body[d['slot']]
        print('   %s: %s %r -> %s' % (d['coll'], d['slot'], slot.filepath, rel))
        slot.tag_class.set_to('effect')
        slot.filepath = rel
        c.filepath = cp
        save(c, cp, write)


def edit_drops(key, write):
    """What the enemies that carry it drop: (loaded fraction range, reserve rounds range)."""
    for rel, ((l0, l1), (a0, a1)) in WEAPONS[key].get('drops', {}).items():
        p = path(rel, '.actor_variant')
        src = p + BACKUP if os.path.exists(p + BACKUP) else p
        t = actv_def.build(filepath=src)
        it = t.data.tagdata.items
        print('   %s: drop loaded %s..%s ammo %s..%s -> %s..%s / %s..%s'
              % (rel, it.drop_weapon_loaded[0], it.drop_weapon_loaded[1],
                 it.drop_weapon_ammo[0], it.drop_weapon_ammo[1], l0, l1, a0, a1))
        it.drop_weapon_loaded[0], it.drop_weapon_loaded[1] = l0, l1
        it.drop_weapon_ammo[0], it.drop_weapon_ammo[1] = a0, a1
        t.filepath = p
        save(t, p, write)


def edit_fp_anims(key, write):
    """Melee key frames and sounds on the compiled FP animation tag. Recompiling it with
    `tool animations` resets both, so run this after every h1_fp_retarget --write."""
    w = WEAPONS[key]
    p = path(w['fp_anims'], '.model_animations')
    t = antr_def.build(filepath=p)
    d = t.data.tagdata
    refs = d.sound_references.STEPTREE
    have = [r.sound.filepath for r in refs]
    # UNUSED references the patcher swaps in after a balanced retime (catalog
    # anim_sounds; port_sounds.retimed_anim_sound): the SAW's saw_reload_balanced recipe
    for snd in w.get('extra_sounds', ()):
        if snd not in have:
            refs.append()
            refs[-1].sound.filepath = snd
            have.append(snd)
    for a in d.animations.STEPTREE:
        if a.name in w['keys']:
            a.key_frame_index = w['keys'][a.name]
        snd = w['sounds'].get(a.name)
        if snd:
            if snd not in have:
                refs.append()
                refs[-1].sound.filepath = snd
                have.append(snd)
            a.sound = have.index(snd)
            a.sound_frame_index = w.get('sound_frames', {}).get(a.name, 0)
        print('   %-30s key %2d sound %s' % (a.name, a.key_frame_index,
                                              have[a.sound] if a.sound >= 0 else '-'))
    save(t, p, write)


def teach_cyborg(write):
    """Append `fr` (from `pc`) and `fb` (from `b`) wherever the donor label exists."""
    p = path(CYBORG, '.model_animations')
    src = p + BACKUP if os.path.exists(p + BACKUP) else p
    t = antr_def.build(filepath=src)
    added = []
    for u in t.data.tagdata.units.STEPTREE:
        for wc in u.weapons.STEPTREE:
            wt = wc.weapon_types.STEPTREE
            labels = [x.label for x in wt]
            for w in WEAPONS.values():
                new, donor = w['teach']
                if donor in labels and new not in labels:
                    e = copy.deepcopy(wt[labels.index(donor)])
                    e.label = new
                    wt.append(e)
                    labels.append(new)
                    added.append('%s/%s %s<-%s' % (u.label, wc.name, new, donor))
    print('cyborg: %d label(s) taught: %s' % (len(added), ', '.join(added)))
    # STOCK holds replaced by a copy of another label (h1_flamethrower_level.py): the
    # flamethrower's mesh is levelled, so the cyborg's own `ft` poses -- tilted to
    # straighten Bungie's 55-degree mesh -- would point it at the ground
    import h1_flamethrower_level
    h1_flamethrower_level.copy_holds(t.data.tagdata, 'cyborg')
    for w in WEAPONS.values():
        if w.get('melee_blocks_fire'):
            third_person_melee_as_fp(t.data.tagdata, w)
        if w.get('fire_anim') == 'melee':
            third_person_fire_as_melee(t.data.tagdata, w)
    for w in WEAPONS.values():
        # a port's OWN third person: Halo 3 animations in a class of its own (the sword)
        if w.get('third_person'):
            import h1_3p_retarget
            h1_3p_retarget.install(t.data.tagdata, w['third_person'])
    t.filepath = p
    save(t, p, write)


MELEE_SLOT = 8      # weapon type animations: reload 1/2, chamber 1/2, fire 1/2, charged 1/2, MELEE


def third_person_melee_as_fp(d, w):
    """`melee_blocks_fire`: the THIRD-person melee at least as long as the first-person one.

    halo1.dll (h1_melee_blocks_fire.py, an enhancer option) holds the trigger of a weapon
    with weapon flags bit 31 off while the wielder's melee replacement animation plays (unit
    +0x284 == 7) -- and that is the third-person melee on the cyborg. A port whose FP melee
    outlasts the donor label's 3P one (the Gravity Hammer: jab 38 fr, the flag's 32) would
    still fire in the jab's tail: the label gets its OWN 3P melee, the donor's with its last
    pose held to the FP length (the donor's is shared: untouched). Melee spam is untouched:
    Halo 1 times the next melee by its own timer (3/4 of the FP melee)."""
    new = w['teach'][0]
    fp = antr_def.build(filepath=path(w['fp_anims'], '.model_animations')).data.tagdata
    fp_n = [a.frame_count for a in fp.animations.STEPTREE if a.name == 'first-person melee'][0]
    anims = d.animations.STEPTREE
    own = {}                                # donor animation index -> the label's padded copy
    for u in d.units.STEPTREE:
        for wc in u.weapons.STEPTREE:
            for wt in wc.weapon_types.STEPTREE:
                slots = wt.animations.STEPTREE
                if wt.label != new or len(slots) <= MELEE_SLOT or slots[MELEE_SLOT].animation < 0:
                    continue
                i = slots[MELEE_SLOT].animation
                src = anims[i]
                if not src.name.endswith('melee') or src.frame_count >= fp_n:
                    print('   %s/%s %s: 3P %r %d fr >= FP melee %d fr, kept' % (
                        u.label, wc.name, new, src.name, src.frame_count, fp_n))
                    continue
                if i not in own:
                    a = copy.deepcopy(src)
                    a.name = '%s %s melee' % (src.name.rsplit(' ', 2)[0], new)
                    data = bytes(src.frame_data.data)
                    last = data[len(data) - src.frame_size:]
                    a.frame_data.data = bytearray(data + last * (fp_n - src.frame_count))
                    a.frame_count = fp_n
                    anims.append(a)
                    own[i] = len(anims) - 1
                    anims[own[i]].first_permutation_index = own[i]
                    print('   %s melee: 3P %r %d fr -> own %r %d fr (FP melee %d fr) = #%d' % (
                        new, src.name, src.frame_count, a.name, fp_n, fp_n, own[i]))
                slots[MELEE_SLOT].animation = own[i]


FIRE_SLOTS = (4, 5)  # weapon type animations: fire 1 / 2


def third_person_fire_as_melee(d, w):
    """`fire_anim` 'melee' (the Gravity Hammer, Armed test 9: the fire button IS the swing):
    the label's third-person FIRE animations = its melee, so a player seen in third person (co-op)
    swings when it fires, as the Armed carriers do (h1_enemy_weapons.ensure_fire_anim). Runs after
    third_person_melee_as_fp: the melee is then the label's own, held to the FP jab."""
    new = w['teach'][0]
    for u in d.units.STEPTREE:
        for wc in u.weapons.STEPTREE:
            for wt in wc.weapon_types.STEPTREE:
                slots = wt.animations.STEPTREE
                if wt.label != new or len(slots) <= MELEE_SLOT or slots[MELEE_SLOT].animation < 0:
                    continue
                for k in FIRE_SLOTS:
                    slots[k].animation = slots[MELEE_SLOT].animation
                print('   %s/%s %s: fire 1/2 = melee #%d' % (u.label, wc.name, new,
                                                           slots[MELEE_SLOT].animation))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true')
    # one port's own tags only (a weapon session): the shared cyborg labels are still
    # taught for every port (idempotent), the other ports' weapon tags are not rewritten
    ap.add_argument('--only', choices=sorted(WEAPONS))
    a = ap.parse_args()
    for key in ([a.only] if a.only else WEAPONS):
        edit_weapon(key, a.write)
        edit_drops(key, a.write)
        edit_death_drop(key, a.write)
        edit_palettes(key, a.write)
        if os.path.exists(path(WEAPONS[key]['fp_anims'], '.model_animations')):
            edit_fp_anims(key, a.write)
        else:
            print('   (no FP animation tag yet: python h1_fp_retarget.py %s --write, then '
                  'tool animations)' % key)
    teach_cyborg(a.write)
    if not a.write:
        print('\n(dry run -- --write to save)')


if __name__ == '__main__':
    import kit_lock   # the shared-kit lock: two port sessions in parallel (H1_PORT_PLAN.md)
    with kit_lock.script('h1_pickable_weapons'):
        main()
