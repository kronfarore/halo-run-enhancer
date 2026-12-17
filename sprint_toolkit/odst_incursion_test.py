r"""odst_incursion_test.py -- ODST behaviour test for the Incursion species (INCURSION_ALL_GAMES.md).

v2 (2026-12-16): GROUPS below -- Sentinels with AIRBORNE firing positions made in their task
areas (airborne()), the Flood combat forms and the sword Elite not met in boot 1, infection
forms beside a native squad (corpses to reanimate), the cheat on the Magnum. v1 = GROUPS_V1.

ODST ships every Flood form, four Elites and the Sentinel aggressor in the character palette,
resident in every zone set (MCC's dz_mp_globals) on 8 of 9 levels, and no level fields them
(species census, 2026-12-15). This builds halo3odst\maps\<level>_incursion_test.map from the
patcher BASELINE, so that one boot answers:

  1. does each never-fielded species SPAWN and ACT on an ODST level (Flood combat forms of
     every kind, infection forms, carriers, the three pure forms, Elites, Sentinels)?
  2. do whole squads of different factions FIGHT each other: each converted squad gets its
     faction's team on the squad (+0x24, the field ODST's Betrayal writes, confirmed in game):
     Flood 4, Covenant 3 (the Elites; the level's Brutes are Prophet 7), Sentinel 5;
  3. weapons: Elites hold Covenant guns, some Flood combat forms are handed one, the rest go
     unarmed as Halo 3 ships most of them (-1).

THE LAYOUT: the hostile on-foot squads, nearest the first player start first, are dealt the
GROUPS in turn -- one whole squad per group, every cell of it: Flood combat, Elites, Flood pure,
Sentinels, Flood infection + carriers, then one squad LEFT NATIVE (Brutes / Grunts / Jackals,
so every faction has the level's own enemies to fight). Inside a group the cells cycle through
its cases. A cell shared with an earlier squad keeps what it was dealt, and its squad joins that
group. Squads the scripts load into a vehicle (Phantom drops) and vehicle cells stay as they are.
Infection cells get x4 their count.

Plus the Armed test's god shield, the Carbine cheat (secondary, x1000) and run / sneak x2.

    python sprint_toolkit/odst_incursion_test.py [level] [version] [--source MAP]
                                     (default sc120, Kizingo Boulevard, from the E: baseline)
    sprint_toolkit\odst_incursion_test.cmd deploy | restore [level]
"""
import contextlib
import io
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import halo_patch as hp            # noqa: E402
import h3_enemy_weapons as ew      # noqa: E402
import enemy_count as ec           # noqa: E402
import odst_armed_test as oat      # noqa: E402

BS = chr(92)
GAME = 'Halo 3: ODST'
BASELINE = r'E:\HaloBaselines\halo3odst\maps'
MAPS = os.path.join(os.path.dirname(ROOT), 'halo3odst', 'maps')
C = 'objects' + BS + 'characters' + BS
W = 'objects' + BS + 'weapons' + BS


def _c(folder, leaf=None):
    return C + folder + BS + 'ai' + BS + (leaf or folder)


def _w(p):
    return W + p.replace('/', BS)


AR = _w('rifle/assault_rifle/assault_rifle')
SMG = _w('rifle/smg_silenced/smg_silenced')
SPIKER = _w('rifle/spike_rifle/spike_rifle')
PR = _w('rifle/plasma_rifle/plasma_rifle')
CARBINE = _w('rifle/covenant_carbine/covenant_carbine')
NEEDLER = _w('pistol/needler/needler')
SWORD = _w('melee/energy_blade/energy_blade')
TEAM = {'flood': 4, 'covenant': 3, 'sentinel': 5}

