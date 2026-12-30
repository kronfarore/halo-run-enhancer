# halo_map.py — read Halo 1 (MCC) map files and resolve effect fields via
# Assembly plugin XML. READ-ONLY core; patching is layered on top separately.
#
# Pipeline (proven against a10.map):
#   map header -> tag index (magic) -> tag by (class, path) -> meta offset
#   Assembly plugin XML -> field name -> reflexive chain + leaf offset/type
#   follow reflexives from meta -> read/write the value
#
# This module has no GUI dependency so it can be tested headless.

import math
import mmap
import struct
import xml.etree.ElementTree as ET
from pathlib import Path


class ReadOnlyBytes(mmap.mmap):
    """A map file MAPPED for reading instead of loaded (load_map_bytes, readonly). The
    parsers index it exactly like their bytearray; only what a lookup touches is read
    from disk, and any write raises."""

    def index(self, sub, start=0, end=None):          # bytearray has it, mmap only find()
        r = self.find(sub, start) if end is None else self.find(sub, start, end)
        if r < 0:
            raise ValueError('subsection not found')
        return r


def load_map_bytes(path, readonly=False):
    """The bytes of a map file for a parser: a bytearray it may edit and save, or --
    `readonly` -- the file mapped into memory. A tool that only LOOKS (the validator
    walks all 59 baselines, 41 GB on an external drive: 18.5 minutes loaded whole) then
    reads the tag index and the blocks it asks about and nothing else. The mapping
    holds the file open until the map object is dropped."""
    with open(path, 'rb') as f:
        if readonly:
            return ReadOnlyBytes(f.fileno(), 0, access=mmap.ACCESS_READ)
        return bytearray(f.read())

_GAME_NAMES = ('Halo 1', 'Halo 2', 'Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4')
_ZERO_IS = {}
_ZERO_IS_DB = []                    # halo.json, read once; a failed read is not remembered


def zero_is_for(game, field):
    """What a stored 0 in `field` stands for in `game`, where a halo.json target row of that
    field says so in the PLAIN form: a `zero_is` on a row that has the game as a key above
    it or as its own single-game `game` / `games` (Halo 1's Rounds Per Shot: zero_is 1).
    None otherwise. Hand-written rules consult this instead of multiplying a 0 (review U3
    B5); the one caller is h1_enemy_weapons' Grunt rate rule, Halo 1 Rate Of Fire, which
    gets None -- right: no Rate Of Fire row carries a zero_is (the three that did went
    with 831bc84c; an enemy's 0 is the held trigger, the weapon's own rate).

    WHAT IT DOES NOT SEE (review U6, Z1). This is not the patcher's resolution: the card's
    game gate with ODST inheriting Halo 3, `skip_games`, `default`, the nearest-earlier-
    game fallback and a per-game value are all ignored. Measured against a mirror of the
    app's resolution: of the 78 (game, field) pairs for which the patcher passes a
    zero_is, this answers None for 28 (Dual Wield Damage Scale, Special Damage Modifier,
    Dive Grenade Chance, Radius, Weapon Damage Modifier, Halo 2 Projectiles Per Shot ...).
    So None means "no row says so in the plain form", NOT "the 0 is literal": before a new
    rule relies on it for another field, check that field against the patcher's own
    resolution (validate_halo_json has it). The former `cls` argument compared the class
    with the ROW's own tag, which no zero_is row carries -- it answered None for every
    game and field -- and is gone.

    halo.json is read once per process. A read that fails is not remembered and its
    answers are not cached: the next call reads again."""
    key = (str(game).strip(), field)
    if key in _ZERO_IS:
        return _ZERO_IS[key]
    if not _ZERO_IS_DB:
        import json
        import os
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'halo.json'),
                      encoding='utf-8') as f:
                _ZERO_IS_DB.append(json.load(f))
        except Exception:
            return None                 # nothing learned: nothing cached
    found = []

    def walk(o, hint):
        if isinstance(o, dict):
            games = o.get('game') or o.get('games')
            if isinstance(games, str):
                games = [games]
            here = hint if not (isinstance(games, list) and len(games) == 1) else games[0]
            if o.get('field') == field and 'zero_is' in o and (
                    key[0] in (games or ()) if isinstance(games, list) else here == key[0]):
                found.append(o['zero_is'])
            for k, v in o.items():
                walk(v, k if k in _GAME_NAMES else here)
        elif isinstance(o, list):
            for v in o:
                walk(v, hint)
    walk(_ZERO_IS_DB[0], None)
    _ZERO_IS[key] = found[0] if found else None
    return _ZERO_IS[key]

# Assembly plugin field type -> (struct format, size in bytes)
TYPE_FMT = {
    'float32': ('<f', 4), 'float': ('<f', 4), 'real': ('<f', 4),
    'int32': ('<i', 4), 'uint32': ('<I', 4), 'long': ('<i', 4), 'dword': ('<I', 4),
    'int16': ('<h', 2), 'uint16': ('<H', 2), 'short': ('<h', 2), 'word': ('<H', 2),
    'int8': ('<b', 1), 'uint8': ('<B', 1), 'byte': ('<B', 1), 'sbyte': ('<b', 1),
    'degree': ('<f', 4), 'angle': ('<f', 4),  # angles stored as float radians
    'enum16': ('<H', 2), 'enum8': ('<B', 1), 'enum32': ('<I', 4),  # option index (see Plugin._walk)
    # flags: the whole bitfield as one integer; its bit names are kept on the field
    # (Plugin._walk) so a card can switch ONE flag on by name (halo_patch set_bit)
    'flags8': ('<B', 1), 'flags16': ('<H', 2), 'flags32': ('<I', 4),
}

FLOAT_TYPES = {'float32', 'float', 'real'}

# Angle fields are stored as float RADIANS on disk but Assembly (and the user)
# work in DEGREES. Convert at the read/write boundary so displayed values and
# typed operators match Assembly. `ranged` (a degree range) flattens to two
# 'degree' halves below, so its bounds convert too. Multiply/divide are
# scale-invariant (conversion cancels); set/add/subtract are the ones that
# would otherwise be off by the 180/pi factor.
ANGLE_TYPES = {'degree', 'angle'}


def raw_to_display(field_type, v):
    """On-disk value -> value shown/edited in the UI (radians -> degrees for angles)."""
    return math.degrees(v) if field_type in ANGLE_TYPES else v


