r"""Railgun into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C7, "Step 15") -- the Halo 4 route's first CHARGED single shot,
alone (started 2026-12-22). The route: the shared notes' c1_halo4_route.md, C2's RULES, C4's, C5's and C6's; this file copies
ports_h2/binary_rifle.py / boltshot.py section by section, on Halo 2's ROCKET LAUNCHER (the yardstick: two-handed, a
magazine, two barrels, its HUD; its 3P `missile` class relabelled rifle / sr, boot 2) with the BOLTSHOT's latch-autofire charge (C3: proven on a magazine).

STEP 4a (user 2026-12-22; h2_rg_ttk_4a.py, reports/h2_railgun_4a.md): the ROCKET ratio, Halo 1's pick -- the slug by the
rocket's impact (150 / 200), the blast by its explosion (200 / 240): 90 + 150 = 240 a direct hit (explosion_large both),
the blast radius x0.8 (0.44 -> 0.80; the inner ratio would invert the pair), magazine 1 (4 / 8), reload x5.0 s / 116 fr,
autoaim range x45 / 60. On Legendary it costs the Elite minor's and the Brute's one-hit kill (255 / 250 needed);
Original (Halo 4's own 120 + 180 = 300) keeps both.

THE TRIGGER (point 1, read 2026-12-22 with h2_trigger_barrels --h4): Halo 4's Railgun, BOTH tags, is `charge-with-magazine`
-- primary barrel 0 (an early release: NO projectile, the plasma pistol's puff, heat 0.36), secondary barrel 1 (the slug);
autofire 0.2 / throw 0.8, charging 0.75 s, charged (held) 1.5 s on _pve (0.5 MP), overcharged action DISCHARGE (it fires by
itself). Halo 2 has no `charge-with-magazine`; its two charge shapes: `charge` (the Spartan Laser port, the Scarab gun: -1 /
0, fires ITSELF when full, a release fires nothing -- A2) and `latch-autofire` with secondary action `charge` (the plasma
pistol, the Grenade Launcher, the Plasma Launcher, the BOLTSHOT ON A MAGAZINE: a release while charged fires the secondary
barrel -- B6 measured a player release ~1 s past full FIRES; overcharged discharge fires it at the end of the hold). The
latch-autofire keeps Halo 4's release, so it is the port's: primary barrel -1 (the shape of Halo 2's own AI charge weapons,
the Hunter cannon / gravity cannon: a tap fires nothing), secondary barrel 0 = the slug. TO MEASURE ON BOOT 1 (a live
probe): a release while charged fires? the charge holds 1.5 s then discharges? a press during the reload charges?

HALO 4 (h3_weapon_values --kit h4 + the export, 2026-12-22): recovery 0.6, magazine 1 (4 / 6), reload_empty 82 fr (every
reload: reload_full 59 never plays on one round), error 0.15 -> 0.8 (bloom decel 0.5), no zoom, aim mode 0 2.5 / 25 7.5 / 25,
melee strike_melee. THE SLUG storm_rail_gun_bolt_pve: 100 wu/s flat, no gravity, range 0 (unset), danger radius 2.5, it
STICKS (default response `attach`) and bursts 0.2 s later (timer 0.2): IMPACT 120 (`needle`, accel 0.05, no radius) +
DETONATION 0..180 over 0.55 -> 1.0, AOE core 0.54 (accel 2.5, AI stun radius 2). Weapon attachments: fx\charging (effect) and
the charge loop (lsnd) on `primary_charged`, the dry-fire loop on `primary_trigger_down`, all at primary_trigger.

THE HALO 4 SOURCE (`h4:` paths): ONE render model for world and first person, 5 nodes (b_gun root; b_cover_01 / _02 the
barrel covers, b_bullet / b_cartridge the loaded slug), one region. Materials (h4_material_dump): _default =
srf_char_blinn_reflection WITH a colour map (storm_railgun_diff) + signed normal + control; _bars = srf_blinn_selfillum_clip
(the CHARGE METER: R = shape, A = fill, clipped by `primary_charged`, yellow albedo 1, 1, 0.855); _screen srf_constant;
_ok / _na srf_blinn_selfillum_clip by primary_charged; the eagle crest decal.
"""
import os as _os

RG = r'objects\weapons\support_high\railgun'              # the port's folder (H2EK)
SW = r'objects\weapons\rifle\storm_rail_gun'               # the source's (H4EK)
RL = r'objects\weapons\support_high\rocket_launcher'       # the weapon donor + yardstick
RLFX = r'effects\objects\weapons\support_high\rocket_launcher'
FX = r'effects\objects\weapons\support_high\railgun'       # the reserved effects folder
H4 = 'h4:'                                                 # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_rail_gun.render_model'
SFP = r'objects\characters\storm_fp\weapons\rifle\fp_rail_gun\storm_fp_rail_gun'
SBM = SW + r'\bitmaps\storm_rail_gun_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
HUD = r'ui\hud\railgun.new_hud_definition'
RGUI = r'ui\hud\weapons\human\railgun\bitmap' + '\\'   # Halo 4's Railgun HUD art (CUI railgun)
RG_JMS = H2EK + r'\data' + '\\' + RG + r'\render\railgun.jms'     # the mesh the HUD art is drawn from
SRC = H2EK + r'\data' + '\\' + RG + r'\source' + '\\'              # prepared PNGs
WP = RG + r'\railgun.weapon'
PJ = RG + r'\projectiles\railgun_slug.projectile'
DM = RG + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
PL = r'objects\weapons\support_high\plasma_launcher'      # B6: the sticky bolt + the blue charge cue
PLFX = r'effects\objects\weapons\support_high\plasma_launcher'
H4RL = r'objects\weapons\support_high\storm_rocket_launcher'   # the yardstick's Halo 4 twin (4b)
SLUG = RG + r'\projectiles\railgun_slug\railgun_slug'    # the slug's own model (Halo 4's bolt render model)
# Halo 4's railgun blue (Halo 1's C7: grad_bluelight_1 near its top + the user's fully-charged screenshot)
BLUE = (0.45, 0.75, 1.0)
# Halo 4's display yellow (the bars material's albedo tint)
YELLOW = (1.0, 0.855, 0.0)
# the render model's 5 nodes (b_gun root) -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'cover_01', 'bullet', 'cartridge', 'cover_02')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)
from .binary_rifle import DROP     # the Halo 4 FP skeleton less what Halo 2's arms lack (every storm_fp graph's rig)


