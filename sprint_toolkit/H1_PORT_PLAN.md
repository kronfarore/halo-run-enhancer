# Halo 1: every missing weapon (plan, 2026-10-06)

The user's master list (`tool\Halo Weapons Spreadsheet (CE - Infinite).ods`, Sheet2) marks
25 weapons missing from Halo 1. The aim is to attempt all of them, Halo 1 first. Rules:

- **One weapon per session**, handed over with the prompt at the end of this file.
- **Sequential at the start.** The next weapon starts only when the previous one is DONE
  (definition below). Parallel sessions come later, once phase 0's reservations and
  per-weapon configs make them safe.
- A finding from one port is an OBSERVATION until a second port confirms it
  (memory port-findings-are-observations). Each session writes what it found into PORTING.md.

Done so far: SAW (from Halo 4), Energy Sword, Fuel Rod and Sentinel Beam (restored, the
last a full Halo 3 port). Their recipes are in PORTING.md. Phase 0 (setup) is DONE
(2026-10-07). The SMG pilot (A1) is DONE and tested (2026-10-07; its ten-map rebuild waits
for the user's go): read "Pilot A1: what wave A inherits" below before A2. A2 (Battle
Rifle) and A3 (Covenant Carbine, 2026-10-08) are DONE and tested too -- the ten-map
rebuild is BATCHED for all three (user's go). A4 (Beam Rifle, 2026-10-08) is DONE and tested
too (batched with them); read "A4: what the Beam Rifle taught" before A5. A5 (Spike Rifle,
2026-10-08) is DONE and tested too (batched); read "A5: what the Spike Rifle taught" before A6.
A6 (Mauler, 2026-10-09) is DONE and tested too (batched); read "A6: what the Mauler taught"
before A7. A7 (Brute Shot, 2026-10-09) is DONE and tested too (batched); read "A7: what the
Brute Shot taught" before A8. A8 (Spartan Laser, 2026-10-10) is DONE and tested too (batched);
read "A8: what the Spartan Laser taught" before A9. Wave A was rebuilt and shipped 2026-10-10.
B1 (DMR, the Reach pilot, 2026-10-10) is DONE and tested (4 boots: dry, fixes, balanced, Armed);
its ten-map rebuild is BATCHED for wave B (user's go); read "B1: what the DMR taught" -- the
Reach recipe -- before B2. B2 (Needle Rifle, 2026-10-11) is DONE and tested (9 boots: dry x5,
balanced x3, Armed; batched for wave B); read "B2: what the Needle Rifle taught" before B3 (the
Plasma Repeater). B3 (Plasma Repeater, 2026-10-12) is DONE and tested (batched); read "B3: what the
Plasma Repeater taught" before B4. B4 (Grenade Launcher, 2026-10-12) is DONE and tested (19 boots +
Armed x2; batched for wave B); read "B4: what the Grenade Launcher taught" before B5 (the Concussion
Rifle; its prompt is at the end of this file). B5 (Concussion Rifle, 2026-10-13, parallel with B7) is
DONE and tested (12 boots + Armed; batched for wave B); read "B5: what the Concussion Rifle taught"
before B6 (the Plasma Launcher). C1 (Storm Rifle, the Halo 4 pilot, 2026-10-14, parallel with B6) is
DONE and tested (dry boots, balanced, Armed on b30; its ten-map rebuild BATCHED, user's go); read "C1:
what the Storm Rifle taught" -- the Halo 4 recipe -- before C2 (the Suppressor).
**ALL 25 DONE (C7 / C9 the last, 2026-10-17); wave C checked and all ten maps rebuilt + shipped
2026-10-18 -- see "WAVE C CHECKED" below.**

## Phase 0: DONE (2026-10-07)

What phase 0 set up, and how a weapon session uses it. Do not re-plan it; use it.

### 0.1 Capacity: all 25 fit in every map (the user decides any policy)

Measured on the ten built maps (2026-10-06 builds; HCEEK, live and E:\HaloBaselines copies
identical) against MCC classic's REAL limits (sources: HCEEK `tool.exe` disassembly,
c20.reclaimers.net, Invader's scenario definition; full report in this session's notes):

| limit | value | where we are (10 maps) |
|---|---|---|
| tag space (tag data + largest BSP) | **64 MiB** (tool: "tags are %.2fM too large"; every BSP ends at 0x54000000) -- not CE's 23 MiB | 17.9-19.2 MiB |
| vertex buffers (models + largest BSP's vertices) | **64 MiB** (tool: "vbuf are %.2fM too large"; the game side assumed the same) | 18.5-23.7 MiB, **a10 highest** |
| tag count | 65,535 | 3,963-4,836 |
| file size | 2 GiB (c20); tool has no 384 MiB check | 220.6-298.4 MiB |
| weapons palette / weapon placements / object names | 256 / **128** / 640 (Invader; tool enforcement assumed) | 41-42 after 25 / **d40 90 now, 115 after 25** / b40 460 |

Per-weapon cost, measured from each port's tag closure in the built maps (what the stock
2026-08-19 kit build did not already have):

| port | tags | tag data | model verts | bitmaps | sounds | map file |
|---|---|---|---|---|---|---|
| Sentinel Beam | 31 | 97 KB | 0.50 MB | 0.35 MB | 0.26 MB | +1.2 MB |
| SAW | 24 | 158 KB (322 KB if it shared nothing) | 1.35 MB | 3.33 MB | 0.48 MB | +5.3 MB |
| Fuel Rod | 48 | 136 KB | 0.25 MB | 1.55 MB | 0.49 MB | +2.4 MB |
| Energy Sword | 30 | 112 KB | 0.01 MB | 0.01 MB | 1.1 MB | +1.2 MB |

**Result:** even at the worst case (25 SAW-sized ports, sharing nothing) every map fits:
the binding limit is the 64 MiB VERTEX BUFFER on **a10** (23.7 -> ~55.9 MiB, 8 MiB left;
~31 SAW-sized models in total). Tag space has room for ~145 worst-case ports. The second
tightest is **d40's weapon placement block** (115 of 128 after 25: the resident-only
placement costs one each). Note: `E:\HaloBackups\ek-build-h1\previous` ALREADY carries the
Sentinel Beam (its difference to today is the all-enemies Marine chain), so it cannot
measure a port's growth; the measurement above walks each port's closure instead.

**DECIDED (user, 2026-10-07): every port stays resident in ALL TEN maps** (palette entry +
resident-only placement in every scenario, `palette_levels` = all ten). Not "resident only
where offerable": the enhancer can then give any port anywhere (starting weapons, offers,
Armed cards, a run carrying it level to level). Revisit only if a map over 384 MiB fails to
load or a10's vertex buffer gets tight -- switching is just a config's `palette_levels`.

Answered since:

- **384 MiB file size: SETTLED, NO CAP (user's boot, 2026-10-10).** `h1_size_test_map.py`
  grew a10 to 458.8 MiB the ports' way (tool built five 2048x2048 32-bit pad bitmaps in
  through a resident-only weapon's HUD), ALL its tag data past 384 MiB (from 442.9 MiB):
  it loads and plays in MCC. Custom Edition's 384 MiB cap does not apply; the binding limits
  are tool's 64 MiB tag space and 64 MiB vertex buffers.
- **A THIRD LIMIT: THE 32 MiB MODEL BUFFER (found by C2, 2026-10-14) -- THE BINDING ONE.**
  `tool build-cache-file` dies (EXCEPTION_ACCESS_VIOLATION right after "streaming model vertex
  and index buffers...", no message, tool's own vbuf line looks fine) once the map's MODEL
  vertices x 68 + strip indices x 2 pass 32 MiB (33,554,432; models only, not the BSP;
  bisected on a30). With every port resident a10 / a30 / b30 / b40 / d40 failed. **RULE for
  new ports: `pickable['fp_model']` = `world_model` when the source is ONE render model**
  (the world and fp gbxmodels are the same geometry, only the permutation name differs, so
  the map stored it twice; the model step still writes fp\fp.gbxmodel for fp_render /
  h1_fp_muzzle / h1_fp_hand_clip). Done 2026-10-14 for the Suppressor (C2) and the eight
  Reach / Halo 4 ports (DMR 0.98 MB, Needle 0.39, Repeater 0.50, GL 0.71, Concussion 0.85,
  Plasma Launcher 0.54, Focus 1.21, Storm 0.66 = 6.3 MB a map): pickable proofs clean
  (weapon tag diff = first person model only), the user's boot (Focus Rifle on c10: FP + on
  the ground render as before). Ten `--no-ship` builds then (in-progress Suppressor carried,
  Boltshot not yet in the palettes): ALL TEN BUILD; model buffer 22.9 (c20) - 27.1 MiB
  (a10, b30), least margin a10 4.9 MiB / a30 5.0 / b30 4.9 -- a SAW-sized port costs ~1.4.
  Check this cap before every ten-map rebuild (scratch sum of the gbxmodels a built map names).
  **DECIMATION (user, 2026-10-14): `h1_decimate.py`** -- `model['decimate'] = {'keep': %}` in a
  config; the model step runs Blender's collapse decimation on the JMS before `tool model`, the
  surface the player sees in FIRST PERSON (views sampled from the port's FP animations, stored in
  the config by `set`) collapsed last, materials <= 64 triangles + `lock` whole, bone weights and
  source normals kept. `show <key>` / `preview <key> --keep N --render` (FP + side, full vs kept)
  / `set <key> --keep N`. Applied: DMR, Repeater, GL, Concussion, Focus, Storm 40 %, Plasma
  Launcher 50, Needle 60 (Needle 40 broke its stock ring, Launcher 40 lumpy on the hidden side):
  the eight 5.57 -> 2.68 MiB. Proof dc1 (tool, no port opted in) 0 changed; wave check
  `--reproduce` dcR: 13 changed = 7 FP antr + 6 tool-sounds (the known noise), no gbxmodel
  (decimation deterministic). TEN MAPS REBUILT + SHIPPED (all ten, live + baselines first copied
  to E:\HaloBackups\h1_decimate_rebuild_2026-10-14): residency 21 done ports x 10 ok; refs 0
  problems; sound refs 0 BORROW; bank: the 21 done ports' 680 samples present (only the in-progress
  Boltshot / Suppressor manifests not installed). Model buffer 19.2 (c20) - 23.45 MiB (a10, b30):
  8.5 MiB left. User's boot: DMR at 40 % on c10, FP + both sides on the ground look right.
  RULE for new Reach / Halo 4 ports: `h1_decimate.py preview --render` at 40 first, `set` the
  lowest % whose side view stays intact (FP is protected).
- If margin is ever wanted: leaner models (fewer LODs: vertex buffer
  is the tight one); shared sounds/bitmaps; recycle unused d40 palette/placement entries.
- Cheap improvement: `h1_rebuild_all.py` could record tool's own "total tag size / vbuf
  size (free)" lines per build -- exact numbers instead of estimates.

### 0.2 Per-weapon configs: `sprint_toolkit/ports_h1/<key>.py`

One file per weapon, a dict `PORT` (docs in `ports_h1/__init__.py`). The five pipeline
scripts read their SECTION of every config; a session edits only its weapon's file:

| section | read by |
|---|---|
| `model` | h1_h3_weapon_model.py (H3 geometry, bitmaps, shaders) |
| `retarget` | h1_fp_retarget.py (H3 FP animations onto the H1 arms) |
| `pickable` | h1_pickable_weapons.py (the weapon tag and everything it edits) |
| `sounds` | h1_port_sounds.py (H3 audio -> tags + bank manifest) |
| `catalog` | make_port_catalog_h1_ports.py |
| `firing_profile` | ai_firing_profile.py --port <key> (step 11) |
| `test` | h1_port_test_map.py (the dry test map) |
| `backup` | port_backup.py --game h1 (extras; the rest is derived) |

Plus `order`, `name` (halo.json's), `source`, `status`, `reservations`, `yardstick`
(`pick` / `reason` filled at step 4a, `candidates` from 0.4). `sentinel_beam.py` is the
complete example of a full Halo 3 port. The 25 weapons have STUBS (reservations, yardstick
candidates, the step-11 source); `python -c "import ports_h1; print(ports_h1.check_reservations())"`
must print `[]`.

Proof (2026-10-07): the old scripts' `--write` (model, retarget x3, pickable, sounds x3,
catalog) were run, then the config-driven ones; a SHA-1 snapshot of every file they write
(4,147 files: HCEEK tags weapons/sound/ui/characters/levels, data weapons/sound,
port_sounds\halo1, the catalog, ai_firing_profiles.json) is identical between the two
runs except the two Sentinel Beam bitmaps -- and those differ run-to-run with the OLD
scripts too: `tool bitmaps` writes a garbage `base_address` pointer (and the header
checksum); the pixel data is identical. `ai_firing_profile.py --port saw|sentinel_beam`
reproduces ai_firing_profiles.json byte for byte. The kit was then put back to its exact
pre-session state (0 of 4,147 files differ).
OBSERVATION (Sentinel Beam, not isolated): regenerating `weapons\sentinel beam\fp\fp.gbxmodel`
with `tool model` gives LOD node counts 6 where every backup and the shipped build have 0;
the tested 0-version was restored. The next session that rebuilds the beam's FP model
should check the FP model in game (moving parts) or keep the backup.

Reservation-aware writers: `h1_pickable_weapons.message_index` writes the pair at the
port's reserved index (pads with empty lines, refuses a slot holding other text);
`h1_hud_sheet.put_twins(..., index=)`, `add_msg_icon.py <png> <name> <index>`,
`h1_add_reticle.py <sheet> <h3 idx> <name> <index>`; make_hud refuses an icon that is not at
its reserved index. Parallel sessions: the indices cannot collide, but two sessions writing
the SAME shared tag at the same moment still race (read-modify-write) -- run the shared-tag
writers (messages, icon/reticle sheets, cyborg labels, scenarios) one session at a time.

### 0.3 Reservations

Read from the live HCEEK tags on 2026-10-07: `hud_item_messages` had 53 entries (47/48 SAW,
49/50 sword, 51/52 Sentinel Beam; the fuel rod uses the stock 46), `hud_msg_icons` and its
`_r` twin 30 sequences (25 SAW, 27 sword, 28 fuel rod, 29 beam), `hud_reticles` / `_r` 19
(17 sword, 18 beam). Labels in use anywhere in the kit's animation and weapon tags: `''`,
ar b c-needler cannon cg f fb fixed fr ft gt gun hp ne pb pc pp pr rl sb sg sr sw unarmed and
the digsite 99* set -- none of those is reserved below. Reticle reservations are only used
if the port brings its own reticle.

| # | weapon (catalog name) | config | messages | icon | reticle | label <- taught from | sound folder | weapon folder |
|---|---|---|---|---|---|---|---|---|
| A1 | SMG | smg | 53/54 | 30 | 19 | sm <- ar | sound\weapons\smg_port | weapons\smg |
| A2 | Battle Rifle | battle_rifle | 55/56 | 31 | 20 | br <- ar | sound\weapons\battle_rifle_port | weapons\battle rifle |
| A3 | Covenant Carbine | covenant_carbine | 57/58 | 32 | 21 | cc <- ar | sound\weapons\covenant_carbine_port | weapons\covenant carbine |
| A4 | Beam Rifle | beam_rifle | 59/60 | 33 | 22 | bm <- sr | sound\weapons\beam_rifle_port | weapons\beam rifle |
| A5 | Spike Rifle (Brute Spiker) | brute_spiker | 61/62 | 34 | 23 | sk <- hp | sound\weapons\spiker_port | weapons\spiker |
| A6 | Mauler (Brute Mauler) | brute_mauler | 63/64 | 35 | 24 | ml <- hp (was sg: two-handed) | sound\weapons\mauler_port | weapons\mauler |
| A7 | Brute Shot | brute_shot | 65/66 | 36 | 25 | bs <- rl | sound\weapons\brute_shot_port | weapons\brute shot |
| A8 | Spartan Laser | spartan_laser | 67/68 | 37 | 26 | sl <- rl | sound\weapons\spartan_laser_port | weapons\spartan laser |
| A9 | Gravity Hammer | gravity_hammer | 69/70 | 38 | 27 | gh <- f | sound\weapons\gravity_hammer_port | weapons\gravity hammer |
| B1 | DMR | dmr | 71/72 | 39 | 28 | dm <- ar | sound\weapons\dmr_port | weapons\dmr |
| B2 | Needle Rifle | needle_rifle | 73/74 | 40 | 29 (+ 44/45 zoom glyphs) | nr <- pr | sound\weapons\needle_rifle_port | weapons\needle rifle |
| B3 | Plasma Repeater | plasma_repeater | 75/76 | 41 | 30 | rp <- pr | sound\weapons\plasma_repeater_port | weapons\plasma repeater |
| B4 | Grenade Launcher | grenade_launcher | 77/78 | 42 | 31 | gl <- sg | sound\weapons\grenade_launcher_port | weapons\grenade launcher |
| B5 | Concussion Rifle | concussion_rifle | 79/80 | 43 | 32 | cr <- pr | sound\weapons\concussion_rifle_port | weapons\concussion rifle |
| B6 | Plasma Launcher | plasma_launcher | 81/82 | 44 | 33 | pl <- rl | sound\weapons\plasma_launcher_port | weapons\plasma launcher |
| B7 | Focus Rifle | focus_rifle | 83/84 | 45 | 34 | fo <- sr | sound\weapons\focus_rifle_port | weapons\focus rifle |
| C1 | Storm Rifle | storm_rifle | 85/86 | 46 | 35 | st <- pr | sound\weapons\storm_rifle_port | weapons\storm rifle |
| C2 | Suppressor | suppressor | 87/88 | 47 | 36 | su <- ar | sound\weapons\suppressor_port | weapons\suppressor |
| C3 | Boltshot | boltshot | 89/90 | 48 | 37 | bo <- pp | sound\weapons\boltshot_port | weapons\boltshot |
| C4 | LightRifle | lightrifle | 91/92 | 49 | 38 | lr <- ar | sound\weapons\light_rifle_port | weapons\light rifle |
| C5 | Scattershot | scattershot | 93/94 | 50 | 39 | ss <- sg | sound\weapons\scattershot_port | weapons\scattershot |
| C6 | Binary Rifle | binary_rifle | 95/96 | 51 | 40 | bi <- sr | sound\weapons\binary_rifle_port | weapons\binary rifle |
| C7 | Railgun | railgun | 97/98 | 52 | 41 | rg <- rl | sound\weapons\railgun_port | weapons\railgun |
| C8 | Sticky Detonator | sticky_detonator | 99/100 | 53 | 42 | sd <- hp | sound\weapons\sticky_detonator_port | weapons\sticky detonator |
| C9 | Incineration Cannon | incineration_cannon | 101/102 | 54 | 43 | ic <- pc | sound\weapons\incineration_cannon_port | weapons\incineration cannon |

The "taught from" label is a PROPOSAL for the third-person pose class (H1 has rifle /
pistol / missile / plasmacannon / flamethrower); a session may change it (its config).
The catalog name is exactly halo.json's (`Spike Rifle`, `Mauler`, `LightRifle`).

### 0.4 Yardstick candidates (PROPOSALS -- the user picks at step 4a)

Each candidate exists in BOTH the source game's kit and HCEEK (checked by listing the
kits; each port's .weapon + projectile exported and classified). Halo 4 has NO Plasma
Rifle and NO Flamethrower (but has an AI-only `pistol\storm_sentinel_beam` on its
Sentinels); Reach has NO Flamethrower and NO Sentinel Beam; Halo 3 has all of Halo 1's.
The restored Energy Sword and Fuel Rod keep Bungie's own Halo 1 numbers (only their
BALANCED rows were derived), so they are clean yardsticks; the Sentinel Beam's Halo 1
numbers are themselves derived -- a ratio against it chains two derivations.
No port has a true DIRECT yardstick (Brutes, Knights, Skirmishers, Crawlers are not in
Halo 1; the Elite / Marine links point back at the provisional).

| # | weapon | source tag (kit-relative) | provisional | alternatives | direct | step-5b peers | why |
|---|---|---|---|---|---|---|---|
| A1 | SMG | H3 rifle\smg\smg | Assault Rifle | Pistol; Plasma Rifle | none | AR, Plasma Rifle, Needler | magazine full-auto bullet, projectile like H3's AR (lacks dual wield) |
| A2 | Battle Rifle | H3 rifle\battle_rifle\battle_rifle | Pistol | Assault Rifle; Sniper Rifle | none | Pistol, AR, Sniper | magazine, 2x scope, instant bullet = the magnum's role (lacks 3-round burst) |
| A3 | Covenant Carbine | H3 rifle\covenant_carbine\covenant_carbine | Pistol | Needler; Sniper Rifle | none | Pistol, Sniper, Needler | semi-auto 18, 2x zoom, instant slug: the Covenant precision rifle |
| A4 | Beam Rifle | H3 rifle\beam_rifle\beam_rifle | Sniper Rifle | Plasma Pistol (heat + battery); Sentinel Beam | none | Sniper | instant beam, two zooms, heat-limited + battery |
| A5 | Brute Spiker | H3 rifle\spike_rifle\spike_rifle | Needler | Assault Rifle | none | AR, Needler, Plasma Rifle | magazine 40 auto, slow arcing projectile = the needler's family (lacks dual wield, blades) |
| A6 | Brute Mauler | H3 pistol\excavator\excavator | Shotgun | Pistol | none | Shotgun, Energy Sword, Flamethrower | 5 rounds, instant pellets, 8 wu: a one-hand shotgun |
| A7 | Brute Shot | H3 support_low\brute_shot\brute_shot | Rocket Launcher | Fuel Rod; Frag Grenade | none | RL, Fuel Rod | magazine 6, explosive grenade (lacks the bounce arc, blade melee) |
| A8 | Spartan Laser | H3 support_high\spartan_laser\spartan_laser | Sniper Rifle | Rocket Launcher; Sentinel Beam | none | RL, Sniper, Fuel Rod | instant beam, one huge shot, battery (lacks charge-up: fuel rod precedent) |
| A9 | Gravity Hammer | H3 melee\gravity_hammer\gravity_hammer | Energy Sword | any H1 melee | none | Energy Sword, Shotgun | melee with energy per swing (lacks the area knockback) |
| B1 | DMR | Reach rifle\dmr\dmr | Pistol | Sniper Rifle | none | Pistol, Sniper | semi-auto 15, 3x zoom, near-instant = the magnum's role |
| B2 | Needle Rifle | Reach rifle\needle_rifle\needle_rifle | Needler | Pistol; Sniper Rifle | none | Pistol, Needler, Sniper | semi-auto needles, 2x zoom, supercombine like the needler |
| B3 | Plasma Repeater | Reach rifle\plasma_repeater\plasma_repeater | Plasma Rifle | Plasma Pistol | (Elite = the provisional) | Plasma Rifle, AR, Needler | heat automatic plasma, rate falls with heat (lacks manual vent) |
| B4 | Grenade Launcher | Reach rifle\grenade_launcher\grenade_launcher | Rocket Launcher | Frag Grenade; Fuel Rod | none | RL, Fuel Rod | 1-round bouncing grenade (lacks hold-to-detonate, EMP) |
| B5 | Concussion Rifle | Reach rifle\concussion_rifle\concussion_rifle | Fuel Rod | Rocket Launcher; Plasma Grenade | none | Fuel Rod, RL, Plasma Rifle | magazine 6 explosive plasma; Reach's fuel rod is a magazine weapon too |
| B6 | Plasma Launcher | Reach support_high\plasma_launcher\plasma_launcher | Fuel Rod | Plasma Grenade; Rocket Launcher | none | RL, Fuel Rod | charge-to-fire explosive plasma, heat + battery (lacks multi-bolt, lock-on, stick) |
| B7 | Focus Rifle | Reach rifle\focus_rifle\focus_rifle | Plasma Rifle | Sniper Rifle; Plasma Pistol | none | Sniper, Sentinel Beam | continuous beam on heat + battery; Reach has no Sentinel Beam |
| C1 | Storm Rifle | H4 rifle\storm_assault_carbine\... | Plasma Pistol | Assault Rifle; Needler | none | Plasma Rifle, AR, Needler | heat automatic plasma; H4 has no Plasma Rifle |
| C2 | Suppressor | H4 rifle\storm_forerunner_smg\... | Assault Rifle | Needler; Sentinel Beam (H4 AI-only) | none | AR, Plasma Rifle, Needler | magazine 48 auto, decelerating hardlight bolt |
| C3 | Boltshot | H4 pistol\storm_stasis_pistol\... | Pistol (bolt) + Shotgun (charged) | Plasma Pistol | none | Pistol, Plasma Pistol, Shotgun | two modes = a ratio per mode (charged blast approximated) |
| C4 | LightRifle | H4 rifle\storm_forerunner_rifle\... | Pistol | Sniper Rifle; Assault Rifle | none | Pistol, Sniper | magazine 36, 3x zoom precision (lacks the scoped/unscoped mode switch) |
| C5 | Scattershot | H4 rifle\storm_spread_gun\... | Shotgun | Energy Sword | none | Shotgun, Energy Sword, Flamethrower | 6 pellets, close range (lacks ricochet) |
| C6 | Binary Rifle | H4 rifle\storm_forerunner_sniper_rifle\... | Sniper Rifle | Rocket Launcher | none | Sniper | magazine 2, two zooms, one-hit kill |
| C7 | Railgun | H4 rifle\storm_rail_gun\... | Rocket Launcher | Fuel Rod (charge); Sniper Rifle | none | RL, Sniper, Fuel Rod | 1 round, 0.75 s charge, impact + explosion |
| C8 | Sticky Detonator | H4 pistol\storm_sticky_detonator\... | Rocket Launcher | Plasma Grenade; Fuel Rod | none | RL, Fuel Rod | arcing sticky explosive (remote detonation approximated) |
| C9 | Incineration Cannon | H4 support_high\storm_forerunner_incineration_launcher\... | Rocket Launcher | Fuel Rod | none | RL, Fuel Rod | rocket-launcher type, 1 round, explosive, 1.8x zoom (cluster approximated) |

Source-kit yardstick paths: H3EK / HREK `objects\weapons\pistol\magnum\magnum`,
`rifle\assault_rifle`, `rifle\shotgun`, `rifle\sniper_rifle`,
`support_high\rocket_launcher`, `pistol\plasma_pistol`, `rifle\plasma_rifle`,
`pistol\needler`, `support_high\flak_cannon` (fuel rod), H3 `melee\energy_blade` / Reach
`melee\energy_sword`, H3 `turret\flamethrower`, H3 `support_low\sentinel_gun`; H4EK the
`storm_` versions (`pistol\storm_magnum`, `rifle\storm_assault_rifle`, ...,
`support_high\storm_fuel_rod_cannon`, `melee\energy_sword`). Grenades: `objects\weapons\grenade\
(storm_)frag_grenade` / `(storm_)plasma_grenade` .projectile.

### 0.5 Test staging: `h1_port_test_map.py`

    python h1_port_test_map.py <key> [--level a30] [--rounds L,T] [--grunt <actv>] [--elite <actv>] [--god] [--stage]
    python h1_port_test_map.py --restore <level>

Temporarily (scenario copied, ALWAYS restored): the weapon resident in that level if it is
not yet (palette + the SAW's resident-only placement), every SPAWN profile's primary =
the port (rounds: flag, config `test.rounds`, else the first magazine full), the asked-for
actor variants in the palette; single-level build -> `HCEEK\maps\port_test\<level>.map`;
the normal level rebuilt. On the copy: Grunts / Elites swapped
(`h1_enemy_test_map.swap_actors`), optional god shield. `--stage` backs the LIVE map up to
`E:\HaloBackups\h1_port_test\<level>.map` (never over a backup of its own staged copy:
`stage.json` records it) and puts the copy live. Non-spawn profiles skipped: every level's
`sprint_profile`, a10's bridge0/bridge1/weapon_insert. Verified 2026-10-07 on c40 (beam +
Sentinels): both spawn profiles name the beam in the BUILT copy, 6 Grunt entries swapped,
the kit c40 rebuilt byte-identical, the live c40 staged and restored to its exact hash.

### 0.6 Catalog + Armed (step 11)

`make_port_catalog_h1_ports.py [key ...] [--dry]` writes each config's `catalog.entry`;
for a port it derives `weap`, `fp_animations` and `requires` (`proj <own projectile>`)
from `pickable` when not given; it KEEPS every key the enhancer session added (tag_map,
card_map, skip_cards, ammo, ...) and checks balance rows / balance_desc / the donor name.
`make_port_catalog_h1_restored.py` is now a wrapper for the three restored entries.
Re-running it leaves weapon_ports_catalog.json byte-identical.

`ai_firing_profile.py --port <key> [--dry]` runs the config's `firing_profile`:
`carried` (nothing to write), `same_game` (donor_weapon + `set` fields), `source` (the
source game's ai\generic, now for Halo 3/ODST and Reach too, besides Halo 4; Halo 3's
per-weapon inner firing patterns are read when the pattern block has no entry). Every
stub's source was verified to have an ai\generic entry -- EXCEPT the Railgun and the Sticky
Detonator (none in any Halo 4 campaign map): their sessions choose a Halo 1 stand-in.

### 0.7 Backup

`port_backup.py --game h1` derives from the configs: each weapon's weapon and sound
folders (tags + data), the shared tags its `pickable` section edits in place (+
`.before_pickable`): actor variants (`drops`), effects (`death_drop`), scenarios
(`palette_levels`), plus the message list / icon + reticle sheets / cyborg animations; and
the scripts incl. `ports_h1/*.py`. Nothing the old hand lists carried was lost (checked).

## Pilot A1: what wave A inherits (SMG, 2026-10-07)

PORTING.md "Halo 1: the SMG, the wave-A pilot" is the full record; `ports_h1/smg.py` is the
complete example of a MAGAZINE port (sentinel_beam.py stays the heat/battery one). A wave-A
session copies smg.py's shape and changes the numbers.

**Step 4a's numbers:** `h3_weapon_values.py <weapon>=<fp graph> ...` (the Halo 3 side,
per value, FP frames included) + `h1_role_compare.py <set>` (the Halo 1 side, time to kill;
candidate rows). Sound targets: `h1_stock_sound_levels.py "<stock sound tail>" ...`.

**Run order** (one weapon, nothing else rewritten -- `--only`):
model -> retarget `--write` + `tool animations` -> sounds `--write` -> icon (`make_icon.py`,
`add_msg_icon.py <png> <name> <reserved>`) -> `h1_pickable_weapons.py --only <key> --write`
(always AFTER tool animations: it re-applies the FP sound cues) -> catalog -> firing profile
-> `..\port_sounds.py --write` -> `port_refs_audit.py --game "Halo 1" --map <kit test copy>`
-> `port_field_audit.py --port <key>` (list 2 = 0) -> test maps.

**Test sequence that worked (4 boots):** 1 dry default (`h1_port_test_map.py <key>
--stage`), 2 the fixes, 3 dry BALANCED (`--balanced`: the patcher's own pass on the copy,
spawning with the balanced magazine), 4 Armed (`--armed grunt,elite`: the enhancer's own
pass at 100%). `--restore <level>` after. Never `--keep-kit-map` on a staging run without
rebuilding the normal level after (the pilot did it once).

**Decided with the user, now RULES for wave A** (PORTING "Balance"):
- default = the source game's own numbers; balanced = the ratio rows;
- a degenerate near-zero bound: scale it by its sibling bound's ratio;
- DUAL-WIELD CARRY RULE: x1.5 on the carry-limit ratio of a source-dual-wieldable port;
- balanced ammo pickup: the source game's pickup : initial ratio on the balanced initial;
- a missing Halo 3 mechanic is approximated in BOTH versions (the SMG's barrel climb:
  +1.6 deg full-bloom cone, through the ratio for balanced);
- dual wield itself: deferred (not reproduced, recorded).

**Things every wave-A weapon must check (observations from the pilot):**
- dual-wieldable source = TWO resource groups in the FP graph: the (group, member) fix is
  in h3_fp_pose; compare `--list` frame counts with the graph's own;
- RATE CAP: every rate 15..30 has fired 15/s (SMG 15 and 22.5, beam 30). A port above 15/s
  must be measured; the user accepted the SMG's lower balanced dps rather than move damage;
- a port label nobody carries ('sm', 'br', 'cc' ...): `firing_profile` needs
  `donor_weapon` or it gets no Armed card (closing check 8 catches it);
