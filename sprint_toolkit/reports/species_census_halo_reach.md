# Species census: Halo Reach

Read-only (`species_census.py`), from the patcher baselines. Plan: `INCURSION_ALL_GAMES.md` phase 0.

## Species x level

F fielded (actors on Normal) / P palette, unfielded / C in the cache only / . absent

| species | kit | m10 | m20 | m30 | m35 | m45 | m50 | m52 | m60 | m70 | m70_bonus |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ambient_life | 1 | F16 | . | F9 | . | . | . | . | . | . | . |
| brute | 4 | . | . | . | . | . | F104 | F30 | P | F23 | P |
| bugger | 5 | . | . | . | F8 | . | . | F14 | . | F14 | P |
| civilian_female | 2 | P | . | . | . | . | F46 | . | . | . | . |
| civilian_male | 3 | F4 | . | F12 | . | . | F49 | . | . | . | . |
| elite | 10 | F32 | F31 | F44 | F51 | F47 | . | F14 | F42 | F18 | F128 |
| engineer | 1 | . | . | P | F1 | F1 | P | F5 | F1 | F0 | P |
| grunt | 5 | F127 | F68 | F128 | F144 | F56 | F120 | F91 | F57 | F66 | F24 |
| hunter | 1 | . | P | F2 | F2 | . | . | F6 | F1 | F2 | P |
| jackal | 8 | F46 | F26 | F42 | F71 | F22 | F35 | F29 | F25 | F51 | P |
| marine | 8 | F7 | F40 | C | F35 | F31 | F88 | F83 | F9 | F32 | . |
| marine_female | 1 | . | F3 | . | . | F3 | P | F14 | . | F2 | . |
| monitor | 1 | . | . | . | . | . | . | . | . | . | . |
| mule | 1 | . | . | F2 | . | . | . | . | . | . | P |
| spartans_ai | 5 | F8 | F3 | F1 | F1 | F2 | . | . | F6 | F2 | . |
| spartans_female_ai | 1 | F2 | F1 | . | F1 | F1 | . | . | . | . | . |

## Kit characters no level fields (nor promotes into)

- **civilian_female**: civilian_female
- **jackal**: skirmisher_champion
- **monitor**: monitor
- **spartans_ai**: spartan_generic

## m10

- map m10.map, 841.3 MB
- character palette: 26 entries
- allied with the player: human, player
- zone sets 10, designer zones 24, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 12 |  | enemy/bound | 7/10 (not in set 0) | dz_elites | elite_officer |
| 1 | grunt\ai\grunt | covenant | 121 |  | enemy/boss/vehicle/bound | 6/10 (not in set 0) | dz_cov_inf | grunt_major |
| 2 | jackal\ai\jackal | covenant | 18 |  | enemy/bound | 6/10 (not in set 0) | dz_cov_inf | jackal_major |
| 3 | grunt\ai\grunt_heavy | covenant | 2 |  | enemy/bound | 6/10 (not in set 0) | dz_cov_inf |  |
| 4 | grunt\ai\grunt_major | covenant |  |  | - | 6/10 (not in set 0) | dz_cov_inf | grunt_ultra |
| 5 | grunt\ai\grunt_ultra | covenant |  |  | - | 6/10 (not in set 0) | dz_cov_inf |  |
| 6 | spartans_ai\ai\spartan_carter | human | 2 |  | ally/boss/bound | 8/10 | dz_spartan_carter |  |
| 7 | spartans_ai\ai\spartan_emile | human | 2 |  | ally/boss/bound | 7/10 | dz_spartan_emile |  |
| 8 | spartans_ai\ai\spartan_jorge | human | 3 |  | ally/boss/bound | 9/10 | dz_spartan_jorge |  |
| 9 | spartans_female_ai\ai\spartan_kat | human | 2 |  | ally/boss/bound | 7/10 | dz_spartan_kat |  |
| 10 | jackal\ai\skirmisher | covenant | 28 |  | enemy/bound | 6/10 (not in set 0) | dz_cov_inf | skirmisher_major |
| 11 | spartans_ai\ai\spartan_jun | human | 1 |  | ally/boss/bound | 5/10 | dz_spartan_jun |  |
| 12 | marine\ai\trooper | human | 7 |  | ally/bound | 7/10 (not in set 0) | dz_troopers |  |
| 13 | civilian_male\civilian_male | human | 4 |  | ally | 3/10 (not in set 0) | dz_civs |  |
| 14 | civilian_female\civilian_female | human |  |  | - | 3/10 (not in set 0) | dz_civs |  |
| 15 | elite\ai\elite_officer | covenant | 5 |  | enemy/bound | 7/10 (not in set 0) | dz_elites | elite_ultra |
| 16 | ambient_life\reach_moa\ai\reach_moa | default | 16 |  | ally | 4/10 (not in set 0) | dz_moah |  |
| 17 | elite\ai\elite_specops | covenant | 4 |  | enemy/bound | 10/10 | - |  |
| 18 | elite\ai\elite_story | covenant | 3 |  | enemy | 1/10 (not in set 0) | dz_elite_zelot |  |
| 19 | null\ai\null_human_flying | default | 4 |  | enemy/ally/boss/vehicle | 10/10 | - |  |
| 20 | null\ai\null_cov_flying | default | 11 |  | enemy/boss/vehicle | 10/10 | - |  |
| 21 | grunt\ai\grunt_specops | covenant | 4 |  | enemy | 1/10 (not in set 0) | dz_grunt_specop |  |
| 22 | elite\ai\elite_pilot | covenant | 2 |  | enemy/vehicle | 7/10 (not in set 0) | dz_elites |  |
| 23 | elite\ai\named\elite_bob | covenant | 1 |  | enemy | 7/10 (not in set 0) | dz_elites |  |
| 24 | elite\ai\elite_ultra | covenant | 3 |  | enemy | 7/10 (not in set 0) | dz_elites |  |
| 25 | elite\ai\elite_general | covenant | 2 |  | enemy/bound | 7/10 (not in set 0) | dz_elites |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, civilian_male_trooper, elite_aggressive, elite_berserk, elite_defensive, elite_m30_assassination, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_major, skirmisher_major, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, spartan_generic, spartan_aggressive, spartan_defensive, spartan_m10_start, spartan_no_armorlock, spartan_playfight, spartan_speed_5, spartan_speed_7, spartan_speed_8, spartan_speed_9, spartan_sprint, spartan_stealthy

