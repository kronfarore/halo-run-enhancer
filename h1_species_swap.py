r"""Halo 1: species replacement cards -- the patch-time pass (2026-10-06).

Every enemy actor variant (and the 13 Marine variants, as kit COPIES on a chain) is
resident in all ten levels since 2026-10-06 (sprint_toolkit/h1_all_enemies.py; memory
h1-all-enemies-every-map). These cards SPAWN them: each pick turns 10% of a level's
enemies into the card's species, for the rest of the run.

What the a10 tests proved, and what therefore decides the design:
  * the team is per ENCOUNTER (scnr encounter +0x24): Flood squads inside a Covenant
    encounter fight beside the Covenant. So a card converts WHOLE encounters and sets
    their team (Covenant 3, Flood 4, Sentinel 5, Human 2) -- the new species then fights
    the level's own enemies as well as the player (confirmed on a10 v2);
  * every species spawns and behaves on any level (a10 v1).

THE SHARE is counted on the HIGHEST difficulty (squad Insane count +0x7E): the level's
enemies are the placed enemy squads; encounters are drawn in a seeded order (scenario
tag name + card name, so co-op machines agree) and taken while that brings the total
closer to the share. An encounter is left alone when any of its squads is not a plain
enemy (an ally, a vehicle or turret driver, a boss), rides a vehicle by script
(vehicle_load_magic), or is a scripted SET PIECE (command lists, seats, attachments,
teleports, custom animations on it: a10's cryo_bane Elite). Squads already of the
card's species keep what they are.

TIERS (user, 2026-10-06). Each actor is ranked 1-4 by its own variant and becomes the
same tier of the card's species; where the tier offers several weapons the replaced
actor's weapon is carried over if one carries it, else one is drawn (seeded):
    Grunt     minor | major | spec-ops needler | spec-ops fuel rod
    Jackal    minor | major | major | major
    Elite     minor | major | spec-ops, stealth | commander, stealth major sword
    Hunter    hunter | hunter | hunter major | hunter major
    Sentinel  sentinel/defensive | major | shielded | shielded major
    Flood Infection  infection x5 | infection x10 | carrier | carrier x2   (squad counts)
    Flood Combat     Human (AR, pistol, plasma pistol, needler, plasma rifle) |
                     Elite (any armed form) | heavy Human (rocket, sniper, shotgun) |
                     heavy Elite or Stealth (Flak Cannon = fuel rod, Energy Sword)
    Human (ally)     Marine | armoured Marine | armoured sniper / shotgun | armoured majors
Ranking a replaced actor: Grunt minor 1, major 2, spec-ops 3, spec-ops fuel rod 4;
Jackal minor 1, major 2; Elite minor 1, major 2, spec-ops / stealth 3, commander /
stealth major 4; Hunter 3, major 4; Sentinel 1, major 2, shielded 3, shielded major 4;
Flood (user): infection 1, carrier 2, combat Human 3, combat Elite / stealth 4.
Variants no level ships (Flood Elite with fuel rod or sword, Flood Human with a sniper
rifle) are built in a SLOT by the Armed pass's machinery (h1_enemy_weapons.Level.clone).

ACTOR PALETTE ENTRIES, in this order: an entry already naming the variant; an entry no
squad or starting location uses any more (a species Thunderstorm / Downpour moved away
frees its entries); a new entry while the palette is under 64; a free slot filled with
the variant; else the actor keeps its old variant (reported).

The Marine variants exist on most levels only as chain COPIES whose Major Variant is
the residency chain, not a promotion: before a copy spawns, its Major Variant is set to
its real major (the plan file's chain_major).

ORDER in halo_patch.apply_run: Thunderstorm / Downpour -> THIS -> Betrayal / Schism
(they then turn the new Marines / allied Sentinels like any others) -> Assassins ->
Armed cards (they reuse this pass's Level, so slots and aliases are shared) -> Spawn
Count and the other cards.
"""
import json
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLKIT = os.path.join(HERE, 'sprint_toolkit')
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)

import h1_variants as hv          # noqa: E402
import h1_variant_slots as vs     # noqa: E402

BS = chr(92)
PLAN_FILE = os.path.join(TOOLKIT, 'h1_all_enemies_plan.json')
PALETTE_MAX = 64
ENC_TEAM, SQ_NORMAL, SQ_INSANE = 0x24, 0x7C, 0x7E
TEAM = {'covenant': 3, 'flood': 4, 'sentinel': 5, 'human': 2}


def C(*parts):
    return BS.join(('characters',) + parts)


GRUNT, JACKAL, ELITE = 'grunt', 'jackal', 'elite'
FCE, FCH = 'floodcombat elite', 'floodcombat_human'

