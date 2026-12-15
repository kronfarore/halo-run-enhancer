# Species census: Halo 2

Read-only (`species_census.py`), from the patcher baselines. Plan: `INCURSION_ALL_GAMES.md` phase 0.

## Species x level

F fielded (actors on Normal) / P palette, unfielded / C in the cache only / . absent

| species | kit | 01b | 03a | 03b | 04a | 04b | 05a | 05b | 06a | 06b | 07a | 07b | 08a | 08b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| brute | 5 | . | . | . | . | . | . | . | F4 | . | F123 | F64 | F117 | F150 |
| bugger | 1 | F7 | F41 | . | . | . | F46 | F54 | . | . | F41 | F26 | F10 | F6 |
| cortana | 1 | F4 | . | . | . | . | . | . | . | . | F14 | F1 | . | . |
| dervish | 1 | . | . | . | . | F3 | . | . | . | . | . | . | . | . |
| elite | 11 | F51 | F178 | F114 | F28 | F10 | F122 | F90 | F15 | F50 | F72 | . | F62 | F89 |
| flood_infection | 1 | . | . | . | . | F86 | . | . | F32 | F18 | F46 | F9 | . | . |
| flood_juggernaut | 1 | . | . | . | . | . | . | . | . | . | . | P | . | . |
| floodcarrier | 1 | . | . | . | . | F151 | . | . | F20 | F32 | . | F40 | . | . |
| floodcombat_elite | 2 | . | . | . | . | F296 | . | . | F62 | F178 | . | F161 | . | . |
| floodcombat_human | 1 | . | . | . | . | . | . | . | F161 | F121 | . | F128 | . | . |
| grunt | 5 | F91 | F107 | F54 | F12 | F4 | F210 | F113 | F8 | . | F141 | F49 | F23 | . |
| heretic | 4 | . | . | . | F85 | F113 | . | . | . | . | . | . | . | . |
| heretic_grunt | 1 | . | . | . | F152 | F55 | . | . | . | . | . | . | . | . |
| hunter | 1 | . | F2 | . | . | . | . | F4 | . | . | F7 | . | P | F10 |
| jackal | 3 | . | F67 | F36 | . | . | F148 | F118 | F6 | . | F66 | F49 | F80 | F26 |
| marine | 11 | F39 | F167 | F73 | . | . | F70 | F54 | F6 | F18 | F9 | . | . | F23 |
| miranda | 1 | F4 | . | . | . | . | . | . | . | . | . | . | . | F2 |
| monitor | 1 | . | . | . | . | F1 | . | . | . | . | . | . | . | F2 |
| prophet | 1 | . | . | . | . | . | . | F1 | . | . | . | . | . | . |
| sentinel_aggressor | 4 | . | . | . | F41 | F67 | . | . | F42 | F68 | . | . | . | . |
| sentinel_constructor | 1 | . | . | . | . | . | . | . | F13 | . | . | . | . | . |
| sentinel_enforcer | 1 | . | . | . | . | . | . | . | F4 | F29 | . | . | . | . |

## Kit characters no level fields (nor promotes into)

- **flood_juggernaut**: flood_juggernaut
- **marine**: crewman, marine_massive

## 01b

