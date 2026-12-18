r"""Halo 2 INCURSION behaviour test A (INCURSION_ALL_GAMES.md §5 Phase 2 step 2; user, 2026-12-17:
'Halo 2 under the lock'): Cairo Station (01b) built from the kit with every missing species in its
character palette, the first fight's four Covenant waves turned into the test species.

    python h2_incursion_test.py build      # kit lock: palette + cheat Carbine, build, kit put back,
                                           # then the test layout on the built copy
    python h2_incursion_test.py layout [b|c] # test A's (B's, C's) layout from the untouched build (no rebuild)
    python h2_incursion_test.py deploy     # live 01b backed up (E:\HaloBackups\h2_port_test), test copied live
    python h2_incursion_test.py restore    # the live 01b put back
    python h2_incursion_test.py report     # the layout of the built test map

The KIT is never left changed: the scenario and weapons resource are restored byte-identical and the
kit's own 01b .map output put back (h2_port_test_map's pattern). No other level is rebuilt (user,
2026-12-17: no all-13 Halo 2 rebuild until every Halo 2 port is done).

THE QUESTION THIS BOOT ANSWERS FIRST: palette-added Flood and Sentinels never spawned in the Armed
tests (h2_port_test_map's guard, 2026-11-22), although every tag of theirs was in the built map. Those
tests wrote the ORIGINAL character's team (Covenant) on every converted squad; Halo 2 squads read
team 0 = 'the character's own team'. So waves 1-2 keep team 0 (Flood -> Flood, Sentinels -> Sentinel)
and wave 3 repeats the old Covenant team:

  wave 1  Flood Combat Elites (kept plasma pistols)            + Sentinels with their beam    own teams
  wave 2  Flood Combat Humans, carriers, infection swarms        + Sentinels KEEPING a plasma rifle
  wave 3  Flood Combat Elites + Sentinels (beam)                  on the COVENANT team (the old tests)
  wave 4  Jackals + Brutes (kept weapons, taught the Armed way), a Hunter, a Sentinel Enforcer

Each wave comes through the blasted bulkhead once the one before is almost dead (01b's 1st_waves
script). Every location spawns (normal = insane count = locations). God shield, Covenant Carbine
x1000 as the secondary, run x2 (the Armed test rules). Classic graphics only (a rebuilt H2 map).

TEST B (user, 2026-12-18: 'test changing their factions again, the faction skulls depend on it' and
the species not told apart in A) -- the same build, `layout b`; every wave ONE look, teams WRITTEN:

  start   the floor Marines -> an allied Flood Combat Elite, Sentinel, Elite   team Human (2)
  wave 1  Brutes only (kept plasma pistols / rifles)                           own team
  wave 2  Flood Combat Elites (team Flood 4) + small Sentinels (team Sentinel 5, beam)
  wave 3  hostile Marines (team Heretic 6 = Halo 2's Betrayal team) + big Sentinel Enforcers (5)
  wave 4  Flood Combat Humans + carriers on the COVENANT team (3) beside Jackals + a Hunter (own)

TEST C (user, 2026-12-18, after B: Sentinels sat still, hostile Marines stood passive at the upper
door, wave 4's Flood-vs-Jackal not seen) -- the same build, `layout c`:

  zone `1st` (the whole first fight) gets an AIRBORNE COPY of every ground firing position: lifted
          LIFT wu, ground-point bit 0x40 cleared, cover bits kept (Sacred Icon's own Sentinel
          positions are exactly that: 0x40 clear, cover bits set). Each area's run is rebuilt
          (originals, then copies) and its start / count / mean / deviation rewritten; the block
          is relocated to the end of the map (grow_block). 01b's `1st`: 4 of 406 were airborne.
  start   the floor Marines -> three allied Sentinels (team Human, beam)        do they fly?
  wave 1  hostile Marines from the FLOOR spawn (team Heretic 6, Battle Rifles)  attack now?
  wave 2  Sentinels (team Sentinel, beam)                                        do they fly?
  wave 3  Sentinels from the upper door (team Sentinel, beam)                    fly down?
  wave 4  as B: Flood Humans + carriers on the COVENANT team beside Jackals + a Hunter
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
import h2_port_test_map as T  # noqa: E402
import kit_lock  # noqa: E402
import ports_h2  # noqa: E402

LEVEL = '01b_spacestation'
OWNER = 'incursion'
TEST_DIR = os.path.join(h2_batch.MAPS_OUT, 'incursion_test')
TEST_MAP = os.path.join(TEST_DIR, LEVEL + '.map')
BUILT = TEST_MAP + '.built'           # the build as tool wrote it, before the test layout
LOGDIR = os.path.join(HERE, 'out', 'h2logs_incursion_test')
REPORT = os.path.join(HERE, 'reports', 'h2_incursion_test.jsonl')
BS = chr(92)


def char(folder, name=None):
    return BS.join(['objects', 'characters', folder, 'ai', name or folder])


#: every species the test fields that Cairo Station's palette lacks
CHARS = {
    'jackal': char('jackal'), 'brute': char('brute'), 'hunter': char('hunter'),
    'flood_elite': char('floodcombat_elite'), 'flood_human': char('floodcombat_human', 'flood_combat_human'),
    'carrier': char('floodcarrier', 'flood_carrier'), 'infection': char('flood_infection'),
    'sentinel': char('sentinel_aggressor'), 'enforcer': char('sentinel_enforcer'),
}
BEAM = BS.join(['objects', 'characters', 'sentinel_aggressor', 'weapons', 'beam', 'sentinel_aggressor_beam'])
BR = BS.join(['objects', 'weapons', 'rifle', 'battle_rifle', 'battle_rifle'])
#: native to Cairo Station: fielded by test B, never added
NATIVE = {'elite': char('elite'), 'marine': char('marine')}
#: squad Team (enemy_count.TEAM_NAMES): 0 = the character's own
OWN, HUMAN, COVENANT, FLOOD, SENTINEL, HERETIC = 0, 2, 3, 4, 5, 6
TEAM_NAME = {0: 'own (0)', 2: 'Human (2)', 3: 'Covenant (3)', 4: 'Flood (4)', 5: 'Sentinel (5)', 6: 'Heretic (6)'}
KEEP, NONE = 'keep', 'none'           # weapon: the squad's own / -1 (Hunter's arm gun, Enforcer, Flood forms)
                                      # / any other value: that weapon's tag path
SWARM = 3                             # infection forms per location (06b's own use 2-3)

#: (squad, species dealt round robin over its locations, team, weapon)
LAYOUT = (
    ('1st_cov_wv1_grt', ('flood_elite',), OWN, KEEP),
    ('1st_cov_wv1_elt', ('sentinel',), OWN, BEAM),
    ('1st_cov_wv2_grt', ('flood_human', 'carrier', 'infection'), OWN, KEEP),
    ('1st_cov_wv2_elt', ('sentinel',), OWN, KEEP),
    ('1st_cov_wv3_grt', ('flood_elite',), COVENANT, KEEP),
    ('1st_cov_wv3_elt', ('sentinel',), COVENANT, BEAM),
    ('1st_cov_wv4_grt', ('jackal', 'brute'), OWN, KEEP),
    ('1st_cov_wv4_cmp', ('hunter',), OWN, NONE),
    ('1st_cov_wv4_elt', ('enforcer',), OWN, NONE),
)
#: test B: the faction changes the faction skulls make (an ally of another species stays on the
#: player's side; Insurrection's hostile Humans take Betrayal's team), each wave one look
LAYOUT_B = (
    ('1st_hum_floor_mar', ('flood_elite', 'sentinel', 'elite'), HUMAN, KEEP),
    ('1st_cov_wv1_grt', ('brute',), OWN, KEEP),
    ('1st_cov_wv1_elt', ('brute',), OWN, KEEP),
    ('1st_cov_wv2_grt', ('flood_elite',), FLOOD, KEEP),
    ('1st_cov_wv2_elt', ('sentinel',), SENTINEL, BEAM),
    ('1st_cov_wv3_grt', ('marine',), HERETIC, KEEP),
    ('1st_cov_wv3_elt', ('enforcer',), SENTINEL, NONE),
    ('1st_cov_wv4_grt', ('flood_human', 'carrier'), COVENANT, KEEP),
    ('1st_cov_wv4_cmp', ('hunter',), OWN, NONE),
    ('1st_cov_wv4_elt', ('jackal',), OWN, KEEP),
)
#: test C: do Sentinels fly once their zone has airborne positions; do hostile Marines attack from a
#: reachable spawn; wave 4 again so the Flood-vs-Jackal question gets its look
LAYOUT_C = (
    ('1st_hum_floor_mar', ('sentinel',), HUMAN, BEAM),
    ('1st_cov_wv1_grt', ('marine',), HERETIC, BR),
    ('1st_cov_wv1_elt', ('marine',), HERETIC, BR),
    ('1st_cov_wv2_grt', ('sentinel',), SENTINEL, BEAM),
    ('1st_cov_wv2_elt', ('sentinel',), SENTINEL, BEAM),
    ('1st_cov_wv3_grt', ('sentinel',), SENTINEL, BEAM),
    ('1st_cov_wv3_elt', ('sentinel',), SENTINEL, BEAM),
    ('1st_cov_wv4_grt', ('flood_human', 'carrier'), COVENANT, KEEP),
    ('1st_cov_wv4_cmp', ('hunter',), OWN, NONE),
    ('1st_cov_wv4_elt', ('jackal',), OWN, KEEP),
)
LAYOUTS = {'a': LAYOUT, 'b': LAYOUT_B, 'c': LAYOUT_C}
#: tests whose zone gets airborne copies of its ground firing positions
AIRBORNE = {'c': ('1st',)}
LIFT = 3.0                            # wu; ODST's settled lift (user: 'a bit lower' than 4.5)
NO_WEAPON = ('carrier', 'infection', 'hunter', 'enforcer')
TEACH_AS = {'jackal': 'Jackal', 'brute': 'Brute'}

SQ, SQ_ES, LOCS, LOC_ES = 0x160, 0x74, 0x48, 0x64
#: zones (scnr +0x168, 0x38): firing positions +0x28 (0x20: position, ref frame +0xC, flags +0xE --
#: 0x40 ground point --, area +0x10), areas +0x30 (0x88: runtime mean point +0x24, deviation +0x34,
#: start / count +0x38 / +0x3A -- an area's positions are one run, as in ODST)
ZONES, ZONE_ES, ZONE_FP, ZONE_AR = 0x168, 0x38, 0x28, 0x30
FP_ES, FP_FLAGS, FP_AREA, GROUND = 0x20, 0xE, 0x10, 0x40
AR_ES, AR_MEAN, AR_SD, AR_RUN = 0x88, 0x24, 0x34, 0x38
SQ_TEAM, SQ_N, SQ_N_INSANE, SQ_CHAR, SQ_W, SQ_W2 = 0x24, 0x2C, 0x2E, 0x36, 0x3C, 0x3E
LOC_CHAR, LOC_W, LOC_W2, LOC_SWARM, LOC_VARIANT = 0x20, 0x22, 0x24, 0x2E, 0x30


def scenario():
    return T.scenario(LEVEL)


def add_characters(d):
    """Each CHARS path appended to the scenario's Character Palette unless it is there (01b has no
    master AI resource, so the scenario's palette is the one tool builds)."""
    at = L._loose(0x178)
    added = []
    for path in CHARS.values():
        if path.encode('latin-1') + b'\0' in d:
            continue
        L.insert_element(d, at, 16, L.make_tagref(b'char', path), paths=(path,), tagref_offsets=(0,))
        added.append(path.rsplit(BS, 1)[-1])
    return added


