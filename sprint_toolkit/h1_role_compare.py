r"""HALO 1 role comparison + time to kill: does a port (or a restored weapon) play like it
belongs between the Halo 1 weapons of its role? The Halo 1 counterpart of
port_role_compare.py / port_ttk.py (those read the Halo 4 / Reach kits through
`tool export-tag-to-xml` and Halo 4's damage tables; Halo 1 needs neither).

Everything is read from HCEEK tags with Reclaimer:
  weapon      trigger 0: rounds per second, charging time, projectiles / rounds per shot;
              magazine 0; aim assist; melee damage effect; first-person reload / ready
              animation lengths (30 fps)
  damage      the projectile's IMPACT damage effect plus every damage effect its detonation
              effect fires (the explosion); a damage effect's damage = the mean of its upper
              bounds (a direct hit), x its per-MATERIAL modifier, its radius = splash
  enemies     body / shield from the actor variant (when it overrides) else the collision
              model, x the globals' difficulty scales (normal 1.0, legendary 1.4 / 1.4 on
              vitality / shield); the shield takes the shield material's modifier, the
              overflow of the killing shot carries to the body at the body's
  time        charge + one interval per further shot + a reload whenever the magazine is
              empty (the reload animation's length). Melee: one swing per melee animation.

STATED ASSUMPTIONS: direct hits only (splash is listed, not simulated); no headshots; a
damage effect's lower bound (the far edge of splash) is ignored; Halo 1 shields recharge
is not simulated (a burst from cold).

    python h1_role_compare.py flak_cannon [--balanced]
    python h1_role_compare.py energy_blade [--balanced]
    python h1_role_compare.py sentinel_beam [--balanced]

A weapon entry may carry a 4th element {'rate': rounds/s}: a rate MEASURED in game (the
Sentinel Beam's 30/s fires 15/s, PORTING.md) or a candidate's tag rate, used instead of the
tag's. Every rate is then timed by the 30 Hz RESET rule, measured in every game (2026-11-23,
reports/rof_test.jsonl; Halo 1: the Plasma Repeater and Focus Rifle probes): a shot every
ceil(30 / rate) ticks, no 15/s cap (a 30 tag fires every tick). A weapon with heat or battery
also gets a sustained-fire table.

--balanced applies the catalog's balance rows (weapon_ports_catalog.json, Halo 1) the
fields this tool knows -- what the enhancer's per-port Balanced box turns on.
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import port_env  # noqa: E402,F401
import ttk_common as tc  # noqa: E402
from reclaimer.hek.defs.weap import weap_def  # noqa: E402
from reclaimer.hek.defs.proj import proj_def  # noqa: E402
from reclaimer.hek.defs.jpt_ import jpt__def  # noqa: E402
from reclaimer.hek.defs.effe import effe_def  # noqa: E402
from reclaimer.hek.defs.actv import actv_def  # noqa: E402
from reclaimer.hek.defs.coll import coll_def  # noqa: E402
from reclaimer.hek.defs.antr import antr_def  # noqa: E402
from reclaimer.hek.defs.matg import matg_def  # noqa: E402

TAGS = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'HCEEK', 'tags')
CATALOG = os.path.join(os.path.dirname(HERE), 'weapon_ports_catalog.json')
B = '\\'
W = 'weapons' + B

# Halo 1's trigger, MEASURED (h1_weapon_state_probe, the Plasma Repeater, 2026-10-11): the rate
# ramps over the acceleration time x 1.2/1.4 (three bursts: shot gaps 3,3,3,3,3,4,4,5,6,11 ticks
# for 15 -> 3 over a 1.4 s tag) and a shot RESETS the per-tick sum (`h1_ticks` in a heat model).
# NOT a constant (probe 2026-10-14, the repeater's 1.6 s tag): the shot times fit ~0.92 there --
# the model is a tick or two early on the slow end of a longer ramp; fit a heat MID-WINDOW
H1_RAMP = 1.2 / 1.4

# Reach's Plasma Repeater heat (B3; the set's comment): heat_loss = 0.06 + 0.19 x its spline,
# read through ManagedBlam's Evaluate at these heats
RP_REACH = {'rate': ('heat', 15.0, 3.0, 1.5), 'hpr': 0.0, 'hpt': 0.03, 'oh': None, 'rec': 0.0,
            'vent': 2.5, 'cool_firing': True,
            'loss': [(0.0, 0.25), (0.1, 0.1623), (0.25, 0.1189), (0.4, 0.0934), (0.5, 0.0818),
                     (0.6, 0.0732), (0.75, 0.0648), (0.9, 0.0607), (1.0, 0.06)]}

# the H1 plasma rifle bolt's table x Reach's plasma_fast / plasma_slow for the armour class
# of the matching Reach model (HREK globals damage table + model materials, 2026-10-11):
# Elite shield energy_shield_thin 1/1.6, Elite BODY hard_metal_thin 1/0.4, Spartan the same
# pair (cyborg), Hunter armour hard_metal_thick 0.25/0.125 (skin soft_organic x1), Jackal
# shield energy_shield_thick 0.5/1, Marine armour tough_inorganic 1/0.5, metal thin x2.5 /
# thick x2; flesh x1; no Reach Flood / Sentinel (kept)
RP_FAST_SLOW = {'elite_energy_shield': 1.25, 'elite': 2.5, 'cyborg_energy_shield': 1.25,
                'cyborg_armor': 1.25, 'hunter_armor': 1.0, 'jackal_energy_shield': 0.5,
                'human_armor': 2.0, 'metal_hollow': 0.625, 'metal_thin': 0.625,
                'metal_thick': 0.5}

RLX = W + r'rocket launcher\explosion'
FRX = W + r'fuel rod gun\grunt explosion'
FGX = W + r'frag grenade\explosion'
H1_MATERIALS = (
    'dirt sand stone snow wood metal_hollow metal_thin metal_thick rubber glass force_field '
    'grunt hunter_armor hunter_skin elite jackal jackal_energy_shield engineer_skin '
    'engineer_force_field flood_combat_form flood_carrier_form cyborg_armor cyborg_energy_shield '
    'human_armor human_skin sentinel moniter plastic water leaves elite_energy_shield ice '
    'hunter_shield').split()
# Reach's `emp` group (HREK globals): shields only -- energy_shield_thin x0.5 (Elite, Spartan),
# _thick x0.25 (Jackal), flesh / armour / metal 0 -- onto Halo 1's materials
EMP_REACH = dict({m: 0.0 for m in H1_MATERIALS}, elite_energy_shield=0.5,
                 cyborg_energy_shield=0.5, jackal_energy_shield=0.25)
# the stand-in: Halo 1's overcharged bolt's shield modifiers (elite 1.5, cyborg 0.6, jackal 1),
# the rest 0 as Reach's emp
EMP_H1 = dict({m: 0.0 for m in H1_MATERIALS}, elite_energy_shield=1.5,
              cyborg_energy_shield=0.6, jackal_energy_shield=1.0)
# Reach's explosion_small / explosion_large per armour class (HREK globals, 2026-10-12): Elite
# shield (energy_shield_thin) 0.25/0.5, Elite body (hard_metal_thin) 0.5/0.75, Hunter armour
# (hard_metal_thick) 0.25/0.5, Jackal shield (_thick) 0.125/0.25, brittle 2/3; flesh, tough x1
GL_SMALL_LARGE = {'elite_energy_shield': 0.5, 'elite': 0.667, 'cyborg_energy_shield': 0.5,
                  'cyborg_armor': 0.667, 'hunter_armor': 0.5, 'jackal_energy_shield': 0.5,
                  'metal_thin': 0.667, 'metal_hollow': 0.667, 'metal_thick': 0.5,
                  'sentinel': 0.667, 'glass': 0.667 * 4}
PGX = W + r'plasma grenade\explosion'
# Reach's plasma_fast / collision per armour class (HREK globals, 2026-10-12), onto a x1 table
# (the rocket's, Flood set back to x1: Reach has no Flood): Hunter armour (hard_metal_thick)
# 0.25 / 0.75, Jackal shield (energy_shield_thick) 0.5 / 0.75, Elite / Spartan shield and body,
# tough, flesh x1
CR_PLASMA_FAST = {'hunter_armor': 0.25, 'jackal_energy_shield': 0.5, 'flood_combat_form': 1.0}
CR_COLLISION = {'hunter_armor': 0.75, 'jackal_energy_shield': 0.75, 'flood_combat_form': 1.0}
# the Plasma Launcher (B6) on the fuel rod's table: Hunters by Reach's explosion_small
# (hard_metal_thick 0.25, soft_organic x1) -- the fuel rod's immune x0 has no ratio
PL_HUNTER = {'hunter_armor': 0.25, 'hunter_skin': 1.0}
PGA = W + r'plasma grenade\attached'
SRB = W + r'sniper rifle\sniper bullet'

SETS = {
    # the restored fuel rod against the explosive power weapons of Halo 1
    'flak_cannon': {'port': 'Flak Cannon', 'weapons': [
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('PC Fuel Rod (MP)', W + r'plasma_cannon\plasma_cannon', 'shot'),
    ]},
    # the restored sword: its slash and lunge against every other way Halo 1 kills up close
    'energy_blade': {'port': 'Energy Blade', 'weapons': [
        ('Sword slash (restored)', W + r'energy sword\energy sword', 'melee'),
        ('Sword lunge (restored)', W + r'energy sword\energy sword', 'shot'),
        ('Shotgun', W + r'shotgun\shotgun', 'shot'),
        ('Shotgun melee', W + r'shotgun\shotgun', 'melee'),
        ('Assault Rifle melee', W + r'assault rifle\assault rifle', 'melee'),
        ('Rocket Launcher melee', W + r'rocket launcher\rocket launcher', 'melee'),
        ('Oddball melee', W + r'ball\ball', 'melee'),
    ]},
    # the Sentinel Beam (a full Halo 3 port) against Halo 1's SENTINEL GUN -- the direct
    # yardstick: Halo 3's Sentinels carry the player's own sentinel_gun, so the H1 player
    # beam = the H1 Sentinel gun x 1 for damage / rate / range -- and the automatics of
    # Halo 1. Both Sentinel weapons are tagged 30/s and fire 15/s (measured on the port).
    'sentinel_beam': {'port': 'Sentinel Beam', 'weapons': [
        ('Sentinel Beam (port)', W + r'sentinel beam\sentinel beam', 'shot', {'rate': 15.0}),
        ('Sentinel gun (H1 AI)', r'characters\sentinel\sentinel', 'shot', {'rate': 15.0}),
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot'),
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Needler', W + r'needler\needler', 'shot'),
        ('Pistol', W + r'pistol\pistol', 'shot'),
    ], 'enemies': [
        ('Flood combat (elite)', r'characters\floodcombat elite\floodcombat elite plasma rifle',
         'floodcombat elite'),
        ('Sentinel', r'characters\sentinel\sentinel', 'sentinel'),
        ('Sentinel (shielded)', r'characters\sentinel\sentinel_shielded', 'sentinel'),
    ]},
    # the SMG (wave A1), step 4a: each yardstick's RATIO-RULE candidate (H1 yard x H3 SMG /
    # H3 yard; Halo 3 values from H3EK, 2026-10-07) on the Halo 1 AR's bullet materials --
    # the port is built on an AR copy -- beside the step-5b peers. '@15' = the same per-round
    # damage at 15/s: Halo 1's tick rule (a round every floor(30/rate)+1 ticks, an
    # OBSERVATION on the Sentinel Beam) would fire every candidate rate in 15..30 at 15/s.
    # H3: SMG 5 x 15/s, mag 60, reload 50 fr; AR 7.5 x 10/s, 32, 58 fr; magnum 15 (0.4 s
    # recovery = 2.5/s), 8, 50 fr; plasma rifle 10 x 9/s, heat (no magazine)
    # the BUILT port (step 5b): its tags, and with --balanced its catalog rows. Halo 1 fires
    # it at 15/s at both the 15 and the balanced 22.5 tag (measured, magazine dumps)
    'smg': {'port': 'SMG', 'weapons': [
        ('SMG (port)', W + r'smg\smg', 'shot', {'rate': 15.0, 'cap': 15.0}),
        ('SMG = AR ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 6.67, 'rate': 22.5, 'mag': 112, 'reload': 2.5}),
        ('SMG = AR ratio @15', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 6.67, 'rate': 15.0, 'mag': 112, 'reload': 2.5}),
        ('SMG = Pistol ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 8.33, 'rate': 21.0, 'mag': 90, 'reload': 2.23}),
        ('SMG = Pistol ratio @15', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 8.33, 'rate': 15.0, 'mag': 90, 'reload': 2.23}),
        ('SMG = PR ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 6.5, 'rate': 16.67, 'mag': 60, 'reload': 1.67}),
        ('SMG = PR ratio @15', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 6.5, 'rate': 15.0, 'mag': 60, 'reload': 1.67}),
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot'),
        ('Needler (no supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage']}),
        ('Pistol', W + r'pistol\pistol', 'shot'),
    ]},
    # the BATTLE RIFLE (wave A2), step 4a: Halo 3's 3-round burst (shots per fire 3 at 15/s,
    # then 0.28 s fire recovery -> a burst every 2/15 + 0.28 = 0.413 s, ASSUMED: the recovery
    # replaces the third interval) as 'burst': (rounds, spacing, cycle). Each candidate keeps
    # the burst's shape (3 rounds, 2 ticks apart) and scales per-round damage and the burst
    # CYCLE by its yardstick's ratio, on that yardstick's bullet materials. H3 (H3EK
    # 2026-10-07): BR 6 x 3 per 0.413 s = 43.5/s, mag 36, reload 58 fr; magnum 15 per 0.4 s =
    # 37.5/s, 8, 50 fr; AR 7.5 x 10/s = 75/s, 32, 58 fr; sniper 80 per 0.7 s = 114/s, 4, 72 fr.
    # H1: pistol 25 x 3.5/s, 12, 67 fr; AR 10 x 15/s, 60, 87 fr; sniper 101 x 2/s, 4, 94 fr.
    'battle_rifle': {'port': 'Battle Rifle', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows). Its burst is the user's
        # (test 2): 3 rounds 0.1 s apart (10/s), one burst a trigger PULL with no recovery --
        # the cycle is the player's tapping; Halo 3's 0.413 s rhythm assumed here
        ('Battle Rifle (port)', W + r'battle rifle\battle rifle', 'shot',
         {'burst': (3, 0.1, 0.413)}),
        ('BR = Halo 3 own (pistol)', W + r'pistol\pistol', 'shot',
         {'dmg': 6.0, 'burst': (3, 1 / 15.0, 0.413), 'mag': 36, 'reload': 58 / 30.0}),
        ('BR = Halo 3 own (AR)', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 6.0, 'burst': (3, 1 / 15.0, 0.413), 'mag': 36, 'reload': 58 / 30.0}),
        # 25 x 6/15; cycle: 3.5/s x (2.42 / 2.5) = 3.39 bursts/s; 12 x 36/8; 67 fr x 58/50
        ('BR = Pistol ratio', W + r'pistol\pistol', 'shot',
         {'dmg': 10.0, 'burst': (3, 1 / 15.0, 0.295), 'mag': 54, 'reload': 2.59}),
        # 10 x 6/7.5; 15/s x (7.26 / 10) = 10.9 rounds/s = a burst every 0.275 s; 60 x 36/32
        ('BR = AR ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 8.0, 'burst': (3, 1 / 15.0, 0.275), 'mag': 67, 'reload': 2.9}),
        # 101 x 6/80; 2/s x (2.42 / 1.43) = 3.39 bursts/s; 4 x 36/4; 94 fr x 58/72
        ('BR = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 7.58, 'burst': (3, 1 / 15.0, 0.295), 'mag': 36, 'reload': 2.52}),
        ('Pistol', W + r'pistol\pistol', 'shot'),
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
    ]},
    # the COVENANT CARBINE (wave A3), step 4a: semi-auto, Halo 3 rate = 1 / fire recovery.
    # H3 (H3EK 2026-10-07): carbine 10 per 0.17 s = 5.88/s = 59/s, mag 18 (54 / 90), reload
    # 69 fr, damage group plasma_fast (NO shield bonus: energy_shield x1, unlike plasma_slow's
    # 1.5; shield_thick 0.5, sentinel 2); magnum 15 per 0.4 s = 2.5/s, 8 (32 / 48), 50 fr;
    # needler 4 x 10/s (7 -> 10 ramp), 19 (76 / 95), 44 fr; sniper 80 per 0.7 s = 1.43/s, 4
    # (12 / 24), 72 fr. H1: pistol 25 x 3.5/s, 12, 67 fr; needle 10 (detonation damage) x
    # 10/s, 20, 70 fr; sniper 101 x 2/s, 4, 94 fr. Each candidate on its yardstick's own
    # materials; Halo 3's own numbers on the pistol bullet AND the plasma rifle bolt to show
    # what the damage type does (Halo 3's plasma_fast behaves like a bullet on shields).
    'covenant_carbine': {'port': 'Covenant Carbine', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows). Semi-automatic: the rate is
        # the tag's cap (5.88/s, balanced 8.24/s) -- the player's tapping may be slower
        ('Covenant Carbine (port)', W + r'covenant carbine\covenant carbine', 'shot'),
        ('CC = H3 own (bullet mat)', W + r'pistol\pistol', 'shot',
         {'dmg': 10.0, 'rate': 1 / 0.17, 'mag': 18, 'reload': 69 / 30.0}),
        ('CC = H3 own (plasma mat)', W + r'pistol\pistol', 'shot',
         {'dmg': 10.0, 'rate': 1 / 0.17, 'mag': 18, 'reload': 69 / 30.0,
          'damage_tags': [W + r'plasma rifle\bolt']}),
        ('CC = Pistol ratio (plasma)', W + r'pistol\pistol', 'shot',
         {'dmg': 16.67, 'rate': 8.24, 'mag': 27, 'reload': 3.08,
          'damage_tags': [W + r'plasma rifle\bolt']}),
        # 25 x 10/15; 3.5/s x 5.88/2.5; 12 x 18/8; 67 fr x 69/50
        ('CC = Pistol ratio', W + r'pistol\pistol', 'shot',
         {'dmg': 16.67, 'rate': 8.24, 'mag': 27, 'reload': 3.08}),
        # 10 x 10/4; 10/s x 5.88/10; 20 x 18/19; 70 fr x 69/44 (needle materials)
        ('CC = Needler ratio', W + r'needler\needler', 'shot',
         {'dmg': 25.0, 'rate': 5.88, 'mag': 19, 'reload': 3.66,
          'damage_tags': [W + r'needler\detonation damage']}),
        # 101 x 10/80; 2/s x 5.88/1.43; 4 x 18/4; 94 fr x 69/72
        ('CC = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 12.63, 'rate': 8.24, 'mag': 18, 'reload': 3.0}),
        ('Pistol', W + r'pistol\pistol', 'shot'),
        ('Needler (no supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage']}),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot'),
        ('Battle Rifle (port peer)', W + r'battle rifle\battle rifle', 'shot',
         {'burst': (3, 0.1, 0.413)}),
    ]},
    # the BEAM RIFLE (wave A4), step 4a. Halo 3 (H3EK 2026-10-08, h3_weapon_values): beam
    # rifle 80 (plasma_fast) per 0.4 s recovery = 2.5/s, heat 0.7 a round, overheated at 1,
    # loss 0.575/s (0.3/s while overheated) down to 0.1, battery: CAMPAIGN age 0.05 a round
    # = 20 shots (multiplayer 0.1 = 10), 1200 wu/s, range 500, zoom 2 (3.5, 9.5), aim 1/10
    # 4/14, error 0.5; sniper 80 (bullet_fast) per 0.7 s = 1.43/s, 4 (12 / 24), 72 fr, zoom
    # 2 (4, 9), otherwise the beam's numbers; plasma pistol 7 (plasma_slow), recovery 0.05
    # (TAPPED: a degenerate rate), heat 0.14, loss 0.6 / 0.45 to 0.1, age 0.002 (campaign),
    # 21 wu/s, range 40, aim 5/13.5 9/18; sentinel gun 4 (plasma_fast) x 30/s, heat 0.04,
    # loss 0.8525 / 0.35 to 0.1, overheated 0.9, age 0.003, 4000 wu/s, range 120, aim 1/12
    # 9/18. Halo 1: sniper 101 x 2/s, 4 (12 / 24), 1000 wu/s, range 1000, zoom 2 (2, 8),
    # aim 1/35 2/35, melee 55; plasma pistol 18 tapped (rate 0, charge 0.6 = the overcharge),
    # heat 0.16, loss 0.65 to 0.25, age 0.002, 25 wu/s, range 50; Sentinel Beam (port,
    # derived) 4.64 x 15/s measured, heat 0.0426, loss 0.3 to 0.25, overheated 0.9, age
    # 0.012. Ratio rule = H1 yardstick x H3 beam / H3 yardstick; a value the yardstick does not
    # have (the sniper's heat and battery) stays Halo 3's own. Halo 1 has ONE heat loss/s:
    # Halo 3's two (0.575 cooling, 0.3 overheated) are shown both ways.
    'beam_rifle': {'port': 'Beam Rifle', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); tapped, so the overheat
        # pauses are simulated (heat 0.7, loss 0.4375 -- the user's average, test 1)
        ('Beam Rifle (port)', W + r'beam rifle\beam rifle', 'shot', {'heat_sim': True}),
        ('BmR = H3 own, loss .575', W + r'sniper rifle\sniper rifle', 'shot',
         {'speed': 1200.0, 'range': 500.0, 'aim': (1.0, 10.0, 4.0, 14.0),
          'dmg': 80.0, 'rate': 2.5, 'heat': (0.7, 1.0, 0.575, 0.1), 'age': 0.05,
          'nomag': True, 'heat_sim': True}),
        ('BmR = H3 own, loss .3', W + r'sniper rifle\sniper rifle', 'shot',
         {'speed': 1200.0, 'range': 500.0, 'aim': (1.0, 10.0, 4.0, 14.0),
          'dmg': 80.0, 'rate': 2.5, 'heat': (0.7, 1.0, 0.3, 0.1), 'age': 0.05,
          'nomag': True, 'heat_sim': True}),
        ('BmR = H3 own (2 losses)', W + r'sniper rifle\sniper rifle', 'shot',
         {'speed': 1200.0, 'range': 500.0, 'aim': (1.0, 10.0, 4.0, 14.0),
          'dmg': 80.0, 'rate': 2.5, 'heat': (0.7, 1.0, 0.575, 0.1, 0.3), 'age': 0.05,
          'nomag': True, 'heat_sim': True}),
        # Halo 3's plasma_fast differences Halo 1 has a material for (the Carbine's pair)
        ('BmR = H3 own, plasma diffs', W + r'sniper rifle\sniper rifle', 'shot',
         {'speed': 1200.0, 'range': 500.0, 'aim': (1.0, 10.0, 4.0, 14.0),
          'dmg': 80.0, 'rate': 2.5, 'heat': (0.7, 1.0, 0.575, 0.1), 'age': 0.05,
          'nomag': True, 'heat_sim': True,
          'mods': {'jackal_energy_shield': 0.5, 'sentinel': 2.0}}),
        # 101 x 80/80; 2/s x 2.5/1.43 = 3.5/s; heat + battery: Halo 3's own (no sniper heat)
        ('BmR = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 101.0, 'rate': 3.5, 'heat': (0.7, 1.0, 0.575, 0.1), 'age': 0.05,
          'nomag': True, 'heat_sim': True}),
        # 18 x 80/7; rate: both tapped -> Halo 3's 2.5; heat 0.16 x 5, loss 0.65 x 0.575/0.6,
        # recovery 0.25 x 1; age 0.002 x 25 = 0.05 (plasma bolt materials)
        ('BmR = Plasma Pistol ratio', W + r'plasma pistol\plasma pistol', 'shot',
         {'speed': 1428.6, 'range': 625.0, 'aim': (1.0, 14.8, 5.33, 15.6),
          'dmg': 205.7, 'rate': 2.5, 'charge': 0.0, 'heat': (0.8, 1.0, 0.623, 0.25),
          'age': 0.05, 'heat_sim': True}),
        # 4.64 x 80/4; 15/s (measured) x 2.5/30; heat 0.0426 x 17.5, overheated 0.9 x 1/0.9,
        # loss 0.3 x 0.575/0.8525, recovery 0.25; age 0.012 x 0.05/0.003 = 0.2 (5 shots)
        ('BmR = Sentinel Beam ratio', W + r'sentinel beam\sentinel beam', 'shot',
         {'speed': 1200.0, 'range': 500.0, 'aim': (1.0, 10.0, 4.0, 14.0),
          'dmg': 92.8, 'rate': 1.25, 'heat': (0.746, 1.0, 0.202, 0.25), 'age': 0.2,
          'heat_sim': True}),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        # Halo 1's primary is tapped (rate 0; the 0.6 s charge is the overcharge): 5/s ASSUMED
        ('Plasma Pistol (tap 5/s)', W + r'plasma pistol\plasma pistol', 'shot',
         {'rate': 5.0, 'charge': 0.0, 'heat_sim': True}),
        ('Sentinel Beam (peer)', W + r'sentinel beam\sentinel beam', 'shot', {'rate': 15.0}),
        ('Pistol', W + r'pistol\pistol', 'shot'),
    ], 'enemies': [
        ('Sentinel', r'characters\sentinel\sentinel', 'sentinel'),
        ('Flood combat (elite)', r'characters\floodcombat elite\floodcombat elite plasma rifle',
         'floodcombat elite'),
    ]},
    # the SPIKE RIFLE (wave A5), step 4a. Halo 3 (H3EK 2026-10-08, h3_weapon_values): spiker
    # 9 (bullet_slow -- the AR's damage group) x 8/s = 72/s, ramp 1 s, mag 40 (120 / 160),
    # reload 56 fr, error 0 min, 0.5 -> 1.25, 25 -> 17.5 wu/s, air gravity 0.2, range 70, aim
    # 5/12 12/18, melee cut_melee 72; AR 7.5 x 10/s = 75/s, 32 (96 / 384), 58 fr, error 0.1,
    # 0.1 -> 3, 80 wu/s, gravity 0, range 40, aim 5/15 10/20, strike_melee 70; needler 4
    # (plasma_slow) x 7 -> 10/s = 40/s, 19 (76 / 95), 44 fr, error 0, 0 -> 3, 11 wu/s, range
    # 25, aim 4/14 6/21. Halo 1: AR 10 x 15/s, 60 (240 / 600), 87 fr, error 2 -> 6.5, 324,
    # gravity 1.0, range 40, aim 6/25 12/25, melee 55; needler 10 (detonation damage) x 3 ->
    # 10/s, 20 (80 / 80), 70 fr, error min 2, 4 -> 4, speed 4 (tag), guided, range 20; plasma
    # rifle 7 -> 10/s, heat. Ratio = H1 yardstick x H3 spiker / H3 yardstick.
    'brute_spiker': {'port': 'Spike Rifle', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); 8/s and 12/s are under the
        # 15/s cap observation, so the tag rates stand (no measurement needed)
        ('Spike Rifle (port)', W + r'spiker\spiker', 'shot'),
        ('SpR = H3 own (AR bullet)', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 9.0, 'rate': 8.0, 'mag': 40, 'reload': 56 / 30.0, 'speed': 25.0, 'range': 70.0,
          'aim': (5.0, 12.0, 12.0, 18.0)}),
        ('SpR = H3 own (needle mat)', W + r'needler\needler', 'shot',
         {'dmg': 9.0, 'rate': 8.0, 'mag': 40, 'reload': 56 / 30.0, 'speed': 25.0, 'range': 70.0,
          'aim': (5.0, 12.0, 12.0, 18.0), 'damage_tags': [W + r'needler\detonation damage']}),
        # 10 x 9/7.5; 15/s x 8/10 (under the 15/s cap); 60 x 40/32; 87 fr x 56/58;
        # 324 x 25/80; range 40 x 70/40; aim 6 x 5/5, 25 x 12/15; 12 x 12/10, 25 x 18/20
        ('SpR = AR ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 12.0, 'rate': 12.0, 'mag': 75, 'reload': 84 / 30.0, 'speed': 101.25,
          'range': 70.0, 'aim': (6.0, 20.0, 14.4, 22.5)}),
        # 10 x 9/4; 10/s x 8/10; 20 x 40/19; 70 fr x 56/44; 4 x 25/11; 20 x 70/25;
        # aim 6 x 5/4, 25 x 12/14; 12 x 12/6, 25 x 18/21 (needle materials)
        ('SpR = Needler ratio', W + r'needler\needler', 'shot',
         {'dmg': 22.5, 'rate': 8.0, 'mag': 42, 'reload': 89 / 30.0, 'speed': 9.09,
          'range': 56.0, 'aim': (7.5, 21.4, 24.0, 21.4),
          'damage_tags': [W + r'needler\detonation damage']}),
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Needler (no supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage']}),
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot'),
        ('SMG (port peer)', W + r'smg\smg', 'shot', {'rate': 15.0, 'cap': 15.0}),
    ]},
    # the MAULER (wave A6), step 4a. Halo 3 (H3EK 2026-10-08, h3_weapon_values + the
    # projectiles' `conical spread` block -- the pellets are there, not on the barrel): mauler
    # 15 pellets (yaw 3 x pitch 5, 7.5 deg) x 7 (lower 1.5 over 2.5 -> 5 wu; bullet_slow),
    # recovery 0.75 s, mag 5 (10 / 25) whole-magazine reload 55 fr, 480 wu/s instant, range 8,
    # aim 8/7 16/7, cut_melee; shotgun the SAME 15 / 7.5 deg cone x 10 (lower 3 over 2 -> 4
    # wu; bullet_slow), 1.0 s, 6 (18 / 36) shell by shell (enter 14 + 16 a shell + exit 34),
    # range 6, aim 8/5.5 16/5.5, strike_melee; magnum 15 (lower 0) x 1/0.4 s, 8 (32 / 48),
    # 50 fr, range 40, aim 2/15 6/20. Halo 1: shotgun 15 pellets x 18..25 (lower 8 over 1.5
    # -> 3 wu; 'shotgun' table), 1/s, 12 (24 / 60) 0.4 s a shell, error 10 deg, 140 -> 100
    # wu/s, range 40, aim 6/15 12/15; pistol 25 x 3.5/s, 12 (60 / 120), 67 fr, error 0.2 ->
    # 2, 300 wu/s, range 40, aim 3/30 6/30. All pellets hit, at point blank (no falloff).
    'brute_mauler': {'port': 'Mauler', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows)
        ('Mauler (port)', W + r'mauler\mauler', 'shot'),
        ('Mau = H3 own (sg pellet)', W + r'shotgun\shotgun', 'shot',
         {'dmg': 7.0, 'rate': 1 / 0.75, 'mag': 5, 'reload': 55 / 30.0, 'speed': 480.0,
          'range': 8.0, 'aim': (8.0, 7.0, 16.0, 7.0)}),
        ('Mau = H3 own (pistol mat)', W + r'pistol\pistol', 'shot',
         {'per_shot': 15, 'dmg': 7.0, 'rate': 1 / 0.75, 'mag': 5, 'reload': 55 / 30.0,
          'speed': 480.0, 'range': 8.0, 'aim': (8.0, 7.0, 16.0, 7.0)}),
        # 21.5 x 7/10; 1/s x 1.0/0.75; 12 x 5/6; 12 shells (144 fr) x 55 / 144 (H3 shotgun
        # empty -> full: 14 + 6 x 16 + 34) = 55 fr; speed x1; 40 x 8/6; aim 6 x 8/8, 15 x
        # 7/5.5; 12 x 16/16, 15 x 7/5.5
        ('Mau = Shotgun ratio', W + r'shotgun\shotgun', 'shot',
         {'dmg': 15.05, 'rate': 4 / 3.0, 'mag': 10, 'reload': 55 / 30.0, 'speed': 140.0,
          'range': 53.3, 'aim': (6.0, 19.1, 12.0, 19.1)}),
        # 25 x 7/15 a pellet, 15 pellets (H3's own: the magnum has none); 3.5/s x 0.4/0.75;
        # 12 x 5/8; 67 fr x 55/50; 300 x 480/180; 40 x 8/40; aim 3 x 8/2, 30 x 7/15; 6 x
        # 16/6, 30 x 7/20
        ('Mau = Pistol ratio', W + r'pistol\pistol', 'shot',
         {'per_shot': 15, 'dmg': 11.67, 'rate': 1.867, 'mag': 8, 'reload': 73.7 / 30.0,
          'speed': 800.0, 'range': 8.0, 'aim': (12.0, 14.0, 16.0, 10.5)}),
        ('Shotgun', W + r'shotgun\shotgun', 'shot'),
        ('Pistol', W + r'pistol\pistol', 'shot'),
        ('Sword slash (restored)', W + r'energy sword\energy sword', 'melee'),
        ('Sword lunge (restored)', W + r'energy sword\energy sword', 'shot'),
        ('Shotgun melee', W + r'shotgun\shotgun', 'melee'),
        ('Pistol melee', W + r'pistol\pistol', 'melee'),
        ('Spike Rifle (blade peer)', W + r'spiker\spiker', 'melee'),
    ]},
    # the SCATTERSHOT (wave C5), step 4a. Halo 4 (H4EK 2026-10-15, h3_weapon_values --kit h4 + the
    # export): the 6 shards are the BARREL's (projectiles per shot 6, random in error 4 -> 7 deg, no
    # `conical spread`), 12 a shard (bullet_slow, NO falloff), recovery 0.5 s, 5 (15 / 20) shell by
    # shell (enter 14 + 21 a shell + chamber 39 fr), 75 -> 10 wu/s over 2-3 wu, a 0.15-0.5 s timer from
    # the muzzle (dies at ~3.2-6.7 wu), ricochets off hard surfaces, aim (mode) 6/7 12/6.5,
    # strike_melee. Its tag also names a SUPER detonation (6 stuck within 0.1 s, 250 attached).
    # H4 shotgun: 15 x 10.5 (lower 3 over 1.5 -> 3.75), 5 x 3 grid of 3 deg, 1.0 s, 6 (18 / 24),
    # 480 wu/s, range 6.5, aim 6/5.5 12/5.5. H4 sword: dash_melee 250. Every row on the pellet's table.
    'scattershot': {'port': 'Scattershot', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows). A shell reload from empty = the enter
        # (35 fr, the first shell) + a loop a shell (21 fr; balanced x0.75) -- Halo 1's measured cycles. The
        # super row: every shot's 6 shards stuck in one target (the supercombine count 6, h1_supercombine_count)
        ('Scattershot (port)', W + r'scattershot\scattershot', 'shot',
         {'reload': (35 + 4 * 21) / 30.0}),
        ('Scattershot (port) + super', W + r'scattershot\scattershot', 'shot',
         {'reload': (35 + 4 * 21) / 30.0, 'super': (1, W + r'scattershot\supercombine', None)}),
        ('SS = H4 own (sg pellet)', W + r'shotgun\shotgun', 'shot',
         {'per_shot': 6, 'dmg': 12.0, 'rate': 2.0, 'mag': 5, 'reload': (14 + 5 * 21 + 39) / 30.0,
          'speed': 75.0, 'range': 6.7, 'aim': (6.0, 7.0, 12.0, 6.5)}),
        ('SS = H4 own + super', W + r'shotgun\shotgun', 'shot',
         {'per_shot': 6, 'dmg': 12.0, 'rate': 2.0, 'mag': 5, 'reload': (14 + 5 * 21 + 39) / 30.0,
          'speed': 75.0, 'range': 6.7, 'aim': (6.0, 7.0, 12.0, 6.5),
          'super': (1, W + r'needler\explosion', 290.0)}),
        # SHOTGUN ratio: 21.5 x 12/10.5 a shard, 15 x 6/15 shards; 1.0 s x 0.5/1.0; 12 x 5/6; shell
        # 0.4 s x 21/16 (10 shells); aim 15 x 7/5.5, 15 x 6.5/5.5
        ('SS = Shotgun ratio', W + r'shotgun\shotgun', 'shot',
         {'per_shot': 6, 'dmg': 24.57, 'rate': 2.0, 'mag': 10, 'reload': 10 * 0.4 * 21 / 16.0,
          'speed': 75.0, 'range': 6.7, 'aim': (6.0, 19.1, 12.0, 17.7)}),
        # SWORD ratio (damage only): 151 x 72/250 a shot = 7.25 a shard
        ('SS = Sword ratio (dmg)', W + r'shotgun\shotgun', 'shot',
         {'per_shot': 6, 'dmg': 7.25, 'rate': 2.0, 'mag': 5, 'reload': (14 + 5 * 21 + 39) / 30.0,
          'speed': 75.0, 'range': 6.7, 'aim': (6.0, 7.0, 12.0, 6.5)}),
        ('Shotgun', W + r'shotgun\shotgun', 'shot'),
        ('Mauler port', W + r'mauler\mauler', 'shot'),
        ('Sword slash (restored)', W + r'energy sword\energy sword', 'melee'),
        ('Sword lunge (restored)', W + r'energy sword\energy sword', 'shot'),
        ('Shotgun melee', W + r'shotgun\shotgun', 'melee'),
    ]},
    # the Brute Shot (wave A7), step 4a. Its damage is the grenade's DETONATION (no impact
    # damage): H3 shot_grenade_explosion 26..73, radius 0.3 -> 1.1 (core 0.3), 'bullet'
    # category / explosion_small. The grenade does NOT bounce in Halo 3: impact (detonate) on
    # every material (attach at chance 0), timer 0, arming 0, and it bursts in the air at its
    # 20 wu maximum range (airborne_detonation). H3: brute shot 0.3 s, 6 (18 / 18), 95 fr,
    # 16 -> 7 wu/s, gravity 0.05, aim 4/15 6/20, slice_melee 90; rocket 80..240, 0.9 -> 2,
    # 0.8 s, 2 (4 / 8), 116 fr, 8 -> 16, 0, 175, 5/25 10/25, smash 80; flak 30..60, 0.5 ->
    # 1.5, 0.4 s, 5 (20 / 30), 90 fr, 15 -> 6.5, 0.025, 80, 4/25 6/25, smash 80; frag
    # 60..160, 0.5 -> 1.75 (arming 1.3, 0.5 s after the first bounce). Halo 1: rocket 80..315,
    # 0.5 -> 2, 2.0 s, 2 (4 / 8), 4.17 s, 12 -> 10, 0, 128, 0/35 12/35, melee 55; fuel rod
    # 40..75, 0.5 -> 1.5, 1.25 s, 4 (12 / 24), 3.0 s, 14 -> 5, 1.0, -, 4/25 6/25, 55; frag
    # 80..120, 1.5 -> 2.5 (arming 1.5, 0.5 s after the first bounce)
    'brute_shot': {'port': 'Brute Shot', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); semi-auto (latch), the
        # tapping cap = the tag's 3.33/s (default) / 1.33/s (balanced)
        ('Brute Shot (port)', W + r'brute shot\brute shot', 'shot'),
        ('Brute Shot melee (port)', W + r'brute shot\brute shot', 'melee'),
        ('BS = H3 own (RL mat)', W + r'rocket launcher\rocket launcher', 'shot',
         {'dmg': 73.0, 'radius': (0.3, 1.1), 'rate': 1 / 0.3, 'mag': 6, 'reload': 95 / 30.0,
          'speed': 16.0, 'range': 20.0, 'aim': (4.0, 15.0, 6.0, 20.0)}),
        ('BS = H3 own (FR mat)', W + r'fuel rod gun\fuel rod', 'shot',
         {'dmg': 73.0, 'radius': (0.3, 1.1), 'rate': 1 / 0.3, 'mag': 6, 'reload': 95 / 30.0,
          'speed': 16.0, 'range': 20.0, 'aim': (4.0, 15.0, 6.0, 20.0), 'charge': 0.0}),
        # 315 x 73/240; 0.5 x 0.3/0.9, 2 x 1.1/2; 2.0 s x 0.3/0.8; 2 x 6/2; 4.17 s x 95/116;
        # 12 x 16/8; 128 x 20/175; aim 0 x 4/5, 35 x 15/25; 12 x 6/10, 35 x 20/25
        # 2026-10-09: x 73/440 -- the rocket's direct hit WITH its aoe spike bump 200 (the user's
        # pick on the Spartan Laser's A/B; was 73/240 = 95.8)
        ('BS = RL ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'dmg': 52.3, 'radius': (0.167, 1.1), 'rate': 1 / 0.75, 'mag': 6,
          'reload': 4.1667 * 95 / 116, 'speed': 24.0, 'range': 14.6,
          'aim': (0.0, 21.0, 7.2, 28.0)}),
        # 75 x 73/60; 0.5 x 0.3/0.5, 1.5 x 1.1/1.5; 1.25 s x 0.3/0.4; 4 x 6/5; 3.0 s x 95/90;
        # 14 x 16/15; aim 4 x 4/4, 25 x 15/25; 6 x 6/6, 25 x 20/25 (= Halo 3's own)
        ('BS = Fuel Rod ratio', W + r'fuel rod gun\fuel rod', 'shot',
         {'dmg': 91.25, 'radius': (0.3, 1.1), 'rate': 1 / 0.9375, 'mag': 5,
          'reload': 3.0 * 95 / 90, 'speed': 14.9, 'aim': (4.0, 15.0, 6.0, 20.0),
          'charge': 0.0}),
        # 120 x 73/160; 1.5 x 0.3/0.5, 2.5 x 1.1/1.75 (the frag table: hunter armour x0.25);
        # the rest is Halo 3's own (a thrown grenade has no rate, magazine or aim)
        ('BS = Frag ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [W + r'frag grenade\explosion'], 'dmg': 54.75,
          'radius': (0.9, 1.57), 'rate': 1 / 0.3, 'mag': 6, 'reload': 95 / 30.0,
          'speed': 16.0, 'range': 20.0, 'aim': (4.0, 15.0, 6.0, 20.0)}),
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Frag grenade (1/s)', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [W + r'frag grenade\explosion'], 'radius': (1.5, 2.5), 'rate': 1.0,
          'nomag': True, 'speed': 0.0, 'range': 0.0, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Rocket Launcher melee', W + r'rocket launcher\rocket launcher', 'melee'),
        ('Fuel Rod melee', W + r'fuel rod gun\fuel rod', 'melee'),
        ('Spike Rifle (blade peer)', W + r'spiker\spiker', 'melee'),
        ('Mauler (blade peer)', W + r'mauler\mauler', 'melee'),
        ('Sword slash (restored)', W + r'energy sword\energy sword', 'melee'),
    ]},
    # the SPARTAN LASER (wave A8), step 4a. Halo 3 (H3EK 2026-10-09): trigger 'spew-charge',
    # charge 2.5 s; while charging barrel 0 fires the no-damage tracer at 20/s; charged, barrel 1
    # fires 5 beam rounds at 30/s (one firing effect a burst), heat 1 a round (one shot
    # overheats: vent (1 - 0.1) / 0.4 = 2.25 s), age 0.04 a round = 0.2 a shot = 5 shots a
    # battery. A round = the projectile's DETONATION damage 20 (radius 0..0.6, core 0.15) + the
    # aoe spike bump 94 inside 0.15 = 114 on a direct hit -> 570 a shot (the bump is what lets
    # it one-shot a Halo 3 Spartan: hard_metal_thin body and energy_shield_thin both x0.5 to
    # 'laser'; 100 could not). Damage group 'laser' = explosion_large (the rocket's) except
    # hard_metal_solid (Hunter armour) 0.5 vs 1. Cycle 2.5 + 0.13 + 2.25 = 4.88 s -> 117 dps
    # (Halo 3 sniper 80 / 0.7 s = 114). One shot a row here: 'dmg' = the whole 5-round shot.
    'spartan_laser': {'port': 'Spartan Laser', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); the charged trigger pair is
        # read as one shot a charge + a vent (weapon())
        ('Spartan Laser (port)', W + r'spartan laser\spartan laser', 'shot'),
        ('Spartan Laser melee (port)', W + r'spartan laser\spartan laser', 'melee'),
        ('SL = H3 own (RL mat)', W + r'rocket launcher\rocket launcher', 'shot',
         {'dmg': 570.0, 'radius': (0.0, 0.6), 'rate': 1 / 4.88, 'charge': 2.5, 'nomag': True,
          'speed': 4000.0, 'range': 120.0, 'aim': (1.0, 25.0, 5.0, 25.0),
          'heat': (1.0, 1.0, 0.4, 0.1), 'age': 0.2, 'mods': {'hunter_armor': 0.5}}),
        # 101 x 570/80; cycle 4.88 x 1.43/2 = 3.49 s (charge 2.5 x 3.49/4.88 = 1.79); range
        # 120 x 1000/500; aim 1 x 1/1, 35 x 25/10; 2 x 5/4, 35 x 25/14; bullet table + the
        # laser's differences to bullet_fast: shields x0.5 (elite 2 -> 1, cyborg 0.5),
        # sentinel (hard metal thin) 0.2 -> 0.1; Flood stays 0.05 (2/2); Hunter 0.5 (0/0)
        ('SL = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 719.6, 'rate': 1 / 3.49, 'charge': 1.79, 'nomag': True, 'speed': 3333.0,
          'range': 240.0, 'aim': (1.0, 87.5, 2.5, 62.5), 'heat': (1.0, 1.0, 0.56, 0.1),
          'age': 0.2, 'mods': {'elite_energy_shield': 1.0, 'cyborg_energy_shield': 0.5,
                               'sentinel': 0.1}}),
        # 315 x 570/440 (both with their spike bump); cycle by the SUSTAINED rate (2 rockets a
        # 0.8 + 3.87 s / 2 + 4.17 s: x0.75) 4.88 / 0.75 = 6.5 s, charge 3.33; radius 0.6 x 2/2;
        # range 120 x 128/175; aim 1 x 12/10 (0/5 is degenerate: the sibling's ratio), 35 x
        # 25/25; 5 x 12/10, 35; the rocket's table, Hunter armour x0.5 (laser / explosion_large)
        ('SL = RL ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'dmg': 408.0, 'radius': (0.0, 0.6), 'rate': 1 / 6.5, 'charge': 3.33, 'nomag': True,
          'speed': 4000.0, 'range': 88.0, 'aim': (1.2, 35.0, 6.0, 35.0),
          'heat': (1.0, 1.0, 0.3, 0.1), 'age': 0.2, 'mods': {'hunter_armor': 0.5}}),
        # the same without either spike bump (the Brute Shot's ratio used the rocket's 240): 315 x 100/240
        ('SL = RL ratio, no bump', W + r'rocket launcher\rocket launcher', 'shot',
         {'dmg': 131.25, 'radius': (0.0, 0.6), 'rate': 1 / 6.5, 'charge': 3.33, 'nomag': True,
          'speed': 4000.0, 'range': 88.0, 'aim': (1.2, 35.0, 6.0, 35.0),
          'heat': (1.0, 1.0, 0.3, 0.1), 'age': 0.2, 'mods': {'hunter_armor': 0.5}}),
        # 4.64 x 570/4; rate x15/30 (Halo 1's measured cap) -> cycle 9.76 s, charge 5.0; age
        # 0.2 x 0.012/0.003 = 0.8 (1.25 shots a battery); range, aim = Halo 3's (equal there);
        # beam table + laser / plasma_fast: shields x0.5 (2 -> 1), Flood 1, sentinel 2 -> 1
        ('SL = Sentinel Beam ratio', W + r'sentinel beam\sentinel beam', 'shot',
         {'dmg': 661.0, 'rate': 1 / 9.76, 'charge': 5.0, 'speed': 4000.0, 'range': 120.0,
          'aim': (1.0, 25.0, 5.0, 25.0), 'heat': (1.0, 1.0, 0.2, 0.1), 'age': 0.8,
          'mods': {'elite_energy_shield': 1.0, 'cyborg_energy_shield': 1.0, 'sentinel': 1.0}}),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Sentinel Beam (peer)', W + r'sentinel beam\sentinel beam', 'shot', {'rate': 15.0}),
    ], 'enemies': [
        ('Sentinel', r'characters\sentinel\sentinel', 'sentinel'),
        ('Flood combat (elite)', r'characters\floodcombat elite\floodcombat elite plasma rifle',
         'floodcombat elite'),
    ]},
    # the Gravity Hammer (wave A9), step 4a. Halo 3 (H3EK, 2026-10-10): a swing = the shared
    # `smash_melee` 80 (no radius) PLUS `gravity_hammer_explosion` 50..160 over 0.75 -> 1.5 wu,
    # acceleration 3.5 (no aoe spike on either), set off by the strike's animation effect hit
    # or miss: 240 a direct swing (upper bounds, the Spartan Laser's rule), every 38 fr = 1.27 s;
    # the lunge is `crush_melee` 150 + the explosion = 310 (46 fr). Energy: campaign external
    # aging 0.05 a swing (20 swings; MP 0.0835). Aim 10 / 1.75, 10 / 6.
    # Ratio rows = H1 yardstick melee x H3 hammer / H3 yardstick melee, the same factor on both
    # parts; interval x H1 melee anim / H3 melee anim; aim per field. Materials: the smash on
    # the H1 sword's melee table (all x1), the explosion on the rocket's (H3 explosion_small =
    # _large for Halo 1 except soft flood flesh x1: the Brute Shot's finding)
    'gravity_hammer': {'port': 'Gravity Hammer', 'weapons': [
        # the BUILT port (step 5b): its strike (impact crush + the blast) every 46 fr, and its
        # pommel jab (+ --balanced rows)
        ('Gravity Hammer (port)', W + r'gravity hammer\gravity hammer', 'shot'),
        ('GH pommel jab (port)', W + r'gravity hammer\gravity hammer', 'melee'),
        ('GH = H3 own', W + r'energy sword\energy sword', 'melee',
         {'parts': [(W + r'energy sword\melee', 80.0),
                    (W + r'rocket launcher\explosion', 160.0, (0.75, 1.5),
                     {'flood_combat_form': 1.0})],
          'interval': 38 / 30.0, 'aim': (10.0, 1.75, 10.0, 6.0)}),
        ('GH lunge = H3 own', W + r'energy sword\energy sword', 'melee',
         {'parts': [(W + r'energy sword\melee', 150.0),
                    (W + r'rocket launcher\explosion', 160.0, (0.75, 1.5),
                     {'flood_combat_form': 1.0})],
          'interval': 46 / 30.0, 'aim': (10.0, 1.75, 10.0, 6.0)}),
        # sword: 151/150 (dash_melee); 0.80 s / 24 fr = x1; aim = Halo 3's (the H1 tag has H3's)
        ('GH = Sword ratio', W + r'energy sword\energy sword', 'melee',
         {'parts': [(W + r'energy sword\melee', 80.53),
                    (W + r'rocket launcher\explosion', 161.07, (0.75, 1.5),
                     {'flood_combat_form': 1.0})],
          'interval': 38 / 30.0, 'aim': (10.0, 1.75, 10.0, 6.0)}),
        # AR: 55/70 (strike_melee); 1.23 s / 30 fr; aim 6/25 12/25 over H3's 5/15 10/20
        ('GH = AR melee ratio', W + r'energy sword\energy sword', 'melee',
         {'parts': [(W + r'energy sword\melee', 62.86),
                    (W + r'rocket launcher\explosion', 125.71, (0.75, 1.5),
                     {'flood_combat_form': 1.0})],
          'interval': 1.562, 'aim': (12.0, 2.92, 12.0, 7.5)}),
        # RL: 55/80 (smash_melee, the hammer's own swing damage); 1.73 s / 42 fr; aim 0/35 12/35
        # over H3's 5/25 10/25
        ('GH = RL melee ratio', W + r'energy sword\energy sword', 'melee',
         {'parts': [(W + r'energy sword\melee', 55.0),
                    (W + r'rocket launcher\explosion', 110.0, (0.75, 1.5),
                     {'flood_combat_form': 1.0})],
          'interval': 1.568, 'aim': (0.0, 2.45, 12.0, 8.4)}),
        # restored fuel rod: 55/80 (H3 flak smash_melee); 1.40 s / 42 fr = x1; aim = H3's
        ('GH = Fuel Rod melee ratio', W + r'energy sword\energy sword', 'melee',
         {'parts': [(W + r'energy sword\melee', 55.0),
                    (W + r'rocket launcher\explosion', 110.0, (0.75, 1.5),
                     {'flood_combat_form': 1.0})],
          'interval': 38 / 30.0, 'aim': (10.0, 1.75, 10.0, 6.0)}),
        # oddball: 80/150 (oneshot_melee); 0.93 s / 34 fr; aim 0/0 (H1 ball has none)
        ('GH = Oddball ratio', W + r'energy sword\energy sword', 'melee',
         {'parts': [(W + r'energy sword\melee', 42.67),
                    (W + r'rocket launcher\explosion', 85.33, (0.75, 1.5),
                     {'flood_combat_form': 1.0})],
          'interval': 1.043, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Sword slash (restored)', W + r'energy sword\energy sword', 'melee'),
        ('Sword lunge (restored)', W + r'energy sword\energy sword', 'shot'),
        ('Rocket Launcher melee', W + r'rocket launcher\rocket launcher', 'melee'),
        ('Fuel Rod melee', W + r'fuel rod gun\fuel rod', 'melee'),
        ('Assault Rifle melee', W + r'assault rifle\assault rifle', 'melee'),
        ('Oddball melee', W + r'ball\ball', 'melee'),
        ('Shotgun', W + r'shotgun\shotgun', 'shot'),
    ], 'enemies': [
        ('Flood combat (elite)', r'characters\floodcombat elite\floodcombat elite plasma rifle',
         'floodcombat elite'),
    ]},
    # the DMR (wave B1, the REACH pilot), step 4a. Reach (HREK 2026-10-10, h3_weapon_values
    # --kit reach): DMR 17.5 (bullet_fast, headshots) per 0.33 s recovery, rounds/s 3 = 3.0/s,
    # 15 (45 / 75), reload 68 fr empty / 59 full, error 0.15 -> 2, zoom 1 (3x), 3000 wu/s,
    # range 250, aim 2.25/20 5/20, strike_melee; magnum 17.5 (bullet_slow) per 0.19 s =
    # 5.26/s, 8 (24 / 48), 50 / 51 fr, error 0.6 -> 4, zoom 2x, 3000, range 100, aim 2.25/18
    # 4.5/18; sniper 80 (sniper group) per 0.75 s = 1.33/s, 4 (12 / 24), 86 / 72 fr, error
    # 0.08 -> 4, zoom 2 (4, 10), 6000, range 500, aim 0.8/20 1.6/20. Halo 1: pistol 25 x
    # 3.5/s, 12 (60 / 120), 67 fr, error 0.2 -> 2, zoom 2x, 300 wu/s, range 40, aim 3/30 6/30;
    # sniper 101 x 2/s, 4 (12 / 24), 94 fr, error 0.5, zoom 2 (2, 8), 1000, range 1000, aim
    # 1/35 2/35. Ratio rule = H1 yardstick x Reach DMR / Reach yardstick.
    'dmr': {'port': 'DMR', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); semi-automatic, the tag's
        # rate is the cap (3.0/s default, 4.5/s balanced)
        ('DMR (port)', W + r'dmr\dmr', 'shot'),
        # Reach's own numbers (the DEFAULT, wave rule) on each candidate's bullet materials
        ('DMR = Reach own (pistol)', W + r'pistol\pistol', 'shot',
         {'dmg': 17.5, 'rate': 3.0, 'mag': 15, 'reload': 68 / 30.0, 'speed': 3000.0,
          'range': 250.0, 'aim': (2.25, 20.0, 5.0, 20.0)}),
        ('DMR = Reach own (sniper)', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 17.5, 'rate': 3.0, 'mag': 15, 'reload': 68 / 30.0, 'speed': 3000.0,
          'range': 250.0, 'aim': (2.25, 20.0, 5.0, 20.0)}),
        # 25 x 17.5/17.5; 3.5/s x 3.0/5.26; 12 x 15/8; 67 fr x 68/50; 40 x 250/100;
        # aim 3 x 2.25/2.25, 30 x 20/18; 6 x 5/4.5, 30 x 20/18
        ('DMR = Pistol ratio', W + r'pistol\pistol', 'shot',
         {'dmg': 25.0, 'rate': 3.5 * 3.0 / (1 / 0.19), 'mag': 22, 'reload': 67 * 68 / 50 / 30.0,
          'range': 100.0, 'aim': (3.0, 33.3, 6.67, 33.3)}),
        # 101 x 17.5/80; 2/s x 3.0/1.33; 4 x 15/4; 94 fr x 68/86; 1000 x 3000/6000; 1000 x
        # 250/500; aim 1 x 2.25/0.8, 35 x 20/20; 2 x 5/1.6, 35
        ('DMR = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 101 * 17.5 / 80, 'rate': 2.0 * 3.0 / (1 / 0.75), 'mag': 15,
          'reload': 94 * 68 / 86 / 30.0, 'speed': 500.0, 'range': 500.0,
          'aim': (2.81, 35.0, 6.25, 35.0)}),
        # the user's pick (sniper ratio) on the PISTOL bullet's materials (a pistol template)
        ('DMR = Sniper ratio (pistol)', W + r'pistol\pistol', 'shot',
         {'dmg': 101 * 17.5 / 80, 'rate': 2.0 * 3.0 / (1 / 0.75), 'mag': 15,
          'reload': 94 * 68 / 86 / 30.0, 'speed': 500.0, 'range': 500.0,
          'aim': (2.81, 35.0, 6.25, 35.0)}),
        ('Pistol', W + r'pistol\pistol', 'shot'),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('Battle Rifle (port peer)', W + r'battle rifle\battle rifle', 'shot',
         {'burst': (3, 0.1, 0.413)}),
    ]},
    # the NEEDLE RIFLE (wave B2), step 4a. Reach (HREK 2026-10-10, h3_weapon_values --kit
    # reach + the shard's damage effects): needle rifle 6 IMPACT (group needle; flags
    # headshots) per 0.25 s = 4/s semi-auto, 21 (63 / 105), reload 82 fr both, error 0.15 ->
    # 2, zoom 1 (2x), 1500 wu/s, range 250, aim 2.25/25 5/25; SUPERCOMBINE at 3 stuck needles
    # (super det. time 0.05 s): attached super detonation 350 (35 lower, explosion_small,
    # 'affects model targets') + super detonation 40 (r 0.375-1.25) = 390. Needler 6 impact
    # at 8 -> 12/s, 24 (72 / 120), 44 fr, 11 wu/s homing, range 26, aim 8/26 16/26, the SAME
    # 350 + 40 at 6 needles (0.35 s). Magnum 17.5 / 5.26/s / 8 / 50 fr / 3000 / 100 / 2.25/18
    # 4.5/18; sniper 80 / 1.33/s / 4 / 86 fr / 6000 / 500 / 0.8/20 1.6/20. Halo 1: needle
    # impact 0, `detonation damage` 10 when it BURSTS 0.75 s after sticking, the
    # supercombine `explosion` 60 (40-80, Elite shields x4, Flood x2) at SEVEN stuck needles
    # (engine-hardcoded, c20); needler 10/s (3 -> 10), 20 (80 / 80), 70 fr, 4 wu/s guided,
    # range 20, aim 6/25 12/25. A port needle on Halo 1's 0.75 s timer at 4/s never has 7
    # stuck at once ('timer' below): the supercombine needs a longer attached life.
    # PICK (user, 2026-10-10): the NEEDLER, fired like a precision weapon; the port's OWN
    # supercombine (Halo 1's projectile names its own super_detonation effect; only the
    # count 7 is the engine's). Default = Reach's 390 at 7, stuck 4 s; balanced = 60 at 7
    # (the needler's ratio), stuck 0.75 s (the needler ratio) x 6/2 shot intervals (7 needles
    # in Halo 1, 3 in Reach) = 2.25 s -- x7/3 (1.75 s) misses 1.8 s at the 3.33/s cap.
    # Every row: the needle's materials (`detonation damage`); the super on `explosion`'s.
    'needle_rifle': {'port': 'Needle Rifle', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); its supercombine = its own
        # `supercombine` damage (390 default / 60 balanced via the rows) at Halo 1's 7, stuck 4 s /
        # 2.25 s (semi-automatic: the tag rate is the cap)
        ('Needle Rifle (port)', W + r'needle rifle\needle rifle', 'shot',
         {'super': (7, W + r'needle rifle\supercombine', None), 'timer': 'tag'}),
        ('NR = Reach own, no super', W + r'needler\needler', 'shot',
         {'dmg': 6.0, 'rate': 4.0, 'mag': 21, 'reload': 82 / 30.0, 'speed': 1500.0,
          'range': 250.0, 'aim': (2.25, 25.0, 5.0, 25.0),
          'damage_tags': [W + r'needler\detonation damage']}),
        # Reach's own count (3) would need a halo1.dll change: the engine's 7 is fixed
        ('NR = Reach own, super @3', W + r'needler\needler', 'shot',
         {'dmg': 6.0, 'rate': 4.0, 'mag': 21, 'reload': 82 / 30.0, 'speed': 1500.0,
          'range': 250.0, 'aim': (2.25, 25.0, 5.0, 25.0),
          'damage_tags': [W + r'needler\detonation damage'],
          'super': (3, W + r'needler\explosion', 390.0), 'timer': 4.0}),
        ('NR = Reach own, super @7', W + r'needler\needler', 'shot',
         {'dmg': 6.0, 'rate': 4.0, 'mag': 21, 'reload': 82 / 30.0, 'speed': 1500.0,
          'range': 250.0, 'aim': (2.25, 25.0, 5.0, 25.0),
          'damage_tags': [W + r'needler\detonation damage'],
          'super': (7, W + r'needler\explosion', 390.0), 'timer': 4.0}),
        # 10 x 6/6; 10/s x 4/12; 20 x 21/24 = 17.5; 70 fr x 82/44; 4 x 1500/11; 20 x 250/26;
        # aim 6 x 2.25/8, 25 x 25/26; 12 x 5/16, 25 x 25/26; super 60 x 390/390 at 7
        ('NR = Needler ratio, no super', W + r'needler\needler', 'shot',
         {'dmg': 10.0, 'rate': 10.0 * 4 / 12, 'mag': 18, 'reload': 70 * 82 / 44 / 30.0,
          'speed': 545.0, 'range': 192.0, 'aim': (1.69, 24.0, 3.75, 24.0),
          'damage_tags': [W + r'needler\detonation damage']}),
        ('NR = Needler ratio, super @7', W + r'needler\needler', 'shot',
         {'dmg': 10.0, 'rate': 10.0 * 4 / 12, 'mag': 18, 'reload': 70 * 82 / 44 / 30.0,
          'speed': 545.0, 'range': 192.0, 'aim': (1.69, 24.0, 3.75, 24.0),
          'damage_tags': [W + r'needler\detonation damage'],
          'super': (7, W + r'needler\explosion', 60.0), 'timer': 2.25}),
        # 25 x 6/17.5; 3.5/s x 4/5.26; 12 x 21/8; 67 fr x 82/50; 300 x 1500/3000; 40 x
        # 250/100; aim 3 x 2.25/2.25, 30 x 25/18; 6 x 5/4.5, 30 x 25/18 (no super in the pistol)
        ('NR = Pistol ratio, no super', W + r'needler\needler', 'shot',
         {'dmg': 25 * 6 / 17.5, 'rate': 3.5 * 4 / (1 / 0.19), 'mag': 32,
          'reload': 67 * 82 / 50 / 30.0, 'speed': 150.0, 'range': 100.0,
          'aim': (3.0, 41.7, 6.67, 41.7), 'damage_tags': [W + r'needler\detonation damage']}),
        ('NR = Pistol ratio, super @7', W + r'needler\needler', 'shot',
         {'dmg': 25 * 6 / 17.5, 'rate': 3.5 * 4 / (1 / 0.19), 'mag': 32,
          'reload': 67 * 82 / 50 / 30.0, 'speed': 150.0, 'range': 100.0,
          'aim': (3.0, 41.7, 6.67, 41.7), 'damage_tags': [W + r'needler\detonation damage'],
          'super': (7, W + r'needler\explosion', 60.0), 'timer': 4.0}),
        # 101 x 6/80; 2/s x 4/1.33; 4 x 21/4; 94 fr x 82/86; 1000 x 1500/6000; 1000 x
        # 250/500; aim 1 x 2.25/0.8, 35 x 25/20; 2 x 5/1.6, 35 x 25/20
        ('NR = Sniper ratio, no super', W + r'needler\needler', 'shot',
         {'dmg': 101 * 6 / 80, 'rate': 2.0 * 4 / (1 / 0.75), 'mag': 21,
          'reload': 94 * 82 / 86 / 30.0, 'speed': 250.0, 'range': 500.0,
          'aim': (2.81, 43.75, 6.25, 43.75), 'damage_tags': [W + r'needler\detonation damage']}),
        ('NR = Sniper ratio, super @7', W + r'needler\needler', 'shot',
         {'dmg': 101 * 6 / 80, 'rate': 2.0 * 4 / (1 / 0.75), 'mag': 21,
          'reload': 94 * 82 / 86 / 30.0, 'speed': 250.0, 'range': 500.0,
          'aim': (2.81, 43.75, 6.25, 43.75), 'damage_tags': [W + r'needler\detonation damage'],
          'super': (7, W + r'needler\explosion', 60.0), 'timer': 4.0}),
        # Halo 1's needler, both ways: damage 0.75 s after the last needle sticks
        ('Needler (no supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage'], 'delay': 0.75}),
        ('Needler (supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage'], 'delay': 0.75,
          'super': (7, W + r'needler\explosion', 60.0), 'timer': 0.75}),
        ('Pistol', W + r'pistol\pistol', 'shot'),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('DMR (port peer)', W + r'dmr\dmr', 'shot'),
    ]},
    # the PLASMA REPEATER (wave B3), step 4a. Reach (HREK 2026-10-11, h3_weapon_values + its
    # weapon FUNCTIONS through ManagedBlam's own Evaluate; semantics from tool.exe's field
    # docs): 5.834 -> 7 (mean 6.42) plasma_fast; rate 15 -> 3 by heat^1.5
    # (heat_driven_rate_of_fire); heat 0.03 a TICK the barrel fires (the per-round field is
    # 0); 'never overheats' (heat stops at 1, the gun keeps firing at 3/s -- the 0.971
    # auto_venting function only drives a steam effect); passive loss = the heat_loss
    # function 0.25/s cold -> 0.06/s hot (the 0.0333 field is overridden); MANUAL vent on
    # reload, 2.5 s, to heat 0, can be cut short; battery 0.005 (200), 25 -> 35 wu/s, range
    # 100, error 0.4 -> 3, aim 5/15 10/20. Reach's plasma rifle 6 -> 9/s, heat 0.15 a round,
    # loss 0.8525 / 0.35 overheated, recovery 0.1, battery 0.0025, 25 wu/s, range 40, 10
    # plasma_slow, aim 5/12 9/18; plasma pistol 16, heat 0.14, loss 0.6 / 0.45, campaign
    # battery 0.002, 20 -> 30 wu/s, range 40, aim 4/20 8/20. Halo 1: plasma rifle 13, 7 -> 10/s
    # over 1.8 s held (the trigger's own clock, not heat), heat 0.08 a round, ONE loss 0.3,
    # recovery 0.25, battery 0.005, 50 wu/s, aim 5/25 12/25; plasma pistol 18 tapped, heat
    # 0.16, loss 0.65, recovery 0.25, battery 0.002, 25 wu/s, range 50, aim 5/20 12/20.
    # Halo 1 cannot drive a rate by heat: its trigger goes from -> to over the HELD time
    # ('time' rate) and back over its deceleration time; no manual vent.
    'plasma_repeater': {'port': 'Plasma Repeater', 'weapons': [
        # the BUILT port (5b, 2026-10-11, after boot 6): its tags under Halo 1's measured trigger
        # (`heat_model` 'tag': h1_ticks, cooling while firing) -- default 20 -> 3.05 over 1.35 s,
        # 0.12 heat, vent 2.5 s; BALANCED the catalog's rows written out (apply_rows does not
        # reach a heat model): 7.584 / 7.584-9.1, 20 -> 3.4 over 2.9 s, 0.0714 heat, loss 1/2.9,
        # battery 0.01, the fast/slow materials, 50 -> 70 wu/s, Halo 1-style aim
        ('Plasma Repeater (port)', W + r'plasma repeater\plasma repeater', 'shot',
         {'heat_model': 'tag'}),
        ('Plasma Repeater balanced', W + r'plasma repeater\plasma repeater', 'shot',
         {'dmg': 8.34, 'speed': 50.0, 'aim': (5.0, 31.25, 13.33, 27.78), 'age': 0.01,
          'mods': dict(RP_FAST_SLOW),
          'heat_model': {'rate': ('time', 20.0, 3.4, 2.9), 'hpr': 0.0714, 'oh': 1.0,
                         'loss': 1 / 2.9, 'rec': 0.01, 'cool_firing': True, 'h1_ticks': True}}),
        ('RP = Reach own (true)', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 6.417, 'speed': 25.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0),
          'age': 0.005, 'heat_model': dict(RP_REACH)}),
        # Halo 1 approximation A: no heat at all; the rate falls 15 -> 3 over 1.4 s held (the
        # same rounds as Reach by the time Reach is fully hot, 1.11 s) and recovers over the
        # deceleration time; no heat meter, no vent
        ('RP = Reach own, H1 A', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 6.417, 'speed': 25.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0),
          'age': 0.005, 'heat_model': dict(RP_REACH, rate=('time', 15.0, 3.0, 1.4),
                                           hpt=0.0)}),
        # approximation B (user 2026-10-11: the OVERHEAT stands in for the vent; the rate decline
        # must follow the heat): Reach is fully hot after 14 rounds DRAINING (heat revisit
        # 2026-10-14; 12 under the old no-drain rule) -> heat 0.106 (probed: 0.108 overheated on the 13th), ramp 20 -> 3.05 over 1.6 s
        # (fitted: every shot within a tick of Reach's), overheat = the 2.5 s vent (one loss 0.4
        # to 0), deceleration time 2.5 s
        ('RP = Reach own, H1 B', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 6.417, 'speed': 25.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0),
          'age': 0.005, 'heat_model': {'rate': ('time', 20.0, 3.05, 1.6), 'hpr': 0.106,
                                       'oh': 1.0, 'loss': 0.4, 'rec': 0.01, 'cool_firing': True,
                                       'h1_ticks': True}}),
        # PLASMA RIFLE ratio (H1 PR x repeater / Reach PR): 13 x 6.42/10 = 8.34; rate 10 x 15/9
        # = 16.7 (Halo 1's 15/s cap) -> 7 x 3/6 = 3.5; heat 0.03 x 0.08/0.15 = 0.016 a tick (hot
        # in 2.1 s); loss x 0.3/0.8525: 0.088 -> 0.021; vent 2.5 x 0.35/0.3 = 2.9 s; battery
        # 0.005 x 0.005/0.0025 = 0.01 (100); 50 x 25/25 = 50 -> 70 wu/s; aim 5 x 5/5, 25 x
        # 15/12; 12 x 10/9, 25 x 20/18; error 0.5 deg x 0.4/1.3 = 0.15 -> 5 x 3/3.5 = 4.3
        ('RP = PR ratio (true)', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.34, 'speed': 50.0, 'aim': (5.0, 31.25, 13.3, 27.8), 'age': 0.01,
          'heat_model': {'rate': ('heat', 15.0, 3.5, 1.5), 'hpr': 0.0, 'hpt': 0.016,
                         'oh': None, 'rec': 0.0, 'vent': 2.9, 'cool_firing': True,
                         'loss': [(h, 0.352 * l) for h, l in RP_REACH['loss']]}}),
        # materials: the bolt's table x Reach's plasma_fast / plasma_slow (RP_FAST_SLOW); or the
        # Carbine's precedent (plasma_fast = a bullet on shields: shields x1)
        ('RP = PR ratio, fast/slow', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.34, 'speed': 50.0, 'aim': (5.0, 31.25, 13.3, 27.8), 'age': 0.01,
          'mods': dict(RP_FAST_SLOW),
          'heat_model': {'rate': ('heat', 15.0, 3.5, 1.5), 'hpr': 0.0, 'hpt': 0.016,
                         'oh': None, 'rec': 0.0, 'vent': 2.9, 'cool_firing': True,
                         'loss': [(h, 0.352 * l) for h, l in RP_REACH['loss']]}}),
        ('RP = PR ratio, shields x1', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.34, 'speed': 50.0, 'aim': (5.0, 31.25, 13.3, 27.8), 'age': 0.01,
          'mods': {'elite_energy_shield': 1.0, 'cyborg_energy_shield': 1.0},
          'heat_model': {'rate': ('heat', 15.0, 3.5, 1.5), 'hpr': 0.0, 'hpt': 0.016,
                         'oh': None, 'rec': 0.0, 'vent': 2.9, 'cool_firing': True,
                         'loss': [(h, 0.352 * l) for h, l in RP_REACH['loss']]}}),
        ('RP = PR ratio, H1 A', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.34, 'speed': 50.0, 'aim': (5.0, 31.25, 13.3, 27.8), 'age': 0.01,
          'heat_model': {'rate': ('time', 15.0, 3.5, 2.6), 'hpr': 0.0, 'oh': None,
                         'rec': 0.0, 'loss': 0.0}}),
        # BALANCED (user): PR ratio, H1 B (24 rounds hot draining -> 0.072, ramp 2.9 s fitted, vent
        # 2.9 s; heat revisit 2026-10-14 0.0714, was 22 rounds / 0.077 / 2.6 s)
        # on the bolt's table x Reach's plasma_fast / plasma_slow per armour class
        ('RP = PR ratio, H1 B', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.34, 'speed': 50.0, 'aim': (5.0, 31.25, 13.3, 27.8), 'age': 0.01,
          'mods': dict(RP_FAST_SLOW),
          'heat_model': {'rate': ('time', 20.0, 3.4, 2.9), 'hpr': 0.0714, 'oh': 1.0,
                         'loss': 1 / 2.9, 'rec': 0.01, 'cool_firing': True, 'h1_ticks': True}}),
        # PLASMA PISTOL ratio: 18 x 6.42/16 = 7.22; rate: the pistol is tapped -> Reach's own;
        # heat 0.03 x 0.16/0.14 = 0.034 a tick; loss x 0.65/0.6; vent 2.5 x 0.45/0.65 = 1.7 s;
        # battery 0.002 x 0.005/0.002 = 0.005 (200); 25 x 25/20 = 31 wu/s; range 50 x 100/40 =
        # 125; aim 5 x 5/4, 20 x 15/20; 12 x 10/8, 20 x 20/20
        ('RP = PP ratio (true)', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 7.22, 'speed': 31.25, 'range': 125.0, 'aim': (6.25, 15.0, 15.0, 20.0),
          'age': 0.005,
          'heat_model': {'rate': ('heat', 15.0, 3.0, 1.5), 'hpr': 0.0, 'hpt': 0.0343,
                         'oh': None, 'rec': 0.0, 'vent': 1.7, 'cool_firing': True,
                         'loss': [(h, 1.083 * l) for h, l in RP_REACH['loss']]}}),
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot', {'heat_model': 'tag'}),
        ('Plasma Pistol (tap 5/s)', W + r'plasma pistol\plasma pistol', 'shot',
         {'rate': 5.0, 'charge': 0.0, 'heat_sim': True}),
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Needler (no supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage'], 'delay': 0.75}),
    ]},
    # the GRENADE LAUNCHER (wave B4), step 4a. Reach (HREK 2026-10-12): trigger 'latch-tether',
    # recovery 0.5 s, 1 / 8 / 16, reload 63 / 59 fr. A direct hit = impact 25 (collision) +
    # the explosion 0..180 over 0.75 -> 2.25 (core 0.6, explosion_small); the rocket 200 + 0..240
    # over 0.75 -> 2.5 (explosion_large) = 440, no aoe spike bump in Reach; the frag 0..160 over
    # 0.675 -> 2.25; the fuel rod 100 + 0..60 over 0.5 -> 2.25. HELD (tethered) and released: the
    # tethered explosion 180 over 0.001 -> 1 + the EMP 100 (`emp`: shields only, thin x0.5, thick
    # x0.25, flesh 0) over 0.25 -> 2.5. A row's parts: (explosion, impact[, EMP])
    'grenade_launcher': {'port': 'Grenade Launcher', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); the tap trigger (its 0.5 s charge
        # caps it at one grenade a 0.5 s, reloading after each)
        ('Grenade Launcher (port)', W + r'grenade launcher\grenade launcher', 'shot'),
        ('Grenade Launcher melee (port)', W + r'grenade launcher\grenade launcher', 'melee'),
        ('GL = Reach own', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 180.0, (0.75, 2.25)), (RLX, 25.0, (0.0, 0.0))], 'rate': 2.0, 'mag': 1,
          'reload': 63 / 30.0, 'speed': 12.5, 'range': 100.0, 'aim': (4.0, 15.0, 8.0, 15.0)}),
        # the same on the rocket table x Reach's explosion_small / explosion_large per armour
        # class (the Plasma Repeater's balanced-materials precedent)
        ('GL = Reach own, Reach mat', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 180.0, (0.75, 2.25), GL_SMALL_LARGE), (RLX, 25.0, (0.0, 0.0))],
          'rate': 2.0, 'mag': 1, 'reload': 63 / 30.0, 'speed': 12.5, 'range': 100.0,
          'aim': (4.0, 15.0, 8.0, 15.0)}),
        # RL ratio by the DIRECT HIT (the spike-bump precedent: a whole hit against a whole hit):
        # 315 x 180/440, 315 x 25/440; radius 0.5 x 0.75/0.75, 2.0 x 2.25/2.5; 2.0 s x 0.5/0.8;
        # 2 x 1/2 (4 x 8/4, 8 x 16/8 = Reach's own); 125 fr x 63/116; 12 x 12.5/8; 128 x 100/175;
        # aim 0 x 4/5, 35 x 15/60; 12 x 8/10, 35 x 15/25
        ('GL = RL ratio (hit)', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 128.86, (0.5, 1.8)), (RLX, 17.9, (0.0, 0.0))], 'rate': 0.8, 'mag': 1,
          'reload': 4.1667 * 63 / 116, 'speed': 18.75, 'range': 73.1,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # RL ratio PER PART: the explosion 315 x 180/240; the impact has no Halo 1 side (the
        # rocket's is 0) -> Reach's own 25
        ('GL = RL ratio (parts)', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 236.25, (0.5, 1.8)), (RLX, 25.0, (0.0, 0.0))], 'rate': 0.8, 'mag': 1,
          'reload': 4.1667 * 63 / 116, 'speed': 18.75, 'range': 73.1,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # Frag ratio: 120 x 180/160 on the frag table (Hunter armour x0.25); 1.5 x 0.75/0.675,
        # 2.5 x 2.25/2.25; impact, rate, magazine, aim: Reach's own (a thrown grenade has none)
        ('GL = Frag ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(FGX, 135.0, (1.67, 2.5)), (RLX, 25.0, (0.0, 0.0))], 'rate': 2.0, 'mag': 1,
          'reload': 63 / 30.0, 'speed': 12.5, 'range': 100.0, 'aim': (4.0, 15.0, 8.0, 15.0)}),
        # Fuel Rod ratio by the direct hit: 75 x 180/160, 75 x 25/160 on the fuel rod's table
        # (Hunters immune); 0.5 x 0.75/0.5, 1.5 x 2.25/2.25; 1.25 s x 0.5/0.4; 4 x 1/5 -> 1 (12 x
        # 8/20 = 5, 24 x 16/30 = 13); 3.0 s x 63/90; 14 x 12.5/15; aim 4 x 4/4, 25 x 15/25; 6 x
        # 8/8, 25 x 15/25; gravity 1.0 x 0.7/0.025 = 28 (a near-zero source: no ratio)
        ('GL = Fuel Rod ratio', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 84.4, (0.75, 1.5)), (FRX, 11.7, (0.0, 0.0))], 'rate': 0.64, 'mag': 1,
          'reload': 3.0 * 63 / 90, 'speed': 11.67, 'aim': (4.0, 15.0, 6.0, 15.0),
          'charge': 0.0}),
        # THE PICK (user, step 4a 2026-10-12): the FRAG ratio, its holes filled by the RL ratio.
        # Frag: explosion 120 x 180/160 (frag table; Reach's frag is explosion_small like the
        # GL: no group difference), radius 1.5 x 0.75/0.675, 2.5 x 2.25/2.25, velocity 10 x
        # 12.5/10 (the throw speed, both games 10) = Reach's own. Holes -> RL: impact 0 x 25/200
        # = 0, recovery 1.25 s, 1 / 8 / 16, reload 125 fr x 63/116, range 73.1, aim
        ('GL = Frag + RL holes', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(FGX, 135.0, (1.67, 2.5))], 'rate': 0.8, 'mag': 1,
          'reload': 4.1667 * 63 / 116, 'speed': 12.5, 'range': 73.1,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # its release (charge pair): frag ratio 135 over 1.5 x 0.001/0.675, 2.5 x 1/2.25 + the
        # EMP 35 (plasma pistol overcharge ratio) over 1.5 x 0.25/0.675, 2.5 x 2.5/2.25
        ('GL release = Frag + PP', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(FGX, 135.0, (0.002, 1.11)), (FGX, 35.0, (0.56, 2.78), EMP_H1)],
          'rate': 0.8, 'mag': 1, 'reload': 4.1667 * 63 / 116, 'speed': 12.5, 'range': 73.1,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        ('GL release = Reach own, frag', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(FGX, 180.0, (0.001, 1.0)), (FGX, 100.0, (0.25, 2.5), EMP_REACH)],
          'rate': 2.0, 'mag': 1, 'reload': 63 / 30.0, 'speed': 12.5, 'range': 100.0,
          'aim': (4.0, 15.0, 8.0, 15.0)}),
        ('GL = Reach own, frag mat', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(FGX, 180.0, (0.75, 2.25)), (FGX, 25.0, (0.0, 0.0))], 'rate': 2.0, 'mag': 1,
          'reload': 63 / 30.0, 'speed': 12.5, 'range': 100.0, 'aim': (4.0, 15.0, 8.0, 15.0)}),
        # HELD + released (tethered): no impact; Reach's own vs the RL ratio (180/440 x 315 over
        # 0 -> 0.8) + the EMP stand-in by the plasma pistol's overcharge: Halo 1's 70 x Reach EMP
        # 100 / Reach overcharge 200 (emp) = 35 on the overcharge's SHIELD modifiers only
        ('GL release = Reach own', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 180.0, (0.001, 1.0)), (RLX, 100.0, (0.25, 2.5), EMP_REACH)],
          'rate': 2.0, 'mag': 1, 'reload': 63 / 30.0, 'speed': 12.5, 'range': 100.0,
          'aim': (4.0, 15.0, 8.0, 15.0)}),
        ('GL release = RL+PP ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 128.86, (0.0, 0.8)), (RLX, 35.0, (0.2, 2.0), EMP_H1)], 'rate': 0.8,
          'mag': 1, 'reload': 4.1667 * 63 / 116, 'speed': 18.75, 'range': 73.1,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # peers
        ('Brute Shot port, default', W + r'brute shot\brute shot', 'shot'),
        ('Brute Shot port, balanced', W + r'brute shot\brute shot', 'shot',
         {'dmg': 52.3, 'radius': (0.167, 1.1), 'rate': 1 / 0.75, 'mag': 6,
          'reload': 4.1667 * 95 / 116, 'speed': 24.0, 'range': 14.6,
          'aim': (0.0, 21.0, 7.2, 28.0)}),
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Frag grenade (1/s)', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [FGX], 'radius': (1.5, 2.5), 'rate': 1.0,
          'nomag': True, 'speed': 0.0, 'range': 0.0, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Plasma Pistol overcharge', W + r'plasma pistol\plasma pistol', 'shot',
         {'damage_tags': [W + r'plasma rifle\charged bolt'], 'rate': 1 / 1.2, 'charge': 0.6,
          'nomag': True}),
    ]},
    # the FOCUS RIFLE (wave B7), step 4a. Reach (HREK 2026-10-12, h3_weapon_values --kit reach):
    # a spew beam 3 (plasma_fast) x 30/s = 90 dps, 4000 wu/s, range 120, error 0, heat 0.025 a
    # round, loss 0.35 / 0.23 overheated, recovery 0.1, battery 0.0016125 a round (campaign the
    # same: 620 rounds = 20.7 s), zoom 2 (3.5, 9.5), aim 2/10 4/10; Reach's plasma rifle 10
    # (plasma_slow) x 6 -> 9/s, heat 0.15, loss 0.8525 / 0.35, battery 0.0025; sniper 80
    # (sniper) / 0.75 s, zoom 4 / 10, aim 0.8/20 1.6/20, 6000 wu/s, 500; plasma pistol 16
    # (plasma_slow), tapped (0.08 s), heat 0.14, loss 0.6 / 0.45, campaign battery 0.002, 20 ->
    # 30 wu/s, 40, aim 4/20 8/20. Halo 1 fires a held 30/s at 15/s (SMG / Sentinel Beam
    # observation): per-SECOND damage, heat and battery kept -> 6 a round, battery 1/310.
    # REACH'S HEAT READ TWO WAYS: A = no cooling while firing (the H4 port's confirmed rule) ->
    # 40 rounds / 1.33 s; B = cooling at 0.35 while firing -> 75 rounds / 2.5 s. SETTLED B: the
    # user's stopwatch in Reach, ~2.5 s (2026-10-12; the meter never visibly falls). Halo 1
    # COOLS WHILE FIRING at its ONE loss (measured, B3): heat a round fitted to overheat on the
    # same second; the loss is a choice (0.35 / 0.23 / their mean, the Beam Rifle's precedent).
    'focus_rifle': {'port': 'Focus Rifle', 'weapons': [
        # the BUILT port (5b, 2026-10-13): its tags under Halo 1's measured trigger -- the probe (boot
        # 2): the 29..30 tag fires 30/s, cools while firing; --balanced applies the catalog rows (the
        # heat-model rows written out below: apply_rows does not reach a heat model)
        ('Focus Rifle (port)', W + r'focus rifle\focus rifle', 'shot', {'heat_model': 'tag'}),
        ('Focus Rifle balanced', W + r'focus rifle\focus rifle', 'shot',
         {'dmg': 4.33, 'aim': (2.0, 20.83, 5.33, 13.89), 'age': 1 / 280.0, 'mods': dict(RP_FAST_SLOW),
          'heat_model': {'rate': ('time', 29.0, 30.0, 0.05), 'hpr': 0.0175, 'oh': 1.0, 'loss': 0.197,
                         'rec': 0.25, 'cool_firing': True, 'h1_ticks': True}}),
        ('FR = Reach true, A', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 3.0, 'speed': 4000.0, 'range': 120.0, 'aim': (2.0, 10.0, 4.0, 10.0),
          'age': 0.0016125, 'heat_model': {'rate': ('time', 30.0, 30.0, 1e-6), 'hpr': 0.025,
                                           'oh': 1.0, 'loss': 0.23, 'rec': 0.1}}),
        ('FR = Reach true, B', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 3.0, 'speed': 4000.0, 'range': 120.0, 'aim': (2.0, 10.0, 4.0, 10.0),
          'age': 0.0016125, 'heat_model': {'rate': ('time', 30.0, 30.0, 1e-6), 'hpr': 0.025,
                                           'oh': 1.0, 'loss': 0.35, 'rec': 0.1,
                                           'cool_firing': True}}),
        # DEFAULT candidates: Reach's own at Halo 1's 15/s; heat a round = (1 + 19 x 2 ticks x
        # loss / 30) / 20 (A: the 20th round overheats) or (1 + 37 x ...) / 38 (B)
        ('FR = Reach A, loss .23', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 6.0, 'speed': 4000.0, 'range': 120.0, 'aim': (2.0, 10.0, 4.0, 10.0),
          'age': 1 / 310.0, 'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0646,
                                           'oh': 1.0, 'loss': 0.23, 'rec': 0.1,
                                           'cool_firing': True, 'h1_ticks': True}}),
        ('FR = Reach A, loss .29', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 6.0, 'speed': 4000.0, 'range': 120.0, 'aim': (2.0, 10.0, 4.0, 10.0),
          'age': 1 / 310.0, 'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0684,
                                           'oh': 1.0, 'loss': 0.29, 'rec': 0.1,
                                           'cool_firing': True, 'h1_ticks': True}}),
        ('FR = Reach A, loss .35', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 6.0, 'speed': 4000.0, 'range': 120.0, 'aim': (2.0, 10.0, 4.0, 10.0),
          'age': 1 / 310.0, 'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0722,
                                           'oh': 1.0, 'loss': 0.35, 'rec': 0.1,
                                           'cool_firing': True, 'h1_ticks': True}}),
        ('FR = Reach B, loss .29', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 6.0, 'speed': 4000.0, 'range': 120.0, 'aim': (2.0, 10.0, 4.0, 10.0),
          'age': 1 / 310.0, 'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0451,
                                           'oh': 1.0, 'loss': 0.29, 'rec': 0.1,
                                           'cool_firing': True, 'h1_ticks': True}}),
        # Reach's own on the SNIPER bullet's table x plasma_fast / sniper (Hunter armour x0.25)
        # + the Beam Rifle's plasma pair (Jackal shield 0.5, Sentinel 2.0)
        ('FR = Reach A .29, sniper tbl', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 6.0, 'speed': 4000.0, 'range': 120.0, 'aim': (2.0, 10.0, 4.0, 10.0),
          'nomag': True, 'age': 1 / 310.0,
          'mods': {'hunter_armor': 0.125, 'jackal_energy_shield': 0.5, 'sentinel': 2.0},
          'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0684, 'oh': 1.0,
                         'loss': 0.29, 'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        # PLASMA RIFLE ratio (H1 PR x FR / Reach PR; the user's pick): dps 130 x 90/90 -> 8.67 a
        # round at 15/s; TIME TO OVERHEAT (Reach cools while firing -- the user's stopwatch: the
        # Focus Rifle overheats in ~2.5 s = 0.75 - 0.35 heat/s): H1 PR 2.67 s x FR 2.47 / Reach
        # PR 2.17 (6 -> 9/s, 0.15, cooling 0.8525: 19 rounds) = 3.0 s -> the 46th round, heat
        # 0.0346 a round; loss 0.3 (= Halo 3's OVERHEATED
        # loss, the Beam Rifle's reading) x 0.23/0.35 = 0.197; recovery 0.25 x 1; battery by
        # time 20 s x 20.7/44.4 = 9.3 s -> 140 rounds; 50 x 4000/25 = 8000 wu/s; range: the PR
        # has none -> Reach's 120; aim 5 x 2/5, 25 x 10/12, 12 x 4/9, 25 x 10/18; materials
        # the bolt's table x Reach's plasma_fast / plasma_slow (the repeater's RP_FAST_SLOW)
        ('FR = PR ratio', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.67, 'speed': 8000.0, 'range': 120.0, 'aim': (2.0, 20.83, 5.33, 13.89),
          'age': 1 / 140.0, 'mods': dict(RP_FAST_SLOW),
          'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0346, 'oh': 1.0,
                         'loss': 0.197, 'rec': 0.25, 'cool_firing': True, 'h1_ticks': True}}),
        # SNIPER ratio: dps 202 x 90/106.7 = 170 -> 11.36 a round; heat + battery: no sniper
        # counterpart -> Reach's own (A, .29); 1000 x 4000/6000 = 667 wu/s; range 1000 x 120/500
        # = 240; aim 1 x 2/0.8, 35 x 10/20, 2 x 4/1.6, 35 x 10/20; zoom 2 x 3.5/4 = 1.75, 8 x
        # 9.5/10 = 7.6; sniper table x plasma_fast / sniper
        ('FR = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 11.36, 'speed': 667.0, 'range': 240.0, 'aim': (2.5, 17.5, 5.0, 17.5),
          'nomag': True, 'age': 1 / 310.0,
          'mods': {'hunter_armor': 0.125, 'jackal_energy_shield': 0.5, 'sentinel': 2.0},
          'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0684, 'oh': 1.0,
                         'loss': 0.29, 'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        # PLASMA PISTOL ratio (both tapped at the same rate): dps 90 x 90/80 = 101 -> 6.75 a
        # round; heat/s 0.75 x 0.16/0.14 = 0.857 -> 0.0571; loss 0.65 (= the COOLING loss) x
        # 0.35/0.6 = 0.379; recovery 0.25; battery 0.002 / 0.002 -> Reach's 310; 25 x 4000/20
        # = 5000; 50 x 120/40 = 150; aim 5 x 2/4, 20 x 10/20, 12 x 4/8, 20 x 10/20; the bolt's
        # table x fast/slow (cyborg 0.6 -> shield 0.375, armour 1.5)
        ('FR = PP ratio', W + r'plasma pistol\plasma pistol', 'shot',
         {'dmg': 6.75, 'speed': 5000.0, 'range': 150.0, 'aim': (2.5, 10.0, 6.0, 10.0),
          'charge': 0.0, 'age': 1 / 310.0,
          'mods': dict(RP_FAST_SLOW, cyborg_energy_shield=0.375, cyborg_armor=1.5),
          'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0571, 'oh': 1.0,
                         'loss': 0.379, 'rec': 0.25, 'cool_firing': True, 'h1_ticks': True}}),
        # peers
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot', {'heat_model': 'tag'}),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('Plasma Pistol (tap 5/s)', W + r'plasma pistol\plasma pistol', 'shot',
         {'rate': 5.0, 'charge': 0.0, 'heat_sim': True}),
        ('Sentinel Beam (peer)', W + r'sentinel beam\sentinel beam', 'shot',
         {'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.0426, 'oh': 0.9,
                         'loss': 0.3, 'rec': 0.25, 'cool_firing': True, 'h1_ticks': True}}),
        ('Beam Rifle (port)', W + r'beam rifle\beam rifle', 'shot', {'heat_sim': True}),
    ], 'enemies': [
        ('Sentinel', r'characters\sentinel\sentinel', 'sentinel'),
        ('Flood combat (elite)', r'characters\floodcombat elite\floodcombat elite plasma rifle',
         'floodcombat elite'),
    ]},
    # the CONCUSSION RIFLE (wave B5), step 4a. Reach (HREK 2026-10-12): recovery 0.333 s, 6 / 18 /
    # 30, reload 100 fr. A direct hit = impact 21.5 (`collision`) + the blast 0..21.5 over 1 -> 2
    # (core 0.8, `plasma_fast`, accel 2.5 = Reach's gravity hammer IMPULSE's 2.5) = 43; the fuel
    # rod 100 + 0..60 over 0.5 -> 2.25 = 160, recovery 0.4, 5 / 20 / 30, reload 90 fr; the rocket
    # 200 + 240 = 440, 0.8 s, reload 116 fr; the plasma grenade (unstuck) 2 + 25..250 over 0.54 ->
    # 1.8 = 252. A row's parts: (blast, impact)
    'concussion_rifle': {'port': 'Concussion Rifle', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows)
        ('Concussion Rifle (port)', W + r'concussion rifle\concussion rifle', 'shot'),
        ('Concussion Rifle melee (port)', W + r'concussion rifle\concussion rifle', 'melee'),
        # Reach's own numbers on a neutral table (the rocket's: x1, Flood x2) ...
        ('CR = Reach own', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 21.5, (1.0, 2.0)), (RLX, 21.5, (0.0, 0.0))], 'rate': 3.0, 'mag': 6,
          'reload': 100 / 30.0, 'speed': 12.0, 'range': 100.0, 'aim': (4.0, 15.0, 8.0, 15.0)}),
        # ... and on Reach's own groups per armour class: the blast plasma_fast (Hunter armour
        # x0.25, Jackal shield x0.5, the rest x1), the impact collision (x0.75 / x0.75)
        ('CR = Reach own, Reach mat', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 21.5, (1.0, 2.0), CR_PLASMA_FAST), (RLX, 21.5, (0.0, 0.0), CR_COLLISION)],
          'rate': 3.0, 'mag': 6, 'reload': 100 / 30.0, 'speed': 12.0, 'range': 100.0,
          'aim': (4.0, 15.0, 8.0, 15.0)}),
        # FUEL ROD ratio by the direct hit: 75 x 43/160 = 20.2 (half impact, half blast) on the
        # fuel rod's table (Hunters immune, Flood x2); radius 0.5 x 1/0.5, 1.5 x 2/2.25; 1.25 s x
        # 0.333/0.4; 4 x 6/5 = 5 (12 x 18/20 = 11, 24 x 30/30); 3.0 s x 100/90; 14 x 12/15; aim
        # 4 x 4/4, 25 x 15/25; 6 x 8/8, 25 x 15/25
        ('CR = Fuel Rod ratio', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 10.08, (1.0, 1.33)), (FRX, 10.08, (0.0, 0.0))], 'rate': 0.96, 'mag': 5,
          'reload': 3.0 * 100 / 90, 'speed': 11.2, 'aim': (4.0, 15.0, 6.0, 15.0), 'charge': 0.0}),
        # ROCKET ratio by the direct hit: 315 x 43/440 = 30.8 on the rocket's table; radius 0.5 x
        # 1/0.75, 2.0 x 2/2.5; 2.0 s x 0.333/0.8; 2 x 6/2 = 6 (18 / 30 = Reach's own); 125 fr x
        # 100/116; 12 x 12/8; 128 x 100/175; aim 0 x 4/5, 35 x 15/60; 12 x 8/10, 35 x 15/25
        ('CR = RL ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 15.39, (0.67, 1.6)), (RLX, 15.39, (0.0, 0.0))], 'rate': 1.2, 'mag': 6,
          'reload': 4.1667 * 100 / 116, 'speed': 18.0, 'range': 73.1,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # PLASMA GRENADE ratio: 120 x 43/252 = 20.5 on the plasma grenade's table (Elite shield x4,
        # Jackal shield x1.5, Hunter armour x0.25, Flood x2); radius 0.5 x 1/0.54, 2.0 x 2/1.8; a
        # thrown grenade's HOLES (rate, magazine, reload, flight, aim) by the RL ratio (the GL's
        # precedent)
        ('CR = Plasma Grenade ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 10.24, (0.93, 2.22)), (PGX, 10.24, (0.0, 0.0))], 'rate': 1.2, 'mag': 6,
          'reload': 4.1667 * 100 / 116, 'speed': 18.0, 'range': 73.1,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # peers
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot', {'heat_model': 'tag'}),
        ('Plasma grenade (1/s)', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [PGX], 'radius': (0.5, 2.0), 'rate': 1.0,
          'nomag': True, 'speed': 0.0, 'range': 0.0, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Brute Shot port, default', W + r'brute shot\brute shot', 'shot'),
        ('Grenade Launcher (port)', W + r'grenade launcher\grenade launcher', 'shot'),
    ]},
    # the STORM RIFLE (wave C1, the HALO 4 pilot), step 4a. Halo 4 (H4EK 2026-10-13,
    # h3_weapon_values --kit h4): 8 plasma_fast a bolt, 10/s flat (recovery 0.067), heat 0.09 a
    # round (overheats on the 12th), loss 0.55 / 0.3 overheated, recovery 0.1, warning 0.8,
    # battery 0.006 campaign (167), 50 wu/s, range 100, error 0.5 -> 2.75, aim (the MODE block,
    # Halo 4's live one) 5/15 10/20, melee the global strike_melee 70; a MANUAL VENT exists in the
    # FP graph (vent_enter 21 / loop 30 / exit 13) though the weapon's vent fields are 0. Halo 4
    # DRAINS heat while firing (user, 2026-10-13; the earlier 'cools only while not firing' was
    # wrong) -> its own Storm Rifle overheats on the 27th bolt; Halo 1 also cools while firing (B3)
    # but has ONE loss -- the H1 rows FIT the heat a round to overheat on the same bolt (A', the
    # user's pick). The H1 A / B / raw / ratio rows below were the first fit, on the wrong rule.
    # Halo 4 multipliers (globals damage table): plasma_fast x1 on every shield / body; plasma_slow
    # x1.6 shield / x0.4 body on Elites AND the Spartan; needle x2 / x0.25; bullet_slow x1.
    # Halo 4 yardsticks: plasma pistol 14 plasma_slow tapped, heat 0.18, loss 0.6 / 0.45, rec 0.1,
    # battery 0.02 (50), 20 -> 30 wu/s, range 40, aim 4/20 8/20; assault rifle 7.5 bullet_slow
    # 10/s, 32 / 160 / 256, hitscan, range 100, aim 5/16 10/16; needler 6 needle, 12/s (ramp 0.4),
    # 22 / 44 / 66, 11 wu/s homing, range 25, aim 8/26 16/26. Halo 4 has NO plasma rifle.
    'storm_rifle': {'port': 'Storm Rifle', 'weapons': [
        # Halo 4's own, its own engine (CORRECTED 2026-10-13, the user: Halo 3 / 4 DRAIN heat while
        # firing): loss 0.55 between bolts, the 0.3 overheated loss to 0.1 -> the 27th bolt
        ('ST = H4 own (true)', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.0, 'speed': 50.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0), 'age': 0.006,
          'heat_model': {'rate': ('time', 10.0, 10.0, 1e-6), 'hpr': 0.09, 'oh': 1.0, 'loss': 0.55,
                         'loss_oh': 0.3, 'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        # A' (the user's pick after the correction): one loss 0.3, heat 0.0665 -> the 27th bolt, 3 s vent
        ("ST = H4 own, H1 A'", W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.0, 'speed': 50.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0), 'age': 0.006,
          'heat_model': {'rate': ('time', 10.0, 10.0, 1e-6), 'hpr': 0.0665, 'oh': 1.0, 'loss': 0.3,
                         'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        # PP ratio, draining (balanced, A' style): heat 0.0639 on one loss 0.433 -> 47 bolts, 1.73 s vent
        ("ST = PP ratio, A'", W + r'plasma pistol\plasma pistol', 'shot',
         {'dmg': 10.29, 'speed': 62.5, 'range': 125.0, 'aim': (6.25, 15.0, 15.0, 20.0),
          'age': 0.006, 'charge': 0.0,
          'mods': {'elite_energy_shield': 1.25, 'elite': 2.5, 'cyborg_energy_shield': 0.375,
                   'cyborg_armor': 1.5},
          'heat_model': {'rate': ('time', 10.0, 10.0, 1e-6), 'hpr': 0.0639, 'oh': 1.0, 'loss': 0.433,
                         'rec': 0.25, 'cool_firing': True, 'h1_ticks': True}}),
        # Halo 4's own numbers in Halo 1's engine (cooling while firing, one loss): A = the
        # overheated loss 0.3 (Halo 4's 3.0 s lockout to 0.1 kept), heat fitted 0.1125 (12th bolt);
        # B = the normal loss 0.55 (idle cooling kept, the lockout 1.6 s), heat fitted 0.137;
        # raw = the tag's 0.09 copied (overheats much later)
        ('ST = H4 own, H1 A', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.0, 'speed': 50.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0), 'age': 0.006,
          'heat_model': {'rate': ('time', 10.0, 10.0, 1e-6), 'hpr': 0.1125, 'oh': 1.0, 'loss': 0.3,
                         'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        ('ST = H4 own, H1 B', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.0, 'speed': 50.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0), 'age': 0.006,
          'heat_model': {'rate': ('time', 10.0, 10.0, 1e-6), 'hpr': 0.137, 'oh': 1.0, 'loss': 0.55,
                         'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        ('ST = H4 own, H1 raw', W + r'plasma rifle\plasma rifle', 'shot',
         {'dmg': 8.0, 'speed': 50.0, 'range': 100.0, 'aim': (5.0, 15.0, 10.0, 20.0), 'age': 0.006,
          'heat_model': {'rate': ('time', 10.0, 10.0, 1e-6), 'hpr': 0.09, 'oh': 1.0, 'loss': 0.3,
                         'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        # PLASMA PISTOL ratio (the provisional): 18 x 8/14 = 10.29; rate: the pistol is tapped ->
        # Halo 4's own 10; heat 0.16 x 0.09/0.18 = 0.08 (13 bolts) -> fitted 0.12 at the loss
        # 0.65 x 0.3/0.45 = 0.433 (overheated; normal 0.65 x 0.55/0.6 = 0.596), recovery 0.25 x
        # 0.1/0.1; battery 0.002 x 0.006/0.02 = 0.0006 (1667!); 25 x 50/20 = 62.5 wu/s; range 50
        # x 100/40 = 125; aim 5 x 5/4, 20 x 15/20; 12 x 10/8, 20 x 20/20; materials: the pistol
        # bolt's table x Halo 4's plasma_fast / plasma_slow (shields x0.625, Elite / cyborg body x2.5)
        ('ST = PP ratio', W + r'plasma pistol\plasma pistol', 'shot',
         {'dmg': 10.29, 'speed': 62.5, 'range': 125.0, 'aim': (6.25, 15.0, 15.0, 20.0),
          'age': 0.0006, 'charge': 0.0,
          'mods': {'elite_energy_shield': 1.25, 'elite': 2.5, 'cyborg_energy_shield': 0.375,
                   'cyborg_armor': 1.5},
          'heat_model': {'rate': ('time', 10.0, 10.0, 1e-6), 'hpr': 0.12, 'oh': 1.0, 'loss': 0.433,
                         'rec': 0.25, 'cool_firing': True, 'h1_ticks': True}}),
        # ASSAULT RIFLE ratio: 10 x 8/7.5 = 10.67; rate 15 x 10/10 = 15; heat / battery: no AR
        # side -> Halo 4's own (fitted at 15/s: 0.105); speed: hitscan vs Halo 1's 324 wu/s bullet
        # is degenerate -> Halo 4's 50; range 40 x 100/100; aim 6 x 5/5, 25 x 15/16; 12 x 10/10,
        # 25 x 20/16; materials: the bullet's table (plasma_fast / bullet_slow = 1 in Halo 4)
        ('ST = AR ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 10.67, 'speed': 50.0, 'range': 40.0, 'aim': (6.0, 23.4, 12.0, 31.25), 'age': 0.006,
          'nomag': True,
          'heat_model': {'rate': ('time', 15.0, 15.0, 1e-6), 'hpr': 0.105, 'oh': 1.0, 'loss': 0.3,
                         'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        # NEEDLER ratio: 10 x 8/6 = 13.3 (the needle's detonation damage; no supercombine); rate
        # 10 x 10/12 = 8.33 (Halo 1 fires it 7.5/s: 4 ticks); heat Halo 4's own fitted 0.123;
        # 4 x 50/11 = 18.2 wu/s; range 20 x 100/25 = 80; aim 6 x 5/8, 25 x 15/26; 12 x 10/16,
        # 25 x 20/26; materials x plasma_fast / needle (shields x0.5, Elite / cyborg body x4)
        ('ST = Needler ratio', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage'], 'dmg': 13.33, 'speed': 18.2,
          'range': 80.0, 'aim': (3.75, 14.4, 7.5, 19.2), 'age': 0.006, 'nomag': True,
          'mods': {'elite_energy_shield': 0.5, 'elite': 4.0, 'cyborg_energy_shield': 0.5,
                   'cyborg_armor': 4.0},
          'heat_model': {'rate': ('time', 8.33, 8.33, 1e-6), 'hpr': 0.123, 'oh': 1.0, 'loss': 0.3,
                         'rec': 0.1, 'cool_firing': True, 'h1_ticks': True}}),
        # the ELITE CARRIER (the Sentinel Beam's kind): Halo 4's Elites carry the Storm Rifle where
        # Halo 1's carry the Plasma Rifle -> the port takes Halo 1's plasma rifle numbers whole
        ('ST = Elite carrier (= PR)', W + r'plasma rifle\plasma rifle', 'shot', {'heat_model': 'tag'}),
        # peers
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot', {'heat_model': 'tag'}),
        ('Plasma Pistol (tap 5/s)', W + r'plasma pistol\plasma pistol', 'shot',
         {'rate': 5.0, 'charge': 0.0, 'heat_sim': True}),
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Needler (no supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage'], 'delay': 0.75}),
        ('Plasma Repeater port', W + r'plasma repeater\plasma repeater', 'shot',
         {'heat_model': 'tag'}),
        ('Plasma Repeater balanced', W + r'plasma repeater\plasma repeater', 'shot',
         {'dmg': 8.34, 'speed': 50.0, 'aim': (5.0, 31.25, 13.33, 27.78), 'age': 0.01,
          'mods': dict(RP_FAST_SLOW),
          'heat_model': {'rate': ('time', 20.0, 3.4, 2.9), 'hpr': 0.0714, 'oh': 1.0,
                         'loss': 1 / 2.9, 'rec': 0.01, 'cool_firing': True, 'h1_ticks': True}}),
    ]},
    # the SUPPRESSOR (wave C2), step 4a. Halo 4 (H4EK 2026-10-14, h3_weapon_values --kit h4): a
    # hardlight shard 6.25 (plasma_fast; air damage range 0-60 to a lower bound 0) x 15/s, mag 48
    # (192 / 336), reload 59 / 68 fr, error 0.5 -> 3 deg, 60 -> 15 wu/s over the first 2.5 wu
    # (acceleration range 0-2.5: ~15 wu/s in flight), range 100, aim (mode block) 7.5/15 10/20;
    # AR 7.5 (bullet_slow) x 10/s, 32 (160 / 256), 59 / 68 fr, 0.15 -> 2.4, 1500 wu/s, range 100,
    # aim 5/16 10/16; needler 6 (needle) x 12/s (ramp 0.4), 22 (44 / 66), 44 fr, 0.25 -> 3, 11 wu/s
    # homing, range 25, aim 8/26 16/26. Halo 1: AR 10 x 15/s, 60 (240 / 600), 87 fr; needler 10
    # (detonation) x 3 -> 10/s, 20 (80 / 80), 70 fr. Rates: Halo 1 fires 15..29.9 at 15/s (A1, B7)
    'suppressor': {'port': 'Suppressor', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows); Halo 1 fires 15 and 22.5 at 15/s
        ('Suppressor (port)', W + r'suppressor\suppressor', 'shot', {'rate': 15.0, 'cap': 15.0}),
        # Halo 4's own on the AR bullet's table (Halo 4: plasma_fast / bullet_slow = 1, C1)
        ('SU = H4 own', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 6.25, 'rate': 15.0, 'mag': 48, 'reload': 59 / 30.0, 'speed': 15.0,
          'range': 100.0, 'aim': (7.5, 15.0, 10.0, 20.0)}),
        # AR ratio: 10 x 6.25/7.5; 15 x 15/10 = 22.5 tag -> fires 15/s; 60 x 48/32; 87 x 59/59 fr;
        # speed degenerate (Halo 4's AR is hitscan) -> Halo 4's 15; range 40 x 100/100; aim 6 x
        # 7.5/5, 25 x 15/16; 12 x 10/10, 25 x 20/16
        ('SU = AR ratio @15', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 8.33, 'rate': 15.0, 'mag': 90, 'reload': 2.9, 'speed': 15.0, 'range': 40.0,
          'aim': (9.0, 23.4, 12.0, 31.25)}),
        # NEEDLER ratio: 10 x 6.25/6 (the detonation, no supercombine) on the needle's table x
        # plasma_fast / needle (C1); 10 x 15/12 = 12.5 tag -> 10/s (3 ticks); 20 x 48/22; 70 x 59/44
        # fr; 4 x 15/11 wu/s; range 20 x 100/25; aim 6 x 7.5/8, 25 x 15/26; 12 x 10/16, 25 x 20/26
        ('SU = Needler ratio', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage'], 'dmg': 10.42, 'rate': 10.0,
          'mag': 44, 'reload': 3.13, 'speed': 5.45, 'range': 80.0, 'aim': (5.63, 14.4, 7.5, 19.2),
          'mods': {'elite_energy_shield': 0.5, 'elite': 4.0, 'cyborg_energy_shield': 0.5,
                   'cyborg_armor': 4.0}}),
        # peers
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Plasma Rifle', W + r'plasma rifle\plasma rifle', 'shot', {'heat_model': 'tag'}),
        ('Needler (no supercombine)', W + r'needler\needler', 'shot',
         {'damage_tags': [W + r'needler\detonation damage'], 'delay': 0.75}),
        ('SMG (port)', W + r'smg\smg', 'shot', {'rate': 15.0, 'cap': 15.0}),
        ('Storm Rifle (port)', W + r'storm rifle\storm rifle', 'shot', {'heat_model': 'tag'}),
    ]},
    # the BOLTSHOT (wave C3), step 4a. Halo 4 (H4EK 2026-10-14, h3_weapon_values --kit h4 + the
    # export): ONE trigger, latch-autofire with a charge -- a tap fires barrel 0, a 0.6 s charge
    # (then charged 0.8 s -> discharge) fires barrel 1. BOLT 7.5 (bullet_slow, no falloff to 40)
    # x recovery 0.1 s, 2700 wu/s, range 40, error 0.4 -> 2; BLAST: ONE projectile with a 5 x 3
    # `conical spread` (15 pellets, 3.5 deg) x 10 (lower 6 over 2.5 -> 4 wu; bullet_slow, category
    # shotgun), 480 wu/s, range 5.5, recovery 1.0 s, 5 ROUNDS a blast; mag 10 (30 / 40), reload_full
    # 51 fr; aim (mode block) 2.25/20 5/20; strike_melee. Yardsticks: magnum 15 x 0.2 s, 8 (24 / 40),
    # 3000 wu/s, range 250, 0.15 -> 1.75, reload_empty 51 fr, aim 2.25/20 5/20; shotgun 15 pellets
    # (5 x 3, 3 deg) x 10.5 (lower 3 over 1.5 -> 3.75), 480, range 6.5, 1.0 s, 6 (18 / 24); plasma
    # pistol (pve) bolt 14 (plasma_slow) x 0.1 s, charge 0.8 -> charged bolt 200 (emp) + 36 area
    # (plasma_slow, 0.25 -> 0.5), 12 wu/s. Halo 1: pistol 25 x 3.5/s, 12 (60 / 120), 300 wu/s,
    # range 40, 0.2 -> 2, aim 3/30 6/30; shotgun 15 x 21.5 (lower 8 over 1.5 -> 3), 1/s, 140 ->
    # 100, range 40, error 10; plasma pistol tap 18 (5/s tapped), CHARGE 0.6 s -> 70 guided 29
    # deg/s. A blast cycle = the 0.6 s charge + the 1.0 s recovery (rows: rate 1/1.6, charge 0.6,
    # 'mag' = BLASTS a magazine: 10 / 5 = 2). Bolt rows on the pistol bullet's table (bullet_slow
    # both sides), blast rows on the shotgun pellet's.
    'boltshot': {'port': 'Boltshot', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows). The charged pair reads trigger 1
        # (the blast: 15 pellets; it OVERHEATS -- the cycle = max(charge 0.6, lockout 1.8 s));
        # the BOLT row reads trigger 0's bolt at its 10/s (balanced row 7/s). Reloads come in per
        # magazine / 5 rounds (the tool's rounds per shot): the bolt row's Hunter times are rough.
        # No `reserve` since 2026-12-14: the blast's 'can fire with partial ammo' stops Halo 1's
        # auto-reload under its cost -- every round of the magazine is a bolt
        ('Boltshot (port), bolt', W + r'boltshot\boltshot', 'shot',
         {'damage_tags': [W + r'boltshot\bolt'], 'per_shot': 1, 'charge': 0.0, 'rate': 10.0,
          'heat': (0.0, 1.0, 0.5, 0.1), 'speed': 2700.0, 'range': 40.0,
          'rounds_per_shot': 1}),
        ('Boltshot (port), blast', W + r'boltshot\boltshot', 'shot'),
        ('BO bolt = H4 own', W + r'pistol\pistol', 'shot',
         {'dmg': 7.5, 'rate': 10.0, 'mag': 10, 'reload': 51 / 30.0, 'speed': 2700.0,
          'range': 40.0, 'aim': (2.25, 20.0, 5.0, 20.0)}),
        # PISTOL ratio: 25 x 7.5/15; 3.5/s x 0.2/0.1; 12 x 10/8; reload 67 fr x 51/51; 300 x
        # 2700/3000; range 40 x 40/250 = 6.4 (listed 40: the magnum's 250 makes it degenerate);
        # aim x1 (the same mode block)
        ('BO bolt = Pistol ratio', W + r'pistol\pistol', 'shot',
         {'dmg': 12.5, 'rate': 7.0, 'mag': 15, 'speed': 270.0, 'range': 40.0}),
        # PLASMA PISTOL ratio: 18 x 7.5/14 (on the bullet's table: bullet_slow vs plasma_slow is a
        # cross-group ratio); 5/s tapped x 0.1/0.1; no magazine -> the pistol ratio's 15
        ('BO bolt = PP ratio', W + r'pistol\pistol', 'shot',
         {'dmg': 9.64, 'rate': 5.0, 'mag': 15, 'speed': 270.0, 'range': 40.0,
          'aim': (2.81, 20.0, 7.5, 20.0)}),
        ('BO blast = H4 own', W + r'shotgun\shotgun', 'shot',
         {'dmg': 10.0, 'rate': 1 / 1.6, 'charge': 0.6, 'mag': 2, 'reload': 51 / 30.0,
          'speed': 480.0, 'range': 5.5, 'aim': (2.25, 20.0, 5.0, 20.0)}),
        # SHOTGUN ratio: 21.5 x 10/10.5 a pellet (lower 8 x 6/3 = 16 over 1.5 x 2.5/1.5 = 2.5 ->
        # 3 x 4/3.75 = 3.2 wu), 15 pellets; recovery 1.0 x 1.0/1.0 + Halo 4's charge KEPT (no
        # shotgun charges); error 10 x 3.5/3 = 11.7 deg; 140 x 480/480; range 40 x 5.5/6.5 = 33.8
        ('BO blast = Shotgun ratio', W + r'shotgun\shotgun', 'shot',
         {'dmg': 20.48, 'rate': 1 / 1.6, 'charge': 0.6, 'mag': 2, 'reload': 67 / 30.0,
          'speed': 140.0, 'range': 33.8, 'aim': (3.0, 30.0, 6.0, 30.0)}),
        # PLASMA PISTOL ratio by the shot: 70 x 150 / 236 (Halo 4's 200 emp + 36 area) as ONE bolt
        # on the charged bolt's table (Halo 1's own overcharge shape)
        ('BO blast = PP ratio (1 bolt)', W + r'plasma pistol\plasma pistol', 'shot',
         {'damage_tags': [W + r'plasma rifle\charged bolt'], 'dmg': 44.5, 'per_shot': 1,
          'rate': 1 / 1.6, 'charge': 0.6, 'mag': 2, 'reload': 67 / 30.0, 'speed': 15.0,
          'range': 40.0, 'aim': (3.0, 30.0, 6.0, 30.0)}),
        # peers
        ('Pistol', W + r'pistol\pistol', 'shot'),
        ('Plasma Pistol (tap 5/s)', W + r'plasma pistol\plasma pistol', 'shot',
         {'rate': 5.0, 'charge': 0.0, 'heat_sim': True}),
        ('Plasma Pistol overcharge', W + r'plasma pistol\plasma pistol', 'shot',
         {'damage_tags': [W + r'plasma rifle\charged bolt'], 'charge': 0.6, 'rate': 1 / 1.6}),
        ('Shotgun', W + r'shotgun\shotgun', 'shot'),
        ('Mauler port', W + r'mauler\mauler', 'shot'),
        ('Pistol melee', W + r'pistol\pistol', 'melee'),
    ]},
    # the LIGHTRIFLE (wave C4), step 4a. Halo 4 (H4EK 2026-10-15, h3_weapon_values --kit h4 + the
    # export): ONE trigger, `latch-zoom` -- barrel 0 unzoomed, barrel 1 zoomed. UNSCOPED: a BURST of 3
    # (shots per fire 3) at 30/s, recovery 0.3 s (cycle 2/30 + 0.3 = 0.367 s, the BR's assumption),
    # 5.33 a round (plasma_fast = bullet_slow in Halo 4, C1), error 0.15 flat; SCOPED: ONE shot of
    # 23.5 (`_combined`) for 3 ROUNDS, 2.5/s (recovery 0.4), error 0.15 -> 0.5; both 3000 wu/s, range
    # 250; mag 36 (108 / 144), reload 73 / 64 fr; zoom 1 level 3x; aim (mode block) 2.25/20 5/20;
    # strike_melee. Yardsticks: magnum 15 (bullet_slow) x 0.2 s, 8 (24 / 40), 50 fr, 2x, 3000, 250;
    # sniper 80 (sniper) x 0.767 s = 1.30/s, 4 (12 / 20), 86 fr, 2799, 500, (4, 9), aim 1/25 2/25;
    # AR 7.5 (bullet_slow) x 10/s, 32 (160 / 256), 68 fr, 1500, 100, aim 5/16 10/16. Halo 1: pistol
    # 25 x 3.5/s, 12, 67 fr; sniper 101 x 2/s, 4, 94 fr; AR 10 x 15/s, 60, 87 fr. Scoped rows: 'mag'
    # = SHOTS (36 / 3). Each row on its yardstick bullet's table.
    'lightrifle': {'port': 'LightRifle', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows). The burst: 3 rounds 1/30 s apart (spew
        # 0.15, the user's), one a pull -- the cycle is the player's tapping; Halo 4's 0.367 s assumed
        ('LightRifle (port)', W + r'light rifle\light rifle', 'shot', {'burst': (3, 1 / 30.0, 0.367)}),
        ('LR burst = H4 own', W + r'pistol\pistol', 'shot',
         {'dmg': 5.333, 'burst': (3, 1 / 30.0, 0.367), 'mag': 36, 'reload': 73 / 30.0,
          'speed': 3000.0, 'range': 250.0, 'aim': (2.25, 20.0, 5.0, 20.0)}),
        ('LR scoped = H4 own', W + r'pistol\pistol', 'shot',
         {'dmg': 23.5, 'rate': 2.5, 'mag': 12, 'reload': 73 / 30.0,
          'speed': 3000.0, 'range': 250.0, 'aim': (2.25, 20.0, 5.0, 20.0)}),
        # PISTOL ratio: 25 x 5.33/15; bursts 3.5/s x 2.727/5 = 1.91/s; 25 x 23.5/15 at 3.5 x 2.5/5;
        # 12 x 36/8; 67 x 73/50 fr; 300 x 3000/3000; 40 x 250/250; aim x1 (same mode block)
        ('LR burst = Pistol ratio', W + r'pistol\pistol', 'shot',
         {'dmg': 8.89, 'burst': (3, 1 / 30.0, 0.524), 'mag': 54, 'reload': 3.26}),
        ('LR scoped = Pistol ratio', W + r'pistol\pistol', 'shot',
         {'dmg': 39.17, 'rate': 1.75, 'mag': 18, 'reload': 3.26}),
        # SNIPER ratio: 101 x 5.33/80; bursts 2 x 2.727/1.304 = 4.18/s; 101 x 23.5/80 at 2 x
        # 2.5/1.304; 4 x 36/4; 94 x 73/86 fr; 1000 x 3000/2799; 1000 x 250/500; aim 1 x 2.25/1, 35
        # x 20/25; 2 x 5/2
        ('LR burst = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 6.73, 'burst': (3, 1 / 30.0, 0.239), 'mag': 36, 'reload': 2.66, 'speed': 1072.0,
          'range': 500.0, 'aim': (2.25, 28.0, 5.0, 28.0)}),
        ('LR scoped = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 29.67, 'rate': 3.83, 'mag': 12, 'reload': 2.66, 'speed': 1072.0,
          'range': 500.0, 'aim': (2.25, 28.0, 5.0, 28.0)}),
        ('LR burst = Sniper ratio (pistol)', W + r'pistol\pistol', 'shot',
         {'dmg': 6.73, 'burst': (3, 1 / 30.0, 0.239), 'mag': 36, 'reload': 2.66, 'speed': 1072.0,
          'range': 500.0, 'aim': (2.25, 28.0, 5.0, 28.0)}),
        ('LR scoped = Sniper ratio (pistol)', W + r'pistol\pistol', 'shot',
         {'dmg': 29.67, 'rate': 3.83, 'mag': 12, 'reload': 2.66, 'speed': 1072.0,
          'range': 500.0, 'aim': (2.25, 28.0, 5.0, 28.0)}),
        # AR ratio: 10 x 5.33/7.5; 15 x 8.18/10 = 12.3 rounds/s = 4.09 bursts/s; 10 x 23.5/7.5 at
        # 15 x 7.5/10 rounds/s / 3; 60 x 36/32; 87 x 73/68 fr; 324 x 3000/1500; 40 x 250/100; aim 6 x
        # 2.25/5, 25 x 20/16; 12 x 5/10
        ('LR burst = AR ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 7.11, 'burst': (3, 1 / 30.0, 0.245), 'mag': 67, 'reload': 3.11, 'speed': 648.0,
          'range': 100.0, 'aim': (2.7, 31.25, 6.0, 31.25)}),
        ('LR scoped = AR ratio', W + r'assault rifle\assault rifle', 'shot',
         {'dmg': 31.33, 'rate': 3.75, 'mag': 22, 'reload': 3.11, 'speed': 648.0,
          'range': 100.0, 'aim': (2.7, 31.25, 6.0, 31.25)}),
        # peers
        ('Pistol', W + r'pistol\pistol', 'shot'),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('Assault Rifle', W + r'assault rifle\assault rifle', 'shot'),
        ('Battle Rifle (port)', W + r'battle rifle\battle rifle', 'shot',
         {'burst': (3, 0.1, 0.413)}),
        ('DMR (port)', W + r'dmr\dmr', 'shot'),
    ]},
    # the BINARY RIFLE (wave C6), step 4a. Halo 4 (H4EK 2026-10-16, h3_weapon_values --kit h4): 129
    # (sniper group, one bullet, no detonation / aoe) a shot, recovery 1.0 s, magazine 2 (6 / 8), reload
    # 86 / 71 fr, 2799 wu/s instant, range 500, error 4 deg (barrel flag = the H4 sniper's: unzoomed),
    # zoom (4, 10), aim struct 1/10 4/14, MODE block: 0 = none, 1-2 = 1/25 1.6/25 (aim assist zoomed
    # only); overpenetrates soft / flesh / thin metal / thin shields (both response tables). H4 sniper
    # 80, 0.767 s, 4 (12 / 20), 86 / 72 fr, error 0.05, zoom (4, 9), mode 1/25 2/25. H4 rocket 200
    # (collision) + 240 (explosion_large, 0.9 -> 2.5 wu) = 440 direct, 0.8 s, 2 (4 / 6), 116 fr, range
    # 175, aim 5/60 10/25. Halo 1: sniper 101, 2/s, 4 (12 / 24), 94 fr, 1000 / 1000, aim 1/35 2/35;
    # rocket 315 (+ 2 wu splash), 0.5/s, 2 (4 / 8), 126 fr, range 128.
    'binary_rifle': {'port': 'Binary Rifle', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows)
        ('Binary Rifle (port)', W + r'binary rifle\binary rifle', 'shot'),
        # DEFAULT = Halo 4's own numbers on the sniper bullet's table (the 'sniper' group's)
        ('BiR = H4 own', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 129.0, 'rate': 1.0, 'mag': 2, 'reload': 86 / 30.0, 'speed': 2799.0,
          'range': 500.0, 'aim': (1.0, 25.0, 1.6, 25.0)}),
        # SNIPER ratio: 101 x 129/80; 2/s x 0.767/1.0; 4 x 2/4; 94 fr x 86/86; 1000 x 2799/2799;
        # 1000 x 500/500; aim 1 x 1/1, 2 x 1.6/2 (mode blocks), 35 x 25/25
        ('BiR = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 162.9, 'rate': 1.533, 'mag': 2, 'reload': 94 / 30.0,
          'aim': (1.0, 35.0, 1.6, 35.0)}),
        # ROCKET ratio: 315 x 129/440 (the rocket's direct hit, both parts); 0.5/s x 0.8/1.0; 2 x 2/2;
        # 126 fr x 86/116; speed degenerate (a 10 -> 20 wu/s rocket): Halo 4's own; range 128 x 500/175;
        # aim degenerate (0/35): Halo 4's own. On the sniper bullet's table (a bullet, no splash)
        ('BiR = RL ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'dmg': 92.4, 'rate': 0.4, 'mag': 2, 'reload': 3.11, 'speed': 2799.0, 'range': 366.0,
          'aim': (1.0, 25.0, 1.6, 25.0)}),
        # peers
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Beam Rifle (port)', W + r'beam rifle\beam rifle', 'shot', {'heat_sim': True}),
        ('Spartan Laser (port)', W + r'spartan laser\spartan laser', 'shot'),
    ], 'enemies': [
        ('Sentinel', r'characters\sentinel\sentinel', 'sentinel'),
        ('Flood combat (elite)', r'characters\floodcombat elite\floodcombat elite plasma rifle',
         'floodcombat elite'),
    ]},
    # the PLASMA LAUNCHER (wave B6), step 4a. Reach (HREK 2026-10-13): charge 3.0 s in four 0.75 s
    # steps (1..4 bolts; a bolt needs a 0.75 s hold), held 2 s more -> discharge; 4.75/s, recovery
    # 0.2; heat 0.4 a bolt (oh 1, loss 0.85, rec 0.1: a volley overheats), battery 12 bolts; 11 -> 7
    # wu/s, range 180, guided 45 deg/s (lock 0.5 s); sticks to everything but Jackal shields, fuse
    # 0.25-2.5 s from rest, arming 1. A bolt = impact 2 (collision) + 0..175 over 0.6 -> 1.8
    # (explosion_small, core 0.48); STUCK 0..300 instead (Halo 1: 125 direct + the 175 area). The
    # approximation (user, 4a): the charged PAIR -- a tap = 1 unguided bolt paced 0.95 s (Reach's 0.75
    # s hold + 0.2 recovery), a 3 s charge = a guided 4-bolt spew; a volley cycle = 3.0 + 0.63 s spew
    # (Halo 1 charges during the vent). Shots = bolts (single rows) or VOLLEYS (x4 rows). Yardsticks
    # (Reach): fuel rod 100 + 0..60 (explosion_large) = 160, 0.4 s; plasma grenade 2 + 25..250 over
    # 0.54 -> 1.8, stuck 35..350 (explosion_small, the bolt's own group); rocket 200 + 240 = 440, 0.8 s
    'plasma_launcher': {'port': 'Plasma Launcher', 'weapons': [
        # the BUILT port (step 5b): its tags (+ --balanced rows). The charged PAIR reads trigger 1
        # (the volley: 4 projectiles a shot, a 3 s charge); the TAP row is trigger 1's bolt at the
        # measured tap pace (0.95 s; balanced 1.25 s -- --balanced applies the rate row only to
        # trigger 0, so the pace is given here) -- the AI taps, so the TAP is the WDM rule's dps
        ('Plasma Launcher (port), volley', W + r'plasma launcher\plasma launcher', 'shot'),
        ('Plasma Launcher (port), tap', W + r'plasma launcher\plasma launcher', 'shot',
         {'per_shot': 1, 'charge': 0.0, 'rate': 1 / 0.95}),
        ('Plasma Launcher (port), tap balanced', W + r'plasma launcher\plasma launcher', 'shot',
         {'per_shot': 1, 'charge': 0.0, 'rate': 1 / 1.25}),
        ('Plasma Launcher melee (port)', W + r'plasma launcher\plasma launcher', 'melee'),
        # Reach's own on the fuel rod's table (Flood x2), Hunters by Reach's explosion_small
        # (hard_metal_thick 0.25, skin x1: the fuel rod's x0 has no ratio -- the CR's rule)
        ('PL = Reach own, bolt', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 175.0, (0.6, 1.8), PL_HUNTER), (FRX, 2.0, (0.0, 0.0), PL_HUNTER)],
          'rate': 1 / 0.95, 'charge': 0.0, 'nomag': True, 'speed': 11.0, 'range': 180.0,
          'aim': (3.0, 30.0, 6.0, 30.0)}),
        ('PL = Reach own, bolt stuck', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 175.0, (0.6, 1.8), PL_HUNTER), (FRX, 127.0, (0.0, 0.0), PL_HUNTER)],
          'rate': 1 / 0.95, 'charge': 0.0, 'nomag': True, 'speed': 11.0, 'range': 180.0,
          'aim': (3.0, 30.0, 6.0, 30.0)}),
        ('PL = Reach own, volley x4', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 175.0, (0.6, 1.8), PL_HUNTER), (FRX, 2.0, (0.0, 0.0), PL_HUNTER)],
          'per_shot': 4, 'rate': 1 / 3.63, 'charge': 3.0, 'nomag': True, 'speed': 11.0,
          'range': 180.0, 'aim': (3.0, 30.0, 6.0, 30.0)}),
        # ... x Reach's explosion_small / explosion_large per armour class (the fuel rod's blast is
        # explosion_large in Reach)
        ('PL = Reach own, Reach mat', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 175.0, (0.6, 1.8), dict(GL_SMALL_LARGE, **PL_HUNTER)),
                    (FRX, 2.0, (0.0, 0.0), PL_HUNTER)],
          'rate': 1 / 0.95, 'charge': 0.0, 'nomag': True, 'speed': 11.0, 'range': 180.0,
          'aim': (3.0, 30.0, 6.0, 30.0)}),
        # FUEL ROD ratio by the direct hit: 75 x 177/160 = 83 (all blast: the fuel rod has no
        # impact), stuck + 75 x 125/160 = 58.6 direct; radius 0.5 x 0.6/0.5, 1.5 x 1.8/2.25; TIMES x
        # 1.25/0.4 = 3.125: a bolt 2.97 s, a volley charge 9.4 s / cycle 11.3 s; 14 x 11/15; range:
        # the fuel rod's 0 is UNSET -> Reach's 180; aim 4 x 3/4, 25 x 30/25, 6 x 6/8, 25 x 30/25
        ('PL = FR ratio, bolt', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 82.97, (0.6, 1.2), PL_HUNTER)], 'rate': 1 / 2.97, 'charge': 0.0,
          'nomag': True, 'speed': 10.27, 'range': 180.0, 'aim': (3.0, 30.0, 4.5, 30.0)}),
        ('PL = FR ratio, bolt stuck', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 82.97, (0.6, 1.2), PL_HUNTER), (FRX, 58.6, (0.0, 0.0), PL_HUNTER)],
          'rate': 1 / 2.97, 'charge': 0.0, 'nomag': True, 'speed': 10.27, 'range': 180.0,
          'aim': (3.0, 30.0, 4.5, 30.0)}),
        ('PL = FR ratio, volley x4', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 82.97, (0.6, 1.2), PL_HUNTER)], 'per_shot': 4, 'rate': 1 / 11.34,
          'charge': 9.375, 'nomag': True, 'speed': 10.27, 'range': 180.0,
          'aim': (3.0, 30.0, 4.5, 30.0)}),
        # ... the CHARGE KEPT (no yardstick charges in Reach: the 0.75 s hold and the 3.0 s charge
        # have no counterpart -> Reach's own), only recovery / spew spacing x 3.125: a bolt 0.75 +
        # 0.625 = 1.375 s, a volley 3.0 + 0.63 x 3.125 = 4.97 s
        ('PL = FR ratio, charge kept, bolt', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 82.97, (0.6, 1.2), PL_HUNTER)], 'rate': 1 / 1.375, 'charge': 0.0,
          'nomag': True, 'speed': 10.27, 'range': 180.0, 'aim': (3.0, 30.0, 4.5, 30.0)}),
        ('PL = FR ratio, charge kept, x4', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 82.97, (0.6, 1.2), PL_HUNTER)], 'per_shot': 4, 'rate': 1 / 4.97,
          'charge': 3.0, 'nomag': True, 'speed': 10.27, 'range': 180.0,
          'aim': (3.0, 30.0, 4.5, 30.0)}),
        # PLASMA GRENADE ratio (the same family: explosion_small both, a free AND a stuck burst in
        # both games) on its table (Elite shield x4, Jackal shield x1.5, Hunter armour x0.25, Flood
        # x2): free 120 x 177/252 = 84.3 over 0.5 x 0.6/0.54, 2.0 x 1.8/1.8; stuck: Halo 1 240 (120
        # area + 120 attached) x 302/352 = 205.9 -> + 121.6 attached; the HOLES (a thrown grenade has
        # no rate, flight, aim) by the RL ratio (the GL's precedent): times x 2.0/0.8 = 2.5 (a bolt
        # 2.375 s, a volley charge 7.5 / cycle 9.075), 12 x 11/8, 128 x 180/175, aim 0 x 3/5, 35 x
        # 30/60, 12 x 6/10, 35 x 30/25
        ('PL = PG ratio, bolt', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 84.29, (0.556, 2.0))], 'rate': 1 / 2.375, 'nomag': True,
          'speed': 16.5, 'range': 131.7, 'aim': (0.0, 17.5, 7.2, 42.0)}),
        ('PL = PG ratio, bolt stuck', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 84.29, (0.556, 2.0)), (PGA, 121.6, (0.0, 0.0))], 'rate': 1 / 2.375,
          'nomag': True, 'speed': 16.5, 'range': 131.7, 'aim': (0.0, 17.5, 7.2, 42.0)}),
        ('PL = PG ratio, volley x4', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 84.29, (0.556, 2.0))], 'per_shot': 4, 'rate': 1 / 9.075, 'charge': 7.5,
          'nomag': True, 'speed': 16.5, 'range': 131.7, 'aim': (0.0, 17.5, 7.2, 42.0)}),
        # ... the CHARGE KEPT: a bolt 0.75 + 0.2 x 2.5 = 1.25 s, a volley 3.0 + 0.63 x 2.5 = 4.575 s
        ('PL = PG ratio, charge kept, bolt', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 84.29, (0.556, 2.0))], 'rate': 1 / 1.25, 'nomag': True,
          'speed': 16.5, 'range': 131.7, 'aim': (0.0, 17.5, 7.2, 42.0)}),
        ('PL = PG ratio, charge kept, x4', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 84.29, (0.556, 2.0))], 'per_shot': 4, 'rate': 1 / 4.575, 'charge': 3.0,
          'nomag': True, 'speed': 16.5, 'range': 131.7, 'aim': (0.0, 17.5, 7.2, 42.0)}),
        # ROCKET ratio by the direct hit: 315 x 177/440 = 126.7 over 0.5 x 0.6/0.75, 2.0 x 1.8/2.5,
        # stuck + 315 x 125/440 = 89.5; times x 2.5 as above
        ('PL = RL ratio, bolt', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 126.7, (0.4, 1.44))], 'rate': 1 / 2.375, 'nomag': True,
          'speed': 16.5, 'range': 131.7, 'aim': (0.0, 17.5, 7.2, 42.0)}),
        ('PL = RL ratio, volley x4', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 126.7, (0.4, 1.44))], 'per_shot': 4, 'rate': 1 / 9.075, 'charge': 7.5,
          'nomag': True, 'speed': 16.5, 'range': 131.7, 'aim': (0.0, 17.5, 7.2, 42.0)}),
        # peers
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Plasma grenade (1/s)', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [PGX], 'radius': (0.5, 2.0), 'rate': 1.0,
          'nomag': True, 'speed': 0.0, 'range': 0.0, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Plasma grenade stuck (1/s)', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [PGX, PGA], 'rate': 1.0,
          'nomag': True, 'speed': 0.0, 'range': 0.0, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Brute Shot port, default', W + r'brute shot\brute shot', 'shot'),
        ('Concussion Rifle (port)', W + r'concussion rifle\concussion rifle', 'shot'),
        ('Grenade Launcher (port)', W + r'grenade launcher\grenade launcher', 'shot'),
    ]},
    # the STICKY DETONATOR (wave C8), step 4a. Halo 4 _pve (the user's pick over the MP tag, H4EK
    # 2026-10-16): 1 loaded / 4 / 6, reload 58 fr (reload_full 51), recovery 1.0 s, error 0.15 /
    # 0.4, aim 4/15 8/15; the charge 24 -> 10 wu/s, gravity 0.25, range 20, impact 5 (collision);
    # sticks to everything but shields (bounces + bursts there), detonated by the second press,
    # 30 s fallback after sticking; burst 75..500 explosion_small over 0.4 -> 2.5 (attached 50..500
    # over 0.4 -> 2.0). Halo 1 approximation A (user): stick + a fuse once at rest, the free burst
    # only (Halo 1 deals attached damage at the stick, B6). Halo 4's yardsticks: rocket 200 impact +
    # 240 explosion_large over 0.9 -> 2.5, 0.8 s, 2 / 4 / 6, 116 fr, 10 -> 20 wu/s, 175, aim 5/60
    # 10/25; fuel rod 100 + 60 over 0.5 -> 2.25, 0.4 s, 5 / 15 / 20, 90 fr, 19.5 -> 8.45, 80, aim
    # 4/25 8/25; plasma grenade free 250 over 0.3 -> 1.45, attached 350 (fuse 0.9 at rest).
    'sticky_detonator': {'port': 'Sticky Detonator', 'weapons': [
        # the BUILT port (step 5b, 2026-10-16): its tags (+ --balanced rows); the charge's burst is its
        # detonation effect's damage (no impact damage since boot 1)
        ('Sticky Detonator (port)', W + r'sticky detonator\sticky detonator', 'shot'),
        ('Sticky Detonator melee (port)', W + r'sticky detonator\sticky detonator', 'melee'),
        # DEFAULT candidate: Halo 4's own, on the plasma grenade's table and on the rocket's
        ('SD = H4 own, PG table', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 500.0, (0.4, 2.5)), (RLX, 5.0, (0.0, 0.0))], 'rate': 1.0, 'mag': 1,
          'reload': 58 / 30.0, 'speed': 24.0, 'range': 20.0, 'aim': (4.0, 15.0, 8.0, 15.0)}),
        ('SD = H4 own, RL table', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 500.0, (0.4, 2.5)), (RLX, 5.0, (0.0, 0.0))], 'rate': 1.0, 'mag': 1,
          'reload': 58 / 30.0, 'speed': 24.0, 'range': 20.0, 'aim': (4.0, 15.0, 8.0, 15.0)}),
        # ROCKET ratio by the direct hit: 315 x 505/440 = 361.5 over 0.4 x 0.5/0.9, 2.5 x 2.0/2.5;
        # times x 2.0/0.8 = 2.5 (recovery 2.5 s); 2 x 1/2; 125 fr x 58/116; 12 x 24/10; 128 x
        # 20/175; aim 0 x 4/5, 35 x 15/60; 12 x 8/10, 35 x 15/25
        ('SD = RL ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 361.5, (0.222, 2.0))], 'rate': 0.4, 'mag': 1,
          'reload': 4.1667 * 58 / 116, 'speed': 28.8, 'range': 14.6,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # PLASMA GRENADE ratio (the sticky family; both explosion_small-ish, a free + stuck burst in
        # both games) on its table: free 120 x 500/250 = 240 over 0.4 x 0.5/0.3, 2.5 x 2.0/1.45; by
        # the STUCK kill (Halo 1 240 = 120 area + 120 attached vs Halo 4's attached 350): 500 x
        # 240/350 = 342.9 as the burst alone; holes by the RL ratio (the GL's precedent)
        ('SD = PG free + RL holes', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 240.0, (0.667, 3.45))], 'rate': 0.4, 'mag': 1,
          'reload': 4.1667 * 58 / 116, 'speed': 28.8, 'range': 14.6,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        ('SD = PG stuck + RL holes', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(PGX, 342.9, (0.667, 3.45))], 'rate': 0.4, 'mag': 1,
          'reload': 4.1667 * 58 / 116, 'speed': 28.8, 'range': 14.6,
          'aim': (0.0, 8.75, 9.6, 21.0)}),
        # FUEL ROD ratio by the direct hit: 75 x 505/160 = 236.7 on its table (Hunters immune) over
        # 0.4 x 0.5/0.5, 2.5 x 1.5/2.25; times x 1.25/0.4 = 3.125; 4 x 1/5 -> 1; 90 fr -> 3.0 s x
        # 58/90; 14 x 24/19.5; range: the fuel rod's 0 is UNSET -> Halo 4's 20; aim 4 x 4/4, 25 x
        # 15/25; 6 x 8/8, 25 x 15/25
        ('SD = FR ratio', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 236.7, (0.4, 1.67))], 'rate': 0.32, 'mag': 1, 'charge': 0.0,
          'reload': 3.0 * 58 / 90, 'speed': 17.2, 'range': 20.0, 'aim': (4.0, 15.0, 6.0, 15.0)}),
        # peers
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Plasma grenade (1/s)', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [PGX], 'radius': (0.5, 2.0), 'rate': 1.0,
          'nomag': True, 'speed': 0.0, 'range': 0.0, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Plasma grenade stuck (1/s)', W + r'rocket launcher\rocket launcher', 'shot',
         {'damage_tags': [PGX, PGA], 'rate': 1.0,
          'nomag': True, 'speed': 0.0, 'range': 0.0, 'aim': (0.0, 0.0, 0.0, 0.0)}),
        ('Grenade Launcher (port)', W + r'grenade launcher\grenade launcher', 'shot'),
        ('Plasma Launcher (port), tap', W + r'plasma launcher\plasma launcher', 'shot',
         {'per_shot': 1, 'charge': 0.0, 'rate': 1 / 0.95}),
        ('Brute Shot port, default', W + r'brute shot\brute shot', 'shot'),
    ]},
    # the RAILGUN (wave C7), step 4a. Halo 4 _pve (H4EK 2026-10-16; MP in brackets): trigger
    # `charge-with-magazine`, charging 0.75 s, charged (hold) 1.5 s [0.5] then 'discharge' (fires by
    # itself); the early release fires barrel 0 = no projectile. Recovery 0.6 s, 1 loaded / 4 / 6, every
    # reload is reload_empty 82 fr; heat 0.36 a round (loss 1/s: never builds at one shot a reload). The
    # slug 100 wu/s flat, range 0 (unset), no gravity: impact 120 `needle` [60 bullet] + a blast 0..180
    # explosion_small [120 explosion_large] over 0.55 [0.675] -> 1.0, core 0.54 = 300 [180] direct; no
    # aoe spike. It STICKS (material response default = attach) and bursts 0.2 s later ('detonation max
    # time if attached'): no overpenetration. Aim (mode 0, unzoomed) 2.5/25 7.5/25, no zoom, error 0.15
    # [0.2] -> 0.8. Halo 4 yardsticks: rocket 200 + 240 = 440, 0.8 s, 2 / 4 / 6, 116 fr, 10 -> 20, 175,
    # aim 5/60 10/25; sniper 80 (sniper), 0.767 s, 4 / 12 / 20, 86 fr, 2799, 500, aim (zoomed only) 1/25
    # 2/25; fuel rod 100 + 60 over 0.5 -> 2.25, 0.4 s, 5 / 15 / 20, 90 fr, 19.5 -> 8.45, 80, aim 4/25 8/25.
    # Every row: the charge per shot (interval = the charge), one round a reload
    'railgun': {'port': 'Railgun', 'weapons': [
        # the BUILT port (step 5b, 2026-10-16): its tags (+ --balanced rows). The slug's hit is the
        # projectile's ATTACHED damage (this tool reads impact + detonation): given as parts on the built
        # tags; the 0.75 s charge a shot (interval = the charge), one round a reload, the 0.2 s fuse
        ('Railgun (port)', W + r'railgun\railgun', 'shot',
         {'parts': [(W + r'railgun\slug impact', 120.0, (0.0, 0.0)),
                    (W + r'railgun\explosion', 180.0, (0.55, 1.0))],
          'rate': 1 / 0.75, 'charge': 0.75, 'delay': 0.2}),
        ('Railgun melee (port)', W + r'railgun\railgun', 'melee'),
        # DEFAULT candidates: Halo 4's own; the impact on the sniper bullet's table (a kinetic slug) or
        # on the rocket's, the blast on the rocket's; + the 0.2 s stick fuse
        ('RG = H4 own (SR+RL tables)', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(SRB, 120.0, (0.0, 0.0)), (RLX, 180.0, (0.55, 1.0))], 'rate': 1 / 0.75,
          'charge': 0.75, 'mag': 1, 'reload': 82 / 30.0, 'speed': 100.0, 'range': 0.0,
          'aim': (2.5, 25.0, 7.5, 25.0), 'delay': 0.2}),
        ('RG = H4 own (RL table)', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 120.0, (0.0, 0.0)), (RLX, 180.0, (0.55, 1.0))], 'rate': 1 / 0.75,
          'charge': 0.75, 'mag': 1, 'reload': 82 / 30.0, 'speed': 100.0, 'range': 0.0,
          'aim': (2.5, 25.0, 7.5, 25.0), 'delay': 0.2}),
        ('RG = H4 MP own (SR+RL)', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(SRB, 60.0, (0.0, 0.0)), (RLX, 120.0, (0.675, 1.0))], 'rate': 1 / 0.75,
          'charge': 0.75, 'mag': 1, 'reload': 82 / 30.0, 'speed': 100.0, 'range': 0.0,
          'aim': (2.5, 25.0, 7.5, 25.0), 'delay': 0.2}),
        # ROCKET ratio by the direct hit: 315 x 300/440 = 214.8 (impact 85.9 + blast 128.9, Halo 4's
        # split) on the rocket's table; radius 0.5 x 0.55/0.9, 2.0 x 1.0/2.5; charge KEPT (no rocket
        # charges); 2 x 1/2; 125 fr x 82/116 = 88.4; 12 x 100/10; range unset (Halo 4's 0); aim: 0 x
        # 2.5/5 degenerate -> the source angle (C8), 35 x 25/60; 12 x 7.5/10, 35 x 25/25
        ('RG = RL ratio', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 85.9, (0.0, 0.0)), (RLX, 128.9, (0.306, 0.8))], 'rate': 1 / 0.75,
          'charge': 0.75, 'mag': 1, 'reload': 88.4 / 30.0, 'speed': 120.0, 'range': 0.0,
          'aim': (2.5, 14.6, 9.0, 35.0), 'delay': 0.2}),
        # FUEL ROD ratio by the direct hit: 75 x 300/160 = 140.6 (56.3 + 84.4) on its table (Hunters
        # immune); radius 0.5 x 0.55/0.5, 1.5 x 1.0/2.25; charge KEPT (Halo 4's fuel rod does not
        # charge); 4 x 1/5 -> 1; 90 fr x 82/90; 14 x 100/19.5; aim 4 x 2.5/4, 25; 6 x 7.5/8, 25
        ('RG = FR ratio', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 56.3, (0.0, 0.0)), (FRX, 84.4, (0.55, 0.667))], 'rate': 1 / 0.75,
          'charge': 0.75, 'mag': 1, 'reload': 82 / 30.0, 'speed': 71.8, 'range': 0.0,
          'aim': (2.5, 25.0, 5.6, 25.0), 'delay': 0.2}),
        # SNIPER ratio: 101 x 300/80 = 378.8 on the bullet's table (no splash); 4 x 1/4; 94 fr x 82/86
        # = 89.6; 1000 x 100/2799 = 35.7; aim: Halo 4's sniper has none unzoomed (degenerate) -> own
        ('RG = Sniper ratio', W + r'sniper rifle\sniper rifle', 'shot',
         {'parts': [(SRB, 378.8, (0.0, 0.0))], 'rate': 1 / 0.75, 'charge': 0.75, 'mag': 1,
          'reload': 89.6 / 30.0, 'speed': 35.7, 'range': 0.0, 'aim': (2.5, 25.0, 7.5, 25.0)}),
        # peers
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Sniper Rifle', W + r'sniper rifle\sniper rifle', 'shot'),
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Spartan Laser (port)', W + r'spartan laser\spartan laser', 'shot'),
        ('Binary Rifle (port)', W + r'binary rifle\binary rifle', 'shot'),
    ], 'enemies': [
        ('Sentinel', r'characters\sentinel\sentinel', 'sentinel'),
        ('Flood combat (elite)', r'characters\floodcombat elite\floodcombat elite plasma rifle',
         'floodcombat elite'),
    ]},
    # the INCINERATION CANNON (wave C9), step 4a. Halo 4 (H4EK 2026-10-16): trigger `latch`, no charge,
    # recovery 0.8 s, 1 loaded / 4 / 6, reload 91 fr (empty = full), zoom 1.8, aim 5/60 10/25. The shell
    # 21 wu/s flat, range 175, no gravity: impact 200 `collision` + blast 40..240 explosion_large over
    # 0.75 -> 2.0 (core 0.75) = the Halo 4 ROCKET's own 200 + 240 (its blast 0.9 -> 2.5). THE CLUSTER: the
    # detonation effect's event 6 (0.2 s after the burst) makes 5 `submunition` projectiles, 5 wu/s,
    # pitched 45 deg off the surface + a 33 deg conical spread; each bounces off the world (friction 0.1),
    # bursts on a unit, at 0.6-1.0 s from creation or below 3 wu/s (range 7, gravity x5): impact 200
    # `collision` (the shell's tag) + 30..120 explosion_large over 0.61 -> 1.25 (core 0.6). No burn /
    # damage over time anywhere. Bomblets on a target: 0 (they scatter 3-5 wu away) to 5 (a big target)
    'incineration_cannon': {'port': 'Incineration Cannon', 'weapons': [
        # the BUILT port (step 5b, 2026-10-17): its tags (+ --balanced rows); direct hit = the shell's impact + burst
        # (the bomblets' 5 x 120 come on top when they reach the target: the + 5 bomblets rows)
        ('Incineration Cannon (port)', W + r'incineration cannon\incineration cannon', 'shot'),
        ('Incineration Cannon melee (port)', W + r'incineration cannon\incineration cannon', 'melee'),
        # DEFAULT candidates: Halo 4's own on the rocket's table (Halo 4's shell IS its rocket's damage)
        ('IC = H4 own, direct', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 200.0, (0.0, 0.0)), (RLX, 240.0, (0.75, 2.0))], 'rate': 1 / 0.8, 'mag': 1,
          'reload': 91 / 30.0, 'speed': 21.0, 'range': 175.0, 'aim': (5.0, 60.0, 10.0, 25.0)}),
        ('IC = H4 own, + 2 bomblets', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 200.0, (0.0, 0.0)), (RLX, 240.0, (0.75, 2.0)), (RLX, 240.0, (0.61, 1.25))],
          'rate': 1 / 0.8, 'mag': 1, 'reload': 91 / 30.0, 'speed': 21.0, 'range': 175.0,
          'aim': (5.0, 60.0, 10.0, 25.0)}),
        ('IC = H4 own, + 5 bomblets', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 200.0, (0.0, 0.0)), (RLX, 240.0, (0.75, 2.0)), (RLX, 600.0, (0.61, 1.25))],
          'rate': 1 / 0.8, 'mag': 1, 'reload': 91 / 30.0, 'speed': 21.0, 'range': 175.0,
          'aim': (5.0, 60.0, 10.0, 25.0)}),
        # ROCKET ratio by the direct hit: 315/440 -> impact 143.2 + blast 171.8, a bomblet 85.9; radius
        # 0.75 x 0.5/0.9, 2.0 x 2.0/2.5; bomblet 0.61 x 0.5/0.9, 1.25 x 0.8; times x 2.0/0.8 (2.0 s); 1
        # loaded; 125 fr x 91/116 = 98.1; 12 x 21/10; 128 x 175/175; aim: the source angle 5 (C8), 35 x
        # 60/60; 12 x 10/10, 35 x 25/25
        ('IC = RL ratio, direct', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 143.2, (0.0, 0.0)), (RLX, 171.8, (0.417, 1.6))], 'rate': 0.5, 'mag': 1,
          'reload': 98.1 / 30.0, 'speed': 25.2, 'range': 128.0, 'aim': (5.0, 35.0, 12.0, 35.0)}),
        ('IC = RL ratio, + 5 bomblets', W + r'rocket launcher\rocket launcher', 'shot',
         {'parts': [(RLX, 143.2, (0.0, 0.0)), (RLX, 171.8, (0.417, 1.6)), (RLX, 429.5, (0.339, 1.0))],
          'rate': 0.5, 'mag': 1, 'reload': 98.1 / 30.0, 'speed': 25.2, 'range': 128.0,
          'aim': (5.0, 35.0, 12.0, 35.0)}),
        # FUEL ROD ratio by the direct hit: 75/160 -> 93.75 + 112.5, a bomblet 56.25, on its table (Hunters
        # immune: B5's rule -> Halo 4's values for Hunters in default); radius 0.75 x 0.5/0.5, 2.0 x
        # 1.5/2.25; times x 1.25/0.4 (2.5 s); 1 loaded; 3.0 s x 91/90; 14 x 21/19.5; range: the fuel
        # rod's 0 is UNSET -> Halo 4's 175; aim 4 x 5/4, 25 x 60/25; 6 x 10/8, 25
        ('IC = FR ratio, direct', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 93.75, (0.0, 0.0)), (FRX, 112.5, (0.75, 1.333))], 'rate': 0.4, 'mag': 1,
          'charge': 0.0, 'reload': 3.0 * 91 / 90, 'speed': 15.1, 'range': 175.0,
          'aim': (5.0, 60.0, 7.5, 25.0)}),
        ('IC = FR ratio, + 5 bomblets', W + r'fuel rod gun\fuel rod', 'shot',
         {'parts': [(FRX, 93.75, (0.0, 0.0)), (FRX, 112.5, (0.75, 1.333)), (FRX, 281.25, (0.61, 0.833))],
          'rate': 0.4, 'mag': 1, 'charge': 0.0, 'reload': 3.0 * 91 / 90, 'speed': 15.1, 'range': 175.0,
          'aim': (5.0, 60.0, 7.5, 25.0)}),
        # peers
        ('Rocket Launcher', W + r'rocket launcher\rocket launcher', 'shot'),
        ('Fuel Rod (restored)', W + r'fuel rod gun\fuel rod', 'shot'),
        ('Brute Shot (port)', W + r'brute shot\brute shot', 'shot'),
        ('Concussion Rifle (port)', W + r'concussion rifle\concussion rifle', 'shot'),
        ('Sticky Detonator (port)', W + r'sticky detonator\sticky detonator', 'shot'),
        ('Grenade Launcher (port)', W + r'grenade launcher\grenade launcher', 'shot'),
    ]},
}

ENEMIES = [
    ('Grunt minor', r'characters\grunt\grunt minor plasma pistol', 'grunt'),
    ('Jackal (body)', r'characters\jackal\jackal minor plasma pistol', 'jackal'),
    ('Elite minor', r'characters\elite\elite minor\elite minor plasma rifle', 'elite'),
    ('Elite major', r'characters\elite\elite major\elite major plasma rifle', 'elite'),
    ('Elite commander', r'characters\elite\elite commander\elite commander plasma rifle', 'elite'),
    ('Hunter (armour)', r'characters\hunter\hunter', 'hunter'),
    ('Flood combat (human)', r'characters\floodcombat_human\floodcombat_human', 'floodcombat_human'),
]


def load(defn, rel, ext):
    p = os.path.join(TAGS, rel + ext)
    return defn.build(filepath=p).data.tagdata if os.path.exists(p) else None


def damage(rel):
    """{'dmg', 'radius', 'mods': {material: x}} of one damage effect."""
    j = load(jpt__def, rel, '.damage_effect')
    if j is None:
        return None
    up = j.damage.damage_upper_bound
    mods = {k: getattr(j.damage_modifiers, k) for k in j.damage_modifiers.desc['NAME_MAP']}
    return {'tag': rel, 'dmg': (up[0] + up[1]) / 2.0, 'radius': (j.radius[0], j.radius[1]),
            'mods': mods}


def projectile_damage(rel):
    """Every damage a projectile deals on a direct hit: impact + its detonation's parts."""
    p = load(proj_def, rel, '.projectile')
    if p is None:
        return [], None
    out = []
    ph = p.proj_attrs.physics
    if ph.impact_damage.filepath:
        out.append(damage(ph.impact_damage.filepath))
    eff = p.proj_attrs.detonation.effect.filepath
    if eff:
        e = load(effe_def, eff, '.effect')
        for ev in (e.events.STEPTREE if e else []):
            for part in ev.parts.STEPTREE:
                if part.type.tag_class.enum_name == 'damage_effect':
                    out.append(damage(part.type.filepath))
    # a 0-damage part (Halo 1's shared frag-grenade 'shock wave', radius 8) only shoves
    return [d for d in out if d and d['dmg'] > 0], p


