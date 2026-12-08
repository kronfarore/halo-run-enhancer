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
                    ('smg_dual_reload_left', 'su_throw'), ('smg_dual_reload_right', 'su_ready'),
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
    'status': 'in progress',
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
        'markers': {'primary_trigger_muzzle': 'primary_trigger', 'right_hand': 'flashlight',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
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
        # reflection -- Halo 4's specular R there); GLOW on the plasma cannon's additive illum (the Storm Rifle's)
        'shaders': [
            ('suppressor_metal', SMG + r'\shaders\smg_bare_metal', {
                SMG + r'\bitmaps\smg_bump_active_camo': SU + r'\bitmaps\suppressor_bump',
                SMG + r'\bitmaps\smg_bump': SU + r'\bitmaps\suppressor_bump',
                SMG + r'\bitmaps\smg': SU + r'\bitmaps\suppressor'}),
            ('suppressor_glow', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': SU + r'\bitmaps\suppressor_glow'}),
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
                   (PRFX + r'\plasma_streak.light_volume', FX + r'\suppressor_streak.light_volume')],
        # THE 3P LABEL: the BATTLE RIFLE's (`rifle` / `br`, the SAW's / AR's) -- every character's 3P graph holds the
        # two-handed BR; the SMG's `smg` is one-handed in the Elite's (the Storm Rifle's Armed rule 6)
        'string_ids': {'rifle': 'rifle', 'smg': 'br'},
        'string_ids_done': ('weapon name', 'br'),
        # step 4a (user): the shard is Halo 4's plasma_fast -- Halo 2 has that group (the Storm Rifle's rename)
        'string_id_renames': [(DM + r'\suppressor_shard.damage_effect', {'plasma_slow': 'plasma_fast'})],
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
        ],
        'shared': [(r'objects\weapons\damage_effects\*_melee', 'shared by every Halo 2 weapon (Halo 4 names strike_melee too)'),
                   (r'objects\powerups\smg_ammo\smg_ammo', "the SMG's ammo pickup item (unused in campaign)"),
                   (r'objects\weapons\rifle\smg\damage_effects\smg_empty', "the SMG's empty-click damage effect"),
                   (r'effects\impact\plasma_slow\*', "the shard's per-material detonation effects (Bungie's, the PR bolt's)")],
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

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (48, 192)},
    'residency': {'levels': 'all', 'placements': False},
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_forerunner_smg',
                       'donor_weapon': SMG + r'\smg'},
}
