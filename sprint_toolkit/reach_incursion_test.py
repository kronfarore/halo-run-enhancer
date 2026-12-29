r"""Halo Reach INCURSION behaviour test A (INCURSION_ALL_GAMES.md §5 Phase 2 steps 1-2; user, 2026-12-29:
"Start Reach"): ONI Sword Base (m20) built from the HREK with the species it lacks resident, the
hostile squads nearest the start dealt them with their team WRITTEN, the friendly squad nearest the
start turned into allies of other species, a hostile squad into hostile Troopers (Betrayal's team).

    python reach_incursion_test.py build    # kit: characters via h4_dz_add --kit reach (Blender), build, kit put back
    python reach_incursion_test.py layout   # the layout again from the untouched build (no rebuild)
    python reach_incursion_test.py report   # residency of the test characters in the built map
    sprint_toolkit\reach_incursion_test.cmd deploy | restore

STEP 1 -- KIT RESIDENCY ON ONE LEVEL (census: ONI Sword Base fields no Brute, Drone or Engineer; its Hunter
is in the palette but resident in 2 of 8 zone sets; it is the one Reach level that already has
`dz_enhancer`): `h4_dz_add.py --kit reach --kind character --tags ...` (ManagedBlam bound to HREK --
h3_loosetag cannot read Reach scenarios) puts each into the character palette (m20 is a single
scenario, merged palette 28 = the built map's) and dz_enhancer's character list. Reach has no master
AI resource. The kit's m20.scenario and its own m20.map are put back after the build.

STEP 2 -- TEST BOOT A (everything near the start, god shield, the cheat PLACED at enhancer_marker1/2, run
x2). Reach squads name characters in SPAWN POINTS (+0x32; position +0x14) and in cells (character
arrays +0x14, 0x10 elements, index +0xC); a dealt squad's spawn points and cells all get the group,
each cell a private array, shared cell blocks copied private first. Teams (squad +0x24): default,
player, human, covenant 3, brute 4, mule, spare 6 (= Reach's Betrayal team), covenant_player.

  Brutes        brute / captain / chieftain (armour, weapon)      own team (Covenant)
  Drones        bugger / major / captain / captain major / ultra   own team -- fly?
  Brutes (4)    brute / captain on team BRUTE (4)                  -- do they fight the Elites?
  Hunters       hunter                                             own team
  Engineer      engineer                                           own team
  native        the level's Elites / Grunts / Jackals / Skirmishers
  hostile Troopers  trooper on team SPARE (6) = Insurrection
  allies (start)    Brute, Elite, Grunt, Drone on team Human (2)

TEST A RESULT (user, 2026-12-29): allied Brute, Drones, Hunters work; hostile Troopers attack (with the
Grunts' Plasma Pistols they kept); allied Elite and Brute act like Marines. A Brute group spawned
UNARMED, the Engineers sat on the ground (shield pulse works), the Drones fly only now and then, no
Brute was seen fighting an Elite or a Grunt. Read in the map: (1) the Brute graph refuses the Plasma
Rifle, Plasma Pistol and Needler every hostile Brute kept (the gate h3_enemy_weapons replays: refused
= unarmed spawn), and test A taught nothing -- the Brute-team squads could not fight; (2) the Engineer
character has Movement Flags bit 17 'Only Use Aerial Firing Positions' (and 9, flying mode) and
zones_courtyard holds ONE airborne position of 654; the Drone has 9 + perch + hop, no aerial-only bit:
it perches on ground positions by design; (3) a squad's designer (0x54) and templated (0x60) cells
point at ONE block: the copy guard copied it for the first list and then wrote the second in place,
so sq_intro_cov_4 (dealt 'native') and sq_garage_cov_elbow_1 got Engineers too.

    python reach_incursion_test.py layout --test b    # test B from the same build (no rebuild)
    python reach_incursion_test.py layout --test c    # test C: which team fights the Covenant (no rebuild)
    python reach_incursion_test.py layout --test d    # test D: the mule team only (no rebuild)

TEST B: the shared block is copied once per squad and both lists point at the copy; every kept weapon
a dealt species refuses is TAUGHT the Armed way (h3_enemy_weapons.teach + borrow_firing, as
reach_armed_test does); every second ground position of zones_courtyard becomes airborne (+3 wu,
flags 0, +0x18 = -1: what the level's own airborne positions hold). Layout, nearest first, cycling:
Brutes on team Brute (4), native Covenant, Engineer, Brutes (Covenant), native, Drones, hostile
Troopers (6) -- each Brute-team squad next to a native one, so the fight can be watched.
"""
import argparse
import contextlib
import datetime
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

