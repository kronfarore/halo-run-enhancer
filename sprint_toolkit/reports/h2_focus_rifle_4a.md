# B7 Focus Rifle into Halo 2 -- step 4a (yardstick), 2026-12-02

Reach = HREK `rifle\focus_rifle\focus_rifle` (h2_tag_dump KIT=HREK). Halo 2 = H2EK. Ratios: balance_port.py ("Focus
Rifle" + each candidate, "Halo Reach" "Halo 2"; the Sentinel Beam chain with `--hop "Focus Rifle:Halo Reach>Halo 4"
--hop "Sentinel Beam:Halo 4>Halo 2"`). Time to kill: `python h2_fo_ttk_4a.py` -- legendary, body shots, Halo 2's
measured 30 Hz reset rule with heat draining every tick (Halo 2 cools while firing: the B3 probe), shield first.

## Reach's Focus Rifle

A spew beam: 3 a round `plasma_fast` x 30/s = 90 dps, instant (4000 wu/s), range 120, error 0. Heat 0.025 a round,
loss 0.35/s, overheated loss 0.23/s, overheat at 1.0, recovery 0.1. Battery 0.0016125 a round (campaign the same):
620 rounds = 20.7 s. Zoom 2 levels, 3.5 / 9.5. Autoaim 2 deg / 10, magnetism 4 / 10. Melee strike_melee (79).
Age rate-of-fire penalty 0.

## Under Halo 2's fire rule

30/s fires 30/s (30/30 = 1 every tick). Reach's own heat then overheats on round 75 at 2.47 s (Reach: the user's
~2.5 s stopwatch, Halo 1's B7), x0.93 -> round 86, x1.07 -> round 66: no tail, the fit is robust. Halo 2 has BOTH
losses as fields (heat loss / overheated heat loss), so Reach's two losses carry over as they are; Halo 1 had to use
their mean. Vent (1.0 - 0.1) / 0.23 = 3.9 s.

To measure on boot 1 (h2_weapon_state_probe), as Halo 1 had to: the rate. Halo 1's Sentinel Beam fired 15/s on the
same 30/s tag because of its age rate-of-fire penalty 0.2; Halo 2's Sentinel Beam has penalty 0, and the port keeps 0.

## What Halo 2's Sentinel Beam changes about Halo 1's pick

Halo 1 took the Plasma Rifle because Reach has no Sentinel Beam. Halo 2 has a pickable Sentinel Beam, and it is the
same gun in mechanism: a 30/s instant plasma_fast beam on heat + battery. Its numbers:

| | Reach Focus Rifle | Halo 2 Sentinel Beam |
|---|---|---|
| per round | 3 plasma_fast | 2 plasma_fast + anti_flood (Flood flesh x6) |
| dps | 90 | 60 |
| overheat from cold | round 75, 2.47 s | round 76, 2.5 s (threshold 0.9) |
| vent | 3.9 s | 2.3 s |
| battery | 620 rounds, 20.7 s | 333 rounds, 11.1 s |
| range | 120 | 30 |
| zoom | 3.5 / 9.5 | none |
| autoaim / magnetism | 2 / 10, 4 / 10 | 1 / 12, 9 / 18 |

So Reach's heat ALREADY lands on Halo 2's scale (overheat at the same second). The Focus Rifle reads as a long-range
Sentinel Beam with 1.5x the damage, twice the battery, two zoom levels and a longer vent.

But Reach has no Sentinel Beam, so there is no ratio through it. The only chain is through Halo 4 (Reach -> Halo 4 is
the H4 port's own Reach numbers, x1; then the Halo 4 Sentinel Beam -> Halo 2's). It is degenerate: Halo 4's beam is a
different gun (heat 0.014 a round, loss 0.5 / 0.5), so the chain puts 0.071 heat a round on the port, which overheats
on round 20 at 0.63 s, with range 30 and no zoom. Not recommended.

The Plasma Rifle ratio is x1 on every row (Halo 2's Plasma Rifle carries Reach's Plasma Rifle tag numbers, B3's
finding): Balanced = Reach's own numbers, except autoaim angle 2 -> 2.4. Velocity x0.56 does not matter for an
instant beam. Sniper and Plasma Pistol ratios are degenerate on the rate (both semi-automatic in Halo 2: 30 -> 0).

## Values

| value | Reach (Original) | via Plasma Rifle (Balanced, provisional) | Sentinel Beam twin (damage only) | via Sentinel Beam / Halo 4 | via Plasma Pistol |
|---|---|---|---|---|---|
| damage a round | 3 plasma_fast | **3** (x1) | 2 (Halo 2's beam) | 2 | 3 |
| rate | 30 | 30 | 30 | 30 | 30 (ratio degenerate) |
| heat a round | 0.025 | 0.025 | 0.025 | 0.071 | 0.0286 |
| loss / overheated | 0.35 / 0.23 | 0.35 / 0.23 | 0.35 / 0.23 | 0.597 / 0.161 | 0.35 / 0.23 |
| overheat | round 75, 2.47 s | round 75, 2.47 s | round 75, 2.47 s | round 20, 0.63 s | round 59, 1.93 s |
| vent | 3.9 s | 3.9 s | 3.9 s | 5.6 s | 3.9 s |
| battery | 620 (20.7 s) | 620 | 620 | 333 (11.1 s) | 1550 (51.7 s) |
| range | 120 | 120 | 120 | 30 | 120 |
| autoaim | 2 / 10 | **2.4** / 10 | 2 / 10 | 1 / 12 | 3 / 6 |
| magnetism | 4 / 10 | 4 / 10 | 4 / 10 | 9 / 18 | 4.5 / 8 |
| zoom | 3.5 / 9.5 | 3.5 / 9.5 (the PR has none: kept; = Halo 2's Beam Rifle) | 3.5 / 9.5 | none | none |
| melee | strike_melee 79 | Halo 2's strike_melee (20-60) | | | |

## Time to kill (legendary, body, held trigger)

| | Elite | Brute | Grunt | Jackal |
|---|---|---|---|---|
| Reach own / Plasma Rifle ratio (90 dps) | 50 rounds, 1.63 s | 84, 6.73 s (one overheat) | 14, 0.43 s | 20, 0.63 s |
| Sentinel Beam twin (60 dps) | 75, 2.47 s | 125, 8.1 s | 20, 0.63 s | 30, 0.97 s |
| via Sentinel Beam / Halo 4 | 75, 26.0 s | 125, 39.5 s | 20, 0.63 s | 30, 6.9 s |
| peer: Halo 2 Sentinel Beam | 75, 2.47 s | 125, 6.47 s | 20, 0.63 s | 30, 0.97 s |
| peer: Halo 2 Plasma Rifle | 20, 2.6 s | 50, 9.3 s | 4, 0.47 s | 6, 0.73 s |
| peer: Halo 2 Beam Rifle | 3, 3.77 s (overheats) | 6, 8.12 s | 1 | 2, 0.25 s |
| peer: Halo 2 Sniper Rifle | 3, 1.0 s | 6, 4.4 s | 1 | 2, 0.5 s |

## Materials (a second question)

Reach's beam is `plasma_fast`, Halo 2 has that group, and Halo 2's Sentinel Beam uses it too. plasma_fast halves Flood
flesh (tough_floodflesh x0.5). The Sentinel Beam adds the specific group `anti_flood` (Flood flesh x6, so x3 net).
Reach has no Flood and no specific group.
- **plasma_fast alone** (recommended: Reach's group by name, as B3)
- plasma_fast + anti_flood (the Sentinel Beam's Flood bonus)

## Donor (for the record, not a 4a question)

Halo 2's Sentinel Beam (spew 30/s, instant beam, heat + battery, 0 magazines, the beam HUD), with the Beam Rifle's two
zoom levels added. Its label is `support`: the third-person label waits for B3 rule 5's read of the characters' graphs.
