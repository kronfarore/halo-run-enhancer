r"""Halo 4 INCURSION behaviour test A (INCURSION_ALL_GAMES.md §5 Phase 2 steps 1-2; user, 2026-12-20:
"continue with Halo 4"): Composer (m80_delta) built from the H4 Editing Kit with the Prometheans it
lacks resident, the hostile squads nearest the start dealt the species with their team WRITTEN, the
friendly squad nearest the start turned into allies of other species, a hostile squad into hostile
Marines (Betrayal's team).

    python h4_incursion_test.py build      # kit: characters via h4_dz_add (Blender), build, kit put back
    python h4_incursion_test.py layout     # the layout again from the untouched build (no rebuild)
    python h4_incursion_test.py report     # residency of the test characters in the built map
    sprint_toolkit\h4_incursion_test.cmd deploy | restore

STEP 1 -- KIT RESIDENCY ON ONE LEVEL (census: Composer fields no Knight, Crawler or Watcher; its
Hunter is resident in 2 of 30 zone sets): `h4_dz_add.py --kind character --tags ...` puts each into
the character palette of the LAST scenario of the tree's depth-first walk (m80_streaming; the merged
palette is the cache's, 26 on m80 -- measured) and into dz_enhancer's character list. Halo 4 has no
patch-time residency (pool writes crash), so the Editing Kit is the whole mechanism. The kit's
touched scenarios and its own m80_delta.map are put back after the build (backups on E:).

STEP 2 -- TEST BOOT A (test rules: everything near the start, god shield, the cheat PLACED at
enhancer_marker1/2 -- user, 2026-12-18 -- run x2). Halo 4's squads name characters in SPAWN POINTS
(+0x2E) and in designer / templated CELLS (character arrays); every one of a dealt squad's spawn
points and cells gets the group's species, each dealt cell a PRIVATE character array (arrays are
stored once and shared). Teams: H4 squad Team +0x24 (default, player, human, covenant, brute 4 =
Halo 4's Betrayal team, mule, spare, covenant_player, forerunner 8).

  Knights           knight / ranger / commander / battlewagon          team Forerunner (8)
  Crawlers          pawn / prime / sniper                              team Forerunner (8)
  Watchers          bishop (flies: on Covenant areas?)                  team Forerunner (8)
  native            the level's Covenant -- do Forerunner-team Prometheans fight them?
  Knights + Crawlers the same, on team Brute (4)                         -- does THIS team fight?
  Hunter            Composer's own, now resident everywhere             own team
  hostile Marines   storm_marine_oni on team Brute (4) = Insurrection
  allies (start)    Knight, Crawler, Watcher, Elite on team Human (2)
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
GAME = 'Halo 4'
LEVEL = 'm80_delta'
H4EK = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'H4EK')
TAGS = os.path.join(H4EK, 'tags')
KIT_MAP = os.path.join(H4EK, 'maps', LEVEL + '.map')
TEST_DIR = os.path.join(H4EK, 'maps', 'incursion_test')
BUILT = os.path.join(TEST_DIR, LEVEL + '.map.built')
LIVE_MAPS = os.path.join(os.path.dirname(ROOT), 'halo4', 'maps')
TEST_MAP = os.path.join(LIVE_MAPS, LEVEL + '_incursion_test.map')
BACKUP_ROOT = os.path.join('E:' + os.sep, 'HaloBackups', 'h4_incursion_test')
REPORT = os.path.join(HERE, 'reports', 'h4_incursion_test.jsonl')
BLENDER = os.path.join('F:' + os.sep, 'Tools', 'blender-5.2.2-windows-x64', 'blender.exe')


def _c(family, leaf=None):
    return BS.join(('objects', 'characters', family, 'ai', leaf or family))


KNIGHT, KNIGHT_RANGER = _c('storm_knight'), _c('storm_knight', 'storm_knight_ranger')
KNIGHT_CMDR, KNIGHT_BW = _c('storm_knight', 'storm_knight_commander'), _c('storm_knight', 'storm_knight_battlewagon')
PAWN, PAWN_PRIME, PAWN_SNIPER = _c('storm_pawn'), _c('storm_pawn', 'storm_pawn_prime'), _c('storm_pawn', 'storm_pawn_sniper')
BISHOP, HUNTER, ELITE = _c('storm_bishop'), _c('storm_hunter'), _c('storm_elite')
MARINE = _c('storm_marine', 'storm_marine_oni')
#: kit characters the build adds (palette + dz_enhancer); the Hunter is in m80's palette already
CHARACTERS = (KNIGHT, KNIGHT_RANGER, KNIGHT_CMDR, KNIGHT_BW, PAWN, PAWN_PRIME, PAWN_SNIPER, BISHOP, HUNTER)

HUMAN, BRUTE, FORERUNNER = 2, 4, 8
TEAMS = ('default', 'player', 'human', 'covenant', 'brute', 'mule', 'spare', 'covenant_player', 'forerunner')
KEEP = 'keep'
KNIGHTS = (('Knight', KNIGHT, KEEP), ('Knight Ranger', KNIGHT_RANGER, KEEP),
           ('Knight Commander', KNIGHT_CMDR, KEEP), ('Knight Battlewagon', KNIGHT_BW, KEEP))
CRAWLERS = (('Crawler', PAWN, None), ('Crawler Prime', PAWN_PRIME, None), ('Crawler Sniper', PAWN_SNIPER, None))
#: (group, team or None = kept, [(label, character, KEEP / None = the species' own weapon)])
GROUPS = (
    ('Knights', FORERUNNER, KNIGHTS),
    ('Crawlers', FORERUNNER, CRAWLERS),
    ('Watchers', FORERUNNER, (('Watcher', BISHOP, None),)),
    ('native', None, ()),
    ('Knights + Crawlers (Brute team)', BRUTE, KNIGHTS[:2] + CRAWLERS[:2]),
    ('Hunters', None, (('Hunter', HUNTER, None),)),
    ('hostile Marines', BRUTE, (('hostile Marine', MARINE, KEEP),)),
)
ALLIES = ('allies of other species', HUMAN, (('allied Knight', KNIGHT, KEEP), ('allied Crawler', PAWN, None),
                                            ('allied Watcher', BISHOP, None), ('allied Elite', ELITE, KEEP)))
#: cheat candidates: (weapon leaf, damage-effect glob) -- the first no squad on the level holds
CHEATS = (('storm_br', '*storm_br_bullet'), ('storm_magnum', '*storm_magnum*'), ('storm_dmr', '*storm_dmr*'))
#: the squads dealt: the OPENING's ground squads only (Composer loops back past its start, so plain
#: distance picks the lab's and the return's squads; Phantom drop squads are script-seated but Halo 4's
#: script reader does not mark them)
PREFIX = 'sq_hs_'
SKIP_WORDS = ('phantom', 'pdrop', 'drop', 'dead', 'killed')
#: TEST A RESULT (user, 2026-12-20): the opening is not ordered by distance -- the first groups met were
#: vanilla sq_hs_* squads the layout had left alone; then one of the Hunters (more seen spawning, gone
#: when reached), the friendly Crawler + Knight, an enemy Crawler, the vanilla Hunter pair before the
#: cutscene. TEST B: EVERY hostile sq_hs_* ground squad (21) is dealt, the groups cycling, so whatever
#: comes first is a test species.
GROUPS_B = GROUPS[:3] + GROUPS[4:] + (GROUPS[3],)
#: TEST B RESULT (user, 2026-12-20): Knights + Crawlers fight the Covenant, hostile Marines attack,
#: Hunters -- NO Watcher seen. Measured: storm_bishop's Movement Flags 0x88080 already carry bit 15
#: 'Only Use Aerial Firing Positions', and Halo 4's airborne positions are Halo 3's (firing position
#: +0xC / +0xE = 0xFFFF: no sector; +0x14 bit 0x40 'ground point' clear; ~2.8 wu above the ground
#: points near them; in ordinary areas). Forerunner holds 1,747, Composer 104 -- so the Watchers had
#: nothing to fly to. TEST C: every second ground position near the opening squads made airborne (in
#: place, ODST v6's 'usable' half-and-half: ground units keep half) and the opening dealt Watchers /
#: Knights / Watchers / Crawlers / native in turn (Watchers support Knights).
GROUPS_C = (GROUPS[2], GROUPS[0], GROUPS[2], GROUPS[1], ('native', None, ()))
LAYOUTS = {'a': (GROUPS, False), 'b': (GROUPS_B, True), 'c': (GROUPS_C, True)}
#: Halo 4 zones (Halo4MCC scnr plugin): scnr +0x3FC (0x58), firing positions +0x24 (0x30: position 0,
#: sector pair +0xC / +0xE, flags +0x14, area +0x18), areas +0x30 (0xC8)
ZONES, ZONE_ES, Z_FP, FP_ES, FP_SECTOR, FP_FLAGS, GROUND_POINT = 0x3FC, 0x58, 0x24, 0x30, 0xC, 0x14, 0x40
LIFT, NEAR = 3.0, 40.0

# Halo 4 cache layout (h4_armed_test, h3_enemy_weapons LAYOUTS['Halo 4'], enemy_count.CELL_LAYOUT)
SQUADS, SQ_ES, SQ_TEAM = 0x3F0, 0x6C, 0x24
SP, SP_ES, SP_POS, SP_CHAR, SP_WEAP, SP_WEAP2, SP_VAR, SP_VEH = 0x3C, 0x7C, 0xC, 0x2E, 0x30, 0x32, 0x40, 0x36
CELLS = (0x54, 0x60)
CELL_ES, CELL_CHARS, CELL_WEAPS, CELL_WEAPS2, ARR_ES, ARR_IDX, CELL_VEH = 0x64, 0xC, 0x18, 0x24, 0x8, 0x4, 0x3E
WPAL, CPAL, PAL_ES, PAL_ID = 0x1BC, 0x444, 0x10, 0xC


def busy():
    out = subprocess.run(['tasklist', '/fo', 'csv', '/nh'], capture_output=True, text=True).stdout.lower()
    return [p for p in ('sapien.exe', 'foundation.exe', 'tool.exe', 'tool_fast.exe', 'guerilla.exe')
            if '"%s"' % p in out]


# ---------------------------------------------------------------- step 1: kit + build

def build():
    b = busy()
    if b:
        raise SystemExit('Kit programs running (%s): close them first.' % ', '.join(b))
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    keep = os.path.join(BACKUP_ROOT, stamp)
    os.makedirs(keep, exist_ok=True)
    shutil.copy2(KIT_MAP, os.path.join(keep, os.path.basename(KIT_MAP)))
    tags = ','.join(c + '.character' for c in CHARACTERS)
    r = subprocess.run([BLENDER, '--background', '--python', os.path.join(HERE, 'h4_dz_add.py'), '--',
                        '--write', '--maps', LEVEL, '--kind', 'character', '--tags', tags],
                       capture_output=True, text=True, errors='replace')
    log = r.stdout + r.stderr
    open(os.path.join(keep, 'h4_dz_add.log'), 'w', encoding='utf-8').write(log)
    for line in log.splitlines():
        if line.startswith(('m80', 'changed', 'h4_dz_add')) or 'read back' in line or 'Traceback' in line:
            print('   ' + line)
    mo = re.search(r'backups in (\S+)', log)
    if not mo or 'NOT THERE' in log or 'Traceback' in log:
        raise SystemExit('h4_dz_add did not write cleanly -- see %s' % os.path.join(keep, 'h4_dz_add.log'))
    dz_backup = mo.group(1)
    print('kit backup: %s (scenarios: %s)' % (keep, dz_backup))
    ok = False
    try:
        before = os.path.getmtime(KIT_MAP)
        t0 = time.time()
        p = subprocess.run([os.path.join(H4EK, 'tool.exe'), 'build-cache-file',
                            BS.join(('environments', 'solo', LEVEL, LEVEL)), 'pc'],
                           cwd=H4EK, capture_output=True, text=True, errors='replace')
        text = (p.stdout or '') + (p.stderr or '')
        open(os.path.join(keep, 'build.log'), 'w', encoding='utf-8').write(text)
        moved = os.path.getmtime(KIT_MAP) > before
        # tool names zone sets 'crash' on Composer ('(crash) portal connectivity zone set: crash: 0.00'):
        # only tool's own crash markers count, and its success line must be there
        crash = [l for l in text.splitlines() if '-FATAL-' in l or 'ASSERTION FAILED' in l
                 or l.startswith('message crash:')]
        if 'successfully built cache file' not in text:
            crash.append('no "successfully built cache file" line')
        print('   build: %.0f s, exit %d, cache file rewritten: %s%s'
              % (time.time() - t0, p.returncode, moved, '' if not crash else ' -- ' + crash[0][:120]))
        if moved and not crash:
            os.makedirs(TEST_DIR, exist_ok=True)
            shutil.copy2(KIT_MAP, BUILT)
            ok = True
    finally:
        for f in os.listdir(dz_backup):
            dst = next((os.path.join(d, f) for d, _s, fs in os.walk(os.path.join(TAGS, 'environments', 'solo', LEVEL))
                        if f in fs), None)
            if dst:
                shutil.copy2(os.path.join(dz_backup, f), dst)
                shutil.copy2(os.path.join(dz_backup, f), os.path.join(keep, f))
        shutil.copy2(os.path.join(keep, os.path.basename(KIT_MAP)), KIT_MAP)
        print('   kit restored: %s + the kit\'s own %s.map' % (', '.join(os.listdir(dz_backup)), LEVEL))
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
    """A private single-element array (character or weapon) naming palette index `idx`, chance 1."""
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
        bound = set(ec.h3_script_refs(m, None, GAME)['bound'])
    except Exception:
        bound = set()
    report = ['%s from %s' % (os.path.basename(path), BUILT)]
    mk = hp._player_marker_points(m, GAME, base)
    report.append('enhancer markers: %s' % (', '.join(nm for lst in mk.values() for _p, _mm, nm in lst) or 'NONE'))
    starts = [pos for _p, lst in sorted(mk.items()) for pos, _mm, _nm in lst]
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
            for o in (CELL_WEAPS, CELL_WEAPS2):
                held |= {_i16(m, e + ARR_IDX) for e in m.follow_all(c, [o], [ARR_ES], 'all')}
        chars = {_i16(m, sp + SP_CHAR) for sp in sps} | {
            _i16(m, e + ARR_IDX) for c in cells for e in m.follow_all(c, [CELL_CHARS], [ARR_ES], 'all')}
        chars = {c for c in chars if 0 <= c < len(cnames)}
        if not chars or name.lower() in bound or not sps:
            continue
        if not name.lower().startswith(PREFIX) or any(w in name.lower() for w in SKIP_WORDS):
            continue
        if any(_i16(m, sp + SP_VEH) >= 0 for sp in sps) or any(_i16(m, c + CELL_VEH) >= 0 for c in cells):
            continue
        if any(ec._is_boss(cnames[c]) or 'cortana' in cnames[c] or 'null' in cnames[c] for c in chars):
            continue
        steam = _i16(m, sq + SQ_TEAM)
        c0 = min(chars)
        team = steam if steam > 0 else (char_team[c0] if c0 < len(char_team) else None)
        pts = [struct.unpack_from('<fff', m.data, sp + SP_POS) for sp in sps]
        d = min(math.dist(p0, q) for q in pts) if p0 else 0.0
        human = all('marine' in cnames[c] or 'civilian' in cnames[c] or 'scientist' in cnames[c] for c in chars)
        squads.append((d, name, sq, sps, cells, team in friends, human))
    squads.sort(key=lambda x: x[0])

    # every chosen squad's cell blocks private first (ODST stores identical cell arrays once)
    users = {}
    for sq in m.follow_all(base, [SQUADS], [SQ_ES], 'all'):
        for off in CELLS:
            if m.i32(sq + off) > 0 and m.u32(sq + off + 4):
                users.setdefault(m.u32(sq + off + 4), set()).add(sq)

    def private_cells(sq):
        for off in CELLS:
            n, ptr = m.i32(sq + off), m.u32(sq + off + 4)
            if n > 0 and len(users.get(ptr, ())) > 1:
                got = hp._h3_reserve(m, [n * CELL_ES])
                if got is None:
                    raise SystemExit('no slack to copy a shared cell block')
                src = hp._block_base(m, sq + off)
                m.data[got[0]:got[0] + n * CELL_ES] = m.data[src:src + n * CELL_ES]
                struct.pack_into('<I', m.data, sq + off + 4, m.off2data(got[0]))
                users[ptr].discard(sq)
        return [c for off in CELLS for c in m.follow_all(sq, [off], [CELL_ES], 'all')]

    rows = []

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
            got.append(lb)
        for c in cells:
            lb, ci, wp = resolved[k % len(resolved)]
            k += 1
            _one(m, hp, c + CELL_CHARS, ci)
            if wp != KEEP:
                struct.pack_into('<i', m.data, c + CELL_WEAPS, 0)
                struct.pack_into('<i', m.data, c + CELL_WEAPS2, 0)
            got.append(lb + ' (cell)')
        report.append('  %-34s %5.0f wu  %-32s team %-10s %s' % (
            name, d, gname, TEAMS[team] if team is not None else 'kept', ', '.join(got)))
        rows.append({'squad': name, 'distance': round(d), 'group': gname, 'team': team, 'units': got})

    report.append('hostile %s* squads (no Phantom drops), nearest the first enhancer marker first:' % PREFIX)
    hostile = [s for s in squads if not s[5] and not s[6]]
    groups, cycle = LAYOUTS[test]
    for i, entry in enumerate(hostile if cycle else hostile[:len(groups)]):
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

    if test == 'c':
        lift_near(m, hp, [struct.unpack_from('<fff', m.data, sp + SP_POS)
                          for s_ in squads for sp in s_[3]], report)
    god_and_cheat(m, hp, held, wnames, report)
    m.save(path)
    print('\n'.join(report))
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'a') as f:
        f.write(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M'), 'level': LEVEL, 'test': test, 'map': path,
                            'bytes': os.path.getsize(path), 'squads': rows,
                            'condition': 'built test map, before the boot'}) + '\n')


def lift_near(m, hp, points, report):
    """Every second GROUND firing position within NEAR wu of `points` (the opening squads' spawn
    points), counted per area run, becomes airborne: z + LIFT, sector pair 0xFFFF, ground bit off."""
    base = hp._scnr_base(m)
    made = had = 0
    zones = []
    for z in m.follow_all(base, [ZONES], [ZONE_ES], 'all'):
        n = 0
        for i, f in enumerate(m.follow_all(z, [Z_FP], [FP_ES], 'all')):
            x, y, zz = struct.unpack_from('<3f', m.data, f)
            if struct.unpack_from('<H', m.data, f + FP_SECTOR)[0] == 0xFFFF:
                had += 1
                continue
            if not any(abs(x - p[0]) < NEAR and abs(y - p[1]) < NEAR and abs(zz - p[2]) < NEAR
                       and math.dist((x, y, zz), p) < NEAR for p in points):
                continue
            n += 1
            if n % 2:
                continue
            struct.pack_into('<f', m.data, f + 8, zz + LIFT)
            struct.pack_into('<HH', m.data, f + FP_SECTOR, 0xFFFF, 0xFFFF)
            fl = struct.unpack_from('<H', m.data, f + FP_FLAGS)[0]
            struct.pack_into('<H', m.data, f + FP_FLAGS, fl & ~GROUND_POINT)
            made += 1
        if n:
            zones.append('%s %d' % (bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1'), n // 2))
    report.append('airborne: %d ground positions within %.0f wu of the opening made airborne (+%.1f wu), '
                  '%d airborne in the map already; zones: %s' % (made, NEAR, LIFT, had, ', '.join(zones)))


def god_and_cheat(m, hp, held, wnames, report):
    import h4_armed_test as A
    for _n, t in m.find_tags('hlmt', A.PLAYER_MODEL):
        for e in m.follow_all(t, [A.HLMT_DAMAGE], [A.HLMT_DAMAGE_ES], 'all')[:1]:
            for off, v in A.GOD:
                struct.pack_into('<f', m.data, e + off, v)
        struct.pack_into('<f', m.data, t + A.HLMT_ROOT_VITALITY, 1e6)
        report.append('god shield: storm_masterchief body + shield 1e6')
    held_names = {wnames[i].rsplit(BS, 1)[-1] for i in held if 0 <= i < len(wnames)}
    pick = next(((w, g) for w, g in CHEATS if w not in held_names
                 and any(p.lower().endswith(BS + w) for p, _b in m.find_tags('weap', '*'))), None)
    if pick is None:
        report.append('cheat: NO weapon free of squads -- none')
    else:
        w, glob = pick
        for _n, t in m.find_tags('jpt!', 'objects' + BS + 'weapons' + BS + glob):
            lo, hi = A.JPT_DAMAGE[0], A.JPT_DAMAGE[1]
            for off in A.JPT_DAMAGE:
                struct.pack_into('<f', m.data, t + off, struct.unpack_from('<f', m.data, t + off)[0] * 1000.0)
            struct.pack_into('<f', m.data, t + lo, struct.unpack_from('<f', m.data, t + hi)[0])
            report.append('cheat: %s damage x1000, lower bound = upper' % _n.rsplit(BS, 1)[-1])
        path = next(p for p, _b in m.find_tags('weap', '*') if p.lower().endswith(BS + w))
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
    ap.add_argument('test', nargs='?', choices=sorted(LAYOUTS), default='a')
    a = ap.parse_args()
    if a.verb == 'build':
        build()
    elif a.verb == 'layout':
        relayout(a.test)
    else:
        check_built(TEST_MAP if os.path.exists(TEST_MAP) else BUILT)


if __name__ == '__main__':
    main()
