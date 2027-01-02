r"""Incursion cards and faction skulls from Halo 3 on -- the patch-time pass (2026-12-31).

Halo 1's pass is h1_species_swap.py (confirmed in game; unchanged). This is the same system for
the games whose levels carry every species in every zone set since the Incursion kit passes
(sprint_toolkit/INCURSION_ALL_GAMES.md): Halo 3 (h3_incursion_kit, nine rebuilt 2026-12-19),
ODST (odst_dz_enhancer, nine rebuilt 2026-12-17) and Reach (reach_incursion_kit, ten rebuilt
2026-12-31). Halo 2 and Halo 4 follow once their levels are rebuilt (the user, 2026-12-31: "Halo 4
and 2 can wait for a moment").

THE UNIT IS THE SQUAD. From Halo 2 on the team lives on the squad (+0x24), so a squad converts as a
whole -- every fire-team and starting location (Halo 3), every cell and spawn point (ODST, Reach)
-- and takes the faction's team. Squads that share an array element (the tools store identical
cell blocks and arrays once) convert TOGETHER, as one group, so a write never reaches a squad the
draw did not take. Every target character is already in each level's character palette (the kit
passes), so patch time only re-indexes: no palette growth.

THE SHARE (Halo 1's rule): each pick turns 10 % of the level's enemies into the card's species,
counted on Legendary (fire-team / cell counts whose difficulty mask includes Legendary, spawn
points 1 each). Groups are drawn in an order seeded by scenario name + card name, so co-op
machines agree, and taken while that brings the total closer to the share.

LEFT ALONE: a group with any squad that is not a plain enemy of a convertible species (allies,
bosses, story characters, chieftains, pilots, Firefight's `sq_sur_*`), a squad that spawns in a
vehicle or that the scripts load into one (halo_patch._ts_units' protection), and squads already
of the card's species.

RANK. Each unit is ranked 1-4 by its own character -- by where its own species' ladder lists it,
else by its rank words -- and becomes that rank of the card's species (the ladders the user signed
off on 2026-12-31). A rank whose characters the level lacks falls back to the nearest rank that
has one, lower first.

WEAPONS (user, 2026-12-15). The unit KEEPS its weapon and the new species is TAUGHT it, the Armed
way (h3_enemy_weapons.teach). A unit with no weapon, a melee weapon its new species does not carry
natively, or a weapon the teaching could not give, draws one: first from the new species' own
loadout on this map, then from its default list. Species with no hand weapon (Hunter, Flood
infection / carrier / pure forms, Engineers) get none. SENTINELS KEEP the replaced unit's weapon
(user, 2026-12-31: "Sentinel should use the weapons inherited, that was the correct behavior"; ODST's
did, Halo 3's fired their beams because the pass took the weapon away); one with nothing it can keep
gets -1, its own beam.

HEADCOUNT (the user, 2026-10-18 / 2026-10-25 / 2026-12-31). When a fire-team's or cell's own
character changes, its count scales by headcount(old) / headcount(new): Flood infection 0.2,
carrier 0.5, combat 2/3, pure forms 1.5; arriving Hunters 1.5, arriving Drones 0.75. An explicit
count entry (infection x5 / x10, carriers x1 / x2) carries its own multiplier instead.

FLYERS. A pass that brings in Sentinels (Halo 3, ODST) sets Movement Flags bit 15 "Only Use Aerial
Firing Positions" on the Sentinel characters and raises ai\generic's sentinel_gun range (Halo 3
test B, ODST tests v4 / v6): the kit passes put an airborne copy beside every ground firing
position. Drones fly on the copies without it.

FACTION SKULLS (apply_factions): every enemy AND allied squad becomes the skull's faction, a
species taking the same POSITION in the faction's ladder (Covenant Grunt 1, Jackal / Skirmisher /
Drone / Engineer 2, Elite / Brute 3, Hunter 4; Flood infection 1, carrier 2, combat 3, pure 4)
and keeping its rank there. Several skulls split the squads (each group to the faction with the
fewest actors so far, seeded) and fight each other; allies stay on the player's side.

ORDER in halo_patch.apply_run (as Halo 1): faction skulls -> Thunderstorm / Downpour -> Incursion
cards -> Betrayal / Schism -> Assassins -> Armed cards.
"""
import hashlib
import os
import random
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLKIT = os.path.join(HERE, 'sprint_toolkit')
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)

BS = chr(92)
GAMES = ('Halo 3', 'Halo 3: ODST', 'Halo Reach')
PLUGINS = r'E:\Assembly-1-2023-11-29-1702446457\Plugins'
CHAR_PLUGIN = {'Halo 3': 'Halo3MCC', 'Halo 3: ODST': 'ODSTMCC', 'Halo Reach': 'Reach'}
AERIAL_ONLY_BIT = 15


def C(folder, leaf=None):
    return BS.join(('objects', 'characters', folder, 'ai', leaf or folder))


def W(*leaves):
    """Default weapons, by tag basename (matched against the level's weapon palette)."""
    return tuple(leaves)


# ---------------------------------------------------------------------------------- the ladders
# card key -> {rank: [entry]}; entry = character path | ('count', character path, multiplier).
# The ladders the user signed off on 2026-12-31 (INCURSION_ALL_GAMES.md §4 + the census fixes).
_INF, _CAR = C('flood_infection'), C('floodcarrier', 'flood_carrier')
_INFECTION = {1: [('count', _INF, 5)], 2: [('count', _INF, 10)],
              3: [('count', _CAR, 1)], 4: [('count', _CAR, 2)]}
_H3_LADDERS = {
    'grunt': {1: [C('grunt')], 2: [C('grunt', 'grunt_major')], 3: [C('grunt', 'grunt_heavy')],
              4: [C('grunt', 'grunt_ultra')]},
    'jackal': {1: [C('jackal')], 2: [C('jackal', 'jackal_major')], 3: [C('jackal', 'jackal_sniper')],
               4: [C('jackal', 'jackal_sniper')]},
    'brute': {1: [C('brute')], 2: [C('brute', 'brute_major'), C('brute', 'brute_jumppack')],
              3: [C('brute', 'brute_captain'), C('brute', 'brute_stalker')],
              4: [C('brute', 'brute_chieftain_weapon'), C('brute', 'brute_captain_ultra')]},
    'drone': {1: [C('bugger')], 2: [C('bugger')], 3: [C('bugger', 'bugger_major')],
              4: [C('bugger', 'bugger_major')]},
    'hunter': {r: [C('hunter')] for r in (1, 2, 3, 4)},
    'elite': {1: [C('elite')], 2: [C('elite', 'elite_major')], 3: [C('elite', 'elite_specops')],
              4: [C('elite', 'elite_specops_commander')]},
    'flood infection': _INFECTION,
    'flood combat': {1: [C('floodcombat_human', 'flood_combat_human')],
                     2: [C('floodcombat_elite'), C('floodcombat_brute')],
                     3: [C('floodcombat_human', 'flood_combat_human')],
                     4: [C('floodcombat_elite', 'floodcombat_elite_shielded'), C('floodcombat_brute')]},
    'flood pure': {1: [C('flood_stalker', 'flood_pureform_stalker')],
                   2: [C('flood_ranged', 'flood_pureform_ranged')],
                   3: [C('flood_tank', 'flood_pureform_tank')], 4: [C('flood_tank', 'flood_pureform_tank')]},
    'sentinel': {1: [C('sentinel_aggressor')], 2: [C('sentinel_aggressor', 'sentinel_aggressor_major')],
                 3: [C('sentinel_aggressor', 'sentinel_aggressor_captain')],
                 4: [C('sentinel_aggressor', 'sentinel_aggressor_captain')]},
    'human': {1: [C('marine'), C('marine', 'marine_female')], 2: [C('marine', 'marine_sgt')],
              3: [C('marine', 'marine_odst')], 4: [C('marine', 'marine_odst_sgt')]},
}
_ODST_LADDERS = dict(_H3_LADDERS)
_ODST_LADDERS.update({
    'grunt': {1: [C('grunt')], 2: [C('grunt', 'grunt_major')],
              3: [C('grunt', 'grunt_heavy'), C('grunt', 'grunt_specops')], 4: [C('grunt', 'grunt_ultra')]},
    'drone': {1: [C('bugger')], 2: [C('bugger', 'bugger_major')], 3: [C('bugger', 'bugger_captain')],
              4: [C('bugger', 'bugger_ultra')]},
    'hunter': {1: [C('hunter')], 2: [C('hunter')], 3: [C('hunter', 'hunter_shielded')],
               4: [C('hunter', 'hunter_shielded')]},
    'flood combat': {1: [C('floodcombat_human', 'flood_combat_human'), C('floodcombat_human', 'flood_combat_odst')],
                     2: [C('floodcombat_elite'), C('floodcombat_brute')],
                     3: [C('floodcombat_human', 'flood_combat_human'), C('floodcombat_human', 'flood_combat_odst')],
                     4: [C('floodcombat_elite', 'floodcombat_elite_shielded'),
                         C('floodcombat_brute', 'floodcombat_brute_heavy')]},
    'human': {1: [C('marine'), C('marine', 'marine_female')], 2: [C('marine', 'marine_sgt')],
              3: [C('marine', 'marine_odst')], 4: [C('marine', 'marine_odst')]},
})
_REACH_LADDERS = {
    'grunt': {1: [C('grunt')], 2: [C('grunt', 'grunt_major')],
              3: [C('grunt', 'grunt_heavy'), C('grunt', 'grunt_specops')], 4: [C('grunt', 'grunt_ultra')]},
    'jackal': {1: [C('jackal')], 2: [C('jackal', 'jackal_major')], 3: [C('jackal', 'jackal_sniper')],
               4: [C('jackal', 'jackal_sniper')]},
    'skirmisher': {1: [C('jackal', 'skirmisher')], 2: [C('jackal', 'skirmisher_major')],
                   3: [C('jackal', 'skirmisher_commando')], 4: [C('jackal', 'skirmisher_champion')]},
    'elite': {1: [C('elite')], 2: [C('elite', 'elite_officer'), C('elite', 'elite_jetpack')],
              3: [C('elite', 'elite_specops'), C('elite', 'elite_ultra')], 4: [C('elite', 'elite_general')]},
    'brute': {1: [C('brute')], 2: [C('brute', 'brute_captain')], 3: [C('brute', 'brute_captain')],
              4: [C('brute', 'brute_chieftain_weapon')]},
    'drone': {1: [C('bugger')], 2: [C('bugger', 'bugger_major')], 3: [C('bugger', 'bugger_captain')],
              4: [C('bugger', 'bugger_ultra')]},
    'hunter': {r: [C('hunter')] for r in (1, 2, 3, 4)},
    'engineer': {r: [C('engineer')] for r in (1, 2, 3, 4)},
    'human': {1: [C('marine', 'trooper')], 2: [C('marine', 'trooper_sgt')], 3: [C('marine', 'trooper_odst')],
              4: [C('marine', 'trooper_odst_jetpack')]},
}
LADDERS = {'Halo 3': _H3_LADDERS, 'Halo 3: ODST': _ODST_LADDERS, 'Halo Reach': _REACH_LADDERS}