BS = chr(92)
GAME = 'Halo Reach'
LEVEL = 'm20'
HREK = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'HREK')
TAGS = os.path.join(HREK, 'tags')
SCENARIO = os.path.join(TAGS, 'levels', 'solo', LEVEL, LEVEL + '.scenario')
KIT_MAP = os.path.join(HREK, 'maps', LEVEL + '.map')
TEST_DIR = os.path.join(HREK, 'maps', 'incursion_test')
BUILT = os.path.join(TEST_DIR, LEVEL + '.map.built')
LIVE_MAPS = os.path.join(os.path.dirname(ROOT), 'haloreach', 'maps')
TEST_MAP = os.path.join(LIVE_MAPS, LEVEL + '_incursion_test.map')
BACKUP_ROOT = os.path.join('E:' + os.sep, 'HaloBackups', 'reach_incursion_test')
REPORT = os.path.join(HERE, 'reports', 'reach_incursion_test.jsonl')
BLENDER = os.path.join('F:' + os.sep, 'Tools', 'blender-5.2.2-windows-x64', 'blender.exe')


def _c(folder, leaf=None):
    return BS.join(('objects', 'characters', folder, 'ai', leaf or folder))


BRUTE, BRUTE_CPT = _c('brute'), _c('brute', 'brute_captain')
CHIEF_ARMOR, CHIEF_WEAPON = _c('brute', 'brute_chieftain_armor'), _c('brute', 'brute_chieftain_weapon')
BUGGERS = tuple(_c('bugger', l) for l in ('bugger', 'bugger_major', 'bugger_captain', 'bugger_captain_major', 'bugger_ultra'))
ENGINEER, HUNTER = _c('engineer'), _c('hunter')
ELITE, GRUNT = _c('elite'), _c('grunt')
TROOPER = _c('marine', 'trooper')
#: kit characters the build adds (palette + dz_enhancer); the Hunter is in m20's palette already
CHARACTERS = (BRUTE, BRUTE_CPT, CHIEF_ARMOR, CHIEF_WEAPON) + BUGGERS + (ENGINEER, HUNTER)

HUMAN, BRUTE_T, SPARE = 2, 4, 6
TEAMS = ('default', 'player', 'human', 'covenant', 'brute', 'mule', 'spare', 'covenant_player')
KEEP = 'keep'
BRUTES = (('Brute', BRUTE, KEEP), ('Brute Captain', BRUTE_CPT, KEEP),
          ('Brute Chieftain (armour)', CHIEF_ARMOR, KEEP), ('Brute Chieftain (weapon)', CHIEF_WEAPON, KEEP))
