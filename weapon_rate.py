"""A weapon's own rate of fire, in the unit an enemy's Rate Of Fire counts in.

An enemy's `Rate Of Fire` (Halo 1: the actor variant's own field; from Halo 2 on: one
number per difficulty in the Firing Patterns of a character's Firing Pattern Properties
row, one row per weapon) is TRIGGER PULLS a second. Seen in game (reports/
u5_ingame_tests.md, Reach): a number N is N pulls a second, capped neither by the
weapon's Rounds Per Second nor by its Fire Recovery Time, decimals included, and on a
burst weapon each pull is the whole burst; a stored 0 is the HELD trigger -- the weapon
fires at its own cadence, ramp and all. So a 0 is not "no rate": it stands for a number
that is a property of the weapon alone, and a step that multiplies the field does
nothing on it. This module is the one place that number is worked out, for the card
steps (halo_patch) and for the Armed passes' Grunt half rate alike.

A trigger is pulled 15 times a second at most (PULL_CEILING): a pull is a press and a
release, two ticks. Seen in Reach (the same report, boots `beam` and `pulls`): on the
Focus Rifle every number from 15 to 1000 did the same, a little over half of the held
beam; on a Plasma Rifle with a tag rate of 20 the held trigger and 30 pulls a second
counted alike. A number below the ceiling counts as written, between the tick rungs
too (13 is 13 pulls a second, 10 is 10).

A HELD trigger is rounded to ticks, in an enemy's hands as in the player's (`held_rate`,
the fire rule of sprint_toolkit/ttk_common.tick_shots): every tick rate / 30 is added to
a sum, a round leaves when the sum reaches 1, and the sum starts over -- a round every
ceil(30 / rate) ticks. So a tag rate of 20 or 25 fires 15, 11 to 13 fire 10, 8 and 9
fire 7.5; only a beam (30) outruns a pulled trigger. `own_rate` reports that real rate
for a held automatic: it is the number that equals the held trigger.

The weapon's own cadence, from its first trigger and first barrel. The trigger's
Behavior decides which number paces it:

  held automatic      Behavior 0 ("spew": Assault Rifle, Needler, Plasma Rifle, the
                      beams): Rounds Per Second, the higher bound -- the rate a held
                      trigger ramps to -- as the ticks let it fire (`held_rate`: the
                      Halo 2 Plasma Rifle's 9 is 7.5). Its Fire Recovery Time is NOT read: Reach and
                      Halo 4 give most automatics one that would halve them (Needler
                      8 to 12 rounds a second, recovery 0.2 s; the Warthog's chaingun 5
                      to 15, recovery 0.33 s), and a Plasma Rifle staged at 30 rounds a
                      second with a recovery time overheated as fast as 30 a second
                      does (sprint_toolkit/reports/rof_test.jsonl, all five games).
  one shot a pull     every other Behavior (Magnum, Sniper Rifle, Shotgun, Rocket
                      Launcher, and the Fuel Rod Gun, whose Shots Per Fire is 0):
                      1 / Fire Recovery Time, or its Rounds Per Second where that is
                      set and slower (the DMR's 3, a tank cannon's 1). Halo 2 leaves
                      Rounds Per Second at 0 on these and the later games at 30, one a
                      tick: neither is a limit.
  burst weapon        Shots Per Fire above 1: the bursts a second,
                      1 / (Shots Per Fire / Rounds Per Second + Fire Recovery Time).
  charge weapon       its first trigger has a Charging Time: NO rate. Held, the enemy
                      charges it and it stays overheated (seen on the Plasma Pistol), so
                      a row that ships 0 there is left at 0 (the user's decision).
  melee weapon        NO rate either (the same decision): the weapons of the melee
                      folder (Halo 1: the weapon flag the ported melee weapons carry),
                      and any weapon without a barrel.

Halo 1 triggers have no Behavior, no Shots Per Fire and no Fire Recovery Time: the
trigger's Rounds Per Second is the cadence, rounded to ticks the same way. The
one-shot-a-pull and burst cadences are NOT rounded here: they lie within 4 % of what
the ticks give, and no enemy was counted on them.

A stored 0 is stepped only where the weapon's own rate lies BELOW the ceiling
(`fill_rate`, which `zero_table` asks). Where the weapon really fires 15 rounds a second
or more held -- a tag rate of 15 up to below 30: the SMG, the chain guns, the SAW (20),
Halo 2's Enforcer needler (25) -- a number in the 0's place fires the same 15 at best,
so a step up changes nothing there; on a beam (30) a number is a little over half the
held beam. Those rows keep their 0. The real rate is still reported at and above the
ceiling, for the rule that halves it: half of 15 or 30 is within what a pulled trigger
does, and a beam pulled 15 times a second is still a steady beam, at about six tenths
of the held one's damage (seen). And a 0 that several firing rows share is filled only
where their weapons agree on the rate (`zero_table`).

Offsets are fixed per game (LAYOUT) and checked against the Assembly plugins by
`check_layout` -- the validator calls it, so a plugin that moves a field is reported.
Nothing here writes to a map."""
import struct