#: card key -> the species families it counts as (a squad already of them is not converted)
CARD_FAMILIES = {'flood infection': ('infection', 'carrier')}
#: cards drawn in this order when several are active (fixed, so co-op machines agree)
ORDER = ('hunter', 'elite', 'brute', 'skirmisher', 'jackal', 'drone', 'engineer', 'grunt', 'sentinel',
         'flood pure', 'flood combat', 'flood infection', 'human')
#: a species whose ladder names one character on every rank takes this rank as a SOURCE
FLAT_RANK = {'hunter': 3, 'engineer': 2, 'drone': 2}
#: species that fly: a flyer's squad only becomes another flyer
FLYERS = ('drone', 'sentinel', 'engineer')
#: species without a hand weapon: their units get none
UNARMED = ('hunter', 'infection', 'carrier', 'flood pure', 'engineer')
#: the melee weapons only their own species carries (Armed's NOT_TAUGHT rule)
MELEE = {'energy_sword': ('elite',), 'energy_blade': ('elite',), 'gravity_hammer': ('brute',)}
#: a unit's weapon when it has none it can keep: the new species' loadout on the map first, then these
DEFAULT_WEAPONS = {
    'grunt': W('plasma_pistol', 'needler'),
    'jackal': W('plasma_pistol', 'covenant_carbine', 'needle_rifle'),
    'skirmisher': W('needle_rifle', 'plasma_pistol', 'needler'),
    'elite': W('plasma_rifle', 'needler', 'covenant_carbine', 'plasma_repeater'),
    'brute': W('spike_rifle', 'spiker', 'mauler', 'plasma_rifle', 'plasma_repeater'),
    'drone': W('plasma_pistol', 'needler'),
    'flood combat': W('assault_rifle', 'plasma_pistol', 'magnum', 'shotgun'),
    'human': W('assault_rifle', 'magnum', 'battle_rifle', 'dmr'),
}
#: games whose converted HUMANS draw human weapons instead of keeping the replaced unit's (ODST,
#: user 2027-01-01: with Insurrection alone Tayari Plaza crashed right after the first Marine's
#: dialogue -- hostile Marines holding Covenant weapons; Halo 3's and Reach's hostile humans with kept
#: weapons played fine). Under test.
HUMAN_DRAW_GAMES = ()      # ODST tried 2027-01-01: the crash came with human weapons too -- not the cause
#: ...and draw from these only (the level's own Marines carry Covenant weapons too)
HUMAN_WEAPONS = ('assault_rifle', 'smg_silenced', 'smg', 'automag', 'magnum', 'battle_rifle', 'shotgun')
#: headcount of one actor, against an ordinary enemy (module text)
HEADCOUNT = {'infection': 0.2, 'carrier': 0.5, 'flood combat': 2.0 / 3.0, 'flood pure': 1.5}
ARRIVING_HEADCOUNT = {'hunter': 1.5, 'drone': 0.75}
#: characters never converted (source) -- story / cinematic / scripted characters and bosses
NEVER_WORDS = ('chieftain', 'pilot', 'phantom', 'freeform', 'pupa', '_story', '_bob', 'bob_', '_cin',
               'wounded', 'sitting', 'no_trade', 'johnson', 'dervish', 'spartan', 'monitor', 'truth',
               'tracker', 'survival', 'murmillone', 'no_bomb', 'scarab')

# ---------------------------------------------------------------------------------- factions
FACTION_SKULLS = {'faction_covenant': 'covenant', 'faction_flood': 'flood',
                  'faction_sentinel': 'sentinel', 'faction_human': 'human'}
FACTION_NAMES = {'covenant': 'The Great Journey', 'flood': 'The Flood',
                 'sentinel': 'Guardians of the Galaxy', 'human': 'Insurrection'}
FAMILY_FACTION = {'grunt': 'covenant', 'jackal': 'covenant', 'skirmisher': 'covenant', 'elite': 'covenant',
                  'brute': 'covenant', 'hunter': 'covenant', 'drone': 'covenant', 'engineer': 'covenant',
                  'infection': 'flood', 'carrier': 'flood', 'flood combat': 'flood', 'flood pure': 'flood',
                  'sentinel': 'sentinel', 'human': 'human'}
POSITION = {'grunt': 1, 'jackal': 2, 'skirmisher': 2, 'drone': 2, 'engineer': 2, 'elite': 3, 'brute': 3,
            'hunter': 4, 'infection': 1, 'carrier': 2, 'flood combat': 3, 'flood pure': 4}
_FLOOD_POS = {1: {r: [('count', _INF, 5 if r == 1 else 10)] for r in (1, 2, 3, 4)},
              2: {r: [('count', _CAR, 1)] for r in (1, 2, 3, 4)}, 3: 'flood combat', 4: 'flood pure'}
FACTION_LADDER = {
    'Halo 3': {'covenant': {1: 'grunt', 2: 'jackal', 3: 'brute', 4: 'hunter'}, 'flood': _FLOOD_POS,
               'sentinel': {p: 'sentinel' for p in (1, 2, 3, 4)}, 'human': {p: 'human' for p in (1, 2, 3, 4)}},
    'Halo Reach': {'covenant': {1: 'grunt', 2: 'jackal', 3: 'elite', 4: 'hunter'},
                   'human': {p: 'human' for p in (1, 2, 3, 4)}},
}
FACTION_LADDER['Halo 3: ODST'] = FACTION_LADDER['Halo 3']
#: per game: the team a hostile squad of each faction fights on, the allies' team, Insurrection's
#: rebels, and the spare teams a skull takes where its own is the player's ally on the level.
#: Halo 3 / ODST: the hostile Covenant are team 7 (Prophet; Elites sit on 3, allied on most Halo 3
#: levels and on Data Hive); Reach: teams 5 / 6 / 7 fight the Covenant, 4 is allied with it (tests
#: C / D, 2026-12-29), 6 fights the player too.
TEAMS = {
    'Halo 3': {'covenant': 7, 'flood': 4, 'sentinel': 5, 'human': 2, 'rebel': 6, 'spare': (6, 4, 5, 7)},
    'Halo 3: ODST': {'covenant': 7, 'flood': 4, 'sentinel': 5, 'human': 2, 'rebel': 6, 'spare': (6, 4, 5, 7)},
    'Halo Reach': {'covenant': 3, 'human': 2, 'rebel': 6, 'spare': (6, 5, 7)},
}
#: the enemy types (halo.json mission lists) each faction fields -- for the enhancer's offers
FACTION_TYPES = {
    'Halo 3': {'faction_covenant': ('Grunt', 'Jackal', 'Brute', 'Bugger', 'Hunter', 'Elite'),
               'faction_flood': ('Flood Infection Form', 'Flood Carrier Form', 'Flood Combat Form',
                                 'Flood Pure Form'),
               'faction_sentinel': ('Sentinel',), 'faction_human': ('Human',)},
    'Halo Reach': {'faction_covenant': ('Grunt', 'Jackal', 'Skirmisher', 'Elite', 'Brute', 'Bugger',
                                        'Hunter', 'Engineer'),
                   'faction_human': ('Human',)},
}
FACTION_TYPES['Halo 3: ODST'] = dict(FACTION_TYPES['Halo 3'])
FACTION_TYPES['Halo 3: ODST']['faction_covenant'] += ('Engineer',)


# ---------------------------------------------------------------------------------- reading
def family(name):
    """The species family of a character tag path, or None (not a convertible species)."""
    n = (name or '').lower()
    parts = n.split(BS)
    if len(parts) < 3:
        return None
    folder, leaf = parts[2], parts[-1]
    if 'skirmisher' in leaf:
        return 'skirmisher'
    if folder.startswith('flood_infection'):
        return 'infection'
    if 'carrier' in folder:
        return 'carrier'
    if folder.startswith('floodcombat'):
        return 'flood combat'
    if folder in ('flood_stalker', 'flood_ranged', 'flood_tank', 'flood_pureform', 'flood_pureforms'):
        return 'flood pure'
    if folder.startswith('sentinel'):
        return 'sentinel'
    if folder == 'bugger':
        return 'drone'
    if folder in ('grunt', 'jackal', 'elite', 'brute', 'hunter', 'engineer'):
        return folder
    if folder == 'marine':
        return 'human'
    return None


