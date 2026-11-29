# B6 Plasma Launcher into Halo 2 -- step 4a (yardstick), 2026-11-29

Reach = HREK `support_high\plasma_launcher\plasma_launcher` (h3_weapon_values --kit reach; reach_tag_fields of the bolt
`plasma_launcher_grenade` and its three damage effects, Reach's plasma grenade, rocket and fuel rod). Halo 2 = H2EK tags
(ttk_common.flatten). Bolts to kill: `python h2_pl_ttk_4a.py`, legendary, shield first, each part through its own group.

## What Halo 2 offers (read before any number)

| Reach mechanic | Halo 2 has | so |
|---|---|---|
| charge 3.0 s, one bolt more every 0.75 s (fire fractions 0.25 / 0.5 / 0.75 / 1), 'can fire from partial charge'; release fires the bolts reached | the plasma pistol's CHARGED PAIR (latch-autofire, secondary action charge, `charging time`, secondary barrel 1: tap = barrel 0 at once, held + released = barrel 1) -- native, the GL's. The Spartan Laser's `charge` trigger fires only when FULL (an early release fires nothing). ONE charge threshold either way | 2 levels (tap, full), not 4 |
| the volley: 4 bolts 0.21 s apart (4.75/s) | barrel `shots per fire` = a BURST from one firing action (the Battle Rifle: 3,3 at 15/s). Halo 1's spew from trigger 1 never ran; Halo 2's burst is a different field | barrel 1 shots per fire 4 at 4.75/s = Reach's spacing (reset rule: a bolt every 7 ticks, 0.233 s) -- MEASURE; fallback 4 projectiles per shot (Halo 1's) |
| held 2.0 s past full -> overcharged action DISCHARGE | trigger `charged time` + `overcharged action` (none / explode / discharge; the Laser uses discharge) | Reach's own: 2.0 s, discharge |
| homing 45 deg/s on a LOCKED target (0.5 s acquire, grace, decay); AI bolts unguided (AI guidance x0.0001) | guidance natively: projectile `guided angular velocity` (Halo 2's ROCKET 45 deg/s, the overcharge 80, the needler); barrel flag `tracks fired projectile` (the overcharge's barrel 1); the target = the autoaim target at the shot. No lock time, no lock rings | the volley guided, the tap unguided (Halo 1's); lock time lost |
| sticks everywhere (old responses: default bounce, potential ATTACH chance 1 on default_material; Jackal shield impact) | Halo 2's plasma grenade sticks to UNITS only (potential attach 'only against units'); Reach's old block is Halo 2's own shape (B4 rule 6) | Reach's block as is: sticks to walls too |
| stuck: `attached detonation damage` 30..300 over 0.6 -> 1.8 INSTEAD of the free 17.5..175 | Halo 2's plasma grenade: attached 400 with radius 0 (the victim only, group `explosion_attached`) BESIDE its free 50..120 -- whether Halo 2 applies both or only the attached one is NOT known (Halo 1 dealt it at the stick) | MEASURE on boot 1 (below) |
| fuse when at rest 0.25..2.5 s, arming 1 s | `detonation timer starts` when at rest, `timer`, `arming time` (the plasma grenade 1.5 / 1.5) | Reach's rule natively |
| heat 0.4 a bolt (volley 1.6 overheats), loss 0.85 / s, battery 12 bolts, cannot fire at max age | the plasma pistol's heat + age (0.16 / 1.0 heat, 'cannot fire at maximum age', barrel 1 'can fire with partial ammo') | Reach's own; the partial-ammo flag decides whether a volley fires from 1 bolt left (Halo 1 had no choice) |
| AI arc | Reach's bolt has NO 'AI must use ballistic aiming' flag (gravity 0.1) | B5 rule 1 does not apply: no arc fields |

## Enemies (Halo 2, legendary)

| | shield | body | explosion_small | explosion_attached | explosion_large | collision |
|---|---|---|---|---|---|---|
| Elite minor | 105 | 45 | shield x0.5 | shield x0.5 | shield x0.5 | x1 |
| Brute minor | - | 250 | x1 | x1 | x1 | x1 |
| Grunt minor | - | 40 | x1 | x1 | x1 | x1 |
| Jackal minor | hand shield | 60 | x1 (shield x0.5) | x1 | x1 | x1 |
| Hunter armour / skin | | | x0.25 / x1 | **x0** / x1 | x1 / x1 | |

Reach's groups by name (B5's rule) exist in Halo 2: impact `collision`, free and stuck burst `explosion_small`. Halo 2's own
stuck group `explosion_attached` makes the Hunter's armour IMMUNE to a stuck bolt; Reach's `explosion_small` keeps x0.25.

## Values