DRONES = tuple(('Drone ' + p.rsplit(BS, 1)[-1].replace('bugger', '').strip('_') or 'Drone', p, KEEP) for p in BUGGERS)
#: (group, team or None = kept, [(label, character, KEEP / None = the species' own weapon)])
GROUPS = (
    ('Brutes', None, BRUTES),
    ('Drones', None, DRONES),
    ('Brutes (Brute team)', BRUTE_T, BRUTES[:2]),
    ('Hunters', None, (('Hunter', HUNTER, None),)),
    ('Engineer', None, (('Engineer', ENGINEER, None),)),
    ('native', None, ()),
    ('hostile Troopers', SPARE, (('hostile Trooper', TROOPER, KEEP),)),
)
#: test B: each Brute-team squad next to a native Covenant one; Hunters left out (confirmed in A)
GROUPS_B = (
    ('Brutes (Brute team)', BRUTE_T, BRUTES[:2]),
    ('native', None, ()),
    ('Engineer', None, (('Engineer', ENGINEER, None),)),
    ('Brutes', None, BRUTES),
    ('native', None, ()),
    ('Drones', None, DRONES),
    ('hostile Troopers', SPARE, (('hostile Trooper', TROOPER, KEEP),)),
)
#: test C (user, 2026-12-29: "Build Test C"): test B showed team Brute (4) fights WITH the Covenant; which
#: spare team gives a side that fights them? One Brute rank a team so they can be told apart (mule = plain
#: Brutes, covenant_player = Captains), each beside a native squad; and do hostile Troopers (spare 6, the
#: Insurrection skull's team) fight the Covenant, not only the player? 'default' (0) is left out: a squad
#: team 0 means the character's own team (Covenant).
MULE, COV_PLAYER = 5, 7
GROUPS_C = (
    ('Brutes (team mule)', MULE, BRUTES[:1]),
    ('native', None, ()),
    ('Brute Captains (team covenant_player)', COV_PLAYER, BRUTES[1:2]),
    ('native', None, ()),
    ('hostile Troopers', SPARE, (('hostile Trooper', TROOPER, KEEP),)),
    ('native', None, ()),
)
#: test D (user, 2026-12-29: "we can stage a last test for them"): in C the mule Brutes seemed to fight
#: for the Covenant; every second opening squad plain Brutes on mule, each beside a native one
GROUPS_D = (
    ('Brutes (team mule)', MULE, BRUTES[:1]),
    ('native', None, ()),
)
LAYOUTS = {'a': GROUPS, 'b': GROUPS_B, 'c': GROUPS_C, 'd': GROUPS_D}
#: test B: every second ground position of these zones made airborne
LIFT_ZONES, LIFT = ('zones_courtyard',), 3.0
ALLIES = ('allies of other species', HUMAN, (('allied Brute', BRUTE, KEEP), ('allied Elite', ELITE, KEEP),
                                            ('allied Grunt', GRUNT, KEEP), ('allied Drone', BUGGERS[0], KEEP)))
#: cheat candidates: (weapon leaf, damage-effect glob) -- the first no squad on the level holds
CHEATS = (('dmr', '*dmr_bullet'), ('magnum', '*magnum_bullet'), ('sniper_rifle', '*sniper_bullet'))
#: the opening's squads only: Sword Base is stacked, so the base interior's (sq_sword_* / sq_garage_*)
#: lie as close to the start as the courtyard's
PREFIXES = ('sq_court_', 'sq_intro_')
SKIP_WORDS = ('phantom', 'pdrop', 'drop', 'dead', 'killed', 'pelican', 'falcon', 'banshee', 'wraith', 'ghost',
              'turret', 'cin', 'corvette')

# Halo Reach cache layout (ReachMCC scnr plugin; h3_enemy_weapons LAYOUTS['Halo Reach'])
SQUADS, SQ_ES, SQ_TEAM = 0x398, 0x6C, 0x24
SP, SP_ES, SP_POS, SP_CHAR, SP_WEAP, SP_WEAP2, SP_VEH, SP_VAR = 0x3C, 0x7C, 0x14, 0x32, 0x34, 0x36, 0x3A, 0x44
#: Spawn Formations (squad +0x30, 0x54, position +0x10): the courtyard's Covenant squads have NO spawn
#: points -- their units come from cells placed at formations (ODST Kikowani's trap)
FORMS, FORM_ES, FORM_POS = 0x30, 0x54, 0x10
CELLS = (0x54, 0x60)
CELL_ES, CELL_CHARS, CELL_WEAPS, CELL_VEH, ARR_ES, ARR_IDX = 0x6C, 0x14, 0x20, 0x46, 0x10, 0xC
WPAL, CPAL, PAL_ES, PAL_ID = 0x168, 0x3EC, 0x10, 0xC
#: zones (scnr +0x3A4, 0x40) -> firing positions (+0x24, 0x28): flags +0x10, area +0x14, surface +0x18
ZONES, ZONE_ES, Z_FP, FP_ES, FP_FLAGS, FP_AREA, FP_SURFACE, GROUND_POINT = 0x3A4, 0x40, 0x24, 0x28, 0x10, 0x14, 0x18, 0x40


