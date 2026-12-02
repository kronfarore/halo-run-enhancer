r"""Plasma Launcher into Halo 2 (H2_PORT_PLAN.md wave B (Reach), #B6, "Step 7", alone) -- DONE (2026-11-29 .. 12-01).

The port: Reach's model, textures, Spartan + Elite FP animations and sounds on a clone of Halo 2's PLASMA PISTOL (the
charged pair: latch-autofire, secondary action charge, secondary barrel 1; heat + battery, no magazine; dual wield
cleared), firing bolts built on Halo 2's PLASMA GRENADE projectile (sticks, fuse when at rest, an attached damage slot)
-- barrel 0 the tap's unguided bolt, barrel 1 the volley's GUIDED bolt in a 4-bolt burst. The COVENANT CARBINE's
graph-less `.model` and hull (the Concussion Rifle's). Yardstick the Plasma Grenade + Rocket holes (step 4a, user
2026-11-29): reports/h2_plasma_launcher_4a.md.
"""

import os as _os

PL = r'objects\weapons\support_high\plasma_launcher'   # the source's folder (HREK) AND the port's (H2EK)
PP = r'objects\weapons\pistol\plasma_pistol'           # the weapon donor (H2EK)
PPFX = r'effects\objects\weapons\pistol\plasma_pistol'
PG = r'objects\weapons\grenade\plasma_grenade'         # the bolt donor, the yardstick (H2EK)
PGFX = r'effects\objects\weapons\grenade\plasma_grenade'
FX = r'effects\objects\weapons\support_high\plasma_launcher'   # the reserved effects folder
CC = r'objects\weapons\rifle\covenant_carbine'      # its .model: a Covenant weapon model with NO world graph
PRW = r'objects\weapons\rifle\plasma_rifle'         # the shader seeds (the Plasma Repeater's / CR's, Covenant)
PCI = r'objects\weapons\fixed\plasma_cannon'        # plasma_illum: the indicator template
R = 'reach:'                                        # an HREK path (reach_tags)
RM = R + PL + r'\plasma_launcher.render_model'
WP = PL + r'\plasma_launcher.weapon'
PJ = PL + r'\projectiles\plasma_launcher_bolt.projectile'          # barrel 0: the tap (unguided)
PJV = PL + r'\projectiles\plasma_launcher_bolt_guided.projectile'  # barrel 1: the volley (guided)
DM = PL + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
RS = r'data\sound\weapons'                          # source folders in MCC's haloreach sfx.fsb (.info)
NEW_HUD = r'ui\hud\bitmaps\new_hud'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
PL_JMS = H2EK + r'\data' + '\\' + PL + r'\render\plasma_launcher.jms'   # the mesh the HUD art is drawn from
PL_GLOW = ('pl_emitter', 'pl_indicator', 'pl_display')                  # left out of the drawings
HOLO = PL + r'\bitmaps\plasma_launcher_holo.bitmap'                     # Reach's display atlas
# Reach's weapon nodes -> Halo 2's (b_ dropped; the root is Halo 2's `gun`)
NODES = dict([('b_gun', 'gun')] + [(n, n[2:]) for n in (
    'b_barrel_main', 'b_halogram', 'b_header_lower', 'b_header_upper', 'b_vent_1', 'b_vent_2', 'b_vent_3', 'b_vent_4',
    'b_barrel_1', 'b_barrel_2', 'b_barrel_3', 'b_barrel_4', 'b_barrel_main01', 'b_barrel_front_1', 'b_barrel_front_2',
    'b_barrel_front_3', 'b_barrel_front_4')])
NODES_JMS = dict((k, 'frame ' + v) for k, v in NODES.items())
PLB = PL + r'\bitmaps' + '\\'
PR_MAPS = {PRW + r'\bitmaps\plasma_rifle_bump_active_camo': PLB + 'plasma_launcher_bump',
           PRW + r'\bitmaps\plasma_rifle_bump': PLB + 'plasma_launcher_bump',
           PRW + r'\bitmaps\plasma_rifle': PLB + 'plasma_launcher'}
# Reach's bolt BLUE (Halo 1's B6 reading, reach_function_data): the light volume's profile colour 44 / 117 / 255, the
# projectile light 42 / 83 / 255; the indicator blue of the user's Reach screenshot (~70 / 150 / 255, the CR's)
BLUE = (44 / 255.0, 117 / 255.0, 1.0)
BLUE_LIGHT = (42 / 255.0, 83 / 255.0, 1.0)
HOLO_BLUE = (0.3, 0.6, 1.0)

