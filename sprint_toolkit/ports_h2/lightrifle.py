r"""LightRifle into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C4, "Step 12") -- the Halo 4 route's first BURST rifle with
a SCOPED MODE, alone (started 2026-12-15). The route: the shared notes' c1_halo4_route.md and C2's RULES; this file copies
ports_h2/boltshot.py / suppressor.py section by section, on the COVENANT CARBINE's block shape (ports_h2/needle_rifle.py,
B2: the Carbine clone's wiring, HUD and scope).

THE MODE SWITCH (point 1, read 2026-12-15 on all 80 Halo 2 .weapon tags; reports/h2_lightrifle_4a.md): Halo 2's trigger
`latch-zoom` carries a primary AND a secondary barrel index. Stock: the Battle Rifle 0 / 0, the Carbine 1 / 1 (no switch);
the Sentinel Enforcer's rocket launcher 0 (a 16-rocket volley) / 1 (single) -- Bungie authored a zoom-switched pair once,
on an AI weapon. Halo 4's LightRifle: latch-zoom, primary 0 (unzoomed: the 3-round burst) / secondary 1 (zoomed: ONE
`_combined` shot for 3 rounds). UNPROVEN on a player weapon: boot 1 (Original) settles it; the fallback is the burst on
both (Halo 1's option A).

THE DONOR (point 1): the COVENANT CARBINE -- latch-zoom, ONE magazine, TWO barrels on it (barrel 0 an unused 2-shot burst,
barrel 1 the live single shot), 2x zoom, 3P label rifle / cb (Elites and the Chief hold it two-handed): the LightRifle's
block shape with field edits only. The Battle Rifle would need a barrel inserted.

THE BURST (point 2): Halo 2's BR burst is `shots per fire 3` at the barrel rate (15/s) + recovery 0.26; Halo 4's is the
same mechanism at 30/s + 0.3 -- not Halo 1's charge + spew time. Measured in game at boot 1.

HALO 4 (h3_weapon_values --kit h4 + the barrels from out\h4_export, 2026-12-15): ONE trigger latch-zoom. Barrel 0: 30/s,
shots per fire 3, recovery 0.3 (soft 0.111), 1 round a shot, storm_forerunner_rifle 5.333 plasma_fast, error 0.15 flat,
bloom decay 0.7, illumination recovery 0.04. Barrel 1: 2.5/s, 1 shot, recovery 0.4 (soft 0.417), 3 ROUNDS a shot,
storm_forerunner_rifle_combined 23.5 plasma_fast, error 0.15 -> 0.5, decay 0.7. Both 3000 wu/s, range 250, no gravity,
instantaneous acceleration 0.2; magazine 36 (108 / 144); reload_empty 73 / reload_full 64 fr; one zoom level 3x; aim (MODE
block) 2.25 / 20, 5 / 20; melee strike_melee.

THE HALO 4 SOURCE (`h4:` paths): ONE render model for world AND first person, 8 nodes (b_gun root; scope, cartridge,
top_main, center, front_main, top, ammo), regions `default` + `knight` (both drawn on the gun), skins sku / industrial
dropped. Materials (h4_material_dump, NO functions -- C1 rule 2 read: nothing driven by heat or firing in the materials):
body (srf_char_blinn_reflection_selfillum, albedo 0.894), body_alien (srf_char_blinn_reflection, 0.898), glow_blinn
(self-illum si (1, 0.47, 0) x20, albedo (1, 0.64, 0) x5: Forerunner orange).
"""
import os as _os

LR = r'objects\weapons\rifle\light_rifle'             # the port's folder (H2EK)
SW = r'objects\weapons\rifle\storm_forerunner_rifle'  # the source's (H4EK)
CC = r'objects\weapons\rifle\covenant_carbine'        # the weapon donor: latch-zoom, one magazine, two barrels
BR = r'objects\weapons\rifle\battle_rifle'            # the yardstick (both modes)
BS = r'objects\weapons\pistol\boltshot'               # C3's orange hardlight bolt chain (cloned, the port's own)
BSFX = r'effects\objects\weapons\pistol\boltshot'
FX = r'effects\objects\weapons\rifle\light_rifle'     # the reserved effects folder
H4 = 'h4:'                                            # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_forerunner_rifle.render_model'
SFP = r'objects\characters\storm_fp\weapons\rifle\fp_forerunner_rifle\storm_fp_forerunner_rifle'
SBM = SW + r'\bitmaps\storm_forerunner_rifle_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
LRUI = r'ui\hud\weapons\forerunner\forerunner_rifle\bitmap' + '\\'   # Halo 4's LightRifle HUD art (CUI)
# the scope picture's shader (a widget_gradient_flash clone) and its three colours
SCF = r'ui\hud\lightrifle_scope_frame.shader'
H4_ART = r'ui\hud\weapons\forerunner\forerunner_rifle\bitmap' + '\\'      # Halo 4's crosshair art
SCOPE_RGB = ((19, 3, 0), (255, 27, 9), (255, 149, 82))
# widget_simple_flash_red's normal_color (the HUD blue: Chief 117, 186, 255 / Elite 237, 166, 255), BGR bytes each
NORMAL = '00200000%s000000000000000000%s00'
LR_JMS = H2EK + r'\data' + '\\' + LR + r'\render\light_rifle.jms'     # the mesh the HUD art is drawn from
SRC = H2EK + r'\data' + '\\' + LR + r'\source' + '\\'                 # prepared PNGs (h4_standin_diffuse --mode color)
WP = LR + r'\light_rifle.weapon'
PJ = LR + r'\projectiles\light_rifle_bolt.projectile'          # barrel 0 (the burst)
PJC = LR + r'\projectiles\light_rifle_combined.projectile'     # barrel 1 (the scoped shot)
DM = LR + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
# Halo 4's Forerunner hardlight orange (Halo 1's LightRifle ORANGE: the glow material's si (1, 0.47, 0) / albedo (1, 0.64, 0))
ORANGE = (1.0, 0.6, 0.1)
# Halo 4's 8 nodes -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'scope', 'cartridge', 'top_main', 'center', 'front_main', 'top', 'ammo')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)
# the Dervish's left wrist offset (gun frame, wu: out, down) -- the SAW's / Storm Rifle's / Suppressor's start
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

# the Boltshot's bolt chain, cloned (C3's orange impact / fizzle / scorch fixes ride along): (boltshot name, port name)
CHAIN = [('boltshot_bolt.material_effects', 'light_rifle_bolt.material_effects'),
         ('boltshot_streak.contrail', 'light_rifle_streak.contrail'),
         ('boltshot_streak.light_volume', 'light_rifle_streak.light_volume'),
         ('boltshot_impact.effect', 'light_rifle_impact.effect'),
         ('boltshot_fizzle.effect', 'light_rifle_fizzle.effect'),
         ('boltshot_fizzle.decal', 'light_rifle_fizzle.decal'),
         ('boltshot_fizzle_glow.decal', 'light_rifle_fizzle_glow.decal'),
         ('boltshot_impact_soft.effect', 'light_rifle_impact_soft.effect'),
         ('boltshot_slow_soft.effect', 'light_rifle_slow_soft.effect'),
         ('boltshot_slow_metal.effect', 'light_rifle_slow_metal.effect'),
         ('boltshot_burn.decal', 'light_rifle_burn.decal'),
         ('boltshot_burn_inner_glow.decal', 'light_rifle_burn_inner_glow.decal'),
         ('boltshot_burn_outer_glow.decal', 'light_rifle_burn_outer_glow.decal'),
         ('boltshot_fire.effect', 'light_rifle_fire.effect')]
# (the Carbine weapon names no muzzle light: none cloned)


def _b(name):
    return BSFX + '\\' + name.rsplit('.', 1)[0]


def _f(name):
    return FX + '\\' + name.rsplit('.', 1)[0]


