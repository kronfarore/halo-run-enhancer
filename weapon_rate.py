"""A weapon's own rate of fire, in the unit an enemy's Rate Of Fire counts in.

An enemy's `Rate Of Fire` (Halo 1: the actor variant's own field; from Halo 2 on: one
number in each pattern element -- 1, 2 or 4 a row, and not one a difficulty -- of a
character's Firing Pattern Properties row, one row per weapon) is TRIGGER PULLS a second. Seen in game (reports/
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

The weapon's own cadence, from its first trigger and the barrel THAT TRIGGER FIRES: its
Primary Barrel Index (`fired_barrel`), not simply the first barrel. Halo 2's Carbine keeps
an unused barrel in front of the live one (two shots a pull with 0.35 s recovery; the
trigger names the second: one shot, 0.14 s), and read by its first barrel it came out at
2.07 pulls a second where it fires 7.14 (review R4a FA3). The trigger's Behavior decides
which number paces it:

  held automatic      Behavior 0 ("spew": Assault Rifle, Needler, Plasma Rifle, the
                      beams): Rounds Per Second, the higher bound -- the rate a held
                      trigger ramps to -- as the ticks let it fire (`held_rate`: the
                      Halo 2 Plasma Rifle's 9 is 7.5). Its Fire Recovery Time is NOT read: Reach and
                      Halo 4 give most automatics one that would halve them (Needler
                      8 to 12 rounds a second, recovery 0.2 s; the Warthog's chaingun 5
                      to 15, recovery 0.33 s), and a Plasma Rifle staged at 30 rounds a
                      second with a recovery time overheated as fast as 30 a second
                      does (sprint_toolkit/reports/rof_test.jsonl, all five games).
                      That holds for Shots Per Fire 0, which is what these weapons
                      carry. With Shots Per Fire exactly 1 the held trigger DOES wait
                      out its Fire Recovery Time, rounded UP to whole ticks (the same
                      file, the 'recb' records, all five games: 0.11333 s is 4 ticks,
                      7.5 a second): such a weapon is paced like the one-shot weapons
                      below, by 30 / the recovery in whole ticks, or by its Rounds Per
                      Second where that is slower. Halo 4's Mammoth main gun (6 s:
                      one shot in six seconds) and Reach's Shade flak cannon (1 s)
                      are the shipped ones (review R4a FA9: read without this, both
                      came out as 30-a-second beams).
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
the ticks give, and no enemy was counted on them. The one exception is the HELD
trigger with one shot a fire (above): its recovery is rounded up to whole ticks, as it
was measured.

What a card step does with all this -- the rate as far as a trigger goes, the rest on the
burst, within what the weapon's heat allows -- is "Volume of Fire": see the notes above
`difficulty_scales` and the functions below them (`rate_step`, `burst_limit`,
`volume_plan`). The real rate is reported at and above the ceiling too, for the rule that
halves it: half of 15 or 30 is within what a pulled trigger does, and a beam pulled 15
times a second is still a steady beam, at about six tenths of the held one's damage (seen).

Offsets are fixed per game (LAYOUT) and checked against the Assembly plugins by
`check_layout` -- the validator calls it, so a plugin that moves a field is reported.
Nothing here writes to a map."""
import math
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
#: a Fire Recovery Time is rounded UP to whole ticks (the held one-shot trigger, `cadence`);
#: this much of a tick is forgiven first. The tags store a time of N ticks as N x float32(1 /
#: 30), which reads back a hair OVER N ticks -- the Mammoth main gun's 6 s is stored as
#: 6.0000005, 180.00001 ticks -- and must not count as N + 1.
RECOVERY_TICK_SLACK = 1e-3
#: the difficulties in the order of the globals' per-difficulty fields (the tool's names)
DIFFICULTIES = ('Easy', 'Normal', 'Hard', 'Impossible')
_DIFFICULTY_ALIASES = {'heroic': 'Hard', 'legendary': 'Impossible'}
#: in an element of the globals' Difficulty block: the enemies' Rate of Fire scale and their
#: Burst Separation scale, one float a difficulty from here on
DIFF_RATE, DIFF_PAUSE = 0xA0, 0xE0
#: the games that READ the table's Rate of Fire scale (played 2026-12-29: Halo 1 multiplies a
#: written number by it; Halo 2, Reach and Halo 4 do nothing with it; Halo 3 and ODST ship 1
#: on every difficulty and were not played with another value)
RATE_SCALE_READ = ('Halo 1',)
#: Halo 1: weap Flags and the bit the ported melee weapons carry (h1_enemy_weapons.AI_WEAPON_MELEE)
H1_WEAP_FLAGS, H1_MELEE_BIT = 0x308, 1 << 15

