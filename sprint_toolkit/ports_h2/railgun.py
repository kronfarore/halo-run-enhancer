r"""Railgun into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C7, "Step 15") -- the Halo 4 route's first CHARGED single shot,
alone (started 2026-12-22). The route: the shared notes' c1_halo4_route.md, C2's RULES, C4's, C5's and C6's; this file copies
ports_h2/binary_rifle.py / boltshot.py section by section, on Halo 2's ROCKET LAUNCHER (the yardstick: two-handed, a
magazine, two barrels, its HUD, its 3P `missile` class) with the BOLTSHOT's latch-autofire charge (C3: proven on a magazine).

STEP 4a (user 2026-12-22; h2_rg_ttk_4a.py, reports/h2_railgun_4a.md): the ROCKET ratio, Halo 1's pick -- the slug by the
rocket's impact (150 / 200), the blast by its explosion (200 / 240): 90 + 150 = 240 a direct hit (explosion_large both),
the blast radius x0.8 (0.44 -> 0.80; the inner ratio would invert the pair), magazine 1 (4 / 8), reload x5.0 s / 116 fr,
autoaim range x45 / 60. On Legendary it costs the Elite minor's and the Brute's one-hit kill (255 / 250 needed);
Original (Halo 4's own 120 + 180 = 300) keeps both.

THE TRIGGER (point 1, read 2026-12-22 with h2_trigger_barrels --h4): Halo 4's Railgun, BOTH tags, is `charge-with-magazine`
-- primary barrel 0 (an early release: NO projectile, the plasma pistol's puff, heat 0.36), secondary barrel 1 (the slug);
autofire 0.2 / throw 0.8, charging 0.75 s, charged (held) 1.5 s on _pve (0.5 MP), overcharged action DISCHARGE (it fires by
itself). Halo 2 has no `charge-with-magazine`; its two charge shapes: `charge` (the Spartan Laser port, the Scarab gun: -1 /
0, fires ITSELF when full, a release fires nothing -- A2) and `latch-autofire` with secondary action `charge` (the plasma
pistol, the Grenade Launcher, the Plasma Launcher, the BOLTSHOT ON A MAGAZINE: a release while charged fires the secondary
barrel -- B6 measured a player release ~1 s past full FIRES; overcharged discharge fires it at the end of the hold). The
latch-autofire keeps Halo 4's release, so it is the port's: primary barrel -1 (the shape of Halo 2's own AI charge weapons,
the Hunter cannon / gravity cannon: a tap fires nothing), secondary barrel 0 = the slug. TO MEASURE ON BOOT 1 (a live
probe): a release while charged fires? the charge holds 1.5 s then discharges? a press during the reload charges?

HALO 4 (h3_weapon_values --kit h4 + the export, 2026-12-22): recovery 0.6, magazine 1 (4 / 6), reload_empty 82 fr (every
reload: reload_full 59 never plays on one round), error 0.15 -> 0.8 (bloom decel 0.5), no zoom, aim mode 0 2.5 / 25 7.5 / 25,
melee strike_melee. THE SLUG storm_rail_gun_bolt_pve: 100 wu/s flat, no gravity, range 0 (unset), danger radius 2.5, it
STICKS (default response `attach`) and bursts 0.2 s later (timer 0.2): IMPACT 120 (`needle`, accel 0.05, no radius) +
DETONATION 0..180 over 0.55 -> 1.0, AOE core 0.54 (accel 2.5, AI stun radius 2). Weapon attachments: fx\charging (effect) and
the charge loop (lsnd) on `primary_charged`, the dry-fire loop on `primary_trigger_down`, all at primary_trigger.

THE HALO 4 SOURCE (`h4:` paths): ONE render model for world and first person, 5 nodes (b_gun root; b_cover_01 / _02 the
barrel covers, b_bullet / b_cartridge the loaded slug), one region. Materials (h4_material_dump): _default =
srf_char_blinn_reflection WITH a colour map (storm_railgun_diff) + signed normal + control; _bars = srf_blinn_selfillum_clip
(the CHARGE METER: R = shape, A = fill, clipped by `primary_charged`, yellow albedo 1, 1, 0.855); _screen srf_constant;
_ok / _na srf_blinn_selfillum_clip by primary_charged; the eagle crest decal.
"""
import os as _os