PORT = {
    'order': 16,
    'wave': 'C4',
    'name': 'LightRifle',
    'source': 'Halo 4',
    'status': 'done',
    'source_tag': SW + r'\storm_forerunner_rifle',
    'reservations': {
        'message_prefix': 'lr2',
        'glyph': 0xE14D,
        'weapon_dir': LR,
        'effects_dir': FX,
        'fp_graph': r'weapons\rifle\fp_light_rifle\fp_light_rifle',
        'hud': r'ui\hud\lightrifle',
        'hud_bitmap_prefix': 'lightrifle_',
        'sound_dir': r'sound\weapons\lightrifle_port',
    },
    'donor': {'weapon': CC + r'\covenant_carbine', 'message_prefix': 'cc',
              'why': ("user 4a 2026-12-15 ('carbine is ok as donor'): latch-zoom, ONE magazine, TWO barrels already (no "
                      "block insert; the Battle Rifle would need a barrel), 2x zoom, 3P rifle / cb (two-handed for "
                      "Elites and the Chief). C3's orange bolt chain cloned for both projectiles; the Carbine slug's "
                      "damage effect (plasma_fast, headshots, Halo 4's own breaking 35 / 0.12 / 8, 3 / 0.5 / 0.2)")},
    'yardstick': {
        # step 4a (user, 2026-12-15; h2_lr_ttk_4a.py, reports/h2_lightrifle_4a.md)
        'pick': 'Battle Rifle (both modes), plasma_fast',
        'reason': ("user 4a 2026-12-15: 'The battle rifle yardstick for both, plasma as damage type'. One hop, burst for "
                   "burst (H4 storm_br <-> H2 battle_rifle): damage x 6 / 5.833 = x1.029 (burst 5.49 a round, scoped "
                   "24.17 a shot), the burst spacing at H2's BR rate 15/s, recovery x 0.26 / 0.3 = x0.867 (burst 0.26, "
                   "scoped 0.347), magazine / ammo x1 (36, 108 / 144), speed 3000 -> 400, range 250 -> 40, error x2 "
                   "(burst 0.3 flat, scoped 0.3 -> 0.6 = the BR's own), aim the same mode block both sides -> x1 of "
                   "the H2 BR's 3 / 17, 6 / 21, zoom 3x x 2 / 2 = 3x, reload 73 fr x 1.93 / 2.27 = 2.08 s. Damage group "
                   "Halo 4's plasma_fast kept (the Carbine's; vs bullet_fast only the Jackal's hand shield differs). "
                   "DEFAULT = Halo 4's own numbers"),
        'candidates': {
            'provisional': 'Battle Rifle',
            'alternatives': ['Pistol', 'Covenant Carbine', 'Sniper Rifle'],
            'direct': 'none',
            'peers': ['Battle Rifle', 'Covenant Carbine', 'Magnum', 'Sniper Rifle', 'DMR'],
            'why': ("magazine 36, 3x zoom, 3-round burst unscoped / one 3-round shot scoped: the BR's role, and the BR "
                    "exists in both games"),
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, on
    # its OWN 8-node skeleton. Regions default + knight both carry the gun (Halo 1: mesh 0 3463 verts, mesh 1 9471);
    # the sku / industrial skins dropped. Markers: the muzzle primary_trigger (copied as muzzle_flash), left_hand /
    # left_hand_elite, scope_hardlight (the scope's rear hexagon: the display glow, Halo 1's). No gun `flashlight`
    # (C2 boot 3). C2 RULE: FP primary_trigger / muzzle_flash lifted from the start (0.01 forward, 0, 0.015 up)
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': LR,
        'world': 'light_rifle', 'fp': 'fp_light_rifle',
        'materials': {'storm_forerunner_rifle_body': 'light_rifle_body',
                      'storm_forerunner_rifle_body_alien': 'light_rifle_alien',
                      'storm_forerunner_rifle_glow_blinn': 'light_rifle_glow',
                      'storm_forerunner_rifle_body_alien_sku': None,
                      'storm_forerunner_rifle_industrial_metal': None},
        'world_permutation': 'base', 'world_region': 'gun',       # the Carbine .model's variants (the Needle Rifle's)
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite',
                    'scope_hardlight': 'scope_hardlight'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        # BOOT 1 (user: 'the flash near the muzzle needs to move away from the camera, to the actual muzzle'): Halo 4's
        # primary_trigger sits 1.2 cm INSIDE the iris (the six iris_blade markers ring the bore at x 32.83 cm; Halo 1's
        # C4 found it inside too) -> FP forward 0.01 -> 0.025 (the C2 lift 0.015 up kept)
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.025, 0.0, 0.015)),
                           'muzzle_flash': ((0.0, 0.0, 0.0), (0.025, 0.0, 0.015))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['light_rifle', r'light_rifle\fp_light_rifle'],
        'fine_weld': True,
        # BOOT 1 (user: 'the textures on the glowing parts are flickering'): Halo 4's glow surfaces lie 0-0.5 mm off the
        # body (median 0.05 cm to the nearest body vertex) -- z-fighting at a distance; lifted 0.06 cm along their
        # normals (the Spartan Laser's decal_lift)
        'decal_lift': {'light_rifle_glow': 0.06},
        # POINT 4, THE FIRING LIGHT-UP (check 10, 2026-12-15): Halo 4's materials carry NO functions (h4_material_dump);
        # the light-up is its FIRING EFFECT (homingrifle_firing ev1: hardlight sprites at the gun's own markers --
        # front_hardlight 0.032-0.046 wu, rear_hardlight 0.021-0.042, front_hardlight_lower 0.025, iris_blade 0.026-0.035).
        # Attachments draw at the WORLD model's markers (C3), so C3's FP GLOW CARDS on those markers, their colour driven
        # by the weapon's `illumination` (every shot, decaying over the barrel's 0.04 s illumination recovery: Halo 1's
        # A_out); sizes from Halo 4's radii (cm, a card is 2 r)
        # BOOT 1 (user: 'two flashes: one near the muzzle ... and one between the arm of the Chief and the gun, possibly a
        # third'): the cards on rear_hardlight (-0.8 cm, beside the right hand) and front_hardlight_lower (8 cm, the grip)
        # read as stray flashes -> the cards DROPPED (their shader / bitmap kept, unused); the gun's glow material is
        # brighter instead (`numbers`: emissive orange, power 5 -> 8)
        # 'fp_cards': [front_hardlight 6, rear_hardlight 5, front_hardlight_lower 4, iris_blade 3 cm],
    },

    # step 2 -- kind 'h3' with prepared PNGs for the metals (the Boltshot's colour mode: Halo 4's colour map has a SOLID
    # alpha, the specular in the control map's R): RGB = the colour map x albedo_tint, A = the control R = Halo 2's env
    # mask, on the SMG's bare-metal shader (C2's / C3's). Halo 4's SIGNED DXN normal map ('bump_snorm'). GLOW: the colour
    # map tinted Halo 4's orange on the fuel rod's bloom shader (C2's flak_cannon_glowing)
    #   python h4_standin_diffuse.py h4:<SBM>storm_forerunner_rifle_control.bitmap <SRC>lr_body_base.png
    #          --mode color --color h4:<SBM>storm_forerunner_rifle_diff.bitmap --tint 0.894   (lr_alien_base.png: 0.898)
    'textures': {
        'kind': 'h3',
        'rel': LR + r'\bitmaps',
        'shaders_dir': LR + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(SRC + 'lr_body_base.png', 'light_rifle', r'objects\weapons\rifle\smg\bitmaps\smg', 'color', (1024, 512)),
                    (SRC + 'lr_alien_base.png', 'light_rifle_alien', r'objects\weapons\rifle\smg\bitmaps\smg', 'color',
                     (1024, 512)),
                    (H4 + SBM + 'storm_forerunner_rifle_normal.bitmap', 'light_rifle_bump',
                     r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'bump_snorm', (1024, 512)),
                    # BOOT 2 (user: 'not brighter' after the emissive fix): Halo 2 draws a self_illum_map as it is, and
                    # the colour map under the glow material's UVs reads R 63 / 111 / 117 (10 / 50 / 90 %) -- a 44 % glow.
                    # Halo 4 multiplies it by si 20: the red channel through a levels window 30..110 -> full, floor 0.2
                    (H4 + SBM + 'storm_forerunner_rifle_diff.bitmap', 'light_rifle_glow',
                     r'objects\weapons\rifle\shotgun\bitmaps\illum_sights', ('levels', 0, (30, 110), 0.2, ORANGE),
                     (1024, 512)),
                    # the firing glow cards' sprite (C3's: Halo 4's glow_soft, a white soft disc)
                    (H4 + r'fx\reach\bitmaps\flash\glow_soft.bitmap', 'light_rifle_fire_glow',
                     r'objects\weapons\rifle\assault_rifle\bitmaps\assault_rifle_compass', None, (64, 64))],
        'shaders': [
            ('light_rifle_body', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': LR + r'\bitmaps\light_rifle_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': LR + r'\bitmaps\light_rifle_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': LR + r'\bitmaps\light_rifle'}),
            ('light_rifle_alien', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': LR + r'\bitmaps\light_rifle_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': LR + r'\bitmaps\light_rifle_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': LR + r'\bitmaps\light_rifle_alien'}),
            ('light_rifle_glow', r'objects\weapons\support_high\flak_cannon\shaders\flak_cannon_glowing', {
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_illum': LR + r'\bitmaps\light_rifle_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_bump': LR + r'\bitmaps\light_rifle_bump',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon': LR + r'\bitmaps\light_rifle'}),
            # the firing glow cards (geometry `fp_cards`): the AR compass (additive), colour by `illumination` (step 3)
            ('light_rifle_fire_glow', r'objects\weapons\rifle\assault_rifle\shaders\assault_rifle_compass',
             {r'objects\weapons\rifle\assault_rifle\bitmaps\assault_rifle_compass': LR + r'\bitmaps\light_rifle_fire_glow'}),
        ],
        'report_rows': [(LR + r'\bitmaps\light_rifle_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },

    # step 3 -- h2_port_weapon.py: the CARBINE's weapon (latch-zoom, one magazine, two barrels) and graph-less .model;
    # barrel 0 = THE BURST BOLT and barrel 1 = THE SCOPED SHOT, each its own projectile cloned from C3's orange bolt
    # (C2's hardlight shard look + C3's soft-terrain / response-slot / scorch fixes), each with its own clone of the
    # Carbine slug's damage effect (plasma_fast: the user's 4a). The bolt chain is CLONED whole (CHAIN) and repointed:
    # the port owns every look tag; the material effects' 53 impact / fizzle references by `--repoint-impacts`
    'weapon': {
        'weapon': WP,
        'clones': ([(CC + r'\covenant_carbine.weapon', WP),
                    (CC + r'\covenant_carbine.model', LR + r'\light_rifle.model'),
                    (BS + r'\projectiles\boltshot_bolt.projectile', PJ),
                    (BS + r'\projectiles\boltshot_bolt.projectile', PJC),
                    (CC + r'\damage_effects\carbine_slug.damage_effect', DM + r'\light_rifle_bolt.damage_effect'),
                    (CC + r'\damage_effects\carbine_slug.damage_effect', DM + r'\light_rifle_combined.damage_effect'),
                    (CC + r'\damage_effects\carbine_trigger.damage_effect', DM + r'\light_rifle_trigger.damage_effect'),
                    (MAT + r'\covenant_carbine.material_effects', FX + r'\light_rifle.material_effects')]
                   + [(BSFX + '\\' + a, FX + '\\' + b) for a, b in CHAIN]
                   # the SCOPED SHOT's own firing effect: Halo 4's one fire event switches to a heavier blend when zoomed
                   # (Halo 1's C4 reading: blend 0x286f00ae, 2.2-3.2 s layers) -> its own sound (step 10)
                   + [(BSFX + r'\boltshot_fire.effect', FX + r'\light_rifle_scoped_fire.effect')]
                   # the scope picture's colours (the Incineration Cannon's recipe)
                   + [(r'ui\hud\shaders\widget_gradient_flash.shader', SCF)]),
        'function_edits': [# the scope picture's three colours (h4_polyart_scope --cui prints them): dark 19/3/0 -> orange 255/27/9 ->
                           # pale 255/149/82, BGR, both species; the flash one step off (the edit is only verified when its bytes are unique)
                           (SCF, '00200000aa550000000000000000000095487d00', NORMAL % ('000313', '000313')),
                           (SCF, '00200000000091000000000000000000550b9f00', NORMAL % ('010313', '010313')),
                           (SCF, '00200000f07800000000000000000000a8377500', NORMAL % ('091bff', '091bff')),
                           (SCF, '002000000000ff000000000000000000760ede00', NORMAL % ('0a1bff', '0a1bff')),
                           (SCF, '00200000ffc488ff0000000000000000de8fce00', '002000005295ffff00000000000000005295ff00'),
                           (SCF, '00200000aaaaff000000000000000000a264ff00', NORMAL % ('5295ff', '5295ff')),
                           # the firing glow cards (C3's recipe): the compass clone's CONSTANT white -> a type-2 transition,
                           # input 0 black (additive: nothing), input 1 Halo 4's orange 255, 140, 20 (BGRA)
                           (LR + r'\shaders\light_rifle_fire_glow.shader',
                            '01200000ffffffff0000000000000000ffffff000000803f0000803f',
                            '02200300000000ff0000000000000000148cffff000000000000803f000000000000803f')],
        # its input: the weapon's `illumination` (every shot); the template's environment layer renamed so step 4 can
        # set it black (C3 boot 2: it drew noise)
        'string_id_renames': [(LR + r'\shaders\light_rifle_fire_glow.shader', {'alpha_blend_color': 'environment_color'})],
        'string_id_fills': [(LR + r'\shaders\light_rifle_fire_glow.shader', 'input name', 'animation properties', 0, 0,
                             'illumination')],
        # barrel 1's flags 3584 -> 3588 ('can fire with partial ammo', C3's rule): `python ports_h2\lightrifle.py
        # --flags1` (h2_port_numbers cannot write a CDATA-printed long flags, and h2_port_weapon's byte_edits check reads
        # the CDATA row as empty -- it would refuse a correct edit)
        # the 3P label: the Carbine's rifle / cb kept (Elites and the Chief hold it two-handed; Halo 4's own class is
        # a rifle) -- no string_ids edit
        'wiring': [
            (WP, 'hlmt', CC + r'\covenant_carbine', LR + r'\light_rifle', 'world model'),
            (LR + r'\light_rifle.model', 'mode', CC + r'\covenant_carbine', LR + r'\light_rifle',
             'the world render model', {'nth': 0}),
            (LR + r'\light_rifle.model', 'coll', CC + r'\covenant_carbine', LR + r'\light_rifle', 'the hull (step 5)'),
            (WP, 'mode', CC + r'\fp_covenant_carbine\fp_covenant_carbine', LR + r'\fp_light_rifle\fp_light_rifle',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', CC + r'\fp_covenant_carbine\fp_covenant_carbine', LR + r'\fp_light_rifle\fp_light_rifle',
             'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\rifle\fp_covenant_carbine\fp_covenant_carbine',
             r'objects\characters\masterchief\fp\weapons\rifle\fp_light_rifle\fp_light_rifle',
             "Master Chief FP graph: Halo 4's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\rifle\fp_covenant_carbine\fp_covenant_carbine',
             r'objects\characters\dervish\fp\weapons\rifle\fp_light_rifle\fp_light_rifle',
             "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'foot', MAT + r'\covenant_carbine', FX + r'\light_rifle', 'material effects (the weapon)'),
            (WP, 'nhdt', r'ui\hud\carbine', r'ui\hud\lightrifle', 'its own HUD (step 7)'),
            # both barrels name the carbine slug: barrel 0 the burst bolt, barrel 1 the scoped shot
            (WP, 'proj', CC + r'\projectiles\carbine_slug\carbine_slug', PJ[:-len('.projectile')],
             'barrel 0: the burst bolt', {'nth': 0}),
            (WP, 'proj', CC + r'\projectiles\carbine_slug\carbine_slug', PJC[:-len('.projectile')],
             'barrel 1: the scoped shot', {'nth': 0}),
            # (two pooled copies beside a third record of that length: retarget_all refuses -> one at a time)
            (WP, 'effe', r'effects\objects\weapons\rifle\covenant_carbine\firing', _f('light_rifle_fire.effect'),
             "firing effect, barrel 0 (C2's Forerunner flash)", {'nth': 0}),
            (WP, 'effe', r'effects\objects\weapons\rifle\covenant_carbine\firing', _f('light_rifle_scoped_fire.effect'),
             'firing effect, barrel 1 (the scoped shot: its own sound)', {'nth': 0}),
            # FIRST (h2_port_weapon's 'already filled' guard reads any field of that name: barrel 1's repoint
            # below would satisfy it). The Needle Rifle's Armed-boot find: the Carbine names a firing damage on barrel 1 only -- barrel 0's
            # empty slot, the next reference of its firing effects element (+16)
            (WP, 'jpt!', '', DM + r'\light_rifle_trigger', "barrel 0's firing damage (the Carbine names it on barrel 1 only)",
             {'field': 'firing damage', 'record_from': ('shot count lower bound', 'firing effects', 0, 52)}),
            (WP, 'jpt!', CC + r'\damage_effects\carbine_trigger', DM + r'\light_rifle_trigger', 'firing damage (barrel 1)'),
            # the bolts (C3's chain, cloned)
            (PJ, 'jpt!', BS + r'\damage_effects\boltshot_bolt', DM + r'\light_rifle_bolt', 'impact damage (the burst)'),
            (PJC, 'jpt!', BS + r'\damage_effects\boltshot_bolt', DM + r'\light_rifle_combined', 'impact damage (scoped)'),
        ] + [x for pj in (PJ, PJC) for x in (
            (pj, 'foot', _b('boltshot_bolt.material_effects'), _f('light_rifle_bolt.material_effects'), 'impact material effects'),
            (pj, 'cont', _b('boltshot_streak.contrail'), _f('light_rifle_streak.contrail'), 'the trail', {'nth': 0}),
            (pj, 'MGS2', _b('boltshot_streak.light_volume'), _f('light_rifle_streak.light_volume'), 'the light volume', {'nth': 0}),
        )] + [
            # the response slots (C3 boot 3): 3 + 4 pooled copies beside other same-length records -- retarget_all
            # refuses, so one at a time
            (pj, 'effe', _b('boltshot_slow_soft.effect'), _f('light_rifle_slow_soft.effect'),
             'response slot (default_material / liquids) %d' % k, {'nth': 0}) for pj in (PJ, PJC) for k in range(3)] + [
            (pj, 'effe', _b('boltshot_slow_metal.effect'), _f('light_rifle_slow_metal.effect'),
             'response slot (the fizzles) %d' % k, {'nth': 0}) for pj in (PJ, PJC) for k in range(4)] + [
            (_f('light_rifle_bolt.material_effects') + '.material_effects', 'effe', _b('boltshot_impact_soft.effect'),
             _f('light_rifle_impact_soft.effect'), 'soft terrain (C3 boot 1)'),
            (_f('light_rifle_impact.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('light_rifle_burn.decal'), 'its scorch'),
            (_f('light_rifle_impact_soft.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('light_rifle_burn.decal'), 'its scorch'),
            (_f('light_rifle_slow_soft.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('light_rifle_burn.decal'), 'its scorch'),
            (_f('light_rifle_slow_metal.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('light_rifle_burn.decal'), 'its scorch'),
            (_f('light_rifle_fizzle.effect') + '.effect', 'deca', _b('boltshot_fizzle.decal'), _f('light_rifle_fizzle.decal'), 'the fizzle decal'),
            (_f('light_rifle_fizzle.effect') + '.effect', 'deca', _b('boltshot_fizzle_glow.decal'), _f('light_rifle_fizzle_glow.decal'),
             'the fizzle glow decal'),
            (_f('light_rifle_burn.decal') + '.decal', 'deca', _b('boltshot_burn_inner_glow.decal'),
             _f('light_rifle_burn_inner_glow.decal'), 'the scorch chain: its inner glow'),
            (_f('light_rifle_burn_inner_glow.decal') + '.decal', 'deca', _b('boltshot_burn_outer_glow.decal'),
             _f('light_rifle_burn_outer_glow.decal'), 'the scorch chain: its outer glow'),
        ],
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response), smash_melee(_response)',
                    "every rifle's melee (Halo 4: strike_melee; the Carbine's 3rd hit smash)")],
    },

    # step 4 -- h2_port_numbers.py: Halo 4's OWN numbers (the ORIGINAL; Balanced = the 4a ratios in the catalog).
    'numbers': {
        'numbers': [
            # THE TRIGGER (point 1): the Carbine's latch-zoom kept; primary barrel 0 (unzoomed: the burst), secondary
            # barrel 1 (zoomed: the scoped shot) -- Halo 4's pair, the Sentinel Enforcer rocket's shape
            (WP, 'primary barrel', 'new triggers', 0, 0, 0),
            (WP, 'secondary barrel', 'new triggers', 0, 0, 1),
            # THE MAGAZINE: Halo 4's 36 / 108 / 144; reload time 0 = the FP animation drives it (the DMR's rule)
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 36),
            (WP, 'rounds reloaded', 'magazines', 0, 0, 36),
            (WP, 'rounds total initial', 'magazines', 0, 0, 108),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 144),
            # THE BURST (barrel 0, point 2): 3 shots a fire at 30/s (every 30 Hz tick), recovery 0.3, soft 0.111; the
            # live cone 0.15 flat (nth 1), Halo 4's bloom decay 0.7 and no ramp
            (WP, 'rounds per second', 'barrels', 0, 0, [30.0, 30.0]),
            (WP, 'shots per fire', 'barrels', 0, 0, [3, 3]),
            (WP, 'fire recovery time', 'barrels', 0, 0, 0.3),
            (WP, 'soft recovery fraction', 'barrels', 0, 0, 0.111111),
            (WP, 'error angle', 'barrels', 0, 1, [0.15, 0.15]),
            (WP, 'acceleration time', 'barrels', 0, 1, 0.0),
            (WP, 'deceleration time', 'barrels', 0, 1, 0.7),
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.04),
            # THE SCOPED SHOT (barrel 1): one shot of 3 ROUNDS (C3: a second barrel shares the one magazine, each
            # barrel's hidden magazine index 0), recovery 0.4 (Halo 4's 2.5/s: the Carbine's rate 0 kept, the pace is
            # the recovery), soft 0.417, the cone 0.15 -> 0.5, decay 0.7. Halo 4's minimum rounds loaded 0 + 'can fire
            # with partial ammo' (C3's user rule: no auto-reload, a shot on fewer than 3 fires what is left): flags
            # 3584 + 4 -- a CDATA-printed long flags h2_port_numbers cannot write: a `byte_edits` row in `weapon`
            (WP, 'fire recovery time', 'barrels', 1, 0, 0.4),
            (WP, 'soft recovery fraction', 'barrels', 1, 0, 0.416667),
            (WP, 'rounds per shot', 'barrels', 1, 0, 3),
            (WP, 'error angle', 'barrels', 1, 1, [0.15, 0.5]),
            (WP, 'acceleration time', 'barrels', 1, 1, 0.0),
            (WP, 'deceleration time', 'barrels', 1, 1, 0.7),
            (WP, 'illumination recovery time', 'barrels', 1, 0, 0.04),
            # ZOOM: one level, Halo 4's 3x; aim from Halo 4's MODE block (C1's reading)
            (WP, 'magnification range', '', 0, 0, [3.0, 3.0]),
            (WP, 'autoaim angle', '', 0, 0, 2.25),
            (WP, 'autoaim range', '', 0, 0, 20.0),
            (WP, 'magnetism angle', '', 0, 1, 5.0),
            (WP, 'magnetism range', '', 0, 1, 20.0),
            # the FP position lives in fp_anims model_offset (the DMR's rule): the weapon field 0
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # the SHOT START (C2's rule, from the start): both barrels' first person offset 0,0,0 (the Carbine's) -> the
            # posed FP muzzle (h2_fp_marker_pose after step 9: primary_trigger view 0.401 / -0.041 / -0.017, forward /
            # left / up, both species, idle = fire = posing) less the flash lift (0.01 forward, 0.015 up); a zero run:
            # the Suppressor's anchor (illumination recovery time - 52). BOOT 1 re-measure (FP 1 unit down, the marker
            # at the iris + 1.28 cm): view 0.416 / -0.041 / -0.025 -> the iris centre 0.403 / -0.041 / -0.040
            (WP, 'first person offset', 'barrels', 0, 0, [0.403, -0.041, -0.040],
             {'anchor': ('illumination recovery time', -52)}),
            (WP, 'first person offset', 'barrels', 1, 0, [0.403, -0.041, -0.040],
             {'anchor': ('illumination recovery time', -52)}),
            # THE BOLTS (C3's bolt clone): Halo 4's 3000 wu/s flat to 250 wu, no gravity; air damage range inert
            (PJ, 'initial velocity', '', 0, 0, 3000.0),
            (PJ, 'final velocity', '', 0, 0, 3000.0),
            (PJ, 'maximum range', '', 0, 0, 250.0),
            (PJ, 'air damage range', '', 0, 0, [0.0, 250.0]),
            (PJC, 'initial velocity', '', 0, 0, 3000.0),
            (PJC, 'final velocity', '', 0, 0, 3000.0),
            (PJC, 'maximum range', '', 0, 0, 250.0),
            (PJC, 'air damage range', '', 0, 0, [0.0, 250.0]),
            # the damage (the Carbine slug's clones: plasma_fast, headshots, Halo 4's breaking): 5.333 a round, 23.5 the
            # scoped shot; instantaneous acceleration 0.2 both (the slug's already)
            (DM + r'\light_rifle_bolt.damage_effect', 'damage lower bound', '', 0, 0, 5.333333),
            (DM + r'\light_rifle_bolt.damage_effect', 'damage upper bound', '', 0, 0, [5.333333, 5.333333]),
            (DM + r'\light_rifle_combined.damage_effect', 'damage lower bound', '', 0, 0, 23.5),
            (DM + r'\light_rifle_combined.damage_effect', 'damage upper bound', '', 0, 0, [23.5, 23.5]),
        ] + [
            # step 4b (port_field_audit --port h2:lightrifle [--section field_audit_combined], 2026-12-15). List 2, the
            # ratio Halo 4 LightRifle / its peer x the H2 peer: water damage range 0..10 (both bolts; the stasis bolt's
            # 5..10), active camouflage damage 1 (bolt: 1 / 0.2 x 0.2) and 0.25 (scoped); list 3, a zero on one side:
            # Halo 4's water gravity scale 0.2 (the Needle Rifle's anchor)
            (PJ, 'water damage range', '', 0, 0, [0.0, 10.0]),
            (PJC, 'water damage range', '', 0, 0, [0.0, 10.0]),
            (PJ, 'water gravity scale', '', 0, 0, 0.2, {'anchor': ('air damage range', 8)}),
            (PJC, 'water gravity scale', '', 0, 0, 0.2, {'anchor': ('air damage range', 8)}),
            (DM + r'\light_rifle_bolt.damage_effect', 'active camouflage damage', '', 0, 0, 1.0),
            (DM + r'\light_rifle_combined.damage_effect', 'active camouflage damage', '', 0, 0, 0.25),
            # the 4b RE-RUN (2026-12-16; C3's close-out rule: list 2 = 0 needs the values WRITTEN): the projectiles'
            # bounding radius 0 (0 / stasis bolt 0.5 x 0.5; every stock Halo 2 bullet -- Carbine slug, BR bullet, sniper
            # -- carries 0) and the rider maximum transfer 0.5 (1 / H4 Carbine 0.5 x the slug's 0.25)
            (PJ, 'bounding radius', '', 0, 0, 0.0),
            (PJC, 'bounding radius', '', 0, 0, 0.0),
            (DM + r'\light_rifle_bolt.damage_effect', 'rider maximum transfer damage scale', '', 0, 0, 0.5),
            (DM + r'\light_rifle_combined.damage_effect', 'rider maximum transfer damage scale', '', 0, 0, 0.5),
            # BOOT 1 ('could also glow more'): the glow shader still carried the fuel rod's GREEN emissive (0.25, 1, 0.25)
            # -> Halo 4's orange, emissive power 5 -> 8
            (LR + r'\shaders\light_rifle_glow.shader', 'const color', 'parameters', 2, 0, list(ORANGE)),
            (LR + r'\shaders\light_rifle_glow.shader', 'const value', 'parameters', 4, 0, 8.0),
            # BOOT 1 (scope 'split in the middle, mirrored'): the BR HUD's right_crosshair FLIPS its sprite horizontally
            # (the Needle Rifle's find) -> flags 0
            (r'ui\hud\lightrifle.new_hud_definition', 'flags', 'bitmap widgets', 5, 0, 0),
            # the firing glow cards' environment layer off (C3 boot 2: step 3 renamed the slot)
            (LR + r'\shaders\light_rifle_fire_glow.shader', 'const color', 'parameters', 3, 0, [0.0, 0.0, 0.0]),
            # the scope halves (step 7, `scope` images: 859 x 967 bitmap px each, registered at their top-left
            # corner): offsets in bitmap px from the screen centre (the Needle Rifle's picture at -512, -512)
            (r'ui\hud\lightrifle.new_hud_definition', 'fullscreen offset', 'bitmap widgets', 4, 0, [-859, -483]),
            (r'ui\hud\lightrifle.new_hud_definition', 'fullscreen offset', 'bitmap widgets', 5, 0, [0, -483]),
            # the zoom brackets (step 7, `scope` images: 180 x 72 px around the centre) on `scope_mask` (0: four-way mirrored,
            # registered at its bottom-right corner) -> unmirrored, by its top-left corner (the Incineration Cannon's way)
            (r'ui\hud\lightrifle.new_hud_definition', 'flags', 'bitmap widgets', 0, 0, 0),
            (r'ui\hud\lightrifle.new_hud_definition', 'fullscreen registration point', 'bitmap widgets', 0, 0, [0.0, 0.0]),
            (r'ui\hud\lightrifle.new_hud_definition', 'fullscreen offset', 'bitmap widgets', 0, 0, [-90, -36], {'anchor': ('[y] unit flags', 60)}),
        ],
        'skipped': [
            ("barrel 1's rounds per second 2.5", "the Carbine's barrel-1 rate 0 kept: under a latch the 0.4 s recovery is "
             "the pace (= 2.5/s)"),
            ('reload time', 'the FP animation drives it: the tag field 0'),
        ],
    },

    # make_port_catalog_h2.py lightrifle: the BALANCED rows (user 4a 2026-12-15: the Battle Rifle for both modes, plasma_fast
    # kept). Per mode with explicit barrel index (C3's way), over an EMPTY table (balance_LightRifle_Halo4_to_Halo2.json).
    # x H2 BR / H4 storm_br: damage 6 / 5.8333 (x1.028571), the burst rate 15 / 30, recovery 0.26 / 0.3 (x0.866667),
    # speed 400 / 3000, range 40 / 250, error min 0.3 / 0.15 (x2) and max 0.6 / 0.5 (the scoped 0.15 -> 0.5 = Halo 4's BR's
    # own: the H2 BR's 0.3 -> 0.6; the burst's flat 0.15 x2 both ends, the Suppressor's inverted-pair rule), aim the same
    # mode block both sides -> x1 of the H2 BR's (3 / 17, 6 / 21); magazine / ammo / zoom x1 (no rows); reload the H2 BR's
    # reload_empty 58 frames over Halo 4's BR's 68 (x0.852941)
    'catalog': {
        'table': 'balance_LightRifle_Halo4_to_Halo2.json',
        'weapon_tag': LR + r'\light_rifle',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': LR + r'\light_rifle', 'field': f, 'block': blk, 'value': v, 'card': card,
              'original': o, **({'nth': nth} if nth else {}), **({'index': idx} if idx is not None else {}),
              'note': note}
             for f, blk, nth, idx, v, o, card, note in (
                # THE BURST (barrel 0)
                ('Rounds Per Second', 'Barrels', 0, 0, 15.0, 30.0, 'Rate of Fire', "the burst's spacing: 30 x 15 / 30 (the H2 BR's)"),
                ('Rounds Per Second Max', 'Barrels', 0, 0, 15.0, 30.0, 'Rate of Fire', "the burst's spacing: 30 x 15 / 30"),
                ('Fire Recovery Time', 'Barrels', 0, 0, 0.26, 0.3, 'Rate of Fire', 'the burst: 0.3 x 0.26 / 0.3'),
                ('Error Angle', 'Barrels', 1, 0, 0.3, 0.15, 'Accuracy', 'the burst: 0.15 x 0.3 / 0.15'),
                ('Error Angle Max', 'Barrels', 1, 0, 0.3, 0.15, 'Accuracy', "the burst's flat cone: the minimum's ratio both ends"),
                # THE SCOPED SHOT (barrel 1)
                ('Fire Recovery Time', 'Barrels', 0, 1, 0.346667, 0.4, 'Rate of Fire', 'the scoped shot: 0.4 x 0.26 / 0.3'),
                ('Error Angle', 'Barrels', 1, 1, 0.3, 0.15, 'Accuracy', 'the scoped shot: 0.15 x 0.3 / 0.15'),
                ('Error Angle Max', 'Barrels', 1, 1, 0.6, 0.5, 'Accuracy', 'the scoped shot: 0.5 x 0.6 / 0.5'),
                # AIM (Halo 4's mode blocks match: x1 of the H2 BR's)
                ('Autoaim Angle', None, 0, None, 3.0, 2.25, 'Autoaim', "x1 of the H2 Battle Rifle's"),
                ('Autoaim Range', None, 0, None, 17.0, 20.0, 'Autoaim', "x1 of the H2 Battle Rifle's"),
                ('Magnetism Angle', None, 1, None, 6.0, 5.0, 'Autoaim', "x1 of the H2 Battle Rifle's"),
                ('Magnetism Range', None, 1, None, 21.0, 20.0, 'Autoaim', "x1 of the H2 Battle Rifle's"))]
            + [{'class': 'proj', 'tag': LR + r'\projectiles\light_rifle_' + pj, 'field': f, 'block': None, 'value': v,
                'card': card, 'original': o, 'note': note}
               for pj in ('bolt', 'combined') for f, v, o, card, note in (
                ('Initial Velocity', 400.0, 3000.0, 'Projectile Velocity', '3000 x 400 / 3000'),
                ('Final Velocity', 400.0, 3000.0, 'Projectile Velocity', '3000 x 400 / 3000'),
                ('Maximum Range', 40.0, 250.0, 'Projectile Range', '250 x 40 / 250'))]
            + [{'class': 'jpt!', 'tag': DM + '\\light_rifle_' + dm, 'field': f, 'block': None, 'value': v, 'card': card,
                'original': o, 'note': note}
               for dm, v, o, what in (('bolt', 5.485714, 5.333333, 'a burst round'), ('combined', 24.171429, 23.5, 'the scoped shot'))
               for f, card, note in (('Damage Lower Bound', 'Bullet Damage', what + ': x 6 / 5.8333'),
                                     ('Damage Upper Bound', 'Bullet Damage', what + ': x 6 / 5.8333'),
                                     ('Damage Upper Bound Max', 'Bullet Damage', what + ': x 6 / 5.8333'))]),
        'fp_animations': r'objects\characters\*\fp\weapons\rifle\fp_light_rifle\fp_light_rifle',
        # built at Halo 4's own 73 frames (reload_empty); the H2 BR's reload_empty is 58, Halo 4's BR's 68
        'reload_mult': round(58.0 / 68.0, 6),
        # FIRE RULE (user 2026-11-24: 'Apply them all'), by hand (one ratio per mode, no chain table): the BURST at 15/s
        # fires 15/s (2 ticks), its 0.26 recovery 8 ticks: the cycle 0.400 s against the intended 2 / 15 + 0.26 =
        # 0.393 (1.7 %: no correction). The SCOPED shot's 0.3467 fires every 11 ticks = 0.3667 s, 5.8 % slower than the
        # ratio meant (Halo 4's 0.4 = 12 ticks exactly) -> k = 0.3667 / 0.3467 = 1.057692 on its damage
        'fire_rule_damage': {'k': 1.057692, 'tags': [DM + r'\light_rifle_combined'],
                             'why': 'by hand 2026-12-15: the Balanced scoped recovery 0.3467 s fires every 11 ticks '
                                    '(0.3667 s), the ratio rule meant 0.3467'},
        'desc': ("Halo 4's LightRifle carried into Halo 2 with its own model, textures, sounds, scope and its own Halo 4 "
                 "first-person animations for both species: a Forerunner rifle that fires 3-round bursts from the hip "
                 "and a single stronger shot for 3 rounds when zoomed. Balanced through the Battle Rifle."),
    },

    # step 4b -- port_field_audit.py --port h2:lightrifle: Halo 4's LightRifle against the Halo 4 twin of each tag the
    # port tag was CLONED from (the weapon: the Carbine; the bolt: C3's Boltshot bolt; the damage: the Carbine slug's),
    # both games. The scoped pair (the _combined projectile / damage) by `field_audit_combined`
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_forerunner_rifle.weapon',
                              r'objects\weapons\rifle\storm_covenant_carbine\storm_covenant_carbine.weapon'),
                   'projectile': (SW + r'\projectiles\storm_forerunner_rifle.projectile',
                                  r'objects\weapons\pistol\storm_stasis_pistol\projectiles\storm_stasis_pistol_bolt.projectile'),
                   'damage_effect': (SW + r'\projectiles\damage_effects\storm_forerunner_rifle.damage_effect',
                                     r'objects\weapons\rifle\storm_covenant_carbine\projectiles\storm_covenant_carbine_bullet.damage_effect')},
        'target': {'weapon': (WP, CC + r'\covenant_carbine.weapon'),
                   'projectile': (PJ, BS + r'\projectiles\boltshot_bolt.projectile'),
                   'damage_effect': (DM + r'\light_rifle_bolt.damage_effect', CC + r'\damage_effects\carbine_slug.damage_effect')},
        # the first run (2026-12-15, after step 4; reports/h2_lightrifle_4b.txt / _4b_combined.txt): rows in `numbers`
        # (4b block); the rest decided here
        'decisions': {
            'magazine / aim / velocity / range / damage / recovery / error (list 2, 4, 5)': "Original = Halo 4's own "
                "(written, `numbers`), Balanced = the catalog rows (4a)",
            "autoaim angle / range 'by name' (8 / 26 first struct) and old message index (list 2)": "misfires on "
                "Halo 4's first aim struct (the mode block's 2.25 / 20 is written); the port's own pickup lines (lr2_*)",
            "projectile bounding radius 0 'by name' (list 2)": "WRITTEN at the 4b re-run: 0 (every stock Halo 2 bullet "
                "carries 0; the first run's worry -- a culled bolt -- does not hold)",
            'rider maximum transfer damage scale (Halo 4 1)': "WRITTEN at the 4b re-run: 0.5 by the ratio (the Rider "
                "Damage rule is about CARDS: none from Reach on)",
            "old message index 14 'by name' (list 2)": "the port's own pickup lines (lr2_*); Halo 2's index is the clone's",
            # the user's close-out re-check (2026-12-17: 'every ported step, especially 4b'): every list-3 / 4 / 5 row with
            # a Halo 2 field read against the PORT's value (the audit's 'target' column is the Carbine donor's); list 2 = 0
            # in all five tags but the by-name message index; all 57 written values read back (h2_port_numbers --show)
            'deviation angle (Halo 4 8 first struct / 2.25 mode block; list 3, a zero on one side)': "kept 0: the yardstick "
                "BR's (no Halo 2 rifle sets it; the Needle Rifle's anchor exists, but an aim-assist change no boot saw)",
            'weapon functions 3 (Halo 4) / 1': "Halo 4's spawn energy core / ground effects (Halo 1's C4: not ported); the "
                "Carbine clone's one function kept",
            "barrel 1 list 3 (rounds per shot 3, illumination 0.04, flags 131968, minimum rounds 0)": "the column shows the "
                "DONOR; the port reads 3 / 0.04 / 3588 (partial ammo) / 0 -- Halo 4's (read back; --flags1 'already')",
            "barrel 1 damage effect reporting type ('teh guardians', the Carbine's barrel 1) / barrel 0 'carbine'": "kill "
                "feed only (the Carbine's own pair)",
            'barrel 0 list 5 (shots per fire 3, soft 0.111, ramp 0, first person offset) / barrel 1 list 5 (soft 0.417, '
            'ramp 0 / decay 0.7, first person offset)': "Halo 4's own, written (read back); the offsets at the iris",
            'projectile flags 0 / water gravity scale 0.2 (list 3)': "the flags agree; the 0.2 written by anchor (read back)",
            'first person weapon offset 0 (list 4)': "Halo 4's; the FP position is fp_anims model_offset + pin_base",
            'damage flags 6 (Halo 4) / 8194': "the Carbine slug's: can cause headshots (Halo 4's bit 1) + ignore seat scale",
            'detonation timer starts (when at rest)': "the bolt never rests (no detonation): the clone's kept",
            'damage reporting type forerunner rifle': "no Halo 2 value: the kill feed only (the Carbine's enums)",
        },
    },
    'field_audit_combined': {
        'source_kit': 'H4EK',
        'source': {'projectile': (SW + r'\projectiles\storm_forerunner_rifle_combined.projectile',
                                  r'objects\weapons\pistol\storm_stasis_pistol\projectiles\storm_stasis_pistol_bolt.projectile'),
                   'damage_effect': (SW + r'\projectiles\damage_effects\storm_forerunner_rifle_combined.damage_effect',
                                     r'objects\weapons\rifle\storm_covenant_carbine\projectiles\storm_covenant_carbine_bullet.damage_effect')},
        'target': {'projectile': (PJC, BS + r'\projectiles\boltshot_bolt.projectile'),
                   'damage_effect': (DM + r'\light_rifle_combined.damage_effect', CC + r'\damage_effects\carbine_slug.damage_effect')},
    },

    'collision': {
        'donor': CC + r'\covenant_carbine',
        'port': LR + r'\light_rifle',
        'src': r'covenant_carbine\collision\collision.jms',
        'out': LR + r'\collision\light_rifle.jms',
        'port_render_jms': LR + r'\render\light_rifle.jms',
        'donor_render_jms': r'covenant_carbine\render\covenant_carbine_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
    },

    # step 7 -- the HUD: a clone of the BATTLE RIFLE's (the yardstick's: its 197 x 34 meter is 36 rounds, its plate box
    # rifle-sized, its 2x scope -- the Suppressor's HUD donor). THE METER: Halo 4's own art (ui\hud\weapons\forerunner\
    # forerunner_rifle: three strips, top POINTED, middle / bottom square, 12 columns; a column = one 3-round burst) --
    # 3 rows of 12 counted DOWN EACH COLUMN (h2_port_meter `column_major` + `h3_rows`, new opt-ins, proof lr1). One
    # sequence: the Balanced magazine is 36 too (the BR ratio x1)
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\battle_rifle_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'lightrifle_meter',
        'donor_hud': r'ui\hud\battle_rifle',
        'port_hud': r'ui\hud\lightrifle',
        'weapon': WP,
        'rounds': 36, 'rows': 3, 'column_major': True,
        'canvas': (197, 34), 'tick_w': 10,
        # BOOT 1 (user: 'not all parts are the same shape; it is 3 rows of 24, not 3 of 12'): the CUI sprite is 106 px
        # wide (7-px pips, 2-px gaps) -- pip_w 14 took one and a half pips a tick. One pip (the middle strip's square)
        # for every row, pip_w 7
        'tick_art': {'h3': (H4 + LRUI + 'ammo_lightrifle_middle', 0), 'pip_w': 7, 'h': 8},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\lightrifle_backpack',
        'backpack_size': (62, 30),
        'model_3p': LR_JMS,
        'preview': 'lightrifle_meter_preview.png',
    },
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\battle_rifle_bkd',
        'other': NEW_HUD + r'\backgrounds\smg_bkd',
        'name': 'lightrifle_bkd',
        'hud': r'ui\hud\lightrifle',
        'model_3p': LR_JMS,
        'fallback_box': (105, 191, 5, 34),
        'stretch': 1.4,
    },

    # Halo 4's crosshair, read off its CUI screen (ui\hud\weapons\forerunner\forerunner_rifle\forerunner_rifle.cui_screen,
    # h4_cusc_dump overlay 0; Halo 1's reading, boot 1 'crosshair is good'): four `outer_l` corners 16 x 8 at opacity
    # 0.85 -- top_left (-22, -14), top_right (6.5, -14) flip x, bottom_left (-22, 7) flip x, bottom_right (6.5, 7) --
    # and `inner` top (-8, -8) / bottom (-8, 0) flip y at 0.6. The side / chip ticks are opacity 0 at rest and
    # shown while ZOOMED (`scope` images, lightrifle_scope_marks). SIZE: C1's px_per_unit 1.343
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 16,                 # the BR HUD clone's crosshair (the Suppressor's)
        'name': 'lightrifle_reticle',
        'hud': r'ui\hud\lightrifle',
        'px_per_unit': 1.343,
        'h4_art': r'ui\hud\weapons\forerunner\forerunner_rifle\bitmap',
        'layout': [('outer_l', -22, -14, 16, 8, False, False, 0.85),
                   ('outer_l', 6.5, -14, 16, 8, True, False, 0.85),
                   ('outer_l', -22, 7, 16, 8, True, False, 0.85),
                   ('outer_l', 6.5, 7, 16, 8, False, False, 0.85),
                   ('inner', -8, -8, 16, 8, False, False, 0.6),
                   ('inner', -8, 0, 16, 8, False, True, 0.6)],
        'preview': 'lightrifle_reticle_preview.png',
    },
    # THE SCOPE (redone 2026-12-29, user: 'they all look bad right now'): Halo 4's whole scope screen, 20 polyart layers with
    # their own tint and opacity, the black vignette over them (how they add up: h4_polyart_scope's docstring, measured):
    #   python h4_polyart_scope.py "<SRC>scope" ui\hud\weapons\forerunner\forerunner_rifle\forerunner_rifle_scope.cui_screen
    #     --cui --xform 1.039,1.0,0,-117.5
    # FITTED to the user's zoomed 1080p screenshot (HCEEK data\weapons\light rifle\scope\h4_zoom1.png): x 1.0389, y 1.0008,
    # 117.6 px up, 0.4 px across, match 0.854 -- the same camera as the Incineration Cannon's and the Binary Rifle's. Colours
    # against the same shot 4 / 1 / 2 levels off (R / G / B). The first picture had two thirds of its triangles missing and one
    # flat orange. The LEFT and RIGHT halves (960 x 1080 screen px = 859 x 967 bitmap px at 1.117) on the BR HUD's left / right
    # zoom widgets, registered at their top-left corner (offsets in `numbers`); every other BR zoom widget blank
    'scope': {
        'rel': NEW_HUD + r'\scope_masks',
        'donor': NEW_HUD + r'\scope_masks\battle_rifle_scope_mask',
        'name': 'lightrifle_scope_blank',
        'hud': r'ui\hud\lightrifle.new_hud_definition',
        'widgets': ('scope_mask', 'left_crosshair', 'right_crosshair', 'bottom_crosshair', 'top_crosshair', '2x',
                    'distance_meter'),
        'size': (8, 8),
        'art': {'images': [
                    {'widget': 'left_crosshair', 'name': 'lightrifle_scope_l', 'png': SRC + r'scope\scope_rgba.png',
                     'box': (0, 0, 960, 1080), 'screen_px': 1.117, 'gradient': SCOPE_RGB},
                    {'widget': 'right_crosshair', 'name': 'lightrifle_scope_r', 'png': SRC + r'scope\scope_rgba.png',
                     'box': (960, 0, 1920, 1080), 'screen_px': 1.117, 'gradient': SCOPE_RGB},
                    # the crosshair's side brackets, there only while zoomed: the end state of the CUI's `sniper_zoom_in` (at
                    # rest their opacity is 0; missing until the user's Halo 4 / Halo 2 pair of 2026-12-29). `scope_mask` is gated
                    # to both zoom levels and drawn before the scope halves: their red wash tints it like the crosshair
                    {'widget': 'scope_mask', 'name': 'lightrifle_scope_marks', 'size': (180, 72), 'px_per_unit': 1.343, 'rgb': (0, 0, 202),
                     'layout': [(H4_ART + 'side', -59, -15, 32, 16, False, False, 0.55),
                                (H4_ART + 'side', 28, -15, 32, 16, True, False, 0.55),
                                (H4_ART + 'chip_lg', -48, -19, 16, 16, False, False, 0.8),
                                (H4_ART + 'chip_lg', 33, -19, 16, 16, True, False, 0.8),
                                (H4_ART + 'chip_sm', -56, -18, 16, 16, False, False, 0.5),
                                (H4_ART + 'chip_sm', 41, -18, 16, 16, True, False, 0.5)]}],
                'shaders': {'scope_mask': r'ui\hud\shaders\widget_simple_flash_red',       # the crosshair's
                            'left_crosshair': r'ui\hud\lightrifle_scope_frame',
                            'right_crosshair': r'ui\hud\lightrifle_scope_frame'}},
    },

    # step 8 -- the pickup icon at the reserved U+E14D by the H2 ICON RULE (untinted, Bungie's 160 x 62), and the messages
    # (the Carbine's cc_* -> lr2_*, the Needle Rifle's names list)
    'glyph': {
        'box': (160, 62),
        'model_3p': LR_JMS,
        'tif': 'lightrifle_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's (a dense H4 mesh)
    },
    'messages': {
        'donor_prefix': 'cc', 'donor_icon': '&carbine',
        'donor_name': 'Covenant Carbine', 'port_name': 'LightRifle',
        'names': [('a Covenant Carbine', 'a LightRifle'), ('rounds for Carbine', 'rounds for LightRifle'),
                  ('round for Carbine', 'round for LightRifle')],
        'weapon': WP,
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (C1-C3's route): Halo 4's OWN FP animations (the Foundry dump
    # out\h4_fp\storm_fp_forerunner_rifle.json, Halo 1's C4: 25 animations), the arms RE-SOLVED onto Halo 2's masterchief,
    # the Dervish re-posed with the SAW's three rules from the start; C1's pin_base. Seeded from Bungie's H2 CARBINE
    # graphs (the donor's: rifle / cb, both species 17 animations, melee 2 on both). Halo 4 has ONE fire animation set
    # for both modes (fire_1 var1 / var2, 19 frames, one a burst): fire_1:var1 / var2 for barrel 0, and Halo 2's
    # `fire_2` (the second barrel's, the Boltshot's / the BR's fire_2:var1) from fire_1:var1. Not reproduced:
    # ready_initial, first_time_pickup, sprint / jump / land / fall / acceleration_screens (no Halo 2 slot)
    'fp_anims': {
        # the FP position (the DMR's rule: arms and gun together, the weapon field 0): Halo 1's C4 boot 1 ('down 2
        # units') -- an observation to check on boot 1
        # BOOT 1 (user): 'lower first person position by 1 unit' -> -0.03
        'model_offset': (0.0, 0.0, -0.03),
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
                ('first_person:fire_1:var1', 'first_person:fire_2'),
                ('first_person:reload_empty', 'first_person:reload_empty'),
                ('first_person:reload_full', 'first_person:reload_full'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_1'),
                ('first_person:melee_strike_2', 'first_person:melee_strike_2'),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        # C2 RULE (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species alike -- melee 1 0.97 deg,
        # melee 2 0.73 / 0.004 wu, posing var2 5.0 deg, reload_empty 1.27, reload_full 5.15 / 0.009 wu, throw_grenade
        # 1.25 off idle's first frame -> their last 8 frames eased onto it (ready 0.13 deg, fire 0.05: no seam)
        'end_into': {a: ('first_person:idle', 0, 8) for a in (
            'first_person:melee_strike_1', 'first_person:melee_strike_2', 'first_person:posing:var2',
            'first_person:reload_empty', 'first_person:reload_full', 'first_person:throw_grenade')},
        # Halo 4's FRAME events (its .frame_event_list) and one sound per Halo 4 cue at its frame (the SAW's rule)
        'source_events': {'cues': {
            'first_person:ready': [('lr_ready', 0)],
            'first_person:melee_strike_1': [('lr_melee1', 0)],
            'first_person:melee_strike_2': [('lr_melee2', 0)],
            'first_person:reload_empty': [('lr_reload', 0)],
            'first_person:reload_full': [('lr_reload', 0)],
            'first_person:posing:var1': [('lr_pose1', 0)],
            'first_person:posing:var2': [('lr_pose2', 0)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\rifle\fp_light_rifle',
                'seed': r'objects\characters\masterchief\fp\weapons\rifle\fp_covenant_carbine\fp_covenant_carbine'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\rifle\fp_light_rifle',
                'seed': r'objects\characters\dervish\fp\weapons\rifle\fp_covenant_carbine\fp_covenant_carbine',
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
                        ('first_person:reload_empty', {'in': 10, 'out': 10}),
                        ('first_person:reload_full', {'in': 10, 'out': 10}),
                        ('first_person:melee_strike_1', {'in': 6, 'out': 8}),
                        ('first_person:melee_strike_2', {'in': 6, 'out': 8}),
                        ('first_person:throw_grenade', {'in': 8, 'out': 8}),
                        ('first_person:ready', {'out': 8}),
                        ('first_person:put_away', {'in': 3}))})}},
        },
        'weapon_dir': LR + r'\fp_light_rifle',
    },

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`, C1-C3's), the player bank
    # homing_rifle_player (Halo 1's C4 events). THE FIRE (Halo 1's boot-1 finding): the fire event's real sounds sit
    # behind a SWITCH of two blends -- blend 0x016f8196 (the per-round set: random 0x243a38a5, the blend's randoms
    # 0x24703240 / 0x25a3b2c9, the crack 0x312206ad: Halo 1's lr_fire) and blend 0x286f00ae (heavier, 2.2-3.2 s
    # layers: randoms 0x02cce38e / 0x290abf0d / 0x33255688 + sound 0x3dcef1e9) = THE SCOPED SHOT's own (Halo 1 never
    # ported it). One sound per Halo 4 cue (the frame_event_list): ready @0, melee 1 / 2 @0, both reloads the
    # reload_empty foley @0, posing var1 idle_b part 1 @0 / part 2 @60, var2 idle_a part 1 @0 / part 2 @65 (each pair
    # folded into one sound: the seed's six slots). Flyby:
    # Halo 4's whizby SMALL on the bolt, LARGE on the scoped shot; impact C3's (the bolt's look is C3's)
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\light_rifle_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'lightrifle'),
        'audio_key': 'LightRifle',
        'wwise_bank': 'homing_rifle_player',
        'h4_bank': {
            'lr_fire': ['obj_243a38a5', 'obj_24703240', 'obj_25a3b2c9', 'obj_312206ad'],
            'lr_fire_lod': ['obj_243a38a5'],
            'lr_scoped_fire': ['obj_02cce38e', 'obj_290abf0d', 'obj_33255688', 'obj_3dcef1e9'],
            'lr_scoped_fire_lod': ['obj_02cce38e'],
            'lr_dryfire': ['play_wea_light_rifle_player_dry_fire_empty'],
            'lr_ready': ['play_wea_lightrifle_ready'],
            'lr_melee1': ['play_wea_lightrifle_melee_1'],
            'lr_melee2': ['play_wea_lightrifle_melee_2'],
            'lr_reload': ['play_npc_storm_fp_forerunner_rifle_foley_first_person_reload_empty'],
            # the Carbine seed graph has SIX sound slots for eight cues: each posing pair FOLDED into one sound at frame
            # 0, part 2 at its own frame (60 / 65 at 30 fps; h2_port_sounds `~` delay, new opt-in)
            'lr_pose1': ['play_wea_lightrifle_idle_b_part_1', 'play_wea_lightrifle_idle_b_part_2~2.0'],
            'lr_pose2': ['play_wea_lightrifle_idle_a_part_1', 'play_wea_lightrifle_idle_a_part_2~2.166667'],
            'lr_zoom_in': ['play_weapons_storm_homing_rifle_player_zoom_in'],
            'lr_zoom_out': ['play_weapons_storm_homing_rifle_player_zoom_out'],
            'lr_drop': ['play_wea_drop_rifle_shotgun_nonplayer'],
            'lr_flyby': ['play_proj_forerunner_whizby_small@proj_forerunner_whizby_small'],
            'lr_flyby_large': ['play_proj_forerunner_whizby_large@proj_forerunner_whizby_large'],
            'lr_impact': ['play_wea_plasma_impact_dirt@plasma_impact_generic',
                          'play_wea_forerunner_impact_generic@forerunner_impact_sweetener']},
        'sounds': {'lr_fire': ('lr_fire', 'weapon_fire'), 'lr_fire_lod': ('lr_fire_lod', 'weapon_fire'),
                   'lr_scoped_fire': ('lr_scoped_fire', 'weapon_fire'),
                   'lr_scoped_fire_lod': ('lr_scoped_fire_lod', 'weapon_fire'),
                   'lr_dryfire': ('lr_dryfire', 'weapon_empty'),
                   'lr_ready': ('lr_ready', 'weapon_ready'),
                   'lr_melee1': ('lr_melee1', 'weapon_melee'), 'lr_melee2': ('lr_melee2', 'weapon_melee'),
                   'lr_reload': ('lr_reload', 'weapon_reload'),
                   'lr_pose1': ('lr_pose1', 'weapon_animation'), 'lr_pose2': ('lr_pose2', 'weapon_animation'),
                   'lr_zoom_in': ('lr_zoom_in', 'weapon_ready'), 'lr_zoom_out': ('lr_zoom_out', 'weapon_ready'),
                   'lr_drop': ('lr_drop', 'object_impacts'),
                   'lr_flyby': ('lr_flyby', 'projectile_flyby'), 'lr_flyby_large': ('lr_flyby_large', 'projectile_flyby'),
                   'lr_impact': ('lr_impact', 'projectile_impact')},
        'repoint_fx': [(r'sound\weapons\boltshot_port\bs_fire', 'lr_fire'),
                       (r'sound\weapons\boltshot_port\bs_fire_lod', 'lr_fire_lod')],
        'repoint_weapon': [(r'sound\weapons\beam_rifle\beam_rifle_zoom_in', 'lr_zoom_in'),
                           (r'sound\weapons\beam_rifle\beam_rifle_zoom_out', 'lr_zoom_out')],
        'repoint_tags': [(FX + r'\light_rifle_scoped_fire.effect', r'sound\weapons\boltshot_port\bs_fire', 'lr_scoped_fire'),
                         (FX + r'\light_rifle_scoped_fire.effect', r'sound\weapons\boltshot_port\bs_fire_lod', 'lr_scoped_fire_lod'),
                         (PJ, r'sound\weapons\boltshot_port\bs_flyby', 'lr_flyby'),
                         (PJC, r'sound\weapons\boltshot_port\bs_flyby', 'lr_flyby_large'),
                         (FX + r'\light_rifle.material_effects', r'sound\weapons\covenant_carbine\carbine_drop', 'lr_drop'),
                         (FX + r'\light_rifle.material_effects', r'sound\weapons\covenant_carbine\carbine_drop_soft', 'lr_drop'),
                         (FX + r'\light_rifle.material_effects', r'sound_remastered\weapons\impacts_riccs\cov_carbine_imp', 'lr_drop'),
                         (FX + r'\light_rifle_bolt.material_effects', r'sound\weapons\boltshot_port\bs_drop', 'lr_drop'),
                         (FX + r'\light_rifle_bolt.material_effects', r'sound\weapons\boltshot_port\bs_impact', 'lr_impact')],
        # the Carbine seed's 6 references (both species) onto the port's FP sounds
        'graph_sounds': (('carbine_posing1', 'lr_pose1'), ('carbine_posing2', 'lr_pose2'),
                         ('carbine_posing3', 'lr_melee1'), ('melee_2nd_hit', 'lr_melee2'),
                         ('ready', 'lr_ready'), ('reload_empty', 'lr_reload')),
        'graph_sound_dir': r'sound\weapons\covenant_carbine' + '\\',
        # BOOT 1 (user: 'firing volume needs to be reduced quite a bit'): fire / scoped fire -6 dB against the default -3
        # (`gain` is the absolute gain base, C2's note)
        'gain': {'lr_fire': -9.0, 'lr_fire_lod': -9.0, 'lr_scoped_fire': -9.0, 'lr_scoped_fire_lod': -9.0},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_lightrifle_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_lightrifle_graphs_before_sounds',
    },
    # BORROWED sounds kept ON PURPOSE (port_sound_refs prints them KEEP)
    'sound_keeps': {r'sound\weapons\covenant_carbine\carbine_ammo_pickup':
                    "Halo 4's pickup event (homing_rifle_ammo_pickup) is in no MCC bank (Halo 1's C4 keep)"},

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (36, 108)},
    'residency': {'levels': 'all', 'placements': False},
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_forerunner_rifle',
                       'donor_weapon': CC + r'\covenant_carbine'},
}


# ------------------------------------------------------------------------------------------------- the impact repoint
# C2's / C3's trick: the bolt's material effects (a clone of the Boltshot bolt's) name the Boltshot's impact (48
# materials) and fizzle (5). Both old paths are one length, both new paths are one length: every record takes the new
# length and each pooled string is replaced by name; tool.exe proves the reference list, else the tag is put back.
#     python ports_h2\lightrifle.py --repoint-impacts        (after h2_port_weapon; a re-run says 'already')
IMPACTS = [(BSFX + r'\boltshot_impact', FX + r'\light_rifle_impact'),
           (BSFX + r'\boltshot_fizzle', FX + r'\light_rifle_fizzle')]


def repoint_impacts():
    import struct
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_tagfield as tf
    import h2_tagref
    path = _os.path.join(h2_tagref.H2EK, 'tags', FX + r'\light_rifle_bolt.material_effects')
    before = h2_tagref.references(path)
    if not any(r == ('effe', old) for old, _new in IMPACTS for r in before):
        print('   light_rifle_bolt.material_effects   impacts already repointed')
        return
    olds = set(len(o) for o, _n in IMPACTS)
    news = set(len(n) for _o, n in IMPACTS)
    assert len(olds) == 1 and len(news) == 1, 'the trick needs one old and one new length'
    old_len, new_len = olds.pop(), news.pop()
    data = open(path, 'rb').read()
    recs = h2_tagref.records(data, old_len, 'effe')
    at = sorted((a, old, new) for old, new in IMPACTS for a in h2_tagref.pooled(data, old))
    want_count = sum(before.count(('effe', old)) for old, _n in IMPACTS)
    # pair the records, in file order, with tool's same-length `effe` references, in its order (C3's: other stock
    # impacts may share the old length), resize only the ones naming an old path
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
    print('   light_rifle_bolt.material_effects   %d impact / fizzle references repointed (tool-verified)' % len(at))


def flags1():
    """Barrel 1's flags 3584 -> 3588 (bit 2, 'can fire with partial ammo'). The run is found by barrel 1's flags + the
    zero rate after them (unique once barrel 0's rate is 30); kept only if tool's export then differs from before in
    barrel 1's flags line alone (the CDATA number 3584 -> 3588), else the tag is put back."""
    import re
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_tagfield as tf
    path = _os.path.join(tf.H2EK, 'tags', WP)
    old, new = bytes.fromhex('000e0000' + '00' * 8), bytes.fromhex('040e0000' + '00' * 8)
    d = open(path, 'rb').read()
    flags = lambda x: re.findall(r'name="flags" type="long flags"><!\[CDATA\[\s*(\d+)', x)
    if d.count(new) == 1 and d.count(old) == 0:
        print('   light_rifle.weapon   barrel 1 flags already 3588')
        return
    if d.count(old) != 1:
        raise SystemExit('barrel 1 flags run found %d times' % d.count(old))
    before = tf.export(path)
    open(path, 'wb').write(d.replace(old, new))
    after = tf.export(path) or ''
    strip = lambda x: re.sub(r'<!\[CDATA\[.*?\]\]>', '', x, flags=re.S)
    if flags(after) != ['3584', '3588'] or flags(before) != ['3584', '3584'] or strip(before) != strip(after):
        open(path, 'wb').write(d)
        raise SystemExit('tool.exe disagrees (%s -> %s) -- put back' % (flags(before), flags(after)))
    print('   light_rifle.weapon   barrel 1 flags 3584 -> 3588 (tool: that line only)')


if __name__ == '__main__':
    import sys as _sys
    if '--repoint-impacts' in _sys.argv:
        repoint_impacts()
    if '--flags1' in _sys.argv:
        flags1()

# ------------------------------------------------------------------------------------------------- DONE 2026-12-16
# Four boots, CLASSIC, every point confirmed by the user: Outskirts boot 1 (Original: THE ZOOM SWITCHES BARRELS -- burst
#   unzoomed, one 3-round shot zoomed; Marine trade), The Arbiter boot 2 (BALANCED; Armed Elite / Grunt + trades; the
#   boot-1 fixes), Outskirts boot 3 (Armed Jackal shieldless / Brute / Drone at share 1; the brighter glow), Quarantine
#   Zone boot 4 (Armed Flood / Sentinel at share 1).
# Closing checks (boot 4's built Quarantine Zone): port_refs_audit 0 problems (own bolt / combined / trigger damage,
#   melee GLOBAL); port_sound_refs all OWN + KEEP carbine_ammo_pickup; port_volume #fire -9.18, rest -3.18, headroom
#   3.18 dB; check 10 (C2 flash clone, FP + 3P systems); glyph U+E14D captured (port_glyphs --capture --game halo2);
#   resident (palette in all 13). 4b re-run: list 2 = 0 in all five tags but the weapon's 'old message index' by name
#   (the port's own lines); bounding radius 0 / rider transfer 0.5 written after boot 4 (not in a boot: inert in play).
#   5b: reports/h2_lightrifle_5b.txt (burst 82 dps vs the BR's 90; scoped hand-corrected). Fire rule k 1.0577 on the
#   scoped shot by hand. Catalog 24 rows (2ea84ef). lr_dryfire is built but unreferenced (the Carbine names no empty
#   effect). Not rebuilt into the 13 levels (the batched rebuild: the user's go).
