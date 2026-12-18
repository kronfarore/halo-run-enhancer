r"""Halo 3 INCURSION behaviour test A (INCURSION_ALL_GAMES.md §5 Phase 2 steps 1-2; user, 2026-12-18:
'Restore and let's continue' after Halo 2's tests A-C): Sierra 117 (010_jungle) built from the H3
Editing Kit with every enemy species it lacks resident, the hostile squads nearest the start dealt
those species with their faction's team, the Marines nearest the start turned into allies of other
species (team Human) and hostile Marines (Betrayal's team).

    python h3_incursion_test.py kit        # dry run: what the kit pass would add
    python h3_incursion_test.py build      # kit pass, build, kit put back; airborne fix; layout
    python h3_incursion_test.py layout [b] # test A's (B's) layout from the untouched build (no rebuild)
    python h3_incursion_test.py report     # what the built test map holds
    sprint_toolkit\h3_incursion_test.cmd deploy | restore

STEP 1 -- KIT RESIDENCY ON ONE LEVEL (the census: Sierra 117 fields no Flood, no Sentinel, no Hunter,
no Drone, and carries the Elites only in its cache): the 010 kit scenario gets
  * every CHARACTERS entry it lacks in its character palette, and their indices in the designer zone
    `dz_enhancer`'s character list (every one of the level's 25 zone sets loads dz_enhancer) -- the
    route that put the weapons in every zone set (110, 2026-10-31); the units come in as the
    characters' dependencies;
  * an AIRBORNE COPY of every ground firing position (odst_fpos_airborne.ZonePlan: +3.0 wu, each
    area's run rebuilt, the 2048-per-zone cap -> an even share; 010: 4,960 copies, zn_dam capped).
tool re-analyses firing positions and snaps the copies back onto the ground (ODST D0), so after the
build `fix_airborne` makes them airborne again in the cache map -- Halo 3's own airborne marker:
BSP / sector -1, flags 0 (measured on the 010 baseline: 9-62 per zone carry exactly that). The kit
scenario and the kit's own 010 .map are put back byte-identical (backup on E:). No other level is
rebuilt; no Halo 3 port session uses the kit today (kit_lock has no 'h3' entry -- add one if that
changes).

STEP 2 -- TEST BOOT A (the test rules: everything at the start, god shield, the cheat, run x2):
the hostile on-foot squads nearest the first player start get one GROUP each, in turn, every
fire-team and starting location of the squad; the team is WRITTEN on the squad:

  Flood combat     Human / Elite / Brute forms, kept weapons (taught)   team Flood (4)
  Sentinels        aggressor + major (their own beam)                    team Sentinel (5)
  Elites           minor / major / spec-ops / spec-ops commander, kept   team Prophet (7) -- the
                   weapons (taught)                                       Brutes' side: hostile
  Flood pure       stalker / ranged / tank                               team Flood (4)
  Hunters, Drones  Hunter + Drones (kept weapons, taught)                team Prophet (7)
  native           the level's own Brutes / Grunts / Jackals: something for everyone to fight
  Flood infection  infection forms x4 + carriers (after the native squad: corpses)   team Flood (4)

The friendly Marine squads nearest the start: the first becomes ALLIES of other species (Flood
combat Elite, Sentinel, Elite, Brute; team Human 2 -- the faction skulls' 'allies keep the Human
team'), the second HOSTILE Marines (team Heretic 6 = Halo 3's Betrayal team).

Flyers: no Halo 3 character has ODST's 'Only Use Aerial Firing Positions' bit, so the Sentinels
and Drones get the airborne copies beside the ground positions (Halo 2 test C: its Sentinels flew
with exactly that) and the sentinel_gun row's ODST v4 range (20, combat 6-14).
The cheat is the SMG (x1000, lower bound = upper; no 010 squad holds one -- ODST's lesson: Carbines
taught to Elites one-shot everyone), on the player's starting profiles only. Classic or remastered
graphics both fine (a rebuilt H3 map).

TEST A RESULT (user, 2026-12-18): every species at the start spawned; the allied Flood Elite and
Elite did not move with the group, the allied Sentinel stopped after a moment; the hostile Marine
squad never came (sq_jw_marines is placed ONLY by the jungle-walk insertion script); Flood combat
forms, then Sentinels STUCK ON THE GROUND but firing; the grunt camp held pure forms, carriers, an
Elite (and the level's Grunts, Jackal snipers, a Brute). The starting-profile cheat arrived
inconsistently -- user: use the enhancer mark.

TEST B (`layout b`, same build): the cheat SMG PLACED at enhancer_marker1/2 (the patcher's
_apply_spawn_weapons_h3), no profile write; the Sentinel characters get Movement Flags bit 15
(ODST's 'Only Use Aerial Firing Positions': Halo 3's plugin names no bit 15, but ODST's Sentinel
is Halo 3's byte for byte -- does Halo 3's engine honour it?); hostile Marines (Heretic) take a
HOSTILE squad near the start (Insurrection's real case); the groups not yet met come first:

  Sentinels (bit 15) / hostile Marines / Elites / Hunter + Drones / native / Flood infection +
  carriers / Flood combat; allies at the start as in A (Flood Elite, Elite, Brute, Sentinel --
  watch whether they follow once the group moves).
"""
import argparse
import contextlib
import datetime
import io
import json
import math
import os
import shutil
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import h3_loosetag as H                     # noqa: E402
import odst_fpos_airborne as F              # noqa: E402