def build():
    scn, res = scenario(), R.resource(LEVEL)
    air = T.ai_resource(LEVEL)
    if os.path.exists(air):
        raise SystemExit('%s has a master AI resource now -- its palette is the one tool builds' % LEVEL)
    kit_map = os.path.join(h2_batch.MAPS_OUT, LEVEL + '.map')
    keep = {f: f + '.incursion_keep' for f in (scn, res, kit_map) if os.path.exists(f)}
    os.makedirs(LOGDIR, exist_ok=True)
    ok = False
    with kit_lock.held('h2_incursion_test build %s' % LEVEL, owner=OWNER, kit='h2'):
        for f, k in keep.items():
            shutil.copy2(f, k)
        try:
            d = bytearray(open(scn, 'rb').read())
            added = add_characters(d)
            print('%s: character palette + %s' % (LEVEL, ', '.join(added) or 'nothing (all there)'))
            names = [r[1] for r in T.profile_refs(d) if r[3] == T.PRIMARY][:2]
            profiles = [n for n in names if not n.startswith('ab_')]
            T.arm_profiles(d, T.CHEAT_WEAPON, profiles, T.CHEAT_ROUNDS, slot=T.SECONDARY)
            print('   cheat: Covenant Carbine as the secondary of %s' % ', '.join(profiles))
            # a parallel port session's in-progress tags must never fail this build (h2_port_test_map)
            busy = [R.weapon_path(q) for _k, q in ports_h2.all_ports() if q.get('status') != 'done']
            gone = R.neutralise(d, busy, in_scenario=True)
            open(scn, 'wb').write(bytes(d))
            r = bytearray(open(res, 'rb').read())
            gone += R.neutralise(r, busy)
            open(res, 'wb').write(bytes(r))
            print('   neutralised (ports not done): %s' % (', '.join(sorted({x[1].split(BS)[-1] for x in gone}))
                                                       or 'nothing'))
            t0 = time.time()
            ok, msg = h2_batch.build_cache(LEVEL, LOGDIR)
            print('   build %s: %s (%.0f s)' % ('ok' if ok else 'FAILED', msg, time.time() - t0))
            if ok:
                os.makedirs(TEST_DIR, exist_ok=True)
                shutil.copy2(kit_map, BUILT)
        finally:
            for f, k in keep.items():
                shutil.copy2(k, f)
                os.remove(k)
            print('   kit restored (scenario, weapons resource, the kit\'s own %s.map)' % LEVEL)
    if not ok:
        raise SystemExit(1)
    relayout()


