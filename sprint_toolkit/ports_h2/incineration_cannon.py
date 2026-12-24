r"""Incineration Cannon into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C9, "Step 17") -- the LAST Halo 2 port, alone (started
2026-12-24). The route: ports_h2/railgun.py (a two-handed Halo 4 gun on Halo 2's ROCKET LAUNCHER) and binary_rifle.py (a
Forerunner body stand-in, a glow with a firing flare, the polyart scope), section by section; Halo 1's port
(ports_h1/incineration_cannon.py) for the source's traps.

STEP 4a (user 2026-12-24; h2_ic_ttk_4a.py, reports/h2_incineration_cannon_4a.md): the ROCKET ratio per part. THE CLUSTER
(user): B, bouncing bomblets thrown by the burst effect 0.2 s after the burst; fallback A, burst on contact.

HALO 4: trigger latch (0 / -1), magazine 1 (4 / 6), recovery 0.8, error 0, one zoom 1.8x, aim 5 / 60 10 / 25, strike_melee.
SHELL 21 wu/s flat, range 175: impact 200 (collision) + burst 40..240 explosion_large 0.75 -> 2.0 (core 0.75, accel 3).
BOMBLET x5 (effect event 6, delay 0.2 s, velocity 5, cone ~33 deg): 5 -> 6 wu/s, gravity x5, range 7, timer 0.6 - 1.0,
minimum velocity 3, friction 0.1 / 0.1, never bounces off units; impact 200 on touch + 30..120 explosion_large 0.61 ->
1.25 (core 0.6, accel 2.5).
"""
import os as _os

IC = r'objects\weapons\support_high\incineration_cannon'      # the port's folder (H2EK)
SW = r'objects\weapons\support_high\storm_forerunner_incineration_launcher'   # the source's (H4EK)
RL = r'objects\weapons\support_high\rocket_launcher'          # the weapon donor + yardstick
RLFX = r'effects\objects\weapons\support_high\rocket_launcher'
FX = r'effects\objects\weapons\support_high\incineration_cannon'   # the reserved effects folder
H4 = 'h4:'                                                    # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_forerunner_incineration_launcher.render_model'
SBM = SW + r'\bitmaps\storm_forerunner_incineration_launcher_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
SRC = H2EK + r'\data' + '\\' + IC + r'\source' + '\\'         # prepared PNGs
WP = IC + r'\incineration_cannon.weapon'
DM = IC + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
FC = r'objects\weapons\support_high\flak_cannon'              # the shell / bomblet donor: the Fuel Rod's glowing bolt (B5's route)
FCFX = r'effects\objects\weapons\support_high\flak_cannon'
SSFX = r'effects\objects\weapons\rifle\scattershot'           # C5's Forerunner FP flash (local, one tick)
SH = IC + r'\projectiles\ic_shell'                            # the shell: projectile, model, render model
BO = IC + r'\projectiles\ic_bomblet'                          # the bomblet
HUD = r'ui\hud\incineration_cannon.new_hud_definition'
# Forerunner hardlight orange (the Binary Rifle's / Halo 1's approved value); Halo 4's own light colour (fx\parts\muzzle_flash_1p,
# projectile .cheap_light `color` function BGRA 00 12 ff ff)
ORANGE = (1.0, 0.45, 0.2)
H4_LIGHT = (1.0, 0.071, 0.0)
# the render model's 15 nodes (b_gun root) -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'low_hinge', 'r_bk_knob', 'l_low_flap', 'l_fr_top_flap', 'cylinder_a', 'r_bk_top_flap', 'l_bk_top_flap',
       'cylinder_b', 'r_fr_top_flap', 'r_cylinder', 'l_cylinder', 'r_low_flap', 'cylinder_c', 'l_bk_knob')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)