- map 01b_spacestation.map, 653.2 MB
- character palette: 20 entries
- allied with the player: human, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 37 | 50 | enemy |  |  | elite_major |
| 1 | grunt\ai\grunt | covenant | 85 | 73 | enemy/vehicle |  |  | grunt_major |
| 2 | marine\ai\marine | human | 17 | 12 | ally/vehicle |  |  |  |
| 3 | marine\ai\marine_johnson | human |  |  | - |  |  |  |
| 4 | bugger\ai\bugger | prophet | 7 | 9 | enemy |  |  |  |
| 5 | marine\ai\marine_female | human | 5 | 3 | ally |  |  |  |
| 6 | marine\ai\marine_odst | human | 0 |  | ally |  |  |  |
| 7 | marine\ai\marine_wounded | human | 2 | 1 | ally |  |  |  |
| 8 | miranda\ai\miranda | human | 4 | 4 | ally/boss |  |  |  |
| 9 | elite\ai\elite_ranger | covenant | 7 | 11 | enemy/vehicle |  |  |  |
| 10 | elite\ai\elite_specops | covenant |  |  | - |  |  |  |
| 11 | grunt\ai\grunt_heavy | covenant | 4 | 5 | enemy/vehicle |  |  |  |
| 12 | elite\ai\elite_stealth | covenant | 2 | 2 | enemy |  |  | elite_stealth_major |
| 13 | cortana\ai\cortana | human | 4 | 4 | ally/boss |  |  |  |
| 14 | marine\ai\marine_dress | human | 13 | 13 | ally/boss |  |  |  |
| 15 | elite\ai\elite_zealot | covenant | 1 | 1 | enemy |  |  |  |
| 16 | elite\ai\elite_ultra | covenant | 3 | 3 | enemy |  |  |  |
| 17 | grunt\ai\grunt_ultra | covenant | 2 | 2 | enemy |  |  |  |
| 18 | elite\ai\elite_major | covenant | 1 | 2 | enemy |  |  | elite_ultra |
| 19 | marine\ai\marine_johnson_dress | human | 2 | 2 | ally/boss |  |  |  |

In the cache, not in the palette: generic, elite_stealth_major, grunt_major

## 03a

- map 03a_oldmombasa.map, 657.3 MB
- character palette: 15 entries
- allied with the player: human, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 175 | 176 | enemy/vehicle/bound |  |  | elite_major |
| 1 | marine\ai\marine | human | 81 | 81 | ally/vehicle/bound |  |  |  |
| 2 | grunt\ai\grunt | covenant | 95 | 96 | enemy/bound |  |  | grunt_major |
| 3 | jackal\ai\jackal | prophet | 48 | 48 | enemy |  |  | jackal_major |
| 4 | bugger\ai\bugger | prophet | 41 | 41 | enemy |  |  |  |
| 5 | hunter\ai\hunter | covenant | 2 | 2 | enemy |  |  |  |
| 6 | marine\ai\marine_johnson | human | 3 | 3 | ally/boss |  |  |  |
| 7 | elite\ai\elite_ultra | covenant | 0 |  | enemy |  |  |  |
| 8 | jackal\ai\jackal_sniper | prophet | 19 | 22 | enemy |  |  |  |
| 9 | marine\ai\marine_sgt | human | 2 | 2 | ally |  |  |  |
| 10 | elite\ai\elite_zealot | covenant | 2 | 2 | enemy/bound |  |  |  |
| 11 | elite\ai\elite_stealth | covenant | 0 | 2 | enemy |  |  | elite_stealth_major |
| 12 | elite\ai\elite_major | covenant | 1 | 1 | enemy/vehicle |  |  | elite_ultra |
| 13 | grunt\ai\grunt_heavy | covenant | 12 | 12 | enemy/vehicle |  |  |  |
| 14 | marine\ai\marine | human | 81 | 81 | ally/vehicle/bound |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite_stealth_major, grunt_major, grunt_ultra, jackal_major

## 03b

- map 03b_newmombasa.map, 684.2 MB
- character palette: 15 entries
- allied with the player: human, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 101 | 101 | enemy/vehicle |  |  | elite_major |
| 1 | marine\ai\marine | human | 60 | 60 | ally/boss/vehicle/bound |  |  |  |
| 2 | grunt\ai\grunt | covenant | 46 | 46 | enemy |  |  | grunt_major |
| 3 | jackal\ai\jackal | prophet | 13 | 13 | enemy |  |  | jackal_major |
| 4 | elite\ai\elite_ultra | covenant | 3 | 3 | enemy |  |  |  |
| 5 | marine\ai\marine_female | human | 5 | 5 | ally/vehicle |  |  |  |
| 6 | elite\ai\elite_major | covenant | 9 | 9 | enemy |  |  | elite_ultra |
| 7 | grunt\ai\grunt_major | covenant | 5 | 5 | enemy |  |  | grunt_ultra |
| 8 | grunt\ai\grunt_ultra | covenant | 3 | 3 | enemy |  |  |  |
| 9 | marine\ai\marine_johnson | human | 3 | 3 | ally/boss/vehicle/bound |  |  |  |
| 10 | jackal\ai\jackal_sniper | prophet | 23 | 23 | enemy |  |  |  |
| 11 | marine\ai\marine_sgt | human | 5 | 5 | ally/vehicle |  |  |  |
| 12 | elite\ai\elite_stealth | covenant | 0 | 2 | enemy |  |  | elite_stealth_major |
| 13 | elite\ai\elite_zealot | covenant | 1 | 1 | enemy |  |  |  |
| 14 | grunt\ai\grunt_heavy | covenant |  |  | - |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite_stealth_major, jackal_major