def relayout(test='a'):
    """The test layout on a fresh copy of the untouched build (BUILT), so it can be redone
    without a rebuild (the cheat and god shield multiply, they must not run twice)."""
    if not os.path.exists(BUILT):
        raise SystemExit('no untouched build -- run build')
    shutil.copy2(BUILT, TEST_MAP)
    layout(TEST_MAP, test)


def _h(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def layout(path, test='a'):
    import halo_patch as hp
    import h2_armed_test as A
    import h2_enemy_weapons as E
    m = hp.open_map(path, 'Halo 2')
    base = hp._scnr_base(m)
    cp = m.follow_all(base, [0x178], [0x8], 'all')
    cidx = {(hp._tag_name_by_id(m, m.u32(e + 4)) or '').lower(): i for i, e in enumerate(cp)}
    wp = m.follow_all(base, [0x98], [0x28], 'all')
    wnames = [(hp._tag_name_by_id(m, m.u32(e + 4)) or '') for e in wp]
    widx = {w.lower(): i for i, w in enumerate(wnames)}
    chars = dict(CHARS, **NATIVE)
    missing = [k for k, p in chars.items() if p.lower() not in cidx]
    paths = {w for _n, _s, _t, w in LAYOUTS[test] if w not in (KEEP, NONE)}
    missing += sorted(p.rsplit(BS, 1)[-1] for p in paths if p.lower() not in widx)
    if missing:
        raise SystemExit('not in the built map: %s' % ', '.join(missing))
    squads = {bytes(m.data[s:s + 0x20]).split(b'\0')[0].decode('latin-1'): s
              for s in m.follow_all(base, [SQ], [SQ_ES], 'all')}
    rows, taught = [], {}
    for name, species, team, weapon in LAYOUTS[test]:
        sq = squads.get(name)
        if sq is None:
            raise SystemExit('%s: no squad %s' % (LEVEL, name))
        locs = m.follow_all(sq, [LOCS], [LOC_ES], 'all')
        old_w, old_w2 = _h(m, sq + SQ_W), _h(m, sq + SQ_W2)
        # a squad mixing armed and weaponless species (wave 2: Flood Humans beside carriers and
        # infection forms) carries the kept weapon on the armed species' OWN locations and none
        # as the squad default, so no carrier or infection form is handed a gun
        mixed = weapon == KEEP and any(s in NO_WEAPON for s in species)
        got = []
        for k, loc in enumerate(locs):
            s = species[k % len(species)]
            struct.pack_into('<h', m.data, loc + LOC_CHAR, cidx[chars[s].lower()])
            struct.pack_into('<I', m.data, loc + LOC_VARIANT, 0)
            struct.pack_into('<h', m.data, loc + LOC_SWARM, SWARM if s == 'infection' else 0)
            if s in NO_WEAPON or weapon != KEEP:
                struct.pack_into('<hh', m.data, loc + LOC_W, -1, -1)
            elif mixed and _h(m, loc + LOC_W) < 0:
                struct.pack_into('<hh', m.data, loc + LOC_W, old_w, old_w2)
            got.append(s)
        struct.pack_into('<h', m.data, sq + SQ_CHAR, cidx[chars[species[0]].lower()])
        if weapon not in (KEEP, NONE):
            struct.pack_into('<hh', m.data, sq + SQ_W, widx[weapon.lower()], -1)
        elif weapon == NONE or mixed or all(s in NO_WEAPON for s in species):
            struct.pack_into('<hh', m.data, sq + SQ_W, -1, -1)
        struct.pack_into('<h', m.data, sq + SQ_TEAM, team)
        struct.pack_into('<hh', m.data, sq + SQ_N, len(locs), len(locs))
        w = old_w if mixed else _h(m, sq + SQ_W)
        if weapon == KEEP and w >= 0:
            for s in species:
                if s in TEACH_AS:
                    taught.setdefault(TEACH_AS[s], set()).add(wnames[w])
        rows.append({'squad': name, 'locations': len(locs), 'species': got,
                     'team': TEAM_NAME[team],
                     'weapon': wnames[w].rsplit(BS, 1)[-1] if w >= 0 else '-1 (own)',
                     'was': wnames[old_w].rsplit(BS, 1)[-1] if old_w >= 0 else '-1'})
    teach = []
    for enemy, ws in sorted(taught.items()):
        teach += E.teach(m, hp, enemy, sorted(ws)) + E.teach_type(m, hp, enemy, sorted(ws))
    air = [airborne(m, base, z) for z in AIRBORNE.get(test, ())]
    god = A.god_shield(m)
    cheat = A.cheat_map(m)
    m.save(path)
    for r in rows:
        print('   %-17s %d loc  %-34s team %-12s weapon %s (was %s)' % (
            r['squad'], r['locations'], ', '.join(r['species']), r['team'], r['weapon'], r['was']))
    for t in teach:
        print('   %s %s: %s' % ('ok  ' if t.get('ok') else 'FAIL', t['field'], t.get('reason', '')))
    for a in air:
        print('   zone %(zone)s: %(before)d firing positions (%(air_before)d airborne) + %(copies)d airborne '
              'copies, %(areas)d areas re-run, lift %(lift).1f wu' % a)
    print('   god shield: %s; cheat: %s' % (', '.join(god) or 'NO player model', '; '.join(cheat) or 'NOTHING'))
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'a') as f:
        f.write(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M'), 'level': LEVEL, 'test': test, 'map': path,
                            'bytes': os.path.getsize(path), 'squads': rows, 'airborne': air,
                            'condition': 'built test map, before the boot'}) + '\n')