## m20

- map m20.map, 804.5 MB
- character palette: 28 entries
- allied with the player: human, player
- zone sets 8, designer zones 27, dz_enhancer index 26

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 21 |  | enemy/vehicle/bound | 8/8 | - | elite_officer |
| 1 | grunt\ai\grunt | covenant | 59 |  | enemy/vehicle/bound | 8/8 | - | grunt_major |
| 2 | jackal\ai\jackal | covenant | 11 |  | enemy | 8/8 | - | jackal_major |
| 3 | jackal\ai\jackal_sniper | covenant | 2 |  | enemy | 8/8 | - |  |
| 4 | grunt\ai\grunt_heavy | covenant | 9 |  | enemy/bound | 8/8 | - |  |
| 5 | hunter\ai\hunter | covenant |  |  | - | 2/8 (not in set 0) | dz_hunter |  |
| 6 | spartans_ai\ai\spartan_carter | human |  |  | - | 0/8 (not in set 0) | - |  |
| 7 | spartans_ai\ai\spartan_emile | human | 1 |  | ally/boss | 1/8 (not in set 0) | dz_emile |  |
| 8 | spartans_ai\ai\spartan_jorge | human | 1 |  | ally/boss | 1/8 (not in set 0) | dz_jorge |  |
| 9 | spartans_female_ai\ai\spartan_kat | human | 1 |  | ally/boss | 7/8 | dz_kat |  |
| 10 | jackal\ai\skirmisher | covenant | 9 |  | enemy/bound | 8/8 | - | skirmisher_major |
| 11 | spartans_ai\ai\spartan_jun | human | 1 |  | ally/boss | 1/8 (not in set 0) | dz_jun |  |
| 12 | marine\ai\trooper | human | 40 |  | ally/vehicle | 8/8 | - |  |
| 13 | elite\ai\elite_specops | covenant | 2 |  | enemy/bound | 8/8 | - |  |
| 14 | elite\ai\elite_general | covenant | 1 |  | enemy | 8/8 | - |  |
| 15 | elite\ai\elite_ultra | covenant | 1 |  | enemy/bound | 8/8 | - |  |
| 16 | null\ai\null_human_flying | default | 3 |  | ally/boss/vehicle | 8/8 | - |  |
| 17 | null\ai\null_human_default | default | 1 |  | ally/boss/vehicle | 8/8 | - |  |
| 18 | null\ai\null_cov_flying | default | 11 |  | enemy/boss/vehicle | 8/8 | - |  |
| 19 | null\ai\null_cov_default | default | 3 |  | enemy/boss/vehicle | 8/8 | - |  |
| 20 | elite\ai\elite_jetpack | covenant | 2 |  | enemy/bound | 8/8 | - |  |
| 21 | elite\ai\elite_officer | covenant | 2 |  | enemy/bound | 8/8 | - | elite_ultra |
| 22 | jackal\ai\skirmisher_major | covenant | 2 |  | enemy/bound | 8/8 | - |  |
| 23 | elite\ai\elite_pilot | covenant |  |  | - | 8/8 | - |  |
| 24 | marine_female\ai\trooper_female | human | 3 |  | ally | 8/8 | - |  |
| 25 | jackal\ai\jackal_major | covenant | 2 |  | enemy | 8/8 | - |  |
| 26 | elite\ai\elite_pilot | covenant |  |  | - | 8/8 | - |  |
| 27 | elite\ai\named\elite_bob | covenant | 2 |  | enemy | 8/8 | - |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, elite_aggressive, elite_berserk, elite_defensive, elite_jetpack_jump, elite_jetpack_nojump, elite_m30_assassination, grunt_major, grunt_ultra, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, spartan_generic, spartan_aggressive, spartan_defensive, spartan_m10_start, spartan_no_armorlock, spartan_playfight, spartan_speed_5, spartan_speed_7, spartan_speed_8, spartan_speed_9, spartan_sprint, spartan_stealthy

## m30

