r"""Binary Rifle into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C6, "Step 14") -- the Halo 4 route's first SNIPER, alone
(started 2026-12-20). The route: the shared notes' c1_halo4_route.md, C2's RULES, C4's and C5's; this file copies
ports_h2/scattershot.py / lightrifle.py section by section, on Halo 2's SNIPER RIFLE (latch, a magazine, two zoom levels,
`use error when unzoomed`, `aim assists only when zoomed`) with the BEAM RIFLE's two-contrail projectile as the beam
(the Spartan Laser's route, A2).

STEP 4a (user 2026-12-20; h2_bi_ttk_4a.py, reports/h2_binary_rifle_4a.md): the SNIPER ratio (H2 Sniper x Binary / H4
Sniper); the one-hit kill left to the ratio; error Halo 4's own 4 deg unzoomed / 0 scoped in both.

THE TRIGGER (point 1, read 2026-12-20 with h2_trigger_barrels --h4): Halo 4's Binary Rifle is a plain `latch` on barrel 0
(secondary -1), as Halo 4's own Sniper -- NO barrel switch on zoom (C4's latch-zoom question answered: no). Halo 4's barrel
flags by NAME (Halo 1's 4b, ManagedBlam): bit 9 = 'don't clear fire bit after recovering' (both Halo 4 snipers; Halo 2's
sniper carries the same flag), NOT an error flag; Halo 4 scales its error by zoom through `iron sights modifiers` (spread
x0.1 zoomed) -- Halo 2's nearest is the Sniper's `use error when unzoomed` (4 / 0, the user's 4a). Donor: the SNIPER.

HALO 4 (h3_weapon_values --kit h4 + the export, 2026-12-20): ONE trigger latch, ONE barrel. 129 `sniper` a shot
(storm_forerunner_sniper_rifle_bullet, a `headshot` label, instantaneous acceleration 0.5, no detonation / aoe), 30/s
with a 1.0 s fire recovery (one shot a second); magazine 2 (6 / 8), reload 86 / 71 fr (empty / full); 2799 wu/s, range
500, no gravity; error 4 deg flat (x0.1 zoomed); zoom 2 levels (4x, 10x); aim from the MODE block: unzoomed none, zoomed
1 / 25, 1.6 / 25; melee strike_melee. The bullet OVERPENETRATES soft / tough organic, thin metal, thin shields, glass,
plants, liquid (Halo 1's reading).

THE HALO 4 SOURCE (`h4:` paths): ONE render model for world and first person, 19 nodes (b_gun root; spinners, flaps,
barrels, vents, scope, ammo, cover), regions `default` + `knight_arm`. Materials (h4_material_params): _metal =
srf_char_forerunner_andrew with NO shipped colour map (its _default_diff exists nowhere -- the Suppressor's case): the
diffuse = the control map's G x albedo 0.804, x3.5 (Halo 1's approved stand-in, byte-identical: h4_standin_diffuse
--tint 0.804 --gain 3.5); _metal_glow = srf_char_constant, si (1, 0.357, 0) x20, albedo (1, 0.129, 0), NO colour map:
a flat orange.
"""
import os as _os

BI = r'objects\weapons\rifle\binary_rifle'            # the port's folder (H2EK)
SW = r'objects\weapons\rifle\storm_forerunner_sniper_rifle'   # the source's (H4EK)
SR = r'objects\weapons\rifle\sniper_rifle'            # the weapon donor + yardstick: latch, magazine, two zooms
BRW = r'objects\weapons\rifle\beam_rifle'             # the beam: its projectile's two additive contrails (A2's route)
BRFX = r'effects\objects\weapons\rifle\beam_rifle'
BS = r'objects\weapons\pistol\boltshot'               # C3's orange hardlight impact chain (cloned, the port's own)
BSFX = r'effects\objects\weapons\pistol\boltshot'
SSFX = r'effects\objects\weapons\rifle\scattershot'   # C5's FP flash (local, one tick: its byte_edits baked)
FX = r'effects\objects\weapons\rifle\binary_rifle'    # the reserved effects folder
H4 = 'h4:'                                            # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_forerunner_sniper_rifle.render_model'
SFP = r'objects\characters\storm_fp\weapons\rifle\fp_forerunner_sniper_rifle\storm_fp_forerunner_sniper_rifle'
SBM = SW + r'\bitmaps\storm_forerunner_sniper_rifle_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
BI_JMS = H2EK + r'\data' + '\\' + BI + r'\render\binary_rifle.jms'     # the mesh the HUD art is drawn from
SRC = H2EK + r'\data' + '\\' + BI + r'\source' + '\\'                  # prepared PNGs
WP = BI + r'\binary_rifle.weapon'
PJ = BI + r'\projectiles\binary_rifle_beam.projectile'
DM = BI + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
# Forerunner hardlight orange-red (Halo 1's C6: the user's Halo 4 idle screenshot -- the top display 255 / 136 / 67, the
# side lights 255 / 101-132 / 63-80; the glow material's si (1, 0.357, 0))
ORANGE = (1.0, 0.45, 0.2)
# the glow map's colour (C5's recipe: a pale map, the shader's tint brings it back to ORANGE at rest; on a shot the
# `illumination` transition shows the map itself = the firing flare)
FLASH = (1.0, 0.902, 0.627)
# the render model's 19 nodes (b_gun root) -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'left_spinner_01', 'right_spinner_02', 'scope', 'right_spinner_01', 'left_flap_01', 'left_flap_03',
       'right_flap_01', 'upper_barrel', 'left_barrel_vent', 'ammo', 'right_flap_02', 'lower_barrel', 'spin',
       'left_spinner_02', 'right_barrel_vent', 'left_flap_02', 'right_flap_03', 'cover')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)
