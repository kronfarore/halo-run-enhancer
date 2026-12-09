r"""The dry TEST MAP for a Halo 2 port: the level built with the port in the player's hands, staged
live for a boot and put back after -- one level per port at a time (H2_PORT_PLAN.md 0.6; the
Halo 2 counterpart of h1_port_test_map.py, replacing the SAW-only h2_saw_place.py).

    python h2_port_test_map.py <key> --level 03a [--profiles "starting profile,respawn profile"]
                                     [--rounds 72,216] [--stage] [--keep-kit-map]
                                     [--armed all | elite,grunt,jackal[,brute]] [--share 1]
                                     [--original] [--mortal]
    python h2_port_test_map.py <key> --restore <level>
    python h2_port_test_map.py --status

BUILD (H2 kit lock held; the kit is ALWAYS put back):
  * the level's SCENARIO: each named Player Starting Profile's PRIMARY weapon = the port
    (default: the level's first two profiles -- index 0 spawn, 1 respawn; memory
    halo2-h2-starting-profiles), rounds from --rounds / the config's test.rounds if given;
  * the level's WEAPONS RESOURCE: the port's palette entry if it is not resident yet, and every
    OTHER port that is not 'done' NEUTRALISED (its palette entry renamed to a stock weapon the
    level carries, h2_port_residency.neutralise) -- a parallel session's broken in-progress tags
    can never fail your build (Halo 1's lesson from pair 1);
  * tool build-cache-file (h2_batch.build_cache) -> H2EK\h2_maps_win64_dx11\port_test\<level>.map;
  * scenario + resource restored byte-identical, the kit's own <level>.map output put back.
STAGE (--stage): the LIVE map (halo2\h2_maps_win64_dx11\<level>.map) is backed up to
E:\HaloBackups\h2_port_test\<level>.map -- never over a backup of its own staged copy -- and the
test map copied live. OWNERSHIP: E:\HaloBackups\h2_port_test\stage.json records which port staged
each level; staging or restoring a level another port owns is refused (--force overrides).
--restore puts the live map back from that backup and frees the level.
ARMED (--armed SPECIES, 0.5b): after the build, every squad unit of those species in the TEST map
spawns with the port (h2_armed_test.arm: squad / starting-location weapon indices -> the port's
palette entry; vehicle-bound squads untouched); its firing data comes from the kit's ai\generic
(ai_firing_profile.py --h2-port <key>, which must have run).
BALANCED: every test map plays the port's Balanced numbers -- the catalog rows written the
enhancer's way (h2_armed_test.port_balance; Armed: the Balanced AI rows too). --original stages
the Balanced box OFF instead. Tests are in CLASSIC (a rebuilt H2 map is a classic-side build; memory halo2-loose-tag-format).
"""
import argparse
import json
import os
import shutil
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import h2_batch  # noqa: E402
import h2_loosetag as L  # noqa: E402
import h2_port_residency as R  # noqa: E402
import kit_lock  # noqa: E402
import ports_h2  # noqa: E402

H2EK = h2_batch.H2EK
MCC_MAPS = os.path.join(os.path.dirname(ROOT), 'halo2', 'h2_maps_win64_dx11')
TEST_DIR = os.path.join(h2_batch.MAPS_OUT, 'port_test')
STAGE_DIR = os.path.join('E:' + os.sep, 'HaloBackups', 'h2_port_test')
STAGE_JSON = os.path.join(STAGE_DIR, 'stage.json')
LOGDIR = os.path.join(HERE, 'out', 'h2logs_port_test')
PRIMARY, LOADED = 0x28, 0x38      # profile element: primary weapon tagref, rounds loaded/total


def level_name(s):
    return h2_batch.BY_SHORT.get(s, s)


def scenario(level):
    return os.path.join(H2EK, 'tags', 'scenarios', 'solo', level, level + '.scenario')


def profile_refs(data):
    """[(profile index, name, ref offset, field offset, pool offset, length)] for every profile
    weapon ref, in pool order."""
    c = L.locate(data, L.PROFILES, L.PRS)
    n = L.root_count(data, L.PROFILES)
    base = c + L.CHUNK
    cur = base + n * L.PRS
    out = []
    for i in range(n):
        nm = bytes(data[base + i * L.PRS:base + i * L.PRS + 0x20]).split(b'\0')[0].decode('latin-1')
        for off in (PRIMARY, 0x3C):
            at = base + i * L.PRS + off
            ln = struct.unpack_from('<I', data, at + 8)[0]
            out.append((i, nm, at, off, cur, ln))
            cur += ln + 1 if ln else 0
    return out