- map m30.map, 746.1 MB
- character palette: 22 entries
- allied with the player: human, player
- zone sets 8, designer zones 9, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | grunt\ai\grunt | covenant | 128 |  | enemy/vehicle/bound | 8/8 | - | grunt_major |
| 1 | elite\ai\elite | covenant | 20 |  | enemy/bound | 8/8 | - | elite_officer |
| 2 | jackal\ai\jackal | covenant | 23 |  | enemy/bound | 8/8 | - | jackal_major |
| 3 | grunt\ai\grunt_heavy | covenant |  |  | - | 0/8 (not in set 0) | - |  |
| 4 | jackal\ai\skirmisher | covenant | 15 |  | enemy/bound | 8/8 | - | skirmisher_major |
| 5 | elite\ai\elite_officer | covenant | 4 |  | enemy | 8/8 | - | elite_ultra |
| 6 | mule\ai\mule | mule | 2 |  | enemy/boss | 4/8 | dz_mule |  |
| 7 | elite\ai\elite_ultra | covenant | 1 | 1 | enemy | 8/8 | - |  |
| 8 | spartans_ai\ai\spartan_jun | human | 1 |  | ally/boss | 8/8 | - |  |
| 9 | jackal\ai\jackal_sniper | covenant | 4 |  | enemy | 8/8 | - |  |
| 10 | hunter\ai\hunter | covenant | 2 |  | enemy/bound | 4/8 (not in set 0) | dz_hunter |  |
| 11 | elite\ai\elite_specops | covenant | 7 |  | enemy/bound | 8/8 | - |  |
| 12 | - | - |  |  | - |  |  |  |
| 13 | - | - |  |  | - |  |  |  |
| 14 | elite\ai\elite_jetpack | covenant | 7 |  | enemy | 3/8 (not in set 0) | dz_jetpack_elites |  |
| 15 | ambient_life\reach_moa\ai\reach_moa | default | 9 |  | ally | 3/8 (not in set 0) | dz_moas |  |
| 16 | engineer\ai\engineer | covenant |  |  | - | 0/8 (not in set 0) | - |  |
| 17 | civilian_male\ai\civilian_male_m30 | human | 12 |  | ally | 8/8 | - |  |
| 18 | elite\ai\elite_general | covenant | 2 |  | enemy/bound | 8/8 | - |  |
| 19 | grunt\ai\grunt_major | covenant | 0 |  | enemy/bound | 8/8 | - | grunt_ultra |
| 20 | null\ai\null_cov_flying | default | 1 |  | enemy/boss/vehicle | 8/8 | - |  |
| 21 | elite\ai\named\elite_bob | covenant | 3 |  | enemy | 8/8 | - |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, elite_aggressive, elite_berserk, elite_defensive, elite_jetpack_jump, elite_jetpack_nojump, elite_m30_assassination, grunt_ultra, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_major, skirmisher_major, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, trooper, spartan_generic, spartan_aggressive, spartan_defensive, spartan_m10_start, spartan_no_armorlock, spartan_playfight, spartan_speed_5, spartan_speed_7, spartan_speed_8, spartan_speed_9, spartan_sprint, spartan_stealthy

## m35

- map m35.map, 852.7 MB
- character palette: 27 entries
- allied with the player: human, player
- zone sets 11, designer zones 32, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | grunt\ai\grunt | covenant | 87 |  | enemy/vehicle/bound | 11/11 | - | grunt_major |
| 1 | elite\ai\elite | covenant | 31 |  | enemy/vehicle | 11/11 | - | elite_officer |
| 2 | marine\ai\trooper | human | 35 |  | ally/boss/vehicle/bound | 8/11 | dz_troopers |  |
| 3 | jackal\ai\skirmisher | covenant | 25 |  | enemy/bound | 11/11 | - | skirmisher_major |
| 4 | elite\ai\elite_officer | covenant | 8 |  | enemy | 11/11 | - | elite_ultra |
| 5 | elite\ai\elite_ultra | covenant | 1 |  | enemy | 11/11 | - |  |
| 6 | jackal\ai\jackal | covenant | 43 |  | enemy/bound | 11/11 | - | jackal_major |
| 7 | jackal\ai\jackal_sniper | covenant | 1 |  | enemy | 11/11 | - |  |
| 8 | hunter\ai\hunter | covenant | 2 |  | enemy | 2/11 (not in set 0) | dz_hunter |  |
| 9 | spartans_female_ai\ai\spartan_kat | human | 1 |  | ally/boss/bound | 7/11 | dz_kat |  |
| 10 | elite\ai\elite_general | covenant | 2 |  | enemy | 11/11 | - |  |
| 11 | bugger\ai\bugger | covenant | 8 |  | enemy | 2/11 (not in set 0) | dz_bugger | bugger_major |
| 12 | spartans_ai\ai\spartan_jorge | human | 1 |  | ally/boss/bound | 4/11 (not in set 0) | dz_jorge |  |
| 13 | spartans_ai\ai\spartan_carter | human |  |  | - | 0/11 (not in set 0) | dz_carter |  |
| 14 | spartans_ai\ai\spartan_emile | human |  |  | - | 0/11 (not in set 0) | dz_emile |  |
| 15 | grunt\ai\grunt_heavy | covenant | 27 |  | enemy/boss/vehicle | 11/11 | - |  |
| 16 | null\ai\null_human_flying | default | 17 |  | enemy/ally/boss/vehicle | 11/11 | - |  |
| 17 | null\ai\null_cov_default | default | 13 |  | enemy/boss/vehicle | 11/11 | - |  |
| 18 | null\ai\null_human_default | default | 6 |  | ally/boss | 11/11 | - |  |
| 19 | null\ai\null_cov_flying | default | 4 |  | enemy/boss/vehicle | 11/11 | - |  |
| 20 | elite\ai\elite_story | covenant | 1 |  | enemy | 11/11 | - |  |
| 21 | grunt\ai\grunt_specops | covenant | 7 |  | enemy | 11/11 | - |  |
| 22 | jackal\ai\skirmisher_commando | covenant | 2 |  | enemy | 11/11 | - |  |
| 23 | elite\ai\named\elite_bob | covenant | 3 |  | enemy | 11/11 | - |  |
| 24 | elite\ai\elite_pilot | covenant | 5 |  | enemy/boss/vehicle | 11/11 | - |  |
| 25 | grunt\ai\grunt_ultra | covenant | 23 |  | enemy/bound | 11/11 | - |  |
| 26 | engineer\ai\engineer | covenant | 1 |  | enemy | 1/11 (not in set 0) | dz_engineer |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, bugger_major, bugger_ultra, elite_aggressive, elite_berserk, elite_defensive, elite_m30_assassination, grunt_major, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_major, skirmisher_major, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, spartan_generic, spartan_aggressive, spartan_defensive, spartan_m10_start, spartan_no_armorlock, spartan_playfight, spartan_speed_5, spartan_speed_7, spartan_speed_8, spartan_speed_9, spartan_sprint, spartan_stealthy

