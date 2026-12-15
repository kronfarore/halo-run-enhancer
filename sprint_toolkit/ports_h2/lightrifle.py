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
    'status': 'in progress',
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
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015)),
                           'muzzle_flash': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['light_rifle', r'light_rifle\fp_light_rifle'],
        'fine_weld': True,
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
                    (H4 + SBM + 'storm_forerunner_rifle_diff.bitmap', 'light_rifle_glow',
                     r'objects\weapons\rifle\shotgun\bitmaps\illum_sights', ('tint', ORANGE, 0), (1024, 512))],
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
                   + [(BSFX + '\\' + a, FX + '\\' + b) for a, b in CHAIN]),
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
            (WP, 'effe', r'effects\objects\weapons\rifle\covenant_carbine\firing', _f('light_rifle_fire.effect'),
             'firing effect, barrel 1', {'nth': 0}),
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


if __name__ == '__main__':
    import sys as _sys
    if '--repoint-impacts' in _sys.argv:
        repoint_impacts()
