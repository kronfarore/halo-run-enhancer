# Species census: Halo 3: ODST

Read-only (`species_census.py`), from the patcher baselines. Plan: `INCURSION_ALL_GAMES.md` phase 0.

## Species x level

F fielded (actors on Normal) / P palette, unfielded / C in the cache only / . absent

| species | kit | h100 | l200 | l300 | sc100 | sc110 | sc120 | sc130 | sc140 | sc150 |
|---|---|---|---|---|---|---|---|---|---|---|
| autoturret | 0 | C | C | C | C | C | C | C | C | C |
| brute | 16 | F134 | F39 | F101 | F20 | F57 | F80 | F74 | F37 | F42 |
| bugger | 6 | P | F181 | F48 | P | P | P | F24 | P | . |
| civilians | 7 | P | F3 | P | P | P | P | F17 | F1 | . |
| cortana | 1 | . | . | . | . | . | . | . | . | . |
| dervish | 1 | . | . | . | . | . | . | . | . | . |
| elite | 4 | P | P | P | P | P | P | P | P | . |
| engineer | 4 | F25 | F2 | F2 | . | . | . | . | . | F33 |
| flood_infection | 1 | P | P | P | P | P | P | P | P | . |
| flood_pureforms | 1 | P | P | P | P | P | P | P | P | . |
| flood_ranged | 1 | P | P | P | P | P | P | P | P | . |
| flood_stalker | 1 | P | P | P | P | P | P | P | P | . |
| flood_tank | 1 | P | P | P | P | P | P | P | P | . |
| floodcarrier | 1 | P | P | P | P | P | P | P | P | . |
| floodcombat_base | 1 | C | C | C | C | C | C | C | C | . |
| floodcombat_brute | 3 | P | P | P | P | P | P | P | P | . |
| floodcombat_civilian | 1 | P | P | P | P | P | P | P | P | . |
| floodcombat_elite | 2 | P | P | P | P | P | P | P | P | . |
| floodcombat_human | 2 | P | P | P | P | P | P | P | P | . |
| grunt | 5 | F216 | F52 | F161 | F46 | F54 | F93 | F122 | F91 | F87 |
| hunter | 3 | F5 | P | F2 | F2 | P | P | F2 | P | . |
| jackal | 4 | F105 | F24 | F35 | F19 | F16 | F39 | F17 | F24 | F16 |
| marine | 20 | P | F8 | F6 | F5 | F32 | F27 | F17 | F3 | F33 |
| miranda | 1 | . | . | . | . | . | . | . | . | . |
| monitor | 2 | . | . | . | . | . | . | . | . | . |
| scarab | 0 | . | . | . | . | . | . | . | . | F1 |
| scarab_cheap | 0 | . | . | F1 | . | . | . | . | . | . |
| sentinel_aggressor | 3 | P | P | P | P | P | P | P | P | . |
| sentinel_constructor | 1 | . | . | . | . | . | . | . | . | . |
| truth | 1 | . | . | . | . | . | . | . | . | . |

## Kit characters no level fields (nor promotes into)

- **brute**: brute_phantom, brute_tracker
- **bugger**: bugger_captain
- **civilians**: civilain_police_sarge_survival, civilian_police_survival, worker, worker_wounded
- **cortana**: cortana
- **dervish**: dervish
- **elite**: elite, elite_major, elite_specops, elite_specops_commander
- **engineer**: engineer, engineer_slaveform_cin
- **flood_infection**: flood_infection
- **flood_pureforms**: flood_pureform
- **flood_ranged**: flood_pureform_ranged
- **flood_stalker**: flood_pureform_stalker
- **flood_tank**: flood_pureform_tank
- **floodcarrier**: flood_carrier
- **floodcombat_base**: floodcombat_base
- **floodcombat_brute**: floodcombat_brute, floodcombat_brute_heavy, floodcombat_brute_stealth
- **floodcombat_civilian**: flood_combat_civilian
- **floodcombat_elite**: floodcombat_elite, floodcombat_elite_shielded
- **floodcombat_human**: flood_combat_human, flood_combat_odst
- **grunt**: grunt_specops
- **hunter**: hunter_shielded
- **marine**: marine_female_odst, marine_johnson, marine_johnson_boss, marine_johnson_halo, marine_no_trade_weapon, marine_odst_sgt, marine_sgt_hero, naval_officer
- **miranda**: miranda
- **monitor**: monitor, monitor_combat
- **sentinel_aggressor**: sentinel_aggressor, sentinel_aggressor_captain, sentinel_aggressor_major
- **sentinel_constructor**: sentinel_constructor
- **truth**: truth

## h100

