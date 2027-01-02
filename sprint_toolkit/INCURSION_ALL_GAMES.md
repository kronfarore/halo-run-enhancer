# Enemy replacement (Incursion cards + faction skulls) in every game: plan

Written 2026-12-11. **Plan only: nothing is built.** It carries Halo 1's finished
system to Halo 2, Halo 3, ODST, Reach and Halo 4.

Halo 1 is the reference: `VARIANT_RECIPE.md` (the recipe), `h1_species_swap.py` (the
patch-time pass), `h1_all_enemies.py` (residency). It was confirmed in game on
2026-10-07. Halo 1's faction skulls are built but were never singled out in a boot.

---

## 1. What Halo 1 settled (carried over unchanged unless a game forces it)

| rule | Halo 1 value | carried to the other games |
|---|---|---|
| Share per pick | 10% of the level's enemies, for the rest of the run | same |
| Counted on | the highest difficulty (squad Insane count) | the Legendary count, per game's field (§3.2) |
| Draw | seeded by scenario tag name + card name, so co-op machines agree; a unit is taken while it brings the total closer to the share | same |
| Unit converted | the whole ENCOUNTER (team lives there) | the whole SQUAD: from Halo 2 on, the team lives on the squad (§3.1) |
| Team | set on conversion, so the new species fights the level's enemies too | same, per game's team enum |
| Never converted | allies, bosses / story characters, vehicle and turret drivers, script-seated squads, set pieces | same, from `enemy_count` + a per-game `setpiece_names` |
| Rank | each actor is ranked 1-4 by its own variant and becomes the same tier of the card's species | same, with per-game ladders (§4) |
| Weapon | carried over when the target tier holds it, else a seeded draw | the replaced unit KEEPS its weapon and the new species is TAUGHT it, the Armed way (user, 2026-12-15; §3.5) |
| Ratio (headcount) | Flood infection 0.2, carrier 0.5, Flood combat 2/3 of an ordinary enemy; arriving Hunters 1.5 | same table, plus entries for the new species (§3.4) |
| Faction skulls | The Flood / Guardians of the Galaxy / The Great Journey / Insurrection: every enemy AND allied unit becomes the faction; several skulls SPLIT the units, balanced by actors, and fight each other | same; one new faction for Halo 4 (Prometheans) |
| Faction position | Covenant Grunt 1 / Jackal 2 / Elite 3 / Hunter 4; Flood infection 1 / carrier 2 / combat Human 3 / combat Elite 4 | per-game positions (§4) |
| Ally twin | Human Incursion (Friend modifiers): enemies become Marines on your side; Betrayal turns them | same in every game |
| Patch order | faction skulls -> Thunderstorm / Downpour -> Incursion -> Betrayal / Schism -> Assassins -> Armed -> plan ops (Spawn Count etc.) | same |
| Offers | an Incursion card puts its species on every level's offer list (`swapped_in_enemies`); a faction skull drops the other factions' cards (`vanished_enemies`) | same, made per game |
| Residency | every variant built into every level: slot anchors, palette appends, and the CHAIN (kit copies linked through Major Variant, one slot = unlimited) | per game (§3.6), the chain concept tested once per game |

---

## 2. What already exists for Halo 2 - Halo 4 (reuse, do not rebuild)

- **Squad readers, all six games:** `enemy_count.py` (`h2_squads`, `h3_squads`,
  `cell_squads` for ODST / Reach / Halo 4): counts per difficulty, enemy / ally sides
  from compiled `ai_allegiance`, bosses (`BOSS_WORDS`, `BOSS_SPECIES`), script-seated
  squads (`bound`), script refs (`h3_script_refs`, Halo 4 per hsdt).
- **The unit writer, Halo 2 - Halo 4:** Thunderstorm / Downpour (`halo_patch`):
  `_ts_units` lists every place a squad names a character (squad, starting location,
  fire-team, spawn point, cell Character Type) with its weapon fields, protecting
  vehicle seats and script-loaded squads; `_ts_unshare_cells` gives moved cells private
  arrays (the tools store shared arrays once); `_TsWeapons` draws a weapon from the
  species' loadout with a stable hash; `_TS_NO_RIDE` keeps non-riders out of Phantom
  seats. `enemies_to.py` already swaps whole levels with it. The Incursion pass is this
  writer with a different "who becomes what" (the ladders) and a team write.
- **Weapons on new species:** the Armed machinery confirmed in all four later games
  (`h2_enemy_weapons.py`; `h3_enemy_weapons.py` bound per game): teaching every weapon
  but melee, sorted Weapon Lists, pose donors and grips, shieldless Jackal clones (Reach
  / Halo 4 retreat threshold -1), spare-palette character clones.
- **Teams:** Betrayal and Schism already write squad teams in all six games
  (`_apply_betrayal`, `_apply_schism`, team enums `TEAM_NAMES` / `REACH_TEAMS`).
- **Residency tools:** Halo 2 palette appends to the scenario AND the master AI
  resource (`h2_port_test_map.py --armed all`) and `h2_rebuild_all.py`; Halo 3
  `h3_build_all.py`, `h3_map_audit.py`; ODST `odst_dz_enhancer.py` + `h3_loosetag.py`
  (its notes already name "KINDS takes biped / character" as the next pass); Halo 4
  `h4_dz_add.py` (`--kind`); Reach `reach_ek_build.py` / `rebuild_reach.cmd` (HREK
  build, install, residency fix, pool-cache warm, baseline publish; all ten rebuilt for
  v0.7.5) and `reach_pools.py` (pool bits, proven for weapons). `dz_enhancer` exists in
  every zone set of every Halo 3, ODST and Halo 4 level; in Reach only m20 has one.

---

## 3. Shared design for Halo 2 - Halo 4

### 3.1 The unit and its team
Halo 1 needed whole encounters because the team lives on the encounter. From Halo 2 on
the squad carries the team (H2 squad Team field; H3 / ODST / Reach / Halo 4 squad +0x24).
So **a squad converts as a whole** (every location / fire-team / spawn point / cell of
it), and gets the target faction's team when the faction differs.

- **ODST:** every sc150 squad reads team 0 (Default) and the team comes from the biped,
  but a WRITTEN squad team overrides it: ODST's Betrayal writes exactly that field
  (`_BETRAYAL`, squad +0x24) and was confirmed in game in all six games. Settled.
- **Halo 3 Elites** are on the Covenant team, which the player is allied with on most
  levels. A hostile Elite squad takes team Prophet (where the Brutes fight). The same
  care for any species whose own biped team is allied on that level.

### 3.2 Counting the share
On the highest difficulty, per game's field: H2 squad Insane count (+0x2E); H3
fire-team count where its Place On mask includes Legendary; ODST / Reach / Halo 4 cell
count where its difficulty mask includes Legendary, spawn points 1 each. The ODST / Reach
shared cell blocks count once per user squad (`enemy_count`'s `mult`).

### 3.3 Eligibility
As in Halo 1: every live unit of the squad is a plain enemy (no ally, boss, story
character, vehicle / turret seat), the squad is not script-seated, not a set piece, not
already converted. Set pieces need a per-game `setpiece_names`: Halo 2 / 3 / ODST / Reach
compiled trees via `enemy_count._tree` and `_is_call`, Halo 4 per hsdt. The word list
starts as Halo 1's (command lists, vehicle, attach, detach, teleport, animation,
set_team); the later games' own candidates (`cs_` command scripts, objective / task
calls) are sorted out per game against the compiled scripts, the way Halo 1's
`magic` / `ai_erase` exclusions were.

**Dropships:** Halo 1's Spirit let out only Grunts and Jackals, so seated squads stay
excluded. The Phantom test (recipe §8c "Next game") is folded into each game's first
boot (§6): seats filled with every species, see who leaves.

### 3.4 Ladders and ratios
Rank detection reuses Thunderstorm's rank words (`_TS_RANKS`: minor, major, ultra,
captain, general, zealot, ranger, spec_ops, stealth, commander, chieftain, heavy,
sniper, officer), extended per game. The headcount table grows:

| species | headcount | why |
|---|---|---|
| Flood infection | 0.2 | as Halo 1 |
| Flood carrier | 0.5 | as Halo 1 |
| Flood combat (all forms) | 2/3 | as Halo 1 |
| Flood pure forms (H3 / ODST) | 1 (tank 1.5 arriving, like Hunters) | proposal |
| Hunter (arriving) | 1.5 | as Halo 1 |
| Drone / Bugger (arriving) | 0.75 | proposal: they come in swarms |
| Crawler (Halo 4, arriving) | 0.75 | proposal: packs |
| Knight (Halo 4, arriving) | 1.25 | user, 2026-12-15: closer to an Elite than a Hunter |

Infection x5 / x10 and carriers x2 stay explicit count entries. Halo 3, ODST, Reach and
Halo 4 spawn past their starting locations (confirmed for Spawn Count); Halo 2 does not
reliably, so H2 multiplied counts copy locations (`enemy_count._copies`, as Spawn Count
does there).

### 3.5 Weapons (user, 2026-12-15: teach, as Armed does)
The replaced unit KEEPS its weapon, and the new species is taught to hold it with the
Armed machinery: `h2_enemy_weapons` for Halo 2, `h3_enemy_weapons.teach` (bound per
game) for Halo 3, ODST, Reach and Halo 4: Weapon List rows (sorted, binary-searched),
pose donors, grips, borrowed firing rows, shieldless Jackal clones with retreat
threshold -1 (Reach / Halo 4). The Incursion pass records which (species, weapon) pairs
it created; the Armed pass then teaches them even when no Armed card is active.

A seeded draw from the target species' loadout is only the fallback, where Armed
itself refuses:
- the Armed rule's exclusions: the two melee weapons (sword / hammer) except on the
  species that carry them natively; the Halo 4 hammer for Elites;
- species that carry no hand weapon: Hunters (their gun, -1), Flood infection forms and
  carriers, Halo 4 Crawlers and Watchers (not armable, scoping 2026-11-02);