def anim_seconds(rel, names):
    a = load(antr_def, rel, '.model_animations') if rel else None
    if a is None:
        return None
    for anim in a.animations.STEPTREE:
        if anim.name in names:
            return anim.frame_count / 30.0
    return None


def weapon(label, rel, mode, overrides, extra=None):
    d = load(weap_def, rel, '.weapon')
    w = d.weap_attrs
    fp = w.interface.first_person_animations.filepath
    out = {'label': label, 'mode': mode,
           'aim': (math.degrees(w.aiming.autoaim_angle), w.aiming.autoaim_range,
                   math.degrees(w.aiming.magnetism_angle), w.aiming.magnetism_range)}
    if mode == 'melee':
        out['damage'] = [damage(w.melee.player_damage.filepath)] if w.melee.player_damage.filepath else []
        out['interval'] = anim_seconds(fp, ('first-person melee',)) or 1.0
        out['charge'], out['mag'], out['reload'], out['per_shot'] = 0.0, None, None, 1
        out['speed'] = out['range'] = None
        # a melee CANDIDATE (step 4a, the Gravity Hammer): its swing as PARTS, each a Halo 1
        # damage effect's materials with the candidate's damage [, radius, {material: x}]
        # (smash + area explosion = one hit), its own swing interval and aim assist
        if extra and extra.get('parts'):
            out['damage'] = []
            for part in extra['parts']:
                d = damage(part[0])
                d['dmg'] = part[1]
                if len(part) > 2 and part[2]:
                    d['radius'] = tuple(part[2])
                if len(part) > 3:
                    d['mods'].update(part[3])
                out['damage'].append(d)
        for k in ('interval', 'aim', 'age'):
            if extra and extra.get(k) is not None:
                out[k] = tuple(extra[k]) if k == 'aim' else extra[k]
    else:
        tr = w.triggers.STEPTREE[0]
        rps = tr.firing.rounds_per_second
        out['rps'] = max(rps[0], rps[1])
        out['charge'] = tr.charging.charging_time
        # a CHARGED TRIGGER PAIR (the Spartan Laser on the plasma pistol): trigger 0 charges
        # and fires trigger 1 when charged ('discharge') -- the shot is trigger 1's projectile
        # and heat; trigger 0's own round (a tap) is ignored
        if (len(w.triggers.STEPTREE) > 1 and out['charge']
                and tr.charging.overcharged_action.enum_name == 'discharge'):
            tr = w.triggers.STEPTREE[1]
            out['pair'] = True
        out['per_shot'] = tr.projectile.projectiles_per_shot or 1
        if extra and extra.get('per_shot'):  # a pellet CANDIDATE on a single-round tag
            out['per_shot'] = extra['per_shot']
        dmg, p = projectile_damage(tr.projectile.projectile.filepath)
        out['damage'] = dmg
        out['speed'] = p.proj_attrs.physics.initial_velocity if p else None
        out['range'] = p.proj_attrs.detonation.maximum_range if p else None
        out['interval'] = 1.0 / out['rps'] if out['rps'] else 0.0
        if out['charge']:                    # a charged shot cannot repeat faster than it charges
            out['interval'] = max(out['interval'], out['charge'])
        mags = w.magazines.STEPTREE
        out['mag'] = (mags[0].rounds_loaded_maximum if len(mags) and mags[0].rounds_loaded_maximum
                      else None)
        out['rounds_per_shot'] = tr.firing.rounds_per_shot
        out['reload'] = anim_seconds(fp, ('first-person reload-empty', 'first-person reload-full'))
        out['tag_rps'] = out['rps']
        if extra and extra.get('rate'):
            out['rps'] = extra['rate']
            out['interval'] = 1.0 / out['rps']
        # a CANDIDATE that has no tag yet (step 4a): the base tag's projectile materials
        # with the candidate's own per-round damage, magazine and reload
        # damage the projectile walk does not reach: Halo 1's needle has a 0 impact damage
        # and deals its 10 through `detonation damage` (the supercombine is `explosion`)
        if extra and extra.get('damage_tags'):
            out['damage'] = [damage(t) for t in extra['damage_tags']]
        if extra and extra.get('dmg') is not None:
            for d in out['damage']:
                d['dmg'] = extra['dmg']
        # a shot as PARTS (step 4a, the Grenade Launcher: Reach's impact + explosion [+ EMP]),
        # the melee candidates' shape: (Halo 1 damage tag, damage[, radius, {material: x}])
        if extra and extra.get('parts'):
            out['damage'] = []
            for part in extra['parts']:
                d = damage(part[0])
                d['dmg'] = part[1]
                if len(part) > 2 and part[2]:
                    d['radius'] = tuple(part[2])
                if len(part) > 3:
                    d['mods'].update(part[3])
                out['damage'].append(d)
        # `rounds_per_shot` / `reserve` (the Boltshot's bolt row): the row's own rounds a shot, and the
        # rounds Halo 1 keeps back -- it auto-reloads once fewer are loaded than ANY trigger costs
        # (the blast's 5: 4 kept back; a balanced `Rounds Per Shot` row moves it) -- unless that
        # trigger has 'can fire with partial ammo' (the Boltshot since 2026-12-14: no reserve)
        if extra and extra.get('rounds_per_shot'):
            out['rounds_per_shot'] = extra['rounds_per_shot']
        if extra and extra.get('reserve') is not None:
            out['reserve'] = extra['reserve']
        if extra and extra.get('mag'):
            out['mag'] = extra['mag']
        if extra and extra.get('reload'):
            out['reload'] = extra['reload']
        h = w.heat
        out['heat'] = (tr.misc.heat_generated_per_round, h.overheated_threshold,
                       h.loss_per_second, h.recovery_threshold)
        out['age'] = tr.misc.age_generated_per_round
        # a CANDIDATE's own heat / battery (step 4a, the Beam Rifle): heat = (per round,
        # overheated threshold, loss/s, recovery threshold[, loss/s while overheated --
        # Halo 3 has two, Halo 1 one]); 'nomag' = a battery weapon on a magazine tag
        if extra and extra.get('heat'):
            out['heat'] = tuple(extra['heat'])
        if extra and extra.get('age') is not None:
            out['age'] = extra['age']
        if extra and extra.get('nomag'):
            out['mag'] = out['reload'] = None
        if extra and extra.get('heat_sim'):  # time to kill waits out overheats (see kill)
            out['heat_sim'] = True
        # a HEAT MODEL (the Plasma Repeater, B3): a rate that changes with heat (Reach) or
        # with the held time (Halo 1's trigger), a loss that changes with heat, a vent; 'tag'
        # = the Halo 1 tag's own (rate from -> to over the acceleration time, one loss)
        m = extra.get('heat_model') if extra else None
        if m == 'tag':
            m = {'rate': ('time', rps[0], rps[1], tr.firing.acceleration_time or 1e-6),
                 'hpr': out['heat'][0], 'oh': out['heat'][1], 'loss': out['heat'][2],
                 'rec': out['heat'][3], 'cool_firing': True, 'h1_ticks': True}
        if m:
            out['heat_model'] = m
            out['heat'] = (m['hpr'], m['oh'], model_loss(m, 0.0), m['rec'])
            out['rps'] = max(m['rate'][1], m['rate'][2])     # the table's rate: the fastest
            out['interval'] = 1.0 / out['rps']
        if extra and extra.get('charge') is not None:
            out['charge'] = extra['charge']
            out['interval'] = 1.0 / out['rps'] if out['rps'] else 0.0
        for k in ('speed', 'range', 'aim'):  # a candidate's own projectile / aim assist
            if extra and extra.get(k) is not None:
                out[k] = tuple(extra[k]) if k == 'aim' else extra[k]
        if extra and extra.get('mods'):      # per-material modifiers over the base table
            for d in out['damage']:
                d['mods'].update(extra['mods'])
        if extra and extra.get('radius'):    # a candidate's own splash (inner, outer wu)
            for d in out['damage']:
                d['radius'] = tuple(extra['radius'])
    # a SUPERCOMBINE (step 4a, the Needle Rifle): (count, damage tag, damage) -- every
    # count-th stuck needle adds the super explosion on that tag's materials, but only if
    # the first of them is still stuck: (count - 1) x interval <= 'timer' (the needle's
    # attached life; Halo 1's count is the engine's 7). 'delay' = seconds from the last
    # hit to its damage (Halo 1's needle bursts 0.75 s after it sticks)
    if extra and extra.get('super'):
        n, tag, dmg = extra['super']
        d = damage(tag)
        if dmg is not None:                  # None: the BUILT tag's own (the port row)
            d['dmg'] = dmg
        timer = extra.get('timer')
        if timer == 'tag' and p is not None:  # the port's own attached life (timer max)
            timer = p.proj_attrs.detonation.timer[1]
        out['super'] = (n, d, timer)
    if extra and extra.get('delay'):
        out['delay'] = extra['delay']
    if extra and extra.get('cap'):
        out['cap'] = extra['cap']
    if extra and extra.get('burst'):         # (rounds, spacing s, cycle s): Halo 3's burst
        out['burst'] = extra['burst']
    apply_rows(out, overrides)
    return out