RG = r'objects\weapons\support_high\railgun'              # the port's folder (H2EK)
SW = r'objects\weapons\rifle\storm_rail_gun'               # the source's (H4EK)
RL = r'objects\weapons\support_high\rocket_launcher'       # the weapon donor + yardstick
RLFX = r'effects\objects\weapons\support_high\rocket_launcher'
FX = r'effects\objects\weapons\support_high\railgun'       # the reserved effects folder
H4 = 'h4:'                                                 # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_rail_gun.render_model'
SFP = r'objects\characters\storm_fp\weapons\rifle\fp_rail_gun\storm_fp_rail_gun'
SBM = SW + r'\bitmaps\storm_rail_gun_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
HUD = r'ui\hud\railgun.new_hud_definition'
RG_JMS = H2EK + r'\data' + '\\' + RG + r'\render\railgun.jms'     # the mesh the HUD art is drawn from
SRC = H2EK + r'\data' + '\\' + RG + r'\source' + '\\'              # prepared PNGs
WP = RG + r'\railgun.weapon'
PJ = RG + r'\projectiles\railgun_slug.projectile'
DM = RG + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
# Halo 4's railgun blue (Halo 1's C7: grad_bluelight_1 near its top + the user's fully-charged screenshot)
BLUE = (0.45, 0.75, 1.0)
# Halo 4's display yellow (the bars material's albedo tint)
YELLOW = (1.0, 0.855, 0.0)
# the render model's 5 nodes (b_gun root) -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'cover_01', 'bullet', 'cartridge', 'cover_02')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)