- map h100.map, 700.2 MB
- character palette: 58 entries
- allied with the player: human, player
- zone sets 25, designer zones 29, dz_enhancer index 27

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | grunt\ai\grunt | prophet | 194 |  | enemy/vehicle/bound | 25/25 | - | grunt_major |
| 1 | grunt\ai\grunt_heavy | prophet | 22 |  | enemy/vehicle | 25/25 | - |  |
| 2 | grunt\ai\grunt_major | prophet |  |  | - | 25/25 | - | grunt_ultra |
| 3 | grunt\ai\grunt_ultra | prophet |  |  | - | 25/25 | - |  |
| 4 | jackal\ai\jackal_sniper | prophet | 74 |  | enemy/bound | 25/25 | - |  |
| 5 | jackal\ai\jackal | prophet | 31 |  | enemy/bound | 25/25 | - | jackal_major |
| 6 | jackal\ai\jackal_major | prophet |  |  | - | 25/25 | - |  |
| 7 | bugger\ai\bugger_pupa | prophet |  |  | - | 25/25 | dz_bugger, dz_mp_globals |  |
| 8 | bugger\ai\bugger | prophet |  |  | - | 25/25 | dz_bugger, dz_mp_globals | bugger_major |
| 9 | bugger\ai\bugger_captain | prophet |  |  | - | 25/25 | dz_bugger, dz_mp_globals | bugger_captain_major |
| 10 | bugger\ai\bugger_major | prophet |  |  | - | 25/25 | dz_bugger, dz_mp_globals | bugger_ultra |
| 11 | brute\ai\brute_ultra | prophet |  |  | - | 25/25 | - |  |
| 12 | brute\ai\brute | prophet | 14 |  | enemy/vehicle/bound | 25/25 | - | brute_major |
| 13 | brute\ai\brute_bodyguard | prophet |  |  | - | 25/25 | - |  |
| 14 | brute\ai\brute_captain | prophet | 77 |  | enemy/bound | 25/25 | - | brute_captain_major |
| 15 | brute\ai\brute_captain_major | prophet |  |  | - | 25/25 | - | brute_captain_ultra |
| 16 | brute\ai\brute_captain_ultra | prophet |  |  | - | 25/25 | - |  |
| 17 | brute\ai\brute_chieftain_armor | prophet |  |  | - | 10/25 (not in set 0) | dz_brute_chieftain |  |
| 18 | brute\ai\brute_chieftain_weapon | prophet | 1 |  | enemy/bound | 25/25 | dz_brute_chieftain, dz_mp_globals |  |
| 19 | brute\ai\brute_jumppack | prophet | 7 |  | enemy/bound | 25/25 | dz_brute_jetpack, dz_mp_globals | brute_jumppack_major |
| 20 | brute\ai\brute_jumppack_major | prophet |  |  | - | 25/25 | dz_brute_jetpack, dz_mp_globals | brute_jumppack_ultra |
| 21 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 25/25 | dz_brute_jetpack, dz_mp_globals |  |
| 22 | brute\ai\brute_major | prophet |  |  | - | 25/25 | - | brute_ultra |
| 23 | brute\ai\brute_stalker | prophet | 35 |  | enemy | 25/25 | - |  |
| 24 | brute\ai\brute_tracker | prophet |  |  | - | 25/25 | - |  |
| 25 | engineer\ai\engineer_slaveform | covenant | 25 |  | enemy | 25/25 | - |  |
| 26 | engineer\ai\engineer_freeform | covenant |  |  | - | 0/25 (not in set 0) | - |  |
| 27 | hunter\ai\hunter_shielded | prophet |  |  | - | 10/25 (not in set 0) | dz_hunter |  |
| 28 | hunter\ai\hunter | prophet | 2 |  | enemy | 25/25 | dz_hunter, dz_mp_globals |  |
| 29 | hunter\ai\hunter_classic | prophet | 3 |  | enemy | 25/25 | dz_hunter, dz_mp_globals |  |
| 30 | bugger\ai\bugger_ultra | prophet |  |  | - | 25/25 | - |  |
| 31 | bugger\ai\bugger_captain_major | prophet |  |  | - | 25/25 | - |  |
| 32 | brute\ai\brute_phantom | prophet |  |  | - | 25/25 | dz_mp_globals |  |
| 33 | elite\ai\elite | covenant |  |  | - | 25/25 | dz_mp_globals | elite_major |
| 34 | elite\ai\elite_major | covenant |  |  | - | 25/25 | dz_mp_globals |  |
| 35 | elite\ai\elite_specops | covenant |  |  | - | 25/25 | dz_mp_globals |  |
| 36 | elite\ai\elite_specops_commander | covenant |  |  | - | 25/25 | dz_mp_globals |  |
| 37 | flood_infection\ai\flood_infection | - |  |  | - | 25/25 | dz_mp_globals |  |
| 38 | flood_pureforms\ai\flood_pureform | - |  |  | - | 25/25 | dz_mp_globals |  |
| 39 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 40 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 41 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 42 | floodcarrier\ai\flood_carrier | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 43 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 25/25 | dz_mp_globals | floodcombat_brute_heavy |
| 44 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 45 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 46 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 47 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 25/25 | dz_mp_globals | floodcombat_elite_shielded |
| 48 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 49 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 25/25 | dz_mp_globals |  |
| 50 | grunt\ai\grunt_specops | prophet |  |  | - | 25/25 | dz_mp_globals |  |
| 51 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 25/25 | dz_mp_globals | sentinel_aggressor_major |
| 52 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 25/25 | dz_mp_globals |  |
| 53 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 25/25 | dz_mp_globals |  |
| 54 | marine\ai\marine | human |  |  | - | 25/25 | dz_mp_globals |  |
| 55 | marine\ai\marine_female | human |  |  | - | 25/25 | dz_mp_globals |  |
| 56 | marine\ai\marine_sgt | human |  |  | - | 25/25 | dz_mp_globals |  |
| 57 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 25/25 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, civilian_police, civilian_police_sarge, engineer, floodcombat_base, sentinel_aggressor_major, autoturret

## l200