- the FP rig starts from the SMG's view_offset (-0.0225, 0, -0.0225), the user's pick,
  and is tuned per weapon (the beam's offset was its own);
- the template's muzzle flash: drop off-axis sprites the source lacks, judge size in game;
- a Halo 3 reticle: `reticle_thicken` 1 from the start;
- an automatic's fire sound: `shots` from the source's fire loop + release tail;
- balanced reload/swap: `anims` + a stretched reload (`stretch`, `extra_sounds`,
  `anim_sounds`) -- the patcher does the rest.

## A2: what the Battle Rifle taught (2026-10-07) -- read before A3 (the Carbine)

PORTING.md "Halo 1: the Battle Rifle, wave A2" is the full record; `ports_h1/battle_rifle.py`
is the example of a ZOOMED, BURST, PISTOL-TEMPLATE port. Everything in "Pilot A1" still
holds; the BR added:

**Test sequence (user rules):** dry default -> fixes -> dry `--balanced` -> `--armed
grunt,elite` (which now IMPLIES `--balanced --god`). A choice between mechanisms can go
in ONE boot: `--secondary <test-only tag>` puts a variant on every spawn's secondary.
**Before close-out (user):** check EVERY step: port_field_audit lists 2 AND 3 (decide each
list-3 line), a full field diff of the port against its TEMPLATE (every difference traced
to a decision), kit_tag_diff on the last writes, `port_sound_refs --map <test copy>` with
NO 'BORROW' (the template's ammo-pickup sound, item collision sound and casing eject are
easy to miss; a borrow the user keeps goes in the config's `sound_keeps` and prints KEEP), port_refs_audit, 5b on the BUILT port (a `(port)` row in the role set).

**Zoom = Halo 3's scope, ALWAYS (user: the standard procedure).** `hud['scope'] = {'chud':
<H3 chud>, 'out': <mask tag>, 'size': 1024, 'span': ..., 'aspect': 4/3, 'alpha':
'outside'}`: the chud's zoom-only widgets baked into the screen-effect mask (h1_h3_scope),
the donor's zoom crosshairs dropped, Halo 1's outside-the-lens blur kept (every stock
zoom has it). Size: Halo 1 draws ~1.09 px a texel at 1080p, so span = 369-unit ring x
size / wanted texels -- compute it from the chud's own ring, not the BR's numbers. Never
a convolution radius of 0 (it smears). Check every new chud: widgets not drawn black
(custom colour A != 0) cannot be a mask (the tool warns) -- a Covenant scope may be
coloured: then it needs crosshair overlays instead (not built yet). OBSERVATIONS from one
weapon at one resolution.

**Template choice drives hidden layouts.** The pistol template's ONE object function fed
both the muzzle-flash light and (once repointed) the on-gun counter -- constant glow.
Inspect the template's object functions / attachments / A-D exports whenever a port
changes an export (`obje_functions`, `attachment_scales` copy the AR's layout).

**Burst (Halo 1 has none):** charge 1 tick + discharge + spew; rounds ~ spew ticks /
spacing + 2 (5 at 0.2 s / 15/s, 3 at 0.15 s / 10/s); `does_not_repeat_automatically`
= a burst a pull; a CHARGE as recovery delays the first round. Observations from one
port. No burst-cycle balance row (the player's tapping sets it).

**On-gun counter:** model `numeric` (Halo 1's numeric chicago shader, the AR's), digit
place = shader permutation, the value = OUT A, limit = magazine (+ schi balance rows).

**For A3, the Covenant Carbine (reuses the zoom):** yardstick candidates pistol
(provisional), needler, sniper. Its chud is `ui\chud\carbine` (checked 2026-10-07): the
scope widgets (carbine_scope ring with extend border + mirrors, four carbine_scope_elements
pieces, two `blip`s (check their animation data), a `carbine_distortion` layer) are all colour 0 = black, BUT
their zoom-only state is on the parent COLLECTION, not on each widget -- h1_h3_scope reads
only the widget's own state and would bake NOTHING: extend `widgets()` to inherit the
collection's state first; decide the blips (a mask is static) and
the distortion layer (a refraction effect, no Halo 1 mask equivalent) with the user.
Semi-automatic 18-round magazine (no burst: Halo 3 rate, `does_not_repeat_automatically`
for its latch trigger); its own slug projectile; reticle hud_reticles #4. Template: the
yardstick's weapon unless the role table says otherwise -- then inspect its functions.

## A3: what the Covenant Carbine taught (2026-10-08) -- read before A4 (the Beam Rifle)

PORTING.md "Halo 1: the Covenant Carbine, wave A3" is the full record;
`ports_h1/covenant_carbine.py` is the example of a SEMI-AUTO, COVENANT-LOOK, METER port.
Everything in "Pilot A1" and "A2" still holds; the Carbine added:

**THE ARMED WDM RULE (user, now a RULE for every Armed port):** Weapon Damage Modifier =
base x (yardstick player dps / port player dps), default AND balanced
(`firing_profile['wdm_rule']`: base = the WDM of the carriers it fires from, the dps from
h1_role_compare 5b). Halo 3 profiles carry no WDM. Applied to the SMG and BR too. The
enhancer must list Balanced ports in the Armed spec (`balanced`) -- handed off.
**Measurement runs** (when a number must be felt, not computed): `h1_port_test_map
--grunt/--elite <actv>` (every Grunt/Elite one variant) + `--armed elite --mortal`
(balanced, no god); the user's stopwatch (time to die x5) is the instrument --
`h1_vitality_live.py` is too slow at its moved-triple step (fix before use).

**Close-out tool:** `h1_port_template_diff.py <key>` = the full field diff of every tag
against what it was copied from (pairs from the config; Halo 1's kit_tag_diff) -- it found
the Carbine's orphan shader. port_field_audit now reads shaders and HUD flag blocks.

**Step 4a:** show the DAMAGE TYPE against Halo 1's materials (`h1_role_compare` rows with
`damage_tags` of another weapon): Halo 3's `plasma_fast` has no shield bonus, so the
Carbine kept a bullet table + Halo 3's differences. Check `h3_weapon_values`' damage group,
then the Halo 3 globals damage table (out/h3_export/_g.txt).

**Scope (standard, h1_h3_scope):** collection state inherited; `per_widget` (drop / scale /
blur / blur_inside); animated widgets at scale 0 need a scale; DISTORTION widgets become
Halo 1 blur only by decision; the BR's span/aspect were NOT general -- the Carbine needed
x0.8 aspect and 80% size: preview first (`h1_h3_scope.py <chud> --port <key> --screen
out.png` = the mask as Halo 1 draws it), then 2 variants in ONE boot (`h1_scope_variant.py
<key> b --aspect ..` + `--secondary`, `--clean` after; a test-only copy: weapon + HUD + mask under `<weapon dir>\test`, deleted after).
**Halo 3 meter shaders on the gun** (`meter_map` / `meter_value`): `h1_h3_weapon_model`
`meters` -- channels SWAP, gamma-spaced steps -> `steps` (rank remap), the AR's function
layout for the out that drives them. Any H3 shader with meter_* parameters is one.
**Glow:** thin illum lines need `illum_dilate` (no bloom in Halo 1) and often a set `glow`.
**Covenant look on a bullet template:** `sound_effects` `copy_from` (the plasma pistol's
green fire effect), bullet `attachments_from` + `material_responses_from`, the muzzle
light by `fields` (attachments.0). Screen flash: Halo 3's shielded response
(H1_SCREEN_FLASH.md, the screen-flash session).
**Semi-auto rate:** the player's tapping sets it (~3.8/s default, ~6.5/s balanced
measured) -- the 15/s cap observation stays untested.

**For A4, the Beam Rifle:** yardstick candidates Sniper Rifle (provisional; Halo 3's beam
rifle = the sniper's 80 damage, 1200 wu/s, range 500, aim 1/10 4/14 -- only the rate 0.4 vs
0.7 s, heat 0.7 a shot, age 0.1 = 10 shots a battery and the damage group `plasma_fast` vs
`bullet_fast` differ), Plasma Pistol (heat + battery), Sentinel Beam (H1 derived). Its
chud `ui\chud\beam_rifle` (checked 2026-10-08): zoom state 6 (lvl 1 AND 2), and TWO
widget sets (scale 1.2 and 0.85 -- most likely fullscreen vs splitscreen: `widgets()` does
not read resolution/screen states yet, filter before baking); in-scope HEAT and BATTERY
meters (`meter gradient`, animated) and flash widgets -- a mask is static: decide them with
the user (drop, or Halo 1 HUD meters); a `distortion and blur` layer again. Heat: the
Sentinel Beam's lessons (PORTING "Halo 1: the Sentinel Beam"); two zoom levels.

## A4: what the Beam Rifle taught (2026-10-08) -- read before A5 (the Spike Rifle)

PORTING.md "Halo 1: the Beam Rifle, wave A4" is the full record; `ports_h1/beam_rifle.py` is
the example of a HEAT + BATTERY port on a template that is NOT its yardstick, and of GLOW.
Everything in "Pilot A1", "A2" and "A3" still holds; the Beam Rifle added:

**Run 4b BEFORE BOOT 1 (rule now)** -- and decide every FLAGS line of list 3 by flag NAME (the
audit cannot compare them across games; the beam rifle's 'magnetize only when zoomed' was found
only in the final check).
**4b itself:** `port_field_audit.py --port <key>` lists 2-5 and
`h1_port_template_diff.py <key>` before the first test, not at close-out. When the template
is not the yardstick, list 5 holds the yardstick's flags the template lacks (the sniper's
`use error when unzoomed` cost a boot) and the template diff shows behaviour the template
brought along (the bolt's material RESPONSES turned overpenetration into 'disappear').
Copy only what you need from a donor (`material_effects_from`, not `material_responses_from`).

**Step 4a:** `h3_weapon_values.py` prints heat, the CAMPAIGN battery (Halo 3 has a campaign
age field beside the multiplayer one -- the beam rifle 0.05 vs 0.1) and zoom; Halo 1 has ONE
heat loss where Halo 3 has two -- show both, judge in game (`h1_scope_variant.py --field`
puts any weapon field on the test secondary). `h1_role_compare` `heat_sim` waits out
overheats for a tapped weapon. Halo 1 enemies DO carry some weapons the plan said they do not
(sniper: Flood combat Elite, armoured Marines): list the carriers before choosing a donor.

**Look (observations, PORTING):** render the FP pose coloured by material (`fp_material_view.py
<key> [--illum <H3 bitmap>]`) before guessing
which material glows (Halo 3 shader templates encode the blend mode: `_..._1_0_1` additive);
GLOW = additive chicago + a texture with falloff (Halo 3's own mask where it has one) +
glow cards for small pieces (`glow_shaders`, `glow_cards`); never lights / lens flares /
attachments for first-person looks (they draw at the hidden third-person gun); impact colour
= the projectile's change colour; a muzzle light belongs in the firing effect; a Halo 3
`*_first_person_fire` sound is only a layer -- mix it with the shot; a borrowed contrail may
carry wind physics. Scope: `h1_h3_scope` bakes the FULLSCREEN widget set (window state).

**Step 11:** `donor_variant` in the firing profile pins one carrier for every slot.
**New user rule** (enhancer session, every Armed card): Grunts with a two-handed weapon fire
at half rate (heavy support excepted); Jackals with one lose the arm shield -- for A5 the
enhancer's classification decides; check it is in place before the Armed boot.
**Older ports' BORROWs: CLOSED 2026-10-08** (own drop/ammo/overheat where the source game has
one; the rest the user KEPT on purpose -- `sound_keeps` in ports_h1/<key>.py, printed KEEP by
port_sound_refs). Rule unchanged: a new port closes with NO 'BORROW'; a KEEP needs the user.

**For A5, the Spike Rifle:** yardstick candidates Needler (provisional) and Assault Rifle. It is
DUAL-WIELDABLE: two resource groups in the FP graph (Pilot A1), the DUAL-WIELD CARRY RULE x1.5,
and the 15/s cap observation if its rate exceeds it. A slow ARCING spike (gravity) -- Halo 1's
projectiles have air gravity: compare the drop. A blade melee (Halo 3's spiker blades): its
melee damage tag; no lunge. Its chud and reticle: check for meter shaders on the gun (the
Carbine's `meters`) and for any additive / luminous material (render the FP pose by material
FIRST). Template: the yardstick's weapon unless the role table says otherwise -- then run 4b and
the template diff before boot 1.

## A5: what the Spike Rifle taught (2026-10-08) -- read before A6 (the Mauler)

PORTING.md "Halo 1: the Spike Rifle, wave A5" is the full record; `ports_h1/brute_spiker.py`
is the example of a DUAL-WIELDABLE automatic with a PHYSICAL projectile (arc, ricochet, a stuck
spike) and of the GLOW SPOT recipe. Everything in "Pilot A1" to "A4" still holds; the Spiker
added:

**New user rules:**
- THE HIT-EFFECT RULE v2 (PORTING Balance, closing check 9): the port's shield-hit effect on
  the player (its projectile's response for material #22) keeps the donor's load up to 3.5
  rounds/s, above x (3.5 / rate)^3.19, size-scaled -- `h1_hit_effect_load.py`, `bullet.
  impact_thin` {'materials': [22], 'thin': {}, 'rate': max(default, balanced)}. A pellet weapon
  counts pellets x rate (the tool does): CHECK the Mauler's number with the user.
- FLASHLIGHT sound: the game's own when the source has none (port_sound_refs prints KEEP).
- ARMED TEST: Jackals ride the FIRST DROPSHIP (`DROPSHIP_JACKALS` in h1_port_test_map; a30 =
  lz_search/far_grunt). Another level needs its entry first.

**Process (observations):**
- 4b + the template diff BEFORE boot 1 caught the AR bullet's timer-on-first-bounce (it would
  have killed every ricochet). Read the TEMPLATE's projectile detonation block for any port whose
  projectile bounces, sticks or rests.
- Glow: run `fp_material_view.py <key> --illum <H3 illum> --threshold 16 --texels 24` FIRST
  (exact coverage, the lit texels drawn on the pose) and decode each Halo 3 shader's
  self_illum_color / intensity (BGRA bytes in the function data). Tiny lights = `glow_spots`.
- A Halo 3 MODEL PARTICLE (stuck spikes, shell casings...) becomes a projectile / object model
  via `h3_rm_to_jms.convert_particle_model` + `extra_models`.
- The H3 export cache is keyed by PATH now (generic names like fx\projectile.effect collided).

**For A6, the Mauler (`pistol\excavator\excavator`):** yardstick candidates Shotgun
(provisional) and Pistol. Halo 3: 5 rounds, WHOLE-magazine reload (55 fr; the shotgun loads
shell by shell -- a reload-style difference to approximate or keep), fire recovery 0.75 s
(shotgun 1.0), 7 damage a pellet with a 1.5 LOWER bound (falloff -- read the damage effect's
range; the shotgun 10 / 3), range 8 (shotgun 6), aim 8/7 16/7, both bullet_slow, `cut_melee`
(the Spiker's blade), dual-wieldable (carry rule x1.5, two resource groups). The barrel's error
fields read 0 and projectiles per shot 1 in h3_weapon_values -- find the PELLET count and spread
(barrel distribution / a second block) before the ratio table. One-handed: `hands` 'one' (Armed
rule: no Grunt half rate, Jackals keep the shield). Hit-effect rule: pellets x rate.

## A6: what the Mauler taught (2026-10-09) -- read before A7 (the Brute Shot)

PORTING.md "Halo 1: the Mauler, wave A6" is the full record; `ports_h1/brute_mauler.py` is the
example of a ONE-HANDED PELLET port on a SHELL-BY-SHELL template, of Halo 3's own AMMO PIPS and
of glow in Halo 3's SHAPES. Everything in "Pilot A1" to "A5" still holds; the Mauler added:

**New user rules:**
- the GOD SHIELD on EVERY port test boot (h1_port_test_map default; `--mortal` opts out);
- THE HIT-EFFECT RULE counts SHOTS, not pellets (a 1.33/s pellet weapon keeps x1);
- the ammo display is the source game's OWN round icons where it has them (`ammo_meter`
  `art` {'h3': (sheet, sequence)} -- read the sprite off the weapon's chud).

**Process (observations):**
- Halo 3 keeps pellets on the PROJECTILE (`conical spread`: yaw x pitch count, spread), not on
  the barrel -- h3_weapon_values shows 1 / 0 there.
- 4b + template diff + port_sound_refs before boot 1 caught the template's SHELL-BY-SHELL
  baggage (magazine 'every round must be chambered', weapon type 'shotgun') and the shotgun
  trigger's EMPTY field naming a SOUND directly (its `shotgun empty` effect sat on MISFIRE).
  Read the template trigger's three effect fields before writing `sound_effects`.
- A meter tick at exactly 255 never lights (ammo_meter `plan` keeps the top below 255).
- Glow: shaped cards (lit triangles copied, Halo 3's mask as the additive texture) are the
  recipe; radial cards read as stickers. A thin line edge-on to the FP camera stayed OPEN.
  Find a circled light by its rendered lit texels, never by a guessed spot.
- Armed: when the donor weapon's carriers disagree on WDM, pin one (`donor_variant`) and use
  its base (the user picks); WDM = actv +0xC4.

**For A7, the Brute Shot (`support_low\brute_shot\brute_shot`):** yardstick candidates Rocket
Launcher (provisional), the restored Fuel Rod, Frag Grenade. Halo 3 (h3_weapon_values,
2026-10-09): 6 loaded, 18 initial = 18 maximum, a WHOLE-magazine reload of 95 fr (the RL 116),
fire recovery 0.3 s (RL 0.8), minimum error 0.15 + error 0.4 (RL 0), grenade 16 -> 7 wu/s with
air gravity 0.05, range 20 (RL 8 -> 16, 175), aim 4/15 6/20 (RL 5/25 10/25), melee
`slice_melee` (a BLADE again; the RL smash_melee), FP ready 19 / fire 29 / melee 28. Its
damage is NOT an impact damage effect (h3_weapon_values prints None): it lives in the
projectile's DETONATION -- read the detonation effect / damage and its radius, and how the
grenade bounces and arms, before the ratio table, against Halo 1's projectile responses and
detonation timer. Reload: whole magazine like the Mauler. The 3P pose: `bs` taught from `rl`
(heavy: Armed Grunts keep full rate, Jackals lose the shield) -- confirm the class with the
user. Glow: fp_material_view --illum first; a light the user circles -> match it by its lit
texels.

## A7: what the Brute Shot taught (2026-10-09) -- read before A8 (the Spartan Laser)

PORTING.md "Halo 1: the Brute Shot, wave A7" is the full record; `ports_h1/brute_shot.py` is the
example of an EXPLOSIVE projectile port (own detonation effect + damage, a scaled particle
system, a visible glowing projectile with a smoke trail), of a RE-ROOTED world model and of a
FOLDED ring glow. Everything in "Pilot A1" to "A6" still holds; the Brute Shot added:

**New user rules / decisions:**
- ARMED TEST on a30: the first dropship carries 3 Jackals / 3 Grunts / the Elite squad for
  every Armed test (`DROPSHIP_JACKALS`, per-squad counts).
- The actor flags 'avoid friends line of fire' + 'crouch when in line of fire' (`--actor-flags`,
  test copy only) made the Covenant careful with explosives -- a SPECIES flag: an enhancer
  OPTION (handed off), not a per-port change.
- An explosion's screen flash: yellow, not blue (blue reads as plasma).
- Explosion visual scale with radius cards: EXPLOSION_VISUAL_SCALE.md, parked until every
  weapon is ported to every game.

**Process (observations):**
- A source weapon's DAMAGE may live in its projectile's DETONATION damage (h3_weapon_values
  prints None): read the projectile's `detonation damage` / detonation fields first.
- Halo 1's detonation `minimum velocity` DETONATES (Halo 3: at rest) -- 0 unless wanted.
- 4b and the template diff do not show what a TEMPLATE OBJECT carries visually: check the
  template projectile's WIDGETS (the rocket's light-volume streak), contrail emission
  velocity + point physics, the firing effect's per-location particles (the rocket's
  back-blast sits on `primary ejection`) and the explosion's screen flash duration.
- Halo 3 world models can be authored TILTED (root node rotated; the weapon frame a child
  node): check the root rotation, `world_frame` re-roots. Vertices are model space.
- Thin Halo 3 illum on an inner wall: `fold` (select the strip by UV `v_range`, fit without
  strays, map per triangle into the full strip, mask `size` 512) and check it with a textured
  render before booting.

**For A8, the Spartan Laser (`support_high\spartan_laser\spartan_laser`):** yardstick candidates
Sniper Rifle (provisional), Rocket Launcher, Sentinel Beam. Halo 3 (h3_weapon_values,
2026-10-09): rounds per second 20 (the beam's tick), NO magazine, heat loss 1 / 0.4 overheated,
recovery 0.1 / overheat 1, zoom 1 (2.5), aim 1/25 5/25, smash_melee, velocity 4000 wu/s, range
120, FP ready 31 / fire_1 2 / melee 42. Like the Brute Shot, the tool shows NO damage (None) and
no battery (age 0, no magazine) and does not print the CHARGE: read the trigger's charging
block (charge time, overcharge, charged fire), the projectile (impact / detonation damage, its
group) and where the battery lives (a barrel / trigger age field, or rounds) before the ratio
table. The Fuel Rod's charge lessons and the Sentinel Beam's beam-visual (contrail) lessons
apply; one huge shot a charge = the hit-effect rule counts that rate.

## A8: what the Spartan Laser taught (2026-10-10) -- read before A9 (the Gravity Hammer)

PORTING.md "Halo 1: the Spartan Laser, wave A8" is the full record; `ports_h1/spartan_laser.py`
is the example of a CHARGED weapon (the fuel rod's one trigger), a BEAM contrail baked from Halo
3's beam system, a multi-widget Halo 3 RETICLE that survives MCC's HUD, and a model charge glow.
Everything in "Pilot A1" to "A7" still holds; the Spartan Laser added:

**New user rules / decisions:**
- Halo 3's AOE SPIKE BUMP counts on BOTH sides of a ratio (A/B in game, 'A feels right'): the
  rocket's direct hit is 240 + 200 = 440 -- the Brute Shot's balanced grenade was corrected to
  73/440 (52.3, Armed WDM 0.91). Check every Halo 3 damage effect's `aoe spike` fields.
- Reticles stay at HALO 1's size; thin Halo 3 strokes grow to 3 sheet px (`reticle_min_width`).
- A charged weapon that overheats keeps Halo 3's vent even though Halo 1 charges during it.

**Process (observations):**
- CHARGE: the fuel rod's ONE trigger (charge, discharge, rounds per second 10, 'does not repeat
  automatically'): the player's early release fires nothing; the AI needs Rate Of Fire 0 (actv
  0x78) and a burst longer than the charge. The plasma pistol's charged PAIR: the AI only taps it.
- MCC's HUD: the reticle sheet is drawn at ~0.5 with bilinear sampling (test chart); simulate a
  reticle (`h1_add_reticle.simulate`) before booting it. The `charge` crosshair type never draws.
- Overpenetration fails when a projectile crosses its whole range in one tick; a contrail starts
  after the first update (start a beam slow); stock contrail textures need sequence count 0.
- `tool model` drops a trailing digit of a material name (`material_names`); FP smoke rides
  wind physics (an own particle on `vacuum particle`).

**For A9, the Gravity Hammer (`melee\gravity_hammer\gravity_hammer`):** yardstick candidates the
restored Energy Sword (provisional) and any Halo 1 melee. Halo 3 (h3_weapon_values, 2026-10-10):
melee 1st and 3rd hit `smash_melee` (the shared global -- find the hammer's OWN area damage: a
lunge / AOE damage effect and its radius, and Halo 3's aging per swing: memory
halo-weapon-aging-energy, 'hammer external aging per swing'), autoaim 10 / 1.75, magnetism 10 /
6, FP ready 55 / put_away 6 / melee_strike_1 38 (the sword: dash_melee, autoaim 10 / 2.5). The
area knockback has no Halo 1 counterpart: approximate it (a detonation-style damage with
instantaneous acceleration at the swing, the sword lunge's firing-damage precedent) and record
what it does not reproduce. Read the Energy Sword's recipe (PORTING "enemy-only weapons made
pickable") and the sword's `lunge` before choosing a template. Check the hammer's Halo 3 HUD
(energy meter) for the charge-style reticle widgets the laser found MCC cannot draw.

## A9: what the Gravity Hammer taught (2026-10-10) -- read before wave B (the DMR pilot)

PORTING.md "Halo 1: the Gravity Hammer, wave A9" is the full record; `ports_h1/gravity_hammer.py`
is the example of an AREA MELEE weapon (a trigger strike that detonates into a knockback blast)
and of an Armed carrier that must CLOSE IN. Everything in "Pilot A1" to "A8" still holds; wave A
is complete with it (nine Halo 3 ports, batched for the ten-map rebuild on the user's go).

**New user rules / decisions:**
- Knockback is TUNED IN GAME (Assembly, live) -- 4b's ratio moved only dead bodies; the user's
  values replace it (blast 7.5, wielder shove +5).
- A dropped weapon rests on its world model's `ground point` marker (2026-10-11, the Plasma
  Repeater session; every port now has `ground_point: 'auto'`). Without one the hammer rested on
  its origin, z up, and stood -- the flag workaround of boot 3 is gone.
- A melee hit and a weapon blast must SOUND different (tests could not tell them apart).

**Process (observations -- check them on the next port):**
- ARMED, read the donor's actv FLAGS before step 11: h1_enemy_weapons clones the whole block
  (the sword commander's 'cannot use ranged weapons' silenced the trigger for six tests).
- The Armed AI fires from the WORLD model's `primary trigger` marker (h1_model_markers.py: a port
  with none fires from its origin) and judges reach by the projectile's MAXIMUM RANGE.
- Short-range weapons need a CHARGE (actor flag `always_charge_in_attacking_mode`, per weapon in
  the enhancer) -- Halo 1's AI otherwise keeps to firing positions.
- A label's third-person FIRE animation is its pose donor's; `fire_anim` overrides it.
- Ground resting, glow halos, shockwave rings: PORTING's A9 bullets.

**For wave B (Reach source, SAW route), the DMR pilot (`rifle\dmr\dmr`):** yardstick candidates
the Pistol (provisional) and the Sniper Rifle; a magazine semi-automatic with a 3x zoom -- the BR's
scope recipe (Halo 3 chud baked into a Halo 1 zoom mask) applies to Reach's chud with Reach's
widget reading (h4_reach_scope / reach_meter_art). Check the world model for a `primary trigger`
marker (Armed) and its root rotation (Reach models can be authored tilted, as Halo 3's Brute Shot).

## B1: what the DMR taught (2026-10-10) -- the REACH RECIPE, read before B2 (the Needle Rifle)

PORTING.md "Halo 1: the DMR, the Reach pilot" is the full record; `ports_h1/dmr.py` is the
example of a REACH-SOURCE port (and of a port on the SNIPER template). Everything in "Pilot A1"
to "A9" still holds; the route the next six inherit:

**Reach goes through wave A's pipeline, behind `reach:`.** Name every source tag as
`reach:objects\...` (reach_tags.py reads HREK's flat XML into the Halo 3 readers' shapes);
sounds: `sounds['bank'] = 'haloreach'`, `h3_dir` = the Reach bank folder (`data\sound\
weapons\<x>\`). Step 4a's Reach side: `h3_weapon_values.py --kit reach <w>=<fp graph>`
(FP graphs under spartans\fp\weapons). Run order unchanged (model -> retarget + tool
animations -> sounds -> icon -> pickable -> catalog -> firing profile -> port_sounds).
- GEOMETRY: Reach's ONE render model is world AND first person (`model.world` = `model.fp` =
  `retarget.render_model`). No Foundry (that was Reach as the TARGET). Check the root (the DMR's
  was not tilted) and the marker names (`markers`: primary_ejection, left_hand).
- FP: route (a), Reach's own graph -- it is NOT compressed-only (the export mislabels the
  sizes; a full float copy is there). `drop_nodes`: pedestal, aim_pitch, aim_yaw, l/r_humerus,
  l/r_radius, l/r_handguard; `nodes`: b_gun etc -> `frame b gun`; `look` -> `first-person
  overlays`; view_offset = the BR's minus 0.025 x (user-approved on the DMR). The r_hand 4.3 deg
  roll needed no fix. Two resource groups if dual-wieldable (A1's rule: check `--list`).
- TEXTURES: read each shader's self-illum option first (the DMR had none: G 0); a decal keeps
  alpha (`decals`); glass with no Halo 1 equivalent -> `drop_materials`.
- HUD: `scope.chud` = `reach:ui\chud\<x>`; the 4K art density is handled (`px_per_unit`); size =
  span / 0.9 (Reach's canvas = its 90% safe area: the user's 'original size'); animated widgets
  (scale 0) -> a static picture by `per_widget` scale / origin / offset (the DMR's arc + slider).
  Reticle `('reach:ui\chud\bitmaps\hud_reticles', <seq>, name)` + `reticle_min_width` 3.
- MUZZLE FLASH (new closing check 10, user): compare the template's FP flash with the source's
  BEFORE boot 1.
- Step 6 with no source pickup count (Reach's ammo boxes give 0): the yardstick's pickup :
  initial ratio on the source initial (user, the DMR: 60).
- Step 11: list the yardstick's carriers (h1_weapon_carriers) + their actor flags; a WDM rule
  above 1.0 is applied as is (user, the DMR's 1.54).
- The proof for a tool change: `port_sha_snapshot.py snap / regen / snap / diff`, then
  `port_sha_snapshot.py restore <before> <after> <backup>` (the chain re-writes 12 tested files
  as content-equal tag noise; `h1_antr_diff.py` shows what an animation tag really changed).

**The sniper template's HUD differs from the pistol's:** `drop_crosshairs` [1..5],
`reticle_bitmap` (the shared hud_reticles), `reticle_scaling` 0, `drop_elements` (age ticks,
distance / elevation numbers); clear `use_error_when_unzoomed`, `aim_assists_only_when_zoomed`
and night vision unless the source has them.

**For B2, the Needle Rifle (`rifle\needle_rifle\needle_rifle`):** yardstick candidates the
Needler (provisional), Pistol, Sniper Rifle. Reach (h3_weapon_values --kit reach, 2026-10-10):
6 a needle (group `needle`, = the needler's 6) at 4/s with a 0.25 s recovery (semi-auto; the
needler 8 -> 12/s), 21 (63 / 105) against the needler's 24 (72 / 120), error 0.15 -> 2 (needler
0.1 -> 3), ONE 2x zoom, 1500 wu/s, range 250 (the needler 11 wu/s homing, 26), aim 2.25/25
5/25 (needler 8/26 16/26), FP ready 19 / reload 82 both / melee 34 / fire 11. The SUPERCOMBINE
lives in the needle's damage effects (`needle_rifle_shard_impact`, `..._super_detonation`,
`..._attached_super_detonation`): read them (and the projectile's super-detonation count)
against Halo 1's needle (impact 0, `detonation damage` 10, `explosion` the supercombine). A
sticking needle (the Spike Rifle's stuck-spike recipe, A5) and its pink glow (A4 / A5 glow
recipes, fp_material_view first). Template: the yardstick's weapon (the needler) unless the
role table says otherwise.

## B2: what the Needle Rifle taught (2026-10-11) -- read before B3 (the Plasma Repeater)

PORTING.md "Halo 1: the Needle Rifle, wave B2" is the full record; `ports_h1/needle_rifle.py` is the
example of a STUCK-PROJECTILE port with its OWN SUPERCOMBINE, of Reach meter shaders on the gun, of
a Reach REPLACEMENT animation as a Halo 1 overlay and of COLOURED scope glyphs. Everything in "Pilot
A1" to "B1" still holds; the Needle Rifle added:

**New user rules / decisions:**
- SCOPE SIZE comes from a SOURCE SCREENSHOT (user: 'a recurring problem -- make it part of zoom
  porting'): measure the lens (W x H px at 1080p), `h1_h3_scope.py <chud> --port <key> --fit W,H`.
  The DMR's '90% safe area' was 1.27x too big here (an observation, not a rule).
- Coloured scope symbols are restored, not dropped: `zoom_glyphs` (memory h1-coloured-scope-glyphs;
  user: 'remember how these were produced').
- A mechanic whose source and yardstick values sit on different sides of a zero (the needler never
  bounces on soft ground) goes to zero in BALANCED (user: 'keep the no bounce').
- A port's damage that can headshot in the source gets Halo 1's jpt flag 'causes headshots'.
- WDM rule as is even when a supercombine makes the default AI lethal (user). The player cannot be
  supercombined in Halo 1 campaign at all (engine gate, confirmed): no port can change that by tags.

**Process (observations):**
- Read where each source shader's UVs LAND on each of its maps before choosing the map (the display
  sampled the meter map's icons, not the illum map's gauge).
- Every Halo 1 weapon OUT reads 0 until the first shot: a lit shape that must glow from spawn is a
  function-free additive chicago (`meters` `static`), not a meter.
- A borrowed contrail brings its LIFESPAN and WIDTH: read the source trail's profile (ManagedBlam,
  function data) before judging the source's projectile behaviour.
- 4b let the template's minimum velocity (2) through: compare the source's detonation fields too.
- port_sound_refs skips a projectile's own sound fields (flyby): check them by hand.
- Per-element balance rows work (`index` on a block row; checked in the built map).
- Heredoc edits of configs with Windows paths ate backslashes three times (`\n`, `\b`): edit
  configs with the Edit tool or chr(92).
- Tools now: `port_tool_proof.py` (the whole byte-identical proof in one run), `h1_reticle_proof.py`,
  `reach_function_data.py` (ManagedBlam function data: shader colours, contrail profiles).
- Close-out: read 4b lists 4/5 line by line against the SOURCE table (frictions / noise slipped), and
  check that every step-9 multiplier computed in a comment is in `anims` (the swap was not).

**For B3, the Plasma Repeater (`rifle\plasma_repeater\plasma_repeater`):** yardstick candidates the
Plasma Rifle (provisional; Reach HAS one, `rifle\plasma_rifle`, and the Elite carries it in both
games) and the Plasma Pistol. Reach (h3_weapon_values --kit reach, 2026-10-11): repeater rounds/s
15 -> 3 (the rate FALLS WITH HEAT), recovery 0.05, no magazine, battery 0.005 a round (200 shots;
campaign the same), error 0.4 -> 3, 25 -> 35 wu/s, range 100, damage 5.83 -> 7 `plasma_fast`, aim
5/15 10/20, FP ready 20 / fire 10 / melee 34; Reach's plasma rifle 6 -> 9/s (ramp 0.8 / 0.6), heat
0.15 a round, loss 0.85 / 0.35 overheated, battery 0.0025, error 1.3 -> 3.5, 25 wu/s, range 40, 10
`plasma_slow`, aim 5/12 9/18. The repeater's HEAT per round reads 0 and its heat loss 0.033/s with
no recovery threshold: find where its heat lives (a trigger / barrel heat function, 'heat generated
per second', the manual VENT) before the ratio table; Halo 1 has one heat loss and no manual vent
(the Beam Rifle's heat lessons, A4).

## B3: what the Plasma Repeater taught (2026-10-12) -- read before B4 (the Grenade Launcher)

PORTING.md "Halo 1: the Plasma Repeater, wave B3" is the full record; `ports_h1/plasma_repeater.py`
is the example of a HEAT weapon whose rate falls with heat, of an overheat standing in for a vent,
and of on-gun lights that FILL and RECOLOUR by a function. Everything in "Pilot A1" to "B2" still
holds; the Plasma Repeater added:

**New user rules / decisions:**
- A source mechanic Halo 1 lacks is APPROXIMATED with the user at 4a and the gap recorded
  (`candidates.lacks`): here overheat = the manual vent, the rate decline correlated to the heat.
- Materials may be the YARDSTICK's table in DEFAULT and that table x the source's damage-group
  ratio (plasma_fast / plasma_slow per armour class) in BALANCED.
- ONE RULE FOR EVERY WEAPON (user): the runtime trigger rates follow their times (the enhancer's
  `sync_h1_trigger_rates`, 8b0c984); only a port whose ramp was hand-fitted (this one) carries its
  own rate rows.
- Every port gets a `ground point` (user: 'the dropping issue fix -- apply to all port weapons');
  the Gravity Hammer's forced z-up is gone.

**Process (observations):**
- Find where a source mechanic LIVES before the ratio table: Reach keeps the repeater's heat in
  weapon FUNCTIONS (ManagedBlam Evaluate, tool tooltips), not in its trigger fields.
- MEASURE the Halo 1 engine before fitting (`h1_weapon_state_probe.py`, read-only, logs to
  reports): the fire rule (sum resets, no carry), cooling while firing, the overheat bit, the
  recovery threshold (0 never exits), the template's age penalties. Two boots were lost guessing.
- Halo 1 balance rows on Acceleration / Deceleration Time need the RUNTIME rate rows (map-build
  values) -- now automatic engine-wide; read any row on a derived field back from the built map.
- A dropped item rests on `ground point`; hull, pathfinding spheres and bounding radius do not
  matter (tested). A/B against a stock weapon found it in one boot.
- On-gun colour by a function: change colours / meter gradient source / meter flash do nothing; a
  RAMP map slid by an out (`meters` `ramp`) recolours a lit shape; a MULTIPLY copy (`tint` on a
  `glow_cards` copy) recolours a meter fill. Hold a colour through an overheat with an out =
  heat + overheated (C in). Test one change per boot and keep the parts already confirmed.
- `--skip-bitmaps` rewrites glow shaders (a proof diff caught it): build fully before a proof.
- The Armed DROP BATTERY / ammo: MCC's shipped Reach maps carry ~half of HREK's ai\generic drop
  values (read them from the map: ai_firing_profile does). THE BALANCED DROP RULE (user, every
  weapon): `balanced_set` Drop Weapon Loaded / Ammo = H1 yardstick's most common carrier value x
  source port / source yardstick; written for every built port 2026-10-12.
- A proof's restore once wiped another session's catalog commit made while it ran; the restore
  now leaves weapon_ports_catalog.json / ai_firing_profiles.json alone.
- Halo 1 plays `overheated` once: `repeat` in h1_fp_retarget holds a vent loop.
- THE PROOF IS NARROWED (user 2026-10-12): `port_tool_proof.py` regenerates only the chain steps
  whose scripts import a changed tool (a model-tool change: the models, minutes instead of ~25)
  and names the ports whose later steps read a changed output ('NOT COMPARED'). THE WAVE CHECK:
  at the END OF EVERY WAVE, `port_tool_proof.py --full --rev <wave start>` (every step of every
  port; --tools defaults to every chain tool changed since then). Wave B's start = d096b49 (the
  Gravity Hammer close-out); the B7 session runs it before the wave's batched rebuild.

**For B4, the Grenade Launcher (`rifle\grenade_launcher\grenade_launcher`):** yardstick candidates
the Rocket Launcher (provisional: the explosive, magazine, single-shot role; Reach has one), the
Frag Grenade and the Fuel Rod; peers RL, Fuel Rod and the Brute Shot PORT (A7: a grenade
launcher's explosion chain on a rocket template, `ports_h1/brute_shot.py`). Reach (h3_weapon_values --kit reach,
2026-10-12): grenade launcher 1 loaded / 8 initial / 16 max, reloads 1, fire recovery 0.5,
minimum error 0.15, error 0 -> 0.4, 12.5 -> 7.5 wu/s, gravity 0.7, range 100, impact 25
(`collision`), instantaneous acceleration 0.5, aim 4/15 8/15, FP ready 21 / put_away 6 / reload
63 empty, 59 full / melee 35 / fire 17; Reach's rocket launcher 2 / 4 / 8, recovery 0.8, 8 -> 16
wu/s, gravity 0.02, 200 impact (`collision`), FP ready 26 / reload 116 / melee 47 / fire 24. THE
EXPLOSION and THE ALT FIRE: read the grenade's detonation effect (its area damage / radii) and
the charge-and-release EMP (held fire: the grenade detonates on release, its EMP drains shields
and stalls vehicles) before the ratio table -- Halo 1 has no remote detonation and no EMP
(approximate both with the user and record what is lost: the plasma pistol's overcharge as an
EMP stand-in, the bounce / timer as Reach's default mode).

## B4: what the Grenade Launcher taught (2026-10-12) -- read before B5 (the Concussion Rifle)

PORTING.md "Halo 1: the Grenade Launcher, wave B4" is the full record; `ports_h1/grenade_launcher.py`
is the example of a BOUNCING grenade with a fuse, of a CHARGED PAIR on a magazine weapon (the plasma
pistol's mechanism on a rocket copy), of a charge cue (light + sound) and of an OWN PARTICLE SPRITE.
Everything in "Pilot A1" to "B3" still holds; the Grenade Launcher added:

**New user rules / decisions:**
- Step 4a: the yardstick can be a THROWN grenade with its HOLES (rate, magazine, reload, range, aim,
  melee, impact) filled by a weapon ratio (user: 'Frag Grenade and fill the holes with Rocket
  Launcher information'); the WDM rule keeps the dps COLUMN even for a 1-round magazine (user:
  'keep the usual WDM').
- Reach's hold-to-detonate + EMP -> the plasma pistol's CHARGED PAIR (tap = the bouncing grenade,
  held 0.5 s + released = a contact-burst grenade with a shield-only EMP); the AI never fires the
  charged shot, even as Jackals with special fire overcharge at 100 % (user: 'leave that be').
- Bounce: Reach's own friction 0.42 with a FUSE FROM LAUNCH 1.2 s (balanced 1.1) -- the user's pick
  after three bounce boots. Crosshair: SUPERSAMPLED x2 (memory h1-reticle-supersample, 'remember
  this setting'). Frag grenades as its ammo item give BOTH a grenade and a round (noted, later).
- The 'Covenant avoid friendly fire' enhancer option stays GLOBAL (user expected per weapon; no
  change). PENDING: the GL joins the future 'no overcharge sound when empty' patch.

**Process (observations -- check them on the next port):**
- MEASURE projectiles live: `h1_projectile_probe.py` (read-only; every projectile from creation to
  detonation, `--analyse`). It found: in flight a projectile's speed falls LINEARLY WITH DISTANCE
  from initial to final over its maximum range; a FINAL VELOCITY > 0 is a SPEED FLOOR (the grenade
  slid at 7.4 wu/s for 12 s and burst only at its range); Halo 1's 'on first bounce' fuse runs from
  REST (0.45 s after settling); 'immediately' is exact (1.5 s -> 1.47 s). A test variant on the
  secondary (a hand-made test weapon + projectile under `<weapon dir>\test`) halves the boots.
- A projectile built on the FRAG carries per-material DETONATION EFFECTS that REPLACE its own
  explosion on contact (the EMP never showed until `clear_detonation_effects`); the rocket's are
  empty. Check any template projectile's material detonation effects.
- PARTICLE SPRITES: a particle draws ONLY from a STOCK particle sheet's own tag layout -- every
  rebuilt sheet (raw, DXT5, DXT1, stock headers copied) failed; Reach's art SPLICED into the stock
  `flash h shield impact` sheet's pixels (`h1_hud_sheet.sprite_bitmap` 'splice') drew, the 128 px
  `shield charge rings` sheet did NOT as a container. Particles spawn at the effect location
  `normal` (the surface) and need distribution 'start' in a 0 s event; one colour per boot found
  each fact (the user's 'disable the normal explosion to see it' first).
- Balance rows / cards on the Triggers block reach trigger 0 ONLY unless `index: 'all'` (enhancer
  0dcb713 + the catalog key `trigger_index: 'all'`) -- any port with a second trigger.
- Halo 1 tags: the HUD meter's alpha multiplier is a SIGNED byte (ammo_meter caps at 127: a 1-round
  meter); a sound LOOP can be silent (Reach's frag_armed loop: decode before using; `lead` silence
  delays a cue); a rotated loop wraps its tail onto the head.
- Tools now: `h1_projectile_probe.py/.cmd`, `h1_port_test_map.py --actv-set`, pickable
  `add_triggers` / `projectiles` / explosion `add_damage` / `clear_detonation_effects` / particle
  `bitmap` (mask, splice, container) / `tint_bounds` / `spin`, reflect `response`, meters `levels`
  (alpha shape), reticle `supersample` + layer `crop` / `stretch`, h1_port_sounds `lead`.

**For B5, the Concussion Rifle (`rifle\concussion_rifle\concussion_rifle`):** yardstick candidates the
restored Fuel Rod (provisional), the Rocket Launcher, the Plasma Grenade. Reach (h3_weapon_values --kit
reach, 2026-10-12): 6 loaded / 18 initial / 30 max, reloads 6 (100 fr both), fire recovery 0.333,
minimum error 0.15, error 0.4 / 0.4, NO zoom, aim 4/15 8/15, FP ready 19 / put_away 4 / melee 34 /
fire 25; the bolt (concussion_rifle_grenade.projectile): impact 21.5 `collision` (accel 0.75) +
DETONATION 0..21.5 over 1 -> 2 wu (core 0.8, `plasma_fast`, instantaneous acceleration 2.5 = the
KNOCKBACK), timer 'immediately', MINIMUM VELOCITY 11 (detonates in Halo 1: the Brute Shot's trap),
12 -> 16 wu/s (it ACCELERATES; a final velocity is a speed floor in Halo 1: harmless for a contact
burst), gravity 0.25, range 100. Reach's fuel rod (flak_cannon) 5 / 20 / 30, recovery 0.4, 100 impact
+ 0..60 over 0.5 -> 2.25 (`explosion_large`). Read the knockback against the Gravity Hammer's tuned
blast (A9: knockback is TUNED IN GAME), and the bolt's look (plasma; the particle-sprite lesson
above before any own effect).

## B5: what the Concussion Rifle taught (2026-10-13) -- read before B6 (the Plasma Launcher)

PORTING.md "Halo 1: the Concussion Rifle, wave B5" is the full record; `ports_h1/concussion_rifle.py`
is the example of a KNOCKBACK explosive bolt and of RECOLOURING a borrowed Covenant look layer by
layer. Run in PARALLEL with B7 (the kit lock worked: each shared step waited its turn). Everything in
"Pilot A1" to "B4" still holds; the Concussion Rifle added:

**New user rules / decisions:**
- Hunters a yardstick table makes immune: Reach's values in default, the damage itself carries the
  balanced offset (user: 'Use Reach's values for Hunters in default and offset in the balanced').
- Proposals that change a DEFAULT value (a tuned knockback, a fitted flight) wait until the user has
  seen Reach's own numbers in game (user, 4a). Reach's raw 2.5 knockback was 'decent enough'.
- A yardstick's ZERO may mean UNSET (the fuel rod's range 0: it falls by gravity) -- a ratio on it is
  degenerate: keep the source value (range 0 destroyed the balanced bolt on creation).

**Process (observations -- check them on the next port):**
- Read the DEPLOYED map's values (port_refs_audit's plugin walker) before a look boot; when every
  tag is right and the game disagrees, colour each element differently in ONE diagnostic boot.
- A borrowed Covenant look is green in FIVE places 4b and the template diff do not show: particle
  system TYPE-state colour multipliers, `c` particles taking the projectile's CHANGE COLOUR, a glow
  shader_model's REFLECTION tint, the material responses' nested POTENTIAL effect, and the
  projectile's light-volume WIDGET. Tint against a coloured sprite = target / sprite per channel;
  additive layers clip to white (lower the alpha).
- Minimum velocity DETONATES (A7) -- check it against the BALANCED initial velocity too.
- Final > initial did not speed the bolt up (probe: constant ~12.2 wu/s) -- unconfirmed.
- Every material needs a shader before `tool model` (an unmapped one makes tool loop on a prompt).
- MCC's Halo 1 plugin: knockback = `Instantaneous Acceleration i` (a vector3).
- A catalog regeneration can overwrite the enhancer's just-written keys; check them after one, and
  check a shared file's diff for the OTHER session's work before `git commit -- <path>` (twice here).
- Tools: h1_pickable_weapons `set_attachments` copy `tint`, `psys_tint` `@<type state>`,
  `impact_tint` `potential`, `widget_tint` (all opt-in, proofs cr1-cr4); h1_projectile_probe run in
  the FOREGROUND (a background run logged nothing).

## B7: what the Focus Rifle taught (2026-10-13) -- parallel with B5

PORTING.md "Halo 1: the Focus Rifle, wave B7" is the full record; `ports_h1/focus_rifle.py` is the
example of a CONTINUOUS BEAM at 30/s on heat + battery (the Sentinel Beam's wiring on the plasma rifle),
of an ANIMATED, multi-colour baked beam and of a heat-ramp display. Everything in "Pilot A1" to "B5"
still holds; the Focus Rifle added:

**New user rules / decisions:**
- THE BEAM RECIPE (user: 'the best beam we have produced so far'; applied to the Spartan Laser,
  57b5e67): the source's beam_system profile x its palette baked; ONE contrail whose texture SUMS the
  colour layers (`baked_textures` `components`); motion = a contrail SECONDARY MAP (greyscale knots)
  with a `slide` function -- map functions run on game time. Judge variants on the test SECONDARY
  (`h1_beam_variant.py --spec`), one boot per question.
- Reach's heat: the user's stopwatch decides an open engine question (here: Reach cools while firing).

**Process (observations -- check them on the next port):**
- MEASURE THE RATE: a 29..30 tag fired 30/s (the probe), not the "15/s cap" -- the cap holds for
  15..29.9 (two ticks). Per-round values follow the measured rate. **The Sentinel Beam** (done,
  probed on c40 2026-10-13) DOES fire 15/s with the same 29..30 tag -- its numbers are right; the
  likely difference is its kept template age rate-of-fire penalty 0.2 (not isolated). MEASURE the rate.
- A contrail's own u scroll drew static at 30/s; an ADDED contrail drew without a secondary map (boot 4)
  but not with one (boots 8-10) -- one textured contrail is the reliable form here.
- Glow that follows heat: give an export input `heat` (the template's illumination input was free once
  the muzzle-light attachment went into the firing effect) and slide the repeater's colour ramp by it.
- Scope fit: the lens on the centre row / column of the source screenshot; `--port` overrides
  `--span` / `--aspect` in h1_h3_scope previews (write the fit into the config first).
- Crosshair supersample: the cell art = sprite x h1_add_reticle.SCALE (1.268) x scale x 2.
- Tools now: `h1_fp_muzzle.py` (FP marker in camera space), `h1_beam_variant.py` (test beam re-skins,
  spec layers, `--out`), baked_textures `size (w, h)` / `stops` / `gain` / `grey` / `components`,
  pickable contrail `repeats` / `scroll` / `secondary`.

**Parallel run (pair 1), what to keep:** test copies under the IN-PROGRESS port's folder (the other
session's proof restores done-port folders); check a shared file's diff before a by-path commit (both
sessions swept the other's hunk once); a port turning DONE mid-proof shows as ADDED in the restore
check (harmless); a level's build fails while the other port's palette tags are broken -- wait for it.
The wave check (`port_tool_proof --full --rev d096b49`) is still due before wave B's batched rebuild
(B6 not yet ported).

## B6: what the Plasma Launcher taught (2026-10-14) -- wave B complete

PORTING.md "Halo 1: the Plasma Launcher, wave B6" is the full record; `ports_h1/plasma_launcher.py` is
the example of a MULTI-BOLT CHARGE as a charged pair, a HOMING volley, a STICKY bolt and a fully baked
Reach SCOPE with coloured glyphs. Run in PARALLEL with C1 (the kit lock queued every shared step).
Everything in "Pilot A1" to "B7" still holds; the Plasma Launcher added:

**New user rules / decisions:**
- Yardstick by FAMILY: the plasma grenade (same Reach damage group, free AND stuck burst in both
  games) over the provisional fuel rod; a CHARGE no yardstick has keeps the source's times ('charge
  kept'), only recovery / spacing take the ratio.
- An autoaim angle that drives a mechanic (homing) is not zeroed by a ratio's zero (user).
- Accepted losses go in `lacks` as they are found (a volley from one bolt of battery).
- hud_reticles 58-59 were granted for this port; 58 is used (the scope's bolt pips), 59 is NOT needed
  -- free for the next port.

**Process (observations -- check them on the next port):**
- MEASURE a charged weapon's timing (`h1_weapon_state_probe`): Halo 1's exported primary charged
  runs over charge + hold; a pair's trigger 1 fires ONCE (no spew, even with its own charge); a tap
  interval rounds ~2 ticks up.
- Halo 1 deals ATTACHED detonation damage when the projectile sticks, not when it bursts.
- A cue that must switch at an exact moment: a function STEP (clip-and-normalise a narrow band on an
  object function), never a colour-ramp threshold (the ramp sampling drifts non-linearly).
- Reach chud: state data may not decode (`zoom` per widget); animated widgets hide rotations / flips /
  scales the export does not show -- compare against a source screenshot (`rotate`, `mirror_local`,
  glyph `flip`). A glyph cell's art needs a margin, and a non-square glyph's anchor is measured.
- A Reach looping sound may decode SILENT: check every loop's RMS before using it (`slice` a sustain).
- A sound_looping's START plays when it is attached (weapon ready), not when its scale rises.
- Damage copies bring their template's SCREEN FLASH (the grenade's 1 s): check it at the weapon's rate.
- Config edits: a trailing comment on a dict line swallows the keys after it (twice); comments on
  their own lines.
- A Reach FP graph above 64 nodes (65 here) and an outer chunk the size of a member: reach_tags /
  h3_anim_decode handle both now.

**Wave B is complete with B6.** The wave check (`port_tool_proof --full --rev d096b49`) and the
batched ten-map rebuild remain -- both on the user's go.

## C1: what the Storm Rifle taught (2026-10-14) -- the HALO 4 RECIPE, read before C2 (the Suppressor)

PORTING.md "Halo 1: the Storm Rifle, the Halo 4 pilot" is the full record; `ports_h1/storm_rifle.py` is
the example of a HALO 4-SOURCE port (on the plasma rifle template). Everything in "Pilot A1" to "B7"
still holds -- "B1: what the DMR taught" most of all: Halo 4 goes the same way Reach went. The route the
next eight inherit:

**Halo 4 goes through wave A's pipeline, behind `h4:`.** Name every source tag `h4:objects\...`
(h4_tags.py exports H4EK to Halo 3-shaped XML into `out\h4_export`); step 4a's Halo 4 side:
`h3_weapon_values.py --kit h4 <w>=<fp graph>` (FP graphs under objects\characters\storm_fp\weapons;
extra rows: heat warning, vent, the aim-assist MODE block -- read aim from the mode block). Sounds:
`sounds['bank'] = 'halo4'`, `wwise_bank` = `<x>_player`. Run order unchanged.
- GEOMETRY: ONE render model for world and FP (`model.world` = `model.fp` = the .render_model). Short
  `material_names` (Halo 1 keeps 31 chars of a shader name; a material without a shader hangs `tool
  model`). An OWN collision hull (`collision` boxes) -- the template's hides the world model.
- FP, route (a) = Halo 4's own graph, two steps: `h4_fp_dump.py` in Blender (Foundry decodes the
  COMPRESSED-ONLY graph -> out\h4_fp\<graph>.json; rerun when the graph changes), then
  h1_fp_retarget with the re-solve (automatic for h4: graphs): `drop_nodes` = the storm_rifle DROP list
  (pedestal / aim nodes, helpers / fixups / twists / armour, grips, pinky0, l_hand_marker_offset),
  `nodes` b_gun etc -> `frame b ...`, `look` -> overlays. Every storm_fp graph shares the skeleton: the
  DROP list and h4_tags.ARM_AXES carry over. Expect per-animation fixes: `holds` for an `overheated`
  that is not between its neighbours, `hand_offset_anims` for a grip the H1 glove sinks into. Render
  Halo 4's own arms (`h4_fp_reference.py`, Blender) beside fp_render BEFORE the boot, and count the
  hand-in-gun intersections per animation (`h1_fp_hand_clip.py <key> <anims> [--try x,y,z]`).
- TEXTURES: H4 .material: read the self-illum colour / scale and the control map; multi-image bitmaps
  decode through h4_tags.bitmap_images; constant meter shapes = static lit (`display_base` / `wire`).
- HUD: CUI (.cui_screen), 3 px a unit (h3_hud_art handles h4: names); crosshair supersampled. On-gun
  displays as `meters` 'stages' (+ `value_floor` 0.1 on heat). Check the source's own screen: Halo 4 has
  NO on-gun battery counter on the Storm Rifle (the digits existed in the model; dropped, user).
- SOUNDS: fire = a multi-layer Wwise event; flyby / impact in SHARED banks (`event@bank`); projectile
  loops are empty in MCC (none to port).

**Heat: the user's rule (2026-10-13).** Halo 2 / 3 / ODST / Reach / 4 DRAIN heat while the trigger is held;
Halo 1 too, with ONE loss. Fit: loss = the source's OVERHEATED loss (keeps the lockout), heat a round
fitted to the source's shots-to-overheat under drain (h1_role_compare `loss_oh`, approximation A').
Probe it (`h1_weapon_state_probe`). The Halo 4 manual vent (reload) has no Halo 1 counterpart: the
overheat is the vent. B3 Plasma Repeater and the H4-kit Focus Rifle still carry the old rule (revisit
after C1, user).

**Process (observations):**
- Arms are where the boots go (5 of 7 here). Count hand-in-gun intersections (`h1_fp_hand_clip.py`)
  and render Halo 4's arms (`h4_fp_reference.py`) per animation before asking for a boot; fix per animation, not globally (a global hand offset broke
  the melee).
- The parallel pair (with B6) ran cleanly under kit_commit / kit_lock; a config `teach` added mid-proof
  showed as one changed cyborg.model_animations in the proof -- expected, not a regression.
- Tools now: h4_tags.py, h4_fp_dump.py, h1_fp_retarget `_resolve_arms` / `_continuous` / `holds` /
  `hand_offset(_anims)`, h1_h3_weapon_model meters 'stages' + `value_floor` and numeric 'digits',
  h1_port_sounds 'halo4' + `event@bank` + 'offsets', h3_weapon_values `--kit h4`, h4_fp_reference.py,
  h1_fp_hand_clip.py, h1_species_skill_compare.py (the species skill rule, read-only), h1_role_compare
  `loss_oh`.

**For C2 (the Suppressor, H4EK `objects\weapons\rifle\storm_forerunner_smg`):** a Forerunner
automatic firing fast projectiles from a MAGAZINE (no heat: the plain-magazine rules of A1 / A2 apply,
the heat section above does not); same storm_fp skeleton, so the DROP list and the arm re-solve carry
over (check its FP graph's node list against it first). Yardstick (step 4a, the user's pick): the
Assault Rifle (automatic, magazine) or the Needler (automatic projectile). Measure the rate with the
probe (A1's 15/s cap vs B7's 30/s).

## C2: what the Suppressor taught (2026-10-15) -- parallel with C3

PORTING.md "Halo 1: the Suppressor, wave C2" is the full record; `ports_h1/suppressor.py` is the example
of a Halo 4 MAGAZINE automatic on the AR template (the Spike Rifle's visible-projectile shape on C1's
Halo 4 route). Everything in "C1: what the Storm Rifle taught" held; what is new:

- **A third capacity limit: the 32 MiB MODEL BUFFER** (phase 0.1 knew tag space + vbuf only). tool
  crashes silently past model vertices x 68 + indices x 2 = 32 MiB. Every new port: world = FP model tag
  when the source is one render model, `h1_decimate.py preview --render` at 40 and `set` the lowest %
  whose side view holds; check a test build early (a crash with no message = this cap first).
- **Read the SHIPPED material, not H4EK's .material.** A Halo 4 colour map can be missing everywhere;
  the cache tag names the bitmaps the game draws (a tag-reference scan) and its parameter floats identify
  the H4EK material it really is (the Suppressor's default = its shatter material). Forerunner
  `srf_char_forerunner_andrew` has no colour map at all: diffuse = control df channel x albedo tint.
- **Hand-in-gun counts are a proxy; the look decides.** Render Halo 1's arms through Halo 4's reference
  camera (same FOV, same FP space) beside Halo 4's own render, then pick offsets by eye.
- **Glow strips without bloom:** `strip` islands glow + a narrow coloured core + halo cards widened in
  their own plane (`along`, `round_scale`, `skip_piece_normals`). Verify card placement in a side / top
  render of the built gbxmodel before a boot.
- Halo 4 sounds: one entry with several wavs = permutations, several entries = layers; an event's bank is
  found by scanning all banks for its FNV id.
- Tools (read-only, promoted): h1_fp_camera_render, h1_gbxmodel_render, h1_model_buffer, h4_cache_refs,
  h1_tag_writes_proof (closing check 6 for Halo 1 -- earlier ports did it by hand).
- Process: 8 dry boots (look 6, FP 2), balanced 1, Armed 1. The rate probe was not run (15 / 22.5 -> 15/s
  carried from the SMG).

## C3: what the Boltshot taught (2026-10-15) -- parallel with C2

PORTING.md "Halo 1: the Boltshot, wave C3" is the full record; `ports_h1/boltshot.py` is the example of a
CHARGED PAIR on a MAGAZINE template (the pistol + `add_triggers`) and of a weapon that OVERHEATS per charged
shot. Everything in "C1" and "C2" held; what is new:

- **A ratio per MODE** works: one yardstick per trigger (pistol bolt, shotgun blast), rows for trigger 1 by
  `index` 1. A Halo 4 blast's pellets live in the PROJECTILE's `conical spread`, not the barrel.
- **Read every barrel in step 4b, not just the table:** the blast's heat 1.0 a shot = an overheat after
  every blast (the leftover overheated animations were the hint). Halo 1 adds trigger heat per SHOT and
  charges during the overheat.
- **Halo 1 auto-reloads under the costliest trigger's rounds per shot** (6 bolts of 10 with a 5-round
  blast): a cost above 1 on a second trigger takes bolts out of every magazine -- ask the user (kept here;
  2026-12-14: that trigger's 'can fire with partial ammo' stops it -- the Boltshot now has Halo 4's rule).
- **A charge-driven Halo 4 overlay** (the plates' `flaps`) cannot play in Halo 1: bake its end pose into the
  full-charge animation (`node_from`). Charge glows go INTO the model at the source effect's markers.
- **Per-animation FP fixes need ramps** (Halo 1 snaps between FP animations): `hand_offset_anims` /
  `view_offset_anims` `ramp`. A hand-clip count that falls may mean the hand LEFT the grip -- look first.
- **White gun = a solid reflection mask** (Halo 4 colour map with a solid alpha): the control map's
  specular as the base map's alpha. Islands glow: `hot: False` for tiny islands.
- Process: 6 dry boots (look 4, FP 2), balanced 1, Armed 1. Five narrowed proofs (bo1-bo5), all 0 changed;
  closing check 6 0 changed.

## C4: what the LightRifle taught (2026-10-15) -- parallel with C5

PORTING.md "Halo 1: the LightRifle, wave C4" is the full record; `ports_h1/lightrifle.py` is the example of a
Halo 4 BURST rifle on the pistol template and of a Halo 4 POLYART SCOPE as coloured zoom glyphs. Everything
in "C1"-"C3" held; what is new:

- **A zoom-switched mode is not portable** (Halo 4 `latch-zoom`: zoomed = another barrel). The grenade-key
  second trigger (`secondary trigger overrides grenades`) cannot sit beside a CHARGED trigger 0 -- Halo 1
  hands the charge to trigger 1 -- and the BR burst IS a charge. Option A (burst only); the scoped shot lost.
- **Burst rounds follow the spew TIME** (30/s: 1-2 ticks -> 1 round, 3 -> 2, 0.15 s -> 3; the BR's 0.15 s at
  10/s -> 3). Observation from two ports now: start any burst port at spew 0.15 s.
- **Read barrels and switches, not summaries:** h3_weapon_values shows barrel 0 only; a Halo 4 fire event's
  real sounds may sit behind a SWITCH the event walk skips (`obj_<id>` specs; listen-check thin fire sounds).
- **Halo 4 scopes are polyart** (no bitmaps): h4_polyart (rasterize) + h4_polyart_scope (fit to the source
  screenshot, quadrant PNGs) -> `zoom_glyphs` `image` over a chud-less clear `scope` (`blur_outside`,
  `dark_bands`). MCC centres a zoom overlay on its SPRITE (registration ignored): pin crops, place by
  `offset`; `normalize` erases faint pin pixels (use >= 10/255). The remaining polyart scopes (Binary Rifle,
  Railgun, Incineration Cannon) can reuse it.
- **Forerunner firing light-up:** glow cards faded by `A_out` (the pistol template's firing illumination).
- **Ammo HUD from Halo 4's segment strips:** `ammo_meter` `rows` (a column = one shot).
- **The Armed boot catches what the player never sees** (Armed 1): no third-person muzzle flash (the FP
  off-axis drop took the template's 3P side flashes: `keep_3p_off_axis` / `scale_3p`), the pistol template's
  white hit flash (Halo 4's own damage_response: short orange, low intensity), an invisible fast bolt (the
  AR tracer contrail recoloured). Check all three on every port BEFORE its Armed boot.
- Process: 7 dry boots (mode 1, sound / glow 1, burst 1, scope 4), balanced 1, Armed 2. Narrowed proofs lr1-lr5
  0 changed; check 6 0 changed. Trap: `ai_firing_profile.py` without `--port` writes despite `--dry`.

## C5: what the Scattershot taught (2026-10-15) -- parallel with C4

PORTING.md "Halo 1: the Scattershot, wave C5" is the full record; `ports_h1/scattershot.py` is the example of a
SHELL-BY-SHELL pellet gun on the shotgun template, of a shard that bounces and SUPERCOMBINES, and of a
SHORT-RANGE Armed weapon. Everything in "C1" - "C4" held; what is new:

- **Measure, do not guess (the user's rule, again).** Three reload theories built from shell COUNTS each fitted
  on paper and failed in game (three boots); a live measurement (weapon probe + the first-person record found
  by the held weapon's handle) settled it in one. **Halo 1's shell reload:** one magazine cycle a round, cycle
  1 = the ENTER's length; first person plays enter, `reload-empty` while more than one round is left, and
  `reload-full` for the LAST one (missing -> idle, no exit). A shell port needs: a shell in the enter,
  `reload-full`, exits without a shell. The stock shotgun lacks reload-full too (its last shell is silent).
- **A Halo 4 projectile can carry TWO response tables** (`old material responses` + `material response`):
  Halo 4 reads the newer one. Read both in 4b.
- **Short range in Halo 1's AI** (Armed, 10 tests): the charge flag; the DONOR's desired range (Halo 4's
  desired range outside the cap = parked); a firing cap inside the reach; the AI judges reach by the
  projectile's MAXIMUM RANGE -- a random fuse (shards dying early) breaks that, a longer range only moves the
  fight out: fix the reach.
- **A long FP gun and the view offset:** 2 units down hid the rear 0 - 0.1 wu in front of the eye -- start at
  Halo 4's own placement (offset 0, the gun bone matches) and judge through h1_fp_camera_render.
- **Per-shot glow:** an in-place card layer faded by A out = the template's ejection port (Halo 4's
  eject_port, its own recovery time) -- the Promethean shot flare.
- **Probe trust:** h1_projectile_probe lost track of these shards ('gone' in a tick while they flew) --
  confirm a probe reading visually before acting on it.
- Process: 4 dry boots (view + glow 1, reload x3 + the measurement), balanced 1, Armed 10. Narrowed proofs
  ss1-ss3 (h1_fp_retarget `reverse`, `resample`, `sequence`) 0 changed; check 6 0 changed. Model 0.60 MiB.

## C6: what the Binary Rifle taught (2026-10-16) -- parallel with C8

PORTING.md "Halo 1: the Binary Rifle, wave C6" is the full record; `ports_h1/binary_rifle.py` is the example of a
Halo 4 SNIPER on the sniper template, of a TWO-STAGE polyart scope and of a fast beam seen from the muzzle.
Everything in "C1" - "C5" held; what is new:

- **Name Halo 4 flags through ManagedBlam, never by bit:** step 4a misread a barrel flag as 'error unzoomed'
  ('don't clear fire bit after recovering'); Halo 4 scales error by zoom through `iron sights modifiers`.
- **H4EK exports past MAX_PATH fail silently** (tool.exe): fixed in h4_tags.export_xml. `.material` values sit in
  each parameter's function blob.
- **A zoom glyph needs one sprite PER zoom level** (`zoom_glyphs` `levels`); for a two-zoom scope the user took
  stage 1's layout for both.
- **One aim reticle at every zoom:** pick the source's zoomed or unzoomed reticle with the user (here: zoomed).
- **A fast projectile's contrail needs the FP muzzle offset** from the first boot: Halo 1's first contrail point
  is one update out on the eye's line (93 wu at 2799 wu/s) -- end-on, invisible.
- **A Halo 4 event with several actions = layers** (`obj_` per action); a pickup event may live in a shared bank
  (`weapon_sync`) -- search before keeping a borrow.
- **Beam colours from a screenshot of a shot** (colour stops) when the source palettes read off.
- **The sniper template's flash fans differ by direction:** `copy_from` a nearer approved flash.
- Process: 4 dry boots (look / scope / crosshair 1, scope stage 2 1, beam colour 1, trail + blur 1), balanced 1,
  Armed 1 (passed). Narrowed proof bi1 0 changed; check 6 0 changed. Model 0.59 MiB; a30 6.1 MiB left.

## C8: what the Sticky Detonator taught (2026-10-16) -- parallel with C6

PORTING.md "Halo 1: the Sticky Detonator, wave C8" is the full record; `ports_h1/sticky_detonator.py` is the example
of a Halo 4 REMOTE-DETONATED explosive on the pistol template: a sticky charge (the Plasma Launcher's bolt recipe)
on a fuse, a frag fireball around the plasma grenade's table. Everything in "C1" - "C6" held; what is new:

- **MP vs `_pve`: diff first, pick with the user.** The two weapons differ only in the projectile + damage (MP 10 ->
  15 wu/s, 240 explosion_large; _pve 24 -> 10, 500 explosion_small). The _pve tag ships in every campaign map;
  neither has an ai\generic entry (step 11 re-checked: a same-game stand-in).
- **Remote detonation -> stick + fuse (option A, user):** the needle's `attach` on every material, Jackal shields
  / force fields DETONATE (Halo 4 bounces + bursts at once), fuse 0.5 s 'when at rest' (= stuck). Halo 1 deals
  attached damage at the stick (B6) and the user wants ALL damage in the burst: no impact damage either (its 5
  folded into the burst). Lost: choosing the moment, the mid-air burst, traps.
- **A Halo 4 charged sequence as ONE Halo 1 animation:** fire-1 = fire_1 + fire_2 (`sequence`: the screen up, the
  detonate press at 1.0 s ~ when a charge sticks + 0.5 s, the screen down) with its own cue sound (`offsets`).
- **Halo 1 has no empty idle:** a 1-round gun whose loaded charge is visible shows it again after the LAST round.
  The fix exists -- Halo 1's `first-person ammunition` overlay (the Needler's, picked by rounds loaded) from Halo
  4's `ammunition` replacement -- but Halo 1 counts the round at the END of a reload, so the charge would stay
  hidden through every reload. The user kept it as is.
- **A Halo 4 fire event can mix the wrong layers:** 'wrong kind of sound' = two loud short layers (the nonplayer
  event's recordings). Candidate MIXES of the same layers were indistinguishable to the user; candidates from
  DIFFERENT material (layer subsets, the nonplayer event) found it in one round.
- **Loudness has a PCM ceiling:** a dense mix sits at the soft limiter; +3 dB of PCM was not heard. The TAG's gain
  modifier (0.5 on every stock fire sound) is the knob above it (`gain` 1.0; `low_shelf` for weight) -- 'a bit
  better, accept'.
- **Small magazines inherit the template's low-ammo cutoffs:** the pistol's total-ammo flash 13 flashed at 6
  charges -> HUD `fields` (the rocket's 1). A ratio row's autoaim angle 0 (the rocket's) kills the red reticle:
  keep the source angle, ranges by the ratio (the Plasma Launcher's rule, now for any port).
- **PARALLEL GAP:** `h1_port_test_map`'s NORMAL level rebuild after the test copy includes the other session's
  in-progress port (only the TEMPORARY scenario drops it) and fails while its tags are mid-build -- the test copy
  is fine: `--keep-kit-map` stages it; the kit's own HCEEK\maps\b30.map stays the older build (the batched rebuild
  replaces it).
- Tools (all opt-in, narrowed proofs sd1-sd6 0 changed): h1_h3_weapon_model `extra_models` `material_names` (the
  charge's long material name hung `tool model` on its shader-type prompt); h1_pickable_weapons a projectile `glow`
  onto an emptied attachment list, `sound_effects` `tint_match`, `impact_tint` `drop_particles`, HUD `fields`;
  h1_port_sounds `low_shelf`, `gain`.
- **A grenade template's POTENTIAL responses** (close-out re-check): Halo 1 applies a potential with an empty
  window always; the plasma grenade's Jackal-shield potential `reflect` overrode the port's default `detonate`.
  Read the potentials in the template diff for any port on a grenade copy (the Incineration Cannon next).
- Step 6: PLASMA GRENADES top it up (user; a pickup gives the grenade too, the GL's frag precedent). Step 11: the
  ROCKET LAUNCHER's carriers (user), WDM 0.125 / 0.456, species skill; hands 'one'.
- Process: 4 dry boots (look / sounds 1, fire sound 3), balanced 2 (aim assist), Armed 1. Check 6 0 changed. Model
  0.25 MiB (80 %). ENHANCER HAND-OFF: hands set; cards for the enhancer session (a Fuse Time card on the charge's
  timer is the natural new one; the pistol's zoom is gone: no Zoom card source).

## C7: what the Railgun taught (2026-10-16) -- parallel with C9

PORTING.md "Halo 1: the Railgun, wave C7" is the full record; `ports_h1/railgun.py` is the example of a Halo 4
CHARGED single-shot on the rocket template (the fuel rod's one trigger), of an on-gun CHARGE METER and of a
charge seen on enemies. Everything in "C1" - "C8" held; what is new:

- **Halo 1's one-trigger charge fires ONLY by its discharge.** A release while charged fires nothing, so a source
  that holds the charge and fires on release (Halo 4's charge hold) cannot be copied: hold 0 fires the moment
  the charge completes (user, option 1); the moment of release is lost. The charged PAIR keeps the release but
  Halo 1's AI only taps a pair (A8). Probed live: the discharge resets the trigger, the start routine then fires
  the slug AND starts the next charge -- held shots / a press during the reload chain or fire UNCHARGED.
- **halo1.dll CHARGE LATCH (v2, its own session, bc1a3d9):** one slug a press, a press during the reload charges
  in full; opt-in per tag (weapon flags bit 30, config `charge_needs_release`: the Railgun and the Spartan
  Laser), enhancer option `h1_charge_latch`. v1 passed its designer's tests and missed the USER's case -- ask the
  user to reproduce the bug under the probe before calling a fix done.
- **A guaranteed overheat does not stop a charge weapon** (Halo 1 charges through the reload and the overheat).
- **Halo 1 plays `overcharged` DURING the charge** (not only while held charged): time it to the charge; the user
  wants charge cues to read FULL ~0.25 s before the shot (reaction time).
- **An on-gun Halo 4 display may be a METER** (its texture: R = shape, A = fill, clipped by a function): a
  textured self-lit shader draws it wrong (pale, green). The Storm Rifle's `meters` recipe on the charge output.
- **The charge on ENEMIES needs an ATTACHMENT** (`charge_light`, new): model glows are lost at range; Halo 1 draws
  attachments on the third-person gun (the Jackals' plasma pistol charge light); it shows in first person too.
- **Read step 11 under every tag name:** phase 0 found no ai\generic entry for the MP tag; the _pve tag has one in
  nine maps -- the Railgun fires on Halo 4's own profile (rate 0, the WDM rule).
- **The rocket's damage tags carry no screen flash:** a port on the rocket template needs its own hit flash
  (Halo 4's colours; the user wanted it stronger and longer than the LightRifle's).
- **4b on the final weapon caught a kept source value** (the AOE core radius: no card -> the ratio outright).
- Traps: `h1_box_collision.py <key> --write` is a separate step; a reticle layer's `offset` is multiplied by its
  `stretch`; the live FMOD bank can lose every port's sounds (check before each boot); a queued staging run
  replaces the live map when the lock frees.
- Process: 6 dry boots (look 1, display / charge 4, ammo pip 1), balanced 1, Armed 3 (flash x2, muzzle charge
  light). Narrowed proofs rg1 / rg2 0 changed; check 6 0 changed. Model 0.45 MiB (a30 5.3 MiB left).

## C9: what the Incineration Cannon taught (2026-10-17) -- parallel with C7

PORTING.md "Halo 1: the Incineration Cannon, wave C9" is the full record; `ports_h1/incineration_cannon.py` is the
example of a CLUSTER weapon (a projectile whose burst spawns projectiles) and of a fuel-rod-widget projectile on the
rocket template. Everything in "C1" - "C8" held; what is new:

- **Effects spawn projectiles:** own_explosion `add_projectiles` (count, velocity, cone, delay) -- a cluster needs
  no script. An effect part's velocity is PER TICK (wu/s / 30).
- **Halo 1 projectiles that should land and burst:** `minimum velocity` 0 (below it they detonate), `final
  velocity` 0 (above 0 it is a speed floor), fuse 'when at rest'; a potential response with an empty window is
  always applied (check the template's [30] 'disappear'); friction = the speed removed.
- **A widget light volume is a beam along the flight** (`length`): a "trail" on a slow projectile is the volume, not
  the contrail. The fuel rod's sprite is cyan: recolour with widget_tint `map` (a monochrome sprite), not a tint.
- **MEASURE a polyart scope against the user's screenshots** (band profiles), never eyeball it; rasterize with
  `--pad` so a shifted frame keeps its edges. Four zoom boots were lost to guesses ('repeating the same mistakes').
- **A reload glow = B in `primary_ejection_port` + `ejection_port_recovery_time` = the reload time** (fades over
  the reload); the magazine's reloading_effect is invisible in FP. A firing glow = A in `illumination`.
- **The muzzle marker can sit inside the barrel:** shift the flash forward, then judge it in game.
- **Probes on demand, short** (user): start a live probe only when the user is ready to act, read it out at once.
- Process: 11 dry boots (zoom 5, bomblets 6, glow 4 -- overlapping), balanced 1, Armed 1. New shared-tool features
  (add_projectiles, widget_tint map / length, add_particles camera, reload_effect, obje_functions flags,
  blend_end, glow two_sided) each behind a narrowed proof, 0 changed. Model 0.59 MiB.

### The phase-0 brief (as planned 2026-10-06; results above)

1. **Capacity.** Every port is made resident in all ten maps (palette entry plus one
   resident-only placement; memory h1-weapon-into-map). Measure each map's tag/meta size
   against Halo 1's limits, and the growth per port (the Sentinel Beam's delta from today's
   rebuild is a sample). Decide whether all 25 can be resident everywhere, or whether some
   are only resident where the enhancer can offer them.
2. **Reservations** (a table in this file), so sessions never collide and can later run in
   parallel:
   - pickup message indices in `ui\hud\hud_item_messages`;
   - `hud_msg_icons` sequence;
   - `hud_reticles` sequence;
   - the two-letter cyborg animation label (taught from the closest stock label);
   - the sound folder `sound\weapons\<x>_port`;
   - the catalog name (halo.json's name for the weapon).
2b. **Yardstick candidates** (a second table in this file). PROVISIONAL ONLY: the final
   pick is made with the user at the start of each weapon's session (step 4a below). Per
   weapon:
   - the ratio-rule yardstick (step 4: H1 value = H1 yardstick x source port / source
     yardstick), which must exist in BOTH the source game and Halo 1, sharing the port's
     role and damage type (bullet / plasma, hitscan / projectile, magazine / heat-battery);
   - at least one alternative;
   - any DIRECT yardstick (the same weapon or its user existing in both games, as the
     Sentinel was for the Sentinel Beam);
   - the step-5b role peers;
   - one line of why.
   Halo 1's candidates: Pistol, Assault Rifle, Shotgun, Sniper Rifle, Rocket Launcher,
   Plasma Pistol, Plasma Rifle, Needler, Flamethrower, plus the restored Energy Sword,
   Fuel Rod and Sentinel Beam.
   Why it matters: on the Sentinel Beam the plasma-rifle yardstick gave 10.4 per round, the
   Sentinel literally 1.0, the Sentinel by time-to-kill-the-player 4.64, and the per-second
   form 11.6.
3. **Per-weapon configs.** Today the H3-source pipeline keeps each weapon in a WEAPONS dict
   inside five scripts: h1_h3_weapon_model, h1_fp_retarget, h1_pickable_weapons,
   h1_port_sounds and make_port_catalog_h1_restored. Move each weapon into its own file
   (`ports_h1/<weapon>.py` or `.json`) that the scripts load, so sessions stop editing
   shared code.
4. **A generic test-staging tool.** It puts the weapon in the player's hands at the start
   of a chosen test map, plus the enemies that matter for it (h1_enemy_test_map.py
   already swaps the enemies). This replaces the SAW-only saw_scenario.py.
5. **A catalog writer for ports** (the restored entries' writer, generalized), plus the
   Armed-card firing-profile step (PORTING step 11).
6. **Backup:** port_backup.py --game h1 lists each new weapon's folders from its config,
   automatically.

## The Forerunner scopes redone (2026-12-29; LightRifle, Binary Rifle, Incineration Cannon)

The user (Incineration Cannon, Halo 2 boot 1): 'we might want to revisit all scope masks for the forerunner weapons and improve them
all, because they all look bad right now'. Halo 2 first (H2_PORT_PLAN, same heading: how Halo 4 draws a scope screen), then here.
BOOT 1 (Halo, classic, all three at the enhancer marker): 'All three zooms look much better than before, they can all be slightly darker
compared to the H2 versions.' -> the world outside the lens 15 % dimmer on each: `--vignette` LightRifle 1.17 (Halo 2: 1), Binary Rifle
0.88 (0.6), Incineration Cannon 0.86 (0.78). BOOT 2 with these: 'I can see the dimness as a block to the left and right. Can we make it
smoother, or is that a H1 restriction?' No restriction: the mask was too narrow (next paragraph). BOOT 3: the edges are gone (1 of 255 left, 6 before);
'The Incineration Cannon is good. The others could be darker yet.' -> the Cannon APPROVED. BOOT 4: three strengths each of the other two in
one level (`scope` `dark_power`: the light left outside the lens ^ power; `h1_scope_variant.py <key> s1 --dark-power P`, the reserve ammo as
the label: LightRifle 101-103, Binary Rifle 011-013): 12 / 25 / 37 % less light than boot 3 = power 1.34 / 1.86 / 2.54 and 1.48 / 2.16 /
3.0. The frame keeps its brightness. The user: 'LightRifle 1, Binary Rifle 2.' -> `dark_power` 1.34 and 2.16 in the configs; ALL THREE
APPROVED. The kit's masks are byte for byte the picked ones of that level, so no further boot. In the ten levels only after their rebuild
(the user's go). **Closing proof:** the weapon step of the 25 other done ports (the SAW has none), the tools before this work against today's, in
scratch kits: 494 files written a side, 0 differ (three compiled source bitmaps in their header only); today's tools reproduce the kit (the
shared HUD sheet stores the same pictures in another order); the real kit untouched. The kit's drive is a USB hard disk: ONE scratch kit at a
time, compare only files whose size or time moved (eleven side by side: 37 minutes of copying, the comparison over an hour).
**The mask's size on screen, EXACT:** Halo 1 lays 1280 x 960 mask texels over the whole screen (1.5 x 1.125 px a texel at 1080p; the
edges of the 1024 mask lay at 192 and 1725 px in three shots, the Cannon's darkness fits best at 1.5 x 1.12; the old 1.453 x 1.09 was
3 % too small), width and height each by themselves, and repeats the edge texels beyond. A square 1024 mask ends 192 px before the
screen's sides: fine for a flat surround, a visible step for a real vignette. `dark_picture` therefore writes 2048 x 1024 in the
stock sniper's format (a8y8, its mask is 1024 x 512): the same bytes as 1024 x 1024 a8r8g8b8. The game applies ~0.88 of the darkness
in the mask (three shots alike).
**Cross-checked** on the three shots against Halo 4's layers: size within 0.1 %, 51 places, one off by more than 1 px; panels, lines and
brightest parts within 4 levels of 255 (red, green) of Halo 4's; no seam at the centre lines (what is there is Halo 4's own art).

**How Halo 1 draws a zoom overlay, MEASURED** on the user's own October test shots (LightRifle boots 4 and 6, Cannon boot 3):
`seen = sprite brightness x overlay colour + scene x (1 - sprite opacity)`. Brightness and opacity are independent: that is why a
white sprite with a faint opacity drew 'near-opaque' (it ADDS its whole colour), and why `normalize` helped. Classic graphics read the
grey `hud_reticles` (one colour an overlay), the sprite is smoothed, a HUD unit is 1.125 px at 1080p (the 1.11 used so far drew
everything 1.4 % too large).

**So Halo 4's rule can be drawn as it is**, `(world + frame + wash) x (1 - vignette)`, where Halo 2 needs a fitted blend:
- the vignette is the zoom mask's darkness (`scope` `dark_picture`): it dims the world, not the HUD; the blur outside the lens stays;
- frame and wash are ADDED overlays (`zoom_picture`, h1_zoom_picture.py; pictures: `h4_polyart_scope --cui --h1`). The frame has one tint
  and shines above 1, where only green still grows: two layers, tint and green;
- four quarters a layer that fade into each other: added pictures sum up exactly, so no seam at the centre lines;
- offline (`simulate`) against Halo 4's formula: mean error 0.5 of 255 (Halo 2's blend: about 3).
- the 32-bit `hud_reticles_r` twin keeps EMPTY slots for these pictures: only Anniversary graphics read it, and they do not work in
  rebuilt levels (the user: 'neither in H1 nor H2'). Proof that classic does not: every port crosshair is white at opacity 0 all round
  in the twin, which by the rule above would show as a solid square.
October's quadrant glyphs were one flat colour and lacked two thirds of the triangles (h4_polyart read the strips as lists).

hud_reticles used beyond the reservations: LightRifle 68-71 + 92-97, Binary Rifle 76-79 + 98-102, Incineration Cannon 88-91 + 103-107.
A port's scopes are looked at with `h1_all_ports_test_map.py --source kit --keys a,b,c --god`: any number of weapons at the enhancer marker.

## The order

The pipeline decides the order. Halo 3's first-person arm skeleton IS Halo 1's, so
`h1_fp_retarget.py` brings Halo 3 animations across whole, and Halo 3 also has the
cleanest geometry, bitmap and sound extraction (h3_rm_to_jms, h1_h3_weapon_model,
h1_port_sounds). Every weapon that exists in Halo 3 comes FROM Halo 3, Halo 2's included.
Reach and Halo 4 arms differ: those weapons go the SAW way (the source mesh on a Halo 1
donor's skeleton, the donor's animations retimed) until a session proves a retarget.

Each wave starts with a PILOT: the weapon that exercises the most of the pipeline in its
simplest form, used to fix and generalize the tools before the rest of the wave.

### Wave A: Halo 3 source, retarget pipeline (9)

| # | weapon | new things it tests |
|---|---|---|
| A1 | **SMG** (pilot) -- DONE 2026-10-07 | the first plain magazine gun on this pipeline: reload, ammo pickup (step 6), magazine HUD meter |
| A2 | **Battle Rifle** -- DONE 2026-10-07 | burst fire, zoom + scope HUD (memory halo-zoom-ui) -- see "A2: what the Battle Rifle taught" |
| A3 | **Covenant Carbine** -- DONE 2026-10-08 | zoom on a Covenant weapon, its own projectile -- see "A3: what the Carbine taught" |
| A4 | Beam Rifle | heat + zoom (Sentinel Beam heat lessons, tick-quantised rate) |
| A5 | Brute Spiker | the blades' melee, a slow projectile |
| A6 | Brute Mauler | a pellet spread (the shotgun as yardstick) |
| A7 | **Brute Shot** -- DONE 2026-10-09 | an explosive grenade (it does NOT bounce in Halo 3) + its own explosion chain -- see "A7: what the Brute Shot taught" |
| A8 | **Spartan Laser** -- DONE 2026-10-10 | a charge-up shot (the fuel rod's ONE trigger), a beam visual (a baked Halo 3 beam texture) -- see "A8: what the Spartan Laser taught" |
| A9 | Gravity Hammer | a melee weapon with energy (the Energy Sword's recipe; aging per swing) |

### Wave B: Reach source, SAW route (7)

The pilot first PROVES the route from Reach (geometry: the Foundry route, memory
reach-port-foundry-render-model; animations: a Halo 1 donor's).

| # | weapon | new things it tests |
|---|---|---|
| B1 | **DMR** (pilot) -- DONE 2026-10-10 | the Reach pipeline end to end; scope zoom -- see "B1: what the DMR taught" |
| B2 | Needle Rifle | needles + supercombine (the needler as yardstick) |
| B3 | Plasma Repeater -- DONE 2026-10-12 | heat with venting -- see "B3: what the Plasma Repeater taught" |
| B4 | Grenade Launcher -- DONE 2026-10-12 | an arcing grenade; the EMP alt-fire approximated -- see "B4: what the Grenade Launcher taught" |
| B5 | Concussion Rifle | a splash push projectile |
| B6 | Plasma Launcher | a charge; lock-on approximated (guidance) |
| B7 | Focus Rifle | a beam + zoom (the H4 kit's Focus Rifle and the Sentinel Beam) |

### Wave C: Halo 4 source, the SAW's own route (9)

The SAW proved Halo 4 to Halo 1 (saw_to_jms.py, saw_port_values.py, h1_saw_sounds.py), but
those tools are SAW-hardwired: the pilot generalizes them.

| # | weapon | new things it tests |
|---|---|---|
| C1 | **Storm Rifle** (pilot) -- DONE 2026-10-14 | the h4: source (not the SAW tools), Halo 4's compressed FP graph decoded + the arms re-solved; heat -- see "C1: what the Storm Rifle taught" |
| C2 | Suppressor | an automatic, a fast projectile |
| C3 | Boltshot | a charged secondary shot, approximated |
| C4 | LightRifle | burst + zoom |
| C5 | Scattershot | bouncing pellets |
| C6 | Binary Rifle | a charge + zoom, one-shot balance |
| C7 | Railgun | a charge shot |
| C8 | Sticky Detonator | remote detonation approximated |
| C9 | Incineration Cannon | a cluster explosion |

A mechanic Halo 1 does not have (lock-on, remote detonation, EMP, bouncing projectiles...)
is APPROXIMATED as closely as the engine allows, never skipped (user, 2026-10-07). E.g.
lock-on -> strong projectile guidance/magnetism; remote detonation -> a sticky projectile on
a long fuse or a detonation triggered by a second shot. The session records the
approximation and what it does not reproduce.

## Definition of done, per weapon

(Per WAVE, in its last session: the full proof, `port_tool_proof.py --full --rev <wave start>`,
before the batched ten-map rebuild -- user 2026-10-12. Per weapon the narrowed proof.)

All of PORTING.md's "What ported actually means", steps 1-11, plus:

- **step 4a, confirm the yardstick, WITH THE USER, before any tag number is written:**
  - run the ratio rule with the provisional yardstick and its alternatives (and any direct
    yardstick) side by side, per value: damage per round AND per second, rate, heat /
    battery, range, aim assist;
  - show the time to kill each gives (h1_role_compare.py);
  - the user picks; record the pick and the reason in the weapon's config and PORTING
    notes. The session never decides it alone.
- **step 5b:** the h1_role_compare.py set, with balanced values the user picked;
- **the fire rule, after 4a**: `rof_balance_check.py` -- a port off by more than 5% records its k as
  `fire_rule_damage` (PORTING "Balance", THE FIRE RULE) before the catalog is written;
- **in every map:** palette entry plus resident-only placement in all ten scenarios,
  checked on the BUILT maps;
- **tested in game:** a dry test map first, then enemy behaviour (Armed card);
- **records:** catalog entry plus a hand-off to the enhancer session (cards, skip_cards,
  tag_map); PORTING notes; memory; port_backup --game h1.

The full ten-map rebuild + ship happens at the END of each weapon, on the user's go.
**BATCHED (user, 2026-10-07):** the rebuild waits until a few more weapons are built (in
other sessions); then, for every port in the batch: residency on all ten BUILT maps,
`port_refs_audit.py` + `port_sound_refs.py --game "Halo 1"` on the deployed maps, and the
spawn check in game. The SMG (done, tested on a30) is the first in that batch.

**WAVE A BATCH REBUILT + SHIPPED (2026-10-10, user's go):** all nine Halo 3 ports (SMG, BR,
Carbine, Beam Rifle, Spike Rifle, Mauler, Brute Shot, Spartan Laser, Gravity Hammer) with
the SAW / sword / fuel rod / beam: `h1_rebuild_all.py`, 10 ok, shipped to
E:\HaloBaselines + halo1\maps (live + old baselines first copied to
E:\HaloBackups\h1_waveA_rebuild_2026-10-10; a30 / c20 live were patched/test copies).
Checks on the DEPLOYED maps: `h1_port_residency.py` (new: weapon + `requires` tags +
palette per port per map) 13 ports x 10 maps, 0 missing; `port_refs_audit.py` 0 problems
on all ten (13 ports); `port_sound_refs.py` 0 BORROW on all ten; `port_sounds.py --check` 0.
Capacity, tool's own lines (h1_rebuild_all now prints them): tag space 19.1-20.4 MiB of 64,
vbuf 22.5-27.7 MiB of 64 (a10 highest), files 277-355 MiB (d40 355.1, a10 352.1), d40
weapon placements 99 of 128. The 384 MiB question was then settled on
purpose: a 458.8 MiB a10 loads and plays (0.1) -- no file-size cap. Spawn check in game: the user's.

**WAVE B + C1 BATCH: EIGHT MAPS REBUILT + SHIPPED (2026-10-14, user's go), the wave check
done.** a10 a50 b40 c10 c20 c40 d20 d40 -- NOT a30 / b30 (the parallel sessions' test
levels; their baselines stay at the wave-A build until they are free). 21 done ports (wave A,
the seven of wave B, the Storm Rifle). Live + baselines first copied to
E:\HaloBackups\h1_waveBC_rebuild_2026-10-14. `h1_rebuild_all` now leaves every port that is not
'done' out of a SHIPPING build (palette entries + placements dropped for the build, scenario put
back; none was in progress then). Checks on the deployed eight: residency 21 x 8, 0 missing;
port_refs_audit 0 problems (21 ports); port_sound_refs 0 BORROW; port_sounds --check 0.
Capacity: tag 20.3-21.6 MiB, vbuf 33.7-38.9 MiB (a10 highest: 25 MiB left for the last eight
ports), files 396-458 MiB -- the REAL d40 at 458 MiB loads and plays (user's boot).
WAVE CHECK: `port_tool_proof --full --rev d096b49` CANNOT run across this wave -- the port
CONFIGS gained keys the wave-start tools do not know (the beam recipe on the Spartan Laser,
ground points everywhere); the old model tool crashed on the Spartan Laser and the aborted
proof left 108 files of old-tool output in nine done ports' folders (restored from its backup,
exact). Since then any failure restores the kit (a3dbffe) and THE WAVE CHECK is
`port_tool_proof --reproduce` (today's tools must regenerate the kit): wBr, 21 ports, every
step -> 16 changed + 209 bitmap headers, all explained: 7 FP model_animations (the known
content-equal noise, B1/C1 records) and 6 sound tags (tool sounds' sample count, B7's record),
not re-verified one by one; cyborg labels and BOTH reticle sheets checked: identical label by
label and sequence by sequence (59 sequences, pixels + sprite bounds; the sheet writer re-packs
the pixel blob, so the file hash differs). Kit restored exact after every run.

**WAVE C CHECKED + ALL TEN MAPS REBUILT + SHIPPED (2026-10-18, user's go) -- ALL 25 PORTS DONE.**
29 done ports (the SAW, sword, fuel rod, beam + the 25) resident in all ten maps.
WAVE CHECK `port_tool_proof --reproduce --backup h1_wave_C_reproduce_2026-10-18 --tag wCr`: every step of
every done port with today's tools -> 22 changed + 268 bitmap headers (pixels identical); kit restored,
diff 0. The 22 were then checked ONE BY ONE (regenerated again -- retarget for 10 ports, sounds for 4,
pickable for all 29 -- copies kept, kit restored, diff 0): 10 FP model_animations = 0 animations differ
(h1_antr_diff); both reticle sheets 92 of 92 sequences identical (pixels, sprite bounds, registration);
10 tool sounds same size, only the tag checksum (bytes 40-43) and one small field per 124-byte
permutation differ (the sample-count noise), audio identical. This covers the ammo-meter re-proof owed
since 9832499 (reproduce = every step of every done port). Two earlier tries stopped at the start when the
E: and then the F: drive dropped out (WinError 433 / the lock file not found); nothing was written.
REBUILD: live + baselines of all ten first copied to E:\HaloBackups\h1_waveC_rebuild_2026-10-18 (verified;
live == baseline on all ten before). `h1_rebuild_all.py`: 10 ok, shipped. Capacity: tag 21.7-23.0 MiB of
64, vbuf 29.2-34.4 MiB of 64, files 477-554 MiB (d40 554.4, a10 551.5) -- a10 at 551.5 MiB boots and
plays (user); d40 to be booted. MODEL BUFFER (h1_model_buffer, 32 MiB cap): a10 / b30 27.39 (4.61 left),
a30 27.26, b40 26.56, d40 26.19, c40 25.84, c10 25.00, a50 24.37, d20 24.27, c20 23.19 (8.81 left).
Checks on the deployed ten: residency 29 x 10, 0 missing; port_refs_audit 0 problems (29 ports);
port_sound_refs 0 BORROW; port_sounds --check 0.

**THE 32 MiB MODEL-BUFFER CAP IS TOOL'S -- LIFTED (2026-10-18, user's go).** Disassembly: tool.exe's cache
build (0x4079d0) takes a fixed `HeapAlloc(GetProcessHeap(), 0, 0x2000000)` and 0x407330 writes every
model's vertices (x68) then indices (x2) into it with no bounds check -- the crash. `tool_mb128.exe`
(HCEEK, made by h1_model_buffer_test_map.py: the two `push 0x2000000` at VA 0x4079e8 / 0x4079f6 ->
0x8000000) built a b30 with 38.66 MiB of model data (16 Warthog pads at the start; ALL index data past
32 MiB): the user's boot -- pads and every other model normal. Then all ten maps built with both tools:
BYTE-IDENTICAL (a10 built twice as the control). paths.TOOL_EXE now picks tool_mb128.exe when it exists
(H1_TOOL_EXE overrides; tool.exe untouched); h1_rebuild_all names its tool; h1_model_buffer measures
against the tool in use. The next limit for grenades / turrets / vehicles everywhere is tool's vbuf
line (64 MiB; a10 34.4) -- not yet known whether that one is tool's or MCC's.

**ALL 16 REACH / HALO 4 PORTS BACK TO FULL DETAIL + ALL TEN REBUILT + SHIPPED (2026-10-19, user).**
Decimation off for DMR, Needle, Repeater, GL, Concussion, Plasma Launcher, Focus, Storm, Suppressor,
Boltshot, LightRifle, Scattershot, Binary, Railgun, Sticky, Incineration (efb17f6). model / retarget /
pickable regenerated in one kit-lock hold (backup E:\HaloBackups\h1_undecimate_2026-10-19): only those
ports' files changed, reticle sheets 92/92 sequences identical, the 5 changed FP antr 0 animations differ.
Ports 10.59 -> 15.18 MiB a map. Rebuild with tool_mb128 (live + baselines first to
E:\HaloBackups\h1_undecimate_rebuild_2026-10-19): 10 ok; model data 27.8-31.97 MiB (a10 / b30 highest),
vbuf 33.8-39.0 of 64 (a10), tag 21.7-23.0, files 481-559 MiB; residency 29 x 10, refs 0, BORROW 0,
port_sounds 0. Visual check in first person: the user's.

## Running two ports in parallel (user, 2026-10-12)

Two port sessions may run at once. Each port's OWN work (its config, its weapon / sound / data
folders, model, FP animations, sounds) is parallel by design (the phase-0 reservations). What
every port SHARES is protected by machinery built into the scripts -- a session cannot forget it:

- **THE KIT LOCK** (`kit_lock.py`, `HCEEK\.port_kit.lock`): one holder at a time for every
  step that touches what ports share -- `h1_pickable_weapons --write` (message list, cyborg
  labels, scenarios, actor variants, effects), `h1_hud_sheet` writes (icon / reticle sheets +
  `_r` twins, a twin pair under one hold), every kit build (`h1_rebuild_all`,
  `h1_port_test_map` incl. stage / restore, `h1_enemy_test_map`, `h1_size_test_map`: they edit
  the level scenario temporarily and `tool` has ONE temporary cache file), the proofs
  (`port_tool_proof`, `port_sha_snapshot`), and the shared records (`make_port_catalog_h1_ports`,
  `ai_firing_profile`, `..\port_sounds.py` -- the halo1 FMOD bank). A waiting script prints who
  holds it and what; a holder's child processes re-enter (no self-deadlock); a lock whose
  process died is taken over. `python kit_lock.py status`; a manual multi-step shared sequence:
  `python kit_lock.py run --owner <key> -- <command>`; a stuck lock: `release --force`.
  Verified 2026-10-12: contention (B waited for A, then ran), child re-entry, stale takeover.
  The ENHANCER session writes its catalog keys (hands, tag_map, card_map, skip_cards,
  card_donors, trigger_index, actor_flags) only through `port_catalog_keys.py` (its ae6e5e9),
  which holds the lock as owner 'enhancer' and writes the generator's exact format.
- **PROOFS COVER DONE PORTS ONLY.** `port_sha_snapshot` never snapshots, regenerates or
  RESTORES a port whose status is not 'done' (its tag / data / sound folders and bank files);
  `port_tool_proof` regenerates done ports only and runs the OLD tools from a temporary toolkit
  copy (`tool\_proof_<tag>_toolkit`, junctions to pylibs / out, removed after) -- never over the
  working copy the other session is running. Verified 2026-10-12 (proof lk1, below).
- **ONE TEST LEVEL PER SESSION.** `h1_port_test_map` records the staging port as the level's
  OWNER (`E:\HaloBackups\h1_port_test\stage.json`); staging or restoring a level another port
  owns is refused (`--force` overrides). Restore with the key: `h1_port_test_map.py <key>
  --restore <level>`. The user boots one map at a time and tells each session its result.

Rules for the sessions (in each parallel prompt's preface):
1. Edit only your own config and folders. A SHARED script you must change: small change ->
   the narrowed proof -> `git commit -- <paths>` at once. If `git diff` shows the OTHER session's
   uncommitted edits in that file, stop and ask the user.
2. Never edit another port's config while it is in progress; a rule for every DONE port goes
   through one session, committed at once (the other session re-reads configs, nothing else).
2b. REWORK of a DONE port (e.g. the Sentinel Beam's rate check after B7): set its config
   `'status': 'rework'` FIRST (one small commit), back to 'done' when finished. Proofs treat
   every status but 'done' as in progress, so they leave a reworked port's folders alone; a
   'done' port is regenerated and RESTORED by the other session's proofs.
3. Extra HUD sequences (zoom glyphs, meters) go at the indices reserved for the pair below,
   never a hand-picked "next free" number.
4. Records: your own "Bx: what <weapon> taught" section, PORTING section and memory file;
   MEMORY.md and this plan are edited with one small Edit each (re-read first). The NEXT
   prompts are written by the coordinating session, not by the port sessions.
5. Git: commit by path only, through `kit_commit.py` (below); an `index.lock` error means the
   other session is committing -- retry.
6. Observation, not yet seen: `tool` verbs other than build-cache-file (model, bitmaps,
   sounds, animations) running in both sessions at once write only their own tags; if one
   fails oddly, rerun it.

**Hardened after pair 1 (2026-10-13), the three gaps it hit are machinery now:** (a)
`h1_port_test_map` drops every OTHER port not 'done' (palette entry + its placements) from the
TEMPORARY scenario it builds, so the other session's broken in-progress tags no longer fail
your level's test build (B5's bolt broke every b30 build) -- verified on b30 with a missing-tag
fake port: fails without the drop, builds with it, kit scenario SHA-1 unchanged (9a0067c). (b)
`port_sha_snapshot restore` puts back CHANGED and REMOVED files only; a file new since the pre
snap is LEFT and reported EXTRA (the restore deleted B7's test copy under `weapons\spartan
laser\test`), a port set to 'rework' mid-proof is left alone; each snap records its in-progress
folders (`sha_<name>.meta.json`), so the restore check lists NOWDONE (a port done during the
proof: fo3's 196 "ADDED"), EXTRA and NOWBUSY apart without failing -- verified on a scratch tree and by proof kh1 (6 files
restored, 0 extras, restore check 0 changed; f7be336). (c) COMMITS:
`python kit_commit.py show <paths>` prints every hunk against HEAD (`-U0`) with an id;
`python kit_commit.py commit --mine <your ids> -m ... -- <paths>` refuses while a path holds a
hunk you did not list (20200bf, 7e1babd swept the other session's hunks; a whole-file
regeneration such as the catalog shows the other port's entry as its own hunk). Refused: wait for
the other session's commit or ask the user -- never list a hunk that is not yours.
(d) SHARED RECORDS (2026-10-13): `make_port_catalog_h1_ports`, `ai_firing_profile` and
`port_catalog_keys` change ONLY their own entry / keys in the file as read under the lock (an
entry keeps its place; a bare `make_port_catalog_h1_ports` writes DONE ports only -- name an
in-progress port to write it) and print every other entry that differs from HEAD as `FOREIGN
... kept as read`. `--commit "msg"` on all three commits just that change INSIDE the same lock
hold (`kit_commit.commit_json`: the change applied to HEAD's JSON, committed through a temporary
index, compare-and-swap on HEAD) -- no write->commit window, the foreign edits stay uncommitted.
Verified: full / restored / named regens byte-identical to HEAD; a scratch repo with a foreign
new entry + a foreign enhancer key: each `--commit` carried only its own lines, one retried
over a commit made mid-write (no chain step imports these tools: no narrowed proof).
(e) IN-PROGRESS PORTS IN A PROOF (opt-in, user 2026-10-13): `port_tool_proof ... --with-busy`
also runs the narrowed steps for the ports NOT done, old tools vs new, in two scratch kits
(`F:\...\common\_proof_<tag>_busy\{old,new}`, MCC-shaped: ROOTS + the toolkit's out work folders
copied, the rest junctioned, the copies' kit path rewritten -- an unknown kit spelling in a chain
file refuses the run; kit lock stays real); `--busy-only` skips the done ports' proof,
`--busy-also <keys>` adds done ports. `port_sha_snapshot snap/regen --busy` refuse outside that
scratch. ~10 min of copying. Verified with the SMG's sounds step: unchanged tools 0 changed, a
temporary manifest tweak in h1_port_sounds -> exactly `port_smg.json` CHANGED; real kit snap
before/after 0 changed, real out work folders and the real manifest SHA-1 unchanged.

### Parallel pair 1: B5 Concussion Rifle + B7 Focus Rifle

Paired because they touch different tools (B5: the explosive bolt / blast, the Brute Shot and
Gravity Hammer tools; B7: beam + heat + battery + zoom, the Sentinel Beam / Beam Rifle /
Spartan Laser tools). B6 (Plasma Launcher) follows B5.

| session | weapon | test level | extra HUD sequences (zoom glyphs etc.) |
|---|---|---|---|
| 1 | B5 Concussion Rifle | a30 (the dropship Jackals for Armed) | hud_reticles 46-47 |
| 2 | B7 Focus Rifle | b30 (`--level b30` on EVERY staging run) | hud_reticles 48-51 |

PARALLEL PREFACE (put in front of each prompt of a pair):

> PARALLEL: another port session (<the other weapon>) runs at the same time on the same kit.
> Read H1_PORT_PLAN.md "Running two ports in parallel" first and follow its rules. Your test
> level is <level> -- pass `--level <level>` on every `h1_port_test_map.py` run and restore with
> `h1_port_test_map.py <key> --restore <level>`. Extra HUD sequences: hud_reticles <range>
> only. If a script says `kit lock: WAITING`, let it wait (the other session is in a shared
> step); never `kit_lock.py release --force` a lock whose holder is running. Do NOT write the
> next weapon's prompt: write "<Bx>: what <weapon> taught" and tell me you are done.

### Parallel pair 2: B6 Plasma Launcher + C1 Storm Rifle (prepared 2026-10-13)

B6 is wave B's last weapon, C1 the PILOT of wave C (Halo 4 source): different source games and
tool families (B6: the Reach route + the explosive / charge / sticky recipes; C1: a new `h4:`
source -- geometry, textures, Wwise sounds, an FP graph on a DIFFERENT arm skeleton). The pilot
will touch shared pipeline scripts more than a normal port: every such change is small, proven
(narrowed proof) and committed at once through kit_commit.

| session | weapon | test level | extra HUD sequences |
|---|---|---|---|
| 1 | B6 Plasma Launcher | a30 | hud_reticles 52-53 + 58-59 (granted 2026-10-13) |
| 2 | C1 Storm Rifle (pilot) | b30 (`--level b30` on EVERY staging run) | hud_reticles 54-57 |

### Parallel pair 3: C2 Suppressor + C3 Boltshot (prepared 2026-10-14)

Both on the Halo 4 recipe C1 proved ("C1: what the Storm Rifle taught": `h4:` paths, Foundry FP
decode + arm re-solve on the shared storm_fp skeleton). Different weapons underneath: C2 an
automatic on a MAGAZINE (A1/A2 rules), C3 a semi-automatic pistol with a CHARGED blast (the
charged-pair recipe of B4 / B6). Shared-pipeline changes either needs: small, proven, committed
at once through kit_commit.

| session | weapon | test level | extra HUD sequences |
|---|---|---|---|
| 1 | C2 Suppressor | a30 | hud_reticles 60-63 |
| 2 | C3 Boltshot | b30 (`--level b30` on EVERY staging run) | hud_reticles 64-67 |

### Parallel pair 4: C4 LightRifle + C5 Scattershot (prepared 2026-10-15)

Both on the Halo 4 recipe (C1-C3). Different weapons underneath: C4 a precision rifle whose
unscoped / scoped MODES fire differently (the Battle Rifle's burst + scope recipes), C5 a
pellet weapon whose pellets BOUNCE (the Mauler's pellets, the Spike Rifle's ricochet).

**THE MODEL BUFFER BUDGET (2026-10-15).** The tightest maps have ~7.6 MiB of the 32 MiB model
buffer left with every done port resident (a10 / a30 / b30; `h1_model_buffer.py`), and six ports
remain -- the last four of wave C must still fit after this pair. So each of C4 / C5 keeps its
model (world = FP tag, one render model) at **<= 0.6 MiB**: `h1_decimate.py preview <key> --keep 40
--render`, the lowest % whose side view holds, `set` -- BEFORE the first test build, and read
`h1_model_buffer.py ports` after (the Suppressor sits at 0.53 at 60 %, the Boltshot 0.37).
Above 0.6 MiB: ask the user before building.

| session | weapon | test level | extra HUD sequences |
|---|---|---|---|
| 1 | C4 LightRifle | a30 | hud_reticles 68-71 |
| 2 | C5 Scattershot | b30 (`--level b30` on EVERY staging run) | hud_reticles 72-75 |

(Pair 3's 60-67 were never used; they stay unassigned.)

### Parallel pair 5: C6 Binary Rifle + C8 Sticky Detonator (prepared 2026-10-16)

The last four mixed into two pairs by tool family: pair 5 = a polyart-SCOPED one-shot sniper (C6, the
LightRifle's scope tools) + a sticky explosive with REMOTE detonation to approximate (C8, the Brute
Shot / Grenade Launcher / Plasma Launcher explosive tools); pair 6 = C7 Railgun (a charge shot) + C9
Incineration Cannon (a cluster explosion).

**MODEL BUFFER BUDGET (2026-10-16):** ~6.5 MiB left in the tightest maps (a30 / b30, every done port
resident; `h1_model_buffer.py`), four ports to go: each still keeps its model <= 0.6 MiB (world = FP tag,
decimated before the first test build). Above 0.6: ask the user.

| session | weapon | test level | extra HUD sequences |
|---|---|---|---|
| 1 | C6 Binary Rifle | a30 | hud_reticles 76-79 |
| 2 | C8 Sticky Detonator | b30 (`--level b30` on EVERY staging run) | hud_reticles 80-83 |

### Parallel pair 6: C7 Railgun + C9 Incineration Cannon (prepared 2026-10-16) -- THE LAST PAIR

The last two of the 25: a CHARGED single-shot slug (C7: the Spartan Laser's one-trigger charge, the
Binary Rifle's fast projectile + scope) and a CLUSTER explosive (C9: the Brute Shot / Grenade
Launcher explosion chain, a projectile that splits). Model buffer: 5.7 MiB left in the tightest maps
(a30 / b30) for these two -- each still <= 0.6 MiB, decimated before its first test build.

| session | weapon | test level | extra HUD sequences |
|---|---|---|---|
| 1 | C7 Railgun | a30 | hud_reticles 84-87 |
| 2 | C9 Incineration Cannon | b30 (`--level b30` on EVERY staging run) | hud_reticles 88-91 |

After this pair (all 25 done): the WAVE C CHECK (`port_tool_proof --reproduce`) and the FINAL batched
ten-map rebuild + validation (residency, refs, sounds, model buffer per map) -- on the user's go, in
the coordinating session.

## Hand-off prompt for a weapon session

> Port the <WEAPON> into Halo 1 (H1_PORT_PLAN.md, wave <X>, #<n>). Source: <game>.
> Read sprint_toolkit/H1_PORT_PLAN.md (phase 0 results first), PORTING.md (Halo 1 sections +
> steps 0-11) and memory h1-pickable-sword-fuelrod / h1-weapon-into-map / h1-port-phase0 first.
> Your weapon's config is sprint_toolkit/ports_h1/<key>.py: its reservations (message pair,
> icon, reticle, label, sound and weapon folders) are fixed -- use them; edit only that
> file, never another weapon's or the shared scripts' tables. Before writing any numbers, do
> step 4a: lay out the provisional yardstick and its alternatives side by side (per value:
> damage per round AND per second, rate, heat / battery, range, aim assist; time to kill
> with h1_role_compare.py) and let me pick; record the pick and reason in the config.
> Test on a single map first with h1_port_test_map.py (no full rebuild until I say so).
> When done: catalog entry (make_port_catalog_h1_ports.py), firing profile
> (ai_firing_profile.py --port <key>), enhancer hand-off, PORTING notes, memory,
> port_backup.py --game h1 -- and add what this weapon taught to the plan.

### The SMG pilot (wave A1), filled in

> Port the SMG into Halo 1 (H1_PORT_PLAN.md, wave A, #A1, the PILOT of the Halo 3
> retarget pipeline). Source: Halo 3, `objects\weapons\rifle\smg\smg` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md (phase 0 results first), PORTING.md ("What ported
> actually means" steps 0-11 and 5b, the Halo 1 sections, "Halo 1: the Sentinel Beam, a full
> HALO 3 port") and memory h1-port-phase0, h1-pickable-sword-fuelrod, h1-weapon-into-map,
> halo1-starting-weapons-placed, halo-port-own-messages, h1-fmod-bank-sounds,
> port-findings-are-observations, shared-worktree-commits.
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Candidates (ports_h1/smg.py, yardstick.candidates): provisional ASSAULT RIFLE (magazine
> full-auto bullet; H3's SMG and AR both fire non-instant bullets), alternatives PISTOL and
> PLASMA RIFLE, no direct yardstick (H3 Marines carry the SMG, H1 Marines carry the AR -- the
> provisional). Read the H3EK SMG, AR, magnum and plasma rifle tags and the Halo 1 ones; put
> the ratio-rule result of each candidate side by side per value (damage per round AND per
> second, rate of fire, magazine / reserve, reload time, error / spread, range / velocity,
> aim assist, melee) and the time to kill each gives against the step-5b peers (Assault
> Rifle, Plasma Rifle, Needler) with h1_role_compare.py (add an 'smg' set). I pick; record
> the pick and the reason in ports_h1/smg.py yardstick['pick'] / ['reason'] and PORTING.
>
> Reserved (ports_h1/smg.py; do not take any other number): pickup messages 53/54
> ("Picked up an SMG" / "Picked up %d rounds for SMG"); hud_msg_icons sequence 30 (and its
> _r twin); hud_reticles sequence 19 (+ _r) if it brings Halo 3's SMG reticle; animation
> label `sm`, taught to characters\cyborg from `ar`; sounds under
> `sound\weapons\smg_port` (never under sound\sfx); weapon folder `weapons\smg`; catalog
> name `SMG` (halo.json's).
>
> Build it as the Sentinel Beam was built, but fill ports_h1/smg.py instead of editing the
> scripts: `model` (h1_h3_weapon_model.py smg), `retarget` (h1_fp_retarget.py smg --list /
> --preview / --write, then tool animations, fp_render check), `pickable`
> (h1_pickable_weapons.py --write; a `template` copy of the Halo 1 Assault Rifle is the
> natural start), `sounds` (h1_port_sounds.py smg), `test`, `catalog`. What the SMG tests
> for the first time on this pipeline: a plain MAGAZINE gun -- reload animations and their
> timing (step 9), the ammo pickup (step 6: which Halo 1 item tops it up), the magazine HUD
> meter (step 7, ammo_meter.py; Halo 1's meter runs 0..255, step = 255 // N). Fix and
> generalize the tools as you go; that is what a pilot is for. Dual wield is a mechanic
> Halo 1 lacks: approximate or record what is not reproduced.
>
> Residency: palette entry + resident-only placement in all ten scenarios
> (`palette_levels`), checked on the BUILT maps. Capacity is not a concern (phase 0.1).
> Test on one map with `python h1_port_test_map.py smg --level <map> --stage` (it backs the
> live map up to E:\HaloBackups\h1_port_test and `--restore <map>` puts it back), then the
> enemy test (Armed card): `ai_firing_profile.py --port smg` (Halo 3's ai\generic SMG
> entry, 010_jungle, verified) and a map with Grunts/Elites armed with it.
> No full ten-map rebuild until I say so. When done: catalog entry
> (make_port_catalog_h1_ports.py smg), enhancer hand-off to the "Halo enhancer project"
> session (cards, skip_cards, tag_map, card_map -- never edit the enhancer's files without
> telling it), PORTING notes, memory, `python port_backup.py --game h1`, and add what the
> pilot taught (and every tool you generalized) to H1_PORT_PLAN.md before wave A2 starts.

### The Battle Rifle (wave A2), filled in

> Port the Battle Rifle into Halo 1 (H1_PORT_PLAN.md, wave A, #A2). Source: Halo 3,
> `objects\weapons\rifle\battle_rifle\battle_rifle` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE" and "Pilot A1: what wave A inherits"
> first), PORTING.md ("What ported actually means" steps 0-11 and 5b, the Halo 1 sections,
> "Halo 1: the SMG, the wave-A pilot") and memory h1-smg-pilot, h1-port-phase0,
> halo-zoom-ui-reach-unwired, h1-weapon-into-map, halo-port-own-messages, h1-fmod-bank-sounds,
> port-findings-are-observations, shared-worktree-commits. `ports_h1/smg.py` is the complete
> magazine-port example: copy its shape into `ports_h1/battle_rifle.py` and edit only that file.
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave-A rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows -- so the pick sets
> the balanced build. Candidates (battle_rifle.py, yardstick.candidates): provisional PISTOL
> (magazine, scoped, precision mid-range -- the magnum's role), alternatives ASSAULT RIFLE
> (the SMG's yardstick; a magazine bullet gun) and SNIPER RIFLE (scoped precision), no
> direct yardstick. Lay them side by side per value (damage per round AND per second, rate
> and burst timing, magazine / reserve, reload, error / spread, range / velocity, zoom, aim
> assist, melee) with `h3_weapon_values.py` (H3 side) and `h1_role_compare.py` (add a
> 'battle_rifle' set; time to kill vs the peers Pistol, Assault Rifle, Sniper Rifle). I pick;
> record it in yardstick['pick'] / ['reason'] and PORTING.
>
> Reserved (do not take any other number): pickup messages 55/56 ("Picked up a battle rifle"
> / "Picked up %d rounds for battle rifle"); hud_msg_icons 30 is the SMG's -- yours is 31
> (+ _r twin); hud_reticles 20 (+ _r, `reticle_thicken` 1 from the start); label `br`,
> taught to characters\cyborg from `ar`; sounds under `sound\weapons\battle_rifle_port`
> (never under sound\sfx); weapon folder `weapons\battle rifle`; catalog name `Battle Rifle`.
>
> What the BR tests first on this pipeline:
> - **the 3-round BURST** -- Halo 1 has no burst trigger: APPROXIMATE it (never skip) and
>   record what it does not reproduce. Mind the pilot's 15/s RATE CAP observation (every
>   rate 15..30 fired 15/s): Halo 3's burst spacing is faster than one round per two ticks,
>   so measure what Halo 1 really fires before choosing (e.g. 3 projectiles per shot with a
>   small spread vs. a capped auto burst); lay the options out for me;
> - **ZOOM + scope HUD**: Halo 1's own zoom (the pistol's 2x is the model), and the scope
>   overlay / reticle while zoomed (memory halo-zoom-ui-reach-unwired);
> - NOT dual-wieldable in Halo 3: expect ONE resource group in the FP graph (compare
>   `--list` frame counts with the graph's own), and no dual-wield carry rule.
>
> Run order, test sequence and closing checks: exactly "Pilot A1" (model -> retarget +
> tool animations -> sounds -> icon -> `h1_pickable_weapons.py --only battle_rifle --write`
> -> catalog -> firing profile -> port_sounds -> refs + field audits -> test maps). The FP
> rig starts from the SMG's view_offset (-0.0225, 0, -0.0225). Step 11: `br` has no carrier,
> so `firing_profile` needs a `donor_weapon` (as smg.py has) or there is no Armed card.
> Test with `h1_port_test_map.py battle_rifle --stage` (dry default, fixes, `--balanced`,
> `--armed grunt,elite`), `--restore <level>` after.
> NO ten-map rebuild: it is BATCHED (the SMG and this weapon go in the same batch, on my
> go). When done: catalog entry, enhancer hand-off to the "Halo enhancer project" session,
> PORTING notes, memory, `python port_backup.py --game h1`, and what the BR taught (burst,
> zoom) added to the plan before A3 (the Covenant Carbine, which reuses the zoom work).

### The Covenant Carbine (wave A3), filled in

> Port the Covenant Carbine into Halo 1 (H1_PORT_PLAN.md, wave A, #A3). Source: Halo 3,
> `objects\weapons\rifle\covenant_carbine\covenant_carbine` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1: what wave A inherits" and
> "A2: what the Battle Rifle taught" first -- its last paragraph is written for THIS weapon),
> PORTING.md ("What ported actually means" steps 0-11 and 5b, the Halo 1 sections, "Halo 1:
> the SMG, the wave-A pilot", "Halo 1: the Battle Rifle, wave A2") and memory
> h1-battle-rifle-port, h1-armed-test-balanced-god, h1-smg-pilot, h1-port-phase0,
> halo-zoom-ui-reach-unwired, h1-weapon-into-map, halo-port-own-messages, h1-fmod-bank-sounds,
> port-findings-are-observations, shared-worktree-commits. `ports_h1/battle_rifle.py` is the
> example of a zoomed, pistol-template port: copy its shape into
> `ports_h1/covenant_carbine.py` and edit only that file (plus any shared tool you generalize,
> e.g. h1_h3_scope.py).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave-A rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows. Candidates
> (covenant_carbine.py, yardstick.candidates): provisional PISTOL (semi-auto magazine, 2x
> zoom, instant slug -- the precision mid-range role; the BR's pick), alternatives NEEDLER
> (the Covenant magazine weapon) and SNIPER RIFLE, no direct yardstick (Elites carry it in
> Halo 3; Halo 1's Elites carry plasma weapons). Lay them side by side per value (damage
> per round AND per second, rate, magazine / reserve, reload, error / spread, range /
> velocity, zoom, aim assist, melee) with `h3_weapon_values.py` and `h1_role_compare.py` (a
> 'covenant_carbine' set; time to kill vs Pistol, Sniper Rifle, Needler, and the BR as a
> port peer). Damage type matters here: Halo 3's carbine slug vs Halo 1's material table
> (shields / Elite armour) -- show it. I pick; record it in yardstick['pick'] / ['reason']
> and PORTING. Template: the yardstick's weapon unless the role table says otherwise -- then
> inspect its object functions / attachments / A-D exports (the BR's pistol-template trap).
>
> Reserved (do not take any other number): pickup messages 57/58 ("Picked up a covenant
> carbine" / "Picked up %d rounds for covenant carbine"); hud_msg_icons 32 (+ _r twin);
> hud_reticles 21 (+ _r, `reticle_thicken` 1; the source reticle is Halo 3's hud_reticles
> #4); label `cc`, taught to characters\cyborg from `ar`; sounds under
> `sound\weapons\covenant_carbine_port` (never under sound\sfx); weapon folder
> `weapons\covenant carbine`; catalog name `Covenant Carbine`.
>
> What the Carbine tests first:
> - **the scope from a COLLECTION-state chud** (`ui\chud\carbine`): its scope widgets are
>   black (mask-able) but their zoom-only state sits on the parent collection, so
>   h1_h3_scope.widgets() must inherit the collection's state first or it bakes nothing.
>   Decide WITH me: the two `blip`s (a mask is static -- check their animation data) and
>   the `carbine_distortion` layer (a refraction effect Halo 1 has no mask equivalent for:
>   approximate or drop, recorded). Zoom = Halo 3's scope, always; keep Halo 1's
>   outside-the-lens blur; compute the span from this chud's own ring;
> - a COVENANT magazine weapon: semi-auto 18 rounds (`does_not_repeat_automatically` for its
>   latch trigger, Halo 3's rate -- mind the 15/s cap observation), its own slug projectile
>   and damage effect (step 3), the ammo pickup (step 6: which Halo 1 item tops up a
>   Covenant magazine weapon -- lay the options out);
> - not dual-wieldable: one resource group expected in the FP graph (check `--list`).
>
> Step 11: `cc` has no carrier, so `firing_profile` needs a `donor_weapon` (as smg.py /
> battle_rifle.py have) or there is no Armed card; Halo 3's ai\generic carbine entry
> (010_jungle) is verified. Run order and closing checks: "Pilot A1" + the BR's close-out
> list (port_field_audit lists 2 AND 3, full field diff against the template, kit_tag_diff,
> port_sound_refs with NO 'BORROW', port_refs_audit, 5b on the built port). The FP rig starts
> from the BR's view_offset (-0.0225, 0, -0.0125). Test with
> `h1_port_test_map.py covenant_carbine --stage`: dry default, fixes, `--balanced`, then
> `--armed grunt,elite` (implies balanced + god); `--restore <level>` after.
> NO ten-map rebuild: BATCHED with the SMG and the BR, on my go. When done: catalog entry,
> enhancer hand-off to the "Halo enhancer project" session, PORTING notes, memory,
> `python port_backup.py --game h1`, and what the Carbine taught added to the plan before
> A4 (the Beam Rifle: heat + zoom, the Sentinel Beam's heat lessons).

### The Beam Rifle (wave A4), filled in

> Port the Beam Rifle into Halo 1 (H1_PORT_PLAN.md, wave A, #A4). Source: Halo 3,
> `objects\weapons\rifle\beam_rifle\beam_rifle` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1", "A2: what the Battle
> Rifle taught" and "A3: what the Covenant Carbine taught" first -- its last paragraph is
> written for THIS weapon), PORTING.md ("What ported actually means" steps 0-11 and 5b, the
> Halo 1 sections, "Halo 1: the Sentinel Beam" (heat), "Halo 1: the SMG", "the Battle
> Rifle", "the Covenant Carbine", and "Balance" incl. the ARMED WDM RULE) and memory
> h1-covenant-carbine-port, h1-battle-rifle-port, h1-armed-test-balanced-god,
> h1-smg-pilot, h1-port-phase0, halo-zoom-ui-reach-unwired, h1-weapon-into-map,
> halo-port-own-messages, h1-fmod-bank-sounds, port-findings-are-observations,
> shared-worktree-commits. `ports_h1/covenant_carbine.py` is the example of a zoomed,
> Covenant-look port; `ports_h1/sentinel_beam.py` the heat/battery one: copy their shape
> into `ports_h1/beam_rifle.py` and edit only that file (plus any shared tool you
> generalize, e.g. h1_h3_scope.py).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave-A rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows. Candidates:
> provisional SNIPER RIFLE (Halo 3's beam rifle shares its damage, speed, range and aim;
> differs in rate, heat + battery and damage group), alternatives PLASMA PISTOL (heat +
> battery) and SENTINEL BEAM (Halo 1's numbers are derived: a chained ratio). Lay them
> side by side per value (damage per round AND per second, rate, heat per shot / shots to
> overheat / vent, battery, error, range / velocity, zoom levels, aim assist, melee) with
> `h3_weapon_values.py` and `h1_role_compare.py` (a 'beam_rifle' set with a sustained-fire
> table; time to kill vs Sniper, Plasma Pistol, Sentinel Beam). Damage type: Halo 3's
> `plasma_fast` vs the sniper bullet's materials (Flood 0.05!) -- show it. I pick; record
> it in yardstick['pick'] / ['reason'] and PORTING. Template: the yardstick's weapon unless
> the role table says otherwise -- then inspect its object functions / attachments / A-D
> exports (heat display, battery: the BR's template trap).
>
> Reserved: pickup messages 59/60; hud_msg_icons 33 (+ _r twin); hud_reticles 22 (+ _r,
> `reticle_thicken` 1); label `bm` taught to characters\cyborg from `sr`; sounds under
> `sound\weapons\beam_rifle_port` (never under sound\sfx); weapon folder
> `weapons\beam rifle`; catalog name `Beam Rifle`.
>
> What the Beam Rifle tests first:
> - the scope from `ui\chud\beam_rifle`: TWO widget sets (scale 1.2 / 0.85, likely
>   fullscreen vs splitscreen -- filter by screen state in h1_h3_scope before baking), two
>   zoom levels (state 6), in-scope HEAT and BATTERY meters + flash widgets (a mask is
>   static: decide WITH me), a `distortion and blur` layer (the Carbine's blur_inside
>   rule). Variants in ONE boot (`--secondary`) for size / shape;
> - HEAT + BATTERY on a Halo 1 weapon (the Sentinel Beam's lessons: heat cools only while
>   not firing; the tick-quantised rate); the overheat looping sound;
> - any Halo 3 meter shader on the gun (`meters`, channels swap, gamma steps).
>
> Step 11: `bm` has no carrier: `firing_profile` needs a `donor_weapon` (choose with me:
> no Halo 1 enemy carries the sniper) AND a `wdm_rule` (the ARMED WDM RULE). Run order and
> closing checks: "Pilot A1" + the BR's close-out list (port_field_audit lists 2 AND 3,
> full field diff against the template, kit_tag_diff, port_sound_refs with NO 'BORROW',
> port_refs_audit, 5b on the built port). FP rig from the BR's view_offset (-0.0225, 0,
> -0.0125). Test with `h1_port_test_map.py beam_rifle --stage`: dry default, fixes,
> `--balanced`, then `--armed grunt,elite` (implies balanced + god); `--restore <level>`.
> NO ten-map rebuild: BATCHED with the SMG, BR and Carbine, on my go. When done: catalog
> entry, enhancer hand-off to the "Halo enhancer project" session, PORTING notes, memory,
> `python port_backup.py --game h1`, and what the Beam Rifle taught added to the plan
> before A5 (the Brute Spiker).

### The Spike Rifle (wave A5), filled in

> Port the Spike Rifle (Brute Spiker) into Halo 1 (H1_PORT_PLAN.md, wave A, #A5). Source:
> Halo 3, `objects\weapons\rifle\spike_rifle\spike_rifle` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1", "A2", "A3" and "A4: what
> the Beam Rifle taught" first -- its last paragraph is written for THIS weapon), PORTING.md
> ("What ported actually means" steps 0-11 and 5b, the Halo 1 sections -- the SMG (dual-wield
> rules), the Covenant Carbine and the Beam Rifle (4b before boot 1, glow) -- and "Balance"
> incl. the DUAL-WIELD CARRY RULE and the ARMED WDM RULE) and memory h1-beam-rifle-port,
> h1-covenant-carbine-port, h1-smg-pilot, h1-armed-test-balanced-god, h1-port-phase0,
> h1-weapon-into-map, halo-port-own-messages, h1-fmod-bank-sounds,
> port-findings-are-observations, shared-worktree-commits. `ports_h1/smg.py` is the example
> of a dual-wieldable automatic, `ports_h1/beam_rifle.py` of a template that is not the
> yardstick and of glow: copy their shape into `ports_h1/brute_spiker.py` and edit only that
> file (plus any shared tool you generalize).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave-A rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows. Candidates:
> provisional NEEDLER, alternative ASSAULT RIFLE. Lay them side by side per value (damage per
> round AND per second, rate, magazine / carry, reload, error, velocity / gravity / range,
> aim assist, melee) with `h3_weapon_values.py` and `h1_role_compare.py` (a 'brute_spiker'
> set; time to kill vs Needler, AR, Plasma Rifle). Damage type against Halo 1's materials.
> I pick; record it in yardstick['pick'] / ['reason'] and PORTING. Then run step 4b
> (`port_field_audit.py --port brute_spiker`) and `h1_port_template_diff.py` BEFORE boot 1.
>
> Reserved: pickup messages 61/62; hud_msg_icons 34 (+ _r twin); hud_reticles 23 (+ _r,
> `reticle_thicken` 1); label `sk` taught to characters\cyborg from `hp`; sounds under
> `sound\weapons\spiker_port` (never under sound\sfx); weapon folder `weapons\spiker`;
> catalog name `Spike Rifle`.
>
> What the Spike Rifle tests first: dual wield (two resource groups; carry rule x1.5); an
> arcing spike (gravity) against Halo 1's projectile physics; the blade melee; any luminous /
> additive material (render the FP pose by material first). Before the Armed boot: check the
> enhancer's new Armed rule (Grunts: two-handed = half rate; Jackals: no arm shield) is in
> place and how it classifies the spiker.
>
> Step 11: list Halo 1's carriers of the chosen donor weapon first; `firing_profile` needs a
> `donor_weapon` (+ `donor_variant` if one carrier should serve every slot) AND a `wdm_rule`.
> Test with `h1_port_test_map.py brute_spiker --stage`: dry default, fixes, `--balanced`, then
> `--armed grunt,jackal,elite` (implies balanced + god; `--grunt <jackal variant>` when the
> level has no Jackals); `--restore <level>`. NO ten-map rebuild: BATCHED with the SMG, BR,
> Carbine and Beam Rifle, on my go. When done: catalog entry, enhancer hand-off to the "Halo
> enhancer project" session, PORTING notes, memory, `python port_backup.py --game h1`, and
> what the Spike Rifle taught added to the plan before A6 (the Brute Mauler).

### The Mauler (wave A6), filled in

> Port the Mauler (Brute Mauler) into Halo 1 (H1_PORT_PLAN.md, wave A, #A6). Source: Halo 3,
> `objects\weapons\pistol\excavator\excavator` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1", "A2", "A3", "A4" and "A5: what
> the Spike Rifle taught" first -- its last paragraph is written for THIS weapon), PORTING.md
> ("What ported actually means" steps 0-11 and 5b, closing checks 1-9, the Halo 1 sections -- the
> SMG (dual-wield rules) and the Spike Rifle (blade melee, physical projectiles, glow spots, the
> hit-effect rule) -- and "Balance" incl. the DUAL-WIELD CARRY RULE, the ARMED WDM RULE and THE
> HIT-EFFECT RULE) and memory h1-spike-rifle-port, h1-beam-rifle-port, h1-smg-pilot,
> h1-armed-test-balanced-god, h1-hit-effect-rule, port-flashlight-sound-rule, h1-port-phase0,
> h1-weapon-into-map, halo-port-own-messages, h1-fmod-bank-sounds,
> port-findings-are-observations, shared-worktree-commits. `ports_h1/brute_spiker.py` is the
> example of a dual-wieldable one-hander with a blade; copy its shape into
> `ports_h1/brute_mauler.py` and edit only that file (plus any shared tool you generalize).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave-A rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows. Candidates:
> provisional SHOTGUN, alternative PISTOL. First find the Mauler's PELLET count and spread
> (h3_weapon_values shows projectiles per shot 1 and error 0 -- they live elsewhere). Lay them
> side by side per value (damage per pellet AND per shot, falloff lower bound and its range,
> rate / fire recovery, magazine / carry, reload (whole magazine vs the shotgun's shell by
> shell), spread, velocity / range, aim assist, melee) with `h3_weapon_values.py` and
> `h1_role_compare.py` (a 'brute_mauler' set; time to kill vs Shotgun, Pistol, Energy Sword).
> Damage type against Halo 1's materials. I pick; record it in yardstick['pick'] / ['reason']
> and PORTING. Then run step 4b (`port_field_audit.py --port brute_mauler`) and
> `h1_port_template_diff.py` BEFORE boot 1.
>
> Reserved: pickup messages 63/64; hud_msg_icons 35 (+ _r twin); hud_reticles 24 (+ _r,
> `reticle_thicken` 1); label `ml` taught to characters\cyborg from `sg`; sounds under
> `sound\weapons\mauler_port` (never under sound\sfx); weapon folder `weapons\mauler`; catalog
> name `Mauler`.
>
> What the Mauler tests first: a ONE-HANDED pellet weapon (two resource groups; carry rule
> x1.5; the 3P pose class -- `sg` is two-handed: check the label against the Spiker's `hp`);
> the whole-magazine reload against Halo 1's shotgun reload; damage falloff; the blade melee
> (cut_melee); glow (`fp_material_view --illum --texels` first); the hit-effect rule with
> pellets. Before the Armed boot: the enhancer's `hands` for the Mauler ('one').
>
> Step 11: list Halo 1's carriers of the chosen donor weapon first; `firing_profile` needs a
> `donor_weapon` (+ `donor_variant` if one carrier should serve every slot) AND a `wdm_rule`.
> Test with `h1_port_test_map.py brute_mauler --stage`: dry default, fixes, `--balanced`, then
> `--armed grunt,jackal,elite` (implies balanced + god; Jackals ride the first dropship on
> a30); `--restore <level>`. NO ten-map rebuild: BATCHED with the SMG, BR, Carbine, Beam Rifle
> and Spike Rifle, on my go. When done: catalog entry, enhancer hand-off to the "Halo enhancer
> project" session, PORTING notes, memory, `python port_backup.py --game h1`, and what the
> Mauler taught added to the plan before A7 (the Brute Shot).

### The Brute Shot (wave A7), filled in

> Port the Brute Shot into Halo 1 (H1_PORT_PLAN.md, wave A, #A7). Source: Halo 3,
> `objects\weapons\support_low\brute_shot\brute_shot` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1", "A2" to "A5" and "A6: what
> the Mauler taught" first -- its last paragraph is written for THIS weapon), PORTING.md ("What
> ported actually means" steps 0-11 and 5b, closing checks 0-9, the Halo 1 sections -- the
> Spike Rifle (physical projectiles, blade melee) and the Mauler (shell-by-shell template
> traps, Halo 3 ammo pips, glow shapes) -- and "Balance" incl. the ARMED WDM RULE and THE
> HIT-EFFECT RULE) and memory h1-mauler-port, h1-spike-rifle-port, h1-armed-test-balanced-god,
> h1-hit-effect-rule, port-flashlight-sound-rule, h1-port-phase0, h1-weapon-into-map,
> halo-port-own-messages, h1-fmod-bank-sounds, port-findings-are-observations,
> shared-worktree-commits. `ports_h1/brute_mauler.py` is the example of a whole-magazine reload
> on a template that reloads otherwise, of Halo 3 pips and shaped glow; copy its shape into
> `ports_h1/brute_shot.py` and edit only that file (plus any shared tool you generalize).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave-A rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows. Candidates:
> provisional ROCKET LAUNCHER, alternatives the restored FUEL ROD and the FRAG GRENADE. First
> find the Brute Shot's DAMAGE: it is in the projectile's detonation (h3_weapon_values prints
> no impact damage) -- damage, radius, and how the grenade bounces / arms. Lay them side by
> side per value (damage direct AND splash with its radius, rate / fire recovery, magazine /
> carry, reload, error, velocity / gravity / range, aim assist, melee) with
> `h3_weapon_values.py` and `h1_role_compare.py` (a 'brute_shot' set; time to kill vs RL, Fuel
> Rod, frag grenade). Damage type against Halo 1's materials. I pick; record it in
> yardstick['pick'] / ['reason'] and PORTING. Then run step 4b (`port_field_audit.py --port
> brute_shot`), `h1_port_template_diff.py` and `port_sound_refs` BEFORE boot 1.
>
> Reserved: pickup messages 65/66; hud_msg_icons 36 (+ _r twin); hud_reticles 25 (+ _r,
> `reticle_thicken` 1); label `bs` taught to characters\cyborg from `rl`; sounds under
> `sound\weapons\brute_shot_port` (never under sound\sfx); weapon folder `weapons\brute shot`;
> catalog name `Brute Shot`.
>
> What the Brute Shot tests first: an explosive ARCING grenade with a bounce (Halo 1's
> projectile responses and detonation timer -- read the template projectile's detonation block
> first, the Spiker's trap); a 6-round whole-magazine reload; the blade melee (slice_melee);
> Halo 3's own ammo pips (`ammo_meter` art, read off its chud); glow (`fp_material_view --illum
> --texels` first); the hit-effect rule (0.3 s recovery = 3.3/s, under 3.5). Before the Armed
> boot: the enhancer's `hands` for the Brute Shot.
>
> Step 11: list Halo 1's carriers of the chosen donor weapon first (with their WDM, actv
> +0xC4); `firing_profile` needs a `donor_weapon` (+ `donor_variant` if the carriers' WDM
> disagree) AND a `wdm_rule`. Test with `h1_port_test_map.py brute_shot --stage` (god shield
> on every boot): dry default, fixes, `--balanced`, then `--armed grunt,jackal,elite` (implies
> balanced; Jackals ride the first dropship on a30); `--restore <level>`. NO ten-map rebuild:
> BATCHED with the SMG, BR, Carbine, Beam Rifle, Spike Rifle and Mauler, on my go. When done:
> catalog entry, enhancer hand-off to the "Halo enhancer project" session, PORTING notes,
> memory, `python port_backup.py --game h1`, and what the Brute Shot taught added to the plan
> before A8 (the Spartan Laser).

### The Spartan Laser (wave A8), filled in

> Port the Spartan Laser into Halo 1 (H1_PORT_PLAN.md, wave A, #A8). Source: Halo 3,
> `objects\weapons\support_high\spartan_laser\spartan_laser` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1", "A2" to "A6" and "A7: what
> the Brute Shot taught" first -- its last paragraph is written for THIS weapon), PORTING.md
> ("What ported actually means" steps 0-11 and 5b, closing checks 0-9, the Halo 1 sections --
> the Sentinel Beam (beam visual, heat), the Beam Rifle (heat + battery, glow), the Brute Shot
> (template-object traps, re-rooted world model, folded glow) -- and "Balance" incl. the ARMED
> WDM RULE and THE HIT-EFFECT RULE) and memory h1-brute-shot-port, h1-mauler-port,
> h1-beam-rifle-port, h1-armed-test-balanced-god, h1-hit-effect-rule,
> port-flashlight-sound-rule, h1-port-phase0, h1-weapon-into-map, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/beam_rifle.py` is the example of a battery / heat port on a template that is not
> its yardstick; `ports_h1/brute_shot.py` of template-object checks and of world-model
> re-rooting. Copy the nearer shape into `ports_h1/spartan_laser.py` and edit only that file
> (plus any shared tool you generalize).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave-A rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows. Candidates:
> provisional SNIPER RIFLE, alternatives the ROCKET LAUNCHER and the SENTINEL BEAM. First find
> what h3_weapon_values does not print: the laser's DAMAGE (the projectile's impact or
> detonation damage, its group), the CHARGE (the trigger's charging block: time, overcharge,
> what fires) and the BATTERY (shots per battery: which field). Lay them side by side per value
> (damage per shot and per second incl. the charge, battery, heat, zoom, range, aim assist,
> melee) with `h3_weapon_values.py` and `h1_role_compare.py` (a 'spartan_laser' set; time to
> kill vs Sniper, Rocket Launcher, Sentinel Beam). Damage type against Halo 1's materials. I
> pick; record it in yardstick['pick'] / ['reason'] and PORTING. Then run step 4b
> (`port_field_audit.py --port spartan_laser`), `h1_port_template_diff.py` and
> `port_sound_refs` BEFORE boot 1 -- and check the template OBJECT's widgets, attachments,
> contrail physics and firing-effect locations by hand (the Brute Shot's traps).
>
> Reserved: pickup messages 67/68; hud_msg_icons 37 (+ _r twin); hud_reticles 26 (+ _r,
> `reticle_thicken` 1); label `sl` taught to characters\cyborg from `rl`; sounds under
> `sound\weapons\spartan_laser_port` (never under sound\sfx); weapon folder `weapons\spartan
> laser`; catalog name `Spartan Laser`.
>
> What the Spartan Laser tests first: a CHARGE-UP shot (the Fuel Rod's charge lessons), a
> battery, a beam VISUAL (the Sentinel Beam's contrail lessons; contrail physics off), a 2.5x
> zoom (Halo 3's scope, `hud['scope']`, the standard procedure), Halo 3's own HUD art, glow
> (`fp_material_view --illum --texels` first; check the world model's root rotation), the
> hit-effect rule. Before the Armed boot: the enhancer's `hands` for the Spartan Laser.
>
> Step 11: list Halo 1's carriers of the chosen donor weapon first (with their WDM, actv
> +0xC4); `firing_profile` needs a `donor_weapon` (+ `donor_variant` if the carriers' WDM
> disagree) AND a `wdm_rule`. Test with `h1_port_test_map.py spartan_laser --stage` (god shield
> on every boot): dry default, fixes, `--balanced`, then `--armed grunt,jackal,elite` (implies
> balanced; a30's first dropship 3 Jackals / 3 Grunts / 2 Elites); `--restore <level>`. NO
> ten-map rebuild: BATCHED with the SMG, BR, Carbine, Beam Rifle, Spike Rifle, Mauler and Brute
> Shot, on my go. When done: catalog entry, enhancer hand-off to the "Halo enhancer project"
> session, PORTING notes, memory, `python port_backup.py --game h1`, and what the Spartan Laser
> taught added to the plan before A9 (the Gravity Hammer).

### The Gravity Hammer (wave A9), filled in

> Port the Gravity Hammer into Halo 1 (H1_PORT_PLAN.md, wave A, #A9). Source: Halo 3,
> `objects\weapons\melee\gravity_hammer\gravity_hammer` (H3EK).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1", "A2" to "A7" and "A8: what
> the Spartan Laser taught" first -- its last paragraph is written for THIS weapon), PORTING.md
> ("What ported actually means" steps 0-11 and 5b, closing checks 0-9, the Halo 1 sections --
> "enemy-only weapons made pickable" (the Energy Sword: no trigger, the `lunge`), the Spartan
> Laser (charge, AI rate of fire, MCC's HUD reticle drawing, `reticle_min_width`) -- and
> "Balance" incl. the ARMED WDM RULE and THE HIT-EFFECT RULE) and memory h1-spartan-laser-port,
> h1-brute-shot-port, h1-restored-ports-enhancer, halo-weapon-aging-energy,
> h1-armed-test-balanced-god, port-flashlight-sound-rule, h1-port-phase0, h1-weapon-into-map,
> halo-port-own-messages, h1-fmod-bank-sounds, port-findings-are-observations,
> shared-worktree-commits. `ports_h1/energy_sword.py` is the example of a melee weapon with an
> energy (age) charge per swing; `ports_h1/spartan_laser.py` of HUD and Armed-AI lessons. Copy the
> nearer shape into `ports_h1/gravity_hammer.py` and edit only that file (plus any shared tool
> you generalize).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me. Wave-A
> rule: DEFAULT = Halo 3's own numbers, BALANCED = the ratio rows. Candidates: provisional the
> restored ENERGY SWORD, alternatives any Halo 1 melee. First find what h3_weapon_values does
> not print: the hammer's OWN damage (its 1st / 3rd hit name the shared `smash_melee`; find the
> area damage effect, its radius and acceleration -- check every damage effect's `aoe spike`
> fields, the Spartan Laser's lesson), its energy per swing (Halo 3 ages it per swing) and its
> lunge. Lay them side by side per value (damage per swing and per second, energy, reach, aim
> assist) with `h3_weapon_values.py` and `h1_role_compare.py` (a 'gravity_hammer' set; time to
> kill vs the Energy Sword and the melee of the heavy weapons). I pick; record it in
> yardstick['pick'] / ['reason'] and PORTING. Then run step 4b, `h1_port_template_diff.py` and
> `port_sound_refs` BEFORE boot 1, and check the template OBJECT's widgets, attachments and
> effect locations by hand.
>
> Reserved: pickup messages 69/70; hud_msg_icons 38 (+ _r twin); hud_reticles 27 (+ _r; Halo 3
> strokes under 3 sheet px -> `reticle_min_width` 3, simulate first); label `gh` taught to
> characters\cyborg from `f`; sounds under `sound\weapons\gravity_hammer_port` (never under
> sound\sfx); weapon folder `weapons\gravity hammer`; catalog name `Gravity Hammer`.
>
> What the Gravity Hammer tests first: a melee weapon with ENERGY per swing (the sword's recipe),
> the AREA KNOCKBACK approximated (Halo 1 has none: a damage at the swing with instantaneous
> acceleration, the sword lunge's precedent), Halo 3's own HUD art, glow (`fp_material_view
> --illum --texels` first; check the world model's root rotation), the hit-effect rule. Before the
> Armed boot: the enhancer's `hands` for the hammer, and the melee-only weapon on units without a
> melee (the sword's stand-in swing, enhancer side).
>
> Step 11: list Halo 1's carriers of the chosen donor weapon first (with their WDM, actv
> +0xC4); `firing_profile` needs a `donor_weapon` (+ `donor_variant` if the carriers' WDM
> disagree) AND a `wdm_rule`. Test with `h1_port_test_map.py gravity_hammer --stage` (god shield
> on every boot): dry default, fixes, `--balanced`, then `--armed grunt,jackal,elite` (implies
> balanced; a30's first dropship 3 Jackals / 3 Grunts / 2 Elites); `--restore <level>`. NO
> ten-map rebuild: BATCHED with the SMG, BR, Carbine, Beam Rifle, Spike Rifle, Mauler, Brute Shot
> and Spartan Laser, on my go. When done: catalog entry, enhancer hand-off to the "Halo enhancer
> project" session, PORTING notes, memory, `python port_backup.py --game h1`, and what the
> Gravity Hammer taught added to the plan before wave B (the DMR pilot).

### The DMR pilot (wave B1), filled in

> Port the DMR into Halo 1 (H1_PORT_PLAN.md, wave B, #B1, the PILOT of the REACH route).
> Source: Halo Reach, `objects\weapons\rifle\dmr\dmr` (HREK); FP graph
> `objects\characters\spartans\fp\weapons\rifle\fp_dmr\fp_dmr`, FP arms
> `objects\characters\spartans\fp\fp.render_model`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE" incl. 0.1 capacity -- no 384 MiB cap --,
> "Pilot A1", "A2" (the scope recipe) to "A8", and "A9: what the Gravity Hammer taught" -- its
> last paragraph is written for THIS weapon -- and the wave-A batch record), PORTING.md ("What
> ported actually means" steps 0-11 and 5b, closing checks 0-9, the Halo 1 sections -- the
> Battle Rifle (zoom = the source scope baked into a Halo 1 mask), the Spartan Laser (MCC's
> reticle drawing, `reticle_min_width`) -- the Halo Reach sections (geometry: the Foundry
> route; "REACH STEP 9: the animations are COMPRESSED"; Reach textures, chud, sounds) and
> "Balance" incl. the ARMED WDM RULE, THE HIT-EFFECT RULE, the two-handed rule) and memory
> h1-gravity-hammer-port, h1-spartan-laser-port, h1-battle-rifle-port,
> h1-armed-test-balanced-god, h1-armed-wdm-rule, h1-armed-two-handed-rule, h1-hit-effect-rule,
> port-flashlight-sound-rule, h1-port-phase0, reach-port-foundry-render-model,
> halo-reach-support-scoping, halo-zoom-ui-reach-unwired, h1-weapon-into-map,
> halo-port-own-messages, h1-fmod-bank-sounds, port-findings-are-observations,
> shared-worktree-commits. `ports_h1/battle_rifle.py` is the nearest shape (a zoomed magazine
> semi-auto on the pistol template): copy it into `ports_h1/dmr.py` and edit only that file
> plus the shared tools you GENERALIZE FOR REACH (this pilot's job: every tool you extend
> must keep producing byte-identical output for the wave-A ports -- prove it as phase 0 did,
> with a SHA-1 snapshot of the files a --write run touches, before and after).
>
> START WITH STEP 4a, before any tag number is written: the yardstick, decided WITH me.
> Wave rule so far: DEFAULT = the source game's own numbers, BALANCED = the ratio rows (ask
> me whether wave B keeps it). Candidates: provisional PISTOL (semi-auto magazine 15, 3x zoom,
> near-instant bullet: the magnum's role), alternative SNIPER RIFLE, no direct yardstick.
> Lay them side by side per value (damage per round AND per second, rate / fire recovery,
> magazine / carry, reload, error / bloom, velocity / range, zoom, aim assist, melee) and
> the time to kill (h1_role_compare.py, a 'dmr' set vs Pistol, Sniper Rifle and the BR as a
> port peer). The Halo 3 side tool is h3_weapon_values.py: make its Reach equivalent (HREK
> `tool export-tag-to-xml`, cwd = the kit, absolute paths) or generalize it. Damage type
> against Halo 1's materials. I pick; record it in yardstick['pick'] / ['reason'] and
> PORTING. Then step 4b, `h1_port_template_diff.py` and `port_sound_refs` BEFORE boot 1.
>
> THE ROUTE (the pilot's real question -- lay the options out for me before building):
> - GEOMETRY: Reach render model -> JMS for HCEEK `tool model` (world + FP). Candidates:
>   h4_rm.load / the Halo 3 converters (h3_rm_to_jms) on Reach's render_model, Foundry
>   (Blender on F:) import + JMS export, `tool export-render-model-mesh` (reach_donor_mesh.py's
>   .x reader). Check the world model's root rotation (Reach models can be tilted, as Halo 3's
>   Brute Shot) and its `primary trigger` marker (Armed fires from it).
> - FP ANIMATIONS, three candidates, side by side with what each costs:
>   (a) a RETARGET of Reach's own fp_dmr if Reach's FP arms match Halo 1's (Halo 3's do --
>       compare `spartans\fp\fp.render_model` nodes / bind poses with H1's cyborg fp as the
>       wave-A finding did; Reach graphs are COMPRESSED: Foundry decodes them, PORTING
>       "REACH STEP 9");
>   (b) the PROVEN Halo 3 retarget driving the DMR mesh with Halo 3's Battle Rifle FP
>       animations (h1_fp_retarget.py; the BR already runs on it) -- a different rifle's
>       motion;
>   (c) the plan's original SAW route: the mesh on a Halo 1 donor's skeleton, the donor's
>       animations retimed.
>   Prefer the most faithful route that the pilot can PROVE; record what the others would
>   need (wave B's next six ports inherit the choice).
> - TEXTURES / SHADERS: Reach's bitmaps decoded (h3_hud_art.decode or reach_saw_textures.py;
>   check the chunk layout), multipurpose map R = specular mask, G = self-illum (Halo 1 needs
>   it or the gun renders white).
> - SOUNDS: Reach's FMOD bank `haloreach\fmod\pc\sfx.fsb` (+ .info) -- generalize
>   h1_port_sounds.py's Halo 3 source (H3_FSB) to a per-config source game.
> - HUD: Reach's chud scope through h1_h3_scope (Reach widget reading: h4_reach_scope /
>   reach_meter_art), Halo 1's outside-the-lens blur kept; reticle strokes >= 3 sheet px
>   (`reticle_min_width`, simulate first); ammo readout for 15 rounds.
>
> Reserved: pickup messages 71/72; hud_msg_icons 39 (+ _r twin); hud_reticles 28 (+ _r);
> label `dm` taught to characters\cyborg from `ar`; sounds under `sound\weapons\dmr_port`
> (never under sound\sfx); weapon folder `weapons\dmr`; catalog name `DMR`.
>
> Step 11: `dm` has no carrier: list Halo 1's carriers of the chosen donor weapon first (with
> their WDM, actv +0xC4, and their actor FLAGS -- A9's trap); `firing_profile` (Reach's
> ai\generic DMR entry on m10 is verified) needs a `donor_weapon` (+ `donor_variant` if the
> carriers' WDM disagree) AND a `wdm_rule`. Test with `h1_port_test_map.py dmr --stage` (god
> shield on every boot): dry default, fixes, `--balanced`, then `--armed grunt,jackal,elite`
> (implies balanced; a30's first dropship 3 Jackals / 3 Grunts / 2 Elites);
> `--restore <level>`. The ten-map rebuild is BATCHED again (wave B, on my go). When done:
> catalog entry, enhancer hand-off to the "Halo enhancer project" session, PORTING notes
> (a "Halo 1: the DMR, the Reach pilot" section), memory, `python port_backup.py --game h1`,
> and "B1: what the DMR taught" in the plan -- the Reach recipe the next six inherit -- plus
> the B2 (Needle Rifle) prompt.

### The Needle Rifle (wave B2), filled in

> Port the Needle Rifle into Halo 1 (H1_PORT_PLAN.md, wave B, #B2). Source: Halo Reach,
> `objects\weapons\rifle\needle_rifle\needle_rifle` (HREK); FP graph
> `objects\characters\spartans\fp\weapons\rifle\fp_needle_rifle\fp_needle_rifle`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1" to "A9" -- A5 (the Spike
> Rifle: stuck projectile, glow spots) matters most here -- and "B1: what the DMR taught", the
> REACH RECIPE: `reach:` paths, `bank: 'haloreach'`, `h3_weapon_values.py --kit reach`, route (a)
> Reach's own FP graph with the DMR's drop_nodes / view_offset), PORTING.md ("What ported
> actually means" steps 0-11 and 5b, closing checks 0-10 incl. THE MUZZLE-FLASH RULE, the Halo 1
> sections -- the DMR's "Reach pilot" first, the Spike Rifle, the Beam Rifle's glow --, "Balance"
> incl. the ARMED WDM RULE, THE HIT-EFFECT RULE, the two-handed rule) and memory
> port-muzzle-flash-rule, h1-spike-rifle-port, h1-armed-test-balanced-god, h1-armed-wdm-rule,
> h1-armed-two-handed-rule, h1-hit-effect-rule, port-flashlight-sound-rule, h1-port-phase0,
> halo-port-own-messages, h1-fmod-bank-sounds, port-findings-are-observations,
> shared-worktree-commits. `ports_h1/dmr.py` is the nearest shape for the Reach plumbing; the
> Spike Rifle's (`brute_spiker.py`) for the needle itself. Copy into `ports_h1/needle_rifle.py`
> and edit only that file plus shared tools you generalize (prove byte-identical output for the
> built ports with `port_sha_snapshot.py`, and restore the kit from a backup after).
>
> START WITH STEP 4a, with me: candidates Needler (provisional), Pistol, Sniper Rifle; DEFAULT
> = Reach's own numbers, BALANCED = the ratio rows. Reach (2026-10-10): 6 a needle (`needle`
> group) at 4/s (0.25 s recovery, semi-auto), 21 (63 / 105), error 0.15 -> 2, one 2x zoom, 1500
> wu/s, range 250, aim 2.25/25 5/25; the needler 6 at 8 -> 12/s, 24 (72 / 120), 11 wu/s homing,
> range 26. THE SUPERCOMBINE: read Reach's three shard damage effects (impact, super detonation,
> attached super detonation) and the projectile's super-detonation count against Halo 1's needle
> (impact 0, `detonation damage` 10, the `explosion` supercombine) before the ratio table; show
> the time to kill with and without it (h1_role_compare `needle_rifle` set vs Needler, Pistol,
> Sniper and the DMR as a port peer). Then 4b, the template diff, port_sound_refs and the
> muzzle-flash comparison BEFORE boot 1.
>
> Reserved: pickup messages 73/74; hud_msg_icons 40 (+ _r); hud_reticles 29 (+ _r); label `nr`
> taught to characters\cyborg from `pr`; sounds under `sound\weapons\needle_rifle_port`; weapon
> folder `weapons\needle rifle`; catalog name `Needle Rifle`.
>
> Step 11: `nr` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Reach's ai\generic Needle Rifle entry) with `donor_weapon` (+ `donor_variant`)
> and a `wdm_rule`; the enhancer session sets `hands` before the Armed boot. Tests:
> `h1_port_test_map.py needle_rifle --stage` (dry default), fixes, `--balanced`, `--armed
> grunt,jackal,elite`; `--restore <level>`. The ten-map rebuild stays BATCHED (wave B, my go).
> When done: catalog entry, enhancer hand-off, PORTING section, memory, `python port_backup.py
> --game h1`, "B2: what the Needle Rifle taught" and the B3 (Plasma Repeater) prompt.

### The Plasma Repeater (wave B3), filled in

> Port the Plasma Repeater into Halo 1 (H1_PORT_PLAN.md, wave B, #B3). Source: Halo Reach,
> `objects\weapons\rifle\plasma_repeater\plasma_repeater` (HREK); FP graph
> `objects\characters\spartans\fp\weapons\rifle\fp_plasma_repeater\fp_plasma_repeater`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1" to "A9" -- A4 (the Beam Rifle:
> heat + battery on a tapped weapon, a template that is not the yardstick, glow) matters most here
> -- "B1: what the DMR taught" (the REACH RECIPE) and "B2: what the Needle Rifle taught" (scope /
> glyph / meter-shader / replacement-animation recipes, source-screenshot rules)), PORTING.md
> ("What ported actually means" steps 0-11 and 5b, closing checks 0-10, the Halo 1 sections -- the
> Needle Rifle and the DMR first, the Beam Rifle and the Sentinel Beam for heat --, "Balance" incl.
> the ARMED WDM RULE, THE HIT-EFFECT RULE (a 15/s weapon), the two-handed rule) and memory
> h1-needle-rifle-port, h1-dmr-reach-pilot, h1-beam-rifle-port, h1-coloured-scope-glyphs,
> h1-armed-test-balanced-god, h1-armed-wdm-rule, h1-armed-two-handed-rule, h1-hit-effect-rule,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/needle_rifle.py` is the nearest shape for the Reach plumbing; `beam_rifle.py` and
> `sentinel_beam.py` for heat and battery. Copy into `ports_h1/plasma_repeater.py` and edit only
> that file plus shared tools you generalize (prove byte-identical output for the built ports with
> `port_sha_snapshot.py`, and restore the kit from a backup after).
>
> START WITH STEP 4a, with me: candidates Plasma Rifle (provisional; Reach has one too) and Plasma
> Pistol; DEFAULT = Reach's own numbers, BALANCED = the ratio rows. Reach (2026-10-11): repeater
> 15 -> 3 rounds/s (falls with heat), recovery 0.05, battery 0.005 a round, error 0.4 -> 3, 25 -> 35
> wu/s, range 100, 5.83 -> 7 `plasma_fast`, aim 5/15 10/20; Reach's plasma rifle 6 -> 9/s, heat
> 0.15 a round, loss 0.85 / 0.35, battery 0.0025, 25 wu/s, range 40, 10 `plasma_slow`. FIND WHERE THE
> REPEATER'S HEAT LIVES (heat per round reads 0, loss 0.033/s, no recovery threshold) and how its
> rate falls with heat, and how Reach's MANUAL VENT works, before the ratio table -- Halo 1 has one
> heat loss and no manual vent (approximate it in both versions and record what it lacks). Show
> the time to kill with heat (`heat_sim`) vs the Plasma Rifle, AR, Needler. Damage group
> `plasma_fast` vs Halo 1's plasma materials. Then 4b, the template diff, port_sound_refs (+ the
> projectile's own sound fields by hand) and the muzzle-flash comparison BEFORE boot 1. Any zoom /
> HUD art: size it from a Reach SCREENSHOT (`h1_h3_scope --fit`), ask me for one.
>
> Reserved: pickup messages 75/76; hud_msg_icons 41 (+ _r); hud_reticles 30 (+ _r; 46+ for any
> zoom glyphs, after the Needle Rifle's 44/45); label `rp` taught to characters\cyborg from `pr`;
> sounds under `sound\weapons\plasma_repeater_port`; weapon folder `weapons\plasma repeater`;
> catalog name `Plasma Repeater`.
>
> Step 11: `rp` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Reach's ai\generic Plasma Repeater entry) with `donor_weapon` (+
> `donor_variant`) and a `wdm_rule`; the enhancer session sets `hands` (and cards) before the Armed
> boot. Tests: `h1_port_test_map.py plasma_repeater --stage` (dry default), fixes, `--balanced`,
> `--armed grunt,jackal,elite`; `--restore <level>`. The ten-map rebuild stays BATCHED (wave B, my
> go). When done: catalog entry, enhancer hand-off, PORTING section, memory, `python port_backup.py
> --game h1`, "B3: what the Plasma Repeater taught" and the B4 (Grenade Launcher) prompt.

### The Grenade Launcher (wave B4), filled in

> Port the Grenade Launcher into Halo 1 (H1_PORT_PLAN.md, wave B, #B4). Source: Halo Reach,
> `objects\weapons\rifle\grenade_launcher\grenade_launcher` (HREK); FP graph
> `objects\characters\spartans\fp\weapons\rifle\fp_grenade_launcher\fp_grenade_launcher`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1" to "A9" -- A7 (the Brute Shot:
> an explosive grenade on a rocket template, the explosion chain, template-object traps) matters
> most here -- "B1: what the DMR taught" (the REACH RECIPE), "B2: what the Needle Rifle taught"
> and "B3: what the Plasma Repeater taught" (measure the engine first, approximations recorded,
> ground point, runtime trigger rates)), PORTING.md ("What ported actually means" steps 0-11 and
> 5b, closing checks 0-10, the Halo 1 sections -- the Plasma Repeater, the Needle Rifle and the
> DMR first, the Brute Shot for the explosion --, "Balance" incl. the ARMED WDM RULE, THE
> HIT-EFFECT RULE, the two-handed rule) and memory h1-plasma-repeater-port, h1-needle-rifle-port,
> h1-dmr-reach-pilot, h1-brute-shot-port, h1-armed-test-balanced-god, h1-armed-wdm-rule,
> h1-armed-two-handed-rule, h1-hit-effect-rule, port-muzzle-flash-rule, port-flashlight-sound-rule,
> h1-port-phase0, halo-port-own-messages, h1-fmod-bank-sounds, port-findings-are-observations,
> shared-worktree-commits. `ports_h1/plasma_repeater.py` / `needle_rifle.py` are the nearest shape
> for the Reach plumbing; `brute_shot.py` for the grenade and its explosion. Copy into
> `ports_h1/grenade_launcher.py` and edit only that file plus shared tools you generalize (prove
> byte-identical output for the built ports with `port_tool_proof.py`, and restore the kit from a
> backup after).
>
> START WITH STEP 4a, with me: candidates Rocket Launcher (provisional; Reach has one), Frag
> Grenade, Fuel Rod; DEFAULT = Reach's own numbers, BALANCED = the ratio rows. Reach (2026-10-12):
> 1 loaded / 8 initial / 16 max, reloads 1, fire recovery 0.5, error 0 -> 0.4 (minimum 0.15),
> 12.5 -> 7.5 wu/s, gravity 0.7, range 100, impact 25 `collision`; Reach's rocket launcher 2 / 4 /
> 8, recovery 0.8, 8 -> 16 wu/s, 200 `collision`. READ THE GRENADE'S DETONATION (area damage,
> radii, the bounce / timer / impact rules) and Reach's HOLD-TO-DETONATE + EMP alt fire before
> the ratio table -- Halo 1 has neither remote detonation nor EMP (approximate with me, record
> what is lost). Show the time to kill (h1_role_compare) vs RL, Fuel Rod, the Brute Shot port.
> Then 4b, the template diff, port_sound_refs (+ the projectile's own sound fields by hand) and
> the muzzle-flash comparison BEFORE boot 1. Any zoom / HUD art: size it from a Reach SCREENSHOT,
> ask me for one. The model gets `'ground_point': 'auto'`.
>
> Reserved: pickup messages 77/78; hud_msg_icons 42 (+ _r); hud_reticles 31 (+ _r; 46+ for any
> zoom glyphs); label `gl` taught to characters\cyborg from `sg`; sounds under
> `sound\weapons\grenade_launcher_port`; weapon folder `weapons\grenade launcher`; catalog name
> `Grenade Launcher`.
>
> Step 11: `gl` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Reach's ai\generic Grenade Launcher entry) with `donor_weapon` (+
> `donor_variant`), a `wdm_rule` and a `balanced_set` (THE BALANCED DROP RULE: drop loaded / ammo
> by the ratio, the source values from the MAP); the enhancer session sets `hands` (and cards) before the
> Armed boot. Tests: `h1_port_test_map.py grenade_launcher --stage` (dry default), fixes,
> `--balanced`, `--armed grunt,jackal,elite`; `--restore <level>`. The ten-map rebuild stays
> BATCHED (wave B, my go). When done: catalog entry, enhancer hand-off, PORTING section, memory,
> `python port_backup.py --game h1`, "B4: what the Grenade Launcher taught" and the B5
> (Concussion Rifle) prompt.

### The Concussion Rifle (wave B5), filled in -- PARALLEL with B7

> PARALLEL: another port session (B7, the Focus Rifle) runs at the same time on the same
> kit. Read H1_PORT_PLAN.md "Running two ports in parallel" first and follow its rules. Your
> test level is a30 -- pass `--level a30` on every `h1_port_test_map.py` run and restore with
> `h1_port_test_map.py concussion_rifle --restore a30`. Extra HUD sequences: hud_reticles
> 46-47 only (not "46+"). If a script says `kit lock: WAITING`, let it wait (the other
> session is in a shared step); never `kit_lock.py release --force` a lock whose holder is
> running. Do NOT write the next weapon's prompt (ignore "the B6 (Plasma Launcher) prompt"
> below): write "B5: what the Concussion Rifle taught" and tell me you are done.
>
> Port the Concussion Rifle into Halo 1 (H1_PORT_PLAN.md, wave B, #B5). Source: Halo Reach,
> `objects\weapons\rifle\concussion_rifle\concussion_rifle` (HREK); FP graph
> `objects\characters\spartans\fp\weapons\rifle\fp_concussion_rifle\fp_concussion_rifle`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Phase 0: DONE", "Pilot A1" to "A9" -- A7 (the Brute Shot:
> an explosive projectile on a rocket template, minimum velocity DETONATES) and A9 (the Gravity
> Hammer: knockback is TUNED IN GAME) matter most here -- "B1: what the DMR taught" (the REACH
> RECIPE), "B2", "B3" and "B4: what the Grenade Launcher taught" (the projectile probe, a final
> velocity is a speed floor, the frag's per-material detonation effects replace the explosion,
> particle sprites only from stock sheets, Triggers rows need index 'all')), PORTING.md ("What
> ported actually means" steps 0-11 and 5b, closing checks 0-10, the Halo 1 sections -- the Grenade
> Launcher, the Plasma Repeater, the Needle Rifle and the DMR first, the Brute Shot and the Gravity
> Hammer for the blast --, "Balance" incl. the ARMED WDM RULE, THE HIT-EFFECT RULE, the two-handed
> rule) and memory h1-grenade-launcher-port, h1-plasma-repeater-port, h1-needle-rifle-port,
> h1-dmr-reach-pilot, h1-brute-shot-port, h1-gravity-hammer-port, h1-reticle-supersample,
> h1-armed-test-balanced-god, h1-armed-wdm-rule, h1-armed-two-handed-rule, h1-armed-balanced-drop-rule,
> h1-hit-effect-rule, port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0,
> halo-port-own-messages, h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/grenade_launcher.py` / `plasma_repeater.py` are the nearest shape for the Reach plumbing;
> `brute_shot.py` for an explosive bolt. Copy into `ports_h1/concussion_rifle.py` and edit only that
> file plus shared tools you generalize (prove byte-identical output for the built ports with
> `port_tool_proof.py`, and restore the kit from a backup after).
>
> START WITH STEP 4a, with me: candidates the restored Fuel Rod (provisional; Reach's fuel rod is a
> 5-round magazine weapon too), Rocket Launcher, Plasma Grenade; DEFAULT = Reach's own numbers,
> BALANCED = the ratio rows. Reach (2026-10-12): 6 loaded / 18 initial / 30 max, reloads 6 (100 fr
> both reloads), fire recovery 0.333, error 0.15 minimum / 0.4, no zoom, aim 4/15 8/15; the bolt
> `concussion_rifle_grenade`: impact 21.5 `collision` + DETONATION 0..21.5 over 1 -> 2 wu (core 0.8,
> `plasma_fast`, instantaneous acceleration 2.5 = the KNOCKBACK), minimum velocity 11, 12 -> 16 wu/s,
> gravity 0.25, range 100; Reach's fuel rod 5 / 20 / 30, recovery 0.4, 100 impact + 0..60
> (`explosion_large`). READ THE KNOCKBACK (the hammer's tuned blast is the Halo 1 reference) and the
> bolt's flight against Halo 1's speed rule (h1_projectile_probe if it matters) before the ratio
> table. Show the time to kill (h1_role_compare) vs Fuel Rod, RL, Plasma Rifle. Then 4b, the
> template diff (incl. the template projectile's material DETONATION effects), port_sound_refs (+
> the projectile's own sound fields by hand) and the muzzle-flash comparison BEFORE boot 1. Any
> zoom / HUD art: size it from a Reach SCREENSHOT, ask me for one (the crosshair: the supersample
> recipe). The model gets `'ground_point': 'auto'`.
>
> Reserved: pickup messages 79/80; hud_msg_icons 43 (+ _r); hud_reticles 32 (+ _r; 46+ for any
> zoom glyphs); label `cr` taught to characters\cyborg from `pr`; sounds under
> `sound\weapons\concussion_rifle_port`; weapon folder `weapons\concussion rifle`; catalog name
> `Concussion Rifle`.
>
> Step 11: `cr` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Reach's ai\generic Concussion Rifle entry) with `donor_weapon` (+
> `donor_variant`), a `wdm_rule` and a `balanced_set` (THE BALANCED DROP RULE, the source values
> from the MAP); hand off to the "Halo enhancer project" session (hands, cards, `trigger_index` if
> a second trigger) before the Armed boot. Tests: `h1_port_test_map.py concussion_rifle --stage` (dry
> default), fixes, `--balanced`, `--armed grunt,jackal,elite`; `--restore <level>`. The ten-map
> rebuild stays BATCHED (wave B, my go). When done: catalog entry, enhancer hand-off, PORTING
> section, memory, `python port_backup.py --game h1`, "B5: what the Concussion Rifle taught" and
> the B6 (Plasma Launcher) prompt.

### The Focus Rifle (wave B7), filled in -- PARALLEL with B5

> PARALLEL: another port session (B5, the Concussion Rifle) runs at the same time on the same
> kit. Read H1_PORT_PLAN.md "Running two ports in parallel" first and follow its rules. Your
> test level is b30 -- pass `--level b30` on every `h1_port_test_map.py` run and restore with
> `h1_port_test_map.py focus_rifle --restore b30`. Extra HUD sequences: hud_reticles 48-51
> only. If a script says `kit lock: WAITING`, let it wait (the other session is in a shared
> step); never `kit_lock.py release --force` a lock whose holder is running. Do NOT write the
> next weapon's prompt: write "B7: what the Focus Rifle taught" and tell me you are done.
>
> Port the Focus Rifle into Halo 1 (H1_PORT_PLAN.md, wave B, #B7). Source: Halo Reach,
> `objects\weapons\rifle\focus_rifle\focus_rifle` (HREK); FP graph
> `objects\characters\spartans\fp\weapons\rifle\fp_focus_rifle\fp_focus_rifle`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE",
> "Pilot A1" to "A9" -- A4 (the Beam Rifle: heat + battery, a scope, a template that is not the
> yardstick) and A8 (the Spartan Laser: a beam visual baked from the source, MCC's reticle
> drawing) matter most here -- "B1: what the DMR taught" (the REACH RECIPE) to "B4"),
> PORTING.md ("What ported actually means" steps 0-11 and 5b, closing checks 0-10, the Halo 1
> sections -- the Sentinel Beam (a continuous beam on heat + battery: the 15/s rate cap, the
> camera-facing contrail seen end-on, first-person offset, the hum on a held trigger), the Beam
> Rifle, the Spartan Laser, the DMR and the Plasma Repeater (runtime trigger rates) -- the Halo 4
> kit's FOCUS RIFLE records (the same Reach weapon, ported INTO Halo 4: Reach's scope read from
> `ui\chud\focus_rifle`, the beam look, `overheated` as a still hold), and "Balance" incl. the
> ARMED WDM RULE, THE HIT-EFFECT RULE (a 15/s beam), the two-handed rule, the balanced drop rule)
> and memory h1-plasma-repeater-port, h1-beam-rifle-port, h1-spartan-laser-port,
> h1-pickable-sword-fuelrod (the Sentinel Beam), h1-dmr-reach-pilot, h1-needle-rifle-port,
> h4-port-kit, h1-reticle-supersample, h1-coloured-scope-glyphs, h1-armed-test-balanced-god,
> h1-armed-wdm-rule, h1-armed-two-handed-rule, h1-armed-balanced-drop-rule, h1-hit-effect-rule,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/plasma_repeater.py` / `needle_rifle.py` are the nearest shape for the Reach
> plumbing, `sentinel_beam.py` for the beam on heat + battery, `beam_rifle.py` for the scope.
> Copy into `ports_h1/focus_rifle.py` and edit only that file plus shared tools you generalize
> (the parallel rules: small change, narrowed proof with `port_tool_proof.py`, commit at once).
>
> START WITH STEP 4a, with me: candidates the Plasma Rifle (provisional: heat + battery, both
> games), the Sniper Rifle (the role: a scoped long-range weapon) and the Plasma Pistol; the
> restored Sentinel Beam is the step-5b role peer, not a yardstick (its Halo 1 numbers are
> derived, and Reach has none). DEFAULT = Reach's own numbers, BALANCED = the ratio rows. Read
> Reach's focus rifle first with `h3_weapon_values.py --kit reach` / `reach_tag_fields.py`: the
> beam's damage per round and its group, the rate (the tag says ~30/s: Halo 1 fires a held
> trigger at most 15/s -- the Sentinel Beam and SMG observation; measure, and keep per-SECOND
> damage), heat per round / loss / thresholds, battery per round, the zoom levels, range, aim
> assist. Lay the candidates side by side per value and the time to kill (h1_role_compare
> 'focus_rifle' set vs Plasma Rifle, Sniper Rifle, the Sentinel Beam and the Beam Rifle port),
> with a sustained-fire table (heat DRAINS while firing -- corrected 2026-10-13: the B7 session's
> 'cools only while not firing' was wrong; Halo 2 / 3 / ODST / Reach / 4 drain). Damage group vs Halo 1's
> materials. I pick; record it in yardstick['pick'] / ['reason'] and PORTING. Then 4b, the
> template diff, port_sound_refs and the muzzle-flash comparison BEFORE boot 1. The scope /
> HUD art: size it from a Reach SCREENSHOT (`h1_h3_scope --fit`), ask me for one; the crosshair:
> the supersample recipe. The model gets `'ground_point': 'auto'`.
>
> Reserved: pickup messages 83/84; hud_msg_icons 45 (+ _r); hud_reticles 34 (+ _r; zoom glyphs
> 48-51); label `fo` taught to characters\cyborg from `sr`; sounds under
> `sound\weapons\focus_rifle_port`; weapon folder `weapons\focus rifle`; catalog name
> `Focus Rifle`.
>
> What the Focus Rifle tests first on the Reach route: a CONTINUOUS BEAM on heat + battery (the
> Sentinel Beam's lessons: tick-quantised rate, a visible beam from the first-person muzzle, the
> held-trigger hum, `overheated` hold), two scope levels with Reach's own scope art, the beam's
> look from Reach (the Spartan Laser's baked-beam route if Reach's beam cannot be drawn by Halo 1
> as is), glow (`fp_material_view --illum --texels` first).
>
> Step 11: `fo` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Reach's ai\generic Focus Rifle entry on m10 is verified) with `donor_weapon`
> (+ `donor_variant`), a `wdm_rule` and a `balanced_set`; hand off to the "Halo enhancer
> project" session (hands, cards, heat/battery card donors) before the Armed boot. Tests:
> `h1_port_test_map.py focus_rifle --level b30 --stage` (dry default), fixes, `--balanced`,
> `--armed grunt,jackal,elite`; `h1_port_test_map.py focus_rifle --restore b30`. The ten-map
> rebuild stays BATCHED (wave B, my go). When done: catalog entry, enhancer hand-off, PORTING
> section, memory, `python port_backup.py --game h1`, and "B7: what the Focus Rifle taught".

### The Plasma Launcher (wave B6), filled in -- the last of wave B, PARALLEL with C1

> PARALLEL: another port session (C1, the Storm Rifle -- the Halo 4 pilot) runs at the same time
> on the same kit. Read H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status
> and "Hardened after pair 1": `kit_commit.py` for every commit, `--commit` on the record writers)
> and follow its rules. Your test level is a30 -- pass `--level a30` on
> every `h1_port_test_map.py` run and restore with `h1_port_test_map.py plasma_launcher --restore
> a30`. Extra HUD sequences: hud_reticles 52-53 and 58-59 only (54-57 are C1's). If a script says `kit lock: WAITING`, let it
> wait. Do NOT write the next weapon's prompt: write "B6: what the Plasma Launcher taught" and tell
> me you are done.
>
> Port the Plasma Launcher into Halo 1 (H1_PORT_PLAN.md, wave B, #B6). Source: Halo Reach,
> `objects\weapons\support_high\plasma_launcher\plasma_launcher` (HREK); FP graph under
> `objects\characters\spartans\fp\weapons\support_high\` (find its fp_plasma_launcher graph).
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE", "Pilot
> A1" to "A9" -- A5 (the Spike Rifle: a STUCK projectile, the needle recipe), A7 (the Brute Shot:
> the explosion chain) and A8 (the Spartan Laser: a one-trigger CHARGE) matter most here -- "B1"
> (the REACH RECIPE) to "B4" (the Grenade Launcher: the CHARGED PAIR of triggers, the projectile
> probe) and "B5: what the Concussion Rifle taught" (written for THIS weapon: recolouring a
> borrowed Covenant look in its five hidden places, a zero that means UNSET, minimum velocity
> detonates) and "B7"), PORTING.md ("What ported actually means" steps 0-11 and 5b, closing checks
> 0-10, the Halo 1 sections -- the Concussion Rifle, the Grenade Launcher, the Spartan Laser and the
> Spike Rifle first --, "Balance" incl. the ARMED WDM RULE, THE HIT-EFFECT RULE, the two-handed
> rule, the balanced drop rule) and memory h1-concussion-rifle-port, h1-grenade-launcher-port,
> h1-focus-rifle-port, h1-spartan-laser-port, h1-spike-rifle-port, h1-plasma-repeater-port,
> h1-dmr-reach-pilot, h1-parallel-ports, h1-armed-test-balanced-god, h1-armed-wdm-rule,
> h1-armed-two-handed-rule, h1-armed-balanced-drop-rule, h1-hit-effect-rule,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/concussion_rifle.py` / `grenade_launcher.py` are the nearest shape (Reach plumbing, a
> Covenant explosive, a charged pair); copy into `ports_h1/plasma_launcher.py` and edit only that
> file plus shared tools you generalize (small change, narrowed proof, commit at once).
>
> START WITH STEP 4a, with me: candidates the restored Fuel Rod (provisional: Halo 1's own
> charge-to-fire explosive plasma), the Plasma Grenade (the sticky plasma explosive) and the
> Rocket Launcher (the anti-vehicle role; Reach's launcher locks on); DEFAULT = Reach's own
> numbers, BALANCED = the ratio rows. FIRST read what h3_weapon_values (--kit reach) /
> reach_tag_fields do not print: the CHARGE (how holding fires 1 to 4 bolts -- charge levels,
> times, what each level fires), the LOCK-ON (Reach's tracking: lock time, range, the bolt's
> guidance), the STICKING (does a bolt attach to a target / surface, its fuse), the bolt's
> detonation (area damage, radii, group) and the battery / heat model (no magazine). Halo 1 has
> no multi-bolt charge, no lock-on and no lock indicator: lay out the approximations with me
> before any number (e.g. the Grenade Launcher's CHARGED PAIR -- tap = one bolt, charged
> release = a volley as projectiles per shot; lock-on = strong projectile guidance through the
> needler's homing; sticking = the Spike Rifle's stuck-projectile recipe) and record what each
> does not reproduce. Show the time to kill (h1_role_compare 'plasma_launcher' set vs Fuel Rod,
> Rocket Launcher, the Brute Shot and Concussion Rifle ports). Then 4b, the template diff (incl.
> the template projectile's material DETONATION effects and the five Covenant-look places),
> port_sound_refs (+ the projectile's own sound fields by hand) and the muzzle-flash comparison
> BEFORE boot 1. HUD art (a lock / charge display, if any): size it from a Reach SCREENSHOT, ask
> me for one; the crosshair: the supersample recipe. The model gets `'ground_point': 'auto'`.
>
> Reserved: pickup messages 81/82; hud_msg_icons 44 (+ _r); hud_reticles 33 (+ _r; extras 52-53, 58-59);
> label `pl` taught to characters\cyborg from `rl`; sounds under `sound\weapons\plasma_launcher_port`;
> weapon folder `weapons\plasma launcher`; catalog name `Plasma Launcher`.
>
> Step 11: `pl` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Reach's ai\generic Plasma Launcher entry on m10 is verified) with
> `donor_weapon` (+ `donor_variant`), a `wdm_rule` and a `balanced_set` (a zero on one side: no
> row); the enhancer session writes its keys (hands, cards, `trigger_index` for a second trigger)
> through port_catalog_keys.py before the Armed boot. Tests: `h1_port_test_map.py plasma_launcher
> --level a30 --stage` (dry default), fixes, `--balanced`, `--armed grunt,jackal,elite`;
> `h1_port_test_map.py plasma_launcher --restore a30`. When done: catalog entry, enhancer
> hand-off, PORTING section, memory, `python port_backup.py --game h1`, "B6: what the Plasma
> Launcher taught". Wave B then closes with the wave check (`port_tool_proof.py --full --rev
> d096b49`) and the batched ten-map rebuild -- both on my go, not in this session.

### The Storm Rifle pilot (wave C1), filled in -- PARALLEL with B6

> PARALLEL: another port session (B6, the Plasma Launcher) runs at the same time on the same kit.
> Read H1_PORT_PLAN.md "Running two ports in parallel" first (incl. "Hardened after pair 1":
> `kit_commit.py` for every commit, `--commit` on the record writers, the opt-in `--with-busy`
> proof) and follow its rules. Your test level is b30 -- pass `--level b30` on every
> `h1_port_test_map.py` run and restore with `h1_port_test_map.py storm_rifle --restore b30`.
> Extra HUD sequences: hud_reticles 54-57 only. If a script says `kit lock: WAITING`, let it wait;
> never `kit_lock.py release --force` a lock whose holder is running. Do NOT write the next
> weapon's prompt: write "C1: what the Storm Rifle taught" (the HALO 4 RECIPE the next eight
> inherit) and tell me you are done.
>
> Port the Storm Rifle into Halo 1 (H1_PORT_PLAN.md, wave C, #C1, the PILOT of the HALO 4 route).
> Source: Halo 4, `objects\weapons\rifle\storm_assault_carbine\storm_assault_carbine` (H4EK); FP
> graph `objects\characters\storm_fp\weapons\rifle\fp_assault_carbine\storm_fp_assault_carbine`;
> FP arms `objects\characters\storm_fp\storm_fp.render_model`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE", "Pilot
> A1" to "A9", "B1: what the DMR taught" -- the REACH PILOT, the model for this one: a new source
> game added to the SAME config pipeline as `reach:` paths -- to "B7"; B3 (the Plasma Repeater:
> heat on a Covenant automatic, Reach's analogue of this weapon) and B7 (the Focus Rifle: measured
> rates, heat display) matter most), PORTING.md ("What ported actually means" steps 0-11 and 5b,
> closing checks 0-10, the Halo 1 sections -- the DMR and the Plasma Repeater first --, the Halo 1
> SAW sections (the only Halo 4 -> Halo 1 port so far: saw_to_jms, h4_bitmap, h1_saw_sounds),
> "Reading H4 source data", the Halo 4 port-kit sections, "Balance" incl. the ARMED WDM RULE, THE
> HIT-EFFECT RULE, the two-handed rule, the balanced drop rule) and memory h1-dmr-reach-pilot,
> h1-plasma-repeater-port, h1-focus-rifle-port, h1-parallel-ports, halo-weapon-port-h4-to-h1,
> saw-own-sounds, h1-fmod-bank-sounds, h4-port-kit, halo4-support-scoping, h1-armed-test-balanced-god,
> h1-armed-wdm-rule, h1-armed-two-handed-rule, h1-armed-balanced-drop-rule, h1-hit-effect-rule,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> port-findings-are-observations, shared-worktree-commits. `ports_h1/plasma_repeater.py` is the
> nearest shape (a heat-limited Covenant automatic on the Reach route); copy it into
> `ports_h1/storm_rifle.py` and edit only that file plus the shared tools you GENERALIZE FOR HALO 4
> (the pilot's job; every extended tool keeps the done ports byte-identical: narrowed proof,
> commit at once via kit_commit).
>
> START WITH STEP 4a, with me: Halo 4 has NO Plasma Rifle and NO Flamethrower. Candidates the
> PLASMA PISTOL (provisional: the only heat-based plasma weapon both games have), the ASSAULT RIFLE
> and the NEEDLER (the automatic role); and a CARRIER yardstick to consider with me, the Sentinel
> Beam's kind: Halo 4's Elites carry the Storm Rifle where Halo 1's Elites carry the Plasma Rifle
> (the Elite's main weapon in each game). DEFAULT = Halo 4's own numbers, BALANCED = the ratio rows
> (ask me whether wave C keeps that rule). Read the Halo 4 storm rifle (H4EK `tool
> export-tag-to-xml`, cwd = the kit, absolute paths; extend h3_weapon_values with `--kit h4` as the
> DMR did for Reach): damage per bolt + group, rate (Halo 1 measured: 15..29.9 fire 15/s, 30 fires
> 30/s -- B7), heat per round / loss / thresholds / VENT, battery (if any), error, velocity, range,
> aim assist, melee. Time to kill: h1_role_compare 'storm_rifle' set vs Plasma Rifle, Assault Rifle,
> Needler and the Plasma Repeater port (its Reach cousin). Then 4b, the template diff,
> port_sound_refs and the muzzle-flash comparison BEFORE boot 1.
>
> THE ROUTE (the pilot's real question -- lay the options out for me before building, as the DMR
> did):
> - FP ARMS: checked by the coordinating session 2026-10-13 -- Halo 4's `storm_fp` is NOT Halo 1's
>   (80 nodes vs 37: helper / fixup bones; shoulders +-7.05 vs +-9.40, upper arm 9.15 vs 10.25,
>   forearm 11.67 vs 10.89; the core chain upperarm -> forearm -> hand -> three-joint fingers maps by
>   name). So (a) a RETARGET of Halo 4's own fp graph must RE-SOLVE the arms (hands kept on the gun,
>   two-bone IK: h1_fp_retarget's `_move_left_hand` is the start), not copy them as Halo 3's and
>   Reach's were; and first: can the H4 graph be DECODED (the Foundry route, PORTING's Halo 4 kit
>   sections, or Python as Reach's)? (b) the PROVEN Reach route driving the Storm Rifle mesh with
>   the Plasma Repeater's (or Halo 3's plasma rifle's) FP animations -- a different gun's motion;
>   (c) the SAW route (the mesh on a Halo 1 donor's skeleton, the donor's animations retimed).
>   Prefer the most faithful route the pilot can PROVE, record what the others would need.
> - GEOMETRY: h4_rm.load on the XML export (raw vertices per mesh), the world + FP models; check the
>   root rotation and the `primary trigger` marker (Armed). TEXTURES: h4_bitmap.py (H4EK's own
>   exporters fail: decode the tag; take the LAST size match). SOUNDS: Halo 4's Wwise banks
>   (h4_wwise.py --extract, the SAW's route) -> h1_port_sounds with a per-config `bank` source, 22k
>   ADPCM, never under sound\sfx. HUD: Halo 4's chud for the reticle (supersample recipe) and any
>   heat display (B3's gauge / B7's heat ramp).
> - Prefer a NEW SOURCE in the existing config pipeline (`h4:` paths beside `reach:`) over
>   reviving the SAW-hardwired tools (saw_to_jms, saw_port_values, h1_saw_sounds stay SAW-only;
>   read them for the Halo 4 decoding, never break the SAW's output).
>
> Reserved: pickup messages 85/86; hud_msg_icons 46 (+ _r); hud_reticles 35 (+ _r; extras 54-57);
> label `st` taught to characters\cyborg from `pr`; sounds under `sound\weapons\storm_rifle_port`;
> weapon folder `weapons\storm rifle`; catalog name `Storm Rifle` (halo.json's).
>
> Step 11: `st` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags; the
> plasma-rifle Elites are the natural donors); `firing_profile` (Halo 4's ai\generic Storm Rifle
> entry on m020 is verified) with `donor_weapon` (+ `donor_variant`), a `wdm_rule` and a
> `balanced_set`, written with `--commit`; the enhancer session writes its keys through
> port_catalog_keys.py before the Armed boot. Tests: `h1_port_test_map.py storm_rifle --level b30
> --stage` (dry default), fixes, `--balanced`, `--armed grunt,jackal,elite`;
> `h1_port_test_map.py storm_rifle --restore b30`. The ten-map rebuild is BATCHED (my go). When done:
> catalog entry, enhancer hand-off, PORTING section ("Halo 1: the Storm Rifle, the Halo 4 pilot"),
> memory, `python port_backup.py --game h1`, and "C1: what the Storm Rifle taught".

### The Suppressor (wave C2), filled in -- PARALLEL with C3

> PARALLEL: another port session (C3, the Boltshot) runs at the same time on the same kit. Read
> H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after
> pair 1": `kit_commit.py` for every commit, `--commit` on the record writers) and follow its rules.
> Your test level is a30 -- pass `--level a30` on every `h1_port_test_map.py` run and restore with
> `h1_port_test_map.py suppressor --restore a30`. Extra HUD sequences: hud_reticles 60-63 only. If a
> script says `kit lock: WAITING`, let it wait (a rebuild or the other session's shared step); never
> `kit_lock.py release --force` a lock whose holder is running. Do NOT write the next weapon's
> prompt: write "C2: what the Suppressor taught" and tell me you are done.
>
> Port the Suppressor into Halo 1 (H1_PORT_PLAN.md, wave C, #C2). Source: Halo 4,
> `h4:objects\weapons\rifle\storm_forerunner_smg\storm_forerunner_smg` (H4EK); FP graph
> `objects\characters\storm_fp\weapons\rifle\fp_forerunner_smg\storm_fp_forerunner_smg`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE", "Pilot A1"
> and "A2" (the plain MAGAZINE rules: reload, ammo pickup, magazine meter, carry), "B1" (the source-
> game recipe), "B7" (measured rates) and "C1: what the Storm Rifle taught" -- THE HALO 4 RECIPE; its
> last paragraph is written for THIS weapon), PORTING.md ("What ported actually means" steps 0-11
> and 5b, closing checks 0-10, the Halo 1 sections -- the Storm Rifle first, the SMG for the magazine
> automatic --, "Balance" incl. the ARMED WDM RULE, THE HIT-EFFECT RULE (a fast automatic), the
> two-handed rule, the balanced drop rule, the species skill rule) and memory h1-storm-rifle-pilot,
> h1-smg-pilot, h1-battle-rifle-port, h1-focus-rifle-port, h1-parallel-ports,
> h1-armed-test-balanced-god, h1-armed-wdm-rule, h1-armed-two-handed-rule,
> h1-armed-balanced-drop-rule, h1-armed-species-skill-rule, h1-hit-effect-rule,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/storm_rifle.py` is the Halo 4 shape, `smg.py` the magazine automatic: copy into
> `ports_h1/suppressor.py` and edit only that file plus shared tools you generalize (small change,
> narrowed proof, commit at once via kit_commit).
>
> START WITH STEP 4a, with me: candidates the ASSAULT RIFLE (provisional: automatic, magazine) and
> the NEEDLER (an automatic firing visible projectiles); DEFAULT = Halo 4's own numbers, BALANCED =
> the ratio rows (wave C's rule as the Storm Rifle settled it). Halo 4 side:
> `h3_weapon_values.py --kit h4 storm_forerunner_smg=<fp graph>` (aim from the aim-assist MODE
> block): damage per round + group, rate (measure it in Halo 1 with h1_weapon_state_probe: 15..29.9
> fire 15/s, 30 fires 30/s), magazine 48 / carry / reload, the DECELERATING hardlight projectile
> (60 -> 15 wu/s: Halo 1's final velocity is a speed FLOOR -- B4's probe), error / bloom, range, aim
> assist, melee. Time to kill: h1_role_compare 'suppressor' set vs AR, Plasma Rifle, Needler and
> the SMG / Storm Rifle ports. Then 4b, the template diff, port_sound_refs and the muzzle-flash
> comparison BEFORE boot 1. FP: check this graph's node list against the storm_rifle DROP list
> first, render Halo 4's arms (`h4_fp_reference.py`) and count hand-in-gun hits
> (`h1_fp_hand_clip.py`) per animation before boot 1. HUD art from a Halo 4 SCREENSHOT (ask me); the
> crosshair: the supersample recipe. The model gets `'ground_point': 'auto'`.
>
> Reserved: pickup messages 87/88; hud_msg_icons 47 (+ _r); hud_reticles 36 (+ _r; extras 60-63);
> label `su` taught to characters\cyborg from `ar`; sounds under `sound\weapons\suppressor_port`
> (`bank: 'halo4'`); weapon folder `weapons\suppressor`; catalog name `Suppressor`.
>
> Step 11: `su` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Halo 4's ai\generic Suppressor entry on m020 is verified) with `donor_weapon`
> (+ `donor_variant`), a `wdm_rule` and a `balanced_set`, written with `--commit`; the enhancer
> session writes its keys through port_catalog_keys.py before the Armed boot. Tests:
> `h1_port_test_map.py suppressor --level a30 --stage` (dry default), fixes, `--balanced`,
> `--armed grunt,jackal,elite`; `h1_port_test_map.py suppressor --restore a30`. The ten-map rebuild
> stays BATCHED (my go). When done: catalog entry, enhancer hand-off, PORTING section, memory,
> `python port_backup.py --game h1`, "C2: what the Suppressor taught".

### The Boltshot (wave C3), filled in -- PARALLEL with C2

> PARALLEL: another port session (C2, the Suppressor) runs at the same time on the same kit. Read
> H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after
> pair 1": `kit_commit.py` for every commit, `--commit` on the record writers) and follow its rules.
> Your test level is b30 -- pass `--level b30` on every `h1_port_test_map.py` run and restore with
> `h1_port_test_map.py boltshot --restore b30`. Extra HUD sequences: hud_reticles 64-67 only. If a
> script says `kit lock: WAITING`, let it wait; never `kit_lock.py release --force` a lock whose
> holder is running. Do NOT write the next weapon's prompt: write "C3: what the Boltshot taught"
> and tell me you are done.
>
> Port the Boltshot into Halo 1 (H1_PORT_PLAN.md, wave C, #C3). Source: Halo 4,
> `h4:objects\weapons\pistol\storm_stasis_pistol\storm_stasis_pistol` (H4EK); FP graph
> `objects\characters\storm_fp\weapons\pistol\fp_stasis_pistol\storm_fp_stasis_pistol`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE", "Pilot A1"
> to "A9", "B4: what the Grenade Launcher taught" and "B6: what the Plasma Launcher taught" (THE
> CHARGED PAIR of triggers: a tap and a charged release; trigger 1 never spews; the charge STEP
> function), "B7" (measured rates) and "C1: what the Storm Rifle taught" (THE HALO 4 RECIPE)),
> PORTING.md ("What ported actually means" steps 0-11 and 5b, closing checks 0-10, the Halo 1
> sections -- the Storm Rifle first, then the Plasma Launcher and the Grenade Launcher for the charge,
> the Battle Rifle / DMR for a precision magazine sidearm --, "Balance" incl. the ARMED WDM RULE,
> THE HIT-EFFECT RULE, the two-handed rule, the balanced drop rule, the species skill rule) and
> memory h1-storm-rifle-pilot, h1-plasma-launcher-port, h1-grenade-launcher-port, h1-dmr-reach-pilot,
> h1-parallel-ports, h1-armed-test-balanced-god, h1-armed-wdm-rule, h1-armed-two-handed-rule,
> h1-armed-balanced-drop-rule, h1-armed-species-skill-rule, h1-hit-effect-rule,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/storm_rifle.py` is the Halo 4 shape, `plasma_launcher.py` / `grenade_launcher.py` the
> charged pair: copy into `ports_h1/boltshot.py` and edit only that file plus shared tools you
> generalize (small change, narrowed proof, commit at once via kit_commit).
>
> START WITH STEP 4a, with me: the Boltshot has TWO modes, so a ratio PER MODE -- candidates the
> PISTOL (provisional for the semi-auto bolt: magazine sidearm, precision) and the SHOTGUN (for the
> charged blast: ~0.6 s charge, 5-round pellet blast, 5.5 wu range), the PLASMA PISTOL as the
> alternative (Halo 1's own charge sidearm); DEFAULT = Halo 4's own numbers, BALANCED = the ratio
> rows. Halo 4 side: `h3_weapon_values.py --kit h4 storm_stasis_pistol=<fp graph>`: per trigger /
> barrel -- damage + group, rate / recovery, the charge (time, what it fires, how many rounds it
> spends from the 10-round magazine), pellets + spread, velocity, range, aim assist (mode block),
> melee. Halo 1 has no charged blast on a magazine pistol: lay out the approximation with me (the
> charged pair: tap = the bolt, charged release = the blast as projectiles per shot) and record what
> it does not reproduce. Time to kill per mode: h1_role_compare 'boltshot' set vs Pistol, Plasma
> Pistol, Shotgun and the Mauler port. Then 4b, the template diff, port_sound_refs and the muzzle-
> flash comparison BEFORE boot 1. FP: the graph's nodes vs the storm_rifle DROP list (a PISTOL hold:
> expect new hand fixes), `h4_fp_reference.py` + `h1_fp_hand_clip.py` per animation before boot 1.
> HUD art from a Halo 4 SCREENSHOT (ask me), crosshair supersampled; `'ground_point': 'auto'`.
>
> Reserved: pickup messages 89/90; hud_msg_icons 48 (+ _r); hud_reticles 37 (+ _r; extras 64-67);
> label `bo` taught to characters\cyborg from `pp`; sounds under `sound\weapons\boltshot_port`
> (`bank: 'halo4'`); weapon folder `weapons\boltshot`; catalog name `Boltshot`.
>
> Step 11: `bo` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Halo 4's ai\generic Boltshot entry on m020 is verified) with `donor_weapon`
> (+ `donor_variant`), a `wdm_rule` and a `balanced_set`, written with `--commit`; the enhancer
> session writes its keys (hands, cards, `trigger_index` for the second trigger) through
> port_catalog_keys.py before the Armed boot. Tests: `h1_port_test_map.py boltshot --level b30
> --stage` (dry default), fixes, `--balanced`, `--armed grunt,jackal,elite`;
> `h1_port_test_map.py boltshot --restore b30`. The ten-map rebuild stays BATCHED (my go). When
> done: catalog entry, enhancer hand-off, PORTING section, memory, `python port_backup.py --game
> h1`, "C3: what the Boltshot taught".

### The LightRifle (wave C4), filled in -- PARALLEL with C5

> PARALLEL: another port session (C5, the Scattershot) runs at the same time on the same kit. Read
> H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after
> pair 1": `kit_commit.py` for every commit, `--commit` on the record writers) and "Parallel pair 4"
> (THE MODEL BUFFER BUDGET: your model <= 0.6 MiB, decimated before the first test build). Your test
> level is a30 -- pass `--level a30` on every `h1_port_test_map.py` run and restore with
> `h1_port_test_map.py lightrifle --restore a30`. Extra HUD sequences: hud_reticles 68-71 only. If a
> script says `kit lock: WAITING`, let it wait; never `kit_lock.py release --force` a lock whose
> holder is running. Do NOT write the next weapon's prompt: write "C4: what the LightRifle taught"
> and tell me you are done.
>
> Port the LightRifle into Halo 1 (H1_PORT_PLAN.md, wave C, #C4). Source: Halo 4,
> `h4:objects\weapons\rifle\storm_forerunner_rifle\storm_forerunner_rifle` (H4EK; NOT the _npc /
> _alt_sku variants); FP graph
> `objects\characters\storm_fp\weapons\rifle\fp_forerunner_rifle\storm_fp_forerunner_rifle`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE" incl. 0.1 and
> the 32 MiB model-buffer cap, "A2: what the Battle Rifle taught" (the spew BURST, the source scope
> baked into a Halo 1 zoom mask), "B1" / "B2" (the DMR and Needle Rifle scopes, `--fit` from a
> screenshot, coloured glyphs), "C1: what the Storm Rifle taught" (THE HALO 4 RECIPE), "C2" (the
> model-buffer rule, shipped materials, arms judged through Halo 4's camera) and "C3" (per-mode
> ratios, per-animation FP ramps)), PORTING.md ("What ported actually means" steps 0-11 and 5b,
> closing checks 0-10, the Halo 1 sections -- the Suppressor and Boltshot first, the Battle Rifle /
> DMR for the burst + scope --, "Balance" incl. the ARMED WDM RULE, THE HIT-EFFECT RULE, the
> two-handed rule, the balanced drop rule, the species skill rule) and memory
> h1-model-buffer-32mib-cap, h1-ports-index, h1-parallel-ports, h1-armed-test-balanced-god,
> h1-coloured-scope-glyphs, h1-reticle-supersample, port-process-tools-index,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/suppressor.py` is the Halo 4 magazine shape, `battle_rifle.py` / `dmr.py` the burst and
> scope: copy into `ports_h1/lightrifle.py` and edit only that file plus shared tools you generalize
> (small change, narrowed proof, commit at once via kit_commit).
>
> START WITH STEP 4a, with me: candidates the PISTOL (provisional: magazine precision mid-range),
> the SNIPER RIFLE and the ASSAULT RIFLE; DEFAULT = Halo 4's own numbers, BALANCED = the ratio rows.
> Halo 4 side (`h3_weapon_values.py --kit h4`, aim from the aim-assist MODE block): the TWO MODES --
> unscoped a burst, scoped a single stronger shot -- per mode: damage + group, rounds per shot,
> burst spacing, recovery; magazine 36 / carry / reload; zoom levels; error; velocity; range;
> melee. Halo 1's zoom does not switch a trigger: lay the approximations out with me (e.g. the burst
> everywhere; a zoom-gated second trigger is not available -- record what is lost) before any
> number. Time to kill: h1_role_compare 'lightrifle' set vs Pistol, Sniper, AR and the Battle Rifle /
> DMR ports. Then 4b, the template diff, port_sound_refs and the muzzle-flash comparison BEFORE
> boot 1; the decimation (budget above) and `h1_model_buffer.py` before the first test build. Scope
> art from a Halo 4 SCREENSHOT (ask me; `h1_h3_scope --fit`), crosshair supersampled;
> `'ground_point': 'auto'`.
>
> Reserved: pickup messages 91/92; hud_msg_icons 49 (+ _r); hud_reticles 38 (+ _r; extras 68-71);
> label `lr` taught to characters\cyborg from `ar`; sounds under `sound\weapons\light_rifle_port`
> (`bank: 'halo4'`); weapon folder `weapons\light rifle`; catalog name `LightRifle`.
>
> Step 11: `lr` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Halo 4's ai\generic LightRifle entry on m020 is verified) with `donor_weapon`
> (+ `donor_variant`), a `wdm_rule` and a `balanced_set`, written with `--commit`; the enhancer
> session writes its keys through port_catalog_keys.py before the Armed boot. Tests:
> `h1_port_test_map.py lightrifle --level a30 --stage` (dry default), fixes, `--balanced`, `--armed
> grunt,jackal,elite`; `h1_port_test_map.py lightrifle --restore a30`. The ten-map rebuild stays
> BATCHED (my go). When done: catalog entry, enhancer hand-off, PORTING section, memory,
> `python port_backup.py --game h1`, "C4: what the LightRifle taught".

### The Scattershot (wave C5), filled in -- PARALLEL with C4

> PARALLEL: another port session (C4, the LightRifle) runs at the same time on the same kit. Read
> H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after
> pair 1": `kit_commit.py` for every commit, `--commit` on the record writers) and "Parallel pair 4"
> (THE MODEL BUFFER BUDGET: your model <= 0.6 MiB, decimated before the first test build). Your test
> level is b30 -- pass `--level b30` on every `h1_port_test_map.py` run and restore with
> `h1_port_test_map.py scattershot --restore b30`. Extra HUD sequences: hud_reticles 72-75 only. If
> a script says `kit lock: WAITING`, let it wait; never `kit_lock.py release --force` a lock whose
> holder is running. Do NOT write the next weapon's prompt: write "C5: what the Scattershot
> taught" and tell me you are done.
>
> Port the Scattershot into Halo 1 (H1_PORT_PLAN.md, wave C, #C5). Source: Halo 4,
> `h4:objects\weapons\rifle\storm_spread_gun\storm_spread_gun` (H4EK; NOT the _npc variant); FP
> graph `objects\characters\storm_fp\weapons\rifle\fp_spread_gun\storm_fp_spread_gun`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE" incl. 0.1 and
> the 32 MiB model-buffer cap, "A5: what the Spike Rifle taught" (RICOCHET on a projectile), "A6:
> what the Mauler taught" (PELLETS on the source projectile, the shotgun-template traps), "C1: what
> the Storm Rifle taught" (THE HALO 4 RECIPE), "C2" (the model-buffer rule, shipped materials, arms
> judged through Halo 4's camera, glow strips) and "C3" (a Halo 4 blast's pellets live in the
> projectile's `conical spread`, per-animation FP ramps)), PORTING.md ("What ported actually means"
> steps 0-11 and 5b, closing checks 0-10, the Halo 1 sections -- the Suppressor and Boltshot first,
> the Mauler and the Spike Rifle for the pellets + bounce --, "Balance" incl. the ARMED WDM RULE,
> THE HIT-EFFECT RULE (pellets), the two-handed rule, the balanced drop rule, the species skill
> rule) and memory h1-model-buffer-32mib-cap, h1-ports-index, h1-parallel-ports,
> h1-armed-test-balanced-god, h1-reticle-supersample, port-process-tools-index,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/suppressor.py` / `boltshot.py` are the Halo 4 shape (the Boltshot's blast = Halo 4
> pellets), `brute_mauler.py` the pellet magazine weapon: copy into `ports_h1/scattershot.py` and
> edit only that file plus shared tools you generalize (small change, narrowed proof, commit at once
> via kit_commit).
>
> START WITH STEP 4a, with me: candidates the SHOTGUN (provisional: magazine pellet weapon, close
> range) and the restored ENERGY SWORD (the close-quarters role), with the Mauler port as a peer;
> DEFAULT = Halo 4's own numbers, BALANCED = the ratio rows. Halo 4 side (`h3_weapon_values.py
> --kit h4`, aim from the mode block): pellets per shot + their spread (the projectile's `conical
> spread`), damage per pellet + group, falloff, rate / recovery, magazine 5 / carry / reload (shell
> by shell or whole), velocity, range, the BOUNCE (how many ricochets, what each does, when a pellet
> dies), aim assist, melee. Halo 1 bounces by material response (the Spike Rifle's recipe): lay out
> with me how close that gets and record what it does not reproduce. Time to kill: h1_role_compare
> 'scattershot' set vs Shotgun, Energy Sword and the Mauler port. Then 4b, the template diff (incl.
> the template projectile's material responses), port_sound_refs and the muzzle-flash comparison
> BEFORE boot 1; the decimation (budget above) and `h1_model_buffer.py` before the first test build.
> HUD art from a Halo 4 SCREENSHOT (ask me), crosshair supersampled; `'ground_point': 'auto'`.
>
> Reserved: pickup messages 93/94; hud_msg_icons 50 (+ _r); hud_reticles 39 (+ _r; extras 72-75);
> label `ss` taught to characters\cyborg from `sg`; sounds under `sound\weapons\scattershot_port`
> (`bank: 'halo4'`); weapon folder `weapons\scattershot`; catalog name `Scattershot`.
>
> Step 11: `ss` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags; the
> shotgun is carried by Flood combat forms); `firing_profile` (Halo 4's ai\generic Scattershot entry
> on m020 is verified) with `donor_weapon` (+ `donor_variant`), a `wdm_rule` and a `balanced_set`,
> written with `--commit`; the enhancer session writes its keys through port_catalog_keys.py before
> the Armed boot. Short range: check the actor flag `always_charge_in_attacking_mode` (A9). Tests:
> `h1_port_test_map.py scattershot --level b30 --stage` (dry default), fixes, `--balanced`, `--armed
> grunt,jackal,elite`; `h1_port_test_map.py scattershot --restore b30`. The ten-map rebuild stays
> BATCHED (my go). When done: catalog entry, enhancer hand-off, PORTING section, memory,
> `python port_backup.py --game h1`, "C5: what the Scattershot taught".

### The Binary Rifle (wave C6), filled in -- PARALLEL with C8

> PARALLEL: another port session (C8, the Sticky Detonator) runs at the same time on the same kit.
> Read H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after
> pair 1": `kit_commit.py` for every commit, `--commit` on the record writers) and "Parallel pair 5"
> (the model-buffer budget: <= 0.6 MiB, decimated before the first test build). Your test level is
> a30 -- pass `--level a30` on every `h1_port_test_map.py` run and restore with `h1_port_test_map.py
> binary_rifle --restore a30`. Extra HUD sequences: hud_reticles 76-79 only (a quadrant scope needs
> four). If a script says `kit lock: WAITING`, let it wait; never `kit_lock.py release --force` a
> lock whose holder is running. Do NOT write the next weapon's prompt: write "C6: what the Binary
> Rifle taught" and tell me you are done.
>
> Port the Binary Rifle into Halo 1 (H1_PORT_PLAN.md, wave C, #C6). Source: Halo 4,
> `h4:objects\weapons\rifle\storm_forerunner_sniper_rifle\storm_forerunner_sniper_rifle` (H4EK; not
> the _npc variant); FP graph
> `objects\characters\storm_fp\weapons\rifle\fp_forerunner_sniper_rifle\storm_fp_forerunner_sniper_rifle`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE" incl. 0.1 and
> the 32 MiB model-buffer cap, "A4: what the Beam Rifle taught" (a sniper on a template that is not
> the yardstick), "C1" (THE HALO 4 RECIPE) to "C3", "C4: what the LightRifle taught" (THE POLYART
> SCOPE: h4_polyart + h4_polyart_scope, `zoom_glyphs` over a clear scope, MCC centres a zoom overlay
> on its sprite; the Armed-boot checks: 3P muzzle flash, hit flash, a visible fast bolt) and "C5"
> (measure, do not guess; two response tables; a long FP gun's view offset)), PORTING.md ("What
> ported actually means" steps 0-11 and 5b, closing checks 0-10, the Halo 1 sections -- the
> LightRifle first, the Beam Rifle for the sniper --, "Balance" incl. the ARMED WDM RULE, THE
> HIT-EFFECT RULE, the two-handed rule, the balanced drop rule, the species skill rule) and memory
> h1-model-buffer-32mib-cap, h1-ports-index, h1-parallel-ports, h1-armed-test-balanced-god,
> h1-coloured-scope-glyphs, h1-reticle-supersample, port-process-tools-index,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/lightrifle.py` is the nearest shape (Halo 4 + a polyart scope), `beam_rifle.py` the
> sniper: copy into `ports_h1/binary_rifle.py` and edit only that file plus shared tools you
> generalize (small change, narrowed proof, commit at once via kit_commit).
>
> START WITH STEP 4a, with me: candidates the SNIPER RIFLE (provisional: magazine sniper, two zoom
> levels) and the ROCKET LAUNCHER (the one-hit power-weapon role), with the Beam Rifle port as a
> peer; DEFAULT = Halo 4's own numbers, BALANCED = the ratio rows. Halo 4 side (`h3_weapon_values.py
> --kit h4`, aim from the mode block): damage + group (one-hit kills: against which Halo 1 enemies
> on Legendary?), magazine 2 / carry / reload, rate / recovery, zoom levels (4x / 10x), the beam /
> projectile (velocity, overpenetration -- the Beam Rifle's and Spartan Laser's traps), any charge,
> error, aim assist, melee. Time to kill: h1_role_compare 'binary_rifle' set vs Sniper, Rocket
> Launcher and the Beam Rifle / Spartan Laser ports. Then 4b, the template diff, port_sound_refs
> and the muzzle-flash comparison BEFORE boot 1; the decimation and `h1_model_buffer.py` before the
> first test build. The scope: the LightRifle's polyart route, sized from a Halo 4 SCREENSHOT (ask
> me), two zoom levels; the beam's look: the BEAM RECIPE (B7) if it draws one. `'ground_point':
> 'auto'`.
>
> Reserved: pickup messages 95/96; hud_msg_icons 51 (+ _r); hud_reticles 40 (+ _r; extras 76-79);
> label `bi` taught to characters\cyborg from `sr`; sounds under `sound\weapons\binary_rifle_port`
> (`bank: 'halo4'`); weapon folder `weapons\binary rifle`; catalog name `Binary Rifle`.
>
> Step 11: `bi` has no carrier -- list Halo 1's carriers of the donor weapon (WDM, actor flags);
> `firing_profile` (Halo 4's ai\generic Binary Rifle entry on m020 is verified) with `donor_weapon`
> (+ `donor_variant`), a `wdm_rule` (a one-hit weapon in enemy hands: show me the Legendary
> numbers) and a `balanced_set`, written with `--commit`; the enhancer session writes its keys
> through port_catalog_keys.py before the Armed boot. Tests: `h1_port_test_map.py binary_rifle
> --level a30 --stage` (dry default), fixes, `--balanced`, `--armed grunt,jackal,elite`;
> `h1_port_test_map.py binary_rifle --restore a30`. The ten-map rebuild stays BATCHED (my go). When
> done: catalog entry, enhancer hand-off, PORTING section, memory, `python port_backup.py --game h1`,
> "C6: what the Binary Rifle taught".

### The Sticky Detonator (wave C8), filled in -- PARALLEL with C6

> PARALLEL: another port session (C6, the Binary Rifle) runs at the same time on the same kit. Read
> H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after
> pair 1": `kit_commit.py` for every commit, `--commit` on the record writers) and "Parallel pair 5"
> (the model-buffer budget: <= 0.6 MiB, decimated before the first test build). Your test level is
> b30 -- pass `--level b30` on every `h1_port_test_map.py` run and restore with `h1_port_test_map.py
> sticky_detonator --restore b30`. Extra HUD sequences: hud_reticles 80-83 only. If a script says
> `kit lock: WAITING`, let it wait; never `kit_lock.py release --force` a lock whose holder is
> running. Do NOT write the next weapon's prompt: write "C8: what the Sticky Detonator taught" and
> tell me you are done.
>
> Port the Sticky Detonator into Halo 1 (H1_PORT_PLAN.md, wave C, #C8). Source: Halo 4,
> `h4:objects\weapons\pistol\storm_sticky_detonator\storm_sticky_detonator` -- AND its campaign
> variant `storm_sticky_detonator_pve` (Halo 4's campaign tuning; earlier Halo 4 work preferred the
> _pve tags): diff the two first and let me pick which one is the source; FP graph
> `objects\characters\storm_fp\weapons\pistol\fp_sticky_detonator\storm_fp_sticky_detonator`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE" incl. 0.1 and
> the 32 MiB model-buffer cap, "A5" (the STUCK projectile: the needle recipe), "A7: what the Brute
> Shot taught" (the explosion chain, a grenade on a rocket template), "B4: what the Grenade Launcher
> taught" (the projectile probe; the hold-to-detonate the GL already had to approximate), "B6: what
> the Plasma Launcher taught" (a sticky bolt, the charge STEP function), "C1" (THE HALO 4 RECIPE) to
> "C5" (the Armed-boot checks of C4; short-range AI of C5)), PORTING.md ("What ported actually
> means" steps 0-11 and 5b, closing checks 0-10, the Halo 1 sections -- the Scattershot / LightRifle
> first, the Plasma Launcher and the Grenade Launcher for the sticky / detonating explosive --,
> "Balance" incl. the ARMED WDM RULE, THE HIT-EFFECT RULE, the two-handed rule, the balanced drop
> rule, the species skill rule) and memory h1-model-buffer-32mib-cap, h1-ports-index,
> h1-parallel-ports, h1-armed-test-balanced-god, h1-reticle-supersample, port-process-tools-index,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, halo4-midnight-flight-skip (the _pve preference), port-findings-are-observations,
> shared-worktree-commits. `ports_h1/plasma_launcher.py` / `grenade_launcher.py` are the nearest
> shape (sticky / detonating explosives), `scattershot.py` the Halo 4 plumbing: copy into
> `ports_h1/sticky_detonator.py` and edit only that file plus shared tools you generalize (small
> change, narrowed proof, commit at once via kit_commit).
>
> START WITH STEP 4a, with me: candidates the ROCKET LAUNCHER (provisional: a single-shot explosive),
> the PLASMA GRENADE (a sticky explosive) and the restored FUEL ROD; with the Grenade Launcher, Plasma
> Launcher and Brute Shot ports as peers; DEFAULT = Halo 4's own numbers, BALANCED = the ratio rows.
> FIRST read what h3_weapon_values (--kit h4) does not print: how the charge STICKS (to bipeds,
> vehicles, surfaces), the DETONATION (the second trigger press; is there a fuse fallback), the
> explosion (damage, radii, group), the projectile's arc (gravity, velocity), magazine 1 / carry /
> reload. Halo 1 has no remote detonation: lay the approximations out with me before any number --
> e.g. a sticky projectile on a fuse (the plasma grenade's), a second trigger whose shot detonates
> what is stuck, the Grenade Launcher's charged-release shape -- and record what each does not
> reproduce. Time to kill: h1_role_compare 'sticky_detonator' set vs RL, Plasma Grenade, Fuel Rod
> and the explosive ports. Then 4b, the template diff (incl. the template projectile's material
> DETONATION effects), port_sound_refs (+ the projectile's own sound fields by hand) and the
> muzzle-flash comparison BEFORE boot 1; the decimation and `h1_model_buffer.py` before the first
> test build. HUD art (Halo 4's detonator display) from a Halo 4 SCREENSHOT (ask me), crosshair
> supersampled; `'ground_point': 'auto'`.
>
> Reserved: pickup messages 99/100; hud_msg_icons 53 (+ _r); hud_reticles 42 (+ _r; extras 80-83);
> label `sd` taught to characters\cyborg from `hp`; sounds under
> `sound\weapons\sticky_detonator_port` (`bank: 'halo4'`); weapon folder `weapons\sticky detonator`;
> catalog name `Sticky Detonator`.
>
> Step 11: phase 0 found NO Halo 4 ai\generic entry for the Sticky Detonator (search again under the
> _pve tag first); otherwise `firing_profile` is a SAME-GAME stand-in: `donor_weapon` = the Halo 1
> weapon its carriers should fire like (choose with me; list the carriers, their WDM and actor
> flags), plus a `wdm_rule` and a `balanced_set`, written with `--commit`; the enhancer session
> writes its keys (hands, cards, `trigger_index` for a second trigger) through port_catalog_keys.py
> before the Armed boot. Tests: `h1_port_test_map.py sticky_detonator --level b30 --stage` (dry
> default), fixes, `--balanced`, `--armed grunt,jackal,elite`; `h1_port_test_map.py sticky_detonator
> --restore b30`. The ten-map rebuild stays BATCHED (my go). When done: catalog entry, enhancer
> hand-off, PORTING section, memory, `python port_backup.py --game h1`, "C8: what the Sticky
> Detonator taught".

### The Railgun (wave C7), filled in -- PARALLEL with C9

> PARALLEL: another port session (C9, the Incineration Cannon) runs at the same time on the same kit.
> Read H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after
> pair 1": `kit_commit.py` for every commit, `--commit` on the record writers) and "Parallel pair 6"
> (the model-buffer budget: <= 0.6 MiB, decimated before the first test build). Your test level is
> a30 -- pass `--level a30` on every `h1_port_test_map.py` run and restore with `h1_port_test_map.py
> railgun --restore a30`. Extra HUD sequences: hud_reticles 84-87 only. If a script says `kit lock:
> WAITING`, let it wait; never `kit_lock.py release --force` a lock whose holder is running. Do NOT
> write a next prompt: write "C7: what the Railgun taught" and tell me you are done.
>
> Port the Railgun into Halo 1 (H1_PORT_PLAN.md, wave C, #C7). Source: Halo 4,
> `h4:objects\weapons\rifle\storm_rail_gun\storm_rail_gun` -- AND its campaign variant
> `storm_rail_gun_pve`: diff the two first and let me pick the source (C8 found MP vs _pve differ in the
> projectile + damage only); FP graph `objects\characters\storm_fp\weapons\rifle\fp_rail_gun\storm_fp_rail_gun`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE" incl. 0.1 and
> the 32 MiB model-buffer cap, "A8: what the Spartan Laser taught" (the fuel-rod ONE-TRIGGER CHARGE,
> AI rate of fire 0), "C1" (THE HALO 4 RECIPE) to "C5", "C6: what the Binary Rifle taught" (a fast
> projectile's contrail needs the FP muzzle offset, a two-stage polyart scope, Halo 4 flags by name
> through ManagedBlam) and "C8" (MP vs _pve, sound layers, the loudness ceiling = the tag's gain,
> small-magazine HUD cutoffs, keep the source autoaim angle)), PORTING.md ("What ported actually
> means" steps 0-11 and 5b, closing checks 0-10, the Halo 1 sections -- the Binary Rifle and the
> Sticky Detonator first, the Spartan Laser for the charge --, "Balance" incl. the ARMED WDM RULE,
> THE HIT-EFFECT RULE, the two-handed rule, the balanced drop rule, the species skill rule) and
> memory h1-model-buffer-32mib-cap, h1-ports-index, h1-parallel-ports, h1-armed-test-balanced-god,
> h1-coloured-scope-glyphs, h1-reticle-supersample, port-process-tools-index,
> port-muzzle-flash-rule, port-flashlight-sound-rule, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/binary_rifle.py` is the nearest shape (Halo 4, a fast shot, a scope),
> `spartan_laser.py` the charge: copy into `ports_h1/railgun.py` and edit only that file plus shared
> tools you generalize (small change, narrowed proof, commit at once via kit_commit).
>
> START WITH STEP 4a, with me: candidates the ROCKET LAUNCHER (provisional: a 1-round power weapon),
> the SNIPER RIFLE (a single precise shot) and the restored FUEL ROD (Halo 1's own charge-to-fire), with
> the Spartan Laser and Binary Rifle ports as peers; DEFAULT = Halo 4's own numbers, BALANCED = the
> ratio rows. Halo 4 side (`h3_weapon_values.py --kit h4`, aim from the mode block; flags by name):
> the CHARGE (time, what an early release does, overcharge), the slug (impact + its explosion: damage,
> radii, group; velocity 100 wu/s; overpenetration), magazine 1 / carry / reload, zoom, error, aim
> assist, melee. Time to kill: h1_role_compare 'railgun' set vs RL, Sniper, Fuel Rod and the Spartan
> Laser / Binary Rifle ports. Then 4b, the template diff, port_sound_refs and the muzzle-flash
> comparison BEFORE boot 1; the decimation and `h1_model_buffer.py` before the first test build. Scope
> / HUD art from a Halo 4 SCREENSHOT (ask me; the polyart route if it is polyart), crosshair
> supersampled; the slug's trail with the FP muzzle offset from boot 1; `'ground_point': 'auto'`.
>
> Reserved: pickup messages 97/98; hud_msg_icons 52 (+ _r); hud_reticles 41 (+ _r; extras 84-87);
> label `rg` taught to characters\cyborg from `rl`; sounds under `sound\weapons\railgun_port`
> (`bank: 'halo4'`); weapon folder `weapons\railgun`; catalog name `Railgun`.
>
> Step 11: phase 0 found NO Halo 4 ai\generic entry for the Railgun (search again under the _pve tag);
> otherwise a SAME-GAME stand-in: `donor_weapon` = the Halo 1 weapon its carriers fire like (choose with
> me; list the carriers, their WDM and actor flags; a charge weapon: the Spartan Laser's AI rate of
> fire 0 / burst lesson), a `wdm_rule` (a power weapon in enemy hands: show me the Legendary numbers)
> and a `balanced_set`, written with `--commit`; the enhancer session writes its keys through
> port_catalog_keys.py before the Armed boot. Tests: `h1_port_test_map.py railgun --level a30 --stage`
> (dry default), fixes, `--balanced`, `--armed grunt,jackal,elite`; `h1_port_test_map.py railgun
> --restore a30`. The ten-map rebuild stays BATCHED (my go). When done: catalog entry, enhancer
> hand-off, PORTING section, memory, `python port_backup.py --game h1`, "C7: what the Railgun taught".

### The Incineration Cannon (wave C9), filled in -- PARALLEL with C7

> PARALLEL: another port session (C7, the Railgun) runs at the same time on the same kit. Read
> H1_PORT_PLAN.md "Running two ports in parallel" first (incl. REWORK status and "Hardened after pair
> 1": `kit_commit.py` for every commit, `--commit` on the record writers) and "Parallel pair 6" (the
> model-buffer budget: <= 0.6 MiB, decimated before the first test build). Your test level is b30 --
> pass `--level b30` on every `h1_port_test_map.py` run and restore with `h1_port_test_map.py
> incineration_cannon --restore b30`. Extra HUD sequences: hud_reticles 88-91 only. If a script says
> `kit lock: WAITING`, let it wait; never `kit_lock.py release --force` a lock whose holder is
> running. Do NOT write a next prompt: write "C9: what the Incineration Cannon taught" and tell me
> you are done.
>
> Port the Incineration Cannon into Halo 1 (H1_PORT_PLAN.md, wave C, #C9). Source: Halo 4,
> `h4:objects\weapons\support_high\storm_forerunner_incineration_launcher\storm_forerunner_incineration_launcher`
> (H4EK; the `_knight` variant is the Knights' AI weapon -- read it for step 11, not as the source); FP
> graph `objects\characters\storm_fp\weapons\support_high\fp_forerunner_incineration_launcher\storm_fp_forerunner_incineration_launcher`.
> Read sprint_toolkit/H1_PORT_PLAN.md ("Running two ports in parallel", "Phase 0: DONE" incl. 0.1 and
> the 32 MiB model-buffer cap, "A7: what the Brute Shot taught" (the explosion chain on a rocket
> template), "B4" / "B5" (the projectile probe; Covenant / borrowed looks recoloured in their five hidden
> places; a zero that means unset), "C1" (THE HALO 4 RECIPE) to "C6" and "C8: what the Sticky
> Detonator taught" (a frag fireball around a stock table, MP vs _pve, sound layers + the gain ceiling,
> small-magazine HUD cutoffs, keep the source autoaim angle)), PORTING.md ("What ported actually means"
> steps 0-11 and 5b, closing checks 0-10, the Halo 1 sections -- the Sticky Detonator first, the
> Brute Shot / Grenade Launcher / Concussion Rifle for the explosive --, "Balance" incl. the ARMED WDM
> RULE, THE HIT-EFFECT RULE, the two-handed rule, the balanced drop rule, the species skill rule) and
> memory h1-model-buffer-32mib-cap, h1-ports-index, h1-parallel-ports, h1-armed-test-balanced-god,
> h1-reticle-supersample, port-process-tools-index, port-muzzle-flash-rule,
> port-flashlight-sound-rule, explosion-visual-scale, h1-port-phase0, halo-port-own-messages,
> h1-fmod-bank-sounds, port-findings-are-observations, shared-worktree-commits.
> `ports_h1/sticky_detonator.py` is the nearest shape (a Halo 4 explosive), `brute_shot.py` the
> explosion chain on a rocket template: copy into `ports_h1/incineration_cannon.py` and edit only that
> file plus shared tools you generalize (small change, narrowed proof, commit at once via kit_commit).
>
> START WITH STEP 4a, with me: candidates the ROCKET LAUNCHER (provisional: Halo 4 types it a rocket
> launcher, 1 round, 1.8x zoom) and the restored FUEL ROD, with the Brute Shot / Concussion Rifle /
> Sticky Detonator ports as peers; DEFAULT = Halo 4's own numbers, BALANCED = the ratio rows. FIRST read
> what h3_weapon_values (--kit h4) does not print: the CLUSTER -- the main projectile's detonation, what
> it spawns (how many sub-projectiles, their spread, velocity, fuse, damage), any burn / damage over
> time -- the explosions' damage, radii and groups, the projectile's flight (21 wu/s, gravity), magazine
> 1 / carry / reload, any charge. Halo 1 projectiles can spawn projectiles on detonation (check the
> stock tags first) -- lay the approximation of the cluster and any burn out with me and record what is
> lost. Time to kill: h1_role_compare 'incineration_cannon' set vs RL, Fuel Rod and the explosive ports
> (direct hit AND the cluster). Then 4b, the template diff (incl. the template projectile's material
> DETONATION effects), port_sound_refs (+ the projectile's own sound fields by hand) and the
> muzzle-flash comparison BEFORE boot 1; the decimation and `h1_model_buffer.py` before the first test
> build. HUD / scope art from a Halo 4 SCREENSHOT (ask me), crosshair supersampled; `'ground_point':
> 'auto'`.
>
> Reserved: pickup messages 101/102; hud_msg_icons 54 (+ _r); hud_reticles 43 (+ _r; extras 88-91);
> label `ic` taught to characters\cyborg from `pc`; sounds under
> `sound\weapons\incineration_cannon_port` (`bank: 'halo4'`); weapon folder
> `weapons\incineration cannon`; catalog name `Incineration Cannon`.
>
> Step 11: Halo 4's ai\generic Incineration Cannon entry on m020 is verified (also read the `_knight`
> weapon's AI values); list Halo 1's carriers of the donor weapon (WDM, actor flags); `firing_profile`
> with `donor_weapon` (+ `donor_variant`), a `wdm_rule` (a heavy weapon in enemy hands: show me the
> Legendary numbers; the two-handed rule's heavy-support exception) and a `balanced_set`, written with
> `--commit`; the enhancer session writes its keys through port_catalog_keys.py before the Armed boot.
> Tests: `h1_port_test_map.py incineration_cannon --level b30 --stage` (dry default), fixes,
> `--balanced`, `--armed grunt,jackal,elite`; `h1_port_test_map.py incineration_cannon --restore
> b30`. The ten-map rebuild stays BATCHED (my go). When done: catalog entry, enhancer hand-off, PORTING
> section, memory, `python port_backup.py --game h1`, "C9: what the Incineration Cannon taught".