BS = chr(92)
GAME = 'Halo 3'
LEVEL = '010_jungle'
EK = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'H3EK')
SCENARIO = os.path.join(EK, 'tags', 'levels', 'solo', LEVEL, LEVEL + '.scenario')
#: Halo 3's MASTER AI RESOURCE (the scenario's 'scenario resources' > 'ai resources'): tool builds the
#: AI data -- character palette, squads, zones and their firing positions -- from it, as Halo 2's tool
#: does from its master AI resource. First build (2026-12-18) wrote the scenario only and died on
#: '#17 is not a valid character_palette_block index in [#0, #17)' (dz_enhancer's list vs the
#: resource's 17-entry palette). Every AI edit goes into BOTH, identically.
AI_RESOURCE = os.path.join(EK, 'tags', 'levels', 'solo', LEVEL, 'ai_resources', LEVEL + '_master.scenario_ai_resource')
KIT_MAP = os.path.join(EK, 'maps', LEVEL + '.map')
TEST_DIR = os.path.join(EK, 'maps', 'incursion_test')
BUILT = os.path.join(TEST_DIR, LEVEL + '.map.built')     # tool's build, copies made airborne
LIVE_MAPS = os.path.join(os.path.dirname(ROOT), 'halo3', 'maps')
TEST_MAP = os.path.join(LIVE_MAPS, LEVEL + '_incursion_test.map')
BACKUP_ROOT = os.path.join('E:' + os.sep, 'HaloBackups', 'h3_incursion_test')
REPORT = os.path.join(HERE, 'reports', 'h3_incursion_test.jsonl')
PLUGIN = os.path.join(r'E:\Assembly-1-2023-11-29-1702446457\Plugins', 'Halo3MCC', 'char.xml')
DZ = 'dz_enhancer'
C = 'objects' + BS + 'characters' + BS
W = 'objects' + BS + 'weapons' + BS


def _c(folder, leaf=None):
    return C + folder + BS + 'ai' + BS + (leaf or folder)


def _w(p):
    return W + p.replace('/', BS)


FC_HUMAN = _c('floodcombat_human', 'flood_combat_human')
FC_ELITE, FC_BRUTE = _c('floodcombat_elite'), _c('floodcombat_brute')
SENTINEL, SENTINEL_MAJOR = _c('sentinel_aggressor'), _c('sentinel_aggressor', 'sentinel_aggressor_major')
ELITE = _c('elite')
STALKER, RANGED = _c('flood_stalker', 'flood_pureform_stalker'), _c('flood_ranged', 'flood_pureform_ranged')
TANK = _c('flood_tank', 'flood_pureform_tank')
HUNTER, BUGGER, BUGGER_MAJOR = _c('hunter'), _c('bugger'), _c('bugger', 'bugger_major')
INFECTION, CARRIER = _c('flood_infection'), _c('floodcarrier', 'flood_carrier')
BRUTE = _c('brute')
MARINE = _c('marine')

#: every kit enemy character the test may field (the kit pass adds the ones 010 lacks)
CHARACTERS = (FC_HUMAN, FC_ELITE, FC_BRUTE, SENTINEL, SENTINEL_MAJOR, ELITE, _c('elite', 'elite_major'),
              _c('elite', 'elite_specops'), _c('elite', 'elite_specops_commander'), STALKER, RANGED,
              TANK, HUNTER, BUGGER, BUGGER_MAJOR, INFECTION, CARRIER, BRUTE)