def display_to_raw(field_type, v):
    """UI value -> on-disk value (degrees -> radians for angles)."""
    return math.radians(v) if field_type in ANGLE_TYPES else v


# The range each integer struct format can actually hold.
_INT_RANGE = {'b': (-128, 127), 'B': (0, 255), 'h': (-32768, 32767), 'H': (0, 65535),
              'i': (-2 ** 31, 2 ** 31 - 1), 'I': (0, 2 ** 32 - 1)}


def clamp_to_type(field_type, value):
    """(value, clamped?) -- an integer held inside what its field can store.

    Without this, a result past the type's range made struct.pack_into raise. In
    apply_field that raised PART-WAY through a multi-element edit: earlier elements
    written, later ones already marked as written, the edit reported failed. In
    write_tag_field it raised into an `except: return None`, so an out-of-range value
    silently did nothing and read as an unresolved field. The reachable case is a
    Magazine reserve field (hundreds of rounds, int16) under a typed `*100` or
    `=40000`, and the answer chosen for it is to give as much as the field can hold
    and say so -- the same "clamp, then report what was written" rule clamp_min and
    clamp_max already follow. Floats are returned untouched.
    """
    fmt = TYPE_FMT.get(field_type, ('<f', 4))[0][-1]
    rng = _INT_RANGE.get(fmt)
    if rng is None or not isinstance(value, int):
        return value, False
    v = min(max(value, rng[0]), rng[1])
    return v, v != value


def round_count(new, old, op, scale=1, offset=0, clamp_min=None, clamp_max=None):
    """A whole-number field's result (user, 2026-10-16).

    1. A half rounds AWAY from the original value. Python's round() rounds halves to
       even, so 2 x 0.75 = 1.5 came back as 2 (the first penalty pick on a 2-round
       magazine did nothing) while 5 x 0.5 = 2.5 went down to 2.
    2. A pick meant to change the value changes it by at least 1, in its direction,
       unless the field's floor / cap (clamp_min / clamp_max, in MEANING units) forbids
       it. A 'set' is exact and never nudged."""
    def inside(v):
        m = scale * v + offset
        return (clamp_min is None or m >= clamp_min) and (clamp_max is None or m <= clamp_max)
    if new > old:
        r = int(math.floor(new + 0.5))
    elif new < old:
        r = int(math.ceil(new - 0.5))
    else:
        return int(round(new))
    if not inside(r):     # rounding stepped past a floor / cap: the other neighbour of `new`
        r = next((v for v in (int(math.floor(new)), int(math.ceil(new))) if inside(v)), r)
    if op != 'set' and r == old:
        nudged = int(old) + (1 if new > old else -1)
        m = scale * nudged + offset
        if (clamp_min is None or m >= clamp_min) and (clamp_max is None or m <= clamp_max):
            r = nudged
    return r

# Assembly range types -> (sub-field struct type, byte width of each half).
# rangef/range/ranged are two float32s; range16 is two int16s.
# Two-component fields, flattened into a pair of leaves so either half can be
# targeted. (sub_type, width, (suffix_a, suffix_b)).
#
# Ranges are a (min, max) pair and take '' / ' Max'. `degree2` is NOT a range: it is a
# yaw/pitch angle pair, so it takes ' y' / ' p' -- calling its halves min and max would
# read as a bound when it is a direction. It went unsupported until Reach's
# `Damage Pyramid Angles` needed it, and an unsupported type is invisible rather than
# an error: the field simply never appears in Plugin.fields, so a card naming it finds
# nothing.
RANGE_TYPES = {
    'rangef': ('float32', 4, ('', ' Max')), 'range': ('float32', 4, ('', ' Max')),
    'ranged': ('degree', 4, ('', ' Max')),   # range of DEGREES; halves get angle conversion
    'range16': ('int16', 2, ('', ' Max')),
    'degree2': ('degree', 4, (' y', ' p')),
    # A 2D position (Reach airstrike Fire Offsets). Same trap as degree2 before it:
    # unflattened, the field never appears and a card naming it finds nothing.
    'point2': ('float32', 4, (' x', ' y')),
    # A 3D vector, one leaf per component (Halo 1's jpt Instantaneous Acceleration: only
    # ' i' is used unless the effect sets 'Use 3D Instantaneous Acceleration').
    'vector3': ('float32', 4, (' i', ' j', ' k')),
}

# XML node tags that introduce a nested reflexive (block) in Halo 1 plugins.
BLOCK_TAGS = {'tagblock', 'reflexive', 'struct'}


def _wildcard_matcher(pattern):
    """Return a predicate matching a tag name against a '*' wildcard. A single '*'
    is a fast prefix+suffix test (so 'a\\*' = startswith, '*z' = endswith,
    'a\\*z' = both); multiple '*' fall back to fnmatch. Literal, case-sensitive."""
    if pattern.count('*') == 1:
        pre, suf = pattern.split('*')
        return lambda name: (name.startswith(pre) and name.endswith(suf)
                             and len(name) >= len(pre) + len(suf))
    import fnmatch
    return lambda name: fnmatch.fnmatchcase(name, pattern)


def normalize_index_spec(spec, n):
    """Return a per-block-level list (length `n`, OUTER->INNER) of element
    selectors for a reflexive chain. Each selector is an int (a specific element)
    or the string 'all' (every populated element at that level). Accepts:
      None / 0    -> [0]*n           (single leaf; legacy default)
      int i       -> innermost = i, all outer levels = 0 (legacy single-index)
      'all'       -> ['all']*n       (full cross-product over every level)
      list/tuple  -> per-level (outer->inner); left-padded with 0 to length n,
                     each entry an int or 'all' (e.g. [0, 'all'])
    This is what lets a doubly-nested field like H2 'Rate Of Fire'
    (Firing Pattern Properties[i] -> Firing Patterns[j]) be reached at every
    (i, j), which the legacy single-innermost-index `follow` could not do."""
    if n <= 0:
        return []
    if spec is None:
        return [0] * n
    if isinstance(spec, str):
        return (['all'] * n) if spec.strip().lower() == 'all' else [0] * n
    if isinstance(spec, bool):            # bool is an int subclass — guard first
        return [0] * n
    if isinstance(spec, int):
        return [0] * (n - 1) + [spec]
    if isinstance(spec, (list, tuple)):
        s = [(x.strip().lower() if isinstance(x, str) else x) for x in spec]
        if len(s) < n:
            s = [0] * (n - len(s)) + s
        return list(s[-n:])
    return [0] * n

