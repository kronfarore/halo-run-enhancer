# Halo 2 Binary Rifle (C6) -- step 4a, the yardstick (2026-12-20)

Script: `python -u h2_bi_ttk_4a.py` (full output: `reports/h2_binary_rifle_4a.txt`; Legendary, every shot hitting,
shield first, reloads counted, Halo 2's 30 Hz reset rule). BODY = h2_role_compare.ttk (the breaking shot's overflow
carries into the body). HEAD = Halo 2's head damage section is `headshottable` (Elite, Brute, Grunt, Jackal) and the
Sniper's / Beam Rifle's damage effects `can cause headshots`: a head hit on an EMPTY shield kills (stated assumption,
not measured; the shield-breaking hit counts only when it overflows). The Brute's helmet comes off first.

Halo 4 (H4EK, `h3_weapon_values --kit h4`): ONE latch trigger, ONE barrel. 129 `sniper` a shot, recovery 1.0 s,
magazine 2 (6 / 8), reload 86 / 71 fr, 2799 wu/s, range 500, zoom 4x / 10x, error 4 deg hip / 0.4 scoped, aim assist
only zoomed (1/25 1.6/25). Halo 4's Sniper: 80, 0.767 s, 4 (12 / 20), 86 fr, 2799, 500, 4x / 9x, error 0.05. Beam
Rifle: 80 plasma_fast, 0.4 s, heat 0.65 a shot. Rocket: 200 impact + 240 explosion, 0.8 s, 2 (4 / 6).

## Candidates

| set | a shot | pace | mag (ammo) | reload | Elite minor body / head | Elite major | Brute | Grunt | Jackal |
|---|---|---|---|---|---|---|---|---|---|
| Halo 4 own (Original) | 129 | 1.0 s | 2 (6/8) | 2.87 s | **1** / 1 | 2 / 1 | 2 (1.0 s) | 1 | 1 |
| **Sniper ratio (prov., H1's pick)** | 72.6 | 0.67 s | 2 (6/10) | 2.40 s | 2 / 1 | 2 / 2 | 4 (3.7 s) | 1 | 1 |
| Beam Rifle ratio (alt.) | 72.6 plasma | 0.63 s | (no ratio) 2 | 2.40 s | 2 / 1 | 2 / 2 | 4 (3.7 s) | 1 | 1 |
| Rocket ratio (alt.) | 80.6 | 1.0 s | 2 | 2.40 s | 2 / 1 | 2 / 2 | 4 (4.4 s) | 1 | 1 |

Sniper ratio = H2 Sniper x Binary / H4 Sniper on every value: 45 x 129/80; recovery 0.5 x 1.0/0.767 (fires every 20
ticks = 0.667 s); magazine 4 x 2/4; ammo 12 x 6/12, 24 x 8/20 = 9.6; reload 2.4 s x 86/86; speed 1200 and range 120
(x 2799/2799, 500/500); zoom 3.5x / 10.56x (x 4/4, 10/9); aim the H2 Sniper's (Halo 4's aim structs are equal); Halo 2's
Sniper flags kept: aim assist only when zoomed, error only unzoomed. ERROR: the ratio 0.5 x 4/0.05 = 40 deg
DEGENERATES -> Halo 4's own 4 deg unzoomed / 0 scoped (Halo 1's choice, the same flag).
Beam Rifle ratio: Halo 2's Beam Rifle and Sniper both deal 45 `sniper`, Halo 4's both 80 -> the SAME damage; pace 0.25 x
1.0/0.4; both are heat weapons, so the magazine has no ratio (the Sniper's rows). Rocket ratio: the explosion 150 / 240
(Halo 1 rejected it: a bullet against an explosive's area hit).

## THE ONE-HIT KILL (what the ratio does to it)

Halo 4's 129 kills an Elite MINOR with one BODY shot on Halo 2's Legendary (Elite minor 105 shield x2 `sniper`, 45
body): one body shot needs >= 97.5. The Sniper ratio's 72.6 does not: 2 body shots, or ONE HEAD shot (the shot breaks
the shield and overflows into the head). Halo 2's own Sniper: 3 body / 2 head.

| Elite rank (Legendary) | shield / body | Original 129 body / head | Sniper ratio 72.6 | stock Sniper 45 | one body shot needs |
|---|---|---|---|---|---|
| minor | 105 / 45 | 1 / 1 | 2 / 1 | 3 / 2 | 97.5 |
| major, spec ops, zealot, honor guard | 150 / 60 | 2 / 1 | 2 / 2 | 3 / 2 | 135 |
| stealth | 45 / 90 | 1 / 1 | 2 / 1 | 3 / 1 | 112.5 |
| ultra | 300 / 120 | 3 / 2 | 4 / 3 | 6 / 4 | 270 |

Grunts and Jackals die to one body shot in every row; Brutes (250 body, no shield) need 2 (Original) / 4 (ratio) / 6
(stock) body shots, 1 to the head once the helmet is off.

## Halo 2 peers

| weapon | a shot | pace | dps | mag (ammo) | Elite minor body / head | Brute | Jackal |
|---|---|---|---|---|---|---|---|
| Sniper Rifle | 45 bullet_fast/sniper | 0.5 s | 90 | 4 (12/24) | 3 / 2 | 6 | 2 |
| Beam Rifle | 45 plasma_fast/sniper | 0.27 s (heat 0.65) | 169 | heat | 3 / 2 | 6 | 2 |
| Rocket Launcher | 150 explosion | 0.8 s | 188 | 2 (4/8) | 2 | 2 | 1 |
| Spartan Laser port (Original / Balanced) | 570 / 453 | 2.5 s charge, 4.8 s | 120 / 95 | battery | 1 | 1 | 1 |

## Questions with the pick

1. Yardstick: Sniper ratio (provisional) / Beam Rifle ratio / Rocket ratio / Halo 4's own as Balanced too.
2. The one-hit kill: Balanced = the ratio's 72.6 (Elite minor: 2 body or 1 head), or keep the one-body-shot kill.
3. Error: Halo 4's own 4 deg unzoomed, 0 scoped (Halo 2's `use error when unzoomed`, as Halo 1) -- the ratio degenerates.