HUMAN, FLOOD, SENTINEL_T, HERETIC, PROPHET = 2, 4, 5, 6, 7
TEAM_NAME = {0: 'own', 2: 'Human', 3: 'Covenant', 4: 'Flood', 5: 'Sentinel', 6: 'Heretic', 7: 'Prophet'}
KEEP = 'keep'
#: group -> (team or None = kept, [(label, character, weapon: KEEP / None = unarmed, count x)])
GROUPS = (
    ('Flood combat', FLOOD, (('combat Human', FC_HUMAN, KEEP, 1), ('combat Elite', FC_ELITE, KEEP, 1),
                             ('combat Brute', FC_BRUTE, KEEP, 1))),
    ('Sentinels', SENTINEL_T, (('Sentinel', SENTINEL, None, 1), ('Sentinel major', SENTINEL_MAJOR, None, 1))),
    ('Elites', PROPHET, (('Elite', ELITE, KEEP, 1), ('Elite major', _c('elite', 'elite_major'), KEEP, 1),
                         ('Elite spec-ops', _c('elite', 'elite_specops'), KEEP, 1),
                         ('Elite spec-ops commander', _c('elite', 'elite_specops_commander'), KEEP, 1))),
    ('Flood pure', FLOOD, (('pure stalker', STALKER, None, 1), ('pure ranged', RANGED, None, 1),
                           ('pure tank', TANK, None, 1))),
    ('Hunters + Drones', PROPHET, (('Hunter', HUNTER, None, 1), ('Drone', BUGGER, KEEP, 1),
                                   ('Drone major', BUGGER_MAJOR, KEEP, 1))),
    ('native', None, ()),
    ('Flood infection', FLOOD, (('infection x4', INFECTION, None, 4), ('carrier', CARRIER, None, 1))),
)
GROUPS_B = (
    GROUPS[1],                                                        # Sentinels (bit 15)
    ('hostile Marines', HERETIC, (('hostile Marine', MARINE, KEEP, 1),)),
    GROUPS[2],                                                        # Elites (Prophet)
    GROUPS[4],                                                        # Hunter + Drones
    ('native', None, ()),
    GROUPS[6],                                                        # infection + carriers
    GROUPS[0],                                                        # Flood combat
)
#: the friendly Marine squads nearest the start, in order
MARINE_GROUPS = (
    ('allies of other species', HUMAN, (('allied Flood combat Elite', FC_ELITE, KEEP, 1),
                                        ('allied Sentinel', SENTINEL, None, 1),
                                        ('allied Elite', ELITE, KEEP, 1),
                                        ('allied Brute', BRUTE, KEEP, 1))),
    ('hostile Marines', HERETIC, (('hostile Marine', MARINE, KEEP, 1),)),
)
#: the cheat on a weapon no 010 squad holds (held: Carbine, Magnum, AR, Spiker, Brute Shot, ...)
MARINE_GROUPS_B = MARINE_GROUPS[:1]
LAYOUTS = {'a': (GROUPS, MARINE_GROUPS), 'b': (GROUPS_B, MARINE_GROUPS_B)}
AERIAL_ONLY_BIT = 15
CHEAT_WEAPON = _w('rifle/smg/smg')
CHEAT_DAMAGE = _w('rifle/smg/damage_effects/smg_bullet')
#: starting profiles that are the PLAYER's (010's Marine profiles must not get the cheat)
PLAYER_PROFILE_WORDS = ('chief', 'dervish')
SENTINEL_GUN = _w('support_low/sentinel_gun/sentinel_gun')
SENTINEL_RANGES = {'Maximum Firing Range': 20.0, 'Minimum Firing Range': 1.0,
                   'Normal Combat Range': 6.0, 'Normal Combat Range Max': 14.0,
                   'Timid Combat Range': 8.0, 'Timid Combat Range Max': 16.0,
                   'Aggressive Combat Range': 4.0, 'Aggressive Combat Range Max': 12.0}

#: MCC Halo 3 cache layout (measured on the 010 baseline, 2026-12-18): scnr zones +0x390 (0x40),
#: firing positions +0x28 (0x28: position +0, flags +0x10, area +0x14, BSP / sector +0x18 / +0x1A),
#: areas +0x34 (0x6C; run start / count +0x38 / +0x3A)
ZONES, ZONE_ES, Z_FP, Z_AR, FP_ES, AR_ES, AR_RUN = 0x390, 0x40, 0x28, 0x34, 0x28, 0x6C, 0x38
FP_FLAGS, FP_AREA, FP_BSP = 0x10, 0x14, 0x18
H3_AIR_FLAGS = 0
#: squads / fire-teams / starting locations (h3_enemy_weapons, h3_armed_test)
FT_COUNT, FT_VEH, LOC_POS, LOC_VEH = 0x4, 0x12, 0x8, 0x30


def editors_running():
    import odst_dz_enhancer as D
    return D.editors_running()


# ---------------------------------------------------------------- step 1: the kit

