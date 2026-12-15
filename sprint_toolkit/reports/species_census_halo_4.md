# Species census: Halo 4

Read-only (`species_census.py`), from the patcher baselines. Plan: `INCURSION_ALL_GAMES.md` phase 0.

## Species x level

F fielded (actors on Normal) / P palette, unfielded / C in the cache only / . absent

| species | kit | m020 | m10_crash | m30_cryptum | m40_invasion | m60_rescue | m70_liftoff | m80_delta | m90_sacrifice |
|---|---|---|---|---|---|---|---|---|---|
| bishop | 1 | . | . | F20 | . | F14 | F23 | . | F21 |
| civilian_female | 2 | . | . | . | . | . | . | F26 | . |
| civilian_male | 2 | . | . | . | . | . | . | F48 | . |
| cortana | 1 | . | P | . | F1 | . | . | P | . |
| didact | 1 | . | . | . | . | . | . | . | P |
| elite | 8 | F68 | F36 | F53 | F80 | F66 | F42 | F106 | . |
| grunt | 4 | F187 | F93 | F99 | F105 | F127 | F72 | F108 | . |
| hunter | 1 | F2 | . | P | . | F2 | F2 | F2 | . |
| jackal | 5 | F111 | F26 | F22 | F57 | F53 | F34 | F29 | . |
| knight | 4 | . | . | F39 | F3 | F16 | P | . | F14 |
| lasky | 1 | . | . | . | F1 | . | . | . | . |
| marine | 7 | . | . | . | F41 | F7 | F28 | F22 | . |
| pawn | 3 | . | . | F71 | F20 | F146 | F24 | . | F70 |
| sentinel | 1 | F29 | . | . | F11 | . | . | . | F18 |
| spartans_ai | 3 | . | . | . | F11 | F19 | F18 | . | . |

## Kit characters no level fields (nor promotes into)

- **didact**: storm_didact
- **elite**: storm_elite_wraith_m70
- **marine**: storm_marine_oni_m80_sticky, storm_marine_pelican
- **spartans_ai**: storm_spartan_ai_jetpack, storm_spartan_ai_pelican

## m020

- map m020.map, 1245.8 MB
- character palette: 10 entries
- allied with the player: forerunner, human, player
- zone sets 17, designer zones 33, dz_enhancer index 10

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | storm_elite\ai\storm_elite | covenant | 59 |  | enemy/vehicle/bound | 11/17 | dz0, dz1, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz32 | storm_elite_officer |
| 1 | storm_grunt\ai\storm_grunt | default | 159 | 1 | enemy/vehicle/bound | 11/17 | dz0, dz1, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz32 | storm_grunt_imperial |
| 2 | storm_grunt\ai\storm_grunt_ultra | default | 28 |  | enemy/bound | 11/17 | dz0, dz1, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz32 |  |
| 3 | storm_jackal\ai\storm_jackal | covenant | 89 |  | enemy/bound | 8/17 (not in set 0) | dz0, dz4, dz5, dz6, dz7, dz8, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27 | storm_jackal_major |
| 4 | storm_elite\ai\storm_elite_zealot | covenant | 0 | 8 | enemy/bound | 11/17 | dz0, dz1, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz32 |  |
| 5 | storm_elite\ai\storm_elite_zealot_m20 | covenant | 2 |  | enemy | 4/17 (not in set 0) | dz0, dz4, dz5, dz19, dz20, dz21 |  |
| 6 | storm_jackal\ai\storm_jackal_sniper | covenant | 22 | 1 | enemy/bound | 8/17 (not in set 0) | dz0, dz4, dz5, dz6, dz7, dz8, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27 |  |
| 7 | storm_elite\ai\storm_elite_general | covenant | 7 |  | enemy/bound | 11/17 | dz0, dz1, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz32 |  |
| 8 | storm_sentinel\ai\storm_sentinel | player | 29 |  | ally | 6/17 (not in set 0) | dz0, dz6, dz8, dz9, dz23, dz27, dz28, dz29, dz30 |  |
| 9 | storm_hunter\ai\storm_hunter | covenant | 2 |  | enemy/bound | 1/17 (not in set 0) | dz0, dz8, dz27 |  |

In the cache, not in the palette: generic, generic_turret, generic_turret_m70, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_elite_aggressive, storm_elite_berserk, storm_elite_defensive, storm_elite_pilot, storm_elite_specops, storm_elite_officer, storm_grunt_aggressive, storm_grunt_defensive, storm_grunt_kamikaze, storm_grunt_m10, storm_grunt_m40, storm_grunt_imperial, storm_jackal_aggressive, storm_jackal_defensive, storm_jackal_m40, storm_jackal_major

## m10_crash