- map l200.map, 681.3 MB
- character palette: 61 entries
- allied with the player: player
- zone sets 12, designer zones 11, dz_enhancer index 9

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | bugger\ai\bugger | prophet | 52 |  | enemy | 12/12 | dz_bugger, dz_mp_globals | bugger_major |
| 1 | bugger\ai\bugger_captain | prophet |  |  | - | 12/12 | dz_bugger, dz_mp_globals | bugger_captain_major |
| 2 | bugger\ai\bugger_major | prophet | 48 |  | enemy | 12/12 | dz_bugger, dz_mp_globals | bugger_ultra |
| 3 | bugger\ai\bugger_pupa | prophet | 32 |  | enemy | 12/12 | dz_bugger, dz_mp_globals |  |
| 4 | - | - |  |  | - |  |  |  |
| 5 | brute\ai\brute | prophet | 12 |  | enemy/bound | 12/12 | - | brute_major |
| 6 | brute\ai\brute_captain | prophet | 19 |  | enemy/bound | 12/12 | - | brute_captain_major |
| 7 | brute\ai\brute_chieftain_armor | prophet | 1 |  | enemy/bound | 12/12 | - |  |
| 8 | brute\ai\brute_jumppack | prophet | 3 |  | enemy | 12/12 | - | brute_jumppack_major |
| 9 | brute\ai\brute_stalker | prophet | 3 |  | enemy | 12/12 | dz_stealth_brute, dz_mp_globals |  |
| 10 | grunt\ai\grunt | prophet | 43 |  | enemy/bound | 12/12 | dz_grunt, dz_mp_globals | grunt_major |
| 11 | jackal\ai\jackal | prophet | 24 |  | enemy/bound | 12/12 | dz_jackal, dz_mp_globals | jackal_major |
| 12 | jackal\ai\jackal_sniper | prophet |  |  | - | 12/12 | dz_jackal, dz_mp_globals |  |
| 13 | engineer\ai\engineer_freeform | covenant | 2 |  | enemy/boss | 4/12 (not in set 0) | dz_engineer |  |
| 14 | brute\ai\brute_chieftain_weapon | prophet | 1 |  | enemy | 12/12 | - |  |
| 15 | brute\ai\brute_captain_major | prophet |  |  | - | 12/12 | - | brute_captain_ultra |
| 16 | brute\ai\brute_captain_ultra | prophet |  |  | - | 12/12 | - |  |
| 17 | brute\ai\brute_major | prophet |  |  | - | 12/12 | - | brute_ultra |
| 18 | brute\ai\brute_ultra | prophet |  |  | - | 12/12 | - |  |
| 19 | grunt\ai\grunt_heavy | prophet | 9 |  | enemy/vehicle | 12/12 | dz_grunt, dz_mp_globals |  |
| 20 | grunt\ai\grunt_major | prophet |  |  | - | 12/12 | dz_grunt, dz_mp_globals | grunt_ultra |
| 21 | grunt\ai\grunt_specops | prophet |  |  | - | 12/12 | dz_grunt, dz_mp_globals |  |
| 22 | grunt\ai\grunt_ultra | prophet |  |  | - | 12/12 | dz_grunt, dz_mp_globals |  |
| 23 | hunter\ai\hunter_classic | prophet |  |  | - | 12/12 | dz_hunter, dz_mp_globals |  |
| 24 | jackal\ai\jackal_major | prophet |  |  | - | 12/12 | dz_jackal, dz_mp_globals |  |
| 25 | brute\ai\brute_jumppack_major | prophet |  |  | - | 12/12 | - | brute_jumppack_ultra |
| 26 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 12/12 | - |  |
| 27 | marine\ai\marine_odst_oni_op | human | 6 |  | ally/boss | 12/12 | - |  |
| 28 | brute\ai\brute_phantom | prophet |  |  | - | 12/12 | - |  |
| 29 | brute\ai\brute_bodyguard | prophet |  |  | - | 12/12 | - |  |
| 30 | bugger\ai\bugger_ultra | prophet | 48 |  | enemy | 12/12 | dz_bugger, dz_mp_globals |  |
| 31 | bugger\ai\bugger_captain_major | prophet | 1 |  | enemy | 12/12 | dz_bugger, dz_mp_globals |  |
| 32 | hunter\ai\hunter | prophet |  |  | - | 12/12 | dz_hunter, dz_mp_globals |  |
| 33 | marine\ai\marine_odst_buck_goo | human | 2 |  | ally/boss | 12/12 | - |  |
| 34 | civilians\civilian_police\ai\civilian_police_l200 | human | 3 |  | ally | 12/12 | - |  |
| 35 | engineer\ai\engineer_slaveform | covenant |  |  | - | 4/12 (not in set 0) | dz_engineer |  |
| 36 | brute\ai\brute_tracker | prophet |  |  | - | 12/12 | dz_mp_globals |  |
| 37 | elite\ai\elite | covenant |  |  | - | 12/12 | dz_mp_globals | elite_major |
| 38 | elite\ai\elite_major | covenant |  |  | - | 12/12 | dz_mp_globals |  |
| 39 | elite\ai\elite_specops | covenant |  |  | - | 12/12 | dz_mp_globals |  |
| 40 | elite\ai\elite_specops_commander | covenant |  |  | - | 12/12 | dz_mp_globals |  |
| 41 | flood_infection\ai\flood_infection | - |  |  | - | 12/12 | dz_mp_globals |  |
| 42 | flood_pureforms\ai\flood_pureform | - |  |  | - | 12/12 | dz_mp_globals |  |
| 43 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 44 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 45 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 46 | floodcarrier\ai\flood_carrier | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 47 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 12/12 | dz_mp_globals | floodcombat_brute_heavy |
| 48 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 49 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 50 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 51 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 12/12 | dz_mp_globals | floodcombat_elite_shielded |
| 52 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 53 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 12/12 | dz_mp_globals |  |
| 54 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 12/12 | dz_mp_globals | sentinel_aggressor_major |
| 55 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 12/12 | dz_mp_globals |  |
| 56 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 12/12 | dz_mp_globals |  |
| 57 | marine\ai\marine | human |  |  | - | 12/12 | dz_mp_globals |  |
| 58 | marine\ai\marine_female | human |  |  | - | 12/12 | dz_mp_globals |  |
| 59 | marine\ai\marine_sgt | human |  |  | - | 12/12 | dz_mp_globals |  |
| 60 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 12/12 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, civilian_police, civilian_police_sarge, engineer, floodcombat_base, marine_odst, marine_odst_buck, sentinel_aggressor_major, autoturret

## l300