PORT = {
    'order': 19,
    'wave': 'C7',
    'name': 'Railgun',
    'source': 'Halo 4',
    'status': 'in progress',
    'source_tag': SW + r'\storm_rail_gun_pve',
    'reservations': {
        'message_prefix': 'rg2',
        'glyph': 0xE150,
        'weapon_dir': RG,
        'effects_dir': FX,
        'fp_graph': r'weapons\support_high\fp_railgun\fp_railgun',
        'hud': r'ui\hud\railgun',
        'hud_bitmap_prefix': 'railgun_',
        'sound_dir': r'sound\weapons\railgun_port',
    },
    'donor': {'weapon': RL + r'\rocket_launcher', 'message_prefix': 'rl',
              'why': ("Halo 2's ROCKET LAUNCHER (the yardstick too): two-handed, one magazine (2 -> 1), two barrels on it, its "
                      "HUD (round count), 3P `missile` / rl; its trigger latch-rocketlauncher -> the BOLTSHOT's latch-autofire "
                      "charge (C3, on a magazine): primary barrel -1 (a tap fires nothing, Halo 2's AI charge weapons' "
                      "shape), secondary barrel 0 = the slug; tracking off. The slug = the PLASMA LAUNCHER bolt's clone (B6: "
                      "Halo 2's attach responses with 'only against units' cleared, the impact slot filled, fuse 'when at "
                      "rest'), its impact and blast the ROCKET's damage clones (explosion_large: the 4a groups)")},
    'yardstick': {
        'pick': 'Rocket Launcher',
        'reason': ("user, step 4a 2026-12-22 (reports/h2_railgun_4a.md, h2_rg_ttk_4a.py): the ROCKET ratio, Halo 1's pick, "
                   "per part -- slug x150/200 = 90, blast x200/240 = 150 (240 a direct hit, explosion_large both), radius "
                   "x0.8 = 0.44 -> 0.80, recovery x1 (0.8 / 0.8), magazine 1 (4 / 8: x4/4, x8/6), reload x5.0 s / 116 fr = "
                   "3.53 s, slug speed x1 (final 20 / 20), autoaim range x45/60 = 18.75; magnetism and error: no ratio (the "
                   "H2 rocket's 0) -> Halo 4's own. ORIGINAL = Halo 4's own 120 + 180. Legendary: Elite minor / Brute 2 "
                   "hits Balanced (1 Original). Not taken: the Fuel Rod ratio (390), the Sniper slug (217.5), Halo 4's own "
                   "as Balanced"),
        'candidates': {
            'provisional': 'Rocket Launcher',
            'alternatives': ['Flak Cannon (Fuel Rod)', 'Sniper Rifle', 'Beam Rifle'],
            'direct': 'none',
            'peers': ['Rocket Launcher', 'Sniper Rifle', 'Flak Cannon', 'Spartan Laser (port)'],
            'why': '1-round magazine, charge-with-magazine 0.75 s, slug + blast (H1 pick)',
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, on its
    # OWN 5-node skeleton (b_gun root). One region. Markers: primary_trigger (the slug's start; copied as the flash's
    # `muzzle_flash` and lifted, C5 / C6: CALIBRATE, no blind lift), primary_ejection (the rocket fire effect's back blast:
    # kept so a clone finds it), rail_charge (Halo 4's charge effect point, for the charge cue), left_hand / left_hand_elite.
    # Halo 4's gun `flashlight` marker dropped (C2: harmless either way); the world .model (the RL's) has no variants
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': RG,
        'world': 'railgun', 'fp': 'fp_railgun',
        'materials': {'storm_rail_gun_default': 'railgun_body',
                      'storm_rail_gun_bars': 'railgun_bars',
                      'storm_rail_gun_screen': 'railgun_screen',
                      'storm_rail_gun_ok': 'railgun_ok',
                      'storm_rail_gun_na': 'railgun_na',
                      'storm_unsc_decals_eagle_crest': 'railgun_crest'},
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger', 'primary_ejection': 'primary_ejection',
                    'rail_charge': 'rail_charge',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['railgun', r'railgun\fp_railgun'],
        'fine_weld': True,
        # C5 RULE (display surfaces riding the body z-fight) from the start: h2_decal_gap -- the screen quad 0.45 mm off the
        # body's nearest vertex (100 % under 0.6 mm), the bars / ok / na quads 1-2 mm; all four lifted (the crest decal sits
        # 5.6+ mm off: left)
        'decal_lift': {'railgun_screen': 0.06, 'railgun_bars': 0.06, 'railgun_ok': 0.06, 'railgun_na': 0.06},
    },

    # step 2 -- kind 'h3' with `h4:` bitmaps. THE BODY: Halo 4's own colour map (storm_railgun_diff, 2048 x 1024 -> 1024 x
    # 512) with the CONTROL map's R (specular) as its alpha = Halo 2's env mask (the Storm Rifle's), on the SMG's bare-metal
    # shader (C2-C6's UNSC body, user-approved); the SIGNED DXN normal map ('bump_snorm'). THE CREST decal on the Rocket
    # Launcher's own alpha decal shader (the DMR's / Grenade Launcher's / Spartan Laser's). THE SCREEN (srf_constant) and the
    # OK / NA icons static, Halo 4's display yellow on the additive indicator (plasma_illum: the Grenade Launcher's LCD) --
    # Halo 1's C7 look (the icons' clip by primary_charged leaves them lit at every charge: alpha 1 > the charge). THE CHARGE
    # BARS (srf_blinn_selfillum_clip by `primary_charged`; the texture's R / B = the shape, A = the fill, bright at the
    # bottom): the PLASMA RIFLE's heat-gauge shader (C1 / B3's meter) on `primary_charged` (its `heat` inputs renamed), the
    # alpha map = the shape, the meter map = each texel's level (1 - A) x 0.667: the bars fill from the bottom and read FULL at
    # 2/3 of the charge = 0.25 s before the shot (the user's reaction-time rule, Halo 1's C7). Prepared by
    #     python ports_h2\railgun.py --bars          (SRC rg_bars_shape.png / rg_bars_meter.png)
    'textures': {
        'kind': 'h3',
        'rel': RG + r'\bitmaps',
        'shaders_dir': RG + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(H4 + SBM + 'storm_railgun_diff.bitmap', 'railgun', r'objects\weapons\rifle\smg\bitmaps\smg',
                     ('alpha_from', H4 + SBM + 'storm_railgun_control.bitmap', 0), (1024, 512)),
                    (H4 + SBM + 'storm_railgun_normal.bitmap', 'railgun_bump', r'objects\weapons\rifle\smg\bitmaps\smg_bump',
                     'bump_snorm', (1024, 512)),
                    (H4 + r'objects\bitmaps\storm_decals\bitmaps\storm_unsc_decals_eagle_crest_diff.bitmap', 'railgun_crest',
                     RL + r'\bitmaps\rocket_launcher_decal', 'color', (256, 256)),
                    (H4 + SBM + 'storm_rail_gun_screen.bitmap', 'railgun_screen', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', YELLOW, 0), None),
                    (H4 + SBM + 'storm_rail_gun_ok.bitmap', 'railgun_ok', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', YELLOW, 0), None),
                    (H4 + SBM + 'storm_rail_gun_na.bitmap', 'railgun_na', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', YELLOW, 0), None),
                    (SRC + 'rg_bars_shape.png', 'railgun_bars_alpha', r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge_alpha',
                     'color', None),
                    (SRC + 'rg_bars_meter.png', 'railgun_bars_meter', r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge',
                     'color', None)],
        'shaders': [
            ('railgun_body', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': RG + r'\bitmaps\railgun_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': RG + r'\bitmaps\railgun_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': RG + r'\bitmaps\railgun'}),
            ('railgun_crest', RL + r'\shaders\rocket_launcher_decal',
             {RL + r'\bitmaps\rocket_launcher_decal': RG + r'\bitmaps\railgun_crest'}),
            ('railgun_screen', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': RG + r'\bitmaps\railgun_screen'}),
            ('railgun_ok', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': RG + r'\bitmaps\railgun_ok'}),
            ('railgun_na', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': RG + r'\bitmaps\railgun_na'}),
            # the alpha FIRST (the Flamethrower's: a repoint refuses two records of one length)
            ('railgun_bars', r'objects\weapons\rifle\plasma_rifle\shaders\plasma_rifle_gauge',
             {r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge_alpha': RG + r'\bitmaps\railgun_bars_alpha',
              r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge': RG + r'\bitmaps\railgun_bars_meter'}),
        ],
        # the gauge's meter value AND on-colour read `heat`: the charge instead (A2: Halo 2's weapons export primary_charged)
        'string_ids': {'railgun_bars': {'heat': 'primary_charged'}},
        'report_rows': [(RG + r'\bitmaps\railgun_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (1, 4)},
    'residency': {'levels': 'all', 'placements': False},
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_rail_gun_pve',
                       'note': 'the campaign tag storm_rail_gun_pve has the entry (C7, Halo 1)',
                       'donor_weapon': RL + r'\rocket_launcher'},
}


# ------------------------------------------------------------------------------------------------- the charge bars
# Halo 4's storm_rail_gun_bars (128 x 128): R = B = the shape, A = the fill (bright at the bottom), clipped by
# primary_charged. Halo 2's PR gauge lights a texel while its input passes the meter map's ALPHA: the shape white with R as
# alpha; the meter white with alpha = (1 - A) x 0.667 inside the shape (FULL at 2/3 of the charge: 0.25 s before the
# shot), 255 outside (never lit).      python ports_h2\railgun.py --bars
BARS_FULL_AT = 0.667


def make_bars():
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import numpy as np
    from PIL import Image
    import h4_tags
    img = h4_tags.bitmap_images(SBM + 'storm_rail_gun_bars.bitmap')[0]
    a = np.asarray(img.convert('RGBA')).astype(np.float32)
    shape, fill = a[:, :, 0], a[:, :, 3]
    white = np.full(shape.shape, 255.0, np.float32)
    level = np.where(shape > 127, (1.0 - fill / 255.0) * BARS_FULL_AT * 255.0, 255.0)
    _os.makedirs(SRC, exist_ok=True)
    Image.fromarray(np.dstack([white, white, white, shape]).astype(np.uint8), 'RGBA').save(SRC + 'rg_bars_shape.png')
    Image.fromarray(np.dstack([white, white, white, np.round(level)]).astype(np.uint8), 'RGBA').save(SRC + 'rg_bars_meter.png')
    inside = level[shape > 127]
    print('   rg_bars_shape.png / rg_bars_meter.png: %d shape texels, levels %.3f..%.3f' % (
        inside.size, inside.min() / 255.0, inside.max() / 255.0))


if __name__ == '__main__':
    import sys as _sys
    if '--bars' in _sys.argv:
        make_bars()