def never(name):
    n = (name or '').lower()
    return any(w in n for w in NEVER_WORDS)


def rank_of(game, name):
    """Rank 1-4 of a character: where its own species' ladder lists it, else by its words."""
    fam = family(name)
    n = (name or '').lower()
    leaf = n.rsplit(BS, 1)[-1]
    if fam in FLAT_RANK and fam not in ('drone',):
        return 4 if ('shielded' in leaf or 'major' in leaf) and fam == 'hunter' else FLAT_RANK[fam]
    if fam == 'infection':
        return 1
    if fam == 'carrier':
        return 2
    if fam == 'flood combat':
        return 4 if ('elite' in leaf or 'brute' in leaf) else 3
    if fam == 'flood pure':
        return 4 if 'tank' in leaf else 3
    lad = LADDERS.get(game, {}).get(fam)
    if lad:
        hits = [r for r in (1, 2, 3, 4) if any(isinstance(e, str) and e.lower() == n for e in lad[r])]
        if hits and len(hits) < 4:
            return hits[0]
    if any(w in leaf for w in ('ultra', 'general', 'zealot', 'commander', 'champion', 'jetpack')):
        return 4 if 'jetpack' not in leaf or fam == 'human' else 2
    if any(w in leaf for w in ('captain', 'heavy', 'spec', 'sniper', 'stalker', 'stealth', 'officer',
                               'ranger', 'commando', 'bodyguard', 'odst')):
        return 3
    if any(w in leaf for w in ('major', 'sgt', 'jumppack')):
        return 2
    return 1


def headcount(fam, arriving=False):
    if arriving and fam in ARRIVING_HEADCOUNT:
        return ARRIVING_HEADCOUNT[fam]
    return HEADCOUNT.get(fam, 1.0)