# card key -> (faction, species folders it counts as, {tier: [entry]}).
# entry: variant path | ('clone', base variant, weapon key) | ('count', variant, mult)
CARDS = {
    'grunt': ('covenant', ('grunt',), {
        1: [C(GRUNT, 'grunt minor plasma pistol'), C(GRUNT, 'grunt minor needler')],
        2: [C(GRUNT, 'grunt major plasma pistol'), C(GRUNT, 'grunt major needler')],
        3: [C(GRUNT, 'grunt specops needler')],
        4: [C(GRUNT, 'grunt specops fuel rod')]}),
    'jackal': ('covenant', ('jackal',), {
        1: [C(JACKAL, 'jackal minor plasma pistol')],
        2: [C(JACKAL, 'jackal major plasma pistol')],
        3: [C(JACKAL, 'jackal major plasma pistol')],
        4: [C(JACKAL, 'jackal major plasma pistol')]}),
    'elite': ('covenant', ('elite',), {
        1: [C(ELITE, 'elite minor', 'elite minor plasma rifle'),
            C(ELITE, 'elite minor', 'elite minor needler')],
        2: [C(ELITE, 'elite major', 'elite major plasma rifle'),
            C(ELITE, 'elite major', 'elite major needler')],
        3: [C(ELITE, 'elite specops', 'elite specops plasma rifle'),
            C(ELITE, 'elite specops', 'elite specops needler'),
            C(ELITE, 'elite stealth', 'stealth elite plasma rifle')],
        4: [C(ELITE, 'elite commander', 'elite commander plasma rifle'),
            C(ELITE, 'elite commander', 'elite commander energy sword'),
            C(ELITE, 'elite stealth', 'stealth elite major energy sword')]}),
    'hunter': ('covenant', ('hunter',), {
        1: [C('hunter', 'hunter')], 2: [C('hunter', 'hunter')],
        3: [C('hunter', 'hunter major')], 4: [C('hunter', 'hunter major')]}),
    'sentinel': ('sentinel', ('sentinel',), {
        1: [C('sentinel', 'sentinel'), C('sentinel', 'sentinel_defensive')],
        2: [C('sentinel', 'sentinel major')],
        3: [C('sentinel', 'sentinel_shielded')],
        4: [C('sentinel', 'sentinel_shielded major')]}),
    'flood infection': ('flood', ('flood_infection', 'floodcarrier'), {
        1: [('count', C('flood_infection', 'flood_infection'), 5)],
        2: [('count', C('flood_infection', 'flood_infection'), 10)],
        3: [('count', C('floodcarrier', 'floodcarrier'), 1)],
        4: [('count', C('floodcarrier', 'floodcarrier'), 2)]}),
    'flood combat': ('flood', ('floodcombat',), {
        1: [C(FCH, FCH + ' ' + w) for w in
            ('assault rifle', 'pistol', 'plasma pistol', 'needler', 'plasma rifle')],
        2: [C(FCE, FCE + ' ' + w) for w in
            ('assault rifle', 'needler', 'pistol', 'plasma pistol', 'plasma rifle',
             'rocket launcher', 'shotgun', 'sniper rifle')],
        3: [C(FCH, FCH + ' rocket launcher'), C(FCH, FCH + ' shotgun'),
            ('clone', C(FCH, FCH + ' rocket launcher'), 'sniper')],
        4: [('clone', C(FCE, FCE + ' rocket launcher'), 'fuel rod'),
            ('clone', C(FCE, FCE + ' rocket launcher'), 'sword'),
            ('clone', C(FCE, FCE + ' stealth unarmed'), 'fuel rod'),
            ('clone', C(FCE, FCE + ' stealth unarmed'), 'sword')]}),
    'human': ('human', ('marine',), {
        1: [C('marine', 'marine ' + w) for w in
            ('assault rifle', 'needler', 'plasma rifle', 'shotgun')],
        2: [C('marine_armored', 'marine_armored ' + w) for w in
            ('assault rifle', 'needler', 'plasma rifle')],
        3: [C('marine_armored', 'marine_armored sniper rifle'),
            C('marine_armored', 'marine_armored shotgun major')],
        4: [C('marine_armored', 'marine_armored ' + w + ' major') for w in
            ('assault rifle', 'plasma rifle', 'sniper rifle', 'shotgun')]}),
}
# the weapon a clone carries, read off the stock variant that already carries it
CLONE_WEAPON_FROM = {
    'fuel rod': C(GRUNT, 'grunt specops fuel rod'),
    'sword': C(ELITE, 'elite commander', 'elite commander energy sword'),
    'sniper': C(FCE, FCE + ' sniper rifle'),
}
# cards drawn in this order when several are active (fixed, so co-op machines agree)
ORDER = ('hunter', 'elite', 'jackal', 'grunt', 'sentinel', 'flood combat',
         'flood infection', 'human')

# script functions that make an encounter a set piece (never converted)
SETPIECE_WORDS = ('command_list', 'vehicle', 'attach', 'detach', 'teleport', 'animation',
                  'set_team')
# Only calls that depend on WHO the unit is: scripted paths (command lists), seats
# (vehicle_load_magic, ai_go_to_vehicle, ai_vehicle_encounter), attachments, teleports,
# custom animations. NOT ai_erase (area cleanup), ai_braindead, damage / vitality /
# drop-item calls: any species takes those (a10 v2: a Hunter squad in crossfire_anti,
# which the script makes invulnerable and erases, worked). NOT 'magic' either:
# ai_magically_see_encounter names nearly every encounter.


def species(name):
    p = (name or '').lower().split(BS)
    return p[1] if len(p) > 2 and p[0] == 'characters' else ''


def tier_of(name):
    """Rank 1-4 of a replaced actor's variant (module docstring)."""
    n = (name or '').lower()
    sp = species(n)
    leaf = n.rsplit(BS, 1)[-1]
    if sp == 'grunt':
        return 4 if 'fuel rod' in leaf else 3 if 'specops' in leaf else \
            2 if 'major' in leaf else 1
    if sp == 'jackal':
        return 2 if 'major' in leaf else 1
    if sp == 'elite':
        if 'commander' in leaf or ('stealth' in leaf and 'major' in leaf):
            return 4
        return 3 if ('specops' in leaf or 'stealth' in leaf) else 2 if 'major' in leaf else 1
    if sp == 'hunter':
        return 4 if 'major' in leaf else 3
    if sp == 'sentinel':
        if 'shielded' in leaf:
            return 4 if 'major' in leaf else 3
        return 2 if 'major' in leaf else 1
    if sp.startswith('flood_infection'):
        return 1
    if sp.startswith('floodcarrier'):
        return 2
    if sp == FCH:
        return 3
    if sp.startswith('floodcombat'):
        return 4
    if sp.startswith('marine'):
        return 4 if 'major' in leaf else 2 if sp == 'marine_armored' else 1
    return 1


