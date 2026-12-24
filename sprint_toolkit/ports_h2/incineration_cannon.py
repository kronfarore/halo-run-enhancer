r"""Incineration Cannon into Halo 2 (H2_PORT_PLAN.md wave C (Halo 4), #C9) -- a phase-0 STUB (2026-10-20):
reservations, yardstick candidates, the proposed donor and the AI source. The port session fills
the pipeline sections (ports_h2/__init__.py; ports_h2/saw.py is the complete example) and sets
'status' to 'in progress' at its start, 'done' at its end.
"""

PORT = {
    'order': 21,
    'wave': 'C9',
    'name': 'Incineration Cannon',
    'source': 'Halo 4',
    'status': 'in progress',
    'source_tag': 'objects\\weapons\\support_high\\storm_forerunner_incineration_launcher\\storm_forerunner_incineration_launcher',
    'reservations': {
        'message_prefix': 'ic2',
        'glyph': 0xE152,
        'weapon_dir': 'objects\\weapons\\support_high\\incineration_cannon',
        'effects_dir': 'effects\\objects\\weapons\\support_high\\incineration_cannon',
        'fp_graph': 'weapons\\support_high\\fp_incineration_cannon\\fp_incineration_cannon',
        'hud': 'ui\\hud\\incineration_cannon',
        'hud_bitmap_prefix': 'incineration_cannon_',
        'sound_dir': 'sound\\weapons\\incineration_cannon_port',
    },
    # PROPOSED (h2_phase0/h2_phase0_yardsticks.md): same block shape as the port (magazines,
    # barrels) -- the expensive byte edit is a block insert; fields are cheap
    'donor': {'weapon': 'objects\\weapons\\support_high\\rocket_launcher\\rocket_launcher', 'message_prefix': 'rl',
              'why': 'rocket-launcher type, 1.8x zoom already, latch-rocketlauncher -> latch, magazine 2 -> 1'},
    'yardstick': {
        'pick': 'Rocket Launcher',
        'reason': ("user, step 4a 2026-12-24 (reports/h2_incineration_cannon_4a.md, h2_ic_ttk_4a.py): the ROCKET ratio per "
                   "part, Halo 1's pick -- shell impact 200 x 150/200 = 150, burst 240 x 200/240 = 200 (350 a direct hit = "
                   "Halo 2's own rocket), radius 0.75 x 1.0/0.9 = 0.833, 2.0 x 2.0/2.5 = 1.6; a bomblet 150 on touch + 100, "
                   "0.678 -> 1.0; magazine 1 (4 / 8), recovery x1, reload x5.0 s / 116 fr = 3.88 s, speed x1 (final 20 / "
                   "20), autoaim range 45. THE CLUSTER (user): B, bouncing bomblets thrown by the burst effect, bursting "
                   "below a minimum speed or at 7 wu, at once on a unit; fallback A, burst on contact. The bomblet's touch "
                   "impact kept (Halo 4's rule). Not taken: the Fuel Rod ratio (560 a hit), Halo 4's own as Balanced"),
        'candidates': {
            'provisional': 'Rocket Launcher',
            'alternatives': ['Flak Cannon'],
            'direct': 'none',
            'peers': ['Rocket Launcher', 'Flak Cannon'],
            'why': "rocket-launcher type, 1 round, latch, 1.8x zoom (= H2 RL's exactly); cluster approximated (H1 pick)",
        },
    },
    'firing_profile': {'from_game': 'Halo 4', 'from_map': 'halo4\\maps\\m020.map', 'from_weapon': 'objects\\weapons\\support_high\\storm_forerunner_incineration_launcher\\storm_forerunner_incineration_launcher', 'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}