AIM = ('Autoaim Angle', 'Autoaim Range', 'Magnetism Angle', 'Magnetism Range')


def apply_rows(out, rows):
    """Catalog balance rows over one computed weapon, for the fields that change a time to
    kill or the role table: trigger rate / charge, aim assist, damage, splash, per-material
    modifiers. (Energy, ammo, animation rows do not enter the simulation.)"""
    aim = list(out['aim'])
    for r in rows:
        f, v = r['field'], r['value']
        if r['class'] == 'weap':
            if f == 'Charging Time':
                out['charge'] = v
            elif f in ('Rounds Per Second', 'Rounds Per Second Max'):
                out['rps'] = v if f == 'Rounds Per Second Max' else max(v, out.get('rps') or 0)
            elif f == 'Rounds Per Shot' and out.get('reserve') is not None:
                out['reserve'] = int(v) - 1             # the blast's cost row (the Boltshot)
            elif f == 'Rounds Loaded Maximum':          # a magazine row (the SMG's 112)
                out['mag'] = int(v)
            elif f in AIM:
                aim[AIM.index(f)] = v
            elif f == 'Age Generated Per Round':
                out['age'] = v
            elif f == 'Heat Loss Per Second' and out.get('heat'):
                out['heat'] = (out['heat'][0], out['heat'][1], v) + tuple(out['heat'][3:])
        elif r['class'] == 'proj' and f == 'Timer Max' and out.get('super'):
            out['super'] = out['super'][:2] + (v,)   # the balanced attached life (the Needle Rifle)
        elif r['class'] == 'jpt!':
            for d in out['damage'] + ([out['super'][1]] if out.get('super') else []):
                if d['tag'].lower() != r['tag'].lower():
                    continue
                if f == 'Radius':
                    d['radius'] = (v, d['radius'][1])
                elif f == 'Radius Max':
                    d['radius'] = (d['radius'][0], v)
                elif f in ('Damage Upper Bound', 'Damage Upper Bound Max'):
                    # the two bounds of the random range, kept apart: damage = their mean
                    # (the Mauler's balanced pellet 12.6..17.5; earlier ports wrote both alike)
                    d.setdefault('up', [d['dmg'], d['dmg']])[f.endswith('Max')] = v
                    d['dmg'] = sum(d['up']) / 2.0
                else:
                    key = f.lower().replace(' ', '_')
                    if key in d['mods']:
                        d['mods'][key] = v
    out['aim'] = tuple(aim)
    if out.get('charge') and out.get('heat') and out['heat'][0] >= out['heat'][1] > 0:
        # every charged shot OVERHEATS (the Spartan Laser -- a charged trigger pair until its
        # Armed test 5, then the fuel rod's one trigger): one shot a charge + a vent
        hpr, oh, loss, rec = out['heat'][:4]
        # Halo 1 CHARGES DURING THE OVERHEAT (the Spartan Laser's Armed test 6): a held cycle
        # is the LONGER of charge and vent, not their sum
        out['interval'] = max(out['charge'], (oh - rec) / loss)
        out['rps'] = 1.0 / out['interval']
        out['tag_rps'] = None
        return
    if out['mode'] != 'melee':
        # a MEASURED engine cap wins over a balanced rate row (SMG: the 22.5 row fires 15/s)
        if out.get('cap') and out.get('rps'):
            out['rps'] = min(out['rps'], out['cap'])
        # the 30 Hz RESET rule (every game: the Plasma Repeater probe, the Focus Rifle probe's
        # 29..30 -> 30/s, reports/rof_test.jsonl 2026-11-23): a shot every ceil(30 / rate)
        # ticks, no 15/s cap -- the rate a tag (or a candidate's rate) actually FIRES
        out['interval'] = (round(30.0 / tc.tick_rate(out['rps'])) / 30.0) if out.get('rps') else 0.0
        if out['charge']:
            out['interval'] = max(out['interval'], out['charge'])
        if out.get('burst'):                 # the mean interval: a burst's rounds per cycle
            out['interval'] = out['burst'][2] / out['burst'][0]
            out['tag_rps'] = None            # not a measured rate: no '*'