def kit_plan(tag):
    r = tag.root
    pal = r['character palette']
    have = [e.subs['reference'].ref()[1].lower() for e in pal]
    add = [c for c in CHARACTERS if c.lower() not in have]
    names = [z.subs['name'].text() for z in r['designer zones']]
    if DZ not in names:
        raise SystemExit('%s: no designer zone %s' % (LEVEL, DZ))
    di = names.index(DZ)
    unloaded = [z.subs['name'].text() for z in r['zone sets'] if not z.get('required designer zones') >> di & 1]
    plans = [F.ZonePlan(z) for z in r['zones']]
    return add, di, unloaded, plans


def _same_ai(a, b):
    """The scenario and the master AI resource hold the same character palette and zone names. Their
    FIRING POSITIONS differ on 010 (24-93 records per zone: positions moved -- one was saved later),
    so each gets its own copies; the post-build fix works on whatever tool built."""
    pa = [e.subs['reference'].ref()[1].lower() for e in a.root['character palette']]
    pb = [e.subs['reference'].ref()[1].lower() for e in b.root['character palette']]
    return pa == pb and [z.get('name') for z in a.root['zones']] == [z.get('name') for z in b.root['zones']]


def kit_apply(tag, add, di, plans, res=None):
    """Characters into the palette (+ dz_enhancer), airborne copies into the zones -- in the
    scenario and, the same, in the master AI resource `res`."""
    if res is not None and not _same_ai(tag, res):
        raise SystemExit('the scenario and the master AI resource differ (palette or zones) -- nothing written')
    for t in (tag,) + ((res,) if res is not None else ()):
        pal = t.root['character palette']
        for c in add:
            e = pal.append_copy(pal[0])
            e.set_ref('reference', 'char', c)
    dzc = tag.root['designer zones'][di].subs['character']
    n0 = len(tag.root['character palette']) - len(add)
    for k in range(len(add)):
        dzc.append_new().set('palette index', n0 + k)
    copies = sum(p.apply() for p in plans)
    if res is not None:
        rplans = [F.ZonePlan(z) for z in res.root['zones']]
        print('   master AI resource: %d airborne copies' % sum(p.apply() for p in rplans))
    for t in (tag,) + ((res,) if res is not None else ()):
        bad = F.check_runs(t)
        if bad:
            raise SystemExit('area runs wrong after the copies, nothing written:\n  ' + '\n  '.join(bad[:20]))
    if res is not None and not _same_ai(tag, res):
        raise SystemExit('scenario and resource differ after the edit -- nothing written')
    return copies


def kit_report(add, unloaded, plans):
    print('%s kit scenario: %s' % (LEVEL, SCENARIO))
    print('   characters to add (palette + %s): %d' % (DZ, len(add)))
    for c in add:
        print('      + %s' % c)
    print('   %s loaded by every zone set: %s' % (DZ, 'yes' if not unloaded else 'NO: ' + ', '.join(unloaded)))
    tot = 0
    for p in plans:
        tot += len(p.copies)
        print('   zone %-18s %5d positions, %5d ground -> %4d airborne copies%s'
              % (p.name, p.before, len(p.ground), len(p.copies), ('  (%s)' % p.skip) if p.skip else
                 '  CAPPED' if len(p.copies) < len(p.ground) else ''))
    print('   airborne copies: %d' % tot)


def build():
    import h3_build_map
    busy = editors_running()
    if busy:
        raise SystemExit('Kit programs running (%s): close them first.' % ', '.join(busy))
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    keep = os.path.join(BACKUP_ROOT, stamp)
    os.makedirs(keep, exist_ok=True)
    saved = {}
    for f in (SCENARIO, AI_RESOURCE, KIT_MAP):
        if os.path.exists(f):
            saved[f] = os.path.join(keep, os.path.basename(f))
            shutil.copy2(f, saved[f])
    print('kit backup: %s' % keep)
    ok = False
    try:
        tag, res = H.LooseTag(SCENARIO), H.LooseTag(AI_RESOURCE)
        add, di, unloaded, plans = kit_plan(tag)
        kit_report(add, unloaded, plans)
        if unloaded:
            raise SystemExit('%s is not loaded by every zone set -- tick it first' % DZ)
        n = kit_apply(tag, add, di, plans, res)
        tag.save(SCENARIO)
        res.save(AI_RESOURCE)
        print('   written: %d characters, %d airborne copies' % (len(add), n))
        t0 = time.time()
        out = h3_build_map.build(LEVEL, os.path.join(keep, 'build.log'))
        print('   built in %.0f s' % (time.time() - t0))
        os.makedirs(TEST_DIR, exist_ok=True)
        shutil.copy2(out, BUILT + '.raw')
        ok = True
    finally:
        for f, k in saved.items():
            shutil.copy2(k, f)
        print('   kit restored (scenario, master AI resource, the kit\'s own %s.map) from %s' % (LEVEL, keep))
    if ok:
        fixed, had, snapped = fix_airborne(BUILT + '.raw', BUILT)
        print('   airborne fix: %d copies made airborne, %d already were, %d had no twin found' % (fixed, had, snapped))
        check_built(BUILT)
        relayout()


