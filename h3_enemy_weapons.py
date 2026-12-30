r"""Halo 3 'Armed: <weapon>' -- what weapons the AI carries, at patch time (2026-11-02,
sprint_toolkit/ARMED_ALL_GAMES.md; scoping in sprint_toolkit/armed_scope/h3_odst/).
The Halo 3 counterpart of h2_enemy_weapons.py, same shape:

    apply(m, hp, spec) -> [result rows]        (halo_patch calls it after the skulls; Halo 3)
    spec = {'cards': {'Grunt': {<weapon tag>: share, ...}, 'Marine': {...}, ...}}

USER DECISIONS (2026-11-02): every weapon is assumed loaded and every species present on every
map (no residency gate here; species residency is its own work item, the Halo 1 chain trick).

ARMING. A squad's FIRE-TEAMS (scnr squads +0x384/0x40 > fire-teams +0x30/0x60: character +0x8,
weapon / secondary +0xA / +0xC) and their STARTING LOCATIONS (+0x54/0x88: character +0x28, -1 =
the fire-team's; weapon +0x2A / +0x2C, -1 = the fire-team's) index the scnr Weapon Palette
(+0x120/0x10). Every fire-team and every location with its own weapon whose character is of a
carded type draws a deterministic number (level name + the field's address: co-op partners and
re-patches agree); below the sum of the shares it takes the weapon whose interval holds it (above
100% the shares count by weight), secondary -1. EVERY unit of a carded type is armed (vehicle /
script-loaded squads too, the Halo 2 rule); enemy-type cards arm allied units of the type too,
the Ally card (Marine) only friendly ones. Halo 3 shares no squad arrays (checked 2026-10-04).

THE GATE (H3EK sapien unit_can_use_weapon, scoping 2026-11-02): a unit holds a weapon only if
its animation graph has an 'idle' action for (mode, class, type) with 'any' fallbacks for each,
mode 'combat'; the graph's Weapon List (jmad +0x8C) can re-class a weapon by its NAME. A refused
weapon = the unit spawns UNARMED. So a unit only draws among the weapons its species' graphs
allow, and a location of ANOTHER species that inherits its fire-team's new weapon but cannot
hold it keeps the fire-team's ORIGINAL weapon (written explicitly). Graphs: every jmad under
objects\characters\<species folder>\ (not fp / lipsync / cinematics); all of a species' graphs
must allow the weapon. Labels are compared as RAW string ids; only 'any', 'combat' and 'idle'
are looked up by name (static ids).

JACKALS. A Jackal location handed a two-handed weapon (not class pistol, not dual-wieldable)
spawns without its arm shield: Actor Variant Name (+0x38, string id) = 'shieldless', the jackal
model's own variant; one handed a one-handed weapon gets the shield back (variant cleared). A
fire-team has no variant field: its extras past the locations keep the shield (reported).

FIRING DATA (user 2026-11-02): the ODST Magnum, the Silenced SMG and the Brute Plasma Rifle have
no ai\generic rows; they borrow the Magnum's, the SMG's and the Plasma Rifle's (FIRING_DONORS,
borrow_firing). The SAW is kept out (EXCLUDED) until Halo 3's weapon ports.

HALO 3: ODST (2026-11-06) runs the same pass after bind('Halo 3: ODST'): its tags sit at other
offsets (LAYOUTS) and its squads are CELLS: a squad's Single Locations (spawn points +0x3C/0x90:
cell +0x10, character +0x32, weapon +0x34, Actor Variant Name +0x44) spawn the units its Designer /
Templated Cells (+0x54 / +0x60, 0x84) describe -- a Character Type and an Initial Weapon array per
cell (0x10 elements: index +0xC, Chance +0xE), the weapon arrays often SHARED between cells (Grunts
and Jackals on one Needler / Plasma Pistol array) or EMPTY. A cell of a carded type draws once
(deterministic by its address); a shared array is copied first, an empty one gets one element,
then every element names the drawn weapon. A spawn point with its own weapon draws for itself.
Jackal spawn points whose cell is all Jackals take 'shieldless' with a two-handed weapon; a cell's
units past its spawn points keep the shield.
"""
import hashlib
import struct

GAME = 'Halo 3'
BS = chr(92)
ENEMY_CHARS = {
    'Grunt': ('grunt',),
    'Jackal': ('jackal',),
    'Elite': ('elite',),
    'Brute': ('brute',),
    'Bugger': ('bugger',),
    'Flood Combat Form': ('floodcombat_elite', 'floodcombat_human', 'floodcombat_brute'),
    'Skirmisher': (),                               # Reach: NAME_TYPES / GRAPH_FOLDERS
    'Marine': ('marine', 'marine_female'),          # the Ally (Friend) twin
}
#: story characters / bosses never armed (their scripts and weapons are their own)
NEVER = ('brute_chieftain', 'brute_chieftain_armor', 'brute_chieftain_weapon', 'truth',
         'dervish', 'marine_johnson', 'johnson', 'miranda', 'guilty_spark')
ALLY_TYPES = ('Marine',)
SQUADS, SQ_ES, SQ_TEAM = 0x384, 0x40, 0x24
FT, FT_ES, FT_CHAR, FT_WEAP = 0x30, 0x60, 0x8, 0xA
LOCS, LOC_ES, LOC_CHAR, LOC_WEAP, LOC_VARIANT = 0x54, 0x88, 0x28, 0x2A, 0x38
CPAL, CPAL_ES, CPAL_ID = 0x3A8, 0x10, 0xC
WPAL, WPAL_ES, WPAL_ID = 0x120, 0x10, 0xC
# weap: class / name string ids +0x3DC / +0x3E0, flags +0x18C (bit 16 can / 17 only dual wield)
WEAP_CLASS, WEAP_NAME, WEAP_FLAGS, DUAL_BITS = 0x3DC, 0x3E0, 0x18C, 3 << 16
# jmad: Modes +0x5C (0x28) > Classes +0x4 (0x1C) > Types +0x4 (0x34) > Actions +0x4 (0x8);
# Weapon List +0x8C (0x8: weapon name, class)
JM_MODES, JM_MODE_ES, JM_SUB, JM_CLASS_ES, JM_TYPE_ES, JM_ACT_ES = 0x5C, 0x28, 0x4, 0x1C, 0x34, 0x8
# the sub-block offsets per level (Halo 3 / ODST: all +0x4); Reach puts its actions in SETS
JM_CLASS_SUB, JM_TYPE_SUB, JM_SET_SUB, JM_SET_ES, JM_ACT_SUB = 0x4, 0x4, None, 0, 0x4
#: weap -> its hlmt (Model tagRef), hlmt -> render model; hlmt model Variants (name +0, Objects +0x20)
WEAP_MODEL, HLMT_VARIANTS, HLMT_VARIANT_ES, HLMT_VARIANT_OBJECTS = 0x34, 0x64, 0x48, None
#: firing block element sizes (Weapons Properties, Firing Pattern Properties)
GEN_PROPS_ES = 0xE0
JM_WL, JM_WL_ES = 0x8C, 0x8
DUAL_CLASS = 0x1F4                 # the 'dual' class id: the Weapon List never re-classes it
PISTOL_NAMES = ('pistol',)
# ai\generic: Weapons Properties / Firing Pattern Properties (ai_firing_profile SOURCES['Halo 3'])
GEN_PROPS, GEN_FPP = 0x174, 0x180
#: (block, element size, weapon datum offset) of a character's two firing blocks
FIRING_BLOCKS = ((GEN_PROPS, GEN_PROPS_ES, 0x10), (GEN_FPP, 0x1C, 0xC))
#: never handed out (tag basenames): the SAW has no ai\generic data and waits for Halo 3's
#: weapon ports (user 2026-11-02)
EXCLUDED = ('saw', 'machinegun_turret_jorge',     # Reach: Jorge's own chaingun, a story weapon
            # Halo 4 (engine test 2026-11-19): Elites handed the hammer most likely came out unarmed
            # (its 'any' set is a stub) -- out until a hammer test; the Jackal shields are palette
            # rows, never a card
            'jackal_shield', 'jackal_shield_major')
#: weapons without ai\generic rows borrow a donor's rows (user 2026-11-02), tag basenames
#: never TAUGHT (user 2026-11-03: every enemy wields every weapon, the two melee weapons excepted
#: for now): a species that already holds them keeps getting them
NOT_TAUGHT = ('energy_blade', 'energy_sword', 'gravity_hammer')      # Reach / Halo 4: energy_sword
#: donor weapons whose class a refused weapon borrows, by the refused weapon's kind (tag basenames)
TEACH_DONORS = {
    'heavy': ('rocket_launcher', 'flak_cannon', 'fuel_rod_cannon', 'spartan_laser', 'brute_shot',
              'battle_rifle', 'br', 'dmr', 'assault_rifle', 'covenant_carbine', 'plasma_rifle'),
    'rifle': ('assault_rifle', 'battle_rifle', 'br', 'dmr', 'covenant_carbine', 'needle_rifle', 'plasma_rifle',
              'smg', 'assault_carbine', 'rocket_launcher'),
    'pistol': ('plasma_pistol', 'magnum', 'needler', 'assault_rifle', 'plasma_rifle'),
}
FIRING_DONORS = {'automag': 'magnum', 'smg_silenced': 'smg', 'plasma_rifle_red': 'plasma_rifle',
                 # Halo 4 (engine test 2026-11-19: held, never fired): no row in the kit or any map
                 'sticky_detonator_pve': 'concussion_rifle'}
# ODST squads (scnr +0x3B8 / 0x6C): spawn points and cells (see the module text)
SP, SP_ES, SP_CELL, SP_CHAR, SP_WEAP, SP_VARIANT = 0x3C, 0x90, 0x10, 0x32, 0x34, 0x44
CELL_BLOCKS, CELL_ES, CELL_COUNT = (0x54, 0x60), 0x84, 0x10
CELL_CHARS, CELL_WEAPS, CELL_ARR_ES, CELL_IDX, CELL_CHANCE = 0x14, 0x20, 0x10, 0xC, 0xE
#: per game: weapons kept out besides EXCLUDED (by _leaf)
EXCLUDED_BY_GAME = {'Halo 4': ('gravity_hammer',)}
#: per game: what bind() sets (Halo 3 is the module default)
LAYOUTS = {
    'Halo 3': dict(SQUADS=0x384, SQ_ES=0x40, CPAL=0x3A8, WPAL=0x120, WEAP_CLASS=0x3DC,
                   WEAP_NAME=0x3E0, WEAP_FLAGS=0x18C, GEN_PROPS=0x174, GEN_FPP=0x180,
                   BIPD_PREFERRED=0x1A4),
    'Halo 3: ODST': dict(SQUADS=0x3B8, SQ_ES=0x6C, CPAL=0x3E8, WPAL=0x13C, WEAP_CLASS=0x3EC,
                         WEAP_NAME=0x3F0, WEAP_FLAGS=0x19C, GEN_PROPS=0x198, GEN_FPP=0x1A4,
                         BIPD_PREFERRED=0x1B4),
    # Reach (2026-11-09; scoping armed_scope/reach/NOTES.md + the Reach / ReachMCC plugins): the
    # graph walk Modes +0x104/0x30 > class +0xC/0x38 > type +0x8/0x14 > sets +0x8/0x48 > actions
    # +0xC/0xC, Weapon List +0x140; cells 0x6C, spawn points 0x7C; char root 0x270, Variants
    # elements 0x18; weap / biped Model +0x64; hlmt Variants +0x84/0x38 (Objects +0x20: the
    # Jackal shield is a CHILD OBJECT of the jackal_minor / jackal_major variants)
    'Halo Reach': dict(SQUADS=0x398, SQ_ES=0x6C, CPAL=0x3EC, WPAL=0x168, WEAP_CLASS=0x3AC,
                       WEAP_NAME=0x3B0, WEAP_FLAGS=0x204, GEN_PROPS=0x1EC, GEN_PROPS_ES=0xC4,
                       GEN_FPP=0x1F8, BIPD_PREFERRED=0x348, WEAP_MODEL=0x64,
                       JM_MODES=0x104, JM_MODE_ES=0x30, JM_CLASS_SUB=0xC, JM_CLASS_ES=0x38,
                       JM_TYPE_SUB=0x8, JM_TYPE_ES=0x14, JM_SET_SUB=0x8, JM_SET_ES=0x48,
                       JM_ACT_SUB=0xC, JM_ACT_ES=0xC, JM_WL=0x140, SP_ES=0x7C, CELL_ES=0x6C,
                       CHAR_ROOT=0x270, CHAR_VARIANT_ES=0x18, HLMT_VARIANTS=0x84,
                       HLMT_VARIANT_ES=0x38, HLMT_VARIANT_OBJECTS=0x20, CHAR_RETREAT=0x150,
                       # the render model's marker is 0x30 as in Halo 4, not Halo 3's 0x24: its last
                       # 12 bytes are the Direction (ReachMCC mode.xml; review U8, item E4)
                       MARKER_ES=0x30),
    # Halo 4 (2026-11-20; armed_scope/h4 + the Halo4MCC plugins for scnr / weap / bipd / hlmt / mode,
    # the Halo4 set for char / jmad / styl -- read back right on m80): squads 0x6C with spawn points
    # 0x7C and designer (read: engine test U1) / templated cells 0x64 (unit arrays 0x8: index +0x4,
    # chance +0x6, count +0x8); graphs as Reach (Modes +0x13C, Weapon List +0x178); no dual wield;
    # render model Nodes 0x70 / Markers 0x30; Jackal shield = a hlmt variant child object (+0x30)
    'Halo 4': dict(SQUADS=0x3F0, SQ_ES=0x6C, CPAL=0x444, WPAL=0x1BC, WEAP_CLASS=0x4B4,
                   WEAP_NAME=0x4B8, WEAP_FLAGS=0x1D4, DUAL_BITS=0, GEN_PROPS=0x204, GEN_PROPS_ES=0xCC,
                   GEN_FPP=0x210, BIPD_PREFERRED=0x3D4, WEAP_MODEL=0x64,
                   JM_MODES=0x13C, JM_MODE_ES=0x30, JM_CLASS_SUB=0xC, JM_CLASS_ES=0x38,
                   JM_TYPE_SUB=0x8, JM_TYPE_ES=0x14, JM_SET_SUB=0x8, JM_SET_ES=0x48,
                   JM_ACT_SUB=0xC, JM_ACT_ES=0xC, JM_WL=0x178,
                   SP_ES=0x7C, SP_CELL=0x8, SP_CHAR=0x2E, SP_WEAP=0x30, SP_VARIANT=0x40,
                   CELL_ES=0x64, CELL_COUNT=0x8, CELL_CHARS=0xC, CELL_WEAPS=0x18, CELL_ARR_ES=0x8,
                   CELL_IDX=0x4, CELL_CHANCE=0x6,
                   CHAR_ROOT=0x33C, CHAR_VARIANT_ES=0x18, CHAR_RETREAT=0x168, HLMT_VARIANTS=0xC4,
                   HLMT_VARIANT_ES=0x6C, HLMT_VARIANT_OBJECTS=0x30, MODE_NODE_ES=0x70, MARKER_ES=0x30),
}
# what bind() resets when it switches back to a game whose LAYOUTS entry leaves a key out
_DEFAULTS = dict(WEAP_MODEL=0x34, GEN_PROPS_ES=0xE0, JM_MODES=0x5C, JM_MODE_ES=0x28,
                 JM_CLASS_SUB=0x4, JM_CLASS_ES=0x1C, JM_TYPE_SUB=0x4, JM_TYPE_ES=0x34,
                 JM_SET_SUB=None, JM_SET_ES=0, JM_ACT_SUB=0x4, JM_ACT_ES=0x8, JM_WL=0x8C,
                 SP_ES=0x90, CELL_ES=0x84, CHAR_ROOT=0x1F8, CHAR_VARIANT_ES=0x14,
                 HLMT_VARIANTS=0x64, HLMT_VARIANT_ES=0x48, HLMT_VARIANT_OBJECTS=None,
                 SP_CELL=0x10, SP_CHAR=0x32, SP_WEAP=0x34, SP_VARIANT=0x44,
                 CELL_COUNT=0x10, CELL_CHARS=0x14, CELL_WEAPS=0x20, CELL_ARR_ES=0x10, CELL_IDX=0xC,
                 CELL_CHANCE=0xE, DUAL_BITS=3 << 16, CHAR_RETREAT=0x150, MODE_NODE_ES=0x60, MARKER_ES=0x24)