def balanced_anims(port):
    """The port's catalog animation multipliers ({'reload': x, 'swap': x})."""
    cat = json.load(open(CATALOG, encoding='utf-8'))
    e = next((x for x in cat.get('Halo 1', []) if x['weapon'] == port), None)
    return (e or {}).get('anims') or {}


def balanced_overrides(port):
    """The port's catalog balance rows (Halo 1)."""
    cat = json.load(open(CATALOG, encoding='utf-8'))
    e = next((x for x in cat.get('Halo 1', []) if x['weapon'] == port), None)
    return e.get('balance', []) if e else []


def scales():
    g = load(matg_def, r'globals\globals', '.globals')
    es = g.difficulties.STEPTREE[0].enemy_scales
    return {'normal': (es.vitality[1], es.shield[1]), 'legendary': (es.vitality[3], es.shield[3])}


def enemy(path, char):
    a = load(actv_def, path, '.actor_variant')
    c = load(coll_def, os.path.join('characters', char, char), '.model_collision_geometry')
    body = (a.unit_properties.body_vitality if a and a.unit_properties.body_vitality else
            c.body.maximum_body_vitality)
    shield = (a.unit_properties.shield_vitality if a and a.unit_properties.shield_vitality else
              c.shield.maximum_shield_vitality)
    body_mat = c.materials.STEPTREE[0].material_type.enum_name if len(c.materials.STEPTREE) else ''
    shield_mat = c.shield.shield_material_type.enum_name
    if char == 'jackal':                     # the hand shield is a separate target
        shield = 0
    return body, shield, body_mat, shield_mat


