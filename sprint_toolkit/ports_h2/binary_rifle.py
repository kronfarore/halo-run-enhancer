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
BIUI = r'ui\hud\weapons\forerunner\attach_beam\bitmap' + '\\'   # Halo 4's Binary HUD art (CUI attach_beam)
# the scope picture's shader (a widget_gradient_flash clone) and its three colours
SCF = r'ui\hud\binary_rifle_scope_frame.shader'
SCOPE_RGB = ((52, 9, 0), (255, 19, 10), (255, 174, 108))
# widget_simple_flash_red's normal_color (the HUD blue: Chief 117, 186, 255 / Elite 237, 166, 255), BGR bytes each
NORMAL = '00200000%s000000000000000000%s00'
HUD = r'ui\hud\binary_rifle.new_hud_definition'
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
    'status': 'done',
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
        # BOOT 1 (user: 'muzzle flash is not (always) right at the muzzle, maybe slightly to the left and down'): the FP
        # flash draws low (C5 RULE) -> 1.5 cm more up, 0.5 cm right
        # BOOT 1b (user: 'moved the wrong direction: move it twice as much to the left and down') -> 1 cm left, 3 cm down
        # from boot 1b's: (0.01, +0.005, 0.0) -- the C5 'draws low' rule does not hold for this gun (an observation)
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.01, 0.005, 0.0)),
                           'muzzle_flash': ((0.0, 0.0, 0.0), (0.01, 0.005, 0.0))},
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
    # the sniper's own, recoloured to Halo 4's firing light in step 4 (the close-out re-check, user)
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
                   + [(BSFX + '\\' + a, FX + '\\' + b) for a, b in CHAIN]
                   # the scope picture's colours (the Incineration Cannon's recipe)
                   + [(r'ui\hud\shaders\widget_gradient_flash.shader', SCF)]),
        # THE FIRING FLARE (C5's recipe; Halo 1's C6 boot 1: 'more intense orange when firing'): the glow map is the FLASH
        # colour; the glow shader's self_illum_color slot (the fuel rod's) becomes a TRANSITION on the weapon's
        # `illumination` -- at rest FLASH x (1, 0.49, 0.32) = ORANGE, on a shot x1 = the flash, fading over the barrel's
        # illumination recovery (step 4). C4: textures RESEED the shaders -- re-run h2_port_weapon and h2_port_numbers
        'function_edits': [(BI + r'\shaders\binary_rifle_glow.shader',
                            '01200000ffffff000000000000000000ffffff000000803f0000803f',
                            '02200300527dffff0000000000000000ffffffff000000000000803f000000000000803f'),
                           # the scope picture's three colours (h4_polyart_scope --cui prints them): dark 52/9/0 -> orange 255/19/10 ->
                           # pale 255/174/108, BGR, both species; the flash one step off (the edit is only verified when its bytes are unique)
                           (SCF, '00200000aa550000000000000000000095487d00', NORMAL % ('000934', '000934')),
                           (SCF, '00200000000091000000000000000000550b9f00', NORMAL % ('010934', '010934')),
                           (SCF, '00200000f07800000000000000000000a8377500', NORMAL % ('0a13ff', '0a13ff')),
                           (SCF, '002000000000ff000000000000000000760ede00', NORMAL % ('0b13ff', '0b13ff')),
                           (SCF, '00200000ffc488ff0000000000000000de8fce00', '002000006caeffff00000000000000006caeff00'),
                           (SCF, '00200000aaaaff000000000000000000a264ff00', NORMAL % ('6caeff', '6caeff'))],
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
            (WP, 'soft recovery fraction', 'barrels', 0, 0, 0.2, {'anchor': ('fire recovery time', 4)}),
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
            # THE SHOT START (C2 / C5 RULE, from the start): the sniper's first person offset -> the barrel TIP. Halo 4's
            # primary_trigger sits ON the upper barrel's front face (JMS x 47.04; that barrel ends at 47.03, the lower prong
            # runs on to 50.6); posed (h2_fp_marker_pose, model_offset 0, both species, idle = fire): view 0.534 / -0.050 /
            # +0.002 with the C2 lift (0.01 forward, 0.015 up) -> the face itself 0.524 / -0.050 / -0.013. A zero run: the
            # Suppressor's anchor. Re-measure after every FP move (C5)
            # BOOT 1 FP move (0, 1 left, 2 down) re-measured: the marker 0.534 / -0.040 / -0.018 with the old lift -> the
            # face 0.524 / -0.040 / -0.033
            (WP, 'first person offset', 'barrels', 0, 0, [0.524, -0.040, -0.033],
             {'anchor': ('illumination recovery time', -52)}),
            # the glow flare's fade (step 3) and the muzzle light: 4b list 2's ratio 0.2 (Halo 4's own 0.1 x the H2 sniper
            # 0.1 / Halo 4's sniper 0.05)
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.2),
            # C3's chain glow shader: C4 boot 1 from the start -- the fuel rod glow clone's GREEN emissive -> orange, power 8
            (BI + r'\shaders\binary_rifle_glow.shader', 'const color', 'parameters', 2, 0, list(ORANGE)),
            (BI + r'\shaders\binary_rifle_glow.shader', 'const value', 'parameters', 4, 0, 8.0),
            # THE BEAM (the Beam Rifle's projectile): Halo 4's 2799 wu/s flat to 500 wu, no gravity; air damage range inert.
            # (glass OVERPENETRATES, as Halo 4's and Halo 2's sniper bullet: a `byte_edits` row in step 3, a zero element)
            # BOOT 1 (user: 'the visible beam starts from the center of the screen, not the muzzle'; the shot start IS the
            # muzzle, 0.524 / -0.050 / -0.013 read back): at 2799 wu/s the beam is 93 wu out after its first tick, and the
            # trail appears to begin where the projectile first is after an update (Halo 1's C6 finding: its contrail's
            # first point one update out) -- the muzzle-to-there stretch runs along the eye's line, i.e. from the screen
            # centre. EXPERIMENT (boot 1b): the beam leaves at 150 wu/s and reaches 2799 within its first 5 wu (Halo 2's
            # acceleration range, C2's field) -- its first update ends 5 wu out, still beside the muzzle
            # BOOT 1b (user's screenshot: the trail starts ~30 px right of the crosshair = a point a few units out, which
            # perspective puts almost at the screen centre; 'unzoomed the angle varies a lot' = Halo 4's 4 deg hip spread):
            # the hypothesis held -- the trail begins at the beam's position after its first update. For that point to show
            # beside the muzzle it must lie within ~0.2 wu of it (a point 3-4 cm off the eye's line and 1 wu out already
            # projects halfway to the centre) -> launch at 6 wu/s (0.2 wu in the first tick), full speed within 0.4 wu
            # (the second tick already ~47 wu). Minimum velocity 0: no fizzle at the slow launch
            (PJ, 'initial velocity', '', 0, 0, 6.0),
            (PJ, 'final velocity', '', 0, 0, 2799.0),
            (PJ, 'acceleration range', '', 0, 0, [0.0, 0.4], {'anchor': ('final velocity', 12)}),   # C2's anchor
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
            (FX + r'\binary_rifle_beam_core.contrail', 'duration', 'point states', 0, 0, [0.2, 0.25],
             {'anchor': ('transition duration', -8)}),
            (FX + r'\binary_rifle_beam_core.contrail', 'transition duration', 'point states', 0, 0, [0.2, 0.3]),
            (FX + r'\binary_rifle_beam_core.contrail', 'color lower bound', 'point states', 0, 0, [1.0, 1.0, 1.0, 0.867]),
            (FX + r'\binary_rifle_beam_core.contrail', 'color upper bound', 'point states', 0, 0, [1.0, 1.0, 1.0, 0.561]),
            (FX + r'\binary_rifle_beam_glow.contrail', 'width', 'point states', 0, 0, 0.25),
            (FX + r'\binary_rifle_beam_glow.contrail', 'duration', 'point states', 0, 0, [0.4, 0.6],
             {'anchor': ('transition duration', -8)}),
            (FX + r'\binary_rifle_beam_glow.contrail', 'transition duration', 'point states', 0, 0, [0.3, 0.4]),
            (FX + r'\binary_rifle_beam_glow.contrail', 'color lower bound', 'point states', 0, 0, [1.0, 1.0, 0.686, 0.325]),
            (FX + r'\binary_rifle_beam_glow.contrail', 'color upper bound', 'point states', 0, 0, [1.0, 0.824, 0.4, 0.169]),
            # step 4b (port_field_audit --port h2:binary_rifle, 2026-12-20; out\bi2_4b.txt). List 2, the ratio Halo 4 Binary /
            # Halo 4 Sniper x the H2 Sniper: ai scariness 8 x 5 / 8 = 5, illumination recovery 0.1 x 0.1 / 0.05 = 0.2 (the
            # glow flare's fade). List 3, a zero on one side = the source value: Halo 4's BOUNDING SPHERE 0.325 at 0.1 (Halo 1's
            # C6 close-out find: the template's 0.4125 at 0 left the muzzle outside it; the offset a zero run, anchored on the
            # Energy Blade: bounding radius +4), the beam's water gravity 0.2 (the LightRifle's anchor)
            (WP, 'ai scariness', '', 0, 0, 5.0),
            (WP, 'bounding radius', '', 0, 0, 0.325),
            (WP, 'bounding offset', '', 0, 0, [0.1, 0.0, 0.0], {'anchor': ('bounding radius', 4)}),
            (PJ, 'water gravity scale', '', 0, 0, 0.2, {'anchor': ('air damage range', 8)}),
            # THE MUZZLE LIGHT (user 2026-12-22: 'fix the muzzle light'): the sniper's warm (0.98, 0.80, 0.47) -> Halo 4's own
            # firing light (fx\parts\firing_1p.cheap_light `color`: function colour BGRA 00 0d ff ff = (1, 0.05, 0), a
            # Forerunner red-orange)
            (FX + r'\binary_rifle_muzzle_flash.light', 'diffuse upper bound', '', 0, 0, [1.0, 0.051, 0.0]),
            (FX + r'\binary_rifle_muzzle_flash.light', 'specular upper bound', '', 0, 0, [1.0, 0.051, 0.0]),
            # THE HUD (step 7; the sniper HUD clone, its widgets gated by zoom: unit flags 64 unzoomed, 128 zoom 1, 256 zoom 2,
            # 16 single / 32 dual wielding). THE RETICLE PAIR: the brackets (`crosshair`, `crosshair_friend`) hidden while
            # zoomed ([n] 0 -> 384; zero runs anchored on their neighbours: [n] extra flags 17 at +2, the friend's [y] extra
            # flags 1 at -6), the zoomed ticks on `5x` (zoom 1) / `10x` (zoom 2) centred (offsets 0)
            (HUD, '[n] unit flags', 'bitmap widgets', 3, 0, 384, {'anchor': ('[n] extra flags', -2)}),
            (HUD, '[n] unit flags', 'bitmap widgets', 11, 0, 384, {'anchor': ('[y] extra flags', 6)}),
            (HUD, 'fullscreen offset', 'bitmap widgets', 7, 0, [0, 0]),
            (HUD, 'halfscreen offset', 'bitmap widgets', 7, 0, [0, 0]),
            (HUD, 'quarterscreen offset', 'bitmap widgets', 7, 0, [0, 0]),
            (HUD, 'fullscreen offset', 'bitmap widgets', 8, 0, [0, 0]),
            (HUD, 'halfscreen offset', 'bitmap widgets', 8, 0, [0, 0]),
            (HUD, 'quarterscreen offset', 'bitmap widgets', 8, 0, [0, 0]),
            # BOOT 2 (user: 'the reticle doesn't change to red when hovering over an enemy'): the zoomed ticks' widgets read
            # input 1 'BASIC zero' (the sniper's zoom LABELS); the crosshair's is 18 'UNIT autoaimed' -> 18 (a zero byte:
            # [y] unit flags -4, measured on widget 3)
            (HUD, 'input 1', 'bitmap widgets', 7, 0, 18, {'anchor': ('[y] unit flags', -4)}),
            (HUD, 'input 1', 'bitmap widgets', 8, 0, 18, {'anchor': ('[y] unit flags', -4)}),
            # BOOT 1 (user: 'the crosshair isn't centered when zoomed in'): `5x` / `10x` register their sprite at its
            # TOP-LEFT (0, 0), the crosshair at its centre (0.5, 0.5) -> 0.5, 0.5 (a zero run: [y] unit flags +72 / +80 /
            # +88, measured on widget 3 where both are non-zero)
        ] + [(HUD, scr + ' registration point', 'bitmap widgets', i, 0, [0.5, 0.5], {'anchor': ('[y] unit flags', d)})
             for i in (7, 8) for scr, d in (('fullscreen', 72), ('halfscreen', 80), ('quarterscreen', 88))] + [
            # THE SCOPE halves (`scope` images: 859 x 967 bitmap px each, registered at their top-left corner): offsets in
            # bitmap px from the screen centre (the LightRifle's); the sniper HUD's LEFT crosshair flips its sprite (C4's
            # trap, mirrored: the BR HUD's right one) -> flags 0
            (HUD, 'flags', 'bitmap widgets', 4, 0, 0),
            (HUD, 'fullscreen offset', 'bitmap widgets', 4, 0, [-859, -483]),
            (HUD, 'fullscreen offset', 'bitmap widgets', 5, 0, [0, -483]),
            # THE METER: the strip (`ammo_meter_single`) at every zoom ([n] 416 -> 32: dual wielding only), the sniper's
            # zoomed 4-bullet column (`ammo_meter_zoomed`, a sequence the port's meter has not) never ([n] 96 -> 112: it
            # needs single wielding and refuses it)
            (HUD, '[n] unit flags', 'bitmap widgets', 2, 0, 32),
            (HUD, '[n] unit flags', 'bitmap widgets', 10, 0, 112),
        ],
        'skipped': [
            ("barrel rate (Halo 4's 30/s)", "the sniper's 0 kept: a latch fires one shot a press, the recovery is the pace"),
            ('reload time', 'the FP animation drives it: the tag field 0'),
            ("Halo 4's zoomed error x0.1 (iron sights modifiers)", "no Halo 2 field: `use error when unzoomed` (user 4a)"),
        ],
    },

    # make_port_catalog_h2.py binary_rifle: the BALANCED rows (user 4a 2026-12-20: the SNIPER ratio), over an EMPTY table
    # (balance_Binary_Rifle_Halo4_to_Halo2.json; C3-C5's way). x H2 Sniper / H4 Sniper: damage 45 / 80 (129 -> 72.5625),
    # recovery 0.5 / 0.766667 (1.0 -> 0.652174), magazine 4 / 4 x 2 = 2 (no row), ammo 12 x 6 / 12 = 6 (no row) and 24 x 8 /
    # 20 = 9.6 -> 10 total (inventory 10 - 2 = 8; Original 8 - 2 = 6), speed 1200 x 2799 / 2799, range 120 x 500 / 500, zoom
    # (3.5, 9.5) x (4 / 4, 10 / 9) = 3.5 / 10.556, aim (Halo 4's MODE blocks: Binary 1 / 25, 1.6 / 25; Sniper 1 / 25, 2 / 25)
    # x the H2 Sniper's 1 / 10, 4 / 14 -> 1 / 10, 3.2 / 14; error none (user 4a: Halo 4's own); reload 72 fr (the H2
    # sniper's reload_empty) x 86 / 86 against the port's 86 = x0.837209 on every reload animation
    'catalog': {
        'table': 'balance_Binary_Rifle_Halo4_to_Halo2.json',
        'weapon_tag': BI + r'\binary_rifle',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': BI + r'\binary_rifle', 'field': f, 'block': blk, 'value': v, 'card': card,
              'original': o, **({'nth': nth} if nth else {}), 'note': note}
             for f, blk, nth, v, o, card, note in (
                ('Fire Recovery Time', 'Barrels', 0, 0.652174, 1.0, 'Rate of Fire', '1.0 x 0.5 / 0.766667 (the H2 Sniper / H4 Sniper)'),
                ('Rounds Loaded Maximum', 'Magazines', 0, 2, 2, 'Ammo Loaded', "4 x 2 / 4 = 2 (= Halo 4's; the total derives from it)"),
                ('Rounds Inventory Maximum', 'Magazines', 0, 8, 6, 'Ammo Inventory', '24 x 8 / 20 = 9.6 -> 10 total, 2 loaded'),
                ('Magnification Range', None, 0, 3.5, 4.0, 'Zoom', 'zoom 1: 3.5 x 4 / 4'),
                ('Magnification Range Max', None, 0, 10.555556, 10.0, 'Zoom', 'zoom 2: 9.5 x 10 / 9'),
                ('Autoaim Angle', None, 0, 1.0, 1.0, 'Autoaim', "the H2 Sniper's 1 x 1 / 1 (mode blocks)"),
                ('Autoaim Range', None, 0, 10.0, 25.0, 'Autoaim', "the H2 Sniper's 10 x 25 / 25"),
                ('Magnetism Angle', None, 1, 3.2, 1.6, 'Autoaim', "the H2 Sniper's 4 x 1.6 / 2"),
                ('Magnetism Range', None, 1, 14.0, 25.0, 'Autoaim', "the H2 Sniper's 14 x 25 / 25"))]
            + [{'class': 'proj', 'tag': BI + r'\projectiles\binary_rifle_beam', 'field': f, 'block': None, 'value': v,
                'card': card, 'original': o, 'note': note}
               for f, v, o, card, note in (
                # (the initial 150 is the beam-start launch, boot 1b: not ratioed)
                ('Final Velocity', 1200.0, 2799.0, 'Projectile Velocity', '2799 x 1200 / 2799 (the sniper bullets)'),
                ('Maximum Range', 120.0, 500.0, 'Projectile Range', '500 x 120 / 500'))]
            + [{'class': 'jpt!', 'tag': DM + r'\binary_rifle_bullet', 'field': f, 'block': None, 'value': 72.5625,
                'card': 'Bullet Damage', 'original': 129.0, 'note': '129 x 45 / 80 (user 4a: the one-hit kill left to the ratio)'}
               for f in ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max')]),
        'fp_animations': r'objects\characters\*\fp\weapons\rifle\fp_binary_rifle\fp_binary_rifle',
        # built at Halo 4's own 86 / 71 frames; the ratio's reload = the H2 sniper's 72 fr x 86 / 86
        'reload_mult': round(72.0 / 86.0, 6),
        # FIRE RULE: the Balanced 0.6522 s recovery fires every 20 ticks (0.6667 s): 2.2 % slow, under the 5 % line -> k 1
        # (no row); Original 1.0 s = 30 ticks exactly
        'desc': ("Halo 4's Binary Rifle carried into Halo 2 with its own model, textures, sounds, scope and its own Halo 4 "
                 "first-person animations for both species: a Forerunner two-shot sniper with two zoom levels whose shot "
                 "is a fast orange beam. Balanced through the Sniper Rifle."),
    },

    # step 4b -- port_field_audit.py --port h2:binary_rifle: Halo 4's Binary against the Halo 4 twin of each tag the port tag
    # was CLONED from (the weapon: the sniper; the beam: the Beam Rifle's beam; the damage: the sniper bullet's), both games
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_forerunner_sniper_rifle.weapon',
                              r'objects\weapons\rifle\storm_sniper_rifle\storm_sniper_rifle.weapon'),
                   'projectile': (SW + r'\projectiles\storm_forerunner_sniper_rifle_bullet.projectile',
                                  r'objects\weapons\rifle\storm_beam_rifle\projectiles\storm_beam_rifle_beam.projectile'),
                   'damage_effect': (SW + r'\projectiles\storm_forerunner_sniper_rifle_bullet.damage_effect',
                                     r'objects\weapons\rifle\storm_sniper_rifle\projectiles\storm_sniper_rifle_bullet.damage_effect')},
        'target': {'weapon': (WP, SR + r'\sniper_rifle.weapon'),
                   'projectile': (PJ, BRW + r'\projectiles\beam_rifle_beam.projectile'),
                   'damage_effect': (DM + r'\binary_rifle_bullet.damage_effect', SR + r'\damage_effects\sniper_rifle_bullet.damage_effect')},
        # the first run (2026-12-20, after step 4; out\bi2_4b.txt): list 2's rows written in `numbers`. THE CLOSE-OUT RE-RUN
        # (2026-12-21, out\bi2_4b_final.txt): list 2 = 0 in all three tags; all 61 written values read back ('already'),
        # the glass byte edit 'already'; every list-3 / 4 / 5 row with a Halo 2 field decided here
        'decisions': {
            'magazine / aim / velocity / range / damage / recovery / zoom (list 2, 4, 5)': "Original = Halo 4's own (written, "
                "`numbers`), Balanced = the catalog rows (4a: the Sniper ratio)",
            'ai scariness 5 / illumination recovery 0.2 (list 2, first run)': "the ratio's, written (Halo 4 x the H2 Sniper / "
                "Halo 4's Sniper)",
            "autoaim angle / range 'by name' (list 2, first run: 0 / 0)": "misfires on Halo 4's first aim struct (unzoomed: "
                "none); the zoomed MODE block 1 / 25, 1.6 / 25 written, the sniper's 'aim assists only when zoomed' kept",
            'bounding radius 0.325 / offset 0.1, 0, 0 (list 3)': "Halo 4's own, written (Halo 1's C6 close-out find)",
            'deviation angle (Halo 4 0 first struct / 0.4 zoomed modes; list 3)': "kept 0: the yardstick sniper's (Halo 2 has "
                "one field, no zoom modes)",
            "barrel soft recovery 0.2 (list 3)": "Halo 4's own, written (anchored: fire recovery +4)",
            "barrel deceleration time' 0 / error angle (the dual copy) 0 (list 3)": "Halo 4's 0 / the sniper's dual copy kept: "
                "the port is not dual wielded; the single-wield cone 4 deg written (user 4a), exact zoomed by the sniper's "
                "'use error when unzoomed'",
            "barrel error angle' 4 (list 5)": "Halo 4's own 4 deg (user 4a), written",
            'barrel first person offset (list 3: Halo 4 0)': "the upper barrel's face (0.524 / -0.040 / -0.033, re-measured "
                "after boot 1's FP move); Halo 4 starts its shot from its own marker",
            'first person weapon offset 0 (list 4) / its override 0, 0, -0.01 (no Halo 2 field)': "Halo 4's 0; the FP "
                "position is fp_anims model_offset (0, 0.01, -0.02: user, boot 1) on the pinned base",
            'weapon flags 576 / secondary flags (list 3)': "the sniper's Halo 2 flags kept (the two games' bits differ); the "
                "barrel's 'don't clear fire bit after recovering' is in both",
            'attachments 3 (Halo 4: ready / ammo energy-core effects, the ground effect) / 1 (list 3)': "the port's one = the "
                "sniper's muzzle light on `illumination`; Halo 4's energy-core and ground effects not ported (the LightRifle's "
                "/ Scattershot's ground effects)",
            'zoom effect (Halo 4: scoped_beams -- the scoped glare)': "NOT CARRIED (user 2026-12-20): Halo 2's weapon has no "
                "zoom-effect field",
            'iron sights modifiers spread x0.1 / aim assist modes 3 / aim swim / accuracy penalties / first person fov '
            'scale 1.25 / first time pickup / ammopack rounds 8 / 10 (no Halo 2 fields)': 'not carried',
            'first person block count 1 / 2': "Halo 2's two species (masterchief, dervish) on one FP model, the sniper's",
            'damage effect reporting type / projectile damage reporting type forerunner sniper': "kill feed only (the "
                "sniper's / beam rifle's enums)",
            'projectile initial velocity 6 / acceleration range 0 - 0.4 (list 4)': "deliberate (boots 1b / 1c): the trail "
                "begins at the beam's position after its first update -- a slow launch puts it beside the muzzle; full speed "
                "within 0.4 wu",
            'projectile air damage range 0 - 500 (list 4)': "Halo 4's range (Balanced 120)",
            'projectile water gravity scale 0.2 (list 3)': "Halo 4's own, written (anchored: air damage range +8)",
            "projectile material responses: glass (list 5) and Halo 4's other rows (old + new tables: thin metal / thin "
            "shields overpenetrate)": "glass overpenetrates by a byte edit (a zero element); the Beam Rifle beam's rows "
                "otherwise kept: Halo 2's sniper bullet stops at thin metal / shields too (the yardstick's behaviour). Outskirts' "
                "glass stops the stock Sniper as well (user, boot 1b)",
            'damage flags 268435462 (Halo 4) / 0': "the sniper bullet's Halo 2 flags kept (can cause headshots, forces hard "
                "ping, ignore seat scale); the bits differ",
            'damage instantaneous acceleration 0.5 (list 4)': "Halo 4's own, written",
            # THE CLOSE-OUT RE-CHECK (user 2026-12-22: 'check if every ported step is done, especially 4b'): the 61
            # distinct list-3 / 4 / 5 rows of out\bi2_4b_final.txt matched against the lines above; these had none
            "projectile 'old material responses' (16 rows: Halo 4's OLDER table -- thin metal / thin shields fizzle-or-"
            "bounce at 0.8 chance, liquids overpenetrate, ...; list 3, no Halo 2 field)": "Halo 4 reads its NEWER table "
                "(C5); Halo 2 has one `material responses` block: the Beam Rifle beam's rows + glass (the line above)",
            "projectile 'ai velocity scale (normal)' 0.5 / 'flyby damage response max distance' 1 (list 3)": "no Halo 2 "
                "fields: not carried",
            "weapon object functions 2 (Halo 4: energy_core / ground) and their flags / min value / interpolation; "
            "attachment flags 3 (list 3)": "no Halo 2 counterparts: Halo 4's energy-core / ground attachments are not "
                "ported (the attachments line above); the sniper clone's own functions kept",
            "barrel 'first person offset' block count 1 (Halo 4 per species) (list 3)": "Halo 2 has one point per barrel: "
                "written at the barrel's face (the line above)",
            'zoom effect ticks 1 (list 3)': "with the zoom effect: not carried (user)",
            'the firing damage (binary_rifle_trigger: the sniper\'s rumble / shake; in no audit)': "the sniper's clone "
                "kept; Halo 4's own firing feedback (camera_shake / rumble / damage_response tags) has no Halo 2 twin",
            'the muzzle light (binary_rifle_muzzle_flash: the sniper\'s light, in no audit)': "the re-check found the "
                "sniper's warm light (0.98, 0.80, 0.47) still there; user 2026-12-22 'fix the muzzle light' -> Halo 4's own "
                "firing-light colour (1, 0.05, 0), written (`numbers`); boot 3 (Outskirts): 'the change is good'",
            "the beam's per-material impact sounds (Bungie's bullet_impact_* set inside C3's chain, beside bi_impact)":
                "the same as the Boltshot / LightRifle / Scattershot chains (C3's, confirmed in game): kept",
        },
    },

    # step 7 -- the HUD: a clone of the SNIPER's (the yardstick's: its plate, its two zoom levels, its zoom-gated widgets).
    # THE METER: Halo 4's own shard pips (ui\hud\weapons\forerunner\attach_beam ammo_forerunnersniper: 2 pips in 270 x 36, a
    # pip 120 px) on the sniper strip's 203 x 11 canvas, 2 ticks of 100; one sequence (Balanced 2 too). The sniper HUD
    # swaps the strip for a big 4-bullet column when zoomed (sequence 1): the strip stays at every zoom instead, the
    # column widget never shows (`numbers`: their widget flags)
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\sniper_rifle_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'binary_rifle_meter',
        'donor_hud': r'ui\hud\sniper_rifle',
        'port_hud': r'ui\hud\binary_rifle',
        'weapon': WP,
        'rounds': 2, 'rows': 1,
        'canvas': (203, 11), 'tick_w': 100,
        # BOOT 1 (user: 'shows 4 bullets and uses 2'): the CUI strip decodes at a THIRD of its source (C4's trap: 90 x 12,
        # not 270 x 36) -- pip_w 120 took BOTH shards into each tick -> one shard = 41 px
        'tick_art': {'h3': (H4 + BIUI + 'ammo_forerunnersniper', 0), 'h': 11, 'pip_w': 41},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\binary_rifle_backpack',
        'backpack_size': (62, 30),
        'model_3p': BI_JMS,
        'preview': 'binary_rifle_meter_preview.png',
    },
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\sniper_rifle_bkd',
        'other': NEW_HUD + r'\backgrounds\beam_rifle_bkd',
        'name': 'binary_rifle_bkd',
        'hud': r'ui\hud\binary_rifle',
        'model_3p': BI_JMS,
        # BOOT 1 (user: 'the big HUD icon is no good'): the mesh drawing smears the thin prongs / vents into one ramp
        # (with or without the glow material); Halo 4 draws no HUD icon of the Binary -> the port's own APPROVED pickup
        # glyph (h2_port_glyph's line + body drawing, kept as source\bi_plate_icon.tif) as the coverage (h2_port_hud_plate
        # `icon_art` `png`, new opt-in), filled solid and painted with the plate's ramp
        'icon_art': {'png': SRC + 'bi_plate_icon.tif', 'flip': False},
        # BOOT 1c (user: 'the HUD icon is unchanged' after a ramp change -- green is the plate's, the symbol is marked by
        # BLUE + full alpha, hard-edged): the box was the BR-sized fallback 105..191, but Bungie's sniper symbol spans x
        # 70..195, y 10..31 (measured on sniper_rifle_bkd image 0). The plate behind the symbol is rebuilt by interpolating
        # each row between the pixels either side of the box -- with the box inside the sniper's drawing, those were the
        # SNIPER's blue: its stock left standing and blue ramps across the front rows (the 'smear') -> the sniper's box
        'fallback_box': (68, 197, 5, 34),
        'stretch': 1.4,
    },
    # THE RETICLE PAIR (user 2026-12-20: 'Halo 4's pair'; Halo 1 had one reticle at every zoom, Halo 2 gates widgets by
    # zoom). UNZOOMED, Halo 4's attach_beam.cui_screen at rest (Halo 1's reading): four `outer` brackets 24 x 32 at opacity
    # 0.9 -- centres (-47, -38), (45, -38) flip x, (-47, 39) flip y, (45, 39) flip x+y -- and four `inner_2` ticks 16 x 16
    # at opacity 0.2 at (-69, -12) flip x, (66, -12), (-69, 14) flip x+y, (65, 14) flip y (layout = box top-left). On the
    # sniper HUD's `crosshair` (+ `crosshair_friend`), hidden while zoomed (`numbers`). SIZE: C1's px_per_unit 1.343
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 22,                 # the sniper HUD's crosshair
        'name': 'binary_rifle_reticle',
        'hud': r'ui\hud\binary_rifle',
        'px_per_unit': 1.343,
        # the brackets reach +-77 units = +-103 px: the donor's 40-px canvas clipped them all (first write) -> 212
        'canvas': 212,
        'h4_art': r'ui\hud\weapons\forerunner\attach_beam\bitmap',
        'layout': [('outer', -59, -54, 24, 32, False, False, 0.9),
                   ('outer', 33, -54, 24, 32, True, False, 0.9),
                   ('outer', -59, 23, 24, 32, False, True, 0.9),
                   ('outer', 33, 23, 24, 32, True, True, 0.9),
                   ('inner_2', -77, -20, 16, 16, True, False, 0.2),
                   ('inner_2', 58, -20, 16, 16, False, False, 0.2),
                   ('inner_2', -77, 6, 16, 16, True, True, 0.2),
                   ('inner_2', 57, 6, 16, 16, False, True, 0.2)],
        'preview': 'binary_rifle_reticle_preview.png',
    },
    # ZOOMED (h2_port_reticle --section reticle_zoomed, new opt-in): Halo 4's tightened reticle off the user's 1080p zoom-1
    # screenshot (h4_zoom1.png): four `inner_2` steps, ink 16 x 10 px each centred at +-11 / +-7.5 px = +-7.33 / +-5.0 CUI
    # units (1.5 px a unit), the art at its native 16 x 16 (ink 11 x 7 units, centred 7.33 units into the box; flipped x
    # 8.67), full opacity; top-left and bottom-right mirrored. On the sniper HUD's per-level `5x` / `10x` widgets (left on
    # h2_port_scope's blank: run AFTER the scope), centred (`numbers`)
    'reticle_zoomed': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 22,
        'name': 'binary_rifle_reticle_zoomed',
        'hud': r'ui\hud\binary_rifle',
        'hud_from': NEW_HUD + r'\scope_masks\binary_rifle_scope_blank',
        'widgets': ['5x', '10x'],
        'px_per_unit': 1.343,
        'h4_art': r'ui\hud\weapons\forerunner\attach_beam\bitmap',
        'layout': [('inner_2', -16.0, -12.33, 16, 16, True, False, 1.0),
                   ('inner_2', 0.0, -12.33, 16, 16, False, False, 1.0),
                   ('inner_2', -14.67, -2.33, 16, 16, False, False, 1.0),
                   ('inner_2', -1.33, -2.33, 16, 16, True, False, 1.0)],
        'preview': 'binary_rifle_reticle_zoomed_preview.png',
    },
    # THE SCOPE (user 2026-12-20: stage 1's layout at both zooms; redone 2026-12-29, user: 'they all look bad right now'):
    # Halo 4's whole scope screen, 24 polyart layers, the black vignette over them (h4_polyart_scope's docstring, measured):
    #   python h4_polyart_scope.py "<SRC>scope" ui\hud\weapons\forerunner\attach_beam\attach_beam_scope.cui_screen
    #     --cui --xform 1.039,1.004,0,-118 --vignette 0.6
    # 0.6 of Halo 4's darkness outside the lens (user on the first boot: 'should be a bit lighter outside the lens')
    # FITTED to the user's zoom-1 screenshot (HCEEK data\weapons\binary rifle\scope\h4_zoom1.png): x 1.039, y 1.004, 118.1 px up.
    # C4's route: the LEFT and RIGHT halves (960 x 1080 screen px = 859 x 967 bitmap px at 1.117) on the sniper HUD's left /
    # right zoom widgets (both gated zoom 1 + 2), registered at their top-left corner (offsets in `numbers`); every other
    # sniper zoom widget blank
    'scope': {
        'rel': NEW_HUD + r'\scope_masks',
        'donor': NEW_HUD + r'\scope_masks\sniper_rifle_scope_mask',
        'name': 'binary_rifle_scope_blank',
        'hud': HUD,
        'widgets': ('scope_mask', 'left_crosshair', 'right_crosshair', 'bottom_crosshair', '5x', '10x'),
        'size': (8, 8),
        'art': {'images': [
                    {'widget': 'left_crosshair', 'name': 'binary_rifle_scope_l', 'png': SRC + r'scope\scope_rgba.png',
                     'box': (0, 0, 960, 1080), 'screen_px': 1.117, 'gradient': SCOPE_RGB},
                    {'widget': 'right_crosshair', 'name': 'binary_rifle_scope_r', 'png': SRC + r'scope\scope_rgba.png',
                     'box': (960, 0, 1920, 1080), 'screen_px': 1.117, 'gradient': SCOPE_RGB}],
                'shaders': {'left_crosshair': r'ui\hud\binary_rifle_scope_frame',
                            'right_crosshair': r'ui\hud\binary_rifle_scope_frame'}},
    },

    # step 8 -- the pickup icon at the reserved U+E14F by the H2 ICON RULE (untinted, Bungie's 160 x 62), and the messages
    # (the sniper's sn_* -> bi2_*)
    'glyph': {
        'box': (160, 62),
        'model_3p': BI_JMS,
        'tif': 'binary_rifle_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's / LightRifle's
    },
    'messages': {
        'donor_prefix': 'sn', 'donor_icon': '&sniper',
        'donor_name': 'Sniper Rifle', 'port_name': 'Binary Rifle',
        # (the sniper's lines name it in lower case: 'Picked up a sniper rifle', 'rounds for sniper rifle')
        'names': [('a sniper rifle', 'a Binary Rifle'), ('rounds for sniper rifle', 'rounds for Binary Rifle'),
                  ('round for sniper rifle', 'round for Binary Rifle')],
        'weapon': WP,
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
        # Halo 1's C6: Halo 4's own placement (offset 0) was 'good' at its boot 1 -- not here: BOOT 1 (user: 'move 2
        # units down and 1 unit to the left') -> (0, +0.01 left, -0.02); the shot start re-measured after it (C5)
        'model_offset': (0.0, 0.01, -0.02),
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
                # BOOT 2 (user: 'the end of melee needs to be smoothed into the idle pose'): Halo 4's return still moves 3-5
                # deg a frame at its last frame (f30-33) and then stops dead (Halo 4 blends the next state) -- the C5 fire
                # jerk's shape -> C5's `cut`: the strike kept through f26 (the impact, 17-23 deg a frame), held, and bent
                # into idle over 14 frames by end_into (40 frames in all)
                ('first_person:melee_strike_1', 'first_person:melee_strike_1', {'cut': (26, 40)}),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        # C2 RULE (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species alike -- melee 1.34 deg
        # (fingers 40), ready 0.39 deg / l_thumb 1.6, reload_full 1.38 deg / 1.1 cm (the `spin` node 104 deg off idle) ->
        # their last 8 frames eased onto idle f0 (fire 0.06 deg, reload_empty 0.29: no seam)
        'end_into': dict({a: ('first_person:idle', 0, 8) for a in ('first_person:ready', 'first_person:reload_full')},
                         **{'first_person:melee_strike_1': ('first_person:idle', 0, 14)}),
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

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`), the player bank
    # forerunner_sniper_player (Halo 1's C6 events and layers). THE FIRE: play_wea_forerunner_sniper_player_fire's 6 actions
    # are LAYERS (C4's obj_ specs): randoms 0x2b993bae / 0x091068ba / 0x07d539ba / 0x13f48f32 + the single sounds 0x3d5e806e
    # / 0x272b3727, every source in the bank (no switch). One sound per Halo 4 cue (the frame_event_list): ready @0, melee
    # @0, reload_empty / reload_full their own foley @0, posing var1 a @0 + b @14, var2 a @4 + b @53 (each pair folded into
    # one sound, C4's `~`: the Carbine seed's six slots). The ammo PICKUP: Halo 4's play_weapon_ammo_pickup_fallback in the
    # weapon_sync bank (Halo 1's C6 find: own, no borrow). Drop: the LightRifle's homing_rifle_player event; flyby Halo 4's
    # whizby LARGE on the beam; impact the Forerunner pair (C3's chain)
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\binary_rifle_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'binary_rifle'),
        'audio_key': 'Binary Rifle',
        'wwise_bank': 'forerunner_sniper_player',
        'h4_bank': {
            'bi_fire': ['obj_2b993bae', 'obj_091068ba', 'obj_07d539ba', 'obj_3d5e806e', 'obj_13f48f32', 'obj_272b3727'],
            'bi_fire_lod': ['obj_2b993bae'],
            'bi_dryfire': ['play_wea_forerunner_sniper_player_dry_fire'],
            'bi_ready': ['play_storm_fp_forerunner_sniper_rifle_ready'],
            'bi_melee': ['play_storm_fp_forerunner_sniper_rifle_melee_strike'],
            'bi_reload_empty': ['play_storm_fp_forerunner_sniper_rifle_reload_empty'],
            'bi_reload_full': ['play_storm_fp_forerunner_sniper_rifle_reload_full'],
            'bi_pose1': ['play_sniper_first_person_posing_var1_player_a',
                         'play_sniper_first_person_posing_var1_player_b~0.466667'],
            'bi_pose2': ['play_sniper_first_person_posing_var2_player_a',
                         'play_sniper_first_person_posing_var2_player_b~1.633333'],
            'bi_zoom_in': ['play_wea_forerunner_sniper_player_zoom_in'],
            'bi_zoom_out': ['play_wea_forerunner_sniper_player_zoom_out'],
            'bi_ammo': ['play_weapon_ammo_pickup_fallback@weapon_sync'],
            'bi_drop': ['play_wea_drop_rifle_shotgun_nonplayer@homing_rifle_player'],
            'bi_flyby': ['play_proj_forerunner_whizby_large@proj_forerunner_whizby_large'],
            'bi_impact': ['play_wea_plasma_impact_dirt@plasma_impact_generic',
                          'play_wea_forerunner_impact_generic@forerunner_impact_sweetener']},
        'sounds': {'bi_fire': ('bi_fire', 'weapon_fire'), 'bi_fire_lod': ('bi_fire_lod', 'weapon_fire'),
                   'bi_dryfire': ('bi_dryfire', 'weapon_empty'),
                   'bi_ready': ('bi_ready', 'weapon_ready'), 'bi_melee': ('bi_melee', 'weapon_melee'),
                   'bi_reload_empty': ('bi_reload_empty', 'weapon_reload'),
                   'bi_reload_full': ('bi_reload_full', 'weapon_reload'),
                   'bi_pose1': ('bi_pose1', 'weapon_animation'), 'bi_pose2': ('bi_pose2', 'weapon_animation'),
                   'bi_zoom_in': ('bi_zoom_in', 'weapon_ready'), 'bi_zoom_out': ('bi_zoom_out', 'weapon_ready'),
                   'bi_ammo': ('bi_ammo', 'weapon_ready'),
                   'bi_drop': ('bi_drop', 'object_impacts'),
                   'bi_flyby': ('bi_flyby', 'projectile_flyby'),
                   'bi_impact': ('bi_impact', 'projectile_impact')},
        'repoint_fx': [(r'sound\weapons\scattershot_port\ss_fire', 'bi_fire'),
                       (r'sound\weapons\scattershot_port\ss_fire_lod', 'bi_fire_lod')],
        'repoint_weapon': [(r'sound\weapons\sniper_rifle\zoom_in', 'bi_zoom_in'),
                           (r'sound\weapons\sniper_rifle\zoom_out', 'bi_zoom_out'),
                           (r'sound\weapons\battle_rifle\dryfire', 'bi_dryfire'),
                           (r'sound\weapons\sniper_rifle\sniper_ammo', 'bi_ammo')],
        'repoint_tags': [(PJ, r'sound\weapons\beam_rifle\beam_rifle_flyby', 'bi_flyby'),
                         (FX + r'\binary_rifle.material_effects', r'sound\weapons\lightrifle_port\lr_drop', 'bi_drop'),
                         (FX + r'\binary_rifle_beam.material_effects', r'sound\weapons\boltshot_port\bs_drop', 'bi_drop'),
                         (FX + r'\binary_rifle_beam.material_effects', r'sound\weapons\boltshot_port\bs_impact', 'bi_impact')],
        # the Carbine seed's 6 references (both species) onto the port's FP sounds
        'graph_sounds': (('carbine_posing1', 'bi_pose1'), ('carbine_posing2', 'bi_pose2'),
                         ('carbine_posing3', 'bi_melee'), ('melee_2nd_hit', 'bi_reload_full'),
                         ('ready', 'bi_ready'), ('reload_empty', 'bi_reload_empty')),
        'graph_sound_dir': r'sound\weapons\covenant_carbine' + '\\',
        # BOOT 1 (user: 'like all Halo 4 ports, the firing sounds are too loud'): fire -6 dB against the default -3 (the
        # LightRifle's 'quite a bit'; `gain` = the absolute gain base)
        'gain': {'bi_fire': -9.0, 'bi_fire_lod': -9.0},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_binary_rifle_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_binary_rifle_graphs_before_sounds',
    },
    # BORROWED sounds kept ON PURPOSE (port_sound_refs prints them KEEP)
    'sound_keeps': {r'sound_remastered\weapons\impacts_riccs\plasma_impact_water':
                    "the LightRifle material effects' water entry (a remastered global, the LightRifle's / Scattershot's own)"},

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (2, 6)},
    'residency': {'levels': 'all', 'placements': False},
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_forerunner_sniper_rifle',
                       'donor_weapon': SR + r'\sniper_rifle'},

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

# ------------------------------------------------------------------------------------------------- DONE 2026-12-21
# Six boots, CLASSIC, every point confirmed by the user: Outskirts boots 1 / 1b / 1c (Original: FP position 2 down / 1
#   left, the shard meter one a round, the zoomed reticle centred, the flash calibrated by two moves, fire -6 dB, the plate
#   from the pickup glyph on the sniper's own box, THE BEAM START by a slow launch; Marine trade), The Arbiter boots 2 / 2b
#   (BALANCED: Armed Elite / Grunt / Sentinel, then Jackal / Brute / Drone / Flood at share 1; Elite trade; the Arbiter's
#   hand at the Chief's wrist + C5's finger_from / finger_turn; the melee eased by C5's cut; the zoomed ticks red on target),
#   Outskirts boot 3 (2026-12-22, Original: the muzzle light in Halo 4's firing colour).
# Closing checks (boot 2b's built The Arbiter): port_refs_audit 0 problems (own beam / bullet / trigger damage, melee
#   GLOBAL); port_sound_refs all OWN (no keep left); port_volume #fire -9.2, rest -3.2, headroom 3.2 dB; check 10 (C5's FP
#   flash clone, local, one tick); glyph U+E14F captured (port_glyphs --capture --game halo2); resident (palette in all 13,
#   both test maps). 4b re-run: list 2 = 0 in all three tags, 61 written values + the glass byte edit read back, lists 3 /
#   4 / 5 decided row by row (field_audit decisions). 5b: reports/h2_binary_rifle_5b.txt (Elite minor 2 shots / 0.65 s
#   against the Sniper's 3 / 1.0 s). Fire rule by hand: k 1 (2.2 %). Catalog 15 rows. AI: Halo 4 m020 #26 over the sniper.
#   Not rebuilt into the 13 levels (the batched rebuild: the user's go).