## 04a

- map 04a_gasgiant.map, 510.3 MB
- character palette: 6 entries
- allied with the player: covenant, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | heretic\ai\heretic | heretic | 82 | 82 | enemy/vehicle |  |  | heretic_major |
| 1 | sentinel_aggressor\ai\sentinel_aggressor_halo1 | sentinel | 41 | 41 | enemy |  |  |  |
| 2 | elite\ai\elite_specops | covenant | 28 | 28 | ally/vehicle |  |  |  |
| 3 | grunt\ai\grunt_specops | covenant | 12 | 12 | ally/vehicle |  |  |  |
| 4 | heretic\ai\heretic_leader | heretic | 3 | 3 | enemy/boss |  |  |  |
| 5 | heretic_grunt\ai\heretic_grunt | heretic | 152 | 152 | enemy/vehicle |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite, elite_major, elite_ultra, grunt, grunt_major, grunt_ultra, heretic_major, sentinel_aggressor, sentinel_aggressor_major

## 04b

- map 04b_floodlab.map, 607.4 MB
- character palette: 13 entries
- allied with the player: covenant, player, prophet

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | heretic\ai\heretic | heretic | 82 | 82 | enemy/vehicle |  |  | heretic_major |
| 1 | sentinel_aggressor\ai\sentinel_aggressor_halo1 | sentinel | 67 | 67 | enemy |  |  |  |
| 2 | floodcombat_elite\ai\floodcombat_elite | flood | 296 | 296 | enemy |  |  | floodcombat_elite_shielded |
| 3 | elite\ai\elite_specops | covenant | 8 | 8 | ally/vehicle |  |  |  |
| 4 | grunt\ai\grunt_specops | covenant | 4 | 4 | ally |  |  |  |
| 5 | heretic\ai\heretic_leader | heretic | 12 | 12 | enemy/boss |  |  |  |
| 6 | heretic\ai\heretic_leader_hologram | heretic | 19 | 19 | enemy/boss |  |  |  |
| 7 | flood_infection\ai\flood_infection | - | 86 | 86 | enemy |  |  |  |
| 8 | floodcarrier\ai\flood_carrier | flood | 151 | 151 | enemy |  |  |  |
| 9 | monitor\ai\monitor | sentinel | 1 | 1 | ally/boss |  |  |  |
| 10 | elite\ai\elite_specops_commander | covenant | 2 | 2 | ally |  |  |  |
| 11 | heretic_grunt\ai\heretic_grunt | heretic | 55 | 55 | enemy/vehicle |  |  |  |
| 12 | dervish\ai\dervish | player | 3 | 3 | ally/boss/vehicle |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite, elite_major, elite_ultra, floodcombat_elite_shielded, grunt, grunt_major, grunt_ultra, heretic_major, sentinel_aggressor, sentinel_aggressor_major

## 05a