- map l300.map, 605.3 MB
- character palette: 67 entries
- allied with the player: covenant, human, player
- zone sets 10, designer zones 12, dz_enhancer index 10

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | marine\ai\marine_odst | human | 4 |  | ally/vehicle | 10/10 | - |  |
| 1 | brute\ai\brute | prophet | 56 |  | enemy/vehicle/bound | 10/10 | - | brute_major |
| 2 | brute\ai\brute_jumppack | prophet | 14 |  | enemy/bound | 10/10 | - | brute_jumppack_major |
| 3 | brute\ai\brute_captain | prophet | 7 |  | enemy/bound | 10/10 | - | brute_captain_major |
| 4 | grunt\ai\grunt | prophet | 103 |  | enemy/vehicle/bound | 10/10 | - | grunt_major |
| 5 | jackal\ai\jackal | prophet | 26 |  | enemy/bound | 10/10 | - | jackal_major |
| 6 | jackal\ai\jackal_sniper | prophet | 9 |  | enemy/bound | 10/10 | - |  |
| 7 | marine\ai\marine | human |  |  | - | 10/10 | - |  |
| 8 | marine\ai\marine_odst_buck | human |  |  | - | 10/10 | - |  |
| 9 | marine\ai\marine_female_odst | human |  |  | - | 0/10 (not in set 0) | - |  |
| 10 | brute\ai\brute_chieftain_armor | prophet | 1 |  | enemy/bound | 10/10 | - |  |
| 11 | brute\ai\brute_bodyguard | prophet | 2 |  | enemy | 10/10 | - |  |
| 12 | brute\ai\brute_chieftain_weapon | prophet | 2 |  | enemy/bound | 10/10 | - |  |
| 13 | engineer\ai\engineer_freeform | covenant | 1 |  | ally/boss | 10/10 | - |  |
| 14 | brute\ai\brute_pilot_no_bomb | prophet | 16 |  | enemy/vehicle | 10/10 | - |  |
| 15 | grunt\ai\grunt_heavy | prophet | 58 |  | enemy/vehicle | 10/10 | - |  |
| 16 | hunter\ai\hunter | prophet | 2 |  | enemy/bound | 10/10 | highway_objects, dz5, dz_mp_globals |  |
| 17 | engineer\ai\engineer | covenant |  |  | - | 10/10 | - |  |
| 18 | engineer\ai\engineer_slaveform | covenant |  |  | - | 0/10 (not in set 0) | - |  |
| 19 | marine\ai\marine_odst_oni_op | human | 1 |  | ally/boss | 10/10 | - |  |
| 20 | objects\giants\scarab_cheap\ai\scarab_cheap | - | 1 |  | enemy/boss | 0/10 (not in set 0) | - |  |
| 21 | engineer\ai\engineer_freeform | covenant | 1 |  | ally/boss | 10/10 | - |  |
| 22 | grunt\ai\grunt_ultra | prophet |  |  | - | 10/10 | - |  |
| 23 | grunt\ai\grunt_major | prophet |  |  | - | 10/10 | - | grunt_ultra |
| 24 | jackal\ai\jackal_major | prophet |  |  | - | 10/10 | - |  |
| 25 | brute\ai\brute_bodyguard | prophet | 2 |  | enemy | 10/10 | - |  |
| 26 | brute\ai\brute_captain_major | prophet |  |  | - | 10/10 | - | brute_captain_ultra |
| 27 | brute\ai\brute_captain_ultra | prophet | 1 |  | enemy/bound | 10/10 | - |  |
| 28 | brute\ai\brute_jumppack_major | prophet |  |  | - | 10/10 | - | brute_jumppack_ultra |
| 29 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 10/10 | - |  |
| 30 | brute\ai\brute_ultra | prophet |  |  | - | 10/10 | - |  |
| 31 | bugger\ai\bugger_pupa | prophet |  |  | - | 10/10 | highway_objects, dz6, dz_mp_globals |  |
| 32 | bugger\ai\bugger | prophet | 16 |  | enemy | 10/10 | highway_objects, dz6, dz_mp_globals | bugger_major |
| 33 | bugger\ai\bugger_captain | prophet |  |  | - | 10/10 | highway_objects, dz6, dz_mp_globals | bugger_captain_major |
| 34 | bugger\ai\bugger_major | prophet | 16 |  | enemy | 10/10 | highway_objects, dz6, dz_mp_globals | bugger_ultra |
| 35 | brute\ai\brute_major | prophet |  |  | - | 10/10 | - | brute_ultra |
| 36 | hunter\ai\hunter_classic | prophet |  |  | - | 10/10 | highway_objects, dz5, dz_mp_globals |  |
| 37 | bugger\ai\bugger_ultra | prophet | 16 |  | enemy | 10/10 | dz6, dz_mp_globals |  |
| 38 | bugger\ai\bugger_captain_major | prophet |  |  | - | 10/10 | highway_objects, dz6, dz_mp_globals |  |
| 39 | brute\ai\brute_stalker | prophet |  |  | - | 10/10 | - |  |
| 40 | marine\ai\marine_odst_buck_goo | human | 1 |  | ally/boss | 10/10 | - |  |
| 41 | brute\ai\brute_phantom | prophet |  |  | - | 10/10 | dz_mp_globals |  |
| 42 | brute\ai\brute_tracker | prophet |  |  | - | 10/10 | dz_mp_globals |  |
| 43 | elite\ai\elite | covenant |  |  | - | 10/10 | dz_mp_globals | elite_major |
| 44 | elite\ai\elite_major | covenant |  |  | - | 10/10 | dz_mp_globals |  |
| 45 | elite\ai\elite_specops | covenant |  |  | - | 10/10 | dz_mp_globals |  |
| 46 | elite\ai\elite_specops_commander | covenant |  |  | - | 10/10 | dz_mp_globals |  |
| 47 | flood_infection\ai\flood_infection | - |  |  | - | 10/10 | dz_mp_globals |  |
| 48 | flood_pureforms\ai\flood_pureform | - |  |  | - | 10/10 | dz_mp_globals |  |
| 49 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 50 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 51 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 52 | floodcarrier\ai\flood_carrier | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 53 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 10/10 | dz_mp_globals | floodcombat_brute_heavy |
| 54 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 55 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 56 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 57 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 10/10 | dz_mp_globals | floodcombat_elite_shielded |
| 58 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 59 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 10/10 | dz_mp_globals |  |
| 60 | grunt\ai\grunt_specops | prophet |  |  | - | 10/10 | dz_mp_globals |  |
| 61 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 10/10 | dz_mp_globals | sentinel_aggressor_major |
| 62 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 10/10 | dz_mp_globals |  |
| 63 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 10/10 | dz_mp_globals |  |
| 64 | marine\ai\marine_female | human |  |  | - | 10/10 | dz_mp_globals |  |
| 65 | marine\ai\marine_sgt | human |  |  | - | 10/10 | dz_mp_globals |  |
| 66 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 10/10 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, civilian_police, civilian_police_sarge, floodcombat_base, sentinel_aggressor_major, autoturret

## sc100

- map sc100.map, 499.5 MB
- character palette: 60 entries
- allied with the player: human, player
- zone sets 5, designer zones 2, dz_enhancer index 0

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | grunt\ai\grunt | prophet | 37 |  | enemy/bound | 5/5 | - | grunt_major |
| 1 | brute\ai\brute | prophet | 6 |  | enemy | 5/5 | - | brute_major |
| 2 | brute\ai\brute_captain | prophet | 7 |  | enemy/bound | 5/5 | - | brute_captain_major |
| 3 | brute\ai\brute_bodyguard | prophet |  |  | - | 5/5 | - |  |
| 4 | brute\ai\brute_chieftain_armor | prophet |  |  | - | 5/5 | - |  |
| 5 | brute\ai\brute_chieftain_weapon | prophet |  |  | - | 5/5 | - |  |
| 6 | jackal\ai\jackal | prophet | 9 |  | enemy | 5/5 | - | jackal_major |
| 7 | jackal\ai\jackal_sniper | prophet | 10 |  | enemy | 5/5 | - |  |
| 8 | marine\ai\marine | human | 2 |  | ally | 5/5 | - |  |
| 9 | marine\ai\marine_odst | human |  |  | - | 0/5 (not in set 0) | - |  |
| 10 | grunt\ai\grunt_heavy | prophet | 9 |  | enemy/vehicle | 5/5 | - |  |
| 11 | marine\ai\marine_wounded | human | 2 |  | ally | 5/5 | - |  |
| 12 | hunter\ai\hunter_classic | prophet | 1 |  | enemy | 5/5 | - |  |
| 13 | marine\ai\marine_female | human | 1 |  | ally | 5/5 | - |  |
| 14 | brute\ai\brute_ultra | prophet |  |  | - | 5/5 | - |  |
| 15 | brute\ai\brute_bodyguard | prophet |  |  | - | 5/5 | - |  |
| 16 | brute\ai\brute_captain | prophet | 7 |  | enemy/bound | 5/5 | - | brute_captain_major |
| 17 | brute\ai\brute_captain_major | prophet |  |  | - | 5/5 | - | brute_captain_ultra |
| 18 | brute\ai\brute_captain_ultra | prophet |  |  | - | 5/5 | - |  |
| 19 | brute\ai\brute_jumppack | prophet |  |  | - | 5/5 | - | brute_jumppack_major |
| 20 | brute\ai\brute_jumppack_major | prophet |  |  | - | 5/5 | - | brute_jumppack_ultra |
| 21 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 5/5 | - |  |
| 22 | brute\ai\brute_major | prophet |  |  | - | 5/5 | - | brute_ultra |
| 23 | grunt\ai\grunt_ultra | prophet |  |  | - | 5/5 | - |  |
| 24 | grunt\ai\grunt_major | prophet |  |  | - | 5/5 | - | grunt_ultra |
| 25 | hunter\ai\hunter | prophet | 1 |  | enemy | 5/5 | - |  |
| 26 | jackal\ai\jackal_major | prophet |  |  | - | 5/5 | - |  |
| 27 | bugger\ai\bugger_pupa | prophet |  |  | - | 5/5 | - |  |
| 28 | bugger\ai\bugger | prophet |  |  | - | 5/5 | - | bugger_major |
| 29 | bugger\ai\bugger_captain | prophet |  |  | - | 5/5 | - | bugger_captain_major |
| 30 | bugger\ai\bugger_major | prophet |  |  | - | 5/5 | - | bugger_ultra |
| 31 | bugger\ai\bugger_ultra | prophet |  |  | - | 5/5 | - |  |
| 32 | bugger\ai\bugger_captain_major | prophet |  |  | - | 5/5 | - |  |
| 33 | brute\ai\brute_pilot_no_bomb | prophet |  |  | - | 5/5 | - |  |
| 34 | brute\ai\brute_stalker | prophet |  |  | - | 5/5 | - |  |
| 35 | brute\ai\brute_phantom | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 36 | brute\ai\brute_tracker | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 37 | elite\ai\elite | covenant |  |  | - | 5/5 | dz_mp_globals | elite_major |
| 38 | elite\ai\elite_major | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 39 | elite\ai\elite_specops | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 40 | elite\ai\elite_specops_commander | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 41 | flood_infection\ai\flood_infection | - |  |  | - | 5/5 | dz_mp_globals |  |
| 42 | flood_pureforms\ai\flood_pureform | - |  |  | - | 5/5 | dz_mp_globals |  |
| 43 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 44 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 45 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 46 | floodcarrier\ai\flood_carrier | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 47 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 5/5 | dz_mp_globals | floodcombat_brute_heavy |
| 48 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 49 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 50 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 51 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 5/5 | dz_mp_globals | floodcombat_elite_shielded |
| 52 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 53 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 54 | grunt\ai\grunt_specops | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 55 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 5/5 | dz_mp_globals | sentinel_aggressor_major |
| 56 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 5/5 | dz_mp_globals |  |
| 57 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 5/5 | dz_mp_globals |  |
| 58 | marine\ai\marine_sgt | human |  |  | - | 5/5 | dz_mp_globals |  |
| 59 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 5/5 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, civilian_police, civilian_police_sarge, floodcombat_base, sentinel_aggressor_major, autoturret