BS = chr(92)
MELEE_FOLDER = BS + 'melee' + BS

AUTO, RECOVERY, BURST, CHARGE, MELEE, NONE = 'auto', 'recovery', 'burst', 'charge', 'melee', 'none'
#: game ticks a second: a weapon at this rate fires every tick
TICK = 30.0
#: the most trigger pulls a second an enemy makes: a pull is a press and a release, two
#: ticks. Seen in Reach on a beam and on a bolt weapon (reports/u5_ingame_tests.md, boots
#: `beam` and `pulls`): every Rate Of Fire from 15 to 1000 did what 15 does.
PULL_CEILING = TICK / 2.0
#: Halo 1: weap Flags and the bit the ported melee weapons carry (h1_enemy_weapons.AI_WEAPON_MELEE)
H1_WEAP_FLAGS, H1_MELEE_BIT = 0x308, 1 << 15

#: game -> where a weapon keeps what paces it and where an enemy keeps its firing rows.
#:   barrels / triggers   (block offset in the weap tag, element size)
#:   rps                  Rounds Per Second: (lower, upper) in the barrel element
#:   spf                  Shots Per Fire, upper (int16), or None
#:   recovery             Fire Recovery Time, or None
#:   charging             Charging Time in the trigger element
#:   behavior             the trigger's Behavior (int16; 0 = spew, the held automatic), or None
#:   rows                 the character's Firing Pattern Properties blocks: (offset, element size)
#:   row_weapon           the datum index of the row's weapon reference, in the row element
#:   patterns             (offset of the Firing Patterns block in the row, element size);
#:                        Rate Of Fire is the first float of a pattern element
#: Halo 1 has no rows: the actor variant holds ONE weapon reference and ONE Rate Of Fire.
LAYOUT = {
    'Halo 1': {'tag': 'actv', 'barrels': (0x4FC, 0x114), 'rps': (0x4, 0x8), 'spf': None,
               'recovery': None, 'triggers': (0x4FC, 0x114), 'charging': 0x48, 'behavior': None,
               'actv_weapon': 0x64 + 0xC, 'actv_rate': 0x78},
    'Halo 2': {'tag': 'char', 'barrels': (0x2D0, 0xEC), 'rps': (0x4, 0x8), 'spf': 0x1E,
               'recovery': 0x20, 'triggers': (0x2C8, 0x40), 'charging': 0x1C, 'behavior': 0x6,
               'rows': ((0xD4, 0x10),), 'row_weapon': 0x4, 'patterns': (0x8, 0x40)},
    'Halo 3': {'tag': 'char', 'barrels': (0x43C, 0x134), 'rps': (0x4, 0x8), 'spf': 0x1E,
               'recovery': 0x20, 'triggers': (0x430, 0x90), 'charging': 0x1C, 'behavior': 0x6,
               'rows': ((0x180, 0x1C),), 'row_weapon': 0xC, 'patterns': (0x10, 0x40)},
    'Halo 3: ODST': {'tag': 'char', 'barrels': (0x44C, 0x134), 'rps': (0x4, 0x8), 'spf': 0x1E,
                     'recovery': 0x20, 'triggers': (0x440, 0x90), 'charging': 0x1C, 'behavior': 0x6,
                     'rows': ((0x1A4, 0x1C),), 'row_weapon': 0xC, 'patterns': (0x10, 0x40)},
    'Halo Reach': {'tag': 'char', 'barrels': (0x408, 0x184), 'rps': (0x4, 0x8), 'spf': 0x26,
                   'recovery': 0x28, 'triggers': (0x3FC, 0x8C), 'charging': 0x1C, 'behavior': 0x6,
                   'rows': ((0x1F8, 0x1C),), 'row_weapon': 0xC, 'patterns': (0x10, 0x40)},
    # Halo 4 keeps a second set of rows for extreme range, laid out the same
    'Halo 4': {'tag': 'char', 'barrels': (0x518, 0x190), 'rps': (0x4, 0x8), 'spf': 0x26,
               'recovery': 0x28, 'triggers': (0x50C, 0xAC), 'charging': 0x1C, 'behavior': 0x6,
               'rows': ((0x210, 0x1C), (0x21C, 0x1C)), 'row_weapon': 0xC,
               'patterns': (0x10, 0x40)},
}

