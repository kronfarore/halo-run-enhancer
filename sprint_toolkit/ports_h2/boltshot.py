r"""Boltshot into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C3, "Step 11") -- the Halo 4 route's first PISTOL and its first
CHARGED PAIR on a magazine, alone (started 2026-12-13). The route: the shared notes' c1_halo4_route.md and C2's RULES; this
file copies ports_h2/suppressor.py section by section, with the GRENADE LAUNCHER's charged pair (ports_h2/
grenade_launcher.py, B4) and the MAULER's pistol shape (ports_h2/brute_mauler.py: magnum HUD / messages, the plasma
pistol's FP seed graph).

THE DONOR (NEW point 1: 'the Plasma Pistol + a magazine element, or the Magnum + a second barrel: say which is
cheaper'): NEITHER -- both need a BLOCK INSERT (a magazine into the pistol, a barrel into the magnum) that no Halo 2
tool writes. The FUEL ROD (flak_cannon) already holds what the pair needs: latch, ONE magazine, TWO barrels (barrel 1
present and unused). The Grenade Launcher (B4) proved the plasma pistol's charged pair on it as FIELD edits only
(trigger: latch-autofire, prediction charge, secondary action charge, secondary barrel 1, charging time; the zero fields
placed from `secondary barrel`, A2's offsets). Not dual-wieldable already. What the clone changes: the 3P label (missile
/ fc -> pistol / pp: the one pistol label every Covenant species and the Chief hold), the melee (smash -> strike, Halo
4's strike_melee), no zoom, the heat (zero on the fuel rod: anchored), and every look tag.

THE HALO 4 SOURCE (`h4:` paths, h4_tags.py): ONE render model for world AND first person: 17 nodes (b_gun root at the
grip; four plates, two capsules, the cartridge, top / low pieces, b_fx_end), 3 permutations = SKINS (default / piston /
engine; only default has geometry), materials alien_metal / metal (srf_char_blinn_reflection: colour map
storm_stasis_pistol_diff x albedo_tint 0.706 / 0.78, control_map_spglrf R specular) and glow
(srf_char_blinn_reflection_selfillum: si colour 1 / 0.91 / 0.18 x50.3 x amount 10 on the colour map). NO material reads
`heat` (C1 rule 2 is not exercised: the Boltshot's look does not change with heat).

HALO 4's NUMBERS (h3_weapon_values --kit h4 + the barrels read from the export, 2026-12-13): ONE trigger (latch-autofire,
prediction charge, autofire 0.2 / throw 0.8, charging 0.6, charged 0.8 then DISCHARGE; the second trigger has no
barrels). Barrel 0 = the BOLT: 7.5 bullet_slow, recovery 0.1, 2700 wu/s, range 40, error 0.4 -> 2 (bloom decay 0.5).
Barrel 1 = the BLAST: FIVE rounds a shot, heat 1.0 (an overheat after every blast: loss 0.6 / overheated 0.5, recovery
0.1 -> a 1.8 s vent), recovery 1.0; ONE projectile whose conical spread 5 x 3 (3.5 deg) = 15 pellets of 10 (lower 6 over
2.5 -> 4 wu) bullet_slow / category shotgun, 480 wu/s, range 5.5. Magazine 10 (30 / 40), reload_full 51 fr (no
reload_empty). Aim (mode block) 2.25 / 20, 5 / 20. Melee strike_melee (shared).
"""
import os as _os

BS = r'objects\weapons\pistol\boltshot'               # the port's folder (H2EK)
SW = r'objects\weapons\pistol\storm_stasis_pistol'    # the source's (H4EK)
FC = r'objects\weapons\support_high\flak_cannon'      # the weapon donor: latch, a magazine, two barrels (B4's)
MAG = r'objects\weapons\pistol\magnum'                # the bolt's yardstick: HUD, messages, fire look, bolt damage
SG = r'objects\weapons\rifle\shotgun'                 # the blast's yardstick: pellet, its damage and fire look
PP = r'objects\weapons\pistol\plasma_pistol'          # the charge cue (charging loop, overcharge lights)
BR = r'objects\weapons\rifle\battle_rifle'            # the graph-less world .model + collision donor (the Mauler's)
SU = r'objects\weapons\rifle\suppressor'              # C2's hardlight shard: the bolt's look (cloned, recoloured)
SUFX = r'effects\objects\weapons\rifle\suppressor'
FX = r'effects\objects\weapons\pistol\boltshot'       # the reserved effects folder
H4 = 'h4:'                                            # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_stasis_pistol.render_model'
SFP = r'objects\characters\storm_fp\weapons\pistol\fp_stasis_pistol\storm_fp_stasis_pistol'
SBM = SW + r'\bitmaps\storm_stasis_pistol_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
BS_JMS = H2EK + r'\data' + '\\' + BS + r'\render\boltshot.jms'     # the mesh the HUD art is drawn from
SRC = H2EK + r'\data' + '\\' + BS + r'\source' + '\\'              # prepared PNGs (h4_standin_diffuse --mode color)
WP = BS + r'\boltshot.weapon'
PJ = BS + r'\projectiles\boltshot_bolt.projectile'      # barrel 0
PJB = BS + r'\projectiles\boltshot_blast.projectile'    # barrel 1 (the pellets)
DM = BS + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
# Halo 4's Forerunner hardlight orange (Halo 1's Boltshot glow after boot 3: 1 / 0.55 / 0.1; C2's ORANGE 1 / 0.75 / 0.13)
ORANGE = (1.0, 0.55, 0.1)
H4BS = r'objects\weapons\pistol\storm_stasis_pistol'   # Halo 4's (H4EK-relative)
# Halo 4's 17 nodes -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'low_a', 'top_a', 'top_c', 'right_capsule', 'left_capsule', 'right_top_plate', 'cartridge',
       'left_top_plate', 'fx_end', 'low_b', 'top_b', 'left_low_plate', 'low_pipe', 'low_c', 'right_low_plate',
       'top_lever')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)

# the Dervish's left wrist offset (gun frame, wu: out, down) -- the SAW's / Storm Rifle's / Suppressor's start
DERVISH_LEFT = (0.0, 0.01, -0.02)
# Halo 1's C3 finding (boot 4, an OBSERVATION here: Halo 2's arms are Halo 1's): in the blast's held pose Halo 4's
# right hand re-grips forward and the glove sinks into the gun -> 1 cm to the gun's right
BLAST_RIGHT = (0.0, -0.01, 0.0)
# the Halo 4 FP skeleton less what Halo 2's 37-node masterchief arms lack: the Storm Rifle's / Suppressor's DROP list
# (every storm_fp graph shares the rig)
DROP = (['pedestal', 'aim_pitch', 'aim_yaw'] +
        ['%s_%s' % (s, n) for s in 'lr' for n in
         ('shoulder_helper1', 'shoulder_helper2', 'shoulder_helper3', 'shoulder_helper4',
          'shoulder_fixup', 'upperarm_fixup', 'forearm_helper1', 'forearm_helper2',
          'forearm_helper3', 'forearm_helper4', 'forearm_fixup', 'elbow_fixup', 'elbow_armor',
          'hand_twist', 'wrist_fixup', 'grip', 'pinky0')] +
        ['r_hand_helper1', 'r_hand_helper2', 'r_hand_helper3', 'r_hand_helper4',
         'l_hand_marker_offset'])
# point 3: Halo 4's four plates open by the `flaps` OVERLAY (2 frames, charge-driven); Halo 2's FP graphs play only the
# aim overlays (the Plasma Pistol's charge is the base `overcharged`) -> the plates' open pose (fire_2's last frame:
# fire_2 keeps them open, o_h_exit closes them) held in `overcharged` (h2_port_fp_anims `hold_nodes` = Halo 1's
# `node_from`)
PLATES = {'nodes': ['_top_plate', '_low_plate'], 'anims': ['first_person:overcharged'],
          'pose': ('first_person:fire_2', 21)}

# Halo 4's sound events (bank forerunner_bolt_pistol_player, Halo 1's C3 HIRC reading)
BFIRE = 'play_wea_forerunner_bolt_pistol_player_fire'            # crack x2 [0, 1] + body [2] + tail x2 [3, 4]
BBLAST = 'play_wea_forerunner_bolt_pistol_player_charged_fire'   # blast x3 [0-2] + body [3]
BCHARGE = 'play_wea_forerunner_bolt_pistol_player_charge_in'     # whine x3 [0-2] + a 6 s hum [3] + foley [4, 5]