- map m10_crash.map, 1019.6 MB
- character palette: 14 entries
- allied with the player: player
- zone sets 14, designer zones 49, dz_enhancer index 24

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | storm_elite\ai\storm_elite | covenant | 9 |  | enemy | 12/14 (not in set 0) | dz4, dz5, dz6, dz9, dz10, dz11, dz13, dz15, dz16, dz17, dz18, dz19, dz21, dz30, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz39, dz40, dz41, dz42, dz43, dz44, dz45, dz47, dz48 | storm_elite_officer |
| 1 | storm_grunt\ai\storm_grunt | default | 47 |  | enemy/vehicle | 11/14 (not in set 0) | dz6, dz9, dz10, dz11, dz12, dz13, dz15, dz16, dz17, dz18, dz19, dz21, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz39, dz40, dz41, dz42, dz43, dz44, dz45, dz47, dz48 | storm_grunt_imperial |
| 2 | storm_grunt\ai\storm_grunt_imperial | default | 21 |  | enemy | 11/14 (not in set 0) | dz6, dz9, dz10, dz11, dz12, dz13, dz15, dz21, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz45, dz48 | storm_grunt_ultra |
| 3 | storm_jackal\ai\storm_jackal | covenant | 4 |  | enemy | 7/14 (not in set 0) | dz9, dz10, dz11, dz12, dz13, dz15, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz48 | storm_jackal_major |
| 4 | storm_jackal\ai\storm_jackal_sniper | covenant |  |  | - | 7/14 (not in set 0) | dz9, dz12, dz15, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz48 |  |
| 5 | storm_jackal\ai\storm_jackal_ranger | covenant | 11 |  | enemy/bound | 7/14 (not in set 0) | dz9, dz11, dz12, dz15, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz48 |  |
| 6 | storm_elite\ai\storm_elite_ranger | covenant | 20 |  | enemy/bound | 8/14 (not in set 0) | dz9, dz12, dz15, dz21, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz45, dz48 |  |
| 7 | storm_grunt\ai\storm_grunt_space | default | 25 |  | enemy/bound | 8/14 (not in set 0) | dz9, dz12, dz15, dz21, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz45, dz48 |  |
| 8 | storm_jackal\ai\storm_jackal_major | covenant |  |  | - | 7/14 (not in set 0) | dz9, dz10, dz11, dz12, dz13, dz15, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz48 |  |
| 9 | storm_cortana\storm_cortana | human |  |  | - | 1/14 | dz0 |  |
| 10 | storm_elite\ai\storm_elite_officer | covenant | 7 |  | enemy | 12/14 (not in set 0) | dz6, dz9, dz10, dz11, dz13, dz15, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz48 | storm_elite_general |
| 11 | storm_elite\ai\storm_elite_zealot | covenant |  |  | - | 0/14 (not in set 0) | - |  |
| 12 | storm_elite\ai\storm_elite_general | covenant |  |  | - | 12/14 (not in set 0) | dz6, dz9, dz10, dz11, dz13, dz15, dz31, dz32, dz33, dz34, dz35, dz36, dz37, dz38, dz40, dz48 |  |
| 13 | storm_jackal\ai\storm_jackal_ranger_shield | covenant | 11 |  | enemy/bound | 5/14 (not in set 0) | - |  |

In the cache, not in the palette: generic, generic_turret, generic_turret_m70, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_elite_aggressive, storm_elite_berserk, storm_elite_defensive, storm_elite_jetpack_jump, storm_elite_jetpack_nojump, storm_elite_pilot, storm_elite_specops, storm_grunt_aggressive, storm_grunt_defensive, storm_grunt_kamikaze, storm_grunt_m10, storm_grunt_m40, storm_grunt_ultra, storm_jackal_aggressive, storm_jackal_defensive, storm_jackal_m40, storm_jackal_nojump

## m30_cryptum

