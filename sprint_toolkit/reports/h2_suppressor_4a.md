# C2 Suppressor into Halo 2 -- step 4a (yardstick), 2026-12-08

Halo 4 = H4EK `rifle\storm_forerunner_smg\storm_forerunner_smg` (h3_weapon_values --kit h4). Halo 2 = H2EK. Ratios:
balance_port.py (Suppressor; the SMG chain `--hop "Assault Rifle:Halo 4>Halo 3" --hop "SMG:Halo 3>Halo 2"`; Needler and
Sentinel Beam direct Halo 4 > Halo 2; one run per candidate, scratch copies). Time to kill: `python -u h2_su_ttk_4a.py` --
legendary, body shots, Halo 2's 30 Hz reset rule (15/s = a shot every 2 ticks: fires 15/s), a reload whenever the
magazine empties.

## Halo 4's own numbers (= Original)

6.25 a round plasma_fast, 15/s, magazine 48 (192 initial / 336 max), reload_empty 68 frames (2.27 s), bolt 60 -> 15 wu/s
(decelerating), range 100, gravity 0, error 0 / 0.5 -> 3 (bloom decay 0.6), fire recovery 0.133, aim: first struct 8/26 +
8/26, the MODE block 7.5/15 + 10/20 (Halo 1 and C1 read the mode block), no zoom, melee the shared strike_melee.

## The candidates (time to kill: rounds / seconds)

| | Elite | Brute | Grunt | Jackal | rows |
|---|---|---|---|---|---|
| **Halo 4 own (Original)** | 24 / 1.53 | 40 / 2.6 | 7 / 0.4 | 10 / 0.6 | 94 dps |
| **SMG chain (provisional)** | 26 / 1.67 | 43 / 2.8 | 7 / 0.4 | 11 / 0.67 | 5.94 a round (x0.95), 15/s (x1), mag 48 (x1), reload 1.93 s, bolt 3.2 -> 0.8 (x0.0533: DEGENERATE), range 40, cone 1 / 0.27 -> 3.75 (minimum above the cone: BROKEN) |
| **chain + the SAW's two re-checks** | 26 / 1.67 | 43 / 2.8 | 7 / 0.4 | 11 / 0.67 | bolt by the sibling 60/1500 x 400 = 16 -> 4; cone = Halo 4's x 1.25 = 0 / 0.625 -> 3.75 |
| same, the SMG's bullet_slow | 26 / 1.67 | 85 / 7.9 | 7 / 0.4 | 11 / 0.67 | Brute flesh x0.5 |
| Needler ratio | 24 / 2.3 | 40 / 3.9 | 7 / 0.6 | 10 / 0.9 | no damage row in Halo 4 (own 6.25); 15 -> 10/s; mag 65; bolt 32.7 -> 8.2; range 96; cone 0.5 / 1 -> 1.5 |
| Sentinel Beam ratio | 24 / 1.53 | 40 / 2.6 | 7 / 0.4 | 10 / 0.6 | degenerate: a battery beam (no damage / magazine row), range x0.25 (25) |
| *peer: SMG* | 32 / 2.07 | 106 / 8.9 | 9 / 0.53 | 13 / 0.8 | 4.75 bullet_slow, 15/s, mag 60, reload 2.0, 400 wu/s, cone 1 -> 2.75 |
| *peer: Plasma Rifle* | 20 / 2.6 | 50 / 9.3 | 4 / 0.47 | 6 / 0.73 | 10 plasma_slow, fires 6/s, heat, 14 wu/s |
| *peer: Needler (no combine)* | 199 / 32 | 500 / 80 | 40 / 6.1 | 60 / 8.7 | 1 a needle |
| *peer: SAW (port, Balanced)* | 22 / 1.4 | 71 / 4.7 | 6 / 0.33 | 9 / 0.53 | 7.125 bullet_slow, fires 15/s, mag 72, 80 wu/s, cone 0 / 0.375 -> 3.44 |