PORT = {
    'order': 15,
    'wave': 'C3',
    'name': 'Boltshot',
    'source': 'Halo 4',
    'status': 'done',
    'source_tag': SW + r'\storm_stasis_pistol',
    'reservations': {
        'message_prefix': 'bsh2',
        'glyph': 0xE14C,
        'weapon_dir': BS,
        'effects_dir': FX,
        'fp_graph': r'weapons\pistol\fp_boltshot\fp_boltshot',
        'hud': r'ui\hud\boltshot',
        'hud_bitmap_prefix': 'boltshot_',
        'sound_dir': r'sound\weapons\boltshot_port',
    },
    'donor': {'weapon': FC + r'\flak_cannon', 'message_prefix': 'fc',
              'why': ("the charged pair needs a magazine AND two barrels: the Fuel Rod's weapon has both (B4's route, "
                      "field edits only); the plasma pistol lacks a magazine, the magnum a second barrel -- each a block "
                      "insert no Halo 2 tool writes. The magnum's HUD / messages / fire look, the shotgun's pellet, "
                      "C2's orange shard for the bolt, the plasma pistol's charge cue; label pistol / pp")},
    'yardstick': {
        # step 4a (user, 2026-12-14; h2_bs_ttk_4a.py, reports/h2_boltshot_4a.md): a ratio PER MODE
        'pick': 'Magnum (bolt) + Shotgun (blast), 7 rounds a blast',
        'reason': ("two modes, two yardsticks (Halo 1's pick). The BOLT by the MAGNUM (bullet_slow both sides): "
                   "7.5 x 8/15 = 4.0, rate 10/s x 10/5 = 20/s (fires 15/s), magazine 10 x 12/8 = 15, ammo 30 x 36/24 "
                   "= 45 / 40 x 60/40 = 60, reload x H2 / H4 Magnum, speed 2700 x 400/3000 = 360, error 0.4 x 0.25/0.15 "
                   "/ 2 x 1.5/1.75, aim the same mode block = the H2 Magnum's; RANGE kept 40 (ratio 6.4 degenerate). "
                   "The BLAST by the SHOTGUN: pellet 10 x 16.5/10.5 = 15.71, lower 6 x 5/3 = 10, pellets 15 x 10/15 = "
                   "10, falloff 2.5 x 5/1.5 / 4 x 8/3.75, speed 480 x 120/480 = 120, range 5.5 x 8/6.5, cone 3.5 x "
                   "(single 8-10)/3, recovery x1. The 0.6 s CHARGE kept (no yardstick charges; = H2's PP). 7 ROUNDS a "
                   "blast (user): two blasts a magazine of 15, as Halo 4's 10 / 5. DEFAULT = Halo 4's own numbers"),
        'candidates': {
            'provisional': 'Pistol (bolt) + Shotgun (charged blast)',
            'alternatives': ['Plasma Pistol'],
            'direct': 'none',
            'peers': ['Magnum', 'Plasma Pistol', 'Shotgun', 'Mauler (port)'],
            'why': "magazine 10, latch-autofire 0.6 s charge -> 5-round blast: EXACTLY H2's plasma pistol trigger (latch-autofire 0.6 s, two barrels) (H1 pick)",
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, on
    # its OWN 17-node skeleton (Halo 4's own FP animations drive it). Markers: the muzzle `primary_trigger` (Halo 1's
    # 0.140 / 0 / 0.011: at the muzzle) copied as `muzzle_flash`; left_hand / left_hand_elite. No gun `flashlight` marker
    # (C2 boot 3: the light hangs on the arms' pinned base). C2 RULE (the FP flash ~0.03 low, third port): FP
    # primary_trigger / muzzle_flash lifted from the start, C2's final (0.01 forward, 0, 0.015 up). The piston / engine
    # skins are empty
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': BS,
        'world': 'boltshot', 'fp': 'fp_boltshot',
        'materials': {'storm_stasis_pistol_alien_metal': 'boltshot_alien_metal',
                      'storm_stasis_pistol_metal': 'boltshot_metal',
                      'storm_stasis_pistol_glow': 'boltshot_glow',
                      'storm_stasis_pistol_alien_metal_piston': None,
                      'storm_stasis_pistol_metal_piston': None,
                      'storm_stasis_pistol_engine_metal': None},
        'world_permutation': 'base', 'world_region': 'gun',       # the BR .model's variants (the Mauler's)
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015)),
                           'muzzle_flash': ((0.0, 0.0, 0.0), (0.01, 0.0, 0.015))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's (the Mauler's)
        'render': ['boltshot', r'boltshot\fp_boltshot'],
        'fine_weld': True,
        # BOOT 1 (user: 'the gun itself doesn't glow, the glow is in front of the muzzle like the plasma pistol's'):
        # Halo 4's charging effect glows at seven markers (primary_trigger, fx_vent x2, bottom / top plate x2 each,
        # beam_origin = the core); Halo 2 draws attachments at the WORLD model's markers even in first person (the
        # Flamethrower) -> Halo 1's glow_points: crossed cards IN the FP model on those markers' nodes (the plate
        # glows open with the plates), sizes Halo 1's (cm), on the additive boltshot_charge_glow faded by the charge
        'fp_cards': ([{'marker': 'primary_trigger', 'material': 'boltshot_charge_glow', 'size': 4.0, 'forward': 0.5}] +
                     [{'marker': mk, 'material': 'boltshot_charge_glow', 'size': 2.5}
                      for mk in ('top_plate', 'bottom_plate')] +
                     [{'marker': 'fx_vent', 'material': 'boltshot_charge_glow', 'size': 1.5},
                      {'marker': 'beam_origin', 'material': 'boltshot_charge_glow', 'size': 2.0}]),
    },

    # step 2 -- kind 'h3' with prepared PNGs for the metals (Halo 1's Boltshot rule: Halo 4's colour map has a SOLID
    # alpha, the specular lives in the control map's R): RGB = the colour map x albedo_tint, A = the control R = Halo 2's
    # env mask (h4_standin_diffuse.py --mode color; alien metal 0.706, metal 0.78), on the SMG's bare-metal shader (C2's).
    # Halo 4's SIGNED DXN normal map ('bump_snorm'). GLOW: Halo 4's glow material self-illuminates its whole surface by
    # the colour map -> the colour map tinted orange on the fuel rod's bloom shader (C2's flak_cannon_glowing)
    #   python h4_standin_diffuse.py h4:<SBM>storm_stasis_pistol_control.bitmap <SRC>bs_alien_metal_base.png
    #          --mode color --color h4:<SBM>storm_stasis_pistol_diff.bitmap --tint 0.706   (bs_metal_base.png: 0.78)
    'textures': {
        'kind': 'h3',
        'rel': BS + r'\bitmaps',
        'shaders_dir': BS + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(SRC + 'bs_alien_metal_base.png', 'boltshot_alien', r'objects\weapons\rifle\smg\bitmaps\smg',
                     'color', None),
                    (SRC + 'bs_metal_base.png', 'boltshot', r'objects\weapons\rifle\smg\bitmaps\smg', 'color', None),
                    (H4 + SBM + 'storm_stasis_pistol_normal.bitmap', 'boltshot_bump',
                     r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'bump_snorm', None),
                    (H4 + SBM + 'storm_stasis_pistol_diff.bitmap', 'boltshot_glow',
                     r'objects\weapons\rifle\shotgun\bitmaps\illum_sights', ('tint', ORANGE, 0), None),
                    # BOOT 1 (user: 'the gun itself doesn't glow'): the charge glow cards' sprite = Halo 4's own
                    # charging_glow_1p bitmap (fx\reach\...\glow_soft: a white soft disc, alpha the same)
                    (H4 + r'fx\reach\bitmaps\flash\glow_soft.bitmap', 'boltshot_charge_glow',
                     r'objects\weapons\rifle\assault_rifle\bitmaps\assault_rifle_compass', None, (64, 64))],
        'shaders': [
            ('boltshot_alien_metal', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': BS + r'\bitmaps\boltshot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': BS + r'\bitmaps\boltshot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': BS + r'\bitmaps\boltshot_alien'}),
            ('boltshot_metal', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': BS + r'\bitmaps\boltshot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': BS + r'\bitmaps\boltshot_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': BS + r'\bitmaps\boltshot'}),
            ('boltshot_glow', r'objects\weapons\support_high\flak_cannon\shaders\flak_cannon_glowing', {
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_illum': BS + r'\bitmaps\boltshot_glow',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon_bump': BS + r'\bitmaps\boltshot_bump',
                r'objects\weapons\support_high\flak_cannon\bitmaps\flak_cannon': BS + r'\bitmaps\boltshot'}),
            # the charge glow cards (geometry `fp_cards`): the AR compass (two_add_env_illum, additive -- the
            # template Bungie's FP glow parts use; the Flamethrower's pilot), its colour driven by primary_charged
            # (step 3: function_edits + string_id_fills)
            ('boltshot_charge_glow', r'objects\weapons\rifle\assault_rifle\shaders\assault_rifle_compass',
             {r'objects\weapons\rifle\assault_rifle\bitmaps\assault_rifle_compass': BS + r'\bitmaps\boltshot_charge_glow'}),
        ],
        'report_rows': [(BS + r'\bitmaps\boltshot_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },

    # step 3 -- h2_port_weapon.py: the FUEL ROD's weapon (latch, magazine, barrel 1 free), the BR's graph-less .model;
    # barrel 0 = THE BOLT on C2's orange hardlight shard (the Suppressor's projectile, streak, impact / fizzle and their
    # decals CLONED -- copies, the port's own -- the impacts repointed by `--repoint-impacts`) with the MAGNUM bullet's
    # damage (bullet_slow, Halo 4's group); barrel 1 = THE BLAST on the SHOTGUN's pellet + damage (bullet_slow) with the
    # bolt's orange streak as an attachment (Halo 1's boot 1: pellets must be visible). Fire looks: the magnum's (bolt),
    # the shotgun's (blast, `--barrel1`); the magnum's muzzle light; THE CHARGE CUE the plasma pistol's charging loop +
    # overcharge lights, scaled `primary_charged` (the Laser's / GL's way), recoloured orange
    'weapon': {
        'weapon': WP,
        'clones': [(FC + r'\flak_cannon.weapon', WP),
                   (BR + r'\battle_rifle.model', BS + r'\boltshot.model'),
                   (SU + r'\projectiles\suppressor_shard.projectile', PJ),
                   (MAG + r'\damage_effects\magnum_bullet.damage_effect', DM + r'\boltshot_bolt.damage_effect'),
                   (SG + r'\projectiles\shotgun_bullet.projectile', PJB),
                   (SG + r'\damage_effects\shotgun_bullet.damage_effect', DM + r'\boltshot_blast.damage_effect'),
                   (MAG + r'\damage_effects\magnum_trigger.damage_effect', DM + r'\boltshot_trigger.damage_effect'),
                   (SG + r'\damage_effects\shotgun_trigger.damage_effect', DM + r'\boltshot_blast_trigger.damage_effect'),
                   # check 10 (2026-12-14): the magnum's fire threw CASINGS + smoke at primary_ejection (no such marker on the
                   # port: the gun's origin) -- Halo 4's firing.effect is first-person flash / rings / vent only -> C2's own
                   # Forerunner flash (one FP burst at primary_trigger, Halo 4's orange) for the bolt
                   (SUFX + r'\suppressor_fire.effect', FX + r'\boltshot_fire.effect'),
                   (r'effects\objects\weapons\rifle\shotgun\shotgun_firing.effect', FX + r'\boltshot_blast_fire.effect'),
                   (r'effects\objects\weapons\pistol\magnum\muzzle_flash.light', FX + r'\boltshot_muzzle_flash.light'),
                   (MAT + r'\magnum.material_effects', FX + r'\boltshot.material_effects'),
                   (SUFX + r'\suppressor_shard.material_effects', FX + r'\boltshot_bolt.material_effects'),
                   (SUFX + r'\suppressor_streak.contrail', FX + r'\boltshot_streak.contrail'),
                   (SUFX + r'\suppressor_streak.light_volume', FX + r'\boltshot_streak.light_volume'),
                   (SUFX + r'\suppressor_impact.effect', FX + r'\boltshot_impact.effect'),
                   (SUFX + r'\suppressor_fizzle.effect', FX + r'\boltshot_fizzle.effect'),
                   (SUFX + r'\suppressor_fizzle.decal', FX + r'\boltshot_fizzle.decal'),
                   (SUFX + r'\suppressor_fizzle_glow.decal', FX + r'\boltshot_fizzle_glow.decal'),
                   # BOOT 1 (Outskirts, user: 'the impact is still blue plasma'): beside the orange impact the material
                   # effects play Bungie's per-material impact_plasma_medium; SOFT TERRAIN (Outskirts' sand / dirt) is the
                   # one plasma-coloured one (green-cyan flash + the green burn decal; C2's boots were on Sacred Icon's
                   # metal). The rest: shield / water / blood colours, dust and sparks -- Bungie's, kept
                   (r'effects\impact\impact_plasma_medium\soft_terrain.effect', FX + r'\boltshot_impact_soft.effect'),
                   (r'effects\decals\bullet_holes\plasma_burn.decal', FX + r'\boltshot_burn.decal'),
                   # BOOT 3 (user: 'dirt shows orange AND blue, same on glass; the rest orange'): the projectile's own
                   # material-response slots name Bungie's plasma_slow soft_terrain (default_material: dirt) and
                   # hard_metal_thick (the FIZZLE responses: glass) -- both cyan (128,255,255). The Flamethrower read
                   # those slots as unused; this port's hits say otherwise (an observation): orange copies
                   (r'effects\impact\plasma_slow\soft_terrain.effect', FX + r'\boltshot_slow_soft.effect'),
                   (r'effects\impact\plasma_slow\hard_metal_thick.effect', FX + r'\boltshot_slow_metal.effect'),
                   (r'effects\decals\bullet_holes\plasma_burn_inner_glow.decal', FX + r'\boltshot_burn_inner_glow.decal'),
                   (r'effects\decals\bullet_holes\plasma_burn_outer_glow.decal', FX + r'\boltshot_burn_outer_glow.decal'),
                   # the charge cue (the plasma pistol's: its charging loop + overcharge lights and their flares)
                   (r'sound\weapons\plasma_pistol\charging.sound_looping', FX + r'\bs_charging.sound_looping'),
                   (r'effects\generic_lights\overcharge.light', FX + r'\bs_charge.light'),
                   (r'effects\generic_lights\overcharge_fp.light', FX + r'\bs_charge_fp.light'),
                   (r'effects\objects\weapons\pistol\plasma_pistol\overcharge.lens_flare', FX + r'\bs_light_flare.lens_flare'),
                   (r'effects\objects\weapons\pistol\plasma_pistol\overcharge_fp.lens_flare', FX + r'\bs_light_flare_fp.lens_flare')],
        # the charge flares' colour ANIMATION (the pistol's dark green -> green, BGR; the GL's / Laser's) -> Halo 4's
        # hardlight orange (dark 80, 40, 5 -> 255, 140, 20)
        'byte_edits': [(FX + r'\bs_light_flare.lens_flare', '0320090036481c00000000000000000000ff0000',
                        '03200900052850000000000000000000148cff00'),
                       (FX + r'\bs_light_flare_fp.lens_flare', '0320090036481c00000000000000000000ff0000',
                        '03200900052850000000000000000000148cff00'),
                       # check 10: the shotgun firing clone's SHELL (event 2, primary_ejection: none on the port; Halo 4's
                       # blast ejects nothing) -> skip fraction 1 (the Mauler's edit on the same clone, confirmed in game)
                       (FX + r'\boltshot_blast_fire.effect', '01000000f0b3f005d8520f01' + '00000000' * 2,
                        '01000000f0b3f005d8520f01' + '00000000' + '0000803f', ('skip fraction',)),
                       # boot 1: the soft-terrain flash's green-cyan (157,255,189 -> 91,255,96) -> C2's impact orange
                       # (255,200,80 -> 255,120,20); its grey dust / smoke left
                       (FX + r'\boltshot_impact_soft.effect', '00200000bdff9d000000803f0000000060ff5b00',
                        '0020000050c8ff000000803f000000001478ff00'),
                       # boot 3: the plasma_slow copies' cyan / light cyan -> C2's impact orange (their greys left)
                       (FX + r'\boltshot_slow_soft.effect', '00200000ffff80000000803f00000000ffff0000',
                        '0020000050c8ff000000803f000000001478ff00'),
                       (FX + r'\boltshot_slow_metal.effect', '00200000ffff80000000803f00000000ffff0000',
                        '0020000050c8ff000000803f000000001478ff00'),
                       (FX + r'\boltshot_slow_metal.effect', '01210000ffeb8c000000803f00000000ffff9d00',
                        '0121000050c8ff000000803f000000003caaff00')],
        # the charge glow cards' colour (boot 1): the compass clone's CONSTANT white (type 1 ignores its input) ->
        # a type-2 TRANSITION (the Flamethrower's digits): input 0 black (additive: nothing), input 1 Halo 4's
        # hardlight orange 255,140,20 (BGRA); the input = primary_charged (string_id_fills below)
        'function_edits': [
            (BS + r'\shaders\boltshot_charge_glow.shader', '01200000ffffffff0000000000000000ffffff000000803f0000803f',
             '02200300000000ff0000000000000000148cffff000000000000803f000000000000803f')],
        # its input: the compass has ONE animation property (self_illum_color's), its input name empty -> the
        # weapon's charge (the value the plasma pistol's overcharge lights scale by)
        # BOOT 2 (screenshot: the cards a noisy texture, cyan underneath): two_add_env_illum ADDS an environment
        # reflection (the template's environment_color, default white, its map the engine default) -- the compass names
        # none of it. Its alpha_blend_color (0.75; alpha_blend_opacity 0 = unused) becomes environment_color, set black
        # in step 4: only the self-illum (the charge colour) is left
        'string_id_renames': [(BS + r'\shaders\boltshot_charge_glow.shader', {'alpha_blend_color': 'environment_color'})],
        'string_id_fills': [(BS + r'\shaders\boltshot_charge_glow.shader', 'input name', 'animation properties', 0, 0,
                             'primary_charged')],
        # the pellets: an orange streak as their first attachment (the shotgun pellet draws nothing). The donor must
        # share the pellet's STRUCT VERSION: the shotgun bullet's root is 604 bytes (32-byte attachment elements), the
        # bolt clone's 852 (44) -- with that donor the search ran 2 h without a hit. The brute plasma rifle bolt is a
        # 604 root with a contrail as element 0; every stock 604-root projectile counts its attachments at root+196
        # (absolute 276), and the chunk follows the material effects path. Its red streak is repointed in `wiring`.
        'attachments': [(PJB, r'objects\weapons\rifle\brute_plasma_rifle\projectiles\brute_plasma_rifle_bolt.projectile',
                         'cont', 0, {'count_at': 276, 'after': r'effects\materials\objects\weapons\shotgun'})],
        # (tag, class, path, marker, like class, scale function): the charge cue on the muzzle
        'append_attachments': [
            (WP, 'lsnd', FX + r'\bs_charging', 'primary_trigger', 'ligh', 'primary_charged'),
            (WP, 'ligh', FX + r'\bs_charge', 'primary_trigger', 'ligh', 'primary_charged'),
            (WP, 'ligh', FX + r'\bs_charge_fp', 'primary_trigger', 'ligh', 'primary_charged'),
        ],
        # THE 3P LABEL: the Fuel Rod's missile / fc (a shoulder stance) -> the plasma pistol's pistol / pp (one-handed;
        # every Covenant species and the Chief hold `pp`)
        'string_ids': {'missile': 'pistol', 'fc': 'pp'},
        'string_ids_done': ('weapon name', 'pp'),
        'wiring': [
            (WP, 'hlmt', FC + r'\flak_cannon', BS + r'\boltshot', 'world model', {'nth': 0}),
            (BS + r'\boltshot.model', 'mode', BR + r'\battle_rifle', BS + r'\boltshot',
             'the world render model (it and the collision pool ONE path)', {'nth': 0}),
            (BS + r'\boltshot.model', 'coll', BR + r'\battle_rifle', BS + r'\boltshot', 'the hull (step 5)'),
            (WP, 'mode', FC + r'\flak_cannon', BS + r'\fp_boltshot\fp_boltshot', 'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', FC + r'\flak_cannon', BS + r'\fp_boltshot\fp_boltshot', 'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\support_high\fp_flak_cannon\fp_flak_cannon',
             r'objects\characters\masterchief\fp\weapons\pistol\fp_boltshot\fp_boltshot', "Master Chief FP graph: Halo 4's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\support_high\fp_flak_cannon\fp_flak_cannon',
             r'objects\characters\dervish\fp\weapons\pistol\fp_boltshot\fp_boltshot', "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'foot', MAT + r'\flak_cannon', FX + r'\boltshot', 'material effects (the weapon)'),
            (WP, 'ligh', r'effects\objects\weapons\support_high\flak_cannon\muzzle_flash', FX + r'\boltshot_muzzle_flash',
             "the muzzle light (the magnum's, not the fuel rod's green)"),
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee', r'objects\weapons\damage_effects\strike_melee',
             "the melee: Halo 4's strike (a pistol's), not the fuel rod's smash"),
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee_response',
             r'objects\weapons\damage_effects\strike_melee_response', 'the melee response'),
            (WP, 'nhdt', r'ui\hud\flak_cannon', r'ui\hud\boltshot', 'its own HUD (step 7)'),
            (WP, 'proj', FC + r'\projectiles\flak_bolt\flak_bolt', PJ[:-len('.projectile')], 'barrel 0: the bolt'),
            (WP, 'proj', FC + r'\projectiles\flak_bolt', PJB[:-len('.projectile')], "barrel 1: the blast (the fuel rod's stale path)"),
            (WP, 'effe', r'effects\objects\weapons\support_high\flak_cannon\flak_bolt_fire', FX + r'\boltshot_fire', 'firing effect, barrel 0'),
            (WP, 'jpt!', FC + r'\damage_effects\flak_cannon_trigger', DM + r'\boltshot_trigger', 'firing damage, barrel 0'),
            # the bolt (C2's shard clone)
            (PJ, 'jpt!', SU + r'\damage_effects\suppressor_shard', DM + r'\boltshot_bolt', 'impact damage (bullet_slow)'),
            (PJ, 'foot', SUFX + r'\suppressor_shard', FX + r'\boltshot_bolt', 'impact material effects (the bolt)'),
            (PJ, 'cont', SUFX + r'\suppressor_streak', FX + r'\boltshot_streak', 'the trail', {'nth': 0}),
            (PJ, 'MGS2', SUFX + r'\suppressor_streak', FX + r'\boltshot_streak', 'the light volume', {'nth': 0}),
            (FX + r'\boltshot_fizzle.effect', 'deca', SUFX + r'\suppressor_fizzle', FX + r'\boltshot_fizzle', 'the fizzle decal'),
            (FX + r'\boltshot_fizzle.effect', 'deca', SUFX + r'\suppressor_fizzle_glow', FX + r'\boltshot_fizzle_glow',
             'the fizzle glow decal'),
            # boot 1: the soft-terrain impact (one reference in the material effects) and its scorch (the orange
            # impact's own white-tinted plasma_burn, not the green burn)
            (FX + r'\boltshot_bolt.material_effects', 'effe', r'effects\impact\impact_plasma_medium\soft_terrain',
             FX + r'\boltshot_impact_soft', "soft terrain: Bungie's green plasma flash -> the port's orange"),
            (FX + r'\boltshot_impact_soft.effect', 'deca', r'effects\decals\bullet_holes\plasma_green_burn_large',
             FX + r'\boltshot_burn', "the scorch: the port's own (below), not the green burn"),
            # BOOT 2 (user: 'blue on some surface, maybe dirt -- glass as well'): Bungie's plasma_burn scorch chains
            # into plasma_burn_inner_glow (max, grey) -> plasma_burn_outer_glow (ADD, cyan 0.31 / 0.97 / 1, 1 s) --
            # decals draw on the level's structure only, hence 'some surfaces'. The chain cloned as the port's own
            (FX + r'\boltshot_impact.effect', 'deca', r'effects\decals\bullet_holes\plasma_burn',
             FX + r'\boltshot_burn', "the orange impact's scorch"),
            # boot 3: the projectile's response slots (7 references) and the copies' scorches; the fizzle's plasma
            # TWIRL draws on particle_additive (no tint: its own blue bitmap whatever the effect's colour) -> the
            # tintable generic flash the fizzle already uses
            (PJ, 'effe', r'effects\impact\plasma_slow\soft_terrain', FX + r'\boltshot_slow_soft',
             'response slots: default_material / liquids', {'every': True}),
            (PJ, 'effe', r'effects\impact\plasma_slow\hard_metal_thick', FX + r'\boltshot_slow_metal',
             'response slots: the fizzles (metal thick / solid, flood, glass)', {'every': True}),
            (FX + r'\boltshot_slow_soft.effect', 'deca', r'effects\decals\bullet_holes\plasma_burn',
             FX + r'\boltshot_burn', 'its scorch'),
            (FX + r'\boltshot_slow_metal.effect', 'deca', r'effects\decals\bullet_holes\plasma_burn',
             FX + r'\boltshot_burn', 'its scorch'),
            (FX + r'\boltshot_fizzle.effect', 'prt3', r'effects\generic\energy\plasma_twirl',
             r'effects\generic\energy\flash_c_generic_med', 'the untintable blue twirl -> a tinted flash'),
            (FX + r'\boltshot_burn.decal', 'deca', r'effects\decals\bullet_holes\plasma_burn_inner_glow',
             FX + r'\boltshot_burn_inner_glow', 'the scorch chain: its inner glow'),
            (FX + r'\boltshot_burn_inner_glow.decal', 'deca', r'effects\decals\bullet_holes\plasma_burn_outer_glow',
             FX + r'\boltshot_burn_outer_glow', 'the scorch chain: its outer glow (the cyan one)'),
            # BOOT 5 (user's screenshot: a GREEN ring on dirt and glass): the inner glow's bitmap is CYAN (centre
            # 98/140/150, export-bitmap-tga) and the decal tint multiplies it -- orange x cyan = olive. Bungie's Brute
            # twin plasma_burn_inner_glow_brute is the same shape and alpha in red (146/100/105): orange-tintable.
            (FX + r'\boltshot_burn_inner_glow.decal', 'bitm', r'effects\decals\bullet_holes\bitmaps\plasma_burn_inner_glow',
             r'effects\decals\bullet_holes\bitmaps\plasma_burn_inner_glow_brute', "the inner glow's map: the red Brute twin"),
            # the pellets
            (PJB, 'jpt!', SG + r'\damage_effects\shotgun_bullet', DM + r'\boltshot_blast', 'impact damage (the pellet)'),
            # BOOT 4 (user: 'the blast does not have the orange impacts at all'): Halo 4's pellets are hardlight like
            # the bolt -> the bolt's material effects (orange impact / fizzle / scorch), not Bungie's shotgun pellet's
            (PJB, 'foot', MAT + r'\shotgun', FX + r'\boltshot_bolt', "the pellets' hits: the bolt's orange ones"),
            (PJB, 'cont', r'effects\objects\weapons\rifle\brute_plasma_rifle\red_plasma_streak', FX + r'\boltshot_streak', "the pellet's streak (the attachment)"),
            # the charge cue's flares
            (FX + r'\bs_charge.light', 'lens', r'effects\objects\weapons\pistol\plasma_pistol\overcharge', FX + r'\bs_light_flare', "the light's own flare"),
            (FX + r'\bs_charge_fp.light', 'lens', r'effects\objects\weapons\pistol\plasma_pistol\overcharge_fp', FX + r'\bs_light_flare_fp', "the FP light's own flare"),
            (FX + r'\bs_charging.sound_looping', 'lsnd', r'sound_remastered\weapons\plasma_pistol\charging',
             FX + r'\bs_charging', "its remastered twin: itself (the Spartan Laser's; no plasma pistol sound left)"),
        ],
        # barrel 1's firing effect + firing damage are EMPTY in the fuel rod: `python ports_h2\boltshot.py --barrel1`
        # (the GL's: the n-th `firing effects` chunk). The bolt's impact / fizzle: `--repoint-impacts` (C2's trick)
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response)', "every pistol's melee (Halo 4: strike_melee)")],
    },

    # step 4 -- h2_port_numbers.py: Halo 4's OWN numbers (the ORIGINAL; Balanced = the 4a ratios in the catalog).
    # Halo 4 read from out\h4_export (the weapon's XML: trigger, heat, barrels; projectiles + damage effects).
    'numbers': {
        'numbers': [
            # THE TRIGGER: the fuel rod's latch -> Halo 4's latch-autofire charge (the GL's anchors, B4, measured from
            # `secondary barrel`): tap = barrel 0 (the bolt), hold 0.6 s = barrel 1 (the blast); Halo 4 DISCHARGES the
            # blast 0.8 s after full charge (overcharged action 2); its charged illumination 0
            (WP, 'behavior', 'new triggers', 0, 0, 2),                                       # latch -> latch-autofire
            (WP, 'secondary barrel', 'new triggers', 0, 0, 1, {'anchor': ('behavior', 4)}),   # -1 -> 1
            (WP, 'prediction', 'new triggers', 0, 0, 2, {'anchor': ('secondary barrel', 2)}),  # none -> charge
            (WP, 'autofire time', 'new triggers', 0, 0, 0.2, {'anchor': ('secondary barrel', 6)}),
            (WP, 'autofire throw', 'new triggers', 0, 0, 0.8, {'anchor': ('secondary barrel', 10)}),
            (WP, 'secondary action', 'new triggers', 0, 0, 1, {'anchor': ('secondary barrel', 14)}),   # fire -> charge
            (WP, 'charging time', 'new triggers', 0, 0, 0.6, {'anchor': ('secondary barrel', 18)}),
            (WP, 'charged time', 'new triggers', 0, 0, 0.8, {'anchor': ('secondary barrel', 22)}),
            (WP, 'overcharged action', 'new triggers', 0, 0, 2, {'anchor': ('secondary barrel', 26)}),  # discharge
            (WP, 'flags', 'new triggers', 0, 0, 0),                     # 'autofire single action only' off (the PP's)
            # THE MAGAZINE: Halo 4's 10 / 30 / 40; reload time 0 = the FP animation drives it (the DMR's rule)
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 10),
            (WP, 'rounds reloaded', 'magazines', 0, 0, 10),
            (WP, 'rounds total initial', 'magazines', 0, 0, 30),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 40),
            (WP, 'reload time', 'magazines', 0, 0, 0.0),
            # THE BOLT (barrel 0): recovery 0.1 (Halo 4's rate 30/30 is no cap under a latch: the fuel rod's 0 kept, as
            # the H2 Magnum's), soft recovery 1 (a zero run: fire recovery + 4, the byte dump), the live cone 0.4 -> 2,
            # bloom decay 0.5 (nth 1, the Suppressor's)
            (WP, 'fire recovery time', 'barrels', 0, 0, 0.1),
            (WP, 'soft recovery fraction', 'barrels', 0, 0, 1.0, {'anchor': ('fire recovery time', 4)}),
            (WP, 'minimum error', 'barrels', 0, 1, 0.0),
            (WP, 'error angle', 'barrels', 0, 1, [0.4, 2.0]),
            (WP, 'deceleration time', 'barrels', 0, 1, 0.5, {'anchor': ('fire recovery time', 28)}),   # zero run: the struct count from the byte dump = the BR's measure
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.05),
            # THE BLAST (barrel 1). Point 1 -- Halo 2 counts it on the ONE magazine (each barrel's hidden magazine index
            # reads 0) and adds heat once a SHOT (the Flamethrower's boots): Halo 4's 5 rounds, its heat 1.0 = an
            # overheat after every blast (= the H2 Plasma Pistol's own overcharge, barrel 1 heat 1.0). USER 2026-12-14
            # ('7 rounds, needs 7') -- superseded after boot 2 by Halo 4's minimum 0 (below; zero run: rounds per
            # shot + 2). Point 2 -- the pellets: Halo 4 keeps them in
            # the projectile's conical spread (yaw 5 x pitch 3 = 15 within 3.5); Halo 2's projectile has no such
            # field -> the BARREL's (the Shotgun's way): 15 projectiles a shot, the live cone 3.5 flat
            (WP, 'fire recovery time', 'barrels', 1, 0, 1.0),
            (WP, 'rounds per second', 'barrels', 1, 0, [0.0, 0.0]),     # the fuel rod's 2 -> the GL's 0 (one release)
            (WP, 'rounds per shot', 'barrels', 1, 0, 5),
            # BOOT 1 (Outskirts, user: 'below 5 loaded it reloads by itself -- as in Halo 1; if Halo 2 has a setting,
            # test it'): Halo 2 reloads once fewer rounds are loaded than the blast takes. BOOT 2 (two variants, both
            # with barrel 1's 'can fire with partial ammo', bit 2 on the fuel rod's 1537): Outskirts minimum 5 STILL
            # reloaded below 5; The Arbiter with Halo 4's own minimum 0 did not, and a blast on 1 round is the full
            # 15-pellet blast (it takes what is left). USER 2026-12-14: Halo 4's minimum 0 (supersedes 'needs 7')
            (WP, 'minimum rounds loaded', 'barrels', 1, 0, 0, {'anchor': ('rounds per shot', 2)}),
            (WP, 'flags', 'barrels', 1, 0, 1541),
            (WP, 'projectiles per shot', 'barrels', 1, 0, 15),
            (WP, 'minimum error', 'barrels', 1, 1, 3.5, {'anchor': ('projectiles per shot', 6)}),   # zero run (the GL's)
            (WP, 'error angle', 'barrels', 1, 1, [3.5, 3.5]),
            (WP, 'deceleration time', 'barrels', 1, 1, 0.25, {'anchor': ('fire recovery time', 28)}),
            (WP, 'illumination recovery time', 'barrels', 1, 0, 0.04),
            (WP, 'heat generated per round', 'barrels', 1, 0, 1.0, {'anchor': ('illumination recovery time', 4)}),
            # THE HEAT: Halo 4's (= the H2 Plasma Pistol's but its overheated loss 0.45); the fuel rod's zero run, the
            # neighbour `damage pyramid depth` (h2_field_anchor.py --ref the Plasma Pistol)
            (WP, 'heat recovery threshold', '', 0, 0, 0.1, {'anchor': ('damage pyramid depth', -152)}),
            (WP, 'overheated threshold', '', 0, 0, 1.0, {'anchor': ('damage pyramid depth', -148)}),
            (WP, 'heat loss per second', '', 0, 0, 0.6, {'anchor': ('damage pyramid depth', -136)}),
            (WP, 'overheated heat loss per second', '', 0, 0, 0.5, {'anchor': ('damage pyramid depth', -128)}),
            # no zoom (the Fuel Rod's 2x); aim from Halo 4's MODE block (C1's reading)
            (WP, 'magnification levels', '', 0, 0, 0),
            (WP, 'autoaim angle', '', 0, 0, 2.25),
            (WP, 'autoaim range', '', 0, 0, 20.0),
            (WP, 'magnetism angle', '', 0, 1, 5.0),
            (WP, 'magnetism range', '', 0, 1, 20.0),
            # the FP position lives in fp_anims model_offset (the DMR's rule): the weapon field 0
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # the SHOT START (C2's rule, from the start): the barrels' first person offset 0, -0.1, 0 (the fuel rod's)
            # -> the posed FP muzzle (h2_fp_marker_pose after step 9: primary_trigger view 0.344 / -0.042 / -0.048,
            # forward / left / up, both species) less the flash lift (0.01 forward, 0.015 up): the bolt and the pellets
            # are world objects -- the true muzzle. Found by its value (the fuel rod's is no zero run); the anchor
            # (illumination recovery time - 52 bytes, the Suppressor's) only for a re-run on a reset tag
            (WP, 'first person offset', 'barrels', 0, 0, [0.334, -0.042, -0.063],
             {'anchor': ('illumination recovery time', -52)}),
            (WP, 'first person offset', 'barrels', 1, 0, [0.334, -0.042, -0.063],
             {'anchor': ('illumination recovery time', -52)}),
            # THE BOLT PROJECTILE (the Suppressor shard clone): Halo 4's 2700 wu/s flat to its 40 wu range, no gravity
            # (the shard's 60 -> 15 ramp off); air damage range by name (inert without the distance flag: Halo 4's bolt
            # has no falloff)
            (PJ, 'initial velocity', '', 0, 0, 2700.0),
            (PJ, 'final velocity', '', 0, 0, 2700.0),
            (PJ, 'acceleration range', '', 0, 0, [0.0, 0.0]),
            (PJ, 'maximum range', '', 0, 0, 40.0),
            (PJ, 'air damage range', '', 0, 0, [0.0, 40.0]),
            # 7.5 bullet (the Magnum's group)
            (DM + r'\boltshot_bolt.damage_effect', 'damage lower bound', '', 0, 0, 7.5),
            (DM + r'\boltshot_bolt.damage_effect', 'damage upper bound', '', 0, 0, [7.5, 7.5]),
            # the knock-back: Halo 4's 0.1 ratioed (4b list 2, the close-out re-check 2026-12-15): 0.1 / Magnum 0.35 x 0.2
            (DM + r'\boltshot_bolt.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.0571429),
            # THE PELLET (the Shotgun bullet clone; 'damage scales based on distance' kept): 480 wu/s, 5.5 wu range,
            # 10 -> 6 over 2.5 .. 4 wu, acceleration 0.1
            (PJB, 'initial velocity', '', 0, 0, 480.0),
            (PJB, 'final velocity', '', 0, 0, 480.0),
            (PJB, 'maximum range', '', 0, 0, 5.5),
            (PJB, 'air damage range', '', 0, 0, [2.5, 4.0]),
            (DM + r'\boltshot_blast.damage_effect', 'damage lower bound', '', 0, 0, 6.0),
            (DM + r'\boltshot_blast.damage_effect', 'damage upper bound', '', 0, 0, [10.0, 10.0]),
            (DM + r'\boltshot_blast.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.1),
            # THE LOOK: the charge lights (the pistol's green) and the glow shader's emissive (the fuel rod's green)
            # -> Halo 4's hardlight orange
            (FX + r'\bs_charge.light', 'diffuse upper bound', '', 0, 0, list(ORANGE)),
            (FX + r'\bs_charge.light', 'specular upper bound', '', 0, 0, list(ORANGE)),
            (FX + r'\bs_charge_fp.light', 'diffuse upper bound', '', 0, 0, list(ORANGE)),
            (FX + r'\bs_charge_fp.light', 'specular upper bound', '', 0, 0, list(ORANGE)),
            (BS + r'\shaders\boltshot_glow.shader', 'const color', 'parameters', 2, 0, list(ORANGE)),
            # boot 2: the glow cards' environment layer off (step 3 renamed the slot) and the scorch's outer glow orange
            # (C2's fizzle glow colours)
            (BS + r'\shaders\boltshot_charge_glow.shader', 'const color', 'parameters', 3, 0, [0.0, 0.0, 0.0]),
            (FX + r'\boltshot_burn_outer_glow.decal', 'color lower bounds', '', 0, 0, [1.0, 0.55, 0.1]),
            (FX + r'\boltshot_burn_outer_glow.decal', 'color upper bounds', '', 0, 0, [1.0, 0.5, 0.08]),
            # BOOT 4 (user's screenshots: the scorch orange with a pale BLUE-WHITE ring, on dirt and glass): the ring
            # is the inner glow (layer max, grey tint on a CYAN map; the scorch's own plasma_burn map is plain grey,
            # measured at boot 5) -> the scorch a warm white; boot 4's orange inner glow tint on the cyan map came out
            # GREEN (boot 5) -> boot 5 the red Brute map (wiring above), tinted orange
            (FX + r'\boltshot_burn.decal', 'color lower bounds', '', 0, 0, [1.0, 0.75, 0.55]),
            (FX + r'\boltshot_burn.decal', 'color upper bounds', '', 0, 0, [1.0, 0.75, 0.55]),
            (FX + r'\boltshot_burn_inner_glow.decal', 'color lower bounds', '', 0, 0, [1.0, 0.8, 0.3]),
            (FX + r'\boltshot_burn_inner_glow.decal', 'color upper bounds', '', 0, 0, [0.85, 0.65, 0.25]),
        ] + [
            # step 4b (port_field_audit --port h2:boltshot, 2026-12-14; the blast pair by field_audit_blast: nothing
            # beyond the card-covered rows). List 2, the ratio Halo 4 Boltshot / its peer x the H2 peer:
            (WP, 'AI scariness', '', 0, 0, 4.8),                        # 2 / Fuel Rod 5 x 12
            (WP, 'active camo ding', '', 0, 0, 0.6),                    # 0.6 / 1 x 1
            (WP, 'magnification range', '', 0, 0, [1.0, 1.0]),          # 1 / Fuel Rod 2 x 2 (inert at levels 0: a Zoom card SETS it)
            (DM + r'\boltshot_bolt.damage_effect', 'active camouflage damage', '', 0, 0, 0.075),   # 0.25 / Magnum 0.5 x 0.15
            (PJ, 'water gravity scale', '', 0, 0, 0.0),                 # 0 / the shard 0.2 x 0.2
            # list 3, Halo 4's own: the bolt's firing noise loud (the fuel rod's shout); prediction instant on both
            # barrels (the fuel rod's none; a zero run: firing noise - 2, the next short); the bolt's water damage range
            # 5..10 (the shard's 0..10, a zero on one side); the bolt's PUSH (the Magnum's 0): forward 35 / 0.12 / 0.2,
            # outward 3 / 0.3 / 0.2 -- a zero run after `pushback` (+56 .. +76, measured on the Suppressor shard)
            (WP, 'firing noise', 'barrels', 0, 0, 2),
            (WP, 'prediction type', 'barrels', 0, 0, 2, {'anchor': ('firing noise', -2)}),
            (WP, 'prediction type', 'barrels', 1, 0, 2, {'anchor': ('firing noise', -2)}),
            (PJ, 'water damage range', '', 0, 0, [5.0, 10.0]),
            (DM + r'\boltshot_bolt.damage_effect', 'forward velocity', '', 0, 0, 35.0, {'anchor': ('pushback', 56)}),
            (DM + r'\boltshot_bolt.damage_effect', 'forward radius', '', 0, 0, 0.12, {'anchor': ('pushback', 60)}),
            (DM + r'\boltshot_bolt.damage_effect', 'forward exponent', '', 0, 0, 0.2, {'anchor': ('pushback', 64)}),
            (DM + r'\boltshot_bolt.damage_effect', 'outward velocity', '', 0, 0, 3.0, {'anchor': ('pushback', 68)}),
            (DM + r'\boltshot_bolt.damage_effect', 'outward radius', '', 0, 0, 0.3, {'anchor': ('pushback', 72)}),
            (DM + r'\boltshot_bolt.damage_effect', 'outward exponent', '', 0, 0, 0.2, {'anchor': ('pushback', 76)}),
        ],
        'skipped': [
            ("Halo 4's conical spread on the projectile", 'Halo 2 has none: the barrel carries the 15 pellets (point 2)'),
            ("Halo 4's rounds per second 30 / 30", "no cap under a latch: the fuel rod's barrel 0 = 0 (the H2 Magnum's); "
             "barrel 1 0 (the GL's)"),
            ('charged illumination', "Halo 4's 0 = the fuel rod clone's 0 (no row)"),
            ('overheated damage effect (feedback rumble)', 'no Halo 2 field'),
            ('reload time', "the FP animation drives it: the tag field 0"),
        ],
    },

    # step 6 -- make_port_catalog_h2.py boltshot: the BALANCED rows (user 4a 2026-12-14: the Magnum for the bolt, the
    # Shotgun for the blast, 7 rounds a blast; Halo 4's minimum rounds 0 kept, user after boot 2). One ratio PER MODE,
    # so no chain table: every row is written here (an empty table names the entry), as the Plasma Launcher's.
    # The bolt x H2 Magnum / H4 Magnum: damage 8/15, recovery 0.1/0.2, magazine 12/8, initial 36/24, maximum 60/40,
    # speed 400/3000, error 0.25/0.15 + 1.5/1.75, range 40/250 (6.4: degenerate -> Halo 4's 40 kept, Halo 1's rule), aim
    # Halo 4's same mode block on both -> x1 of Halo 2's Magnum (3/12, 6/16); reload the H2 Magnum's 47 frames.
    # The blast x H2 Shotgun / H4 Shotgun: pellets 10/15, damage 16.5/10.5, lower 5/3, falloff 5/1.5 + 8/3.75, speed
    # 120/480, range 8/6.5, cone 8/3 + 10/3; recovery 1/1, charge 0.6 and the heat kept (no yardstick has them).
    'catalog': {
        'table': 'balance_Boltshot_Halo4_to_Halo2.json',
        'weapon_tag': BS + r'\boltshot',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': BS + r'\boltshot', 'field': f, 'block': blk, 'value': v, 'card': card,
              'original': o, **({'nth': nth} if nth else {}), **({'index': idx} if idx is not None else {}),
              'note': note}
             for f, blk, nth, idx, v, o, card, note in (
                # THE BOLT (barrel 0)
                ('Fire Recovery Time', 'Barrels', 0, 0, 0.05, 0.1, 'Rate of Fire',
                 "the bolt: Halo 4's 0.1 x the Magnum's 0.1 / 0.2 (20/s cap; fires 15/s)"),
                ('Error Angle', 'Barrels', 1, 0, 0.667, 0.4, 'Accuracy', 'the bolt: 0.4 x 0.25 / 0.15'),
                ('Error Angle Max', 'Barrels', 1, 0, 1.714, 2.0, 'Accuracy', 'the bolt: 2 x 1.5 / 1.75'),
                ('Rounds Loaded Maximum', 'Magazines', 0, None, 15, 10, 'Ammo Loaded', 'user 4a: 10 x 12 / 8 = 15'),
                ('Rounds Reloaded', 'Magazines', 0, None, 15, 10, 'Ammo Loaded', 'the whole magazine'),
                ('Rounds Total Initial', 'Magazines', 0, None, 45, 30, 'Ammo Inventory', '30 x 36 / 24'),
                ('Rounds Inventory Maximum', 'Magazines', 0, None, 45, 30, 'Ammo Inventory',
                 '40 x 60 / 40 = 60 total - 15 loaded'),
                ('Autoaim Angle', None, 0, None, 3.0, 2.25, 'Autoaim', "x1 of the H2 Magnum's (Halo 4's mode blocks match)"),
                ('Autoaim Range', None, 0, None, 12.0, 20.0, 'Autoaim', "x1 of the H2 Magnum's"),
                ('Magnetism Angle', None, 1, None, 6.0, 5.0, 'Autoaim', "x1 of the H2 Magnum's"),
                ('Magnetism Range', None, 1, None, 16.0, 20.0, 'Autoaim', "x1 of the H2 Magnum's"),
                # THE BLAST (barrel 1)
                ('Projectiles Per Shot', 'Barrels', 0, 1, 10, 15, 'Projectiles Per Shot', 'the blast: 15 x 10 / 15 pellets'),
                ('Rounds Per Shot', 'Barrels', 0, 1, 7, 5, None,
                 'user 4a: 7 rounds a blast of the 15 (two blasts a magazine); fixed, no card'),
                ('Minimum Error', 'Barrels', 1, 1, 9.333, 3.5, 'Accuracy', 'the blast cone: 3.5 x 8 / 3'),
                ('Error Angle', 'Barrels', 1, 1, 9.333, 3.5, 'Accuracy', 'the blast cone: 3.5 x 8 / 3'),
                ('Error Angle Max', 'Barrels', 1, 1, 11.667, 3.5, 'Accuracy', 'the blast cone: 3.5 x 10 / 3'))]
            + [{'class': 'proj', 'tag': BS + r'\projectiles\boltshot_' + pj, 'field': f, 'block': None, 'value': v,
                'card': card, 'original': o, 'note': note}
               for pj, f, v, o, card, note in (
                ('bolt', 'Initial Velocity', 360.0, 2700.0, 'Projectile Velocity', '2700 x 400 / 3000'),
                ('bolt', 'Final Velocity', 360.0, 2700.0, 'Projectile Velocity', '2700 x 400 / 3000'),
                ('blast', 'Initial Velocity', 120.0, 480.0, 'Projectile Velocity', '480 x 120 / 480'),
                ('blast', 'Final Velocity', 120.0, 480.0, 'Projectile Velocity', '480 x 120 / 480'),
                ('blast', 'Maximum Range', 6.769, 5.5, 'Projectile Range', '5.5 x 8 / 6.5'),
                ('blast', 'Air Damage Range', 8.333, 2.5, 'Projectile Range', 'falloff start 2.5 x 5 / 1.5'),
                ('blast', 'Air Damage Range Max', 8.533, 4.0, 'Projectile Range', 'falloff end 4 x 8 / 3.75'))]
            + [{'class': 'jpt!', 'tag': DM + '\\boltshot_' + dm, 'field': f, 'block': None, 'value': v, 'card': card,
                'original': o, 'note': note}
               for dm, f, v, o, card, note in (
                ('bolt', 'Damage Lower Bound', 4.0, 7.5, 'Bullet Damage', 'the bolt: 7.5 x 8 / 15'),
                ('bolt', 'Damage Upper Bound', 4.0, 7.5, 'Bullet Damage', 'the bolt: 7.5 x 8 / 15'),
                ('bolt', 'Damage Upper Bound Max', 4.0, 7.5, 'Bullet Damage', 'the bolt: 7.5 x 8 / 15'),
                ('blast', 'Damage Lower Bound', 10.0, 6.0, 'Bullet Damage', 'a pellet at range: 6 x 5 / 3'),
                ('blast', 'Damage Upper Bound', 15.714, 10.0, 'Bullet Damage', 'a pellet: 10 x 16.5 / 10.5'),
                ('blast', 'Damage Upper Bound Max', 15.714, 10.0, 'Bullet Damage', 'a pellet: 10 x 16.5 / 10.5'))]
            + [{'class': 'nhdt', 'tag': r'ui\hud\boltshot', 'field': f, 'block': 'Bitmap Widgets', 'index': i,
                'value': 1, 'card': None, 'original': 0,
                'note': 'ammo meter %s: the 15-pip art (sequence 1) for the 15-round Balanced magazine'
                        % ('right' if i == 2 else 'left')}
               for i in (2, 3) for f in ('Fullscreen Sequence Index', 'Halfscreen Sequence Index')]),
        'fp_animations': r'objects\characters\*\fp\weapons\pistol\fp_boltshot\fp_boltshot',
        # built at Halo 4's own 51 frames (reload_empty); the H2 Magnum's reload_empty is 47 (h2_bs_ttk_4a)
        'reload_mult': round(47.0 / 51.0, 6),
        # FIRE RULE (user 2026-11-24: 'Apply them all'; port_fire_rule.py), by hand: rof_balance_check reads chain
        # tables and this one has no rows. The bolt: Halo 4 fires 10/s (0.1 = 3 ticks), its Magnum 5/s (0.2), Halo 2's
        # Magnum 10/s (0.1) -> intended 10 x 10 / 5 = 20/s; the Balanced 0.05 fires 15/s (ceil 1.5 = 2 ticks) ->
        # k = 20 / 15. The blast is charge-paced (recovery 1 / 1): listed, not corrected.
        'fire_rule_damage': {'k': 1.333333, 'tags': [DM + r'\boltshot_bolt'],
                             'why': 'by hand 2026-12-15: the Balanced bolt fires 15/s, the ratio rule meant 20/s '
                                    '(source fires 10/s)'},
        'desc': ("Halo 4's Boltshot carried into Halo 2 with its own model, textures, sounds and its own Halo 4 "
                 "first-person animations for both species: a Forerunner sidearm that fires a hardlight bolt on a tap, "
                 "or, held for 0.6 s, a close-range blast of pellets that overheats the gun. Balanced through the "
                 "Magnum (the bolt) and the Shotgun (the blast)."),
    },

    # step 4b -- port_field_audit.py --port h2:boltshot: Halo 4's Boltshot against the tag each port tag was CLONED
    # from, both games (a field where the Boltshot differs from that peer in Halo 4 but the port still reads the peer's
    # Halo 2 value). The bolt here; the BLAST pair (charged_blast vs the Shotgun pellet) by `field_audit_blast`
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (H4BS + r'\storm_stasis_pistol.weapon',
                              r'objects\weapons\support_high\storm_fuel_rod_cannon\storm_fuel_rod_cannon.weapon'),
                   'projectile': (H4BS + r'\projectiles\storm_stasis_pistol_bolt.projectile',
                                  r'objects\weapons\rifle\storm_forerunner_smg\projectiles\storm_forerunner_smg_shard.projectile'),
                   'damage_effect': (H4BS + r'\projectiles\damage_effects\storm_stasis_pistol_bolt.damage_effect',
                                     r'objects\weapons\pistol\storm_magnum\projectiles\storm_magnum_bullet.damage_effect')},
        'target': {'weapon': (WP, FC + r'\flak_cannon.weapon'),
                   'projectile': (PJ, SU + r'\projectiles\suppressor_shard.projectile'),
                   'damage_effect': (DM + r'\boltshot_bolt.damage_effect', MAG + r'\damage_effects\magnum_bullet.damage_effect')},
        # the first run (2026-12-14, after step 4): rows in `numbers` (4b block); the rest decided here
        'decisions': {
            'magazine / aim / velocity / range / damage / acceleration (list 2)': "card-covered: Original = Halo 4's "
                "own, Balanced = the catalog rows (4a)",
            "magnetism range / angle 'by name (closest path)' and magnification range (list 2)": "misfires on another "
                "struct; the range now Halo 4's 1 (ratio; inert at levels 0: a Zoom card sets it)",
            'deviation angle (4 first struct, 2.25 mode block)': "no Halo 2 weapon sets it (zero everywhere, no anchor "
                "to measure): aim from the mode block's autoaim / magnetism rows",
            'weapon type (Halo 4 plasma pistol)': "kept undefined: Halo 2's enum may carry hardcoded Plasma Pistol "
                "behaviour (homing overcharge); the charged pair is the trigger's",
            'barrel flags (Halo 4 131584 / 133122) / magazine flags 8': "Halo 4's bits; the fuel rod's 1536 / 1537 "
                "(can't fire while the other barrel fires or recovers) are the pair's",
            'damage effect reporting type (bolt pistol)': "no Halo 2 value: the kill feed only (the Suppressor's)",
            'rider transfer scales (Halo 4 1 / 1)': "the Magnum's (the Rider Damage rule: no card from Reach on)",
            'ejection port recovery time 1 (barrel 1)': 'no ejection port animation',
            "triggers[1] 'spew' (Halo 4's second trigger)": 'the AI step (point 5) reads it with the _npc bolt',
            'blast (--section field_audit_blast, list 2 = 0): damage reporting type bolt pistol / category shotgun / '
            'conical spread 3.5': "the Shotgun pellet clone's (reporting shotgun, category bullet: kill feed / the "
                "bullet damage group); the spread is the barrel's cone (point 2)",
            # the user's close-out re-check (2026-12-15: 'every ported step, especially 4b'), every list-3 / 4 / 5 row
            # read against the PORT's value (the audit's 'target' column is the Fuel Rod donor's); list 2 = 0 in all
            # five tags after the two rows above; every written value reads back (`h2_port_numbers.py boltshot --show`)
            # weapon, list 3 (174: 109 no Halo 2 field -- object acceleration scales, functions, abandonment, unit
            # scales, ground scale, secondary flags, aim falloff ranges / modes, ammopack, first time pickup type, low
            # ammo threshold, fov scale / dof, Halo 4's firing struct / firing error / accuracy penalties / custom
            # vectors, crate speed, campaign age, zoom time, ready playback scale, fp offset override)
            'Halo 4 rows with no Halo 2 field (109 weapon, 91 projectile)': 'nothing to port',
            'attachments 7 (Halo 4: charge / vent / plate effects at its markers) / the port 4': "the flak clone's "
                "muzzle light + the charge cue (bs_charging lsnd, bs_charge / bs_charge_fp lights by primary_charged); "
                "Halo 4's charge glows are the FP glow cards (point 3; 'good', boot 4)",
            'old message index 6 / sort order 2': "the port's own pickup line (bsh2_*); sort order the clone's 0 "
                "(Halo 4's weapon-list order)",
            'object flags 2560 (Halo 4) / the port 4': "the Fuel Rod clone's (Halo 4's bits mean other things; world "
                "model confirmed, boot 1)",
            'heat 0.1 / 1 / 0.6 / 0.5, trigger latch-autofire / prediction charge / autofire 0.2 / 0.8 / secondary '
            'action charge / charging 0.6 / charged 0.8 / overcharged discharge / flags 0, barrel 0 firing noise loud / '
            'prediction instant / deceleration 0.5, barrel 1 prediction instant / illumination 0.04 / heat 1 / '
            'minimum rounds 0': "Halo 4's own, written (`numbers` / `wiring`; read back)",
            "barrel 1 flags 1541 (Halo 4 133122)": "the fuel rod's 1537 + 'can fire with partial ammo' (user, boot 2)",
            'barrel damage effect reporting type (Halo 4 bolt pistol; the port flak cannon / teh guardians!!1)': "the "
                "Fuel Rod clone's enums: no Halo 2 bolt pistol, the kill feed only",
            'first person weapon offset 0,0,0': "Halo 4's (= the port's); the FP position is fp_anims + pin_base",
            # weapon, list 4 (1) / list 5 (6)
            "trigger flags 0 (list 4: Halo 4's pair agrees)": "written: 'autofire single action only' off (the PP's)",
            'magazine reload time 0 (list 5; the Fuel Rod 5)': 'the FP animation drives the reload (skipped, above)',
            'barrel 0 soft recovery 1, deceleration 0.25 on barrel 1 (list 5)': "Halo 4's, by anchor (read back)",
            'barrel 0 / 1 first person offset 0.334 / -0.042 / -0.063 (list 5)': "the posed muzzle (C2's rule)",
            'barrel 1 rounds per second 0 (list 5; the Fuel Rod 2)': "one release a pull (the GL's; skipped, above)",
            # projectile, list 3 (94: 91 no Halo 2 field)
            'projectile flags 131072 (Halo 4; the yardstick shard 131073) / 0': "bit 17 has no Halo 2 meaning; Halo 4's "
                "bolt lacks bit 0 (oriented along velocity), so the shard clone's 0",
            'projectile damage reporting type bolt pistol / plasma rifle': "the shard clone's enum (kill feed only)",
            'water damage range 5..10': "Halo 4's, written",
            # damage effect, list 3 (9)
            'damage effect flags 4194306 (Halo 4) / 0': "bits 1 and 22 are Halo 4's Magnum's too (4718594), whose Halo "
                "2 counterpart carries 0: the Magnum clone's 0",
            'forward 35 / 0.12 / 0.2, outward 3 / 0.3 / 0.2': "Halo 4's push, written by anchor (read back)",
        },
    },
    'field_audit_blast': {
        'source_kit': 'H4EK',
        'source': {'projectile': (H4BS + r'\projectiles\storm_stasis_pistol_charged_blast.projectile',
                                  r'objects\weapons\rifle\storm_shotgun\projectiles\storm_shotgun_bullet.projectile'),
                   'damage_effect': (H4BS + r'\projectiles\damage_effects\storm_stasis_pistol_charged_shot.damage_effect',
                                     r'objects\weapons\rifle\storm_shotgun\projectiles\storm_shotgun_bullet.damage_effect')},
        'target': {'projectile': (PJB, SG + r'\projectiles\shotgun_bullet.projectile'),
                   'damage_effect': (DM + r'\boltshot_blast.damage_effect', SG + r'\damage_effects\shotgun_bullet.damage_effect')},
    },

    # step 5 -- h2_port_collision.py: the BATTLE RIFLE's authored hull (its .model is the port's, the Suppressor's) on
    # the port's own world skeleton, FITTED to the pistol (the BR is ~2.5x its length: the 1.25 clamp would leave the
    # hull far past the gun)
    'collision': {
        'donor': BR + r'\battle_rifle',
        'port': BS + r'\boltshot',
        'src': r'battle_rifle\collision\battle_rifle_collision.jms',
        'out': BS + r'\collision\boltshot.jms',
        'port_render_jms': BS + r'\render\boltshot.jms',
        'donor_render_jms': r'battle_rifle\render\battle_rifle_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
        'fit': True,
    },

    # step 7 -- the HUD: a clone of the MAGNUM's (the bolt's yardstick; dual-shaped -- its dual widgets idle once
    # dual wield is cleared, the Mauler's), Halo 4's own pips (ammo_burstgun: the Boltshot's CUI `bitmap_ammo_ticks`,
    # 110 x 11 for 10) on the magnum meter's 198 x 28 canvas; one sequence a magazine (the Mauler's rule): seq 0
    # Original's 10, seq 1 Balanced's 15. The plate from the port's mesh; Halo 4's crosshair
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\magnum_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'boltshot_meter',
        'donor_hud': r'ui\hud\magnum',
        'port_hud': r'ui\hud\boltshot',
        'weapon': WP,
        'rounds': 10, 'rows': 1,
        'sequences': [{'rounds': 10, 'tick_w': 13}, {'rounds': 15, 'tick_w': 12}],   # Halo 4's ROUND pip kept round
        'canvas': (198, 28), 'tick_w': 13,
        'tick_art': {'h3': (H4 + r'ui\hud\weapons\forerunner\burst_gun\bitmap\ammo_burstgun', 0), 'h': 13, 'pip_w': 11},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\boltshot_backpack',
        'backpack_size': (62, 30),
        'model_3p': BS_JMS,
        'preview': 'boltshot_meter_preview.png',
    },
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\magnum_bkd',
        'other': NEW_HUD + r'\backgrounds\smg_bkd',        # the other dual plate: same 8 shapes (the Mauler's)
        'name': 'boltshot_bkd',
        'hud': r'ui\hud\boltshot',
        'model_3p': BS_JMS,
        'fallback_box': (105, 191, 5, 34),
        'stretch': 1.4,
        'all_images': {'dim': {4: 0, 5: 1, 6: 2, 7: 3}},
    },
    # Halo 4's crosshair, read off its CUI screen (ui\hud\weapons\forerunner\burst_gun.cui_screen, h4_cusc_dump
    # overlay 0): three rings of four corners -- img_boltpistol_outer 32 x 32 at opacity 0.1 (tl -30, -32; tr -2, -32
    # flipped x; br -1, 0 both; bl -30, 0 flipped y), _middle 16 x 16 at 0.4 (-18, -18 / 2, -18 / -18, 3 / 2, 3), _inner
    # 8 x 8 at 0.85 (-9, -8 / 1, -8 / -9, 1 / 1, 1). Halo 4 spreads them with the bloom (reticule_spread): Halo 2's is
    # still -- the resting layout. SIZE: C1's px_per_unit 1.343
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 8,                 # the magnum's fullscreen crosshair (the Mauler's)
        'name': 'boltshot_reticle',
        'hud': r'ui\hud\boltshot',
        'px_per_unit': 1.343,
        'h4_art': r'ui\hud\weapons\forerunner\burst_gun\bitmap',
        'layout': [('img_boltpistol_outer', -30, -32, 32, 32, False, False, 0.1),
                   ('img_boltpistol_outer', -2, -32, 32, 32, True, False, 0.1),
                   ('img_boltpistol_outer', -1, 0, 32, 32, True, True, 0.1),
                   ('img_boltpistol_outer', -30, 0, 32, 32, False, True, 0.1),
                   ('img_boltpistol_middle', -18, -18, 16, 16, False, False, 0.4),
                   ('img_boltpistol_middle', 2, -18, 16, 16, True, False, 0.4),
                   ('img_boltpistol_middle', -18, 3, 16, 16, False, True, 0.4),
                   ('img_boltpistol_middle', 2, 3, 16, 16, True, True, 0.4),
                   ('img_boltpistol_inner', -9, -8, 8, 8, False, False, 0.85),
                   ('img_boltpistol_inner', 1, -8, 8, 8, True, False, 0.85),
                   ('img_boltpistol_inner', -9, 1, 8, 8, False, True, 0.85),
                   ('img_boltpistol_inner', 1, 1, 8, 8, True, True, 0.85)],
        'preview': 'boltshot_reticle_preview.png',
    },

    # step 8 -- the pickup icon at the reserved U+E14C by the H2 ICON RULE (untinted: white lines over a grey body,
    # Bungie's 160 x 62), and the messages (the fuel rod's fc_* -> bsh2_*, the GL's names list; 'a Fuel Rod Cannon' ->
    # 'a Boltshot')
    'glyph': {
        'box': (160, 62),
        'model_3p': BS_JMS,
        'tif': 'boltshot_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's (a dense H4 mesh)
    },
    'messages': {
        'donor_prefix': 'fc', 'donor_icon': '&flak_cannon',
        'donor_name': 'Fuel Rod Cannon', 'port_name': 'Boltshot',
        'names': [('rods for Fuel Rod Cannon', 'ammo for Boltshot'),
                  ('rod for Fuel Rod Cannon', 'ammo for Boltshot'),
                  ('a Fuel Rod Cannon', 'a Boltshot')],
        'weapon': WP,
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (C1's / C2's route): Halo 4's OWN FP animations (the Foundry dump
    # out\h4_fp\storm_fp_stasis_pistol.json, Halo 1's C3: 38 animations), the arms RE-SOLVED onto Halo 1's = Halo 2's
    # masterchief, the Dervish re-posed from the Chief's frames with the SAW's three Dervish rules from the start; C1's
    # pin_base. Seeded from Bungie's H2 PLASMA PISTOL graphs (one-handed; 15 sound slots both species: the Mauler's
    # reason). THE OVERHEAT (the Plasma Pistol's order fire_2 14 -> overheating 21 -> overheated 44 looped -> o_h_exit
    # 24): Halo 4 plays fire_2, HOLDS its last frame while overheated, then o_h_exit (fire_2's end = o_h_exit's start)
    # -> overheating / overheated = fire_2's last frame held (the Storm Rifle's `hold`). One reload in Halo 4 -> both
    # Halo 2 reloads. Not reproduced: flaps / overcharge (overlays: baked, PLATES), sprint / jump / land / fall /
    # acceleration_screens / ready_initial / first_time_pickup / melee_strike_overheated (no Halo 2 slot)
    'fp_anims': {
        # the FP position (the DMR's rule: arms and gun together, the weapon field 0): Halo 1's C3 after its boots
        # (down 4 units, back 1) -- an observation to check on boot 1
        'model_offset': (-0.01, 0.0, -0.04),
        'kind': 'h4',
        'pin_base': True,                     # C1 rule 3
        'retarget': {
            'graph': H4 + SFP + '.model_animation_graph',
            'render_model': RM,
            'nodes': dict((n, 'frame ' + n) for n in GUN),
            'drop_nodes': tuple(DROP),
            'hand_offset_anims': {'first_person:fire_2': {'r': BLAST_RIGHT},
                                  'first_person:o_h_exit': {'r': BLAST_RIGHT, 'edges': {'out': 12}}},
        },
        'chief_arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
        'weapon_nodes': list(GUN),
        'clear_verify': True,
        # (the targets of `end_into` first: idle)
        'map': [('first_person:idle', 'first_person:idle', {'loop': True}),
                ('first_person:posing:var0', 'first_person:posing:var0', {'loop': True}),
                ('first_person:posing:var1', 'first_person:posing:var1', {'loop': True}),
                ('first_person:ready', 'first_person:ready'),
                ('first_person:put_away', 'first_person:put_away'),
                ('first_person:fire_1:var1', 'first_person:fire_1:var1'),
                ('first_person:fire_1:var2', 'first_person:fire_1:var2'),
                ('first_person:fire_2', 'first_person:fire_2'),
                ('first_person:overcharged', 'first_person:overcharged', {'loop': True}),
                ('first_person:fire_2', 'first_person:overheating', {'hold': 21}),
                ('first_person:fire_2', 'first_person:overheated', {'hold': 30, 'loop': True}),
                ('first_person:o_h_exit', 'first_person:o_h_exit'),
                ('first_person:ready_overheated', 'first_person:ready_overheated'),
                ('first_person:throw_overheated', 'first_person:throw_overheated'),
                ('first_person:reload_full', 'first_person:reload_empty'),
                ('first_person:reload_full', 'first_person:reload_full'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_1'),
                ('first_person:melee_strike_2', 'first_person:melee_strike_2'),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        'hold_nodes': {'masterchief': PLATES, 'dervish': PLATES},
        # C1 rule 4 (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species -- melee 2 1.63 deg,
        # melee 1 1.43, the reload 0.78 off idle's first frame -> their last 8 frames eased onto it; ready_overheated /
        # throw_overheated end on Halo 4's OWN overheated pose, ~20 deg off Halo 2's (fire_2's last frame held) -> eased
        # onto fire_2's frame 21. fire_2 -> idle (15.8) is no seam: Halo 2 plays overheating (= that frame) next
        'end_into': dict({a: ('first_person:idle', 0, 8) for a in (
            # (keyed by the HALO 2 name: kind 'h4' builds one animation a map row -- both reloads)
            'first_person:melee_strike_1', 'first_person:melee_strike_2', 'first_person:reload_empty',
            'first_person:reload_full')},
            **{a: ('first_person:fire_2', 21, 8) for a in (
                'first_person:ready_overheated', 'first_person:throw_overheated')}),
        # the ready (1.17 deg): Halo 4's own 17 frames kept whole, 8 frames APPENDED onto idle (C2's boot 2, `end_tail`)
        'end_tail': {'first_person:ready': ('first_person:idle', 0, 8)},
        # Halo 4's FRAME events (its .frame_event_list) and one sound per Halo 4 cue at its frame (the SAW's rule): posing
        # var1 a / b / c @0 / 27 / 62 (Halo 1's C3; var0 has no event in MCC's bank), every other animation one @0;
        # ready_overheated's event plays nothing in MCC's bank (h2_port_sounds, 2026-12-14): no cue
        'source_events': {'cues': {
            'first_person:ready': [('bs_ready', 0)],
            'first_person:melee_strike_1': [('bs_melee1', 0)],
            'first_person:melee_strike_2': [('bs_melee2', 0)],
            'first_person:reload_empty': [('bs_reload', 0)],
            'first_person:reload_full': [('bs_reload', 0)],
            'first_person:posing:var1': [('bs_pose_a', 0), ('bs_pose_b', 27), ('bs_pose_c', 62)],
            'first_person:o_h_exit': [('bs_oh_exit', 0)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var0': 0.5, 'first_person:posing:var1': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\pistol\fp_boltshot',
                'seed': r'objects\characters\masterchief\fp\weapons\pistol\fp_plasma_pistol\fp_plasma_pistol'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\pistol\fp_boltshot',
                'seed': r'objects\characters\dervish\fp\weapons\pistol\fp_plasma_pistol\fp_plasma_pistol',
                # the SAW's three Dervish rules (H2_PORT_PLAN "SAW rework" 1-3), from the start
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var0', 'first_person:posing:var1']},
                'retarget': {'hand_offset_anims': dict(
                    {a: {'l': DERVISH_LEFT} for a in (
                        'first_person:idle', 'first_person:posing:var0', 'first_person:posing:var1',
                        'first_person:fire_1:var1', 'first_person:fire_1:var2', 'first_person:overcharged',
                        'first_person:moving', 'first_person:look')},
                    **{a: {'l': DERVISH_LEFT, 'edges': e} for a, e in (
                        ('first_person:reload_full', {'in': 10, 'out': 10}),
                        ('first_person:melee_strike_1', {'in': 6, 'out': 8}),
                        ('first_person:melee_strike_2', {'in': 6, 'out': 8}),
                        ('first_person:throw_grenade', {'in': 8, 'out': 8}),
                        ('first_person:throw_overheated', {'in': 8, 'out': 8}),
                        ('first_person:ready', {'out': 8}),
                        ('first_person:ready_overheated', {'out': 8}),
                        ('first_person:put_away', {'in': 3}))},
                    **{'first_person:fire_2': {'l': DERVISH_LEFT, 'r': BLAST_RIGHT},
                       'first_person:o_h_exit': {'l': DERVISH_LEFT, 'r': BLAST_RIGHT, 'edges': {'out': 12}}})}},
        },
        'weapon_dir': BS + r'\fp_boltshot',
    },

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`, C1's / C2's), the player
    # bank forerunner_bolt_pistol_player (Halo 1's C3 events). Fire = crack x body x tail mixed per permutation (C2's
    # rule); the blast = blast x body. THE CHARGE: the plasma pistol's charging loop (the port's own lsnd, step 3) ->
    # its start = Halo 4's whine, its loop = the 6 s hum (no slicing: the charge lasts 0.6 s and Halo 4 discharges
    # 0.8 s after it -- the hum never wraps). One sound per Halo 4 cue (the SAW's rule). The flyby / impact the
    # Suppressor's shared-bank sources, rendered as the port's own (the bolt's look is C2's shard)
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\boltshot_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'boltshot'),
        'audio_key': 'Boltshot',
        'wwise_bank': 'forerunner_bolt_pistol_player',
        'h4_bank': {
            'bs_fire': [BFIRE + ':0,1', BFIRE + ':2', BFIRE + ':3,4'],
            'bs_fire_lod': [BFIRE + ':2'],
            'bs_blast': [BBLAST + ':0,1,2', BBLAST + ':3'],
            'bs_blast_lod': [BBLAST + ':3'],
            'bs_charge_in': [BCHARGE + ':0,1,2'],
            'bs_charge_loop': [BCHARGE + ':3'],
            'bs_ready': ['play_weapons_stasis_pistol_ready'],
            'bs_melee1': ['play_weapons_stasis_pistol_melee_strike_1'],
            'bs_melee2': ['play_weapons_stasis_pistol_melee_strike_2'],
            'bs_reload': ['play_wea_stasis_pistol_reload_full'],
            'bs_pose_a': ['play_bolt_first_person_posing_var1_player_a'],
            'bs_pose_b': ['play_bolt_first_person_posing_var1_player_b'],
            'bs_pose_c': ['play_bolt_first_person_posing_var1_player_c'],
            'bs_oh_exit': ['play_weapons_stasis_pistol_overheat_exit'],
            'bs_drop': ['play_wea_drop_pistol_fr_bolt_pistol_nonplayer'],
            'bs_flyby': ['play_proj_forerunner_whizby_small@proj_forerunner_whizby_small'],
            'bs_impact': ['play_wea_plasma_impact_dirt@plasma_impact_generic',
                          'play_wea_forerunner_impact_generic@forerunner_impact_sweetener']},
        'sounds': {'bs_fire': ('bs_fire', 'weapon_fire'), 'bs_fire_lod': ('bs_fire_lod', 'weapon_fire'),
                   'bs_blast': ('bs_blast', 'weapon_fire'), 'bs_blast_lod': ('bs_blast_lod', 'weapon_fire'),
                   'bs_charge_in': ('bs_charge_in', 'weapon_fire'), 'bs_charge_loop': ('bs_charge_loop', 'weapon_fire'),
                   'bs_ready': ('bs_ready', 'weapon_ready'),
                   'bs_melee1': ('bs_melee1', 'weapon_melee'), 'bs_melee2': ('bs_melee2', 'weapon_melee'),
                   'bs_reload': ('bs_reload', 'weapon_reload'),
                   'bs_pose_a': ('bs_pose_a', 'weapon_animation'), 'bs_pose_b': ('bs_pose_b', 'weapon_animation'),
                   'bs_pose_c': ('bs_pose_c', 'weapon_animation'), 'bs_oh_exit': ('bs_oh_exit', 'weapon_animation'),
                   'bs_drop': ('bs_drop', 'object_impacts'),
                   'bs_flyby': ('bs_flyby', 'projectile_flyby'), 'bs_impact': ('bs_impact', 'projectile_impact')},
        'repoint_fx': [(r'sound\weapons\suppressor_port\su_fire', 'bs_fire'),          # the C2 flash clone's (check 10)
                       (r'sound\weapons\suppressor_port\su_fire_lod', 'bs_fire_lod')],
        # the Fuel Rod's zoom sounds: no zoom (magnification levels 0) -> the ready, so nothing is borrowed (the
        # Concussion Rifle's / Grenade Launcher's way; closing port_sound_refs 2026-12-15)
        'repoint_weapon': [(r'sound\weapons\beam_rifle\beam_rifle_zoom_in', 'bs_ready'),
                           (r'sound\weapons\beam_rifle\beam_rifle_zoom_out', 'bs_ready')],
        'repoint_tags': [(FX + r'\boltshot_blast_fire.effect', r'sound\weapons\shotgun\fire', 'bs_blast'),
                         (FX + r'\boltshot_blast_fire.effect', r'sound_remastered\weapons\shotgun\fire_lod', 'bs_blast_lod'),
                         (FX + r'\boltshot_blast_fire.effect', r'sound_remastered\weapons\shotgun\shotgun_lfe', 'bs_blast_lod'),
                         (FX + r'\bs_charging.sound_looping', r'sound\weapons\plasma_pistol\startcharge', 'bs_charge_in'),
                         (FX + r'\bs_charging.sound_looping', r'sound\weapons\plasma_pistol\charge', 'bs_charge_loop'),
                         (PJ, r'sound\weapons\suppressor_port\su_flyby', 'bs_flyby'),
                         (FX + r'\boltshot.material_effects', r'sound\weapons\magnum\magnum_drop', 'bs_drop'),
                         (FX + r'\boltshot.material_effects', r'sound\weapons\magnum\magnum_drop_soft', 'bs_drop'),
                         (FX + r'\boltshot_bolt.material_effects', r'sound\weapons\suppressor_port\su_drop', 'bs_drop'),
                         (FX + r'\boltshot_bolt.material_effects', r'sound\weapons\suppressor_port\su_impact', 'bs_impact')],
        # the plasma pistol seed's 15 references (both species) onto the port's 9 FP sounds, each at least once (the
        # Mauler's rule); the dual slots unused (a single-wield weapon)
        'graph_sounds': (('plaspistol_melee_one', 'bs_melee1'), ('plaspistol_melee_toidle', 'bs_melee2'),
                         ('plaspistol_melee_two', 'bs_melee2'), ('plaspistol_overheat', 'bs_reload'),
                         ('plaspistol_overheat_exit', 'bs_oh_exit'),
                         ('plaspistol_posing_one', 'bs_pose_a'), ('plaspistol_posing_zero', 'bs_pose_b'),
                         ('plaspistol_ready', 'bs_ready'),
                         ('plaspistol_dual_overheat_exit_l', 'bs_pose_c'),
                         ('plaspistol_dual_overheat_exit_r', 'bs_ready'),
                         ('plaspistol_dual_overheat_l', 'bs_ready'), ('plaspistol_dual_overheat_r', 'bs_ready'),
                         ('plaspistol_dual_posing_l', 'bs_ready'), ('plaspistol_dual_posing_r', 'bs_ready'),
                         ('plaspistol_dual_ready', 'bs_ready')),
        'graph_sound_dir': r'sound\weapons\plasma_pistol' + '\\',
        # BOOT 1 (user: 'volume can be tuned down a bit'): the bolt's fire -2 dB against the default -3 (`gain` is
        # the absolute gain base, C2's note); BOOT 6 (user): the blast the same -2 dB
        'gain': {'bs_fire': -5.0, 'bs_fire_lod': -5.0, 'bs_blast': -5.0, 'bs_blast_lod': -5.0},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_boltshot_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_boltshot_graphs_before_sounds',
    },

    # BORROWED sounds kept ON PURPOSE (port_sound_refs prints them KEEP)
    'sound_keeps': {FX + r'\bs_charging': "the port's own charging lsnd (bs_charge_in / bs_charge_loop), listed BORROW "
                                          "only because it sits in the effects folder (the Focus Rifle's case)"},

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (10, 30)},
    'residency': {'levels': 'all', 'placements': False},
    # THE AI (point 5, 2026-12-14). Halo 2's stock Plasma Pistol: ai\generic has NO special fire (mode 0); the only
    # overcharge is the JACKAL's own entry (jackal.character: mode overcharge, situation 'enemy out of sight', chance
    # 0.2, delay 10) -- the Elite and Grunt characters carry no Plasma Pistol entry (they use ai\generic's). Halo 4's
    # m020 Boltshot entry: special-fire chance 0 -- its AI fires BOLTS only, rate of fire 3 / 8 presses a second, bursts
    # 0.56-0.85 / 0.75-1.1 s. A press is a tap (shorter than the 0.2 s autofire time), so B6 rule 1 (no AI release of a
    # charge) does not arise. Original = Halo 4's: no AI blast (the Jackal's overcharge an option for the Armed boot).
    # USER 2026-12-15 (boot 7): 'No need for the charge behavior, let enemies only shoot normally' -- bolts only, no
    # special fire for any species
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_stasis_pistol',
                       'donor_weapon': FC + r'\flak_cannon'},
}


# ------------------------------------------------------------------------------------------------- the impact repoint
# C2's trick (ports_h2/suppressor.py): the bolt's material effects (a clone of the Suppressor shard's) name the
# Suppressor's impact (48 materials) and fizzle (5). Both old paths are one length and both new paths are one length,
# so every one of those records takes the new length and each pooled string is replaced by its own name; tool.exe
# proves the reference list = the old one with exactly these swaps, every field as before, else the tag is put back.
#     python ports_h2\boltshot.py --repoint-impacts        (after h2_port_weapon; a re-run says 'already')
IMPACTS = [(SUFX + r'\suppressor_impact', FX + r'\boltshot_impact'),
           (SUFX + r'\suppressor_fizzle', FX + r'\boltshot_fizzle')]


def repoint_impacts():
    import struct
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_tagfield as tf
    import h2_tagref
    path = _os.path.join(h2_tagref.H2EK, 'tags', FX + r'\boltshot_bolt.material_effects')
    before = h2_tagref.references(path)
    if not any(r == ('effe', old) for old, _new in IMPACTS for r in before):
        print('   boltshot_bolt.material_effects   impacts already repointed')
        return
    olds = set(len(o) for o, _n in IMPACTS)
    news = set(len(n) for _o, n in IMPACTS)
    assert len(olds) == 1 and len(news) == 1, 'the trick needs one old and one new length'
    old_len, new_len = olds.pop(), news.pop()
    data = open(path, 'rb').read()
    recs = h2_tagref.records(data, old_len, 'effe')
    at = sorted((a, old, new) for old, new in IMPACTS for a in h2_tagref.pooled(data, old))
    want_count = sum(before.count(('effe', old)) for old, _n in IMPACTS)
    # unlike the Suppressor's donor, two stock impacts share the 58-character length (energy_shield_thin_cov,
    # tough_inorganic_rubber): pair the records, in file order, with tool's same-length `effe` references, in its
    # order, and resize only the ones naming a suppressor path (tool proves the pairing below)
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
    print('   boltshot_bolt.material_effects   %d impact / fizzle references repointed (tool-verified)' % len(at))


def barrel1():
    """Fill barrel 1's EMPTY firing effect + firing damage (the Grenade Launcher's, B4: the Fuel Rod's barrel 1 carries
    a `firing effects` element with both references empty; h2_port_weapon's record_from finds the FIRST block of a
    name, barrel 0's). The record goes in the SECOND `firing effects` chunk at barrel 0's element offset;
    h2_tagref.fill_reference proves it with tool."""
    import re
    import struct
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_tagref as R
    import h2_tagfield as tf
    path = _os.path.join(R.H2EK, 'tags', WP)
    for cls, new, field, like in (('effe', FX + r'\boltshot_blast_fire', 'firing effect', FX + r'\boltshot_fire'),
                                  ('jpt!', DM + r'\boltshot_blast_trigger', 'firing damage', DM + r'\boltshot_trigger')):
        x = tf.export(path)
        names = re.findall(r'<block name="([^"]*)"', x)
        which = [k + 1 for k, n in enumerate(names) if n == 'firing effects']   # chunk numbers (root = 0)
        if len(which) < 2:
            raise SystemExit('fewer than two firing effects blocks')
        data = open(path, 'rb').read()
        ch = tf.arrays(data)
        (a0, e0), (a1, e1) = ch[which[0]], ch[which[1]]
        want = cls.encode('latin-1')[::-1]
        rel = None
        for i in range(a0, e0 - 15, 4):
            if data[i:i + 4] == want and struct.unpack_from('<I', data, i + 8)[0] == len(like):
                rel = i - a0
                break
        if rel is None:
            raise SystemExit('barrel 0 has no %s record of %s\'s length' % (cls, like))
        rec = a1 + rel
        n = struct.unpack_from('<I', data, rec + 8)[0]
        if n:
            print('   barrel 1 %s already filled (%d chars)' % (field, n))
            continue
        R.fill_reference(path, cls, new, field=field, record=rec)
        print('      (barrel 1 %s)' % field)


if __name__ == '__main__':
    import sys as _sys
    if '--repoint-impacts' in _sys.argv:
        repoint_impacts()
    if '--barrel1' in _sys.argv:
        barrel1()

# ------------------------------------------------------------------------------------------------- DONE 2026-12-15
# Nine boots, CLASSIC, every point confirmed by the user: Outskirts boots 1-6 (Original; Marine trade; the scorch / glow
#   chain), The Arbiter boot 7 (BALANCED; Armed Elite / Grunt + trades), Outskirts boot 8 (Armed Jackal shielded,
#   Brute, Drone at share 1), Quarantine Zone boot 9 (Armed Flood, Sentinel at share 1). User: enemies fire bolts only.
# Closing checks (boot 7 / 8 builds): port_refs_audit 0 problems (own bolt / blast / triggers / damage, melee GLOBAL);
#   port_sound_refs all OWN + KEEP bs_charging (the Fuel Rod's zoom sounds -> bs_ready); port_volume #fire/blast -5.17,
#   rest -3.17, headroom 3.17 dB, none shared; check 10 (C2 flash clone, before boot 1); world model (boot 1); glyph
#   U+E14C captured (2314a97); resident (palette in all 13). 4b re-run (the user's close-out re-check): list 2 = 0 in
#   all five tags (bolt + `--section field_audit_blast`) after the magnification range 1,1 and the knock-back 0.0571
#   (kit_tag_diff: those two lines only); lists 3 / 4 / 5 decided row by row above; 86 written values read back. 5b:
#   reports/h2_boltshot_5b.txt (bolt 80 dps = the Magnum's; blast 157 vs the Shotgun's 165). Fire rule k 4/3 by hand.
#   Catalog 34 rows (5afb7bd, unchanged by the re-run). Not rebuilt into the 13 levels (the batched rebuild: the user's go).