## m45

- map m45.map, 908.8 MB
- character palette: 26 entries
- allied with the player: human, player
- zone sets 18, designer zones 32, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 17 | 1 | enemy/vehicle/bound | 8/18 (not in set 0) | dz_cov_elite | elite_officer |
| 1 | grunt\ai\grunt | covenant | 37 | 4 | enemy/vehicle/bound | 7/18 (not in set 0) | dz_cov_grunt | grunt_major |
| 2 | marine\ai\trooper | human | 21 |  | ally/bound | 8/18 (not in set 0) | dz_unsc_trooper |  |
| 3 | jackal\ai\jackal | covenant | 18 | 2 | enemy/bound | 7/18 (not in set 0) | dz_cov_jackal | jackal_major |
| 4 | jackal\ai\jackal_sniper | covenant | 4 |  | enemy/bound | 7/18 (not in set 0) | dz_cov_jackal |  |
| 5 | elite\ai\elite_general | covenant | 1 | 1 | enemy | 8/18 (not in set 0) | dz_cov_elite |  |
| 6 | spartans_ai\ai\spartan_jorge | human | 1 |  | ally/boss | 6/18 (not in set 0) | dz_unsc_jorge |  |
| 7 | spartans_ai\ai\spartan_carter | human | 1 |  | ally/boss | 4/18 (not in set 0) | dz_unsc_carter_kat |  |
| 8 | spartans_female_ai\ai\spartan_kat | human | 1 |  | ally/boss | 4/18 (not in set 0) | dz_unsc_carter_kat |  |
| 9 | marine\ai\trooper_pilot | human | 9 |  | ally | 5/18 (not in set 0) | dz_unsc_trooper_pilot |  |
| 10 | elite\ai\elite_officer | covenant | 4 |  | enemy | 8/18 (not in set 0) | dz_cov_elite | elite_ultra |
| 11 | elite\ai\elite_jetpack | covenant | 13 | 4 | enemy | 3/18 (not in set 0) | dz_cov_elite_jetpack |  |
| 12 | engineer\ai\engineer | covenant | 1 |  | enemy | 4/18 (not in set 0) | dz_area_corvettehangar |  |
| 13 | elite\ai\elite_specops | covenant | 3 |  | enemy | 1/18 (not in set 0) | dz_cov_elite_specops |  |
| 14 | null\ai\null_cov_default | default | 58 |  | enemy/boss/vehicle/bound | 18/18 | - |  |
| 15 | null\ai\null_cov_flying | default | 17 |  | enemy/boss/vehicle | 18/18 | - |  |
| 16 | null\ai\null_human_flying | default | 2 |  | enemy/boss/vehicle | 18/18 | - |  |
| 17 | null\ai\null_human_default | default | 20 |  | enemy/ally/boss/vehicle | 18/18 | - |  |
| 18 | null\ai\null_cov_flying_space | default | 90 |  | enemy/boss/vehicle | 18/18 | - |  |
| 19 | null\ai\null_human_flying_space | default | 21 |  | ally/boss/vehicle | 18/18 | - |  |
| 20 | elite\ai\elite_ultra | covenant | 6 | 1 | enemy | 8/18 (not in set 0) | dz_cov_elite |  |
| 21 | grunt\ai\grunt_ultra | covenant | 15 |  | enemy | 7/18 (not in set 0) | dz_cov_grunt |  |
| 22 | grunt\ai\grunt_heavy | covenant | 4 |  | enemy/vehicle | 7/18 (not in set 0) | dz_cov_grunt |  |
| 23 | marine_female\ai\trooper_female | human | 3 |  | ally/bound | 3/18 (not in set 0) | dz_unsc_trooper |  |
| 24 | elite\ai\named\elite_bob | covenant | 3 |  | enemy | 18/18 | - |  |
| 25 | marine\ai\trooper_sgt | human | 1 |  | ally/bound | 3/18 (not in set 0) | dz_unsc_trooper |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, elite_aggressive, elite_berserk, elite_defensive, elite_jetpack_jump, elite_jetpack_nojump, elite_m30_assassination, grunt_major, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_major, jackal_aggressive, jackal_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, spartan_generic, spartan_aggressive, spartan_defensive, spartan_m10_start, spartan_no_armorlock, spartan_playfight, spartan_speed_5, spartan_speed_7, spartan_speed_8, spartan_speed_9, spartan_sprint, spartan_stealthy