SECONDARY = 0x3C                  # profile secondary weapon tagref (its rounds at +0x10, like the primary's)
#: THE ARMED-TEST CHEAT (user, 2026-10-21: 'provide a cheat weapon to quickly dispose of enemies
#: and increase the player movement speed'): the Covenant Carbine as the profiles' SECONDARY, its
#: damage effect x1000 in the test map (h2_armed_test.cheat) -- no Marine carries it, so allies do
#: not clear the test enemies -- and the player's run / sneak speed and acceleration x2.
CHEAT_WEAPON = 'objects\\weapons\\rifle\\covenant_carbine\\covenant_carbine'
CHEAT_ROUNDS = (36, 360)


def arm_profiles(data, weapon, names, rounds=None, slot=PRIMARY):
    """Point each named profile's primary (or `slot` = SECONDARY) at `weapon` (pool + length,
    back to front)."""
    refs = profile_refs(data)
    targets = [r for r in refs if r[1] in names and r[3] == slot]
    if len(targets) != len(names):
        raise SystemExit('profiles %s not all found (have %s)' % (names, sorted({r[1] for r in refs})))
    # back to front by pool offset; an EMPTY ref pools nothing, so it shares its offset with
    # the next ref's string -- at equal offsets the LATER ref goes first (01b's profile 0 has
    # no primary: inserting it first shifted profile 1's string out from under it)
    order = sorted(enumerate(refs), key=lambda e: (-e[1][4], -e[0]))
    for _n, (i, nm, at, _off, pool, ln) in [e for e in order if e[1] in targets]:
        new = weapon.encode('latin-1')
        if ln:
            data[pool:pool + ln] = new
        else:
            data[pool:pool] = new + b'\0'
        struct.pack_into('<I', data, at + 8, len(new))
        if rounds:
            struct.pack_into('<hh', data, at + (LOADED - PRIMARY), rounds[0], rounds[1])
    after = profile_refs(data)
    return [(nm, bytes(data[p:p + ln]).decode('latin-1')) for _i, nm, _a, off, p, ln in after
            if off == slot and nm in names]


def stage_info():
    try:
        return json.load(open(STAGE_JSON))
    except (OSError, ValueError):
        return {}


def save_stage(info):
    os.makedirs(STAGE_DIR, exist_ok=True)
    json.dump(info, open(STAGE_JSON, 'w'), indent=1)


def owner_check(info, level, key, force):
    cur = info.get(level, {}).get('owner')
    if cur and cur != key and not force:
        raise SystemExit('%s is staged by %s -- one test level per session (--force overrides)' % (level, cur))


#: --armed all (user, 2026-10-21: 'a map that tests ALL enemies at once at the start of the map --
#: the standard rule'): every enemy species, each one's base character put into the level's
#: CHARACTER PALETTE before the build if the level lacks it (no Halo 2 level carries all: 08a / 07a
#: have five of seven) -- h2_armed_test's start layout then turns the squads nearest the start
#: into every species, 2 squads each
ALL_ENEMIES = ('elite', 'grunt', 'jackal', 'brute', 'drone', 'flood', 'sentinel')
BASE_CHAR = {'elite': 'elite', 'grunt': 'grunt', 'jackal': 'jackal', 'brute': 'brute',
             'drone': 'bugger', 'bugger': 'bugger', 'flood': 'floodcombat_elite',
             'sentinel': 'sentinel_aggressor', 'marine': 'marine'}
CHAR_PALETTE = None        # loose root offset of scnr Character Palette (cache 0x178), set below


def add_characters(d, species):
    """Each species' base character (objects\\characters\\<x>\\ai\\<x>) appended to the scenario's
    Character Palette (16-byte tagref elements) unless the level has it. Returns the added."""
    import h2_loosetag as L
    at = L._loose(0x178)
    added = []
    for s in species:
        b = BASE_CHAR.get(s)
        if not b:
            continue
        path = chr(92).join(['objects', 'characters', b, 'ai', b])
        if path.encode('latin-1') + b'\0' in d:
            continue
        L.insert_element(d, at, 16, L.make_tagref(b'char', path), paths=(path,),
                         tagref_offsets=(0,))
        added.append(b)
    return added


