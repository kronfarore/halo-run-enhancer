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
| `arena` | Halo: Reach, Lone Wolf | mission start | 2c | played 2026-12-22: the Elites stand still, but outside the playable ground; no counts (restaged as `wolf`) |
| `h4b` | Halo 4, Requiem | mission start | 7c again | played 2026-12-22, the user's map is back |
| `h2` | Halo 2, Quarantine Zone | mission start | 7b, 4 | played 2026-12-22, the user's map is back |
| `lead` | Halo: Reach, Lone Wolf | mission start | 6 | played 2026-12-22: the lane works, but no red reticle, so no answer |
| `wolf` | Halo: Reach, Lone Wolf | mission start | 2c, 6 | third build played 2026-12-22: the boundary still kills, no reading. Fourth build (stations inside the boundary) played the same day: both tests answered; the user's map is back |
| `h3` | Halo 3, The Covenant | mission start | 6 | staged, never installed; a beach fight with allies, replaced by `lead` (see test 6) |
| `camo3` | Halo 3, Cortana | mission start | A | played 2026-12-22, the user's map is back |
| `camo2` | Halo 2, Gravemind | mission start | B | played 2026-12-22 |
| `camo2b` | Halo 2, Gravemind | mission start | B again | played 2026-12-22: a lent shader changes nothing, still totally invisible |
| `camo2c` | Halo 2, Gravemind | mission start | B, third copy | played 2026-12-22: answered; the user's map is back |
| `camo2d` | Halo 2, Gravemind | mission start | B, fourth copy (flag and order bit together) | played 2026-12-22: answered; the user's map is back |
| `camo3b` | Halo 3, Cortana | mission start | A again (shimmer or nothing drawn) | played 2026-12-22: answered; the user's map is back |
| `walk` | Halo: Reach, Lone Wolf | mission start | 6, the player's side | played 2026-12-22: answered, the walking lane works; the user's map is back |
| `camo2e` | Halo 2, Gravemind | mission start | B, fifth copy (a blank order with the camo bit beside no order; Infection Forms in the open) | played 2026-12-23: answered; the user's map is back |
| `walk2` | Halo: Reach, Lone Wolf | mission start | 6 again (one lead time under three Deviation Angles, one rifle at 2.0) | played 2026-12-23: answered; the user's map is back |
| `camo2f` | Halo 2, Gravemind | mission start | B, sixth copy (the fifth with the model flag on the Infection Form) | played 2026-12-23: answered; the user's map is back |
| `burst` | Halo: Reach, Lone Wolf | mission start | Rate Of Fire on a burst weapon (four stations) | played 2026-12-23: answered; the user's map is back |
| `camo2g` | Halo 2, Gravemind | mission start | B, seventh copy (the sixth with the Brute model flagged too and the second camo look made stronger) | played 2026-12-25: answered; the user's map is back |
| `burst2` | Halo: Reach, Lone Wolf | mission start | Rate Of Fire in decimal numbers on the burst weapon (0.25, 1, 1.5, 2.5 pulls a second) | played 2026-12-25: answered; the user's map is back |
| `beam` | Halo: Reach, Lone Wolf | mission start | a beam at half rate: the stock Focus Rifle under Rate Of Fire 0, 15, 30 and 7.5 | played 2026-12-28: answered; the user's map is back |
| `pulls` | Halo: Reach, Lone Wolf | mission start | numbers above 30 on the Focus Rifle (31, 60, 120, 1000); a Plasma Rifle at a tag rate of 20 under 0, 10, 13 and 30 (eight stations) | played 2026-12-28: answered; the user's map is back |
| `table` | Halo: Reach, Lone Wolf | mission start, played on Legendary and on Heroic | the difficulty table's Rate of Fire and Burst Separation scales; does an enemy's weapon overheat (Reach's part of the six-game question) | played 2026-12-29 on Legendary and Heroic: answered for Reach; the user's map is back |
| `heat2` | Halo 2, Gravemind | mission start, Legendary | does an enemy's weapon overheat in Halo 2; does the table's Rate of Fire scale multiply a written number there (three Brutes that stand) | played 2026-12-29: answered for Halo 2; the user's map is back |
| `heat3` | Halo 3, Sierra 117 | mission start; the first enemy group, about 150 m in | does an enemy's weapon overheat in Halo 3 (a Brute and two Grunts held in place) | played 2026-12-29: answered for Halo 3 on the Plasma Rifle; the hold script did not hold; the user's map is back |
| `heato` | Halo 3: ODST, Tayari Plaza | mission start; the first Phantom drop | does an enemy's weapon overheat in ODST (the Brute Captains of the drop, all with the red Plasma Rifle) | played 2026-12-29: answered for ODST; the user's map is back |
| `heat4` | Halo 4, Dawn | mission start (the copy begins at the observation deck), played on Legendary and on Heroic | does an enemy's weapon overheat in Halo 4 (one Elite, its Storm Rifle held); the difficulty table's two scales (the same Elite at 2 pulls a second on Heroic); are a row's four elements one a difficulty | played 2026-12-29 on Legendary and Heroic: the table answered for Halo 4; the heat not (the game read another element of the row than expected) |
| `heat4b` | Halo 4, Dawn | mission start (the copy begins at the observation deck), Legendary | does an enemy's weapon overheat in Halo 4, second copy: the held trigger in every element of the Storm Rifle's row | played 2026-12-29: answered for Halo 4; the user's map is back |
| `heat1` | Halo 1, The Silent Cartographer | mission start, the beach; Legendary, classic graphics | does an enemy's weapon overheat in Halo 1 (a blue Elite, its Plasma Rifle held); the difficulty table's two scales (a red Elite with a Needler at 1 pull a second) | played 2026-12-29: answered for Halo 1; the map is back |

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

**Seen** (user, 2026-12-22, boot `arena`). "The elite are out of the area I am allowed to traverse as a player (the game kills the player after 10 sec out of bounds of where it wants you). The Elite do stand still."

So the hold-in-place script works, seen for the first time: a command script of `cs_enable_looking`, `cs_enable_targeting`, `sleep_forever` on the spawn point keeps an Elite on its spot. No count was possible, and that was my staging: the stations stand on the level's infantry spawn positions, and those lie outside the ground the player may enter. From data: four `kill_soft` sector trigger volumes ring the hill (Scenario Kill Triggers, flag "Don't Kill Immediately" = the 10 s countdown); the playable ground is about x 482 to 543, y 388 to 447, and every station stood beyond it.

**Restaged** (boot `wolf`, third build), with the boundary taken out as I thought: the kill-trigger block emptied, the four volumes no longer naming a kill trigger, their stored height range far below the map.

**Seen** (user, 2026-12-22). "The boundary still kills me. It's also tinting the screen red as the countdown goes lower which makes seeing the enemy bolts hard." The edit did nothing in game (the copy was live, hash-checked): the engine takes the countdown zones from somewhere else. My error twice on one level; no counts and no lead reading from this boot.

**Restaged again** (boot `wolf`, fourth build). The boundary is left as shipped and the stations stand inside it: on twelve of the level's own AI firing positions (zone `zn_hill`, flagged Open and Ground Point) within x 496 to 537, y 395 to 441, the playable ground less a margin of 6 wu. They are 13 wu or more apart, 27 to 155 m from the start, and fire only within 5 wu (15 m). Same script (the dump is identical to the `arena` copy's), same weapons and ranks. Where each stands, from where the player faces at the start:

| Station | Distance | Direction |
|---|---|---|
| gold + Plasma Repeater | 27 m | behind, to the right |
| blue + Plasma Repeater | 54 m | right |
| white + Needle Rifle | 84 m | ahead right |
| red + Needle Rifle | 113 m | right |
| blue + Plasma Rifle | 65 m | ahead |
| gold + Needler | 103 m | ahead |
| blue + Needler | 120 m | ahead right |
| red + Needler | 155 m | ahead |
| white + Needler | 118 m | ahead left |
| white + Plasma Rifle | 79 m | ahead left |
| red + Plasma Rifle | 98 m | left |
| gold + Plasma Rifle | 39 m | left |

Counts for test 2c: Needler blue 1, gold 2, red 5, white 0 (held); Plasma Rifle red 5, white 0; Needle Rifle white 0, red 5. The gold and blue Elites with the Plasma Rifle and the Plasma Repeater are test 6's stations.

**Seen** (user, 2026-12-22, boot `wolf`, fourth build). "Elites work exactly as proclaimed: Unmoving, fire at close range and unkillable." Shots in one 6 s burst:

| Weapon | Blue, 1 pull | Gold, 2 pulls | Red, 5 pulls | White, held |
|---|---|---|---|---|
| Needler, a flat 2 rounds a second | 6 | 12 | about 24 | 12 |
| Plasma Rifle, a flat 2 a second, 0.5 s recovery | (test 6) | (test 6) | about 24 | 12 |
| Needle Rifle, automatic, 1 rising to 3 | | | about 24 | 15 |

**What it means for the card: the rule for a full automatic in enemy hands.**

- **A number is that many shots.** Each pull fires one shot: 1 a second gave 6, 2 gave 12, 5 gave about 24, the same on all three weapons. Five pulls came out as about four shots a second, so pulls are honoured a little under their number.
- **The weapon does not cap the pulls.** 24 is twice what the weapon's own Rounds Per Second (2) allows a held trigger, and on the Plasma Rifle twice what its 0.5 s Fire Recovery Time would allow. Neither field limits an enemy's pulls.
- **0 is the weapon's own rate, ramp included.** The held trigger fired 12 on the two flat weapons and 15 on the ramping one, which is the ramp climbed (6 in the first 3 s, 9 in the next).
- **So the answer to the question:** 0 is slower than a number exactly when that number is above the weapon's own rounds a second at that moment of its ramp, and faster when it is below. On a shipped Needler (8 rising to 12 a second) 0 beats every number up to about 12; a larger number would fire faster than the weapon was built to. 0 is not the top of the ladder: there is no top short of how fast the engine lets an enemy pull, which this test did not find (5 pulls gave 4 shots a second).

Only Reach was measured, on Elites.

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

**Seen** (user, 2026-12-22, boot `h2`). "I can't tell whether the SMG fires slower, that would need a direct comparison, so if anything it's not noticeable to me if something was changed." No visible slowing, which fits the earlier measurement (a paced SMG would fire 5 a second instead of 15); not a measurement by itself.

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

**Seen** (user, 2026-12-22, boot `lead`). "Despite the banshees getting very close, the reticle doesn't turn red. Plasma Repeater is not spawned in as well. The Banshees did spawn in and moved in a straight line, very useful. What I'm wondering is: I always read Lead Time as an enemy setting, not a player setting. Is my read wrong?" And later: "I see the Plasma Repeater now, it's under the platform I spawn on, out of reach and only visible because the platform has holes in it."

- The lane works: Banshees on the dropship squads fly the route in a straight line and keep coming. Worth keeping for any test that needs a steady moving target.
- No answer on the lead time: without a red reticle there is no autoaim and nothing can lead. Why the reticle stayed white is not found; the pilot (`null_cov_flying`, which Reach's own Banshee squads use on seven missions) differs from an Elite in no flag that would explain it.
- The Plasma Repeater was placed; one of the three spots of the ring round the start marker lies over a hole of the start platform.

**The user's question, from data.** The reading has support, and I had been too sure of the other one.

- Enemies have a knob of their own: the character's firing pattern field `Target Leading` (plugin: "how much we lead moving targets. 0.0= no prediction. 1.0= predict completely."), per weapon row and difficulty (Reach Elite with the Plasma Rifle: 0.5 / 0.9 / 0.9 / 0.9). It has its own cards.
- The projectile field ships 1.0 on the plasma bolts, 0.2 on the needle, and 3.0 on two rounds only AI ever fires (`shade_anti_air_cannon_round`, `frigate_turret_round`).
- The weapon tag's `Deviation Angle` (plugin: "the maximum angle that a projectile is allowed to deviate from the gun barrel due to autoaim OR network lead vector reconstruction") is 0 in Reach on the Plasma Rifle, Plasma Repeater, Spike Rifle, Concussion Rifle, Rocket Launcher and Fuel Rod Gun; only the Needler (8 degrees), Plasma Pistol (4), Plasma Launcher (3), DMR (2.25) and Grenade Launcher (2) allow a bend. So on most of the card's weapons the player's shot may not be able to use a lead at all.

If the field is the enemies', the card is not a player card: it would make enemies (and allies) that fire the weapon's bolt hit a moving target better.

**Restaged a fourth time, on the enemy's side** (boot `wolf`), as the user proposed: "the same setup on Lone Wolf then, with none moving Elite and a non-infinite shield on me to see how quickly they kill me (though we should probably reduce their damage output or it's too quick)". Four of the stations differ in nothing but the two leading values:

| Station | Enemy's `Target Leading` | Bolt's lead time | Where |
|---|---|---|---|
| gold Elite, Plasma Rifle | 1 (predict completely) | 1.0 (shipped) | 39 m, to the left |
| blue Elite, Plasma Rifle | 0 (none) | 1.0 | 65 m, ahead |
| gold Elite, Plasma Repeater | 1 | 0 | 27 m, behind to the right |
| blue Elite, Plasma Repeater | 0 | 0 | 54 m, to the right |

All four pull the trigger twice a second in bursts of 6 s; both bolts fly 12 wu/s and do 2 damage (shipped 6 to 10 and 5.8 to 7). The player has the shipped shield (70, 7 s before it recharges, 3 s to refill) and a body of 1e6, written the way the Player Health card writes it, because on Lone Wolf a death ends the mission. Reading, per station: seconds until the shield breaks, once standing still (the control: the four should be alike) and once strafing from side to side.

What each outcome means: only the gold Plasma Rifle Elite breaks the shield of a strafing player = enemies lead with both values, and the bolt's lead time is an enemy setting too. Both gold Elites do = enemies lead by their own `Target Leading` alone; the bolt's field is not theirs. Both Plasma Rifle Elites do = the bolt's field alone decides. None does, or all do = leading does not show in this setup.

The player's side (does a player's shot lead) is not staged again: the user's view is that it may be pointless on these weapons, and the data on `Deviation Angle` points the same way. It stays unmeasured.