def _load_plan():
    """The all-enemies plan (h1_all_enemies.py), or None when the file is missing or
    unreadable -- the Swapper reports that instead of acting on an empty plan."""
    try:
        with open(PLAN_FILE, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return None


def anchor_copy(path):
    p = path.split(BS)
    return BS.join(p[:2] + ['anchor'] + p[2:])


# ----------------------------------------------------------------------------- scripts
def setpiece_names(m, why=None, full=None):
    """Lower-case encounter names some script treats as a set piece (SETPIECE_WORDS):
    an ai name argument of such a call, directly or through (ai_actors X).

    The answer cuts every name at the slash, and the Incursion cards (apply) and
    sprint_toolkit/h1_species_swap_check.py go by it as it is. `why` collects {encounter:
    {function names}}; `full` collects {encounter: {(function name, the name as the
    script writes it)}} -- 'encounter', 'encounter/squad' or 'encounter/platoon' -- for
    the faction skulls, which have to know WHICH squads a seat call names
    (seated_squads)."""
    import enemy_count as ec
    t = ec._tree(m, 'Halo 1')
    blob = ec._h1_strings(m)

    def text(node):
        o = struct.unpack_from('<I', m.data, t.base + node['i'] * t.size + 0xC)[0]
        if not (0 <= o < len(blob)):
            return None
        e = blob.find(b'\0', o)
        return blob[o:e if e >= 0 else len(blob)].decode('latin-1').strip().lower()

    def subtree(node, depth=0):
        """Every node text under argument `node`, through nested calls
        ((list_get (ai_actors X) 0), (unit (...)))."""
        yield text(node)
        v = node.get('value')
        if depth > 6 or v in (None, 0xFFFFFFFF):
            return
        g = t.at(v & 0xFFFF)
        if g and g['vtype'] == 2 and g['i'] != node['i'] and (v >> 16) == g['salt']:
            for a in ec._args(t, g):
                yield from subtree(a, depth + 1)

    out = set()
    for i in range(t.n):
        r = t.at(i)
        if not r or r['vtype'] != 2 or r['next'] == 0xFFFFFFFF or r['salt'] == 0:
            continue
        fname = text(r) or ''
        if not any(w in fname for w in SETPIECE_WORDS):
            continue
        for a in ec._args(t, r):
            for n in subtree(a):
                if n:
                    out.add(n.split('/')[0])
                    if why is not None:
                        why.setdefault(n.split('/')[0], set()).add(fname)
                    if full is not None:
                        full.setdefault(n.split('/')[0], set()).add((fname, n))
    return out


#: the script calls that SEAT a squad: put it into a dropship, a vehicle or a turret
#: (vehicle_load_magic), send it to one (ai_go_to_vehicle), or tie an encounter to its
#: vehicles (ai_vehicle_encounter)
SEAT_CALLS = ('vehicle_load_magic', 'ai_go_to_vehicle', 'ai_vehicle_encounter')


def seated_squads(m, e, calls):
    """The squads of encounter `e` (an _encounters row) that are CREWS, as offsets -- or
    None when the encounter is a scripted scene for another reason and has to be left
    alone as a whole. `calls`: setpiece_names' `full`.

    For the faction skulls and an encounter that holds a squad the scripts seat (review
    N31; the user, 2026-12-29: the seated crews stay as they are, the foot soldiers of
    their group are converted). The encounter qualifies when EVERY set-piece call that
    names it is a seat call (SEAT_CALLS) and none of them names the encounter as a whole:
    a command list, a teleport, an attachment, a custom animation or a set_team on it, or
    a seat call for all of it, keeps it a scripted scene.

    Crews, kept: every squad a seat call names and every squad marked `bound`
    (enemy_count.h1_squads: vehicle_load_magic names it directly). The part after the
    slash is a squad OR A PLATOON -- on Halo every dropship call names a platoon
    ('first_wave/wave_1_lz_toon') -- so every squad of a named platoon is kept. By the
    calls and not by `bound` alone: 27 more squads of the ten levels are crews that are
    sent to a seat with ai_go_to_vehicle or loaded through a nested call (Keyes' two
    Banshee pilots). Squads that are not placed are answered too: the pass hands every
    squad of an encounter to _convert_squad."""
    import enemy_count as ec
    mine = calls.get(e['name'], ())
    if any(fn not in SEAT_CALLS or '/' not in n for fn, n in mine):
        return None
    named = {n.split('/', 1)[1] for _fn, n in mine}
    toons = [m.data[q:q + 0x20].split(b'\0')[0].decode('latin-1').strip().lower()
             for q in m.follow_all(e['off'], [ec.H1_PLATOONS], [ec.H1_PLATOON_SZ], 'all')]
    kept = set()
    for sq in e['squads']:
        pi = _i16(m, sq['off'] + ec.H1_PLATOON)
        if sq['bound'] or sq['name'].split('/', 1)[1] in named or (
                0 <= pi < len(toons) and toons[pi] in named):
            kept.add(sq['off'])
    return kept


# ----------------------------------------------------------------------------- palette
def _i16(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def _used_entries(lv):
    used = set()
    for enc in hv._elems(lv.m, lv.s + hv.S_ENC, hv.S_ENC_SZ):
        for sq in hv._elems(lv.m, enc + hv.SQ, hv.SQ_SZ):
            used.add(_i16(lv.m, sq + hv.SQ_TYPE))
            for sl in hv._elems(lv.m, sq + hv.SL, hv.SL_SZ):
                used.add(_i16(lv.m, sl + hv.SL_TYPE))
    return used


def _set_entry(lv, i, name):
    m = lv.m
    struct.pack_into('<I', m.data, lv.pal[i] + 4, m.tag_name_ptr(('actv', name)))
    struct.pack_into('<I', m.data, lv.pal[i] + 0xC, m.tag_id(('actv', name)))
    lv.pal_names[i] = name


def _ref_to(m, name):
    ref = bytearray(16)
    ref[0:4] = b'vtca'
    if name and m.tag_id(('actv', name)) is not None:
        struct.pack_into('<I', ref, 4, m.tag_name_ptr(('actv', name)))
        struct.pack_into('<I', ref, 0xC, m.tag_id(('actv', name)))
    else:
        struct.pack_into('<I', ref, 0xC, 0xFFFFFFFF)
    return bytes(ref)


class Swapper:
    def __init__(self, m, lv, index_fn):
        self.m, self.lv, self.index_fn = m, lv, index_fn
        self.plan = _load_plan()
        # a missing plan cannot name a chain copy's real major: the copies spawned
        # without one are nulled (no promotion into the chain's next tag) and REPORTED
        # (plan_rows), where this used to pass silently (review U3 D1)
        self.plan_error = None if self.plan is not None else (
            'plan file missing or unreadable: %s' % PLAN_FILE)
        self.plan = self.plan or {}
        self.unplanned = []            # chain copies resolved without the plan
        self.cache = {}                # entry key -> palette index (or None)
        self.claimed = set()           # palette entries this pass gave a variant
        self.notes = []
        self.recycled = self.appended = self.slotted = 0

    def resolve(self, name):
        """The resident variant to use for `name` (a Marine chain copy where the stock
        variant is not in this map), its chain major fixed."""
        if name in self.lv.tags:
            return name
        copy = anchor_copy(name)
        if copy in self.lv.tags:
            real = (self.plan.get('chain_major') or {}).get(copy)     # a copy path
            if real:
                stock = real.replace(BS + 'anchor', '', 1)
                real = self.resolve(stock)     # the stock major, else its copy (fixed)
            elif self.plan_error and copy not in self.unplanned:
                self.unplanned.append(copy)    # no major known: nulled, and reported
            b = self.lv.tags[copy]
            self.m.data[b + hv.REF_MAJOR:b + hv.REF_MAJOR + 16] = _ref_to(self.m, real)
            return copy
        return None

    def plan_rows(self, effect):
        """A failure row when chain copies were spawned without the plan file."""
        if not (self.plan_error and self.unplanned):
            return []
        return [{'effect': effect, 'tag': 'scnr', 'field': 'all-enemies plan', 'ok': False,
                 'reason': '%s -- %d Marine chain cop%s spawn with no Major Variant (no '
                           'promotion): %s' % (
                               self.plan_error, len(self.unplanned),
                               'y' if len(self.unplanned) == 1 else 'ies',
                               ', '.join(c.rsplit(BS, 1)[-1] for c in self.unplanned))}]

    def entry(self, name):
        """Palette index for resident variant `name` (module docstring order)."""
        lv = self.lv
        if name in lv.pal_names:
            return lv.pal_names.index(name)
        used = _used_entries(lv) | self.claimed
        for i, n in enumerate(lv.pal_names):
            if i not in used and n and not n.lower().startswith(
                    'characters' + BS + 'enhancer' + BS):
                self.notes.append('palette %d %s -> %s (unused)' % (
                    i, n.rsplit(BS, 1)[-1], name.rsplit(BS, 1)[-1]))
                _set_entry(lv, i, name)
                self.claimed.add(i)
                self.recycled += 1
                return i
        if len(lv.pal_names) < PALETTE_MAX:
            self.appended += 1
            return lv.palette_index(name)
        if lv.free_slots:
            sl = lv.free_slots.pop(0)
            src = lv.tags[name]
            vs.fill_slot(self.m, sl, src,
                         bytes(self.m.data[src + hv.REF_WEAPON:src + hv.REF_WEAPON + 16]),
                         None, bytes(self.m.data[src + hv.REF_MAJOR:src + hv.REF_MAJOR + 16]))
            lv.alias[vs.slot_path(sl)] = name
            self.slotted += 1
            return lv.palette_index(vs.slot_path(sl))
        return None

    def target(self, e):
        """(palette index, count multiplier, label) for one tier entry, or None. The
        multiplier is None for a plain or clone entry (headcounts decide its count)."""
        key = e if isinstance(e, str) else tuple(e)
        if key in self.cache:
            return self.cache[key]
        out = None
        if isinstance(e, str) or e[0] == 'count':
            name, mult = (e, None) if isinstance(e, str) else (e[1], e[2])
            res = self.resolve(name)
            idx = self.entry(res) if res else None
            out = (idx, mult, name.rsplit(BS, 1)[-1] + ('' if mult in (None, 1) else ' x%d' % mult)) \
                if idx is not None else None
        else:
            _k, base, wkey = e
            carrier = self.lv.tags.get(CLONE_WEAPON_FROM[wkey])
            weapon = hv._ref_name(self.m, carrier, hv.REF_WEAPON) if carrier is not None else None
            if weapon and base in self.lv.tags:
                idx, note = self.lv.clone(base, weapon, self.index_fn())
                if idx is not None:
                    out = (idx, None, '%s with %s' % (base.rsplit(BS, 1)[-1], wkey))
                    if note:
                        self.notes.append('%s with %s: %s' % (base.rsplit(BS, 1)[-1], wkey, note))
                else:
                    self.notes.append('%s with %s: %s' % (base.rsplit(BS, 1)[-1], wkey, note))
        self.cache[key] = out
        return out

    def weapon_of(self, e):
        name = e if isinstance(e, str) else e[1]
        if not isinstance(e, str) and e[0] == 'clone':
            carrier = self.lv.tags.get(CLONE_WEAPON_FROM[e[2]])
            return hv._ref_name(self.m, carrier, hv.REF_WEAPON) if carrier is not None else None
        res = self.resolve(name) if name not in self.lv.tags else name
        b = self.lv.tags.get(res) if res else None
        return hv._ref_name(self.m, b, hv.REF_WEAPON) if b is not None else None


# ----------------------------------------------------------------------------- pass
def _encounters(m, lv, squads):
    """[{off, name, squads: [h1_squads rows]}] in scenario order."""
    by_off = {s['off']: s for s in squads}
    out = []
    for enc in hv._elems(m, lv.s + hv.S_ENC, hv.S_ENC_SZ):
        name = m.data[enc:enc + 0x20].split(b'\0')[0].decode('latin-1').strip().lower()
        out.append({'off': enc, 'name': name,
                    'squads': [by_off[sq] for sq in hv._elems(m, enc + hv.SQ, hv.SQ_SZ)
                               if sq in by_off]})
    return out


def _of_species(name, folders):
    sp = species(name)
    return any(sp.startswith(f) for f in folders)


def apply(m, hp, cards, levels=None):
    """`cards` = [{'name': card name, 'species': CARDS key, 'share': 0.1 per pick}].
    Returns patch-log rows. Leaves the shared Level on m._h1_level."""
    import enemy_count as ec
    import h1_enemy_weapons as ew
    lv = getattr(m, '_h1_level', None) or ew.Level(m, hp)
    m._h1_level = lv
    index_cache = []

    def index_fn():
        if not index_cache:
            index_cache.append(ew.build_index(levels or [], hp.open_map))
        return index_cache[0]

    sw = Swapper(m, lv, index_fn)
    squads = ec.h1_squads(m)
    encs = _encounters(m, lv, squads)
    sets = setpiece_names(m)
    scen = next((n for c, n in m.tags if c == 'scnr'), '')
    taken = set()
    rows = []
    cards = sorted(cards, key=lambda c: (ORDER.index(c['species']) if c['species'] in ORDER
                                         else len(ORDER), c['name']))
    for card in cards:
        key, share = card['species'], max(0.0, float(card.get('share') or 0))
        base = {'effect': card['name'], 'tag': 'actv characters\\*', 'field': 'Incursion'}
        if key not in CARDS:
            rows.append({**base, 'ok': False, 'reason': 'unknown species %r' % key})
            continue
        faction, folders, tiers = CARDS[key]
        enemy_total, eligible = 0, []
        for e in encs:
            live = [s for s in e['squads'] if s['chars'] and s['placed']]
            foes = [s for s in live if s['enemy'] and not s['boss']]
            enemy_total += sum(max(0, s['insane']) for s in foes)
            if not live or len(foes) != len(live) or e['off'] in taken:
                continue
            if any(s['bound'] for s in e['squads']) or e['name'] in sets:
                continue
            w = sum(max(0, s['insane']) for s in foes
                    if not all(_of_species(c, folders) for c in s['chars']))
            if w > 0:
                eligible.append((e, w))
        want = share * enemy_total
        rng = random.Random('%s|%s' % (scen, card['name']))
        order = list(eligible)
        rng.shuffle(order)
        picked, got = [], 0
        for e, w in order:
            if abs(got + w - want) < abs(got - want):
                picked.append(e)
                got += w
        if not picked:
            rows.append({**base, 'ok': True, 'skip': True,
                         'reason': 'nothing to convert (%d enemies on Insane, %d eligible '
                                   'encounters)' % (enemy_total, len(eligible))})
            continue
        # convert FIRST, then give the encounter its team: an encounter where no squad
        # converted (no resident variant, slots used up) keeps its own team -- team 2 is
        # the player's side, 5 the Sentinels' -- and the row says what really moved
        # (review U3 D2; `moved` used to be counted and never read)
        moved, kept = [], []
        for e in picked:
            n = 0
            for s in e['squads']:
                n += _convert_squad(
                    m, lv, sw, rng, s,
                    lambda src: None if _of_species(src, folders) else tiers.get(tier_of(src)))
            if n:
                taken.add(e['off'])
                struct.pack_into('<h', m.data, e['off'] + ENC_TEAM, TEAM[faction])
                moved.append(e)
            else:
                kept.append(e)
        old = '%d enemies on Insane (%d eligible encounters)' % (enemy_total, len(eligible))
        if not moved:
            rows.append({**base, 'ok': False, 'old': old,
                         'reason': 'no squad converted in the %d picked encounter(s) (%s): '
                                   'no resident variant to convert onto -- teams unchanged'
                                   % (len(kept), ', '.join(e['name'] for e in kept))})
            continue
        rows.append({**base, 'ok': True, 'old': old,
                     'new': '%d -> %s in %d encounter(s), team %s: %s%s' % (
                         got, key, len(moved), faction, ', '.join(e['name'] for e in moved),
                         '; %d picked encounter(s) kept, nothing converted: %s' % (
                             len(kept), ', '.join(e['name'] for e in kept)) if kept else '')})
    if sw.recycled or sw.appended or sw.slotted:
        rows.append({'effect': 'species swap', 'tag': 'scnr', 'field': 'Actor Palette',
                     'ok': True, 'old': '%d entries' % len(lv.pal_names),
                     'new': '%d unused entries reused, %d appended, %d slot(s)%s' % (
                         sw.recycled, sw.appended, sw.slotted,
                         '; OVER 64' if len(lv.pal_names) > PALETTE_MAX else '')})
    for n in sw.notes:
        rows.append({'effect': 'species swap', 'tag': 'scnr', 'field': 'variant',
                     'ok': True, 'new': n})
    rows.extend(sw.plan_rows('species swap'))
    lv.rescan()
    m.actv_alias = dict(lv.alias)
    return rows


# How much of one ordinary enemy a single actor of a species is worth, for squad COUNTS
# when a squad changes species (user, 2026-10-18, after the H1 co-op run: Flood should
# come in larger numbers than what they replace, and a Flood squad turned into anything
# else should shrink -- infection forms most of all). Count x headcount(old) /
# headcount(new): 6 Elites -> 9 combat forms, 6 combat forms -> 4 Elites, 10 infection
# forms -> 2 Grunts (or 3 combat forms), 4 carriers -> 2 Elites. Unlisted species count
# 1. An explicit count entry (infection x5 / x10, carriers x1 / x2) keeps its own
# multiplier, times the replaced species' headcount.
HEADCOUNT = (('flood_infection', 0.2), ('floodcarrier', 0.5), ('floodcombat', 2.0 / 3.0))
# Counted only when the species ARRIVES (user, 2026-10-25: Hunters brought in by a card can
# be slightly fewer): 6 Elites -> 4 Hunters, 2 -> 1; Hunters replaced by something else
# keep their count, so 6 Hunters do not turn into 9 Elites.
ARRIVING_HEADCOUNT = (('hunter', 1.5),)


def headcount(name, arriving=False):
    sp = species(name)
    table = (ARRIVING_HEADCOUNT + HEADCOUNT) if arriving else HEADCOUNT
    return next((w for k, w in table if sp.startswith(k)), 1.0)


def _convert_squad(m, lv, sw, rng, s, choose):
    """Repoint one squad: its actor type, and each starting-location override on its own
    (an infection squad can carry combat-form overrides). `choose(variant)` gives the
    tier entries to draw from, or None to keep that actor. When the squad's own type
    changes its counts scale: a count entry's multiplier (infection forms x5 / x10, two
    carriers) and the headcount ratio (HEADCOUNT). Returns 1 when anything changed."""
    sq = s['off']
    changed = 0

    def name_at(i):
        n = lv.pal_names[i] if 0 <= i < len(lv.pal_names) else None
        return lv.alias.get(n, n)

    def convert(src):
        entries = choose(src)
        if entries is None:
            return None
        pick = _pick(m, lv, sw, rng, src, entries)
        if pick is None:
            sw.notes.append('%s: no resident variant for tier %d of %s -- kept' % (
                s['name'], tier_of(src), src.rsplit(BS, 1)[-1]))
        return pick

    src = name_at(_i16(m, sq + hv.SQ_TYPE))
    if src:
        pick = convert(src)
        if pick:
            idx, mult, _label = pick
            struct.pack_into('<h', m.data, sq + hv.SQ_TYPE, idx)
            # an explicit count entry (infection x5 / x10, carriers) already says how many
            # stand in for one enemy; otherwise the two species' headcounts decide
            k = headcount(src) * (mult if mult is not None
                                  else 1.0 / headcount(name_at(idx), arriving=True))
            if abs(k - 1.0) > 1e-6:
                for off in (SQ_NORMAL, SQ_INSANE):
                    n = _i16(m, sq + off)
                    if n > 0:
                        struct.pack_into('<h', m.data, sq + off,
                                         max(1, min(0x7FFF, int(round(n * k)))))
            changed = 1
    for sl in hv._elems(m, sq + hv.SL, hv.SL_SZ):
        o = _i16(m, sl + hv.SL_TYPE)
        osrc = name_at(o) if o >= 0 else None
        if not osrc:
            continue
        op = convert(osrc)
        if op:
            struct.pack_into('<h', m.data, sl + hv.SL_TYPE, op[0])
            changed = 1
    return changed


def _squad_actors(m, lv, s):
    """The variant names _convert_squad looks at in one squad: its own actor type and each
    starting-location override. The same walk, read only."""
    def name_at(i):
        n = lv.pal_names[i] if 0 <= i < len(lv.pal_names) else None
        return lv.alias.get(n, n)

    sq = s['off']
    out = []
    src = name_at(_i16(m, sq + hv.SQ_TYPE))
    if src:
        out.append(src)
    for sl in hv._elems(m, sq + hv.SL, hv.SL_SZ):
        o = _i16(m, sl + hv.SL_TYPE)
        osrc = name_at(o) if o >= 0 else None
        if osrc:
            out.append(osrc)
    return out


def _pick(m, lv, sw, rng, src, entries):
    """One of `entries` for replaced variant `src`: its weapon carried over when an entry
    carries it, else a seeded draw; entries that cannot be resolved are skipped."""
    entries = list(entries or [])
    b = lv.tags.get(src)
    weapon = hv._ref_name(m, b, hv.REF_WEAPON) if b is not None else None
    same = [e for e in entries if weapon and sw.weapon_of(e) == weapon]
    for pool in (same, entries):
        pool = list(pool)
        while pool:
            e = pool.pop(rng.randrange(len(pool)))
            got = sw.target(e)
            if got is not None:
                return got
    return None


# ----------------------------------------------------------------------------- faction skulls
# The Flood / Guardians of the Galaxy / The Great Journey / Insurrection (user, 2026-10-07):
# EVERY enemy encounter becomes the skull's faction, and allied encounters too (they stay
# on the player's side). Several faction skulls SPLIT the encounters between them (each
# encounter goes to the faction with the fewest actors so far, in a seeded order), so
# they fight each other. Runs BEFORE Thunderstorm / Downpour and the Incursion cards.
#
# LEFT ALONE: an encounter that mixes sides or holds a boss; a scripted set piece
# (setpiece_names); an ALLIED encounter with a squad the scripts seat; and the CREWS of an
# enemy encounter -- every squad the scripts seat in a dropship, a vehicle or a turret
# (seated_squads). The foot soldiers beside such a crew ARE converted (review N31; the
# user, 2026-12-29: "Yes, convert them", "Only the seated squads stay Covenant. A group
# shares one team, so those crews then fight on the rebels' side."; the crews: "None",
# leave every seated crew as it is). Until then one seated squad kept its whole encounter
# out. Counted on the ten baselines, Insane: 179 enemies in 13 encounters are converted
# now -- Halo 28, Assault on the Control Room 107, Two Betrayals 42, Keyes 2 -- while 90
# crew squads stay; 7 more encounters hold nothing but crews and 6 are scripted scenes for
# another reason (both of The Truth and Reconciliation's and The Maw's one among them):
# those 13 stay whole.
# The rule is for all four skulls: the user answered for Insurrection, one rule for the
# pass is the review's reading. An encounter's team follows its conversion, so a kept crew
# takes the converted soldiers' team (inferred, not seen in the game: it then fights beside
# them). An encounter whose crews only WALK to a vehicle (ai_go_to_vehicle, no squad
# seated by vehicle_load_magic) is a set piece as before and stays whole. The Incursion
# cards keep their own rule (apply): there one seated squad still keeps the encounter out.
#
# A replaced species takes the same POSITION in the target faction's ladder (the
# Thunderstorm ladders): Covenant Grunt 1, Jackal 2, Elite 3, Hunter 4; Flood infection
# 1, carrier 2, combat Human 3, combat Elite / stealth 4 (the user's Flood ranking);
# Sentinels and Humans have one species, so their position is their rank. Within the
# target species the actor keeps its RANK (tier_of) on that species' Incursion ladder.
FACTION_SKULLS = {'faction_covenant': 'covenant', 'faction_flood': 'flood',
                  'faction_sentinel': 'sentinel', 'faction_human': 'human'}
FACTION_NAMES = {'covenant': 'The Great Journey', 'flood': 'The Flood',
                 'sentinel': 'Guardians of the Galaxy', 'human': 'Insurrection'}
ALLY_TEAM = TEAM['human']
_INF = C('flood_infection', 'flood_infection')
_CAR = C('floodcarrier', 'floodcarrier')
LADDER = {
    'covenant': {1: 'grunt', 2: 'jackal', 3: 'elite', 4: 'hunter'},
    'flood': {1: {1: [('count', _INF, 5)], 2: [('count', _INF, 10)],
                  3: [('count', _INF, 10)], 4: [('count', _INF, 10)]},
              2: {t: [('count', _CAR, 1)] for t in (1, 2, 3, 4)},
              3: 'flood combat', 4: 'flood combat'},
    'sentinel': {p: 'sentinel' for p in (1, 2, 3, 4)},
    'human': {p: 'human' for p in (1, 2, 3, 4)},
}
# never converted as allies: story-bound or scripted humans
ALLY_SKIP_WORDS = ('wounded', 'sitting', 'suicidal', 'cinematic')


def faction_of(name):
    sp = species(name)
    if sp in ('grunt', 'jackal', 'elite', 'hunter'):
        return 'covenant'
    if sp.startswith('flood'):
        return 'flood'
    if sp.startswith('sentinel'):
        return 'sentinel'
    if sp.startswith('marine') or sp.startswith('crewman'):
        return 'human'
    return None


def position(name):
    sp = species(name)
    cov = {'grunt': 1, 'jackal': 2, 'elite': 3, 'hunter': 4}
    if sp in cov:
        return cov[sp]
    if sp.startswith('flood_infection'):
        return 1
    if sp.startswith('floodcarrier'):
        return 2
    if sp == FCH:
        return 3
    if sp.startswith('floodcombat'):
        return 4
    return max(1, min(4, tier_of(name)))


def faction_entries(faction, src):
    """Tier entries for variant `src` under a faction skull, or None to keep it (already
    of the faction, or not a character species: turret / vehicle drivers)."""
    have = faction_of(src)
    if have is None or have == faction:
        return None
    lad = LADDER[faction][position(src)]
    tiers = CARDS[lad][2] if isinstance(lad, str) else lad
    return tiers.get(tier_of(src))


def _hostile_team(faction, factions):
    """The team an enemy encounter of `faction` fights on. Insurrection's humans take
    Betrayal's team (Flood) -- unless The Flood is active too, then the first faction
    team no other active skull uses, so the two still fight each other."""
    if faction != 'human':
        return TEAM[faction]
    used = {TEAM[f] for f in factions if f != 'human'}
    return next((t for t in (TEAM['flood'], TEAM['covenant'], TEAM['sentinel'])
                 if t not in used), 6)


def _enc_side(e):
    """(side, live) of an _encounters row for the faction skulls. `live`: its placed squads
    that hold characters. side 'enemy': every one of them a plain enemy; 'ally': every one a
    plain ally of a character species, none story-bound or scripted (ALLY_SKIP_WORDS);
    None: a mixed encounter, or one with a boss in it."""
    live = [s for s in e['squads'] if s['chars'] and s['placed']]
    foes = [s for s in live if s['enemy'] and not s['boss']]
    friends = [s for s in live if s['ally'] and not s['boss'] and all(
        faction_of(c) and not any(w in c.lower() for w in ALLY_SKIP_WORDS)
        for c in s['chars'])]
    side = 'enemy' if len(foes) == len(live) else \
        'ally' if len(friends) == len(live) else None
    return side, live


def ally_encounters(m, hp):
    """{encounter offset: does a faction skull convert it?} for every encounter the faction
    skulls file as the player's ALLY (_enc_side), by apply_factions' own tests: an allied
    encounter with a squad the scripts seat, or one a script treats as a set piece, is
    left as it is. Reads only.

    For halo_patch.turn_view (review N5): whether Betrayal or Schism turns anybody on a
    level depends on a faction skull in force -- The Flood makes Flood forms of the Marines
    it converts, still on the player's side and Schism's to turn then, and Insurrection
    makes Marines of the allied Sentinels. An encounter this leaves out is none of the
    faction skulls' allies: an enemy one, a mixed one, one with a boss, one nobody
    places."""
    import types
    import enemy_count as ec
    sets = setpiece_names(m)
    out = {}
    for e in _encounters(m, types.SimpleNamespace(s=hp._scnr_base(m)), ec.h1_squads(m)):
        side, live = _enc_side(e)
        if live and side == 'ally':
            out[e['off']] = not any(s['bound'] for s in e['squads']) and e['name'] not in sets
    return out


def apply_factions(m, hp, factions, levels=None):
    """`factions` = faction keys of the active faction skulls. Patch-log rows."""
    import enemy_count as ec
    import h1_enemy_weapons as ew
    factions = sorted(set(f for f in factions if f in LADDER))
    if not factions:
        return []
    lv = getattr(m, '_h1_level', None) or ew.Level(m, hp)
    m._h1_level = lv
    index_cache = []

    def index_fn():
        if not index_cache:
            index_cache.append(ew.build_index(levels or [], hp.open_map))
        return index_cache[0]

    sw = Swapper(m, lv, index_fn)
    encs = _encounters(m, lv, ec.h1_squads(m))
    calls = {}
    sets = setpiece_names(m, full=calls)
    scen = next((n for c, n in m.tags if c == 'scnr'), '')
    rng = random.Random('%s|%s' % (scen, '+'.join(factions)))
    sides = {'enemy': [], 'ally': []}
    left = {'set piece': 0, 'seated by script': 0, 'mixed / boss': 0}
    crews = [0, 0]              # seated squads kept, and the converted encounters they are in
    for e in encs:
        side, live = _enc_side(e)
        if not live:
            continue
        if side is None:
            left['mixed / boss'] += 1
            continue
        e['kept'] = set()
        if any(s['bound'] for s in e['squads']):
            # a squad the scripts seat. An ENEMY encounter: the crews stay, the foot
            # soldiers beside them are converted (seated_squads, review N31) -- unless it
            # is a scripted scene for another reason, or holds nothing but crews: then
            # it stays whole, as every such encounter did, and never enters the pass (a
            # squad of it that is not placed would be repointed and flip the team of
            # the seated crews). This stands in place of the set-piece test too: the
            # very call that seats a squad makes its encounter a set-piece name.
            kept = seated_squads(m, e, calls) if side == 'enemy' else None
            if kept is None or all(s['off'] in kept for s in live):
                left['seated by script'] += 1
                continue
            e['kept'] = kept
            crews[0] += len(kept)
            crews[1] += 1
        elif e['name'] in sets:
            left['set piece'] += 1
            continue
        # a kept crew is no part of the weight that splits the encounters between skulls
        sides[side].append((e, sum(max(0, s['insane']) for s in live
                                   if s['off'] not in e['kept'])))
    rows = []
    for side in ('enemy', 'ally'):
        order = list(sides[side])
        rng.shuffle(order)
        load = {f: 0 for f in factions}
        got = {f: [] for f in factions}
        for e, w in order:
            f = min(factions, key=lambda x: (load[x], factions.index(x)))
            load[f] += w
            got[f].append(e)
        for f in factions:
            if not got[f]:
                continue
            team = _hostile_team(f, factions) if side == 'enemy' else ALLY_TEAM
            changed, flipped = 0, 0
            for e in got[f]:
                n = 0
                for s in e['squads']:
                    if s['off'] in e['kept']:
                        continue            # a seated crew, placed or not: stays as it is
                    n += _convert_squad(m, lv, sw, rng, s,
                                        lambda src, f=f: faction_entries(f, src))
                if n:           # the team follows a conversion (U3 D2, as in apply)
                    struct.pack_into('<h', m.data, e['off'] + ENC_TEAM, team)
                    flipped += 1
                changed += n
            old = '%d %s encounter(s), %d on Insane' % (
                len(got[f]), 'enemy' if side == 'enemy' else 'allied', load[f])
            if not changed:
                # "Nothing needed converting" is not "could not convert" (review R2c-u3,
                # F1). faction_entries keeps an actor that is already of the faction or is
                # no character species; where that is EVERY actor of this share, the side
                # already is what the skull asks for: The Great Journey on a Covenant level,
                # Insurrection where the allies are Marines. That used to be the failed row
                # below, with a reason that was not true (no variant lookup had failed). A
                # skip row now, and it names its side: the reason is all a skipped or failed
                # row shows. An actor of ANOTHER faction that was left as it was (no resident
                # variant, no rung for its rank) keeps the failure.
                actors = [c for e in got[f] for s in e['squads'] if s['off'] not in e['kept']
                          for c in _squad_actors(m, lv, s)]
                if all(faction_of(c) in (None, f) for c in actors):
                    rows.append({'effect': FACTION_NAMES[f], 'tag': 'scnr', 'field': 'Faction',
                                 'ok': True, 'skip': True, 'old': old,
                                 'reason': 'nothing to convert: the %s of these %d encounter(s) '
                                           'are already %s -- teams unchanged' % (
                                               'enemies' if side == 'enemy' else 'allies',
                                               len(got[f]),
                                               {'covenant': 'Covenant', 'flood': 'Flood',
                                                'sentinel': 'Sentinels'}.get(f, f))})
                    continue
                rows.append({'effect': FACTION_NAMES[f], 'tag': 'scnr', 'field': 'Faction',
                             'ok': False, 'old': old,
                             'reason': 'no squad converted to %s: no resident variant to '
                                       'convert onto -- teams unchanged' % f})
                continue
            rows.append({'effect': FACTION_NAMES[f], 'tag': 'scnr', 'field': 'Faction',
                         'ok': True, 'old': old,
                         'new': '-> %s, team %d in %d of %d encounter(s) (%d squads changed)%s' % (
                             f, team, flipped, len(got[f]), changed,
                             '' if side == 'enemy' else ', still allied')})
    if any(left.values()) or crews[0]:
        # 'seated by script': encounters left whole for a seated squad (allied ones, ones
        # that are a scripted scene for another reason, ones that hold nothing but crews)
        rows.append({'effect': 'faction skulls', 'tag': 'scnr', 'field': 'left alone',
                     'ok': True,
                     'new': ', '.join(
                         ['%d %s' % (n, k) for k, n in left.items() if n]
                         + (['%d seated squad(s) kept as they are in %d converted encounter(s)'
                             % tuple(crews)] if crews[0] else []))})
    if sw.recycled or sw.appended or sw.slotted:
        rows.append({'effect': 'faction skulls', 'tag': 'scnr', 'field': 'Actor Palette',
                     'ok': True, 'old': '%d entries' % len(lv.pal_names),
                     'new': '%d unused entries reused, %d appended, %d slot(s)%s' % (
                         sw.recycled, sw.appended, sw.slotted,
                         '; OVER 64' if len(lv.pal_names) > PALETTE_MAX else '')})
    for n in sw.notes:
        rows.append({'effect': 'faction skulls', 'tag': 'scnr', 'field': 'variant',
                     'ok': True, 'new': n})
    rows.extend(sw.plan_rows('faction skulls'))
    lv.rescan()
    m.actv_alias = dict(lv.alias)
    return rows