PORT = {
    'order': 19,
    'wave': 'C7',
    'name': 'Railgun',
    'source': 'Halo 4',
    'status': 'done',
    'source_tag': SW + r'\storm_rail_gun_pve',
    'reservations': {
        'message_prefix': 'rg2',
        'glyph': 0xE150,
        'weapon_dir': RG,
        'effects_dir': FX,
        'fp_graph': r'weapons\support_high\fp_railgun\fp_railgun',
        'hud': r'ui\hud\railgun',
        'hud_bitmap_prefix': 'railgun_',
        'sound_dir': r'sound\weapons\railgun_port',
    },
    'donor': {'weapon': RL + r'\rocket_launcher', 'message_prefix': 'rl',
              'why': ("Halo 2's ROCKET LAUNCHER (the yardstick too): two-handed, one magazine (2 -> 1), two barrels on it, its "
                      "HUD (round count), 3P `missile` / rl (-> the sniper's rifle / sr, boot 2); its trigger latch-rocketlauncher -> the BOLTSHOT's latch-autofire "
                      "charge (C3, on a magazine): primary barrel -1 (a tap fires nothing, Halo 2's AI charge weapons' "
                      "shape), secondary barrel 0 = the slug; tracking off. The slug = the PLASMA LAUNCHER bolt's clone (B6: "
                      "Halo 2's attach responses with 'only against units' cleared, the impact slot filled, fuse 'when at "
                      "rest'), its impact and blast the ROCKET's damage clones (explosion_large: the 4a groups)")},
    'yardstick': {
        'pick': 'Rocket Launcher',
        'reason': ("user, step 4a 2026-12-22 (reports/h2_railgun_4a.md, h2_rg_ttk_4a.py): the ROCKET ratio, Halo 1's pick, "
                   "per part -- slug x150/200 = 90, blast x200/240 = 150 (240 a direct hit, explosion_large both), radius "
                   "x0.8 = 0.44 -> 0.80, recovery x1 (0.8 / 0.8), magazine 1 (4 / 8: x4/4, x8/6), reload x5.0 s / 116 fr = "
                   "3.53 s, slug speed x1 (final 20 / 20), autoaim range x45/60 = 18.75; magnetism and error: no ratio (the "
                   "H2 rocket's 0) -> Halo 4's own. ORIGINAL = Halo 4's own 120 + 180. Legendary: Elite minor / Brute 2 "
                   "hits Balanced (1 Original). Not taken: the Fuel Rod ratio (390), the Sniper slug (217.5), Halo 4's own "
                   "as Balanced"),
        'candidates': {
            'provisional': 'Rocket Launcher',
            'alternatives': ['Flak Cannon (Fuel Rod)', 'Sniper Rifle', 'Beam Rifle'],
            'direct': 'none',
            'peers': ['Rocket Launcher', 'Sniper Rifle', 'Flak Cannon', 'Spartan Laser (port)'],
            'why': '1-round magazine, charge-with-magazine 0.75 s, slug + blast (H1 pick)',
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, on its
    # OWN 5-node skeleton (b_gun root). One region. Markers: primary_trigger (the slug's start; copied as the flash's
    # `muzzle_flash` and lifted, C5 / C6: CALIBRATE, no blind lift), primary_ejection (the rocket fire effect's back blast:
    # kept so a clone finds it), rail_charge (Halo 4's charge effect point, for the charge cue), left_hand / left_hand_elite.
    # Halo 4's gun `flashlight` marker dropped (C2: harmless either way); the world .model (the RL's) has no variants
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': RG,
        'world': 'railgun', 'fp': 'fp_railgun',
        'materials': {'storm_rail_gun_default': 'railgun_body',
                      'storm_rail_gun_bars': 'railgun_bars',
                      'storm_rail_gun_screen': 'railgun_screen',
                      'storm_rail_gun_ok': 'railgun_ok',
                      'storm_rail_gun_na': 'railgun_na',
                      'storm_unsc_decals_eagle_crest': 'railgun_crest'},
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger', 'primary_ejection': 'primary_ejection',
                    'rail_charge': 'rail_charge',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        # C5 RULE (Halo 4's shot marker can sit INSIDE the bore): primary_trigger at JMS x 24.55, the gun's front at 26.46
        # (h2_fp_marker_pose: the front 1 cm centred 0.55 cm above it) -> 1.9 cm forward to the tip, world and FP; the
        # flash and the muzzle light are drawn there (the firing effect / light attachment name primary_trigger). No blind
        # lift up or down (C6): calibrated in game
        'marker_offsets': {'primary_trigger': ((0.019, 0.0, 0.0), (0.019, 0.0, 0.0)),
                           'muzzle_flash': ((0.019, 0.0, 0.0), (0.019, 0.0, 0.0))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's
        'render': ['railgun', r'railgun\fp_railgun'],
        'fine_weld': True,
        # C5 RULE (display surfaces riding the body z-fight) from the start: h2_decal_gap -- the screen quad 0.45 mm off the
        # body's nearest vertex (100 % under 0.6 mm), the bars / ok / na quads 1-2 mm; all four lifted (the crest decal sits
        # 5.6+ mm off: left)
        'decal_lift': {'railgun_screen': 0.06, 'railgun_bars': 0.06, 'railgun_ok': 0.06, 'railgun_na': 0.06},
    },

    # step 2 -- kind 'h3' with `h4:` bitmaps. THE BODY: Halo 4's own colour map (storm_railgun_diff, 2048 x 1024 -> 1024 x
    # 512) with the CONTROL map's R (specular) as its alpha = Halo 2's env mask (the Storm Rifle's), on the SMG's bare-metal
    # shader (C2-C6's UNSC body, user-approved); the SIGNED DXN normal map ('bump_snorm'). THE CREST decal on the Rocket
    # Launcher's own alpha decal shader (the DMR's / Grenade Launcher's / Spartan Laser's). THE SCREEN (srf_constant) and the
    # OK / NA icons static, Halo 4's display yellow on the additive indicator (plasma_illum: the Grenade Launcher's LCD) --
    # Halo 1's C7 look (the icons' clip by primary_charged leaves them lit at every charge: alpha 1 > the charge). THE CHARGE
    # BARS (srf_blinn_selfillum_clip by `primary_charged`; the texture's R / B = the shape, A = the fill, bright at the
    # bottom): the PLASMA RIFLE's heat-gauge shader (C1 / B3's meter) on `primary_charged` (its `heat` inputs renamed), the
    # alpha map = the shape, the meter map = each texel's level (1 - A) x BARS_FULL_AT: the bars fill from the bottom. FULL
    # AT THE CHARGE (0.97: 22 ms before it, the top texel's strict pass): Halo 1's C7 rule 'full 0.25 s before the shot'
    # was for a gun that fires AT full; here a release before full fires nothing and the shot waits for the release
    # (boot 1b probe: six releases 0.70 s into the 0.75 s charge, all wasted, on bars read full at 2/3). Prepared by
    #     python ports_h2\railgun.py --bars          (SRC rg_bars_shape.png / rg_bars_meter.png)
    'textures': {
        'kind': 'h3',
        'rel': RG + r'\bitmaps',
        'shaders_dir': RG + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(H4 + SBM + 'storm_railgun_diff.bitmap', 'railgun', r'objects\weapons\rifle\smg\bitmaps\smg',
                     ('alpha_from', H4 + SBM + 'storm_railgun_control.bitmap', 0), (1024, 512)),
                    (H4 + SBM + 'storm_railgun_normal.bitmap', 'railgun_bump', r'objects\weapons\rifle\smg\bitmaps\smg_bump',
                     'bump_snorm', (1024, 512)),
                    (H4 + r'objects\bitmaps\storm_decals\bitmaps\storm_unsc_decals_eagle_crest_diff.bitmap', 'railgun_crest',
                     RL + r'\bitmaps\rocket_launcher_decal', 'color', (256, 256)),
                    (H4 + SBM + 'storm_rail_gun_screen.bitmap', 'railgun_screen', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', YELLOW, 0), None),
                    (H4 + SBM + 'storm_rail_gun_ok.bitmap', 'railgun_ok', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', YELLOW, 0), None),
                    (H4 + SBM + 'storm_rail_gun_na.bitmap', 'railgun_na', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     ('tint', YELLOW, 0), None),
                    (SRC + 'rg_bars_shape.png', 'railgun_bars_alpha', r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge_alpha',
                     'color', None),
                    (SRC + 'rg_bars_meter.png', 'railgun_bars_meter', r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge',
                     'color', None)],
        'shaders': [
            ('railgun_body', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': RG + r'\bitmaps\railgun_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': RG + r'\bitmaps\railgun_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': RG + r'\bitmaps\railgun'}),
            ('railgun_crest', RL + r'\shaders\rocket_launcher_decal',
             {RL + r'\bitmaps\rocket_launcher_decal': RG + r'\bitmaps\railgun_crest'}),
            ('railgun_screen', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': RG + r'\bitmaps\railgun_screen'}),
            ('railgun_ok', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': RG + r'\bitmaps\railgun_ok'}),
            ('railgun_na', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': RG + r'\bitmaps\railgun_na'}),
            # the alpha FIRST (the Flamethrower's: a repoint refuses two records of one length)
            ('railgun_bars', r'objects\weapons\rifle\plasma_rifle\shaders\plasma_rifle_gauge',
             {r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge_alpha': RG + r'\bitmaps\railgun_bars_alpha',
              r'objects\weapons\rifle\plasma_rifle\bitmaps\plasma_rifle_heat_gauge': RG + r'\bitmaps\railgun_bars_meter'}),
        ],
        # the gauge's meter value AND on-colour read `heat`: the charge instead (A2: Halo 2's weapons export primary_charged)
        'string_ids': {'railgun_bars': {'heat': 'primary_charged'}},
        'report_rows': [(RG + r'\bitmaps\railgun_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },

    # step 3 -- h2_port_weapon.py: the ROCKET LAUNCHER's weapon (magazine, two barrels, two-handed, its HUD, 3P missile) and
    # .model (its 3P graph stays Bungie's: it animates the RL's own nodes, none of the port's -- C5 / C6). THE SLUG = the
    # PLASMA LAUNCHER bolt's clone (B6: Halo 2's attach responses with 'only against units' cleared, the impact slot filled,
    # fuse 'when at rest') with the slug's OWN model (Halo 4's storm_rail_gun_bolt render model, `--slug`); its impact the
    # rocket IMPACT's clone, its blast the rocket EXPLOSION's (explosion_large: the 4a groups), its attached slot an own
    # ZERO burst (Halo 4's slot is empty: the stuck victim takes the free blast; Bungie's plasma grenade data says Halo 2
    # adds the attached burst to the free one -- B6 -- so a zero keeps Halo 4's 120 + 180); the bolt's B6 look (blue light,
    # contrail, armed / stuck / detonation effects) cloned as the port's own. THE CHARGE CUE = the Plasma Launcher's (A2's
    # plasma-pistol recipe in B6's blue): its charge lights (3P + FP), their flares, the charging loop and the charging glow,
    # appended on `primary_charged` at primary_trigger (Halo 4: fx\charging + the charge loop, primary_charged, at
    # primary_trigger); the muzzle light + flare the Plasma Launcher's blue; the firing effect its fire flash (check 10)
    'weapon': {
        'weapon': WP,
        'clones': [(RL + r'\rocket_launcher.weapon', WP),
                   (RL + r'\rocket_launcher.model', RG + r'\railgun.model'),
                   (PL + r'\projectiles\plasma_launcher_bolt.projectile', PJ),
                   (RL + r'\projectiles\rocket\rocket.model', SLUG + '.model'),
                   (RL + r'\damage_effects\rocket_launcher_impact.damage_effect', DM + r'\railgun_slug.damage_effect'),
                   (RL + r'\damage_effects\rocket_launcher_explosion.damage_effect', DM + r'\railgun_slug_blast.damage_effect'),
                   (PL + r'\damage_effects\plasma_launcher_attached_explosion.damage_effect', DM + r'\railgun_slug_attached.damage_effect'),
                   (RL + r'\damage_effects\rocket_launcher_trigger.damage_effect', DM + r'\railgun_trigger.damage_effect'),
                   (MAT + r'\rocket_launcher.material_effects', FX + r'\railgun.material_effects'),
                   # the RL's muzzle light (its attachment has NO scale: the generic light carries its own
                   # `illumination` function) -- cloned and recoloured to Halo 4's firing light (C6's rule)
                   (r'effects\generic_lights\muzzle_flash.light', FX + r'\railgun_muzzle_flash.light'),
                   (PLFX + r'\plasma_launcher_fire.effect', FX + r'\railgun_fire.effect'),
                   (PLFX + r'\bolt.light', FX + r'\railgun_slug.light'),
                   # BOOT 1 (user: 'the slug looks good, but it looks like the plasma grenade with the sticky property; the
                   # original fires a more PHYSICAL slug and burst'): Halo 4's railgun burst is built from the FRAG grenade's
                   # detonation parts (light, lens, embers, long sparks) + a fireball / smoke and a grenade screen effect, its
                   # stick has no glow -> the B6 plasma look replaced: the burst = Halo 2's frag-grenade detonation, the
                   # impacts per material = the frag's material effects, the stick = the sniper bullet's hit (a spark flash +
                   # a smoke puff), the flight = the frag's thin smoke trail (the blue tracer and light kept)
                   (r'effects\impact\explosion_small\frag_grenade\airborne_detonation.effect', FX + r'\railgun_burst.effect'),
                   (MAT + r'\frag_grenade.material_effects', FX + r'\railgun_slug_burst.material_effects'),
                   (r'effects\impact\bullet_fast\sniper_rifle\impact.effect', FX + r'\railgun_slug_hit.effect'),
                   (r'effects\objects\weapons\grenade\frag_grenade\smoke_trail.effect', FX + r'\railgun_slug_trail.effect'),
                   (PLFX + r'\pl_projectile.sound_looping', FX + r'\rg_projectile.sound_looping'),
                   (PLFX + r'\bolt.contrail', FX + r'\railgun_slug.contrail'),
                   (PLFX + r'\pl_charge.light', FX + r'\rg_charge.light'),
                   (PLFX + r'\pl_charge_fp.light', FX + r'\rg_charge_fp.light'),
                   (PLFX + r'\pl_charge_flare.lens_flare', FX + r'\rg_charge_flare.lens_flare'),
                   (PLFX + r'\pl_charge_flare_fp.lens_flare', FX + r'\rg_charge_flare_fp.lens_flare'),
                   (PLFX + r'\pl_charging.sound_looping', FX + r'\rg_charging.sound_looping'),
                   (PLFX + r'\pl_charging_glow.effect', FX + r'\rg_charging_glow.effect')],
        'wiring': [
            (WP, 'hlmt', RL + r'\rocket_launcher', RG + r'\railgun', 'world model'),
            (RG + r'\railgun.model', 'mode', RL + r'\rocket_launcher', RG + r'\railgun', 'the world render model', {'nth': 0}),
            (RG + r'\railgun.model', 'coll', RL + r'\rocket_launcher', RG + r'\railgun', 'the hull (step 5)', {'nth': 0}),
            (WP, 'mode', RL + r'\fp_rocket_launcher\fp_rocket_launcher', RG + r'\fp_railgun\fp_railgun',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', RL + r'\fp_rocket_launcher\fp_rocket_launcher', RG + r'\fp_railgun\fp_railgun',
             'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\support_high\fp_rocket_launcher\fp_rocket_launcher',
             r'objects\characters\masterchief\fp\weapons\support_high\fp_railgun\fp_railgun', "Master Chief FP graph: Halo 4's own"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\support_high\fp_rocket_launcher\fp_rocket_launcher',
             r'objects\characters\dervish\fp\weapons\support_high\fp_railgun\fp_railgun', "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'foot', MAT + r'\rocket_launcher', FX + r'\railgun', 'material effects (the weapon)'),
            (WP, 'nhdt', r'ui\hud\rocket_launcher', r'ui\hud\railgun', 'its own HUD (step 7)'),
            (WP, 'ligh', r'effects\generic_lights\muzzle_flash', FX + r'\railgun_muzzle_flash', 'the muzzle light'),
            (WP, 'proj', RL + r'\projectiles\rocket', PJ[:-len('.projectile')], 'the slug (both barrels)', {'every': True}),
            (WP, 'effe', RLFX + r'\rocket_fire', FX + r'\railgun_fire', 'firing effect (both barrels)', {'every': True}),
            (WP, 'jpt!', RL + r'\damage_effects\rocket_launcher_trigger', DM + r'\railgun_trigger', 'firing damage (both barrels)',
             {'every': True}),
            # Halo 4's railgun swings strike_melee (the rocket smash_melee): the source's
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee', r'objects\weapons\damage_effects\strike_melee',
             "melee: Halo 4's strike"),
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee_response',
             r'objects\weapons\damage_effects\strike_melee_response', "melee response: Halo 4's strike"),
            # the slug (the Plasma Launcher bolt's clone)
            (PJ, 'hlmt', r'objects\weapons\grenade\plasma_grenade\plasma_grenade', SLUG, "the slug's own model (Halo 4's)"),
            (SLUG + '.model', 'mode', RL + r'\projectiles\rocket\rocket', SLUG, "its render model (`--slug`)"),
            # (B6's three `bolt` references -- material effects, light, contrail -- pool ONE path: each by nth)
            (PJ, 'foot', PLFX + r'\bolt', FX + r'\railgun_slug_burst', 'impact material effects (BOOT 1: the frag grenade\'s)'),
            (PJ, 'ligh', PLFX + r'\bolt', FX + r'\railgun_slug', 'its light', {'nth': 0}),
            (PJ, 'cont', PLFX + r'\bolt', FX + r'\railgun_slug', 'its trail', {'nth': 0}),
            (PJ, 'effe', PLFX + r'\bolt_armed', FX + r'\railgun_slug_trail', "the flight effect (BOOT 1: the frag's smoke trail)"),
            (PJ, 'lsnd', PLFX + r'\pl_projectile', FX + r'\rg_projectile', 'flight loop'),
            (PJ, 'effe', PLFX + r'\bolt_stuck', FX + r'\railgun_slug_hit', "the stick (BOOT 1: the sniper bullet's hit)"),
            (PJ, 'effe', PLFX + r'\detonation_airborne', FX + r'\railgun_burst', "detonation (airborne; BOOT 1: the frag's)"),
            (PJ, 'effe', PLFX + r'\detonation', FX + r'\railgun_burst', "detonation (ground; BOOT 1: the frag's)"),
            (PJ, 'jpt!', PL + r'\damage_effects\plasma_launcher_explosion', DM + r'\railgun_slug_blast', 'the blast (180)'),
            (PJ, 'jpt!', PL + r'\damage_effects\plasma_launcher_attached_explosion', DM + r'\railgun_slug_attached',
             'the attached slot: a ZERO burst (Halo 4 has none)'),
            (PJ, 'jpt!', PL + r'\damage_effects\plasma_launcher_impact', DM + r'\railgun_slug', 'the impact (120)'),
            # the charge cue (the Plasma Launcher's, cloned)
            (FX + r'\rg_charge.light', 'lens', PLFX + r'\pl_charge_flare', FX + r'\rg_charge_flare', "the light's own flare"),
            (FX + r'\rg_charge_fp.light', 'lens', PLFX + r'\pl_charge_flare_fp', FX + r'\rg_charge_flare_fp', "the FP light's own flare"),
            (FX + r'\rg_charging.sound_looping', 'lsnd', PLFX + r'\pl_charging', FX + r'\rg_charging', 'its remastered twin: itself'),
        ],
        # (tag, class, path, marker, like class, scale function): the charge cue on `primary_charged` (A2 / B6)
        'append_attachments': [
            (WP, 'ligh', FX + r'\rg_charge', 'primary_trigger', 'ligh', 'primary_charged'),
            (WP, 'ligh', FX + r'\rg_charge_fp', 'primary_trigger', 'ligh', 'primary_charged'),
            (WP, 'lsnd', FX + r'\rg_charging', 'primary_trigger', 'ligh', 'primary_charged'),
            (WP, 'effe', FX + r'\rg_charging_glow', 'primary_trigger', 'ligh', 'primary_charged'),
        ],
        # THE 3P LABEL (boot 2, user: 'Elite should hold it as a Rifle, not on their shoulder. Same will be true for the
        # other species, except for Grunts'): the RL's missile / rl -> the SNIPER's rifle / sr. Combat-mode rifle types
        # read from the kit graphs (2026-12-23): sr in Elite, Marine, both Flood, masterchief, dervish (a long two-handed
        # rifle); the Grunt's rifle class (any / ne / pp / br) has no sr -> h2_enemy_weapons TEACH_TYPE gives it the
        # fuel rod's set (the shoulder, kept); the Brute's (any / pr / sg) -> TEACH_TYPE's Brute Shot set; the Jackal's
        # rifle `any` is its two-handed stance. (br would put the Grunt on its one-handed plasma-rifle carry)
        'string_ids': {'missile': 'rifle', 'rl': 'sr'},
        'string_ids_done': ('weapon name', 'sr'),
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response)', "every rifle's melee (Halo 4: strike_melee)"),
                   (r'objects\powerups\rocket_launcher_ammo\rocket_launcher_ammo', "the RL's ammo pickup (its rounds)"),
                   (RL + r'\rocket_launcher.model_animation_graph', "the .model's 3P weapon graph (the RL's nodes: animates none of the port's)"),
                   (r'objects\weapons\grenade\plasma_grenade\damage_effects\plasma_grenade_boarding_explosion', "the bolt's boarding burst (B6's)"),
                   (r'effects\impact\explosion_small\plasma_grenade\bounce', "the bolt's bounce effects (B6's)")],
    },

    # step 4 -- h2_port_numbers.py: Halo 4's OWN numbers (the ORIGINAL; Balanced = the 4a ratios in the catalog).
    # Halo 4 read from out\h4_export (the _pve weapon's trigger / barrels, the _pve bolt and its two damage effects).
    'numbers': {
        'numbers': [
            # THE TRIGGER (point 1): the RL's latch-rocketlauncher -> the BOLTSHOT's latch-autofire charge (C3, on a
            # magazine), measured from `behavior` (A2's layout: primary barrel +2, secondary +4, prediction +6, autofire
            # time +10, throw +14, secondary action +18, primary action +20, charging time +22, charged time +26,
            # overcharged action +30 -- `behavior` stays non-zero while the barrels change). Primary barrel -1 (a tap
            # fires nothing: Halo 4's barrel 0 has no projectile; Halo 2's AI charge weapons' shape), secondary barrel 0
            # (the slug); prediction charge; Halo 4's autofire 0.2 / throw 0.8; secondary action charge; charging 0.75 s,
            # HELD charged 1.5 s (_pve), then DISCHARGE; charged illumination 0 (Halo 4's); trigger flags 0 (the RL's
            # 'autofire single action only' off: the plasma pistol's / Boltshot's)
            (WP, 'behavior', 'new triggers', 0, 0, 2),                                        # 5 -> latch-autofire
            (WP, 'primary barrel', 'new triggers', 0, 0, -1, {'anchor': ('behavior', 2)}),     # 0 -> none
            (WP, 'secondary barrel', 'new triggers', 0, 0, 0),                                 # 1 -> 0
            (WP, 'prediction', 'new triggers', 0, 0, 2, {'anchor': ('behavior', 6)}),          # none -> charge
            (WP, 'autofire throw', 'new triggers', 0, 0, 0.8),
            (WP, 'secondary action', 'new triggers', 0, 0, 1),                                 # track -> charge
            (WP, 'charging time', 'new triggers', 0, 0, 0.75, {'anchor': ('behavior', 22)}),
            (WP, 'charged time', 'new triggers', 0, 0, 1.5, {'anchor': ('behavior', 26)}),
            (WP, 'overcharged action', 'new triggers', 0, 0, 2, {'anchor': ('behavior', 30)}),  # none -> discharge
            (WP, 'flags', 'new triggers', 0, 0, 0),
            # weapon flags bit 13 (8192, H2EK's 'unused13!', read by nothing in stock halo2.dll) = the opt-in of the
            # halo2.dll option h2_charge_latch: no charge while the magazine reloads (user, boot 3: 'hold charging by
            # not releasing, skipping the reload'; CONFIRMED live 2026-12-23). The RL's weapon flags are 0.
            (WP, 'flags', '', 0, 2, 8192),
            # no lock-on (the RL's human tracking): Halo 4's railgun tracks nothing
            (WP, 'tracking type', '', 0, 0, 0),
            # THE MAGAZINE: Halo 4's 1 (4 / 6); reload time 0 = the FP animation drives it (82 fr; the DMR's rule)
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 1),
            (WP, 'rounds reloaded', 'magazines', 0, 0, 1),
            (WP, 'rounds total initial', 'magazines', 0, 0, 4),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 6),
            (WP, 'reload time', 'magazines', 0, 0, 0.0),
            # THE SLUG'S BARREL (0): recovery 0.6; firing noise loud (the RL's shout); the cone Halo 4's 0.15 -> 0.8 on the
            # single-wield copy (nth 1; a zero run: first person offset -8, h2_field_anchor on the Boltshot) with its bloom
            # decay 0.5 (nth 1; rounds per shot +18, the Boltshot's anchor)
            (WP, 'fire recovery time', 'barrels', 0, 0, 0.6),
            (WP, 'firing noise', 'barrels', 0, 0, 2),
            (WP, 'error angle', 'barrels', 0, 1, [0.15, 0.8], {'anchor': ('first person offset', -8)}),
            (WP, 'deceleration time', 'barrels', 0, 1, 0.5, {'anchor': ('rounds per shot', 18)}),
            # NO ZOOM (Halo 4's railgun has none; the RL's 1.8 range kept inert for a Zoom card); AIM Halo 4's mode block
            # 0 (unzoomed): autoaim 2.5 / 25, magnetism 7.5 / 25 (nth 1: the RL's live pair)
            (WP, 'magnification levels', '', 0, 0, 0),
            (WP, 'autoaim angle', '', 0, 0, 2.5),
            (WP, 'autoaim range', '', 0, 0, 25.0),
            (WP, 'magnetism angle', '', 0, 1, 7.5),
            (WP, 'magnetism range', '', 0, 1, 25.0),
            # the FP position lives in fp_anims model_offset (the DMR's rule): the weapon field 0
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # THE SHOT START (C2 / C5 RULE, from the start): the barrel's first person offset at the TIP -- the posed
            # primary_trigger (h2_fp_marker_pose, model_offset 0, both species, idle) after the 1.9 cm move (step 1):
            # view 0.375 / -0.037 / -0.020 (the RL's 0 / -0.1 / 0). Re-measure after every FP move: BOOT 1's 3 units down
            # -> 0.375 / -0.036 / -0.049
            (WP, 'first person offset', 'barrels', 0, 0, [0.375, -0.036, -0.049]),
            # THE SLUG (the Plasma Launcher bolt's clone): Halo 4's 100 wu/s flat, no gravity -- C6's SLOW LAUNCH from the
            # start (the trail begins at the projectile's position after its first update: 3.3 wu out at 100 wu/s, next to
            # the crosshair): 6 wu/s, full speed within 0.4 wu. Range: Halo 4's 0 = unset -> the RL's 175 (the yardstick's;
            # the bolt's 180). Fuse 'when at rest' (B6's, kept: stuck = at rest) at Halo 4's 0.2 s; arming 0 (B6's 1.0 would
            # hold the burst); danger radius 0 (B6 rule 2, kept from the clone: the wielding AI must not freeze)
            (PJ, 'initial velocity', '', 0, 0, 6.0),
            (PJ, 'final velocity', '', 0, 0, 100.0),
            (PJ, 'acceleration range', '', 0, 0, [0.0, 0.4]),
            (PJ, 'air gravity scale', '', 0, 0, 0.0),
            (PJ, 'water gravity scale', '', 0, 0, 0.0),
            (PJ, 'maximum range', '', 0, 0, 175.0),
            (PJ, 'timer', '', 0, 0, [0.2, 0.2]),
            (PJ, 'arming time', '', 0, 0, 0.0),
            # THE HIT (the rocket impact's clone, explosion_large): 120, Halo 4's instantaneous acceleration 0.05 and camo
            # damage 0.2
            (DM + r'\railgun_slug.damage_effect', 'damage lower bound', '', 0, 0, 120.0),
            (DM + r'\railgun_slug.damage_effect', 'damage upper bound', '', 0, 0, [120.0, 120.0]),
            (DM + r'\railgun_slug.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.05),
            # THE BLAST (the rocket explosion's clone, explosion_large): 0..180 over 0.55 -> 1.0, AOE core 0.54, Halo 4's
            # acceleration 2.5, camo damage 1, AI stun radius 2
            (DM + r'\railgun_slug_blast.damage_effect', 'damage lower bound', '', 0, 0, 0.0),
            (DM + r'\railgun_slug_blast.damage_effect', 'damage upper bound', '', 0, 0, [180.0, 180.0]),
            (DM + r'\railgun_slug_blast.damage_effect', 'radius', '', 0, 0, [0.55, 1.0]),
            (DM + r'\railgun_slug_blast.damage_effect', 'AI stun radius', '', 0, 0, 2.0),
            # THE ATTACHED SLOT: a zero burst (Halo 4's slot is empty)
            (DM + r'\railgun_slug_attached.damage_effect', 'damage lower bound', '', 0, 0, 0.0),
            (DM + r'\railgun_slug_attached.damage_effect', 'damage upper bound', '', 0, 0, [0.0, 0.0]),
            (DM + r'\railgun_slug_attached.damage_effect', 'radius', '', 0, 0, [0.0, 0.0]),
            (DM + r'\railgun_slug_attached.damage_effect', 'AOE core radius', '', 0, 0, 0.0),
            (DM + r'\railgun_slug_attached.damage_effect', 'instantaneous acceleration', '', 0, 0, 0.0),
            # THE LIGHTS (C6 RULE: a cloned light is in no audit -- read Halo 4's own from the start). Halo 4's fx\parts
            # cheap_lights, `color` function BGRA: firing_1p / _3p 9e 27 00 = (0, 0.153, 0.62), charging 9e 23 00 = (0,
            # 0.137, 0.62) -- a deep blue, written at full value (Halo 2's light brightness is its own field): the MUZZLE
            # light (the RL's generic light cast a green-yellow 0.08 / 1 / 0.06), the two CHARGE lights (B6's Reach blue)
            (FX + r'\railgun_muzzle_flash.light', 'diffuse upper bound', '', 0, 0, [0.0, 0.247, 1.0]),
            (FX + r'\railgun_muzzle_flash.light', 'specular upper bound', '', 0, 0, [0.0, 0.247, 1.0]),
            (FX + r'\rg_charge.light', 'diffuse upper bound', '', 0, 0, [0.0, 0.221, 1.0]),
            (FX + r'\rg_charge.light', 'specular upper bound', '', 0, 0, [0.0, 0.221, 1.0]),
            (FX + r'\rg_charge_fp.light', 'diffuse upper bound', '', 0, 0, [0.0, 0.221, 1.0]),
            (FX + r'\rg_charge_fp.light', 'specular upper bound', '', 0, 0, [0.0, 0.221, 1.0]),
            # the SLUG's light and trail (B6's cyan) -> Halo 4's tracer blue (grad_bluelight_1 near its top, Halo 1's C7)
            (FX + r'\railgun_slug.light', 'diffuse upper bound', '', 0, 0, list(BLUE)),
            (FX + r'\railgun_slug.light', 'specular upper bound', '', 0, 0, list(BLUE)),
            (FX + r'\railgun_slug.contrail', 'color lower bound', 'point states', 0, 0, [1.0] + list(BLUE)),
            (FX + r'\railgun_slug.contrail', 'color upper bound', 'point states', 0, 0, [1.0] + list(BLUE)),
            # step 4b (port_field_audit --port h2:railgun [--section field_audit_blast], 2026-12-22; out\rg2_4b.txt /
            # rg2_4b_blast.txt). List 2, the ratio Halo 4 railgun / Halo 4 rocket x the H2 rocket (fields no card covers):
            # weapon ai scariness 3 x 12/5 = 7.2, active camo ding 0.75 x1, illumination recovery 0.05 x1; slug air damage
            # range 0..60 (x150/150: Halo 4's own); hit camo damage 0.2 x 0.9/1 = 0.18; blast camo 1 x 0.1/0.9 = 0.111,
            # acceleration 2.5 x 2.75/3 = 2.292, rider minimum transfer 0, AI stun bounds 1 / 0.5, shake radius 3 x 12/7.5 =
            # 4.8, AOE core 0.54 x 1.0/0.75 = 0.72 (no card or row: the ratio outright -- Halo 1's C7 close-out rule), the
            # breaking effect forward 30 / radius 2 / exponent 0, outward 15 / exponent 0 (x1: the H2 rocket's = Halo 4's).
            # List 3, a zero on one side -> the source: the hit's breaking effect (Halo 4's rocket impact has none) radius
            # 0.12, exponent 0.2, outward 3 / 0.5 / 0.2 (Halo 1's C7 close-out)
            (WP, 'AI scariness', '', 0, 0, 7.2),
            (WP, 'active camo ding', '', 0, 0, 0.75),
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.05),
            (PJ, 'air damage range', '', 0, 0, [0.0, 60.0]),
            (DM + r'\railgun_slug.damage_effect', 'active camouflage damage', '', 0, 0, 0.18),
            (DM + r'\railgun_slug.damage_effect', 'forward radius', '', 0, 0, 0.12),
            (DM + r'\railgun_slug.damage_effect', 'forward exponent', '', 0, 0, 0.2),
            (DM + r'\railgun_slug.damage_effect', 'outward velocity', '', 0, 0, 3.0),
            (DM + r'\railgun_slug.damage_effect', 'outward radius', '', 0, 0, 0.5),
            (DM + r'\railgun_slug.damage_effect', 'outward exponent', '', 0, 0, 0.2),
            (DM + r'\railgun_slug_blast.damage_effect', 'active camouflage damage', '', 0, 0, 0.111111),
            (DM + r'\railgun_slug_blast.damage_effect', 'instantaneous acceleration', '', 0, 0, 2.291667),
            (DM + r'\railgun_slug_blast.damage_effect', 'rider minimum transfer damage scale', '', 0, 0, 0.0),
            (DM + r'\railgun_slug_blast.damage_effect', 'AI stun bounds', '', 0, 0, [1.0, 0.5]),
            (DM + r'\railgun_slug_blast.damage_effect', 'shake radius', '', 0, 0, 4.8),
            (DM + r'\railgun_slug_blast.damage_effect', 'AOE core radius', '', 0, 0, 0.72),
            (DM + r'\railgun_slug_blast.damage_effect', 'forward velocity', '', 0, 0, 30.0),
            (DM + r'\railgun_slug_blast.damage_effect', 'forward radius', '', 0, 0, 2.0),
            (DM + r'\railgun_slug_blast.damage_effect', 'forward exponent', '', 0, 0, 0.0),
            (DM + r'\railgun_slug_blast.damage_effect', 'outward velocity', '', 0, 0, 15.0),
            (DM + r'\railgun_slug_blast.damage_effect', 'outward exponent', '', 0, 0, 0.0),
            # THE HUD (step 7): the rocket's zoomed meter (widget 6, sequence 2 of the rocket sheet -- the port's meter has
            # one) shows only zoomed (no zoom: never, unless a Zoom card adds one) -> sequence 0, the same one-tick meter
            ] + [(HUD, scr + ' sequence index', 'bitmap widgets', 6, 0, 0) for scr in ('fullscreen', 'halfscreen', 'quarterscreen')] + [
            # BOOT 1 (user: 'the weapon shows the low ammo warning always -- change it for weapons with 1 ammo capacity'): the
            # rocket HUD warns at `low clip cutoff` 1 (its 2-round magazine) -> 0 (an EMPTY magazine only: the reload);
            # `low ammo cutoff` 2 of the rocket's 8 -> 1 of the port's 6 (2 x 6 / 8 = 1.5, rounded down)
            (HUD, 'low clip cutoff', '', 0, 0, 0),
            (HUD, 'low ammo cutoff', '', 0, 0, 1),
        ],
        'skipped': [
            ("barrel rate (Halo 4's 30/s)", "the RL's 0 kept: a latch fires one shot a press, the recovery is the pace"),
            ('reload time', 'the FP animation drives it: the tag field 0'),
            ("Halo 4's early-release barrel 0 (no projectile, heat 0.36)", "primary barrel -1: a tap fires nothing, no heat"),
            ("the RL ammo pickup's rounds (its magazine objects block: 2)", "kept: h2_tagfield cannot pin the nested field (4 "
             "candidates, none moved it alone) -- a pickup gives 2 slugs"),
        ],
    },

    # step 5 -- the ROCKET LAUNCHER's authored hull (tool extract-collision-data), FITTED to the port's render mesh (the
    # Gravity Hammer's `fit`: the RL spans x -28..16 behind its grip, the railgun -10..26 ahead of it, y 7 vs 2.4 units --
    # each axis the raw ratio, re-centred), on the port's own skeleton (nodes_from_render)
    'collision': {
        'donor': RL + r'\rocket_launcher',
        'port': RG + r'\railgun',
        'src': r'rocket_launcher\collision\rocket_launcher_collision.jms',
        'out': RG + r'\collision\railgun.jms',
        'port_render_jms': RG + r'\render\railgun.jms',
        'donor_render_jms': r'rocket_launcher\render\L5_rocket_launcher.jms',
        'max_growth': 1.25,
        'fit': True,
        'nodes_from_render': True,
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (C1-C6's route): Halo 4's OWN FP animations (the Foundry dump
    # out\h4_fp\storm_fp_rail_gun.json, Halo 1's C7: 25 animations, 85 bones), the arms RE-SOLVED onto Halo 2's masterchief,
    # the Dervish at the CHIEF'S wrist with C5's finger_from (C6 RULE: judge the palm, then the digits); C2's pin_base.
    # SEEDED FROM THE FLAK CANNON (C6 RULE: count the seed's sound slots -- the RL's FP graph has FIVE, Halo 4 cues SIX: ready,
    # melee, reload_empty, reload_full, posing var1 / var2; the flak cannon's six). Halo 4: fire_2 21 (the charged shot; no
    # fire_1), overcharged 33 (the charge), idle 99, posing 92 / 110, ready 19, put_away 4, melee_strike_1 33, reload_empty
    # 81 (primary keyframe 36) / reload_full 58, throw_grenade 43 (frame counts of the frame_event_list). Halo 2 plays
    # `fire_2` for the charged barrel and `overcharged` while charged (the plasma pistol's, C3 / B6) -- THE CHARGE
    # ANIMATION reads FULL AT THE CHARGE (boot 1b: Halo 1's C7 'full 0.25 s early' wasted six releases; here the shot waits
    # for the release): Halo 4's 33-frame motion resampled into 0.77 s (23 frames: the 0.75 s charge, full 17 ms after it)
    # and its last pose held to 2.5 s (the 0.2 s autofire + 0.75 s charge + 1.5 s hold: no restart before the discharge). Not reproduced: ready_initial, melee_strike_2 / dash, sprint / jump / land /
    # fall / acceleration_screens (no Halo 2 slot)
    'fp_anims': {
        # BOOT 1 (user: 'move first person position down 3 units') -> z -0.03; the shot start re-measured after it (C5)
        'model_offset': (0.0, 0.0, -0.03),
        'kind': 'h4',
        'pin_base': True,                     # C2 RULE
        'retarget': {
            'graph': H4 + SFP + '.model_animation_graph',
            'render_model': RM,
            'nodes': dict((n, 'frame ' + n) for n in GUN),
            'drop_nodes': tuple(DROP),
            # BOOT 1 (user: 'the weapon is cutting into the left hand; the left hand looks strangely rigid'): on the
            # Chief's own wrist the palm sat 0.83 units up INSIDE the lower rail and the fingers through its side (966
            # vertices inside at idle). A left-wrist sweep (h2_fp_hand_check digits / palm, gun frame, the arm re-solved):
            # 1 cm DOWN = palm gap +0.17 under the rail, no finger inside (247: the hand's heel); 0.5 cm sideways either way
            # was worse. The Dervish the same (2189 -> 748, gap +0.48)
            'hand_offset': {'l': (0.0, 0.0, -0.01)},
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
                ('first_person:overcharged', 'first_person:overcharged', {'retime': (0, 23), 'cut': (22, 75)}),
                ('first_person:fire_2', 'first_person:fire_2'),
                ('first_person:reload_empty', 'first_person:reload_empty'),
                ('first_person:reload_full', 'first_person:reload_full'),
                # C6 RULE (C5's `cut`): Halo 4's melee return still moves at its last frame (3.2 deg off idle, first write;
                # the Binary's same 33-frame strike) -> the strike kept through f26, held, bent into idle over 14 frames
                ('first_person:melee_strike_1', 'first_person:melee_strike_1', {'cut': (26, 40)}),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        # BOOT 1b (user: 'when looking down it shifts into it in idle ... the gun moves on its own while the hand stays
        # in place'): Halo 4's look holds the left hand on the gun within 0.3 units; its per-joint deltas on Halo 2's
        # re-solved arm swung the palm 1.6 units into the gun (frames 2 / 6, h2_fp_hand_check palm) -> every look frame
        # rebuilt as Halo 4's full pose and re-solved (h2_port_fp_anims `overlay_resolve`, NEW)
        'overlay_resolve': True,
        # C2 RULE (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species alike -- ready 0.96 deg,
        # reload_full 3.35 deg (its left fingers 70-79 deg), melee 3.23 deg -> eased onto idle f0 (reload_empty 0.27, fire_2
        # 0.07: no seam). `overcharged` ends in the SHOT (fire_2) or, on an early release, cuts to idle from wherever the
        # charge stands -- Halo 2 has no blend for a cancelled charge (left)
        # the SHOT: the held charge (overcharged f75) sits 2.95 deg off fire_2's first frame (Halo 4 blends) -> C5's
        # `start_from`: fire_2's first 4 frames start ON the charged pose (the kick hides the rest)
        'start_from': {'first_person:fire_2': ('first_person:overcharged', 75, 4)},
        'end_into': dict({a: ('first_person:idle', 0, 8) for a in ('first_person:ready', 'first_person:reload_full')},
                         **{'first_person:melee_strike_1': ('first_person:idle', 0, 14)}),
        # Halo 4's FRAME events (its .frame_event_list, read 2026-12-22) and one sound per Halo 4 cue (the SAW's rule); a
        # cue's several sounds folded into one (C4's `~` in step 10): ready switchto mech + fly @0; reload (both) mech_a @1,
        # fly_a @30, mech_b @36, fly_b + mech_c @54; posing var1 idle_a @5 + idle_b @50, var2 idle_a @5, idle_b @55, idle_a
        # @88; melee railgun1_foley_melee @0
        'source_events': {'cues': {
            'first_person:ready': [('rg_ready', 0)],
            'first_person:melee_strike_1': [('rg_melee', 0)],
            'first_person:reload_empty': [('rg_reload_empty', 1)],
            # (the Dervish's flak seed has FIVE slots -- no fire_animation: one reload sound for both reloads; Halo 2
            # plays reload_empty on a 1-round magazine anyway, Halo 1's C7)
            'first_person:reload_full': [('rg_reload_empty', 1)],
            'first_person:posing:var1': [('rg_pose1', 5)],
            'first_person:posing:var2': [('rg_pose2', 5)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\support_high\fp_railgun',
                'seed': r'objects\characters\masterchief\fp\weapons\support_high\fp_flak_cannon\fp_flak_cannon'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\support_high\fp_railgun',
                'seed': r'objects\characters\dervish\fp\weapons\support_high\fp_flak_cannon\fp_flak_cannon',
                # the SAW's three Dervish rules (H2_PORT_PLAN "SAW rework" 1-3), from the start
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var1', 'first_person:posing:var2']},
                # C6 RULE: the Chief's wrist (no offset) -- palm gap -0.52 at idle (the Chief's -0.83: on the gun), the
                # Elite's l_pinky (a second thumb) along the index; then the THUMB (h2_fp_hand_check digits, first write:
                # 2516 vertices inside, the Chief's thumb none): `swing` at idle f0 -- about the gun's UP axis 15 deg 97 -> 4,
                # 20 deg 0 -> 15 (C5 / C6's angle: the thumb stays visible where the Chief's is)
                'finger_from': {'l_pinky': 'l_index'},
                'finger_turn': {'l_thumb': ((-0.1402, -0.9798, 0.1425), 15.0)}},
        },
        'weapon_dir': RG + r'\fp_railgun',
    },

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`), the player bank railgun_player
    # (Halo 1's C7 events and layers). THE FIRE: play_wea_railgun_player_fire's 5 actions are LAYERS (randoms 0x092245df /
    # 0x3c95a894 / 0x37bf198d / 0x0c243376 + the single 0x36bb6e1a). THE CHARGE: play_wea_railgun_player_charge (a 3-way
    # random, 1.3-1.5 s) as the charge loop's START, its last 0.4 s as the loop (Halo 4's charge-loop events ship in no bank:
    # h4_event_banks). One sound per FP cue (the frame_event_list), several folded (C4's `~`): ready switchto mech + fly @0;
    # reload mech_a @1, fly_a @30, mech_b @36, fly_b + mech_c @54 (both reloads); posing var1 idle_a @5 + idle_b @50, var2
    # idle_a @5 + idle_b @55 + idle_a @88. The ammo PICKUP weapon_sync's (C6: own); the drop homing_rifle_player's (C4-C6);
    # the burst play_wea_railgun_explosion and the whizby (the slug's flight loop) in proj_railgun. Halo 4's stick sound
    # (needler_bolt_attached) and its flight loop (needler_proj_loop) ship in no bank: BOOT 1's stick = the sniper bullet's
    # hit, no sound (first build: a 50 ms silence in the bolt's stuck effect)
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\railgun_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'railgun'),
        'audio_key': 'Railgun',
        'wwise_bank': 'railgun_player',
        'h4_bank': {
            'rg_fire': ['obj_092245df', 'obj_3c95a894', 'obj_36bb6e1a', 'obj_37bf198d', 'obj_0c243376'],
            'rg_fire_lod': ['obj_092245df'],
            'rg_charge': ['play_wea_railgun_player_charge'],
            'rg_dryfire': ['play_wea_rail_gun_player_dry_fire'],
            'rg_ready': ['play_wea_rail_gun_switchto_mech_player', 'play_wea_rail_gun_switchto_fly_player'],
            'rg_melee': ['play_wea_railgun1_foley_melee_player'],
            'rg_reload_empty': ['play_wea_rail_gun_reload_mech_a', 'play_wea_rail_gun_reload_fly_a~0.966667',
                                'play_wea_rail_gun_reload_mech_b~1.166667', 'play_wea_rail_gun_reload_fly_b~1.766667',
                                'play_wea_rail_gun_reload_mech_c~1.766667'],
            'rg_pose1': ['play_wea_rail_gun_idle_player_a', 'play_wea_rail_gun_idle_player_b~1.5'],
            'rg_pose2': ['play_wea_rail_gun_idle_player_a', 'play_wea_rail_gun_idle_player_b~1.666667',
                         'play_wea_rail_gun_idle_player_a~2.766667'],
            'rg_ammo': ['play_weapon_ammo_pickup_fallback@weapon_sync'],
            'rg_drop': ['play_wea_drop_rifle_shotgun_nonplayer@homing_rifle_player'],
            'rg_flyby': ['play_proj_railgun_whizby@proj_railgun'],
            'rg_explode': ['play_wea_railgun_explosion@proj_railgun'],
            'rg_explode_far': ['play_wea_railgun_explosion@proj_railgun']},
        'split': {'rg_charge_loop': ('rg_charge', 0.9, 1.3)},
        'sounds': {'rg_fire': ('rg_fire', 'weapon_fire'), 'rg_fire_lod': ('rg_fire_lod', 'weapon_fire'),
                   'rg_dryfire': ('rg_dryfire', 'weapon_empty'),
                   'rg_charge': ('rg_charge', 'weapon_charge'), 'rg_charge_loop': ('rg_charge_loop', 'weapon_charge'),
                   'rg_ready': ('rg_ready', 'weapon_ready'), 'rg_melee': ('rg_melee', 'weapon_melee'),
                   'rg_reload_empty': ('rg_reload_empty', 'weapon_reload'),
                   'rg_pose1': ('rg_pose1', 'weapon_animation'), 'rg_pose2': ('rg_pose2', 'weapon_animation'),
                   'rg_ammo': ('rg_ammo', 'weapon_ready'),
                   'rg_drop': ('rg_drop', 'object_impacts'),
                   'rg_flyby': ('rg_flyby', 'projectile_flyby'),
                   'rg_explode': ('rg_explode', 'projectile_detonation'),
                   'rg_explode_far': ('rg_explode_far', 'projectile_detonation')},
        'repoint_fx': [(r'sound\weapons\plasma_launcher_port\pl_fire', 'rg_fire'),
                       (r'sound\weapons\plasma_launcher_port\pl_fire_lod', 'rg_fire_lod')],
        # (no zoom: the RL's sniper zoom sounds -> the ready, the Concussion Rifle's / Grenade Launcher's way)
        'repoint_weapon': [(r'sound\weapons\sniper_rifle\zoom_in', 'rg_ready'),
                           (r'sound\weapons\sniper_rifle\zoom_out', 'rg_ready'),
                           (r'sound\weapons\battle_rifle\dryfire', 'rg_dryfire'),
                           (r'sound\weapons\rocket_launcher\rocket_ammo', 'rg_ammo')],
        'repoint_tags': [
            (FX + r'\railgun_burst.effect', r'sound\weapons\frag_grenade\frag_expl', 'rg_explode'),
            (FX + r'\railgun_burst.effect', r'sound_remastered\weapons\frag_grenade\frag_expl_lod', 'rg_explode_far'),
            (FX + r'\rg_projectile.sound_looping', r'sound\weapons\plasma_launcher_port\pl_proj', 'rg_flyby'),
            (FX + r'\rg_charging.sound_looping', r'sound\weapons\plasma_launcher_port\pl_charge', 'rg_charge'),
            (FX + r'\rg_charging.sound_looping', r'sound\weapons\plasma_launcher_port\pl_charge_loop', 'rg_charge_loop'),
            (FX + r'\railgun.material_effects', r'sound\weapons\rocket_launcher\rocket_launcher_drop', 'rg_drop'),
            (FX + r'\railgun.material_effects', r'sound\weapons\rocket_launcher\rocket_launcher_drop_soft', 'rg_drop'),
            (FX + r'\railgun.material_effects', r'sound\weapons\rocket_launcher\rocket_expl', 'rg_explode')],
        # the Flak Cannon seed's 6 references (the Dervish's 5: no fire_animation) onto the port's FP sounds
        'graph_sounds': (('flak_cannon_ready', 'rg_ready'), ('flak_cannon_reload', 'rg_reload_empty'),
                         ('flak_cannon_posing_var1', 'rg_pose1'), ('flak_cannon_posing_var2', 'rg_pose2'),
                         ('flak_cannon_melee', 'rg_melee'), ('flak_cannon_fire_animation', 'rg_reload_empty')),
        'graph_sound_dir': r'sound\weapons\flak_cannon' + '\\',
        # C6 RULE: Halo 4 fire sounds start at gain -9 (three ports wanted -6 dB against the default -3)
        'gain': {'rg_fire': -9.0, 'rg_fire_lod': -9.0},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_railgun_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_railgun_graphs_before_sounds',
    },

    # step 7 -- the HUD: a clone of the ROCKET LAUNCHER's (the yardstick's: its plate, its round meter, its crosshair; widgets
    # 0 scope_mask, 1 weapon_background_single, 2 ammo_meter_single, 3 crosshair (hud_reticles seq 9), 4 backpack, 5 2x,
    # 6 ammo_meter_zoomed, 7-9 the lock-on reticles (never shown: tracking off), 10 crosshair_friend, 11 background_out).
    # THE METER: Halo 4's `ammo_railgun` (the CUI's bitmap_ammo_ticks: a silhouette of the gun, one a round; decodes 49 x 20)
    # as the ONE tick on the rocket strip's 205 x 24 canvas, at the strip's row height (Halo 1's C7: 'the original ammo
    # meter', native look)
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\rocket_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'railgun_meter',
        'donor_hud': r'ui\hud\rocket_launcher',
        'port_hud': r'ui\hud\railgun',
        'weapon': WP,
        'rounds': 1, 'rows': 1,
        'canvas': (205, 24), 'tick_w': 59,
        'tick_art': {'h3': (H4 + RGUI + 'ammo_railgun', 0), 'h': 24, 'pip_w': 49},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\railgun_backpack',
        'backpack_size': (62, 30),
        'model_3p': RG_JMS,
        'preview': 'railgun_meter_preview.png',
    },
    # THE PLATE: the rocket's; its symbol spans x 97..189, y 5..32 (h2_plate_box, C6 RULE: the box must cover it)
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\rocket_launcher_bkd',
        'other': NEW_HUD + r'\backgrounds\sniper_rifle_bkd',
        'name': 'railgun_bkd',
        'hud': r'ui\hud\railgun',
        'model_3p': RG_JMS,
        'fallback_box': (95, 191, 5, 34),
        'stretch': 1.4,
    },
    # THE CROSSHAIR: Halo 4's railgun.cui_screen at rest (Halo 1's C7 reading): `u_shape` = rail_halfcircle 64 x 32 at
    # (-32, -8), `inner_ring` = rail_circle 32 x 32 at (-16, -16) x1.1 at opacity 0.3, `reticule_tick_bottom` = white_pix
    # 2 x 9 at (-1.1, 18) (h2_port_reticle: a path name, new opt-in -- proof rg1). The `charge_l` / `charge_r` arcs are a
    # CHARGE meter: Halo 2's HUD inputs carry no charge (B6 rule 6) -- not reproduced. SIZE: C1's px_per_unit 1.343
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 9,                  # the rocket HUD's crosshair
        'name': 'railgun_reticle',
        'hud': r'ui\hud\railgun',
        'px_per_unit': 1.343,
        'canvas': 96,
        'h4_art': r'ui\hud\weapons\human\railgun\bitmap',
        'layout': [('rail_halfcircle', -32, -8, 64, 32, False, False, 1.0),
                   ('rail_circle', -17.6, -17.6, 35.2, 35.2, False, False, 0.3),
                   (r'ui\cui\common\white_pix', -1.1, 18, 2, 9, False, False, 1.0)],
        'preview': 'railgun_reticle_preview.png',
    },
    # NO ZOOM (Halo 4's railgun has none): the rocket's 2x scope widgets blank
    'scope': {
        'rel': NEW_HUD + r'\scope_masks',
        'donor': NEW_HUD + r'\scope_masks\battle_rifle_scope_mask',
        'name': 'railgun_scope_blank',
        'hud': HUD,
        'widgets': ('scope_mask', '2x'),
        'size': (8, 8),
    },

    # step 8 -- the pickup icon at the reserved U+E150 by the H2 ICON RULE (untinted, Bungie's 160 x 62), and the messages
    # (the rocket launcher's rl_* -> rg2_*; its lines name it in lower case, its singular ammo line says 'rocket')
    'glyph': {
        'box': (160, 62),
        'model_3p': RG_JMS,
        'tif': 'railgun_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's / LightRifle's / Binary's
    },
    'messages': {
        'donor_prefix': 'rl', 'donor_icon': '&rocket_launcher',
        'donor_name': 'Rocket Launcher', 'port_name': 'Railgun',
        'names': [('a rocket launcher', 'a Railgun'), ('rocket for rocket launcher', 'round for Railgun'),
                  ('rounds for rocket launcher', 'rounds for Railgun')],
        'weapon': WP,
    },

    # make_port_catalog_h2.py railgun: the BALANCED rows (user 4a 2026-12-22: the ROCKET ratio per part), over an EMPTY table
    # (balance_Railgun_Halo4_to_Halo2.json; C3-C6's way). x H2 rocket / H4 rocket: the hit 120 x 150/200 = 90, the blast 180 x
    # 200/240 = 150, its radius 0.55 / 1.0 x0.8 (the outer ratio 2/2.5 on both: the inner 1/0.9 would invert the pair) =
    # 0.44 / 0.8; recovery 0.6 x 0.8/0.8 (no row); magazine 1 x 2/2 (no row), ammo 4 x 4/4 (no row) and 6 x 8/6 = 8 total
    # (inventory 8 - 1 = 7; Original 5); slug speed 100 x 20/20 (no row); autoaim range 25 x 45/60 = 18.75; magnetism / error:
    # no ratio (the H2 rocket's 0); reload: the H2 rocket's 5.0 s (its tag; the FP graph has no reload field) / Halo 4's
    # rocket reload 116 fr = 3.53 s against the port's 82-frame reload = x1.293 on every reload animation
    'catalog': {
        'table': 'balance_Railgun_Halo4_to_Halo2.json',
        'weapon_tag': RG + r'\railgun',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': RG + r'\railgun', 'field': f, 'block': blk, 'value': v, 'card': card,
              'original': o, **({'nth': nth} if nth else {}), 'note': note}
             for f, blk, nth, v, o, card, note in (
                ('Rounds Loaded Maximum', 'Magazines', 0, 1, 1, 'Ammo Loaded', "1 x 2 / 2 = 1 (= Halo 4's; the total derives from it)"),
                ('Rounds Inventory Maximum', 'Magazines', 0, 7, 5, 'Ammo Inventory', '6 x 8 / 6 = 8 total, 1 loaded'),
                ('Autoaim Range', None, 0, 18.75, 25.0, 'Autoaim', "Halo 4's mode-block 25 x 45 / 60 (the rockets)"))]
            + [{'class': 'jpt!', 'tag': DM + r'\railgun_slug', 'field': f, 'block': None, 'value': 90.0,
                'card': 'Projectile Damage', 'original': 120.0, 'note': '120 x 150 / 200 (the rockets\' impacts)'}
               for f in ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max')]
            + [{'class': 'jpt!', 'tag': DM + r'\railgun_slug_blast', 'field': f, 'block': None, 'value': v,
                'card': card, 'original': o, 'note': note}
               for f, v, o, card, note in (
                ('Damage Upper Bound', 150.0, 180.0, 'Explosion Damage', "180 x 200 / 240 (the rockets' explosions)"),
                ('Damage Upper Bound Max', 150.0, 180.0, 'Explosion Damage', "180 x 200 / 240"),
                ('Radius', 0.44, 0.55, 'Explosion Radius', '0.55 x 0.8 (the outer ratio 2 / 2.5 on both ends)'),
                ('Radius Max', 0.8, 1.0, 'Explosion Radius', '1.0 x 2 / 2.5'))]),
        'fp_animations': r'objects\characters\*\fp\weapons\support_high\fp_railgun\fp_railgun',
        # built at Halo 4's own 82 frames; the ratio's reload = the H2 rocket's 5.0 s x 82 / 116 = 3.53 s
        'reload_mult': round(5.0 * 30 / 116.0, 6),
        # FIRE RULE: one round a magazine (every shot reloads); the 0.6 s recovery = 18 ticks exactly -> k 1 (no row)
        'desc': ("Halo 4's Railgun carried into Halo 2 with its own model, textures, sounds, crosshair and its own Halo 4 "
                 "first-person animations for both species: hold the trigger to charge for 0.75 s and release to fire "
                 "(held 1.5 s more, it fires by itself); the slug sticks and bursts. Balanced through the Rocket Launcher."),
    },

    # step 4b -- port_field_audit.py --port h2:railgun: Halo 4's railgun (_pve) against Halo 4's ROCKET LAUNCHER (the yardstick's
    # twin), the port's tags against Halo 2's rocket ones (the slug: its clone is the Plasma Launcher bolt, its yardstick the
    # rocket) -- the slug's HIT here, its BLAST in `field_audit_blast`
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_rail_gun_pve.weapon', H4RL + r'\storm_rocket_launcher.weapon'),
                   'projectile': (SW + r'\projectiles\storm_rail_gun_bolt_pve.projectile',
                                  H4RL + r'\projectiles\storm_rocket_launcher_rocket.projectile'),
                   'damage_effect': (SW + r'\projectiles\damage_effects\storm_rail_gun_bolt_impact_pve.damage_effect',
                                     H4RL + r'\projectiles\damage_effects\storm_rocket_launcher_rocket_impact.damage_effect')},
        'target': {'weapon': (WP, RL + r'\rocket_launcher.weapon'),
                   'projectile': (PJ, RL + r'\projectiles\rocket.projectile'),
                   'damage_effect': (DM + r'\railgun_slug.damage_effect', RL + r'\damage_effects\rocket_launcher_impact.damage_effect')},
        # the first run (2026-12-22, out\rg2_4b.txt): the audit pairs Halo 4's barrel 0 (the EARLY-RELEASE barrel) with the
        # port's barrel 0 (the slug) -- Halo 4's slug barrel is its 1; its values read off the export by hand (step 4)
        'decisions': {
            'ai scariness 7.2 / active camo ding 0.75 / illumination recovery 0.05 (list 2)': "the ratio's, written",
            "old message index 4 'by name' (list 2)": "the port's own rg2_* lines (step 8): not carried",
            'magnification range 1 / 1 (list 2; Halo 4 no zoom)': "levels 0 written; the RL's 1.8 range kept inert for a "
                "Zoom card (a 1x zoom would show nothing)",
            "autoaim range 'by name' (12 / 18.75)": "Halo 4's MODE block 25 (Original) written; Balanced 18.75 = the 4a "
                "catalog row",
            'max movement / turning acceleration / velocity 0 (list 2)': "the RL's 20 kept: inert with tracking off",
            'trigger: behavior / barrels / prediction / autofire / actions / charging / charged / overcharged (list 3)':
                "the Boltshot's latch-autofire charge, Halo 4's values (step 4: primary -1, secondary 0, 0.2 / 0.8, "
                "0.75 / 1.5, discharge)",
            "Halo 4's cancelled trigger throw 16 (no Halo 2 field)": 'not carried',
            'barrel heat 0.36 (Halo 4 barrel 0: the early release)': "no early-release barrel (-1): not carried",
            'barrel flags (Halo 4 131584 / 131072; the RL 1536 / 9728)': "the RL's Halo 2 flags kept (the bits differ)",
            "slug bounding radius 0 / collision radius 0 'by name' (list 2)": "the Plasma Launcher bolt's 0.1 / 0.02 kept "
                "(B6's sticking bolt, confirmed in game)",
            'slug danger radius 2.5 (list 2)': "0 kept: B6 rule 2 (the user: an explosive's AI must not freeze)",
            "slug maximum range 0 (Halo 4's unset)": "the RL's 175 (step 4)",
            'slug air damage range 0..60 (list 2)': "Halo 4's, written (x150/150)",
            'slug initial velocity 100 / acceleration range (list 2)': "C6's SLOW LAUNCH 6 wu/s, full within 0.4 wu (the "
                "trail starts at the muzzle); final 100 written",
            'slug guided angular velocity 75 / 90 (list 2)': "0 kept: Halo 4 guides nothing without a lock (no tracking)",
            'slug material responses (the bolt: default ATTACH everywhere; Halo 4: attach, force fields bounce)':
                "B6's bolt table kept (sticks to walls and units); force-field bounce not carried",
            'hit category needle / flags (list 3)': "the rocket impact's explosion_large (the 4a group) kept",
            'hit breaking effect (Halo 4 0.12 / 0.2 / 3 / 0.5 / 0.2; the H4 rocket impact has none)': "the source's, "
                "written (Halo 1's C7 close-out)",
            # the close-out re-check (2026-12-23, user: 'check if every ported step is done, especially 4b'): the final
            # re-run's lists 3 / 4 / 5 (out\rg2_4b_final.txt) read line by line -- the rows no decision above named:
            'weapon list 4 / 5: autoaim angle 2.5, magnetism angle 7.5 / range 25, tracking none, reload time 0, fire '
            'recovery 0.6, error 0.15-0.8 (+ deceleration 0.5), first person weapon offset 0 / barrel offset, trigger '
            'flags 0': "the step-4 numbers (Halo 4's mode blocks / own values; the DMR's FP-offset rule; the latch-autofire "
                       "trigger has no 'autofire single action'), written",
            'weapon heat (Halo 4 heat loss 1, recovery threshold 0.1, overheated loss 0.45 / threshold 1, heat '
            'illumination 1)': "not carried: Halo 4's only heat is the early-release barrel's 0.36, and that barrel is -1 "
                               "here -- the slug barrel generates none, so the fields would be inert",
            'weapon attachments 3 (Halo 4) / the RL 1 -> the port 5': "the RL's light + the four charge-cue attachments "
                                                                     "(step 3 `append_attachments`)",
            'firing noise loud / damage reporting type rail gun / weapon type undefined': "firing noise loud written; the "
                "reporting and weapon type enums have no rail gun in Halo 2 -> the RL's rocket launcher kept",
            'pickup magazine rounds 0 (Halo 4) / 2 (the RL)': "the RL's 2 kept: h2_port_numbers cannot pin the nested field "
                                                             "(the `skipped` list)",
            "slug list 4 / 5: the Plasma Launcher bolt clone's own fields (impact noise medium, material effect radius "
            "0.1, boarding detonation 1.5, acceleration scale 2, oriented along velocity, AI perception radius 8, its "
            "6-row material table)": "kept: B6's sticking bolt, confirmed in game; the look changed (frag), not the "
                                     "physics",
            'slug detonation noise loud, timer starts when at rest, targeted leading fraction 1, sweetener size, '
            'lightmap shadow mode, bounding offset 0': "timer / when at rest written (step 4); the noise, sweetener, "
                "shadow and offset the bolt clone's; targeted leading has nothing to lead with tracking off -- kept",
            'hit rider direct damage scale 1 (the target 1)': 'equal, nothing to do',
        },
    },
    'field_audit_blast': {
        'source_kit': 'H4EK',
        'source': {'damage_effect': (SW + r'\projectiles\damage_effects\storm_rail_gun_bolt_explosion_pve.damage_effect',
                                     H4RL + r'\projectiles\damage_effects\storm_rocket_launcher_rocket_explosion.damage_effect')},
        'target': {'damage_effect': (DM + r'\railgun_slug_blast.damage_effect', RL + r'\damage_effects\rocket_launcher_explosion.damage_effect')},
        'decisions': {
            'radius / damage (list 2: 0.61-0.8, 150)': "Original = Halo 4's own (written); Balanced = the 4a catalog rows "
                "(radius x0.8 = 0.44-0.80: the inner ratio would invert the pair)",
            'camo 0.111 / acceleration 2.292 / rider min 0 / AI stun bounds 1-0.5 / shake 4.8 / AOE core 0.72 / breaking '
            'effect 30-2-0-15-0 (list 2)': "the ratio's, written",
            'category grenade / flags (list 3)': "the rocket explosion's explosion_large (the 4a group) kept",
        },
    },

    # port_sound_refs on the built The Arbiter (2026-12-23): every sound OWN but the charge loop's lsnd
    'sound_keeps': {FX + r'\rg_charging': "the port's own charge-loop lsnd (rg_charge / rg_charge_loop), listed BORROW "
                                          "only because it sits in the effects folder (the Boltshot's / Focus Rifle's case)"},

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (1, 4)},
    'residency': {'levels': 'all', 'placements': False},
    # step 11 -- THE AI: Halo 4's own ai\generic entry for storm_rail_gun_pve (m020 #37; Halo 1's C7: the MP tag has none):
    # max firing distance 20, desired range 10-15, error 0.0393, tracking 0.95 / leading 0.7, first burst delay 1-1.25, a
    # BURST of 2.6 s every 4-6 s -- Halo 4's AI HOLDS the trigger past the charge (0.2 + 0.75) and the hold (1.5): the
    # DISCHARGE fires the slug at 2.45 s. B6 rule 1 (an AI release of a full charge fires nothing; timed holds misfire while
    # the AI turns) -- the AI's way (Halo 4's timed hold, or Halo 2's overcharge special fire) is the user's call (C3)
    # after boot 1. B6 rule 2 from the start: minimum firing range 0.5 (the slug's danger radius 0 in step 4)
    'firing_profile': {'from_game': 'Halo 4', 'from_map': r'halo4\maps\m020.map',
                       'from_weapon': SW + r'\storm_rail_gun_pve',
                       'note': 'the campaign tag storm_rail_gun_pve has the entry (C7, Halo 1)',
                       'donor_weapon': RL + r'\rocket_launcher',
                       # BOOT 1 (user: 'the Marine I traded to struggled to fire, the old charge problem'): Halo 4's timed
                       # 2.6 s hold misfires as B6's did -> B6's answer, Halo 2's own charge-AI: the Jackal's plasma-pistol
                       # OVERCHARGE special fire (mode 1, situation 1 = enemy visible, chance 1, delay 0) on every burst --
                       # the trigger held until the weapon is charged; Halo 4's 2.6 s hold stays the fallback. The
                       # player's 1.5 s hold kept (B6 also set charged time 0 -- the fallback if this is not enough)
                       'set': ['Minimum Firing Range=0.5',
                               'Special-Fire Mode=1', 'Special-Fire Situation=1',
                               'Special-Fire Chance=1.0', 'Special-Fire Delay=0.0'],
                       'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
}


# ------------------------------------------------------------------------------------------------- the charge bars
# Halo 4's storm_rail_gun_bars (128 x 128): R = B = the shape, A = the fill (bright at the bottom), clipped by
# primary_charged. Halo 2's PR gauge lights a texel while its input passes the meter map's ALPHA: the shape white with R as
# alpha; the meter white with alpha = (1 - A) x BARS_FULL_AT inside the shape, 255 outside (never lit). FULL AT THE CHARGE
# (boot 1b; was 0.667 = Halo 1's C7 'full 0.25 s before the shot', which wasted releases: the shot waits for the release)
#     python ports_h2\railgun.py --bars
BARS_FULL_AT = 0.97


def make_bars():
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import numpy as np
    from PIL import Image
    import h4_tags
    img = h4_tags.bitmap_images(SBM + 'storm_rail_gun_bars.bitmap')[0]
    a = np.asarray(img.convert('RGBA')).astype(np.float32)
    shape, fill = a[:, :, 0], a[:, :, 3]
    white = np.full(shape.shape, 255.0, np.float32)
    level = np.where(shape > 127, (1.0 - fill / 255.0) * BARS_FULL_AT * 255.0, 255.0)
    _os.makedirs(SRC, exist_ok=True)
    Image.fromarray(np.dstack([white, white, white, shape]).astype(np.uint8), 'RGBA').save(SRC + 'rg_bars_shape.png')
    Image.fromarray(np.dstack([white, white, white, np.round(level)]).astype(np.uint8), 'RGBA').save(SRC + 'rg_bars_meter.png')
    inside = level[shape > 127]
    print('   rg_bars_shape.png / rg_bars_meter.png: %d shape texels, levels %.3f..%.3f' % (
        inside.size, inside.min() / 255.0, inside.max() / 255.0))



# ------------------------------------------------------------------------------------------------- the slug's model
# Halo 4's storm_rail_gun_bolt.render_model (one mesh on `implied_root_node`, the railgun body material, a `contrail`
# marker) through h2_port_geometry's kind 'h3' reader (h3_convert, read-only use) as the slug's Halo 2 JMS on the body
# shader, then `tool render` (the shaders are found up the tree: railgun\shaders)
#     python ports_h2\railgun.py --slug
SLUG_GEO = {'kind': 'h3', 'world_rm': H4 + SW + r'\projectiles\storm_rail_gun_bolt.render_model',
            'materials': {'storm_rail_gun_default': 'railgun_body'},
            'node_names': {'implied_root_node': 'frame slug'},
            'markers': {'contrail': 'contrail'}, 'min_tris': 4}


def make_slug():
    import subprocess
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_jms
    import h2_port_geometry as G
    jm = G.h3_convert(SLUG_GEO, SLUG_GEO['world_rm'], True)
    out = _os.path.join(H2EK, 'data', _os.path.dirname(SLUG), 'render', _os.path.basename(SLUG) + '.jms')
    _os.makedirs(_os.path.dirname(out), exist_ok=True)
    h2_jms.write(out, jm)
    xs = [v.pos[0] for v in jm.verts]
    print('   %s: %d verts, %d tris, x %.2f..%.2f, nodes %s, markers %s' % (
        out, len(jm.verts), len(jm.tris), min(xs), max(xs), [n.name for n in jm.nodes], [m.name for m in jm.markers]))
    p = subprocess.run([_os.path.join(H2EK, 'tool.exe'), 'render', _os.path.dirname(SLUG)], cwd=H2EK,
                       capture_output=True, text=True, errors='replace')
    print('   tool render: %s' % ((p.stdout or '') + (p.stderr or '')).replace('\r', '\n').strip().split('\n')[-1])


if __name__ == '__main__':
    import sys as _sys
    if '--bars' in _sys.argv:
        make_bars()
    if '--slug' in _sys.argv:
        make_slug()
