# U5 follow-up: the in-game tests (started 2026-12-22)

The tests `reports/u5_followup_2026-12-22.md` left open, staged on four levels and played by the user. Tool: `sprint_toolkit/u5_ingame_stage.py` builds one test copy per level from the baseline into `E:\HaloBackups\u5_ingame_tests\<kind>`; `sprint_toolkit/u5_ingame_test.cmd <kind>` swaps it into MCC and `... restore` puts the user's map back. Staged values (read back from each copy) and every observation are in `sprint_toolkit/reports/u5_ingame_tests.jsonl`. No card was changed here.

Status words used below: **staged** (copy built, values read back), **live** (copy installed in MCC), **seen** (the user's observation is recorded), **from data** (answered without a boot).

## The four boots

| Boot | Level | Start | Tests | State |
|---|---|---|---|---|
| `reach` | Halo: Reach, ONI: Sword Base | mission start | 1, 2, 6, 7d, 8 | first build live since 2026-12-22 09:15 and being played at 09:51 (the map was locked); rebuilt at 09:50 with test 8's edit, to be installed when the level is left |
| `package` | Halo: Reach, The Package | Rally Point Bravo | 3 | staged |
| `h4` | Halo 4, Requiem | mission start | 5, 7a, 7c | staged |
| `h2` | Halo 2, Quarantine Zone | mission start | 7b, 4 | staged |
| `h3` | Halo 3, The Covenant | mission start | 6 | staged |

Tests 8 and the Halo 3 copy were added on 2026-12-22 on the card session's request (commits 1e35a440 and 1c30c2db).

Why these levels: ONI: Sword Base is the proven Reach test level (every Elite rank and the Grunt Ultra are loaded from its first zone set). The Engineer is loaded on no Reach level at the mission start: it sits in a late designer zone on all eight missions that hold its tag, and The Package's second rally point is the one start whose zone set holds it. Requiem starts without enemies, so the laser's self-damage can show on an ordinary shield. Quarantine Zone fields two Enforcers in its first fight, so no squad had to be changed.

## Test 1. Recharge time or recharge velocity?

**Question.** Every enemy `char` tag holds `Shield Recharge Time` and a precomputed `Runtime Shield Recharge Velocity` = 1 / time (same for the body). 13 cards write the time; none writes the velocity.

**Staged** (boot `reach`). Elite ranks, told apart by armour colour, all with ten times the body so a shield can be broken again and again:

| Rank | Edit | Shipped | Staged |
|---|---|---|---|
| Elite (Minor, blue) | Shield Recharge Time x100, velocity untouched | 3 s / 0.3333 | 300 s / 0.3333 |
| Elite Officer (red) | Runtime Shield Recharge Velocity / 100, time untouched | 3 s / 0.3333 | 3 s / 0.003333 |
| Elite Ultra (white) | none (control) | 3 s / 0.3333 | 3 s / 0.3333 |

Procedure: break the shield with the DMR and count the shots, wait 15 s, break it again and count. Same count = recharged.

**Found on the way, from data.** Reach has a third candidate. The Elite's model (`elite_ai` hlmt, Damage Sections, section `shield`) carries its own stun time 3 s, recharge time 3.5 s and recharge velocity 0.2857, against the character tag's delay 8 s, time 3 s, velocity 0.3333. If both colours recharge as usual, neither character field governs the refill and the model's section does.

**Seen.** Pending.

**What it means for the cards.** Pending. Blue stays down: the time is read and the 13 cards work. Red stays down: the velocity is read and the cards need a velocity row (1 / time) beside each time row. Both recharge: the cards are dead in Reach and a velocity row would not help either.

## Test 2. Enemy Rate Of Fire 0: is "trigger held down" the highest rate?

**Question** (item 5). Plugin: "how many times per second we pull the trigger (zero = continuously held down)".

**Staged** (boot `reach`). The same rank colours carry the trigger setting; each rank got its own firing-pattern row (a copy of `ai\generic`'s, bursts unchanged, Rate Of Fire on all four difficulty elements):

| Colour | Rate Of Fire | Elite weapons | Grunt weapon |
|---|---|---|---|
| Blue Elite / orange Grunt | stock (`ai\generic`: Needler 4, Needle Rifle 4 to 5, Plasma Pistol 8 to 9 on Normal and above) | Needler, Needle Rifle | Plasma Pistol |
| Red Elite Officer / green Grunt Heavy | 10 | Needler, Needle Rifle | Plasma Pistol |
| White Elite Ultra / white Grunt Ultra | 0 | Needler, Needle Rifle | Plasma Pistol |

The three weapons are the three trigger kinds: the Needler fires while held (8 to 12 rounds a second, Shots Per Fire 0), the Needle Rifle fires one shot a pull (recovery 0.25 s, so 4 a second at most), the Plasma Pistol charges while held (0.8 s).

**From data: what Bungie's own rows say.** Reach's `ai\generic` uses 0 only where holding is the way the weapon works: Assault Rifle, Focus Rifle, Plasma Launcher (burst 2.5 to 3.5 s = its charge), Spartan Laser (burst 2.6 s = its charge), the Hunter's cannon, turrets, the melee weapons. Every other automatic has a finite rate below its own ceiling: Plasma Repeater 12, Plasma Rifle 8.5, Spike Rifle 8, Needler 4. The semi-automatics hold 1 to 5 and the Plasma Pistol 8 to 11. So in the shipped data 0 is "hold the trigger", not "fastest", and for a charging weapon it means "charge".

**Seen.** Pending.

**What it means for the card.** Pending.

## Test 3. Engineer / Detonation Body Vitality in Reach

**Question** (item 25). Reach ships 0, ODST ships 1.0.

**From data: what the field is.** The plugin comments the pair `Detonation Shield Threshold` / `Detonation Body Vitality`: "If shield vitality AND body vitality fall below the thresholds below, detonate". It is a threshold, not an amount. ODST's Engineer holds shield threshold 0 and body 1.0; Reach's holds 0 and 0, with `Proximity Radius` 0 as well (ODST 2).

**Staged** (boot `package`). The battle's script places two Banshee squads when it starts and has every AI disregard them; its spawner adds one more whenever fewer than two are alive. Each of the six Banshee squads is now one Engineer at the Engineer squad's own spawn point:

| Engineer | Where | Detonation Shield Threshold | Detonation Body Vitality |
|---|---|---|---|
| A | first two, with B | 0 (shipped) | 0 (shipped) |
| B | first two, with A | 0 | 300 (the card's field alone) |
| C | the later ones | 30 | 300 |

All three: body 400 (shipped 75 / 125) and shield 60 (shipped 300 from the model), so the difference shows as a number of Assault Rifle bullets (5.8 damage each): about 80 for an Engineer that only dies, about 28 if 300 is read as points of body, about 11 (the moment the shield breaks) if it is read as a fraction. The DMR is the x1000 cheat on this copy; the Assault Rifle is the measuring tool.

**Seen.** Pending.

**What it means for the card.** Pending.

## Test 4. Fire Recovery Time on an automatic that ships 0

**Question** (item 27). The card text says a value turns an automatic weapon semi-automatic.

**From data: already measured.** `sprint_toolkit/reports/rof_test.jsonl`, 2026-11-24, all five games from Halo 2 on, on the Plasma Rifle staged as a flat 30 a second with Shots Per Fire 0 and a recovery of 0.1667 s: it overheated at battery 71, the figure for 30 a second. A held automatic ignores the recovery. With Shots Per Fire 1 the recovery does pace the weapon, rounded up to whole ticks. The weapons the item names are all of the first kind: Assault Rifle, Needler and SMG hold Shots Per Fire 0 in Halo 2 (read on Quarantine Zone: SMG 15 a second, Needler 8, Assault Rifle 10, recovery 0).

**Staged** (boot `h2`) as a check on the named weapons, since that level is booted anyway: SMG and Needler with Fire Recovery Time 0.2 s, both at the start. If the recovery paced them the SMG would fire 5 a second instead of 15.

**Seen.** Pending.

**What it means for the card.** From the 2026-11-24 measurement: on these weapons the card does nothing in either direction, so a reversed-only card would be as dead as the ordinary one. A card that makes an automatic semi-automatic would have to write Shots Per Fire 1 together with the recovery.

## Test 5. Projectile gravity below 0

**Question** (item 30). May the lowering card step past 0?

**Staged** (boot `h4`). `Air Gravity Scale` 0 to -1.0 on the Plasma Pistol bolt (20 to 30 wu/s), the Scattershot shard (75 falling to 10 wu/s) and the Boltshot bolt (2700 wu/s, probably too fast to show anything). All three weapons lie at the start.

**Seen.** Pending.

**What it means for the card.** Pending.

## Test 6. Projectile Lead Time

**Question** (item 1). Does `Autoaim Leading Maximum Lead Time` do anything in campaign, with controller and with mouse?

The card behind it since 1c30c2db: +0.5 a pick, ceiling 1.0, 2.0 for the ten explosive weapons, offered only for slow projectiles.

**Staged twice**, each time as a pair instead of one weapon against memory: two bolts that both ship lead time 1.0 at near-equal speeds are slowed to the same 12 wu/s, and one of them loses its lead time. Whatever differs between the two weapons in play is then the lead time.

| Boot | Keeps 1.0 | Set to 0 | Ships 0, given a card value |
|---|---|---|---|
| `h3` (the game the card session named) | Plasma Rifle | Brute Plasma Rifle | Rocket Launcher 2.0 (the explosive ceiling), Brute Shot 1.0 |
| `reach` | Plasma Rifle | Plasma Repeater | Concussion Rifle 1.0 |

Autoaim ranges, for the distance to test at: Plasma Rifle and Brute Plasma Rifle 12 wu, Brute Shot 15, Rocket Launcher 25 (Halo 3); Plasma Rifle 12, Plasma Repeater 15, Concussion Rifle 15 (Reach).

**Seen.** Pending.

**What it means for the card.** Pending. If the pair behaves alike with controller and with mouse, the field does nothing a player can see and the card has no use in that game; if the bolts with 1.0 go ahead of a strafing target and the others do not, the card works and the rocket at 2.0 shows whether it works on a weapon that shipped 0.

## Test 7. Quick looks at what was changed without a boot

### 7a. Spartan Laser radius (boot `h4`)

**Staged.** `storm_spartan_laser_beam_impact` Radius Max 0 to 0.6 (two picks of +0.3). No god shield on this copy, so damage to the shooter shows on the shield bar.

**From data.** Halo 4 has two laser damage tags. `storm_spartan_laser_beam` already ships Radius Max 0.6 (damage 0 to 40); the card writes the other one, `..._beam_impact` (damage 100, radius 0 / 0).

**Seen.** Pending.

### 7b. Enforcer shield panels (boot `h2`)

**Staged.** `left_shield` Maximum Shield Vitality 50 to 500; `right_shield` left at 50 as the control on the same Enforcer. The camp's allied squads are blind and deaf on this copy so the panels are the player's.

**Seen.** Pending.

### 7c. Plasma Pistol misfire (boot `h4`)

**Staged.** Halo 4 Plasma Pistol (both tags) `Age Misfire Chance` 0 to 0.25, `Age Misfire Start` 0.

**From data.** Plugin: start = "the age threshold when the weapon begins to misfire", chance = "at age 1.0, the misfire chance per shot". Read literally, a start of 0 means the chance climbs from nothing at a full battery to 0.25 at an empty one.

**Seen.** Pending.

### 7d. Does a Reach Grunt Ultra show a shield? (boot `reach`)

**From data.** The 50 is not the Ultra's: every Reach Grunt rank holds Shield Vitality 50, and so do Jackals, Skirmishers and Buggers (Hunter 100). The Grunt's model has a damage section named `shield`, but it is flagged "starts inactive" (the Jackal's too), while the Elite's `shield` section is active from the start. So nothing gives a Grunt a shield in ordinary play, and the expected answer is no.

**Staged.** White Grunts (Ultras) stand in the first fight.

**Seen.** Pending.

## Test 8. Plasma Repeater / Heat Per Round in Reach (added 2026-12-22)

**Question** (item 35, card of 1e35a440). The Reach Plasma Repeater's per-round heat is 0 and the heat comes from the weapon's own object function `heat_generated_per_round` (0.03 a shot). The card scales that function's output, 0.8 a pick. Does the gun then take visibly more shots to reach full heat?

**Staged** (boot `reach`, second build). Both output bounds 0.03 to 0.015: half the heat a shot, written with the card's own helper (`halo_patch.scale_function_output`). The Plasma Repeater lies at the start with a full battery; it uses 0.5 % of battery a shot, so the battery number at the moment the heat is full counts the shots:

| | Shots to full heat | Battery reading |
|---|---|---|
| shipped (0.03) | 33 at least (heat also drains while firing: 0.033 a second) | 83 or a little lower |
| staged (0.015), if the edit works | 67 at least | 66 or lower |
| staged, if the edit does nothing | as shipped | 83 or a little lower |

The first build, the one being played when the request came, has the shipped function: its reading is the measured reference.

**Seen.** Pending.

**What it means for the card.** Pending.

## The answers, one line each

Filled in as the boots are played.

## Restoring

`sprint_toolkit\u5_ingame_test.cmd restore` puts back every map that was live before its test (saved under `E:\HaloBackups\u5_ingame_tests\live_before`); `... status` says which copies are live. ONI: Sword Base's own map was identical to the baseline when it was saved.