- a unit that had no weapon (a converted Hunter or infection form).
A species absent from the level has no loadout there, so the fallback reads a
WHOLE-GAME index (Halo 1's `build_index` idea), built once from the baselines and
cached.

### 3.6 Residency per game
Halo 1's answer was a kit pass + full rebuild. The later games add zone sets: a tag is
usable only in zone sets that load it. Since `dz_enhancer` is switched on in every zone
set of every H3 / ODST / Halo 4 level (Reach: to be added per level, §4.4), **the
character goes into `dz_enhancer`**.

Two ways, decided per game by the census and one test boot:
1. **Direct:** every variant gets a character-palette entry and its index in
   `dz_enhancer` (Halo 2: scenario + master AI resource palette).
2. **The chain (Halo 1's link trick):** one anchor character per species in the palette
   / zone; the other variants are kit copies, each naming the next as its **Major
   Character** (H2 / H3 / ODST / Reach / Halo 4 all have the field; ODST +0x44). Before a
   copy spawns, the pass sets its Major Character to the real major (Halo 1's
   `chain_major`). Needed only where the palette has a cap that direct entries break.

Patch time then only RE-INDEXES squads: no palette growth, which from Halo 3 on would
need block relocation into zero runs (`_h3_reserve`, Halo 4's 4 KB rule).

**The real limit to measure is memory per zone set**, not tag space: putting every
species in every zone set raises each set's resource total. Halo 4 zone sets carry a
precomputed memory figure. The census measures it before any kit edit.

### 3.7 Code shape
- New `species_swap.py` (tool root) for Halo 2 - Halo 4: `apply(m, game, cards)` and
  `apply_factions(m, game, factions)`, the same signatures and patch-log rows as
  `h1_species_swap`. Built on `_ts_units` / `_ts_unshare_cells` / `_TsWeapons`, the
  `enemy_count` readers, and per-game tables (`LADDERS[game]`, `TEAMS[game]`,
  `POSITIONS[game]`).
- Shared pieces move out of `h1_species_swap` into it (headcount table, seeded draw,
  share rule), and Halo 1 imports them. Halo 1's pass otherwise stays as it is: it is
  confirmed.
- `species_swap_check.py`: `eligible`, `dry`, `e2e` per game, as `h1_species_swap_check.py`.
- `halo_patch.apply_run`: the existing Halo 1 hooks dispatch by game.
- `halo_enhancer.py`: `swapped_in_enemies`, `vanished_enemies` and `FACTION_TYPES`
  become per game; the plan op `species_swap` stays.
- `halo.json`: the cards' `game` lists and per-game `tag`; new cards for the new species;
  faction skulls per game. `validate_halo_json.py` passes.

---

## 4. Per game

Ladders below are DRAFTS from the kit rosters (`<kit>\tags\objects\characters`). The
census (§5, phase 0) confirms which variants the shipped levels really use; the user
signs off the ladders before the cards are written.

### 4.1 Halo 2
- **Species:** Grunt (minor, major, ultra, spec-ops, heavy, heretic), Jackal (minor,
  major, sniper), Elite (minor, major, ranger, spec-ops, spec-ops commander, stealth,
  stealth major, ultra, honor guard, zealot, councilor; Heretic), Hunter, Brute (minor,
  major, captain, honor guard), Drone, Sentinel (aggressor, major, eliminator, halo1,
  enforcer), Flood infection / carrier / combat Human / combat Elite (+ shielded); unused
  `flood_juggernaut` exists in the kit.
- **Draft ladders:** Grunt minor | major | spec-ops / heavy | ultra. Jackal minor | major
  | sniper | sniper. Elite minor | major | spec-ops / ranger / stealth | ultra / zealot /
  spec-ops commander / stealth major. Brute minor | major | honor guard | captain.
  Drone minor | minor | major? (census) | major. Sentinel aggressor | major | eliminator |
  enforcer. Flood as Halo 1. Human: marine | marine sgt | ODST | ODST (H2's
  `marine_odst`).
- **Factions:** Covenant (Grunt 1, Jackal / Drone 2, Elite / Brute 3, Hunter 4), Flood,
  Sentinel, Human; Heretics are Elites/Grunts on the Heretic team (they count as
  Covenant species, team kept).
- **Residency:** whole cache, no zone sets (`_ts_resident_gate`: Halo 2 loads the whole
  palette). Kit pass: character palette entries in each level's scenario AND master AI
  resource (`tool` stomps the scenario's with the resource's), rebuild all 13
  (`h2_rebuild_all.py`). Palette cap to measure (the weapon palette is 256). Watch map
  size and the out-of-commit-memory crash (`halo2.dll+c8697`).
- **Team:** squad Team; Covenant, Flood, Sentinel, Human, Heretic, Prophet per
  `TEAM_NAMES`. Arbiter levels ally the Covenant: a converted Covenant squad there stays
  allied unless Schism, as Sentinels did on c10 / c20.
- **Risk:** count past locations unproven (copy locations instead).

### 4.2 Halo 3
- **Species:** Grunt (minor, major, ultra, heavy), Jackal (minor, major, sniper), Brute
  (minor, major, ultra, captain + majors, bodyguard, jumppack, stalker, chieftain), Drone
  (minor, major), Hunter, Elite (minor, major, spec-ops, commander: allied by default),
  Flood infection / carrier / combat Human / Elite / Brute, pure forms (stalker, ranged,
  tank), Sentinel aggressor (+ major, captain).
- **Draft ladders:** Grunt minor | major | heavy | ultra. Brute minor | major / jumppack
  | captain / stalker | chieftain (weapon) / captain ultra. Drone minor | minor | major |
  major. Elite minor | major | spec-ops | commander. Flood Combat Human | Elite / Brute |
  heavy Human | heavy Elite / Brute. **Flood Pure** (new card): stalker | ranged | tank |
  tank. Sentinel aggressor | major | captain | captain. Human: marine | sgt | ODST | ODST
  sgt.
- **Factions:** Covenant (Grunt 1, Jackal / Drone 2, Brute / Elite 3, Hunter 4), Flood
  (infection 1, carrier 2, combat 3, pure 4), Sentinel, Human.
- **Residency:** `dz_enhancer` (all nine, every zone set, audited) + `h3_build_all.py`.
  Extend the dz script to characters (bipeds come with their characters; check the
  closure lands in the zone pool, as the weapon proof did).
- **Team:** squad team (fire-teams have none). Elites hostile = team Prophet.
- **Risk:** zone-set memory with Flood + Covenant + Sentinels everywhere; 020 had a
  `dz_enhancer` that no zone set loaded (fixed; the audit catches it).

### 4.3 ODST
- **Species shipped in the campaign:** Grunt (+ spec-ops), Jackal (+ sniper far), Brute
  (+ jumppack major / ultra, tracker, pilot), Drone (minor, major, captain, captain major,
  ultra), Hunter (+ classic, shielded), Engineer.
- **In the ODST kit but never fielded:** the whole Halo 3 Flood (incl. `flood_combat_odst`,
  `floodcombat_brute_heavy` / `_stealth`, `floodcombat_civilian`), Elites, Sentinels.
  **DECIDED (user, 2026-12-15): ODST gets them** -- Flood Infection / Flood Combat /
  Flood Pure / Elite / Sentinel Incursion, and The Flood / Guardians of the Galaxy
  skulls -- and time is spent making them work where they do not at first. ODST is the
  first game where these species are not on any shipped level, so its test boot A asks
  more than the others':
  - do they spawn at all (the characters, bipeds, animation graphs, effects and sounds
    build from the ODST kit; Halo 3 tags that ODST never compiled can fail at build);
  - do they ACT: Flood combat forms reanimating, infection forms leaping, carriers
    popping, pure forms transforming, Sentinels flying on ODST levels with few air
    volumes, Elites using ODST cover;
  - which team they take: ODST's Covenant team holds the Brutes (hostile), so hostile
    Elites need no special team; Flood and Sentinels need their own (the §3.1 ODST trap
    applies);
  - firing rows for their weapons in ODST's `ai\generic` (Armed borrowed missing rows
    from siblings in ODST; the same rule).
  Fixes found there are ODST-only and recorded in this file.
- **Draft ladders:** as Halo 3, Drone minor | major | captain | ultra, Hunter hunter |
  hunter | shielded | shielded; Flood and Elite as Halo 3 (Flood Combat adds the ODST
  form `flood_combat_odst` beside the Human one); Sentinel aggressor | major | captain |
  captain.
- **Factions:** Covenant (Grunt 1, Jackal / Drone 2, Brute / Elite 3, Hunter 4), Flood,
  Sentinel, Human.
- **Residency:** the census (§4b) found the Flood, Elites and the Sentinel aggressor
  already resident everywhere on 8 of 9 levels (MCC's `dz_mp_globals`). Kit work is left
  only for sc150 (`odst_dz_enhancer.py` extended to the character kind) and, if wanted,
  the Sentinel captain.
  Firefight shares the maps: `sq_sur_*` squads are never converted.
- **Team:** see the ODST trap in §3.1. Engineers: hostile `engineer_slaveform` only;
  `engineer_freeform` (Data Hive's friendly one) is a boss word already.

### 4.4 Reach
- **Species:** Grunt (minor, major, heavy, spec-ops, ultra), Jackal (minor, major,
  sniper), Skirmisher (minor, major, commando, champion, murmillone), Elite (minor,
  officer, spec-ops, ultra, general, jetpack), Brute (minor, captain, chieftain armor /
  weapon), Drone (minor, major, captain, captain major, ultra), Hunter, Engineer. No Flood,
  no Sentinels in Reach.
- **Draft ladders:** Grunt minor | major | heavy / spec-ops | ultra. Jackal minor | major
  | sniper | sniper. Skirmisher minor | major | commando | champion. Elite minor | officer
  / jetpack | spec-ops / ultra | general. Brute minor | captain | captain | chieftain.
  Human: trooper | trooper sgt | ODST | ODST jetpack.
- **Factions:** Covenant (Grunt 1, Jackal / Skirmisher / Drone 2, Elite / Brute 3, Hunter
  4), Human. A second hostile side for infighting needs a team the level does not use
  (Brute 4 or Spare 6 in `REACH_TEAMS`).
- **Residency: the same kit route as the other games** (corrected 2026-12-15: the first
  version of this plan said Reach had no campaign rebuild pipeline; it does --
  `reach_ek_build.py` / `rebuild_reach.cmd` rebuilt all ten for v0.7.5). Every species
  goes into every level:
  1. kit pass in the HREK: the characters into each level's character palette and a
     `dz_enhancer` designer zone ticked in every zone set (only m20 has one so far; the
     user adds the zone and the ticks, as for ODST, and a script fills it);
  2. `rebuild_reach.cmd` (build, install, residency fix, pool-cache warm, baseline);
  3. `reach_pools.py --audit` per zone set for every character and biped. Where a
     designer zone is not enough, the residency fix copies pool bits from a donor
     (proven for weapons on m10).
- **Shieldless Jackals** already solved (threshold -1); Moas are allies (ambient_life).

### 4.5 Halo 4
- **Species:** Grunt (minor, imperial, space, ultra), Jackal (minor, major, ranger,
  ranger shield, sniper), Elite (minor, officer, ranger, zealot, general, spec-ops
  stimuli), Hunter, Knight (minor, ranger, commander, battlewagon), Crawler
  (`storm_pawn`: minor, prime, sniper), Watcher (`storm_bishop`). Sentinel stays PARKED
  (static in every test, 2026-09-15).
- **Draft ladders:** Grunt minor | imperial | ultra | ultra. Jackal minor | major |
  ranger / sniper | ranger shield. Elite minor | officer | ranger / zealot | general.
  Knight minor | ranger | commander | battlewagon. Crawler minor | prime | sniper | prime.
  Watcher on every tier. Human: marine | marine | spartan (Infinity levels) | spartan.
- **Factions:** Covenant (Grunt 1, Jackal 2, Elite 3, Hunter 4), Prometheans (Crawler 1,
  Watcher 2, Knight 3, Knight commander / battlewagon 4), Human. Promethean squads team
  Forerunner 8, Covenant 3. The Promethean faction skull is **Prometheus** (user,
  2026-12-15; key `faction_promethean`).
- **Residency:** `h4_dz_add.py --kind character` (palette entry in the LAST scenario of
  the depth-first walk, as the measured rule says), rebuild all eight (13-23 min each).
  Forerunner had `dz_enhancer` in only 4 of 24 sets once: re-check.
- **Risks:** Watchers fly (air-volume nav) and Crawlers climb walls: on Covenant
  levels' areas they may hold still like the Sentinels did. That is the first Halo 4
  boot's question.

---

## 4b. Phase 0 results (census, 2026-12-15)

`species_census.py --all`, read-only, from the patcher baselines. Reports:
`reports/species_census_<game>.md` (species x level matrix, every palette entry with team,
actors fielded, residency, designer zones, Major Character) and `.json`.

**Halo 2.** Whole cache, palettes 6-28 entries (no cap pressure seen; the editor's cap
is still to read). Maps 503-816 MB. Absent per level: Brutes on 01b-05b and 06b; Flood
on 01b-05b, 07a, 08a, 08b; Sentinels everywhere but 04a/04b/06a/06b; Hunters on 8 levels;
Drones on 5. Never fielded: `flood_juggernaut` (in 07b's palette), `crewman`,
`marine_massive`. `bugger` has no major (Drone ladder = one variant).
`marine_odst` is in the kit but no level fields it.

**Halo 3.** Palettes 10-33. Every species is resident only in PART of each level's zone
sets (e.g. 010 Jackals 10/13, 040 Hunters 3/18, 050 Flood 4-8/9): the
`dz_enhancer` route is needed. Elites sit in 7 caches but in no palette there (allied
Arbiter levels). Pure forms: ranged / stalker / tank fielded on the Flood levels; the
`flood_pureform` base never fielded. Sentinel captain exists (070/100/120). The designer
zones' Characters lists are empty in Halo 3 (import leftovers), so the census reads
residency from the pool bits only.

**ODST: the Flood, Elites and Sentinels are ALREADY RESIDENT.** On 8 of 9 levels (all but
sc150, Kikowani Station) the palette carries every
Flood form (infection, carrier, combat Human / ODST / Brute / Brute heavy / Brute stealth /
Elite / Elite shielded / civilian, pure base / ranged / stalker / tank), four Elites and
the Sentinel aggressor, resident in EVERY zone set through MCC's own `dz_mp_globals`
designer zone (the Firefight additions). No level fields them. So:
- ODST needs no residency work for these species except on **sc150** (19 palette
  entries, no `dz_mp_globals` content); the Sentinel aggressor CAPTAIN is not in any
  ODST cache (Sentinel tiers 3/4 = the major, or a kit add);
- ODST is the cheapest place to test Flood / Elite / Sentinel BEHAVIOUR: a patch-time
  test map, no rebuild. Their teams are already set in the data: Elites Covenant
  (hostile in ODST: the player allies only Human), Flood team Flood (infection forms
  none), Sentinel team Sentinel.
- The Covenant species are resident in every zone set too (Hunters, Drones partly
  fielded, `hunter_shielded` palette-only).

**Reach.** Palettes 22-40. No Flood, no Sentinels anywhere. Brutes only on m50, m52,
m70 (+ palette on m60, m70_bonus); Drones on m35, m52, m70; Hunters on 6. Partial
residency on every level; `dz_enhancer` only on m20. Skirmishers live under `jackal`
(champion never fielded).

**Halo 4.** Palettes 10-26, maps 1.0-1.5 GB. Prometheans (Knight, Crawler `pawn`,
Watcher `bishop`) absent from m020, m10_crash, m80_delta; Covenant absent from
m90_sacrifice; Hunters on 5. Partial residency everywhere; `dz_enhancer` on all eight.

**Not measured:** memory per zone set. Halo 3 / ODST pool BYTES are not readable
reliably; the first kit test build of each game measures it (does the build pass, does
the level load).

**Ladder corrections from the census:** Halo 2 Drone = `bugger` on every tier; Halo 3
Drone `bugger` | `bugger` | major | major; ODST Sentinel tops out at the major unless the
captain is added in the kit; Halo 4 Crawler `pawn` | `pawn_prime` | `pawn_sniper` |
`pawn_prime`.

---

## 5. Phases

**Phase 0 - census, all five games (read-only, one session).** One script,
`sprint_toolkit/species_census.py --game G`, on the E: baselines. Per level: species and
variants fielded (roots vs majors, promotions via cell Major Upgrade / H2 squad
upgrade), character palette size and any cap, the team enum in use and who is allied,
per-zone-set resource totals (H3 / ODST / Halo 4) and what all species would add, Reach
cache contents per level. Output `reports/species_census_<game>.md`. Settles the draft
ladders, direct vs chain, and Reach's stage-2 need.

**Phase 1 - shared module (one session, offline).** `species_swap.py`,
`species_swap_check.py`, the shared tables moved out of `h1_species_swap`, Halo 1 still
passing its own checks (`h1_species_swap_check.py` e2e lines in the recipe).

**ODST behaviour test (user, 2026-12-15: before Phase 1).** `odst_incursion_test.py` /
`.cmd` build Kizingo Boulevard (sc120) from the baseline: the 24 hostile on-foot squads
nearest the start dealt in turn to Flood combat / Elites / Flood pure / Sentinels / Flood
infection + carriers, every sixth squad left native; squad teams Flood 4,
Covenant 3, Sentinel 5; each test squad's cell block copied private first (sc120's
cells are shared with Firefight squads); god shield, Carbine cheat, run x2. DEPLOYED
2026-12-15, live kept as `sc120.map.pre_incursion`.

**BOOT 1 RESULT (user, 2026-12-16):**
- WORK on an ODST level: Elites; Flood pure tank and stalker; pure RANGED, which
  TRANSFORMED into tanks (the morph system runs in ODST); infection forms; carriers;
  Flood combat Elites with weapons (one shielded). Nobody seen reviving a corpse.
- INFIGHTING works with squad teams: Flood vs Brutes, Brutes vs Elites, Sentinels vs
  Brutes (Elites vs Flood assumed).
- SENTINELS fire but seem STATIC. Measured at the desk (2026-12-16): the same cause as
  Halo 4's static Sentinels. The Sentinel body is a flyer, and ODST airborne firing
  positions are ordinary positions with the ground-point bit (0x40) CLEAR, lifted ~13 wu,
  in an area with flag 0x1 (no nav volumes as in Halo 4). Kizingo Boulevard has them only
  in `zn_040/airborne_areas_38` (84) and Firefight's `zn_survival`; the start zone
  `zn_030` has 2. So a Sentinel dropped into a ground squad's task areas has nowhere to
  fly. Applies to every flyer brought in by a card (Sentinels, Drones; Halo 4 Watchers)
  in every game -- see "Flyers" below.
- TEST FLAW: Elite majors were handed the Covenant Carbine, which the cheat makes a
  one-shot weapon (carbine_slug x1000), and ODST Brutes carry Carbines too: some enemies
  one-shot each other. The next ODST test moves the cheat to a weapon no enemy carries.
- Not met (may have spawned): Flood combat Human / ODST / Brute forms, the stealth Brute,
  the sword Elite.

**AIRBORNE POSITIONS MEASURED (2026-12-16, sc120 / l300 / Halo 3 100, 120):** the real marker
of a flyer's firing position is NO PATHFINDING SECTOR -- +0x18 (BSP) and +0x1A (sector) both
-1 -- not the 0x40 bit (Halo 3 ground positions do not carry 0x40 at all). ODST's own
airborne positions carry flags 0x100; Halo 3's 0x0. Areas MIX both kinds natively (sc120 16,
l300 55, Halo 3 100 79 mixed areas) and need no area flag. Height: Coastal Highway's sit a
median 4.5 wu above the ground positions within 5 wu; Halo 3's are near ground height. The
squad -> areas link: squad Initial Objective (+0x2A) -> AI Objectives (0x718, 0x24) -> Roles
(+0x18, 0xE8) -> area list (+0xD0, 0x10 each: zone +0x4, area +0x6; +0x2 is a type 0 / 2 / 3, all count). Zones
0x3C4 (0x3C): Firing Positions +0x24 (0x28), Areas +0x30 (0xA8; start / count +0x38 / +0x3A).
Revival data is present: ODST Brute / Marine / Elite / ODST / police bipeds name a Flood
combat form as Reanimation Character (bipd +0x464).

**ODST TEST v2 DEPLOYED 2026-12-16** (same tool, `GROUPS`; v1 kept as `GROUPS_V1`): the
Sentinel squads' objective areas get every second ground position turned airborne (+3 wu,
flags 0x100, BSP / sector -1: 58 new, zn_030_lower 0 -> 28); the boot-1 unmet Flood combat
forms (Human, ODST + SMG, Brute unarmed / Spiker / heavy / stealth, civilian) and the sword
Elite; infection squads dealt right after a native squad (corpses to reanimate); no Carbine
on anyone, the cheat moved to the Magnum (no squad carries it; lower bound = upper, x1000).
Questions: do the Sentinels FLY between positions now; do the unmet forms act; does an
infection form reanimate a corpse.

**BOOT 2 RESULT (user, 2026-12-16):** Flood combat Brutes and Humans (ODST vs Human form
not told apart), Elites with Energy Swords, and INFECTION FORMS REVIVING a Brute and an Elite
-- all confirmed on an ODST level. The Sentinels were seen at the start but could not be
judged: the level's own enemies near the start destroy the test species. And v2 had lifted
only 58 positions in 8 areas: its area filter skipped role entries of type 2 / 3 (sc120
objective 4 uses type 2 only). Fixed: every entry counts.

**ODST TEST v3 DEPLOYED 2026-12-16 (SENTINELS ONLY):** `odst_incursion_test.py sc120 v3` --
the 12 hostile on-foot squads nearest the start all become Sentinel aggressors (32 on
Normal), nothing else changes; their three objectives' 109 areas get every second ground
position airborne (591 lifted: zn_030_lower 384 / 1098, zn_030_upper 209 / 528). One
question: do they FLY between positions.

**BOOT 3 RESULT (user, 2026-12-17):** "more indicative, not enough" -- the Sentinels settle
near the ground and rarely lift off again; they do not fire at longer ranges and are not
aggressive enough. MEASURED the same day:
- Ground and airborne positions are NOT exclusive for a Sentinel: Halo 3's own Sentinel
  objectives mix both (070 `for_sd_sentinels`: 4 airborne vs 80 ground; 120 trench 464 vs
  386), and Halo 3's airborne points sit near ground height. ODST's Sentinel character is
  Halo 3's BYTE FOR BYTE (every listed difference is plugin naming): low hovering is
  Bungie's behaviour, made worse here by v3 leaving half the positions on the ground.
- RANGE: `ai\generic`'s Weapons Properties row for `sentinel_gun` (both games) caps
  Maximum Firing Range at 8 wu, Minimum 2, combat ranges 4-8 (Carbine 23, Plasma Rifle 14).
  The beam projectile itself reaches 120 wu. Vision is generic's 30 wu (no own Perception).
  That is the "no long-range fire" and much of the passivity.

**ODST TEST v4 DEPLOYED 2026-12-17:** `odst_incursion_test.py sc120 v4` = v3 (12 nearest
squads -> 32 Sentinels) with EVERY position of their 109 areas airborne, lifted 4.5 wu
(Coastal Highway's median; 1,127 positions), and the sentinel_gun row raised: max firing
8 -> 20, min 2 -> 1, normal combat 4-8 -> 6-14, timid 8-16, aggressive 4-12. Questions: do
they stay up and move; do they engage from further out.

**BOOT 4 RESULT (user, 2026-12-17): "a lot better" -- all-airborne areas + the raised
sentinel_gun range are fine for implementation.** That is the flyer route for ODST (and,
by the same data, Halo 3): converted flyer squads get airborne positions in their areas and
the Sentinel gun row gets range 20 / combat 6-14.

**ODST TEST v5 DEPLOYED 2026-12-17 -- the opposite question (user): what do GROUND units do
with airborne positions?** `odst_incursion_test.py sc120 v5`: no species changed. Objective 0
(the nearest fights: Jackals, Brute Captains + Grunts, 16-27 wu) ALL airborne (496); objective
4 (Jackal snipers, Brute + Grunt squads, Shades, 22-46 wu) HALF airborne (207 airborne, 189
ground kept); objective 2 (38-48 wu) untouched as control; the Marines' objective 1 shares 3
areas with objective 0. Answers: all-air fine for ground units -> converting is enough;
half fine, all-air broken -> keep ground positions (copy, or lift only part); both broken ->
flyers need areas of their own (copy positions into new areas).

**BOOT 5 RESULT (user, 2026-12-17):** group A (ALL-airborne areas) -- the ground squads do not
move, the mirror image of the static Sentinels; groups B (HALF airborne) and C (untouched)
behave normally. So ground units need ground positions, flyers need airborne ones.

**The aerial-only switch (measured 2026-12-17):** ODST's char Movement Flags bit 15 "Only Use
Aerial Firing Positions" is REAL in ODST -- the Engineer carries it (0x8200 = bit 15 + bit 9
Has Flying Mode). Halo 3's plugin lists no bit 15 and no Halo 3 character sets one (Drones
0x248, Monitor 0x2000). The Sentinel's flags are 0x2000 (Keep Moving) in both games.

**ODST TEST v6 DEPLOYED 2026-12-17:** `odst_incursion_test.py sc120 v6` -- the 10 nearest squads
alternate Sentinels (5 squads, 12 on Normal) / native (5, untouched), their objectives' areas
(0 and 4) get every SECOND position airborne (+4.5 wu; 468), the Sentinel character gets bit
15 only (0x2000 -> 0xA000), and v4's sentinel_gun range. Question: in SHARED half areas, do the
Sentinels stay up (only airborne positions) while the Grunts / Jackals / Brutes there move
normally? Yes -> ODST design = half-lift the converted flyer squads' areas + bit 15 (no block
growth). Halo 3 has no such bit -> its flyers need areas of their own (copied positions in
new areas) or the half-lift risk (v3: they settled on the ground half).