def heat_times(wpn, shots):
    """Times of `shots` rounds fired as fast as the rate and HEAT allow (a semi-automatic
    tapped at its cap): the heat falls by loss/s in each gap; a round that reaches the
    overheated threshold locks the trigger until the heat is back at the recovery threshold
    (Halo 3: at the overheated loss/s). ASSUMED for Halo 1: a tapped weapon cools between
    taps (the Sentinel Beam's 'cools only while not firing' was a HELD trigger)."""
    hpr, oh, loss, rec = wpn['heat'][:4]
    loss_oh = wpn['heat'][4] if len(wpn['heat']) > 4 else loss
    t, heat, out = 0.0, 0.0, []
    for k in range(shots):
        if k:
            if heat >= oh:                       # overheated: wait for the recovery threshold
                wait = max(wpn['interval'], (heat - rec) / loss_oh if loss_oh else 1e9)
                heat = max(0.0, heat - wait * loss_oh)
            else:
                wait = wpn['interval']
                heat = max(0.0, heat - wait * loss)
            t += wait
        heat += hpr
        out.append(t)
    return out


def model_rate(m, heat, held):
    """Rounds/s of a heat MODEL (the Plasma Repeater, B3): ('heat', cold, hot, exp) = Reach's
    heat_driven_rate_of_fire (cold + (hot - cold) x heat^exp); ('time', from, to, accel s) =
    Halo 1's trigger (from -> to linearly over the time the trigger has been held)."""
    kind, a, b, k = m['rate'][:4]
    if kind == 'time' and m.get('h1_ticks'):
        k *= H1_RAMP                         # the ramp the engine runs (the probe, B3)
    f = min(1.0, heat) ** k if kind == 'heat' else min(1.0, held / k)
    return a + (b - a) * f