#: games whose squads are cells (_arm_cells)
CELL_GAMES = ('Halo 3: ODST', 'Halo Reach', 'Halo 4')
#: games that take shieldless clones only from other missions' characters, never an unused palette
#: one (a script may still place it), and whose Jackal spawn points name no shieldless variant
SPARE_LOOSE_GAMES = ('Halo Reach', 'Halo 4')
#: games whose gate reads only the graphs some model names (hlmt Animation tagRef offset)
MODEL_GRAPHS_ONLY = ('Halo 4',)
#: games where a weapon type without an idle takes its actions from the mode's class 'any'
ACTION_ANY_GAMES = ('Halo 4',)
#: games whose spawn points with a character and weapon -1 (the default) are armed too
SP_DEFAULT_GAMES = ('Halo 4',)
#: games whose pose donors go in TEACH_DONORS order (Halo 4 boot 3: the Focus Rifle port, first by
#: path, gave Grunts a sniper's aim -- the taught DMR / SAW pointed up when firing)
POSE_PREFER_GAMES = ('Halo 4',)
HLMT_ANIMATION = 0x20
#: ODST's own story characters (squad mates, Dare, the Superintendent's avatars) are never armed
NEVER_WORDS = {'Halo 3: ODST': ('odst', 'dare', 'vergil', 'buck', 'dutch', 'mickey', 'romeo'),
               # Noble Team, Halsey, Keyes and the scripted heroes keep their own weapons
               'Halo Reach': ('spartan', 'noble', 'jorge', 'kat', 'carter', 'emile', 'jun',
                              'halsey', 'keyes', 'holland', 'hero', 'story', 'bob'),
               # Halo 4: Cortana, the scientists / civilians, the named crew, the Spartans and the
               # Composer's scripted sticky-detonator Marine keep their own weapons
               'Halo 4': ('cortana', 'scientist', 'civilian', 'tillson', 'lasky', 'palmer', 'del_rio',
                          'didact', 'librarian', 'spartan', 'masterchief', 'sticky', 'cinematic')}
#: Reach's Skirmishers are Jackals by folder and graph but their own enemy type in halo.json.
#: The table lives in enemy_count now, shared with the species ladder (review U5 part 3, SK1).
import enemy_count as _enemy_count
NAME_TYPES = _enemy_count.NAME_TYPES
#: graph folders per species where they differ from ENEMY_CHARS (Reach's AI Elites animate
#: through objects/characters/elite_ai, the 'elite' graph is the players')
GRAPH_FOLDERS = {'Halo Reach': {'Elite': ('elite_ai',), 'Skirmisher': ('jackal',)},
                 'Halo 4': {'Elite': ('storm_elite_ai',)}}
#: per game: the character folders of each enemy type where they differ from ENEMY_CHARS (Halo 4:
#: storm_*; Crawlers / Watchers / Hunters hold no hand weapon)
ENEMY_CHARS_BY_GAME = {'Halo 4': {'Grunt': ('storm_grunt',), 'Jackal': ('storm_jackal',),
                                  'Elite': ('storm_elite',), 'Knight': ('storm_knight',),
                                  'Marine': ('storm_marine',)}}
_ENEMY_CHARS_BASE = None


def bind(game, m=None, hp=None):
    """Point the module at `game`'s layout (Halo 3 or ODST). With the map: the 'dual' class id."""
    global GAME, FIRING_BLOCKS, DUAL_CLASS, ENEMY_CHARS, GRIP_BIPEDS, _ENEMY_CHARS_BASE
    GAME = game
    globals().update(_DEFAULTS)
    globals().update(LAYOUTS[game])
    globals()['REPOSE'] = REPOSE_BY_GAME.get(game, {})
    # no class-'any' rescue in Reach or Halo 4 (Halo 4 engine test: type-less weapons came out unarmed)
    globals()['CLASS_ANY'] = game not in ('Halo Reach', 'Halo 4')
    if _ENEMY_CHARS_BASE is None:
        _ENEMY_CHARS_BASE = (dict(ENEMY_CHARS), dict(GRIP_BIPEDS))
    ENEMY_CHARS = dict(_ENEMY_CHARS_BASE[0], **ENEMY_CHARS_BY_GAME.get(game, {}))
    GRIP_BIPEDS = dict(_ENEMY_CHARS_BASE[1], **GRIP_BIPEDS_BY_GAME.get(game, {}))
    FIRING_BLOCKS = ((GEN_PROPS, GEN_PROPS_ES, 0x10), (GEN_FPP, 0x1C, 0xC))
    if m is not None:
        DUAL_CLASS = find_sid(m, hp, 'dual') or (0x1F4 if game == 'Halo 3' else DUAL_CLASS)


def enemy_of(char_path):
    """The enemy type a character tag belongs to, or None (objects / characters / <folder> / ai)."""
    if not char_path:
        return None
    parts = char_path.lower().split(BS)
    if len(parts) < 3 or parts[-1] in NEVER \
            or any(w in parts[-1] for w in NEVER_WORDS.get(GAME, ())):
        return None
    for word, kind in NAME_TYPES.get(GAME, ()):
        if parts[-1].startswith(word):
            return kind
    return next((e for e, fs in ENEMY_CHARS.items() if parts[2] in fs), None)


def graph_folders(enemy):
    return GRAPH_FOLDERS.get(GAME, {}).get(enemy) or ENEMY_CHARS.get(enemy, ())


def _draw(salt, addr):
    return int(hashlib.sha256(('%s|%d' % (salt, addr)).encode()).hexdigest()[:8], 16) / 2.0 ** 32


def _pick(shares, x):
    total = sum(shares.values())
    if total <= 0:
        return None
    scale = 1.0 / total if total > 1.0 else 1.0
    acc = 0.0
    for w, s in sorted(shares.items()):
        acc += s * scale
        if x < acc:
            return w
    return None


def _i16(m, o):
    return struct.unpack_from('<h', m.data, o)[0]


def _leaf(path):
    """A tag's basename as the name tables use it: Halo 4's 'storm_' prefix dropped (no earlier
    game names a tag storm_*), so EXCLUDED / NOT_TAUGHT / TEACH_DONORS / GRIP_FIX ... serve all."""
    b = (path or '').lower().rsplit(BS, 1)[-1]
    return b[6:] if b.startswith('storm_') else b


def _name(m, hp, sid):
    try:
        return (m.resolve_stringid(sid) or '').lower()
    except Exception:
        return ''


# ----------------------------------------------------------------------------- the gate
class Graphs:
    """Every species graph of the map as {mode id: {class id: {type id: set(action ids)}}} plus
    its Weapon List, and the raw ids of 'any', 'combat', 'idle' -- the gate's names."""

    def __init__(self, m, hp):
        self.m, self.hp = m, hp
        self.by_folder = {}
        self.any = self.combat = self.idle = None
        used = None
        if GAME in MODEL_GRAPHS_ONLY:
            # (Halo 4, 2026-11-20) each species has numbered sibling graphs (storm_jackal1 / 25 / ...,
            # full Modes copies with 0-7 animations) that no model names: only the graphs a model's
            # Animation field (hlmt +0x20) points at are the species' own
            used = {(hp._tag_name_by_id(m, m.u32(hb + HLMT_ANIMATION + 0xC)) or '').lower()
                    for _hp, hb in m.find_tags('hlmt', '*')}
        for p, b in m.find_tags('jmad', '*'):
            lo = p.lower()
            parts = lo.split(BS)
            if len(parts) < 3 or parts[0] != 'objects' or parts[1] != 'characters':
                continue
            if any(x in lo for x in ('cinematics', 'lipsync', BS + 'fp')):
                continue
            if used is not None and lo not in used:
                continue
            g = self._read(b)
            if g['modes']:
                self.by_folder.setdefault(parts[2], []).append((p, g))

    def _read(self, b):
        m = self.m
        modes, where = {}, {}
        for md in m.follow_all(b, [JM_MODES], [JM_MODE_ES], 'all'):
            ml = m.u32(md)
            self._learn(ml)
            cls = modes.setdefault(ml, {})
            for c in m.follow_all(md, [JM_CLASS_SUB], [JM_CLASS_ES], 'all'):
                cl = m.u32(c)
                self._learn(cl)
                tys = cls.setdefault(cl, {})
                where[(ml, cl)] = c
                for t in m.follow_all(c, [JM_TYPE_SUB], [JM_TYPE_ES], 'all'):
                    tl = m.u32(t)
                    where[(ml, cl, tl)] = t
                    self._learn(tl)
                    holders = [t] if JM_SET_SUB is None else \
                        m.follow_all(t, [JM_SET_SUB], [JM_SET_ES], 'all')    # Reach: every set
                    acts = set(m.u32(a) for h in holders
                               for a in m.follow_all(h, [JM_ACT_SUB], [JM_ACT_ES], 'all'))
                    if self.idle is None:
                        for a in acts:
                            self._learn(a)
                    tys[tl] = acts
        wl = {m.u32(e): m.u32(e + 4) for e in m.follow_all(b, [JM_WL], [JM_WL_ES], 'all')}
        return {'modes': modes, 'wl': wl, 'base': b, 'where': where}

    def _learn(self, sid):
        if None not in (self.any, self.combat, self.idle):
            return
        n = _name(self.m, self.hp, sid)
        if n == 'any' and self.any is None:
            self.any = sid
        elif n == 'combat' and self.combat is None:
            self.combat = sid
        elif n == 'idle' and self.idle is None:
            self.idle = sid

    def holds(self, g, wclass, wname):
        """sapien's lookup: mode 'combat' then 'any', class (Weapon List re-class by name) then
        'any', type = the weapon's name then 'any'; an 'idle' action in any of them."""
        cl = wclass
        ov = g['wl'].get(wname)
        if ov is not None and ov != self.any and wclass != DUAL_CLASS:
            cl = ov
        for mo in (self.combat, self.any):
            M = g['modes'].get(mo)
            if not M:
                continue
            for c in (cl, self.any) if CLASS_ANY else (cl,):
                C = M.get(c)
                if not C:
                    continue
                for t in (wname, self.any):
                    T = C.get(t)
                    if T and self.idle in T:
                        return True
                    if T is not None and t == wname and GAME in ACTION_ANY_GAMES:
                        # (Halo 4) Knights hold their rifles through TYPES (frr, smg, rl ...) with no
                        # idle of their own: the actions come from the mode's class 'any' -- a TYPE
                        # NAMED for the weapon must exist (Grunt + DMR: none -> unarmed, engine test
                        # 2026-11-19; boot 3, 2026-11-21: Plasma Turret Knights reached through the
                        # class's 'any' type kept their vanilla weapons, the Fuel Rod with its own
                        # type copy was held)
                        A = (M.get(self.any) or {}).get(self.any)
                        if A and self.idle in A:
                            return True
        return False

    def allows(self, enemy, wclass, wname):
        """Every graph of the enemy type's folders holds the weapon (no graph = refuse).

        `denied` -- {(enemy, weapon name id)}, set by arm() once teaching is over -- are the
        pairs the pass did NOT hand out although the tables may hold the class: a weapon whose
        GRIP MARKER the map had no room for is in the graph's bytes all the same. Without this
        such a weapon still reached the species through a mixed fire-team or cell, held
        without its grip (review R4a FA11, the third case)."""
        if (enemy, wname) in getattr(self, 'denied', ()):
            return False
        found = False
        for folder in graph_folders(enemy):
            for _p, g in self.by_folder.get(folder, ()):
                found = True
                if not self.holds(g, wclass, wname):
                    return False
        return found


def weapon_info(m, weapon):
    t = dict(m.find_tags('weap', weapon)).get(weapon)
    if t is None:
        return None
    return {'class': m.u32(t + WEAP_CLASS), 'name': m.u32(t + WEAP_NAME),
            'dual': bool(m.u32(t + WEAP_FLAGS) & DUAL_BITS)}


def two_handed(m, hp, info):
    return bool(info) and not info['dual'] and _name(m, hp, info['class']) not in PISTOL_NAMES


#: Grunts fire a two-handed weapon at this share of its rate (the user's rule: Halo 1 2026-10-08,
#: Halo 2 2026-10-20; "For Halo 3, ODST, Reach and Halo 4 the armed half rule hasn't reached
#: those games yet, but we can apply it now", 2026-12-23)
GRUNT_TWO_HANDED_RATE = 0.5
CHAR_PARENT, CHAR_UNIT = 0x4 + 0xC, 0x14 + 0xC     # char Parent Character / Unit: the datum of the reference


def grunt_half(m, hp, info):
    """Grunts fire a two-handed weapon at HALF rate -- except heavy support (class 'missile':
    the fuel rod, the rocket launcher), as in Halo 2 (h2_enemy_weapons.grunt_half)."""
    return two_handed(m, hp, info) and _name(m, hp, info['class']) != 'missile'


def has_firing(m, hp, weapon):
    """ai / generic carries Weapons Properties AND a Firing Pattern Properties entry for it."""
    g = dict(m.find_tags('char', 'ai' + BS + 'generic')).get('ai' + BS + 'generic')
    if g is None:
        return None
    want = weapon.lower()

    def any_entry(off, es, at):
        for e in m.follow_all(g, [off], [es], 'all'):
            if (hp._tag_name_by_id(m, m.u32(e + at)) or '').lower() == want:
                return True
        return False
    # element sizes / weapon datum offsets as ai_firing_profile reads them (Halo 3)
    return any_entry(GEN_PROPS, GEN_PROPS_ES, 0x10) and any_entry(GEN_FPP, 0x1C, 0xC)


#: games where a species character with its OWN firing rows gets ai/generic's row for a handed
#: weapon its list lacks (Reach boot 2: Jackals -- the only species with own Weapons Properties,
#: Focus / Needle Rifle, Needler, Plasma Pistol -- held the DMR and did not attack; Grunts /
#: Troopers with no own rows fire everything)
#: Elites (own rows: grenade / rocket launcher) fire an Assault Rifle fine, so a per-weapon fallback
#: works -- an experiment, limited to the Jackal graph's species
SPECIES_FIRING = {'Halo Reach': ('Jackal', 'Skirmisher'),
                  # Halo 4: storm_jackal lists its own rows (beam rifle, carbine, needler, plasma pistol)
                  'Halo 4': ('Jackal',)}
#: THE JACKAL CROUCH RULE from Halo 3 on (user, 2026-12-23, and again 2026-12-29: "If Halo 2
#: is the only one who does it we only apply it to H2 for 2 handed and for the later games
#: when they wield one handed weapons instead." -- "This is the correct rule."; review N15).
#: A Jackal an Armed card hands a ONE-HANDED weapon keeps his shield (jackal_shield) and
#: crouches behind it to shoot, as Bungie's own shielded Jackals do: 'Must Crouch To Shoot',
#: bit 1 of the Weapons Flags -- the first u32 of a Weapons Properties element. The Jackal
#: characters' own rows carry it as shipped for the Plasma Pistol (every game), the Carbine
#: (Halo 3) and the Needler (Reach, Halo 4); ai/generic's rows for the one-handed weapons do
#: not, and those are what an armed Jackal fires by. So the flag goes into a row of the
#: Jackal's OWN -- the copy of generic's aim row that species_firing appends. Generic's row
#: stays as it is (every species reads it), and so does a row a Jackal character owns as
#: shipped. One-handed is the pass's own test (two_handed), the one that decides the shield:
#: every Jackal who keeps the shield crouches. Skirmishers carry none and are not named.
MUST_CROUCH = 1 << 1
CROUCH_SPECIES = ('Jackal',)
#: games where species_firing gives a crouch species that AIM row alone, for a one-handed
#: weapon alone. In Halo 3 and ODST an armed Jackal fires by ai/generic's rows and gets none
#: of his own (SPECIES_FIRING is Reach's and Halo 4's), so the flag had no row to sit in: on
#: generic's every species would crouch. The firing row stays generic's there, and a
#: two-handed weapon gets no row, both as before.
CROUCH_ROW_GAMES = ('Halo 3', 'Halo 3: ODST')


