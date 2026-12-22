# U5 follow-up: the in-game tests (started 2026-12-22)

The tests `reports/u5_followup_2026-12-22.md` left open, staged on six levels and played by the user. Tool: `sprint_toolkit/u5_ingame_stage.py` builds one test copy per level from the baseline into `E:\HaloBackups\u5_ingame_tests\<kind>`; `sprint_toolkit/u5_ingame_test.cmd <kind>` swaps it into MCC and `... restore` puts the user's map back. Staged values (read back from each copy) and every observation are in `sprint_toolkit/reports/u5_ingame_tests.jsonl`. No card was changed here.

Status words used below: **staged** (copy built, values read back), **live** (copy installed in MCC), **seen** (the user's observation is recorded), **from data** (answered without a boot).

## The boots

| Boot | Level | Start | Tests | State |
|---|---|---|---|---|
| `reach` | Halo: Reach, ONI: Sword Base | mission start | 1, 2, 6, 7d, 8 | played 2026-12-22 in two builds: tests 1, 2 and 7d seen, test 6 not run, test 8 without an answer (restaged in `rof`) |
| `package` | Halo: Reach, The Package | Rally Point Bravo | 3 | played 2026-12-22, the user's map is back |
| `rof` | Halo: Reach, ONI: Sword Base | mission start | 2b, 8 again, 9 | played 2026-12-22: 8 and 9 seen, 2b by eye only (the place is not fit for counting) |
| `h4` | Halo 4, Requiem | mission start | 5, 7a, 7c | played 2026-12-22: all three seen |
| `arena` | Halo: Reach, Lone Wolf | mission start | 2c | live since 2026-12-22 13:05, not played yet (the user's Lone Wolf run of that day was before the copy was in MCC, see test 2c) |
| `h4b` | Halo 4, Requiem | mission start | 7c again | live, not played yet: does the gun misfire at all |
| `h2` | Halo 2, Quarantine Zone | mission start | 7b, 4 | live, not played yet (rebuilt: the Sentinels and the allied Phantom are passive too) |
| `lead` | Halo: Reach, Lone Wolf | mission start | 6 | staged: Banshees on a fixed line past the start; goes in after `arena` is played (same map file) |
| `h3` | Halo 3, The Covenant | mission start | 6 | staged, never installed; a beach fight with allies, replaced by `lead` (see test 6) |
| `camo3` | Halo 3, Cortana | mission start | A | live since 2026-12-22 14:22, not played yet |
| `camo2` | Halo 2, Gravemind | mission start | B | live since 2026-12-22 14:25, not played yet |

Tests 8 and the Halo 3 copy were added on 2026-12-22 on the card session's request (commits 1e35a440 and 1c30c2db), tests A and B the same day (commit 4dfd6459).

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

**Seen** (user, 2026-12-22), by eye and not counted: "I can't count needles per second, when there are so many enemies. It's impossible to isolate them here." And: "Allies are not harmless" (I had disarmed Kat and the troopers only).

| Weapon | Blue (1) | Gold (2) | Red (6) | White (0, held) |
|---|---|---|---|---|
| Needler, 2 rounds a second | "one at a time, but slower then Gold" | "1 Needle at a time" | "fires continuously" | "fires slowly" |
| Plasma Rifle, 1 rising to 3 | "fires slowly" | "a bit faster than White and Blue" | "fires continuously" | "fires slowly" |

**What it means, as far as the eye goes.** Trigger pulls are not capped by the weapon's Rounds Per Second: on both weapons the red Elite, pulling 6 times a second, fired a stream while the held trigger fired slowly at the weapon's own rate. So Rounds Per Second governs a held trigger only, and 0 is slower than any number above the weapon's own rate, at least where nothing else limits the pulls. Both test weapons had their Fire Recovery Time set to 0, which is the likely limit on real weapons (every Reach automatic ships one), so the exact point is still open. The held trigger was not seen to climb the Plasma Rifle's ramp.

### Test 2c. The same question on clean ground (added 2026-12-22)

**Asked for** by the user: "We would need a testing setup completely without allies and enemies that don't move."

**Staged** (boot `arena`, Lone Wolf). The level has no allies. Its spawner places named spawn points at the start and nothing more while four of each squad live; twelve of them are now stations:

- one Elite each, unkillable (body 1e6), so nothing else ever spawns; every squad the scripts place whole (Phantoms, Wraiths, dropships and their passengers) is emptied, and the fourth direction's spawner is never woken;
- standing still: each spawn point runs a command script, the level's own `f_cs_hill_phantom_init` cut down to `cs_enable_looking`, `cs_enable_targeting`, `sleep_forever` (a command script leaves autonomous moving off);
- about 15 wu apart on the level's own infantry spawn positions and firing only within 8 wu (`Maximum Firing Range` of the three weapons), so one station is in play at a time.

| Weapon | Its own rate | Fire Recovery Time | Blue Minor | Gold General | Red Officer | White Ultra |
|---|---|---|---|---|---|---|
| Needler | a flat 2 rounds a second | 0 | 1 pull | 2 | 5 | 0 (held) |
| Plasma Rifle | a flat 2 rounds a second | 0.5 s | 1 | 2 | 5 | 0 |
| Needle Rifle, made automatic | 1 round a second rising to 3 over 3 s held | 0 | 1 | 2 | 5 | 0 |

Bursts last 6 s. Shots in one burst, by rule: a held trigger at 2 a second gives 12; pulls honoured give 6, 12 and 30; pulls capped by the weapon's rate give 6, 12, 12; pulls capped by a 0.5 s recovery give 6, 12, 12 on the Plasma Rifle only. On the Needle Rifle a held trigger that climbs the ramp gives about 15 and speeds up; one that does not gives 6.

**A run that does not count.** The user played Lone Wolf on 2026-12-22 before the copy was in MCC and reported: "Test setup doesn't work (assuming it is active). Enemies come in with ships on Lone Wolf and Elite still move. God shield is not active." The install ran from 13:02 to 13:05 (the backup drive was being read at about 2 MB a second) and the report came before it ended; my message before it had said the copies were still being written. What ran was the level's own map: the god shield and the double run speed exist only in the copy, and their absence is the proof. The run says nothing about the stations. Lesson kept: never describe a boot before the copy is verified in place, and name a sign the user sees in the first second (here: running at twice the speed, no Phantom over the hill).

**Checked again from data before asking for the boot.** The copy's script dump differs from the pristine map's in exactly the two intended places (the command script's tail, the fourth spawner's wake). The level teleports the player to `ps_hill_spawn/player0`, which is the scenario's player start, so the station distances hold: 32 to 86 wu from the start (100 to 260 m), the closest two 14.6 wu apart, all 3 to 8 wu below the hilltop. That a command script leaves moving off is the designers' own usage: Reach's mission scripts turn `cs_enable_moving` on explicitly wherever an actor is meant to move by itself (ONI: Sword Base, The Package), and the placement script index 243 is the one the level's own Phantom spawn point holds. Whether the Elites stand and fire is still for the boot to show.

**Seen.** Pending.

**What it means for the card.** Pending. The three rows together give the rule for a number against 0 on a full automatic: what a held trigger fires (the weapon's rate, with or without its ramp) and what limits pulls (nothing, the weapon's rate, or the recovery). From those two the point where 0 is slower follows for every weapon from its own tag values.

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

**Seen** (user, 2026-12-22). "Both the Plasma Pistol and the Scattershot bolts curve up." The Boltshot was not reported.

**What it means for the card.** The engine takes a gravity scale below 0 and the shot rises. A lowering card that steps past 0 therefore has an effect in Halo 4; whether a rising shot is wanted is a design question, not a technical one.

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

**Why the Halo 3 copy was not played.** It is the beach of The Covenant, with Marines; by the user's standard ("a testing setup completely without allies") it is a poor place to judge something this subtle, and no Halo 3 level starts without allies and with enemies that move sideways.

**Staged a third time** (boot `lead`, Lone Wolf), on targets that fly a fixed line. Lead needs a target with sideways speed, and enemies on foot do not give a steady one. Lone Wolf has one built in: its four dropship squads fly command scripts over fixed point sets, are erased at the end of the route and placed again at once, for as long as the level runs. One of the four routes (`cs_fork02`) passes the player's start 5 wu to the side and 2.5 wu above it.

- **From data: the dropship itself cannot be the target.** Its model (`tuning_fork` hlmt) has no model target, so autoaim has nothing to hold and there is nothing to lead; the test would have read "no difference" for the wrong reason. The Banshee has four targets (hull, wings), and its vehicle tag is loaded in both zone sets of the level.
- So the four squads fly Banshees (the cell's vehicle index; the pilot stays `null_cov_flying`, which is what the game's own Banshee squads on The Package use), all four on `cs_fork02`. The lane is the shipped route: it starts at the route's second point; its next point lies only 2 wu further, because `cs_fly_to` slows a craft at each point and none should lie where the player stands; the hover near the ground is skipped (one relink of `next`), and the last two points are pulled in so a round is short. The Banshees appear at four spots on the dropship's own approach (20, 45, 70 and 95 wu before the lane, set a few wu apart sideways and in height so one does not fly through the spot where another reappears). Read back from the copy: the lane passes the start 5.5 wu to the side and 2.4 wu above it, and one round is 132 to 207 wu. A Banshee's top speed is 5 wu/s (its vehicle tag), so by that figure one passes the start about every 8 s in a straight line; the speed under a command script was not seen in game.
- Nothing else is in the level: `sc_spawn_start` wakes only the four dropship spawners (one relink), so there is no infantry, no escalation and no Wraith; the Phantom squads are emptied.
- The pair: Plasma Rifle bolt (ships 25 wu/s) and Plasma Repeater bolt (ships 25 rising to 35) both at 12 wu/s; the Plasma Rifle keeps lead time 1.0, the Plasma Repeater's 1.0 becomes 0. The Concussion Rifle (ships 0, 12 to 16 wu/s) gets 2.0, the card's ceiling for explosive weapons. All three lie at the start. The script dump of the copy differs from the pristine map's in the two relinks only.

What the numbers predict at 10 wu: a 12 wu/s bolt flies 0.83 s, in which the Banshee moves 4.2 wu, twice its own length. Without lead the bolts go where the crosshair points and pass behind the tail; with lead they leave the muzzle about 20 degrees ahead of the crosshair and hit. Autoaim ranges are 12 wu (Plasma Rifle) and 15 wu (Plasma Repeater, Concussion Rifle), so the Banshee has to be shot within about 35 m, with the reticle red.

**What it means for the card.** Pending. If the pair behaves alike with controller and with mouse, the field does nothing a player can see and the card has no use; if the Plasma Rifle's bolts go ahead of the Banshee and the Plasma Repeater's do not, the card works, and the Concussion Rifle at 2.0 shows whether it works on a weapon that shipped 0. The answer will be Reach's; Halo 3, the game the card session named, is the same engine family and was not looked at.

## Test 7. Quick looks at what was changed without a boot

### 7a. Spartan Laser radius (boot `h4`)

**Staged.** `storm_spartan_laser_beam_impact` Radius Max 0 to 0.6 (two picks of +0.3). No god shield on this copy, so damage to the shooter shows on the shield bar.

**From data.** Halo 4 has two laser damage tags. `storm_spartan_laser_beam` already ships Radius Max 0.6 (damage 0 to 40); the card writes the other one, `..._beam_impact` (damage 100, radius 0 / 0).

**Seen** (user, 2026-12-22). "The Spartan laser does hurt myself when fired at the ground."

**What it means for the card.** With two picks the hit is a blast, and it reaches the shooter at point-blank range. How much it takes off was not reported; one pick (0.3) was not looked at.

### 7b. Enforcer shield panels (boot `h2`)

**Staged.** `left_shield` Maximum Shield Vitality 50 to 500; `right_shield` left at 50 as the control on the same Enforcer. The camp's allied squads are blind and deaf on this copy so the panels are the player's.

**Seen.** Pending.

### 7c. Plasma Pistol misfire (boot `h4`)

**Staged.** Halo 4 Plasma Pistol (both tags) `Age Misfire Chance` 0 to 0.25, `Age Misfire Start` 0.

**From data.** Plugin: start = "the age threshold when the weapon begins to misfire", chance = "at age 1.0, the misfire chance per shot". Read literally, a start of 0 means the chance climbs from nothing at a full battery to 0.25 at an empty one.

**Seen** (user, 2026-12-22). "Not a single Missfire on the Plasma Pistol."

**What it means for the card.** No misfire was seen with the card as built (chance +0.25, start left at 0). Three explanations fit, and I named only two at first: the gun cannot misfire at all; a start of 0 switches the mechanism off (every weapon that does misfire in any of the games ships a start of 0.9); or the chance was simply too small where the gun was fired. Read literally, the chance grows from nothing at a full battery to 0.25 at an empty one, so above half a battery it is under one shot in eight. How far the battery was drained was not reported (asked back on 2026-12-22). "The card does nothing" was said too early.

**Follow-up staged** (boot `h4b`), to tell the three apart, both weapons fired down to empty: Plasma Pistol with start 0.5 and chance 1.0 (below half a battery shots should fail, more and more towards empty, if the gun can misfire), Storm Rifle with start 0 and chance 1.0 (shots should fail from early on, about every second one at half a battery, if a start of 0 is a valid start). Storm Rifle fails = the built card works and only its chance is small near a full battery; only the Plasma Pistol fails = the card needs a start above 0; neither fails even near empty = no misfire in Halo 4. Pending.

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

**Seen, second staging** (user, 2026-12-22, x0.1). "Plasma Repeater empties in about 10 sec, doesn't slow down."

**What it means for the card.** The edit works. With a tenth of the heat the gun keeps its full rate through a whole battery (200 shots at 15 a second is 13 s; "about 10" was counted by feel), where the shipped gun slows within seconds. The card scales the same function output, 0.8 a pick, so each pick delays the slowing. A shipped-gun time was not taken in this session; the comparison rests on how the gun is known to behave.

## Test 9. Ramp Up: the time or its runtime rate? (found on the way, 2026-12-22)

**From data.** Test 1 showed that the engine reads a precomputed runtime field and not the time it was computed from. The fire-rate ramp has the same pair in every game from Halo 2 on: `Acceleration Time` / `Deceleration Time` and, on the same barrel, `Rate Of Fire Acceleration Rate` / `Rate Of Fire Deceleration Rate` = 1 / time (Reach: Needler 0.8 s and 1.25, Plasma Rifle 0.6 s and 1.667; 30 where the time is 0). 13 cards write the times (the Ramp Up family, the reversed-only ones of 2026-12-21 among them); none writes a rate. The same plugins list rate twins for the spread fields as well (`Error Acceleration Rate`, `Error Deceleration Rate`, and in Halo 2 the dual-wield pair).

**Staged** (boot `rof`), opposite edits on two automatics, both given a ramp from 3 rounds a second:

| Weapon | Ramp | Acceleration Time | Rate Of Fire Acceleration Rate |
|---|---|---|---|
| Assault Rifle (in the starting loadout) | 3 rising to 10 rounds a second | 0 to 3 s | untouched (30 = at once) |
| Spike Rifle (at the start) | 3 rising to 8 rounds a second | untouched (0) | 30 to 0.3333 (= 3 s) |

Hold the trigger with each. Whichever starts slow and speeds up over about 3 s names the field the engine reads; the other fires at full rate at once.

**Seen** (user, 2026-12-22). "Spiker starts slow and speeds up." And, asked back: "Assault Rifle fired at full speed immediately, judged by how much ammo is drained."

**What it means for the cards.** The engine reads `Rate Of Fire Acceleration Rate` and not `Acceleration Time`: the Spike Rifle, which carried the rate edit alone, ramps; the Assault Rifle, which carried the time edit alone, does not. The 13 cards that write only the times (Ramp Up and its reversed-only forms) change nothing as they stand in Reach; each needs a rate row = 1 / time (30 where the time is 0), as the recharge cards need a velocity row. Deceleration and the spread twins (`Error Acceleration Rate`, `Error Deceleration Rate`) follow the same pattern in the data and were not tested. Other games not measured.

## Tests A and B. The Assassins skulls' model flag (added 2026-12-22)

**Question** (card session, commit 4dfd6459). From Halo 3 on an Assassins skull cloaks an enemy through its model: hlmt Flags bit 0 `Active Camo Always On`, reached char to Unit to Model, and since that commit char to Creature to Model for the Infection Form. In Halo 2 the same flag is now set beside the squad's order bit, and for a squad without an initial order it is all there is. Neither has been seen working in game. Both tests apply the cards through the patcher's own handler, `halo_patch._apply_camo`, with the tags `halo.json` holds (read, not written).

**From data: the shipped games do use the flag, but only Halo 3.** A scan of every baseline: in Halo 3 bit 0 is set on four models, all holograms: `cortana` (seven of the nine levels), `cortana_near_death` (Cortana), `gravity_throne_holo` and `truth_hologram` (Tsavo Highway, The Storm, The Ark, The Covenant). ODST, Reach and Halo 4 set it on no model, and Halo 2 sets none of its three camo bits on any of its 13 levels. So "no shipped model sets it" in the card text is not right for Halo 3, and Cortana there is a biped in the character palette: the engine does act on the flag for a biped. What it makes an enemy look like is for the boot.

### Test A. Halo 3: a biped and the Infection Form (boot `camo3`, Cortana)

**Staged.** Cortana has no allies, and its first encounter places ten Infection swarms (`intro_infection/01` to `10`, five forms each) at the hull breach about 20 wu ahead of the start the moment the level begins. Five of those ten spots now hold bipeds:

| Spots | Who | Model flagged? |
|---|---|---|
| 01 to 05 | Infection Forms, five swarms of five | yes (`Assassins: Infection Form`, the creature route) |
| 06, 07 | Combat Form, Elite | yes (`Assassins: Combat Form`) |
| 08 | Combat Form, human | yes |
| 09 | Combat Form, Brute | yes |
| 10 | Carrier Form | no: the control, it must look as always |

The handler's rows on this copy: `Active Camo Always On: flood_infection` and `Active Camo Always On: floodcombat_brute, floodcombat_elite, floodcombat_human`; read back, exactly those four models gained the bit (Cortana's two had it). The script dump is unchanged. God shield and double run speed; no cheat weapon.

One thing the boot has to show beside the question: the ten spots are driven by the level's opening vignette (`vs_reserve intro_infection`, `vs_swarm_from`, `vs_swarm_to`), written for swarms. What it does with a biped in the squad is not known; I expect the bipeds to stand until the vignette releases the squad (12 s, or when the player walks in) and then attack.

**Seen.** Pending.

**What it means for the card.** Pending. By the card session's rule: Combat Forms cloaked and Infection Forms not = the creature route fails and `Assassins: Infection Form` leaves Halo 3; neither cloaked = every Halo 3 and later Assassins skull and Friend Active Camo is in question.

### Test B. Halo 2: the model flag on its own (boot `camo2`, Gravemind)

**Staged.** Gravemind starts with the Chief alone in the council chamber. Its encounter script places two squads at once: `council_brute_ini`, two Honor Guard Brutes on the pedestal (the `council_ped` device, about 8 wu from the start), and `council_grunt_ini`.

- `council_brute_ini` loses its initial order (`council_brute_ini` to none).
- `Assassins: Brute` and `Assassins: Infection Form` go through the handler. Its rows: "camo order flag on 54 order(s) (76 squad(s)); Active Camo Always On: brute; 2 squad(s) have no initial order (the model flag only)" and "Active Camo Always On: flood_infection; 3 squad(s) have no initial order (the model flag only)". The 54 order bits are then cleared again, so on this copy no order cloaks a Brute and whatever is cloaked is cloaked by its model. The three orders the level itself ships with the bit (its stealth Elites) keep it.
- `(wake ai_council_orders)` is skipped (one relink): that script hands the floor squads an order as soon as the player stands in a quarter of the room. Without it the two Brutes keep no order until the level's own berserk script gives the survivor its first one (`ai_set_orders council_brute_ini council_floor_all`) when the other is dead. That makes the order change something the player triggers.
- `council_grunt_ini` becomes four swarms of three Infection Forms without an order and without the Grunts' command scripts. The Grunts start at the room's centre, where the player stands, so the swarms were moved to four starting locations of the upper gallery (12 to 15 wu away, 3.6 wu up), and the squad was taken out of the floor's squad group so a swarm that stays up there cannot hold up the next wave.
- When the two Brutes are dead the level sends Brutes and Grunts through the side doors. Those Brutes spawn with an ordinary order (no bit) and a flagged model; the Grunts are not flagged and are the control.

Read back: models with the bit `brute`, `flood_infection` (none before); no Brute squad's initial order carries the camo bit; the script dump differs in the one skipped call. God shield, double run speed, and a Covenant Carbine at the start whose shot kills (its slug damage x1000).

**Seen.** Pending.

**What it means for the card.** Pending. Brutes cloaked at the start = the model flag works on its own in Halo 2, also without any order. Survivor still cloaked after its first order = the flag outlasts an order change, which the order bit does not. Door Brutes cloaked = it also holds for a squad that has an order from the first moment.

## The answers, one line each

Filled in as the boots are played.

1. **Recharge (Reach, seen):** the engine reads `Runtime Shield Recharge Velocity`, not `Shield Recharge Time`. The Recharge Time cards need a velocity row (1 / time) to do anything; body pair, delay and the other games not measured.
2. **Rate Of Fire 0 (Reach, seen):** no gain on one-shot-a-pull weapons; on a charging weapon it silences the enemy; on an automatic it fires the weapon's own rate, and a number of pulls above that rate fires faster (seen by eye with the recovery at 0). So 0 is not the top of the ladder in general. The exact rule: pending (boot `arena`).
3. **Engineer (Reach, seen):** the detonation thresholds change nothing; eight Engineers with three settings all took the same 2 magazines and a bit. The card stays gated in Reach.
4. **Fire Recovery Time (from the 2026-11-24 measurement):** ignored by a held automatic. User: the reversed-only card stays out.
5. **Gravity below 0 (Halo 4, seen):** it works, the shots curve up.
6. **Lead time:** pending (boot `lead`, Lone Wolf with Banshees on a fixed line; the first Reach pair was not run and the Halo 3 copy was never installed).
7. **Quick looks:** (a) the Halo 4 laser with radius 0.6 hurts the shooter when fired at the ground (seen); (b) Enforcer panels pending (`h2`); (c) no misfire seen on the Halo 4 Plasma Pistol with chance 0.25 and start 0; whether the card is dead or the chance was only too small near a full battery is pending (`h4b`); (d) a Reach Grunt Ultra shows no shield (seen).
8. **Plasma Repeater heat (Reach, seen):** the function edit works; at a tenth of the heat the gun never slows.
9. **Ramp Up (Reach, seen, found on the way):** the engine reads the runtime rate, not the time (the rate-only weapon ramped, the time-only one fired at full rate at once). The 13 cards that write only the times need a rate row.
A. **Assassins model flag, Halo 3:** pending (boot `camo3`). From data: Halo 3 itself ships the flag on four hologram models, Cortana's among them.
B. **Assassins model flag, Halo 2, on its own:** pending (boot `camo2`). From data: no shipped Halo 2 model sets it.

## Restoring

`sprint_toolkit\u5_ingame_test.cmd restore` puts back every map that was live before its test (saved under `E:\HaloBackups\u5_ingame_tests\live_before`); `... status` says which copies are live. The saved maps of ONI: Sword Base, The Package, Lone Wolf, Quarantine Zone, Cortana and Gravemind were identical to their baselines when they were saved (hashes in the log); Halo 4's Requiem was not (an older build of the user's), and goes back as it was.