- map m30_cryptum.map, 1212.6 MB
- character palette: 15 entries
- allied with the player: player
- zone sets 24, designer zones 37, dz_enhancer index 11

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | storm_elite\ai\storm_elite | covenant | 53 |  | enemy | 13/24 (not in set 0) | dz0, dz4, dz5, dz6, dz7, dz9, dz21, dz22, dz23, dz25 | storm_elite_officer |
| 1 | storm_jackal\ai\storm_jackal | covenant | 21 |  | enemy | 13/24 (not in set 0) | dz0, dz4, dz5, dz6, dz7, dz9, dz21, dz22, dz23, dz25 | storm_jackal_major |
| 2 | storm_grunt\ai\storm_grunt | default | 99 |  | enemy/bound | 17/24 | dz0, dz4, dz5, dz6, dz7, dz8, dz9, dz19, dz20, dz21, dz22, dz23, dz25 | storm_grunt_imperial |
| 3 | storm_knight\ai\storm_knight | forerunner | 23 |  | enemy | 17/24 | dz0, dz1, dz2, dz3, dz4, dz6, dz7, dz9, dz14, dz15, dz16, dz17, dz18, dz25, dz27, dz29, dz30 |  |
| 4 | storm_bishop\ai\storm_bishop | forerunner | 20 |  | enemy | 17/24 | dz0, dz1, dz2, dz3, dz4, dz6, dz7, dz9, dz14, dz15, dz16, dz17, dz18, dz25, dz27, dz29, dz30 |  |
| 5 | storm_pawn\ai\storm_pawn | default | 71 |  | enemy | 17/24 | dz0, dz1, dz2, dz3, dz4, dz6, dz7, dz9, dz14, dz15, dz16, dz17, dz18, dz25, dz27, dz29, dz30 | storm_pawn_prime |
| 6 | null\ai\null_fore_turret | default | 3 |  | enemy/boss | 8/24 (not in set 0) | dz0, dz2, dz4, dz6, dz9, dz25, dz30 |  |
| 7 | storm_knight\ai\storm_knight_battlewagon | forerunner | 11 | 2 | enemy | 8/24 (not in set 0) | dz0, dz2, dz4, dz6, dz9, dz25, dz30 |  |
| 8 | storm_jackal\ai\storm_jackal_sniper | covenant | 1 |  | enemy/bound | 13/24 (not in set 0) | dz0, dz4, dz5, dz6, dz7, dz9, dz21, dz22, dz23, dz25 |  |
| 9 | storm_hunter\ai\storm_hunter | covenant |  |  | - | 0/24 (not in set 0) | dz0 |  |
| 10 | storm_elite\ai\stimuli\storm_elite_space_pilot | covenant |  |  | - | 0/24 (not in set 0) | dz0 |  |
| 11 | storm_elite\ai\stimuli\storm_elite_pilot | covenant |  |  | - | 13/24 (not in set 0) | dz0, dz5, dz22, dz23 |  |
| 12 | storm_pawn\ai\storm_pawn_sniper | default |  |  | - | 0/24 (not in set 0) | dz0 |  |
| 13 | storm_knight\ai\storm_knight_ranger | forerunner | 5 |  | enemy | 0/24 (not in set 0) | dz0 |  |
| 14 | null\ai\null_human_default | default | 6 |  | enemy/boss | 13/24 | dz0, dz6, dz7, dz8, dz9, dz25 |  |

In the cache, not in the palette: generic, generic_turret, generic_turret_m70, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_elite_aggressive, storm_elite_berserk, storm_elite_defensive, storm_elite_jetpack_jump, storm_elite_jetpack_nojump, storm_elite_general, storm_elite_officer, storm_elite_ranger, storm_grunt_aggressive, storm_grunt_defensive, storm_grunt_kamikaze, storm_grunt_m10, storm_grunt_m40, storm_grunt_imperial, storm_grunt_ultra, storm_jackal_aggressive, storm_jackal_defensive, storm_jackal_m40, storm_jackal_major, storm_knight_aggressive, storm_knight_bw_aggressive, storm_knight_m60_e3_no_rank, storm_knight_ranger_aggressive, storm_pawn_aggressive, storm_pawn_defensive, storm_pawn_kamikaze, storm_pawn_prime

## m40_invasion

- map m40_invasion.map, 1258.8 MB
- character palette: 19 entries
- allied with the player: human, player
- zone sets 26, designer zones 44, dz_enhancer index 18

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | storm_marine\ai\storm_marine | human | 36 |  | ally/bound | 18/26 | dz0, dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz13, dz15, dz16, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz28, dz38, dz39, dz43 |  |
| 1 | storm_spartans_ai\ai\storm_spartan_ai | human | 11 |  | ally | 18/26 | dz0, dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz13, dz15, dz16, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz28, dz38, dz39, dz43 |  |
| 2 | storm_lasky\storm_lasky | human | 1 |  | ally/boss | 3/26 | dz0, dz12, dz19, dz20, dz39 |  |
| 3 | storm_marine\ai\storm_marine_jetpack | human | 5 |  | ally | 14/26 | dz0, dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz12, dz13, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz28, dz38, dz39, dz43 |  |
| 4 | storm_grunt\ai\storm_grunt | default | 105 |  | enemy/bound | 15/26 (not in set 0) | dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz11, dz12, dz13, dz15, dz16, dz23, dz24, dz26, dz27, dz28, dz38, dz43 | storm_grunt_imperial |
| 5 | storm_jackal\ai\storm_jackal | covenant | 34 |  | enemy | 11/26 (not in set 0) | dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz12, dz13, dz23, dz24, dz26, dz27, dz28, dz38, dz43 | storm_jackal_major |
| 6 | storm_jackal\ai\storm_jackal_sniper | covenant | 19 |  | enemy | 9/26 (not in set 0) | dz1, dz2, dz3, dz7, dz8, dz12, dz13, dz24, dz26, dz27, dz28, dz43 |  |
| 7 | storm_elite\ai\storm_elite | covenant | 80 | 5 | enemy/bound | 10/26 (not in set 0) | dz1, dz2, dz3, dz4, dz5, dz6, dz11, dz12, dz15, dz16, dz24, dz38, dz43 | storm_elite_officer |
| 8 | null\ai\null_human_default | default |  |  | - | 7/26 (not in set 0) | dz9, dz12, dz29, dz30, dz31, dz32, dz41 |  |
| 9 | null\ai\null_human_turret | default | 2 |  | ally/boss/bound | 14/26 | dz0, dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz12, dz13, dz19, dz20, dz21, dz22, dz23, dz24, dz25, dz26, dz27, dz28, dz38, dz39, dz43 |  |
| 10 | storm_pawn\ai\storm_pawn | default | 20 |  | enemy | 8/26 (not in set 0) | dz8, dz9, dz12, dz29, dz30, dz31, dz32, dz41 | storm_pawn_prime |
| 11 | null\ai\null_cov_default | default |  |  | - | 0/26 (not in set 0) | dz12 |  |
| 12 | null\ai\null_cov_flying | default | 1 |  | enemy/boss | 0/26 (not in set 0) | dz12 |  |
| 13 | storm_knight\ai\storm_knight | forerunner | 3 |  | enemy | 9/26 (not in set 0) | dz8, dz9, dz12, dz13, dz28, dz29, dz30, dz31, dz32, dz41 |  |
| 14 | storm_jackal\ai\storm_jackal_major | covenant | 4 |  | enemy | 11/26 (not in set 0) | dz8, dz12, dz13, dz28 |  |
| 15 | storm_knight\ai\storm_knight_ranger | forerunner |  |  | - | 3/26 (not in set 0) | dz8, dz12, dz13, dz28 |  |
| 16 | storm_pawn\ai\storm_pawn_sniper | default |  |  | - | 8/26 (not in set 0) | dz8, dz9, dz12, dz29, dz30, dz31, dz32, dz41 |  |
| 17 | storm_cortana\storm_cortana | human | 1 |  | ally/boss | 7/26 (not in set 0) | dz9, dz12, dz29, dz30, dz31, dz32, dz41 |  |
| 18 | storm_sentinel\ai\storm_sentinel | player | 11 |  | ally | 7/26 (not in set 0) | dz9, dz12, dz29, dz30, dz31, dz32, dz41 |  |

