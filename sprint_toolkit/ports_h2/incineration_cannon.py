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
BRFX = r'effects\objects\weapons\rifle\beam_rifle'             # soft flares and streaks (boot 1)
SSFX = r'effects\objects\weapons\rifle\scattershot'           # C5's Forerunner FP flash (local, one tick)
SH = IC + r'\projectiles\ic_shell'                            # the shell: projectile, model, render model
BO = IC + r'\projectiles\ic_bomblet'                          # the bomblet
HUD = r'ui\hud\incineration_cannon.new_hud_definition'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
SCF = r'ui\hud\incineration_cannon_scope_frame.shader'    # the scope picture's colours (widget_gradient_flash)
SCOPE_RGB = ((5, 0, 0), (255, 42, 3), (255, 139, 89))
ICUI = r'ui\hud\weapons\forerunner\forerunner_incineration_cannon\bitmap'   # Halo 4's CUI art
IC_JMS = H2EK + r'\data' + '\\' + IC + r'\render\incineration_cannon.jms'   # the mesh the HUD art is drawn from
NORMAL = '00200000%s000000000000000000%s00'                    # a widget_simple_flash colour function (C4's)
H4RL = r'objects\weapons\support_high\storm_rocket_launcher'  # the yardstick's Halo 4 twin
# Forerunner hardlight orange (the Binary Rifle's / Halo 1's approved value); Halo 4's own light colour (fx\parts\muzzle_flash_1p,
# projectile .cheap_light `color` function BGRA 00 12 ff ff; h4_effect_emitters.py --light)
ORANGE = (1.0, 0.45, 0.2)
H4_LIGHT = (1.0, 0.071, 0.0)
SFP = (r'objects\characters\storm_fp\weapons\support_high\fp_forerunner_incineration_launcher'
       r'\storm_fp_forerunner_incineration_launcher')
# the render model's 15 nodes (b_gun root) -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'low_hinge', 'r_bk_knob', 'l_low_flap', 'l_fr_top_flap', 'cylinder_a', 'r_bk_top_flap', 'l_bk_top_flap',
       'cylinder_b', 'r_fr_top_flap', 'r_cylinder', 'l_cylinder', 'r_low_flap', 'cylinder_c', 'l_bk_knob')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)

if __name__ == '__main__':          # `python ports_h2\incineration_cannon.py --cluster`: no parent package
    import sys as _s
    _s.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from ports_h2.binary_rifle import DROP     # the Halo 4 FP skeleton less what Halo 2's arms lack (every storm_fp graph's rig)