PORT = {
    'order': 21,
    'wave': 'C9',
    'name': 'Incineration Cannon',
    'source': 'Halo 4',
    'status': 'in progress',
    'source_tag': 'objects\\weapons\\support_high\\storm_forerunner_incineration_launcher\\storm_forerunner_incineration_launcher',
    'reservations': {
        'message_prefix': 'ic2',
        'glyph': 0xE152,
        'weapon_dir': 'objects\\weapons\\support_high\\incineration_cannon',
        'effects_dir': 'effects\\objects\\weapons\\support_high\\incineration_cannon',
        'fp_graph': 'weapons\\support_high\\fp_incineration_cannon\\fp_incineration_cannon',
        'hud': 'ui\\hud\\incineration_cannon',
        'hud_bitmap_prefix': 'incineration_cannon_',
        'sound_dir': 'sound\\weapons\\incineration_cannon_port',
    },
    # PROPOSED (h2_phase0/h2_phase0_yardsticks.md): same block shape as the port (magazines,
    # barrels) -- the expensive byte edit is a block insert; fields are cheap
    'donor': {'weapon': 'objects\\weapons\\support_high\\rocket_launcher\\rocket_launcher', 'message_prefix': 'rl',
              'why': 'rocket-launcher type, 1.8x zoom already, latch-rocketlauncher -> latch, magazine 2 -> 1'},
    'yardstick': {
        'pick': 'Rocket Launcher',
        'reason': ("user, step 4a 2026-12-24 (reports/h2_incineration_cannon_4a.md, h2_ic_ttk_4a.py): the ROCKET ratio per "
                   "part, Halo 1's pick -- shell impact 200 x 150/200 = 150, burst 240 x 200/240 = 200 (350 a direct hit = "
                   "Halo 2's own rocket), radius 0.75 x 1.0/0.9 = 0.833, 2.0 x 2.0/2.5 = 1.6; a bomblet 150 on touch + 100, "
                   "0.678 -> 1.0; magazine 1 (4 / 8), recovery x1, reload x5.0 s / 116 fr = 3.88 s, speed x1 (final 20 / "
                   "20), autoaim range 45. THE CLUSTER (user): B, bouncing bomblets thrown by the burst effect, bursting "
                   "below a minimum speed or at 7 wu, at once on a unit; fallback A, burst on contact. The bomblet's touch "
                   "impact kept (Halo 4's rule). Not taken: the Fuel Rod ratio (560 a hit), Halo 4's own as Balanced"),
        'candidates': {
            'provisional': 'Rocket Launcher',
            'alternatives': ['Flak Cannon'],
            'direct': 'none',
            'peers': ['Rocket Launcher', 'Flak Cannon'],
            'why': "rocket-launcher type, 1 round, latch, 1.8x zoom (= H2 RL's exactly); cluster approximated (H1 pick)",
        },
    },
    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, 15 nodes;
    # regions default + knight_arm (the flaps over the front, not an arm: both kept, Halo 1's reading)
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': IC,
        'world': 'incineration_cannon', 'fp': 'fp_incineration_cannon',
        'materials': {'storm_forerunner_incineration_launcher_default_metal': 'incineration_cannon_body',
                      'storm_forerunner_incineration_launcher_default_glow': 'incineration_cannon_glow'},
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        # C5 RULE (Halo 4's shot marker can sit INSIDE the bore): primary_trigger at JMS x 17.04, the muzzle face at 20.94
        # (y +-0.88, z 4.74 .. 8.40, centre 6.57; the marker 6.70) -> 3.9 cm forward to the face, world and FP (Halo 1 lost
        # five boots to a flash buried in the barrel). No blind lift: calibrated in game
        'marker_offsets': {'primary_trigger': ((0.039, 0.0, 0.0), (0.039, 0.0, 0.0)),
                           'muzzle_flash': ((0.039, 0.0, 0.0), (0.039, 0.0, 0.0))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['incineration_cannon', r'incineration_cannon\fp_incineration_cannon'],
        'fine_weld': True,
        # C5 RULE (glow surfaces ride the body: z-fight) from the start
        'decal_lift': {'incineration_cannon_glow': 0.06},
    },

    # step 2 -- the Binary Rifle's route. THE BODY: no colour map ships -> Halo 1's approved stand-in (the control map's G x
    # albedo 0.396, A = the specular), copied to SRC; Halo 4's SIGNED DXN normal map. THE GLOW: Halo 4's si_color (1, 0.208,
    # 0) x15 has no map -> a flat map in the FLASH colour (255 / 184 / 90), tinted back to RED at rest by the shader (step 3)
    'textures': {
        'kind': 'h3',
        'rel': IC + r'\bitmaps',
        'shaders_dir': IC + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(SRC + 'ic_body_base.png', 'incineration_cannon', r'objects\weapons\rifle\smg\bitmaps\smg', 'color', (1024, 512)),
                    (H4 + SBM + 'storm_forerunner_incineration_launcher_default_normal.bitmap', 'incineration_cannon_bump',
                     r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'bump_snorm', (1024, 512)),
                    (SRC + 'ic_glow.png', 'incineration_cannon_glow', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     'color', (32, 32))],
        'shaders': [
            ('incineration_cannon_body', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': IC + r'\bitmaps\incineration_cannon_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': IC + r'\bitmaps\incineration_cannon_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': IC + r'\bitmaps\incineration_cannon'}),
            ('incineration_cannon_glow', r'objects\weapons\support_high\flak_cannon\shaders\flak_cannon_glowing', {
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon': IC + r'\bitmaps\incineration_cannon_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_illum': IC + r'\bitmaps\incineration_cannon_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_bump': IC + r'\bitmaps\incineration_cannon_bump'}),
        ],
        'report_rows': [(IC + r'\bitmaps\incineration_cannon_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },

    # step 3 -- h2_port_weapon.py: the ROCKET LAUNCHER's weapon and .model (its 3P graph stays Bungie's: C5 - C7). THE SHELL
    # and THE BOMBLET = two clones of the FUEL ROD's bolt (a glowing ball model + two light volumes + a trail + embers: B5's
    # route and Halo 1's C9 look), turned orange (`--look`). THE BURSTS = the fuel rod's banshee-bomb detonation (an energy
    # burst: flare, additive burst, smoke -- Halo 4's burst is an energy ball + flash + wisps, no human fireball), one clone
    # each in both detonation slots. THE CLUSTER = its own effect (`--cluster`: Bungie's mortar_emitter shape, a projectile
    # as an effect PART) in the shell's `impact effect` slot -- the slot Bungie's rocket bursts from, whose effect uses the
    # location `normal`. The damage: the rocket's impact and explosion clones (explosion_large: the 4a groups)
    'weapon': {
        'weapon': WP,
        'clones': [(RL + r'\rocket_launcher.weapon', WP),
                   (RL + r'\rocket_launcher.model', IC + r'\incineration_cannon.model'),
                   (RL + r'\damage_effects\rocket_launcher_trigger.damage_effect', DM + r'\incineration_cannon_trigger.damage_effect'),
                   (MAT + r'\rocket_launcher.material_effects', FX + r'\incineration_cannon.material_effects'),
                   (r'effects\generic_lights\muzzle_flash.light', FX + r'\incineration_cannon_muzzle_flash.light'),
                   (SSFX + r'\scattershot_fire.effect', FX + r'\incineration_cannon_fire.effect'),
                   (FC + r'\shaders\flak_bolt_luminous.shader', IC + r'\shaders\ic_bolt_luminous.shader'),
                   (r'effects\design\mortar_emitter\mortar_emitter.effect', FX + r'\ic_cluster.effect')]
                  + [row for pj, n, imp, exp in ((SH, 'ic_shell', 'ic_shell_impact', 'ic_shell_burst'),
                                                 (BO, 'ic_bomblet', 'ic_bomblet_impact', 'ic_bomblet_burst')) for row in (
                      (FC + r'\projectiles\flak_bolt\flak_bolt.projectile', pj + '.projectile'),
                      (FC + r'\projectiles\flak_projectile.model', pj + '.model'),
                      (FC + r'\projectiles\flak_projectile.render_model', pj + '.render_model'),
                      (RL + r'\damage_effects\rocket_launcher_impact.damage_effect', DM + '\\' + imp + '.damage_effect'),
                      (RL + r'\damage_effects\rocket_launcher_explosion.damage_effect', DM + '\\' + exp + '.damage_effect'),
                      (MAT + r'\flak_cannon.material_effects', FX + '\\' + n + '.material_effects'),
                      (FCFX + r'\flak_bolt_armed.effect', FX + '\\' + n + '_armed.effect'),
                      (FCFX + r'\flak_bolt.light_volume', FX + '\\' + n + '.light_volume'),
                      (FCFX + r'\flak_bolt_armed.light_volume', FX + '\\' + n + '_armed.light_volume'),
                      (FCFX + r'\flak_bolt.contrail', FX + '\\' + n + '.contrail'),
                      (r'effects\impact\explosion_large\banshee_bomb\detonation.effect', FX + '\\' + n + '_burst.effect'),
                      (FCFX + r'\flak_cannon_explosion.light', FX + '\\' + n + '_burst.light'))],
        # THE GLOW (C6's recipe): the map is the FLASH colour (255 / 184 / 90); self_illum_color a TRANSITION on the weapon's
        # `illumination`: at rest x (1, 0.29, 0.14) = Halo 4's RED (1, 0.21, 0.05), on a shot x1. BGR 24 4a ff
        'function_edits': [(IC + r'\shaders\incineration_cannon_glow.shader',
                            '01200000ffffff000000000000000000ffffff000000803f0000803f',
                            '02200300244affff0000000000000000ffffffff000000000000803f000000000000803f')],
        'string_id_fills': [(IC + r'\shaders\incineration_cannon_glow.shader', 'input name', 'animation properties', 0, 0,
                             'illumination')],
        'wiring': [
            (WP, 'hlmt', RL + r'\rocket_launcher', IC + r'\incineration_cannon', 'world model'),
            (IC + r'\incineration_cannon.model', 'mode', RL + r'\rocket_launcher', IC + r'\incineration_cannon',
             'the world render model', {'nth': 0}),
            (IC + r'\incineration_cannon.model', 'coll', RL + r'\rocket_launcher', IC + r'\incineration_cannon', 'the hull (step 5)',
             {'nth': 0}),
            (WP, 'mode', RL + r'\fp_rocket_launcher\fp_rocket_launcher', IC + r'\fp_incineration_cannon\fp_incineration_cannon',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', RL + r'\fp_rocket_launcher\fp_rocket_launcher', IC + r'\fp_incineration_cannon\fp_incineration_cannon',
             'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\support_high\fp_rocket_launcher\fp_rocket_launcher',
             r'objects\characters\masterchief\fp\weapons\support_high\fp_incineration_cannon\fp_incineration_cannon',
             "Master Chief FP graph: Halo 4's own"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\support_high\fp_rocket_launcher\fp_rocket_launcher',
             r'objects\characters\dervish\fp\weapons\support_high\fp_incineration_cannon\fp_incineration_cannon',
             "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'foot', MAT + r'\rocket_launcher', FX + r'\incineration_cannon', 'material effects (the weapon)'),
            (WP, 'nhdt', r'ui\hud\rocket_launcher', r'ui\hud\incineration_cannon', 'its own HUD (step 7)'),
            (WP, 'ligh', r'effects\generic_lights\muzzle_flash', FX + r'\incineration_cannon_muzzle_flash', 'the muzzle light'),
            (WP, 'proj', RL + r'\projectiles\rocket', SH, 'the shell (both barrels)', {'every': True}),
            (WP, 'effe', RLFX + r'\rocket_fire', FX + r'\incineration_cannon_fire',
             "firing effect (C5's Forerunner flash; both barrels)", {'every': True}),
            (WP, 'jpt!', RL + r'\damage_effects\rocket_launcher_trigger', DM + r'\incineration_cannon_trigger',
             'firing damage (both barrels)', {'every': True}),
            # Halo 4 swings strike_melee (the rocket smash_melee)
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee', r'objects\weapons\damage_effects\strike_melee',
             "melee: Halo 4's strike"),
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee_response',
             r'objects\weapons\damage_effects\strike_melee_response', "melee response: Halo 4's strike"),
        ] + [row for pj, n, imp, exp, what in ((SH, 'ic_shell', 'ic_shell_impact', 'ic_shell_burst', 'the shell'),
                                               (BO, 'ic_bomblet', 'ic_bomblet_impact', 'ic_bomblet_burst', 'the bomblet')) for row in (
            (pj + '.projectile', 'hlmt', FC + r'\projectiles\flak_projectile', pj, what + ': its model'),
            (pj + '.model', 'mode', FC + r'\projectiles\flak_projectile', pj, what + ': its render model'),
            (pj + '.render_model', 'shad', FC + r'\shaders\flak_bolt_luminous', IC + r'\shaders\ic_bolt_luminous', what + ': its glow shader'),
            (pj + '.projectile', 'foot', MAT + r'\flak_cannon', FX + '\\' + n, what + ': material effects (the explosion sound)'),
            (pj + '.projectile', 'effe', FCFX + r'\flak_bolt_armed', FX + '\\' + n + '_armed', what + ': embers, glow'),
            (pj + '.projectile', 'cont', FCFX + r'\flak_bolt', FX + '\\' + n, what + ': its trail'),
            (pj + '.projectile', 'effe', r'effects\impact\explosion_large\banshee_bomb\detonation', FX + '\\' + n + '_burst',
             what + ': the burst (air + ground)', {'every': True}),
            (pj + '.projectile', 'jpt!', FC + r'\damage_effects\flak_explosion', DM + '\\' + exp, what + ': burst damage'),
            (pj + '.projectile', 'jpt!', FC + r'\damage_effects\flak_impact', DM + '\\' + imp, what + ': impact damage'),
            (FX + '\\' + n + '_armed.effect', 'MGS2', FCFX + r'\flak_bolt', FX + '\\' + n, what + ': its glow (light volume)'),
            (FX + '\\' + n + '_armed.effect', 'MGS2', FCFX + r'\flak_bolt_armed', FX + '\\' + n + '_armed', what + ': its armed glow'),
            (FX + '\\' + n + '_burst.effect', 'ligh', FCFX + r'\flak_cannon_explosion', FX + '\\' + n + '_burst', what + ': burst light'))] + [
            # THE CLUSTER, in the shell's EMPTY impact effect slot
            (SH + '.projectile', 'effe', '', FX + r'\ic_cluster', 'the cluster: five bomblets 0.2 s after the burst', {'field': 'impact effect'}),
        ],
        # THE 3P LABEL: the RL's missile / rl -> the SNIPER's rifle / sr (the Railgun's, C7 boot 2: Elites hold it as a rifle,
        # Grunts keep the fuel rod's shoulder set by TEACH_TYPE)
        'string_ids': {'missile': 'rifle', 'rl': 'sr'},
        'string_ids_done': ('weapon name', 'sr'),
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response)', "every rifle's melee (Halo 4: strike_melee)"),
                   (r'objects\powerups\rocket_launcher_ammo\rocket_launcher_ammo', "the RL's ammo pickup (its rounds)"),
                   (RL + r'\rocket_launcher.model_animation_graph', "the .model's 3P weapon graph (the RL's nodes: animates none of the port's)"),
                   (r'effects\decals\bullet_holes\grenade_char', "the bursts' scorch (Bungie's)"),
                   (r'effects\objects\weapons\grenade\plasma_grenade\plasma_grenade_explosion (lens)', "the burst lights' flare (Bungie's)")],
    },

    # step 4 -- h2_port_numbers.py: Halo 4's OWN numbers (the ORIGINAL; Balanced = the 4a ratios in the catalog)
    'numbers': {
        'numbers': [
            # THE TRIGGER: the RL's latch-rocketlauncher (5: tap / track) -> latch (1), Halo 4's 0 / -1; no lock-on
            (WP, 'behavior', 'new triggers', 0, 0, 1),
            (WP, 'secondary barrel', 'new triggers', 0, 0, -1),
            (WP, 'secondary action', 'new triggers', 0, 0, 0),
            (WP, 'tracking type', '', 0, 0, 0),
            # THE MAGAZINE: Halo 4's 1 (4 / 6); reload time 0 = the FP animation drives it (the DMR's rule)
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 1),
            (WP, 'rounds reloaded', 'magazines', 0, 0, 1),
            (WP, 'rounds total initial', 'magazines', 0, 0, 4),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 6),
            (WP, 'reload time', 'magazines', 0, 0, 0.0),
            # recovery 0.8 and zoom 1.8 are the RL's own = Halo 4's; AIM Halo 4's 5 / 60, 10 / 25
            (WP, 'autoaim range', '', 0, 0, 60.0),
            (WP, 'firing noise', 'barrels', 0, 0, 2),
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # THE SHELL: 21 wu/s flat, no gravity, range 175; no guidance (the fuel rod's 6 deg/s), radius 0.1, danger radius 0
            # (B6 rule 2); flags: the fuel rod's ROBOTRON STEERING off
            (SH + '.projectile', 'initial velocity', '', 0, 0, 21.0),
            (SH + '.projectile', 'final velocity', '', 0, 0, 21.0),
            (SH + '.projectile', 'acceleration range', '', 0, 0, [0.0, 0.0]),
            (SH + '.projectile', 'maximum range', '', 0, 0, 175.0),
            (SH + '.projectile', 'detonation timer starts', '', 0, 0, 0),
            (SH + '.projectile', 'guided angular velocity (lower)', '', 0, 0, 0.0),
            (SH + '.projectile', 'guided angular velocity (upper)', '', 0, 0, 0.0),
            (SH + '.projectile', 'flags', '', 0, 1, 0),
            # THE BOMBLET: Halo 4's 5 -> 6 wu/s, gravity x5, range 7; its fuse 0.6 - 1.0 s set although B4 found that an
            # effect-made projectile runs none. MINIMUM VELOCITY 0.5, not Halo 4's 3: a bomblet thrown up near the vertical
            # slows to its sideways speed at the top of its arc (Halo 1's trap: 5 x sin 33 deg = 2.7 < 3 burst it in the air).
            # THE BOUNCE (the Brute Shot's response pair): default impact (detonate), potential bounce, never against units
            # (flags 2), always, 0 - 90 deg, any speed, Halo 4's friction 0.1 / 0.1
            (BO + '.projectile', 'initial velocity', '', 0, 0, 5.0),
            (BO + '.projectile', 'final velocity', '', 0, 0, 6.0),
            (BO + '.projectile', 'acceleration range', '', 0, 0, [0.0, 0.0]),
            (BO + '.projectile', 'maximum range', '', 0, 0, 7.0),
            (BO + '.projectile', 'minimum velocity', '', 0, 0, 0.5, {'anchor': ('maximum range', -4)}),
            (BO + '.projectile', 'timer', '', 0, 0, [0.6, 1.0], {'anchor': ('maximum range', -12)}),
            (BO + '.projectile', 'detonation timer starts', '', 0, 0, 0),
            (BO + '.projectile', 'air gravity scale', '', 0, 0, 5.0),
            (BO + '.projectile', 'water gravity scale', '', 0, 0, 5.0),
            (BO + '.projectile', 'guided angular velocity (lower)', '', 0, 0, 0.0),
            (BO + '.projectile', 'guided angular velocity (upper)', '', 0, 0, 0.0),
            (BO + '.projectile', 'flags', '', 0, 1, 0),
            (BO + '.projectile', 'response', 'material responses', 0, 1, 4),
            (BO + '.projectile', 'flags', 'material responses', 0, 1, 2),
            (BO + '.projectile', 'chance fraction', 'material responses', 0, 0, 1.0),
            (BO + '.projectile', 'between', 'material responses', 0, 0, [0.0, 90.0]),
            (BO + '.projectile', 'parallel friction', 'material responses', 0, 0, 0.1),
            (BO + '.projectile', 'perpendicular friction', 'material responses', 0, 0, 0.1),
            ] + [(pj + '.projectile', 'danger radius', '', 0, 0, 0.0) for pj in (SH, BO)] + [
            # THE DAMAGE: shell impact 200 (accel 1.5 = the RL's), burst 40..240 over 0.75 -> 2.0 (core 0.75, accel 3); a
            # bomblet's impact 200 on touch, burst 30..120 over 0.61 -> 1.25 (core 0.6, accel 2.5)
            (DM + r'\ic_shell_impact.damage_effect', 'damage lower bound', '', 0, 0, 200.0),
            (DM + r'\ic_shell_impact.damage_effect', 'damage upper bound', '', 0, 0, [200.0, 200.0]),
            (DM + r'\ic_bomblet_impact.damage_effect', 'damage lower bound', '', 0, 0, 200.0),
            (DM + r'\ic_bomblet_impact.damage_effect', 'damage upper bound', '', 0, 0, [200.0, 200.0]),
            ] + [(DM + '\\' + n + '.damage_effect', f, '', 0, 0, v) for n, vals in (
                    ('ic_shell_burst', (40.0, [240.0, 240.0], [0.75, 2.0], 0.75, 3.0)),
                    ('ic_bomblet_burst', (30.0, [120.0, 120.0], [0.61, 1.25], 0.6, 2.5)))
                 for f, v in zip(('damage lower bound', 'damage upper bound', 'radius', 'aoe core radius',
                                  'instantaneous acceleration'), vals)] + [
            # THE LIGHTS (C6 RULE: in no audit): Halo 4's own red-orange at the muzzle; the bursts orange, no longer than Halo 4's
            (FX + r'\incineration_cannon_muzzle_flash.light', 'diffuse upper bound', '', 0, 0, list(H4_LIGHT)),
            (FX + r'\incineration_cannon_muzzle_flash.light', 'specular upper bound', '', 0, 0, list(H4_LIGHT)),
            ] + [(FX + '\\' + n + '_burst.light', f + ' upper bound', '', 0, 0, list(ORANGE))
                 for n in ('ic_shell', 'ic_bomblet') for f in ('diffuse', 'specular')] + [
            # the trails: the shell's orange; the bomblet's off (Halo 1's boot 8: the glowing ball alone)
            (FX + r'\ic_shell.contrail', f + ' bound', 'point states', i, 0, [1.0 - i] + list(ORANGE))
                 for i in (0, 1) for f in ('color lower', 'color upper')] + [
            (FX + r'\ic_bomblet.contrail', f + ' bound', 'point states', i, 0, [0.0, 0.0, 0.0, 0.0])
                 for i in (0, 1) for f in ('color lower', 'color upper')] + [
            # the glowing ball's shader (the fuel rod's green tint / glancing tint)
            (IC + r'\shaders\ic_bolt_luminous.shader', 'const color', 'parameters', 5, 0, list(ORANGE)),
            (IC + r'\shaders\ic_bolt_luminous.shader', 'const color', 'parameters', 6, 0, [1.0, 0.3, 0.08]),
            # the gun's glow (C6): the fuel rod glow clone's green emissive -> red, power 8
            (IC + r'\shaders\incineration_cannon_glow.shader', 'const color', 'parameters', 2, 0, [1.0, 0.21, 0.05]),
            (IC + r'\shaders\incineration_cannon_glow.shader', 'const value', 'parameters', 4, 0, 8.0),
        ],
        'skipped': [
            ("barrel rate (Halo 4's 30/s)", "the RL's 0 kept: a latch fires one shot a press, the recovery is the pace"),
            ('reload time', 'the FP animation drives it: the tag field 0'),
            ("Halo 4's bomblet minimum velocity 3", '0.5: a steep throw drops under 3 at the top of its arc'),
        ],
    },

    'firing_profile': {'from_game': 'Halo 4', 'from_map': 'halo4\\maps\\m020.map', 'from_weapon': 'objects\\weapons\\support_high\\storm_forerunner_incineration_launcher\\storm_forerunner_incineration_launcher', 'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}


# ------------------------------------------------------------------------------------------------- the cluster effect
# Bungie's mortar_emitter.effect (one location `root`, one event, ONE part = a projectile) rewritten as the cluster: the
# location `normal` (as rocket_detonation's: the slot's surface normal), the event 0.2 s late, FIVE parts = the bomblet at
# Halo 4's 5 wu/s in a 45 deg cone (Halo 4: a ring at pitch 45, noise inside a cone; Halo 2 has the cone only). A loose
# tag is depth-first: all part structs, then each part's pooled path. Proved by tool's export, else restored.
#     python ports_h2\incineration_cannon.py --cluster
CLUSTER = {'count': 5, 'delay': 0.2, 'velocity': 5.0, 'cone_deg': 45.0}


def cluster():
    import math
    import struct
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import ttk_common as tc
    tags = _os.path.join(H2EK, 'tags')
    src = open(_os.path.join(tags, r'effects\design\mortar_emitter\mortar_emitter.effect'), 'rb').read()
    rocket = open(_os.path.join(tags, r'effects\impact\explosion_large\rocket_launcher\rocket_detonation.effect'), 'rb').read()
    dst = _os.path.join(tags, FX + r'\ic_cluster.effect')
    old = open(dst, 'rb').read()
    # the string id of `normal`: rocket_detonation's second location (index b8 00 00, length 6 in the top byte)
    nid = struct.pack('<I', 0x060000B8)
    if rocket.count(nid) != 1 or b'forwardnormal' not in rocket:
        raise SystemExit("rocket_detonation's `normal` string id is not where it was measured")
    loc, ev, part = 0x98, 0xB0, 0x108
    path = src[part + 0x40:]
    if src[loc:loc + 8] != bytes.fromhex('4f050004') + b'root' or len(src) != 381 or path[-1:] != b'\0':
        raise SystemExit('mortar_emitter.effect is not the measured 381-byte tag')
    event = bytearray(src[ev:ev + 0x48])
    struct.pack_into('<ff', event, 8, CLUSTER['delay'], CLUSTER['delay'])
    struct.pack_into('<I', event, 0x18, CLUSTER['count'])
    p = bytearray(src[part:part + 0x40])
    struct.pack_into('<I', p, 0x14, len(BO))
    struct.pack_into('<fff', p, 0x1C, CLUSTER['velocity'], CLUSTER['velocity'], math.radians(CLUSTER['cone_deg']))
    head = bytearray(src[part - 16:part])
    struct.pack_into('<I', head, 8, CLUSTER['count'])
    out = (src[:loc] + nid + b'normal' + src[loc + 8:ev] + bytes(event) + bytes(head)
           + bytes(p) * CLUSTER['count'] + (BO.encode('latin-1') + b'\0') * CLUSTER['count'])
    open(dst, 'wb').write(out)
    try:
        v = dict((k, x) for k, (_t, x) in tc.flatten('H2EK', FX + r'\ic_cluster.effect').items())
        parts = [v.get('events/[0]/parts/[%d]/type' % i) for i in range(CLUSTER['count'])]
        ok = (v['locations/[0]/marker name'] == 'normal' and v['events/[0]/parts/#count'] == str(CLUSTER['count'])
              and set(parts) == {BO})
    except BaseException as e:
        ok, v = False, {'error': repr(e)[:300]}
    if not ok:
        open(dst, 'wb').write(old)
        raise SystemExit('the cluster did not read back, restored: %s' % list(v.items())[:12])
    for k in ('locations/[0]/marker name', 'events/[0]/delay bounds', 'events/[0]/parts/#count', 'events/[0]/parts/[4]/type',
              'events/[0]/parts/[4]/velocity bounds', 'events/[0]/parts/[4]/velocity cone angle'):
        print('   %-42s %s' % (k, v[k]))


# ------------------------------------------------------------------------------------------------- the look
# B5's recolour and resize (ports_h2/concussion_rifle.py: colour FUNCTIONS and size FUNCTIONS), on this port's clones:
# every green of the fuel rod's bolt and burst -> orange; the bomblet x0.5, its burst x0.75, the shell's burst x1.25
# (Halo 4's bounding estimates 3.98 : 2.39 wu). Re-run safe.
#     python ports_h2\incineration_cannon.py --look
HUE = 19.0
SIZES = {'ic_shell_burst.effect': (r'effects\impact\explosion_large\banshee_bomb\detonation.effect', 1.25),
         'ic_bomblet_burst.effect': (r'effects\impact\explosion_large\banshee_bomb\detonation.effect', 0.75),
         'ic_bomblet_armed.effect': (FCFX + r'\flak_bolt_armed.effect', 0.5),
         'ic_bomblet.light_volume': (FCFX + r'\flak_bolt.light_volume', 0.5),
         'ic_bomblet_armed.light_volume': (FCFX + r'\flak_bolt_armed.light_volume', 0.5)}


def look():
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_port_weapon
    import ports_h2.concussion_rifle as cr
    cr.RECOLOUR_TAGS = dict((FX + '\\' + n + s, HUE) for n in ('ic_shell', 'ic_bomblet')
                            for s in ('_armed.effect', '_burst.effect', '.light_volume', '_armed.light_volume'))
    print('recolour:')
    h2_port_weapon.byte_edits({'byte_edits': cr.recolour_rows()})
    print('resize:')
    for tag, (src, scale) in SIZES.items():
        cr.RESIZE_TAGS = {FX + '\\' + tag: src}
        h2_port_weapon.byte_edits({'byte_edits': cr.resize_rows(scale)})


if __name__ == '__main__':
    import sys as _sys
    if '--cluster' in _sys.argv:
        cluster()
    if '--look' in _sys.argv:
        look()