In the cache, not in the palette: generic, generic_turret, generic_turret_m70, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_elite_aggressive, storm_elite_berserk, storm_elite_defensive, storm_elite_pilot, storm_elite_general, storm_elite_officer, storm_grunt_aggressive, storm_grunt_defensive, storm_grunt_kamikaze, storm_grunt_m10, storm_grunt_m40, storm_grunt_imperial, storm_grunt_ultra, storm_jackal_aggressive, storm_jackal_defensive, storm_jackal_m40, storm_knight_aggressive, storm_knight_m60_e3_no_rank, storm_knight_ranger_aggressive, storm_marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, storm_pawn_aggressive, storm_pawn_defensive, storm_pawn_kamikaze, storm_pawn_prime

## m60_rescue

- map m60_rescue.map, 1524.2 MB
- character palette: 23 entries
- allied with the player: human, player
- zone sets 29, designer zones 52, dz_enhancer index 25

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | storm_elite\ai\storm_elite | covenant | 57 |  | enemy | 10/29 (not in set 0) | dz9, dz10, dz11, dz12, dz13, dz17, dz18, dz19, dz23, dz34, dz35, dz36, dz37, dz38, dz43, dz51 | storm_elite_officer |
| 1 | storm_grunt\ai\storm_grunt | default | 92 |  | enemy | 14/29 (not in set 0) | dz8, dz9, dz10, dz11, dz12, dz13, dz14, dz15, dz16, dz17, dz18, dz19, dz23, dz33, dz34, dz35, dz36, dz37, dz38, dz39, dz40, dz41, dz42, dz43, dz46, dz51 | storm_grunt_imperial |
| 2 | storm_grunt\ai\storm_grunt_imperial | default | 30 |  | enemy | 14/29 (not in set 0) | dz8, dz9, dz10, dz11, dz12, dz13, dz14, dz15, dz16, dz17, dz18, dz19, dz23, dz33, dz34, dz35, dz36, dz37, dz38, dz39, dz40, dz41, dz42, dz43, dz46, dz51 | storm_grunt_ultra |
| 3 | storm_hunter\ai\storm_hunter | covenant | 2 |  | enemy | 2/29 (not in set 0) | dz13, dz19, dz23, dz38 |  |
| 4 | storm_jackal\ai\storm_jackal | covenant | 52 |  | enemy | 14/29 (not in set 0) | dz8, dz9, dz10, dz11, dz12, dz14, dz15, dz16, dz17, dz18, dz23, dz33, dz34, dz35, dz36, dz37, dz39, dz40, dz41, dz42, dz43 | storm_jackal_major |
| 5 | storm_knight\ai\storm_knight | forerunner | 3 |  | enemy | 16/29 | dz0, dz1, dz2, dz3, dz14, dz15, dz16, dz23, dz26, dz27, dz39, dz40, dz41, dz47, dz48 |  |
| 6 | storm_jackal\ai\storm_jackal_sniper | covenant | 1 |  | enemy | 3/29 (not in set 0) | dz8, dz13, dz19, dz23, dz38 |  |
| 7 | storm_bishop\ai\storm_bishop | forerunner | 14 |  | enemy | 12/29 (not in set 0) | dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz14, dz15, dz23, dz24, dz29, dz30, dz31, dz39, dz40, dz45 |  |
| 8 | storm_pawn\ai\storm_pawn | default | 93 |  | enemy | 11/29 (not in set 0) | dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz12, dz23, dz28, dz29, dz30, dz31, dz45 | storm_pawn_prime |
| 9 | null\ai\null_human_default | default | 10 |  | ally/boss | 3/29 (not in set 0) | dz17, dz18, dz23, dz43 |  |
| 10 | storm_pawn\ai\storm_pawn_sniper | default | 5 |  | enemy | 9/29 (not in set 0) | dz1, dz3, dz4, dz5, dz6, dz7, dz23, dz29, dz30, dz31, dz45 |  |
| 11 | storm_elite\ai\storm_elite_ranger | covenant | 9 |  | enemy | 3/29 (not in set 0) | dz17, dz18, dz23, dz43 |  |
| 12 | storm_spartans_ai\ai\storm_spartan_ai | human | 19 |  | ally | 13/29 (not in set 0) | dz5, dz6, dz7, dz9, dz10, dz11, dz12, dz13, dz19, dz23, dz29, dz30, dz31, dz34, dz35, dz36, dz37, dz38, dz51 |  |
| 13 | storm_knight\ai\storm_knight_ranger | forerunner | 13 |  | enemy | 13/29 | dz0, dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz8, dz23, dz24, dz26, dz27, dz28, dz29, dz30, dz31, dz45, dz47, dz48 |  |
| 14 | storm_pawn\ai\storm_pawn_prime | default | 48 |  | enemy | 11/29 (not in set 0) | dz1, dz2, dz3, dz4, dz5, dz6, dz7, dz23, dz28, dz29, dz30, dz31, dz45 |  |
| 15 | null\ai\null_fore_turret | default | 8 |  | enemy/boss | 0/29 (not in set 0) | dz23 |  |
| 16 | null\ai\null_fore_infantry_turret | default |  |  | - | 7/29 (not in set 0) | dz6, dz7, dz14, dz15, dz16, dz23, dz30, dz31, dz39, dz40, dz41 |  |
| 17 | null\ai\null_human_turret | default |  |  | - | 0/29 (not in set 0) | dz23 |  |
| 18 | storm_marine\ai\storm_marine_m60 | human | 7 |  | ally | 5/29 (not in set 0) | dz4, dz6, dz7, dz30, dz31 |  |
| 19 | storm_knight\ai\storm_knight_battlewagon | forerunner |  |  | - | 1/29 (not in set 0) | dz8, dz23 |  |
| 20 | storm_grunt\ai\storm_grunt_ultra | default | 5 |  | enemy | 14/29 (not in set 0) | dz9, dz10, dz11, dz12, dz23, dz34, dz35, dz36, dz37 |  |
| 21 | storm_jackal\ai\storm_jackal_major | covenant |  |  | - | 14/29 (not in set 0) | dz8, dz10, dz23 |  |
| 22 | null\ai\null_human_flying | default | 1 |  | ally/boss/bound | 1/29 (not in set 0) | dz8 |  |