#: group -> (team, [(label, character, weapon or None = unarmed, count multiplier)])
#: v1 (boot 1, 2026-12-16) -- confirmed: Elites, pure forms (ranged morphed into tanks),
#: infection forms, carriers, Flood combat Elites, infighting by squad team. Kept for the record.
GROUPS_V1 = (
    ('Flood combat', 'flood', (
        ('combat Human, unarmed', _c('floodcombat_human', 'flood_combat_human'), None, 1),
        ('combat ODST + Silenced SMG', _c('floodcombat_human', 'flood_combat_odst'), SMG, 1),
        ('combat Brute, unarmed', _c('floodcombat_brute'), None, 1),
        ('combat Brute + Spiker', _c('floodcombat_brute'), SPIKER, 1),
        ('combat Brute heavy', _c('floodcombat_brute', 'floodcombat_brute_heavy'), None, 1),
        ('combat Brute stealth', _c('floodcombat_brute', 'floodcombat_brute_stealth'), None, 1),
        ('combat Elite + Plasma Rifle', _c('floodcombat_elite'), PR, 1),
        ('combat Elite shielded', _c('floodcombat_elite', 'floodcombat_elite_shielded'), None, 1),
        ('combat civilian', _c('floodcombat_civilian', 'flood_combat_civilian'), None, 1))),
    ('Elites', 'covenant', (
        ('Elite + Plasma Rifle', _c('elite'), PR, 1),
        ('Elite major + Carbine', _c('elite', 'elite_major'), CARBINE, 1),
        ('Elite spec-ops + Needler', _c('elite', 'elite_specops'), NEEDLER, 1),
        ('Elite spec-ops commander + Energy Sword', _c('elite', 'elite_specops_commander'), SWORD, 1))),
    ('Flood pure', 'flood', (
        ('pure ranged', _c('flood_ranged', 'flood_pureform_ranged'), None, 1),
        ('pure stalker', _c('flood_stalker', 'flood_pureform_stalker'), None, 1),
        ('pure tank', _c('flood_tank', 'flood_pureform_tank'), None, 1))),
    ('Sentinels', 'sentinel', (
        ('Sentinel aggressor', _c('sentinel_aggressor'), None, 1),)),
    ('Flood infection', 'flood', (
        ('infection forms x4', _c('flood_infection'), None, 4),
        ('carrier', _c('floodcarrier', 'flood_carrier'), None, 1))),
    ('native', None, ()),
)
PP = _w('pistol/plasma_pistol/plasma_pistol')
#: v2 (user, 2026-12-16): the species not met in boot 1, the Sentinels with AIRBORNE
#: positions (see airborne()), infection forms next to native Brutes (corpses to revive),
#: no Carbine on anyone (the cheat moved to the Magnum)
FLOOD_COMBAT_V2 = (
    ('combat Human, unarmed', _c('floodcombat_human', 'flood_combat_human'), None, 1),
    ('combat ODST + Silenced SMG', _c('floodcombat_human', 'flood_combat_odst'), SMG, 1),
    ('combat Brute, unarmed', _c('floodcombat_brute'), None, 1),
    ('combat Brute + Spiker', _c('floodcombat_brute'), SPIKER, 1),
    ('combat Brute heavy', _c('floodcombat_brute', 'floodcombat_brute_heavy'), None, 1),
    ('combat Brute stealth', _c('floodcombat_brute', 'floodcombat_brute_stealth'), None, 1),
    ('combat civilian', _c('floodcombat_civilian', 'flood_combat_civilian'), None, 1))
GROUPS_V2 = (
    ('Sentinels', 'sentinel', (
        ('Sentinel aggressor', _c('sentinel_aggressor'), None, 1),)),
    ('Flood combat', 'flood', FLOOD_COMBAT_V2),
    ('Elites', 'covenant', (
        ('Elite spec-ops commander + Energy Sword', _c('elite', 'elite_specops_commander'), SWORD, 1),
        ('Elite + Plasma Rifle', _c('elite'), PR, 1),
        ('Elite major + Plasma Pistol', _c('elite', 'elite_major'), PP, 1),
        ('Elite spec-ops + Needler', _c('elite', 'elite_specops'), NEEDLER, 1))),
    ('Flood combat (2)', 'flood', FLOOD_COMBAT_V2[3:] + FLOOD_COMBAT_V2[:3]),
    ('native', None, ()),
    ('Flood infection', 'flood', (
        ('infection forms x4', _c('flood_infection'), None, 4),
        ('carrier', _c('floodcarrier', 'flood_carrier'), None, 1))),
)
#: v2 boot (user, 2026-12-16): Flood Brutes / Humans, the sword Elites, infection forms
#: REVIVING a Brute and an Elite all confirmed; the Sentinels could not be judged -- the
#: level's own enemies kill the test species near the start. v3 = SENTINELS ONLY: every
#: hostile on-foot squad among the NEAREST_ONLY nearest becomes Sentinels in lifted areas,
#: and nothing else changes, so no vanilla squad stands beside them at the start.
GROUPS_V3 = (
    ('Sentinels', 'sentinel', (
        ('Sentinel aggressor', _c('sentinel_aggressor'), None, 1),)),
)
#: v3 boot (user, 2026-12-17): "more indicative, not enough" -- the Sentinels settle near the
#: ground and stay; they do not fire at longer ranges and are not aggressive. Measured
#: (2026-12-17): ODST's Sentinel character is Halo 3's byte for byte; it may use ground AND
#: airborne positions (Halo 3's own Sentinel objectives mix both, 070 mostly ground, and
#: Halo 3's airborne points sit near ground height); ai\generic's sentinel_gun row (both
#: games) caps Maximum Firing Range at 8 wu, combat range 4-8 (Carbine 23, Plasma Rifle 14).
#: v4 = v3 with EVERY position of their areas airborne, lifted AIR_LIFT_V4 (Coastal Highway's
#: median 4.5), and the sentinel_gun row's ranges raised (SENTINEL_RANGES).
VERSIONS = {'v1': (GROUPS_V1, None), 'v2': (GROUPS_V2, None), 'v3': (GROUPS_V3, 12),
            'v4': (GROUPS_V3, 12), 'v5': ((), 0)}