**BOOT 6 RESULT (user, 2026-12-17): "useable"** -- Sentinels and ground squads share
half-airborne areas, each using its own half. **ODST FLYER DESIGN (settled):** a squad
converted to a flyer (Sentinel; Drones by the same rule) -> every second ground position of
its objective's areas becomes airborne (BSP / sector -1, flags 0x100), lifted LOWER than
the test's 4.5 wu (user: "a bit lower" -> 3.0 wu, v3's height); the flyer character gets
Movement Flags bit 15 Only Use Aerial Firing Positions; ai\generic's sentinel_gun row range
20 / combat 6-14. No block growth.

**DUPLICATING instead of converting -- the price (measured 2026-12-17, all ODST + Halo 3
baselines):** an area's positions are one continuous run (start + count) in its zone's
Firing Positions block, and the area start / count are the ONLY references to them (both
plugins). Copies must sit inside each area's run, so the zone's whole block is rewritten:
- AT PATCH TIME it must move into one free zero run. Doubled, the largest zone block is
  71-160 KB (ODST: sc100 71, sc140 91, sc120 109, sc150 126, l200 134, h100 137, sc110 146,
  sc130 148, l300 160; Halo 3: 110 47, 100 75, 020 / 120 78, 030 80, 040 85, 010 105, 050
  124, 070 133). The largest free run per map is 25-62 KB (Halo 3 010 only 25). It FITS NO
  ODST LEVEL and only Halo 3 110 -- and the same slack feeds the cell unsharing, Spawn Count
  growth and the scope grafts. Duplicating only the converted squads' areas (sc120
  objective 0: +496 -> 62 KB vs 53 KB free) still does not fit; a quarter would, barely.
