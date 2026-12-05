r"""Storm Rifle into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C1, "Step 9") -- wave C's PILOT, alone (started
2026-12-03). The route the eight Halo 4 ports after it inherit: the shared notes' c1_halo4_route.md.

The port: Halo 4's model, textures, FP animations (the SAW's kind 'h4' arm re-solve, BOTH species), Wwise sounds,
CUI crosshair and numbers on a clone of Halo 2's PLASMA RIFLE (spew, heat + battery, its heat gauge shader, its
overheat states and HUD), dual wield cleared, the COVENANT CARBINE's graph-less `.model` (B3's).

THE HALO 4 SOURCE (`h4:` paths, h4_tags.py): H4EK's export is Halo 3-shaped, so the Halo 3 readers run unchanged
(h2_port_geometry / h2_port_textures kind 'h3', h3_weapon_values --kit h4). One render model for world AND first
person: 4 nodes (b_gun root at the grip, identity; b_cannister; b_top_vent / b_bottom_vent), 9 materials.

HALO 4's HEAT (h3_weapon_values --kit h4): 0.09 a bolt, loss 0.55 / 0.3 overheated, recovery 0.1, threshold 1;
Halo 4 DRAINS heat while firing, and so does Halo 2, with BOTH losses (B3 / B7): Halo 4's numbers carry as they are
-- overheat on bolt 27 at 2.6 s under the reset rule (10/s fires 10/s), vent 3.0 s. The manual vent (reload) has no
Halo 2 twin: the overheat is the vent (B3).
"""

ST = r'objects\weapons\rifle\storm_rifle'          # the port's folder (H2EK)
SW = r'objects\weapons\rifle\storm_assault_carbine'  # the source's (H4EK)
PRW = r'objects\weapons\rifle\plasma_rifle'         # the donor (H2EK)
PPW = r'objects\weapons\pistol\plasma_pistol'       # the yardstick (H2EK)
FX = r'effects\objects\weapons\rifle\storm_rifle'   # the reserved effects folder
PRFX = r'effects\objects\weapons\rifle\plasma_rifle'
H4 = 'h4:'                                          # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_assault_carbine.render_model'
SFP = r'objects\characters\storm_fp\weapons\rifle\fp_assault_carbine\storm_fp_assault_carbine'
SBM = SW + r'\bitmaps\storm_assault_carbine_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
ST_JMS = H2EK + r'\data' + '\\' + ST + r'\render\storm_rifle.jms'   # the mesh the HUD art is drawn from
CC = r'objects\weapons\rifle\covenant_carbine'      # its .model: a Covenant weapon model with NO world graph
WP = ST + r'\storm_rifle.weapon'
PJ = ST + r'\projectiles\storm_rifle_bolt.projectile'
DM = ST + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
MATS = 'storm_assault_carbine_default_'
# Halo 4's nodes -> the port's JMS names (its own skeleton: Halo 4's own FP animations drive them)
NODES = {'b_gun': 'gun', 'b_cannister': 'cannister', 'b_top_vent': 'top_vent', 'b_bottom_vent': 'bottom_vent'}
NODES_JMS = dict((k, 'frame ' + v) for k, v in NODES.items())
# the PR heat gauge's functions (h2 `data` blocks, B3's reading) and the port's: on colour = a transition by heat,
# slot 0 = input 0, slot 3 = input 1, BGRA
PR_ON_COLOR = '0220030000ff000000000000000000000000ff00000000000000803f000000000000803f'
_TAIL = '000000000000803f000000000000803f'
def _on(c0, c1):
    """A PR-gauge on-colour transition by heat, (r, g, b) at heat 0 -> at heat 1."""
    bgra = lambda c: '%02x%02x%02x00' % (c[2], c[1], c[0])
    return '02200300' + bgra(c0) + '0' * 16 + bgra(c1) + _TAIL
# BOOT 1 (user: 'the heat colour may sit behind the teal display, it does not fully light up like Halo 4's'): Halo 4's
# display layers all take their tint FROM HEAT (cac_display_* albedo_tint, input `heat`, decoded): the heat stages
# yellow 231, 255, 0 -> red over a constant si red; the base 165, 255, 220 -> ORANGE 255, 188, 0 at x1 -> x5
# intensity; the wire outline 0, 255, 146 -> RED. Boot 1 drew the base and wire as static teal
ST_HEAT_ON = _on((255, 200, 0), (255, 0, 0))
ST_BASE_ON = _on((0, 128, 102), (255, 188, 0))
ST_WIRE_ON = _on((0, 255, 115), (255, 0, 0))
# B3's DISPLAY: the gauge's meter value held at 1 at every heat (fully lit, only the colour follows heat)
PR_METER_VALUE = '02000000000000000000803f0000000000000000000000000000803f000000000000803f'
ST_DISPLAY_VALUE = '020000000000803f0000803f0000000000000000000000000000803f000000000000803f'
ST_CHEVRON_ON = '02200300' + '2dc8ff00' + '0' * 16 + '2dc8ff00' + _TAIL    # 255, 200, 45
PR_OFF_OPACITY = '03000a000000003f83c02a3f00000000000000000000803f00000000000000000000803f0000803f00000000000000000000803f'
ST_OFF_OPACITY = '03000a00000000000000000000000000000000000000803f00000000000000000000803f0000803f00000000000000000000803f'

FIRE = 'play_weapons_storm_assault_carbine_player_fire'   # Halo 4's six-layer fire event (Halo 1's C1)
# the Dervish's left wrist offset (gun frame, wu: out, down) -- the SAW's (04a boots 3-4), checked by counting
DERVISH_LEFT = (0.0, 0.01, -0.02)
import os as _os

# the Halo 4 FP skeleton less what Halo 2's 37-node masterchief arms lack (= Halo 1's): the Halo 1 Storm Rifle's
# DROP list (ports_h1/storm_rifle.py; the SAW's): every storm_fp graph shares this rig
DROP = (['pedestal', 'aim_pitch', 'aim_yaw'] +
        ['%s_%s' % (s, n) for s in 'lr' for n in
         ('shoulder_helper1', 'shoulder_helper2', 'shoulder_helper3', 'shoulder_helper4',
          'shoulder_fixup', 'upperarm_fixup', 'forearm_helper1', 'forearm_helper2',
          'forearm_helper3', 'forearm_helper4', 'forearm_fixup', 'elbow_fixup', 'elbow_armor',
          'hand_twist', 'wrist_fixup', 'grip', 'pinky0')] +
        ['r_hand_helper1', 'r_hand_helper2', 'r_hand_helper3', 'r_hand_helper4',
         'l_hand_marker_offset'])