In the cache, not in the palette: generic, generic_turret, generic_turret_m70, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_elite_aggressive, storm_elite_berserk, storm_elite_defensive, storm_elite_jetpack_jump, storm_elite_jetpack_nojump, storm_elite_pilot, storm_elite_general, storm_elite_officer, storm_grunt_aggressive, storm_grunt_defensive, storm_grunt_kamikaze, storm_grunt_m10, storm_grunt_m40, storm_jackal_aggressive, storm_jackal_defensive, storm_jackal_m40, storm_knight_aggressive, storm_knight_bw_aggressive, storm_knight_m60_e3_no_rank, storm_knight_ranger_aggressive, storm_marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, storm_pawn_aggressive, storm_pawn_defensive, storm_pawn_kamikaze

## m70_liftoff

- map m70_liftoff.map, 1062.2 MB
- character palette: 25 entries
- allied with the player: player
- zone sets 17, designer zones 35, dz_enhancer index 19

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | storm_bishop\ai\storm_bishop | forerunner | 23 |  | enemy | 9/17 (not in set 0) | dz6, dz8, dz9, dz11, dz15, dz18, dz23, dz24, dz25, dz27, dz30, dz31 |  |
| 1 | storm_knight\ai\storm_knight | forerunner |  |  | - | 4/17 (not in set 0) | dz6, dz9, dz15, dz18, dz23, dz25, dz30 |  |
| 2 | storm_grunt\ai\storm_grunt | default | 26 |  | enemy/bound | 10/17 (not in set 0) | dz1, dz6, dz11, dz18, dz20, dz22, dz23, dz26, dz27, dz31 | storm_grunt_imperial |
| 3 | storm_jackal\ai\storm_jackal | covenant | 30 |  | enemy | 6/17 (not in set 0) | dz6, dz11, dz12, dz18, dz23, dz27, dz31 | storm_jackal_major |
| 4 | storm_knight\ai\storm_knight_commander | forerunner |  |  | - | 4/17 (not in set 0) | dz6, dz9, dz15, dz18, dz23, dz25, dz30 |  |
| 5 | storm_knight\ai\storm_knight_ranger | forerunner |  |  | - | 4/17 (not in set 0) | dz6, dz9, dz15, dz18, dz23, dz25, dz30 |  |
| 6 | storm_jackal\ai\storm_jackal_sniper | covenant | 4 |  | enemy | 2/17 (not in set 0) | dz6, dz18, dz23 |  |
| 7 | storm_elite\ai\storm_elite_ranger | covenant |  |  | - | 4/17 (not in set 0) | dz11, dz18, dz27, dz31 |  |
| 8 | storm_elite\ai\storm_elite_zealot | covenant | 5 |  | enemy | 5/17 (not in set 0) | dz6, dz12, dz18, dz23 |  |
| 9 | storm_elite\ai\storm_elite | covenant | 18 |  | enemy/vehicle/bound | 10/17 (not in set 0) | dz1, dz6, dz11, dz12, dz18, dz20, dz22, dz23, dz26, dz27, dz31 | storm_elite_officer |
| 10 | storm_pawn\ai\storm_pawn | default | 24 |  | enemy | 5/17 (not in set 0) | dz6, dz8, dz9, dz15, dz18, dz23, dz24, dz25, dz30 | storm_pawn_prime |
| 11 | storm_pawn\ai\storm_pawn_sniper | default |  |  | - | 1/17 (not in set 0) | dz15, dz18, dz30 |  |
| 12 | storm_knight\ai\storm_knight_battlewagon | forerunner |  |  | - | 4/17 (not in set 0) | dz6, dz9, dz15, dz18, dz23, dz25, dz30 |  |
| 13 | null\ai\null_fore_turret | default |  |  | - | 6/17 (not in set 0) | dz9, dz11, dz15, dz18, dz25, dz27, dz30, dz31 |  |
| 14 | null\ai\null_cov_default | default |  |  | - | 2/17 (not in set 0) | dz9, dz15, dz18, dz25, dz30 |  |
| 15 | storm_elite\ai\storm_elite_general | covenant | 5 |  | enemy | 10/17 (not in set 0) | dz6, dz12, dz18, dz23 |  |
| 16 | storm_elite\ai\storm_elite_officer | covenant | 4 |  | enemy | 10/17 (not in set 0) | dz6, dz12, dz18, dz23 | storm_elite_general |
| 17 | storm_grunt\ai\storm_grunt_ultra | default | 46 |  | enemy/vehicle/bound | 10/17 (not in set 0) | dz6, dz11, dz12, dz18, dz23, dz27, dz31 |  |
| 18 | storm_hunter\ai\storm_hunter | covenant | 2 |  | enemy | 3/17 (not in set 0) | dz12, dz18 |  |
| 19 | storm_marine\ai\storm_marine | human | 22 |  | ally | 1/17 | dz2, dz18 |  |
| 20 | - | - |  |  | - |  |  |  |
| 21 | storm_spartans_ai\ai\storm_spartan_ai | human | 18 |  | ally | 1/17 | dz2, dz18 |  |
| 22 | storm_marine\ai\storm_fleet_officer | human | 6 |  | ally | 1/17 | dz2, dz18 |  |
| 23 | storm_elite\ai\stimuli\storm_elite_pilot | covenant | 10 |  | enemy | 10/17 (not in set 0) | dz1, dz18, dz20 |  |
| 24 | storm_elite\ai\storm_elite_wraith_m70 | covenant |  |  | - | 0/17 (not in set 0) | dz18 | storm_elite_officer |

