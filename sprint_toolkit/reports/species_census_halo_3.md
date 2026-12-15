# Species census: Halo 3

Read-only (`species_census.py`), from the patcher baselines. Plan: `INCURSION_ALL_GAMES.md` phase 0.

## Species x level

F fielded (actors on Normal) / P palette, unfielded / C in the cache only / . absent

| species | kit | 010 | 020 | 030 | 040 | 050 | 070 | 100 | 110 | 120 |
|---|---|---|---|---|---|---|---|---|---|---|
| autoturret | 0 | C | C | C | C | C | C | C | C | C |
| brute | 16 | F36 | F59 | F108 | F81 | . | F131 | F138 | . | . |
| bugger | 2 | . | F57 | F12 | F13 | . | . | F18 | . | . |
| civilians | 2 | . | . | . | F17 | P | . | . | . | . |
| cortana | 1 | . | . | . | . | . | . | . | P | . |
| dervish | 1 | F8 | F3 | . | F2 | F5 | F3 | F5 | F1 | F2 |
| elite | 4 | C | C | . | C | F23 | C | F19 | C | C |
| flood_infection | 1 | . | . | . | . | F38 | . | F37 | F31 | F57 |
| flood_pureforms | 1 | . | . | . | . | C | . | C | C | C |
| flood_ranged | 1 | . | . | . | . | P | . | C | F12 | P |
| flood_stalker | 1 | . | . | . | . | F28 | . | P | F90 | F27 |
| flood_tank | 1 | . | . | . | . | P | . | F2 | F14 | F1 |
| floodcarrier | 1 | . | . | . | . | F3 | . | F7 | F29 | F14 |
| floodcombat_base | 1 | . | . | . | . | C | . | C | C | C |
| floodcombat_brute | 1 | . | . | . | . | F87 | . | F5 | F64 | F53 |
| floodcombat_elite | 2 | . | . | . | . | F8 | . | F27 | F77 | F87 |
| floodcombat_human | 1 | . | . | . | . | F90 | . | F19 | F34 | F70 |
| grunt | 4 | F190 | F89 | F58 | F93 | . | F155 | F93 | . | . |
| hunter | 1 | . | P | . | F2 | . | F4 | F2 | . | . |
| jackal | 3 | F57 | F27 | F13 | F23 | . | F37 | F28 | . | . |
| marine | 12 | F55 | F109 | F129 | F130 | F17 | F97 | F145 | . | F2 |
| miranda | 1 | . | F6 | P | . | . | . | . | . | . |
| monitor | 2 | . | . | . | . | . | F4 | F2 | . | F1 |
| scarab | 0 | . | . | . | F1 | . | F1 | F2 | . | . |
| sentinel_aggressor | 3 | . | . | . | . | . | F17 | F7 | . | F140 |
| sentinel_constructor | 1 | . | . | . | . | . | F6 | . | . | . |
| truth | 1 | . | F1 | . | . | . | . | . | . | . |

## Kit characters no level fields (nor promotes into)

- **civilians**: worker_wounded
- **cortana**: cortana
- **flood_pureforms**: flood_pureform
- **floodcombat_base**: floodcombat_base
- **monitor**: monitor_combat

## 010