def model_loss(m, heat):
    """Heat loss/s at a heat: a constant, or (heat, loss) points linearly between."""
    pts = m['loss']
    if not isinstance(pts, (list, tuple)):
        return pts
    if heat <= pts[0][0]:
        return pts[0][1]
    for (h0, l0), (h1, l1) in zip(pts, pts[1:]):
        if heat <= h1:
            return l0 + (l1 - l0) * (heat - h0) / (h1 - h0)
    return pts[-1][1]


def model_times(wpn, shots):
    """Times of `shots` rounds, trigger HELD from cold, for a heat model, in 30 Hz ticks: the
    first round at 0, then the rate accumulates; heat = `hpr` a round + `hpt` a tick held
    (Reach's heat_generated_per_round FUNCTION is per TICK); no cooling while firing. `oh`
    None = never overheats (Reach's repeater: heat stops at 1, the rate at its hot end);
    else at `oh` the gun overheats and cools to `rec` at its one loss (Halo 1) and the held
    clock restarts (the trigger is released)."""
    m = wpn['heat_model']
    t, held, heat, acc, out = 0.0, 0.0, 0.0, 1.0, []
    while len(out) < shots and t < 600:
        if m['oh'] is not None and heat >= m['oh'] - 1e-9:
            while heat > m['rec']:
                # `loss_oh`: a second loss while overheated (Halo 3 / 4 have two, Halo 1 one)
                heat -= (m['loss_oh'] if 'loss_oh' in m else model_loss(m, heat)) / 30.0
                t += 1 / 30.0
            heat, held, acc = max(heat, 0.0), 0.0, 1.0
        if acc >= 1.0 - 1e-9:
            # the sum RESETS on a shot in EVERY game (Halo 1: the probe; Reach / Halo 3 / ODST /
            # Halo 4 / Halo 2: rof_test_stage.py, reports/rof_test.jsonl, 2026-11-23 -- the
            # Reach models here carried the remainder before)
            acc = 0.0
            out.append(t)
            heat = min(heat + m['hpr'], 1.0)
            continue
        acc += model_rate(m, heat, held) / 30.0
        heat = min(heat + m.get('hpt', 0.0), 1.0)
        if m.get('cool_firing'):         # Halo 1 cools WHILE firing too (the Plasma Repeater,
            heat = max(0.0, heat - model_loss(m, heat) / 30.0)    # boot 1: it never overheated)
        held += 1 / 30.0
        t += 1 / 30.0
    return out


