# U5 follow-up: the in-game tests (started 2026-12-22)

The tests `reports/u5_followup_2026-12-22.md` left open, staged on four levels and played by the user. Tool: `sprint_toolkit/u5_ingame_stage.py` builds one test copy per level from the baseline into `E:\HaloBackups\u5_ingame_tests\<kind>`; `sprint_toolkit/u5_ingame_test.cmd <kind>` swaps it into MCC and `... restore` puts the user's map back. Staged values (read back from each copy) and every observation are in `sprint_toolkit/reports/u5_ingame_tests.jsonl`. No card was changed here.

Status words used below: **staged** (copy built, values read back), **live** (copy installed in MCC), **seen** (the user's observation is recorded), **from data** (answered without a boot).

## The four boots

| Boot | Level | Start | Tests | State |
|---|---|---|---|---|
| `reach` | Halo: Reach, ONI: Sword Base | mission start | 1, 2, 6, 7d, 8 | played 2026-12-22 in two builds: tests 1, 2 and 7d seen, test 6 not run, test 8 without an answer (restaged in `rof`) |
| `package` | Halo: Reach, The Package | Rally Point Bravo | 3 | played 2026-12-22, the user's map is back |
| `rof` | Halo: Reach, ONI: Sword Base | mission start | 2b, 8 again, 9 | live, not played yet |
| `h4` | Halo 4, Requiem | mission start | 5, 7a, 7c | live, not played yet |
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

**Seen** (user, 2026-12-22, DMR shots to break the shield, then again after the wait):

| Rank | First break | After the wait |
|---|---|---|
| White Ultra (control) | 14 | 13: recharged ("within margin off error") |
| Blue Minor (time x100) | 6 | 6: recharged |
| Red Officer (velocity / 100) | 9 | 1: "Recharges, 1 to break" |

The counts fit Legendary shields (Officer 155 and Ultra 225 at 17.5 a round are 9 and 13 shots); the difficulty was not stated, so that is my inference.

**What it means for the cards.** The refill follows `Runtime Shield Recharge Velocity`. `Shield Recharge Time` is not read for it: a hundred times the time changed nothing, a hundredth of the velocity left the shield all but empty. The character tag does govern (not the model's own section, or the red Elite would have recharged too). So, in Reach:

- The Shield Recharge Time cards change nothing a player can see as they stand. To work, each time row needs a second row on `Runtime Shield Recharge Velocity` that keeps velocity = 1 / time (the card's x0.8 on the time is x1.25 on the velocity).
- Not measured and worth saying so: the body pair (`Body Recharge Time` / `Runtime Body Recharge Velocity`, same block, same rule in the data), whether the recharge delay is read from the character tag, and the other four games. The engine family makes the same answer likely from Halo 3 on; Halo 2 is the older engine.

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

**Seen** (user, 2026-12-22; the bursts on Legendary last 1 to 1.5 s for the Needler, 1.2 to 1.8 s for the Needle Rifle):

| Weapon | Blue (stock) | Red (10) | White (0) |
|---|---|---|---|
| Needler | "About 4 -5 Shots per burst" | "About 10 Shots, the projectiles are too fast to count" | "Not countable, probably more than the Red Elite" |
| Needle Rifle | "about the same as the White Elite", could not be isolated | "Looks like this one shoots more compared to the other Needle Rifles" | 3 to 5 shots a burst, until another action (side step, grenade) interrupts |
| Plasma Pistol (Grunts) | not reported | not reported | "try to only fire charged shots and fail to charge because as long as they have a target they try to charge and won't let the weapon cool down so every shot fails after the first one or two" |

**What it means for the card.** "0 = trigger held" is the highest rate only for a weapon that fires while held:

- **Fires while held** (Needler; by the same rule Assault Rifle, Plasma Rifle, Plasma Repeater, Spike Rifle, SMG): 0 fires the weapon's own full rate, more than 10 and far more than the shipped 4. For these rows a last step "becomes 0" is the top of the ladder, as proposed.
- **One shot a pull** (Needle Rifle; by the same rule Carbine, DMR, Magnum, Plasma Pistol taps): a held trigger does repeat for an enemy, but no faster than the shipped rate, which already sits at the weapon's own limit of 4 a second. 0 gains nothing there. The impression that 10 fired more than both is weak (the three could not be watched one at a time) and I would not build on it.
- **Charges while held** (Plasma Pistol; by the same rule anything with a charging trigger): 0 must never be written. The Grunt charges, fires one or two charged shots and then holds an overheated pistol for the rest of the fight: the enemy is silenced.

The firing-pattern rows are per weapon, so a card can tell the three kinds apart from the weapon tag each row names (Shots Per Fire 0 and no charging time = fires while held). A card that writes one value to every row of a species (`index: all`) cannot take the 0 step as it is.

The same result bears on a point noted in the follow-up report: Elite / Rate of Fire and the Downpour: Hunter skull read a stored 0 as 1.0 in Reach and Halo 4. The Elite's own rows that hold 0 are the Assault Rifle and the Spartan Laser; writing 1.2 there would cut an automatic from its full rate to 1.2 pulls a second and stop the laser from charging. Those elements are better left at 0.

### Test 2b. Where exactly does 0 stop being the faster setting? (added 2026-12-22)

**Question** (user, after boot 1): "Can we determine at what point a RoF of 0 is slower than a different number exactly on full automatic weapons?" In boot 1 the Needler streams could not be counted.

**Staged** (boot `rof`). The weapons are slowed until every shot can be counted, and a fourth rank carries the number that equals the weapon's own rate:

| Rank | Pulls a second | Needler (a flat 2 rounds a second) | Plasma Rifle (1 round a second rising to 3 over 3 s held) |
|---|---|---|---|
| Blue Minor | 1 | first fight | Phantom wave |
| Gold General | 2 (= the Needler's own rate) | first fight | Phantom wave |
| Red Officer | 6 | first fight | Phantom wave |
| White Ultra | 0 (held) | first fight | Phantom wave |

Bursts last 6 s with 1.5 s between them on all four. All intervals are whole ticks (30, 15, 5 ticks). Both ramp fields of the Plasma Rifle are set (the time and its runtime rate), the Needler has none.

What each outcome means, on the Needler: red fires 2 a second like white and gold = the weapon caps the pulls, so 0 is never slower than a number and equals every number from the weapon's own Rounds Per Second up. Red fires 6 a second = pulls beat the weapon, so 0 is slower than any number above the weapon's own rate. On the Plasma Rifle: whether a pulled trigger climbs the ramp like a held one, stays at its foot (1 a second) or sits at its top (3 a second) says which of a real weapon's two rates (Needler 8 and 12, Plasma Rifle 6 and 9) is the point where 0 and a number meet.

**Seen.** Pending.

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

**Seen** (user, 2026-12-22). Eight Engineers, all the same: "First Engineer I met took a little more than 2 Magazines. The first engineer I met was before the elevator ride. The next two I met were after the elevator and took the same amount of ammo. Next two that spawned were the same. The next 3 were also the same."

**What it means for the card.** Nothing changes in how a Reach Engineer dies. Every one took what an unchanged Engineer was computed to take (79 bullets, 2.5 magazines); an early detonation would have shown as a third of a magazine or as under one. Neither `Detonation Body Vitality` alone (B) nor together with the shield threshold (C) is acted on in Reach. The card stays gated there; an additive step would be a dead card.

Two limits of the observation: the variants look alike, so that B and C were among the eight rests on the script (A and B are the two squads placed when the battle starts; four of the six squads hold C, and five Engineers came after the first three). And ODST was not looked at: its 1.0 is multiplied by the card (1.2 a pick), and if the field is a threshold of the body there as the comment says, anything above 1.0 changes nothing either. That is an inference, not a measurement.

## Test 4. Fire Recovery Time on an automatic that ships 0

**Question** (item 27). The card text says a value turns an automatic weapon semi-automatic.

**From data: already measured.** `sprint_toolkit/reports/rof_test.jsonl`, 2026-11-24, all five games from Halo 2 on, on the Plasma Rifle staged as a flat 30 a second with Shots Per Fire 0 and a recovery of 0.1667 s: it overheated at battery 71, the figure for 30 a second. A held automatic ignores the recovery. With Shots Per Fire 1 the recovery does pace the weapon, rounded up to whole ticks. The weapons the item names are all of the first kind: Assault Rifle, Needler and SMG hold Shots Per Fire 0 in Halo 2 (read on Quarantine Zone: SMG 15 a second, Needler 8, Assault Rifle 10, recovery 0).

**Staged** (boot `h2`) as a check on the named weapons, since that level is booted anyway: SMG and Needler with Fire Recovery Time 0.2 s, both at the start. If the recovery paced them the SMG would fire 5 a second instead of 15.

**Seen.** Not played; no longer needed for the decision.

**What it means for the card.** From the 2026-11-24 measurement: on these weapons the card does nothing in either direction, so a reversed-only card would be as dead as the ordinary one. A card that makes an automatic semi-automatic would have to write Shots Per Fire 1 together with the recovery. **Decided by the user on 2026-12-22: "Then the reversed-only card stays out."** The 0.2 s stays on the Halo 2 copy's SMG and Needler as a by-product; if the SMG fired visibly slower there, that would contradict the earlier measurement and be worth a line.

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

**Seen.** Reach pair: not run. The user: "Not sure what I am supposed to test here with the Plasma Rifle and Repeater." My instruction said what was staged and not what to do; the Halo 3 boot carries the question with a step-by-step procedure (stand 8 to 10 m from an enemy walking sideways, hold the reticle on it, fire single shots with each rifle in turn, and say whether the slow bolts hit it or pass behind it).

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

**Seen** (user, 2026-12-22). "No shield flare on a white Grunt."

**What it means for the card.** As the data said: no shield. Grunt Ultra / Shield Vitality stays held out in Reach as well.

## Test 8. Plasma Repeater / Heat Per Round in Reach (added 2026-12-22)

**Question** (item 35, card of 1e35a440). The Reach Plasma Repeater's per-round heat is 0 and the heat comes from the weapon's own object function `heat_generated_per_round` (0.03 a shot). The card scales that function's output, 0.8 a pick. Does the gun then take visibly more shots to reach full heat?

**Staged** (boot `reach`, second build). Both output bounds 0.03 to 0.015: half the heat a shot, written with the card's own helper (`halo_patch.scale_function_output`). The Plasma Repeater lies at the start with a full battery; it uses 0.5 % of battery a shot, so the battery number at the moment the heat is full counts the shots:

| | Shots to full heat | Battery reading |
|---|---|---|
| shipped (0.03) | 33 at least (heat also drains while firing: 0.033 a second) | 83 or a little lower |
| staged (0.015), if the edit works | 67 at least | 66 or lower |
| staged, if the edit does nothing | as shipped | 83 or a little lower |

The first build, the one being played when the request came, has the shipped function: its reading is the measured reference.

**Seen, first staging** (user, 2026-12-22, second build of `reach`, x0.5). "Never overheats, drains until empty." That is no answer, and the fault is in the reading I asked for: this gun does not overheat. Its own functions make it slow down instead (`heat` drives `heat_driven_rate_of_fire` from 15 rounds a second down to 3, `heat_loss` from 0.06 to 0.25 a second, and `auto_venting` near 0.97), so the shipped gun most likely never overheats either and the table above does not apply.

**Restaged** (boot `rof`). A tenth of the heat a shot (0.003), and the reading that fits the gun: does it keep its full rate while the trigger is held, and how many seconds from 100 % to empty. At the full 15 rounds a second the 200 shots of a battery last about 13 s. The shipped gun slows within a few seconds; from its curves I estimate it settles near 6 to 7 rounds a second, 25 to 30 s for a battery (an estimate, not a measurement).

**Seen.** Pending.

**What it means for the card.** Pending.

## Test 9. Ramp Up: the time or its runtime rate? (found on the way, 2026-12-22)

**From data.** Test 1 showed that the engine reads a precomputed runtime field and not the time it was computed from. The fire-rate ramp has the same pair in every game from Halo 2 on: `Acceleration Time` / `Deceleration Time` and, on the same barrel, `Rate Of Fire Acceleration Rate` / `Rate Of Fire Deceleration Rate` = 1 / time (Reach: Needler 0.8 s and 1.25, Plasma Rifle 0.6 s and 1.667; 30 where the time is 0). 13 cards write the times (the Ramp Up family, the reversed-only ones of 2026-12-21 among them); none writes a rate. The same plugins list rate twins for the spread fields as well (`Error Acceleration Rate`, `Error Deceleration Rate`, and in Halo 2 the dual-wield pair).

**Staged** (boot `rof`), opposite edits on two automatics, both given a ramp from 3 rounds a second:

| Weapon | Ramp | Acceleration Time | Rate Of Fire Acceleration Rate |
|---|---|---|---|
| Assault Rifle (in the starting loadout) | 3 rising to 10 rounds a second | 0 to 3 s | untouched (30 = at once) |
| Spike Rifle (at the start) | 3 rising to 8 rounds a second | untouched (0) | 30 to 0.3333 (= 3 s) |

Hold the trigger with each. Whichever starts slow and speeds up over about 3 s names the field the engine reads; the other fires at full rate at once.

**Seen.** Pending.

**What it means for the cards.** Pending. If the Spike Rifle ramps and the Assault Rifle does not, the Ramp Up cards change nothing as they stand and need a rate row (1 / time), as the recharge cards do.

## The answers, one line each

Filled in as the boots are played.

1. **Recharge (Reach, seen):** the engine reads `Runtime Shield Recharge Velocity`, not `Shield Recharge Time`. The Recharge Time cards need a velocity row (1 / time) to do anything; body pair, delay and the other games not measured.
2. **Rate Of Fire 0 (Reach, seen):** highest rate only on weapons that fire while held; no gain on one-shot-a-pull weapons; on a charging weapon it silences the enemy. The 0 step has to be decided per weapon row. Where exactly 0 and a number meet on an automatic: pending (boot `rof`).
3. **Engineer (Reach, seen):** the detonation thresholds change nothing; eight Engineers with three settings all took the same 2 magazines and a bit. The card stays gated in Reach.
4. **Fire Recovery Time (from the 2026-11-24 measurement):** ignored by a held automatic. User: the reversed-only card stays out.
5. **Gravity below 0:** pending (boot `h4`).
6. **Lead time:** pending (boot `h3`; the Reach pair was not run).
7. **Quick looks:** (a) laser radius pending (`h4`); (b) Enforcer panels pending (`h2`); (c) misfire pending (`h4`); (d) a Reach Grunt Ultra shows no shield (seen).
8. **Plasma Repeater heat:** no answer from the first staging (the gun never overheats, shipped or not); restaged with a reading that fits, pending (boot `rof`).
9. **Ramp Up, time or runtime rate (found on the way):** pending (boot `rof`).

## Restoring

`sprint_toolkit\u5_ingame_test.cmd restore` puts back every map that was live before its test (saved under `E:\HaloBackups\u5_ingame_tests\live_before`); `... status` says which copies are live. ONI: Sword Base's own map was identical to the baseline when it was saved.
