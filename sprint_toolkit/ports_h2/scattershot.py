r"""Scattershot into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C5, "Step 13") -- the Halo 4 route's first SHOTGUN, alone
(started 2026-12-17). The route: the shared notes' c1_halo4_route.md, C2's RULES and C4's; this file copies
ports_h2/lightrifle.py / suppressor.py section by section, on Halo 2's SHOTGUN (latch, ONE magazine loaded a shell at a
time, a barrel of pellets) with the NEEDLER's shard as the projectile (ports_h2/needle_rifle.py: attach, bounce,
super detonation).

STEP 4a (user 2026-12-17; h2_ss_ttk_4a.py, reports/h2_scattershot_4a.md): the SHOTGUN yardstick; Balanced 4 shards x
18.86 (the plain count ratio 10 x 6 / 15), the cone ratio 10.7 -> 23.3; the SUPER DETONATION ported, Balanced by the
per-shot factor 165 / 157.5 and 4 shards to trigger it (Original Halo 4's 6).

THE SHELL RELOAD (point 1, MEASURED on the stock shotgun, boot 0 2026-12-17, h2_reload_probe.py,
reports/h2_reload_probe.jsonl): `reload_enter` (no round) -> one `reload_continue` a round, the cycle = the continue
ANIMATION's length (16 fr = 0.533 s; the tag's 0.4 s is not the pace), the round added one tick after each continue
ends -> `reload_exit` after the last. The same shape for 12 / 4 / 1 missing. Not Halo 1's (enter = cycle 1,
reload-full for the last round). The stock graph maps exit_empty / exit_full / reload_exit to ONE animation and every
continue / reload_* label to another: the port gives each its own pool entry so boot 1's probe names the label.

THE SHARD (point 2): Halo 4's storm_spread_gun_shard still carries HALO 2'S NEEDLER TABLE as its `old material
responses` (16 rows, the same values: default attach + bounce 0.5 under 55 deg never against units, hard metal
fizzle / bounce 0.95 ...); Halo 4 reads its NEWER `material response` block (4 rows, Halo 1's C5 reading): bounce off
every world surface and Hunter armour (chance 1, 0-90 deg, 0-100 wu/s, frictions 0.1 / 0.1), attach in every other
unit. -> the H2 needler shard clone, every element: default ATTACH + potential BOUNCE at chance 1, 0-90, never against
units (Hunter armour: bounce against units too).

HALO 4 (H4EK 2026-12-17, h3_weapon_values --kit h4 + the shard export): ONE trigger, latch; recovery 0.5 s; the BARREL
fires 6 shards (projectiles per shot 6, point distribution, error 4 -> 7 deg, decay 0.25 s); a shard 12 bullet_slow
(no falloff), 75 -> 10 wu/s over 2 - 3 wu (acceleration range), timer 0.15 - 0.5 s 'immediately', minimum velocity 5,
maximum range 26 (a cap: the fuse ends a free shard at ~3.2 - 6.7 wu); 6 stuck in one target within 0.1 s
super-detonate (250 attached + 40 area; super det. range 0 - 900000; object types 1). Magazine 5 (15 / 20), one shell a
reload (FP reload_enter 14 fr, reload_continue_empty 21 a shell, chamber_1 39 after an empty one). Aim (mode block) 6 /
7, 12 / 6.5. Melee strike_melee. Materials (h4_material_dump, NO functions): mainbody / metal srf_char_blinn_reflection
(albedo 0.827 / 0.634), energy_bar srf_constant_illumscroll (grad_gun_powerup, si (1, 0.416, 0.2) x5).
"""
import os as _os

SS = r'objects\weapons\rifle\scattershot'              # the port's folder (H2EK)
SW = r'objects\weapons\rifle\storm_spread_gun'         # the source's (H4EK)
SG = r'objects\weapons\rifle\shotgun'                  # the weapon donor + yardstick: latch, shell magazine, pellets
ND = r'objects\weapons\pistol\needler'                 # the shard donor: attach, bounce, super detonation
NFX = r'effects\objects\weapons\pistol\needler'
XP = r'effects\impact\explosion_small\needler'
BS = r'objects\weapons\pistol\boltshot'                # C3's orange hardlight bolt chain (cloned, the port's own)
BSFX = r'effects\objects\weapons\pistol\boltshot'
FX = r'effects\objects\weapons\rifle\scattershot'      # the reserved effects folder
H4 = 'h4:'                                             # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_spread_gun.render_model'
SFP = r'objects\characters\storm_fp\weapons\rifle\fp_spread_gun\storm_fp_spread_gun'
SBM = SW + r'\bitmaps\storm_spread_gun_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
SSUI = r'ui\hud\weapons\forerunner\spread_gun\bitmap' + '\\'             # Halo 4's round pips (CUI)
SPR = r'ui\hud\weapons\forerunner\forerunner_spread_gun\bitmap' + '\\'   # Halo 4's crosshair art (CUI)
SS_JMS = H2EK + r'\data' + '\\' + SS + r'\render\scattershot.jms'      # the mesh the HUD art is drawn from
SRC = H2EK + r'\data' + '\\' + SS + r'\source' + '\\'                  # prepared PNGs (h4_standin_diffuse --mode color)
WP = SS + r'\scattershot.weapon'
PJ = SS + r'\projectiles\scattershot_shard.projectile'
DM = SS + r'\damage_effects'
SUPER = DM + r'\scattershot_shard_super_detonation.damage_effect'
ATT = DM + r'\scattershot_shard_attached_super_detonation.damage_effect'
MAT = r'effects\materials\objects\weapons'
# Forerunner orange (C4's, Halo 4's glow si (1, 0.416, 0.2); Halo 1's C5 boot 2: the darker shade 1, 0.33, 0.04)
ORANGE = (1.0, 0.45, 0.1)
# the bar map's colour; at rest the shader tints it back to Halo 4's orange (255 / 115 / 25). BOOT 1 (user: 'the bars do
# not flare when shooting'; the live probe: the weapon's illumination, object +0x1C0, IS 1.0 on a shot falling to 0 over
# 0.5 s): Halo 1's C5 shot colour 255 / 170 / 40 was only 24 % brighter than the rest colour (red already full) -> a pale
# yellow-white 255 / 230 / 160 (57 % brighter), the rest tint (1, 0.5, 0.156) keeping the rest colour the same
FLASH = (1.0, 0.902, 0.627)
# the render model's 11 nodes -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'end_top', 'end', 'end_low', 'cartridge', 'base_float', 'base_low', 'mid', 'end_float', 'mid_top', 'base_top')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)
# NO Dervish wrist offset (the SAW's / Storm Rifle's / Suppressor's / LightRifle's DERVISH_LEFT (0, 0.01, -0.02) is not
# used here): see fp_anims species 'dervish' `finger_from` for boots 2 / 2b
# the Halo 4 FP skeleton less what Halo 2's masterchief arms lack (every storm_fp graph shares the rig)
DROP = (['pedestal', 'aim_pitch', 'aim_yaw'] +
        ['%s_%s' % (s, n) for s in 'lr' for n in
         ('shoulder_helper1', 'shoulder_helper2', 'shoulder_helper3', 'shoulder_helper4',
          'shoulder_fixup', 'upperarm_fixup', 'forearm_helper1', 'forearm_helper2',
          'forearm_helper3', 'forearm_helper4', 'forearm_fixup', 'elbow_fixup', 'elbow_armor',
          'hand_twist', 'wrist_fixup', 'grip', 'pinky0')] +
        ['r_hand_helper1', 'r_hand_helper2', 'r_hand_helper3', 'r_hand_helper4',
         'l_hand_marker_offset'])

# the Boltshot's bolt chain, cloned (C3's orange impact / fizzle / scorch; C4 cloned it whole too): (boltshot, port)
CHAIN = [('boltshot_bolt.material_effects', 'scattershot_shard.material_effects'),
         ('boltshot_streak.contrail', 'scattershot_streak.contrail'),
         ('boltshot_streak.light_volume', 'scattershot_streak.light_volume'),
         ('boltshot_impact.effect', 'scattershot_impact.effect'),
         ('boltshot_fizzle.effect', 'scattershot_fizzle.effect'),
         ('boltshot_fizzle.decal', 'scattershot_fizzle.decal'),
         ('boltshot_fizzle_glow.decal', 'scattershot_fizzle_glow.decal'),
         ('boltshot_impact_soft.effect', 'scattershot_impact_soft.effect'),
         ('boltshot_slow_soft.effect', 'scattershot_slow_soft.effect'),
         ('boltshot_slow_metal.effect', 'scattershot_slow_metal.effect'),
         ('boltshot_burn.decal', 'scattershot_burn.decal'),
         ('boltshot_burn_inner_glow.decal', 'scattershot_burn_inner_glow.decal'),
         ('boltshot_burn_outer_glow.decal', 'scattershot_burn_outer_glow.decal'),
         ('boltshot_fire.effect', 'scattershot_fire.effect')]


def _b(name):
    return BSFX + '\\' + name.rsplit('.', 1)[0]


def _f(name):
    return FX + '\\' + name.rsplit('.', 1)[0]


CONT = ['first_person:reload_continue_empty', 'first_person:reload_continue_full', 'first_person:reload_empty', 'first_person:reload_full']