def row_species():
    """The enemy types species_firing may give a row of their own in this game."""
    full = tuple(SPECIES_FIRING.get(GAME, ()))
    return full + tuple(e for e in (CROUCH_SPECIES if GAME in CROUCH_ROW_GAMES else ())
                        if e not in full)


def _species_firing_plan(m, hp, pairs, stand_in=None):
    """What species_firing appends, WORKED OUT apart from its writes: yields (character, its
    tag base, (block offset, element size, weapon datum offset), [(weapon, ai/generic's
    row, crouch)]) for every block of a species character that is non-empty and lacks one
    of the weapons. A generator: each step is worked out on the map as the steps before
    left it, exactly as the pass did when the two were one loop (two tag paths can be one
    data). Shared with own_row_sources, which asks without writing (review N13).

    Which blocks: both -- the aim row and the firing row -- for a species of SPECIES_FIRING;
    the aim row alone, and only for a one-handed weapon, for a crouch species in a game of
    CROUCH_ROW_GAMES (review N15). `crouch`: the aim row copied for this weapon takes
    'Must Crouch To Shoot' (a crouch species, a one-handed weapon); it says nothing on a
    firing row.

    In a game of CROUCH_ROW_GAMES the copy is made only where the character would read
    ai/generic's row: one that has a character of ITS OWN TYPE above it with a row for the
    weapon reads that row already and keeps it (ODST's jackal_sniper_far holds a Beam Rifle
    row of its own and none for the Plasma Pistol; the Jackal two above it owns one as
    shipped, with the Jackals' own numbers and the crouch flag -- a copy of generic's would
    have taken both from him). Reach and Halo 4 are left as they were: there every
    character with rows of its own gets generic's.

    `stand_in`: {weapon path: donor path}, lower case, for own_row_sources alone -- a weapon
    without firing data that borrow_firing gives its donor's rows BEFORE species_firing
    runs; asked before that has happened, generic's row for the donor stands in for it."""
    full = SPECIES_FIRING.get(GAME, ())
    aim_only = CROUCH_SPECIES if GAME in CROUCH_ROW_GAMES else ()
    hands = {}                          # weapon path (lower case): held in one hand

    def crouches(enemy, w):
        if enemy not in CROUCH_SPECIES:
            return False
        if w.lower() not in hands:
            info = weapon_info(m, w)
            hands[w.lower()] = info is not None and not two_handed(m, hp, info)
        return hands[w.lower()]

    jobs = []                           # (enemy, weapon, crouch, the blocks it gets a row in)
    for e, w in pairs:
        if e in full:
            jobs.append((e, w.lower(), crouches(e, w), FIRING_BLOCKS))
        elif e in aim_only and crouches(e, w):
            jobs.append((e, w.lower(), True, FIRING_BLOCKS[:1]))
    if not jobs:
        return
    gen = dict(m.find_tags('char', 'ai' + BS + 'generic')).get('ai' + BS + 'generic')
    if gen is None:
        return
    base = hp._scnr_base(m)
    pal = [hp._tag_name_by_id(m, m.u32(e + CPAL_ID)) for e in m.follow_all(base, [CPAL], [CPAL_ES], 'all')]
    want, lone = {}, set()              # character: {block: {weapon: crouch}}; the aim-only jobs
    for enemy, w, crouch, blocks in jobs:
        for c in pal:
            if c and enemy_of(c) == enemy:
                for blk in blocks:
                    want.setdefault(c, {}).setdefault(blk, {})[w] = crouch
                if len(blocks) < len(FIRING_BLOCKS):
                    lone.add((c, w))

    def kin_row(c, w):
        """A character of `c`'s own type above it owns a row for the weapon."""
        off, es, at = FIRING_BLOCKS[0]
        kind, seen, cur = enemy_of(c), {c}, dict(m.find_tags('char', c)).get(c)
        while cur is not None and len(seen) < 9:
            ident = m.u32(cur + CHAR_PARENT)
            pn = hp._tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None
            if not pn or pn in seen or enemy_of(pn) != kind:
                return False
            seen.add(pn)
            cur = dict(m.find_tags('char', pn)).get(pn)
            if cur is None:
                return False
            if any((hp._tag_name_by_id(m, m.u32(e + at)) or '').lower() == w
                   for e in m.follow_all(cur, [off], [es], 'all')):
                return True
        return False

    # settled on the map as it is, before this plan's first write: the row a step gives the
    # Jackal must not count as one above the Jackal Major, whose turn comes after it
    kin = {(c, w) for c, w in lone if kin_row(c, w)}
    for c, per in sorted(want.items()):
        cb = dict(m.find_tags('char', c)).get(c)
        if cb is None:
            continue
        for blk in FIRING_BLOCKS:
            ws = per.get(blk)
            if not ws:
                continue
            off, es, at = blk
            els = m.follow_all(cb, [off], [es], 'all')
            if not els:
                continue                     # an empty block inherits the parent's rows whole
            have = {(hp._tag_name_by_id(m, m.u32(e + at)) or '').lower() for e in els}
            add = []
            for g in m.follow_all(gen, [off], [es], 'all'):
                gn = (hp._tag_name_by_id(m, m.u32(g + at)) or '').lower()
                for nm in [gn] + sorted(w for w, d in (stand_in or {}).items() if d == gn):
                    if nm in ws and nm not in have:
                        have.add(nm)
                        if (c, nm) in kin:
                            continue         # reads a row of its own type already
                        add.append((nm, g, ws[nm]))
            if add:
                yield c, cb, blk, add