## The SMG chain, row by row (H4 AR > H3 AR, H3 SMG > H2 SMG)

| row | Halo 4 | legs | chain | note |
|---|---|---|---|---|
| damage | 6.25 | 7.5/7.5, 5/4.75 | x0.95 -> **5.94** | |
| rate | 15 | 10/10, 15/15 | x1 -> **15** (fires 15/s) | |
| magazine | 48 | 32/32, 60/60 | x1 -> **48** | |
| ammo initial / max | 192 / 288 | 160/96, 180/180 ; 224/352 | 115 / 453 | the SAW kept its chain's (130 / 339) |
| reload | 68 f | 58/68, 50/50 | x0.853 -> **58 f, 1.93 s** | the SAW's reload_mult rule |
| speed | 60 -> 15 | 1500/80, 400/400 | x0.0533 -> 3.2 -> 0.8 | DEGENERATE (Halo 3's AR is 5x slower than its SMG). SAW re-check: **16 -> 4** |
| range | 100 | 100/40, 40/40 | x0.4 -> **40** | |
| cone min | 0 | 0/0.1, 0.25/1 | no ratio -> 1 | lands ABOVE the cone. SAW re-check: Halo 4's x 1.25 = **0 / 0.625 -> 3.75** |
| cone | 0.5 -> 3 | 0.15/0.1, 1.25/1 ; 2.4/3, 2.75/2.75 | 0.27 -> 3.75 | |
| autoaim (mode) | 7.5 / 15 | x1.2 / x0.9375 | **9 / 14.06** | |
| magnetism (mode) | 10 / 20 | x1 / x1.25 | **10 / 25** | |
| firing noise | 4 | | **2** | Halo 2's quiet |
| melee | strike_melee 70 | | **20 - 60** | Halo 2's strike_melee |
| fire recovery | 0.133 | 0.067/0, 0/0 | 0 | |

## What Halo 2 changes about Halo 1's pick

Halo 1 picked the Assault Rifle, which Halo 2 lacks; the chain through Halo 3 reaches Halo 2's SMG and its damage, rate and
magazine rows are real and close to x1 (the Suppressor stays a Forerunner SMG: 5.94 x 15/s). Two rows break exactly as
they did on the SAW (same chain): the speed and the minimum error. The damage GROUP is not a ratio: Halo 4's plasma_fast
is x1 on Brute flesh where the SMG's bullet_slow is x0.5 -- a Brute in 2.8 s against the SMG's 8.9 s and the SAW's 4.7 s.
The Storm Rifle kept Halo 4's group (plasma_fast).

## The pick

**User, 2026-12-08: the SMG chain, the cone by the SAW's rule, Halo 4's damage group (plasma_fast) kept, Halo 4's OWN
bolt speed.** Balanced = 5.94 a round plasma_fast, 15/s, magazine 48, reload x0.853 (58 f, 1.93 s), ammo 115 / 453 (the
chain's, as the SAW), bolt 60 -> 15 wu/s over 0..2.5 wu then 15 (Halo 4's; Halo 2 has the acceleration range natively,
B5), range 40, cone 0 / 0.625 -> 3.75 (Halo 4's x 1.25), autoaim 9 / 14.06, magnetism 10 / 25 (the mode block x the chain),
firing noise 2, melee 20 - 60. Elite 26 / 1.67 s, Brute 43 / 2.8 s, Grunt 7 / 0.4 s, Jackal 11 / 0.67 s.

THE SPEED RE-CHECK (second question, user): the SAW's sibling rule (Halo 4's / its AR x the H2 SMG) gave 16 -> 4 wu/s --
degenerate for a hardlight shard against Halo 4's near-hitscan AR (1500), slower than Halo 2's needle (6). Halo 4's own
shard: 60 -> 15 within 2.5 wu, then 15 (about Halo 2's Plasma Rifle bolt, 14). Halo 1's user kept Halo 4's speed too.