def busy():
    out = subprocess.run(['tasklist', '/fo', 'csv', '/nh'], capture_output=True, text=True).stdout.lower()
    return [p for p in ('sapien.exe', 'foundation.exe', 'tool.exe', 'tool_fast.exe', 'guerilla.exe')
            if '"%s"' % p in out]


# ---------------------------------------------------------------- step 1: kit + build

def build():
    b = busy()
    if b:
        raise SystemExit('Kit programs running (%s): close them first (any kit\'s tool.exe counts).' % ', '.join(b))
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    keep = os.path.join(BACKUP_ROOT, stamp)
    os.makedirs(keep, exist_ok=True)
    shutil.copy2(KIT_MAP, os.path.join(keep, os.path.basename(KIT_MAP)))
    shutil.copy2(SCENARIO, os.path.join(keep, os.path.basename(SCENARIO)))
    tags = ','.join(c + '.character' for c in CHARACTERS)
    r = subprocess.run([BLENDER, '--background', '--python', os.path.join(HERE, 'h4_dz_add.py'), '--',
                        '--kit', 'reach', '--write', '--maps', LEVEL, '--kind', 'character', '--tags', tags],
                       capture_output=True, text=True, errors='replace')
    log = r.stdout + r.stderr
    open(os.path.join(keep, 'h4_dz_add.log'), 'w', encoding='utf-8').write(log)
    for line in log.splitlines():
        if line.startswith(('m20', 'changed')) or 'Traceback' in line or 'refusing' in line:
            print('   ' + line)
    if 'backups in' not in log or 'NOT THERE' in log or 'Traceback' in log or 'refusing' in log:
        shutil.copy2(os.path.join(keep, os.path.basename(SCENARIO)), SCENARIO)
        raise SystemExit('h4_dz_add did not write cleanly -- scenario restored; see %s' % os.path.join(keep, 'h4_dz_add.log'))
    ok = False
    try:
        before = os.path.getmtime(KIT_MAP)
        t0 = time.time()
        p = subprocess.run([os.path.join(HREK, 'tool.exe'), 'build-cache-file',
                            BS.join(('levels', 'solo', LEVEL, LEVEL)), 'pc'],
                           cwd=HREK, capture_output=True, text=True, errors='replace')
        text = (p.stdout or '') + (p.stderr or '')
        open(os.path.join(keep, 'build.log'), 'w', encoding='utf-8').write(text)
        moved = os.path.getmtime(KIT_MAP) > before
        crash = [l for l in text.splitlines() if '-FATAL-' in l or 'ASSERTION FAILED' in l
                 or l.startswith('message crash:')]
        if 'successfully built cache file' not in text:
            crash.append('no "successfully built cache file" line')
        print('   build: %.0f s, exit %d, cache file rewritten: %s%s'
              % (time.time() - t0, p.returncode, moved, '' if not crash else ' -- ' + crash[0][:140]))
        if moved and not crash:
            os.makedirs(TEST_DIR, exist_ok=True)
            shutil.copy2(KIT_MAP, BUILT)
            ok = True
    finally:
        shutil.copy2(os.path.join(keep, os.path.basename(SCENARIO)), SCENARIO)
        shutil.copy2(os.path.join(keep, os.path.basename(KIT_MAP)), KIT_MAP)
        print('   kit restored: %s.scenario + the kit\'s own %s.map (from %s)' % (LEVEL, LEVEL, keep))
    if not ok:
        raise SystemExit('BUILD FAILED -- see %s' % os.path.join(keep, 'build.log'))
    check_built(BUILT)
    relayout()


def check_built(path):
    import species_census as S
    with contextlib.redirect_stdout(io.StringIO()):
        m = S.HP.open_map(path, GAME, readonly=True)
    res = S.Residency(m, GAME)
    tags = S._char_tags(m)
    n = len(res.sets_live)
    for c in CHARACTERS:
        tag = tags.get(c) or tags.get(c.lower())
        if not tag:
            print('   %-28s NOT IN MAP' % c.rsplit(BS, 1)[-1])
            continue
        cs, bs = res.sets_of('char', c), res.sets_of('bipd', S._unit(m, GAME, tag))
        both = cs & bs if (cs is not None and bs is not None) else cs
        print('   %-28s resident in %s of %d zone sets' % (c.rsplit(BS, 1)[-1], '?' if both is None else len(both), n))