In the cache, not in the palette: generic, generic_turret, generic_turret_m70, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_elite_aggressive, storm_elite_berserk, storm_elite_defensive, storm_elite_jetpack_jump, storm_elite_jetpack_nojump, storm_elite_specops, storm_grunt_aggressive, storm_grunt_defensive, storm_grunt_kamikaze, storm_grunt_m10, storm_grunt_m40, storm_grunt_imperial, storm_jackal_aggressive, storm_jackal_defensive, storm_jackal_m40, storm_jackal_major, storm_knight_aggressive, storm_knight_bw_aggressive, storm_knight_commander_aggressive, storm_knight_m60_e3_no_rank, storm_knight_ranger_aggressive, storm_marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, storm_pawn_aggressive, storm_pawn_defensive, storm_pawn_kamikaze, storm_pawn_prime

## m80_delta

- map m80_delta.map, 1232.9 MB
- character palette: 26 entries
- allied with the player: human, player, spare
- zone sets 30, designer zones 55, dz_enhancer index 31

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | storm_grunt\ai\storm_grunt | default | 101 |  | enemy/vehicle | 20/30 | dz0, dz2, dz3, dz9, dz11, dz12, dz13, dz16, dz17, dz20, dz32, dz33, dz34, dz41, dz42, dz43, dz46, dz47, dz50, dz52, dz53, dz54 | storm_grunt_imperial |
| 1 | storm_elite\ai\storm_elite | covenant | 84 |  | enemy/vehicle | 20/30 | dz0, dz2, dz3, dz9, dz11, dz12, dz13, dz16, dz17, dz20, dz32, dz33, dz34, dz41, dz42, dz43, dz46, dz47, dz50, dz52, dz53, dz54 | storm_elite_officer |
| 2 | storm_jackal\ai\storm_jackal | covenant | 21 |  | enemy/ally | 20/30 | dz0, dz2, dz3, dz9, dz11, dz12, dz13, dz16, dz17, dz20, dz32, dz33, dz34, dz41, dz42, dz43, dz46, dz47, dz50, dz52, dz53, dz54 | storm_jackal_major |
| 3 | storm_jackal\ai\storm_jackal_sniper | covenant | 8 |  | enemy | 14/30 (not in set 0) | dz0, dz3, dz9, dz11, dz14, dz20, dz33, dz34, dz41, dz44, dz50, dz52 |  |
| 4 | storm_elite\ai\storm_elite_ranger | covenant | 2 |  | enemy | 10/30 (not in set 0) | dz0, dz12, dz14, dz16, dz20, dz41, dz42, dz43, dz44, dz45, dz46, dz50, dz52 |  |
| 5 | storm_marine\ai\storm_marine_oni | human | 22 |  | enemy/ally | 16/30 (not in set 0) | dz0, dz3, dz5, dz10, dz12, dz13, dz14, dz15, dz19, dz33, dz34, dz35, dz36, dz41, dz42, dz43, dz44, dz45, dz49, dz52 |  |
| 6 | storm_jackal\ai\storm_jackal_ranger_shield | covenant |  |  | - | 9/30 (not in set 0) | dz0, dz12, dz14, dz16, dz41, dz42, dz43, dz44, dz45, dz46, dz52 |  |
| 7 | storm_jackal\ai\storm_jackal_ranger | covenant |  |  | - | 9/30 (not in set 0) | dz0, dz12, dz14, dz16, dz41, dz42, dz43, dz44, dz45, dz46, dz52 |  |
| 8 | storm_grunt\ai\storm_grunt_space | default | 2 |  | enemy | 9/30 (not in set 0) | dz0, dz12, dz14, dz16, dz41, dz42, dz43, dz44, dz45, dz46, dz52 |  |
| 9 | storm_civilian_female\ai\storm_scientist_female | human | 17 |  | ally | 4/30 (not in set 0) | dz0, dz4, dz13, dz35, dz43 |  |
| 10 | storm_civilian_male\ai\storm_scientist_male | human | 16 |  | ally | 7/30 (not in set 0) | dz0, dz12, dz13, dz41, dz42, dz43, dz52 |  |
| 11 | storm_civilian_male\ai\storm_scientist_male | human | 16 |  | ally | 7/30 (not in set 0) | dz0, dz12, dz13, dz41, dz42, dz43, dz52 |  |
| 12 | storm_elite\ai\storm_elite_general | covenant | 1 |  | enemy | 20/30 | dz0, dz3, dz13, dz14, dz33, dz34, dz43, dz44 |  |
| 13 | storm_elite\ai\storm_elite_zealot | covenant | 2 |  | enemy | 7/30 (not in set 0) | dz0, dz3, dz15, dz33, dz34, dz45 |  |
| 14 | storm_elite\ai\storm_elite_taxi_driver | covenant | 12 |  | enemy | 0/30 (not in set 0) | dz0 |  |
| 15 | storm_grunt\ai\storm_grunt_imperial | default | 4 |  | enemy | 20/30 | dz0, dz3, dz33, dz34 | storm_grunt_ultra |
| 16 | storm_elite\ai\storm_elite_officer | covenant | 5 |  | enemy | 20/30 | dz0, dz3, dz11, dz12, dz13, dz33, dz34, dz41, dz42, dz43, dz52 | storm_elite_general |
| 17 | storm_civilian_male\ai\storm_scientist_male_armed | human | 16 |  | ally | 8/30 (not in set 0) | dz0, dz3, dz5, dz13, dz33, dz34, dz35, dz36, dz43 |  |
| 18 | storm_civilian_female\ai\storm_scientist_female_armed | human | 9 |  | ally | 8/30 (not in set 0) | dz0, dz3, dz5, dz13, dz33, dz34, dz35, dz36, dz43 |  |
| 19 | null\ai\null_human_turret | default |  |  | - | 3/30 (not in set 0) | dz0, dz16, dz46 |  |
| 20 | storm_cortana\storm_cortana | human |  |  | - | 0/30 (not in set 0) | dz0 |  |
| 21 | storm_hunter\ai\storm_hunter | covenant | 2 |  | enemy | 2/30 (not in set 0) | dz0, dz5, dz36 |  |
| 22 | storm_elite\ai\stimuli\storm_elite_space_pilot | covenant |  |  | - | 0/30 (not in set 0) | dz0 |  |
| 23 | storm_marine\ai\storm_marine_oni_m80_sticky | human |  |  | - | 4/30 | dz0, dz2, dz32, dz33, dz54 |  |
| 24 | storm_grunt\ai\storm_grunt_ultra | default | 1 |  | enemy | 20/30 | dz0 |  |
| 25 | storm_jackal\ai\storm_jackal_major | covenant |  |  | - | 20/30 | dz0 |  |