- map 05a_deltaapproach.map, 626.5 MB
- character palette: 13 entries
- allied with the player: human, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | marine\ai\marine | human | 35 | 35 | ally/vehicle |  |  |  |
| 1 | elite\ai\elite | covenant | 111 | 111 | enemy/vehicle |  |  | elite_major |
| 2 | bugger\ai\bugger | prophet | 46 | 46 | enemy |  |  |  |
| 3 | grunt\ai\grunt | covenant | 203 | 203 | enemy/vehicle |  |  | grunt_major |
| 4 | jackal\ai\jackal | prophet | 129 | 129 | enemy |  |  | jackal_major |
| 5 | elite\ai\elite_honor_guard | covenant | 4 | 4 | enemy |  |  |  |
| 6 | marine\ai\marine_odst | human | 5 | 5 | ally/bound |  |  |  |
| 7 | marine\ai\marine_female | human | 15 | 15 | ally |  |  |  |
| 8 | elite\ai\elite_stealth | covenant | 5 | 5 | enemy |  |  | elite_stealth_major |
| 9 | jackal\ai\jackal_sniper | prophet | 19 | 19 | enemy |  |  |  |
| 10 | elite\ai\elite_ranger | covenant | 2 | 2 | enemy |  |  |  |
| 11 | grunt\ai\grunt_heavy | covenant | 7 | 7 | enemy |  |  |  |
| 12 | marine\ai\marine_sgt | human | 15 | 15 | ally |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite_major, elite_stealth_major, elite_ultra, grunt_major, grunt_ultra, jackal_major

## 05b

- map 05b_deltatowers.map, 620.3 MB
- character palette: 13 entries
- allied with the player: human, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 55 | 55 | enemy/vehicle |  |  | elite_major |
| 1 | elite\ai\elite_honor_guard | covenant | 26 | 26 | enemy |  |  |  |
| 2 | grunt\ai\grunt | covenant | 113 | 113 | enemy/vehicle |  |  | grunt_major |
| 3 | jackal\ai\jackal | prophet | 80 | 80 | enemy |  |  | jackal_major |
| 4 | hunter\ai\hunter | covenant | 4 | 4 | enemy |  |  |  |
| 5 | bugger\ai\bugger | prophet | 54 | 54 | enemy |  |  |  |
| 6 | marine\ai\marine | human | 24 | 24 | ally/vehicle |  |  |  |
| 7 | marine\ai\marine_female | human | 16 | 16 | ally |  |  |  |
| 8 | elite\ai\elite_ranger | covenant | 3 | 3 | enemy |  |  |  |
| 9 | jackal\ai\jackal_sniper | prophet | 38 | 38 | enemy |  |  |  |
| 10 | prophet\ai\prophet_regret | prophet | 1 | 1 | enemy/boss/vehicle |  |  |  |
| 11 | elite\ai\elite_stealth | covenant | 6 | 6 | enemy |  |  | elite_stealth_major |
| 12 | marine\ai\marine_sgt | human | 14 | 14 | ally |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite_major, elite_stealth_major, elite_ultra, grunt_major, grunt_ultra, jackal_major

## 06a

- map 06a_sentinelwalls.map, 665.0 MB
- character palette: 20 entries
- allied with the player: covenant, player, prophet

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | sentinel_aggressor\ai\sentinel_aggressor | sentinel | 28 | 28 | enemy |  |  | sentinel_aggressor_major |
| 1 | sentinel_enforcer\ai\sentinel_enforcer | sentinel | 4 | 4 | enemy |  |  |  |
| 2 | floodcombat_elite\ai\floodcombat_elite | flood | 62 | 62 | enemy |  |  | floodcombat_elite_shielded |
| 3 | floodcarrier\ai\flood_carrier | flood | 20 | 20 | enemy |  |  |  |
| 4 | marine\ai\marine | human | 6 | 6 | ally |  |  |  |
| 5 | jackal\ai\jackal_major | prophet | 6 | 6 | ally |  |  |  |
| 6 | flood_infection\ai\flood_infection | - | 16 | 16 | enemy |  |  |  |
| 7 | elite\ai\elite_specops | covenant | 9 | 9 | ally/vehicle |  |  |  |
| 8 | flood_infection\ai\flood_infection | - | 16 | 16 | enemy |  |  |  |
| 9 | floodcombat_human\ai\flood_combat_human | flood | 161 | 165 | enemy |  |  |  |
| 10 | sentinel_aggressor\ai\sentinel_aggressor_major | sentinel |  |  | - |  |  |  |
| 11 | sentinel_aggressor\ai\sentinel_aggressor_eliminator | sentinel | 14 | 16 | enemy |  |  |  |
| 12 | elite\ai\elite_specops_commander | covenant | 1 | 1 | ally |  |  |  |
| 13 | sentinel_constructor\ai\sentinel_constructor | sentinel | 13 | 13 | enemy |  |  |  |
| 14 | grunt\ai\grunt_major | covenant | 8 | 8 | ally |  |  | grunt_ultra |
| 15 | grunt\ai\grunt_ultra | covenant |  |  | - |  |  |  |
| 16 | grunt\ai\grunt_heavy | covenant |  |  | - |  |  |  |
| 17 | jackal\ai\jackal_sniper | prophet |  |  | - |  |  |  |
| 18 | brute\ai\brute | prophet | 4 | 4 | ally |  |  | brute_major |
| 19 | elite\ai\elite_honor_guard | covenant | 5 | 5 | ally |  |  |  |

