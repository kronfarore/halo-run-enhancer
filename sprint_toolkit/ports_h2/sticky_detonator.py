r"""Sticky Detonator into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C8, "Step 16") -- the Halo 4 route's first ONE-HANDED
EXPLOSIVE and its first REMOTE detonation, alone (started 2026-12-23). The route: the shared notes' c1_halo4_route.md, the
RULES of C2 / C4 / C5 / C6 / C7; this file copies ports_h2/boltshot.py (the pistol) / railgun.py (the sticky slug, the
frag burst) section by section, on Halo 2's MAGNUM (one-handed, latch, one magazine, one barrel, its HUD; the Mauler's
donor; dual wield cleared) firing the PLASMA LAUNCHER bolt's clone (B6: Halo 2's sticking projectile, the Railgun's slug).

STEP 4a (user 2026-12-23; h2_sd_ttk_4a.py, reports/h2_sticky_detonator_4a.md): the PLASMA GRENADE ratio, the family rule --
the burst 500 x 120 / 250 (H2 / H4 plasma grenade free burst) = 240, explosion_small (Halo 4 _pve's group), radius x(0.75 /
0.3, 1.5 / 1.45) = 1.0 -> 2.59; the attached slot EMPTY (Halo 4's stuck victim takes the attached burst, whose top equals
the free one: sticking gives no bonus; the free burst at distance 0 IS the stuck kill); no impact damage (Halo 2's plasma
grenade has none). The HOLES by the ROCKET ratio (H2 / H4 rocket): recovery 1.0 (x0.8/0.8), magazine 1, ammo 4 / 8, reload
x5.0 s / 116 fr = 2.50 s, flight 24 -> 10 x(8/10, 20/20) = 19.2 -> 10, range 20 (x175/175), autoaim / magnetism ranges
x45/60 = 11.25 (the angles KEPT, Halo 1's rule: the H2 rocket's magnetism 0 kills the red reticle). On Legendary it costs
the Elite minor's (255 needed) and the Brute's (250) one-charge kill; Original keeps them (Halo 4's own 500).

THE DETONATION (user 2026-12-23, of three options: this, the charged pair tap / trap, a halo2.dll second press): HALO 1'S
STICK + FUSE -- the charge sticks to every material (`attach`), bursts 0.5 s after it comes to rest ('when at rest' =
stuck), energy shields (the Jackal's) and force fields DETONATE it at once (Halo 4 bounces + bursts at once), ALL damage in
the burst (Halo 1's user rule: no impact damage; Original = Halo 4's 500 + its 5 impact folded in = 505). Lost: choosing the
moment, the mid-air burst, traps, the 30 s wait. Halo 2's read (h2_trigger_barrels, tool.exe's enums): behaviours spew /
latch / latch-autofire / charge / latch-zoom / latch-rocketlauncher (no tether); overcharged action none / explode /
discharge; fuse start immediately / after first bounce / when at rest / after first bounce off any surface.

HALO 4 (H4EK, h3_weapon_values --kit h4 + the exports, 2026-12-23): ONE trigger `double-latch-tether` (barrel 0), magazine 1
(4 / 6), recovery 1.0 s, reload_empty 58 fr / reload_full 51, error 0.15 / 0..0.4, aim 4/15 8/15, melee strike_melee, no
zoom. THE CHARGE (storm_sticky_detonator_grenade_pve): 24 -> 10 wu/s over 10..15 wu, gravity 0.25, range 20, danger radius
1, impact 5 collision; FREE burst 75..500 explosion_small over 0.4 -> 2.5 (core 0.4, accel 2, AI stun radius 4, shake 6);
ATTACHED 50..500 over 0.4 -> 2.0. MP vs _pve: only the projectile (10 -> 15, 75..240 explosion_large both), abandonment
12 / 10, the pickup sound. The source is the _pve tag (every campaign map; Halo 1's pick).

THE HALO 4 SOURCE (`h4:` paths): ONE render model for world and first person, 3 nodes (b_gun root, b_sight = the flip-up
screen, b_grenade = the loaded charge), one region; materials _default (srf_char_blinn_reflection: diff + control spglrf R
+ signed normal, specular 15, diffuse 0.9) and _hud (srf_constant white: Halo 4 draws its sticky motion-sensor CUI there).
The charge: its own render model (one mesh on implied_root_node, the gun's body material).
"""
import os as _os

SD = r'objects\weapons\pistol\sticky_detonator'           # the port's folder (H2EK)
SW = r'objects\weapons\pistol\storm_sticky_detonator'      # the source's (H4EK)
MAG = r'objects\weapons\pistol\magnum'                     # the weapon donor: one-handed, latch, one magazine, its HUD
BR = r'objects\weapons\rifle\battle_rifle'                 # the graph-less world .model + hull donor (the Boltshot's)
PL = r'objects\weapons\support_high\plasma_launcher'       # B6: the sticking bolt (the Railgun's slug)
PLFX = r'effects\objects\weapons\support_high\plasma_launcher'
RL = r'objects\weapons\support_high\rocket_launcher'       # the holes' yardstick
FX = r'effects\objects\weapons\pistol\sticky_detonator'    # the reserved effects folder
H4 = 'h4:'                                                 # an H4EK path (h4_tags)
RM = H4 + SW + r'\storm_sticky_detonator.render_model'
SFP = r'objects\characters\storm_fp\weapons\pistol\fp_sticky_detonator\storm_fp_sticky_detonator'
SBM = SW + r'\bitmaps\storm_sticky_detonator_default' + '\\'
H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
NEW_HUD = r'ui\hud\bitmaps\new_hud'
HUD = r'ui\hud\sticky_detonator.new_hud_definition'
SDUI = r'ui\hud\weapons\human\sticky\bitmap' + '\\'       # Halo 4's Sticky Detonator HUD art (CUI)
SD_JMS = H2EK + r'\data' + '\\' + SD + r'\render\sticky_detonator.jms'   # the mesh the HUD art is drawn from
SRC = H2EK + r'\data' + '\\' + SD + r'\source' + '\\'                    # prepared PNGs
WP = SD + r'\sticky_detonator.weapon'
PJ = SD + r'\projectiles\sticky_charge.projectile'
CHG = SD + r'\projectiles\sticky_charge\sticky_charge'    # the charge's own model (Halo 4's grenade render model)
DM = SD + r'\damage_effects'
MAT = r'effects\materials\objects\weapons'
H4RL = r'objects\weapons\support_high\storm_rocket_launcher'   # the holes' Halo 4 twin (4b)
H4PG = r'objects\weapons\grenade\storm_plasma_grenade'         # the burst's Halo 4 twin (4b)
# Halo 4's screen: Halo 1's C8 static lit display (the user's screenshot then: a dark blue display)
SCREEN_BLUE = (0.25, 0.75, 1.0)
# the render model's 3 nodes (b_gun root) -> the port's JMS names (`tool render` strips a leading b_)
GUN = ('gun', 'sight', 'grenade')
NODES_JMS = dict(('b_' + n, 'frame ' + n) for n in GUN)
from .binary_rifle import DROP     # the Halo 4 FP skeleton less what Halo 2's arms lack (every storm_fp graph's rig)
# Halo 4's sound events (Halo 1's C8 HIRC reading): the player fire's 20 layers, the projectile bank's nonplayer burst
SFIRE = 'play_weapons_storm_sticky_detonator_player_fire'
SEXPL = 'play_proj_storm_sticky_detonator_nonplayer_explosion@proj_sticky_detonator'