# Operator applied to a field's current value.
OP_FUNCS = {
    'set': lambda old, v: v,
    'add': lambda old, v: old + v,
    'sub': lambda old, v: old - v,
    'mul': lambda old, v: old * v,
}
_OP_SIGNS = {'=': 'set', '+': 'add', '-': 'sub', '*': 'mul', 'x': 'mul', 'X': 'mul'}


def invert_operator(op, val):
    """The opposite edit, for a target marked `inverse` in halo.json: grouped with a
    field it has to move AGAINST (raising Dive Grenade Chance lowers Brace Grenade
    Chance; a shorter fuse comes with a HIGHER Minimum Velocity).

    What arrives here is the group's box, already stacked for the card's picks, and it
    is MIRRORED the way a step is everywhere else (halo_patch.invert_step, and stack_op
    stacks linearly): mul v -> mul 2-v, never below 0, and add <-> sub. So an inverse
    row gets exactly its own halo.json step -- *0.8 under a *1.2 box, *0.6 after two
    picks -- and validate_halo_json holds the row's step to that (rule 10).

    It used to be the reciprocal (*1.2 -> *0.8333). That was written when a magnitude
    was typed by hand for the whole run; under per-pick stacking it runs away from the
    row's own step -- a *0.8 box picked four times is *0.2, and the reciprocal *5 where
    the row's *1.2 stacks to *1.8 -- and at *0 (the fifth pick) it left the field alone
    altogether (review U5 K2).

    set v -> set 1-v: the complement, the meaningful opposite for the 0..1 chances this
    was built for; apply_run applies it to no other kind of row. The target's min/max
    still clamp the result afterwards."""
    if op == 'mul':
        return ('mul', max(0.0, 2.0 - val))
    if op == 'add':
        return ('sub', val)
    if op == 'sub':
        return ('add', val)
    if op == 'set':
        return ('set', 1.0 - val)
    return (op, val)


def parse_operator(text):
    """Parse a compact edit like '+5', '-0.3', '*1.2' / 'x1.2', '=1' into
    (op, value). A bare number means 'set'. Both '.' and ',' work as the decimal
    separator. Returns None if unparseable."""
    if text is None:
        return None
    text = str(text).strip()
    if not text:
        return None
    op = _OP_SIGNS.get(text[0])
    body = text[1:] if op else text
    if op is None:
        op = 'set'
    try:
        return (op, float(body.replace(',', '.')))
    except ValueError:
        return None


def normalize_op_text(text):
    """Canonical form of an operator entry: '*.5' -> '*0.5', 'x,5' -> '*0.5', '2.' -> '2'.

    parse_operator already ACCEPTS all of these -- this is purely so the entry the user
    looks at (and the magnitude remembered for it, and the one shared with a co-op
    partner) reads the same way whichever shorthand was typed.

    Unparseable text is returned unchanged rather than blanked: a half-typed entry is
    the user's to finish, and silently eating it would lose the edit.
    """
    raw = (text or '').strip()
    if not raw:
        return ''
    parsed = parse_operator(raw)
    if parsed is None:
        return raw
    op, val = parsed
    # A bare number already means 'set'; leave it bare so normalizing never adds an
    # operator the user didn't type.
    sign = '' if (op == 'set' and raw[0] != '=') else {'set': '=', 'add': '+',
                                                       'sub': '-', 'mul': '*'}[op]
    if abs(val) >= 1e15:
        return raw                      # beyond fixed-point formatting; leave it alone
    num = ('%.10f' % val).rstrip('0').rstrip('.')
    if not num or num in ('-', '0', '-0'):
        # Rounded away to nothing (a value smaller than 1e-10). Keep what was typed
        # rather than rewriting it to a zero that means something else entirely.
        return raw if val else num or '0'
    return sign + num


def split_tag(tag):
    """'matg globals\\globals' -> ('matg', 'globals\\globals')."""
    cls, _, path = tag.partition(' ')
    return cls, path