def _i16(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def _cstr(m, o):
    return bytes(m.data[o:o + 0x20]).split(b'\0')[0].decode('latin-1').strip().lower()


class Level:
    """One map as the pass sees it, read before any write."""

    def __init__(self, m, hp, game):
        import enemy_count as ec
        self.m, self.hp, self.game = m, hp, game
        self.lay, self.ts = hp._BETRAYAL[game], hp._TS_LAYOUT[game]
        self.base = hp._scnr_base(m)
        self.names, _ok, self.side, self.char_team = hp._ts_palette(m, game, self.base, self.lay)
        self.lower = [(n or '').lower() for n in self.names]
        self.index = {}
        for i, n in enumerate(self.lower):
            if n:
                self.index.setdefault(n, i)
        poff, pel = self.lay['palette']
        ids = [m.u32(el + self.lay['pal_id_at']) for el in m.follow_all(self.base, [poff], [pel], 'all')]
        self.friends, _t = hp._player_friends(m, game, self.names, ids)
        self.units = hp._ts_units(m, game, self.base, self.lay, self.ts)
        self.placed = ec.squad_placement(m, game) or {}
        soff, sel = self.lay['squads']
        self.squads = m.follow_all(self.base, [soff], [sel], 'all')
        self.sq_name = {sq: _cstr(m, sq) for sq in self.squads}
        self.by_squad = {}
        ft = None
        for u in self.units:
            self.by_squad.setdefault(u['squad'], []).append(u)
            if u['kind'] == 'fireteam':
                ft = u
            elif u['kind'] == 'loc':
                u['ft'] = ft                    # _ts_units lists a fire-team, then its locations
        self.scen = next((t.get('name') for t in m.tags if t.get('class') == 'scnr'), '') or ''
        # each squad's name and its squad groups' names (scripts name either)
        L = ec.CELL_LAYOUT.get(game)
        grp = [(_cstr(m, x), _i16(m, x + 0x20))
               for x in m.follow_all(self.base, [L['groups'] if L else ec.H3_GROUPS], [ec.H3_GROUP_SZ], 'all')]
        self.sq_names = {}
        for sq in self.squads:
            names, gi, hops = {self.sq_name[sq]}, _i16(m, sq + ec.H3_SQ_GROUP), 0
            while 0 <= gi < len(grp) and hops < 12:
                names.add(grp[gi][0])
                gi, hops = grp[gi][1], hops + 1
            self.sq_names[sq] = names
        try:
            self.seated, self.unit_scripted = seated_names(m, hp, game)
        except Exception:
            self.seated, self.unit_scripted = set(), set()
        try:
            self.counted = counted_names(m, hp, game)
        except Exception:
            self.counted = set()
        self._res, self._res_memo = None, {}
        if 'cells' in self.ts:
            # ODST / Reach: the tools store identical cell blocks and arrays ONCE (sc120: one
            # group of 74 squads), so every squad is its own group and a picked one gets private
            # copies first (privatize)
            self.groups = [[sq] for sq in self.squads]
        else:
            self._groups()

    def resident(self, path):
        """Is character `path` loaded in EVERY zone set of the level? A squad of a character some
        zone set lacks spawns an AI without a body there, and the game crashes (ODST, user
        2026-12-31: Tayari Plaza's palette names marine_odst, no zone set loads it). Unreadable
        zone sets: True (as before)."""
        key = path.lower()
        if key not in self._res_memo:
            ok = True
            try:
                if self._res is None:
                    import species_census as sc
                    self._res = sc.Residency(self.m, self.game)
                got = self._res.sets_of('char', key)
                if got is not None:
                    ok = len(got) == len(self._res.sets_live)
            except Exception:
                ok = True
            self._res_memo[key] = ok
        return self._res_memo[key]

    def refresh(self):
        """Read the units again (after privatize moved arrays)."""
        self.units = self.hp._ts_units(self.m, self.game, self.base, self.lay, self.ts)
        self.by_squad = {}
        for u in self.units:
            self.by_squad.setdefault(u['squad'], []).append(u)

    def privatize(self, sq):
        """ODST / Reach: give squad `sq` its own copies of every cell block, spawn-point block and
        cell array (Character Type, the two weapon lists) another squad or cell shares, so the
        writes reach this squad only. False -- the squad must not be converted -- when the map has
        no room left for a copy (halo_patch._h3_reserve)."""
        import enemy_count as ec
        m, hp = self.m, self.hp
        L = ec.CELL_LAYOUT[self.game]
        d_off, t_off = L['cells']
        (so, se), _spec = self.ts['spawns']
        _cells, (co, ce, _cx), weaps, _veh = self.ts['cells']
        lists = ((d_off, L['cell_sz']), (t_off, L['cell_sz']), (so, se))

        def users_of_lists():
            u = {}
            for s in self.squads:
                for off, _es in lists:
                    if m.i32(s + off) > 0 and m.u32(s + off + 4):
                        u.setdefault(m.u32(s + off + 4), set()).add(s)
            return u

        def copy_block(field, n, es):
            got = hp._h3_reserve(m, [n * es])
            if got is None:
                return None
            src = hp._block_base(m, field)
            m.data[got[0]:got[0] + n * es] = m.data[src:src + n * es]
            return m.off2data(got[0])

        users = users_of_lists()
        done = {}
        for off, es in lists:
            n, p = m.i32(sq + off), m.u32(sq + off + 4)
            if n <= 0 or not p or len(users.get(p, ())) <= 1:
                continue
            if p not in done:
                new = copy_block(sq + off, n, es)
                if new is None:
                    return False
                done[p] = new
            struct.pack_into('<I', m.data, sq + off + 4, done[p])
        # the arrays of this squad's cells, wherever another cell (any squad) points at them too
        refs = {}
        for s in self.squads:
            for off in (d_off, t_off):
                for cell in set(m.follow_all(s, [off], [L['cell_sz']], 'all')):
                    for fo, _fe in [(co, ce)] + [(wo, we) for wo, we, _wx in weaps]:
                        p = m.u32(cell + fo + 4)
                        if p and m.i32(cell + fo) > 0:
                            refs.setdefault(p, set()).add(cell)
        mine = set()
        for off in (d_off, t_off):
            mine |= set(m.follow_all(sq, [off], [L['cell_sz']], 'all'))
        for cell in sorted(mine):
            for fo, fe in [(co, ce)] + [(wo, we) for wo, we, _wx in weaps]:
                n, p = m.i32(cell + fo), m.u32(cell + fo + 4)
                if n <= 0 or not p or len(refs.get(p, ())) <= 1:
                    continue
                new = copy_block(cell + fo, n, fe)
                if new is None:
                    return False
                struct.pack_into('<I', m.data, cell + fo + 4, new)
                refs[p].discard(cell)
        return True

    # -- groups: squads that share any array element convert together
    def _groups(self):
        parent = {sq: sq for sq in self.squads}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        owner = {}
        for u in self.units:
            keys = [u['char_at']]
            if u['kind'] == 'cell':
                keys.append(('cell', u['cell']))
            for k in keys:
                if k is None:
                    continue
                if k in owner:
                    a, b = find(owner[k]), find(u['squad'])
                    if a != b:
                        parent[a] = b
                else:
                    owner[k] = u['squad']
        groups = {}
        for sq in self.squads:
            groups.setdefault(find(sq), []).append(sq)
        self.groups = list(groups.values())

    # -- the Legendary count of a squad
    def weight(self, sq):
        import enemy_count as ec
        m = self.m
        if not self.placed.get(sq, False):
            return 0
        n = 0
        if self.game == 'Halo 3':
            for ft in m.follow_all(sq, [0x30], [0x60], 'all'):
                on = struct.unpack_from('<H', m.data, ft + ec.H3_FT_PLACE_ON)[0]
                if on == 0 or on & 8:
                    n += max(0, _i16(m, ft + ec.H3_FT_COUNT))
            return n
        L = ec.CELL_LAYOUT[self.game]
        d_off, t_off = L['cells']
        use = t_off if m.u32(sq + t_off) else d_off
        for cell in m.follow_all(sq, [use], [L['cell_sz']], 'all'):
            on = struct.unpack_from('<H', m.data, cell + L['diff'])[0]
            if on == 0 or on & 8:
                n += max(0, _i16(m, cell + L['count']))
        (so, se), _spec = self.ts['spawns']
        n += len(m.follow_all(sq, [so], [se], 'all'))
        return n

    def chars_of(self, sq):
        return [u['char'] for u in self.by_squad.get(sq, ()) if u['char'] is not None]

    def squad_team(self, sq):
        return _i16(self.m, sq + self.lay['team'])

    def side_of(self, sq):
        """'enemy', 'ally' or None (no characters / both sides)."""
        chars = [c for c in self.chars_of(sq) if 0 <= c < len(self.names) and self.names[c]]
        if not chars:
            return None
        t = self.squad_team(sq)
        if t:
            return 'ally' if t in self.friends else 'enemy'
        sides = {bool(self.side[c]) for c in chars}
        if len(sides) != 1:
            return None
        return 'ally' if sides.pop() else 'enemy'

    def convertible(self, sq):
        """Every unit of the squad a character of a convertible species, none protected / never."""
        us = self.by_squad.get(sq, ())
        if not us or self.sq_name.get(sq, '').startswith('sq_sur'):
            return False
        if self.sq_names.get(sq, set()) & self.seated:
            return False                         # the scripts seat or animate it (seated_names)
        for u in us:
            if u['char_at'] is None:
                continue                         # inherits its parent's character
            # its OWN protection (a vehicle, a script seat), not one it shares an array with:
            # privatize gives it its own arrays before anything is written
            if (u.get('own') if u['kind'] == 'cell' else u['protected']):
                return False
            c = u['char']
            if c is None or not (0 <= c < len(self.names)) or not self.names[c]:
                return False
            n = self.names[c]
            if family(n) is None or never(n):
                return False
        return True


# ---------------------------------------------------------------------------------- converting
class Writer:
    """Plans unit conversions, then writes them -- characters, weapons, counts, teams, teaching."""

    def __init__(self, lv):
        self.lv = lv
        self.m = lv.m
        self.plan = []            # (unit, target palette index, count multiplier or None)
        self.teams = {}           # squad -> team
        self.notes = []
        self.missing = set()
        self.flyers = False
        self.moved = {}
        self.given = set()
        self.template = None

    def target(self, entries, rank, ladder, rng):
        """(palette index, multiplier) for `rank` of `ladder` (a {rank: [entry]}), nearest rank
        that resolves, lower first; or None."""
        order = [rank] + [r for d in (1, 2, 3) for r in (rank - d, rank + d) if 1 <= r <= 4]
        for r in order:
            pool = list(ladder.get(r) or ())
            while pool:
                e = pool.pop(rng.randrange(len(pool)))
                path, mult = (e[1], e[2]) if isinstance(e, tuple) else (e, None)
                idx = self.lv.index.get(path.lower())
                if idx is not None and self.lv.resident(path):
                    return idx, mult
                self.missing.add(path)
        return None

    def convert_squad(self, sq, choose, rng):
        """Plan every unit of `sq`; `choose(name)` -> a {rank: [entry]} ladder, or None to keep
        that unit. Returns the number of units planned."""
        n = 0
        for u in self.lv.by_squad.get(sq, ()):
            if u['char_at'] is None:
                continue                         # inherits its fire-team's character
            src = self.lv.names[u['char']]
            lad = choose(src)
            if lad is None:
                continue
            names = self.lv.sq_names.get(sq, set())
            if self.lv.game in NO_SWARM_GAMES or names & self.lv.unit_scripted:
                # used by the scripts beyond placing / counting / directing: no swarm at all (a
                # carrier bursts into infection forms that join its squad) -- combat forms
                lad = no_swarm(lad, self.lv.game)
            elif names & self.lv.counted:
                # COUNTED by a wait: no infection forms placed as a squad -- carriers instead
                lad = no_infection(lad)
            got = self.target(None, rank_of(self.lv.game, src), lad, rng)
            if got is not None and family(src) in FLYERS and family(self.lv.names[got[0]]) not in FLYERS:
                # a flyer's starting locations are in the air: a ground species placed there never
                # comes down and the level waits on it (Crow's Nest, user 2027-01-01: the Drones
                # before a closed door, turned into carriers) -- the unit stays what it is
                continue
            if got is None:
                self.notes.append('%s: no character of the ladder in the palette -- kept' % self.lv.sq_name[sq])
                continue
            if got[0] == u['char']:
                continue
            self.plan.append((u, got[0], got[1]))
            n += 1
        # an infection form is a SWARM character (char Creature, no Unit): never in one squad with
        # units -- ODST crashed where the Flood skull made a Brute Captain squad combat forms AND
        # infection forms (an AI reading the weapons of an actor with no unit, halo3odst.dll+39acd5)
        mine = [x for x in self.plan[len(self.plan) - n:]] if n else []
        fams = {family(self.lv.names[t]) for _u, t, _k in mine}
        if fams & SWARM and fams - SWARM:
            # never swarm next to units: its infection forms / carriers become combat forms (ODST,
            # 2027-01-02: carriers in such squads burst into infection forms and crashed it again)
            combat = no_swarm({3: [('count', _INF, 1)]}, self.lv.game)
            fix = []
            for u, t, k in mine:
                if family(self.lv.names[t]) in SWARM:
                    got = self.target(None, 3, combat, rng)
                    if got is not None:
                        t, k = got[0], None
                fix.append((u, t, k))
            self.plan[len(self.plan) - n:] = fix
        if n and 'spawns' in self.lv.ts:
            # ODST / Reach spawn points that take their character from the cell (-1): no character
            # to write, but their OWN weapon field follows the squad's new species (Reach, Tip of
            # the Spear, user 2027-01-01: sq_spire_engineer's spawn point kept the Engineer's -1 --
            # its Trooper came unarmed)
            t0 = self.plan[-1][1]
            for u in self.lv.by_squad.get(sq, ()):
                if u['kind'] == 'spawn' and u['char_at'] is None:
                    self.plan.append((u, t0, None))
        return n

    # -- weapons
    def _wpal(self):
        if not hasattr(self, '_wnames'):
            import h3_enemy_weapons as ew
            ew.bind(self.lv.game, self.m, self.lv.hp)
            self.ew = ew
            self._wnames = [(self.lv.hp._tag_name_by_id(self.m, self.m.u32(e + ew.WPAL_ID)) or '').lower()
                            for e in self.m.follow_all(self.lv.base, [ew.WPAL], [ew.WPAL_ES], 'all')]
        return self._wnames

    def _leaf(self, w):
        names = self._wpal()
        return names[w].rsplit(BS, 1)[-1] if 0 <= w < len(names) else ''

    def _fallback(self, fam, key):
        """A weapon palette index for a unit of family `fam` that keeps none: the family's own
        loadout on this map (seeded by `key`), then its default list; None for an unarmed family."""
        if fam in UNARMED:
            return None
        names = self._wpal()
        tally = self.loadout.get(fam) or {}
        if fam == 'human' and self.lv.game in HUMAN_DRAW_GAMES:
            tally = {w: n for w, n in tally.items() if self._leaf(w) in HUMAN_WEAPONS}
        if tally:
            items = sorted(tally.items())
            h = int(hashlib.sha256(('%s|%s|%s' % (self.lv.scen, key, fam)).encode()).hexdigest()[:8], 16)
            pick = h % sum(w for _x, w in items)
            for weap, w in items:
                if pick < w:
                    return weap
                pick -= w
        for leaf in (HUMAN_WEAPONS if fam == 'human' and self.lv.game in HUMAN_DRAW_GAMES
                     else DEFAULT_WEAPONS.get(fam, ())):
            for i, n in enumerate(names):
                if n.rsplit(BS, 1)[-1] == leaf:
                    return i
        return None

    def _read_loadouts(self):
        """family -> {weapon index: units} from the map's own placements, before any write."""
        self.loadout = {}
        for u in self.lv.units:
            c = u['char']
            if c is None or not (0 <= c < len(self.lv.names)):
                continue
            fam = family(self.lv.names[c])
            if not fam:
                continue
            ats = u['weap_at'] if u['kind'] == 'cell' else u['weap_at'][:1]
            for a in ats:
                w = _i16(self.m, a)
                if w >= 0 and not self._melee_refused(fam, w):
                    t = self.loadout.setdefault(fam, {})
                    t[w] = t.get(w, 0) + 1

    def _give_cell_weapon(self, cell, w):
        """A cell whose weapon list is EMPTY (Hunters', Engineers' cells) turned into an armed species:
        a one-element list holding weapon `w`, copied from an element of the map's own (Reach test
        on Tip of the Spear, user 2026-12-31: an Engineer squad that became Troopers came unarmed)."""
        m, lv, hp = self.m, self.lv, self.lv.hp
        if cell in self.given:
            return []
        self.given.add(cell)
        _cells, _chars, ((wo, we, wx), _w2), _veh = lv.ts['cells']
        if self.template is None:
            for u in lv.units:
                if u['kind'] == 'cell' and u['weap_at']:
                    self.template = u['weap_at'][0] - wx
                    break
        if self.template is None:
            return [{'effect': 'Incursion weapons', 'tag': 'scnr', 'field': 'cell weapons', 'ok': False,
                     'reason': 'no weapon list in the map to copy -- the cell stays unarmed'}]
        got = hp._h3_reserve(m, [we])
        if got is None:
            return [{'effect': 'Incursion weapons', 'tag': 'scnr', 'field': 'cell weapons', 'ok': False,
                     'reason': 'no room in the map for a weapon list -- the cell stays unarmed'}]
        m.data[got[0]:got[0] + we] = m.data[self.template:self.template + we]
        struct.pack_into('<h', m.data, got[0] + wx, w)
        struct.pack_into('<i', m.data, cell + wo, 1)
        struct.pack_into('<I', m.data, cell + wo + 4, m.off2data(got[0]))
        return []

    def _melee_refused(self, fam, w):
        leaf = self._leaf(w)
        return leaf in MELEE and fam not in MELEE[leaf]

    def write(self, team_of):
        """Write the plan. `team_of(squad)` -> the team to write, or None to keep it."""
        m, lv = self.m, self.lv
        hp = lv.hp
        rows = []
        if not self.plan:
            return rows
        self._wpal()
        self._read_loadouts()
        ew = self.ew
        # Squads sharing a character element are one group (Level._groups) and convert together,
        # so no cell needs private arrays. A WEAPON element can be shared far wider (the tools
        # store one 'plasma pistol' array for many cells): it is rewritten only when every unit
        # that uses it -- planned or not -- becomes the same character (below).
        # who keeps which weapon, and what has to be taught
        graphs = ew.Graphs(m, hp)
        wnames = self._wnames
        want, per_unit = {}, []
        for u, t, k in self.plan:
            fam = family(lv.names[t])
            enemy = ew.enemy_of(lv.names[t])
            if fam in UNARMED:
                per_unit.append((u, t, k, 'none', None))
                continue
            ats = u['weap_at'] if u['kind'] == 'cell' else u['weap_at'][:1]
            held = [w for w in (_i16(m, a) for a in ats) if w >= 0]
            if not held and u['kind'] == 'loc' and u.get('ft') is not None:
                # -1 on a starting location: it carries its fire-team's weapon
                held = [w for w in (_i16(m, u['ft']['weap_at'][0]),) if w >= 0]
            if fam == 'human' and lv.game in HUMAN_DRAW_GAMES:
                per_unit.append((u, t, k, 'draw', None))       # human weapons only (HUMAN_DRAW_GAMES)
                continue
            if not held or any(self._melee_refused(fam, w) for w in held):
                per_unit.append((u, t, k, 'draw', None))
                continue
            for w in held:
                wi = ew.weapon_info(m, wnames[w]) if 0 <= w < len(wnames) else None
                if enemy and wi and not graphs.allows(enemy, wi['class'], wi['name']):
                    want.setdefault(enemy, set()).add(wnames[w])
            per_unit.append((u, t, k, 'keep', held))
        lost = {}
        if want:
            taught, trows = ew.teach(m, hp, graphs, {e: sorted(w) for e, w in want.items()}, lost)
            for r in trows:
                r.setdefault('effect', 'Incursion weapons')
            rows.extend(trows)
            if lv.game in ew.MARKER_SPECIES:
                for e, ws in taught.items():
                    if e in ew.MARKER_SPECIES[lv.game]:
                        for w in ws:
                            rows.extend(ew.species_markers(m, hp, e, w) or [])
        lost_pairs = {(e, w) for (e, w) in lost}
        done = set()
        moved = {}
        scaled = set()
        # A cell's weapon list is ONE array for all its Character Type entries, and the entries of
        # one converted cell can become different characters of the same species (Hunter and
        # shielded Hunter, Sentinel aggressor / major / captain): the list is judged by the
        # FAMILIES its users end up as -- the new one where the unit converts, else its own
        # (user, 2026-12-31: ODST's Hunters kept the replaced units' weapons, when the list was
        # rewritten only for users that all became the same character; Sentinels SHOULD keep them).
        weap_users = {}
        # by ADDRESS: every card re-reads the units after privatize, so a unit planned by an
        # earlier card is another dict than the one lv.units holds now
        target = {u['char_at']: t for u, t, _k, _mode, _h in per_unit}
        for u in lv.units:
            if u['kind'] == 'cell':
                c = target.get(u['char_at'], u['char'])
                fam = family(lv.names[c]) if c is not None and 0 <= c < len(lv.names) else None
                for a in list(u['weap_at']) + list(u.get('weap2_at') or ()):
                    weap_users.setdefault(a, set()).add(fam)

        def free(a, fam):
            users = weap_users.get(a) or set()
            if fam in UNARMED:
                return bool(users) and users <= set(UNARMED)
            return users == {fam}

        def put(o, v):
            if o not in done:
                done.add(o)
                struct.pack_into('<h', m.data, o, v)

        for u, t, k, mode, held in per_unit:
            src = u['char']
            inherited = u['char_at'] is None            # a spawn point taking its cell's character
            if not inherited:
                if u['char_at'] in done:
                    continue
                put(u['char_at'], t)
            fam_new = family(lv.names[t])
            fam_old = family(lv.names[src]) if src is not None and 0 <= src < len(lv.names) else fam_new
            if not inherited:
                label = '%s->%s' % (lv.names[src].rsplit(BS, 1)[-1], lv.names[t].rsplit(BS, 1)[-1])
                moved[label] = moved.get(label, 0) + 1
            if fam_new == 'sentinel':
                self.flyers = True
            enemy = ew.enemy_of(lv.names[t])
            if mode == 'keep' and any((enemy, wnames[w]) in lost_pairs for w in held):
                mode = 'draw'
            if mode in ('none', 'draw'):
                w = -1 if mode == 'none' else self._fallback(fam_new, u['char_at'] or u['weap_at'][0])
                if w is None:
                    w = -1
                if u['kind'] == 'cell':
                    if not u['weap_at'] and w >= 0:
                        rows.extend(self._give_cell_weapon(u['cell'], w))
                    for a in u['weap_at']:
                        if free(a, fam_new):
                            put(a, w)
                    for a in u.get('weap2_at') or ():
                        if free(a, fam_new):
                            put(a, -1)
                else:
                    put(u['weap_at'][0], w)
                    put(u['weap_at'][1], -1)
                    # Halo 3: starting locations that inherit this fire-team's character but
                    # name a weapon of their own -- they inherit its weapon from now on
                    for a in u.get('inherit_weap_at', ()):
                        put(a, -1)
            # the starting location's / spawn point's variant names the OLD species' variant
            var = {'loc': 0x38 if lv.game == 'Halo 3' else None, 'spawn': 0x44}.get(u['kind'])
            if var is not None and not inherited:
                base = u['char_at'] - (lv.ts['ft_locs'][1]['char'] if u['kind'] == 'loc'
                                       else lv.ts['spawns'][1]['char'])
                struct.pack_into('<I', m.data, base + var, 0)
            # counts: a fire-team's or cell's own character changed
            cnt = None
            if u['kind'] == 'fireteam':
                cnt = u['char_at'] - lv.ts['fireteams'][1]['char'] + 0x4
            elif u['kind'] == 'cell':
                import enemy_count as ec
                cnt = u['cell'] + ec.CELL_LAYOUT[lv.game]['count']
            if cnt is not None and cnt not in scaled:
                scaled.add(cnt)
                f = headcount(fam_old) * (k if k is not None else 1.0 / headcount(fam_new, arriving=True))
                n = _i16(m, cnt)
                if n > 0 and abs(f - 1.0) > 1e-6:
                    new = max(1, min(0x7FFF, int(round(n * f))))
                    struct.pack_into('<h', m.data, cnt, new)
        for sq, team in self.teams.items():
            if team is not None:
                struct.pack_into('<h', m.data, sq + lv.lay['team'], team)
        if self.flyers and lv.game in ('Halo 3', 'Halo 3: ODST'):
            rows.extend(sentinel_flyers(m, hp, lv.game, ew))
        if lv.game == 'Halo Reach':
            eng = {u['squad'] for u, t, _k, _mode, _h in per_unit if family(lv.names[t]) == 'engineer'}
            if eng:
                rows.extend(reach_engineer_air(m, hp, lv, eng))
        self.moved = moved
        names = set()
        for sq in {u['squad'] for u, _t, _k, _mode, _h in per_unit}:
            names |= lv.sq_names.get(sq, set())
        if names and moved and WAIT_TIMEOUTS:
            rows.extend(wait_timeouts(m, hp, lv.game, names))
        return rows


#: a call whose NAME holds one of these, naming a squad directly, seats it in a vehicle or plays it a
#: scripted animation: that squad keeps its species (its crew seat / its animation needs it).
#: NOT followed through command scripts or ai_migrate any more (user, 2027-01-01, Crow's Nest:
#: "I prefer the humans being replaced. The softlock can be fixed in a different way" -- a wait
#: that converted squads cannot satisfy gets a time limit instead, wait_timeouts).
SEAT_WORDS = ('vehicle', 'animation')
#: calls that cast a unit in a scripted dialogue or handle it AS A UNIT (vitality, equipment, ...): a
#: squad they name never becomes INFECTION FORMS -- those are creatures, no units (ODST, Tayari Plaza,
#: user 2027-01-01: `vs_cast` / `units_set_current_vitality` on Training01_Marines01, the allied
#: Marines the Flood skull had made infection forms, crashed the game: halo3odst.dll+39acd5)
UNIT_CALLS = ('vs_', 'unit_', 'units_')


def _script_calls(m, hp, game):
    """[(call name, [argument nodes], tree)] of every call in the compiled scripts."""
    import enemy_count as ec
    t = ec._tree(m, game)
    out = []
    for i in range(t.n):
        r = t.at(i)
        if not r or r['vtype'] != 2 or r['next'] == 0xFFFFFFFF:
            continue
        out.append(((r['string'] or '').lower(), ec._args(t, r)))
    return t, out


def _ai_names(t, nodes):
    import enemy_count as ec
    out = set()
    for x in nodes:
        if ec._is_call(t, x):
            g = t.at(x['value'] & 0xFFFF)
            if g and (g['string'] or '').lower() in ('ai_actors', 'ai_get_unit', 'ai_get_object'):
                for y in ec._args(t, g, 1):
                    n = ec._h3_name(y)
                    if n:
                        out.add(n)
        else:
            n = ec._h3_name(x)
            if n:
                out.add(n)
    return out


#: families that are (or burst into) swarm actors: no unit of their own in a squad's member list
SWARM = {'infection', 'carrier'}
#: games where no squad becomes swarm at all -- ODST (under test 2027-01-02: Tayari Plaza kept crashing
#: at 39acd5 with four pure carrier squads the scripts only place and count)
NO_SWARM_GAMES = ('Halo 3: ODST',)


def no_swarm(lad, game):
    """The ladder with infection-form and carrier entries swapped for Flood combat forms (rank 3)."""
    combat = LADDERS[game].get('flood combat', {}).get(3) or []
    return {r: [x for e in es for x in (combat if family(e[1] if isinstance(e, tuple) else e) in SWARM
                                        else [e])] for r, es in lad.items()}


def no_infection(lad):
    """The ladder with its infection-form entries swapped for one carrier each (a carrier is a unit:
    killable, countable -- and it bursts into infection forms)."""
    return {r: [('count', _CAR, 1) if family(e[1] if isinstance(e, tuple) else e) == 'infection' else e
                for e in es] for r, es in lad.items()}


def counted_names(m, hp, game):
    """The squad / group names a `sleep_until` condition COUNTS (COUNT_CALLS): the level waits on them,
    so they must stay killable -- infection forms placed as a squad were never all killed (Crow's Nest:
    the Hangar's Phantom wave waits for hangar_a_cov_assaulting, whose Grunts became 10 infection forms
    each, none ever seen)."""
    import hud_titles as ht
    import reach_scripts as RS
    T = ht.TERMINATOR
    t = ht.Tree(m, game, hp._block_base, hp._scnr_base(m))
    if not t.ok():
        return set()
    parent, _pred = RS._index(t)
    out = set()
    for _g, args in RS._calls(t, 'sleep_until', parent):
        if not args:
            continue
        stack, seen, strs = [args[0]['i']], set(), set()
        while stack and len(seen) < 4000:
            x = stack.pop()
            if x in seen or not (0 <= x < t.n):
                continue
            seen.add(x)
            r = t.at(x)
            if r['string']:
                strs.add(r['string'].lower().split('/')[0])
            if r['next'] != T and x != args[0]['i']:
                stack.append(r['next'] & 0xFFFF)
            if r['vtype'] != ht.T_FUNCNAME and not t.primitive(x) and r['value'] != T:
                stack.append(r['value'] & 0xFFFF)
        if strs & COUNT_CALLS:
            out |= strs - COUNT_CALLS
    return out


#: the ONLY script calls a squad that becomes infection forms may be named in: placing, counting,
#: objectives, removal. Any other call may walk its actors as units -- ODST, Tayari Plaza, user
#: 2027-01-01: `ai_magically_see Training04_Marines01 Training04_Group` crashed the game right after
#: the first door, Training04_Squad12 having become infection forms (swarm actors, no unit)
SWARM_SAFE_CALLS = {'ai_place', 'ai_living_count', 'ai_strength', 'ai_task_count', 'ai_nonswarm_count',
                    'ai_swarm_count', 'ai_living_fraction', 'ai_body_count', 'ai_set_objective', 'ai_erase',
                    'ai_kill', 'ai_kill_silent', 'ai_disposable', 'ai_migrate', 'ai_reset_objective'}


def seated_names(m, hp, game):
    """(seated, swarm_unsafe): the squad / group names a call of SEAT_WORDS names directly, and the
    names any call outside SWARM_SAFE_CALLS names (they never become infection forms)."""
    t, calls = _script_calls(m, hp, game)
    seated, unsafe = set(), set()
    for fn, a in calls:
        names = _ai_names(t, a)
        if any(w in fn for w in SEAT_WORDS):
            seated |= names
        if fn not in SWARM_SAFE_CALLS:
            unsafe |= names
    seated |= vignette_casts(m, hp, game, t)
    return seated, unsafe


def vignette_casts(m, hp, game, t):
    """The squads a script CASTS (vs_cast) when it also plays a custom animation: a vignette plays its
    animations on the cast ROLES, not on the squad by name (Crow's Nest, user 2027-01-02:
    020VB_BUGGER_V_MARINE casts a Marine of bugger_intro_hum01 and a Drone of bugger_squad00 for the
    'bugger picks up a marine' scene; the Marine converted, the Drones never properly came)."""
    import enemy_count as ec
    lay = ec.CELL_LAYOUT.get(game)
    soff, ssz, sroot, _spar, kind = (lay['scripts'] if lay else
                                     (ec.H3_SCRIPTS, ec.H3_SCRIPT_SZ, ec.H3_SCRIPT_ROOT, ec.H3_SCRIPT_PARAMS, 'ascii'))
    out = set()
    for el in m.follow_all(hp._scnr_base(m), [soff], [ssz], 'all'):
        root = m.u32(el + sroot) & 0xFFFF
        seen, stack, casts, anim = set(), [root], set(), False
        while stack:
            i = stack.pop()
            if i in seen or i >= t.n:
                continue
            seen.add(i)
            r = t.at(i)
            if not r:
                continue
            if r['vtype'] == 2 and r['next'] != 0xFFFFFFFF:
                fn = (r['string'] or '').lower()
                if 'animation' in fn:
                    anim = True
                elif fn == 'vs_cast':
                    casts |= _ai_names(t, ec._args(t, r)[:1])
            if r['next'] != 0xFFFFFFFF:
                stack.append(r['next'] & 0xFFFF)
            if ec._is_call(t, r):
                stack.append(r['value'] & 0xFFFF)
        if anim:
            out |= casts
    return out


#: a wait's time limit where it counts converted squads (user, 2027-01-01: "a timeout that would
#: start the next event in sequence", as Coastal Highway's final defence got, odst_scripts)
WAIT_TIMEOUT_S = 120
#: OFF (2027-01-01): the engine takes no new script nodes -- both versions (holes / slot 0, then the
#: unused tail with the table's salt) broke Crow's Nest's Phantom script (no Phantom, no Pelican) and
#: ODST crashed in the script engine's type conversion; the baseline and a build with no script edit
#: were fine. Counted squads keep away from infection forms instead (counted_names).
WAIT_TIMEOUTS = False
COUNT_CALLS = {'ai_living_count', 'ai_strength', 'ai_task_count', 'ai_nonswarm_count', 'ai_swarm_count',
               'ai_in_vehicle_count', 'ai_living_fraction', 'ai_body_count'}


def wait_timeouts(m, hp, game, names, seconds=WAIT_TIMEOUT_S):
    """Every `sleep_until` whose condition COUNTS a squad or group in `names` (the converted squads and
    their groups) gets a time limit: (sleep_until c i) -> (sleep_until c i timeout); (sleep_until c)
    -> (sleep_until c 1 timeout). The new literals go into free expression slots, copied from the
    level's own (odst_scripts.hunter_gate_timeouts' surgery). A wait already timed is left. Crow's
    Nest: the Hangar's Phantom wave waits on `ai_living_count hangar_a_cov_assaulting`, and the
    converted squads of that group were never all killable."""
    import hud_titles as ht
    import reach_scripts as RS
    T = ht.TERMINATOR
    try:
        t = ht.Tree(m, game, hp._block_base, hp._scnr_base(m))
    except Exception as e:
        return [{'effect': 'Incursion waits', 'tag': 'scnr', 'field': 'level script', 'ok': False,
                 'reason': 'compiled scripts unreadable (%s)' % e}]
    if not t.ok():
        return []
    parent, _pred = RS._index(t)
    calls = RS._calls(t, 'sleep_until', parent)

    def subtree(i, limit=4000):
        out, stack, seen = [], [i], set()
        while stack and len(seen) < limit:
            x = stack.pop()
            if x in seen or not (0 <= x < t.n):
                continue
            seen.add(x)
            r = t.at(x)
            out.append(r)
            if r['next'] != T and x != i:
                stack.append(r['next'] & 0xFFFF)
            if r['vtype'] != ht.T_FUNCNAME and not t.primitive(x) and r['value'] != T:
                stack.append(r['value'] & 0xFFFF)
        return out
    gates = []
    for _g, args in calls:
        if not args or len(args) >= 3:
            continue
        strs = {(r['string'] or '').lower() for r in subtree(args[0]['i']) if r['string']}
        strs |= {x.split('/')[0] for x in strs}
        if strs & COUNT_CALLS and strs & names:
            gates.append(args)
    if not gates:
        return []
    long_t = next((a[2] for _g, a in calls if len(a) >= 3 and a[2]['vtype'] == ht.T_LONG
                   and t.primitive(a[2]['i'])), None)
    short_t = next((a[1] for _g, a in calls if len(a) >= 2 and a[1]['vtype'] == ht.T_SHORT
                    and t.primitive(a[1]['i'])), None)
    if long_t is None or (short_t is None and any(len(a) == 1 for a in gates)):
        return [{'effect': 'Incursion waits', 'tag': 'scnr', 'field': 'level script', 'ok': False,
                 'reason': '%d wait(s) on converted squads left untimed: no timed wait to copy from'
                           % len(gates)}]
    # New nodes go into the UNUSED TAIL of the table (past the last used node), highest index first,
    # with the salt the table would give them: the last used node's salt pattern, high bit set. NOT
    # into holes inside the used range or slot 0 -- the first version did (as hunter_gate_timeouts
    # does), and that build broke Crow's Nest's Phantom script and crashed ODST in the script
    # engine's type conversion (halo3odst.dll+1248f6 calling a null converter, 2027-01-01).
    last = max(i for i in range(t.n) if t.at(i)['salt'])
    salt0 = (t.at(last)['salt'] - last) & 0xFFFF
    free = [i for i in range(last + 1, t.n)]        # pop() -> highest first
    size = t.size
    ticks = int(seconds * 30)

    def literal(template, value, nxt):
        k = free.pop()
        e = t.base + k * size
        src = t.base + template['i'] * size
        m.data[e:e + size] = m.data[src:src + size]
        salt = ((salt0 + k) & 0xFFFF) | 0x8000
        m.data[e:e + 2] = salt.to_bytes(2, 'little')
        t.set_next(k, nxt)
        t.set_value(k, value)
        return (salt << 16) | k
    done = skipped = 0
    for args in gates:
        need = 1 if len(args) == 2 else 2
        if len(free) < need:
            skipped += 1
            continue
        timeout = literal(long_t, ticks, T)
        if len(args) == 2:
            t.set_next(args[1]['i'], timeout)
        else:
            t.set_next(args[0]['i'], literal(short_t, 1, timeout))
        done += 1
    rows = [{'effect': 'Incursion waits', 'tag': 'scnr', 'field': 'level script', 'ok': True,
             'new': '%d wait(s) on converted squads end after %d s at the latest' % (done, seconds)}]
    if skipped:
        rows.append({'effect': 'Incursion waits', 'tag': 'scnr', 'field': 'level script', 'ok': False,
                     'reason': '%d wait(s) left untimed: no free expression slot' % skipped})
    return rows


def sentinel_flyers(m, hp, game, ew):
    """Movement Flags bit 15 on every Sentinel aggressor character, ai\\generic's sentinel_gun
    range 20 / combat 6-14 (the Halo 3 / ODST flyer design, INCURSION_ALL_GAMES.md)."""
    import halo_map as hm
    rows = []
    try:
        plug = hm.Plugin(os.path.join(PLUGINS, CHAR_PLUGIN[game], 'char.xml'))
    except Exception as e:
        return [{'effect': 'Incursion flyers', 'tag': 'char', 'field': 'Movement Flags', 'ok': False,
                 'reason': 'char plugin unreadable (%s)' % e}]
    f = next((x for x in plug.fields if x['name'] == 'Movement Flags'), None)
    for path, t in m.find_tags('char', 'objects' + BS + 'characters' + BS + 'sentinel_aggressor' + BS + '*'):
        if f is None or m.i32(t + f['block_offsets'][0]) <= 0:
            continue
        b = hp._block_base(m, t + f['block_offsets'][0]) + f['offset']
        old = m.u32(b)
        if not old >> AERIAL_ONLY_BIT & 1:
            struct.pack_into('<I', m.data, b, old | (1 << AERIAL_ONLY_BIT))
            rows.append({'effect': 'Incursion flyers', 'tag': 'char ' + path, 'field': 'Movement Flags',
                         'ok': True, 'old': '%#x' % old, 'new': '%#x (only aerial firing positions)' % m.u32(b)})
    ranges = {'Maximum Firing Range': 20.0, 'Minimum Firing Range': 1.0,
              'Normal Combat Range': 6.0, 'Normal Combat Range Max': 14.0,
              'Timid Combat Range': 8.0, 'Timid Combat Range Max': 16.0,
              'Aggressive Combat Range': 4.0, 'Aggressive Combat Range Max': 12.0}
    fields = {x['name']: x for x in plug.fields if x['block_chain'] == ['Weapons Properties']}
    g = dict(m.find_tags('char', 'ai' + BS + 'generic')).get('ai' + BS + 'generic')
    off, es, at = ew.FIRING_BLOCKS[0]
    gun = 'sentinel_gun'
    for e in m.follow_all(g, [off], [es], 'all') if g is not None else []:
        if (hp._tag_name_by_id(m, m.u32(e + at)) or '').lower().rsplit(BS, 1)[-1] != gun:
            continue
        done = []
        for name, v in ranges.items():
            fl = fields.get(name)
            if fl is None:
                continue
            old = struct.unpack_from('<f', m.data, e + fl['offset'])[0]
            if abs(old - v) > 1e-6:
                struct.pack_into('<f', m.data, e + fl['offset'], v)
                done.append('%s %g -> %g' % (name, old, v))
        if done:
            rows.append({'effect': 'Incursion flyers', 'tag': 'char ai' + BS + 'generic',
                         'field': 'sentinel_gun ranges', 'ok': True, 'new': '; '.join(done)})
        break
    return rows


#: Reach scnr zones (measured on m20, 2026-12-29; the plugin says 0x3B8): firing positions +0x24 (0x28):
#: position +0, flags +0x10 (0x40 ground point), area +0x14, surface +0x18 (-1 = airborne)
R_ZONES, R_ZONE_ES, R_FP, R_FP_ES, R_FP_FLAGS, R_FP_AREA, R_FP_SURFACE = 0x3A4, 0x40, 0x24, 0x28, 0x10, 0x14, 0x18
R_GROUND, R_SQ_ZONE, R_LIFT = 0x40, 0x28, 3.0


def reach_engineer_air(m, hp, lv, squads):
    """Reach Engineers fly on AIRBORNE firing positions only (Movement Flags bits 9 + 17) and a Reach
    level holds next to none (m20's courtyard: 1 of 654): every second GROUND position of each area
    in the converted squads' Initial Zone becomes airborne -- z + 3.0, flags 0 (bit 8 kept), surface
    -1 -- as Reach test B did (the user, 2026-12-29: "Engineers float around, sometimes fall to the
    ground, but get back up again"). The other half stays for the zone's ground squads (ODST boot 5:
    half-airborne areas are fine for them). No block grows."""
    zones = m.follow_all(lv.base, [R_ZONES], [R_ZONE_ES], 'all')

    def nearest(sq):
        """A squad without an Initial Zone (Tip of the Spear has one): the zone whose firing
        positions lie nearest its spawn points / formations."""
        pos = [struct.unpack_from('<fff', m.data, e + 0x14) for e in m.follow_all(sq, [0x3C], [0x7C], 'all')]
        pos += [struct.unpack_from('<fff', m.data, e + 0x10) for e in m.follow_all(sq, [0x30], [0x54], 'all')]
        best, at = None, -1
        for zi, z in enumerate(zones):
            for f in m.follow_all(z, [R_FP], [R_FP_ES], 'all'):
                q = struct.unpack_from('<fff', m.data, f)
                d = min((sum((x - y) ** 2 for x, y in zip(p, q)) for p in pos), default=None)
                if d is not None and (best is None or d < best):
                    best, at = d, zi
        return at
    want = sorted({_i16(m, sq + R_SQ_ZONE) if _i16(m, sq + R_SQ_ZONE) >= 0 else nearest(sq) for sq in squads})
    rows = []
    for zi in want:
        if not 0 <= zi < len(zones):
            rows.append({'effect': 'Incursion flyers', 'tag': 'scnr', 'field': 'Engineer zone', 'ok': False,
                         'reason': 'an Engineer squad names no initial zone (%d) -- no airborne positions' % zi})
            continue
        z = zones[zi]
        seen, made, had = {}, 0, 0
        for f in m.follow_all(z, [R_FP], [R_FP_ES], 'all'):
            fl = struct.unpack_from('<H', m.data, f + R_FP_FLAGS)[0]
            if m.i32(f + R_FP_SURFACE) == -1 and not fl & R_GROUND:
                had += 1
                continue
            a = _i16(m, f + R_FP_AREA)
            seen[a] = seen.get(a, 0) + 1
            if seen[a] % 2:
                continue
            struct.pack_into('<f', m.data, f + 8, struct.unpack_from('<f', m.data, f + 8)[0] + R_LIFT)
            struct.pack_into('<H', m.data, f + R_FP_FLAGS, fl & 0x100)
            struct.pack_into('<i', m.data, f + R_FP_SURFACE, -1)
            made += 1
        rows.append({'effect': 'Incursion flyers', 'tag': 'scnr', 'field': 'Engineer firing positions',
                     'ok': True, 'old': '%d airborne' % had,
                     'new': 'zone %s: %d of %d ground positions airborne (+%.1f wu, %d areas)' % (
                         _cstr(m, z), made, sum(seen.values()), R_LIFT, len(seen))})
    return rows


def _hostile_team(game, faction, factions, friends):
    """The team an enemy squad of `faction` fights on: the faction's own, Insurrection's rebels
    for 'human'; where that one is the player's ally here or another active faction's, the first
    spare team that is neither."""
    T = TEAMS[game]
    t = T['rebel'] if faction == 'human' else T[faction]
    used = {T['rebel'] if f == 'human' else T[f] for f in factions if f != faction}
    if t not in friends and t not in used:
        return t
    return next((x for x in T['spare'] if x not in friends and x not in used), t)


def _rows_summary(effect, wr, extra=''):
    if not wr.moved:
        return []
    return [{'effect': effect, 'tag': 'scnr', 'field': 'Squad characters', 'ok': True,
             'new': ', '.join('%s x%d' % kv for kv in sorted(wr.moved.items())) + extra}]


def _privatized(lv, groups):
    """(groups whose squads now hold private copies of every shared cell array, groups the map had
    no room for). Halo 3 has no cells: every group as it is."""
    if 'cells' not in lv.ts or not groups:
        return list(groups), []
    ok, bad = [], []
    for g in groups:
        (ok if all(lv.privatize(sq) for sq in g) else bad).append(g)
    lv.refresh()
    return ok, bad


# ---------------------------------------------------------------------------------- the cards
def apply(m, hp, game, cards):
    """`cards` = [{'name': card name, 'species': LADDERS key, 'share': 0.1 per pick}].
    Returns patch-log rows."""
    game = str(game).strip()
    if game not in LADDERS:
        return [{'effect': c['name'], 'tag': 'scnr', 'field': 'Incursion', 'ok': False,
                 'reason': 'not wired in %s yet' % game} for c in cards]
    lv = Level(m, hp, game)
    wr = Writer(lv)
    rows, taken = [], set()
    cards = sorted(cards, key=lambda c: (ORDER.index(c['species']) if c['species'] in ORDER
                                         else len(ORDER), c['name']))
    total = sum(lv.weight(sq) for g in lv.groups for sq in g
                if lv.side_of(sq) == 'enemy' and all(not never(lv.names[c]) for c in lv.chars_of(sq)
                                                       if 0 <= c < len(lv.names)))
    for card in cards:
        key, share = card['species'], max(0.0, float(card.get('share') or 0))
        base = {'effect': card['name'], 'tag': 'scnr', 'field': 'Incursion'}
        ladder = LADDERS[game].get(key)
        if ladder is None:
            rows.append({**base, 'ok': True, 'skip': True,
                         'reason': 'no %s in %s' % (key, game)})
            continue
        fams = CARD_FAMILIES.get(key, (key,))
        faction = FAMILY_FACTION[fams[0]]
        eligible = []
        for g in lv.groups:
            if any(id(g) == t for t in taken):
                continue
            if not all(lv.convertible(sq) for sq in g) or any(lv.side_of(sq) != 'enemy' for sq in g):
                continue
            if fams[0] not in FLYERS and all(family(lv.names[c]) in FLYERS
                                            for sq in g for c in lv.chars_of(sq)):
                continue                  # a flyer squad only becomes another flyer (FLYERS)
            w = sum(lv.weight(sq) for sq in g
                    if not all(family(lv.names[c]) in fams for c in lv.chars_of(sq)))
            if w > 0:
                eligible.append((g, w))
        want = share * total
        rng = random.Random('%s|%s' % (lv.scen, card['name']))
        order = list(eligible)
        rng.shuffle(order)
        picked, got = [], 0
        for g, w in order:
            if abs(got + w - want) < abs(got - want):
                picked.append(g)
                got += w
        old = '%d enemies on Legendary (%d eligible groups)' % (total, len(eligible))
        picked, noroom = _privatized(lv, picked)
        if noroom:
            rows.append({**base, 'ok': False, 'old': old,
                         'reason': '%d picked squad(s) left as they are: no room in the map for their '
                                   'own copies of the shared cell arrays (%s)' % (
                                       len(noroom), ', '.join(lv.sq_name[g[0]] for g in noroom[:6]))})
        if not picked:
            rows.append({**base, 'ok': True, 'skip': True, 'old': old,
                         'reason': 'nothing to convert'})
            continue
        team = TEAMS[game]['human'] if faction == 'human' else \
            _hostile_team(game, faction, [faction], lv.friends)
        names = []
        for g in picked:
            n = 0
            for sq in g:
                n += wr.convert_squad(sq, lambda src: None if family(src) in fams else ladder, rng)
            if n:
                taken.add(id(g))
                for sq in g:
                    wr.teams[sq] = team
                names.append(lv.sq_name[g[0]] + ('' if len(g) == 1 else ' (+%d)' % (len(g) - 1)))
        if not names:
            rows.append({**base, 'ok': False, 'old': old,
                         'reason': 'no squad converted: no character of the ladder in the palette'})
            continue
        rows.append({**base, 'ok': True, 'old': old,
                     'new': '%d -> %s in %d group(s), team %d: %s' % (got, key, len(names), team,
                                                                      ', '.join(names))})
    rows.extend(wr.write(None))
    rows.extend(_rows_summary('Incursion', wr))
    for n in wr.notes[:20]:
        rows.append({'effect': 'Incursion', 'tag': 'scnr', 'field': 'squad', 'ok': True, 'new': n})
    return rows


# ---------------------------------------------------------------------------------- faction skulls
def _faction_ladder(game, faction, src, side='enemy'):
    """The {rank: [entry]} ladder a character of another faction takes under `faction`, or None.
    ALLIES never become infection forms or carriers: those are creatures and bursting bodies, no
    units -- a script that gives an ally a line, a seat or its health needs a unit (ODST, Tayari
    Plaza, user 2027-01-01: the allied Marines the Flood skull made infection forms crashed the game
    where the level's dialogue casts them). They take the Flood combat forms."""
    fam = family(src)
    have = FAMILY_FACTION.get(fam)
    if have is None or have == faction:
        return None
    pos = POSITION.get(fam) or max(1, min(4, rank_of(game, src)))
    if side == 'ally' and faction == 'flood' and pos in (1, 2):
        return LADDERS[game].get('flood combat')
    lad = FACTION_LADDER[game][faction].get(pos)
    if isinstance(lad, str):
        return LADDERS[game].get(lad)
    return lad


def apply_factions(m, hp, game, factions):
    """`factions` = faction keys of the active faction skulls. Patch-log rows."""
    game = str(game).strip()
    if game not in FACTION_LADDER:
        return []
    factions = sorted(set(f for f in factions if f in FACTION_LADDER[game]))
    if not factions:
        return []
    lv = Level(m, hp, game)
    wr = Writer(lv)
    rng = random.Random('%s|%s' % (lv.scen, '+'.join(factions)))
    sides = {'enemy': [], 'ally': []}
    left = 0
    for g in lv.groups:
        live = [sq for sq in g if lv.weight(sq) > 0]
        if not live:
            continue
        ss = {lv.side_of(sq) for sq in g if lv.chars_of(sq)}
        if len(ss) != 1 or None in ss or not all(lv.convertible(sq) for sq in g):
            left += 1
            continue
        sides[ss.pop()].append((g, sum(lv.weight(sq) for sq in g)))
    rows = []
    for side in ('enemy', 'ally'):
        kept, noroom = _privatized(lv, [g for g, _w in sides[side]])
        if noroom:
            rows.append({'effect': 'faction skulls', 'tag': 'scnr', 'field': 'Faction', 'ok': False,
                         'reason': '%d %s squad(s) left as they are: no room in the map for their own '
                                   'copies of the shared cell arrays (%s)' % (
                                       len(noroom), side, ', '.join(lv.sq_name[g[0]] for g in noroom[:6]))})
        keep = {id(g) for g in kept}
        sides[side] = [(g, w) for g, w in sides[side] if id(g) in keep]
        order = list(sides[side])
        rng.shuffle(order)
        load = {f: 0 for f in factions}
        got = {f: [] for f in factions}
        for g, w in order:
            f = min(factions, key=lambda x: (load[x], factions.index(x)))
            load[f] += w
            got[f].append(g)
        for f in factions:
            if not got[f]:
                continue
            team = _hostile_team(game, f, factions, lv.friends) if side == 'enemy' else TEAMS[game]['human']
            changed = flipped = 0
            for g in got[f]:
                n = 0
                for sq in g:
                    n += wr.convert_squad(sq, lambda src, f=f, s=side: _faction_ladder(game, f, src, s), rng)
                if n:
                    for sq in g:
                        wr.teams[sq] = team
                    flipped += 1
                changed += n
            old = '%d %s group(s), %d on Legendary' % (len(got[f]), side, load[f])
            if not changed:
                rows.append({'effect': FACTION_NAMES[f], 'tag': 'scnr', 'field': 'Faction', 'ok': True,
                             'skip': True, 'old': old,
                             'reason': 'nothing to convert: the %s are already of the faction'
                                       % ('enemies' if side == 'enemy' else 'allies')})
                continue
            rows.append({'effect': FACTION_NAMES[f], 'tag': 'scnr', 'field': 'Faction', 'ok': True,
                         'old': old, 'new': '-> %s, team %d in %d of %d group(s) (%d units)%s' % (
                             f, team, flipped, len(got[f]), changed,
                             '' if side == 'enemy' else ', still allied')})
    if left:
        rows.append({'effect': 'faction skulls', 'tag': 'scnr', 'field': 'left alone', 'ok': True,
                     'new': '%d group(s): mixed sides, bosses, story characters, vehicles or seats' % left})
    rows.extend(wr.write(None))
    rows.extend(_rows_summary('faction skulls', wr))
    return rows


# ---------------------------------------------------------------------------------- dry run
def dry(path, game, cards=(), factions=()):
    """Read-only on a copy in memory: the rows a patch would log."""
    import halo_patch as hp
    m = hp.open_map(path, game)
    out = []
    if factions:
        out += apply_factions(m, hp, game, factions)
    if cards:
        out += apply(m, hp, game, cards)
    return out


if __name__ == '__main__':
    import argparse
    import json
    ap = argparse.ArgumentParser(description='Dry run of the Incursion pass on one map (nothing written).')
    ap.add_argument('game')
    ap.add_argument('map')
    ap.add_argument('--card', action='append', default=[], help='species key, e.g. "flood combat"')
    ap.add_argument('--faction', action='append', default=[], help='covenant / flood / sentinel / human')
    a = ap.parse_args()
    rows = dry(a.map, a.game, [{'name': '%s Incursion' % c, 'species': c, 'share': 0.1} for c in a.card],
               a.faction)
    for r in rows:
        print(json.dumps(r))