- map 010_jungle.map, 526.5 MB
- character palette: 17 entries
- allied with the player: covenant, human, player
- zone sets 13, designer zones 3, dz_enhancer index 2

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | marine\ai\marine | human | 35 |  | ally/vehicle | 13/13 | - |  |
| 1 | marine\ai\marine_female | human | 7 |  | ally | 12/13 | - |  |
| 2 | grunt\ai\grunt_major | prophet |  |  | - | 12/13 (not in set 0) | - | grunt_ultra |
| 3 | grunt\ai\grunt | prophet | 162 |  | enemy/bound | 12/13 (not in set 0) | - | grunt_major |
| 4 | grunt\ai\grunt_heavy | prophet | 28 |  | enemy/vehicle | 11/13 (not in set 0) | - |  |
| 5 | jackal\ai\jackal | prophet | 14 |  | enemy/bound | 10/13 (not in set 0) | - | jackal_major |
| 6 | jackal\ai\jackal_major | prophet |  |  | - | 10/13 (not in set 0) | - |  |
| 7 | marine\ai\marine_sgt | human | 8 |  | ally | 12/13 | - |  |
| 8 | marine\ai\marine_johnson | human | 5 |  | ally/boss/vehicle | 12/13 | - |  |
| 9 | grunt\ai\grunt_ultra | prophet |  |  | - | 12/13 (not in set 0) | - |  |
| 10 | brute\ai\brute_captain_no_grenade | prophet | 31 |  | enemy/vehicle/bound | 12/13 (not in set 0) | - | brute_captain_major_no_grenade |
| 11 | brute\ai\brute_captain_major_no_grenade | prophet | 1 |  | enemy | 12/13 (not in set 0) | - |  |
| 12 | brute\ai\brute_chieftain_armor_no_grenade | prophet | 2 |  | enemy/bound | 8/13 (not in set 0) | - |  |
| 13 | dervish\ai\dervish | covenant | 8 |  | ally/boss | 12/13 | - |  |
| 14 | jackal\ai\jackal_sniper | prophet | 43 |  | enemy/bound | 10/13 (not in set 0) | - |  |
| 15 | brute\ai\brute_bodyguard_no_grenade | prophet | 2 |  | enemy | 3/13 (not in set 0) | - |  |
| 16 | brute\ai\brute | prophet |  |  | - | 12/13 (not in set 0) | - | brute_major |

In the cache, not in the palette: generic, generic_turret, brute_bodyguard, brute_captain, brute_captain_major, brute_captain_ultra, brute_chieftain_armor, brute_major, brute_ultra, elite, elite_major, autoturret

## 020

- map 020_base.map, 565.2 MB
- character palette: 21 entries
- allied with the player: covenant, human, player
- zone sets 12, designer zones 21, dz_enhancer index 20

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | marine\ai\marine | human | 75 |  | ally/vehicle | 12/12 | - |  |
| 1 | marine\ai\marine_wounded | human | 3 |  | ally | 6/12 | - |  |
| 2 | brute\ai\brute | prophet | 27 | 9 | enemy/vehicle/bound | 11/12 (not in set 0) | encounter_enemies | brute_major |
| 3 | grunt\ai\grunt | prophet | 89 | 8 | enemy/vehicle/bound | 11/12 (not in set 0) | encounter_enemies | grunt_major |
| 4 | jackal\ai\jackal | prophet | 21 | 6 | enemy/bound | 11/12 (not in set 0) | encounter_enemies | jackal_major |
| 5 | bugger\ai\bugger | prophet | 57 |  | enemy | 8/12 (not in set 0) | buggers | bugger_major |
| 6 | brute\ai\brute_jumppack | prophet | 12 | 2 | enemy | 11/12 (not in set 0) | jetpack_brutes, encounter_enemies |  |
| 7 | marine\ai\marine_sgt | human | 4 |  | ally | 9/12 | - |  |
| 8 | marine\ai\marine_female | human | 12 |  | ally/boss/vehicle | 9/12 | - |  |
| 9 | brute\ai\brute_captain | prophet | 11 | 2 | enemy/bound | 11/12 (not in set 0) | encounter_enemies | brute_captain_major |
| 10 | brute\ai\brute_chieftain_weapon | prophet | 2 |  | enemy | 11/12 (not in set 0) | encounter_enemies |  |
| 11 | brute\ai\brute_chieftain_armor | prophet | 1 |  | enemy | 11/12 (not in set 0) | encounter_enemies |  |
| 12 | dervish\ai\dervish | covenant | 3 |  | ally/boss | 5/12 | dervish |  |
| 13 | jackal\ai\jackal_sniper | prophet | 6 | 2 | enemy | 11/12 | - |  |
| 14 | miranda\ai\miranda | human | 6 |  | ally/boss/vehicle | 6/12 | miranda |  |
| 15 | marine\ai\marine_johnson | human | 3 |  | ally/boss | 9/12 | - |  |
| 16 | marine\ai\naval_officer | human | 11 |  | ally | 2/12 | crewman |  |
| 17 | brute\ai\brute_bodyguard | prophet | 6 |  | enemy | 11/12 (not in set 0) | encounter_enemies |  |
| 18 | truth\ai\truth | prophet | 1 |  | enemy/boss | 2/12 | truth |  |
| 19 | hunter\ai\hunter | prophet |  |  | - | 0/12 (not in set 0) | hunter |  |
| 20 | marine\ai\marine_pilot | human | 1 |  | ally/vehicle | 3/12 (not in set 0) | - |  |