## sc110

- map sc110.map, 526.7 MB
- character palette: 57 entries
- allied with the player: human, player
- zone sets 8, designer zones 3, dz_enhancer index 1

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | marine\ai\marine | human | 22 |  | ally/vehicle | 8/8 | - |  |
| 1 | marine\ai\marine_female | human | 10 |  | ally | 8/8 | - |  |
| 2 | jackal\ai\jackal_sniper | prophet | 1 |  | enemy | 8/8 | - |  |
| 3 | jackal\ai\jackal | prophet | 15 |  | enemy/bound | 8/8 | - | jackal_major |
| 4 | grunt\ai\grunt | prophet | 53 |  | enemy/vehicle/bound | 8/8 | - | grunt_major |
| 5 | brute\ai\brute | prophet | 41 |  | enemy/vehicle | 8/8 | - | brute_major |
| 6 | brute\ai\brute_captain | prophet | 10 |  | enemy/bound | 8/8 | - | brute_captain_major |
| 7 | brute\ai\brute_chieftain_armor | prophet |  |  | - | 8/8 | - |  |
| 8 | brute\ai\brute_jumppack | prophet |  |  | - | 8/8 | - | brute_jumppack_major |
| 9 | brute\ai\brute_pilot_no_bomb | prophet | 5 |  | enemy/vehicle | 8/8 | - |  |
| 10 | marine\ai\marine_wounded | human |  |  | - | 0/8 (not in set 0) | - |  |
| 11 | brute\ai\brute_ultra | prophet |  |  | - | 8/8 | - |  |
| 12 | brute\ai\brute_bodyguard | prophet |  |  | - | 8/8 | - |  |
| 13 | brute\ai\brute_captain_major | prophet |  |  | - | 8/8 | - | brute_captain_ultra |
| 14 | brute\ai\brute_captain_ultra | prophet |  |  | - | 8/8 | - |  |
| 15 | brute\ai\brute_chieftain_weapon | prophet | 1 |  | enemy | 8/8 | - |  |
| 16 | brute\ai\brute_jumppack_major | prophet |  |  | - | 8/8 | - | brute_jumppack_ultra |
| 17 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 8/8 | - |  |
| 18 | brute\ai\brute_major | prophet |  |  | - | 8/8 | - | brute_ultra |
| 19 | brute\ai\brute_stalker | prophet |  |  | - | 8/8 | - |  |
| 20 | bugger\ai\bugger_ultra | prophet |  |  | - | 8/8 | - |  |
| 21 | bugger\ai\bugger | prophet |  |  | - | 8/8 | - | bugger_major |
| 22 | bugger\ai\bugger_captain | prophet |  |  | - | 8/8 | - | bugger_captain_major |
| 23 | bugger\ai\bugger_captain_major | prophet |  |  | - | 8/8 | - |  |
| 24 | bugger\ai\bugger_major | prophet |  |  | - | 8/8 | - | bugger_ultra |
| 25 | bugger\ai\bugger_pupa | prophet |  |  | - | 8/8 | - |  |
| 26 | grunt\ai\grunt_heavy | prophet | 1 |  | enemy | 8/8 | - |  |
| 27 | grunt\ai\grunt_major | prophet |  |  | - | 8/8 | - | grunt_ultra |
| 28 | grunt\ai\grunt_ultra | prophet |  |  | - | 8/8 | - |  |
| 29 | hunter\ai\hunter_classic | prophet |  |  | - | 8/8 | - |  |
| 30 | hunter\ai\hunter | prophet |  |  | - | 8/8 | - |  |
| 31 | jackal\ai\jackal_major | prophet |  |  | - | 8/8 | - |  |
| 32 | brute\ai\brute_phantom | prophet |  |  | - | 8/8 | dz_mp_globals |  |
| 33 | brute\ai\brute_tracker | prophet |  |  | - | 8/8 | dz_mp_globals |  |
| 34 | elite\ai\elite | covenant |  |  | - | 8/8 | dz_mp_globals | elite_major |
| 35 | elite\ai\elite_major | covenant |  |  | - | 8/8 | dz_mp_globals |  |
| 36 | elite\ai\elite_specops | covenant |  |  | - | 8/8 | dz_mp_globals |  |
| 37 | elite\ai\elite_specops_commander | covenant |  |  | - | 8/8 | dz_mp_globals |  |
| 38 | flood_infection\ai\flood_infection | - |  |  | - | 8/8 | dz_mp_globals |  |
| 39 | flood_pureforms\ai\flood_pureform | - |  |  | - | 8/8 | dz_mp_globals |  |
| 40 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 41 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 42 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 43 | floodcarrier\ai\flood_carrier | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 44 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 8/8 | dz_mp_globals | floodcombat_brute_heavy |
| 45 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 46 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 47 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 48 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 8/8 | dz_mp_globals | floodcombat_elite_shielded |
| 49 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 50 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 8/8 | dz_mp_globals |  |
| 51 | grunt\ai\grunt_specops | prophet |  |  | - | 8/8 | dz_mp_globals |  |
| 52 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 8/8 | dz_mp_globals | sentinel_aggressor_major |
| 53 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 8/8 | dz_mp_globals |  |
| 54 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 8/8 | dz_mp_globals |  |
| 55 | marine\ai\marine_sgt | human |  |  | - | 8/8 | dz_mp_globals |  |
| 56 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 8/8 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, civilian_police, civilian_police_sarge, floodcombat_base, sentinel_aggressor_major, autoturret