def species_firing(m, hp, pairs):
    """`pairs` = [(enemy, weapon path)]: every palette character of the species whose Weapons
    Properties / Firing Pattern Properties are non-empty and lack the weapon gets ai/generic's
    row for it (blocks relocated sorted-free: appended, as borrow_firing does). WHICH rows is
    _species_firing_plan's answer; this writes them. Result rows.

    A FIRING row is copied WITH its patterns (review N13). A copied row alone goes on
    pointing at ai/generic's pattern elements: the species' row and generic's were one set
    of numbers, and a card that stepped the Jackal's row -- its Halo 4 Target Tracking and
    Target Leading cards did, after an Armed pick -- stepped every character that fires
    the weapon by generic's row. The Grunts' half-rate row always had its own copy
    (grunt_rates); now this one has. The space is asked for in ONE request with the row
    block, so a refusal leaves nothing half-written.

    An AIM row copied for a weapon the species crouches to shoot (the plan's `crouch`: a
    Jackal, a one-handed weapon) takes 'Must Crouch To Shoot' -- THE JACKAL CROUCH RULE
    above (review N15). In Halo 3 and ODST that row is all a Jackal gets, and a refusal
    there costs the crouch alone: he goes on firing by ai/generic's row."""
    import weapon_rate
    rows = []
    p_off, p_es = weapon_rate.LAYOUT[GAME]['patterns']
    for c, cb, (off, es, at), add in _species_firing_plan(m, hp, pairs):
        aim = off == FIRING_BLOCKS[0][0]
        extra = bytearray()
        for _gn, g, crouch in add:
            el = bytearray(m.data[g:g + es])
            if aim and crouch:
                struct.pack_into('<I', el, 0, struct.unpack_from('<I', el, 0)[0] | MUST_CROUCH)
            extra += el
        added = [gn.rsplit(BS, 1)[-1] + (' (crouches to shoot)' if aim and crouch else '')
                 for gn, _g, crouch in add]
        pats = []                           # per appended row: its pattern elements, or b''
        if off == FIRING_BLOCKS[1][0]:
            for _gn, g, _crouch in add:
                els = m.follow_all(g, [p_off], [p_es], 'all')
                pats.append(b''.join(bytes(m.data[e:e + p_es]) for e in els))
        blk = cb + off
        n = max(0, m.i32(blk))
        got = hp._h3_reserve(m, [n * es + len(extra)] + [len(p) for p in pats if p])
        if not got:
            rows.append({'tag': 'char ' + c.rsplit(BS, 1)[-1], 'field': 'firing rows (+0x%X)' % off,
                         'ok': False, 'reason': "%s for ai/generic's rows (%s): %s"
                         % (NO_ROOM, ', '.join(added),
                            "these Jackals fire it by ai/generic's row and do not crouch"
                            if GAME in CROUCH_ROW_GAMES else
                            'the species may hold the weapon without firing it')})
            continue
        old = hp._block_base(m, blk)
        m.data[got[0]:got[0] + n * es] = m.data[old:old + n * es]
        m.data[got[0] + n * es:got[0] + n * es + len(extra)] = extra
        spots = iter(got[1:])
        for i, p in enumerate(pats):
            if not p:
                continue
            spot = next(spots)
            m.data[spot:spot + len(p)] = p
            struct.pack_into('<iI', m.data, got[0] + (n + i) * es + p_off,
                             len(p) // p_es, m.off2data(spot))
        struct.pack_into('<iI', m.data, blk, n + len(extra) // es, m.off2data(got[0]))
        rows.append({'tag': 'char ' + c.rsplit(BS, 1)[-1], 'field': 'firing rows (+0x%X)' % off,
                     'ok': True, 'new': "ai/generic's " + ', '.join(added)})
    return rows


def borrow_firing(m, hp, weapons):
    """Give each of `weapons` (tag paths) without firing data its FIRING_DONORS donor's rows:
    every character whose Weapons Properties / Firing Pattern Properties lists the donor and
    not the weapon gets a copy of the donor's row naming the weapon (sub-blocks shared, the
    block relocated into partition slack as hunter_drop grows blocks). Returns result rows."""
    rows, want = [], {}
    for w in weapons:
        base = _leaf(w)
        donor = FIRING_DONORS.get(base)
        if not donor or has_firing(m, hp, w) is not False:
            continue
        # the donor's own path: the weapon whose basename is the donor's, from the tag list
        dtag = next((p for p, _b in m.find_tags('weap', '*') if _leaf(p) == donor), None)
        datum = hp._h3_tag_datum(m, 'weap', w)
        if dtag is None or datum is None:
            rows.append({'tag': 'char ai' + BS + 'generic', 'field': 'firing data: ' + base,
                         'ok': False, 'reason': 'donor %s or the weapon not in this map' % donor})
            continue
        want[base] = (dtag.lower(), datum, donor)
    if not want:
        return rows
    for p, b in m.find_tags('char', '*'):
        for off, es, at in FIRING_BLOCKS:
            elems = m.follow_all(b, [off], [es], 'all')
            if not elems:
                continue
            names = [(hp._tag_name_by_id(m, m.u32(e + at)) or '').lower() for e in elems]
            extra = bytearray()
            added = []
            for base, (dtag, datum, donor) in sorted(want.items()):
                if dtag not in names or any(_leaf(n) == base for n in names):
                    continue
                e = elems[names.index(dtag)]
                row = bytearray(m.data[e:e + es])
                struct.pack_into('<I', row, at, datum)
                extra += row
                added.append('%s <- %s' % (base, donor))
            if not extra:
                continue
            blk = b + off
            n = max(0, m.i32(blk))
            got = hp._h3_reserve(m, [n * es + len(extra)])
            if not got:
                rows.append({'tag': 'char ' + p, 'field': 'firing data', 'ok': False,
                             'reason': '%s to grow the block (%s)' % (NO_ROOM, ', '.join(added))})
                continue
            dst, old = got[0], hp._block_base(m, blk)
            m.data[dst:dst + n * es] = m.data[old:old + n * es]
            m.data[dst + n * es:dst + n * es + len(extra)] = extra
            struct.pack_into('<i', m.data, blk, n + len(extra) // es)
            struct.pack_into('<I', m.data, blk + 4, m.off2data(dst))
            rows.append({'tag': 'char ' + p, 'field': 'firing data (+0x%X)' % off, 'ok': True,
                         'new': ', '.join(added)})
    return rows


def _grunt_rate_plan(m, hp, weapons, stand_in=None):
    """The half rate WORKED OUT, apart from its writes: (grunts, subject, said, tags,
    jobs_for) -- the Grunt characters in the pass's order, the weapons it halves
    (grunt_half), the per-weapon record its result rows are made from, the character tags,
    and jobs_for(character, written): the rows the pass would write on that character,
    [(weapon, its own row or None, the row read, n patterns, the new pattern bytes, the
    rates before, the rates after)]. `written`: the rows already given their patterns (two
    tag paths, one data).

    One computation for grunt_rates, which writes it, and own_row_sources, which only asks
    whether there is anything to write (review N12). `stand_in`: {weapon path: donor path},
    lower case -- a weapon without firing data that borrow_firing gives its donor's rows
    BEFORE grunt_rates runs; asked before that has happened, the donor's row stands in."""
    import weapon_rate
    off, es, at = FIRING_BLOCKS[1]
    p_off, p_es = weapon_rate.LAYOUT[GAME]['patterns']
    tags = dict(m.find_tags('char', '*'))
    gen = tags.get('ai' + BS + 'generic')
    owners = {}
    for n, b in tags.items():
        owners.setdefault(b, []).append(n)
    grunts = sorted(n for n in tags if enemy_of(n) == 'Grunt'
                    and all(enemy_of(o) == 'Grunt' for o in owners[tags[n]]))
    subject = [w for w in weapons if grunt_half(m, hp, weapon_info(m, w))]
    said = {w: {'done': [], 'lost': [], 'change': None, 'own': None} for w in subject}

    def chain(name):                    # the character, then the characters it inherits from
        out = []
        while name and name not in out and len(out) < 8:
            out.append(name)
            ident = m.u32(tags[name] + CHAR_PARENT)
            name = hp._tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None
            if name not in tags:
                break
        return out

    def row_of(base, want):
        names = (want,) + ((stand_in[want],) if stand_in and stand_in.get(want) else ())
        elems = m.follow_all(base, [off], [es], 'all')
        for wn in names:
            for e in elems:
                if (hp._tag_name_by_id(m, m.u32(e + at)) or '').lower() == wn:
                    return e
        return None

    def jobs_for(c, written):
        base = tags[c]
        line = chain(c)
        heads = not any(enemy_of(a) == 'Grunt' for a in line[1:]) \
            and m.u32(base + CHAR_UNIT) != 0xFFFFFFFF
        jobs = []                       # (weapon, its own row or None, the row read, new patterns)
        for w in subject:
            want = w.lower()
            has = row_of(base, want)
            if (has is None and not heads) or has in written:
                continue
            src = has
            if src is None:
                src = next((r for r in (row_of(tags[a], want) for a in line[1:]) if r is not None),
                           None)
            if src is None and gen is not None:
                src = row_of(gen, want)
            pats = m.follow_all(src, [p_off], [p_es], 'all') if src is not None else []
            if not pats:
                continue                # no firing data for it anywhere: nothing to halve
            new, was, now = bytearray(), [], []
            for p in pats:
                e = bytearray(m.data[p:p + p_es])
                r = struct.unpack_from('<f', e, 0)[0]
                if r:
                    half = r * GRUNT_TWO_HANDED_RATE
                else:
                    if said[w]['own'] is None:
                        said[w]['own'] = weapon_rate.own_rate(m, GAME, w)[0] or 0.0
                    half = said[w]['own'] * GRUNT_TWO_HANDED_RATE
                struct.pack_into('<f', e, 0, half)
                was.append(r)
                now.append(half)
                new += e
            if not any(now):            # the held trigger of a weapon without a rate, on every element
                said[w]['change'] = said[w]['change'] or (was, None)
                continue
            jobs.append((w, has, src, len(pats), bytes(new), was, now))
        return jobs
    return grunts, subject, said, tags, jobs_for


def grunt_rates(m, hp, weapons):
    """THE GRUNT HALF RATE for the weapons (tag paths) handed to Grunts: the Grunts fire each
    two-handed one, heavy support excepted, at half the rate its firing row asks for.

    From Halo 3 on a character's firing data is resolved PER WEAPON up its parent chain and
    ends at ai\\generic: the stock Grunts hold no row but the Ultra's Plasma Pistol (Halo 3,
    ODST) and the Reach Grunt's Fuel Rod Gun, and fire everything else by generic's row. So
    the half does not go to generic (every species reads it) and not to every Grunt either:
    the Grunt character with no Grunt above it gets ONE row of its own for the weapon and
    the ranks below inherit it; a Grunt that already owns a row for the weapon has that row
    halved. The row is the one the character would have read (its own, else the nearest
    above, else generic's), with a PRIVATE copy of its Firing Patterns -- a copied row shares
    its sub-blocks, and halving those in place would halve generic's. Each pattern element
    (one per difficulty) gets half its Rate Of Fire; an element at 0 is the held trigger,
    the weapon's own cadence, and gets half of that (weapon_rate.own_rate -- the same
    number the card step uses); where the weapon has no rate of its own (a charge weapon)
    the 0 stays.

    Left alone: a Grunt path with no unit -- the maps carry empty characters that nobody
    spawns (Reach's grunt_aggressive / _defensive / _kamikaze, Halo 4's storm_grunt_m10),
    and the map builder stores identical tags once, so several of them are ONE tag data
    with elite_berserk or storm_jackal_m40: a row written there would be every sharer's.

    The space comes from halo_patch._h3_reserve, which hands out the ends of the data
    partitions and may refuse. One request per character, for all its weapons, so that no
    half-grown block is left behind: when it is refused nothing is written for that
    character, its Grunts fire those weapons at the full rate, and the rows say so.
    Result rows."""
    import weapon_rate
    rows = []
    off, es, at = FIRING_BLOCKS[1]
    p_off, p_es = weapon_rate.LAYOUT[GAME]['patterns']
    grunts, subject, said, tags, jobs_for = _grunt_rate_plan(m, hp, weapons)
    if not grunts or not subject:
        return rows

    def show(vals):
        return ' / '.join('%g' % round(v, 3) for v in vals)

    written = set()                     # rows this pass has given their patterns (two paths, one data)
    for c in grunts:
        base = tags[c]
        jobs = jobs_for(c, written)
        if not jobs:
            continue
        n = max(0, m.i32(base + off))
        fresh = [j for j in jobs if j[1] is None]
        got = hp._h3_reserve(m, ([(n + len(fresh)) * es] if fresh else []) + [len(j[4]) for j in jobs])
        if not got:
            for j in jobs:
                said[j[0]]['lost'].append(c)
            continue
        spots = dict(zip([j[0] for j in jobs], got[1:] if fresh else got))
        for w, has, src, k, new, was, now in jobs:
            m.data[spots[w]:spots[w] + len(new)] = new
            if has is not None:         # its own row: the patterns alone change
                struct.pack_into('<iI', m.data, has + p_off, k, m.off2data(spots[w]))
                written.add(has)
        if fresh:                       # the block with the new rows behind the character's own
            if n:
                old = hp._block_base(m, base + off)
                m.data[got[0]:got[0] + n * es] = m.data[old:old + n * es]
            for i, (w, has, src, k, new, was, now) in enumerate(fresh):
                row = bytearray(m.data[src:src + es])
                struct.pack_into('<iI', row, p_off, k, m.off2data(spots[w]))
                dst = got[0] + (n + i) * es
                m.data[dst:dst + es] = row
                written.add(dst)
            struct.pack_into('<iI', m.data, base + off, n + len(fresh), m.off2data(got[0]))
        for w, has, src, k, new, was, now in jobs:
            said[w]['done'].append(c)
            said[w]['change'] = (was, now)
    for w in subject:
        d = said[w]
        label = 'Grunt half rate: ' + w.split(BS)[-1]
        if d['done']:
            was, now = d['change']
            rows.append({'tag': 'char grunt', 'field': label, 'ok': True, 'old': show(was),
                         'new': '%s on %s%s' % (
                             show(now), ', '.join(_leaf(c) for c in d['done']),
                             ' (0 = the held trigger: half the weapon\'s own %g)' % d['own']
                             if d['own'] and not all(was) else '')})
        elif d['change'] and not d['lost']:
            rows.append({'tag': 'char grunt', 'field': label, 'ok': True, 'skip': True,
                         'reason': 'its row holds 0 and the weapon has no rate of its own '
                         '(a charge weapon): left as it is'})
        if d['lost']:
            rows.append({'tag': 'char grunt', 'field': label, 'ok': False,
                         'reason': '%s for the row of %s: those Grunts fire it at the full rate'
                         % (NO_ROOM, ', '.join(_leaf(c) for c in d['lost']))})
    return rows


#: the two blocks an Armed card may give a character a row in, by the name the plugins and the
#: cards call them (FIRING_BLOCKS holds their offsets in the same order)
ROW_BLOCKS = ('Weapons Properties', 'Firing Pattern Properties')


def own_row_sources(m, hp, game):
    """{enemy: {weapon tag path (lower case): {block name: the row an Armed card copies}}}:
    for every weapon of this level's weapon palette that an Armed card gives an enemy type
    a row OF ITS OWN for, the row of the map that copy is made from, by block (ROW_BLOCKS:
    'Weapons Properties' = the aim row, 'Firing Pattern Properties' = the firing row).
    Reads only.

    For the cards that are offered only where they find a row to change (halo.json
    "requires_own_row"; review N12 and N13; the user, 2026-12-29: "Not strictly behind
    armed picks, but needs to find at least one Grunt that is moved.", "Same treatment
    for Armed Jackals."). A character with no row for a weapon fires it by ai\\generic's,
    which the General cards own; a species card reaches only rows on the species' own
    characters. halo_patch.own_rows_view reads the numbers on these source rows to say
    whether a card would move anything on the copy.

    Grunt: the firing row grunt_rates gives them at half rate -- asked of the pass's own
    computation (_grunt_rate_plan), for every palette weapon the Armed cards hand Grunts:
    not one they keep out (EXCLUDED), not a melee weapon (NOT_TAUGHT: only Elites and
    Brutes are handed those). A weapon whose firing data borrow_firing supplies first is
    asked with its donor standing in. A row a Grunt owns as shipped is in the answer too
    where the pass halves it.

    The species species_firing serves (row_species): for Reach's Jackals and Skirmishers
    and Halo 4's Jackals ai\\generic's aim row and firing row for the weapon, each where a
    character of the species holds rows of that kind and none for the weapon; for the
    Jackals of Halo 3 and ODST the aim row alone, for a one-handed weapon alone (the row
    the crouch rule needs, review N15). The pass's own plan (_species_firing_plan)."""
    bind(game if game in LAYOUTS else 'Halo 3', m, hp)
    base = hp._scnr_base(m)
    cand, stand_in = [], {}
    for e in m.follow_all(base, [WPAL], [WPAL_ES], 'all'):
        w = hp._tag_name_by_id(m, m.u32(e + WPAL_ID))
        leaf = _leaf(w) if w else None
        if not w or leaf in EXCLUDED or leaf in EXCLUDED_BY_GAME.get(GAME, ()) \
                or leaf in NOT_TAUGHT or w in cand:
            continue
        cand.append(w)
        donor = FIRING_DONORS.get(leaf)
        if donor and has_firing(m, hp, w) is False:
            dtag = next((p for p, _b in m.find_tags('weap', '*') if _leaf(p) == donor), None)
            if dtag is not None:
                stand_in[w.lower()] = dtag.lower()
    out = {}
    grunts, _subject, _said, tags, jobs_for = _grunt_rate_plan(m, hp, cand, stand_in)
    seen = set()
    for c in grunts:
        if tags[c] in seen:             # two tag paths, one data: asked once
            continue
        seen.add(tags[c])
        for j in jobs_for(c, set()):
            out.setdefault('Grunt', {}).setdefault(j[0].lower(), {}).setdefault(ROW_BLOCKS[1], j[2])
    offs = [blk[0] for blk in FIRING_BLOCKS]
    for enemy in row_species():
        for _c, _cb, (off, _es, _at), add in _species_firing_plan(
                m, hp, [(enemy, w) for w in cand], stand_in):
            for gn, g, _crouch in add:
                out.setdefault(enemy, {}).setdefault(gn, {}).setdefault(ROW_BLOCKS[offs.index(off)], g)
    return out


def _kind(m, hp, info):
    """'pistol' (Plasma Pistol's class), 'rifle' (Assault Rifle's) or 'heavy' (anything else:
    missile, support, turret classes)."""
    def cls(base):
        t = next((p for p, _b in m.find_tags('weap', '*') if _leaf(p) == base), None)
        wi = weapon_info(m, t) if t else None
        return wi['class'] if wi else None
    c = info['class']
    if c == cls('plasma_pistol'):
        return 'pistol'
    if c == cls('assault_rifle'):
        return 'rifle'
    return 'heavy'


def _eff_class(graphs, g, info):
    ov = g['wl'].get(info['name'])
    return ov if ov is not None and ov != graphs.any and info['class'] != DUAL_CLASS else info['class']


def _named_type_class(graphs, gs, info):
    """[(graph, class)] when EVERY graph animates the weapon under its own NAME (a type labelled
    with the weapon's name, an 'idle' among its actions) in the combat mode of some class --
    Bungie's own animations reached by a Weapon List row alone -- else None."""
    out = []
    for g in gs:
        M = g['modes'].get(graphs.combat) or {}
        cl = next((c for c, tys in M.items() if graphs.idle in tys.get(info['name'], ())), None)
        if cl is None:
            return None
        out.append((g, cl))
    return out


def _pose_plan(m, graphs, gs, info, donors):
    """THE POSE (boot 4, 2026-11-04: turrets and the Brute Shot held through the Rocket Launcher's
    class pointed at the sky -- a weapon's grip is built for its OWN class's pose). A donor of the
    weapon's own native class that every graph holds lends its pose: per graph the weapon is
    re-classed to the donor's class (Weapon List, if it differs) and, where that class has no
    'any' type, gets a TYPE of its own: a copy of the donor's type entry (label = the weapon's
    name; the game's own Grunt Plasma Cannon / Machine Gun Turret entries share their animation
    pointers the same way). Returns (donor info, [(graph, class, [(mode, donor type addr)])]) or
    None."""
    for dname, di in donors:
        if di['class'] != info['class'] or di['name'] == info['name']:
            continue
        if not all(graphs.holds(g, di['class'], di['name']) for g in gs):
            continue
        plan = []
        for g in gs:
            cl = _eff_class(graphs, g, di)
            copies = []
            for mo in (graphs.combat, graphs.any):
                C = g['modes'].get(mo, {}).get(cl)
                if C and graphs.any not in C and di['name'] in C and info['name'] not in C:
                    copies.append((mo, g['where'][(mo, cl, di['name'])]))
            plan.append((g, cl, copies))
        return dname, plan
    return None


def _grow_sorted(m, hp, blk, es, new):
    """Rewrite the block at `blk` with `new` {label: element bytes} merged in, sorted by the
    leading u32 label (the game binary-searches these blocks). Returns False without slack."""
    n = max(0, m.i32(blk))
    old = hp._block_base(m, blk) if n else None
    els = {m.u32(old + i * es): bytes(m.data[old + i * es:old + (i + 1) * es]) for i in range(n)}
    els.update(new)
    data = b''.join(v for _k, v in sorted(els.items()))
    got = hp._h3_reserve(m, [len(data)])
    if not got:
        return False
    m.data[got[0]:got[0] + len(data)] = data
    struct.pack_into('<i', m.data, blk, len(els))
    struct.pack_into('<I', m.data, blk + 4, m.off2data(got[0]))
    return True


# ----------------------------------------------------------------------------- grips
#: (boot 5, 2026-11-05) weapons whose model is NOT built for the borrowed pose: held at their origin
#: they point skyward / roll (Marine Brute Shot, Grunt turrets, Jackal turrets + Brute Shot). They
#: get a GRIP MARKER for the species instead (GRIP_NAME, the name the species' biped looks for).
GRIP_FIX = ('brute_shot', 'missile_pod', 'machinegun_turret', 'plasma_cannon', 'flamethrower',
            'plasma_turret')                         # Reach's plasma cannon
#: the species whose own turret pose holds GRIP_FIX weapons fine (boot 5: Marine turrets in the
#: Marine flamethrower pose): they keep the pose step
POSE_OK = ('Marine',)
#: NATIVE pairs taught anyway (boot 7: the Grunt's own turret pose holds the Machine Gun Turret
#: pointing up): rocket pose + body-frame grip like the taught turrets
REPOSE_BY_GAME = {'Halo 3': {'Grunt': ('machinegun_turret', 'plasma_cannon')},
                  'Halo 3: ODST': {'Grunt': ('machinegun_turret', 'plasma_cannon')},
                  # Halo 4 boot 5 (2026-11-22): Elites point the Machine Gun Turret up even at idle
                  'Halo 4': {'Elite': ('machinegun_turret', 'plasma_turret')}}
REPOSE = REPOSE_BY_GAME['Halo 3']                   # bind() points it at the game's
GRIP_NAME = {'Grunt': 'right_hand_grunt', 'Jackal': 'left_hand_jackal', 'Marine': 'right_hand_marine',
             'Bugger': 'right_hand_jackal'}
#: the biped(s) per species whose Preferred Gun Node (+0x1A4) must name GRIP_NAME
GRIP_BIPEDS = {'Grunt': ('grunt',), 'Jackal': ('jackal',), 'Marine': ('marine', 'marine_female'),
               'Bugger': ('bugger',), 'Skirmisher': ('jackal',)}      # Reach: the Jackal biped
BIPD_PREFERRED = 0x1A4
#: per game: the biped names per species (Halo 4: storm_*)
GRIP_BIPEDS_BY_GAME = {'Halo 4': {'Grunt': ('storm_grunt',), 'Jackal': ('storm_jackal',),
                                  'Marine': ('storm_marine', 'storm_marine_female'),
                                  'Elite': ('storm_elite_ai',), 'Knight': ('storm_knight',)}}
#: the off-hand (IK) markers compared, most specific first (then any 'left_hand*')
OFFHAND = {'Marine': ('left_hand_marine', 'left_hand'), 'Grunt': ('left_hand',),
           'Jackal': ('left_hand',), 'Bugger': ('left_hand',), 'Skirmisher': ('left_hand',)}
MODE_NODES, MODE_NODE_ES, MODE_GROUPS, MODE_GROUP_ES, MARKER_ES = 0x30, 0x60, 0x3C, 0x10, 0x24


def _qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def _qconj(q):
    return (-q[0], -q[1], -q[2], q[3])


def _qrot(q, v):
    x, y, z, _w = _qmul(_qmul(q, (v[0], v[1], v[2], 0.0)), _qconj(q))
    return (x, y, z)


def _compose(a, b):
    """a after b as rigid transforms (t, q): point_parent = a(b(point))."""
    (ta, qa), (tb, qb) = a, b
    r = _qrot(qa, tb)
    return ((ta[0] + r[0], ta[1] + r[1], ta[2] + r[2]), _qmul(qa, qb))


def _inverse(a):
    t, q = a
    qi = _qconj(q)
    r = _qrot(qi, t)
    return ((-r[0], -r[1], -r[2]), qi)


def _norm(q):
    n = sum(x * x for x in q) ** 0.5 or 1.0
    return tuple(x / n for x in q)


def _render_model(m, hp, weapon):
    w = dict(m.find_tags('weap', weapon)).get(weapon)
    if w is None:
        return None
    hl = hp._tag_name_by_id(m, m.u32(w + WEAP_MODEL + 0xC))
    h = dict(m.find_tags('hlmt', hl)).get(hl) if hl else None
    mn = hp._tag_name_by_id(m, m.u32(h + 0xC)) if h is not None else None
    return dict(m.find_tags('mode', mn)).get(mn) if mn else None


def _marker(m, hp, mode, names, fallback=True):
    """(transform in node-0 space, marker element) of the first marker group in `names` (then
    any 'left_hand*'), or None."""
    groups = {_name(m, hp, m.u32(g)): g
              for g in m.follow_all(mode, [MODE_GROUPS], [MODE_GROUP_ES], 'all')}
    pick = next((groups[n] for n in names if n in groups), None)
    if pick is None and fallback:
        pick = next((g for n, g in sorted(groups.items()) if n.startswith('left_hand')), None)
    mk = m.follow_all(pick, [4], [MARKER_ES], 'all') if pick is not None else []
    if not mk:
        return None
    e = mk[0]
    tr = (struct.unpack_from('<3f', m.data, e + 4), _norm(struct.unpack_from('<4f', m.data, e + 0x10)))
    nodes = m.follow_all(mode, [MODE_NODES], [MODE_NODE_ES], 'all')
    ni, hops = m.data[e + 2], 0
    while 0 < ni < len(nodes) and hops < 32:          # up the parent chain to node 0
        nd = nodes[ni]
        tr = _compose((struct.unpack_from('<3f', m.data, nd + 0xC),
                       _norm(struct.unpack_from('<4f', m.data, nd + 0x18))), tr)
        ni = struct.unpack_from('<h', m.data, nd + 4)[0]
        hops += 1
    return tr, e


#: (boot 6, 2026-11-05) how a species' grip is computed: 'offhand' = the weapon's off-hand marker
#: where the donor's sits (Marines: confirmed); the rest 'body' -- Grunts came out diagonal and
#: Jackals sideways with 'offhand' (Jackals hold the gun in the other hand, the Rocket Launcher
#: has no plain left_hand marker for Grunts)
#: (ODST boot 1, 2026-11-07) per GAME: ODST Marines floated the Brute Shot in front of their hands
#: with 'offhand' (ODST's Rocket Launcher puts its Marine off-hand elsewhere) -> 'body' there
GRIP_STYLE = {'Halo 3': {'Marine': 'offhand'}}
#: the root-rotation difference (degrees) above which a weapon taught through a SAME-CLASS pose
#: still gets a grip (ODST boot 1: the Plasma Cannon pointed up in the Marine flamethrower pose,
#: its root is rotated ~95 deg where the flamethrower's is ~50; the Machine Gun Turret matches it)
POSE_GRIP_DEG = 10.0


def _body_frame(m, hp, mode):
    """The frame a rifle-like hold needs, in node-0 space: these weapons' ROOT nodes are rotated
    against the object origin (turrets pitched ~50 deg, Plasma Cannon ~95, Brute Shot / Missile Pod
    on two axes) while every rifle's root is unrotated. The hand takes node 0's frame, or the
    'body' child's when there is one (the Brute Shot / Missile Pod body is rolled 90 deg: Bungie's
    right_hand_brute markers are exactly that rotation)."""
    nodes = m.follow_all(mode, [MODE_NODES], [MODE_NODE_ES], 'all')
    qb = (0.0, 0.0, 0.0, 1.0)
    for nd in nodes[1:]:
        if struct.unpack_from('<h', m.data, nd + 4)[0] == 0 and _name(m, hp, m.u32(nd)) == 'body':
            qb = _norm(struct.unpack_from('<4f', m.data, nd + 0x18))
            break
    # (boot 7) then turned toward the MUZZLE with the smallest rotation: the Plasma Cannon's
    # primary_trigger sits at -X, so its body frame alone held it backwards
    trig = _marker(m, hp, mode, ('primary_trigger',), fallback=False)
    if trig is not None:
        d = _qrot(_qconj(qb), _qrot(trig[0][1], (1.0, 0.0, 0.0)))
        qb = _qmul(qb, _turn_x_to(d))
    return ((0.0, 0.0, 0.0), _norm(qb))


def _turn_x_to(d):
    """The smallest rotation taking +X to the direction d (180 deg about Z when d is -X)."""
    n = sum(x * x for x in d) ** 0.5 or 1.0
    d = tuple(x / n for x in d)
    if d[0] > 0.9999:
        return (0.0, 0.0, 0.0, 1.0)
    if d[0] < -0.9999:
        return (0.0, 0.0, 1.0, 0.0)
    ax = (0.0, -d[2], d[1])                       # (1,0,0) x d
    return _norm((ax[0], ax[1], ax[2], 1.0 + d[0]))


def _root(m, mode):
    """Node 0's default transform (t, q): where the model's root sits against the object origin."""
    nodes = m.follow_all(mode, [MODE_NODES], [MODE_NODE_ES], 'all')
    if not nodes:
        return ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0))
    return (struct.unpack_from('<3f', m.data, nodes[0] + 0xC),
            _norm(struct.unpack_from('<4f', m.data, nodes[0] + 0x18)))


def _angle(qa, qb):
    import math
    d = abs(sum(a * b for a, b in zip(_norm(qa), _norm(qb))))
    return math.degrees(2 * math.acos(min(1.0, d)))


def _turret_donor(m, md):
    """True when the donor's root is rotated against its origin (a turret: the Marine flamethrower
    pose), False for every rifle and the Rocket Launcher (unrotated roots)."""
    return _angle(_root(m, md)[1], (0.0, 0.0, 0.0, 1.0)) >= 1.0


#: (Reach boot 1, 2026-11-09) species whose weapons need their own hand markers: a Jackal
#: handed a DMR / Rocket Launcher twisted its off-hand behind its body -- its native rifles
#: (Focus Rifle, Needle Rifle) carry right_hand_jackal + left_hand_jackal, the rest neither
MARKER_SPECIES = {'Halo Reach': ('Jackal', 'Skirmisher')}


def species_markers(m, hp, enemy, weapon):
    """Copy the species' own hand markers (its biped's Preferred Gun Node and its left twin) onto
    `weapon` where it lacks them: on a reference weapon carrying both the generic marker
    (right_hand / left_hand) and the species' one, the offset between the two (in node-0 space)
    is measured and put on the weapon's own generic marker. Returns result rows."""
    rows = []
    folders = GRIP_BIPEDS.get(enemy) or GRIP_BIPEDS.get('Jackal')
    pref = None
    for p, b in m.find_tags('bipd', '*'):
        if p.lower().rsplit(BS, 1)[-1] in folders:
            pref = _name(m, hp, m.u32(b + BIPD_PREFERRED)) or pref
    if not pref or not pref.startswith('right_hand_'):
        return rows
    mt = _render_model(m, hp, weapon)
    info = weapon_info(m, weapon)
    if mt is None or not two_handed(m, hp, info):
        return rows                         # pistols: the stock one-handed holds are fine
    refs = getattr(m, '_species_marker_refs', None)
    if refs is None:
        # Bungie's own pairs, read BEFORE this pass adds any (an added pair is no reference)
        refs = []
        for rp_, _rb in m.find_tags('weap', '*'):
            rm = _render_model(m, hp, rp_)
            if rm is not None:
                names = {_name(m, hp, m.u32(g)) for g in m.follow_all(rm, [MODE_GROUPS], [MODE_GROUP_ES], 'all')}
                refs.append((rp_, rm, names, (weapon_info(m, rp_) or {}).get('class')))
        try:
            m._species_marker_refs = refs
        except AttributeError:
            pass
    have = {_name(m, hp, m.u32(g)) for g in m.follow_all(mt, [MODE_GROUPS], [MODE_GROUP_ES], 'all')}
    for name, generic in ((pref, 'right_hand'), (pref.replace('right_hand', 'left_hand', 1), 'left_hand')):
        if name in have or generic not in have:
            continue
        sid = find_sid(m, hp, name)
        gen_t = _marker(m, hp, mt, (generic,), fallback=False)
        ref = None
        cands = [r for r in refs if r[1] != mt and name in r[2] and generic in r[2]]
        cands.sort(key=lambda r: r[3] != (info or {}).get('class'))      # same class first
        for rp_, rm, _n, _c in cands:
            a = _marker(m, hp, rm, (generic,), fallback=False)
            b2 = _marker(m, hp, rm, (name,), fallback=False)
            if a is not None and b2 is not None:
                ref = (a[0], b2[0], rp_)
                break
        if sid is None or gen_t is None or ref is None:
            continue
        t, q = _compose(gen_t[0], _compose(_inverse(ref[0]), ref[1]))
        mk = bytearray(m.data[gen_t[1]:gen_t[1] + MARKER_ES])
        mk[2] = 0
        struct.pack_into('<3f', mk, 4, *t)
        struct.pack_into('<4f', mk, 0x10, *_norm(q))
        field = '%s: %s' % (weapon.rsplit(BS, 1)[-1], name)
        got = hp._h3_reserve(m, [MARKER_ES])
        grp = bytearray(MODE_GROUP_ES)
        if got:
            m.data[got[0]:got[0] + MARKER_ES] = mk
            struct.pack_into('<IiI', grp, 0, sid, 1, m.off2data(got[0]))
        if got and _grow_sorted(m, hp, mt + MODE_GROUPS, MODE_GROUP_ES, {sid: bytes(grp)}):
            have.add(name)
            rows.append({'tag': 'mode ' + enemy, 'field': field,
                         'ok': True, 'new': 'from its %s, offset as on the %s'
                         % (generic, ref[2].rsplit(BS, 1)[-1])})
        else:
            # a refused reservation is SAID (review U8, item E5): the weapon keeps its generic marker
            rows.append({'tag': 'mode ' + enemy, 'field': field, 'ok': False,
                         'reason': '%s for the hand marker: held by the generic %s' % (NO_ROOM, generic)})
    return rows


def _sid_range(m):
    """One past the highest set-0 string id of this map (review U6, S1: Reach and Halo 4 ids
    run past 0xFFFF -- 0x1AED0 on Infinity -- so a walk to 0x10000 could miss a name)."""
    f = getattr(m, 'stringid_range', None)
    return f() if f else 0x10000


def find_sid(m, hp, text):
    for i in range(1, _sid_range(m)):
        if _name(m, hp, i) == text:
            return i
    return None


#: (Reach 2026-11-09) grip names to try where the species' biped names none, per game; a name
#: another species' biped already looks for is skipped (Reach Jackals use right_hand_jackal)
GRIP_NAMES_BY_GAME = {'Halo Reach': {'Bugger': ('right_hand_bugger', 'right_hand_grunt',
                                                'right_hand_engineer', 'right_hand_skirmisher')}}


def grip_name(m, hp, enemy):
    """The grip marker name for `enemy`: its biped's own Preferred Gun Node when it names one
    (Reach Grunts: right_hand, a marker Bungie put on weapons), else GRIP_NAME / the per-game
    candidates, never a name another species' biped looks for."""
    taken, own = set(), None
    for p, b in m.find_tags('bipd', '*'):
        v = m.u32(b + BIPD_PREFERRED)
        n = _name(m, hp, v) if v else ''
        if p.lower().rsplit(BS, 1)[-1] in GRIP_BIPEDS.get(enemy, ()):
            own = own or n
        elif n:
            taken.add(n)
    if own:
        return own
    for n in GRIP_NAMES_BY_GAME.get(GAME, {}).get(enemy, ()) + (GRIP_NAME.get(enemy),):
        if n and n not in taken and find_sid(m, hp, n) is not None:
            return n
    return None


#: the reason of a row whose block the map had no room for (halo_patch._h3_reserve answered None)
NO_ROOM = 'no free space in the map'


def grip(m, hp, enemy, weapon, donor, style=None, replace=False):
    """The grip marker GRIP_NAME[enemy] on `weapon`'s render model, placed so the weapon's
    off-hand marker lands where the `donor`'s does in the hand (the donor is held at its origin):
    M = L_weapon * inverse(L_donor). The species' biped is pointed at that marker name (only
    weapons carrying it are affected). Returns a result row."""
    name = grip_name(m, hp, enemy)
    row = {'tag': 'mode ' + enemy, 'field': 'grip: ' + weapon.rsplit(BS, 1)[-1], 'ok': False}
    sid = find_sid(m, hp, name) if name else None
    mt, md = _render_model(m, hp, weapon), _render_model(m, hp, donor)
    if sid is None or mt is None or md is None:
        return dict(row, reason='no %s id / render model in this map' % name)
    if not replace and any(m.u32(g) == sid for g in m.follow_all(mt, [MODE_GROUPS], [MODE_GROUP_ES], 'all')):
        # Bungie's own grip for this species (Reach): keep it -- unless the pair is RE-POSED (its own
        # marker belongs to the native pose being replaced: Halo 4 Elite turrets)
        return dict(row, ok=True, new='keeps its own %s marker' % name)
    off = OFFHAND.get(enemy, ('left_hand',))
    lt, ld = _marker(m, hp, mt, off), _marker(m, hp, md, off)
    if lt is None or ld is None:
        return dict(row, reason='no off-hand marker on the weapon or the donor')
    style = style or GRIP_STYLE.get(GAME, {}).get(enemy, 'body')
    if style == 'offhand':
        t, q = _compose(lt[0], _inverse(ld[0]))
        how = 'aligned to the %s off-hand' % donor.rsplit(BS, 1)[-1]
    else:
        # the weapon's body frame where the donor's sits in the hand: M = B_w * inverse(F_donor)
        fd = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0))
        if _turret_donor(m, md):
            # a turret-pose donor (the Marine flamethrower pose, ODST boots 2-4): the body frame
            # UNPITCHED -- the flamethrower's ~50 deg root pitch aimed the Plasma Cannon at the
            # sky, inverted at the ground; the hand of that pose is already level for a turret --
            # at the weapon's OWN root position (the flamethrower's floated it ~30 cm forward)
            fd = (_root(m, mt)[0], (0.0, 0.0, 0.0, 1.0))
        t, q = _compose(_body_frame(m, hp, mt), _inverse(fd))
        how = 'on the body frame, as the %s sits' % donor.rsplit(BS, 1)[-1]
    mk = bytearray(m.data[lt[1]:lt[1] + MARKER_ES])
    mk[2] = 0
    struct.pack_into('<3f', mk, 4, *t)
    struct.pack_into('<4f', mk, 0x10, *_norm(q))
    struct.pack_into('<f', mk, 0x20, 1.0)
    got = hp._h3_reserve(m, [MARKER_ES])
    if not got:
        return dict(row, reason=NO_ROOM)
    m.data[got[0]:got[0] + MARKER_ES] = mk
    grp = bytearray(MODE_GROUP_ES)
    struct.pack_into('<IiI', grp, 0, sid, 1, m.off2data(got[0]))
    if not _grow_sorted(m, hp, mt + MODE_GROUPS, MODE_GROUP_ES, {sid: bytes(grp)}):
        return dict(row, reason=NO_ROOM)
    for p, b in m.find_tags('bipd', '*'):
        if p.lower().rsplit(BS, 1)[-1] in GRIP_BIPEDS.get(enemy, ()):
            struct.pack_into('<I', m.data, b + BIPD_PREFERRED, sid)
    return dict(row, ok=True, new='%s %s' % (name, how))