In the cache, not in the palette: generic, generic_turret, brute_captain, brute_major, elite, elite_major, elite_ultra, floodcombat_elite_shielded, grunt, jackal

## 06b

- map 06b_floodzone.map, 663.6 MB
- character palette: 12 entries
- allied with the player: covenant, player, prophet

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | sentinel_enforcer\ai\sentinel_enforcer | sentinel | 29 | 29 | enemy |  |  |  |
| 1 | elite\ai\elite | covenant | 6 | 6 | ally/vehicle |  |  | elite_major |
| 2 | floodcombat_elite\ai\floodcombat_elite | flood | 178 | 178 | enemy/vehicle |  |  | floodcombat_elite_shielded |
| 3 | floodcarrier\ai\flood_carrier | flood | 32 | 32 | enemy |  |  |  |
| 4 | marine\ai\marine | human | 9 | 9 | ally/vehicle |  |  |  |
| 5 | flood_infection\ai\flood_infection | - | 18 | 18 | enemy |  |  |  |
| 6 | elite\ai\elite_specops | covenant | 44 | 44 | ally/vehicle |  |  |  |
| 7 | floodcombat_human\ai\flood_combat_human | flood | 121 | 121 | enemy/vehicle |  |  |  |
| 8 | sentinel_aggressor\ai\sentinel_aggressor_eliminator | sentinel | 66 | 68 | enemy |  |  |  |
| 9 | marine\ai\marine | human | 9 | 9 | ally/vehicle |  |  |  |
| 10 | sentinel_aggressor\ai\sentinel_aggressor | sentinel | 2 | 2 | enemy |  |  | sentinel_aggressor_major |
| 11 | sentinel_aggressor\ai\sentinel_aggressor_major | sentinel |  |  | - |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite_major, elite_ultra, floodcombat_elite_shielded

## 07a

