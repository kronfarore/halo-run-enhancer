# Halo 2 Boltshot (C3) -- step 4a, the yardstick (2026-12-13)

Script: `python -u h2_bs_ttk_4a.py` (legendary, body shots, every pellet hitting, shield first, reloads counted; the
bolt under Halo 2's 30 Hz reset rule, the blast a derived pace = charge + the overheat's vent).

Halo 4 (H4EK): ONE latch-autofire trigger (trigger 1 'secondary' has no barrels). Tap = barrel 0, the BOLT. Charge 0.6 s
(held 0.8 s, then it DISCHARGES) = barrel 1, the BLAST: one projectile, conical spread 5 x 3 (3.5 deg) = 15 pellets,
5 rounds a blast, heat 1.0 = an overheat after every blast (vent 1.8 s).

## The bolt (tap)

| set | damage | rate (fires) | dps | mag | speed | range | error | Elite | Brute | Grunt | Jackal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Halo 4 own (Original) | 7.5 bullet_slow | 10/s | 75 | 10 | 2700 | 40 | 0.4-2 | 20 / 3.5 s | 67 / 16.2 s | 6 / 0.5 s | 8 / 0.7 s |
| **Magnum ratio (prov.)** | 4.0 | 20/s (15) | 60 | 15 | 360 | 40 (6.4 degenerate) | 0.67-1.71 | 38 / 5.5 s | 125 / 20.3 s | 10 / 0.6 s | 15 / 0.9 s |
| Plasma Pistol ratio (alt.) | 3.75 | 20/s (15) | 56 | 10 (kept) | 1485 | 40 | 0 | 40 / 7.5 s | 134 / 30.1 s | 11 / 2.3 s | 16 / 2.6 s |
| H2 Magnum (peer) | 8 | 10/s | 80 | 12 | 400 | 40 | 0.25-1.5 | 19 / 3.3 s | 63 / 13.5 s | 5 / 0.4 s | 8 / 0.7 s |
| H2 Plasma Pistol bolt (peer) | 7 plasma_slow | 20/s | 140 | heat | 11 | 40 | 0 | 29 / 7.6 s | 72 / 24.0 s | 6 / 0.3 s | 9 / 2.5 s |

## The blast (charged)

| set | pellets | speed | range | cone | charge | cycle | Elite | Brute | Grunt / Jackal |
|---|---|---|---|---|---|---|---|---|---|
| Halo 4 own (Original) | 15 x 10 (6 at 4 wu) | 480 | 5.5 | 3.5 grid | 0.6 | 2.4 s | 1 / 0.6 s | 4 / 7.8 s | 1 |
| **Shotgun ratio (prov.)** | 10 x 15.7 (10 at 8.5 wu) | 120 | 6.8 | 9.3-11.7 | 0.6 kept | 2.4 s | 1 / 0.6 s | 4 / 7.8 s | 1 |
| PP pair (alt.) | 15 x 10 (damage ratio degenerate) | 200 | 5.5 | 3.5 | 0.45 | 2.25 s | 1 / 0.45 s | 4 / 7.2 s | 1 |
| H2 Shotgun (peer) | 10 x 16.5 | 120 | 8 | 8-10 | - | 1.0 s | 1 | 4 / 3.0 s | 1 |
| Mauler port (peer, Bal.) | 10 x 11.55 | 120 | 10.7 | | - | 0.75 s | 2 / 0.75 s | 5 / 3.0 s | 1 |
| H2 PP overcharge (peer) | 1 emp (x500 on shields) | 5 homing | 40 | | 0.6 | | strips the shield | 0 | 0 |

Notes: the PP pair cannot ratio the blast's damage (Halo 4's charged bolt is 200 emp + a 36 aoe, Halo 2's 1 emp: a shield
stripper, not a pellet blast). What it does give: the charge 0.6 x 0.6/0.8 = 0.45 s, the vent x1, the speed 480 x 5/12.
No yardstick charges on the per-mode route: 0.6 kept (= Halo 2's Plasma Pistol's own 0.6). Magazine 15 under the Magnum
ratio: 7 rounds a blast keeps Halo 4's two blasts a magazine (Halo 1's pick).
