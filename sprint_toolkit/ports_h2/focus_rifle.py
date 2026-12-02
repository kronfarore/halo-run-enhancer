r"""Focus Rifle into Halo 2 (H2_PORT_PLAN.md wave B (Reach), #B7, "Step 8", alone) -- IN PROGRESS (2026-12-02 ..).

The port: Reach's model, textures, Spartan + Elite FP animations and sounds on a clone of Halo 2's SENTINEL BEAM (the
pickable sentinel_aggressor_beam: spew 30/s, an instant beam, heat + battery, no magazine), with the Beam Rifle's two
zoom levels and HUD added. Halo 2 draws that beam as a LIQUID (tdtl) object widget -- an arc from the weapon's
primary_trigger to the projectile, held while firing -- not a contrail a round (Halo 1's recipe). The COVENANT CARBINE's
graph-less `.model` and hull (the Concussion Rifle's / Plasma Launcher's). Yardstick the Plasma Rifle (step 4a, user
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
    'status': 'in progress',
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
                   (MAT + r'\sentinel_beam.material_effects', FX + r'\focus_rifle.material_effects'),
                   (MAT + r'\sentinel_beam.material_effects', FX + r'\focus_rifle_beam.material_effects'),
                   (r'ui\hud\beam_rifle.new_hud_definition', r'ui\hud\focus_rifle.new_hud_definition')],
        # THE 3P LABEL: the Sentinel Beam's support / ds -> the BEAM RIFLE's rifle / csr (the Covenant sniper's two-handed
        # long-rifle hold; Chief, Dervish and Elite graphs carry it -- the Beam Rifle is theirs; Armed teaches the rest)
        'string_ids': {'support': 'rifle', 'ds': 'csr'},
        'string_ids_done': ('weapon name', 'csr'),
        # 4a (user): plasma_fast alone -- the Sentinel Beam's specific `anti_flood` (Flood flesh x6) cleared to none
        # (Reach's beam has no specific group; Halo 2's Plasma Rifle has none either). The overheat steam onto Reach's
        # two vents (its overheated effect sits on fx_vent; the Sentinel Beam's on primary_trigger)
        'string_id_renames': [(DM + r'\focus_rifle_beam.damage_effect', {'anti_flood': ''}),
                              (FX + r'\focus_rifle_overheat.effect', {'primary_trigger': 'vent'})],
        'wiring': [
            (WP, 'hlmt', SBG + r'\sentinel_gun', RF + r'\focus_rifle', 'world model', {'nth': 0}),
            (RF + r'\focus_rifle.model', 'mode', CC + r'\covenant_carbine', RF + r'\focus_rifle', 'the world render model', {'nth': 0}),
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
            (FX + r'\focus_rifle_beam.material_effects', 'effe', SBFX + r'\sentinel_gun_impact', FX + r'\focus_rifle_impact', 'the hit effect'),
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

    'firing_profile': {'from_game': 'Halo Reach', 'from_map': 'haloreach\\maps\\m10.map', 'from_weapon': 'objects\\weapons\\rifle\\focus_rifle\\focus_rifle', 'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}