def teach(m, hp, graphs, wanted, lost=None):
    """TEACHING (user 2026-11-03): `wanted` = {enemy: [weapon path]} the gate refused. Each weapon
    gets a Weapon List row (its NAME -> a donor weapon's class, TEACH_DONORS by kind) in every
    graph of the species, where that class has an 'any' type with an 'idle' action -- the same
    lookup the gate replays, so the unit holds it with the donor's animations. NOT_TAUGHT are
    never taught. Rows go in once per graph (block relocated into partition slack). Returns
    (taught {enemy: set(weapon)}, rows).

    A WRITE THE MAP HAS NO ROOM FOR IS CARRIED BACK (review U8, item E5): the teaching is planned
    first and written at the end, and a pair whose Weapon List row, animation type or grip marker
    was refused is taken out of `taught` again -- its "taught" row becomes a failed row naming
    species and weapon, and `lost` (a dict, if given) gets {(enemy, weapon): what was refused} so
    the caller can say why it is not handed out. It used to stay taught and was handed to units
    whose graph lacks the class: they spawn unarmed. The tables in `graphs` are put back as
    well, per refused block write (the comment at the undo below; review R4a FA11)."""
    adds, taught, rows, types, grips = {}, {}, [], {}, []
    needs, said_rows = {}, {}            # (enemy, weapon) -> the block writes it rests on / its row
    # What the PLANNING put into the graphs' tables in memory, per block write, with the value
    # each entry had before: a refused write is undone from here (below), so that
    # Graphs.allows answers for the patched bytes everywhere (review R4a FA11).
    was_wl, was_type = {}, {}            # id(g) -> {name: old class or _GONE}; cls_el -> [(dict, name, old)]
    _GONE = object()

    def need(enemy, w, key):
        needs.setdefault((enemy, w), set()).add(key)

    def put_wl(enemy, w, g, name, cl):
        """A Weapon List row of graph `g`: weapon name -> class, in the table and in the plan."""
        was_wl.setdefault(id(g), {}).setdefault(name, g['wl'].get(name, _GONE))
        g['wl'][name] = cl
        adds.setdefault(id(g), (g, {}))[1][name] = cl
        need(enemy, w, ('wl', id(g)))

    def put_type(enemy, w, g, mo, cl, name, src):
        """An animation type for the weapon under (mode, class) of graph `g`, copied from the
        type element at `src`: in the table and in the plan."""
        el = bytearray(m.data[src:src + JM_TYPE_ES])
        struct.pack_into('<I', el, 0, name)
        cls_el = g['where'][(mo, cl)]
        types.setdefault(cls_el, {})[name] = bytes(el)
        need(enemy, w, ('type', cls_el))
        table = g['modes'][mo][cl]
        was_type.setdefault(cls_el, []).append((table, name, table.get(name, _GONE)))
        table[name] = set(table[m.u32(src)])

    def said(enemy, w, row):
        said_rows[(enemy, w)] = row
        rows.append(row)
    tags = {p.lower(): p for p, _b in m.find_tags('weap', '*')}
    by_base = {}
    for p in sorted(tags):
        by_base.setdefault(_leaf(p), p)
    for enemy, ws in wanted.items():
        gs = [g for f in graph_folders(enemy) for _p, g in graphs.by_folder.get(f, ())]
        if not gs:
            continue
        mine = {t.lower() for t in ws}
        donors = [(_leaf(p), weapon_info(m, tags[p])) for p in sorted(tags)
                  if p not in mine and _leaf(p) not in NOT_TAUGHT
                  and p.startswith('objects' + BS + 'weapons' + BS)
                  # a mounted turret's weapon is held in a SEATED gunner pose, no carry pose
                  and not any(x in p.rsplit(BS, 1)[-1] for x in ('integrated', 'undeployed'))]
        donors = [(d, i) for d, i in donors if i]
        for w in ws:
            base = _leaf(w)
            info = weapon_info(m, tags.get(w.lower(), w))
            if base in NOT_TAUGHT or not info:
                continue
            # a REPOSE pair (native, badly posed) never takes its own named animations
            named = None if base in REPOSE.get(enemy, ()) else _named_type_class(graphs, gs, info)
            if named:
                for g, cl in named:
                    put_wl(enemy, w, g, info['name'], cl)
                if all(graphs.holds(g, info['class'], info['name']) for g, _c in named):
                    taught.setdefault(enemy, set()).add(w)
                    said(enemy, w, {'tag': 'jmad ' + enemy, 'field': 'taught: ' + base, 'ok': True,
                                 'new': "through the graph's own '%s' animations (%d graphs)"
                                 % (base, len(gs))})
                    continue
            ordered = donors
            if GAME in POSE_PREFER_GAMES:
                pref = list(TEACH_DONORS[_kind(m, hp, info)])
                ordered = sorted(donors, key=lambda d: pref.index(d[0]) if d[0] in pref else len(pref))
            pose = None if base in GRIP_FIX and enemy not in POSE_OK else \
                _pose_plan(m, graphs, gs, info, ordered)
            if pose:
                dname, plan = pose
                for g, cl, copies in plan:
                    if cl != info['class']:
                        put_wl(enemy, w, g, info['name'], cl)
                    for mo, src in copies:
                        put_type(enemy, w, g, mo, cl, info['name'], src)
                if all(graphs.holds(g, info['class'], info['name']) for g, _c, _x in plan):
                    taught.setdefault(enemy, set()).add(w)
                    said(enemy, w, {'tag': 'jmad ' + enemy, 'field': 'taught: ' + base, 'ok': True,
                                 'new': 'in the %s pose (%d graphs)' % (dname, len(gs))})
                    dp = by_base.get(dname)
                    mt = _render_model(m, hp, tags.get(w.lower(), w))
                    md = _render_model(m, hp, tags[dp]) if dp else None
                    if base in GRIP_FIX and mt is not None and md is not None and _angle(
                            _root(m, mt)[1], _root(m, md)[1]) > POSE_GRIP_DEG:
                        grips.append((enemy, tags.get(w.lower(), w), dp, 'body', w))
                    continue
            for d in TEACH_DONORS[_kind(m, hp, info)]:
                dp = by_base.get(d)
                if dp == w.lower() or dp in {t.lower() for t in taught.get(enemy, ())}:
                    continue                 # a donor taught here itself: name its own donor
                di = weapon_info(m, tags[dp]) if dp else None
                if not di or not all(graphs.holds(g, di['class'], di['name']) for g in gs):
                    continue
                plan = []
                for g in gs:
                    ov = g['wl'].get(di['name'])
                    cl = ov if ov is not None and ov != graphs.any and di['class'] != DUAL_CLASS else di['class']
                    trial = dict(g, wl=dict(g['wl']))
                    trial['wl'][info['name']] = cl
                    if not graphs.holds(trial, info['class'], info['name']):
                        break
                    plan.append((g, cl))
                else:
                    for g, cl in plan:
                        put_wl(enemy, w, g, info['name'], cl)
                    taught.setdefault(enemy, set()).add(w)
                    said(enemy, w, {'tag': 'jmad ' + enemy, 'field': 'taught: ' + base, 'ok': True,
                                 'new': 'held as the %s (%d graphs)' % (d, len(gs))})
                    if base in GRIP_FIX:
                        grips.append((enemy, tags.get(w.lower(), w), dp,
                                      'repose' if base in REPOSE.get(enemy, ()) else None, w))
                    break
            if w in taught.get(enemy, ()) or base not in GRIP_FIX or GAME not in POSE_PREFER_GAMES:
                continue
            # (Halo 4 boot 3, 2026-11-21) a turret no Weapon List row can reach (Knights: a row
            # onto the class's 'any' type kept their vanilla weapon) takes the POSE route after all
            # -- its own type copied from a same-class donor, the Fuel Rod's route -- plus the grip
            # -- from a donor of ANY class (TEACH_DONORS order: the Rocket Launcher first), the
            # weapon re-classed to the donor's class by its Weapon List row
            # (the Knight rifle class HAS an 'any' type -- with no idle -- so _pose_plan's copy rule,
            # made for classes without one, would copy nothing: the donor's own type is copied
            # wherever the donor has one)
            pose = None
            for dn in TEACH_DONORS[_kind(m, hp, info)]:
                di = next((i for d, i in ordered if d == dn), None)
                if di is None or not all(graphs.holds(g, di['class'], di['name']) for g in gs):
                    continue
                plan = []
                for g in gs:
                    cl = _eff_class(graphs, g, di)
                    copies = [(mo, g['where'][(mo, cl, di['name'])]) for mo in (graphs.combat, graphs.any)
                              if di['name'] in (g['modes'].get(mo, {}).get(cl) or {})
                              and info['name'] not in g['modes'][mo][cl]]
                    plan.append((g, cl, copies))
                if all(c for _g, _cl, c in plan):
                    pose = (dn, plan)
                    break
            if not pose:
                continue
            dname, plan = pose
            for g, cl, copies in plan:
                if cl != info['class']:
                    put_wl(enemy, w, g, info['name'], cl)
                for mo, src in copies:
                    put_type(enemy, w, g, mo, cl, info['name'], src)
            if all(graphs.holds(g, info['class'], info['name']) for g, _c, _x in plan):
                taught.setdefault(enemy, set()).add(w)
                said(enemy, w, {'tag': 'jmad ' + enemy, 'field': 'taught: ' + base, 'ok': True,
                             'new': 'in the %s pose + grip (%d graphs)' % (dname, len(gs))})
                dp = by_base.get(dname)
                if dp:
                    grips.append((enemy, tags.get(w.lower(), w), dp, 'body', w))
    # SORTED (boot 3, 2026-11-04): every stock Weapon List is sorted by the weapon-name string
    # id and the game binary-searches it -- rows appended at the end were found only where the
    # search happened to land on them (Brute Shot yes, Rocket Launcher / turrets no). The whole
    # list is rewritten sorted.
    refused, gone = set(), {}
    for enemy, path, dp, style, w in grips:
        if style == 'repose':
            r = grip(m, hp, enemy, path, tags[dp], 'body', replace=True)
        else:
            r = grip(m, hp, enemy, path, tags[dp], style)
        rows.append(r)
        if not r.get('ok') and r.get('reason') == NO_ROOM:
            gone[(enemy, w)] = 'its grip marker'
    for cls_el, new in types.items():
        if not _grow_sorted(m, hp, cls_el + JM_TYPE_SUB, JM_TYPE_ES, new):
            refused.add(('type', cls_el))
    for g, new in adds.values():
        blk = g['base'] + JM_WL
        n = max(0, m.i32(blk))
        old = hp._block_base(m, blk) if n else None
        allrows = {m.u32(old + i * JM_WL_ES): m.u32(old + i * JM_WL_ES + 4) for i in range(n)}
        allrows.update(new)
        data = b''.join(struct.pack('<II', k, c) for k, c in sorted(allrows.items()))
        got = hp._h3_reserve(m, [len(data)])
        if not got:
            refused.add(('wl', id(g)))
            continue
        dst = got[0]
        m.data[dst:dst + len(data)] = data
        struct.pack_into('<i', m.data, blk, len(allrows))
        struct.pack_into('<I', m.data, blk + 4, m.off2data(dst))
    # THE TABLES GO BACK WHERE A WRITE WAS REFUSED, per refused key (review R4a FA11). The two
    # block writes are whole or not at all per KEY, not per pair: a graph's new Weapon List is
    # written in one piece from everything adds[id(g)] holds, a class element's new types in
    # one piece from types[cls_el]. So for a refused key every entry the planning put in for
    # it goes back to what it was, and the tables equal the patched bytes whatever species
    # share the graph. They used to keep the entries, and the two places that judge the
    # members of a MIXED group (the fire-teams' locations, the cells) asked those tables: a
    # weapon the level does not let a species hold reached it there, and it spawned unarmed.
    for kind, key in refused:
        if kind == 'wl':
            g = adds[key][0]
            for name, old in was_wl.get(key, {}).items():
                if old is _GONE:
                    g['wl'].pop(name, None)
                else:
                    g['wl'][name] = old
        else:
            for table, name, old in reversed(was_type.get(key, ())):
                if old is _GONE:
                    table.pop(name, None)
                else:
                    table[name] = old
    # the refusals, carried back to the pairs that rest on them (the docstring)
    for pair, keys in needs.items():
        hit = keys & refused
        if hit:
            gone.setdefault(pair, 'its Weapon List row' if any(k[0] == 'wl' for k in hit)
                            else 'its animation type')
    for (enemy, w), what in sorted(gone.items()):
        if w not in taught.get(enemy, ()):
            continue
        taught[enemy].discard(w)
        row = said_rows.get((enemy, w))
        if row is not None:
            row.pop('new', None)
            row.update(ok=False, reason='%s for %s: not taught' % (NO_ROOM, what))
        if lost is not None:
            lost[(enemy, w)] = what
    return taught, rows