# the Dervish's left wrist offset (gun frame, wu: out, down) -- the SAW's / Storm Rifle's / Suppressor's / LightRifle's start
DERVISH_LEFT = (0.0, 0.01, -0.02)
# the Halo 4 FP skeleton less what Halo 2's masterchief arms lack (every storm_fp graph shares the rig)
DROP = (['pedestal', 'aim_pitch', 'aim_yaw'] +
        ['%s_%s' % (s, n) for s in 'lr' for n in
         ('shoulder_helper1', 'shoulder_helper2', 'shoulder_helper3', 'shoulder_helper4',
          'shoulder_fixup', 'upperarm_fixup', 'forearm_helper1', 'forearm_helper2',
          'forearm_helper3', 'forearm_helper4', 'forearm_fixup', 'elbow_fixup', 'elbow_armor',
          'hand_twist', 'wrist_fixup', 'grip', 'pinky0')] +
        ['r_hand_helper1', 'r_hand_helper2', 'r_hand_helper3', 'r_hand_helper4',
         'l_hand_marker_offset'])

# C3's orange hardlight impact chain, cloned from the Boltshot (C4 / C5 did the same): (boltshot name, port name). The
# beam projectile (the Beam Rifle's clone) names no per-response effects, so no slow_soft / slow_metal; its trail is the
# Beam Rifle's two contrails, not C3's streak
CHAIN = [('boltshot_bolt.material_effects', 'binary_rifle_beam.material_effects'),
         ('boltshot_impact.effect', 'binary_rifle_impact.effect'),
         ('boltshot_fizzle.effect', 'binary_rifle_fizzle.effect'),
         ('boltshot_fizzle.decal', 'binary_rifle_fizzle.decal'),
         ('boltshot_fizzle_glow.decal', 'binary_rifle_fizzle_glow.decal'),
         ('boltshot_impact_soft.effect', 'binary_rifle_impact_soft.effect'),
         ('boltshot_burn.decal', 'binary_rifle_burn.decal'),
         ('boltshot_burn_inner_glow.decal', 'binary_rifle_burn_inner_glow.decal'),
         ('boltshot_burn_outer_glow.decal', 'binary_rifle_burn_outer_glow.decal')]


def _b(name):
    return BSFX + '\\' + name.rsplit('.', 1)[0]


def _f(name):
    return FX + '\\' + name.rsplit('.', 1)[0]