class Plugin:
    """Flattened view of an Assembly plugin: every leaf field with the reflexive
    offsets needed to reach it and its type."""

    def __init__(self, path):
        self.path = str(path)
        self.fields = []  # {name, block_chain, block_offsets, block_sizes, offset, type}
        root = ET.parse(path).getroot()
        bs = root.get('baseSize')
        self.base_size = int(bs, 16) if bs else None
        _p = Path(self.path)
        self._types = self.FIELD_TYPES.get((_p.parent.name.lower(), _p.stem.lower())) or {}
        self._walk(root, [], [], [])
        self._rename_fields()

    # Assembly leaves some fields the engine DOES read as hidden 'Unknown' leaves; a
    # card needs a real name for them. Keyed (plugin folder, tag group), lower case:
    # {where: (assembly name, our name)} -- `where` is the offset for a field of the tag
    # itself and (block chain, offset) for one inside a block -- and only while the plugin
    # still calls the leaf by the Assembly name.
    FIELD_RENAMES = {
        # Halo 1 proj +0x1F2: the HEK pad after Detonation Noise, read by halo1.dll's
        # supercombine count patch (sprint_toolkit/h1_supercombine_count.py). Same name
        # as the Halo 2+ field so one card target serves every game.
        ('halo1mcc', 'proj'): {0x1F2: ('Unknown', 'Super Detonation Projectile Count')},
        ('halo1', 'proj'): {0x1F2: ('Unknown', 'Super Detonation Projectile Count')},
        # ODST, two typed leaves ODSTMCC hides as 'Unknown' where Halo3MCC names them, in
        # blocks of the same element size that hold Halo 3's numbers (review N6; the user,
        # 2026-12-29: "ODST should behave like H3 from what I understand."). Named as in
        # Halo 3, so the card row that steps the field there steps it in ODST:
        #   char Pre-Search Properties +0x20, int16 (0x24 an element): Halo 3's 'Max
        #     Suppress Count'. Read on all 18 baselines: of the 15 char tags both games
        #     carry with the block, 13 hold it byte for byte (ODST's elite and
        #     floodcombat_base carry the Brute's three elements), and the count is the same
        #     on every one a card steps -- brute 5 / 6 / 4, brute_chieftain_weapon 6,
        #     jackal 2 / 1 / 2, hunter 1, flood_pureform_ranged 2, sentinel_aggressor 2.
        #   weap New Triggers +0x8C, float32 (0x90 an element): Halo 3's 'Lock-On Grace
        #     Time', 1.0 on the Missile Pod in both games, beside the two lock-on timers
        #     ODSTMCC does name (+0x84, +0x88).
        ('odstmcc', 'char'): {(('Pre-Search Properties',), 0x20): ('Unknown', 'Max Suppress Count')},
        ('odstmcc', 'weap'): {(('New Triggers',), 0x8C): ('Unknown', 'Lock-On Grace Time')},
    }

    # A leaf Assembly lists WITHOUT A TYPE inside a block (`<undefined name="Unknown">`)
    # although the game reads it: a card cannot address an untyped leaf. Keyed like
    # FIELD_RENAMES, {(block chain, offset): (assembly name, our name, type)}, and
    # applied only while the plugin still lists the leaf untyped under that name.
    FIELD_TYPES = {
        # ODST's char Cover Properties is Halo 3's block byte for byte (0x54 an element;
        # the 15 char tags both games carry hold identical bytes), but ODSTMCC/char.xml
        # labels it by an older layout that is one float short: its last leaf, +0x50,
        # is what Halo3MCC/char.xml calls 'Recent Damage Shield Equipment' (1.5 on the
        # Brute). ODST's own 'Recent Damage Shield Equipment' is +0x4C -- Halo 3's
        # 'Vitality Fraction Shield Equipment' -- so the name says where it is
        # (review U5 EN3).
        ('odstmcc', 'char'): {(('Cover Properties',), 0x50):
                              ('Unknown', 'Recent Damage Shield Equipment (0x50)', 'float32')},
    }

    def _rename_fields(self):
        p = Path(self.path)
        ren = self.FIELD_RENAMES.get((p.parent.name.lower(), p.stem.lower()))
        if not ren:
            return
        for f in self.fields:
            hit = ren.get((tuple(f['block_chain']), f['offset']) if f['block_chain'] else f['offset'])
            if hit and f['name'] == hit[0]:
                f['name'] = hit[1]

    def _walk(self, node, chain, offsets, sizes):
        for ch in node:
            t = ch.tag.lower()
            name = ch.get('name')
            off = ch.get('offset')
            if (self._types and off is not None and t not in TYPE_FMT
                    and t not in RANGE_TYPES and t not in BLOCK_TAGS):
                fix = self._types.get((tuple(chain), int(off, 16)))
                if fix and name == fix[0]:
                    name, t = fix[1], fix[2]        # FIELD_TYPES: an untyped leaf, typed
            if t in BLOCK_TAGS and off is not None:
                es = ch.get('elementSize')
                sz = int(es, 16) if es else 0
                self._walk(ch, chain + [name], offsets + [int(off, 16)], sizes + [sz])
            elif off is not None and name is not None and t in TYPE_FMT:
                fld = {
                    'name': name,
                    'block_chain': list(chain),
                    'block_offsets': list(offsets),
                    'block_sizes': list(sizes),
                    'offset': int(off, 16),
                    'type': t,
                }
                if t.startswith('enum'):
                    # Capture the option list so a value can be given by NAME
                    # (e.g. "Overcharge" -> 1) as well as by raw number.
                    opts = {}
                    for opt in ch:
                        if opt.tag.lower() == 'option' and opt.get('name') is not None:
                            try:
                                opts[opt.get('name').strip().lower()] = int(opt.get('value', '0'), 16)
                            except ValueError:
                                pass
                    if opts:
                        fld['options'] = opts
                if t.startswith('flags'):
                    # bit names, so a card can switch ONE flag on by name (set_bit)
                    bits = {}
                    for b in ch:
                        if b.tag.lower() == 'bit' and b.get('name') is not None:
                            try:
                                bits[b.get('name').strip().lower()] = int(b.get('index', '0'))
                            except ValueError:
                                pass
                    if bits:
                        fld['bits'] = bits
                self.fields.append(fld)
            elif off is not None and name is not None and t in RANGE_TYPES:
                # Two leaves, named by the type's own suffixes: '' / ' Max' for a
                # range, ' y' / ' p' for a degree2 angle pair. Width/type depends on
                # the kind — rangef/ranged are two float32s, range16 two int16s.
                sub_type, width, suffixes = RANGE_TYPES[t]
                o = int(off, 16)
                for k, suffix in enumerate(suffixes):
                    delta = k * width
                    self.fields.append({
                        'name': name + suffix,
                        'block_chain': list(chain),
                        'block_offsets': list(offsets),
                        'block_sizes': list(sizes),
                        'offset': o + delta,
                        'type': sub_type,
                    })

    def find(self, field_name, block=None, nth=0):
        """Locate a field by name (case-insensitive); if `block` is given, the
        field's innermost block must match it. `nth` picks among duplicate
        same-named fields in document order (e.g. H2's Barrels block has two
        'Error Angle' fields — the dual-wield one first, the normal one second)."""
        fl = field_name.lower()
        cands = [f for f in self.fields if f['name'].lower() == fl]
        if block:
            # `block` matches against the field's block chain. A single name matches
            # the INNERMOST block (back-compat). A '/'-separated path (outer/.../inner)
            # matches that SUFFIX of the chain — used to disambiguate a field that
            # appears under two different parents but the same innermost block name,
            # e.g. H2 'Rate Of Fire' under both 'Weapons Properties/Firing Patterns'
            # and 'Firing Pattern Properties/Firing Patterns'.
            parts = [p.strip().lower() for p in block.split('/')]
            k = len(parts)
            cands = [f for f in cands
                     if len(f['block_chain']) >= k
                     and [b.lower() for b in f['block_chain']][-k:] == parts]
        return cands[nth] if 0 <= nth < len(cands) else None


TAG_BASE = 0x50000000      # where MCC Halo 1 loads the tag-data region


