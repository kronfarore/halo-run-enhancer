r"""Stage the in-game tests the U5 card review left open (reports/u5_followup_2026-12-22.md).

    python sprint_toolkit\u5_ingame_stage.py reach      # Halo: Reach, ONI: Sword Base (m20)
    python sprint_toolkit\u5_ingame_stage.py --list     # the kinds and what each carries
    python sprint_toolkit\u5_ingame_stage.py reach --check   # re-read a staged copy only

Every kind is ONE staged copy of one level, built from the patcher baseline (E:\HaloBaselines)
into E:\HaloBackups\u5_ingame_tests\<kind>\<game folder>\<map>; u5_ingame_test.cmd swaps a copy
into MCC and back (the live map is saved first). Nothing here touches halo.json: the answers go
back to the card session. What was staged, with the values read back from the staged copy, is
appended to sprint_toolkit\reports\u5_ingame_tests.jsonl ("event": "staged"); the user's
observations are appended to the same file by `--observe`.

KIND reach -- Halo: Reach, ONI: Sword Base, from the mission start (the Armed tests' level)
  TEST 1  recharge time or recharge velocity?   Elite ranks, told apart by armour colour:
            Elite (Minor, blue)    Shield Recharge Time x100, the velocity untouched
            Elite Officer (red)    Runtime Shield Recharge Velocity / 100, the time untouched
            Elite Ultra (white)    untouched (the control)
          all three: body vitality x10, so a shield can be broken and probed again and again
  TEST 2  enemy Rate Of Fire 0 = trigger held down: the highest rate?   by the same colours:
            blue / orange = stock (ai\generic's row), red / green = 10, white = 0
            Elites carry the Needler (automatic) or the Needle Rifle (one shot a pull),
            Grunts (orange Minor, green Heavy, white Ultra) the Plasma Pistol (charges while held)
  TEST 7d does a Grunt Ultra (white) show a shield when shot?
  TEST 6  Autoaim Leading Maximum Lead Time: Plasma Rifle bolt keeps its 1.0, the Plasma
          Repeater's is set to 0, both bolts slowed to the same 12 wu/s; the Concussion Rifle's
          round (ships 0) gets 1.0. The three weapons lie at the start.
  TEST 8  Plasma Repeater / Heat Per Round (card of 1e35a440): the output of the weapon's own
          object function heat_generated_per_round, 0.03 a shot, is halved to 0.015. Read off
          the battery number when the heat is full: 33 shots at least on the shipped gun (battery
          83 or a little lower), 67 at least with the edit (66 or lower).
  aids    god shield, run x2, Kat's Magnum harmless, a x1000 Shotgun at the start (the DMR and
          the Assault Rifle stay as shipped: they are the measuring tools)

KIND rof -- Halo: Reach, ONI: Sword Base again, the follow-up to boot 1 (user, 2026-12-22: 'Can
we determine at what point a RoF of 0 is slower than a different number exactly on full
automatic weapons?'). The weapons are slowed until every shot can be counted:
  TEST 2b the Needler fires a FLAT 2 rounds a second (Rounds Per Second 2 / 2, no ramp, no
          recovery); four Elite ranks pull its trigger 1, 2, 6 and 0 times a second, in bursts of
          6 s: blue Minor 1, gold General 2 (= the weapon's own rate), red Officer 6, white
          Ultra 0 (held). If red fires 2 a second like white, the weapon caps the pulls and 0 is
          never slower than a number; if red fires 6, pulls beat the weapon and 0 is slower than
          any number above the weapon's rate.
          The Phantom wave carries the same four on a Plasma Rifle with a RAMP: 1 round a
          second rising to 3 over 3 s of holding (time and its runtime rate both set), no heat.
          Does a pulled trigger climb the ramp, stay at its foot, or jump to its top?
  TEST 8  again, with a reading that works: the Plasma Repeater's heat function x0.1 (0.003 a
          shot). The shipped gun never overheats either (its own functions lose more heat the
          hotter it is), it SLOWS; so: does it keep its full rate, and how many seconds from
          100 % to empty with the trigger held?
  TEST 9  (found on the way) the ramp fields have a runtime twin like the recharge fields:
          Rate Of Fire Acceleration Rate = 1 / Acceleration Time (30 where the time is 0), in
          every game from Halo 2 on; 13 cards write the time, none the rate. Opposite edits:
            Assault Rifle  Rounds Per Second 3 rising to 10, Acceleration Time 3 s, the rate
                           untouched (30 = at once)
            Spike Rifle    Rounds Per Second 3 rising to 8, the rate 0.3333 (= 3 s), the time
                           untouched (0)
          whichever starts slow and speeds up over 3 s names the field the engine reads
  aids    as kind reach

KIND arena -- Halo: Reach, Lone Wolf (m70_bonus), the clean ground the user asked for after kind
rof ('Allies are not harmless ... impossible to isolate them here. We would need a testing setup
completely without allies and enemies that don't move'). Lone Wolf has no allies at all. Its
spawner places sixteen named spawn points when the mission starts (esc0_01..04 of sq_top_01,
sq_right_01, sq_bot_01, sq_left_01) and nothing more while four of each squad are alive:
  * twelve of them become STATIONS (the fourth direction's spawner is never woken): one Elite
    each, body 1e6 (so the spawner never fires again), on spawn positions of the level's own
    infantry squads about 15 wu apart, held in place by a command script (the level's own
    f_cs_hill_phantom_init cut down to cs_enable_looking / cs_enable_targeting / sleep_forever:
    no autonomous moving), and firing only within 8 wu (the three weapons' Maximum Firing
    Range), so one station at a time is in play;
  * every other squad the scripts place whole (Phantoms, Wraiths, dropships, their passengers)
    is emptied.
  TEST 2c rank colour = trigger pulls a second: blue Minor 1, gold General 2, red Officer 5,
          white Ultra 0 (held); bursts of 6 s, 1.5 s apart. Three weapons, each a full automatic:
            Needler        a flat 2 rounds a second, no fire recovery
            Plasma Rifle   a flat 2 rounds a second, fire recovery 0.5 s
            Needle Rifle   made automatic, 1 round a second rising to 3 over 3 s held
          Shots in one 6 s burst say how the pulls and the weapon's own rate combine.
  aids    god shield, run x2 (nothing to kill, so no cheat weapon)

KIND h3 -- Halo 3, The Covenant (100), from the mission start (the fight on the beach)
  TEST 6  Autoaim Leading Maximum Lead Time, in the game the card session named, with the card's
          values (1c30c2db: +0.5 a pick, ceiling 1.0, 2.0 for explosive weapons):
            Plasma Rifle bolt        keeps its 1.0   } the pair: both bolts slowed to 12 wu/s,
            Brute Plasma Rifle bolt  1.0 -> 0        } so the only difference is the lead time
            Rocket Launcher rocket   0 -> 2.0  (the explosive ceiling)
            Brute Shot grenade       0 -> 1.0
          all four weapons lie at the start
  aids    god shield, run x2, a x1000 SMG at the start

KIND package -- Halo: Reach, The Package, RALLY POINT BRAVO (the lab defence in the ice cave: the
only place in Reach where the Engineer is loaded from a start point; it is in a late designer
zone on all eight missions that hold the tag)
  TEST 3  Engineer / Detonation Body Vitality (Reach ships 0; plugin: "If shield vitality AND
          body vitality fall below the thresholds below, detonate"). Two Engineers appear when the
          battle starts, in place of the first two Banshees (the script places sq_ice_banshee_00
          and _03 and makes every AI disregard them, so the allies leave them alone):
            Engineer A   the shipped tag: both thresholds 0
            Engineer B   a copy of the tag with Detonation Body Vitality = 300 (the card's field)
            Engineer C   a copy with Detonation Body Vitality = 300 AND Detonation Shield
                         Threshold = 30; in the other four Banshee squads, which the script's
                         spawner places one at a time once fewer than two Engineers are alive
          all: body 400 (shipped 75 / 125), shield 60 (shipped 300), so the difference shows
          as a number of Assault Rifle bullets.
  aids    god shield, run x2, the DMR is the x1000 cheat; the Assault Rifle is the measuring tool

KIND h4 -- Halo 4, Requiem (m020), from the mission start: a quiet start, so NO god shield --
the laser's self-damage has to show on the shield bar. Four weapons lie at the start:
  TEST 5  projectile gravity below 0: Plasma Pistol bolt, Scattershot shard and Boltshot bolt
          ship Air Gravity Scale 0 and get -1.0 (the Boltshot's bolt flies 2700 wu/s: probably
          too fast to show anything; the other two are slow enough to watch)
  TEST 7a Spartan Laser: the beam impact's Radius Max 0 -> 0.6 (two picks of the card)
  TEST 7c Plasma Pistol: Age Misfire Chance 0 -> 0.25, Age Misfire Start stays 0

KIND h2 -- Halo 2, Quarantine Zone (06b), from the mission start: two Enforcers attack the camp
  TEST 7b Enforcer shield panels: left_shield Maximum Shield Vitality x10 (50 -> 500), right_shield
          untouched -- one panel of every Enforcer should outlast the other by far
  TEST 4  Fire Recovery Time on an automatic that ships 0: SMG and Needler (Shots Per Fire 0) get
          0.2 s; both lie at the start. Measured 2026-11-24 on the Plasma Rifle in all five games:
          a held automatic ignores the recovery -- this is the check on the named weapons
  aids    god shield; the allied squads of the camp and the Sentinels that come with the
          Enforcers are blind and deaf, so the panels are yours

KIND h4b -- Halo 4, Requiem again, the follow-up to 7c (no misfire at all with chance 0.25 and
start 0): does the mechanism exist on these weapons, and is a start of 0 what switches it off?
            Plasma Pistol  Age Misfire Start 0.5, Age Misfire Chance 1.0 -- below half a battery
                           shots should fail, more and more towards empty, if the gun can
                           misfire at all
            Storm Rifle    Age Misfire Start 0 (kept), Age Misfire Chance 1.0 -- shots should
                           fail from early on (about every second one at half a battery) if a
                           start of 0 is a valid start
          Fire both down to EMPTY: the chance grows with the age of the battery, which is also why
          the first staging (0.25 at an empty battery) may only have been too small to show.

KIND lead -- Halo: Reach, Lone Wolf again: TEST 6 on targets with a steady sideways speed.
Lone Wolf's four dropship squads (sq_tuningfork_*) fly command scripts over fixed point sets,
are erased at the end and placed again at once, for as long as the level runs; route cs_fork02
passes the start 5 wu to the side. The dropship's own model has NO model target (nothing for
autoaim to hold, so nothing to lead); the Banshee has four. So:
  * the four squads fly Banshees (the cell's vehicle index; pilot null_cov_flying as on The
    Package), all on cs_fork02, which is flown through (its hover is skipped, one relink); the
    lane starts at the shipped route's second point, the Banshees appear on the dropship's own
    approach, and the route's tail is pulled in so a round is short;
  * sc_spawn_start wakes only the four dropship spawners (one relink): no infantry, no
    escalation, no Wraiths; the Phantom squads are emptied.
  TEST 6  Autoaim Leading Maximum Lead Time on a Banshee crossing at its 5 wu/s:
            Plasma Rifle bolt      keeps its 1.0   } both bolts 12 wu/s: at 10 wu the Banshee
            Plasma Repeater bolt   1.0 -> 0        } moves 4 wu, twice its length, in the flight
            Concussion Rifle       0 -> 2.0 (the card's ceiling for explosive weapons)
          With lead the bolts leave ahead of the crosshair and hit; without it they go where the
          crosshair points and pass behind the tail. Once with a controller, once with the mouse.
  aids    god shield, run x2, the three weapons at the start

KINDS camo3 and camo2 -- the Assassins skulls' model flag (card session, commit 4dfd6459: hlmt Flags
bit 0 'Active Camo Always On', reached char -> Unit -> Model, and for the Infection Form char ->
Creature -> Model). The cards are applied by the patcher's own handler, halo_patch._apply_camo,
with the tags halo.json holds under 'Skull modifiers' (read, never written).
  camo3   Halo 3, Cortana (110_hc; no allies): TEST A, does the flag cloak (a) a biped, (b) the
          Infection Form creature? The level places intro_infection/01..10 when it starts, ten
          swarms at the hull breach 20 wu ahead. Locations 06..09 become Combat Forms (two Elite,
          one human, one Brute form), 10 a Carrier Form; 'Assassins: Infection Form' and
          'Assassins: Combat Form' are applied, the Carrier's model is NOT flagged (the control).
          aids: god shield, run x2
  camo2   Halo 2, Gravemind (07a; the Chief is alone): TEST B, does the model flag work on its own?
          council_brute_ini (two Honor Guard Brutes, placed at once) loses its initial order;
          'Assassins: Brute' and 'Assassins: Infection Form' are applied and the order bits the
          handler set are cleared again, so nothing but a model cloaks anyone; (wake
          ai_council_orders) is skipped, so the two Brutes keep no order until the level's berserk
          script gives the survivor its first one when the other is dead. The Grunts of the first
          fight become four Infection swarms without an order, on the upper gallery.
          aids: god shield, run x2, a one-shot Covenant Carbine at the start
  camo2b  Gravemind again (user after camo2: the cloaked Brutes cannot be seen at all, 'Let's try
          lending a cloak shader to other entities in H2'). A Halo 2 model names its own Active Camo
          Shader (hlmt +0x94) and only elite, grunt, masterchief and dervish ship one. As camo2, and
          the brute model borrows the Elite's shader, the jackal and flood_infection models the
          Grunt's; the squads of the left doors are Jackals ('Assassins: Jackal' applied too); two
          of the four swarms stand on the floor.

KIND wolf -- Halo: Reach, Lone Wolf, third build (user after arena and lead: the stations stood
outside the playable ground; the reticle never turned red on the Banshees; 'I always read Lead Time
as an enemy setting'; then: 'the same setup on Lone Wolf then, with none moving Elite and a
non-infinite shield on me to see how quickly they kill me').
  * the four kill_soft countdown volumes round the hill are off (kill triggers emptied), so the
    arena copy's twelve stations can be walked to; no lane, no weapons laid out;
  * the player keeps the shipped shield (70) and has a body that does not run out.
  TEST 2c as on the arena copy: Needler (blue 1, gold 2, red 5, white 0), Plasma Rifle (red 5,
          white 0), Needle Rifle (white 0, red 5); shots in one 6 s burst.
  TEST 6  on the enemy's side: four stations that differ only in the enemy's Target Leading and the
          bolt's Autoaim Leading Maximum Lead Time, all pulling twice a second, both bolts 12 wu/s
          and 2 damage:
            gold General + Plasma Rifle      Target Leading 1, lead time 1.0
            blue Minor   + Plasma Rifle      Target Leading 0, lead time 1.0
            gold General + Plasma Repeater   Target Leading 1, lead time 0
            blue Minor   + Plasma Repeater   Target Leading 0, lead time 0
          Seconds until the shield breaks, standing still (the control) and strafing.
"""
import contextlib
import datetime
import io
import json
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import stable_grenades_stage as SG   # noqa: E402  (chdir to the tool folder, CONFIG)

hp, C = SG.hp, SG.C
OUT = r'E:\HaloBackups\u5_ingame_tests'
LOG = os.path.join(HERE, 'reports', 'u5_ingame_tests.jsonl')
B = chr(92)


def _p(*parts):
    return B.join(parts)


def _f32(m, o):
    return struct.unpack_from('<f', m.data, o)[0]


def _i16(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def _leaf(n):
    return (n or '').rsplit(B, 1)[-1]


def log(rec):
    rec = dict({'time': datetime.datetime.now().isoformat(timespec='seconds')}, **rec)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return rec


def registry(game):
    return hp.PluginRegistry(C['assembly_plugins_dir'], C['plugin_subdirs_by_game'][game])


def paths(kind, game, mid):
    """(baseline, staged copy, live map) of a level."""
    sub = C['map_game_folder'][game]
    live = hp.default_map_path(C['mcc_root'], sub, mid)
    src = hp.existing_baseline(live, C.get('baseline_root'), sub)
    dst = os.path.join(OUT, kind, sub.replace('/', os.sep), os.path.basename(live))
    return src, dst, live


def open_quiet(path, game, readonly=False):
    with contextlib.redirect_stdout(io.StringIO()):
        return hp.open_map(path, game, readonly=readonly)


def begin_staging(src, dst):
    """Start staging a kind: the path to WORK on. The baseline is copied there, not to `dst`.

    Every kind used to copy the baseline to its final place first, make its changes in memory
    and save at the very end. A stop in between -- one of the kinds' own deliberate stops, an
    exception, a kill -- left a plain BASELINE at the staged path, over the earlier good copy,
    and u5_ingame_test.cmd, which only asks whether the file is there, installed that
    unchanged level as "the test copy" (review R4b FB11). Now:
      * the EARLIER copy of the kind is removed when the staging starts, so after a failed
        staging there is nothing to install and the .cmd says "not staged" -- not the copy of
        an older version of the kind;
      * the work goes on under `<OUT>/<kind>.staging/...`, the same folders and the same file
        name below it (code that goes by the map's file name sees the level's own);
      * `finish_staging` saves there and only then moves the file to `dst`."""
    rel = os.path.relpath(dst, OUT).split(os.sep)
    work = os.path.join(OUT, rel[0] + '.staging', *rel[1:])
    for old in (dst, work):
        if os.path.exists(old):
            os.remove(old)
    os.makedirs(os.path.dirname(work), exist_ok=True)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, work)
    return work


def finish_staging(m, work, dst):
    """Save the staged map under its working path, then give it its final name (begin_staging)."""
    m.save(work)
    os.replace(work, dst)
    with contextlib.suppress(OSError):          # the working folders, when nothing is left in them
        os.removedirs(os.path.dirname(work))


def tag(m, cls, path):
    """Tag base of one exactly named tag."""
    hit = dict(m.find_tags(cls, path)).get(path)
    if hit is None:
        raise SystemExit('%s %s is not in this map' % (cls, path))
    return hit


class Fields:
    """Plugin-addressed reads / writes on one map, every write kept for the report."""

    def __init__(self, m, game):
        self.m, self.game, self.reg, self.rows = m, game, registry(game), []

    def _fld(self, cls, field, block):
        f = self.reg.get(cls).find(field, block, 0)
        if f is None:
            raise SystemExit('%s: no field %r in block %r' % (cls, field, block))
        return f

    def elems(self, cls, path, field, block=None):
        f = self._fld(cls, field, block)
        tb = tag(self.m, cls, path)
        if not f['block_offsets']:
            return f, [tb]
        return f, self.m.follow_all(tb, f['block_offsets'], f['block_sizes'], 'all')

    def get(self, cls, path, field, block=None):
        f, els = self.elems(cls, path, field, block)
        return [_f32(self.m, e + f['offset']) for e in els]

    def put(self, cls, path, field, block=None, value=None, scale=None, note=''):
        """Set (value) or multiply (scale) a float field on every element of its block."""
        f, els = self.elems(cls, path, field, block)
        if not els:
            raise SystemExit('%s %s: block %r is empty' % (cls, path, block))
        for e in els:
            old = _f32(self.m, e + f['offset'])
            new = old * scale if scale is not None else float(value)
            struct.pack_into('<f', self.m.data, e + f['offset'], new)
            self.rows.append({'tag': '%s %s' % (cls, _leaf(path)), 'field': field, 'old': round(old, 6),
                              'new': round(new, 6), 'note': note})
        return self


# --------------------------------------------------------------------------------------------
# Halo: Reach, ONI: Sword Base
# --------------------------------------------------------------------------------------------
R_GAME, R_LEVEL = 'Halo Reach', 'm20'
RC = _p('objects', 'characters')
RW = _p('objects', 'weapons')
R_ELITE = _p(RC, 'elite', 'ai', 'elite')
R_OFFICER = _p(RC, 'elite', 'ai', 'elite_officer')
R_ULTRA = _p(RC, 'elite', 'ai', 'elite_ultra')
R_GRUNT = _p(RC, 'grunt', 'ai', 'grunt')
R_GHEAVY = _p(RC, 'grunt', 'ai', 'grunt_heavy')
R_GULTRA = _p(RC, 'grunt', 'ai', 'grunt_ultra')
R_NEEDLER = _p(RW, 'pistol', 'needler', 'needler')
R_NEEDLE_RIFLE = _p(RW, 'rifle', 'needle_rifle', 'needle_rifle')
R_PLASMA_PISTOL = _p(RW, 'pistol', 'plasma_pistol', 'plasma_pistol')
R_PLASMA_RIFLE = _p(RW, 'rifle', 'plasma_rifle', 'plasma_rifle')
R_REPEATER = _p(RW, 'rifle', 'plasma_repeater', 'plasma_repeater')
R_CONCUSSION = _p(RW, 'rifle', 'concussion_rifle', 'concussion_rifle')
R_SHOTGUN = _p(RW, 'rifle', 'shotgun', 'shotgun')
R_PR_BOLT = _p(RW, 'rifle', 'plasma_rifle', 'projectiles', 'plasma_rifle_bolt')
R_REP_BOLT = _p(RW, 'rifle', 'plasma_repeater', 'projectiles', 'plasma_repeater_bolt')
R_CONC_ROUND = _p(RW, 'rifle', 'concussion_rifle', 'projectiles', 'concussion_rifle_grenade')
R_MAGNUM_BULLET = _p(RW, 'pistol', 'magnum', 'projectiles', 'magnum_bullet')
R_RECHARGE_FACTOR = 100.0
R_BODY_FACTOR = 10.0
R_BOLT_SPEED = 12.0
R_HEAT_FUNCTION, R_HEAT_FACTOR = 'heat_generated_per_round', 0.5
#: (character, weapon) dealt to the cells that natively hold Elites, in this order
R_ELITE_CASES = ((R_ELITE, R_NEEDLER), (R_OFFICER, R_NEEDLER), (R_ULTRA, R_NEEDLER),
                 (R_ELITE, R_NEEDLE_RIFLE), (R_OFFICER, R_NEEDLE_RIFLE), (R_ULTRA, R_NEEDLE_RIFLE))
#: ... and to every other hostile cell on foot (Grunts, Jackals, Skirmishers)
R_GRUNT_CASES = ((R_GULTRA, R_PLASMA_PISTOL), (R_GRUNT, R_PLASMA_PISTOL), (R_GHEAVY, R_PLASMA_PISTOL))
#: Rate Of Fire per rank: None = the shipped row (ai\generic's), else the value on every difficulty
R_ROF = {R_ELITE: None, R_OFFICER: 10.0, R_ULTRA: 0.0, R_GRUNT: None, R_GHEAVY: 10.0, R_GULTRA: 0.0}
#: THE FIRST FIGHT, cell by cell. m20's script (f_court_spawn_control) places gr_court_cov_init
#: at once, the Phantom wave (sq_court_cov_w1_*) when four of them are left, and the elbow squads
#: at tv_court_elbow. The sq_intro_* squads are the intro cinematic's and are erased after it.
R_PLAN = {
    ('sq_court_cov_init_1', 0): (R_ELITE, R_NEEDLER),            # 1  blue Elite
    ('sq_court_cov_init_4', 0): (R_OFFICER, R_NEEDLER),          # 1  red Officer
    ('sq_court_cov_init_3', 0): (R_ULTRA, R_NEEDLER),            # 2  white Ultras
    ('sq_court_cov_init_1', 1): (R_GULTRA, R_PLASMA_PISTOL),     # 3  white Grunt Ultras
    ('sq_court_cov_init_2', 0): (R_GRUNT, R_PLASMA_PISTOL),      # 4  orange Grunts
    ('sq_court_cov_w1_1', 0): (R_ELITE, R_NEEDLE_RIFLE),         # Phantom wave: 1 blue Elite
    ('sq_court_cov_w1_2', 0): (R_OFFICER, R_NEEDLE_RIFLE),       # 1  red Officer
    ('sq_court_cov_w1_4', 0): (R_ULTRA, R_NEEDLE_RIFLE),         # 3  white Ultras
    ('sq_court_cov_w1_3', 0): (R_GHEAVY, R_PLASMA_PISTOL),       # 3  green Grunt Heavies
    ('sq_court_cov_elbow_1', 0): (R_GULTRA, R_PLASMA_PISTOL),    # the elbow: 2 white Grunt Ultras
    ('sq_court_cov_elbow_2', 0): (R_GHEAVY, R_PLASMA_PISTOL),    # 2  green Grunt Heavies
}
#: squads never dealt: the intro cinematic's
R_SKIP = ('sq_intro',)
#: allies that would kill the test enemies: their cells go onto the harmless Magnum
R_DISARM = ('spartan_kat', 'trooper')


def _reach_modules():
    import h3_enemy_weapons as ew
    import reach_armed_test as RT
    return ew, RT


def _own_firing_rows(m, ew, char_path, weapons, rof, report, burst=None, keep=False, leading=None):
    """Give `char_path` a PRIVATE Firing Pattern Properties block: ai\\generic's row of each of
    `weapons`, its Firing Patterns copied too, Rate Of Fire = `rof` on every element (one per
    difficulty). `burst` = (duration, duration max, separation, separation max) replaces the
    burst timing as well. The character's shipped block must be empty (it inherited the rows),
    unless `keep`: then its own rows stay and the new ones are appended. `leading` = {weapon path:
    value} sets Target Leading (+0x8, 'how much we lead moving targets') on that weapon's elements.
    `rof` and `burst` may each be a dict keyed by weapon path instead (one value per weapon)."""
    cb = tag(m, 'char', char_path)
    gen = tag(m, 'char', _p('ai', 'generic'))
    off, es, at = ew.GEN_FPP, 0x1C, 0xC
    have = max(0, m.i32(cb + off))
    if have and not keep:
        raise SystemExit('%s already owns firing rows: not handled' % char_path)
    own = bytes(m.data[hp._block_base(m, cb + off):hp._block_base(m, cb + off) + have * es]) if have else b''
    for k in range(have):
        w = (hp._tag_name_by_id(m, struct.unpack_from('<I', own, k * es + at)[0]) or '').lower()
        if w in [x.lower() for x in weapons]:
            raise SystemExit('%s already owns a row for %s' % (char_path, w))
    rows = {(hp._tag_name_by_id(m, m.u32(e + at)) or '').lower(): e
            for e in m.follow_all(gen, [off], [es], 'all')}
    src = []
    for w in weapons:
        e = rows.get(w.lower())
        if e is None:
            raise SystemExit('ai\\generic has no firing row for %s' % w)
        src.append((w, e, max(0, m.i32(e + 0x10)), hp._block_base(m, e + 0x10)))
    sizes = [(have + len(src)) * es] + [n * 0x40 for _w, _e, n, _b in src]
    got = hp._h3_reserve(m, sizes)
    if not got:
        raise SystemExit('no slack for the firing rows of %s' % char_path)
    m.data[got[0]:got[0] + have * es] = own
    for k, (w, e, n, pb) in enumerate(src):
        row = got[0] + (have + k) * es
        m.data[row:row + es] = m.data[e:e + es]
        pat = got[1 + k]
        m.data[pat:pat + n * 0x40] = m.data[pb:pb + n * 0x40]
        old = [round(_f32(m, pat + i * 0x40), 3) for i in range(n)]
        r = rof[w] if isinstance(rof, dict) else rof
        b = burst.get(w) if isinstance(burst, dict) else burst
        for i in range(n):
            struct.pack_into('<f', m.data, pat + i * 0x40, r)
            if b:
                struct.pack_into('<4f', m.data, pat + i * 0x40 + 0x20, *b)       # Burst Duration .. Separation Max
        if leading and w in leading:
            was = [round(_f32(m, pat + i * 0x40 + 0x8), 3) for i in range(n)]
            for i in range(n):
                struct.pack_into('<f', m.data, pat + i * 0x40 + 0x8, leading[w])
            report.append({'tag': 'char ' + _leaf(char_path), 'field': 'Target Leading, own row for ' + _leaf(w),
                           'old': was, 'new': leading[w],
                           'note': 'TEST 6: the enemy\'s own leading (0 = none, 1 = predict completely)'})
        struct.pack_into('<iI', m.data, row + 0x10, n, m.off2data(pat))
        report.append({'tag': 'char ' + _leaf(char_path), 'field': 'Rate Of Fire, own row for ' + _leaf(w),
                       'old': old, 'new': r,
                       'note': "copy of ai\\generic's row, %d difficulty elements, %s" % (
                           n, 'bursts %g s, %g s apart' % (b[0], b[2]) if b else 'bursts unchanged')})
    struct.pack_into('<iI', m.data, cb + off, have + len(src), m.off2data(got[0]))


def stage_reach(check=False):
    ew, RT = _reach_modules()
    src, dst, _live = paths('reach', R_GAME, R_LEVEL)
    if check:
        return dst, check_reach(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    VIT = 'Vitality Properties'

    # ---- TEST 1: opposite edits on two ranks, the third untouched ----
    F.put('char', R_ELITE, 'Shield Recharge Time', VIT, scale=R_RECHARGE_FACTOR,
          note='TEST 1: time x100, velocity untouched (blue Elite)')
    F.put('char', R_OFFICER, 'Runtime Shield Recharge Velocity', VIT, scale=1.0 / R_RECHARGE_FACTOR,
          note='TEST 1: velocity / 100, time untouched (red Elite Officer)')
    for c in (R_ELITE, R_OFFICER, R_ULTRA):
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', c, f, VIT, scale=R_BODY_FACTOR, note='aid: body x10 so the shield can be probed')
    # the ranks stay as dealt: no promotion to the next rank on a higher difficulty
    for c in (R_ELITE, R_OFFICER, R_GRUNT):
        cb = tag(m, 'char', c)
        was = hp._tag_name_by_id(m, m.u32(cb + ew.CHAR_MAJOR + 0xC))
        struct.pack_into('<I', m.data, cb + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)
        rep.append({'tag': 'char ' + _leaf(c), 'field': 'Major Character', 'old': _leaf(was), 'new': 'none',
                    'note': 'aid: no promotion, a dealt rank stays that rank'})

    # ---- TEST 2: Rate Of Fire by rank ----
    _own_firing_rows(m, ew, R_OFFICER, (R_NEEDLER, R_NEEDLE_RIFLE), R_ROF[R_OFFICER], rep)
    _own_firing_rows(m, ew, R_ULTRA, (R_NEEDLER, R_NEEDLE_RIFLE), R_ROF[R_ULTRA], rep)
    _own_firing_rows(m, ew, R_GHEAVY, (R_PLASMA_PISTOL,), R_ROF[R_GHEAVY], rep)
    _own_firing_rows(m, ew, R_GULTRA, (R_PLASMA_PISTOL,), R_ROF[R_GULTRA], rep)

    # ---- TEST 6: the lead time, on twin bolts ----
    for bolt in (R_PR_BOLT, R_REP_BOLT):
        for f in ('Initial Velocity', 'Final Velocity'):
            F.put('proj', bolt, f, value=R_BOLT_SPEED, note='TEST 6: both bolts the same slow speed')
    F.put('proj', R_REP_BOLT, 'Autoaim Leading Maximum Lead Time', value=0.0,
          note='TEST 6: Plasma Repeater = no lead time (the Plasma Rifle keeps 1.0)')
    F.put('proj', R_PR_BOLT, 'Autoaim Leading Maximum Lead Time', scale=1.0, note='TEST 6: kept')
    F.put('proj', R_CONC_ROUND, 'Autoaim Leading Maximum Lead Time', value=1.0,
          note='TEST 6: Concussion Rifle round, ships 0')

    # ---- TEST 8: the Plasma Repeater's heat, through the weapon's own object function ----
    wplug = F.reg.get('weap')
    hrows = hp.scale_function_output(m, R_GAME, 'weap', R_REPEATER, wplug, R_HEAT_FUNCTION, 'mul', R_HEAT_FACTOR)
    if not hrows or not all(r.get('ok') for r in hrows):
        raise SystemExit('the heat function was not written: %s' % hrows)
    for r in hrows:
        rep.append({'tag': r['tag'], 'field': 'function ' + R_HEAT_FUNCTION + ' (both output bounds)',
                    'old': round(r['old'], 6), 'new': round(r['new'], 6),
                    'note': 'TEST 8: half the heat a shot (the card writes x0.8 a pick)'})

    # ---- the scenario: Grunt Ultra into the palette, the cells dealt ----
    base = hp._scnr_base(m)
    pal = m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in pal]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '')
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    used = RT._used_chars(m, base)
    if R_GULTRA not in cnames:
        spare = [i for i, n in enumerate(cnames) if i not in used and _leaf(n) == 'elite_pilot']
        if not spare:
            raise SystemExit('no unused elite_pilot palette entry to hold the Grunt Ultra')
        datum = hp._h3_tag_datum(m, 'char', R_GULTRA)
        struct.pack_into('<I', m.data, pal[spare[-1]] + ew.CPAL_ID, datum)
        rep.append({'tag': 'scnr character palette', 'field': 'entry %d' % spare[-1], 'old': 'elite_pilot (unused)',
                    'new': 'grunt_ultra', 'note': 'TEST 7d / 2: the Grunt Ultra was in the cache only'})
        cnames[spare[-1]] = R_GULTRA

    def cidx(path):
        return cnames.index(path)

    def widx(path):
        return next(i for i, n in enumerate(wnames) if n.lower() == path.lower())

    ids = [m.u32(e + ew.CPAL_ID) for e in pal]
    friends, char_team = hp._player_friends(m, R_GAME, cnames, ids)
    # squads share cell blocks (one block, several squads): the planned squads get their own copy
    planned = {n for n, _c in R_PLAN}
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        blk = sq + ew.CELL_BLOCKS[0]
        n = max(0, m.i32(blk))
        if name in planned and n:
            got = hp._h3_reserve(m, [n * ew.CELL_ES])
            if not got:
                raise SystemExit('no slack for a private cell block of %s' % name)
            old = hp._block_base(m, blk)
            m.data[got[0]:got[0] + n * ew.CELL_ES] = m.data[old:old + n * ew.CELL_ES]
            struct.pack_into('<I', m.data, blk + 4, m.off2data(got[0]))
    cells = []
    for si, sq in enumerate(m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all')):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if any(w in name.lower() for w in RT.LATE_SQUADS):
            continue
        sps = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')
        steam = _i16(m, sq + ew.SQ_TEAM)
        for ci, cell in enumerate(m.follow_all(sq, [ew.CELL_BLOCKS[0]], [ew.CELL_ES], 'all')):
            if _i16(m, cell + RT.CELL_VEH) >= 0:
                continue
            chars = [_i16(m, e + ew.CELL_IDX)
                     for e in m.follow_all(cell, [ew.CELL_CHARS], [ew.CELL_ARR_ES], 'all')]
            types = set(ew.enemy_of(cnames[c]) if 0 <= c < len(cnames) else None for c in chars)
            if not chars or None in types or 'Marine' in types:
                continue
            team = steam if steam > 0 else (char_team[chars[0]] if chars[0] < len(char_team) else None)
            if team in friends:
                continue
            if any(name.lower().startswith(w) for w in R_SKIP):
                continue
            rank = 0 if (name, ci) in R_PLAN else 1
            mine = [sp for sp in sps if _i16(m, sp + ew.SP_CELL) == ci]
            cells.append((rank, si, ci, name, cell, mine, types == {'Elite'}))
    missing = set(R_PLAN) - {(c[3], c[2]) for c in cells}
    if missing:
        raise SystemExit('planned cells not found as hostile cells on foot: %s' % sorted(missing))
    cells.sort(key=lambda c: c[:3])
    ke = kg = 0
    done, dealt = set(), []
    for rank, si, ci, name, cell, mine, is_elite in cells:
        if cell in done:
            if (name, ci) in R_PLAN:
                raise SystemExit('planned cell %s/%d shares its block with a cell dealt before' % (name, ci))
            continue
        done.add(cell)
        if (name, ci) in R_PLAN:
            ch, wp = R_PLAN[(name, ci)]
        elif is_elite:
            ch, wp = R_ELITE_CASES[ke % len(R_ELITE_CASES)]
            ke += 1
        else:
            ch, wp = R_GRUNT_CASES[kg % len(R_GRUNT_CASES)]
            kg += 1
        RT._one(m, cell + ew.CELL_CHARS, cidx(ch))
        RT._one(m, cell + ew.CELL_WEAPS, widx(wp))
        struct.pack_into('<i', m.data, cell + ew.CELL_WEAPS + 0xC, 0)          # no secondary weapon
        for sp in mine:
            struct.pack_into('<hhh', m.data, sp + ew.SP_CHAR, -1, -1, -1)
            struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
        dealt.append('%s cell %d: %d x %s + %s' % (name, ci, _i16(m, cell + ew.CELL_COUNT), _leaf(ch), _leaf(wp)))

    # ---- aids ----
    aid = []
    RT.disarm_allies(m, aid, words=R_DISARM)    # Kat, troopers: a Magnum whose bullet does no damage ...
    F.put('proj', R_MAGNUM_BULLET, 'Maximum Range', value=0.3,
          note='aid: ... and never reaches a target (a hit might restart a shield delay)')
    for leaf in RT.PLAYER_MODELS:
        for _n, t in m.find_tags('hlmt', _p(RC, leaf)):
            for e in m.follow_all(t, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in RT.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                struct.pack_into('<f', m.data, t + RT.HLMT_ROOT_VITALITY, 1e6)
                aid.append('god shield: %s body + shield 1e6' % leaf)
    for _n, t in m.find_tags('matg', _p('globals', 'globals')):
        for e in m.follow_all(t, [RT.MATG_PLAYER], [RT.MATG_PLAYER_ES], 'all'):
            for off in RT.SPEED_FIELDS:
                struct.pack_into('<f', m.data, e + off, _f32(m, e + off) * 2.0)
            aid.append('player run / sneak x2')
    jpt = F.reg.get('jpt!')
    cheat = [p for p, _b in m.find_tags('jpt!', '*shotgun*') if 'melee' not in p]
    for p in cheat:
        for f in ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max'):
            fld = jpt.find(f, None, 0)
            o = tag(m, 'jpt!', p) + fld['offset']
            struct.pack_into('<f', m.data, o, _f32(m, o) * 1000.0)
        aid.append('cheat: %s damage x1000' % _leaf(p))
    placed = [R_SHOTGUN, R_PLASMA_RIFLE, R_REPEATER, R_CONCUSSION]
    for r in hp._apply_spawn_weapons(m, R_GAME, {'groups': [placed]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)

    for r in rep:
        print('   %-22s %-48s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    print('   cells dealt (%d), the first fight first:' % len(dealt))
    for d in dealt[:14]:
        print('      ' + d)
    for a in aid:
        print('   aid: ' + a)
    chk = check_reach(dst)
    log({'event': 'staged', 'kind': 'reach', 'game': R_GAME, 'level': 'm20 ONI: Sword Base', 'map': dst,
         'baseline': src, 'writes': rep, 'cells_dealt': len(dealt), 'first_cells': dealt[:14], 'aids': aid,
         'read_back': chk})
    return dst, chk


def check_reach(dst):
    """Re-read the staged copy: the values a person can compare with the report."""
    ew, _RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    out = {}
    for c in (R_ELITE, R_OFFICER, R_ULTRA):
        out[_leaf(c)] = {'Shield Recharge Delay Time': F.get('char', c, 'Shield Recharge Delay Time', 'Vitality Properties'),
                         'Shield Recharge Time': F.get('char', c, 'Shield Recharge Time', 'Vitality Properties'),
                         'Runtime Shield Recharge Velocity': F.get('char', c, 'Runtime Shield Recharge Velocity', 'Vitality Properties'),
                         'Normal Shield Vitality': F.get('char', c, 'Normal Shield Vitality', 'Vitality Properties'),
                         'Normal Body Vitality': F.get('char', c, 'Normal Body Vitality', 'Vitality Properties')}
    gen = tag(m, 'char', _p('ai', 'generic'))
    for c in (R_ELITE, R_OFFICER, R_ULTRA, R_GRUNT, R_GHEAVY, R_GULTRA):
        cb = tag(m, 'char', c)
        own = {}
        for src_tag in (cb, gen):
            for e in m.follow_all(src_tag, [ew.GEN_FPP], [0x1C], 'all'):
                w = _leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)))
                if w in ('needler', 'needle_rifle', 'plasma_pistol') and w not in own:
                    own[w] = ('own' if src_tag == cb else 'generic',
                              [round(_f32(m, x), 3) for x in m.follow_all(e, [0x10], [0x40], 'all')])
        out.setdefault(_leaf(c), {})['Rate Of Fire rows'] = own
    for pth in (R_PR_BOLT, R_REP_BOLT, R_CONC_ROUND):
        out[_leaf(pth)] = {f: F.get('proj', pth, f)[0] for f in
                           ('Initial Velocity', 'Final Velocity', 'Autoaim Leading Maximum Lead Time')}
    out['plasma_repeater ' + R_HEAT_FUNCTION] = [
        {'lower': round(lo, 6), 'upper': round(hi, 6)}
        for _leaf2, lo, hi, _off in hp.function_outputs(m, R_GAME, 'weap', R_REPEATER, F.reg.get('weap'),
                                                        R_HEAT_FUNCTION)]
    for k, v in out.items():
        print('   read back %-26s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, The Package (Rally Point Bravo)
# --------------------------------------------------------------------------------------------
P_LEVEL = 'm60'
P_ENGINEER = _p(RC, 'engineer', 'ai', 'engineer')
P_ENGINEER_MODEL = _p(RC, 'engineer', 'engineer')
P_NATIVE = 'sq_ice_engineer_00'
P_BODY, P_SHIELD = 400.0, 60.0
#: palette entries no squad uses: they take the copies of the Engineer tag
P_SLOT_LEAVES = ('trooper_pilot', 'null_human_flying')
#: THE ENGINEERS. The battle's script places sq_ice_banshee_00 and _03 when it starts and lets
#: every AI disregard them; its spawner places another Banshee squad whenever fewer than two of
#: the group are alive. Each squad becomes one Engineer:
#:   label: (squads, host tag of the copy or None = the shipped tag, Detonation Shield Threshold,
#:           Detonation Body Vitality, spawn shifts)
#: a host is a character of another mission that m60 carries loose (in no palette entry, nobody's
#: parent or Major, its tag resident in every zone set)
P_VARIANTS = (
    ('A', ('sq_ice_banshee_00',), None, None, None, ((0.0, 0.0, 0.0),)),
    ('B', ('sq_ice_banshee_03',), 'generic_m35_railride', None, 300.0, ((2.5, 0.0, 0.0),)),
    ('C', ('sq_ice_banshee_01', 'sq_ice_banshee_02', 'sq_ice_banshee_04', 'sq_ice_banshee_05'),
     'generic_m45_rocket', 30.0, 300.0, ((-2.5, 0.0, 0.0), (0.0, 2.5, 0.0), (0.0, -2.5, 0.0), (2.5, 2.5, 0.0))),
)


def stage_package(check=False):
    ew, RT = _reach_modules()
    src, dst, _live = paths('package', R_GAME, P_LEVEL)
    if check:
        return dst, check_package(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    print('   buffs:', '; '.join(SG.reach_test_buffs(work)), flush=True)   # god shield, run x2, DMR x1000
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    pal = m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in pal]
    used = RT._used_chars(m, base)
    slots = [i for i, n in enumerate(cnames) if i not in used and _leaf(n) in P_SLOT_LEAVES]

    # every Engineer: the same body and shield (the copies share the Vitality block)
    VIT = 'Vitality Properties'
    for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
        F.put('char', P_ENGINEER, f, VIT, value=P_BODY, note='aid: every Engineer, body 400')
    for f in ('Normal Shield Vitality', 'Legendary Shield Vitality'):
        F.put('char', P_ENGINEER, f, VIT, value=P_SHIELD, note='aid: every Engineer, shield 60 (0 = the model\'s 300)')
    F.put('hlmt', P_ENGINEER_MODEL, 'Maximum Shield Vitality', 'Old Damage Info', value=P_SHIELD,
          note='aid: the model\'s own shield figure, the same 60')

    eng = tag(m, 'char', P_ENGINEER)
    plug = F.reg.get('char')
    f_body = plug.find('Detonation Body Vitality', 'Engineer Properties', 0)
    f_shield = plug.find('Detonation Shield Threshold', 'Engineer Properties', 0)
    boff, bes = f_body['block_offsets'][0], f_body['block_sizes'][0]
    if max(0, m.i32(eng + boff)) != 1:
        raise SystemExit('Engineer Properties has %d elements, expected 1' % m.i32(eng + boff))
    squads = {bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1'): sq
              for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all')}
    nat = squads[P_NATIVE]
    eng_i = cnames.index(P_ENGINEER)
    for label, names, host_leaf, shield_thr, body_thr, shifts in P_VARIANTS:
        ci = eng_i
        if host_leaf:
            # the Engineer's root over a loose tag, with its OWN Engineer Properties element
            host_path = next(pth for pth, _b in m.find_tags('char', '*') if _leaf(pth) == host_leaf)
            if host_path in cnames:
                raise SystemExit('%s is in the palette: not a free host' % host_path)
            for pth, cb in m.find_tags('char', '*'):
                for off in (0x4, ew.CHAR_MAJOR):
                    if (hp._tag_name_by_id(m, m.u32(cb + off + 0xC)) or '') == host_path:
                        raise SystemExit('%s is the parent or Major of %s: not a free host' % (host_path, pth))
            host = tag(m, 'char', host_path)
            m.data[host:host + ew.CHAR_ROOT] = m.data[eng:eng + ew.CHAR_ROOT]
            got = hp._h3_reserve(m, [bes])
            if not got:
                raise SystemExit('no slack for the Engineer Properties copy')
            old = hp._block_base(m, eng + boff)
            m.data[got[0]:got[0] + bes] = m.data[old:old + bes]
            for fld, val in ((f_shield, shield_thr), (f_body, body_thr)):
                if val is not None:
                    was = _f32(m, got[0] + fld['offset'])
                    struct.pack_into('<f', m.data, got[0] + fld['offset'], val)
                    rep.append({'tag': 'char %s (= Engineer %s)' % (host_leaf, label), 'field': fld['name'],
                                'old': round(was, 4), 'new': val,
                                'note': 'TEST 3: a copy of the Engineer tag with its own Engineer Properties'})
            struct.pack_into('<I', m.data, host + boff + 4, m.off2data(got[0]))
            if not slots:
                raise SystemExit('no unused palette entry left for Engineer %s' % label)
            ci = slots.pop(0)
            struct.pack_into('<I', m.data, pal[ci] + ew.CPAL_ID, hp._h3_tag_datum(m, 'char', host_path))
            rep.append({'tag': 'scnr character palette', 'field': 'entry %d' % ci,
                        'old': _leaf(cnames[ci]) + ' (unused)', 'new': host_leaf,
                        'note': 'TEST 3: the palette entry of Engineer %s' % label})
        for name, shift in zip(names, shifts):
            sq = squads[name]
            # zone / objective / task / folder and every block (formations, spawn points, cells): the
            # Engineer squad's; name, flags, team and squad group stay the Banshee squad's, so the
            # script's counts of gr_ice_banshees keep working
            m.data[sq + 0x28:sq + ew.SQ_ES] = m.data[nat + 0x28:nat + ew.SQ_ES]
            sizes = [ew.SP_ES, ew.CELL_ES, ew.CELL_ES]
            got = hp._h3_reserve(m, sizes)
            if not got:
                raise SystemExit('no slack for the spawn point and cells of %s' % name)
            for dst_off, blk, es in zip(got, (ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]), sizes):
                if max(0, m.i32(sq + blk)) != 1:
                    raise SystemExit('%s: block +0x%X has %d elements, expected 1' % (name, blk, m.i32(sq + blk)))
                old = hp._block_base(m, sq + blk)
                m.data[dst_off:dst_off + es] = m.data[old:old + es]
                struct.pack_into('<I', m.data, sq + blk + 4, m.off2data(dst_off))
            x, y, z = struct.unpack_from('<fff', m.data, got[0] + 0x14)
            struct.pack_into('<fff', m.data, got[0] + 0x14, x + shift[0], y + shift[1], z + shift[2])
            for cell in got[1:]:
                RT._one(m, cell + ew.CELL_CHARS, ci)
            rep.append({'tag': 'scnr squad ' + name, 'field': 'spawn point, cells, objective',
                        'old': '1 Banshee', 'new': 'Engineer %s at (%.1f, %.1f, %.1f)'
                        % (label, x + shift[0], y + shift[1], z + shift[2]),
                        'note': "TEST 3: sq_ice_engineer_00's blocks, private copies"})
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-40s %-30s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    chk = check_package(dst)
    log({'event': 'staged', 'kind': 'package', 'game': R_GAME, 'level': 'm60 The Package, Rally Point Bravo',
         'map': dst, 'baseline': src, 'writes': rep, 'read_back': chk})
    return dst, chk


def check_package(dst):
    ew, _RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    out = {}
    tags = [('A', P_ENGINEER)] + [(lab, next(pth for pth, _b in m.find_tags('char', '*') if _leaf(pth) == host))
                                  for lab, _n, host, _s, _b2, _sh in P_VARIANTS if host]
    for label, c in tags:
        k = 'Engineer %s (%s)' % (label, _leaf(c))
        out[k] = {f: F.get('char', c, f, 'Engineer Properties')[0] for f in
                  ('Detonation Shield Threshold', 'Detonation Body Vitality', 'Proximity Radius',
                   'Death Height', 'Death Rise Time', 'Death Detonation Time')}
        out[k].update({f: F.get('char', c, f, 'Vitality Properties')[0] for f in
                       ('Normal Body Vitality', 'Normal Shield Vitality', 'Legendary Body Vitality')})
        out[k]['unit'] = _leaf(hp._tag_name_by_id(m, m.u32(tag(m, 'char', c) + 0x14 + 0xC)))
    base = hp._scnr_base(m)
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    watch = {P_NATIVE} | {n for _l, names, _h, _s, _b, _sh in P_VARIANTS for n in names}
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if name in watch:
            sps = [tuple(round(v, 1) for v in struct.unpack_from('<fff', m.data, sp + 0x14))
                   for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')]
            cells = []
            for off in ew.CELL_BLOCKS:
                for cell in m.follow_all(sq, [off], [ew.CELL_ES], 'all'):
                    cells.append('%d x %s' % (_i16(m, cell + ew.CELL_COUNT), ','.join(
                        _leaf(cnames[_i16(m, e + ew.CELL_IDX)])
                        for e in m.follow_all(cell, [ew.CELL_CHARS], [ew.CELL_ARR_ES], 'all'))))
            out['squad ' + name] = {'spawn points': sps, 'cells': cells, 'group': _i16(m, sq + 0x26),
                                    'objective': _i16(m, sq + 0x2A)}
    for k, v in out.items():
        print('   read back %-38s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, ONI: Sword Base again: the rates made countable
# --------------------------------------------------------------------------------------------
R_GENERAL = _p(RC, 'elite', 'ai', 'elite_general')
R_AR = _p(RW, 'rifle', 'assault_rifle', 'assault_rifle')
R_SPIKE = _p(RW, 'rifle', 'spike_rifle', 'spike_rifle')
#: trigger pulls a second by rank (0 = held)
ROF_N = ((R_ELITE, 1.0), (R_GENERAL, 2.0), (R_OFFICER, 6.0), (R_ULTRA, 0.0))
ROF_BURST = (6.0, 6.0, 1.5, 1.5)
ROF_NEEDLER_RATE = 2.0                 # flat: the weapon's own rate
ROF_RAMP = (1.0, 3.0, 3.0)             # Plasma Rifle: rounds a second at the foot, at the top, seconds to climb
ROF_HEAT_FACTOR = 0.1
#: first fight = the Needler four (and four Grunts on Plasma Pistols, so every needle is an
#: Elite's); the Phantom wave, which the script sends when four enemies are left = the Plasma Rifle four
ROF_PLAN = {
    ('sq_court_cov_init_1', 0): (R_ELITE, R_NEEDLER),
    ('sq_court_cov_init_4', 0): (R_GENERAL, R_NEEDLER),
    ('sq_court_cov_init_3', 0): (R_OFFICER, R_NEEDLER),
    ('sq_court_cov_init_1', 1): (R_ULTRA, R_NEEDLER),
    ('sq_court_cov_init_2', 0): (R_GRUNT, R_PLASMA_PISTOL),
    ('sq_court_cov_w1_1', 0): (R_ELITE, R_PLASMA_RIFLE),
    ('sq_court_cov_w1_2', 0): (R_GENERAL, R_PLASMA_RIFLE),
    ('sq_court_cov_w1_3', 0): (R_OFFICER, R_PLASMA_RIFLE),
    ('sq_court_cov_w1_4', 0): (R_ULTRA, R_PLASMA_RIFLE),
}
#: cells that keep their shipped head count (every other planned cell is one Elite)
ROF_KEEP_COUNT = (('sq_court_cov_init_2', 0),)


def _reach_aids(m, F, RT, placed):
    """Kat and the troopers harmless, god shield, run x2, the x1000 Shotgun, weapons at the start."""
    aid = []
    RT.disarm_allies(m, aid, words=R_DISARM)
    F.put('proj', R_MAGNUM_BULLET, 'Maximum Range', value=0.3, note='aid: the allies\' Magnum reaches nothing')
    for leaf in RT.PLAYER_MODELS:
        for _n, t in m.find_tags('hlmt', _p(RC, leaf)):
            for e in m.follow_all(t, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in RT.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                struct.pack_into('<f', m.data, t + RT.HLMT_ROOT_VITALITY, 1e6)
                aid.append('god shield: %s body + shield 1e6' % leaf)
    for _n, t in m.find_tags('matg', _p('globals', 'globals')):
        for e in m.follow_all(t, [RT.MATG_PLAYER], [RT.MATG_PLAYER_ES], 'all'):
            for off in RT.SPEED_FIELDS:
                struct.pack_into('<f', m.data, e + off, _f32(m, e + off) * 2.0)
            aid.append('player run / sneak x2')
    jpt = F.reg.get('jpt!')
    for p in [p for p, _b in m.find_tags('jpt!', '*shotgun*') if 'melee' not in p]:
        for f in ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max'):
            o = tag(m, 'jpt!', p) + jpt.find(f, None, 0)['offset']
            struct.pack_into('<f', m.data, o, _f32(m, o) * 1000.0)
        aid.append('cheat: %s damage x1000' % _leaf(p))
    for r in hp._apply_spawn_weapons(m, R_GAME, {'groups': [placed]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    return aid


def stage_rof(check=False):
    ew, RT = _reach_modules()
    src, dst, _live = paths('rof', R_GAME, R_LEVEL)
    if check:
        return dst, check_rof(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    BAR = 'Barrels'

    # ---- TEST 2b: the two weapons, slow enough to count ----
    for f, v in (('Rounds Per Second', ROF_NEEDLER_RATE), ('Rounds Per Second Max', ROF_NEEDLER_RATE),
                 ('Acceleration Time', 0.0), ('Rate Of Fire Acceleration Rate', 30.0),
                 ('Deceleration Time', 0.0), ('Rate Of Fire Deceleration Rate', 30.0),
                 ('Fire Recovery Time', 0.0)):
        F.put('weap', R_NEEDLER, f, BAR, value=v, note='TEST 2b: the Needler, a flat 2 rounds a second')
    foot, top, climb = ROF_RAMP
    for f, v in (('Rounds Per Second', foot), ('Rounds Per Second Max', top),
                 ('Acceleration Time', climb), ('Rate Of Fire Acceleration Rate', 1.0 / climb),
                 ('Deceleration Time', 1.0), ('Rate Of Fire Deceleration Rate', 1.0),
                 ('Fire Recovery Time', 0.0), ('Heat Generated Per Round', 0.0)):
        F.put('weap', R_PLASMA_RIFLE, f, BAR, value=v,
              note='TEST 2b: the Plasma Rifle, 1 round a second rising to 3 over 3 s held, no heat')
    for c, n in ROF_N:
        _own_firing_rows(m, ew, c, (R_NEEDLER, R_PLASMA_RIFLE), n, rep, burst=ROF_BURST, keep=(c == R_ELITE))
    for c in (R_ELITE, R_OFFICER, R_GRUNT):
        cb = tag(m, 'char', c)
        was = hp._tag_name_by_id(m, m.u32(cb + ew.CHAR_MAJOR + 0xC))
        struct.pack_into('<I', m.data, cb + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)
        rep.append({'tag': 'char ' + _leaf(c), 'field': 'Major Character', 'old': _leaf(was), 'new': 'none',
                    'note': 'aid: no promotion, a dealt rank stays that rank'})

    # ---- TEST 8 again: a tenth of the heat ----
    hrows = hp.scale_function_output(m, R_GAME, 'weap', R_REPEATER, F.reg.get('weap'), R_HEAT_FUNCTION, 'mul',
                                     ROF_HEAT_FACTOR)
    if not hrows or not all(r.get('ok') for r in hrows):
        raise SystemExit('the heat function was not written: %s' % hrows)
    for r in hrows:
        rep.append({'tag': r['tag'], 'field': 'function ' + R_HEAT_FUNCTION + ' (both output bounds)',
                    'old': round(r['old'], 6), 'new': round(r['new'], 6), 'note': 'TEST 8: a tenth of the heat a shot'})

    # ---- TEST 9: ramp time against its runtime rate, opposite edits on two weapons ----
    for f, v in (('Rounds Per Second', 3.0), ('Rounds Per Second Max', 10.0), ('Acceleration Time', 3.0)):
        F.put('weap', R_AR, f, BAR, value=v, note='TEST 9: Assault Rifle, the TIME says 3 s (rate untouched)')
    F.put('weap', R_AR, 'Rate Of Fire Acceleration Rate', BAR, scale=1.0, note='TEST 9: untouched')
    for f, v in (('Rounds Per Second', 3.0), ('Rounds Per Second Max', 8.0),
                 ('Rate Of Fire Acceleration Rate', 1.0 / 3.0)):
        F.put('weap', R_SPIKE, f, BAR, value=v, note='TEST 9: Spike Rifle, the RATE says 3 s (time untouched)')
    F.put('weap', R_SPIKE, 'Acceleration Time', BAR, scale=1.0, note='TEST 9: untouched')

    # ---- the scenario: the eight Elites and four Grunts of the first two waves ----
    base = hp._scnr_base(m)
    pal = m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in pal]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '')
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    planned = {n for n, _c in ROF_PLAN}
    dealt = []
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if name not in planned:
            continue
        blk = sq + ew.CELL_BLOCKS[0]
        n = max(0, m.i32(blk))
        got = hp._h3_reserve(m, [n * ew.CELL_ES])                # a private cell block (they are shared)
        if not got:
            raise SystemExit('no slack for a private cell block of %s' % name)
        old = hp._block_base(m, blk)
        m.data[got[0]:got[0] + n * ew.CELL_ES] = m.data[old:old + n * ew.CELL_ES]
        struct.pack_into('<I', m.data, blk + 4, m.off2data(got[0]))
        sps = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')
        for ci in range(n):
            if (name, ci) not in ROF_PLAN:
                continue
            cell = got[0] + ci * ew.CELL_ES
            ch, wp = ROF_PLAN[(name, ci)]
            RT._one(m, cell + ew.CELL_CHARS, cnames.index(ch))
            RT._one(m, cell + ew.CELL_WEAPS, next(i for i, w in enumerate(wnames) if w.lower() == wp.lower()))
            struct.pack_into('<i', m.data, cell + ew.CELL_WEAPS + 0xC, 0)
            if (name, ci) not in ROF_KEEP_COUNT:
                struct.pack_into('<h', m.data, cell + ew.CELL_COUNT, 1)
            for sp in sps:
                if _i16(m, sp + ew.SP_CELL) == ci:
                    struct.pack_into('<hhh', m.data, sp + ew.SP_CHAR, -1, -1, -1)
                    struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
            dealt.append('%s cell %d: %d x %s + %s' % (name, ci, _i16(m, cell + ew.CELL_COUNT), _leaf(ch), _leaf(wp)))
    if len(dealt) != len(ROF_PLAN):
        raise SystemExit('dealt %d of %d planned cells' % (len(dealt), len(ROF_PLAN)))
    aid = _reach_aids(m, F, RT, [R_SHOTGUN, R_REPEATER, R_SPIKE])
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-22s %-44s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    print('   cells dealt (%d):' % len(dealt))
    for d in dealt:
        print('      ' + d)
    for a in aid:
        print('   aid: ' + a)
    chk = check_rof(dst)
    log({'event': 'staged', 'kind': 'rof', 'game': R_GAME, 'level': 'm20 ONI: Sword Base', 'map': dst,
         'baseline': src, 'writes': rep, 'cells': dealt, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_rof(dst):
    ew, _RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    out = {}
    for w in (R_NEEDLER, R_PLASMA_RIFLE, R_AR, R_SPIKE):
        out[_leaf(w)] = {f: round(F.get('weap', w, f, 'Barrels')[0], 4) for f in
                         ('Rounds Per Second', 'Rounds Per Second Max', 'Acceleration Time',
                          'Rate Of Fire Acceleration Rate', 'Fire Recovery Time', 'Heat Generated Per Round')}
    for c, _n in ROF_N:
        rows = {}
        for e in m.follow_all(tag(m, 'char', c), [ew.GEN_FPP], [0x1C], 'all'):
            w = _leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)))
            if w in ('needler', 'plasma_rifle'):
                rows[w] = [(round(_f32(m, x), 3), round(_f32(m, x + 0x20), 2), round(_f32(m, x + 0x28), 2))
                           for x in m.follow_all(e, [0x10], [0x40], 'all')]
        out[_leaf(c) + ' (rate, burst s, gap s)'] = rows
    out['plasma_repeater ' + R_HEAT_FUNCTION] = [
        {'lower': round(lo, 6), 'upper': round(hi, 6)}
        for _l, lo, hi, _o in hp.function_outputs(m, R_GAME, 'weap', R_REPEATER, F.reg.get('weap'), R_HEAT_FUNCTION)]
    for k, v in out.items():
        print('   read back %-38s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, Lone Wolf: stations
# --------------------------------------------------------------------------------------------
A_LEVEL = 'm70_bonus'
A_N = ((R_ELITE, 1.0), (R_GENERAL, 2.0), (R_OFFICER, 5.0), (R_ULTRA, 0.0))
A_BURST = (6.0, 6.0, 1.5, 1.5)
A_RANGE = 8.0                           # Maximum Firing Range of the three test weapons
A_START_CLEAR = 14.0                    # nobody within this of the player start
#: station positions come from these squads' own spawn points (infantry ground, walked by the level)
A_POOL = ('sq_top_0', 'sq_bot_0', 'sq_left_0', 'sq_right_0')
#: the spawner of the fourth direction is never woken
A_UNWOKEN = 'sc_spawn_left'
A_SCRIPT = 'f_cs_hill_phantom_init'     # the command script cut down to "stand and shoot"
#: squad -> weapon of its four stations (esc0_01..04 = the four ranks in A_N's order)
A_SQUADS = (('sq_top_01', R_NEEDLER), ('sq_right_01', R_PLASMA_RIFLE), ('sq_bot_01', R_NEEDLE_RIFLE))
#: squads the level places WHOLE (never by spawn point name): emptied
A_EMPTY = ('sq_hill_phantom', 'sq_tuningfork', 'wraith', 'sq_hill_cov_w')


def _stand_and_shoot(m, report, unwoken=None):
    """Cut the level's f_cs_hill_phantom_init down to
        (cs_enable_looking 1) (cs_enable_targeting 1) (sleep_forever)
    by pointing its second statement's `next` at a compiled (sleep_forever) call that already
    exists in the map (the way reach_scripts.skip_space reuses a node). A command script leaves
    autonomous MOVING off unless it turns it on, so the actor stands, looks, targets and fires."""
    import hud_titles as ht
    import reach_scripts as rs
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    if not t.ok():
        raise SystemExit('no compiled scripts')
    so, se, ro, _kind = ht.SCRIPTS[R_GAME]
    idx = root = None
    for k, e in enumerate(m.follow_all(base, [so], [se], 'all')):
        if m.resolve_stringid(m.u32(e)) == A_SCRIPT:
            idx, root = k, m.u32(e + ro)
    if idx is None:
        raise SystemExit('script %s not found' % A_SCRIPT)
    begin = t.at(root & 0xFFFF)
    s1 = t.at(begin['child'])['next'] & 0xFFFF            # first statement of the begin block
    s2 = t.at(s1)['next'] & 0xFFFF

    def verb(g):
        return t.at(t.at(g)['child'])['string']
    if (verb(s1), verb(s2)) != ('cs_enable_looking', 'cs_enable_targeting'):
        raise SystemExit('%s does not open as expected: %s, %s' % (A_SCRIPT, verb(s1), verb(s2)))
    parent, _pred = rs._index(t)
    bare = [g for g, args in rs._calls(t, 'sleep_forever', parent) if not args]
    if not bare:
        raise SystemExit('no bare (sleep_forever) call to reuse')
    g = bare[0]
    was = t.at(s2)['next']
    t.set_next(s2, (t.at(g)['salt'] << 16) | g)
    report.append({'tag': 'scnr script ' + A_SCRIPT, 'field': 'statement after (cs_enable_targeting 1)',
                   'old': '(%s ...)' % verb(was & 0xFFFF), 'new': '(sleep_forever)',
                   'note': 'aid: a stand-and-shoot command script, moving never enabled'})
    if unwoken is not None and not unwoken:
        return idx                                   # the caller cuts sc_spawn_start itself
    wakes = [g2 for g2, args in rs._calls(t, 'wake', parent) if args and args[0]['string'] == A_UNWOKEN]
    if len(wakes) != 1:
        raise SystemExit('expected one (wake %s), found %d' % (A_UNWOKEN, len(wakes)))
    how = ht._skip(t, wakes[0])
    if not how:
        raise SystemExit('(wake %s) could not be skipped' % A_UNWOKEN)
    report.append({'tag': 'scnr script sc_spawn_start', 'field': '(wake %s)' % A_UNWOKEN, 'old': 'called',
                   'new': 'skipped', 'note': 'aid: three directions = twelve stations (%s)' % how})
    return idx


def stage_arena(check=False):
    import math
    ew, RT = _reach_modules()
    src, dst, _live = paths('arena', R_GAME, A_LEVEL)
    if check:
        return dst, check_arena(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    BAR = 'Barrels'

    # ---- the three weapons ----
    flat = (('Rounds Per Second', 2.0), ('Rounds Per Second Max', 2.0), ('Acceleration Time', 0.0),
            ('Rate Of Fire Acceleration Rate', 30.0), ('Deceleration Time', 0.0),
            ('Rate Of Fire Deceleration Rate', 30.0))
    for f, v in flat + (('Fire Recovery Time', 0.0),):
        F.put('weap', R_NEEDLER, f, BAR, value=v, note='Needler: a flat 2 rounds a second, no recovery')
    for f, v in flat + (('Fire Recovery Time', 0.5), ('Heat Generated Per Round', 0.0)):
        F.put('weap', R_PLASMA_RIFLE, f, BAR, value=v, note='Plasma Rifle: a flat 2 rounds a second, recovery 0.5 s, no heat')
    for f, v in (('Rounds Per Second', 1.0), ('Rounds Per Second Max', 3.0), ('Acceleration Time', 3.0),
                 ('Rate Of Fire Acceleration Rate', 1.0 / 3.0), ('Deceleration Time', 1.0),
                 ('Rate Of Fire Deceleration Rate', 1.0), ('Fire Recovery Time', 0.0)):
        F.put('weap', R_NEEDLE_RIFLE, f, BAR, value=v, note='Needle Rifle: 1 round a second rising to 3 over 3 s held')
    wplug = F.reg.get('weap')
    nb = tag(m, 'weap', R_NEEDLE_RIFLE)
    for f in ('Shots Per Fire', 'Shots Per Fire Max'):
        fld = wplug.find(f, BAR, 0)
        for e in m.follow_all(nb, fld['block_offsets'], fld['block_sizes'], 'all'):
            was = _i16(m, e + fld['offset'])
            struct.pack_into('<h', m.data, e + fld['offset'], 0)
            rep.append({'tag': 'weap needle_rifle', 'field': f, 'old': was, 'new': 0,
                        'note': 'Needle Rifle: fires while held (an automatic for this test)'})

    # ---- the ranks: rows, immortal, no promotion ----
    cplug = F.reg.get('char')
    for c, n in A_N:
        _own_firing_rows(m, ew, c, (R_NEEDLER, R_PLASMA_RIFLE, R_NEEDLE_RIFLE), n, rep, burst=A_BURST,
                         keep=(c == R_ELITE))
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', c, f, 'Vitality Properties', value=1e6, note='aid: a station cannot die')
    for c in (R_ELITE, R_OFFICER):
        cb = tag(m, 'char', c)
        struct.pack_into('<I', m.data, cb + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)
    # the weapons' reach in enemy hands: every Weapons Properties row that names one of the three
    fr = cplug.find('Maximum Firing Range', 'Weapons Properties', 0)
    want = {R_NEEDLER.lower(), R_PLASMA_RIFLE.lower(), R_NEEDLE_RIFLE.lower()}
    for cpath, cb in m.find_tags('char', '*'):
        for e in m.follow_all(cb, fr['block_offsets'], fr['block_sizes'], 'all'):
            w = (hp._tag_name_by_id(m, m.u32(e + 0x10)) or '').lower()
            if w in want:
                was = _f32(m, e + fr['offset'])
                struct.pack_into('<f', m.data, e + fr['offset'], A_RANGE)
                rep.append({'tag': 'char ' + _leaf(cpath), 'field': 'Maximum Firing Range, ' + _leaf(w),
                            'old': round(was, 2), 'new': A_RANGE, 'note': 'aid: a station fires only at close range'})

    # ---- the stand-and-shoot command script ----
    script_idx = _stand_and_shoot(m, rep)

    # ---- the scenario ----
    base = hp._scnr_base(m)
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    pstart = struct.unpack_from('<fff', m.data, m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0])
    squads, pool, emptied = {}, [], []
    script_sid = None
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        squads[name] = sq
        sps = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')
        for sp in sps:
            if m.resolve_stringid(m.u32(sp + 0x5C)) == A_SCRIPT:
                script_sid = m.u32(sp + 0x5C)
        if any(w in name for w in A_EMPTY):
            for off in (0x30, ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]):
                struct.pack_into('<i', m.data, sq + off, 0)
            emptied.append(name)
        elif name.startswith(A_POOL):
            pool += [struct.unpack_from('<fff', m.data, sp + 0x14) for sp in sps]      # infantry ground
    if script_sid is None:
        raise SystemExit('no spawn point names %s' % A_SCRIPT)
    # twelve of those positions, as far from each other as they go (farthest-point sampling), in
    # the order of a walk round the start
    need = len(A_SQUADS) * len(A_N)
    cand = [q for q in sorted(set(pool)) if math.dist(q[:2], pstart[:2]) >= A_START_CLEAR]
    spots = [max(cand, key=lambda q: math.dist(q[:2], pstart[:2]))]
    while len(spots) < need:
        spots.append(max(cand, key=lambda q: min(math.dist(q[:2], s2[:2]) for s2 in spots)))
    spots.sort(key=lambda q: math.atan2(q[1] - pstart[1], q[0] - pstart[0]))
    stations = []
    k = 0
    for sname, weapon in A_SQUADS:
        sq = squads[sname]
        wi = wnames.index(weapon.lower())
        by_name = {m.resolve_stringid(m.u32(sp + 0xC)): sp for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')}
        for j, (c, n) in enumerate(A_N):
            sp = by_name['esc0_%02d' % (j + 1)]
            x, y, z = spots[k]
            k += 1
            struct.pack_into('<fff', m.data, sp + 0x14, x, y, z)
            struct.pack_into('<hhhh', m.data, sp + ew.SP_CHAR, cnames.index(c), wi, -1, -1)   # char, weapon, 2nd, equipment
            struct.pack_into('<h', m.data, sp + 0x3E, 0)                                     # no grenades
            struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
            struct.pack_into('<I', m.data, sp + 0x5C, script_sid)
            struct.pack_into('<h', m.data, sp + 0x60, script_idx)
            stations.append('%s/esc0_%02d: %s + %s, %g pulls a second, at (%.0f, %.0f, %.0f), %.0f wu from the start'
                            % (sname, j + 1, _leaf(c), _leaf(weapon), n, x, y, z, math.dist((x, y), pstart[:2])))
    # ---- aids: god shield, run x2 ----
    aid = ['emptied (placed whole by the scripts): %d squads' % len(emptied)]
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            for e in m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in RT.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                struct.pack_into('<f', m.data, tb + RT.HLMT_ROOT_VITALITY, 1e6)
                aid.append('god shield: %s body + shield 1e6' % leaf)
    for _n, tb in m.find_tags('matg', _p('globals', 'globals')):
        for e in m.follow_all(tb, [RT.MATG_PLAYER], [RT.MATG_PLAYER_ES], 'all'):
            for off in RT.SPEED_FIELDS:
                struct.pack_into('<f', m.data, e + off, _f32(m, e + off) * 2.0)
        aid.append('player run / sneak x2')
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-26s %-44s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for st in stations:
        print('   station ' + st)
    for a in aid:
        print('   aid: ' + a)
    chk = check_arena(dst)
    log({'event': 'staged', 'kind': 'arena', 'game': R_GAME, 'level': 'm70_bonus Lone Wolf', 'map': dst,
         'baseline': src, 'writes': rep, 'stations': stations, 'emptied': emptied, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_arena(dst):
    import math
    import hud_titles as ht
    ew, RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    out = {}
    for w in (R_NEEDLER, R_PLASMA_RIFLE, R_NEEDLE_RIFLE):
        out[_leaf(w)] = {f: round(F.get('weap', w, f, 'Barrels')[0], 4) for f in
                         ('Rounds Per Second', 'Rounds Per Second Max', 'Acceleration Time',
                          'Rate Of Fire Acceleration Rate', 'Fire Recovery Time')}
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _k = ht.SCRIPTS[R_GAME]
    for e in m.follow_all(base, [so], [se], 'all'):
        if m.resolve_stringid(m.u32(e)) == A_SCRIPT:
            verbs, g = [], t.at(t.at(m.u32(e + ro) & 0xFFFF)['child'])['next']
            while g != ht.TERMINATOR and len(verbs) < 6:
                r = t.at(g & 0xFFFF)
                verbs.append(t.at(r['child'])['string'])
                g = r['next']
            out['script ' + A_SCRIPT] = verbs
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    pts = []
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if name in [n for n, _w in A_SQUADS]:
            for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
                nm = m.resolve_stringid(m.u32(sp + 0xC))
                if nm.startswith('esc0'):
                    pos = struct.unpack_from('<fff', m.data, sp + 0x14)
                    pts.append(pos)
                    out['%s/%s' % (name, nm)] = '%s + %s, script %s (#%d)' % (
                        _leaf(cnames[_i16(m, sp + ew.SP_CHAR)]), _leaf(wnames[_i16(m, sp + ew.SP_WEAP)]),
                        m.resolve_stringid(m.u32(sp + 0x5C)), _i16(m, sp + 0x60))
    out['closest two stations (wu)'] = round(min(math.dist(a[:2], b[:2]) for i, a in enumerate(pts) for b in pts[:i]), 1)
    for c, _n in A_N:
        rows = {}
        for e in m.follow_all(tag(m, 'char', c), [ew.GEN_FPP], [0x1C], 'all'):
            w = _leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)))
            if w in ('needler', 'plasma_rifle', 'needle_rifle'):
                rows[w] = sorted({round(_f32(m, x), 3) for x in m.follow_all(e, [0x10], [0x40], 'all')})
        out[_leaf(c) + ' pulls a second'] = rows
    for k2, v in out.items():
        print('   read back %-34s %s' % (k2, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, Lone Wolf: lead time on targets that fly a fixed line
# --------------------------------------------------------------------------------------------
#: Lone Wolf's four dropship squads fly command scripts over fixed point sets, are erased at the
#: end and placed again at once (sc_fork_*), for as long as the level runs. Their hull has NO
#: model target (nothing for autoaim to hold, so nothing to lead); the Banshee has four. So the
#: four squads fly Banshees here, all on the route that passes the start, with the pilot the
#: game's own Banshee squads use (null_cov_flying, as on The Package).
L_BANSHEE = 'banshee'                   # vehicle palette leaf
L_ROUTE, L_PSET = 'cs_fork02', 'ps_fork02'
L_NATIVE = 'sq_tuningfork_right'        # the squad that flies L_ROUTE as shipped
L_FORKS = ('sq_tuningfork_right', 'sq_tuningfork_bot', 'sq_tuningfork_left', 'sq_tuningfork_top')
#: where each Banshee appears: (wu before the lane's first point along the shipped approach, wu to
#: its side, wu above it). The offsets keep one Banshee's flight to the lane clear of the spot
#: where another reappears
L_SPAWN_AT = ((20.0, 0.0, 0.0), (45.0, 7.0, 0.0), (70.0, -7.0, 3.0), (95.0, 3.0, 10.0))
L_LEAD_IN = 2.0                        # the route's second point, wu past the first: cs_fly_to slows at a
#                                         point, so none lies where the player stands
L_TAIL = (10.0, 20.0)                   # the last two points, wu past p6 (shipped: 43 and 93)
L_BOLT_SPEED = 12.0
L_LEAD = 'Autoaim Leading Maximum Lead Time'
L_CONC_LEAD = 2.0                       # the card's ceiling for explosive weapons
#: squads the level places whole, emptied (the dropship squads stay)
L_EMPTY = ('sq_hill_phantom', 'wraith', 'sq_hill_cov_w')
L_PSETS = (0x460, 0x84, 0x0, 0x38)      # scnr Scripting Data block, its size, Point Sets in it, its size
L_PT = (0x20, 0x40, 0x24)               # Points block in a set, its size, Position in a point
L_VPAL = (0x138, 0x10)
L_CELL_VEHICLE, L_CELL_SCRIPT, L_CELL_SCRIPT_IDX = 0x46, 0x4C, 0x50
L_SP_FACING, L_SP_SEAT, L_SEAT_DRIVER = 0x24, 0x3C, 3


def _statements(t, root):
    """(index of the block's function-name record, [statement indices]) of a script's begin."""
    import hud_titles as ht
    fn = t.at(root & 0xFFFF)['child'] & 0xFFFF
    out, g = [], t.at(fn)['next']
    while g != ht.TERMINATOR and len(out) < 64:
        out.append(g & 0xFFFF)
        g = t.at(g & 0xFFFF)['next']
    return fn, out


def _verb(t, g):
    """(function name, text of the first argument) of the statement at g."""
    f = t.at(t.at(g)['child'])
    a = t.at(f['next'] & 0xFFFF) if f['next'] != 0xFFFFFFFF else None
    return f['string'], (a['string'] if a else None)


def _lead_scripts(m, report, forks_only=True):
    """Two relinks of `next`, the way _stand_and_shoot does it: sc_spawn_start wakes only the four
    dropship spawners (no infantry, no escalation, no Wraiths; not with forks_only=False), and the
    route skips its hover."""
    import hud_titles as ht
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    if not t.ok():
        raise SystemExit('no compiled scripts')
    so, se, ro, _kind = ht.SCRIPTS[R_GAME]
    roots = {}
    for k, e in enumerate(m.follow_all(base, [so], [se], 'all')):
        roots[m.resolve_stringid(m.u32(e))] = (k, m.u32(e + ro))

    def datum(g):
        return (t.at(g)['salt'] << 16) | g
    # --- sc_spawn_start
    if forks_only:
        fn, st = _statements(t, roots['sc_spawn_start'][1])
        verbs = [_verb(t, g) for g in st]
        tail = [('wake', 'sc_fork_bottom'), ('wake', 'sc_fork_right'), ('wake', 'sc_fork_left'), ('wake', 'sc_fork_top')]
        if verbs[-4:] != tail or verbs[0] != ('wake', 'sc_spawn_bottom'):
            raise SystemExit('sc_spawn_start is not as expected: %s' % verbs)
        t.set_next(fn, datum(st[-4]))
        report.append({'tag': 'scnr script sc_spawn_start', 'field': 'first statement',
                       'old': '(wake sc_spawn_bottom) and %d more before the dropship spawners' % (len(st) - 5),
                       'new': '(wake sc_fork_bottom)',
                       'note': 'aid: no infantry, no escalation, no Wraiths; the four dropship spawners only'})
    # --- the route
    idx, root = roots[L_ROUTE]
    fn, st = _statements(t, root)
    names = [_verb(t, g)[0] for g in st]
    want = ['cs_fly_to'] * 4 + ['cs_fly_to_and_face', 'sleep'] + ['cs_fly_to'] * 3 + ['ai_erase']
    if names != want:
        raise SystemExit('%s is not as expected: %s' % (L_ROUTE, names))
    t.set_next(st[3], datum(st[6]))
    report.append({'tag': 'scnr script ' + L_ROUTE, 'field': 'statement after (cs_fly_to %s/p3)' % L_PSET,
                   'old': '(cs_fly_to_and_face p4 p5) (sleep 120)', 'new': '(cs_fly_to %s/p6)' % L_PSET,
                   'note': 'aid: the route is flown through, without the 4 s hover near the ground'})
    return idx


def _lead_points(m):
    """{point name: element offset} of the route's point set."""
    base = hp._scnr_base(m)
    so, ss, po, ps = L_PSETS
    for e in m.follow_all(base, [so, po], [ss, ps], 'all'):
        if bytes(m.data[e:e + 32]).split(b'\0')[0].decode('latin-1') == L_PSET:
            return {bytes(m.data[q:q + 32]).split(b'\0')[0].decode('latin-1'): q
                    for q in m.follow_all(e, [L_PT[0]], [L_PT[1]], 'all')}
    raise SystemExit('point set %s not found' % L_PSET)


def _lead_lane(m, ew, RT, rep, route_idx, pilot=None):
    """The Banshee lane: the route's points, and the four dropship squads flying Banshees on it.
    `pilot` = a character leaf of the palette that replaces the shipped pilot. Returns (squads by
    name, lines for the report)."""
    import math
    # ---- the lane: the shipped approach and pass of the route, its start moved up to p1 ----
    pts = _lead_points(m)

    def pos(name):
        return struct.unpack_from('<fff', m.data, pts[name] + L_PT[2])

    def put(name, xyz):
        was = pos(name)
        struct.pack_into('<fff', m.data, pts[name] + L_PT[2], *xyz)
        rep.append({'tag': 'scnr point %s/%s' % (L_PSET, name), 'field': 'Position',
                    'old': [round(v, 1) for v in was], 'new': [round(v, 1) for v in xyz],
                    'note': 'aid: a point of the shipped route (proven air)'})

    def along(a, b, d):
        """The point d wu from a towards b."""
        k = d / math.dist(a, b)
        return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
    base = hp._scnr_base(m)
    squads = {}
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        squads[bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')] = sq
    nsp = m.follow_all(squads[L_NATIVE], [ew.SP], [ew.SP_ES], 'all')[0]
    E = struct.unpack_from('<fff', m.data, nsp + 0x14)               # where the shipped dropship appears
    P0, P1, P2, P6, P7 = pos('p0'), pos('p1'), pos('p2'), pos('p6'), pos('p7')
    # the polyline E -> P0 -> P1 is the shipped approach; the lane starts at P1
    legs = [(P1, P0), (P0, E)]

    def before_lane(d, side, up):
        """The point d wu before P1, back along the approach, `side` wu to its left and `up` wu
        above it; and the heading from there to P1."""
        for a, b in legs:
            n = math.dist(a, b)
            if d <= n:
                q = along(a, b, d)
                h = math.atan2(a[1] - b[1], a[0] - b[0])                 # heading of the approach here
                q = (q[0] - math.sin(h) * side, q[1] + math.cos(h) * side, q[2] + up)
                return q, math.atan2(P1[1] - q[1], P1[0] - q[0])
            d -= n
        raise SystemExit('spawn distance runs past the shipped approach')
    put('p0', P1)
    put('p1', along(P1, P2, L_LEAD_IN))
    put('p7', along(P6, P7, L_TAIL[0]))
    put('p8', along(P6, P7, L_TAIL[1]))

    # ---- the four squads ----
    vnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)) or '') for e in m.follow_all(base, [L_VPAL[0]], [L_VPAL[1]], 'all')]
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    banshee = vnames.index(L_BANSHEE)
    ncell = m.follow_all(squads[L_NATIVE], [ew.CELL_BLOCKS[0]], [ew.CELL_ES], 'all')[0]
    script_sid = m.u32(ncell + L_CELL_SCRIPT)
    if m.resolve_stringid(script_sid) != L_ROUTE or _i16(m, ncell + L_CELL_SCRIPT_IDX) != route_idx:
        raise SystemExit('%s does not fly %s' % (L_NATIVE, L_ROUTE))
    cells_seen, flown = set(), []
    start = struct.unpack_from('<fff', m.data, m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0])
    for k, name in enumerate(L_FORKS):
        sq = squads[name]
        cells = [c for off in ew.CELL_BLOCKS for c in m.follow_all(sq, [off], [ew.CELL_ES], 'all')]
        sps = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')
        if len(cells) != 1 or len(sps) != 1 or cells[0] in cells_seen:
            raise SystemExit('%s: %d cells, %d spawn points (shared: %s)' % (name, len(cells), len(sps), cells[0] in cells_seen))
        cells_seen.add(cells[0])
        cell, sp = cells[0], sps[0]
        was = (vnames[_i16(m, cell + L_CELL_VEHICLE)], m.resolve_stringid(m.u32(cell + L_CELL_SCRIPT)))
        struct.pack_into('<h', m.data, cell + L_CELL_VEHICLE, banshee)
        crew = [cnames[_i16(m, e + ew.CELL_IDX)] for e in m.follow_all(cell, [ew.CELL_CHARS], [ew.CELL_ARR_ES], 'all')]
        if pilot:
            RT._one(m, cell + ew.CELL_CHARS, cnames.index(pilot))        # a private one-element array
        struct.pack_into('<I', m.data, cell + L_CELL_SCRIPT, script_sid)
        struct.pack_into('<h', m.data, cell + L_CELL_SCRIPT_IDX, route_idx)
        q, yaw = before_lane(*L_SPAWN_AT[k])
        struct.pack_into('<fff', m.data, sp + 0x14, *q)
        struct.pack_into('<fff', m.data, sp + L_SP_FACING, yaw, 0.0, 0.0)          # yaw, pitch, roll
        struct.pack_into('<h', m.data, sp + L_SP_SEAT, L_SEAT_DRIVER)
        flown.append('%s: %s on %s (pilot %s) -> banshee on %s (pilot %s), appears at (%.0f, %.0f, %.0f), %.0f wu from the start, %.0f wu before the lane'
                     % (name, was[0], was[1], '/'.join(crew), L_ROUTE, pilot or '/'.join(crew), q[0], q[1], q[2],
                        math.dist(q[:2], start[:2]), L_SPAWN_AT[k][0]))
    return squads, flown


def stage_lead(check=False):
    import math
    ew, RT = _reach_modules()
    src, dst, _live = paths('lead', R_GAME, A_LEVEL)
    if check:
        return dst, check_lead(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows

    # ---- TEST 6: the pair, and the explosive that ships 0 ----
    for bolt in (R_PR_BOLT, R_REP_BOLT):
        for f in ('Initial Velocity', 'Final Velocity'):
            F.put('proj', bolt, f, value=L_BOLT_SPEED, note='TEST 6: both bolts the same slow speed')
    F.put('proj', R_PR_BOLT, L_LEAD, scale=1.0, note='TEST 6: Plasma Rifle, kept')
    F.put('proj', R_REP_BOLT, L_LEAD, value=0.0, note='TEST 6: Plasma Repeater = no lead time')
    F.put('proj', R_CONC_ROUND, L_LEAD, value=L_CONC_LEAD, note='TEST 6: Concussion Rifle, the explosive ceiling')
    for f in ('Initial Velocity', 'Final Velocity'):
        F.put('proj', R_CONC_ROUND, f, scale=1.0, note='TEST 6: untouched')

    # ---- scripts ----
    route_idx = _lead_scripts(m, rep)

    squads, flown = _lead_lane(m, ew, RT, rep, route_idx)
    emptied = []
    for name, sq in squads.items():
        if any(w in name for w in L_EMPTY):
            for off in (0x30, ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]):
                struct.pack_into('<i', m.data, sq + off, 0)
            emptied.append(name)

    # ---- aids: god shield, run x2, the three weapons at the start ----
    aid = ['emptied (placed whole by the scripts): %d squads' % len(emptied)]
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            for e in m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in RT.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                struct.pack_into('<f', m.data, tb + RT.HLMT_ROOT_VITALITY, 1e6)
                aid.append('god shield: %s body + shield 1e6' % leaf)
    for _n, tb in m.find_tags('matg', _p('globals', 'globals')):
        for e in m.follow_all(tb, [RT.MATG_PLAYER], [RT.MATG_PLAYER_ES], 'all'):
            for off in RT.SPEED_FIELDS:
                struct.pack_into('<f', m.data, e + off, _f32(m, e + off) * 2.0)
        aid.append('player run / sneak x2')
    for r in hp._apply_spawn_weapons(m, R_GAME, {'groups': [[R_PLASMA_RIFLE, R_REPEATER, R_CONCUSSION]]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-34s %-40s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for f in flown:
        print('   target ' + f)
    for a in aid:
        print('   aid: ' + a)
    chk = check_lead(dst)
    log({'event': 'staged', 'kind': 'lead', 'game': R_GAME, 'level': 'm70_bonus Lone Wolf', 'map': dst,
         'baseline': src, 'writes': rep, 'targets': flown, 'emptied': emptied, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_lead(dst):
    import math
    import hud_titles as ht
    ew, RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    out = {}
    for pth in (R_PR_BOLT, R_REP_BOLT, R_CONC_ROUND):
        out[_leaf(pth)] = {f: round(F.get('proj', pth, f)[0], 4) for f in ('Initial Velocity', 'Final Velocity', L_LEAD)}
    for w in (R_PLASMA_RIFLE, R_REPEATER, R_CONCUSSION):
        out[_leaf(w) + ' autoaim'] = {f: round(F.get('weap', w, f)[0], 4) for f in ('Autoaim Angle', 'Autoaim Range')}
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _k = ht.SCRIPTS[R_GAME]
    for e in m.follow_all(base, [so], [se], 'all'):
        nm = m.resolve_stringid(m.u32(e))
        if nm in ('sc_spawn_start', L_ROUTE):
            _fn, st = _statements(t, m.u32(e + ro))
            out['script ' + nm] = [' '.join(str(x) for x in _verb(t, g)) for g in st]
    pts = _lead_points(m)
    lane = [struct.unpack_from('<fff', m.data, pts[n] + L_PT[2]) for n in ('p0', 'p1', 'p2', 'p3', 'p6', 'p7', 'p8')]
    out['lane p0 p1 p2 p3 p6 p7 p8'] = [[round(v, 1) for v in q] for q in lane]
    start = struct.unpack_from('<fff', m.data, m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0])

    def seg_dist(a, b):
        ax, ay, bx, by = a[0], a[1], b[0], b[1]
        k = max(0.0, min(1.0, ((start[0] - ax) * (bx - ax) + (start[1] - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        return math.dist((ax + (bx - ax) * k, ay + (by - ay) * k), start[:2]), a[2] + (b[2] - a[2]) * k - start[2]
    near = min(seg_dist(a, b) for a, b in zip(lane, lane[1:]))
    out['lane passes the start at (wu sideways, wu above)'] = [round(near[0], 1), round(near[1], 1)]
    vnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)) or '') for e in m.follow_all(base, [L_VPAL[0]], [L_VPAL[1]], 'all')]
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    length = sum(math.dist(a, b) for a, b in zip(lane, lane[1:]))
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if name in L_FORKS:
            cell = m.follow_all(sq, [ew.CELL_BLOCKS[0]], [ew.CELL_ES], 'all')[0]
            sp = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')[0]
            q = struct.unpack_from('<fff', m.data, sp + 0x14)
            pilot = [cnames[_i16(m, e + ew.CELL_IDX)] for e in m.follow_all(cell, [ew.CELL_CHARS], [ew.CELL_ARR_ES], 'all')]
            out[name] = '%d x %s in %s, script %s (#%d), seat %d, at (%.0f, %.0f, %.0f), one round %.0f wu' % (
                _i16(m, cell + ew.CELL_COUNT), '/'.join(pilot), vnames[_i16(m, cell + L_CELL_VEHICLE)],
                m.resolve_stringid(m.u32(cell + L_CELL_SCRIPT)), _i16(m, cell + L_CELL_SCRIPT_IDX),
                _i16(m, sp + L_SP_SEAT), q[0], q[1], q[2], math.dist(q, lane[0]) + length)
    for k2, v in out.items():
        print('   read back %-48s %s' % (k2, json.dumps(v)))
    return out


def by_leaf(m, cls, leaf):
    """Full path of the one tag of `cls` whose basename is `leaf`."""
    hits = [pth for pth, _b in m.find_tags(cls, '*') if _leaf(pth) == leaf]
    if len(hits) != 1:
        raise SystemExit('%s %s: %d tags by that name' % (cls, leaf, len(hits)))
    return hits[0]


# --------------------------------------------------------------------------------------------
# Halo 4, Requiem
# --------------------------------------------------------------------------------------------
H4_GAME, H4_LEVEL = 'Halo 4', 'm020'
H4_GRAVITY = -1.0
H4_GRAVITY_PROJ = ('storm_plasma_pistol_bolt', 'storm_spread_gun_shard', 'storm_stasis_pistol_bolt')
H4_MISFIRE = (('storm_plasma_pistol', 0.25), ('storm_plasma_pistol_pve', 0.25))
H4_LASER_IMPACT, H4_LASER_RADIUS = 'storm_spartan_laser_beam_impact', 0.6
H4_PLACED = ('storm_plasma_pistol_pve', 'storm_spread_gun', 'storm_stasis_pistol', 'storm_spartan_laser')


def stage_h4(check=False):
    src, dst, _live = paths('h4', H4_GAME, H4_LEVEL)
    if check:
        return dst, check_h4(dst)
    print('## %s %s <- %s' % (H4_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, H4_GAME)
    F = Fields(m, H4_GAME)
    for leaf in H4_GRAVITY_PROJ:
        F.put('proj', by_leaf(m, 'proj', leaf), 'Air Gravity Scale', value=H4_GRAVITY,
              note='TEST 5: ships 0 (flies straight); below 0 = should rise if the engine takes it')
    for leaf, chance in H4_MISFIRE:
        pth = by_leaf(m, 'weap', leaf)
        F.put('weap', pth, 'Age Misfire Chance', value=chance, note='TEST 7c: the reversed-only card, one pick')
        F.put('weap', pth, 'Age Misfire Start', scale=1.0, note='TEST 7c: stays 0')
    F.put('jpt!', by_leaf(m, 'jpt!', H4_LASER_IMPACT), 'Radius Max', value=H4_LASER_RADIUS,
          note='TEST 7a: two picks of +0.3 (what Halo 3 ships)')
    aid = []
    placed = [by_leaf(m, 'weap', w) for w in H4_PLACED]
    for r in hp._apply_spawn_weapons(m, H4_GAME, {'groups': [placed]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in F.rows:
        print('   %-34s %-22s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_h4(dst)
    log({'event': 'staged', 'kind': 'h4', 'game': H4_GAME, 'level': 'm020 Requiem', 'map': dst,
         'baseline': src, 'writes': F.rows, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_h4(dst):
    m = open_quiet(dst, H4_GAME, readonly=True)
    F = Fields(m, H4_GAME)
    out = {}
    for leaf in H4_GRAVITY_PROJ:
        pth = by_leaf(m, 'proj', leaf)
        out[leaf] = {f: F.get('proj', pth, f)[0] for f in
                     ('Air Gravity Scale', 'Initial Velocity', 'Final Velocity', 'Maximum Range')}
    for leaf, _c in H4_MISFIRE:
        pth = by_leaf(m, 'weap', leaf)
        out[leaf] = {f: F.get('weap', pth, f)[0] for f in ('Age Misfire Start', 'Age Misfire Chance')}
    pth = by_leaf(m, 'jpt!', H4_LASER_IMPACT)
    out[H4_LASER_IMPACT] = {f: F.get('jpt!', pth, f)[0] for f in
                            ('Radius', 'Radius Max', 'Damage Lower Bound', 'Damage Upper Bound')}
    for k, v in out.items():
        print('   read back %-34s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo 2, Quarantine Zone
# --------------------------------------------------------------------------------------------
H2_GAME, H2_LEVEL = 'Halo 2', '06b'
H2_ENF = _p('objects', 'characters', 'sentinel_enforcer')
H2_LEFT, H2_RIGHT = _p(H2_ENF, 'left_shield', 'left_shield'), _p(H2_ENF, 'right_shield', 'right_shield')
H2_PANEL_FACTOR = 10.0
H2_SMG = _p('objects', 'weapons', 'rifle', 'smg', 'smg')
H2_NEEDLER = _p('objects', 'weapons', 'pistol', 'needler', 'needler')
H2_RECOVERY = 0.2
#: the camp's allied squads (they would strip the panels before the player can) and the Sentinels
#: that attack with the Enforcers: blind + deaf, the two squad flags the level's own constructor
#: squads carry. After the Reach boots (user, 2026-12-22: 'Allies are not harmless') the allied
#: Phantom and the Sentinel squad joined the list: only the two Enforcers act
H2_QUIET = ('qz_cov_def_spec_ops', 'qz_cov_def_spectre', 'qz_cov_def_ghosts', 'qz_cov_def_phantom',
            'qz_cov_def_sen_elim')
H2_BLIND_DEAF = (1 << 8) | (1 << 9)


def stage_h2(check=False):
    src, dst, _live = paths('h2', H2_GAME, H2_LEVEL)
    if check:
        return dst, check_h2(dst)
    print('## %s %s <- %s' % (H2_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    import h2_armed_test as T
    m = open_quiet(work, H2_GAME)
    F = Fields(m, H2_GAME)
    F.put('hlmt', H2_LEFT, 'Maximum Shield Vitality', 'New Damage Info', scale=H2_PANEL_FACTOR,
          note='TEST 7b: left panel x10')
    F.put('hlmt', H2_RIGHT, 'Maximum Shield Vitality', 'New Damage Info', scale=1.0,
          note='TEST 7b: right panel untouched (the control)')
    for w in (H2_SMG, H2_NEEDLER):
        F.put('weap', w, 'Fire Recovery Time', 'Barrels', value=H2_RECOVERY,
              note='TEST 4: an automatic (Shots Per Fire 0) that ships 0')
    aid = ['god shield: ' + (', '.join(T.god_shield(m)) or 'NO player model')]
    base = hp._scnr_base(m)
    for sq in m.follow_all(base, [0x160], [0x74], 'all'):
        name = m.data[sq:sq + 0x20].split(b'\0')[0].decode('latin-1')
        if name in H2_QUIET:
            was = m.u32(sq + 0x20)
            struct.pack_into('<I', m.data, sq + 0x20, was | H2_BLIND_DEAF)
            aid.append('squad %s: flags 0x%X -> 0x%X (blind, deaf)' % (name, was, was | H2_BLIND_DEAF))
    for r in hp._apply_spawn_weapons(m, H2_GAME, {'groups': [[H2_SMG, H2_NEEDLER]]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in F.rows:
        print('   %-22s %-26s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_h2(dst)
    log({'event': 'staged', 'kind': 'h2', 'game': H2_GAME, 'level': '06b Quarantine Zone', 'map': dst,
         'baseline': src, 'writes': F.rows, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_h2(dst):
    m = open_quiet(dst, H2_GAME, readonly=True)
    F = Fields(m, H2_GAME)
    out = {'left_shield': F.get('hlmt', H2_LEFT, 'Maximum Shield Vitality', 'New Damage Info'),
           'right_shield': F.get('hlmt', H2_RIGHT, 'Maximum Shield Vitality', 'New Damage Info')}
    for w in (H2_SMG, H2_NEEDLER):
        out[_leaf(w)] = {f: F.get('weap', w, f, 'Barrels') for f in
                         ('Rounds Per Second', 'Rounds Per Second Max', 'Fire Recovery Time')}
    for k, v in out.items():
        print('   read back %-14s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo 3, The Covenant
# --------------------------------------------------------------------------------------------
H3_GAME, H3_LEVEL = 'Halo 3', '100'
H3W = _p('objects', 'weapons')
H3_PR = _p(H3W, 'rifle', 'plasma_rifle', 'plasma_rifle')
H3_PR_RED = _p(H3W, 'rifle', 'plasma_rifle_red', 'plasma_rifle_red')
H3_ROCKET = _p(H3W, 'support_high', 'rocket_launcher', 'rocket_launcher')
H3_BRUTE_SHOT = _p(H3W, 'support_low', 'brute_shot', 'brute_shot')
H3_PR_BOLT = _p(H3W, 'rifle', 'plasma_rifle', 'projectiles', 'plasma_rifle_bolt')
H3_RED_BOLT = _p(H3W, 'rifle', 'plasma_rifle_red', 'projectiles', 'plasma_rifle_red')
H3_ROCKET_PROJ = _p(H3W, 'support_high', 'rocket_launcher', 'projectiles', 'rocket')
H3_GRENADE_PROJ = _p(H3W, 'support_low', 'brute_shot', 'projectiles', 'grenade', 'grenade')
H3_BOLT_SPEED = 12.0
H3_LEAD = 'Autoaim Leading Maximum Lead Time'


def stage_h3(check=False):
    src, dst, _live = paths('h3', H3_GAME, H3_LEVEL)
    if check:
        return dst, check_h3(dst)
    print('## %s %s <- %s' % (H3_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    import h3_armed_test as T
    m = open_quiet(work, H3_GAME)
    F = Fields(m, H3_GAME)
    for bolt in (H3_PR_BOLT, H3_RED_BOLT):
        for f in ('Initial Velocity', 'Final Velocity'):
            F.put('proj', bolt, f, value=H3_BOLT_SPEED, note='TEST 6: both bolts the same slow speed')
    F.put('proj', H3_PR_BOLT, H3_LEAD, scale=1.0, note='TEST 6: Plasma Rifle, kept')
    F.put('proj', H3_RED_BOLT, H3_LEAD, value=0.0, note='TEST 6: Brute Plasma Rifle = no lead time')
    F.put('proj', H3_ROCKET_PROJ, H3_LEAD, value=2.0, note='TEST 6: four picks, the explosive ceiling')
    F.put('proj', H3_GRENADE_PROJ, H3_LEAD, value=1.0, note='TEST 6: two picks')
    # the aids of the Halo 3 test rig, with the SMG as the cheat (no squad of 100 carries it) and
    # every weapon placed in ONE call, so they ring the marker instead of lying on each other
    aid = []
    T.CHEAT_WEAPON, T.CHEAT_DAMAGE = 'no profile weapon', SG.H3_CHEAT[1]
    T.god_and_cheat(m, aid)
    aid = [a.replace('carbine_slug', 'smg_bullet') for a in aid]
    placed = [SG.H3_CHEAT[0], H3_PR, H3_PR_RED, H3_ROCKET, H3_BRUTE_SHOT]
    for r in hp._apply_spawn_weapons_h3(m, H3_GAME, {'groups': [placed]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in F.rows:
        print('   %-24s %-36s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_h3(dst)
    log({'event': 'staged', 'kind': 'h3', 'game': H3_GAME, 'level': '100 The Covenant', 'map': dst,
         'baseline': src, 'writes': F.rows, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_h3(dst):
    m = open_quiet(dst, H3_GAME, readonly=True)
    F = Fields(m, H3_GAME)
    out = {}
    for pth in (H3_PR_BOLT, H3_RED_BOLT, H3_ROCKET_PROJ, H3_GRENADE_PROJ):
        out[pth.split('weapons' + B)[-1]] = {f: F.get('proj', pth, f)[0] for f in
                                              ('Initial Velocity', 'Final Velocity', H3_LEAD)}
    for w in (H3_PR, H3_PR_RED, H3_ROCKET, H3_BRUTE_SHOT):
        out[_leaf(w)] = {f: round(F.get('weap', w, f)[0], 4) for f in ('Autoaim Angle', 'Autoaim Range')}
    for k, v in out.items():
        print('   read back %-58s %s' % (k, json.dumps(v)))
    return out


H4B_MISFIRE = (('storm_plasma_pistol', 0.5, 1.0), ('storm_plasma_pistol_pve', 0.5, 1.0),
               ('storm_assault_carbine', 0.0, 1.0))
H4B_PLACED = ('storm_plasma_pistol_pve', 'storm_assault_carbine')


def stage_h4b(check=False):
    src, dst, _live = paths('h4b', H4_GAME, H4_LEVEL)
    if check:
        return dst, check_h4b(dst)
    print('## %s %s <- %s' % (H4_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, H4_GAME)
    F = Fields(m, H4_GAME)
    for leaf, start, chance in H4B_MISFIRE:
        pth = by_leaf(m, 'weap', leaf)
        F.put('weap', pth, 'Age Misfire Start', value=start, note='TEST 7c again')
        F.put('weap', pth, 'Age Misfire Chance', value=chance, note='TEST 7c again')
    aid = []
    for r in hp._apply_spawn_weapons(m, H4_GAME, {'groups': [[by_leaf(m, 'weap', w) for w in H4B_PLACED]]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in F.rows:
        print('   %-30s %-20s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_h4b(dst)
    log({'event': 'staged', 'kind': 'h4b', 'game': H4_GAME, 'level': 'm020 Requiem', 'map': dst,
         'baseline': src, 'writes': F.rows, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_h4b(dst):
    m = open_quiet(dst, H4_GAME, readonly=True)
    F = Fields(m, H4_GAME)
    out = {}
    for leaf, _s, _c in H4B_MISFIRE:
        pth = by_leaf(m, 'weap', leaf)
        out[leaf] = {f: F.get('weap', pth, f)[0] for f in ('Age Misfire Start', 'Age Misfire Chance')}
    for k, v in out.items():
        print('   read back %-26s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, Lone Wolf, third build: stations that can be reached, and the lead time on the
# enemy's side (how well a standing Elite hits a player who strafes)
# --------------------------------------------------------------------------------------------
#: The user, 2026-12-22, on the first two Lone Wolf copies:
#:   arena  'The elite are out of the area I am allowed to traverse as a player (the game kills the
#:          player after 10 sec ...). The Elite do stand still.'  -- the infantry spawn positions lie
#:          inside four kill_soft sector trigger volumes (Scenario Kill Triggers, flag "Don't Kill
#:          Immediately" = the countdown) that ring the hill; the playable ground is about
#:          x 482..543, y 388..447
#:   lead   'the reticle doesn't turn red. Plasma Repeater is not spawned in as well ... I always
#:          read Lead Time as an enemy setting, not a player setting. Is my read wrong?'
#: From data on the question: the enemies' own knob is the character's firing pattern field Target
#: Leading (plugin: "how much we lead moving targets. 0.0 = no prediction. 1.0 = predict
#: completely"). The projectile's Autoaim Leading Maximum Lead Time ships 3.0 on two rounds only AI
#: fires (shade_anti_air_cannon_round, frigate_turret_round), and the weapons whose bolts ship 1.0
#: hold Deviation Angle 0 in Reach (Plasma Rifle, Plasma Repeater, Spike Rifle; plugin: "the maximum
#: angle that a projectile is allowed to deviate from the gun barrel due to autoaim ..."), so the
#: player's shot could not bend there even if the lead is the player's.
#: The user after that (2026-12-22): 'Target Leading: I see it now. I don't think there is a good way
#: to distinguish them and they might be pointless on the weapons for the player. This might need
#: the same setup on Lone Wolf then, with none moving Elite and a non-infinite shield on me to see
#: how quickly they kill me (though we should probably reduce their damage output or it's too
#: quick).' So this copy is the ENEMY side only: no lane, no weapons laid out (the Plasma Repeater
#: of the lead copy had fallen under the start platform), the player's own shield, a body that
#: cannot run out, both bolts the same weak damage, and four stations that differ in nothing but
#: the enemy's Target Leading and the bolt's lead time.
#: FOURTH BUILD (user on the third, 2026-12-22: 'The boundary still kills me. It's also tinting the
#: screen red as the countdown goes lower which makes seeing the enemy bolts hard.'). Emptying the
#: Scenario Kill Triggers block, clearing the volumes' kill index and moving their stored height
#: range did NOT remove the countdown: the engine takes the zones from somewhere else. So the
#: boundary is left as shipped and the stations stand INSIDE it: on twelve of the level's own AI
#: firing positions (zone zn_hill, flags Open + Ground Point) within x 496..537, y 395..441, the
#: playable ground less a margin, as far from each other as they go (13 wu) and 8 wu or more from
#: the start. They fire only within 5 wu.
#: (character, weapon) of the twelve stations in the order the spots are dealt (by bearing round the
#: start, from behind on the right to the left); four each go to esc0_01..04 of the three squads
W_STATIONS = (
    ('sq_top_01', ((R_GENERAL, R_REPEATER), (R_ELITE, R_REPEATER), (R_OFFICER, R_NEEDLE_RIFLE), (R_ULTRA, R_NEEDLE_RIFLE))),
    ('sq_right_01', ((R_ELITE, R_NEEDLER), (R_ELITE, R_PLASMA_RIFLE), (R_OFFICER, R_NEEDLER), (R_GENERAL, R_NEEDLER))),
    ('sq_bot_01', ((R_ULTRA, R_NEEDLER), (R_ULTRA, R_PLASMA_RIFLE), (R_OFFICER, R_PLASMA_RIFLE), (R_GENERAL, R_PLASMA_RIFLE))),
)
W_ZONE, W_ZONES, W_FPOS = 'zn_hill', (0x3A4, 0x40), (0x24, 0x28, 0x10)     # zone name; Zones; Firing Positions, size, Flags
W_FP_OPEN_GROUND = 0x41                 # Open (bit 0) and Ground Point (bit 6)
W_INSIDE = (496.0, 537.0, 395.0, 441.0)  # x min, x max, y min, y max
W_START_CLEAR, W_RANGE = 8.0, 5.0
W_WEAPONS = (R_NEEDLER, R_PLASMA_RIFLE, R_NEEDLE_RIFLE, R_REPEATER)
W_PAIR = (R_PLASMA_RIFLE, R_REPEATER)   # the lead pair: bolt lead time 1.0 (kept) and 0
#: Rate Of Fire and Target Leading per rank. On the pair's weapons BOTH the blue Minor and the gold
#: General pull twice a second, so the four lead stations fire at one rate; the Minor does not
#: lead at all (0), the General leads fully (1).
W_ROWS = {R_ELITE: (((R_NEEDLER, R_NEEDLE_RIFLE), 1.0, None), (W_PAIR, 2.0, 0.0)),
          R_GENERAL: (((R_NEEDLER, R_NEEDLE_RIFLE), 2.0, None), (W_PAIR, 2.0, 1.0)),
          R_OFFICER: ((W_WEAPONS, 5.0, None),),
          R_ULTRA: ((W_WEAPONS, 0.0, None),)}
W_BOLT_DAMAGE = 2.0                     # both bolts (ship 6 to 10 and 5.8 to 7): a 70 shield lasts about 35 hits
W_BODY_FACTOR = 22222.0                 # the player's body 45 -> 1e6 (the Player Health card's two fields)
R_PR_DAMAGE = _p(RW, 'rifle', 'plasma_rifle', 'projectiles', 'plasma_rifle_bolt')
R_REP_DAMAGE = _p(RW, 'rifle', 'plasma_repeater', 'projectiles', 'plasma_repeater_bolt')
W_DAMAGE_FIELDS = ('Damage Lower Bound', 'Damage Upper Bound', 'Damage Upper Bound Max')
HLMT_ROOT_SECTIONS, HLMT_SECTION_SHARE = (0xE0, 0xC0), 0x8     # root Damage Sections, Vitality Percentage


def stage_wolf(check=False):
    import math
    ew, RT = _reach_modules()
    src, dst, _live = paths('wolf', R_GAME, A_LEVEL)
    if check:
        return dst, check_wolf(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    BAR = 'Barrels'

    # ---- TEST 2c: the three slowed automatics, as on the arena copy ----
    flat = (('Rounds Per Second', 2.0), ('Rounds Per Second Max', 2.0), ('Acceleration Time', 0.0),
            ('Rate Of Fire Acceleration Rate', 30.0), ('Deceleration Time', 0.0),
            ('Rate Of Fire Deceleration Rate', 30.0))
    for f, v in flat + (('Fire Recovery Time', 0.0),):
        F.put('weap', R_NEEDLER, f, BAR, value=v, note='TEST 2c: Needler, a flat 2 rounds a second, no recovery')
    for f, v in flat + (('Fire Recovery Time', 0.5), ('Heat Generated Per Round', 0.0)):
        F.put('weap', R_PLASMA_RIFLE, f, BAR, value=v, note='TEST 2c: Plasma Rifle, a flat 2 rounds a second, recovery 0.5 s, no heat')
    for f, v in (('Rounds Per Second', 1.0), ('Rounds Per Second Max', 3.0), ('Acceleration Time', 3.0),
                 ('Rate Of Fire Acceleration Rate', 1.0 / 3.0), ('Deceleration Time', 1.0),
                 ('Rate Of Fire Deceleration Rate', 1.0), ('Fire Recovery Time', 0.0)):
        F.put('weap', R_NEEDLE_RIFLE, f, BAR, value=v, note='TEST 2c: Needle Rifle, 1 round a second rising to 3 over 3 s held')
    wplug = F.reg.get('weap')
    nb = tag(m, 'weap', R_NEEDLE_RIFLE)
    for f in ('Shots Per Fire', 'Shots Per Fire Max'):
        fld = wplug.find(f, BAR, 0)
        for e in m.follow_all(nb, fld['block_offsets'], fld['block_sizes'], 'all'):
            was = _i16(m, e + fld['offset'])
            struct.pack_into('<h', m.data, e + fld['offset'], 0)
            rep.append({'tag': 'weap needle_rifle', 'field': f, 'old': was, 'new': 0,
                        'note': 'TEST 2c: fires while held (an automatic for this test)'})

    # ---- TEST 6, the enemy's side: two bolts alike but for the lead time ----
    for bolt in (R_PR_BOLT, R_REP_BOLT):
        for f in ('Initial Velocity', 'Final Velocity'):
            F.put('proj', bolt, f, value=L_BOLT_SPEED, note='TEST 6: both bolts the same slow speed')
    F.put('proj', R_PR_BOLT, L_LEAD, scale=1.0, note='TEST 6: Plasma Rifle bolt, kept')
    F.put('proj', R_REP_BOLT, L_LEAD, value=0.0, note='TEST 6: Plasma Repeater bolt = no lead time')
    for dmg in (R_PR_DAMAGE, R_REP_DAMAGE):
        for f in W_DAMAGE_FIELDS:
            F.put('jpt!', dmg, f, value=W_BOLT_DAMAGE, note='TEST 6: both bolts the same weak damage')
    hrows = hp.scale_function_output(m, R_GAME, 'weap', R_REPEATER, wplug, R_HEAT_FUNCTION, 'mul', ROF_HEAT_FACTOR)
    if not hrows or not all(r.get('ok') for r in hrows):
        raise SystemExit('the heat function was not written: %s' % hrows)
    for r in hrows:
        rep.append({'tag': r['tag'], 'field': 'function ' + R_HEAT_FUNCTION + ' (both output bounds)',
                    'old': round(r['old'], 6), 'new': round(r['new'], 6), 'note': 'aid: the Plasma Repeater keeps its rate'})

    # ---- the ranks: their rows, immortal, no promotion ----
    cplug = F.reg.get('char')
    for c, _n in A_N:
        for k, (weapons, rof, lead) in enumerate(W_ROWS[c]):
            _own_firing_rows(m, ew, c, weapons, rof, rep, burst=A_BURST, keep=(c == R_ELITE or k > 0),
                             leading=None if lead is None else {w: lead for w in weapons})
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', c, f, 'Vitality Properties', value=1e6, note='aid: a station cannot die')
    for c in (R_ELITE, R_OFFICER):
        struct.pack_into('<I', m.data, tag(m, 'char', c) + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)
    fr = cplug.find('Maximum Firing Range', 'Weapons Properties', 0)
    want = {w.lower() for w in W_WEAPONS}
    for cpath, cb in m.find_tags('char', '*'):
        for e in m.follow_all(cb, fr['block_offsets'], fr['block_sizes'], 'all'):
            w = (hp._tag_name_by_id(m, m.u32(e + 0x10)) or '').lower()
            if w in want:
                was = _f32(m, e + fr['offset'])
                struct.pack_into('<f', m.data, e + fr['offset'], W_RANGE)
                rep.append({'tag': 'char ' + _leaf(cpath), 'field': 'Maximum Firing Range, ' + _leaf(w),
                            'old': round(was, 2), 'new': W_RANGE, 'note': 'aid: a station fires only at close range'})

    # ---- the script (the boundary stays as shipped) ----
    script_idx = _stand_and_shoot(m, rep)

    # ---- the scenario: stations on open ground inside the boundary, everything else emptied ----
    base = hp._scnr_base(m)
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    pstart = struct.unpack_from('<fff', m.data, m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0])
    squads, emptied, script_sid = {}, [], None
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        squads[name] = sq
        for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
            if m.resolve_stringid(m.u32(sp + 0x5C)) == A_SCRIPT:
                script_sid = m.u32(sp + 0x5C)
        if any(w in name for w in A_EMPTY):
            for off in (0x30, ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]):
                struct.pack_into('<i', m.data, sq + off, 0)
            emptied.append(name)
    if script_sid is None:
        raise SystemExit('no spawn point names %s' % A_SCRIPT)
    x0, x1, y0, y1 = W_INSIDE
    cand = set()
    for z in m.follow_all(base, [W_ZONES[0]], [W_ZONES[1]], 'all'):
        if bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1') != W_ZONE:
            continue
        for f in m.follow_all(z, [W_FPOS[0]], [W_FPOS[1]], 'all'):
            q = struct.unpack_from('<fff', m.data, f)
            flags = struct.unpack_from('<H', m.data, f + W_FPOS[2])[0]
            if flags & W_FP_OPEN_GROUND == W_FP_OPEN_GROUND and x0 <= q[0] <= x1 and y0 <= q[1] <= y1 \
                    and math.dist(q[:2], pstart[:2]) >= W_START_CLEAR:
                cand.add(q)
    cand = sorted(cand)
    need = sum(len(st) for _n, st in W_STATIONS)
    if len(cand) < need:
        raise SystemExit('only %d open ground positions inside the boundary' % len(cand))
    spots = [max(cand, key=lambda q: math.dist(q[:2], pstart[:2]))]
    while len(spots) < need:
        spots.append(max(cand, key=lambda q: min(math.dist(q[:2], s2[:2]) for s2 in spots)))
    face = _f32(m, m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0] + 0xC)
    # by bearing from where the player faces: from behind on the right, round the front, to the left
    spots.sort(key=lambda q: (math.atan2(q[1] - pstart[1], q[0] - pstart[0]) - face + math.pi) % (2 * math.pi))
    stations, k = [], 0
    for sname, plan in W_STATIONS:
        by_name = {m.resolve_stringid(m.u32(sp + 0xC)): sp for sp in m.follow_all(squads[sname], [ew.SP], [ew.SP_ES], 'all')}
        for j, (c, weapon) in enumerate(plan):
            sp = by_name['esc0_%02d' % (j + 1)]
            x, y, z = spots[k]
            k += 1
            struct.pack_into('<fff', m.data, sp + 0x14, x, y, z)
            struct.pack_into('<fff', m.data, sp + 0x24, math.atan2(pstart[1] - y, pstart[0] - x), 0.0, 0.0)   # faces the start
            struct.pack_into('<hhhh', m.data, sp + ew.SP_CHAR, cnames.index(c), wnames.index(weapon.lower()), -1, -1)
            struct.pack_into('<h', m.data, sp + 0x3E, 0)
            struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
            struct.pack_into('<I', m.data, sp + 0x5C, script_sid)
            struct.pack_into('<h', m.data, sp + 0x60, script_idx)
            stations.append('%s/esc0_%02d: %s + %s at (%.0f, %.0f, %.0f), %.0f wu from the start'
                            % (sname, j + 1, _leaf(c), _leaf(weapon), x, y, z, math.dist((x, y), pstart[:2])))

    # ---- the player: the shipped shield, a body that does not run out ----
    aid = ['emptied (placed whole by the scripts): %d squads' % len(emptied)]
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            sec = m.follow_all(tb, [HLMT_ROOT_SECTIONS[0]], [HLMT_ROOT_SECTIONS[1]], 'all')[0]
            body, share = _f32(m, e + RT.GOD[0][0]), _f32(m, sec + HLMT_SECTION_SHARE)
            struct.pack_into('<f', m.data, e + RT.GOD[0][0], body * W_BODY_FACTOR)
            struct.pack_into('<f', m.data, sec + HLMT_SECTION_SHARE, share * W_BODY_FACTOR)
            aid.append('player %s: body %.0f -> %.0f and its section share %.4f -> %.1f; shield %.0f, stun %.0f s, '
                       'recharge %.0f s as shipped' % (leaf, body, body * W_BODY_FACTOR, share, share * W_BODY_FACTOR,
                                                        _f32(m, e + RT.GOD[1][0]), _f32(m, e + RT.GOD[2][0]),
                                                        _f32(m, e + RT.GOD[3][0])))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-34s %-46s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for st in stations:
        print('   station ' + st)
    for a in aid:
        print('   aid: ' + a)
    chk = check_wolf(dst)
    log({'event': 'staged', 'kind': 'wolf', 'game': R_GAME, 'level': 'm70_bonus Lone Wolf', 'map': dst, 'baseline': src,
         'writes': rep, 'stations': stations, 'emptied': emptied, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_wolf(dst):
    import math
    import hud_titles as ht
    ew, RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    out = {}
    for w in (R_NEEDLER, R_PLASMA_RIFLE, R_NEEDLE_RIFLE):
        out[_leaf(w)] = {f: round(F.get('weap', w, f, 'Barrels')[0], 4) for f in
                         ('Rounds Per Second', 'Rounds Per Second Max', 'Rate Of Fire Acceleration Rate', 'Fire Recovery Time')}
    for pth, dmg in ((R_PR_BOLT, R_PR_DAMAGE), (R_REP_BOLT, R_REP_DAMAGE)):
        row = {f: round(F.get('proj', pth, f)[0], 4) for f in ('Initial Velocity', 'Final Velocity', L_LEAD)}
        row['damage'] = [round(F.get('jpt!', dmg, f)[0], 3) for f in W_DAMAGE_FIELDS]
        out[_leaf(pth)] = row
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _k = ht.SCRIPTS[R_GAME]
    for e in m.follow_all(base, [so], [se], 'all'):
        nm = m.resolve_stringid(m.u32(e))
        if nm in (A_SCRIPT, 'sc_spawn_start'):
            _fn, st = _statements(t, m.u32(e + ro))
            out['script ' + nm] = [' '.join(str(x) for x in _verb(t, g) if x is not None) for g in st]
    out['kill triggers (as shipped)'] = len(m.follow_all(base, [0x4C8], [0x4], 'all'))
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ps = m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    pstart, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    pts, placed = [], 0
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        placed += bool(m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')) and any(w in name for w in A_EMPTY)
        if name in [n for n, _p2 in W_STATIONS]:
            for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
                nm = m.resolve_stringid(m.u32(sp + 0xC))
                if nm.startswith('esc0'):
                    pos = struct.unpack_from('<fff', m.data, sp + 0x14)
                    pts.append(pos)
                    rel = math.degrees((math.atan2(pos[1] - pstart[1], pos[0] - pstart[0]) - face + math.pi) % (2 * math.pi) - math.pi)
                    out['%s/%s' % (name, nm)] = '%s + %s, script %s (#%d), %.0f m from the start, %.0f degrees to the %s' % (
                        cnames[_i16(m, sp + ew.SP_CHAR)], wnames[_i16(m, sp + ew.SP_WEAP)],
                        m.resolve_stringid(m.u32(sp + 0x5C)), _i16(m, sp + 0x60), math.dist(pos[:2], pstart[:2]) * 3.048,
                        abs(rel), 'left' if rel > 0 else 'right')
    out['whole-placed squads that still hold spawn points'] = placed
    out['closest two stations (wu)'] = round(min(math.dist(a[:2], b[:2]) for i, a in enumerate(pts) for b in pts[:i]), 1)
    x0, x1, y0, y1 = W_INSIDE
    out['stations outside x %g..%g, y %g..%g' % W_INSIDE] = sum(1 for q in pts if not (x0 <= q[0] <= x1 and y0 <= q[1] <= y1))
    out['nearest station to the start (wu, 3D)'] = round(min(math.dist(q, pstart) for q in pts), 1)
    for c, _n in A_N:
        rows = {}
        for e in m.follow_all(tag(m, 'char', c), [ew.GEN_FPP], [0x1C], 'all'):
            w = _leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)))
            if w in [_leaf(x) for x in W_WEAPONS]:
                els = m.follow_all(e, [0x10], [0x40], 'all')
                rows[w] = 'pulls %s, target leading %s' % (sorted({round(_f32(m, x), 3) for x in els}),
                                                           sorted({round(_f32(m, x + 0x8), 3) for x in els}))
        out[_leaf(c)] = rows
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            sec = m.follow_all(tb, [HLMT_ROOT_SECTIONS[0]], [HLMT_ROOT_SECTIONS[1]], 'all')
            out['player ' + leaf] = {'body': _f32(m, e + RT.GOD[0][0]), 'shield': _f32(m, e + RT.GOD[1][0]),
                                     'shield stun': _f32(m, e + RT.GOD[2][0]), 'shield recharge': _f32(m, e + RT.GOD[3][0]),
                                     'root vitality': _f32(m, tb + RT.HLMT_ROOT_VITALITY),
                                     'section shares': [round(_f32(m, x + HLMT_SECTION_SHARE), 3) for x in sec]}
    for k2, v in out.items():
        print('   read back %-46s %s' % (k2, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, Lone Wolf, seventh copy: Rate Of Fire on a BURST weapon (four stations)
# --------------------------------------------------------------------------------------------
#: The user, 2026-12-23, on the zero_is answer: 'I need clarification on the burst weapons and why
#: they should keep the 0 and how they could benefit from a higher rate instead.' What was measured
#: (wolf copy) holds for weapons that fire one round a pull: a number is that many pulls, each one
#: round, capped neither by Rounds Per Second nor by Fire Recovery Time; 0 is the held trigger. A
#: burst weapon (Shots Per Fire above 1: the Battle Rifle's three) was never looked at, and the
#: shipped rows do not settle it: Halo 3's Battle Rifle rows say 3.0 and 5.5, Halo 4's 1.5 and 3.0,
#: the LightRifle's 1, 4 and 9, against a held cadence of 2.1 to 2.5 bursts a second. So: is a pull
#: one whole burst or one round, and can pulls come faster than the weapon's own burst cadence?
#: Reach's infantry has no burst weapon, so the Needle Rifle is made one: bursts of 3 rounds, 6 a
#: second inside the burst (0.5 s), Fire Recovery Time 1 s -- a held trigger gives one burst every
#: 1.5 s. Four stations of the proven rig (unkillable, standing, firing within 5 wu, 6 s volleys):
#:     white Ultra    0   (held)        4 bursts a volley if a held trigger repeats the burst
#:     blue Minor     1 pull a second   6 bursts = pulls beat the recovery; 4 = capped; 6 single rounds = a pull is one round
#:     gold General   2 pulls           12 bursts (back to back) = pulls beat the recovery; 4 = capped
#:     red Officer    5 pulls           12 bursts = the burst's own length is the only limit; more = a pull restarts it
B_WEAPON = R_NEEDLE_RIFLE
B_SHOTS, B_INSIDE, B_RECOVERY = 3, 6.0, 1.0
B_SQUAD = 'sq_top_01'
B_UNWOKEN = ('sc_spawn_bottom', 'sc_spawn_left', 'sc_spawn_right')
B_APART = 13.0                          # between two stations (they fire within 5 wu), as on the wolf copy
#: Eighth copy (burst2). The user, 2026-12-25, after the burst copy (a pull is the whole burst; 1 / 2 /
#: 5 pulls a second gave 6 / 10 / 25 pulls a 6 s volley, the held trigger 3 bursts): 'Can we try
#: decimal values as well? Maybe they work and give more reasonable steps for Burst Weapons.'
#: From data the field is a real and every game ships decimals in it, below 1 too: Halo 2 0.75
#: (Sniper Rifle, Beam Rifle) and 0.5 (Energy Sword); Halo 3 1.5, 2.5, 3.34, 5.5 (the Battle Rifle's
#: row); ODST 0.25 (Rocket Launcher), 0.5, 4.5; Reach 1.25, 1.5, 2.5, 3.5, 4.25, 4.5, 6.5, 8.5 (none
#: below 1); Halo 4 0.12, 1.5 (its Battle Rifle), 2.5, 3.5, 4.25. Whether the game counts the
#: fraction is what a boot says. The same weapon and stations, each colour on its spot of the burst
#: copy, volleys of 12 s (3 s apart) so that the counts lie further apart:
#:     blue Minor     1     the yardstick, as on the burst copy: about 12 pulls a volley
#:     gold General   1.5   about 17 if the fraction counts; 12 like blue = cut off; about 21 = rounded up
#:     red Officer    2.5   about 27 if it counts; about 21 = cut off; about 31 = rounded up
#:     white Ultra    0.25  one pull every 4 s (3 a volley) if a number below 1 counts; held bursts
#:                          (rounds one after another, about 6 a volley) = it is taken as 0
B2_N = ((R_ELITE, 1.0), (R_GENERAL, 1.5), (R_OFFICER, 2.5), (R_ULTRA, 0.25))
B2_VOLLEY = (12.0, 12.0, 3.0, 3.0)
#: Ninth copy (beam). The card session, 2026-12-28, with the user's words to it: 'Beam: Let's stage a
#: quick test for it with an enemy with the normal fire Rate and one with the halved fire Rate.'
#: Since be930061 an Armed Grunt of Halo 3 / ODST / Reach / Halo 4 fires a two-handed weapon at half
#: the rate its firing row asks for, and a row at 0 gets half the weapon's own rate. A beam's own
#: rate is 30, one round a tick: Reach's Focus Rifle (trigger Behavior 0, Rounds Per Second 30 / 30;
#: ai\generic's row holds 0 on all four difficulty elements), so such a Grunt gets 15. Nobody has
#: seen a beam pulled 15 times a second. Lone Wolf ships the weapon (weapon palette entry 9; its
#: Elite Officers carry it in the later waves), so nothing is brought in. The four stations, each
#: colour on its spot of the burst copies:
#:     white Ultra    0     the held trigger: the beam as enemies fire it
#:     gold General   15    the half rate as built
#:     red Officer    30    one pull a tick: is that the held trigger?
#:     blue Minor     7.5   a quarter
#: Beams of 1 s with 2.5 s between, on every difficulty element: ai\generic ships 0.25 to 1.25 s
#: over the four elements (0.7 to 1.0 s on the second) and 2.0 to 2.8 s between on three of them.
#: That also keeps the stock heat below the overheat: a held second makes 0.75 of it at most (0.025
#: a round), the pause loses 0.875. The row's aim fields (burst origin and return, error) stay as
#: shipped. The weapon is stock but for the beam's damage, 3.0 -> 0.5 a round: the player keeps the
#: shipped shield (70; stun 7 s, so nothing refills between beams) over a body that cannot run out,
#: and counts the beams until the shield breaks: N for white, 2 N for gold if a pull is one round,
#: N for red if 30 is the held trigger, 4 N for blue.
R_FOCUS = _p(RW, 'rifle', 'focus_rifle', 'focus_rifle')
R_FOCUS_BEAM = _p(RW, 'rifle', 'focus_rifle', 'projectiles', 'focus_rifle_beam')
BM_N = ((R_ELITE, 7.5), (R_GENERAL, 15.0), (R_OFFICER, 30.0), (R_ULTRA, 0.0))
BM_VOLLEY = (1.0, 1.0, 2.5, 2.5)
BM_DAMAGE = 0.5


def _burst_scripts(m, report, unwoken=B_UNWOKEN):
    """The stand-and-shoot command script of the station rig, and sc_spawn_start without the
    spawners of `unwoken` (three directions: the one left = four stations). Returns the script's index."""
    import hud_titles as ht
    idx = _stand_and_shoot(m, report, unwoken=())
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _kind = ht.SCRIPTS[R_GAME]
    root = next(m.u32(e + ro) for e in m.follow_all(base, [so], [se], 'all') if m.resolve_stringid(m.u32(e)) == 'sc_spawn_start')
    fn, st = _statements(t, root)
    drop = [g for g in st if _verb(t, g) in [('wake', n) for n in unwoken]]
    if len(drop) != len(unwoken):
        raise SystemExit('sc_spawn_start: %d of the %d wakes found' % (len(drop), len(unwoken)))
    kept = [g for g in st if g not in drop]
    prev = fn
    for g in kept:                                   # the chain is relinked over the kept statements
        t.set_next(prev, (t.at(g)['salt'] << 16) | g)
        prev = g
    report.append({'tag': 'scnr script sc_spawn_start', 'field': ', '.join('(wake %s)' % n for n in unwoken), 'old': 'called',
                   'new': 'skipped', 'note': 'aid: %d direction(s) = %d stations' % (4 - len(unwoken), 4 * (4 - len(unwoken)))})
    return idx


def stage_burst2(check=False):
    return stage_burst(check, 'burst2', B2_N, B2_VOLLEY)


def stage_beam(check=False):
    return stage_burst(check, 'beam', BM_N, BM_VOLLEY, weapon=R_FOCUS, as_burst=False, own_shield=True,
                       damage=(R_FOCUS_BEAM, BM_DAMAGE))


def stage_burst(check=False, kind='burst', rates=None, volley=None, weapon=None, as_burst=True, own_shield=False,
                damage=None):
    """The four-station rig. `weapon` is what the stations carry (the Needle Rifle); `as_burst` makes it
    a burst weapon (the burst copies); `damage` = (damage effect, value) sets a round's damage;
    `own_shield` leaves the player the shipped shield over a body that cannot run out (else: god shield)."""
    import math
    ew, RT = _reach_modules()
    rates, volley, weapon = rates or A_N, volley or A_BURST, weapon or B_WEAPON
    src, dst, _live = paths(kind, R_GAME, A_LEVEL)
    if check:
        return dst, check_burst(dst, rates, weapon, damage)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    BAR = 'Barrels'
    what = 'TEST burst: Needle Rifle, bursts of %d at %g rounds a second, %g s recovery' % (B_SHOTS, B_INSIDE, B_RECOVERY)
    wplug = F.reg.get('weap')
    nb = tag(m, 'weap', weapon)
    for f, v in ((('Rounds Per Second', B_INSIDE), ('Rounds Per Second Max', B_INSIDE), ('Acceleration Time', 0.0),
                  ('Rate Of Fire Acceleration Rate', 30.0), ('Deceleration Time', 0.0),
                  ('Rate Of Fire Deceleration Rate', 30.0), ('Fire Recovery Time', B_RECOVERY)) if as_burst else ()):
        F.put('weap', weapon, f, BAR, value=v, note=what)
    for f in (('Shots Per Fire', 'Shots Per Fire Max') if as_burst else ()):
        fld = wplug.find(f, BAR, 0)
        for e in m.follow_all(nb, fld['block_offsets'], fld['block_sizes'], 'all'):
            was = _i16(m, e + fld['offset'])
            struct.pack_into('<h', m.data, e + fld['offset'], B_SHOTS)
            rep.append({'tag': 'weap ' + _leaf(weapon), 'field': f, 'old': was, 'new': B_SHOTS, 'note': what})
    if damage:
        for f in W_DAMAGE_FIELDS:
            F.put('jpt!', damage[0], f, value=damage[1],
                  note="aid: a weak round, so that the player's own shield lasts a few volleys and they can be counted")

    # ---- the ranks: their rows, immortal, no promotion ----
    cplug = F.reg.get('char')
    for c, rof in rates:
        _own_firing_rows(m, ew, c, (weapon,), rof, rep, burst=volley, keep=(c == R_ELITE))
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', c, f, 'Vitality Properties', value=1e6, note='aid: a station cannot die')
    for c in (R_ELITE, R_OFFICER):
        struct.pack_into('<I', m.data, tag(m, 'char', c) + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)
    fr = cplug.find('Maximum Firing Range', 'Weapons Properties', 0)
    for cpath, cb in m.find_tags('char', '*'):
        for e in m.follow_all(cb, fr['block_offsets'], fr['block_sizes'], 'all'):
            if (hp._tag_name_by_id(m, m.u32(e + 0x10)) or '').lower() == weapon.lower():
                was = _f32(m, e + fr['offset'])
                struct.pack_into('<f', m.data, e + fr['offset'], W_RANGE)
                rep.append({'tag': 'char ' + _leaf(cpath), 'field': 'Maximum Firing Range, ' + _leaf(weapon),
                            'old': round(was, 2), 'new': W_RANGE, 'note': 'aid: a station fires only at close range'})
    script_idx = _burst_scripts(m, rep)

    # ---- four stations on open ground inside the boundary, everything else emptied ----
    base = hp._scnr_base(m)
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ps = m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    pstart, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    squads, emptied, script_sid = {}, [], None
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        squads[name] = sq
        for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
            if m.resolve_stringid(m.u32(sp + 0x5C)) == A_SCRIPT:
                script_sid = m.u32(sp + 0x5C)
        if any(w in name for w in A_EMPTY):
            for off in (0x30, ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]):
                struct.pack_into('<i', m.data, sq + off, 0)
            emptied.append(name)
    if script_sid is None:
        raise SystemExit('no spawn point names %s' % A_SCRIPT)
    x0, x1, y0, y1 = W_INSIDE
    cand = set()
    for z in m.follow_all(base, [W_ZONES[0]], [W_ZONES[1]], 'all'):
        if bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1') != W_ZONE:
            continue
        for f in m.follow_all(z, [W_FPOS[0]], [W_FPOS[1]], 'all'):
            q = struct.unpack_from('<fff', m.data, f)
            flags = struct.unpack_from('<H', m.data, f + W_FPOS[2])[0]
            if flags & W_FP_OPEN_GROUND == W_FP_OPEN_GROUND and x0 <= q[0] <= x1 and y0 <= q[1] <= y1 \
                    and math.dist(q[:2], pstart[:2]) >= W_START_CLEAR:
                cand.add(q)
    # the four NEAREST spots that still lie B_APART from each other: a short walk, one station in range at a time
    spots = []
    for q in sorted(cand, key=lambda q: math.dist(q[:2], pstart[:2])):
        if all(math.dist(q[:2], s2[:2]) >= B_APART for s2 in spots):
            spots.append(q)
        if len(spots) == len(rates):
            break
    if len(spots) < len(rates):
        raise SystemExit('only %d spots %g wu apart' % (len(spots), B_APART))
    spots.sort(key=lambda q: (math.atan2(q[1] - pstart[1], q[0] - pstart[0]) - face + math.pi) % (2 * math.pi))
    by_name = {m.resolve_stringid(m.u32(sp + 0xC)): sp for sp in m.follow_all(squads[B_SQUAD], [ew.SP], [ew.SP_ES], 'all')}
    stations = []
    for j, ((c, rof), (x, y, z)) in enumerate(zip(rates, spots)):
        sp = by_name['esc0_%02d' % (j + 1)]
        struct.pack_into('<fff', m.data, sp + 0x14, x, y, z)
        struct.pack_into('<fff', m.data, sp + 0x24, math.atan2(pstart[1] - y, pstart[0] - x), 0.0, 0.0)
        struct.pack_into('<hhhh', m.data, sp + ew.SP_CHAR, cnames.index(c), wnames.index(weapon.lower()), -1, -1)
        struct.pack_into('<h', m.data, sp + 0x3E, 0)
        struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
        struct.pack_into('<I', m.data, sp + 0x5C, script_sid)
        struct.pack_into('<h', m.data, sp + 0x60, script_idx)
        stations.append('%s/esc0_%02d: %s, %g pulls a second, at (%.0f, %.0f, %.0f), %.0f wu from the start'
                        % (B_SQUAD, j + 1, _leaf(c), rof, x, y, z, math.dist((x, y), pstart[:2])))

    # ---- the player: god shield, or (own_shield) the shipped shield over a body that does not run out ----
    aid = ['emptied (placed whole by the scripts): %d squads' % len(emptied)]
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            for e in m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[:1]:
                if own_shield:                       # as on the wolf copy
                    sec = m.follow_all(tb, [HLMT_ROOT_SECTIONS[0]], [HLMT_ROOT_SECTIONS[1]], 'all')[0]
                    body, share = _f32(m, e + RT.GOD[0][0]), _f32(m, sec + HLMT_SECTION_SHARE)
                    struct.pack_into('<f', m.data, e + RT.GOD[0][0], body * W_BODY_FACTOR)
                    struct.pack_into('<f', m.data, sec + HLMT_SECTION_SHARE, share * W_BODY_FACTOR)
                    aid.append('player %s: body %.0f -> %.0f and its section share %.4f -> %.1f; shield %.0f, stun %.0f s, '
                               'recharge %.0f s as shipped' % (leaf, body, body * W_BODY_FACTOR, share, share * W_BODY_FACTOR,
                                                                _f32(m, e + RT.GOD[1][0]), _f32(m, e + RT.GOD[2][0]),
                                                                _f32(m, e + RT.GOD[3][0])))
                    continue
                for off, v in RT.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                struct.pack_into('<f', m.data, tb + RT.HLMT_ROOT_VITALITY, 1e6)
                aid.append('god shield: %s body + shield 1e6' % leaf)
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-34s %-46s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for st in stations:
        print('   station ' + st)
    for a in aid:
        print('   aid: ' + a)
    chk = check_burst(dst, rates, weapon, damage)
    log({'event': 'staged', 'kind': kind, 'game': R_GAME, 'level': 'm70_bonus Lone Wolf', 'map': dst, 'baseline': src,
         'writes': rep, 'stations': stations, 'emptied': emptied, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_burst(dst, rates=None, weapon=None, damage=None):
    import math
    import hud_titles as ht
    ew, RT = _reach_modules()
    weapon = weapon or B_WEAPON
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    wplug = F.reg.get('weap')
    out = {_leaf(weapon): {f: round(F.get('weap', weapon, f, 'Barrels')[0], 4) for f in
                           ('Rounds Per Second', 'Rounds Per Second Max', 'Fire Recovery Time', 'Heat Generated Per Round')}}
    nb = tag(m, 'weap', weapon)
    for f in ('Shots Per Fire', 'Shots Per Fire Max'):
        fld = wplug.find(f, 'Barrels', 0)
        out[_leaf(weapon)][f] = [_i16(m, e + fld['offset']) for e in m.follow_all(nb, fld['block_offsets'], fld['block_sizes'], 'all')]
    if damage:
        out['damage effect ' + _leaf(damage[0])] = {f: round(F.get('jpt!', damage[0], f)[0], 4) for f in W_DAMAGE_FIELDS}
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _k = ht.SCRIPTS[R_GAME]
    for e in m.follow_all(base, [so], [se], 'all'):
        nm = m.resolve_stringid(m.u32(e))
        if nm in (A_SCRIPT, 'sc_spawn_start'):
            _fn, st = _statements(t, m.u32(e + ro))
            out['script ' + nm] = [' '.join(str(x) for x in _verb(t, g) if x is not None) for g in st]
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ps = m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    pstart, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    pts = []
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        if bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1') != B_SQUAD:
            continue
        for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
            nm = m.resolve_stringid(m.u32(sp + 0xC))
            if nm.startswith('esc0'):
                pos = struct.unpack_from('<fff', m.data, sp + 0x14)
                pts.append(pos)
                rel = math.degrees((math.atan2(pos[1] - pstart[1], pos[0] - pstart[0]) - face + math.pi) % (2 * math.pi) - math.pi)
                out['%s/%s' % (B_SQUAD, nm)] = '%s + %s, script %s (#%d), %.0f m from the start, %.0f degrees to the %s' % (
                    cnames[_i16(m, sp + ew.SP_CHAR)], wnames[_i16(m, sp + ew.SP_WEAP)],
                    m.resolve_stringid(m.u32(sp + 0x5C)), _i16(m, sp + 0x60), math.dist(pos[:2], pstart[:2]) * 3.048,
                    abs(rel), 'left' if rel > 0 else 'right')
    out['closest two stations (wu)'] = round(min(math.dist(a[:2], b[:2]) for i, a in enumerate(pts) for b in pts[:i]), 1)
    for c, _n in rates or A_N:
        for e in m.follow_all(tag(m, 'char', c), [ew.GEN_FPP], [0x1C], 'all'):
            if _leaf(hp._tag_name_by_id(m, m.u32(e + 0xC))) == _leaf(weapon):
                els = m.follow_all(e, [0x10], [0x40], 'all')
                out[_leaf(c)] = 'pulls %s, volley %s s, pause %s s' % (sorted({round(_f32(m, x), 3) for x in els}),
                                                                         sorted({round(_f32(m, x + 0x20), 2) for x in els}),
                                                                         sorted({round(_f32(m, x + 0x28), 2) for x in els}))
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            out['player ' + leaf] = {'body': _f32(m, e + RT.GOD[0][0]), 'shield': _f32(m, e + RT.GOD[1][0]),
                                     'shield stun': _f32(m, e + RT.GOD[2][0]), 'shield recharge': _f32(m, e + RT.GOD[3][0])}
    for k2, v in out.items():
        print('   read back %-46s %s' % (k2, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, Lone Wolf, tenth copy (pulls): numbers above 30 on the beam, and what a number is
# worth on a bullet weapon between 10 and 30 (eight stations)
# --------------------------------------------------------------------------------------------
#: The user, 2026-12-28, on the beam copy (held 5 beams, 15 -> 8, 30 -> 9, 7.5 -> 14): 'Question is
#: then, does a higher rate work, right? If the used rate is worse than held, at what rate is it
#: the same? Is there even a rate like that? What about weapons that are held but start with a
#: different rate from 30?'
#: What is known. A pulled trigger: N pulls a second, one round a pull, counted up to 5 a second
#: (wolf, burst, burst2); on the beam 30 did no more than 15. A held trigger: the weapon's own rate
#: by the fire rule measured 2026-11-23 on the player's weapons in every game (rate / 30 is added
#: each tick, a round leaves when the sum reaches 1 and the sum starts over): a round every
#: ceil(30 / rate) ticks, so a tag rate of 30 fires 30, anything from 15 to below 30 fires 15, 10
#: to below 15 fires 10. Not known: (a) whether a number above 30 turns into the held trigger;
#: (b) whether an ENEMY's held trigger follows that rule (a tag rate of 20 = 15 rounds); (c) what
#: a number is worth between the rungs (13: 13 pulls, or 10, or 15) and whether 30 is 15 on
#: bullets as on the beam.
#: Two squads of the proven rig, eight stations, all firing volleys of 1 s with 2.5 s between:
#:   Focus Rifle, exactly as on the beam copy (stock but for the beam's damage 0.5), on the four
#:   spots and colours of that copy, so its counts are the yardstick (held 5, 15 -> 8, 30 -> 9):
#:     blue Minor 31    gold General 60    red Officer 120    white Ultra 1000
#:   Plasma Rifle made a plain automatic at a tag rate of 20 (flat, no recovery, no heat; bolt
#:   damage 0.22), on the next four spots:
#:     white Ultra 0 (held)   red Officer 30   gold General 13   blue Minor 10
#: The Plasma Rifle counts pulls: a pull fires one bolt whatever the weapon's rate (wolf copy).
#: Bolt damage: plasma_slow x energy_shield_thin 1.6 x Legendary enemy damage 1.6 (reports/ttk),
#: which is what the wolf copy measured (2.0 a bolt broke the 70 shield in about 14 bolts); at
#: 15 bolts a second and volleys of 1 s that is 8 to 13 volleys, depending on how much of a
#: volley sweeps in.
PL_RATE = 20.0
PL_PR_DAMAGE = 0.22
PL_UNWOKEN = ('sc_spawn_bottom', 'sc_spawn_left')
#: squad, weapon, (rank, pulls a second) in the order its four spots are dealt (by bearing round the
#: start, from behind on the right to the left); the first squad takes the four nearest spots
PL_PLAN = (
    ('sq_top_01', R_FOCUS, ((R_ELITE, 31.0), (R_GENERAL, 60.0), (R_OFFICER, 120.0), (R_ULTRA, 1000.0))),
    ('sq_right_01', R_PLASMA_RIFLE, ((R_ELITE, 10.0), (R_GENERAL, 13.0), (R_OFFICER, 30.0), (R_ULTRA, 0.0))),
)
PL_DAMAGE = ((R_FOCUS_BEAM, BM_DAMAGE), (R_PR_DAMAGE, PL_PR_DAMAGE))
PL_FLAT = (('Rounds Per Second', PL_RATE), ('Rounds Per Second Max', PL_RATE), ('Acceleration Time', 0.0),
           ('Rate Of Fire Acceleration Rate', 30.0), ('Deceleration Time', 0.0),
           ('Rate Of Fire Deceleration Rate', 30.0), ('Fire Recovery Time', 0.0), ('Heat Generated Per Round', 0.0))
PL_READ = ('Rounds Per Second', 'Rounds Per Second Max', 'Rate Of Fire Acceleration Rate', 'Fire Recovery Time',
           'Heat Generated Per Round')


def stage_pulls(check=False):
    """Two squads of the four-station rig: the Focus Rifle of the beam copy under numbers above 30, and
    a Plasma Rifle made a plain automatic (tag rate PL_RATE) under 0 and three numbers."""
    import math
    ew, RT = _reach_modules()
    src, dst, _live = paths('pulls', R_GAME, A_LEVEL)
    if check:
        return dst, check_pulls(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    what = 'TEST pulls: Plasma Rifle, a plain automatic at a tag rate of %g, no recovery, no heat' % PL_RATE
    for f, v in PL_FLAT:
        F.put('weap', R_PLASMA_RIFLE, f, 'Barrels', value=v, note=what)
    for dmg, v in PL_DAMAGE:
        for f in W_DAMAGE_FIELDS:
            F.put('jpt!', dmg, f, value=v,
                  note="aid: a weak round, so that the player's own shield lasts a few volleys and they can be counted")

    # ---- the ranks: one private row a weapon, immortal, no promotion ----
    weapons = tuple(w for _s, w, _plan in PL_PLAN)
    ranks = [c for c, _n in PL_PLAN[0][2]]
    for c in ranks:
        _own_firing_rows(m, ew, c, weapons, {w: dict(plan)[c] for _s, w, plan in PL_PLAN}, rep, burst=BM_VOLLEY,
                         keep=(c == R_ELITE))
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', c, f, 'Vitality Properties', value=1e6, note='aid: a station cannot die')
    for c in (R_ELITE, R_OFFICER):
        struct.pack_into('<I', m.data, tag(m, 'char', c) + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)
    fr = F.reg.get('char').find('Maximum Firing Range', 'Weapons Properties', 0)
    want = {w.lower() for w in weapons}
    for cpath, cb in m.find_tags('char', '*'):
        for e in m.follow_all(cb, fr['block_offsets'], fr['block_sizes'], 'all'):
            w = (hp._tag_name_by_id(m, m.u32(e + 0x10)) or '').lower()
            if w in want:
                was = _f32(m, e + fr['offset'])
                struct.pack_into('<f', m.data, e + fr['offset'], W_RANGE)
                rep.append({'tag': 'char ' + _leaf(cpath), 'field': 'Maximum Firing Range, ' + _leaf(w),
                            'old': round(was, 2), 'new': W_RANGE, 'note': 'aid: a station fires only at close range'})
    script_idx = _burst_scripts(m, rep, unwoken=PL_UNWOKEN)

    # ---- eight stations on open ground inside the boundary, everything else emptied ----
    base = hp._scnr_base(m)
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ps = m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    pstart, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    squads, emptied, script_sid = {}, [], None
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        squads[name] = sq
        for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
            if m.resolve_stringid(m.u32(sp + 0x5C)) == A_SCRIPT:
                script_sid = m.u32(sp + 0x5C)
        if any(w in name for w in A_EMPTY):
            for off in (0x30, ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]):
                struct.pack_into('<i', m.data, sq + off, 0)
            emptied.append(name)
    if script_sid is None:
        raise SystemExit('no spawn point names %s' % A_SCRIPT)
    x0, x1, y0, y1 = W_INSIDE
    cand = set()
    for z in m.follow_all(base, [W_ZONES[0]], [W_ZONES[1]], 'all'):
        if bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1') != W_ZONE:
            continue
        for f in m.follow_all(z, [W_FPOS[0]], [W_FPOS[1]], 'all'):
            q = struct.unpack_from('<fff', m.data, f)
            flags = struct.unpack_from('<H', m.data, f + W_FPOS[2])[0]
            if flags & W_FP_OPEN_GROUND == W_FP_OPEN_GROUND and x0 <= q[0] <= x1 and y0 <= q[1] <= y1 \
                    and math.dist(q[:2], pstart[:2]) >= W_START_CLEAR:
                cand.add(q)
    # the NEAREST spots that still lie B_APART from each other, as on the burst copies: the first four
    # are that copy's own four, so the Focus Rifles stand where they stood on the beam copy
    need = sum(len(plan) for _s, _w, plan in PL_PLAN)
    spots = []
    for q in sorted(cand, key=lambda q: math.dist(q[:2], pstart[:2])):
        if all(math.dist(q[:2], s2[:2]) >= B_APART for s2 in spots):
            spots.append(q)
        if len(spots) == need:
            break
    if len(spots) < need:
        raise SystemExit('only %d spots %g wu apart' % (len(spots), B_APART))

    def bearing(q):
        return (math.atan2(q[1] - pstart[1], q[0] - pstart[0]) - face + math.pi) % (2 * math.pi)
    stations, k = [], 0
    for sname, weapon, plan in PL_PLAN:
        mine = sorted(spots[k:k + len(plan)], key=bearing)
        k += len(plan)
        by_name = {m.resolve_stringid(m.u32(sp + 0xC)): sp for sp in m.follow_all(squads[sname], [ew.SP], [ew.SP_ES], 'all')}
        for j, ((c, rof), (x, y, z)) in enumerate(zip(plan, mine)):
            sp = by_name['esc0_%02d' % (j + 1)]
            struct.pack_into('<fff', m.data, sp + 0x14, x, y, z)
            struct.pack_into('<fff', m.data, sp + 0x24, math.atan2(pstart[1] - y, pstart[0] - x), 0.0, 0.0)
            struct.pack_into('<hhhh', m.data, sp + ew.SP_CHAR, cnames.index(c), wnames.index(weapon.lower()), -1, -1)
            struct.pack_into('<h', m.data, sp + 0x3E, 0)
            struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
            struct.pack_into('<I', m.data, sp + 0x5C, script_sid)
            struct.pack_into('<h', m.data, sp + 0x60, script_idx)
            stations.append('%s/esc0_%02d: %s + %s, %g pulls a second, at (%.0f, %.0f, %.0f), %.0f wu from the start'
                            % (sname, j + 1, _leaf(c), _leaf(weapon), rof, x, y, z, math.dist((x, y), pstart[:2])))

    # ---- the player: the shipped shield over a body that does not run out, as on the wolf copy ----
    aid = ['emptied (placed whole by the scripts): %d squads' % len(emptied)]
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            sec = m.follow_all(tb, [HLMT_ROOT_SECTIONS[0]], [HLMT_ROOT_SECTIONS[1]], 'all')[0]
            body, share = _f32(m, e + RT.GOD[0][0]), _f32(m, sec + HLMT_SECTION_SHARE)
            struct.pack_into('<f', m.data, e + RT.GOD[0][0], body * W_BODY_FACTOR)
            struct.pack_into('<f', m.data, sec + HLMT_SECTION_SHARE, share * W_BODY_FACTOR)
            aid.append('player %s: body %.0f -> %.0f and its section share %.4f -> %.1f; shield %.0f, stun %.0f s, '
                       'recharge %.0f s as shipped' % (leaf, body, body * W_BODY_FACTOR, share, share * W_BODY_FACTOR,
                                                        _f32(m, e + RT.GOD[1][0]), _f32(m, e + RT.GOD[2][0]),
                                                        _f32(m, e + RT.GOD[3][0])))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-34s %-46s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for st in stations:
        print('   station ' + st)
    for a in aid:
        print('   aid: ' + a)
    chk = check_pulls(dst)
    log({'event': 'staged', 'kind': 'pulls', 'game': R_GAME, 'level': 'm70_bonus Lone Wolf', 'map': dst, 'baseline': src,
         'writes': rep, 'stations': stations, 'emptied': emptied, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_pulls(dst):
    import math
    import hud_titles as ht
    ew, RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    weapons = [w for _s, w, _plan in PL_PLAN]
    out = {_leaf(w): {f: round(F.get('weap', w, f, 'Barrels')[0], 4) for f in PL_READ} for w in weapons}
    for dmg, _v in PL_DAMAGE:
        out['damage effect ' + _leaf(dmg)] = {f: round(F.get('jpt!', dmg, f)[0], 4) for f in W_DAMAGE_FIELDS}
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _k = ht.SCRIPTS[R_GAME]
    for e in m.follow_all(base, [so], [se], 'all'):
        nm = m.resolve_stringid(m.u32(e))
        if nm in (A_SCRIPT, 'sc_spawn_start'):
            _fn, st = _statements(t, m.u32(e + ro))
            out['script ' + nm] = [' '.join(str(x) for x in _verb(t, g) if x is not None) for g in st]
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ps = m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    pstart, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    pts, placed = [], 0
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        placed += bool(m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')) and any(w in name for w in A_EMPTY)
        if name not in [s for s, _w, _plan in PL_PLAN]:
            continue
        for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
            nm = m.resolve_stringid(m.u32(sp + 0xC))
            if nm.startswith('esc0'):
                pos = struct.unpack_from('<fff', m.data, sp + 0x14)
                pts.append(pos)
                rel = math.degrees((math.atan2(pos[1] - pstart[1], pos[0] - pstart[0]) - face + math.pi) % (2 * math.pi) - math.pi)
                out['%s/%s' % (name, nm)] = '%s + %s, script %s (#%d), %.0f m from the start, %.0f degrees to the %s' % (
                    cnames[_i16(m, sp + ew.SP_CHAR)], wnames[_i16(m, sp + ew.SP_WEAP)],
                    m.resolve_stringid(m.u32(sp + 0x5C)), _i16(m, sp + 0x60), math.dist(pos[:2], pstart[:2]) * 3.048,
                    abs(rel), 'left' if rel > 0 else 'right')
    out['whole-placed squads that still hold spawn points'] = placed
    out['closest two stations (wu)'] = round(min(math.dist(a[:2], b[:2]) for i, a in enumerate(pts) for b in pts[:i]), 1)
    x0, x1, y0, y1 = W_INSIDE
    out['stations outside x %g..%g, y %g..%g' % W_INSIDE] = sum(1 for q in pts if not (x0 <= q[0] <= x1 and y0 <= q[1] <= y1))
    for c, _n in PL_PLAN[0][2]:
        rows = {}
        for e in m.follow_all(tag(m, 'char', c), [ew.GEN_FPP], [0x1C], 'all'):
            w = _leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)))
            if w in [_leaf(x) for x in weapons]:
                els = m.follow_all(e, [0x10], [0x40], 'all')
                rows[w] = 'pulls %s, volley %s s, pause %s s' % (sorted({round(_f32(m, x), 3) for x in els}),
                                                                  sorted({round(_f32(m, x + 0x20), 2) for x in els}),
                                                                  sorted({round(_f32(m, x + 0x28), 2) for x in els}))
        out[_leaf(c)] = rows
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            out['player ' + leaf] = {'body': _f32(m, e + RT.GOD[0][0]), 'shield': _f32(m, e + RT.GOD[1][0]),
                                     'shield stun': _f32(m, e + RT.GOD[2][0]), 'shield recharge': _f32(m, e + RT.GOD[3][0])}
    for k2, v in out.items():
        print('   read back %-46s %s' % (k2, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, Lone Wolf, fifth copy: the lead time on the PLAYER's side, on Elites that walk a line
# --------------------------------------------------------------------------------------------
#: The user, 2026-12-22, after the enemy's side was settled (enemies lead by their own Target
#: Leading; the bolt's lead time changed nothing for them): 'How would we measure Lead time? Can we
#: test it on the Elite instead?' -- the Banshees of the lead copy never turned the reticle red.
#: What is measured: the player's shot is STEERED at the target the reticle holds, by at most the
#: weapon's Deviation Angle (plugin: "the maximum angle that a projectile is allowed to deviate from
#: the gun barrel due to autoaim"); the projectile's Autoaim Leading Maximum Lead Time would be how
#: far ahead of a moving target that steering aims. So: four rifles alike but for the bolt's lead
#: time and the steering, fired at Elites that walk a straight line past the start.
#:     Plasma Rifle     steered (Deviation Angle 40 degrees), lead time 3.0
#:     Plasma Repeater  steered,                               lead time 0
#:     Spike Rifle      steered,                               lead time 0.1
#:     Needle Rifle     NOT steered (Deviation Angle 0),       lead time 3.0
#: All four: bolt 16 wu/s, no gravity, no spread, the same wide autoaim, one hit kills. A steered
#: bolt with no lead flies at where the Elite WAS, so it passes behind him by his speed x the
#: flight time (about 0.6 s at the lane) whatever the player's own aim does.
#: The walkers: the level has no walking command script, only cs_fly_to ones. cs_go_to is the same
#: compiled shape (group + name node, one point argument: m20 #9739 / m70_bonus #7782, compared
#: byte by byte), so the route's first statement gets cs_go_to's opcode (661 for 649) and the
#: script ends after it: (cs_go_to ps_fork02/p0) (ai_erase ai_current_squad). 322 of the 328
#: walking commands on literal points that the campaign ships target a point that carries a ground
#: reference, so p0 sits ON one of the level's own firing positions and takes that position's
#: reference (same two words: BSP index, sector). The four dropship squads become one Elite each,
#: on foot; sc_fork_* places each again the moment it is gone (walked off or shot).
K_FRONT = 10.0                          # the lane crosses this far in front of the player start
K_END = 4.0                             # ... and ends this far to the player's LEFT of that point
K_SPAWNS = (17.0, 22.0, 27.0, 32.0)     # where the four appear: wu to the player's RIGHT of it
K_SNAP = 2.0                            # an open ground position this near each ideal point, or stop
K_SPEED, K_DAMAGE = 16.0, 1000.0
K_DEVIATION, K_AUTOAIM = 40.0, 20.0     # degrees
K_AUTOAIM_RANGE = (60.0, 50.0)          # Autoaim Range, Autoaim Falloff Range
K_FLY_TO, K_GO_TO = 649, 661            # Reach opcodes: cs_fly_to <point>, cs_go_to <point>
K_RING = 0.25                           # the placer's ring round the marker; 0 and 240 degrees held weapons
R_SPIKE_SHARD = _p(RW, 'rifle', 'spike_rifle', 'projectiles', 'spike_rifle_shard')
R_NR_SHARD = _p(RW, 'rifle', 'needle_rifle', 'projectiles', 'needle_rifle_shard')
R_NR_IMPACT = _p(RW, 'rifle', 'needle_rifle', 'projectiles', 'damage_effects', 'needle_rifle_shard_impact')
#: (weapon, projectile, damage effect, lead time, steered)
K_RIFLES = ((R_PLASMA_RIFLE, R_PR_BOLT, R_PR_DAMAGE, 3.0, True),
            (R_REPEATER, R_REP_BOLT, R_REP_DAMAGE, 0.0, True),
            (R_SPIKE, R_SPIKE_SHARD, R_SPIKE_SHARD, 0.1, True),
            (R_NEEDLE_RIFLE, R_NR_SHARD, R_NR_IMPACT, 3.0, False))
K_IN_HAND = (('primary', R_PLASMA_RIFLE), ('secondary', R_REPEATER))
K_LAID_OUT = (R_SPIKE, R_NEEDLE_RIFLE)
K_WALKER, K_WALKER_WEAPON = R_ELITE, R_PLASMA_PISTOL
#: KIND walk2 (user, 2026-12-23, on the walk result: 'Cards can just change that, ideally setting the
#: Steered flag on on a normal step and off on a reversed' / 'a Deviation Angle of 0 did not switch
#: the lead off. What's open here?'). There is no steered flag: the walk copy's 'steered' was the
#: weapon's Deviation Angle (40 degrees against 0), and the Needle Rifle at 0 still led, only worse
#: -- on a shard that differs from the plasma bolts in more than that. So: the SAME lead time 1.0
#: (what the plasma bolts ship) under three Deviation Angles, on bolts of one family, and one rifle
#: at 2.0 (the card's ceiling for explosive weapons) to see whether more lead overshoots:
#:     Plasma Rifle     lead 1.0, Deviation Angle 40
#:     Plasma Repeater  lead 1.0, Deviation Angle 0      (what it ships)
#:     Spike Rifle      lead 1.0, Deviation Angle 5      (the size the precise weapons ship)
#:     Plasma Pistol    lead 2.0, Deviation Angle 40     (tap, never hold: a held trigger charges)
R_PP_BOLT = _p(RW, 'pistol', 'plasma_pistol', 'projectiles', 'plasma_pistol_bolt')
R_PP_DAMAGE = _p(RW, 'pistol', 'plasma_pistol', 'projectiles', 'damage_effects', 'plasma_pistol_bolt')
K2_RIFLES = ((R_PLASMA_RIFLE, R_PR_BOLT, R_PR_DAMAGE, 1.0, 40.0),
             (R_REPEATER, R_REP_BOLT, R_REP_DAMAGE, 1.0, 0.0),
             (R_SPIKE, R_SPIKE_SHARD, R_SPIKE_SHARD, 1.0, 5.0),
             (R_PLASMA_PISTOL, R_PP_BOLT, R_PP_DAMAGE, 2.0, 40.0))
K2_LAID_OUT = (R_SPIKE, R_PLASMA_PISTOL)
PT_BSP, PT_REF, FP_BSP, FP_REF = 0x32, 0x34, 0xE, 0x18     # point: BSP index, ground reference; firing position: the same two


def _walk_scripts(m, report):
    """sc_spawn_start wakes only the four dropship spawners (as on the lead copy), and the route
    becomes (cs_go_to ps_fork02/p0) (ai_erase ai_current_squad). Returns the route's script index."""
    import hud_titles as ht
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    if not t.ok():
        raise SystemExit('no compiled scripts')
    so, se, ro, _kind = ht.SCRIPTS[R_GAME]
    roots = {}
    for k, e in enumerate(m.follow_all(base, [so], [se], 'all')):
        roots[m.resolve_stringid(m.u32(e))] = (k, m.u32(e + ro))

    def datum(g):
        return (t.at(g)['salt'] << 16) | g
    fn, st = _statements(t, roots['sc_spawn_start'][1])
    verbs = [_verb(t, g) for g in st]
    tail = [('wake', 'sc_fork_bottom'), ('wake', 'sc_fork_right'), ('wake', 'sc_fork_left'), ('wake', 'sc_fork_top')]
    if verbs[-4:] != tail or verbs[0] != ('wake', 'sc_spawn_bottom'):
        raise SystemExit('sc_spawn_start is not as expected: %s' % verbs)
    t.set_next(fn, datum(st[-4]))
    report.append({'tag': 'scnr script sc_spawn_start', 'field': 'first statement',
                   'old': '(wake sc_spawn_bottom) and %d more before the dropship spawners' % (len(st) - 5),
                   'new': '(wake sc_fork_bottom)',
                   'note': 'aid: no infantry, no escalation, no Wraiths; the four dropship spawners only'})
    idx, root = roots[L_ROUTE]
    fn, st = _statements(t, root)
    names = [_verb(t, g)[0] for g in st]
    want = ['cs_fly_to'] * 4 + ['cs_fly_to_and_face', 'sleep'] + ['cs_fly_to'] * 3 + ['ai_erase']
    if names != want or _verb(t, st[0])[1] != L_PSET + '/p0':
        raise SystemExit('%s is not as expected: %s' % (L_ROUTE, names))
    g = st[0]
    for i in (g, t.at(g)['child']):
        e = t.base + i * t.size
        if struct.unpack_from('<H', m.data, e + 2)[0] != K_FLY_TO:
            raise SystemExit('%s: record %d is not cs_fly_to (opcode %d)' % (L_ROUTE, i, struct.unpack_from('<H', m.data, e + 2)[0]))
        struct.pack_into('<H', m.data, e + 2, K_GO_TO)
    t.set_next(g, datum(st[-1]))
    report.append({'tag': 'scnr script ' + L_ROUTE, 'field': 'first statement, opcode of its group and name records',
                   'old': '%d cs_fly_to' % K_FLY_TO, 'new': '%d cs_go_to' % K_GO_TO,
                   'note': 'TEST 6: the actor WALKS to the point (the printed name stays cs_fly_to: it is only a string)'})
    report.append({'tag': 'scnr script ' + L_ROUTE, 'field': 'statement after the first',
                   'old': '(cs_fly_to %s/p1) and 7 more' % L_PSET, 'new': '(ai_erase ai_current_squad)',
                   'note': 'TEST 6: one walk, then gone; sc_fork_* places the squad again at once'})
    return idx


def _walk_ground(m):
    """[(position, firing position offset)] of the hill's open ground positions."""
    base = hp._scnr_base(m)
    out = []
    for z in m.follow_all(base, [W_ZONES[0]], [W_ZONES[1]], 'all'):
        if bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1') != W_ZONE:
            continue
        for f in m.follow_all(z, [W_FPOS[0]], [W_FPOS[1]], 'all'):
            if struct.unpack_from('<H', m.data, f + W_FPOS[2])[0] & W_FP_OPEN_GROUND == W_FP_OPEN_GROUND:
                out.append((struct.unpack_from('<fff', m.data, f), f))
    return out


def _walk_frame(m, RT):
    """(player start, the point K_FRONT wu in front of it, the unit vector to the player's left)."""
    import math
    ps = m.follow_all(hp._scnr_base(m), [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    start, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    return start, (start[0] + K_FRONT * math.cos(face), start[1] + K_FRONT * math.sin(face)), (-math.sin(face), math.cos(face))


def _walk_lane(m, ew, RT, rep, route_idx):
    """The walking lane: the route's point on open ground, and the four dropship squads as one
    Elite each on foot. Returns the lines for the report."""
    import math
    base = hp._scnr_base(m)
    start, front, left = _walk_frame(m, RT)
    ground = _walk_ground(m)

    def at(s):
        """The open ground position nearest the lane's point s wu to the player's left of `front`."""
        ideal = (front[0] + s * left[0], front[1] + s * left[1])
        q, f = min(ground, key=lambda g: math.dist(g[0][:2], ideal))
        if math.dist(q[:2], ideal) > K_SNAP:
            raise SystemExit('no open ground within %.1f wu of the lane at %+.0f' % (K_SNAP, s))
        return q, f
    end, end_fp = at(K_END)
    p0 = _lead_points(m)['p0']
    was = struct.unpack_from('<fff', m.data, p0 + L_PT[2])
    was_ref = bytes(m.data[p0 + PT_BSP:p0 + PT_REF + 4]).hex()
    struct.pack_into('<fff', m.data, p0 + L_PT[2], *end)
    m.data[p0 + PT_BSP:p0 + PT_BSP + 2] = m.data[end_fp + FP_BSP:end_fp + FP_BSP + 2]
    m.data[p0 + PT_REF:p0 + PT_REF + 4] = m.data[end_fp + FP_REF:end_fp + FP_REF + 4]
    rep.append({'tag': 'scnr point %s/p0' % L_PSET, 'field': 'Position; BSP index + ground reference',
                'old': '%s; %s' % ([round(v, 1) for v in was], was_ref),
                'new': '%s; %s' % ([round(v, 1) for v in end], bytes(m.data[p0 + PT_BSP:p0 + PT_REF + 4]).hex()),
                'note': 'TEST 6: the end of the walk, ON a firing position of the level and with its ground reference'})

    squads = {}
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        squads[bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')] = sq
    vnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)) or '') for e in m.follow_all(base, [L_VPAL[0]], [L_VPAL[1]], 'all')]
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    walker, weapon = cnames.index(K_WALKER), wnames.index(K_WALKER_WEAPON.lower())
    ncell = m.follow_all(squads[L_NATIVE], [ew.CELL_BLOCKS[0]], [ew.CELL_ES], 'all')[0]
    script_sid = m.u32(ncell + L_CELL_SCRIPT)
    if m.resolve_stringid(script_sid) != L_ROUTE or _i16(m, ncell + L_CELL_SCRIPT_IDX) != route_idx:
        raise SystemExit('%s does not run %s' % (L_NATIVE, L_ROUTE))
    yaw = math.atan2(left[1], left[0])
    walkers, seen = [], set()
    for k, name in enumerate(L_FORKS):
        sq = squads[name]
        cells = [c for off in ew.CELL_BLOCKS for c in m.follow_all(sq, [off], [ew.CELL_ES], 'all')]
        sps = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')
        if len(cells) != 1 or len(sps) != 1:
            raise SystemExit('%s: %d cells, %d spawn points' % (name, len(cells), len(sps)))
        cell, sp = cells[0], sps[0]
        was = (vnames[_i16(m, cell + L_CELL_VEHICLE)], m.resolve_stringid(m.u32(cell + L_CELL_SCRIPT)))
        struct.pack_into('<h', m.data, cell + L_CELL_VEHICLE, -1)                # on foot
        RT._one(m, cell + ew.CELL_CHARS, walker)
        struct.pack_into('<I', m.data, cell + L_CELL_SCRIPT, script_sid)
        struct.pack_into('<h', m.data, cell + L_CELL_SCRIPT_IDX, route_idx)
        q, f = at(-K_SPAWNS[k])
        if f in seen:
            raise SystemExit('two walkers on one spot')
        seen.add(f)
        struct.pack_into('<fff', m.data, sp + 0x14, *q)
        struct.pack_into('<fff', m.data, sp + L_SP_FACING, yaw, 0.0, 0.0)
        struct.pack_into('<hhhh', m.data, sp + ew.SP_CHAR, walker, weapon, -1, -1)
        struct.pack_into('<h', m.data, sp + 0x3E, 0)
        struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
        struct.pack_into('<I', m.data, sp + 0x5C, script_sid)                   # the spawn point's own script too:
        struct.pack_into('<h', m.data, sp + 0x60, route_idx)                    # the route proven on foot (wolf)
        walkers.append('%s: %s on %s -> %s + %s on foot, %s on the cell and on the spawn point; appears at (%.1f, %.1f, %.1f), '
                       '%.0f wu from the start, walks %.0f wu'
                       % (name, was[0], was[1], _leaf(K_WALKER), _leaf(K_WALKER_WEAPON), L_ROUTE, q[0], q[1], q[2],
                          math.dist(q[:2], start[:2]), math.dist(q[:2], end[:2])))
    return squads, walkers


def _walk_deviation(steered):
    """The fifth member of a rifle row: True = K_DEVIATION, False = 0, a number = that many degrees."""
    return K_DEVIATION if steered is True else 0.0 if steered is False else float(steered)


def stage_walk2(check=False):
    return stage_walk(check, 'walk2', K2_RIFLES, K_IN_HAND, K2_LAID_OUT)


def stage_walk(check=False, kind='walk', rifles=None, in_hand=None, laid_out=None):
    import math
    ew, RT = _reach_modules()
    rifles, in_hand, laid_out = rifles or K_RIFLES, in_hand or K_IN_HAND, laid_out or K_LAID_OUT
    src, dst, _live = paths(kind, R_GAME, A_LEVEL)
    if check:
        return dst, check_walk(dst, rifles)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows

    # ---- TEST 6, the player's side: four rifles alike but for the lead time and the steering ----
    for w, proj, dmg, lead, steered in rifles:
        dev = _walk_deviation(steered)
        what = 'TEST 6: %s, Deviation Angle %g degrees, lead time %g' % (_leaf(w), dev, lead)
        for f in ('Initial Velocity', 'Final Velocity'):
            F.put('proj', proj, f, value=K_SPEED, note='TEST 6: all four bolts the same slow speed')
        F.put('proj', proj, 'Air Gravity Scale', value=0.0, note='TEST 6: all four fly straight')
        F.put('proj', proj, L_LEAD, value=lead, note=what)
        for f in W_DAMAGE_FIELDS:
            F.put('jpt!', dmg, f, value=K_DAMAGE, note='aid: one hit kills')
        F.put('weap', w, 'Deviation Angle', value=math.radians(dev), note=what)
        F.put('weap', w, 'Autoaim Angle', value=math.radians(K_AUTOAIM), note='TEST 6: the same wide autoaim on all four')
        F.put('weap', w, 'Autoaim Range', value=K_AUTOAIM_RANGE[0], note='TEST 6: the same wide autoaim on all four')
        F.put('weap', w, 'Autoaim Falloff Range', value=K_AUTOAIM_RANGE[1], note='TEST 6: the same wide autoaim on all four')
        for f in ('Minimum Error', 'Error Angle', 'Error Angle Max', 'Heat Generated Per Round'):
            F.put('weap', w, f, 'Barrels', value=0.0, note='aid: no spread, no heat')

    # ---- the walkers: one hit kills, no promotion ----
    for f, v in (('Normal Body Vitality', 1.0), ('Legendary Body Vitality', 1.0),
                 ('Normal Shield Vitality', 0.0), ('Legendary Shield Vitality', 0.0)):
        F.put('char', K_WALKER, f, 'Vitality Properties', value=v, note='aid: a walker dies of one hit')
    struct.pack_into('<I', m.data, tag(m, 'char', K_WALKER) + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)

    # ---- scripts, lane, squads ----
    route_idx = _walk_scripts(m, rep)
    squads, walkers = _walk_lane(m, ew, RT, rep, route_idx)
    emptied = []
    for name, sq in squads.items():
        if any(w in name for w in L_EMPTY):
            for off in (0x30, ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]):
                struct.pack_into('<i', m.data, sq + off, 0)
            emptied.append(name)

    # ---- the player: god shield, two rifles in hand, two laid out on the two spots that held ----
    aid = ['emptied (placed whole by the scripts): %d squads' % len(emptied)]
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            for e in m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in RT.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                struct.pack_into('<f', m.data, tb + RT.HLMT_ROOT_VITALITY, 1e6)
                aid.append('god shield: %s body + shield 1e6' % leaf)
    base = hp._scnr_base(m)
    pf = F.reg.get('scnr').find('Primary Rounds Loaded', 'Player Starting Profile', 0)
    for poff in m.follow_all(base, pf['block_offsets'], pf['block_sizes'], 'all'):
        for slot, w in in_hand:
            ref = hp._weap_ref_id(m, w, R_GAME)
            if ref is None:
                raise SystemExit('%s is not in this map' % w)
            lay = hp._STARTING_SLOTS[R_GAME]
            old = hp._tag_name_by_id(m, m.u32(poff + lay[slot]['ref'] + lay['id_at']))
            hp._write_starting_weapon(m, poff, slot, ref, 0, 0, R_GAME)
            aid.append('starting profile %r, %s: %s -> %s (a battery weapon: 0/0 rounds = its full charge)'
                       % (bytes(m.data[poff:poff + 0x20]).split(b'\0')[0].decode('latin-1'), slot, _leaf(old), _leaf(w)))
    for r in hp._apply_spawn_weapons(m, R_GAME, {'groups': [list(laid_out)], 'radius': K_RING}, F.reg):
        if not r.get('ok'):
            raise SystemExit('not placed: %s' % r)
    # the placer rings two weapons at 0 and 180 degrees; 180 was never tried on this platform (120 is
    # a hole in it: the Plasma Repeater of the lead copy fell through). 0 and 240 both held a weapon.
    lay = hp._MAP_WEAPONS[R_GAME]
    woff, wes = lay['weapons']
    n, wb = m.i32(base + woff), hp._block_base(m, base + woff)
    named = hp.reach_named_markers(m, R_GAME)
    E = hp._MAP_EQUIPMENT[R_GAME]
    marker = struct.unpack_from('<fff', m.data, hp._block_base(m, base + E['items'][0]) + named['enhancer_marker1'] * E['items'][1] + hp._EQ_POS)
    for k, ang in enumerate((0.0, 240.0)):
        e = wb + (n - 2 + k) * wes
        z = _f32(m, e + hp._EQ_POS + 8)
        pos = (marker[0] + K_RING * math.cos(math.radians(ang)), marker[1] + K_RING * math.sin(math.radians(ang)), z)
        struct.pack_into('<fff', m.data, e + hp._EQ_POS, *pos)
        aid.append('laid out: %s at (%.3f, %.3f, %.3f), %g degrees round the marker (a spot that held a weapon before)'
                   % (_leaf(laid_out[k]), pos[0], pos[1], pos[2], ang))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-34s %-52s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for w in walkers:
        print('   walker ' + w)
    for a in aid:
        print('   aid: ' + a)
    chk = check_walk(dst, rifles)
    log({'event': 'staged', 'kind': kind, 'game': R_GAME, 'level': 'm70_bonus Lone Wolf', 'map': dst, 'baseline': src,
         'writes': rep, 'walkers': walkers, 'emptied': emptied, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_walk(dst, rifles=None):
    import math
    import hud_titles as ht
    ew, RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    out = {}
    for w, proj, dmg, _lead, _steered in (rifles or K_RIFLES):
        out[_leaf(w)] = {
            'deviation deg': round(math.degrees(F.get('weap', w, 'Deviation Angle')[0]), 2),
            'autoaim deg, range, falloff': [round(math.degrees(F.get('weap', w, 'Autoaim Angle')[0]), 2),
                                            F.get('weap', w, 'Autoaim Range')[0], F.get('weap', w, 'Autoaim Falloff Range')[0]],
            'spread': sorted({round(v, 4) for f in ('Minimum Error', 'Error Angle', 'Error Angle Max') for v in F.get('weap', w, f, 'Barrels')}),
            'bolt speed': [F.get('proj', proj, f)[0] for f in ('Initial Velocity', 'Final Velocity')],
            'gravity': F.get('proj', proj, 'Air Gravity Scale')[0],
            'lead time': round(F.get('proj', proj, L_LEAD)[0], 3),
            'damage': [F.get('jpt!', dmg, f)[0] for f in W_DAMAGE_FIELDS]}
    out[_leaf(K_WALKER) + ' body, shield (normal, legendary)'] = [
        F.get('char', K_WALKER, f, 'Vitality Properties')[0] for f in
        ('Normal Body Vitality', 'Legendary Body Vitality', 'Normal Shield Vitality', 'Legendary Shield Vitality')]
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _k = ht.SCRIPTS[R_GAME]
    route_idx = None
    for k, e in enumerate(m.follow_all(base, [so], [se], 'all')):
        nm = m.resolve_stringid(m.u32(e))
        if nm in ('sc_spawn_start', L_ROUTE):
            _fn, st = _statements(t, m.u32(e + ro))
            out['script ' + nm] = ['%s%s' % (' '.join(str(x) for x in _verb(t, g) if x is not None),
                                              '' if nm != L_ROUTE else ' [opcodes %d, %d]' % (t.at(g)['opcode'], t.at(t.at(g)['child'])['opcode']))
                                   for g in st]
            if nm == L_ROUTE:
                route_idx = k
    start, front, left = _walk_frame(m, RT)
    p0 = _lead_points(m)['p0']
    end = struct.unpack_from('<fff', m.data, p0 + L_PT[2])
    ground = _walk_ground(m)
    q, f = min(ground, key=lambda g: math.dist(g[0], end))
    out['walk ends at'] = '(%.2f, %.2f, %.2f): %.1f wu in front of the start, %.1f wu to its left, %.1f wu below it' % (
        end[0], end[1], end[2],
        (end[0] - start[0]) * left[1] - (end[1] - start[1]) * left[0],
        (end[0] - front[0]) * left[0] + (end[1] - front[1]) * left[1], start[2] - end[2])
    out['its ground reference'] = '%s (the firing position %.2f wu away holds %s)' % (
        bytes(m.data[p0 + PT_BSP:p0 + PT_REF + 4]).hex(), math.dist(q, end),
        (bytes(m.data[f + FP_BSP:f + FP_BSP + 2]) + bytes(m.data[f + FP_REF:f + FP_REF + 4])).hex())
    vnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)) or '') for e in m.follow_all(base, [L_VPAL[0]], [L_VPAL[1]], 'all')]
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    placed = 0
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        placed += bool(m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')) and any(w in name for w in L_EMPTY)
        if name in L_FORKS:
            cell = m.follow_all(sq, [ew.CELL_BLOCKS[0]], [ew.CELL_ES], 'all')[0]
            sp = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')[0]
            s = struct.unpack_from('<fff', m.data, sp + 0x14)
            veh = _i16(m, cell + L_CELL_VEHICLE)
            # how far the straight walk passes from the start
            ax, ay, bx, by = s[0], s[1], end[0], end[1]
            k2 = max(0.0, min(1.0, ((start[0] - ax) * (bx - ax) + (start[1] - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
            near = math.dist((ax + (bx - ax) * k2, ay + (by - ay) * k2), start[:2])
            out[name] = ('%d x %s (cell: %s) + %s, vehicle %s, script %s (#%d) on the cell and %s (#%d) on the spawn point; '
                         'at (%.1f, %.1f, %.1f), %.0f wu from the start, %.0f degrees to the right of where the player faces; '
                         'walks %.0f wu, passing the start at %.1f wu' % (
                             _i16(m, cell + ew.CELL_COUNT), cnames[_i16(m, sp + ew.SP_CHAR)],
                             '/'.join(cnames[_i16(m, e + ew.CELL_IDX)] for e in m.follow_all(cell, [ew.CELL_CHARS], [ew.CELL_ARR_ES], 'all')),
                             wnames[_i16(m, sp + ew.SP_WEAP)], 'none' if veh < 0 else vnames[veh],
                             m.resolve_stringid(m.u32(cell + L_CELL_SCRIPT)), _i16(m, cell + L_CELL_SCRIPT_IDX),
                             m.resolve_stringid(m.u32(sp + 0x5C)), _i16(m, sp + 0x60), s[0], s[1], s[2],
                             math.dist(s[:2], start[:2]),
                             math.degrees(math.atan2(-((s[0] - start[0]) * left[0] + (s[1] - start[1]) * left[1]),
                                                     (s[0] - start[0]) * left[1] - (s[1] - start[1]) * left[0])),
                             math.dist(s[:2], end[:2]), near))
    out['route script index'] = route_idx
    out['whole-placed squads that still hold spawn points'] = placed
    lay = hp._STARTING_SLOTS[R_GAME]
    pf = F.reg.get('scnr').find('Primary Rounds Loaded', 'Player Starting Profile', 0)
    for poff in m.follow_all(base, pf['block_offsets'], pf['block_sizes'], 'all'):
        out['starting profile'] = [_leaf(hp._tag_name_by_id(m, m.u32(poff + lay[s2]['ref'] + lay['id_at']))) for s2 in ('primary', 'secondary')]
    wl = hp._MAP_WEAPONS[R_GAME]
    woff, wes = wl['weapons']
    n, wb = m.i32(base + woff), hp._block_base(m, base + woff)
    for e in (wb + (n - 2) * wes, wb + (n - 1) * wes):
        pos = struct.unpack_from('<fff', m.data, e + hp._EQ_POS)
        out['laid out ' + wnames[_i16(m, e)]] = '(%.3f, %.3f, %.3f), %.2f wu from the start' % (pos[0], pos[1], pos[2], math.dist(pos[:2], start[:2]))
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            out['player ' + leaf] = {'body': _f32(m, e + RT.GOD[0][0]), 'shield': _f32(m, e + RT.GOD[1][0])}
    for k2, v in out.items():
        print('   read back %-44s %s' % (k2, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# The Assassins model flag (card session, commit 4dfd6459): test A on Halo 3, test B on Halo 2
# --------------------------------------------------------------------------------------------
GAME_ORDER = ('Halo 1', 'Halo 2', 'Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4')
CAMO_FLAG = 'active camo always on'


def _skull_path(name, game):
    """The character pattern of the skull card `name` in `game`: halo.json is READ, and the tag is
    resolved as the enhancer resolves it (the game's own entry, else 'default', else the nearest
    earlier game's)."""
    with io.open(os.path.join(os.path.dirname(HERE), 'halo.json'), encoding='utf-8') as f:
        card = json.load(f)['Skull modifiers'][name]
    t = card.get('tag')
    if isinstance(t, dict):
        if game in t:
            t = t[game]
        elif 'default' in t:
            t = t['default']
        else:
            earlier = [g for g in GAME_ORDER[:GAME_ORDER.index(game)] if g in t]
            t = t[earlier[-1]] if earlier else None
    cls, _sp, path = (t or '').partition(' ')
    if cls != 'char' or not path:
        raise SystemExit('%s: no char tag for %s (%r)' % (name, game, t))
    return path


def _camo_models(m, reg):
    """Leaf names of every model whose 'Active Camo Always On' bit is set."""
    off, bit, fmt = hp._camo_bit_field(reg.get('hlmt'), CAMO_FLAG)
    return sorted(_leaf(n) for n, b in m.find_tags('hlmt', '*')
                  if (struct.unpack_from(fmt, m.data, b + off)[0] >> bit) & 1)


def _camo_skulls(m, game, names, reg, rows):
    """The cards through the patcher's own handler, as a run applies them."""
    for name in names:
        path = _skull_path(name, game)
        row = hp._apply_camo(m, game, path, reg, name)
        if not row.get('ok') or row.get('skip'):
            raise SystemExit('%s did not act here: %s' % (name, row))
        rows.append({'tag': 'char ' + path, 'field': name + '  (halo_patch._apply_camo)',
                     'old': row.get('old'), 'new': row.get('new'), 'note': 'TEST camo: the real handler'})


# ---- test A: Halo 3, Cortana ------------------------------------------------------------------
C3_GAME, C3_LEVEL = 'Halo 3', '110_hc'
#: the squad the level places when it starts (ih_infection_spawn: ai_place intro_infection/01..10,
#: ten swarms of five at the hull breach 20 wu ahead); the level has no allies
C3_SQUAD = 'intro_infection'
C3_SKULLS = ('Assassins: Infection Form', 'Assassins: Combat Form')
#: five of its ten locations become bipeds; the Carrier Form's model is NOT flagged: the control
C3_DEAL = (('06', 'floodcombat_elite'), ('07', 'floodcombat_elite'), ('08', 'flood_combat_human'),
           ('09', 'floodcombat_brute'), ('10', 'flood_carrier'))
C3_LOC_NAME, C3_LOC_SWARM = 0x4, 0x36
#: KIND camo3b, the retest (user, 2026-12-22, after Halo 2 showed that its model flag draws nothing:
#: 'For Halo 3 Cortana, I can't remember if they were shimmering for sure, so we should retest it').
#: Same squad; three readings side by side. The Carrier Form no longer is the untouched control: it
#: carries the CHARACTER's own flag 'has active camo' (char General Flags bit 9, the route the
#: shipped Arbiter uses in this very map), with no model flag; the untouched control is a Tank Form.
C3B_DEAL = (('06', 'floodcombat_elite'), ('07', 'flood_combat_human'), ('08', 'floodcombat_brute'),
            ('09', 'flood_carrier'), ('10', 'flood_pureform_tank'))
C3B_CHAR_FLAG = ('flood_carrier', 'has active camo')
C3_CONTROL = {'camo3': 'flood_carrier', 'camo3b': 'flood_pureform_tank'}


def _c3_squad(m, ew):
    base = hp._scnr_base(m)
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        if bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1') == C3_SQUAD:
            fts = m.follow_all(sq, [ew.FT], [ew.FT_ES], 'all')
            if len(fts) != 1:
                raise SystemExit('%s: %d fire-teams' % (C3_SQUAD, len(fts)))
            return fts[0], m.follow_all(fts[0], [ew.LOCS], [ew.LOC_ES], 'all')
    raise SystemExit('squad %s not found' % C3_SQUAD)


def stage_camo3b(check=False):
    return stage_camo3(check, kind='camo3b')


def _char_flag(m, reg, leaf, bit_name, report=None):
    """Set (with `report`) or read one General Flags bit of the character whose leaf is `leaf`."""
    f = next(x for x in reg.get('char').fields if bit_name in (x.get('bits') or {}))
    path, tb = next((n, b) for n, b in m.find_tags('char', '*') if _leaf(n) == leaf)
    els = m.follow_all(tb, f['block_offsets'], f['block_sizes'], 'all')
    if len(els) != 1:
        raise SystemExit('%s owns %d %s elements' % (leaf, len(els), f['block_chain'][-1]))
    v = m.u32(els[0] + f['offset'])
    if report is not None:
        struct.pack_into('<I', m.data, els[0] + f['offset'], v | (1 << f['bits'][bit_name]))
        report.append({'tag': 'char ' + leaf, 'field': 'General Flags, ' + bit_name, 'old': 'off' if not v >> f['bits'][bit_name] & 1 else 'on',
                       'new': 'on', 'note': 'TEST camo: the character\'s own cloak flag, no model flag (the shipped Arbiter\'s route)'})
    return bool(m.u32(els[0] + f['offset']) >> f['bits'][bit_name] & 1)


def stage_camo3(check=False, kind='camo3'):
    import math
    import h3_enemy_weapons as ew
    import h3_armed_test as T
    src, dst, _live = paths(kind, C3_GAME, C3_LEVEL)
    if check:
        return dst, check_camo3(dst)
    print('## %s %s <- %s' % (C3_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, C3_GAME)
    ew.bind(C3_GAME, m, hp)
    F = Fields(m, C3_GAME)
    rep = F.rows
    before = _camo_models(m, F.reg)
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '')
              for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    start = struct.unpack_from('<fff', m.data, m.follow_all(base, [T.PSTART], [T.PSTART_ES], 'all')[0])
    ft, locs = _c3_squad(m, ew)
    by_name = {m.resolve_stringid(m.u32(l + C3_LOC_NAME)): l for l in locs}
    for lname, ch in (C3B_DEAL if kind == 'camo3b' else C3_DEAL):
        l = by_name[lname]
        was = cnames[_i16(m, l + ew.LOC_CHAR)] if _i16(m, l + ew.LOC_CHAR) >= 0 else \
            'the fire-team\'s ' + cnames[_i16(m, ft + ew.FT_CHAR)]
        swarm = _i16(m, l + C3_LOC_SWARM)
        struct.pack_into('<hhh', m.data, l + ew.LOC_CHAR, cnames.index(ch), -1, -1)       # character, weapon, 2nd
        struct.pack_into('<h', m.data, l + C3_LOC_SWARM, 0)
        struct.pack_into('<I', m.data, l + ew.LOC_VARIANT, 0)
        rep.append({'tag': 'scnr squad %s/%s' % (C3_SQUAD, lname), 'field': 'Character Type, Swarm Count',
                    'old': '%s, %d' % (was, swarm), 'new': '%s, 0' % ch,
                    'note': 'TEST camo: a biped at the start' + ('' if ch != C3_CONTROL[kind] else
                                                                 ' (its model is NOT flagged: the control)')})
    _camo_skulls(m, C3_GAME, C3_SKULLS, F.reg, rep)
    if kind == 'camo3b':
        _char_flag(m, F.reg, C3B_CHAR_FLAG[0], C3B_CHAR_FLAG[1], rep)
    after = _camo_models(m, F.reg)
    aid = ['models flagged before: %s; after: %s' % (before or 'none', ', '.join(after))]
    T.CHEAT_WEAPON, T.CHEAT_DAMAGE = 'no profile weapon', 'no cheat on this copy'   # god shield + run x2 only
    T.god_and_cheat(m, aid)
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-36s %-50s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_camo3(dst)
    log({'event': 'staged', 'kind': kind, 'game': C3_GAME, 'level': '110_hc Cortana', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_camo3(dst):
    import math
    import h3_enemy_weapons as ew
    import h3_armed_test as T
    m = open_quiet(dst, C3_GAME, readonly=True)
    ew.bind(C3_GAME, m, hp)
    reg = registry(C3_GAME)
    out = {'models with Active Camo Always On': _camo_models(m, reg),
           'flood_carrier char flag has active camo': _char_flag(m, reg, *C3B_CHAR_FLAG)}
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '')
              for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    start = struct.unpack_from('<fff', m.data, m.follow_all(base, [T.PSTART], [T.PSTART_ES], 'all')[0])
    ft, locs = _c3_squad(m, ew)
    for l in locs:
        c = _i16(m, l + ew.LOC_CHAR)
        pos = struct.unpack_from('<fff', m.data, l + T.LOC_POS)
        out['%s/%s' % (C3_SQUAD, m.resolve_stringid(m.u32(l + C3_LOC_NAME)))] = '%s, swarm count %d, %.0f wu from the start' % (
            cnames[c] if c >= 0 else cnames[_i16(m, ft + ew.FT_CHAR)] + ' (fire-team)', _i16(m, l + C3_LOC_SWARM),
            math.dist(pos, start))
    for _n, t in m.find_tags('hlmt', T.C + 'masterchief' + B + 'masterchief'):
        e = m.follow_all(t, [T.HLMT_DAMAGE], [T.HLMT_DAMAGE_ES], 'all')[0]
        out['masterchief body, shield'] = [_f32(m, e + T.GOD[0][0]), _f32(m, e + T.GOD[1][0])]
    for k, v in out.items():
        print('   read back %-40s %s' % (k, json.dumps(v)))
    return out


# ---- test B: Halo 2, Gravemind ----------------------------------------------------------------
C2_GAME, C2_LEVEL = 'Halo 2', '07a'
#: the level's first fight, placed at once by enc_council_chamber: two Honor Guard Brutes on the
#: pedestal the player stands beside, and the Grunts 13 wu off. The Chief is alone there.
C2_BRUTES, C2_SWARM = 'council_brute_ini', 'council_grunt_ini'
C2_SKULLS = ('Assassins: Brute', 'Assassins: Infection Form')
C2_SWARM_CHAR, C2_SWARM_COUNT, C2_SWARMS = 'flood_infection', 3, 4
#: the Grunts stand at the room's centre, where the player starts: a swarm there is on the shield
#: before it can be looked at. The swarms go to the first starting locations of four squads of
#: the upper gallery instead (12 to 15 wu off, 3.6 wu up; those squads come much later)
C2_SWARM_AT = ('council_lt_upper_brute_a', 'council_lt_upper_brute_c',
               'council_rt_upper_brute_a', 'council_rt_upper_brute_c')
#: KIND camo2b (user, 2026-12-22, after camo2: 'The H2 Brutes are also missing the cloaked effect,
#: which makes them impossible to be seen. We should try to apply it' / 'Let's try lending a cloak
#: shader to other entities in H2'). In Halo 2 a model names its own Active Camo Shader (hlmt
#: +0x94); only elite, grunt, masterchief and dervish ship one, all instances of the template
#: active_camo_opaque. A model without one has nothing to be drawn with when cloaked.
#: model leaf -> the model that lends its shader
C2B_LEND = (('brute', 'elite'), ('jackal', 'grunt'), ('flood_infection', 'grunt'))
C2B_SKULLS = ('Assassins: Brute', 'Assassins: Jackal', 'Assassins: Infection Form')
#: the wave Grunt squads of the left doors become Jackals (the right doors keep Grunts: the control)
C2B_JACKALS = ('council_lt_grunt_a', 'council_lt_grunt_b', 'council_lt_grunt_c')
#: two swarms on the floor (points p1 and p2 of the point set 'council', 10 wu from the start), two
#: on the gallery as before
C2B_FLOOR = ((-224.24, -146.8, 21.27), (-224.22, -139.59, 21.27))
HLMT2_CAMO_SHADER = 0x94               # tagRef, 8 bytes: class, datum
#: ai_council_orders hands the floor squads an order as soon as the player stands in a quarter of
#: the room; never woken here, so the Brutes keep NO order until the berserk script gives the last
#: one its first (ai_set_orders council_brute_ini council_floor_all, when one of the two is dead)
C2_SCRIPT, C2_UNWOKEN, C2_WAKE = 'enc_council_chamber', 'ai_council_orders', 22
C2_CARBINE = _p('objects', 'weapons', 'rifle', 'covenant_carbine', 'covenant_carbine')
H2_SQUADS, H2_LOCS, H2_ORDERS, H2_CPAL = (0x160, 0x74), (0x48, 0x64), (0x240, 0x7C), (0x178, 0x8)
H2_ORDER_FLAGS, H2_CAMO_BIT = 0x24, 6
H2_SCRIPT_BLOCK = (0x1B8, 0x28, 0x24)               # Scripts, element size, root datum
SQ2_GROUP, SQ2_COUNTS, SQ2_CHAR, SQ2_WEAP, SQ2_GRENADE, SQ2_ORDER = 0x26, 0x2C, 0x36, 0x3C, 0x40, 0x42
LOC2_CHAR, LOC2_SWARM, LOC2_SCRIPT, LOC2_SCRIPT_IDX = 0x20, 0x2E, 0x40, 0x60


def _h2_names(m, base, block):
    return [bytes(m.data[e:e + 32]).split(b'\0')[0].decode('latin-1')
            for e in m.follow_all(base, [block[0]], [block[1]], 'all')]


def _h2_skip_wake(m, report, unwoken=None, note=None):
    """Orphan (wake ai_council_orders), or (wake <unwoken>), in enc_council_chamber: one relink of
    `next`. Halo 2 keeps no names in the tree (function names are opcodes, a script argument is
    its index)."""
    unwoken = unwoken or C2_UNWOKEN
    import hud_titles as ht
    base = hp._scnr_base(m)
    t = ht.Tree(m, C2_GAME, hp._block_base, base)
    if not t.ok():
        raise SystemExit('no compiled scripts')
    scripts = m.follow_all(base, [H2_SCRIPT_BLOCK[0]], [H2_SCRIPT_BLOCK[1]], 'all')
    names = _h2_names(m, base, H2_SCRIPT_BLOCK)
    target = names.index(unwoken)
    _fn, st = _statements(t, m.u32(scripts[names.index(C2_SCRIPT)] + H2_SCRIPT_BLOCK[2]))
    hits = []
    for g in st:
        f = t.at(t.at(g)['child'])
        if f['opcode'] == C2_WAKE and f['next'] != ht.TERMINATOR \
                and (t.at(f['next'] & 0xFFFF)['value'] & 0xFFFF) == target:
            hits.append(g)
    if len(hits) != 1:
        raise SystemExit('expected one (wake %s) in %s, found %d' % (unwoken, C2_SCRIPT, len(hits)))
    how = ht._skip(t, hits[0])
    if not how:
        raise SystemExit('(wake %s) could not be skipped' % unwoken)
    report.append({'tag': 'scnr script ' + C2_SCRIPT, 'field': '(wake %s)' % unwoken, 'old': 'called', 'new': 'skipped',
                   'note': '%s (%s)' % (note or 'aid: the floor squads get no order from where the player stands', how)})


def _h2_wakes(m, script):
    """Names of the scripts `script` wakes, in order (read-back)."""
    import hud_titles as ht
    base = hp._scnr_base(m)
    t = ht.Tree(m, C2_GAME, hp._block_base, base)
    scripts = m.follow_all(base, [H2_SCRIPT_BLOCK[0]], [H2_SCRIPT_BLOCK[1]], 'all')
    names = _h2_names(m, base, H2_SCRIPT_BLOCK)
    _fn, st = _statements(t, m.u32(scripts[names.index(script)] + H2_SCRIPT_BLOCK[2]))
    out = []
    for g in st:
        f = t.at(t.at(g)['child'])
        if f['opcode'] == C2_WAKE and f['next'] != ht.TERMINATOR:
            out.append(names[t.at(f['next'] & 0xFFFF)['value'] & 0xFFFF])
    return out


def stage_camo2b(check=False):
    return stage_camo2(check, kind='camo2b')


def _hlmt2(m, leaf):
    """(path, base) of the Halo 2 character model objects\\characters\\<leaf>\\<leaf>."""
    path = _p('objects', 'characters', leaf, leaf)
    return path, tag(m, 'hlmt', path)


def _camo_shaders(m):
    """{model leaf: its Active Camo Shader} of every character model that names one."""
    out = {}
    for name, tb in m.find_tags('hlmt', _p('objects', 'characters', '*')):
        ident = m.u32(tb + HLMT2_CAMO_SHADER + 4)
        if ident != 0xFFFFFFFF:
            out[_leaf(name)] = (hp._tag_name_by_id(m, ident) or '?').split('characters' + B)[-1]
    return out


def stage_camo2(check=False, kind='camo2'):
    lend = kind == 'camo2b'
    src, dst, _live = paths(kind, C2_GAME, C2_LEVEL)
    if check:
        return dst, check_camo2(dst)
    print('## %s %s <- %s' % (C2_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    import h2_armed_test as T
    m = open_quiet(work, C2_GAME)
    F = Fields(m, C2_GAME)
    rep = F.rows
    before = _camo_models(m, F.reg)
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    orders = m.follow_all(base, [H2_ORDERS[0]], [H2_ORDERS[1]], 'all')
    squads = dict(zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')))

    def oname(i):
        return onames[i] if 0 <= i < len(onames) else 'none'
    # ---- the two Brutes: no initial order ----
    sq = squads[C2_BRUTES]
    was = _i16(m, sq + SQ2_ORDER)
    struct.pack_into('<h', m.data, sq + SQ2_ORDER, -1)
    rep.append({'tag': 'scnr squad ' + C2_BRUTES, 'field': 'Initial Order Index', 'old': oname(was), 'new': 'none',
                'note': 'TEST camo: %d x %s with no order -- only the model flag can cloak them'
                        % (_i16(m, sq + SQ2_COUNTS), cnames[_i16(m, sq + SQ2_CHAR)])})
    # ---- the Grunts of the first fight: Infection Forms, no order, no command scripts ----
    sq = squads[C2_SWARM]
    was = (cnames[_i16(m, sq + SQ2_CHAR)], _i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2), oname(_i16(m, sq + SQ2_ORDER)))
    struct.pack_into('<hh', m.data, sq + SQ2_COUNTS, C2_SWARMS, C2_SWARMS)
    struct.pack_into('<h', m.data, sq + SQ2_CHAR, cnames.index(C2_SWARM_CHAR))
    struct.pack_into('<hh', m.data, sq + SQ2_WEAP, -1, -1)
    struct.pack_into('<hh', m.data, sq + SQ2_GRENADE, 0, -1)                    # no grenades, no order
    # out of the floor's squad group: the encounter sends its next wave when that group is dead,
    # and a swarm that stays on the gallery (or cannot be seen) must not hold it up
    gnames = _h2_names(m, base, (0x158, 0x24))
    grp = _i16(m, sq + SQ2_GROUP)
    struct.pack_into('<h', m.data, sq + SQ2_GROUP, -1)
    rep.append({'tag': 'scnr squad ' + C2_SWARM, 'field': 'Parent Squad Group Index',
                'old': gnames[grp] if 0 <= grp < len(gnames) else grp, 'new': 'none',
                'note': 'aid: the next wave waits for the two Brutes only'})
    locs = m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all')
    if len(locs) != C2_SWARMS:
        raise SystemExit('%s: %d starting locations' % (C2_SWARM, len(locs)))
    scripts, spots = [], []
    for k, (l, donor) in enumerate(zip(locs, (C2_SWARM_AT[0], C2_SWARM_AT[2]) + C2_SWARM_AT[1:2] + C2_SWARM_AT[3:]
                                       if lend else C2_SWARM_AT)):
        d = m.follow_all(squads[donor], [H2_LOCS[0]], [H2_LOCS[1]], 'all')[0]
        m.data[l + 0x4:l + 0x1C] = m.data[d + 0x4:d + 0x1C]             # position, reference frame, facing
        if lend and k >= 2:
            struct.pack_into('<fff', m.data, l + 0x4, *C2B_FLOOR[k - 2])   # two swarms on the floor
        spots.append('(%.0f, %.0f, %.0f)' % struct.unpack_from('<fff', m.data, l + 0x4))
        scripts.append(bytes(m.data[l + LOC2_SCRIPT:l + LOC2_SCRIPT + 32]).split(b'\0')[0].decode('latin-1'))
        struct.pack_into('<hhh', m.data, l + LOC2_CHAR, -1, -1, -1)
        struct.pack_into('<h', m.data, l + LOC2_SWARM, C2_SWARM_COUNT)
        m.data[l + LOC2_SCRIPT:l + LOC2_SCRIPT + 32] = bytes(32)
        struct.pack_into('<h', m.data, l + LOC2_SCRIPT_IDX, -1)
    rep.append({'tag': 'scnr squad ' + C2_SWARM, 'field': 'Character, counts, Initial Order, placement scripts',
                'old': '%s, %d / %d, %s, %s' % (was[0], was[1], was[2], was[3], ', '.join(scripts)),
                'new': '%s, %d / %d swarms of %d, none, none; at %s' % (C2_SWARM_CHAR, C2_SWARMS, C2_SWARMS,
                                                                          C2_SWARM_COUNT, ', '.join(spots)),
                'note': 'TEST camo: Infection Forms at the start, the same way (no order), on the upper gallery '
                        '(starting locations of the upper squads)%s' % (' and, the last two, on the floor' if lend else '')})
    if lend:
        # ---- Jackals through the left doors, and the borrowed shaders ----
        for name in C2B_JACKALS:
            sq = squads[name]
            was = cnames[_i16(m, sq + SQ2_CHAR)]
            struct.pack_into('<h', m.data, sq + SQ2_CHAR, cnames.index('jackal'))
            struct.pack_into('<h', m.data, sq + SQ2_GRENADE, 0)
            rep.append({'tag': 'scnr squad ' + name, 'field': 'Character Type Index', 'old': was, 'new': 'jackal',
                        'note': 'TEST camo: a second species without a shader of its own (left doors)'})
        had = _camo_shaders(m)
        for leaf, donor in C2B_LEND:
            _tp, tb = _hlmt2(m, leaf)
            _dp, db = _hlmt2(m, donor)
            if m.u32(db + HLMT2_CAMO_SHADER + 4) == 0xFFFFFFFF:
                raise SystemExit('%s has no Active Camo Shader to lend' % donor)
            m.data[tb + HLMT2_CAMO_SHADER:tb + HLMT2_CAMO_SHADER + 8] = m.data[db + HLMT2_CAMO_SHADER:db + HLMT2_CAMO_SHADER + 8]
            rep.append({'tag': 'hlmt ' + leaf, 'field': 'Active Camo Shader', 'old': had.get(leaf, 'none'),
                        'new': had[donor], 'note': 'TEST camo: the %s model\'s shader, lent' % donor})
    # ---- the cards, then the order bits taken off again: the MODEL flag alone is under test ----
    flags_before = [m.u32(o + H2_ORDER_FLAGS) for o in orders]
    _camo_skulls(m, C2_GAME, C2B_SKULLS if lend else C2_SKULLS, F.reg, rep)
    took = [i for i, o in enumerate(orders) if m.u32(o + H2_ORDER_FLAGS) != flags_before[i]]
    for i in took:
        struct.pack_into('<I', m.data, orders[i] + H2_ORDER_FLAGS, flags_before[i])
    rep.append({'tag': 'scnr Orders', 'field': 'Flags bit %d Active Camo' % H2_CAMO_BIT,
                'old': 'set by the handler on %d order(s)' % len(took), 'new': 'cleared again on all of them',
                'note': 'TEST camo: no order of this copy cloaks a Brute, so what is cloaked is cloaked by its model; '
                        'the %d order(s) the level ships with the bit keep it'
                        % sum(1 for v in flags_before if v >> H2_CAMO_BIT & 1)})
    _h2_skip_wake(m, rep)
    after = _camo_models(m, F.reg)
    aid = ['models flagged before: %s; after: %s' % (before or 'none', ', '.join(after)),
           'god shield: ' + (', '.join(T.god_shield(m)) or 'NO player model')]
    aid += ['cheat: ' + a for a in T.cheat_map(m)]
    for r in hp._apply_spawn_weapons(m, C2_GAME, {'groups': [[C2_CARBINE]]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-30s %-52s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_camo2(dst)
    log({'event': 'staged', 'kind': kind, 'game': C2_GAME, 'level': '07a Gravemind', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_camo2(dst):
    m = open_quiet(dst, C2_GAME, readonly=True)
    reg = registry(C2_GAME)
    out = {'models with Active Camo Always On': _camo_models(m, reg),
           'models with an Active Camo Shader': _camo_shaders(m)}
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    orders = m.follow_all(base, [H2_ORDERS[0]], [H2_ORDERS[1]], 'all')
    camo_orders = {i for i, o in enumerate(orders) if m.u32(o + H2_ORDER_FLAGS) >> H2_CAMO_BIT & 1}
    out['orders with the Active Camo bit'] = sorted(onames[i] for i in camo_orders)
    brute_idx = {i for i, n in enumerate(cnames) if n.startswith('brute')}
    hit = []
    for name, sq in zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')):
        o = _i16(m, sq + SQ2_ORDER)
        if _i16(m, sq + SQ2_CHAR) in brute_idx and o in camo_orders:
            hit.append(name)
        if name in C2B_JACKALS:
            out[name] = '%d x %s' % (_i16(m, sq + SQ2_COUNTS), cnames[_i16(m, sq + SQ2_CHAR)])
        if name in (C2_BRUTES, C2_SWARM):
            locs = m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all')
            out[name] = '%d / %d x %s, squad group %d, order %s, %d locations at %s (reference frames %s), swarm counts %s, placement scripts %s' % (
                _i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2), cnames[_i16(m, sq + SQ2_CHAR)], _i16(m, sq + SQ2_GROUP),
                onames[o] if o >= 0 else 'none', len(locs),
                ['(%.0f, %.0f, %.0f)' % struct.unpack_from('<fff', m.data, l + 0x4) for l in locs],
                [_i16(m, l + 0x10) for l in locs], [_i16(m, l + LOC2_SWARM) for l in locs],
                [bytes(m.data[l + LOC2_SCRIPT:l + LOC2_SCRIPT + 32]).split(b'\0')[0].decode('latin-1') for l in locs])
    out['Brute squads whose initial order cloaks'] = hit
    out['scripts %s wakes' % C2_SCRIPT] = _h2_wakes(m, C2_SCRIPT)
    for k, v in out.items():
        print('   read back %-44s %s' % (k, json.dumps(v)))
    return out


# ---- test B, third copy: which route gives a cloak that can be seen? -----------------------------
#: The user on camo2b (2026-12-22): 'Brutes don't shimmer, completely invisible ... Grunts look
#: normal, Jackal and Brutes are completely invisible ... No cloak to be judged.' A lent shader
#: changes nothing under the model flag. Two things were never separated: does the model flag draw
#: nothing on ANY model, also one with its own shader (the Elite)? And what does the ORDER bit's
#: camo look like on a model with its own shader, with a lent one, with none?
#:   start   2 Elites, no order, MODEL FLAG only            -- the Elite has its own shader
#:           2 Honor Guard Brutes, ORDER BIT only           -- the brute model carries the Elite's
#:   doors   Grunts (own shader), Brutes (lent shader), Jackals (no shader): ORDER BIT only
C2C_SKULLS = ('Assassins: Elite', 'Assassins: Brute', 'Assassins: Jackal', 'Assassins: Grunt')
C2C_FLAG_KEPT = ('elite',)              # model flags the handler set that stay; all others are cleared again
C2C_ELITE, C2C_ELITE_WEAPON, C2C_ELITES = 'elite', 'plasma_rifle', 2
C2C_LEND = (('brute', 'elite'),)
H2_WPAL = (0x98, 0x28)


def stage_camo2c(check=False):
    src, dst, _live = paths('camo2c', C2_GAME, C2_LEVEL)
    if check:
        return dst, check_camo2c(dst)
    print('## %s %s <- %s' % (C2_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    import h2_armed_test as T
    m = open_quiet(work, C2_GAME)
    F = Fields(m, C2_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_WPAL[0]], [H2_WPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    orders = m.follow_all(base, [H2_ORDERS[0]], [H2_ORDERS[1]], 'all')
    squads = dict(zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')))
    gnames = _h2_names(m, base, (0x158, 0x24))
    # ---- the Grunts of the first fight: two Elites, no order, no command scripts, out of the floor group ----
    sq = squads[C2_SWARM]
    o, grp = _i16(m, sq + SQ2_ORDER), _i16(m, sq + SQ2_GROUP)
    was = '%d / %d x %s, order %s, group %s' % (_i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2), cnames[_i16(m, sq + SQ2_CHAR)],
                                                onames[o] if o >= 0 else 'none', gnames[grp] if grp >= 0 else 'none')
    struct.pack_into('<h', m.data, sq + SQ2_GROUP, -1)
    struct.pack_into('<hh', m.data, sq + SQ2_COUNTS, C2C_ELITES, C2C_ELITES)
    struct.pack_into('<h', m.data, sq + SQ2_CHAR, cnames.index(C2C_ELITE))
    struct.pack_into('<hh', m.data, sq + SQ2_WEAP, wnames.index(C2C_ELITE_WEAPON), -1)
    struct.pack_into('<hh', m.data, sq + SQ2_GRENADE, 0, -1)
    for l in m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all'):
        struct.pack_into('<hhh', m.data, l + LOC2_CHAR, -1, -1, -1)
        m.data[l + LOC2_SCRIPT:l + LOC2_SCRIPT + 32] = bytes(32)
        struct.pack_into('<h', m.data, l + LOC2_SCRIPT_IDX, -1)
    rep.append({'tag': 'scnr squad ' + C2_SWARM, 'field': 'the squad', 'old': was,
                'new': '%d / %d x %s + %s, order none, group none, no command scripts' % (C2C_ELITES, C2C_ELITES, C2C_ELITE, C2C_ELITE_WEAPON),
                'note': 'TEST camo: Elites at the start (team 7 as the Grunts were): the MODEL FLAG alone on a model that has its own shader'})
    # ---- Jackals through the left doors, the Elite's shader lent to the Brute model ----
    for name in C2B_JACKALS:
        s2 = squads[name]
        was = cnames[_i16(m, s2 + SQ2_CHAR)]
        struct.pack_into('<h', m.data, s2 + SQ2_CHAR, cnames.index('jackal'))
        struct.pack_into('<h', m.data, s2 + SQ2_GRENADE, 0)
        rep.append({'tag': 'scnr squad ' + name, 'field': 'Character Type Index', 'old': was, 'new': 'jackal',
                    'note': 'TEST camo: a species whose model has NO shader, under the order bit (left doors)'})
    had = _camo_shaders(m)
    for leaf, donor in C2C_LEND:
        _tp, tb = _hlmt2(m, leaf)
        _dp, db = _hlmt2(m, donor)
        m.data[tb + HLMT2_CAMO_SHADER:tb + HLMT2_CAMO_SHADER + 8] = m.data[db + HLMT2_CAMO_SHADER:db + HLMT2_CAMO_SHADER + 8]
        rep.append({'tag': 'hlmt ' + leaf, 'field': 'Active Camo Shader', 'old': had.get(leaf, 'none'), 'new': had[donor],
                    'note': 'TEST camo: the %s model\'s shader, lent' % donor})
    # ---- the cards through the handler; then the model flags come off again except the Elite's ----
    before = set(_camo_models(m, F.reg))
    flags_before = [m.u32(o2 + H2_ORDER_FLAGS) for o2 in orders]
    _camo_skulls(m, C2_GAME, C2C_SKULLS, F.reg, rep)
    off, bit, fmt = hp._camo_bit_field(F.reg.get('hlmt'), CAMO_FLAG)
    cleared = []
    for name, tb in m.find_tags('hlmt', '*'):
        v = struct.unpack_from(fmt, m.data, tb + off)[0]
        if (v >> bit) & 1 and _leaf(name) not in before and _leaf(name) not in C2C_FLAG_KEPT:
            struct.pack_into(fmt, m.data, tb + off, v & ~(1 << bit))
            cleared.append(_leaf(name))
    took = sum(1 for i, o2 in enumerate(orders) if m.u32(o2 + H2_ORDER_FLAGS) != flags_before[i])
    rep.append({'tag': 'hlmt', 'field': 'Flags bit 0 Active Camo Always On', 'old': 'set by the handler on ' + ', '.join(sorted(cleared)),
                'new': 'cleared again on those; kept on ' + ', '.join(C2C_FLAG_KEPT),
                'note': 'TEST camo: Brutes, Jackals and Grunts are cloaked by the ORDER bit alone (the handler set it on %d orders, '
                        'all kept); the Elites by the model flag alone' % took})
    _h2_skip_wake(m, rep)
    aid = ['models flagged: ' + ', '.join(_camo_models(m, F.reg)), 'god shield: ' + (', '.join(T.god_shield(m)) or 'NO player model')]
    aid += ['cheat: ' + a for a in T.cheat_map(m)]
    for r in hp._apply_spawn_weapons(m, C2_GAME, {'groups': [[C2_CARBINE]]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-30s %-40s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_camo2c(dst)
    log({'event': 'staged', 'kind': 'camo2c', 'game': C2_GAME, 'level': '07a Gravemind', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_camo2c(dst):
    m = open_quiet(dst, C2_GAME, readonly=True)
    reg = registry(C2_GAME)
    out = {'models with Active Camo Always On': _camo_models(m, reg), 'models with an Active Camo Shader': _camo_shaders(m)}
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_WPAL[0]], [H2_WPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    orders = m.follow_all(base, [H2_ORDERS[0]], [H2_ORDERS[1]], 'all')
    camo = {i for i, o in enumerate(orders) if m.u32(o + H2_ORDER_FLAGS) >> H2_CAMO_BIT & 1}
    out['orders with the Active Camo bit'] = len(camo)
    show = (C2_BRUTES, C2_SWARM, 'council_lt_brute_a', 'council_rt_brute_a', 'council_lt_grunt_a', 'council_rt_grunt_a')
    for name, sq in zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')):
        if name in show:
            o, w = _i16(m, sq + SQ2_ORDER), _i16(m, sq + SQ2_WEAP)
            out[name] = '%d / %d x %s + %s, team %d, group %d, order %s (%s)' % (
                _i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2), cnames[_i16(m, sq + SQ2_CHAR)],
                wnames[w] if w >= 0 else 'none', _i16(m, sq + 0x24), _i16(m, sq + SQ2_GROUP), onames[o] if o >= 0 else 'none',
                'camo bit' if o in camo else 'no camo bit')
    out['scripts %s wakes' % C2_SCRIPT] = _h2_wakes(m, C2_SCRIPT)
    for k, v in out.items():
        print('   read back %-44s %s' % (k, json.dumps(v)))
    return out


# ---- test B, fourth copy: the handler exactly as it writes -------------------------------------
#: The user on the settled result (2026-12-22): 'If the camo flag doesn't hurt, we might as well keep
#: it, unless it's noise.' Never staged: the model flag and the order bit TOGETHER, which is what
#: halo_patch._apply_camo writes in Halo 2 since 4dfd6459. Here the handler's output is left as it
#: is for three cards, on the level's own squads (the Honor Guard Brutes keep their order).
C2D_SKULLS = ('Assassins: Brute', 'Assassins: Grunt', 'Assassins: Jackal')


def stage_camo2d(check=False):
    src, dst, _live = paths('camo2d', C2_GAME, C2_LEVEL)
    if check:
        return dst, check_camo2c(dst)
    print('## %s %s <- %s' % (C2_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    import h2_armed_test as T
    m = open_quiet(work, C2_GAME)
    F = Fields(m, C2_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    squads = dict(zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')))
    for name in C2B_JACKALS:
        s2 = squads[name]
        was = cnames[_i16(m, s2 + SQ2_CHAR)]
        struct.pack_into('<h', m.data, s2 + SQ2_CHAR, cnames.index('jackal'))
        struct.pack_into('<h', m.data, s2 + SQ2_GRENADE, 0)
        rep.append({'tag': 'scnr squad ' + name, 'field': 'Character Type Index', 'old': was, 'new': 'jackal',
                    'note': 'aid: a third species (left doors)'})
    # the start Grunts leave the floor's squad group: the doors open when the two Brutes are dead,
    # whether or not the Grunts can be found
    gnames = _h2_names(m, base, (0x158, 0x24))
    sq = squads[C2_SWARM]
    grp = _i16(m, sq + SQ2_GROUP)
    struct.pack_into('<h', m.data, sq + SQ2_GROUP, -1)
    rep.append({'tag': 'scnr squad ' + C2_SWARM, 'field': 'Parent Squad Group Index',
                'old': gnames[grp] if 0 <= grp < len(gnames) else grp, 'new': 'none',
                'note': 'aid: the next wave waits for the two Brutes only'})
    _camo_skulls(m, C2_GAME, C2D_SKULLS, F.reg, rep)
    _h2_skip_wake(m, rep)
    aid = ['models flagged: ' + ', '.join(_camo_models(m, F.reg)), 'god shield: ' + (', '.join(T.god_shield(m)) or 'NO player model')]
    aid += ['cheat: ' + a for a in T.cheat_map(m)]
    for r in hp._apply_spawn_weapons(m, C2_GAME, {'groups': [[C2_CARBINE]]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-30s %-40s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_camo2c(dst)
    log({'event': 'staged', 'kind': 'camo2d', 'game': C2_GAME, 'level': '07a Gravemind', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


# ---- test B, fifth copy: a blank order that carries the camo bit; Infection Forms staged visibly ----
#: The user, 2026-12-23, on the two points left open: 'Halo 2 squads without an initial order: give
#: them an order with the bit, if it doesn't interfere with their behavior.' / 'Halo 2 Infection
#: Forms: Stage them visibly.' From data (all 13 levels): 153 squads have no initial order (elite 14,
#: flood_infection 10 of the 28 Infection squads, brute 7, grunt 4, jackal_sniper 2 ...), and Bungie
#: ships orders WITHOUT areas as initial orders (Gravemind's own cortana_0..4 / cortana_jail, Sacred
#: Icon's gap_phantom with style -1 and no forced status, Old Mombasa's e12_cov_inf0_3_init). So
#: the route is a new order appended to the level's Orders: no areas, no style, no forced combat
#: status, the Active Camo bit and nothing else. What map data cannot say is whether an actor under
#: an order without areas still moves and fights like one with no order at all.
#: The copy, with NO model flag anywhere and no card through the handler (so whatever has no order
#: bit is plainly visible):
#:   LEFT of the pedestal   2 Brutes + Infection Forms, NO order           -- visible: the control
#:   RIGHT of the pedestal  2 Brutes + Infection Forms, the BLANK ORDER    -- cloak? same behaviour?
#: Both groups are one squad each (the two the level places at once), same team, same weapons; the
#: Brutes are location overrides in a squad whose own character is the Infection Form, as the
#: level's native Infection squads are built (squad character flood_infection, locations with a
#: Swarm Count). WHERE: the open floor in front of the player. The four points the start Grunts
#: run to (council/p0..p3, the only positions of the Grunts' retreat area) are where the door
#: squads spawn too, i.e. INSIDE the closets behind the side doors -- the two floor swarms of
#: camo2b sat on p1 and p2 and could not have been seen even without a cloak. So the swarms stand
#: on firing positions of the floor areas 2 and 5, 4 to 5 wu from the start, left and right.
#: HELD: a swarm that attacks at once is on the shield before it can be looked at, so each swarm
#: location runs one of the Grunts' command scripts with its cs_go_to skipped (one relink): what
#: is left is cs_abort_on_damage and the script's own wait, so the swarm should sit where it is
#: placed until one of it is shot. Whether a creature obeys that is not known; if not, it attacks
#: at once and the look is a short one.
C2E_ORDER = 'u5_blank_camo'
C2E_LEFT, C2E_RIGHT = 'council_grunt_ini', 'council_brute_ini'
C2E_BRUTE, C2E_BRUTE_WEAPON, C2E_INFECTION = 'brute', 'brute_plasma_rifle', 'flood_infection'
C2E_SWARM = 4                                # Infection Forms per swarm location, two locations a side
C2E_TEAM, C2E_NO_UPGRADE = 7, 3              # the team of the level's own Grunts; Major Upgrade 'none'
C2E_PAIR = ((6.2, 4.3), (4.6, 4.6))          # the Brutes: wu ahead of the start, wu to the side
C2E_BERSERK = 'ai_council_brutes_berserk'
C2E_SNAP = 1.0                               # ... each on the nearest floor firing position, this near or stop
C2E_SWARM_AT = ((2.0, 4.0), (0.5, 4.0))      # the two swarm locations of a side: wu ahead, wu to the side
C2E_HOLD, C2E_HOLD_DROP = 'cs_council_grunt_c', 3     # the script the swarms run, and its statement that goes (cs_go_to)
H2_ZONES, H2_FPOS = (0x168, 0x38), (0x28, 0x20)
H2_CFLAGS = (0x1E0, 0x38)                    # Cutscene Flags: name +0x4, position +0x24, facing +0x30
H2_PSETS = ((0x1D8, 0x80), (0x0, 0x30), (0x20, 0x3C))      # Scripting Data -> Point Sets -> Points (position +0x20)
SQ2_TEAM, SQ2_UPGRADE = 0x24, 0x30
LOC2_POS, LOC2_RF, LOC2_FACING, LOC2_FLAGS, LOC2_WEAP = 0x4, 0x10, 0x14, 0x1C, 0x22


def _h2_start(m, base):
    """((x, y, z), facing in radians) of the cutscene flag player0_start: where the level's
    script puts the player (not the scenario's player start 0)."""
    for e in m.follow_all(base, [H2_CFLAGS[0]], [H2_CFLAGS[1]], 'all'):
        if bytes(m.data[e + 4:e + 0x24]).split(b'\0')[0] == b'player0_start':
            return struct.unpack_from('<fff', m.data, e + 0x24), _f32(m, e + 0x30)
    raise SystemExit('no cutscene flag player0_start')


def _h2_rel(start, facing, pos):
    """(wu ahead, wu to the RIGHT) of `pos` as the player sees it at the start."""
    import math
    dx, dy = pos[0] - start[0], pos[1] - start[1]
    return (dx * math.cos(facing) + dy * math.sin(facing), dx * math.sin(facing) - dy * math.cos(facing))


def _h2_where(start, facing, pos):
    a, r = _h2_rel(start, facing, pos)
    return '%.1f wu ahead, %.1f wu to the %s' % (a, abs(r), 'right' if r > 0 else 'left')


def _h2_point(m, base, pset, name):
    for ps in m.follow_all(base, [H2_PSETS[0][0], H2_PSETS[1][0]], [H2_PSETS[0][1], H2_PSETS[1][1]], 'all'):
        if bytes(m.data[ps:ps + 0x20]).split(b'\0')[0].decode('latin-1') != pset:
            continue
        for p in m.follow_all(ps, [H2_PSETS[2][0]], [H2_PSETS[2][1]], 'all'):
            if bytes(m.data[p:p + 0x20]).split(b'\0')[0].decode('latin-1') == name:
                return struct.unpack_from('<fff', m.data, p + 0x20)
    raise SystemExit('no point %s/%s' % (pset, name))


def _h2_loc(m, l, pos, facing, char=-1, weapon=-1, swarm=0, script=('', -1)):
    """Rewrite one Halo 2 starting location in place."""
    struct.pack_into('<fff', m.data, l + LOC2_POS, *pos)
    struct.pack_into('<h', m.data, l + LOC2_RF, -1)
    struct.pack_into('<ff', m.data, l + LOC2_FACING, facing, 0.0)
    struct.pack_into('<I', m.data, l + LOC2_FLAGS, 0)
    struct.pack_into('<hhh', m.data, l + LOC2_CHAR, char, weapon, -1)
    struct.pack_into('<hhhh', m.data, l + 0x28, -1, 0, 0, swarm)          # vehicle, seat, grenade, swarm count
    name = script[0].encode('latin-1')
    m.data[l + LOC2_SCRIPT:l + LOC2_SCRIPT + 32] = name + bytes(32 - len(name))
    struct.pack_into('<h', m.data, l + LOC2_SCRIPT_IDX, script[1])


def _h2_hold_script(m, report):
    """Take the cs_go_to out of C2E_HOLD (one relink): the script then only sets its abort rule and
    waits, so an actor that runs it stays where it was placed. Returns the script's index."""
    import hud_titles as ht
    base = hp._scnr_base(m)
    t = ht.Tree(m, C2_GAME, hp._block_base, base)
    scripts = m.follow_all(base, [H2_SCRIPT_BLOCK[0]], [H2_SCRIPT_BLOCK[1]], 'all')
    names = _h2_names(m, base, H2_SCRIPT_BLOCK)
    idx = names.index(C2E_HOLD)
    _fn, st = _statements(t, m.u32(scripts[idx] + H2_SCRIPT_BLOCK[2]))
    if len(st) != 5:
        raise SystemExit('%s: %d statements, expected 5' % (C2E_HOLD, len(st)))
    how = ht._skip(t, st[C2E_HOLD_DROP])
    if not how:
        raise SystemExit('%s: statement %d could not be skipped' % (C2E_HOLD, C2E_HOLD_DROP))
    report.append({'tag': 'scnr script ' + C2E_HOLD, 'field': 'statement %d (cs_go_to council/p2)' % (C2E_HOLD_DROP + 1),
                   'old': 'called', 'new': 'skipped',
                   'note': 'aid: an actor on this script stays where it is placed until it is hurt (%s)' % how})
    return idx


def stage_camo2f(check=False):
    """KIND camo2f (user on camo2e, 2026-12-23: 'Left infection forms there and plainly visible.
    Right infection forms there and plainly visible. Right Brutes shimmering.'): the order bit does
    not cloak the creature. The one route left is the model flag, never seen on a creature in the
    open. The same copy with ONE change: the card Assassins: Infection Form through the real
    handler (it flags the flood_infection model; the bit it sets lands on the blank order only)."""
    return stage_camo2e(check, 'camo2f', ('Assassins: Infection Form',))


#: KIND camo2g (user on camo2f, 2026-12-23: 'Both groups are completely invisible. Check if there is
#: another path for them to create the shimmer. If not, drop them from H2 only.'). Every camo field
#: of Halo 2's tags was listed. Unit camo (the order bit, ai_set_active_camo, unit_set_active_camo,
#: the powerup) does not reach a creature. What is left is the LOOK of the always-on flag: the
#: globals' Rasterizer Data holds two looks side by side,
#:     Refraction Amount 11, Distance Falloff 22, Tint Color (0.843, 0.839, 0.914)
#:     Hyper-Stealth Refraction 9, Hyper-Stealth Distance Falloff 9, Hyper-Stealth Tint Color (1, 1, 1)
#: and the shader passes read two amounts from an object ('Object Active Camo Amount', 'Object
#: Super Camo Amount'). If the model flag draws an object in the second look, its untinted, short
#: ranged refraction is why nothing is seen -- and a stronger look there would be a cloak that shows,
#: on a creature and on a biped alike. The copy: camo2f, the Brute model flagged too (left Brutes:
#: flag alone; right Brutes: flag and bit), and the second look made plainly stronger than the first.
C2G_SKULLS = ('Assassins: Infection Form', 'Assassins: Brute')
C2G_HYPER = (20.0, 40.0, (0.6, 0.65, 0.9))       # Hyper-Stealth Refraction, Distance Falloff, Tint Color
H2_GLOBALS = _p('globals', 'globals')
H2_CAMO_LOOK = (('Refraction Amount', 0xD8), ('Distance Falloff', 0xDC), ('Tint Color', 0xE0),
                ('Hyper-Stealth Refraction', 0xEC), ('Hyper-Stealth Distance Falloff', 0xF0), ('Hyper-Stealth Tint Color', 0xF4))


def _h2_camo_look(m, reg):
    """{field: value} of the globals' two active camo looks (matg Rasterizer Data)."""
    f = reg.get('matg').find('Hyper-Stealth Refraction', 'Rasterizer Data', 0)
    e = m.follow_all(tag(m, 'matg', H2_GLOBALS), f['block_offsets'], f['block_sizes'], 'all')[0]
    return e, {n: ([round(v, 3) for v in struct.unpack_from('<3f', m.data, e + o)] if 'Tint' in n else round(_f32(m, e + o), 3))
               for n, o in H2_CAMO_LOOK}


def stage_camo2g(check=False):
    return stage_camo2e(check, 'camo2g', C2G_SKULLS, C2G_HYPER)


def stage_camo2e(check=False, kind='camo2e', skulls=(), hyper=None):
    import math
    src, dst, _live = paths(kind, C2_GAME, C2_LEVEL)
    if check:
        return dst, check_camo2e(dst)
    print('## %s %s <- %s' % (C2_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    import h2_armed_test as T
    m = open_quiet(work, C2_GAME)
    F = Fields(m, C2_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_WPAL[0]], [H2_WPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    squads = dict(zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')))
    start, facing = _h2_start(m, base)
    ahead, right = (math.cos(facing), math.sin(facing)), (math.sin(facing), -math.cos(facing))
    floor = [p for z in m.follow_all(base, [H2_ZONES[0]], [H2_ZONES[1]], 'all')[:1]
             for p in (struct.unpack_from('<fff', m.data, e) for e in m.follow_all(z, [H2_FPOS[0]], [H2_FPOS[1]], 'all'))
             if abs(p[2] - start[2]) < 1.0]

    # ---- the blank order: appended to the level's Orders, the camo bit and nothing else ----
    blank = bytearray(H2_ORDERS[1])
    blank[:len(C2E_ORDER)] = C2E_ORDER.encode('latin-1')
    struct.pack_into('<h', blank, 0x20, -1)                             # Style Index: none
    struct.pack_into('<I', blank, H2_ORDER_FLAGS, 1 << H2_CAMO_BIT)
    struct.pack_into('<h', blank, 0x28, 0)                              # Force Combat Status: none
    struct.pack_into('<hh', blank, 0x4C, -1, -1)                        # Script Index, Follow Squad Index
    blank_idx = len(onames)
    m.grow_block(base, H2_ORDERS[0], H2_ORDERS[1], [bytes(blank)])
    rep.append({'tag': 'scnr Orders', 'field': 'new order #%d %s' % (blank_idx, C2E_ORDER), 'old': '%d orders' % blank_idx,
                'new': 'no areas, no style, no forced combat status, Flags = bit %d Active Camo' % H2_CAMO_BIT,
                'note': 'TEST camo: the order an order-less squad of a cloaked species would be given'})

    # ---- the two squads the level places at once ----
    hold_idx = _h2_hold_script(m, rep)
    sq = squads[C2E_RIGHT]
    have = m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all')
    if len(have) < 4:
        one = bytes(m.data[have[0]:have[0] + H2_LOCS[1]])
        m.grow_block(sq, H2_LOCS[0], H2_LOCS[1], [one] * (4 - len(have)))
    used, placed = [], {}
    for side, name, order in (('left', C2E_LEFT, -1), ('right', C2E_RIGHT, blank_idx)):
        sq = squads[name]
        sign = -1.0 if side == 'left' else 1.0
        o, grp = _i16(m, sq + SQ2_ORDER), _i16(m, sq + SQ2_GROUP)
        was = '%d / %d x %s, team %d, order %s' % (_i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2), cnames[_i16(m, sq + SQ2_CHAR)],
                                                   _i16(m, sq + SQ2_TEAM), onames[o] if o >= 0 else 'none')
        struct.pack_into('<h', m.data, sq + SQ2_TEAM, C2E_TEAM)
        struct.pack_into('<hh', m.data, sq + SQ2_COUNTS, 4, 4)
        struct.pack_into('<h', m.data, sq + SQ2_UPGRADE, C2E_NO_UPGRADE)
        struct.pack_into('<h', m.data, sq + SQ2_CHAR, cnames.index(C2E_INFECTION))
        struct.pack_into('<hh', m.data, sq + SQ2_WEAP, -1, -1)
        struct.pack_into('<hh', m.data, sq + SQ2_GRENADE, 0, order)
        locs = m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all')
        if len(locs) != 4:
            raise SystemExit('%s: %d starting locations' % (name, len(locs)))
        spots = []
        for a, s2 in C2E_PAIR:                                           # the two Brutes, on the floor beside the pedestal
            want = (start[0] + a * ahead[0] + sign * s2 * right[0], start[1] + a * ahead[1] + sign * s2 * right[1])
            q = min((p for p in floor if p not in used), key=lambda p: math.dist(p[:2], want))
            if math.dist(q[:2], want) > C2E_SNAP:
                raise SystemExit('no floor position within %g wu of %s' % (C2E_SNAP, want))
            used.append(q)
            spots.append((q, cnames.index(C2E_BRUTE), wnames.index(C2E_BRUTE_WEAPON), 0, ('', -1)))
        for a, s2 in C2E_SWARM_AT:                                       # two swarm locations on the open floor
            want = (start[0] + a * ahead[0] + sign * s2 * right[0], start[1] + a * ahead[1] + sign * s2 * right[1])
            q = min((p for p in floor if p not in used), key=lambda p: math.dist(p[:2], want))
            if math.dist(q[:2], want) > C2E_SNAP:
                raise SystemExit('no floor position within %g wu of %s' % (C2E_SNAP, want))
            used.append(q)
            spots.append((q, -1, -1, C2E_SWARM, (C2E_HOLD, hold_idx)))
        placed[side] = []
        for l, (pos, char, weapon, swarm, script) in zip(locs, spots):
            _h2_loc(m, l, pos, math.atan2(start[1] - pos[1], start[0] - pos[0]), char, weapon, swarm, script)
            placed[side].append('%s at %s' % ('%d Infection Forms (%s)' % (swarm, script[0]) if swarm else
                                              '%s + %s' % (C2E_BRUTE, C2E_BRUTE_WEAPON), _h2_where(start, facing, pos)))
        rep.append({'tag': 'scnr squad ' + name, 'field': 'the squad', 'old': was,
                    'new': '4 / 4 locations, squad character %s, team %d, no upgrade, order %s: %s' % (
                        C2E_INFECTION, C2E_TEAM, C2E_ORDER if order >= 0 else 'NONE', '; '.join(placed[side])),
                    'note': 'TEST camo: the %s group -- %s' % (side.upper(), 'no order, the control: plainly visible'
                                                               if order < 0 else 'the blank order with the camo bit')})
    if skulls:
        _camo_skulls(m, C2_GAME, skulls, F.reg, rep)
    if hyper:
        e, was = _h2_camo_look(m, F.reg)
        struct.pack_into('<ff', m.data, e + 0xEC, hyper[0], hyper[1])
        struct.pack_into('<3f', m.data, e + 0xF4, *hyper[2])
        rep.append({'tag': 'matg globals', 'field': 'Rasterizer Data: Hyper-Stealth Refraction, Distance Falloff, Tint Color',
                    'old': [was['Hyper-Stealth Refraction'], was['Hyper-Stealth Distance Falloff'], was['Hyper-Stealth Tint Color']],
                    'new': [hyper[0], hyper[1], list(hyper[2])],
                    'note': 'TEST camo: the second camo look, stronger than the first (%s / %s / %s)' % (
                        was['Refraction Amount'], was['Distance Falloff'], was['Tint Color'])})
    _h2_skip_wake(m, rep)
    # the level's berserk script hands the last unit of council_brute_ini (here: the RIGHT group) the
    # order council_floor_all and sets it berserk: both groups are to keep what they were given
    _h2_skip_wake(m, rep, C2E_BERSERK, 'aid: nobody is given an order or set berserk when the right group is down to one')
    aid = ['models flagged: ' + (', '.join(_camo_models(m, F.reg)) or 'none'),
           'player start (cutscene flag player0_start): (%.2f, %.2f, %.2f), facing %.0f degrees' % (start[0], start[1], start[2], math.degrees(facing)),
           'god shield: ' + (', '.join(T.god_shield(m)) or 'NO player model')]
    aid += ['cheat: ' + a for a in T.cheat_map(m)]
    for r in hp._apply_spawn_weapons(m, C2_GAME, {'groups': [[C2_CARBINE]]}, F.reg):
        aid.append('placed at the start: %s%s' % ('' if r.get('ok') else 'FAIL ',
                                                   r.get('new') or r.get('reason') or r.get('field')))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-30s %-34s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_camo2e(dst)
    log({'event': 'staged', 'kind': kind, 'game': C2_GAME, 'level': '07a Gravemind', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_camo2e(dst):
    m = open_quiet(dst, C2_GAME, readonly=True)
    reg = registry(C2_GAME)
    base = hp._scnr_base(m)
    out = {'models with Active Camo Always On': _camo_models(m, reg), 'camo looks (globals)': _h2_camo_look(m, reg)[1]}
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_WPAL[0]], [H2_WPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    orders = m.follow_all(base, [H2_ORDERS[0]], [H2_ORDERS[1]], 'all')
    out['orders'] = len(orders)
    out['orders with the Active Camo bit'] = [onames[i] for i, o in enumerate(orders) if m.u32(o + H2_ORDER_FLAGS) >> H2_CAMO_BIT & 1]
    o = orders[onames.index(C2E_ORDER)]
    out['order ' + C2E_ORDER] = 'index %d, style %d, flags 0x%X, force combat status %d, script %d, follow squad %d, areas %d / %d, triggers %d, endings %d' % (
        onames.index(C2E_ORDER), _i16(m, o + 0x20), m.u32(o + H2_ORDER_FLAGS), _i16(m, o + 0x28), _i16(m, o + 0x4C), _i16(m, o + 0x4E),
        m.i32(o + 0x54), m.i32(o + 0x5C), m.i32(o + 0x64), m.i32(o + 0x74))
    start, facing = _h2_start(m, base)
    gnames = _h2_names(m, base, (0x158, 0x24))
    for name, sq in zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')):
        if name not in (C2E_LEFT, C2E_RIGHT):
            continue
        oi, g = _i16(m, sq + SQ2_ORDER), _i16(m, sq + SQ2_GROUP)
        rows = []
        for l in m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all'):
            c, w, n = _i16(m, l + LOC2_CHAR), _i16(m, l + LOC2_WEAP), _i16(m, l + LOC2_SWARM)
            rows.append('%s%s%s at %s, reference frame %d, script %r #%d' % (
                cnames[c] if c >= 0 else '(squad character)', ' + ' + wnames[w] if w >= 0 else '', ' x%d' % n if n else '',
                _h2_where(start, facing, struct.unpack_from('<fff', m.data, l + LOC2_POS)), _i16(m, l + LOC2_RF),
                bytes(m.data[l + LOC2_SCRIPT:l + LOC2_SCRIPT + 32]).split(b'\0')[0].decode('latin-1'), _i16(m, l + LOC2_SCRIPT_IDX)))
        out[name] = {'counts': [_i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2)], 'squad character': cnames[_i16(m, sq + SQ2_CHAR)],
                     'team': _i16(m, sq + SQ2_TEAM), 'major upgrade': _i16(m, sq + SQ2_UPGRADE),
                     'group': gnames[g] if g >= 0 else 'none', 'initial order': onames[oi] if oi >= 0 else 'NONE', 'locations': rows}
    out['scripts %s wakes' % C2_SCRIPT] = _h2_wakes(m, C2_SCRIPT)
    for k, v in out.items():
        print('   read back %-40s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo: Reach, Lone Wolf, eleventh copy (table): the difficulty table's scales, and whether an
# enemy's weapon overheats (eight stations; the Plasma Rifles are played on two difficulties)
# --------------------------------------------------------------------------------------------
#: The user to the card session, 2026-12-28, after Volume of Fire was built: 'Let's do a test for
#: the difficulty table and also a test in every game to see if enemy weapons overheat at all.'
#: THE TABLE. The globals' Difficulty block scales the enemies' Rate of Fire and their Burst
#: Separation per difficulty. Reach ships 1 / 1 / 1 / 1 for the rate, so no boot so far could
#: show what that scale does to a written number or to a held trigger; the pause scale ships
#: 1 / 1 / 0.9 / 0.5 and was never looked at either. This copy writes
#:     Rate of Fire        0.5 / 0.5 / 0.5 / 2      (Easy, Normal, Heroic, Legendary)
#:     Burst Separation    1   / 1   / 1   / 0.25
#: and is played twice, on Legendary and on any lower difficulty. The four nearest stations are
#: the Plasma Rifles of the pulls copy (a plain automatic at a tag rate of 20: held it fires 15;
#: bolt damage 0.22; volleys of 1 s, 2.5 s between as written), each colour on its spot:
#:     red Officer 30     15 pulls on either difficulty whatever the table does: the yardstick
#:     white Ultra 0      held: the yardstick's count if the table leaves a held trigger alone
#:     blue Minor 6       Legendary: 12 pulls if the scale multiplies, 6 if not
#:     gold General 20    lower difficulty: 10 pulls if it multiplies, 15 (the ceiling) if not
#: The pause: 0.6 s between volleys on Legendary and 2.5 s below it if the scale acts, 2.5 s on
#: both if not.
#: THE HEAT. The next four stations fire ONE long burst (30 s written, 4 s between), with rounds
#: that do no harm (0.01), on the Legendary run:
#:     white Ultra, Focus Rifle held      0.025 heat a round x 30 - 0.35 lost a second: the beam
#:                                        should stop after 2.5 s, stay off 3.9 s (1.0 down to
#:                                        0.1 at 0.23 a second), fire 2.25 s, and so on
#:     red Officer, Focus Rifle at 15     half the rounds: 0.025 net heat a second, no overheat
#:                                        within the burst if heat goes by rounds fired
#:     blue Minor, Needle Rifle held      no heat at all: fires the whole burst (the control)
#:     gold General, Plasma Repeater 12   heats by its object function and carries the flag
#:                                        'never overheats' (kit tag): does a pulled one slow or stop?
TB_RATE_SCALE = (0.5, 0.5, 0.5, 2.0)        # Easy, Normal, Hard, Impossible
TB_PAUSE_SCALE = (1.0, 1.0, 1.0, 0.25)
TB_LONG = (30.0, 30.0, 4.0, 4.0)            # Burst Duration lower / upper, Burst Separation lower / upper
TB_HARMLESS = 0.01
#: squad, ((rank, weapon, pulls a second), ...) in the order its four spots are dealt
TB_PLAN = (
    ('sq_top_01', ((R_ELITE, R_PLASMA_RIFLE, 6.0), (R_GENERAL, R_PLASMA_RIFLE, 20.0),
                   (R_OFFICER, R_PLASMA_RIFLE, 30.0), (R_ULTRA, R_PLASMA_RIFLE, 0.0))),
    ('sq_right_01', ((R_ELITE, R_NEEDLE_RIFLE, 0.0), (R_GENERAL, R_REPEATER, 12.0),
                     (R_OFFICER, R_FOCUS, 15.0), (R_ULTRA, R_FOCUS, 0.0))),
)
TB_VOLLEY = {R_PLASMA_RIFLE: BM_VOLLEY, R_NEEDLE_RIFLE: TB_LONG, R_REPEATER: TB_LONG, R_FOCUS: TB_LONG}
TB_DAMAGE = ((R_PR_DAMAGE, PL_PR_DAMAGE), (R_FOCUS_BEAM, TB_HARMLESS), (R_NR_IMPACT, TB_HARMLESS),
             (R_REP_DAMAGE, TB_HARMLESS))


def _table_scales(m, game=None):
    """The four Rate of Fire and the four Burst Separation scales of the globals' Difficulty block,
    as (element offset, rate offsets, pause offsets); the offsets are weapon_rate's (checked there
    against the plugins) and are compared with the plugin's names here once more."""
    import weapon_rate as wr
    game = game or R_GAME
    L = wr.LAYOUT[game]['difficulty']
    mt = m.find_tags('matg', 'globals' + B + 'globals')
    el = m.follow_all(mt[0][1], [L[0]], [L[1]], 'all')[0]
    plug = registry(game).get('matg')
    for name, off in (('Easy Rate of Fire', wr.DIFF_RATE), ('Impossible Rate of Fire', wr.DIFF_RATE + 12),
                      ('Easy Burst Separation', wr.DIFF_PAUSE), ('Impossible Burst Separation', wr.DIFF_PAUSE + 12)):
        f = plug.find(name, 'Difficulty', 0)
        if f is None or f['offset'] != off:
            raise SystemExit('matg Difficulty: %s is not at +0x%X' % (name, off))
    return el, wr.DIFF_RATE, wr.DIFF_PAUSE, wr.DIFFICULTIES


def stage_table(check=False):
    """Two squads of the station rig under an edited difficulty table: four Plasma Rifles that count
    pulls (the pulls copy's), and four long bursts that show whether a weapon overheats."""
    import math
    ew, RT = _reach_modules()
    src, dst, _live = paths('table', R_GAME, A_LEVEL)
    if check:
        return dst, check_table(dst)
    print('## %s %s <- %s' % (R_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, R_GAME)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    rep = F.rows
    what = 'TEST table: Plasma Rifle, a plain automatic at a tag rate of %g, no recovery, no heat (the pulls copy\'s)' % PL_RATE
    for f, v in PL_FLAT:
        F.put('weap', R_PLASMA_RIFLE, f, 'Barrels', value=v, note=what)
    for dmg, v in TB_DAMAGE:
        for f in W_DAMAGE_FIELDS:
            F.put('jpt!', dmg, f, value=v, note='aid: a weak round to count volleys by (Plasma Rifle), or one that does no harm')
    el, r_off, p_off, names = _table_scales(m)
    for label, off, vals in (('Rate of Fire', r_off, TB_RATE_SCALE), ('Burst Separation', p_off, TB_PAUSE_SCALE)):
        for i, v in enumerate(vals):
            was = _f32(m, el + off + 4 * i)
            struct.pack_into('<f', m.data, el + off + 4 * i, v)
            rep.append({'tag': 'matg globals', 'field': 'Difficulty, %s %s' % (names[i], label), 'old': round(was, 4),
                        'new': v, 'note': 'TEST table: the scale under test'})

    # ---- the ranks: one private row a weapon, immortal, no promotion ----
    weapons = tuple(dict.fromkeys(w for _s, st in TB_PLAN for _c, w, _n in st))
    ranks = [c for c, _w, _n in TB_PLAN[0][1]]
    for c in ranks:
        rows = {w: n for _s, st in TB_PLAN for c2, w, n in st if c2 == c}
        _own_firing_rows(m, ew, c, tuple(rows), rows, rep, burst=TB_VOLLEY, keep=(c == R_ELITE))
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', c, f, 'Vitality Properties', value=1e6, note='aid: a station cannot die')
    for c in (R_ELITE, R_OFFICER):
        struct.pack_into('<I', m.data, tag(m, 'char', c) + ew.CHAR_MAJOR + 0xC, 0xFFFFFFFF)
    fr = F.reg.get('char').find('Maximum Firing Range', 'Weapons Properties', 0)
    want = {w.lower() for w in weapons}
    for cpath, cb in m.find_tags('char', '*'):
        for e in m.follow_all(cb, fr['block_offsets'], fr['block_sizes'], 'all'):
            w = (hp._tag_name_by_id(m, m.u32(e + 0x10)) or '').lower()
            if w in want:
                was = _f32(m, e + fr['offset'])
                struct.pack_into('<f', m.data, e + fr['offset'], W_RANGE)
                rep.append({'tag': 'char ' + _leaf(cpath), 'field': 'Maximum Firing Range, ' + _leaf(w),
                            'old': round(was, 2), 'new': W_RANGE, 'note': 'aid: a station fires only at close range'})
    script_idx = _burst_scripts(m, rep, unwoken=PL_UNWOKEN)

    # ---- eight stations on open ground inside the boundary, everything else emptied ----
    base = hp._scnr_base(m)
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ps = m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    pstart, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    squads, emptied, script_sid = {}, [], None
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        squads[name] = sq
        for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
            if m.resolve_stringid(m.u32(sp + 0x5C)) == A_SCRIPT:
                script_sid = m.u32(sp + 0x5C)
        if any(w in name for w in A_EMPTY):
            for off in (0x30, ew.SP, ew.CELL_BLOCKS[0], ew.CELL_BLOCKS[1]):
                struct.pack_into('<i', m.data, sq + off, 0)
            emptied.append(name)
    if script_sid is None:
        raise SystemExit('no spawn point names %s' % A_SCRIPT)
    x0, x1, y0, y1 = W_INSIDE
    cand = set()
    for z in m.follow_all(base, [W_ZONES[0]], [W_ZONES[1]], 'all'):
        if bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1') != W_ZONE:
            continue
        for f in m.follow_all(z, [W_FPOS[0]], [W_FPOS[1]], 'all'):
            q = struct.unpack_from('<fff', m.data, f)
            flags = struct.unpack_from('<H', m.data, f + W_FPOS[2])[0]
            if flags & W_FP_OPEN_GROUND == W_FP_OPEN_GROUND and x0 <= q[0] <= x1 and y0 <= q[1] <= y1 \
                    and math.dist(q[:2], pstart[:2]) >= W_START_CLEAR:
                cand.add(q)
    need = sum(len(st) for _s, st in TB_PLAN)
    spots = []
    for q in sorted(cand, key=lambda q: math.dist(q[:2], pstart[:2])):     # the pulls copy's eight spots
        if all(math.dist(q[:2], s2[:2]) >= B_APART for s2 in spots):
            spots.append(q)
        if len(spots) == need:
            break
    if len(spots) < need:
        raise SystemExit('only %d spots %g wu apart' % (len(spots), B_APART))

    def bearing(q):
        return (math.atan2(q[1] - pstart[1], q[0] - pstart[0]) - face + math.pi) % (2 * math.pi)
    stations, k = [], 0
    for sname, st in TB_PLAN:
        mine = sorted(spots[k:k + len(st)], key=bearing)
        k += len(st)
        by_name = {m.resolve_stringid(m.u32(sp + 0xC)): sp for sp in m.follow_all(squads[sname], [ew.SP], [ew.SP_ES], 'all')}
        for j, ((c, weapon, rof), (x, y, z)) in enumerate(zip(st, mine)):
            sp = by_name['esc0_%02d' % (j + 1)]
            struct.pack_into('<fff', m.data, sp + 0x14, x, y, z)
            struct.pack_into('<fff', m.data, sp + 0x24, math.atan2(pstart[1] - y, pstart[0] - x), 0.0, 0.0)
            struct.pack_into('<hhhh', m.data, sp + ew.SP_CHAR, cnames.index(c), wnames.index(weapon.lower()), -1, -1)
            struct.pack_into('<h', m.data, sp + 0x3E, 0)
            struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
            struct.pack_into('<I', m.data, sp + 0x5C, script_sid)
            struct.pack_into('<h', m.data, sp + 0x60, script_idx)
            stations.append('%s/esc0_%02d: %s + %s, %g pulls a second, bursts %g s, at (%.0f, %.0f, %.0f), %.0f wu from the start'
                            % (sname, j + 1, _leaf(c), _leaf(weapon), rof, TB_VOLLEY[weapon][0], x, y, z,
                               math.dist((x, y), pstart[:2])))

    # ---- the player: the shipped shield over a body that does not run out, as on the wolf copy ----
    aid = ['emptied (placed whole by the scripts): %d squads' % len(emptied)]
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            sec = m.follow_all(tb, [HLMT_ROOT_SECTIONS[0]], [HLMT_ROOT_SECTIONS[1]], 'all')[0]
            body, share = _f32(m, e + RT.GOD[0][0]), _f32(m, sec + HLMT_SECTION_SHARE)
            struct.pack_into('<f', m.data, e + RT.GOD[0][0], body * W_BODY_FACTOR)
            struct.pack_into('<f', m.data, sec + HLMT_SECTION_SHARE, share * W_BODY_FACTOR)
            aid.append('player %s: body %.0f -> %.0f and its section share %.4f -> %.1f; shield %.0f, stun %.0f s, '
                       'recharge %.0f s as shipped' % (leaf, body, body * W_BODY_FACTOR, share, share * W_BODY_FACTOR,
                                                        _f32(m, e + RT.GOD[1][0]), _f32(m, e + RT.GOD[2][0]),
                                                        _f32(m, e + RT.GOD[3][0])))
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-34s %-46s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for st in stations:
        print('   station ' + st)
    for a in aid:
        print('   aid: ' + a)
    chk = check_table(dst)
    log({'event': 'staged', 'kind': 'table', 'game': R_GAME, 'level': 'm70_bonus Lone Wolf', 'map': dst, 'baseline': src,
         'writes': rep, 'stations': stations, 'emptied': emptied, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_table(dst):
    import math
    import hud_titles as ht
    import weapon_rate as wr
    ew, RT = _reach_modules()
    m = open_quiet(dst, R_GAME, readonly=True)
    ew.bind(R_GAME, m, hp)
    F = Fields(m, R_GAME)
    weapons = list(dict.fromkeys(w for _s, st in TB_PLAN for _c, w, _n in st))
    out = {_leaf(w): {f: round(F.get('weap', w, f, 'Barrels')[0], 4) for f in PL_READ} for w in weapons}
    for dmg, _v in TB_DAMAGE:
        out['damage effect ' + _leaf(dmg)] = {f: round(F.get('jpt!', dmg, f)[0], 4) for f in W_DAMAGE_FIELDS}
    out['difficulty table (rate, pause)'] = {d: [round(x, 4) for x in wr.difficulty_scales(m, R_GAME, d)] for d in wr.DIFFICULTIES}
    out['heat by the tags'] = {_leaf(w): (None if wr.heat_of(m, R_GAME, w) is None else
                                           {k: round(v, 4) for k, v in wr.heat_of(m, R_GAME, w).items()}) for w in weapons}
    base = hp._scnr_base(m)
    t = ht.Tree(m, R_GAME, hp._block_base, base)
    so, se, ro, _k = ht.SCRIPTS[R_GAME]
    for e in m.follow_all(base, [so], [se], 'all'):
        nm = m.resolve_stringid(m.u32(e))
        if nm in (A_SCRIPT, 'sc_spawn_start'):
            _fn, st = _statements(t, m.u32(e + ro))
            out['script ' + nm] = [' '.join(str(x) for x in _verb(t, g) if x is not None) for g in st]
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ps = m.follow_all(base, [RT.PSTART], [RT.PSTART_ES], 'all')[0]
    pstart, face = struct.unpack_from('<fff', m.data, ps), _f32(m, ps + 0xC)
    pts, placed = [], 0
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        placed += bool(m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')) and any(w in name for w in A_EMPTY)
        if name not in [s for s, _st in TB_PLAN]:
            continue
        for sp in m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all'):
            nm = m.resolve_stringid(m.u32(sp + 0xC))
            if nm.startswith('esc0'):
                pos = struct.unpack_from('<fff', m.data, sp + 0x14)
                pts.append(pos)
                rel = math.degrees((math.atan2(pos[1] - pstart[1], pos[0] - pstart[0]) - face + math.pi) % (2 * math.pi) - math.pi)
                out['%s/%s' % (name, nm)] = '%s + %s, script %s (#%d), %.0f m from the start, %.0f degrees to the %s' % (
                    cnames[_i16(m, sp + ew.SP_CHAR)], wnames[_i16(m, sp + ew.SP_WEAP)],
                    m.resolve_stringid(m.u32(sp + 0x5C)), _i16(m, sp + 0x60), math.dist(pos[:2], pstart[:2]) * 3.048,
                    abs(rel), 'left' if rel > 0 else 'right')
    out['whole-placed squads that still hold spawn points'] = placed
    out['closest two stations (wu)'] = round(min(math.dist(a[:2], b[:2]) for i, a in enumerate(pts) for b in pts[:i]), 1)
    x0, x1, y0, y1 = W_INSIDE
    out['stations outside x %g..%g, y %g..%g' % W_INSIDE] = sum(1 for q in pts if not (x0 <= q[0] <= x1 and y0 <= q[1] <= y1))
    for c, _w, _n in TB_PLAN[0][1]:
        rows = {}
        for e in m.follow_all(tag(m, 'char', c), [ew.GEN_FPP], [0x1C], 'all'):
            w = _leaf(hp._tag_name_by_id(m, m.u32(e + 0xC)))
            if w in [_leaf(x) for x in weapons]:
                els = m.follow_all(e, [0x10], [0x40], 'all')
                rows[w] = 'pulls %s, burst %s s, pause %s s' % (sorted({round(_f32(m, x), 3) for x in els}),
                                                                 sorted({round(_f32(m, x + 0x20), 2) for x in els}),
                                                                 sorted({round(_f32(m, x + 0x28), 2) for x in els}))
        out[_leaf(c)] = rows
    for leaf in RT.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p(RC, leaf)):
            e = m.follow_all(tb, [RT.HLMT_DAMAGE], [RT.HLMT_DAMAGE_ES], 'all')[0]
            out['player ' + leaf] = {'body': _f32(m, e + RT.GOD[0][0]), 'shield': _f32(m, e + RT.GOD[1][0]),
                                     'shield stun': _f32(m, e + RT.GOD[2][0]), 'shield recharge': _f32(m, e + RT.GOD[3][0])}
    for k2, v in out.items():
        print('   read back %-46s %s' % (k2, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo 2, Gravemind, eighth copy (heat2): does an enemy's weapon overheat in Halo 2, and does the
# difficulty table's Rate of Fire scale multiply a written number there (three Brutes that stand)
# --------------------------------------------------------------------------------------------
#: The user to the card session, 2026-12-28: '... a test for the difficulty table and also a test in
#: every game to see if enemy weapons overheat at all.' Reach answered both for itself (boot
#: `table`): weapons overheat by the tags' numbers, and its table's rate scale is not read. Halo 2
#: ships a rate scale other than 1 (0.9 / 1 / 1.25 / 1.5) and a pause scale of 1 / 1 / 0.7 / 0.5.
#: The rig is test B's: the two squads the council chamber places at once, here three Brutes on
#: floor positions 9 wu and more apart, no order (they stood and shot in every copy of test B),
#: the level's order and berserk scripts skipped, the god shield. Each weapon's firing row is
#: ai\generic's own (the Brute characters hold none), written in place on both of its elements:
#:     Plasma Rifle        9 pulls, bursts of 30 s. Heat 0.15 a round, 0.853 lost a second: at 9
#:                         pulls it overheats after 2.0 s, at 13.5 (9 x 1.5, if the table multiplies)
#:                         after 0.85 s; then 2.6 s until it fires again (1.0 down to 0.1 at 0.35)
#:     Brute Plasma Rifle  0, the held trigger as shipped, bursts of 30 s. Same heat; held it fires 8
#:                         rising to 11 by its tag, 7.5 to 10 for real: about 1.5 to 2.5 s
#:     Carbine             1 pull, bursts of 12 s. No heat: the control for a long burst, and the
#:                         table's meter: 12 pulls a burst if the scale does nothing, 18 if it
#:                         multiplies (1.5 on Legendary, below the weapon's own 2.07 a second)
#: Each fires only within 3.5 wu (ai\generic's Maximum Firing Range for the weapon), so one is in
#: play at a time -- if Halo 2 reads that range as Reach does; if not, all three fire from the start.
HT2_RANGE = 3.5
HT2_APART = 9.0
HT2_LONG, HT2_COUNTED = (30.0, 30.0, 4.0, 4.0), (12.0, 12.0, 3.0, 3.0)
HT2_PLASMA = _p('objects', 'weapons', 'rifle', 'plasma_rifle', 'plasma_rifle')
HT2_BRUTE_PLASMA = _p('objects', 'weapons', 'rifle', 'brute_plasma_rifle', 'brute_plasma_rifle')
#: weapon, Rate Of Fire, burst timing; the squad (C2E_LEFT / C2E_RIGHT) and where: wu ahead, wu to the right
HT2_STATIONS = (
    (HT2_PLASMA, 9.0, HT2_LONG, C2E_LEFT, (-1.0, -4.0)),
    (HT2_BRUTE_PLASMA, 0.0, HT2_LONG, C2E_RIGHT, (1.9, 4.6)),
    (C2_CARBINE, 1.0, HT2_COUNTED, C2E_LEFT, (9.7, -1.4)),
)
H2_GENERIC = _p('ai', 'generic')


def _h2_rows(m):
    """ai\\generic's firing rows by weapon path (lower case): the offsets of their pattern elements;
    and for each pattern element the weapons of EVERY character's rows that hold it (shared blocks)."""
    import weapon_rate as wr

    def name_of(ident):
        return hp._tag_name_by_id(m, ident)
    mine, users = {}, {}
    for path, tb in m.find_tags('char', '*'):
        for row in wr.firing_rows(m, C2_GAME, tb, name_of):
            w = (row['weapon'] or '').lower()
            for o in row['rates']:
                users.setdefault(o, set()).add(w)
            if path.lower() == H2_GENERIC and w:
                mine[w] = row['rates']
    return mine, users


def stage_heat2(check=False):
    import math
    import weapon_rate as wr
    src, dst, _live = paths('heat2', C2_GAME, C2_LEVEL)
    if check:
        return dst, check_heat2(dst)
    print('## %s %s <- %s' % (C2_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    import h2_armed_test as T
    m = open_quiet(work, C2_GAME)
    F = Fields(m, C2_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    wpaths = [(hp._tag_name_by_id(m, m.u32(e + 4)) or '').lower() for e in m.follow_all(base, [H2_WPAL[0]], [H2_WPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    squads = dict(zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')))
    start, facing = _h2_start(m, base)
    ahead, right = (math.cos(facing), math.sin(facing)), (math.sin(facing), -math.cos(facing))
    floor = [p for z in m.follow_all(base, [H2_ZONES[0]], [H2_ZONES[1]], 'all')[:1]
             for p in (struct.unpack_from('<fff', m.data, e) for e in m.follow_all(z, [H2_FPOS[0]], [H2_FPOS[1]], 'all'))
             if abs(p[2] - start[2]) < 1.0]

    # ---- the firing rows: ai\generic's own, both elements, in place ----
    L = wr.LAYOUT[C2_GAME]
    mine, users = _h2_rows(m)
    for weapon, rof, burst, _sq, _at in HT2_STATIONS:
        offs = mine.get(weapon.lower())
        if not offs:
            raise SystemExit('ai\\generic has no firing row for %s' % weapon)
        shared = sorted({_leaf(w) for o in offs for w in users[o]} - {_leaf(weapon)})
        if set(shared) & {_leaf(w) for w, _r, _b, _s, _a in HT2_STATIONS}:
            raise SystemExit('%s shares its patterns with %s: not handled' % (_leaf(weapon), shared))
        was = [(round(_f32(m, o), 3), [round(_f32(m, o + x), 2) for x in L['burst']]) for o in offs]
        for o in offs:
            struct.pack_into('<f', m.data, o, rof)
            for x, v in zip(L['burst'], burst):
                struct.pack_into('<f', m.data, o + x, v)
        rep.append({'tag': 'char generic', 'field': 'firing row for %s: Rate Of Fire; Burst Duration, Burst Separation' % _leaf(weapon),
                    'old': was, 'new': [rof, list(burst)],
                    'note': 'TEST heat2: %d elements, in place%s' % (len(offs), '; the row of %s holds the same block and changes with it (nobody carries it here)'
                                                                     % ', '.join(shared) if shared else '')})
    fr = F.reg.get('char').find('Maximum Firing Range', 'Weapons Properties', 0)
    fmin = F.reg.get('char').find('Minimum Firing Range', 'Weapons Properties', 0)
    want = {w.lower() for w, _r, _b, _s, _a in HT2_STATIONS}
    gb = tag(m, 'char', H2_GENERIC)
    seen = set()
    for e in m.follow_all(gb, fr['block_offsets'], fr['block_sizes'], 'all'):
        w = (hp._tag_name_by_id(m, m.u32(e + 0x8)) or '').lower()
        if w in want:
            was = (_f32(m, e + fr['offset']), _f32(m, e + fmin['offset']))
            struct.pack_into('<f', m.data, e + fr['offset'], HT2_RANGE)
            struct.pack_into('<f', m.data, e + fmin['offset'], 0.0)
            seen.add(w)
            rep.append({'tag': 'char generic', 'field': 'Maximum / Minimum Firing Range, ' + _leaf(w), 'old': [round(x, 2) for x in was],
                        'new': [HT2_RANGE, 0.0], 'note': 'aid: a station fires only at close range'})
    if seen != want:
        raise SystemExit('no Weapons Properties element for %s' % sorted(want - seen))
    for c in ('brute',):
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', _p('objects', 'characters', 'brute', 'ai', c), f, 'Vitality Properties', value=1e6, note='aid: a station cannot die')

    # ---- the two squads the level places at once: three Brutes, no order ----
    used, placed = [], []
    for name in (C2E_LEFT, C2E_RIGHT):
        sq = squads[name]
        mine_st = [s for s in HT2_STATIONS if s[3] == name]
        locs = m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all')
        if len(locs) < len(mine_st):
            raise SystemExit('%s: %d starting locations' % (name, len(locs)))
        o = _i16(m, sq + SQ2_ORDER)
        was = '%d / %d x %s, team %d, order %s, %d locations' % (_i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2),
                                                                  cnames[_i16(m, sq + SQ2_CHAR)], _i16(m, sq + SQ2_TEAM),
                                                                  onames[o] if o >= 0 else 'none', len(locs))
        struct.pack_into('<h', m.data, sq + SQ2_TEAM, C2E_TEAM)
        struct.pack_into('<hh', m.data, sq + SQ2_COUNTS, len(mine_st), len(mine_st))
        struct.pack_into('<h', m.data, sq + SQ2_UPGRADE, C2E_NO_UPGRADE)
        struct.pack_into('<h', m.data, sq + SQ2_CHAR, cnames.index(C2E_BRUTE))
        struct.pack_into('<hh', m.data, sq + SQ2_WEAP, -1, -1)
        struct.pack_into('<hh', m.data, sq + SQ2_GRENADE, 0, -1)
        struct.pack_into('<i', m.data, sq + H2_LOCS[0], len(mine_st))          # the block keeps its first locations only
        here = []
        for l, (weapon, rof, burst, _sq, (a, r2)) in zip(locs, mine_st):
            aim = (start[0] + a * ahead[0] + r2 * right[0], start[1] + a * ahead[1] + r2 * right[1])
            q = min((p for p in floor if p not in used), key=lambda p: math.dist(p[:2], aim))
            if math.dist(q[:2], aim) > C2E_SNAP:
                raise SystemExit('no floor position within %g wu of %s' % (C2E_SNAP, aim))
            if any(math.dist(q[:2], u[:2]) < HT2_APART for u in used):
                raise SystemExit('stations closer than %g wu' % HT2_APART)
            used.append(q)
            _h2_loc(m, l, q, math.atan2(start[1] - q[1], start[0] - q[0]), cnames.index(C2E_BRUTE), wpaths.index(weapon.lower()))
            here.append('%s + %s (Rate Of Fire %g, bursts %g s) at %s, %.1f wu from the start' % (
                C2E_BRUTE, _leaf(weapon), rof, burst[0], _h2_where(start, facing, q), math.dist(q[:2], start[:2])))
        placed += here
        rep.append({'tag': 'scnr squad ' + name, 'field': 'the squad', 'old': was,
                    'new': '%d / %d locations, squad character %s, team %d, no upgrade, no order: %s' % (
                        len(mine_st), len(mine_st), C2E_BRUTE, C2E_TEAM, '; '.join(here)),
                    'note': 'TEST heat2: Brutes that stand and shoot, one weapon each'})
    _h2_skip_wake(m, rep)
    _h2_skip_wake(m, rep, C2E_BERSERK, 'aid: nobody is given an order or set berserk when a group is down to one')
    aid = ['player start (cutscene flag player0_start): (%.2f, %.2f, %.2f), facing %.0f degrees' % (start[0], start[1], start[2], math.degrees(facing)),
           'god shield: ' + (', '.join(T.god_shield(m)) or 'NO player model'),
           'closest two stations: %.1f wu; nearest to the start: %.1f wu' % (
               min(math.dist(a[:2], b[:2]) for i, a in enumerate(used) for b in used[:i]), min(math.dist(u[:2], start[:2]) for u in used))]
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-30s %-34s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_heat2(dst)
    log({'event': 'staged', 'kind': 'heat2', 'game': C2_GAME, 'level': '07a Gravemind', 'map': dst,
         'baseline': src, 'writes': rep, 'stations': placed, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_heat2(dst):
    import math
    import weapon_rate as wr
    import h2_armed_test as T
    m = open_quiet(dst, C2_GAME, readonly=True)
    reg = registry(C2_GAME)
    base = hp._scnr_base(m)
    L = wr.LAYOUT[C2_GAME]
    out = {'difficulty table (rate, pause)': {d: [round(x, 3) for x in wr.difficulty_scales(m, C2_GAME, d)] for d in wr.DIFFICULTIES}}
    mine, _users = _h2_rows(m)
    fr = reg.get('char').find('Maximum Firing Range', 'Weapons Properties', 0)
    ranges = {(hp._tag_name_by_id(m, m.u32(e + 0x8)) or '').lower(): round(_f32(m, e + fr['offset']), 2)
              for e in m.follow_all(tag(m, 'char', H2_GENERIC), fr['block_offsets'], fr['block_sizes'], 'all')}
    for weapon, _rof, _burst, _sq, _at in HT2_STATIONS:
        h = wr.heat_of(m, C2_GAME, weapon)
        out[_leaf(weapon)] = {'rows (Rate Of Fire; burst lower / upper, pause lower / upper)':
                              [[round(_f32(m, o), 3)] + [round(_f32(m, o + x), 2) for x in L['burst']] for o in mine[weapon.lower()]],
                              'fires within (wu)': ranges.get(weapon.lower()),
                              'held, real rounds a second': wr.own_rate(m, C2_GAME, weapon)[0],
                              'heat': None if h is None else {k: round(v, 3) for k, v in h.items()}}
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_CPAL[0]], [H2_CPAL[1]], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in m.follow_all(base, [H2_WPAL[0]], [H2_WPAL[1]], 'all')]
    onames = _h2_names(m, base, H2_ORDERS)
    start, facing = _h2_start(m, base)
    pts = []
    for name, sq in zip(_h2_names(m, base, H2_SQUADS), m.follow_all(base, [H2_SQUADS[0]], [H2_SQUADS[1]], 'all')):
        if name not in (C2E_LEFT, C2E_RIGHT):
            continue
        oi = _i16(m, sq + SQ2_ORDER)
        rows = []
        for l in m.follow_all(sq, [H2_LOCS[0]], [H2_LOCS[1]], 'all'):
            c, w = _i16(m, l + LOC2_CHAR), _i16(m, l + LOC2_WEAP)
            pos = struct.unpack_from('<fff', m.data, l + LOC2_POS)
            pts.append(pos)
            rows.append('%s + %s at %s (%.0f m), script %r' % (cnames[c], wnames[w], _h2_where(start, facing, pos),
                                                                math.dist(pos[:2], start[:2]) * 3.048,
                                                                bytes(m.data[l + LOC2_SCRIPT:l + LOC2_SCRIPT + 32]).split(b'\0')[0].decode('latin-1')))
        out[name] = {'counts': [_i16(m, sq + SQ2_COUNTS), _i16(m, sq + SQ2_COUNTS + 2)], 'squad character': cnames[_i16(m, sq + SQ2_CHAR)],
                     'team': _i16(m, sq + SQ2_TEAM), 'initial order': onames[oi] if oi >= 0 else 'NONE', 'locations': rows}
    out['closest two stations (wu)'] = round(min(math.dist(a[:2], b[:2]) for i, a in enumerate(pts) for b in pts[:i]), 1)
    out['scripts %s wakes' % C2_SCRIPT] = _h2_wakes(m, C2_SCRIPT)
    vf = reg.get('char').find('Legendary Body Vitality', 'Vitality Properties', 0)
    bb = tag(m, 'char', _p('objects', 'characters', 'brute', 'ai', 'brute'))
    out['brute body vitality'] = [_f32(m, e + vf['offset']) for e in m.follow_all(bb, vf['block_offsets'], vf['block_sizes'], 'all')]
    for path in T.PLAYER_MODELS:
        for _n, t in m.find_tags('hlmt', path):
            e = m.follow_all(t, [T.HLMT_DAMAGE], [T.HLMT_DAMAGE_ES], 'all')[0]
            out['player ' + _leaf(path)] = [_f32(m, e + off) for off, _v in T.GOD]
    for k, v in out.items():
        print('   read back %-40s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo 3, Sierra 117, heat3: does an enemy's weapon overheat in Halo 3 (the first enemy group,
# one Brute and two Grunts held in place)
# --------------------------------------------------------------------------------------------
#: The heat question of 2026-12-28 in the third game. Reach and Halo 2 overheat by the tags'
#: numbers (boots `table`, `heat2`). Halo 3 ships a difficulty rate scale of 1 on every difficulty,
#: so only the heat is asked. Sierra 117 is the proven Halo 3 test level (five Armed boots): its
#: first enemy squad, sq_jw_u_cov_01, is a Brute Captain and four Grunts 50 to 57 wu from the start.
#: Here: the Brute with a Plasma Rifle and two Grunts, one with its Plasma Pistol and one with a
#: Needler, all three on the level's command script cs_crouch_walk, which no starting location and
#: no script call uses, cut down by two relinks to
#:     (cs_enable_targeting true) (cs_enable_looking true) (sleep_forever)
#: the stand-and-shoot script of the Reach rig. The second Grunt squad of the place and the four
#: Phantoms of the section are emptied; the allies of the start and of the jungle walk keep their
#: places but carry no weapon; the stations cannot die; the god shield. The rows are ai\generic's
#: own (the Grunt and Brute characters hold none), two elements each, written in place:
#:     Plasma Rifle   9 pulls, bursts of 30 s   0.15 a round, 0.853 lost: off after 1.5 to 1.8 s at 9
#:                                              pulls (2.3 to 2.5 s at 8, as Halo 2's came out), back after 2.6 s
#:     Plasma Pistol  9 pulls, bursts of 30 s   0.14 a round, 0.6 lost: off after 1.2 to 1.3 s, back after 2.0 s
#:     Needler        5 pulls, bursts of 30 s   no heat: the control
HT3_GAME, HT3_LEVEL = 'Halo 3', '010_jungle'
HT3_SQUAD, HT3_SCRIPT = 'sq_jw_u_cov_01', 'cs_crouch_walk'
HT3_EMPTY = ('sq_jw_u_grunts_01', 'sq_jw_phantom_01', 'sq_jw_phantom_02', 'sq_jw_phantom_04', 'sq_jw_phantom_05')
HT3_ALLIES = ('sq_johnson_marines', 'sq_training', 'sq_marines', 'sq_arbiter', 'sq_jw_johnson_marines', 'sq_jw_marines', 'sq_jw_arbiter')
H3W_ = _p('objects', 'weapons')
HT3_PLASMA_RIFLE = _p(H3W_, 'rifle', 'plasma_rifle', 'plasma_rifle')
HT3_PLASMA_PISTOL = _p(H3W_, 'pistol', 'plasma_pistol', 'plasma_pistol')
HT3_NEEDLER = _p(H3W_, 'pistol', 'needler', 'needler')
HT3_ROWS = ((HT3_PLASMA_RIFLE, 9.0), (HT3_PLASMA_PISTOL, 9.0), (HT3_NEEDLER, 5.0))
HT3_LONG = (30.0, 30.0, 4.0, 4.0)
#: fire team of HT3_SQUAD, how many of it, the weapon of each location kept (None = the fire team's)
HT3_TEAMS = ((0, 1, (HT3_PLASMA_RIFLE, HT3_PLASMA_RIFLE)), (1, 2, (None, HT3_NEEDLER)))
H3_FT_COUNT, H3_LOC_SCRIPT, H3_LOC_SCRIPT_IDX, H3_LOC_SECONDARY = 0x4, 0x4C, 0x6C, 0x2C
H3_GOD_MODEL = _p('objects', 'characters', 'masterchief', 'masterchief')
HT3_IMMORTAL = (_p('objects', 'characters', 'grunt', 'ai', 'grunt'), _p('objects', 'characters', 'brute', 'ai', 'brute_captain_major'))


def _h3_script_names(m, base):
    import hud_titles as ht
    so, se, _ro, _k = ht.SCRIPTS[HT3_GAME]
    return [bytes(m.data[e:e + 32]).split(b'\0')[0].decode('latin-1') for e in m.follow_all(base, [so], [se], 'all')]


def _h3_statements(m, name):
    """(tree, script index, function-name record, [(statement, verb)]) of the named script."""
    import hud_titles as ht
    base = hp._scnr_base(m)
    t = ht.Tree(m, HT3_GAME, hp._block_base, base)
    if not t.ok():
        raise SystemExit('no compiled scripts')
    so, se, ro, _k = ht.SCRIPTS[HT3_GAME]
    idx = _h3_script_names(m, base).index(name)
    fn, st = _statements(t, m.u32(m.follow_all(base, [so], [se], 'all')[idx] + ro))
    return t, idx, fn, [(g, _verb(t, g)[0]) for g in st]


def _h3_hold_script(m, report):
    """Cut HT3_SCRIPT down to (cs_enable_targeting) (cs_enable_looking) (sleep_forever): its first
    statement, cs_enable_moving, is left out and the third leads on to a bare (sleep_forever) call that
    exists in the map. Returns the script's index."""
    import reach_scripts as rs
    t, idx, fn, st = _h3_statements(m, HT3_SCRIPT)
    verbs = [v for _g, v in st]
    if verbs[:3] != ['cs_enable_moving', 'cs_enable_targeting', 'cs_enable_looking']:
        raise SystemExit('%s does not open as expected: %s' % (HT3_SCRIPT, verbs))
    parent, _pred = rs._index(t)
    bare = [g for g, args in rs._calls(t, 'sleep_forever', parent) if not args]
    if not bare:
        raise SystemExit('no bare (sleep_forever) call to reuse')
    chain = [st[1][0], st[2][0], bare[0]]
    prev = fn
    for g in chain:
        t.set_next(prev, (t.at(g)['salt'] << 16) | g)
        prev = g
    report.append({'tag': 'scnr script ' + HT3_SCRIPT, 'field': 'statements', 'old': ' '.join('(%s ...)' % v for v in verbs),
                   'new': '(cs_enable_targeting ...) (cs_enable_looking ...) (sleep_forever)',
                   'note': 'aid: a stand-and-shoot command script, moving never enabled; no starting location and no script call used it'})
    return idx


def stage_heat3(check=False):
    import math
    import weapon_rate as wr
    import h3_enemy_weapons as ew
    import h3_armed_test as A3
    src, dst, _live = paths('heat3', HT3_GAME, HT3_LEVEL)
    if check:
        return dst, check_heat3(dst)
    print('## %s %s <- %s' % (HT3_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, HT3_GAME)
    ew.bind(HT3_GAME, m, hp)
    F = Fields(m, HT3_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    cnames = [hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '' for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wpaths = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower() for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    p0 = struct.unpack_from('<fff', m.data, m.follow_all(base, [A3.PSTART], [A3.PSTART_ES], 'all')[0])

    # ---- the firing rows: ai\generic's own, both elements, in place ----
    L = wr.LAYOUT[HT3_GAME]

    def name_of(ident):
        return hp._tag_name_by_id(m, ident)
    users, mine = {}, {}
    for path, tb in m.find_tags('char', '*'):
        for row in wr.firing_rows(m, HT3_GAME, tb, name_of):
            w = (row['weapon'] or '').lower()
            for o in row['rates']:
                users.setdefault(o, set()).add(w)
            if path.lower() == H2_GENERIC and w:
                mine[w] = row['rates']
            elif w in [x.lower() for x, _r in HT3_ROWS] and _leaf(path) in ('grunt', 'brute_captain_major_no_grenade'):
                raise SystemExit('%s owns a firing row for %s: not handled' % (path, w))
    for weapon, rof in HT3_ROWS:
        offs = mine.get(weapon.lower())
        if not offs:
            raise SystemExit('ai\\generic has no firing row for %s' % weapon)
        shared = sorted({_leaf(w) for o in offs for w in users[o]} - {_leaf(weapon)})
        if set(shared) & {_leaf(w) for w, _r in HT3_ROWS}:
            raise SystemExit('%s shares its patterns with %s: not handled' % (_leaf(weapon), shared))
        was = [(round(_f32(m, o), 3), [round(_f32(m, o + x), 2) for x in L['burst']]) for o in offs]
        for o in offs:
            struct.pack_into('<f', m.data, o, rof)
            for x, v in zip(L['burst'], HT3_LONG):
                struct.pack_into('<f', m.data, o + x, v)
        rep.append({'tag': 'char generic', 'field': 'firing row for %s: Rate Of Fire; Burst Duration, Burst Separation' % _leaf(weapon),
                    'old': was, 'new': [rof, list(HT3_LONG)],
                    'note': 'TEST heat3: %d elements, in place%s' % (len(offs), '; shared with ' + ', '.join(shared) if shared else '')})
    for c in HT3_IMMORTAL:                 # the Brute Captain's own character holds no vitality: its parent's counts
        for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
            F.put('char', c, f, 'Vitality Properties', value=1e6, note='aid: a station cannot die')
    script_idx = _h3_hold_script(m, rep)

    # ---- the squads ----
    squads = {bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1'): sq for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all')}
    sname = HT3_SCRIPT.encode('latin-1')
    stations = []
    fts = m.follow_all(squads[HT3_SQUAD], [ew.FT], [ew.FT_ES], 'all')
    for fi, count, weapons in HT3_TEAMS:
        ft = fts[fi]
        locs = m.follow_all(ft, [ew.LOCS], [ew.LOC_ES], 'all')
        if len(locs) < len(weapons):
            raise SystemExit('%s fire team %d: %d locations' % (HT3_SQUAD, fi, len(locs)))
        was = 'count %d, %d locations, %s + %s' % (_i16(m, ft + H3_FT_COUNT), len(locs), _leaf(cnames[_i16(m, ft + ew.FT_CHAR)]),
                                                   _leaf(wpaths[_i16(m, ft + ew.FT_WEAP)]))
        struct.pack_into('<h', m.data, ft + H3_FT_COUNT, count)
        struct.pack_into('<i', m.data, ft + ew.LOCS, len(weapons))            # the block keeps its first locations only
        here = []
        for l, w in zip(locs, weapons):
            wi = wpaths.index(w.lower()) if w else -1
            struct.pack_into('<hhh', m.data, l + ew.LOC_CHAR, -1, wi, -1)
            m.data[l + H3_LOC_SCRIPT:l + H3_LOC_SCRIPT + 32] = sname + bytes(32 - len(sname))
            struct.pack_into('<h', m.data, l + H3_LOC_SCRIPT_IDX, script_idx)
            pos = struct.unpack_from('<fff', m.data, l + A3.LOC_POS)
            here.append('%s + %s at (%.1f, %.1f, %.1f), %.0f wu from the start' % (
                _leaf(cnames[_i16(m, ft + ew.FT_CHAR)]), _leaf(w or wpaths[_i16(m, ft + ew.FT_WEAP)]), pos[0], pos[1], pos[2], math.dist(pos, p0)))
        stations += here
        rep.append({'tag': 'scnr squad ' + HT3_SQUAD, 'field': 'fire team %d' % fi, 'old': was,
                    'new': 'count %d, %d locations on %s: %s' % (count, len(weapons), HT3_SCRIPT, '; '.join(here)),
                    'note': 'TEST heat3: held in place, one weapon each'})
    for name in HT3_EMPTY:
        sq = squads[name]
        was = m.i32(sq + ew.FT)
        struct.pack_into('<i', m.data, sq + ew.FT, 0)
        rep.append({'tag': 'scnr squad ' + name, 'field': 'fire teams', 'old': was, 'new': 0, 'note': 'aid: nobody else joins the place'})
    for name in HT3_ALLIES:
        n = 0
        for ft in m.follow_all(squads[name], [ew.FT], [ew.FT_ES], 'all'):
            struct.pack_into('<hh', m.data, ft + ew.FT_WEAP, -1, -1)
            for l in m.follow_all(ft, [ew.LOCS], [ew.LOC_ES], 'all'):
                struct.pack_into('<hh', m.data, l + ew.LOC_WEAP, -1, -1)
                n += 1
        rep.append({'tag': 'scnr squad ' + name, 'field': 'weapons', 'old': 'armed', 'new': 'none (%d locations)' % n, 'note': 'aid: the allies carry no weapon'})
    aid = []
    for _n, tb in m.find_tags('hlmt', H3_GOD_MODEL):
        for e in m.follow_all(tb, [A3.HLMT_DAMAGE], [A3.HLMT_DAMAGE_ES], 'all')[:1]:
            for off, v in A3.GOD:
                struct.pack_into('<f', m.data, e + off, v)
            aid.append('god shield: masterchief body + shield 1e6, no shield stun')
    if not aid:
        raise SystemExit('no player model')
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-30s %-34s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_heat3(dst)
    log({'event': 'staged', 'kind': 'heat3', 'game': HT3_GAME, 'level': '010_jungle Sierra 117', 'map': dst,
         'baseline': src, 'writes': rep, 'stations': stations, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_heat3(dst):
    import math
    import weapon_rate as wr
    import h3_enemy_weapons as ew
    import h3_armed_test as A3
    m = open_quiet(dst, HT3_GAME, readonly=True)
    ew.bind(HT3_GAME, m, hp)
    base = hp._scnr_base(m)
    L = wr.LAYOUT[HT3_GAME]

    def name_of(ident):
        return hp._tag_name_by_id(m, ident)
    out = {'difficulty table (rate, pause)': {d: [round(x, 3) for x in wr.difficulty_scales(m, HT3_GAME, d)] for d in wr.DIFFICULTIES}}
    gen = tag(m, 'char', H2_GENERIC)
    rows = {(r['weapon'] or '').lower(): r['rates'] for r in wr.firing_rows(m, HT3_GAME, gen, name_of)}
    for weapon, _rof in HT3_ROWS:
        h = wr.heat_of(m, HT3_GAME, weapon)
        out[_leaf(weapon)] = {'rows (Rate Of Fire; burst lower / upper, pause lower / upper)':
                              [[round(_f32(m, o), 3)] + [round(_f32(m, o + x), 2) for x in L['burst']] for o in rows[weapon.lower()]],
                              'heat': None if h is None else {k: round(v, 3) for k, v in h.items()}}
    _t, idx, _fn, st = _h3_statements(m, HT3_SCRIPT)
    out['script %s (#%d)' % (HT3_SCRIPT, idx)] = [v for _g, v in st]
    cnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    wnames = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    p0 = struct.unpack_from('<fff', m.data, m.follow_all(base, [A3.PSTART], [A3.PSTART_ES], 'all')[0])
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if name not in (HT3_SQUAD,) + HT3_EMPTY + HT3_ALLIES:
            continue
        teams = []
        for ft in m.follow_all(sq, [ew.FT], [ew.FT_ES], 'all'):
            fc, fw = _i16(m, ft + ew.FT_CHAR), _i16(m, ft + ew.FT_WEAP)
            locs = []
            for l in m.follow_all(ft, [ew.LOCS], [ew.LOC_ES], 'all'):
                lw = _i16(m, l + ew.LOC_WEAP)
                pos = struct.unpack_from('<fff', m.data, l + A3.LOC_POS)
                locs.append('%s, %.0f wu from the start, script %r #%d' % (
                    wnames[lw] if lw >= 0 else '(team weapon)', math.dist(pos, p0),
                    bytes(m.data[l + H3_LOC_SCRIPT:l + H3_LOC_SCRIPT + 32]).split(b'\0')[0].decode('latin-1'), _i16(m, l + H3_LOC_SCRIPT_IDX)))
            teams.append({'count': _i16(m, ft + H3_FT_COUNT), 'character': cnames[fc] if fc >= 0 else fc,
                          'weapon': wnames[fw] if fw >= 0 else 'NONE', 'locations': locs if name == HT3_SQUAD else len(locs)})
        out[name] = teams
    vf = registry(HT3_GAME).get('char').find('Legendary Body Vitality', 'Vitality Properties', 0)
    for c in HT3_IMMORTAL:
        out[_leaf(c) + ' body vitality'] = [_f32(m, e + vf['offset']) for e in m.follow_all(tag(m, 'char', c), vf['block_offsets'], vf['block_sizes'], 'all')]
    for _n, tb in m.find_tags('hlmt', H3_GOD_MODEL):
        e = m.follow_all(tb, [A3.HLMT_DAMAGE], [A3.HLMT_DAMAGE_ES], 'all')[0]
        out['player masterchief'] = [_f32(m, e + off) for off, _v in A3.GOD]
    for k, v in out.items():
        print('   read back %-40s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo 3: ODST, Tayari Plaza, heato: does an enemy's weapon overheat in ODST (the Brute Captains of
# the first Phantom drop, every one with the red Plasma Rifle)
# --------------------------------------------------------------------------------------------
#: The heat question of 2026-12-28 in the fourth game. Reach, Halo 2 and Halo 3 overheat by the
#: tags' numbers. ODST ships a rate and a pause scale of 1 on every difficulty. What Halo 3's boot
#: taught: the cut-down command script does not hold an actor in this engine, Grunts do not last,
#: and an enemy that moves can be timed all the same. So nothing is held and nothing is emptied here:
#: Tayari Plaza has no allies at its start, and its first enemies are a Phantom drop right in front
#: of the player -- two squads with one Brute Captain each (Training01_Squad01, _Squad03) and Grunts.
#: The Captains draw their weapon from one shared four-entry list (Spike Rifle, red Plasma Rifle,
#: Carbine, Brute Shot); in the copy all four entries name the red Plasma Rifle, so every Brute
#: Captain that uses the list carries it. Its row on ai\generic: 9 pulls, bursts of 30 s. Every Brute
#: character that holds a vitality block cannot die; the god shield. Four kinds of write, all in place.
#:     red Plasma Rifle   0.15 heat a round, 0.853 lost a second, 0.35 while overheated down to 0.1:
#:                        off after 1.5 to 1.8 s at exactly 9 pulls, 2.3 to 2.5 s at 8 (Halo 2 and
#:                        Halo 3 came out at about 8); back after 2.57 s
HTO_GAME, HTO_LEVEL = 'Halo 3: ODST', 'sc100'
HTO_SQUAD = 'Training01_Squad01'            # its first cell is a Brute Captain of the first drop
HTO_WEAPON_LEAF = 'plasma_rifle_red'
HTO_RATE, HTO_LONG = 9.0, (30.0, 30.0, 4.0, 4.0)


def _odst_brute_list(m, ew, base):
    """(elements of the weapon list of HTO_SQUAD's first cell, the list's address, the cells of the level that
    use it as (squad, cell block, cell index, character leaves))."""
    cn = [_leaf(hp._tag_name_by_id(m, m.u32(e + ew.CPAL_ID)) or '') for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    mine, users = None, {}
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        for off in ew.CELL_BLOCKS:
            for ci, cell in enumerate(m.follow_all(sq, [off], [ew.CELL_ES], 'all')):
                els = m.follow_all(cell, [ew.CELL_WEAPS], [ew.CELL_ARR_ES], 'all')
                if not els:
                    continue
                addr = hp._block_base(m, cell + ew.CELL_WEAPS)
                chars = tuple(cn[_i16(m, e + ew.CELL_IDX)] for e in m.follow_all(cell, [ew.CELL_CHARS], [ew.CELL_ARR_ES], 'all'))
                users.setdefault(addr, []).append((name, off, ci, chars))
                if name == HTO_SQUAD and off == ew.CELL_BLOCKS[0] and ci == 0:
                    mine = (els, addr)
    if mine is None:
        raise SystemExit('%s has no first cell with a weapon list' % HTO_SQUAD)
    return mine[0], mine[1], users[mine[1]]


def stage_heato(check=False):
    import weapon_rate as wr
    import h3_enemy_weapons as ew
    import odst_armed_test as OA
    src, dst, _live = paths('heato', HTO_GAME, HTO_LEVEL)
    if check:
        return dst, check_heato(dst)
    print('## %s %s <- %s' % (HTO_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, HTO_GAME)
    ew.bind(HTO_GAME, m, hp)
    F = Fields(m, HTO_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    wpaths = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    widx = [_leaf(w) for w in wpaths].index(HTO_WEAPON_LEAF)
    weapon = wpaths[widx]

    # ---- the row: ai\generic's own, both elements, in place ----
    L = wr.LAYOUT[HTO_GAME]

    def name_of(ident):
        return hp._tag_name_by_id(m, ident)
    users, mine = {}, None
    for path, tb in m.find_tags('char', '*'):
        for row in wr.firing_rows(m, HTO_GAME, tb, name_of):
            w = (row['weapon'] or '').lower()
            for o in row['rates']:
                users.setdefault(o, set()).add(_leaf(w))
            if w == weapon.lower():
                if path.lower() == H2_GENERIC:
                    mine = row['rates']
                elif 'brute' in _leaf(path):
                    raise SystemExit('%s owns a firing row for %s: not handled' % (path, _leaf(w)))
    if not mine:
        raise SystemExit('ai\\generic has no firing row for %s' % weapon)
    shared = sorted({w for o in mine for w in users[o]} - {HTO_WEAPON_LEAF})
    was = [(round(_f32(m, o), 3), [round(_f32(m, o + x), 2) for x in L['burst']]) for o in mine]
    for o in mine:
        struct.pack_into('<f', m.data, o, HTO_RATE)
        for x, v in zip(L['burst'], HTO_LONG):
            struct.pack_into('<f', m.data, o + x, v)
    rep.append({'tag': 'char generic', 'field': 'firing row for %s: Rate Of Fire; Burst Duration, Burst Separation' % HTO_WEAPON_LEAF,
                'old': was, 'new': [HTO_RATE, list(HTO_LONG)],
                'note': 'TEST heato: %d elements, in place%s' % (len(mine), '; the row of %s holds the same block and changes with it' % ', '.join(shared) if shared else '')})

    # ---- the Brute Captains' weapon list: every entry the red Plasma Rifle ----
    wleaf = [_leaf(w) for w in wpaths]
    els, addr, cells = _odst_brute_list(m, ew, base)
    was = [(wleaf[_i16(m, e + ew.CELL_IDX)], _i16(m, e + ew.CELL_IDX + 2)) for e in els]
    for e in els:
        struct.pack_into('<h', m.data, e + ew.CELL_IDX, widx)
    rep.append({'tag': 'scnr weapon list of %s, cell 0' % HTO_SQUAD, 'field': 'entries (weapon, weight)', 'old': was,
                'new': [(HTO_WEAPON_LEAF, wt) for _w, wt in was],
                'note': 'TEST heato: one shared list; its users: ' + ', '.join(sorted({'%s (%s)' % (n, '/'.join(c)) for n, _o, _i, c in cells}))})

    # ---- nobody of the Brute family dies; the player's god shield ----
    vit = F.reg.get('char').find('Legendary Body Vitality', 'Vitality Properties', 0)
    for path, tb in sorted(m.find_tags('char', '*')):
        if _leaf(path).startswith('brute') and m.follow_all(tb, vit['block_offsets'], vit['block_sizes'], 'all'):
            for f in ('Normal Body Vitality', 'Legendary Body Vitality'):
                F.put('char', path, f, 'Vitality Properties', value=1e6, note='aid: a Brute cannot die')
    aid = []
    for leaf in OA.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p('objects', 'characters', leaf)):
            for e in m.follow_all(tb, [OA.HLMT_DAMAGE], [OA.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in OA.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                aid.append('god shield: %s body + shield 1e6, no shield stun' % _leaf(leaf))
    if not aid:
        raise SystemExit('no player model')
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-36s %-34s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_heato(dst)
    log({'event': 'staged', 'kind': 'heato', 'game': HTO_GAME, 'level': 'sc100 Tayari Plaza', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_heato(dst):
    import weapon_rate as wr
    import h3_enemy_weapons as ew
    import odst_armed_test as OA
    m = open_quiet(dst, HTO_GAME, readonly=True)
    ew.bind(HTO_GAME, m, hp)
    base = hp._scnr_base(m)
    L = wr.LAYOUT[HTO_GAME]

    def name_of(ident):
        return hp._tag_name_by_id(m, ident)
    wpaths = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '') for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    wleaf = [_leaf(w) for w in wpaths]
    weapon = wpaths[wleaf.index(HTO_WEAPON_LEAF)]
    out = {'difficulty table (rate, pause)': {d: [round(x, 3) for x in wr.difficulty_scales(m, HTO_GAME, d)] for d in wr.DIFFICULTIES}}
    rows = {(r['weapon'] or '').lower(): r['rates'] for r in wr.firing_rows(m, HTO_GAME, tag(m, 'char', H2_GENERIC), name_of)}
    h = wr.heat_of(m, HTO_GAME, weapon)
    out[HTO_WEAPON_LEAF] = {'rows (Rate Of Fire; burst lower / upper, pause lower / upper)':
                            [[round(_f32(m, o), 3)] + [round(_f32(m, o + x), 2) for x in L['burst']] for o in rows[weapon.lower()]],
                            'heat': None if h is None else {k: round(v, 3) for k, v in h.items()}}
    els, _addr, cells = _odst_brute_list(m, ew, base)
    out['weapon list of %s, cell 0' % HTO_SQUAD] = [(wleaf[_i16(m, e + ew.CELL_IDX)], _i16(m, e + ew.CELL_IDX + 2)) for e in els]
    out['cells that use the list'] = sorted({'%s (%s)' % (n, '/'.join(c)) for n, _o, _i, c in cells})
    vit = registry(HTO_GAME).get('char').find('Legendary Body Vitality', 'Vitality Properties', 0)
    out['brute characters, body vitality'] = {_leaf(p): [_f32(m, e + vit['offset']) for e in m.follow_all(tb, vit['block_offsets'], vit['block_sizes'], 'all')]
                                              for p, tb in sorted(m.find_tags('char', '*')) if _leaf(p).startswith('brute')}
    for leaf in OA.PLAYER_MODELS:
        for _n, tb in m.find_tags('hlmt', _p('objects', 'characters', leaf)):
            e = m.follow_all(tb, [OA.HLMT_DAMAGE], [OA.HLMT_DAMAGE_ES], 'all')[0]
            out['player ' + _leaf(leaf)] = [_f32(m, e + off) for off, _v in OA.GOD]
    for k, v in out.items():
        print('   read back %-40s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo 4, Dawn: does an enemy's weapon overheat, and what the difficulty table's scales do
# --------------------------------------------------------------------------------------------
#: What the map data says before the boot (2026-12-29):
#:   * Dawn has no ally. Its own start point "observatory" (ins_observatory, the fifth branch of
#:     f_insertion_index_load) puts the players at the observation deck's entrance, inside the
#:     volume tv_enter_obs, which starts the level's first enemies: one Elite at the middle console
#:     20 wu ahead (sq_obs_start_elite_01: storm_elite, Storm Rifle, no grenades on its spawn point)
#:     and eleven Grunts in four squads. The script switches enemy grenades off for this fight
#:     ((ai_grenades false) in f_observatory_main_02) and waits for the whole group to die before
#:     anything else happens. The level asks in ONE more place which start point runs: its startup
#:     script fades the screen in only past the cryo start, so that test is cut out as well.
#:   * A spawn point's Difficulty Flags say on which difficulties it exists (Requiem ships the pairs
#:     3 / 12, 7 / 8 and 1 / 6 on its field squads; 0 = on all). 1 = Easy only.
#:   * A firing row of Reach and Halo 4 holds 1, 2 or 4 pattern elements. The four of ai\generic's
#:     rows rise from the first to the last (the Storm Rifle: 4.25 / 12 / 12 / 12 pulls, bursts
#:     0.6-0.9 / 0.75-1.2 / 0.75-1.2 / 1.2-1.8 s): one a difficulty, by the look of it. The boot
#:     says whether that is so: each element here holds a pattern that cannot be mistaken for
#:     another.
#:   * The Storm Rifle: 10 rounds a second held, 0.09 heat a round, 0.55 lost a second; over 1.0
#:     it is overheated and loses 0.3 a second down to 0.1. Held from cold that is 27 rounds, 2.6 s,
#:     then 3.0 s off; after that 25 rounds, 2.4 s, each time.
HT4_GAME, HT4_LEVEL = 'Halo 4', 'm10_crash'
HT4_ELITE_SQUAD = 'sq_obs_start_elite_01'
HT4_GRUNT_SQUADS = ('sq_obs_start_grunt_01', 'sq_obs_start_grunt_02', 'sq_obs_start_grunt_03_left',
                    'sq_obs_start_grunt_04_left')
HT4_EASY_ONLY = 0x1
HT4_WEAPON_LEAF = 'storm_assault_carbine'
HT4_CHAR = _p('objects', 'characters', 'storm_elite', 'ai', 'storm_elite')
HT4_JMAD = _p('objects', 'characters', 'storm_elite_ai', 'storm_elite_ai')
HT4_MOVE = 0.01                             # the Elite's run: 3.72 wu a second -> 0.04
#: one pattern element a difficulty (Easy, Normal, Heroic, Legendary): Rate Of Fire, then Burst Duration
#: lower / upper and Burst Separation lower / upper
HT4_ELEMENTS = ((1.0, (5.0, 5.0, 4.0, 4.0)),        # Easy and Normal: a marker, 5 single shots a burst
                (1.0, (5.0, 5.0, 4.0, 4.0)),
                (2.0, (6.0, 6.0, 4.0, 4.0)),        # Heroic: a counted number, 12 shots a burst
                (0.0, (30.0, 30.0, 4.0, 4.0)))      # Legendary: the held trigger, until it overheats
HT4_TABLE = {2: (0.5, 0.25)}                # difficulty index -> (Rate of Fire scale, Burst Separation scale)
#: heat4b, after the first copy was played (2026-12-29): the game read the first or the second element on
#: Heroic AND on Legendary, so the four are not one a difficulty. Every element holds the held trigger now,
#: as in every other game's copy; the table stays as shipped (its answer is in); the bolt cannot hurt.
HT4B_ELEMENTS = ((0.0, (30.0, 30.0, 4.0, 4.0)),) * 4
HT4B_HARMLESS = (('storm_assault_carbine_bolt', 0.01),)
#: the branches of the start dispatcher that a normal start may take, and where both lead now
HT4_FROM = (('def_insertion_index_cinematic', 'ins_cine'), ('def_insertion_index_cryo', 'ins_cryo'))
HT4_TO = ('def_insertion_index_observatory', 'ins_observatory')
HT4_ELITE_FIELDS = (('Vitality Properties', 'Normal Body Vitality', 1e6), ('Vitality Properties', 'Legendary Body Vitality', 1e6),
                    ('Vitality Properties', 'Normal Shield Vitality', 1e6), ('Vitality Properties', 'Legendary Shield Vitality', 1e6),
                    ('Evasion Properties', 'Evasion Chance', 0.0), ('Charge Properties', 'Melee Chance', 0.0),
                    ('Grenades Properties', 'Grenade Chance', 0.0))


def _h4_start_links(m):
    """(tree, the call group of HT4_TO in its own branch, {index name: (the `set` before the call, the
    call that follows it now)}) for the three branches of Dawn's f_insertion_index_load."""
    import h4_scripts as hs
    import hud_titles as ht
    tr = hs._scenario_tree(m, hp._block_base, HT4_LEVEL)
    if tr is None:
        raise SystemExit('no compiled scenario script')
    parent, pred = hs._index(tr)
    T = ht.TERMINATOR

    def verb(g):
        n = tr.at(tr.at(g)['child'])
        return n['string'] if n else None
    # a branch is  (if (= s_insertion <index>) (begin (set b_started ...) (ins_xxx)))  : its `set` is
    # the block's first statement, the insertion call the second and last
    out = {}
    for i in range(tr.n):
        r = tr.at(i)
        if r['vtype'] == ht.T_FUNCNAME or r['next'] == T or verb(i) != 'set_silently':
            continue
        if hs._stmt_pred(tr, i, pred) is not None:
            continue                                 # not the first statement of its block
        cond = hs._cond_strings(tr, i, parent, pred)
        for name in [n for n, _v in HT4_FROM] + [HT4_TO[0]]:
            if name in cond:
                nxt = r['next'] & 0xFFFF
                if name in out:
                    raise SystemExit('two branches test %s' % name)
                out[name] = (i, nxt, verb(nxt), tr.at(nxt)['next'] == T)
    missing = [n for n in [n for n, _v in HT4_FROM] + [HT4_TO[0]] if n not in out]
    if missing:
        raise SystemExit('start dispatcher: no branch for %s' % ', '.join(missing))
    return tr, out


def _h4_fade_link(m):
    """Dawn's startup script fades the screen in only for a start point past the cryo one:
        (sleep_until b_mission_started 1)
        (if (> (game_insertion_point_get) def_insertion_index_cryo) (fade_in 0 0 0 15))
    (the film and the cryo start fade in themselves). A normal start that runs the observatory start
    would stay black. Returns (tree, the statement before that `if` or None once it is cut out, the
    `if` group, its (fade_in ..) group, the verbs of the statements that lead straight to the fade)."""
    import h4_scripts as hs
    import hud_titles as ht
    tr = hs._scenario_tree(m, hp._block_base, HT4_LEVEL)
    if tr is None:
        raise SystemExit('no compiled scenario script')
    parent, pred = hs._index(tr)
    T = ht.TERMINATOR

    def verb(g):
        n = tr.at(tr.at(g)['child'])
        return n['string'] if n else None
    hits = []
    for g in hs._call_groups(tr, 'fade_in', parent):
        if tr.at(g)['next'] != T:
            continue
        for c in pred.get(g, []):
            rc = tr.at(c)
            if rc['vtype'] == ht.T_FUNCNAME or verb(c) != '>':
                continue
            args, a = [], tr.at(rc['child'])['next']
            while a != T and len(args) < 4:
                x = tr.at(a & 0xFFFF)
                args.append(x['string'])
                a = x['next']
            if HT4_FROM[1][0] not in args:
                continue
            ifs = [b for n in pred.get(c, []) if tr.at(n)['vtype'] == ht.T_FUNCNAME and tr.at(n)['string'] == 'if'
                   for b in parent.get(n, []) if b != n and tr.at(b)['child'] == n]
            if len(ifs) == 1:
                hits.append((g, c, ifs[0]))
    if len(hits) != 1:
        raise SystemExit('startup: expected one fade-in behind the cryo test, found %d' % len(hits))
    g, c, ig = hits[0]
    direct = [verb(x) for x in pred.get(g, []) if x != c and tr.at(x)['vtype'] != ht.T_FUNCNAME]
    return tr, hs._stmt_pred(tr, ig, pred), ig, g, direct


def stage_heat4b(check=False):
    return stage_heat4(check, kind='heat4b', elements=HT4B_ELEMENTS, table={}, harmless=HT4B_HARMLESS)


def stage_heat4(check=False, kind='heat4', elements=None, table=None, harmless=()):
    import weapon_rate as wr
    import h4_armed_test as H4
    import halo3_reload as hr
    elements = HT4_ELEMENTS if elements is None else elements
    table = HT4_TABLE if table is None else table
    src, dst, _live = paths(kind, HT4_GAME, HT4_LEVEL)
    if check:
        return dst, check_heat4(dst)
    print('## %s %s <- %s' % (HT4_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, HT4_GAME)
    F = Fields(m, HT4_GAME)
    rep = F.rows
    base = hp._scnr_base(m)
    L = wr.LAYOUT[HT4_GAME]

    def name_of(ident):
        return hp._tag_name_by_id(m, ident)

    # ---- the row: ai\generic's own for the Storm Rifle, one pattern a difficulty, in place ----
    users, mine = {}, []
    for path, tb in m.find_tags('char', '*'):
        for row in wr.firing_rows(m, HT4_GAME, tb, name_of):
            w = _leaf(row['weapon'] or '')
            for o in row['rates']:
                users.setdefault(o, set()).add('%s/%s' % (_leaf(path), w))
            if w == HT4_WEAPON_LEAF and path.lower() == H2_GENERIC:
                mine.append(row)
            elif w == HT4_WEAPON_LEAF and path.lower() == HT4_CHAR:
                raise SystemExit('%s owns a firing row for %s: not handled' % (path, w))
    if len(mine) != 1 or mine[0]['set'] != 0 or len(mine[0]['rates']) != len(elements):
        raise SystemExit('ai\\generic: expected one ordinary row of %d elements for %s, found %s'
                         % (len(elements), HT4_WEAPON_LEAF, [(r['set'], len(r['rates'])) for r in mine]))
    els = mine[0]['rates']
    shared = sorted({u for o in els for u in users[o]} - {'generic/' + HT4_WEAPON_LEAF})
    if any(not u.endswith('/' + HT4_WEAPON_LEAF) for u in shared):
        raise SystemExit('the row\'s pattern block is shared with another weapon: %s' % ', '.join(shared))
    was = [[round(_f32(m, o), 3)] + [round(_f32(m, o + x), 2) for x in L['burst']] for o in els]
    for o, (rate, burst) in zip(els, elements):
        struct.pack_into('<f', m.data, o, rate)
        for x, v in zip(L['burst'], burst):
            struct.pack_into('<f', m.data, o + x, v)
    rep.append({'tag': 'char generic', 'field': 'firing row for %s: per element Rate Of Fire; Burst Duration, Burst Separation' % HT4_WEAPON_LEAF,
                'old': was, 'new': [[r] + list(b) for r, b in elements],
                'note': 'TEST %s: four elements, in place; nothing else in the element is touched' % kind
                        + ('; the same block is the row of %s' % ', '.join(shared) if shared else '')})

    # ---- the difficulty table: Heroic's two scales ----
    el, r_off, p_off, diffs = _table_scales(m, HT4_GAME)
    for d, (rate, pause) in sorted(table.items()):
        for what, off, v in (('Rate of Fire', r_off, rate), ('Burst Separation', p_off, pause)):
            old = _f32(m, el + off + 4 * d)
            struct.pack_into('<f', m.data, el + off + 4 * d, v)
            rep.append({'tag': 'matg globals', 'field': 'Difficulty: %s %s' % (diffs[d], what), 'old': round(old, 3), 'new': v,
                        'note': 'TEST %s: the table' % kind})

    # ---- the Elite: cannot die, keeps its shield, does not dodge, strike or throw ----
    for blk, field, v in HT4_ELITE_FIELDS:
        F.put('char', HT4_CHAR, field, blk, value=v, note='aid: the Elite stands and shoots')
    before = hr.move_speeds(m, HT4_JMAD, HT4_GAME)
    got = hr.scale_move_speed(m, HT4_JMAD, HT4_MOVE, HT4_GAME)
    if not got.get('ok') or got.get('skip') or got.get('outside'):
        raise SystemExit('root motion of %s: %s' % (_leaf(HT4_JMAD), got))
    after = hr.move_speeds(m, HT4_JMAD, HT4_GAME)
    rep.append({'tag': 'jmad ' + _leaf(HT4_JMAD), 'field': 'root motion of the %d move animations, x%s (run, wu a second)' % (got['animations'], HT4_MOVE),
                'old': [round(s, 3) for _n, s in before], 'new': [round(s, 4) for _n, s in after],
                'note': 'aid: the Elite stays where it stands; %d resource page recompressed in its slot' % got['pages']})

    # ---- the Grunts of the first group exist on Easy only ----
    cn = [_leaf(hp._tag_name_by_id(m, m.u32(e + H4.PAL_ID)) or '') for e in m.follow_all(base, [H4.CPAL], [H4.PAL_ES], 'all')]
    wn = [_leaf(hp._tag_name_by_id(m, m.u32(e + H4.PAL_ID)) or '') for e in m.follow_all(base, [H4.WPAL], [H4.PAL_ES], 'all')]
    found = set()
    for sq in m.follow_all(base, [H4.SQUADS], [H4.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        sps = m.follow_all(sq, [H4.SP], [H4.SP_ES], 'all')
        if name == HT4_ELITE_SQUAD:
            found.add(name)
            who = [(cn[_i16(m, sp + H4.SP_CHAR)], wn[_i16(m, sp + H4.SP_WEAP)], struct.unpack_from('<H', m.data, sp)[0]) for sp in sps]
            if who != [('storm_elite', HT4_WEAPON_LEAF, 0)]:
                raise SystemExit('%s is not one Elite with a Storm Rifle on every difficulty: %s' % (name, who))
        if name in HT4_GRUNT_SQUADS:
            found.add(name)
            for k, sp in enumerate(sps):
                c, fl = cn[_i16(m, sp + H4.SP_CHAR)], struct.unpack_from('<H', m.data, sp)[0]
                if 'grunt' not in c or fl != 0:
                    raise SystemExit('%s spawn point %d: %s, difficulty flags %#x' % (name, k, c, fl))
                struct.pack_into('<H', m.data, sp, HT4_EASY_ONLY)
            rep.append({'tag': 'scnr squad ' + name, 'field': 'Difficulty Flags of its %d spawn points' % len(sps), 'old': 0, 'new': HT4_EASY_ONLY,
                        'note': 'aid: these Grunts exist on Easy only'})
    lost = [n for n in (HT4_ELITE_SQUAD,) + HT4_GRUNT_SQUADS if n not in found]
    if lost:
        raise SystemExit('squads not found: %s' % ', '.join(lost))

    # ---- a normal start runs the level's own observatory start ----
    tr, links = _h4_start_links(m)
    to_set, to_call, to_verb, to_last = links[HT4_TO[0]]
    if to_verb != HT4_TO[1] or not to_last:
        raise SystemExit('the %s branch does not end in (%s): %s' % (HT4_TO[0], HT4_TO[1], links[HT4_TO[0]]))
    datum = (tr.at(to_call)['salt'] << 16) | to_call
    for name, verb in HT4_FROM:
        s, call, v, last = links[name]
        if v != verb or not last:
            raise SystemExit('the %s branch does not end in (%s): %s' % (name, verb, links[name]))
        tr.set_next(s, datum)
        rep.append({'tag': 'hsdt m10_crash_scenario', 'field': 'f_insertion_index_load, branch %s: the call after (set b_started ..)' % name,
                    'old': '(%s)' % verb, 'new': '(%s)' % HT4_TO[1], 'note': 'aid: one relink, nothing added or removed'})

    # ---- ... and fades in as every later start point does ----
    tr, before, ig, fade, direct = _h4_fade_link(m)
    if before is None or direct or tr.at(ig)['next'] != 0xFFFFFFFF:
        raise SystemExit('startup: the fade-in is not the last statement behind one `if`: %s' % ((before, direct),))
    sv = tr.at(tr.at(before)['child'])['string']
    if sv != 'sleep_until':
        raise SystemExit('startup: the statement before the fade test is (%s ..)' % sv)
    tr.set_next(before, (tr.at(fade)['salt'] << 16) | fade)
    rep.append({'tag': 'hsdt m10_crash_scenario', 'field': 'm10_crash_startup: the statement after (sleep_until b_mission_started 1)',
                'old': '(if (> (game_insertion_point_get) def_insertion_index_cryo) (fade_in 0 0 0 15))', 'new': '(fade_in 0 0 0 15)',
                'note': 'aid: one relink; the screen fades in on a normal start too'})

    # ---- the player's god shield ----
    aid = []
    for _n, tb in m.find_tags('hlmt', H4.PLAYER_MODEL):
        for e in m.follow_all(tb, [H4.HLMT_DAMAGE], [H4.HLMT_DAMAGE_ES], 'all')[:1]:
            for off, v in H4.GOD:
                struct.pack_into('<f', m.data, e + off, v)
            # the model's root Maximum Vitality as well: the armed test writes it, the first copy of this
            # boot did not, and the user could die (2026-12-29)
            root = _f32(m, tb + H4.HLMT_ROOT_VITALITY)
            struct.pack_into('<f', m.data, tb + H4.HLMT_ROOT_VITALITY, 1e6)
            aid.append('god shield: %s body + shield 1e6, no shield stun, root Maximum Vitality %g -> 1e6' % (_leaf(H4.PLAYER_MODEL), root))
    if not aid:
        raise SystemExit('no player model')
    for leaf, v in harmless:
        path = by_leaf(m, 'jpt!', leaf)
        tb = tag(m, 'jpt!', path)
        was = [round(_f32(m, tb + off), 3) for off in H4.JPT_DAMAGE]
        for off in H4.JPT_DAMAGE:
            struct.pack_into('<f', m.data, tb + off, v)
        rep.append({'tag': 'jpt! ' + leaf, 'field': 'damage lower / upper bounds', 'old': was, 'new': v, 'note': 'aid: the bolt cannot hurt'})
    finish_staging(m, work, dst)
    for r in rep:
        print('   %-30s %-60s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_heat4(dst)
    log({'event': 'staged', 'kind': kind, 'game': HT4_GAME, 'level': 'm10_crash Dawn', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_heat4(dst):
    import weapon_rate as wr
    import h4_armed_test as H4
    import halo3_reload as hr
    m = open_quiet(dst, HT4_GAME, readonly=True)
    base = hp._scnr_base(m)
    L = wr.LAYOUT[HT4_GAME]
    F = Fields(m, HT4_GAME)

    def name_of(ident):
        return hp._tag_name_by_id(m, ident)
    out = {'difficulty table (rate, pause)': {d: [round(x, 3) for x in wr.difficulty_scales(m, HT4_GAME, d)] for d in wr.DIFFICULTIES}}
    weapon = by_leaf(m, 'weap', HT4_WEAPON_LEAF)
    rows = [r for r in wr.firing_rows(m, HT4_GAME, tag(m, 'char', H2_GENERIC), name_of) if _leaf(r['weapon'] or '') == HT4_WEAPON_LEAF]
    h = wr.heat_of(m, HT4_GAME, weapon)
    out[HT4_WEAPON_LEAF] = {'row elements (Rate Of Fire; burst lower / upper, pause lower / upper)':
                            [[round(_f32(m, o), 3)] + [round(_f32(m, o + x), 2) for x in L['burst']] for r in rows for o in r['rates']],
                            'heat': None if h is None else {k: round(v, 3) for k, v in h.items()},
                            'overheated: loss a second, back at': [round(F.get('weap', weapon, f)[0], 3) for f in ('Overheated Heat Loss Per Second', 'Heat Recovery Threshold')],
                            'held rate': wr.held_rate(wr.own_rate(m, HT4_GAME, weapon)[0])}
    out['the Elite'] = {f: [round(x, 3) for x in F.get('char', HT4_CHAR, f, blk)] for blk, f, _v in HT4_ELITE_FIELDS}
    out['run of %s, wu a second' % _leaf(HT4_JMAD)] = [round(s, 4) for _n, s in hr.move_speeds(m, HT4_JMAD, HT4_GAME)]
    cn = [_leaf(hp._tag_name_by_id(m, m.u32(e + H4.PAL_ID)) or '') for e in m.follow_all(base, [H4.CPAL], [H4.PAL_ES], 'all')]
    wn = [_leaf(hp._tag_name_by_id(m, m.u32(e + H4.PAL_ID)) or '') for e in m.follow_all(base, [H4.WPAL], [H4.PAL_ES], 'all')]
    sq_out = {}
    for sq in m.follow_all(base, [H4.SQUADS], [H4.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if name == HT4_ELITE_SQUAD or name in HT4_GRUNT_SQUADS:
            sq_out[name] = [(cn[_i16(m, sp + H4.SP_CHAR)], wn[_i16(m, sp + H4.SP_WEAP)], struct.unpack_from('<H', m.data, sp)[0])
                            for sp in m.follow_all(sq, [H4.SP], [H4.SP_ES], 'all')]
    out['squads (character, weapon, difficulty flags)'] = sq_out
    _tr, links = _h4_start_links(m)
    out['start dispatcher: branch -> the call it runs'] = {k: v[2] for k, v in links.items()}
    _t2, before, _ig, _fade, direct = _h4_fade_link(m)
    out['startup: what leads straight to the fade-in'] = direct if before is None else 'the test of the start point (as shipped)'
    for _n, tb in m.find_tags('hlmt', H4.PLAYER_MODEL):
        e = m.follow_all(tb, [H4.HLMT_DAMAGE], [H4.HLMT_DAMAGE_ES], 'all')[0]
        out['player ' + _leaf(H4.PLAYER_MODEL)] = [_f32(m, e + off) for off, _v in H4.GOD]
        out['player root Maximum Vitality'] = _f32(m, tb + H4.HLMT_ROOT_VITALITY)
    out['bolt damage'] = {leaf: [round(_f32(m, tag(m, 'jpt!', by_leaf(m, 'jpt!', leaf)) + off), 3) for off in H4.JPT_DAMAGE] for leaf, _v in HT4B_HARMLESS}
    for k, v in out.items():
        print('   read back %-46s %s' % (k, json.dumps(v)))
    return out


# --------------------------------------------------------------------------------------------
# Halo 1, The Silent Cartographer: does an enemy's weapon overheat, and what the difficulty
# table's two scales do
# --------------------------------------------------------------------------------------------
#: What the map data says before the boot (2026-12-29):
#:   * Halo 1 keeps an enemy's firing data on its actor variant (actv): Rate Of Fire (0 = the held
#:     trigger), Burst Duration, Burst Separation, and three sets of multipliers for a new target (the
#:     first New-Target Firing Pattern Time seconds), for moving and for berserk. No pattern elements.
#:   * The Difficulty block ships a Rate of Fire scale of 0.8 / 1 / 1.2 / 1.5 and a Burst Separation
#:     scale of 1.2 / 1 / 0.8 / 0.5: both differ from 1 on Legendary, so the table needs no edit.
#:   * The Plasma Rifle: 7 rising to 10 rounds a second over 1.8 s, 0.08 heat a round, 0.3 lost a second;
#:     over 1.0 it is overheated until 0.25 (Halo 1 has no second loss rate).
#:   * The beach: (ai_place beach_lz) and (ai_place beach_lz_marine) at the landing. Two Elite squads
#:     stand within 17 wu of the player start, 14.4 wu apart: camp_elite and last_elite, one Elite each.
#:     Minors are promoted by difficulty (squad Major Upgrade 0 = normal), and both minor variants
#:     promote into the Plasma Rifle major; a major has no promotion.
#:   * An Elite's 18 move animations carry its root motion (run 2.99 wu a second).
HT1_GAME, HT1_LEVEL = 'Halo 1', 'b30'
HT1_PR_MINOR = _p('characters', 'elite', 'elite minor', 'elite minor plasma rifle')
HT1_PR_MAJOR = _p('characters', 'elite', 'elite major', 'elite major plasma rifle')
HT1_NE_MINOR = _p('characters', 'elite', 'elite minor', 'elite minor needler')
HT1_NE_MAJOR = _p('characters', 'elite', 'elite major', 'elite major needler')
HT1_ANTR = _p('characters', 'elite', 'elite')
HT1_MOVE = 0.01
#: (encounter, squad) -> the variant it fields; every OTHER squad of HT1_EMPTY's encounters fields nobody
HT1_KEEP = {('beach_lz', 'camp_elite'): HT1_PR_MINOR, ('beach_lz', 'last_elite'): HT1_NE_MAJOR}
HT1_EMPTY = ('beach_lz', 'beach_lz_marine')
HT1_NO_UPGRADE = 3                          # squad Major Upgrade: normal 0, few 1, many 2, none 3, all 4
#: Rate Of Fire, then Burst Duration lower / upper and Burst Separation lower / upper
HT1_HEAT = (0.0, (30.0, 30.0, 4.0, 4.0))    # the held trigger, until it overheats
HT1_COUNT = (1.0, (6.0, 6.0, 4.0, 4.0))     # one pull a second: six needles a burst
HT1_PATTERNS = ((HT1_PR_MINOR, HT1_HEAT), (HT1_PR_MAJOR, HT1_HEAT), (HT1_NE_MAJOR, HT1_COUNT), (HT1_NE_MINOR, HT1_COUNT))
HT1_ONES = ('New-Target Burst Duration', 'New-Target Burst Separation', 'New-Target Rate Of Fire',
            'Moving Burst Duration', 'Moving Burst Separation', 'Moving Rate Of Fire',
            'Berserk Burst Duration', 'Berserk Burst Separation', 'Berserk Rate Of Fire')
HT1_FIXED = (('New-Target Firing Pattern Time', 0.0), ('Maximum Firing Distance', 6.0),
             ('Melee Range', 0.0), ('Melee Abort Range', 0.0), ('Berserk Melee Range', 0.0), ('Berserk Melee Abort Range', 0.0),
             ('Body Vitality', 1e6), ('Shield Vitality', 1e6))
HT1_PATTERN_FIELDS = ('Rate Of Fire', 'Burst Duration', 'Burst Duration Max', 'Burst Separation', 'Burst Separation Max')
#: the player's collision model, as h1_enemy_test_map.god_shield writes it (Assembly Halo1 coll.xml):
#: maximum body, maximum shield, leak through a failing shield, stun, recharge time
HT1_COLL = _p('characters', 'cyborg', 'cyborg')
HT1_GOD = ((0x8, 1e6), (0xCC, 1e6), (0xF4, 0.0), (0x10C, 0.0), (0x110, 0.1))


def _h1_beach(m):
    """(palette paths, [(encounter name, squad name, squad offset, [location offsets])]) of HT1_EMPTY's encounters."""
    import enemy_count as ec
    s = hp._scnr_base(m)
    pal = [(hp._tag_name_by_id(m, m.u32(e + ec.H1_PAL_ID)) or '') for e in m.follow_all(s, [ec.H1_PALETTE], [ec.H1_PAL_SZ], 'all')]
    out = []
    for e in m.follow_all(s, [ec.H1_ENCOUNTERS], [ec.H1_ENC_SZ], 'all'):
        en = bytes(m.data[e:e + 32]).split(b'\0')[0].decode('latin-1')
        if en not in HT1_EMPTY:
            continue
        for sq in m.follow_all(e, [ec.H1_SQUADS], [ec.H1_SQ_SZ], 'all'):
            sn = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
            out.append((en, sn, sq, m.follow_all(sq, [ec.H1_LOCS], [ec.H1_LOC_SZ], 'all')))
    return pal, out


def stage_heat1(check=False):
    import enemy_count as ec
    import weapon_rate as wr
    import halo3_reload as hr
    src, dst, _live = paths('heat1', HT1_GAME, HT1_LEVEL)
    if check:
        return dst, check_heat1(dst)
    print('## %s %s <- %s' % (HT1_GAME, os.path.basename(dst), src), flush=True)
    work = begin_staging(src, dst)
    m = open_quiet(work, HT1_GAME)
    F = Fields(m, HT1_GAME)
    rep = F.rows
    L = wr.LAYOUT[HT1_GAME]
    reg = F.reg.get('actv')
    if reg.find('Rate Of Fire', None, 0)['offset'] != L['actv_rate'] or reg.find('Burst Duration', None, 0)['offset'] != L['burst'][0]:
        raise SystemExit('actv: Rate Of Fire / Burst Duration are not where weapon_rate reads them')
    mu = F.reg.get('scnr').find('Major Upgrade', 'Squads', 0)
    if mu is None or mu.get('options', {}).get('none') != HT1_NO_UPGRADE:
        raise SystemExit('scnr: Major Upgrade "none" is not %d' % HT1_NO_UPGRADE)

    # ---- the beach: two Elites, nobody else ----
    pal, squads = _h1_beach(m)
    low = [x.lower() for x in pal]
    seen = set()
    for en, sn, sq, locs in squads:
        normal, insane = _i16(m, sq + ec.H1_NORMAL), _i16(m, sq + ec.H1_INSANE)
        want = HT1_KEEP.get((en, sn))
        if want is None:
            if normal or insane:
                struct.pack_into('<hh', m.data, sq + ec.H1_NORMAL, 0, 0)
                old = _i16(m, sq + ec.H1_ACTOR)
                rep.append({'tag': 'scnr %s/%s' % (en, sn), 'field': 'Normal / Insane Difficulty Count', 'old': [normal, insane], 'new': [0, 0],
                            'note': 'aid: fields nobody (%s)' % (_leaf(pal[old]) if 0 <= old < len(pal) else old)})
            continue
        seen.add((en, sn))
        if (normal, insane) != (1, 1) or not locs:
            raise SystemExit('%s/%s: counts %d/%d, %d locations' % (en, sn, normal, insane, len(locs)))
        idx = low.index(want.lower())
        was = (_leaf(pal[_i16(m, sq + ec.H1_ACTOR)]), [_i16(m, l + ec.H1_LOC_ACTOR) for l in locs], _i16(m, sq + mu['offset']), _i16(m, sq + ec.H1_PLATOON))
        if _i16(m, sq + 0x4E) != -1:
            raise SystemExit('%s/%s has a squad to fall back to: not handled' % (en, sn))
        struct.pack_into('<h', m.data, sq + ec.H1_ACTOR, idx)
        for l in locs:
            struct.pack_into('<h', m.data, l + ec.H1_LOC_ACTOR, -1)
        struct.pack_into('<h', m.data, sq + mu['offset'], HT1_NO_UPGRADE)
        # the level script orders the beach's platoons about ((ai_defend ..) / (ai_retreat beach_lz/camp_toon)
        # ten seconds after the landing once fewer than two of the camp live). By the data neither order moves
        # these two squads (no squad to fall back to), but outside the platoons no order reaches them at all
        struct.pack_into('<h', m.data, sq + ec.H1_PLATOON, -1)
        rep.append({'tag': 'scnr %s/%s' % (en, sn), 'field': 'actor variant; its locations\' own variants; Major Upgrade; platoon', 'old': list(was),
                    'new': [_leaf(want), [-1] * len(locs), HT1_NO_UPGRADE, -1],
                    'note': 'TEST heat1: one Elite, no promotion; at %s' % ', '.join('(%.1f, %.1f, %.1f)' % struct.unpack_from('<fff', m.data, l) for l in locs)})
    if seen != set(HT1_KEEP):
        raise SystemExit('squads not found: %s' % sorted(set(HT1_KEEP) - seen))

    # ---- the firing data, on the variant and on the one it could be promoted into ----
    for path, (rate, burst) in HT1_PATTERNS:
        tag(m, 'actv', path)
        for field, v in zip(HT1_PATTERN_FIELDS, (rate,) + burst):
            F.put('actv', path, field, None, value=v, note='TEST heat1: the pattern')
        for field in HT1_ONES:
            F.put('actv', path, field, None, value=1.0, note='TEST heat1: no other pattern for a new target, moving or berserk')
        for field, v in HT1_FIXED:
            F.put('actv', path, field, None, value=v, note='aid: fires within 6 wu only, does not strike, cannot die')

    # ---- the Elites stay where they stand ----
    before = hr.move_speeds(m, HT1_ANTR, HT1_GAME)
    got = hr.scale_move_speed(m, HT1_ANTR, HT1_MOVE, HT1_GAME)
    if not got.get('ok') or got.get('skip'):
        raise SystemExit('root motion of %s: %s' % (HT1_ANTR, got))
    after = hr.move_speeds(m, HT1_ANTR, HT1_GAME)
    rep.append({'tag': 'antr ' + _leaf(HT1_ANTR), 'field': 'root motion of the %d move animations, x%s (run, wu a second)' % (got['animations'], HT1_MOVE),
                'old': [round(v, 3) for _n, v in before], 'new': [round(v, 4) for _n, v in after], 'note': 'aid: an Elite stays where it stands'})

    # ---- the player's god shield ----
    coll = tag(m, 'coll', HT1_COLL)
    was = [round(_f32(m, coll + off), 3) for off, _v in HT1_GOD]
    for off, v in HT1_GOD:
        struct.pack_into('<f', m.data, coll + off, v)
    aid = ['god shield: cyborg collision model body / shield / leak / stun / recharge %s -> %s' % (was, [v for _o, v in HT1_GOD])]
    finish_staging(m, work, dst)
    for r in rep:
        if 'no other pattern' in r.get('note', '') or 'fires within' in r.get('note', ''):
            continue
        print('   %-34s %-58s %s -> %s   %s' % (r['tag'], r['field'], r['old'], r['new'], r.get('note', '')))
    print('   ... and %d writes of multipliers and aids on the four variants' % sum(1 for r in rep if 'no other pattern' in r.get('note', '') or 'fires within' in r.get('note', '')))
    for a in aid:
        print('   aid: ' + a)
    chk = check_heat1(dst)
    log({'event': 'staged', 'kind': 'heat1', 'game': HT1_GAME, 'level': 'b30 The Silent Cartographer', 'map': dst,
         'baseline': src, 'writes': rep, 'aids': aid, 'read_back': chk})
    return dst, chk


def check_heat1(dst):
    import enemy_count as ec
    import weapon_rate as wr
    import halo3_reload as hr
    m = open_quiet(dst, HT1_GAME, readonly=True)
    F = Fields(m, HT1_GAME)
    out = {'difficulty table (rate, pause)': {d: [round(x, 3) for x in wr.difficulty_scales(m, HT1_GAME, d)] for d in wr.DIFFICULTIES}}
    for path, _pat in HT1_PATTERNS:
        out[_leaf(path)] = {f: round(F.get('actv', path, f)[0], 3) for f in HT1_PATTERN_FIELDS + HT1_ONES + tuple(f for f, _v in HT1_FIXED)}
    pr = _p('weapons', 'plasma rifle', 'plasma rifle')
    h = wr.heat_of(m, HT1_GAME, pr)
    out['plasma rifle'] = {'heat': None if h is None else {k: round(v, 3) for k, v in h.items()},
                           'back at': round(F.get('weap', pr, 'Heat Recovery Threshold')[0], 3),
                           'rounds a second, ramp': [round(F.get('weap', pr, f, 'Triggers')[0], 3) for f in ('Rounds Per Second', 'Rounds Per Second Max', 'Acceleration Time')]}
    pal, squads = _h1_beach(m)
    mu = registry(HT1_GAME).get('scnr').find('Major Upgrade', 'Squads', 0)
    sq_out = {}
    for en, sn, sq, locs in squads:
        n, i = _i16(m, sq + ec.H1_NORMAL), _i16(m, sq + ec.H1_INSANE)
        if n or i or (en, sn) in HT1_KEEP:
            a = _i16(m, sq + ec.H1_ACTOR)
            sq_out['%s/%s' % (en, sn)] = [_leaf(pal[a]) if 0 <= a < len(pal) else a, [n, i], [_i16(m, l + ec.H1_LOC_ACTOR) for l in locs], _i16(m, sq + mu['offset']), _i16(m, sq + ec.H1_PLATOON)]
    out['squads of the beach that field anybody (variant, counts, location variants, Major Upgrade, platoon)'] = sq_out
    out['run of the Elite, wu a second'] = [round(v, 4) for _n, v in hr.move_speeds(m, HT1_ANTR, HT1_GAME)]
    coll = tag(m, 'coll', HT1_COLL)
    out['player collision model'] = [_f32(m, coll + off) for off, _v in HT1_GOD]
    for k, v in out.items():
        print('   read back %-34s %s' % (k, json.dumps(v)))
    return out


KINDS = {'reach': (stage_reach, 'Halo: Reach, ONI: Sword Base: tests 1, 2, 6, 7d and 8'),
         'package': (stage_package, 'Halo: Reach, The Package, Rally Point Bravo: test 3 (Engineer)'),
         'h4': (stage_h4, 'Halo 4, Requiem: tests 5, 7a and 7c'),
         'h2': (stage_h2, 'Halo 2, Quarantine Zone: tests 7b and 4'),
         'h3': (stage_h3, 'Halo 3, The Covenant: test 6 with the card\'s values'),
         'rof': (stage_rof, 'Halo: Reach, ONI: Sword Base again: tests 2b (countable rates), 8 again, 9'),
         'arena': (stage_arena, 'Halo: Reach, Lone Wolf: test 2c, stations (no allies, enemies that stand still)'),
         'h4b': (stage_h4b, 'Halo 4, Requiem again: test 7c follow-up (does the gun misfire at all)'),
         'lead': (stage_lead, 'Halo: Reach, Lone Wolf again: test 6, lead time on Banshees that fly a fixed line'),
         'wolf': (stage_wolf, 'Halo: Reach, Lone Wolf, third build: tests 2c and 6 (stations in reach; lead time on the enemy\'s side)'),
         'camo3': (stage_camo3, 'Halo 3, Cortana: test A, does the model flag cloak a biped and the Infection Form'),
         'camo2': (stage_camo2, 'Halo 2, Gravemind: test B, does the model flag cloak on its own'),
         'camo2b': (stage_camo2b, 'Halo 2, Gravemind again: a cloak shader lent to the Brute, Jackal and Infection Form models'),
         'camo2c': (stage_camo2c, 'Halo 2, Gravemind, third copy: model flag on an Elite, order bit on Grunts, Brutes and Jackals'),
         'camo2d': (stage_camo2d, 'Halo 2, Gravemind, fourth copy: model flag and order bit together, as the handler writes'),
         'camo2e': (stage_camo2e, 'Halo 2, Gravemind, fifth copy: a blank order with the camo bit beside no order; Infection Forms staged visibly'),
         'camo3b': (stage_camo3b, 'Halo 3, Cortana again: model flag, the character flag, and an untouched control side by side'),
         'walk': (stage_walk, 'Halo: Reach, Lone Wolf, fifth copy: test 6 on the player\'s side, four rifles on Elites that walk a line'),
         'walk2': (stage_walk2, 'Halo: Reach, Lone Wolf, sixth copy: the same lead time under three Deviation Angles, and one rifle at 2.0'),
         'camo2f': (stage_camo2f, 'Halo 2, Gravemind, sixth copy: camo2e with the model flag on the Infection Form'),
         'camo2g': (stage_camo2g, 'Halo 2, Gravemind, seventh copy: camo2f with the Brute model flagged too and the Hyper-Stealth look made stronger'),
         'burst': (stage_burst, 'Halo: Reach, Lone Wolf, seventh copy: Rate Of Fire on a burst weapon, four stations'),
         'burst2': (stage_burst2, 'Halo: Reach, Lone Wolf, eighth copy: decimal Rate Of Fire numbers (0.25, 1, 1.5, 2.5) on the burst weapon'),
         'beam': (stage_beam, 'Halo: Reach, Lone Wolf, ninth copy: the stock Focus Rifle under Rate Of Fire 0, 15, 30 and 7.5 (a beam at half rate)'),
         'pulls': (stage_pulls, 'Halo: Reach, Lone Wolf, tenth copy: the Focus Rifle under 31, 60, 120 and 1000; a Plasma Rifle at a tag rate of 20 under 0, 10, 13 and 30'),
         'table': (stage_table, 'Halo: Reach, Lone Wolf, eleventh copy: the difficulty table\'s Rate of Fire and Burst Separation scales (two difficulties), and whether an enemy\'s weapon overheats'),
         'heat2': (stage_heat2, 'Halo 2, Gravemind, eighth copy: does an enemy\'s weapon overheat, and does the table\'s Rate of Fire scale multiply a written number (three Brutes that stand)'),
         'heat3': (stage_heat3, 'Halo 3, Sierra 117: does an enemy\'s weapon overheat (the first enemy group: a Brute and two Grunts held in place)'),
         'heato': (stage_heato, 'Halo 3: ODST, Tayari Plaza: does an enemy\'s weapon overheat (the Brute Captains of the first Phantom drop, all with the red Plasma Rifle)'),
         'heat4': (stage_heat4, 'Halo 4, Dawn: does an enemy\'s weapon overheat (Legendary); the difficulty table\'s scales (Heroic)'),
         'heat4b': (stage_heat4b, 'Halo 4, Dawn again: does an enemy\'s weapon overheat (the held trigger in every element of the row)'),
         'heat1': (stage_heat1, 'Halo 1, The Silent Cartographer: does an enemy\'s weapon overheat (a Plasma Rifle Elite); the difficulty table\'s scales (a Needler Elite)')}


def observe(argv):
    """--observe KIND "test" "what the user reported" ["reading"]"""
    kind, test, seen = argv[0], argv[1], argv[2]
    rec = log({'event': 'observed', 'kind': kind, 'test': test, 'measured': seen,
               'reading': argv[3] if len(argv) > 3 else '', 'condition': 'user observation in game'})
    print('logged:', json.dumps(rec, ensure_ascii=False))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--list' in sys.argv:
        for k, (_f, text) in KINDS.items():
            print('%-8s %s' % (k, text))
        return
    if '--observe' in sys.argv:
        return observe(args)
    for k in args or list(KINDS):
        if k not in KINDS:
            raise SystemExit('unknown kind %r (have: %s)' % (k, ', '.join(KINDS)))
        dst, _chk = KINDS[k][0](check='--check' in sys.argv)
        print('staged:', dst)


if __name__ == '__main__':
    main()