In the cache, not in the palette: generic, generic_turret, brute_captain_major, brute_captain_ultra, brute_major, brute_ultra, bugger_major, elite, elite_major, grunt_major, grunt_ultra, jackal_major, autoturret

## 030

- map 030_outskirts.map, 580.2 MB
- character palette: 15 entries
- allied with the player: human, player
- zone sets 7, designer zones 11, dz_enhancer index 10

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | brute\ai\brute | prophet | 69 | 4 | enemy/vehicle/bound | 6/7 (not in set 0) | - | brute_major |
| 1 | grunt\ai\grunt | prophet | 48 | 2 | enemy/vehicle | 7/7 | - | grunt_major |
| 2 | marine\ai\marine | human | 117 |  | ally/vehicle/bound | 7/7 | - |  |
| 3 | jackal\ai\jackal | prophet | 6 |  | enemy | 3/7 | ab_bc, bc_cd | jackal_major |
| 4 | miranda\ai\miranda | human |  |  | - | 0/7 (not in set 0) | - |  |
| 5 | brute\ai\brute_major | prophet |  |  | - | 6/7 (not in set 0) | - | brute_ultra |
| 6 | marine\ai\marine_female | human | 7 |  | ally | 4/7 | - |  |
| 7 | marine\ai\marine_sgt | human | 5 |  | ally | 3/7 | - |  |
| 8 | brute\ai\brute_captain | prophet | 12 |  | enemy/bound | 5/7 (not in set 0) | - | brute_captain_major |
| 9 | grunt\ai\grunt_heavy | prophet | 10 |  | enemy/vehicle | 6/7 (not in set 0) | - |  |
| 10 | jackal\ai\jackal_sniper | prophet | 7 |  | enemy | 3/7 | ab_bc, bc_cd |  |
| 11 | brute\ai\brute_jumppack | prophet | 17 |  | enemy/bound | 4/7 (not in set 0) | - |  |
| 12 | brute\ai\brute_chieftain_weapon | prophet | 4 |  | enemy/bound | 5/7 (not in set 0) | - |  |
| 13 | bugger\ai\bugger | prophet | 12 |  | enemy | 3/7 (not in set 0) | cd_de | bugger_major |
| 14 | brute\ai\brute_phantom | prophet | 6 |  | enemy/vehicle | 3/7 (not in set 0) | - |  |

In the cache, not in the palette: generic, generic_turret, brute_captain_major, brute_captain_ultra, brute_ultra, bugger_major, grunt_major, grunt_ultra, jackal_major, autoturret

## 040

- map 040_voi.map, 622.3 MB
- character palette: 22 entries
- allied with the player: covenant, human, player
- zone sets 18, designer zones 16, dz_enhancer index 15

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | grunt\ai\grunt | prophet | 82 | 3 | enemy/vehicle/bound | 15/18 (not in set 0) | - | grunt_major |
| 1 | jackal\ai\jackal | prophet | 23 |  | enemy/bound | 15/18 (not in set 0) | - | jackal_major |
| 2 | marine\ai\marine | human | 92 |  | ally/vehicle/bound | 18/18 | - |  |
| 3 | marine\ai\marine_sgt | human | 8 |  | ally | 8/18 | - |  |
| 4 | marine\ai\marine_wounded | human | 14 |  | ally | 3/18 (not in set 0) | - |  |
| 5 | marine\ai\marine_female | human | 16 |  | ally/vehicle | 10/18 | - |  |
| 6 | brute\ai\brute_chieftain_weapon | prophet | 2 |  | enemy | 9/18 (not in set 0) | - |  |
| 7 | brute\ai\brute_major | prophet |  |  | - | 17/18 | - | brute_ultra |
| 8 | bugger\ai\bugger | prophet | 13 |  | enemy | 2/18 (not in set 0) | dz_fab | bugger_major |
| 9 | brute\ai\brute_captain | prophet | 7 |  | enemy/bound | 15/18 (not in set 0) | - | brute_captain_major |
| 10 | brute\ai\brute_captain_major | prophet | 2 |  | enemy | 15/18 (not in set 0) | - | brute_captain_ultra |
| 11 | brute\ai\brute_chieftain_armor | prophet | 1 |  | enemy | 3/18 (not in set 0) | dz_part02 |  |
| 12 | brute\ai\brute | prophet | 48 | 2 | enemy/vehicle | 17/18 | - | brute_major |
| 13 | hunter\ai\hunter | prophet | 2 |  | enemy | 3/18 (not in set 0) | dz_part02 |  |
| 14 | jackal\ai\jackal_sniper | prophet |  |  | - | 13/18 (not in set 0) | - |  |
| 15 | objects\giants\scarab\ai\scarab | - | 1 |  | enemy/boss | 0/18 (not in set 0) | dz_scarab |  |
| 16 | grunt\ai\grunt_heavy | prophet | 11 |  | enemy/vehicle | 11/18 (not in set 0) | - |  |
| 17 | brute\ai\brute_bodyguard | prophet | 7 |  | enemy | 9/18 (not in set 0) | - |  |
| 18 | civilians\worker\ai\worker | human | 17 |  | ally | 7/18 (not in set 0) | - |  |
| 19 | dervish\ai\dervish | covenant | 2 |  | ally/boss/bound | 12/18 (not in set 0) | - |  |
| 20 | civilians\worker\ai\worker_wounded | human |  |  | - | 0/18 (not in set 0) | - |  |
| 21 | brute\ai\brute_phantom | prophet | 14 |  | enemy/vehicle | 11/18 (not in set 0) | - |  |