- map 07a_highcharity.map, 763.4 MB
- character palette: 28 entries
- allied with the player: human, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | bugger\ai\bugger | prophet | 41 | 41 | enemy |  |  |  |
| 1 | jackal\ai\jackal_major | prophet |  |  | - |  |  |  |
| 2 | jackal\ai\jackal | prophet | 55 | 59 | enemy |  |  | jackal_major |
| 3 | - | - |  |  | - |  |  |  |
| 4 | elite\ai\elite_zealot | covenant | 1 | 1 | enemy |  |  |  |
| 5 | elite\ai\elite | covenant | 11 | 11 | enemy |  |  | elite_major |
| 6 | elite\ai\elite_honor_guard | covenant | 12 | 12 | enemy |  |  |  |
| 7 | elite\ai\elite_major | covenant |  |  | - |  |  | elite_ultra |
| 8 | elite\ai\elite_specops | covenant | 26 | 26 | enemy |  |  |  |
| 9 | elite\ai\elite_stealth | covenant | 4 | 4 | enemy |  |  | elite_stealth_major |
| 10 | elite\ai\elite_stealth_major | covenant |  |  | - |  |  |  |
| 11 | elite\ai\elite_ultra | covenant | 8 | 10 | enemy |  |  |  |
| 12 | grunt\ai\grunt_ultra | covenant |  |  | - |  |  |  |
| 13 | grunt\ai\grunt | covenant | 95 | 97 | enemy |  |  | grunt_major |
| 14 | grunt\ai\grunt_major | covenant |  |  | - |  |  | grunt_ultra |
| 15 | grunt\ai\grunt_specops | covenant | 30 | 30 | enemy |  |  |  |
| 16 | hunter\ai\hunter | covenant | 7 | 7 | enemy |  |  |  |
| 17 | marine\ai\marine | human | 9 | 9 | ally |  |  |  |
| 18 | brute\ai\brute_honor_guard | prophet | 7 | 7 | enemy |  |  |  |
| 19 | brute\ai\brute | prophet | 104 | 105 | enemy |  |  | brute_major |
| 20 | brute\ai\brute_captain | prophet | 12 | 12 | enemy |  |  |  |
| 21 | cortana\ai\cortana | human | 14 | 14 | ally/boss |  |  |  |
| 22 | elite\ai\elite_ranger | covenant | 10 | 10 | enemy |  |  |  |
| 23 | jackal\ai\jackal_sniper | prophet | 11 | 11 | enemy |  |  |  |
| 24 | grunt\ai\grunt_heavy | covenant | 16 | 16 | enemy/vehicle |  |  |  |
| 25 | - | - |  |  | - |  |  |  |
| 26 | flood_infection\ai\flood_infection | - | 23 | 23 | enemy |  |  |  |
| 27 | flood_infection\ai\flood_infection | - | 23 | 23 | enemy |  |  |  |

In the cache, not in the palette: generic, generic_turret, brute_major

## 07b

- map 07b_forerunnership.map, 546.3 MB
- character palette: 18 entries
- allied with the player: human, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | floodcombat_elite\ai\floodcombat_elite | flood | 142 | 142 | enemy/vehicle |  |  | floodcombat_elite_shielded |
| 1 | brute\ai\brute | prophet | 32 | 32 | enemy |  |  | brute_major |
| 2 | jackal\ai\jackal | prophet | 21 | 21 | enemy |  |  | jackal_major |
| 3 | flood_infection\ai\flood_infection | - | 9 | 9 | enemy |  |  |  |
| 4 | floodcombat_human\ai\flood_combat_human | flood | 128 | 128 | enemy |  |  |  |
| 5 | flood_juggernaut\ai\flood_juggernaut | flood |  |  | - |  |  |  |
| 6 | floodcarrier\ai\flood_carrier | flood | 40 | 40 | enemy |  |  |  |
| 7 | grunt\ai\grunt | covenant | 27 | 27 | enemy |  |  | grunt_major |
| 8 | grunt\ai\grunt_major | covenant | 11 | 11 | enemy |  |  | grunt_ultra |
| 9 | grunt\ai\grunt_ultra | covenant | 11 | 11 | enemy |  |  |  |
| 10 | bugger\ai\bugger | prophet | 26 | 26 | enemy |  |  |  |
| 11 | brute\ai\brute_honor_guard | prophet | 7 | 7 | enemy |  |  |  |
| 12 | brute\ai\brute_major | prophet | 11 | 11 | enemy |  |  | brute_captain |
| 13 | brute\ai\brute_captain | prophet | 14 | 14 | enemy |  |  |  |
| 14 | jackal\ai\jackal_major | prophet | 10 | 10 | enemy |  |  |  |
| 15 | jackal\ai\jackal_sniper | prophet | 18 | 18 | enemy |  |  |  |
| 16 | floodcombat_elite\ai\floodcombat_elite_shielded | flood | 19 | 19 | enemy |  |  |  |
| 17 | cortana\ai\cortana | human | 1 | 1 | ally/boss |  |  |  |