## sc120

- map sc120.map, 474.5 MB
- character palette: 57 entries
- allied with the player: human, player
- zone sets 5, designer zones 3, dz_enhancer index 1

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | brute\ai\brute | prophet | 32 |  | enemy/vehicle/bound | 5/5 | - | brute_major |
| 1 | brute\ai\brute_captain | prophet | 24 |  | enemy/vehicle/bound | 5/5 | - | brute_captain_major |
| 2 | grunt\ai\grunt | prophet | 93 |  | enemy/vehicle/bound | 5/5 | - | grunt_major |
| 3 | hunter\ai\hunter_classic | prophet |  |  | - | 5/5 | - |  |
| 4 | jackal\ai\jackal | prophet | 32 |  | enemy/bound | 5/5 | - | jackal_major |
| 5 | jackal\ai\jackal_sniper | prophet | 7 |  | enemy/bound | 5/5 | - |  |
| 6 | marine\ai\marine | human | 17 |  | ally/vehicle | 5/5 | - |  |
| 7 | marine\ai\marine_female | human | 8 |  | ally/vehicle | 5/5 | - |  |
| 8 | marine\ai\marine_sgt | human | 1 |  | ally | 5/5 | - |  |
| 9 | marine\ai\marine_odst_dutch | human | 1 |  | ally/boss | 5/5 | - |  |
| 10 | brute\ai\brute_captain | prophet | 24 |  | enemy/vehicle/bound | 5/5 | - | brute_captain_major |
| 11 | brute\ai\brute_captain_major | prophet |  |  | - | 5/5 | - | brute_captain_ultra |
| 12 | brute\ai\brute_captain_ultra | prophet |  |  | - | 5/5 | - |  |
| 13 | brute\ai\brute_chieftain_armor | prophet |  |  | - | 5/5 | - |  |
| 14 | brute\ai\brute_chieftain_weapon | prophet |  |  | - | 5/5 | - |  |
| 15 | brute\ai\brute_jumppack | prophet |  |  | - | 5/5 | - | brute_jumppack_major |
| 16 | brute\ai\brute_jumppack_major | prophet |  |  | - | 5/5 | - | brute_jumppack_ultra |
| 17 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 5/5 | - |  |
| 18 | brute\ai\brute_major | prophet |  |  | - | 5/5 | - | brute_ultra |
| 19 | brute\ai\brute_stalker | prophet |  |  | - | 5/5 | - |  |
| 20 | brute\ai\brute_ultra | prophet |  |  | - | 5/5 | - |  |
| 21 | bugger\ai\bugger | prophet |  |  | - | 5/5 | - | bugger_major |
| 22 | bugger\ai\bugger_captain | prophet |  |  | - | 5/5 | - | bugger_captain_major |
| 23 | bugger\ai\bugger_captain_major | prophet |  |  | - | 5/5 | - |  |
| 24 | bugger\ai\bugger_major | prophet |  |  | - | 5/5 | - | bugger_ultra |
| 25 | bugger\ai\bugger_pupa | prophet |  |  | - | 5/5 | - |  |
| 26 | bugger\ai\bugger_ultra | prophet |  |  | - | 5/5 | - |  |
| 27 | grunt\ai\grunt_heavy | prophet |  |  | - | 5/5 | - |  |
| 28 | grunt\ai\grunt_major | prophet |  |  | - | 5/5 | - | grunt_ultra |
| 29 | grunt\ai\grunt_specops | prophet |  |  | - | 5/5 | - |  |
| 30 | grunt\ai\grunt_ultra | prophet |  |  | - | 5/5 | - |  |
| 31 | hunter\ai\hunter | prophet |  |  | - | 5/5 | - |  |
| 32 | jackal\ai\jackal_major | prophet |  |  | - | 5/5 | - |  |
| 33 | brute\ai\brute_bodyguard | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 34 | brute\ai\brute_phantom | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 35 | brute\ai\brute_tracker | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 36 | elite\ai\elite | covenant |  |  | - | 5/5 | dz_mp_globals | elite_major |
| 37 | elite\ai\elite_major | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 38 | elite\ai\elite_specops | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 39 | elite\ai\elite_specops_commander | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 40 | flood_infection\ai\flood_infection | - |  |  | - | 5/5 | dz_mp_globals |  |
| 41 | flood_pureforms\ai\flood_pureform | - |  |  | - | 5/5 | dz_mp_globals |  |
| 42 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 43 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 44 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 45 | floodcarrier\ai\flood_carrier | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 46 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 5/5 | dz_mp_globals | floodcombat_brute_heavy |
| 47 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 48 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 49 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 50 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 5/5 | dz_mp_globals | floodcombat_elite_shielded |
| 51 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 52 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 53 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 5/5 | dz_mp_globals | sentinel_aggressor_major |
| 54 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 5/5 | dz_mp_globals |  |
| 55 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 5/5 | dz_mp_globals |  |
| 56 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 5/5 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, civilian_police, civilian_police_sarge, floodcombat_base, sentinel_aggressor_major, autoturret

## sc130