In the cache, not in the palette: generic, generic_turret, brute_captain_ultra, brute_ultra, bugger_major, elite, elite_major, grunt_major, grunt_ultra, jackal_major, autoturret

## 050

- map 050_floodvoi.map, 613.1 MB
- character palette: 19 entries
- allied with the player: covenant, human, player
- zone sets 9, designer zones 7, dz_enhancer index 6

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | marine\ai\marine | human | 10 |  | ally | 4/9 | - |  |
| 1 | marine\ai\marine_sgt | human | 2 |  | ally | 3/9 | - |  |
| 2 | marine\ai\marine_wounded | human |  |  | - | 0/9 (not in set 0) | - |  |
| 3 | marine\ai\marine_female | human | 4 |  | ally | 3/9 | - |  |
| 4 | flood_infection\ai\flood_infection | - | 38 |  | enemy | 8/9 | - |  |
| 5 | floodcarrier\ai\flood_carrier | flood | 3 |  | enemy | 4/9 (not in set 0) | - |  |
| 6 | floodcombat_human\ai\flood_combat_human | flood | 90 |  | enemy | 7/9 | - |  |
| 7 | floodcombat_elite\ai\floodcombat_elite | flood | 8 |  | enemy | 5/9 (not in set 0) | - | floodcombat_elite_shielded |
| 8 | civilians\worker\ai\worker | human |  |  | - | 0/9 (not in set 0) | - |  |
| 9 | dervish\ai\dervish | covenant | 5 |  | ally/boss | 6/9 | - |  |
| 10 | elite\ai\elite_specops | covenant | 21 |  | ally/vehicle/bound | 5/9 (not in set 0) | dz_elites |  |
| 11 | elite\ai\elite_specops_commander | covenant | 1 |  | ally | 5/9 (not in set 0) | dz_elites |  |
| 12 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 4/9 (not in set 0) | dz_pureforms |  |
| 13 | flood_stalker\ai\flood_pureform_stalker | flood | 28 |  | enemy | 4/9 (not in set 0) | dz_pureforms |  |
| 14 | flood_tank\ai\flood_pureform_tank | flood |  |  | - | 4/9 (not in set 0) | dz_pureforms |  |
| 15 | floodcombat_brute\ai\floodcombat_brute | flood | 87 |  | enemy | 7/9 | - |  |
| 16 | marine\ai\marine_no_trade_weapon | human | 1 |  | ally | 3/9 (not in set 0) | - |  |
| 17 | elite\ai\elite | covenant | 1 |  | ally/vehicle | 8/9 | - | elite_major |
| 18 | elite\ai\elite_major | covenant |  |  | - | 8/9 | - |  |

In the cache, not in the palette: generic, generic_turret, flood_pureform, floodcombat_base, floodcombat_elite_shielded, autoturret