In the cache, not in the palette: generic, generic_turret

## 08a

- map 08a_deltacliffs.map, 502.9 MB
- character palette: 12 entries
- allied with the player: covenant, player

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 36 | 36 | ally/vehicle |  |  | elite_major |
| 1 | brute\ai\brute | prophet | 103 | 103 | enemy/vehicle/bound |  |  | brute_major |
| 2 | jackal\ai\jackal | prophet | 59 | 59 | enemy |  |  | jackal_major |
| 3 | bugger\ai\bugger | prophet | 10 | 10 | enemy |  |  |  |
| 4 | hunter\ai\hunter | covenant |  |  | - |  |  |  |
| 5 | grunt\ai\grunt | covenant | 23 | 23 | ally/vehicle |  |  | grunt_major |
| 6 | elite\ai\elite_stealth | covenant | 4 | 4 | ally |  |  | elite_stealth_major |
| 7 | elite\ai\elite_stealth_major | covenant | 2 | 2 | ally |  |  |  |
| 8 | elite\ai\elite_zealot | covenant | 8 | 8 | ally/vehicle |  |  |  |
| 9 | elite\ai\elite_specops | covenant | 12 | 12 | ally |  |  |  |
| 10 | brute\ai\brute_captain | prophet | 14 | 14 | enemy |  |  |  |
| 11 | jackal\ai\jackal_sniper | prophet | 21 | 21 | enemy |  |  |  |

In the cache, not in the palette: generic, generic_turret, brute_major, elite_major, elite_ultra, grunt_major, grunt_ultra, jackal_major

## 08b

- map 08b_deltacontrol.map, 815.7 MB
- character palette: 20 entries
- allied with the player: covenant, human, player, sentinel

| # | character | team | Normal | Legendary (all) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 37 | 37 | ally/vehicle/bound |  |  | elite_major |
| 1 | jackal\ai\jackal | prophet | 20 | 20 | enemy |  |  | jackal_major |
| 2 | brute\ai\brute | prophet | 116 | 118 | enemy/vehicle/bound |  |  | brute_major |
| 3 | hunter\ai\hunter | covenant | 10 | 10 | ally |  |  |  |
| 4 | elite\ai\elite_specops | covenant | 19 | 17 | ally/vehicle/bound |  |  |  |
| 5 | elite\ai\elite_zealot | covenant | 16 | 14 | enemy/ally |  |  |  |
| 6 | marine\ai\marine | human | 7 | 7 | ally/boss |  |  |  |
| 7 | marine\ai\marine_johnson | human | 8 | 8 | ally/boss |  |  |  |
| 8 | elite\ai\elite_specops_commander | covenant | 3 | 3 | ally/vehicle |  |  |  |
| 9 | brute\ai\brute_tartarus | prophet | 2 | 2 | enemy/boss |  |  |  |
| 10 | brute\ai\brute_captain | prophet | 17 | 17 | enemy |  |  |  |
| 11 | brute\ai\brute_honor_guard | prophet | 7 | 7 | enemy |  |  |  |
| 12 | miranda\ai\miranda | human | 2 | 2 | ally/boss |  |  |  |
| 13 | monitor\ai\monitor | sentinel | 2 | 2 | ally/boss |  |  |  |
| 14 | elite\ai\elite_councilor | covenant | 14 | 12 | ally |  |  |  |
| 15 | marine\ai\marine_sgt | human | 7 | 7 | ally/boss |  |  |  |
| 16 | marine\ai\marine_johnson_boss | human | 1 | 1 | ally/boss |  |  |  |
| 17 | jackal\ai\jackal_sniper | prophet | 6 | 6 | enemy |  |  |  |
| 18 | brute\ai\brute_major | prophet | 8 | 8 | enemy/vehicle |  |  | brute_captain |
| 19 | bugger\ai\bugger | prophet | 6 | 6 | enemy |  |  |  |

In the cache, not in the palette: generic, generic_turret, elite_major, elite_ultra, jackal_major