| value | Reach (Original) | **Plasma Grenade + RL holes (provisional, Halo 1's)** | Rocket Launcher | Flak Cannon (Fuel Rod) | H2 peers |
|---|---|---|---|---|---|
| free burst | 17.5..175 over 0.6 -> 1.8, core 0.48, accel 1.75 | **35..84** over 0.833 -> 1.5, core 0.833, accel 1.75 (PG 50..120 / 25..250, 0.75-1.5 / 0.54-1.8) | 145.8 (200/240) | 262.5 (90/60) | RL 75..200, FR 40..90, BS 50, PG 50..120 |
| impact | 2 `collision` | **0** (the H2 grenade has none: a zero on one side) | 1.5 (150/200) | 2 (100/100) | RL 150, FR 100, BS 20 |
| stuck | 30..300 over the free radius, instead of the free | **342.9** (attached slot: 300 x 400/350; if Halo 2 adds the free burst too, 361.7 -- after the measure) | 250 | 450 | PG 400 + 120 |
| fuse / arming | 0.25..2.5 s at rest / 1.0 | **0.417..3.95 / 1.07** (PG 1.5 / 1.5 against 0.9..0.95 / 1.4) | Reach's | Reach's | PG 1.5 at rest, arming 1.5 |
| gravity / water | 0.1 / 0.5 | **0.111 / 0.667** (PG 1.0 / 0.9, 1.0 / 0.75) | Reach's | Reach's | PG 1.0, FR 0.025 |
| velocity | 11 -> 7 over 1..20 wu | **11 -> 8.75** (RL 8/8, 20/16) | same | x1 (15 -> 6.5 both) | RL 8 -> 20 |
| range | 180 | **180** (RL 175/175) | 180 | 180 (80/80) | |
| guidance (volley) | 45 deg/s | **40.5** (RL 45 / 50) | 40.5 | 45 (FR 6 / ?) | RL 45, overcharge 80 |
| tap pace | 0.75 s hold + 0.2 = 0.95 s | **0.95 s** (RL recovery 0.8/0.8) | 0.95 | 0.95 (0.4/0.4) | RL 0.8, FR 0.4, BS 0.3 |
| volley | 3.0 s charge, 4 x 4.75/s, hold 2.0 | **Reach's** (no yardstick charges: Halo 1's rule) | Reach's | Reach's | |
| heat / battery | 0.4, loss 0.85, 12 bolts | **Reach's** (no yardstick has either) | Reach's | Reach's | |
| error | 0.3 -> 0.8 | Reach's (RL 0/0: degenerate) | Reach's | | |
| zoom | 1 level 3x | **3x** (RL 1.8/1.8) | 3x | 3x (2/2) | |
| autoaim / magnetism | 3/30, 6/30 | **3 / 22.5, 6 / 30** (RL 5/45 vs 5/60; 10/25 both) | same | 3/30, 4.5/30 | RL 5/45, PP 6/12 |
| melee | strike_melee | **smash_melee** (RL; the GL's precedent) | smash | smash | PP strike |

Bolts to kill, legendary (h2_pl_ttk_4a.py; taps every 0.95 s; volleys after the 3.0 s charge):

| | Elite minor | Brute minor | Grunt | Jackal |
|---|---|---|---|---|
| Reach own (Original), free | 3 (1.93 s; volley 3.47 s) | 2 | 1 | 1 |
| **PG + RL holes**, free | 4 (2.90 s; volley 3.70 s) | 3 | 1 | 1 |
| Rocket ratio, free | 3 | 2 | 1 | 1 |
| Fuel Rod ratio, free | 2 | 1 | 1 | 1 |
| any set, STUCK | 2 (1 if the burst lands after the attached part) | 1 | 1 | 1 |
| H2 Rocket / Fuel Rod / Brute Shot | 2 / 2 / 3 | 1 / 2 / 4 | 1 | 1 |
| H2 plasma grenade free / stuck | 3 / 2 | 3 / 1 | 1 | 1 |

The provisional is the bolt's own family in both games (plasma, explosion_small, sticky, a free AND a stuck burst), as
Halo 1 picked. It is weaker per free bolt than Reach (84 vs 175) because Halo 2's plasma grenade is weaker than Reach's
(120 vs 250); the stuck bolt stays a kill. The Fuel Rod ratio is the strongest (the bolt as big as a rocket).

## Decisions for the user

1. **Yardstick**: the Plasma Grenade, holes by the Rocket ratio (recommended, Halo 1's) / Rocket / Fuel Rod.
2. **The multi-bolt charge** (approximate, never skip):
   A. **The charged pair** (recommended): tap = ONE unguided bolt at once (barrel 0, recovery 0.95 s = Reach's
      single-bolt cycle); held 3.0 s + released = barrel 1: a BURST of 4 guided bolts at 4.75/s (shots per fire 4,
      Reach's spacing); held 2.0 s past full = discharged by itself (Reach's). Measured in game (charge, burst spacing,
      the battery a volley takes). Fallback if the burst does not run from barrel 1: 4 projectiles per shot with a fan
      error (Halo 1's). LOST: the 0.75 s hold before a single bolt (a tap fires at once), the 2- and 3-bolt levels, a
      partial charge released fires one bolt instead of 1-3.
   B. The Spartan Laser's charge trigger: holds 3.0 s, fires the 4 bolts when full. LOST: the single bolt (a tap fires
      nothing). Not recommended.
3. **Stuck damage group**: Reach's `explosion_small` (recommended, B5's names rule: Hunter armour x0.25 as in Reach) or
   Halo 2's `explosion_attached` (the Hunter's armour immune to a stuck bolt).
4. **The stuck shape**: measured on boot 1 with a tagged test (does Halo 2 add the free burst to a stuck victim?): if it
   adds both, the attached slot = Reach's 300 - 175 = 125 over the free radius, so victim and bystanders get Reach's
   300; if it replaces, the attached slot = Reach's 30..300 over the radius as is.
5. **A volley from fewer than 4 bolts of battery**: barrel 1's `can fire with partial ammo` (the plasma pistol's)
   kept = a volley fires from 1 bolt left (Halo 1's accepted loss) / cleared = needs the full 4 (closer to Reach).