## 070

- map 070_waste.map, 682.6 MB
- character palette: 26 entries
- allied with the player: covenant, guilty, human, player, sentinel
- zone sets 13, designer zones 32, dz_enhancer index 31

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | marine\ai\marine_odst | human | 4 |  | ally | 4/13 | - |  |
| 1 | marine\ai\marine_sgt | human | 3 |  | ally/vehicle/bound | 5/13 (not in set 0) | - |  |
| 2 | marine\ai\marine | human | 73 |  | ally/vehicle/bound | 13/13 | - |  |
| 3 | brute\ai\brute | prophet | 78 | 9 | enemy/vehicle/bound | 13/13 | - | brute_major |
| 4 | brute\ai\brute_major | prophet | 4 | 7 | enemy/bound | 13/13 | - | brute_ultra |
| 5 | brute\ai\brute_chieftain_weapon | prophet | 1 |  | enemy | 4/13 | - |  |
| 6 | brute\ai\brute_chieftain_armor | prophet | 1 |  | enemy | 2/13 | - |  |
| 7 | hunter\ai\hunter | prophet | 4 |  | enemy/bound | 5/13 (not in set 0) | dz_hunters |  |
| 8 | brute\ai\brute_stalker | prophet | 4 | 1 | enemy | 4/13 (not in set 0) | dz_brute_stalker |  |
| 9 | grunt\ai\grunt | prophet | 90 | 1 | enemy/vehicle/bound | 13/13 | - | grunt_major |
| 10 | dervish\ai\dervish | covenant | 3 |  | ally/boss/bound | 6/13 (not in set 0) | - |  |
| 11 | jackal\ai\jackal | prophet | 24 |  | enemy | 12/13 | - | jackal_major |
| 12 | brute\ai\brute_jumppack | prophet | 6 |  | enemy | 4/13 | - |  |
| 13 | brute\ai\brute_captain | prophet | 21 | 3 | enemy/bound | 13/13 | - | brute_captain_major |
| 14 | grunt\ai\grunt_heavy | prophet | 65 | 8 | enemy/vehicle/bound | 12/13 | - |  |
| 15 | objects\giants\scarab\ai\scarab | - | 1 |  | enemy/boss | 0/13 (not in set 0) | - |  |
| 16 | jackal\ai\jackal_sniper | prophet | 13 | 2 | enemy | 12/13 | - |  |
| 17 | monitor\ai\monitor | guilty | 4 |  | ally/boss | 10/13 (not in set 0) | - |  |
| 18 | marine\ai\marine_johnson | human | 4 |  | ally/boss/vehicle/bound | 7/13 (not in set 0) | - |  |
| 19 | sentinel_aggressor\ai\sentinel_aggressor | sentinel | 17 |  | ally | 6/13 (not in set 0) | dz_sentinels | sentinel_aggressor_major |
| 20 | sentinel_constructor\ai\sentinel_constructor | sentinel | 6 |  | ally | 6/13 (not in set 0) | dz_sentinels |  |
| 21 | - | - |  |  | - |  |  |  |
| 22 | brute\ai\brute_bodyguard | prophet | 2 |  | enemy | 3/13 (not in set 0) | - |  |
| 23 | marine\ai\marine_female | human | 8 |  | ally/bound | 10/13 (not in set 0) | - |  |
| 24 | marine\ai\marine_pilot | human | 5 |  | ally/vehicle | 7/13 | - |  |
| 25 | brute\ai\brute_phantom | prophet | 14 |  | enemy/vehicle | 12/13 | - |  |

In the cache, not in the palette: generic, generic_turret, brute_captain_major, brute_captain_ultra, brute_ultra, elite, elite_major, grunt_major, grunt_ultra, jackal_major, sentinel_aggressor_major, autoturret

## 100