In the cache, not in the palette: generic, generic_turret, generic_turret_m70, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_elite_aggressive, storm_elite_berserk, storm_elite_defensive, storm_elite_jetpack_jump, storm_elite_jetpack_nojump, storm_elite_pilot, storm_elite_specops, storm_grunt_aggressive, storm_grunt_defensive, storm_grunt_kamikaze, storm_grunt_m10, storm_grunt_m40, storm_jackal_aggressive, storm_jackal_defensive, storm_jackal_m40, storm_jackal_nojump, storm_marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, storm_marine

## m90_sacrifice

- map m90_sacrifice.map, 1090.4 MB
- character palette: 17 entries
- allied with the player: human, player
- zone sets 22, designer zones 47, dz_enhancer index 21

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | null\ai\null_human_flying_space | default |  |  | - | 0/22 (not in set 0) | dz0 |  |
| 1 | null\ai\null_cov_flying_space | default |  |  | - | 4/22 (not in set 0) | dz0, dz3, dz5, dz7, dz9, dz11, dz23, dz25, dz26, dz27, dz28, dz29, dz30, dz31, dz32 |  |
| 2 | null\ai\null_cov_default | default |  |  | - | 10/22 (not in set 0) | dz0, dz3, dz5, dz7, dz9, dz11, dz13, dz16, dz23, dz25, dz26, dz27, dz28, dz29, dz30, dz31, dz32, dz34, dz35, dz36, dz37, dz39 |  |
| 3 | null\ai\null_fore_turret | default | 93 | 4 | enemy/boss/vehicle | 14/22 | dz0, dz1, dz3, dz5, dz7, dz9, dz11, dz12, dz13, dz16, dz17, dz22, dz23, dz24, dz25, dz26, dz27, dz28, dz29, dz30, dz31, dz32, dz34, dz35, dz36, dz37, dz38, dz39, dz41 |  |
| 4 | null\ai\null_human_default | default |  |  | - | 0/22 (not in set 0) | dz0 |  |
| 5 | null\ai\null_human_turret | default | 4 |  | enemy/boss | 3/22 (not in set 0) | dz0, dz10, dz11, dz28, dz29, dz30, dz31, dz32 |  |
| 6 | storm_pawn\ai\storm_pawn | default | 55 |  | enemy | 9/22 (not in set 0) | dz0, dz12, dz13, dz16, dz17, dz20, dz34, dz35, dz36, dz37, dz38, dz39, dz44 | storm_pawn_prime |
| 7 | storm_pawn\ai\storm_pawn_prime | default | 10 |  | enemy | 9/22 (not in set 0) | dz0, dz12, dz13, dz16, dz17, dz20, dz34, dz35, dz36, dz37, dz38, dz39, dz44 |  |
| 8 | storm_pawn\ai\storm_pawn_sniper | default | 5 |  | enemy | 7/22 (not in set 0) | dz0, dz16, dz17, dz20, dz36, dz37, dz38, dz39, dz44 |  |
| 9 | storm_knight\ai\storm_knight | forerunner | 6 |  | enemy | 9/22 (not in set 0) | dz0, dz12, dz13, dz16, dz17, dz20, dz34, dz35, dz36, dz37, dz38, dz39, dz44 |  |
| 10 | storm_bishop\ai\storm_bishop | forerunner | 21 |  | enemy | 9/22 (not in set 0) | dz0, dz12, dz13, dz16, dz17, dz20, dz34, dz35, dz36, dz37, dz38, dz39, dz44 |  |
| 11 | storm_knight\ai\storm_knight_ranger | forerunner | 3 |  | enemy | 9/22 (not in set 0) | dz0, dz12, dz13, dz16, dz17, dz20, dz34, dz35, dz36, dz37, dz38, dz39, dz44 |  |
| 12 | storm_knight\ai\storm_knight_battlewagon | forerunner | 3 |  | enemy | 9/22 (not in set 0) | dz0, dz12, dz13, dz16, dz17, dz20, dz34, dz35, dz36, dz37, dz38, dz39, dz44 |  |
| 13 | storm_knight\ai\storm_knight_commander | forerunner | 2 |  | enemy | 6/22 (not in set 0) | dz0, dz16, dz20, dz36, dz37, dz39, dz44 |  |
| 14 | storm_didact\storm_didact | human |  |  | - | 2/22 (not in set 0) | dz0, dz20, dz44 |  |
| 15 | null\ai\null_fore_infantry_turret | default | 2 |  | enemy/boss/vehicle | 9/22 (not in set 0) | dz0, dz12, dz13, dz14, dz15, dz16, dz17, dz20, dz34, dz35, dz36, dz37, dz38, dz39, dz44 |  |
| 16 | storm_sentinel\ai\storm_sentinel | player | 18 |  | ally | 6/22 (not in set 0) | dz0, dz15, dz16, dz17, dz18, dz36, dz37, dz38, dz39, dz40 |  |

In the cache, not in the palette: generic, generic_combat_cue_low, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m35_railride, generic_m45_rocket, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, storm_knight_aggressive, storm_knight_bw_aggressive, storm_knight_commander_aggressive, storm_knight_m60_e3_no_rank, storm_knight_ranger_aggressive, storm_pawn_aggressive, storm_pawn_defensive, storm_pawn_kamikaze