# ---------------------------------------------------------------- step 2: the layout

def _i16(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def relayout(test='a'):
    if not os.path.exists(BUILT):
        raise SystemExit('no untouched build -- run build')
    shutil.copy2(BUILT, TEST_MAP)
    layout(TEST_MAP, test)


def _one(m, hp, blk, idx):
    """A private single-element array naming palette index `idx`, chance 1 (odst_armed_test._one)."""
    got = hp._h3_reserve(m, [ARR_ES])
    if got is None:
        raise SystemExit('no slack for a private array')
    el = bytearray(ARR_ES)
    struct.pack_into('<hh', el, ARR_IDX, idx, 1)
    m.data[got[0]:got[0] + ARR_ES] = el
    struct.pack_into('<iI', m.data, blk, 1, m.off2data(got[0]))


def layout(path, test='a'):
    import halo_patch as hp
    import enemy_count as ec
    with contextlib.redirect_stdout(io.StringIO()):
        m = hp.open_map(path, GAME)
    base = hp._scnr_base(m)
    cnames = [(hp._tag_name_by_id(m, m.u32(e + PAL_ID)) or '').lower()
              for e in m.follow_all(base, [CPAL], [PAL_ES], 'all')]
    wnames = [(hp._tag_name_by_id(m, m.u32(e + PAL_ID)) or '').lower()
              for e in m.follow_all(base, [WPAL], [PAL_ES], 'all')]
    ids = [m.u32(e + PAL_ID) for e in m.follow_all(base, [CPAL], [PAL_ES], 'all')]
    friends, char_team = hp._player_friends(m, GAME, cnames, ids)
    try:
        bound = set(ec.h3_script_refs(m, ec._tree(m, GAME), GAME)['bound'])
    except Exception:
        bound = set()
    report = ['%s from %s' % (os.path.basename(path), BUILT)]
    mk = hp._player_marker_points(m, GAME, base)
    starts = [pos for _p, lst in sorted(mk.items()) for pos, _mm, _nm in lst]
    report.append('enhancer markers: %s' % (', '.join(nm for lst in mk.values() for _p, _mm, nm in lst) or 'NONE'))
    if not starts:
        ps = m.follow_all(base, [0x274], [0x1C], 'all')               # player starting locations
        starts = [struct.unpack_from('<fff', m.data, ps[0])] if ps else []
    p0 = starts[0] if starts else None

    def pal(name):
        return next((i for i, n in enumerate(cnames) if n == name.lower()), None)

    squads, held = [], set()
    for sq in m.follow_all(base, [SQUADS], [SQ_ES], 'all'):
        name = bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1')
        sps = m.follow_all(sq, [SP], [SP_ES], 'all')
        cells = [c for off in CELLS for c in m.follow_all(sq, [off], [CELL_ES], 'all')]
        for sp in sps:
            for o in (SP_WEAP, SP_WEAP2):
                if _i16(m, sp + o) >= 0:
                    held.add(_i16(m, sp + o))
        for c in cells:
            held |= {_i16(m, e + ARR_IDX) for e in m.follow_all(c, [CELL_WEAPS], [ARR_ES], 'all')}
        chars = {_i16(m, sp + SP_CHAR) for sp in sps} | {
            _i16(m, e + ARR_IDX) for c in cells for e in m.follow_all(c, [CELL_CHARS], [ARR_ES], 'all')}
        chars = {c for c in chars if 0 <= c < len(cnames)}
        forms = m.follow_all(sq, [FORMS], [FORM_ES], 'all')
        if not chars or name.lower() in bound or not (sps or forms):
            continue
        if any(w in name.lower() for w in SKIP_WORDS) or not name.lower().startswith(PREFIXES):
            continue
        if any(_i16(m, sp + SP_VEH) >= 0 for sp in sps) or any(_i16(m, c + CELL_VEH) >= 0 for c in cells):
            continue
        if any(ec._is_boss(cnames[c]) or 'null' in cnames[c] or 'spartan' in cnames[c] for c in chars):
            continue
        steam = _i16(m, sq + SQ_TEAM)
        c0 = min(chars)
        team = steam if steam > 0 else (char_team[c0] if c0 < len(char_team) else None)
        pts = ([struct.unpack_from('<fff', m.data, sp + SP_POS) for sp in sps]
               + [struct.unpack_from('<fff', m.data, f + FORM_POS) for f in forms])
        d = min(math.dist(p0, q) for q in pts) if p0 else 0.0
        human = all('marine' in cnames[c] or 'trooper' in cnames[c] or 'civilian' in cnames[c] for c in chars)
        squads.append((d, name, sq, sps, cells, team in friends, human))
    squads.sort(key=lambda x: x[0])

    users = {}
    for sq in m.follow_all(base, [SQUADS], [SQ_ES], 'all'):
        for off in CELLS:
            if m.i32(sq + off) > 0 and m.u32(sq + off + 4):
                users.setdefault(m.u32(sq + off + 4), set()).add(sq)

    def private_cells(sq):
        # the designer and templated lists may point at ONE block (test A's fault): copy each shared
        # block once and point every list of the squad that names it at the copy; the squad leaves
        # the block's users only after all its lists are done
        copies, left, size = {}, set(), {}
        for off in CELLS:
            if m.i32(sq + off) > 0:
                size[m.u32(sq + off + 4)] = max(size.get(m.u32(sq + off + 4), 0), m.i32(sq + off))
        for off in CELLS:
            ptr = m.u32(sq + off + 4)
            if m.i32(sq + off) <= 0:
                continue
            n = size[ptr]
            if ptr not in copies and len(users.get(ptr, ()) - {sq}) > 0:
                got = hp._h3_reserve(m, [n * CELL_ES])
                if got is None:
                    raise SystemExit('no slack to copy a shared cell block')
                src = hp._block_base(m, sq + off)
                m.data[got[0]:got[0] + n * CELL_ES] = m.data[src:src + n * CELL_ES]
                copies[ptr] = m.off2data(got[0])
            if ptr in copies:
                struct.pack_into('<I', m.data, sq + off + 4, copies[ptr])
                left.add(ptr)
        for ptr in left:
            users[ptr].discard(sq)
        out = []
        for off in CELLS:
            for c in m.follow_all(sq, [off], [CELL_ES], 'all'):
                if c not in out:
                    out.append(c)
        return out

    rows, kept = [], {}          # kept: {character path: {weapon path}} the dealt units keep

    def deal(entry, gname, team, cases):
        d, name, sq, sps, _cells, _f, _h = entry
        resolved = [(lb, pal(ch), wp) for lb, ch, wp in cases]
        missing = [lb for lb, ci, _w in resolved if ci is None]
        resolved = [x for x in resolved if x[1] is not None]
        if not resolved:
            report.append('  SKIP %s: %s not in the palette' % (gname, ', '.join(missing)))
            return
        if team is not None:
            struct.pack_into('<h', m.data, sq + SQ_TEAM, team)
        cells = private_cells(sq)
        got, k = [], 0
        for sp in sps:
            lb, ci, wp = resolved[k % len(resolved)]
            k += 1
            struct.pack_into('<h', m.data, sp + SP_CHAR, ci)
            struct.pack_into('<I', m.data, sp + SP_VAR, 0)
            if wp != KEEP:
                struct.pack_into('<hh', m.data, sp + SP_WEAP, -1, -1)
            else:
                for o in (SP_WEAP, SP_WEAP2):
                    if 0 <= _i16(m, sp + o) < len(wnames):
                        kept.setdefault(cnames[ci], set()).add(wnames[_i16(m, sp + o)])
            got.append(lb)
        for c in cells:
            lb, ci, wp = resolved[k % len(resolved)]
            k += 1
            _one(m, hp, c + CELL_CHARS, ci)
            if wp != KEEP:
                struct.pack_into('<i', m.data, c + CELL_WEAPS, 0)
                struct.pack_into('<i', m.data, c + CELL_WEAPS + 0xC, 0)
            else:
                for o in (CELL_WEAPS, CELL_WEAPS + 0xC):
                    for e in m.follow_all(c, [o], [ARR_ES], 'all'):
                        if 0 <= _i16(m, e + ARR_IDX) < len(wnames):
                            kept.setdefault(cnames[ci], set()).add(wnames[_i16(m, e + ARR_IDX)])
            got.append(lb + ' (cell)')
        report.append('  %-34s %5.0f wu  %-26s team %-10s %s' % (
            name, d, gname, TEAMS[team] if team is not None else 'kept', ', '.join(got)))
        rows.append({'squad': name, 'distance': round(d), 'group': gname, 'team': team, 'units': got})

    report.append('hostile ground squads, nearest the first enhancer marker first (groups cycle):')
    hostile = [s for s in squads if not s[5] and not s[6]]
    groups = LAYOUTS[test]
    for i, entry in enumerate(hostile[:max(2 * len(groups), 12)]):
        gname, team, cases = groups[i % len(groups)]
        if not cases:
            report.append('  %-34s %5.0f wu  native (kept)' % (entry[1], entry[0]))
            rows.append({'squad': entry[1], 'group': 'native'})
            continue
        deal(entry, gname, team, cases)
    report.append('friendly squad nearest the start:')
    friendly = [s for s in squads if s[5]]
    if friendly:
        deal(friendly[0], ALLIES[0], ALLIES[1], ALLIES[2])
    else:
        report.append('  NONE')

    if test != 'a':
        teach_kept(m, hp, kept, report)
    if test == 'b':
        lift_zones(m, hp, report)
    god_and_cheat(m, hp, held, wnames, report)
    m.save(path)
    print('\n'.join(report))
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'a') as f:
        f.write(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M'), 'level': LEVEL, 'test': test, 'map': path,
                            'bytes': os.path.getsize(path), 'squads': rows,
                            'condition': 'built test map, before the boot'}) + '\n')


