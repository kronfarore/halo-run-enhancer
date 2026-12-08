r"""Focus Rifle into Halo 2 (H2_PORT_PLAN.md wave B (Reach), #B7, "Step 8", alone) -- DONE (2026-12-02 .. 12-03).

The port: Reach's model, textures, Spartan + Elite FP animations and sounds on a clone of Halo 2's SENTINEL BEAM (the
pickable sentinel_aggressor_beam: spew 30/s, an instant beam, heat + battery, no magazine), with the Beam Rifle's two
zoom levels and HUD added. Halo 2 draws that beam as a LIQUID (tdtl) object widget -- an arc from its attachment
marker (primary_trigger: lifted 0.03 on the FP model, boots 12-15) to the projectile, held while firing -- not a
contrail a round (Halo 1's recipe). The COVENANT CARBINE's graph-less `.model` and hull (the Concussion Rifle's / Plasma
Launcher's). Yardstick the Plasma Rifle (step 4a, user
2026-12-02): reports/h2_focus_rifle_4a.md.
"""

import os as _os

RF = r'objects\weapons\rifle\focus_rifle'                 # the source's folder (HREK) AND the port's (H2EK)
SBW = r'objects\characters\sentinel_aggressor\weapons\beam'   # the weapon donor (H2EK)
SBG = r'objects\weapons\support_low\sentinel_gun'         # its models
SBFX = r'effects\objects\weapons\support_low\sentinel_gun'
FX = r'effects\objects\weapons\rifle\focus_rifle'          # the reserved effects folder
CC = r'objects\weapons\rifle\covenant_carbine'             # its .model: a Covenant weapon model with NO world graph
PRW = r'objects\weapons\rifle\plasma_rifle'                # the shader seeds (Covenant: the Repeater's / CR's / PL's)
BRW = r'objects\weapons\rifle\battle_rifle'                # the lens shader (the DMR's glass)
PCI = r'objects\weapons\fixed\plasma_cannon'               # plasma_illum: the indicator template
R = 'reach:'                                               # an HREK path (reach_tags)
RM = R + RF + r'\focus_rifle.render_model'
WP = RF + r'\focus_rifle.weapon'
PJ = RF + r'\projectiles\focus_rifle_beam.projectile'
DM = RF + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
SND = r'sound\weapons\focus_rifle_port' + '\\'             # the port's own sound tags (step 10)
RS = r'data\sound\weapons'                                 # source folders in MCC's haloreach sfx.fsb (.info)
NEW_HUD = r'ui\hud\bitmaps\new_hud'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
FO_JMS = H2EK + r'\data' + '\\' + RF + r'\render\focus_rifle.jms'   # the mesh the HUD art is drawn from
FO_GLOW = ('fo_display', 'fo_indicator', 'fo_plasma', 'fo_glass')   # left out of the drawings
HOLO = r'objects\weapons\support_high\plasma_launcher\bitmaps\plasma_launcher_holo.bitmap'   # Reach's display atlas
PHANTOM = r'objects\vehicles\covenant\phantom\bitmaps\phantom_illum.bitmap'                 # the plasma strip's mask
# Reach's weapon nodes -> Halo 2's (b_ dropped; the root is Halo 2's `gun`)
NODES = dict([('b_gun', 'gun')] + [(n, n[2:]) for n in (
    'b_outercharge_right', 'b_upper_armjoint01', 'b_barrel_top', 'b_innercharge_cylinder', 'b_outercharge_left',
    'b_barrel_bottom', 'b_lower_armjoint01', 'b_upper_armjoint02', 'b_lower_armjoint02', 'b_barrel_bottom01',
    'b_barrel_top01', 'b_lower_armjoint03', 'b_upper_armjoint03')])
NODES_JMS = dict((k, 'frame ' + v) for k, v in NODES.items())
FOB = RF + r'\bitmaps' + '\\'
PR_MAPS = {PRW + r'\bitmaps\plasma_rifle_bump_active_camo': FOB + 'focus_rifle_bump',
           PRW + r'\bitmaps\plasma_rifle_bump': FOB + 'focus_rifle_bump',
           PRW + r'\bitmaps\plasma_rifle': FOB + 'focus_rifle'}
# Reach's colours (Halo 1's B7 reading, reach_function_data): the display meter OFF (0, 69, 200) blue / ON (255, 134, 22)
# orange (a HEAT meter: the user's Reach screenshots, idle blue, overheated orange); the indicator self-illum (17, 134,
# 247); the plasma strip through soft_plasma_blue, peak (67, 69, 216)
INDICATOR = (17 / 255.0, 134 / 255.0, 247 / 255.0)
PLASMA = (67 / 255.0, 69 / 255.0, 216 / 255.0)
# the PR gauge's functions (h2 `data` blocks, the Plasma Repeater's) and the port's display: meter_on_color by heat,
# slot 0 (cold) and slot 3 (hot) in BGRA -- Bungie's green -> red becomes Reach's blue -> orange
PR_ON_COLOR = '0220030000ff000000000000000000000000ff00000000000000803f000000000000803f'
FO_ON_COLOR = '02200300c845000000000000000000001686ff00000000000000803f000000000000803f'
PR_METER_VALUE = '02000000000000000000803f0000000000000000000000000000803f000000000000803f'
FO_DISPLAY_VALUE = '020000000000803f0000803f0000000000000000000000000000803f000000000000803f'