- IN THE EDITING KIT it has no space limit: a script adds the airborne copies to every area
  of each kit scenario (h3_loosetag grows blocks), then the levels are rebuilt (ODST nine,
  Halo 3 nine; tool on the zone's own data). Patch time then only sets bit 15 on the flyer.
  Price: one script, an 18-level rebuild cycle, a test boot (does tool keep sector -1 on the
  copies, or recompute them?), scenario tags ~+0.3-0.6 MB. Benefit: ground units keep 100%
  of their positions (half was "pretty normal" in boot 5) and Halo 3 -- which has NO bit 15
  -- would still need its own answer (its Sentinels settle on ground positions in mixed
  areas, v3).

### KIT DUPLICATION PLAN (user, 2026-12-17: "plan the kit duplication; test on one map first
how much bigger they get")

Goal: every ODST level carries an AIRBORNE COPY beside its ground firing positions, built in
the Editing Kit, so ground squads keep 100% of their positions and flyers find airborne ones
everywhere. Patch time then only sets the flyer's Movement Flags bit 15 + the sentinel_gun
range (no lifting, no block growth at patch time). The half-lift stays the fallback.

**What the kit tag holds (measured on sc120.scenario with h3_loosetag, 2026-12-17):**
- `zones` > `firing positions` (40 bytes: position, reference frame, structure bsp, flags,
  posture flags, area, cluster index, bsp index, sector index, normal, facing) and `areas`
  (168 bytes; `runtime starting index` / `runtime count` are STORED in the tag: sc120
  airborne_areas_38 = 489 / 84). The kit stores the airborne marker itself: ODST's own
  airborne positions sit in the tag with flags 0x100, bsp index -1, sector index -1.
- **Editor caps: 2048 firing positions per zone, 128 areas per zone** (block max counts).
  Copies under the cap, ODST (Firefight `zn_survival` zones left out): sc100 100%, sc140
  100%, sc110 98%, sc130 89%, l200 86%, l300 86% (zones_13 is full at 2048: 0%), sc120 79%
  (zn_030_lower 86%, zn_040 49%), h100 71% (11 zones capped, zn_030_bottom 16%), sc150 60%.
  A capped zone copies an EVEN fraction of every area (every k-th position), so each area
  still gets some airborne positions.
- The plugin knows no other reference to a firing position than the area's start / count.

**The script: `sprint_toolkit/odst_fpos_airborne.py LEVEL [--write]`** (dry run by default,
like odst_dz_enhancer.py):
1. Refuse while sapien / guerilla / tool / foundation run; back up the scenario to
   E:\HaloBackups\odst_fpos_airborne\<stamp>. No ODST port session uses the kit today and
   `kit_lock.KITS` has no 'odst' entry -- add one if that changes.
2. Per zone (skip `*survival*`): for every area, the copies of its GROUND positions (sector
   >= 0): z + 3.0 wu (user: lower than the test's 4.5), flags 0x100, bsp index -1, sector
   index -1; reference frame, structure bsp, posture, cluster, normal, facing and area kept.
   Positions already airborne are not copied. Under the 2048 cap: all, else every k-th.
3. REBUILD the zone's block grouped by area (each area: its originals, then its copies) and
   rewrite every area's runtime start / count -- correct whether tool recomputes them or not.
   Positions with no area keep their place at the end.
4. Report per zone: before / after / capped fraction; tag size before / after.
5. Idempotent: a rerun finds the copies (airborne twins at +3.0 of a ground position) and
   adds none.

**D0 -- pilot on ONE level (sc120, Kizingo Boulevard: every test so far ran there).**
- Restore the live sc120 first (the v6 test is still on it).
- Script `--write`, build sc120 with the ODST kit (h3_build_map.py, odst), DO NOT ship.
- MEASURE offline (the user's question): scenario tag size, built map size, zone block
  sizes, free zero runs (slack for the other patch-time features) -- before / after; and in
  the BUILT map: did tool keep sector / bsp -1 on the copies and the area start / count we
  wrote? If tool snapped the copies onto the navmesh (sector >= 0), the route needs another
  marker -- stop and report.
- Test map from the BUILT pilot (odst_incursion_test.py gains `--source`): v6's layout with
  NO lifting -- Sentinels (bit 15, range 20) and native squads sharing the same areas.
  One boot: do the Sentinels fly AND the ground squads move normally with all their
  positions?
- Nothing shipped until the user decides on D1.

**D0 PILOT RESULT (sc120, 2026-12-17):** `odst_fpos_airborne.py sc120 --write` added 3,075
copies (79%; zn_030_lower 950 and zn_040 650 capped, zn_030_upper 528 and zn_100 947 all), tool
built it in 513 s. SIZES:
- kit scenario tag 15,325,875 -> 15,448,875 bytes (+123,000 = 3,075 x 40, +0.8%);
- built map 497,553,408 -> 497,684,480 (+128 KB, +0.03%);
- zone firing-position blocks: zn_030_lower 42 -> 80 KB, zn_030_upper 20 -> 41, zn_040 54 -> 80,
  zn_100 36 -> 73 (zn_survival 31, untouched);
- free zero runs for patch-time features: largest 53 -> 51 KB, total >= 8 KB 179 -> 186 KB --
  the slack is NOT eaten (tool lays the grown blocks out itself).
- Area runs: tool kept our grouping and start / count (0 bad runs in every zone).

**TOOL RE-ANALYSES FIRING POSITIONS AT BUILD TIME.** In the built map ~97% of the copies had a
sector again: tool recomputes the cover flags (bits 0-2; bit 6 "ground point" stays clear on
the copies), the cluster, and projects the position down to the sector below -- at 3.0 wu
nearly always the original's own sector (881 / 950 in zn_030_lower). Only 62 copies (over
gaps) stayed airborne. ODST's own airborne points survive because they sit far higher. So a
copy in the KIT is not enough: **after the build, `odst_fpos_airborne.py --fix-built MAP OUT`
makes them airborne again in the cache map** (in each area run, a position exactly 3.0 above a
ground point of the same run, itself without bit 6 -> bsp / sector -1, flags 0x100: the bytes
v3-v6 wrote, no block growth). On the pilot: 2,991 fixed + 62 already = 3,053; 20 stay ground
(tool cleared bit 6 on their originals). `odst_prepare_baselines.prepare` now runs this fix
on every ODST level it prepares (a no-op without copies), so a shipped baseline can never
carry hovering ground copies. `--built MAP` reports positions / copies / runs / slack.

**D0 TEST MAP DEPLOYED 2026-12-17:** `odst_incursion_test.py sc120 d0 --source
<prepared + fixed pilot>` -- v6's squads (5 Sentinel squads, 5 native, the 10 nearest),
NOTHING lifted: objective 0 holds 430 airborne copies, objective 4 389, beside all their
ground positions; Sentinel bit 15 + range 20. Question: do the Sentinels fly AND the native
ground squads move normally? Pilot files: E:\HaloBackups\odst_fpos_airborne\pilot_after
(scenario, kit build, prepared + fixed map); the kit itself is BACK to its pre-pilot state
(scenario + kit build restored), so no ODST rebuild or ship picks the pilot up by accident.

**D0 BOOT RESULT (user, 2026-12-17): "a good result, and the space barely grows"** -- Sentinels
and native ground squads share areas holding both ground positions and their airborne copies;
the kit duplication route (script + build + `--fix-built`) is CONFIRMED for ODST. Live sc120
restored the same day. Next: D1, on the user's go.

**D1 -- all nine levels** (sc120 again -- the kit was put back -- plus h100, sc100, sc110, sc130,
sc140, sc150, l200, l300; `--fix-built` runs inside odst_prepare_baselines): script,
build, offline check per level, ship as baselines (E:, F:, live) the way v0.7.5's rebuild
did, h3_map_audit-style checks (dz_enhancer, markers) unchanged. sc150 also needs the
Flood / Elite / Sentinel characters (no dz_mp_globals there) -- odst_dz_enhancer.py's
character kind -- in the same rebuild.

**D1 RESULT (2026-12-17): all nine built, checked and shipped as baselines** (E: + F:; old
baselines in E:\HaloBackups\odst_baselines_before_20261217_145911; live maps untouched --
the next enhancer patch writes them).
- Kit writes: sc150 characters (backup E:\HaloBackups\odst_dz_enhancer\20261217_135054,
  palette 19 -> 63, `--targets-only` so the Scarab stays out of dz_enhancer); airborne
  copies (backup E:\HaloBackups\odst_fpos_airborne\20261217_135102): h100 15,623 (71 %),
  sc100 1,539 (100 %), sc110 2,959 (99 %), sc120 3,075 (79 %), sc130 2,455 (89 %), sc140
  2,274 (100 %), sc150 3,041 (61 %), l200 6,237 (87 %), l300 10,104 (100 %) = 49,307.
- Rerun-guard trap: sc130 zn_lobby has 9 NATIVE airborne points exactly 3.0 above ground
  points, so "any twin = already done" skipped the zone; the guard is now twins*2 >= ground.
- Builds 257-748 s each, all ok; `--built` 0 bad area runs everywhere; `--check-built` all
  nine ALL OK, sc150 character 44 of 44 resident in 7 of 7 zone sets. Build-log errors "Area X
  has no firing positions" (sc150, h100, sc130) are Bungie's: those areas were empty before.
- Shipped maps: copies airborne after `--fix-built` -- h100 15,451, sc100 1,531, sc110 2,952,
  sc120 3,053, sc130 2,456, sc140 2,352, sc150 3,020, l200 6,161, l300 9,543; still snapped
  934 in all (1.9 %; l300 548 = 5.4 %) = copies whose original tool stripped of bit 6, so
  no twin pair is seen; they stay ground points (harmless duplicates).
- Baseline growth: sc100/sc110/sc130/sc140 +64 KB, sc120 +128 KB, l200 +256 KB, l300 +384
  KB, h100 +640 KB; sc150 +35.6 MB (436.1 -> 473.4 MB) = the 44 characters. sc150's
  memory per zone set is NOT booted yet -- first boot check there.

**Halo 3 is not solved by this:** no bit 15, so its Sentinels would still settle on the ground
positions beside the copies (v3). Its answer stays open (areas of their own, or accept the low hover).

**Flyers (from boot 1):** a flying species converted onto a ground squad stays put. Routes,
to decide per game: (a) flyers only replace squads whose task areas hold airborne
positions (Drone squads, Halo 4 Watcher squads) -- few; (b) Halo 4's GROUND-SENTINEL
recipe (bipd physics Flying off, char flying flags off; confirmed on Requiem) -- they
walk; (c) patch-time airborne positions for the converted squad's areas (ODST / Halo 3
need only flag-0x40-clear positions lifted above ground, no nav volume -- untested, needs
block growth in the zone's Firing Positions).

**Phase 2 - per game, one at a time.** For each game:
1. Kit residency on ONE level, built, kit put back (Halo 1's `test` step).
2. **Test boot A** (the user's rules: all species at the START, a god shield, a
   deploy / restore `.cmd`, level names the user knows): every species spawns and acts;
   squads of different factions with their teams set FIGHT each other; a Phantom near
   the start seated with every species (who leaves it); for the chain route, a copy
   spawns and promotes into its real major.
3. Kit pass on all levels + rebuild + audit (residency check per zone set).
4. Cards + faction skulls + Human Incursion + offers; `species_swap_check.py e2e` on
   copies with Betrayal / Schism / Armed together.
5. **Test boot B:** a normal run with several Incursion cards and a faction skull.

Order (user, 2026-12-15): **Halo 2** -> **Halo 3** -> **ODST** (shares Halo 3's code;
plus the Flood / Elite / Sentinel work) -> **Halo 4** -> **Reach**.

Budget: about two boots per game; ODST's never-fielded species and Halo 4's flying /
climbing Prometheans will need more.

### Port sessions share the kits (user, 2026-12-15: be aware of them)
Weapon-port sessions run in parallel and edit the same Editing Kits. Halo 2 is busy
now (wave C: C4 LightRifle in progress, 2026-12-15).
- **Every kit edit and every build runs under that kit's lock** (`kit_lock.py`:
  kit 'h2' = `H2EK\.port_kit.lock`; H1's lock for HCEEK). Take it, do the palette pass
  and the build, give it back; never edit a kit tag a port session has open.
- **A full Halo 2 rebuild ships the ports too.** `h2_rebuild_all` neutralises ports that
  are not done, but the done ones (B6, B7, C1-C3 and the Reach-route ports, none in a
  shipped H2 set yet) WOULD ship with the Incursion residency. That is a release
  decision for the user before Halo 2's step 3, not something to do on the side.
- The one-level test build (step 1) uses `--no-ship` and puts the kit back, so it never
  touches what a port session ships.
- Port sessions' test maps and the Incursion test maps must not be deployed on the same
  level at the same time: pick the test level after checking what is live.
- Halo 3 / ODST / Halo 4 / Reach have no running port session today and no lock in
  `kit_lock.KITS` (only 'h1' and 'h2'); check before each game's kit pass, and add that
  kit's lock if a port session has started on it.
- Commits from this work use `git commit -- <paths>` (shared worktree).

---

## 6. Patch order (all games)

```
weapon ports / difficulty baseline / weapon swaps
skulls loop                                    -- Betrayal / Schism only RECORDED
faction skulls (apply_factions)                -- who is what, 1
Thunderstorm / Downpour                        -- who is what, 2
Incursion cards (apply)                        -- who is what, 3
Betrayal, Schism                               -- who fights for whom
Assassins
Armed cards (H2 h2_enemy_weapons, H3+ h3_enemy_weapons)
plan loop: Spawn Count, stats, colours ...     -- species_swap ops skipped (done)
```
Spawn Count runs after, so it grows the converted squads with their new species.

---

## 7. Decisions

Settled by the user, 2026-12-15:
1. **Weapons:** the replaced unit keeps its weapon; the new species is taught it, the
   Armed way (§3.5).
2. **Game order:** Halo 2, Halo 3, ODST, Halo 4, Reach -- mindful of the port sessions
   (§5).
3. **Reach:** every level gets every species, through the existing HREK rebuild
   (`rebuild_reach.cmd`) with a `dz_enhancer` per level (§4.4).
4. **ODST:** Flood, Elite and Sentinel too, with time spent making them work (§4.3).
5. **Halo 4's Promethean faction skull:** Prometheus.
6. **Knight headcount:** 1.25 (§3.4).

Still open:
- The draft ladders (§4) and the proposed headcounts for pure forms, Drones and
  Crawlers (§3.4), after the census.
- Before Halo 2's full rebuild: ship the done H2 ports with it, or hold the rebuild (§5).

**Kikowani Station (sc150) boots on the D1 baseline (2026-12-17):**
- k1: the level starts and loads fine with the 44 characters resident; the five test squads
  were never met -- Kikowani's start squads spawn from SPAWN FORMATIONS (squad +0x30,
  element 0x6C, position +0x10), not spawn points, and the test skipped them.
- k2 (`odst_incursion_test.py sc150 k2`, formations counted, Engineer squads and Scarab
  riders native): the user met Sentinels, Flood combat Humans and Elites with Energy Swords
  and Plasma Rifles in the first basin -- "I assume the enemies work". sc150's new
  characters CONFIRMED in play; a full run through all zone sets (memory) is still open.

**ENEMY GAPS (user, 2026-12-17: "put the missing enemies in the other levels"):**
`odst_dz_enhancer.ENEMY_GAPS` -- per level, the kit's enemy characters the D1 baselines do
not load in every zone set (Engineers x3 on sc100-sc140 and partly elsewhere, shielded
Hunter, far Jackal sniper, bomb-less Brute pilot, Sentinel captain + major everywhere,
armoured chieftain on h100/sc130, sc150's Grunts/Jackals missing from its 3 sky sets);
written to all nine kit scenarios (backup E:\HaloBackups\odst_dz_enhancer\20261217_170444),
rebuild + ship follow. Left out: the _cin Engineer, Monitors, Truth (not enemies to field).
ENEMY GAPS SHIPPED 2026-12-17: all nine rebuilt (233-733 s), `--check-built` ALL OK (characters
5-9 per level, sc150 57 of 57, every one in every zone set), airborne copies and area runs
identical to D1 (0 bad runs), shipped to E: + F: (old baselines in
E:\HaloBackups\odst_baselines_before_20261217_181104). Growth over D1: sc100 +1.0 MB, sc110
+5.3, sc120 +5.2, sc130 +5.1, sc140 +5.5 (Engineers + Sentinel captain/major), sc150 +0.5,
h100 / l200 / l300 +0. Every kit enemy character is now resident in every zone set of every
ODST level. Not booted beyond Kikowani's k2.

## HALO 2 (user, 2026-12-17: "Halo 2 under the lock. We'll refrain from rebuilding all maps until all Halo 2 ports are done")

**Rule:** no all-13 Halo 2 kit pass + rebuild for Incursion until EVERY Halo 2 port is done. Until
then Halo 2 work is one test level at a time, built under the H2 kit lock beside the port
sessions, the kit put back byte-identical after each build.

**The old "palette-added Flood / Sentinels never spawn"** (h2_port_test_map's NOT-NATIVE guard,
2026-11-22) was never diagnosed. Measured now, from the maps:
- every tag was IN the built map (the 05b Armed test map of 2026-11-11: Flood combat Elite +
  infection + Sentinel aggressor characters, bipeds, models, graphs) -- residency is not it;
- `h2_armed_test.replace_start` wrote the ORIGINAL character's team on every converted squad
  (`team <= 0` -> the old character's team, Covenant 3). Halo 2 squads read team 0 = "the
  character's own" (every squad on 01b / 03a / 05b; native Flood / Sentinel squads too). So every
  converted Flood / Sentinel squad of the Armed tests sat on the COVENANT team;
- the weapon is not it: a Halo 2 unit handed a weapon its graph lacks spawns with its biped
  default (h2_enemy_weapons.teach, seen 2026-10-20). Sentinel aggressors hold anything ('any' in
  every mode).

**Test A: Cairo Station (01b), `h2_incursion_test.py` / `.cmd`.** 01b has no master AI resource,
so its scenario palette is the built one: + jackal, brute, hunter, floodcombat_elite,
flood_combat_human, flood_carrier, flood_infection, sentinel_aggressor, sentinel_enforcer. The
weapons palette already had the Sentinel Beam, Hunter cannon and Carbine (residency pass). The
in-progress Scattershot is neutralised in the build. Build 765 MB (kit 01b 685 MB), kit md5s
unchanged after. The first fight's four waves (01b `1st_waves`: each wave placed once the one
before is almost dead), every location spawning (normal = insane count = locations):

| wave | squads -> | team | weapon |
|---|---|---|---|
| 1 | wv1_grt 5 Flood Combat Elites; wv1_elt 2 Sentinels | own (0) | kept plasma pistol; Sentinel Beam |
| 2 | wv2_grt Flood Combat Humans / carriers / infection x3 (2 each); wv2_elt 2 Sentinels | own (0) | pistol on the Humans' own locations; Sentinels KEEP a plasma rifle |
| 3 | wv3_grt 5 Flood Combat Elites; wv3_elt 3 Sentinels | COVENANT (3) = the old tests | kept pistol; beam |
| 4 | wv4_grt 3 Jackals + 3 Brutes; wv4_cmp Hunter; wv4_elt 2 Sentinel Enforcers | own (0) | kept pistol (Armed teach: nothing to add); -1 |

What the boot answers: waves 1-2 spawn and wave 3 does not -> the team was the old failure (the
Incursion pass writes team 0 for a faction change, never the old character's team). Neither ->
something else (next: compare a native level's AI resource). Also: infighting (wave 1's Flood vs
Sentinels; Flood / Sentinels vs the Hall Covenant after), a Sentinel holding a plasma rifle (keep
or beam fallback?), infection swarms and carriers, Brutes with a plasma pistol, Hunter, Enforcers
in a hangar. DEPLOYED 2026-12-17 (live 01b backed up to E:\HaloBackups\h2_port_test, owner
'incursion' in stage.json); `h2_incursion_test.cmd restore` puts it back.

**BOOT RESULT (user, 2026-12-18), Cairo Station test A:**
- SPAWN: Flood Combat forms, Sentinels, carriers, infection forms, Brutes, the Hunter, Jackals all
  spawn on a level that never had them. **So palette-added Flood and Sentinels DO spawn in Halo 2**
  (team 0, the character's own). Combat forms seen as "Human and Brutes": Halo 2 has no Flood Brute,
  so the hulking ones were the Flood Combat Elites (waves 1 and 3 were nothing else).
- ACT: carriers pop, infection forms leap at the player; the Hunter works; the factions FIGHT each
  other as expected.
- NOT SETTLED: whether wave 3 (Flood / Sentinels on the COVENANT team, the old tests' setting)
  spawned -- the waves were not told apart. It does not matter for Incursion: the pass writes the
  faction's own team (0), never the old character's.
- Sentinels died too fast to see their weapons; Sentinels holding other weapons is already
  established by the Armed passes (user: fine either way). Enforcer vs aggressor not told apart.
- Brutes looked UNARMED. Not a missing teach: the kit Brute graph has `pistol` in combat
  (h2_graph_teach, the Spike Rifle, 2026-10-22) and Brutes held the pistol-class Boltshot in its
  Armed boot 8. Likely BERSERK (Halo 2 Brutes drop the gun and charge when packmates die; the
  one-shot Carbine kills fast). An observation: check in a later boot that they spawn holding it.
- Halo 2 test A is DONE. Still owed from Phase 2 step 2: the Phantom seat test (who leaves a
  dropship; 01b has none). Steps 3-5 (kit pass on all 13 + rebuild, cards) wait for every Halo 2
  port to be done (user rule) and for Phase 1.
- The Armed-test guard (h2_port_test_map: no Flood / Sentinels off their native levels) rests on
  the old wrong conclusion; lifting it = replace_start writing team 0 for Flood / Sentinel targets.

**TEST B: Cairo Station again (user, 2026-12-18: "test changing their factions again, because the
faction change skulls depend on it"; re-check the Brutes and the species not told apart).** Same build
(`h2_incursion_test.py layout b`, no rebuild), every wave ONE look, every team WRITTEN the way the
faction skulls write it:

| when | squads -> | team | weapon |
|---|---|---|---|
| start | 1st_hum_floor_mar (the floor Marines): Flood Combat Elite, Sentinel, Elite | Human (2): allies of another species | kept BR / SMG |
| 1 | wv1_grt 5 + wv1_elt 2: Brutes only | own (0) | kept plasma pistol / plasma rifle |
| 2 | wv2_grt 6 Flood Combat Elites; wv2_elt 2 small Sentinels | Flood (4); Sentinel (5) | kept pistol; beam |
| 3 | wv3_grt 5 Marines; wv3_elt 3 Sentinel Enforcers (the big ones) | Heretic (6) = Halo 2's Betrayal team (Insurrection); Sentinel (5) | kept pistol; -1 |
| 4 | wv4_grt Flood Combat Humans + carriers x3 each; wv4_cmp Hunter; wv4_elt 2 Jackals | COVENANT (3) for the Flood; own for the rest | pistol on the Humans; -1; kept plasma rifle (taught) |

What it answers: allies of another species stay on the player's side and fight (the skulls convert
allies too); explicit faction teams 4 / 5 / 6 spawn and fight each other; Brutes spawn holding their
gun (watch them before firing: berserk follows dead packmates); Flood Elites and Enforcers seen on
their own; wave 4 settles the old question -- Flood on the Covenant team: if they spawn and leave
the Jackals and Hunter alone, the Covenant team was NOT why the Armed tests' Flood never spawned.
DEPLOYED 2026-12-18 (live md5 f5bbf52d; the original 01b still on E:\HaloBackups\h2_port_test).

**ARMED GUARD LIFTED (user, 2026-12-18).** `h2_port_test_map` no longer refuses Flood / Sentinels off
their native levels; `h2_armed_test.replace_start` deals them into squads of their own on team 0
(Covenant squads keep their old team, as before). Checked on a copy of the 01b build: Covenant squads
team 3, the Flood / Sentinel squad team 0. Not yet booted on a level with a master AI resource.
Real runs still field Flood / Sentinels only where a level has them until Halo 2's all-13 kit pass.

**TEST B RESULT (user, 2026-12-18):**
- START (allies of another species, team Human 2): the Flood Combat Elite and the Elite moved with the
  player's side; the allied SENTINEL did not move.
- WAVE 1: Brutes spawn HOLDING plasma pistols and plasma rifles -- test A's "unarmed" was berserk. Settled.
- WAVE 2: Flood Combat Elites seen (team Flood 4) -- the species is confirmed. The small Sentinels (5) not met.
- WAVE 3: the hostile Marines (Heretic 6) spawned but neither moved nor attacked until the player did.
  Enforcer wreckage seen (the Enforcers spawned and something killed them). Wave 3's spot is the upper
  door, normally out of reach (vanilla: wv3_grt counts 0/0, wv3_elt 2 Elites).
- WAVE 4: Flood Combat Humans, carriers, Jackals, the Hunter -- **Flood on the COVENANT team (3) SPAWN.**
  A Sentinel was seen there too (a wave-2 aggressor parked where it spawned).

What it means (measured 2026-12-18):
- **The team was NOT why the Armed tests' Flood / Sentinels "never spawned".** Test A's team-0 diagnosis is
  withdrawn; that failure stays undiagnosed. The old 05b Armed map's converted squads (tower1_elites_02,
  bridge_grunts_01) sit 7-9 wu from the start with counts that spawn their Flood / Sentinel locations, on
  team 3. The guard stays lifted (user): the claim it enforced is disproved either way.
- **Halo 2 has the ODST flyer problem.** Scenario zones at scnr +0x168 (element 0x38: name, +0x28 firing
  positions element 0x20 -- position, +0xE flags, +0x10 area; +0x30 areas element 0x88). Flag 0x40 = ground
  point, as in ODST. Cairo Station's first zone `1st`: 4 of 406 positions airborne. Sacred Icon gives its
  Sentinels zones of their own that are ALL airborne (`hall_a_sen` 196/196, `conduit_a_sen` 443/444,
  `plug_launch_sen` 419/419), its Covenant zones none. So a Sentinel on a converted ground squad sits still.
  Same three routes as "Flyers" above: (a) only convert squads that have airborne areas, (b) walking
  Sentinels (Halo 4's recipe), (c) airborne copies of the zone's positions (`grow_block` in halo2_map).
- **Hostile Marines passive:** Betrayal's Heretic team is confirmed hostile in Halo 2 (user, all six), so
  the likely cause is the spot (a perch Marines cannot leave, orders built for Covenant that jump down).
  To check: hostile Marines from a floor spawn (wave 1's).
- Owed: whether wave 4's Flood fought the Jackals / Hunter (proves the Covenant team really applied).

### HALO 2 TEST C DEPLOYED (2026-12-18, Cairo Station, same build: `h2_incursion_test.py layout c`)

Halo 2 zones measured first (scnr +0x168, 0x38): an area's firing positions are ONE RUN, start /
count at area +0x38 / +0x3A, as in ODST; area +0x24 runtime mean point and +0x34 deviation (the
recomputed values matched tool's in all 53 areas of 01b's `1st`). Sacred Icon's Sentinel positions
are ordinary positions with the ground-point bit 0x40 clear and their cover bits kept.

Zone `1st` (the whole first fight) got an AIRBORNE COPY of every ground position, on the BUILT map
(no tool re-analysis to undo): +3.0 wu, 0x40 cleared, everything else kept; each area's run =
originals then copies, mean / deviation / start / count rewritten, the block relocated to the end
of the map (grow_block). 406 positions (4 airborne) -> 808 (406 airborne). Map md5 4ce7b20b.

| when | squad(s) | now | question |
|---|---|---|---|
| start | 1st_hum_floor_mar | 3 allied Sentinels, team Human, beam | do they fly? |
| wave 1 | wv1_grt + wv1_elt | 7 hostile Marines, team Heretic 6, Battle Rifles, the FLOOR spawn | do they attack now? |
| wave 2 | wv2_grt + wv2_elt | 8 Sentinels, team Sentinel 5, beam | do they fly? |
| wave 3 | wv3_grt + wv3_elt | 8 Sentinels from the upper door | do they fly down? |
| wave 4 | as B | Flood Humans + carriers on the COVENANT team beside Jackals + a Hunter | do the Flood fight the Jackals? |

Ground units share these areas with the copies (ODST boot 6: half-airborne areas were fine for
them). If the Sentinels now fly, Halo 2's flyer route = airborne copies in the converted squads'
zones (patch time: grow_block, no space limit in Halo 2) -- no rebuild needed.

**TEST C RESULT (user, 2026-12-18):**
- Start: the allied Sentinels FLY above the ground (they cannot follow the player the way Marines do
  -- the ceiling is too low -- which is fine).
- Wave 1: the hostile Marines (Heretic team) spawn, MOVE AND FIRE from the floor spawn. Test B's
  passive Marines were the perch spawn, not the team: **Insurrection's team change works.**
- Wave 2: Sentinels flying, moving in and firing (4 seen of 8) despite the lower ceiling.
- Wave 3: 7 Sentinels STUCK at the upper door.
- Wave 4: not fully seen -- most dead from infighting before the user got there.

**HALO 2 FLYER ROUTE (settled by C):** airborne copies of the converted flyer squads' zone (ground
positions +3 wu, 0x40 cleared, cover bits kept; area runs rebuilt), written at PATCH TIME on the
cache map with grow_block (Halo 2 has no slack limit: the block moves to the end of the map). No
level rebuild. Ground units keep every position.

Why wave 3 stuck (measured on the test map): the squad spawns on the upper perch (z 5); its order
`1st_cov_wv3` holds the floor areas (z 3) that wave 2 flew in PLUS two perch areas (49, 50; ground
z 5, copies z 8). The Covenant who normally spawn there jump down (a ground path with a jump);
a flyer has no such link, and stays on the perch areas. Rule for the cards: a flyer conversion of a
squad that spawns on a perch / behind a door may stay there -- acceptable, or skip such squads
(spawn-height vs order-area check) when Phase 1 is written.
Wave 4 open: wave 3's live Sentinels (team Sentinel, hostile to Flood and Covenant both) were
firing into the wave-4 spawn, so "infighting" cannot tell whether the Flood on the Covenant team
fought the Jackals. The case the skulls need -- another species on the PLAYER's team (B) and Humans
on Betrayal's team (C) -- is confirmed; Flood on the Covenant team is not part of any skull design.

## HALO 3 (user, 2026-12-18: "Restore and let's continue" -- Cairo Station restored, md5 25bc4062)

### TEST A BUILT AND DEPLOYED (2026-12-18, Sierra 117 / 010_jungle): `h3_incursion_test.py`, `.cmd`

**Step 1, kit residency on one level** (no Halo 3 port session; kit put back byte-identical, backup
E:\HaloBackups\h3_incursion_test\20261218_175117):
- 17 characters into the character palette + `dz_enhancer`'s character list: Flood combat Human /
  Elite / Brute, Sentinel aggressor + major, Elite minor / major / spec-ops / spec-ops commander, the
  three pure forms, Hunter, Drone + major, infection, carrier. RESULT: all 17 resident (character +
  biped) in all 13 live zone sets.
- **TRAP: Halo 3 has a MASTER AI RESOURCE** (`ai_resources\010_jungle_master.scenario_ai_resource`,
  named in the scenario's `scenario resources > ai resources`), as Halo 2 does: tool builds the
  character palette, squads and zones from it. The first build (scenario only) died with
  `#17 is not a valid character_palette_block index in [#0, #17)`. Every AI edit goes into BOTH.
  On 010 the two hold the same palette but DIFFERENT firing positions (24-93 records moved per zone;
  the resource was saved 2026-10-05); neither matches the shipped map exactly (tool re-analyses).
- Airborne copies (odst_fpos_airborne.ZonePlan, +3.0 wu) of every ground firing position, in both
  files: 4,960 (zn_dam capped at 2048). Built in 248 s. tool snapped them back as in ODST; the
  post-build fix (in each area run, a position exactly 3.0 above a ground one -> BSP / sector -1,
  flags 0 = Halo 3's own airborne marker) made all 4,960 airborne (4,279 fixed, 681 already were).
  0 bad area runs.
- **Halo 3 MCC cache layout (measured):** scnr zones +0x390 (0x40), firing positions +0x28 (0x28;
  flags +0x10, area +0x14, BSP / sector +0x18 / +0x1A), areas +0x34 (0x6C; start / count +0x38 /
  +0x3A). Built Halo 3 maps DO carry 0x40 on ground positions (010: 188 of 203 in the first zone).

**Step 2, the layout** (the nearest hostile squads, one group each, team written on the squad):

| squad | wu | group | team |
|---|---|---|---|
| sq_jw_u_cov_01 | 50 | Flood combat Human / Elite / Brute, kept Spiker / Brute Shot / Plasma Pistols | Flood |
| sq_jw_u_grunts_01 | 65 | Sentinels (aggressor, major) | Sentinel |
| sq_gc_jackal_02 | 96 | Elite + Carbine | Prophet (hostile) |
| sq_gc_grunt_01 | 102 | Flood pure stalker / ranged / tank | Flood |
| sq_gc_jackal_04 | 102 | Hunter, Drones + Carbines | Prophet |
| sq_gc_grunt_02 | 104 | native | kept |
| sq_gc_jackal_01 | 107 | infection x4 + carrier | Flood |
| sq_marines (start) | 10 | ALLIES: Flood combat Elite, Sentinel, Elite, Brute | Human |
| sq_jw_marines | 37 | HOSTILE Marines | Heretic (Betrayal's) |

The Chieftain squad (100 wu) is skipped as a boss. No pair needed teaching (every kept weapon is
in the species' graphs). The sentinel_gun row gets ODST's v4 range (20, combat 6-14). Cheat: the SMG
(no 010 squad holds one) x1000 on the PLAYER's profiles only (h3_armed_test's cheat also armed the
Marine profiles). God shield, run x2. Phantom seat test: no Phantom near 010's start -- not in A.
Live 010 kept as 010_jungle.map.pre_incursion (the enhancer's patched map).

Questions: does every species spawn and act; do the Flood / Sentinel / Prophet teams fight each
other and the native squad; do the allied Flood Elite / Sentinel / Elite / Brute stay on the
player's side; do the hostile Marines attack; do the Sentinels and Drones FLY with copies beside
the ground positions (Halo 3 has no aerial-only bit); do infection forms revive corpses.

**HALO 3 TEST A RESULT (user, 2026-12-18):**
- Every species at the start SPAWNED (allied Flood combat Elite, Sentinel, Elite, Brute). The
  allied Flood Elite and Elite did NOT move with the group; the allied Sentinel stopped after a
  moment. The allies' objective `obj_cc_allies` has no task filters (all 48 tasks: None) and their
  starting locations carry nothing special, so the cause is still open -- test B watches again.
- The hostile Marine squad never came: `sq_jw_marines` is placed ONLY by `ins_jungle_walk` (the
  insertion script). A normal start places sq_johnson_marines (Johnson: a boss), sq_arbiter and
  sq_marines only.
- Flood combat forms (squad 1) met. The SENTINELS stood ON THE GROUND, firing: airborne copies
  beside the ground positions do not lift Halo 3's Sentinels (Halo 2's flew with exactly that) --
  ODST's v3 behaviour, without ODST's bit 15.
- Grunt camp: pure forms, carriers, an Elite, the level's Grunts / Jackal snipers / a Brute. Not
  seen yet: infection forms, Hunter, Drones, the Phantom drops (user ignores them).
- The starting-profile cheat arrived inconsistently -- **user: use the enhancer mark** (all tests).

**HALO 3 TEST B DEPLOYED (2026-12-18, `layout b`, same build, md5 c5155a4e):**
- Cheat: the SMG PLACED at enhancer_marker1/2 (`_apply_spawn_weapons_h3`, residency placements 27 /
  28 reused, 60/240 rounds), no profile write.
- Sentinel aggressor Movement Flags 0x2000 -> 0xA000: bit 15, ODST's "Only Use Aerial Firing
  Positions". Halo 3's plugin names no bit 15 and no Halo 3 character sets one, but ODST's Sentinel
  is Halo 3's byte for byte. Question: does Halo 3's engine honour it (then the ODST flyer design
  carries over: copies + bit 15)? The major has no Movement Properties of its own (inherits).
- Nearest squads: Sentinels x6 (50 wu), hostile Marines on the Heretic team (65 wu, a hostile
  squad: Insurrection's real case), an Elite (96), Hunters + Drones (102, 8 locations), native,
  infection x4 + carriers, Flood combat. Allies at the start as in A.

**HALO 3 TEST B RESULT (user, 2026-12-18):**
- **SENTINELS FLY with bit 15.** Halo 3's engine honours ODST's Movement Flags bit 15 "Only Use
  Aerial Firing Positions" although Halo 3's plugin names no such bit. **HALO 3 FLYER DESIGN = ODST's:**
  airborne copies of the ground positions (kit pass into the scenario AND the master AI resource,
  then the post-build fix) + bit 15 on the flyer character + sentinel_gun range 20 / combat 6-14.
- Hostile Marines (Heretic team, in a hostile squad) spawn and fight -- they fought the Sentinels.
- Hunters and Drones spawn; the DRONES FLY (no bit needed: they fly on the copies).
- Infection forms REVIVE corpses.
- Still open: the allied Flood combat Elite and Elite at the start do not move with the group
  (same as A); the allied Brute and Marines of the same squad do. Both are Elite-bodied, so the
  suspects are the Elite body's size on the start's narrow paths, or the Elite characters' own
  behaviour as Human-team allies -- not the objective (no task filters).
- With A: every species Halo 3 lacks on Sierra 117 spawns and acts there once resident; teams
  written on the squad decide the fights. Halo 3's groundwork for Incursion is done, apart from
  the all-nine kit pass (Phase 2 step 3) and the allied-Elite question.

### HALO 3 KIT PASS, ALL NINE -- WRITTEN, NOT BUILT (user, 2026-12-18: "Prepare the maps and wait for my go on the rebuild")

`h3_incursion_kit.py --write` (backup E:\HaloBackups\h3_incursion_kit\20261218_183949): 41 characters
-- every rank of Grunt, Jackal, Brute (no chieftain armour / *_no_grenade / phantom), Drone, Hunter,
Elite, Flood (infection, carrier, combat Human / Elite / shielded Elite / Brute, the three pure forms),
Sentinel aggressor / major / captain, and Marine / female / sergeant / ODST / ODST sergeant -- in every
level's character palette and dz_enhancer's character list (dz_enhancer loaded by every zone set on
all nine), and airborne copies of every ground firing position, in the scenario AND the master AI
resource where there is one (010, 020, 030, 120; 040-110 keep the AI in the scenario):

| level | palette | copies | capped zones |
|---|---|---|---|
| 010 Sierra 117 | 17 -> 47 | 4,960 (+ resource) | zn_dam |
| 020 Crow's Nest | 21 -> 49 | 4,536 (+ resource) | |
| 030 Tsavo Highway | 15 -> 43 | 7,859 (+ resource) | |
| 040 The Storm | 22 -> 48 | 3,929 | |
| 050 Floodgate | 19 -> 45 | 4,802 | zn_workertown_mar, zn_lakebed_a_mar, zn_lakebed_b |
| 070 The Ark | 26 -> 50 | 12,122 | ex, bb, sb_2, f5 |
| 100 The Covenant | 33 -> 47 | 4,871 | |
| 110 Cortana | 10 -> 43 | 2,950 | |
| 120 Halo | 15 -> 47 | 2,518 (+ resource) | |

Read back ok on all nine; a rerun adds nothing. 030's cinematic AI resource is an old-format tag
(no tgly chunk) holding no AI -- left alone.

**The rebuild, on the user's go:** `h3_build_all.py` (serial; ~4-7 min a level), then per level
`h3_ship_map.py --map <lvl>` -- which now also makes the copies airborne again
(`h3_incursion_test.fix_airborne_map`; checked on 010's test build: 4,279 + 681 = all 4,960; a no-op on
a level without copies) -- then `h3_incursion_kit.py --check-built` (41 characters resident in every
zone set, 0 bad area runs) and the F: baseline mirror. Before shipping 010: Incursion test B is live
there with the old map kept as 010_jungle.map.pre_incursion -- delete that file after the ship, or a
later `restore` would put the old map back. Patch time still owes the Sentinel bit 15 + sentinel_gun
range (Phase 1, species_swap).

**HALO 3 REBUILD SHIPPED (user, 2026-12-19: "Rebuild now"):** `h3_build_all.py` -- all nine OK
(274-467 s each, scripts=EDIT: the keep-HUD edit compiled); `h3_ship_map.py` per level (baseline E:,
010's .bak sibling, live; 110 re-flagged its 11 Not Automatically placements as always) with the
airborne fix: 010 4,279 + 681 already = 4,960 of 4,960, 020 4,536 / 4,536, 030 7,851 / 7,859,
040 3,878 / 3,929, 050 4,802 / 4,802, 070 12,110 / 12,122, 100 4,844 / 4,871, 110 2,950 / 2,950,
120 2,517 / 2,518 (the rest: copies tool moved off their original's height -- harmless ground
duplicates, ODST's 1.9 % case). `h3_incursion_kit.py --check-built` on the E: baselines: ALL nine OK
-- 41 characters resident in every zone set (7-19 sets per level), 0 bad area runs. E:, F:
(halo3\maps) and live identical. Old baselines: E:\HaloBackups\h3_baselines_before_20261219_185641.
Sizes: 010 575 MB, 020 610, 030 631, 040 670, 050 663, 070 734, 100 786, 110 485, 120 660. Test B's
010_jungle.map.pre_incursion and the test map deleted (superseded). Not booted beyond Sierra 117's
tests; memory per zone set with all 41 resident is the first play run's check. The enhancer's pool
cache keys on size + mtime, so it refreshes by itself. Patch time still owes the Sentinel bit 15 +
sentinel_gun range (Phase 1).

## HALO 4 (user, 2026-12-20: "continue with Halo 4")

### TEST A BUILT AND DEPLOYED (2026-12-20, Composer / m80_delta): `h4_incursion_test.py`, `.cmd`

**Step 1, kit residency on one level:** `h4_dz_add.py` (ManagedBlam in Blender) gained `--kind
character` and `--tags a,b,...`. The CHARACTER palette merges depth-first over the scenario tree
exactly like the equipment palette (m80: 27 scenarios, merged 26 = the built map's 26), so each new
character goes into the LAST scenario of the walk (m80_streaming) + dz_enhancer's reference and
character index. Added: Knight / Ranger / Commander / Battlewagon, Crawler / Prime / Sniper, Watcher
(new palette 26 -> 34) and the Hunter's dz index (it was resident in 2 of 30 sets). Built in
~28 min; RESULT: all nine resident in all 30 zone sets. Kit scenarios and the kit's own m80 map put
back (md5-checked; the kit map = the E: baseline). Backups E:\HaloBackups\h4_incursion_test\
20261220_144423 and h4_dz_add\20261220_144506.
- TRAP 1: tool names Composer's zone sets `crash` -- `(crash) portal connectivity zone set: crash`
  is a report line; a crash check on the word 'crash' threw away a good build. Success = tool's
  "successfully built cache file." + no -FATAL- / ASSERTION FAILED / `message crash:` lines.
- TRAP 2: every Editing Kit's tool is `tool.exe`; another session's short tool call made the
  busy-guard refuse once. Re-run when it is gone.

**Step 2, the layout:** Composer loops back past its start, so plain distance picks the lab's and the
return's squads, and Halo 4's script reader does not mark Phantom-seated squads: the test deals only
the opening's ground squads (`sq_hs_*`, no phantom / drop / dead names). Every spawn point and cell
of a dealt squad gets the species, each cell a private character array; shared cell blocks copied
private first; team WRITTEN (H4 teams: default, player, human, covenant, brute 4 = Betrayal's,
mule, spare, covenant_player, forerunner 8).

| squad | wu from marker 1 | group | team |
|---|---|---|---|
| sq_hs_building_ally_1 | 126 | ALLIES: Knight, Crawler, Watcher | Human |
| sq_hs_building_roof_2a | 131 | Knight, Ranger, Commander, Battlewagon | Forerunner |
| sq_hs_building_roof_2b | 131 | Crawler, Prime, Sniper | Forerunner |
| sq_hs_left_snipers2 | 133 | Watchers | Forerunner |
| sq_hs_left_snipers1 | 138 | native Jackal snipers | kept |
| sq_hs_left_2 | 139 | Knight, Ranger | BRUTE (4) |
| sq_hs_start_platform_run_1 | 141 | Hunters x4 | own |
| sq_hs_right_jackal_attack | 148 | hostile Marines (storm_marine_oni) | BRUTE (4) |

Cheat: the Battle Rifle (no squad on Composer holds one), damage x1000, placed at
enhancer_marker1/2 with full magazines (`_apply_spawn_weapons`). God shield, run x2. Live map kept
as m80_delta.map.pre_incursion.

Questions: do Knights / Crawlers / Watchers spawn and act on a level that never had them (Watchers
fly -- on Covenant nav data?); do Forerunner-team Prometheans fight the Covenant (in the campaign
they are allies) -- or only the Brute-team ones; do the Hunters spawn now; do the hostile Marines
attack; do the allied Prometheans stay on the player's side and follow.

**HALO 4 TEST A RESULT (user, 2026-12-20):** the opening is NOT ordered by distance from the marker:
the first groups met were vanilla Grunts / Jackals / an Elite (sq_hs_* squads A left alone). Then one
Hunter (sq_hs_start_platform_run_1; more seen spawning, gone when reached -- a 'run' squad), later
the FRIENDLY Crawler and Knight (sq_hs_building_ally_1, team Human: allied Prometheans spawn), then
an ENEMY Crawler (roof_2b), and the vanilla Hunter pair before the cutscene. So: Prometheans and
Hunters spawn on Composer once resident; allied Prometheans exist. Not yet seen: Knights / Watchers
as enemies, any Promethean-vs-Covenant fight, hostile Marines. Measured after: the nearest
"Phantom" squads (phantom_center_drop_*, phantom_hits_shield, sq_hs_start_phantom_left) are Phantom
CREWS (pilot seat type 3, gunners 2), not passengers; Composer's passengers are separate squads
(sq_pdrop_*, the lab) -- the Phantom seat test waits for a level whose opening drops passengers.

**HALO 4 TEST B DEPLOYED (2026-12-20, `layout b`, same build, md5 5f2e79cb):** EVERY hostile sq_hs_*
ground squad (20) is dealt, the groups cycling -- Knights / Crawlers / Watchers (Forerunner), Knights +
Crawlers (Brute 4), Hunters, hostile Marines (Brute 4), native -- so whatever comes first is a test
species; two stay native (right_jackal_attack, right_rear) beside the Phantom-dropped Covenant. Allies
as in A.

**HALO 4 TEST B RESULT (user, 2026-12-20):** Crawlers and Knights FIGHT THE COVENANT; the hostile
Marine (Brute team 4) attacked the player; Hunters seen. No Watcher seen. Forerunner-team and
Brute-team groups could not be told apart in play -- the data settles it instead:
- **Team alliances in Halo 4 come only from the levels' scripts** (`ai_allegiance`, read with
  enemy_count.h3_script_refs over every hsdt): Reclaimer (m40) is the ONLY level allying covenant +
  forerunner; Composer allies mule / spare with covenant, spare with human + player; Requiem allies
  player + forerunner (its Sentinels). No level allies the Brute team (4) with anything.
- So the **Promethean faction = team Forerunner (8)**: it fights the Covenant everywhere except
  Reclaimer, where the level itself allies them (keep that, or use team 4 there). Hostile Humans =
  team Brute (4), Halo 4's Betrayal team (confirmed: they attack).
- Allied Prometheans (team Human) spawn but do not follow the player. Whether that squad's own
  Marines follow in the shipped level could not be read: Halo 4's objective roles are mostly unnamed
  in the plugin (Follow = 1 on 20 of 442 roles on Composer; the squad -> objective link at the
  plugin's +0x22 reads 0 for every squad). Same open point as Halo 3's allied Elites; it matters for
  the faction skulls (allies turned into another species), not for Incursion.
- Watchers: three squads were dealt (left_snipers2, right_front_2, center_snipers_left), none seen.

**HALO 4 TEST C -- WATCHERS (user, 2026-12-20: "Watcher test"), DEPLOYED (`layout c`, same build, md5 7e2c2616):**
- **Why no Watcher was seen:** `storm_bishop`'s Movement Flags (0x88080) already carry bit 15 "Only Use
  Aerial Firing Positions". Halo 4's airborne positions are Halo 3's: firing position (scnr zones
  +0x3FC / 0x58, positions +0x24 / 0x30) +0xC / +0xE = 0xFFFF (no sector), +0x14 bit 0x40 (ground
  point) clear, ~2.8 wu above the ground points near them, in ordinary areas (flags 0 / 1). Forerunner
  holds 1,747 of them, Composer 104 -- the Watchers had (nearly) nothing to use.
- **A WRONG OFFSET in tests A / B:** the spawn-point POSITION is +0xC (Halo4MCC plugin); +0x8 is the
  cell index -- A / B "distances" were garbage, which is why their "nearest" squads were not the first
  met. Fixed; the opening squads sit 17-60 wu from enhancer_marker1.
- Test C: every second ground position within 40 wu of the opening squads made airborne in place (+3.0
  wu, sector 0xFFFF, ground bit off; 666 positions in zone_right / center / sniper / building and their
  ally zones, a few in the lab's) -- ODST v6's half-and-half; the 20 opening squads dealt Watchers /
  Knights / Watchers / Crawlers / native in turn (8 Watcher squads, the nearest at 17 wu), allies
  (sq_hs_left_ally_1, 54 wu) Knight + Crawler. Question: do the Watchers appear, fly and act?

**HALO 4 TEST C RESULT (user, 2026-12-21):** WATCHERS SPAWN now, hover in place and sometimes attack
(about 4 met); most enemies met were vanilla (the opening's other encounters -- Phantom-delivered and
non-`sq_hs_` squads -- were not dealt). So a Watcher needs airborne firing positions nearby, exactly
like ODST's / Halo 3's Sentinels (it already carries bit 15). **HALO 4 FLYER DESIGN:** a squad converted
to Watchers gets every second ground position near its spawn points made airborne at patch time (in
place: +3 wu, sector 0xFFFF, ground bit off -- no block growth, which Halo 4's slack rarely allows);
the kit route (copies, as ODST / Halo 3) would need ManagedBlam firing-position edits and is not
needed for that. Whether they roam more with a full copy set is left open.

**Halo 4 groundwork after A-C:** Knights, Crawlers, Watchers and Hunters spawn and act on a level that
never had them once resident (kit: `h4_dz_add.py --kind character`, 30 / 30 zone sets on Composer);
Prometheans fight the Covenant on team Forerunner (allied only on Reclaimer, by its script);
hostile Humans attack on team Brute (4); allied Prometheans spawn but do not follow (open, as Halo 3's
allied Elites). Left: Phase 2 step 3 (all eight kit pass + rebuild), the Phantom seat test.

### HALO 4 KIT PASS, ALL EIGHT -- WRITTEN, NOT BUILT (user, 2026-12-21: "prepare all maps. We skip the rebuild, unless we need the characters for tests on other maps")

`h4_dz_add.py -- --write --kind character --tags <25>` (backups E:\HaloBackups\h4_dz_add\20261221_160845):
every level's merged character palette (new entries in the last scenario of the depth-first walk) and
dz_enhancer's character references + indices now hold 25 characters -- Grunt / imperial / space /
ultra, Jackal / major / ranger / ranger shield / sniper, Elite / officer / ranger / zealot / general,
Hunter, Knight / ranger / commander / battlewagon, Crawler / prime / sniper, Watcher, Marine, AI
Spartan (level copies, pilots, taxi driver, civilians and the parked Sentinel left out). 200 of 200
read back OK; a rerun finds all 25 on all eight. Merged palettes now: m020 27, m10 26, m30 29, m40 33,
m60 31, m70 31, m80 36, m90 34.

**NOT REBUILT (user's call):** the shipped Halo 4 baselines are unchanged; a level is rebuilt only when a
test on it needs the characters (`tool build-cache-file environments\solo\<m>\<m> pc`, 13-28 min; then
install as the baseline). The KIT IS CHANGED: any Halo 4 build from now on (a port session's too)
carries these characters -- residency only, nothing fields them until a card does.
Patch time still owes: Watcher squads' half-lifted airborne positions (Halo 4 flyer design).

## HALO REACH (user, 2026-12-29: "Start Reach")

### TEST A BUILT AND DEPLOYED (2026-12-29, ONI Sword Base / m20): `reach_incursion_test.py`, `.cmd`

**Step 1, kit residency on one level:** h3_loosetag cannot read Reach scenarios (a string-id field
holds a `tgst` chunk), so `h4_dz_add.py` gained `--kit reach` (ManagedBlam bound to HREK, scenarios
under levels\solo); Reach's designer zones have no `references` list (Halo 4's Sapien mirror) and
the tool now skips it. m20 is one scenario (merged character palette 28 = the built map's); Reach
has no master AI resource. Added Brute / Captain / Chieftain armour / Chieftain weapon, the five
Drones, the Engineer (palette 28 -> 38) and the Hunter's dz index. Built in 1,317 s: all 11
resident in all 8 zone sets. Kit scenario and kit map put back (md5 = backup / E: baseline);
backups E:\HaloBackups\reach_incursion_test\20261229_131825, h4_dz_add\20261229_131834.

**Step 2, the layout** -- two traps on the way:
- the courtyard's Covenant squads have NO spawn points: their cells spawn at SPAWN FORMATIONS (squad
  +0x30, 0x54, position +0x10), ODST Kikowani's trap; positions now come from both;
- Sword Base is stacked: the base interior's squads (sq_sword_*, sq_garage_*) sit as close to the
  start as the courtyard's, so only `sq_court_*` / `sq_intro_*` are dealt (12 squads), groups cycling:
  Brutes (own team), Drones, Brutes on team BRUTE (4), Hunters, the Engineer, native, hostile
  Troopers on team SPARE (6 = Reach's Betrayal team). Allies at the start (sq_court_marine_init_2):
  Brute, Elite, Grunt, Drone on team Human. Cheat: the Magnum (no squad holds one; the DMR is
  held), x1000, placed at enhancer_marker1/2. God shield, run x2. Live m20 kept as m20.map.pre_incursion.
- Reach's airborne marker (measured): firing position (zones +0x3A4 / 0x40, positions +0x24 / 0x28)
  +0x18 = -1 with flags bit 0x40 clear -- New Alexandria 2,419, Sword Base 117: the Drones may sit
  still, like Halo 4's Watchers before their lift.

Questions: do Brutes, Drones, Hunters and the Engineer spawn and act; do Brute-team Brutes fight the
Elites / Grunts (Reach has no Flood or Sentinels, so a second hostile side needs a spare team); do
Drones fly; do hostile Troopers attack; do the allies stay on the player's side (and follow).

### TEST A RESULT (user, 2026-12-29)

"The allied Brute works. Drones work. Hunters work. A group of Brutes spawned in with no weapons.
Engineers were sitting on the ground and not moving, their shield pulse works. The allied Elite and
Brute seems to act like a Marine would. The Drones occasionally fly around. Enemy Troopers attack
(with Plasma Pistols). Not seen: Brutes fighting other Elites or Grunts."

Read in the map afterwards:
- **Unarmed Brutes:** the Brute graph refuses the Plasma Rifle, Plasma Pistol and Needler (the gate
  h3_enemy_weapons replays), and every hostile Brute kept one of them; test A taught nothing. So the
  Brute-team squads were unarmed too and the infighting could not be judged. In the feature the Armed
  teaching covers this: a species that is brought in must be taught the weapons it keeps.
- **Engineers sitting:** the Engineer character has Movement Flags bit 17 "Only Use Aerial Firing
  Positions" (plus 9, flying mode); zones_courtyard holds ONE airborne position of 654. The Drone has
  9 + Perch + Hop and no aerial-only bit: it perches on ground positions by design, which is what the
  user saw. Reach's airborne position, as the level's own: flags 0 (bit 8 at most), +0x18 = -1.
- **Layout fault:** a squad's designer (+0x54) and templated (+0x60) cell lists point at ONE block;
  the copy guard copied it for the first list and wrote the second in place, so a native squad
  (sq_intro_cov_4) and a far one (sq_garage_cov_elbow_1) got Engineers too. Fixed for test B (one copy
  a block, both lists pointed at it).
- Troopers on team 6 attack the player: Betrayal's team is hostile in Reach as in the other games.

### TEST B BUILT AND DEPLOYED (2026-12-29, same build, no rebuild): `reach_incursion_test.py layout --test b`

- Kept weapons the species refuses are TAUGHT the Armed way (teach + borrow_firing, as
  reach_armed_test): Brute -- Needler, Plasma Pistol, Plasma Rifle, each held as the Assault Rifle.
- zones_courtyard: every second ground position of each area lifted +3 wu and made airborne
  (313 of 653, 45 areas).
- Layout, nearest first: init_4 Brutes on team Brute (4) / init_2 native Grunts / init_1 Engineers /
  init_3 Brutes (Covenant) / intro_cov_1 native / intro_cov_4 Drones / elbow_2 hostile Troopers (6) /
  intro_cov_3 Brutes on team Brute / elbow_1 native Skirmishers / intro_cov_2 Engineers / w1_4 Brutes /
  w1_3 native Jackals. Allies: Brute, Elite, Grunt on team Human. Native squads checked intact.
- Questions: are the Brutes armed; do the Brute-team Brutes fight the Grunts beside them; do the
  Engineers float and follow now; still the same Drones.

### TEST B RESULT (user, 2026-12-29)

"Brutes are armed. The Brutes are fighting with the other species and not against them. Engineers
float around, sometimes fall to the ground, but get back up again."

- Teaching the kept weapons works for brought-in Brutes (held as the Assault Rifle).
- **Team Brute (4) is ALLIED with the Covenant in Reach** (on Sword Base; by the engine or the
  level's script, not read). Halo 4's team 4 is hostile to all (Betrayal's team there); Reach's
  Betrayal team is SPARE (6). A Brute faction against the Covenant needs another team: mule (5),
  default (0) or covenant_player (7) untried.
- The airborne lift moves the Engineers; they already carry "Only Use Aerial Firing Positions"
  (bit 17). Their falls to the ground and recovery: cause not read.

### TEST C BUILT AND DEPLOYED (2026-12-29, same build): `reach_incursion_test.py layout --test c`

User: "Build Test C, but also, why do they need a separate faction?" -- they do not, by this plan:
Reach's factions are Covenant (Brutes inside it) and Human (Insurrection). The Brute-team squads were
a probe for a spare team that fights the Covenant, which the faction skulls need only for Covenant
vs Insurrection (spare 6) -- and whether team 6 fights the Covenant, not only the player, was never
seen. Test C asks both, each squad beside a native Covenant one: plain Brutes on team mule (5),
Brute Captains on team covenant_player (7), hostile Troopers on spare (6), twice; kept weapons taught,
no lift. Team default (0) left out: a squad team 0 reads as the character's own team.

### TEST C RESULT (user, 2026-12-29)

"The Brute Captains and the Hostile Troopers fight other teams, so we have 3 working factions at
minimum."

- **covenant_player (7) fights the Covenant** -- a third hostile side in Reach.
- **spare (6) fights the Covenant**, not only the player: Covenant vs Insurrection infighting works.
- mule (5), user: "The mule team seems to have fought for the Covenant, I didn't see them attack
  other Covenant. But we can stage a last test for them."
- Reach's faction teams, settled: Covenant 3, Human (allies) 2, Insurrection 6, and 7 free for a
  further side (Halo 1's Flood / Sentinels have no Reach species).

### TEST D BUILT AND DEPLOYED (2026-12-29, same build): `reach_incursion_test.py layout --test d`

The mule team alone: every second opening squad plain Brutes on team mule (5), each beside a native
Covenant squad (6 and 6), kept weapons taught, no lift. Question: do the mule Brutes attack the
Covenant beside them (and the player)?

### TEST D RESULT (user, 2026-12-29): "The mule brutes fight the covenant."

Reach's teams, settled: Covenant 3; Human 2 (allies); hostile sides that fight the Covenant: spare 6
(Insurrection, also fights the player), covenant_player 7, mule 5 -- four hostile factions at most.
Team Brute 4 is allied with the Covenant. Test C's reading of mule (seemed to fight for the Covenant)
was a single squad pair; D's six pairs answer it.

### KIT PASS (2026-12-29, user: "Restore and continue"): `reach_incursion_kit.py`

Live m20 restored first (md5 eb42270b = E: and F: baselines), the test map deleted.
`reach_incursion_kit.py` puts 34 characters (the §4.4 species and ladders: Grunt 5, Jackal /
Skirmisher 8, Elite 6, Brute 4, Drone 5, Hunter, Engineer, Trooper / Sergeant / ODST / ODST jetpack)
into each level's palette + dz_enhancer through `h4_dz_add.py --kit reach`.
- **m20 WRITTEN** (read back: 34 of 34 held; backup E:\HaloBackups\h4_dz_add\20261229_192440).
- **The other nine have no dz_enhancer** -- the user's part, as for ODST: the designer zone, the
  enhancer_marker1/2 placements, the dz_enhancer tick in every zone set. Then
  `python reach_incursion_kit.py <levels> --write`.
- **No rebuild before the weekend** (user, 2026-12-29: "Reach won't need to be rebuild until the
  weekend."). Afterwards `--check-built` must read ALL OK before a build becomes a baseline.

#### REACH: FOUR LEVELS HAVE NO ROOM FOR dz_enhancer (2026-12-30)
m35, m45, m60 and m70 hold 32 designer zones, and a Reach zone set keeps its designer zones as
a 32-bit mask (required at zone set +0x11C, forbidden at +0x120 in the cache), so a 33rd cannot be added.
The answer is to take over one zone a level and RENAME it `dz_enhancer` -- then nothing else changes:
h4_dz_add / reach_incursion_kit.py find it by that name, the census reports it, and the
enhancer's Reach code reads residency by zone set, never by zone name. Each zone below holds
nothing but one character the kit adds anyway (read in HREK through ManagedBlam), and no .hsc
of the four levels names a designer zone:

| level | zone taken | holds | loaded before |
|---|---|---|---|
| m35 | 0 `empty` | nothing | no zone set |
| m45 | 11 `dz_cov_elite_specops` | elite\ai\elite_specops | zone set 14 only |
| m60 | 19 `jetpack_elite` | elite\ai\elite_jetpack | zone set 9 only |
| m70 | 29 `dz_engineer` | engineer\ai\engineer | zone set 11 only |

In Guerilla, per level: rename the zone `dz_enhancer`; in EVERY zone set tick it under
"required designer zones" AND untick it under "forbidden designer zones" (all four are
forbidden in every zone set that does not load them today -- m20's dz_enhancer is required in
all 8 and forbidden in none). Then place enhancer_marker1/2 as on the other levels.
Cost: that one character is loaded in every zone set, as the other 33 will be.
Zones loaded by exactly the same zone sets (merge candidates, if a level ever needs a second
slot): m45 11+30 (set 14), m60 6+19 (set 9), m70 26+29 (set 11), and more pairs on each.

#### REACH: ALL TEN ZONES FILLED (2026-12-30)
The user renamed the four zones and ticked dz_enhancer in every zone set of all ten levels
(m10/m30/m50/m52/m70_bonus got a new zone). The source tags still had the four renamed zones
FORBIDDEN in every zone set but the original one (`forbidden designer zones`, a second flag list
beside `required`): m35 24, m45 35, m60 26, m70 23 zone sets. Cleared by
`reach_dz_zone_sets.py --write` (backup E:\HaloBackups\reach_dz_forbidden\20261230_221443);
read back: required in every zone set, forbidden in none, all ten levels.
Then `reach_incursion_kit.py <nine> --write` (backup E:\HaloBackups\h4_dz_add\20261230_221720):
read back, all ten hold 34 of 34. NOT REBUILT (the weekend). Before the build:
`reach_dz_zone_sets.py` (report) once more; after it, `reach_incursion_kit.py --check-built`
ALL OK and map_overlap_check before any build becomes a baseline. enhancer_marker1/2 on the
new levels are the user's and not yet checked by me (the marker audit reads built maps).

#### REACH: ALL TEN REBUILT AND SHIPPED (2026-12-31)
On the user's word ("You can build and check them now."). Before: reach_dz_zone_sets.py read
dz_enhancer required in every zone set and forbidden in none, all ten; the old baselines
(= live = F:, md5-checked) backed up to E:\HaloBackups\reach_pre_incursion_build_20261231_033607.
`reach_ek_build.py --all`: 10 built and installed, 0 failed, 113 min; residency "nothing to fix"
on all ten; baselines published to E:\HaloBaselines, copied to F:\HaloBaselines; live = E = F.

| level | md5 | bytes |
|---|---|---|
| m10 | 78ec38d6 | 913829888 |
| m20 | 9531f3aa | 870674432 |
| m30 | 05cfc310 | 804679680 |
| m35 | c0745581 | 911826944 |
| m45 | 5e25e515 | 978329600 |
| m50 | 419586d8 | 867876864 |
| m52 | 2cba2499 | 774483968 |
| m60 | 17f780a6 | 1029844992 |
| m70 | f2d14bbf | 919900160 |
| m70_bonus | 8fd91316 | 576356352 |

Checks: `reach_incursion_kit.py --check-built` ALL OK (all 34 resident in every zone set of all
ten); map_overlap_check "AS A BASELINE: nothing speaks against it" on all ten;
marker_placement_audit --game reach: markers P1:1 P2:2 on all ten, weapons 21/22, equipment 6/6,
grenades 2/2 -- the one miss is the SAW, in m20's palette only (as before the build).
Not booted. Still owed at patch time: teach kept weapons, Engineer airborne positions,
faction teams 5 / 6 / 7.

## ENHANCER WIRING (user, 2026-12-31)
**Decisions:** "Ladder looks good" -- the §4 drafts with the census corrections are signed off
(Halo 2 Drone = bugger on every rank; Halo 3 Drone minor | minor | major | major; ODST Drone
minor | major | captain | ultra, Hunter | Hunter | shielded | shielded; Reach Drone minor | major |
captain | ultra, Engineer and Hunter on every rank; Halo 4 Crawler pawn | prime | sniper | prime).
Headcounts: "have Pure forms always count 1.5 and the infection form count as before (not 1:1)"
-- Flood pure forms 1.5 both ways (not only arriving); infection 0.2 and carrier 0.5 as Halo 1;
Drone / Crawler 0.75 arriving, Knight 1.25 as proposed. Order: "Start as proposed with Halo 3,
ODST and then Reach. Halo 4 and 2 can wait for a moment."

**WIRING BUILT (2026-12-31, not booted):** `species_swap.py` (tool root) -- `apply(m, hp, game, cards)`
and `apply_factions(m, hp, game, factions)` for Halo 3, ODST and Reach, hooked into
`halo_patch.apply_run` beside Halo 1's (`elif` branches; same place in the patch order).
- Unit = the SQUAD; Halo 3 squads that share an array element form one group; ODST / Reach squads
  are single and a picked one gets private copies of every shared cell block / spawn block / cell
  array first (`Level.privatize`, `_h3_reserve`; ODST's tools store identical cell blocks once --
  sc120 had one group of 74 squads). A squad the map has no room for is reported and left.
- Team: Halo 3 / ODST Covenant 7 (Prophet; Elites sit on the allied 3), Flood 4, Sentinel 5,
  Insurrection's rebels 6; Reach Covenant 3, rebels 6. A faction team the level allies with the
  player (Halo 3's Sentinels on The Covenant) falls back to a spare team.
- Weapons kept and taught (`h3_enemy_weapons.teach`, `lost` pairs draw instead); melee only for
  its own species; unarmed families: Hunter, infection, carrier, pure forms, Sentinel, Engineer.
- Sentinels brought in (Halo 3 / ODST): Movement Flags bit 15 + sentinel_gun range 20 / 6-14.
- Cards: Grunt / Jackal / Elite / Hunter / Human (Friend) Incursion + Halo 3 + Reach; Sentinel /
  Flood Infection / Flood Combat + Halo 3 (ODST inherits Halo 3's cards); NEW Brute and Drone
  (Halo 3, Reach), Flood Pure (Halo 3), Skirmisher (Reach). Skulls: The Flood and Guardians of the
  Galaxy + Halo 3; The Great Journey and Insurrection + Halo 3 + Reach. Score category 'ranks'.
- Enhancer: `swapped_in_enemies` / `swapped_in_friends` / `vanished_enemies` answer for the
  wired games (`SWAP_GAMES`, `faction_types(game)` = species_swap.FACTION_TYPES), a card counting
  only in the games it is offered in.
- Checks: all cards and every skull dry-run on all 28 levels without a crash; patched copies of
  010 / 100 / sc120 saved and read back -- no overlapping blocks (map_overlap_check), every unit's
  character in the palette. Validator: only the known Halo 2 Flamethrower line.
- NOT YET: the Reach Engineer card (its squads need airborne firing positions written at patch
  time, test B's half-lift); Betrayal / Schism's "turns somebody" view (review N5) still reads the
  faction skulls for Halo 1 only; the allied Elite-bodied units that do not follow (Halo 3 test A/B);
  a test boot.

**HALO 3 WIRING TEST DEPLOYED (2026-12-31, Sierra 117, md5 ae802e4b):** `incursion_cards_test.py
010_jungle cards` -- the real species_swap pass on the E: baseline with five cards at 0.15 each: Brute
45, Drone 43, Sentinel 43, Flood Pure 43 (team 4; counts x2/3 for the 1.5 headcount), Human 13 (5
squads turned into allied Marines, team 2); kept weapons taught (Brute Shot to Jackals and Marines);
Sentinel bit 15 + sentinel_gun range; god shield, run x2, SMG cheat at the markers. Live kept as
010_jungle.map.pre_cards (`incursion_cards_test.cmd restore halo3 010_jungle`). Questions: do the
converted squads spawn armed and fight; do Brutes / Drones / pure forms / Sentinels / Marines appear
where the level's Covenant stood; do the allied Marines stay on your side; does anything crash.

**HALO 3 WIRING TEST RESULT (user, 2026-12-31): "Starts and plays, found all the species."** Sierra
117 restored (md5 86f91101 = baseline), the test map deleted.

**ODST WIRING TEST DEPLOYED (2026-12-31, Kizingo Boulevard sc120, md5 5a8c7395):**
`incursion_cards_test.py sc120 odst` -- the species no ODST level fields, 0.08 each: Hunter 32, Elite
30, Sentinel 31, Flood Combat 33, Flood Infection 19 (sc120 has 27 eligible groups; 0.15 each used
them up by the third card); every picked squad privatized first; nothing needed teaching; Sentinel
bit 15 + range; god shield, run x2, the Magnum x1000 PLACED at the markers (no profile write). Live
kept as sc120.map.pre_cards (it was not the E: baseline: an enhancer-patched map) --
`incursion_cards_test.cmd restore halo3odst sc120`.

**ODST WIRING TEST RESULT (user, 2026-12-31):** "All enemies spawn and work otherwise" -- but the
Sentinels fired the replaced units' weapons (Halo 3's fired their beams) and the Hunters carried them.
CAUSE: a cell's weapon list is one array for all its Character Type entries, and the writer cleared it
only when every entry became the SAME character -- a Hunter squad mixes Hunter / shielded Hunter, a
Sentinel squad aggressor / major / captain; and units planned by an earlier card were looked up by
object identity after `refresh` (another dict), so they counted with their old species. FIX: the list
is judged by the FAMILIES its users end up as (all unarmed -> -1; an armed draw -> all of that family),
units matched by address. Read back on sc120: Hunter 8 / Sentinel 8 cells unarmed, Elite / Flood combat
armed; Reach m20 Hunter 9 unarmed, Brute / Drone / Skirmisher / Human armed. Halo 3 writes each
fire-team / location field on its own and was not touched by it. TEST MAP REDEPLOYED, md5 48c44e11.

**CORRECTION (user, 2026-12-31): "Sentinel should use the weapons inherited, that was the correct
behavior. H3 was the wrong one."** Sentinels are no longer an unarmed family: they keep the replaced
unit's weapon (one with nothing to keep gets -1, its own beam). Unarmed: Hunter, Flood infection /
carrier / pure forms, Engineer. Also fixed in Halo 3: starting locations that inherit a converted
fire-team's character but name their own weapon kept it (6 Hunter, 5 pure-form locations on 010) --
they are cleared to inherit now. Read back: 010 Hunter / pure forms unarmed everywhere, Sentinels and
Brutes armed; sc120 Sentinel cells armed, Hunter cells unarmed. ODST test map rebuilt and redeployed.

**ODST WIRING TEST PASSED (user, 2026-12-31: "Yes, both right" -- Sentinels armed with the inherited
weapons, Hunters unarmed).** Kizingo Boulevard restored (md5 f4f0cc6e, the patched live map it was).

**REACH ENGINEER CARD (2026-12-31):** `species_swap.reach_engineer_air` -- for every squad converted to
Engineers, every second GROUND firing position of each area in the squad's Initial Zone (squad +0x28)
becomes airborne (z + 3, flags 0 with bit 8 kept, surface -1), test B's half-lift; no block grows.
'Engineer Incursion' (Reach only, score category 'ranks').

**REACH WIRING TEST DEPLOYED (2026-12-31, ONI Sword Base m20, md5 2e9e19bf):** `incursion_cards_test.py
m20 reach` -- 0.06 each (m20 has 19 eligible groups): Hunter 13, Brute 13, Skirmisher 12, Drone 12,
Engineer 14 (zones_courtyard 313 / 653 and zones_valley 128 / 273 positions lifted), Human 13 (4
squads turned allied Troopers, team 2); Brutes taught needler / plasma pistol / plasma rifle (held as
the assault rifle); god shield, run x2, the Magnum x1000 at the markers. Live kept as
m20.map.pre_cards (= the E: baseline) -- `incursion_cards_test.cmd restore haloreach m20`.

**REACH TEST ON SWORD BASE (user, 2026-12-31):** "Hunter, Brute, Engineer and Human pass. I haven't seen
Skirmisher or Drones yet. I passed a section twice and got one shot by an unknown source. We also need
to stage it on a different Reach map." Read on the test map: no squad carried the cheat Magnum (the
x1000 weapon) -- not the one-shot; the Drones (sq_intro_cov_2) started beside the Engineers that were
seen, the Skirmishers inside Sword Base (zone 4). m20 restored (= baseline), test map deleted.

**REACH TEST ON THE PACKAGE DEPLOYED (2026-12-31, m60, md5 of the build below):** the level fields no
Brute, Drone or Hunter of its own and 4 Skirmishers. 0.08 each: Hunter 25, Brute 25, Skirmisher 23,
Drone 22, Engineer 23 (six zones half-lifted, zn_ice_cave 838 / 1723), Human 19; taught needler /
plasma pistol / plasma rifle (held as the AR), flak cannon (as the DMR), needle rifle (as the plasma
rifle); god shield, run x2, the DMR x1000 at the markers. Live kept as m60.map.pre_cards (= baseline
17f780a6) -- `incursion_cards_test.cmd restore haloreach m60`.

**REACH WIRING TEST PASSED (user, 2026-12-31: "All species found and working as intended.").** The
Package restored (md5 17f780a6 = baseline), test map deleted; no test copy is live in any game.
**The Incursion cards are CONFIRMED in Halo 3, ODST and Reach.** Not yet booted: the faction skulls of
these games (`incursion_cards_test.py <level> factions`); still open: the Betrayal / Schism
"turns somebody" view (review N5) reads faction skulls for Halo 1 only; allied Elite-bodied units not
following (Halo 3 tests A / B); Halo 4 and Halo 2 (rebuilds first).

**FACTION SKULL TESTS DEPLOYED (user, 2026-12-31: "Stage the skull test"), one level per game, none of
them a level an earlier wiring test used** (`incursion_cards_test.py <level> <variant>`):
- Halo 3, Crow's Nest (020_base, md5 fd7c1455): The Flood + Guardians of the Galaxy -- enemies 37
  groups Flood (team 4) / 44 Sentinel (team 5), allies 21 Flood / 16 Sentinel (team 2, still allied);
  40 groups left alone (vehicles, seats, bosses, story characters); Sentinel bit 15 + range.
- ODST, Tayari Plaza (sc100, md5 4ff06569): The Flood + Insurrection -- enemies 18 groups Flood / 13
  hostile Marines (team 6); 1 allied group Flood (team 2); the Marines already are Insurrection's.
- Reach, Tip of the Spear (m35, md5 3c2f2b9c): The Great Journey + Insurrection -- the Great Journey's
  enemy half is Covenant already (nothing to do), Insurrection makes 34 groups hostile Troopers (team 6,
  fights the Covenant and the player); 2 allied groups Covenant (team 2); 62 groups left alone.
God shield, run x2, cheat at the markers in each (SMG / Magnum / sniper rifle). Live maps kept as
<level>.map.pre_cards (020 and m35 = their baselines; sc100 an enhancer-patched map) --
`incursion_cards_test.cmd restore halo3 020_base`, `... halo3odst sc100`, `... haloreach m35`.

**FACTION SKULL TEST RESULTS (user, 2026-12-31):**
- Halo 3, Crow's Nest: "In the Hangar were only 2 Carrier forms, no allies. The event wouldn't progress,
  so this is currently a softlock." Infection forms and Sentinels as allies, Sentinels as enemies; no
  combat forms met. CAUSE (020_base_mission.hsc): the Hangar ends with `hangar_a_pelican_load` (a command
  script: cs_go_to_vehicle / vehicle_test_seat) on `players_marines`, and waits until every living one
  sits in the Pelican; hangar_a_hum_init01/02 join that group by `ai_migrate` at run time -- turned into
  infection forms and Sentinels they can never board. FIX: `seated_names` -- the compiled scripts' squad
  / group names in a call naming a vehicle or an animation, the ai of every command script holding one,
  and (fixed point) every name ai_migrate moves into one of those -- are left alone, both sides (020: 137
  names; the Hangar's Marines kept).
- ODST, Tayari Plaza: Flood forms and Marines work; "Killing new marines gives no points, neither
  negative nor positive. The allied Marine still cost points." "Approaching the zone, where the first door
  is locked, crashes the game (tried 3 times)." CRASH: two dumps (13:02, 13:10) at halo3odst.dll+39acd5,
  a read of address -1 in the AI's walk over a unit's weapon slots (unit +0x276 / +0x27c) -- an actor
  without a body. CAUSE: Insurrection's rank 3-4 target `marine_odst` is in sc100's character palette and
  loaded by NO zone set (h100, sc100-sc150 alike; l200 / l300 load it). FIX: `Level.resident` -- a target
  must be loaded in EVERY zone set (species_census.Residency), else the next entry / rank. Every other
  ladder character is loaded everywhere in all 28 levels. POINTS: scoredb.xml scores a kill by the dead
  unit's metagame type; the Marine type carries the betrayal penalty (-50 / -100) and a hostile Marine
  scores nothing -- not a map fault, the same for Betrayal's hostile humans today: a question for the user.
- Reach, Tip of the Spear: "Seems to work the best." At the very end of the spire a single Marine had
  no weapon. CAUSE: `sq_spire_engineer`'s cell has an EMPTY weapon list (Engineers and Hunters carry
  none), so the Troopers it turned into had nothing to keep or draw into. FIX: `_give_cell_weapon` -- a
  one-element list (an element of the map's own copied, the drawn weapon in it). Also: an Engineer squad
  with no Initial Zone (-1, m35) takes the zone of the firing positions nearest its spawn points.
- Desk: all 28 levels swept again (cards + every skull), no crash; the three test maps rebuilt with the
  fixes and REDEPLOYED (020 md5 74c8162b, sc100 cd93fb4a, m35 fe8e70e3; the saved live maps unchanged).

**FACTION SKULL RETEST (user, 2027-01-01):**
- Halo 3, Crow's Nest: "The Softlock persists. The Marine's not evacing was not the problem, the softlock
  happens before that. When I enter the hangar, there are only two Flood Carrier present. Killing them
  does not proceed the script, where Phantom should show up." The Phantom wave waits on
  `(ai_living_count hangar_a_cov_assaulting) < 1`; that group = top01 (Jackals -> 2 carriers, seen) +
  init_left / init_right (Grunts -> infection forms, fire-team count 2 -> 10 from 4 starting locations,
  none seen). Reading: the infection forms past the locations never came and kept the group alive.
  FIX: a Halo 3 fire-team turned into infection forms is capped at its starting locations (here 4).
- ODST, Tayari Plaza: "Crashed again at the same spot" -- a fourth dump, same halo3odst.dll+39acd5. Every
  character and body the test uses is loaded in all 5 zone sets, and only 61 actors more are placed, so
  neither residency nor numbers. The squad at the start, Training01_Marines01 (the allies The Flood made
  infection forms), is cast by the level's dialogue (`vs_cast Training01_Marines01/actor ... "SC100_0060"`)
  and handled as units (`units_set_current_vitality (ai_actors Training01_Marines01)`); an infection form
  is a creature, no unit. FIXES: squads named by vs_* / unit_* / units_* calls keep their species
  (UNIT_CALLS, added to seated_names); allies under The Flood take combat forms, never infection forms or
  carriers. sc100: the start's Marines now stay Marines.
- Reach, Tip of the Spear: the same unarmed Trooper, beside a Grunt (user: "That's a grunt in the
  screenshot"). It is `sq_spire_engineer`'s SPAWN POINT: character -1 (from the cell) and weapon -1 --
  the Engineer's "none"; the pass skipped spawn points that inherit their character. FIX: such a spawn
  point in a converted squad follows the squad's new species for its own weapon (drawn where it had
  none, none for an unarmed species, no melee weapon the species does not own): the spire's engineer,
  grunt_04_left and elite_01 (was an Energy Sword) spawn points now hold an Assault Rifle.
- Side effect: seated_names on 020 grew from 137 to 606 names (unit_* calls); the skulls still turn 39 +
  39 enemy groups (44 Flood / 40 Sentinel units), allies 6 + 3.
- The three test maps rebuilt and REDEPLOYED (020 md5 18a338ea, sc100 16a0c763, m35 c446c92c).

**SECOND RETEST (user, 2027-01-01):** "Reach is fixed." Halo 3: "Not fixed. The last fix is not
necessary to this extent. In the hangar, 2 additional enemy Sentinel plus the allied humans spawned.
I'd say this is still not the right way though - I prefer the humans being replaced. The softlock can be
fixed in a different way. We had a similar situation in ODST before and simply added a timeout that
would start the next event in sequence." ODST: "Still crashes at the same spot" -- but the last recorded
MCC crash is 14:08 and the current sc100 test map went live at 14:25; the user is replaying it.
CHANGES: `seated_names` narrowed back to calls naming a squad directly (vehicle / animation) -- no
command scripts, no ai_migrate; UNIT_CALLS (vs_ / unit_ / units_) now only keep a squad from becoming
INFECTION FORMS; the Halo 3 infection cap is gone; NEW `wait_timeouts` (odst_scripts.hunter_gate_timeouts'
surgery, generalised): every sleep_until whose condition counts a converted squad or one of its groups
gets a 120 s time limit ((c i) -> (c i 3600 ticks); (c) -> (c 1 3600)). 020: 37 waits timed, among them
the Hangar's Phantom wave (hangar_a_cov_assaulting), the three hangar_a_cov waits and the Pelican
boarding (players_marines); the Hangar's Marines are replaced again (players_marines -> Flood combat).
020 test map redeployed (md5 c533a3bb); no overlapping blocks.
- ODST replay on the 14:25 map (user: "Crash should be in."): 18:54, the same halo3odst.dll+39acd5 --
  so the start's Marines were not it. The dump: r10 = 0x3f425153bf3f8f52 (two floats) -- the object
  looked up for the actor's unit was NONE, read past the table. Training03 (where the crash happens)
  holds hostile Marines (Insurrection, from Jackal / Grunt squads) and Carriers (The Flood, from
  Jackals); Carriers and infection forms ran without a crash in the ODST card test, hostile humans were
  never fielded in ODST, and sc100 switches the Marines' player dialogue on. DECIDING TEST DEPLOYED:
  `incursion_cards_test.py sc100 skulls_odst_human` -- Insurrection ALONE (31 groups hostile Marines,
  17 waits timed), md5 c36a367e. Crash -> hostile Marines; none -> the Flood side.

**THIRD RETEST (user, 2027-01-01):** Halo 3: "Timeout did not work. How is it activated anyways? And I
have a new lead: The Pelican, that are supposed to leave at the end of the hangar defend, are not
there." ODST (Insurrection alone): "Crashes earlier now, after the first crossing where I pass the
vanilla human talking." Read:
- ODST dump 19:07: a call to address 0, stack through halo3odst.dll 0x11b000-0x125000 -- the HaloScript
  runtime (its strings: "hs runtime globals", "det hs thread", ...); the 39acd5 crash's stack runs
  through it too (a script call into the AI code). Insurrection alone crashes earlier (more hostile
  Marines sooner: Training02_Squad02 / 03 are placed right after the first Marine's dialogue) -> the
  hostile Marines are the cause in ODST. Only the Brute Shot needed teaching there. Halo 3's and Reach's
  hostile humans kept Covenant weapons without harm, ODST's Betrayal Marines (human weapons) too.
  TEST: HUMAN_DRAW_GAMES = ODST -- converted humans draw human weapons only (HUMAN_WEAPONS; sc100: 85
  Assault Rifle, 39 silenced SMG, 19 Automag), deployed (md5 d880cf69).
- Halo 3: every vehicle squad of the Hangar (hangar_a_pelican, the Phantom pilots, the drops) is
  untouched, and the Pelican / Phantom are resident in the same zone sets as before the kit rebuild.
  The Pelican and Phantoms are placed by `020_04_Covenant_Phantom_Attack`, woken right after the Hangar
  squads -- seeing neither points at that script not running. The rebuilt 020 (2026-12-19, scripts
  compiled from the H3EK sources) was never played to the Hangar. TEST: the live 020 is back on its
  BASELINE (md5 510df546) -- do the Pelicans and Phantoms come without any Incursion? The timeout: a third
  argument of the wait itself, (sleep_until condition interval timeout); only waits counting converted
  squads got one -- not `(sleep_until Phantom_Ready)`, which the Phantom's own flight sets.

**FOURTH RETEST (user, 2027-01-01):** "Halo 3: Pelican and Phantoms are back in the hangar" (the BASELINE)
-- so the pass broke the Hangar. "ODST: Crashes at the same place as the last boot" (human weapons).
READ: the ODST dumps split in two by build -- the 39acd5 crashes (12-31 13:02 / 13:10, 01-01 14:08 / 18:54)
all came from builds WITHOUT wait_timeouts; the 19:07 / 19:24 crashes (call to address 0) from builds
WITH them, at halo3odst.dll+1248f6 = the script engine's TYPE-CONVERSION table (index from*0x55+to,
an empty entry called). The missing Pelican also came with the timeouts. The inserted nodes took the
LOWEST free slots (slot 0 and holes inside the used range) and a salt computed from the FIRST used node
-- native salts form several groups with 0x8000 set (deltas 25460 / 58227 / 58229). FIX: new nodes go
into the unused TAIL (past the last used node, highest first) with the last used node's salt pattern,
high bit set (020: 54 tail nodes 50275-50328, slot 0 empty). ODST's human-weapons rule withdrawn
(HUMAN_DRAW_GAMES empty: it crashed with human weapons too). Teaching and residency ruled out for the
Pelican (no teaching on 020; Pelican / Phantom resident as before the rebuild).
TESTS DEPLOYED: 020 The Flood + Guardians with the corrected timeouts (md5 281d26f5); sc100 Insurrection
ALONE with NO script edit (`--no-timeouts`, md5 f2442e16) -- does a hostile-Marine build without
timeouts crash (then 39acd5 is the hostile Marines) or not (then the 39acd5 came from the Flood side)?

**FIFTH RETEST (user, 2027-01-01):** Halo 3 (tail timeouts): "No Pelican or Phantom present. Timeout
doesn't work." ODST (Insurrection alone, NO script edit): "No crash at the first talking marine and I
was able to open the door, where it crashed before. I was able to finish the level." READ:
- Hostile Marines are fine in ODST; the null-call crash was the script edit; the 39acd5 crash came from
  the Flood side. An infection form is a SWARM character (char Creature ref +0x24 -- the plugin: "for
  swarm characters ONLY" -- no Unit): its actor has no unit, and the Flood skull put them into squads
  with units (a Brute Captain squad -> combat forms + infection forms): an AI reading the weapons of a
  squad member with no unit = 39acd5.
- The engine takes no new script nodes (both the hole / slot 0 and the tail version broke Crow's Nest's
  Phantom script): WAIT_TIMEOUTS off. The ODST option softlock_l300 (odst_scripts.hunter_gate_timeouts)
  inserts nodes the same way -- suspect, unchanged here.
CHANGES: (1) a squad never mixes infection forms with other units -- its infection units become one
carrier each; (2) `counted_names`: a squad / group a sleep_until condition counts (COUNT_CALLS) never
becomes infection forms -- `no_infection` swaps each infection entry for one carrier (020: the Hangar's
hangar_a_cov_assaulting squads -> carriers, 2 each). No squad mixes infection forms on 020 or sc100.
TESTS DEPLOYED: 020 The Flood + Guardians, no script edit (md5 e2b86778); sc100 The Flood + Insurrection,
no script edit (md5 7f77d469) -- the combination that crashed.

**SIXTH RETEST (user, 2027-01-01):** Halo 3: "Hangar event plays out now, the Flood Combat forms replacing
the humans did not evacuate, but the script moved on, so I was no longer locked. The next softlock was
then immediately after at a closed door, where I would need to fight off a swarm of drones." ODST:
"Crashes right after the first door." READ: the Drone squads (evac_hangar_cov_buggers 16, the sewer
swarms, bugger_squad01-05) had become carriers (The Flood) or Sentinels -- ground units on the Drones'
airborne starting locations. ODST 20:13, 39acd5 again: the first door starts Training 4, whose script
runs `ai_magically_see Training04_Marines01 Training04_Group` (both ways) -- Training04_Squad12 in that
group had become infection forms (swarm actors, no unit). FIXES: SWARM_SAFE_CALLS -- a squad named in any
script call but placing, counting, objectives and removal never becomes infection forms (carriers
instead); FLYERS (Drone, Sentinel, Engineer) -- a flyer's unit only becomes another flyer, else it stays;
ground cards skip flyer squads. 020: Drone squads stay Drones in The Flood's share, Sentinels in the
Guardians'; sc100: no infection squad left (Training04_Squad12 -> carriers). Both redeployed.

**SEVENTH RETEST (user, 2027-01-02):** Halo 3: "I heard the Drones for a moment, but they didn't properly
spawn in. Possibly, the one human a Drone kills scripted is necessary." ODST: "Crash before the door."
READ: 020VB_BUGGER_V_MARINE casts a Marine of bugger_intro_hum01 and a Drone of bugger_squad00
(`vs_cast`) and animates the ROLES (vs_custom_animation ... 0x0vc_bugger_pickup_marine) -- the Marine
squad had been converted. ODST 07:58, 39acd5 (reading 0x276 of a NULL unit): no infection squad left
on sc100, but carriers -- a carrier bursts into infection forms that join its squad. FIXES:
`vignette_casts` -- the squads a script casts while it also plays a custom animation keep their species;
SWARM = infection + carrier: a squad the scripts use beyond SWARM_SAFE_CALLS, and a squad mixing swarm
with units, takes Flood combat forms instead (`no_swarm`); counted squads still take carriers. 020:
bugger_intro_hum01 and bugger_squad00 unchanged; neither map has a swarm squad that is mixed or
script-used (sc100: four pure carrier squads in Training 3). Both redeployed.

**EIGHTH RETEST (user, 2027-01-02):** "Halo 3: The drone softlock is fixed. And no other softlocks after
that." -- CROW'S NEST PASSES with The Flood + Guardians of the Galaxy (020 restored = baseline 510df546,
test map deleted). "ODST: Crash as I was opening the first door." (08:34, 39acd5) -- the only swarm left
were four pure carrier squads in Training 3, named by safe calls only. TEST: NO_SWARM_GAMES = ODST -- no
ODST squad becomes infection forms or carriers (Flood combat forms instead); sc100 The Flood +
Insurrection redeployed with no swarm at all (md5 e059eae0). Plays through -> ODST's Flood is combat /
pure forms only and the Flood Infection card leaves ODST; still crashes -> another Flood-side cause.

**NINTH RETEST (user, 2027-01-02): "Plays from start to finish now."** -- Tayari Plaza with The Flood +
Insurrection and NO swarm squad (NO_SWARM_GAMES = ODST) plays through. The user asked whether the
script calls could be skipped instead. READ: the crash stack runs main loop -> AI update (0x5e61b4 /
0x5e7974) -> the script engine's `begin` (0x120ed0, found by its function table: 'begin',
'<expression(s)>') -> an AI function -> the unit read: an ACTOR running a COMMAND SCRIPT by itself, not
a level-script call on a named squad. sc100's command scripts: cs_grunt_shooting (cs_shoot_point at the
pod -- shooting needs a unit with a weapon) is named by no level script; no cell (+0x6C), patrol point
(+0x34), spawn point, formation or objective task links it (the only linked command scripts are
Firefight's objective roles). Not pinned down further. Halo 3 fields swarm fine under the rules
(SWARM_SAFE_CALLS, mixed squads, counted squads, flyers, vignette casts).

**ODST HUNT (user, 2027-01-02): "Let's hunt for the likely suspect, the Grunts shooting at the pod for
now and any other if it comes up. Can we convert only these?"** FOUND: cs_grunt_shooting is the
PLACEMENT SCRIPT of the spawn points of training05_squad01-03 (Single Locations +0x58 name / +0x78
index; the element also holds "Swarm Count" +0x40) -- an actor runs it by itself, so no level script
names it. Every placement script on sc100: training05_squad01-03 cs_grunt_shooting, training05_squad04
cs_phantom01, training05_squad05 cs_banshee01 / 02, training02_phantom cs_tranining02_phantom01,
female_marine01 cs_040_init, Firefight's cs_sur_*. Training 5 is placed at the END of the level (enc_
training05), so it cannot be the earlier crashes; those came with carriers in Training 3, whose names
only reach safe calls -- a second suspect (the engine's own handling of the swarm, e.g. the objective).
Task conditions (sc100_fragments) evaluated by the AI also run through `begin`: enc_training02_alert
asks (ai_combat_status Training02_Group) -- outside SWARM_SAFE_CALLS, so already protected.
TEST DEPLOYED: `incursion_cards_test.py sc100 hunt` -- ONLY training05_squad01-03 become infection forms
(x5 a cell, team Flood, placement script kept), everything else native, no script edit.
- HUNT RESULT (user, 2027-01-02): "Game did not crash." -- the pod Grunts as infection forms running
  cs_grunt_shooting are NOT the cause. "I found two hunter after the second big door. They looked like
  they opened the door before I got there": vanilla -- enc_training04_reinforcements02 places
  Training04_Squad13 / 14 (the Hunters) and opens hub_door_080_02 itself once Training04_Group is down to
  5 (7 on Heroic+) or the player enters enc_training04_vol04; every earlier test had converted them.
- HUNT 3 DEPLOYED (md5 9685315b): `incursion_cards_test.py sc100 hunt3` -- ONLY training03_squad03 / 06 /
  09 / 10 become carriers (team Flood), exactly the build that crashed at the first door (08:34),
  everything else native, no script edit.