PORT = {
    'order': 11,
    'wave': 'B6',
    'name': 'Plasma Launcher',
    'source': 'Halo Reach',
    'status': 'done',
    'source_tag': 'objects\\weapons\\support_high\\plasma_launcher\\plasma_launcher',
    'reservations': {
        'message_prefix': 'pl2',
        'glyph': 0xE148,
        'weapon_dir': 'objects\\weapons\\support_high\\plasma_launcher',
        'effects_dir': 'effects\\objects\\weapons\\support_high\\plasma_launcher',
        'fp_graph': 'weapons\\support_high\\fp_plasma_launcher\\fp_plasma_launcher',
        'hud': 'ui\\hud\\plasma_launcher',
        'hud_bitmap_prefix': 'plasma_launcher_',
        'sound_dir': 'sound\\weapons\\plasma_launcher_port',
    },
    # PROPOSED (h2_phase0/h2_phase0_yardsticks.md): same block shape as the port (magazines,
    # barrels) -- the expensive byte edit is a block insert; fields are cheap
    'donor': {'weapon': 'objects\\weapons\\pistol\\plasma_pistol\\plasma_pistol', 'message_prefix': 'pp',
              'why': 'charge trigger + 2 barrels + heat/battery HUD, 0 mags; clear dual wield, charge 0.6 -> 3.0. Alt: flak_cannon (fc)'},
    'yardstick': {
        # step 4a, user 2026-11-29: reports/h2_plasma_launcher_4a.md (h2_pl_ttk_4a.py).
        # REACH (HREK): trigger charge 3.0 s, fire fractions 0.25 / 0.5 / 0.75 / 1 (a bolt more every 0.75 s up to 4),
        # 'can fire from partial charge', charged time 2.0 s then DISCHARGE; 4.75 rounds/s, recovery 0.2, error 0.3 ->
        # 0.8 (min 0); heat 0.4 a bolt, overheated 1.0, back at 0.1, loss 0.85/s (also overheated); age 0.0833333 (12
        # bolts), 'cannot fire at maximum age'; zoom 1 level 3x; aim 3/30, 6/30; strike_melee. BOLT
        # plasma_launcher_grenade: 11 -> 7 wu/s over 1..20 wu, gravity 0.1 / water 0.5, range 180, collision radius
        # 0.02, arming 1, danger 2, timer 0.25..2.5 s WHEN AT REST, guided 45 deg/s (also at rest), leading 1, AI
        # guidance x0.0001, NO 'AI must use ballistic aiming'; old responses: default bounce + potential ATTACH chance 1
        # (default_material), energy_shield_thick impact (detonate) + potential bounce. Damage: impact 2 `collision`
        # (accel 0.1) + free 17.5..175 over 0.6 -> 1.8 (core 0.48, explosion_small, accel 1.75); STUCK: attached
        # 30..300 over 0.6 -> 1.8 (core 0.48, explosion_small, accel 2, flaming death) INSTEAD of the free one.
        # Reach yardsticks: plasma grenade impact 2 + 25..250 over 0.54 -> 1.8 (core 0.432, accel 2), stuck 35..350
        # (accel 2.5), timer 0.9..0.95 at rest, arming 1.4, gravity 0.9 / 0.75; rocket impact 200 `collision` +
        # 0..240 over 0.75 -> 2.5 (explosion_large), 0.8 s, 8 -> 16, range 175, guided 50, aim 5/60 10/25.
        # HALO 2 (H2EK): plasma grenade free 50..120 over 0.75 -> 1.5 (core 0.75, explosion_small, accel 2), ATTACHED
        # 400 radius 0 (explosion_attached, accel 2.25), no impact, timer 1.5 at rest, arming 1.5, gravity 1.0 / 1.0,
        # sticks to UNITS only; rocket impact 150 + 75..200 over 1 -> 2 (explosion_large), 0.8 s, 8 -> 20, range 175,
        # GUIDED 45 deg/s, autoaim 5/45, magnetism 10/25, zoom 1.8, smash_melee; plasma pistol charged pair
        # (latch-autofire, charge 0.6 s, barrel 1 'can fire with partial ammo' + 'tracks fired projectile', the
        # overcharge bolt guided 80 deg/s); the Battle Rifle's barrel `shots per fire` 3,3 at 15/s = a BURST.
        'pick': 'Plasma Grenade + Rocket Launcher for the holes',
        'reason': ("user 2026-11-29 (Halo 1's pick): the plasma grenade is the bolt's own family in both games (plasma, "
                   "explosion_small, sticky, a free AND a stuck burst); the holes (rate, flight, range, guidance, aim, "
                   "zoom, melee, impact) by the Rocket ratio; the charge, heat and battery stay Reach's (no yardstick "
                   "has them: Halo 1's rule). THE CHARGE (user): the plasma pistol's CHARGED PAIR -- tap = one "
                   "unguided bolt at once (barrel 0, paced 0.95 s = Reach's 0.75 s hold + 0.2 s), held 3.0 s + "
                   "released = barrel 1, a BURST of 4 guided bolts at 4.75/s (shots per fire 4; fallback 4 projectiles "
                   "a shot), held 2.0 s past full = discharge. STUCK GROUP (user): Reach's explosion_small (Hunter "
                   "armour x0.25; Halo 2's explosion_attached would make it immune). LOW BATTERY (user): barrel 1's "
                   "'can fire with partial ammo' KEPT -- a volley fires from 1 bolt left (Halo 1's accepted loss). The "
                   "stuck SHAPE waits for the boot-1 measure (does Halo 2 add the free burst to a stuck victim?). "
                   "Legendary free bolts to kill: Elite minor 3 (Original) / 4 (Balanced), Brute 2 / 3, Grunt and "
                   "Jackal 1; a stuck bolt: Elite 2, the rest 1"),
        # DEFAULT = Reach's own numbers (PORTING "Balance"); these are the BALANCED rows (the catalog's)
        'balanced': {
            # the free burst by the PG ratio: 175 x 120/250, lower 17.5 x 50/25; radius 0.6 x 0.75/0.54, 1.8 x 1.5/1.8;
            # core 0.48 x 0.75/0.432; accel 1.75 x 2/2
            'damage': 84.0, 'damage_lower': 35.0, 'radius': (0.833, 1.5), 'core': 0.833, 'accel': 1.75,
            # the impact: the H2 grenade has none (a zero on one side) -> 0
            'impact': 0.0,
            # stuck: the attached slot 300 x 400/350 (replace) -- or 361.7 if Halo 2 adds the free burst too
            # (300 x 520/350 - 84): decided after the boot-1 measure. Group explosion_small (user)
            'attached': 342.86, 'attached_if_both': 361.7,
            # fuse at rest 0.25 x 1.5/0.9, 2.5 x 1.5/0.95; arming 1 x 1.5/1.4; gravity 0.1 x 1.0/0.9, water 0.5 x 1/0.75
            'timer': (0.417, 3.947), 'arming': 1.071, 'gravity': 0.111, 'water_gravity': 0.667,
            # HOLES -> the RL ratio: velocity 11 x 8/8, 7 x 20/16; range 180 x 175/175; guidance 45 x 45/50; recovery
            # x0.8/0.8 (tap 0.95 s, volley 4.75/s kept); zoom 3 x 1.8/1.8; autoaim 3 x 5/5, 30 x 45/60; magnetism 6 x
            # 10/10, 30 x 25/25; melee Reach strike -> H2 smash (the RL's)
            'velocity': (11.0, 8.75), 'range': 180.0, 'guidance': 40.5, 'tap_s': 0.95, 'volley_rate': 4.75,
            'zoom': 3.0, 'autoaim': (3.0, 22.5), 'magnetism': (6.0, 30.0),
            # error: the RL's 0 / 0 is degenerate -> Reach's own 0.3 -> 0.8 (no ratio)
            'error_deg': (0.0, 0.3, 0.8),
            # no yardstick charges, heats or ages: Reach's 3.0 s charge + 2.0 s hold, heat 0.4 / loss 0.85, 12 bolts
            'charge_s': 3.0, 'charged_s': 2.0, 'heat': 'reach', 'battery': 'reach'},
        'candidates': {
            'provisional': 'Plasma Grenade + Rocket Launcher for the holes',
            'alternatives': ['Flak Cannon', 'Rocket Launcher'],
            'direct': 'none',
            'peers': ['Rocket Launcher', 'Flak Cannon', 'Brute Shot'],
            'why': 'charge 3 s, heat 0.4/round + battery, 3x zoom, sticky explosive bolts (H1 pick); H2 has Charge / Latch-Autofire, no lock-on (guidance approximates)',
            # accepted losses, added as they are found (Halo 1's rule)
            'lacks': ("the 0.75 s hold before a single bolt (a tap fires at once, paced 0.95 s), the 2- and 3-bolt charge "
                      "levels (a partial charge released fires ONE bolt), the lock TIME (0.5 s acquire / grace / decay: "
                      "the volley homes on the autoaim target at the shot) and the lock rings, the volley's battery check "
                      "(a volley fires from 1 bolt left: user, 4a)"),
        },
    },
    # step 1 -- h2_port_geometry.py kind 'h3' with `reach:` paths (the DMR's route): Reach's ONE render model is world
    # AND first person; 18 nodes (b_gun; b_barrel_main > the four barrels > their fronts + barrel_main01; the halogram,
    # two headers, four vents), 1 mesh, 5 materials (~6,250 triangles). Markers: primary_trigger (the bore: both barrels
    # fire from it, the GL's two-barrel lesson); the grip (right_hand, the origin) -> `flashlight` (Halo 2's FP light:
    # the Arbiter-flashlight rule); left_hand_spartan -> `left_hand_mc`. Dropped: weapon_stow_anchor, the *_fp / marine
    # / brute hand markers (no Halo 2 user)
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': PL,
        'world': 'plasma_launcher', 'fp': 'fp_plasma_launcher',
        'materials': {'plasma_launcher_metal': 'pl_metal', 'plasma_launcher_shell': 'pl_shell',
                      'emitter_beam': 'pl_emitter', 'circular_indicator': 'pl_indicator',
                      'plasma_launcher_display': 'pl_display'},
        'world_permutation': 'default', 'world_region': 'default',   # the Carbine .model / render model's names
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger', 'right_hand': 'flashlight', 'left_hand': 'left_hand',
                    'left_hand_elite': 'left_hand_elite', 'left_hand_spartan': 'left_hand_mc'},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's (the AR's)
        'render': ['plasma_launcher', r'plasma_launcher\fp_plasma_launcher'],
        'fine_weld': True,                    # the DMR's boot 1: tool's 1/512 weld drops small triangles
    },

    # step 2 -- kind 'h3' with `reach:` bitmaps, 1024 -> 512 (the DMR's). Reach's metal / shell sample ONE diffuse + one
    # normal map (the metal a pioneer-truck detail map too: dropped); shaders reseeded from the Concussion Rifle's (Halo
    # 2's Covenant plasma rifle main / dull). THE DISPLAY (Reach: the plasma pistol's display self-illum + the holo
    # meter), THE CIRCULAR INDICATOR (a halogram of the holo map) and THE EMITTER RING: lit static shapes off the holo
    # map in Reach's indicator blue on the indicator template (plasma_illum, additive) -- the CR's indicator, Halo 1's B6
    # look. The full-charge cue is the attachments' (the Laser's way), judged on boot 1
    'textures': {
        'kind': 'h3',
        'rel': PL + r'\bitmaps',
        'shaders_dir': PL + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(R + PLB + 'plasma_launcher_diffuse.bitmap', 'plasma_launcher', PRW + r'\bitmaps\plasma_rifle', 'color', (512, 512)),
                    (R + PLB + 'plasma_launcher_normal.bitmap', 'plasma_launcher_bump', PRW + r'\bitmaps\plasma_rifle_bump', 'bump', (512, 512)),
                    (R + HOLO, 'plasma_launcher_indicator', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', (0.5 * HOLO_BLUE[0], 0.5 * HOLO_BLUE[1], 0.5 * HOLO_BLUE[2]), 0), None)],
        'shaders': [
            ('pl_metal', PRW + r'\shaders\plasma_rifle_main', PR_MAPS),
            ('pl_shell', PRW + r'\shaders\plasma_rifle_main', PR_MAPS),
            ('pl_emitter', PCI + r'\shaders\plasma_illum', {PCI + r'\bitmaps\plasma_cannon': PLB + 'plasma_launcher_indicator'}),
            ('pl_indicator', PCI + r'\shaders\plasma_illum', {PCI + r'\bitmaps\plasma_cannon': PLB + 'plasma_launcher_indicator'}),
            ('pl_display', PCI + r'\shaders\plasma_illum', {PCI + r'\bitmaps\plasma_cannon': PLB + 'plasma_launcher_indicator'}),
        ],
        'report_rows': [(PLB + 'plasma_launcher_bump', 'the port'), (PRW + r'\bitmaps\plasma_rifle_bump', 'Bungie Plasma Rifle')],
    },

    # step 3 -- h2_port_weapon.py: the PLASMA PISTOL's weapon (the charged pair, heat + battery, its HUD, its charge cue:
    # overcharge lights + charging loop + the charging glow, all scaled `primary_charged`), the Carbine's graph-less
    # Covenant .model (the CR's); two bolts on the PLASMA GRENADE's projectile (sticks, fuse when at rest, attached damage)
    # with its look (armed glow, light, contrail, detonations, the fuse-start effect); the free / stuck bursts the
    # grenade's damage, the impact the pistol bolt's (plasma_slow -> collision: Reach's 2). Every green plasma-pistol look
    # is recoloured to Reach's blue (`--recolour`); the grenade's own look is Halo 2's blue already
    'weapon': {
        'weapon': WP,
        'clones': [(PP + r'\plasma_pistol.weapon', WP),
                   (CC + r'\covenant_carbine.model', PL + r'\plasma_launcher.model'),
                   (PG + r'\plasma_grenade.projectile', PJ),
                   (PG + r'\plasma_grenade.projectile', PJV),
                   (PG + r'\damage_effects\plasma_grenade_explosion.damage_effect', DM + r'\plasma_launcher_explosion.damage_effect'),
                   (PG + r'\damage_effects\plasma_grenade_attached_explosion.damage_effect', DM + r'\plasma_launcher_attached_explosion.damage_effect'),
                   (PP + r'\damage_effects\plasma_pistol_bolt.damage_effect', DM + r'\plasma_launcher_impact.damage_effect'),
                   (PP + r'\damage_effects\plasma_pistol_trigger.damage_effect', DM + r'\plasma_launcher_trigger.damage_effect'),
                   (PP + r'\damage_effects\plasma_pistol_charge_trigger.damage_effect', DM + r'\plasma_launcher_volley_trigger.damage_effect'),
                   # the trigger's charging feedback (rumble + a blue screen lighten: no damage; port_refs_audit, boot 1 build)
                   (PP + r'\damage_effects\plasma_pistol_overcharged.damage_effect', DM + r'\plasma_launcher_charging.damage_effect'),
                   # the weapon's looks: both firing effects, the muzzle lights, the charge cue (lights, their flares,
                   # the charging loop, the charging glow at the bore), the pistol's muzzle flare, the drop sounds
                   (PPFX + r'\fire_bolt.effect', FX + r'\plasma_launcher_fire.effect'),
                   (PPFX + r'\charged_bolt_fire.effect', FX + r'\plasma_launcher_volley_fire.effect'),
                   (PPFX + r'\muzzle_flash.light', FX + r'\plasma_launcher_muzzle_flash.light'),
                   (PP + r'\plasma_pistol_muzzle.light', FX + r'\plasma_launcher_heat.light'),
                   (r'effects\generic_lights\overcharge.light', FX + r'\pl_charge.light'),
                   (r'effects\generic_lights\overcharge_fp.light', FX + r'\pl_charge_fp.light'),
                   (PPFX + r'\overcharge.lens_flare', FX + r'\pl_charge_flare.lens_flare'),
                   (PPFX + r'\overcharge_fp.lens_flare', FX + r'\pl_charge_flare_fp.lens_flare'),
                   (r'sound\weapons\plasma_pistol\charging.sound_looping', FX + r'\pl_charging.sound_looping'),
                   (PPFX + r'\charging_bolt.effect', FX + r'\pl_charging_glow.effect'),
                   (r'effects\lens_flares\plasma_pistol.lens_flare', FX + r'\plasma_launcher_muzzle.lens_flare'),
                   (MAT + r'\plasma_pistol.material_effects', FX + r'\plasma_launcher.material_effects'),
                   # the bolt's looks (the grenade's): armed glow, light, flight loop, contrail, fuse start (the stick
                   # beep), both detonations, the impact material effects
                   (PGFX + r'\plasma_grenade_armed.effect', FX + r'\bolt_armed.effect'),
                   (PG + r'\plasma_grenade.light', FX + r'\bolt.light'),
                   (r'sound\weapons\plasma_grenade\plas_proj.sound_looping', FX + r'\pl_projectile.sound_looping'),
                   (PGFX + r'\projectile.contrail', FX + r'\bolt.contrail'),
                   (PGFX + r'\detonation_start.effect', FX + r'\bolt_stuck.effect'),
                   (r'effects\impact\explosion_small\plasma_grenade\airborne_detonation.effect', FX + r'\detonation_airborne.effect'),
                   (r'effects\impact\explosion_small\plasma_grenade\detonation.effect', FX + r'\detonation.effect'),
                   (MAT + r'\plasma_grenade.material_effects', FX + r'\bolt.material_effects'),
                   # step 7: the BEAM RIFLE's HUD (battery text, heat meter, the zoomed battery + heat meters, the scope
                   # widget: the Spartan Laser's, A2) -- the pistol's has no scope widget for Reach's 3x hex scope
                   (r'ui\hud\beam_rifle.new_hud_definition', r'ui\hud\plasma_launcher.new_hud_definition'),
                   # BOOT 1 ('13 bolts'): the certain misfire from 0.9999 stops the 13th bolt (step 4) -- its effect (a smoke
                   # puff + plasma sparks, recoloured) and its rumble own, the Spartan Laser's
                   (PPFX + r'\misfire.effect', FX + r'\plasma_launcher_misfire.effect'),
                   (PP + r'\damage_effects\plasma_pistol_trigger_misfire.damage_effect', DM + r'\plasma_launcher_misfire.damage_effect')],
        # (boot 1 cloned widget_simple_flash_red as plasma_launcher_scope_blue, both hud_elite colours Reach's blue; BOOT 2,
        # user: 'the reticle is Arbiter pink, the other parts Spartan blue' -> the zoom's rings / pips take the RETICLE's
        # own shader, widget_simple_flash_green: Chief blue 117/186/255, Elite violet 237/166/255, as the whole HUD)
        # THE 3P LABEL: the pistol's pistol / pp (one-handed) -> missile / rl (the Spartan Laser's: Reach files the
        # launcher as weapon class `missile`, a shoulder-held heavy; Marines and the Armed CLASS_DONORS took it on the Laser)
        'string_ids': {'pistol': 'missile', 'pp': 'rl'},
        'string_ids_done': ('weapon name', 'rl'),
        # the impact by Reach's group name (4a: `collision`); the charge cue's markers -> the bore (the port's model has
        # one firing marker: the pistol's secondary_trigger / _flare1 name its charged-shot muzzle)
        'string_id_renames': [(DM + r'\plasma_launcher_impact.damage_effect', {'plasma_slow': 'collision'}),
                              # the stuck burst by Reach's group (4a, user: Hunter armour x0.25, not Halo 2's immune)
                              (DM + r'\plasma_launcher_attached_explosion.damage_effect', {'explosion_attached': 'explosion_small'}),
                              (WP, {'secondary_trigger_flare1': 'primary_trigger', 'secondary_trigger': 'primary_trigger'}),
                              # check 10: the pistol's flash and charging glow sit on ITS model's `secondary_trigger` (the
                              # port's model has primary_trigger only: drawn at the grip otherwise)
                              (FX + r'\plasma_launcher_fire.effect', {'secondary_trigger': 'primary_trigger'}),
                              (FX + r'\pl_charging_glow.effect', {'secondary_trigger': 'primary_trigger'}),
                              # the misfire puff sits on the pistol's three vent markers (none on the port's model)
                              (FX + r'\plasma_launcher_misfire.effect', {'vent_front': 'primary_trigger', 'vent_mid': 'primary_trigger',
                                                                         'vent_rear': 'primary_trigger'})],
        'wiring': [
            (WP, 'hlmt', PP + r'\plasma_pistol', PL + r'\plasma_launcher', 'world model', {'nth': 0}),
            (PL + r'\plasma_launcher.model', 'mode', CC + r'\covenant_carbine', PL + r'\plasma_launcher', 'the world render model', {'nth': 0}),
            (WP, 'mode', PP + r'\fp_plasma_pistol\fp_plasma_pistol', PL + r'\fp_plasma_launcher\fp_plasma_launcher', 'first person models, both species (one model)', {'every': True}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\pistol\fp_plasma_pistol\fp_plasma_pistol',
             r'objects\characters\masterchief\fp\weapons\support_high\fp_plasma_launcher\fp_plasma_launcher', "Master Chief FP graph: Reach's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\pistol\fp_plasma_pistol\fp_plasma_pistol',
             r'objects\characters\dervish\fp\weapons\support_high\fp_plasma_launcher\fp_plasma_launcher', "Dervish FP graph: Reach's Elite animations"),
            (WP, 'foot', MAT + r'\plasma_pistol', FX + r'\plasma_launcher', 'material effects (the weapon: drops)'),
            (WP, 'ligh', PPFX + r'\muzzle_flash', FX + r'\plasma_launcher_muzzle_flash', 'the muzzle light (recoloured blue)'),
            (WP, 'ligh', PP + r'\plasma_pistol_muzzle', FX + r'\plasma_launcher_heat', 'the heat glow at the bore (recoloured blue)'),
            (WP, 'ligh', r'effects\generic_lights\overcharge', FX + r'\pl_charge', 'the charge cue light'),
            (WP, 'ligh', r'effects\generic_lights\overcharge_fp', FX + r'\pl_charge_fp', 'the charge cue light (FP)'),
            (WP, 'lsnd', r'sound\weapons\plasma_pistol\charging', FX + r'\pl_charging', "the charge loop (Reach's, step 10)"),
            (WP, 'effe', PPFX + r'\charging_bolt', FX + r'\pl_charging_glow', 'the charging glow at the bore (recoloured blue)'),
            (WP, 'lens', r'effects\lens_flares\plasma_pistol', FX + r'\plasma_launcher_muzzle', "the pistol's muzzle flare (recoloured blue)"),
            (WP, 'nhdt', r'ui\hud\pp_test', r'ui\hud\plasma_launcher', 'its own HUD (step 7)'),
            # Reach's strike_melee -> Halo 2's smash_melee (4a: the RL's), both versions
            (WP, 'jpt!', r'objects\weapons\damage_effects\strike_melee', r'objects\weapons\damage_effects\smash_melee', "the melee (the RL's, 4a)"),
            (WP, 'jpt!', r'objects\weapons\damage_effects\strike_melee_response', r'objects\weapons\damage_effects\smash_melee_response', "the melee response (the RL's)"),
            # barrel 0: the tap
            (WP, 'proj', PP + r'\projectiles\plasma_pistol_bolt', PJ[:-len('.projectile')], 'barrel 0: the tap bolt (unguided)'),
            (WP, 'effe', PPFX + r'\fire_bolt', FX + r'\plasma_launcher_fire', 'firing effect, barrel 0'),
            (WP, 'jpt!', PP + r'\damage_effects\plasma_pistol_trigger', DM + r'\plasma_launcher_trigger', 'firing damage, barrel 0'),
            (WP, 'effe', PPFX + r'\misfire', FX + r'\plasma_launcher_misfire', 'misfire effect, barrel 0 (the 13th bolt)'),
            (WP, 'jpt!', PP + r'\damage_effects\plasma_pistol_trigger_misfire', DM + r'\plasma_launcher_misfire', 'misfire rumble, barrel 0'),
            # barrel 1: the volley
            (WP, 'proj', PP + r'\projectiles\plasma_pistol_charged_bolt', PJV[:-len('.projectile')], 'barrel 1: the volley bolt (guided)'),
            (WP, 'effe', PPFX + r'\charged_bolt_fire', FX + r'\plasma_launcher_volley_fire', 'firing effect, barrel 1'),
            (WP, 'jpt!', PP + r'\damage_effects\plasma_pistol_charge_trigger', DM + r'\plasma_launcher_volley_trigger', 'firing damage, barrel 1'),
            (WP, 'jpt!', PP + r'\damage_effects\plasma_pistol_overcharged', DM + r'\plasma_launcher_charging', "the trigger's charging feedback"),
            # the charge cue's own parts: the lights' flares, the loop's tracks (step 10)
            (FX + r'\pl_charge.light', 'lens', PPFX + r'\overcharge', FX + r'\pl_charge_flare', "the charge light's own flare"),
            (FX + r'\pl_charge_fp.light', 'lens', PPFX + r'\overcharge_fp', FX + r'\pl_charge_flare_fp', "the FP charge light's own flare"),
            (FX + r'\pl_charging.sound_looping', 'lsnd', r'sound_remastered\weapons\plasma_pistol\charging',
             FX + r'\pl_charging', 'its remastered twin: itself (no plasma pistol sound left, the GL\'s)'),
        ] + [row for pj in (PJ, PJV) for row in (
            # the two bolts: the grenade's model and look, the port's bursts / impact / sounds
            (pj, 'foot', MAT + r'\plasma_grenade', FX + r'\bolt', 'impact material effects'),
            (pj, 'effe', PGFX + r'\plasma_grenade_armed', FX + r'\bolt_armed', 'the armed glow'),
            # the light's path is pooled twice (the grenade's model names the same path): nth picks by trial
            (pj, 'ligh', PG + r'\plasma_grenade', FX + r'\bolt', 'the bolt light', {'nth': 0}),
            (pj, 'lsnd', r'sound\weapons\plasma_grenade\plas_proj', FX + r'\pl_projectile', 'the flight loop'),
            (pj, 'cont', PGFX + r'\projectile', FX + r'\bolt', 'the trail'),
            (pj, 'effe', PGFX + r'\detonation_start', FX + r'\bolt_stuck', 'the fuse start (stuck / at rest)'),
            (pj, 'effe', r'effects\impact\explosion_small\plasma_grenade\airborne_detonation', FX + r'\detonation_airborne', 'the airborne burst'),
            (pj, 'effe', r'effects\impact\explosion_small\plasma_grenade\detonation', FX + r'\detonation', 'the ground burst'),
            (pj, 'jpt!', PG + r'\damage_effects\plasma_grenade_explosion', DM + r'\plasma_launcher_explosion', 'the free burst'),
            (pj, 'jpt!', PG + r'\damage_effects\plasma_grenade_attached_explosion', DM + r'\plasma_launcher_attached_explosion', 'the stuck burst'),
            (pj, 'jpt!', '', DM + r'\plasma_launcher_impact', "the impact (Reach's 2: the grenade has none)", {'field': 'impact damage',
             # the record placed (the Laser's trigger effect: dozens of empty references, 400 spots took hours): the
             # 16-byte `impact damage` record right before `boarding detonation time`
             'record_from': ('boarding detonation time', '', 0, -16)}))],
        'shared': [(r'objects\weapons\damage_effects\smash_melee(_response)', "the RL's / Fuel Rod's melee (4a: Reach strike -> H2 smash)"),
                   (PG + r'\plasma_grenade (hlmt)', "the bolt's model: Halo 2's plasma grenade in flight (blue already)"),
                   (PG + r'\damage_effects\plasma_grenade_boarding_explosion', "the boarding bursts (a vehicle boarder's grenade: unused by a launcher bolt)"),
                   (r'effects\impact\explosion_small\plasma_grenade\bounce', "the bounce (Reach's bolt attaches everywhere: the Jackal shield only)"),
                   (PPFX + r'\overheated', "the overheat vent (Reach's launcher has none of its own: 4b)"),
                   ],
    },

    # step 4 -- h2_port_numbers.py: REACH's OWN values (DEFAULT = Original, boot 1); the balanced rows are the catalog's.
    # THE CHARGED PAIR (4a, user) on the plasma pistol's own trigger (latch-autofire, prediction charge, secondary action
    # charge, secondary barrel 1): charging 0.6 -> Reach's 3.0 s, charged time 2.0 s + overcharged action DISCHARGE
    # (fires barrel 1 by itself, Reach's), the zero fields placed from the secondary barrel (the Laser's offsets, A2).
    # BARREL 0 = the tap: one unguided bolt, recovery 0.95 s (Reach's single-bolt cycle 0.75 s hold + 0.2 s: the pistol's
    # 0.05 would let taps spam 5/s). BARREL 1 = the volley: shots per fire 4 at 4.75/s (a BURST, the Battle Rifle's
    # field), recovery 0.2. Heat 0.4 a bolt (a volley 1.6: overheats), loss 0.85 (also overheated), back at 0.1; age
    # 0.0833333 a bolt (12 bolts), 'cannot fire at maximum age' kept, the misfire off (chance 0); dual wield cleared;
    # zoom 1 level 3x; aim 3/30, 6/30; error 0 / 0.3 -> 0.8 (nth 1: the single-wield cone). THE BOLTS (both): 11 -> 7
    # wu/s over 1..20 wu, gravity 0.1 / water 0.5, range 180, collision radius 0.02, arming 1, danger 2, fuse WHEN AT REST
    # 0.25..2.5 s, flags = oriented along velocity only (the grenade's 'AI must use ballistic aiming' and 'detonation max
    # time if attached' off: Reach has neither), leading 1; sticks EVERYWHERE (the grenade's attach 'only against
    # units' cleared: Reach's potential attach chance 1). The volley's bolt guided 45 deg/s. DAMAGE: impact 2
    # `collision` (accel 0.1); free 17.5..175 over 0.6 -> 1.8 (core 0.48, explosion_small, accel 1.75); STUCK: Reach's
    # 30..300 INSTEAD of the free -- Halo 2's grenade data (its attached burst has radius 0: the victim only, beside the
    # free area burst) says Halo 2 applies BOTH, so the attached slot = Reach's 300 - 175 = 12.5..125 over the same
    # radius (core 0.48, accel 0.25 = 2 - 1.75): victim and bystanders take Reach's 300 (to confirm on boot 1), group
    # explosion_small (4a, user)
    'numbers': {
        'numbers': [
            # the trigger: the charged pair's times
            (WP, 'charging time', 'new triggers', 0, 0, 3.0),
            # ARMED A/B (user 2026-12-01, after boot 4e's occasional AI misfires: an AI that stops pressing before the
            # discharge loses the charge): Reach's 2.0 s hold window at full -> 0.5 s (option 2, boot 4f: still
            # misfires; the player's shorter window is fine) -> 0 (option 3, boot 4g: the Hunter cannon's / gravity
            # cannon's setup -- the volley fires the moment the charge completes, no hold window at all)
            (WP, 'charged time', 'new triggers', 0, 0, 0.0, {'anchor': ('secondary barrel', 22)}),
            (WP, 'overcharged action', 'new triggers', 0, 0, 2, {'anchor': ('secondary barrel', 26)}),   # none -> discharge
            (WP, 'charged illumination', 'new triggers', 0, 0, 0.5),          # Reach's 0.5 (Halo 1's 4b)
            # barrel 0: the tap
            (WP, 'fire recovery time', 'barrels', 0, 0, 0.95),
            (WP, 'heat generated per round', 'barrels', 0, 0, 0.4),
            (WP, 'age generated per round', 'barrels', 0, 0, 0.0833333),
            (WP, 'error angle', 'barrels', 0, 1, [0.3, 0.8], {'anchor': ('projectiles per shot', 10)}),
            # barrel 1: the volley -- a burst of 4 at 4.75/s, a bolt's heat / age each
            (WP, 'shots per fire', 'barrels', 1, 0, [4, 4]),
            (WP, 'rounds per second', 'barrels', 1, 0, [4.75, 4.75], {'anchor': ('flags', 4)}),
            (WP, 'fire recovery time', 'barrels', 1, 0, 0.2),
            (WP, 'heat generated per round', 'barrels', 1, 0, 0.4),
            (WP, 'age generated per round', 'barrels', 1, 0, 0.0833333),
            (WP, 'error angle', 'barrels', 1, 1, [0.3, 0.8], {'anchor': ('projectiles per shot', 10)}),
            # heat: Reach's loss 0.85 / s, also while overheated
            (WP, 'heat loss per second', '', 0, 0, 0.85),
            (WP, 'overheated heat loss per second', '', 0, 0, 0.85),
            # the battery: no misfire (Reach has none; 'cannot fire at maximum age' stops the 13th bolt)
            # BOOT 1 (user): 'it's 13 bolts' -- 0.0833333 accumulates in float32 to 0.9999996 after 12 bolts, under the
            # 1.0 'cannot fire at maximum age' needs, so a 13th fires (0.08333336 would reach 1.0, but tool's export prints
            # the field to 6 decimals: no row or byte edit can be verified). The Spartan Laser's fix (A2): a certain
            # MISFIRE from 0.9999 stops the 13th bolt
            (WP, 'age misfire start', '', 0, 0, 0.9999),
            (WP, 'age misfire chance', '', 0, 0, 1.0),
            # flags'': `can be dual wielded` (bit 22) cleared -- Reach's launcher is two-handed; `cannot fire at maximum
            # age` kept (4196352 -> 2048)
            (WP, 'flags', '', 0, 2, 2048),
            # zoom: one level at 3x (the pistol has none)
            (WP, 'magnification levels', '', 0, 0, 1, {'anchor': ('autoaim angle', -10)}),
            (WP, 'magnification range', '', 0, 0, [3.0, 3.0], {'anchor': ('autoaim angle', -8)}),
            (WP, 'autoaim angle', '', 0, 0, 3.0),
            (WP, 'autoaim range', '', 0, 0, 30.0),
            (WP, 'magnetism angle', '', 0, 1, 6.0),
            (WP, 'magnetism range', '', 0, 1, 30.0),
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
        ] + [row for pj in (PJ, PJV) for row in (
            # THE BOLTS (both): flight, fuse, flags, the attach everywhere
            (pj, 'flags', '', 0, 1, 1),                                   # oriented along velocity only
            (pj, 'collision radius', '', 0, 0, 0.02, {'anchor': ('arming time', -4)}),
            (pj, 'arming time', '', 0, 0, 1.0),
            # danger radius (AI-only, no card): Reach's 2.0 kept every wielder from firing up close (boot 4k: min
            # firing range 1.0 and still no shot inside ~2-3 wu) -- boot 4l: 0.5, the Concussion Rifle port's (Reach's own there):
            # "the right direction", still a delay before acting up close -- boot 4m: 0 (user: enemies are expendable)
            (pj, 'danger radius', '', 0, 0, 0.0),
            (pj, 'timer', '', 0, 0, [0.25, 2.5]),
            (pj, 'maximum range', '', 0, 0, 180.0, {'anchor': ('timer', 12)}),
            (pj, 'air gravity scale', '', 0, 0, 0.1),
            (pj, 'air damage range', '', 0, 0, [0.0, 180.0]),             # Reach 0,0 = unset -> the range
            (pj, 'water gravity scale', '', 0, 0, 0.5),
            (pj, 'initial velocity', '', 0, 0, 11.0, {'anchor': ('water gravity scale', 12)}),
            (pj, 'final velocity', '', 0, 0, 7.0, {'anchor': ('water gravity scale', 16)}),
            (pj, 'acceleration range', '', 0, 0, [1.0, 20.0], {'anchor': ('water gravity scale', 28)}),
            (pj, 'targeted leading fraction', '', 0, 0, 1.0, {'anchor': ('water gravity scale', 40)}),
            # the grenade's attach 'only against units' cleared: Reach's bolt sticks to walls too
            (pj, 'flags', 'material responses', 0, 1, 0))] + [
            # the volley's bolt: guided at Reach's 45 deg/s (the tap's unguided: Reach's AI and taps are)
            (PJV, 'guided angular velocity (lower)', '', 0, 0, 45.0, {'anchor': ('water gravity scale', 20)}),
            (PJV, 'guided angular velocity (upper)', '', 0, 0, 45.0, {'anchor': ('water gravity scale', 24)}),
            # THE IMPACT: Reach's 2 `collision` (the group: `weapon` string_id_renames), accel 0.1
            (DM + r'\plasma_launcher_impact.damage_effect', 'damage lower bound', '', 0, 0, 2.0),
            (DM + r'\plasma_launcher_impact.damage_effect', 'damage upper bound', '', 0, 0, [2.0, 2.0]),
            # THE FREE BURST: 17.5..175 over 0.6 -> 1.8, core 0.48, accel 1.75 (explosion_small: the grenade's)
            (DM + r'\plasma_launcher_explosion.damage_effect', 'damage lower bound', '', 0, 0, 17.5),
            (DM + r'\plasma_launcher_explosion.damage_effect', 'damage upper bound', '', 0, 0, [175.0, 175.0]),
            (DM + r'\plasma_launcher_explosion.damage_effect', 'radius', '', 0, 0, [0.6, 1.8]),
            (DM + r'\plasma_launcher_explosion.damage_effect', 'aoe core radius', '', 0, 0, 0.48),
            (DM + r'\plasma_launcher_explosion.damage_effect', 'instantaneous acceleration', '', 0, 0, 1.75),
            # THE STUCK BURST beside the free one (Halo 2 applies both): Reach's 300 - 175 over the same radius
            (DM + r'\plasma_launcher_attached_explosion.damage_effect', 'damage lower bound', '', 0, 0, 12.5),
            (DM + r'\plasma_launcher_attached_explosion.damage_effect', 'damage upper bound', '', 0, 0, [125.0, 125.0]),
            (DM + r'\plasma_launcher_attached_explosion.damage_effect', 'radius', '', 0, 0, [0.6, 1.8],
             {'anchor': ('damage lower bound', -28)}),     # radius, cutoff, flags, side effect, category, flags', core
            (DM + r'\plasma_launcher_attached_explosion.damage_effect', 'aoe core radius', '', 0, 0, 0.48,
             {'anchor': ('damage lower bound', -4)}),
            (DM + r'\plasma_launcher_attached_explosion.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.25),
            # step 4b (port_field_audit --port h2:plasma_launcher, 2026-11-29), lists 2 / 3 / 4: Reach's own
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.5),
            (WP, 'illumination recovery time', 'barrels', 1, 0, 0.5),
            (WP, 'ai scariness', '', 0, 0, 5.0),
            (WP, 'firing noise', 'barrels', 0, 0, 3),                   # Reach's shout (the pistol's loud)
            (WP, 'firing noise', 'barrels', 1, 0, 3),
            (WP, 'deviation angle', '', 0, 0, 3.0, {'anchor': ('autoaim angle', 16)}),   # autoaim x2, magnetism' x2
            (WP, 'active camo ding', '', 0, 0, 1.0, {'anchor': ('age misfire start', 56)}),   # misfire x2, 3 sound refs
            # BOOT 1, THE ZOOM (the `scope` section): the two carriers (beam rifle side-meter borders) centred on the
            # crosshair -- registration 0.5 / 0.5 (placed from the offset before the offset is zeroed), offset 0, no
            # mirror / flip flags, input 1 BASIC zero (was 'time on overheat': the flash-pulse input)
            ] + [row for i in (9, 11) for row in (
            (r'ui\hud\plasma_launcher.new_hud_definition', 'fullscreen registration point', 'bitmap widgets', i, 0,
             [0.5, 0.5], {'anchor': ('fullscreen offset', 12)}),
            (r'ui\hud\plasma_launcher.new_hud_definition', 'fullscreen offset', 'bitmap widgets', i, 0, [0, 0]),
            (r'ui\hud\plasma_launcher.new_hud_definition', 'flags', 'bitmap widgets', i, 0, 0),
            (r'ui\hud\plasma_launcher.new_hud_definition', 'input 1', 'bitmap widgets', i, 0, 0))] + [
            # BOOT 2: the battery bar's widget (10, battery_meter_zoomed) centred the same way; its input (WEAPON battery
            # fraction) and its flags (0) kept
            (r'ui\hud\plasma_launcher.new_hud_definition', 'fullscreen registration point', 'bitmap widgets', 10, 0,
             [0.5, 0.5], {'anchor': ('fullscreen offset', 12)}),
            (r'ui\hud\plasma_launcher.new_hud_definition', 'fullscreen offset', 'bitmap widgets', 10, 0, [0, 0]),
            # THE LOOK, the colours that are plain fields (the colour FUNCTIONS are `--recolour`'s): the pistol's green
            # lights (0.08 / 1 / 0.06) -> Reach's projectile-light blue (42 / 83 / 255); its pale-green heat glow -> a
            # pale blue; the muzzle flare's reflection -> Reach's bolt blue
            (FX + r'\plasma_launcher_muzzle_flash.light', 'diffuse upper bound', '', 0, 0, list(BLUE_LIGHT)),
            (FX + r'\plasma_launcher_muzzle_flash.light', 'specular upper bound', '', 0, 0, list(BLUE_LIGHT)),
            (FX + r'\pl_charge.light', 'diffuse upper bound', '', 0, 0, list(BLUE_LIGHT)),
            (FX + r'\pl_charge.light', 'specular upper bound', '', 0, 0, list(BLUE_LIGHT)),
            (FX + r'\pl_charge_fp.light', 'diffuse upper bound', '', 0, 0, list(BLUE_LIGHT)),
            (FX + r'\pl_charge_fp.light', 'specular upper bound', '', 0, 0, list(BLUE_LIGHT)),
            (FX + r'\plasma_launcher_heat.light', 'diffuse upper bound', '', 0, 0, [0.55, 0.75, 1.0]),
            (FX + r'\plasma_launcher_heat.light', 'specular upper bound', '', 0, 0, [0.5, 0.7, 1.0]),
            (FX + r'\plasma_launcher_muzzle.lens_flare', 'color', 'reflections', 0, 0, list(BLUE)),
        ],
        'skipped': [
            ("Reach's fire fractions 0.25 / 0.5 / 0.75 / 1 (a bolt more every 0.75 s)", '4a (user): the charged pair -- a tap = 1 bolt, a full charge = 4'),
            ("Reach's lock-on (acquire 0.5 s, grace, decay, the lock rings)", 'no Halo 2 lock: the volley homes on the autoaim target at the shot'),
            ("Reach's guided angular velocity at rest 45 / AI guidance x0.0001 / AI velocity scales", 'no Halo 2 field'),
            ('melee strike_melee', "the RL's smash_melee (4a: Reach strike -> Halo 2 smash, the GL's)"),
        ],
    },

    # step 5 -- the Carbine's authored hull (its .model is the port's, the CR's / Plasma Repeater's) on the port's own skeleton
    'collision': {
        'donor': CC + r'\covenant_carbine',
        'port': PL + r'\plasma_launcher',
        'src': r'covenant_carbine\collision\collision.jms',
        'out': PL + r'\collision\plasma_launcher.jms',
        'port_render_jms': PL + r'\render\plasma_launcher.jms',
        'donor_render_jms': r'covenant_carbine\render\covenant_carbine_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
    },

    # step 9 -- h2_port_fp_anims.py kind 'reach' (the DMR's route): Reach's OWN FP animations for BOTH species
    # (Spartan -> masterchief, Elite -> dervish), helpers dropped. Reach's PL graph (65 nodes Spartan / 59 Elite): fire_1
    # x3 (24), idle 99, posing x2, ready 26 / put_away 5, melee_strike_1 / 2 (5 / 30 / 42), OVERCHARGED 79 (the held
    # full charge = Halo 2's plasma pistol `overcharged`), throw_grenade. Halo 2's pistol plays `fire_2` for the charged
    # shot: Reach's fire_1:var1 serves it (alias). Not reproduced: charge_up (a 60-frame overlay while charging) and the
    # flapN_open / _close / flaps overlays (Reach opens the four barrels by the charge FUNCTIONS: no Halo 2 slot, Halo 1's
    # B6), reload_empty / _full (no magazine), sprint / jump / land / fall / ready_initial / hero_ready
    'fp_anims': {
        'kind': 'reach',
        'species': {
            'masterchief': {
                'graph': R + r'objects\characters\spartans\fp\weapons\support_high\fp_plasma_launcher\fp_plasma_launcher.model_animation_graph',
                'arms_rm': R + r'objects\characters\spartans\fp\fp.render_model',
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\support_high\fp_plasma_launcher',
                # the SMG for its 17 sound slots (the DMR's reason)
                'seed': r'objects\characters\masterchief\fp\weapons\rifle\fp_smg\fp_smg'},
            'dervish': {
                'graph': R + r'objects\characters\elite\fp\weapons\support_high\fp_plasma_launcher\fp_plasma_launcher.model_animation_graph',
                'arms_rm': R + r'objects\characters\elite\fp\fp.render_model',
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\support_high\fp_plasma_launcher',
                'seed': r'objects\characters\dervish\fp\weapons\rifle\fp_smg\fp_smg'},
        },
        'weapon_dir': PL + r'\fp_plasma_launcher',
        'weapon_rm': RM,
        'weapon_nodes': sorted(NODES.values()),
        'node_names': NODES,
        'drop_nodes': ('pedestal', 'aim_pitch', 'aim_yaw', 'l_humerus', 'r_humerus', 'l_radius', 'r_radius',
                       'l_handguard', 'r_handguard'),
        'aliases': {'first_person:look': ['first_person:overlays', 'first_person:pitch_and_turn'],
                    'first_person:fire_1:var1': ['first_person:fire_1:var1', 'first_person:fire_2']},
        # the FP position: the Concussion Rifle's accepted (-0.005, -0.002, -0.041) -- Reach's launcher, like the CR,
        # has a first person weapon offset of 0 (its override 0, 0, -0.01 unused: the DMR / GL built on the plain field)
        'model_offset': (-0.005, -0.002, -0.041),
        'skip': ['first_person:look', 'first_person:acceleration_screens', 'first_person:fall', 'first_person:jump',
                 'first_person:land_hard', 'first_person:land_soft', 'first_person:ready_initial',
                 'first_person:sprint_enter', 'first_person:sprint_exit', 'first_person:sprint_loop',
                 'first_person:sprint_loop_airborne', 'first_person:hero_ready', 'first_person:charge_up',
                 'first_person:flaps', 'first_person:reload_empty', 'first_person:reload_full']
                + ['first_person:flap%d_%s' % (i, s) for i in (1, 2, 3, 4) for s in ('open', 'close')],
        'looping': ['first_person:idle', 'first_person:posing:var1', 'first_person:posing:var2',
                    'first_person:overcharged'],
        'overlay_reference': 'first_person:idle',
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'clear_verify': True,
        # Reach's graph: one sound event an animation, at frame 0 (the DMR's measurement)
        'source_events': {'cues': {'first_person:melee_strike_1': [('pl_melee', 0)],
                                   'first_person:melee_strike_2': [('pl_melee', 0)],
                                   'first_person:posing:var1': [('pl_pose1', 0)],
                                   'first_person:posing:var2': [('pl_pose2', 0)],
                                   'first_person:ready': [('pl_ready', 0)]}},
    },

    # step 10 -- h2_port_sounds.py: Reach's OWN sounds from MCC's haloreach sfx.fsb (the DMR's `bank`), layered as Reach's
    # effects layer them (Halo 1's B6 reading): FIRE = plas_launcher_fire + rocket_launcher_tails_ext (Reach's firing
    # effect), the far layer pl_lod_far in fire_lod (every remastered sweetener on it: the Mauler's / Laser's rule); the
    # volley's bolts the same fire; the BURST = pl_proj_expl + expl_tail_outdoor (Reach's detonation effect); the STICK
    # = pl_proj_stick_beep in the fuse-start effect (Halo 1's boot 2: the bolt at rest = stuck); the flight loop
    # pl_proj_loop; THE CHARGE = plas_launcher_charge `in` (a 5 s rise over the whole charge + hold) as the loop's start,
    # its full-charge sustain (3.0 - 4.5 s, Halo 1's slice) as the loop -- Reach's own loop decodes SILENT in Halo 1:
    # its RMS checked on this run; DROPS Reach's fuel rod's (no launcher drop: Halo 1's). One Spartan FP set for both
    # species (Reach's plaslauncher_elite_fp unused, as the DMR's)
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\plasma_launcher_fire.effect',
        'bank': 'haloreach',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'plasma_launcher'),
        'audio_key': 'Plasma Launcher',
        'h3_bank': {'pl_fire': [RS + r'\plasma_launcher\plas_launcher_fire', RS + r'\rocket_launcher\rocket_launcher_tails_ext'],
                    'pl_fire_lod': [RS + r'\plasma_launcher\pl_lod_far'],
                    'pl_ready': [RS + r'\plasma_launcher\plaslauncher_fp\plaslauncher_ready'],
                    'pl_melee': [RS + r'\plasma_launcher\plaslauncher_fp\plaslauncher_melee'],
                    'pl_pose1': [RS + r'\plasma_launcher\plaslauncher_fp\plaslauncher_pose1'],
                    'pl_pose2': [RS + r'\plasma_launcher\plaslauncher_fp\plaslauncher_pose2'],
                    'pl_expl': [RS + r'\plasma_launcher\pl_proj_expl', RS + r'\surround_tails\outdoor\expl_tail_outdoor'],
                    'pl_expl_far': [RS + r'\plasma_launcher\pl_proj_expl'],
                    'pl_stick': [RS + r'\plasma_launcher\pl_proj_stick_beep'],
                    'pl_proj': [RS + r'\plasma_launcher\plas_launcher_proj_loop\pl_proj_loop\loop'],
                    'pl_charge_in': [RS + r'\plasma_launcher\plas_launcher_charge\plas_launcher_charge\in'],
                    'pl_charge_reach_loop': [RS + r'\plasma_launcher\plas_launcher_charge\plas_launcher_charge\loop'],
                    'pl_drop': [RS + r'\flak_cannon\flak_cannon_drop'],
                    'pl_drop_soft': [RS + r'\flak_cannon\flak_cannon_drop_soft']},
        # the charge loop = the `in`'s full-charge sustain (Halo 1's slice 3.0 - 4.5 s)
        'split': {'pl_charge_loop': ('pl_charge_in', 3.0, 4.5)},
        'sounds': {'pl_fire': ('pl_fire', 'weapon_fire'), 'pl_fire_lod': ('pl_fire_lod', 'weapon_fire'),
                   'pl_ready': ('pl_ready', 'weapon_ready'), 'pl_melee': ('pl_melee', 'weapon_melee'),
                   'pl_pose1': ('pl_pose1', 'weapon_animation'), 'pl_pose2': ('pl_pose2', 'weapon_animation'),
                   'pl_expl': ('pl_expl', 'projectile_detonation'), 'pl_expl_far': ('pl_expl_far', 'projectile_detonation'),
                   'pl_stick': ('pl_stick', 'projectile_impact'), 'pl_proj': ('pl_proj', 'projectile_flyby'),
                   'pl_charge': ('pl_charge_in', 'weapon_charge'), 'pl_charge_loop': ('pl_charge_loop', 'weapon_charge'),
                   'pl_drop': ('pl_drop', 'object_impacts'), 'pl_drop_soft': ('pl_drop_soft', 'object_impacts')},
        'repoint_fx': [(r'sound\weapons\plasma_pistol\fire', 'pl_fire'),
                       (r'sound_remastered\weapons\plasma_pistol\fire_lod', 'pl_fire_lod')],
        'repoint_tags': [
            (FX + r'\plasma_launcher_volley_fire.effect', r'sound\weapons\plasma_pistol\chargefire', 'pl_fire'),
            (FX + r'\detonation.effect', r'sound\weapons\plasma_grenade\plasma_expl', 'pl_expl'),
            (FX + r'\detonation.effect', r'sound_remastered\weapons\plasma_grenade\plasma_expl_lod', 'pl_expl_far'),
            (FX + r'\detonation.effect', r'sound_remastered\weapons\plasma_grenade\plasma_expl_lfe\lfe', 'pl_expl_far'),
            (FX + r'\detonation_airborne.effect', r'sound\weapons\plasma_grenade\plasma_expl', 'pl_expl'),
            (FX + r'\detonation_airborne.effect', r'sound_remastered\weapons\plasma_grenade\plasma_expl_lod', 'pl_expl_far'),
            (FX + r'\detonation_airborne.effect', r'sound_remastered\weapons\plasma_grenade\plasma_expl_lfe\lfe', 'pl_expl_far'),
            (FX + r'\bolt_stuck.effect', r'sound_remastered\weapons\plasma_grenade\plasma_grenade_charge', 'pl_stick'),
            (FX + r'\pl_projectile.sound_looping', r'sound\weapons\plasma_grenade\plasma_proj2', 'pl_proj'),
            (FX + r'\pl_charging.sound_looping', r'sound\weapons\plasma_pistol\startcharge', 'pl_charge'),
            (FX + r'\pl_charging.sound_looping', r'sound\weapons\plasma_pistol\charge', 'pl_charge_loop'),
            (FX + r'\plasma_launcher.material_effects', r'sound\weapons\plasma_pistol\plasma_pistol_drop', 'pl_drop'),
            (FX + r'\plasma_launcher.material_effects', r'sound\weapons\plasma_pistol\plasma_pistol_drop_soft', 'pl_drop_soft')],
        # the SMG seed's 17 references, all repointed; unused dual / reload slots point at the ready
        'graph_sounds': (('smg_melee1', 'pl_melee'), ('smg_ready', 'pl_ready'), ('smg_reload', 'pl_ready'),
                         ('smg_reload_full', 'pl_ready'), ('smg_dual_ready', 'pl_ready'),
                         ('smg_posing_var0', 'pl_pose1'), ('smg_posing_var1', 'pl_pose2'),
                         ('smg_dual_reload_left', 'pl_ready'), ('smg_dual_reload_right', 'pl_ready'),
                         ('smg_dual_posing_0_l', 'pl_ready'), ('smg_dual_posing_0_r', 'pl_ready'),
                         ('smg_dual_posing_1_l', 'pl_ready'), ('smg_dual_posing_1_r', 'pl_ready'),
                         ('smg_dual_posing_2_l', 'pl_ready'), ('smg_dual_posing_2_r', 'pl_ready'),
                         ('smg_dual_posing_3_l', 'pl_ready'), ('smg_dual_posing_3_r', 'pl_ready')),
        'graph_sound_dir': r'sound\weapons\smg' + '\\',
        'gain': {},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_plasma_launcher_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_plasma_launcher_graphs_before_sounds',
    },

    # step 7 -- the HUD: the BEAM RIFLE's clone (`weapon` clones: the battery percentage text, the heat meter, the zoomed
    # battery + heat meters, the scope widget -- the Spartan Laser's, A2). No ammo meter (a battery): h2_port_meter
    # `backpack_only` draws just the stowed icon
    'meter': {
        'backpack_only': True,
        'port_hud': r'ui\hud\plasma_launcher',
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\plasma_launcher_backpack',
        'backpack_size': (62, 30),
        'model_3p': PL_JMS,
        'model_skip': PL_GLOW,
    },
    # the beam rifle plate: 12 images -- 0-3 the bright plates, 4-7 the ZOOM ARCS (no symbol, kept as Bungie's), 8-11 their
    # dim twins; the box / ramp / rim the Spartan Laser's measured ones (its boots 2-6 on the same plate)
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\beam_rifle_bkd',
        'other': NEW_HUD + r'\backgrounds\sniper_rifle_bkd',
        'name': 'plasma_launcher_bkd',
        'hud': r'ui\hud\plasma_launcher',
        'model_3p': PL_JMS,
        'model_skip': PL_GLOW,
        'fallback_box': (80, 196, 2, 33),
        'ramp': ((0, 196, 223), (0, 9, 209)),
        'rim_safe': True,
        'stretch': 1.4,
        'all_images': {'dim': {8: 0, 9: 1, 10: 2, 11: 3}, 'skip': [4, 5, 6, 7]},
    },
    # Reach's crosshair (its chud `plasma_launcher`: hud_reticles #31 at (1.2, 1.25), 'mirror horizontal, mirror vertical')
    # -- the sprite is ONE QUADRANT (a corner bracket + a tick pointing at the centre, the top-left one), drawn four times
    # about the centre at Reach's widget origin 0.945 (Halo 1's B6 RQ: the copies overlap 5.5 %): the centre at sprite
    # (47 / 2 + 22.2, 44 / 2 + 20.8) = (45.7, 42.8) (h2_port_reticle `quad`). SIZE: Halo 1's provisional ~127 px at
    # 1080p (no Reach screenshot yet) / 1.117 (Halo 2's px a bitmap px) = ink 114
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 19,                # the beam rifle's (the cloned HUD's crosshair)
        'name': 'plasma_launcher_reticle',
        'hud': r'ui\hud\plasma_launcher',
        'footprint': 1.0,
        'h3_art': {'sheet': R + r'ui\chud\bitmaps\hud_reticles', 'sequence': 31, 'yardstick': 31,
                   'quad': (45.7, 42.8, 1.0), 'target_ink': 114},
        'preview': 'plasma_launcher_reticle_preview.png',
    },
    # THE 3x SCOPE (Reach's chud `plasma_launcher`, collection `scope`): its central LENS `scope_mask` = a hex QUARTER
    # (mirrored both ways, the outside dim) on the beam rifle's one scope widget, at the Needle Rifle's / DMR's
    # `ring_quarter`. Reach's chud state data does not decode (Halo 1's B6: every widget's zoom reads 0) -> `zoom` named;
    # the lens is animated (scale 0) -> scale 1. Span: Halo 1's screenshot-fitted 931 units. NOT YET (no centred spare
    # widget in the beam rifle HUD): the top / side hex cells, the blue rings, the bolt pips, the charge bar -- boot 1
    'scope': {
        'rel': NEW_HUD + r'\scope_masks',
        'donor': NEW_HUD + r'\scope_masks\beam_rifle_scope_mask',
        'name': 'plasma_launcher_scope_blank',
        'hud': r'ui\hud\plasma_launcher.new_hud_definition',
        # BOOT 1 (user: 'the zoom HUD needs work', with Reach's zoom screenshot): the WHOLE mask. Reach's is 3-fold (big
        # cells top / lower left / lower right, small cells between), so only the central lens can be a mirrored quarter;
        # the rest is two centred pictures on the beam rifle's zoom-only side-meter widgets (Reach's zoom shows no side
        # meters): heat_border_zoomed = the dark cells (the scope_masks shader: it darkens), battery_border_zoomed = the
        # blue rings + pips (a widget_simple_flash clone in Reach's blue). The other four zoomed meter widgets blank.
        # heat_background_zoomed is NOT a carrier: its clip / total cutoff 60 / 10 hides it on a low battery
        'widgets': ('scope_mask', 'heat_background_zoomed', 'heat_meter_zoomed', 'heat_border_zoomed',
                    'battery_meter_zoomed', 'battery_border_zoomed', 'battery_background_zoomed'),
        'size': (8, 8),
        'art': {'chud': R + r'ui\chud\plasma_launcher',
                'ring': ('scope_mask', 'scope_mask', 'plasma_launcher_scope_mask'), 'ring_size': 512,
                # FITTED to the user's Reach screenshot offline (h2_pl_scope_fit.py, promoted: the composite at 1.117 screen px
                # a bitmap px laid over the screenshot): the cluster 3 % larger (span 931.1 -> 903) and 7 % wider than
                # Reach's regular hexes (`stretch_x`); hex edges and the outer ring then coincide
                'span': 903.0, 'aspect': 16.0 / 9.0, 'stretch_x': 1.07,
                'ring_quarter': (860, 484),
                'px_per_unit': 1080.0 / 903.0 / 1.117,
                'picture_size': 1024,
                'ring_widget': {'zoom': True, 'scale': (1.0, 1.0)},
                # Reach's chud: the cells are ONE placement turned +-120 deg by its animation (`rotate`), the small cells
                # mirror about their own offset (`mirror_local`); the rings are animated at scale 0 -> Reach's 1.09,
                # turned 180 deg (a negative scale: Halo 1's boot 3 'mirrored rings'); the pips x0.93 (the screenshot's
                # 274 / 167 px, unscaled by the cluster's fit). meter_new = Reach's live CHARGE meter (the diagonal bar;
                # Halo 2's HUD has no charge input) -> BOOT 2 (user: 'draw it as the battery'): `meters` below.
                # lowbatt_flash_scope not drawn
                'carriers': True,
                'pictures': [
                    {'widget': 'heat_border_zoomed', 'name': 'plasma_launcher_scope_cells',
                     'per_widget': dict([(n, {'drop': True}) for n in (
                         'crosshair', 'charging_meter', 'locking_outer_ring', 'locking_inner_ring', 'locked_outer_ring',
                         'locked_inner_ring', 'scope_mask', 'outer_crosshair', 'inner_crosshair', 'meter_new',
                         'outer_pips', 'lowbatt_flash_scope', 'meter', 'red_flash')] + [
                         ('scope_mask_top', {'zoom': True}),
                         ('scope_mask_left', {'zoom': True, 'rotate': 120.0}),
                         ('scope_mask_right', {'zoom': True, 'rotate': -120.0}),
                         ('scope_mask_sm_bottom', {'zoom': True, 'mirror_local': True}),
                         ('scope_mask_sm_left', {'zoom': True, 'mirror_local': True}),
                         ('scope_mask_sm_right', {'zoom': True, 'mirror_local': True})])},
                    # BOOT 2: flat blue art (Halo 2's reticle convention, the reticle's own 0/0/201) under the RETICLE's
                    # shader; the two rings see-through ('somewhat transparent': 0.35, the screenshot's ring over the
                    # lens: 95/124/145 on 80/85/88 against the bar's 114/212/254), the pips solid
                    {'widget': 'battery_border_zoomed', 'name': 'plasma_launcher_scope_bits', 'rgb': (0, 0, 201),
                     'per_widget': dict([(n, {'drop': True}) for n in (
                         'crosshair', 'charging_meter', 'locking_outer_ring', 'locking_inner_ring', 'locked_outer_ring',
                         'locked_inner_ring', 'scope_mask', 'scope_mask_top', 'scope_mask_left', 'scope_mask_right',
                         'scope_mask_sm_bottom', 'scope_mask_sm_left', 'scope_mask_sm_right', 'meter_new',
                         'lowbatt_flash_scope', 'meter', 'red_flash')] + [
                         ('outer_crosshair', {'zoom': True, 'scale': (-1.09, -1.09), 'alpha': 0.35}),
                         ('inner_crosshair', {'zoom': True, 'scale': (-1.09, -1.09), 'alpha': 0.35}),
                         ('outer_pips', {'zoom': True, 'scale': (0.93, 0.93)})])}],
                # BOOT 2, THE DIAGONAL BAR as the BATTERY: the beam rifle's zoomed battery meter (battery_meter_zoomed:
                # ammo_meter shader, WEAPON battery fraction, its colours by species) given the bar's shape, measured on
                # the user's screenshot (screen px from the crosshair at 955.5 / 540): a strip along the right hex edge,
                # cut level at the top and along the other hex direction at the bottom; it empties from the top down
                'meters': [{'widget': 'battery_meter_zoomed', 'name': 'plasma_launcher_scope_bar', 'size': 512,
                            'screen_px': 1.117,
                            'quad': [(261.7, 11.5), (275.6, 11.5), (140.4, 233.4), (133.5, 221.9)],
                            'fill': ((137.0, 227.6), (268.6, 11.5))}],
                'shaders': {'heat_border_zoomed': r'ui\hud\shaders\scope_masks',
                            'battery_border_zoomed': r'ui\hud\shaders\widget_simple_flash_green'}},
    },
    # step 8 -- the pickup icon at the reserved U+E148, untinted (the H2 ICON RULE); pp_* -> pl2_*
    'glyph': {
        'box': (160, 62),
        'model_3p': PL_JMS,
        'model_skip': PL_GLOW,
        'tif': 'plasma_launcher_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's (Reach's dense mesh)
    },
    'messages': {
        'donor_prefix': 'pp', 'donor_icon': '&plasma_pistol',
        'donor_name': 'Plasma Pistol', 'port_name': 'Plasma Launcher',
        'names': [('a Plasma Pistol', 'a Plasma Launcher')],
        'weapon': WP,
    },

    # step 4b -- port_field_audit.py --port h2:plasma_launcher: the source pair (Reach's launcher vs Reach's yardstick: the
    # RL weapon for the holes, the PLASMA GRENADE's projectile and burst) against the target pair (the port vs Halo 2's)
    'field_audit': {
        'source_kit': 'HREK',
        'source': {'weapon': (PL + r'\plasma_launcher.weapon', r'objects\weapons\support_high\rocket_launcher\rocket_launcher.weapon'),
                   'projectile': (PL + r'\projectiles\plasma_launcher_grenade.projectile', PG + r'\plasma_grenade.projectile'),
                   'damage_effect': (PL + r'\projectiles\damage_effects\plasma_launcher_grenade_detonation.damage_effect',
                                     PG + r'\damage_effects\plasma_grenade_explosion.damage_effect')},
        'target': {'weapon': (WP, r'objects\weapons\support_high\rocket_launcher\rocket_launcher.weapon'),
                   'projectile': (PJ, PG + r'\plasma_grenade.projectile'),
                   'damage_effect': (DM + r'\plasma_launcher_explosion.damage_effect',
                                     PG + r'\damage_effects\plasma_grenade_explosion.damage_effect')},
        # the close-out re-check (2026-12-01, user: 'every ported step, especially 4b'): every row of lists 2-5 and the
        # decidable list-3 rows, read against the BUILT port's values (h2_tag_dump.py). The '-- no such field in Halo 2'
        # rows of list 3 are Reach-only fields (campaign age, perpendicular friction, ...): nothing to write
        'decisions': {
            # weapon, list 2: 0 to port; the 5 'already written' are step 4b's first run (illumination recovery 0.5,
            # movement / turning acceleration + velocity)
            # weapon, list 4 (the source pair agrees, the port differs from the target donor)
            'bounding radius 0.2 (source 0, donor 0.2875)': "the plasma pistol clone's; Reach's 0 is unset",
            'ai scariness 5': "Reach's own (written at step 4b)",
            'age misfire start 0.9999 / chance 1': "the 13th bolt (boot 1): 1/12 x 12 stays under 1.0 in float32; the "
                                                   "Spartan Laser's misfire stops it",
            'trigger autofire time 0.0667 / throw 0.5': "the plasma pistol's charged pair (latch-autofire); Reach's charge "
                                                       "trigger has none",
            'trigger secondary action charge': 'the charged pair: the hold charges barrel 1 (step 4a, user)',
            'barrel 0 rounds per shot 0': 'a battery weapon (no magazine): the pistol clone draws age, not rounds',
            'first person weapon offset 0': "the position lives in fp_anims model_offset (the CR's / DMR's)",
            # weapon, list 5 (no source counterpart)
            'acceleration scale 1.25 / old message index 6 / sort order 2 / on-ground scales 1.5':
                "the plasma pistol clone's (pickup and HUD bookkeeping; the pickup message is the port's own pl2)",
            "flags'' 2048 cannot fire at maximum age": "Reach's own flag that exists in Halo 2 (the battery stops at empty)",
            'barrel 0 soft recovery fraction 1': "the plasma pistol clone's",
            'barrels first person offset 0': "the plasma pistol clone's; the bore is the model's primary_trigger",
            'barrel 1 flags 5 (can fire with partial ammo)': 'step 4a (user): a volley fires from 1 bolt left',
            'barrel 1 rounds per shot 0': 'a battery weapon',
            'barrel 1 firing noise shout / illumination recovery 0.5': "Reach's own (step 4b)",
            'magazines (missing; the RL yardstick has one)': 'a battery weapon: the plasma pistol has no magazine block',
            # weapon, list 3 (decide by hand)
            'bounding offset 0': "Reach's 0 (the RL's 0.07 is its own model)",
            'attachments 7 (Reach 4)': "the plasma pistol clone's charge / overheat / misfire attachments, recoloured "
                                       "Reach blue, plus the charge loop (pl_charging)",
            'flags 4 (unused bit)': "the plasma pistol clone's",
            'overheated threshold 1 / heat illumination 1 / deviation angle 3 / charged illumination 0.5':
                "Reach's own (written at step 4)",
            'weapon type plasma pistol (Reach plasma launcher, RL rocket launcher)':
                "the donor's: Halo 2 has no plasma launcher type; left as the pistol's through every Armed boot (the "
                "overcharge special fire is the pistol's AI path)",
            'trigger flags 0 / behavior latch-autofire / prediction charge':
                "the plasma pistol's charged pair (step 4a): Reach's 'charge' behavior has no Halo 2 twin",
            'charging time 3 / charged time 0 / overcharged action discharge':
                "Reach's 3 s charge; charged time 0 = the Hunter cannon's (Armed boot 4g: the AI fires the volley when "
                "the charge completes; the player's too, user OK)",
            "barrel 0 flags 2048 (don't clear fire bit after recovering)": "the plasma pistol clone's",
            'barrel 0 damage effect reporting type': "the donor's (the plugin's enum name 'teh guardians' is a label "
                                                     "slip: Bungie's rocket launcher holds the same index)",
            # projectile, list 2
            'boarding detonation time 1.5 (Reach 0)': "the plasma grenade's: Reach's 0 is unset; the boarding damage is "
                                                      "the grenade's (port_refs_audit: feedback field, ok)",
            'air damage range 0,180 (Reach 0,0)': "Reach's 0,0 is unset: the range (a catalog row)",
            'water damage range 0,10 (Reach 0,0)': "Reach's 0,0 is unset: the plasma grenade's 0..10 kept (the CR's rule)",
            # projectile, list 4
            'danger radius 0 (source 2)': "the B6 close-range AI fix (Armed boot 4m, user): with 2.0 no wielder fired "
                                          "at a target inside it",
            # projectile, list 5
            "flags' 1 oriented along velocity (donor 6: + AI must use ballistic aiming)":
                "Reach's flags that exist in Halo 2; Reach's bolt is not ballistic, so no arc fix (B5 rule 1)",
            'material response 0 flags 0 (donor: only against units)': "cleared: Reach's bolt sticks to walls too (step 4a)",
            # projectile, list 3
            'attachments 4 (Reach 7)': "the plasma grenade clone's (light, trail, glow) + Reach's pl_projectile, recoloured",
            'flags 0': "the plasma grenade clone's first flags word",
            'collision radius 0.02 / acceleration range 1..20 / targeted leading fraction 1': "Reach's own (step 4)",
            'damage reporting type plasma grenade': "the donor's: Halo 2 has no plasma launcher kill type",
            'guided angular velocity 0 (tap bolt; Reach 45)': "the TAP bolt is unguided in Halo 2 (step 4a); the volley's "
                                                              "guided bolt carries the homing (40.5 Balanced / 45 Original)",
            # damage effect, list 2
            'aoe core radius 0.48 (ratio 0.833)': "Reach's own (Original); the ratio is the catalog's Balanced row",
        },
    },

    # step 11 -- `python ai_firing_profile.py --h2-port plasma_launcher`: Reach's ai\generic entry (m10) over the H2 FUEL
    # ROD's (the Concussion Rifle's donor; Halo 1's B6 carrier: a Covenant heavy the Grunts carry). Reach's bolt carries
    # NO 'AI must use ballistic aiming' (B5 rule 1 does not apply: no arc fields set). The AI only taps a charged pair
    # (the GL's: special fire none) -- single unguided bolts, as Reach's AI bolts are (AI guidance x0.0001)
    'firing_profile': {'from_game': 'Halo Reach', 'from_map': r'haloreach\maps\m10.map',
                       'from_weapon': PL + r'\plasma_launcher',
                       'donor_weapon': r'objects\weapons\support_high\flak_cannon\flak_cannon',
                       # ARMED BOOT 4 (user: 'they try to charge the weapon and fire nothing'): Reach's AI holds the
                       # trigger its burst duration (1.0-1.5 / 2.5-3.5 s, rate of fire 0) and Reach releases a bolt per
                       # charge step; Halo 2's charged pair is all-or-nothing at 3.0 s and a release before it fires
                       # NOTHING -> both patterns hold 3.2-3.6 s (past the charge, inside the 2.0 s discharge window):
                       # the 4-bolt guided volley, Reach's multi-bolt AI charge.
                       # ARMED BOOT 4b (user: 'about every second one misfires'): a volley = 4 x 0.4 heat = 1.6 > the
                       # 1.0 overheat; the vent (0.85 / s down to 0.1) takes 1.1-1.8 s, Reach's burst separation 0.25-0.75
                       # pressed again INSIDE it and the charge started late -> separation 2.0-2.5 s (past the vent) and
                       # the hold 3.4-4.0 s (0.4 s margin, still under the 5.0 s discharge).
                       # ARMED BOOT 4c (user: 'nothing fires now'; the first shot failed too): an AI RELEASE does not fire
                       # the charged volley at all (3.2-3.6: about half, 3.4-4.0: none). Halo 2's own AI charge weapons
                       # (Hunter cannon, gravity cannon, the Spartan Laser port) never release: charged time 0 + DISCHARGE
                       # fires by itself when full. The player's 2.0 s window kept -> the AI holds 5.3-5.7 s, past full
                       # (3.0) + the window (2.0): the DISCHARGE fires the volley.
                       # ARMED BOOT 4d (user: 'still misfires sometimes; the charge finishes visibly but no bolt comes out',
                       # standing still, first volleys too; the PLAYER's late release fires): the AI's press starts the
                       # charge late by an unmeasured amount and some releases still fell between full and the discharge
                       # -> the hold 6.5-7.0 s, >= 1.5 s past the 5.0 s discharge
                       # ARMED A/B option 2 (charged time 0.5: the discharge at 3.5 s) -> the hold 4.5-5.0 s (>= 1.0 past);
                       # boot 4f: still misfires. Option 3 (charged time 0, the Hunter's: the discharge at 3.0 s) ->
                       # the hold 4.0-4.5 s (the Hunter holds 1.75 s on its 1.0 s charge: 0.75 past)
                       'set': ['Burst Duration#0=4.0', 'Burst Duration Max#0=4.5',
                               'Burst Duration#1=4.0', 'Burst Duration Max#1=4.5',
                               'Burst Separation#0=2.0', 'Burst Separation Max#0=2.5',
                               'Burst Separation#1=2.0', 'Burst Separation Max#1=2.5',
                               # boot 4g (Hunter setup): better; the misfires left are mostly the FIRST charge (a timed
                               # burst whose clock runs while the AI is still turning onto its new target). Boot 4h:
                               # Halo 2's own charge-AI -- the Jackal's plasma pistol OVERCHARGE special fire (the
                               # trigger held until the weapon is charged, not for a timed burst), on every burst at a
                               # visible enemy (the Jackal: 'enemy out of sight', chance 0.2, delay 10); the timed hold
                               # above stays the fallback. Enums: mode 1 = overcharge, situation 1 = enemy visible
                               'Special-Fire Mode=1', 'Special-Fire Situation=1',
                               'Special-Fire Chance=1.0', 'Special-Fire Delay=0.0',
                               # boot 4h (user): they fire acceptably now; but a close enemy just STANDS (charging at
                               # point blank) instead of meleeing or backing off. Reach's minimum firing range 2.0 is
                               # inside the bolt's own 1.8 wu blast; Halo 2's explosives keep the AI off with it
                               # (rocket launcher 6, flak cannon 5, grenade launcher port 4) and an aggressive range
                               # at/above it (rocket 8-15, flak 5-10). Boot 4i: minimum 2 -> 5, aggressive 4-6.7 ->
                               # 6-8 (normal 8-10, timid 12-13.3 kept). Boot 4i (user): no change -- inside 5 wu they
                               # 'refuse to do anything until they die' (they move, never away). CAUSE: the Elite
                               # graph's 'missile' class has NO melee action (Elites melee in pistol / rifle / support /
                               # dual; no Elite carries the Rocket Launcher) -> h2_enemy_weapons ACTION_TEACH (the
                               # support set's melee). Boot 4j: the aggressive range back to the scaled 4-6.7, the
                               # minimum 3 (outside the 1.8 wu blast, a small gap to melee reach). Boot 4j (user): Elites
                               # melee now, rarely; close enemies still 'stumped'; the animation is fine. CAUSE: the
                               # melee consider range is 1.15 wu on Elites (chance 0.5, 4 s apart), 1.5 in ai\generic
                               # (Grunts / Jackals / Drones), 2.0 on Brutes -> between it and the minimum firing range
                               # an enemy may neither melee nor fire. Boot 4k: minimum 1.0 (the Concussion Rifle
                               # port's): no dead zone; up close they fire and may catch themselves in the blast
                               # boot 4m (user: self-kills beat not firing): 0.5, Halo 2's own for most weapons
                               'Minimum Firing Range=0.5'],
                       'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
    # BALANCED (step 4a, user 2026-11-29: reports/h2_plasma_launcher_4a.md, the PLASMA GRENADE ratio, its holes by the
    # ROCKET ratio, Reach's charge / heat / battery kept). The table (balance_port.py "Plasma Launcher" "Rocket Launcher"
    # "Halo Reach" "Halo 2": the plain RL ratio, the 4a alternative, metadata) has its rows all dropped (no port_tags);
    # every row is written here from the yardstick's `balanced`, `original` = the kit's (Reach's own). The weapon row
    # FIRST (weapon_ports.weap_path reads it). Melee: the shared smash_melee, no row. No reload (a battery)
    'catalog': {
        'table': 'balance_Plasma_Launcher_HaloReach_to_Halo2.json',
        'weapon_tag': PL + r'\plasma_launcher',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\smash_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': PL + r'\plasma_launcher', 'field': f, 'block': blk, 'value': v, 'card': card,
              'original': o, **({'nth': nth} if nth else {}), **({'index': idx} if blk == 'Barrels' else {}),
              'note': note}
             for f, blk, nth, idx, v, o, card, note in (
                ('Autoaim Range', None, 0, None, 22.5, 30.0, 'Autoaim', 'the RL ratio: 30 x 45 / 60'),
                ('Autoaim Angle', None, 0, None, 3.0, 3.0, 'Autoaim', 'the RL ratio x1 (5 / 5); kept for the homing (Halo 1: user)'),
                ('Magnetism Angle', None, 1, None, 6.0, 6.0, 'Autoaim', 'the RL ratio x1 (10 / 10)'),
                ('Magnetism Range', None, 1, None, 30.0, 30.0, 'Autoaim', 'the RL ratio x1 (25 / 25)'),
                ('Magnification Levels', None, 0, None, 1, 1, 'Zoom', "Reach's one level"),
                ('Magnification Range', None, 0, None, 3.0, 3.0, 'Zoom', 'the RL ratio x1 (1.8 / 1.8)'),
                ('Magnification Range Max', None, 0, None, 3.0, 3.0, 'Zoom', 'the RL ratio x1'),
                ('Fire Recovery Time', 'Barrels', 0, 0, 0.95, 0.95, 'Rate of Fire',
                 "the TAP: Reach's single-bolt cycle 0.75 s hold + 0.2 s, the RL ratio x1 (0.8 / 0.8)"),
                ('Fire Recovery Time', 'Barrels', 0, 1, 0.2, 0.2, 'Rate of Fire', "the VOLLEY's recovery, the RL ratio x1"),
                ('Rounds Per Second', 'Barrels', 0, 1, 4.75, 4.75, 'Rate of Fire', "the volley's spacing, the RL ratio x1"),
                ('Rounds Per Second Max', 'Barrels', 0, 1, 4.75, 4.75, 'Rate of Fire', "the volley's spacing"),
                ('Shots Per Fire', 'Barrels', 0, 1, 4, 4, 'Rate of Fire', 'the volley: 4 bolts (the charged pair, 4a)'),
                ('Shots Per Fire Max', 'Barrels', 0, 1, 4, 4, 'Rate of Fire', 'the volley: 4 bolts'),
                ('Heat Generated Per Round', 'Barrels', 0, 'all', 0.4, 0.4, 'Heat', "no yardstick heats: Reach's own"),
                ('Age Generated Per Round', 'Barrels', 0, 'all', 0.0833333, 0.0833333, 'Battery', "no yardstick ages: Reach's 12 bolts (the 13th stopped by a certain misfire from 0.9999, boot 1)"),
                ('Heat Loss Per Second', None, 0, None, 0.85, 0.85, 'Heat', "Reach's own"),
                ('Overheated Heat Loss Per Second', None, 0, None, 0.85, 0.85, 'Heat', "Reach's own"),
                ('Heat Recovery Threshold', None, 0, None, 0.1, 0.1, 'Heat', "Reach's own"),
                ('Error Angle', 'Barrels', 1, 'all', 0.3, 0.3, 'Accuracy', "the RL's 0 / 0 is degenerate: Reach's own"),
                ('Error Angle Max', 'Barrels', 1, 'all', 0.8, 0.8, 'Accuracy', "the RL's 0 / 0 is degenerate: Reach's own"))]
            + [{'class': 'proj', 'tag': PL + '\\projectiles\\' + pj, 'field': f, 'block': None, 'value': v, 'card': card,
                'original': o, 'note': note}
               for pj in ('plasma_launcher_bolt', 'plasma_launcher_bolt_guided')
               for f, v, o, card, note in (
                ('Initial Velocity', 11.0, 11.0, 'Projectile Velocity', 'the RL ratio x1 (8 / 8)'),
                ('Final Velocity', 8.75, 7.0, 'Projectile Velocity', 'the RL ratio: 7 x 20 / 16'),
                ('Air Gravity Scale', 0.111, 0.1, 'Projectile Gravity', 'the plasma grenade ratio: 0.1 x 1.0 / 0.9'),
                ('Water Gravity Scale', 0.667, 0.5, 'Projectile Gravity', 'the plasma grenade ratio: 0.5 x 1.0 / 0.75'),
                ('Maximum Range', 180.0, 180.0, 'Projectile Range', 'the RL ratio x1 (175 / 175)'),
                ('Air Damage Range Max', 180.0, 180.0, 'Projectile Range', 'the range (Reach 0 = unset)'),
                ('Arming Time', 1.071, 1.0, 'Fuse', 'the plasma grenade ratio: 1 x 1.5 / 1.4'),
                ('Timer', 0.417, 0.25, 'Fuse', 'the plasma grenade ratio: 0.25 x 1.5 / 0.9 (at rest = stuck)'),
                ('Timer Max', 3.947, 2.5, 'Fuse', 'the plasma grenade ratio: 2.5 x 1.5 / 0.95'))]
            + [{'class': 'proj', 'tag': PL + r'\projectiles\plasma_launcher_bolt_guided', 'field': f, 'block': None,
                'value': 40.5, 'card': 'Homing', 'original': 45.0,
                'note': "the volley's homing, the RL ratio: 45 x Halo 2's 45 / Reach's 50"}
               for f in ('Guided Angular Velocity Lower', 'Guided Angular Velocity Upper')]
            + [{'class': 'jpt!', 'tag': DM + '\\' + dm, 'field': f, 'block': None, 'value': v, 'card': card,
                'original': o, 'note': note}
               for dm, f, v, o, card, note in (
                ('plasma_launcher_explosion', 'Damage Lower Bound', 35.0, 17.5, 'Explosion Damage', 'the plasma grenade ratio: 17.5 x 50 / 25'),
                ('plasma_launcher_explosion', 'Damage Upper Bound', 84.0, 175.0, 'Explosion Damage', 'the plasma grenade ratio: 175 x 120 / 250'),
                ('plasma_launcher_explosion', 'Damage Upper Bound Max', 84.0, 175.0, 'Explosion Damage', 'the plasma grenade ratio'),
                ('plasma_launcher_explosion', 'Radius', 0.833, 0.6, 'Radius', 'the plasma grenade ratio: 0.6 x 0.75 / 0.54'),
                ('plasma_launcher_explosion', 'Radius Max', 1.5, 1.8, 'Radius', 'the plasma grenade ratio: 1.8 x 1.5 / 1.8'),
                ('plasma_launcher_explosion', 'Area Of Effect Core Radius', 0.833, 0.48, 'Radius', 'the plasma grenade ratio: 0.48 x 0.75 / 0.432'),
                ('plasma_launcher_explosion', 'Instantaneous Acceleration', 1.75, 1.75, 'Knockback', 'the plasma grenade ratio x1 (2 / 2)'),
                # THE STUCK BURST beside the free one (Halo 2 applies both): the victim's total by the grenade ratio --
                # Reach 300 x Halo 2's stuck 520 (400 + 120) / Reach's 350 = 445.7, less the free 84
                ('plasma_launcher_attached_explosion', 'Damage Lower Bound', 36.17, 12.5, 'Explosion Damage', 'the sibling rule: 361.7 x 12.5 / 125'),
                ('plasma_launcher_attached_explosion', 'Damage Upper Bound', 361.7, 125.0, 'Explosion Damage',
                 'the stuck victim: 300 x 520 / 350 - the free 84 (Original: Reach 300 - 175)'),
                ('plasma_launcher_attached_explosion', 'Damage Upper Bound Max', 361.7, 125.0, 'Explosion Damage', 'the stuck victim'),
                ('plasma_launcher_attached_explosion', 'Radius', 0.833, 0.6, 'Radius', "the free burst's ratio"),
                ('plasma_launcher_attached_explosion', 'Radius Max', 1.5, 1.8, 'Radius', "the free burst's ratio"),
                ('plasma_launcher_attached_explosion', 'Area Of Effect Core Radius', 0.833, 0.48, 'Radius', "the free burst's ratio"),
                ('plasma_launcher_impact', 'Damage Lower Bound', 0.0, 2.0, 'Impact Damage', "the grenade has no impact (a zero on one side)"),
                ('plasma_launcher_impact', 'Damage Upper Bound', 0.0, 2.0, 'Impact Damage', 'the grenade has no impact'),
                ('plasma_launcher_impact', 'Damage Upper Bound Max', 0.0, 2.0, 'Impact Damage', 'the grenade has no impact'))]),
        'fp_animations': r'objects\characters\*\fp\weapons\support_high\fp_plasma_launcher\fp_plasma_launcher',
        'reload_mult': None,
        'desc': ("Halo Reach's Plasma Launcher carried into Halo 2 with its own model, textures, sounds and its own "
                 "Reach first-person animations for both species: tap for a single sticky plasma bolt, or hold three "
                 "seconds and release for a homing volley of four. Bolts stick to whatever they hit and burst a moment "
                 "later. Balanced through Halo 2's Plasma Grenade, the Rocket Launcher for the rest."),
    },
    # port_sound_refs on the built Quarantine Zone test map (2026-12-01): every weapon / graph / firing sound OWN. Keeps:
    'sound_keeps': {FX + r'\pl_charging': "the port's own charge-loop lsnd (its tracks Reach's pl_charge / pl_charge_loop), "
                                          "listed BORROW only because it sits in the effects folder (the Grenade Launcher's case)"},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}

