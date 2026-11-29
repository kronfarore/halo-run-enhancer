r"""Plasma Launcher into Halo 2 (H2_PORT_PLAN.md wave B (Reach), #B6) -- a phase-0 STUB (2026-10-20):
reservations, yardstick candidates, the proposed donor and the AI source. The port session fills
the pipeline sections (ports_h2/__init__.py; ports_h2/saw.py is the complete example) and sets
'status' to 'in progress' at its start, 'done' at its end.
"""

PORT = {
    'order': 11,
    'wave': 'B6',
    'name': 'Plasma Launcher',
    'source': 'Halo Reach',
    'status': 'in progress',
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
    'firing_profile': {'from_game': 'Halo Reach', 'from_map': 'haloreach\\maps\\m10.map', 'from_weapon': 'objects\\weapons\\support_high\\plasma_launcher\\plasma_launcher', 'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}
