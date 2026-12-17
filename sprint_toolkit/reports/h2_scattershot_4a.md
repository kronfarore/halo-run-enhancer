# Halo 2 Scattershot (C5) -- step 4a, the yardstick (2026-12-17)

Script: `python -u h2_ss_ttk_4a.py` (full output: `reports/h2_scattershot_4a.txt`; legendary, body shots, EVERY PELLET
hitting, shield first, reloads counted; a recovery-paced shot = 1 / recovery).

Halo 4 (H4EK, `h3_weapon_values --kit h4`): ONE latch trigger, recovery 0.5 s. The BARREL fires 6 shards (projectiles
per shot 6, a random 4 -> 7 deg cone; no conical spread on the shard), 12 bullet_slow a shard, no falloff, 75 -> 10 wu/s,
a 0.15-0.5 s fuse from the muzzle (a free shard dies at ~3.2-6.7 wu; range 26 is only a cap), shards BOUNCE off the world
and stick in units; 6 stuck in one target within 0.1 s SUPER-DETONATE (250 attached + 40 area). Magazine 5 (15 / 20),
loaded one shell at a time (FP enter 14 fr, 21 fr a shell, chamber 39). Aim (mode) 6/7 12/6.5. Melee strike_melee 70.
Halo 4's Shotgun: 15 x 10.5 (3 deg grid on the projectile), 1.0 s, 6 (18 / 24), 480 wu/s, range 6.5, 16 fr a shell.
Halo 4's Energy Sword: dash_melee 250.

## Candidates

| set | shards x damage | a shot | pace | dps | mag (ammo) | a shell | cone | Elite | Brute | Grunt | Jackal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Halo 4 own (Original) | 6 x 12 | 72 | 0.5 s | 144 | 5 (15/20) | 0.70 s | 4-7 | 3 / 1.0 s | 7 / 6.0 s (reload) | 1 | 1 |
| **Shotgun ratio (prov., H1's pick)** | 6 x 12.57 | 75.4 | 0.5 s | 151 | 10 (30/40) | 0.525 s | 10.7-23.3 | 2 / 0.5 s | 7 / 3.0 s | 1 | 1 |
| Shotgun ratio, plain pellet count | 4 x 18.86 | 75.4 | 0.5 s | 151 | 10 (30/40) | 0.525 s | 10.7-23.3 | 2 / 0.5 s | 7 / 3.0 s | 1 | 1 |
| Energy Blade ratio (alt.) | 6 x 7.2 | 43.2 | 0.5 s | 86 | 5 (15/20) | 0.70 s | 4-7 | 4 / 1.5 s | 12 / 11.5 s | 1 | 2 / 0.5 s |

Shotgun ratio = H2 Shotgun x Scattershot / H4 Shotgun: a shot 165 x 72/157.5; recovery 1.0 x 0.5/1.0; magazine 12 x 5/6,
ammo 36/48 x 15/18, 20/24; a shell 0.4 s x 21/16 fr; cone H2 8-10 x 4/3, 7/3 (Halo 4's shotgun spreads on the
projectile's 3 deg grid, its barrel error is 0); aim ranges H2 6 / 1 x 7/5.5, 6.5/5.5 (angles 8 / 40 kept); melee the
H2 Shotgun's (strike_melee on both Halo 4 sides). Speed 120 x 75/480 = 18.75 wu/s DEGENERATE (it would crawl): Halo 4's
own 75 -> 10 and fuse in every row (C2's rule: a decelerating projectile keeps its own curve). Energy Blade ratio =
damage only (dash_melee 150 / 250 = 0.6): nothing else has a twin.

## Halo 2 peers

| weapon | pellets x damage | a shot | pace | dps | mag (ammo) | a shell | speed / range | cone | Elite | Brute | Grunt | Jackal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Shotgun | 10 x 16.5 (lower 5) | 165 | 1.0 s | 165 | 12 (36/48) | 0.40 s | 120 / 8 | 8-10 (min 4) | 1 | 4 / 3.0 s | 1 | 1 |
| Energy Blade | lunge 150 melee | | | | | | | | 1 lunge | 2 | 1 | 1 |
| Mauler port (Original) | 15 x 7 | 105 | 0.75 s | 140 | 5 (10/25) | | 480 / 8 | 10-12 | 2 / 0.75 s | 5 / 3.0 s | 1 | 1 |
| **Mauler port (Balanced)** | 10 x 11.55 | 115.5 | 0.75 s | 154 | 10 (20/50) | | 120 / 10.7 | 10-12 | 2 / 0.75 s | 5 / 3.0 s | 1 | 1 |

Scattershot (Shotgun ratio) vs Mauler (Balanced): near the same dps (151 vs 154) and the same Elite (2 shots), but the
Scattershot fires every 0.5 s at 75 a shot with Halo 4's 6 bouncing shards dying by ~6.7 wu, the Mauler every 0.75 s at
115 a shot out to 10.7 wu; the Brute takes 7 shots against 5.

## Questions with the pick

1. Yardstick: Shotgun ratio (provisional) / Energy Blade ratio / Halo 4's own.
2. Shards: 6 (Halo 4's, the damage carries the ratio) or the plain count ratio 4.
3. Cone: the ratio's 10.7-23.3 or Halo 4's own 4-7.
4. The SUPER DETONATION (Halo 4: 6 stuck within 0.1 s -> 250 + 40 area): port it? Halo 1 did (user). In Halo 2 the count
   is the projectile's field (wanted - 1); a PLAYER's supercombine needs the enhancer's player-gate option (B2).