def teach_kept(m, hp, kept, report):
    """Test B: every kept weapon a dealt species' graph refuses is TAUGHT the Armed way
    (reach_armed_test.build: h3_enemy_weapons.teach, borrow_firing, species_markers)."""
    import h3_enemy_weapons as ew
    ew.bind(GAME, m, hp)
    graphs, want = ew.Graphs(m, hp), {}
    real = {p.lower(): p for p, _b in m.find_tags('weap', '*')}      # the palette names are lower-cased
    kept = {ch: {real.get(w, w) for w in ws} for ch, ws in kept.items()}
    for ch, ws in sorted(kept.items()):
        e = ew.enemy_of(ch)
        for wp in sorted(ws):
            wi = ew.weapon_info(m, wp)
            if e and wi and (not graphs.allows(e, wi['class'], wi['name'])
                             or wp.lower().rsplit(BS, 1)[-1] in ew.REPOSE.get(e, ())):
                want.setdefault(e, set()).add(wp)
    report.append('teach (kept weapons the species refuses): %s' % (
        '; '.join('%s: %s' % (e, ', '.join(w.rsplit(BS, 1)[-1] for w in sorted(ws))) for e, ws in sorted(want.items()))
        or 'none'))
    lost = {}
    taught, trows = ew.teach(m, hp, graphs, {e: sorted(w) for e, w in want.items()}, lost)
    for r in trows:
        report.append('  teach: %s %s %s' % (r['tag'], r['field'], r.get('new') or r.get('reason')))
    for (e, w), why in sorted(lost.items()):
        report.append('  NOT TAUGHT %s %s: %s' % (e, w.rsplit(BS, 1)[-1], why))
    handed = sorted(set(w for ws in kept.values() for w in ws))
    for r in ew.borrow_firing(m, hp, handed):
        report.append('  firing data: %s %s %s' % (r['tag'], r['field'], r.get('new') or r.get('reason')))
    for e, ws in sorted(want.items()):
        if e in ew.MARKER_SPECIES.get(GAME, ()):
            for w in sorted(ws):
                for r in ew.species_markers(m, hp, e, w):
                    report.append('  markers: %s %s' % (r['field'], r['new']))