- map sc130.map, 492.6 MB
- character palette: 59 entries
- allied with the player: human, player
- zone sets 7, designer zones 5, dz_enhancer index 3

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | brute\ai\brute_captain | prophet | 33 |  | enemy/bound | 7/7 | cov_characters, dz_mp_globals | brute_captain_major |
| 1 | brute\ai\brute | prophet | 35 |  | enemy/vehicle/bound | 7/7 | cov_characters, dz_mp_globals | brute_major |
| 2 | grunt\ai\grunt | prophet | 122 |  | enemy/vehicle/bound | 7/7 | cov_characters, dz_mp_globals | grunt_major |
| 3 | jackal\ai\jackal | prophet | 17 |  | enemy/bound | 7/7 | cov_characters, dz_mp_globals | jackal_major |
| 4 | jackal\ai\jackal_sniper | prophet |  |  | - | 7/7 | cov_characters, dz_mp_globals |  |
| 5 | bugger\ai\bugger | prophet | 12 |  | enemy | 7/7 | cov_characters, dz_mp_globals | bugger_major |
| 6 | marine\ai\marine | human | 10 |  | ally | 7/7 | - |  |
| 7 | hunter\ai\hunter_classic | prophet | 2 |  | enemy/bound | 7/7 | cov_characters, dz_mp_globals |  |
| 8 | brute\ai\brute_jumppack | prophet | 4 |  | enemy | 7/7 | cov_characters, dz_mp_globals | brute_jumppack_major |
| 9 | brute\ai\brute_chieftain_armor | prophet | 2 |  | enemy/bound | 6/7 | cov_characters |  |
| 10 | marine\ai\marine_odst_mickey | human | 3 |  | ally/boss | 7/7 | - |  |
| 11 | marine\ai\marine_sgt | human |  |  | - | 7/7 | - |  |
| 12 | marine\ai\marine_female | human | 4 |  | ally | 7/7 | - |  |
| 13 | marine\ai\marine_sgt_hero | human |  |  | - | 0/7 (not in set 0) | - |  |
| 14 | brute\ai\brute_captain_ultra | prophet |  |  | - | 7/7 | - |  |
| 15 | brute\ai\brute_captain_major | prophet |  |  | - | 7/7 | - | brute_captain_ultra |
| 16 | brute\ai\brute_ultra | prophet |  |  | - | 7/7 | - |  |
| 17 | brute\ai\brute_major | prophet |  |  | - | 7/7 | - | brute_ultra |
| 18 | grunt\ai\grunt_ultra | prophet |  |  | - | 7/7 | - |  |
| 19 | grunt\ai\grunt_major | prophet |  |  | - | 7/7 | - | grunt_ultra |
| 20 | jackal\ai\jackal_major | prophet |  |  | - | 7/7 | - |  |
| 21 | bugger\ai\bugger_captain | prophet |  |  | - | 7/7 | - | bugger_captain_major |
| 22 | bugger\ai\bugger_major | prophet |  |  | - | 7/7 | - | bugger_ultra |
| 23 | bugger\ai\bugger_pupa | prophet | 12 |  | enemy | 7/7 | - |  |
| 24 | brute\ai\brute_chieftain_weapon | prophet |  |  | - | 7/7 | - |  |
| 25 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 7/7 | - |  |
| 26 | brute\ai\brute_jumppack_major | prophet |  |  | - | 7/7 | - | brute_jumppack_ultra |
| 27 | grunt\ai\grunt_heavy | prophet |  |  | - | 7/7 | - |  |
| 28 | brute\ai\brute_bodyguard | prophet |  |  | - | 7/7 | - |  |
| 29 | brute\ai\brute_stalker | prophet |  |  | - | 7/7 | - |  |
| 30 | bugger\ai\bugger_ultra | prophet |  |  | - | 7/7 | - |  |
| 31 | bugger\ai\bugger_captain_major | prophet |  |  | - | 7/7 | - |  |
| 32 | civilians\civilian_police\ai\civilian_police | human | 16 |  | ally/vehicle | 7/7 | - |  |
| 33 | hunter\ai\hunter | prophet |  |  | - | 7/7 | - |  |
| 34 | civilians\civilian_police\ai\civilian_police_sarge | human | 1 |  | ally | 7/7 | - |  |
| 35 | brute\ai\brute_phantom | prophet |  |  | - | 7/7 | dz_mp_globals |  |
| 36 | brute\ai\brute_tracker | prophet |  |  | - | 7/7 | dz_mp_globals |  |
| 37 | elite\ai\elite | covenant |  |  | - | 7/7 | dz_mp_globals | elite_major |
| 38 | elite\ai\elite_major | covenant |  |  | - | 7/7 | dz_mp_globals |  |
| 39 | elite\ai\elite_specops | covenant |  |  | - | 7/7 | dz_mp_globals |  |
| 40 | elite\ai\elite_specops_commander | covenant |  |  | - | 7/7 | dz_mp_globals |  |
| 41 | flood_infection\ai\flood_infection | - |  |  | - | 7/7 | dz_mp_globals |  |
| 42 | flood_pureforms\ai\flood_pureform | - |  |  | - | 7/7 | dz_mp_globals |  |
| 43 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 44 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 45 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 46 | floodcarrier\ai\flood_carrier | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 47 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 7/7 | dz_mp_globals | floodcombat_brute_heavy |
| 48 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 49 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 50 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 51 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 7/7 | dz_mp_globals | floodcombat_elite_shielded |
| 52 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 53 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 7/7 | dz_mp_globals |  |
| 54 | grunt\ai\grunt_specops | prophet |  |  | - | 7/7 | dz_mp_globals |  |
| 55 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 7/7 | dz_mp_globals | sentinel_aggressor_major |
| 56 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 7/7 | dz_mp_globals |  |
| 57 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 7/7 | dz_mp_globals |  |
| 58 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 7/7 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, floodcombat_base, sentinel_aggressor_major, autoturret

## sc140