def find_variant(m, hp, text):
    """The raw string id of `text` as used by a location's Actor Variant Name in THIS map (Halo 3
    string ids are read through resolve_stringid only), or None."""
    base = hp._scnr_base(m)
    for sq in m.follow_all(base, [SQUADS], [SQ_ES], 'all'):
        if GAME in CELL_GAMES:
            places = [(sp, SP_VARIANT) for sp in m.follow_all(sq, [SP], [SP_ES], 'all')]
        else:
            places = [(loc, LOC_VARIANT) for ft in m.follow_all(sq, [FT], [FT_ES], 'all')
                      for loc in m.follow_all(ft, [LOCS], [LOC_ES], 'all')]
        for loc, at in places:
            v = m.u32(loc + at)
            if v and v != 0xFFFFFFFF and _name(m, hp, v) == text:
                return v
    # no location uses it yet (010): Halo 3 string ids are plain indices (namespace 0), so
    # the first index that resolves to the text is its id
    for i in range(1, _sid_range(m)):
        if _name(m, hp, i) == text:
            return i
    return None


# ----------------------------------------------------------------------------- arming
def arm(m, hp, cards, salt=None):
    base = hp._scnr_base(m)
    wnames = [hp._tag_name_by_id(m, m.u32(e + WPAL_ID))
              for e in m.follow_all(base, [WPAL], [WPAL_ES], 'all')]
    widx = {(n or '').lower(): i for i, n in enumerate(wnames)}
    cpal = m.follow_all(base, [CPAL], [CPAL_ES], 'all')
    ids = [m.u32(e + CPAL_ID) for e in cpal]
    cnames = [hp._tag_name_by_id(m, i) if i != 0xFFFFFFFF else None for i in ids]
    friends, char_team = hp._player_friends(m, GAME, cnames, ids)
    friends = set(friends)
    salt = salt or hp.level_salt(m)
    graphs = Graphs(m, hp)
    rows, missing, refused, excluded = [], set(), {}, set()
    info = {}
    usable = {}                                  # enemy -> {weapon: share} it can hold
    for enemy, ws in (cards or {}).items():
        ok = {}
        for w, s in ws.items():
            lw = (w or '').lower()
            if not lw or s <= 0:
                continue
            if _leaf(lw) in EXCLUDED or _leaf(lw) in EXCLUDED_BY_GAME.get(GAME, ()):
                excluded.add(w)
                continue
            if lw not in widx:
                missing.add(w)
                continue
            if lw not in info:
                info[lw] = weapon_info(m, wnames[widx[lw]])
            wi = info[lw]
            if wi is None or not graphs.allows(enemy, wi['class'], wi['name']):
                refused.setdefault(enemy, set()).add(w)
            ok[lw] = s
        if ok:
            usable[enemy] = ok
    # TEACH what the gate refused (not the melee weapons), then drop what is still refused
    forced = {e: set(wnames[widx[w]] for w in ws if _leaf(w) in REPOSE.get(e, ()))
              for e, ws in usable.items()}
    lost = {}
    # SORTED (review U8, item E2): teach() reserves blocks and picks donors in the order of this
    # dict, and a set of strings iterates in the order of the PROCESS's hash seed -- six processes
    # made five different Halo 3 maps from one run, and two co-op partners must get the same bytes
    taught, trows = teach(m, hp, graphs, {e: sorted(refused.get(e, set()) | forced.get(e, set()))
                                          for e in sorted(set(refused) | set(forced))
                                          if refused.get(e) or forced.get(e)}, lost)
    rows += trows
    for enemy in list(refused):
        refused[enemy] -= taught.get(enemy, set())
        for w in refused[enemy]:
            usable.get(enemy, {}).pop(w.lower(), None)
        if not refused[enemy]:
            del refused[enemy]
        if enemy in usable and not usable[enemy]:
            del usable[enemy]
    # What stayed refused is not held by that species in a MIXED fire-team or cell either
    # (Graphs.allows, `denied`): teach() has put the tables back for a refused Weapon List row
    # or animation type, but a pair that lost only its grip marker is in the tables rightly --
    # the bytes hold its class -- and this list is the one thing that knows it. Only the
    # species the weapon was carded for are known here; a pair the species holds natively
    # (REPOSE) is not on it: its failed re-pose leaves it as the level ships it.
    graphs.denied = {(enemy, info[w.lower()]['name']) for enemy, ws in refused.items()
                     for w in ws if info.get(w.lower())}
    handed = sorted(set(wnames[widx[w]] for ok in usable.values() for w in ok))
    rows += borrow_firing(m, hp, handed)
    row_pairs = [(e, wnames[widx[w]]) for e, ws in usable.items() for w in ws]
    rows += species_firing(m, hp, row_pairs)
    late = set()                        # (enemy, weapon) handed by ANOTHER type's card, see below
    rows += grunt_rates(m, hp, [wnames[widx[w]] for w in sorted(usable.get('Grunt', {}))])
    for enemy in MARKER_SPECIES.get(GAME, ()):
        for w in sorted(usable.get(enemy, {})):
            rows += species_markers(m, hp, enemy, wnames[widx[w]])
    nofire = set(w for w in handed if has_firing(m, hp, w) is False)
    sid = find_variant(m, hp, 'shieldless')
    stats = {'shieldless': 0, 'reshielded': 0, 'no_variant': 0, 'kept_original': 0,
             'ft_jackals': 0}
    done = {}

    def jackal_shield(loc, w, at=LOC_VARIANT):
        if two_handed(m, hp, info.get(w)):
            if sid is None and GAME in SPARE_LOOSE_GAMES:
                # Reach has no 'shieldless' variant: the spawn point names none, so the cell's
                # (cloned, shieldless) character's own variant applies
                if m.u32(loc + at):
                    struct.pack_into('<I', m.data, loc + at, 0)
                    stats['shieldless'] += 1
            elif sid is None:
                stats['no_variant'] += 1
            elif m.u32(loc + at) != sid:
                struct.pack_into('<I', m.data, loc + at, sid)
                stats['shieldless'] += 1
        elif sid is not None and m.u32(loc + at) == sid:
            struct.pack_into('<I', m.data, loc + at, 0)
            stats['reshielded'] += 1

    def type_of(c):
        return enemy_of(cnames[c]) if c is not None and 0 <= c < len(cnames) else None

    def draw(enemy, team, addr):
        if enemy not in usable:
            return None
        if enemy in ALLY_TYPES and team not in friends:
            return None
        return _pick(usable[enemy], _draw(salt, addr))

    def count(enemy, w, n=1):
        by = done.setdefault(enemy, {})
        by[w] = by.get(w, 0) + n

    if GAME in CELL_GAMES:
        _arm_cells(m, hp, base, widx, info, graphs, type_of, draw, count, jackal_shield, char_team,
                   stats)
        # A SHIELDLESS CLONE IS ITS SOURCE CHARACTER (review U8, item E3). Its root was copied over
        # a spare character's tag and its blocks are the Jackal's own, shared by pointer -- but
        # every later step of the patch finds characters by tag PATH: Spawn Count stopped counting
        # the cloned Jackals (Tip of the Spear, Armed: DMR: 71 actors -> 28), and a card whose
        # pattern matches the SPARE's path wrote through the clone into the Jackal's blocks
        # (ODST's Human cards on civilian_police*). From here on the clone answers to the path of
        # the character it holds (Halo3Map.find_tags, `char_alias`). Set only now: _Shieldless
        # picks its spares by their own names while the pass runs.
        for clone, src in (stats.get('clones') or {}).items():
            if getattr(m, 'char_alias', None) is None:
                m.char_alias = {}
            m.char_alias[clone.lower()] = src
    for sq in m.follow_all(base, [SQUADS], [SQ_ES], 'all') if GAME == 'Halo 3' else ():
        squad_team = _i16(m, sq + SQ_TEAM)
        for ft in m.follow_all(sq, [FT], [FT_ES], 'all'):
            fc = _i16(m, ft + FT_CHAR)
            fenemy = type_of(fc)
            fteam = squad_team if squad_team > 0 else (char_team[fc] if 0 <= fc < len(char_team) else None)
            orig = _i16(m, ft + FT_WEAP)
            fw = draw(fenemy, fteam, ft + FT_WEAP)
            if fw is not None:
                struct.pack_into('<h', m.data, ft + FT_WEAP, widx[fw])
                struct.pack_into('<h', m.data, ft + FT_WEAP + 2, -1)
                count(fenemy, fw)
                if fenemy == 'Jackal':
                    stats['ft_jackals'] += 1
            for loc in m.follow_all(ft, [LOCS], [LOC_ES], 'all'):
                lc = _i16(m, loc + LOC_CHAR)
                c = lc if lc >= 0 else fc
                enemy = type_of(c)
                team = squad_team if squad_team > 0 else (char_team[c] if 0 <= c < len(char_team) else None)
                own = _i16(m, loc + LOC_WEAP)
                if own < 0:
                    # inherits the fire-team's weapon: fine for the fire-team's own species;
                    # another species that cannot hold the new one keeps the ORIGINAL weapon
                    if fw is None:
                        continue
                    wi = info.get(fw)
                    if enemy == fenemy:
                        if enemy == 'Jackal':
                            jackal_shield(loc, fw)
                        continue
                    if enemy and wi and graphs.allows(enemy, wi['class'], wi['name']):
                        count(enemy, fw)
                        late.add((enemy, wnames[widx[fw]]))
                        if enemy == 'Jackal':
                            jackal_shield(loc, fw)
                        continue
                    if orig >= 0:
                        struct.pack_into('<h', m.data, loc + LOC_WEAP, orig)
                        stats['kept_original'] += 1
                    continue
                w = draw(enemy, team, loc + LOC_WEAP)
                if w is None:
                    continue
                struct.pack_into('<h', m.data, loc + LOC_WEAP, widx[w])
                struct.pack_into('<h', m.data, loc + LOC_WEAP + 2, -1)
                count(enemy, w)
                if enemy == 'Jackal':
                    jackal_shield(loc, w)
    # A location of ANOTHER type in a fire-team takes the weapon the fire-team's own card drew
    # (Halo 3, The Storm: three Jackals stand in a Grunt fire-team). species_firing goes by
    # the cards' types and ran before anybody was armed, so such a unit had no row of its own
    # for the weapon -- and a Jackal no row for the crouch rule to sit in (review N15). Given
    # now, for what was really handed out. Halo 3 alone runs the loop above: its Jackals have
    # no shieldless clone that would have to share the grown block.
    late -= set(row_pairs)
    if late:
        rows += species_firing(m, hp, sorted(late))
    tag = 'scnr enemy weapons' + BS
    for enemy, ws in sorted(done.items()):
        for w, n in sorted(ws.items()):
            rows.append({'tag': tag + enemy, 'field': 'Armed: ' + w.split(BS)[-1], 'ok': True,
                         'new': '%d fire-teams / locations' % n})
    for enemy, ws in sorted(refused.items()):
        for w in sorted(ws):
            rows.append({'tag': tag + enemy, 'field': 'Armed: ' + w.split(BS)[-1], 'ok': True,
                         'skip': True, 'reason': ('melee weapons are not taught'
                                                  if _leaf(w) in NOT_TAUGHT
                                                  else 'the map has no room to teach it'
                                                  if (enemy, w) in lost
                                                  else 'no donor class fits its graphs')
                         + ' (it would spawn unarmed); not handed out'})
    for w in sorted(nofire):
        rows.append({'tag': tag.rstrip(BS), 'field': 'Armed: ' + w.split(BS)[-1], 'ok': True,
                     'reason': 'handed out, but ai\\generic has no firing data for it: the AI '
                     'may hold it without firing (first boot decides)'})
    for w in sorted(excluded):
        rows.append({'tag': tag.rstrip(BS), 'field': 'Armed: ' + w.split(BS)[-1], 'ok': True,
                     'skip': True, 'reason': 'kept out of this game\'s Armed cards (EXCLUDED)'})
    for w in sorted(missing):
        rows.append({'tag': tag.rstrip(BS), 'field': 'Armed: ' + w.split(BS)[-1], 'ok': True,
                     'skip': True, 'reason': "not in this level's weapon palette"})
    if stats.get('cells'):
        rows.append({'tag': tag.rstrip(BS), 'field': 'cells', 'ok': True,
                     'new': '%d cells armed: %d shared weapon arrays copied, %d empty ones given '
                     'an element; %d two-handed Jackal cells on shieldless clones'
                     % (stats['cells'], stats['unshared'], stats['filled'], stats.get('cloned', 0))})
        rows.extend(stats.get('clone_rows') or [])
    if stats.get('no_room'):
        rows.append({'tag': tag.rstrip(BS), 'field': 'cells', 'ok': False,
                     'reason': '%d cell(s) keep the weapon they had: %s for a weapon array of their '
                     'own' % (stats['no_room'], NO_ROOM)})
    if stats['shieldless'] or stats['reshielded'] or stats['no_variant'] or stats['ft_jackals']:
        rows.append({'tag': tag + 'Jackal', 'field': 'Jackal shields', 'ok': not stats['no_variant'],
                     'new': '%d locations shieldless (two-handed), %d given the shield back; %d '
                     'fire-teams / cells armed whose extras keep the shield%s' % (
                         stats['shieldless'], stats['reshielded'], stats['ft_jackals'],
                         '; %d KEPT the shield: no shieldless variant id in this map'
                         % stats['no_variant'] if stats['no_variant'] else '')})
    if stats['kept_original']:
        rows.append({'tag': tag.rstrip(BS), 'field': 'mixed fire-teams', 'ok': True,
                     'new': '%d locations of another species keep the fire-team\'s original '
                     'weapon (they cannot hold the new one)' % stats['kept_original']})
    return rows, done


