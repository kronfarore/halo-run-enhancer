# C1 Storm Rifle into Halo 2 -- step 4a (yardstick), 2026-12-03

Halo 4 = H4EK `rifle\storm_assault_carbine\storm_assault_carbine` (h3_weapon_values --kit h4). Halo 2 = H2EK. Ratios:
balance_port.py ("Storm Rifle" <yardstick> "Halo 4" "Halo 2"; one run per candidate, scratch copies). Time to kill:
`python h2_st_ttk_4a.py` -- legendary, body shots, Halo 2's 30 Hz reset rule, heat draining every tick (Halo 2 has BOTH
losses, so Halo 4's heat carries as it stands: no Halo 1 one-loss fit).

## Halo 4's own numbers (= Original)

8 a bolt plasma_fast, 10/s (the reset rule fires 10/s: k 1.000), heat 0.09 a bolt, loss 0.55/s, 0.3/s overheated, recovery
0.1, threshold 1, warning 0.8, battery 0.006 (167 bolts), 50 wu/s, range 100, error 0.5 -> 2.75 (min 0), aim: the first
struct 2/25 + 5/25, the MODE block 5/15 + 10/20 (Halo 1 read the mode block), no zoom, melee = the shared strike_melee.
Overheats on bolt 27 at 2.6 s (heat x0.93: 33, x1.07: 23), vent 3.0 s. Halo 4 has no misfire. The manual vent (reload)
has no Halo 2 twin: the overheat is the vent (B3).

## The candidates