## m50

- map m50.map, 797.3 MB
- character palette: 29 entries
- allied with the player: human, player
- zone sets 7, designer zones 30, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | grunt\ai\grunt | covenant | 99 |  | enemy/boss/vehicle/bound | 6/7 | grunt | grunt_major |
| 1 | brute\ai\brute | covenant | 49 |  | enemy/vehicle/bound | 4/7 (not in set 0) | brute |  |
| 2 | brute\ai\brute_captain | covenant | 43 | 3 | enemy/bound | 4/7 (not in set 0) | brute |  |
| 3 | jackal\ai\jackal | covenant | 21 |  | enemy/bound | 3/7 (not in set 0) | jackal | jackal_major |
| 4 | grunt\ai\grunt_heavy | covenant | 21 |  | enemy/vehicle | 6/7 | grunt |  |
| 5 | jackal\ai\skirmisher | covenant | 12 |  | enemy/bound | 4/7 | skirmisher | skirmisher_major |
| 6 | jackal\ai\jackal_sniper | covenant | 2 |  | enemy | 3/7 (not in set 0) | jackal |  |
| 7 | brute\ai\brute_chieftain_armor | covenant | 1 |  | enemy | 4/7 (not in set 0) | brute |  |
| 8 | marine\ai\trooper | human | 65 |  | ally/boss/vehicle | 6/7 | trooper |  |
| 9 | marine\ai\trooper_odst_jetpack | human | 18 |  | ally | 1/7 (not in set 0) | jetpack_odst |  |
| 10 | null\ai\null_cov_flying | default | 37 |  | enemy/boss/vehicle | 7/7 | - |  |
| 11 | null\ai\null_cov_default | default | 4 |  | enemy/boss/vehicle | 7/7 | - |  |
| 12 | null\ai\null_human_flying | default | 10 |  | ally/boss/vehicle | 7/7 | - |  |
| 13 | brute\ai\brute_chieftain_weapon | covenant | 11 |  | enemy/bound | 4/7 (not in set 0) | brute |  |
| 14 | jackal\ai\skirmisher_commando | covenant |  |  | - | 4/7 | skirmisher |  |
| 15 | jackal\ai\jackal_major | covenant |  |  | - | 3/7 (not in set 0) | jackal |  |
| 16 | civilian_female\ai\civilian_female_m50 | human | 46 |  | ally | 6/7 | civilians |  |
| 17 | civilian_male\ai\civilian_male_m50 | human | 49 |  | ally | 6/7 | civilians |  |
| 18 | grunt\ai\grunt_major | covenant |  |  | - | 6/7 | grunt | grunt_ultra |
| 19 | grunt\ai\grunt_specops | covenant |  |  | - | 6/7 | grunt |  |
| 20 | grunt\ai\grunt_ultra | covenant |  |  | - | 6/7 | grunt |  |
| 21 | jackal\ai\skirmisher_champion | covenant |  |  | - | 4/7 | skirmisher |  |
| 22 | jackal\ai\skirmisher_major | covenant |  |  | - | 4/7 | skirmisher |  |
| 23 | jackal\ai\skirmisher_murmillone | covenant |  |  | - | 4/7 | skirmisher |  |
| 24 | marine\ai\trooper_sgt | human | 1 |  | ally | 6/7 | trooper |  |
| 25 | engineer\ai\engineer | covenant |  |  | - | 0/7 (not in set 0) | engineer |  |
| 26 | marine\ai\trooper_odst | human | 3 |  | ally | 1/7 (not in set 0) | jetpack_odst |  |
| 27 | marine_female\ai\trooper_female | human |  |  | - | 2/7 (not in set 0) | - |  |
| 28 | marine\ai\trooper_sgt | human | 1 |  | ally | 6/7 | - |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, brute_aggressive, brute_berserk, brute_defensive, civilian_male_trooper, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy

## m52

