# C9 Incineration Cannon into Halo 2 -- step 4a (yardstick) and the CLUSTER options, 2026-12-24

Source = Halo 4 `support_high\storm_forerunner_incineration_launcher`. Numbers: `h3_weapon_values.py --kit h4`,
`h4_projectile_summary.py`, `h2_tag_dump.py`; shells to kill `h2_ic_ttk_4a.py` (reports/h2_incineration_cannon_4a.txt):
LEGENDARY, shield first, overflow carried. Neither game's rockets can headshot: head = body in every row.

**What it is.** Plain latch, no charge, 1 round (4 / 6), recovery 0.8 s, reload 90 fr = 3.0 s, zoom 1.8x. The SHELL: 21 wu/s
flat, bursts on contact. 0.2 s after the burst its effect throws 5 BOMBLETS (5 wu/s, pitched 45 deg off up; gravity x5; they
bounce off the world, detonate on a unit, at 0.6-1.0 s, below 3 wu/s or after 7 wu). No burn. The `_knight` twin has the same
projectile and damage; it differs in recovery (2.0 s), ammo (8) and cosmetics. Halo 1's reading of all this holds.

## Values (parts as separate rows)

| value | Halo 4 own (Original) | ROCKET ratio (provisional, Halo 1's pick) | FUEL ROD ratio |
|---|---|---|---|
| ratio (H2 / H4) | -- | impact 150 / 200, burst 200 / 240 | impact 100 / 100, burst 90 / 60 |
| shell impact | 200 | **150** | 200 |
| shell burst | 40..240 | **33.3..200** | 60..360 |
| = a direct hit | 440 | **350** (= Halo 2's own rocket exactly) | 560 |
| shell radius | 0.75 -> 2.0 | 0.83 -> 1.6 | 0.75 -> 1.33 |
| ONE bomblet: impact on a unit it touches | 200 | **150** | 200 |
| ONE bomblet: burst | 30..120 | **25..100** | 45..180 |
| bomblet radius | 0.61 -> 1.25 | 0.68 -> 1.0 | 0.61 -> 0.83 |
| magazine (initial / max) | 1 (4 / 6) | 1 (4 / 8) | 1 (5 / 9) |
| recovery / reload | 0.8 s / 3.0 s | 0.8 s / 3.88 s (5.0 s / 116 fr) | 0.8 s / 5.0 s |
| shell speed | 21 | 21 (final 20 / 20) | 16.2 |
| autoaim | 5 deg / 60 | 5 deg / 45 | 5 deg / 60 |
| magnetism, zoom | 10 deg / 25, 1.8x | the same (x1) | no usable ratio -> Halo 4's |

## The whole cluster (bomblets bursting beside the target / touching it)

| bomblets | Original | Rocket ratio | Fuel Rod ratio |
|---|---|---|---|
| 0 | 440 | 350 | 560 |
| 1 | 560 / 760 | 450 / 600 | 740 / 940 |
| 3 | 800 / 1400 | 650 / 1100 | 1100 / 1700 |
| 5 | 1040 / 2040 | 850 / 1600 | 1460 / 2460 |

## Shells to kill (Legendary, head = body; "+n" = n bomblet bursts beside the target)

| target | Original: hit / burst only / +1 / +3 / +5 | Rocket ratio | Fuel Rod ratio | peer: H2 Rocket | peer: H2 Fuel Rod | peer: Railgun port Bal. |
|---|---|---|---|---|---|---|
| Elite minor | 1 / 2 / 1 / 1 / 1 | 1 / 2 / 1 / 1 / 1 | 1 / 1 / 1 / 1 / 1 | 1 | 2 | 2 |
| Elite major, zealot, spec-ops | 1 / 2 / 1 / 1 / 1 | **2 / 2 / 1 / 1 / 1** | 1 / 1 / 1 / 1 / 1 | 2 | 2 | 2 |
| Elite ultra | 2 / 3 / 2 / 1 / 1 | **3 / 4 / 2 / 2 / 1** | 2 / 2 / 1 / 1 / 1 | 3 | 3 | 3 |
| Brutes | 1 / 2 / 1 / 1 / 1 | 1 / 2 / 1 / 1 / 1 | 1 / 1 / 1 / 1 / 1 | 1 | 2 | 2 |
| Hunter | 1 / 2 / 1 / 1 / 1 | **2 / 2 / 1 / 1 / 1** | 1 / 2 / 1 / 1 / 1 | 2 | 3 | 2 |
| Grunt, Jackal, Drone, Sentinel, Flood Elite | 1 | 1 | 1 | 1 | 1 (Flood 2) | 1 |

One bomblet burst alone (Original / Rocket): Elite minor 3 / 3, major 3 / 4, Brute 3 / 3, Grunt and Jackal 1 / 1.

* **Rocket ratio**: Halo 4's shell IS its rocket (200 + 240), so the ratio returns Halo 2's rocket exactly; the bomblets are the
  bonus over it, the 1-round magazine and 3.88 s reload the price (the rocket has 2 rounds, 5.0 s).
* **Fuel Rod ratio**: Halo 2's Flak blast is bigger than Halo 4's, so everything grows x1.5 -- 560 a hit beats Halo 2's rocket.

## THE CLUSTER: what Halo 2 can do (read 2026-12-24, nothing built)

* An effect PART can be a projectile, and **Bungie ships one**: `effects\design\mortar_emitter` releases the Wraith's mortar
  (`mortar_turret.projectile`, class proj, 10-12 wu/s, 3 deg cone); Sacred Icon's script fires it at six markers. That mortar has
  NO fuse (timer 0): its material response is `impact (detonate)`.
* tool.exe's own field help: a part's velocity is in world units per SECOND, along the location's forward, inside the cone
  (Halo 1's was per tick); `minimum velocity` = "detonates when slowed below this velocity"; `maximum range` = "detonates after
  travelling this distance". Neither is the fuse. B4's grenade that lingered relied on the timer.
* Other ways, rejected: `super detonation` needs stuck projectiles (the Needler); a barrel firing 6 projectiles throws them from
  the muzzle, not from the burst; an effect part cannot be another effect (B4 rule 1).

| option | how | loses | risk |
|---|---|---|---|
| **A. contact bomblets** | the burst's event 0.2 s later throws 5 own projectiles; each bursts on the first thing it touches | the bounce and roll; the even ring (a random cone) | low: Bungie's own mechanism |
| **B. bouncing bomblets** | as A, but they bounce off the world and burst below a minimum speed or at 7 wu; a unit hit bursts at once | the 0.6-1.0 s timer; the even ring | medium: whether a spawned projectile runs those two checks is unmeasured |
| **C. five blasts at the burst point** | five delayed damage parts, no projectiles (B4's EMP part proves the mechanism) | the scatter: every blast lands on the same spot, all five always hit | lowest; plays as one long blast |
| **D. one merged blast** | the shell's burst alone, bigger | the cluster | none |

Unmeasured for A and B, to read on boot 1: who is credited with a bomblet's kill, and whether all five burst every time.
None of the four needs a halo2.dll patch or a script.