# BOOT LOG (CLASSIC; the full record: b6_plasma_launcher_progress.md in the shared notes)
#   boot 1 Outskirts ORIGINAL (2026-11-29/30, user): pickup icon / text, HUD, tap, hold + release, stuck bolt, look,
#     Marine trade good; the 13th bolt (0.0833333 x 12 < 1.0 in float32) -> the Laser's misfire 0.9999; the zoom mask
#     fitted to the user's Reach screenshot. Charge pips: Halo 2's HUD inputs carry no charge -> not reproducible.
#   boots 2-3 The Arbiter BALANCED (user): Arbiter FP, damage, battery, trades good; rings / pips take the reticle's
#     species shader, rings alpha 0.35, Reach's diagonal bar = the beam rifle's battery meter in the bar's shape.
#   boots 4-4m Outskirts BALANCED, Armed Elite / Grunt / Jackal / Brute / Drone (user):
#     * THE AI CHARGE: a timed hold never released the volley reliably (an AI release after full charge fires nothing;
#       timings 3.2 .. 7.0 s, charged time 2.0 / 0.5 / 0) -> Halo 2's own charge AI: special fire OVERCHARGE (mode 1,
#       situation 1 = enemy visible, chance 1, delay 0; the stock Jackal plasma pistol's path), charged time 0 (the
#       Hunter's: the volley fires when the charge completes, for the player too), the timed hold 4.0-4.5 s / 2.0-2.5 s
#       apart kept as the fallback. User: 'a lot better, they fire acceptably'.
#     * CLOSE RANGE: enemies stood still. Three causes: the Elite graph's missile class had no melee (h2_enemy_weapons
#       ACTION_TEACH: combat:melee <- support); a dead zone between the melee consider range (Elite 1.15, Brute 2.0,
#       generic 1.5) and the minimum firing range; the bolt's AI DANGER RADIUS (Reach's 2.0): the wielder holds fire
#       while its target is inside it. Danger radius 0 + minimum firing range 0.5 (user: 'enemies are expendable'):
#       'acceptable -- now they attack even in melee range and actually move'. Halo 2 has no per-weapon retreat.
#   boot 5 Quarantine Zone BALANCED, Armed Flood / Sentinel / Elite (user, 2026-12-01): 'Everything passes'.
# WORLD MODEL (user 2026-12-02): on the ground (boot 1) and held / fired in third person (every Armed boot) -- CONFIRMED.
# CLOSE-OUT (2026-12-01, DONE). Closing checks on the built Quarantine Zone test map: port_refs_audit 0 problems;
#   port_sound_refs every sound OWN (keep above); port_volume one own entry, headroom 3.13 dB; check 10 (the plasma
#   pistol's 2 FP flash systems on primary_trigger, recoloured; Reach's 4 are FP-only); port_glyphs --capture --game halo2
#   (U+E148, eight fonts byte for byte). 4b re-run: list 2 = Reach's own zeros (boarding time, damage ranges: Halo 2
#   fields with no Reach value, kept) and the core radius (catalog row); list 4 = the danger radius 0 (the AI fix).
#   5b: reports/h2_plasma_launcher_5b.txt (impact-only tool: the TTK is 4a's). Fire rule: rate set by hand, no k.
#   port_backup: F:\HaloPortBackups\2026-12-01_plasma-launcher-h2, and -h2-final after the 4b re-check and the other
#   explosives' close-range fix.
# Not rebuilt into the 13 levels (the batched rebuild is the user's go); residency entries are in all 13 kit resources.