#: the plugin names behind LAYOUT, for check_layout: key -> (tag class, block chain, field)
_PLUGIN_NAMES = {
    'rps_lo': ('weap', ('Barrels',), 'Rounds Per Second'),
    'rps_hi': ('weap', ('Barrels',), 'Rounds Per Second Max'),
    'spf': ('weap', ('Barrels',), 'Shots Per Fire Max'),
    'recovery': ('weap', ('Barrels',), 'Fire Recovery Time'),
    'charging': ('weap', ('New Triggers',), 'Charging Time'),
    'behavior': ('weap', ('New Triggers',), 'Behavior'),
    'rate': ('char', ('Firing Pattern Properties', 'Firing Patterns'), 'Rate Of Fire'),
}
_PLUGIN_NAMES_H1 = {
    'rps_lo': ('weap', ('Triggers',), 'Rounds Per Second'),
    'rps_hi': ('weap', ('Triggers',), 'Rounds Per Second Max'),
    'charging': ('weap', ('Triggers',), 'Charging Time'),
    'rate': ('actv', (), 'Rate Of Fire'),
}


def _game(game):
    return str(game).strip()


def _f32(m, off):
    return struct.unpack_from('<f', m.data, off)[0]


def _as_f32(x):
    return struct.unpack('<f', struct.pack('<f', x))[0]


def held_rate(rps):
    """What a held automatic with this Rounds Per Second really fires, in rounds a second:
    the fire rule measured on the player's weapons in every game (2026-11-23, sprint_toolkit/
    ttk_common.tick_shots) and seen in an enemy's hands in Reach (boot `pulls`: a tag rate of
    20 fired 15). Every tick rate / 30 is added, in float32, to a sum that starts at 0; a
    round leaves on the tick the sum reaches 1, and the sum starts over. 30 and above: every
    tick."""
    if not rps or rps <= 0:
        return rps
    step = _as_f32(rps / TICK)
    if step >= 1.0:
        return TICK
    total, ticks = 0.0, 0
    while total < 1.0 and ticks < 100000:
        total = _as_f32(total + step)
        ticks += 1
    return TICK / ticks


def cadence(rps_lo, rps_hi, shots, recovery, spew=True):
    """(pulls a second or None, AUTO / RECOVERY / BURST / NONE) of one barrel's numbers --
    the rule of this module's docstring, without the charge and melee tests. `spew`: the
    trigger is the held automatic (Behavior 0; every Halo 1 trigger); its rate is the
    REAL one, `held_rate` of the higher Rounds Per Second."""
    rps = max(rps_lo or 0.0, rps_hi or 0.0)
    recovery = recovery if recovery and recovery > 0 else 0.0
    if shots and shots > 1 and rps > 0:
        return 1.0 / (shots / rps + recovery), BURST
    if spew:
        return (held_rate(rps), AUTO) if rps > 0 else (None, NONE)
    # one shot a pull: the recovery time, or a Rounds Per Second that is set and slower
    # (0 and one a tick are no limit)
    limits = [x for x in (rps if 0 < rps < TICK else 0.0, 1.0 / recovery if recovery else 0.0) if x]
    if not limits:
        return (rps, RECOVERY) if rps > 0 else (None, NONE)
    return min(limits), RECOVERY


def weapon_base(m, name):
    """The base of the weap tag of this exact path in the map, or None."""
    if not name:
        return None
    return dict(m.find_tags('weap', name)).get(name)


