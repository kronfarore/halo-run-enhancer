r"""Suppressor into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C2, "Step 10") -- the Halo 4 route's FIRST FOLLOWER,
alone (started 2026-12-08). The route: the shared notes' c1_halo4_route.md; this file copies ports_h2/storm_rifle.py
section by section, on the SAW's MAGAZINE shape (ports_h2/saw.py: a Halo 4 magazine automatic on Halo 2's SMG).

The port: Halo 4's model, textures, FP animations (the SAW's kind 'h4' arm re-solve, BOTH species), Wwise sounds,
CUI crosshair and numbers on a clone of Halo 2's SMG (spew, ONE magazine of 48, its ammo HUD), dual wield cleared,
the BATTLE RIFLE's .model / HUD / hull and the 3P label rifle / br (the SAW's: Elites hold it two-handed, not the
SMG's one-handed `smg` class). The shard: the PLASMA RIFLE bolt's clone (its streak contrail + light volume: a
visible bolt, the SMG bullet has none), Halo 4's plasma_fast.

THE HALO 4 SOURCE (`h4:` paths, h4_tags.py): one render model for world AND first person: 13 nodes (b_gun root at
the grip; three shells a side, chamber + cartridge, top_1 / top_2, two power cores), two meshes with data (mesh 0
1106 verts, metal; mesh 1 12793 verts, glow + metal), the shatter / mechanical / refractive skins EMPTY.

THE MATERIAL (Halo 1's C2 finding): H4EK's _default_metal names a colour map (storm_forerunner_smg_default_diff)
shipped NOWHERE; the SHIPPED default is H4EK's _shatter_metal (srf_char_forerunner_andrew): diffuse = the SHATTER
control map's G (control_map_spdfgl) x albedo tint 0.494, specular R -> h4_standin_diffuse.py (grey RGB, R as alpha =
Halo 2's env mask in the diffuse's alpha, the Storm Rifle's / Halo 1's rule). The glow (srf_char_blinn_selfillum):
the DEFAULT control map as its colour, si white x12, si colour by the object function `primary_firing` (its
function data is EMPTY in H4EK); Halo 4's screenshot colour yellow-orange (Halo 1's ORANGE).

HALO 4's NUMBERS (h3_weapon_values --kit h4): 6.25 plasma_fast x 15/s, magazine 48 (192 / 336), reload_empty 68 /
reload_full 59 frames, the shard 60 -> 15 wu/s over 0..2.5 wu (acceleration range) then 15, range 100, gravity 0,
error 0 / 0.5 -> 3 (bloom decay 0.6), aim (MODE block) 7.5 / 15, 10 / 20. No heat, no battery.
"""
import os as _os

SU = r'objects\weapons\rifle\suppressor'             # the port's folder (H2EK)
SW = r'objects\weapons\rifle\storm_forerunner_smg'   # the source's (H4EK)
SMG = r'objects\weapons\rifle\smg'                   # the donor = the yardstick (H2EK)
BR = r'objects\weapons\rifle\battle_rifle'           # the world .model / HUD / collision donor (the SAW's)
PRW = r'objects\weapons\rifle\plasma_rifle'          # the shard's donor (a visible bolt: contrail + light volume)
FX = r'effects\objects\weapons\rifle\suppressor'     # the reserved effects folder
PRFX = r'effects\objects\weapons\rifle\plasma_rifle'
SMGFX = r'effects\objects\weapons\rifle\smg'
H4 = 'h4:'                                           # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_forerunner_smg.render_model'
SFP = r'objects\characters\storm_fp\weapons\rifle\fp_forerunner_smg\storm_fp_forerunner_smg'
SBM = SW + r'\bitmaps\storm_forerunner_smg_default' + '\\'
SHATTER_CONTROL = SW + r'\bitmaps\storm_forerunner_smg_shatter\storm_forerunner_smg_shatter_control.bitmap'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
H3EK = r'F:\SteamLibrary\steamapps\common\H3EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
SU_JMS = H2EK + r'\data' + '\\' + SU + r'\render\suppressor.jms'   # the mesh the HUD art is drawn from
WP = SU + r'\suppressor.weapon'
PJ = SU + r'\projectiles\suppressor_shard.projectile'
DM = SU + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
# the diffuse stand-in (h4_standin_diffuse.py h4:<SHATTER_CONTROL> <this>, default tint 0.494): RGB = 0.494 x G, A = R
STANDIN = H2EK + r'\data' + '\\' + SU + r'\source\su_metal_diffuse.png'
# Forerunner hardlight yellow-orange (Halo 1's C2, from the user's Halo 4 screenshot: the strips' edges 214 / 161 / 29)
ORANGE = (1.0, 0.75, 0.13)
# Halo 4's 13 nodes -> the port's JMS names (`tool render` strips a leading b_: the names without it)
GUN = ('gun', 'r_shell_1', 'r_shell_2', 'r_shell_3', 'l_shell_1', 'l_shell_2', 'l_shell_3', 'chamber',
       'cartridge', 'top_1', 'top_2', 'r_power_core', 'l_power_core')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)

FIRE = 'play_forerunner_smg_player_fire_single'      # Halo 4's 'single shot fire for automatics': three layers
FOLEY = 'play_npc_storm_fp_forerunner_smg_foley_first_person_'
# the Dervish's left wrist offset (gun frame, wu: out, down) -- the SAW's / Storm Rifle's start, checked by counting
DERVISH_LEFT = (0.0, 0.01, -0.02)

# the Halo 4 FP skeleton less what Halo 2's 37-node masterchief arms lack (= Halo 1's): the Storm Rifle's DROP list
# (every storm_fp graph shares the rig; this graph's 93 nodes = the same 80 arm / camera nodes + 13 gun bones)
DROP = (['pedestal', 'aim_pitch', 'aim_yaw'] +
        ['%s_%s' % (s, n) for s in 'lr' for n in
         ('shoulder_helper1', 'shoulder_helper2', 'shoulder_helper3', 'shoulder_helper4',
          'shoulder_fixup', 'upperarm_fixup', 'forearm_helper1', 'forearm_helper2',
          'forearm_helper3', 'forearm_helper4', 'forearm_fixup', 'elbow_fixup', 'elbow_armor',
          'hand_twist', 'wrist_fixup', 'grip', 'pinky0')] +
        ['r_hand_helper1', 'r_hand_helper2', 'r_hand_helper3', 'r_hand_helper4',
         'l_hand_marker_offset'])

# the SMG seed graph's 17 sound references (both species, this order) -> the Suppressor's own (unused dual slots
# point at the ready)
SMG_GRAPH_SOUNDS = (('smg_melee1', 'su_melee1'), ('smg_ready', 'su_ready'), ('smg_reload', 'su_reload_empty'),
                    ('smg_reload_full', 'su_reload_full'), ('smg_dual_ready', 'su_melee2'),
                    ('smg_dual_reload_left', 'su_ready'), ('smg_dual_reload_right', 'su_ready'),
                    ('smg_dual_posing_0_l', 'su_pose1_a'), ('smg_dual_posing_0_r', 'su_pose1_b'),
                    ('smg_dual_posing_1_l', 'su_pose2_a'), ('smg_dual_posing_1_r', 'su_pose2_b'),
                    ('smg_dual_posing_2_l', 'su_pose2_c'), ('smg_dual_posing_2_r', 'su_ready'),
                    ('smg_dual_posing_3_l', 'su_ready'), ('smg_dual_posing_3_r', 'su_ready'),
                    ('smg_posing_var0', 'su_pose1_a'), ('smg_posing_var1', 'su_pose2_a'))