class HaloMap:
    """Parsed Halo 1 (MCC) map with tag lookup and field read/write."""

    def __init__(self, path, readonly=False):
        self.path = str(path)
        self.readonly = bool(readonly)      # mapped, not loaded: lookups only
        self.data = load_map_bytes(path, readonly)
        self._parse_index()

    # --- low-level ---
    def u32(self, o):
        return struct.unpack_from('<I', self.data, o)[0]

    def i32(self, o):
        return struct.unpack_from('<i', self.data, o)[0]

    def _cstr(self, o):
        end = self.data.index(b'\x00', o)
        return bytes(self.data[o:end]).decode('latin1')

    def _parse_index(self):
        if self.data[:4] != b'daeh':
            raise ValueError("Not a Halo map (missing 'head' magic)")
        self.version = self.u32(4)
        self.index_off = self.u32(0x10)
        io = self.index_off
        self.tag_array_ptr = self.u32(io)
        self.scenario_id = self.u32(io + 0x08)
        self.tag_count = self.u32(io + 0x0C)
        if self.data[io + 0x24:io + 0x28] != b'sgat':
            raise ValueError("Tag index 'tags' magic missing — unexpected map format")
        # The tag-data region (index header first) loads at a FIXED 0x50000000 on every
        # MCC level, so the magic comes from that base, not from the array's position:
        # sprint_toolkit/h1_variants.add_tags relocates the array to EOF to add tags.
        self.magic = (TAG_BASE - io) & 0xFFFFFFFF
        self.tag_array_off = (self.tag_array_ptr - self.magic) & 0xFFFFFFFF
        self.tags = {}
        self._ids = {}
        self._name_ptrs = {}
        for i in range(self.tag_count):
            b = self.tag_array_off + i * 32
            cls = bytes(self.data[b:b + 4][::-1]).decode('latin1')
            name_ptr = self.u32(b + 0x10)
            meta_ptr = self.u32(b + 0x14)
            try:
                name = self._cstr((name_ptr - self.magic) & 0xFFFFFFFF)
            except Exception:
                continue
            self.tags[(cls, name)] = (meta_ptr - self.magic) & 0xFFFFFFFF
            self._ids[(cls, name)] = self.u32(b + 0xC)
            self._name_ptrs[(cls, name)] = name_ptr

    def tag_id(self, key):
        """Tag id of (cls, path), or None."""
        return self._ids.get(key)

    def tag_name_ptr(self, key):
        """The (magic-relative) name pointer of (cls, path) -- what a tagref carries."""
        return self._name_ptrs.get(key)

    def tag_name_by_id(self, tid):
        """Path of the tag whose id is `tid` (row = low word), or None."""
        row = tid & 0xFFFF
        if row >= self.tag_count:
            return None
        b = self.tag_array_off + row * 32
        try:
            return self._cstr((self.u32(b + 0x10) - self.magic) & 0xFFFFFFFF)
        except Exception:
            return None

    def weapon_label(self, path):
        """A weap tag's animation Label (+0x30C, e.g. 'ar'), or None."""
        off = self.tags.get(('weap', path))
        if off is None:
            return None
        return bytes(self.data[off + 0x30C:off + 0x32C]).split(b'\0')[0].decode('latin1')

    # --- resolution ---
    def get_tag_meta(self, cls, path):
        return self.tags.get((cls, path))

    def find_tags(self, cls, path, aliases=True):
        """Resolve a tag reference to (path, meta_off) pairs. A '*' is a wildcard:
        'characters\\elite\\*' (prefix) hits every elite variant, and it may also
        appear mid/leading — e.g. 'characters\\grunt\\*plasma pistol' hits only the
        plasma-pistol grunt variants (endswith). ' & ' joins several paths of the
        same group. An exact path returns 0 or 1 entry -- plus, for an actor variant,
        the enhancer slots and weapon clones that hold a copy of it (below).

        `aliases=False` answers with the named tags ALONE: no slot that was cloned from
        one, no '<path> with <weapon>' clone. For a write that has already chosen its
        tags one by one (halo_patch._port_actv_carriers, review U6 A2)."""
        if ' & ' in path:
            out, seen = [], set()
            for part in path.split(' & '):
                for p, o in self.find_tags(cls, part.strip(), aliases):
                    if p not in seen:
                        seen.add(p)
                        out.append((p, o))
            return out
        alias = getattr(self, 'actv_alias', None) if cls == 'actv' and aliases else None
        if '*' in path:
            match = _wildcard_matcher(path)
            out = sorted((p, off) for (c, p), off in self.tags.items()
                         if c == cls and match(p))
            if alias:
                # a filled enhancer SLOT answers to the clone it holds
                # ('<source> with <weapon>', h1_enemy_weapons): Grunt cards reach a Grunt
                # slot, '*plasma pistol' cards do not reach an AR one
                have = {p for p, _o in out}
                out += sorted((sp, self.tags[('actv', sp)]) for sp, al in alias.items()
                              if match(al) and sp not in have and ('actv', sp) in self.tags)
            return out
        off = self.tags.get((cls, path))
        out = [(path, off)] if off is not None else []
        if alias:
            # ... and so does a slot that holds a PLAIN copy of the variant: the species swap
            # / Incursion pass registers such a slot under the variant's own name
            # (h1_species_swap). Only the weapon clones matched here, so rows that name
            # variants exactly -- every Halo 1 colour row, the Grenade Supply lists --
            # wrote the stock tag and left the copy the units spawn from (review U6, A1).
            out += sorted((sp, self.tags[('actv', sp)]) for sp, al in alias.items()
                          if (al == path or al.startswith(path + ' with '))
                          and sp != path and ('actv', sp) in self.tags)
        if cls == 'actv' and aliases:
            # A weapon CLONE of a variant ('<path> with <weapon>', sprint_toolkit/
            # h1_variants.py) is that same character, so an exact lookup -- the enemy
            # colour rows name variants exactly -- reaches it too.
            out += sorted((p, o) for (c, p), o in self.tags.items()
                          if c == cls and p.startswith(path + ' with '))
        return out

    def apply_field(self, cls, path, field, op, value, plugin, block=None, index=0, nth=0,
                    scale=1.0, offset=0.0, clamp_min=None, clamp_max=None,
                    zero_is=None, floor_share=None, aliases=True):
        """Apply an operator to a field across every tag matching (cls, path)
        (`aliases=False`: the named tags alone, see find_tags).
        Never raises for missing tags/fields — returns a list of result dicts
        (ok/old/new or ok=False/reason) so a summary can be shown at the end.

        `scale`/`offset` map the STORED value onto the units the typed magnitude is
        expressed in — meaning = scale * stored + offset — and map back afterwards.
        The same setting can be stored differently per game: Halo 1's Starting Health
        *Modifier* is 1 when normal and rises, Halo 2's Starting Health *Damage* is 0
        when normal and falls, so meaning = -stored + 1 there (scale -1, offset 1).
        Doing it as a mapping rather than by flipping the magnitude is what makes '*'
        and '=' come out right: on the base-0 field '*2' was multiplying 0 and
        therefore doing nothing at all. Defaults are the identity, so every other
        field behaves exactly as before.

        `zero_is` covers a different case: a stored 0 that is a PLACEHOLDER rather
        than a real zero, so the operator belongs on what it stands for. Halo 2
        ships Rounds Per Second at 0 on every weapon that fires one round per
        trigger pull where Halo 3 ships 30, and the two behave the same in game;
        Shots Per Fire is 0 on automatic weapons and 1 on the rest. Without this a
        multiply on either is a guaranteed no-op, and the number shown beside the
        field contradicts its Halo 3 counterpart for no reason. Only a value of
        exactly 0 is substituted — a real reading is never touched.

        `floor_share` is a floor that is a SHARE of what the operator found, for a
        field where 0 is not "none" but a switch. An enemy's Rate Of Fire is pulls a
        second and 0 is the HELD trigger, the weapon's own full rate (seen in game,
        reports/u5_ingame_tests.md, test 2): a shrinking step must never land on it,
        and an inverted x2 is x0, five inverted x1.2 are x0. With 0.1 the result
        stops at a tenth of the value found. Only a value above 0 is floored: an
        element that ships 0 stays what it is. A result row carries `'floored': True`
        when the floor decided every element of it that is not 0 -- a further
        shrinking step then writes the same numbers again (review R3a, TR2: Body
        Recharge Time, where 0 switches the recharge off)."""
        ref = f"{cls} {path}"
        tags = self.find_tags(cls, path, aliases)
        if not tags:
            return [{'tag': ref, 'field': field, 'ok': False,
                     'reason': 'not present in this map'}]
        fld = plugin.find(field, block, nth)
        if not fld:
            return [{'tag': ref, 'field': field, 'ok': False,
                     'reason': 'field not found in plugin'}]
        fmt, _ = TYPE_FMT[fld['type']]
        ftype = fld['type']
        is_float = ftype in FLOAT_TYPES or ftype in ANGLE_TYPES
        results = []
        # Two tag paths can resolve to the SAME block, and writing both would apply
        # the operator twice to one struct (*2 landing as *4). Track the byte offsets
        # actually written and skip a tag whose data another has already covered.
        # Deduping by tag base does not catch it -- the bases differ, only the leaf
        # does not.
        written = set()
        for tpath, meta in tags:
            try:
                leaves = self.follow_all(meta, fld['block_offsets'],
                                         fld.get('block_sizes'), index)
                if not leaves:
                    results.append({'tag': f"{cls} {tpath}", 'field': field,
                                    'ok': False, 'reason': 'no populated block element'})
                    continue
                # Two elements of the chain can hold ONE sub-block: the map builder stores
                # identical blocks once, so two firing rows of ai\generic share a Firing Patterns
                # block. The walk then names its elements twice and the operator landed twice on
                # one field (x1.1 as x1.21: Halo 3's General Firing Patterns on the Carbine row).
                # Each element once, in the order found.
                leaves = list(dict.fromkeys(leaves))
                fresh = [b for b in leaves if (b + fld['offset']) not in written]
                if not fresh:
                    results.append({'tag': f"{cls} {tpath}", 'field': field,
                                    'ok': True, 'skip': True,
                                    'reason': 'shares this data with a variant '
                                              'already patched'})
                    continue
                written.update(b + fld['offset'] for b in fresh)
                leaves = fresh
                first_old = first_new = None
                n_clamped = 0
                n_floorable = n_floored = 0
                span = None                     # (lowest, highest) new value of the elements that CAN move
                for base in leaves:                 # patch every selected element
                    off = base + fld['offset']
                    old = raw_to_display(ftype, struct.unpack_from(fmt, self.data, off)[0])
                    # A placeholder 0 stands for zero_is (see the docstring). Done
                    # before the mapping below so the reported `old` is the value the
                    # operator actually worked on, not the stored 0.
                    if zero_is is not None and not old:
                        old = zero_is
                    # operate in display units (deg for angles), in the MEANING the
                    # magnitude is expressed in, then map back (see the docstring)
                    meaning = OP_FUNCS[op](scale * old + offset, value)
                    # Clamp in MEANING units, not stored units — a field declared
                    # 0..1 is a probability whatever the tag happens to store, and
                    # on an inverted mapping (scale -1) the stored bounds are the
                    # other way round. Clamping is silent by design: the point is a
                    # chance of 1.4 or -0.2 never reaching the map, and the summary
                    # already reports the value that was actually written.
                    # ...except that a multiplier never LIFTS a zero: a weapon that
                    # ships 0 Rounds Total Initial stays 0 under `min: 1`, which is
                    # only there to stop a shrinking count reaching 0.
                    if clamp_min is not None and not (op == 'mul' and clamp_min > 0
                                                      and scale * old + offset == 0):
                        meaning = max(meaning, clamp_min)
                    if clamp_max is not None:
                        meaning = min(meaning, clamp_max)
                    if floor_share is not None and scale * old + offset > 0:
                        n_floorable += 1
                        if meaning < floor_share * (scale * old + offset):
                            meaning = floor_share * (scale * old + offset)
                            n_floored += 1
                    new = (meaning - offset) / scale
                    new = float(new) if is_float else round_count(new, old, op, scale, offset, clamp_min, clamp_max)
                    new, was = clamp_to_type(ftype, new)
                    n_clamped += was
                    struct.pack_into(fmt, self.data, off, display_to_raw(ftype, new))
                    if first_old is None:
                        first_old, first_new = old, new
                    # a multiplier never moves a 0: such an element is left out of the span
                    if not (op == 'mul' and scale * old + offset == 0) and isinstance(new, (int, float)):
                        span = (new, new) if span is None else (min(span[0], new), max(span[1], new))
                r = {'tag': f"{cls} {tpath}", 'field': field, 'ok': True,
                     'old': first_old, 'new': first_new}
                if len(leaves) > 1:
                    r['elements'] = len(leaves)
                    if span is not None:
                        # `new` is the FIRST element's; the used-up test needs to know whether every
                        # element that can move sits on the card's limit (review R3b, HJ10)
                        r['new_range'] = span
                if n_clamped:
                    r['clamped'] = n_clamped
                if n_floored and n_floored == n_floorable:
                    # the floor decided EVERY element that is not 0: a further shrinking
                    # step writes these same numbers again (halo_patch marks the row held)
                    r['floored'] = True
                results.append(r)
            except Exception as e:
                results.append({'tag': f"{cls} {tpath}", 'field': field,
                                'ok': False, 'reason': str(e)})
        return results

    def follow(self, meta_off, block_offsets, block_sizes=None, index=0):
        """Walk a reflexive chain from a tag's meta to a leaf struct. Each H1
        reflexive is [count:i32][ptr:u32]. `index` selects the element of the
        INNERMOST block (outer blocks always use element 0); it needs the block's
        element size, so pass block_sizes (parallel to block_offsets)."""
        if not isinstance(index, int):
            # 'all' (or a per-level list) is a follow_all spec. This walker only
            # understands an int, and multiplying a string by the element size used
            # to throw -- swallowed by the callers' except, so every blocked Halo 1
            # field declared `index: "all"` read back as no value at all. A single
            # reader wants one value, so hand back the first populated leaf.
            leaves = self.follow_all(meta_off, block_offsets, block_sizes, index)
            if not leaves:
                raise IndexError('no populated element for index %r' % (index,))
            return leaves[0]
        cur = meta_off
        n = len(block_offsets)
        for i, refl in enumerate(block_offsets):
            ptr = self.u32(cur + refl + 4)
            base = (ptr - self.magic) & 0xFFFFFFFF
            idx = index if i == n - 1 else 0
            size = block_sizes[i] if block_sizes else 0
            cur = base + idx * size
        return cur

    def follow_all(self, meta_off, block_offsets, block_sizes=None, index=0):
        """Like `follow`, but returns EVERY leaf struct selected by `index`
        (see normalize_index_spec). `index` may be an int (legacy: innermost=i),
        'all' (enumerate every element at every level), or a per-level list such
        as [0, 'all']. Reads each reflexive's count and skips empty/short blocks,
        so it returns [] when nothing is populated (never fabricates offsets)."""
        n = len(block_offsets)
        if n == 0:
            return [meta_off]
        sel = normalize_index_spec(index, n)
        cur = [meta_off]
        for i, refl in enumerate(block_offsets):
            size = block_sizes[i] if block_sizes else 0
            nxt = []
            for c in cur:
                count = self.i32(c + refl)
                ptr = self.u32(c + refl + 4)
                if ptr == 0 or count <= 0:
                    continue
                arr = (ptr - self.magic) & 0xFFFFFFFF
                s = sel[i]
                idxs = range(count) if s == 'all' else ([s] if 0 <= s < count else [])
                for idx in idxs:
                    nxt.append(arr + idx * size)
            cur = nxt
        return cur

    def resolve(self, cls, path, field, plugin, block=None, index=0, nth=0):
        """Return (base_offset, field_dict) for a field, or None."""
        meta = self.get_tag_meta(cls, path)
        if meta is None:
            return None
        fld = plugin.find(field, block, nth)
        if not fld:
            return None
        base = self.follow(meta, fld['block_offsets'], fld.get('block_sizes'), index)
        return base, fld

    def read(self, cls, path, field, plugin, block=None, index=0, nth=0):
        r = self.resolve(cls, path, field, plugin, block, index, nth)
        if r is None:
            return None
        base, fld = r
        fmt, _ = TYPE_FMT[fld['type']]
        return raw_to_display(fld['type'], struct.unpack_from(fmt, self.data, base + fld['offset'])[0])

    def read_first(self, cls, path, field, plugin, block=None, index=0, nth=0):
        """Read a field from the first tag matching (cls, path); handles the
        variant '*' form. Returns None if unresolved."""
        tags = self.find_tags(cls, path)
        if not tags:
            return None
        fld = plugin.find(field, block, nth)
        if not fld:
            return None
        try:
            base = self.follow(tags[0][1], fld['block_offsets'], fld.get('block_sizes'), index)
            fmt, _ = TYPE_FMT[fld['type']]
            return raw_to_display(fld['type'], struct.unpack_from(fmt, self.data, base + fld['offset'])[0])
        except Exception:
            return None

    def read_all(self, cls, path, field, plugin, block=None, index=0, nth=0):
        """(tag_path, value) for every tag matching (cls, path) — one entry per
        variant. Skips any that don't resolve. Empty if the field is unknown."""
        fld = plugin.find(field, block, nth)
        if not fld:
            return []
        fmt, _ = TYPE_FMT[fld['type']]
        out = []
        for tpath, meta in self.find_tags(cls, path):
            try:
                base = self.follow(meta, fld['block_offsets'],
                                   fld.get('block_sizes'), index)
                raw = struct.unpack_from(fmt, self.data, base + fld['offset'])[0]
                out.append((tpath, raw_to_display(fld['type'], raw)))
            except Exception:
                pass
        return out

    def read_all_leaves(self, cls, path, field, plugin, block=None, index=0, nth=0):
        """Like read_all, but returns (tag_path, [value per selected leaf]) — every
        element the index spec picks (e.g. index='all' across a multi-element block),
        per variant tag. Variants whose block is empty are omitted. Used to show a
        collapsed effect's full vanilla spread (H1-style per-variant listing extended
        to H2's per-index blocks)."""
        fld = plugin.find(field, block, nth)
        if not fld:
            return []
        fmt, _ = TYPE_FMT[fld['type']]
        out = []
        for tpath, meta in self.find_tags(cls, path):
            vals = []
            for base in self.follow_all(meta, fld['block_offsets'], fld.get('block_sizes'), index):
                try:
                    vals.append(raw_to_display(fld['type'],
                                struct.unpack_from(fmt, self.data, base + fld['offset'])[0]))
                except Exception:
                    pass
            if vals:
                out.append((tpath, vals))
        return out

    def read_tag_field(self, tag_base, field, plugin, block=None, index=0, nth=0):
        """Read a field from a tag by its meta-offset base (mirrors Halo2Map's
        signature so per-tag code can work across both parsers)."""
        fld = plugin.find(field, block, nth)
        if not fld:
            return None
        try:
            base = self.follow(tag_base, fld['block_offsets'], fld.get('block_sizes'), index)
            fmt, _ = TYPE_FMT[fld['type']]
            return raw_to_display(fld['type'], struct.unpack_from(fmt, self.data, base + fld['offset'])[0])
        except Exception:
            return None

    def write_tag_field(self, tag_base, field, value, plugin, block=None, index=0, nth=0):
        """Write a field by meta-offset base (mirrors Halo2Map). Returns old value."""
        fld = plugin.find(field, block, nth)
        if not fld:
            return None
        try:
            base = self.follow(tag_base, fld['block_offsets'], fld.get('block_sizes'), index)
            fmt, _ = TYPE_FMT[fld['type']]
            ftype = fld['type']
            off = base + fld['offset']
            old = raw_to_display(ftype, struct.unpack_from(fmt, self.data, off)[0])
            value = float(value) if (ftype in FLOAT_TYPES or ftype in ANGLE_TYPES) else int(round(value))
            value, _ = clamp_to_type(ftype, value)
            struct.pack_into(fmt, self.data, off, display_to_raw(ftype, value))
            return old
        except Exception:
            return None

    def write(self, cls, path, field, plugin, value, block=None, index=0, nth=0):
        """Write a value into the in-memory buffer (call save() to persist).
        Returns the previous value, or None if unresolved."""
        r = self.resolve(cls, path, field, plugin, block, index, nth)
        if r is None:
            return None
        base, fld = r
        fmt, _ = TYPE_FMT[fld['type']]
        ftype = fld['type']
        off = base + fld['offset']
        old = raw_to_display(ftype, struct.unpack_from(fmt, self.data, off)[0])
        if ftype in FLOAT_TYPES or ftype in ANGLE_TYPES:
            value = float(value)
        else:
            value = int(value)
        struct.pack_into(fmt, self.data, off, display_to_raw(ftype, value))
        return old

    def grow_block(self, tag_base, block_offset, elem_size, new_elems):
        """Append `new_elems` (elem_size-byte blocks) to the reflexive at
        tag_base+block_offset, mirroring Halo2Map.grow_block but for the H1 cache.

        H1 addresses tag data by a magic-relative pointer (offset = ptr - magic) and
        the tag-data blob is the LAST region in the file (index_off + metaSize@0x14
        == EOF), so appending at EOF extends that blob in place: the block is
        relocated there (existing elements copied verbatim, new ones after), the
        reflexive repointed with the higher count, and the header meta size@0x14 and
        file size@0x08 grown. Every existing pointer is magic-relative and unmoved,
        so nothing else needs fixing; the old element bytes are orphaned. Element
        bytes are copied verbatim — embedded tagRefs keep their idents and any child
        reflexive pointers keep addressing the unmoved child data, so a caller
        copying a subtree must fix those pointers up itself. Returns the new block's
        file offset. save() must follow.

        H1 has no segment-alignment rule (unlike H2), but pointer targets are padded
        to 4 bytes. NOTE: restructures the map; verify MCC loads a grown map."""
        if any(len(e) != elem_size for e in new_elems):
            raise ValueError("every new element must be elem_size bytes")
        if not new_elems:
            raise ValueError("no elements to append")
        count = self.u32(tag_base + block_offset)
        old_ptr = self.u32(tag_base + block_offset + 4)
        existing = b'' if count == 0 else \
            bytes(self.data[(old_ptr - self.magic) & 0xFFFFFFFF:
                            ((old_ptr - self.magic) & 0xFFFFFFFF) + count * elem_size])
        blob = existing + b''.join(bytes(e) for e in new_elems)
        total = count + len(new_elems)
        delta = (len(blob) + 3) & ~3
        new_off = len(self.data)
        self.data += blob + bytearray(delta - len(blob))
        ptr = (new_off + self.magic) & 0xFFFFFFFF
        struct.pack_into('<I', self.data, tag_base + block_offset, total)      # count
        struct.pack_into('<I', self.data, tag_base + block_offset + 4, ptr)    # ptr
        meta_size = self.u32(0x14) + delta
        file_size = self.u32(0x08) + delta
        struct.pack_into('<I', self.data, 0x14, meta_size)
        struct.pack_into('<I', self.data, 0x08, file_size)
        return new_off

    def append_raw(self, blob):
        """Append raw bytes to the tag-data blob at EOF (4-aligned), growing the
        header meta size@0x14 and file size@0x08. Returns the new bytes' file
        offset; address them with a magic-relative pointer (off + magic). Used to
        relocate a child sub-block so a copied element can own its own copy instead
        of pointing into another tag. save() must follow."""
        delta = (len(blob) + 3) & ~3
        new_off = len(self.data)
        self.data += bytes(blob) + bytearray(delta - len(blob))
        struct.pack_into('<I', self.data, 0x14, self.u32(0x14) + delta)
        struct.pack_into('<I', self.data, 0x08, self.u32(0x08) + delta)
        return new_off

    def save(self, out_path):
        if getattr(self, 'readonly', False):
            raise ValueError('this map was opened read-only')
        with open(out_path, 'wb') as f:
            f.write(self.data)


if __name__ == '__main__':
    import sys
    map_path = sys.argv[1] if len(sys.argv) > 1 else \
        r"C:\Program Files (x86)\Steam\steamapps\common\Halo The Master Chief Collection\halo1\maps\a10.map"
    plugin_path = sys.argv[2] if len(sys.argv) > 2 else \
        r"F:\SteamLibrary\steamapps\common\HCEEK\Assembly-1-2023-11-29-1702446457\Plugins\Halo1\matg.xml"
    m = HaloMap(map_path)
    print(f"map={Path(map_path).name} version={m.version} tags={m.tag_count} magic={m.magic:#x}")
    pl = Plugin(plugin_path)
    print(f"plugin fields parsed: {len(pl.fields)}")
    for diff in ('Easy', 'Normal', 'Hard', 'Impossible'):
        v = m.read('matg', 'globals\\globals', f'{diff} Enemy Damage', pl, block='Difficulty')
        print(f"  {diff} Enemy Damage = {v}")