| | Elite | Brute | Grunt | Jackal | overheat | what it is |
|---|---|---|---|---|---|---|
| **Halo 4 own (Original)** | 19 / 1.8 s | 32 / 6.1 s | 5 / 0.4 s | 8 / 0.7 s | 27 @ 2.6 s | 80 dps |
| **Plasma Pistol ratio (Halo 1's pick)** | 38 / 3.7 s | 63 / 9.2 s | 10 / 0.9 s | 15 / 1.4 s | 38 @ 3.7 s (49 / 31) | 4 a bolt: 40 dps |
| Twin: Halo 2 Plasma Rifle round | 20 / 1.9 s | 50 / 7.9 s | 4 / 0.3 s | 6 / 0.5 s | 27 @ 2.6 s | no ratio: Halo 2's PR bolt (10 plasma_slow, 14 wu/s, range 40) |
| Needler ratio | 19 / 3.0 s | 32 / 5.2 s | 5 / 0.7 s | 8 / 1.2 s | never | no damage / heat row in Halo 4: rate 10 -> 6.67 (fires 6/s) |
| Carbine ratio | 18 / 3.4 s | 29 / 5.6 s | 5 / 0.8 s | 7 / 1.2 s | never | rate 5/s, speed 6.7 wu/s, range 16: degenerate (a near-hitscan rifle) |
| Sentinel Beam ratio | 19 / 16 s | 32 / 27 s | 5 / 0.4 s | 8 / 5.4 s | 6 @ 0.5 s | heat x2.86: degenerate (a beam's heat on a bolt gun) |
| *peer: Plasma Rifle* | 20 / 2.6 s | 50 / 9.3 s | 4 / 0.5 s | 6 / 0.7 s | 26 @ 3.4 s | 6 -> 9/s (fires 6), 10 plasma_slow |
| *peer: Brute Plasma Rifle* | 20 / 4.8 s | 50 / 13.5 s | 4 / 0.4 s | 6 / 0.6 s | 16 @ 1.6 s | |
| *peer: SMG* | 32 / 2.1 s | 106 / 8.9 s | 9 / 0.5 s | 13 / 0.8 s | magazine 60 | |
| *peer: Needler (no combine)* | 199 / 32 s | 500 / 80 s | 40 / 6.1 s | 60 / 8.7 s | magazine 30 | |

## The Plasma Pistol ratio, row by row (Halo 4 PP -> Halo 2 PP)

| row | Halo 4 storm | ratio | Balanced |
|---|---|---|---|
| damage | 8 | 14 -> 7 (x0.5) | **4** (lower 2.29) |
| rate | 10 | none: both pistols are tapped (Halo 2's reads 0) | 10 (Halo 4's) |
| heat a bolt | 0.09 | 0.18 -> 0.16 (x0.889) | 0.08 |
| losses | 0.55 / 0.3 | x1 / x1 | 0.55 / 0.3 |
| recovery | 0.1 | x1 | 0.1 |
| battery | 0.006 (167) | 0.02 -> 0.004 (x0.2: 833 bolts, degenerate) | 0.006 (Halo 4's, B5's rule) |
| speed | 50 | 20 -> 11 (x0.55) | 27.5 (one speed: Halo 4's bolt has no change) |
| range | 100 | 40 -> 40 | 100 |
| autoaim | mode 5 / 15 | 4/20 -> 6/12 | 7.5 / 9 |
| magnetism | mode 10 / 20 | 8/20 -> 9/16 | 11.25 / 16 |
| error | 0.5 -> 2.75 | Halo 2's PP has no cone: no ratio | Halo 4's own |
| misfire | none | Halo 4 0, Halo 2 PP 0.9 / 0.5 -> the CONVENTION rule adopts Halo 2's | 0.9 / 0.5 (the PR: 0.9 / 0.25) |
| firing noise | 4 | 4 -> 2 | 2 (Halo 2's quiet) |
| melee | strike_melee | Halo 2's strike_melee | 20 - 60 |

## What Halo 2 changes about Halo 1's pick

In Halo 1 the Plasma Pistol ratio made the bolt STRONGER (x1.29: 10.3). In Halo 2 it HALVES it: Halo 2's uncharged pistol
bolt (7) is half Halo 4's (14). The Storm Rifle then kills an Elite in 3.7 s -- slower than every Halo 2 automatic (Plasma
Rifle 2.6 s, SMG 2.1 s), 9.2 s on a Brute (the PR's 9.3: plasma_fast's x1 on Brute flesh against the PR's x0.5). Its heat,
speed, range and aim rows are all real ratios, though. Halo 2's Plasma Rifle -- the role twin Halo 4 lacks -- gives no
ratio, only its own bolt: a Storm Rifle that is Halo 2's PR at 10/s (Elite 1.9 s, Brute 7.9 s). Needler, Carbine and
Sentinel Beam each leave the damage at Halo 4's own and bend the rate (6/s, 5/s) or the heat (overheat on bolt 6).

## Materials

Halo 4's bolt is plasma_fast; Halo 2 has a plasma_fast group (shields x1, Elite armour x1, Brute flesh x1, Jackal shield
x0.5). The pistol and the PR are plasma_slow (shields x1.5, Elite armour x0.35, Brute flesh x0.5). Proposed: plasma_fast
(Halo 4's group by name, B3 / B7's choice).

## The user's pick (2026-12-03)

**Plasma Pistol rows, damage by 1.5 pistols (x0.75): 6 a bolt plasma_fast; NO misfire (Halo 4's).** The user asked how
1.5 Plasma Pistols as the damage ratio would look: 60 dps -> Elite 25 / 2.4 s, Brute 42 / 7.1 s, Grunt 7 / 0.6 s, Jackal
10 / 0.9 s (between Halo 2's Plasma Rifle and SMG); plasma_slow at 6 would give Elite 3.3 s / Brute 14.4 s. Every other
row = the Plasma Pistol ratio: heat 0.08 (overheat bolt 38 at 3.7 s; x0.93 49, x1.07 31), losses 0.55 / 0.3, recovery
0.1, vent 3.0 s, battery Halo 4's 0.006 (167), speed 27.5, range 100, autoaim 7.5 / 9, magnetism 11.25 / 16, error Halo
4's 0.5 -> 2.75, firing noise 2, rate 10 (Halo 4's; fires 10/s, k 1.000). Original = Halo 4's own numbers (aim from the
mode block 5 / 15, 10 / 20).