- map 100_citadel.map, 746.1 MB
- character palette: 33 entries
- allied with the player: covenant, guilty, human, player, sentinel
- zone sets 19, designer zones 31, dz_enhancer index 30

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | brute\ai\brute | prophet | 98 | 1 | enemy/vehicle | 15/19 | - | brute_major |
| 1 | brute\ai\brute_captain | prophet | 7 |  | enemy | 15/19 | - | brute_captain_major |
| 2 | brute\ai\brute_captain_major | prophet | 7 |  | enemy | 15/19 | - | brute_captain_ultra |
| 3 | brute\ai\brute_chieftain_armor | prophet | 2 |  | enemy | 5/19 (not in set 0) | - |  |
| 4 | brute\ai\brute_chieftain_weapon | prophet | 6 |  | enemy | 10/19 (not in set 0) | - |  |
| 5 | grunt\ai\grunt | prophet | 77 |  | enemy/vehicle/bound | 9/19 | dz_grunts | grunt_major |
| 6 | hunter\ai\hunter | prophet | 2 |  | enemy | 3/19 (not in set 0) | dz_hunters_buggers |  |
| 7 | jackal\ai\jackal | prophet | 22 |  | enemy | 8/19 | dz_jacks | jackal_major |
| 8 | marine\ai\marine | human | 78 |  | ally/vehicle/bound | 12/19 | dz_marines |  |
| 9 | marine\ai\marine_odst | human | 16 |  | ally/vehicle | 12/19 | dz_marines |  |
| 10 | jackal\ai\jackal_sniper | prophet | 6 |  | enemy/bound | 7/19 | - |  |
| 11 | objects\giants\scarab\ai\scarab | - | 2 |  | enemy/boss | 0/19 (not in set 0) | dz_scarabs |  |
| 12 | flood_infection\ai\flood_infection | - | 37 |  | enemy | 6/19 (not in set 0) | dz_flood |  |
| 13 | dervish\ai\dervish | covenant | 5 |  | ally/boss/bound | 13/19 (not in set 0) | - |  |
| 14 | sentinel_aggressor\ai\sentinel_aggressor | sentinel | 6 |  | ally | 4/19 (not in set 0) | dz_ring_stuff | sentinel_aggressor_major |
| 15 | sentinel_aggressor\ai\sentinel_aggressor_captain | sentinel | 1 |  | ally | 4/19 (not in set 0) | dz_ring_stuff |  |
| 16 | floodcarrier\ai\flood_carrier | flood | 7 |  | enemy | 6/19 (not in set 0) | dz_flood |  |
| 17 | bugger\ai\bugger | prophet | 18 |  | enemy | 3/19 (not in set 0) | dz_hunters_buggers | bugger_major |
| 18 | brute\ai\brute_bodyguard | prophet | 6 |  | enemy | 10/19 (not in set 0) | - |  |
| 19 | elite\ai\elite | covenant | 19 |  | ally/vehicle/bound | 16/19 | - | elite_major |
| 20 | floodcombat_human\ai\flood_combat_human | flood | 19 |  | enemy | 6/19 (not in set 0) | dz_flood |  |
| 21 | floodcombat_elite\ai\floodcombat_elite | flood | 27 |  | enemy | 6/19 (not in set 0) | dz_flood | floodcombat_elite_shielded |
| 22 | grunt\ai\grunt_heavy | prophet | 16 |  | enemy/vehicle | 5/19 (not in set 0) | - |  |
| 23 | monitor\ai\monitor | guilty | 2 |  | ally/boss | 4/19 (not in set 0) | dz_spark |  |
| 24 | marine\ai\marine_sgt | human | 14 |  | ally | 4/19 (not in set 0) | - |  |
| 25 | brute\ai\brute_jumppack | prophet | 5 |  | enemy | 3/19 (not in set 0) | - |  |
| 26 | brute\ai\brute_stalker | prophet | 4 |  | enemy | 1/19 (not in set 0) | dz_stalkers |  |
| 27 | floodcombat_brute\ai\floodcombat_brute | flood | 5 |  | enemy | 6/19 (not in set 0) | dz_flood |  |
| 28 | flood_tank\ai\flood_pureform_tank | flood | 2 |  | enemy | 2/19 (not in set 0) | dz_flood_pureforms |  |
| 29 | marine\ai\marine_odst_sgt | human | 4 |  | ally | 12/19 | dz_marines |  |
| 30 | flood_stalker\ai\flood_pureform_stalker | flood |  |  | - | 2/19 (not in set 0) | dz_flood_pureforms |  |
| 31 | marine\ai\marine_pilot | human | 33 |  | ally/vehicle | 12/19 | - |  |
| 32 | brute\ai\brute_phantom | prophet | 3 |  | enemy/vehicle | 4/19 | - |  |