# ------------------------------------------------------------------------------------------------- the recolour
# THE LOOK: the plasma pistol's flashes, charging glow and charge cue are Halo 2's GREEN; Reach's launcher is BLUE (its
# bolt's light volume 44 / 117 / 255 = hue 219). Halo 2 keeps an effect's colours in COLOUR FUNCTIONS (a `data` run:
# byte 0 the function type, byte 1 bit 0x20 = a colour function, two colours at +4 and +16 as B, G, R, A -- the Plasma
# Repeater's gauge measurement, the Concussion Rifle's --recolour): every green / cyan colour function of the port's own
# clones turns to Reach's blue keeping its saturation and brightness; each edit goes through h2_port_weapon's byte_edits
# (kept only if tool's export differs in exactly the bytes replaced). Plain colour fields (lights) are numbers rows.
REACH_BLUE_HUE = 219.0
RECOLOUR_TAGS = {FX + r'\plasma_launcher_fire.effect': REACH_BLUE_HUE,
                 FX + r'\plasma_launcher_volley_fire.effect': REACH_BLUE_HUE,
                 FX + r'\pl_charging_glow.effect': REACH_BLUE_HUE,
                 FX + r'\plasma_launcher_muzzle_flash.light': REACH_BLUE_HUE,
                 FX + r'\plasma_launcher_heat.light': REACH_BLUE_HUE,
                 FX + r'\pl_charge.light': REACH_BLUE_HUE,
                 FX + r'\pl_charge_fp.light': REACH_BLUE_HUE,
                 FX + r'\pl_charge_flare.lens_flare': REACH_BLUE_HUE,
                 FX + r'\pl_charge_flare_fp.lens_flare': REACH_BLUE_HUE,
                 FX + r'\plasma_launcher_muzzle.lens_flare': REACH_BLUE_HUE,
                 FX + r'\plasma_launcher_misfire.effect': REACH_BLUE_HUE}