#: v4 boot (user, 2026-12-17): "a lot better", fine for implementation with the raised range.
#: v5 = the OPPOSITE question: what do GROUND units do with airborne positions? No species
#: changes; the level's own squads near the start keep their characters, and their objectives'
#: areas are lifted per V5_OBJECTIVES (sc120 objective index -> every Nth position airborne):
#:   0 = the nearest fights (Jackals, Brute Captains + Grunts, 16-27 wu): ALL airborne
#:   4 = Jackal snipers, Brute + Grunt squads, Shades (22-46 wu): HALF airborne
#:   2 = snipers, Brute + Grunt squad, a Shade (38-48 wu): untouched control (4 of its areas
#:       are objective 0's and go all airborne with it)
#: The Marines' objective 1 shares 3 areas with objective 0.
V5_OBJECTIVES = {0: 1, 4: 2}
#: v5 boot (user, 2026-12-17): ALL-airborne areas -> the ground squads there do not move (the
#: mirror of the static Sentinels); HALF-airborne and untouched areas -> normal behaviour.
#: ODST's Movement Flags bit 15 'Only Use Aerial Firing Positions' is REAL in ODST: its
#: Engineer carries it (0x8200 = bit 15 + Has Flying Mode); Halo 3's plugin and characters
#: have no such bit. v6 = flyers and ground units SHARING half-airborne areas: the nearest
#: squads alternate Sentinels / native, their objectives' areas get every second position
#: airborne, the Sentinel character gets bit 15 (only that -- one change), and the v4 range.
GROUPS_V6 = (
    ('Sentinels', 'sentinel', (
        ('Sentinel aggressor', _c('sentinel_aggressor'), None, 1),)),
    ('native', None, ()),
)
VERSIONS['v6'] = (GROUPS_V6, 10)
#: v6 boot (user, 2026-12-17): "useable". KIT DUPLICATION pilot (INCURSION_ALL_GAMES.md, D0):
#: odst_fpos_airborne.py gave every ground position of sc120's kit scenario an airborne copy
#: (+3.0 wu, 79% under the 2048 cap) and the level was rebuilt. d0 = v6's layout on THAT
#: build (`--source`), with NO lifting: Sentinels (bit 15, v4 range) and native squads share
#: areas that hold both kinds. One boot: do the Sentinels fly and the ground squads move?
VERSIONS['d0'] = (GROUPS_V6, 10)
#: d0 boot (user, 2026-12-17): confirmed; D1 shipped all nine (Kikowani Station sc150 got the 44
#: characters MCC's dz_mp_globals gives the other eight). k1 = Kikowani's first boot on the
#: shipped D1 baseline: memory per zone set with all of them resident (they load whether
#: fielded or not), each new kind fielded once, Sentinels bit 15 + v4 range on the
#: shipped airborne copies, nothing lifted.
#: Kikowani has only 5 hostile squads with spawn points (the rest arrive by Phantom and stay
#: native), so k1 deals one per new species kind, nearest first.
GROUPS_K1 = (GROUPS_V2[0], GROUPS_V2[1], GROUPS_V2[2], GROUPS_V1[2], GROUPS_V2[5])
VERSIONS['k1'] = (GROUPS_K1, None)
#: k1 boot (user, 2026-12-17): the level starts and loads fine, but none of the five squads was
#: met -- Kikowani's START squads (sq_1a_cov_01/02, sq_1a_grunt_03, sq_1a_engineer_01, placed by
#: the start script at once, ~250 wu out in the first basin) have no spawn points: they spawn
#: from SPAWN FORMATIONS (squad +0x30, element 0x6C, position +0x10), which layout() skipped.
#: k2 = every hostile on-foot squad, spawn points OR formations, nearest first, dealt in turn:
#: Sentinels, Flood combat, Elites, Flood pure, native, Flood infection (after the native
#: squad: corpses to revive); Sentinels as in k1.
GROUPS_K2 = GROUPS_K1[:4] + (('native', None, ()),) + GROUPS_K1[4:]
VERSIONS['k2'] = (GROUPS_K2, None)
SQ_FORMATIONS, FORMATION_ES, FORMATION_POS = 0x30, 0x6C, 0x10
SENTINEL_CHAR = _c('sentinel_aggressor')
AERIAL_ONLY_BIT = 15
VERSION = 'v4'
GROUPS, NEAREST_ONLY = VERSIONS[VERSION]
AIR_LIFT_V4, AIR_EVERY_V4 = 4.5, 1
SENTINEL_GUN = _w('support_low/sentinel_gun/sentinel_gun')
#: ai\generic Weapons Properties fields (plugin names) -> new value; stock in the comments
SENTINEL_RANGES = {'Maximum Firing Range': 20.0,          # 8
                   'Minimum Firing Range': 1.0,           # 2
                   'Normal Combat Range': 6.0, 'Normal Combat Range Max': 14.0,       # 4-8
                   'Timid Combat Range': 8.0, 'Timid Combat Range Max': 16.0,         # 4-8
                   'Aggressive Combat Range': 4.0, 'Aggressive Combat Range Max': 12.0}  # 4-8