def _zone(m, base, name):
    for i in range(m.i32(base + ZONES)):
        z = m.p2o(m.u32(base + ZONES + 4)) + i * ZONE_ES
        if bytes(m.data[z:z + 32]).split(b'\0')[0].decode('latin-1') == name:
            return z
    raise SystemExit('%s: no zone %s' % (LEVEL, name))


def _runs(m, z):
    """[(area element offset, start, count)] and the firing position records."""
    n, fb = m.i32(z + ZONE_FP), m.p2o(m.u32(z + ZONE_FP + 4))
    na, ab = m.i32(z + ZONE_AR), m.p2o(m.u32(z + ZONE_AR + 4))
    recs = [bytes(m.data[fb + i * FP_ES:fb + (i + 1) * FP_ES]) for i in range(n)]
    return [(ab + a * AR_ES,) + struct.unpack_from('<hh', m.data, ab + a * AR_ES + AR_RUN) for a in range(na)], recs


def _mean_sd(recs):
    P = [struct.unpack_from('<3f', r, 0) for r in recs]
    c = len(P)
    mean = [sum(p[k] for p in P) / c for k in range(3)]
    return mean, (sum(sum((p[k] - mean[k]) ** 2 for k in range(3)) for p in P) / c) ** 0.5


def airborne(m, base, name):
    """Every ground firing position of zone `name` gets an airborne copy in its own area's run
    (odst_fpos_airborne's recipe, on the BUILT map: H2 tool output needs no re-fix, the copies
    are written after it). Checks first that every area's run holds exactly its positions and
    that the recomputed mean / deviation of the untouched runs match tool's (the field check)."""
    z = _zone(m, base, name)
    runs, recs = _runs(m, z)
    area = [struct.unpack_from('<h', r, FP_AREA)[0] for r in recs]
    for a, (ae, st, c) in enumerate(runs):
        if c and (st < 0 or st + c > len(recs) or any(area[k] != a for k in range(st, st + c))
                  or area.count(a) != c):
            raise SystemExit('zone %s area %d: run %d+%d is not its own positions' % (name, a, st, c))
        if c:
            mean, sd = _mean_sd(recs[st:st + c])
            have = struct.unpack_from('<3f', m.data, ae + AR_MEAN) + struct.unpack_from('<f', m.data, ae + AR_SD)
            if max(abs(x - y) for x, y in zip(mean + [sd], have)) > 0.01:
                raise SystemExit('zone %s area %d: mean / deviation fields are not where expected (%s vs %s)'
                                 % (name, a, [round(x, 3) for x in mean + [sd]], [round(x, 3) for x in have]))
    new, spans, copies = bytearray(), [], 0
    for a, (ae, st, c) in enumerate(runs):
        own = recs[st:st + c] if c else []
        add = []
        for r in own:
            fl = struct.unpack_from('<H', r, FP_FLAGS)[0]
            if not fl & GROUND:
                continue
            r = bytearray(r)
            x, y, zz = struct.unpack_from('<3f', r, 0)
            struct.pack_into('<3f', r, 0, x, y, zz + LIFT)
            struct.pack_into('<H', r, FP_FLAGS, fl & ~GROUND)
            add.append(bytes(r))
        spans.append((ae, len(new) // FP_ES, own + add))
        new += b''.join(own + add)
        copies += len(add)
    placed = {k for _ae, st, c in runs if c for k in range(st, st + c)}
    new += b''.join(recs[k] for k in range(len(recs)) if k not in placed)      # area-less, kept last
    if not copies:
        return {'zone': name, 'before': len(recs), 'air_before': 0, 'copies': 0, 'areas': 0, 'lift': LIFT}
    off = m.grow_block(z, ZONE_FP, FP_ES, [bytes(FP_ES)] * copies)
    assert m.i32(z + ZONE_FP) * FP_ES == len(new)
    m.data[off:off + len(new)] = new
    for ae, st, rs in spans:
        if not rs:
            continue
        mean, sd = _mean_sd(rs)
        struct.pack_into('<3f', m.data, ae + AR_MEAN, *mean)
        struct.pack_into('<f', m.data, ae + AR_SD, sd)
        struct.pack_into('<hh', m.data, ae + AR_RUN, st, len(rs))
    return {'zone': name, 'before': len(recs), 'copies': copies, 'lift': LIFT,
            'air_before': sum(1 for r in recs if not struct.unpack_from('<H', r, FP_FLAGS)[0] & GROUND),
            'areas': sum(1 for _ae, _st, rs in spans if rs)}


def report():
    import halo_patch as hp
    m = hp.open_map(TEST_MAP, 'Halo 2')
    base = hp._scnr_base(m)
    cp = m.follow_all(base, [0x178], [0x8], 'all')
    cn = [(hp._tag_name_by_id(m, m.u32(e + 4)) or '').rsplit(BS, 1)[-1] for e in cp]
    wp = m.follow_all(base, [0x98], [0x28], 'all')
    wn = [(hp._tag_name_by_id(m, m.u32(e + 4)) or '').rsplit(BS, 1)[-1] for e in wp]
    want = {n for lay in LAYOUTS.values() for n, *_r in lay}
    for name in sorted({z for zs in AIRBORNE.values() for z in zs}):
        runs, recs = _runs(m, _zone(m, base, name))
        air = sum(1 for r in recs if not struct.unpack_from('<H', r, FP_FLAGS)[0] & GROUND)
        print('zone %s: %d firing positions, %d airborne, %d areas' % (name, len(recs), air, len(runs)))
    for sq in m.follow_all(base, [SQ], [SQ_ES], 'all'):
        nm = bytes(m.data[sq:sq + 0x20]).split(b'\0')[0].decode('latin-1')
        if nm not in want:
            continue
        locs = m.follow_all(sq, [LOCS], [LOC_ES], 'all')
        w = _h(m, sq + SQ_W)
        print('%-17s team %d  n %d/%d  weapon %-16s %s' % (
            nm, _h(m, sq + SQ_TEAM), _h(m, sq + SQ_N), _h(m, sq + SQ_N_INSANE), wn[w] if w >= 0 else -1,
            ', '.join('%s%s' % (cn[_h(m, l + LOC_CHAR)], ' x%d' % _h(m, l + LOC_SWARM) if _h(m, l + LOC_SWARM) else '')
                      for l in locs)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('verb', choices=('build', 'layout', 'deploy', 'restore', 'report'))
    ap.add_argument('test', nargs='?', choices=sorted(LAYOUTS), default='a', help='layout: which test (a, b, c)')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    if a.verb == 'build':
        build()
    elif a.verb == 'layout':
        relayout(a.test)
    elif a.verb == 'report':
        report()
    elif a.verb == 'deploy':
        if not os.path.exists(TEST_MAP):
            raise SystemExit('no test map -- build first')
        with kit_lock.held('h2_incursion_test deploy', owner=OWNER, kit='h2'):
            T.stage(OWNER, LEVEL, TEST_MAP, a.force)
    else:
        with kit_lock.held('h2_incursion_test restore', owner=OWNER, kit='h2'):
            T.restore(OWNER, LEVEL, a.force)


if __name__ == '__main__':
    main()