def _hue(b, g, r, hue):
    """a green / cyan colour (hue 60..200 deg) -> `hue` with its saturation and value; else None"""
    import colorsys
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    if s < 0.08 or not (60.0 / 360 <= h <= 200.0 / 360):
        return None
    r2, g2, b2 = colorsys.hsv_to_rgb(hue / 360, s, v)
    return int(round(b2 * 255)), int(round(g2 * 255)), int(round(r2 * 255))


def recolour_rows():
    """[(tag, old hex, new hex)] for every green colour function in RECOLOUR_TAGS, read from tool's export."""
    import re
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import ttk_common as tc
    rows = []
    for tag, hue in RECOLOUR_TAGS.items():
        v = tc.flatten('H2EK', tag)
        runs = {}
        for k, (_t, x) in v.items():
            m = re.match(r"(.*)/data/\[(\d+)\]/value('*)$", k)
            if m:
                runs.setdefault((m.group(1), m.group(3)), []).append(int(x) & 255)
        seen = set()
        raw = open(_os.path.join(H2EK, 'tags', tag), 'rb').read()
        for (_own, _p), b in runs.items():
            if len(b) < 20 or not (b[1] & 0x20):
                continue
            new = bytearray(b)
            hit = False
            for at in (4, 16):
                c = _hue(b[at], b[at + 1], b[at + 2], hue)
                if c:
                    new[at:at + 3] = bytes(c)
                    hit = True
            old_hex, new_hex = bytes(b).hex(), bytes(new).hex()
            # a run tool's export pads: stored 20 bytes long, exported 28 -- match the stored length (the CR's)
            if hit and bytes(b) not in raw and bytes(b[:20]) in raw:
                old_hex, new_hex = bytes(b[:20]).hex(), bytes(new[:20]).hex()
            if hit and old_hex not in seen:
                seen.add(old_hex)
                rows.append((tag, old_hex, new_hex))
    return rows


def recolour():
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_port_weapon
    rows = recolour_rows()
    for tag, old, new in rows:
        print('   %-40s %s -> %s' % (_os.path.basename(tag), old[8:14] + '/' + old[32:38], new[8:14] + '/' + new[32:38]))
    h2_port_weapon.byte_edits({'byte_edits': rows})


if __name__ == '__main__':
    import sys as _sys
    if '--recolour' in _sys.argv:
        recolour()
    elif '--recolour-dry' in _sys.argv:
        for _row in recolour_rows():
            print(_row)
