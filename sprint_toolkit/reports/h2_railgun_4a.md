# C7 Railgun into Halo 2 -- step 4a (yardstick), 2026-12-22

Source = Halo 4 `rifle\storm_rail_gun\storm_rail_gun_pve` (the campaign twin; MP vs _pve below). Numbers:
`h3_weapon_values.py --kit h4`, the H4EK exports, H2EK; shots to kill `h2_rg_ttk_4a.py` (reports/h2_railgun_4a.txt):
LEGENDARY, DIRECT hits (the slug on the unit + the whole blast), shield first, overflow carried.

**What Halo 4's Railgun is.** ONE trigger, `charge-with-magazine`: hold 0.75 s to charge, held charged up to 1.5 s (MP
0.5), then it fires by itself (`discharge`); a release before full fires barrel 0 = NO projectile (a puff). Charged,
barrel 1 fires the SLUG: 100 wu/s flat, no gravity, it STICKS (default response `attach`) and bursts 0.2 s later.
IMPACT 120 (no radius) + BLAST 180 (radius 0.55 -> 1.0, AOE core 0.54) = 300 a direct hit. Magazine 1 (4 / 6 rounds),
reload_empty 82 fr = 2.73 s, fire recovery 0.6. Aim 2.5 / 25, magnetism 7.5 / 25, error 0.15 -> 0.8. No zoom.
MP vs _pve: MP slug 60 + blast 120 (radius 0.675 -> 1.0), hold 0.5 s, error 0.2; the _pve adds a dry-fire sound
attachment and an ammo crate; everything else equal.

**Halo 2's damage groups decide more than the numbers:** `explosion_large` (the rocket's) does x0.5 to Elite SHIELDS;
`bullet_fast / sniper` does x2 to them but NOTHING to Hunter armour and x0.5 to Flood. A one-hit kill on a Legendary
Elite minor needs >= 255 a direct hit in explosion_large (major / zealot / spec-ops 360, Brute 250, Hunter 400).

## Values

| value | Halo 4 own (Original) | ROCKET ratio (provisional, Halo 1's pick) | FUEL ROD ratio | SNIPER slug + ROCKET blast | SNIPER ratio on both |
|---|---|---|---|---|---|
| ratio (H2 / H4) | -- | slug 150 / 200, blast 200 / 240 | slug 100 / 100, blast 90 / 60 | slug 45 / 80, blast 200 / 240 | 45 / 80 |
| **slug** | 120 | **90** (explosion_large) | 120 | 67.5 (bullet_fast / sniper, headshots) | 67.5 (sniper) |
| **blast** | 180 | **150** (explosion_large) | 270 | 150 | 101.25 |
| direct hit | 300 | **240** (x350/440 on the sum: 238.6) | 390 | 217.5 | 168.75 |
| blast radius | 0.55 -> 1.0 | 0.44 -> 0.80 (x0.8: the inner ratio 1/0.9 > the outer 2/2.5 would invert the pair) | 0.55 -> 0.67 | the rocket's | x1 |
| charge / hold | 0.75 s / 1.5 s | x1 (no charge on any yardstick) | x1 | x1 | x1 |
| fire recovery | 0.6 | 0.6 (0.8 / 0.8) | 0.6 (0.4 / 0.4) | 0.6 | 0.39 (0.5 / 0.77) |
| magazine (initial / max) | 1 (4 / 6) | 1 (4 / **8**) | 1 (5 / 9) | 1 (4 / 8) | 1 (4 / 7) |
| reload | 2.73 s | **3.53 s** (5.0 s / 116 fr) | 4.56 s (5.0 / 90 fr) | 3.53 s | 2.73 s |
| slug speed | 100 wu/s | 100 (final 20 / 20) | 77 (6.5 / 8.45) | 100 (the rocket's) | 43 (1200 / 2799: breaks) |
| autoaim / magnetism | 2.5 / 25, 7.5 / 25 | 2.5 / **18.8** (45 / 60); magnetism no ratio (H2 rocket 0) -> Halo 4's | 2.5 / 25; magnetism no ratio (H2 40 / 1) | the rocket's | 2.5 / 25 |
| error | 0.15 -> 0.8 | no ratio (both rockets 0) -> Halo 4's | no ratio | Halo 4's | Halo 4's |

## Shots to kill (direct hits; body / head where the slug can headshot) and time (n-th shot at 0.75 + (n-1) x (reload + 0.75))

| shot | Elite minor | Elite major / zealot / spec-ops | Elite ultra | Brute minor / captain | Hunter armour / skin | Flood Elite | Grunt / Jackal / Drone / Sentinel |
|---|---|---|---|---|---|---|---|
| Halo 4 own 300 | 1 | 2 (4.2 s) | 3 | 1 | 2 / 2 | 1 | 1 |
| **Rocket ratio 240** | **2 (5.0 s)** | 2 | 3 | **2** | 2 / 2 | 1 | 1 |
| Fuel Rod ratio 390 | 1 | 1 | 2 | 1 | 2 / 2 | 1 | 1 |
| Sniper slug + rocket blast 217.5 | 1 | 1 | 2 | 2 | 3 / 1 | 2 | 1 |
| Sniper on both 168.75 | 1 | 2 / head 1 | 3 / head 2 | 2 | 4 / 1 | 2 | 1 |
| peer: H2 Rocket (350, 2 a magazine 0.8 s apart) | 1 | 2 | 3 | 1 | 2 / 2 | 1 | 1 |
| peer: H2 Flak Cannon (100 + 90) | 1 | 2 | 3 | 2 | 3 / 3 | 2 | 1 |
| peer: H2 Sniper (45) | 3 / head 2 | 3 / 2 | 6 / 4 | 6 | immune / 2 | 9 | 1-2 |
| peer: Spartan Laser port Balanced 453 (Original 570) | 1 | 1 | 2 | 1 | 1 / 1 | 1 | 1 |

A near miss (the blast alone, inside the core): Halo 4 own -> Elite minor 2, Brute 2; Rocket ratio -> Elite minor 2,
major 3, Brute 2 (full list in the .txt).

## Notes for the pick

* **Rocket ratio** (Halo 1's pick): every leg a real value in both games; the slug and the blast each by their own
  part; the group stays explosion_large (Hunters x1, as Halo 4's slug kills them). It costs the Legendary Elite minor's
  one-hit kill (240 < 255) and the Brute's (240 < 250) -- Halo 4's own 300 and Halo 2's rocket (350) both have them.
  Reload 3.53 s (Halo 2's rocket reloads slower).
* **Fuel Rod ratio**: Halo 2's Flak blast (90) is bigger than Halo 4's Fuel Rod's (60), so the blast grows x1.5: 390 a
  hit, one-hits every Elite but the ultra -- stronger than Halo 2's own rocket. (Bungie's flak blast group is the typo
  `explosion_largw`, which matches no table row.)
* **Sniper slug**: the slug as a sniper bullet does x2 to Elite shields (one-hits Elites minor to spec-ops), but Hunter
  armour takes nothing from it (only the blast) and Flood x0.5; its speed ratio breaks (43 wu/s).
* Not a number: the CHARGE. Halo 2 has no `charge-with-magazine`; its two charge shapes are read and measured after
  the pick (the Spartan Laser's `charge` fires by itself when full, a release fires nothing; the plasma pistol /
  Boltshot `latch-autofire` fires its charged barrel on RELEASE, on a magazine in the Boltshot). Halo 4's hold time
  (1.5 s) is kept in every column.