def lift_zones(m, hp, report):
    """Test B: every second GROUND firing position of LIFT_ZONES (counted per area) becomes airborne
    as the level's own airborne positions are: z + LIFT, flags 0 (bit 8 kept), +0x18 = -1."""
    base = hp._scnr_base(m)
    for z in m.follow_all(base, [ZONES], [ZONE_ES], 'all'):
        name = bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1')
        if name not in LIFT_ZONES:
            continue
        seen, made, had = {}, 0, 0
        for f in m.follow_all(z, [Z_FP], [FP_ES], 'all'):
            fl = struct.unpack_from('<H', m.data, f + FP_FLAGS)[0]
            if m.i32(f + FP_SURFACE) == -1 and not fl & GROUND_POINT:
                had += 1
                continue
            a = _i16(m, f + FP_AREA)
            seen[a] = seen.get(a, 0) + 1
            if seen[a] % 2:
                continue
            struct.pack_into('<f', m.data, f + 8, struct.unpack_from('<f', m.data, f + 8)[0] + LIFT)
            struct.pack_into('<H', m.data, f + FP_FLAGS, fl & 0x100)
            struct.pack_into('<i', m.data, f + FP_SURFACE, -1)
            made += 1
        report.append('airborne: %s -- %d of %d ground positions lifted +%.1f wu (%d areas), %d airborne before'
                      % (name, made, sum(seen.values()), LIFT, len(seen), had))