In the cache, not in the palette: generic, generic_turret, brute_captain_ultra, brute_major, brute_ultra, bugger_major, elite_major, flood_pureform, flood_pureform_ranged, floodcombat_base, floodcombat_elite_shielded, grunt_major, grunt_ultra, jackal_major, sentinel_aggressor_major, autoturret

## 110

- map 110_hc.map, 433.7 MB
- character palette: 10 entries
- allied with the player: covenant, human, player
- zone sets 7, designer zones 2, dz_enhancer index 1

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | flood_infection\ai\flood_infection | - | 31 |  | enemy | 7/7 | - |  |
| 1 | flood_ranged\ai\flood_pureform_ranged | flood | 12 |  | enemy | 6/7 (not in set 0) | - |  |
| 2 | flood_stalker\ai\flood_pureform_stalker | flood | 90 |  | enemy | 6/7 (not in set 0) | - |  |
| 3 | flood_tank\ai\flood_pureform_tank | flood | 14 |  | enemy | 6/7 (not in set 0) | - |  |
| 4 | floodcarrier\ai\flood_carrier | flood | 29 |  | enemy | 6/7 (not in set 0) | - |  |
| 5 | floodcombat_elite\ai\floodcombat_elite | flood | 77 |  | enemy | 7/7 | - | floodcombat_elite_shielded |
| 6 | floodcombat_human\ai\flood_combat_human | flood | 34 |  | enemy | 6/7 (not in set 0) | - |  |
| 7 | cortana\ai\cortana | human |  |  | - | 0/7 (not in set 0) | - |  |
| 8 | floodcombat_brute\ai\floodcombat_brute | flood | 64 |  | enemy | 7/7 | - |  |
| 9 | dervish\ai\dervish | covenant | 1 |  | ally/boss | 3/7 (not in set 0) | - |  |

In the cache, not in the palette: generic, generic_turret, elite, elite_major, flood_pureform, floodcombat_base, floodcombat_elite_shielded, autoturret

## 120

- map 120_halo.map, 597.7 MB
- character palette: 15 entries
- allied with the player: player
- zone sets 8, designer zones 10, dz_enhancer index 9

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | monitor\ai\monitor | guilty | 1 |  | enemy/boss | 1/8 (not in set 0) | - |  |
| 1 | flood_infection\ai\flood_infection | - | 57 |  | enemy | 7/8 | - |  |
| 2 | floodcarrier\ai\flood_carrier | flood | 14 | 4 | enemy | 4/8 (not in set 0) | - |  |
| 3 | floodcombat_human\ai\flood_combat_human | flood | 70 |  | enemy | 6/8 | - |  |
| 4 | floodcombat_elite\ai\floodcombat_elite | flood | 87 |  | enemy | 8/8 | - | floodcombat_elite_shielded |
| 5 | flood_ranged\ai\flood_pureform_ranged | flood |  |  | - | 6/8 | - |  |
| 6 | flood_stalker\ai\flood_pureform_stalker | flood | 27 |  | enemy | 6/8 | - |  |
| 7 | flood_tank\ai\flood_pureform_tank | flood | 1 |  | enemy | 6/8 | - |  |
| 8 | sentinel_aggressor\ai\sentinel_aggressor | sentinel | 140 |  | enemy | 7/8 | - | sentinel_aggressor_major |
| 9 | marine\ai\marine_johnson | human |  |  | - | 5/8 | - |  |
| 10 | dervish\ai\dervish | covenant | 2 |  | enemy/boss | 7/8 | - |  |
| 11 | floodcombat_brute\ai\floodcombat_brute | flood | 53 |  | enemy | 6/8 | - |  |
| 12 | monitor\ai\monitor_combat | guilty |  |  | - | 1/8 (not in set 0) | - |  |
| 13 | marine\ai\marine_johnson_boss | human | 1 |  | ally/boss | 1/8 (not in set 0) | - |  |
| 14 | marine\ai\marine_johnson_halo | human | 1 |  | ally/boss | 4/8 | - |  |

In the cache, not in the palette: generic, generic_turret, elite, elite_major, flood_pureform, floodcombat_base, floodcombat_elite_shielded, marine, sentinel_aggressor_major, autoturret