#: game -> where a weapon keeps what paces it and where an enemy keeps its firing rows.
#:   barrels / triggers   (block offset in the weap tag, element size)
#:   rps                  Rounds Per Second: (lower, upper) in the barrel element
#:   spf                  Shots Per Fire, upper (int16), or None
#:   recovery             Fire Recovery Time, or None
#:   charging             Charging Time in the trigger element
#:   behavior             the trigger's Behavior (int16; 0 = spew, the held automatic), or None
#:   barrel_index         the trigger's Primary Barrel Index (int16): which element of the
#:                        barrels this trigger fires; -1 or a number past the end is read as
#:                        barrel 0 (the charge weapons and a one-barrel turret carry -1).
#:                        Halo 1 has no such field: its triggers ARE its barrels
#:   rows                 the character's Firing Pattern Properties blocks: (offset, element size)
#:   row_weapon           the datum index of the row's weapon reference, in the row element
#:   patterns             (offset of the Firing Patterns block in the row, element size);
#:                        Rate Of Fire is the first float of a pattern element
#:   heat                 the weapon's Overheated Threshold and Heat Loss Per Second (in the
#:                        tag) and Heat Generated Per Round (in the barrel element)
#:   burst                Burst Duration lower / upper, Burst Separation lower / upper: in
#:                        the pattern element (Halo 1: in the actor variant)
#:   difficulty           the globals' Difficulty block (offset in matg, element size); its
#:                        per-difficulty scales sit at DIFF_RATE and DIFF_PAUSE
#:   never_overheats      (the weapon's Secondary Flags, the bit "never overheats"), Reach and
#:                        Halo 4 only -- Halo 4's plugin names the bit; Reach's does not, there
#:                        it is the one bit the Plasma Repeater alone carries among the heat
#:                        weapons, and the kit's tag names it
#: Halo 1 has no rows: the actor variant holds ONE weapon reference and ONE Rate Of Fire.
LAYOUT = {
    'Halo 1': {'tag': 'actv', 'barrels': (0x4FC, 0x114), 'rps': (0x4, 0x8), 'spf': None,
               'recovery': None, 'triggers': (0x4FC, 0x114), 'charging': 0x48, 'behavior': None,
               'actv_weapon': 0x64 + 0xC, 'actv_rate': 0x78,
               'heat': (0x350, 0x35C, 0xB8), 'burst': (0xE0, 0xE4, 0xE8, 0xEC),
               'difficulty': (0x11C, 0x284)},
    'Halo 2': {'tag': 'char', 'barrels': (0x2D0, 0xEC), 'rps': (0x4, 0x8), 'spf': 0x1E,
               'recovery': 0x20, 'triggers': (0x2C8, 0x40), 'charging': 0x1C, 'behavior': 0x6,
               'barrel_index': 0x8,
               'rows': ((0xD4, 0x10),), 'row_weapon': 0x4, 'patterns': (0x8, 0x40),
               'heat': (0x154, 0x160, 0xA4), 'burst': (0x20, 0x24, 0x28, 0x2C),
               'difficulty': (0xF8, 0x284)},
    'Halo 3': {'tag': 'char', 'barrels': (0x43C, 0x134), 'rps': (0x4, 0x8), 'spf': 0x1E,
               'recovery': 0x20, 'triggers': (0x430, 0x90), 'charging': 0x1C, 'behavior': 0x6,
               'barrel_index': 0x8,
               'rows': ((0x180, 0x1C),), 'row_weapon': 0xC, 'patterns': (0x10, 0x40),
               'heat': (0x1C8, 0x1D4, 0xE4), 'burst': (0x20, 0x24, 0x28, 0x2C),
               'difficulty': (0x410, 0x230)},
    'Halo 3: ODST': {'tag': 'char', 'barrels': (0x44C, 0x134), 'rps': (0x4, 0x8), 'spf': 0x1E,
                     'recovery': 0x20, 'triggers': (0x440, 0x90), 'charging': 0x1C, 'behavior': 0x6,
                     'barrel_index': 0x8,
                     'rows': ((0x1A4, 0x1C),), 'row_weapon': 0xC, 'patterns': (0x10, 0x40),
                     'heat': (0x1D8, 0x1E4, 0xE4), 'burst': (0x20, 0x24, 0x28, 0x2C),
                     'difficulty': (0x420, 0x230)},
    'Halo Reach': {'tag': 'char', 'barrels': (0x408, 0x184), 'rps': (0x4, 0x8), 'spf': 0x26,
                   'recovery': 0x28, 'triggers': (0x3FC, 0x8C), 'charging': 0x1C, 'behavior': 0x6,
                   'barrel_index': 0x8,
                   'rows': ((0x1F8, 0x1C),), 'row_weapon': 0xC, 'patterns': (0x10, 0x40),
                   'heat': (0x23C, 0x248, 0x150), 'burst': (0x20, 0x24, 0x28, 0x2C),
                   'difficulty': (0x42C, 0x284), 'never_overheats': (0x208, 6)},
    # Halo 4 keeps a second set of rows for extreme range, laid out the same
    'Halo 4': {'tag': 'char', 'barrels': (0x518, 0x190), 'rps': (0x4, 0x8), 'spf': 0x26,
               'recovery': 0x28, 'triggers': (0x50C, 0xAC), 'charging': 0x1C, 'behavior': 0x6,
               'barrel_index': 0x8,
               'rows': ((0x210, 0x1C), (0x21C, 0x1C)), 'row_weapon': 0xC,
               'patterns': (0x10, 0x40),
               'heat': (0x2F0, 0x2FC, 0x15C), 'burst': (0x20, 0x24, 0x28, 0x2C),
               'difficulty': (0x5BC, 0x284), 'never_overheats': (0x2A4, 6)},
}