- map m52.map, 738.5 MB
- character palette: 25 entries
- allied with the player: human, player
- zone sets 7, designer zones 8, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 4 |  | enemy/bound | 5/7 (not in set 0) | gameplay | elite_officer |
| 1 | grunt\ai\grunt | covenant | 75 |  | enemy/vehicle/bound | 5/7 (not in set 0) | gameplay | grunt_major |
| 2 | jackal\ai\jackal | covenant | 16 |  | enemy/bound | 5/7 (not in set 0) | gameplay | jackal_major |
| 3 | brute\ai\brute | covenant | 17 |  | enemy/bound | 5/7 (not in set 0) | gameplay |  |
| 4 | bugger\ai\bugger | covenant | 14 |  | enemy | 1/7 (not in set 0) | ivory_tower | bugger_major |
| 5 | jackal\ai\jackal_sniper | covenant | 4 |  | enemy | 5/7 (not in set 0) | gameplay |  |
| 6 | hunter\ai\hunter | covenant | 6 |  | enemy | 2/7 (not in set 0) | hunter |  |
| 7 | grunt\ai\grunt_heavy | covenant | 16 |  | enemy/vehicle | 5/7 (not in set 0) | gameplay |  |
| 8 | brute\ai\brute_captain | covenant | 13 |  | enemy/bound | 5/7 (not in set 0) | gameplay |  |
| 9 | jackal\ai\skirmisher | covenant | 9 |  | enemy/bound | 5/7 (not in set 0) | gameplay | skirmisher_major |
| 10 | engineer\ai\engineer | covenant | 5 |  | enemy | 2/7 (not in set 0) | engineer |  |
| 11 | elite\ai\elite_ultra | covenant | 1 |  | enemy | 5/7 (not in set 0) | gameplay |  |
| 12 | elite\ai\elite_jetpack | covenant | 7 |  | enemy | 1/7 (not in set 0) | hospital |  |
| 13 | marine\ai\trooper | human | 57 |  | ally/boss/vehicle/bound | 5/7 (not in set 0) | gameplay |  |
| 14 | marine\ai\trooper_odst | human | 4 |  | ally/boss/bound | 5/7 (not in set 0) | gameplay |  |
| 15 | marine\ai\trooper_pilot_flying | human | 11 |  | ally/boss/vehicle | 7/7 | - |  |
| 16 | elite\ai\elite_officer | covenant | 2 |  | enemy/bound | 5/7 (not in set 0) | gameplay | elite_ultra |
| 17 | null\ai\null_cov_flying | default | 36 |  | enemy/boss/vehicle | 7/7 | - |  |
| 18 | null\ai\null_human_flying | default | 13 |  | ally/boss/vehicle | 7/7 | - |  |
| 19 | null\ai\null_cov_default | default | 15 |  | enemy/boss/vehicle | 7/7 | - |  |
| 20 | null\ai\null_human_default | default |  |  | - | 0/7 (not in set 0) | - |  |
| 21 | jackal\ai\skirmisher_commando | covenant |  |  | - | 0/7 (not in set 0) | - |  |
| 22 | marine_female\ai\trooper_female | human | 14 |  | ally | 7/7 | - |  |
| 23 | marine\ai\trooper_sgt | human | 5 |  | ally/vehicle | 7/7 | - |  |
| 24 | marine\ai\trooper_odst_buck | human | 6 |  | ally/boss/vehicle/bound | 7/7 | - |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, brute_aggressive, brute_berserk, brute_defensive, bugger_major, bugger_ultra, elite_aggressive, elite_berserk, elite_defensive, elite_jetpack_jump, elite_jetpack_nojump, elite_m30_assassination, grunt_major, grunt_ultra, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_major, skirmisher_major, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy

## m60

- map m60.map, 974.7 MB
- character palette: 27 entries
- allied with the player: human, player
- zone sets 13, designer zones 32, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 28 |  | enemy/vehicle | 9/13 (not in set 0) | gameplay | elite_officer |
| 1 | grunt\ai\grunt | covenant | 49 |  | enemy/vehicle/bound | 9/13 (not in set 0) | gameplay | grunt_major |
| 2 | jackal\ai\jackal | covenant | 13 |  | enemy | 9/13 (not in set 0) | gameplay | jackal_major |
| 3 | brute\ai\brute | covenant |  |  | - | 4/13 (not in set 0) | brute |  |
| 4 | jackal\ai\skirmisher | covenant | 4 |  | enemy | 9/13 (not in set 0) | gameplay | skirmisher_major |
| 5 | jackal\ai\jackal_sniper | covenant | 8 |  | enemy | 9/13 (not in set 0) | gameplay |  |
| 6 | hunter\ai\hunter | covenant | 1 |  | enemy/bound | 1/13 (not in set 0) | hunter |  |
| 7 | grunt\ai\grunt_heavy | covenant | 8 |  | enemy/vehicle | 9/13 (not in set 0) | gameplay |  |
| 8 | brute\ai\brute_captain | covenant |  |  | - | 4/13 (not in set 0) | brute |  |
| 9 | spartans_ai\ai\spartan_carter | human | 2 |  | ally/boss | 13/13 | - |  |
| 10 | spartans_ai\ai\spartan_emile | human | 2 |  | ally/boss | 13/13 | - |  |
| 11 | spartans_ai\ai\spartan_jun | human | 2 |  | ally/boss | 13/13 | - |  |
| 12 | elite\ai\elite_general | covenant | 8 |  | enemy | 9/13 (not in set 0) | gameplay |  |
| 13 | elite\ai\elite_jetpack | covenant |  |  | - | 1/13 (not in set 0) | jetpack_elite |  |
| 14 | elite\ai\elite_officer | covenant |  |  | - | 9/13 (not in set 0) | gameplay | elite_ultra |
| 15 | elite\ai\elite_specops | covenant | 4 | 2 | enemy | 9/13 (not in set 0) | gameplay |  |
| 16 | elite\ai\elite_ultra | covenant |  |  | - | 9/13 (not in set 0) | gameplay |  |
| 17 | marine\ai\trooper_pilot | human |  |  | - | 0/13 (not in set 0) | - |  |
| 18 | marine\ai\trooper | human | 6 |  | ally/vehicle | 13/13 | - |  |
| 19 | engineer\ai\engineer | covenant | 1 |  | enemy | 3/13 (not in set 0) | engineer |  |
| 20 | marine\ai\trooper_odst | human | 3 |  | ally | 13/13 | - |  |
| 21 | null\ai\null_cov_flying | default | 35 |  | enemy/boss/vehicle | 13/13 | - |  |
| 22 | null\ai\null_human_default | default | 4 |  | ally/boss/vehicle | 13/13 | - |  |
| 23 | null\ai\null_human_flying | default |  |  | - | 0/13 (not in set 0) | - |  |
| 24 | null\ai\null_cov_default | default | 2 |  | enemy/boss | 13/13 | - |  |
| 25 | jackal\ai\skirmisher_commando | covenant |  |  | - | 9/13 (not in set 0) | gameplay |  |
| 26 | elite\ai\named\elite_bob | covenant | 2 |  | enemy | 4/13 (not in set 0) | bob_elite |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, brute_aggressive, brute_berserk, brute_defensive, elite_aggressive, elite_berserk, elite_defensive, elite_jetpack_jump, elite_jetpack_nojump, elite_m30_assassination, grunt_major, grunt_ultra, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_major, skirmisher_major, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, spartan_generic, spartan_aggressive, spartan_defensive, spartan_m10_start, spartan_no_armorlock, spartan_playfight, spartan_speed_5, spartan_speed_7, spartan_speed_8, spartan_speed_9, spartan_sprint, spartan_stealthy