#: ODST char root size; the Variants block (+0x54, 0x14: variant name, model variant index)
CHAR_ROOT, CHAR_VARIANTS, CHAR_VARIANT_ES, CHAR_MAJOR = 0x1F8, 0x54, 0x14, 0x44
#: a spare palette character (no squad uses it, no character names it as parent / major) taken
#: for a shieldless Jackal clone -- these first, then any other spare (Firefight's survival
#: characters and the unused Flood leftovers sit in every ODST campaign palette)
#: (Reach boot 3) Reach does not hold a weapon through the graph's class 'any' (Halo 3 / ODST do:
#: Flood Brutes carry rifles that way): Grunts with the Plasma Turret and Jackals with the Machine
#: Gun Turret -- no turret class in their graphs -- came out unarmed. bind() sets it per game.
CLASS_ANY = True
#: (Reach) whose character data a shieldless Jackal clone takes (by basename): the Skirmishers fire
#: rifles where Jackals with no shield did not
ROOT_SOURCE = {'Halo Reach': {'jackal': 'skirmisher', 'jackal_major': 'skirmisher_major'}}
#: (Reach, SOLVED 2026-11-19, reach_armed_test v8-v17, 17 boots) the cause: the Jackal style's
#: low_shield_retreat behaviour (styl Behaviors3 bit 21; the Skirmisher style has none) with Retreat
#: Properties (char +0x150, 0x58) Shield Threshold (+0x4, Jackal 0.001) -- a shieldless Jackal is
#: always "low", retreats for good and never fires. Measured: Jackal data + threshold -1 fired 9/9,
#: threshold 0 0/10 (the test is <=), the style without the behaviour 7/7, the Skirmisher style WITH
#: it 0/6. Most units met are MAJORS (v13): the major's clone needs it too. RETREAT_FIX: the clone
#: keeps the JACKAL's own data with this threshold (an empty Retreat block -- jackal_major -- gets the
#: parent chain's, set) and ROOT_SOURCE goes unused
RETREAT_FIX = {'Halo Reach': -1.0,
               # Halo 4 (engine test 2026-11-19): storm_jackal has the same low_shield_retreat style
               # bit (Behaviors3 bit 27) and threshold 0.001 (char +0x168); a DMR Jackal without its
               # shield held it and never fired
               'Halo 4': -1.0}
CHAR_RETREAT, CHAR_RETREAT_ES = 0x150, 0x58         # bind() sets CHAR_RETREAT (Halo 4: 0x168)
#: names a Reach shieldless Jackal variant may take (must exist as a string id in the map)
SHIELDLESS_NAMES = ('shieldless', 'no_shield', 'unshielded', 'jackal_shieldless', 'jackal_noshield',
                    # Reach has none of those: global object-function strings in every map, named
                    # by no model variant and no graph alias (the name only has to be unique)
                    'shield_depleted', 'recent_shield_damage', 'current_shield_damage')
SPARE_PREFER = ('civilian_police_survival', 'civilain_police_sarge_survival', 'flood_combat_civilian',
                'flood_combat_odst', 'floodcombat_brute_stealth', 'brute_phantom', 'brute_tracker')


