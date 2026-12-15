# Halo 2 LightRifle (C4) -- step 4a, the yardstick (2026-12-15)

Script: `python -u h2_lr_ttk_4a.py` (full output: `reports/h2_lightrifle_4a.txt`; legendary, body shots, every round
hitting, shield first, reloads counted, Halo 2's 30 Hz reset rule). "Rounds" in the scoped table = SHOTS (each costs 3).

## The mode switch, read from the bytes (point 1)

Halo 4 storm_forerunner_rifle: ONE trigger, `latch-zoom`, primary barrel 0 / secondary barrel 1.
- barrel 0 (unzoomed): 30/s, shots per fire 3, recovery 0.3, 1 round a shot, 5.333 plasma_fast, error 0.15 flat.
- barrel 1 (zoomed): 2.5/s, shots per fire 1, recovery 0.4, **3 rounds a shot**, `_combined` 23.5 plasma_fast, error 0.15-0.5.

Halo 2 (H2EK, all 80 .weapon tags scanned): `latch-zoom` exists with BOTH barrel indices.
- Battle Rifle: latch-zoom, primary 0 / secondary 0 (one barrel: no switch).
- Covenant Carbine: latch-zoom, primary 1 / secondary 1 (barrel 0 = an unused 2-shot burst; no switch).
- **Sentinel Enforcer rocket: latch-zoom, primary 0 (a 16-rocket volley) / secondary 1 (single)** -- Bungie authored a
  zoom-switched pair once, on an AI weapon. No stock PLAYER weapon proves the switch; the engine side is unverified
  until a boot. Boot 1 (Original) settles it: zoomed must fire barrel 1 (one shot, 3 rounds off the counter).
  Fallback if it does not: the burst only (Halo 1's option A).

## The burst (Halo 2 vs Halo 4, point 2)

Halo 2's BR burst is `shots per fire 3` at the barrel rate 15/s + recovery 0.26 (cycle 2/15 + 0.26 = 0.393 s); Halo 4's
is the same mechanism at 30/s (every tick) + 0.3 (0.367 s). Not Halo 1's charge + spew time. A probe measures it.

## The burst (unzoomed, barrel 0)

| set | damage / round | pace | dps | mag | speed / range | error | Elite | Brute | Grunt | Jackal |
|---|---|---|---|---|---|---|---|---|---|---|
| Halo 4 own (Original) | 5.33 plasma_fast | 3 @30/s + 0.30 = 0.367 s | 43.6 | 36 | 3000 / 250 | 0.15 | 29 / 3.33 s | 47 / 7.67 s | 8 / 0.77 s | 12 / 1.17 s |
| **BR ratio (prov.)** | 5.49 (x6/5.83) | 3 @15/s + 0.26 = 0.393 s | 41.8 | 36 | 400 / 40 | 0.3 | 28 / 3.6 s | 46 / 7.83 s | 8 / 0.87 s | 11 / 1.27 s |
| Magnum ratio (alt., H1 pick) | 2.84 bullet_slow | 3 @30/s + 0.15 | 39.4 | 54 | 400 / 40 | 0.25 | 53 / 4.0 s | 176 / 20.4 s | 15 / 1.0 s | 22 / 1.63 s |
| Carbine ratio (alt.) | 5.87 plasma_fast | 3 @30/s + 0.21 | 63.6 | 36 | 400 / 40 | 0.3 | 26 / 2.43 s | 43 / 6.4 s | 7 / 0.6 s | 11 / 0.93 s |
| Sniper ratio (alt.) | 3.00 bullet_fast | 3 @30/s + 0.20 | 34.3 | 36 | 1286 / 60 | 1.5 (x10) | 51 / 6.57 s | 84 / 11.7 s | 14 / 1.1 s | 21 / 1.67 s |

## The scoped shot (zoomed, barrel 1; 3 rounds a shot)

| set | damage / shot | pace | dps | shots a mag | Elite | Brute | Grunt | Jackal |
|---|---|---|---|---|---|---|---|---|
| Halo 4 own (Original) | 23.5 plasma_fast | 0.40 s | 58.8 | 12 | 7 / 2.6 s | 11 / 4.33 s | 2 / 0.43 s | 3 / 0.87 s |
| **BR ratio (prov.: the burst's ratios)** | 24.2 | 0.347 s | 69.7 | 12 | 7 / 2.2 s | 11 / 3.67 s | 2 / 0.37 s | 3 / 0.73 s |
| Magnum ratio (alt.) | 12.5 bullet_slow | 0.20 s | 62.7 | 18 | 12 / 2.2 s | 40 / 12.3 s | 4 / 0.6 s | 5 / 0.8 s |
| Carbine ratio (alt.) | 25.9 plasma_fast | 0.28 s | 92.3 | 12 | 6 / 1.5 s | 10 / 2.7 s | 2 / 0.3 s | 3 / 0.6 s |
| Sniper ratio (alt.) | 13.2 | 0.26 s | 50.7 | 12 | 12 / 2.93 s | 19 / 6.97 s | 4 / 0.8 s | 5 / 1.07 s |

## Halo 2 peers (stock, and the DMR port)

| weapon | damage | pace | dps | mag | speed / range | error | aim | zoom | Elite | Brute | Grunt | Jackal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Battle Rifle | 6 bullet_fast x3 | 0.393 s | 45.8 | 36 (108/144) | 400 / 40 | 0.3-0.6 | 3/17 6/21 | 2x | 25 / 3.2 s | 42 / 7.0 s | 7 / 0.8 s | 10 / 1.2 s |
| Magnum | 8 bullet_slow | 10/s | 80 | 12 (36/60) | 400 / 40 | 0.25-1.5 | 3/12 6/16 | none | 19 / 3.27 s | 63 / 13.5 s | 5 / 0.4 s | 8 / 0.7 s |
| Carbine (barrel 1) | 11 plasma_fast | 0.14 s (fires 6/s) | 66 | 18 (36/90) | 400 / 40 | 0.3-0.6 | 3/17 6/21 | 2x | 14 / 2.17 s | 23 / 5.8 s | 4 / 0.5 s | 6 / 0.83 s |
| Sniper Rifle | 45 bullet_fast | 0.5 s | 90 | 4 (12/24) | 1200 / 120 | 0.5 | 1/10 4/14 | 3.5x, 9.5x | 3 / 1.0 s | 6 / 4.4 s | 1 | 2 / 0.5 s |
| DMR port (Balanced) | 10.57 bullet_fast | 0.233 s | 45.3 | 15 | 400 / 40 | 0.019-0.25 | | 3x | 15 / 3.27 s | 24 / 7.03 s | 4 / 0.7 s | 6 / 1.17 s |

## The BR ratio's other values (provisional)

Halo 4 BR (storm_br): 5.833 bullet_fast x3 @30/s, recovery 0.3, mag 36, 108/144, error 0.15-0.5, 3000/250, zoom 2x,
aim (mode) 2.25/20 5/20, reload_empty 68 fr. Against Halo 2's BR: damage x1.029, recovery x0.867, magazine / ammo x1
(36, 108/144), speed 3000 -> 400, range 250 -> 40, error x2 (burst 0.3 flat; scoped 0.3-0.6 = the BR's own), aim the
same mode block both sides -> x1 of H2's BR 3/17 6/21, zoom 3x x 2/2 = 3x (Halo 4's own), reload 73 fr x 1.93/2.27 =
2.08 s. Damage group: the BR gives bullet_fast; Halo 4's plasma_fast exists in Halo 2 (the Carbine's) -- the only
difference on the four enemies is the Jackal's hand shield (plasma_fast x0.5, bullet_fast x0).

## Donor (point 1)

The port needs ONE magazine + TWO barrels under latch-zoom. The Covenant Carbine has exactly that block shape (no
block insert; barrel 0 is already a burst, barrel 1 a single shot, both on magazine 0); the Battle Rifle needs a
barrel inserted. Proposed donor: the Carbine (numbers, HUD, scope and model all replaced anyway; Elites hold it as a
rifle).