def own_rate(m, game, weapon):
    """(rate, kind) of the weapon of this tag path in this map. `rate` is its own held
    cadence in trigger pulls a second, or None where the weapon has none to stand for a
    stored 0 (kind CHARGE, MELEE, NONE). Answers are kept on the map object: a patch asks
    for the same handful of weapons again and again."""
    L = LAYOUT.get(_game(game))
    if L is None or not weapon:
        return None, NONE
    memo = m.__dict__.setdefault('_weapon_rate_memo', {})
    if weapon in memo:
        return memo[weapon]
    base = weapon_base(m, weapon)
    out = (None, NONE)
    if base is not None:
        barrels = m.follow_all(base, [L['barrels'][0]], [L['barrels'][1]], 'all')
        triggers = m.follow_all(base, [L['triggers'][0]], [L['triggers'][1]], 'all')
        if MELEE_FOLDER in weapon.lower() or (
                L['tag'] == 'actv' and m.u32(base + H1_WEAP_FLAGS) & H1_MELEE_BIT):
            out = (None, MELEE)
        elif not barrels:
            out = (None, MELEE if not triggers else NONE)
        elif triggers and _f32(m, triggers[0] + L['charging']) > 0:
            out = (None, CHARGE)
        else:
            b = barrels[0]
            shots = struct.unpack_from('<h', m.data, b + L['spf'])[0] if L['spf'] is not None else 0
            rec = _f32(m, b + L['recovery']) if L['recovery'] is not None else 0.0
            spew = L['behavior'] is None or not triggers or \
                struct.unpack_from('<h', m.data, triggers[0] + L['behavior'])[0] == 0
            out = cadence(_f32(m, b + L['rps'][0]), _f32(m, b + L['rps'][1]), shots, rec, spew)
    memo[weapon] = out
    return out


def fill_rate(rate):
    """The rate a stored 0 can be stepped from, or None: a weapon's own (real) rate where
    it lies below PULL_CEILING. At the ceiling the held trigger is as fast as a trigger
    gets -- a number in its place fires the same 15 (the SAW, whose tag says 20, fires 15
    held) -- and on a beam a number is a little over half the held beam: the 0 stays.
    Every Rate Of Fire step goes UP today; one that went down would have to be let through
    here where its result lies below the ceiling."""
    return rate if rate and rate < PULL_CEILING else None


def firing_rows(m, game, tag_base, name_of):
    """The firing rows of one character (Halo 1: one actor variant): a list of
    {'weapon': tag path or None, 'row': offset of the row element (Halo 1: the tag base),
     'rates': [absolute offset of each Rate Of Fire field]}.
    `name_of(datum index) -> tag path` is halo_patch._tag_name_by_id bound to the map."""
    L = LAYOUT.get(_game(game))
    if L is None:
        return []
    if L['tag'] == 'actv':
        ident = struct.unpack_from('<I', m.data, tag_base + L['actv_weapon'])[0]
        return [{'weapon': name_of(ident) if ident != 0xFFFFFFFF else None, 'row': tag_base,
                 'rates': [tag_base + L['actv_rate']]}]
    out = []
    p_off, p_es = L['patterns']
    for r_off, r_es in L['rows']:
        for row in m.follow_all(tag_base, [r_off], [r_es], 'all'):
            ident = struct.unpack_from('<I', m.data, row + L['row_weapon'])[0]
            out.append({'weapon': name_of(ident) if ident != 0xFFFFFFFF else None, 'row': row,
                        'rates': list(m.follow_all(row, [p_off], [p_es], 'all'))})
    return out


def zero_table(m, game, name_of):
    """{absolute offset: rate} for every enemy Rate Of Fire field of the map that stores 0
    and can be read as ONE rate: the own rate, below what a trigger can be pulled at
    (`fill_rate`), of the weapon of every firing row that reaches the field.

    "Every row" is the point. The map builder stores identical blocks once, so two rows --
    of one character or of two -- can hold the SAME Firing Patterns block: ai\\generic's
    all-zero patterns serve the Assault Rifle and the SMG alike. A field can hold one
    number, so it is filled only where all its rows agree; where they name weapons of
    different rates, or one of them a charge weapon, a melee weapon or a weapon at or
    above the pull ceiling (SMG, SAW, a beam: its 0 must stay the held trigger), it stays 0
    and the step does not act there. A row whose weapon is not in this map has no say:
    nobody can hold it. Read over ALL characters, not just a card's: the field is every
    sharer's whoever writes it."""
    L = LAYOUT.get(_game(game))
    if L is None:
        return {}
    want = {}                       # offset -> the rate its rows agree on, None once they do not
    for _name, base in m.find_tags(L['tag'], '*'):
        for row in firing_rows(m, game, base, name_of):
            if not row['weapon']:
                continue
            zeros = [o for o in row['rates'] if _f32(m, o) == 0.0]
            if not zeros:
                continue
            rate = fill_rate(own_rate(m, game, row['weapon'])[0])
            for o in zeros:
                if o not in want:
                    want[o] = rate
                elif want[o] is not None and (rate is None or abs(want[o] - rate) > 1e-6):
                    want[o] = None
    return {o: r for o, r in want.items() if r}