PORT = {
    'order': 20,
    'wave': 'C8',
    'name': 'Sticky Detonator',
    'source': 'Halo 4',
    'status': 'done',
    'source_tag': SW + r'\storm_sticky_detonator_pve',
    'reservations': {
        'message_prefix': 'sd2',
        'glyph': 0xE151,
        'weapon_dir': SD,
        'effects_dir': FX,
        'fp_graph': r'weapons\pistol\fp_sticky_detonator\fp_sticky_detonator',
        'hud': r'ui\hud\sticky_detonator',
        'hud_bitmap_prefix': 'sticky_detonator_',
        'sound_dir': r'sound\weapons\sticky_detonator_port',
    },
    'donor': {'weapon': MAG + r'\magnum', 'message_prefix': 'mp',
              'why': ("Halo 2's MAGNUM (the Mauler's donor): one-handed, latch, ONE magazine (12 -> 1) and ONE barrel -- all a "
                      "stick + fuse needs; its HUD (a round meter) and messages; 'can be dual wielded' CLEARED (Halo 4 has no "
                      "dual wield); 3P label pistol / hp -> pistol / pp (the Boltshot's: every Covenant species and the "
                      "Chief hold pp). The phase-0 proposal (the Brute Shot) is two-handed. The charge = the PLASMA "
                      "LAUNCHER bolt's clone (B6's sticking bolt, the Railgun's slug) with its own model; the burst the "
                      "bolt's explosion clone (explosion_small, the 4a group), the frag grenade's look (Halo 4's burst is a "
                      "human fireball, C7's rule)")},
    'yardstick': {
        'pick': 'Plasma Grenade',
        'reason': ("user, step 4a 2026-12-23 (reports/h2_sticky_detonator_4a.md, h2_sd_ttk_4a.py): the PLASMA GRENADE ratio "
                   "(the family rule, the provisional) -- burst 500 x 120/250 = 240 explosion_small, radius x(0.75/0.3, "
                   "1.5/1.45) = 1.0 -> 2.59, attached slot empty, no impact damage; the holes by the ROCKET ratio (recovery "
                   "1.0, magazine 1, ammo 4 / 8, reload 2.50 s = x1.293 on the anims, flight 19.2 -> 10, range 20, autoaim / "
                   "magnetism ranges 11.25 with Halo 4's angles kept). ORIGINAL = Halo 4's own 505 (500 + the 5 impact "
                   "folded in, Halo 1's user rule: all damage in the burst). Legendary: Elite minor / Brute 2 charges "
                   "Balanced (1 Original). Not taken: the plasma grenade by the STUCK kill (742.9 on a stuck victim), the "
                   "Rocket ratio (416.7), the Fuel Rod ratio (750), Halo 4's own as Balanced"),
        'candidates': {
            'provisional': 'Plasma Grenade + Rocket Launcher for the holes',
            'alternatives': ['Rocket Launcher', 'Flak Cannon'],
            'direct': 'none',
            'peers': ['Brute Shot', 'Rocket Launcher', 'Flak Cannon'],
            'why': '1-round double-latch-tether, arcing sticky explosive; no tether in H2 (stick + fuse, as H1)',
        },
    },

    # step 1 -- h2_port_geometry.py kind 'h3' with `h4:` paths: Halo 4's ONE render model is world AND first person, on its
    # OWN 3-node skeleton (b_gun root; b_sight the flip-up screen, b_grenade the loaded charge). One region. Markers:
    # primary_trigger (the charge's start; copied as the flash's `muzzle_flash`: C6 -- put at the muzzle and CALIBRATE, no
    # blind lift), left_hand / left_hand_elite (one-handed: the Boltshot kept them). Halo 4's `flashlights` /
    # magazine_marker / stow / right_hand markers dropped (C2: a gun flashlight marker is harmless either way)
    'geometry': {
        'kind': 'h3',
        'world_rm': RM, 'fp_rm': RM,
        'data_dir': SD,
        'world': 'sticky_detonator', 'fp': 'fp_sticky_detonator',
        'materials': {'storm_sticky_detonator_default': 'sticky_detonator_body',
                      'storm_sticky_detonator_hud': 'sticky_detonator_screen'},
        'world_permutation': 'base', 'world_region': 'gun',       # the BR .model's variants (the Boltshot's / Mauler's)
        'node_names': NODES_JMS,
        'markers': {'primary_trigger': 'primary_trigger',
                    'left_hand': 'left_hand', 'left_hand_elite': 'left_hand_elite'},
        'marker_copies': {'muzzle_flash': ('primary_trigger', (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))},
        # C5 RULE (Halo 4's shot marker can sit INSIDE the gun): primary_trigger at JMS x 4.47 = the BASE of the loaded
        # charge (b_grenade's mesh spans x 4.41 .. 10.71, centred on the marker's line) -> both markers 6.24 cm forward to
        # the charge's front face, world and FP: the flash and the light are drawn there; the shot leaves from it
        'marker_offsets': {'primary_trigger': ((0.0624, 0.0, 0.0), (0.0624, 0.0, 0.0)),
                           'muzzle_flash': ((0.0624, 0.0, 0.0), (0.0624, 0.0, 0.0))},
        'muzzle_drop': 0.0,
        'ground_point': {'rot': (0.7071068883, -1.8e-09, -7.42e-08, -0.7071067095)},   # the SMG's (the Boltshot's)
        'render': ['sticky_detonator', r'sticky_detonator\fp_sticky_detonator'],
        'fine_weld': True,
    },

    # step 2 -- kind 'h3' with `h4:` bitmaps. THE BODY: Halo 4's own colour map (1024 x 1024 -> 512) with the CONTROL map's R
    # (specular) as its alpha = Halo 2's env mask (the Storm Rifle's / Railgun's), on the SMG's bare-metal shader (C2-C7's
    # UNSC body); the SIGNED DXN normal map ('bump_snorm'). THE SCREEN (srf_constant white: Halo 4's live CUI display) =
    # Halo 1's C8 static lit blue on the additive indicator (plasma_illum: the Grenade Launcher's LCD, the Railgun's screen)
    #     python ports_h2\sticky_detonator.py --screen        (SRC sd_screen.png)
    'textures': {
        'kind': 'h3',
        'rel': SD + r'\bitmaps',
        'shaders_dir': SD + r'\shaders',
        'bump_gain': 1.0,
        'bitmaps': [(H4 + SBM + 'storm_sticky_detonator_diff.bitmap', 'sticky_detonator', r'objects\weapons\rifle\smg\bitmaps\smg',
                     ('alpha_from', H4 + SBM + 'storm_sticky_detonator_control.bitmap', 0), (512, 512)),
                    (H4 + SBM + 'storm_sticky_detonator_normal.bitmap', 'sticky_detonator_bump',
                     r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'bump_snorm', (512, 512)),
                    (SRC + 'sd_screen.png', 'sticky_detonator_screen', r'objects\weapons\rifle\shotgun\bitmaps\illum_sights',
                     'color', None)],
        'shaders': [
            ('sticky_detonator_body', r'objects\weapons\rifle\smg\shaders\smg_bare_metal', {
                r'objects\weapons\rifle\smg\bitmaps\smg_bump_active_camo': SD + r'\bitmaps\sticky_detonator_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg_bump': SD + r'\bitmaps\sticky_detonator_bump',
                r'objects\weapons\rifle\smg\bitmaps\smg': SD + r'\bitmaps\sticky_detonator'}),
            ('sticky_detonator_screen', r'objects\weapons\fixed\plasma_cannon\shaders\plasma_illum',
             {r'objects\weapons\fixed\plasma_cannon\bitmaps\plasma_cannon': SD + r'\bitmaps\sticky_detonator_screen'}),
        ],
        'report_rows': [(SD + r'\bitmaps\sticky_detonator_bump', 'the port'),
                        (r'objects\weapons\rifle\smg\bitmaps\smg_bump', 'Bungie SMG')],
    },

    # step 3 -- h2_port_weapon.py: the MAGNUM's weapon (one-handed, latch, one magazine, one barrel, its HUD) with the BR's
    # graph-less .model (the Boltshot's / Mauler's: the magnum's names a graph for its slide). THE CHARGE = the PLASMA
    # LAUNCHER bolt's clone (B6: Halo 2's attach responses with 'only against units' cleared, fuse 'when at rest' = stuck;
    # the Railgun's slug) with its OWN model (Halo 4's storm_sticky_detonator_grenade render model, `--charge`); its BURST
    # the FRAG GRENADE explosion's damage clone (explosion_small = Halo 4 _pve's group and the 4a's; a human fireball's hit
    # flash, not the plasma bolt's), its attached slot an own ZERO burst (Halo 4's stuck victim takes the same top as the
    # free burst: no bonus -- Halo 2 adds an attached burst to the free one, B6), its impact an own ZERO (all damage in the
    # burst: Halo 1's user rule). THE LOOK (C7: a source's burst may be another weapon's -- Halo 4's sgl_* burst is a
    # fireball + frag sparks / lens + smoke): the burst = Halo 2's frag-grenade airborne detonation (both slots, Halo 4 uses
    # one effect for both), the impacts per material = the frag's material effects, the stick = the sniper bullet's hit
    # (the Railgun's), the flight = the frag's smoke trail + the bolt's light (Halo 4: smoke trail, glow, lens flare). The
    # FIRE = the BRUTE SHOT's grenade launch (Halo 4's sgl_firing: round flash, long soft flash, fiery sparks, muzzle smoke
    # -- check 10) with its muzzle light; the magnum's fire throws casings (the Boltshot's check-10 trap)
    'weapon': {
        'weapon': WP,
        'clones': [(MAG + r'\magnum.weapon', WP),
                   (BR + r'\battle_rifle.model', SD + r'\sticky_detonator.model'),
                   (PL + r'\projectiles\plasma_launcher_bolt.projectile', PJ),
                   (RL + r'\projectiles\rocket\rocket.model', CHG + '.model'),
                   (r'objects\weapons\grenade\frag_grenade\damage_effects\frag_grenade_explosion.damage_effect',
                    DM + r'\sticky_charge_burst.damage_effect'),
                   (PL + r'\damage_effects\plasma_launcher_attached_explosion.damage_effect', DM + r'\sticky_charge_attached.damage_effect'),
                   (PL + r'\damage_effects\plasma_launcher_impact.damage_effect', DM + r'\sticky_charge_impact.damage_effect'),
                   (MAG + r'\damage_effects\magnum_trigger.damage_effect', DM + r'\sticky_detonator_trigger.damage_effect'),
                   (MAT + r'\magnum.material_effects', FX + r'\sticky_detonator.material_effects'),
                   (r'effects\objects\weapons\support_low\brute_shot\firing.effect', FX + r'\sticky_detonator_fire.effect'),
                   (r'effects\objects\weapons\support_low\brute_shot\muzzle_flash.light', FX + r'\sticky_detonator_muzzle_flash.light'),
                   (PLFX + r'\bolt.light', FX + r'\sticky_charge.light'),
                   (r'effects\impact\explosion_small\frag_grenade\airborne_detonation.effect', FX + r'\sticky_charge_burst.effect'),
                   (MAT + r'\frag_grenade.material_effects', FX + r'\sticky_charge_burst.material_effects'),
                   # the STICK: the Plasma Launcher bolt's stuck effect (a sound, a light, a glow decal, a smoke wisp) --
                   # its sound Halo 4's stick (step 10), its light the charge's own red one, its glow decal recoloured red
                   # (Halo 4: the stuck charge glows red, projectile_active). First build: the sniper bullet's hit (the
                   # Railgun's) had no sound part for Halo 4's stick
                   (PLFX + r'\bolt_stuck.effect', FX + r'\sticky_charge_stuck.effect'),
                   (r'effects\decals\bullet_holes\plasma_grenade_glow.decal', FX + r'\sticky_charge_glow.decal'),
                   # BOOT 1 (user: 'it does have plasma grenade effects left ... the red glow persists after detonation ...
                   # plasma scorch marks'): the stuck effect's own light outlives the charge and its glow decal lasts 1.75 s
                   # -> both made invisible (a black light, a black additive decal: step 4); its additive plasma wisp ->
                   # the sniper hit's spark (the Railgun's physical stick); the charge's own red light dies with it
                   # (a lens-less light: the plasma grenade's charge light carries its blue lens flare; the first build's red
                   # stuck light had duration 0 -- it never died with the charge)
                   (r'effects\generic_lights\muzzle_flash.light', FX + r'\sticky_charge_stuck.light'),
                   (r'effects\objects\weapons\grenade\frag_grenade\smoke_trail.effect', FX + r'\sticky_charge_trail.effect'),
                   (PLFX + r'\pl_projectile.sound_looping', FX + r'\sd_projectile.sound_looping'),
                   (PLFX + r'\bolt.contrail', FX + r'\sticky_charge.contrail')],
        'wiring': [
            (WP, 'hlmt', MAG + r'\magnum', SD + r'\sticky_detonator', 'world model'),
            (SD + r'\sticky_detonator.model', 'mode', BR + r'\battle_rifle', SD + r'\sticky_detonator',
             'the world render model (it and the collision pool ONE path)', {'nth': 0}),
            (SD + r'\sticky_detonator.model', 'coll', BR + r'\battle_rifle', SD + r'\sticky_detonator', 'the hull (step 5)'),
            (WP, 'mode', MAG + r'\fp_magnum\fp_magnum', SD + r'\fp_sticky_detonator\fp_sticky_detonator',
             'first person model, Master Chief', {'nth': 0}),
            (WP, 'mode', MAG + r'\fp_magnum\fp_magnum', SD + r'\fp_sticky_detonator\fp_sticky_detonator',
             'first person model, Dervish (one model)', {'nth': 0}),
            (WP, 'jmad', r'objects\characters\masterchief\fp\weapons\pistol\fp_magnum\fp_magnum',
             r'objects\characters\masterchief\fp\weapons\pistol\fp_sticky_detonator\fp_sticky_detonator',
             "Master Chief FP graph: Halo 4's own"),
            (WP, 'jmad', r'objects\characters\dervish\fp\weapons\pistol\fp_magnum\fp_magnum',
             r'objects\characters\dervish\fp\weapons\pistol\fp_sticky_detonator\fp_sticky_detonator',
             "Dervish FP graph: Halo 4's, re-posed"),
            (WP, 'foot', MAT + r'\magnum', FX + r'\sticky_detonator', 'material effects (the weapon: drops)'),
            (WP, 'nhdt', r'ui\hud\magnum', r'ui\hud\sticky_detonator', 'its own HUD (step 7)'),
            (WP, 'ligh', r'effects\objects\weapons\pistol\magnum\muzzle_flash', FX + r'\sticky_detonator_muzzle_flash',
             "the muzzle light (the Brute Shot's)"),
            (WP, 'proj', MAG + r'\projectiles\magnum_bullet', PJ[:-len('.projectile')], 'the charge'),
            (WP, 'effe', r'effects\objects\weapons\pistol\magnum\fire_bullet', FX + r'\sticky_detonator_fire',
             "firing effect (the Brute Shot's launch)"),
            (WP, 'jpt!', MAG + r'\damage_effects\magnum_trigger', DM + r'\sticky_detonator_trigger', 'firing damage'),
            # Halo 4's Sticky Detonator swings strike_melee on every hit (the magnum's third is smash_melee)
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee', r'objects\weapons\damage_effects\strike_melee',
             "3rd melee: Halo 4's strike"),
            (WP, 'jpt!', r'objects\weapons\damage_effects\smash_melee_response',
             r'objects\weapons\damage_effects\strike_melee_response', "3rd melee response: Halo 4's strike"),
            # the charge (the Plasma Launcher bolt's clone)
            (PJ, 'hlmt', r'objects\weapons\grenade\plasma_grenade\plasma_grenade', CHG, "the charge's own model (Halo 4's)"),
            (CHG + '.model', 'mode', RL + r'\projectiles\rocket\rocket', CHG, "its render model (`--charge`)"),
            # (B6's three `bolt` references -- material effects, light, contrail -- pool ONE path: each by nth)
            (PJ, 'foot', PLFX + r'\bolt', FX + r'\sticky_charge_burst', "impact material effects (the frag grenade's)", {'nth': 0}),
            (PJ, 'ligh', PLFX + r'\bolt', FX + r'\sticky_charge', 'its light (Halo 4: the charge glows)', {'nth': 0}),
            (PJ, 'cont', PLFX + r'\bolt', FX + r'\sticky_charge', 'its trail', {'nth': 0}),
            (PJ, 'effe', PLFX + r'\bolt_armed', FX + r'\sticky_charge_trail', "the flight effect (the frag's smoke trail)"),
            (PJ, 'lsnd', PLFX + r'\pl_projectile', FX + r'\sd_projectile', 'flight loop'),
            (PJ, 'effe', PLFX + r'\bolt_stuck', FX + r'\sticky_charge_stuck', "the stick (the bolt's stuck effect, the port's own)"),
            (FX + r'\sticky_charge_stuck.effect', 'deca', r'effects\decals\bullet_holes\plasma_grenade_glow', FX + r'\sticky_charge_glow',
             "the stuck glow decal (recoloured red, step 4)"),
            (FX + r'\sticky_charge_stuck.effect', 'ligh', r'effects\objects\weapons\grenade\plasma_grenade\plasma_grenade_charge',
             FX + r'\sticky_charge_stuck', "the stuck light: an own BLACK light (boot 1: it outlived the burst)"),
            (FX + r'\sticky_charge_stuck.effect', 'prt3', r'effects\generic\smoke\smoke_wispy_small_additive',
             r'effects\generic\sparks\flash_h_generic', "the plasma wisp -> the sniper hit's spark (boot 1)"),
            (PJ, 'effe', PLFX + r'\detonation_airborne', FX + r'\sticky_charge_burst', "the burst (airborne: the frag's)"),
            (PJ, 'effe', PLFX + r'\detonation', FX + r'\sticky_charge_burst', "the burst (ground: the same, as Halo 4)"),
            (PJ, 'jpt!', PL + r'\damage_effects\plasma_launcher_explosion', DM + r'\sticky_charge_burst', 'the burst (505)'),
            (PJ, 'jpt!', PL + r'\damage_effects\plasma_launcher_attached_explosion', DM + r'\sticky_charge_attached',
             'the attached slot: a ZERO burst'),
            (PJ, 'jpt!', PL + r'\damage_effects\plasma_launcher_impact', DM + r'\sticky_charge_impact', 'the impact: ZERO'),
        ],
        # THE 3P LABEL: the magnum's pistol / hp -> pistol / pp (the Boltshot's: every Covenant species and the Chief hold pp)
        'string_ids': {'hp': 'pp'},
        'string_ids_done': ('weapon name', 'pp'),
        'shared': [(r'objects\weapons\damage_effects\strike_melee(_response)', "every pistol's melee (Halo 4: strike_melee)"),
                   (r'objects\powerups\pistol_ammo\pistol_ammo', "the magnum's ammo pickup item (unused in campaign)"),
                   (r'objects\weapons\grenade\plasma_grenade\damage_effects\plasma_grenade_boarding_explosion', "the bolt's boarding burst (B6's)"),
                   (r'effects\impact\explosion_small\plasma_grenade\bounce', "the bolt's bounce effects (B6's)")],
    },

    # step 4 -- h2_port_numbers.py: Halo 4's OWN numbers (the ORIGINAL; Balanced = the 4a ratios in the catalog), read from
    # out\h4_export (the _pve weapon, the _pve charge, its burst)
    'numbers': {
        'numbers': [
            # 'can be dual wielded' CLEARED (the magnum's weapon flags 4194304; Halo 4 has no dual wield)
            (WP, 'flags', '', 0, 2, 0),
            # THE MAGAZINE: Halo 4's 1 (4 / 6); reload time 0 = the FP animation drives it (the DMR's rule)
            (WP, 'rounds loaded maximum', 'magazines', 0, 0, 1),
            (WP, 'rounds reloaded', 'magazines', 0, 0, 1),
            (WP, 'rounds total initial', 'magazines', 0, 0, 4),
            (WP, 'rounds total maximum', 'magazines', 0, 0, 6),
            # THE BARREL: recovery 1.0 (a latch: one charge a press, the recovery the pace); the cone Halo 4's 0.15 / 0..0.4
            # on the SINGLE-wield copy (nth 1; minimum error a zero run: the Mauler's anchor on projectiles per shot)
            (WP, 'fire recovery time', 'barrels', 0, 0, 1.0),
            (WP, 'minimum error', 'barrels', 0, 1, 0.15, {'anchor': ('projectiles per shot', 6)}),
            (WP, 'error angle', 'barrels', 0, 1, [0.0, 0.4]),
            # AIM: Halo 4's mode block (unzoomed): autoaim 4 / 15, magnetism 8 / 15 (nth 1: the live pair)
            (WP, 'autoaim angle', '', 0, 0, 4.0),
            (WP, 'autoaim range', '', 0, 0, 15.0),
            (WP, 'magnetism angle', '', 0, 1, 8.0),
            (WP, 'magnetism range', '', 0, 1, 15.0),
            # the FP position lives in fp_anims model_offset (the DMR's rule): the weapon field 0
            (WP, 'first person weapon offset', '', 0, 0, [0.0, 0.0, 0.0]),
            # THE SHOT START (C2 / C5 RULE, from the start): the barrel's first person offset at the TIP -- the posed
            # primary_trigger (h2_fp_marker_pose, model_offset 0, both species, idle / posing: the charge's front face after
            # step 1's 6.24 cm move) = view 0.321 / -0.050 / -0.008 (the magnum's 0 / 0 / 0); BOOT 1's 3 units down -> -0.038
            (WP, 'first person offset', 'barrels', 0, 0, [0.321, -0.05, -0.038],
             {'anchor': ('illumination recovery time', -52)}),   # a zero run: h2_field_anchor (the Suppressor's)
            # THE CHARGE (the Plasma Launcher bolt's clone): Halo 4's 24 -> 10 wu/s over 10..15 wu, gravity 0.25 (air and
            # water), range 20; THE FUSE (user's detonation pick): 0.5 s 'when at rest' (B6's, kept: stuck = at rest),
            # arming 0 (B6's 1.0 would hold the burst); danger radius 0 (B6 rule 2, kept from the clone)
            (PJ, 'initial velocity', '', 0, 0, 24.0),
            (PJ, 'final velocity', '', 0, 0, 10.0),
            (PJ, 'acceleration range', '', 0, 0, [10.0, 15.0]),
            (PJ, 'air gravity scale', '', 0, 0, 0.25),
            (PJ, 'water gravity scale', '', 0, 0, 0.25),
            (PJ, 'maximum range', '', 0, 0, 20.0),
            (PJ, 'timer', '', 0, 0, [0.5, 0.5]),
            (PJ, 'arming time', '', 0, 0, 0.0),
            # THE BURST (the frag explosion's clone, explosion_small): Halo 4's 75..500 + the 5 impact folded in (Halo 1's
            # user rule: all damage in the burst) = 80..505 over 0.4 -> 2.5, acceleration 2 (AOE core / AI stun radius: 4b below)
            (DM + r'\sticky_charge_burst.damage_effect', 'damage lower bound', '', 0, 0, 80.0),
            (DM + r'\sticky_charge_burst.damage_effect', 'damage upper bound', '', 0, 0, [505.0, 505.0]),
            (DM + r'\sticky_charge_burst.damage_effect', 'radius', '', 0, 0, [0.4, 2.5]),
            (DM + r'\sticky_charge_burst.damage_effect', 'instantaneous acceleration', '', 0, 0, 2.0),
            # THE ATTACHED SLOT and THE IMPACT: zero (Halo 4's stuck victim gets the free burst's top; no impact damage)
            ] + [(DM + '\\' + t + '.damage_effect', f, '', 0, 0, v)
                 for t in ('sticky_charge_attached', 'sticky_charge_impact')
                 for f, v in (('damage lower bound', 0.0), ('damage upper bound', [0.0, 0.0]),
                              ('radius', [0.0, 0.0]), ('AOE core radius', 0.0), ('instantaneous acceleration', 0.0))] + [
            # THE LIGHTS (C6 RULE: a cloned light is in no audit -- Halo 4's own from the start). Halo 4's fx cheap_lights,
            # `color` function BGRA: sgl_firing 6b d8 ff = (1, 0.847, 0.42) -> the MUZZLE light (the Brute Shot's);
            # parts\projectile_active 00 00 fa = (0.98, 0, 0) RED -> the CHARGE light (B6's blue bolt light)
            (FX + r'\sticky_detonator_muzzle_flash.light', 'diffuse upper bound', '', 0, 0, [1.0, 0.847, 0.42]),
            (FX + r'\sticky_detonator_muzzle_flash.light', 'specular upper bound', '', 0, 0, [1.0, 0.847, 0.42]),
            (FX + r'\sticky_charge.light', 'diffuse upper bound', '', 0, 0, [0.98, 0.0, 0.0]),
            (FX + r'\sticky_charge.light', 'specular upper bound', '', 0, 0, [0.98, 0.0, 0.0]),
            # the TRAIL (B6's cyan plasma contrail) -> Halo 4's flaming tracer (sgl_tracer's second profile: BGRA 10 4b ef =
            # 0.937, 0.294, 0.063); its grey wispy smoke = the frag smoke-trail effect (step 3)
            (FX + r'\sticky_charge.contrail', 'color lower bound', 'point states', 0, 0, [1.0, 0.937, 0.294, 0.063]),
            (FX + r'\sticky_charge.contrail', 'color upper bound', 'point states', 0, 0, [1.0, 0.937, 0.294, 0.063]),
            # the STUCK glow decal (the plasma grenade's additive cyan glow, 0.50 / 0.95 / 1 .. 0.61 / 0.85 / 1) -> Halo 4's red
            # BOOT 1 (user: the red glow persists after the burst, plasma scorch marks): the additive glow decal BLACK (adds
            # nothing) and the stuck effect's light black (first build: both Halo 4's red)
            (FX + r'\sticky_charge_glow.decal', 'color lower bounds', '', 0, 0, [0.0, 0.0, 0.0]),
            (FX + r'\sticky_charge_glow.decal', 'color upper bounds', '', 0, 0, [0.0, 0.0, 0.0]),
            (FX + r'\sticky_charge_stuck.light', 'diffuse upper bound', '', 0, 0, [0.0, 0.0, 0.0]),
            (FX + r'\sticky_charge_stuck.light', 'specular upper bound', '', 0, 0, [0.0, 0.0, 0.0]),
            # step 4b (port_field_audit --port h2:sticky_detonator, 2026-12-24; out\sd2_4b.txt). List 2, the ratio Halo 4 sticky /
            # its Halo 4 yardstick x the Halo 2 one (fields no card covers: written outright, Halo 1's C7 close-out rule, the
            # Railgun's): weapon active camo ding 0.75 x 1/1, illumination recovery 0.1 x 0.2/0.2 = 0.1, AI scariness (list 4:
            # the source pair agrees at 5) -> the H2 rocket's 12; the charge's material effect radius 0.35 x 0.1/0.1; the
            # burst's AOE core 0.4 x 0.75/0.25 = 1.2, AI stun radius 4 x 3.5/3.6 = 3.889, shake radius 6 x 8/4.35 = 11.034.
            # List 5: the H2 plasma grenade's 'AI must use ballistic aiming' (flags 2) -> on (the Brute Shot AI's arc needs
            # it; the bolt clone has 'oriented along velocity' alone)
            (WP, 'active camo ding', '', 0, 0, 0.75),
            (WP, 'illumination recovery time', 'barrels', 0, 0, 0.1),
            (WP, 'AI scariness', '', 0, 0, 12.0),
            (PJ, 'material effect radius', '', 0, 0, 0.35),
            (PJ, 'flags', '', 0, 1, 3),                      # oriented along velocity + AI must use ballistic aiming
            (DM + r'\sticky_charge_burst.damage_effect', 'AOE core radius', '', 0, 0, 1.2),
            (DM + r'\sticky_charge_burst.damage_effect', 'AI stun radius', '', 0, 0, 3.888889),
            (DM + r'\sticky_charge_burst.damage_effect', 'shake radius', '', 0, 0, 11.034483),
            # THE HUD (step 7 -- run this step after a HUD rebuild): B4 RULE 4 from the start -- the magnum's `low clip
            # cutoff` 3 would warn a 1-round magazine always -> 0 (an EMPTY magazine only: the reload); `low ammo cutoff`
            # 12 of the magnum's 60 -> 1 of the port's 6 (12 x 6 / 60 = 1.2, rounded down; the Railgun's way)
            (HUD, 'low clip cutoff', '', 0, 0, 0),
            (HUD, 'low ammo cutoff', '', 0, 0, 1),
            # the magnum HUD's HEADSHOT (widget 7, [Y] autoaim-headshot) and WEAK-SPOT (8, [Y] autoaim-vulnerable)
            # indicators inside the crosshair: an explosive has neither -- each widget's [N] condition = its own [Y] one,
            # never shown (the Mauler's / Flamethrower's rule; the same widget order)
            (HUD, '[N] extra flags', 'bitmap widgets', 8, 0, 25),
            (HUD, '[N] extra flags', 'bitmap widgets', 7, 0, 4, {'anchor': ('[Y] extra flags', 8)}),
        ],
        'skipped': [
            ("barrel rate (Halo 4's 30/s)", "the magnum's 0 kept: a latch fires one charge a press, the recovery is the pace"),
            ('reload time', "the FP animation drives it: the magnum's tag field is 0 already (h2_port_numbers cannot pin a zero)"),
            ("the dual-wield error (nth 0)", "dual wield cleared: never read"),
        ],
    },

    # step 5 -- h2_port_collision.py: the BATTLE RIFLE's authored hull (its .model is the port's, the Boltshot's) on the
    # port's own world skeleton, FITTED to the pistol (the BR is ~3x its length: the 1.25 clamp would leave the hull far
    # past the gun)
    'collision': {
        'donor': BR + r'\battle_rifle',
        'port': SD + r'\sticky_detonator',
        'src': r'battle_rifle\collision\battle_rifle_collision.jms',
        'out': SD + r'\collision\sticky_detonator.jms',
        'port_render_jms': SD + r'\render\sticky_detonator.jms',
        'donor_render_jms': r'battle_rifle\render\battle_rifle_L5.jms',
        'max_growth': 1.25,
        'nodes_from_render': True,
        'fit': True,
    },

    # step 7 -- the HUD: a clone of the MAGNUM's (the donor's; dual-shaped -- its dual widgets idle once dual wield is
    # cleared, the Mauler's / Boltshot's). THE METER: Halo 4's own `ammo_sticky` (the CUI's charge icon, decodes 114 x 48,
    # ink 108 x 42 -- C4 RULE: pip_w from the decoded sprite) as the ONE tick on the magnum meter's 198 x 28 canvas
    # (Halo 1's C8: its own charge icon, the user's generic-meter audit). The plate from the port's mesh; Halo 4's crosshair
    'meter': {
        'donor_meter': NEW_HUD + r'\meters\magnum_meter',
        'rel': NEW_HUD + r'\meters',
        'name': 'sticky_detonator_meter',
        'donor_hud': r'ui\hud\magnum',
        'port_hud': r'ui\hud\sticky_detonator',
        'weapon': WP,
        'rounds': 1, 'rows': 1,
        'canvas': (198, 28), 'tick_w': 67,
        'tick_art': {'h3': (H4 + SDUI + 'ammo_sticky', 0), 'h': 26, 'pip_w': 108},
        'backpack': NEW_HUD + r'\backpack_weapons',
        'backpack_port': NEW_HUD + r'\sticky_detonator_backpack',
        'backpack_size': (62, 30),
        # BOOT 1 (user: 'the backup icon is drawn too large', beside the carbine's): Bungie's icons sit inside the 62 x 30
        # canvas (the magnum's ink 31 x 24) -> drawn at 42 x 20 and centred (NEW h2_port_meter opt-in, bde38d3b)
        'backpack_ink': (42, 20),
        'model_3p': SD_JMS,
        'preview': 'sticky_detonator_meter_preview.png',
    },
    'hud_plate': {
        'rel': NEW_HUD + r'\backgrounds',
        'donor': NEW_HUD + r'\backgrounds\magnum_bkd',
        'other': NEW_HUD + r'\backgrounds\smg_bkd',        # the other dual plate: same 8 shapes (the Mauler's / Boltshot's)
        'name': 'sticky_detonator_bkd',
        'hud': r'ui\hud\sticky_detonator',
        'model_3p': SD_JMS,
        'fallback_box': (105, 191, 5, 34),
        'stretch': 1.4,
        'all_images': {'dim': {4: 0, 5: 1, 6: 2, 7: 3}},
    },
    # Halo 4's crosshair, read off its CUI (Halo 1's C8: sticky_launcher.cui_screen at rest, the user's idle screenshot):
    # img_circle 64 x 64 units at (-32, -34) -- the open-bottomed ring, centre (0, -2) -- and sticky_lines 21 x 31 at
    # (-11, -2) -- the bar + two brackets below the centre; both opacity 1. The armed look (a side bracket + the charge
    # icon) is not reproduced: Halo 2's HUD inputs carry no charge state (B6 rule 6) and the charge bursts 0.5 s after it
    # sticks. SIZE: C1's px_per_unit 1.343
    'reticle': {
        'rel': NEW_HUD + r'\crosshairs',
        'donor': NEW_HUD + r'\crosshairs\hud_reticles',
        'donor_sequence': 8,                 # the magnum's fullscreen crosshair (the Mauler's / Boltshot's)
        'name': 'sticky_detonator_reticle',
        'hud': r'ui\hud\sticky_detonator',
        'px_per_unit': 1.343,
        'canvas': 96,
        'h4_art': r'ui\hud\weapons\human\sticky\bitmap',
        'layout': [('img_circle', -32, -34, 64, 64, False, False, 1.0),
                   ('sticky_lines', -11, -2, 21, 31, False, False, 1.0)],
        'preview': 'sticky_detonator_reticle_preview.png',
    },

    # step 8 -- the pickup icon at the reserved U+E151 by the H2 ICON RULE (untinted: white lines over a grey body), and the
    # messages (the magnum's mp_* -> sd2_*; 'a Magnum' -> 'a Sticky Detonator'). The box hugs the gun (the Mauler's rule:
    # 17.4 x 8.3 cm -> ~130 px wide at Bungie's 62 px height)
    'glyph': {
        'box': (136, 62),
        'model_3p': SD_JMS,
        'tif': 'sticky_detonator_h2_glyph.tif',
        'colour': (255, 255, 255),
        'style': {'line': (255, 255, 255), 'body': (153, 153, 153), 'min_line': 14},   # the DMR's (a dense H4 mesh)
    },
    'messages': {
        'donor_prefix': 'mp', 'donor_icon': '&magnum',
        'donor_name': 'Magnum', 'port_name': 'Sticky Detonator',
        'names': [('a Magnum', 'a Sticky Detonator'), ('Magnum', 'Sticky Detonator')],
        'weapon': WP,
    },

    # step 9 -- h2_port_fp_anims.py kind 'h4' (C1-C7's route): Halo 4's OWN FP animations (the Foundry dump
    # out\h4_fp\storm_fp_sticky_detonator.json, Halo 1's C8: 27 animations, 83 bones), the arms RE-SOLVED onto Halo 2's
    # masterchief, the Dervish at the CHIEF'S wrist with C5's finger_from (C6 RULE); C2's pin_base; C7's overlay_resolve
    # from the start. SEEDED from Bungie's H2 PLASMA PISTOL graphs (the Boltshot's: one-handed, 15 sound slots both species
    # -- C6 RULE, count the seed's slots: Halo 4 cues 8 sounds here). Halo 4: fire_1 var1 30 (the shot; the screen opens at
    # frame 10), fire_2 18 (the DETONATE press: trigger @0, the screen closes @15), idle 99 / idle_empty 99, ready 21,
    # put_away 4, melee_strike_1 36 / _2 37, reload_empty 58 (primary keyframe 24) / reload_full 51, throw_grenade 44,
    # posing var1 124 / var2 99, moving 20 / look 9 (overlays), ammunition (replacement, 2 fr), screen_open (overlay).
    # STICK + FUSE in first person (Halo 1's C8): fire_1 = fire_1 + fire_2 (the shot, the screen up, the press at 1.0 s --
    # ~ where a 24 wu/s charge sticks at 10 wu and bursts 0.5 s later -- the screen down). Not reproduced: idle_empty (Halo
    # 2 has no empty idle), ready_initial, sprint / jump / land / fall / acceleration_screens (no Halo 2 slot)
    'fp_anims': {
        # BOOT 1 (user: 'lower the first person by 3 units') -> z -0.03; the shot start re-measured after it (C5)
        'model_offset': (0.0, 0.0, -0.03),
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
                # the shot + the detonate press (`then`: fire_2's 18 frames appended once)
                ('first_person:fire_1:var1', 'first_person:fire_1:var1', {'then': 'first_person:fire_2', 'frames': 48}),
                # C6 RULE (`cut` + a long end_into for an animation that still moves at its end): Halo 4 blends the
                # reload from its allow-interruption frame 48 and the melees from 28 -> held there, bent into idle
                ('first_person:reload_empty', 'first_person:reload_empty', {'cut': (48, 60)}),
                ('first_person:reload_full', 'first_person:reload_full'),
                ('first_person:melee_strike_1', 'first_person:melee_strike_1', {'cut': (28, 40)}),
                ('first_person:melee_strike_2', 'first_person:melee_strike_2', {'cut': (28, 40)}),
                ('first_person:throw_grenade', 'first_person:throw_grenade'),
                # THE EMPTY GUN (user 2026-12-23, 'build the ammunition anim'; boots 1 / 1b / 1c; user 2026-12-24: DROPPED):
                # Halo 2's first_person:ammunition (the Needler's replacement) is picked by the TOTAL ammo against the
                # magazine size -- with a 1-round magazine any charge left reads 'full' (diagnostic boot 1c: a 5-frame
                # test showed the top frame at spawn, after a shot and at every reserve count, frame 0 only when fully
                # out) -- and it REPLACES the fire / reload animations' own motion of the charge. Halo 4's fire_1 detaches
                # the charge and the reload slides it back in; the one gap left: after the LAST charge with no reserve
                # the idle shows it again (Halo 1's state). The opt-in `replacement` stays in h2_port_fp_anims (865f722c)
                ('first_person:moving', 'first_person:moving'),
                ('first_person:look', 'first_person:overlays'),
                ('first_person:look', 'first_person:pitch_and_turn')],
        'overlay_reference': 'first_person:idle',
        'overlay_resolve': True,              # C7 (the look-down hand), from the start
        # C2 RULE (Halo 4 blends, Halo 2 CUTS): h2_fp_anim_seams on the first write, both species alike -- ready 3.95 deg,
        # melee 1 / 2 1.65 / 3.20, reload_empty 2.85, fire_1 (fire_2's end) 0.93, reload_full 0.72 off idle f0 -> the ready
        # kept whole + 8 frames APPENDED onto idle (`end_tail`, C2 / C3); the rest eased onto idle f0
        'end_tail': {'first_person:ready': ('first_person:idle', 0, 8)},
        'end_into': dict({a: ('first_person:idle', 0, 8) for a in ('first_person:fire_1:var1', 'first_person:reload_full')},
                         **{a: ('first_person:idle', 0, 12) for a in (
                             'first_person:reload_empty', 'first_person:melee_strike_1', 'first_person:melee_strike_2')}),
        # Halo 4's sound cues (Halo 1's C8 reading of the .frame_event_list / bank): ready switchto_mech + lens_open @0;
        # fire_1 lens_open @10, fire_2 trigger @0 + lens_close @15 (= @30 / @45 of the sequence); reloads mech_reload a @3,
        # b @21, c @36, d @45; posing var1 idle a @0, b @60, c @88; melee foley 1 / 2. One sound per cue, several folded
        # (C4's `~` in step 10)
        'source_events': {'cues': {
            'first_person:ready': [('sd_ready', 0)],
            'first_person:fire_1:var1': [('sd_fire_anim', 0)],
            'first_person:melee_strike_1': [('sd_melee1', 0)],
            'first_person:melee_strike_2': [('sd_melee2', 0)],
            'first_person:reload_empty': [('sd_reload', 3)],
            'first_person:reload_full': [('sd_reload', 3)],
            'first_person:posing:var1': [('sd_pose1', 0)],
            'first_person:posing:var2': [('sd_pose2', 0)]}},
        'drop_ik': ['masterchief'],
        'clear_sound_ref_flags': True,
        'weights': {'first_person:posing:var1': 0.5, 'first_person:posing:var2': 0.5},
        'species': {
            'masterchief': {
                'arms': H2EK + r'\data\!extracted\fp_arms_masterchief\fp_arms.jms',
                'source': r'objects\characters\masterchief\fp\weapons\pistol\fp_sticky_detonator',
                'seed': r'objects\characters\masterchief\fp\weapons\pistol\fp_plasma_pistol\fp_plasma_pistol'},
            'dervish': {
                'arms': H2EK + r'\data\!extracted\fp_arms_dervish\dervish_fp_arms.jms',
                'source': r'objects\characters\dervish\fp\weapons\pistol\fp_sticky_detonator',
                'seed': r'objects\characters\dervish\fp\weapons\pistol\fp_plasma_pistol\fp_plasma_pistol',
                # the SAW's three Dervish rules (H2_PORT_PLAN "SAW rework" 1-3), from the start
                'repose': 'direction',
                'hold_fingers': {'side': 'l', 'pose': ('first_person:idle', 0),
                                 'anims': ['first_person:posing:var1', 'first_person:posing:var2']},
                # C6 RULE: the Chief's wrist (no offset), the Elite's l_pinky (a second thumb) along the index
                # BOOT 2b (user: the finger is unchanged, 'not moving with any motion'): the outstretched digit is the
                # Elite's RIGHT pinky -- its second thumb at the palm's base (C5's l_pinky finding, on the right) -- straight
                # out to the left through the left hand (h2_fp_hand_check eye --hand r) -> along the curled r_ring
                'finger_from': {'l_pinky': 'l_index', 'r_pinky': 'r_ring'},
                # ...the ring's curl left it pointing out (3.6 cm left of the grip) -> turned 60 deg about the gun's UP axis
                # (h2_fp_hand_check-style sweep at idle f0: reach 3.6 -> 2.2, in the left hand 56 -> 11, in the gun 0)
                'finger_turn': {'r_pinky': ((-0.0401, 0.0883, 0.9953), 60.0)},
                # BOOT 2 (user, The Arbiter: 'the left hand phases into the outstretched finger of the right hand at the
                # bottom'): the Elite's bigger left hand at the Chief's wrist sat in the right hand's grip -- a wrist sweep
                # (gun frame; left-hand vertices inside the right hand / inside the gun, idle): 0 -> 645 / 881, 0.75 cm down
                # -> 180 / 432 (fire 448 -> 320); sideways or forward / back was worse
                'retarget': {'hand_offset': {'l': (0.0, 0.0, -0.0075)}}},
        },
        'weapon_dir': SD + r'\fp_sticky_detonator',
    },

    # step 10 -- h2_port_sounds.py: Halo 4's OWN sounds from MCC's Wwise packages (`h4_bank`), the player bank
    # sticky_detonator_player and the projectile bank proj_sticky_detonator (Halo 1's C8 events and layers). THE FIRE (Halo
    # 1's C8 boot 1: 'the wrong kind of sound' = the two loud short layers 12 / 13, the nonplayer event's recordings) = the
    # player event's layers WITHOUT 12 / 13 (and the 30 ms haptic click 8); C6 RULE: Halo 4 fire at gain -9. The burst =
    # the projectile bank's NONPLAYER explosion [0-2] + [6-8] (no player one ships; [3-5] a STOP, [9-11] no media). The
    # stick = play_stick_det_proj_attach; the flight loop = the projectile's proj_in; the ammo pickup = the weapon's own
    # pickup event (Halo 1 kept the pistol's: the _pve tag's brute_shot_ammo ships in no bank); the drop
    'sounds': {
        'weapon': WP,
        'fire_fx': FX + r'\sticky_detonator_fire.effect',
        'audio': _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'out', 'h2_sounds', 'sticky_detonator'),
        'audio_key': 'Sticky Detonator',
        'wwise_bank': 'sticky_detonator_player',
        'h4_bank': {
            'sd_fire': [SFIRE + ':0,1,2,3', SFIRE + ':4,5', SFIRE + ':6,7', SFIRE + ':9,10,11', SFIRE + ':14,15,16',
                        SFIRE + ':17,18', SFIRE + ':19'],
            'sd_fire_lod': [SFIRE + ':9,10,11', SFIRE + ':6,7'],
            'sd_fire_anim': ['play_wea_sticky_det_mech_lens_open:0,1~0.333333',
                             'play_weapons_storm_sticky_detonator_player_trigger:0,1,2~1.0',
                             'play_weapons_storm_sticky_detonator_player_trigger:3~1.0',
                             'play_wea_sticky_det_mech_lens_close:0,1~1.5'],
            'sd_dryfire': ['play_weapons_storm_sticky_detonator_player_dry_fire'],
            'sd_ready': ['play_wea_sticky_det_switchto_mech_player:0,1', 'play_wea_sticky_det_mech_lens_open:0,1'],
            'sd_melee1': ['play_wea_sticky_det_foley_melee_1_player'],
            'sd_melee2': ['play_wea_sticky_det_foley_melee_2_player'],
            'sd_reload': ['play_wea_sticky_det_mech_reload_a:0,1', 'play_wea_sticky_det_mech_reload_a:2,3',
                          'play_wea_sticky_det_mech_reload_b:0,1~0.6', 'play_wea_sticky_det_mech_reload_c:0,1~1.1',
                          'play_wea_sticky_det_mech_reload_d:0,1~1.4'],
            'sd_pose1': ['play_wea_sticky_det_idle_player_a', 'play_wea_sticky_det_idle_player_b~2.0',
                         'play_wea_sticky_det_idle_player_c~2.933333'],
            'sd_pose2': ['play_wea_sticky_det_idle_player_a', 'play_wea_sticky_det_idle_player_c~1.833333'],
            'sd_ammo': ['play_weapons_storm_sticky_detonator_player_pickup'],
            'sd_drop': ['play_wea_drop_pistol_sticky_det_nonplayer'],
            'sd_flyby': ['play_weapons_storm_sticky_detonator_player_proj_in@proj_sticky_detonator'],
            # BOOT 1b (user: 'was the sticky detonator the gun that had their grenades beep when they are stuck?' -- yes:
            # Halo 4's stuck charge plays its idle loop, a beep every ~0.65 s, until the press; user: add the first beep):
            # the attach + the idle loop's beep take (sound 1, 2.5 s: beeps at ~0 and ~0.65 s), cut at 0.55 s (`split`) so
            # only the first beep plays before the 0.5 s burst
            'sd_stick': ['play_stick_det_proj_attach@proj_sticky_detonator',
                         'play_weapons_storm_sticky_detonator_player_proj_idle_in@proj_sticky_detonator:1'],
            'sd_explode': [SEXPL + ':0,1,2', SEXPL + ':6,7,8'],
            'sd_explode_far': [SEXPL + ':6,7,8']},
        'sounds': {'sd_fire': ('sd_fire', 'weapon_fire'), 'sd_fire_lod': ('sd_fire_lod', 'weapon_fire'),
                   'sd_fire_anim': ('sd_fire_anim', 'weapon_animation'),
                   'sd_dryfire': ('sd_dryfire', 'weapon_empty'),
                   'sd_ready': ('sd_ready', 'weapon_ready'),
                   'sd_melee1': ('sd_melee1', 'weapon_melee'), 'sd_melee2': ('sd_melee2', 'weapon_melee'),
                   'sd_reload': ('sd_reload', 'weapon_reload'),
                   'sd_pose1': ('sd_pose1', 'weapon_animation'), 'sd_pose2': ('sd_pose2', 'weapon_animation'),
                   'sd_ammo': ('sd_ammo', 'weapon_ready'),
                   'sd_drop': ('sd_drop', 'object_impacts'),
                   'sd_flyby': ('sd_flyby', 'projectile_flyby'),
                   'sd_stick': ('sd_stick_cut', 'projectile_impact'),
                   'sd_explode': ('sd_explode', 'projectile_detonation'),
                   'sd_explode_far': ('sd_explode_far', 'projectile_detonation')},
        'split': {'sd_stick_cut': ('sd_stick', 0.0, 0.55)},
        'repoint_fx': [(r'sound\weapons\brute_shot\brute_shot_fire', 'sd_fire'),
                       (r'sound_remastered\weapons\brute_shot\brute_shot_lod', 'sd_fire_lod'),
                       (r'sound_remastered\weapons\brute_shot\brute_shot_fire_mech', 'sd_fire_lod'),
                       (r'sound_remastered\weapons\brute_shot\bruteshot_lfe', 'sd_fire_lod')],
        'repoint_weapon': [(r'sound\weapons\magnum\magnum_dryfire', 'sd_dryfire'),
                           (r'sound\weapons\magnum\magnum_ammo', 'sd_ammo')],
        'repoint_tags': [
            (FX + r'\sticky_charge_burst.effect', r'sound\weapons\frag_grenade\frag_expl', 'sd_explode'),
            (FX + r'\sticky_charge_burst.effect', r'sound_remastered\weapons\frag_grenade\frag_expl_lod', 'sd_explode_far'),
            (FX + r'\sd_projectile.sound_looping', r'sound\weapons\plasma_launcher_port\pl_proj', 'sd_flyby'),
            (FX + r'\sticky_charge_stuck.effect', r'sound\weapons\plasma_launcher_port\pl_stick', 'sd_stick'),
            (FX + r'\sticky_detonator.material_effects', r'sound\weapons\magnum\magnum_drop', 'sd_drop'),
            (FX + r'\sticky_detonator.material_effects', r'sound\weapons\magnum\magnum_drop_soft', 'sd_drop')],
        # the plasma pistol seed's 15 references (both species) onto the port's 8 FP sounds, each at least once (the
        # Mauler's / Boltshot's rule); the dual slots unused (a single-wield weapon)
        'graph_sounds': (('plaspistol_melee_one', 'sd_melee1'), ('plaspistol_melee_toidle', 'sd_melee2'),
                         ('plaspistol_melee_two', 'sd_melee2'), ('plaspistol_overheat', 'sd_reload'),
                         ('plaspistol_overheat_exit', 'sd_fire_anim'),
                         ('plaspistol_posing_one', 'sd_pose1'), ('plaspistol_posing_zero', 'sd_pose2'),
                         ('plaspistol_ready', 'sd_ready'),
                         ('plaspistol_dual_overheat_exit_l', 'sd_ready'),
                         ('plaspistol_dual_overheat_exit_r', 'sd_ready'),
                         ('plaspistol_dual_overheat_l', 'sd_ready'), ('plaspistol_dual_overheat_r', 'sd_ready'),
                         ('plaspistol_dual_posing_l', 'sd_ready'), ('plaspistol_dual_posing_r', 'sd_ready'),
                         ('plaspistol_dual_ready', 'sd_ready')),
        'graph_sound_dir': r'sound\weapons\plasma_pistol' + '\\',
        # C6 RULE: Halo 4 fire sounds start at gain -9 (four ports wanted -6 dB against the default -3)
        'gain': {'sd_fire': -9.0, 'sd_fire_lod': -9.0},
        'boost': {},
        'backup': r'E:\HaloBackups\H2EK_sticky_detonator_before_sounds',
        'graph_backup': r'E:\HaloBackups\H2EK_sticky_detonator_graphs_before_sounds',
    },

    # make_port_catalog_h2.py sticky_detonator: the BALANCED rows (user 4a 2026-12-23) over an EMPTY table
    # (balance_StickyDetonator_Halo4_to_Halo2.json; C3-C7's way). THE BURST x H2 / H4 plasma grenade free burst (120 / 250):
    # 500 -> 240 (the 5 impact x 0 / 2: the H2 grenade has none), lower 75 -> 36, radius 0.4 x 0.75 / 0.3 = 1.0, 2.5 x 1.5 /
    # 1.45 = 2.586; the AOE core: 4b's ratio 1.2 in the tag (no card). THE HOLES x H2 / H4
    # rocket: recovery 1.0 x 0.8 / 0.8 (no row), magazine 1 x 2 / 2 (no row), ammo 4 x 4 / 4 (no row) and 6 x 8 / 6 = 8 total
    # (inventory 8 - 1 = 7; Original 5), flight initial 24 x 8 / 10 = 19.2 (final 10 x 20 / 20: no row), range 20 x 175 / 175
    # (no row), autoaim / magnetism ranges 15 x 45 / 60 = 11.25 (the angles KEPT: Halo 1's rule, the H2 rocket's magnetism 0);
    # reload: the H2 rocket's 5.0 s (its tag) / Halo 4's rocket reload 116 fr against the port's 58-frame reload = x1.293
    'catalog': {
        'table': 'balance_StickyDetonator_Halo4_to_Halo2.json',
        'weapon_tag': SD + r'\sticky_detonator',
        'port_tags': [],
        'shared': [('jpt!', r'objects\weapons\damage_effects\strike_melee')],
        'extra_rows': (
            [{'class': 'weap', 'tag': SD + r'\sticky_detonator', 'field': f, 'block': blk, 'value': v, 'card': card,
              'original': o, **({'nth': nth} if nth else {}), 'note': note}
             for f, blk, nth, v, o, card, note in (
                ('Rounds Loaded Maximum', 'Magazines', 0, 1, 1, 'Ammo Loaded', "1 x 2 / 2 = 1 (= Halo 4's; the total derives from it)"),
                ('Rounds Inventory Maximum', 'Magazines', 0, 7, 5, 'Ammo Inventory', '6 x 8 / 6 = 8 total, 1 loaded'),
                ('Autoaim Range', None, 0, 11.25, 15.0, 'Autoaim', "Halo 4's mode-block 15 x 45 / 60 (the rockets)"),
                ('Magnetism Range', None, 1, 11.25, 15.0, 'Autoaim', "Halo 4's mode-block 15 x 45 / 60 (the rockets)"))]
            + [{'class': 'proj', 'tag': PJ[:-len('.projectile')], 'field': 'Initial Velocity', 'block': None, 'value': 19.2,
                'card': 'Projectile Velocity', 'original': 24.0, 'note': '24 x 8 / 10 (the rockets\' initial speeds)'}]
            + [{'class': 'jpt!', 'tag': DM + r'\sticky_charge_burst', 'field': f, 'block': None, 'value': v,
                'card': card, 'original': o, 'note': note}
               for f, v, o, card, note in (
                ('Damage Lower Bound', 36.0, 80.0, 'Explosion Damage', "75 x 120 / 250 (the plasma grenades' free bursts; the impact's 5 x 0)"),
                ('Damage Upper Bound', 240.0, 505.0, 'Explosion Damage', "500 x 120 / 250 (the impact's 5 x 0 / 2)"),
                ('Damage Upper Bound Max', 240.0, 505.0, 'Explosion Damage', '500 x 120 / 250'),
                ('Radius', 1.0, 0.4, 'Explosion Radius', '0.4 x 0.75 / 0.3 (the plasma grenades)'),
                ('Radius Max', 2.586, 2.5, 'Explosion Radius', '2.5 x 1.5 / 1.45'))]),
        'fp_animations': r'objects\characters\*\fp\weapons\pistol\fp_sticky_detonator\fp_sticky_detonator',
        # the ratio's reload = Halo 4's 58 fr x the H2 rocket's 5.0 s / Halo 4's 116 fr = 2.50 s; the port's reload_empty
        # plays 60 frames (2.0 s: step 9's `cut` 48 -> 60 for the blend into idle) -> x2.50 / 2.0 = x1.25 (5b found the
        # first catalog's x1.293, the Railgun's by-frames rule, giving 2.59 s)
        'reload_mult': round(58 / 30.0 * 5.0 / (116 / 30.0) / (60 / 30.0), 6),
        # FIRE RULE: one round a magazine (every shot reloads); the 1.0 s recovery = 30 ticks exactly -> k 1 (no row)
        'desc': ("Halo 4's Sticky Detonator carried into Halo 2 with its own model, textures, sounds, crosshair and its own "
                 "Halo 4 first-person animations for both species: a one-shot launcher whose charge sticks to whatever it "
                 "hits -- walls, floors, enemies -- and explodes half a second later; on an energy shield it explodes at "
                 "once. Halo 2 has no remote detonation: the fuse replaces the second trigger press. Balanced through the "
                 "Plasma Grenade, the rest through the Rocket Launcher."),
    },

    # step 4b -- port_field_audit.py --port h2:sticky_detonator: Halo 4's Sticky Detonator (_pve) against its yardsticks' Halo 4
    # twins (the ROCKET LAUNCHER for the weapon -- the holes --, the PLASMA GRENADE for the charge and its burst), the port's
    # tags against Halo 2's (the rocket, the plasma grenade's projectile, its free burst) -- Halo 1's C8 pairs
    'field_audit': {
        'source_kit': 'H4EK',
        'source': {'weapon': (SW + r'\storm_sticky_detonator_pve.weapon', H4RL + r'\storm_rocket_launcher.weapon'),
                   'projectile': (SW + r'\projectiles\storm_sticky_detonator_grenade_pve.projectile',
                                  H4PG + r'\storm_plasma_grenade.projectile'),
                   'damage_effect': (SW + r'\projectiles\damage_effects\storm_sticky_detonator_grenade_explosion_pve.damage_effect',
                                     H4PG + r'\damage_effects\storm_plasma_grenade_explosion.damage_effect')},
        'target': {'weapon': (WP, RL + r'\rocket_launcher.weapon'),
                   'projectile': (PJ, r'objects\weapons\grenade\plasma_grenade\plasma_grenade.projectile'),
                   'damage_effect': (DM + r'\sticky_charge_burst.damage_effect',
                                     r'objects\weapons\grenade\plasma_grenade\damage_effects\plasma_grenade_explosion.damage_effect')},
        # the close-out (2026-12-24; out\sd2_4b.txt, final re-run out\sd2_4b_final.txt): every row of lists 2 / 3 / 4 / 5 read
        'decisions': {
            "old message index 32 'by name' (list 2)": "the port's own sd2_* lines (step 8): not carried",
            'magnification range 1 / 1 (list 2; Halo 4 no zoom)': "the magnum's 0 levels / 0 range kept: Halo 4's 1 / 1 is "
                "no zoom either",
            'active camo ding 0.75, illumination recovery 0.1, AI scariness 12 (lists 2 / 4)': "the ratio's / the target "
                "donor's (the source pair agrees), written",
            'bounding radius / sort order / first person weapon offset (list 4)': "the magnum clone's 0.2 / 2 kept (the "
                "world .model is the BR's); FP offset 0 (the DMR's rule: model_offset carries the FP position)",
            'trigger autofire / throw / secondary action / flags (list 4; the H2 rocket latch-rocketlauncher)': "the magnum's "
                "plain latch kept: Halo 4's double-latch-tether has no Halo 2 twin (user: stick + fuse)",
            'barrel prediction type instant (list 4)': "the magnum's kept (the H2 rocket's none: a launched charge, both "
                "predict nothing visible at 24 wu/s)",
            "the H2 rocket's second barrel, tracking, reload time 5, magazine rounds 2 (list 5)": "not carried: one barrel, "
                "no lock-on (Halo 4 tracks nothing), the FP reload drives the reload (reload time 0)",
            'pickup magazine rounds 24 (the magnum ammo pickup item; list 5)': "kept: the pistol_ammo item ships unused in "
                "campaign (the Mauler's / Railgun's skipped nested field)",
            'deviation angle 2 (list 3: a zero on one side)': "not written: no Halo 2 weapon sets it (the Boltshot's / DMR's / "
                "Grenade Launcher's decision)",
            'weapon flags / trigger behaviour / barrel flags / firing noise / weapon type / reporting type (list 3)': "the "
                "magnum's Halo 2 values (the enums have no sticky detonator; firing noise loud = Halo 4's)",
            'magnetism angle 8 / autoaim angle 4 (list 3)': "Halo 4's mode block, written (step 4); Balanced ranges 11.25 "
                "(catalog)",
            'minimum error 0.15 / error angle 0..0.4 (list 3)': "Halo 4's, written on the single-wield copy (step 4)",
            'charge danger radius 1.125 (list 2)': "0 kept: B6 rule 2 (the wielding AI must not freeze)",
            'charge timer 0..1e-6 after first bounce off any surface (list 2 / 3)': "the user's detonation pick: 0.5 s when at "
                "rest (stuck); energy shields detonate by the material responses",
            'charge boarding detonation time 0 (list 2)': "the bolt clone's 1.5 kept (Halo 4 has no boarding stick)",
            'charge air / water gravity 0.278 / 0.333 (list 2)': "Halo 4's 0.25 kept in both boxes (the 4a holes: the "
                "rocket has no gravity to ratio by)",
            'charge air / water damage range 0..0 (list 2)': "the bolt clone's 0..180 / 0..10 kept: the impact is zero, no "
                "range to fall off",
            'charge targeted leading fraction 1 (list 4)': "the bolt clone's: nothing to lead without guidance",
            "charge flags 'AI must use ballistic aiming' (list 5)": "on (written, step 4b): the Brute Shot AI's arc",
            "material response flags 'only against units' (list 5)": "cleared (B6's: it sticks to walls)",
            'charge sweetener / attachments / collision radius / reporting type / initial-final velocity / acceleration '
            'range / maximum range (list 3)': "the bolt clone's Halo 2 enums and radius; Halo 4's flight 24 -> 10 over "
                "10..15 wu and range 20 written (step 4; Balanced initial 19.2)",
            'burst category grenade / flags / rider minimum transfer 1 (list 3)': "the frag explosion clone's Halo 2 values "
                "(explosion_small: the 4a group); rider transfer the frag's 0.5",
            "burst screen flash duration 1.0 / random translation 0.05 (list 5)": "the frag explosion's own (the human "
                "fireball's hit flash: Halo 4's burst is one); the H2 plasma grenade's 0.8 / 0.04 not taken",
            'burst AOE core 1.2 / AI stun radius 3.889 / shake radius 11.03 (list 2)': "the ratio's, written outright "
                "(Halo 1's C7 close-out rule, the Railgun's)",
            # the close-out RE-CHECK (2026-12-24, user: 'check if every ported step is done, especially 4b'): the final
            # re-run's rows no decision above named
            "weapon acceleration scale 1.25 / on-ground scales 1.5 (list 5)": "the magnum clone's (the dropped item's physics; "
                "the H2 rocket's are a two-handed launcher's)",
            "weapon list 3 'no such field in Halo 2' (aim assist modes + falloff / stick ranges, object functions, abandonment "
            "countdown, multiplayer abandonment, low ammo threshold, target tracking, tether transition to / from linked, "
            "ready-for-use time, zoom time, first person weapon offset override, secondary flags)": "not carried: Halo 4-only "
                "fields; the aim mode block's values are in Halo 2's own aim fields (step 4), the HUD's low ammo cutoff "
                "carries the warning, no tether (user), no zoom",
            "weapon bounding offset 0 / attachments 1 (list 3)": "the magnum clone's 0 offset (a zero on one side: Halo 4's "
                "is 0 too) and its one muzzle light",
            "charge list 3 'no such field in Halo 2' (ai velocity scale normal / legendary 0.6 / 0.9, flyby response distance, "
            "the material response table's frictions / responses / angular noise, old material responses, max latch time to "
            "arm / detonate, object functions, vertical acceleration scale, water density, sound rtpcs, secondary flags)":
                "not carried: Halo 4-only fields -- Halo 2 has no AI projectile-speed scale (the Brute Shot entry's own "
                "leading), B6's Halo 2 response table kept (attach everywhere, shields detonate), the tether's latch times "
                "replaced by the 0.5 s fuse",
            "Halo 4's ATTACHED burst (50..500 over 0.4 -> 2.0, explosion_small; no audit row: Halo 2's attached slot is its own "
            "tag)": "not carried: the port's attached slot is a ZERO clone (user 4a: Halo 4's attached top equals the free one "
                "-- no stuck bonus; Halo 2 adds an attached slot to the free burst, B6)",
            "Halo 4's IMPACT 5 collision (accel 0.5)": "folded into the burst (Original 505 / lower 80; Balanced x0 / 2): the "
                "impact slot a ZERO clone (Halo 1's user rule: all damage in the burst)",
        },
    },

    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant', 'rounds': (1, 4)},
    'residency': {'levels': 'all', 'placements': False},
    # step 11 -- THE AI: NO Halo 4 entry under either name in any Halo 4 map (phase 0, re-checked by Halo 1's C8) -> a Halo 2
    # STAND-IN (user, 2026-12-23, of three: this, the Rocket Launcher -- Halo 1's pick, max range 24 beyond the charge's 20
    # wu --, the Plasma Pistol -- no arc aim): the BRUTE SHOT's ai\generic entry, Halo 2's own lobbed explosive -- ballistic
    # aim 3..15 wu (fraction 0.7-0.9) for the charge's 0.25 gravity, max firing range 15 (the charge flies 20), bursts
    # 0.1-1.5 s every 3-4 s, leading 0.25; the 1-round magazine + 2.5 s reload cap it at ~one charge per 3.5 s. B6 RULE 2
    # from the start: minimum firing range 2 -> 0.5 (the charge's danger radius 0 in step 3's clone). No charge trigger: B6
    # rule 1 does not arise (a latch, one press a charge)
    'firing_profile': {'donor_weapon': r'objects\weapons\support_low\brute_shot\brute_shot',
                       'note': "no Halo 4 entry: the Brute Shot's (user's stand-in pick)",
                       'set': ['Minimum Firing Range=0.5'],
                       'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
}