- map sc140.map, 471.0 MB
- character palette: 62 entries
- allied with the player: human, player
- zone sets 5, designer zones 2, dz_enhancer index 0

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | brute\ai\brute | prophet | 2 |  | enemy | 5/5 | - | brute_major |
| 1 | brute\ai\brute_jumppack | prophet | 14 |  | enemy/bound | 5/5 | - | brute_jumppack_major |
| 2 | brute\ai\brute_chieftain_armor | prophet |  |  | - | 5/5 | - |  |
| 3 | jackal\ai\jackal | prophet | 12 |  | enemy/bound | 5/5 | - | jackal_major |
| 4 | jackal\ai\jackal_sniper | prophet | 10 |  | enemy | 5/5 | - |  |
| 5 | marine\ai\marine | human |  |  | - | 5/5 | - |  |
| 6 | marine\ai\marine_odst | human |  |  | - | 0/5 (not in set 0) | - |  |
| 7 | grunt\ai\grunt | prophet | 46 |  | enemy/bound | 5/5 | - | grunt_major |
| 8 | brute\ai\brute_chieftain_weapon | prophet | 1 |  | enemy | 5/5 | - |  |
| 9 | brute\ai\brute_pilot_no_bomb | prophet | 8 |  | enemy/vehicle | 5/5 | - |  |
| 10 | hunter\ai\hunter_classic | prophet |  |  | - | 5/5 | - |  |
| 11 | brute\ai\brute_captain | prophet | 10 |  | enemy/bound | 5/5 | - | brute_captain_major |
| 12 | marine\ai\marine_odst_buck | human | 1 |  | ally/boss | 5/5 | - |  |
| 13 | grunt\ai\grunt_heavy | prophet | 45 |  | enemy/vehicle | 5/5 | - |  |
| 14 | jackal\ai\jackal_sniper_far | prophet | 2 |  | enemy | 5/5 | - |  |
| 15 | marine\ai\marine_odst_mickey | human | 1 |  | ally/boss | 5/5 | - |  |
| 16 | marine\ai\marine_odst_dutch | human | 1 |  | ally/boss | 5/5 | - |  |
| 17 | bugger\ai\bugger | prophet |  |  | - | 5/5 | - | bugger_major |
| 18 | bugger\ai\bugger_pupa | prophet |  |  | - | 5/5 | - |  |
| 19 | brute\ai\brute_bodyguard | prophet | 2 |  | enemy | 5/5 | - |  |
| 20 | brute\ai\brute_ultra | prophet |  |  | - | 5/5 | - |  |
| 21 | brute\ai\brute_major | prophet |  |  | - | 5/5 | - | brute_ultra |
| 22 | brute\ai\brute_captain_major | prophet |  |  | - | 5/5 | - | brute_captain_ultra |
| 23 | brute\ai\brute_captain_ultra | prophet |  |  | - | 5/5 | - |  |
| 24 | brute\ai\brute_jumppack_major | prophet |  |  | - | 5/5 | - | brute_jumppack_ultra |
| 25 | brute\ai\brute_jumppack_ultra | prophet |  |  | - | 5/5 | - |  |
| 26 | grunt\ai\grunt_ultra | prophet |  |  | - | 5/5 | - |  |
| 27 | grunt\ai\grunt_major | prophet |  |  | - | 5/5 | - | grunt_ultra |
| 28 | bugger\ai\bugger_captain | prophet |  |  | - | 5/5 | - | bugger_captain_major |
| 29 | bugger\ai\bugger_major | prophet |  |  | - | 5/5 | - | bugger_ultra |
| 30 | jackal\ai\jackal_major | prophet |  |  | - | 5/5 | - |  |
| 31 | bugger\ai\bugger_ultra | prophet |  |  | - | 5/5 | - |  |
| 32 | bugger\ai\bugger_captain_major | prophet |  |  | - | 5/5 | - |  |
| 33 | hunter\ai\hunter | prophet |  |  | - | 5/5 | - |  |
| 34 | brute\ai\brute_stalker | prophet |  |  | - | 5/5 | - |  |
| 35 | civilians\civilian_police\ai\civilian_police | human | 1 |  | ally/vehicle | 5/5 | - |  |
| 36 | brute\ai\brute_phantom | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 37 | brute\ai\brute_tracker | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 38 | elite\ai\elite | covenant |  |  | - | 5/5 | dz_mp_globals | elite_major |
| 39 | elite\ai\elite_major | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 40 | elite\ai\elite_specops | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 41 | elite\ai\elite_specops_commander | covenant |  |  | - | 5/5 | dz_mp_globals |  |
| 42 | flood_infection\ai\flood_infection | - |  |  | - | 5/5 | dz_mp_globals |  |
| 43 | flood_pureforms\ai\flood_pureform | - |  |  | - | 5/5 | dz_mp_globals |  |
| 44 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 45 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 46 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 47 | floodcarrier\ai\flood_carrier | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 48 | floodcombat_brute\ai\floodcombat_brute | flood |  |  | - | 5/5 | dz_mp_globals | floodcombat_brute_heavy |
| 49 | floodcombat_brute\ai\floodcombat_brute_heavy | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 50 | floodcombat_brute\ai\floodcombat_brute_stealth | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 51 | floodcombat_civilian\ai\flood_combat_civilian | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 52 | floodcombat_elite\ai\floodcombat_elite | flood |  |  | - | 5/5 | dz_mp_globals | floodcombat_elite_shielded |
| 53 | floodcombat_elite\ai\floodcombat_elite_shielded | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 54 | floodcombat_human\ai\flood_combat_human | flood |  |  | - | 5/5 | dz_mp_globals |  |
| 55 | grunt\ai\grunt_specops | prophet |  |  | - | 5/5 | dz_mp_globals |  |
| 56 | sentinel_aggressor\ai\sentinel_aggressor | sentinel |  |  | - | 5/5 | dz_mp_globals | sentinel_aggressor_major |
| 57 | civilians\civilian_police\ai\civilian_police_survival | human |  |  | - | 5/5 | dz_mp_globals |  |
| 58 | civilians\civilian_police\ai\civilain_police_sarge_survival | human |  |  | - | 5/5 | dz_mp_globals |  |
| 59 | marine\ai\marine_female | human |  |  | - | 5/5 | dz_mp_globals |  |
| 60 | marine\ai\marine_sgt | human |  |  | - | 5/5 | dz_mp_globals |  |
| 61 | floodcombat_human\ai\flood_combat_odst | flood |  |  | - | 5/5 | dz_mp_globals |  |

In the cache, not in the palette: generic, generic_turret, civilian_police_sarge, floodcombat_base, sentinel_aggressor_major, autoturret

## sc150

- map sc150.map, 415.9 MB
- character palette: 19 entries
- allied with the player: human, player, sentinel
- zone sets 7, designer zones 6, dz_enhancer index 5

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | brute\ai\brute | prophet | 22 |  | enemy/vehicle | 7/7 | - | brute_major |
| 1 | brute\ai\brute_chieftain_armor | prophet | 1 |  | enemy | 7/7 | - |  |
| 2 | brute\ai\brute_captain | prophet | 14 |  | enemy/bound | 7/7 | - | brute_captain_major |
| 3 | grunt\ai\grunt | prophet | 63 |  | enemy/bound | 4/7 (not in set 0) | dz_grunt | grunt_major |
| 4 | marine\ai\marine_pilot | human | 1 |  | ally | 7/7 | - |  |
| 5 | marine\ai\marine_odst_buck | human |  |  | - | 0/7 (not in set 0) | - |  |
| 6 | brute\ai\brute_pilot_no_bomb | prophet | 2 |  | enemy/vehicle | 7/7 | - |  |
| 7 | marine\ai\marine_odst_dutch | human | 11 |  | ally/boss/bound | 7/7 | - |  |
| 8 | marine\ai\marine_odst_mickey | human | 10 |  | ally/boss | 7/7 | - |  |
| 9 | marine\ai\marine_odst_romeo | human | 11 |  | ally/boss/bound | 7/7 | - |  |
| 10 | engineer\ai\engineer_slaveform | covenant | 33 |  | enemy/vehicle | 7/7 | - |  |
| 11 | grunt\ai\grunt_heavy | prophet | 24 |  | enemy/vehicle | 4/7 (not in set 0) | dz_grunt |  |
| 12 | grunt\ai\grunt_major | prophet |  |  | - | 4/7 (not in set 0) | dz_grunt | grunt_ultra |
| 13 | grunt\ai\grunt_ultra | prophet |  |  | - | 4/7 (not in set 0) | dz_grunt |  |
| 14 | jackal\ai\jackal | prophet | 12 |  | enemy/bound | 4/7 (not in set 0) | dz_jackal | jackal_major |
| 15 | jackal\ai\jackal_major | prophet |  |  | - | 4/7 (not in set 0) | dz_jackal |  |
| 16 | jackal\ai\jackal_sniper | prophet | 4 |  | enemy | 4/7 (not in set 0) | dz_jackal |  |
| 17 | objects\giants\scarab\ai\scarab | - | 1 |  | enemy/boss | 0/7 (not in set 0) | dz_scarab |  |
| 18 | brute\ai\brute_stalker | prophet | 3 |  | enemy | 7/7 | - |  |

In the cache, not in the palette: generic, generic_turret, brute_captain_major, brute_captain_ultra, brute_major, brute_ultra, engineer, marine, autoturret