## m70

- map m70.map, 872.3 MB
- character palette: 40 entries
- allied with the player: human, player
- zone sets 13, designer zones 32, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | elite\ai\elite | covenant | 2 |  | enemy | 7/13 (not in set 0) | dz_elite | elite_officer |
| 1 | jackal\ai\jackal | covenant | 18 |  | enemy/bound | 11/13 (not in set 0) | dz_jackal_skirm | jackal_major |
| 2 | grunt\ai\grunt | covenant | 30 |  | enemy/vehicle/bound | 13/13 | - | grunt_major |
| 3 | jackal\ai\skirmisher | covenant | 7 |  | enemy | 11/13 (not in set 0) | dz_jackal_skirm | skirmisher_major |
| 4 | brute\ai\brute | covenant | 12 |  | enemy/vehicle/bound | 4/13 (not in set 0) | dz_brute |  |
| 5 | grunt\ai\grunt_heavy | covenant | 16 |  | enemy/bound | 13/13 | - |  |
| 6 | jackal\ai\jackal_sniper | covenant | 3 |  | enemy | 13/13 | - |  |
| 7 | hunter\ai\hunter | covenant | 2 |  | enemy | 2/13 (not in set 0) | dz_hunter |  |
| 8 | elite\ai\elite_officer | covenant | 4 |  | enemy/bound | 7/13 (not in set 0) | dz_elite | elite_ultra |
| 9 | spartans_ai\ai\spartan_emile | human | 2 |  | ally/boss | 13/13 | - |  |
| 10 | bugger\ai\bugger | covenant | 4 |  | enemy | 2/13 (not in set 0) | dz_bugger | bugger_major |
| 11 | elite\ai\elite_jetpack | covenant | 2 |  | enemy | 7/13 (not in set 0) | dz_elite |  |
| 12 | elite\ai\elite_general | covenant | 1 |  | enemy | 7/13 (not in set 0) | dz_elite |  |
| 13 | marine\ai\trooper_space | human | 26 |  | ally/bound | 13/13 | - |  |
| 14 | null\ai\null_cov_flying | default | 24 |  | enemy/boss/vehicle | 13/13 | - |  |
| 15 | null\ai\null_cov_default | default | 3 |  | enemy/boss/vehicle | 13/13 | - |  |
| 16 | null\ai\null_human_default | default | 4 |  | ally/boss/bound | 13/13 | - |  |
| 17 | null\ai\null_human_flying | default | 3 |  | enemy/ally/boss/vehicle | 13/13 | - |  |
| 18 | elite\ai\elite_story | covenant | 3 |  | enemy | 7/13 (not in set 0) | dz_elite |  |
| 19 | elite\ai\elite_specops | covenant | 1 |  | enemy | 7/13 (not in set 0) | dz_elite |  |
| 20 | brute\ai\brute_chieftain_armor | covenant |  |  | - | 4/13 (not in set 0) | dz_brute |  |
| 21 | brute\ai\brute_captain | covenant | 8 |  | enemy/vehicle/bound | 4/13 (not in set 0) | dz_brute |  |
| 22 | brute\ai\brute_chieftain_weapon | covenant | 3 |  | enemy/bound | 4/13 (not in set 0) | dz_brute |  |
| 23 | jackal\ai\skirmisher_commando | covenant |  |  | - | 11/13 (not in set 0) | dz_jackal_skirm |  |
| 24 | elite\ai\elite_ultra | covenant | 2 |  | enemy | 7/13 (not in set 0) | dz_elite |  |
| 25 | elite\ai\elite_story_unique | covenant | 1 |  | enemy | 13/13 | - |  |
| 26 | marine_female\ai\trooper_female | human | 2 |  | ally | 13/13 | - |  |
| 27 | grunt\ai\grunt_specops | covenant | 10 |  | enemy | 13/13 | - |  |
| 28 | grunt\ai\grunt_major | covenant | 10 |  | enemy/bound | 13/13 | - | grunt_ultra |
| 29 | marine\ai\trooper | human | 5 |  | ally | 13/13 | - |  |
| 30 | jackal\ai\jackal_major | covenant | 11 |  | enemy/bound | 11/13 (not in set 0) | dz_jackal_skirm |  |
| 31 | marine\ai\trooper_sgt | human | 1 |  | ally | 13/13 | - |  |
| 32 | engineer\ai\engineer | covenant | 0 | 1 | enemy | 1/13 (not in set 0) | dz_engineer |  |
| 33 | bugger\ai\bugger_ultra | covenant |  |  | - | 2/13 (not in set 0) | dz_bugger |  |
| 34 | bugger\ai\bugger_major | covenant | 8 |  | enemy | 2/13 (not in set 0) | dz_bugger | bugger_ultra |
| 35 | bugger\ai\bugger_captain | covenant | 2 |  | enemy | 2/13 (not in set 0) | dz_bugger | bugger_captain_major |
| 36 | bugger\ai\bugger_captain_major | covenant |  |  | - | 2/13 (not in set 0) | dz_bugger |  |
| 37 | jackal\ai\skirmisher_champion | covenant |  |  | - | 11/13 (not in set 0) | dz_jackal_skirm |  |
| 38 | jackal\ai\skirmisher_murmillone | covenant | 12 |  | enemy | 11/13 (not in set 0) | dz_jackal_skirm |  |
| 39 | elite\ai\named\elite_bob | covenant | 2 |  | enemy | 7/13 (not in set 0) | dz_elite |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, brute_aggressive, brute_berserk, brute_defensive, elite_aggressive, elite_berserk, elite_defensive, elite_jetpack_jump, elite_jetpack_nojump, elite_m30_assassination, grunt_ultra, grunt_aggressive, grunt_defensive, grunt_kamikaze, skirmisher_major, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive, m60_no_crouch, marine_fireteam_regroup, trooper_aggressive, trooper_defensive, trooper_stealthy, spartan_generic, spartan_aggressive, spartan_defensive, spartan_m10_start, spartan_no_armorlock, spartan_playfight, spartan_speed_5, spartan_speed_7, spartan_speed_8, spartan_speed_9, spartan_sprint, spartan_stealthy

