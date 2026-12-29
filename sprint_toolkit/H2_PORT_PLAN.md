# Halo 2: every missing weapon (plan, 2026-10-20)

The user's master list (`tool\Halo Weapons Spreadsheet (CE - Infinite).ods`, Sheet2, re-read
2026-10-20) marks **20 weapons missing from Halo 2**, plus the **Gravity Hammer** marked 'y'
(it exists, but only as Tartarus's; it needs work). Halo 1's port plan (H1_PORT_PLAN.md, all 25
done 2026-10-17) is the template; this file is its Halo 2 counterpart. Rules (user, 2026-10-20):

- **One weapon per session**, handed over with the prompt at the end of this file.
- **The PILOT = the Assault Rifle (Halo 3 source), run ALONE first**; then parallel sessions,
  scaled up slowly ("start with a single weapon and then slowly scale the parallel session
  number up").
- **Residency: every port in ALL 13 campaign levels, 01b_spacestation included** (its old test
  is backed up; 01b may be used for tests -- memory halo2-do-not-test-on-01b, LIFTED).
- A mechanic Halo 2 lacks is **APPROXIMATED, never skipped** (record what is lost).
- Each weapon's **YARDSTICK is decided WITH the user at its step 4a** (phase 0 only proposes).
- A finding from one port is an **OBSERVATION until a second port confirms it** (memory
  port-findings-are-observations).
- Tests in **CLASSIC** (a rebuilt Halo 2 map is a classic-side build; memory halo2-loose-tag-format).

Done before this plan: the **SAW** (Halo 4 source on the cut GPMG, 2026-09-23/24; PORTING.md
"## Halo 2"). Phase 0 (this setup) is **DONE (2026-10-20)**. **A1, the AR pilot, is DONE (2026-10-21)**:
read "A1: what the Assault Rifle taught" (end of this file) before A2.

**SAW: REWORKED, status 'done' again (2026-10-23/26)** -- rebuilt on the AR's recipe with Halo 4's
own first-person animations, nothing of the GPMG left (read "SAW rework: what it taught", end of this
file). It ships with the batched 13-level rebuild like the AR / Spike Rifle / Flamethrower. **Fire-rule re-balance REVERTED (user 2026-11-24:
'Revert the SAW damage change'):** a x 4/3 (7.5 -> 10, 2026-11-22, e480739) assumed Halo 4 fires its
20/s tag at 20/s; the all-games measurement (reports/rof_test.jsonl, 2026-11-23) shows every game fires by
the same 30 Hz reset rule, so Halo 4's own SAW fires 15/s too and 7.5 at 15/s already IS its damage per
second. Back to 7.5 / Balanced 7.125 (reports/h2_saw_5b.txt: Elite minor 1.27 s Default / 1.40 s Balanced). **Halo 2 Armed
cards**: their own session (0.5's split; the enhancer session owns the enhancer's files).

## Phase 0: DONE (2026-10-20)

What phase 0 set up, and how a weapon session uses it. Do not re-plan it; use it. The research
notes behind each section are kept in `sprint_toolkit\h2_phase0\` (fp_skeletons, ai_armed,
yardsticks -- each with its commands and scratch scripts).

### 0.1 Capacity + residency

**Halo 2's limits, read from tool.exe itself** (H2EK `tool.exe` is 32-bit; its tag block
definitions carry the maximum counts -- `scenario_weapon_block` and friends -- and its cache
build the size check):

| limit | value | where we are (13 levels) |
|---|---|---|
| tag data ("total tag size") | **NO cap for a campaign cache** -- tool's only check (`### TAG DATA SIZE EXCEEDS MAXIMUM FOR THIS CACHE FILE TYPE`, 0x6D4D4D) is armed with 0x3200000 = 50 MiB for one shared cache type only; campaign builds set -1 | 35.6 (08a) - 75.4 MiB (07a) |
| weapon PLACEMENTS per scenario | **128** (MAXIMUM_WEAPON_DATUMS_PER_SCENARIO) | **01b 128 = AT the cap**, 06a 121, 04a 109, 04b 88 ... 08b 30 |
| weapon PALETTE per scenario | 256 | 20 (04b, 08a) - 33 (01b) |
| equipment placements / palette | 256 / 256 | (not used by ports) |
| file size | not checked by tool; MCC loads 491-802 MiB maps today | 491 (08a) - 802 MiB (08b) |
| MCC runtime (tag memory, geometry / texture caches) | **BOOTED OK (user, 2026-10-20)**: 08b at 846 MiB and 07a at 796 MiB, each with 21 extra SAW-sized weapons resident, load and play (classic) | |

Per level (tool's own lines, the 2026-10-05 builds; `h2_size_test_map.py`'s parser):

| level | tags MiB | geometry | bitmaps | sounds | file MiB | placements | palette |
|---|---|---|---|---|---|---|---|
| 01b_spacestation | 46.5 | 59.1 | 99.1 | 329.4 | 647.6 | **128** | 33 |
| 03a_oldmombasa | 39.7 | 69.7 | 104.8 | 343.3 | 651.8 | 71 | 27 |
| 03b_newmombasa | 35.9 | 65.8 | 106.2 | 372.9 | 678.6 | 47 | 24 |
| 04a_gasgiant | 41.1 | 41.2 | 81.9 | 316.3 | 504.9 | 109 | 23 |
| 04b_floodlab | 39.7 | 59.2 | 81.5 | 388.2 | 602.0 | 88 | 20 |
| 05a_deltaapproach | 35.8 | 54.9 | 96.8 | 329.0 | 620.9 | 57 | 23 |
| 05b_deltatowers | 37.3 | 42.1 | 93.5 | 341.8 | 614.7 | 76 | 22 |
| 06a_sentinelwalls | 46.0 | 62.5 | 99.7 | 342.1 | 653.3 | 121 | 23 |
| 06b_floodzone | 46.0 | 62.2 | 96.8 | 379.3 | 652.0 | 43 | 22 |
| **07a_highcharity** | **75.4** | **80.1** | 99.8 | 393.1 | 751.6 | 38 | 23 |
| 07b_forerunnership | 42.9 | 44.3 | 84.9 | 337.7 | 534.5 | 49 | 22 |
| 08a_deltacliffs | 35.6 | 46.3 | 82.6 | 268.0 | 491.3 | 54 | 20 |
| **08b_deltacontrol** | 51.8 | 63.6 | 106.0 | **498.4** | **802.5** | 30 | 24 |

**RESIDENCY MECHANISM -- DECIDED AND PROVED: a PALETTE ENTRY in each level's
`scenario_weapons_resource`, NO placement.** Halo 2 splits placements out of the scenario into
resource tags tool stomps the scenario with, so the weapons resource is the authority (memory
halo2-loose-tag-format). Found on the way: someone (the 2026-10-01..04 Sapien work) already gave
EVERY level a palette entry + one not-automatic placement (flags 0x101) for every weapon in the
game -- the SAW and the GPMG included -- which is why the SAW is resident in all 13 shipped maps
(08b has no SAW starting profile and still carries it). Halo 1's "palette entry + one
resident-only placement" cannot scale here: 01b is AT tool's 128-placement cap. So the question
was whether a palette entry ALONE builds a weapon in -- Halo 1 never proved it (memory
h1-weapon-into-map, "unproven"). **Proved 2026-10-20** (`h2_size_test_map.py build --level 07a
--count 21`): 21 stand-in ports added to 07a's weapons palette with NO placement -> all 21 weapon
tags resident in the built map. The starting-profile route (the SAW's first test, h2_saw_place.py)
also pulls a weapon in, but profiles are the enhancer's (halo_patch arms profiles 0/1) and are
not "every level". The enhancer only needs the TAG resident: its Halo 2 placer
(`halo_patch._h2_place_at_markers` / `_h2_palette`) appends its own CACHE palette entry for any
resident weapon. `h2_port_residency.py <key> --write` adds the entry to all 13; `--check <maps>`
verifies built maps; `--show` lists palettes / placements.

**Stand-ins: the SAW, 21 times.** `h2_size_test_map.py make --count 21` copies the SAW's OWN 29
tags (weapon, model, 3 render models, collision, 3 bitmaps + 2 shaders, projectile, 2 damage
effects, firing effect, HUD + 5 HUD bitmaps, both species' FP graphs, 6 sounds; 11.2 MB of
source tags) under `objects\weapons\sz_NN\saw` etc. with same-length paths, each copy's
references checked through tool. **TRAP, measured: tool DE-DUPLICATES identical resource data.**
Byte-copies added 20.2 MiB of geometry + 34.1 MiB of bitmaps to tool's counts and only 0.3 MiB to
the file; one moved vertex / pixel per stand-in still left most of it shared (+17 MiB). So
`distinct` re-imports every stand-in from its own JMS (every vertex moved n/1000 of a unit) and
TIFFs (every pixel's low bits = n) -- the cost of real ports, nothing shared:

| level (21 distinct stand-ins, palette only) | tags MiB | geometry | bitmaps | sounds | file MiB | resident |
|---|---|---|---|---|---|---|
| 07a_highcharity (most tag data + geometry) | 75.4 -> 75.7 | 80.1 -> 100.3 | 99.8 -> 130.4 | 393.1 -> 398.5 | **751.6 -> 795.6** | 21 / 21 + SAW |
| 08b_deltacontrol (largest file) | 51.8 -> 52.1 | 63.6 -> 83.8 | 106.0 -> 136.6 | 498.4 -> 503.7 | **802.5 -> 846.4** | 21 / 21 + SAW |
| 01b_spacestation (128-placement cap) | 46.5 -> 46.7 | 59.1 -> 79.3 | 99.1 -> 129.7 | 329.4 -> 334.8 | **647.6 -> 691.6** | 21 / 21 + SAW |

**Per SAW-sized port: ~2.1 MiB of file** (44.0 MiB for 21 on all three), of which tag data is
only ~0.015 MiB; geometry ~1 MiB, bitmaps ~1.5 MiB counted. tool reported NO limit and NO error
on any of the builds (01b included, at 128 placements + 21 palette-only weapons; 01b's palette 54
of 256). **So capacity is not a concern on tool's side: all 21 fit in every level.** What stays
was MCC's RUNTIME -- **SETTLED (user's boot, 2026-10-20, classic): both size-test builds, the
live `08b_deltacontrol` at 846 MiB and `07a_highcharity` (High Charity, the Gravemind mission) at
796 MiB, each with 21 distinct SAW-sized stand-ins resident, "boot and play fine".** Both live maps
then restored from E:\HaloBackups\h2_port_test (h2_port_test_map --restore) and the 735 stand-in
files removed from the kit (`h2_size_test_map.py clean`; `make` + `distinct` rebuild them for a
later test); results per run in out\h2_size_test_runs.json.

### 0.2 Per-weapon configs: `sprint_toolkit/ports_h2/<key>.py`

One file per weapon, a dict `PORT` (docs in `ports_h2/__init__.py`). The SAW's eighteen
`h2_saw_*.py` steps are now **config-driven tools** reading their SECTION of a config; a session
edits only its weapon's file:

| section | step | tool (`python <tool> <key> ...`) |
|---|---|---|
| `geometry` | 1 | `h2_port_geometry.py` -- source mesh -> H2 JMS on the donor skeleton (+ `--render`); reader `h4_dump` (the SAW's); a Halo 3 / Reach reader is the wave pilot's to add |
| `textures` | 2 | `h2_port_textures.py` -- maps -> bitmaps (normal -> HEIGHT bump), seeded tags, shaders |
| `weapon` | 3 | `h2_port_weapon.py` -- clone + wire the own weapon / projectile / damage / firing effect |
| `numbers` | 4 | `h2_port_numbers.py` -- the source's own values (h2_tagfield) |
| `yardstick_fields` | 4b | the SAW's `h2_saw_yardstick.py` (one-time, guarded). NEW PORTS: clone the weapon from its YARDSTICK donor where the block shape allows (Halo 1's convention), so 4b mostly vanishes |
| `collision` | 5 | `h2_port_collision.py` -- the donor's authored hull scaled per axis |
| `meter` | 7 | `h2_port_meter.py` -- tick art (blue = the CELL's threshold), the HUD clone, the backpack icon |
| `hud_plate` | 7 | `h2_port_hud_plate.py` -- the symbol painted into the background plate |
| `reticle` | 7 | `h2_port_reticle.py` -- the source crosshair as its own one-image bitmap |
| `scope` | 7 | `h2_port_scope.py` -- blank scope widgets (a non-zooming port) |
| `glyph` | 8 | `h2_port_glyph.py` -- the pickup icon at the RESERVED codepoint, 8 fonts |
| `messages` | 8 | `h2_port_messages.py <key>` -- own lines (every language) + repoint, ANY prefix length |
| `animations` | 9 | `h2_port_animations.py` -- own FP graphs per species + their sounds |
| `retime` | 9 | `h2_anim_retime.py` (generic already; the config records the runs) |
| `sounds` | 10 | `h2_port_sounds.py` -- own sounds, classic Opus, volume marker, repoints |
| `residency` | - | `h2_port_residency.py` -- palette entry in all 13 levels |
| `test` | - | `h2_port_test_map.py` -- the dry test map (0.6) |
| `catalog` | - | `make_port_catalog_h2.py <key>` -- the 'Halo 2' catalog entry |
| `firing_profile` | 11 | the AI source (0.5) |
| `backup` | - | `port_backup.py --game h2` (derived from every config) |

Plus `order`, `wave`, `name` (the catalog's), `source`, `source_tag`, `status`, `reservations`,
`donor`, `yardstick`. `saw.py` is the complete example; the 21 others are STUBS (reservations,
the proposed donor, yardstick candidates, the AI source). `python -c "import ports_h2;
print(ports_h2.check_reservations())"` must print `[]`.
The old `h2_saw_*.py` names stay as thin wrappers (`h2_saw_textures.py` == `h2_port_textures.py
saw`); `h2_saw_messages.py` (the localization .bin blanking) is RETIRED -- `h2_port_messages.py`
replaced it on 2026-09-29 and the GPMG's lines were restored then; `h2_saw_place.py` is
superseded by `h2_port_test_map.py`; `h2_saw_group_fix.py` (a one-off built-map patch) is kept
for the record.

**THE MESSAGE-PREFIX TRAP IS GONE.** `h2_stringid.py` renames string ids of ANY length: a string
id field in an H2 loose tag holds a 24-bit string index in its low bytes and the LENGTH in its
high byte (`f9 0d 00 0b`), the strings pooled unterminated in field order; the tool rewrites the
length bytes + the pooled run and tool's export must read exactly the renamed fields changed.
Verified on gpmg.weapon copies: `gpmg -> ar2` (shorter), `gpmg -> incin2 -> gpmg` (longer, round
trip byte-identical). In game: not yet booted (the AR pilot's `ar2` is the first) -- an
observation until then; a same-length prefix still uses the in-place overwrite.

**PROOF (2026-10-20): the SAW regenerates from its config.** Step 1 alone first: `h2_port_geometry.py
saw` rewrote all three JMS (world, Chief FP, Dervish FP -- the Dervish nudge (0, 0, -0.75) recovered
from the shipped files, it was recorded nowhere) BYTE-IDENTICAL; `make_port_catalog_h2.py saw
--write` left weapon_ports_catalog.json BYTE-IDENTICAL. Then the whole pipeline,
`h2_port_tool_proof.py --tag sawp1` (log out\h2_proof_sawp1.log): the OLD h2_saw_*.py scripts and
the NEW tools each ran every step on the SAW from the same kit state -- geometry, `tool render` x3,
textures (decode + import + shaders), weapon, numbers, collision, meter + backpack, HUD plate,
reticle, scope, glyph (8 fonts), messages (all 9 languages + `new-strings`), animations, sounds (a
full re-import: rmtree, foley mixes, Opus, gain), catalog -- over 1,364 snapshotted H2EK files:
- **every file the Python steps write is BYTE-IDENTICAL** to what ships (weapon, projectile, damage
  effects, firing effect, HUD definition, both FP graphs, the six re-imported sounds, the fonts,
  hud_messages tag + every .txt, the catalog, every JMS and TIFF);
- **12 files differ, and only those `tool.exe` writes** (8 bitmap imports, 3 render models, the
  collision model) -- old vs new AND each against the shipped: TOOL'S RUN-TO-RUN NOISE, checked one
  by one with `h2_tool_noise_check.py` (regenerated again, kit copies compared through tool's own
  exports): every bitmap's PIXELS identical (export-bitmap-tga), every tag's XML identical apart from
  the import stamps (`import date`, `import time`, `modification date`); the bytes are the header
  checksum (0x28) and those stamps, and in a bitmap a stored pointer at its tail (Halo 1's
  `base_address` noise, the same thing);
- **the kit restored exactly**: pre vs end 0 added / 0 removed / 0 changed.
The old scripts' two expected failures, recorded: h2_saw_textures stops at its shader repoint (a
finished port has no turret path left to repoint -- the new tool checks first); the old catalog
writer looked for its table beside itself (the catalog proof above covers it). Not in the proof, by
design: `h2_anim_retime` (re-running it resamples an already-retimed graph through tool, which can
truncate a tag) and the one-time guarded `h2_saw_yardstick`.
The proof tool's later form (`--rev <commit>`: that commit's toolkit extracted and run against
today's) checked on commit 06d3c25: `--tag revchk --rev HEAD --steps weapon,numbers,messages,
animations,catalog` -> old vs new, pre vs new and pre vs end all 0 / 0 / 0.

### 0.8 Backup

`port_backup.py --game h2` now derives everything from the configs (each port's owned folders,
its HUD + HUD bitmaps + their TIFFs, all 13 weapons resources + scenarios, hud_messages tag + every
.txt, the eight fonts, the scripts incl. ports_h2/*.py): phase 0's ->
`F:\HaloPortBackups\2026-10-20_h2-port-phase0` (336 files, 237.6 MB). The proofs' pre-run kit
copies are on E: (`E:\HaloBackups\h2_proof_<tag>_pre`, ~300 MB each: delete old ones freely once a
later proof passed).

### 0.3 Reservations

Read from H2EK on 2026-10-20: `hud_messages` prefixes in use: ps pr bpr pp cc di be bs fc br nd
mp rl sg smg sn sen_b sen_g sen_n bo ob fl fg pg ovs atc gpmg ssmg saw2; the eight English HUD
fonts map U+E100..U+E13D (the SAW owns E13D) and U+E13E..U+E153 are free in all eight; no
`ui\hud\<key>`, HUD bitmap `<key>_*`, `sound\weapons\<key>_port` or weapon folder below exists
(only Bungie's `melee\gravity_hammer`, Tartarus's -- the hammer port gets its own folder).
Halo 2 needs NO sheet indices: a port's reticle, meter, plate, backpack and blank scope are its
OWN one-image bitmaps (the SAW's rule), so nothing in a shared sheet can move.

| # | weapon (catalog name) | config | msg prefix | glyph | weapon folder (objects\weapons\...) | HUD (`ui\hud\<key>`, bitmaps `<key>_*`) | sound folder |
|---|---|---|---|---|---|---|---|
| - | SAW | saw | saw2 | E13D | rifle\saw | saw / saw_* | sound\weapons\saw_port |
| A1 | Assault Rifle | assault_rifle | ar2 | E13E | rifle\assault_rifle | assault_rifle | assault_rifle_port |
| A2 | Spartan Laser | spartan_laser | spl2 | E13F | support_high\spartan_laser | spartan_laser | spartan_laser_port |
| A3 | Spike Rifle | brute_spiker | spk2 | E140 | rifle\spike_rifle | brute_spiker | brute_spiker_port |
| A4 | Mauler | brute_mauler | mau2 | E141 | pistol\excavator | brute_mauler | brute_mauler_port |
| A5 | Gravity Hammer | gravity_hammer | gh2 | E142 | melee\gravity_hammer_port | gravity_hammer | gravity_hammer_port |
| B1 | DMR | dmr | dmr2 | E143 | rifle\dmr | dmr | dmr_port |
| B2 | Needle Rifle | needle_rifle | nr2 | E144 | rifle\needle_rifle | needle_rifle | needle_rifle_port |
| B3 | Plasma Repeater | plasma_repeater | rp2 | E145 | rifle\plasma_repeater | plasma_repeater | plasma_repeater_port |
| B4 | Grenade Launcher | grenade_launcher | gl2 | E146 | rifle\grenade_launcher | grenade_launcher | grenade_launcher_port |
| B5 | Concussion Rifle | concussion_rifle | cr2 | E147 | rifle\concussion_rifle | concussion_rifle | concussion_rifle_port |
| B6 | Plasma Launcher | plasma_launcher | pl2 | E148 | support_high\plasma_launcher | plasma_launcher | plasma_launcher_port |
| B7 | Focus Rifle | focus_rifle | fo2 | E149 | rifle\focus_rifle | focus_rifle | focus_rifle_port |
| C1 | Storm Rifle | storm_rifle | st2 | E14A | rifle\storm_rifle | storm_rifle | storm_rifle_port |
| C2 | Suppressor | suppressor | su2 | E14B | rifle\suppressor | suppressor | suppressor_port |
| C3 | Boltshot | boltshot | bsh2 | E14C | pistol\boltshot | boltshot | boltshot_port |
| C4 | LightRifle | lightrifle | lr2 | E14D | rifle\light_rifle | lightrifle | lightrifle_port |
| C5 | Scattershot | scattershot | ss2 | E14E | rifle\scattershot | scattershot | scattershot_port |
| C6 | Binary Rifle | binary_rifle | bi2 | E14F | rifle\binary_rifle | binary_rifle | binary_rifle_port |
| C7 | Railgun | railgun | rg2 | E150 | support_high\railgun | railgun | railgun_port |
| C8 | Sticky Detonator | sticky_detonator | sd2 | E151 | pistol\sticky_detonator | sticky_detonator | sticky_detonator_port |
| C9 | Incineration Cannon | incineration_cannon | ic2 | E152 | support_high\incineration_cannon | incineration_cannon | incineration_cannon_port |

Each also reserves its effects folder (`effects\objects\weapons\<class>\<folder>`) and its FP
graph folder in BOTH species (`objects\characters\{masterchief,dervish}\fp\weapons\<class>\fp_<folder>`).
The third-person LABEL (`weapon name` / `weapon class`, which the characters' 3P graphs key on)
is not reserved: Halo 2 ports reuse a stock label (the SAW keeps the GPMG's `rifle` / `sr`);
teaching a NEW label to every 3P graph is the Halo 1 route and a pilot's decision.

### 0.4 Both first-person species: masterchief AND dervish (measured)

Every Halo 2 weapon names one FP MODEL and one FP GRAPH per species (PORTING "A weapon has one
first-person MODEL per species"). The arm skeletons, measured from Bungie's own JMS
(`tool extract-render-data`) and every kit's graphs (h2_phase0\h2_phase0_fp_skeletons.md):

| source | onto H2 masterchief (37 arm nodes) | onto H2 dervish (31: no middle finger) |
|---|---|---|
| **Halo 3** | **IDENTICAL** (37/37 names, parents, graph order; max 0.0002 units) -- copy node-for-node | **IDENTICAL** (H3 `dervish\fp\fp` and `elite\fp_arms` = H2's, 0.0000); H3 ships a dervish FP graph for 24 of 25 FP weapons (not fp_smg_silenced) -- copy node-for-node |
| **Reach** | same 37 nodes, bone lengths 0.0%, + 10 helpers (pedestal, aim_pitch, aim_yaw, humerus, radius, handguard); the model frame turned 90 deg about z; right-hand fingers 0.08-0.30 off | Reach `elite\fp\fp` = H2 dervish + the same 10; elite FP graphs for every Reach weapon -- copy by name below `base`, drop the helpers |
| **Halo 4** | different rig (80 nodes, bent rest pose, other bone axes; shoulders -25.0%, upper arm -10.7%, forearm +7.1%) -- IK RE-SOLVE (as Halo 1's C1) | NO elite FP in H4EK -- IK re-solve onto the 4-digit hand, or the SAW route (a donor's H2 dervish graph retimed) |

So: the arm chains of the two species are the same (shoulders +-9.399, upper arm 10.25, forearm
10.89 -- exactly Halo 1's numbers); only the hands differ, so finger animation is not transferable
between species. The weapon attaches through the GRAPH (`gun` = local root, child of `r_hand`),
not the `right_hand` marker. Weapon nodes map 1:1 by name (H2 JMS `frame gun`; graphs `gun`;
Reach/H4 `b_gun`); a port graph lists its source's weapon nodes (H3 AR adds `switch`). The
dervish arms JMS is version **8209** (h2_jms reads 8210 only). Open: whether the source streams use
H2's quaternion sign convention; how H2's tool imports source animations (JMA path untested); the
SAW route stays available for any port.

### 0.5 AI: Halo 2's firing data and the Armed cards

(h2_phase0\h2_phase0_ai_armed.md, with every offset.) **Halo 2 HAS a shared `ai\generic`
character** (`H2EK\tags\ai\generic.character`; elite, grunt, brute, jackal and marine name it as
parent). Firing data is looked up by the weapon's tag reference in two blocks: **Weapons
Properties** (char +0xCC, element 0xCC, weapon ref at +0x4: ranges, burst, special fire, drop,
accuracy per difficulty) and **Firing Pattern Properties** (char +0xD4, element 0x10, weapon at
+0x0; patterns at +0x8, 0x40 each, two per weapon; Weapon Damage Modifier at pattern +0x30). The
field names are Halo 3's, so a source entry copies across by name. Stock `ai\generic`: 40 weapons
properties, 38 firing patterns; **the SAW has none** (enemies have no firing data for it today).
Which weapon an enemy spawns with comes from the squad's weapon indices into the weapon palette.

**Source entries** (ai_firing_entry.py on 010_jungle / m10 / m020, re-checked): 20 of the 21 have
one (the H3 AR included; the Railgun under its campaign tag `storm_rail_gun_pve`); **only the
Sticky Detonator has none** -- its session picks a Halo 2 stand-in. Recorded per config
(`firing_profile`).

**The Armed cards are Halo 1-only today** (`halo_enhancer.armed_cards` / `_h1_enemy_weapons_spec`
return nothing for other games; `halo_patch.py:9872` gates on Halo 1; `ai_firing_profiles.json`
has only 'Halo 1'; `ai_firing_profile.py` writes Halo 1 actor variants only). Split of work:
- **a port session** can: append the port's entry to Halo 2's `ai\generic` (a new block-append
  tool for character tags -- the wave-A pilot or a dedicated session builds it, h2_loosetag's
  insert_element is the base), extend ai_firing_profile.py to a Halo 2 destination, write the
  catalog entry, check the enemies' 3P graphs cover the label;
- **the enhancer session ("Halo enhancer project")** must add: Halo 2 Armed cards + the enemy
  list, a patch pass rewriting squad / starting-location weapon indices by share (the
  Thunderstorm code `_TS_LAYOUT['Halo 2']` / `_TsWeapons` already does this shape), Balanced
  switching of the AI values, its catalog keys via port_catalog_keys.py. **Never edit the
  enhancer's files without telling that session.** Open: per-weapon vs per-block parent
  fallback; what an enemy does with a weapon its graph does not cover.

### 0.5b Armed (2026-10-20, the Armed-cards session)

- **Tool**: `ai_firing_profile.py --h2-port <key>` -> `h2_ai_firing.py` appends / replaces the
  port's Weapons Properties (loose elem 0xE0, root +0x144, chunk v1; refs at 0x4 / 0xD0, cache
  fields 0xC..0xBC at +8) and Firing Pattern Properties (elem 0x1C, root +0x150; path then a
  2 x 0x40 pattern chunk) elements in H2EK `ai\generic.character`, under the H2 kit lock,
  export-checked (others unchanged, the port's rows = values written). Values: the source's entry
  by name (both patterns), over a stock same-game `donor_weapon`; zeros copy; timid / aggressive
  ranges scaled from the donor by the normal-range move. Record `ai_firing_profiles.json['Halo 2']`.
  `h2_ai_firing.py --list | --show <weapon> | --remove <weapon>`. Stock tag: E:\HaloBackups\h2_ai_firing.
- **SAW written** (config firing_profile: Halo 4 storm_lmg on m020 over the H2 SMG): ranges 20 /
  5-15, both patterns tracking 0.9 -> 1.0, bursts 0.56-0.75 s every 0.75-2.25 s, WDM 0.75 (Halo
  4's), drop 0.4-0.8 loaded / no reserve. Every port session runs this at step 11 (donor_weapon
  is the session's choice -- usually the yardstick); the Sticky Detonator gives donor_weapon + set only.
- **In the built cache** (03a test build): the SAW's ai\generic entry is there with the written values.
- **Armed test**: `h2_port_test_map.py <key> --armed elite,grunt,jackal,brute [--share x] --stage`
  (h2_armed_test -> the enhancer's pass `h2_enemy_weapons.apply`, tool root; BALANCED rows).
  TEST 1 (user, 2026-10-20, 03a CLASSIC): **Elites and Jackals carry and fire the SAW; Grunts do
  NOT carry it** -- their graph has no 'rifle' class (any / missile / pistol / unarmed), so they
  spawn with the biped default (Halo 1's missing-label behaviour again).
- **The pass** (h2_enemy_weapons, every rule user-given and confirmed in game 2026-10-20/21): every
  unit of a carded type armed; TEACH (a mode lacking the weapon's class gets a donor class: Grunt
  missile then pistol, Jackal / Drone pistol -- else the unit refuses the weapon or drops it
  fleeing); Brutes on the Brute Shot set (a weapon type = support 'any'); Grunt half rate for
  two-handed non-heavy weapons; Jackals with two-handed weapons shieldless via the location's
  Actor Variant Name (not jackal_sniper: its style stopped them aiming); species skill (Grunt /
  Jackal own entries scaled from their own plasma pistol). WDM: default the source's (SAW 0.75),
  BALANCED x BALANCED_BASELINE Halo 2 damage 0.84 (0.63). Two-handed = not pistol, not dual-wield.
- **Tests**: 1-3 on 03a, 4-5 on 07a (Brutes + Drones; start squads replaced) -- PASSED 2026-10-21.
  Flee test: 03a, own squads (`--no-replace`), PASSED 2026-10-21. Hand-off sent to the enhancer session.
- **Enhancer side DONE** (the enhancer session, 5681e97 + 22a815f, 2026-10-21): Halo 2 Armed cards
  (Grunt, Jackal, Elite, Brute, Bugger, Flood Combat Form + Marine Ally), eligibility =
  h2_enemy_weapons.eligible_weapons(), apply_run gate after the skulls, Options -> Halo 2
  h2_enemy_weapon_cards (on) / h2_armed_all_weapons (off); the exe bundles ai_firing_profiles.json.
  Tested there in memory on 03a; not yet booted through the enhancer itself. Armed-test rules: start squads replaced,
  cheat Carbine x1000 + run x2, god shield, balanced (memory h2-armed-test-rules). EVERY test map
  (Armed or not) plays the port's BALANCED weapon numbers -- the catalog rows written the
  enhancer's way (h2_armed_test.port_balance); `--original` = the Balanced box off (user 2026-10-22).
- **Enhancer**: cards + patch-pass call + options = the enhancer session's; spec in
  `sprint_toolkit/H2_ARMED_HANDOFF.md`, handed over once the user confirms everything works.

### 0.6 Parallel machinery (H2EK)

- **THE H2 KIT LOCK** (`kit_lock.py`, kit='h2' -> `H2EK\.port_kit.lock`, token KIT_LOCK_TOKEN_H2,
  `python kit_lock.py --kit h2 status | run --owner X -- cmd | release --force`). Taken inside:
  h2_rebuild_all, h2_port_test_map (build / stage / restore), h2_size_test_map, h2_port_snapshot,
  h2_port_tool_proof, h2_port_residency --write. The SHARED RECORDS (weapon_ports_catalog.json,
  ai_firing_profiles.json, port_sounds) are one file for all games: their writers
  (make_port_catalog_h2 --write included) take the HALO 1 lock. Verified 2026-10-20: contention
  (B waited 9 s for A), child re-entry, the H1 lock independent. (39487c0)
- **SHARED H2 tags a port step writes** (one session at a time -- run them under `kit_lock.py
  --kit h2 run`): `hud_messages` (h2_port_messages --write), the eight fonts (h2_port_glyph
  --write), Bungie's HUD bitmap FOLDERS (`tool bitmaps <folder>` re-imports every bitmap in the
  folder: meters, backgrounds, crosshairs, scope_masks, new_hud), the 13 weapons resources
  (h2_port_residency --write).
- **THE TEST MAP, one level per session** -- `h2_port_test_map.py <key> --level <L> [--stage]`
  / `--restore <L>` / `--status`: the level's first two Player Starting Profiles armed with the
  port (or `--profiles`), the port's palette entry ensured, every OTHER port not 'done'
  NEUTRALISED in the temporary resource (its palette entry renamed to a stock weapon -- a broken
  in-progress port never fails your build), tool build -> `H2EK\h2_maps_win64_dx11\port_test\`,
  scenario + resource + the kit's own .map put back byte-identical; `--stage` backs the live map
  up to `E:\HaloBackups\h2_port_test` (never over its own staged copy) and records the OWNER in
  stage.json (another port's level is refused, --force overrides).
- **DONE-ONLY PROOFS** -- `h2_port_snapshot.py snap/backup/diff/restore` (SHA-1 of every H2EK file
  the pipeline writes; a port not 'done' and the size-test stand-ins are never hashed, backed up
  or restored) and `h2_port_tool_proof.py --tag X --rev <commit before the change> [--steps ...]` (the toolkit
  at --rev extracted to a temporary copy and run against today's, kit put back from the backup;
  the narrowed form = --steps naming the steps that use the changed tool). A proof holds the
  HALO 1 lock too, for its whole run, taken first (2026-10-22): it restores the shared records
  (catalog, AI profiles, fonts) at its end, and their writers take the Halo 1 lock -- with the H2
  lock alone the Spike Rifle's proof spk8 silently reverted the Flamethrower's catalog write. H1
  before H2 is the order ai_firing_profile nests them in; no holder waits H2 -> H1. Still: COMMIT
  a shared-record edit at once (a write lost to any restore is then one checkout away).
- **SHIPPING BUILDS LEAVE NON-DONE PORTS OUT** -- `h2_rebuild_all.py` holds the H2 lock, renames
  every not-done port's palette entry for a shipping build (put back after; `--no-ship` keeps
  them), and fails a level whose built map misses a done port's weapon tag.
- `h2_tagref.references` wrote ONE fixed temp XML (two sessions could read each other's export,
  and a failed export returned the previous tag's references): per-process and removed first
  since phase 0 (h2_tagfield already was). The HUD steps still use fixed %TEMP% names
  (`_h2meter`, `_ret_`, `_scope_hud.xml` ...): they are shared-folder steps anyway (rule 4).

### 0.7 Yardstick candidates (PROPOSALS -- the user picks at step 4a) and the waves

(h2_phase0\h2_phase0_yardsticks.md has the full tables: the 21 rows, Halo 2's stock weapons
with class / trigger / blocks, the donors.) The practical gate is the halo.json CARD list: a
yardstick needs a card in BOTH games. **New against Halo 1: Halo 2 has an SMG, a Battle Rifle,
a Brute Shot, a Carbine and a Beam Rifle, and Halo 4 has a carded BR, Carbine and Beam Rifle**,
so several ports get closer yardsticks than they had into Halo 1.

| # | weapon | provisional | alternatives | direct | step-5b peers (H2) |
|---|---|---|---|---|---|
| A1 | Assault Rifle | **SMG** (one hop: H3 SMG <-> H2 SMG) | Battle Rifle; Plasma Rifle | none | SMG, BR, Plasma Rifle, Brute Plasma Rifle, SAW |
| A2 | Spartan Laser | Rocket Launcher (H1 pick) | Beam Rifle; Sniper; Sentinel Beam | none | RL, Beam Rifle, Sniper, Fuel Rod |
| A3 | Spike Rifle | **SMG** (both dual-wield) | Needler; Plasma Rifle | none | SMG, Needler, Brute Plasma Rifle, Plasma Rifle |
| A4 | Mauler | Shotgun | Pistol | none | Shotgun, Sword, Magnum |
| A5 | Gravity Hammer | Energy Blade | H2's Tartarus hammer (a boss's numbers: show, do not default) | H2 hammer (Tartarus) | Sword, Shotgun |
| B1 | DMR | Sniper Rifle (H1 pick) | **BR via Halo 4** (2 hops, H4's scale); Pistol | none | BR, Magnum, Sniper, Carbine |
| B2 | Needle Rifle | Needler | Pistol; Sniper | none | Carbine, Needler, BR |
| B3 | Plasma Repeater | Plasma Rifle | Plasma Pistol | Elite (Plasma Rifle in both) | Plasma Rifle, Brute PR, SMG, Needler |
| B4 | Grenade Launcher | Frag Grenade + RL for the holes | RL; Fuel Rod | none | Brute Shot, RL, Fuel Rod |
| B5 | Concussion Rifle | Fuel Rod (both 5-round magazines in Reach and H2) | RL; Plasma Grenade | none | Fuel Rod, RL, Brute Shot |
| B6 | Plasma Launcher | Plasma Grenade + RL | Fuel Rod; RL | none | RL, Fuel Rod, Brute Shot |
| B7 | Focus Rifle | Plasma Rifle | Sentinel Beam via Halo 4; Sniper; Plasma Pistol | none | Sentinel Beam, Beam Rifle, Sniper |
| C1 | Storm Rifle | Plasma Pistol | Needler; Carbine (H4 storm_covenant_carbine); Sentinel Beam | none | Plasma Rifle, Brute PR, SMG, Needler |
| C2 | Suppressor | SMG via the SAW's chain (H4 AR > H3 AR, H3 SMG > H2 SMG) | Needler; Sentinel Beam | none | SMG, Plasma Rifle, Needler, SAW |
| C3 | Boltshot | Pistol (bolt) + Shotgun (blast) | Plasma Pistol | none | Magnum, Plasma Pistol, Shotgun, Mauler |
| C4 | LightRifle | **Battle Rifle** (one hop: H4 storm_br <-> H2 BR) | Pistol (H1 pick); Carbine; Sniper | none | BR, Carbine, Magnum, Sniper, DMR |
| C5 | Scattershot | Shotgun | Sword | none | Shotgun, Sword, Mauler |
| C6 | Binary Rifle | Sniper Rifle | Beam Rifle (heat: magazine ratios degenerate); RL | none | Sniper, Beam Rifle, Spartan Laser |
| C7 | Railgun | Rocket Launcher | Fuel Rod; Sniper; Beam Rifle | none | RL, Sniper, Fuel Rod, Spartan Laser |
| C8 | Sticky Detonator | Plasma Grenade + RL | RL; Fuel Rod | none | Brute Shot, RL, Fuel Rod |
| C9 | Incineration Cannon | Rocket Launcher | Fuel Rod | none | RL, Fuel Rod |

**Donors** (the Halo 2 tag a port's weapon is cloned from; each config's `donor`, proposed): the
same BLOCK SHAPE matters most (magazines 0/1, barrels 1/2 -- a block insert is the expensive byte
edit; trigger type, charge, heat, zoom and flags are plain fields). smg: AR, Spiker, Suppressor;
battle_rifle: DMR, LightRifle; shotgun: Mauler, Scattershot; plasma_rifle: Repeater, Storm Rifle;
plasma_pistol: Plasma Launcher, Boltshot (+ a magazine element); brute_shot: Grenade Launcher,
Sticky Detonator; rocket_launcher: Railgun, Incineration Cannon; one each: beam_rifle (Spartan
Laser), covenant_carbine (Needle Rifle), sentinel_aggressor_beam (Focus Rifle), flak_cannon
(Concussion Rifle), sniper_rifle (Binary Rifle), energy_blade (the hammer). Halo 2's triggers:
Spew, Latch, Latch-Autofire, Charge, Latch-Zoom, Latch-Rocketlauncher -- NOT spew-charge (Spartan
Laser), latch-tether (GL), double-latch-tether (Sticky), charge-with-magazine (Railgun): those four
are approximations to test. The Gravity Hammer "fix" is a FULL PORT: Halo 2's hammer tag is
Tartarus's stub (no triggers / FP model / anims / HUD / messages / player damage; his damage lives
in `tartarus_hammer_*`), so a NEW player tag goes beside it (cloned from energy_blade, Bungie's
H2 hammer model reusable, FP animations + damage from Halo 3) and Tartarus's stays untouched.

## The order

The pipeline decides it. **Halo 3's FP arms ARE Halo 2's for both species**, so wave A can
bring its source's own FP animations onto masterchief AND dervish (no retimed donor) -- that is
what the PILOT proves. Reach copies by name (wave B's pilot proves it); Halo 4 needs the arms
re-solved (wave C's pilot; the SAW route -- a donor's H2 graphs retimed -- is the fallback for
any port, the dervish especially).

### Wave A: Halo 3 source (5)

| # | weapon | new things it tests |
|---|---|---|
| A1 | **Assault Rifle** (PILOT, ALONE) | the Halo 3 source end to end: H3 render model -> H2 JMS, H3 FP animations onto BOTH species (node-for-node), an H3 FP graph in an H2 jmad, H3 sounds (FMOD) into H2, the length-aware message prefix (`ar2`) in game, palette-only residency in all 13 levels, the first port of the generalized tools |
| A2 | Spartan Laser | a charge-to-fire beam (Charge trigger, untested on a player weapon), battery + heat |
| A3 | Spike Rifle | dual wield (Halo 2 HAS it -- keep the flag), a slow projectile, blade melee |
| A4 | Mauler | pellets, one-handed + dual wield |
| A5 | Gravity Hammer | a new player tag beside Tartarus's, melee + energy per swing, the area blast |

### Wave B: Reach source (7), pilot DMR

B1 DMR (pilot: the Reach reader, copy-by-name arms, zoom), B2 Needle Rifle, B3 Plasma Repeater,
B4 Grenade Launcher, B5 Concussion Rifle, B6 Plasma Launcher, B7 Focus Rifle.

### Wave C: Halo 4 source (9), pilot Storm Rifle

C1 Storm Rifle (pilot: the IK re-solve for masterchief, the dervish route), C2 Suppressor,
C3 Boltshot, C4 LightRifle (latch-zoom secondary barrel: the scoped mode), C5 Scattershot,
C6 Binary Rifle, C7 Railgun, C8 Sticky Detonator (no AI entry), C9 Incineration Cannon.

## Definition of done, per weapon

All of PORTING.md's steps 1-11 (the Halo 2 section's pipeline), plus:
- **step 4a, the yardstick WITH THE USER** before any tag number is written (the ratio rule per
  value -- damage per round AND per second, rate, magazine / heat / battery, range, aim assist --
  for the provisional and its alternatives side by side, the time to kill each gives; the user
  picks; recorded in the config's `yardstick` and PORTING);
- **step 5b**: the step-5b peers compared with the balanced values the user picked (4a and 5b:
  `h2_role_compare.py <key> [--balanced]`, the config's candidates + peers);
- **the fire rule, after 4a**: `rof_balance_check.py` -- a port off by more than 5% records its k as
  `fire_rule_damage` (PORTING "Balance", THE FIRE RULE) before the catalog is written;
- **check 10, the muzzle flash, before boot 1**: `h2_effect_particles.py <key>` (port / donor /
  source first-person systems side by side);
- **both species**: an FP model + graph for masterchief AND dervish, each checked in game
  (a Chief level and an Arbiter level, e.g. 03a + 04a);
- **in every level**: `h2_port_residency.py <key> --write` (all 13, 01b included) and
  `--check` on the built maps;
- **tested in game, CLASSIC**: the dry test map first (`h2_port_test_map.py --stage`), then enemy
  behaviour when the Armed side exists (0.5);
- **the ally trade, in game** (user, 2026-10-30): a Chief level with Marines (Outskirts, `--armed marine
  --share 0.5 --no-replace`): trade the port to a Marine and take one from a Marine, prompt + icon included;
- **records**: the catalog entry (`make_port_catalog_h2.py <key> --write`), the enhancer hand-off
  (cards, Armed), PORTING notes, memory, `port_backup.py --game h2`, the config `status` 'done',
  and what the weapon taught written into this plan.

The full 13-level rebuild + ship happens on the user's go, BATCHED (as Halo 1's waves):
`h2_rebuild_all.py --include-01b` (leaves non-done ports out by itself), then
`h2_port_residency.py --check` on the shipped maps and the size limits (0.1).

## Running ports in parallel (the Halo 1 rules, Halo 2's machinery)

Sequential at the start: the AR pilot ALONE; then pairs, scaled up slowly. Each port's OWN work
(its config, folders, models, graphs, sounds) is parallel by design (0.3). Rules for the sessions
(in each parallel prompt's preface) -- Halo 1's, unchanged in spirit:
1. Edit only your own config and folders. A SHARED script you must change: small change -> the
   narrowed proof (`h2_port_tool_proof.py --tag X --rev <the commit before> --steps <the
   steps using it>`) -> commit at once by path (`kit_commit.py`). The other session's
   uncommitted edits in that file: stop and ask the user.
2. Never edit another port's config while it is in progress. 2b. REWORK of a DONE port: set its
   status 'rework' first (proofs skip it), 'done' after.
3. One test level per session (`--level` on every h2_port_test_map run; stage.json owner).
4. Shared H2 tags (hud_messages, fonts, the HUD bitmap folders, the weapons resources): one
   session at a time, under `kit_lock.py --kit h2 run`.
5. Records: your own "<#>: what <weapon> taught" section, PORTING section and memory file;
   MEMORY.md and this plan edited with one small Edit each (re-read first). The NEXT prompts are
   written by the coordinating session.
6. If a script says `kit lock: WAITING`, let it wait; never `release --force` a running holder.

### Parallel pair 1: S1 Flamethrower (special) + A3 Spike Rifle (prepared 2026-10-21)

After the AR pilot, the first PAIR (user: scale up slowly). **The Flamethrower is a special case**
(user, 2026-10-21): not on the spreadsheet's list (Halo 2 never had one), wanted first because the
user's current run uses it -- `ports_h2/flamethrower.py`, reservations `ft2` / U+E153 /
`support_low\flamethrower`. **Its source is HALO 1** (proposed; confirmed with the user at the start):
Halo 3's flamethrower is a turret weapon with no first-person model or graph, Halo 1's is a full FP
weapon and Halo 1's arm skeleton IS Halo 2's masterchief (0.4). The Spike Rifle (A3) is the partner:
the AR's route almost unchanged (H2 SMG clone, own H3 skeleton + animations on both species), so the
two touch different tool families (a Halo 1 reader vs the proven Halo 3 one).

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | S1 Flamethrower | 05a_deltaapproach (Chief) + 06b_floodzone (Arbiter, Flood) |
| 2 | A3 Spike Rifle | 08a_deltacliffs (Chief, Brutes) + 04b_floodlab (Arbiter) |

PARALLEL PREFACE (in front of each prompt of a pair):

> PARALLEL: another port session (<the other weapon>) runs at the same time on the same kit (H2EK).
> Read H2_PORT_PLAN.md "Running ports in parallel" first and follow its rules. Your test levels are
> <levels> -- pass `--level` on every `h2_port_test_map.py` run and restore with
> `h2_port_test_map.py <key> --restore <level>`; stage one level at a time. Shared H2 tags (hud_messages,
> the eight fonts, the HUD bitmap folders, the 13 weapons resources, ai\generic, the Grunt graph) only
> under `python kit_lock.py --kit h2 run --owner <key> -- <command>`; if a script says `kit lock:
> WAITING`, let it wait. A change to a shared h2_port_* tool: small, proven (`h2_port_tool_proof.py
> --tag X --rev <commit before> --steps <steps> --include saw` -- the SAW and the AR must stay
> identical), committed at once by path (kit_commit.py). Do NOT write the next weapon's prompt: write
> "<#>: what <weapon> taught" and tell me you are done.

### The Flamethrower (S1, special), filled in -- PARALLEL with A3

> [PARALLEL PREFACE: the other weapon = the Spike Rifle; your levels = 05a_deltaapproach (Chief) and
> 06b_floodzone (Arbiter)]
> Port the FLAMETHROWER into Halo 2 (H2_PORT_PLAN.md "Parallel pair 1", #S1 -- a special case the user
> needs SOON: their current run uses it). Halo 2 never had one.
> Read H2_PORT_PLAN.md (Phase 0, "A1: what the Assault Rifle taught" -- the route you follow --, this
> pair), PORTING.md "## Halo 2" and "Halo 2: the Assault Rifle", Halo 1's own flamethrower notes
> (PORTING / H1_PORT_PLAN: the Sentinel Beam's heat + flame lessons, memory h1-held-fire-glow-rate-ramp,
> h1-overheat-unzoom), sprint_toolkit/h2_phase0/*.md and memory h2-port-phase0, h2-ar-pilot,
> h2-armed-cards, h2-armed-test-rules, port-findings-are-observations, shared-worktree-commits.
> Your config: ports_h2/flamethrower.py (a stub; status 'in progress' first, one small commit).
> Reserved: prefix `ft2`, glyph U+E153 (DECIMAL 57683), `objects\weapons\support_low\flamethrower`,
> effects `effects\objects\weapons\support_low\flamethrower`, FP graphs
> `objects\characters\{masterchief,dervish}\fp\weapons\support_low\fp_flamethrower\fp_flamethrower`,
> HUD `ui\hud\flamethrower` + `flamethrower_*`, sounds `sound\weapons\flamethrower_port`, catalog name
> `Flamethrower`.
> STEP 0 WITH ME: the SOURCE. Proposed HALO 1 (`HCEEK weapons\flamethrower`: gbxmodel, fp\ model +
> FP animations, flame projectile, heat display) -- Halo 3's is a turret weapon with no first-person
> model or graph. Halo 1's FP arms are Halo 2's masterchief node for node (0.4), so its FP animations
> should carry to the Chief as Halo 3's did for the AR (write Halo 2 source animations from Halo 1's
> antr, then Bungie's `tool fp-model-animations`, as h2_port_fp_anims does for Halo 3); the DERVISH
> has no Halo 1 source (same arm chain, 4-digit hands): re-pose the hand from the Chief's frames, or
> the SAW route -- tell me which and why. Add Halo 1 readers to the shared tools as `kind: 'h1'`
> (Reclaimer reads HCEEK; Halo 1's h1_* tools and memory h1-fp-* know the format).
> STEP 4a WITH ME, before any number: yardstick candidates in the config (provisional the Plasma Rifle,
> alternatives Shotgun, Sentinel Beam -- Halo 1's is itself derived --, SMG); every yardstick needs a
> Halo 1 AND Halo 2 card (halo.json). The donor (proposed): the H2 SMG as the AR, or the plasma rifle
> if heat rather than the magazine limits it -- by Halo 1's own numbers.
> Then the AR's route step for step, step 4b included (`port_field_audit.py --port flamethrower`), both
> species in game, residency in all 13 levels, the Armed side (`ai_firing_profile.py --h2-port`: Halo 1
> has no ai\generic -- pick a Halo 2 stand-in entry and record it; Flood carry it in Halo 1), the
> Armed test `--armed all`, the closing checks on a built level, catalog, enhancer hand-off, PORTING,
> memory, port_backup --game h2, status 'done', "S1: what the Flamethrower taught". No 13-level
> rebuild until I say so -- but tell me as soon as it is done: I want it in the maps for my run.

### The Spike Rifle (A3), filled in -- PARALLEL with S1

> [PARALLEL PREFACE: the other weapon = the Flamethrower; your levels = 08a_deltacliffs (Chief) and
> 04b_floodlab (Arbiter)]
> Port the SPIKE RIFLE (Brute Spiker) into Halo 2 (H2_PORT_PLAN.md wave A, #A3). Source: Halo 3,
> `objects\weapons\rifle\spike_rifle\spike_rifle` (H3EK).
> Read H2_PORT_PLAN.md (Phase 0, "A1: what the Assault Rifle taught" -- your route, step for step --,
> this pair), PORTING.md "## Halo 2" and "Halo 2: the Assault Rifle", Halo 1's A5 record (H1_PORT_PLAN
> "A5: what the Spike Rifle taught": the blades' melee, the slow projectile), sprint_toolkit/h2_phase0/
> *.md and memory h2-port-phase0, h2-ar-pilot, h2-armed-cards, h2-armed-test-rules,
> port-findings-are-observations, shared-worktree-commits.
> Your config: ports_h2/brute_spiker.py (a stub; status 'in progress' first). Reserved: prefix `spk2`
> (any length works -- `ar2` stayed the SMG's length, so yours is the FIRST length-changing rename in
> game: confirm the pickup lines), glyph U+E140 (DECIMAL 57664), `objects\weapons\rifle\spike_rifle`,
> effects, FP graphs `...\fp\weapons\rifle\fp_spike_rifle\fp_spike_rifle` (both species), HUD
> `ui\hud\brute_spiker` + `brute_spiker_*`, sounds `sound\weapons\brute_spiker_port`, catalog name
> `Spike Rifle`.
> STEP 4a WITH ME first: provisional the SMG (one hop, both dual-wield), alternatives Needler, Plasma
> Rifle; the Brute Plasma Rifle has no Halo 3 card. NEW for this port: DUAL WIELD -- Halo 2 HAS it,
> so keep `can be dual wielded` (the SMG donor has it): the dual HUD (the SMG's plate x4 / meter x2),
> dual FP animations (Halo 3 ships them in the graph -- check which the H2 graph needs), the dual
> message (`*_pickup_or_dual`, `*_swap_or_dual`, `*_dual`). The blades' melee. The 3P label: the
> Brutes carry it in Halo 3 -- check which class Halo 2's Brute / Elite / Grunt graphs give it.
> Then the AR's route step for step (step 4b included), both species in game, residency in all 13,
> Armed (`--h2-port`, H3's ai\generic spike rifle entry; the Brutes!), `--armed all`, closing checks,
> catalog, enhancer hand-off, PORTING, memory, backup, status 'done', "A3: what the Spike Rifle taught".
> No 13-level rebuild until I say so.

### Parallel step 2: A2 Spartan Laser + A4 Mauler + A5 Gravity Hammer -- the rest of wave A (prepared 2026-10-28)

User, 2026-10-28: "Write all three remaining Wave A ports." Done before this step: A1 AR, A3 Spike
Rifle, S1 Flamethrower, the SAW rework -- all four in all 13 shipped levels (h2_port_residency
--check on the live maps 2026-10-28: 4 of 4 everywhere). THREE sessions at once (pair 1 was two): the
scale-up the user asked for, one step. Halo 3 ships FP graphs for all three weapons in BOTH species
(`objects\characters\{masterchief,dervish}\fp\weapons\...\fp_spartan_laser / fp_excavator /
fp_gravity_hammer`), so all three take the AR's route (own skeleton, own Halo 3 animations, both
species) -- the route is now an observation of FOUR ports (A1, A3, S1 via Halo 1, the SAW via Halo 4).
Different tool families, so the three rarely touch the same shared file: A2 a charge beam on
battery + heat (beam visual, the Charge trigger), A4 a ONE-HANDED DUAL-WIELD pellet weapon (the Spike
Rifle's dual-wield fixes), A5 a melee weapon with energy + an area blast (a NEW player tag beside
Tartarus's stub).

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | A2 Spartan Laser | 03b_newmombasa (Chief) + 06a_sentinelwalls (Arbiter) |
| 2 | A4 Mauler | 05b_deltatowers (Chief, Brutes) + 08a_deltacliffs (Arbiter, Brutes) |
| 3 | A5 Gravity Hammer | 07a_highcharity (Chief, Brutes) + 08b_deltacontrol (Arbiter, Tartarus) |

(Chief levels: 01b 03a 03b 05a 05b 07a 07b; Arbiter levels: 04a 04b 06a 06b 08a 08b. Each session's
Armed test (`--armed all`) runs on one of ITS levels.)

The PARALLEL PREFACE of pair 1 applies to each prompt (other weapons = the other two of this step),
with three additions learned since: proofs hold BOTH kit locks (H1 first, then H2) because they
restore shared records -- never write the catalog / AI profiles / fonts while another session's proof
holds the H2 lock, and commit a shared-record write at once; a PermissionError on Halo 2 fonts or a
map = a LEVEL is running in MCC (ask the user to leave the level, never to close MCC); kill tool.exe
"ASSERTION FAILED" windows in the background (memory h2-tool-assertion-popup).

COMMON READING for all three (in each prompt): H2_PORT_PLAN.md (Phase 0; "A1: what the Assault Rifle
taught" -- the route --, "A3: what the Spike Rifle taught", "S1: what the Flamethrower taught", "SAW
rework: what it taught"; "Running ports in parallel"; this step), PORTING.md "## Halo 2" and its port
sections, the Halo 1 record of the SAME weapon (H1_PORT_PLAN "A6" Mauler / "A8" Spartan Laser / "A9"
Gravity Hammer -- what Halo 1 had to approximate, and the user's decisions then), h2_phase0/*.md, and
memory h2-port-phase0, h2-ar-pilot, h2-spike-rifle-port, h2-flamethrower-port, h2-saw-rework,
h2-armed-cards, h2-armed-test-rules, h2-tool-assertion-popup, halo-mcc-only-blocks-dlls,
port-findings-are-observations, shared-worktree-commits. COMMON DONE: status 'in progress' first (one
small commit) and 'done' last; step 4a WITH THE USER before any number; the AR's route step for step,
step 4b included (`port_field_audit.py --port h2:<key>`); the pickup icon by the H2 ICON RULE (the
reserved E1xx, untinted: white lines, grey body, 160x62); both species in game (CLASSIC); residency in
all 13 levels; the Armed side (`ai_firing_profile.py --h2-port`, H3's ai\generic entry on 010_jungle)
and `--armed all` on your level; the closing checks on a built level (port_refs_audit, port_sound_refs
0 BORROW or recorded keeps, port_volume, check 10 the FP flash, THE WORLD MODEL CHECK, port_glyphs
--capture --game halo2);
catalog; the enhancer hand-off; PORTING + memory + "<#>: what <weapon> taught"; port_backup --game h2.
No 13-level rebuild until the user says so. Do NOT write the next weapon's prompt.

**THE WORLD MODEL CHECK** (user, 2026-10-30: Halo 1 had it, Halo 2 lost it; closing check, in game, every
port): the world model has its own check item on the user's list -- the gun lying on the ground from both
sides (own mesh and textures, not sunk, resting on its `ground point`; Halo 3 / Reach models can be authored
tilted), and held in third person by an enemy (the beam / bolt leaves the WORLD model's `primary_trigger`).

### The Spartan Laser (A2), filled in -- PARALLEL with A4 and A5

> [PARALLEL PREFACE (pair 1's + the three additions above): the other weapons = the Mauler and the
> Gravity Hammer, each in its own session right now; your levels = 03b_newmombasa (Chief) and
> 06a_sentinelwalls (Arbiter)]
> Port the SPARTAN LASER into Halo 2 (H2_PORT_PLAN.md wave A, #A2, "Parallel step 2"). Source: Halo 3,
> `objects\weapons\support_high\spartan_laser\spartan_laser` (H3EK). Read the COMMON READING of
> "Parallel step 2", above all Halo 1's "A8: what the Spartan Laser taught" (the charge-up shot through
> the fuel rod's ONE trigger, the baked Halo 3 beam texture, the user's decisions).
> Your config: ports_h2/spartan_laser.py (a stub). Reserved: prefix `spl2`, glyph U+E13F (DECIMAL
> 57663), `objects\weapons\support_high\spartan_laser`, effects
> `effects\objects\weapons\support_high\spartan_laser`, FP graphs
> `objects\characters\{masterchief,dervish}\fp\weapons\support_high\fp_spartan_laser\fp_spartan_laser`,
> HUD `ui\hud\spartan_laser` + `spartan_laser_*`, sounds `sound\weapons\spartan_laser_port`, catalog
> name `Spartan Laser`.
> STEP 4a WITH ME first: provisional the Rocket Launcher (Halo 1's pick: the laser's damage is an
> explosion-class hit), alternatives the Beam Rifle (instant beam + battery + heat in both games), the
> Sniper Rifle, the Sentinel Beam; no direct yardstick.
> NEW for this port: (1) the CHARGE-TO-FIRE: Halo 3's spew-charge (2.5 s, one shot on full charge) does
> not exist in Halo 2 -- its `Charge` trigger (only the Scarab main gun's, 2.8 s, AI) is the closest and
> untested on a player weapon; prove it in game early, and approximate (never skip) if it fails, recording
> what is lost; (2) BATTERY + HEAT, no magazine -- the donor proposed is the H2 BEAM RIFLE (battery + heat,
> instant beam, two-handed, 0 magazines; `be` prefix); its battery HUD (a heat/battery meter, not an ammo
> counter -- the Flamethrower's meter-shader traps apply); (3) the BEAM: an instant hit plus a visible beam
> (Halo 1 baked Halo 3's beam into a texture; Halo 2 has its own beam/contrail machinery -- the Sentinel
> Beam's and the Beam Rifle's); (4) one zoom level (2.5x; the Beam Rifle donor has 2: the scope widgets
> stay, unlike the SAW's blanked ones); (5) the charge sound and the charge glow of the FP model.
> Then the COMMON DONE of "Parallel step 2", "A2: what the Spartan Laser taught" last.

### The Mauler (A4), filled in -- PARALLEL with A2 and A5

> [PARALLEL PREFACE (pair 1's + the three additions above): the other weapons = the Spartan Laser and
> the Gravity Hammer, each in its own session right now; your levels = 05b_deltatowers (Chief) and
> 08a_deltacliffs (Arbiter)]
> Port the MAULER (Brute Mauler) into Halo 2 (H2_PORT_PLAN.md wave A, #A4, "Parallel step 2"). Source:
> Halo 3, `objects\weapons\pistol\excavator\excavator` (H3EK). Read the COMMON READING of "Parallel step 2",
> above all "A3: what the Spike Rifle taught" (DUAL WIELD -- your weapon is the second dual-wield port, so
> its fixes become checks of a second port) and Halo 1's "A6: what the Mauler taught".
> Your config: ports_h2/brute_mauler.py (a stub). Reserved: prefix `mau2`, glyph U+E141 (DECIMAL 57665),
> `objects\weapons\pistol\excavator`, effects `effects\objects\weapons\pistol\excavator`, FP graphs
> `objects\characters\{masterchief,dervish}\fp\weapons\pistol\fp_excavator\fp_excavator`, HUD
> `ui\hud\brute_mauler` + `brute_mauler_*`, sounds `sound\weapons\brute_mauler_port`, catalog name `Mauler`.
> STEP 4a WITH ME first: provisional the Shotgun (pellets, close range; Halo 1's pick), alternative the
> Pistol (the one-handed role); no direct yardstick. Halo 2's shotgun is NOT dual-wieldable and the
> Mauler is: decide with me how the dual carry / damage reads against it.
> NEW for this port: (1) DUAL WIELD a second time -- the Spike Rifle's rules as checks: the FP root bind
> identity (`fp_root_identity` / `root_identity`: Halo 2 mirrors the left gun), `drop_ik` for an
> SMG-shaped seed's single-wield IK, `rest_left_arm` (Halo 3 parks the Chief's left hand under the gun),
> the dual HUD (`all_images`), the dual messages, the 3P class `pistol` + type `smg` (taught to the Brute
> graph already), the inverse Jackal shield rule; (2) the DONOR: the proposed H2 shotgun (latch, magazine,
> pellets per shot as a barrel field) is two-handed with NO dual structures, the Spike Rifle's SMG clone
> carries them -- choose with the block shape in mind (pellets are a field; a dual HUD / dual animations
> are not), and record why; (3) PELLETS: projectiles per shot + the spread, Halo 3's own pellet; the
> shell-by-shell vs magazine reload (Halo 3's Mauler reloads a magazine; Halo 1's shell rule does not
> apply); (4) the blade melee (H3's); (5) the Brutes carry it (Armed on your Brute levels).
> Then the COMMON DONE of "Parallel step 2", "A4: what the Mauler taught" last.

### The Gravity Hammer (A5), filled in -- PARALLEL with A2 and A4

> [PARALLEL PREFACE (pair 1's + the three additions above): the other weapons = the Spartan Laser and
> the Mauler, each in its own session right now; your levels = 07a_highcharity (Chief) and
> 08b_deltacontrol (Arbiter; Tartarus's level)]
> Port the GRAVITY HAMMER into Halo 2 as a PLAYER weapon (H2_PORT_PLAN.md wave A, #A5, "Parallel step 2"
> -- the spreadsheet's 'y': it exists, but only as Tartarus's). Source: Halo 3,
> `objects\weapons\melee\gravity_hammer\gravity_hammer` (H3EK). Read the COMMON READING of "Parallel step
> 2", above all Halo 1's "A9: what the Gravity Hammer taught" (melee with energy per swing, the Energy
> Sword's recipe, the area blast) and h2_phase0/h2_phase0_yardsticks.md "The Gravity Hammer in Halo 2".
> Your config: ports_h2/gravity_hammer.py (a stub). Reserved: prefix `gh2`, glyph U+E142 (DECIMAL
> 57666), a NEW folder `objects\weapons\melee\gravity_hammer_port` (Bungie's `melee\gravity_hammer` is
> TARTARUS's and stays untouched -- he and his damage effects `objects\characters\brute\damage_effects\
> tartarus_hammer_*` are the 08b boss fight and the enhancer's H2 Gravity Hammer cards), effects
> `effects\objects\weapons\melee\gravity_hammer_port`, FP graphs
> `objects\characters\{masterchief,dervish}\fp\weapons\melee\fp_gravity_hammer_port\fp_gravity_hammer_port`,
> HUD `ui\hud\gravity_hammer` + `gravity_hammer_*`, sounds `sound\weapons\gravity_hammer_port`, catalog
> name `Gravity Hammer` -- CHECK with the enhancer session first how its existing Halo 2 "Gravity Hammer"
> cards (Tartarus's) and a player port of the same name should coexist in halo.json / the catalog.
> STEP 4a WITH ME first: provisional the Energy Blade (H2's only player melee weapon with Bungie's own
> player numbers), alternative Tartarus's own hammer (a BOSS's numbers: show them, do not default to
> them); no player hammer exists in Halo 2.
> NEW for this port: (1) a MELEE weapon on the AR's route: Halo 2's tag is a stub (melee only, no
> triggers / FP model / animations / HUD / messages / player damage), so the donor proposed is the H2
> ENERGY BLADE (melee only, ages, the sword HUD; `ps`), the render / collision model Bungie's own Halo 2
> hammer (3P art exists) or Halo 3's (choose with me), the FP model + animations Halo 3's; (2) ENERGY PER
> SWING (Halo 3: `cannot fire at maximum age` + age per swing; Halo 1 used the sword's aging); (3) the
> AREA BLAST on every hit (Halo 3's gravity_hammer_explosion / smash: a detonation-shaped damage on the
> melee -- Halo 2's melee damage + an attached effect / explosion; approximate if the melee cannot carry
> one, record what is lost); (4) 3P: Halo 2's masterchief / dervish graphs have the `sword` class but no
> player hammer class (the Brute graph has it) -- teach one (h2_graph_teach) or choose a class with me;
> (5) the lunge (the sword's) and the Brutes / Tartarus: the Armed side gives ordinary Brutes the port,
> never touches Tartarus.
> Then the COMMON DONE of "Parallel step 2", "A5: what the Gravity Hammer taught" last.

### Parallel step 3: B1 DMR + B2 Needle Rifle -- wave B starts (prepared 2026-11-01)

User, 2026-11-01: "Continue with wave B, 2 ports only." Wave A is done (A1-A5, S1, the SAW rework: 7 ports,
all `done`, all in the 13 residency lists). The 13-level rebuild has NOT run: `--check` on the live maps
2026-11-01 finds the Laser and Mauler in six levels only and the Hammer in none. Do not read a missing done
port on a live level as a fault, and do not rebuild. TWO sessions, not three: this is Halo 2's FIRST Reach
source, and the DMR is the wave's pilot run beside a second port rather than alone (coordinator's call,
inside the user's "2 ports"). So:

**The DMR session OWNS the Reach route** (`reach:` sources through the h2_port_* tools, kind 'reach' in
h2_port_geometry / h2_port_animations, the copy-by-name arms). The Needle Rifle session starts on what needs
no new route code (step 4a, reading the source, its own config) and takes the route from the DMR's commits. If
it needs a route change the DMR has not made, it asks the DMR session through the shared notes folder
(`b1_reach_route.md`, the DMR keeps it current: what works, what is committed), and does not write a second
version. Its own needle work stays its own.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | B1 DMR | 03a_oldmombasa, Outskirts (Chief, Marines) + 04a_gasgiant, The Arbiter |
| 2 | B2 Needle Rifle | 05a_deltaapproach, Delta Halo (Chief, Marines) + 04b_floodlab, Oracle (Arbiter) |

The PARALLEL PREFACE of pair 1 and the three additions of step 2 apply (the other weapon = the other of this
step), with what the user has ruled since:
- **Original numbers first**: boot 1 is `--original` on the Chief level; the Arbiter boot IS the Balanced boot
  (memory port-test-original-first). Say which is staged when asking for a boot.
- **Name levels as the game does**: Outskirts, never 03a_oldmombasa (memory h2-level-display-names).
- **Armed tests** take memory h2-armed-test-rules as it stands; Marines are real wielders, the ally trade is on
  the done list.
- **The tool.exe assertion killer runs from the session's start**, not when a popup appears.

COMMON READING for both: H2_PORT_PLAN.md ("Phase 0" with 0.4's Reach row; the "<#>: what <weapon> taught"
sections A1, A3, S1, SAW rework, A2, A4, A5; "Running ports in parallel"; this step), PORTING.md "## Halo 2" and
its port sections, H1_PORT_PLAN "B1: what the DMR taught" (THE REACH RECIPE: `reach:` names, reach_tags.py,
Reach's one render model for world AND first person, the bank layout) and "B2: what the Needle Rifle taught",
PORTING "Halo 1: the DMR, the Reach pilot" and "Halo 1: the Needle Rifle, wave B2", h2_phase0/*.md, and memory
h2-port-phase0, h2-ar-pilot, h2-spike-rifle-port, h2-mauler-port, h2-spartan-laser-port,
h2-gravity-hammer-port, h2-saw-rework, h2-armed-cards, h2-armed-test-rules, h2-tool-assertion-popup,
halo-mcc-only-blocks-dlls, port-findings-are-observations, port-test-original-first, port-world-model-check,
shared-worktree-commits, h2-level-display-names. Reach sources: HREK
(`F:\SteamLibrary\steamapps\common\HREK\tags`). COMMON DONE: as "Parallel step 2", with the Armed side read
from `firing_profile` (Reach's ai\generic entry on m10), and your own "<#>: what <weapon> taught" last.
FP graphs go under `objects\characters\<species>\fp\` as for every done port (the config's `fp_graph` is the
part below that). No 13-level rebuild until the user says so. Do NOT write the next weapon's prompt.

### The DMR (B1), filled in -- PARALLEL with B2, the wave's pilot

> [PARALLEL PREFACE (pair 1's + step 2's additions + step 3's rulings): the other weapon = the Needle Rifle, in
> its own session right now; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the DMR into Halo 2 (H2_PORT_PLAN.md wave B, #B1, "Parallel step 3"). Source: Halo Reach,
> `objects\weapons\rifle\dmr\dmr` (HREK). You OWN the Reach route for this wave: keep `b1_reach_route.md` in the
> shared notes folder current so the Needle Rifle session can follow, and commit route changes to shared tools
> as soon as they are proved.
> Your config: ports_h2/dmr.py (a stub). Reserved: prefix `dmr2`, glyph U+E143 (DECIMAL 57667),
> `objects\weapons\rifle\dmr`, effects `effects\objects\weapons\rifle\dmr`, FP graph `weapons\rifle\fp_dmr\fp_dmr`,
> HUD `ui\hud\dmr` + `dmr_*`, sounds `sound\weapons\dmr_port`, catalog name `DMR`.
> STEP 4a WITH ME first: candidates in the config (provisional the Sniper Rifle, alternatives the Battle Rifle via
> Halo 4 and the Pistol; peers Battle Rifle, Magnum, Sniper Rifle, Covenant Carbine). Halo 1's own decision is in
> "B1"; say what Halo 2's Battle Rifle changes about it: Halo 2 has a mid-range precision rifle, Halo 1 did not.
> NEW for this port: (1) THE REACH ROUTE in Halo 2: a Reach render model is world AND first person, so the source
> splits; `b_gun` nodes against H2's `gun`; the 90-degree model frame; the 10 helper nodes dropped;
> (2) THE ARMS BY NAME, both species (0.4: Reach's 37 + helpers onto masterchief, right-hand fingers 0.08-0.30
> off; `elite\fp\fp` onto dervish): proves or breaks the route the next five inherit; the SAW's donor route stays
> the fallback, and a fallback is reported, never quiet; (3) donor the Battle Rifle: latch-zoom, one zoom, BURST TO
> SINGLE SHOT; (4) Reach's scope and reticle on H2's HUD (`h2_port_scope`, Halo 1's arc + slider as a static
> picture); (5) the Reach sound bank into Halo 2 (`sounds` route: AR's H3 FMOD reader against Reach's bank).
> Then the COMMON DONE of "Parallel step 3", "B1: what the DMR taught" last, written for the five after it.

### The Needle Rifle (B2), filled in -- PARALLEL with B1

> [PARALLEL PREFACE (pair 1's + step 2's additions + step 3's rulings): the other weapon = the DMR, in its own
> session right now and the OWNER of the Reach route; your levels = Delta Halo (05a_deltaapproach, Chief) and
> Oracle (04b_floodlab, Arbiter)]
> Port the NEEDLE RIFLE into Halo 2 (H2_PORT_PLAN.md wave B, #B2, "Parallel step 3"). Source: Halo Reach,
> `objects\weapons\rifle\needle_rifle\needle_rifle` (HREK). Take the Reach route from the DMR session's commits and
> `b1_reach_route.md` in the shared notes folder; do not write a second version of it. Until it stands: step 4a,
> the needle research below, your config.
> Your config: ports_h2/needle_rifle.py (a stub). Reserved: prefix `nr2`, glyph U+E144 (DECIMAL 57668),
> `objects\weapons\rifle\needle_rifle`, effects `effects\objects\weapons\rifle\needle_rifle`, FP graph
> `weapons\rifle\fp_needle_rifle\fp_needle_rifle`, HUD `ui\hud\needle_rifle` + `needle_rifle_*`, sounds
> `sound\weapons\needle_rifle_port`, catalog name `Needle Rifle`.
> STEP 4a WITH ME first: candidates in the config (provisional the Needler, alternatives the Pistol and Sniper
> Rifle; peers Covenant Carbine, Needler, Battle Rifle). Halo 2's Carbine is the rifle's role twin: say what that
> changes about Halo 1's pick.
> NEW for this port: (1) THE SUPERCOMBINE: Halo 1 needed a halo1.dll patch for its count per projectile. Read
> Halo 2's needle first: what the projectile tag sets and what is hard-coded, then the Reach side (the needle's
> detonation effects, `needle_rifle_shard_impact`, `..._super_detonation`, `..._attached_super_detonation`, and
> its count). Exhaust the data before proposing a dll patch; a dll patch is a question for me;
> (2) the STUCK NEEDLE and its pink glow (the Spike Rifle's and the Mauler's glow lessons); (3) donor the Covenant
> Carbine, projectile from the needler: a fast straight needle against the needler's slow homing one;
> (4) Reach's 2x scope with coloured glyphs (memory h1-coloured-scope-glyphs, for Halo 2's own HUD: an observation
> of Halo 1, not a rule); (5) the Covenant HUD: H2 ICON RULE and meter as for the Spike Rifle.
> Then the COMMON DONE of "Parallel step 3", "B2: what the Needle Rifle taught" last.

### Step 4: B3 Plasma Repeater ALONE (prepared 2026-11-21)

User, 2026-11-21: "DMR and Needle Rifle are done. Only stage one port next." So this is ONE session, with nothing else
porting on the H2 kit: the preface of "Running ports in parallel" still applies, because the kit lock and the shared
records do not change, but no other weapon session is running. The DMR session's follow-ups are finished (all seven
wave-A ports: model_offset, fine weld, checked on both species 2026-11-20). The 13-level rebuild has still NOT run.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | B3 Plasma Repeater | 03a_oldmombasa, Outskirts (Chief, Marines) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Parallel step 3", plus "B1: what the DMR taught" (its six points apply from the start: fine_weld,
model_offset, the hand check, scope size, split reload sounds, ask for the source clip) and "B2: what the Needle Rifle
taught" (the Armed-level rule: species NEAR the start, Flood and Sentinels from a level that has them), H1_PORT_PLAN "B3:
what the Plasma Repeater taught" and PORTING "Halo 1: the Plasma Repeater", memory h2-dmr-port, h2-needle-rifle-port,
h2-fp-weapon-offset-gun-only, h2-tool-render-weld. COMMON DONE: as "Parallel step 3", "B3: what the Plasma Repeater
taught" last.

### The Plasma Repeater (B3), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the PLASMA REPEATER into Halo 2 (H2_PORT_PLAN.md wave B, #B3, "Step 4"). Source: Halo Reach,
> `objects\weapons\rifle\plasma_repeater\plasma_repeater` (HREK), on the DMR's Reach route (`b1_reach_route.md` in the
> shared notes folder, PORTING "Halo 2: the DMR, wave B1").
> Your config: ports_h2/plasma_repeater.py (a stub). Reserved: prefix `rp2`, glyph U+E145 (DECIMAL 57669),
> `objects\weapons\rifle\plasma_repeater`, effects `effects\objects\weapons\rifle\plasma_repeater`, FP graph
> `weapons\rifle\fp_plasma_repeater\fp_plasma_repeater`, HUD `ui\hud\plasma_repeater` + `plasma_repeater_*`, sounds
> `sound\weapons\plasma_repeater_port`, catalog name `Plasma Repeater`.
> STEP 4a WITH ME first: candidates in the config (provisional the Plasma Rifle, which the Elite carries in both games;
> alternative the Plasma Pistol; peers Plasma Rifle, Brute Plasma Rifle, SMG, Needler). Halo 1's decision is in its
> "B3".
> NEW for this port: (1) THE HEAT: the rate FALLS with heat (15 -> 3 a second), and Reach's heat per round reads 0, so
> find where the heat lives (a barrel heat function, heat generated per second) before the ratio table. Halo 2's
> trigger ramps over held time (the Plasma Rifle's 6 -> 9): approximate the fall, never skip it, and record what is
> lost; (2) the MANUAL VENT: Reach's reload-key vent has no Halo 2 twin (the Beam Rifle's and the Spartan Laser's
> heat lessons), so approximate it or say why it cannot be done, a question for me; (3) BATTERY + HEAT, no magazine:
> the donor is the Plasma Rifle (spew, heat, battery, dual-wield flag cleared, two-handed); its heat/battery meter
> (the Flamethrower's and the Laser's meter traps); (4) the heat GLOW of the FP model (memory
> h1-glow-follows-weapon-state, an observation of Halo 1); (5) Armed: the Elites' weapon, so the Elite rows read
> directly.
> Then the COMMON DONE of "Step 4", "B3: what the Plasma Repeater taught" last.

### Step 5: B4 Grenade Launcher ALONE (prepared 2026-11-24)

User, 2026-11-24: "Start the next one, only one." ONE session, as in Step 4, with no other port session on the H2 kit.
Done before it: wave A (7) and B1-B3 (10 ports). The 13-level rebuild has still NOT run.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | B4 Grenade Launcher | 03a_oldmombasa, Outskirts (Chief, Marines) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 4", plus "B3: what the Plasma Repeater taught" (its seven points apply from the start: above all
THE RESET FIRE RULE, catalog `original` values, the graph-less donor `.model`, the 3P class labels), H1_PORT_PLAN "B4:
what the Grenade Launcher taught" and PORTING "Halo 1: the Grenade Launcher, wave B4", memory h2-plasma-repeater-port.
COMMON DONE: as "Step 4", "B4: what the Grenade Launcher taught" last.

### The Grenade Launcher (B4), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the GRENADE LAUNCHER into Halo 2 (H2_PORT_PLAN.md wave B, #B4, "Step 5"). Source: Halo Reach,
> `objects\weapons\rifle\grenade_launcher\grenade_launcher` (HREK), on the DMR's Reach route (`b1_reach_route.md` in the
> shared notes folder, PORTING "Halo 2: the DMR, wave B1").
> Your config: ports_h2/grenade_launcher.py (a stub). Reserved: prefix `gl2`, glyph U+E146 (DECIMAL 57670),
> `objects\weapons\rifle\grenade_launcher`, effects `effects\objects\weapons\rifle\grenade_launcher`, FP graph
> `weapons\rifle\fp_grenade_launcher\fp_grenade_launcher`, HUD `ui\hud\grenade_launcher` + `grenade_launcher_*`, sounds
> `sound\weapons\grenade_launcher_port`, catalog name `Grenade Launcher`.
> STEP 4a WITH ME first: candidates in the config (provisional the Frag Grenade with the Rocket Launcher for the holes,
> Halo 1's pick; alternatives the Rocket Launcher and the Flak Cannon; peers Brute Shot, Rocket Launcher, Flak Cannon).
> Halo 2 has its own grenade launcher, the Brute Shot: say what that changes about Halo 1's pick.
> NEW for this port: (1) THE HOLD-TO-DETONATE + EMP: Reach's held fire detonates the grenade on release and its EMP
> drains shields and stalls vehicles. Halo 1 approximated it with the plasma pistol's CHARGED PAIR (tap = the bouncing
> grenade, held 0.5 s + released = a contact burst with a shield-only EMP). Read what Halo 2 offers first (its Charge
> trigger, proven on a player weapon by the Spartan Laser; the plasma pistol's overcharge and its EMP on vehicles);
> approximate, never skip, record what is lost; (2) THE BOUNCE + FUSE: Reach's friction 0.42, Halo 1's fuse from launch
> 1.2 s (user's pick after three bounce boots); Halo 2's projectile flags and the frag grenade's own bounce data;
> (3) donor the Brute Shot (latch magazine, arcing explosive grenade, ballistic AI aim), magazine 4 -> 1, one reload
> per round; (4) the crosshair supersampled (memory h1-reticle-supersample, an observation of Halo 1); (5) the charge cue
> (light + sound) and the explosion's own particle sprite; check 10 (the FP flash) as always.
> Then the COMMON DONE of "Step 5", "B4: what the Grenade Launcher taught" last.

### Step 6: B5 Concussion Rifle ALONE (prepared 2026-11-26)

User, 2026-11-26: "Grenade Launcher port is done. Start the next one." ONE session, as in Steps 4 and 5, with no other
port session on the H2 kit. Done before it: wave A (7) and B1-B4 (11 ports). The 13-level rebuild has still NOT run.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | B5 Concussion Rifle | 03a_oldmombasa, Outskirts (Chief, Marines) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 5", plus "B4: what the Grenade Launcher taught" (its six points apply from the start: above all
an effect PART cannot be an effect, READ THE TEST MAP'S BUILD LOG after every look change, the reload keyframe), H1_PORT_PLAN
"B5: what the Concussion Rifle taught" and PORTING "Halo 1: the Concussion Rifle, wave B5", memory h2-grenade-launcher-port.
COMMON DONE: as "Step 5", "B5: what the Concussion Rifle taught" last.

### The Concussion Rifle (B5), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the CONCUSSION RIFLE into Halo 2 (H2_PORT_PLAN.md wave B, #B5, "Step 6"). Source: Halo Reach,
> `objects\weapons\rifle\concussion_rifle\concussion_rifle` (HREK), on the DMR's Reach route (`b1_reach_route.md` in the
> shared notes folder, PORTING "Halo 2: the DMR, wave B1").
> Your config: ports_h2/concussion_rifle.py (a stub). Reserved: prefix `cr2`, glyph U+E147 (DECIMAL 57671),
> `objects\weapons\rifle\concussion_rifle`, effects `effects\objects\weapons\rifle\concussion_rifle`, FP graph
> `weapons\rifle\fp_concussion_rifle\fp_concussion_rifle`, HUD `ui\hud\concussion_rifle` + `concussion_rifle_*`, sounds
> `sound\weapons\concussion_rifle_port`, catalog name `Concussion Rifle`.
> STEP 4a WITH ME first: candidates in the config (provisional the Flak Cannon, Halo 2's fuel rod: Reach's and Halo 2's
> are both 5-round magazines; alternatives the Rocket Launcher and the Plasma Grenade; peers Flak Cannon, Rocket Launcher,
> Brute Shot). Halo 1's decisions are in its "B5" (Hunters: Reach's values in Default, the offset in Balanced; a
> yardstick's ZERO may mean unset; a changed DEFAULT waits until I have seen Reach's own numbers in game).
> NEW for this port: (1) THE KNOCKBACK: the bolt's detonation carries an instantaneous acceleration of 2.5 (Reach's raw
> value was 'decent enough' in Halo 1); Halo 2's push needs damage to apply (the Gravity Hammer's token-damage lesson,
> A5), so read how Halo 2 applies an explosion's acceleration first; (2) THE BOLT: minimum velocity 11 DETONATES (check
> it against the Balanced initial velocity too), it ACCELERATES 12 -> 16 wu/s, gravity 0.25; (3) donor the Flak Cannon
> (latch magazine, explosive plasma bolt, two-handed Covenant HUD), magazine 5 -> 6, zoom 1 -> 0 (NO zoom: blank the
> scope widgets as the SAW's); (4) THE LOOK: a borrowed Covenant look is green in five places 4b does not show (Halo 1's
> B5 list: particle type-state colour multipliers, change-colour particles, a glow shader's reflection tint, the material
> responses' potential effect, the light-volume widget). Recolour against Reach's own purple, and read the build log;
> (5) the 6-round reload (Reach reloads all six at once, 100 frames) and its keyframe.
> Then the COMMON DONE of "Step 6", "B5: what the Concussion Rifle taught" last.

### Step 7: B6 Plasma Launcher ALONE (prepared 2026-11-29)

User, 2026-11-29: "Start the next one." ONE session, as in Steps 4-6, with no other port session on the H2 kit. Done before
it: wave A (7) and B1-B5 (12 ports). The 13-level rebuild has still NOT run (v0.7.4 is out; the H2 ports need it).

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | B6 Plasma Launcher | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 6", plus "B5: what the Concussion Rifle taught" (its six points apply from the start: above all
THE AI ARC IS REVERSED, Halo 2's ballistic bounds = 1 - the source's; effect sizes live in functions; the Arbiter's Jackal
/ Brute / Bugger squads do not spawn), H1_PORT_PLAN "B6: what the Plasma Launcher taught" and PORTING "Halo 1: the Plasma
Launcher, wave B6", memory hub-h2-ports and h2-ai-ballistic-arc. COMMON DONE: as "Step 6", "B6: what the Plasma Launcher
taught" last.

### The Plasma Launcher (B6), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the PLASMA LAUNCHER into Halo 2 (H2_PORT_PLAN.md wave B, #B6, "Step 7"). Source: Halo Reach,
> `objects\weapons\support_high\plasma_launcher\plasma_launcher` (HREK), on the DMR's Reach route (`b1_reach_route.md` in
> the shared notes folder, PORTING "Halo 2: the DMR, wave B1").
> Your config: ports_h2/plasma_launcher.py (a stub). Reserved: prefix `pl2`, glyph U+E148 (DECIMAL 57672),
> `objects\weapons\support_high\plasma_launcher`, effects `effects\objects\weapons\support_high\plasma_launcher`, FP graph
> `weapons\support_high\fp_plasma_launcher\fp_plasma_launcher`, HUD `ui\hud\plasma_launcher` + `plasma_launcher_*`,
> sounds `sound\weapons\plasma_launcher_port`, catalog name `Plasma Launcher`.
> STEP 4a WITH ME first: candidates in the config (provisional the Plasma Grenade with the Rocket Launcher for the holes;
> alternatives the Flak Cannon and the Rocket Launcher; peers Rocket Launcher, Flak Cannon, Brute Shot). Halo 1's
> decisions are in its "B6" (yardstick by FAMILY, the plasma grenade; a charge no yardstick has keeps the source's times;
> an autoaim angle that drives homing is not zeroed by a ratio's zero).
> NEW for this port: (1) THE MULTI-BOLT CHARGE: Reach charges up to four bolts over 3 s and fires the volley on release;
> Halo 2 has a Charge trigger (the Spartan Laser's) and the plasma pistol's CHARGED PAIR (the Grenade Launcher's). Read
> both against the volley first; approximate, never skip, and record each loss in `lacks`; MEASURE the charge timing in
> game, as Halo 1 had to; (2) THE HOMING VOLLEY: the bolts track a locked target (Halo 2's plasma pistol overcharge and the
> needler home; Halo 2 has no lock-on, so guidance approximates); (3) THE STICKY BOLT: Halo 2's plasma grenade sticks
> natively, so read its projectile flags and its attached detonation; (4) donor the Plasma Pistol (charge trigger, two
> barrels, heat / battery HUD, 0 magazines, dual wield cleared, two-handed); the AI arc by rule 1 of B5 if the bolt is
> ballistic; (5) Reach's hex SCOPE with coloured glyphs (the Needle Rifle's flash-shader glyphs, h2_port_scope
> `ring_quarter`), the charge cue (B6's function STEP, not a ramp threshold), and the looping charge sound (check every
> Reach loop's RMS: one may decode silent).
> Then the COMMON DONE of "Step 7", "B6: what the Plasma Launcher taught" last.

### Step 8: B7 Focus Rifle ALONE -- the last Reach port (prepared 2026-12-02)

User, 2026-12-02: "Plasma Launcher is done. Start the next port." ONE session, as in Steps 4-7, with no other port session
on the H2 kit. Done before it: wave A (7) and B1-B6 (13 ports). The 13-level rebuild has still NOT run; it now also carries
the danger-radius / minimum-range change B6 applied to the Grenade Launcher, Concussion Rifle and Spartan Laser. B7 closes
wave B.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | B7 Focus Rifle | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 7", plus "B6: what the Plasma Launcher taught" (its six points apply from the start: above all
A CONFIG EDIT IS NOT IN THE TEST MAP UNTIL IT IS APPLIED, the AI's close-range freeze, no per-weapon retreat), H1_PORT_PLAN
"B7: what the Focus Rifle taught" and PORTING "Halo 1: the Focus Rifle, wave B7", memory h4-port-kit (the Focus Rifle was
ported INTO Halo 4 as well: its heat revisit, Reach cools while firing). COMMON DONE: as "Step 7", "B7: what the Focus Rifle
taught" last, and with it a short "Wave B: DONE" note (what the wave leaves for wave C).

### The Focus Rifle (B7), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the FOCUS RIFLE into Halo 2 (H2_PORT_PLAN.md wave B, #B7, "Step 8"). Source: Halo Reach,
> `objects\weapons\rifle\focus_rifle\focus_rifle` (HREK), on the DMR's Reach route (`b1_reach_route.md` in the shared
> notes folder, PORTING "Halo 2: the DMR, wave B1").
> Your config: ports_h2/focus_rifle.py (a stub). Reserved: prefix `fo2`, glyph U+E149 (DECIMAL 57673),
> `objects\weapons\rifle\focus_rifle`, effects `effects\objects\weapons\rifle\focus_rifle`, FP graph
> `weapons\rifle\fp_focus_rifle\fp_focus_rifle`, HUD `ui\hud\focus_rifle` + `focus_rifle_*`, sounds
> `sound\weapons\focus_rifle_port`, catalog name `Focus Rifle`.
> STEP 4a WITH ME first: candidates in the config (provisional the Plasma Rifle, Halo 1's pick; alternatives the Sentinel
> Beam via Halo 4, the Sniper Rifle, the Plasma Pistol; peers Sentinel Beam, Beam Rifle, Sniper Rifle). Halo 2 has a
> pickable Sentinel Beam, the same mechanism (continuous instant beam, heat + battery), which Reach lacks: say what that
> changes about Halo 1's pick.
> NEW for this port: (1) THE CONTINUOUS BEAM AT 30/s: Halo 2 fires by the reset rule (B3), and 30/s fires 30/s (memory
> halo-ttk-legendary). MEASURE the rate in game anyway, as Halo 1 had to (its Sentinel Beam fired 15/s on the same tag);
> per-round values follow the measured rate; (2) HEAT + BATTERY, no magazine, Reach cools WHILE firing (Halo 1's
> stopwatch, the Halo 4 port's heat revisit): fit the heat under the reset rule and check it for heat x0.93 / x1.07 (B3);
> (3) donor the Sentinel Aggressor Beam (spew 30/s instant beam, heat + battery, 0 magazines, beam HUD) with the Beam
> Rifle's TWO zoom levels added (Reach 3.5x / 9.5x); the Beam Rifle is the alternative donor. Read the Spartan Laser's
> beam (A2) for Halo 2's beam / contrail machinery; (4) THE BEAM LOOK: Halo 1's beam recipe ('the best beam we have
> produced so far': the source's beam profile x its palette baked, one contrail whose texture sums the colour layers,
> motion by a secondary map) is an observation of Halo 1, read what Halo 2's contrails do first; (5) the glow that
> follows heat, Reach's scope with its two levels (h2_port_scope), and the AI: a sniper-class beam, so read the stock AI
> users of the Sentinel Beam and Beam Rifle before the firing profile (B6 rule 1).
> Then the COMMON DONE of "Step 8", "B7: what the Focus Rifle taught" and "Wave B: DONE" last.

### Step 9: C1 Storm Rifle ALONE -- wave C's pilot (prepared 2026-12-03)

User, 2026-12-03: "We continue with wave C. The rebuild can wait." ONE session, the wave's PILOT, with no other port
session on the H2 kit. Done before it: 14 ports (wave A, S1, the SAW rework, wave B). The 13-level rebuild has still NOT
run (the user's go). The Halo 4 route is HALF proven: the SAW rework already brought Halo 4's OWN FP animations onto both
Halo 2 species (h2_port_fp_anims kind 'h4': h4_fp_dump -> h1_fp_retarget's arm re-solve -> the Halo 1 writer; the Chief
needed no per-animation fix, the Dervish four). What C1 proves: the whole Halo 4 SOURCE (geometry, materials, CUI HUD,
Wwise sounds, numbers, AI) through the Halo 2 tools, with the Reach route's Halo 2 checks.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C1 Storm Rifle | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 8", plus "B7: what the Focus Rifle taught" and "Wave B: DONE", "SAW rework: what it taught" (the
Halo 4 FP route and its three Dervish rules), H1_PORT_PLAN "C1: what the Storm Rifle taught" (THE HALO 4 RECIPE: `h4:`
names, h4_tags, the storm_fp DROP list and ARM_AXES, CUI at 3 px a unit, Wwise events, the heat rule) and PORTING "Halo 1:
the Storm Rifle, the Halo 4 pilot" and "Halo 2: the SAW rework", memory hub-h2-ports, halo4-support-scoping, h4-port-kit.
COMMON DONE: as "Step 8", "C1: what the Storm Rifle taught" last, written for the eight Halo 4 ports after it.

### The Storm Rifle (C1), filled in -- ALONE, the wave's pilot

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the STORM RIFLE into Halo 2 (H2_PORT_PLAN.md wave C, #C1, "Step 9"). Source: Halo 4,
> `objects\weapons\rifle\storm_assault_carbine\storm_assault_carbine` (H4EK). You are wave C's PILOT: keep
> `c1_halo4_route.md` in the shared notes folder as the DMR kept b1_reach_route.md, and write "C1" for the eight after you.
> Your config: ports_h2/storm_rifle.py (a stub). Reserved: prefix `st2`, glyph U+E14A (DECIMAL 57674),
> `objects\weapons\rifle\storm_rifle`, effects `effects\objects\weapons\rifle\storm_rifle`, FP graph
> `weapons\rifle\fp_storm_rifle\fp_storm_rifle`, HUD `ui\hud\storm_rifle` + `storm_rifle_*`, sounds
> `sound\weapons\storm_rifle_port`, catalog name `Storm Rifle`.
> STEP 4a WITH ME first: candidates in the config (provisional the Plasma Pistol, Halo 1's pick; alternatives the Needler,
> the Covenant Carbine via Halo 4, the Sentinel Beam; peers Plasma Rifle, Brute Plasma Rifle, SMG, Needler). Halo 2 HAS
> the Plasma Rifle, the Storm Rifle's role twin, but Halo 4 has none, so a plasma-rifle family row only hands back Halo 2's
> numbers: say what that means for Halo 1's pick.
> NEW for this port: (1) THE HALO 4 SOURCE END TO END: `h4:` tags (h4_tags.py), ONE render model for world and FP (fine
> weld, B1), .material self-illum and control maps, the CUI HUD (3 px a unit; check Halo 4's own screen: no on-gun battery
> counter), Wwise sounds (`bank 'halo4'`, multi-layer fire events, shared flyby / impact banks; check every loop's RMS,
> B7); (2) THE FP ARMS by the SAW's kind 'h4' route, both species, its Dervish rules from the start (repose 'direction',
> hand_offset_anims, hold_fingers); render Halo 4's own arms beside ours before boot 1 and count hand-in-gun
> intersections; the FP position in `model_offset` (B1); (3) THE HEAT: Halo 4 drains heat while firing, and Halo 2 fires
> by the reset rule (B3): fit heat a round to Halo 4's shots-to-overheat under drain, check it at x0.93 / x1.07; Halo 4's
> manual vent has no Halo 2 twin (the overheat is the vent, as the Plasma Repeater); (4) donor the Plasma Rifle (spew,
> heat, battery, dual wield cleared, two-handed; the graph-less `.model`, B3; Elites hold `pr` one-handed); (5) the AI
> from Halo 4's m020 entry, its arc by B5 rule 1 if the bolt is ballistic.
> Then the COMMON DONE of "Step 9", "C1: what the Storm Rifle taught" last.

### Step 10: C2 Suppressor ALONE (prepared 2026-12-08)

User, 2026-12-08: "Storm Rifle Port is done. Prepare the next." ONE session, with no other port session on the H2 kit.
Done before it: 15 ports (wave A, S1, the SAW rework, wave B, C1). The 13-level rebuild has still NOT run (the user's go).
C1 proved the Halo 4 route into Halo 2 end to end: C2 is its first FOLLOWER, so "C1: what the Storm Rifle taught" is the
recipe and `ports_h2/storm_rifle.py` the section-by-section example. The Suppressor is a MAGAZINE automatic (no heat):
the Storm Rifle's heat rules do not apply, the SAW's (a Halo 4 magazine automatic on Halo 2's SMG) do.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C2 Suppressor | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 9", plus "C1: what the Storm Rifle taught" (its six route points apply from the start: above all
READ THE MATERIALS' FUNCTIONS and PIN THE FP BASE), the shared notes' `c1_halo4_route.md` (in the coordinator's notes
folder, beside `b1_reach_route.md`), "SAW rework: what it taught" (the chained yardstick and its two Balanced re-checks),
H1_PORT_PLAN "C2: what the Suppressor taught" and PORTING "Halo 1: the Suppressor, wave C2". COMMON DONE: as "Step 9",
"C2: what the Suppressor taught" last; the route's points that held for a second port become rules there
(port-findings-are-observations).

### The Suppressor (C2), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the SUPPRESSOR into Halo 2 (H2_PORT_PLAN.md wave C, #C2, "Step 10"). Source: Halo 4,
> `objects\weapons\rifle\storm_forerunner_smg\storm_forerunner_smg` (H4EK), on the Storm Rifle's Halo 4 route
> (`c1_halo4_route.md`, PORTING "Halo 2: the Storm Rifle, wave C1"; copy `ports_h2/storm_rifle.py` section by section).
> Your config: ports_h2/suppressor.py (a stub). Reserved: prefix `su2`, glyph U+E14B (DECIMAL 57675),
> `objects\weapons\rifle\suppressor`, effects `effects\objects\weapons\rifle\suppressor`, FP graph
> `weapons\rifle\fp_suppressor\fp_suppressor`, HUD `ui\hud\suppressor` + `suppressor_*`, sounds
> `sound\weapons\suppressor_port`, catalog name `Suppressor`, port_volume 0.16.
> STEP 4a WITH ME first: candidates in the config (provisional the SMG via the SAW's chain, --hop "Assault Rifle:Halo 4>
> Halo 3" --hop "SMG:Halo 3>Halo 2"; alternatives the Needler, the Sentinel Beam; peers SMG, Plasma Rifle, Needler, SAW).
> Halo 1 picked the Assault Rifle, which Halo 2 lacks. Show the chained rows beside the direct ones and re-check the two
> the SAW had to fix by hand (projectile speed: Halo 3's AR is 5x slower than its SMG; the cone by the sibling ratio).
> NEW for this port: (1) THE FIRST FOLLOWER of the Halo 4 route: every C1 point is an observation until it holds here
> (the materials' functions, `pin_base` + h2_fp_base_check, Halo 4 blends / Halo 2 cuts, h4_bank, the CUI px_per_unit,
> the rifle plate's `boxes`); say which held and which did not; (2) THE MATERIAL: Halo 1 found the Suppressor has NO
> colour map anywhere (`srf_char_forerunner_andrew`: diffuse = control df x albedo tint) and that the cache's shipped
> material is not H4EK's default (h4_cache_refs, h4_material_dump); the hardlight glow strips in Halo 2's own way
> (Halo 1's halo cards were a no-bloom workaround: check what Halo 2's shaders give first); (3) A MAGAZINE AUTOMATIC
> under the reset rule: 15/s on Halo 2's 30 Hz ticks, measure it (Halo 1 never ran its probe); the DECELERATING
> hardlight projectile (Halo 4's initial / final velocity over its range: Halo 2's projectile has both, read A3's slow
> bolt); (4) donor the SMG (spew, 1 magazine, 48 rounds), DUAL WIELD CLEARED, two-handed: Elites must hold it as a
> rifle, not the SMG's one-handed `smg` class (the Storm Rifle's Armed rule 6 and the SAW's `rifle` label); (5) the AI
> from Halo 4's m020 entry; the Armed set as C1 (shieldless Jackals, the Grunt half rate).
> Then the COMMON DONE of "Step 10", "C2: what the Suppressor taught" last.

### Step 11: C3 Boltshot ALONE (prepared 2026-12-13)

User, 2026-12-13: "The Suppressor port is done, prepare the next." ONE session, with no other port session on the H2 kit.
Done before it: 16 ports (wave A, S1, the SAW rework, wave B, C1, C2). The 13-level rebuild has still NOT run (the user's
go). The Halo 4 route is now RULES (C2's list); the Boltshot is its first PISTOL and its first CHARGED PAIR: a 10-round
magazine bolt and a charged 5-round blast that overheats the gun.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C3 Boltshot | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 10", plus "C2: what the Suppressor taught" (its six RULES and the FP-flash rule apply from the
start), the shared notes' `c2_suppressor_progress.md`, "A2: what the Spartan Laser taught" (Halo 2's charge trigger on a
player weapon), "B6: what the Plasma Launcher taught" (B6 rule 1: an AI cannot fire a charge trigger on a timed burst),
H1_PORT_PLAN "C3: what the Boltshot taught" and PORTING "Halo 1: the Boltshot, wave C3". COMMON DONE: as "Step 10", "C3:
what the Boltshot taught" last.

### The Boltshot (C3), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the BOLTSHOT into Halo 2 (H2_PORT_PLAN.md wave C, #C3, "Step 11"). Source: Halo 4,
> `objects\weapons\pistol\storm_stasis_pistol\storm_stasis_pistol` (H4EK), on the Halo 4 route (`c1_halo4_route.md`,
> C2's RULES; copy `ports_h2/suppressor.py` / `storm_rifle.py` section by section).
> Your config: ports_h2/boltshot.py (a stub). Reserved: prefix `bsh2`, glyph U+E14C (DECIMAL 57676),
> `objects\weapons\pistol\boltshot`, effects `effects\objects\weapons\pistol\boltshot`, FP graph
> `weapons\pistol\fp_boltshot\fp_boltshot`, HUD `ui\hud\boltshot` + `boltshot_*`, sounds `sound\weapons\boltshot_port`,
> catalog name `Boltshot`, port_volume 0.17.
> STEP 4a WITH ME first: candidates in the config (provisional ONE YARDSTICK PER MODE, Halo 1's pick: the Magnum for the
> bolt, the Shotgun for the charged blast; alternative the Plasma Pistol, whose uncharged / overcharged pair is the same
> shape and exists in both games; peers Magnum, Plasma Pistol, Shotgun, Mauler). Show the per-mode rows beside the Plasma
> Pistol's pair.
> NEW for this port: (1) THE CHARGED PAIR on a MAGAZINE: donor the Plasma Pistol (latch-autofire 0.6 s, two barrels =
> Halo 4's trigger) + ONE magazine element (10 rounds; the one block insert), or the Magnum + a second barrel: say which
> is cheaper after reading both. Halo 1 found the blast's heat 1.0 a shot = an overheat after EVERY blast, and that
> Halo 1 auto-reloads under the costliest trigger's rounds per shot (5 of 10): read how Halo 2 counts a second barrel's
> rounds and heat before boot 1 and ask me if a blast takes bolts out of the magazine; (2) THE BLAST'S PELLETS live in
> the Halo 4 projectile's `conical spread`, not the barrel; Halo 2 has both (the Shotgun's barrel), so choose; (3) THE
> CHARGE LOOK: Halo 4's plate `flaps` are a charge-driven overlay; read what Halo 2's FP graph does with overlays before
> baking the end pose into the full-charge animation (Halo 1's `node_from`); charge glows at the source effect's markers;
> and the materials' heat functions (C1 rule 2, not yet exercised by a magazine weapon) if the Boltshot's shader reads heat;
> (4) A PISTOL: one-handed, dual wield cleared, Halo 2's `pistol` class for Elites and the Chief; the FP base pin, the
> flash lift and the barrel's first person offset from C2 from the start; (5) THE AI: Halo 2's Elites already overcharge
> the Plasma Pistol (special fire), which is B6 rule 1's fix built in: read the stock Plasma Pistol's AI rows first, then
> Halo 4's m020 entry. The gun's own FP flashlight question belongs to the h2-gun-flashlight session: leave it there.
> Then the COMMON DONE of "Step 11", "C3: what the Boltshot taught" last.

### Step 12: C4 LightRifle ALONE (prepared 2026-12-15)

User, 2026-12-15: "The Boltshot port is done. Start the next one." ONE session, with no other port session on the H2 kit.
Done before it: 17 ports (wave A, S1, the SAW rework, wave B, C1-C3). The 13-level rebuild has still NOT run (the user's
go). The LightRifle is the first Halo 4 BURST rifle with a SCOPE: a 3-round burst unscoped, one shot scoped (Halo 4
`latch-zoom`: zoomed = another barrel). Halo 1 could not port the scoped mode (its burst is a charge); Halo 2 HAS a
Latch-Zoom trigger, so the scoped mode may be native here (UNVERIFIED: the port decides it).

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C4 LightRifle | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 11", plus "C3: what the Boltshot taught" (a second barrel shares the magazine, heat per shot,
the per-mode catalog rows, the impact CHAIN), the shared notes' `c3_boltshot_progress.md`, "B1: what the DMR taught" (the
Battle Rifle donor, burst to single shot, h2_port_scope), H1_PORT_PLAN "C4: what the LightRifle taught" and PORTING
"Halo 1: the LightRifle, wave C4" (the polyart scope tools, the burst-by-spew-time rule, the three Armed-boot looks).
COMMON DONE: as "Step 11", "C4: what the LightRifle taught" last.

### The LightRifle (C4), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the LIGHTRIFLE into Halo 2 (H2_PORT_PLAN.md wave C, #C4, "Step 12"). Source: Halo 4,
> `objects\weapons\rifle\storm_forerunner_rifle\storm_forerunner_rifle` (H4EK), on the Halo 4 route (`c1_halo4_route.md`,
> C2's RULES; copy `ports_h2/suppressor.py` / `boltshot.py` section by section).
> Your config: ports_h2/lightrifle.py (a stub). Reserved: prefix `lr2`, glyph U+E14D (DECIMAL 57677),
> `objects\weapons\rifle\light_rifle`, effects `effects\objects\weapons\rifle\light_rifle`, FP graph
> `weapons\rifle\fp_light_rifle\fp_light_rifle`, HUD `ui\hud\lightrifle` + `lightrifle_*`, sounds
> `sound\weapons\lightrifle_port`, catalog name `LightRifle`, port_volume 0.18.
> STEP 4a WITH ME first: candidates in the config (provisional the BATTLE RIFLE, one hop: Halo 4 storm_br <-> Halo 2's
> BR, both burst rifles with one zoom; alternatives the Magnum (Halo 1's pick), the Covenant Carbine, the Sniper Rifle;
> peers BR, Carbine, Magnum, Sniper, DMR). If the scoped mode is native, it needs a yardstick of its own (C3's ONE
> YARDSTICK PER MODE): show the burst's rows and the scoped shot's side by side.
> NEW for this port: (1) THE SCOPED MODE: read Halo 2's Latch-Zoom trigger (primary / secondary barrel, what the
> zoom switches) on the stock weapons that use it BEFORE choosing a donor: the Battle Rifle (burst, magazine 36) or the
> Covenant Carbine (2 barrels under latch-zoom). If Halo 2 cannot switch barrels on zoom, say so with the bytes and ask
> me (Halo 1 shipped the burst only); (2) THE BURST under the reset rule: Halo 2's BR burst mechanism against Halo 4's
> (rounds per burst, spew time); Halo 1's rule (burst rounds follow the spew TIME, start at 0.15 s) is an observation
> of Halo 1 -- measure Halo 2's; (3) THE POLYART SCOPE: Halo 4 scopes have no bitmaps; Halo 1's h4_polyart /
> h4_polyart_scope rasterize them, Halo 2's h2_port_scope (B1) places a scope: join the two; (4) THE FORERUNNER LOOK:
> the firing light-up (C1 rule 2: read the materials' FUNCTIONS -- a firing-driven glow may be one), the hardlight
> impact as C3's CHAIN (test on SAND and GLASS, not only metal), and Halo 4 fire events whose real sounds sit behind a
> SWITCH (listen-check thin fire sounds); (5) BEFORE the Armed boot check Halo 1's three looks the player never sees:
> the third-person muzzle flash, the hit flash (Halo 4's own damage response), a visible bolt; then the Armed rules for
> a TWO-handed port (shieldless Jackals, the Grunt half rate, every species at `--share 1`), the AI from Halo 4's m020
> entry. Elites hold it as a rifle.
> Then the COMMON DONE of "Step 12", "C4: what the LightRifle taught" last.

### Step 13: C5 Scattershot ALONE (prepared 2026-12-17)

User, 2026-12-17: "LightRifle port is done, start the next one." ONE session, with no other port session on the H2 kit.
Done before it: 18 ports (wave A, S1, the SAW rework, wave B, C1-C4). The 13-level rebuild has still NOT run (the user's
go); it now also carries the Suppressor's impact rework (eee72a8). The Scattershot is the Halo 4 route's first SHOTGUN:
a 5-shell magazine, 6 hardlight shards a shot that BOUNCE, close range.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C5 Scattershot | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 12", plus "C4: what the LightRifle taught" (its RULE list grows: a second barrel shares the
magazine), the shared notes' `c4_lightrifle_progress.md`, "A4: what the Mauler taught" (Halo 2's pellets and the Shotgun
yardstick), "B2: what the Needle Rifle taught" (Halo 2's supercombine, field = wanted - 1, and the player gates),
H1_PORT_PLAN "C5: what the Scattershot taught" and PORTING "Halo 1: the Scattershot, wave C5". COMMON DONE: as "Step 12",
"C5: what the Scattershot taught" last.

### The Scattershot (C5), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the SCATTERSHOT into Halo 2 (H2_PORT_PLAN.md wave C, #C5, "Step 13"). Source: Halo 4,
> `objects\weapons\rifle\storm_spread_gun\storm_spread_gun` (H4EK), on the Halo 4 route (`c1_halo4_route.md`, C2's
> RULES and C4's; copy `ports_h2/lightrifle.py` / `suppressor.py` section by section).
> Your config: ports_h2/scattershot.py (a stub). Reserved: prefix `ss2`, glyph U+E14E (DECIMAL 57678),
> `objects\weapons\rifle\scattershot`, effects `effects\objects\weapons\rifle\scattershot`, FP graph
> `weapons\rifle\fp_scattershot\fp_scattershot`, HUD `ui\hud\scattershot` + `scattershot_*`, sounds
> `sound\weapons\scattershot_port`, catalog name `Scattershot`, port_volume 0.19.
> STEP 4a WITH ME first: candidates in the config (provisional the SHOTGUN, Halo 1's pick, in both games; alternative
> the Energy Blade; peers Shotgun, Energy Blade, Mauler). Halo 2's Shotgun is the Mauler's yardstick too: show the
> Mauler's Balanced rows beside the Scattershot's so the two close-range ports stay apart.
> NEW for this port: (1) THE SHELL RELOAD: donor the Shotgun (latch, magazine, pellets; 12 -> 5 rounds, 10 -> 6
> projectiles). MEASURE how Halo 2's Shotgun reloads (shell by shell, the enter / loop / exit and the last shell) with a
> live probe BEFORE building the FP reload; Halo 1 lost three boots to reload theories built from shell counts (the
> user's rule: measure, do not guess); (2) THE SHARDS: they BOUNCE (Halo 2's projectile has ricochet / bounce fields:
> read the stock users first) and Halo 4's shard may carry TWO material response tables (`old material responses` +
> `material response`; Halo 4 reads the newer): read both in 4b; whether the shards SUPERCOMBINE is a question for me
> once you know what Halo 4's tag does (B2's field and the player gates exist); a random fuse that kills shards early
> changes the AI's reach (Halo 1); (3) SHORT RANGE in Halo 2's AI: the Shotgun's own firing ranges and Halo 4's m020
> entry side by side; Halo 1 judged reach by the projectile's MAXIMUM RANGE: check Halo 2's; (4) THE LOOK: the
> per-shot glow (Halo 4's eject_port flare), C4's glow rules from the start (decal_lift, a self_illum_map LEVELLED,
> Halo 4's firing light-up is an EFFECT), C3's impact CHAIN on SAND and GLASS, Halo 1's three unseen looks before the
> Armed boot; (5) the Armed rules for a TWO-handed port, every species at `--share 1`; Elites hold it as a rifle.
> Then the COMMON DONE of "Step 13", "C5: what the Scattershot taught" last.

### Step 14: C6 Binary Rifle ALONE (prepared 2026-12-20)

User, 2026-12-20: "Scattershot port is done, start the next one." ONE session, with no other port session on the H2 kit.
Done before it: 19 ports (wave A, S1, the SAW rework, wave B, C1-C5). The 13-level rebuild has still NOT run (the user's
go; memory incursion-all-games-plan: no all-13 Halo 2 rebuild until every Halo 2 port is done). The Binary Rifle is the
Halo 4 route's first SNIPER: a 2-round magazine, two zoom levels, a one-hit-kill fast beam.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C6 Binary Rifle | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 13", plus "C5: what the Scattershot taught" (three more RULES: decal_lift, the barrel `first
person offset` at the barrel TIP, the FP flash marker lifted and calibrated by poke; the one-tick FP flash; START_SQUADS),
the shared notes' `c5_scattershot_progress.md`, "B7: what the Focus Rifle taught" (two zoom levels on Halo 2's scope, a
sniper-class AI), "A2: what the Spartan Laser taught" (Halo 2's beam / contrail machinery), H1_PORT_PLAN "C6: what the
Binary Rifle taught" and PORTING "Halo 1: the Binary Rifle, wave C6" (the two-stage polyart scope, the contrail from the
muzzle). COMMON DONE: as "Step 13", "C6: what the Binary Rifle taught" last.

### The Binary Rifle (C6), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the BINARY RIFLE into Halo 2 (H2_PORT_PLAN.md wave C, #C6, "Step 14"). Source: Halo 4,
> `objects\weapons\rifle\storm_forerunner_sniper_rifle\storm_forerunner_sniper_rifle` (H4EK), on the Halo 4 route
> (`c1_halo4_route.md`, the RULES of C2 / C4 / C5; copy `ports_h2/lightrifle.py` / `scattershot.py` section by section).
> Your config: ports_h2/binary_rifle.py (a stub). Reserved: prefix `bi2`, glyph U+E14F (DECIMAL 57679),
> `objects\weapons\rifle\binary_rifle`, effects `effects\objects\weapons\rifle\binary_rifle`, FP graph
> `weapons\rifle\fp_binary_rifle\fp_binary_rifle`, HUD `ui\hud\binary_rifle` + `binary_rifle_*`, sounds
> `sound\weapons\binary_rifle_port`, catalog name `Binary Rifle`, port_volume 0.20.
> STEP 4a WITH ME first: candidates in the config (provisional the SNIPER RIFLE, Halo 1's pick, in both games;
> alternatives the Beam Rifle -- a heat weapon in Halo 2, so magazine ratios degenerate -- and the Rocket Launcher; peers
> Sniper Rifle, Beam Rifle, Spartan Laser). Halo 4's shot kills in one hit where Halo 2's Sniper Rifle needs a head or a
> second body shot on Legendary: show what the ratio does to that and let me choose.
> NEW for this port: (1) READ THE TRIGGER FIRST (C4's question for this gun): does Halo 4's Binary Rifle switch barrels
> on zoom (h2_trigger_barrels.py `--h4`)? Name every Halo 4 flag through its field name, never by bit (Halo 1's step 4a
> misread one). Donor the Sniper Rifle (latch, magazine, 2 zooms; 4 -> 2 rounds) unless the trigger says the Carbine's
> two-barrel shape; (2) THE TWO-STAGE POLYART SCOPE: one scope picture PER zoom level (Halo 1's `levels`; the user took
> stage 1's layout for both there), joined to Halo 2's h2_port_scope with C4's polyart route and B7's two levels; one
> aim reticle at every zoom, zoomed or unzoomed picked with me; (3) THE FAST BEAM: Halo 4's shot is a very fast
> projectile drawn as a beam; Halo 2's Sniper Rifle and the Spartan Laser show what Halo 2 offers (contrail, beam,
> tracer). Seen from the muzzle, not the eye: the barrel `first person offset` at the tip (C5 RULE) from boot 1; beam
> colours from a screenshot of a shot if the palettes read off; whether the source carries a visible aiming LASER and
> what Halo 2 can do with it -- read, then ask; (4) THE LOOK and SOUND: C4 / C5's glow RULES from the start, the
> impact CHAIN on SAND and GLASS, a Halo 4 event with several actions = layers, a pickup event in a shared bank
> (`weapon_sync`) before keeping a borrow; Halo 1's three unseen looks before the Armed boot; (5) THE AI: a
> sniper-class weapon -- read the stock users of the Sniper Rifle and Beam Rifle (Marines, Jackals) beside Halo 4's
> m020 entry before the firing profile; the Armed rules for a TWO-handed port, every species at `--share 1`,
> START_SQUADS on the level you test; Elites hold it as a rifle.
> Then the COMMON DONE of "Step 14", "C6: what the Binary Rifle taught" last.

### Step 15: C7 Railgun ALONE (prepared 2026-12-22)

User, 2026-12-22: "Binary Rifle port is done, continue with the next." ONE session, with no other port session on the H2
kit. Done before it: 20 ports (wave A, S1, the SAW rework, wave B, C1-C6). The 13-level rebuild has still NOT run (the
user's go; no all-13 Halo 2 rebuild until every Halo 2 port is done). Three ports are left: C7 Railgun, C8 Sticky
Detonator, C9 Incineration Cannon. The Railgun is the Halo 4 route's first CHARGED single shot: a 1-round magazine, a
0.75 s charge held and fired on release (Halo 4's charge-with-magazine), a fast slug with a blast. Halo 2 has NO
charge-with-magazine trigger: a Charge / Latch-Autofire trigger on a magazine weapon is UNTESTED here.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C7 Railgun | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 14", plus "C6: what the Binary Rifle taught" (its new RULES: the Arbiter hand start, `cut` on a
still-moving end, pip_w from the decoded sprite, count the seed graph's sound slots, the FP flash CALIBRATED not lifted,
the slow launch for a fast trail, the plate box over the donor's symbol, the cloned MUZZLE LIGHT read by hand), the shared
notes' `c6_binary_rifle_progress.md`, "A2: what the Spartan Laser taught" (Halo 2's Charge trigger on a player weapon,
the charge cue, the `missile` class teach), "B6: what the Plasma Launcher taught" (rule 1: an AI cannot fire a charge
trigger on a timed burst), "C3: what the Boltshot taught" (the AI and a charge: the user's 'enemies fire normally'),
H1_PORT_PLAN "C7: what the Railgun taught" and PORTING "Halo 1: the Railgun, wave C7". COMMON DONE: as "Step 14", "C7:
what the Railgun taught" last.

### The Railgun (C7), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the RAILGUN into Halo 2 (H2_PORT_PLAN.md wave C, #C7, "Step 15"). Source: Halo 4,
> `objects\weapons\rifle\storm_rail_gun\storm_rail_gun` (H4EK; the campaign twin `storm_rail_gun_pve` carries the AI
> entry -- read step 11 under BOTH names, and diff the two before 4a), on the Halo 4 route (`c1_halo4_route.md`, the
> RULES of C2 / C4 / C5 / C6; copy `ports_h2/binary_rifle.py` / `boltshot.py` section by section).
> Your config: ports_h2/railgun.py (a stub). Reserved: prefix `rg2`, glyph U+E150 (DECIMAL 57680),
> `objects\weapons\support_high\railgun`, effects `effects\objects\weapons\support_high\railgun`, FP graph
> `weapons\support_high\fp_railgun\fp_railgun`, HUD `ui\hud\railgun` + `railgun_*`, sounds `sound\weapons\railgun_port`,
> catalog name `Railgun`, port_volume 0.21.
> STEP 4a WITH ME first: candidates in the config (provisional the ROCKET LAUNCHER, Halo 1's pick; alternatives the Flak
> Cannon (Fuel Rod), the Sniper Rifle, the Beam Rifle; peers RL, Sniper, Fuel Rod, Spartan Laser). Show the slug and its
> blast as separate rows (C3's per-mode way if the two need two yardsticks), heads beside bodies (C6's 4a tool).
> NEW for this port: (1) THE CHARGE ON A MAGAZINE: read the trigger (h2_trigger_barrels.py `--h4`) and Halo 2's
> Charge / Latch-Autofire triggers on the stock weapons and the Spartan Laser port BEFORE choosing the donor (the
> Rocket Launcher: magazine, two-handed, 2 barrels; or the Spartan Laser port's charge shape). Then MEASURE on boot 1
> with a live probe: does a release while charged fire? does the charge hold? does a press during the reload charge?
> (Halo 1 lost the release and needed a halo1.dll charge latch -- if Halo 2 needs a dll patch, stop and ask me; the
> enhancer owns dll options); (2) THE CHARGE CUES: the charge cue reads FULL ~0.25 s before the shot (the user's
> reaction-time rule from Halo 1); Halo 4's on-gun display may be a METER (texture R = shape, A = fill: the Storm
> Rifle's `meters` / C1 rule 2 functions); the charge seen on ENEMIES needs a third-person cue (Halo 1's
> `charge_light` attachment; A2's `primary_charged` attachments); (3) THE SLUG: a fast projectile -> C6's slow launch
> for its trail, the barrel `first person offset` at the tip, its blast (area, its own HIT FLASH: Halo 1's rocket
> template had none, the user wanted it strong); the cloned MUZZLE LIGHT recoloured from Halo 4's firing light from
> the start (C6); (4) THE LOOK and SOUND: the glow RULES, the impact CHAIN on SAND and GLASS (test a stock twin first:
> Outskirts' glass stops the stock Sniper), h4_bank with fire at gain -9 to start, the seed graph's sound slots
> counted; (5) THE AI: Halo 4's _pve entry (rate 0, the WDM rule in Halo 1) beside Halo 2's Rocket Launcher users; a
> charge weapon -- whether enemies charge or fire at once is my call (C3: 'enemies fire normally'), B6 rule 1 holds;
> the `missile` class teach (A2's CLASS_DONORS: Jackal copies the rifle, Brute the Brute Shot's support); the Armed
> rules for a TWO-handed port, every species at `--share 1`, START_SQUADS.
> Then the COMMON DONE of "Step 15", "C7: what the Railgun taught" last.

### Step 16: C8 Sticky Detonator ALONE (prepared 2026-12-23)

User, 2026-12-23: "The Railgun port is finished, continue with the next." ONE session, with no other port session on the
H2 kit. Done before it: 21 ports (wave A, S1, the SAW rework, wave B, C1-C7). The 13-level rebuild has still NOT run (the
user's go; no all-13 Halo 2 rebuild until every Halo 2 port is done). Two ports are left: C8 Sticky Detonator, C9
Incineration Cannon. The Sticky Detonator is the Halo 4 route's first ONE-HANDED EXPLOSIVE and its first REMOTE
detonation: a 1-round pistol that fires an arcing sticky charge on the first press and detonates it on the second
(Halo 4's double-latch-tether trigger). Halo 2 has NO tether trigger and no remote detonation (untested); Halo 1 made it
a stick + fuse (its option A, the user's pick). It has NO ai\generic entry in any Halo 4 map: a Halo 2 stand-in.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C8 Sticky Detonator | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 15", plus "C7: what the Railgun taught" (its RULES: cues full AT the charge for a release-fired
trigger, `overlay_resolve` for a drifting overlay hand, a source's burst look may be another weapon's (the frag), the 3P
label read per species, `h2_fp_anims_proof.py` for h2_port_fp_anims changes), the shared notes'
`c7_railgun_progress.md`, "B6: what the Plasma Launcher taught" (the STICKY bolt, the stuck group, rules 1-2: the charge
AI and the explosive's close-range freeze), "B4: what the Grenade Launcher taught" (Reach's hold-to-detonate as the
charged pair, the fuse rules, rule 4: a 1-round HUD's low clip cutoff 0), "C3: what the Boltshot taught" (the Halo 4
route's PISTOL: one-handed graphs, the Arbiter hand on a pistol), H1_PORT_PLAN "C8: what the Sticky Detonator taught"
and PORTING "Halo 1: the Sticky Detonator, wave C8". COMMON DONE: as "Step 15", "C8: what the Sticky Detonator taught"
last.

### The Sticky Detonator (C8), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the STICKY DETONATOR into Halo 2 (H2_PORT_PLAN.md wave C, #C8, "Step 16"). Source: Halo 4,
> `objects\weapons\pistol\storm_sticky_detonator\storm_sticky_detonator_pve` (H4EK; the multiplayer twin
> `storm_sticky_detonator` -- DIFF the two before 4a: in Halo 1 they differed only in the projectile + damage, MP 10 -> 15
> wu/s, 240 explosion_large; _pve 24 -> 10, 500 explosion_small; pick with me), on the Halo 4 route (`c1_halo4_route.md`,
> the RULES of C2 / C4 / C5 / C6 / C7; copy `ports_h2/boltshot.py` (the pistol) / `railgun.py` section by section).
> Your config: ports_h2/sticky_detonator.py (a stub). Reserved: prefix `sd2`, glyph U+E151 (DECIMAL 57681),
> `objects\weapons\pistol\sticky_detonator`, effects `effects\objects\weapons\pistol\sticky_detonator`, FP graph
> `weapons\pistol\fp_sticky_detonator\fp_sticky_detonator`, HUD `ui\hud\sticky_detonator` + `sticky_detonator_*`,
> sounds `sound\weapons\sticky_detonator_port`, catalog name `Sticky Detonator`, port_volume 0.22.
> STEP 4a WITH ME first: candidates in the config (provisional the PLASMA GRENADE with the Rocket Launcher for the holes,
> Halo 1's family rule; alternatives the Rocket Launcher, the Flak Cannon (Fuel Rod); peers Brute Shot, RL, Fuel Rod).
> Show the charge's impact and its burst as separate rows, heads beside bodies (C6's 4a tool), MP beside _pve.
> NEW for this port: (1) THE DETONATION: read Halo 4's trigger (h2_trigger_barrels.py `--h4`: double-latch-tether) and
> every Halo 2 trigger type, the plasma grenade's and the B6 bolt's stick flags and attached detonation, and Halo 2's
> projectile fuse rules ('when at rest' = stuck, 'after first bounce') BEFORE choosing. Then bring me the OPTIONS with
> what each loses: Halo 1's stick + fuse (0.5 s when at rest; all damage in the burst; shields / force fields detonate
> at once), the charged pair (B4), anything else the read turns up. If a real second-press detonation needs a halo2.dll
> patch, STOP and ask me: the enhancer owns dll options (the Railgun's h2-charge-latch-dll session is the pattern);
> (2) ONE-HANDED: the port's own FP graph on the pistol (C3's Boltshot: the Arbiter hand start, finger_from /
> finger_turn), Halo 4's fire_1 + fire_2 charged sequence (Halo 1 made it ONE animation with the detonate press at
> ~stick + 0.5 s and its own cue sound), the 3P label read per species (C7); dual wield cleared unless Halo 4 allows it;
> (3) THE EMPTY GUN: a 1-round gun whose loaded charge is visible -- read whether Halo 2 has an empty idle or a
> first-person ammunition overlay picked by rounds (Halo 1 had neither in a usable form; the user kept it); Halo 4's
> on-gun SCREEN (a meter? C1 rule 2 functions, Halo 2's HUD inputs carry no charge: B6 rule 6);
> (4) THE LOOK and SOUND: the charge's glow RULES and its blink, the burst (the frag look if Halo 4's is built from it,
> C7), its HIT FLASH, the impact CHAIN on SAND and GLASS (a stock twin first), the cloned muzzle light read by hand;
> h4_bank with fire at gain -9; Halo 1's sound lessons (a Halo 4 fire event can mix the wrong layers -- offer
> candidates from DIFFERENT material, not mixes; the tag's gain modifier above the PCM ceiling); count the seed graph's
> sound slots; B4 rule 4 (the 1-round HUD's low clip cutoff 0);
> (5) THE AI: NO Halo 4 entry -- pick a Halo 2 stand-in with me (the Brute Shot's, the Plasma Launcher port's, the
> plasma pistol's) and record why; B6 rule 2 from the start (danger radius 0, minimum firing range 0.5); whatever the
> detonation becomes, enemies must be able to fire it (B6 rule 1); the class teach; the Armed rules for a ONE-handed port
> (shielded Jackals are fine: the user's crouch rule is for two-handed weapons in Halo 2), every species at `--share 1`,
> START_SQUADS.
> Then the COMMON DONE of "Step 16", "C8: what the Sticky Detonator taught" last.

### Step 17: C9 Incineration Cannon ALONE -- the last Halo 2 port (prepared 2026-12-24)

User, 2026-12-24: "The Sticky Detonator port is done, start the next one." ONE session, with no other port session on the
H2 kit. Done before it: 22 ports (wave A, S1, the SAW rework, wave B, C1-C8). The 13-level rebuild has still NOT run and is
NOT part of this port: it waits for the user's go after this one. The Incineration Cannon is the Halo 4 route's first
CLUSTER weapon: a 1-round launcher whose flat shell bursts and throws 5 bomblets. In Halo 1 the bomblets were PROJECTILE
parts of the burst effect; in Halo 2 B4 rule 1 (one port's observation) says a projectile spawned by an effect never runs
its fuse and bursts only when destroyed. That is this port's open question.

| session | weapon | test levels (`--level` on EVERY h2_port_test_map run) |
|---|---|---|
| 1 | C9 Incineration Cannon | 03a_oldmombasa, Outskirts (Chief, Marines; Armed Jackal / Brute / Drone) + 04a_gasgiant, The Arbiter |

COMMON READING: as "Step 16", plus "C8: what the Sticky Detonator taught" (the RIGHT hand of the Arbiter checked too, a
cloned effect's light duration / decal lifetime / lens flares read before calling it own, `backpack_ink`, reload_mult from
the BUILT animation, `cut` at Halo 4's own allow-interruption frame), the shared notes' `c8_sticky_detonator_progress.md`,
"C7: what the Railgun taught" (the last two-handed Halo 4 launcher: the ROCKET ratio per part, the Dervish wrist), "B4: what
the Grenade Launcher taught" (rule 1: what a Halo 2 effect part can and cannot be), "C4: what the LightRifle taught" and
"C6: what the Binary Rifle taught" (the polyart scope, the reticle pair by zoom), H1_PORT_PLAN "C9: what the Incineration
Cannon taught" and PORTING "Halo 1: the Incineration Cannon, wave C9". COMMON DONE: as "Step 16", plus the CLOSE-OUT
RE-CHECK below, "C9: what the Incineration Cannon taught" last.

CLOSE-OUT RE-CHECK, before saying the port is done (the user had to ask for it after C7 AND C8, and both times it found
gaps): (a) every pipeline step against the sections of railgun.py / sticky_detonator.py, the two writing steps re-run and
reading 'already'; (b) step 4b's FINAL re-run read ROW BY ROW, lists 2 to 5, a decision recorded for every row -- for the
shell AND the bomblet (Halo 1's template diff never saw the bomblet); (c) every tool or scratch script a record leans on
committed, and nothing else of this port left uncommitted.

### The Incineration Cannon (C9), filled in -- ALONE

> [PREFACE: the "Running ports in parallel" rules (kit lock, shared records, one test level at a time), with no other
> port session running; your levels = Outskirts (03a_oldmombasa, Chief) and The Arbiter (04a_gasgiant)]
> Port the INCINERATION CANNON into Halo 2 (H2_PORT_PLAN.md wave C, #C9, "Step 17"). Source: Halo 4,
> `objects\weapons\support_high\storm_forerunner_incineration_launcher\storm_forerunner_incineration_launcher` (H4EK; look
> for `_pve` / `_knight` variants and diff them before 4a), on the Halo 4 route (`c1_halo4_route.md`, the RULES of C2 / C4 /
> C5 / C6 / C7 / C8; copy `ports_h2/railgun.py` (two-handed launcher) and `lightrifle.py` / `binary_rifle.py` (the scope)
> section by section).
> Your config: ports_h2/incineration_cannon.py (a stub). Reserved: prefix `ic2`, glyph U+E152 (DECIMAL 57682),
> `objects\weapons\support_high\incineration_cannon`, effects `effects\objects\weapons\support_high\incineration_cannon`,
> FP graph `weapons\support_high\fp_incineration_cannon\fp_incineration_cannon`, HUD `ui\hud\incineration_cannon` +
> `incineration_cannon_*`, sounds `sound\weapons\incineration_cannon_port`, catalog name `Incineration Cannon`,
> port_volume 0.23.
> STEP 4a WITH ME first: candidates in the config (provisional the ROCKET LAUNCHER, Halo 1's pick; alternative the Flak
> Cannon (Fuel Rod); peers RL, Fuel Rod, the Railgun port). Show the shell's impact, its burst and ONE bomblet as separate
> rows, then the whole cluster at 0 / 1 / 3 / 5 bomblets hitting, heads beside bodies. Halo 1's reading of Halo 4: shell
> 200 impact + 40..240 over 0.75 -> 2.0; 5 bomblets at 5 wu/s, 0.2 s later, 30..120 over 0.61 -> 1.25 each; no burn
> anywhere. Re-read it, do not copy it.
> NEW for this port: (1) THE CLUSTER: read first, in the tags and H2EK, every Halo 2 way for a burst to release projectiles
> (effect parts; stock weapons and objects that do it; the projectile's own fields; a barrel firing several projectiles)
> and what B4 rule 1 leaves open: a bomblet that needs no fuse because it bursts on contact, at its maximum range, or below
> its minimum velocity. Bring me the OPTIONS with what each loses BEFORE building, the merged single blast among them. Try
> one candidate bomblet on boot 1 and MEASURE it: the units of an effect part's velocity (Halo 1's are per tick), who is
> credited with the kill, whether all five burst every time. If it needs a halo2.dll patch or a script, STOP and ask me;
> (2) THE SHELL: Halo 4's flat flight; C6's slow launch if it is fast; its trail from the muzzle (Halo 1's 'trail' was a
> light volume, not the contrail: name the part before changing it); its own HIT FLASH (Halo 1: the user found the first
> one 'underwhelming, fit the theme');
> (3) THE LOOK: orange through the whole CHAIN (C3: material effects, response slots, burn decals; SAND and GLASS, a stock
> twin first); the FIRING and the RELOAD glow (in Halo 1 the user called a glow that fades over the reload 'perfect'; read
> which Halo 2 weapon functions can drive one before choosing); the muzzle flash CALIBRATED, not lifted (Halo 1's marker
> sat 17 cm inside the barrel); the cloned muzzle light read by hand (C6);
> (4) THE SCOPE, Halo 1's costliest item (4 boots lost to eyeballed fits): Halo 4's polyart scope by C4's / C6's recipe,
> 1.8x zoom, MEASURED with h4_scope_bands.py against Halo 4 screenshots (the ones used for Halo 1 if they still exist,
> otherwise ask me for them) before the first boot that shows it; the reticle pair by zoom if Halo 4 has two;
> (5) HUD and SOUND: the ammo meter from Halo 4's own art, B4 rule 4 (a 1-round HUD's low clip cutoff 0), `backpack_ink`;
> h4_bank with fire at gain -9, the projectile's own bank (`proj_forerunner_incinerator`), the pose events (one is empty),
> the zoom sounds repointed, the seed graph's sound slots counted;
> (6) THE AI: Halo 4's m020 entry beside Halo 2's Rocket Launcher users; B6 rule 2 from the start (danger radius 0 on the
> shell AND the bomblet, minimum firing range 0.5); the `missile` class teach (A2 / C7), the 3P label read per species; the
> Armed rules for a TWO-handed port (shieldless Jackals), every species at `--share 1`, START_SQUADS.
> Then the COMMON DONE of "Step 17" with its CLOSE-OUT RE-CHECK, "C9: what the Incineration Cannon taught" last.

## Hand-off prompt for a weapon session

> Port the <WEAPON> into Halo 2 (H2_PORT_PLAN.md, wave <X>, #<n>). Source: <game>, `<tag>`.
> Read sprint_toolkit/H2_PORT_PLAN.md (phase 0 first), PORTING.md "## Halo 2" (the SAW's
> pipeline) and memory h2-port-phase0, halo2-weapon-port-donor, halo2-loose-tag-format,
> port-findings-are-observations, shared-worktree-commits first. Your config is
> sprint_toolkit/ports_h2/<key>.py: its reservations are fixed -- use them; edit only that file.
> Set its status to 'in progress'. Step 4a first: lay out the provisional yardstick and its
> alternatives side by side and let me pick. Test on one level with h2_port_test_map.py. When
> done: residency (all 13), catalog entry, enhancer hand-off, PORTING, memory, port_backup
> --game h2, status 'done', and add what the weapon taught to this plan.

### The Assault Rifle pilot (wave A1), filled in

> Port the ASSAULT RIFLE into Halo 2 (H2_PORT_PLAN.md, wave A, #A1, the PILOT of the Halo 2 port
> pipeline -- it runs ALONE; no other port session at the same time). Source: Halo 3,
> `objects\weapons\rifle\assault_rifle\assault_rifle` (H3EK; the AR also exists in Halo 1 -- the
> user chose the Halo 3 source on 2026-10-20).
> Read sprint_toolkit/H2_PORT_PLAN.md (Phase 0 first, all of it), PORTING.md "## Halo 2" (the
> SAW's pipeline, end to end, and "Halo 2 ports from here on: phase 0"), the Halo 1 wave-A pilot's
> Halo 3 tooling (H1_PORT_PLAN.md "Pilot A1: what wave A inherits"; PORTING "Halo 1: the SMG, the
> wave-A pilot": h3_rm_to_jms / h1_h3_weapon_model / h1_fp_retarget / h3_anim_decode /
> h1_port_sounds), sprint_toolkit/h2_phase0/*.md, and memory h2-port-phase0,
> halo2-weapon-port-donor, halo2-loose-tag-format, halo2-modding-toolchain, halo-port-own-messages,
> port-findings-are-observations, shared-worktree-commits.
>
> Your config is sprint_toolkit/ports_h2/assault_rifle.py (a stub): set `'status': 'in progress'`
> first (one small commit), fill its sections as you build, and edit no other port's config.
> Reserved (use exactly these): message prefix `ar2` (`ar2_pickup` ...; the first prefix whose
> length differs from its donor's -- h2_stringid renames it, verified by tool; confirm in game),
> pickup glyph U+E13E (DECIMAL 57662 for `tool replace-font-char`), weapon folder
> `objects\weapons\rifle\assault_rifle`, effects `effects\objects\weapons\rifle\assault_rifle`, FP
> graphs `objects\characters\{masterchief,dervish}\fp\weapons\rifle\fp_assault_rifle\fp_assault_rifle`,
> HUD `ui\hud\assault_rifle` + bitmaps `assault_rifle_*` (meter, bkd, reticle, backpack, blank),
> sounds `sound\weapons\assault_rifle_port`, catalog name `Assault Rifle`.
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Candidates (the config's yardstick.candidates): provisional the SMG (one hop: Halo 3 SMG <->
> Halo 2 SMG; balance_SMG_Halo3_to_Halo2.json exists), alternatives the Battle Rifle and the Plasma
> Rifle, no direct yardstick (Halo 2 has no AR). Read the H3EK AR / SMG / BR / plasma rifle and the
> H2EK SMG / BR / plasma rifle tags; put each candidate's ratio-rule result side by side per value
> (damage per round AND per second, rate, magazine / reserve -- watch the carry: H2 SMG 240 vs H3 AR
> 384, and the AR is not dual-wieldable --, reload, error / spread, velocity / range, aim assist,
> melee) and the time to kill against the step-5b peers (SMG, BR, Plasma Rifle, Brute Plasma Rifle,
> SAW). I pick; record it in yardstick['pick'] / ['reason'] and PORTING.
>
> What the pilot builds for the first time -- generalize the tools as you go, that is what a pilot
> is for, each shared-tool change proven (`h2_port_tool_proof.py --tag X --rev <commit> --steps <step>`: the
> SAW must stay byte-identical) and committed at once by path:
> 1. GEOMETRY from Halo 3: a `kind: 'h3'` reader in h2_port_geometry.py (H3 render model -> H2
>    JMS 8210). DECIDE THE SKELETON: Halo 3's FP arms ARE Halo 2's for both species (0.4), so the AR
>    can carry its OWN FP node set (gun, magazine, ophandle, safety, switch) and its OWN Halo 3
>    animations -- or the SAW route (the mesh on a donor's skeleton -- the H2 SMG's gun /
>    charging_handle / magazine / stock -- and the donor's graphs retimed). Prefer the own route;
>    record why if it fails.
> 2. FIRST-PERSON ANIMATIONS onto BOTH species: H3's masterchief AND dervish fp_assault_rifle graphs
>    into Halo 2 graphs (node-for-node; the H2 codec-3 writer in h2_anim.py / h2_anim_retime.py, or
>    tool `fp-model-animations` from exported JMA -- untested; the dervish arms JMS is version 8209).
>    Checked in game on a Chief level (03a) AND an Arbiter level (04a).
> 3. TEXTURES from Halo 3 (`kind: 'h3'` in h2_port_textures.py; a Halo 3 normal map -> a Halo 2
>    HEIGHT bump, seeded tags), SOUNDS from Halo 3 (Halo 1's h1_port_sounds found the H3 FMOD audio;
>    Halo 2 imports classic Opus, h2_port_sounds.py), the HUD (meter for 32 rounds, the plate, the
>    reticle from H3's chud), the glyph, the messages.
> 4. The weapon tag: donor PROPOSED = H2 `objects\weapons\rifle\smg\smg` (spew, 1 magazine / 1
>    trigger / 1 barrel, ammo HUD; clear `can be dual wielded`) -- the yardstick's own tag, so step 4b
>    mostly vanishes. Dual wield is n/a (the AR never had it).
> 5. RESIDENCY in all 13 levels, 01b included: `h2_port_residency.py assault_rifle --write`
>    (palette entry only; 01b is at the 128-placement cap), `--check` on built maps.
> 6. AI (step 11): Halo 3's ai\generic AR entry exists (010_jungle). Halo 2's `ai\generic` needs a
>    block-append tool for character tags (0.5: Weapons Properties + Firing Pattern Properties) --
>    build it or record it as deferred; the Halo 2 ARMED CARDS are the enhancer session's to add
>    (tell the "Halo enhancer project" session what the port needs; never edit its files).
> Tests: `python h2_port_test_map.py assault_rifle --level 03a --stage` (CLASSIC; restore with
> `--restore 03a`), then 04a for the Arbiter; exhaust map data before asking me for a boot. No
> full 13-level rebuild until I say so. When done: catalog entry (`make_port_catalog_h2.py
> assault_rifle --write`, which you generalize for the AR's table), the enhancer hand-off, PORTING
> notes, memory, `python port_backup.py --game h2`, status 'done', and "A1: what the Assault Rifle
> taught" in H2_PORT_PLAN.md (every tool you generalized, every observation) before wave A2 starts.

## A1: what the Assault Rifle taught (2026-10-20/21, the pilot, DONE)

The Halo 3 AR is a complete Halo 2 port: `ports_h2/assault_rifle.py` (status 'done'), tested in
game, CLASSIC, in five boots on 03b (Chief) and 04a (Arbiter), plus Armed tests on 04a; the user
confirmed every item (record below). Residency: palette entry in all 13 levels; it SHIPS with
the batched 13-level rebuild (user's go) -- `h2_port_residency.py --check` on the shipped maps then.
Backup `F:\HaloPortBackups\2026-10-21_ar-h2`. Enhancer hand-off sent ("Halo enhancer project":
catalog keys, volume marker 'Assault Rifle' 0.02, the Grunt rifle class). Enhancer's reply
(2026-10-21): nothing to write now -- it reads the catalog entry and files directly; the AR's Halo 2
CARDS (donor SMG) need a BUILT level carrying the port, so **ping the "Halo enhancer project" session
after the batched 13-level rebuild** and it derives them (port_cards).

**Step 4a (user): yardstick the SMG**, spread by the SIBLING ratio (the raw SMG ratios put
minimum error 0.4 above the cone's lower bound 0.08 -> 0.1 / 0.1-3 = Halo 3's own). Halo 2's scale
is ~Halo 3's for every candidate (most ratios x1): balanced damage 7.125, ammo 32 / 96 / 384, rate
10, reload 58 frames (x1). TTK beside the peers (h2_ar_ttk_4a.py, legendary, body): Elite 2.10 s
(H2 SMG 2.07, BR 3.15, PR 4.76, SAW 0.95).

**The route: the AR's OWN skeleton and OWN Halo 3 animations, both species** -- the 0.4 claim held.
New tool `h2_port_fp_anims.py`: Halo 3's FP graphs (h3_fp_pose) composed into model space and
written as H2 source animations (JMA 16394: ABSOLUTE frames; tool drops the last frame; .jmm base,
.jmo overlay), imported by Bungie's `tool fp-model-animations <source> <arms dir> <weapon dir>`.
Nodes left out of an H3 animation take the render models' binds. The graph is SEEDED from the H2
BR's: an import over an existing tag keeps its blend screen (pitch_and_turn), sound references
and same-name frame events (a from-scratch tag has none and reported "post-processing failed").
Masterchief 16 animations / 43 nodes (switch included), dervish 15 / 37 -- placement, every
animation and the reload confirmed for both. Bungie's own source animations exist in
`H2EK\data\digsite` (the format came from them).

**Tools generalized** (each proven on the SAW, `--include saw` -- the SAW is 'rework' and the
proofs otherwise skip it; arp1-arp6, only tool's own re-import noise ever differed):
- h2_port_geometry kind 'h3' (own skeleton; world_permutation / world_region = the world
  .model's -- the BR's `base` / `gun`; name symbols `=?` on the counter digits);
- h2_port_textures kind 'h3' (signed-DXN bump re-centred, shaders reseeded each run,
  'color_premul' for additive layers); bump gain 1.0 = the SMG's slope (user: 1.6 'rough');
- h2_port_weapon: wiring {'nth'} / {'every'}, `string_ids` (the 3P label);
- h2_tagfield: cached ABSOLUTE offsets are now VALIDATED (the SAW's barrel offsets wrote nothing
  into the SMG-shaped AR) + per-tag cache; vector types (the FP offset);
- h2_jms reads 8205 / 8209 / 8210; h2_port_reticle `h3_art` (+ `target_ink`), sequence indices 0;
  h2_port_hud_plate moves a plate named twice; h2_port_sounds `h3_bank` (Halo 3's bank, 48 kHz);
  h2_port_glyph `colour` / `style` 'h2' / `--redraw`; make_port_catalog_h2 `value_overrides`;
- NEW h2_graph_teach.py (a 3P graph taught a weapon class), h2_port_test_map `--armed all`;
  h2_port_tool_proof `--include`.

**Observations (one port each -- check them on the next):**
1. DONOR SHAPE: weapon = the SMG's clone, world .model + HUD + collision = the BR's (single,
   two-handed; the SMG's HUD names its plate x4 / meter x2 for dual wield).
2. 3P LABEL: the BR's `rifle` / `br` (stock; Halo 3's `ar` exists in no H2 graph). Allies take a
   weapon only if their 3P graph holds its class: Elites / Marines did; the GRUNT graph had no
   `rifle` at all (it refuses H2's own BR) -> user: teach it -> h2_graph_teach cloned `pistol` as
   `rifle` (pr -> br) in all 20 modes of H2EK grunt.model_animation_graph (a SHARED Bungie tag:
   every rifle-class weapon is now Grunt-tradeable; stock kept in E:\HaloBackups\h2_graph_teach).
   Confirmed in game. The loose jmad mode tree is decoded in its docstring (IINA / SSTA struct
   descriptors in the data stream).
3. AI data: `ai_firing_profile.py --h2-port` (the Armed session's) over the H2 SMG; the ally give
   needs it in the BUILT map (the first test map predated it).
4. FP OFFSET: Halo 3's own animations still need Halo 2's offset: user -> -0.01, 0, -0.03.
5. CROSSHAIR: the ratio rule on the HUD art (H3 sprite x H2 BR / H3 BR, the same via the SMG)
   gave 145 px -- 'too big'; user measured Halo 3's on-screen 72 px (1080p) -> target_ink 64 =
   Halo 3's on-screen size. Balanced spread = default here, so no balanced enlargement.
6. PICKUP GLYPH: a new codepoint is drawn as written (stock icons are tinted somewhere else) -> drawn
   in the HUD blue; Bungie's style = outline + the mesh's feature lines; tool's encoder WHITENS
   semi-transparent pixels, and a dithered body (no runs, 8.3 KB) SHEARED in game -> solid body
   (2.3 KB, Bungie's 1.9-2.7 KB). Confirmed. The SAW's glyph is still white (its rework).
7. HOLO DISPLAY: an opaque template drew every layer's square -> Bungie's additive plasma_illum +
   premultiplied bitmaps (fixed the colours too, user).
8. MUZZLE: no drop needed (the SAW's 1.40 = the SMG gun node's own offset; markers are
   node-relative). Sounds: Halo 3's per-shot ar_fire (no loop cut). Message prefix `ar2` is the
   SMG's length -- the length-aware rename is still unconfirmed in game.
9. HIT EFFECT / SCREEN FLASH: Halo 1's rule has no target here -- Halo 2's shield-hit particles
   are 'only in third person'; the screen flash is the stock SMG's (fired faster by the SMG).
   Unchanged, as Halo 1 left flashes.
10. Not done / approximations: H3 frame events -> the BR seed's (melee primary keyframe 5 vs 4; no
   reload keyframe = H2 convention); no sprint animation (H3 has none); posing sounds unused (the
   BR seed cues none); ammo counter digits = the BR's counter shaders; camo untested (the user's
   no-Arbiter-camo dll patch).

**The Armed test standard (user, 2026-10-21): `h2_port_test_map.py <key> --level L --armed all
--stage`** -- every species' base character added to the scenario AND master AI resource palettes
(tool builds the palette from the AI resource), and the species dealt PER STARTING LOCATION over the
squads nearest the start (h2_armed_test; per squad gave species to squads the script places later).
04a: Elite, Grunt, Jackal, Brute, Drone, Flood at the start -- all fire the AR (user).
Test levels: 03a / 03b / 07a are the Armed session's SAW tests; one level per session.
**Close-out re-check (user, 2026-10-21: 'every ported step, especially 4b; any tool left
uncommitted').** Step 4b had NOT run: `port_field_audit.py --game h2` was the SAW's; `--port` now
reads ports_h2 configs too (`--port assault_rifle`, the config's `field_audit`). It found:
- **a real bug**: the bloom ramp (0.5 / 0.5) had gone into Halo 2's DUAL-weapon error ramp (barrel
  `acceleration / deceleration time` nth 2); the single-wield one is nth 1 (the BR: 0.1 / 0.1 at
  nth 1, 0 at nth 2). Fixed, nth 2 back to the SMG's 0.75 / 0.3. Barrel order: rate ramp, ERROR
  ramp, damage error, DUAL error ramp + its min error / error angle, then the live (projectile)
  minimum error / error angle (nth 1), the barrel-climb ramp (nth 3);
- list 2 written by the ratio: bounding radius 0.191, acceleration scale 0.658, ready time 0,
  magazine reload time 0, rounds between tracers 0, dual wield damage scale 0, projectile material
  response #9 maximum distance 0; list 3: bounding offset = the source's (0.075, 0, 0.05; a zero
  reads like padding -- found at the BR's 0x58, a weapon's root struct is at a fixed place).
  Re-run: **list 2 = 0 to port** for weapon, projectile, damage effect; lists 3-5 decided
  (config `field_audit.decisions`).
- Closing checks on a built 04a: `port_refs_audit` (own projectile, firing + impact damage),
  `port_sound_refs` -- two BORROWs fixed: the pickup sound (Halo 3's own `battle_rifle_ammo` ->
  ar_ammo) and the firing effect's remastered distance layer (Halo 3's `assault_rifle_lod_far` ->
  ar_fire_lod) -> every sound OWN; `port_volume --weapon "Assault Rifle"`: one own entry #99 at
  -3.02, nothing shared, headroom 3.02 (PORT_SOUNDS gained the AR); `validate_halo_json` 0
  problems. Muzzle flash: confirmed by the user (boot 1). FOLLOW-UP DONE (user): `port_glyphs.py` now
  covers Halo 2 -- the eight h2_fonts, the SAW's U+E13D and the AR's U+E13E captured (`--capture --game
  halo2`); restoring the stock fonts reproduces the live ones BYTE FOR BYTE (header +0x10, raised by
  tool for the big glyphs, carried too); the enhancer's existing `ensure('halo2')` call restores them

## A3: what the Spike Rifle taught (2026-10-21/22, parallel with S1, DONE)

The Halo 3 Spike Rifle is a complete Halo 2 port: `ports_h2/brute_spiker.py` (status 'done'), tested
in game, CLASSIC, in 9 boots on 08a (Arbiter) and 05b (Chief), Armed `--armed all` on 05b -- every
item confirmed by the user. Residency: palette entry in all 13 levels; ships with the batched rebuild.
Backup `F:\HaloPortBackups\2026-10-22_spiker-h2`. PORTING "Halo 2: the Spike Rifle, wave
A3" is the recipe. Enhancer hand-off: the shared notes (a3_spike_rifle.md); the enhancer session was
offline -- as with the AR, its cards come from a built level after the batched rebuild.

**Step 4a (user): yardstick the SMG** (one hop, both dual): 8.55 / 8/s / 40-120-160 / 25->17.5;
Elite TTK 2.12 s. Plus: own BLADE melee (strike_melee x72/70), Halo 3's gravity 0.2 AND min velocity 12.

**The AR's route held** (own skeleton + own H3 FP animations, both species) -- now an observation of
TWO ports. **New, each a tool option (opt-in, proven on the SAW / AR):**
1. DUAL WIELD kept (the SMG donor): H3's `first_person:dual:*` = H2's names. Halo 2 draws the LEFT
   gun MIRRORED across the FP root's local y: the root bind must be identity like Bungie's
   (geometry `fp_root_identity` + fp_anims `root_identity`). Dual HUD = the SMG's: the 8-image plate
   written into the donor's own compressed colour plate (hud_plate `all_images`), meter named x2.
2. THE CHIEF'S LEFT HAND: an SMG-seeded FP graph carries a single-wield IK entry (left hand -> the
   weapon's left_hand marker; the Chief grips the SMG two-handed) -- on a one-handed port it pins
   the hand in the gun (fp_anims `drop_ik`). H3's Chief anims park that hand under the gun (H3
   hides it): `rest_left_arm` holds it low (the Arbiter's way), reloads / grenade eased in.
3. THE PICKUP ICON (user rule, every H2 port): the reserved E1xx codepoint, UNTINTED (white lines,
   grey body, 160x62). halo2.dll tints only U+E112-E12B / non-private-use, forces E000-E3FF white
   x0.72; at and above U+E400 MCC's own glyph hook draws a placeholder (5 codepoints tested).
   The AR went E13E -> E53E -> back to E13E the same way.
4. THE SPIKE: the SMG bullet has no model or attachments -> H3's spike mesh as its model
   (`particle_models`, h2_tagref.fill_reference) + the needle's light volume recoloured to H3's
   orange (h2_tagref.add_attachment: the donor must share the STRUCT VERSION -- 852-byte projectile
   roots carry 44-byte attachment elements, 604-byte ones 32; byte_edits). Material responses
   BY NAME (the field audit pairs them by index): H3's ricochet; bodies ATTACH the needle's way.
5. 3P: ONE-HANDED weapons take class `pistol` (H3's own; the SMG's `rifle` is the Jackal's
   two-handed stance) with type `smg` (the Chief / Elite dual stance); the kit Brute graph taught
   `pistol` (rifle cloned: its one-handed carry). Jackals keep their shield: the INVERSE shield rule
   (h2-armed-cards 4043b32: a one-handed weapon gives shieldless / sniper Jackals their shield back).
6. Look: Brute seeds (gravity hammer tex_bump_env_illum, Brute Shot body / blade); H3's grey illum
   mask TINTED per shader, each lit spot a SOFT glow (`('tint', rgb, 0, 1.5)`: grown spots read as
   'crosses taped on'); meter pips = H3's own round (meter `tick_art`); BR hull on the port's own
   skeleton (collision `nodes_from_render`); messages `names` ('an SMG' -> 'a Spike Rifle').

**Observations:** the length-changing prefix rename (smg -> spk2) works in game -- CONFIRMED (with the
AR's shorter one, now two ports). 08a and 04b are ARBITER levels: Chief tests on 05b. h2_tagfield
cannot probe a 0 field: probe a copy, seed the per-tag cache; any insert (path, chunk, longer string
id) shifts that tag's cached offsets -- re-derive, prove the zero fields by a test write and back.
A tool proof restores shared records (catalog, AI profiles, fonts) to its start: never write one
while the other session's proof holds the H2 kit lock. A PermissionError on H2 fonts = a LEVEL is
running (not MCC).

**Approximations closed (user, 2026-10-22):** (1) EVENTS: every animation's frame and sound events
are Halo 3's own (fp_anims `source_events`: the 124-byte element's frame / sound event blocks at
+0x4C / +0x58, the chunks after each animation's one `sdpa` descriptor, tool-verified) -- sounds at
H3's frames, the dual reloads' left / right sounds, the posing variants unswapped, H3's melee / reload
/ throw keyframes and allow-interruption. (2) The stuck spike rests 4-5 s (H3's impact particle
lifespan). (3) Impacts: the spike's own Halo 3 impact sounds by surface (hard / dirt / soft), its
fly-by and the weapon's drop sounds (h2_port_sounds repoints a sound named several times). Left as
they are: the impact VISUALS are Halo 2's bullet effects (Halo 3 particles do not port; the stuck
spike model is Halo 3's main impact visual), and one dual-ready sound (Halo 3's right one).
**Check 10 run after the fact (2026-10-22, h2_effect_particles):** the first-person flash is the SMG's
unchanged (two burst sprites at primary_trigger); Halo 3's is a glow + round flash at primary_trigger,
a long flash at muzzle_brake, sparks and smoke. REBUILT (user, 2026-10-22; e2e586e): the SMG's third-person long
burst became Halo 3's fiery sparks (Bungie's sparks_animated_fiery, 5-10 at 0.1-0.2 s, 1-1.5 wu/s, a 10 deg cone)
and it and the smoke draw in first person too; the long flash itself is left out (no free system: adding one is a
block insert) and the port has no muzzle_brake marker. byte_edits gained `before` / `after` anchors (an emitter's
functions repeat across emitters). Final checks (built 05b): refs OWN, 21 own sounds / 0 BORROW, volume #104
headroom 3.03, resident; 4b: list 2 weapon / damage 0, projectile 7 = index-pairing rows checked BY NAME.

## S1: what the Flamethrower taught (2026-10-21/23, parallel with A3, DONE)

The Halo 1 Flamethrower is a complete Halo 2 port: `ports_h2/flamethrower.py` (status 'done'), tested
in game, CLASSIC, in 26 boots on 05a (Chief) and 06b (Arbiter), Armed `--armed all --share 1.0` on 06b
-- every item confirmed by the user. Residency: palette entry in all 13 levels; ships with the
batched rebuild. PORTING "Halo 2: the Flamethrower, S1" is the recipe.

**Step 4a (user): source Halo 1** (Halo 2 has no turret-held 3P weapon; Halo 3's is a turret),
**yardstick the Plasma Rifle** (the only native heat weapon), damage group `burning`, donor the SMG
clone + heat fields, the Dervish RE-POSED from the Chief's Halo 1 frames. **Balanced, set with the
user after boots 11-16**: the ratio kept except the heat (recalibrated so held fire overheats at Halo
1's 3.6 s -- the ratio's 0.135 / 1.25 never overheated before the 50-shot tank ran dry), damage x the
same margin (x1.111), fuel 2 a shot (the PR has no magazine: Halo 1 raw), speed Halo 1's 3.6 (the
ratio's 1.0 left the flame hovering at the gun), the overheated cool-down the ratio's 0.513.

**A Halo 1 source works on the AR's route** (Halo 1's FP arms ARE Halo 2's masterchief): kind 'h1'
readers in geometry / textures / fp_anims / reticle. Observations, each a tool option (opt-in):
1. Halo 1 strips: flip the EVEN triangles -- the inverse drew the gun INSIDE-OUT for 7 boots
   (single quads culled, details only from inside). Count faces against their normals first.
2. A flame on a projectile = an attached EFFECT (Bungie's rocket_exhaust, local looping particles,
   smoke disabled), location `root` on a model-less projectile, growth by `emitter age` + a type-2
   transition; Halo 2's function type 1 is constant (function_edits for type 2).
3. Weapon attachments draw at the WORLD model's markers in first person: an FP-only detail = FP
   geometry (cards on two_add_env_illum).
4. Hits play the MATERIAL EFFECTS tag (response effect slots are 'DO NOT USE'); attached
   projectiles play no impact -> `detonation effect (ground)`; burn damage = detonation damage.
5. Bungie's meter shader: fill order in the meter map's alpha, shape in the alpha map; the OFF part
   draws faintly. Illum colours often sit in animation functions.
6. The BR HUD clone's weak-spot / headshot widgets need switching off for a non-headshot weapon.
7. AI ranges = the weapon's effective reach (flame 4.7 wu; the PR stand-in fired from 13).
8. Shared-record writes must be committed at once; proofs now hold BOTH kit locks (spk8 reverted a
   catalog write); catalog entries with user rows stay reproducible (value_overrides / extra_rows).
Final checks: refs OWN (melee shared by design), every sound OWN / 0 BORROW, resident in all 13,
5b in reports/h2_flamethrower_5b.txt, check 10 (FP flash = the rocket's flame sprite).
Later (2026-10-30): 5b re-run after h2_role_compare 2041b06 (Balanced 18.4 x2, 397 dps, Elite minor 7 / 0.56 s; the
old block had the burn rows over the shot's; conclusions unchanged); the HUD art reproducible (`model_skip`, PORTING).
REWORK 2026-11-04 (user: 'flashlight anchor on Flamethrower is weird'; status 'rework' until the boot): in first person
the light hangs on the arms' `flashlight` marker on `base`, and Halo 1's animations hold `base` ~35 deg turned and
~24 cm back / 18 cm down (melee +18 cm, aim sway 5 cm) -- Bungie's own graphs keep it at the bind. fp_anims opt-in
`pin_base` writes `base` at its bind every frame (every other node is model space: unchanged, checked); Halo 1's own
gun `flashlight` marker dropped from the FP model (the world model left byte-identical). Proof: the in-memory FP
regeneration of all 9 ports x 2 species old vs new identical (342 files; DMR's then-uncommitted hunk aside); both
graphs re-imported over themselves, XML equal but animation data / checksums / bounds. Test maps 06b (Arbiter) +
03b (Chief), sprint on. Kit backup E:\HaloBackups\H2EK_flamethrower_before_pin_base_2026-11-04. CONFIRMED in game 2026-11-05 (user: every check passes on both maps) -> 'done'.

## SAW rework: what it taught (2026-10-23/26, DONE)

The first Halo 2 port (2026-09, Halo 4 storm_lmg on the cut GPMG) rebuilt to the AR's standard
(user, 2026-10-20: 'remove its dependency on existing weapons'). `ports_h2/saw.py` (status 'done');
PORTING "Halo 2: the SAW rework" is the recipe. Tested in game, CLASSIC: 3 boots on 03a (Chief), 6 on
04a (Arbiter), Armed `--armed all` on 03a (Elite, Grunt, Jackal, Brute, Bugger carry and fire it; Flood
Combat Forms and Sentinels on 06b 2026-10-27, staged with `--secondary assault_rifle`: pass). Pre-rework kit:
F:\HaloPortBackups\2026-10-23_saw-rework-pre. The GPMG itself is untouched and stays in the palettes.

**User decisions (2026-10-23):** rebuild on the SMG (the yardstick) with the BR's .model / HUD / hull
and label rifle/br; Halo 4's OWN FP animations (Dervish re-posed); the muzzle flash retuned toward
Halo 4 (Bungie particles: the SMG clone's long burst + smoke drawn in first person too); the ammo
pickup sound = the SMG's (a KEEP: Halo 4's is in no MCC bank); step-4a re-check of two chained
Balanced rows -- bullet speed 80 (the chain gave 16 wu/s: Halo 3's AR is 5x slower than its SMG) and
the cone by the sibling ratio (the minimum error had landed above the cone). FP offset 0, 0, -0.03.

**A Halo 4 source on Halo 2's arms: Halo 1's route, end to end** (h2_port_fp_anims kind 'h4'): the
Foundry dump (h4_fp_dump.py) -> h1_fp_retarget's arm re-solve (Halo 1's arms = Halo 2's masterchief)
-> the Flamethrower's Halo 1 writer. The Chief needed no per-animation fix at all; the Dervish
needed four. Observations (one port -- check them on the C wave):
1. RE-POSING THE DERVISH from Halo 4: the Flamethrower's LOCAL-curl repose flares the fingers (Halo
   4's re-solved finger turns are far from the bind, and the hands' bind frames differ); a
   bind-relative turn in model space left fingers standing up; the working rule = each Elite finger
   segment aimed ALONG the Chief's (`repose: 'direction'`, h1_fp_retarget's fingers by direction).
   Aiming at the Chief's joints ('points') clawed an open hand.
2. THE BIGGER ELITE HAND sinks into the gun on the Chief's wrist: a per-species wrist offset
   (`species.retarget.hand_offset_anims`, left +0.01 / -0.02 wu, picked by counting hand vertices
   inside the posed gun -- 4068 -> 836) in EVERY animation, faded out inside the ones that work the
   gun (h1_fp_retarget `edges`, new): an offset in some animations only POPS at the switch.
3. Finger GESTURES do not map 5 -> 4 digits: the fidgets hold the idle finger grip (`hold_fingers`).
4. SOUND: Balanced rebuilds the reload at x0.852 and scales its EVENT frames, but one whole-reload
   mix at frame 0 plays at its own speed (the late cues 13 frames behind) -> one sound per Halo 4 cue
   at its frame (h2_port_sounds 'foley:LIST#a-b'). That needs sound-reference SLOTS: the SMG seed has
   17 (the BR's 4). Its dual-wield slots are flagged 'left / right arm only' -- a single weapon never
   plays them (`clear_sound_ref_flags`).
5. VARIANT WEIGHTS: the import keeps a seed animation's weight for the same NAME and gives a new name
   0.0001 -- Halo 4's posing var2 (the SMG seed has var0 / var1) all but never played (`weights`).
   The AR had the same: its Chief var2 0.0001, its Dervish's only fidget 0 -- fixed 2026-10-26 (user):
   `weights` in ports_h2/assault_rifle.py, both 0.5 (status rework -> done, rule 2b; tool-verified;
   both fidgets seen in game on 06b, 2026-10-27).
6. EVENTS from Halo 4 = its `.frame_event_list` (h4_events): melee hit 4, reload keyframe 67.
7. Every Halo 4 render model reads through the Halo 3 reader (h4_tags exports Halo 3-shaped XML):
   own skeleton, no donor JMS. Chained balance rows can break across games -- read each row's legs.
Tools changed (each opt-in, proven: sawr1 numbers, sawr2 sounds 0 changed; FP regenerations of the
AR / Spike Rifle / Flamethrower byte-identical): h2_port_fp_anims (kind 'h4', h4_events,
repose 'world' / 'direction' / 'points', species retarget keys, hold_fingers, clear_sound_ref_flags,
weights), h1_fp_retarget (`edges`), h2_port_sounds (`#a-b`), h2_tagfield (a stale out-of-range cached
offset skipped), port_field_audit (`hops`), port_sound_refs (Halo 2 sound_keeps).
Final checks (built 03a): refs OWN (melee shared by design), every sound OWN + 1 KEEP, one own
volume entry (headroom 3.01), 4b list 2 = 0, check 10, resident in all 13, port_glyphs U+E13D
captured (0 problems), validate_halo_json 0, 5b reports/h2_saw_5b.txt (Elite 1.05 s balanced).

## A2: what the Spartan Laser taught (2026-10-28/30, parallel step 2, DONE)

The Halo 3 Spartan Laser is a complete Halo 2 port: `ports_h2/spartan_laser.py`. Tested in game, CLASSIC,
8 boots: Metropolis (Chief) on Original, The Arbiter on Balanced, Armed on The Arbiter and Quarantine Zone.
Every item confirmed by the user, world model included. Residency: palette entry in all 13 levels; ships
with the batched rebuild. PORTING "Halo 2: the Spartan Laser, wave A2" is the recipe.

**Step 4a (user):** yardstick the Rocket Launcher, 453.4 a beam, Hunter x1 (no Halo 2 group for Halo 3's x0.5),
charge / vent / battery / range x1, autoaim range 45. Arbiter one-handed: Halo 3's data, kept.

**New to the kit (each an observation of one port):** Halo 2's charge trigger works on a player weapon;
the charge cue = `primary_charged` attachments; `h2_weapon_state_probe.py`; effect functions' 0x21 second
colour; lens flare `modulation factor`; `rim_safe`; CLASS_DONORS; quat_continuity; hud `layers`, scope `disc`.

**Process, from the user this port:** original numbers first (now the rule for every port), the assertion
popup killer for H2 tool runs, level names in game names, checklists in text, THE WORLD MODEL CHECK back on
the closing list (it had dropped out since Halo 1).

**Step 4b, final pass (2026-10-30):** list 2's 5 leftovers are all decided (Halo 3's barrel 0 shot count is its
tap's; FP offset the user's; velocity 4000; AOE core 0.15 no plugin row). List 3 by hand found 4 rows: the
aim-assist flag, prediction, heat illumination, firing noise. Written; verified by export; NOT booted.

**Open:** enemies re-pressing during the vent start the cue without firing (cosmetic; not cheap). The
Flamethrower's shipped plate / backpack do not regenerate from its config (memory h2-flamethrower-port).
Enhancer hand-off: shared notes a2_spartan_laser_progress.md.

## A4: what the Mauler taught (2026-10-28/30, parallel step 2, DONE)

The Halo 3 Mauler is a complete Halo 2 port: `ports_h2/brute_mauler.py`. Tested in game, CLASSIC:
Regret (Chief) on Original, Uprising (Arbiter) on Balanced, Armed `--armed all` then
`--armed brute,sentinel` on Regret. Every item confirmed by the user. Residency: palette entry in all
13 levels; ships with the batched rebuild. Ally trade passed on Outskirts. PORTING "Halo 2: the Mauler,
wave A4" is the recipe.

**Step 4a (user):** yardstick the Shotgun, 10 pellets x 11.55, recovery 0.75, magazine 10 / carry 50
(the x1.5 dual carry rule), dual damage scale 0.583, own blade melee x72/70, donor the Magnum. Elite 2
shots 0.75 s, Brute 5 shots 3.0 s.

**The AR's route held** again. Spike Rifle fixes as checks: all clean thanks to the plasma pistol seed
(FP root, IK, left hand), so dual wield worked on boot 1. An OBSERVATION of two ports: the seed graph
decides those fixes; pick a one-handed, IK-free seed with enough sound slots.

**New:**
1. `h2_port_meter`: `tick_art` colour carries the shape; `sequences` (one meter per magazine, Balanced
   rows pick one). A port needs `sequences` only if Original and Balanced magazines differ.
2. `h2_port_numbers`: `anchor_index` (pin a field by an anchor in another element of the block).
3. Test process (user 2026-10-29): Original -> Balanced (the Arbiter boot) -> Armed.

**Open follow-ups:** the Spike Rifle re-runs `h2_port_meter brute_spiker` (pip shape; 40 rounds on both
number sets, so no `sequences`), then a boot. Earlier ports never had the ally trade test.
Whether the Spike Rifle's lit parts also fade from dark (same hammer seed) was raised, not checked.
Re-check 2026-10-30 (user): the pellet materials agree BY NAME (Halo 3 Mauler = Halo 3 Shotgun, the port the
H2 shotgun's); Halo 3's muzzle lens flare ported (third person only); glow lit at empty, the user's pick.
Enhancer hand-off: the shared notes (a4_mauler.md), sent to the session 2026-10-30; its 18 Halo 2 cards are in (05c66d4 + the next commit).

## A5: what the Gravity Hammer taught (2026-10-28/31, parallel step 2, DONE)

The Halo 3 Gravity Hammer is a complete Halo 2 port: `ports_h2/gravity_hammer.py`, Tartarus untouched. Tested in
game, CLASSIC: Gravemind (Chief) on Original, Sacred Icon and The Great Journey (Arbiter, Balanced), Armed in 7
tests, Outskirts for Marines. Every item confirmed by the user: ally trade both ways, world model on the ground and
held. Residency: palette entry in all 13 levels; ships with the batched rebuild. PORTING "Halo 2: the Gravity Hammer,
wave A5" is the recipe.

**Step 4a (user):** yardstick the Energy Blade, lunge x1.0, Halo 3's model, energy by the trigger route.

**New to the kit (each an observation of one port):** an AI melee weapon that swings for every species: the
`melee` action with an effect event; species without melee take one; event effects have no owner; markers can live on
armour permutations; clones keep variant links; a new class must exist in the parent graph; h2_port_collision `fit`,
h2_port_hud_plate `boxes`.

**Process, from the user this port:** Armed Marines are real: the cards hand them weapons, not only the trade. The
best-behaved species is the template for the others.

**Step 4b, final pass (2026-10-31, user: 'every step, especially 4b'):** list 2 = recorded decisions only (Halo 3's
own values by step 4a, zero fields no ratio). List 3 by hand, read by name: weapon flags clean (the Beam Rifle's aim flag
was already off), three rows written: AI stun bounds 1 / 0.5 (both blasts), acceleration scale 1, firing noise silent.
Verified by export, NOT booted: check them with the first rebuilt level. The 5b report had never been run; it is in
reports/h2_gravity_hammer_5b.txt: slam 150, 97.8 dps, Elite 1, Brute 2 / 1.53 s (Shotgun 4 / 3.0 s).
New tools: h2_armed_charge_test.py (the test-map charge, the confirmed values), h2_anchored_fill.py.

**Open:** the charge rule is the enhancer's (shared notes a5_gravity_hammer_progress.md); until it ships, hammer AI
stands off. Allied Elites and Grunts: their swing blast would hit the player and no enemy. The Marine's blast leads
its swing (user: keep). `h2_armed_test` does not run the `allies` pass. The old throw and fist-shake fire_1 clones stay in
the Grunt and Jackal graphs as unused animations.
Enhancer hand-off: the shared notes, sent to the session 2026-10-31.

## B1: what the DMR taught (2026-11-01/16, parallel step 3, DONE) -- for the Reach ports after it

Reach's DMR is a complete Halo 2 port and the Reach route's pilot: `ports_h2/dmr.py`. Tested in game, CLASSIC:
Outskirts (Chief, Original, 7 boots), The Arbiter (Balanced, 4 boots), Armed on Outskirts and Quarantine Zone (all
seven species), Marines in trade, world model, pickup. Every item confirmed by the user. Residency: palette entry in
all 13 levels; ships with the batched rebuild. PORTING "Halo 2: the DMR, wave B1" is the recipe; the shared notes'
b1_reach_route.md the step-by-step.

**Step 4a (user):** the Sniper Rifle ratio (as Halo 1), BR bullet materials, range 40 / velocity 400 (the BR via
Halo 4 chain's), spread by the sibling rule 0.019-0.25, Reach's 3x. Balanced 9.84 x 4.5/s, 15 / 45 / 75.

**For every Reach port after it (each an observation of one port, but each cost boots here):**
1. `fine_weld: True` before the first boot; `h2_tool_fineweld.py --count` (compiled vs JMS triangles).
2. The FP position in fp_anims `model_offset`; the weapon's 'first person weapon offset' 0.
3. Left hand: `h2_fp_hand_check.py palm` (the palm top against the gun's underside, gun frame) and `ortho`
   (barrel-down / side views against Reach's own arms); species differ.
4. Scope size from a Reach screenshot (`ring_quarter`); a turned widget via `rotate`; the reticle's extra widgets
   as sprite `layers`.
5. Reload sounds: if Reach gives one recording per reload, `split` it before the Balanced boot.
6. When an animation looks wrong and the measures disagree with the user, ask for the source clip beside ours.

**Two follow-ups for the EARLIER H2 ports (the user's call; memory h2-tool-render-weld, h2-fp-weapon-offset-gun-only):**
the weld (SAW 13,836 -> 8,361 triangles, Laser, AR) and the gun-only weapon offset (AR / SAW / Spiker 3 units,
Mauler 5).

**Open:** none for the DMR. The Elite FP sounds Reach ships (dmr_elite_fp) are unused (one Spartan set for both).

## B2: what the Needle Rifle taught (2026-11-01/16, parallel step 3, DONE)

Reach's Needle Rifle is a complete Halo 2 port on the DMR's Reach route: `ports_h2/needle_rifle.py`. Tested in game,
CLASSIC: Delta Halo (Chief, Original, 3 boots), Oracle (Arbiter, Balanced), Armed on Delta Halo, Gravemind, Regret
and Quarantine Zone (all seven species), Marines in trade. Every item confirmed by the user. Residency: palette entry in
all 13 levels; ships with the batched rebuild. PORTING "Halo 2: the Needle Rifle, wave B2" is the recipe.

**Step 4a (user):** yardstick the Needler, accuracy by the Carbine (Halo 2's role twin, but no Reach Carbine and no
chain): needle 3 on impact, 26 / 78 / 105, error 0.3-1.0, velocity 818, timer 1.5-2.1 s, 3 needles, attached 400 on
the stuck target alone, area 30-50.

**The supercombine:** no dll for the count. The projectile tag carries it, and the engine combines ABOVE it (field =
wanted - 1). Stock Halo 2 never combines on the player in campaign, Needler included -- patched, below.

**New to the kit (each an observation of one port):** h2_port_scope `ring_quarter` + `rgb`; h2_port_reticle `inner`;
coloured scope glyphs on widget_simple_flash clones (not scope_masks); `byte_edits` for flags and euler fields; fill a
barrel's firing damage by record; the Reach route's run order (render after shaders) and its two DMR fixes
(fine_weld, model_offset), both applied here.

**Process, from the user this port:** an Armed level must have the species NEAR the start. Check the printed distances,
and use a level that carries Flood and Sentinels itself.

**Step 4b, the close-out re-run (2026-11-18):** list 2 held four rows, all DECIDED in the config's
`field_audit.decisions`, none ported by the ratio: AI scariness stays Reach's 5 (the ratio's 15 would out-scare the
Rocket Launcher's 12), the bloom decay 0.9 and the light recovery 0.1 stay Reach's (tested), the count is the user's 2.
Lists 4/5 are the Carbine clone's values or numbers rows.

**The player supercombine (2026-11-17, CONFIRMED by the user):** two halo2.dll gates, both "campaign AND a player's
unit" -- +0x905484 skips the attach count, +0x905D12 cancels the blast in the detonation routine (+0x905AD0, the
parent's player datum at +0x140). `h2_supercombine_players.py`; found with `h2_stuck_needle_probe.py` (live, read-only)
and `h2_dll_dis.py` (static). The enhancer option is handed off.

**Closed:** 5b report (reports/h2_needle_rifle_5b.txt) and port_backup (F:\HaloPortBackups\2026-11-17_needle-rifle-h2).
The Needler's two sideways flash sprites stay (user: the flash is good). Barrel 1 still carries the Carbine's flags (unused).

## B3: what the Plasma Repeater taught (2026-11-21/22, Step 4 alone, DONE)

Reach's Plasma Repeater is a complete Halo 2 port: `ports_h2/plasma_repeater.py`. Tested in game, CLASSIC: Outskirts
(Chief, Original, 2 boots), The Arbiter (Balanced), Armed on Outskirts (Elite, Grunt, Jackal, Brute, Drone) and
Quarantine Zone (Flood, Sentinel), trade to Marine / Elite / Grunt, world model, drops. Every item confirmed by the user.
Residency: palette entry in all 13 levels; ships with the batched rebuild. PORTING "Halo 2: the Plasma Repeater, wave
B3" is the recipe.

**Step 4a (user):** yardstick the Plasma Rifle (Halo 2's = Reach's tag numbers: ratio x1 but bolt speed x0.56, cone,
autoaim 6); heat approximation A (the overheat stands in for the vent, the rate falls over the held time); NO dll vent;
Halo 2's own plasma_fast damage group.

**For every port after it (observations of one port, but each cost a boot here):**
1. HALO 2 FIRES BY THE RESET RULE (Halo 1's): rate/30 a 30 Hz tick in float32, a shot when the sum reaches 1, the sum
   reset -- 15/s fires 10/s. Fit any rate-sensitive mechanic (heat, ramps) under it before boot 1
   (reports/h2_fire_rule.jsonl). ttk_halo2 / h2_role_compare model it since 2026-11-22 (`ttk_halo2.py --check`
   reproduces round 44 and round 15; before/after in reports/h2_ttk_tick_rule.md).
2. A heat fit must stay robust: check the overheat round for heat x0.93 / x1.07; a slow tail rate with a cold loss can
   push it from round 15 to round 57.
3. A Reach meter bitmap: its RED channel is the shape, its ALPHA the fill order; Halo 2's meter wants the fill in the
   meter map's alpha and the shape in the alpha map. Make the bar full a little BELOW 1.0 heat (the last bolt before an
   overheat lands under 1).
4. A donor `.model` with a world graph moves same-named nodes to the donor's binds: use a graph-less `.model`.
5. Read the target characters' 3P class / type labels before boot (an Elite holds a rifle / pr ONE-handed).
6. Catalog `original` values are what the Original box writes: check every row's original against the kit.
7. Armed: Flood and Sentinels only on their own levels (the test map tool enforces it now).
   **LIFTED 2026-12-18 (user):** the guard rested on a wrong conclusion. Palette-added Flood and Sentinels
   spawn (Incursion tests A + B, Cairo Station, on team 0 and on the Covenant team). `h2_armed_test.replace_start`
   deals them into squads of their own on team 0; the test map tool adds them on any level. Expect a SENTINEL
   off its own level to sit still where it spawns (no airborne firing positions in ground zones) -- look for
   it there. The first such boot on a level with a master AI resource confirms that case (01b has none).

**New to the kit:** h2_port_geometry LIST marker maps; h2_port_reticle `quad` / `spokes`; make_port_catalog_h2
`original` overrides; h2_port_test_map's not-native guard; h2_stringid's same-id-in-two-runs rename; h2_port_tool_proof's
OLD side runs again (it lacked the vendored pylibs).

**Closed:** 5b report (reports/h2_plasma_repeater_5b.txt), port_backup (F:\HaloPortBackups\2026-11-22_plasma-repeater-h2),
glyph U+E145 captured. ttk_halo2 models the reset fire rule (2026-11-22, reports/h2_ttk_tick_rule.md).
**Open (the user's call):** Reach's Elite FP sounds (elite_plasrepeater_*) unused, as the DMR's.

## B4: what the Grenade Launcher taught (2026-11-24/26, Step 5 alone, DONE)

Reach's Grenade Launcher is a complete Halo 2 port: `ports_h2/grenade_launcher.py`. Tested in game, CLASSIC: Outskirts
(Chief, Original, 2 boots), Sacred Icon + Quarantine Zone (Arbiter, Balanced, 8 boots), Armed on Outskirts (Elite, Grunt,
Jackal, Brute, Drone) and Quarantine Zone (Flood, Sentinel), Marine trade, world model, drops. Every item confirmed by the
user. Residency: palette entry in all 13 levels; ships with the batched rebuild. PORTING "Halo 2: the Grenade Launcher,
wave B4" is the recipe.

**Step 4a (user):** yardstick the Frag Grenade, holes by the Rocket Launcher (Halo 1's pick; the Brute Shot is Halo 2's role
twin but Reach has none: a peer). The plasma pistol's CHARGED PAIR (native in Halo 2: one trigger, barrel 1); Reach's own
fuse rule (Halo 2 has `after first bounce off any surface`); a stall test (none). Balanced 168.75 blast / 18.75 impact,
0.4 s fuse, reload 2.72 s, EMP 0.5 on Halo 2's `emp` group. Weapon donor the FUEL ROD (two barrels), not the Brute Shot.

**For every port after it (observations of one port, each cost boots here):**
1. A Halo 2 effect PART cannot be an effect: tool silently drops the whole effect from the map. A part CAN be an object,
   but a projectile spawned by an effect never runs its fuse (it bursts only when destroyed): unreliable. To stack two
   looks, COPY an event between effects (`ports_h2/grenade_launcher.py hammer_event`: struct + depth-first tail + both
   counts; an effect's root holds its block counts at +0x0C / +0x18 beside stale, non-zero pointers).
2. READ THE TEST MAP'S BUILD LOG (out/h2logs_port_test/<level>.build.log) after every look change ('removing invalid tag',
   'no corresponding model region', 'transparent but imported as opaque' = re-render after a shader turns transparent).
3. A reload's `primary keyframe` is where Halo 2 counts the round; Bungie's reloads have none (= the end). A Reach reload
   needs its keyframe moved to taste: h2_port_fp_anims `source_events['frames']`.
4. A Brute Shot / RL-style HUD's `low clip cutoff` 1 keeps a 1-round magazine's warning on: 0.
5. Halo 1's crosshair SUPERSAMPLING has no Halo 2 twin (no widget scale); size the crosshair from the user's source
   screenshot (the frame here 224 px at 1080p), add a source's other chud widgets as layers (`offset`, `crop`,
   `stretch`, `at`).
6. A Reach projectile may carry an `old material responses` block in Halo 2's own shape: port it as is.

**New to the kit:** h2_port_reticle layer `offset` / `crop` / `stretch` / `at`; h2_port_textures mode `levels`;
h2_port_fp_anims `source_events['frames']`; port_volume 'Grenade Launcher' 0.11.

**Closed:** 5b report (reports/h2_grenade_launcher_5b.txt), port_backup (F:\HaloPortBackups\2026-11-26_grenade-launcher-h2),
glyph U+E146 captured. Vehicle stall: not reproduced (an isolated test). Display digits static 000 (user).
**Open (the user's call):** charging during the reload (Halo 1's GL left it; no dll, user); Reach's Elite FP sounds
(grenade_launcher_elite_fp) unused, as the DMR's.
**Changed 2026-11-28 (the Concussion Rifle's finding):** the AI arc, Ballistic Fraction Bounds 0 / 0 -> 1 / 1 (1f5f355,
ai entry e54abdd), flatter, confirmed by the user on Outskirts.

## B5: what the Concussion Rifle taught (2026-11-26/28, Step 6 alone, DONE)

Reach's Concussion Rifle is a complete Halo 2 port: `ports_h2/concussion_rifle.py`. Tested in game, CLASSIC: Outskirts
(Chief, Original, boot 1; Armed Jackal / Brute / Drone + Marine trade, boot 4), The Arbiter (Balanced, boots 2-3; Armed
Elite / Grunt / Sentinel), Quarantine Zone (Armed Flood / Sentinel / Elite, boot 5), drops, trades both ways, world
model. Every item confirmed by the user, in five boots. Residency: palette entry in all 13 levels; ships with the
batched rebuild. PORTING "Halo 2: the Concussion Rifle, wave B5" is the recipe.

**Step 4a (user):** donor AND yardstick Halo 2's fuel rod (Reach's and Halo 2's are the same gun, so the ratio keeps
Reach's handling); groups by Reach's names (impact `collision`, blast `plasma_fast`: Hunters armour-immune); knockback
Original 2.5 / Balanced 3.75; Balanced reload 5.56 s (the fuel rod's TAG time, the GL's rule).

**For every port after it (observations of one port):**
1. **THE AI ARC IS REVERSED BETWEEN REACH AND HALO 2.** Reach / Halo 4 keep the arc on the WEAPON (ballistic arcing
   fraction, '0 = low, fast'); Halo 2 on the ai\generic weapon entry ('0 = high, slow'). A Reach / Halo 4 port whose
   projectile has 'AI must use ballistic aiming' gets **Halo 2 Ballistic Fraction Bounds = 1 - the source's** in its
   `firing_profile` 'set' -- the copied value is otherwise the steepest lob. It cost the Grenade Launcher its arc too
   (fixed). Not automated in ai_firing_profile (user, 2026-11-28: no tool change now).
2. A Halo 2 effect's SIZES live in functions like its colours: emitter Particle Size (fn 4 of 9) and Emission Radius (7),
   light volume Offset (0) and Radius (1) of `volumes/[n]` -- the output range at +4 / +8. Scale them from the clone's
   SOURCE tag (idempotent) and refuse a run equal to one you must not touch: byte_edits replaces every occurrence.
3. A borrowed look's colour functions may be stored 20 bytes long while tool exports 28: match the STORED length.
4. An explosion's knockback (`instantaneous acceleration`) needs only real damage: Reach's blast value works as is.
5. The Arbiter's (04a) placed Jackal / Brute / Bugger squads do not spawn: Armed checks for them go on Outskirts. A level's
   starting profile can carry no reserve for the port: set `test.rounds`.
6. rof_balance_check reads a balance file's zero placeholder (Reach rate 0 stored as 30) as a 30/s automatic: a flag on a
   recovery-paced pair of guns is a misread until the kits' own rate fields say otherwise.

**New to the kit:** h2_port_meter `tick_box` (hexagon cells); h2_port_reticle `h3_art` `mirror`; port_volume
'Concussion Rifle' 0.12; the config's `--recolour` / `--resize` steps (regeneration).

**Closed:** 5b report (reports/h2_concussion_rifle_5b.txt: ttk_halo2 counts the impact only; impact + core blast is 4a's
table), port_backup (F:\HaloPortBackups\2026-11-28_concussion-rifle-h2), glyph U+E147 captured, enhancer hand-off in the
shared notes (`b5_concussion_rifle_progress.md`).
**Open (the user's call):** native Halo 2 weapons at arc 0 / 0, a separate test (session h2-arc-test-00); automating rule 1
in ai_firing_profile; rof_balance_check's placeholder misread (a read-only report, k 1 recorded in the config).

## B6: what the Plasma Launcher taught (2026-11-29 / 12-01, Step 7 alone, DONE)

Reach's Plasma Launcher is a complete Halo 2 port: `ports_h2/plasma_launcher.py`. Tested in game, CLASSIC: Outskirts
(Chief, Original, boot 1; Armed Elite / Grunt / Jackal / Brute / Drone + Marine trade, boots 4-4m), The Arbiter (Balanced,
boots 2-3), Quarantine Zone (Armed Flood / Sentinel / Elite, boot 5), drops, trades, world model (ground + third person, user 2026-12-02). Every item
confirmed by the user. Residency: palette entry in all 13 levels; ships with the batched rebuild. PORTING "Halo 2: the Plasma Launcher,
wave B6" is the recipe.

**Step 4a (user):** the Plasma Grenade (the bolt's family) with the Rocket Launcher for the holes; Reach's charge, heat
and battery kept; the plasma pistol's charged pair (tap = one bolt, 3 s held = a 4-bolt guided burst); stuck group
Reach's explosion_small; a volley fires from 1 bolt left.

**For every port after it (observations of one port):**
1. **AN AI CANNOT FIRE A CHARGE TRIGGER ON A TIMED BURST.** Seven hold timings (3.2 .. 7.0 s) and three charged times all
   misfired: an AI release after a full charge fires nothing. Halo 2's own path is the character's special fire
   OVERCHARGE (`firing_profile` 'set': Special-Fire Mode 1, Situation 1, Chance 1, Delay 0), with charged time 0 (the
   Hunter cannon's). Read the stock AI users of a trigger type (here: every AI charge weapon has primary barrel -1,
   charged time 0, discharge) before tuning timings.
2. **AN EXPLOSIVE'S AI FREEZES AT CLOSE RANGE FOR THREE REASONS.** The projectile's AI `danger radius` (the wielder holds
   fire while its target is inside it: the main one), a dead zone between the species' melee consider range (Elite 1.15,
   Brute 2.0, ai\generic 1.5) and the minimum firing range, and a graph class without melee (the Elite's `missile`:
   h2_enemy_weapons `ACTION_TEACH`). Minimum firing range and combat ranges alone changed nothing. The user accepts
   self-kills over a frozen enemy ("enemies are expendable"): danger radius 0, minimum firing range 0.5.
3. Halo 2 has NO per-weapon retreat: retreat is the character's impulses (low shield, danger, scary target, proximity,
   dead leader), species-wide. Say so instead of tuning ranges for it.
4. **A CONFIG EDIT IS NOT IN THE TEST MAP UNTIL IT IS APPLIED:** `h2_port_numbers.py <key>` (tag rows), then
   `ai_firing_profile.py --h2-port <key> --commit` (the AI entry), then `h2_port_test_map.py`. One boot was lost to a map
   built without the change: dump the field from the kit before calling a boot ready.
5. A float32 battery: age 1/12 x 12 stays under 1.0, so a 13th shot fires; the Spartan Laser's misfire at 0.9999 stops it.
6. Halo 2's HUD inputs carry no CHARGE: charge pips cannot be drawn. Widgets in the reticle's own shader take the species
   colours; a live bar can borrow a battery meter in another shape (h2_port_scope `meters`).

**New to the kit:** h2_enemy_weapons `ACTION_TEACH`; h2_port_scope opt-ins `pictures` / `stretch_x` / `carriers` /
per-widget `alpha` / `meters`; h2_role_compare survives a battery that runs out (no TTK instead of a crash); port_volume
'Plasma Launcher' 0.13.

**Closed:** 5b report (reports/h2_plasma_launcher_5b.txt: impact-only, the TTK is 4a's), port_backup
(F:\HaloPortBackups\2026-12-01_plasma-launcher-h2-final), glyph U+E148 captured, enhancer hand-off in the shared notes
(`b6_plasma_launcher_progress.md`).
**Applied to the other explosives (user 2026-12-01, after a three-weapon Armed test on Outskirts: 'about the same problems
with everyone, although less bad'; no further test):** Grenade Launcher (both grenades' danger radius 2.5 -> 0, minimum
firing range 4 -> 0.5), Concussion Rifle (danger radius 0.5 -> 0, minimum 1 -> 0.5), Spartan Laser (minimum 2 -> 0.5; the
beam's danger radius was 0). Not rebuilt into the 13 levels.

## B7: what the Focus Rifle taught (2026-12-02 / 12-03, Step 8 alone, DONE)

Reach's Focus Rifle is a complete Halo 2 port: `ports_h2/focus_rifle.py`. Tested in game, CLASSIC, 16 boots: Outskirts
(Chief, Original, boots 1-3; Armed Jackal / Brute / Drone + Marine trade, boots 7-8), The Arbiter (Balanced, boots 4-6;
Armed Elite / Grunt + Grunt / Elite trades; Armed Sentinel, boot 14), Sacred Icon (Armed Sentinel / Flood, boots 9-13),
Quarantine Zone (Armed Sentinel, boots 14-16), drops, world model (boot 1; held by every Armed species). Every item
confirmed by the user ('everything is good now'; boot 16: 'nothing to change'). Residency: palette entry in all
13 levels; ships with the batched rebuild. PORTING "Halo 2: the Focus Rifle, wave B7" is the recipe.

**Step 4a (user):** the Plasma Rifle (Halo 1's pick): the ratio is x1 on every row, so Original = Balanced but for autoaim
2 -> 2.4; the beam's damage as extra rows (3 a round, x1). Donor the Sentinel Beam (Halo 2's pickable twin of the
mechanism: 30/s instant beam, heat + battery), the Beam Rifle's two zoom levels added.

**For every port after it (observations of one port):**
1. **FIND WHAT DRAWS A THING BEFORE TUNING IT.** Eight boots moved the barrel's first-person offset for a beam it does not
   draw (it starts the shot's trace only). One boot of live pokes answered it -- each candidate moved a DIFFERENT way, a
   colour change as the control that the poke reached the game (`h2_map_poke.py`: find a value in a staged map, the tag
   that holds it, poke it in place; MCC re-reads the map when the LEVEL restarts, no rebuild). Calibrate by poke too,
   then change the kit once.
2. **A LIQUID ARC (tdtl, 'weapon to projectile') draws from its attachment marker on the FIRST-PERSON model**, ~0.03 wu
   below where that marker sits (measured on one gun: h2_fp_marker_pose.py shows the marker dead centre on the barrel).
   Lift the FP model's marker only (h2_port_geometry `marker_offsets`) and give the flash a copy at the tip
   (`marker_copies` `muzzle_flash`) -- NOT the arc a marker of its own: see rule 6.
3. **A LOOPING SOUND's level is its lsnd TRACK gain**: the gestalt playback gain (port_volume's knob) reached the map three
   boots running and changed nothing audible. And Reach loop subsongs can decode SILENT: h2_port_sounds now prints a
   WARNING for any `h3_bank` source folder that decodes silent (port_sound_levels averages every same-named sound and
   did not show it).
4. **Reach blends into idle, Halo 2 CUTS**: an animation ending off the next one's first frame jerks the whole gun
   (`end_into`); a node Reach's Elite set turns away only in some animations snaps at every transition (`hold_nodes`).
   `h2_fp_anim_seams.py <key>` after every h2_port_fp_anims --write: every cut, both species, '<-- CUT' over 0.001 wu /
   0.5 deg on the gun.
5. **A non-Halo-2 source's AI weapon flags are not copied**: the entry keeps the DONOR's (the Beam Rifle's must-crouch kept
   Brutes silent). Read the flags of the written entry (`h2_ai_firing.py --show <weapon>`); `set` Reach's own.
6. **SENTINELS HIDE THEIR WEAPON and hold it on their own `primary_trigger`**, so a held weapon's arcs and effects are
   looked up by name on the Sentinel's body. Boot 13 gave the arcs a marker of their own -> boot 14: every Sentinel's
   beam invisible. A marker a port's arc or effect names must exist on every body that hides its weapon (Sentinels:
   primary_trigger); an effect on another marker just does not draw there (the flash: 'no problem'). Re-test Armed
   Sentinels after ANY marker change.
7. **A LEVEL SCRIPT CAN RE-EQUIP AN AI and undo the Armed weapon.** The Arbiter's first Sentinels (boots 6, 14) are the
   hangar helpers: script `hangar_helpers` runs `unit_add_equipment <helper> swap true true` (starting profile 2 'swap' =
   the aggressor beam) once the hangar Heretics are alerted. EXPLAINED and fixed by the enhancer session (4ee7661:
   h2_enemy_weapons SCRIPT_PROFILES; its scan of all 13 levels found no other such re-equip of an Armed weapon;
   CONFIRMED in game, user 2026-12-03, aa50bf1); my
   first reading (the _halo1 biped's unit weapon) was wrong. Tools: `h2_script_dump.py <level> --grep
   unit_add_equipment`, `h2_squad_weapons.py <map> --match sentinel [--summary]`.

**New to the kit:** h2_port_geometry `marker_copies` / `marker_offsets`; h2_port_fp_anims kind 'reach' `hold_nodes` / `end_into`;
h2_tagref.append_widget + h2_port_weapon `append_widgets`; h2_map_poke.py; h2_fp_marker_pose.py; h2_fp_anim_seams.py;
h2_squad_weapons.py; h2_function_data.py (the function blocks byte_edits rows are read from); h2_port_sounds' silent-
source WARNING; port_volume
'Focus Rifle' 0.14 (the name is Halo 4's bank port's too, dispatched per game).

**Closed:** checks on the built Sacred Icon map (refs 0 problems, sounds OWN + 2 recorded keeps, volume headroom 3.14 dB,
check 10), 4b re-run (list 2 = 0: ai scariness 8 / illumination recovery 0.1 written at the close-out, unbooted; 19
decisions), 5b report (reports/h2_focus_rifle_5b.txt), fire rule 30/s k 1.000, glyph U+E149 captured, port_backup
(F:\HaloPortBackups\2026-12-03_focus-rifle-h2-final, after boot 16), enhancer hand-off in the shared notes (`b7_focus_rifle_progress.md`).

## Wave B: DONE (2026-12-03)

All seven Reach ports are complete -- B1 DMR, B2 Needle Rifle, B3 Plasma Repeater, B4 Grenade Launcher, B5 Concussion
Rifle, B6 Plasma Launcher, B7 Focus Rifle -- beside wave A (5), S1 and the SAW rework: 14 Halo 2 ports in the kit.
**What it leaves for wave C (Halo 4 source, pilot the Storm Rifle):**
- **The 13-level rebuild has still NOT run** (the user's go): it carries every wave B port, B6's danger-radius / minimum-
  range change on the Grenade Launcher, Concussion Rifle and Spartan Laser, and the Focus Rifle. Until then each port is
  in its test builds only.
- **The route:** Reach copied FP animations by name; Halo 4 needs the arms RE-SOLVED (the pilot's job; the SAW route --
  a donor's Halo 2 graphs retimed -- is the fallback, the dervish especially). Keep the Reach-route checks that are about
  Halo 2, not Reach: last frames against idle (rule 4 above), FP-only marker offsets, loop subsong levels, the written
  AI entry's flags, Armed species on their own levels.
- **Open, the user's / the enhancer's call:** native Halo 2 weapons at arc 0 / 0 (session h2-arc-test-00); automating B5
  rule 1 in ai_firing_profile; rof_balance_check's placeholder misread; the Halo 2 volume knob on looping sounds (B7
  enhancer hand-off). The Arbiter's first Sentinels (B7 rule 7): explained and fixed enhancer-side (4ee7661), CONFIRMED
  in game (aa50bf1).

## C1: what the Storm Rifle taught (2026-12-03 / 12-05, Step 9 alone, wave C's pilot, DONE) -- for the eight Halo 4 ports after it

Halo 4's Storm Rifle is a complete Halo 2 port: `ports_h2/storm_rifle.py`. Tested in game, CLASSIC, 4 boots: Outskirts
(Original, boot 1; Marine trade), The Arbiter (Balanced, boot 2; Armed Elite / Grunt + trades), Sacred Icon (Armed Sentinel /
Flood + the Arbiter's flashlight, boot 3), Outskirts (Armed Jackal shieldless / Brute / Drone + the Chief's flashlight, boot
4). Every item confirmed by the user. Residency: palette entry in all 13; ships with the batched rebuild. PORTING "Halo 2:
the Storm Rifle, wave C1" is the recipe; the shared notes' `c1_halo4_route.md` is the step-by-step.

**Step 4a (user):** the Plasma Pistol's rows, damage by 1.5 pistols (x0.75: 6 a bolt), no misfire. In Halo 2 the plain pistol
ratio HALVES a Halo 4 bolt (Halo 2's uncharged bolt 7 vs Halo 4's 14), where Halo 1's made it stronger.

**The Halo 4 route into Halo 2 (what the eight inherit):**
1. **No new reader.** `h4:` paths through the Halo 3 tools: h2_port_geometry / h2_port_textures kind 'h3' (world_rm = fp_rm),
   `h3_weapon_values --kit h4` (aim from the MODE block), the FP arms by the SAW's kind 'h4' (Halo 1's re-solve). Normal maps
   are signed DXN ('bump_snorm'). Copy `ports_h2/storm_rifle.py` section by section.
2. **READ THE MATERIALS' FUNCTIONS, not only their constants.** Halo 4 drives shader colours by object functions (`heat`,
   `overheated`): base64 `function_definition_data` = type, flags, colour 0 / colour 1 (BGRA). The Storm Rifle's display
   tints every layer by heat; boot 1 missed it ('does not fully light up like Halo 4's'). Halo 2 has a shader input for
   `heat` (the PR gauge), NONE for `overheated`: approximate on heat (the chevron at the warning threshold 0.8).
   Tool: `h4_material_dump.py --dir <shaders folder>` (every parameter + every function decoded).
3. **PIN THE FP BASE (`pin_base`) on every kind 'h4' port.** The re-solve leaves `base` far off its bind (Storm Rifle 27.5
   deg, the SAW 52 deg) and Halo 2 hangs the first-person flashlight on the arms' marker on `base` -- boot 2: 'the flashlight
   is not centred on the Arbiter'. Check: `h2_fp_base_check.py <key>` (0 deg after the pin). The SAW (52 deg): the user's
   call 2026-12-05 -- left until it comes up in play. **GUN `flashlight` MARKERS ARE HARMLESS (2026-12-09, one boot on The
   Arbiter, all 15 done ports at enhancer_marker1 + the patch):** barrel (AR, DMR, Needle Rifle) and grip markers alike sit
   'only slightly off' the vanilla Plasma Rifle, as do the ports with none; ONLY the SAW is 'completely mispositioned' -- its
   unpinned 52-59 deg `base` (every other port reads 0 deg). Nothing dropped; the SAW got `pin_base` (rework 2026-12-10: 52-59 -> 0 deg, the flashlight confirmed on The Arbiter) -- every kind 'h4' port is now pinned.
   **A TAUGHT 3P CLASS CARRIES ITS SOURCE'S EFFECT EVENTS (Gravity Hammer rework, 2026-12-10, confirmed on The Arbiter):**
   `h2_graph_teach --clone sword=melee` shares the sword's animations, and the sword's `ready` (Elite + Chief, frame 8) and
   the Elite's `draw` (frame 5) fire the ignite (blade_activate: a PINK lens flare at the weapon) -- seen in first person
   as a glow at leg height swinging left to right while readying. Fix on the clone only: `--retarget melee:ready=<the
   pistol's ready>` (Elite 214, Chief 163), `--drop melee:draw` (Elite). After any teach, list the source class's effect
   events (`effect events` in the graph's export) before calling a 3P look done.
4. **Halo 4 BLENDS, Halo 2 CUTS (B7 rule 4 holds for Halo 4):** h2_fp_anim_seams after every --write; `end_into` (now for kind
   h4, targets earlier in `map`). Halo 4's `overheated` is not between its neighbours: `{'hold': n}` of overheating's end (a
   still pose: tool warns 'no animated nodes'; it plays).
5. **Sounds:** `h4_bank` (Halo 1's h4_event specs), one sound per Halo 4 cue from the graph's .frame_event_list (sound events
   with frame offsets); flyby / impact from the shared banks. **HUD:** the CUI layout + `px_per_unit` 1.343 / `canvas`; the
   PR plate's weapon box is pistol-sized -- give a rifle all_images `boxes` (105..191 x 5..34).
6. **Armed:** `--no-replace` keeps a level's own squads only -- Outskirts has no Brutes; the Armed rule replaces the start
   squads. A two-handed port (not pistol, dual cleared) gets shieldless Jackals and the Grunt half rate on its own.

**New to the kit (each opt-in, proven -- FP regenerations of SAW + Flamethrower byte-identical; proof st1 textures + sounds,
old vs new 0 changed but tool's bitmap noise; reticle dry runs identical):** h2_port_textures `stages` / `levels` 'alpha';
h2_port_fp_anims `hold` / kind-h4 `end_into`; h2_port_sounds `h4_bank`; h2_port_reticle `px_per_unit` / `canvas`;
h4_material_dump.py, h2_fp_base_check.py (read-only, promoted at the close-out);
port_volume 'Storm Rifle' 0.15 (the next port 0.16).

**Closed:** checks on the built Outskirts (refs 0 problems, sounds all OWN, headroom 3.15 dB, check 10, world model, glyph
U+E14A captured 4a61482, resident), 4b re-run (8 decisions), 5b reports/h2_storm_rifle_5b.txt, fire rule k 1.000, catalog
35 rows (7d93c0d), AI entry (ace9d11), port_backup F:\HaloPortBackups\2026-12-05_storm-rifle-h2-final, enhancer hand-off
in the shared notes (`c1_storm_rifle_progress.md`).

## C2: what the Suppressor taught (2026-12-08 / 12-09, Step 10 alone, the Halo 4 route's first follower, DONE) -- for the seven Halo 4 ports after it

Halo 4's Suppressor is a complete Halo 2 port: `ports_h2/suppressor.py`. Tested in game, CLASSIC, 7 boots: Outskirts
(Original, boot 1; Marine trade), The Arbiter (Balanced, boot 2; Armed Elite / Grunt + trades), Sacred Icon (Armed Sentinel,
boot 3; Armed Flood + the Arbiter's flashlight, boots 4 / 4b), Outskirts (Armed Jackal shieldless, boot 5; Brute / Drone at
share 1, boot 6). Every item confirmed by the user. Residency: palette entry in all 13; ships with the batched rebuild.
PORTING "Halo 2: the Suppressor, wave C2" is the recipe; the shared notes' `c2_suppressor_progress.md` the log.

**Step 4a (user):** the SAW's chain (AR Halo 4 > Halo 3, SMG Halo 3 > Halo 2) with its cone re-check, plasma_fast kept,
and the shard at HALO 4'S OWN SPEED (60 -> 15 wu/s over 0..2.5 wu): a decelerating projectile keeps its own curve -- the
sibling-ratio re-check (16 -> 4) is for a CONSTANT-speed bolt. Read the source's initial / final velocity AND its
acceleration range before ratioing a speed.

**The C1 route, second port -- what HELD (now RULES for the seven after it):**
1. **No new reader** (`h4:` through the Halo 3 tools, kind 'h3' geometry / textures, `h3_weapon_values --kit h4`). RULE.
2. **PIN THE FP BASE** (`pin_base`; base 0 deg after, both species). RULE.
3. **Halo 4 BLENDS, Halo 2 CUTS** -- held, and wider than C1 saw: it is not only the cuts INTO an animation (`end_into`)
   but the END of one that Halo 4 blends into idle (ready: 'jumps into idle'). RULE: run h2_fp_anim_seams on every
   --write and give every non-overlay animation whose end sits off idle an `end_tail` (NEW, h2_port_fp_anims:
   `{anim: (target, frame, n)}`, n frames slerped onto the target's frame; 8 frames at 30 fps were right).
4. **`h4_bank` sounds, one per Halo 4 cue.** RULE. A cue whose foley is not in MCC's bank plays nothing (the throw
   cue): drop it. `gain` is the ABSOLUTE gain base (default -3): -3 dB = gain -6, not -3.
5. **The CUI crosshair at px_per_unit 1.343.** 'Good' first time again. RULE.
6. **The Armed rules for a two-handed port** (shieldless Jackals, the Grunt half rate, replace the start squads). RULE;
   plus: `--share` < 1 is a per-unit random draw, so a start squad can come out all-unarmed (boot 5's Brutes / Drones)
   -- test each species at `--share 1`.
NOT exercised here (still C1 observations): the materials' heat functions (a magazine weapon), the rifle plate `boxes`
(the BR plate's box is rifle-sized already).

**New observations (one port each, unless said):**
- **The FP flash ~0.03 wu low**: THIRD port (B7's arc, Halo 1's C2 flash, this) -> RULE: lift FP `primary_trigger` /
  `muzzle_flash` by marker_offsets from the start; here (0.01 forward, 0, 0.015 up) after +0.03 was 'too high'.
- **Barrel `first person offset` = the FP shot trace's start**: a clone donor's 0,0,0 starts the projectiles at the
  camera. Set it to the posed muzzle (h2_port_numbers, `anchor` on a zero run: h2_field_anchor.py measures it).
- **The cache's shipped material can be a SHATTER material with no colour map**: build the diffuse from its control
  (h4_standin_diffuse.py). Halo 2's bloom shader (tex_bump_illum_bloom) gives little: not worth a boot.
- **A cloned impact / fizzle look**: type-0 colour runs are STORED 20 bytes (match 20, not the export's 28); pooled paths
  of one length refuse `retarget_all` -- a same-length new path set on every record + each string swapped by name (the
  config's `--repoint-impacts`) is exact and tool-verifiable.
- **THE ARBITER FLASHLIGHT ON TEST MAPS**: the kit's Arbiter FP light is the Chief's spot (above-left); only the
  enhancer's h2_arbiter_flashlight puts it on the axis. h2_port_test_map now applies it to every test map (edda574):
  an Arbiter flashlight seen on an older test map was the kit spot, whatever the port did. Whether a gun's own FP
  `flashlight` marker overrides it: the h2-gun-flashlight session.

**New to the kit (opt-in, proven):** h2_field_anchor.py (read-only, promoted at the close-out re-check: the
anchor of a zero-run field, measured on a tag where it is not zero -- both of this port's anchors reproduced); h2_port_fp_anims `end_tail` (SAW / Storm Rifle / Flamethrower FP sources regenerate,
94 files 0 changed; 6065be4); h2_port_test_map's Arbiter flashlight step (edda574); port_volume 'Suppressor' 0.16 (the next
port 0.17).

**Closed:** checks on the built Outskirts (refs 0 problems, sounds all OWN but the KEEP smg_ammo pickup, headroom 3.16 dB,
check 10, world model, glyph U+E14B captured d36adcf, resident), 4b re-run (list 2 = 0; lists 3 / 4 / 5 recorded row by row, 30 decisions; NOT carried: Halo 4's three hardlight
attachment effects on the gun), 5b
reports/h2_suppressor_5b.txt, fire rule k 1.000, catalog 40 rows (936a520, unchanged), AI entry, port_backup
F:\HaloPortBackups (suppressor-h2-final), enhancer hand-off in the shared notes (`c2_suppressor_progress.md`).

**Rework 2026-12-15 (rule 2b), the latent impact look C3 found:** C2's boots were all on Sacred Icon's metal; its tags still
held the stock chain the Boltshot replaced -- the material effects' impact_plasma_medium SOFT TERRAIN (green-cyan flash +
green burn), the shard's response slots on plasma_slow soft_terrain / hard_metal_thick (cyan; default material, liquids,
the glass fizzles), the impact's plasma_burn -> inner glow on a CYAN map -> cyan additive outer glow, and the fizzle's
untintable plasma twirl. Read off the tags before any boot (the fizzle's own two decal maps measured grey: its orange was
right). C3's recipe as the port's own copies (suppressor_impact_soft / _burn / _burn_inner_glow on the red Brute map /
_burn_outer_glow / _slow_soft / _slow_metal; twirl -> flash_c_generic_med), C3's colours: the shard's 66-tag chain equals
the Boltshot's. Boot 8, Outskirts Balanced: 'orange with no green' (user). NOTE: the Boltshot CLONES these Suppressor tags;
its tags and re-runs are untouched, but a from-scratch Boltshot regeneration would now meet the fixed chain and its
wiring rows (old = Bungie's paths) would refuse. Shared notes: `c2_suppressor_impact_rework.md`.

## C3: what the Boltshot taught (2026-12-13 / 12-15, Step 11 alone, the Halo 4 route's first pistol and charged pair, DONE) -- for the six Halo 4 ports after it

Halo 4's Boltshot is a complete Halo 2 port: `ports_h2/boltshot.py`. Tested in game, CLASSIC, 9 boots: Outskirts (Original,
boots 1-6: Marine trade, the charge glow, the impact / scorch chain), The Arbiter (Balanced, boot 7; Armed Elite / Grunt +
trades), Outskirts (Armed Jackal / Brute / Drone at share 1, boot 8), Quarantine Zone (Armed Flood / Sentinel at share 1,
boot 9). Every item confirmed by the user. Residency: palette entry in all 13; ships with the batched rebuild. PORTING
"Halo 2: the Boltshot, wave C3" is the recipe; the shared notes' `c3_boltshot_progress.md` the log.

**Step 4a (user):** ONE YARDSTICK PER MODE (the Magnum for the bolt, the Shotgun for the blast, 7 rounds a blast), Halo 1's
pick. A per-mode port goes into the catalog as `extra_rows` with explicit barrel `index` / `nth` over an EMPTY table
JSON; the fire rule is worked BY HAND (rof_balance_check reads chain tables only) and set as `fire_rule_damage` with its
reasoning; h2_role_compare reads one barrel and one projectile, so its 5b row needs hand-corrected lines beside it.

**C2's RULES, third port -- all that were exercised HELD:** no new reader; PIN THE FP BASE; Halo 4 blends / Halo 2 cuts
(`end_into` + `end_tail` on the ready); `h4_bank` sounds with the absolute `gain`; the CUI crosshair at px_per_unit 1.343;
the FP flash lift (0.01, 0, 0.015) and the barrel `first person offset` at the posed muzzle FROM THE START (no boot spent
on either). The Armed rules for a ONE-handed port: Jackals KEEP their shields (h2_port_test_map gives them back); every
species at `--share 1`. Not exercised: the materials' heat functions (the charge look went onto FP cards), the plate `boxes`.

**New observations (one port each):**
- **A second barrel shares the magazine**: each barrel has a hidden magazine index (0 / 0 = one magazine, rounds per shot
  taken from it); HEAT is added once per SHOT. Read both before boot 1 and ask the user how a mode costs rounds.
- **Halo 2's auto-reload** fires below the barrel's `minimum rounds loaded`; 'can fire with partial ammo' alone does not
  stop it. Halo 4's rule = minimum 0 + partial (user). Halo 1 followed it (41f01ad, the H1 session).
- **A charge glow on the gun in first person needs FP GLOW CARDS** (`fp_cards`, opt-in): attachments draw at the WORLD
  model's markers. Render AFTER the textures step has made the card shader; clear the template's environment layer.
- **A recoloured impact is a CHAIN, and the colour is in the BITMAPS**: material effects per material (soft terrain is
  the green one), the projectile's material-response slots (they DO play here), untintable additive particles, and the
  burn decal's inner / outer glow. `tool export-bitmap-tga` the decal maps before tinting: a decal tint MULTIPLIES its
  map (orange x cyan = green); Bungie's `_brute` twins are red and take an orange tint. Test impacts on SAND and GLASS,
  not only metal: C2's Sacred Icon boots never showed the soft-terrain green (a latent C2 look, recorded for the coordinator).
- **A clone donor's unused sounds count**: the Fuel Rod's zoom sounds stay BORROW until repointed (the ready, as the
  Concussion Rifle / Grenade Launcher); an own lsnd in the effects folder is a recorded KEEP (the Focus Rifle's case).
- **THE AI**: Halo 4's m020 entry fires bolts only (special fire 0); Halo 2's stock Plasma Pistol overcharge is only the
  JACKAL character's own entry. User: enemies fire normally -- no charge behaviour.

**New to the kit (opt-in, proven):** h2_port_geometry kind 'h3' `fp_cards` (27e2ac2, proof bs2); h2_port_meter `pip_w`
(f97e72f, proof bs1); port_volume 'Boltshot' 0.17 (the next port 0.18); port_field_audit `--section` (a second mode's
pair from the CLI; three ports' audits byte-identical before / after); h2_bitmap_colors.py (read-only: a bitmap's
colour by radial bands, via export-bitmap-tga -- reproduces boot 5's hand measurement); port_backup's H2 list now
carries h2_field_anchor / h2_bitmap_colors / the two 4a scripts / h4_standin_diffuse / the Boltshot table.

**Closed:** checks on the built The Arbiter / Outskirts (refs 0 problems, sounds all OWN + the KEEP bs_charging, headroom
3.17 dB, check 10, world model, glyph U+E14C captured 2314a97, resident), 4b re-run (list 2 = 0 in all five tags, bolt + blast pair; lists 3 / 4 / 5 decided row by row; 86 written
values read back), 5b
reports/h2_boltshot_5b.txt, fire rule k 4/3 by hand, catalog 34 rows (5afb7bd, unchanged), AI entry, port_backup
F:\HaloPortBackups (boltshot-h2-final), enhancer hand-off in the shared notes (`c3_boltshot_progress.md`).

## C4: what the LightRifle taught (2026-12-15 / 12-16, Step 12 alone, the Halo 4 route's first scoped burst rifle, DONE) -- for the five Halo 4 ports after it

Halo 4's LightRifle is a complete Halo 2 port: `ports_h2/lightrifle.py`. Tested in game, CLASSIC, 4 boots: Outskirts
(Original, boot 1; Marine trade), The Arbiter (Balanced, boot 2; Armed Elite / Grunt + trades), Outskirts (Armed Jackal
shieldless / Brute / Drone at share 1, boot 3), Quarantine Zone (Armed Flood / Sentinel at share 1, boot 4). Every item
confirmed by the user. Residency: palette entry in all 13; ships with the batched rebuild. PORTING "Halo 2: the LightRifle,
wave C4" is the recipe; the shared notes' `c4_lightrifle_progress.md` the log.

**Step 4a (user):** the BATTLE RIFLE for both modes (one hop, burst for burst), plasma_fast kept, the Carbine as donor.
Per-barrel catalog rows over an empty table (C3's way); the fire rule by hand (k 1.0577 on the scoped shot: 0.3467 s
fires every 11 ticks).

**THE SCOPED MODE IS NATIVE IN HALO 2 (point 1, boot 1):** `latch-zoom` fires the trigger's PRIMARY barrel unzoomed and
its SECONDARY barrel zoomed. No stock player weapon shows it (BR 0 / 0, Carbine 1 / 1; only the AI Sentinel Enforcer's
rocket 0 / 1). Halo 1 has no such field (user's question, checked: `use error when unzoomed` and `aim assists only when
zoomed` are its only zoom flags). For a Halo 4 zoom-switched weapon (Binary Rifle? Railgun? read each one's trigger):
donor a weapon with TWO barrels on ONE magazine (the Carbine) and point the trigger 0 / 1.

**C2's RULES and C3's observations, fourth / second port -- all that were exercised HELD:** no new reader; PIN THE FP BASE
(0 deg); Halo 4 blends / Halo 2 cuts (6 seams eased by `end_into`, 0 left); `h4_bank` with the absolute `gain`; the CUI
crosshair at 1.343 ('good' first time); the FP flash lift and the barrel `first person offset` at the posed muzzle; the
Armed rules for a two-handed port; **C3's 'a second barrel shares the magazine' HELD (the scoped shot took 3 rounds =
one meter column) -> RULE**; C3's impact chain cloned whole ('bolt and impact are good'). Not exercised: the materials'
heat functions (none on this gun), the plate `boxes` (the BR plate).

**New observations (one port each):**
- **The burst is `shots per fire` at the barrel rate** (+ fire recovery), in Halo 2 as in Halo 4 -- Halo 1's 'burst by
  spew time' does not apply here.
- **CUI art decodes DOWNSCALED** (the LightRifle's ammo strips: 106 px, 7-px pips): read pip sizes off the decoded
  sprite, not the source bitmap (boot 1: '3 rows of 24').
- **The BR / Carbine HUD's right_crosshair FLIPS its sprite** (the Needle Rifle's find, a second HUD) -- a scope picture on
  it needs flags 0.
- **Glow surfaces that ride the body z-fight** (0-0.5 mm): geometry `decal_lift`. **Halo 2 draws a self_illum_map as it
  is**: a Halo 4 glow (colour map x si 20) needs its map LEVELLED (here 44 % -> full); the fuel rod glow clone's GREEN
  emissive must be set (C2 / C3 did; checked). **h2_port_textures reseeds the shaders**: re-run h2_port_weapon and
  h2_port_numbers after it.
- **Halo 4's firing light-up is an EFFECT** (hardlight sprites at the gun's markers), not a material function;
  `illumination`-driven FP cards at rear / lower markers read as stray flashes (boot 1): dropped. Halo 4's
  primary_trigger can sit INSIDE the bore (here 1.2 cm behind the iris): measure against the muzzle markers.
- **A seed graph with too few sound slots** (the Carbine's 6 for 8 cues): fold an animation's cues into one sound
  (`~<seconds>`).
- **A file made in a SHARED kit folder while a proof runs is removed by its restore** (proof lr3 took the scope shader):
  no shared-folder writes during a proof.

**New to the kit (opt-in, proven by narrowed proofs, all clean -- old vs new only tool's bitmap noise, kit restored):**
h2_port_meter `column_major` + `tick_art h3_rows` (lr1, 752159e); h2_port_scope `art images` with no chud (lr2, dbb2076);
h2_port_sounds h4_bank `~<seconds>` (lr3); port_volume 'LightRifle' 0.18 (the next port 0.19); read-only h2_lr_ttk_4a.py,
h2_trigger_barrels.py (every weapon's trigger / barrel pair, H2 or `--h4`), h4_wwise_tree.py (a bank's container tree: the
`obj_<id>` specs), h2_uv_levels.py (a bitmap's values under one material's UVs) -- the last three promoted at the
close-out re-check (2026-12-17), when 4b lists 3 / 4 / 5 were also decided row by row and 57 written values read back.

**Closed:** checks on the built Quarantine Zone (refs 0 problems, sounds all OWN + the KEEP carbine_ammo_pickup, headroom
3.18 dB, check 10 with Halo 1's three unseen looks, glyph U+E14D captured, resident), 4b re-run (list 2 = 0 in all five
tags but the weapon's 'old message index' by name: the port's own lines; bounding radius 0 / rider transfer 0.5 written),
5b reports/h2_lightrifle_5b.txt, fire rule k 1.0577 by hand, catalog 24 rows (2ea84ef), AI entry (m020 #16), port_backup
F:\HaloPortBackups (lightrifle-h2-final), enhancer hand-off in the shared notes (`c4_lightrifle_progress.md`).

## C5: what the Scattershot taught (2026-12-17 / 12-18, Step 13 alone, the Halo 4 route's first shotgun, DONE) -- for the Halo 4 ports after it

Halo 4's Scattershot is a complete Halo 2 port: `ports_h2/scattershot.py`. Tested in game, CLASSIC, 15 boots (three of
them live pokes of the staged map): Outskirts (boot 0 the stock shotgun's reload probe; 1-1j Original: the reload, the FP
pose and seams, the FP flash; Marine trade), The Arbiter (2-2d Balanced: Armed Elite / Grunt / Sentinel, then Jackal
shieldless / Brute / Drone / Flood at share 1; Elite trade; the Arbiter's hand). Every item confirmed by the user.
Residency: palette entry in all 13; ships with the batched rebuild. PORTING "Halo 2: the Scattershot, wave C5" is the
recipe; the shared notes' `c5_scattershot_progress.md` the log.

**Step 4a (user):** the SHOTGUN yardstick; Balanced 4 shards x 18.857 (the plain count ratio), the cone by the Shotgun
ratio, magazine 10 / 30 / 40, reload x0.75; the super detonation ported and ratioed, its count 4 shards Balanced / 6
Original (field = wanted - 1: B2's rule, HELD).

**Earlier rules, exercised here -- all HELD:** pin the FP base; Halo 4 blends / Halo 2 cuts (start_from, end_into, cut:
no seam left); h4_bank; the CUI reticle; the Armed rules for a two-handed port; C3's impact chain cloned whole (glass
orange in game; soft terrain field-identical to C3's confirmed chain); C4's 'a second barrel shares the magazine' not
exercised (one barrel). Three observations now seen on a SECOND port -> **RULES**:
- **Glow surfaces that ride the body z-fight** (C4): the bars sit 0.7 mm off the body here -> geometry `decal_lift` from
  the start.
- **A Halo 4 shot start measured from a marker can sit INSIDE the bore** (C4's primary_trigger 1.2 cm in): here the six
  glowing shards spawned inside the gun -> the barrels' `first person offset` at the barrel TIP, re-measured after every
  FP move (model_offset moves the tip).
- **The FP flash draws LOW** (C2 ~3 cm, here ~5 cm): the FP model's primary_trigger / muzzle_flash marker places it ->
  lift that marker, CALIBRATE BY POKE (h2_map_poke on the staged map; a control colour shows which marker draws it).

**New observations (one port each):**
- **Halo 2's shell reload, measured** (h2_reload_probe.py): enter adds no round; one continue a round at the continue
  ANIMATION's pace; continue_EMPTY only for an empty magazine's first shell, continue_FULL for the rest, reload_exit at the
  end; exit_empty / exit_full / reload_empty / reload_full never. Give each label its own animation and the probe names
  it. A shotgun from another game: measure, then map.
- **The extra FP flash was the flash's own later ticks** during a big ONE-frame kick (4.65 cm): lifespan 0.1 s = 3 ticks.
  World coordinates hide it but leave the flash where it was born (every Bungie FP flash is LOCAL) -> local + a ONE-TICK
  lifespan by anchored byte_edits. C2-C4 carry the same flash (suppressor_fire -> boltshot_fire -> light_rifle_fire /
  scattershot_fire, 0.1 s) unchanged: their small kicks never showed it. The built map DEDUPLICATES function data (one 0.1 lifespan: 108 refs): poke a pointer, never a shared value.
- **A big-kick fire animation** (Halo 4 blends its 24-frame fire into idle at ~3 deg a frame): every resampling stops dead
  on arrival -> `cut` (the kick, held, bent into idle by end_into).
- **The Dervish's wrist offset is keyed by the SOURCE animation** (h1_fp_retarget runs before the map's renames): a port
  that renames its source animations must key them by the Halo 4 name, or those animations jump.
- **A vertex count cannot judge a grip**: the fewest-inside wrist offset hung the palm 4.5 under the gun ('off the gun').
  Judge the palm on the underside (h2_fp_hand_check palm) at the CHIEF'S wrist first, then the digits one by one. The
  Elite's l_pinky is a SECOND THUMB at the palm's base: along the Chief's little finger it can rise through a fat
  fore-end -> `finger_from` / `finger_turn` per digit; keep a thumb visible where the Chief's is (user).
- **An AI shotgun in Halo 2 does not close in**: the Shotgun's distances give mid-close fire; closing in is the
  character's (the Flood rush, mostly to melee) -- Halo 2's own behaviour, kept.
- **The Armed test layout must replace the FIRST FIGHT**: The Arbiter's nearest squad by distance is the Grunt Birthday
  Party Easter egg (the start is ~180 wu from the first fight) -> h2_armed_test `START_SQUADS` (04a listed; add a level
  when its test misses: h2_script_dump's startup chain gives the ai_place order).

**New to the kit (opt-in, proven by narrowed proofs, all byte-identical old vs new):** h2_reload_probe.py (read-only);
h2_port_fp_anims source_events 'frames' (ss1), `start_from` (ss2), `retime` (ss3 / ss4), `cut` (ss5), `finger_from`
(05b995b5: LightRifle 16 / Flamethrower 14 Dervish files), `finger_turn` (26e3e6f9: LightRifle 16 / Storm Rifle 18);
h2_port_weapon `byte_edits` used with anchors for a duplicated function; h2_armed_test `START_SQUADS` (62e731b0: Outskirts
and Cairo Station layouts byte-identical); port_volume 'Scattershot' 0.19 (the next port 0.20).

**Closed:** checks on the built Arbiter (refs 0 problems, sounds all OWN + the KEEP shotgun_ammo, headroom 3.19 dB, the
FP flash confirmed, glyph U+E14E captured (b172e58b), resident), 4b re-run (list 2: every row a recorded decision;
written values read back = Halo 4's own), 5b reports/h2_scattershot_5b.txt, catalog 24 rows (0b3155bd), AI entry (m020 #18
over the Shotgun), port_backup F:\HaloPortBackups (scattershot-h2-final), enhancer hand-off in the shared notes
(`c5_scattershot_progress.md`).

**Close-out re-check (user, 2026-12-19: 'check if every ported step is done, especially 4b; check if any tools used and
needed are left uncommitted'):** 4b lists 3 / 4 / 5 of all three audits decided ROW BY ROW in the config (29 decisions;
new: Halo 4's flashlight / power_on / ground / reload weapon effects and its two stuck-shard sounds not carried -- Halo 2's
own Needler shard has none; the detonation damage flags = the Needler clone's; the plain detonation damage, in no audit,
zero and read back). Every step section present (1-5, 5b, 7-11, residency, catalog). The scratch measurements a later
port needs PROMOTED (dcd30f81, 44edb9e8): h2_fp_hand_check `digits` / `views` / `eye` / `swing`, h2_squads.py (a level's
ai_place order: START_SQUADS), h2_port_test_map `--stage-built`, h2_map_poke `--tol`, h2_fp_anim_seams `--chain`,
h2_effect_particles' coordinate system, h2_decal_gap.py. The new `--chain` found Halo 4's shell loop leaving the left
INDEX flexed (~86 deg over frames 16-19, never returned: Halo 4 blends the next shell) -- a finger snap at each shell
in BOTH species, not reported in game; offered, not changed. TRAP (this re-check): `--stage-built` on a level another
session had BUILT staged it -- The Great Journey was staged and restored at once (SHA-1 identical); list port_test first.

**Rework 2026-12-22 (rule 2b), the muzzle light C6 found:** the cloned light still cast the stock Shotgun's pale yellow -> Halo
4's own muzzle_flash.cheap_light colour (1, 0.122, 0) (user: 'the same way, no boot needed': NOT booted; read back, nothing
else changed). Ships with the batched rebuild.

## C6: what the Binary Rifle taught (2026-12-20 / 12-21, Step 14 alone, the Halo 4 route's first sniper, DONE) -- for the Halo 4 ports after it

Halo 4's Binary Rifle is a complete Halo 2 port: `ports_h2/binary_rifle.py`. Tested in game, CLASSIC, 6 boots: Outskirts
(Original, boots 1-1c: FP position, meter, zoomed reticle, flash, plate, the beam's start; Marine trade), The Arbiter
(Balanced, boots 2-2b: Armed Elite / Grunt / Sentinel, then Jackal / Brute / Drone / Flood at share 1; Elite trade; melee;
the red zoomed reticle), Outskirts again (boot 3, 2026-12-22: the muzzle light). Every item confirmed by the user. Residency:
palette entry in all 13; ships with the batched rebuild. PORTING "Halo 2: the Binary Rifle, wave C6" is the recipe; the shared notes' `c6_binary_rifle_progress.md` the log.

**Step 4a (user):** the SNIPER ratio (Halo 1's pick), the one-hit kill left to the ratio (on Legendary an Elite minor needs
97.5 a shot for one body shot: Original 129 does it, Balanced 72.6 takes 2 body / 1 head), error Halo 4's own 4 deg hip / 0
scoped. A sniper's 4a needs HEAD counts beside body counts (h2_bi_ttk_4a.py: Halo 2's head sections are `headshottable`).

**THE TRIGGER (C4's question):** Halo 4's Binary is a plain latch on one barrel (h2_trigger_barrels --h4) -> the Sniper donor.
Read every Halo 4 port's trigger first: only zoom-switched weapons need the Carbine shape.

**Earlier rules, exercised here -- all HELD but one:** pin the FP base; Halo 4 blends / Halo 2 cuts (3 seams eased); h4_bank
with the absolute gain (fire -6 dB, the third port to want it: start Halo 4 fire sounds at gain -9); the CUI reticle at 1.343;
decal_lift on the glow from the start; the barrel `first person offset` at the TIP (here Halo 4's primary_trigger sits on the
face), re-measured after every FP move; C3's impact chain cloned; C5's FP flash clone (local, one tick) -- no second burst;
the Armed rules for a two-handed port. **C5's Arbiter hand (no wrist offset, the l_pinky along the index, the thumb turned
about the gun's up axis) HELD on a second gun -> RULE:** start every kind 'h4' Dervish there, judge the palm, then the digits;
the SAW-era DERVISH_LEFT hung the palm 1.85 units under this gun. **C5's `cut` HELD (the melee) -> RULE:** an animation whose
last frames still move (Halo 4 blends the rest) gets `cut` + a long end_into, not a longer ease. **C4's 'CUI art decodes
downscaled' HELD -> RULE:** pip_w from the decoded sprite (the Binary's strip decodes at a third; pip_w 120 drew both shards
in each tick). **C4's 'too few seed sound slots' HELD -> RULE:** count the seed graph's sound references against Halo 4's cues
before step 9 and pick the seed for it (the sniper's 4 vs 6 cues -> the Carbine's 6).
**NOT HELD: C2's 'the FP flash draws LOW' (C5: ~5 cm).** Here the lift went the wrong way ('moved the wrong direction'); the
final marker is 0.5 cm LEFT and no higher than the bore. The rule is now: put the flash marker at the muzzle and CALIBRATE it
(user's direction, or C5's poke) -- no blind lift.

**New observations (one port each):**
- **A fast projectile's trail begins after its FIRST UPDATE** (2799 wu/s = 93 wu out), so in first person it seems to start at
  the screen centre however right the barrel's `first person offset` is (any point a few units out projects next to the
  crosshair). A SLOW LAUNCH puts that first point beside the muzzle: initial 6 wu/s, full speed within 0.4 wu (`acceleration
  range`); 150 wu/s over 5 wu was not enough. Halo 1's C6 met the same first point (its fix was the offset alone). Balance
  rows: the final velocity only.
- **Halo 2's HUD gates every widget by zoom**, so Halo 4's reticle PAIR is possible (Halo 1's one-reticle limit was Halo 1's):
  the unzoomed crosshair hidden while zoomed, the zoomed reticle on the sniper HUD's per-level LABEL widgets
  (h2_port_reticle `--section`). Reused label widgets register at their top-left and read input 'BASIC zero': centre them
  (0.5, 0.5) and give them 'UNIT autoaimed' to turn red.
- **THE PLATE'S BOX MUST COVER THE DONOR'S SYMBOL.** The plate behind the symbol is rebuilt from the pixels beside the box; a
  fallback box inside the sniper's drawing left its stock and blue ramps (the 'smear' twice, through two redraws). Measure the
  donor symbol's extent (blue + alpha) on image 0; green is the plate's. A port with no source HUD icon can draw from its own
  approved pickup glyph (`icon_art` `png`).
- **A zero ELEMENT has no anchor**: byte_edits on the run ending in the element's material string id (unique), tool-checked.
  A new path the same length as the shader's old one makes the pooled swap refuse: repoint that map first. h2_port_numbers
  prints FAILED and goes on: grep every write.
- **Glass**: Halo 2's BSP glass in Outskirts stops the stock Sniper too -- a material row is not the whole story; test a
  stock twin before chasing it.

**New to the kit (opt-in, proven by narrowed proofs -- old vs new only the bitmap tags restamped, kit restored 0):**
h2_port_reticle `--section` / `hud_from` / `widgets` (c6r, 84706c87); h2_port_hud_plate `icon_art` `png` (c6p); read-only
h2_bi_ttk_4a.py; port_backup's H2 list now carries C5's and C6's scripts / tables; port_volume 'Binary Rifle' 0.20 (the next
port 0.21).

**Closed:** checks on the built The Arbiter (refs 0 problems, sounds all OWN with no keep, headroom 3.2 dB, check 10, glyph
U+E14F captured, resident), 4b re-run (list 2 = 0 in all three tags; 61 written values + the glass byte edit read back;
lists 3 / 4 / 5 decided row by row, 22 decisions; not carried: Halo 4's scoped glare -- user), 5b reports/h2_binary_rifle_5b.txt,
fire rule k 1 by hand (2.2 %), catalog 15 rows, AI entry (m020 #26 over the sniper), port_backup
F:\HaloPortBackups\2026-12-21_binary-rifle-h2-final, enhancer hand-off in the shared notes (`c6_binary_rifle_progress.md`).

**Close-out re-check (user, 2026-12-22: 'check if every ported step is done, especially 4b; tools left uncommitted?'):**
every pipeline section present (the LightRifle's set + `reticle_zoomed`); 4b: the 61 distinct list-3 / 4 / 5 rows of the
final audit matched line by line -- 8 more decisions (30 now: Halo 4's older response table, the projectile's AI-velocity /
flyby-response fields, the weapon's object functions and attachment flags, the FP offset block, the firing damage, the
beam's per-material impact sounds = C3's chain, and the muzzle light). **THE MUZZLE LIGHT had been
missed:** the clone still cast the sniper's warm yellow (0.98, 0.80, 0.47) though a step-3 comment said recoloured -> Halo 4's
own firing light, (1, 0.05, 0) (user: 'fix the muzzle light'; boot 3: 'the change is good'). A cloned light is in NO audit
(4b reads weapon / projectile / damage): read its diffuse / specular upper bound, and take Halo 4's from the weapon's
fx\parts\firing_1p.cheap_light (`color` function, BGRA). Promoted from scratch: the 4a report's
per-Elite-rank and head-section tables into h2_bi_ttk_4a.py (the report regenerated, identical), and NEW read-only
h2_plate_box.py (a plate's symbol box: run it on the donor before `fallback_box` -- reproduces (68, 197, 5, 34) for the
sniper). Nothing of the port's left uncommitted; backup refreshed.

## C7: what the Railgun taught (2026-12-22 / 12-23, Step 15 alone, the Halo 4 route's first charged single shot, DONE) -- for the ports after it

Halo 4's Railgun is a complete Halo 2 port: `ports_h2/railgun.py`. Tested in game, CLASSIC, 5 boots: Outskirts (Original,
boots 1-1b: FP position, hands, HUD, the slug's look, two charge probes; Marines at share 1), The Arbiter (Balanced, boots
2-2b: Armed Elite / Grunt / Sentinel, then Jackal / Brute / Drone / Flood at share 1; Elite trade), Outskirts (boot 3,
Balanced: the Chief's look-down hand, the world model, check 10). Every item confirmed by the user, but ONE handed to a
halo2.dll session (the reload, below). Residency: palette entry in all 13; ships with the batched rebuild. PORTING "Halo 2:
the Railgun, wave C7" is the recipe; the shared notes' `c7_railgun_progress.md` the log and the enhancer hand-off.

**Step 4a (user):** the ROCKET ratio per part (Halo 1's pick): slug 90 + blast 150 = 240 a hit, both explosion_large (x0.5 on
Elite shields: the Legendary Elite minor's one-hit needs 255 -> 2 shots, the pick's recorded cost); charge / hold x1.
h2_rg_ttk_4a.py. h2_role_compare models the slug alone (one barrel, one projectile): 5b needs hand-corrected lines.

**THE TRIGGER (C3's latch-autofire charge on a magazine, second use) -- probed, three findings:**
1. **A RELEASE WHILE CHARGED FIRES** (Halo 1's one-trigger charge cannot): Halo 4's charge HOLD carries over as it is --
   autofire 0.2 s, charging 0.75 s, charged 1.5 s, then the overcharged discharge. Held after the shot: nothing more.
2. **Cues read full AT the charge, not before** (Halo 1's C7 'full 0.25 s before the shot' was for a gun that fires AT full):
   with release-to-fire an early cue wastes the release -- the user's six releases 0.70 s into the 0.75 s charge all fired
   nothing. Bars full at 0.97 of `primary_charged`, `overcharged` resampled to the charge. RULE for a release-fired charge.
3. **A press during the reload CHARGES DURING it** and the slug fires the moment the round counts (the reload's primary
   keyframe, 36 of 81): the charge skipped. No tag field prevents it; B4's keyframe move cannot reach Halo 4's timing
   (Halo 4's allow interruption, 29, comes before its keyframe). The user picked a halo2.dll option (Halo 1's
   h1_charge_latch twin, opt-in per tag) -> its own session, h2-charge-latch-dll. The Boltshot, the Grenade Launcher (left
   as is earlier, no dll -- the user's call then) and the Spartan Laser are candidates for its flag.

**Earlier rules, exercised here -- all HELD:** pin the FP base; Halo 4 blends / Halo 2 cuts (eased; `start_from` puts fire_2
on the held charge pose; the cancelled charge's cut left -- Halo 2 has no blend for it); h4_bank with fire at gain -9 (the
FOURTH port: start there); C6's slow launch for a fast trail (6 -> 100 wu/s within 0.4 wu); the barrel's first person offset
at the tip, re-measured after the FP move; C5 / C6's Arbiter hand (finger_from, finger_turn, the Chief's wrist) -- plus a 1 cm
lower wrist for both species on this gun; count the seed's sound slots (the Flak's six; the Dervish's Flak has five); B6's
charge AI (overcharge special fire) for a charge trigger that enemies and allies must fire -- Marines from 'struggled' to
'consistently'; B4's HUD trap (the 1-round magazine's low cutoffs); the cloned muzzle light read by hand (Halo 4's blue).

**New observations (one port each):**
- **Halo 4 OVERLAY deltas drift the left hand on Halo 2's re-solved arm** (look 1.6 units, the walk 0.4: 'when looking down
  the gun moves on its own'); Halo 4's own hand-vs-gun drift is 0.3. `overlay_resolve` re-solves each overlay frame from
  Halo 4's full pose. Earlier Halo 4 ports (C1-C6) carry the old deltas: if their look-down hand is ever reported, switch it
  on (opt-in; their sources regenerate byte-identical without it).
- **A source's charge-slug look may be another weapon's**: Halo 4's railgun burst is built from the frag grenade -> Halo 2's
  frag burst / material effects / smoke trail, not the cloned plasma bolt's sticky look (user: 'more physical').
- **A 3P label decides per species**: pick the weapon NAME by reading every species' combat-mode types (`rifle` / `sr` kept
  the Grunts on the fuel rod's shoulder through TEACH_TYPE, as the user wanted; `br` would have given them the one-handed
  plasma-rifle carry).
- **A 1x1 Halo 4 bitmap** (CUI `white_pix`, a8r8g8b8) decoded transparent through h4_bitmap.py: path-name art now decodes
  through h4_tags in h2_port_reticle.
- **The 3P charge glow is hard to see on Sentinels** (the body hides most of the gun) -- left.

**New to the kit (opt-in, proven by narrowed proofs):** h2_port_fp_anims `overlay_resolve` (in memory, old vs new: the
Storm Rifle / Scattershot / Binary Rifle's 104 source animations byte-identical; the proof tool's `animations` step does
not run kind 'h4' FP -- prove h2_port_fp_anims with `h2_fp_anims_proof.py --rev <before> --keys ...`, read-only:
write_jma captured, old vs new module in memory); h2_port_reticle path-name Halo 4 art (rg1) through
h4_tags (rg2); read-only h2_rg_ttk_4a.py; port_volume 'Railgun' 0.21 (the next port 0.22); port_backup's H2 list carries C7's.

**Closed:** checks on the built The Arbiter (refs 0 problems; sounds all OWN, the charge loop's lsnd a keep; headroom 3.21 dB;
glyph U+E150 captured; resident), check 10 (the FP flash mostly hidden by the charge light, 'seems right'), the world model,
4b re-run (list 2 down to the first pass's decided rows), 5b reports/h2_railgun_5b.txt (hand-corrected), the fire rule
(does not bind: one shot a release, 1-round magazine), catalog 11 rows, AI entry (Halo 4 #37 + B6's charge AI), port_backup
F:\HaloPortBackups\2026-12-23_railgun-h2-final, enhancer hand-off in the shared notes. Also from this session (the user's
decision, not built, an enhancer task; `crouch_flag_scan.py` reads every game's shipped flags): Jackals "Must Crouch To Shoot" -- Halo 2 with two-handed weapons, Halo 3 / ODST /
Reach / Halo 4 with one-handed (Bungie's shielded-Jackal pattern); the shared notes' `jackal_must_crouch_handoff.md`.

## C8: what the Sticky Detonator taught (2026-12-23 / 12-24, Step 16 alone, the Halo 4 route's first one-handed explosive, DONE) -- for the port after it

Halo 4's Sticky Detonator is a complete Halo 2 port: `ports_h2/sticky_detonator.py`. Tested in game, CLASSIC, 7 boots: Outskirts
(Original, boots 1-1c: the loaded charge, the backpack icon, FP position, the stick, the ammunition diagnostic, the beep; Marine
trade, Marines fire it), The Arbiter (Balanced, boots 2-2c: Armed Elite / Grunt / Sentinel, then shielded Jackal / Brute / Drone /
Flood at share 1; Elite trade; the Arbiter's hands). Every item confirmed by the user. Residency: palette entry in all 13; ships
with the batched rebuild. PORTING "Halo 2: the Sticky Detonator, wave C8" is the recipe; the shared notes'
`c8_sticky_detonator_progress.md` the log and the enhancer hand-off.

**Step 4a (user):** the PLASMA GRENADE ratio on the burst (240, radius 1.0 -> 2.59, explosion_small), the attached slot EMPTY and no
impact damage (all damage in the burst: Halo 1's user rule), the holes by the ROCKET ratio. Read the source's ATTACHED burst before
pricing a stuck kill: Halo 4's attached top equals its free top (no stuck bonus), so the free burst at distance 0 is the stuck kill
and Halo 2's attached slot stays empty (whether Halo 2 adds both slots to a stuck victim is still unmeasured: B6's 'probably').
h2_sd_ttk_4a.py. h2_role_compare models the impact alone: an all-burst port's 5b needs hand-corrected lines (as C7's).

**THE DETONATION (user):** Halo 1's stick + 0.5 s fuse 'when at rest'. Halo 2's whole trigger / fuse vocabulary was read first
(h2_trigger_barrels --all; tool.exe's enum strings: no tether, no remote detonation); the charged pair (tap / trap) and a halo2.dll
second press were offered and declined. **THE EMPTY GUN, MEASURED (an observation, one port):** Halo 2's `first_person:ammunition`
(the Needler's REPLACEMENT) is picked by the TOTAL ammo against the magazine size, frame 0 = EMPTY (Halo 4's order reversed), and it
REPLACES its nodes' motion in every base animation -- for a 1-round gun it only marks 'fully out'. Dropped (user); the opt-in
`replacement` stays in h2_port_fp_anims for a gun whose magazine it fits. A 5-frame height ladder in one boot named the driver:
cheaper than guessing twice (boots 1 / 1b had shown only one constant frame each).

**Earlier rules, exercised here -- all HELD:** pin the FP base (0 deg); Halo 4 blends / Halo 2 cuts (6 seams: C6 `cut` at Halo 4's
OWN allow-interruption frame -- a new, exact choice of the cut point -- and `end_tail` on the ready); h4_bank with fire at gain -9
(the FIFTH port); C5's shot marker at the front (6.24 cm forward); count the seed's sound slots (the plasma pistol's 15); B6 rule 2
from the start (no freeze reported); B4 rule 4 (low clip 0); the cloned lights read by hand (Halo 4's charge light is RED); C7's
'a source's burst look may be another weapon's' (the frag again, confirmed second port -> RULE for Halo 4 human explosives); C6's
Arbiter start (Chief's wrist, l_pinky along the index) -- plus boot 2's 0.75 cm lower left wrist on a two-handed PISTOL grip.

**New observations (one port each):**
- **The Elite's RIGHT pinky is a second thumb too** (C5 found the left): on a pistol grip it pointed straight out through the left
  hand and never moved (it bends with the Chief's pinky curl). `finger_from` / `finger_turn` work on the right side unchanged
  (r_pinky -> r_ring, 60 deg about the gun's up axis). `h2_fp_hand_check eye --hand r` shows it; check the RIGHT hand of every
  Dervish pistol from the start.
- **A cloned stuck effect can outlive its projectile:** the PL bolt's stuck effect carried a light of duration 0 (it never died:
  'the red glow persists after detonation'), a 1.75 s additive glow decal ('plasma scorch marks') and a plasma wisp. Read a
  cloned effect's parts (light duration, decal lifetime, lens flares on its light -- the plasma grenade charge light's blue flare)
  before calling it 'own'.
- **Halo 2's backpack icons sit INSIDE their 62 x 30 canvas** (the magnum's ink 31 x 24): a port's icon drawn to fill it reads
  twice the size beside a stock one (boot 1). NEW opt-in h2_port_meter `backpack_ink`; the earlier ports' icons fill the canvas
  -- none reported (the Boltshot's, the Mauler's on the same magnum HUD), left as they are.
- **The FP reload's frame count moves the catalog's reload multiplier:** a `cut` that lengthens reload_empty (48 -> 60 frames)
  changes the multiplier the ratio needs (x1.293 -> x1.25 for 2.50 s); the Railgun's 'built at Halo 4's own frames' assumed no
  cut. Work reload_mult from the BUILT animation's length.
- **Halo 4's stuck charge beeps** (its idle loop, ~0.65 s apart); with a 0.5 s fuse one beep fits: the attach + the loop's beep
  take mixed and cut (`split`) at 0.55 s.

**New to the kit (opt-in, proven by narrowed proofs):** h2_port_fp_anims map option `replacement` (865f722c; h2_fp_anims_proof
294 / 294 byte-identical on nine ports); h2_port_meter `backpack_ink` (bde38d3b; proof sd1: only tool's bitmap header noise, kit
restored 0); read-only h2_sd_ttk_4a.py and h2_fp_hand_overlap.py (promoted at the close-out re-check: hand INSIDE hand and a
digit's turn against the gun AND the other hand -- the Arbiter's two fixes; reproduces the scratch measures); port_volume 'Sticky Detonator' 0.22 (the next port 0.23); port_backup's H2 list carries C8's.

**Closed:** checks on the built The Arbiter (refs 0 problems; sounds all OWN; headroom 3.22 dB; glyph U+E151 captured; resident),
check 10 (the Brute Shot launch: on-axis flash / fiery smoke / smoke, no casings; 'muzzle flash is good'), the world model ('good
on the floor'), 4b decided row by row (30 decisions after the close-out re-check: the Halo 4-only fields, the magnum's physics
scales, the zeroed attached slot and impact), 5b reports/h2_sticky_detonator_5b.txt (hand-corrected), the fire rule (does
not bind: one charge a magazine, 30-tick recovery), catalog 11 rows, AI entry (the Brute Shot's), port_backup
F:\HaloPortBackups\2026-12-24_sticky-detonator-h2-final, enhancer hand-off in the shared notes.

## C9: what the Incineration Cannon taught (2026-12-24 / 12-29, Step 17 alone, the Halo 4 route's first cluster weapon, DONE) -- the LAST Halo 2 port

Halo 4's Incineration Cannon is a complete Halo 2 port: `ports_h2/incineration_cannon.py`. Tested in game, CLASSIC, 4 boots:
Outskirts (Original, boots 1-2: the cluster, FP position, muzzle flash, the glow, the reload effect; Marine trade, Marines fire it),
The Arbiter (Balanced, boot 3: Armed Elite / Grunt / Sentinel at share 1; boot 3b: the Arbiter's hands, shieldless Jackals, Brutes,
Drones, Flood at share 1, the Elite trade). Every item confirmed by the user. Residency: palette entry in all 13. PORTING "Halo 2:
the Incineration Cannon, wave C9" is the recipe; the shared notes' `c9_incineration_cannon_progress.md` the log and the enhancer
hand-off. **With it every planned Halo 2 port is in the kit (23 with S1 and the SAW rework); the 13-level rebuild has NOT run: it
waits for the user's go.**

**Step 4a (user):** the ROCKET ratio per PART: shell impact 150 + burst 33..200 (0.833 -> 1.6) = 350 a direct hit = Halo 2's own
rocket; a bomblet 150 on touch + 25..100 (0.678 -> 1.0); magazine 1, ammo 4 / 8, reload 3.88 s, autoaim range 45. For a cluster
weapon show shell impact, burst and ONE bomblet as separate rows, then 0 / 1 / 3 / 5 bomblets hitting (`h2_ic_ttk_4a.py`).

**THE CLUSTER (user: B of the options, bouncing bomblets).** Halo 2 CAN release projectiles from a burst: Bungie's own
`effects\design\mortar_emitter.effect` throws one as an effect PART (class proj). The clone sits in the shell's `impact effect`
slot, 0.2 s after the burst. What the boots settled about B4 rule 1 (an effect-spawned projectile runs no fuse): a bomblet needs none --
it bursts on a unit at once, when it slows below `minimum velocity`, or at `maximum range` (7 wu). Seen: they come out on the ground
AND on a direct hit, 'move and explode quickly'. NOT measured, the user's own words: the count ('might be 5') and the kill credit
('I think' they credit the player); nor whether the written 0.6 - 1.0 s timer runs. The part's velocity is wu per SECOND (tool.exe's
help text; Halo 1's is per tick). `minimum velocity` 0.5, not Halo 4's 3: a steep throw drops under 3 at the top of its arc.

**Earlier rules, exercised here -- all HELD:** pin the FP base; the C6 seams; `overlay_resolve` (C7); h4_bank with fire at gain -9
(the SIXTH port); C5's shot marker at the muzzle face (3.9 cm forward); B4 rule 4 (low clip 0); B6 rule 2 on the shell AND the
bomblet (no freeze reported); the scope measured with h4_scope_bands.py against the user's Halo 4 screenshot BEFORE its first boot:
right the first time (Halo 1 lost 4 boots to eyeballed fits); the ROCKET ratio per part (C7).

**New observations (one port each):**
- **The magazine's `reloading effect` slot draws FIRST-PERSON particles** at the FP marker (stock uses it for sound and third-person
  particles only), and Halo 2's `implode` emission shape is Halo 4's 'energy suck': boot 2, 'the reload effect looks great!'.
- **A one-tick flash shows only the sprite's BIRTH size:** fire_burst_center is born at 0.02 of its size and grows to 0.06, so a
  one-tick flash is 3 - 4 cm ('muzzle flash seems too small'). Core x2, plus systems that live longer (the Rocket Launcher's own fire
  puff 0.2 - 0.35 s, a soft flare of 3 ticks). C2 - C8's one-tick flashes are small for the same reason; none was reported.
- **A glow that fades over the reload** = `illumination recovery time` at the reload's length (3.0 s) on both barrels, the glow
  shader going from the flash colour to its rest colour. The same function on the muzzle LIGHT was not seen while reloading.
- **Measure the hands by SURFACE, not by vertices.** h2_fp_hand_check counts hand VERTICES inside the gun; the Elite's hands have few,
  so whole faces cut through the gun while the count stayed BELOW the Chief's, and the user saw it on boot 3. NEW h2_fp_hand_fit.py
  `depth` (the share of the hand's surface inside the gun; the approved grips at idle: Dervish left 0 - 2.1 %, right 8.4 - 16.6 %)
  and `fit` (wrist shift + finger turns by a distance field). Here left 7.4 -> 0.8 %, right 19.1 -> 2.9 %. Run `depth` on BOTH hands
  of the Arbiter before the first boot that shows them.
- **port_field_audit.py exports to ONE fixed temp file per kit: never run two at once.** Parallel runs fail or, worse, read EACH
  OTHER'S tag (295 rows of a projectile in the impact's audit).
- **The glyph capture is easy to miss:** U+E152 worked in every boot on this machine and was in no commit until the re-check
  (`port_glyphs.py --capture`; validate_halo_json's GLYPHS section flags it). Do it the day the glyph is made.
- **A failed step ends the run before the wiring:** a string id fill that finds no record aborted h2_port_weapon with the new effect
  slot still empty. After any FAILED line re-run until the log ends in the 'what the port now owns' list.
- **Tool gaps, worked round by hand:** h2_role_compare models the impact alone and reads the RAW autoaim (60, the Balanced row is 45);
  rof_balance_check has no Halo 2 chain for C7 - C9.

**New to the kit:** h2_effect_build.py + the opt-in h2_port_weapon `effect_builds` (particle systems of stock effects appended to a
clone, with their own rate / life / size / tint / shape); h2_fp_hand_fit.py (read-only); h2_ic_ttk_4a.py (read-only); port_volume
'Incineration Cannon' 0.23; port_backup's H2 list carries C9's.

**Closed (the CLOSE-OUT RE-CHECK of Step 17 done 2026-12-29):** (a) the config has every section of railgun.py / sticky_detonator.py
(the Railgun's `field_audit_blast` alone does not apply), h2_port_weapon and h2_port_numbers re-run: every row 'already', 0 FAILED;
(b) 4b re-run for shell, impact and bomblet, lists 2 to 5 read row by row: 46 decisions, six of them for rows nothing had named (the
object flags, the fields Halo 2 does not have, the timers); (c) every script a record names is committed. On the built The Arbiter:
refs 0 problems, sounds all OWN, headroom 3.23 dB; glyph U+E152 captured, validate_halo_json GLYPHS 0 problems; 5b
reports/h2_incineration_cannon_5b.txt (hand-corrected); fire rule k 1; catalog 20 rows + reload x1.293 (90 frames as built); AI entry
(Halo 4's m020 over the Rocket Launcher's); port_backup F:\HaloPortBackups\2026-12-29_incineration-cannon-h2-final; both test
levels restored. Left for its own session (the user's wish): the Forerunner weapons' scope masks, all of them (done, next section).

**Second re-check (user, 2026-12-29: 'Check one more time if every "ported" step is done, especially 4b. Check if any tools used and
needed are left uncommitted'):** both writing steps re-run after the scope work: 0 FAILED, none of 5,949 watched kit files changed. 4b
serially again, all FOUR damage tags: the bomblet's touch impact had no audit of its own (now `field_audit_bomblet_impact`; equal to the
shell's in all 253 fields, as Halo 4 shares one tag). Two recorded REASONS were wrong or empty and are corrected, no value changed: Halo 2
does have a `liquid` material (its hand grenades pass through water; its rocket, fuel rod and Brute Shot grenade have no such row, and
neither has this port: over water a bomblet should bounce, not seen in game); the unnamed damage flag, bit 28, is Halo 4's 'causes
incineration dissolve'. **For a port cloned from the fuel rod or the Brute Shot: read Halo 4's / Reach's `liquid` row and decide it**
(the Grenade Launcher's two grenades have none either and its config does not say so). Left uncommitted until now: two measuring scripts
the records lean on, saved and tested against the recorded numbers (h2_fp_glow_view.py, h4_effect_emitters.py), and one cached offset.
**The backup had a hole:** port_backup knew five fixed HUD names a port, so 22 HUD tags in use by eight finished ports (scope masks and
blanks, the Binary Rifle's zoomed reticle, the Needle Rifle's glyphs) were in NO Halo 2 backup. It now takes every file under ui\hud that
carries a port's name; first full one: F:\HaloPortBackups\2026-12-29_h2-all-ports. **And one worse:** extra files were saved under
their bare name, so the ten characters' pristine animation graphs (E:\HaloBackups\h2_graph_teach) overwrote the kit's CURRENT ones (the
ports' third-person weapon sets) in every Halo 2 backup from 2026-10-30 on: never restore `source\*.model_animation_graph` from one of
those. Fixed (the second file goes under its own full path; port_backup now stops when two files want one place).

## The Forerunner scopes redone: what they taught (2026-12-29; LightRifle, Binary Rifle, Incineration Cannon)

User 2026-12-25: 'they all look bad right now'; 2026-12-29: 'Outside of the scope lens, everything is clearly visible.' State: all
three seen in game on Outskirts. Cannon: 'That looks awesome', then 'Show me the corrected colours'; Binary Rifle: 'should be a bit lighter
outside the lens'; then 'they are all approved by me, if you find no issues'. The cross-check below did find three; the fixed set
(LightRifle + Cannon on Outskirts): 'These both look good. No need to check the Binary Rifle' -> ALL THREE APPROVED 2026-12-29. They reach
the levels with the 13-level rebuild (the user's go). TESTS: 'Placing them at the enhancer marker is the way to go and is not restricted
by how many' -- not the starting profile, which holds two.

**Why they looked bad:** (1) a polyart index buffer is a triangle STRIP; read as a list, about two thirds of the triangles were missing
(h4_polyart, fixed; Halo 1's pictures still have the defect); (2) one flat orange for 20 - 24 layers that each have their own tint and
opacity; (3) Halo 4's black vignette left out.

**How Halo 4 adds a scope screen up, MEASURED on three zoom screenshots:** screen = (world + sum of tint x opacity x coverage) x
(1 - vignette), all of it in screen (gamma) space. Overlapping triangles of one mesh are summed (the holo panels are double sheets: twice
the listed opacity); the vignette lies over everything, wherever the screen lists it. The first reading (linear light, strongest
triangle, vignette in list order) made the lens brown and the frame yellow (the Cannon's first boot).
How much Halo 4 darkens: Cannon 0.8 - 0.94 outside the ring; LightRifle mean 0.17, Binary Rifle 0.13 of the whole screen, but 0.68 in its
bottom corners. **Halo 4's own darkness is too much in Halo 2's darker rooms:** `--vignette` scales it, Binary Rifle 0.6, Cannon 0.78 (= what
the approved picture covered), LightRifle 1.

**Measured in game against the kit's pictures (three shots, the overlay fitted to each):** match 0.974 - 0.978, within 0.7 % of its size, both
halves meet at the crosshair (inner edges 0 - 0.4 px apart), nothing clipped. Colours come out about 19 of 255 above the written ones
everywhere: NOT the shader -- the user's Halo 4 screenshots have the same lifted black (18 - 21), so it cancels out; nothing to correct.

**CROSS-CHECK the Halo 2 shot against the HALO 4 shot, not only against the own picture** (the user asked for it; fitting the shot to the
kit's picture had found nothing wrong). LightRifle: nine parts of the frame each 0 px off, but three faults:
- **the crosshair's side brackets were missing.** They have opacity 0 at rest and the CUI's `sniper_zoom_in` animation shows them; C4 had
  read that as 'not drawn'. Read a CUI screen's zoom animation too, not only its resting state. Now `scope` images `layout`
  (h2_port_scope.layout_image) on the BR HUD's `scope_mask` widget: drawn BEFORE the red wash, so they take the crosshair's tint;
- **pink instead of orange** (bright lines 97 blue, Halo 4 54): one texel cannot add, it is fitted over a range of worlds, and that range was
  brighter than Halo 2's rooms (measured 0.09 - 0.13 behind the scope; now 0.05 - 0.3);
- **faint bands across the lens:** the opacity search had 48 steps, 5 of 255 each; now the 1/255 grid.
Left as they are: the Cannon crosshair's two middle dashes and dim outer arcs, and the tiny range numbers in the lens.

**The recipe:** `h4_polyart_scope.py <out> <screen> --cui --xform 1.039,1.0,0,-117.5` (the three scopes share ONE camera: x 1.039,
y 1.000 - 1.004, 117.5 - 118.1 px up; a new one is still fitted to a screenshot) prints the three colours for h2_port_scope's `gradient`
and for a clone of ui\hud\shaders\widget_gradient_flash (three colours + an opacity a texel). Its six function edits: each colour
twice, the flash copy one step off, because an edit is only proved when its bytes are unique.

**BLUR OUTSIDE THE LENS CANNOT BE DONE WITH HUD TAGS.** A HUD definition's `screen effect widgets` are only PRELOADED by MCC's
halo2.dll (+82A1D0 -> +82E4C0 loads the mask texture); the drawing routine (+828F70 / +828C80) walks the bitmap and the text widgets, and
no other code reads the block. The Cannon's boot agrees: detail outside the lens as fine as inside. The tool for it (h2_scope_blur.py,
commit 826bd611) is removed again. Not tried: a bitmap widget with an own shader pass that samples the frame; a halo2.dll patch.
CLOSED by the user (2026-12-29): the scopes are fine as they look, no further investigation.

**Traps:** the kit compiles tags\rasterizer\pixel_shaders_dx9\<pass>_0.psh, not the program text in the shader_pass tag;
h2_port_weapon.py has no dry run, it writes when called; h2_tagfield.export resolves a `...\tags\...` path INSIDE the kit, so a backup
copy is never what it reads: compare a backup byte by byte.
