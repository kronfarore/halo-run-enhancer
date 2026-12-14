r"""Boltshot into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C3) -- a phase-0 STUB (2026-10-20):
reservations, yardstick candidates, the proposed donor and the AI source. The port session fills
the pipeline sections (ports_h2/__init__.py; ports_h2/saw.py is the complete example) and sets
'status' to 'in progress' at its start, 'done' at its end.
"""

PORT = {
    'order': 15,
    'wave': 'C3',
    'name': 'Boltshot',
    'source': 'Halo 4',
    'status': 'in progress',
    'source_tag': 'objects\\weapons\\pistol\\storm_stasis_pistol\\storm_stasis_pistol',
    'reservations': {
        'message_prefix': 'bsh2',
        'glyph': 0xE14C,
        'weapon_dir': 'objects\\weapons\\pistol\\boltshot',
        'effects_dir': 'effects\\objects\\weapons\\pistol\\boltshot',
        'fp_graph': 'weapons\\pistol\\fp_boltshot\\fp_boltshot',
        'hud': 'ui\\hud\\boltshot',
        'hud_bitmap_prefix': 'boltshot_',
        'sound_dir': 'sound\\weapons\\boltshot_port',
    },
    # PROPOSED (h2_phase0/h2_phase0_yardsticks.md): same block shape as the port (magazines,
    # barrels) -- the expensive byte edit is a block insert; fields are cheap
    'donor': {'weapon': 'objects\\weapons\\pistol\\plasma_pistol\\plasma_pistol', 'message_prefix': 'pp',
              'why': 'latch-autofire 0.6 s + 2 barrels = the trigger; ADD a magazine element (10/40) -- the one block insert; clear dual wield. Alt: magnum (mp) + a 2nd barrel'},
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
    'firing_profile': {'from_game': 'Halo 4', 'from_map': 'halo4\\maps\\m020.map', 'from_weapon': 'objects\\weapons\\pistol\\storm_stasis_pistol\\storm_stasis_pistol', 'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}