PORT = {
    'order': 17,
    'wave': 'C5',
    'name': 'Scattershot',
    'source': 'Halo 4',
    'status': 'done',
    'source_tag': SW + r'\storm_spread_gun',
    'reservations': {
        'message_prefix': 'ss2',
        'glyph': 0xE14E,
        'weapon_dir': SS,
        'effects_dir': FX,
        'fp_graph': r'weapons\rifle\fp_scattershot\fp_scattershot',
        'hud': r'ui\hud\scattershot',
        'hud_bitmap_prefix': 'scattershot_',
        'sound_dir': r'sound\weapons\scattershot_port',
    },
    'donor': {'weapon': SG + r'\shotgun', 'message_prefix': 'sg',
              'why': ("Halo 2's SHOTGUN (the yardstick too): latch, ONE magazine loaded a shell at a time (its FP graph "
                      "has reload_enter / continue / exit), one barrel of pellets (10 -> 6 / 4), 3P rifle / sg; the "
                      "shard is the NEEDLER's (attach, bounce, `has super combining explosion` -- Halo 4's shard still "
                      "carries the needler's table), its look C3's orange hardlight chain")},
    'yardstick': {
        # step 4a (user, 2026-12-17; h2_ss_ttk_4a.py, reports/h2_scattershot_4a.md)
        'pick': 'Shotgun',
        'reason': ("user 4a 2026-12-17: 'Shotgun yardstick, 4 shards for balanced as well as the cone ratio. Port the super "
                   "detonation and ratio it for the balance as well, including the needed shards to 4.' H2 value = H2 "
                   "Shotgun x Scattershot / H4 Shotgun: a shot 72 x 165 / 157.5 = 75.43 as 4 shards x 18.857 (the count "
                   "ratio 10 x 6 / 15), recovery 1.0 x 0.5 / 1.0 = 0.5, magazine 12 x 5 / 6 = 10, ammo 36 x 15 / 18 = 30 "
                   "and 48 x 20 / 24 = 40, a shell 16 fr x 21 / 16 (the measured pace is the continue animation: Balanced "
                   "retimes it x0.75), cone H2 8 -> 10 x 4 / 3, 7 / 3 = 10.67 -> 23.33 (Halo 4's shotgun cone is its "
                   "projectile's 3 deg grid), aim ranges H2 6 / 1 x 7 / 5.5, 6.5 / 5.5 (angles 8 / 40). Speed / fuse / "
                   "reach Halo 4's own (the ratio's 18.75 wu/s would crawl: C2's decelerating-projectile rule). Super "
                   "detonation x165 / 157.5: 250 -> 261.9 attached, 40 -> 41.9 area, on 4 stuck shards. DEFAULT = Halo "
                   "4's own numbers"),
        'candidates': {
            'provisional': 'Shotgun',
            'alternatives': ['Energy Blade'],
            'direct': 'none',
            'peers': ['Shotgun', 'Energy Blade', 'Mauler'],
            'why': 'magazine 5 shell by shell, 6 shards, close range, ricochet (H1 pick)',
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, on its
    # OWN 11-node skeleton (b_gun root). Regions default + knight_arm both carry the gun (Halo 1: mesh 0 1128 verts, mesh
    # 1 10814). Markers: the muzzle primary_trigger (copied as muzzle_flash), left_hand / left_hand_elite, primary_ejection
    # (Halo 4's eject port: the per-shot flare). No gun `flashlight` (C2 boot 3). C2 RULE: FP primary_trigger /
    # muzzle_flash lifted from the start (0.01 forward, 0, 0.015 up)
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': SS,
        'world': 'scattershot', 'fp': 'fp_scattershot',
        'materials': {'storm_spread_gun_mainbody_default': 'scattershot_body',
                      'storm_spread_gun_metal_default': 'scattershot_metal',
                      'storm_spread_gun_energy_bar_default': 'scattershot_glow'},
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite',
                    'primary_ejection': 'primary_ejection'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        # BOOT 1c (user: 'the muzzle flash is happening inside the weapon and not in front of the muzzle ... we can start
        # by moving it away from the player'): the lifted marker sat 1.2 units BEHIND the barrel's front (JMS x 26.76 vs
        # the tip 27.95) -- the firing effect plays at primary_trigger -> 0.01 -> 0.04 forward (1.8 units past the tip);
        # the shot start is the barrels' first person offset (step 4), not this marker. BOOT 1d (user: 'needs to be moved
        # further and there is at least one more flash playing, a seemingly common trap for H4 ports') -> 0.07 (4.8 units
        # past the tip); the extra flash: the 6 shards' streaks (contrail + light volume) lit 2.2 cm INSIDE the barrel's
        # front (the shot start, step 4)
        # BOOT 1e (user: still too close -- video) -> 0.10 (7.8 units past the tip; along the barrel a step moves the flash
        # ~20 px on screen, the gun's front still covers part of it)
        # BOOT 1g-1i, CALIBRATED BY POKE (the FP model's markers moved in the staged map): forward never read as moving
        # (along the barrel a step is ~20 px); +6 cm UP took the flash from 'inside the gun' to 'around the muzzle' /
        # 'a bit higher', +4.5 cm 'slightly right and down' -> +5.25 cm up, 1 cm left. The FP flash draws LOW in game
        # (C2's rule said ~3 cm; here ~5): the marker sits 6.75 cm above the bore line to show the flash AT the muzzle
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.10, 0.01, 0.0675)),
                           'muzzle_flash': ((0.0, 0.0, 0.0), (0.10, 0.01, 0.0675))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['scattershot', r'scattershot\fp_scattershot'],
        'fine_weld': True,
        # C4's z-fight, MEASURED at step 1 (2026-12-17): the energy bars' 1182 vertices sit 0.14 / 0.71 / 1.79 mm (p10 / p50 /
        # p90) from the nearest body vertex, 47 % under 0.6 mm -- the LightRifle's case (median 0.5 mm) -> its decal_lift
        'decal_lift': {'scattershot_glow': 0.06},
    },
    # step 2 -- kind 'h3' with prepared PNGs (the Boltshot's / LightRifle's colour mode): RGB = Halo 4's colour map x
    # albedo_tint, A = the control map's R (Halo 2's env mask), on the SMG's bare-metal shader; Halo 4's SIGNED DXN normal
    # map ('bump_snorm'). THE GLOW: Halo 4's energy bars scroll grad_gun_powerup (lit on one half of U, a bell across V:
    # 0.09 / 0.31 / 0.67 / 0.97 / 1.0 / 0.77 / 0.4 / 0.1) at si x5 -- Halo 2 has no scroll here: the bell across every
    # bar at a 0.25 floor, coloured the shot's FLASH (ss_glow.png: the shader tints it to orange at rest, step 3), on the
    # fuel rod's bloom shader (C2-C4's)
    #   python h4_standin_diffuse.py <SBM>storm_spread_gun_control.bitmap <SRC>ss_body_base.png
    #          --mode color --color <SBM>storm_spread_gun_diff.bitmap --tint 0.827   (ss_metal_base.png: 0.634)
    'textures': {
        'kind': 'h3',
        'rel': SS + r'\bitmaps',
        'shaders_dir': SS + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(SRC + 'ss_body_base.png', 'scattershot', r'objects\weapons\rifle\smg\bitmaps\smg', 'color', (1024, 512)),
                    (SRC + 'ss_metal_base.png', 'scattershot_metal', r'objects\weapons\rifle\smg\bitmaps\smg', 'color',
                     (1024, 512)),
                    (H4 + SBM + 'storm_spread_gun_normal.bitmap', 'scattershot_bump',
                     r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'bump_snorm', (1024, 512)),
                    (SRC + 'ss_glow.png', 'scattershot_glow', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     'color', (256, 32)),
                    # THE SHARD (the needler's crystal, step 3): its two flat MAGENTA maps (h2_bitmap_colors: 103 / 38 / 105 a 126,
                    # the specular 195 / 72 / 200) as Forerunner orange at the same peak brightness (ss_shard*.png)
                    (SRC + 'ss_shard.png', 'scattershot_shard', ND + r'\bitmaps\needler_needles', 'color', None),
                    (SRC + 'ss_shard_spec.png', 'scattershot_shard_spec', ND + r'\bitmaps\needler_needles_specular_mask',
                     'color', None)],
        'shaders': [
            ('scattershot_body', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': SS + r'\bitmaps\scattershot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': SS + r'\bitmaps\scattershot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': SS + r'\bitmaps\scattershot'}),
            ('scattershot_metal', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': SS + r'\bitmaps\scattershot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': SS + r'\bitmaps\scattershot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': SS + r'\bitmaps\scattershot_metal'}),
            ('scattershot_glow', r'objects\weapons\support_high\flak_cannon\shaders\flak_cannon_glowing', {
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_illum': SS + r'\bitmaps\scattershot_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_bump': SS + r'\bitmaps\scattershot_bump',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon': SS + r'\bitmaps\scattershot_glow'}),
            # the shard's crystal (the needler's luminous transparent shader, its maps orange)
            ('scattershot_shard', ND + r'\shaders\needler_luminous', {
                ND + r'\bitmaps\needler_needles': SS + r'\bitmaps\scattershot_shard',
                ND + r'\bitmaps\needler_needles_specular_mask': SS + r'\bitmaps\scattershot_shard_spec'}),
        ],
        'report_rows': [(SS + r'\bitmaps\scattershot_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },
    # step 3 -- h2_port_weapon.py: the SHOTGUN's weapon (latch, the shell magazine, one barrel of pellets, 3P rifle / sg) and
    # .model; the shard = the NEEDLER's (attach, bounce, `has super combining explosion`, its super detonation tags) with
    # its crystal on the port's orange shader and C3's orange hardlight look (contrail, light volume, impact chain), its
    # impact damage the SHOTGUN PELLET's (bullet_slow: Halo 4's group, the shotgun's responses), its single detonation a
    # zero clone (Halo 4 names no detonation / attached detonation damage: only the 6-shard super detonation hurts)
    'weapon': {
        'weapon': WP,
        'clones': ([(SG + r'\shotgun.weapon', WP),
                    (SG + r'\shotgun.model', SS + r'\scattershot.model'),
                    (ND + r'\projectiles\needler_shard\needler_shard.projectile', PJ),
                    (ND + r'\projectiles\needler_shard\needler_shard.model', SS + r'\projectiles\scattershot_shard.model'),
                    (ND + r'\projectiles\needler_shard\needler_shard.render_model',
                     SS + r'\projectiles\scattershot_shard.render_model'),
                    (SG + r'\damage_effects\shotgun_bullet.damage_effect', DM + r'\scattershot_shard_impact.damage_effect'),
                    (ND + r'\damage_effects\needler_shard_detonation.damage_effect', DM + r'\scattershot_shard_detonation.damage_effect'),
                    (ND + r'\damage_effects\needler_shard_super_detonation.damage_effect',
                     DM + r'\scattershot_shard_super_detonation.damage_effect'),
                    (ND + r'\damage_effects\needler_shard_attached_super_detonation.damage_effect',
                     DM + r'\scattershot_shard_attached_super_detonation.damage_effect'),
                    (SG + r'\damage_effects\shotgun_trigger.damage_effect', DM + r'\scattershot_trigger.damage_effect'),
                    # the WEAPON's material effects: the shotgun's tag is its PELLET's too (50+ bullet impact sounds) -- the
                    # LightRifle's (drops only, its own lr_drop: repointed at step 10) instead
                    (r'effects\objects\weapons\rifle\light_rifle\light_rifle.material_effects', FX + r'\scattershot.material_effects'),
                    (r'effects\objects\weapons\rifle\shotgun\muzzle_flash.light', FX + r'\scattershot_muzzle_flash.light'),
                    # the super detonation's look: the needler's, its colours made orange (`byte_edits`), its lens own
                    (XP + r'\super_detonation.effect', FX + r'\scattershot_super_detonation.effect'),
                    (NFX + r'\super_detonation.lens_flare', FX + r'\scattershot_super_detonation.lens_flare')]
                   + [(BSFX + '\\' + a, FX + '\\' + b) for a, b in CHAIN]),
        # THE SUPER DETONATION'S COLOUR (the needler clone): each emitter's tint is a function whose colours are BGRA bytes
        # -- smoke magenta ff6cff -> orange 1e78ff and violet f55c96 -> dark orange 1450c8; ember magenta -> orange, pale
        # pink ffb7ff -> pale orange 60c8ff; the additive burst lavender ffc1e3 / f497dd -> 80d0ff / 3090ff; the shard
        # debris magenta ff80ff -> 1e80ff (Halo 4's sg__super_detonate is a hardlight orange burst). Whole runs, unique
        # THE PER-SHOT FLARE (point 4; Halo 4 flares the bars from `eject_port`, recovery 1.0; Halo 1's C5 'the original also
        # lights up on every shot'): the bar map is the FLASH colour (255 / 170 / 40, ss_glow.png); the glow shader's
        # self_illum_color slot (the fuel rod's, input empty) becomes a TRANSITION on the weapon's `illumination` -- at rest
        # FLASH x (1, 0.675, 0.637) = Halo 4's orange, on a shot x1 = the flash, fading over the barrel's illumination
        # recovery (0.5 s, step 4: the shotgun's muzzle light rides `illumination` too). No stock Halo 2 tag names an
        # ejection-port function; `illumination` drives a shader in Halo 2 (C4's cards). C4: textures RESEED the shaders --
        # re-run h2_port_weapon and h2_port_numbers after them
        'function_edits': [(SS + r'\shaders\scattershot_glow.shader',
                            '01200000ffffff000000000000000000ffffff000000803f0000803f',
                            # (boot 1: the rest tint BGRA a2acff (1, 0.675, 0.635) -> 2880ff (1, 0.5, 0.156), the map pale)
                            '022003002880ffff0000000000000000ffffffff000000000000803f000000000000803f')],
        'string_id_fills': [(SS + r'\shaders\scattershot_glow.shader', 'input name', 'animation properties', 0, 0,
                             'illumination')],
        'byte_edits': [(FX + r'\scattershot_super_detonation.effect',
                        '04200000ff6cff000000803f00000000f55c96000000000000000000',
                        '042000001e78ff000000803f000000001450c8000000000000000000'),
                       (FX + r'\scattershot_super_detonation.effect',
                        '01210000ff6cff000000803f00000000ffb7ff000000803f0000803f',
                        '012100001e78ff000000803f0000000060c8ff000000803f0000803f'),
                       (FX + r'\scattershot_super_detonation.effect',
                        '01210000ffc1e3000000803f00000000f497dd000000803f0000803f',
                        '0121000080d0ff000000803f000000003090ff000000803f0000803f'),
                       (FX + r'\scattershot_super_detonation.effect',
                        '01200000ff80ff000000803f00000000ffffffff0000803f0000803f',
                        '012000001e80ff000000803f00000000ffffffff0000803f0000803f')] + [
            # BOOT 1i (user: 'Second burst is gone ... I can still see the green flash'): the FP flash (system 0, both
            # emitters) lives ONE tick (0.1 -> 0.03 s): the burst came from its 2nd / 3rd tick (the video: 3 frames, the
            # burst from frame 2, while the gun kicks 4.65 cm back in one frame). The lifespan function is byte-identical
            # in all five emitters (3P too), so each FP one is found beside system 0 emitter 0's UNIQUE size (1.5 - 2):
            # emitter 0's lifespan just BEFORE it, emitter 1's the first AFTER it ('within' keeps a re-run off the 3P ones)
            (FX + r'\scattershot_fire.effect', '01000000cdcccc3dcdcccc3d00000000000000000000803f0000803f',
             '010000008fc2f53c8fc2f53c00000000000000000000803f0000803f',
             {'before' if k == 0 else 'after': '010100000000c03f0000004000000000000000000000803f0000803f',
              'within': 256 if k == 0 else 512})
            for k in (0, 1)],
        'wiring': [
            (WP, 'hlmt', SG + r'\shotgun', SS + r'\scattershot', 'world model'),
            # (the shotgun .model names mode / coll / jmad by ONE pooled path: nth 0 each; its 3P weapon graph `jmad` stays
            # Bungie's -- it animates the shotgun's own nodes by name, none of which the port has)
            (SS + r'\scattershot.model', 'mode', SG + r'\shotgun', SS + r'\scattershot', 'the world render model', {'nth': 0}),
            (SS + r'\scattershot.model', 'coll', SG + r'\shotgun', SS + r'\scattershot', 'the hull (step 5)', {'nth': 0}),
            (WP, 'mode', SG + r'\fp_shotgun\fp_shotgun', SS + r'\fp_scattershot\fp_scattershot',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', SG + r'\fp_shotgun\fp_shotgun', SS + r'\fp_scattershot\fp_scattershot',
             'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\rifle\fp_shotgun\fp_shotgun',
             r'objects\characters\masterchief\fp\weapons\rifle\fp_scattershot\fp_scattershot',
             "Master Chief FP graph: Halo 4's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\rifle\fp_shotgun\fp_shotgun',
             r'objects\characters\dervish\fp\weapons\rifle\fp_scattershot\fp_scattershot',
             "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'foot', MAT + r'\shotgun', FX + r'\scattershot', 'material effects (the weapon)'),
            (WP, 'nhdt', r'ui\hud\shotgun', r'ui\hud\scattershot', 'its own HUD (step 7)'),
            (WP, 'ligh', r'effects\objects\weapons\rifle\shotgun\muzzle_flash', FX + r'\scattershot_muzzle_flash',
             'the muzzle light'),
            (WP, 'proj', SG + r'\projectiles\shotgun_bullet', PJ[:-len('.projectile')], 'the shard'),
            (WP, 'effe', r'effects\objects\weapons\rifle\shotgun\shotgun_firing', _f('scattershot_fire.effect'),
             "firing effect (C2-C4's Forerunner flash)"),
            (WP, 'jpt!', SG + r'\damage_effects\shotgun_trigger', DM + r'\scattershot_trigger', 'firing damage'),
            # the shard (the needler's)
            (PJ, 'hlmt', ND + r'\projectiles\needler_shard\needler_shard', SS + r'\projectiles\scattershot_shard',
             "the shard's model"),
            (SS + r'\projectiles\scattershot_shard.model', 'mode', ND + r'\projectiles\needler_shard\needler_shard',
             SS + r'\projectiles\scattershot_shard', "the shard's render model"),
            (SS + r'\projectiles\scattershot_shard.render_model', 'shad', ND + r'\shaders\needler_luminous',
             SS + r'\shaders\scattershot_shard', "the crystal's shader (orange)"),
            (PJ, 'jpt!', ND + r'\damage_effects\needler_shard_impact', DM + r'\scattershot_shard_impact',
             "impact damage (the shotgun pellet's clone: bullet_slow)"),
            (PJ, 'jpt!', ND + r'\damage_effects\needler_shard_detonation', DM + r'\scattershot_shard_detonation',
             'detonation damage: zero, as Halo 4', {'nth': 0}),
            (PJ, 'jpt!', ND + r'\damage_effects\needler_shard_detonation', DM + r'\scattershot_shard_detonation',
             'attached detonation damage: zero, as Halo 4', {'nth': 0}),
            (PJ, 'jpt!', ND + r'\damage_effects\needler_shard_super_detonation', DM + r'\scattershot_shard_super_detonation',
             'super detonation damage'),
            (PJ, 'jpt!', ND + r'\damage_effects\needler_shard_attached_super_detonation',
             DM + r'\scattershot_shard_attached_super_detonation', 'super attached detonation damage'),
            # Halo 4: sg_detonate (airborne) / sg_impact (ground) -- both the hardlight impact (C3's orange chain)
            (PJ, 'effe', XP + r'\airborne_detonation', _f('scattershot_impact.effect'), 'detonation effect (airborne)'),
            (PJ, 'effe', XP + r'\standard_detonation', _f('scattershot_impact.effect'), 'detonation effect (ground)'),
            (PJ, 'effe', XP + r'\super_detonation', _f('scattershot_super_detonation.effect'), 'super detonation'),
            (_f('scattershot_super_detonation.effect') + '.effect', 'lens', NFX + r'\super_detonation',
             _f('scattershot_super_detonation.lens_flare'), "the super detonation's flare (orange)"),
            (PJ, 'foot', r'effects\materials\objects\weapons\needler', _f('scattershot_shard.material_effects'),
             'impact material effects (C3 chain)'),
            (PJ, 'cont', NFX + r'\projectile', _f('scattershot_streak.contrail'), 'the trail (C3 streak)'),
            (PJ, 'MGS2', NFX + r'\needle', _f('scattershot_streak.light_volume'), 'the light volume (C3 streak)'),
            # C3's chain inside itself (as C4's)
            (_f('scattershot_shard.material_effects') + '.material_effects', 'effe', _b('boltshot_impact_soft.effect'),
             _f('scattershot_impact_soft.effect'), 'soft terrain (C3 boot 1)'),
            (_f('scattershot_impact.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('scattershot_burn.decal'), 'its scorch'),
            (_f('scattershot_impact_soft.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('scattershot_burn.decal'), 'its scorch'),
            (_f('scattershot_slow_soft.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('scattershot_burn.decal'), 'its scorch'),
            (_f('scattershot_slow_metal.effect') + '.effect', 'deca', _b('boltshot_burn.decal'), _f('scattershot_burn.decal'), 'its scorch'),
            (_f('scattershot_fizzle.effect') + '.effect', 'deca', _b('boltshot_fizzle.decal'), _f('scattershot_fizzle.decal'), 'the fizzle decal'),
            (_f('scattershot_fizzle.effect') + '.effect', 'deca', _b('boltshot_fizzle_glow.decal'), _f('scattershot_fizzle_glow.decal'),
             'the fizzle glow decal'),
            (_f('scattershot_burn.decal') + '.decal', 'deca', _b('boltshot_burn_inner_glow.decal'),
             _f('scattershot_burn_inner_glow.decal'), 'the scorch chain: its inner glow'),
            (_f('scattershot_burn_inner_glow.decal') + '.decal', 'deca', _b('boltshot_burn_outer_glow.decal'),
             _f('scattershot_burn_outer_glow.decal'), 'the scorch chain: its outer glow'),
        ],
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response), smash_melee(_response)',
                    "every rifle's melee (Halo 4: strike_melee; the shotgun's 3rd hit smash)"),
                   (r'objects\powerups\shotgun_ammo\shotgun_ammo', "the shotgun's ammo pickup (its rounds are the shotgun's)"),
                   (SG + r'\shotgun.model_animation_graph', "the .model's 3P weapon graph (the shotgun's nodes: animates none of the port's)")],
    },
    # step 4 -- h2_port_numbers.py: Halo 4's OWN numbers (the ORIGINAL; Balanced = the 4a ratios in the catalog).
    'numbers': {
        'numbers': [
            # THE TRIGGER: the shotgun's latch kept. THE BARREL: Halo 4's recovery 0.5 paces it (the shotgun's rate 0 kept: a
            # latch fires one shot a press, the recovery is the pace), 6 shards a shot, the random point cone 4 -> 7 deg
            # (the single-wield copy, nth 1; minimum error 0), Halo 4's bloom decay 0.25 s, no ramp
            (WP, 'fire recovery time', 'barrels', 0, 0, 0.5),
            (WP, 'projectiles per shot', 'barrels', 0, 0, 6),
            (WP, 'error angle', 'barrels', 0, 1, [4.0, 7.0]),
            (WP, 'minimum error', 'barrels', 0, 1, 0.0),
            # (the shotgun's ramp reads 0: no ramp kept; the decay pinned by h2_field_anchor on the LightRifle: rounds per shot +18
            # -- pin() probes it)
            (WP, 'deceleration time', 'barrels', 0, 1, 0.25, {'anchor': ('rounds per shot', 18)}),
            # THE MAGAZINE: Halo 4's 5 (15 / 20), ONE shell a reload (the shotgun's). The reload time = Halo 4's shell
            # (continue_empty 21 fr = 0.7 s): boot 0 measured the shell pace = the continue ANIMATION (16 fr, not the tag's
            # 0.4); the tag time is set to the same so the pace holds if the engine takes the longer of the two
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 5),
            (WP, 'rounds total initial', 'magazines', 0, 0, 15),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 20),
            (WP, 'reload time', 'magazines', 0, 0, 0.7),
            # AIM from Halo 4's MODE block (C1's reading): 6 / 7, 12 / 6.5
            (WP, 'autoaim angle', '', 0, 0, 6.0),
            (WP, 'autoaim range', '', 0, 0, 7.0),
            (WP, 'magnetism angle', '', 0, 1, 12.0),
            (WP, 'magnetism range', '', 0, 1, 6.5),
            # the FP position lives in fp_anims model_offset (the DMR's rule): the weapon field 0
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # the SHOT START (C2's rule, from the start): the shotgun's first person offset 0,0,0 -> the posed FP muzzle
            # (h2_fp_marker_pose after step 9: primary_trigger view 0.366 / -0.046 / -0.016, forward / left / up, both
            # species, idle = fire = posing) less the flash lift (0.01 forward, 0.015 up); a zero run: the Suppressor's anchor.
            # BOOT 1b (user: 'I think the muzzle flash is not at the right position'): the FP went 3 then 4 units down, this
            # did not -- the shards left 2.8 cm above the flash. Re-measured (h2_fp_marker_pose, model_offset -0.04): the
            # marker 0.366 / -0.046 / -0.056, the barrel front's centre up -0.0586 (the flash 0.28 cm above it, the firing
            # effect plays at primary_trigger) -> the front centre (the LightRifle's boot-1 iris rule). BOOT 1d (user: 'at least
            # one more flash'): forward 0.356 sat 2.2 cm behind the barrel's TIP (view 0.378) -- each shard carries C3's
            # streak (contrail + light volume): six lit inside the gun's front -> 0.38, the tip
            (WP, 'first person offset', 'barrels', 0, 0, [0.38, -0.046, -0.059],
             {'anchor': ('illumination recovery time', -52)}),
            # BOOT 1e (the user's video, 33 frames at 30 fps: 'Still there, so I made a video for both issues'): the FP flash
            # (lifespan 0.1 s = 3 frames) shows at the muzzle in the shot frame only; frame 2 a burst RIGHT of the gun body,
            # half behind it, frame 3 a haze above the front sight -- the model's marker stays 5.3 cm ahead of the barrel front
            # through all 16 fire frames (posed per frame, both species), and no shard lands near (the decals are on the far
            # wall). Reading: the 'local' flash is born at the FP muzzle and then follows another location hidden behind the
            # FP gun, revealed by this gun's 4.5 cm kick (the Suppressor's small kick never showed it) -> the FP system in WORLD
            # coordinates (0; Bungie's shotgun draws its FP smoke so): it stays where it was born. A DIAGNOSTIC too: a burst
            # still there is not the FP flash
            # BOOT 1f-1i (pokes on the staged map, h2_map_poke): WORLD removed the burst but the flash stayed where it was
            # born ('when I move it's where it was created') -- every Bungie FP flash is LOCAL (shotgun, SMG, BR, magnum,
            # carbine, needler, plasma rifle, brute shot, sniper, beam rifle; world = smoke / casings only), and at a walk the
            # camera moves up to 7.5 cm a tick -> back to LOCAL (1); the burst is killed by a ONE-TICK lifespan instead
            # (byte_edits, step 3). The burst is NOT the 3P gun (its marker poked 15 cm left: the burst stayed right)
            (FX + r'\scattershot_fire.effect', 'coordinate system', 'particle systems', 0, 0, 1),
            # THE SHARD (the needler's clone): Halo 4's 75 -> 10 wu/s over its first 2 - 3 wu, unguided, the fuse 0.15 -
            # 0.5 s started IMMEDIATELY (a free shard dies at ~3.2 - 6.7 wu), minimum velocity 5, range 26 (a cap)
            (PJ, 'initial velocity', '', 0, 0, 75.0),
            (PJ, 'final velocity', '', 0, 0, 10.0),
            (PJ, 'acceleration range', '', 0, 0, [2.0, 3.0]),
            (PJ, 'guided angular velocity (lower)', '', 0, 0, 0.0),
            (PJ, 'guided angular velocity (upper)', '', 0, 0, 0.0),
            (PJ, 'targeted leading fraction', '', 0, 0, 0.0),
            (PJ, 'detonation timer starts', '', 0, 0, 0),
            (PJ, 'timer', '', 0, 0, [0.15, 0.5]),
            (PJ, 'minimum velocity', '', 0, 0, 5.0),
            (PJ, 'maximum range', '', 0, 0, 26.0),
            (PJ, 'air damage range', '', 0, 0, [0.0, 60.0]),
            # THE SUPER DETONATION: Halo 4 6 stuck within 0.1 s; Halo 2 combines ABOVE its count (B2: field = wanted - 1),
            # no time window (the 0.5 s fuse bounds it)
            (PJ, 'super det. projectile count', '', 0, 0, 5),
            # THE RESPONSES (point 2): Halo 4's NEWER table on the needler's 7 rows -- world: default ATTACH + potential
            # BOUNCE at chance 1, 0 - 90 deg, never against units, no noise, frictions 0.1 / 0.1 (the velocity window 0,
            # 0 = any, the needler's own); the units' rows (default_material, energy_shield_thick) attach; Hunter armour
            # (hard_metal_solid_cov_hunter -> hard_metal_solid) BOUNCES against units too: that row's DEFAULT is bounce
        # (an element: flags, response, an old effect reference, material name, response#1 [-4 from the chance], flags#1 [-2],
        # chance, between, and, an old reference, scale effects by, angular noise [+40], velocity noise, an old detonation
        # reference, initial friction [+64], maximum distance, parallel friction [+72], perpendicular friction [+76]; zero
        # fields pinned by the chance -- the liquids' chance reads 0 too: by their initial friction 0.5 / 0.75, kept)
        ] + [x for i in (0, 3, 5, 6) for x in (
            (PJ, 'response', 'material responses', i, 0, 3),                 # attach
            (PJ, 'response', 'material responses', i, 1, 4),                 # bounce
            (PJ, 'chance fraction', 'material responses', i, 0, 1.0),
            (PJ, 'flags', 'material responses', i, 1, 2, {'anchor': ('chance fraction', -2)}),   # never against units
            (PJ, 'between', 'material responses', i, 0, [0.0, 90.0]),
            (PJ, 'angular noise', 'material responses', i, 0, 0.0),
            (PJ, 'parallel friction', 'material responses', i, 0, 0.1, {'anchor': ('chance fraction', 72)}),
            (PJ, 'perpendicular friction', 'material responses', i, 0, 0.1))] + [x for i in (1, 2) for x in (
            # the liquids: overpenetrate / impact -> Halo 4's default row (water is world: attach / bounce as above)
            (PJ, 'response', 'material responses', i, 0, 3),
            (PJ, 'response', 'material responses', i, 1, 4, {'anchor': ('initial friction', -68)}),
            (PJ, 'flags', 'material responses', i, 1, 2, {'anchor': ('initial friction', -66)}),
            (PJ, 'chance fraction', 'material responses', i, 0, 1.0, {'anchor': ('initial friction', -64)}),
            (PJ, 'between', 'material responses', i, 0, [0.0, 90.0], {'anchor': ('initial friction', -60)}),
            (PJ, 'parallel friction', 'material responses', i, 0, 0.1, {'anchor': ('initial friction', 8)}),
            (PJ, 'perpendicular friction', 'material responses', i, 0, 0.1, {'anchor': ('initial friction', 12)}))] + [
            # hard_metal_solid: BOUNCE by default (Hunter armour, hard_metal_solid_cov_hunter, falls back to it: Halo 4's
            # Hunter row bounces against units); its potential bounce flags 0 already
            (PJ, 'response', 'material responses', 4, 0, 4),
            (PJ, 'response', 'material responses', 4, 1, 4),
            (PJ, 'chance fraction', 'material responses', 4, 0, 1.0),
            (PJ, 'between', 'material responses', 4, 0, [0.0, 90.0]),
            (PJ, 'angular noise', 'material responses', 4, 0, 0.0),
            (PJ, 'parallel friction', 'material responses', 4, 0, 0.1, {'anchor': ('chance fraction', 72)}),
            (PJ, 'perpendicular friction', 'material responses', 4, 0, 0.1),
            # THE DAMAGE. A shard: 12 bullet_slow-class (the shotgun pellet's clone), no falloff (lower = upper),
            # acceleration 0.06
            (DM + r'\scattershot_shard_impact.damage_effect', 'damage lower bound', '', 0, 0, 12.0),
            (DM + r'\scattershot_shard_impact.damage_effect', 'damage upper bound', '', 0, 0, [12.0, 12.0]),
            (DM + r'\scattershot_shard_impact.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.06),
            # a single shard's end hurts nothing (Halo 4 names no detonation damage)
            (DM + r'\scattershot_shard_detonation.damage_effect', 'damage lower bound', '', 0, 0, 0.0),
            (DM + r'\scattershot_shard_detonation.damage_effect', 'damage upper bound', '', 0, 0, [0.0, 0.0]),
            (DM + r'\scattershot_shard_detonation.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.0),
            # the area blast: 10 - 40 over 0.375 - 1.25 wu, core 0.3, high explosive, acceleration 2, shake 8
            (SUPER, 'radius', '', 0, 0, [0.375, 1.25]),
            (SUPER, 'AOE core radius', '', 0, 0, 0.3),
            (SUPER, 'damage lower bound', '', 0, 0, 10.0),
            (SUPER, 'damage upper bound', '', 0, 0, [40.0, 40.0]),
            (SUPER, 'instantaneous acceleration', '', 0, 0, 2.0),
            (SUPER, 'active camouflage damage', '', 0, 0, 1.0),
            # the attached blast: 35 - 250, the same radii (placed from the area blast's layout: the Needle Rifle's
            # anchors), acceleration 2.75
            (ATT, 'damage lower bound', '', 0, 0, 35.0),
            (ATT, 'damage upper bound', '', 0, 0, [250.0, 250.0]),
            (ATT, 'radius', '', 0, 0, [0.375, 1.25], {'anchor': ('damage lower bound', -28)}),
            (ATT, 'AOE core radius', '', 0, 0, 0.3, {'anchor': ('damage lower bound', -4)}),
            (ATT, 'active camouflage damage', '', 0, 0, 1.0),
            # step 4b (port_field_audit --port h2:scattershot, 2026-12-17), list 2 of the shard's impact: Halo 4's own shard
            # values (target = the yardstick's twin there, so the ratio is Halo 4's value): camo 0.2, rider transfer 0, the
            # forward / outward push 0.12 / 0.2, 3 / 0.5 / 0.2
            (DM + r'\scattershot_shard_impact.damage_effect', 'active camouflage damage', '', 0, 0, 0.2),
            (DM + r'\scattershot_shard_impact.damage_effect', 'rider maximum transfer damage scale', '', 0, 0, 0.0),
            (DM + r'\scattershot_shard_impact.damage_effect', 'forward radius', '', 0, 0, 0.12),
            (DM + r'\scattershot_shard_impact.damage_effect', 'forward exponent', '', 0, 0, 0.2),
            (DM + r'\scattershot_shard_impact.damage_effect', 'outward velocity', '', 0, 0, 3.0),
            (DM + r'\scattershot_shard_impact.damage_effect', 'outward radius', '', 0, 0, 0.5),
            (DM + r'\scattershot_shard_impact.damage_effect', 'outward exponent', '', 0, 0, 0.2),
            # the bar flare's fade (the `illumination` the glow shader reads) -- 0.5 s, see step 3
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.5),
            # C4 boot 1 from the start: the fuel rod glow clone's GREEN emissive -> orange, emissive power 5 -> 8
            (SS + r'\shaders\scattershot_glow.shader', 'const color', 'parameters', 2, 0, list(ORANGE)),
            (SS + r'\shaders\scattershot_glow.shader', 'const value', 'parameters', 4, 0, 8.0),
            # THE MUZZLE LIGHT (rework 2026-12-22, user: 'change the Scattershot light the same way, no boot needed' -- the
            # Binary Rifle's C6 find: a cloned light is in no audit): the shotgun's pale yellow (0.96, 0.91, 0.69) -> Halo
            # 4's own firing light (fx\muzzle_flash.cheap_light `color`: BGRA 00 1f ff ff = (1, 0.122, 0)). NOT booted
            (FX + r'\scattershot_muzzle_flash.light', 'diffuse upper bound', '', 0, 0, [1.0, 0.122, 0.0]),
            (FX + r'\scattershot_muzzle_flash.light', 'specular upper bound', '', 0, 0, [1.0, 0.122, 0.0]),
            # the super detonation's flare: the needler's pink-white (1, 0.81, 1) -> orange-white
            (FX + r'\scattershot_super_detonation.lens_flare', 'color', 'reflections', 0, 0, [1.0, 0.7, 0.4]),
        ],
        'skipped': [
            ("the super detonation's 0.1 s window", 'no Halo 2 field: stuck shards count until they detonate (0.5 s fuse)'),
            ("barrel rate (Halo 4's 30/s)", "the shotgun's 0 kept: a latch fires one shot a press, the recovery is the pace"),
        ],
    },
    # make_port_catalog_h2.py scattershot: the BALANCED rows (user 4a 2026-12-17: the Shotgun yardstick, 4 shards, the cone
    # ratio, the super detonation ratioed and 4 shards to trigger it), over an EMPTY table (balance_Scattershot_Halo4_to_
    # Halo2.json; C3's / C4's way). x H2 Shotgun / H4 Shotgun: a shot 165 / 157.5 (x1.047619) as 4 shards (10 x 6 / 15) of
    # 18.857, recovery x1 (0.5), magazine 12 x 5 / 6 = 10, ammo 36 x 15 / 18 = 30 and 48 x 20 / 24 = 40 (inventory 40 - 10 =
    # 30), the shell 0.4 x 21 / 16 = 0.525 (the reload animations x0.75: the measured pace is the continue animation's
    # length), cone 8 -> 10 x 4 / 3, 7 / 3 = 10.667 -> 23.333, aim the shotgun's angles 8 / 16 x1 (Halo 4's 6 / 12 = its
    # shotgun's), ranges 6 / 6 x 7 / 5.5, 6.5 / 5.5 = 7.636 / 7.091; speed / fuse / reach Halo 4's own (no rows); the super
    # detonation x1.047619 (250 -> 261.9, 35 -> 36.67; 40 -> 41.9, 10 -> 10.48) on 4 shards (field 3: Halo 2 fires above it)
    'catalog': {
        'table': 'balance_Scattershot_Halo4_to_Halo2.json',
        'weapon_tag': SS + r'\scattershot',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': SS + r'\scattershot', 'field': f, 'block': blk, 'value': v, 'card': card, 'original': o,
              **({'nth': nth} if nth else {}), 'note': note}
             for f, blk, nth, v, o, card, note in (
                ('Projectiles Per Shot', 'Barrels', 0, 4, 6, 'Projectiles Per Shot', "user 4a: 4 shards (10 x 6 / 15)"),
                ('Error Angle', 'Barrels', 1, 10.666667, 4.0, 'Accuracy', "the cone: the H2 shotgun's 8 x 4 / 3"),
                ('Error Angle Max', 'Barrels', 1, 23.333333, 7.0, 'Accuracy', "the cone: the H2 shotgun's 10 x 7 / 3"),
                ('Rounds Loaded Maximum', 'Magazines', 0, 10, 5, 'Ammo Loaded', '12 x 5 / 6'),
                ('Rounds Total Initial', 'Magazines', 0, 30, 15, 'Ammo Inventory', '36 x 15 / 18'),
                ('Rounds Inventory Maximum', 'Magazines', 0, 30, 15, 'Ammo Inventory', '48 x 20 / 24 = 40 total, 10 loaded'),
                ('Reload Time', 'Magazines', 0, 0.525, 0.7, 'Magazine', "a shell 0.4 x 21 / 16 (the animations x0.75 too)"),
                ('Autoaim Angle', None, 0, 8.0, 6.0, 'Autoaim', "the H2 shotgun's 8 x 6 / 6"),
                ('Autoaim Range', None, 0, 7.636364, 7.0, 'Autoaim', "the H2 shotgun's 6 x 7 / 5.5"),
                ('Magnetism Angle', None, 1, 16.0, 12.0, 'Autoaim', "the H2 shotgun's 16 x 12 / 12"),
                ('Magnetism Range', None, 1, 7.090909, 6.5, 'Autoaim', "the H2 shotgun's 6 x 6.5 / 5.5"))]
            + [{'class': 'proj', 'tag': SS + r'\projectiles\scattershot_shard', 'field': 'Super Detonation Projectile Count',
                'block': None, 'value': 3, 'original': 5, 'card': 'Supercombine Shard Count',
                'note': "user 4a: 4 shards trigger it (Halo 2 detonates ABOVE the count: B2)"}]
            + [{'class': 'jpt!', 'tag': DM + '\\' + dm, 'field': f, 'block': None, 'value': v, 'card': card, 'original': o,
                'note': note}
               for dm, f, v, o, card, note in (
                ('scattershot_shard_impact', 'Damage Lower Bound', 18.857143, 12.0, 'Bullet Damage', 'a shard: 12 x 10 / 4 x 165 / 157.5 / 1.6667 = 18.857 (no falloff)'),
                ('scattershot_shard_impact', 'Damage Upper Bound', 18.857143, 12.0, 'Bullet Damage', 'a shard: 75.43 a shot / 4'),
                ('scattershot_shard_impact', 'Damage Upper Bound Max', 18.857143, 12.0, 'Bullet Damage', 'a shard: 75.43 a shot / 4'),
                ('scattershot_shard_attached_super_detonation', 'Damage Lower Bound', 36.666667, 35.0, 'Explosion Damage', 'x 165 / 157.5'),
                ('scattershot_shard_attached_super_detonation', 'Damage Upper Bound', 261.904762, 250.0, 'Explosion Damage', 'x 165 / 157.5'),
                ('scattershot_shard_attached_super_detonation', 'Damage Upper Bound Max', 261.904762, 250.0, 'Explosion Damage', 'x 165 / 157.5'),
                ('scattershot_shard_super_detonation', 'Damage Lower Bound', 10.47619, 10.0, 'Explosion Damage', 'x 165 / 157.5'),
                ('scattershot_shard_super_detonation', 'Damage Upper Bound', 41.904762, 40.0, 'Explosion Damage', 'x 165 / 157.5'),
                ('scattershot_shard_super_detonation', 'Damage Upper Bound Max', 41.904762, 40.0, 'Explosion Damage', 'x 165 / 157.5'))]
            # the meter's 10-pip art (sequence 1, `meter` sequences) for Balanced's 10-round magazine (the Mauler's rows; the
            # shotgun HUD's meter is bitmap widget 1, ammo_meter_single)
            + [{'class': 'nhdt', 'tag': r'ui\hud\scattershot', 'field': '%s Sequence Index' % scr, 'block': 'Bitmap Widgets',
                'index': 1, 'value': 1, 'card': None, 'original': 0,
                'note': 'ammo meter: the 10-pip art for the 10-round Balanced magazine'} for scr in ('Fullscreen', 'Halfscreen')]),
        'fp_animations': r'objects\characters\*\fp\weapons\rifle\fp_scattershot\fp_scattershot',
        # built at Halo 4's 21 frames a shell (0.7 s); Balanced 0.525 = x0.75 (the enhancer retimes every FP animation named
        # *reload*: the enter, the four shell loops, reload_exit -- not exit_empty / exit_full)
        'reload_mult': 0.75,
        # FIRE RULE: the 0.5 s recovery = 15 ticks exactly, both boxes -> k 1.0 (no row)
        'desc': ("Halo 4's Scattershot carried into Halo 2 with its own model, textures, sounds, HUD and its own Halo 4 "
                 "first-person animations for both species: a Forerunner shotgun loaded a shell at a time, whose hardlight "
                 "shards bounce off walls and super-detonate when they stick together. Balanced through the Shotgun."),
    },

    # step 4b -- port_field_audit.py --port h2:scattershot: Halo 4's Scattershot against the Halo 4 twin of each tag the port
    # tag was CLONED from (the weapon: the shotgun; the shard: the needler's; the impact damage: the shotgun pellet's), both
    # games. The super detonation pair by `field_audit_super` (Halo 4's shard / needler super detonations)
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_spread_gun.weapon', r'objects\weapons\rifle\storm_shotgun\storm_shotgun.weapon'),
                   'projectile': (SW + r'\projectiles\storm_spread_gun_shard.projectile',
                                  r"objects\weapons\pistol\storm_needler\projectiles" + r'\storm_needler_shard.projectile'),
                   'damage_effect': (SW + r'\projectiles\damage_effects\storm_spread_gun_shard_impact.damage_effect',
                                     r'objects\weapons\rifle\storm_shotgun\projectiles\storm_shotgun_bullet.damage_effect')},
        'target': {'weapon': (WP, SG + r'\shotgun.weapon'),
                   'projectile': (PJ, ND + r'\projectiles\needler_shard\needler_shard.projectile'),
                   'damage_effect': (DM + r'\scattershot_shard_impact.damage_effect', SG + r'\damage_effects\shotgun_bullet.damage_effect')},
        # the first run (2026-12-17, after step 4; out\ss2_4b_*.txt): list 2 rows in `numbers`; the rest decided here
        'decisions': {
            'magazine / aim / velocity / range / damage / recovery / error / super count (list 2, 4, 5)': "Original = Halo "
                "4's own (written, `numbers`), Balanced = the catalog rows (4a)",
            "projectiles per shot -> 60 (list 2)": "degenerate: Halo 4's shotgun keeps its 15 pellets in its projectile's "
                "conical spread (Halo 1's C5 decision); 6 written",
            "magnetism range 'by name (closest path)' -> 1.18 (list 2)": "misfires on Halo 2's first aim struct (40 / 1, the "
                "shotgun's); Halo 4's mode block 12 / 6.5 is written to the second (the LightRifle's reading)",
            "super det. projectile count -> 6 (list 2: H4 needler 7 = H2 needler 7)": "kept 5: Halo 4's 6 must mean AT LEAST "
                "6 (one shot holds 6 shards, recovery 0.5 > the 0.1 s window), Halo 2 detonates ABOVE its count (B2, measured)",
            "barrel error angle (the DUAL copy, list 3: 10 -> 12)": "the shotgun's dual copy kept: the port is not dual wielded",
            'chamber time (Halo 4 0, its shotgun 1.167; list 3)': "0 (Halo 4's own = the shotgun's own Halo 2 value)",
            'illumination recovery 0.04 -> 0.5 (list 4)': "deliberate: the bars' per-shot flare rides `illumination` (step 3)",
            "the shard's response table (list 5, 46 rows)": "Halo 4's NEWER `material response` table (step 4): world bounce, "
                "units attach, Hunter armour bounce",
            'projectile flags / detonation timer starts / timer / acceleration range (list 3)': "Halo 2's 9 (super combining "
                "+ oriented along velocity), immediately, 0.15 - 0.5, 2 - 3 written (Halo 4's own)",
            "attached super detonation upper 250 -> 285.7 by the needler ratio (field_audit_super list 2)": "Halo 4's own 250 "
                "(Original); Balanced = the shotgun per-shot factor (4a: 261.9)",
            "area super detonation shake radius 8 -> 17.1 (field_audit_area list 2)": "Halo 4's own 8 (= the needler clone's)",
            'damage / projectile reporting type spread gun': "no Halo 2 value: the kill feed only (the needler's / shotgun's)",
            # THE CLOSE-OUT RE-CHECK (2026-12-19, user: 'check if every ported step is done, especially 4b'): every row of
            # lists 3 / 4 / 5 in all three audits (out\ss2_close_4b*.txt, written values read back) has a line here
            'barrel deceleration time 0.25 (list 4)': "Halo 4's own (both source tags agree), written; read back 0.25",
            'first person weapon offset 0 (list 4) / its override 0,0,-0.015 (list 3, no Halo 2 field)': "Halo 4's 0; the FP "
                "position is fp_anims model_offset z -0.04 (user, boots 1 / 1b) on the pinned base",
            "barrel minimum error 0 (list 5; the Shotgun's 2)": "written: Halo 4's bloom on the single-wield copy (`numbers`); "
                "the cone is the error angle (Original 4-7, Balanced 10.67-23.33)",
            'barrel first person offset 0.38 / -0.046 / -0.059 (list 5)': "the barrel TIP (boot 1e: a marker-measured start sat "
                "inside the bore), re-measured after every FP move",
            "lightmap shadow mode 'always' (list 3)": "the Shotgun clone's 'default' kept (a lightmap-bake setting)",
            'object functions 5 (Halo 4) / 2 (list 3)': "Halo 4's power / ground / reload functions drive its attachments (not "
                "ported, below); the Shotgun clone's kept; the per-shot flare rides `illumination`",
            'weapon attachments 4 (Halo 4: flashlight, power_on, ground, reload effects) / 1 (list 3)': "the port's one = the "
                "muzzle light at primary_trigger on `illumination` (the flare, step 3); Halo 2's flashlight is the player's "
                "(the Arbiter flashlight rule); power_on / ground / reload effects not ported (the LightRifle's ground effects)",
            'aim assist modes (Halo 4 two; falloff ranges, stick time / angle; list 3)': "no Halo 2 fields; mode 0's autoaim / "
                "magnetism written to Halo 2's second aim struct (the magnetism row above)",
            'deviation angle 0 (list 3)': "kept 0 (the Shotgun's and Halo 4's)",
            'first time pickup type / ammopack rounds 20 / 25 (list 3)': "no Halo 2 fields (the Ammopack trait is Halo 4's)",
            'projectile attachments 3 (Halo 4: the energy ball + two attached-shard sounds) / 2 (list 3)': "the energy ball = "
                "C3's streak light volume + contrail (the look confirmed in game); Halo 4's stuck-shard loops (needler hum, "
                "needle rifle attach) NOT carried -- Halo 2's own needler shard has none either (open: the user's call)",
            'danger stimuli / danger group burst counts / super det. time 0.1 / ai velocity and guided scales / guided angular '
            'velocity at rest / guided error radius (projectile list 3)': "no Halo 2 fields; the shards are not guided (Halo "
                "4's 0); Halo 2's supercombine window is its own (the count rule above)",
            "the projectile's `material response` rows (list 3: Halo 4's newer table)": "written into Halo 2's `material "
                "responses` (the list 5 line above)",
            'damage effect custom response labels / damage sounds (list 3)': 'no Halo 2 fields',
            'area / attached super detonation flags (list 3: Halo 4 long flags) and secondary flags': "the Needler clone's "
                "Halo 2 flags kept (area 32 = detonates explosives; attached 24736 = flaming death / detonates explosives / "
                "...): the two games' bits differ; secondary flags: no Halo 2 field",
            'area / attached super radius 0.375-1.25, aoe core 0.3, active camouflage damage 1, instantaneous acceleration 2 '
            '(list 4)': "Halo 4's own (both source tags agree), written; read back",
            'damage effect list 2, 8 already written (camouflage damage, acceleration, rider transfer, forward / outward)': "read "
                "back at the re-check",
            "the plain detonation damage (scattershot_shard_detonation: in no audit -- Halo 4 names none)": "zero, written "
                "(damage 0 / 0, acceleration 0; read back at the re-check): a single shard's end hurts nothing",
        },
    },
    'field_audit_super': {
        'source_kit': 'H4EK',
        'source': {'damage_effect': (SW + r'\projectiles\damage_effects\storm_spread_gun_shard_attached_super_detonation.damage_effect',
                                     r"objects\weapons\pistol\storm_needler\projectiles" + r'\damage_effects\storm_needler_shard_attached_super_detonation.damage_effect')},
        'target': {'damage_effect': (ATT, ND + r'\damage_effects\needler_shard_attached_super_detonation.damage_effect')},
    },
    'field_audit_area': {
        'source_kit': 'H4EK',
        'source': {'damage_effect': (SW + r'\projectiles\damage_effects\storm_spread_gun_shard_super_detonation.damage_effect',
                                     r"objects\weapons\pistol\storm_needler\projectiles" + r'\damage_effects\storm_needler_shard_super_detonation.damage_effect')},
        'target': {'damage_effect': (SUPER, ND + r'\damage_effects\needler_shard_super_detonation.damage_effect')},
    },

    # step 5 -- the SHOTGUN's authored hull (tool extract-collision-data), scaled per axis to the port's render mesh, on the
    # port's own skeleton (the Spiker's / LightRifle's nodes_from_render)
    'collision': {
        'donor': SG + r'\shotgun',
        'port': SS + r'\scattershot',
        'src': r'shotgun\collision\shotgun_collision.jms',
        'out': SS + r'\collision\scattershot.jms',
        'port_render_jms': SS + r'\render\scattershot.jms',
        'donor_render_jms': r'shotgun\render\shotgun_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
    },
    # step 7 -- the HUD: a clone of the SHOTGUN's (the yardstick's: its 202 x 28 meter, its rifle plate). THE METER: Halo 4's
    # own pip (ui\hud\weapons\forerunner\spread_gun ammo_spreadgun: 5 slanted pips, 48 px a pip in a 285 x 39 strip, the
    # first one found by its gap) -- one meter a magazine (the Mauler's `sequences`): seq 0 Original's 5, seq 1 Balanced's
    # 10 (the catalog's Balanced rows pick it)
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\shotgun_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'scattershot_meter',
        'donor_hud': r'ui\hud\shotgun',
        'port_hud': r'ui\hud\scattershot',
        'weapon': WP,
        'rounds': 5, 'rows': 1,
        'sequences': [{'rounds': 5, 'tick_w': 34}, {'rounds': 10, 'tick_w': 17}],
        'canvas': (202, 28), 'tick_w': 34,
        # (C4's trap: the CUI art decodes DOWNSCALED, 95 x 13 for the strip; one pip = 48 of 285 source px = 16 px)
        'tick_art': {'h3': (H4 + SSUI + 'ammo_spreadgun', 0), 'h': 24, 'pip_w': 16},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\scattershot_backpack',
        'backpack_size': (62, 30),
        'model_3p': SS_JMS,
        'preview': 'scattershot_meter_preview.png',
    },
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\shotgun_bkd',
        'other': NEW_HUD + r'\backgrounds\smg_bkd',
        'name': 'scattershot_bkd',
        'hud': r'ui\hud\scattershot',
        'model_3p': SS_JMS,
        'fallback_box': (105, 191, 5, 34),
        'stretch': 1.4,
    },
    # Halo 4's crosshair, read off its CUI screen (ui\hud\weapons\forerunner\spread_gun\spread_gun.cui_screen, h4_cusc_dump
    # overlay 0): ONE `right_tick` = the `spread` ring (forerunner_spread_gun\bitmap\spread, 384 x 384), 128 x 128 at
    # (-61.5, -63.5), scaled 0.8 about its centre (64, 64) -> 102.4 at (-48.7, -50.7), opacity 0.8; its spread animation
    # (reticule_spread) not reproduced. SIZE: C1's px_per_unit 1.343
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 16,
        'name': 'scattershot_reticle',
        'hud': r'ui\hud\scattershot',
        'px_per_unit': 1.343,
        'h4_art': r'ui\hud\weapons\forerunner\forerunner_spread_gun\bitmap',
        'layout': [('spread', -48.7, -50.7, 102.4, 102.4, False, False, 0.8)],
        'preview': 'scattershot_reticle_preview.png',
    },

    # step 8 -- the pickup icon at the reserved U+E14E by the H2 ICON RULE (untinted, Bungie's 160 x 62), and the messages
    # (the shotgun's sg_* -> ss2_*)
    'glyph': {
        'box': (160, 62),
        'model_3p': SS_JMS,
        'tif': 'scattershot_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's / LightRifle's
    },
    'messages': {
        'donor_prefix': 'sg', 'donor_icon': '&shotgun',
        'donor_name': 'Shotgun', 'port_name': 'Scattershot',
        # (the shotgun's lines name it in lower case: 'Picked up a shotgun', 'shells for shotgun')
        'names': [('a shotgun', 'a Scattershot'), ('shells for shotgun', 'shells for Scattershot'),
                  ('shell for shotgun', 'shell for Scattershot')],
        'weapon': WP,
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (C1-C4's route): Halo 4's OWN FP animations (the Foundry dump
    # out\h4_fp\storm_fp_spread_gun.json, 25 animations), the arms RE-SOLVED onto Halo 2's masterchief, the Dervish re-posed
    # with the SAW's three rules from the start; C2's pin_base. Seeded from Bungie's H2 SHOTGUN graphs (rifle / sg, the shell
    # reload labels, 8 sound slots). Not reproduced: ready_initial, first_time_pickup, sprint / jump / land / fall /
    # acceleration_screens (no Halo 2 slot).
    # THE SHELL RELOAD (point 1, MEASURED at boot 0 on the stock shotgun): reload_enter (no round) -> one continue a round
    # (the round at the animation's END) -> an exit. The stock graph maps all four continue labels to one animation and
    # all three exit labels to another; here EACH LABEL GETS ITS OWN animation, so boot 1's probe (h2_reload_probe) names
    # the label the engine asks for: the four continue labels = Halo 4's reload_continue_empty (ONE shell, 21 fr = 0.7 s
    # a round: the measured pace), exit_empty = Halo 4's chamber_1 (the pump after an empty magazine), reload_exit /
    # exit_full = Halo 4's reload_enter REVERSED (Halo 4 has no exit with rounds left; Halo 1's exit-full). No frame
    # events on any reload animation (the stock shotgun's carry none; Halo 4's loop has a primary keyframe at 14, which
    # Halo 2 would count the round at: B4) -- source_events 'frames' (new opt-in, proof ss1)
    'fp_anims': {
        # Halo 1's C5: Halo 4's own placement (offset 0); BOOT 1 (user): 'lower the FP position by 3 units' -> -0.03;
        # BOOT 1b: 'lower FP one more unit' -> -0.04 (the barrels' first person offset re-measured after it)
        'model_offset': (0.0, 0.0, -0.04),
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
                ('first_person:posing:var1', 'first_person:posing:var0', {'loop': True}),
                ('first_person:posing:var2', 'first_person:posing:var1', {'loop': True}),
                ('first_person:ready', 'first_person:ready'),
                ('first_person:put_away', 'first_person:put_away'),
                # BOOT 1 (user: 'the gun might be jerking slightly on the end of every shot'): Halo 4's fire_1 is 24 fr
                # (0.8 s) against the 0.5 s refire -- Halo 2 restarts it from idle mid-return (1.5 cm / 2 deg off) ->
                # the kick (frames 0-4) kept, the return sampled 2.1x: 15 fr = the refire, ending on idle. BOOT 1b (user:
                # 'the jerk after every shot is not fixed. It's on every single shot'): Halo 4's return arrives INTO idle at
                # 3.1 deg a frame (it blends the next state), the 2.1x copy at 4.4 deg then 0.3 -- a dead stop. -> `cut`:
                # Halo 4's frames 0-8 (the kick to 11 deg / 5 cm), the rest held and bent into idle by end_into over 8
                # frames: a bell <= 2.0 deg / 0.94 cm a frame, the last 0.5 deg, ON idle (sim. 2026-12-17)
                ('first_person:fire_1:var1', 'first_person:fire_1', {'cut': (8, 15)}),
                ('first_person:reload_enter', 'first_person:reload_enter')]
               # BOOT 1 MEASURED (reports/h2_reload_probe.jsonl): Halo 2 asks reload_continue_EMPTY only for the first
               # shell of an empty magazine, reload_continue_FULL for every other one, reload_exit at the end (exit_empty
               # / exit_full / reload_empty / reload_full never). The user's B: the empty reload's first shell = Halo 4's
               # shell + its chamber_1 (the pump: load one, rack, load the rest; 21 + 39 = 60 fr, +1.3 s on an empty
               # reload only), its last 12 frames eased into the shell loop's first frame (chamber_1 ends at idle)
               + [('first_person:reload_continue_empty', c) for c in CONT if c != 'first_person:reload_continue_empty']
               + [('first_person:reload_continue_empty', 'first_person:reload_continue_empty',
                   {'then': 'first_person:chamber_1', 'frames': 60})]
               # BOOT 1 (user: 'the end of the reloading animation, the movement jerks into idle'): the reversed enter
               # put Halo 4's blended-in start (13.7 deg / 2.6 cm a frame) at the very end -> the exits HOLD the shell
               # loop's pose and ease it into idle over 15 frames (<= 1.6 deg a frame); frame 0 = the loop's pose (the
               # exit shows one tick between shells)
               + [('first_person:chamber_1', 'first_person:exit_empty'),
                  ('first_person:reload_continue_empty', 'first_person:exit_full', {'hold': 15}),
                  ('first_person:reload_continue_empty', 'first_person:reload_exit', {'hold': 15}),
                  ('first_person:melee_strike_1', 'first_person:melee_strike_1'),
                  ('first_person:melee_strike_2', 'first_person:melee_strike_2'),
                  ('first_person:throw_grenade', 'first_person:throw_grenade'),
                  ('first_person:moving', 'first_person:moving'),
                  ('first_person:look', 'first_person:overlays'),
                  ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        # SEAMS (h2_fp_anim_seams + the reload chain by hand, 2026-12-17): the chain enter -> loop -> loop -> exits is
        # smooth (<= 1.4 mm / 1 deg); Halo 4's reload_enter STARTS 6.5 cm (l_hand 7 cm) off idle / fire's end (Halo 4 blends
        # into it) -> `start_from` (new opt-in, proof ss2) eases its first 6 frames out of idle f0; the reversed exits
        # therefore end 6.5 cm off idle -> end_into idle, 6; ready 1.14 deg / melee 1 0.66 deg -> end_into idle, 8 (C2)
        'start_from': {'first_person:reload_enter': ('first_person:idle', 0, 6)},
        'end_into': {'first_person:fire_1': ('first_person:idle', 0, 8),
                     'first_person:exit_full': ('first_person:idle', 0, 15),
                     'first_person:reload_exit': ('first_person:idle', 0, 15),
                     'first_person:reload_continue_empty': ('first_person:reload_continue_full', 0, 12),
                     'first_person:ready': ('first_person:idle', 0, 8),
                     'first_person:melee_strike_1': ('first_person:idle', 0, 8)},
        # Halo 4's FRAME events (its .frame_event_list) and one sound per Halo 4 cue at its frame (the SAW's rule); the
        # seed's 8 sound slots carry the port's 8 FP sounds (`sounds` graph_sounds)
        'source_events': {
            'cues': dict([
                ('first_person:ready', [('ss_ready', 0)]),
                ('first_person:melee_strike_1', [('ss_melee1', 0)]),
                ('first_person:melee_strike_2', [('ss_melee2', 0)]),
                ('first_person:posing:var0', [('ss_pose0', 0)]),
                ('first_person:posing:var1', [('ss_pose1', 0)]),
                ('first_person:reload_enter', [('ss_reload_enter', 0)]),
                ('first_person:exit_empty', [('ss_chamber', 0)]),
                ('first_person:reload_continue_empty', [('ss_reload', 0), ('ss_chamber', 21)])]
                + [(c, [('ss_reload', 0)]) for c in CONT if c != 'first_person:reload_continue_empty']),
            'frames': dict((a, []) for a in ['first_person:reload_enter', 'first_person:exit_empty',
                                             'first_person:exit_full', 'first_person:reload_exit'] + CONT)},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var0': 0.5, 'first_person:posing:var1': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\rifle\fp_scattershot',
                'seed': r'objects\characters\masterchief\fp\weapons\rifle\fp_shotgun\fp_shotgun'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\rifle\fp_scattershot',
                'seed': r'objects\characters\dervish\fp\weapons\rifle\fp_shotgun\fp_shotgun',
                # the SAW's three Dervish rules (H2_PORT_PLAN "SAW rework" 1-3), from the start
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var0', 'first_person:posing:var1']},
                # THE LEFT HAND, boots 2 / 2b on 04a:
                # BOOT 2 (user: 'one finger is inside the weapon', the idle): the SAW's wrist offset (0, 0.01, -0.02) was
                # keyed by Halo 2 names, but hand_offset_anims is looked up by the SOURCE (Halo 4) animation -- fire_1
                # (Halo 4's fire_1:var1), the second fidget (posing:var2) and the pump (chamber_1) carried none: the hand
                # jumped 2.2 units up into the gun on every shot. Keyed right and moved 1 out / 0.5 lower (fewest digit
                # vertices inside), BOOT 2b (user: 'the hand is now off the gun. It's the idle animation that is
                # problematic'): the palm hung 4.5 under the gun. The vertex COUNT cannot judge a grip (the LightRifle's
                # lesson again: judge the palm against the underside, h2_fp_hand_check palm). AT THE CHIEF'S OWN WRIST the
                # Dervish palm sits on the underside (gap -0.26; the Arbiter's accepted -0.30) and ANY sideways move pushes
                # the fingers wrapping the far side into the gun -- the two culprits were the thumbs: the Elite's l_pinky
                # is a second thumb at the palm's base, and along the Chief's little finger (up the far side of Halo 4's
                # fat fore-end) it rose through the middle of the gun; the thumb poked the lower-left corner. Re-aimed
                # (h2_port_fp_anims `finger_from`, new): both along the Chief's INDEX -- they lie under the gun beside
                # the index, the ring wraps the far side; idle f0 digit vertices inside 181 -> 0 (pinky along the ring:
                # 112, along the middle: 44; thumb along the middle 117, the pinky 135). No wrist offset at all.
                # BOOT 2c (user: 'I don't see any of the finger in idle now. This is better than before, but shouldn't
                # they be somewhere?'): the thumb along the index hid under the gun, where the Chief's rises along the
                # LEFT side. The thumb keeps its own Chief thumb and turns 15 deg outward about the gun's up axis
                # (h2_port_fp_anims `finger_turn`, new; the axis in the hand's frame = the gun's up at idle f0):
                # thumb vertices inside at idle f0 / f50: 79 / 87 at 0 deg, 0 / 0 from 15 deg; 15 keeps it along the
                # gun's side like the Chief's (20 stands off). Aiming at the Chief thumb's joints ('points') left 58
                'finger_from': {'l_pinky': 'l_index'},
                'finger_turn': {'l_thumb': ((-0.1034, -0.9447, 0.3114), 15.0)}},
        },
        'weapon_dir': SS + r'\fp_scattershot',
    },

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`), the player bank
    # spread_gun_player (Halo 1's C5 events and layer picks). Fire = a random crack of 4 + 4 single layers + a random
    # tail of 4 (Halo 1's HIRC reading); the shell loop = three random layers; enter / chamber (Halo 4's reload_exit, on
    # chamber_1) / ready / melee = random sets; posing var1 = idle_b parts 1 / 2 / 3 at 0 / 40 / 70 fr, var2 = idle_b
    # part 1 @0 + idle_a part 2 @50 (Halo 4's own cues; folded into one sound each: the seed's slots). The shard's end
    # (sg_detonate's spreadgun_proj_explode) on the C3 impact effect the detonations play; flyby Halo 4's whizby LARGE
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\scattershot_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'scattershot'),
        'audio_key': 'Scattershot',
        'wwise_bank': 'spread_gun_player',
        'h4_bank': {
            'ss_fire': ['play_weapons_storm_spreadgun_fire_player:0,1,2,3', 'play_weapons_storm_spreadgun_fire_player:4',
                        'play_weapons_storm_spreadgun_fire_player:5', 'play_weapons_storm_spreadgun_fire_player:6',
                        'play_weapons_storm_spreadgun_fire_player:7', 'play_weapons_storm_spreadgun_fire_player:8,9,10,11'],
            'ss_fire_lod': ['play_weapons_storm_spreadgun_fire_player:8,9,10,11'],
            'ss_dryfire': ['play_wea_spreadgun_player_dry_fire_empty'],
            'ss_ready': ['play_wea_spreadgun_ready:0,1,2,3'],
            'ss_melee1': ['play_wea_spread1_foley_melee_player:0,1,2'],
            'ss_melee2': ['play_wea_spread2_foley_melee_player'],
            'ss_pose0': ['play_wea_spreadgun_idle_b_part_1', 'play_wea_spreadgun_idle_b_part_2~1.333333',
                         'play_wea_spreadgun_idle_b_part_3~2.333333'],
            'ss_pose1': ['play_wea_spreadgun_idle_b_part_1', 'play_wea_spreadgun_idle_a_part_2~1.666667'],
            'ss_reload_enter': ['play_wea_spreadgun_player_reload_enter:0,1,2'],
            'ss_reload': ['play_wea_spreadgun_player_reload_loop:0,1,2', 'play_wea_spreadgun_player_reload_loop:3,4,5',
                          'play_wea_spreadgun_player_reload_loop:6,7,8,9,10,11'],
            'ss_chamber': ['play_wea_spreadgun_player_reload_exit:0,1'],
            'ss_drop': ['play_wea_drop_rifle_fr_spread_gun_nonplayer:0,1,2'],
            'ss_flyby': ['play_proj_forerunner_whizby_large@proj_forerunner_whizby_large'],
            'ss_burst': ['play_wea_spreadgun_proj_detonate@proj_spreadgun'],
            'ss_impact': ['play_wea_plasma_impact_dirt@plasma_impact_generic',
                          'play_wea_forerunner_impact_generic@forerunner_impact_sweetener']},
        'sounds': {'ss_fire': ('ss_fire', 'weapon_fire'), 'ss_fire_lod': ('ss_fire_lod', 'weapon_fire'),
                   'ss_dryfire': ('ss_dryfire', 'weapon_empty'),
                   'ss_ready': ('ss_ready', 'weapon_ready'),
                   'ss_melee1': ('ss_melee1', 'weapon_melee'), 'ss_melee2': ('ss_melee2', 'weapon_melee'),
                   'ss_pose0': ('ss_pose0', 'weapon_animation'), 'ss_pose1': ('ss_pose1', 'weapon_animation'),
                   'ss_reload_enter': ('ss_reload_enter', 'weapon_reload'), 'ss_reload': ('ss_reload', 'weapon_reload'),
                   'ss_chamber': ('ss_chamber', 'weapon_reload'),
                   'ss_drop': ('ss_drop', 'object_impacts'),
                   'ss_flyby': ('ss_flyby', 'projectile_flyby'),
                   'ss_burst': ('ss_burst', 'projectile_detonation'),
                   'ss_impact': ('ss_impact', 'projectile_impact')},
        'repoint_fx': [(r'sound\weapons\boltshot_port\bs_fire', 'ss_fire'),
                       (r'sound\weapons\boltshot_port\bs_fire_lod', 'ss_fire_lod')],
        'repoint_weapon': [(r'sound\weapons\battle_rifle\dryfire', 'ss_dryfire')],
        'repoint_tags': [(PJ, r'sound\weapons\needler\needler_flyby', 'ss_flyby'),
                         (FX + r'\scattershot_super_detonation.effect', r'sound\weapons\needler\needler_super_expl', 'ss_burst'),
                         (FX + r'\scattershot.material_effects', r'sound\weapons\lightrifle_port\lr_drop', 'ss_drop'),
                         (FX + r'\scattershot_shard.material_effects', r'sound\weapons\boltshot_port\bs_drop', 'ss_drop'),
                         (FX + r'\scattershot_shard.material_effects', r'sound\weapons\boltshot_port\bs_impact', 'ss_impact')],
        # the shotgun seed's 8 references (both species) onto the port's FP sounds
        'graph_sounds': (('shotgun_fire_anim', 'ss_reload_enter'), ('shotgun_melee1', 'ss_melee1'),
                         ('shotgun_posing_one', 'ss_pose1'), ('shotgun_posing_zero', 'ss_pose0'),
                         ('shotgun_ready', 'ss_ready'), ('shotgun_reload_exit', 'ss_chamber'),
                         ('shotgun_reload_loop', 'ss_reload'), ('shotgun_melee2', 'ss_melee2')),
        'graph_sound_dir': r'sound\weapons\shotgun' + '\\',
        # BOOT 1 (user: 'lower the volume slightly'): the gun's own sounds -2 dB against the default -3 (`gain` = the
        # absolute gain base; the LightRifle's 'quite a bit' was -6 on the fire); the shard's flyby / burst / impact kept
        'gain': dict((k, -5.0) for k in ('ss_fire', 'ss_fire_lod', 'ss_dryfire', 'ss_ready', 'ss_melee1', 'ss_melee2',
                                         'ss_pose0', 'ss_pose1', 'ss_reload_enter', 'ss_reload', 'ss_chamber')),
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_scattershot_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_scattershot_graphs_before_sounds',
    },
    # BORROWED sounds kept ON PURPOSE (port_sound_refs prints them KEEP)
    'sound_keeps': {r'sound\weapons\shotgun\shotgun_ammo':
                    "the shotgun's ammo pickup sound (the weapon's rounds are the shotgun's ammo pickup)",
                    r'sound_remastered\weapons\impacts_riccs\plasma_impact_water':
                    "the LightRifle material effects' water entry (a remastered global, the LightRifle's own)"},

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (5, 15)},
    'residency': {'levels': 'all', 'placements': False},
    # step 11 -- ai_firing_profile.py --h2-port scattershot: Halo 4 m020's ai\generic Scattershot entry (#18, Halo 1's C5
    # source too) over the Halo 2 SHOTGUN's. POINT 3, SHORT RANGE, side by side (2026-12-17): Halo 4 fires from 12 wu and
    # fights at 3 - 5, first burst 0.75 - 1.0 s; Halo 2's shotgun fires from 6 wu and fights at 0.5 - 4, first burst 0.1 -
    # 0.25 s; the shard dies at ~3.2 - 6.7 wu (its fuse) while its maximum range reads 26 -- Halo 1's C5: Halo 4's distances
    # left its carriers hanging back / firing into the fizzle zone, and the AI judged reach by the projectile's MAXIMUM
    # range. Start: Halo 4's entry with the SHOTGUN's distances (inside the fuse's reach); Halo 2's own reach judgement is
    # read at the Armed boot
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_spread_gun',
                       'donor_weapon': SG + r'\shotgun',
                       'set': ['Maximum Firing Range=6.0', 'Normal Combat Range=0.5', 'Normal Combat Range Max=4.0',
                               'Timid Combat Range=0.5', 'Timid Combat Range Max=4.0',
                               'Aggressive Combat Range=0.5', 'Aggressive Combat Range Max=4.0',
                               'First Burst Delay Time=0.1', 'First Burst Delay Time Max=0.25']},
}


# ------------------------------------------------------------------------------------------------- the impact repoint
# C2's / C3's / C4's trick: the shard's material effects (a clone of the Boltshot bolt's) name the Boltshot's impact and
# fizzle. Both old paths are one length, both new paths are one length: every record takes the new length and each
# pooled string is replaced by name; tool.exe proves the reference list, else the tag is put back.
#     python ports_h2\scattershot.py --repoint-impacts        (after h2_port_weapon; a re-run says 'already')
IMPACTS = [(BSFX + r'\boltshot_impact', FX + r'\scattershot_impact'),
           (BSFX + r'\boltshot_fizzle', FX + r'\scattershot_fizzle')]


def repoint_impacts():
    import struct
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_tagfield as tf
    import h2_tagref
    path = _os.path.join(h2_tagref.H2EK, 'tags', FX + r'\scattershot_shard.material_effects')
    before = h2_tagref.references(path)
    if not any(r == ('effe', old) for old, _new in IMPACTS for r in before):
        print('   scattershot_shard.material_effects   impacts already repointed')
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
    print('   scattershot_shard.material_effects   %d impact / fizzle references repointed (tool-verified)' % len(at))


if __name__ == '__main__':
    import sys as _sys
    if '--repoint-impacts' in _sys.argv:
        repoint_impacts()