#: tool STOMPS the scenario's character palette with the level's master AI resource (the first
#: --armed all build: the 7 characters added to the scenario never reached the map) -- its
#: Character Palette is root +48 (04a: count 6 = the 16-byte chunk of character tagrefs)
AI_CHAR_PALETTE = 48
#: where Flood / Sentinel CHARACTERS live (each level's master AI resource, 2026-11-22): Flood 04b 06a 06b 07a 07b,
#: Sentinels 04a 04b 06a 06b
NATIVE_HINT = ('both: Oracle 04b_floodlab, Sacred Icon 06a_sentinelwalls, Quarantine Zone 06b_floodzone; '
               'Sentinels also The Arbiter 04a_gasgiant; Flood also Gravemind 07a / High Charity 07b')


def ai_resource(level):
    return os.path.join(h2_batch.H2EK, 'tags', 'scenarios', 'solo', level, 'ai_resources',
                        level + '_master.scenario_ai_resource')


def add_characters_ai(r, species):
    """add_characters for the master AI resource (the palette tool builds from); refuses unless
    root +48's count is a 16-byte chunk of character tagrefs."""
    import h2_loosetag as L
    n = L.root_count(r, AI_CHAR_PALETTE)
    chunk = L.locate(r, AI_CHAR_PALETTE, 16)
    if chunk is None or b'characters' not in bytes(r[chunk + 16 + n * 16:chunk + 16 + n * 16 + 40]):
        raise SystemExit('the AI resource\'s root +%d is not the character palette' % AI_CHAR_PALETTE)
    added = []
    for s in species:
        b = BASE_CHAR.get(s)
        if not b:
            continue
        path = chr(92).join(['objects', 'characters', b, 'ai', b])
        if path.encode('latin-1') + b'\0' in r:
            continue
        L.insert_element(r, AI_CHAR_PALETTE, 16, L.make_tagref(b'char', path), paths=(path,),
                         tagref_offsets=(0,))
        added.append(b)
    return added