#: the plugin names behind LAYOUT, for check_layout: key -> (tag class, block chain, field)
_PLUGIN_NAMES = {
    'rps_lo': ('weap', ('Barrels',), 'Rounds Per Second'),
    'rps_hi': ('weap', ('Barrels',), 'Rounds Per Second Max'),
    'spf': ('weap', ('Barrels',), 'Shots Per Fire Max'),
    'recovery': ('weap', ('Barrels',), 'Fire Recovery Time'),
    'charging': ('weap', ('New Triggers',), 'Charging Time'),
    'behavior': ('weap', ('New Triggers',), 'Behavior'),
    'barrel_index': ('weap', ('New Triggers',), 'Primary Barrel Index'),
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
    REAL one, `held_rate` of the higher Rounds Per Second.

    A held trigger with Shots Per Fire EXACTLY 1 and a Fire Recovery Time is no automatic:
    it fires one shot and waits out the recovery, rounded UP to whole ticks (measured,
    rof_test.jsonl 'recb'; RECOVERY_TICK_SLACK), and is answered as a one-shot weapon --
    the slower of that and its Rounds Per Second as the ticks let it fire. Shots Per Fire
    0 stays the automatic whose recovery is not read: the Needler, the SAW and the chain
    guns rest on it."""
    rps = max(rps_lo or 0.0, rps_hi or 0.0)
    recovery = recovery if recovery and recovery > 0 else 0.0
    if shots and shots > 1 and rps > 0:
        return 1.0 / (shots / rps + recovery), BURST
    if spew:
        if shots == 1 and recovery:
            ticks = max(1, int(math.ceil(recovery * TICK - RECOVERY_TICK_SLACK)))
            paced = TICK / ticks
            return (min(paced, held_rate(rps)) if rps > 0 else paced), RECOVERY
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


def fired_barrel(m, L, barrels, triggers):
    """The barrel element the weapon's FIRST trigger fires, of `barrels` and `triggers` as
    follow_all lists them: the one its Primary Barrel Index names. -1, a number past the end,
    a weapon without a trigger and Halo 1 (no such field) answer the first barrel; None
    without a barrel."""
    if not barrels:
        return None
    off = L.get('barrel_index')
    if off is None or not triggers:
        return barrels[0]
    i = struct.unpack_from('<h', m.data, triggers[0] + off)[0]
    return barrels[i] if 0 <= i < len(barrels) else barrels[0]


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
            b = fired_barrel(m, L, barrels, triggers)
            shots = struct.unpack_from('<h', m.data, b + L['spf'])[0] if L['spf'] is not None else 0
            rec = _f32(m, b + L['recovery']) if L['recovery'] is not None else 0.0
            spew = L['behavior'] is None or not triggers or \
                struct.unpack_from('<h', m.data, triggers[0] + L['behavior'])[0] == 0
            out = cadence(_f32(m, b + L['rps'][0]), _f32(m, b + L['rps'][1]), shots, rec, spew)
    memo[weapon] = out
    return out


def firing_rows(m, game, tag_base, name_of):
    """The firing rows of one character (Halo 1: one actor variant): a list of
    {'weapon': tag path or None, 'row': offset of the row element (Halo 1: the tag base),
     'rates': [absolute offset of each Rate Of Fire field], 'set': 0 (Halo 4's rows for
     extreme range: 1)}.
    `name_of(datum index) -> tag path` is halo_patch._tag_name_by_id bound to the map."""
    L = LAYOUT.get(_game(game))
    if L is None:
        return []
    if L['tag'] == 'actv':
        ident = struct.unpack_from('<I', m.data, tag_base + L['actv_weapon'])[0]
        return [{'weapon': name_of(ident) if ident != 0xFFFFFFFF else None, 'row': tag_base,
                 'rates': [tag_base + L['actv_rate']], 'set': 0}]
    out = []
    p_off, p_es = L['patterns']
    for k, (r_off, r_es) in enumerate(L['rows']):
        for row in m.follow_all(tag_base, [r_off], [r_es], 'all'):
            ident = struct.unpack_from('<I', m.data, row + L['row_weapon'])[0]
            out.append({'weapon': name_of(ident) if ident != 0xFFFFFFFF else None, 'row': row,
                        'rates': list(m.follow_all(row, [p_off], [p_es], 'all')), 'set': k})
    return out


# ---- Volume of Fire: what a card step does to an enemy's Rate Of Fire -----------------------
# The user, 2026-12-28 (reports/u5_ingame_tests.md, "Longer bursts where the rate is capped"):
# where the rate is capped the burst gets longer instead -- "Volume of Fire" -- and "for the
# limit, two bursts and then overheating is fine enough", worked out from "the live overheat
# time if the heat of the weapon was changed".
#
# What a rate step is after is more shots a burst, and shots a burst are rate x burst length.
# So the step raises that product: the rate takes of it what a trigger can do, and what is
# left over multiplies Burst Duration, which stands in the same pattern element and is taken
# by the game as written (seen at 1, 6 and 12 s).
#
#   a number              is stepped as written, up to the cap; the rest goes on the burst
#   a held trigger (0)    below the ceiling: the 0 is replaced by the weapon's real rate,
#                         stepped, up to the cap; at or above the ceiling (SMG, SAW, a beam)
#                         the 0 stays and the WHOLE step goes on the burst
#   charge, melee         a held trigger without a rate: nothing is touched (the user,
#                         2026-12-23: those rows stay at 0)
#
# The cap and the difficulty table. The globals hold, for every difficulty, a scale for the
# enemies' Rate of Fire and one for their Burst Separation. Played in all six games on
# 2026-12-29 (reports/u5_ingame_tests.md, answer 14): the Rate of Fire scale is read by
# Halo 1 ALONE -- there a written number fires that many times the scale (a written 1 fired
# 1.5 a second on Legendary) while a held trigger fires the weapon's own rate; in Halo 2,
# Reach and Halo 4 it does nothing to a written number (Halo 3 and ODST ship 1 throughout
# and were not played with another value: taken as their neighbours). The Burst Separation
# scale acts in Halo 1, Reach and Halo 4 and probably in Halo 2. So, in Halo 1 only
# (RATE_SCALE_READ), a number is written through the scale: the cap is 15 / the scale where
# the scale is above 1, and a held trigger is given the number that fires what the step
# asks AFTER the scale. Not measured in Halo 1: the ceiling of 15 pulls itself.
#
# The overheat limit. Enemies overheat in all six games, by the weapon's own numbers (the
# same answer: fire and cool-down times within a few tenths of a tick run of the tags, and
# heat goes by ROUNDS FIRED -- a Focus Rifle pulled 15 times a second fired 30 s without a
# break). A burst of length d from cold heats the weapon by (heat a round x rounds a second
# - heat loss a second) x d; the pause cools it by heat loss x pause. Two bursts in a row
# from cold must stay below the Overheated Threshold; that the weapon overheats after them
# is accepted. A row holds ranges: it is judged by its LONGEST burst and its SHORTEST pause,
# the pause as the difficulty table shortens it (never as it lengthens it), the rate as it
# stands after the step. A held automatic counts at the top of its rate ramp from the first
# round (in Halo 1 the ramp was seen not to start again after a break). The limit only ever
# stops a burst from GROWING: a row that ships longer bursts than that keeps them. No heat,
# a weapon that cools faster than it heats, or one the game marks as never overheating
# (Reach's Plasma Repeater: pulled for 30 s it neither slowed nor stopped): no limit.
#
# A firing row holds 1, 2 or 4 pattern elements. They are NOT one a difficulty (Halo 4, seen:
# Heroic and Legendary both read the first or second of four); what picks one is not known.
# Every element is stepped on its own.


def difficulty_scales(m, game, difficulty):
    """(Rate of Fire scale, Burst Separation scale) of the globals' difficulty table for this
    difficulty, as the map stands -- the rate scale as the GAME reads it: 1.0 wherever the
    game does not (every game but Halo 1, RATE_SCALE_READ). An unknown difficulty gets the
    HIGHEST rate scale and the LOWEST pause scale of the four; a map without the table
    (1.0, 1.0)."""
    L = LAYOUT.get(_game(game))
    name = str(difficulty or '').strip()
    name = _DIFFICULTY_ALIASES.get(name.lower(), name.capitalize())
    try:
        tags = m.find_tags('matg', 'globals' + BS + 'globals') or m.find_tags('matg', '*')
        els = m.follow_all(tags[0][1], [L['difficulty'][0]], [L['difficulty'][1]], 'all')
        el = els[0]
        rate = [_f32(m, el + DIFF_RATE + 4 * i) for i in range(4)]
        pause = [_f32(m, el + DIFF_PAUSE + 4 * i) for i in range(4)]
    except Exception:
        return 1.0, 1.0
    if _game(game) not in RATE_SCALE_READ:
        rate = [1.0] * 4
    if name in DIFFICULTIES:
        i = DIFFICULTIES.index(name)
        return rate[i], pause[i]
    return max(rate), min(pause)


def heat_of(m, game, weapon):
    """The weapon's heat, as the map stands: {'round': heat a round, 'loss': heat lost a
    second, 'threshold': the Overheated Threshold, 'shots': rounds a pull} -- or None where
    the weapon cannot overheat: no threshold, no heat a round, or the game's own mark
    "never overheats" (LAYOUT 'never_overheats': Reach's Plasma Repeater, whose heat is an
    object function and only slows the player's held trigger)."""
    L = LAYOUT.get(_game(game))
    base = weapon_base(m, weapon) if L else None
    if base is None:
        return None
    never = L.get('never_overheats')
    if never and m.u32(base + never[0]) & (1 << never[1]):
        return None
    t_off, loss_off, g_off = L['heat']
    threshold, loss = _f32(m, base + t_off), _f32(m, base + loss_off)
    barrels = m.follow_all(base, [L['barrels'][0]], [L['barrels'][1]], 'all')
    # the barrel the first trigger fires, as own_rate reads it: the heat a round and the
    # rounds a pull have to be those of the barrel whose rate the row is judged by
    b = fired_barrel(m, L, barrels,
                     m.follow_all(base, [L['triggers'][0]], [L['triggers'][1]], 'all'))
    per_round = _f32(m, b + g_off) if b is not None else 0.0
    shots = struct.unpack_from('<h', m.data, b + L['spf'])[0] \
        if b is not None and L['spf'] is not None else 0
    if not threshold > 0 or not per_round > 0:
        return None
    return {'round': per_round, 'loss': max(loss, 0.0), 'threshold': threshold,
            'shots': max(1, shots)}


def burst_limit(heat, rounds, pause):
    """The longest burst, in seconds, of which TWO in a row from cold do not overheat the
    weapon (`heat` from heat_of) at `rounds` a second with `pause` seconds between -- or None:
    no limit (no heat, or the weapon cools faster than it heats)."""
    if not heat:
        return None
    net = heat['round'] * rounds - heat['loss']
    if net <= 0:
        return None
    return min(heat['threshold'] / net,
               (heat['threshold'] + heat['loss'] * max(pause, 0.0)) / (2.0 * net))


def rate_step(number, own, op, rate_scale=1.0):
    """(the number to write or None, the factor left for the burst) of ONE Rate Of Fire value
    under a step. `number`: what the field stores, 0 = the held trigger. `own`: the real rate
    of the row's weapon held (own_rate), None where it has none. `op(reference rate)`: the
    rate the card's operator asks for -- the reference is the number, or what the held trigger
    fires. `rate_scale`: the difficulty table's Rate of Fire scale as the game reads it
    (difficulty_scales: 1.0 outside Halo 1) -- a written number fires number x scale, a held
    trigger the weapon's own rate. None as the number means: leave the field as it is."""
    k = rate_scale if rate_scale and rate_scale > 0 else 1.0
    cap = PULL_CEILING / max(k, 1.0)        # the highest number written
    top = cap * k                           # what that number fires: 15, less under a scale below 1
    if number > 0:
        ref = min(number, cap)
        want = op(ref)
        if abs(want - ref) <= 1e-9 * max(1.0, ref) or not want > 0:
            return None, 1.0                # nothing asked -- or 0, which would be the held trigger
        if want < ref:                      # a cut: the number says it all
            return want, 1.0
        if number >= cap:                   # the trigger is at its fastest already
            return None, want / ref
        new = min(want, cap)
        return new, want / new
    if not own:
        return None, 1.0                    # no weapon rate to go by: charge, melee, no weapon
    want = op(own)                          # what the row is to fire
    if abs(want - own) <= 1e-9 * max(1.0, own) or not want > 0:
        return None, 1.0
    if own < top:                           # a number can match this held trigger, and outdo it
        if want <= top:
            return want / k, 1.0
        return cap, want / top
    if want < top:                          # a cut below what a number fires
        return want / k, 1.0
    return None, want / own                 # the held trigger stays; the burst takes the step


def burst_scale(factor, longest, limit):
    """What a burst of `longest` seconds takes of the factor left for it: all of it, or, on a
    weapon with heat, as much as the limit lets it grow (never less than 1)."""
    if not longest > 0 or abs(factor - 1.0) <= 1e-9:
        return 1.0
    if factor < 1.0 or limit is None:
        return factor
    return min(factor, max(1.0, limit / longest))


def _row_plans(m, game, tag_bases, name_of, op, scales, names=None):
    """The step on every firing row of the given tags (see volume_plan). `scales`: (rate
    scale, pause scale)."""
    L = LAYOUT.get(_game(game))
    k_rate, k_pause = scales
    actv = L['tag'] == 'actv'
    b_lo, b_hi, p_lo, _p_hi = L['burst']
    out = []
    for base in tag_bases:
        for row in firing_rows(m, game, base, name_of):
            w = row['weapon']
            if w and weapon_base(m, w) is None:
                continue                    # its weapon is not in this map: nobody reads the row
            own, kind = own_rate(m, game, w) if w else (None, NONE)
            heat = heat_of(m, game, w) if w else None
            plan = {'tag': (names or {}).get(base), 'base': base, 'row': row['row'],
                    'set': row['set'], 'weapon': w, 'own': own, 'kind': kind, 'elements': [],
                    'split': False, 'changes': False}
            for o in row['rates']:
                at = base if actv else o
                number = _f32(m, o)
                lo, hi = _f32(m, at + b_lo), _f32(m, at + b_hi)
                new, factor = rate_step(number, own, op, k_rate)
                limit = None
                if factor > 1.0:
                    if number > 0 or new is not None:
                        pulls = min(PULL_CEILING, (new if new is not None else number) * k_rate)
                        rounds = pulls * (heat['shots'] if heat else 1)
                    else:                   # held: the weapon's own cadence (bursts a second on a burst weapon)
                        rounds = (own or 0.0) * (heat['shots'] if heat and kind == BURST else 1)
                    limit = burst_limit(heat, rounds, _f32(m, at + p_lo) * min(k_pause, 1.0))
                # a row that names no weapon cannot be judged for heat: its burst is not lengthened
                scale = burst_scale(factor, max(lo, hi), limit) if w or factor < 1.0 else 1.0
                el = {'at': o, 'number': number, 'new': new, 'factor': factor, 'scale': scale,
                      'burst': (lo, hi), 'burst_at': (at + b_lo, at + b_hi), 'limit': limit,
                      'limited': factor > 1.0 and scale < factor - 1e-9}
                el['changes'] = (new is not None and abs(new - number) > 1e-9) or abs(scale - 1.0) > 1e-9
                plan['changes'] = plan['changes'] or el['changes']
                plan['elements'].append(el)
            out.append(plan)
    return out


def volume_plan(m, game, name_of, op, difficulty=None, bases=None):
    """(rows, (rate scale, pause scale)): the step `op` on EVERY firing row of the map whose
    weapon is in it, as the map stands. A row: {'tag', 'base', 'row', 'set', 'weapon', 'own',
    'kind', 'changes', 'split', 'elements': [{'at': offset of the Rate Of Fire field, 'number':
    stored, 'new': the number to write or None, 'factor': left for the burst, 'scale': what
    the burst takes of it, 'burst': (lower, upper) as stored, 'burst_at': their offsets,
    'limit': the overheat limit in seconds or None, 'limited', 'changes'}]}.

    `bases`: the tag bases of the characters the CARD names; its rows are their first set
    of firing rows (Halo 4's second set, for extreme range, is no card's). None: every
    character is the card's.

    'split', on a row of the card: the row has to get its OWN copy of its pattern block
    before it is written (halo_patch._own_firing_patterns). The map builder stores identical
    blocks once, so rows -- of one character or of several -- can hold the SAME pattern
    elements. A field holds one value, so a row of the card is split
      * where the card's own rows ask DIFFERENT results of an element (the Assault Rifle's
        zeros beside the SAW's; one weapon with heat beside one without), and
      * where a row that is NOT the card's holds an element the step changes: a character
        the card does not name (ai\\generic beside the Flood combat forms, Halo 4's Cortana
        beside generic) keeps its bytes as they are. Written in place they were stepped
        with the card, and the next card stepped them again (review R4a FA2).
    Rows of the card's own characters that ask the same of an element go on sharing it: it
    is written once, in place. A row that is not the card's is never marked."""
    L = LAYOUT.get(_game(game))
    if L is None:
        return [], (1.0, 1.0)
    scales = difficulty_scales(m, game, difficulty)
    tags = m.find_tags(L['tag'], '*')
    rows = _row_plans(m, game, [b for _n, b in tags], name_of, op, scales,
                      names={b: n for n, b in reversed(tags)})

    def own(r):
        return r['set'] == 0 and (bases is None or r['base'] in bases)
    asked = {}                              # field offset -> the results the card's rows ask of it
    others = set()                          # field offsets a row outside the card holds
    for r in rows:
        if own(r):
            for el in r['elements']:
                asked.setdefault(el['at'], set()).add(
                    (None if el['new'] is None else round(el['new'], 6), round(el['scale'], 6)))
        else:
            others.update(el['at'] for el in r['elements'])
    for r in rows:
        r['split'] = own(r) and any(
            len(asked[el['at']]) > 1 or (el['changes'] and el['at'] in others)
            for el in r['elements'])
    return rows, scales


def volume_moves(m, game, tag_base, name_of, op):
    """Does the step change anything on this tag's own firing rows, on any difficulty? For
    the validator's dead-by-value reading."""
    L = LAYOUT.get(_game(game))
    if L is None:
        return False
    try:
        tags = m.find_tags('matg', 'globals' + BS + 'globals') or m.find_tags('matg', '*')
        el = m.follow_all(tags[0][1], [L['difficulty'][0]], [L['difficulty'][1]], 'all')[0]
        read = _game(game) in RATE_SCALE_READ
        pairs = {(round(_f32(m, el + DIFF_RATE + 4 * i), 6) if read else 1.0,
                  round(_f32(m, el + DIFF_PAUSE + 4 * i), 6)) for i in range(4)}
    except Exception:
        pairs = {(1.0, 1.0)}
    return any(r['changes'] for scales in sorted(pairs)
               for r in _row_plans(m, game, [tag_base], name_of, op, scales))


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
        want['barrel_index'] = (L['triggers'], L['barrel_index'])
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
    # heat, burst timing and the difficulty table (Volume of Fire)
    t_off, loss_off, g_off = L['heat']
    diff = ((L['difficulty'][0],), (L['difficulty'][1],))
    pat = ((), ()) if h1 else ((L['rows'][0][0], L['patterns'][0]), (L['rows'][0][1], L['patterns'][1]))
    pat_chain = () if h1 else ('Firing Pattern Properties', 'Firing Patterns')
    extra = [('weap', (), ('Overheated Threshold',), ((), (), t_off)),
             ('weap', (), ('Heat Loss Per Second',), ((), (), loss_off)),
             ('weap', ('Triggers',) if h1 else ('Barrels',), ('Heat Generated Per Round',),
              ((L['barrels'][0],), (L['barrels'][1],), g_off))]
    for i, name in ((0, DIFFICULTIES[0]), (3, DIFFICULTIES[3])):
        extra.append(('matg', ('Difficulty',), (name + ' Rate of Fire', name + ' Rate Of Fire'),
                      diff + (DIFF_RATE + 4 * i,)))
        extra.append(('matg', ('Difficulty',), (name + ' Burst Separation',), diff + (DIFF_PAUSE + 4 * i,)))
    for off, name in zip(L['burst'], ('Burst Duration', 'Burst Duration Max',
                                      'Burst Separation', 'Burst Separation Max')):
        extra.append((L['tag'], pat_chain, (name,), pat + (off,)))
    never = L.get('never_overheats')
    if never:
        plug = plugin_of('weap')
        flds = [f for f in (plug.fields if plug else ()) if f['name'] == 'Secondary Flags'
                and not f['block_chain'] and f['offset'] == never[0]]
        if not flds:
            problems.append('%s: the weap plugin has no Secondary Flags at 0x%X' % (g, never[0]))
        else:
            named = {n: b for n, b in (flds[0].get('bits') or {}).items() if 'overheat' in n.lower()}
            if named and named != {'never overheats': never[1]}:
                problems.append('%s: weap Secondary Flags names %r, weapon_rate.LAYOUT says bit %d'
                                % (g, named, never[1]))
    for cls, chain, fields, mine in extra:
        plug = plugin_of(cls)
        if plug is None:
            problems.append('%s: no %s plugin' % (g, cls))
            continue
        hits = [f for f in plug.fields if f['name'] in fields
                and tuple(str(b) for b in f['block_chain']) == chain]
        if not hits:
            problems.append('%s: the %s plugin has no field %r in %s'
                            % (g, cls, fields[0], '/'.join(chain) or 'the tag'))
            continue
        f = hits[0]
        got = (tuple(f['block_offsets']), tuple(f['block_sizes']), f['offset'])
        if got != mine:
            problems.append('%s: %s %s is at %r in the plugin, weapon_rate.LAYOUT says %r'
                            % (g, cls, fields[0], got, mine))
    return problems