def zero_fills(m, game, tag_base, name_of, table=None):
    """{absolute offset of a Rate Of Fire field that stores 0: the rate it stands for} for
    one character / actor variant: its fields in `zero_table` (pass `table` when asking for
    several tags of one map). A charge or melee weapon's 0, that of a weapon at or above
    the pull ceiling (SMG, SAW, a beam), a row without a weapon and a field whose rows
    disagree are left out: they stay 0. Keyed by offset, so two tags that share one block
    (a clone, a variant) name each field once."""
    if table is None:
        table = zero_table(m, game, name_of)
    return {o: table[o] for row in firing_rows(m, game, tag_base, name_of)
            for o in row['rates'] if o in table}


def shared_rows(m, game, tag_bases, name_of):
    """[(row offset, [its Rate Of Fire field offsets])]: the firing rows of these tags whose
    weapon has a rate a 0 can be stepped from (`fill_rate`), but whose held (0) fields
    `zero_table` must leave alone because the Firing Patterns block is shared with a row
    that reads it otherwise -- a weapon of another rate, or one whose 0 has to stay the
    held trigger (the Assault Rifle's row beside the SAW's). Such a row can be
    stepped once it holds its OWN copy of the block (the patcher makes one, halo_patch.
    _own_firing_patterns): 128 to 256 bytes. Every such row of the tags is named, not all
    but one: the block may be shared with characters outside the tags as well. Halo 1 has
    no shared rows."""
    L = LAYOUT.get(_game(game))
    if L is None or L['tag'] == 'actv':
        return []

    def usable(weapon):
        return fill_rate(own_rate(m, game, weapon)[0])

    want, clash = {}, set()
    for _name, base in m.find_tags(L['tag'], '*'):
        for row in firing_rows(m, game, base, name_of):
            if not row['weapon']:
                continue
            zeros = [o for o in row['rates'] if _f32(m, o) == 0.0]
            if not zeros:
                continue
            rate = usable(row['weapon'])
            for o in zeros:
                if o not in want:
                    want[o] = rate
                elif (want[o] is None) != (rate is None) or (
                        rate is not None and abs(want[o] - rate) > 1e-6):
                    clash.add(o)
    out, seen = [], set()
    for base in tag_bases:
        for row in firing_rows(m, game, base, name_of):
            if row['row'] in seen or not row['weapon'] or not row['rates']:
                continue
            seen.add(row['row'])
            if usable(row['weapon']) and any(o in clash for o in row['rates']):
                out.append((row['row'], list(row['rates'])))
    return out


def check_layout(game, plugin_of):
    """Problems (a list of strings) where LAYOUT disagrees with the Assembly plugins.
    `plugin_of(tag class)` returns the game's plugin object (its `.fields` are dicts with
    name, offset, block_chain, block_offsets, block_sizes) or None."""
    g = _game(game)
    L = LAYOUT.get(g)
    if L is None:
        return ['%s: no layout' % g]
    h1 = L['tag'] == 'actv'
    names = _PLUGIN_NAMES_H1 if h1 else _PLUGIN_NAMES
    want = {'rps_lo': (L['barrels'], L['rps'][0]), 'rps_hi': (L['barrels'], L['rps'][1]),
            'charging': (L['triggers'], L['charging'])}
    if not h1:
        want['spf'] = (L['barrels'], L['spf'])
        want['recovery'] = (L['barrels'], L['recovery'])
        want['behavior'] = (L['triggers'], L['behavior'])
    problems = []
    for key, (cls, chain, field) in sorted(names.items()):
        plug = plugin_of(cls)
        if plug is None:
            problems.append('%s: no %s plugin' % (g, cls))
            continue
        hits = [f for f in plug.fields if f['name'] == field
                and tuple(str(b) for b in f['block_chain']) == chain]
        if not hits:
            problems.append('%s: the %s plugin has no field %r in %s' % (g, cls, field, '/'.join(chain) or 'the tag'))
            continue
        f = hits[0]
        if key == 'rate':
            if h1:
                got, mine = (f['offset'],), (L['actv_rate'],)
            else:
                got = (tuple(f['block_offsets']), tuple(f['block_sizes']), f['offset'])
                mine = ((L['rows'][0][0], L['patterns'][0]), (L['rows'][0][1], L['patterns'][1]), 0)
        else:
            (b_off, b_es), off = want[key]
            got = (tuple(f['block_offsets']), tuple(f['block_sizes']), f['offset'])
            mine = ((b_off,), (b_es,), off)
        if got != mine:
            problems.append('%s: %s %s is at %r in the plugin, weapon_rate.LAYOUT says %r'
                            % (g, cls, field, got, mine))
    return problems