PORT = {
    'order': 18,
    'wave': 'C6',
    'name': 'Binary Rifle',
    'source': 'Halo 4',
    'status': 'in progress',
    'source_tag': SW + r'\storm_forerunner_sniper_rifle',
    'reservations': {
        'message_prefix': 'bi2',
        'glyph': 0xE14F,
        'weapon_dir': BI,
        'effects_dir': FX,
        'fp_graph': r'weapons\rifle\fp_binary_rifle\fp_binary_rifle',
        'hud': r'ui\hud\binary_rifle',
        'hud_bitmap_prefix': 'binary_rifle_',
        'sound_dir': r'sound\weapons\binary_rifle_port',
    },
    'donor': {'weapon': SR + r'\sniper_rifle', 'message_prefix': 'sn',
              'why': ("Halo 2's SNIPER RIFLE (the yardstick too): latch, one magazine (4 -> 2), two zoom levels, 'use error "
                      "when unzoomed' + 'aim assists only when zoomed' (Halo 4's zoomed-only aim mode and the user's 4a "
                      "error), 3P rifle / sr; Halo 4's trigger is a plain latch on one barrel (point 1). The beam = the "
                      "BEAM RIFLE's projectile (two additive contrails, A2's Spartan Laser route) recoloured to Halo 4's "
                      "beam, its impact C3's orange hardlight chain, its damage the SNIPER bullet's (bullet_fast / "
                      "sniper, can cause headshots: the 4a groups)")},
    'yardstick': {
        'pick': 'Sniper Rifle',
        'reason': ("user, step 4a 2026-12-20 (reports/h2_binary_rifle_4a.md, h2_bi_ttk_4a.py): the SNIPER ratio "
                   "(H2 Sniper x Binary / H4 Sniper), Halo 1's pick. ORIGINAL = Halo 4's own; BALANCED = the ratio: "
                   "72.56 a shot (45 x 129/80), recovery 0.652 (0.5 x 1.0/0.767; fires every 20 ticks), magazine 2 "
                   "(6 / 10), reload x86/86. THE ONE-HIT KILL: kept the ratio (user) -- Elite minor 2 body / 1 head "
                   "on Legendary (one body shot needs 97.5); Original 129 keeps it. ERROR (user): Halo 4's own 4 deg "
                   "unzoomed, 0 scoped (H2 'use error when unzoomed') in both -- the ratio's 40 deg degenerates. "
                   "Beam Rifle ratio = the same damage (both stock pairs 45 / 80); Rocket ratio not taken"),
        'candidates': {
            'provisional': 'Sniper Rifle',
            'alternatives': ['Beam Rifle (H4 storm_beam_rifle; a heat weapon -- magazine ratios degenerate)', 'Rocket Launcher'],
            'direct': 'none',
            'peers': ['Sniper Rifle', 'Beam Rifle', 'Spartan Laser (port)'],
            'why': 'magazine 2, two zooms 4-10, one-hit kill (H1 pick)',
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, on its
    # OWN 19-node skeleton (b_gun root). Regions default + knight_arm both carry the gun. Markers: the muzzle primary_trigger
    # (copied as muzzle_flash), left_hand / left_hand_elite. No gun `flashlight` (C2 boot 3). C2 RULE: the FP
    # primary_trigger / muzzle_flash lifted from the start (0.01 forward, 0, 0.015 up); C5 RULE: calibrate the FP flash by
    # poke if it does not show at the muzzle
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': BI,
        'world': 'binary_rifle', 'fp': 'fp_binary_rifle',
        'materials': {'storm_forerunner_sniper_rifle_default_metal': 'binary_rifle_body',
                      'storm_forerunner_sniper_rifle_default_metal_glow': 'binary_rifle_glow'},
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015)),
                           'muzzle_flash': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['binary_rifle', r'binary_rifle\fp_binary_rifle'],
        'fine_weld': True,
        # C5 RULE (glow surfaces ride the body: z-fight) from the start; measured after step 1 (h2_decal_gap)
        'decal_lift': {'binary_rifle_glow': 0.06},
    },

    # step 2 -- kind 'h3' with prepared PNGs: THE BODY = Halo 1's approved stand-in (no colour map ships: the control
    # map's G x albedo 0.804 x3.5, A = the control's specular R = Halo 2's env mask), on the SMG's bare-metal shader (C2-C5);
    # Halo 4's SIGNED DXN normal map ('bump_snorm'). THE GLOW: Halo 4's srf_char_constant has no map -> a flat FLASH map
    # (bi_glow.png 32 x 32, 255 / 230 / 160) tinted back to ORANGE at rest by the shader (step 3), on the fuel rod's bloom
    # shader (C2-C5's)
    #   python h4_standin_diffuse.py h4:<SBM>storm_forerunner_sniper_rifle_default_control.bitmap <SRC>bi_body_base.png
    #          --tint 0.804 --gain 3.5            (byte-identical to HCEEK data\weapons\binary rifle\source\bi_metal_diffuse.png)
    'textures': {
        'kind': 'h3',
        'rel': BI + r'\bitmaps',
        'shaders_dir': BI + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(SRC + 'bi_body_base.png', 'binary_rifle', r'objects\weapons\rifle\smg\bitmaps\smg', 'color', (1024, 512)),
                    (H4 + SBM + 'storm_forerunner_sniper_rifle_default_normal.bitmap', 'binary_rifle_bump',
                     r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'bump_snorm', (1024, 512)),
                    (SRC + 'bi_glow.png', 'binary_rifle_glow', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     'color', (32, 32))],
        'shaders': [
            ('binary_rifle_body', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': BI + r'\bitmaps\binary_rifle_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': BI + r'\bitmaps\binary_rifle_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': BI + r'\bitmaps\binary_rifle'}),
            # (the base map FIRST: its old path is 60 characters, as both new paths are -- repointed later, the pooled
            # swap meets the other new 60-character records and refuses)
            ('binary_rifle_glow', r'objects\weapons\support_high\flak_cannon\shaders\flak_cannon_glowing', {
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon': BI + r'\bitmaps\binary_rifle_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_illum': BI + r'\bitmaps\binary_rifle_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_bump': BI + r'\bitmaps\binary_rifle_bump'}),
        ],
        'report_rows': [(BI + r'\bitmaps\binary_rifle_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },

    # step 3 -- h2_port_weapon.py: the SNIPER's weapon (latch, magazine, two zooms, its flags) and .model; the beam = the
    # BEAM RIFLE's projectile (two additive contrails: the inner core and the outer glow, A2's Spartan Laser route),
    # recoloured in step 4; its impact damage the SNIPER BULLET's clone (bullet_fast / sniper, can cause headshots); its
    # impact look C3's orange hardlight chain; the firing effect C5's Forerunner flash (local, one tick); the muzzle light
    # the sniper's own, recoloured
    'weapon': {
        'weapon': WP,
        'clones': ([(SR + r'\sniper_rifle.weapon', WP),
                    (SR + r'\sniper_rifle.model', BI + r'\binary_rifle.model'),
                    (BRW + r'\projectiles\beam_rifle_beam.projectile', PJ),
                    (SR + r'\damage_effects\sniper_rifle_bullet.damage_effect', DM + r'\binary_rifle_bullet.damage_effect'),
                    (SR + r'\damage_effects\sniper_rifle_trigger.damage_effect', DM + r'\binary_rifle_trigger.damage_effect'),
                    # the WEAPON's material effects: the sniper's tag is its BULLET's too (bullet impacts) -- the
                    # LightRifle's (drops only; C5's choice) instead
                    (r'effects\objects\weapons\rifle\light_rifle\light_rifle.material_effects', FX + r'\binary_rifle.material_effects'),
                    (r'effects\objects\weapons\rifle\sniper_rifle\sr_muzzle_flash.light', FX + r'\binary_rifle_muzzle_flash.light'),
                    (BRFX + r'\beam_rifle_inner.contrail', FX + r'\binary_rifle_beam_core.contrail'),
                    (BRFX + r'\beam_rifle_outer.contrail', FX + r'\binary_rifle_beam_glow.contrail'),
                    (SSFX + r'\scattershot_fire.effect', FX + r'\binary_rifle_fire.effect')]
                   + [(BSFX + '\\' + a, FX + '\\' + b) for a, b in CHAIN]),
        # THE FIRING FLARE (C5's recipe; Halo 1's C6 boot 1: 'more intense orange when firing'): the glow map is the FLASH
        # colour; the glow shader's self_illum_color slot (the fuel rod's) becomes a TRANSITION on the weapon's
        # `illumination` -- at rest FLASH x (1, 0.49, 0.32) = ORANGE, on a shot x1 = the flash, fading over the barrel's
        # illumination recovery (step 4). C4: textures RESEED the shaders -- re-run h2_port_weapon and h2_port_numbers
        'function_edits': [(BI + r'\shaders\binary_rifle_glow.shader',
                            '01200000ffffff000000000000000000ffffff000000803f0000803f',
                            '02200300527dffff0000000000000000ffffffff000000000000803f000000000000803f')],
        'string_id_fills': [(BI + r'\shaders\binary_rifle_glow.shader', 'input name', 'animation properties', 0, 0,
                             'illumination')],
        # GLASS OVERPENETRATES (Halo 4's Binary, Halo 2's sniper bullet): the Beam Rifle beam's brittle_glass row reads
        # impact (0) in a zero element -- no anchor for h2_port_numbers (every neighbour 0). The element is flags (2),
        # response (2), the old effect reference (16), the material name's string id (b300000d: index 0xb3, 13
        # characters = brittle_glass, unique in the tag) -> response 0 -> 2 (overpenetrate, the liquid rows' value);
        # tool's export must move that field only
        'byte_edits': [(PJ, '00000000656666652001370200000000ffffffffb300000d',
                        '00000200656666652001370200000000ffffffffb300000d', ('response',))],
        'wiring': [
            (WP, 'hlmt', SR + r'\sniper_rifle', BI + r'\binary_rifle', 'world model'),
            # (the sniper .model names mode / coll / jmad by ONE pooled path: nth 0 each; its 3P weapon graph `jmad` stays
            # Bungie's -- it animates the sniper's own nodes by name, none of which the port has; C5's shotgun case)
            (BI + r'\binary_rifle.model', 'mode', SR + r'\sniper_rifle', BI + r'\binary_rifle', 'the world render model',
             {'nth': 0}),
            (BI + r'\binary_rifle.model', 'coll', SR + r'\sniper_rifle', BI + r'\binary_rifle', 'the hull (step 5)', {'nth': 0}),
            (WP, 'mode', SR + r'\fp_sniper_rifle\fp_sniper_rifle', BI + r'\fp_binary_rifle\fp_binary_rifle',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', SR + r'\fp_sniper_rifle\fp_sniper_rifle', BI + r'\fp_binary_rifle\fp_binary_rifle',
             'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\rifle\fp_sniper_rifle\fp_sniper_rifle',
             r'objects\characters\masterchief\fp\weapons\rifle\fp_binary_rifle\fp_binary_rifle',
             "Master Chief FP graph: Halo 4's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\rifle\fp_sniper_rifle\fp_sniper_rifle',
             r'objects\characters\dervish\fp\weapons\rifle\fp_binary_rifle\fp_binary_rifle',
             "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'foot', MAT + r'\sniper_rifle', FX + r'\binary_rifle', 'material effects (the weapon)'),
            (WP, 'nhdt', r'ui\hud\sniper_rifle', r'ui\hud\binary_rifle', 'its own HUD (step 7)'),
            (WP, 'ligh', r'effects\objects\weapons\rifle\sniper_rifle\sr_muzzle_flash', FX + r'\binary_rifle_muzzle_flash',
             'the muzzle light'),
            (WP, 'proj', SR + r'\projectiles\sniper_bullet', PJ[:-len('.projectile')], 'the beam'),
            (WP, 'effe', r'effects\objects\weapons\rifle\sniper_rifle\fire_bullet', _f('binary_rifle_fire.effect'),
             "firing effect (C5's Forerunner flash: local, one tick)"),
            (WP, 'jpt!', SR + r'\damage_effects\sniper_rifle_trigger', DM + r'\binary_rifle_trigger', 'firing damage'),
            # the beam (the Beam Rifle's projectile)
            (PJ, 'jpt!', BRW + r'\damage_effects\beam_rifle_impact', DM + r'\binary_rifle_bullet',
             "impact damage (the sniper bullet's clone: bullet_fast / sniper, headshots)"),
            (PJ, 'foot', MAT + r'\beam_rifle', _f('binary_rifle_beam.material_effects'), 'impact material effects (C3 chain)'),
            (PJ, 'cont', BRFX + r'\beam_rifle_inner', _f('binary_rifle_beam_core.contrail'), 'the beam: its core'),
            (PJ, 'cont', BRFX + r'\beam_rifle_outer', _f('binary_rifle_beam_glow.contrail'), 'the beam: its glow'),
            # C3's chain inside itself (as C4 / C5)
            (_f('binary_rifle_beam.material_effects') + '.material_effects', 'effe', _b('boltshot_impact_soft.effect'),
             _f('binary_rifle_impact_soft.effect'), 'soft terrain (C3 boot 1)'),
            (_f('binary_rifle_impact.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('binary_rifle_burn.decal'), 'its scorch'),
            (_f('binary_rifle_impact_soft.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('binary_rifle_burn.decal'),
             'its scorch'),
            (_f('binary_rifle_fizzle.effect') + '.effect', 'deca', _b('boltshot_fizzle.decal'), _f('binary_rifle_fizzle.decal'),
             'the fizzle decal'),
            (_f('binary_rifle_fizzle.effect') + '.effect', 'deca', _b('boltshot_fizzle_glow.decal'),
             _f('binary_rifle_fizzle_glow.decal'), 'the fizzle glow decal'),
            (_f('binary_rifle_burn.decal') + '.decal', 'deca', _b('boltshot_burn_inner_glow.decal'),
             _f('binary_rifle_burn_inner_glow.decal'), 'the scorch chain: its inner glow'),
            (_f('binary_rifle_burn_inner_glow.decal') + '.decal', 'deca', _b('boltshot_burn_outer_glow.decal'),
             _f('binary_rifle_burn_outer_glow.decal'), 'the scorch chain: its outer glow'),
        ],
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response), smash_melee(_response)',
                    "every rifle's melee (Halo 4: strike_melee; the sniper's 3rd hit smash)"),
                   (r'objects\powerups\sniper_rifle_ammo\sniper_rifle_ammo', "the sniper's ammo pickup (its rounds)"),
                   (SR + r'\sniper_rifle.model_animation_graph', "the .model's 3P weapon graph (the sniper's nodes: animates none of the port's)")],
    },

    # step 4 -- h2_port_numbers.py: Halo 4's OWN numbers (the ORIGINAL; Balanced = the 4a ratios in the catalog).
    'numbers': {
        'numbers': [
            # THE TRIGGER: the sniper's latch kept (Halo 4's own, point 1). THE BARREL: Halo 4's recovery 1.0 paces it (the
            # sniper's rate 0 kept: a latch fires one shot a press, the recovery is the pace), soft 0.2; the cone Halo 4's
            # 4 deg flat on the single-wield copy (nth 1) with the sniper's `use error when unzoomed` (user 4a: exact
            # scoped; Halo 4's 0.4 zoomed has no Halo 2 field)
            (WP, 'fire recovery time', 'barrels', 0, 0, 1.0),
            (WP, 'soft recovery fraction', 'barrels', 0, 0, 0.2),
            (WP, 'error angle', 'barrels', 0, 1, [4.0, 4.0]),
            # THE MAGAZINE: Halo 4's 2 (6 / 8); reload time 0 = the FP animation drives it (the sniper's, the DMR's rule)
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 2),
            (WP, 'rounds reloaded', 'magazines', 0, 0, 2),
            (WP, 'rounds total initial', 'magazines', 0, 0, 6),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 8),
            # ZOOM: two levels, Halo 4's 4x / 10x; AIM from Halo 4's MODE block (C1's reading): unzoomed none (the sniper's
            # `aim assists only when zoomed` kept), zoomed 1 / 25 and 1.6 / 25
            (WP, 'magnification levels', '', 0, 0, 2),
            (WP, 'magnification range', '', 0, 0, [4.0, 10.0]),
            (WP, 'autoaim angle', '', 0, 0, 1.0),
            (WP, 'autoaim range', '', 0, 0, 25.0),
            (WP, 'magnetism angle', '', 0, 1, 1.6),
            (WP, 'magnetism range', '', 0, 1, 25.0),
            # the FP position lives in fp_anims model_offset (the DMR's rule): the weapon field 0
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # Halo 4's illumination recovery 0.1 (= the sniper's): the glow flare's fade (step 3) and the muzzle light
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.1),
            # C3's chain glow shader: C4 boot 1 from the start -- the fuel rod glow clone's GREEN emissive -> orange, power 8
            (BI + r'\shaders\binary_rifle_glow.shader', 'const color', 'parameters', 2, 0, list(ORANGE)),
            (BI + r'\shaders\binary_rifle_glow.shader', 'const value', 'parameters', 4, 0, 8.0),
            # THE BEAM (the Beam Rifle's projectile): Halo 4's 2799 wu/s flat to 500 wu, no gravity; air damage range inert.
            # (glass OVERPENETRATES, as Halo 4's and Halo 2's sniper bullet: a `byte_edits` row in step 3, a zero element)
            (PJ, 'initial velocity', '', 0, 0, 2799.0),
            (PJ, 'final velocity', '', 0, 0, 2799.0),
            (PJ, 'maximum range', '', 0, 0, 500.0),
            (PJ, 'air damage range', '', 0, 0, [0.0, 500.0]),
            # THE DAMAGE (the sniper bullet's clone: bullet_fast / sniper, can cause headshots): 129, no falloff,
            # instantaneous acceleration 0.5
            (DM + r'\binary_rifle_bullet.damage_effect', 'damage lower bound', '', 0, 0, 129.0),
            (DM + r'\binary_rifle_bullet.damage_effect', 'damage upper bound', '', 0, 0, [129.0, 129.0]),
            (DM + r'\binary_rifle_bullet.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.5),
            # THE BEAM'S LOOK (point 3; Halo 4: four aligned ribbons -- lance 0.25 s + glow 0.6 s; Halo 1's C6 recipe and
            # its BOOT 2 colour stops from the user's screenshot of a shot: a white-yellow core 255 / 255 / 221 -> 143, an
            # orange haze 255 / 175 / 83 -> 210 / 102 / 43). The Beam Rifle's two additive contrails (A2's route): the core
            # thin and short (Halo 1's 0.08, 0.2 - 0.25 s + 0.2 - 0.3 fade), the glow wide and longer (0.25, 0.4 - 0.6 s +
            # 0.3 - 0.4). argb
            (FX + r'\binary_rifle_beam_core.contrail', 'width', 'point states', 0, 0, 0.08),
            (FX + r'\binary_rifle_beam_core.contrail', 'duration', 'point states', 0, 0, [0.2, 0.25]),
            (FX + r'\binary_rifle_beam_core.contrail', 'transition duration', 'point states', 0, 0, [0.2, 0.3]),
            (FX + r'\binary_rifle_beam_core.contrail', 'color lower bound', 'point states', 0, 0, [1.0, 1.0, 1.0, 0.867]),
            (FX + r'\binary_rifle_beam_core.contrail', 'color upper bound', 'point states', 0, 0, [1.0, 1.0, 1.0, 0.561]),
            (FX + r'\binary_rifle_beam_glow.contrail', 'width', 'point states', 0, 0, 0.25),
            (FX + r'\binary_rifle_beam_glow.contrail', 'duration', 'point states', 0, 0, [0.4, 0.6]),
            (FX + r'\binary_rifle_beam_glow.contrail', 'transition duration', 'point states', 0, 0, [0.3, 0.4]),
            (FX + r'\binary_rifle_beam_glow.contrail', 'color lower bound', 'point states', 0, 0, [1.0, 1.0, 0.686, 0.325]),
            (FX + r'\binary_rifle_beam_glow.contrail', 'color upper bound', 'point states', 0, 0, [1.0, 0.824, 0.4, 0.169]),
        ],
        'skipped': [
            ("barrel rate (Halo 4's 30/s)", "the sniper's 0 kept: a latch fires one shot a press, the recovery is the pace"),
            ('reload time', 'the FP animation drives it: the tag field 0'),
            ("Halo 4's zoomed error x0.1 (iron sights modifiers)", "no Halo 2 field: `use error when unzoomed` (user 4a)"),
        ],
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (C1-C5's route): Halo 4's OWN FP animations (the Foundry dump
    # out\h4_fp\storm_fp_forerunner_sniper_rifle.json, Halo 1's C6: 24 animations), the arms RE-SOLVED onto Halo 2's
    # masterchief, the Dervish re-posed with the SAW's three rules from the start (the wrist offset keyed by the SOURCE
    # names: C5's lesson; here every name maps 1:1 but look); C2's pin_base. SEEDED FROM THE CARBINE (C4's graphs, rifle /
    # cb), NOT the sniper: the sniper's FP graphs carry FOUR sound slots, Halo 4 cues SIX sounds (ready, melee, two fidgets,
    # the two reloads); the Carbine's six (C4). Not reproduced: ready_initial, first_time_pickup, sprint / jump / land /
    # fall / acceleration_screens (no Halo 2 slot); the put_away and throw_grenade foley (no slot).
    # Halo 4: fire_1 var1 / var2 23 frames (the 1.0 s refire = 30: no restart mid-return), reload_empty 85 / reload_full
    # 70 (primary keyframe 42 both: the round counted there), melee 33, ready 20, posing 69 / 88
    'fp_anims': {
        # Halo 1's C6: Halo 4's own placement (offset 0) was 'good' at its boot 1 -- an observation to check on boot 1
        'model_offset': (0.0, 0.0, 0.0),
        'kind': 'h4',
        'pin_base': True,                     # C2 RULE
        'retarget': {
            'graph': H4 + SFP + '.model_animation_graph',
            'render_model': RM,
            'nodes': dict((n, 'frame ' + n) for n in GUN),
            'drop_nodes': tuple(DROP),
        },
        'chief_arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
        'weapon_nodes': list(GUN),
        'clear_verify': True,
        # (the targets of `end_into` first: idle)
        'map': [('first_person:idle', 'first_person:idle', {'loop': True}),
                ('first_person:posing:var1', 'first_person:posing:var1', {'loop': True}),
                ('first_person:posing:var2', 'first_person:posing:var2', {'loop': True}),
                ('first_person:ready', 'first_person:ready'),
                ('first_person:put_away', 'first_person:put_away'),
                ('first_person:fire_1:var1', 'first_person:fire_1:var1'),
                ('first_person:fire_1:var2', 'first_person:fire_1:var2'),
                ('first_person:reload_empty', 'first_person:reload_empty'),
                ('first_person:reload_full', 'first_person:reload_full'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_1'),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        # C2 RULE (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species alike -- melee 1.34 deg
        # (fingers 40), ready 0.39 deg / l_thumb 1.6, reload_full 1.38 deg / 1.1 cm (the `spin` node 104 deg off idle) ->
        # their last 8 frames eased onto idle f0 (fire 0.06 deg, reload_empty 0.29: no seam)
        'end_into': {a: ('first_person:idle', 0, 8) for a in (
            'first_person:melee_strike_1', 'first_person:ready', 'first_person:reload_full')},
        # Halo 4's FRAME events (its .frame_event_list) and one sound per Halo 4 cue at its frame (the SAW's rule); a
        # fidget's two cues folded into one sound (C4: `~<seconds>` in step 10): var1 a @0 + b @14, var2 a @4 + b @53
        'source_events': {'cues': {
            'first_person:ready': [('bi_ready', 0)],
            'first_person:melee_strike_1': [('bi_melee', 0)],
            'first_person:reload_empty': [('bi_reload_empty', 0)],
            'first_person:reload_full': [('bi_reload_full', 0)],
            'first_person:posing:var1': [('bi_pose1', 0)],
            'first_person:posing:var2': [('bi_pose2', 4)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\rifle\fp_binary_rifle',
                'seed': r'objects\characters\masterchief\fp\weapons\rifle\fp_covenant_carbine\fp_covenant_carbine'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\rifle\fp_binary_rifle',
                'seed': r'objects\characters\dervish\fp\weapons\rifle\fp_covenant_carbine\fp_covenant_carbine',
                # the SAW's three Dervish rules (H2_PORT_PLAN "SAW rework" 1-3), from the start
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var1', 'first_person:posing:var2']},
                # THE LEFT HAND (C5's lesson from the start, measured 2026-12-20 with h2_fp_hand_check): with the SAW-era
                # wrist offset DERVISH_LEFT the palm hung 1.85 units UNDER the gun (C5 boot 2b's 'off the gun'); at the
                # CHIEF'S own wrist (no offset) it meets the underside (gap -0.15; the Chief's -0.64). The digits inside
                # at idle are the Elite's l_pinky -- its SECOND THUMB at the palm's base (527-618 vertices over 5 frames,
                # C5's culprit) -> along the Chief's INDEX (C5's `finger_from`): idle 527 -> 137. The thumb next (221 inside
                # at idle vs the Chief's 10): `swing` at idle f0 -- 15 deg about the gun's UP axis is the sweep's best (93 ->
                # 58 vertices), C5's angle too -> `finger_turn` (the axis in the hand's frame)
                'finger_from': {'l_pinky': 'l_index'},
                'finger_turn': {'l_thumb': ((-0.0034, -0.9940, -0.1097), 15.0)}},
        },
        'weapon_dir': BI + r'\fp_binary_rifle',
    },

    # step 10 -- h2_port_sounds.py (filled in at step 10); the graph slots now: the Carbine seed's 6 references (both
    # species) onto the port's FP sounds
    'sounds': {
        'graph_sounds': (('carbine_posing1', 'bi_pose1'), ('carbine_posing2', 'bi_pose2'),
                         ('carbine_posing3', 'bi_melee'), ('melee_2nd_hit', 'bi_reload_full'),
                         ('ready', 'bi_ready'), ('reload_empty', 'bi_reload_empty')),
        'graph_sound_dir': r'sound\weapons\covenant_carbine' + '\\',
    },

    # step 5 -- the SNIPER's authored hull (tool extract-collision-data), scaled per axis to the port's render mesh, on the
    # port's own skeleton (nodes_from_render, the LightRifle's / Scattershot's)
    'collision': {
        'donor': SR + r'\sniper_rifle',
        'port': BI + r'\binary_rifle',
        'src': r'sniper_rifle\collision\sniper_rifle_collision.jms',
        'out': BI + r'\collision\binary_rifle.jms',
        'port_render_jms': BI + r'\render\binary_rifle.jms',
        'donor_render_jms': r'sniper_rifle\render\L5_sniper_rifle.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
    },
}


# ------------------------------------------------------------------------------------------------- the impact repoint
# C2-C5's trick: the beam's material effects (a clone of the Boltshot bolt's) name the Boltshot's impact and fizzle. Both
# old paths are one length, both new paths are one length: every record takes the new length and each pooled string is
# replaced by name; tool.exe proves the reference list, else the tag is put back.
#     python ports_h2\binary_rifle.py --repoint-impacts        (after h2_port_weapon; a re-run says 'already')
IMPACTS = [(BSFX + r'\boltshot_impact', FX + r'\binary_rifle_impact'),
           (BSFX + r'\boltshot_fizzle', FX + r'\binary_rifle_fizzle')]


def repoint_impacts():
    import struct
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_tagfield as tf
    import h2_tagref
    path = _os.path.join(h2_tagref.H2EK, 'tags', FX + r'\binary_rifle_beam.material_effects')
    before = h2_tagref.references(path)
    if not any(r == ('effe', old) for old, _new in IMPACTS for r in before):
        print('   binary_rifle_beam.material_effects   impacts already repointed')
        return
    olds = set(len(o) for o, _n in IMPACTS)
    news = set(len(n) for _o, n in IMPACTS)
    assert len(olds) == 1 and len(news) == 1, 'the trick needs one old and one new length'
    old_len, new_len = olds.pop(), news.pop()
    data = open(path, 'rb').read()
    recs = h2_tagref.records(data, old_len, 'effe')
    at = sorted((a, old, new) for old, new in IMPACTS for a in h2_tagref.pooled(data, old))
    want_count = sum(before.count(('effe', old)) for old, _n in IMPACTS)
    same = [p_ for c, p_ in before if c == 'effe' and len(p_) == old_len]
    if len(recs) != len(same) or len(at) != want_count:
        raise SystemExit('records %d (tool %d same-length), pooled strings %d, tool reports %d: not the expected '
                         'pool' % (len(recs), len(same), len(at), want_count))
    recs = [r for r, p_ in zip(recs, same) if p_ in dict(IMPACTS)]
    rows = tf.read_all(tf.export(path))
    out = bytearray(data)
    for rec in recs:
        struct.pack_into('<I', out, rec + 8, new_len)         # lengths first (h2_tagref's rule)
    for start, old, new in reversed(at):
        out[start:start + len(old)] = new.encode('latin-1')
    open(path, 'wb').write(bytes(out))
    after = h2_tagref.references(path)
    expect = [('effe', dict(IMPACTS)[p]) if (c == 'effe' and p in dict(IMPACTS)) else (c, p) for c, p in before]
    ok = after == expect and [r for r in tf.read_all(tf.export(path))] == rows
    if not ok:
        open(path, 'wb').write(data)
        raise SystemExit('tool.exe disagrees -- the material effects put back')
    print('   binary_rifle_beam.material_effects   %d impact / fizzle references repointed (tool-verified)' % len(at))


if __name__ == '__main__':
    import sys as _sys
    if '--repoint-impacts' in _sys.argv:
        repoint_impacts()