PORT = {
    'order': 13,
    'wave': 'C1',
    'name': 'Storm Rifle',
    'source': 'Halo 4',
    'status': 'done',
    'source_tag': 'objects\\weapons\\rifle\\storm_assault_carbine\\storm_assault_carbine',
    'reservations': {
        'message_prefix': 'st2',
        'glyph': 0xE14A,
        'weapon_dir': 'objects\\weapons\\rifle\\storm_rifle',
        'effects_dir': 'effects\\objects\\weapons\\rifle\\storm_rifle',
        'fp_graph': 'weapons\\rifle\\fp_storm_rifle\\fp_storm_rifle',
        'hud': 'ui\\hud\\storm_rifle',
        'hud_bitmap_prefix': 'storm_rifle_',
        'sound_dir': 'sound\\weapons\\storm_rifle_port',
    },
    'donor': {'weapon': PRW + r'\plasma_rifle', 'message_prefix': 'pr',
              'why': "spew heat automatic + battery (B3's donor); dual wield cleared; the Carbine's graph-less .model"},
    'yardstick': {
        # step 4a, user 2026-12-03: reports/h2_storm_rifle_4a.md (h2_st_ttk_4a.py); balance_Storm_Rifle_Halo4_to_Halo2.json
        # (balance_port.py "Storm Rifle" "Plasma Pistol" "Halo 4" "Halo 2")
        'pick': 'Plasma Pistol (damage by 1.5 pistols)',
        'reason': ("user 2026-12-03: the Plasma Pistol's rows (Halo 1's pick, the only heat plasma weapon both games "
                   "have), but the DAMAGE by 1.5 pistols (x0.75: 8 -> 6 a bolt) -- the plain ratio halved the bolt "
                   "(Halo 2's uncharged pistol bolt 7 is half Halo 4's 14: Elite 3.7 s, slower than every Halo 2 "
                   "automatic). Pick: 6 plasma_fast x 10/s = 60 dps, Elite 25 / 2.4 s, Brute 42 / 7.1 s, Grunt 7 / "
                   "0.6 s, Jackal 10 / 0.9 s (between the Plasma Rifle 2.6 / 9.3 and the SMG 2.1 / 8.9). The other "
                   "rows the pistol's ratio: heat 0.09 x0.889 = 0.08 (overheat bolt 38 at 3.7 s; x0.93 49, x1.07 31), "
                   "losses x1 (0.55 / 0.3), recovery 0.1, vent 3.0 s, battery x0.2 degenerate -> Halo 4's 0.006 "
                   "(167; B5's rule), speed 50 x0.55 = 27.5, range 100 (x1), autoaim (Halo 4's mode block 5 / 15) "
                   "x1.5 / x0.6 = 7.5 / 9, magnetism 10 / 20 x1.125 / x0.8 = 11.25 / 16, rate 10 (the pistol is "
                   "tapped: no ratio), error Halo 4's 0.5 -> 2.75 (Halo 2's pistol has no cone), firing noise 2. "
                   "MISFIRE (user): none, Halo 4's (the ratio rule would copy Halo 2's battery misfire 0.9 / 0.5). "
                   "Materials: plasma_fast (Halo 4's group by name)."),
        'balanced': {'damage': 6.0, 'rate': 10.0, 'heat_per_round': 0.08, 'loss': (0.55, 0.3), 'recovery': 0.1,
                     'battery': 0.006, 'velocity': 27.5, 'range': 100.0, 'autoaim': (7.5, 9.0),
                     'magnetism': (11.25, 16.0), 'error': (0.5, 2.75), 'misfire': None, 'firing_noise': 2},
        'candidates': {
            'provisional': 'Plasma Pistol',
            'alternatives': ['Needler', 'Covenant Carbine (H4 storm_covenant_carbine)', 'Sentinel Beam'],
            'direct': "none (role = H2 Plasma Rifle, but H4 has none: the plasma-rifle family row would just take H2's numbers -- degenerate)",
            'peers': ['Plasma Rifle', 'Brute Plasma Rifle', 'SMG', 'Needler'],
            'why': 'heat automatic plasma 10/s, heat 0.09/round, battery (H1 pick)',
            'lacks': "the manual vent on reload (and venting part-way): the overheat stands in",
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths (the SAW's / the DMR's route): Halo 4's ONE render
    # model is world AND first person, on its OWN skeleton (Halo 4's own FP animations drive it). Markers onto the
    # Plasma Rifle's names (its effects and attachments name them): the one muzzle -> `primary_trigger`, copied as the
    # PR's lower `primary_trigger1` and its light's `muzzle_flash`; fx_vent (Halo 4's muzzle vent) -> `vent` (the
    # overheated effect); the grip (right_hand, the origin) -> `flashlight` (the Arbiter-flashlight rule);
    # left_hand_spartan -> the PR's `left_hand_mc`. The battery counter quads (covglyph: Halo 4 never draws them,
    # Halo 1's boot 2) and the DLC skins' materials dropped
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': ST,
        'world': 'storm_rifle', 'fp': 'fp_storm_rifle',
        'materials': {MATS + 'metal': 'storm_rifle_metal', MATS + 'shell': 'storm_rifle_shell',
                      MATS + 'glow': 'storm_rifle_glow', MATS + 'cac_display_base': 'storm_rifle_display_base',
                      MATS + 'cac_display_wire': 'storm_rifle_display_wire',
                      MATS + 'cac_display_heat': 'storm_rifle_display_heat',
                      MATS + 'cac_overheat': 'storm_rifle_overheat',
                      MATS + 'covglyph_ones': None, MATS + 'covglyph_tens': None,
                      'storm_assault_carbine_compression_metal': None, 'storm_assault_carbine_chill': None},
        'world_permutation': 'default', 'world_region': 'default',   # the Carbine .model's names (B3)
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger', 'fx_vent': 'vent', 'right_hand': 'flashlight',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite', 'left_hand_spartan': 'left_hand_mc'},
        'marker_copies': {'primary_trigger1': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
                          'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's (the AR's)
        'render': ['storm_rifle', r'storm_rifle\fp_storm_rifle'],
        'fine_weld': True,                    # the DMR's boot 1: tool's 1/512 weld drops small triangles
    },

    # step 2 -- kind 'h3' with `h4:` bitmaps (h3_hud_art.decode -> h4_tags.decode_bitmap). Halo 4's materials:
    # METAL (srf_char_forerunner_andrew: the diffuse x a 0.165 grey tint, mostly reflection) and SHELL
    # (srf_char_cov_specdetail) share ONE diffuse (1024 x 512) and a SIGNED DXN normal map (2048 x 1024: decoded
    # as unsigned it piles at 0 / 255 -- the AR's 'bump_snorm'); the control map's R (specular) = the env mask in
    # the diffuse's alpha (Halo 1's reflection-mask rule) -> both on the PR's main shader (Halo 1 drew both from
    # the diffuse). GLOW (srf_char_blinn_selfillum: the CONTROL map as its colour, si teal 0, 1, 0.73 x20): three UV
    # islands (the top strip, the trapezoid, the dot), white in every control channel -> the control map tinted
    # teal on the plasma cannon's additive illum (B3's indicator). THE ON-GUN DISPLAY (srf_constant_meter on
    # `heat`): the HEAT PANEL = 7 stage images (`buildup`: stage k = k segments lit, picked by heat) -> the PR's
    # own heat-gauge shader (meter value AND colour by heat, B3): meter map = each texel's first lit stage
    # (h2_port_textures 'stages', new for C1), alpha map = the full panel; the dim teal BASE and bright WIRE outline
    # (boot 1: static additive teal -> boot 2: B3's DISPLAY, the PR gauge held fully lit, colour by heat as Halo 4's
    # albedo tint: base teal -> orange, wire teal -> red; shapes as alpha maps). THE OVERHEAT CHEVRON (srf_blinn_selfillum by
    # `overheated`): Halo 2 has no shader input for `overheated` (no Halo 2 shader names it) -> the PR gauge at a
    # constant level 0.8 = Halo 4's HEAT WARNING threshold: lit from heat 0.8, through the overheat's first 0.67 s
    'textures': {
        'kind': 'h3',
        'rel': ST + r'\bitmaps',
        'shaders_dir': ST + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(H4 + SBM + 'storm_assault_carbine_default_diff.bitmap', 'storm_rifle', PRW + r'\bitmaps\plasma_rifle',
                     ('alpha_from', H4 + SBM + 'storm_assault_carbine_default_control.bitmap', 0), (1024, 512)),
                    (H4 + SBM + 'storm_assault_carbine_default_normal.bitmap', 'storm_rifle_bump',
                     PRW + r'\bitmaps\plasma_rifle_bump', 'bump_snorm', (1024, 512)),
                    (H4 + SBM + 'storm_assault_carbine_default_control.bitmap', 'storm_rifle_glow',
                     r'objects\weapons\rifle\shotgun\bitmaps\illum_sights', ('tint', (0.0, 1.0, 0.73), 0), (512, 256)),
                    # the base and wire SHAPES as gauge alpha maps (the base's grey up to 92 levelled to full alpha:
                    # h2_port_textures 'levels' + 'alpha', boot 2), one display meter map held lit (B3's: alpha 0)
                    (H4 + SBM + 'cac_display_base.bitmap', 'storm_rifle_base_alpha', PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha',
                     ('levels', 0, (0, 92), 0.0, (1.0, 1.0, 1.0), 'alpha'), None),
                    (H4 + SBM + 'cac_display_wire.bitmap', 'storm_rifle_wire_alpha', PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha',
                     ('alpha_from', H4 + SBM + 'cac_display_wire.bitmap', 3), None),
                    (None, 'storm_rifle_display_meter', PRW + r'\bitmaps\plasma_rifle_heat_gauge',
                     ('gradient', 'u', False, (2.0, 3.0), 'alpha'), (16, 16)),
                    # the heat panel: stage k lit from heat k / 6 x 0.97 (B3: the bolt before the overheat lands ~0.95)
                    (H4 + SBM + 'buildup.bitmap', 'storm_rifle_heat_alpha', PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha',
                     ('stages', 'shape'), (128, 128)),
                    (H4 + SBM + 'buildup.bitmap', 'storm_rifle_heat_meter', PRW + r'\bitmaps\plasma_rifle_heat_gauge',
                     ('stages', 'meter', (0.0, 0.97)), (128, 128)),
                    # the chevron: shape = overheat image 0's alpha; level a constant 0.8 (a ramp over a huge window)
                    (H4 + SBM + 'overheat.bitmap', 'storm_rifle_overheat_alpha', PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha',
                     ('alpha_from', H4 + SBM + 'overheat.bitmap', 3), (64, 64)),
                    (None, 'storm_rifle_overheat_meter', PRW + r'\bitmaps\plasma_rifle_heat_gauge',
                     ('gradient', 'u', False, (-4000.0, 1000.0), 'alpha'), (16, 16))],
        'shaders': [
            ('storm_rifle_metal', PRW + r'\shaders\plasma_rifle_main', {
                PRW + r'\bitmaps\plasma_rifle_bump_active_camo': ST + r'\bitmaps\storm_rifle_bump',
                PRW + r'\bitmaps\plasma_rifle_bump': ST + r'\bitmaps\storm_rifle_bump',
                PRW + r'\bitmaps\plasma_rifle': ST + r'\bitmaps\storm_rifle'}),
            ('storm_rifle_shell', PRW + r'\shaders\plasma_rifle_main', {
                PRW + r'\bitmaps\plasma_rifle_bump_active_camo': ST + r'\bitmaps\storm_rifle_bump',
                PRW + r'\bitmaps\plasma_rifle_bump': ST + r'\bitmaps\storm_rifle_bump',
                PRW + r'\bitmaps\plasma_rifle': ST + r'\bitmaps\storm_rifle'}),
            ('storm_rifle_glow', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': ST + r'\bitmaps\storm_rifle_glow'}),
            # the alpha FIRST (the Flamethrower's: a repoint refuses two records of one length)
            ('storm_rifle_display_heat', PRW + r'\shaders\plasma_rifle_gauge',
             {PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha': ST + r'\bitmaps\storm_rifle_heat_alpha',
              PRW + r'\bitmaps\plasma_rifle_heat_gauge': ST + r'\bitmaps\storm_rifle_heat_meter'}),
            ('storm_rifle_display_base', PRW + r'\shaders\plasma_rifle_gauge',
             {PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha': ST + r'\bitmaps\storm_rifle_base_alpha',
              PRW + r'\bitmaps\plasma_rifle_heat_gauge': ST + r'\bitmaps\storm_rifle_display_meter'}),
            ('storm_rifle_display_wire', PRW + r'\shaders\plasma_rifle_gauge',
             {PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha': ST + r'\bitmaps\storm_rifle_wire_alpha',
              PRW + r'\bitmaps\plasma_rifle_heat_gauge': ST + r'\bitmaps\storm_rifle_display_meter'}),
            ('storm_rifle_overheat', PRW + r'\shaders\plasma_rifle_gauge',
             {PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha': ST + r'\bitmaps\storm_rifle_overheat_alpha',
              PRW + r'\bitmaps\plasma_rifle_heat_gauge': ST + r'\bitmaps\storm_rifle_overheat_meter'}),
        ],
        'report_rows': [(ST + r'\bitmaps\storm_rifle_bump', 'the port'), (PRW + r'\bitmaps\plasma_rifle_bump', 'Bungie Plasma Rifle')],
    },

    # step 3 -- h2_port_weapon.py: the H2 PLASMA RIFLE's weapon (spew, heat + battery, its overheat effect and FP
    # overheat states, its HUD) with its bolt, firing / misfire / overheat damage, both firing effects, the trail,
    # the muzzle light and the material effects cloned (B3's set). The .model is the COVENANT CARBINE's (graph-less:
    # the PR's names a world graph whose idle holds its rods, B3). The PR's two prong LENS FLARES (`heat_flare`,
    # no Halo 4 marker) scale by `ready` -> `primary_charged` (0 on a spew trigger): off (B3)
    'weapon': {
        'weapon': WP,
        'clones': [(PRW + r'\plasma_rifle.weapon', WP),
                   (CC + r'\covenant_carbine.model', ST + r'\storm_rifle.model'),
                   (PRW + r'\projectiles\plasma_rifle_bolt.projectile', PJ),
                   (PRW + r'\damage_effects\plasma_rifle_bolt.damage_effect', DM + r'\storm_rifle_bolt.damage_effect'),
                   (PRW + r'\damage_effects\plasma_rifle_upper_trigger.damage_effect', DM + r'\storm_rifle_upper_trigger.damage_effect'),
                   (PRW + r'\damage_effects\plasma_rifle_lower_trigger.damage_effect', DM + r'\storm_rifle_lower_trigger.damage_effect'),
                   (PRW + r'\damage_effects\plasma_rifle_misfire.damage_effect', DM + r'\storm_rifle_misfire.damage_effect'),
                   (PRW + r'\damage_effects\plasma_rifle_overheat.damage_effect', DM + r'\storm_rifle_overheat.damage_effect'),
                   (PRFX + r'\upper_fire.effect', FX + r'\upper_fire.effect'),
                   (PRFX + r'\lower_fire.effect', FX + r'\lower_fire.effect'),
                   (PRFX + r'\overheated.effect', FX + r'\overheated.effect'),
                   (PRFX + r'\plasma_streak.contrail', FX + r'\storm_rifle_streak.contrail'),
                   (PRFX + r'\plasma_streak.light_volume', FX + r'\storm_rifle_streak.light_volume'),
                   (PRW + r'\plasma_rifle_muzzle_flash.light', ST + r'\storm_rifle_muzzle_flash.light'),
                   (MAT + r'\plasma_rifle.material_effects', FX + r'\storm_rifle.material_effects'),
                   (MAT + r'\plasma_rifle.material_effects', FX + r'\storm_rifle_bolt.material_effects'),
                   # its own HUD (step 7): the PR's -- battery count, heat meter, plate, reticle, backpack
                   (r'ui\hud\pr_hud.new_hud_definition', r'ui\hud\storm_rifle.new_hud_definition')],
        # THE 3P LABEL (B3, boot 3): rifle / cb (the Carbine's two-handed class in the Elite, Dervish and Chief
        # graphs); the PR's rifle / pr is one-handed in the Elite's
        'string_ids': {'rifle': 'rifle', 'pr': 'cb'},
        'string_ids_done': ('weapon name', 'cb'),
        # CHECK 10 (B3): the PR's flash_c_generic_med fans two sprites SIDEWAYS (+-0.06 wu, +-120 deg); Halo 4's
        # flash sits at the bore -> the pair turned onto the bore axis (check 10 re-reads it against Halo 4's)
        'byte_edits': [(FX + r'\%s.effect' % fx, old, '0ad7a3bc00000000000000000000000000000000',
                        ('translational offset', 'relative direction'))
                       for fx in ('upper_fire', 'lower_fire')
                       for old in ('0ad7a3bc000000008fc2753d00000000920a0640',      # +0.06 wu, +120 deg
                                   '0ad7a3bc000000008fc275bd00000000920a06c0')],    # -0.06 wu, -120 deg
        # step 4a (user): the bolt is Halo 4's plasma_fast -- Halo 2 has that group (its own rows)
        'string_id_renames': [(WP, {'ready': 'primary_charged'}),
                              (DM + r'\storm_rifle_bolt.damage_effect', {'plasma_slow': 'plasma_fast'})],
        # THE DISPLAY's colours (the cloned PR gauge's functions): meter_on_color, Bungie's green -> red transition
        # by heat -> Halo 4's own ramps (boot 2: heat stages yellow -> red, base teal -> orange, wire teal -> red; the
        # chevron Halo 4's amber 255, 200, 45 at every heat); meter_off_opacity (Bungie's 0.5-0.67 pulse) -> 0: Halo 4
        # draws only what is lit; the base's and wire's meter_value held at 1 (B3's DISPLAY: always lit)
        'function_edits': [(ST + r'\shaders\%s.shader' % sh, PR_ON_COLOR, on) for sh, on in (
                               ('storm_rifle_display_heat', ST_HEAT_ON), ('storm_rifle_overheat', ST_CHEVRON_ON),
                               ('storm_rifle_display_base', ST_BASE_ON), ('storm_rifle_display_wire', ST_WIRE_ON))]
                          + [(ST + r'\shaders\%s.shader' % sh, PR_OFF_OPACITY, ST_OFF_OPACITY)
                             for sh in ('storm_rifle_display_heat', 'storm_rifle_overheat', 'storm_rifle_display_base',
                                        'storm_rifle_display_wire')]
                          + [(ST + r'\shaders\%s.shader' % sh, PR_METER_VALUE, ST_DISPLAY_VALUE)
                             for sh in ('storm_rifle_display_base', 'storm_rifle_display_wire')],
        'wiring': [
            (WP, 'hlmt', PRW + r'\plasma_rifle', ST + r'\storm_rifle', 'world model'),
            (ST + r'\storm_rifle.model', 'mode', CC + r'\covenant_carbine', ST + r'\storm_rifle', 'the world render model', {'nth': 0}),
            # the Focus Rifle's: a re-clone (--force) puts the Carbine's hull back -> the step-5 hull re-wired here
            (ST + r'\storm_rifle.model', 'coll', CC + r'\covenant_carbine', ST + r'\storm_rifle', 'the hull (step 5)'),
            (WP, 'mode', PRW + r'\fp_plasma_rifle\fp_plasma_rifle', ST + r'\fp_storm_rifle\fp_storm_rifle',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', PRW + r'\fp_plasma_rifle\fp_plasma_rifle', ST + r'\fp_storm_rifle\fp_storm_rifle',
             'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\rifle\fp_plasma_rifle\fp_plasma_rifle',
             r'objects\characters\masterchief\fp\weapons\rifle\fp_storm_rifle\fp_storm_rifle', "Master Chief FP graph: Halo 4's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\rifle\fp_plasma_rifle\fp_plasma_rifle',
             r'objects\characters\dervish\fp\weapons\rifle\fp_storm_rifle\fp_storm_rifle', "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'proj', PRW + r'\projectiles\plasma_rifle_bolt', ST + r'\projectiles\storm_rifle_bolt', 'the bolt'),
            (WP, 'jpt!', PRW + r'\damage_effects\plasma_rifle_upper_trigger', DM + r'\storm_rifle_upper_trigger', 'firing damage (upper)'),
            (WP, 'jpt!', PRW + r'\damage_effects\plasma_rifle_lower_trigger', DM + r'\storm_rifle_lower_trigger', 'firing damage (lower)'),
            (WP, 'jpt!', PRW + r'\damage_effects\plasma_rifle_misfire', DM + r'\storm_rifle_misfire', 'misfire damage (upper)', {'nth': 0}),
            (WP, 'jpt!', PRW + r'\damage_effects\plasma_rifle_misfire', DM + r'\storm_rifle_misfire', 'misfire damage (lower)', {'nth': 0}),
            (WP, 'effe', PRFX + r'\upper_fire', FX + r'\upper_fire', 'firing effect, upper muzzle'),
            (WP, 'effe', PRFX + r'\lower_fire', FX + r'\lower_fire', 'firing effect, lower muzzle'),
            (WP, 'effe', PRFX + r'\overheated', FX + r'\overheated', 'the overheat (the vent)'),
            (WP, 'ligh', PRW + r'\plasma_rifle_muzzle_flash', ST + r'\storm_rifle_muzzle_flash', 'the muzzle light'),
            (WP, 'foot', MAT + r'\plasma_rifle', FX + r'\storm_rifle', 'material effects (the weapon)'),
            (WP, 'nhdt', r'ui\hud\pr_hud', r'ui\hud\storm_rifle', 'its own HUD (step 7)'),
            (FX + r'\overheated.effect', 'jpt!', PRW + r'\damage_effects\plasma_rifle_overheat', DM + r'\storm_rifle_overheat', 'overheat damage'),
            (PJ, 'jpt!', PRW + r'\damage_effects\plasma_rifle_bolt', DM + r'\storm_rifle_bolt', 'impact damage'),
            (PJ, 'foot', MAT + r'\plasma_rifle', FX + r'\storm_rifle_bolt', 'impact material effects (the bolt)'),
            # the trail and the light volume pool ONE path (two classes): each by nth, tool-verified (B3)
            (PJ, 'cont', PRFX + r'\plasma_streak', FX + r'\storm_rifle_streak', 'the trail', {'nth': 0}),
            (PJ, 'MGS2', PRFX + r'\plasma_streak', FX + r'\storm_rifle_streak', 'the light volume', {'nth': 0}),
        ],
        'shared': [(r'effects\lens_flares\plasma_rifle', "the PR's prong flares: kept, scaled by primary_charged (0) = off"),
                   (r'effects\objects\weapons\pistol\plasma_pistol\misfire', "the PR's misfire effect (Bungie's; no misfire: user 4a)"),
                   (r'objects\weapons\damage_effects\strike_melee, smash_melee(_response)',
                    "Halo 4 names strike_melee too: Halo 2's own, shared by every weapon"),
                   (r'effects\impact\plasma_slow\*', "the bolt's per-material detonation effects (Bungie's, until the look step)")],
    },

    # step 4 -- h2_port_numbers.py: HALO 4's OWN values (DEFAULT = Original, boot 1); the balanced rows are the
    # catalog's. h3_weapon_values.py --kit h4 rifle\storm_assault_carbine\storm_assault_carbine
    'numbers': {
        'numbers': [
            # 10/s, no ramp (the reset rule fires 10/s: k 1.000); the PR's own 6 -> 9 over 0.8 s cleared
            (WP, 'rounds per second', 'barrels', 0, 0, [10.0, 10.0]),
            (WP, 'acceleration time', 'barrels', 0, 0, 0.0),
            (WP, 'deceleration time', 'barrels', 0, 0, 0.0),
            # heat: 0.09 a bolt, loss 0.55 / 0.3 overheated, recovery 0.1, threshold 1 -> bolt 27 at 2.6 s, vent 3.0 s
            (WP, 'heat generated per round', 'barrels', 0, 0, 0.09),
            (WP, 'heat loss per second', '', 0, 0, 0.55),
            (WP, 'overheated heat loss per second', '', 0, 0, 0.3),
            (WP, 'heat recovery threshold', '', 0, 0, 0.1),
            (WP, 'overheated threshold', '', 0, 0, 1.0),
            # the battery: 167 bolts (0.006)
            (WP, 'age generated per round', 'barrels', 0, 0, 0.006),
            # no misfire (Halo 4 has none; user 4a: Balanced none too) -- the PR's 0.9 / 0.25 cleared
            (WP, 'age misfire start', '', 0, 0, 0.0),
            (WP, 'age misfire chance', '', 0, 0, 0.0),
            # the single-wield cone (nth 1; the dual copy is unused once dual wield is cleared), min 0
            (WP, 'error angle', 'barrels', 0, 1, [0.5, 2.75]),
            (WP, 'minimum error', 'barrels', 0, 0, 0.0),
            # aim: Halo 4's MODE block (Halo 1's reading, the user's Halo 1 boots)
            (WP, 'autoaim angle', '', 0, 0, 5.0),
            (WP, 'autoaim range', '', 0, 0, 15.0),
            (WP, 'magnetism angle', '', 0, 1, 10.0),
            (WP, 'magnetism range', '', 0, 1, 20.0),
            # flags'': `can be dual wielded` (bit 22) cleared -- Halo 4's Storm Rifle is two-handed (B3's value)
            (WP, 'flags', '', 0, 2, 133120),
            # the bolt: 50 wu/s, no speed change, range 100
            (PJ, 'initial velocity', '', 0, 0, 50.0),
            (PJ, 'final velocity', '', 0, 0, 50.0),
            (PJ, 'maximum range', '', 0, 0, 100.0),
            # 8 plasma_fast (the group: `weapon` string_id_renames), instantaneous acceleration 0.125
            (DM + r'\storm_rifle_bolt.damage_effect', 'damage lower bound', '', 0, 0, 8.0),
            (DM + r'\storm_rifle_bolt.damage_effect', 'damage upper bound', '', 0, 0, [8.0, 8.0]),
            (DM + r'\storm_rifle_bolt.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.125),
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # step 4b, lists 2 / 4: Halo 4's own (the PR clone held its bloom decay 0.6, recovery 0.05, ding 0.25)
            (WP, 'deceleration time', 'barrels', 0, 1, 0.5),
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.1),
            (WP, 'active camo ding', '', 0, 0, 0.4),
            (DM + r'\storm_rifle_bolt.damage_effect', 'active camouflage damage', '', 0, 0, 0.25),
        ],
        'skipped': [
            ('manual vent (reload: vent_enter / loop / exit)', 'no Halo 2 vent -- the overheat stands in (B3)'),
            ('heat warning threshold 0.8', "no Halo 2 field: the overheat chevron lights from 0.8 (the textures)"),
            ('fire recovery time 0.0667', 'a 15/s ceiling above the 10/s rate: no effect'),
            ('aim assist first struct 2 / 25, 5 / 25', "Halo 4's mode block is the one it plays (Halo 1's reading)"),
        ],
    },

    # step 5 -- the Carbine's authored hull (its .model is the port's) on the port's own world skeleton (B3's)
    'collision': {
        'donor': CC + r'\covenant_carbine',
        'port': ST + r'\storm_rifle',
        'src': r'covenant_carbine\collision\collision.jms',
        'out': ST + r'\collision\storm_rifle.jms',
        'port_render_jms': ST + r'\render\storm_rifle.jms',
        'donor_render_jms': r'covenant_carbine\render\covenant_carbine_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (the SAW rework's route): Halo 4's OWN FP animations (the Foundry
    # dump out\h4_fp\storm_fp_assault_carbine.json, Halo 1's C1), the arms RE-SOLVED onto Halo 1's = Halo 2's
    # masterchief (h1_fp_retarget._resolve_arms), the Dervish re-posed from the Chief's frames with the SAW's three
    # Dervish rules from the start (repose 'direction', the wrist offset faded at the edges, the fidgets' idle
    # finger grip). Halo 4's own overheat states = the PR's: overheating 60 -> overheating, o_h_exit 38 -> o_h_exit,
    # and Halo 2's LOOPING `overheated` = overheating's last frame HELD (Halo 1's C1 boot 1: Halo 4's own
    # `overheated` sits 16-25 cm off both neighbours; h2_port_fp_anims map `hold`, new for C1); ready_overheated /
    # throw_overheated Halo 4's own. Not reproduced: the manual vent (vent_enter / loop / exit, throw_vent,
    # melee_strike_vent), melee_strike_overheated (no PR slot), sprint / jump / land / fall, ready_initial
    'fp_anims': {
        # the FP position (the DMR's rule: arms and gun together, the weapon field 0): the SAW's to start
        'model_offset': (0.0, 0.0, -0.03),
        'kind': 'h4',
        # BOOT 2 (04a, user: 'the flashlight is not centred on the Arbiter'): the FP light hangs on the arms'
        # `flashlight` marker on `base` (the Flamethrower's 2026-11-04 finding), and the re-solve left `base` 27.5 deg
        # turned / 7 cm off its bind (64 deg in the melee) -> held at its bind every frame (both species)
        'pin_base': True,
        'retarget': {
            'graph': H4 + SFP + '.model_animation_graph',
            'render_model': RM,
            'nodes': {'gun': 'frame gun', 'cannister': 'frame cannister', 'top_vent': 'frame top_vent',
                      'bottom_vent': 'frame bottom_vent'},
            'drop_nodes': tuple(DROP),
        },
        'chief_arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
        'weapon_nodes': ['gun', 'cannister', 'top_vent', 'bottom_vent'],
        'clear_verify': True,
        # (the targets of `end_into` first: idle, then the overheat's held pose)
        'map': [('first_person:idle', 'first_person:idle', {'loop': True}),
                ('first_person:overheating', 'first_person:overheating'),
                # Halo 2 loops it through the 3.0 s overheat: a still pose, 30 frames
                ('first_person:overheating', 'first_person:overheated', {'hold': 30, 'loop': True}),
                ('first_person:o_h_exit', 'first_person:o_h_exit'),
                ('first_person:posing:var1', 'first_person:posing:var1', {'loop': True}),
                ('first_person:posing:var2', 'first_person:posing:var2', {'loop': True}),
                ('first_person:ready', 'first_person:ready'),
                ('first_person:ready_overheated', 'first_person:ready_overheated'),
                ('first_person:put_away', 'first_person:put_away'),
                ('first_person:fire_1:var1', 'first_person:fire_1:var1'),
                ('first_person:fire_1:var2', 'first_person:fire_1:var2'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_1'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_2'),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:throw_overheated', 'first_person:throw_overheated'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        # B7 rule 4 (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species -- melee 3.34 deg,
        # ready_overheated 3.38 deg (cannister 6), o_h_exit 1.17, posing / ready / throw ~0.9-1.0 deg (fingers to 33
        # deg) off the next one's first frame -> the last frames eased onto it. Fire left as it is (10/s loops it)
        'end_into': dict({a: ('first_person:idle', 0, 8) for a in (
            'first_person:melee_strike_1', 'first_person:melee_strike_2', 'first_person:posing:var1',
            'first_person:posing:var2', 'first_person:throw_grenade', 'first_person:o_h_exit')},
            **{'first_person:ready': ('first_person:idle', 0, 6),
               'first_person:ready_overheated': ('first_person:overheated', 0, 6),
               'first_person:throw_overheated': ('first_person:overheated', 0, 8)}),
        # Halo 4's FRAME events (its .frame_event_list: melee hit 4, allow interruption ...) and one sound per
        # Halo 4 cue at its frame (the SAW's rule): posing var1 idle a / b / c @0 / 38 / 68, var2 a / c @0 / 60
        'source_events': {'cues': {
            'first_person:ready': [('st_ready', 0)],
            'first_person:ready_overheated': [('st_ready', 0)],
            'first_person:melee_strike_1': [('st_melee', 0)],
            'first_person:melee_strike_2': [('st_melee', 0)],
            'first_person:posing:var1': [('st_pose_a', 0), ('st_pose_b', 38), ('st_pose_c', 68)],
            'first_person:posing:var2': [('st_pose_a', 0), ('st_pose_c', 60)],
            'first_person:overheating': [('st_overheat', 0)],
            'first_person:o_h_exit': [('st_oh_exit', 0)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\rifle\fp_storm_rifle',
                # the SMG for its 17 sound slots (the SAW's / DMR's reason)
                'seed': r'objects\characters\masterchief\fp\weapons\rifle\fp_smg\fp_smg'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\rifle\fp_storm_rifle',
                'seed': r'objects\characters\dervish\fp\weapons\rifle\fp_smg\fp_smg',
                # the SAW's three Dervish rules (H2_PORT_PLAN "SAW rework" 1-3), from the start
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var1', 'first_person:posing:var2']},
                'retarget': {'hand_offset_anims': dict(
                    {a: {'l': DERVISH_LEFT} for a in (
                        'first_person:idle', 'first_person:posing:var1', 'first_person:posing:var2',
                        'first_person:fire_1:var1', 'first_person:fire_1:var2', 'first_person:moving',
                        'first_person:look')},
                    **{a: {'l': DERVISH_LEFT, 'edges': e} for a, e in (
                        ('first_person:melee_strike_1', {'in': 6, 'out': 8}),
                        ('first_person:throw_grenade', {'in': 8, 'out': 8}),
                        ('first_person:throw_overheated', {'in': 8, 'out': 8}),
                        ('first_person:overheating', {'in': 10, 'out': 10}),
                        ('first_person:o_h_exit', {'in': 10, 'out': 10}),
                        ('first_person:ready', {'out': 8}),
                        ('first_person:ready_overheated', {'out': 8}),
                        ('first_person:put_away', {'in': 3}))})}},
        },
        'weapon_dir': ST + r'\fp_storm_rifle',
    },

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`, new for C1: Halo 1's
    # h4_event reader). First-person events live in the PLAYER bank assault_carbine_player; fire = SIX layers at
    # once (Halo 1's C1: a random crack of 9 [2-10], body 1, sweetener 0, body 14, a random tail of 3 [11-13], a
    # 30 ms haptics click 15 dropped) -> 9 permutations; the far tail alone in the fire_lod slot (the SAW's).
    # One sound per Halo 4 cue (the SAW's rule). The drop, the bolt's flyby (proj_cov_whizby) and its impact
    # (plasma_impact_generic) from shared banks (`@bank`); Halo 4's projectile loop events are empty in MCC
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\upper_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'storm_rifle'),
        'audio_key': 'Storm Rifle',
        'wwise_bank': 'assault_carbine_player',
        'h4_bank': {
            'st_fire': [FIRE + ':2,3,4,5,6,7,8,9,10', FIRE + ':1', FIRE + ':0', FIRE + ':14', FIRE + ':11,12,13'],
            'st_fire_lod': [FIRE + ':11,12,13'],
            'st_ready': ['play_wea_assault_carbine_switchto_mech_player', 'play_wea_assault_carbine_switchto_fly_player'],
            'st_melee': ['play_wea_assault_carbine_foley_melee1_player'],
            'st_pose_a': ['play_wea_assault_carbine_idle_player_a'],
            'st_pose_b': ['play_wea_assault_carbine_idle_player_b'],
            'st_pose_c': ['play_wea_assault_carbine_idle_player_c'],
            'st_overheat': ['play_wea_assault_carbine_player_overheat', 'play_wea_assault_carbine_over_heat_a',
                            'play_wea_assault_carbine_over_heat_b'],
            'st_oh_exit': ['play_wea_assault_carbine_over_heat_b', 'play_wea_assault_carbine_oh_foley_exit_player'],
            'st_drop': ['play_wea_drop_rifle_cv_assault_carbine_nonplayer'],
            'st_flyby': ['play_weapons_impacts_riccs_plasma_flyby_reach@proj_cov_whizby'],
            'st_impact': ['play_wea_plasma_impact_dirt@plasma_impact_generic']},
        'sounds': {'st_fire': ('st_fire', 'weapon_fire'), 'st_fire_lod': ('st_fire_lod', 'weapon_fire'),
                   'st_ready': ('st_ready', 'weapon_ready'), 'st_melee': ('st_melee', 'weapon_melee'),
                   'st_pose_a': ('st_pose_a', 'weapon_animation'), 'st_pose_b': ('st_pose_b', 'weapon_animation'),
                   'st_pose_c': ('st_pose_c', 'weapon_animation'),
                   'st_overheat': ('st_overheat', 'weapon_overheat'), 'st_oh_exit': ('st_oh_exit', 'weapon_overheat'),
                   'st_drop': ('st_drop', 'object_impacts'),
                   'st_flyby': ('st_flyby', 'projectile_flyby'), 'st_impact': ('st_impact', 'projectile_impact')},
        # B3's repoints (the PR's firing effects, bolt, material effects), Halo 4's sounds in
        'repoint_fx': [(r'sound\weapons\plasma_rifle\plas_rifle_fire', 'st_fire'),
                       (r'sound_remastered\weapons\plasma_rifle\plasma_rifle_fire_lod', 'st_fire_lod'),
                       (r'sound_remastered\weapons\plasma_rifle\plasmarifle_lfe', 'st_fire_lod'),
                       (r'sound_remastered\weapons\plasma_rifle\plas_fire_mech_swtnr', 'st_fire_lod')],
        'repoint_weapon': [],
        'repoint_tags': [(FX + r'\lower_fire.effect', r'sound\weapons\plasma_rifle\plasma_rifle_fire', 'st_fire'),
                         (FX + r'\lower_fire.effect', r'sound_remastered\weapons\plasma_rifle\plas_rifle_fire_bottom', 'st_fire_lod'),
                         (FX + r'\lower_fire.effect', r'sound_remastered\weapons\plasma_rifle\plasma_rifle_fire_lod', 'st_fire_lod'),
                         (FX + r'\lower_fire.effect', r'sound_remastered\weapons\plasma_rifle\plasmarifle_lfe', 'st_fire_lod'),
                         (FX + r'\lower_fire.effect', r'sound_remastered\weapons\plasma_rifle\plas_fire_mech_swtnr', 'st_fire_lod'),
                         (PJ, r'sound\weapons\plasma_rifle\plasma_proj', 'st_flyby'),
                         (FX + r'\storm_rifle.material_effects', r'sound\weapons\plasma_rifle\plasma_rifle_drop', 'st_drop'),
                         (FX + r'\storm_rifle.material_effects', r'sound\weapons\plasma_rifle\plasma_rifle_drop_soft', 'st_drop'),
                         (FX + r'\storm_rifle.material_effects', r'sound\weapons\plasma_rifle\plasma_hit', 'st_impact'),
                         (FX + r'\storm_rifle_bolt.material_effects', r'sound\weapons\plasma_rifle\plasma_rifle_drop', 'st_drop'),
                         (FX + r'\storm_rifle_bolt.material_effects', r'sound\weapons\plasma_rifle\plasma_rifle_drop_soft', 'st_drop'),
                         (FX + r'\storm_rifle_bolt.material_effects', r'sound\weapons\plasma_rifle\plasma_hit', 'st_impact')],
        # the SMG seed's 17 references, all repointed; unused dual slots point at the ready
        'graph_sounds': (('smg_melee1', 'st_melee'), ('smg_ready', 'st_ready'), ('smg_reload', 'st_overheat'),
                         ('smg_reload_full', 'st_oh_exit'), ('smg_dual_ready', 'st_pose_a'),
                         ('smg_posing_var0', 'st_pose_b'), ('smg_posing_var1', 'st_pose_c'),
                         ('smg_dual_reload_left', 'st_ready'), ('smg_dual_reload_right', 'st_ready'),
                         ('smg_dual_posing_0_l', 'st_ready'), ('smg_dual_posing_0_r', 'st_ready'),
                         ('smg_dual_posing_1_l', 'st_ready'), ('smg_dual_posing_1_r', 'st_ready'),
                         ('smg_dual_posing_2_l', 'st_ready'), ('smg_dual_posing_2_r', 'st_ready'),
                         ('smg_dual_posing_3_l', 'st_ready'), ('smg_dual_posing_3_r', 'st_ready')),
        'graph_sound_dir': r'sound\weapons\smg' + '\\',
        'gain': {},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_storm_rifle_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_storm_rifle_graphs_before_sounds',
    },

    # step 7 -- the PR's battery count + heat meter stay as they are (a battery weapon: no ammo pips); only the
    # stowed (backpack) icon is the port's. The plate: the PR's, its symbol repainted from the port's mesh (the
    # lit display parts left out of the drawing) -- B3's
    'meter': {
        'backpack_only': True,
        'port_hud': r'ui\hud\storm_rifle',
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\storm_rifle_backpack',
        'backpack_size': (62, 30),
        'model_3p': ST_JMS,
        'model_skip': ('storm_rifle_display_base', 'storm_rifle_display_heat', 'storm_rifle_display_wire',
                       'storm_rifle_overheat', 'storm_rifle_glow'),
    },
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\plasma_rifle_bkd',
        'other': NEW_HUD + r'\backgrounds\plasma_pistol_bkd',
        'name': 'storm_rifle_bkd',
        'hud': r'ui\hud\storm_rifle',
        'model_3p': ST_JMS,
        'model_skip': ('storm_rifle_display_base', 'storm_rifle_display_heat', 'storm_rifle_display_wire',
                       'storm_rifle_overheat', 'storm_rifle_glow'),
        'fallback_box': (105, 191, 5, 34),
        'stretch': 1.4,
        # the PR plate is the SMG's shape: 8 images, 0-3 bright (right / left / right out / left out), 4-7 dim.
        # BOOT 1 (user: 'the icon as the currently equipped weapon is tiny'): the weapon box came from the PR's own
        # pistol-sized symbol (diff against the PP plate: x 124..168, 44 x 27 px) -> the rifle box right of the
        # plate's divider, the SAW's (105..191 x 5..34, 86 x 29), on every image
        'all_images': {'dim': {4: 0, 5: 1, 6: 2, 7: 3}, 'boxes': {i: (105, 191, 5, 34) for i in range(8)}},
    },
    # Halo 4's crosshair, read off its CUI screen (ui\hud\weapons\covenant\assault_carbine.cui_screen): four 16 x 16
    # ac_tick wedges 1 unit off the centre (top-left flipped x, bottom-right flipped y, bottom-left both), opacity
    # 0.9, and the faint ring ac_circle 128 x 1.1 about its centre (-64.5, -65 -> -70.9, -71.4, 140.8 across),
    # opacity 0.35. SIZE (h2_port_reticle `px_per_unit`, new for C1): the CUI screen is 1280 x 720 units = 1.5 px a
    # unit at 1080p, / 1.117 (B3's rule from Reach's ring) = 1.343 reticle px a unit; the ring (189 px) outgrows the
    # PR's 180 px crosshair -> a 200 px canvas
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 4,                 # the PR's crosshair (the cloned HUD's)
        'name': 'storm_rifle_reticle',
        'hud': r'ui\hud\storm_rifle',
        'px_per_unit': 1.343,
        'canvas': 200,
        'h4_art': r'ui\hud\weapons\covenant\assault_carbine\bitmap',
        'layout': [('ac_tick', 1, -18, 16, 16, False, False, 0.9),
                   ('ac_tick', -18, -18, 16, 16, True, False, 0.9),
                   ('ac_tick', 1, 1, 16, 16, False, True, 0.9),
                   ('ac_tick', -18, 1, 16, 16, True, True, 0.9),
                   ('ac_circle', -70.9, -71.4, 140.8, 140.8, False, False, 0.35)],
        'preview': 'storm_rifle_reticle_preview.png',
    },
    # step 8 -- the pickup icon at the reserved U+E14A, untinted (the H2 ICON RULE); pr_* -> st2_*
    'glyph': {
        'box': (160, 62),
        'model_3p': ST_JMS,
        'model_skip': ('storm_rifle_display_base', 'storm_rifle_display_heat', 'storm_rifle_display_wire',
                       'storm_rifle_overheat', 'storm_rifle_glow'),
        'tif': 'storm_rifle_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},
    },
    'messages': {
        'donor_prefix': 'pr', 'donor_icon': '&plasma_rifle',
        'donor_name': 'Plasma Rifle', 'port_name': 'Storm Rifle',
        'names': [('a Plasma Rifle', 'a Storm Rifle')],
        'weapon': WP,
    },

    # step 4b -- port_field_audit.py --port h2:storm_rifle: the source pair (Halo 4's Storm Rifle vs Halo 4's plasma
    # pistol, the yardstick) against the target pair (the port vs Halo 2's plasma pistol)
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_assault_carbine.weapon',
                              r'objects\weapons\pistol\storm_plasma_pistol\storm_plasma_pistol.weapon'),
                   'projectile': (SW + r'\projectiles\storm_assault_carbine_bolt.projectile',
                                  r'objects\weapons\pistol\storm_plasma_pistol\projectiles\storm_plasma_pistol_bolt.projectile'),
                   'damage_effect': (SW + r'\projectiles\storm_assault_carbine_bolt.damage_effect',
                                     r'objects\weapons\pistol\storm_plasma_pistol\projectiles\damage_effects\storm_plasma_pistol_bolt.damage_effect')},
        'target': {'weapon': (WP, PPW + r'\plasma_pistol.weapon'),
                   'projectile': (PJ, PPW + r'\projectiles\plasma_pistol_bolt.projectile'),
                   'damage_effect': (DM + r'\storm_rifle_bolt.damage_effect', PPW + r'\damage_effects\plasma_pistol_bolt.damage_effect')},
        # the close-out re-run (2026-12-05, after boot 4)
        'decisions': {
            'old message index 22 (source 14)': "the port's own pickup line (st2_*, h2_port_messages): not a number to port",
            "deceleration time' 0.5 / illumination recovery 0.1 / active camo ding 0.4 / camouflage damage 0.25":
                "Halo 4's own, written in numbers after the first 4b run (the PR clone held 0.6 / 0.05 / 0 / 0.2)",
            'lightmap shadow mode never (source default)': "the PR clone's (world-model lighting bookkeeping; world model "
                                                           "confirmed in game, boot 1)",
            'charged illumination 0 (pistol 1)': "a spew trigger has no charge (the pistol's charged shot)",
            'first person weapon offset 0': "the position lives in fp_anims model_offset (the DMR's rule)",
            'autoaim / magnetism (first struct 2 / 25, 5 / 25)': "Halo 4's MODE block written (5 / 15, 10 / 20)",
            'rounds between tracers 0 (source 1) / water gravity / prediction type': "the PR clone's: no tracer, B3's",
            'heat warning threshold 0.8 / manual vent / aim falloffs': 'no such field in Halo 2 (the chevron lights from '
                                                                     '0.8; the overheat is the vent)',
            # the user's close-out re-check (2026-12-05: 'every ported step, especially 4b'), every list read row by row:
            # weapon, list 5 (no source counterpart; the yardstick PP differs, the port holds its DONOR's -- the PR's)
            'acceleration scale 1 / on-ground scales 1.4 / tracking type none / soft recovery 0':
                "the PR clone's (a spew rifle; the PP's plasma tracking belongs to its charged shot)",
            "flags'' 133120": "dual wield cleared (Halo 4's two-handed); cannot fire at max age + loop fp firing kept (PR's)",
            "barrel acceleration / deceleration time' '' 0.8 / 0.6, dual wield damage scale 0.75, error angle' 0.5-2.75":
                "the PR clone's bloom ramp and its unused dual copy (Halo 4: no bloom acceleration; dual wield cleared)",
            # weapon, list 3
            'deviation angle 0 (source 2 first struct, 0 mode block)': "Halo 4's MODE block (the aim Halo 4 plays)",
            'triggers: spew / spew prediction / fire, ONE trigger, barrel count 1 (PP 2: its charge)': "the PR clone's = Halo 4's",
            'barrel prediction type continuous': "= Halo 4's (the PR clone's)",
            'barrel flags / function block / attachments / weapon type / damage reporting type':
                "the PR clone's: engine enums and Halo 2's own effects (Halo 2's enums have no 'storm' / 'assault carbine')",
            # projectile
            "material responses (the PR bolt's 8; the PP's 9)":"the PR bolt's -- Halo 2's plasma bolt convention",
            'water gravity scale 0.2': "= Halo 4's (the PR clone's)",
            'attachments / change colors': "the PR bolt's trail + light volume (the look: boots 1-4 'good')",
            # damage effect, list 5
            'player responses / wobble period': "the PR bolt's (Halo 2's hit feedback)",
        },
    },

    # BALANCED (step 4a, user 2026-12-03: reports/h2_storm_rifle_4a.md). The table reads Halo 2's PLASMA PISTOL's
    # tags, each redirected onto the port's own; value_overrides carry the user's picks (damage by 1.5 pistols, no
    # misfire) and the degenerate rows (the tapped pistol's rate 0, its battery x0.2) -- 'original' too where the
    # table's original is not what the kit holds (Halo 4's aim MODE block, the PR clone's 0 fire recovery / zoom)
    'catalog': {
        'table': 'balance_Storm_Rifle_Halo4_to_Halo2.json',
        'weapon_tag': ST + r'\storm_rifle',
        'port_tags': [(('weap', PPW + r'\plasma_pistol'), ST + r'\storm_rifle'),
                      (('proj', PPW + r'\projectiles\plasma_pistol_bolt'), ST + r'\projectiles\storm_rifle_bolt'),
                      (('jpt!', PPW + r'\damage_effects\plasma_pistol_bolt'), DM + r'\storm_rifle_bolt')],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'value_overrides': {
            **{f: {'value': 6.0, 'original': 8.0,
                   'note': "user 4a: damage by 1.5 Plasma Pistols (x0.75): the plain ratio halved the bolt (Halo 2's "
                           "uncharged pistol bolt 7 is half Halo 4's 14)"}
               for f in ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max')},
            **{f: {'value': 10.0, 'original': 10.0,
                   'note': "Halo 4's 10/s: the pistol is tapped, no rate ratio (fires 10/s under Halo 2's reset rule)"}
               for f in ('Rounds Per Second', 'Rounds Per Second Max')},
            'Fire Recovery Time': {'value': 0.0, 'original': 0.0,
                                   'note': "the PR clone's 0 (Halo 4's 0.0667 is a 15/s ceiling above its 10/s: no effect)"},
            'Age Generated Per Round': {'value': 0.006, 'original': 0.006,
                                        'note': "Halo 4's 167 bolts: the pistol ratio x0.2 is degenerate (B5's keep-the-source rule)"},
            'Age Misfire Start': {'value': 0.0, 'original': 0.0, 'note': "user 4a: no misfire (Halo 4's)"},
            'Age Misfire Chance': {'value': 0.0, 'original': 0.0, 'note': "user 4a: no misfire (Halo 4's)"},
            **{f: {'value': 27.5, 'original': 50.0,
                   'note': "Halo 4's bolt has no speed change: one speed, the initial velocity's ratio (20 -> 11)"}
               for f in ('Initial Velocity', 'Final Velocity')},
            # aim: Halo 4's MODE block (5 / 15, 10 / 20) x the pistol's ratios (its two structs agree)
            'Autoaim Angle': {'value': 7.5, 'original': 5.0, 'note': "Halo 4's mode block 5 x1.5"},
            'Autoaim Range': {'value': 9.0, 'original': 15.0, 'note': "Halo 4's mode block 15 x0.6"},
            'Magnetism Angle': {'value': 11.25, 'original': 10.0, 'note': "Halo 4's mode block 10 x1.125"},
            'Magnetism Range': {'value': 16.0, 'original': 20.0, 'note': "Halo 4's mode block 20 x0.8"},
            'Firing Noise': {'value': 2, 'original': 2, 'note': "Halo 2's loud (Halo 4's 4 is another enum; B3)"},
            **{f: {'value': 0.0, 'original': 0.0, 'note': "no zoom (Halo 4's range 1 = none; the PR clone holds 0)"}
               for f in ('Magnification Range', 'Magnification Range Max')}},
        'fp_animations': r'objects\characters\*\fp\weapons\rifle\fp_storm_rifle\fp_storm_rifle',
        'reload_mult': None,
        'desc': ('%s carried from %s into Halo 2 with its own model, textures, sounds and its own Halo 4 '
                 'first-person animations for both species; the overheat stands in for the manual vent. '
                 'Balanced through the Plasma Pistol, its bolt by one and a half pistols.'),
    },

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_assault_carbine',
                       'donor_weapon': PRW + r'\plasma_rifle'},
}

# CLOSE-OUT RECORD (2026-12-05, DONE). Boots, every item confirmed by the user, CLASSIC:
#   boot 1 Outskirts ORIGINAL: pickup, FP + animations (Chief), firing + overheat, crosshair, battery / heat meters,
#     sounds, bolt + flash, world model, Marine trade (Marines fire it); fixed: the on-gun display (Halo 4's layers all
#     tint by heat -> base / wire on the PR gauge, colour by heat) and the HUD plate's rifle box
#   boot 2 The Arbiter BALANCED: display + HUD icon good, Arbiter FP good, Balanced passes, Armed Elite / Grunt fire,
#     drop, pickable, Elite / Grunt trade; fixed: the FP flashlight (pin_base: the re-solve turned `base` 27.5 deg)
#   boot 3 Sacred Icon BALANCED: Arbiter flashlight good, Armed Sentinel + Flood pass
#   boot 4 Outskirts BALANCED: Armed Jackal (shieldless, 35 locations) / Brute / Drone pass, Chief flashlight good
# Closing checks on the built Outskirts test map: port_refs_audit 0 problems; port_sound_refs every sound OWN (0 borrowed);
#   port_volume one own playback entry #110, headroom 3.15 dB; check 10 (the PR flash turned onto the bore at both muzzle
#   markers); world model (boot 1); port_glyphs --capture --game halo2 (U+E14A, eight fonts byte for byte, 4a61482);
#   resident in the built 03a (palette in all 13 kit resources). 4b re-run: the decisions above. 5b:
#   reports/h2_storm_rifle_5b.txt (Balanced 60 dps: Elite 2.40 s, Brute 7.13 s). Fire rule 10/s k 1.000.
# Not rebuilt into the 13 levels (the batched rebuild is the user's go).