## m70_bonus

- map m70_bonus.map, 532.4 MB
- character palette: 24 entries
- allied with the player: human, player
- zone sets 2, designer zones 0, dz_enhancer NONE

| # | character | team | Normal | Legendary (extra) | side | resident sets | designer zones | major |
|---|---|---|---|---|---|---|---|---|
| 0 | hunter\ai\hunter | covenant |  |  | - | 2/2 | - |  |
| 1 | brute\ai\brute | covenant |  |  | - | 2/2 | - |  |
| 2 | brute\ai\brute_captain | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 3 | brute\ai\brute_chieftain_armor | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 4 | brute\ai\brute_chieftain_weapon | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 5 | elite\ai\elite | covenant | 32 |  | enemy/vehicle | 2/2 | - | elite_officer |
| 6 | elite\ai\elite_general | covenant | 24 |  | enemy | 2/2 | - |  |
| 7 | elite\ai\elite_jetpack | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 8 | elite\ai\elite_officer | covenant | 24 |  | enemy | 2/2 | - | elite_ultra |
| 9 | elite\ai\elite_specops | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 10 | elite\ai\elite_ultra | covenant | 24 |  | enemy | 2/2 | - |  |
| 11 | engineer\ai\engineer | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 12 | grunt\ai\grunt | covenant | 24 |  | enemy | 2/2 | - | grunt_major |
| 13 | grunt\ai\grunt_heavy | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 14 | jackal\ai\jackal | covenant |  |  | - | 2/2 | - | jackal_major |
| 15 | jackal\ai\jackal_sniper | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 16 | jackal\ai\skirmisher | covenant |  |  | - | 0/2 (not in set 0) | - | skirmisher_major |
| 17 | jackal\ai\skirmisher_champion | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 18 | jackal\ai\skirmisher_commando | covenant |  |  | - | 0/2 (not in set 0) | - |  |
| 19 | null\ai\null_cov_default | default |  |  | - | 0/2 (not in set 0) | - |  |
| 20 | null\ai\null_cov_flying | default | 16 |  | enemy/boss/vehicle | 2/2 | - |  |
| 21 | bugger\ai\bugger | covenant |  |  | - | 0/2 (not in set 0) | - | bugger_major |
| 22 | mule\ai\mule | mule |  |  | - | 0/2 (not in set 0) | - |  |
| 23 | elite\ai\named\elite_bob | covenant | 24 |  | enemy | 1/2 | - |  |

In the cache, not in the palette: generic, generic_turret, generic_combat_cue_low, generic_firefight_phantom, generic_long_vision, generic_long_vision_m20, generic_m20_flak, generic_m20_rocket, generic_m35_railride, generic_m45_rocket, generic_m52_long_shoot, generic_m70_lower_ammo, generic_m70_phantom, generic_night_vision, generic_playfight, generic_shooting_dangerous, generic_space_vision, generic_turret_short_vision, brute_aggressive, brute_berserk, brute_defensive, bugger_major, bugger_ultra, elite_aggressive, elite_berserk, elite_defensive, elite_jetpack_jump, elite_jetpack_nojump, elite_m30_assassination, grunt_major, grunt_ultra, grunt_aggressive, grunt_defensive, grunt_kamikaze, jackal_major, skirmisher_major, jackal_aggressive, jackal_defensive, skirmisher_aggressive, skirmisher_defensive