PORT = {
    'order': 12,
    'wave': 'B7',
    'name': 'Focus Rifle',
    'source': 'Halo Reach',
    'status': 'done',
    'source_tag': 'objects\\weapons\\rifle\\focus_rifle\\focus_rifle',
    'reservations': {
        'message_prefix': 'fo2',
        'glyph': 0xE149,
        'weapon_dir': 'objects\\weapons\\rifle\\focus_rifle',
        'effects_dir': 'effects\\objects\\weapons\\rifle\\focus_rifle',
        'fp_graph': 'weapons\\rifle\\fp_focus_rifle\\fp_focus_rifle',
        'hud': 'ui\\hud\\focus_rifle',
        'hud_bitmap_prefix': 'focus_rifle_',
        'sound_dir': 'sound\\weapons\\focus_rifle_port',
    },
    # PROPOSED (h2_phase0/h2_phase0_yardsticks.md): same block shape as the port (magazines,
    # barrels) -- the expensive byte edit is a block insert; fields are cheap
    'donor': {'weapon': 'objects\\characters\\sentinel_aggressor\\weapons\\beam\\sentinel_aggressor_beam', 'message_prefix': 'sen_b',
              'why': "spew 30/s instant beam, heat + battery, 0 mags, beam HUD; add the beam rifle's 2 zoom levels. Alt: beam_rifle (be)"},
    'yardstick': {
        # step 4a, user 2026-12-02: reports/h2_focus_rifle_4a.md (h2_fo_ttk_4a.py; balance_port.py "Focus Rifle"
        # "Plasma Rifle" "Halo Reach" "Halo 2")
        'pick': 'Plasma Rifle',
        'reason': ("user 2026-12-02: the Plasma Rifle (Halo 1's pick) -- Halo 2's Plasma Rifle carries Reach's Plasma Rifle "
                   "tag numbers (B3), so the ratio is x1 on every damage, rate, heat, battery and range row: Balanced = "
                   "Reach's own (3 a round plasma_fast x 30/s = 90 dps, heat 0.025 with losses 0.35 / 0.23, recovery 0.1, "
                   "overheat 1.0, battery 0.0016125 = 620 rounds, range 120, zoom 3.5 / 9.5 kept: the PR has none) but "
                   "autoaim angle 2 x1.2 = 2.4. Under Halo 2's reset fire rule 30/s fires 30/s and heat drains every tick: "
                   "the overheat on round 75 at 2.47 s (Reach ~2.5 s), x0.93 / x1.07 rounds 86 / 66, vent 3.9 s; Halo 2 "
                   "has both losses as fields (Halo 1 had to use their mean). Halo 2's Sentinel Beam (the mechanism "
                   "twin, a peer) overheats on the same second (round 76, 2.5 s) at 2 a round / 333-round battery / range "
                   "30 / no zoom; the chain through Halo 4's Sentinel Beam is degenerate (0.63 s overheat). MATERIALS "
                   "(user): plasma_fast alone (Reach's group by name, no anti_flood). Legendary: Elite 50 / 1.63 s, Brute "
                   "84 / 6.73 s, Grunt 14 / 0.43 s, Jackal 20 / 0.63 s. MEASURE the rate on boot 1 (age rate-of-fire "
                   "penalty 0 kept: Halo 1's Sentinel Beam fired 15/s on its 0.2)"),
        'candidates': {
            'provisional': 'Plasma Rifle',
            'alternatives': ["Sentinel Beam via Halo 4 (Focus Rifle:Halo Reach>Halo 4, Sentinel Beam:Halo 4>Halo 2; H4's beam is AI-only)", 'Sniper Rifle', 'Plasma Pistol'],
            'direct': 'none',
            'peers': ['Sentinel Beam', 'Beam Rifle', 'Sniper Rifle'],
            'why': "continuous instant beam 30/s, heat 0.025/round + battery, 2 zooms 3.5-9.5 (= H2 Beam Rifle's range) (H1 pick Plasma Rifle). H2's pickable Sentinel Beam is the same mechanism but Reach has none",
            'lacks': "Reach's beam_system look (Halo 2 draws its own liquid arc, recoloured); the display filling tile by tile (one colour by heat)",
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `reach:` paths (the DMR's route): Reach's ONE render model is world
    # AND first person; 14 nodes (b_gun; the charge cylinder + two outer charges, barrel top / bottom (+01), the arm
    # joints 01-03), 1 mesh, 8 materials. Markers: primary_trigger (the bore: the firing effect, the beam's liquid arc
    # and the overheat sound all hang on it in the Sentinel Beam); fx_vent x2 -> `vent` (the overheat steam: Reach's
    # overheated effect sits on them); the grip (right_hand, the origin) -> `flashlight` (Halo 2's FP light: the
    # Arbiter-flashlight rule); left_hand_spartan -> `left_hand_mc`. Dropped: weapon_stow_anchor, fx_wheel_gas, reticle,
    # the *_fp / marine / jackal hand markers (no Halo 2 user)
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': RF,
        'world': 'focus_rifle', 'fp': 'fp_focus_rifle',
        'materials': {'focus_rifle_metal': 'fo_metal', 'focus_rifle_shell': 'fo_shell', 'focus_rifle_rubber': 'fo_rubber',
                      'focus_rifle_display': 'fo_display', 'focus_rifle_display2': 'fo_display',
                      'focus_rifle_indicator': 'fo_indicator', 'focus_rifle_illum_plasma': 'fo_plasma',
                      'focus_rifle_scope_alpha': 'fo_glass'},
        'world_permutation': 'default', 'world_region': 'default',   # the Carbine .model / render model's names
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger', 'fx_vent': 'vent', 'right_hand': 'flashlight',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite', 'left_hand_spartan': 'left_hand_mc'},
        'muzzle_drop': 0.0,
        # BOOT 12 (pokes, user): the liquid arc drew 'a bit below' the muzzle although the FP model's primary_trigger is
        # posed dead centre on the barrel front; that marker +0.03 = 'the exact position', but the muzzle light on it moved
        # too -> boot 13 gave the arcs their own marker `beam_start` (FP +0.03) -- BOOT 14 (Armed Sentinels, The Arbiter +
        # Quarantine Zone): every Sentinel's beam INVISIBLE. A Sentinel 'doesn't show readied weapon' and holds it on its
        # own primary_trigger: a hidden weapon's arc is looked up on the Sentinel's body, which has no beam_start (boot 9's
        # Sentinels, on primary_trigger, drew it). So: the arcs keep primary_trigger, lifted 0.03 in first person only;
        # the firing effect moves to `muzzle_flash`, a copy at the unmoved tip (both models)
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        'marker_offsets': {'primary_trigger': ((0.0, 0.0, 0.0), (0.0, 0.0, 0.03))},
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's (the AR's)
        'render': ['focus_rifle', r'focus_rifle\fp_focus_rifle'],
        'fine_weld': True,                    # the DMR's boot 1: tool's 1/512 weld drops small triangles
    },

    # step 2 -- kind 'h3' with `reach:` bitmaps, 1024 -> 512 (the DMR's). Reach's metal / shell / rubber sample ONE diffuse
    # + one normal map (detail maps dropped) on Halo 2's Covenant plasma rifle main / dull (the Repeater's). THE DISPLAY
    # (Reach: a meter, illum plasma_pistol_display + meter plasma_launcher_holo; Halo 1's user: 'a heat tracking meter as
    # well', idle blue, overheated orange) = the Repeater's DISPLAY recipe: the Plasma Rifle's heat gauge held fully lit,
    # its on-colour a transition by heat recoloured blue -> orange, the shape the holo's RED channel (B3 rule 3: a Reach
    # meter's red is the shape). THE INDICATOR (a halogram of the holo) and THE PLASMA STRIP (soft_plasma_blue through
    # phantom_illum): lit static shapes in Reach's colours on the indicator template (plasma_illum, additive). The scope
    # GLASS (Reach: black, 'calculate Z camera') = the BR's lens over black (the DMR's glass rule)
    'textures': {
        'kind': 'h3',
        'rel': RF + r'\bitmaps',
        'shaders_dir': RF + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(R + FOB + 'focus_rifle_diffuse.bitmap', 'focus_rifle', PRW + r'\bitmaps\plasma_rifle', 'color', (512, 512)),
                    (R + FOB + 'focus_rifle_normal.bitmap', 'focus_rifle_bump', PRW + r'\bitmaps\plasma_rifle_bump', 'bump', (512, 512)),
                    # the display's meter map: alpha 0 everywhere (a ramp clipped below its window) -- lit at value 1
                    (None, 'focus_rifle_display_meter', PRW + r'\bitmaps\plasma_rifle_heat_gauge',
                     ('gradient', 'u', False, (2.0, 3.0), 'alpha'), (16, 16)),
                    # the display's shape: the holo's red channel
                    (R + HOLO, 'focus_rifle_display_alpha', PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha',
                     ('alpha_from', R + HOLO, 0), None),
                    (R + HOLO, 'focus_rifle_indicator', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', (0.5 * INDICATOR[0], 0.5 * INDICATOR[1], 0.5 * INDICATOR[2]), 0), None),
                    (R + PHANTOM, 'focus_rifle_plasma', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', (0.6 * PLASMA[0], 0.6 * PLASMA[1], 0.6 * PLASMA[2]), 0), None)],
        'shaders': [
            ('fo_metal', PRW + r'\shaders\plasma_rifle_main', PR_MAPS),
            ('fo_shell', PRW + r'\shaders\plasma_rifle_main', PR_MAPS),
            ('fo_rubber', PRW + r'\shaders\plasma_rifle_dull', PR_MAPS),
            # the alpha FIRST (the Flamethrower's: a repoint refuses two records of one length)
            ('fo_display', PRW + r'\shaders\plasma_rifle_gauge',
             {PRW + r'\bitmaps\plasma_rifle_heat_gauge_alpha': FOB + 'focus_rifle_display_alpha',
              PRW + r'\bitmaps\plasma_rifle_heat_gauge': FOB + 'focus_rifle_display_meter'}),
            ('fo_indicator', PCI + r'\shaders\plasma_illum', {PCI + r'\bitmaps\plasma_cannon': FOB + 'focus_rifle_indicator'}),
            ('fo_plasma', PCI + r'\shaders\plasma_illum', {PCI + r'\bitmaps\plasma_cannon': FOB + 'focus_rifle_plasma'}),
            ('fo_glass', BRW + r'\shaders\battle_rifle_lens',
             {BRW + r'\bitmaps\battle_rifle': r'shaders\default_bitmaps\bitmaps\color_black',
              BRW + r'\bitmaps\battle_rifle_bump': r'shaders\default_bitmaps\bitmaps\default_vector'}),
        ],
        'report_rows': [(FOB + 'focus_rifle_bump', 'the port'), (PRW + r'\bitmaps\plasma_rifle_bump', 'Bungie Plasma Rifle')],
    },

    # step 3 -- h2_port_weapon.py: the SENTINEL BEAM's weapon (spew 30/s, instant beam, heat + battery, the hum on the
    # firing, the overheat loop, its FP firing loop) with the Carbine's graph-less Covenant .model (the CR's / PL's).
    # THE BEAM = its object WIDGET, a LIQUID (tdtl) arc 'weapon to projectile' from primary_trigger, and the projectile's
    # own tdtl -- both cloned; the beam's impact material effects (drop sounds, sent_laser_impact, sentinel_gun_impact)
    # cloned twice: the weapon's drops, the beam's / liquid's hits. The HUD = the BEAM RIFLE's (battery text, heat meter,
    # the zoomed meters, the scope widget: the Laser's / PL's) -- the Sentinel Beam's has no scope for Reach's 2 levels
    'weapon': {
        'weapon': WP,
        'clones': [(SBW + r'\sentinel_aggressor_beam.weapon', WP),
                   (CC + r'\covenant_carbine.model', RF + r'\focus_rifle.model'),
                   (SBW + r'\sentinel_aggressor_beam.projectile', PJ),
                   (SBW + r'\damage_effects\sentinel_aggressor_beam.damage_effect', DM + r'\focus_rifle_beam.damage_effect'),
                   (SBW + r'\damage_effects\sentinel_beam_firing.damage_effect', DM + r'\focus_rifle_firing.damage_effect'),
                   (SBFX + r'\sentinel_gun_firing.effect', FX + r'\focus_rifle_firing.effect'),
                   (SBFX + r'\sentinel_gun_overheat.effect', FX + r'\focus_rifle_overheat.effect'),
                   (SBFX + r'\sentinel_gun_impact.effect', FX + r'\focus_rifle_impact.effect'),
                   (SBFX + r'\sentinel_beam.liquid', FX + r'\focus_rifle_beam.liquid'),
                   (SBFX + r'\sentinel_beam_projectile.liquid', FX + r'\focus_rifle_beam_projectile.liquid'),
                   # BOOT 1 (user): 'a solid start, would need the second blue/violet layer Reach draws' -- a second
                   # liquid arc (the same arc, both cores violet and wider), the weapon's second widget (append_widgets)
                   (SBFX + r'\sentinel_beam.liquid', FX + r'\focus_rifle_haze.liquid'),
                   (MAT + r'\sentinel_beam.material_effects', FX + r'\focus_rifle.material_effects'),
                   (MAT + r'\sentinel_beam.material_effects', FX + r'\focus_rifle_beam.material_effects'),
                   (r'ui\hud\beam_rifle.new_hud_definition', r'ui\hud\focus_rifle.new_hud_definition'),
                   # the two looping attachments (the firing hum scaled by audio_firing, the overheat loop): own copies,
                   # their tracks Reach's sounds in step 10 (the PL's charging loop)
                   (r'sound\characters\sentinel\sentinel_gun\sentinel_gun.sound_looping', FX + r'\fo_firing.sound_looping'),
                   (r'sound\characters\sentinel\sentinel_beam_overheat\sentinel_beam_overheat.sound_looping',
                    FX + r'\fo_overheat.sound_looping')],
        # THE 3P LABEL: the Sentinel Beam's support / ds -> the BEAM RIFLE's rifle / csr (the Covenant sniper's two-handed
        # long-rifle hold; Chief, Dervish and Elite graphs carry it -- the Beam Rifle is theirs; Armed teaches the rest)
        'string_ids': {'support': 'rifle', 'ds': 'csr'},
        'string_ids_done': ('weapon name', 'csr'),
        # 4a (user): plasma_fast alone -- the Sentinel Beam's specific `anti_flood` (Flood flesh x6) cleared to none
        # (Reach's beam has no specific group; Halo 2's Plasma Rifle has none either). The overheat steam onto Reach's
        # two vents (its overheated effect sits on fx_vent; the Sentinel Beam's on primary_trigger)
        # THE VIOLET HAZE (boot 1): Halo 1's B7 settled Reach's look with the user (boot 12): a white-orange centre and
        # blue-violet bands outside it, (70, 40, 255) -> (110, 80, 255). Halo 2's liquid core = thickness (a constant,
        # wu) + colour (function type 0x0a, first colour B G R 0): the beam's cores are 0.08 dark orange (84, 38, 7)
        # and 0.02 white. The haze's: 0.18 (40, 25, 140) outside, 0.11 (72, 48, 204) inside -- additive, over the
        # beam's orange edge and white centre
        'append_widgets': [(WP, 'tdtl', FX + r'\focus_rifle_haze', 'tdtl')],
        # BOOT 2 (user): 'the layers are looking good, let's make it a bit thinner' -- every core x0.75: the beam's
        # 0.08 / 0.02 -> 0.06 / 0.015, the haze's 0.18 / 0.11 -> 0.135 / 0.085 (0.085, not 0.08: the haze's core 1 must
        # not land on core 0's old value, or a re-run would edit it again)
        'byte_edits': [
            (FX + r'\focus_rifle_beam.liquid', '010004040ad7a33d0ad7a33d', '010004048fc2753d8fc2753d'),   # core 0: 0.08 -> 0.06
            (FX + r'\focus_rifle_beam.liquid', '010004040ad7a33c0ad7a33c', '010004048fc2753c8fc2753c'),   # core 1: 0.02 -> 0.015
            (FX + r'\focus_rifle_haze.liquid', '010004040ad7a33d0ad7a33d', '01000404713d0a3e713d0a3e'),   # core 0: 0.08 -> 0.135
            (FX + r'\focus_rifle_haze.liquid', '010004040ad7a33c0ad7a33c', '010004047b14ae3d7b14ae3d'),   # core 1: 0.02 -> 0.085
            (FX + r'\focus_rifle_haze.liquid', '0a20040407265400', '0a2004048c192800'),                   # core 0: (40, 25, 140)
            (FX + r'\focus_rifle_haze.liquid', '0a200404ffffff00', '0a200404cc304800'),                   # core 1: (72, 48, 204)
        ],
        'string_id_renames': [(DM + r'\focus_rifle_beam.damage_effect', {'anti_flood': ''}),
                              (FX + r'\focus_rifle_overheat.effect', {'primary_trigger': 'vent'}),
                              # BOOT 14 (Sentinels drew no beam from `beam_start`, boot 13's arc marker): the arcs back
                              # on primary_trigger (a fresh clone's; these two rows undo boot 13 in the kit), the FP
                              # model's primary_trigger lifted 0.03 (geometry marker_offsets); the FIRING EFFECT moves
                              # to `muzzle_flash` at the unmoved tip (boot 12: 'the muzzle light moved with it')
                              (FX + r'\focus_rifle_beam.liquid', {'beam_start': 'primary_trigger'}),
                              (FX + r'\focus_rifle_haze.liquid', {'beam_start': 'primary_trigger'}),
                              (FX + r'\focus_rifle_firing.effect', {'primary_trigger': 'muzzle_flash'})],
        'wiring': [
            (WP, 'hlmt', SBG + r'\sentinel_gun', RF + r'\focus_rifle', 'world model', {'nth': 0}),
            (RF + r'\focus_rifle.model', 'mode', CC + r'\covenant_carbine', RF + r'\focus_rifle', 'the world render model', {'nth': 0}),
            # the hull (step 5 wires it too; here so a `--force` re-clone of the .model keeps it -- boot 1's build log:
            # 'collision model node counts don't match' after the re-clone put the Carbine's hull back)
            (RF + r'\focus_rifle.model', 'coll', CC + r'\covenant_carbine', RF + r'\focus_rifle', 'the hull (step 5)'),
            (WP, 'mode', SBG + r'\fp_sentinel_gun\fp_sentinel_gun', RF + r'\fp_focus_rifle\fp_focus_rifle', 'first person models, both species (one model)', {'every': True}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\support_low\fp_sentinel_beam\fp_sentinel_beam',
             r'objects\characters\masterchief\fp\weapons\rifle\fp_focus_rifle\fp_focus_rifle', "Master Chief FP graph: Reach's own animations"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\support_low\fp_sentinel_beam\fp_sentinel_beam',
             r'objects\characters\dervish\fp\weapons\rifle\fp_focus_rifle\fp_focus_rifle', "Dervish FP graph: Reach's Elite animations"),
            (WP, 'foot', MAT + r'\sentinel_beam', FX + r'\focus_rifle', 'material effects (the weapon: drops)'),
            (WP, 'tdtl', SBFX + r'\sentinel_beam', FX + r'\focus_rifle_beam', 'THE BEAM: the liquid arc widget (weapon to projectile)'),
            (WP, 'effe', SBFX + r'\sentinel_gun_overheat', FX + r'\focus_rifle_overheat', 'the overheat (the vent steam)'),
            (WP, 'nhdt', r'ui\hud\sentinel_beam', r'ui\hud\focus_rifle', 'its own HUD (step 7: the Beam Rifle clone)'),
            # Reach's strike_melee = Halo 2's strike_melee (4a: the Plasma Rifle's), both versions
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee', r'objects\weapons\damage_effects\strike_melee', "the melee (the Plasma Rifle's, 4a)"),
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee_response', r'objects\weapons\damage_effects\strike_melee_response', "the melee response"),
            (WP, 'proj', SBW + r'\sentinel_aggressor_beam', PJ[:-len('.projectile')], 'the beam'),
            (WP, 'effe', SBFX + r'\sentinel_gun_firing', FX + r'\focus_rifle_firing', 'firing effect'),
            (WP, 'jpt!', SBW + r'\damage_effects\sentinel_beam_firing', DM + r'\focus_rifle_firing', 'firing damage (the rumble)'),
            (PJ, 'foot', MAT + r'\sentinel_beam', FX + r'\focus_rifle_beam', 'the beam hits (material effects)'),
            (PJ, 'tdtl', SBFX + r'\sentinel_beam_projectile', FX + r'\focus_rifle_beam_projectile', "the projectile's liquid end"),
            (PJ, 'jpt!', SBW + r'\damage_effects\sentinel_aggressor_beam', DM + r'\focus_rifle_beam', 'impact damage'),
            (FX + r'\focus_rifle_beam.liquid', 'foot', MAT + r'\sentinel_beam', FX + r'\focus_rifle_beam', "the arc's material effects"),
            (FX + r'\focus_rifle_haze.liquid', 'foot', MAT + r'\sentinel_beam', FX + r'\focus_rifle_beam', "the haze arc's material effects"),
            (FX + r'\focus_rifle_beam.material_effects', 'effe', SBFX + r'\sentinel_gun_impact', FX + r'\focus_rifle_impact', 'the hit effect'),
            (WP, 'lsnd', r'sound\characters\sentinel\sentinel_gun\sentinel_gun', FX + r'\fo_firing', "the firing loop (Reach's, step 10)"),
            (WP, 'lsnd', r'sound\characters\sentinel\sentinel_beam_overheat\sentinel_beam_overheat', FX + r'\fo_overheat',
             "the overheat loop (Reach's, step 10)"),
            (FX + r'\fo_firing.sound_looping', 'lsnd', r'sound_remastered\characters\sentinel\sentinel_gun\sentinel_gun',
             FX + r'\fo_firing', "its remastered twin: itself (no Sentinel sound left, the PL's)"),
            (FX + r'\fo_overheat.sound_looping', 'lsnd', r'sound_remastered\characters\sentinel\sentinel_beam_overheat\sentinel_beam_overheat',
             FX + r'\fo_overheat', 'its remastered twin: itself'),
            # the Sentinel Beam has no zoom / pickup sounds: filled with the Beam Rifle's / sniper's (Reach's FR names the
            # same three: beam_rifle_zoom_in / _out, sniper_ammo), repointed to the port's own in step 10
            # each record PLACED from `ai scariness` (4.0; the Laser's record_from: the clone holds dozens of empty
            # references, and trying 400 spots for each took hours): power-on / off time +4 / +8, their effects +12 /
            # +28, the four age floats +44..+56, pickup sound +60, zoom-in +76, zoom-out +92
            # (a fill names its FINAL path, so a re-run reads 'already filled': boot 1's rebuild found a fill of the Beam
            # Rifle's sound, repointed by step 10 afterwards, was not idempotent)
            (WP, 'snd!', '', SND + 'fo_zoom_in', "the zoom-in sound (Reach's beam_rifle_zoom_in, step 10)",
             {'field': 'zoom-in sound', 'record_from': ('ai scariness', '', 0, 76)}),
            (WP, 'snd!', '', SND + 'fo_zoom_out', "the zoom-out sound (Reach's, step 10)",
             {'field': 'zoom-out sound', 'record_from': ('ai scariness', '', 0, 92)}),
            (WP, 'snd!', '', SND + 'fo_pickup', "the pickup sound (Reach's sniper_ammo, step 10)",
             {'field': 'pickup sound', 'record_from': ('ai scariness', '', 0, 60)}),
        ],
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response)', "Halo 2's own (4a: the Plasma Rifle's), shared by every weapon"),
                   (r'effects\generic\flares\flare_large', "the firing effect's two muzzle flares (Bungie's particles)"),
                   (r'effects\generic\smoke\*, effects\particle_physics\*', "the overheat / impact particles (Bungie's)")],
    },

    # step 4 -- h2_port_numbers.py: REACH's OWN values (DEFAULT = Original, boot 1; 4a: the Plasma Rifle ratio is x1, so
    # Balanced differs only in autoaim angle 2.4 -- the catalog's). HREK rifle\focus_rifle\focus_rifle: spew 30/s, heat
    # 0.025 a round, loss 0.35 / overheated 0.23, overheat at 1.0, back at 0.1; battery 0.0016125 a round (620); age
    # rate-of-fire penalty 0 (the Sentinel Beam's too: kept, Halo 1's 15/s lesson); error 0; zoom 2 levels 3.5 / 9.5;
    # autoaim 2 / 10, magnetism 4 / 10. THE BEAM: instant, 4000 wu/s (the Laser's kept value: an instant projectile
    # crosses its range in one tick either way), range 120 (air 0..120, water 0..20); 3 a round plasma_fast, camo 0.1,
    # instantaneous acceleration 0.1
    'numbers': {
        'numbers': [
            (WP, 'heat generated per round', 'barrels', 0, 0, 0.025),
            (WP, 'heat loss per second', '', 0, 0, 0.35),
            (WP, 'overheated heat loss per second', '', 0, 0, 0.23),
            (WP, 'overheated threshold', '', 0, 0, 1.0),
            (WP, 'heat recovery threshold', '', 0, 0, 0.1),
            (WP, 'age generated per round', 'barrels', 0, 0, 0.0016125),
            (WP, 'rounds per second', 'barrels', 0, 0, [30.0, 30.0]),
            (WP, 'autoaim angle', '', 0, 0, 2.0),
            (WP, 'autoaim range', '', 0, 0, 10.0),
            (WP, 'magnetism angle', '', 0, 1, 4.0),
            (WP, 'magnetism range', '', 0, 1, 10.0),
            # zoom: two levels 3.5 / 9.5 (the Sentinel Beam has none; the fields read zero -> placed from autoaim angle,
            # the Plasma Launcher's offsets: every Halo 2 weapon has the same struct)
            (WP, 'magnification levels', '', 0, 0, 2, {'anchor': ('autoaim angle', -10)}),
            (WP, 'magnification range', '', 0, 0, [3.5, 9.5], {'anchor': ('autoaim angle', -8)}),
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # BOOT 1 (user): 'the laser doesn't start at the muzzle, a bit below it' -- the barrel's first-person offset
            # was the Sentinel Beam's (0.45, -0.145, -0.11: an AI weapon's, never seen). The beam starts at camera + this
            # (the H2 Spartan Laser's boot 2; H4's Focus Rifle): primary_trigger in the posed FP view, the idle pose,
            # frame 0, both species (h2_fp_hand_check's pose; one Reach model = world + FP): 0.492 / -0.066 / -0.067 wu
            # BOOT 2 (user): 'move the beam start slightly further up' -> +0.01 (1 unit) up
            # BOOT 3 (user): 'try moving the beam 0.5 up' (half a unit) -> +0.005
            # BOOT 4 (04a, user): 'further up, let's say 0.015 again' -> +0.015
            # BOOT 5 (04a, user): 'another 0.015 units up' -> +0.015
            # BOOT 7 (03a Armed, user): 'further up, still not perfect' -> +0.01
            # BOOT 8 (03a Armed, user): 'still not good, let's do 0.02' -> +0.02
            # BOOT 10 (06a, a live poke to +0.108, user): 'definitely not up, not sure it moved at all' -- THIS OFFSET IS
            # ONLY WHERE THE SHOT'S TRACE STARTS: the drawn beam is a liquid arc from its attachment MARKER (boots 2-9 moved
            # nothing visible). Boot 11 (pokes): the FIRST-PERSON model's marker draws it; boot 12: that marker +0.03 =
            # 'the exact position' -> (boot 15, final) the FP model's primary_trigger lifted 0.03 (geometry marker_offsets)
            # and this offset = that marker posed in the FP view (-0.067 + 0.03): the trace and the drawn beam share a start
            (WP, 'first person offset', 'barrels', 0, 0, [0.492, -0.066, -0.037]),
            # step 4b close-out (2026-12-03): list 2's two rows, Reach's own (the Plasma Launcher's rule) -- the clone held
            # the Sentinel Beam's 4 / 1.0 (the light lingered a second after release)
            (WP, 'ai scariness', '', 0, 0, 8.0),
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.1),
            # BOOT 6 (user): the firing loop's volume -- its TRACK gain (dB), the Sentinel's -3 -> -18 (sounds `gain` note)
            (FX + r'\fo_firing.sound_looping', 'gain', 'tracks', 0, 0, -18.0),
            (PJ, 'initial velocity', '', 0, 0, 4000.0),
            (PJ, 'final velocity', '', 0, 0, 4000.0),
            (PJ, 'maximum range', '', 0, 0, 120.0),
            (PJ, 'air damage range', '', 0, 0, [0.0, 120.0]),
            (PJ, 'water damage range', '', 0, 0, [0.0, 20.0]),
            (DM + r'\focus_rifle_beam.damage_effect', 'damage lower bound', '', 0, 0, 3.0),
            (DM + r'\focus_rifle_beam.damage_effect', 'damage upper bound', '', 0, 0, [3.0, 3.0]),
            (DM + r'\focus_rifle_beam.damage_effect', 'active camouflage damage', '', 0, 0, 0.1),
            (DM + r'\focus_rifle_beam.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.1),
        ],
        'skipped': [
            ('heat warning threshold 0 / heat venting', "no Halo 2 field (Reach's manual vent is off on the Focus Rifle anyway)"),
            ('campaign age generated per round 0.0016125', "= the multiplayer value: Halo 2 has one"),
            ('autoaim / magnetism falloff ranges 5 / 5, near falloff 0 / 1', 'no Halo 2 field'),
            ('fire recovery time 0.5', "a spew trigger: Reach's recovery after a release, no Halo 2 effect at 30/s"),
            ('projectile flag damage_not_predictable_by_clients', 'multiplayer prediction: no Halo 2 field'),
        ],
    },

    # step 5 -- the Carbine's authored hull (its .model is the port's) on the port's own world skeleton
    'collision': {
        'donor': CC + r'\covenant_carbine',
        'port': RF + r'\focus_rifle',
        'src': r'covenant_carbine\collision\collision.jms',
        'out': RF + r'\collision\focus_rifle.jms',
        'port_render_jms': RF + r'\render\focus_rifle.jms',
        'donor_render_jms': r'covenant_carbine\render\covenant_carbine_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
    },

    # step 9 -- h2_port_fp_anims.py kind 'reach' (the DMR's route): Reach's OWN FP animations for BOTH species (Spartan ->
    # masterchief, Elite -> dervish), helpers dropped. THE OVERHEAT: Reach's overheating 56 / overheated 59 / o_h_exit 37-38
    # ARE Halo 2's names (the Plasma Rifle's three states; the Sentinel Beam's graph has none). fire_1:var1 (19 frames)
    # loops while the trigger is held (the weapon's 'loop fp firing animation'). Not reproduced: the overlays barrel /
    # barrel_vibration / fire_vibration / fire_buildup / fire_push_back / acceleration_screens (driven by weapon functions
    # Halo 2's graph has no slot for), crouch / jump / fall / land, sprint, ready_initial, hero_ready, throw_equipment,
    # melee_strike_overheated (no Halo 2 overheated melee)
    'fp_anims': {
        'kind': 'reach',
        'species': {
            'masterchief': {
                'graph': R + r'objects\characters\spartans\fp\weapons\rifle\fp_focus_rifle\fp_focus_rifle.model_animation_graph',
                'arms_rm': R + r'objects\characters\spartans\fp\fp.render_model',
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\rifle\fp_focus_rifle',
                # the SMG for its 17 sound slots (the DMR's reason)
                'seed': r'objects\characters\masterchief\fp\weapons\rifle\fp_smg\fp_smg'},
            'dervish': {
                'graph': R + r'objects\characters\elite\fp\weapons\rifle\fp_focus_rifle\fp_focus_rifle.model_animation_graph',
                'arms_rm': R + r'objects\characters\elite\fp\fp.render_model',
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\rifle\fp_focus_rifle',
                'seed': r'objects\characters\dervish\fp\weapons\rifle\fp_smg\fp_smg'},
        },
        'weapon_dir': RF + r'\fp_focus_rifle',
        'weapon_rm': RM,
        'weapon_nodes': sorted(NODES.values()),
        'node_names': NODES,
        'drop_nodes': ('pedestal', 'aim_pitch', 'aim_yaw', 'l_humerus', 'r_humerus', 'l_radius', 'r_radius',
                       'l_handguard', 'r_handguard'),
        'aliases': {'first_person:look': ['first_person:overlays', 'first_person:pitch_and_turn']},
        # the FP position: the CR's / PL's tested placement to start (the weapon field 0: the gun-only rule)
        'model_offset': (-0.005, -0.002, -0.041),
        'skip': ['first_person:look', 'first_person:acceleration_screens', 'first_person:barrel',
                 'first_person:barrel_vibration', 'first_person:fire_vibration', 'first_person:fire_buildup',
                 'first_person:fire_push_back', 'first_person:crouch', 'first_person:fall', 'first_person:jump',
                 'first_person:land_hard', 'first_person:land_soft', 'first_person:ready_initial', 'first_person:hero_ready',
                 'first_person:throw_equipment', 'first_person:melee_strike_overheated',
                 'first_person:sprint_enter', 'first_person:sprint_exit', 'first_person:sprint_loop',
                 'first_person:sprint_loop_airborne', 'first_person:sprint_enter_overheated',
                 'first_person:sprint_exit_overheated', 'first_person:sprint_loop_overheated',
                 'first_person:sprint_loop_airborne_overheated'],
        'looping': ['first_person:idle', 'first_person:posing:var1', 'first_person:posing:var2', 'first_person:overheated',
                    'first_person:fire_1:var1'],
        'overlay_reference': 'first_person:idle',
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'drop_ik': ['masterchief'],
        # BOOT 4 (04a, user): 'a jerky movement at the end of the overheat' -- Reach's Elite set turns the RIGHT THUMB
        # ~80 deg off the hand in these four only (overheating ends with it on the hand, overheated starts 80 deg off,
        # o-h-exit starts back on it: two snaps; the ready's end -> idle a third). The Chief's thumb follows the hand
        # everywhere. Held at the idle's frame 0 (h2_port_fp_anims `hold_nodes`)
        # BOOT 5 (04a, user): 'the jerk is not the thumb alone, it's the whole weapon right when resetting to idle' --
        # o_h_exit's last frame is 1.0 deg / 0.002 wu off the idle's frame 0 (both species; Reach blends, Halo 2 cuts):
        # its last 8 frames eased onto idle f0 (h2_port_fp_anims `end_into`)
        'end_into': {'first_person:o_h_exit': ('first_person:idle', 0, 8)},
        'hold_nodes': {'dervish': {'nodes': ['r_thumb'], 'pose': ('first_person:idle', 0),
                                   'anims': ['first_person:overheated', 'first_person:ready', 'first_person:ready_overheated',
                                             'first_person:throw_overheated']}},
        'clear_sound_ref_flags': True,
        'clear_verify': True,
        # Reach's graph cues one sound an animation at frame 0 (the DMR's measurement); its FP bank folder names them
        'source_events': {'cues': {'first_person:melee_strike_1': [('fo_melee', 0)],
                                   'first_person:posing:var1': [('fo_pose1', 0)],
                                   'first_person:posing:var2': [('fo_pose2', 0)],
                                   'first_person:ready': [('fo_ready', 0)],
                                   'first_person:ready_overheated': [('fo_ready', 0)],
                                   # the vent's exit is the overheat loop's `out` track (step 10: heard in third
                                   # person too) -- no FP cue, or it doubles
                                   'first_person:overheating': [('fo_overheating', 0)]}},
    },

    # step 10 -- h2_port_sounds.py: Reach's OWN sounds from MCC's haloreach sfx.fsb (the DMR's `bank`). Reach's weapon
    # attaches its firing as LOOPS (focus_rifle_fire 3p, focus_rifle_firing_loop 1p, tails ext / int, lod_far, all
    # in / loop / out) and its overheat as fr_overheat (in / loop); the Sentinel Beam's two looping attachments carry them
    # (the hum on audio_firing, the overheat on `overheated`): the 1p firing loop's tracks (Halo 2 has one listener
    # position), Reach's overheat in / loop with the FP oh_exit as its out. FP cues by animation (Reach's focus_rifle_fp
    # folder; one Spartan set for both species: Reach's _elite set unused, as the DMR's). Zoom = Reach's beam_rifle_zoom
    # (the FR names it), pickup sniper_ammo (the FR's), drops the plasma rifle's (the Repeater's), dry fire the plasma
    # pistol's (the Repeater's), the beam's impact focus_beam_impact
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\focus_rifle_firing.effect',
        'bank': 'haloreach',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'focus_rifle'),
        'audio_key': 'Focus Rifle',
        # boot 1 (user): 'a start sound, no loop' -- Reach's 1p firing loop's `loop` decodes SILENT (0.5 s, peak 0.0001;
        # the Plasma Launcher's charge loop too): its sustain is the 3p focus_rifle_fire loop (3.0 s, full level), which
        # Reach plays in first person beside it. in / out = the 1p track's mixed with focus_rifle_fire's; loop = fire's
        'h3_bank': {'fo_fire_in': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_firing_loop\track1\in',
                                   RS + r'\focus_rifle\focus_rifle_fire\focus_rifle_fire\in'],
                    'fo_fire_loop': [RS + r'\focus_rifle\focus_rifle_fire\focus_rifle_fire\loop'],
                    'fo_fire_out': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_firing_loop\track1\out',
                                    RS + r'\focus_rifle\focus_rifle_fire\focus_rifle_fire\out'],
                    'fo_overheat_in': [RS + r'\focus_rifle\fr_overheat\fr_overheat\in'],
                    'fo_overheat_loop': [RS + r'\focus_rifle\fr_overheat\fr_overheat\loop'],
                    'fo_overheating': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_overheating'],
                    'fo_oh_exit': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_oh_exit'],
                    'fo_melee': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_melee'],
                    'fo_pose1': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_posing1'],
                    'fo_pose2': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_posing2'],
                    'fo_ready': [RS + r'\focus_rifle\focus_rifle_fp\focus_rifle_ready'],
                    'fo_impact': [RS + r'\focus_rifle\focus_beam_impact'],
                    'fo_zoom_in': [RS + r'\beam_rifle\beam_rifle_zoom_in'],
                    'fo_zoom_out': [RS + r'\beam_rifle\beam_rifle_zoom_out'],
                    'fo_pickup': [RS + r'\sniper_rifle\sniper_ammo'],
                    'fo_dryfire': [RS + r'\plasma_pistol\plasma_dryfire'],
                    'fo_drop': [RS + r'\plasma_rifle\plasma_rifle_drop'],
                    'fo_drop_soft': [RS + r'\plasma_rifle\plasma_rifle_drop_soft']},
        'sounds': {'fo_fire_in': ('fo_fire_in', 'weapon_fire'), 'fo_fire_loop': ('fo_fire_loop', 'weapon_fire'),
                   'fo_fire_out': ('fo_fire_out', 'weapon_fire'),
                   'fo_overheat_in': ('fo_overheat_in', 'weapon_overheat'), 'fo_overheat_loop': ('fo_overheat_loop', 'weapon_overheat'),
                   'fo_overheating': ('fo_overheating', 'weapon_overheat'), 'fo_oh_exit': ('fo_oh_exit', 'weapon_overheat'),
                   'fo_melee': ('fo_melee', 'weapon_melee'), 'fo_pose1': ('fo_pose1', 'weapon_animation'),
                   'fo_pose2': ('fo_pose2', 'weapon_animation'), 'fo_ready': ('fo_ready', 'weapon_ready'),
                   'fo_impact': ('fo_impact', 'projectile_impact'), 'fo_zoom_in': ('fo_zoom_in', 'weapon_ready'),
                   'fo_zoom_out': ('fo_zoom_out', 'weapon_ready'), 'fo_pickup': ('fo_pickup', 'weapon_ready'),
                   'fo_dryfire': ('fo_dryfire', 'weapon_empty'), 'fo_drop': ('fo_drop', 'object_impacts'),
                   'fo_drop_soft': ('fo_drop_soft', 'object_impacts')},
        'repoint_fx': [],
        # zoom-in / zoom-out / pickup: filled with the port's own sounds in step 3 (empty in the Sentinel Beam)
        'repoint_weapon': [(r'sound\characters\sentinel\sentinel_gun\sent_gun\out', 'fo_dryfire')],
        'repoint_tags': [
            (FX + r'\fo_firing.sound_looping', r'sound\characters\sentinel\sentinel_gun\sent_gun\in', 'fo_fire_in'),
            (FX + r'\fo_firing.sound_looping', r'sound\characters\sentinel\sentinel_gun\sent_gun\loop', 'fo_fire_loop'),
            (FX + r'\fo_firing.sound_looping', r'sound\characters\sentinel\sentinel_gun\sent_gun\out', 'fo_fire_out'),
            (FX + r'\fo_overheat.sound_looping', r'sound\characters\sentinel\sentinel_beam_overheat\beam_overheat\in', 'fo_overheat_in'),
            (FX + r'\fo_overheat.sound_looping', r'sound\characters\sentinel\sentinel_beam_overheat\beam_overheat\loop', 'fo_overheat_loop'),
            (FX + r'\fo_overheat.sound_looping', r'sound\characters\sentinel\sentinel_beam_overheat\beam_overheat\out', 'fo_oh_exit'),
            (FX + r'\focus_rifle.material_effects', r'sound\characters\sentinel\sentinel_laser_drop', 'fo_drop'),
            (FX + r'\focus_rifle.material_effects', r'sound\characters\sentinel\sentinel_laser_drop_soft', 'fo_drop_soft'),
            (FX + r'\focus_rifle.material_effects', r'sound\characters\sentinel\sent_laser_impact', 'fo_impact'),
            (FX + r'\focus_rifle_beam.material_effects', r'sound\characters\sentinel\sentinel_laser_drop', 'fo_drop'),
            (FX + r'\focus_rifle_beam.material_effects', r'sound\characters\sentinel\sentinel_laser_drop_soft', 'fo_drop_soft'),
            (FX + r'\focus_rifle_beam.material_effects', r'sound\characters\sentinel\sent_laser_impact', 'fo_impact')],
        # the SMG seed's 17 references, all repointed; unused reload / dual slots point at the ready
        'graph_sounds': (('smg_melee1', 'fo_melee'), ('smg_ready', 'fo_ready'), ('smg_reload', 'fo_overheating'),
                         ('smg_reload_full', 'fo_oh_exit'), ('smg_dual_ready', 'fo_ready'),
                         ('smg_posing_var0', 'fo_pose1'), ('smg_posing_var1', 'fo_pose2'),
                         ('smg_dual_reload_left', 'fo_ready'), ('smg_dual_reload_right', 'fo_ready'),
                         ('smg_dual_posing_0_l', 'fo_ready'), ('smg_dual_posing_0_r', 'fo_ready'),
                         ('smg_dual_posing_1_l', 'fo_ready'), ('smg_dual_posing_1_r', 'fo_ready'),
                         ('smg_dual_posing_2_l', 'fo_ready'), ('smg_dual_posing_2_r', 'fo_ready'),
                         ('smg_dual_posing_3_l', 'fo_ready'), ('smg_dual_posing_3_r', 'fo_ready')),
        'graph_sound_dir': r'sound\weapons\smg' + '\\',
        # BOOT 2 (user): 'reduce the volume on the firing sound and loop' -- -6 dB (default -3 -> -9) on the start and
        # the loop, and on the stop with them (a release at the old level would jump out)
        # BOOT 4 (04a, user): 'sound on firing can be further lowered' -> another -4 dB (-13)
        # BOOT 5 (04a, user): 'still louder than the vanilla weapons I test against' -> another -5 dB (-18)
        # BOOT 6 (04a Armed, user): 'still much louder -- not sure the volume changes reached the game at all': the map
        # HAD them (port_volume report: playback entry #110 at -18.14 dB), yet nothing changed in three boots -- the
        # sound's gestalt gain does not move a LOOPING SOUND's tracks here. The cut moved to the lsnd TRACK gain
        # (numbers: fo_firing.sound_looping tracks[0].gain -3 -> -18; Bungie's overheat loop uses -9 there); these back
        # to the default so the total stays -15 dB whichever lever the engine honours
        'gain': {},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_focus_rifle_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_focus_rifle_graphs_before_sounds',
    },

    # step 7 -- the HUD: the BEAM RIFLE's clone (`weapon` clones: the battery percentage text, the heat meter, the zoomed
    # battery + heat meters, the scope widget -- the Spartan Laser's / PL's). No ammo meter (a battery): h2_port_meter
    # `backpack_only` draws just the stowed icon
    'meter': {
        'backpack_only': True,
        'port_hud': r'ui\hud\focus_rifle',
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\focus_rifle_backpack',
        'backpack_size': (62, 30),
        'model_3p': FO_JMS,
        'model_skip': FO_GLOW,
    },
    # the beam rifle plate: 12 images -- 0-3 the bright plates, 4-7 the ZOOM ARCS (no symbol, kept as Bungie's), 8-11 their
    # dim twins; the box / ramp / rim the Spartan Laser's measured ones (the PL's)
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\beam_rifle_bkd',
        'other': NEW_HUD + r'\backgrounds\sniper_rifle_bkd',
        'name': 'focus_rifle_bkd',
        'hud': r'ui\hud\focus_rifle',
        'model_3p': FO_JMS,
        'model_skip': FO_GLOW,
        'fallback_box': (80, 196, 2, 33),
        'ramp': ((0, 196, 223), (0, 9, 209)),
        'rim_safe': True,
        'stretch': 1.4,
        'all_images': {'dim': {8: 0, 9: 1, 10: 2, 11: 3}, 'skip': [4, 5, 6, 7]},
    },
    # Reach's crosshair (its chud `focus_rifle`: `beam_crosshair` = hud_reticles #22, three arcs, scale 0.5 -- Halo 1's B7
    # reading, matched to the user's Reach screenshot there: ~55 px wide at 1080p) / 1.117 (Halo 2's px a bitmap px) = ink 49
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 19,                # the beam rifle's (the cloned HUD's crosshair)
        'name': 'focus_rifle_reticle',
        'hud': r'ui\hud\focus_rifle',
        'footprint': 1.0,
        'h3_art': {'sheet': R + r'ui\chud\bitmaps\hud_reticles', 'sequence': 22, 'yardstick': 22, 'target_ink': 49},
        'preview': 'focus_rifle_reticle_preview.png',
    },
    # THE SCOPE (Reach's chud `focus_rifle`, collection `scope`): Reach's Focus Rifle wears the BEAM RIFLE's scope --
    # `scope_mask` = beam_rifle_scope, a quarter mirrored both ways (the outside dark), and its zoomed HEAT (right) and
    # BATTERY (left) meters in their borders. Halo 2's Beam Rifle HUD (the clone) has the same layout: its own zoomed heat
    # / battery meters stay live; only its lens is Reach's (the DMR's / Needle Rifle's `ring_quarter`). Span: Halo 1's
    # fit to the user's Reach screenshot (lens 1293 x 707 px at 1080p -> 931.1 chud units)
    'scope': {
        'rel': NEW_HUD + r'\scope_masks',
        'donor': NEW_HUD + r'\scope_masks\beam_rifle_scope_mask',
        'name': 'focus_rifle_scope_blank',
        'hud': r'ui\hud\focus_rifle.new_hud_definition',
        'widgets': ('scope_mask',),
        'size': (8, 8),
        'art': {'chud': R + r'ui\chud\focus_rifle',
                'ring': ('scope_mask', 'scope_mask', 'focus_rifle_scope_mask'), 'ring_size': 512,
                'span': 931.1, 'aspect': 16.0 / 9.0,
                'ring_quarter': (860, 484),
                'px_per_unit': 1080.0 / 931.1 / 1.117,
                'picture_size': 1024,
                'ring_widget': {'zoom': True}},
    },
    # step 8 -- the pickup icon at the reserved U+E149, untinted (the H2 ICON RULE); sen_b_* -> fo2_*
    'glyph': {
        'box': (160, 62),
        'model_3p': FO_JMS,
        'model_skip': FO_GLOW,
        'tif': 'focus_rifle_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's (Reach's dense mesh)
    },
    'messages': {
        'donor_prefix': 'sen_b', 'donor_icon': '&sentinel_beam_weapon',
        'donor_name': 'Sentinel Beam', 'port_name': 'Focus Rifle',
        'names': [('a Sentinel Beam', 'a Focus Rifle')],
        'weapon': WP,
    },

    # step 4b -- port_field_audit.py --port h2:focus_rifle: the source pair (Reach's Focus Rifle vs Reach's plasma rifle,
    # the yardstick) against the target pair (the port vs Halo 2's plasma rifle)
    'field_audit': {
        'source_kit': 'HREK',
        'source': {'weapon': (RF + r'\focus_rifle.weapon', PRW + r'\plasma_rifle.weapon'),
                   'projectile': (RF + r'\projectiles\focus_rifle_beam.projectile', PRW + r'\projectiles\plasma_rifle_bolt.projectile'),
                   'damage_effect': (RF + r'\projectiles\focus_rifle_beam.damage_effect',
                                     PRW + r'\projectiles\plasma_rifle_bolt.damage_effect')},
        'target': {'weapon': (WP, PRW + r'\plasma_rifle.weapon'),
                   'projectile': (PJ, PRW + r'\projectiles\plasma_rifle_bolt.projectile'),
                   'damage_effect': (DM + r'\focus_rifle_beam.damage_effect', PRW + r'\damage_effects\plasma_rifle_bolt.damage_effect')},
        # the close-out re-run (2026-12-03, after boot 13); every row below held through the boots unless it says otherwise
        'decisions': {
            # weapon, list 2 (the tool suggests source x target donor / source donor; the Concussion Rifle's and Plasma
            # Launcher's rule is Reach's OWN value for these, the Balanced numbers being the catalog's -- the DMR and Needle
            # Rifle had taken the ratio). Every row holds Reach's own:
            'ai scariness 8 (ratio 16)': "Reach's own, written at the close-out (the clone held the Sentinel Beam's 4); "
                                         "unbooted, AI only",
            "barrel 0 deceleration time' 0.3 (ratio 0.53)": "Reach's own value (the clone already held 0.3; no numbers row)",
            'barrel 0 illumination recovery time 0.1 (ratio 0.17)': "Reach's own, written at the close-out (the clone held "
                                                                    "the Sentinel Beam's 1.0); unbooted",
            # weapon, list 4 (the source pair agrees, the port differs from the target donor)
            'heat illumination 0 (source both 1, Plasma Rifle 1)': "Halo 2's own BEAMS hold 0 (the Sentinel Beam and the "
                                                                   "Beam Rifle, read 2026-12-03): the beam convention, kept",
            'minimum error 0 (source both 0, Plasma Rifle 1)': "Reach's own, and Halo 2's beams' (Sentinel Beam, Beam Rifle 0)",
            'lightmap shadow mode default': "Reach's own",
            'first person weapon offset 0': "the position lives in fp_anims model_offset (the DMR's / CR's)",
            # weapon, list 5 (no source counterpart)
            'acceleration scale 0.9 / message indices 12 / on-ground scales 2 / predicted bitmaps 1 / throttle 0.9, 0.1, 20':
                "the Sentinel Beam clone's (pickup, HUD and movement bookkeeping; the pickup message is the port's fo2)",
            "flags'' cannot fire at maximum age": "a battery weapon (the Sentinel Beam's and Reach's): stops at empty",
            "barrel 0 acceleration / deceleration time'' 0, dual wield damage scale 0, error angle 0":
                "Reach's 0 error (an instant beam); not dual-wieldable (the Sentinel Beam's)",
            'barrel 0 first person offset 0.492, -0.066, -0.037': "the shot's trace start = the posed FP primary_trigger (boots "
                                                                  "1-13: it does not draw the beam)",
            'magazines (missing) / firing effect 1 (missing) / attachment 2 change colour': "a battery weapon, one firing "
                                                                                            "effect, two attachments (the "
                                                                                            "firing + overheat lsnds)",
            # weapon, list 3 (decide by hand)
            "Reach-only fields (ai properties, acceleration scales, aim-assist falloffs, accuracy penalties, campaign age, "
            "weapon zoom time, FP offset override, secondary flags)": 'no such field in Halo 2',
            'attachments 3 (Reach 10) / change colors 0': "the clone's two looping sounds; Reach's beam_system, vent and "
                                                          "light attachments are the liquid arcs + the vent effect here",
            'deviation angle 0 / active camo ding 0 / fire recovery time 0': "the Sentinel Beam clone's (a continuous "
                                                                             "beam; Reach's 0.5 recovery is its spew "
                                                                             "release, tested as is)",
            'weapon type undefined': "Reach's and the clone's: Halo 2 has no beam type",
            'barrel 0 flags 0 / damage effect reporting type': "the clone's (the plugin's 'teh guardians' label is an enum "
                                                              "index slip)",
            # projectile, list 5 + list 3
            "flags' travels instantaneously, material responses 1 (the PR bolt 8)": "the Sentinel Beam projectile's: an "
                                                                                    "instant beam stopping at the first hit",
            "Reach's material responses (overpenetrate on soft materials / units)": "not carried: Reach's material list is "
                                                                                    "another table; the beam stops at the "
                                                                                    "first hit as Halo 2's does (tested)",
            'detonation timer / impact + detonation noise medium / damage reporting sentinel beam / no attachments':
                "the Sentinel Beam projectile's (Reach's loud is another enum)",
            "Reach-only fields (flyby response, ai velocity scales, autoaim lead)": 'no such field in Halo 2',
            # damage effect, list 2 + 4 + 5
            'active camouflage damage 0.1 (ratio 0.08)': "Reach's own (the list-2 rule above)",
            'rider direct damage scale 1 / rider max transfer 0.4': "Reach's 1 / the clone's 0.4 (rider damage is a card "
                                                                    "rule, memory halo-card-rules-rider-and-melee)",
            'player responses (the hit flash)': "the Sentinel Beam damage's own screen response, kept",
        },
    },

    # step 11 -- `python ai_firing_profile.py --h2-port focus_rifle`: Reach's ai\generic entry (m10) over Halo 2's BEAM
    # RIFLE's (the sniper-class Covenant beam Halo 2's Elites and Jackals carry; the Sentinel Beam has no ai\generic entry:
    # Sentinels fire it from their own character). B6 rule 1: the stock AI users were read before this profile
    'firing_profile': {'from_game': 'Halo Reach', 'from_map': r'haloreach\maps\m10.map',
                       'from_weapon': RF + r'\focus_rifle',
                       'donor_weapon': r'objects\weapons\rifle\beam_rifle\beam_rifle',
                       # ARMED (Outskirts, user 2026-12-03): 'Brutes did not fire' (Jackals, Drones, Elites, Grunts did) --
                       # the entry kept the Beam Rifle's flags, must crouch to shoot + extended safe-to-save (a Reach
                       # source's flags are not copied: other enum tables). Reach's own Focus Rifle entry has NONE (m10
                       # ai\generic weapons properties #5: flags empty), nor has Halo 2's Sentinel Beam
                       'set': ['Weapons Flags=0']},
    # BALANCED (step 4a, user 2026-12-02: reports/h2_focus_rifle_4a.md). The table reads the PLASMA RIFLE's tags, each
    # redirected onto the port's own; the ratio is x1 on every heat / rate / battery / range row. The table has no beam
    # damage row (Reach's plasma rifle has no `Beam Damage` target): the damage rows are extra rows, x1. Zoom (the PR has
    # none: the table's 0) and the instant beam's velocity (x0.56 means nothing to an instant projectile) are Reach's
    'catalog': {
        'table': 'balance_Focus_Rifle_HaloReach_to_Halo2.json',
        'weapon_tag': RF + r'\focus_rifle',
        'port_tags': [(('weap', PRW + r'\plasma_rifle'), RF + r'\focus_rifle'),
                      (('proj', PRW + r'\projectiles\plasma_rifle_bolt'), RF + r'\projectiles\focus_rifle_beam'),
                      (('jpt!', PRW + r'\damage_effects\plasma_rifle_bolt'), DM + r'\focus_rifle_beam')],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'value_overrides': {
            'Magnification Levels': {'value': 2, 'original': 2, 'note': "Reach's 2 levels (the Plasma Rifle has no zoom: kept)"},
            'Magnification Range': {'value': 3.5, 'original': 3.5, 'note': "Reach's (= Halo 2's Beam Rifle)"},
            'Magnification Range Max': {'value': 9.5, 'original': 9.5, 'note': "Reach's (= Halo 2's Beam Rifle)"},
            # the table rounds to 6 places (0.001613 = 619.96 rounds): Reach's exact 620-round battery, x1
            'Age Generated Per Round': {'value': 0.0016125, 'original': 0.0016125, 'note': "Reach's 620 rounds (x1)"},
            'Initial Velocity': {'value': 4000.0, 'original': 4000.0, 'note': 'an instant beam: the speed changes nothing'},
            'Final Velocity': {'value': 4000.0, 'original': 4000.0, 'note': 'an instant beam'},
            # Reach's firing noise is another enum (the Repeater's note). value: the Sentinel Beam clone's loud.
            # original: Reach's 3 is SHOUT by name (0 silent 1 quiet 2 medium 3 shout 4 loud there), and Halo 2
            # numbers shout 3 as well -- it stood at 2, Halo 2's loud (review U5 WP4)
            'Firing Noise': {'value': 2, 'original': 3,
                             'note': "value: Halo 2's loud; original: Reach's shout (3 in both enums)"},
        },
        'extra_rows': [{'class': 'jpt!', 'tag': DM + r'\focus_rifle_beam', 'field': f, 'block': None, 'value': 3.0,
                        'card': 'Beam Damage', 'original': 3.0,
                        'note': "Reach's 3 a round plasma_fast; the Plasma Rifle ratio x1 (Halo 2's PR = Reach's PR)"}
                       for f in ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max')],
        'fp_animations': r'objects\characters\*\fp\weapons\rifle\fp_focus_rifle\fp_focus_rifle',
        'reload_mult': None,
        'desc': ('%s carried from %s into Halo 2 with its own model, textures, sounds and its own Reach first-person '
                 'animations for both species: a continuous beam on heat and battery, two zoom levels. Balanced through '
                 'the Plasma Rifle.'),
    },
    # port_sound_refs on the built Sacred Icon test map (2026-12-03): every weapon / graph / firing sound OWN. Keeps:
    'sound_keeps': {FX + r'\fo_firing': "the port's own firing lsnd (tracks Reach's 1p + 3p fire in / loop / out, track "
                                        "gain -18), listed BORROW only because it sits in the effects folder",
                    FX + r'\fo_overheat': "the port's own overheat lsnd (Reach's overheat in / loop, the FP oh_exit as its "
                                          "out), the same case"},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}

# BOOT LOG (CLASSIC; the full record: b7_focus_rifle_progress.md in the shared notes)
#   boot 1 Outskirts ORIGINAL (2026-12-02, user): pickup prompt / icon, FP position + anims, fire rate, HUD, zoom, gun +
#     world model, Marine trade good. Faults: the firing loop silent (Reach's 1p loop subsong decodes SILENT -> the 3p
#     fire loop); Reach's violet layer missing (-> focus_rifle_haze.liquid, a second widget); the beam 'a bit below'.
#   boots 2-3 Outskirts ORIGINAL: sounds good; layers good, every core x0.75 thinner.
#   boots 4-5 The Arbiter BALANCED: Balanced, damage feel, Grunt / Elite trades pass. The overheat jerk: the Arbiter's
#     r_thumb ~80 deg off in four anims (hold_nodes) AND o_h_exit's last frame 1.0 deg off idle (end_into, 8 frames).
#   boots 6-9 Armed, BALANCED (The Arbiter, Outskirts, Sacred Icon): Elite, Grunt, Jackal, Drone, Brute (after Weapons
#     Flags 0: the Beam Rifle donor's must-crouch kept them silent), Sentinel (Sacred Icon's plain aggressors; on The
#     Arbiter, boot 6, they did not -- see boots 14-16), Flood fire it; drops pickable. THE FIRING VOLUME: three
#     gestalt-gain cuts reached the map unheard -> the lsnd TRACK gain -18 = 'sound is good'.
#   boots 2-10 THE BEAM START: the barrel's first-person offset moved +0.175 in all with no visible change -- it only starts
#     the shot's trace. Boot 11 (pokes: world marker up, FP marker left, haze green): the FP model's marker draws the arc;
#     boot 12: that marker +0.03 = 'the exact position', the muzzle light moved with it -> boot 13 (rebuilt): the arcs on
#     their own `beam_start` marker (FP +0.03), the flash back on primary_trigger: 'everything is good now'.
#   boots 14-16 SENTINELS (user: re-test on The Arbiter + Quarantine Zone, 'where it always worked'): boot 14 -- every
#     Sentinel's focus beam INVISIBLE (boot 13's regression: a Sentinel hides its weapon and holds it on its own
#     primary_trigger, so the arc is looked up on its body, which has no beam_start). The Arbiter's FIRST Sentinels fired
#     their own Sentinel Beam, the later ones the port -- EXPLAINED (the enhancer session, 4ee7661): the hangar helpers,
#     re-equipped by script `hangar_helpers` (unit_add_equipment ... swap: starting profile 2 = the aggressor beam);
#     fixed enhancer-side (h2_enemy_weapons SCRIPT_PROFILES), CONFIRMED in game (user, aa50bf1). Boot 15 (rebuilt): arcs on primary_trigger,
#     lifted 0.03 on the FP model only (marker_offsets), the firing effect on `muzzle_flash` (a copy at the tip): 'All
#     Sentinel fire again'; no flash on Sentinels (no muzzle_flash on their body: 'no problem'). Boot 16 (poke: the FP
#     flare big + green): 'big green flash at the tip, so nothing to change'.
# CLOSE-OUT (2026-12-03, DONE). Closing checks on the built Sacred Icon test map: port_refs_audit 0 problems;
#   port_sound_refs every sound OWN (keeps above); port_volume one own entry (#118), headroom 3.14 dB; check 10 (the
#   Sentinel Beam's flare_large firing effect -- an FP-only and a 3P-only system -- on muzzle_flash, the tip, confirmed
#   boot 16; the beam arcs on primary_trigger);
#   port_glyphs --capture --game halo2 (U+E149, eight fonts byte for byte). 4b re-run: list 2 = 0 to port (ai scariness
#   8, illumination recovery 0.1 written at the close-out, Reach's own; unbooted). 5b: reports/h2_focus_rifle_5b.txt.
#   Fire rule: fired 30/s, k 1.000. Residency: all 13 kit resources; resident in the built Sacred Icon map.
#   port_backup: F:\HaloPortBackups\2026-12-03_focus-rifle-h2-final (after boot 16).
# Not rebuilt into the 13 levels (the batched rebuild is the user's go).