def build(key, level, profiles, rounds, keep_kit_map=False, armed=None, share=1.0, god=True,
          replace=True, balanced=True, secondary=None, species_weapons=None, armed_all=False):
    a_all = armed_all
    p = ports_h2.load(key)
    weapon = R.weapon_path(p)
    scn, res = scenario(level), R.resource(level)
    kit_map = os.path.join(h2_batch.MAPS_OUT, level + '.map')
    air = ai_resource(level)
    keep = {f: f + '.port_test_keep' for f in (scn, res, kit_map, air) if os.path.exists(f)}
    os.makedirs(LOGDIR, exist_ok=True)
    with kit_lock.held('h2_port_test_map %s %s' % (key, level), owner=key, kit='h2'):
        for f, k in keep.items():
            shutil.copy2(f, k)
        try:
            d = bytearray(open(scn, 'rb').read())
            if not profiles:
                names = [r[1] for r in profile_refs(d) if r[3] == PRIMARY][:2]
                profiles = [n for n in names if not n.startswith('ab_')]
            got = arm_profiles(d, weapon, profiles, rounds)
            if armed and os.path.exists(air):
                # NOT-NATIVE GUARD (the Plasma Repeater's Armed boot on Outskirts, 2026-11-22, user: 'I don't think
                # Sentinel or Flood exist on the map, which is a mistake we keep repeating' -- the Needle Rifle's B2
                # lesson too): Brutes / Drones added to a level's palette spawn, Flood and Sentinels do NOT. They are
                # armed only on a level whose own AI resource names one of theirs
                # a CHARACTER of theirs (objects\characters\flood*|sentinel*\ai\...): Outskirts names the Sentinel
                # BEAM (sentinel_aggressor\weapons\...) for its own reasons -- not a Sentinel
                import re
                raw = open(air, 'rb').read().lower()
                missing = [s for s in ('flood', 'sentinel') if s in armed
                           and not re.search(rb'objects\\characters\\' + s.encode() + rb'[a-z_]*\\ai\\', raw)]
                if missing and not a_all:
                    raise SystemExit('%s: %s not in this level (palette-added Flood / Sentinels never spawn) -- '
                                     'test them on a level that has them (%s)'
                                     % (level, ', '.join(missing), NATIVE_HINT))
                if missing:
                    armed = [s for s in armed if s not in missing]
                    print('   NOT TESTED HERE: %s -- not in this level (palette-added ones never spawn); test them on a '
                          'level that has them (%s)' % (', '.join(missing), NATIVE_HINT))
            if armed and replace:
                added = add_characters(d, armed)
                if os.path.exists(air):
                    ra = bytearray(open(air, 'rb').read())
                    added = add_characters_ai(ra, armed)
                    open(air, 'wb').write(bytes(ra))
                print('   character palette: %s' % (('+ ' + ', '.join(added)) if added
                                                     else 'every tested species already there'))
            if secondary:
                # --secondary <port key> (the SAW rework, 2026-10-26: 'the AR as a player weapon as
                # well'): another DONE port as the profiles' secondary instead of the Armed cheat
                sq = ports_h2.load(secondary)
                arm_profiles(d, R.weapon_path(sq), profiles, tuple((sq.get('test') or {}).get('rounds') or ()) or None,
                             slot=SECONDARY)
                print('   secondary: %s (the port %s)' % (R.weapon_path(sq).rsplit(chr(92), 1)[-1], secondary))
            elif armed:
                arm_profiles(d, CHEAT_WEAPON, profiles, CHEAT_ROUNDS, slot=SECONDARY)
                print('   cheat: + %s as the secondary (%d / %d rounds)'
                      % (CHEAT_WEAPON.rsplit(chr(92), 1)[-1], CHEAT_ROUNDS[0], CHEAT_ROUNDS[1]))
            busy = [R.weapon_path(q) for k, q in ports_h2.all_ports()
                    if k != key and q.get('status') != 'done']
            # the scenario's own palette copy too: tool builds in every tag it names
            gone_scn = R.neutralise(d, busy, in_scenario=True)
            open(scn, 'wb').write(bytes(d))
            print('%s: %s' % (level, ', '.join('%s -> %s' % (n, w.split('\\')[-1]) for n, w in got)))
            r = bytearray(open(res, 'rb').read())
            idx, new = R.add_palette(r, weapon)
            if secondary:
                R.add_palette(r, R.weapon_path(ports_h2.load(secondary)))
            gone = R.neutralise(r, busy) + gone_scn
            open(res, 'wb').write(bytes(r))
            print('   palette: the port #%d%s; neutralised %s' % (idx, ' (added)' if new else '',
                  ', '.join(x[1].split('\\')[-1] for x in gone) or 'nothing (no other port in progress)'))
            t0 = time.time()
            ok, msg = h2_batch.build_cache(level, LOGDIR)
            print('   build %s: %s (%.0f s)' % ('ok' if ok else 'FAILED', msg, time.time() - t0))
            if ok:
                os.makedirs(TEST_DIR, exist_ok=True)
                shutil.copy2(kit_map, os.path.join(TEST_DIR, level + '.map'))
                import h2_armed_test
                h2_armed_test.test_map(os.path.join(TEST_DIR, level + '.map'), weapon, armed,
                                       share, balanced=balanced, god=god, replace=replace,
                                       cheat=bool(armed), species_weapons=species_weapons,
                                       also=[R.weapon_path(ports_h2.load(secondary))] if secondary else ())
                if armed:
                    print('   (Armed = %s AI rows; shieldless Jackals, Grunt teach + half '
                          'rate, species skill)' % ('BALANCED' if balanced else 'DEFAULT'))
                # THE ARBITER'S FLASHLIGHT AS THE ENHANCER SHIPS IT (the Suppressor, C2 boots 3-4, 2026-12-08; user:
                # 'this is the flashlight fix and should be part of the tooling'): the kit gives his FP arms the Chief's
                # marker spot (-0.03, 0.06, 0.09: above and left of the crosshair) and only the patcher's
                # h2_arbiter_flashlight.apply moves it onto the view axis (and his 3P lights head -> flashlight). A test
                # map is never patched, so every Arbiter flashlight check saw the kit spot; ON here = the option's ON
                import h2_arbiter_flashlight
                import halo2_map
                tm = os.path.join(TEST_DIR, level + '.map')
                fm = halo2_map.Halo2Map(tm)
                line = h2_arbiter_flashlight.apply(fm, True)
                if line:
                    fm.save(tm)
                print('   %s' % (line or 'Arbiter flashlight: nothing to switch (no Arbiter in this level)'))
        finally:
            for f, k in keep.items():
                if f == kit_map and keep_kit_map:
                    os.remove(k)
                    continue
                shutil.copy2(k, f)
                os.remove(k)
            print('   kit restored (scenario, weapons resource, AI resource%s)'
                  % ('' if keep_kit_map else ', the kit\'s own .map output'))
    if not ok:
        raise SystemExit(1)
    return os.path.join(TEST_DIR, level + '.map')