# ---------------------------------------------------------------- after the build

def _open(path, readonly=False):
    import halo_patch as hp
    with contextlib.redirect_stdout(io.StringIO()):
        return hp, hp.open_map(path, GAME, readonly=readonly)


def _zones(m, hp):
    s = hp._scnr_base(m)
    zb, n = hp._block_base(m, s + ZONES), m.i32(s + ZONES)
    return [zb + i * ZONE_ES for i in range(n)] if zb else []


def fix_airborne_map(m, hp):
    """In each area run, a position exactly F.LIFT above a ground position (sector >= 0) of the
    same run is one of our copies: BSP / sector -1, flags 0 (Halo 3's own airborne points).
    In place on an open map (h3_ship_map runs it on every shipped level: a no-op without copies).
    Returns (made airborne, already airborne)."""
    fixed = had = 0
    for z in _zones(m, hp):
        n, fb = m.i32(z + Z_FP), hp._block_base(m, z + Z_FP)
        na, ab = m.i32(z + Z_AR), hp._block_base(m, z + Z_AR)
        for a in range(na):
            st, c = struct.unpack_from('<hh', m.data, ab + a * AR_ES + AR_RUN)
            if c <= 0 or st < 0 or st + c > n:
                continue
            recs = []
            for i in range(st, st + c):
                f = fb + i * FP_ES
                x, y, zz = struct.unpack_from('<3f', m.data, f)
                recs.append((f, round(x, 3), round(y, 3), round(zz, 3),
                             struct.unpack_from('<hh', m.data, f + FP_BSP)))
            ground = {(x, y, round(zz + F.LIFT, 3)) for f, x, y, zz, bs in recs if bs[1] >= 0}
            for f, x, y, zz, bs in recs:
                if (x, y, zz) not in ground:
                    continue
                if bs == (-1, -1):
                    had += 1
                    continue
                struct.pack_into('<H', m.data, f + FP_FLAGS, H3_AIR_FLAGS)
                struct.pack_into('<hh', m.data, f + FP_BSP, -1, -1)
                fixed += 1
    return fixed, had


def fix_airborne(src, out):
    hp, m = _open(src)
    fixed, had = fix_airborne_map(m, hp)
    m.save(out)
    return fixed, had, 0