(The places are the fourth build's; the third build, with the stations outside the boundary, gave no reading: see test 2c.)

**Seen** (user, 2026-12-22, boot `wolf`, fourth build). Seconds until the shield broke:

| Station | Enemy's `Target Leading` | Bolt's lead time | Standing still | Strafing |
|---|---|---|---|---|
| gold Elite, Plasma Rifle | 1 | 1.0 | 8 s | 12 s |
| blue Elite, Plasma Rifle | 0 | 1.0 | 8 s | did not break |
| gold Elite, Plasma Repeater | 1 | 0 | 10 s | 15 s |
| blue Elite, Plasma Repeater | 0 | 0 | 11 s | did not break |

**What it means for the card.**

- **The bolt's lead time is not an enemy setting.** With the enemy's own `Target Leading` at 1 a strafing player's shield broke in 1.5 times the standing time, whether the bolt's lead time was 1.0 (12 s against 8) or 0 (15 s against 10). With `Target Leading` 0 it never broke, again whatever the bolt's value. The projectile field changed nothing that could be measured.
- **The enemies' own `Target Leading` works, and strongly.** Between 0 and 1 lies the difference between never breaking a strafing player's shield and breaking it in half again the standing time. The per-enemy Target Leading cards act on a real lever.
- **The player's side stays unmeasured.** The one attempt had no red reticle. The data says a player's shot cannot bend on most of the card's weapons in Reach (`Deviation Angle` 0), and the user's view is that the card may be pointless there. So the Projectile Lead Time card has no shown effect on anyone: none on enemies (measured), none shown for the player.

Only Reach was measured; Halo 3, the game the card session named, is the same engine family and was not looked at.

**Restaged a fifth time, on the player's side** (boot `walk`), on the user's question after the result above: "How would we measure Lead time? Can we test it on the Elite instead?"

How it is measured. A player's shot is steered at the target the reticle holds, by at most the weapon's `Deviation Angle`; the bolt's lead time would be how far ahead of a moving target that steering aims. A steered bolt without lead flies at where the target was when it left the gun, so on a target that walks sideways it passes behind him by his speed times the flight time, whatever the player's own aim does. So the reading is one word per rifle: does the Elite drop, or does the bolt pass behind him.

| Rifle | Where | Steered (`Deviation Angle`) | Bolt's lead time |
|---|---|---|---|
| Plasma Rifle | in hand | yes, 40 degrees (ships 0) | 3.0 (ships 1.0) |
| Plasma Repeater | in hand (second weapon) | yes, 40 degrees (ships 0) | 0 (ships 1.0) |
| Spike Rifle | at the feet | yes, 40 degrees (ships 0) | 0.1 (ships 1.0) |
| Needle Rifle | at the feet | no, 0 (ships 2.25) | 3.0 (ships 0) |

All four alike otherwise: bolt 16 wu/s (shipped 25 to 1500), no gravity, no spread, no heat, `Autoaim Angle` 20 degrees with a range of 60 wu (shipped 2.25 to 5 degrees, 12 to 25 wu), damage 1000. The lead time 3.0 is the value two shipped rounds carry; it is used instead of 1.0 so that the cap cannot bite on a far shot (at 16 wu/s a bolt flies 1.25 s to the far end of the lane).

The targets. Lone Wolf has no walking command script, only flying ones. `cs_go_to` compiles to the same shape as `cs_fly_to` (a group record and a name record that carry the opcode, one point argument; m20 #9739 against m70_bonus #7782), so the route of the proven lane (`cs_fork02`) gets `cs_go_to`'s opcode on its first statement (661 for 649) and ends after it: walk to `ps_fork02/p0`, then `ai_erase`. Of the 328 walking commands on a literal point that the campaign ships, 322 target a point that carries a ground reference; `p0` therefore sits exactly on one of the level's own firing positions and takes that position's reference (the same two words). The four dropship squads become one Elite Minor each, on foot, with a Plasma Pistol they never fire (a command script leaves targeting off), body 1 and shield 0. Each appears 20 to 34 wu to the right of the start, walks a straight line that passes 10.5 wu in front of it, 2.7 wu lower, and is gone 4 wu to the left of straight ahead; the level's own loop places it again the moment it is gone, walked off or shot. God shield on the player; the Plasma Rifle and Plasma Repeater come from the starting profile, the Spike Rifle and Needle Rifle lie on the two spots at the marker that held a weapon in earlier boots.

What each outcome means:

| Plasma Rifle (3.0) | Plasma Repeater (0) | Spike Rifle (0.1) | Reading |
|---|---|---|---|
| kills | passes behind | passes behind | the field is the player's: it is how far ahead a steered shot leads, and 0 is no lead |
| kills | kills | passes behind | the field is the player's, and 0 means no limit |
| kills | kills | kills | a steered shot leads whatever the field says: the card changes nothing for the player either |
| passes behind | passes behind | passes behind | a player's shot does not lead at all: the card changes nothing for the player either |

The Needle Rifle is the control for the steering: with `Deviation Angle` 0 its bolt must fly where the crosshair points and pass behind a walker however long its lead time is. If it kills like the Plasma Rifle, the lead is not bound to the Deviation Angle, and the card would reach the stock Plasma Rifle, Plasma Repeater and Spike Rifle after all. From data, for the reading: of Reach's weapons only the Plasma Pistol ships both a `Deviation Angle` (4 degrees) and a bolt lead time (1.0).

Not known before the boot, and said to the user: whether the Elites walk at all (three things are new at once: the opcode swap, infantry in a dropship squad, a walk to a moved point). If they stand where they appear, there is no reading and the copy is rebuilt.

**Seen** (user, 2026-12-22, boot `walk`). "The testing setup works perfectly. 1. Plasma Rifle clearly tries to follow where they go and hit them, shots go in front of them when the crosshair is aligned perfectly. 2. Plasma Repeater does not follow their movements. 3. Spike Rifle looks like it's trying to follow like the Plasma Rifle, but has no time to. 4. Needle Rifle looks like it shoots ahead where they go, but misses regardless where the Plasma Rifle would hit."

**What it means for the card.**

- **The bolt's lead time is a player setting.** Three rifles alike but for the field behaved three ways: at 3.0 the shot is thrown ahead of the walking Elite, at 0 it is not, at 0.1 it is, by too little to hit. So the field is how far ahead a player's autoaimed shot leads a moving target, and it is live in campaign. With the result above: it is the player's and not the enemies'.
- **More is not simply better.** At 3.0 the bolts passed in front of the Elite when the crosshair sat exactly on him (10.5 wu away, bolt 16 wu/s, about 0.7 s of flight): the game led by more than the flight needed. Which value suits which bolt speed and distance was not measured; here 0.1 is too little and 3.0 too much, and the plasma bolts ship 1.0.
- **`Deviation Angle` 0 does not switch the lead off.** The Needle Rifle, the control with 0, still looked to shoot ahead, though it missed where the Plasma Rifle (40 degrees) would hit. Read from the tags afterwards: none of the four bolts is guided (`Guided Angular Velocity` 0 and `Targeted Leading Fraction` 0 on all four), so what was seen is not homing. And 0 was a poor control: every spread weapon with autoaim ships 0 (Assault Rifle with 5 degrees of autoaim, shotgun with 6), while the precise ones ship their autoaim angle (DMR, Magnum, Needle Rifle 2.25; Needler 8; Plasma Pistol 4; Sniper Rifle 0.4 of 0.8). So the earlier line, that a player's shot cannot bend on most of the card's weapons, is withdrawn: the lead reaches a weapon with `Deviation Angle` 0 as well, less well by this one look. How much less was not measured.
- **The walking lane works** and is worth keeping (Lone Wolf, boot `walk`): Elites on foot from the dropship squads, a walking command made from a flying one by its opcode, its point on a firing position with that position's ground reference.

Only Reach was measured.

**The user on that result** (2026-12-23). "Lead time values: What do you need measured? Don't every weapon come with it's own set already? Cards can just change that, ideally setting the Steered flag on on a normal step and off on a reversed." And: "Needle Rifle: a Deviation Angle of 0 did not switch the lead off. What's open here?"

For the lead time itself nothing more is needed: every bolt ships its own value and the card changes it. What cannot be built as said is the second half, because there is no steered flag. "Steered" in the table above was my word for the weapon's `Deviation Angle`, a number of degrees (40 on three rifles, 0 on the Needle Rifle), and at 0 the lead was still there. So what is open is what that angle does. If it limits how far a shot may bend toward the led point, a lead card does little on the weapons that ship 0 unless it raises the angle too, and "on on a normal step, off on a reversed" would be a second row, on the weapon. If it does not bear on the lead, the card stays as it is. The Needle Rifle could not settle it: it hit worse at 0, but its shard differs from the plasma bolts in more than the angle (other flags, a minimum velocity, the supercombine).

**Restaged a sixth time** (boot `walk2`): the same lane and walkers, the same lead time under three angles, on bolts of one family.

| Rifle | Where | Bolt's lead time | `Deviation Angle` |
|---|---|---|---|
| Plasma Rifle | in hand | 1.0 (what it ships) | 40 degrees |
| Plasma Repeater | in hand (second weapon) | 1.0 (ships) | 0 (ships) |
| Spike Rifle | at the feet | 1.0 (ships) | 5 degrees (the size the precise weapons ship) |
| Plasma Pistol | at the feet | 2.0 (the card's ceiling for explosive weapons) | 40 degrees |

All else as in `walk`: bolt 16 wu/s, no gravity, no spread, autoaim 20 degrees / 60 wu, one hit kills. In everything set here the Plasma Rifle and the Plasma Repeater differ in the angle alone, and their bolts ship the same flags. The Plasma Pistol is tapped, never held (a held trigger charges; the charged bolt is another projectile and is untouched).

What each outcome means:

- **Plasma Rifle hits, the Plasma Repeater's bolts fall behind, the Spike Rifle between:** the angle is the limit of the bend. A lead card then needs the angle raised to act fully, and the Spike Rifle says whether 5 degrees is enough at this bolt speed.
- **All three alike:** the angle does not bear on the lead; the card stays a projectile card.
- **Plasma Rifle at 1.0, on him or in front of him as at 3.0:** whether the shipped value is already more than a 10 wu shot needs.
- **Plasma Pistol at 2.0 against the Plasma Rifle at 1.0:** further in front = the value is the lead itself and a ceiling matters; the same = it is a cap, and any value above the flight time is alike.

**Seen** (user, 2026-12-23, boot `walk2`). "1. Plasma Rifle: Hits them usually predicting their forward movement. 2. Plasma Repeater: Looks like the Plasma Rifle. 3. Spike Rifle: Same Result. 4. Plasma Pistol: Same Result. Notably either not every shot is lead or the targeting gets confused (the reticle turns red far too early on some of these weapons, meaning the autoaim should be kicking in)."

**What it means for the card: test 6 is settled.**

- **The weapon's `Deviation Angle` does not bear on the lead.** 0, 5 and 40 degrees hit alike. There is nothing on the weapon for the card to switch; it stays a projectile card. (So what the Needle Rifle of `walk` did worse was its shard's doing, not the angle's.)
- **The field is a cap, as its name says.** The shot leads by its own flight time, and the field is the most it may lead by. All five values seen fit that: 0 no lead; 0.1 too little for a flight of 0.7 s; 1.0, 2.0 and 3.0 enough. My reading of the 3.0 report as an overshoot ("shots go in front of them when the crosshair is aligned perfectly") was wrong: the sentence describes the lead itself, and 2.0 and 1.0 behave the same. Confirmed by the user on 2026-12-25 ("also correct").
- **So a higher value changes something only where the shipped one is below the flight time.** Reach, every hand weapon with autoaim, flight time to the edge of its own autoaim range (range / the bolt's slower speed):

| Weapon | Autoaim range | Bolt speed | Shipped lead time | Flight to the edge | The cap |
|---|---|---|---|---|---|
| Rocket Launcher | 60 wu | 8 to 16 wu/s | 0 | 7.5 s | cuts the lead off wholly |
| Plasma Launcher | 30 | 11 to 7 | 0 | 4.3 s | cuts it off (a guided bolt) |
| Fuel Rod Gun | 25 | 15 to 6.5 | 0 | 3.8 s | cuts it off |
| Needler | 26 | 11 | 0.2 | 2.4 s | leaves 0.2 s of it (guided needles) |
| Grenade Launcher | 15 | 12.5 to 7.5 | 0 | 2.0 s | cuts it off |
| Concussion Rifle | 15 | 12 to 16 | 0 | 1.25 s | cuts it off |
| Plasma Pistol | 20 | 20 to 30 | 1.0 | 1.0 s | just reached at the very edge |
| Plasma Repeater | 15 | 25 to 35 | 1.0 | 0.6 s | never reached |
| Plasma Rifle | 12 | 25 | 1.0 | 0.48 s | never reached |
| Spike Rifle | 12 | 35 to 25 | 1.0 | 0.48 s | never reached |

  The bullet weapons (Assault Rifle, DMR, Magnum, Needle Rifle, Sniper Rifle, shotgun) arrive in under 0.05 s and need no lead. So: on the four plasma weapons a pick above 1.0 does nothing, and a reversed pick does nothing either until the value falls below the flight time (about half a second for the Plasma Rifle, Spike Rifle and Plasma Repeater; the Plasma Pistol loses lead at the far edge of its range as soon as it drops below 1.0); on the six slow explosive and needle weapons, which ship 0 or 0.2, every pick up to the flight time adds lead. A sensible ceiling per weapon is that flight time (autoaim range / bolt speed), not one number for all.
- **The red reticle from far away is my staging,** not the game: all four rifles had their autoaim widened to 20 degrees and 60 wu so that a walker is always inside it (shipped: 2 to 5 degrees, 12 to 25 wu). With four walkers inside so wide a cone the game may hold another Elite than the one the crosshair is on, which would look like a shot that was not led.

Only Reach was measured.

## Test 7. Quick looks at what was changed without a boot

### 7a. Spartan Laser radius (boot `h4`)

**Staged.** `storm_spartan_laser_beam_impact` Radius Max 0 to 0.6 (two picks of +0.3). No god shield on this copy, so damage to the shooter shows on the shield bar.

**From data.** Halo 4 has two laser damage tags. `storm_spartan_laser_beam` already ships Radius Max 0.6 (damage 0 to 40); the card writes the other one, `..._beam_impact` (damage 100, radius 0 / 0).

**Seen** (user, 2026-12-22). "The Spartan laser does hurt myself when fired at the ground."

**What it means for the card.** With two picks the hit is a blast, and it reaches the shooter at point-blank range. How much it takes off was not reported; one pick (0.3) was not looked at.

### 7b. Enforcer shield panels (boot `h2`)

**Staged.** `left_shield` Maximum Shield Vitality 50 to 500; `right_shield` left at 50 as the control on the same Enforcer. The camp's allied squads are blind and deaf on this copy so the panels are the player's.

**Seen** (user, 2026-12-22). "I think the left shield panel has less hp than the other. Notably the other also doesn't show a damage response by changing color. Also, not all weapons can damage these shields I think, so I used the Ghost at the end."

**What it means for the card.** The field acts: one panel outlasts the other. The weaker one is on the viewer's left, so the tag named `right_shield` is the Enforcer's own right. Two side notes for the card: the panel with ten times the vitality shows no colour change while it is being shot (the colour follows the share of vitality lost, so a raised panel gives less feedback), and not every weapon hurts the panels.

### 7c. Plasma Pistol misfire (boot `h4`)

**Staged.** Halo 4 Plasma Pistol (both tags) `Age Misfire Chance` 0 to 0.25, `Age Misfire Start` 0.

**From data.** Plugin: start = "the age threshold when the weapon begins to misfire", chance = "at age 1.0, the misfire chance per shot". Read literally, a start of 0 means the chance climbs from nothing at a full battery to 0.25 at an empty one.

**Seen** (user, 2026-12-22). "Not a single Missfire on the Plasma Pistol."

**What it means for the card.** No misfire was seen with the card as built (chance +0.25, start left at 0). Three explanations fit, and I named only two at first: the gun cannot misfire at all; a start of 0 switches the mechanism off (every weapon that does misfire in any of the games ships a start of 0.9); or the chance was simply too small where the gun was fired. Read literally, the chance grows from nothing at a full battery to 0.25 at an empty one, so above half a battery it is under one shot in eight. How far the battery was drained was not reported (asked back on 2026-12-22). "The card does nothing" was said too early.

**Follow-up staged** (boot `h4b`), to tell the three apart, both weapons fired down to empty: Plasma Pistol with start 0.5 and chance 1.0 (below half a battery shots should fail, more and more towards empty, if the gun can misfire), Storm Rifle with start 0 and chance 1.0 (shots should fail from early on, about every second one at half a battery, if a start of 0 is a valid start). Storm Rifle fails = the built card works and only its chance is small near a full battery; only the Plasma Pistol fails = the card needs a start above 0; neither fails even near empty = no misfire in Halo 4.

**Seen, follow-up** (user, 2026-12-22, boot `h4b`). "Plasma Pistol missfires and fails more often the further battery drops." "Storm Rifle does not missfire." And on the first staging: "On the last Plasma Pistol test I also ran the battery dry, just like on this one."

**What it means for the card, final.** The Halo 4 Plasma Pistol can misfire, and the chance grows with the battery's age as the plugin says. A start of 0 switches the mechanism off: the same pistol, run dry, never misfired with start 0 and chance 0.25, and the Storm Rifle never misfired with start 0 and the highest chance. So the reversed-only Misfire card as built (chance +0.25, start left at 0) is dead; it needs a start above 0 (0.5 works; every shipped weapon that misfires holds 0.9). The third explanation I had added, a chance too small to show, is ruled out by the dry run.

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

**Seen** (user, 2026-12-22). "Infection and Combat were cloaked, carrier wasn't. The Infection move away initially but then return and 'look' like they behaved normally. Of the Combat forms, some stood there and did nothing, some eventually started moving against me without attacking."

**What it means for the card.** Test A is answered: in Halo 3 the model flag cloaks a biped and the Infection Form creature, and the unflagged Carrier stays visible. The creature route works; `Assassins: Infection Form` can stay in Halo 3. Reach and Halo 4 use the same route and were not looked at. One thing became a question only after Halo 2's boots, where the same flag draws nothing at all: whether "cloaked" in Halo 3 meant the usual shimmer or an enemy that cannot be seen. Asked back on 2026-12-22. The Combat Forms' passive behaviour is most likely my staging (unarmed, in a squad without zone or objective, inside a vignette written for swarms) and says nothing about the flag; this boot does not separate the two.

**Restaged** (boot `camo3b`). The user, asked back: "For Halo 3 Cortana, I can't remember if they were shimmering for sure, so we should retest it." The same squad at the same place, with three readings side by side:

| Spots | Who | Cloaked by |
|---|---|---|
| 01 to 05 | Infection Forms, five swarms of five | the model flag (creature route) |
| 06, 07, 08 | Combat Forms: Elite, human, Brute | the model flag |
| 09 | Carrier Form | the CHARACTER's flag `has active camo` (char General Flags bit 9), no model flag |
| 10 | Tank Form (pure form) | nothing: the control |

The Carrier is a side look that costs no boot: `has active camo` is the route the shipped Arbiter uses in this very map (`dervish`, General Flags 0x2A4), and in Reach `elite_specops` sets it. If the model flag turns out to draw nothing in Halo 3 as in Halo 2, this would be the next route to try; if the Carrier shimmers, it is one. Read back: the four models flagged as before, the Carrier's character flag on, the Tank Form untouched. The answer wanted per group is one of three: plainly visible, cloaked with the usual shimmer, or nothing to be seen at all.

**Seen** (user, 2026-12-22, boot `camo3b`). "1. Flood Infections shimmer. 2. Carrier Form visible. 3. Tank Pure Form visible. 4. Combat Forms are shimmering."

**What it means for the card.** Settled for Halo 3: the model flag is a real cloak, shimmer included, on a biped (the three Combat Forms) and on the Infection Form creature. That is unlike Halo 2, where the same flag alone draws nothing. `Assassins: Infection Form` and the biped route stand as they are in Halo 3. The character's own flag `has active camo` did nothing on the Carrier Form: on its own it is no route. The untouched Tank Form looked normal. A Carrier Form under the model flag was never staged: in `camo3` it was the unflagged control, here it carried the character flag only.

### Test B. Halo 2: the model flag on its own (boot `camo2`, Gravemind)

**Staged.** Gravemind starts with the Chief alone in the council chamber. Its encounter script places two squads at once: `council_brute_ini`, two Honor Guard Brutes on the pedestal (the `council_ped` device, about 8 wu from the start), and `council_grunt_ini`.

- `council_brute_ini` loses its initial order (`council_brute_ini` to none).
- `Assassins: Brute` and `Assassins: Infection Form` go through the handler. Its rows: "camo order flag on 54 order(s) (76 squad(s)); Active Camo Always On: brute; 2 squad(s) have no initial order (the model flag only)" and "Active Camo Always On: flood_infection; 3 squad(s) have no initial order (the model flag only)". The 54 order bits are then cleared again, so on this copy no order cloaks a Brute and whatever is cloaked is cloaked by its model. The three orders the level itself ships with the bit (its stealth Elites) keep it.
- `(wake ai_council_orders)` is skipped (one relink): that script hands the floor squads an order as soon as the player stands in a quarter of the room. Without it the two Brutes keep no order until the level's own berserk script gives the survivor its first one (`ai_set_orders council_brute_ini council_floor_all`) when the other is dead. That makes the order change something the player triggers.
- `council_grunt_ini` becomes four swarms of three Infection Forms without an order and without the Grunts' command scripts. The Grunts start at the room's centre, where the player stands, so the swarms were moved to four starting locations of the upper gallery (12 to 15 wu away, 3.6 wu up), and the squad was taken out of the floor's squad group so a swarm that stays up there cannot hold up the next wave.
- When the two Brutes are dead the level sends Brutes and Grunts through the side doors. Those Brutes spawn with an ordinary order (no bit) and a flagged model; the Grunts are not flagged and are the control.

Read back: models with the bit `brute`, `flood_infection` (none before); no Brute squad's initial order carries the camo bit; the script dump differs in the one skipped call. God shield, double run speed, and a Covenant Carbine at the start whose shot kills (its slug damage x1000).

**Seen** (user, 2026-12-22). "1. The two start Brutes are cloaked. 2. No Infection forms at the gallery. 3. The berserked Brute stays cloaked. 4. The Brutes from the side doors are cloaked while the Grunts are not. The H2 Brutes are also missing the cloaked effect, which makes them impossible to be seen. We should try to apply it, if possible."

**What it means for the card.** Test B is answered for the biped: the model flag alone cloaks in Halo 2, with no order at all, after the first order, and with an ordinary order from the first moment; the unflagged Grunts stay visible. It outlasts an order change, which the order bit does not. But the cloak is total: nothing is drawn, not even the shimmer. For the Infection Forms nothing can be said: with a cloak that shows nothing, "none on the gallery" cannot tell absent from invisible.

**From data: why nothing is drawn.** In Halo 2 every model names its own `Active Camo Shader` (hlmt +0x94). Only four character models ship one: `elite`, `grunt`, `masterchief`, `dervish`, each its own instance of the template `active_camo_opaque`. `brute`, `jackal`, `hunter`, `bugger`, `flood_infection`, the Flood forms, the Sentinels and the Enforcer have none, so a cloaked one has nothing to be drawn with. The same would hold for the order bit's camo on those species.

**Restaged** (boot `camo2b`, on the user's word: "Let's try lending a cloak shader to other entities in H2"). As `camo2`, and:

| Model | Shader lent | Where it shows |
|---|---|---|
| `brute` | the Elite's | the two Honor Guard Brutes at the start, and the Brutes through the side doors |
| `jackal` | the Grunt's | the squads of the left doors are Jackals now (the right doors keep Grunts, unflagged: the control) |
| `flood_infection` | the Grunt's | four swarms at the start: two on the upper gallery, two on the floor about 30 m from the start |

`Assassins: Brute`, `Assassins: Jackal` and `Assassins: Infection Form` went through the handler; the 74 order bits it set are cleared again as before. Read back: seven character models hold a shader, the three new ones with the lent paths.

**Seen** (user, 2026-12-22, boot `camo2b`). "1. Brutes don't shimmer, completely invisible. 2. No Infection forms found. 3. Berserked Brutes look the same. 4. Grunts look normal, Jackal and Brutes are completely invisible. 5. No cloak to be judged."

**What it means.** Lending a shader changes nothing under the model flag. So the missing shader is not what makes a flag-cloaked unit invisible, or not alone. Two things were never separated, and the next copy does that: whether the model flag draws nothing on any model, also one that ships its own shader; and what the order bit's camo, the route the user had seen working, looks like on a model with its own shader, with a lent one, with none. The Infection Forms were not found in two boots; whether my staging spawns them at all is unknown, and they are left out now.

**Restaged** (boot `camo2c`). Four Assassins cards through the handler (Elite, Brute, Jackal, Grunt); then the model flags it set are cleared again except the Elite's, and this time its order bits stay (125 orders).

| Who | Where | Cloaked by | Model's shader |
|---|---|---|---|
| two Elites | at the start, next to the player | the model flag alone (no order) | its own |
| two Honor Guard Brutes | at the start, on the platform | the order bit alone | the Elite's, lent |
| Grunts | through one side's doors | the order bit alone | its own |
| Brutes | through the doors | the order bit alone | the Elite's, lent |
| Jackals | through the other side's doors | the order bit alone | none |

What each outcome means: Elites invisible = the model flag draws nothing whatever the model, and is no route to a cloak that can be seen. Grunts shimmer = the order bit gives the usual cloak. Brutes shimmer too = a lent shader works under the order bit, so any species can be cloaked visibly that way. Jackals invisible = without a shader the order bit's cloak is total as well. The berserk Brute moves to an order without the bit and should show itself, as the user saw earlier.

**Seen** (user, 2026-12-22, boot `camo2c`). "1. The Two Elites are invisible, but I can't see their cloak. The Crosshair turns red against these. 2. The Two Honor Guard Brutes are now invisible with their cloak shimmering. The Crosshair doesn't turn red against these. 3. The berserked Brute lost it's cloak. 4. The Grunts have a functional cloak and the Brutes as well. The Jackal have a functional cloak, their shield is visible. Crosshair doesn't work against the Jackal, but against the Grunts. The Crosshair might not be a reliable tell sign though."

**What it means for the card: Halo 2, settled.**

- **The model flag is no cloak.** It draws nothing at all, also on a model that ships its own shader (the Elites), and the game does not treat the unit as cloaked (the crosshair turns red on it). An enemy under it is simply invisible.
- **The order bit is the cloak.** It gave the real effect, shimmer included, on every species tried: Grunt, Brute, Jackal.
- **The model's shader is not what the cloak needs.** The Jackal's model has none and cloaked properly. So the shader lent to the Brutes was most likely not needed either; a Brute under the order bit without it was not looked at. A Jackal's shield stays visible while it is cloaked.
- **The order bit's cloak drops on an order change** (the berserk Brute), as seen before. Nothing found here keeps it across one.

For the handler as it stands since 4dfd6459: in Halo 2 it sets the order bit and the model flag together, and for a squad without an initial order the model flag alone. By these boots the model flag makes those enemies invisible without a cloak. What the two together look like was not staged (every flagged unit seen was invisible); the Infection Forms were never found in my staging and stay unanswered.

**Restaged** (boot `camo2d`). The user on that: "If the camo flag doesn't hurt, we might as well keep it, unless it's noise." So this copy holds the handler's output as it is, for `Assassins: Brute`, `Assassins: Grunt` and `Assassins: Jackal`: the order bit on 106 orders and the model flag on `brute`, `grunt` and `jackal`, nothing cleared afterwards, no shader lent.

| Who | Where | Cloaked by |
|---|---|---|
| two Honor Guard Brutes, two Grunts | at the start | order bit and model flag |
| the Honor Guard Brute that is left when the other is dead | the same | the model flag alone: the level moves him to `council_floor_all`, an order without the bit |
| Grunts, Jackals, Brutes | through the side doors | order bit and model flag |

The same squads under the order bit alone, in the boot before: all shimmered, and the Brute that was left lost his cloak and could be seen. What each outcome means now: everything shimmers as before and the last Brute shows himself = the flag adds nothing beside the bit, it is noise. Everything shimmers and the last Brute cannot be seen at all = the flag does harm exactly where an order changes: an enemy that should have lost his cloak becomes impossible to see. Nothing can be seen from the start = the flag takes the shimmer away even under the bit, and has to go. The start Grunts were taken out of the floor's squad group so that the doors open when the two Brutes are dead, whether or not the Grunts can be found. Three squads of these species have no initial order on this level and so carry the flag alone (`room_a_tube_fodder`, `ext_b_jackal_b`, `ext_b_jackal_c`); they come later in the level and are not part of the look.

**Seen** (user, 2026-12-22, boot `camo2d`). "1. Brutes shimmer as they did last time. The grunts as well. 2. The enraged brute kept it's invisibility, shimmering. 3. Grunts, Jackals and Brutes are invisible. This time the Jackal shield is also invisible, which is pretty rude, but something I have seen in Halo Reach before."

**What it means for the card.** None of the three outcomes written down before the boot: the flag turned out to do something useful.

- **Beside the order bit the flag does not hurt.** The start Brutes and Grunts shimmered as under the bit alone.
- **It is not noise.** Two things differ from the boot before, where the same squads carried the bit alone: the Honor Guard Brute who is moved to an order without the bit KEEPS his cloak, shimmer included (he lost it then), and a cloaked Jackal's shield is hidden too (it stayed visible then). With the flag an Assassins enemy stays cloaked whatever the level's scripts do with its orders.
- **The flag alone, with no order bit ever, still draws nothing** (the Elites of `camo2c`, the Brutes and Jackals of `camo2` and `camo2b`). That is the case of a squad without an initial order: on Gravemind the three squads named above, not looked at in this boot. Whether such a squad is better left invisible without a cloak or given an order with the bit is for the card session and the user.
- Point 3 says "invisible" where point 1 says "shimmer". I took it as cloaked like the start squads (the same bit and flag), with the Jackal's shield as the one difference the user names. The user, asked (2026-12-23): "Cloaked like the start Brutes, not as nothing drawn is correct."

By the user's rule ("If the camo flag doesn't hurt, we might as well keep it, unless it's noise") the flag stays. The Infection Forms were never found in my staging and stay unanswered.

**The user's decisions on the two open points** (2026-12-23). "Halo 2 squads without an initial order: give them an order with the bit, if it doesn't interfere with their behavior." "Halo 2 Infection Forms: Stage them visibly."

**From data: how many squads, and whether an order without areas is a thing the game knows.** All 13 levels read.

- 153 squads have no initial order. Of the characters the Assassins cards reach: Elite 14 (and 7 Spec Ops, 1 Ranger), Infection Form 10, Brute 7, Grunt 4 (and 1 Heretic Grunt), Jackal Sniper 2. 58 more name no squad character at all (their locations do). For the Infection Form it is the common case, 10 of the 28 Infection squads: both of Gravemind, all five of High Charity, two of The Oracle, the one of Quarantine Zone.
- Bungie ships orders without a single area, and 21 of them are some squad's initial order (29 squads): on Gravemind itself the Cortana squads' seven (`cortana_0` to `cortana_4`, `cortana_jail`), on Sacred Icon `gap_phantom` (no style and no forced status either: wholly blank), on Old Mombasa `e12_cov_inf0_3_init` and five more, three on New Mombasa, three on The Great Journey, one on Quarantine Zone. So a blank order is a shape the engine knows. What the data cannot say is whether an actor under one still moves and fights like an actor with no order: several of the shipped ones hold a squad in a forced status until an order ending fires.
- Gravemind's own two Infection squads (`c07_infection`, `c07_infection_old`) are the opening cinematic's; the level fields none in play.
- **Why the Infection Forms of `camo2` and `camo2b` could not be found, cloak or no cloak.** The four points the start Grunts run to (`council/p0` to `p3`) are the only positions of the Grunts' retreat area, and the door squads spawn on the same spots: they lie inside the closets behind the side doors. The two "floor" swarms of `camo2b` sat on `p1` and `p2`, behind doors. (The gallery swarms were in the open, 3.6 wu up.)

**Restaged** (boot `camo2e`). No card goes through the handler and no model is flagged, so whatever has no order bit is plainly visible. A new order `u5_blank_camo` is appended to the level's Orders (the 212th): no areas, no style, no forced combat status, the Active Camo bit and nothing else. The two squads the level places at once are dealt alike, one to each side of the pedestal:

| Side | Squad | Initial order | Who |
|---|---|---|---|
| left | `council_grunt_ini` | none | two Brutes with Brute Plasma Rifles 6 and 4 wu ahead, 4 wu to the left; eight Infection Forms in two swarms 2 and 0.5 wu ahead, 4 wu to the left |
| right | `council_brute_ini` | `u5_blank_camo` | the same, mirrored to the right |

Both squads: squad character Infection Form with a Swarm Count of 4 on two locations, as the game's native Infection squads are built; the Brutes are location overrides; team 7 (the level's Grunts'), no rank upgrade; every spot is a firing position of the floor areas round the start. The swarm locations run `cs_council_grunt_c` with its `cs_go_to` skipped (one relink), which leaves the abort-on-damage rule and the script's own wait: a swarm should sit where it is placed until one of it is shot. `(wake ai_council_orders)` and `(wake ai_council_brutes_berserk)` are skipped, so no script hands anyone an order or sets anyone berserk. The script dump differs from the untouched level's in those three places only. God shield, double run speed, the Carbine at the start.

What each outcome means:

- **Left swarms seen:** the staging spawns Infection Forms. If not even these show, the conversion is at fault and the answer has to come from a level that fields them in play (High Charity).
- **Right swarms shimmer:** the order bit cloaks the creature too, and the blank order is the route for the Infection squads. **Plainly visible:** the bit does nothing for a creature in Halo 2. **Nothing there while the left ones are:** cloaked without a shimmer, or absent; a shot into the spot tells.
- **Right Brutes shimmer:** the bit works from a new order without areas.
- **Right Brutes move and fight like the left ones:** a blank order does not interfere, and the handler can give every order-less squad of a cloaked species one. **They stand rooted, or do not attack:** an order without areas pins them, and the route would need areas (the squad's zone) or stays as it is.

Not known before the boot: whether a creature obeys the holding script (if not, the swarms attack at once and the look is a short one), and whether Brutes with no order and no zone do anything but stand (the Honor Guards of `camo2` were in that state, but invisible, so how they acted is not on record).

**Seen** (user, 2026-12-23, boot `camo2e`). "1. Left infection forms there and plainly visible. 2. Right infection forms there and plainly visible. 3. Right Brutes shimmering. 4. Both Brute groups stay in place but shoot. One of the invisible ones broke out once to melee me, but then continued the same behavior. Even when only one was left and it was berserking, it didn't move away."

**What it means for the card.**

- **The order bit does not cloak the Infection Form.** Under the same order that made the Brutes beside them shimmer, the swarms were plainly visible. In Halo 2 the bit is a cloak for bipeds only. A blank order is therefore no route for the Infection squads; what is left for them is the model flag, which has never been looked at on a creature in the open (next copy).
- **The staging works:** Infection Forms spawn from a squad dealt this way, on the open floor, and they sit under the holding script.
- **The bit works from a new order without areas:** the right Brutes shimmered.
- **A blank order does not interfere.** Both groups did the same thing: stood where they were placed and shot, one cloaked Brute stepping out once for a melee. With no order and with the blank order alike. So the user's condition holds for what was staged: a squad without an initial order and without a zone.
- **From data, what that covers.** Of the 153 order-less squads 135 have no zone either. Of the 18 that have one, seven are of species the cards reach: two Infection squads (The Oracle), two Elite squads and two Grunt squads on Delta Halo that are Phantom and turret crews by their names (`bridge_phantom_01` / `_02`, `temple_ent_turrets_03` / `_04`), and one free squad, the Elite Rangers of Regret (`ranger`). That one squad is the case this boot does not cover.

**Restaged** (boot `camo2f`): the same copy with one change, the card `Assassins: Infection Form` through the real handler. Its row: "camo order flag on 1 order(s) (1 squad(s)); Active Camo Always On: flood_infection; 3 squad(s) have no initial order (the model flag only)". Read back: the one model flagged is `flood_infection`; the order bit it set is the blank order's own. So the left swarms carry the model flag alone and the right swarms the flag and the bit; the Brutes are as before (left plainly visible, right shimmering) and show that the squads were placed.

What each outcome means, against the boot before, in which both swarms were plainly visible on these very spots:

- **Both still plainly visible:** the flag does nothing for a creature in Halo 2 either. The card cannot cloak an Infection Form there and has to leave Halo 2.
- **Both gone** (a shot into the spot, or walking into it, brings them out): the flag hides the creature wholly, without a shimmer, as it does a biped. The card would make Infection Forms unseeable in Halo 2: keep that or drop it, the user's call.
- **Left gone, right shimmering:** flag and bit together give the creature a cloak that can be seen; the blank order is the route after all, with the flag.
- **Both shimmer:** the flag alone is a real cloak on a creature, unlike on a biped.

**Seen** (user, 2026-12-23, boot `camo2f`). "Both groups are completely invisible. Check if there is another path for them to create the shimmer. If not, drop them from H2 only."

**What it means.** In Halo 2 the model flag hides an Infection Form wholly, without a shimmer, exactly as it does a biped, and the order bit adds nothing on a creature. As the handler stands, `Assassins: Infection Form` makes the Infection Forms of Halo 2 impossible to see.

**From data: is there another route?** Every field of Halo 2's tags and every script function with camo in its name:

| Where | What | Reaches a creature? |
|---|---|---|
| scenario order flag `Active Camo`; scripts `ai_set_active_camo`, `unit_set_active_camo`; equipment powerup `Active Camouflage` | the unit's cloak: the one that shimmers, and gives way when the unit moves, fires or is hit (weapon `Active Camo Ding`, damage effect `Active Camouflage Damage`) | no: a creature is not a unit. Seen: the order bit did nothing on the swarms. |
| model `Active Camo Always On` | always on, at full strength | yes, and it hides wholly (seen) |
| model `Active Camo Always Merge` / `Never Merge`, model `Active Camo Shader`, shader flag `No Active Camo`, shader template flag `Force Active Camo` | how a cloaked model is drawn | they do not switch a cloak on; a lent shader changed nothing (boot `camo2b`) |
| globals, Rasterizer Data | TWO looks side by side: `Refraction Amount` 11, `Distance Falloff` 22, `Tint Color` (0.843, 0.839, 0.914), and `Hyper-Stealth Refraction` 9, `Hyper-Stealth Distance Falloff` 9, `Hyper-Stealth Tint Color` (1, 1, 1) | global: every object |

So no second switch exists for a creature. The one candidate is the look itself. The shader passes read two amounts from an object (`Object Active Camo Amount`, `Object Super Camo Amount`), and the globals hold two looks. If the always-on flag draws its object in the second look, its untinted refraction that fades within 9 wu is why nothing can be seen, and a stronger second look would be a cloak that shows, on a creature and on a biped alike. Map data cannot say which look the flag uses; that takes a boot.

**Restaged** (boot `camo2g`): the copy before with two changes. The second look is made plainly stronger than the first: Hyper-Stealth Refraction 9 to 20, Distance Falloff 9 to 40, Tint Color white to (0.6, 0.65, 0.9), a bluish glass. And `Assassins: Brute` goes through the handler as well, so the Brute model is flagged: the left Brutes (no order) carry the flag alone, which made bipeds unseeable in every boot so far, and the right Brutes the flag and the bit.

| Who | Cloaked by | In the boots before |
|---|---|---|
| left Infection Forms, left Brutes | the model flag alone | nothing to be seen |
| right Infection Forms | the model flag (the bit does nothing for them) | nothing to be seen |
| right Brutes | the model flag and the order bit | the usual shimmering cloak (boot `camo2d`) |

What each outcome means:

- **Bluish glassy shapes where the swarms sit and where the left Brutes stand:** the flag draws in the second look, and that look can be set. There is a route: a card value on the globals, which makes every always-on object show. The strength staged here is deliberately heavy; the first look's own numbers would make it match the ordinary cloak.
- **Still nothing on the left and nothing where the swarms sit:** the second look is not what the flag uses. No route is left; by the user's word the card leaves Halo 2, and only Halo 2.
- **The right Brutes look different from the usual cloak:** the second look also plays into a unit's cloak; worth a line in the report either way.

A caution for the route, if it works: the setting is global. It changes whatever else the game draws in the second look, and map data does not say what that is.

**Seen** (user, 2026-12-25, boot `camo2g`). "Right Brutes have the usual shimmer, left Brutes and the Infection forms are completely invisible."

**What it means: no route; the card leaves Halo 2.** A second look with about twice the first look's refraction and reach and a heavy tint changed nothing: not on the Brutes that carry the flag alone, not on the Infection Forms, and not on the cloak of the right Brutes. So the always-on flag does not draw its object in the Hyper-Stealth look, and that look plays no part in a unit's cloak either. (Which graphics mode the boot ran in was not asked.)

The first look is no candidate, by reasoning and not by a boot: it is the visible one of the two (it ships its tint and reaches 22 wu), and an object under the flag alone, standing 4 to 8 wu from the player, showed nothing of it in any boot. What the flag does in Halo 2 is hide the object wholly, and no field of the tags says how it is drawn while hidden.

By the user's word of 2026-12-23 ("If not, drop them from H2 only") `Assassins: Infection Form` leaves Halo 2, and only Halo 2: in Halo 3 the same flag is a real cloak on the creature (test A). The card session carries that out.

Nothing changes for the bipeds of Halo 2: the order bit is their cloak, the flag stays beside it (the user's rule), and a squad without an order needs the blank order with the bit (boot `camo2e`), because the flag alone hides it wholly and no look can be set to change that.

**Test B is closed.**

## Do the Reach results need a boot in the other games? (from data, 2026-12-22)

The user's question: "Do we need to test recharge, ramp, rate of fire and Target Leading in other games?" Recommendation: **no boot for any of the four**, for two different reasons.

**Recharge and ramp: a card that writes both members is right whichever one a game reads.** Both results are of one kind: the tag holds a time and a rate, and Reach reads the rate. All five later games hold both members of both pairs, and on every shipped tag the rate is exactly 1 / time (a time of 0 stands for "at once": 1000 for the recharge and for Halo 2's barrels, 30, one tick, for the later games' barrels). That is a value the build tool derives from the time, in every game.

| Game (level read) | Shield recharge: velocity x time | Body recharge | Rate of fire acceleration: rate x time | Deceleration |
|---|---|---|---|---|
| Halo 2 (Gravemind) | 1 on 8 of 19, the other 11: time 0, velocity 1000 | 1 on 4, the other 15 both 0 | 1 on 10 of 33, the other 23: time 0, rate 1000 | 1 on 10, 23 at 0 / 1000 |
| Halo 3 (Cortana) | 1 on 16 of 32, 16 at 0 / 1000 | 1 on 16, 16 both 0 | 1 on 9 of 34, 25 at 0 / 30 | 1 on 9, 25 at 0 / 30 |
| ODST (Tayari Plaza) | 1 on 25 of 48, 23 at 0 / 1000 | 1 on 24, 24 both 0 | 1 on 17 of 54, 37 at 0 / 30 | 1 on 17, 37 at 0 / 30 |
| Reach (Lone Wolf) | 1 on 12 of 30, 18 at 0 / 1000 | 1 on 11, 19 both 0 | 1 on 13 of 42, 29 at 0 / 30 | 1 on 14, 28 at 0 / 30 |
| Halo 4 (Requiem) | 1 on 8 of 14, 6 at 0 / 1000 | 1 on 3, 11 both 0 | 1 on 7 of 49, 42 at 0 / 30 | 1 on 8, 41 at 0 / 30 |

So the cards need no knowledge of which member each game reads: write the time and the rate by the tool's own rule (rate = 1 / time; time 0 = the game's "at once" value), and the tag is what the tool would have built. A boot per game would only tell which of two consistent fields is the live one.

**Rate Of Fire and Target Leading: the definition is word for word the same in all five games, and Reach behaved as it says.** The character plugin text of Halo 2, Halo 3, ODST, Reach and Halo 4 reads alike: Rate Of Fire "how many times per second we pull the trigger (zero = continuously held down)", Target Leading "how much we lead moving targets. 0.0= no prediction. 1.0= predict completely." Reach showed exactly that: 0 was the held trigger with the weapon's own rate, a number was that many pulls, Target Leading 0 never hit a strafing player and 1 did. One detail is not in the text and was measured in Reach only: a pull fires one shot even on an automatic and is capped neither by Rounds Per Second nor by Fire Recovery Time. A card that leans on that detail in another game (an enemy firing faster than the weapon's own rate) rests on Reach alone; if one does, a single station boot in that game settles it, and it is the only thing here I would spend a boot on.

## Rate Of Fire 0 and `zero_is` (the user's question, from data, 2026-12-22)

The user, after the last reports: "Rate Of Fire: Do we need to store the Rate of Fire for every enemy and every weapon they use to set the zero_is?"

**No. What a stored 0 stands for belongs to the weapon, not to the enemy, and the patcher can read it from the map.** By test 2c a 0 is the held trigger, and a held trigger fires the weapon's own rate: two enemies that hold the same weapon with a 0 fire alike. Each firing row names its weapon (a tag reference in the row), and that weapon's rate stands in its own tag in the same map. So nothing has to be stored per enemy: at most one number per weapon, and none at all if `zero_is` may say "the weapon's own rate" instead of a number. Today it takes a fixed number only, so that is a patcher change, for the card session.

How many rows it concerns, every baseline map of each game read (a row = one character's firing row for one weapon, with all its difficulty elements):

| Game | Firing rows | Rate Of Fire 0 | Weapons with a 0 row | Who owns the 0 rows |
|---|---|---|---|---|
| Halo 2 | 80 | 58 | 39 | `ai\generic` 30, `floodcombat_elite` 15, `sentinel_aggressor` 5, `generic_turret` 4, four more with 1 each |
| Halo 3 | 80 | 53 | 38 | `ai\generic` 29, `floodcombat_base` 8, `generic_turret`, `marine` and `monitor` 3 each, six more with 1 or 2 |
| ODST | 80 | 49, and 1 on some difficulties | 36 | `ai\generic` 30, `floodcombat_base` 8, `generic_turret` 3, `marine` 3, five more with 1 or 2 |
| Reach | 141 | 58 | 31 | `ai\generic` 31, `generic_playfight` 20, `elite` 2 (Assault Rifle, Spartan Laser), `spartan_generic` 2, `spartan_playfight` 2, `mule` 1 |
| Halo 4 | 150 | 60, and 1 on some difficulties | 36 | `ai\generic` 33, `generic_playfight` 11, `storm_cortana` 7, `storm_didact` 5, `storm_elite_wraith_m70` 3, `storm_elite_taxi_driver` 2 |

(The weapon counts include the rows whose weapon reference is empty, one group per game.) Most 0 rows are vehicle and turret guns, and most sit on the shared character `ai\generic`, whose rows an enemy without rows of its own inherits. A per-enemy card reaches only the rows its own character holds.

What "the weapon's own rate" is depends on the weapon's kind (the three kinds of `reports/rate_of_fire_categories.md`), and all three occur among the 0 rows:

- automatic (Assault Rifle, SMG, the chain guns, the beams): `Rounds Per Second`, rising to `Rounds Per Second Max` where the two differ;
- one shot a pull (Rocket Launcher, Shotgun, Gauss, the tank and Wraith cannons): 1 / `Fire Recovery Time`;
- burst and charge weapons (Halo 2's Battle Rifle and Carbine, the Spartan Laser; corrected 2026-12-30, review FA3: Halo 2's Carbine is no burst weapon, its trigger fires the second barrel, one shot a pull) and melee weapons (sword and hammer have no barrel at all): no single number. A rate card had better leave a 0 alone there.

That matches what test 2 read from Bungie's own rows: Reach's `ai\generic` ships 0 only where holding is how the weapon works (Assault Rifle, Focus Rifle, the Plasma Launcher and Spartan Laser with a burst as long as their charge, the Hunter's cannon, turrets, melee). A shipped 0 is a deliberate "hold", not an unset value, so for most of these rows the right treatment is to skip them; only on a plain automatic does a number stand for anything.

**The three rows that carry `zero_is` 1.0 today** (`halo.json`, read only; the other 36 Rate Of Fire rows carry none): `Elite / Rate of Fire` for Reach and for Halo 4 (the card is not offered in Halo 4) and the rate row of `Downpour: Hunter` for Reach. All three act on the Elite characters (`elite*`, `storm_elite*`) and read a stored 0 as one pull a second.

What they meet in Reach, read from the ten baselines: of the nine `elite*` characters only `elite` holds firing rows, seven of them, all for human weapons.

| Weapon | Rate Of Fire, four difficulty elements |
|---|---|
| Assault Rifle | 0 |
| DMR | 1.5 / 3 / 3 / 3 |
| Grenade Launcher | 1 |
| Magnum | 3 / 6 / 6 / 7 |
| Rocket Launcher | 1 / 1 / 1 / 2 |
| Sniper Rifle | 1 / 1.5 / 1.5 / 1.5 |
| Spartan Laser | 0 |

- **The card reaches no Covenant weapon.** No Elite character holds a row for one; those rows are `ai\generic`'s. So `Elite / Rate of Fire` changes an Elite's rate only with these seven human weapons, which he holds under an Armed card, and nothing with his own. The card's note ("they define Rate Of Fire as 0 ... no Elite tag in Reach ships one") holds for two of the seven rows; five ship a number.
- **1.0 is wrong for the Assault Rifle.** Held, it fires 10 rounds a second; read as 1.0 and multiplied by the card's 1.2 it becomes 1.2 shots a second, so the harder card makes him fire about an eighth as fast.
- **The Spartan Laser row is better left at 0.** It is a charge weapon, and a number is that many pulls: whether an enemy that lets go 1.2 times a second ever finishes the charge was not looked at.
- In Halo 4 the two one-mission Elites that hold rows (`storm_elite_taxi_driver`, `storm_elite_wraith_m70`) hold the same set, with the same two zeros and a Wraith mortar row at 0.

All of this is read from the tags and from test 2c, not seen in game.

One caution that rests on Reach alone (see the section above): a number is one shot a pull, capped neither by `Rounds Per Second` nor by `Fire Recovery Time`. A number written in place of a 0 on a one-shot-a-pull weapon (a Rocket Launcher's 1.25 a second, times 1.2) would let the enemy fire faster than the weapon's own recovery allows.

**The user on that** (2026-12-23). "So what is your suggestion? Read whether a Rate of Fire is zero and find the real number that needs to be changed? Because the cards would do nothing right now in these cases, that's why I suggested storing it and filling it in, so the Rate of Fire is in one place. But I'm not an expert on what is better computation wise. This seems to be a problem with multiple solutions. This is especially interesting for the Armed Grunts, who only get half the fire rate on two handed weapons not explosive."

**Suggestion: yes, read it when patching, through one helper that every place which changes a firing row uses.** The cost is nothing to weigh: one more tag read per 0 row, in maps that are open anyway. What decides it is that a stored number would repeat what the weapon's tag already says and would go stale silently with every port, every rebalanced port number and every weapon that gains a row. "In one place" is kept: the one place is the weapon's tag.

What the code does today (read, not changed):

| Where | A firing row that says 0 |
|---|---|
| Halo 2, Armed Grunts (`h2_enemy_weapons.grunt_rates`) | already does this: halves "the pattern's own rate, or the weapon's barrel rate where the pattern says 0", the barrel rate being `Rounds Per Second` (upper bound), else 1 / `Fire Recovery Time` |
| Halo 1, Armed Grunts (`h1_enemy_weapons.grunt_rate_rule`) | halves a stored number; a 0 is left alone and the note says so, by the decision of 2026-11-06 (review U3 B5: "zero = continuously held down", the Sniper Rifle and Sentinel Beam donors) |
| Halo 3, ODST, Reach, Halo 4, Armed Grunts (`h3_enemy_weapons.py`) | no Grunt half rate at all: an Armed Grunt fires a two-handed weapon at the full rate |
| The cards (`zero_is` on a target row) | a fixed number per row, read in place of an exact 0 when the step is applied and when the vanilla value is shown |

So the work, for the card session:

1. One helper, "the weapon's own held rate", with the rule Halo 2 already has: automatic = `Rounds Per Second` (upper bound), one shot a pull = 1 / `Fire Recovery Time`, burst / charge / melee = none.
2. `zero_is` may name that helper instead of a number. A row whose weapon has no rate is left at 0 and reported, not written.
3. The value the enhancer shows for such a row goes through the same helper, as `zero_is` does now, so that what is shown and what is patched stay the same number.
4. The Grunt half rate: Halo 1 could take the helper for its 0 rows, which would change the decision of 2026-11-06 and is the user's call; Halo 3 to Halo 4 need the rule itself, as private firing rows on the Grunt characters (what this session's `_own_firing_rows` does for Reach; the boots showed private rows act).

If the numbers should still stand in `halo.json` to be read there, generate the table from the maps and let the validator compare it with them, so that it cannot drift.

**The user's decisions** (2026-12-23). "We probably need to lift the Halo 1 exception then. This might still be grounded on old information. For Halo 3, ODST, Reach and Halo 4 the armed half rule hasn't reached those games yet, but we can apply it now. Agreed on Charge and melee weapons. I need clarification on the burst weapons and why they should keep the 0 and how they could benefit from a higher rate instead."

So, for the card session: the Halo 1 exception goes (a Grunt's 0 row gets the half rate from the weapon's own rate); the Armed Grunt half rate comes to Halo 3, ODST, Reach and Halo 4; charge and melee rows stay at 0.

**Burst weapons: the clarification.** A burst weapon fires several rounds a pull (`Shots Per Fire` above 1: the Battle Rifle's three). Its tag has no field that says how often a held trigger fires: `Rounds Per Second` is the spacing INSIDE the burst, and the pause between bursts is `Fire Recovery Time`. The weapon's own rate, in the unit the firing row uses (pulls a second), is therefore bursts a second = about 1 / (`Shots Per Fire` / `Rounds Per Second` + `Fire Recovery Time`): 2.17 for Halo 2's Battle Rifle, 2.08 for Halo 3's, 2.5 for Halo 4's. That is all "no single number" meant; it is one formula more, not a reason to leave the row alone.

Why I held back: two things about a number on a burst weapon are not measured.

- Is a pull one whole burst, or one round?
- Can pulls come faster than the weapon's own cadence? On the weapons measured in Reach they can: a number above the weapon's rate fired faster than a held trigger, past `Rounds Per Second` and past `Fire Recovery Time` alike.

Bungie's own rows say the answer matters. They carry numbers on both sides of the held cadence, up to several times above it:

| Weapon | Held cadence, bursts a second | Shipped rows, pulls a second |
|---|---|---|
| Battle Rifle, Halo 3 and ODST | 2.08 | 3.0 and 5.5 |
| Battle Rifle, Halo 4 | 2.5 | 1.5 and 3.0 |
| LightRifle, Halo 4 | 2.5 | 1, 4 and 9 |
| Carbine, Halo 2 (one round a pull; corrected 2026-12-30, review FA3: "two rounds a pull" and 2.07 were read off the weapon's unused first barrel, its trigger fires the second: one shot, 0.14 s recovery) | 7.14 | 4 and 6 |
| Battle Rifle, Halo 2 | 2.17 | 0 (held), on `ai\generic` and the Flood Elite |

How a burst weapon gains from a higher rate: if pulls beat the recovery as they do on the other weapons, a number above the cadence fires more bursts a second than a held trigger can (the recovery pause is skipped; only the burst's own length is left as a limit), so a rate card works on a 0 row by writing the cadence times its step. If the weapon caps the pulls, every number from the cadence up is the same as 0, and a rate card can only slow such a weapon down. Slowing works either way: a number below the cadence is that many bursts.

**Found on the way: Halo 2's helper is wrong for a burst weapon.** It takes `Rounds Per Second` where there is one, so it reads the Battle Rifle as 15. Run on Gravemind in memory, the Armed pass writes "Grunt half rate: battle_rifle ... rate 7.5 / 7.5": seven and a half pulls a second against a held cadence of 2.17. Whatever a pull turns out to be, that is no half rate (the Carbine is right, 2 / 3, because `ai\generic` ships numbers for it). The shared helper needs the cadence formula for `Shots Per Fire` above 1.

**Staged** (boot `burst`, Lone Wolf). Reach's infantry has no burst weapon, so the Needle Rifle is made one: bursts of 3 rounds, 6 rounds a second inside the burst (half a second long), `Fire Recovery Time` 1 s. A held trigger then gives one burst every 1.5 s. Four stations of the rig that worked before (unkillable Elites that stand, fire within 5 wu, in volleys of 6 s with 1.5 s between), 25 to 60 m from the start and 13 wu or more apart:

| Station | Pulls a second | Expected in one 6 s volley |
|---|---|---|
| white Ultra | 0 (held) | 4 bursts |
| blue Minor | 1 | 6 bursts = pulls beat the recovery; 4 = the weapon caps them; 6 single rounds = a pull is one round |
| gold General | 2 | 12 bursts, back to back = pulls beat the recovery; 4 = capped |
| red Officer | 5 | 12 = only the burst's own length limits; more = a new pull cuts into a burst; 4 = capped |

Only Reach is measured by this, on a weapon made a burst weapon by its tag; Halo 2, where the two 0 rows are, is not.

**Seen** (user, 2026-12-23, boot `burst`). "White Ultra 3 x 3 bursts clearly distinct. Blue Minor 6 shots, 3 trails each. Gold General 10 shots, 3 trails each. Red Officer 25 shots, 3 trails each. The 3 trails means each shot was actually firing the 3 shots at once."

| Station | Pulls a second | Seen in one 6 s volley | Rounds |
|---|---|---|---|
| white Ultra | 0 (held) | 3 bursts of 3, clearly distinct | 9 |
| blue Minor | 1 | 6 pulls, three rounds at once each | 18 |
| gold General | 2 | 10 pulls, three at once each | 30 |
| red Officer | 5 | 25 pulls, three at once each | 75 |

**What it means for the cards: burst weapons are settled, for Reach.**

- **A pull is the whole burst.** Every pull fired all three rounds, and fired them at once ("3 trails each"): under a number the spacing inside the burst (`Rounds Per Second`) plays no part.
- **Pulls are capped by nothing of the weapon's.** Not by `Fire Recovery Time` (1 pull a second fired 6 bursts where the held trigger managed 3) and not by the burst's own length (5 pulls a second fired 25). As on the weapons measured before, a number is simply that many pulls.
- **So a burst weapon gains more from a number than any other weapon:** rounds a second = the number times `Shots Per Fire`. Five pulls made eight times the rounds of the held trigger here.
- **A 0 on a burst weapon stands for its held cadence in bursts a second.** Held gave 3 bursts a volley where the formula above gave 4, so the true cadence is a little under the formula (about one burst every 2 s here, not every 1.5 s). For a helper the formula is near enough; it errs towards a slightly higher number.
- **Read with this, the shipped rows are strong:** Halo 3's Battle Rifle rows of 3.0 and 5.5 pulls would be 9 and 16.5 rounds a second against 6 from a held trigger, and Halo 2's Armed Grunt with its 7.5 pulls would fire 22 rounds a second, three and a half times a held Battle Rifle. Both only if those games behave as Reach does; neither was measured there. The fix for the Grunt is right either way: half the held cadence is about one pull a second, which is a half rate whether or not the weapon caps pulls.
- **For a rate card on a burst row:** the step multiplies whole bursts. A step sized for single rounds is three times as strong on a Battle Rifle.

### Decimal numbers (the user's question, 2026-12-25)

The user, after the burst result: "Can we try decimal values as well? Maybe they work and give more reasonable steps for Burst Weapons."

**From data.** The field is a real number, and every game ships decimals in it, on burst weapons and below 1 as well (the scan of 2026-12-22, every enemy firing row of every baseline):

| Game | Decimal values in the shipped rows |
|---|---|
| Halo 2 | 0.75 (Sniper Rifle, Beam Rifle), 0.5 (Energy Sword) |
| Halo 3 | 1.5 and 2.5 (Magnum), 2.5 (Fuel Rod Gun), 3.34 (Brute Shot), 5.5 (Battle Rifle, Carbine) |
| ODST | Halo 3's, and 0.25 (Rocket Launcher), 0.5 (Fuel Rod Gun), 4.5 (the ODST pistol) |
| Reach | 1.25 (anti-air cannon), 1.5 (DMR, Needle Rifle, Needler, Sniper Rifle, Fuel Rod Gun), 2.5 (Needler, Fuel Rod Gun), 3.5 (Plasma Rifle, Spike Rifle), 4.25 (Plasma Repeater), 4.5 (Concussion Rifle, plasma turret), 6.5 and 8.5 (Plasma Rifle); nothing below 1 |
| Halo 4 | 0.12 (the anti-vehicle plasma turret), 1.5 (Battle Rifle, DMR, Carbine, Sniper Rifle), 2.5 (Fuel Rod Cannon), 3.5 (Needler, Plasma Pistol), 4.25 (Storm Rifle) |

So the makers wrote decimals wherever they wanted them, which says they are meant to count; a count in game is still the proof.

**The cards write decimals already.** Read from `halo.json` (read only): every row that names the field, 39 of them, steps by multiplying, x1.2, x1.1 or x2 a pick. A pick on a row of 3 writes 3.6, on a burst row as on any other, and the step is the same share of the weapon's fire whatever a pull is worth. So whether the game counts the fraction matters for every rate card and for the Grunt half rate (half of the Battle Rifle's 2.17 is 1.085), not only for burst weapons. What is too coarse for a burst weapon is a whole number put in place of a 0 (`zero_is` 1.0), not the step.

**Staged** (boot `burst2`, Lone Wolf). The burst copy again: the same weapon, the same four spots, each colour where it stood. The volleys last 12 s (3 s between) instead of 6 s, so that the counts lie further apart; blue keeps its 1 pull a second and is the yardstick. Compared byte by byte with the burst copy, the new one differs in the three numbers and the volley timing and in nothing else.

| Station | Pulls a second | If the fraction counts | If it does not |
|---|---|---|---|
| blue Minor | 1 | about 12 pulls a volley: the yardstick | |
| gold General | 1.5 | about 17, half again blue's count | 12 like blue = cut off; about 21 = rounded up |
| red Officer | 2.5 | about 27, two and a half times blue's | about 21 = cut off; about 31 = rounded up |
| white Ultra | 0.25 | one pull every 4 to 5 s, 3 a volley, three rounds at once each | bursts like a held trigger's (rounds one after another, about 6 a volley) = a number below 1 is taken as 0 |

The expected counts follow the burst copy's (1 / 2 / 5 pulls a second gave 6 / 10 / 25 in 6 s, about five sixths of the number from 2 up). Only Reach is measured by this.

**Seen** (user, 2026-12-25, boot `burst2`). "Counted in 12 sec: Blue Minor 12 shots. Gold General 18 shots. Red Officer 30 shots. White Ultra 4 shots."

| Station | Number | Seen in 12 s | Pulls a second |
|---|---|---|---|
| blue Minor | 1 | 12 | 1.0 |
| gold General | 1.5 | 18 | 1.5 |
| red Officer | 2.5 | 30 | 2.5 |
| white Ultra | 0.25 | 4 | 0.33, or 0.25 if the count ran from one pull to the pull 12 s later |

**What it means: decimal numbers count.**

- **The fraction is honoured, to the pull.** 18 and 30 are one and a half and two and a half times blue's 12. Cut off they would have been 12 and about 21, rounded up about 21 and 31.
- **A number below 1 counts too.** 0.25 gave 4 pulls in 12 s, one every 3 to 4 s: a third of blue's count. It is not blue's 12 (rounded up to 1), and it is not a held trigger: that fired a burst about every 2 s on the burst copy, with the rounds one after another, and the user reports "shots" here as for the other three. Whether the game fires exactly 0.25 or a little faster the count cannot say: a 12 s count that starts on a pull holds the pulls at 0, 4, 8 and 12 s. Confirmed by the user on 2026-12-25: the white Ultra's four shots were single pulls with three trails at once ("yes exactly"), so it was no held trigger.
- **No shortfall this time.** Each count is the number times 12 s. The burst copy's 10 for 2 pulls and 25 for 5 were a sixth low; no rule should be read into those two (5 pulls a second are hard to count).
- **For the cards:** a rate step that multiplies (x1.2, x1.1, x2) acts as written on every row, burst rows included. A 0 that is filled in at patch time can be the weapon's held rate as a decimal (the Battle Rifle's 2.17 bursts a second), and the Grunt half rate half of it (1.085). Nothing needs rounding to a whole number.

Only Reach is measured by this.

### Multiply or add, and a rule for burst weapons (the user's question, 2026-12-25)

The user: "Rate of Fire: Would it make sense to go from a multiplicative step to an additive? Either way I would suggest a special rule for burst weapons, to scale a bit slower depending on how many shots are in one shot."

Nothing was staged for this; it is a question of card design, answered from the code and the shipped rows, and the decision is the user's with the card session. No card was changed.

**What a pick does today** (read from `halo.json` and `halo_patch.stack_op`, run in memory). 19 cards carry a Rate Of Fire row: the General card steps x1.1, the per-enemy Rate of Fire cards x1.2, the six Downpour skulls x2. Picks stack linearly, not compounded: x1.2 picked one to five times is x1.2, x1.4, x1.6, x1.8, x2; x2 is x2, x3, x4. So a pick already ADDS: a fixed share of the row's shipped number. The only difference to a "+" step is the unit, a share of the row's own number or a fixed count of pulls a second.

**A fixed count would be uneven.** The shipped rows run from 0.12 to 20 pulls a second:

| Row | Shipped | A pick of +0.5 | A pick of x1.2 |
|---|---|---|---|
| Rocket Launcher, ODST | 0.25 | 0.75: three times the rockets | 0.3 |
| Sniper Rifle, Halo 2 | 0.75 | 1.25: two thirds more | 0.9 |
| DMR, Reach | 1.5 | 2.0: a third more | 1.8 |
| Plasma Rifle, Reach (top row) | 8.5 | 9.0: 6 % more | 10.2 |

A fixed count hits the slow, heavy weapons hardest and is hardly felt on the fast ones; a share is the same change on every row. A fixed count also needs the filling of a 0 just as a share does (0 + 0.5 would turn a held Assault Rifle into one that fires every two seconds). Suggestion: keep the share.

**Burst weapons under a share.** In output a share is already even: 20 % more pulls are 20 % more rounds on a Battle Rifle as on a Carbine. A slower rule for burst weapons is therefore a balance choice and not a correction; what speaks for it is that a pull lands all its rounds at once and that the counts climb fast (Halo 2's Battle Rifle: 6.5 rounds a second held, 13 under a x2 step). If the rule is wanted, the patcher can thin the share by the burst size when it steps a firing row, reading `Shots Per Fire` from the row's weapon in the helper that fills a 0. Two ways, on Halo 2's Battle Rifle (2.17 bursts of 3 = 6.5 rounds a second before any pick):

| Rule | One pick of x1.2 (the per-enemy step) | One pick of x2 (the Downpour step) |
|---|---|---|
| the same share as every weapon | 7.8 rounds a second | 13.0 |
| the share divided by the square root of the burst size (58 % of the step for 3 rounds, 71 % for 2) | 7.3 | 10.3 |
| the share divided by the burst size (a third of the step: a pull of three counts as three pulls) | 6.9 | 8.7 |

Suggestion: the square root, which is "a bit slower" and grows with the burst size; the plain division leaves a per-enemy pick at 7 % and barely felt. All of it rests on Reach's measurement that a pull is the whole burst; the rule itself is harmless where a game should differ.

**Found on the way: a step can land on 0, and 0 is the held trigger.** The patcher mirrors a step for a card whose step is inverted: x1.2 becomes x0.8 and x2 becomes x0 (`halo_patch.invert_step`, run in memory). An inverted Downpour pick, or five inverted picks of a per-enemy card (x0.8, x0.6, x0.4, x0.2, x0), would write 0 into the row, and by test 2 a 0 is not "never fires" but the held trigger, the weapon's own full rate. The rows carry `min` 0 or none. A floor above 0 on Rate Of Fire rows closes it. Read from the code and not booted; whether an inverted Rate Of Fire card can be drafted today was not checked.

**Decided** (user, 2026-12-25). "Keep the burst rule out then and I will flag it again if it becomes a problem in actual play. Since Rate of Fire is an enemy setting, it can't appear as an inverted card yet, but it's good to fix that now. I assume we can start with the enhancer work now."

- **The step stays a share** (x1.1, x1.2, x2 a pick, stacked linearly); no additive step.
- **No rule for burst weapons.** They step like every other weapon; the user raises it again if play shows a problem.
- **The floor above 0 is to be built now**, although no inverted Rate Of Fire card can be drafted yet (it is an enemy setting). The card session builds it.
- **The test session is over;** the work in the enhancer can start. It is the card session's.

## A beam at half rate (the card session's request, 2026-12-28)

The session was reopened for one boot. The card session, with the user's words to it: "Beam: Let's stage a quick test for it with an enemy with the normal fire Rate and one with the halved fire Rate."

**Why it is asked.** Since commit be930061 an Armed Grunt of Halo 3, ODST, Reach and Halo 4 fires a two-handed weapon at half the rate its firing row asks for, and a row at 0 (the held trigger) gets half the weapon's own rate. A beam's own rate is 30, one round a tick, so such a Grunt gets Rate Of Fire 15. Nobody has seen a beam pulled 15 times a second: does it still fire as a beam, does it stutter, does it lose its sound or its damage?

**From data** (Lone Wolf's baseline). The level ships the Focus Rifle: weapon palette entry 9, carried by the Elite Officers of its later waves, so nothing has to be brought in.

| What | Shipped |
|---|---|
| Focus Rifle, the weapon | trigger Behavior 0, `Rounds Per Second` 30 / 30, `Shots Per Fire` 0; `Heat Generated Per Round` 0.025 (40 rounds to the overheat), `Heat Loss Per Second` 0.35 |
| its beam | one projectile a round at 4,000 wu a second; damage 3.0 a round |
| `ai\generic`'s firing row for it | Rate Of Fire 0 on all four difficulty elements; a beam lasts 0.25 to 0.33 s, 0.7 to 1.0 s, 0.85 to 1.25 s and 0.5 to 0.66 s on the four, with 2.0 to 2.8 s between (1.0 to 1.4 s on the fourth) |

So a stock enemy fires the beam for half a second to a second and then waits two to three.

**Staged** (boot `beam`, Lone Wolf). The four stations of the burst copies, each colour on its spot, each Elite with the Focus Rifle and its own copy of `ai\generic`'s row:

| Station | Rate Of Fire | What it is |
|---|---|---|
| white Ultra | 0 | the held trigger: the beam as enemies fire it |
| gold General | 15 | the half rate as built |
| red Officer | 30 | one pull a tick: is that the held trigger? |
| blue Minor | 7.5 | a quarter |

All four fire beams of 1 s with 2.5 s between, on every difficulty element, which is inside what ships and keeps the stock heat below the overheat (a held second makes 0.75 of it at most, the pause loses 0.875). The row's aim fields (burst origin and return, error) stay as shipped. The weapon is stock but for one number, the beam's damage, 3.0 to 0.5 a round: the player keeps the shipped shield (70; it does not refill for 7 s after a hit, so nothing comes back between beams) over a body that cannot run out, and counts the beams until the shield breaks.

What is asked of each station: is the beam one steady line or does it flicker; is the sound steady, chopped or gone; how many beams until the shield breaks.

| If | Then |
|---|---|
| gold takes twice white's count | a pull is one round on a beam too, and 15 is a true half |
| gold takes white's count | the number does not thin a beam; the half rate does nothing on it |
| red equals white in look, sound and count | 30 and above are the held trigger, so a rate card that steps a beam up changes nothing |
| blue takes four times white's count | the rule holds down the scale |

If the beam at 15 looks or sounds wrong, a half that needs no boot is at hand for the card session: the row's timing, twice the pause between two beams.

**Where the copy holds its new rows.** The patcher's helper for new blocks was rewritten since the last boot (1a1f986b): it hands out the unused end of a data partition and nothing else. The four private rows lie in the last 1,344 bytes it may use of data partition 2 (ending 0x40 below the partition's end, a placement the patcher's notes call confirmed in game on Reach, level m10). The project's overlap check finds no block on live data in the copy. The played copies before held such rows inside partition 1, in zero runs the review later found to be live data. So this boot is also the first of the new placement for this rig: a level that does not load, or Elites that do not fire, would say something about that and not about beams.

**Seen** (user, 2026-12-28, boot `beam`). "White Ultra 5 beams to break the shield. I verified this twice after seeing Red's result. Gold General 8 beams to break the shield. Red Officer 9 beams to break the shield. Blue Minor 14 beams to break the shield. All beams look steady."

| Station | Rate Of Fire | Beams until the shield broke | One beam's damage against the held beam's |
|---|---|---|---|
| white Ultra | 0 (held) | 5, counted twice | the yardstick |
| gold General | 15 | 8 | between 50 % and 71 % |
| red Officer | 30 | 9 | between 44 % and 63 % |
| blue Minor | 7.5 | 14 | between 29 % and 38 % |

How the last column is read: a shield that breaks on beam n lost between an n-th and an (n - 1)-th of itself to each beam, so a count gives a bracket and not a number.

**What it means.**

- **A pulled beam is still a beam.** All four look steady, at 7.5 pulls a second as at the held trigger. The sound was asked for and not reported; the user afterwards: "The sound should be fine as well."
- **15 is a real half on a beam.** The gold Elite's beam did about six tenths of the held one's damage (8 beams against 5). The Armed Grunt's half rate does on a beam what it is meant to do, and the beam stays a beam. Nothing speaks against keeping the rule.
- **30 is NOT the held trigger.** It did no more than 15 (9 beams against 8, and against the held trigger's 5; the user counted white again because of it). So a pulled trigger tops out at about half of what a held beam delivers: a pull is most likely a press and a release, two ticks, 15 a second at most. No number reaches a held beam, and the helper's choice to keep a beam's 0 when a card steps the row is right.
- **7.5 came out at about a third, not a quarter** (14 beams; a quarter would be about 20). A rough count, as agreed; the direction holds.
- **The level loaded and the four Elites fired at four strengths,** so the game accepts the new blocks at the end of data partition 2: the rewritten helper's placement has its first boot on this rig.

**For the helper: the ceiling of a pulled trigger is about 15 a second, not 30.** `weapon_rate.zero_table` fills a stored 0 with the weapon's own rate wherever that is below 30. If the ceiling seen here holds for every weapon (it is measured on the Focus Rifle alone), a fill above 15 loses fire by itself: 20 pulls a second come out as about 15. From the baselines, the held rows it reaches:

| Own rate | Weapons with a held (0) row |
|---|---|
| 30 (kept at 0 already) | Halo 2 the four Sentinel and Enforcer beams; Halo 3 and ODST the Sentinel's and the auto turret's beam, the Monitor's; Reach the Focus Rifle; Halo 4 the Sentinel beam (corrected 2026-12-30, review FA9: the Mammoth's main gun stood here too and is no beam -- it fires ONE shot a fire with a recovery of 6 s, about 0.17 shots a second; a held trigger with Shots Per Fire 1 waits out its recovery, `rof_test.jsonl` 'recb') |
| 20 to 25 (filled and stepped today: a step would LOWER their fire) | Halo 2 the SAW port (20) and the Enforcer's needler (25); Halo 4 the SAW (20) |
| 15 (filled and stepped today: a step up changes nothing) | SMG (Halo 2, Halo 3, ODST, the silenced one too), the chain gun turrets of every game, Halo 3's and ODST's Flamethrower and anti-infantry turret, Reach's and Halo 4's tank machine gun, Halo 4's Suppressor |

The Armed Grunt's half rate is not touched by this: half of 15 to 30 is 7.5 to 15, all within what a pulled trigger can do.

**Built** (the card session, 2026-12-28, commit b4f91306). `weapon_rate.fill_rate` gives a rate to step from only below 15 (`PULL_CEILING`), so the held rows of the table's second and third line keep their 0 under a Rate Of Fire card, as a beam's did. Run through the real patch path in memory on eight levels of the six games: every weapon named there stays held, every number and every held row below 15 is stepped as before (Assault Rifle 10 to 11, the Pelican's guns 13 to 14.3). The rows at exactly 15 stay as well, since nothing can be gained there; that and the reading of one weapon's measurement as a rule for all are the card session's, not the user's. Should bullets prove different in play, the constant is the one number to change.

**Corrected** (this session, 2026-12-28). One word of the table's second line is wrong: a step would not LOWER the fire of those three weapons. By the fire rule measured on 2026-11-23 a held trigger fires a round every ceil(30 / rate) ticks, so a weapon with a tag rate of 20 or 25 fires 15 rounds a second held, which is what a pulled trigger tops out at. A number in place of their 0 would change nothing. The rule as built stands either way; the next section has the rule and what is still open.

## Numbers above 30, and a held trigger slower than 30 (the user's question, 2026-12-28)

The user, after the beam boot: "The sound should be fine as well. Question is then, does a higher rate work, right? If the used rate is worse than held, at what rate is it the same? Is there even a rate like that? What about weapons that are held but start with a different rate from 30?"

**What is known without a boot.**

- **For a held weapon slower than 30 a number that equals the held trigger exists, and it was seen.** Boot `wolf` (test 2c): on the Needler slowed to a flat 2 rounds a second, 2 pulls a second fired 12 shots a volley and the held trigger 12. The number that equals a held trigger is the rate at which that trigger really fires.
- **That rate is not the number in the weapon's tag.** The project's fire rule, measured on the player's weapons in every game on 2026-11-23 (`sprint_toolkit/reports/rof_test.jsonl`, simulated by `ttk_common.tick_shots`): each tick the rate / 30 is added to a sum, a round leaves when the sum reaches 1, and the sum starts over. So a held trigger fires a round every ceil(30 / rate) ticks:

| Tag rate | Really fires, held | Weapons with a held (0) enemy row |
|---|---|---|
| 30 | 30 a second | the beams |
| 15 to below 30 | 15 | SMG and the chain guns (15), SAW (20), the Enforcer's needler (25) |
| 10 to below 15 | 10 | Assault Rifle (10), Brute Plasma Rifle (11), the Pelican's guns (13) |
| 7.5 to below 10 | 7.5 | Needler (8) |

- **So only the beams outrun a pulled trigger.** Every other held trigger really fires 15 a second or less, which is inside what a pulled trigger did on the beam boot. That corrects what I wrote there: a number in place of the 0 of the SAW port, the Enforcer's needler or Halo 4's SAW would not lower their fire, it would change nothing, because their held trigger fires 15 and not 20 or 25. The rule the card session built (those rows keep their 0) is right either way.
- **For the helper: it fills the tag rate.** `weapon_rate.own_rate` (read, not changed) reports 11 for the Brute Plasma Rifle, 13 for the Pelican's guns and 8 for the Needler; held, they fire 10, 10 and 7.5. If a pulled trigger takes a number as written, the fill by itself raises their fire by 10 %, 30 % and 7 % before any step. If a number is rounded to whole ticks the way a weapon's own rate is, the fill is exact and the first picks do nothing until the next rung. Which of the two holds is not known: every number counted so far was a whole number of ticks a pull (1, 1.5, 2, 2.5, 5 and 0.25 pulls a second).
- **Above 30 nothing is measured.** On the beam boot 30 did no more than 15, so a pull seems to need a tick down and a tick up; whether a larger number is still pulled that way, or is taken as the held trigger, is open.

**What a boot has to say.** (a) Does a number above 30 turn into the held trigger on the beam? (b) Does an enemy's held trigger follow the fire rule (a tag rate of 20 = 15 rounds a second)? (c) What is a number between two rungs worth (13: 13 pulls, 10 or 15), and is 30 no more than 15 on a bullet weapon as on the beam?

**Staged** (boot `pulls`, Lone Wolf). Two squads of the station rig, eight stations, every one firing volleys of 1 s with 2.5 s between. The player has the shipped shield (70) over a body that cannot run out, as on the beam copy, and counts the volleys until the shield breaks.

The four nearest carry the Focus Rifle exactly as on the beam copy (stock but for the beam's damage, 0.5 a round), each colour on its spot of that copy, so that copy's counts are the yardstick: the held trigger 5 beams, 15 and 30 pulls 8 and 9.

The next four carry a Plasma Rifle made a plain automatic with a tag rate of 20 (flat, no recovery time, no heat; bolt damage 0.22). A pulled trigger fires one bolt a pull whatever the weapon's own rate (boot `wolf`), so the bolts count the pulls.

| Station | Weapon | Rate Of Fire | Where, from where the player faces at the start |
|---|---|---|---|
| blue Minor | Focus Rifle | 31 | 25 m, behind to the right |
| gold General | Focus Rifle | 60 | 31 m, ahead, a little to the right |
| red Officer | Focus Rifle | 120 | 59 m, ahead, a little to the left |
| white Ultra | Focus Rifle | 1000 | 26 m, to the left |
| blue Minor | Plasma Rifle | 10 | 61 m, to the right |
| gold General | Plasma Rifle | 13 | 97 m, ahead to the right |
| red Officer | Plasma Rifle | 30 | 71 m, ahead, a little to the right |
| white Ultra | Plasma Rifle | 0 (held) | 82 m, ahead to the left |

What each count means, on the Focus Rifle:

| A station takes | Then |
|---|---|
| 5 beams, like the held trigger of the beam copy | that number is a held trigger: a number that equals the held beam exists, from there up |
| 8 or 9, like 15 and 30 on the beam copy | it is still a pulled trigger; if all four do, no number reaches a held beam |

On the Plasma Rifle, the white Ultra (held) being the yardstick:

| If | Then |
|---|---|
| red (30) takes white's count | an enemy's held trigger at a tag rate of 20 fires 15, as the fire rule says, and a number reaches it: for the SAW kind of weapon the number that equals the held trigger is 15 and up |
| red takes about a third more than white | held fires 20, so the fire rule does not hold in an enemy's hands, and no number reaches such a weapon |
| red takes about half of white's count | pulls come faster than 15 a second on bolts: the ceiling of the beam copy is the beam's own |
| blue (10) takes one and a half times red's count | 10 pulls are 10 bolts |
| blue takes twice red's count | 10 pulls are 7.5 bolts: a number loses a tick a pull |
| gold (13) takes blue's count | a number between two rungs falls to the slower one: a step from 10 to 13 does nothing |
| gold takes red's count | it rises to the faster rung |
| gold lies between, nearer red | the number counts as written |

The bolt's damage, from data: the Plasma Rifle's bolt is `plasma_slow`, 1.6 against the player's shield, and Legendary multiplies enemy damage by 1.6 (`sprint_toolkit/reports/ttk`); the wolf copy fits that (2.0 a bolt broke the shield in about 14 bolts). At 0.22 a bolt and 15 bolts a second that is 8 to 13 volleys for the white Ultra on Legendary, more on a lower difficulty. The Focus Rifle counts compare with the beam copy's only on the difficulty that copy was played on.

Where the copy holds its rows: the eight private rows lie in the last 2,496 bytes of data partition 2, where the beam copy's four lay. The overlap check finds no block on live data, and every byte in which the copy differs from the beam copy is named in the log (the rows, one script link, the four spawn points of the second squad, two range fields, the Plasma Rifle's barrel and damage effect, the row counts).

**Seen** (user, 2026-12-28, boot `pulls`). "Blue Minor Focus Rifle 8 volleys to break. Gold General Focus Rifle 9 volleys to break. Red Officer Focus Rifle 8 volleys to break. White Ultra Focus Rifle 8 volleys to break. Blue Minor Plasma Rifle 22 volleys to break. Gold General Plasma Rifle 17 volleys to break. Red Officer Plasma Rifle 15 volleys to break. 14 on second count. White Ultra Plasma Rifle 14 volleys to break. 15 on second count."

The Focus Rifle, with the beam copy's counts beside them:

| Rate Of Fire | Beams until the shield broke | Boot |
|---|---|---|
| 0 (held) | 5, counted twice | `beam` |
| 7.5 | 14 | `beam` |
| 15 | 8 | `beam` |
| 30 | 9 | `beam` |
| 31 | 8 | `pulls` |
| 60 | 9 | `pulls` |
| 120 | 8 | `pulls` |
| 1000 | 8 | `pulls` |

The Plasma Rifle with a tag rate of 20:

| Rate Of Fire | Volleys until the shield broke | Shield lost a volley (bracket from the count) | Pulls a second, if the held trigger fires 15 |
|---|---|---|---|
| 0 (held) | 14, then 15 | 5.0, the border between the two counts | the yardstick |
| 30 | 15, then 14 | 5.0 | 15 |
| 13 | 17 | 4.12 to 4.38 | 12.4 to 13.1 |
| 10 | 22 | 3.18 to 3.33 | 9.5 to 10.0 |

Volleys times the written number come out alike: 220 for 10, 221 for 13, and 14.5 times 15 = 218 for the two at the top.

**What it means.**

- **No number reaches a held beam.** 31, 60, 120 and 1000 took 8 or 9 beams, exactly as 15 and 30 did, against the held trigger's 5. Six numbers from 15 to 1000 land on one value, an eighth of the shield a beam (which is why the count flips between 8 and 9): a little over half of what the held beam does. A trigger is pulled 15 times a second at most, whatever number is written.
- **An enemy's held trigger follows the fire rule.** The Plasma Rifle with a tag rate of 20 took the same count held as pulled 30 times a second (14 and 15 for each, counted twice). Its held trigger fires 15 a second, not 20, and a number reaches it. So the correction above is seen in game: a number in place of the 0 of the SAW kind of weapon changes nothing, from 15 up.
- **The ceiling of 15 holds on bolts as on the beam.** The card session's `PULL_CEILING` rested on one weapon; it rests on two kinds now.
- **A number counts as written, between the rungs too.** 13 pulls took 17 volleys and 10 took 22: measured against the two stations at 15 that is 12.4 to 13.1 and 9.5 to 10.0 pulls a second. 13 is neither 10 nor 15. A pulled trigger is not rounded to whole ticks the way a held one is, so a step of 10 % acts on any number below 15.

Reach only, on Elites, one beam weapon and one bolt weapon.

**The user's question with the counts:** "So for a continuous beam the rate of fire does nothing for an enemy? Or is it all weapons with 0 fire rate?"

Upwards it does nothing on a beam; downwards it works. And it is not every row with a 0. What decides is how fast the weapon really fires when held:

| Held, the weapon really fires | Which weapons | What a Rate Of Fire step can do on its 0 row |
|---|---|---|
| 30 a second | the beams | nothing upwards: any number is a pulled trigger, a little over half the held beam at best, so the patcher leaves the 0. Downwards it works (15 and less: the Armed Grunt's half rate) |
| 15 a second (a tag rate of 15 up to below 30) | SMG, the chain guns, Flamethrower, SAW, the Enforcer's needler, Suppressor | nothing upwards either: a pulled trigger tops out at the same 15, so the patcher leaves the 0 |
| 10 or less (a tag rate below 15) | Assault Rifle, Brute Plasma Rifle, Needler, the Pelican's guns | it works: the patcher writes the weapon's rate in place of the 0 and steps it, and a number counts as written, up to 15 |

A row that ships a number, as most enemy weapons do, is stepped as written, also up to 15 and no further.

**For the card session** (`weapon_rate`, read and not changed; the list is every baseline of the six games, read on 2026-12-28).

1. **The fill should be what the held trigger really fires, not the tag's number.** `cadence` returns a held automatic's Rounds Per Second (the higher bound). Held, the weapon fires 30 / ceil(30 / that), and a number is taken as written, so wherever the tag rate is off a rung the fill by itself raises the enemy's fire before any step:

| Tag rate | Held, really | The fill alone | Weapons with a held (0) enemy row |
|---|---|---|---|
| 13 | 10 | +30 % | Halo 2 `pelican_rear_gun`, `pelican_chin_gun`; Halo 3 and ODST `wraith_anti_infantry_turret`, `anti_infantry`; Reach `wraith_anti_infantry`; Halo 4 `storm_wraith_anti_infantry` |
| 12 | 10 | +20 % | Halo 2 `plasma_turret`; Reach `machinegun_turret`, `falcon_machinegun`, `machinegun_mounted`; Halo 4 `storm_machinegun_turret`, `machinegun_mounted` |
| 11 | 10 | +10 % | Halo 2 `brute_plasma_rifle`, `h_turret_ap` |
| 9 | 7.5 | +20 % | Halo 2 `plasma_rifle` |
| 8 | 7.5 | +7 % | Halo 2 `needler`, `minigun_turret`, `pelican_rocket_pod`; Halo 3 and ODST `pelican_rocket_pod`; Reach `anti_air_cannon`, `anti_infantry_turret`; Halo 4 `bishop_turret` |
| 7 | 6 | +17 % | Reach `sabre_gatling_gun` |
| 4 | 3.75 | +7 % | Halo 2 `big_needler`, `phantom_turret`; Halo 3 and ODST `phantom_turret`, `chopper_gun` |
| 3.5 | 3.33 | +5 % | Halo 1 `pistol` |

   Halo 2's Plasma Rifle is the plain case: its tag says 9, held it fires 7.5, the fill writes 9 and one "+10 %" pick 9.9, a third more than the weapon fires as shipped. With the real rate the rows from a tag rate of 15 up keep their 0 exactly as built (20 and 25 become 15, which is not below the ceiling). The one-shot-a-pull and burst weapons with a held row are within 4 % by the same rounding and can stay.
2. **The Armed Grunt's half rate** halves the same number: half of the SAW's 20 is 10, two thirds of the 15 it really fires. With the real rate it is 7.5.
3. **`PULL_CEILING` = 15 stands,** seen on bolts now too. Only the wording is off: the module's text and `fill_rate`'s call a SAW stepped from 20 to 22, "would fire 15", a slow-down; the SAW fires 15 held.
4. **A written number above 15 does no more than 15** (seen from 15 to 1000). A step that carries a number past 15 shows a step in the patch window and changes nothing in game: Reach's Plasma Repeater row ships 12, so a x2 pick writes 24 and fires 15 (+25 %, not +100 %), and the Plasma Rifle's 8.5 becomes 17 and fires 15. Whether the written value is capped at 15, so that the window shows what acts, is for the card session and the user.

### Longer bursts where the rate is capped (the user's question, 2026-12-28, from data)

The user: "Would it be possible to instead increase the length of bursts, when the rate of fire is capped? Assuming that is not an already existing card."

**It is possible, and it exists only as a general card.** The burst's length and the pause after it stand in the same firing row as Rate Of Fire (`Burst Duration` and `Burst Separation`, a range each; on the actor variant in Halo 1). The game takes them as written: every station of these boots fired the timing its row was given, bursts of 1 s, 6 s and 12 s, and the counts fitted (12 shots in a 6 s burst at 2 pulls a second; 12, 18 and 30 in 12 s at 1, 1.5 and 2.5).

What `halo.json` holds today (read, not changed):

| Card | What it steps | Where |
|---|---|---|
| `General Bursting` | `Burst Duration` x1.1 and `Burst Separation` x0.9 a pick | every row of the shared `ai\generic` (Halo 1: every actor variant); Halo 1, Halo 2, Halo 3, Reach, Halo 4 |
| `General Burst Seperation` | the difficulty table's `Burst Separation` x0.9 | the globals, one scale for every enemy |
| the Rate of Fire cards of each enemy, `General Firing Patterns`, the Downpour skulls | `Rate Of Fire` alone | their own rows |

No card of one enemy touches a burst, and no Rate Of Fire card falls back on it. So the user's idea is new: where a Rate Of Fire step cannot act, the same row's burst takes it.

**How it could be built** (a suggestion for the card session). What a rate step is after is more shots a burst, and shots a burst are rate times burst length. So the step raises that product: the rate goes up as far as it can (to 15), and what is left over lengthens the burst. A held row of a beam or of a weapon that really fires 15 takes the whole step on its burst; the Plasma Repeater's 12 under two picks (x1.4 = 16.8) is written as 15 with a burst 1.12 times as long, the same shots a burst as 16.8 pulls would have been. The patcher already knows which rows are capped (`weapon_rate.fill_rate`, and a number above the ceiling).

**Two things it cannot get round.**

- **Over time it gives less than the step,** because the pause stays. The Focus Rifle's row has bursts of about 1.05 s and pauses of about 2.4 s: a burst 20 % longer is 20 % more damage a burst, but 13 % more fire over time (10 % where the difficulty table halves the pause). Shortening the pause as well would close the gap; that is `General Bursting`'s other half and the difficulty table's field, so I would leave it to them.
- **A beam has heat.** The Focus Rifle gains 0.75 heat a second held and loses 0.35, so a burst from cold overheats after 2.5 s; its shipped bursts last up to 1.25 s. There is room for about twice the length where the pause is as written, much less where it is halved (worked out below), and past it the enemy stands with an overheated rifle (seen on the Grunt's Plasma Pistol in boot `reach`). The written burst should stay under the weapon's own overheat time, which the weapon's tag gives. The bullet weapons at 15 (SMG, chain guns, SAW) have no heat, and an enemy does not reload: the red Officer of boot `burst2` fired 90 needles in 12 s, without a break, from a rifle whose magazine holds 21.

Nothing of this is booted as a card; the burst fields themselves are seen in game on Reach only.

**The user on it** (2026-12-28). "That sounds good. One thing on the overheat: It needs to take the live overheat time if the heat of the weapon was changed. The card will need a new name as well."

So, for the card session: the fallback is wanted, its limit is worked out from the weapon as the run leaves it, and the card gets a new name.

**What "live" takes in** (from data and the patcher; read, not changed).

- **The numbers.** The weapon's `Heat Generated Per Round`, `Heat Loss Per Second` and `Overheated Threshold` (the same field names from Halo 2 to Halo 4; the Plasma Repeater's heat a round is a function), and the rate its held trigger really fires at. A burst from cold overheats after threshold / (heat a round x rate - heat loss) seconds: the Focus Rifle, 1.0 / (0.025 x 30 - 0.35) = 2.5 s.
- **Who changes them in a run.** The weapon cards: `halo.json` has 17 cards on `Heat Generated Per Round`, 15 on `Heat Loss Per Second` and 15 on `Heat Recovery Threshold`, and the rate cards change the rate. They write the weapon's tag, and the enemy fires that same tag.
- **When it is read.** The patcher works a Rate Of Fire step out at that card's turn, from the map as it stands then (`weapon_rate.zero_table`), and `own_rate` keeps its first answer on the map object for the rest of the patch. A weapon card applied later is not seen, and one applied in between is hidden by the kept answer. So the burst step has to come after the run's weapon cards and without an answer kept from before them. The same holds for the rate fill today.
- **The pause belongs to it.** What a burst heats and the pause does not cool is carried into the next burst. The Focus Rifle's row, bursts of 1.05 s: with the pause as written (2.4 s) even a doubled burst balances. Where the difficulty table halves the pause (Legendary: 1.2 s; read from the tags, not measured) the shipped burst only just balances, a burst 20 % longer overheats on the seventh burst in a row, and a doubled one on the second. A limit of one burst from cold (2.5 s) would allow that. Suggestion: the burst may be as long as the weapon fires three bursts in a row from cold without overheating, worked out with the live pause. The Focus Rifle on Legendary then goes from 1.05 s to 1.53 s at most (x1.46).

**The name** is the user's to choose. The card raises the shots a burst, first by the rate and then by the burst's length: "Volume of Fire" is my suggestion, "Shots per Burst" the plain one. The Downpour skulls keep their names.

**Decided by the user** (2026-12-28). "Let's go with Volume of Fire and for the limit, two bursts and then overheating is fine enough."

- **The name:** Volume of Fire.
- **The limit:** two bursts in a row from cold must not overheat the weapon; that it overheats after them is accepted. Worked out live: with the heat a round, the heat loss, the threshold and the real rate of the weapon as the run leaves it, and the pause as patched and as the run's difficulty scales it. A burst of length d from cold holds if (heat a round x rate - heat loss) x d stays below the threshold, and two hold if twice that less what the pause cools does. The Focus Rifle (net 0.4 heat a second held, 0.35 lost a second in the pause): on Legendary, with the row's averages (burst 1.05 s, pause 1.2 s), up to 1.78 s, 1.69 times the shipped burst; with the pause as written (2.4 s) up to 2.3 s.

Mine, not the user's words: a row holds ranges, and to judge it by its longest burst and its shortest pause makes the two bursts hold in every case (the Focus Rifle's row on Legendary: 1.25 s and 1.0 s, so 1.69 s at most, x1.35). And the scope as I read it: the Rate of Fire card of each enemy becomes Volume of Fire, `General Firing Patterns` works the same way on the shared rows, and the Downpour skulls keep their names and take the same fallback on their rate rows. With the rate going no further than 15 and the rest going on the burst, the open point of the list above (a written number above 15) is settled by the design.

**Built** (the card session, 2026-12-28; commits d91687aa, 193f12b4, d3cf3383, d5551102; checked in memory on the baselines, nothing booted).

- **The real held rate** (d91687aa): `weapon_rate.held_rate` runs the fire rule's sum, so `own_rate` gives 15 for a tag rate of 20 or 25, 10 for 11 to 13, 7.5 for 8 and 9. The fill, the Armed Grunt's half rate and the patch window read it.
- **The order** (193f12b4): the Rate Of Fire rows run after every other card of the run, and the weapon is read then, with no answer kept from an earlier pass.
- **Volume of Fire** (d3cf3383): the step raises rate times burst length. A number goes up to the cap and the rest multiplies `Burst Duration` of the same pattern element; a held trigger below 15 is given the weapon's real rate and stepped; at 15 or more it stays held and the burst takes the whole step; charge and melee rows are not touched; the pause is never changed. The limit is the user's: two bursts in a row from cold stay below the Overheated Threshold, judged by the row's longest burst and shortest pause, read from the weapon as the run leaves it; it never shortens a shipped burst. The Pillar of Autumn on Legendary, one pick of x1.1: the Focus Rifle's longest bursts go from 0.33 / 0.66 / 1 / 1.25 s to 0.363 / 0.726 / 1.1 / 1.375; five picks stop at 1.6875 s where 1.875 was asked.
- **The names** (d5551102): each enemy's Rate of Fire card is Volume of Fire, the Heretic Leader's hologram card Hologram Volume of Fire; General Firing Patterns and the Downpour skulls keep their names and take the same step. Saved runs, remembered magnitudes and blacklist labels follow the new name.

Where the build goes beyond the user's words (each is flagged in its commit):

- **The difficulty table.** The globals scale the enemies' Rate of Fire per difficulty (Halo 1 0.8 / 1 / 1.2 / 1.5, Halo 2 0.9 / 1 / 1.25 / 1.5, Halo 4 0.7 / 0.8 / 1 / 1, the other games 1), and the user's own Rate of Fire dial writes that scale. What it does to a written number is not measured from Halo 2 on; Reach ships 1 throughout, so no boot so far could show it. The step is built to deliver its product either way: the cap is 15 divided by the scale where the scale is above 1, and a held trigger is given a number only where the scale is exactly 1; elsewhere it takes the step on its burst. One boot on the station rig with Reach's scale set to 0.5 or 2 would settle it, and a held row could then be filled exactly under any scale.
- **Reach's Plasma Repeater** heats by an object function a tick the barrel fires. It is taken at its worst, every tick of a burst, so its bursts do not grow; its 12 still goes to 15.
- **A row that names no weapon** has its number stepped and its burst left alone. A held row without a burst length under a scaled table gets nothing (Halo 2's Flood Shotgun row on Heroic and Legendary).

**After the six-game boots** (the card session, 2026-12-29, commit 8065c7fc; answers 14 to 16 below). The first two points of that list are replaced by what was seen:

- **The difficulty table.** Its Rate of Fire scale counts in Halo 1 only. Outside Halo 1 the step takes the scale as 1: the cap is 15 and a held trigger below 15 is given its real rate and stepped, on every difficulty. In Halo 1 a number is written through the scale: the cap is 15 divided by the scale where the scale is above 1, and a held trigger gets the number that fires what the step asks after the scale (a held Needler, 10 a second, under one x1.2 pick on Legendary: written 8, which fires 12). Outskirts on Legendary, one pick: the Assault Rifle's held rows are written 11 where they kept their 0 and grew their bursts. Halo 3 and ODST ship a scale of 1 and were not played with another; they are taken as their neighbours. The ceiling of 15 pulls was not measured in Halo 1 and is taken to hold there.
- **Reach's Plasma Repeater** carries the game's mark "never overheats" and neither slowed nor stopped in 30 s, so it has no limit now: five picks take its 12 to 15 and its longest bursts from 1.2 / 1.8 s to 1.44 / 2.16.
- **The overheat limit stands in all six games**, since enemies overheat everywhere by the tags' numbers. A held automatic counts at the top of its rate ramp from the first round, which is the safe side for Halo 1's rifle.

Not handled, put to the user: a written 9 came out as about 8.3 pulls in Halo 2, Halo 3 and ODST, so a held row that is given a number there may fire about a tenth less than written; Halo 1's enemies reload inside a burst, which the step does not know; and the General Rate of Fire card and the Rate of Fire dial write a scale that nothing reads from Halo 2 on.

**Decided by the user on those three** (2026-12-29, in the card session).

- **The card and the dial:** "Keep the General Rate of Fire card only in H1 and mark it as such. Remove the Rate of Fire dials from the Options." Built: the card is a Halo 1 card and its text says so (1e455e41); the difficulty baseline has three dials a game and three scaling percentages (2e3ac66a). The dial went for Halo 1 as well, where it did act; that reading is the card session's.
- **A written number in Halo 2, Halo 3 and ODST:** "Take the number as human inaccuracy and treat it as the written 9 proven instead, until disproven." So a written number counts as written in every game from Halo 2 on, and nothing is corrected for the 8.2 to 8.4 read off the overheat times.
- **Halo 1's magazines:** left as they are, on the card session's advice (a longer burst never fires fewer shots); the user raised no objection.

## The difficulty table, and whether enemy weapons overheat (the user's request, 2026-12-28)

The user to the card session, after Volume of Fire was built (passed on by that session): "Let's do a test for the difficulty table and also a test in every game to see if enemy weapons overheat at all."

**Why.** Volume of Fire as built (commits d91687aa to d5551102) rests on two things nobody has seen. The globals' Difficulty block scales the enemies' Rate of Fire per difficulty (Halo 1 0.8 / 1 / 1.2 / 1.5, Halo 2 0.9 / 1 / 1.25 / 1.5, Halo 4 0.7 / 0.8 / 1 / 1), and Reach ships 1 on every difficulty, so no boot so far could show what that scale does to a written number or to a held trigger; the card session hedged (the ceiling is 15 divided by the scale, and a held row is filled only where the scale is 1). And the two-burst limit assumes that a weapon in an enemy's hands overheats as the tags say; if a game's enemies never overheat, the limit only holds bursts back there.

**From data** (Lone Wolf's baseline). The Difficulty block, Easy / Normal / Heroic / Legendary: Rate of Fire 1 / 1 / 1 / 1, Burst Separation 1 / 1 / 0.9 / 0.5, Enemy Damage 0.2 / 0.9 / 1.2 / 1.6. Heat: the Focus Rifle 0.025 a round, 0.35 lost a second, threshold 1.0 (held, from cold: 2.5 s); the Plasma Rifle 0.15 a round, 0.8525 lost; the Needle Rifle and the Needler none. The Plasma Repeater has no heat a round in its barrel: it heats by an object function, and its tag carries the flag "never overheats" (the kit's tag, read by `ttk_reach.py`), so by its tag it cannot overheat at all, it only fires slower held as it heats. For the card session: the two-burst limit has nothing to hold back on it.

**Staged** (boot `table`, Lone Wolf; one copy, the Plasma Rifles played twice). The copy writes the table:

| Scale | Easy | Normal | Heroic | Legendary |
|---|---|---|---|---|
| Rate of Fire | 0.5 | 0.5 | 0.5 | 2 |
| Burst Separation | 1 | 1 | 1 | 0.25 |

The four nearest stations are the Plasma Rifles of the pulls copy (a plain automatic at a tag rate of 20, so held it fires 15; bolt damage 0.22; volleys of 1 s with 2.5 s between as written), each colour on its spot; the player counts volleys until the shield breaks, on Legendary and again on Heroic:

| Station | Rate Of Fire | Legendary (scale 2) | Heroic (scale 0.5) |
|---|---|---|---|
| red Officer | 30 | 15 pulls whatever the table does: the yardstick | the same |
| white Ultra | 0 (held) | the yardstick's count | the yardstick's count if the table leaves a held trigger alone, twice that if it halves it |
| blue Minor | 6 | 12 pulls if the scale multiplies (about a quarter more volleys than red), 6 if not (two and a half times red's) | not counted (3 or 6 pulls: too slow) |
| gold General | 20 | 15 either way | 10 pulls if the scale multiplies (half as many volleys again as red), 15 if not (red's count) |

On Legendary red and white should take 14 to 15 volleys as on the pulls copy; on Heroic every count is a third higher, because the same table gives enemies less damage there (1.2 against 1.6).

The pause between two volleys says what the Burst Separation scale does: about 0.6 s on Legendary and 2.5 s on Heroic if it acts, 2.5 s on both if not.

The next four stations fire one long burst each (30 s written, 4 s between) with rounds that do no harm (0.01), and are watched on the Legendary run:

| Station | Weapon | Rate Of Fire | By the tags |
|---|---|---|---|
| white Ultra | Focus Rifle | 0 (held) | the beam stops after 2.5 s, stays off 3.9 s (heat 1.0 down to 0.1 at 0.23 a second), fires 2.25 s, and so on |
| red Officer | Focus Rifle | 15 | half the rounds make 0.025 net heat a second: no overheat within the burst, if heat goes by the rounds fired |
| blue Minor | Needle Rifle | 0 (held) | no heat: fires the whole burst. The control: it shows that a 30 s burst is fired as written |
| gold General | Plasma Repeater | 12 | cannot overheat by its flag; whether a pulled one slows down or stops is what is looked at |

| If | Then |
|---|---|
| the white Focus Rifle's beam stops by itself after about 2.5 s and comes back after about 4 | an enemy's weapon overheats in Reach as the tags say; the two-burst limit works on real numbers |
| it fires the whole 30 s like the Needle Rifle | enemies do not overheat in Reach; the limit only holds bursts back |
| it stops after some other time | they overheat, by other numbers: the time is the result |
| the red Focus Rifle (15 pulls) fires on while the white one stops | heat goes by the rounds fired, as the limit's formula has it |

Where the copy holds its rows: eight private rows in the last bytes of data partition 2, as on the pulls copy; the overlap check finds no block on live data, and every byte in which the copy differs from the pulls copy is accounted for (the table's eight scales, the rows, eight weapon indices, five range fields, three damage effects).

**Seen** (user, 2026-12-29, boot `table`, both runs). "Part 1: 1. Red Officer Legendary: 15 shots to break. Pause about 0.5 sec. Heroic: 21 shots to break. Pause about almost 2 sec. 2. White Ultra Legendary: 15 shots to break. Pause about 0.5 sec. Heroic: 21 shots to break. Pause almost 2 sec. 3. Blue Minor Legendary: 40 shots to break. Pause about 0.5 sec. Heroic: over 30 shots to break. Pause almost 2 sec. 4. Gold General Legendary: 15 shots to break. Pause about 0.5 sec. Heroic: 20 shots to break. Pause almost 2 sec. Part 2: White Ultra Focus Rifle fires about 2.5 sec. 4 sec in between bursts. I think it's overheating. Red Officer Focus Rifle fires for about 30 sec, about half a second of break, might be less. No overheat to be seen. Blue Minor Needle Rifle fired for about 30 sec, barely a break after. Gold General Plasma Repeater, fired for about 30 sec, no slow down seen and no overheat, almost no break. I rounded my counts because I am inaccurate, even with a measuring device."

The Plasma Rifles, volleys until the shield broke:

| Station | Rate Of Fire | Legendary (rate scale 2, pause scale 0.25) | Heroic (rate scale 0.5, pause scale 1) |
|---|---|---|---|
| red Officer | 30 | 15 | 21 |
| white Ultra | 0 (held) | 15 | 21 |
| blue Minor | 6 | 40 | over 30 |
| gold General | 20 | 15 | 20 |
| the pause between two volleys | 2.5 s written | about 0.5 s | almost 2 s |

The long bursts, on Legendary:

| Station | Seen | By the tags |
|---|---|---|
| white Ultra, Focus Rifle held | fires about 2.5 s, about 4 s between | 2.5 s to the overheat, 3.9 s until it fires again |
| red Officer, Focus Rifle at 15 pulls | about 30 s, no overheat | no overheat within the burst |
| blue Minor, Needle Rifle held | about 30 s | the whole burst (the control) |
| gold General, Plasma Repeater at 12 | about 30 s, no slowing, no overheat | cannot overheat by its flag |

**What it means: the table.**

- **The Rate of Fire scale does nothing to a written number in Reach.** On Legendary a 6 under a scale of 2 took 40 volleys: 6 pulls a second take about 37 by the pulls copy's measure (volleys times pulls came to 220 there), 12 would take 18. On Heroic a 20 under a scale of 0.5 took 20 volleys, the yardstick's 21, which is 15 pulls, the ceiling; 10 pulls would take about 31. Neither doubled nor halved.
- **A held trigger is left alone,** as it must be when nothing is scaled: white took red's count on both difficulties.
- **The Burst Separation scale acts.** The written 2.5 s came out as about 0.5 s under a scale of 0.25 and as almost 2 s under 1 (the products are 0.6 and 2.5; rounded counts, as the user says). So the copy's table was live, and the rate scale that stands beside the pause scale in it is simply not read for the firing rows.
- **The difficulty's enemy damage fits too:** 21 volleys on Heroic against 15 on Legendary is 1.4; the table's 1.2 against 1.6 gives 1.33.
- **What it settles and what not.** Reach ships 1 for the rate scale on every difficulty, so in Reach nothing changes either way. Halo 3 and ODST ship 1 as well. The games that ship another scale are Halo 1 (0.8 / 1 / 1.2 / 1.5), Halo 2 (0.9 / 1 / 1.25 / 1.5) and Halo 4 (0.7 / 0.8 / 1 / 1), and Reach's engine not reading the field proves nothing about theirs. The question moves into the boots of those three games, which are due for the heat question anyway.

**What it means: the heat.**

- **An enemy's weapon overheats in Reach, and by the tag's own numbers.** The held Focus Rifle fired about 2.5 s and was off about 4 s: threshold / (heat a round x rounds a second - heat loss) = 1.0 / (0.025 x 30 - 0.35) = 2.5 s, and 1.0 down to the recovery threshold 0.1 at the overheated loss 0.23 = 3.9 s.
- **Heat goes by the rounds fired.** The same rifle pulled 15 times a second fired on for the whole 30 s; half the rounds leave 0.025 net heat a second.
- **A 30 s burst is fired as written** (the Needle Rifle, no heat).
- **A pulled Plasma Repeater neither slows nor stops** in 30 s. With the "never overheats" flag on its tag, the two-burst limit has nothing to hold back on it.
- **So in Reach the two-burst limit works on real numbers,** with the pause as the difficulty table scales it.

**For the card session.** (1) In Reach the rate scale is not read: the ceiling needs no division by it there, and a held row could be filled as under a scale of 1; for Halo 1, Halo 2 and Halo 4 nothing is known yet. (2) The pause scale is read: the limit's shortened pause is right. (3) Heat as built (heat a round x real rate - loss against the threshold) is what the game does in Reach. (4) The Plasma Repeater's bursts can be let grow.

**The other five games.** The question is asked of every game, and each needs a level of its own, so they come one boot at a time after this one: Halo 2 on the Gravemind rig of test B (Brutes that stand and shoot), then Halo 1, Halo 3, ODST and Halo 4, each with one enemy on a heat weapon beside one on a weapon without heat, both firing long bursts. What the Reach boot shows of an overheating enemy (how it looks, how exactly the times fit) decides what is asked for there.

### Halo 2 (boot `heat2`, Gravemind; staged 2026-12-29)

**From data** (Gravemind's baseline). The Difficulty block, Easy / Normal / Heroic / Legendary: Rate of Fire 0.9 / 1 / 1.25 / 1.5, Burst Separation 1 / 1 / 0.7 / 0.5. Heat: Plasma Rifle and Brute Plasma Rifle 0.15 a round, 0.853 lost a second, threshold 1.0, 0.35 lost a second while overheated down to 0.1; Plasma Pistol 0.16 / 0.6; Beam Rifle 0.65 / 0.575; the Sentinel's beam 0.04 / 0.853, threshold 0.9. `ai\generic` holds every row here (the Brute characters hold none), two elements a row: Plasma Rifle 6 and 9 with bursts of 0.75 to 1.1 s; Brute Plasma Rifle 0 (held) with bursts of 0.4 to 0.8 s; Carbine 4 and 6. By the tags the shipped game overheats already: a held Brute Plasma Rifle gains 0.65 heat a second at its top rate, 0.45 a burst of 0.7 s, and the Legendary pause of 0.25 to 0.4 s cools 0.3 of it.

**Staged.** Test B's rig: the two squads the council chamber places at once are three Brutes on floor positions 9 wu and more apart, with no order (they stood and shot in every copy of test B), the level's order and berserk scripts skipped, the god shield, the Brutes with a body that cannot run out. Each weapon's row is `ai\generic`'s own, written in place on both elements, and each weapon fires only within 3.5 wu (`ai\generic`'s Maximum Firing Range for it), so one Brute is in play at a time, if Halo 2 reads that range as Reach does. The table is as shipped; the boot is played on Legendary.

| Brute | Weapon | Rate Of Fire, bursts | Where, from where the player faces at the start | By the tags |
|---|---|---|---|---|
| 1 | Plasma Rifle (blue bolts) | 9, bursts of 30 s | 13 m, to the left | overheats after 2.0 s at 9 pulls, after 0.85 s at 13.5 (9 x 1.5, if the table multiplies); 2.6 s until it fires again |
| 2 | Brute Plasma Rifle (red bolts) | 0 (held, as shipped), bursts of 30 s | 15 m, to the right | held it fires 7.5 rising to 10 for real: overheats after about 1.5 to 2.5 s; 2.6 s off |
| 3 | Carbine | 1, bursts of 12 s | 30 m, ahead | no heat: fires the whole burst, 12 pulls if the table does nothing, 18 if it multiplies by 1.5; 1.5 s between bursts if the pause scale acts, 3 s if not |

| If | Then |
|---|---|
| the plasma rifles stop by themselves after a second or two and come back after about 2.5 s | Halo 2's enemies overheat; the times say by which numbers |
| they fire the whole 30 s, as the Carbine fires its 12 | enemies do not overheat in Halo 2: the two-burst limit only holds bursts back there |
| the Carbine fires 18 times in a burst | the table's Rate of Fire scale multiplies a written number in Halo 2 (and the blue Plasma Rifle should then stop after under a second) |
| 12 times | it does nothing there either |
| all three fire from the start, at 13 to 30 m | Halo 2 does not read the firing range; the look is the same, with three at once |

Nothing in the copy grew: 243 bytes differ from the baseline in 19 runs (the squads and three locations, two script links, the three rows, three ranges, the Brute's body, the player models' god shield), the file's size is unchanged.

**Seen** (user, 2026-12-29, boot `heat2`). "Two of the Brutes stand still, the one with the normal Plasma Rifle chased me initially, but stopped. I provide multiple measurements this time to account for my inaccuracy. 1. Blue Plasma Rifle: Fires 2.66, 2.16, 2.53, 2.31, 2.39 seconds. Overheats, break is about 2.5 seconds. 2. Red Plasma Rifle: Fires 1.75, 1.65, 1.66, 1.91, 1.59 seconds. Overheats, break is also about 2.5 seconds. 3. 12 shots in one burst, about 2.5 sec pause in-between (it's unclear when the pause starts)"

| Brute | Seen | By the tags (a tick-by-tick run of the heat numbers) |
|---|---|---|
| Plasma Rifle, 9 pulls | fires 2.41 s on average (2.16 to 2.66), off about 2.5 s | 1.5 to 1.8 s at exactly 9 pulls; 2.3 to 2.5 s at 8; 2.8 to 3.2 s at 7.5; 0.7 s at 13.5 (9 x 1.5). Off 2.57 s |
| Brute Plasma Rifle, held | fires 1.71 s on average (1.59 to 1.91), off about 2.5 s | 1.53 s from the recovery threshold, 1.63 s from cold (8 rising to 11 over 0.8 s by the tag, 7.5 and 10 for real). Off 2.57 s |
| Carbine, 1 pull, bursts of 12 s | 12 shots a burst, about 2.5 s between | 12 if the table does nothing, 18 if it multiplies by 1.5; from the last shot to the next first one 2.5 s if the pause scale acts (1 s to the burst's end and 1.5 s), 4 s if not |

**What it means.**

- **Halo 2's enemies overheat, by the tag's numbers.** The held Brute Plasma Rifle fired 1.7 s against a predicted 1.5 to 1.6 s, and both rifles were off about 2.5 s against 2.57 s (1.0 down to 0.1 at the overheated loss of 0.35). So the two-burst limit works on real numbers in Halo 2 as well. It also means the shipped game overheats: by the same numbers a held Brute Plasma Rifle overheats within three of its shipped bursts on Legendary.
- **The table's Rate of Fire scale does not multiply a written number in Halo 2 either.** The Carbine fired 12 times in its 12 s, not 18, and the blue rifle would have stopped after 0.7 s under 13.5 pulls; it fired 2.4 s.
- **The pause scale probably acts.** 2.5 s from shot to shot is what 3 s written gives under Legendary's 0.5, with the second the burst still runs after its last shot; without the scale it would be 4 s. By the user's own note the start of the pause could not be seen, so this is likely, not certain; Reach showed it plainly.
- **A written 9 came out as about 8 pulls a second.** At exactly 9 the blue rifle would overheat after 1.5 to 1.8 s; it took 2.4 s on five measurements, which is what 8 pulls give (the held rifle beside it, timed the same way, was within 0.2 s of its prediction). So in Halo 2 a number may come out a little under what is written; in Reach it counted as written. One weapon and one number: an observation, not a rule.
- **The rig.** The two Brutes with a held trigger and a slow one stood; the Plasma Rifle Brute, the nearest, walked towards the player at first and then stood. Whether the short firing range kept the others silent from afar was not reported.

**For the card session.** Halo 2: the heat model and the two-burst limit fit; the rate scale is not read, so the ceiling needs no division by it and a held row could be filled as under a scale of 1, as in Reach. Left for the rate scale: Halo 1 (0.8 / 1 / 1.2 / 1.5) and Halo 4 (0.7 / 0.8 / 1 / 1, which differs from 1 only below Heroic).

### Halo 3 (boot `heat3`, Sierra 117; staged 2026-12-29)

**From data** (Sierra 117's baseline). The Difficulty block's Rate of Fire and Burst Separation scales are 1 on every difficulty, so only the heat is asked. Heat: Plasma Rifle 0.15 a round, 0.853 lost a second, 0.35 while overheated down to 0.1 (Halo 2's numbers); Plasma Pistol 0.14 a round, 0.6 lost, 0.45 while overheated down to 0.1; Flamethrower 0.07 / 0.5; Needler and Spike Rifle none. `ai\generic` holds the rows (the Grunt and Brute characters hold none), two elements each: Plasma Rifle 4 and 9, Plasma Pistol 4 and 9, Needler 3 and 10, with bursts of 0.4 to 1.6 s.

**Staged.** Sierra 117 is the proven Halo 3 test level (five Armed boots). Its first enemy squad, `sq_jw_u_cov_01`, 50 to 57 wu from the start, is a Brute Captain and four Grunts. In the copy it is three:

| Enemy | Weapon | Rate Of Fire, bursts | By the tags |
|---|---|---|---|
| Brute Captain | Plasma Rifle | 9, bursts of 30 s | off after 1.5 to 1.8 s at 9 pulls (2.3 to 2.5 s at 8, as Halo 2's came out); back after 2.6 s |
| Grunt | Plasma Pistol | 9, bursts of 30 s | off after 1.2 to 1.3 s at 9 pulls (1.5 to 1.8 s at 8); back after 2.0 s |
| Grunt | Needler | 5, bursts of 30 s | no heat: fires the whole burst (the control) |

All three run the level's command script `cs_crouch_walk`, which no starting location and no script call uses, cut down by two relinks to `(cs_enable_targeting) (cs_enable_looking) (sleep_forever)`, the stand-and-shoot script of the Reach rig: whether Halo 3 holds an actor with it the way Reach does is seen for the first time here. The second Grunt squad of the place and the four Phantoms of the section are emptied. The allies of the start and of the jungle walk keep their places and their scripts (the look test at the start needs its Marine) but carry no weapon. The three cannot die (the Grunt's body, and the Brute Captain's through the character it takes its vitality from); the player has the god shield. The rows are `ai\generic`'s own, written in place on both elements.

| If | Then |
|---|---|
| the two plasma weapons stop by themselves after a second or two and come back after 2 to 2.5 s, while the Needler fires on | Halo 3's enemies overheat; the times say by which numbers |
| all three fire the whole 30 s | they do not: the two-burst limit only holds bursts back in Halo 3 |
| the three walk about | the cut-down script does not hold an actor in Halo 3; the look at the weapons is the same |

Nothing in the copy grew: 230 bytes differ from the baseline in 35 runs (two script links, the squad's fire teams and locations, five emptied squads, the allies' weapons, the three rows, two characters' vitality, the god shield), the file's size is unchanged.

**Seen** (user, 2026-12-29, boot `heat3`). "Testing Setup: Enemies move and they throw grenades. Allies are unarmed. Brute Captain Plasma Rifle fires 2.43, 2.11, 2.08, 2.81, 2.18 seconds, overheats. Break is 2.33, 2.61, 2.83, 2.44, 2.53 seconds. Grunts were killed by Arbiter melee or their own Grenades."

| Enemy | Seen | By the tags |
|---|---|---|
| Brute Captain, Plasma Rifle, 9 pulls | fires 2.32 s on average (2.08 to 2.81), off 2.55 s on average (2.33 to 2.83) | 1.5 to 1.8 s at exactly 9 pulls, 2.3 to 2.5 s at 8; off 2.57 s |
| Grunt, Plasma Pistol | no reading: the Grunts died | |
| Grunt, Needler | no reading | |

**What it means.**

- **Halo 3's enemies overheat, by the tag's numbers.** The off time is the tag's to the hundredth (2.55 s against 2.57 s: 1.0 down to 0.1 at the overheated loss of 0.35), measured five times. The two-burst limit works on real numbers in Halo 3.
- **A written 9 came out as about 8 pulls a second, as in Halo 2.** 2.32 s of fire is what about 8.3 pulls give (Halo 2: 2.41 s, about 8.2); exactly 9 would overheat after 1.5 to 1.8 s. Two games now agree, on one weapon and one number: in Halo 2 and Halo 3 a number seems to come out about a tenth under what is written, where Reach counted it as written.
- **The Plasma Pistol and the control gave no reading,** and none is needed for the question: the rhythm of fire and the exact off time are the overheat.
- **The rig did not hold.** The cut-down command script (targeting, looking, sleep forever) holds an actor in Reach and did not in Halo 3: the three moved and threw grenades. The Grunts died although the Grunt character's body vitality was set to a million: by an ally's melee and by their own grenades. The Brute Captain, made immortal through its parent character, lived. For the remaining games: no reliance on a hold script, no Grunts as stations, and allies taken out of reach where the level has any.

### ODST (boot `heato`, Tayari Plaza; staged 2026-12-29)

**From data** (Tayari Plaza's baseline). The Difficulty block's rate and pause scales are 1 on every difficulty. The red Plasma Rifle has the blue one's heat (0.15 a round, 0.853 lost a second, 0.35 while overheated down to 0.1), and its row on `ai\generic` is 4 and 9 with bursts of 0.6 to 1.6 s (one block with the blue rifle's row). The level has no allies at its start, and its first enemies are a Phantom drop right in front of the player: two squads with one Brute Captain each and three Grunts, and two squads of Grunts. The Brute Captains draw their weapon from one shared list of four (Spike Rifle, red Plasma Rifle, Carbine, Brute Shot).

**Staged**, with what Halo 3's boot taught: nothing is held and nothing is emptied.

| What | In the copy |
|---|---|
| the Brute Captains' weapon list | all four entries name the red Plasma Rifle, so every Brute Captain that uses the list carries it (the two of the first drop; three squads later in the level) |
| the red Plasma Rifle's row on `ai\generic` | 9 pulls, bursts of 30 s, on both elements |
| every Brute character that holds a vitality block | a body that cannot run out |
| the player | the god shield |

By the tags the rifle goes off after 1.5 to 1.8 s at exactly 9 pulls and after 2.3 to 2.5 s at 8, which is what Halo 2 and Halo 3 came out at, and fires again after 2.57 s. If it fires its whole 30 s, ODST's enemies do not overheat.

Nothing in the copy grew: 127 bytes differ from the baseline in 16 runs (the list's four entries, the row's two elements, nine vitality blocks, three player models), the file's size is unchanged. The map that was live before the test was not the baseline (the user's own build of the level); it is saved and goes back as it was.

**Seen** (user, 2026-12-29, boot `heato`). "It makes it really hard to count, when they move behind cover and interrupt their bursts with grenades. So these are even rougher than usually. Fires for: 2.37, 2.42, 1.98, 2.16, 2.19, 2.04, Break for: 2.69, 2.56, 2.34, 3.23, 2.48 Overheats."

| Brute Captain, red Plasma Rifle, 9 pulls | Seen | By the tags |
|---|---|---|
| fires | 2.19 s on average (1.98 to 2.42), six times | 1.5 to 1.8 s at exactly 9 pulls, 2.3 to 2.5 s at 8 |
| off | 2.66 s on average, 2.56 s in the middle (2.34 to 3.23), five times | 2.57 s |

**What it means.**

- **ODST's enemies overheat, by the tag's numbers.** The off time fits again, the fire time is the two earlier games' (Halo 2 2.41 s, Halo 3 2.32 s). The two-burst limit works on real numbers in ODST.
- **The written 9 comes out as about 8 pulls a second in a third game.** 2.19 s is what about 8.4 pulls give. Halo 2, Halo 3 and ODST agree to a tenth of a pull; Reach counted the number as written.
- **The rig, by the user's word:** enemies that move behind cover and break their bursts with grenades are hard to time. Nothing was held here on purpose, after the hold script failed in Halo 3. For Halo 4 and Halo 1 the enemies are kept in the open and without grenades by their tags (no script): their walking animations' root motion near zero, the grenade chance zero.

### Halo 4 (boot `heat4`, Dawn; staged 2026-12-29)

**From data** (Dawn's baseline; all eight Halo 4 levels where it says so).

- The Difficulty block ships a Rate of Fire scale of 0.7 / 0.8 / 1 / 1 and a Burst Separation scale of 0.8 / 0.9 / 1 / 1 (Easy to Legendary). Both are 1 from Heroic up, so only an edited table shows what they do.
- A firing row holds 1, 2 or 4 pattern elements in Reach and Halo 4 (Dawn: 76 rows of one, 115 of two, 25 of four; Reach's Lone Wolf: 33, 73 and 22; Halo 3's rows hold two). The four of `ai\generic`'s rows rise from the first to the last: the Storm Rifle's say 4.25 / 12 / 12 / 12 pulls with bursts of 0.6 to 0.9, 0.75 to 1.2, 0.75 to 1.2 and 1.2 to 1.8 s, and pauses that shorten. That reads as one element a difficulty; it is a reading, not a measurement. No earlier boot depends on it, because every one of them wrote all elements alike. This boot tests it: each element holds a pattern that cannot be taken for another.
- The Storm Rifle: 10 rounds a second held, 0.09 heat a round, 0.55 lost a second; above 1.0 it is overheated and loses 0.3 a second down to 0.1. A tick run of these numbers: held from cold, 27 rounds in 2.6 s, off 3.0 s, after that 25 rounds in 2.4 s each time. At 1, 2 or 4 rounds a second it never overheats.
- Dawn has no ally. Its own start point "observatory" (`ins_observatory`) puts the player at the observation deck's entrance, inside the volume that starts the level's first enemies: one Elite at the middle console 20 wu ahead (`sq_obs_start_elite_01`, a Storm Rifle, no grenades) and Grunts. The script switches enemy grenades off for this fight and waits for the whole group to die before anything else happens. A normal start passes start point 0, the opening film (read from the script's own index globals). The scripts ask in one more place which start point runs: the startup script fades the screen in only for a start point past the cryo one (the film and the cryo start fade in themselves), so a re-routed normal start would have stayed black. The first copy of this boot had that fault; it was found by reading the scripts in running order and the copy was replaced before it was played.
- A spawn point's Difficulty Flags say on which difficulties it exists (Requiem ships the pairs 3 / 12, 7 / 8 and 1 / 6 on its field squads). The shipped game already runs puppet shows whose actor is missing on a difficulty (Requiem's `pup_elite_orders_2`, Infinity's `lakeside_wounded_marine_pup`), and the Elite's own show here holds the Elite alone.

**Staged**, with what the user said after ODST ("they move behind cover and interrupt their bursts with grenades"): one enemy, in the open, that stays where it stands, by its tags and without a hold script.

| What | In the copy |
|---|---|
| the start | a normal start (and the cryo start point) runs the level's own observatory start: one relink each in `f_insertion_index_load`, nothing added or removed (the Midnight flight skip's technique) |
| the startup script's fade-in | no longer behind its test of the start point: `(if (> (game_insertion_point_get) def_insertion_index_cryo) (fade_in ..))` became `(fade_in ..)`, one relink |
| the Grunts of the first group (four squads, eleven spawn points) | Difficulty Flags 1: they exist on Easy only |
| the Elite's character (`storm_elite`) | a body and a shield that cannot run out; Evasion Chance, Melee Chance and Grenade Chance 0 |
| the Elite's walking (`storm_elite_ai`, 92 move animations) | root motion x 0.01: it runs 0.04 wu a second instead of 3.72 (every Elite of the level) |
| the Storm Rifle's row on `ai\generic` | elements 1 and 2 (Easy, Normal): 1 pull, bursts of 5 s; element 3 (Heroic): 2 pulls, bursts of 6 s; element 4 (Legendary): 0, the held trigger, bursts of 30 s; pauses of 4 s in all four |
| the difficulty table | Heroic: Rate of Fire 0.5 and Burst Separation 0.25 (both ship 1); the other three difficulties as shipped |
| the player | the god shield |

**What each outcome means.**

- **Legendary** (the heat; the table is 1 there). Fires about 2.5 s and is off about 3 s, again and again: Halo 4's enemies overheat by the tag's numbers. Fires 30 s and rests 4 s: they do not overheat.
- **Heroic** (the table). Twelve single shots in 6 s, and 4.5 s from the last shot to the next first one: neither scale does anything. Six shots in 6 s: the Rate of Fire scale multiplies a written number in Halo 4. 1.5 s to the next first shot: the Burst Separation scale acts.
- **Either difficulty.** Single shots a second apart in bursts of five, or one and the same pattern on both difficulties: the four elements are not one a difficulty, and the pattern seen says which element the game read.

Checked: every write read back, and the three edited scripts printed in running order read as meant (the dispatcher's film and cryo branches end in `(ins_observatory)`, the startup ends in `(fade_in 0 0 0 15)`). 4,131,280 bytes differ from the baseline and every one lies in an intended write: 101 in the tags (the row's four elements, two table scales, seven fields of the Elite, eleven flags, three script links, the player's model), the Elite's animation page recompressed into its own slot (4,047,038 bytes in a slot of 4,149,248; it unpacks to its old size with 13,367 bytes changed), that page's entry in the page table, and the file's checksum. The size is unchanged. Installed 2026-12-29 12:44, live = staged. The map that was live before was not the baseline (the user's own build of the level); it is saved and goes back as it was.

**Seen** (user, 2026-12-29, boot `heat4`, Legendary and Heroic). "This test setup worked, apart from me being able to die. Legendary: 5 single shots in a burst, then a break. Time before break: 4.36, 4.06, 4.62, 4.13, 4.21, 3.95. Break time: 4.61, 4.92, 4.37, 4.90, 4.87. Heroic: 5 single shots in a burst, then a break. Time before break: 4.01, 3.25, 4.04, 3.95, 4.06, 4.03, 4.07. Break time: 1.62, 1.66, 1.88, 2.09, 1.97, 1.90, 1.97."

| | Legendary (table 1 and 1) | Heroic (table 0.5 and 0.25) | The marker of elements 1 and 2 (1 pull, bursts of 5 s, pauses of 4 s) gives |
|---|---|---|---|
| shots a burst | 5 | 5 | 5 |
| first shot to last | 4.22 s (3.95 to 4.62), six times | 3.92 s, 4.03 in the middle (3.25 to 4.07), seven times | 4.0 s |
| last shot to the next first | 4.73 s (4.37 to 4.92), five times | 1.87 s (1.62 to 2.09), seven times | 5.0 s under a pause scale of 1, 2.0 s under 0.25 |

**What it means.**

- **The rig works**: the level begins at the observation deck, one Elite, in the open, and it stays. The god shield did not hold: the copy lacked the player model's root Maximum Vitality (70), which the armed test's god shield writes beside the two pools. My omission; the second copy writes it, and its bolt cannot hurt.
- **A row's four elements are not one a difficulty.** On Heroic and on Legendary the game read the pattern of the first two elements (which were made alike), not the third and not the fourth. My reading from the data was wrong. What picks an element is open; the shipped four are no plain ladder either (the first and the fourth share one loose aim, the second and the third aim tightly). What follows: a test writes every element alike, as every earlier boot did; a card treats every element on its own and assumes no order.
- **The table's Rate of Fire scale does nothing to a written number in Halo 4.** Under 0.5 the 1 pull a second stayed 1 (5 shots in 4 s; half the rate gives 3). Reach and Halo 2 gave the same.
- **Its Burst Separation scale acts.** 4 s written came out as about 1 s under 0.25 and about 4 s under 1 (the measured 1.87 s and 4.73 s hold the burst's own last second).
- **A number, a burst length and a pause count as written**: 1 pull is one shot a second, a 5 s burst is five of them.
- **The heat question is not answered**: at one round a second the Storm Rifle cannot overheat. A second copy asks it.

**Second copy (boot `heat4b`, staged 2026-12-29).** The same level and rig, with three changes: all four elements of the Storm Rifle's row hold the held trigger with 30 s bursts and 4 s pauses (whichever the game reads, it reads this); the difficulty table is as shipped; the god shield holds the root Maximum Vitality too, and the Storm Rifle's bolt does 0.01 damage instead of 8. By the tags the rifle fires 2.6 s, then 2.4 s each time, and is off 3 s; if it fires its whole 30 s, Halo 4's enemies do not overheat. Checked as the first copy: read-back of every write; 4,131,293 bytes differ from the baseline, every one in an intended write (114 in the tags, the Elite's animation page, its page table entry, the checksum); installed 2026-12-29 13:06 over the first copy, live = staged; the user's saved map is untouched.

**Seen** (user, 2026-12-29, boot `heat4b`, Legendary). "Shoots and overheats. Fires for 2.80, 2.56, 2.43, 2.58, 2.54, 2.50 second. Break for 2.96, 2.95, 2.86, 2.81, 2.90 seconds."

| Elite, Storm Rifle, the held trigger | Seen | By the tags |
|---|---|---|
| fires | 2.57 s on average (2.43 to 2.80), six times | 2.6 s from cold, 2.43 s each time after |
| off | 2.90 s on average (2.81 to 2.96), five times | 3.0 s |

**What it means.**

- **Halo 4's enemies overheat, by the tag's numbers**, on the fire time and on the off time alike. The two-burst limit works on real numbers in Halo 4.
- **A held trigger fires the weapon's own 10 rounds a second in an enemy's hands**: the fire time fits a round every three ticks to a tenth of a second. A held row needs no correction there.
- With Reach, Halo 2, Halo 3 and ODST that is five games of five. Left: Halo 1.

### Halo 1 (boot `heat1`, The Silent Cartographer; staged 2026-12-29)

**From data** (The Silent Cartographer's baseline, which is also the live map).

- Halo 1 keeps an enemy's firing data on its actor variant: Rate Of Fire (0 is the held trigger), Burst Duration, Burst Separation, and three sets of multipliers for a new target, for moving and for berserk. There are no pattern elements, so Halo 4's open question does not arise.
- The Difficulty block ships a Rate of Fire scale of 0.8 / 1 / 1.2 / 1.5 and a Burst Separation scale of 1.2 / 1 / 0.8 / 0.5. Both differ from 1 on Legendary, so the table is left as shipped.
- The Plasma Rifle: 7 rising to 10 rounds a second over 1.8 s, 0.08 heat a round, 0.3 lost a second; above 1.0 it is overheated until it is back at 0.25 (Halo 1 has one loss rate). A tick run: held from cold, 23 rounds in 2.7 s, off 2.6 s, after that 18 rounds in 2.2 s each time.
- The level script (`mission_beach_lz`, read from the kit's source) orders the beach's platoons about: `(ai_defend ..)`, and `(ai_retreat beach_lz/camp_toon)` about ten seconds after the landing once fewer than two of the camp live. By the data neither order moves the two Elite squads (they name no squad to fall back to); they are taken out of their platoons all the same, so no order reaches them.
- The beach: the landing places the encounters `beach_lz` and `beach_lz_marine`. Two Elite squads stand within 17 wu of the landing and 14.4 wu apart (`camp_elite`, `last_elite`), one Elite each. Minor Elites are promoted by difficulty, and both minor variants promote into the Plasma Rifle major; a major is not promoted.

**Staged**: two Elites on an open beach, nobody else, each firing only when the player is within 6 wu.

| What | In the copy |
|---|---|
| every other squad of the two landing encounters (the nine Marines, the Grunts, the Jackals, the Elites at the arch) | counts 0: they field nobody |
| `camp_elite` | one minor Elite with a Plasma Rifle (blue), no promotion, in no platoon |
| `last_elite` | one major Elite with a Needler (red), no promotion, in no platoon |
| the Plasma Rifle variants (minor, and the major it could become) | Rate Of Fire 0, bursts of 30 s, pauses of 4 s |
| the Needler variants (major and minor) | Rate Of Fire 1, bursts of 6 s, pauses of 4 s |
| all four variants | no other pattern for a new target, moving or berserk (multipliers 1, new-target time 0); fires within 6 wu only; no melee; body and shield cannot run out |
| the Elite's walking (18 move animations) | root motion x 0.01: it runs 0.03 wu a second instead of 2.99 |
| the player | the god shield of the Halo 1 enemy tests |

**What each outcome means** (Legendary).

- **The blue Elite** (the heat). Fires about 2.7 s, then about 2.2 s each time, and is off about 2.6 s: Halo 1's enemies overheat by the tag's numbers. Fires 30 s and rests: they do not overheat.
- **The red Elite** (the table). Six needles a burst: the Rate of Fire scale does nothing to a written number; nine: it multiplies by its 1.5. From the last needle to the next first one 3 s: the Burst Separation scale acts (4 s x 0.5, and the burst's own last second); 5 s: it does not.

Checked: every write read back; 3,750 bytes differ from the baseline and every one lies in an intended write (27 in the squads, 165 on the four variants, 3,546 of root motion, 12 on the player's collision model); the size is unchanged. Installed 2026-12-29 13:35, after Dawn was restored (a first copy from 13:32, with the squads still in their platoons, was replaced before anyone played it): live = staged, and the map saved before it equals the baseline.

**Seen** (user, 2026-12-29, boot `heat1`, Legendary). "Blue Elite, skipped first Burst. Fires for 1.94, 1.51, 1.55, 1.82, 1.46 second. Overheats. Break for: 1.97, 2.40, 2.10, 2.38 seconds. Red Elite: (Up to) 10 Needles. Halo 1 enemies need to reload, which I think might be unique for all the games. It does not interrupt their current burst. Break between bursts: 1.88, 1.85, 1.82."

| | Seen | By the tags |
|---|---|---|
| blue Elite, Plasma Rifle held: fires | 1.66 s on average, 1.55 in the middle (1.46 to 1.94), five times, the first burst left out | 2.2 s if the rate ramp starts again after every break; 1.4 s at the ramp's top rate throughout |
| ... is off | 2.21 s on average (1.97 to 2.40), four times | 2.6 s |
| red Elite, Needler at a written 1 pull, 6 s bursts: needles a burst | up to 10 | 6 or 7 at 1 a second; 9 or 10 at 1.5 a second |
| ... from the last needle to the next first | 1.85 s (1.82 to 1.88), three times | 2 s if the pause scale's 0.5 acts on the written 4 s; 4 s and more if not |

**What it means.**

- **Halo 1's enemies overheat too**: six games of six. The times are the tags' in kind, but they fit the tick run less closely than in the other five games: the rifle fires about a quarter shorter and is back about a seventh sooner. The nearest plain reading (mine, not measured apart): under one held trigger the rate does not fall back to the foot of its ramp, so after a break the rifle fires its top 10 rounds a second from the first round (that gives 1.4 s; three of the five times are 1.46 to 1.55). For a limit in Halo 1 the safe side is the ramp's top rate from the first round, and a weapon that is back a little before the tags say.
- **Halo 1's Rate of Fire scale multiplies a written number**, in the only game of the four tested where it does. A written 1 pull a second fired up to 10 needles in a 6 s burst, which is 1.5 a second, Legendary's scale. This is by the count; the burst's own length was not timed. So in Halo 1 a written N fires 0.8 N, N, 1.2 N and 1.5 N from Easy to Legendary.
- **Its Burst Separation scale acts**: 4 s written came out as 1.85 s (0.5 x 4 = 2).
- **Halo 1's enemies reload**, and the reload does not stop the burst's clock, so a burst that meets an empty magazine fires fewer rounds ("(Up to) 10"). The Needler holds 20 rounds and reloads in 1.0 s; the Assault Rifle holds 60 and takes 3.4 s; the plasma weapons have no magazine. On a magazine weapon in Halo 1 rate x burst length is therefore not all of it: a burst cannot fire more than is left in the magazine, and a reload inside it is lost fire.

### The six games side by side (2026-12-29)

| Game | An enemy's weapon overheats | Seen: fires / is off | By the tags | The table's Rate of Fire scale | The table's Burst Separation scale |
|---|---|---|---|---|---|
| Halo 1 | yes | 1.66 s / 2.21 s (Plasma Rifle, held) | 1.4 to 2.2 s / 2.6 s | multiplies a written number (ships 0.8 / 1 / 1.2 / 1.5) | acts (ships 1.2 / 1 / 0.8 / 0.5) |
| Halo 2 | yes | 1.71 s / about 2.5 s (Brute Plasma Rifle, held) | 1.5 to 1.6 s / 2.57 s | does nothing (ships 0.9 / 1 / 1.25 / 1.5) | probably acts (ships 1 / 1 / 0.7 / 0.5) |
| Halo 3 | yes | 2.32 s / 2.55 s (Plasma Rifle, 9 pulls) | 2.3 to 2.5 s at 8 pulls / 2.57 s | ships 1 everywhere: nothing to act | ships 1 everywhere |
| ODST | yes | 2.19 s / 2.66 s (red Plasma Rifle, 9 pulls) | 2.3 to 2.5 s at 8 pulls / 2.57 s | ships 1 everywhere | ships 1 everywhere |
| Reach | yes | about 2.5 s / about 4 s (Focus Rifle, held) | 2.5 s / 3.9 s | does nothing (ships 1; tested at 2 and 0.5) | acts (ships 1 / 1 / 0.9 / 0.5) |
| Halo 4 | yes | 2.57 s / 2.90 s (Storm Rifle, held) | 2.4 to 2.6 s / 3.0 s | does nothing (ships 0.7 / 0.8 / 1 / 1; tested at 0.5) | acts (ships 0.8 / 0.9 / 1 / 1; tested at 0.25) |

A written number: counts as written in Reach (13 = 13) and Halo 4 (1 = 1); comes out about a tenth low in Halo 2, Halo 3 and ODST (a written 9 fired as 8.2, 8.3 and 8.4, one number in each game); is multiplied by the table in Halo 1. A held trigger fires the weapon's own rate everywhere it was timed. Only Halo 1's enemies reload.

## The answers, one line each

Every boot is played and no test copy is live (2026-12-29 16:27; the session was reopened on 2026-12-28 for the boots `beam`, line 12, `pulls`, line 13, and `table`, `heat2`, `heat3`, `heato`, `heat4`, `heat4b` and `heat1`, lines 14 to 16). The user, the same day: "I assume we can start with the enhancer work now." What is to be built from these answers is the card session's work.

1. **Recharge (Reach, seen):** the engine reads `Runtime Shield Recharge Velocity`, not `Shield Recharge Time`. The Recharge Time cards need a velocity row (1 / time) to do anything; body pair, delay and the other games not measured.
2. **Rate Of Fire 0 (Reach, seen and counted):** no gain on one-shot-a-pull weapons; on a charging weapon it silences the enemy; on an automatic 0 fires the weapon's own rate with its ramp, and a number fires one shot a pull, capped neither by the weapon's Rounds Per Second nor by its Fire Recovery Time (5 pulls gave about 4 shots a second on weapons limited to 2). So 0 is slower than any number above the weapon's own rate, and it is not the top of the ladder.
3. **Engineer (Reach, seen):** the detonation thresholds change nothing; eight Engineers with three settings all took the same 2 magazines and a bit. The card stays gated in Reach.
4. **Fire Recovery Time (from the 2026-11-24 measurement):** ignored by a held automatic. User: the reversed-only card stays out.
5. **Gravity below 0 (Halo 4, seen):** it works, the shots curve up.
6. **Lead time (Reach, both sides seen; settled):** the bolt's lead time is the player's and not the enemies'. Enemies lead by their own `Target Leading`, which works strongly (0: a strafing player's shield never broke; 1: it broke in 1.5 times the standing time, with the bolt's lead time at 1.0 or at 0 alike). A player's autoaimed shot leads by its flight time, and the field is the cap on that: 0 no lead, 0.1 too little for a 0.7 s flight, 1.0 / 2.0 / 3.0 all enough. The weapon's `Deviation Angle` does not bear on it (0, 5 and 40 degrees alike), so there is no steering to switch. A higher value matters only where the shipped one is below the flight time to the edge of the weapon's autoaim range: in Reach the six slow explosive and needle weapons (they ship 0 or 0.2); on the four plasma weapons (1.0) nothing changes above 1.0, and little below it until about 0.5. The reading of the 3.0 report as the lead itself was confirmed by the user on 2026-12-25.
7. **Quick looks:** (a) the Halo 4 laser with radius 0.6 hurts the shooter when fired at the ground (seen); (b) the Enforcer panel field acts, one panel outlasts the other, and the raised one shows no colour change when hit (seen); (c) a start of 0 switches misfiring off in Halo 4 (seen on two weapons, both run dry), so the Misfire card as built is dead and needs a start above 0; (d) a Reach Grunt Ultra shows no shield (seen).
8. **Plasma Repeater heat (Reach, seen):** the function edit works; at a tenth of the heat the gun never slows.
9. **Ramp Up (Reach, seen, found on the way):** the engine reads the runtime rate, not the time (the rate-only weapon ramped, the time-only one fired at full rate at once). The 13 cards that write only the times need a rate row.
10. **The other games (from data):** no boot needed. Recharge and ramp: in all five later games the rate is exactly 1 / time on every shipped tag, so a card that writes both is right whichever one a game reads. Rate Of Fire and Target Leading: the definition text is word for word the same in all five, and Reach behaved as it says; only "a pull is not capped by the weapon's own rate" rests on Reach alone.
11. **`zero_is` for enemy Rate Of Fire (from data):** nothing needs storing per enemy and weapon. A 0 is the weapon's own held rate, each firing row names its weapon, and the patcher can read the rate from that weapon's tag; at most one number per weapon (31 to 39 weapons a game ship a 0 row, 49 to 60 rows, most of them on `ai\generic`). The three rows with `zero_is` 1.0 meet a 0 only on the Elite's Assault Rifle and Spartan Laser rows, and 1.0 makes the Assault Rifle fire about an eighth as fast. The Reach Elite card reaches seven human-weapon rows and no Covenant weapon at all. Suggestion: read the rate when patching, through one helper shared by the cards and the Armed passes. Halo 2's Armed Grunt half rate does so already; Halo 1's leaves a 0 alone (decided 2026-11-06); Halo 3, ODST, Reach and Halo 4 have no Grunt half rate at all. Decided by the user 2026-12-23: the Halo 1 exception goes, the Armed Grunt half rate comes to Halo 3, ODST, Reach and Halo 4, charge and melee rows stay at 0. Burst weapons: their own rate is bursts a second = 1 / (Shots Per Fire / Rounds Per Second + Fire Recovery Time); whether a number above it fires more bursts is staged (boot `burst`). Halo 2's helper reads the Battle Rifle as 15, so an Armed Grunt's "half rate" there is 7.5 pulls a second today. Seen 2026-12-23 (boot `burst`, Reach): on a burst weapon a pull is the whole burst, fired at once, and pulls are capped neither by the recovery nor by the burst's length (6 s volleys: held 3 bursts; 1 / 2 / 5 pulls a second 6 / 10 / 25 bursts). So a 0 there stands for the held cadence in bursts a second, and a number is worth Shots Per Fire rounds a pull. Asked 2026-12-25: do decimal numbers work? From data every game ships them (below 1 too, and on the Battle Rifle's rows), and every rate card multiplies (x1.2, x1.1 or x2 a pick), so the cards write decimals already; whether the game counts the fraction is staged (boot `burst2`: 0.25, 1, 1.5 and 2.5 pulls a second on the burst weapon, 12 s volleys). Seen 2026-12-25 (boot `burst2`): decimal numbers count. 1 / 1.5 / 2.5 pulls a second gave 12 / 18 / 30 pulls in 12 s, exact to the pull, and 0.25 gave 4 (one pull every 3 to 4 s: neither a held trigger nor rounded up to 1). So the multiplying rate steps act as written on every row, and a 0 can be filled with the weapon's held rate as a decimal. The white Ultra's pulls were confirmed as single pulls on 2026-12-25. Asked the same day: multiply or add, and a slower rule for burst weapons? From the code a pick already adds (linear stacking: a share of the shipped number); a fixed count would hit the slow heavy weapons hardest, so the share stays, as a suggestion. A burst rule is a balance choice: the share divided by the square root of Shots Per Fire is the suggestion (or by Shots Per Fire, stricter); the decision is the user's with the card session. Found on the way: an inverted step can write 0, which is the held trigger; Rate Of Fire rows need a floor above 0. Decided by the user 2026-12-25: the step stays a share, no rule for burst weapons (raised again if play shows a problem), and the floor above 0 is built now.
12. **A beam under a number (Reach, seen 2026-12-28):** the Focus Rifle stays a steady beam when its trigger is pulled instead of held. 15 pulls a second do about six tenths of the held beam's damage (8 beams to break a shield against 5), so the Armed Grunt's half rate is a real half on a beam. 30 does no more than 15 (9 beams): a pulled trigger tops out at about 15 a second, half of a held beam, so no number reaches the held trigger there. 7.5 did about a third. For the helper: a held row of a weapon that fires more than 15 rounds a second loses fire when it is filled and stepped (Halo 2's SAW port and Enforcer needler, Halo 4's SAW); measured on one weapon. Corrected the same day (line 13): those three fire 15 a second held, so a number there changes nothing rather than lowering their fire; the rule built from it stands. The sound, the user afterwards: "The sound should be fine as well."
13. **Numbers above 30, and a held trigger slower than 30 (asked 2026-12-28; from the earlier boots and the fire rule, the rest staged):** for a held weapon slower than 30 the number that equals the held trigger exists (seen on the slowed Needler: 2 pulls a second = the held 2 rounds), and it is the rate the trigger really fires at. By the fire rule of 2026-11-23 that is a round every ceil(30 / rate) ticks: a tag rate of 20 or 25 fires 15, 11 and 13 fire 10, 8 fires 7.5. So only the beams (30) outrun a pulled trigger. For the helper: it fills the tag rate, which lies above the real held rate wherever the tag rate is off a rung. Staged (boot `pulls`): the Focus Rifle under 31, 60, 120 and 1000 (does a number above 30 become the held trigger); a Plasma Rifle at a tag rate of 20 under 0, 10, 13 and 30 (does an enemy's held trigger follow the fire rule, what is a number between two rungs worth, is 30 no more than 15 on bolts). Seen the same day (boot `pulls`): 31, 60, 120 and 1000 took 8 or 9 beams like 15 and 30 (held 5), so no number reaches a held beam; the Plasma Rifle took 14 to 15 volleys held and at 30 pulls alike, so an enemy's held trigger at a tag rate of 20 fires 15 and the ceiling of 15 holds on bolts; 13 took 17 volleys and 10 took 22, so a number counts as written between the rungs (about 13 and 10 pulls a second). For the cards: a Rate Of Fire step can raise a held row only where the weapon really fires 10 or less held, and any number only up to 15. Asked the same day: could the burst be lengthened where the rate is capped? From data yes: `Burst Duration` stands in the same row and is taken as written (seen at 1, 6 and 12 s); only the general card `General Bursting` steps it today, no card of one enemy and no fallback. Suggested: the step raises rate times burst length, the rate to 15 and the rest on the burst, the burst kept under the weapon's overheat time on a beam. The user, the same day: "That sounds good. One thing on the overheat: It needs to take the live overheat time if the heat of the weapon was changed. The card will need a new name as well." Live means the weapon as the run's weapon cards leave it, read after them, and the pause counts too: on Legendary the Focus Rifle's shipped burst only just balances its halved pause. Decided by the user: "Let's go with Volume of Fire and for the limit, two bursts and then overheating is fine enough." So the card is named Volume of Fire, and a burst may be as long as two in a row from cold do not overheat (the Focus Rifle on Legendary: about 1.7 to 1.8 s against the shipped 1.05).
14. **The difficulty table, and overheating in an enemy's hands (asked 2026-12-28; staged):** the user, after Volume of Fire was built: "Let's do a test for the difficulty table and also a test in every game to see if enemy weapons overheat at all." Reach ships a Rate of Fire scale of 1 on every difficulty, so the boot `table` writes 2 (Legendary) and 0.5 (below it) and a Burst Separation scale of 0.25 against 1, and counts the Plasma Rifles of the pulls copy on two difficulties; four more stations fire 30 s bursts (Focus Rifle held and at 15 pulls, a Needle Rifle as the control, a Plasma Repeater). From data: Reach's Plasma Repeater carries "never overheats". The other five games follow one boot at a time. Seen 2026-12-29 (boot `table`, Legendary and Heroic): the Rate of Fire scale does nothing to a written number in Reach (6 under a scale of 2 took 40 volleys, as 6 pulls do; 20 under 0.5 took the ceiling's count); the Burst Separation scale acts (2.5 s written: about 0.5 s under 0.25, almost 2 s under 1); a held trigger is left alone. Heat: the held Focus Rifle fired about 2.5 s and was off about 4 s, the tag's own two numbers; the same rifle at 15 pulls fired the whole 30 s, so heat goes by rounds fired; a pulled Plasma Repeater neither slowed nor stopped. Open: the rate scale in Halo 1, Halo 2 and Halo 4, which ship one other than 1, and the heat question in the other five games. Staged 2026-12-29 (boot `heat2`, Gravemind): three standing Brutes, a Plasma Rifle at 9 pulls and a held Brute Plasma Rifle with 30 s bursts (do they overheat, and when), a Carbine at 1 pull with 12 s bursts (12 pulls a burst, or 18 if Halo 2's table multiplies by its 1.5). Seen the same day: both plasma rifles overheat (the held Brute Plasma Rifle fires 1.7 s, the tags give 1.5 to 1.6; off about 2.5 s, the tags 2.57), so Halo 2's enemies overheat by the tag's numbers; the Carbine fired 12 times a burst, so the rate scale does nothing there either; the pause scale probably acts (2.5 s from shot to shot); the Plasma Rifle at a written 9 fired 2.4 s, which is about 8 pulls a second and not 9. Open: Halo 1, Halo 3, ODST and Halo 4 for the heat, Halo 1 and Halo 4 for the rate scale. Staged 2026-12-29 (boot `heat3`, Sierra 117): the first enemy group as a Brute Captain with a Plasma Rifle and two Grunts with a Plasma Pistol and a Needler, 30 s bursts, held by a cut-down command script. Seen the same day: the Brute Captain's Plasma Rifle fires 2.32 s and is off 2.55 s (the tags: 2.57), so Halo 3's enemies overheat by the tag's numbers; its written 9 came out as about 8 pulls again, as in Halo 2; the hold script did not hold in Halo 3 and the Grunts died, so the pistol and the control gave no reading. Open: ODST, Halo 4 and Halo 1 for the heat, Halo 1 and Halo 4 for the rate scale. Staged 2026-12-29 (boot `heato`, Tayari Plaza): the Brute Captains of the first Phantom drop all carry the red Plasma Rifle, 9 pulls with 30 s bursts; nothing held, nothing emptied. Seen the same day: the rifle fires 2.19 s and is off about 2.6 s (the tags: 2.57), so ODST's enemies overheat by the tag's numbers, and its written 9 is about 8 pulls in a third game. Open: Halo 4 and Halo 1, for the heat and for the rate scale. Staged 2026-12-29 (boot `heat4`, Dawn): the level begins at its observation deck with one Elite that cannot walk away and no Grunts; on Legendary its Storm Rifle is held with 30 s bursts (by the tags 2.4 to 2.6 s of fire and 3 s off), on Heroic it fires 2 pulls a second in 6 s bursts under a table of 0.5 and 0.25 (12 shots a burst and 4.5 s between bursts if the table does nothing). The same boot says whether a firing row's four elements are one a difficulty. Seen the same day (Legendary and Heroic): five single shots a burst on both, so the game read the first or the second element both times and the four elements are NOT one a difficulty; under a rate scale of 0.5 the 1 pull stayed 1, so Halo 4's table does nothing to a written number either; the pause scale acts (4 s written: about 1 s under 0.25, about 4 s under 1). The heat was not answered (one round a second cannot overheat), so a second copy holds the held trigger in every element (boot `heat4b`, staged). Open: the heat in Halo 4 (staged) and Halo 1; the rate scale in Halo 1. Staged 2026-12-29 (boot `heat1`, The Silent Cartographer, not installed yet): two Elites alone on the beach, a blue one with a held Plasma Rifle (by the tags 2.7 s, then 2.2 s of fire, 2.6 s off) and a red one with a Needler at 1 pull a second in 6 s bursts (six needles a burst and 5 s between bursts if Halo 1's table does nothing; nine and 3 s if both scales act). Seen 2026-12-29 (boot `heat4b`): the held Storm Rifle fires 2.57 s and is off 2.90 s (the tags: 2.43 to 2.6 s and 3.0 s), so Halo 4's enemies overheat by the tag's numbers and a held trigger fires the weapon's own 10 rounds a second. Seen 2026-12-29 (boot `heat1`, The Silent Cartographer): the held Plasma Rifle fires 1.66 s and is off 2.21 s (the tick run: 2.2 s and 2.6 s, or 1.4 s at the ramp's top rate), so Halo 1's enemies overheat too, less exactly by the model than in the other five games; a written 1 pull fired up to 10 needles in 6 s, so Halo 1's Rate of Fire scale DOES multiply a written number (1.5 on Legendary); its pause scale acts (4 s written: 1.85 s). **Closed:** enemies overheat in all six games by the tags' numbers; the table's Rate of Fire scale is read in Halo 1 only (not in Halo 2, Reach or Halo 4; Halo 3 and ODST ship 1 everywhere); its Burst Separation scale is read in Halo 1, Reach and Halo 4, and probably in Halo 2.
15. **A firing row's elements (Halo 4, seen 2026-12-29):** a row of Reach and Halo 4 holds 1, 2 or 4 pattern elements, and they are not one a difficulty: on Heroic and on Legendary the game read the first or the second of four. What picks an element is open. A test writes every element alike; a card treats each element on its own and assumes no order.
16. **Halo 1's enemies reload (seen 2026-12-29):** the Needler Elite reloaded, and the reload did not stop the burst's clock. On a magazine weapon in Halo 1 a burst cannot fire more than is left in the magazine, and a reload inside it is lost fire (Needler: 20 rounds, 1.0 s).
A. **Assassins model flag, Halo 3 (seen twice):** a real cloak with the usual shimmer, on a biped (Combat Forms) and on the Infection Form creature; the creature route works. The character's own flag `has active camo` alone does nothing (Carrier Form).
B. **Assassins in Halo 2 (seen):** the order bit is the cloak, shimmer included, on Grunt, Brute and Jackal. The model flag alone draws nothing, and the crosshair still turns red. The two together, which is what the handler writes: the shimmer stays, the cloak outlasts an order change (the enraged Brute kept it) and a Jackal's shield is hidden too. So the flag neither hurts nor is noise, and by the user's rule it stays. The user, 2026-12-23: a squad without an initial order (153 on the 13 levels; it carries the flag alone, invisible without a cloak) gets an order with the bit if that does not interfere with its behaviour, and the Infection Forms are staged in the open. Both are staged (boot `camo2e`): a blank order with the bit beside no order, on Brutes and on Infection Forms. The earlier swarms were not found because two of them sat in the closets behind the side doors. Seen 2026-12-23 (boot `camo2e`): a blank order with the bit cloaks the Brutes and behaves like no order (both groups stood and shot), so order-less squads can be given one; but the order bit does NOT cloak the Infection Form, which stayed plainly visible. What the model flag does to an Infection Form in the open is staged (boot `camo2f`). Seen 2026-12-23 (boot `camo2f`): under the model flag the Infection Forms are completely invisible, with or without the order bit. The user: look for another route to a shimmer; if there is none, the card leaves Halo 2 only. From data no second switch reaches a creature; the one candidate is the look of the always-on flag itself, the globals' Hyper-Stealth settings (staged stronger, boot `camo2g`). Seen 2026-12-25 (boot `camo2g`): the stronger second look changed nothing; the Brutes under the flag alone and the Infection Forms stayed completely invisible, and the cloak of the right Brutes looked as usual. No route is left, so by the user's word `Assassins: Infection Form` leaves Halo 2, and only Halo 2. Test B is closed.

## Restoring

**No test copy is live.** The Silent Cartographer was restored after the boot `heat1` on 2026-12-29 at 16:27 and equals its baseline again. Dawn was restored after the boots `heat4` and `heat4b` at 13:32 and is the user's own build of the level again, as it was before the tests (not the baseline). Tayari Plaza was restored after the boot `heato` on 2026-12-29 at 12:02 and is the user's own build of the level again, as it was before the test (not the baseline; hashes in the log). Sierra 117 was restored after the boot `heat3` at 11:36, Gravemind after the boot `heat2` at 11:00 and Lone Wolf after the boot `table` at 10:27; those three equal their baselines. All twelve levels were checked by hash once more on 2026-12-29 at 16:30, and no install marker is left. Eleven are what they were before their tests: The Package, Lone Wolf, Quarantine Zone, Gravemind, The Covenant (its copy was never installed), Cortana, Sierra 117 and The Silent Cartographer equal their baselines; Halo 4's Requiem and Dawn and ODST's Tayari Plaza are the user's own builds, as they were. The twelfth, ONI: Sword Base, was last used by these tests on 2026-12-22 and equalled its baseline when checked on 2026-12-25; today it holds a map written at 13:42 that is neither the baseline nor one of this session's two copies of the level. A file `m20_incursion_test.map` of the same size and minute lies beside it, so it is another session's Incursion test copy; it was left alone. The baseline of the level is `E:\HaloBaselines\haloreach\maps\m20.map`.

`sprint_toolkit\u5_ingame_test.cmd restore` puts back every map that was live before its test (twelve levels since Sierra 117, Tayari Plaza, Dawn and The Silent Cartographer joined them on 2026-12-29) (saved under `E:\HaloBackups\u5_ingame_tests\live_before`); `... status` says which copies are live. The saved maps of ONI: Sword Base, The Package, Lone Wolf, Quarantine Zone, Cortana and Gravemind were identical to their baselines when they were saved (hashes in the log); Halo 4's Requiem was not (an older build of the user's), and goes back as it was.