class _Shieldless:
    """(ODST boot 2, 2026-11-07) Jackals spawned in formations or past a cell's spawn points kept
    their shields: only spawn points carry a variant. The CHARACTER decides the model variant too
    (jackal 'minor', jackal_major 'major', jackal_sniper 'sniper': the sniper has no shield), so a
    two-handed Jackal cell is pointed at a CLONE of its character -- the root copied over a spare
    palette character, its Variants block one element naming 'shieldless' (the jackal model's own
    variant, looked up by name)."""

    def __init__(self, m, hp, base, cnames, used):
        self.m, self.hp, self.made, self.rows = m, hp, {}, []
        pal = m.follow_all(base, [CPAL], [CPAL_ES], 'all')
        refd = set()
        for p, b in m.find_tags('char', '*'):
            for off in (0x4, 0x44):
                refd.add((hp._tag_name_by_id(m, m.u32(b + off + 0xC)) or '').lower())
        spares = [i for i, n in enumerate(cnames) if n and i not in used and n.lower() not in refd
                  and i < len(pal)]
        leaf = lambda i: cnames[i].lower().rsplit(BS, 1)[-1]
        if GAME in SPARE_LOOSE_GAMES:
            # (Reach boot 2 rig) an unused palette character can still be placed by a script
            # (spartan_carter, elite_pilot on m20): Reach takes only another mission's characters
            spares = []
        self.spares = sorted(spares, key=lambda i: (SPARE_PREFER.index(leaf(i))
                                                    if leaf(i) in SPARE_PREFER else 99, i))
        self.cnames = list(cnames)
        self.base = base
        # Reach (m35, 2026-11-09): every palette character is in use -- then a character tag the
        # palette does not hold and nothing names, one made for ANOTHER mission first
        # (generic_m20_flak on m35), joins the palette as a new entry
        # the level's own id ('m20'): find_tags names a Reach scnr '*'; level_salt reads it
        scnr = str(hp.level_salt(m) or '').lower()
        import re
        pal_names = set((n or '').lower() for n in cnames)
        loose = [p for p, _b in m.find_tags('char', '*') if p.lower() not in pal_names
                 and p.lower() not in refd]

        def other_mission(p):
            ids = re.findall(r'm\d\d', p.lower().rsplit(BS, 1)[-1])
            return bool(ids) and not any(i in scnr for i in ids)
        self.loose = [p for p in loose if other_mission(p)] +             [p for p in loose if 'firefight' in p.lower() and not other_mission(p)]
        self.sid = find_sid(m, hp, 'shieldless')
        self.vidx = None
        self.hlmt = None
        self.twins = {}
        for p, b in m.find_tags('hlmt', '*'):
            if _leaf(p) == 'jackal':
                self.hlmt = b
                for k, e in enumerate(m.follow_all(b, [HLMT_VARIANTS], [HLMT_VARIANT_ES], 'all')):
                    if _name(m, hp, m.u32(e)) == 'shieldless':
                        self.vidx = k

    def _palette_add(self, path, spare=True):
        """Append `path` to the Character Palette; it becomes a spare (or just an entry)."""
        m, hp = self.m, self.hp
        blk = self.base + CPAL
        n = max(0, m.i32(blk))
        datum = hp._h3_tag_datum(m, 'char', path)
        if datum is None or not n:
            return
        got = hp._h3_reserve(m, [(n + 1) * CPAL_ES])
        if not got:
            self.rows.append({'tag': 'scnr character palette', 'field': 'spare', 'ok': False,
                              'reason': '%s to append %s: no shieldless clone can be made of it'
                              % (NO_ROOM, path.rsplit(BS, 1)[-1])})
            return
        old = hp._block_base(m, blk)
        m.data[got[0]:got[0] + n * CPAL_ES] = m.data[old:old + n * CPAL_ES]
        e = got[0] + n * CPAL_ES
        m.data[e:e + CPAL_ES] = m.data[old:old + CPAL_ES]           # the tagRef's group word
        struct.pack_into('<I', m.data, e + CPAL_ID, datum)
        struct.pack_into('<iI', m.data, blk, n + 1, m.off2data(got[0]))
        self.cnames.append(path)
        if spare:
            self.spares.append(n)
        self.rows.append({'tag': 'scnr character palette', 'field': 'spare', 'ok': True,
                          'new': '%s appended (no squad and no character uses it)'
                          % path.rsplit(BS, 1)[-1]})

    def variant(self, src_char):
        """(name id, model variant index) a shieldless clone of `src_char` names. Halo 3 / ODST:
        the jackal model's own 'shieldless'. Reach has none -- the shield is a CHILD OBJECT of the
        jackal_minor / jackal_major variants, and a graph variant alias puts those into the
        pistol-only 'shield' mode -- so the source's variant is copied with no child objects
        under a name no variant and no graph alias uses (appended: characters name model
        variants by index). Falls back to jackal_sniper (no shield, no alias)."""
        m, hp = self.m, self.hp
        if HLMT_VARIANT_OBJECTS is None:
            return (self.sid, self.vidx) if self.sid is not None and self.vidx is not None else None
        v = m.follow_all(src_char, [CHAR_VARIANTS], [CHAR_VARIANT_ES], 'all')
        want = m.u32(v[0]) if v else None
        if want in self.twins:
            return self.twins[want]
        if self.hlmt is None:
            return None
        blk = self.hlmt + HLMT_VARIANTS
        els = m.follow_all(self.hlmt, [HLMT_VARIANTS], [HLMT_VARIANT_ES], 'all')
        names = [m.u32(e) for e in els]
        src = next((e for e in els if m.u32(e) == want), None)
        if src is not None and m.i32(src + HLMT_VARIANT_OBJECTS) <= 0:
            return 'bare'                       # jackal_sniper, the Skirmishers: no shield object
        free = [n for n in SHIELDLESS_NAMES if find_sid(m, hp, n) is not None
                and find_sid(m, hp, n) not in names and find_sid(m, hp, n) not in self.twins.values()]
        got = hp._h3_reserve(m, [(len(els) + 1) * HLMT_VARIANT_ES]) if src is not None and free else None
        if got:
            sid = find_sid(m, hp, free[0])
            old = hp._block_base(m, blk)
            m.data[got[0]:got[0] + len(els) * HLMT_VARIANT_ES] = m.data[old:old + len(els) * HLMT_VARIANT_ES]
            new = got[0] + len(els) * HLMT_VARIANT_ES
            m.data[new:new + HLMT_VARIANT_ES] = m.data[src:src + HLMT_VARIANT_ES]
            struct.pack_into('<I', m.data, new, sid)
            struct.pack_into('<i', m.data, new + HLMT_VARIANT_OBJECTS, 0)          # no shield
            struct.pack_into('<iI', m.data, blk, len(els) + 1, m.off2data(got[0]))
            self.twins[want] = (sid, len(els))
            self.rows.append({'tag': 'hlmt jackal', 'field': 'shieldless variant', 'ok': True,
                              'new': '%s: a copy of %s without its shield object'
                              % (free[0], _name(m, hp, want))})
        else:
            snip = next((k for k, n in enumerate(names) if _name(m, hp, n) == 'jackal_sniper'), None)
            self.twins[want] = (names[snip], snip) if snip is not None else None
        return self.twins[want]

    def of(self, ci):
        """The palette index of the shieldless clone of palette character `ci`, or None."""
        if ci in self.made:
            return self.made[ci]
        if ci in self.made.values():
            return ci                                   # already a clone (a shared array)
        m, hp = self.m, self.hp
        self.made[ci] = None
        src = dict(m.find_tags('char', self.cnames[ci])).get(self.cnames[ci])
        var = self.variant(src) if src is not None else None
        if var == 'bare':
            self.made[ci] = ci                  # its model variant carries no shield already
            return ci
        if var is None:
            return None
        if not self.spares and self.loose:
            self._palette_add(self.loose.pop(0))
        if not self.spares:
            return None
        si = self.spares.pop(0)
        dst = dict(m.find_tags('char', self.cnames[si])).get(self.cnames[si])
        if src is None or dst is None:
            return None
        # The Retreat block the clone needs (RETREAT_FIX games): this character's, else the parent
        # chain's (jackal_major inherits the Jackal's -- an empty block would keep the 0.001)
        own, n = None, 0
        if GAME in RETREAT_FIX:
            own, seen = src, set()
            while own is not None and m.i32(own + CHAR_RETREAT) <= 0 and own not in seen:
                seen.add(own)
                pn = hp._tag_name_by_id(m, m.u32(own + 0x4 + 0xC))
                own = dict(m.find_tags('char', pn)).get(pn) if pn else None
            n = max(0, m.i32(own + CHAR_RETREAT)) if own is not None else 0
        # EVERYTHING the clone needs is reserved before its root is written (review U8, item E5).
        # The Retreat block used to be asked for after the root was copied, and a refusal left a
        # clone with the threshold that makes it never fire. Now a map without room for both
        # makes no clone: the spare stays a spare and these Jackals keep their shield.
        got = hp._h3_reserve(m, [CHAR_VARIANT_ES] + ([n * CHAR_RETREAT_ES] if n else []))
        if not got:
            self.spares.insert(0, si)
            self.rows.append({'tag': 'char ' + self.cnames[ci], 'field': 'shieldless Jackal',
                              'ok': False, 'reason': '%s for a shieldless clone (its variant%s): '
                              'these Jackals keep their shield'
                              % (NO_ROOM, ' and Retreat blocks' if n else ' block')})
            return None
        root = src
        leaf = self.cnames[ci].lower().rsplit(BS, 1)[-1]
        alt = None if GAME in RETREAT_FIX else ROOT_SOURCE.get(GAME, {}).get(leaf)
        if alt:
            # (Reach boot 3) shieldless Jackals held DMR / Concussion Rifle and never fired, while
            # Skirmishers -- same biped, same graph -- fire them: the clone takes the SKIRMISHER's
            # character data, the Jackal's look (the shieldless variant below)
            hit = next((b for p, b in m.find_tags('char', '*')
                        if p.lower().rsplit(BS, 1)[-1] == alt), None)
            root = hit if hit is not None else src
        m.data[dst:dst + CHAR_ROOT] = m.data[root:root + CHAR_ROOT]
        if n:
            rg = got[1]
            old = hp._block_base(m, own + CHAR_RETREAT)
            m.data[rg:rg + n * CHAR_RETREAT_ES] = m.data[old:old + n * CHAR_RETREAT_ES]
            for i in range(n):
                struct.pack_into('<f', m.data, rg + i * CHAR_RETREAT_ES + 0x4, RETREAT_FIX[GAME])
            struct.pack_into('<iI', m.data, dst + CHAR_RETREAT, n, m.off2data(rg))
        el = bytearray(CHAR_VARIANT_ES)
        v = m.follow_all(src, [CHAR_VARIANTS], [CHAR_VARIANT_ES], 'all')
        if v:
            el[:] = m.data[v[0]:v[0] + CHAR_VARIANT_ES]          # keeps its voices
        struct.pack_into('<Ih', el, 0, var[0], var[1])
        m.data[got[0]:got[0] + CHAR_VARIANT_ES] = el
        struct.pack_into('<iI', m.data, dst + CHAR_VARIANTS, 1, m.off2data(got[0]))
        self.made[ci] = si
        # (ODST boot 3) the cell's Major Upgrade turns some units into the character's MAJOR
        # CHARACTER (jackal -> jackal_major, shielded): the clone's major is the major's clone,
        # or none when that cannot be made (the upgrade is lost, the shield stays off)
        # the SOURCE's major (jackal -> jackal_major), whatever the copied root names
        major = hp._tag_name_by_id(m, m.u32(src + CHAR_MAJOR + 0xC))
        if major and major.lower() != self.cnames[ci].lower():
            mi = next((i for i, n in enumerate(self.cnames) if (n or '').lower() == major.lower()), None)
            if mi is None:
                # (Reach m35) the major is not in the palette: it joins it, so it can be cloned
                n0 = len(self.cnames)
                self._palette_add(major, spare=False)
                mi = n0 if len(self.cnames) > n0 else None
            mc = self.of(mi) if mi is not None else None
            datum = hp._h3_tag_datum(m, 'char', self.cnames[mc]) if mc is not None else None
            struct.pack_into('<I', m.data, dst + CHAR_MAJOR + 0xC,
                             datum if datum is not None else 0xFFFFFFFF)
        self.rows.append({'tag': 'char ' + self.cnames[si], 'field': 'shieldless Jackal', 'ok': True,
                          'new': 'a clone of %s naming the shieldless variant (major: %s)'
                          % (self.cnames[ci].rsplit(BS, 1)[-1], (major or 'none').rsplit(BS, 1)[-1])})
        return si


def _arm_cells(m, hp, base, widx, info, graphs, type_of, draw, count, jackal_shield, char_team,
               stats):
    """ODST: arm the cells (and spawn points with their own weapon) of every squad."""

    def shield_names():
        return [hp._tag_name_by_id(m, m.u32(e + CPAL_ID))
                for e in m.follow_all(base, [CPAL], [CPAL_ES], 'all')]
    stats.update(cells=0, unshared=0, filled=0, cloned=0, no_room=0)
    squads = m.follow_all(base, [SQUADS], [SQ_ES], 'all')
    refs = {}
    for sq in squads:
        for off in CELL_BLOCKS:
            for cell in m.follow_all(sq, [off], [CELL_ES], 'all'):
                if m.i32(cell + CELL_WEAPS) > 0:
                    p = m.u32(cell + CELL_WEAPS + 4)
                    refs[p] = refs.get(p, 0) + 1

    def holdable(types, w):
        wi = info.get(w)
        return wi is not None and all(graphs.allows(t, wi['class'], wi['name']) for t in types)

    def write_cell(cell, w):
        blk = cell + CELL_WEAPS
        n, p = m.i32(blk), m.u32(blk + 4)
        if n <= 0:
            got = hp._h3_reserve(m, [CELL_ARR_ES])
            if not got:
                stats['no_room'] += 1
                return False
            el = bytearray(CELL_ARR_ES)
            struct.pack_into('<h', el, CELL_CHANCE, 1)
            m.data[got[0]:got[0] + CELL_ARR_ES] = el
            struct.pack_into('<iI', m.data, blk, 1, m.off2data(got[0]))
            n = 1
            stats['filled'] += 1
        elif refs.get(p, 0) > 1:
            got = hp._h3_reserve(m, [n * CELL_ARR_ES])
            if not got:
                stats['no_room'] += 1
                return False
            src = hp._block_base(m, blk)
            m.data[got[0]:got[0] + n * CELL_ARR_ES] = m.data[src:src + n * CELL_ARR_ES]
            struct.pack_into('<I', m.data, blk + 4, m.off2data(got[0]))
            refs[p] -= 1
            stats['unshared'] += 1
        el0 = hp._block_base(m, blk)
        for i in range(n):
            struct.pack_into('<h', m.data, el0 + i * CELL_ARR_ES + CELL_IDX, widx[w])
        return True

    jackal_cells, seen, jackal_sps = [], {}, []
    for sq in squads:
        squad_team = _i16(m, sq + SQ_TEAM)
        designer = m.follow_all(sq, [CELL_BLOCKS[0]], [CELL_ES], 'all')
        armed, kinds = {}, {}
        for off in CELL_BLOCKS:
            for cell in m.follow_all(sq, [off], [CELL_ES], 'all'):
                if cell in seen:
                    # squads can share a cell block: one draw per cell, not one per squad
                    kinds[cell], armed_w = seen[cell]
                    if armed_w is not None:
                        armed[cell] = armed_w
                    continue
                seen[cell] = (set(), None)
                chars = [_i16(m, e + CELL_IDX)
                         for e in m.follow_all(cell, [CELL_CHARS], [CELL_ARR_ES], 'all')]
                types = set(type_of(c) for c in chars)
                kinds[cell] = types
                seen[cell] = (types, None)
                if not chars or None in types:
                    continue
                enemy = type_of(chars[0])
                c0 = chars[0]
                team = squad_team if squad_team > 0 else (char_team[c0] if 0 <= c0 < len(char_team) else None)
                w = draw(enemy, team, cell + CELL_WEAPS)
                if w is None or (len(types) > 1 and not holdable(types, w)):
                    continue
                if write_cell(cell, w):
                    armed[cell] = w
                    seen[cell] = (types, w)
                    stats['cells'] += 1
                    count(enemy, w, max(1, _i16(m, cell + CELL_COUNT)))
        placed = {}
        for sp in m.follow_all(sq, [SP], [SP_ES], 'all'):
            ci = _i16(m, sp + SP_CELL)
            cell = designer[ci] if 0 <= ci < len(designer) else None
            if cell is not None:
                placed[cell] = placed.get(cell, 0) + 1
            own_c, own_w = _i16(m, sp + SP_CHAR), _i16(m, sp + SP_WEAP)
            types = {type_of(own_c)} if own_c >= 0 else kinds.get(cell, {None})
            w = armed.get(cell)
            # (Halo 4 boot 5, 2026-11-22) most Knights -- and many others -- spawn from a spawn point
            # naming its own character and NO weapon (-1: the character's default) in an empty cell:
            # such a point is drawn for as well, or it keeps the default weapon
            default_sp = own_w < 0 and own_c >= 0 and w is None and GAME in SP_DEFAULT_GAMES
            # `types` is EMPTY for a point with a weapon of its own and no character of its own in a
            # cell whose Character Type array is empty (Infinity, Reclaimer): nobody to draw for.
            # Without the test the next line raised StopIteration and took the whole patch with it.
            if (own_w >= 0 or default_sp) and types and None not in types:
                enemy = sorted(types)[0]         # not next(iter(types)): a set's order is the process's
                c0 = own_c if own_c >= 0 else -1
                team = squad_team if squad_team > 0 else (char_team[c0] if 0 <= c0 < len(char_team) else None)
                w2 = draw(enemy, team, sp + SP_WEAP)
                if w2 is not None and holdable(types, w2):
                    struct.pack_into('<hh', m.data, sp + SP_WEAP, widx[w2], -1)
                    count(enemy, w2)
                    w = w2
                else:
                    w = None                 # keeps its own weapon
            if w is not None and types == {'Jackal'}:
                jackal_shield(sp, w, SP_VARIANT)
                if own_c >= 0 and two_handed(m, hp, info.get(w)):
                    jackal_sps.append(sp)
        for cell, w in armed.items():
            if kinds.get(cell) == {'Jackal'} and two_handed(m, hp, info.get(w)):
                jackal_cells.append(cell)
    # every two-handed Jackal cell onto a shieldless clone of its character (its own array)
    if jackal_cells or jackal_sps:
        used = set()
        for sq in squads:
            for sp in m.follow_all(sq, [SP], [SP_ES], 'all'):
                used.add(_i16(m, sp + SP_CHAR))
            for off in CELL_BLOCKS:
                for cell in m.follow_all(sq, [off], [CELL_ES], 'all'):
                    for e in m.follow_all(cell, [CELL_CHARS], [CELL_ARR_ES], 'all'):
                        used.add(_i16(m, e + CELL_IDX))
        cnames = shield_names()
        sl = _Shieldless(m, hp, base, cnames, used)
        crefs = {}
        for sq in squads:
            for off in CELL_BLOCKS:
                for cell in m.follow_all(sq, [off], [CELL_ES], 'all'):
                    p = m.u32(cell + CELL_CHARS + 4)
                    crefs[p] = crefs.get(p, 0) + 1
        for cell in dict.fromkeys(jackal_cells):
            blk = cell + CELL_CHARS
            n, p = m.i32(blk), m.u32(blk + 4)
            els = m.follow_all(cell, [CELL_CHARS], [CELL_ARR_ES], 'all')
            new = [sl.of(_i16(m, e + CELL_IDX)) for e in els]
            if not els or None in new:
                stats['ft_jackals'] += 1
                continue
            if crefs.get(p, 0) > 1:
                got = hp._h3_reserve(m, [n * CELL_ARR_ES])
                if not got:
                    stats['ft_jackals'] += 1
                    continue
                src = hp._block_base(m, blk)
                m.data[got[0]:got[0] + n * CELL_ARR_ES] = m.data[src:src + n * CELL_ARR_ES]
                struct.pack_into('<I', m.data, blk + 4, m.off2data(got[0]))
                crefs[p] -= 1
            el0 = hp._block_base(m, blk)
            for i, ci in enumerate(new):
                struct.pack_into('<h', m.data, el0 + i * CELL_ARR_ES + CELL_IDX, ci)
            stats['cloned'] += 1
        for sp in jackal_sps:                   # a spawn point naming its own Jackal character
            ci = sl.of(_i16(m, sp + SP_CHAR))
            if ci is not None:
                struct.pack_into('<h', m.data, sp + SP_CHAR, ci)
        stats['clone_rows'] = sl.rows
        # {the clone's own tag path: its source character's}, for arm() (review U8, item E3)
        stats['clones'] = {sl.cnames[si]: sl.cnames[ci] for ci, si in sl.made.items()
                           if si is not None and si != ci}


def apply(m, hp, spec, registry=None, salt=None, game='Halo 3'):
    bind(game if game in LAYOUTS else 'Halo 3', m, hp)
    rows, _done = arm(m, hp, (spec or {}).get('cards') or {}, salt=salt)
    for r in rows:
        r.setdefault('effect', 'enemy weapons')
    return rows