# ------------------------------------------------------------------------------------------------- the screen
# Halo 4's _hud material is srf_constant white (its live CUI display); Halo 1's C8 drew a static lit blue -> a flat
# SCREEN_BLUE card (the additive plasma_illum shader draws it as light)
#     python ports_h2\sticky_detonator.py --screen
def make_screen():
    from PIL import Image
    _os.makedirs(SRC, exist_ok=True)
    rgb = tuple(int(round(c * 255)) for c in SCREEN_BLUE)
    Image.new('RGBA', (32, 32), rgb + (255,)).save(SRC + 'sd_screen.png')
    print('   %ssd_screen.png: 32 x 32 %s' % (SRC, rgb))


# ------------------------------------------------------------------------------------------------- the charge's model
# Halo 4's storm_sticky_detonator_grenade.render_model (one mesh on `implied_root_node`, the gun's body material, no
# markers) through h2_port_geometry's kind 'h3' reader (h3_convert, read-only use) as the charge's Halo 2 JMS on the body
# shader, then `tool render` (the shaders are found up the tree: sticky_detonator\shaders) -- the Railgun's `--slug`
#     python -m ports_h2.sticky_detonator --charge
CHARGE_GEO = {'kind': 'h3', 'world_rm': H4 + SW + r'\projectiles\storm_sticky_detonator_grenade.render_model',
              'materials': {'storm_sticky_detonator_default': 'sticky_detonator_body'},
              'node_names': {'implied_root_node': 'frame charge'},
              'markers': {}, 'min_tris': 4}


def make_charge():
    import subprocess
    import sys
    sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    import h2_jms
    import h2_port_geometry as G
    jm = G.h3_convert(CHARGE_GEO, CHARGE_GEO['world_rm'], True)
    out = _os.path.join(H2EK, 'data', _os.path.dirname(CHG), 'render', _os.path.basename(CHG) + '.jms')
    _os.makedirs(_os.path.dirname(out), exist_ok=True)
    h2_jms.write(out, jm)
    xs = [v.pos[0] for v in jm.verts]
    print('   %s: %d verts, %d tris, x %.2f..%.2f, nodes %s, markers %s' % (
        out, len(jm.verts), len(jm.tris), min(xs), max(xs), [n.name for n in jm.nodes], [m.name for m in jm.markers]))
    p = subprocess.run([_os.path.join(H2EK, 'tool.exe'), 'render', _os.path.dirname(CHG)], cwd=H2EK,
                       capture_output=True, text=True, errors='replace')
    print('   tool render: %s' % ((p.stdout or '') + (p.stderr or '')).replace('\r', '\n').strip().split('\n')[-1])


if __name__ == '__main__':
    import sys as _sys
    if '--screen' in _sys.argv:
        make_screen()
    if '--charge' in _sys.argv:
        make_charge()