def god_and_cheat(m, hp, held, wnames, report):
    import reach_armed_test as A
    for leaf in A.PLAYER_MODELS:
        for _n, t in m.find_tags('hlmt', A.C + leaf):
            for e in m.follow_all(t, [A.HLMT_DAMAGE], [A.HLMT_DAMAGE_ES], 'all')[:1]:
                for off, v in A.GOD:
                    struct.pack_into('<f', m.data, e + off, v)
                struct.pack_into('<f', m.data, t + A.HLMT_ROOT_VITALITY, 1e6)
                report.append('god shield: %s body + shield 1e6' % leaf)
    held_names = {wnames[i].rsplit(BS, 1)[-1] for i in held if 0 <= i < len(wnames)}
    weaps = [p for p, _b in m.find_tags('weap', '*')]
    pick = next(((w, g) for w, g in CHEATS if w not in held_names
                 and any(p.lower().endswith(BS + w) for p in weaps)), None)
    if pick is None:
        report.append('cheat: NO weapon free of squads -- none')
    else:
        w, glob = pick
        fixed = {'lo': 0x20, 'hi': 0x24, 'max': 0x28}        # the Reach jpt! plugin's offsets (reach_armed_test)
        for _n, t in m.find_tags('jpt!', 'objects' + BS + 'weapons' + BS + glob):
            for off in fixed.values():
                struct.pack_into('<f', m.data, t + off, struct.unpack_from('<f', m.data, t + off)[0] * 1000.0)
            struct.pack_into('<f', m.data, t + fixed['lo'], struct.unpack_from('<f', m.data, t + fixed['hi'])[0])
            report.append('cheat: %s damage x1000, lower bound = upper' % _n.rsplit(BS, 1)[-1])
        path = next(p for p in weaps if p.lower().endswith(BS + w))
        import ai_firing_profile as AFP
        for r in hp._apply_spawn_weapons(m, GAME, {'groups': [[path], [path]]}, AFP._plugins()(GAME)):
            report.append('cheat placed: %s %s %s' % ('ok' if r.get('ok') else 'FAIL', r.get('field', ''),
                                                      r.get('new') or r.get('reason') or ''))
    for _n, t in m.find_tags('matg', 'globals' + BS + 'globals'):
        for e in m.follow_all(t, [A.MATG_PLAYER], [A.MATG_PLAYER_ES], 'all'):
            for off in A.SPEED_FIELDS:
                struct.pack_into('<f', m.data, e + off, struct.unpack_from('<f', m.data, e + off)[0] * 2.0)
            report.append('player run / sneak x2 (run forward now %.3g)' % struct.unpack_from('<f', m.data, e + 4)[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('verb', choices=('build', 'layout', 'report'))
    ap.add_argument('--test', choices=sorted(LAYOUTS), default='a')
    a = ap.parse_args()
    if a.verb == 'build':
        build()
    elif a.verb == 'layout':
        relayout(a.test)
    else:
        check_built(TEST_MAP if os.path.exists(TEST_MAP) else BUILT)


if __name__ == '__main__':
    main()
