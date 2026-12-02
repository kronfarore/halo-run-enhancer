r"""Focus Rifle into Halo 2 (H2_PORT_PLAN.md wave B (Reach), #B7) -- a phase-0 STUB (2026-10-20):
reservations, yardstick candidates, the proposed donor and the AI source. The port session fills
the pipeline sections (ports_h2/__init__.py; ports_h2/saw.py is the complete example) and sets
'status' to 'in progress' at its start, 'done' at its end.
"""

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
        },
    },
    'firing_profile': {'from_game': 'Halo Reach', 'from_map': 'haloreach\\maps\\m10.map', 'from_weapon': 'objects\\weapons\\rifle\\focus_rifle\\focus_rifle', 'target': 'Halo 2 ai\\generic weapons properties + firing pattern properties (H2_PORT_PLAN 0.5)'},
    'test': {'level': '03a_oldmombasa', 'dervish_level': '04a_gasgiant'},
    'residency': {'levels': 'all', 'placements': False},
}