#: the cheat on a weapon no squad of the level carries (v1's Carbine is carried by Brutes
#: and was handed to Elite majors: enemies one-shot each other)
CHEAT_WEAPON = _w('pistol/magnum/magnum')
CHEAT_DAMAGE = _w('pistol/magnum/damage_effects/magnum_bullet')
#: airborne positions (v2): ODST / Halo 3 mark a flyer's firing position by NO pathfinding
#: sector -- +0x18 (BSP) and +0x1A (sector) both -1; ODST's own carry flags 0x100 (Coastal
#: Highway: median 4.5 wu above the ground positions near them; areas mix both kinds).
OBJECTIVES, OBJ_ES, ROLES, ROLE_ES, ROLE_AREAS, ROLE_AREA_ES = 0x718, 0x24, 0x18, 0xE8, 0xD0, 0x10
ZONES, ZONE_ES, FPOS, FPOS_ES, AREAS, AREA_ES = 0x3C4, 0x3C, 0x24, 0x28, 0x30, 0xA8
SQ_OBJECTIVE = 0x2A
AIR_LIFT, AIR_FLAGS, AIR_EVERY = 3.0, 0x100, 2
#: the Elites' fallback where the level's weapon palette lacks the sword
FALLBACK_WEAPON = PR


def _i16(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def _name(m, sq):
    return bytes(m.data[sq:sq + 32]).split(b'\0')[0].decode('latin-1').lower()


def _bound_names(m):
    """Squad and squad-group names the scripts seat in a vehicle (Phantom drops)."""
    return set(ec.h3_script_refs(m, ec._tree(m, GAME), GAME)['bound'])


def layout(m, report):
    base = hp._scnr_base(m)
    p0 = struct.unpack_from('<fff', m.data, m.follow_all(base, [oat.PSTART], [oat.PSTART_ES], 'all')[0])
    wnames = [(hp._tag_name_by_id(m, m.u32(e + ew.WPAL_ID)) or '').lower()
              for e in m.follow_all(base, [ew.WPAL], [ew.WPAL_ES], 'all')]
    ids = [m.u32(e + ew.CPAL_ID) for e in m.follow_all(base, [ew.CPAL], [ew.CPAL_ES], 'all')]
    cnames = [(hp._tag_name_by_id(m, i) or '').lower() if i != 0xFFFFFFFF else '' for i in ids]
    friends, char_team = hp._player_friends(m, GAME, cnames, ids)
    bound = _bound_names(m)
    gidx = ec.CELL_LAYOUT[GAME]['groups']
    groups = [(ec._cstr(m, g), _i16(m, g + 0x20))
              for g in m.follow_all(base, [gidx], [ec.H3_GROUP_SZ], 'all')]

    def pal(name):
        return next((i for i, n in enumerate(cnames) if n == name.lower()), None)

    def wpal(name):
        return next((i for i, n in enumerate(wnames) if n == name.lower()), None)

    # resolve every case; drop what this level lacks (reported)
    plan = []
    for gname, faction, cases in GROUPS:
        ok = []
        for label, ch, wp, mult in cases:
            ci = pal(ch)
            if ci is None:
                report.append('  SKIP %s: not in the character palette' % label)
                continue
            wi = -1
            if wp:
                wi = wpal(wp)
                if wi is None:
                    wi = wpal(FALLBACK_WEAPON)
                    report.append('  %s: %s not in the weapon palette -> %s' % (
                        label, wp.rsplit(BS, 1)[-1],
                        FALLBACK_WEAPON.rsplit(BS, 1)[-1] if wi is not None else 'unarmed'))
                    wi = -1 if wi is None else wi
            ok.append((label, ci, wi, mult))
        if cases and not ok:
            report.append('  SKIP group %s: nothing resolvable' % gname)
            continue
        plan.append((gname, faction, ok))

    # hostile on-foot squads by distance from the first start
    cands, all_cells = [], {}
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        for off in ew.CELL_BLOCKS:
            for cell in m.follow_all(sq, [off], [ew.CELL_ES], 'all'):
                all_cells.setdefault(cell, set()).add(sq)
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        name = _name(m, sq)
        names, gi, hops = {name}, _i16(m, sq + ec.H3_SQ_GROUP), 0
        while 0 <= gi < len(groups) and hops < 12:
            names.add(groups[gi][0])
            gi, hops = groups[gi][1], hops + 1
        if name.startswith('sq_sur') or names & bound:
            continue
        # k2: Engineer squads fly (airborne-only areas, spawned in the air) and the Scarab's
        # riders ride it -- both stay native
        if VERSION == 'k2' and ('engineer' in name or name.endswith('_riders')):
            continue
        sps = m.follow_all(sq, [ew.SP], [ew.SP_ES], 'all')
        where = [sp + 0x14 for sp in sps]
        if VERSION == 'k2':                      # spawn formations count too
            where += [f + FORMATION_POS for f in
                      m.follow_all(sq, [SQ_FORMATIONS], [FORMATION_ES], 'all')]
        cells = []
        for off in ew.CELL_BLOCKS:
            for cell in m.follow_all(sq, [off], [ew.CELL_ES], 'all'):
                if cell not in cells:
                    cells.append(cell)
        if not where or not cells:
            continue
        steam = _i16(m, sq + ew.SQ_TEAM)
        chars = set()
        foot = True
        for cell in cells:
            if _i16(m, cell + oat.CELL_VEH) >= 0:
                foot = False
            chars |= {_i16(m, e + ew.CELL_IDX)
                      for e in m.follow_all(cell, [ew.CELL_CHARS], [ew.CELL_ARR_ES], 'all')}
        chars = {c for c in chars if 0 <= c < len(cnames)}
        if not foot or not chars:
            continue
        team = steam if steam > 0 else char_team[min(chars)] if min(chars) < len(char_team) else None
        if team in friends or any(ec._is_human(cnames[c]) or ec._is_boss(cnames[c]) for c in chars):
            continue
        d = min(math.dist(p0, struct.unpack_from('<fff', m.data, w)) for w in where)
        cands.append((d, name, sq, cells, sps))
    cands.sort(key=lambda x: x[0])
    # ODST stores identical cell arrays ONCE (Firefight's sq_sur_* squads, Phantom-loaded
    # squads and campaign squads share them): every candidate squad gets a PRIVATE copy of
    # its cell block, so the writes reach that squad only
    users = {}
    for sq in m.follow_all(base, [ew.SQUADS], [ew.SQ_ES], 'all'):
        for off in ew.CELL_BLOCKS:
            if m.i32(sq + off) > 0 and m.u32(sq + off + 4):
                users.setdefault(m.u32(sq + off + 4), set()).add(sq)
    copied = short = 0
    for i, (d, name, sq, cells, sps) in enumerate(cands):
        offs = [off for off in ew.CELL_BLOCKS if m.i32(sq + off) > 0 and m.u32(sq + off + 4)]
        by_ptr = {}
        for off in offs:
            by_ptr.setdefault(m.u32(sq + off + 4), []).append(off)
        for ptr, its in by_ptr.items():
            if len(users.get(ptr, ())) <= 1:
                continue
            n = m.i32(sq + its[0])
            got = hp._h3_reserve(m, [n * ew.CELL_ES])
            if got is None:
                short += 1
                continue
            src = hp._block_base(m, sq + its[0])
            m.data[got[0]:got[0] + n * ew.CELL_ES] = m.data[src:src + n * ew.CELL_ES]
            for off in its:
                struct.pack_into('<I', m.data, sq + off + 4, m.off2data(got[0]))
            users[ptr].discard(sq)
            copied += 1
        new_cells = []
        for off in ew.CELL_BLOCKS:
            for cell in m.follow_all(sq, [off], [ew.CELL_ES], 'all'):
                if cell not in new_cells:
                    new_cells.append(cell)
        cands[i] = (d, name, sq, new_cells, sps)
    report.append('  %d cell blocks copied private%s' % (
        copied, '' if not short else ', %d NOT (no slack: those stay shared)' % short))
    foreign = {cell for cell, us in all_cells.items() if len(us) > 1}

    flyers = []
    dealt_cell = {}                   # cell -> group name (shared blocks)
    turn = 0
    per_group = {g: 0 for g, _f, _c in plan}
    next_case = {g: 0 for g, _f, _c in plan}          # cases cycle per CELL
    lines = 0
    for n_squad, (d, name, sq, cells, sps) in enumerate(cands):
        if NEAREST_ONLY is not None and n_squad >= NEAREST_ONLY:
            break
        prior = next((dealt_cell[c] for c in cells if c in dealt_cell), None)
        if prior is None:
            gname, faction, cases = plan[turn % len(plan)]
            turn += 1
        else:
            gname, faction, cases = next(p for p in plan if p[0] == prior)
        if faction:
            struct.pack_into('<h', m.data, sq + ew.SQ_TEAM, TEAM[faction])
        if faction == 'sentinel':
            flyers.append((name, sq))
        what = []
        for k, cell in enumerate(cells):
            if cell in foreign:
                what.append('(shared cell kept)')
                continue
            if cell in dealt_cell or not cases:
                dealt_cell.setdefault(cell, gname)
                continue
            dealt_cell[cell] = gname
            label, ci, wi, mult = cases[next_case[gname] % len(cases)]
            next_case[gname] += 1
            oat._one(m, cell + ew.CELL_CHARS, ci)
            if wi >= 0:
                oat._one(m, cell + ew.CELL_WEAPS, wi)
            else:
                struct.pack_into('<i', m.data, cell + ew.CELL_WEAPS, 0)
            struct.pack_into('<i', m.data, cell + ew.CELL_WEAPS + 0xC, 0)      # no secondary
            if mult != 1:
                n = _i16(m, cell + ew.CELL_COUNT)
                struct.pack_into('<h', m.data, cell + ew.CELL_COUNT, max(1, n * mult))
            what.append('%s x%d' % (label, _i16(m, cell + ew.CELL_COUNT)))
        per_group[gname] += 1
        if cases:
            for sp in sps:
                struct.pack_into('<hhh', m.data, sp + ew.SP_CHAR, -1, -1, -1)
                struct.pack_into('<I', m.data, sp + ew.SP_VARIANT, 0)
        if lines < 30:
            report.append('  %-28s %5.0f wu  %-16s %s' % (
                name, d, gname + ('' if not faction else ' (team %s)' % faction),
                '; '.join(what) if what else '(kept as shipped)' if not cases else '(shared cells)'))
            lines += 1
    report.append('  squads per group: ' + ', '.join('%s %d' % kv for kv in per_group.items()))
    return flyers
    report.append('  %d hostile on-foot squads considered' % len(cands))


def airborne(m, flyers, report):
    """Every AIR_EVERY-th ground firing position of the areas the flyer squads' objectives
    use becomes an airborne one: lifted AIR_LIFT, flags AIR_FLAGS, BSP and sector -1. The
    rest stay ground positions for the other squads sharing those areas."""
    base = hp._scnr_base(m)
    objs = m.follow_all(base, [OBJECTIVES], [OBJ_ES], 'all')
    zones = m.follow_all(base, [ZONES], [ZONE_ES], 'all')
    done = set()
    report.append('airborne positions for the Sentinel squads:')
    for name, sq in flyers:
        oi = _i16(m, sq + SQ_OBJECTIVE)
        if not 0 <= oi < len(objs):
            report.append('  %s: no objective -- nothing to lift' % name)
            continue
        areas = set()
        for r in m.follow_all(objs[oi], [ROLES], [ROLE_ES], 'all'):
            for e in m.follow_all(r, [ROLE_AREAS], [ROLE_AREA_ES], 'all'):
                # every entry names (zone +4, area +6); +0x2 is a type (0 / 2 with a facing
                # float at +8 / 3), not a filter -- sc120 objective 4 uses type 2 only
                areas.add((_i16(m, e + 4), _i16(m, e + 6)))
        made = had = 0
        for zi, ai in sorted(areas):
            if not 0 <= zi < len(zones):
                continue
            arr = m.follow_all(zones[zi], [AREAS], [AREA_ES], 'all')
            fps = m.follow_all(zones[zi], [FPOS], [FPOS_ES], 'all')
            if not 0 <= ai < len(arr):
                continue
            st, n = struct.unpack_from('<hh', m.data, arr[ai] + 0x38)
            for k, i in enumerate(range(st, st + n)):
                if not 0 <= i < len(fps):
                    continue
                f = fps[i]
                if struct.unpack_from('<hh', m.data, f + 0x18) == (-1, -1):
                    had += 1
                    continue
                if (zi, ai) in done or not AIR_EVERY or k % AIR_EVERY:
                    continue
                z = struct.unpack_from('<f', m.data, f + 8)[0]
                struct.pack_into('<f', m.data, f + 8, z + AIR_LIFT)
                struct.pack_into('<H', m.data, f + 0x10, AIR_FLAGS)
                struct.pack_into('<hh', m.data, f + 0x18, -1, -1)
                made += 1
            done.add((zi, ai))
        report.append('  %-26s objective %d: %d areas, %d positions lifted (%d airborne already)'
                      % (name, oi, len(areas), made, had))


def lift_objectives(m, plan, report):
    """{objective index: every Nth ground position airborne} over each objective's areas;
    an area two objectives share takes the first (lowest N) plan entry."""
    base = hp._scnr_base(m)
    objs = m.follow_all(base, [OBJECTIVES], [OBJ_ES], 'all')
    zones = m.follow_all(base, [ZONES], [ZONE_ES], 'all')
    done = set()
    for oi, every in sorted(plan.items(), key=lambda kv: kv[1]):
        areas = set()
        for r in m.follow_all(objs[oi], [ROLES], [ROLE_ES], 'all'):
            for e in m.follow_all(r, [ROLE_AREAS], [ROLE_AREA_ES], 'all'):
                areas.add((_i16(m, e + 4), _i16(m, e + 6)))
        made = kept = 0
        for zi, ai in sorted(areas - done):
            arr = m.follow_all(zones[zi], [AREAS], [AREA_ES], 'all')
            fps = m.follow_all(zones[zi], [FPOS], [FPOS_ES], 'all')
            st, n = struct.unpack_from('<hh', m.data, arr[ai] + 0x38)
            for k, i in enumerate(range(st, st + n)):
                f = fps[i]
                if struct.unpack_from('<hh', m.data, f + 0x18) == (-1, -1):
                    continue
                if k % every:
                    kept += 1
                    continue
                z = struct.unpack_from('<f', m.data, f + 8)[0]
                struct.pack_into('<f', m.data, f + 8, z + AIR_LIFT)
                struct.pack_into('<H', m.data, f + 0x10, AIR_FLAGS)
                struct.pack_into('<hh', m.data, f + 0x18, -1, -1)
                made += 1
        report.append('  objective %d: %d areas (%d shared, already done), every %d -> '
                      '%d airborne, %d ground kept' % (oi, len(areas - done), len(areas & done),
                                                       every, made, kept))
        done |= areas


def aerial_only(m, report):
    """Movement Flags bit AERIAL_ONLY_BIT on the Sentinel character (ODST plugin names)."""
    import halo_map as hm
    plug = hm.Plugin(os.path.join(r'E:\Assembly-1-2023-11-29-1702446457\Plugins', 'ODSTMCC', 'char.xml'))
    f = next(x for x in plug.fields if x['name'] == 'Movement Flags')
    t = dict(m.find_tags('char', SENTINEL_CHAR)).get(SENTINEL_CHAR)
    if t is None or m.i32(t + f['block_offsets'][0]) <= 0:
        report.append('aerial-only: no Sentinel Movement Properties -- unchanged')
        return
    b = hp._block_base(m, t + f['block_offsets'][0]) + f['offset']
    old = m.u32(b)
    struct.pack_into('<I', m.data, b, old | (1 << AERIAL_ONLY_BIT))
    report.append('sentinel_aggressor Movement Flags %#x -> %#x (Only Use Aerial Firing Positions)'
                  % (old, m.u32(b)))


def sentinel_range(m, report):
    """ai\\generic's Weapons Properties row for the Sentinel gun: SENTINEL_RANGES."""
    import halo_map as hm
    plug = hm.Plugin(os.path.join(r'E:\Assembly-1-2023-11-29-1702446457\Plugins', 'ODSTMCC', 'char.xml'))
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


def build(level='sc120', source=None):
    src = source or os.path.join(BASELINE, level + '.map')
    out = os.path.join(MAPS, level + '_incursion_test.map')
    with contextlib.redirect_stdout(io.StringIO()):
        m = hp.open_map(src, GAME)
    ew.bind(GAME, m, hp)
    report = ['%s from %s' % (os.path.basename(out), src),
              'squads nearest the start first:']
    global AIR_LIFT, AIR_EVERY
    if VERSION == 'v4':
        AIR_LIFT, AIR_EVERY = AIR_LIFT_V4, AIR_EVERY_V4
    if VERSION == 'v6':
        AIR_LIFT, AIR_EVERY = AIR_LIFT_V4, 2
    if VERSION in ('d0', 'k1', 'k2'):
        AIR_EVERY = 0                            # count the kit's copies, lift nothing
    if VERSION == 'v5':
        AIR_LIFT = AIR_LIFT_V4
        report.append('v5: no species changed; objective areas lifted:')
        lift_objectives(m, V5_OBJECTIVES, report)
        flyers = []
    else:
        flyers = layout(m, report)
    airborne(m, flyers, report)
    if VERSION in ('v4', 'v6', 'd0', 'k1', 'k2'):
        sentinel_range(m, report)
    if VERSION in ('v6', 'd0', 'k1', 'k2'):
        aerial_only(m, report)
    oat.CHEAT_WEAPON, oat.CHEAT_DAMAGE = CHEAT_WEAPON, CHEAT_DAMAGE
    cheat = []
    oat.god_and_cheat(m, cheat)
    report.extend(r.replace('carbine_slug', CHEAT_DAMAGE.rsplit(BS, 1)[-1])
                  .replace('covenant_carbine', CHEAT_WEAPON.rsplit(BS, 1)[-1]) for r in cheat)
    # every shot a kill: the lower bound up to the (x1000) upper bound
    import ai_firing_profile as A
    jpt = A._plugins()(GAME).get('jpt!')
    lo = jpt.find('Damage Lower Bound', None, 0) if jpt else None
    hi = jpt.find('Damage Upper Bound', None, 0) if jpt else None
    for _n, t in m.find_tags('jpt!', CHEAT_DAMAGE):
        if lo and hi and not lo['block_offsets'] and not hi['block_offsets']:
            v = struct.unpack_from('<f', m.data, t + hi['offset'])[0]
            struct.pack_into('<f', m.data, t + lo['offset'], v)
            report.append('cheat: %s Damage Lower Bound -> %.4g' % (CHEAT_DAMAGE.rsplit(BS, 1)[-1], v))
    m.save(out)
    print('\n'.join(report))
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    source = None
    if '--source' in args:                       # e.g. a kit build: `--source F:\x\sc120.map`
        i = args.index('--source')
        source = args[i + 1]
        del args[i:i + 2]
    if args and args[-1] in VERSIONS:            # e.g. `sc120 v2`
        VERSION = args.pop()
        GROUPS, NEAREST_ONLY = VERSIONS[VERSION]
    build(args[0] if args else 'sc120', source)