def cool_time(m, top):
    """Seconds of passive cooling from `top` heat to 0 (trigger up, no vent)."""
    t, h = 0.0, top
    while h > 0 and t < 999:
        h -= model_loss(m, h) / 30.0
        t += 1 / 30.0
    return t


def kill(wpn, body, shield, bmat, smat):
    """(shots, seconds) for a burst from cold."""
    per = []
    for d in wpn['damage']:
        per.append((d['dmg'] * d['mods'].get(smat, 1.0), d['dmg'] * d['mods'].get(bmat, 1.0)))
    if not per:
        return None, None
    s_hit = sum(p[0] for p in per) * wpn['per_shot']
    b_hit = sum(p[1] for p in per) * wpn['per_shot']
    if b_hit <= 0:
        return None, None
    sup = wpn.get('super')
    if sup and sup[2] is not None and (sup[0] - 1) * wpn['interval'] > sup[2]:
        sup = None                           # the first needle bursts before the last sticks
    base_s, base_b = s_hit, b_hit
    shots, sh, bo = 0, shield, body
    while bo > 0 and shots < 500:
        shots += 1
        s_hit, b_hit = base_s, base_b
        if sup and shots % sup[0] == 0:
            s_hit += sup[1]['dmg'] * sup[1]['mods'].get(smat, 1.0)
            b_hit += sup[1]['dmg'] * sup[1]['mods'].get(bmat, 1.0)
        if sh > 0 and s_hit > 0:
            if s_hit >= sh:                  # the killing shot's overflow reaches the body
                frac = 1 - sh / s_hit
                sh = 0
                bo -= b_hit * frac
            else:
                sh -= s_hit
        else:
            bo -= b_hit
    if wpn.get('burst'):                     # whole cycles, then the spacing inside the last burst
        n, spacing, cycle = wpn['burst']
        t = wpn['charge'] + ((shots - 1) // n) * cycle + ((shots - 1) % n) * spacing
    else:
        t = wpn['charge'] + (shots - 1) * wpn['interval']
    if wpn.get('heat_sim'):
        t = wpn['charge'] + heat_times(wpn, shots)[-1]
    if wpn.get('heat_model'):
        t = wpn['charge'] + model_times(wpn, shots)[-1]
    if wpn.get('mag') and wpn.get('reload'):
        per_mag = max(1, (wpn['mag'] - wpn.get('reserve', 0)) // max(1, wpn.get('rounds_per_shot') or 1))
        t += ((shots - 1) // per_mag) * wpn['reload']
    return shots, t + wpn.get('delay', 0.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('set', choices=sorted(SETS))
    ap.add_argument('--balanced', action='store_true')
    a = ap.parse_args()
    s = SETS[a.set]
    over = balanced_overrides(s['port']) if a.balanced else []
    rows = [weapon(e[0], e[1], e[2], over if '(restored)' in e[0] or '(port)' in e[0] else [],
                   e[3] if len(e) > 3 else None)
            for e in s['weapons']]
    if a.balanced:                       # the catalog's reload retime (anims) too
        mult = balanced_anims(s['port']).get('reload')
        for r, e in zip(rows, s['weapons']):
            if mult and r.get('reload') and ('(restored)' in e[0] or '(port)' in e[0]):
                r['reload'] *= mult
    enemies = ENEMIES + s.get('enemies', [])
    print('%s%s\n' % (s['port'], '  -- BALANCED rows applied' if a.balanced else ''))
    print('%-26s %8s %7s %8s %6s %6s %5s %6s %6s %6s  %s' % (
        'weapon', 'damage', 'splash', 'interval', 'rate', 'dps', 'mag', 'reload', 'speed',
        'range', 'aim assist (deg/wu auto, magnet)'))
    for r in rows:
        dmg = '+'.join('%g' % round(d['dmg'], 1) for d in r['damage']) or '-'
        spl = max((d['radius'][1] for d in r['damage']), default=0)
        rate = 1.0 / r['interval'] if r['interval'] else 0
        dps = sum(d['dmg'] for d in r['damage']) * r['per_shot'] * rate
        tag = r.get('tag_rps')
        rtxt = ('%.4g' % rate) + ('*' if tag and abs(tag - rate) > 0.01 else '')
        print('%-26s %8s %7s %7.2fs %6s %6.0f %5s %6s %6s %6s  %4.1f/%-4g %4.1f/%-4g'
              % (r['label'], dmg, '%.2f' % spl if spl else '-', r['interval'], rtxt, dps,
                 r.get('mag') or '-', '%.1fs' % r['reload'] if r.get('reload') else '-',
                 '%g' % r['speed'] if r.get('speed') else '-',
                 '%g' % r['range'] if r.get('range') else '-', *r['aim']))
    if any(r.get('tag_rps') and abs(r['tag_rps'] - 1.0 / r['interval']) > 0.01 for r in rows
           if r['interval']):
        print('  * not the tag rate: the 30 Hz reset rule (ceil(30 / rate) ticks) or a rate measured '
              'in game (tag: %s)' % ', '.join(
            '%s %g/s' % (r['label'], r['tag_rps']) for r in rows
            if r.get('tag_rps') and r['interval'] and abs(r['tag_rps'] - 1.0 / r['interval']) > 0.01))
    hot = [r for r in rows if r.get('heat') and (r['heat'][0] or r.get('age'))
           and not r.get('heat_model')]
    if hot:
        print('\nSUSTAINED FIRE (heat / battery)')
        print('%-26s %9s %9s %9s %10s %8s %10s %9s' % ('weapon', 'heat/rnd', 'overheat', 'loss/s',
                                                      'to overheat', 'vent', 'battery', 'per batt'))
        for r in hot:
            hpr, oh, loss, rec = r['heat'][:4]
            rate = 1.0 / r['interval']
            net = hpr * rate - loss
            t_oh = ('%.1fs' % (oh / net)) if hpr and net > 0 else 'never'
            vent = ('%.1fs' % ((oh - rec) / loss)) if hpr and loss else '-'
            rounds = (1.0 / r['age']) if r.get('age') else 0
            if r.get('heat_sim'):            # a tapped weapon: count rounds, vent at its own loss
                loss_oh = r['heat'][4] if len(r['heat']) > 4 else loss
                n, heat = 0, 0.0
                while heat < oh and n < 999:
                    heat = max(0.0, heat - (r['interval'] * loss if n else 0)) + hpr
                    n += 1
                t_oh = '%d rnds' % n if n < 999 else 'never'
                vent = '%.1fs' % ((oh - rec) / loss_oh) if loss_oh else '-'
                times = heat_times(r, 400)
                in10 = sum(1 for x in times if x < 10.0)
                dmg = sum(d['dmg'] for d in r['damage']) * r['per_shot']
                extra = '  10 s: %d rnds = %.0f dps' % (in10, in10 * dmg / 10.0)
            else:
                extra = ''
            print('%-26s %9.4f %9g %9g %10s %8s %10s %9s%s'
                  % (r['label'], hpr, oh, loss, t_oh, vent,
                     ('%d rnds' % rounds) if rounds else '-',
                     ('%.1fs' % (rounds / rate)) if rounds else '-', extra))
    models = [r for r in rows if r.get('heat_model')]
    if models:
        print('\nHEAT MODEL (trigger held from cold, 30 Hz ticks; cooling while firing where a row sets cool_firing)')
        print('%-26s %7s %7s %13s %13s %8s %8s %8s %13s %13s %13s' % (
            'weapon', 'heat/rd', 'heat/tk', 'to overheat', 'slow (<5/s)', 'vent', 'cool 0',
            'battery', '3 s: rnds/dps', '10 s: rnds/dps', '30 s: rnds/dps'))
        for r in models:
            m = r['heat_model']
            times = model_times(r, 1200)
            gaps = [b - a for a, b in zip(times, times[1:])]
            n = (next((i + 1 for i, g in enumerate(gaps) if g > 0.4), None)
                 if m['oh'] is not None else None)
            slow = next((i + 1 for i, g in enumerate(gaps) if g > 0.2 + 1e-6), None)
            vent = gaps[n - 1] if n else None
            dmg = sum(d['dmg'] for d in r['damage']) * r['per_shot']
            cells = []
            for span in (3.0, 10.0, 30.0):
                k = sum(1 for x in times if x < span)
                cells.append('%d / %.0f' % (k, k * dmg / span))
            print('%-26s %7.4f %7.4f %13s %13s %8s %8s %8s %13s %13s %13s' % (
                r['label'], m['hpr'], m.get('hpt', 0.0),
                ('%d / %.2fs' % (n, times[n - 1])) if n else 'never',
                ('%d / %.2fs' % (slow, times[slow - 1])) if slow else '-',
                '%.2fs' % vent if vent else ('%gs' % m['vent'] if m.get('vent') else '-'),
                '%.1fs' % cool_time(m, 1.0 if m['oh'] is None else m['oh']),
                ('%d rnds' % round(1.0 / r['age'])) if r.get('age') else '-', *cells))
    sc = scales()
    for diff in ('normal', 'legendary'):
        vs, ss = sc[diff]
        print('\nTIME TO KILL, %s (shots / seconds, burst from cold, direct hits)' % diff)
        print('%-26s' % 'weapon' + ''.join('%-17s' % e[0][:16] for e in enemies))
        stats = [(lbl,) + enemy(p, ch) for lbl, p, ch in enemies]
        for r in rows:
            line = '%-26s' % r['label']
            for _l, body, shield, bm, sm in stats:
                n, t = kill(r, body * vs, shield * ss, bm, sm)
                line += '%-17s' % ('-' if n is None else '%d / %.2fs' % (n, t))
            print(line)
    print('\nenemies: ' + '; '.join('%s %g/%g (%s, %s)' % (st[0], st[1], st[2], st[3], st[4])
                                    for st in stats))


if __name__ == '__main__':
    main()