PORT = {
    'order': 21,
    'wave': 'C9',
    'name': 'Incineration Cannon',
    'source': 'Halo 4',
    'status': 'done',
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
                   (r'effects\objects\weapons\pistol\plasma_pistol\charging_bolt.effect', FX + r'\incineration_cannon_reload.effect'),
                   (FC + r'\shaders\flak_bolt_luminous.shader', IC + r'\shaders\ic_bolt_luminous.shader'),
                   (r'effects\design\mortar_emitter\mortar_emitter.effect', FX + r'\ic_cluster.effect'),
                   (r'sound\weapons\flak_cannon\flak_projectile_loop\flak_projectile_loop.sound_looping',
                    FX + r'\ic_projectile.sound_looping'),
                   (r'ui\hud\shaders\widget_gradient_flash.shader', r'ui\hud\incineration_cannon_scope_frame.shader')]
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
        # `illumination`: at rest x (1, 0.46, 0.22) = 255 / 84 / 20, on a shot x1. BGR 38 75 ff. BOOT 1 (user: 'I can't see
        # the red'): it was Halo 4's literal RED (1, 0.21, 0.05) = 255 / 53 / 13, darker than any glow approved so far
        # (Binary Rifle 255 / 113 / 51, Scattershot 255 / 115 / 25), on 1.3 % of the gun's FP pixels (the Binary Rifle's
        # 4.6 %; h2_fp_glow_view.py); Halo 4 draws it x15 with bloom. The illumination now falls over the RELOAD (step 4), so the gun stays
        # bright after the shot and fades to red: Halo 1's 'perfect' reload glow
        'function_edits': [(IC + r'\shaders\incineration_cannon_glow.shader',
                            '01200000ffffff000000000000000000ffffff000000803f0000803f',
                            '022003003875ffff0000000000000000ffffffff000000000000803f000000000000803f'),
                           # the scope frame's three colours (h4_polyart_scope --cui's fit: dark 5/0/0 -> orange 255/42/3 ->
                           # pale 255/139/89; BGR), both species; the flash one step off (the edit is only verified when its new bytes are unique)
                           (SCF, '00200000aa550000000000000000000095487d00', NORMAL % ('000005', '000005')),
                           (SCF, '00200000000091000000000000000000550b9f00', NORMAL % ('010005', '010005')),
                           (SCF, '00200000f07800000000000000000000a8377500', NORMAL % ('032aff', '032aff')),
                           (SCF, '002000000000ff000000000000000000760ede00', NORMAL % ('042aff', '042aff')),
                           (SCF, '00200000ffc488ff0000000000000000de8fce00', '00200000598bffff0000000000000000598bff00'),
                           (SCF, '00200000aaaaff000000000000000000a264ff00', NORMAL % ('598bff', '598bff'))],
        'string_id_fills': [(IC + r'\shaders\incineration_cannon_glow.shader', 'input name', 'animation properties', 0, 0,
                             'illumination'),
                            # the muzzle light follows the illumination (the Fuel Rod's own light; the RL's has no scale)
                            (WP, 'primary scale', 'attachments', 0, 0, 'illumination',
                             {'after': 'incineration_cannon_muzzle_flash\0primary_trigger'})],
        # BOOT 1 (user: 'the muzzle flash seems too small'; h2_effect_build): fire_burst_center is BORN at 0.02 of its size
        # and grows to 0.06 -- one tick shows only the small end -> size x2 (byte_edits; still one tick: C5's rule, this gun
        # kicks 7 cm in one frame), and Halo 4's energy waves (0.1 - 0.4 s) on top: the ROCKET LAUNCHER's own FP fire puff
        # (it grows and fades, 248 / 207 / 124 -> 237 / 81 / 14) and a soft flare for three ticks.
        # THE RELOAD (user: 'a sucking in energy effect at the muzzle'): Halo 4's fr_incin_reload `energy_suck_1p`, 2 s
        # while reloading (h4_effect_emitters.py --event): wisps 0.02 - 0.04 wu before the bore moving in at 0.1 wu/s, 8 + 7 a second, a glow 0.05 - 0.07.
        # Halo 2 has the shape: `implode` (the Plasma Pistol's charge; sizes, radius and speed from the Hunter's
        # particle_cannon_charge). Sprites GREY or white only (the pistol's tracer is cyan, plasma_flint blue)
        'byte_edits': [(FX + r'\incineration_cannon_fire.effect',
                        '010100000000c03f0000004000000000000000000000803f0000803f',
                        '01010000000040400000804000000000000000000000803f0000803f'),
                       (FX + r'\incineration_cannon_fire.effect',
                        '010100000000803f0000c03f00000000000000000000803f0000803f',
                        '01010000000000400000404000000000000000000000803f0000803f',
                        {'after': '01010000000040400000804000000000000000000000803f0000803f', 'within': 900})],
        'effect_builds': [
            (FX + r'\incineration_cannon_fire.effect', {'keep': 4, 'systems': [
                {'from': (RLFX + r'\rocket_fire.effect', 6), 'offset': (0.03, 0.0, 0.0),
                 'set': {'rate': (4.0, 6.0), 'life': (0.2, 0.35), 'velocity': (0.1, 0.25), 'angle': (0.0, 30.0)}},
                {'from': (BRFX + r'\beam_rifle_fire.effect', 0), 'offset': (0.02, 0.0, 0.0),
                 'set': {'rate': (1.0, 1.0), 'life': (0.1, 0.1), 'size': (0.14, 0.2), 'tint': (1.0, 0.42, 0.12)}}]}),
            (FX + r'\incineration_cannon_reload.effect', {'keep': 0, 'drop_parts': True, 'systems': [
                # the streaks drawn into the bore
                {'from': (BRFX + r'\beam_rifle_fire.effect', 2), 'shape': 'implode',
                 'set': {'rate': (1.0, 1.5), 'life': (0.22, 0.32), 'velocity': (0.3, 0.4), 'size': (0.08, 0.15),
                         'radius': (0.09, 0.14), 'tint': ((1.0, 0.3, 0.06), (1.0, 0.6, 0.25))}},
                # the energy wisps
                {'from': (RLFX + r'\rocket_fire.effect', 6), 'shape': 'implode', 'offset': (0.01, 0.0, 0.0),
                 'set': {'rate': (0.4, 0.6), 'life': (0.25, 0.4), 'velocity': (0.1, 0.13), 'size': (0.04, 0.07),
                         'radius': (0.02, 0.045), 'tint': ((1.0, 0.2, 0.04), (1.0, 0.45, 0.12))}},
                # the glow in the bore
                {'from': (BRFX + r'\beam_rifle_fire.effect', 0),
                 'set': {'rate': (0.5, 0.5), 'life': (0.2, 0.2), 'size': (0.05, 0.08), 'tint': (1.0, 0.3, 0.07)}}]})],
        'string_id_renames': [(FX + r'\incineration_cannon_reload.effect', {'secondary_trigger': 'primary_trigger'})],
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
            (WP, 'effe', '', FX + r'\incineration_cannon_reload', "the reload's energy suck (the magazine's own slot, empty on the RL)",
             {'field': 'reloading effect', 'record_from': ('rounds loaded maximum', 'magazines', 0, 42)}),   # SMG, Carbine: +42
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
            # (Halo 4: no flight loop, one fly-by on shell and bomblet -> the fuel rod's two loops on ONE own loop, C1's way)
            (pj + '.projectile', 'lsnd', r'sound\weapons\flak_cannon\flak_projectile_loop\flak_projectile_loop',
             FX + r'\ic_projectile', what + ': the flight sound'),
            (pj + '.projectile', 'lsnd', r'sound\weapons\flak_cannon\flak_projectlie_loop2\flak_projectlie_loop2',
             FX + r'\ic_projectile', what + ': the second loop, the same'),
            (pj + '.projectile', 'jpt!', FC + r'\damage_effects\flak_explosion', DM + '\\' + exp, what + ': burst damage'),
            (pj + '.projectile', 'jpt!', FC + r'\damage_effects\flak_impact', DM + '\\' + imp, what + ': impact damage'),
            (FX + '\\' + n + '_armed.effect', 'MGS2', FCFX + r'\flak_bolt', FX + '\\' + n, what + ': its glow (light volume)'),
            (FX + '\\' + n + '_armed.effect', 'MGS2', FCFX + r'\flak_bolt_armed', FX + '\\' + n + '_armed', what + ': its armed glow'),
            (FX + '\\' + n + '_burst.effect', 'ligh', FCFX + r'\flak_cannon_explosion', FX + '\\' + n + '_burst', what + ': burst light'))] + [
            # THE CLUSTER, in the shell's EMPTY impact effect slot
            (SH + '.projectile', 'effe', '', FX + r'\ic_cluster', 'the cluster: five bomblets 0.2 s after the burst', {'field': 'impact effect', 'record_from': ('maximum range', '', 0, 0xB0)}),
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
            (WP, 'magnetism angle', '', 0, 1, 10.0),
            (WP, 'magnetism range', '', 0, 1, 25.0),
            (WP, 'firing noise', 'barrels', 0, 0, 2),
            # BOOT 1: the glow falls from the shot's flash to red over the reload (90 frames = 3.0 s), both barrels
            (WP, 'illumination recovery time', 'barrels', 0, 0, 3.0),
            (WP, 'illumination recovery time', 'barrels', 1, 0, 3.0),
            # the reload effect runs Halo 4's 2 s
            (FX + r'\incineration_cannon_reload.effect', 'duration bounds', 'events', 0, 0, [2.0, 2.0]),
            # the shell leaves the muzzle (h2_fp_marker_pose, idle, both species; again after every FP move)
            (WP, 'first person offset', 'barrels', 0, 0, [0.366, -0.062, -0.017]),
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
            # step 4b's first run (2026-12-24): Halo 4's collision radius 0.1 (the fuel rod's 0.2), leading 0 (nothing guides),
            # the shell's impact fading over 0..50 wu, no water gravity; the bursts' AI stun and shake radii at the ratio
            ] + [(pj + '.projectile', f, '', 0, 0, v) for pj in (SH, BO)
                 for f, v in (('collision radius', 0.1), ('targeted leading fraction', 0.0))] + [
            (SH + '.projectile', 'air damage range', '', 0, 0, [0.0, 50.0]),
            (SH + '.projectile', 'air gravity scale', '', 0, 0, 0.0),            # flat (the fuel rod's 0.025)
            (SH + '.projectile', 'water gravity scale', '', 0, 0, 0.0),
            (DM + r'\ic_shell_burst.damage_effect', 'ai stun radius', '', 0, 0, 6.0),
            (DM + r'\ic_shell_burst.damage_effect', 'shake radius', '', 0, 0, 6.4),
            (DM + r'\ic_bomblet_burst.damage_effect', 'ai stun radius', '', 0, 0, 2.5),
            (DM + r'\ic_bomblet_burst.damage_effect', 'shake radius', '', 0, 0, 6.4),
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
            # THE HUD (step 7; after h2_port_meter / _scope). The scope's halves on the rocket HUD's two zoom-1 widgets:
            # `scope_mask` (0: four-way mirrored, registered at its bottom-right corner) -> the LEFT half, unmirrored,
            # registered top-left; `2x` (5) -> the RIGHT half. Offsets in bitmap px from the screen centre (C4's / C6's)
            (HUD, 'flags', 'bitmap widgets', 0, 0, 0),
            (HUD, 'fullscreen registration point', 'bitmap widgets', 0, 0, [0.0, 0.0]),
            (HUD, 'fullscreen offset', 'bitmap widgets', 0, 0, [-859, -483], {'anchor': ('[y] unit flags', 60)}),
            (HUD, 'fullscreen offset', 'bitmap widgets', 5, 0, [0, -483]),
            ] + [(HUD, scr + ' sequence index', 'bitmap widgets', i, 0, 0) for i, scrs in (
                    (0, ('halfscreen', 'quarterscreen')), (5, ('fullscreen', 'halfscreen', 'quarterscreen')),
                    (6, ('fullscreen', 'halfscreen', 'quarterscreen'))) for scr in scrs] + [
            # the strip meter at every zoom ([n] 416 -> 32: dual wielding only), the rocket's zoomed meter never (C6)
            (HUD, '[n] unit flags', 'bitmap widgets', 2, 0, 32),
            (HUD, '[n] unit flags', 'bitmap widgets', 6, 0, 112),
            # C7 RULE: a 1-round magazine warns only when EMPTY; low ammo 2 of 8 -> 1 of 6
            (HUD, 'low clip cutoff', '', 0, 0, 0),
            (HUD, 'low ammo cutoff', '', 0, 0, 1),
        ],
        'skipped': [
            ("barrel rate (Halo 4's 30/s)", "the RL's 0 kept: a latch fires one shot a press, the recovery is the pace"),
            ('reload time', 'the FP animation drives it: the tag field 0'),
            ("Halo 4's bomblet minimum velocity 3", '0.5: a steep throw drops under 3 at the top of its arc'),
        ],
    },

    # step 5 -- the ROCKET LAUNCHER's authored hull FITTED to the port's render mesh (the Railgun's / Gravity Hammer's `fit`)
    'collision': {
        'donor': RL + r'\rocket_launcher',
        'port': IC + r'\incineration_cannon',
        'src': r'rocket_launcher\collision\rocket_launcher_collision.jms',
        'out': IC + r'\collision\incineration_cannon.jms',
        'port_render_jms': IC + r'\render\incineration_cannon.jms',
        'donor_render_jms': r'rocket_launcher\render\L5_rocket_launcher.jms',
        'max_growth': 1.25,
        'fit': True,
        'nodes_from_render': True,
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (C1 - C8's route): Halo 4's OWN FP animations (the Foundry dump
    # out\h4_fp\storm_fp_forerunner_incineration_launcher.json, Halo 1's C9), the arms RE-SOLVED; seeded from the FLAK CANNON
    # (C6 RULE, the sound slots: Chief six, Dervish five; Halo 4 cues five here: ready, melee, reload, posing var1 / var2 --
    # posing var3's event is empty). Halo 4: fire_1 19, idle 99, ready 31, put_away 5, melee_strike_1 47, reload_empty =
    # reload_full 90, throw_grenade 44, posing 108 / 89 / 89
    'fp_anims': {
        'model_offset': (0.0, 0.0, -0.03),    # Halo 1's boot 1 (user: 2 units lower); BOOT 1 (user: 1 unit lower)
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
                ('first_person:fire_1:var1', 'first_person:fire_1'),
                ('first_person:reload_empty', 'first_person:reload_empty'),
                ('first_person:reload_full', 'first_person:reload_full'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_1'),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        'overlay_resolve': True,              # C7 RULE
        # C2 RULE (Halo 4 blends, Halo 2 CUTS): the melee's end eased into idle (Halo 1's boot 2: 12 frames); the rest by
        # h2_fp_anim_seams after the first write
        # (2026-12-24: the shot ended 0.88 deg off idle, ready / throw with the right pinky 22-24 deg off)
        'end_into': {'first_person:melee_strike_1': ('first_person:idle', 0, 12), 'first_person:fire_1': ('first_person:idle', 0, 6),
                     'first_person:ready': ('first_person:idle', 0, 8), 'first_person:throw_grenade': ('first_person:idle', 0, 8)},
        # Halo 4's FRAME events (its .frame_event_list, read 2026-12-24): ready, melee, reload @0; posing var1 a @0 / b @33 /
        # c @79, var2 a @0 / b @54 (each folded into one sound, step 10)
        'source_events': {'cues': {
            'first_person:ready': [('ic_ready', 0)],
            'first_person:melee_strike_1': [('ic_melee', 0)],
            'first_person:reload_empty': [('ic_reload', 0)],
            'first_person:reload_full': [('ic_reload', 0)],
            'first_person:posing:var1': [('ic_pose1', 0)],
            'first_person:posing:var2': [('ic_pose2', 0)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\support_high\fp_incineration_cannon',
                'seed': r'objects\characters\masterchief\fp\weapons\support_high\fp_flak_cannon\fp_flak_cannon'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\support_high\fp_incineration_cannon',
                'seed': r'objects\characters\dervish\fp\weapons\support_high\fp_flak_cannon\fp_flak_cannon',
                # the SAW's Dervish rules + C6's hand rule (l_pinky along the index, the thumb turned 15 deg about the gun's up)
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var1', 'first_person:posing:var2']},
                'finger_from': {'l_pinky': 'l_index'},
                # the cannon has a slanted FOREGRIP: the Elite's index and ring stood off it, pointing forward -> turned round it
                # (h2_fp_hand_check swing: index 5 -> 0 vertices inside at 30 deg, ring 12 at 15); the thumb C6's 15 deg
                # BOOT 3 (user, The Arbiter: 'The Arbiters hands are currently inside the weapon'): counting VERTICES had passed it
                # (the Elite's coarse mesh cuts through with whole faces); the SURFACE inside the gun (h2_fp_hand_fit, idle) was
                # left 7.4 % / right 19.1 % (thumb 49 %) against the approved ports' 0-2.1 / 8.4-16.6 -> both wrists 0.6 cm off
                # the gun + the digits turned: left 1 %, right 2 %, the palms as near the grip as the Chief's
                'finger_turn': {'l_thumb': ((0.5693, -0.8075, -0.1545), 15.0),
                                'l_index': ((-0.1869, -0.1453, -0.9716), 25.5),
                                'l_ring': ((-0.0826, 0.2177, -0.9725), 18.0),
                                'l_pinky': ((0.4889, 0.1815, 0.8532), 30.0),
                                'r_thumb': ((-0.5204, 0.6563, 0.5463), 30.0),
                                'r_index': ((0.4614, -0.6472, 0.6068), 20.0),
                                'r_ring': ((0.4614, -0.6472, 0.6068), 30.0),
                                'r_pinky': ((0.051, -0.0079, -0.9987), 30.0)},
                'retarget': {'hand_offset': {'l': (0.0, 0.006, 0.0), 'r': (-0.003, -0.006, 0.003)}}}},
        'weapon_dir': IC + r'\fp_incineration_cannon',
    },

    # step 10 -- the sounds (Halo 4's Wwise banks; events read off the .sound tags, matched to the banks 2026-12-24). FIRE = four
    # layers (three / two random takes, the 99 Hz thump, a tail). The drop's own event is in no bank -> the siblings' rifle drop.
    # Folded cues: posing var1 a @0 / b @33 / c @79 frames, var2 a @0 / b @54
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\incineration_cannon_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'incineration_cannon'),
        'audio_key': 'Incineration Cannon',
        'wwise_bank': 'forerunner_incineration_launcher_player',
        'h4_bank': {
            'ic_fire': ['obj_1fa9428d', 'obj_15264fa9', 'obj_022c41cf', 'obj_1375fba7'],
            'ic_fire_lod': ['obj_1fa9428d'],
            'ic_dryfire': ['play_wea_forerunner_incinerator_player_dry_fire'],
            'ic_ready': ['play_weapons_incinerator_player_ready'],
            'ic_melee': ['play_weapons_incinerator_player_melee_strike1'],
            'ic_reload': ['play_weapons_incinerator_player_reload_empty'],
            'ic_pose1': ['play_incinerator_first_person_posing_var1_player_a',
                         'play_incinerator_first_person_posing_var1_player_b~1.1',
                         'play_incinerator_first_person_posing_var1_player_c~2.633333'],
            'ic_pose2': ['play_incinerator_first_person_posing_var2_player_a',
                         'play_incinerator_first_person_posing_var2_player_b~1.8'],
            'ic_zoom_in': ['play_wea_forerunner_incineration_launcher_player_zoom_in'],
            'ic_zoom_out': ['play_wea_forerunner_incineration_launcher_player_zoom_out'],
            'ic_ammo': ['play_weapon_ammo_pickup_fallback@weapon_sync'],
            'ic_drop': ['play_wea_drop_rifle_shotgun_nonplayer@homing_rifle_player'],
            'ic_flyby': ['play_wea_forerunner_incinerator_proj_whizby@proj_forerunner_incinerator'],
            'ic_explode': ['play_wea_forerunner_incinerator_proj_explosion@proj_forerunner_incinerator'],
            'ic_explode_far': ['play_wea_forerunner_incinerator_proj_explosion@proj_forerunner_incinerator'],
            'ic_bomblet': ['play_wea_forerunner_incinerator_submunition_proj_explode@proj_forerunner_incinerator']},
        'sounds': {'ic_fire': ('ic_fire', 'weapon_fire'), 'ic_fire_lod': ('ic_fire_lod', 'weapon_fire'),
                   'ic_dryfire': ('ic_dryfire', 'weapon_empty'),
                   'ic_ready': ('ic_ready', 'weapon_ready'), 'ic_melee': ('ic_melee', 'weapon_melee'),
                   'ic_reload': ('ic_reload', 'weapon_reload'),
                   'ic_pose1': ('ic_pose1', 'weapon_animation'), 'ic_pose2': ('ic_pose2', 'weapon_animation'),
                   'ic_zoom_in': ('ic_zoom_in', 'weapon_ready'), 'ic_zoom_out': ('ic_zoom_out', 'weapon_ready'),
                   'ic_ammo': ('ic_ammo', 'weapon_ready'), 'ic_drop': ('ic_drop', 'object_impacts'),
                   'ic_flyby': ('ic_flyby', 'projectile_flyby'),
                   'ic_explode': ('ic_explode', 'projectile_detonation'),
                   'ic_explode_far': ('ic_explode_far', 'projectile_detonation'),
                   'ic_bomblet': ('ic_bomblet', 'projectile_detonation')},
        'repoint_fx': [(r'sound\weapons\scattershot_port\ss_fire', 'ic_fire'),
                       (r'sound\weapons\scattershot_port\ss_fire_lod', 'ic_fire_lod')],
        'repoint_weapon': [(r'sound\weapons\sniper_rifle\zoom_in', 'ic_zoom_in'),
                           (r'sound\weapons\sniper_rifle\zoom_out', 'ic_zoom_out'),
                           (r'sound\weapons\battle_rifle\dryfire', 'ic_dryfire'),
                           (r'sound\weapons\rocket_launcher\rocket_ammo', 'ic_ammo')],
        'repoint_tags': [
            (FX + r'\ic_projectile.sound_looping', r'sound\weapons\flak_cannon\flak_projectile_loop\flak_proj\loop', 'ic_flyby'),
            (FX + r'\incineration_cannon.material_effects', r'sound\weapons\rocket_launcher\rocket_launcher_drop', 'ic_drop'),
            (FX + r'\incineration_cannon.material_effects', r'sound\weapons\rocket_launcher\rocket_launcher_drop_soft', 'ic_drop'),
            (FX + r'\incineration_cannon.material_effects', r'sound\weapons\rocket_launcher\rocket_expl', 'ic_explode'),
            (FX + r'\incineration_cannon.material_effects', r'sound_remastered\weapons\rocket_launcher\projectile_exp\lod',
             'ic_explode_far')]
            + [(FX + '\\' + n + '.material_effects', r'sound\weapons\flak_cannon' + '\\' + s, k)
               for n, boom in (('ic_shell', 'ic_explode'), ('ic_bomblet', 'ic_bomblet'))
               for s, k in (('flak_expl', boom), ('flak_cannon_drop', 'ic_drop'), ('flak_cannon_drop_soft', 'ic_drop'))],
        # the Flak Cannon seed's 6 references (the Dervish's 5: no fire_animation) onto the port's FP sounds (the Railgun's)
        'graph_sounds': (('flak_cannon_ready', 'ic_ready'), ('flak_cannon_reload', 'ic_reload'),
                         ('flak_cannon_posing_var1', 'ic_pose1'), ('flak_cannon_posing_var2', 'ic_pose2'),
                         ('flak_cannon_melee', 'ic_melee'), ('flak_cannon_fire_animation', 'ic_reload')),
        'graph_sound_dir': r'sound\weapons\flak_cannon' + '\\',
        'gain': {'ic_fire': -9.0, 'ic_fire_lod': -9.0},      # C6 RULE: Halo 4 fire sounds start at -9
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_incineration_cannon_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_incineration_cannon_graphs_before_sounds',
    },

    # step 7 -- the HUD: a clone of the ROCKET LAUNCHER's (the Railgun's route). THE METER: Halo 4's `ammo_incinerator` (the
    # CUI's silhouette of the gun, one a round; the meter tool decodes it 59 x 18) as the ONE tick on the rocket strip's canvas
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\rocket_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'incineration_cannon_meter',
        'donor_hud': r'ui\hud\rocket_launcher',
        'port_hud': r'ui\hud\incineration_cannon',
        'weapon': WP,
        'rounds': 1, 'rows': 1,
        'canvas': (205, 24), 'tick_w': 79,
        'tick_art': {'h3': (H4 + ICUI + r'\ammo_incinerator', 0), 'h': 24, 'pip_w': 59},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\incineration_cannon_backpack',
        'backpack_size': (62, 30),
        'model_3p': IC_JMS,
        'preview': 'incineration_cannon_meter_preview.png',
    },
    # THE PLATE: the rocket's; its symbol's box by h2_plate_box (C6 RULE)
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\rocket_launcher_bkd',
        'other': NEW_HUD + r'\backgrounds\sniper_rifle_bkd',
        'name': 'incineration_cannon_bkd',
        'hud': r'ui\hud\incineration_cannon',
        'model_3p': IC_JMS,
        'fallback_box': (95, 191, 5, 34),
        'stretch': 1.4,
    },
    # THE CROSSHAIR: Halo 4's incinerationcannon.cui_screen at rest (Halo 1's C9 reading; box centres there, top-left corners
    # here): four `incin_middle` 32 x 32, `incin_top` 64 x 16 above / below at 0.65, `incin_range` 64 x 16 at 0.3. The outer
    # brackets (0.1) and ticks left out. The SAME reticle zoomed (the user's zoom-1 screenshot): no pair. C1's px_per_unit
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 9,                  # the rocket HUD's crosshair
        'name': 'incineration_cannon_reticle',
        'hud': r'ui\hud\incineration_cannon',
        'px_per_unit': 1.343,
        'canvas': 128,
        'h4_art': ICUI,
        'layout': [('incin_middle', -41, -32, 32, 32, False, False, 1.0),
                   ('incin_middle', 9, -32, 32, 32, True, False, 1.0),
                   ('incin_middle', -41, 1, 32, 32, False, True, 1.0),
                   ('incin_middle', 9, 1, 32, 32, True, True, 1.0),
                   ('incin_top', -32, -36, 64, 16, False, False, 0.65),
                   ('incin_top', -32, 20, 64, 16, False, True, 0.65),
                   ('incin_range', -32, -20, 64, 16, False, False, 0.3),
                   ('incin_range', -32, 4, 64, 16, False, True, 0.3)],
        'preview': 'incineration_cannon_reticle_preview.png',
    },
    # THE SCOPE (redone 2026-12-29, user: 'they all look bad right now'): Halo 4's whole scope screen as it lists it, 24 polyart
    # pieces with their own tint and opacity, the black `vignette` over them (h4_polyart_scope's docstring, measured):
    #   python h4_polyart_scope.py "<SRC>scope" ui\hud\weapons\forerunner\forerunner_incineration_cannon\incinerationcannon_scope.cui_screen
    #     --cui --xform 1.039,1.0,0,-117.5 --vignette 0.78
    # 0.78 of Halo 4's darkness covers what the picture the user approved on the first boot did (mean 0.68 outside the ring;
    # Halo 4's own 0.87 is nearly black in Halo 2's rooms); that picture's colours were too yellow (added in linear light)
    # The first picture had two thirds of its triangles missing (h4_polyart read a strip as a list) and was fitted around the
    # holes. FITTED to the user's zoom-1 screenshot (h4_zoom1.png) as two free groups (a_ / b_, 8 numbers): both landed on x 1.039,
    # y 1.000, 117.5 px up; correlation 0.654 -> 0.792.
    # The left and right halves on two zoom widgets (C4), one widget_gradient_flash clone: three colours mixed a texel
    'scope': {
        'rel': NEW_HUD + r'\scope_masks',
        'donor': NEW_HUD + r'\scope_masks\battle_rifle_scope_mask',
        'name': 'incineration_cannon_scope_blank',
        'hud': HUD,
        'widgets': ('scope_mask', '2x'),
        'size': (8, 8),
        'art': {'images': [
                    {'widget': 'scope_mask', 'name': 'incineration_cannon_scope_l', 'png': SRC + r'scope\scope_rgba.png',
                     'box': (0, 0, 960, 1080), 'screen_px': 1.117, 'gradient': SCOPE_RGB},
                    {'widget': '2x', 'name': 'incineration_cannon_scope_r', 'png': SRC + r'scope\scope_rgba.png',
                     'box': (960, 0, 1920, 1080), 'screen_px': 1.117, 'gradient': SCOPE_RGB}],
                'shaders': {'scope_mask': r'ui\hud\incineration_cannon_scope_frame',
                            '2x': r'ui\hud\incineration_cannon_scope_frame'}},
    },

    # step 8 -- the pickup icon at the reserved U+E152 (H2 ICON RULE) and the messages (rl_* -> ic2_*)
    'glyph': {
        'box': (160, 62),
        'model_3p': IC_JMS,
        'tif': 'incineration_cannon_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},
    },
    'messages': {
        'donor_prefix': 'rl', 'donor_icon': '&rocket_launcher',
        'donor_name': 'Rocket Launcher', 'port_name': 'Incineration Cannon',
        'names': [('a rocket launcher', 'an Incineration Cannon'), ('rocket for rocket launcher', 'round for Incineration Cannon'),
                  ('rounds for rocket launcher', 'rounds for Incineration Cannon')],
        'weapon': WP,
    },

    # make_port_catalog_h2.py: the BALANCED rows (user 4a 2026-12-24: the ROCKET ratio per part), reports/h2_incineration_cannon_4a.md
    'catalog': {
        'table': 'balance_Incineration_Cannon_Halo4_to_Halo2.json',
        'weapon_tag': IC + r'\incineration_cannon',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': IC + r'\incineration_cannon', 'field': f, 'block': blk, 'value': v, 'card': card,
              'original': o, 'note': note}
             for f, blk, v, o, card, note in (
                ('Rounds Loaded Maximum', 'Magazines', 1, 1, 'Ammo Loaded', "1 x 2 / 2 = 1 (= Halo 4's; the total derives from it)"),
                ('Rounds Inventory Maximum', 'Magazines', 7, 5, 'Ammo Inventory', '6 x 8 / 6 = 8 total, 1 loaded'),
                ('Autoaim Range', None, 45.0, 60.0, 'Autoaim', '60 x 45 / 60 (the rockets)'))]
            + [{'class': 'jpt!', 'tag': DM + '\\' + n, 'field': f, 'block': None, 'value': 150.0, 'card': 'Projectile Damage',
                'original': 200.0, 'note': "200 x 150 / 200 (the rockets' impacts)"}
               for n in ('ic_shell_impact', 'ic_bomblet_impact')
               for f in ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max')]
            + [{'class': 'jpt!', 'tag': DM + '\\' + n, 'field': f, 'block': None, 'value': v, 'card': card, 'original': o,
                'note': "the rockets' explosions per part (4a)"}
               for n, lo, up, r0, r1 in (('ic_shell_burst', (33.333333, 40.0), (200.0, 240.0), (0.833333, 0.75), (1.6, 2.0)),
                                         ('ic_bomblet_burst', (25.0, 30.0), (100.0, 120.0), (0.677778, 0.61), (1.0, 1.25)))
               for f, (v, o), card in (('Damage Lower Bound', lo, 'Explosion Damage'), ('Damage Upper Bound', up, 'Explosion Damage'),
                                       ('Damage Upper Bound Max', up, 'Explosion Damage'), ('Radius', r0, 'Explosion Radius'),
                                       ('Radius Max', r1, 'Explosion Radius'))]),
        'fp_animations': r'objects\characters\*\fp\weapons\support_high\fp_incineration_cannon\fp_incineration_cannon',
        # built at Halo 4's own 90 frames; the ratio's reload = the H2 rocket's 5.0 s x 90 / 116 = 3.88 s
        'reload_mult': round(5.0 * 30 / 116.0, 6),
        'desc': ("Halo 4's Incineration Cannon carried into Halo 2 with its own model, textures, sounds, crosshair, scope and its "
                 "own Halo 4 first-person animations for both species: one heavy shell a shot, whose burst throws five bouncing "
                 "bomblets that burst in turn. Balanced through the Rocket Launcher."),
    },

    # step 4b -- port_field_audit.py --port h2:incineration_cannon: the SHELL here, the BOMBLET in `field_audit_bomblet`
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_forerunner_incineration_launcher.weapon', H4RL + r'\storm_rocket_launcher.weapon'),
                   'projectile': (SW + r'\projectiles\storm_forerunner_incineration_launcher.projectile',
                                  H4RL + r'\projectiles\storm_rocket_launcher_rocket.projectile'),
                   'damage_effect': (SW + r'\projectiles\damage_effects\storm_forerunner_incineration_launcher_explosion.damage_effect',
                                     H4RL + r'\projectiles\damage_effects\storm_rocket_launcher_rocket_explosion.damage_effect')},
        'target': {'weapon': (WP, RL + r'\rocket_launcher.weapon'),
                   'projectile': (SH + '.projectile', RL + r'\projectiles\rocket.projectile'),
                   'damage_effect': (DM + r'\ic_shell_burst.damage_effect', RL + r'\damage_effects\rocket_launcher_explosion.damage_effect')},
        # (the first run, 2026-12-24, before boot 1; the values it found missing are written in step 4)
        'decisions': {
            "autoaim range 60 / ammo 6 total / trigger latch, secondary action fire (list 4)": "Halo 4's own, written (step 4); "
                "Balanced = the 4a rows (autoaim 45, 8 total)",
            'rounds reloaded 2 (list 4)': "1: the port's magazine holds 1 (Halo 4 clamps its 2 to the magazine)",
            'firing noise shout (list 4)': "loud: Halo 2's rocket shouts; the Railgun's choice (C7)",
            'first person weapon offset 0 (list 4)': "written: the FP graph is Halo 4's own, no offset on top",
            'illumination recovery time 3.0, both barrels (lists 4 and 5)': "deliberate (boot 1): the gun's glow fades from the shot "
                "to red over the reload, as Halo 1's; boot 2, the user: 'Glowing is all good'",
            'tracking none / reload time 0 (list 5)': "written: Halo 4 tracks nothing without a lock; the animation drives the reload",
            "magnetism 10 deg / 25, autoaim 5 deg / 60 (list 3, Halo 4's second aim mode)": "written (nth 1, the live pair)",
            "autoaim falloff 50, magnetism falloff 12.5 / 1, stick fields, first time pickup type, low ammo threshold, object "
            "functions, target tracking (list 3)": "not carried: no such field in Halo 2 (the HUD's cutoffs carry the ammo warning)",
            'attachments 1 / 0 (list 3)': "the RL's one muzzle light, recoloured",
            'pickup magazine rounds 0 (Halo 4) / 2 (the RL)': "the RL's 2 kept (the Railgun's)",
            'barrel first person offset 0 (list 3)': "the muzzle, measured on the port's own FP pose (h2_fp_marker_pose)",
            'barrel 1 (in no list: the audit pairs barrel 0)': "read by hand: barrel 0's values but for the donor's first person offset and "
                "`fires locked projectiles`; the port tracks nothing, so it never fires (the Railgun's is the same)",
            'damage reporting type (list 3)': "Halo 2 has no such type: the clones' kept",
            "shell bounding radius 0.5 'by name' (list 2)": "the clone's kept: it sizes the culling of the fuel rod's small ball",
            "shell collision radius 0.1 (list 2 suggests 0.5)": "Halo 4's own 0.1 written, not the ratio of two unlike rockets",
            'shell initial velocity 21 (list 2 suggests 16.8)': "Halo 4's 21 flat, written; Balanced x1 (4a: the final speeds 20 / 20)",
            'shell air damage range 0..50 / water gravity 0 (list 2)': "Halo 4's, written",
            'shell danger radius 3 (list 4)': "0: B6 rule 2 (the wielding AI must not freeze)",
            'shell targeted leading 0 (list 4)': "written (the fuel rod's 0.75)",
            "shell flags' 0 (list 5)": "the fuel rod's robotron steering off, written",
            "shell water damage range 5..10 (list 3)": "the clone's 0..10 kept: only the near end differs, and only under water",
            'shell material responses, ai velocity scales, leading times (list 3)': "the fuel rod's one element (detonate on everything) = "
                "Halo 4's default. Halo 4's other live rows (`material response`: soft_organic_plant and liquid overpenetrate, "
                "energy_shield_invulnerable bounce) are not carried: Halo 2 has no plant and no invulnerable material of that name, and it "
                "DOES have liquid, but its own rocket and fuel rod burst on water (one element, as here; B5's choice too); the ai scales "
                "have no field",
            'shell attachments / sweetener / shadow mode (list 3)': "the fuel rod clone's",
            # (the close-out re-check, 2026-12-29: the rows no decision had named yet)
            'shell object flags 131072 (list 3)': "not carried: 'effects created by this object do not spawn objects in multiplayer', no campaign meaning",
            'shell acceleration scales, change colors, functions, guided at rest / error radius, max lead time (list 3)':
                'not carried: no such field in Halo 2 (nothing guides the shell)',
            'shell timer 0 / air gravity 0 (list 3)': "equal to Halo 4's: the clone's timer 0, gravity 0 written (the fuel rod's 0.025)",
            'burst radius / core 0.75 / damage / acceleration 3 (list 2 / 4)': "Original = Halo 4's (written); Balanced = the 4a rows",
            'burst AI stun radius 6 / shake radius 6.4 (list 2)': "the ratio's, written",
            'burst flags / lower bound (list 3)': "the rocket explosion's flags (explosion_large, the 4a group); lower bound 40 written. "
                "Halo 4's extra bit 28, on all three of its damage tags, = 'causes incineration dissolve' (the killed dissolve): Halo 2 has none",
        },
    },
    'field_audit_impact': {
        'source_kit': 'H4EK',
        'source': {'damage_effect': (SW + r'\projectiles\damage_effects\storm_forerunner_incineration_launcher_impact.damage_effect',
                                     H4RL + r'\projectiles\damage_effects\storm_rocket_launcher_rocket_impact.damage_effect')},
        'target': {'damage_effect': (DM + r'\ic_shell_impact.damage_effect', RL + r'\damage_effects\rocket_launcher_impact.damage_effect')},
        'decisions': {
            'damage 200 (list 4)': "Halo 4's, written; Balanced 150 (4a)",
            'flags (list 3)': "the rocket impact's Halo 2 flags kept; Halo 4's extra bit 28 = 'causes incineration dissolve': Halo 2 has none",
        },
    },
    # Halo 4's bomblet and shell share ONE impact tag; the port's two are equal in all 253 fields (2026-12-29)
    'field_audit_bomblet_impact': {
        'source_kit': 'H4EK',
        'source': {'damage_effect': (SW + r'\projectiles\damage_effects\storm_forerunner_incineration_launcher_impact.damage_effect',
                                     H4RL + r'\projectiles\damage_effects\storm_rocket_launcher_rocket_impact.damage_effect')},
        'target': {'damage_effect': (DM + r'\ic_bomblet_impact.damage_effect', RL + r'\damage_effects\rocket_launcher_impact.damage_effect')},
        'decisions': {
            'damage 200 / flags (lists 4, 3)': "as `field_audit_impact`",
        },
    },
    'field_audit_bomblet': {
        'source_kit': 'H4EK',
        'source': {'projectile': (SW + r'\projectiles\submunition.projectile', H4RL + r'\projectiles\storm_rocket_launcher_rocket.projectile'),
                   'damage_effect': (SW + r'\projectiles\damage_effects\storm_forerunner_incineration_launcher_submunition.damage_effect',
                                     H4RL + r'\projectiles\damage_effects\storm_rocket_launcher_rocket_explosion.damage_effect')},
        'target': {'projectile': (BO + '.projectile', RL + r'\projectiles\rocket.projectile'),
                   'damage_effect': (DM + r'\ic_bomblet_burst.damage_effect', RL + r'\damage_effects\rocket_launcher_explosion.damage_effect')},
        'decisions': {
            'bounding radius 0.5 / collision radius 0.1 (list 2)': "as the shell's: the clone's culling radius kept, Halo 4's 0.1 written",
            'air damage range 0..500 (list 2)': "the clone's 0..150 kept: the bomblet flies 7 wu at most, under 5 % of either range",
            'water gravity 0 (list 2)': "5 as in air (a choice, untested): at 0 a bomblet in water would keep a straight path",
            'initial velocity 5 (list 2 suggests 4)': "Halo 4's 5, written; the effect part throws it at 5 as well",
            'danger radius 3 / targeted leading 0 (list 4)': "0 (B6 rule 2) / 0 written",
            "flags' 0 (list 5)": "the fuel rod's robotron steering off, written",
            'timer 0.6 - 1.0 (list 3)': "written; whether it runs is NOT measured (B4: an effect-spawned projectile runs no fuse): boot 1, 'they move and explode quickly', and the minimum velocity ends a bomblet too",
            'minimum velocity 3 (list 3)': "0.5: a steep throw drops under 3 at the top of its arc and would burst there",
            'air gravity 5 / maximum range 7 (list 3)': 'written',
            'material responses (list 3)': "bounce off the world, never off units, friction 0.1 / 0.1 (--bounce)",
            'material responses: plant and liquid overpenetrate, invulnerable shield bounce at friction 1 (list 3)': "not carried. Halo 2 HAS "
                "liquid (its hand grenades pass through liquid_thin / _thick), but its own bouncing launcher grenade, the Brute Shot's, has "
                "one element and no liquid row, as here: over water a bomblet should bounce where Halo 4's sinks (from the tags, NOT seen "
                "in game)",
            'burst radius / core / damage / acceleration (list 2)': "Original = Halo 4's (written); Balanced = the 4a rows",
            'burst AI stun radius 2.5 / shake radius 6.4 (list 2)': "the ratio's, written",
            'burst flags / lower bound (list 3)': "as the shell's: explosion_large, no dissolve bit; lower bound 30 written",
            # (the close-out re-check, 2026-12-29: the rows no decision had named yet)
            'object flags 32769 (list 3)': "not carried: 'does not cast shadow' (the clone is a glowing ball, the lightmap shadow mode default) and 'always on ceiling'",
            'acceleration scales, change colors, functions, guided at rest / error radius, max lead time, ai velocity scales (list 3)':
                'not carried: no such field in Halo 2; no actor throws a bomblet itself',
            'attachments / sweetener / shadow mode / water damage range / reporting type (list 3)': "the fuel rod clone's, as the shell's",
        },
    },

    'sound_keeps': {FX + r'\ic_projectile': "the port's own flight lsnd (ic_flyby), listed BORROW only because it sits in the "
                                            "effects folder (the Railgun's case)"},

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (1, 4)},
    # step 11 -- THE AI: Halo 4's own ai\generic entry (m020 #30) over the Rocket Launcher's; B6 RULE 2 from the start: minimum
    # firing range 0.5 (the projectiles' danger radius 0 in step 4). A latch: B6 rule 1 does not arise
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_forerunner_incineration_launcher',
                       'donor_weapon': RL + r'\rocket_launcher',
                       'set': ['Minimum Firing Range=0.5'],
                       'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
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