def zone_counts(m, hp):
    rows = []
    for z in _zones(m, hp):
        n, fb = m.i32(z + Z_FP), hp._block_base(m, z + Z_FP)
        na, ab = m.i32(z + Z_AR), hp._block_base(m, z + Z_AR)
        area = [struct.unpack_from('<h', m.data, fb + i * FP_ES + FP_AREA)[0] for i in range(n)]
        air = sum(1 for i in range(n) if struct.unpack_from('<hh', m.data, fb + i * FP_ES + FP_BSP) == (-1, -1))
        bad = 0
        for a in range(na):
            st, c = struct.unpack_from('<hh', m.data, ab + a * AR_ES + AR_RUN)
            if area.count(a) != c or any(area[k] != a for k in range(max(st, 0), min(st + c, n))):
                bad += 1
        rows.append((bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1'), n, air, na, bad))
    return rows


def check_built(path):
    """Every CHARACTERS tag and its unit in the built map; zone positions / airborne / bad runs."""
    hp, m = _open(path, readonly=True)
    names = {(t.get('class'), str(t.get('name') or '').lower()) for t in m.tags}
    missing = [c for c in CHARACTERS if ('char', c.lower()) not in names]
    print('   built map: %d of %d test characters present%s' % (
        len(CHARACTERS) - len(missing), len(CHARACTERS), '' if not missing else ' -- MISSING ' + ', '.join(missing)))
    for nm, n, air, na, bad in zone_counts(m, hp):
        print('   zone %-18s %5d positions, %5d airborne, %3d areas, bad runs %d' % (nm, n, air, na, bad))
    return not missing


# ---------------------------------------------------------------- step 2: the layout

def _i16(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def relayout(test='a'):
    if not os.path.exists(BUILT):
        raise SystemExit('no untouched build -- run build')
    shutil.copy2(BUILT, TEST_MAP)
    layout(TEST_MAP, test)


def layout(path, test='a'):
    import enemy_count as ec
    import h3_enemy_weapons as ew
    import h3_armed_test as A
    hp, m = _open(path)
    ew.bind(GAME, m, hp)
    base = hp._scnr_base(m)
    p0 = struct.unpack_from('<fff', m.data, m.follow_all(base, [A.PSTART], [A.PSTART_ES], 'all')[0])
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ids = [m.u32(e + ew.CPAL_ID) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    cnames = [(hp._tag_name_by_id(m, i) or '').lower() if i != 0xFFFFFFFF else '' for i in ids]
    friends, char_team = hp._player_friends(m, GAME, cnames, ids)
    bound = set(ec.h3_script_refs(m, ec._tree(m, GAME), GAME)['bound'])
    report = ['%s from %s' % (os.path.basename(path), BUILT)]

    def pal(name):
        return next((i for i, n in enumerate(cnames) if n == name.lower()), None)

    def resolve(groups):
        out = []
        for gname, team, cases in groups:
            ok = []
            for label, ch, wp, mult in cases:
                ci = pal(ch)
                if ci is None:
                    report.append('  SKIP %s: not in the character palette' % label)
                    continue
                ok.append((label, ci, wp, mult))
            if cases and not ok:
                report.append('  SKIP group %s' % gname)
                continue
            out.append((gname, team, ok))
        return out

    hostile, friendly = [], []
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        if name.lower() in bound:
            continue
        fts = m.follow_all(sq, [ew.FT], [ew.FT_ES], 'all')
        if not fts or any(_i16(m, ft + FT_VEH) >= 0 for ft in fts):
            continue
        locs = {ft: m.follow_all(ft, [ew.LOCS], [ew.LOC_ES], 'all') for ft in fts}
        allloc = [l for ls in locs.values() for l in ls]
        if not allloc or any(_i16(m, l + LOC_VEH) >= 0 for l in allloc):
            continue
        chars = {c for c in [_i16(m, ft + ew.FT_CHAR) for ft in fts] + [_i16(m, l + ew.LOC_CHAR) for l in allloc]
                 if 0 <= c < len(cnames)}
        if not chars:
            continue
        types = {ew.enemy_of(cnames[c]) for c in chars}
        if None in types or any(ec._is_boss(cnames[c]) or 'chieftain' in cnames[c] for c in chars):
            continue                                     # story characters, bosses, Hunters ...
        steam = _i16(m, sq + ew.SQ_TEAM)
        c0 = min(chars)
        team = steam if steam > 0 else (char_team[c0] if c0 < len(char_team) else None)
        d = min(math.dist(p0, struct.unpack_from('<fff', m.data, l + LOC_POS)) for l in allloc)
        entry = (d, name, sq, fts, locs)
        if team in friends:
            if types == {'Marine'}:
                friendly.append(entry)
        elif 'Marine' not in types:
            hostile.append(entry)

    want = {}                                            # enemy type -> weapons to teach
    flyers = []

    def deal(entry, gname, team, cases):
        d, name, sq, fts, locs = entry
        if team is not None:
            struct.pack_into('<h', m.data, sq + ew.SQ_TEAM, team)
        got, k = [], 0
        for ft in fts:
            ft_w = _i16(m, ft + ew.FT_WEAP)
            first = None
            for l in locs[ft] or [None]:
                label, ci, wp, mult = cases[k % len(cases)]
                k += 1
                if first is None:
                    first = (ci, wp, mult)
                if l is None:
                    continue
                w = _i16(m, l + ew.LOC_WEAP)
                w = w if w >= 0 else ft_w
                wi = w if wp == KEEP else -1
                struct.pack_into('<hhh', m.data, l + ew.LOC_CHAR, ci, wi, -1)
                struct.pack_into('<I', m.data, l + ew.LOC_VARIANT, 0)
                if wp == KEEP and 0 <= wi < len(wnames):
                    want.setdefault(ew.enemy_of(cnames[ci]), set()).add(wnames[wi])
                got.append(label + ('' if wp != KEEP or wi < 0 else ' + ' + wnames[wi].rsplit(BS, 1)[-1]))
            ci, wp, mult = first
            struct.pack_into('<hhh', m.data, ft + ew.FT_CHAR, ci, ft_w if wp == KEEP else -1, -1)
            if mult != 1:
                struct.pack_into('<h', m.data, ft + FT_COUNT, max(1, _i16(m, ft + FT_COUNT) * mult))
            if wp == KEEP and ft_w >= 0:
                want.setdefault(ew.enemy_of(cnames[ci]), set()).add(wnames[ft_w])
            if cnames[ci] in (SENTINEL.lower(), SENTINEL_MAJOR.lower(), BUGGER.lower(), BUGGER_MAJOR.lower()):
                flyers.append(name)
        report.append('  %-30s %5.0f wu  %-16s team %-9s %s' % (
            name, d, gname, TEAM_NAME.get(team, 'kept') if team is not None else 'kept',
            ', '.join(got) if got else '(kept as shipped)'))
        return {'squad': name, 'distance': round(d), 'group': gname, 'team': team, 'units': got}

    rows = []
    report.append('hostile squads, nearest the start first:')
    groups, marine_groups = LAYOUTS[test]
    plan = resolve(groups)
    for i, entry in enumerate(sorted(hostile, key=lambda x: x[0])[:len(plan)]):
        gname, team, cases = plan[i]
        if not cases:
            report.append('  %-30s %5.0f wu  native (kept)' % (entry[1], entry[0]))
            rows.append({'squad': entry[1], 'group': 'native'})
            continue
        rows.append(deal(entry, gname, team, cases))
    report.append('friendly Marine squads, nearest first:')
    mplan = resolve(marine_groups)
    for i, entry in enumerate(sorted(friendly, key=lambda x: x[0])[:len(mplan)]):
        gname, team, cases = mplan[i]
        rows.append(deal(entry, gname, team, cases))

    graphs = ew.Graphs(m, hp)
    teach = {}
    for enemy, ws in want.items():
        if enemy is None:
            continue
        for wp in ws:
            wi = ew.weapon_info(m, wp)
            if wi and not graphs.allows(enemy, wi['class'], wi['name']):
                teach.setdefault(enemy, set()).add(wp)
    taught, trows = ew.teach(m, hp, graphs, {e: sorted(w) for e, w in teach.items()})
    for r in trows:
        report.append('teach: %s %s %s' % (r['tag'], r['field'], r.get('new') or r.get('reason')))
    sentinel_range(m, hp, ew, report)
    god_and_cheat(m, hp, A, report, marker=(test != 'a'))
    if test != 'a':
        aerial_only(m, report)
    if flyers:
        report.append('flyers (airborne copies beside the ground positions): ' + ', '.join(sorted(set(flyers))))
    m.save(path)
    print('\n'.join(report))
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'a') as f:
        f.write(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M'), 'level': LEVEL, 'test': test, 'map': path,
                            'bytes': os.path.getsize(path), 'squads': rows,
                            'condition': 'built test map, before the boot'}) + '\n')


def aerial_only(m, report):
    """Movement Flags bit AERIAL_ONLY_BIT on every Sentinel aggressor character (plugin field
    'Movement Flags', Movement Properties +0x0 -- the same place in the Halo3MCC and ODSTMCC plugins)."""
    import halo_map as hm
    import halo_patch as hp
    plug = hm.Plugin(PLUGIN)
    f = next(x for x in plug.fields if x['name'] == 'Movement Flags')
    for path in (SENTINEL, SENTINEL_MAJOR):
        t = dict(m.find_tags('char', path)).get(path)
        if t is None or m.i32(t + f['block_offsets'][0]) <= 0:
            report.append('aerial-only: %s has no Movement Properties -- unchanged' % path.rsplit(BS, 1)[-1])
            continue
        b = hp._block_base(m, t + f['block_offsets'][0]) + f['offset']
        old = m.u32(b)
        struct.pack_into('<I', m.data, b, old | (1 << AERIAL_ONLY_BIT))
        report.append('%s Movement Flags %#x -> %#x (bit %d: ODST\'s Only Use Aerial Firing Positions)'
                      % (path.rsplit(BS, 1)[-1], old, m.u32(b), AERIAL_ONLY_BIT))


def god_and_cheat(m, hp, A, report, marker=False):
    """h3_armed_test's god shield and run x2; the cheat on CHEAT_WEAPON -- placed at each player's
    enhancer_marker (`marker`, user 2026-12-18: the profile route arrived inconsistently), else as
    the secondary of the player's profiles."""
    for _n, t in m.find_tags('hlmt', C + 'masterchief' + BS + 'masterchief'):
        for e in m.follow_all(t, [A.HLMT_DAMAGE], [A.HLMT_DAMAGE_ES], 'all')[:1]:
            for off, v in A.GOD:
                struct.pack_into('<f', m.data, e + off, v)
            report.append('god shield: masterchief body + shield 1e6, no shield stun')
    import ai_firing_profile as AF
    jpt = AF._plugins()(GAME).get('jpt!')
    leaf = CHEAT_DAMAGE.rsplit(BS, 1)[-1]
    for _n, t in m.find_tags('jpt!', CHEAT_DAMAGE):
        f = {k: jpt.find(k, None, 0) for k in A.CHEAT_DAMAGE_FIELDS + ('Damage Lower Bound',)}
        if any(v is None or v['block_offsets'] for v in f.values()):
            report.append('cheat: %s fields not found -- NO CHEAT' % leaf)
            continue
        for k in A.CHEAT_DAMAGE_FIELDS:
            o = t + f[k]['offset']
            struct.pack_into('<f', m.data, o, struct.unpack_from('<f', m.data, o)[0] * 1000.0)
        hi = struct.unpack_from('<f', m.data, t + f['Damage Upper Bound']['offset'])[0]
        struct.pack_into('<f', m.data, t + f['Damage Lower Bound']['offset'], hi)
        report.append('cheat: %s damage x1000, lower bound = upper = %.4g' % (leaf, hi))
    if marker:
        import ai_firing_profile as AFP          # the weap plugin: the magazine the drop carries
        rows = hp._apply_spawn_weapons_h3(m, GAME, {'groups': [[CHEAT_WEAPON], [CHEAT_WEAPON]]},
                                          AFP._plugins()(GAME))
        for r in rows:
            report.append('cheat placed: %s %s %s' % ('ok' if r.get('ok') else 'FAIL', r.get('field', ''),
                                                      r.get('new') or r.get('reason') or r.get('where') or ''))
        ref = None
    else:
        ref = hp._h3_tag_datum(m, 'weap', CHEAT_WEAPON)
    names = []
    for pr in m.follow_all(hp._scnr_base(m), [A.PROFILES], [A.PROFILE_ES], 'all'):
        nm = bytes(m.data[pr:pr + 32]).split(b'\0')[0].decode('latin-1')
        if ref is None or hp._profile_is_empty(m, pr, GAME) or not any(w in nm.lower() for w in PLAYER_PROFILE_WORDS):
            continue
        hp._write_starting_weapon(m, pr, 'secondary', ref, -1, -1, GAME)
        names.append(nm)
    if not marker:
        report.append('cheat: %s as the secondary of %s' % (CHEAT_WEAPON.rsplit(BS, 1)[-1], ', '.join(names) or 'NO PROFILE'))
    for _n, t in m.find_tags('matg', 'globals' + BS + 'globals'):
        for e in m.follow_all(t, [A.MATG_PLAYER], [A.MATG_PLAYER_ES], 'all'):
            for off in A.SPEED_FIELDS:
                struct.pack_into('<f', m.data, e + off, struct.unpack_from('<f', m.data, e + off)[0] * 2.0)
            report.append('player run / sneak x2 (run forward now %.3g)' % struct.unpack_from('<f', m.data, e + 4)[0])


def sentinel_range(m, hp, ew, report):
    import halo_map as hm
    plug = hm.Plugin(PLUGIN)
    fields = {f['name']: f for f in plug.fields if f['block_chain'] == ['Weapons Properties']}
    g = dict(m.find_tags('char', 'ai' + BS + 'generic')).get('ai' + BS + 'generic')
    off, es, at = ew.FIRING_BLOCKS[0]
    for e in m.follow_all(g, [off], [es], 'all') if g is not None else []:
        if (hp._tag_name_by_id(m, m.u32(e + at)) or '').lower() != SENTINEL_GUN.lower():
            continue
        done = []
        for name, v in SENTINEL_RANGES.items():
            f = fields.get(name)
            if f is None:
                report.append('  sentinel_gun: no plugin field %r' % name)
                continue
            old = struct.unpack_from('<f', m.data, e + f['offset'])[0]
            struct.pack_into('<f', m.data, e + f['offset'], v)
            done.append('%s %g -> %g' % (name, old, v))
        report.append('ai\\generic sentinel_gun: ' + '; '.join(done))
        return
    report.append('ai\\generic: no sentinel_gun row -- ranges unchanged')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('verb', choices=('kit', 'build', 'layout', 'report'))
    ap.add_argument('test', nargs='?', choices=sorted(LAYOUTS), default='a', help='layout: which test')
    a = ap.parse_args()
    if a.verb == 'kit':
        tag = H.LooseTag(SCENARIO)
        add, _di, unloaded, plans = kit_plan(tag)
        kit_report(add, unloaded, plans)
        print('   master AI resource matches the scenario: %s' % _same_ai(tag, H.LooseTag(AI_RESOURCE)))
    elif a.verb == 'build':
        build()
    elif a.verb == 'layout':
        relayout(a.test)
    else:
        check_built(TEST_MAP if os.path.exists(TEST_MAP) else BUILT)


if __name__ == '__main__':
    main()