def stage(key, level, built, force):
    info = stage_info()
    owner_check(info, level, key, force)
    live = os.path.join(MCC_MAPS, level + '.map')
    bak = os.path.join(STAGE_DIR, level + '.map')
    if level not in info:                 # never back up a staged copy over the real one
        os.makedirs(STAGE_DIR, exist_ok=True)
        shutil.copy2(live, bak)
        print('   live map backed up -> %s' % bak)
    shutil.copy2(built, live)
    info[level] = {'owner': key, 'since': time.strftime('%Y-%m-%d %H:%M')}
    save_stage(info)
    print('   STAGED %s live (%.0f MiB) -- boot it in CLASSIC; restore with: '
          'python h2_port_test_map.py %s --restore %s' % (level, os.path.getsize(live) / 2**20, key, level))


def restore(key, level, force):
    info = stage_info()
    owner_check(info, level, key, force)
    bak = os.path.join(STAGE_DIR, level + '.map')
    if level not in info or not os.path.exists(bak):
        raise SystemExit('%s is not staged' % level)
    shutil.copy2(bak, os.path.join(MCC_MAPS, level + '.map'))
    os.remove(bak)
    del info[level]
    save_stage(info)
    print('restored the live %s' % level)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key', nargs='?')
    ap.add_argument('--level')
    ap.add_argument('--profiles', default='')
    ap.add_argument('--rounds', default='')
    ap.add_argument('--stage', action='store_true')
    ap.add_argument('--restore')
    ap.add_argument('--status', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--keep-kit-map', action='store_true')
    ap.add_argument('--armed', default='', help='species whose squads spawn with the port')
    ap.add_argument('--share', type=float, default=1.0)
    ap.add_argument('--no-replace', action='store_true',
                    help='--armed: keep the level\'s own enemies (default: the squads nearest the '
                         'start become the tested types, 2 each)')
    ap.add_argument('--original', action='store_true',
                    help="the port's ORIGINAL numbers (the enhancer's Balanced box off); every "
                         'test is BALANCED by default')
    ap.add_argument('--secondary', help="another DONE port's key as the profiles' secondary weapon "
                                         "(Balanced too), instead of the Armed cheat Carbine")
    ap.add_argument('--with', dest='with_', default='',
                    help='--armed: SPECIES=WEAPON[,...] -- that species carries another palette weapon '
                         'instead of the port (e.g. grunt=needler)')
    ap.add_argument('--mortal', action='store_true',
                    help='NO god shield (every other port test has one: the Halo 1 rule)')
    a = ap.parse_args()
    if a.status:
        print(json.dumps(stage_info(), indent=1) or '{}')
        return
    if not a.key:
        raise SystemExit(__doc__)
    if a.restore:
        with kit_lock.held('h2_port_test_map %s --restore %s' % (a.key, a.restore), owner=a.key, kit='h2'):
            restore(a.key, level_name(a.restore), a.force)
        return
    cfg = ports_h2.load(a.key)
    level = level_name(a.level or (cfg.get('test') or {}).get('level') or
                       cfg['reservations'].get('test_level') or '')
    if not level:
        raise SystemExit('--level, please')
    rounds = tuple(int(x) for x in a.rounds.split(',')) if a.rounds else \
        tuple((cfg.get('test') or {}).get('rounds') or ()) or None
    profiles = [x.strip() for x in a.profiles.split(',') if x.strip()]
    armed = [x.strip() for x in a.armed.split(',') if x.strip()]
    if armed == ['all']:
        armed = list(ALL_ENEMIES)
    built = build(a.key, level, profiles, rounds, a.keep_kit_map, armed, a.share, god=not a.mortal,
                  replace=not a.no_replace, balanced=not a.original, secondary=a.secondary,
                  species_weapons=dict(x.strip().split('=', 1) for x in a.with_.split(',') if '=' in x),
                  armed_all=a.armed.strip() == 'all' if a.armed else False)
    print('test map: %s' % built)
    if a.stage:
        with kit_lock.held('h2_port_test_map %s --stage %s' % (a.key, level), owner=a.key, kit='h2'):
            stage(a.key, level, built, a.force)


if __name__ == '__main__':
    main()