PORT = {
    'order': 14,
    'wave': 'C2',
    'name': 'Suppressor',
    'source': 'Halo 4',
    'status': 'done',
    'source_tag': SW + r'\storm_forerunner_smg',
    'reservations': {
        'message_prefix': 'su2',
        'glyph': 0xE14B,
        'weapon_dir': SU,
        'effects_dir': FX,
        'fp_graph': r'weapons\rifle\fp_suppressor\fp_suppressor',
        'hud': r'ui\hud\suppressor',
        'hud_bitmap_prefix': 'suppressor_',
        'sound_dir': r'sound\weapons\suppressor_port',
    },
    # the SAW's donor (the yardstick's own tag): spew, 1 magazine / 1 trigger / 1 barrel, ammo HUD; dual wield cleared
    'donor': {'weapon': SMG + r'\smg', 'message_prefix': 'smg',
              'why': "spew magazine 1/1/1 (48-round), the yardstick's own tag (the SAW's); dual wield cleared; the "
                     "BR's .model / HUD / hull and label rifle / br; the shard on the PR bolt's clone"},
    'yardstick': {
        'pick': 'SMG',
        'reason': "user 2026-12-08: the SMG via the SAW's chain (H4 AR > H3 AR, H3 SMG > H2 SMG) with the SAW's "
                  "re-check of the cone (Halo 4's x the chain's Error Angle Max ratio 1.25: 0 / 0.625 -> 3.75); the "
                  "SPEED Halo 4's OWN (60 -> 15 over 0..2.5 wu, then 15; the sibling's 16 -> 4 is degenerate for a "
                  "hardlight shard against Halo 4's near-hitscan AR -- user's second answer, Halo 1's call too); "
                  "Halo 4's damage group plasma_fast KEPT (Brute flesh x1: Brute 2.8 s). reports/h2_suppressor_4a.md",
        # balance_Suppressor_Halo4_to_Halo2.json (balance_port.py Suppressor "Halo 4" "Halo 2" --hop "Assault
        # Rifle:Halo 4>Halo 3" --hop "SMG:Halo 3>Halo 2"); h2_su_ttk_4a.py
        'balanced': {'damage': 5.938, 'rate': 15.0, 'magazine': 48, 'initial': 115.2, 'maximum': 452.6,
                     'reload_mult': 58.0 / 68.0, 'velocity': (60.0, 15.0), 'range': 40.0,
                     'error': (0.0, 0.625, 3.75), 'autoaim': (9.0, 14.0625), 'magnetism': (10.0, 25.0),
                     'firing_noise': 2},
        'candidates': {
            'provisional': 'SMG',
            'alternatives': ['Needler', 'Sentinel Beam'],
            'direct': 'none (H4 has no SMG)',
            'peers': ['SMG', 'Plasma Rifle', 'Needler', 'SAW (port)'],
            'why': "magazine 48 auto 15/s, decelerating hardlight projectile -- the Forerunner SMG; the SAW's two-hop is the precedent (H1 pick AR has no H2 counterpart)",
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person,
    # on its OWN 13-node skeleton (Halo 4's own FP animations drive it). Markers onto the SMG / BR names: the MUZZLE
    # (primary_trigger_muzzle, 0.257; Halo 4 spawns the shard at primary_trigger 0.187, inside the barrel) ->
    # `primary_trigger` (Halo 1's: one marker at the muzzle), copied as the BR's `muzzle_flash`; the grip
    # (right_hand, the origin) -> `flashlight` (the Arbiter-flashlight rule); left_hand / left_hand_elite. The
    # empty skins (shatter, mechanical, refractive) and the fx_* plates dropped
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': SU,
        'world': 'suppressor', 'fp': 'fp_suppressor',
        'materials': {'storm_forerunner_smg_default_metal': 'suppressor_metal',
                      'storm_forerunner_smg_default_glow': 'suppressor_glow',
                      'storm_forerunner_smg_shatter_metal': None,
                      'storm_forerunner_smg_mechanical_metal': None,
                      'storm_forerunner_smg_didact_supressor': None},
        'world_permutation': 'base', 'world_region': 'gun',       # the BR .model's variants (the SAW's)
        'node_names': NODES_JMS,
        # BOOT 3 (user: 'the Arbiter's flashlight is not centred -- check the previous fixes'): pin_base held (0 deg, both
        # species), so the Flamethrower's SECOND fix (2026-11-04): no gun `flashlight` marker -- the light hangs on the
        # arms' pinned `base`, the same spot for every weapon (the kit gives the Arbiter's FP arms that marker,
        # h2_arbiter_flashlight.py; the engine takes it from a first-person model that has one). Boots 1-3 mapped
        # Halo 4's right_hand (the grip) to `flashlight` (the 'Arbiter-flashlight rule' of B3-C1)
        'markers': {'primary_trigger_muzzle': 'primary_trigger',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        # BOOT 1 (user: the flash 'is not on the muzzle' -- 'too low'): the FP marker sits dead centre on the barrel
        # front (h2_fp_marker_pose: 0.12 cm), the game draws 0.03 wu below it -- the Focus Rifle's liquid arc (B7 rule
        # 2) and Halo 1's Suppressor flash (3 units up) measured the same. Both FP markers lifted 0.03 (world untouched)
        # BOOT 2 (user: 'too far up now -- halfway down and slightly away from the camera'): up 0.015, forward 0.01
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015)),
                           'muzzle_flash': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['suppressor', r'suppressor\fp_suppressor'],
        'fine_weld': True,                    # the DMR's boot 1: tool's 1/512 weld drops small triangles
    },

    # step 2 -- kind 'h3' with `h4:` bitmaps. METAL: the stand-in diffuse (h4_standin_diffuse.py on the SHATTER
    # control: Halo 4's shipped material; grey 0.494 x G, specular R in alpha = Halo 2's env mask) + Halo 4's SIGNED
    # DXN normal map ('bump_snorm') on the SMG's main shader (the SAW drew its gun on the turret's). GLOW: the DEFAULT
    # control map tinted Halo 4's hardlight orange on the additive plasma illum (the Storm Rifle's)
    'textures': {
        'kind': 'h3',
        'rel': SU + r'\bitmaps',
        'shaders_dir': SU + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(STANDIN, 'suppressor', SMG + r'\bitmaps\smg', 'color', (1024, 512)),
                    (H4 + SBM + 'storm_forerunner_smg_default_normal.bitmap', 'suppressor_bump',
                     SMG + r'\bitmaps\smg_bump', 'bump_snorm', (1024, 512)),
                    (H4 + SBM + 'storm_forerunner_smg_default_control.bitmap', 'suppressor_glow',
                     r'objects\weapons\rifle\shotgun\bitmaps\illum_sights', ('tint', ORANGE, 0), (1024, 512))],
        # METAL on the SMG's bare metal (tex_bump_env: the base map's alpha masks the monochrome gunmetal
        # reflection -- Halo 4's specular R there). GLOW: boot 1 on the plasma cannon's additive illum (the Storm
        # Rifle's) -- user: 'pretty good, enhance the light effects if H2 supports it'. Halo 2 HAS bloom: the
        # opaque\tex_bump_illum_bloom template (self-illum map + a BLOOM map), on Bungie's own weapon glow = the fuel
        # rod gun's flak_cannon_glowing (Halo 1's halo cards were a no-bloom workaround: not needed here)
        'shaders': [
            ('suppressor_metal', SMG + r'\shaders\smg_bare_metal', {
                SMG + r'\bitmaps\smg_bump_active_camo': SU + r'\bitmaps\suppressor_bump',
                SMG + r'\bitmaps\smg_bump': SU + r'\bitmaps\suppressor_bump',
                SMG + r'\bitmaps\smg': SU + r'\bitmaps\suppressor'}),
            ('suppressor_glow', r'objects\weapons\support_high\flak_cannon\shaders\flak_cannon_glowing', {
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_illum': SU + r'\bitmaps\suppressor_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_bump': SU + r'\bitmaps\suppressor_bump',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon': SU + r'\bitmaps\suppressor'}),
        ],
        'report_rows': [(SU + r'\bitmaps\suppressor_bump', 'the port'), (SMG + r'\bitmaps\smg_bump', 'Bungie SMG')],
    },

    # step 3 -- h2_port_weapon.py: the H2 SMG's weapon (spew, one 48 magazine, its trigger damage, firing effect,
    # muzzle light, material effects), the BATTLE RIFLE's .model (the SAW's), and the SHARD = the PLASMA RIFLE
    # bolt's clone with its own damage effect, material effects and the streak (contrail + light volume: Halo 4's
    # shard is a visible glowing bolt; the SMG bullet draws nothing). HUD: the BR's clone (step 7, h2_port_meter)
    'weapon': {
        'weapon': WP,
        'clones': [(SMG + r'\smg.weapon', WP),
                   (BR + r'\battle_rifle.model', SU + r'\suppressor.model'),
                   (PRW + r'\projectiles\plasma_rifle_bolt.projectile', PJ),
                   (PRW + r'\damage_effects\plasma_rifle_bolt.damage_effect', DM + r'\suppressor_shard.damage_effect'),
                   (SMG + r'\damage_effects\smg_trigger.damage_effect', DM + r'\suppressor_trigger.damage_effect'),
                   (SMGFX + r'\fire_bullet.effect', FX + r'\suppressor_fire.effect'),
                   (SMGFX + r'\smg_muzzle_flash.light', FX + r'\suppressor_muzzle_flash.light'),
                   (MAT + r'\smg.material_effects', FX + r'\suppressor.material_effects'),
                   (MAT + r'\plasma_rifle.material_effects', FX + r'\suppressor_shard.material_effects'),
                   (PRFX + r'\plasma_streak.contrail', FX + r'\suppressor_streak.contrail'),
                   (PRFX + r'\plasma_streak.light_volume', FX + r'\suppressor_streak.light_volume'),
                   # BOOT 2 (user: 'only the impact effect is left plasma blue'): the PR bolt's impact (48 materials) and
                   # fizzle (5), with the fizzle's two coloured decals, as the shard's own (recoloured below). The
                   # per-material impact_plasma_medium\* are grey dust / warm sparks and the plasma_burn scorch is
                   # white-tinted: Bungie's, kept
                   (r'effects\impact\plasma_fast\plasma_rifle\impact.effect', FX + r'\suppressor_impact.effect'),
                   (r'effects\impact\plasma_fast\plasma_rifle\fizzle.effect', FX + r'\suppressor_fizzle.effect'),
                   (r'effects\decals\bullet_holes\plasma_blue_fizzle.decal', FX + r'\suppressor_fizzle.decal'),
                   (r'effects\decals\bullet_holes\plasma_green_outer_glow_large.decal', FX + r'\suppressor_fizzle_glow.decal'),
                   # REWORK 2026-12-15 (the Boltshot's C3 finding, on the same chain: C2's boots were on Sacred Icon's metal):
                   # the material effects' SOFT TERRAIN impact is Bungie's green-cyan impact_plasma_medium one (+ the green
                   # burn), the projectile's response slots name Bungie's cyan plasma_slow soft_terrain / hard_metal_thick
                   # (default material, liquids, the glass / metal fizzles), and the impact's plasma_burn scorch chains into a
                   # CYAN inner glow map and a cyan additive outer glow -- each the port's own copy, recoloured (C3's recipe)
                   (r'effects\impact\impact_plasma_medium\soft_terrain.effect', FX + r'\suppressor_impact_soft.effect'),
                   (r'effects\decals\bullet_holes\plasma_burn.decal', FX + r'\suppressor_burn.decal'),
                   (r'effects\impact\plasma_slow\soft_terrain.effect', FX + r'\suppressor_slow_soft.effect'),
                   (r'effects\impact\plasma_slow\hard_metal_thick.effect', FX + r'\suppressor_slow_metal.effect'),
                   (r'effects\decals\bullet_holes\plasma_burn_inner_glow.decal', FX + r'\suppressor_burn_inner_glow.decal'),
                   (r'effects\decals\bullet_holes\plasma_burn_outer_glow.decal', FX + r'\suppressor_burn_outer_glow.decal')],
        # THE 3P LABEL: the BATTLE RIFLE's (`rifle` / `br`, the SAW's / AR's) -- every character's 3P graph holds the
        # two-handed BR; the SMG's `smg` is one-handed in the Elite's (the Storm Rifle's Armed rule 6)
        'string_ids': {'rifle': 'rifle', 'smg': 'br'},
        'string_ids_done': ('weapon name', 'br'),
        # step 4a (user): the shard is Halo 4's plasma_fast -- Halo 2 has that group (the Storm Rifle's rename)
        'string_id_renames': [(DM + r'\suppressor_shard.damage_effect', {'plasma_slow': 'plasma_fast'})],
        # BOOT 1 (user: 'the projectiles are plasma projectiles -- orange shards?'; 'the muzzle flash should be
        # adjusted'): Halo 4's hardlight ORANGE (its firing light 239 / 110 / 12, the strips' 214 / 161 / 29) on the
        # colour functions (byte 1 flags 0x10 / 0x20: colour A at +4, colour B at +16, B G R): the PR streak's light
        # volume (79,148,232 -> 118,198,245 blue) and the SMG flash's sprite tints (white / grey -> white) -- the
        # third-person smoke (system 2) left grey. The contrail's own point-state colours are plain fields (numbers)
        'byte_edits': [
            (FX + r'\suppressor_streak.light_volume', '05210000e8944f000000000000000000f5c67600',
             '052100000f6ee600000000000000000050c8ff00'),
            (FX + r'\suppressor_fire.effect', '01100000ffffffff0000803f00000000ffffffff0000803f0000803f',
             '0110000028aaffff0000803f0000000028aaffff0000803f0000803f'),
            (FX + r'\suppressor_fire.effect', '01200000c1c6c6000000803f00000000ffffffff0000803f0000803f',
             '012000001f83c4000000803f0000000028aaffff0000803f0000803f')] + [
            # BOOT 2: the impact's cyan (128,255,255 -> 0,255,255) and the fizzle's light blues / green -> Halo 4's orange
            # (A bright 255,200,80 / 255,170,60; B deep 255,120,20); the white smoke left. Runs of type 0 are STORED 20
            # bytes long (tool's export pads them to 28: the Concussion Rifle's trap) -- matched at the stored length
            (FX + r'\suppressor_impact.effect', '00200000ffff80000000803f00000000ffff0000',
             '0020000050c8ff000000803f000000001478ff00'),
            (FX + r'\suppressor_fizzle.effect', '01200800efcd56000000803f00000000e98c69000000803f0000803f',
             '0120080050c8ff000000803f000000001478ff000000803f0000803f'),
            (FX + r'\suppressor_fizzle.effect', '00200000ec8d79000000803f00000000f3c27200',
             '002000003caaff000000803f000000001478ff00'),
            (FX + r'\suppressor_fizzle.effect', '00200000e8937d000000803f00000000ecbb7900',
             '002000003caaff000000803f0000000050c8ff00'),
            (FX + r'\suppressor_fizzle.effect', '0020000080ff80000000803f0000000080ff0000',
             '0020000050c8ff000000803f000000001478ff00'),
            (FX + r'\suppressor_fizzle.effect', '0020000071ff86d90000803f0000000077ff85cc',
             '002000003caaffd90000803f000000001478ffcc'),
            # REWORK 2026-12-15 (C3's edits): the soft-terrain flash's green-cyan (157,255,189 -> 91,255,96) and the
            # plasma_slow copies' cyan / light cyan -> the impact's orange (their grey dust / smoke left)
            (FX + r'\suppressor_impact_soft.effect', '00200000bdff9d000000803f0000000060ff5b00',
             '0020000050c8ff000000803f000000001478ff00'),
            (FX + r'\suppressor_slow_soft.effect', '00200000ffff80000000803f00000000ffff0000',
             '0020000050c8ff000000803f000000001478ff00'),
            (FX + r'\suppressor_slow_metal.effect', '00200000ffff80000000803f00000000ffff0000',
             '0020000050c8ff000000803f000000001478ff00'),
            (FX + r'\suppressor_slow_metal.effect', '01210000ffeb8c000000803f00000000ffff9d00',
             '0121000050c8ff000000803f000000003caaff00')],
        'wiring': [
            (WP, 'hlmt', SMG + r'\smg', SU + r'\suppressor', 'world model'),
            (SU + r'\suppressor.model', 'mode', BR + r'\battle_rifle', SU + r'\suppressor',
             'the world render model (it and the collision pool ONE path)', {'nth': 0}),
            (SU + r'\suppressor.model', 'coll', BR + r'\battle_rifle', SU + r'\suppressor', 'the hull (step 5)'),
            (WP, 'mode', SMG + r'\fp_smg\fp_smg', SU + r'\fp_suppressor\fp_suppressor',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', SMG + r'\fp_smg\fp_smg', SU + r'\fp_suppressor\fp_suppressor',
             'first person model, Dervish (one Halo 4 FP model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\rifle\fp_smg\fp_smg',
             r'objects\characters\masterchief\fp\weapons\rifle\fp_suppressor\fp_suppressor',
             "Master Chief FP graph: Halo 4's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\rifle\fp_smg\fp_smg',
             r'objects\characters\dervish\fp\weapons\rifle\fp_suppressor\fp_suppressor',
             "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'proj', SMG + r'\projectiles\smg_bullet', SU + r'\projectiles\suppressor_shard', 'the shard'),
            (WP, 'jpt!', SMG + r'\damage_effects\smg_trigger', DM + r'\suppressor_trigger', 'firing damage'),
            (WP, 'effe', SMGFX + r'\fire_bullet', FX + r'\suppressor_fire', 'firing effect'),
            (WP, 'ligh', SMGFX + r'\smg_muzzle_flash', FX + r'\suppressor_muzzle_flash', 'muzzle flash light'),
            (WP, 'foot', MAT + r'\smg', FX + r'\suppressor', 'material effects (the weapon)'),
            # the HUD is the BR's clone (step 7: single, two-handed; the SMG's is dual-wield shaped)
            (WP, 'nhdt', r'ui\hud\smg', r'ui\hud\suppressor', 'its own HUD (step 7)'),
            (PJ, 'jpt!', PRW + r'\damage_effects\plasma_rifle_bolt', DM + r'\suppressor_shard', 'impact damage'),
            (PJ, 'foot', MAT + r'\plasma_rifle', FX + r'\suppressor_shard', 'impact material effects (the shard)'),
            # the trail and the light volume pool ONE path (two classes): each by nth (B3's)
            (PJ, 'cont', PRFX + r'\plasma_streak', FX + r'\suppressor_streak', 'the trail', {'nth': 0}),
            (PJ, 'MGS2', PRFX + r'\plasma_streak', FX + r'\suppressor_streak', 'the light volume', {'nth': 0}),
            # boot 2: the fizzle's decals. The shard's own impact / fizzle in its material effects is the config's own
            # step (the two 46-character paths pool together): `python ports_h2\suppressor.py --repoint-impacts`

            (FX + r'\suppressor_fizzle.effect', 'deca', r'effects\decals\bullet_holes\plasma_blue_fizzle',
             FX + r'\suppressor_fizzle', 'the fizzle decal'),
            (FX + r'\suppressor_fizzle.effect', 'deca', r'effects\decals\bullet_holes\plasma_green_outer_glow_large',
             FX + r'\suppressor_fizzle_glow', 'the fizzle glow decal'),
            # REWORK 2026-12-15 (C3's chain): the soft-terrain impact (one reference in the material effects) and every
            # scorch -> the port's own; the response slots (7 references) -> the orange plasma_slow copies; the fizzle's
            # plasma TWIRL is particle_additive (no tint: its own blue bitmap) -> the tintable generic flash; the burn's
            # inner glow map CYAN (98/140/150, h2_bitmap_colors) -> Bungie's red Brute twin (146/100/105), tinted orange
            (FX + r'\suppressor_shard.material_effects', 'effe', r'effects\impact\impact_plasma_medium\soft_terrain',
             FX + r'\suppressor_impact_soft', "soft terrain: Bungie's green plasma flash -> the port's orange"),
            (FX + r'\suppressor_impact_soft.effect', 'deca', r'effects\decals\bullet_holes\plasma_green_burn_large',
             FX + r'\suppressor_burn', "the soft impact's scorch: the port's own, not the green burn"),
            (FX + r'\suppressor_impact.effect', 'deca', r'effects\decals\bullet_holes\plasma_burn',
             FX + r'\suppressor_burn', "the orange impact's scorch"),
            (PJ, 'effe', r'effects\impact\plasma_slow\soft_terrain', FX + r'\suppressor_slow_soft',
             'response slots: default_material / liquids', {'every': True}),
            (PJ, 'effe', r'effects\impact\plasma_slow\hard_metal_thick', FX + r'\suppressor_slow_metal',
             'response slots: the fizzles (metal thick / solid, flood, glass)', {'every': True}),
            (FX + r'\suppressor_slow_soft.effect', 'deca', r'effects\decals\bullet_holes\plasma_burn',
             FX + r'\suppressor_burn', 'its scorch'),
            (FX + r'\suppressor_slow_metal.effect', 'deca', r'effects\decals\bullet_holes\plasma_burn',
             FX + r'\suppressor_burn', 'its scorch'),
            (FX + r'\suppressor_fizzle.effect', 'prt3', r'effects\generic\energy\plasma_twirl',
             r'effects\generic\energy\flash_c_generic_med', 'the untintable blue twirl -> a tinted flash'),
            (FX + r'\suppressor_burn.decal', 'deca', r'effects\decals\bullet_holes\plasma_burn_inner_glow',
             FX + r'\suppressor_burn_inner_glow', 'the scorch chain: its inner glow'),
            (FX + r'\suppressor_burn_inner_glow.decal', 'deca', r'effects\decals\bullet_holes\plasma_burn_outer_glow',
             FX + r'\suppressor_burn_outer_glow', 'the scorch chain: its outer glow (the cyan one)'),
            (FX + r'\suppressor_burn_inner_glow.decal', 'bitm', r'effects\decals\bullet_holes\bitmaps\plasma_burn_inner_glow',
             r'effects\decals\bullet_holes\bitmaps\plasma_burn_inner_glow_brute', "the inner glow's map: the red Brute twin"),
        ],
        'shared': [(r'objects\weapons\damage_effects\*_melee', 'shared by every Halo 2 weapon (Halo 4 names strike_melee too)'),
                   (r'objects\powerups\smg_ammo\smg_ammo', "the SMG's ammo pickup item (unused in campaign)"),
                   (r'objects\weapons\rifle\smg\damage_effects\smg_empty', "the SMG's empty-click damage effect"),
                   # (REWORK 2026-12-15: the shard's plasma_slow detonation effects are the port's own copies now)
                   ],
    },

    # step 4 -- h2_port_numbers.py: HALO 4's OWN values (DEFAULT = Original, boot 1); the balanced rows are the
    # catalog's. h3_weapon_values.py --kit h4 rifle\storm_forerunner_smg\storm_forerunner_smg
    'numbers': {
        'numbers': [
            # flags'': the SMG's minus 'can be dual wielded' (0x400000); 'loop fp firing animation' kept (the SAW's)
            (WP, 'flags', '', 0, 2, 131072),
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 48),
            (WP, 'rounds reloaded', 'magazines', 0, 0, 48),
            (WP, 'rounds total initial', 'magazines', 0, 0, 192),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 336),
            # 15/s flat (the reset rule fires 15/s: a shot every 2 ticks); the SMG's 1.0 / 0.2 rate ramp off
            (WP, 'rounds per second', 'barrels', 0, 0, [15.0, 15.0]),
            (WP, 'acceleration time', 'barrels', 0, 0, 0.0),
            (WP, 'deceleration time', 'barrels', 0, 0, 0.0),
            # the live cone (nth 1, the AR's 4b lesson: nth 2 is the DUAL ramp): Halo 4's 0 / 0.5 -> 3, bloom decay 0.6
            (WP, 'minimum error', 'barrels', 0, 1, 0.0),
            (WP, 'error angle', 'barrels', 0, 1, [0.5, 3.0]),
            (WP, 'deceleration time', 'barrels', 0, 1, 0.6),
            # aim: Halo 4's MODE block (Halo 1's reading, C1's)
            (WP, 'autoaim angle', '', 0, 0, 7.5),
            (WP, 'autoaim range', '', 0, 0, 15.0),
            (WP, 'magnetism angle', '', 0, 1, 10.0),
            (WP, 'magnetism range', '', 0, 1, 20.0),
            # THE SHARD: 60 -> 15 wu/s over its first 2.5 wu (Halo 2 has the acceleration range natively, B5), then
            # 15 to its 100 wu range; no gravity (the PR bolt's)
            (PJ, 'initial velocity', '', 0, 0, 60.0),
            (PJ, 'final velocity', '', 0, 0, 15.0),
            # the PR bolt's acceleration range reads 0,0 (a zero run): placed by its neighbour, final velocity + 12
            # bytes (measured on the Concussion Rifle's bolt: 0x284 -> 0x290)
            (PJ, 'acceleration range', '', 0, 0, [0.0, 2.5], {'anchor': ('final velocity', 12)}),
            (PJ, 'maximum range', '', 0, 0, 100.0),
            (PJ, 'air gravity scale', '', 0, 0, 0.0),
            # 6.25 plasma_fast (the group: `weapon` string_id_renames), instantaneous acceleration 0.125; Halo 4's lower
            # bound 0 is its no-falloff shard (flag unset): one value (the SAW's / Storm Rifle's lower = upper)
            (DM + r'\suppressor_shard.damage_effect', 'damage lower bound', '', 0, 0, 6.25),
            (DM + r'\suppressor_shard.damage_effect', 'damage upper bound', '', 0, 0, [6.25, 6.25]),
            (DM + r'\suppressor_shard.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.125),
            # the FP position lives in fp_anims model_offset (the DMR's rule): the weapon field 0
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # BOOT 1 (user: 'the projectiles are plasma projectiles'): the SMG's barrel first person offset 0, 0, 0 started
            # every FP shard AT THE CAMERA -> the posed FP muzzle (h2_fp_marker_pose: view 0.332 / -0.026 / -0.063,
            # forward / left / up; the Focus Rifle's rule). The shard is a world object: the true muzzle, not the lift
            # the clone's 0, 0, 0 is a zero run: placed by its neighbour, illumination recovery time - 52 bytes (measured on
            # the Focus Rifle's barrel: 0xC08 -> +52)
            (WP, 'first person offset', 'barrels', 0, 0, [0.332, -0.026, -0.063],
             {'anchor': ('illumination recovery time', -52)}),
            # the shard's streak (the PR's contrail, point states 0 / 1: cyan 0.36 / 0.83 / 0.93) -> Halo 4's orange,
            # each state's alpha kept (0.5 head, 0.1 tail)
            (FX + r'\suppressor_streak.contrail', 'color lower bound', 'point states', 0, 0, [0.5, 1.0, 0.75, 0.13]),
            (FX + r'\suppressor_streak.contrail', 'color upper bound', 'point states', 0, 0, [0.5, 1.0, 0.75, 0.13]),
            (FX + r'\suppressor_streak.contrail', 'color lower bound', 'point states', 1, 0, [0.1, 1.0, 0.45, 0.05]),
            (FX + r'\suppressor_streak.contrail', 'color upper bound', 'point states', 1, 0, [0.1, 1.0, 0.45, 0.05]),
            # the GLOW's bloom shader (textures: the fuel rod's flak_cannon_glowing, reseeded every textures run -- so this
            # row after it): its emissive colour is the fuel rod's green 0.25 / 1 / 0.25 -> Halo 4's hardlight orange
            (SU + r'\shaders\suppressor_glow.shader', 'const color', 'parameters', 2, 0, [1.0, 0.75, 0.13]),
            # BOOT 2 (user: 'slightly more glow, ramp it up if possible'): the fuel rod's bloom 1 -> 2, emissive power 5 -> 10
            (SU + r'\shaders\suppressor_glow.shader', 'const value', 'parameters', 8, 0, 2.0),
            (SU + r'\shaders\suppressor_glow.shader', 'const value', 'parameters', 4, 0, 10.0),
            # boot 2: the fizzle's decals (clones of Bungie's blue fizzle / green glow) -> Halo 4's orange
            (FX + r'\suppressor_fizzle.decal', 'color lower bounds', '', 0, 0, [1.0, 0.6, 0.15]),
            (FX + r'\suppressor_fizzle.decal', 'color upper bounds', '', 0, 0, [1.0, 0.6, 0.15]),
            (FX + r'\suppressor_fizzle_glow.decal', 'color lower bounds', '', 0, 0, [1.0, 0.55, 0.1]),
            (FX + r'\suppressor_fizzle_glow.decal', 'color upper bounds', '', 0, 0, [1.0, 0.5, 0.08]),
            # REWORK 2026-12-15 (C3's values, 'red and fitting' on the Boltshot): the scorch a warm white (its map is
            # grey), the inner glow orange on the red Brute map, the outer glow (cyan ADD) C2's fizzle-glow orange
            (FX + r'\suppressor_burn.decal', 'color lower bounds', '', 0, 0, [1.0, 0.75, 0.55]),
            (FX + r'\suppressor_burn.decal', 'color upper bounds', '', 0, 0, [1.0, 0.75, 0.55]),
            (FX + r'\suppressor_burn_inner_glow.decal', 'color lower bounds', '', 0, 0, [1.0, 0.8, 0.3]),
            (FX + r'\suppressor_burn_inner_glow.decal', 'color upper bounds', '', 0, 0, [0.85, 0.65, 0.25]),
            (FX + r'\suppressor_burn_outer_glow.decal', 'color lower bounds', '', 0, 0, [1.0, 0.55, 0.1]),
            (FX + r'\suppressor_burn_outer_glow.decal', 'color upper bounds', '', 0, 0, [1.0, 0.5, 0.08]),
        ] + [
            # step 4b (port_field_audit --port h2:suppressor, list 2: the chain's ratio Halo 4 Suppressor / its AR x
            # the H2 SMG): illumination recovery 0.04 / 0.1 x 0.05; the air damage range 0..60 (by name; inert without
            # Halo 4's distance flag, ported for list 2 = 0)
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.02),
            (PJ, 'air damage range', '', 0, 0, [0.0, 60.0]),
            # list 5: the PR bolt's flags' = 'faster when owned by player' (1024) -- it would speed the player's shard
            # past Halo 4's 60 / 15 -> Halo 4's 'oriented along velocity' (Halo 2's bit 0, the Spike Rifle's)
            (PJ, 'flags', '', 0, 1, 1),
            # list 3: Halo 4's bounding radius 0.5 (its AR 0: no ratio, the source's -- the Spike Rifle's)
            (PJ, 'bounding radius', '', 0, 0, 0.5),
            # list 4: the source pair agrees (Halo 4's shard = its AR's = the H2 SMG's 3 / 0.2 / 0.1), the PR bolt
            # clone held 35 / 0.12 / 8
            (DM + r'\suppressor_shard.damage_effect', 'forward velocity', '', 0, 0, 3.0),
            (DM + r'\suppressor_shard.damage_effect', 'forward radius', '', 0, 0, 0.2),
            (DM + r'\suppressor_shard.damage_effect', 'forward exponent', '', 0, 0, 0.1),
        ] + [
            # the HUD (the BR's clone, step 7) draws the BR's WEAK-SPOT / HEADSHOT indicators inside the crosshair: the
            # shard has neither -- each widget's [N] condition = its own [Y] one (never shown; the SAW's two rows)
            (r'ui\hud\suppressor.new_hud_definition', '[N] extra flags', 'bitmap widgets', 13, 0, 25),
            (r'ui\hud\suppressor.new_hud_definition', '[N] extra flags', 'bitmap widgets', 12, 0, 4,
             {'anchor': ('[Y] extra flags', 8)}),
        ],
        'skipped': [
            ('fire recovery time 0.1333', "a 7.5/s ceiling Halo 4 never meets at 15/s (its automatic fires by rate): "
                                          "Halo 2 paces automatic fire with rounds per second (the SAW's)"),
            ('melee damage', 'Halo 2 weapons share strike_melee / smash_melee: a row would move every weapon'),
            ('reload time', "the magazine's reload time does not drive the player's reload (the SAW's): Halo 4's own "
                            "68 / 59-frame animations do"),
            ('aim assist first struct 8 / 26, 8 / 26', "Halo 4's mode block is the one it plays (Halo 1's reading)"),
        ],
    },

    # step 4b -- port_field_audit.py --port h2:suppressor: every field NO card covers where Halo 4's Suppressor differs
    # from Halo 4's AR (the yardstick chain's first game), through the SAW's two hops -- list 2 must say 0 to port
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_forerunner_smg.weapon',
                              r'objects\weapons\rifle\storm_assault_rifle\storm_assault_rifle.weapon'),
                   'projectile': (SW + r'\projectiles\storm_forerunner_smg_shard.projectile',
                                  r'objects\weapons\rifle\storm_assault_rifle\projectiles\storm_assault_rifle_bullet.projectile'),
                   'damage_effect': (SW + r'\projectiles\storm_forerunner_smg_shard.damage_effect',
                                     r'objects\weapons\rifle\storm_assault_rifle\projectiles\storm_assault_rifle_bullet.damage_effect')},
        'target': {'weapon': (WP, SMG + r'\smg.weapon'),
                   'projectile': (PJ, SMG + r'\projectiles\smg_bullet.projectile'),
                   'damage_effect': (DM + r'\suppressor_shard.damage_effect', SMG + r'\damage_effects\smg_bullet.damage_effect')},
        'hops': [('H4EK', {'weapon': r'objects\weapons\rifle\storm_assault_rifle\storm_assault_rifle.weapon',
                           'projectile': r'objects\weapons\rifle\storm_assault_rifle\projectiles\storm_assault_rifle_bullet.projectile',
                           'damage_effect': r'objects\weapons\rifle\storm_assault_rifle\projectiles\storm_assault_rifle_bullet.damage_effect'},
                  'H3EK', {'weapon': r'objects\weapons\rifle\assault_rifle\assault_rifle.weapon',
                           'projectile': r'objects\weapons\rifle\assault_rifle\projectiles\assault_rifle_bullet.projectile',
                           'damage_effect': r'objects\weapons\rifle\assault_rifle\damage_effects\assault_rifle_bullet.damage_effect'}),
                 ('H3EK', {'weapon': r'objects\weapons\rifle\smg\smg.weapon',
                           'projectile': r'objects\weapons\rifle\smg\projectiles\smg_bullet.projectile',
                           'damage_effect': r'objects\weapons\rifle\smg\damage_effects\smg_bullet.damage_effect'},
                  'H2EK', {'weapon': SMG + r'\smg.weapon',
                           'projectile': SMG + r'\projectiles\smg_bullet.projectile',
                           'damage_effect': SMG + r'\damage_effects\smg_bullet.damage_effect'})],
        # the first run (2026-12-08, after steps 3-4); list 2 written in numbers but the 4a rows (card-covered)
        'decisions': {
            'autoaim / magnetism / magazine initial + maximum / initial + final velocity / damage upper bound (list 2)':
                "card-covered: Original = Halo 4's own (aim from the MODE block), Balanced = the catalog rows (4a)",
            "barrels error angle (nth 0, list 2)": "the SMG's DUAL copy, unused once dual wield is cleared (the live "
                                                   "cone is nth 1: Halo 4's 0.5 -> 3)",
            "flags'' 131072 (list 5)": "the SMG's minus 'can be dual wielded' (Halo 4's Suppressor is two-handed)",
            'material responses (the PR bolt\'s 8; the SMG\'s 10, list 5)': "the PR bolt's -- Halo 2's plasma bolt "
                "convention (the Storm Rifle's); Halo 4's shard bounces only at 20-30 wu/s, never at its 15",
            'deviation angle (source 8 first struct, 0 mode block)': "Halo 4's MODE block (the aim Halo 4 plays)",
            'fire recovery time 0.133 (list 3)': 'skipped in numbers: Halo 2 paces automatic fire with rounds per second',
            'damage category plasma / flags 0 (damage effect, list 3)': "the PR bolt clone's (plasma; group plasma_fast)",
            'sweetener size / damage reporting type (weapon, projectile)': "the SMG's / PR bolt's (enums; kill feed only)",
            'aim falloffs, ai properties, ammopack, low ammo threshold, fov / dof, rtpcs, unit scales': 'no Halo 2 field',
            # the closing re-run (2026-12-09, after boot 6): list 2 = 0 to port in all three tags
            'barrels acceleration / deceleration time 0 (list 4)': "Halo 4's (both 0): no spin-up, the ramps are 0",
            'first person weapon offset 0,0,0 (list 4)': "Halo 4's; the FP pose is pinned by fp_anims (pin_base, "
                                                         "model_offset z -0.03), confirmed in game",
            'barrels first person offset 0.332,-0.026,-0.063 (list 5)': 'the shot trace start at the FP muzzle (the '
                "SMG's 0,0,0 started the shards at the camera; boot 1)",
            'projectile flags / material responses (list 5, 49 rows)': "the PR bolt clone's 8 responses (above)",
            'damage effect active camouflage damage 0.2 (list 4)': "Halo 4's (both 0.2; the SMG 0.1)",
            # the user's close-out re-check (2026-12-10: 'every ported step, especially 4b'), every list-3 row read:
            # every value h2_port_numbers wrote reads back as written (`h2_port_numbers.py suppressor --show`)
            # weapon, list 3 (57)
            'object acceleration scales 2 / 0 / 0, water density, ai properties, unit scales (small / medium / large '
            'unit armed / stowed), secondary flags, aim falloff ranges (both structs), first time pickup type, low '
            'ammo threshold, fov scale / dof distance, ammopack rounds, sound rtpcs': 'no such field in Halo 2',
            "first person weapon offset OVERRIDE 0,-0.005,-0.015 (no Halo 2 field)": "the FP position is fp_anims "
                "model_offset (0, 0, -0.03) + pin_base, set against Halo 4's renders and confirmed in game (boots 1-2)",
            "object functions 4 (Halo 4: ammo, visable <- primary_barrel_firing, ground, energy_core) / the SMG's 3":
                "Halo 4's functions only drive its three attachments (below); the SMG clone's drive the SMG's",
            "attachments 3 (Halo 4: fr_smg_firing by visable, ready by energy_core, reload by is_reloading) / 1":
                "NOT CARRIED: Halo 4's hardlight firing / ready / reload particle effects on the gun. The port keeps "
                "the SMG clone's one attachment (its muzzle light on primary_trigger, by illumination); the gun's own "
                "hardlight glow is the bloom shader by primary_firing. The look was judged 'pretty good' (boot 1) and the "
                "glow 'not that important' (boot 3)",
            "object flags 6656 (Halo 4) / item flags": "the SMG clone's (Halo 4's bits mean other things; world model "
                                                         "confirmed in game)",
            'old message index 14': "the port's own pickup line (su2_*, h2_port_messages): not a number to port",
            'deviation angle 8 (first struct; 0 in the mode block)': "Halo 4's MODE block (0), as the aim",
            'sweetener size / barrel damage effect reporting type': "the SMG clone's enums (Halo 2 has no 'forerunner "
                                                                   "smg'; kill feed only)",
            # projectile, list 3 (166)
            'bounding radius 0.5 / air gravity scale 0 / acceleration range 0..2.5': "Halo 4's, written in numbers (the "
                                                                                   "range by anchor; read back)",
            "flags 131073": "bit 0 (oriented along velocity) written; bit 17 has no Halo 2 meaning",
            'object functions 2 / change colors (Halo 4 tints the shard by change colour)': "the look is the PR bolt "
                "clone's effects recoloured orange (byte_edits; 'shards are good', boot 2)",
            'multiplayer object, ai velocity scales, autoaim leading max lead time': 'no such field in Halo 2',
            'damage reporting type': "the PR bolt clone's enum (kill feed only)",
            "old material responses (Halo 4's 15: bounce at 20-30 wu/s within 30 / 60 deg)": "the PR bolt's 8 (Halo 2's "
                "plasma bolt convention); Halo 4's shard is above 20 wu/s only in its first ~2 wu (60 -> 15 over 2.5), so "
                "its glancing bounce is not carried",
            # damage effect, list 3 (4)
            'category plasma / flags 0': "the PR bolt clone's = Halo 4's (plasma; damage group plasma_fast)",
            'damage stun / soft ping pain screen scale': 'no such field in Halo 2',
        },
    },

    # step 5 -- h2_port_collision.py: the BATTLE RIFLE's authored hull (its .model is the port's, the SAW's) on the
    # port's own world skeleton
    'collision': {
        'donor': BR + r'\battle_rifle',
        'port': SU + r'\suppressor',
        'src': r'battle_rifle\collision\battle_rifle_collision.jms',
        'out': SU + r'\collision\suppressor.jms',
        'port_render_jms': SU + r'\render\suppressor.jms',
        'donor_render_jms': r'battle_rifle\render\battle_rifle_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
        # FITTED (the Gravity Hammer's): the Suppressor's drum is 2.47x the BR's width -- the clamp would leave it
        # at 1.25
        'fit': True,
    },

    # step 7 -- the HUD: a clone of the BATTLE RIFLE's (the SAW's: single, two-handed), 48 ticks in Halo 4's own
    # pips (ammo_forerunnersmg, Halo 1's 'generic-meter audit' pick) on the BR meter's canvas (2 rows of 24), the
    # plate / backpack from the port's mesh, Halo 4's crosshair
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\battle_rifle_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'suppressor_meter',
        'donor_hud': r'ui\hud\battle_rifle',
        'port_hud': r'ui\hud\suppressor',
        'weapon': WP,
        'rounds': 48, 'rows': 2,
        'canvas': (197, 34), 'tick_w': 6,
        'tick_art': {'h3': (H4 + r'ui\hud\weapons\forerunner\forerunner_smg\bitmap\ammo_forerunnersmg', 0), 'h': 16},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\suppressor_backpack',
        'backpack_size': (62, 30),
        'model_3p': SU_JMS,
        'preview': 'suppressor_meter_preview.png',
    },
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\battle_rifle_bkd',
        'other': NEW_HUD + r'\backgrounds\smg_bkd',
        'name': 'suppressor_bkd',
        'hud': r'ui\hud\suppressor',
        'model_3p': SU_JMS,
        'fallback_box': (105, 191, 5, 34),
        'stretch': 1.4,
    },
    # Halo 4's crosshair, read off its CUI screen (ui\hud\weapons\forerunner\forerunner_smg.cui_screen, h4_cusc_dump
    # overlay 0): four `outer` corners 24 x 24 (top-left -40, -33; top-right 16, -33 flipped x; bottom-left -39, 8
    # flipped y; bottom-right 16, 8 both), opacity 0.5; the inner_bracket top / bottom (24 x 16 at -12, -14 / -12, -2,
    # pivot 12, 8) and inner_carrot left / right (8 x 16 at -17, -8 / 9, -8, pivot 4, 8), each x0.7 about its pivot,
    # opacity 0.95. Halo 4 spreads the corners with the bloom (reticule_spread): Halo 2's crosshair is still -- the
    # resting layout. SIZE: C1's px_per_unit 1.343 (1280 x 720 CUI units = 1.5 px at 1080p, / 1.117 B3's rule)
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 16,                 # the BR HUD clone's crosshair (the SAW's)
        'name': 'suppressor_reticle',
        'hud': r'ui\hud\suppressor',
        'px_per_unit': 1.343,
        'h4_art': r'ui\hud\weapons\forerunner\forerunner_smg\bitmap',
        'layout': [('outer', -40, -33, 24, 24, False, False, 0.5),
                   ('outer', 16, -33, 24, 24, True, False, 0.5),
                   ('outer', -39, 8, 24, 24, False, True, 0.5),
                   ('outer', 16, 8, 24, 24, True, True, 0.5),
                   ('inner_bracket', -8.4, -11.6, 16.8, 11.2, False, False, 0.95),
                   ('inner_bracket', -8.4, 0.4, 16.8, 11.2, False, True, 0.95),
                   ('inner_carrot', -15.8, -5.6, 5.6, 11.2, False, False, 0.95),
                   ('inner_carrot', 10.2, -5.6, 5.6, 11.2, True, False, 0.95)],
        'preview': 'suppressor_reticle_preview.png',
    },
    # the port does not zoom (the BR HUD's scope widgets blanked, the SAW's)
    'scope': {
        'rel': NEW_HUD + r'\scope_masks',
        'donor': NEW_HUD + r'\scope_masks\battle_rifle_scope_mask',
        'name': 'suppressor_blank',
        'hud': r'ui\hud\suppressor.new_hud_definition',
        'widgets': ('scope_mask', 'left_crosshair', 'right_crosshair', 'bottom_crosshair',
                    'top_crosshair', '2x', 'distance_meter'),
        'size': (8, 8),
    },

    # step 8 -- the pickup icon at the reserved U+E14B, untinted (the H2 ICON RULE); smg_* -> su2_* (all seven lines,
    # the dual three included, the SAW's)
    'glyph': {
        'box': (160, 62),
        'model_3p': SU_JMS,
        'tif': 'suppressor_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},
    },
    'messages': {
        'donor_prefix': 'smg', 'donor_icon': '&smg',
        'donor_name': 'SMG', 'port_name': 'Suppressor',
        'weapon': WP,
        # the article changes with the name ('Picked up an SMG')
        'names': [('an SMG', 'a Suppressor'), ('SMG', 'Suppressor')],
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (the SAW rework's route, C1's): Halo 4's OWN FP animations (the Foundry
    # dump out\h4_fp\storm_fp_forerunner_smg.json, Halo 1's C2), the arms RE-SOLVED onto Halo 1's = Halo 2's
    # masterchief, the Dervish re-posed from the Chief's frames with the SAW's three Dervish rules from the start
    # (repose 'direction', the wrist offset faded at the edges, the fidgets' idle finger grip); C1's pin_base. 19
    # Halo 4 animations; not reproduced: sprint / jump / land / fall / acceleration_screens / ready_initial /
    # first_time_pickup (no Halo 2 slot)
    'fp_anims': {
        # the FP position (the DMR's rule: arms and gun together, the weapon field 0): the SAW's / Storm Rifle's start
        'model_offset': (0.0, 0.0, -0.03),
        'kind': 'h4',
        # C1 rule 3 (every kind 'h4' port): the FP flashlight hangs on the arms' marker on `base`; the re-solve turns base
        # off its bind -> held at its bind every frame (both species); check h2_fp_base_check.py suppressor
        'pin_base': True,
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
                ('first_person:reload_empty', 'first_person:reload_empty'),
                ('first_person:reload_full', 'first_person:reload_full'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_1'),
                ('first_person:melee_strike_2', 'first_person:melee_strike_2'),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        # C1 rule 4 (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species -- melee 2 5.27 deg
        # (left fingers 36.5), ready 2.55, melee 1 1.37, reload_full 0.55 deg off idle's first frame -> their last
        # frames eased onto it (posing, throw, reload_empty already land on it). Fire left as it is (15/s loops it)
        # BOOT 1 (user: 'is the ready animation sped up? it feels like it's not completely playing'): Halo 4's own 20
        # frames at Halo 4's rate (its ready playback scale 1; Halo 2's readies are 19-24), the gun on screen from frame 8
        # only -- and the 6-frame ease sat on its last third (the shells closing). The ready's ease REMOVED (a 2.55 deg cut
        # at its end, Halo 4's whole motion)
        'end_into': {a: ('first_person:idle', 0, 8) for a in (
            'first_person:melee_strike_1', 'first_person:melee_strike_2', 'first_person:reload_full')},
        # BOOT 2 (user: 'it jumps into idle from one moment to the other very quickly'): Halo 4 BLENDS the finished ready
        # into idle, Halo 2 cuts -> 8 frames APPENDED after Halo 4's own 20, slerped onto idle's first frame
        # (h2_port_fp_anims `end_tail`, new for C2); the weapon's ready time 1.3 s covers the longer animation
        'end_tail': {'first_person:ready': ('first_person:idle', 0, 8)},
        # Halo 4's FRAME events (its .frame_event_list: melee hit 4, reload keyframes 29 / 32, grenade release 8, allow
        # interruption ...) and one sound per Halo 4 cue at its frame (the SAW's rule; the frame_event_list's sound
        # events): posing var1 a / b @0 / 46, var2 a / b / c @0 / 38 / 82, every other animation one foley @0 (the
        # throw_grenade foley plays nothing in MCC's bank: no cue)
        'source_events': {'cues': {
            'first_person:ready': [('su_ready', 0)],
            'first_person:melee_strike_1': [('su_melee1', 0)],
            'first_person:melee_strike_2': [('su_melee2', 0)],
            'first_person:reload_empty': [('su_reload_empty', 0)],
            'first_person:reload_full': [('su_reload_full', 0)],
            'first_person:posing:var1': [('su_pose1_a', 0), ('su_pose1_b', 46)],
            'first_person:posing:var2': [('su_pose2_a', 0), ('su_pose2_b', 38), ('su_pose2_c', 82)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\rifle\fp_suppressor',
                # the SMG for its 17 sound slots (the SAW's / DMR's reason)
                'seed': r'objects\characters\masterchief\fp\weapons\rifle\fp_smg\fp_smg'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\rifle\fp_suppressor',
                'seed': r'objects\characters\dervish\fp\weapons\rifle\fp_smg\fp_smg',
                # the SAW's three Dervish rules (H2_PORT_PLAN "SAW rework" 1-3), from the start
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var1', 'first_person:posing:var2']},
                'retarget': {'hand_offset_anims': dict(
                    {a: {'l': DERVISH_LEFT} for a in (
                        'first_person:idle', 'first_person:posing:var1', 'first_person:posing:var2',
                        'first_person:fire_1:var1', 'first_person:moving', 'first_person:look')},
                    **{a: {'l': DERVISH_LEFT, 'edges': e} for a, e in (
                        ('first_person:reload_empty', {'in': 10, 'out': 10}),
                        ('first_person:reload_full', {'in': 10, 'out': 10}),
                        ('first_person:melee_strike_1', {'in': 6, 'out': 8}),
                        ('first_person:melee_strike_2', {'in': 6, 'out': 8}),
                        ('first_person:throw_grenade', {'in': 8, 'out': 8}),
                        ('first_person:ready', {'out': 8}),
                        ('first_person:put_away', {'in': 3}))})}},
        },
        'weapon_dir': SU + r'\fp_suppressor',
    },

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`, C1's), the player bank
    # forerunner_smg_player (Halo 1's C2 events). Fire = Halo 4's 'single shot fire for automatics', THREE layers at
    # once (body 1.09 s, crack 0.33 s, sweetener 0.29 s: Halo 1's C2) -> mixed per permutation. One sound per Halo 4
    # cue (the SAW's rule). The drop (wea_drop_pistol_fr_bolt_pistol, bank forerunner_bolt_pistol_player), the flyby
    # (proj_forerunner_whizby_small) and the impact (plasma impact dirt + the forerunner sweetener) from shared banks
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\suppressor_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'suppressor'),
        'audio_key': 'Suppressor',
        'wwise_bank': 'forerunner_smg_player',
        'h4_bank': {
            'su_fire': [FIRE + ':0', FIRE + ':1', FIRE + ':2'],
            'su_fire_lod': [FIRE + ':0'],
            'su_dryfire': ['play_wea_forerunner_smg_player_dry_fire'],
            'su_ready': [FOLEY + 'ready'],
            'su_melee1': [FOLEY + 'melee_strike_1'],
            'su_melee2': [FOLEY + 'melee_strike_2'],
            'su_reload_empty': [FOLEY + 'reload_empty'],
            'su_reload_full': [FOLEY + 'reload_full'],
            'su_pose1_a': ['play_smg_first_person_posing_var1_player_a'],
            'su_pose1_b': ['play_smg_first_person_posing_var1_player_b'],
            'su_pose2_a': ['play_smg_first_person_posing_var2_player_a'],
            'su_pose2_b': ['play_smg_first_person_posing_var2_player_b'],
            'su_pose2_c': ['play_smg_first_person_posing_var2_player_c'],
            'su_drop': ['play_wea_drop_pistol_fr_bolt_pistol_nonplayer@forerunner_bolt_pistol_player'],
            'su_flyby': ['play_proj_forerunner_whizby_small@proj_forerunner_whizby_small'],
            'su_impact': ['play_wea_plasma_impact_dirt@plasma_impact_generic',
                          'play_wea_forerunner_impact_generic@forerunner_impact_sweetener']},
        'sounds': {'su_fire': ('su_fire', 'weapon_fire'), 'su_fire_lod': ('su_fire_lod', 'weapon_fire'),
                   'su_dryfire': ('su_dryfire', 'weapon_empty'),
                   'su_ready': ('su_ready', 'weapon_ready'),
                   'su_melee1': ('su_melee1', 'weapon_melee'), 'su_melee2': ('su_melee2', 'weapon_melee'),
                   'su_reload_empty': ('su_reload_empty', 'weapon_reload'),
                   'su_reload_full': ('su_reload_full', 'weapon_reload'),
                   'su_pose1_a': ('su_pose1_a', 'weapon_animation'), 'su_pose1_b': ('su_pose1_b', 'weapon_animation'),
                   'su_pose2_a': ('su_pose2_a', 'weapon_animation'), 'su_pose2_b': ('su_pose2_b', 'weapon_animation'),
                   'su_pose2_c': ('su_pose2_c', 'weapon_animation'),
                   'su_drop': ('su_drop', 'object_impacts'),
                   'su_flyby': ('su_flyby', 'projectile_flyby'), 'su_impact': ('su_impact', 'projectile_impact')},
        'repoint_fx': [(r'sound\weapons\smg\fire', 'su_fire'),
                       (r'sound_remastered\weapons\smg\fire_lod', 'su_fire_lod')],
        'repoint_weapon': [(r'sound\weapons\smg\dryfire', 'su_dryfire')],
        'repoint_tags': [(PJ, r'sound\weapons\plasma_rifle\plasma_proj', 'su_flyby'),
                         (FX + r'\suppressor.material_effects', r'sound\weapons\smg\smg_drop', 'su_drop'),
                         (FX + r'\suppressor.material_effects', r'sound\weapons\smg\smg_drop_soft', 'su_drop'),
                         (FX + r'\suppressor_shard.material_effects', r'sound\weapons\plasma_rifle\plasma_rifle_drop', 'su_drop'),
                         (FX + r'\suppressor_shard.material_effects', r'sound\weapons\plasma_rifle\plasma_rifle_drop_soft', 'su_drop'),
                         (FX + r'\suppressor_shard.material_effects', r'sound\weapons\plasma_rifle\plasma_hit', 'su_impact')],
        # the SMG seed's 17 references, all repointed (the dual ones unused: a single-wield weapon)
        'graph_sounds': SMG_GRAPH_SOUNDS,
        'graph_sound_dir': r'sound\weapons\smg' + '\\',
        # BOOT 1 (user: 'volume is too high compared to vanilla weapons on firing'): su_fire's active RMS -11 dB (the
        # Storm Rifle's / AR's -14 / -15) and each shot's body rings 1.1 s -- at 15/s they stack. -6 dB on both fire sounds
        # against the default -3 (`gain` is the absolute gain base, not an offset: -9)
        # BOOT 2 (user: 'much better, just a tad quieter: 1 dB lower') -> -10
        'gain': {'su_fire': -10.0, 'su_fire_lod': -10.0},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_suppressor_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_suppressor_graphs_before_sounds',
    },
    # BORROWED sounds kept ON PURPOSE (port_sound_refs prints them KEEP): Halo 4's ammo pickup is in no MCC bank (the
    # SAW's / Halo 1's finding) -- the SMG's, as the SAW (user 2026-10-23)
    'sound_keeps': {r'sound\weapons\smg\smg_ammo': "Halo 4's ammo pickup is in no MCC bank (the SAW's keep)"},

    # BALANCED (step 4a, user 2026-12-08: reports/h2_suppressor_4a.md). make_port_catalog_h2.py suppressor: every
    # balance row names the tag it was READ from (the yardstick chain's), redirected onto the port's own; melee rows
    # (shared by every weapon) dropped. value_overrides = the user's picks (Halo 4's speed, the cone by the SAW's rule)
    # and 'original' where the table's is not what the kit holds (Halo 4's aim MODE block, the SMG clone's 0 fire
    # recovery / zoom, the one-value damage)
    'catalog': {
        'table': 'balance_Suppressor_Halo4_to_Halo2.json',
        'weapon_tag': SU + r'\suppressor',
        'port_tags': [(('weap', SMG + r'\smg'), SU + r'\suppressor'),
                      (('weap', r'objects\weapons\rifle\assault_rifle\assault_rifle'), SU + r'\suppressor'),
                      (('proj', SMG + r'\projectiles\smg_bullet'), SU + r'\projectiles\suppressor_shard'),
                      (('proj', r'objects\weapons\rifle\assault_rifle\projectiles\assault_rifle_bullet'),
                       SU + r'\projectiles\suppressor_shard'),
                      (('jpt!', SMG + r'\damage_effects\smg_bullet'), DM + r'\suppressor_shard')],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'value_overrides': {
            # user 4a (second answer): Halo 4's own shard speed -- the chain's x0.0533 (H4 AR 1500 -> H3 AR 80) gave
            # 3.2 -> 0.8 and the SAW's sibling 16 -> 4, both degenerate for a hardlight shard
            'Initial Velocity': {'value': 60.0, 'original': 60.0,
                                 'note': "user 2026-12-08: Halo 4's own (60 -> 15 over 0..2.5 wu): the chain (3.2) and "
                                         "the SAW's sibling (16) are degenerate for a shard against a near-hitscan AR"},
            'Final Velocity': {'value': 15.0, 'original': 15.0,
                               'note': "user 2026-12-08: Halo 4's own (the shard's speed after 2.5 wu)"},
            # the cone by the SAW's rule: Halo 4's own x the chain's Error Angle Max ratio 1.25 (the minimum error, the
            # SMG's 1.0 with no ratio from Halo 4's 0, landed ABOVE the cone)
            **{f: {'value': v, 'original': o,
                   'note': "user 2026-12-08: the SAW's re-check -- Halo 4's 0 / 0.5-3 x the cone's upper-bound ratio 1.25"}
               for f, v, o in (('Minimum Error', 0.0, 0.0), ('Error Angle', 0.625, 0.5), ('Error Angle Max', 3.75, 3.0))},
            # one damage value (the kit writes lower = upper; Halo 4's lower 0 is its no-falloff shard)
            'Damage Lower Bound': {'value': 5.9375, 'original': 6.25,
                                   'note': "one value: the upper bound's x0.95 (the kit writes lower = upper)"},
            # aim: Halo 4's MODE block (7.5 / 15, 10 / 20) x the chain's ratios (the table read the first struct)
            'Autoaim Angle': {'value': 9.0, 'original': 7.5, 'note': "Halo 4's mode block 7.5 x1.2 (the chain)"},
            'Autoaim Range': {'value': 14.0625, 'original': 15.0, 'note': "Halo 4's mode block 15 x0.9375 (the chain)"},
            'Magnetism Angle': {'value': 10.0, 'original': 10.0, 'note': "Halo 4's mode block 10 x1 (the chain)"},
            'Magnetism Range': {'value': 25.0, 'original': 20.0, 'note': "Halo 4's mode block 20 x1.25 (the chain)"},
            'Fire Recovery Time': {'value': 0.0, 'original': 0.0,
                                   'note': "the SMG clone's 0 (Halo 4's 0.133 is a ceiling its 15/s automatic never meets)"},
            **{f: {'value': 0.0, 'original': 0.0, 'note': "no zoom (Halo 4's range 1 = none; the SMG clone holds 0)"}
               for f in ('Magnification Range', 'Magnification Range Max')}},
        'fp_animations': r'objects\characters\*\fp\weapons\rifle\fp_suppressor\fp_suppressor',
        # built at Halo 4's own 68 frames (reload_empty), the card takes it to the chain's 58 (H4 AR 68 -> H3 AR 58,
        # H3 SMG 50 -> H2 SMG 50)
        'reload_mult': round(58.0 / 68.0, 6),
        'desc': ('%s carried from %s into Halo 2 with its own model, textures, sounds and its own Halo 4 '
                 'first-person animations for both species; a 48-round Forerunner automatic firing slowing '
                 'hardlight shards. Balanced through the Assault Rifle into Halo 3 and the SMG out of it.'),
    },

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (48, 192)},
    'residency': {'levels': 'all', 'placements': False},
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_forerunner_smg',
                       'donor_weapon': SMG + r'\smg'},
}


# CLOSE-OUT RECORD (2026-12-09, DONE). Boots, every item confirmed by the user, CLASSIC:
#   boot 1 Outskirts ORIGINAL (Marines half armed, --no-replace): pickup prompt + icon, world model, Chief FP + anims,
#     look, firing, HUD meter / icons / crosshair, sounds, Marine trade; fixed: fire volume, ready, shards (orange; the
#     barrel FP offset), glow (bloom shader), FP flash on the muzzle
#   boot 2 The Arbiter BALANCED: Arbiter FP + anims, Balanced, Armed Elite / Grunt, trades; fixed: fire -1 dB, ready
#     end_tail, own impact / fizzle (orange), flash (0.01, 0, 0.015)
#   boot 3 Sacred Icon BALANCED: volume / ready / impact / flash good, Armed Sentinel, drops pickable
#   boot 4 + 4b Sacred Icon: Armed Flood (Sentinel spawns replaced); the Arbiter flashlight centred once the enhancer's
#     h2_arbiter_flashlight ran on the test map (now in h2_port_test_map, edda574)
#   boot 5 Outskirts BALANCED: Armed Jackal (shieldless) pass; boot 6 (share 1): Armed Brute / Drone pass
# Closing checks on the built Outskirts test map: port_refs_audit 0 problems (own shard + trigger + shard damage, melee
#   GLOBAL); port_sound_refs all OWN but the pickup (KEEP smg_ammo); port_volume entries #106 (fire, -10.16) / #109,
#   headroom 3.16 dB, none shared; check 10 (flash = the SMG's on primary_trigger, lifted); world model (boot 1);
#   port_glyphs --capture --game halo2 (U+E14B, eight fonts byte for byte, d36adcf); resident in the built 03a
#   (palette in all 13). 4b re-run: list 2 = 0 in all three tags, lists 4 / 5 in the decisions above. 5b:
#   reports/h2_suppressor_5b.txt (Balanced 89 dps: Elite 1.67 s, Brute 2.80 s). Fire rule 15/s k 1.000. Catalog
#   unchanged by the re-run (40 rows). Not rebuilt into the 13 levels (the batched rebuild is the user's go).
# REWORK 2026-12-15 (the Boltshot's C3 finding, status rework -> done): the impact chain on soft terrain / glass (the
#   soft-terrain impact, the response slots' plasma_slow, the plasma_burn -> cyan inner / outer glow, the plasma twirl) as
#   the port's own copies, C3's colours; the shard's 66-tag chain = the Boltshot's. Boot 8, Outskirts BALANCED: 'orange
#   with no green' on sand, glass and metal.

# ------------------------------------------------------------------------------------------------- the impact repoint
# BOOT 2 (user: 'only the impact effect is left plasma blue'): the shard's material effects name the PR bolt's impact
# (48 materials) and fizzle (5). Both paths are 46 characters, so h2_tagref.retarget_all refuses either one (53 'effe'
# records of that length, not every copy the one path): a loose tag never says which record owns which pooled string.
# The two NEW paths are the same length too (57), so every one of those records takes the new length, and each pooled
# string is replaced by its own name -- which record owns which string no longer matters. Proved by tool.exe: the
# reference list = the old one with exactly these swaps, every numeric field as before; else the tag is put back.
#     python ports_h2\suppressor.py --repoint-impacts        (after h2_port_weapon; a re-run says 'already')
IMPACTS = [(r'effects\impact\plasma_fast\plasma_rifle\impact', FX + r'\suppressor_impact'),
           (r'effects\impact\plasma_fast\plasma_rifle\fizzle', FX + r'\suppressor_fizzle')]


def repoint_impacts():
    import struct
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_tagfield as tf
    import h2_tagref
    path = _os.path.join(h2_tagref.H2EK, 'tags', FX + r'\suppressor_shard.material_effects')
    before = h2_tagref.references(path)
    if not any(r == ('effe', old) for old, _new in IMPACTS for r in before):
        print('   suppressor_shard.material_effects   impacts already repointed')
        return
    olds = set(len(o) for o, _n in IMPACTS)
    news = set(len(n) for _o, n in IMPACTS)
    assert len(olds) == 1 and len(news) == 1, 'the trick needs one old and one new length'
    old_len, new_len = olds.pop(), news.pop()
    data = open(path, 'rb').read()
    recs = h2_tagref.records(data, old_len, 'effe')
    at = sorted((a, old, new) for old, new in IMPACTS for a in h2_tagref.pooled(data, old))
    want_count = sum(before.count(('effe', old)) for old, _n in IMPACTS)
    if len(recs) != len(at) or len(at) != want_count:
        raise SystemExit('records %d, pooled strings %d, tool reports %d: not the expected pool' % (
            len(recs), len(at), want_count))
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
    print('   suppressor_shard.material_effects   %d impact / fizzle references repointed (tool-verified)' % len(at))


if __name__ == '__main__':
    import sys as _sys
    if '--repoint-impacts' in _sys.argv:
        repoint_impacts()