# ------------------------------------------------------------------------------------------------- the bounce
# The fuel rod's one `material responses` element is ALL ZERO (potential response off): no non-zero neighbour to anchor a
# `numbers` row on. Its 112 bytes are the Brute Shot grenade's (Bungie's bouncing element, read side by side): potential
# response +28, its flags +30, chance +32, between +36 / +40, parallel / perpendicular friction +104 / +108. Written in one
# go, then PROVED: tool's export may differ in exactly these fields. Run BEFORE h2_port_numbers (whose rows then only check).
#     python ports_h2\incineration_cannon.py --bounce
BOUNCE = (('<H', 28, 4), ('<H', 30, 2), ('<f', 32, 1.0), ('<f', 36, 0.0), ('<f', 40, 1.5707964),
          ('<f', 104, 0.1), ('<f', 108, 0.1))


def bounce():
    import struct
    import h2_tagfield as tf
    import h2_tagref
    path = _os.path.join(H2EK, 'tags', BO + '.projectile')
    old = open(path, 'rb').read()
    name = old.find(b'default_material')
    s, e = [(s, e) for s, e in h2_tagref._arrays(old) if e <= name][-1]
    if e - s != 112 or name < 0:
        raise SystemExit('no single 112-byte material response element before its name')
    before = tf.read_all(tf.export(path), indices=True)
    new = bytearray(old)
    for code, at, v in BOUNCE:
        struct.pack_into(code, new, s + at, v)
    open(path, 'wb').write(bytes(new))
    after = tf.read_all(tf.export(path) or '', indices=True)
    want = {('response', '4'), ('flags', '2'), ('chance fraction', '1.000000'), ('between', '0.000000,90.000000'),
            ('parallel friction', '0.100000'), ('perpendicular friction', '0.100000')}
    moved = [(a[2], b[4].splitlines()[0].split(',bounce')[0].strip()) for a, b in zip(before, after) if a[4] != b[4]]
    if len(before) != len(after) or (bytes(new) != old and not set(moved) <= want):
        open(path, 'wb').write(old)
        raise SystemExit('the bounce moved something else, restored: %s' % moved)
    print('   the bomblet bounces: %s' % (moved or 'already'))


if __name__ == '__main__':
    import sys as _sys
    if '--bounce' in _sys.argv:
        bounce()
    if '--cluster' in _sys.argv:
        cluster()
    if '--look' in _sys.argv:
        look()
