r"""Halo 1: what weapons the AI carries -- the patch-time pass (2026-10-02).

Everything here is measured in game on b30 first (memory halo1-enemy-weapon-teaching):
  * an actor variant's (actv) Weapon tagref (+0x64) alone decides an AI's weapon;
  * a weapon whose animation LABEL the biped's antr lacks in its STAND stance falls back
    to the biped's default weapon -- teaching the label (a copy of a similar weapon
    type) fixes it (Grunt + AR, Elite + AR);
  * a weapon clone has to be a tag BUILT into the level (adding one to a finished map
    crashes it), so every level carries 20 generic SLOTS (characters\enhancer\slot NN,
    sprint_toolkit/h1_variant_slots.py) the patcher fills: source variant's struct +
    new weapon + the firing block of the most similar variant in the WHOLE GAME that
    already carries the weapon + a major-variant link to a second slot;
  * spawns are moved by the Starting Locations' actor-type override.

Two features use it (user, 2026-10-02):
  OPTION 1  every enemy variant carrying player 1's or player 2's STARTING weapon is
            replaced: by an existing variant of the same enemy with another weapon if
            the level has one, else by a slot taught the enemy's fallback weapon (the
            Options dropdown; Auto picks the weapon that enemy carries most across the
            game). Per-enemy switch. Runs FIRST, so cards always win.
  OPTION 2  cards 'Armed: <weapon>' per enemy type (Allies: Marines): each pick moves
            10% more of that enemy's spawns onto a variant carrying the weapon. Above
            100% in total the shares are weights.

Filled slots must look like their enemy to the rest of the patch: the map is told an
ALIAS for each ('<source> with <weapon>', the clone naming), and HaloMap.find_tags
matches actv lookups against aliases -- so 'characters\grunt\*' cards and the Grunt
colour rows reach a Grunt slot, and '*plasma pistol' cards do not reach an AR one.
"""
import json
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLKIT = os.path.join(HERE, 'sprint_toolkit')
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)

import h1_variants as hv          # noqa: E402  (layout constants, ranking helpers)
import h1_variant_slots as vs     # noqa: E402
import h1_teach_weapon as tw      # noqa: E402

BS = chr(92)
GAME = 'Halo 1'
INDEX_FILE = os.path.join(HERE, 'h1_actv_index.json')
INDEX_VERSION = 3            # bump when an index entry gains a field (2: 'spawns', 3: level
                             # named without '.map.bak')

# enemy type -> unit (bipd) path keywords. Checked in order: the Flood combat forms
# carry 'elite' / 'human' in their names, so they come before the Elite.
ENEMY_UNITS = (
    ('Flood Combat Form', ('floodcombat',)),
    ('Grunt', ('grunt',)),
    ('Jackal', ('jackal',)),
    ('Elite', ('elite',)),
    ('Hunter', ('hunter',)),
    ('Sentinel', ('sentinel',)),
    ('Marine', ('marine',)),
)
# no weapon to give, or a scripted set-piece rather than a combatant
EXCLUDED_UNITS = ('infection', 'carrier', 'cyborg', 'captain', 'wounded', 'sitting')
ENEMIES = [e for e, _k in ENEMY_UNITS if e != 'Marine']
# animation types to copy when teaching a label, most similar first
TEACH_DONORS = ('pr', 'ar', 'pp', 'ne', 'hp', 'sg')

# MELEE for a melee-only weapon (the energy sword; weap +0x308 bit 15 'AIs Use Weapon
# Melee Damage') on a unit that cannot melee. Measured on b30 (2026-10-06, two boots):
# Grunt / Jackal / Marine graphs have no 'melee' animation (weapon-class slot 39) in any
# class -- sword Grunts charged and stood -- and their bipeds no Melee Damage (+0x288):
# with a stand-in animation they swung for no damage; with a melee damage ref as well,
# the hits hurt. So: a FASTER COPY of the unit's own arm swing (throw-grenade, else
# signal-attack, else warn) becomes the melee of every class holding the weapon's label,
# and an empty biped Melee Damage takes the weapon's own melee damage effect.
WEAP_FLAGS, AI_WEAPON_MELEE = 0x308, 1 << 15
WEAP_MELEE_DAMAGE = 0x394                  # 'Player Melee Damage' tagref
BIPD_MELEE_DAMAGE = 0x288
CLASS_ANIMS, SLOT_MELEE = 0x98, 39
# a weapon TYPE (label) element: label, pad, its animations reflexive (2-byte indices: reload 1
# / 2, chamber 1 / 2, fire 1 / 2, charged 1 / 2, melee, ...)
TYPE_ANIMS, TYPE_FIRE, TYPE_MELEE = 0x30, (4, 5), 8
# throw-grenade, WARN, signal-attack. Warn before signal-attack since the Gravity Hammer's Armed
# test 10 (user: 'the Jackal is still animationless'): Jackals have no throw-grenade, and their
# signal-attack is a pointing gesture -- its weapon hand travels 0.12 / 0.13 / 0.07 wu (x / y / z;
# fp_render.anim_pose) and, sped up to 28 frames, reads as no swing. Warn: 0.29 / 0.15 / 0.27
STAND_IN_SLOTS = (20, 34, 33)
#: Enemies whose biped graph has NO melee animation in any class and no stand-in to copy
#: one from (every STAND_IN_SLOTS entry -1): the Sentinel (kit
#: characters\sentinel\sentinel.model_animations, 48 slots, 20/33/34/39 all -1 in stand,
#: crouch and alert). A melee-only weapon would leave them unable to attack at all, so
#: the Armed offers skip the pair (halo_enhancer.armed_cards) and the patch refuses it
#: (Level.melee_blocked) -- review U3 B4.
NO_MELEE_ENEMIES = ('Sentinel',)
#: Weapons whose AI carriers may only melee: the energy sword (weap +0x308 bit 15 'AIs
#: Use Weapon Melee Damage') and the ports that swing on the trigger (fire_anim 'melee').
STOCK_MELEE_ONLY = (BS.join(('weapons', 'energy sword', 'energy sword')),)
MELEE_FRAMES = 28                          # the Elite's sword melee is 28-35 frames


def enemy_of_unit(unit):
    u = (unit or '').lower()
    if any(k in u for k in EXCLUDED_UNITS):
        return None
    for enemy, keys in ENEMY_UNITS:
        if any(k in u for k in keys):
            return enemy
    return None


# ----------------------------------------------------------------------------- index
def build_index(map_paths, open_map):
    """Every actv in the game (from the given level files): name, unit, weapon,
    major (+ its weapon), traits and raw bytes. Cached in INDEX_FILE, keyed by the
    files' size and mtime, because opening all ten levels per patch is slow."""
    key = [INDEX_VERSION] + [[p, os.path.getsize(p), int(os.path.getmtime(p))]
                             for p in map_paths if os.path.exists(p)]
    try:
        with open(INDEX_FILE, encoding='utf-8') as f:
            cached = json.load(f)
        if cached.get('key') == key:
            return cached['actv']
    except Exception:
        pass
    out = []
    for p, _s, _t in key[1:]:
        m = open_map(p, GAME)
        tags = dict(m.find_tags('actv', '*'))
        # how often each variant actually spawns on this level (a promoted major
        # counts through its minor) -- 'used' means spawned, not merely shipped
        spawned = {}
        lv_s = _scnr(m)
        pal = hv._elems(m, lv_s + hv.S_PALETTE, hv.S_PAL_SZ) if lv_s is not None else []
        names = [m.tag_name_by_id(m.u32(x + 0xC)) for x in pal]
        for enc in hv._elems(m, lv_s + hv.S_ENC, hv.S_ENC_SZ) if lv_s is not None else []:
            for sq in hv._elems(m, enc + hv.SQ, hv.SQ_SZ):
                t = struct.unpack_from('<h', m.data, sq + hv.SQ_TYPE)[0]
                for sl in hv._elems(m, sq + hv.SL, hv.SL_SZ):
                    ov = struct.unpack_from('<h', m.data, sl + hv.SL_TYPE)[0]
                    i = ov if ov >= 0 else t
                    if 0 <= i < len(names) and names[i]:
                        spawned[names[i]] = spawned.get(names[i], 0) + 1
        for name, b in tags.items():
            low = name.lower()
            if low.startswith('characters' + BS + 'enhancer' + BS) or hv.CLONE_SEP in name:
                continue
            maj = hv._ref_name(m, b, hv.REF_MAJOR)
            mb = tags.get(maj)
            # 'a10.map.bak' and 'a10.map' are one level: the name must not change when
            # the level gains its baseline, or the fingerprint moves after every patch
            out.append({'level': os.path.basename(p).split('.')[0], 'name': name,
                        'spawns': spawned.get(name, 0),
                        'unit': hv._ref_name(m, b, hv.REF_UNIT),
                        'weapon': hv._ref_name(m, b, hv.REF_WEAPON),
                        'major': maj,
                        'major_weapon': hv._ref_name(m, mb, hv.REF_WEAPON) if mb is not None else None,
                        'traits': hv._floats(m, b, hv.TRAITS),
                        'bytes': bytes(m.data[b:b + hv.ACTV_SIZE]).hex(),
                        'major_bytes': bytes(m.data[mb:mb + hv.ACTV_SIZE]).hex() if mb is not None else None})
    try:
        with open(INDEX_FILE, 'w', encoding='utf-8') as f:
            json.dump({'key': key, 'actv': out}, f)
    except Exception:
        pass
    return out


PROFILE_FILE = os.path.join(HERE, 'ai_firing_profiles.json')


def profiles():
    """Firing profiles for PORTED weapons nobody in Halo 1 carries
    (sprint_toolkit/ai_firing_profile.py): {weapon path: {'source', 'fields'}}."""
    try:
        with open(PROFILE_FILE, encoding='utf-8') as f:
            return json.load(f).get(GAME, {})
    except Exception:
        return {}


def used_weapons_cached():
    """used_weapons from the cached index file AS IT IS, without checking that it
    matches today's maps -- for drawing cards, where reading ten maps would stall the
    window. None when there is no cache yet (the patch step checks for real)."""
    try:
        with open(INDEX_FILE, encoding='utf-8') as f:
            return used_weapons(json.load(f)['actv'])
    except Exception:
        return None


def used_weapons(index):
    """Weapons some character in the game actually SPAWNS with. The Flood combat
    flamethrower variants ship but are never placed -- an Armed: Flamethrower card was
    a mess in game (user, 2026-10-02) -- so those do not count."""
    # ...plus every PORTED weapon that has a firing profile to stand in for a donor
    return {e['weapon'] for e in index if e['weapon'] and e.get('spawns')} | set(profiles())


def _scnr(m):
    import halo_patch
    return halo_patch._scnr_base(m)


def best_donor(index, weapon, unit, traits):
    """(minor bytes, major bytes, name) of the most similar variant carrying `weapon`:
    same biped first, then the same family (biped name shares the character's), then
    the closest non-weapon numbers; a minor+major pair (major on the SAME weapon) is
    preferred. Scripted set-pieces never donate. None if nobody carries it."""
    fam = [w for w in (unit or '').rsplit(BS, 1)[-1].replace('_', ' ').split() if len(w) > 3]
    best = None
    seen = set()
    for e in index:
        if e['weapon'] != weapon or e['name'] in seen:
            continue
        if any(k in e['name'].lower() for k in ('wounded', 'sitting', 'cinematic')):
            continue
        seen.add(e['name'])
        score = 0.0 if e['unit'] == unit else 1.0
        if e['unit'] != unit and fam and any(w in (e['unit'] or '').lower() for w in fam):
            score -= 0.5
        score += hv._distance(e['traits'], traits)
        major = e['major_bytes'] if e['major_weapon'] == weapon else None
        if major is None:
            score += 0.1
        if best is None or score < best[0] or (score == best[0] and e['name'] < best[3]):
            best = (score, bytes.fromhex(e['bytes']), bytes.fromhex(major) if major else None, e['name'])
    # (minor, major, name, score) -- deterministic, so two co-op machines agree
    return best[1:] + (best[0],) if best else None


# ports whose BALANCED box is on in this patch (apply's spec 'balanced'): their firing
# profile's `balanced_fields` (the Armed Weapon Damage Modifier rule, ai_firing_profile
# wdm_rule) go over `fields`. Absent -> the default fields, as before.
BALANCED = set()


def _fields(prof, weapon):
    f = dict(prof.get('fields') or {})
    if weapon in BALANCED:
        f.update(prof.get('balanced_fields') or {})
    return f or None


def donor_for(m, index, weapon, unit, traits, forced=None):
    """(minor bytes, major bytes, description, profile fields or None).

    A character in the game that carries the weapon, if there is one (best_donor);
    otherwise -- a PORTED weapon -- the best donor among weapons sharing its animation
    LABEL (the SAW is 'ar', so an AR carrier), with the weapon's firing profile to be
    written over it."""
    pv = profiles().get(weapon) or {}
    if pv.get('donor_variant'):
        # the PORT's own fixed donor (firing profile 'donor_variant', the Beam Rifle): data,
        # so both co-op machines agree; it wins over a saved choice
        forced = pv['donor_variant']
    if forced:
        # a SAVED choice (presets / the shared run) wins, so both co-op machines clone
        # from the same donor whatever their own ranking would say
        e = next((e for e in index if e['name'] == forced), None)
        if e is not None:
            major = e['major_bytes'] if e['major_weapon'] == e['weapon'] else None
            prof = profiles().get(weapon) if e['weapon'] != weapon else None
            return (bytes.fromhex(e['bytes']), bytes.fromhex(major) if major else None,
                    e['name'] + (' + ' + _prof_desc(prof) if prof else ''),
                    _fields(prof, weapon) if prof else None)
    d = best_donor(index, weapon, unit, traits)
    if d:
        return d[0], d[1], d[2], None
    prof = profiles().get(weapon)
    if prof and prof.get('donor_weapon'):
        # a SAME-GAME profile (ai_firing_profile.py --donor-weapon): fire like the best
        # character carrying that weapon -- Halo 1's Sentinel Beam ('sb', a label no one
        # else has) like Halo 1's own Sentinel, whose beam it replaces
        d = best_donor(index, prof['donor_weapon'], unit, traits)
        if d:
            return d[0], d[1], '%s + %s' % (d[2], _prof_desc(prof)), _fields(prof, weapon)
    label = m.weapon_label(weapon)
    if not prof or not label:
        return None
    same = sorted(w for w in {e['weapon'] for e in index if e['weapon']}
                  if m.tag_id(('weap', w)) is not None and m.weapon_label(w) == label)
    best = None
    for w in same:                      # sorted + lowest score: the same on every machine
        d = best_donor(index, w, unit, traits)
        if d and (best is None or d[3] < best[3]):
            best = d
    if best is None:
        return None
    # the FULL donor path stays first: it is what gets saved and looked up again
    return best[0], best[1], '%s + %s' % (best[2], _prof_desc(prof)), _fields(prof, weapon)


def _prof_desc(prof):
    """'Halo 4 storm_lmg profile' from a profile's source line."""
    src = prof.get('source', '?').split(' (')[0]
    return '%s %s profile' % (' '.join(src.split()[:2]), src.rsplit(BS, 1)[-1])


def short_donor(d):
    """A donor description with its path cut to the variant name (patch log only)."""
    head, _sep, tail = str(d).partition(' + ')
    return head.rsplit(BS, 1)[-1] + (' + ' + tail if tail else '')


def write_profile(m, base, fields):
    """Store a firing profile's rows on the slot at `base`. A row at 0x0 -- the actv Flags
    word -- switches ONLY 'Cannot Use Ranged Weapons' (hv.NO_RANGED): the slot copies its
    SOURCE variant's flags (Active Camouflage bit 4 of the stealth Elites and the Assassins
    skull, stay-with-friends...), and the Gravity Hammer's raw `0x0 = 0` row stored over
    them cleared every one (review U3 B7). The row still does what it was for: clearing the
    bit its sword-commander donor carries, so the carriers pull the trigger."""
    for off, (fmt, value, _name) in (fields or {}).items():
        o = int(off, 16)
        if o == hv.FLAGS:
            cur = struct.unpack_from('<I', m.data, base + o)[0]
            value = (cur & ~hv.NO_RANGED) | (int(value) & hv.NO_RANGED)
            fmt = '<I'
        struct.pack_into(fmt, m.data, base + o, value)


# actv Drop Weapon Loaded / Loaded Max (f32) and Ammo / Ammo Max (i16): what the Famine
# skull halves (halo_patch._apply_famine). They sit inside the FIRING span apply_donor
# copies from the PRISTINE donor index, and a profile's rows are absolute too, so a
# filled slot would drop full ammo under Famine -- the factor is applied again here.
DROP_FIELDS = ((0x1D8, '<f'), (0x1DC, '<f'), (0x1E0, '<h'), (0x1E2, '<h'))


def famine_fields(m, bases, factor):
    """Scale the drop fields of the filled slots at `bases` by Famine's `factor`
    (halo_patch._apply_famine's rule: zeros stay, an int rounds but never reaches 0).
    Returns a note, or None when Famine is off."""
    if not factor:
        return None
    for b in bases:
        for off, fmt in DROP_FIELDS:
            v = struct.unpack_from(fmt, m.data, b + off)[0]
            if not v:
                continue
            nv = v * factor
            if isinstance(v, int):
                nv = int(round(nv)) or (1 if v > 0 else -1)
            struct.pack_into(fmt, m.data, b + off, nv)
    return 'Famine drops x%g' % factor


def index_fingerprint(index):
    """A short, order-free code for the donor index: two machines whose codes match
    built their clones from the same donors (co-op patch codes)."""
    import hashlib
    h = hashlib.sha1()
    for e in sorted(index, key=lambda e: (e['level'], e['name'])):
        h.update(('%s|%s|%s|' % (e['level'], e['name'], e['bytes'])).encode('latin-1'))
    return h.hexdigest()[:8]


def carried_weapons(index, enemy):
    """Weapons this enemy type carries anywhere in the game, most common first."""
    from collections import Counter
    c = Counter(e['weapon'] for e in index if e['weapon'] and enemy_of_unit(e['unit']) == enemy)
    return [w for w, _n in c.most_common()]


def auto_fallbacks(lv, index, enemy, unit):
    """The 'Auto' fallback order for an enemy with no other-weapon variant on the
    level: weapons it carries elsewhere in the game (most common first), then weapons
    its STAND animations already cover (no teaching), then every weapon on the level
    (taught from the closest animation set). Vanilla Jackals only ever carry the plasma
    pistol, so the second step is what gives them the needler."""
    out = list(carried_weapons(index, enemy))
    labels = set()
    bipd = dict(lv.m.find_tags('bipd', unit or '-')).get(unit)
    antr = hv._ref_name(lv.m, bipd, 0x38) if bipd is not None else None
    for _p, base in lv.m.find_tags('antr', antr or '-'):
        labels = {l for ul, _u, _c, _w, ls in tw.walk(lv.m, base) if ul == 'stand' for l in ls}
    weapons = [p for p, _o in lv.m.find_tags('weap', '*')
               if p.lower().startswith('weapons' + BS)]
    out += [w for w in weapons if lv.m.weapon_label(w) in labels and w not in out]
    out += [w for w in weapons if w not in out]
    return out


# ----------------------------------------------------------------------------- map
class Level:
    """One H1 map's actor palette, spawns and slots, with the bookkeeping to move
    spawns between variants."""

    def __init__(self, m, hp):
        self.m, self.hp = m, hp
        self.s = hp._scnr_base(m)
        self.tags = dict(m.find_tags('actv', '*'))
        self.pal = hv._elems(m, self.s + hv.S_PALETTE, hv.S_PAL_SZ)
        self.pal_names = [m.tag_name_by_id(m.u32(p + 0xC)) for p in self.pal]
        self.rescan()
        self.free_slots = [i for i in range(1, vs.SLOTS_PER_LEVEL + 1)
                           if vs.slot_path(i) in self.tags]
        self.alias = {}                        # slot path -> '<source> with <weapon>'
        self.clones = {}                       # (source, weapon) -> palette index
        self.moved = set()                     # spawn offsets a card already moved
        self.log = []                          # (slot, alias, donor) per filled slot
        self.forced = {}                       # 'source||weapon' -> saved donor name
        self.chosen = {}                       # ...and what this patch used
        self.famine = None                     # Famine's drop factor while the skull is on

    def rescan(self):
        """Re-read every spawn's variant -- after another pass (h1_species_swap) moved
        squads, which shares this Level so its slots and aliases stay known."""
        m = self.m
        self.spawns = []                       # [start location offset, palette index]
        for enc in hv._elems(m, self.s + hv.S_ENC, hv.S_ENC_SZ):
            for sq in hv._elems(m, enc + hv.SQ, hv.SQ_SZ):
                t = struct.unpack_from('<h', m.data, sq + hv.SQ_TYPE)[0]
                for sl in hv._elems(m, sq + hv.SL, hv.SL_SZ):
                    ov = struct.unpack_from('<h', m.data, sl + hv.SL_TYPE)[0]
                    self.spawns.append([sl, ov if ov >= 0 else t])

    def ref(self, name, what):
        return hv._ref_name(self.m, self.tags[name], what) if name in self.tags else None

    def palette_index(self, name):
        """Palette index of actv `name`, appending it if the palette lacks it."""
        if name in self.pal_names:
            return self.pal_names.index(name)
        ref = bytearray(16)
        ref[0:4] = b'vtca'
        struct.pack_into('<I', ref, 4, self.m.tag_name_ptr(('actv', name)))
        struct.pack_into('<I', ref, 0xC, self.m.tag_id(('actv', name)))
        self.m.grow_block(self.s, hv.S_PALETTE, hv.S_PAL_SZ, [bytes(ref)])
        self.pal = hv._elems(self.m, self.s + hv.S_PALETTE, hv.S_PAL_SZ)
        self.pal_names.append(name)
        return len(self.pal_names) - 1

    def spawns_of(self, pal_idx):
        return [sp for sp in self.spawns if sp[1] == pal_idx]

    def move(self, spawn, pal_idx):
        struct.pack_into('<h', self.m.data, spawn[0] + hv.SL_TYPE, pal_idx)
        spawn[1] = pal_idx

    def enemy_of_index(self, i):
        n = self.pal_names[i] if 0 <= i < len(self.pal_names) else None
        if not n or n.lower().startswith('characters' + BS + 'enhancer' + BS):
            src = self.alias.get(n)
            return enemy_of_unit(self.ref(src.split(hv.CLONE_SEP)[0], hv.REF_UNIT)) if src else None
        return enemy_of_unit(self.ref(n, hv.REF_UNIT))

    def weapon_of_index(self, i):
        return self.ref(self.pal_names[i], hv.REF_WEAPON)

    def actor_of_index(self, i):
        """The actor tag behind palette index `i` (a slot through its alias): the KIND of
        actor. Stealth Elites, spec-ops and Commanders share one biped but not an actor."""
        n = self.pal_names[i] if 0 <= i < len(self.pal_names) else None
        if n and n.lower().startswith('characters' + BS + 'enhancer' + BS):
            src = self.alias.get(n)
            n = src.split(hv.CLONE_SEP)[0] if src else None
        return self.ref(n, hv.REF_ACTOR) if n else None

    # --- teaching
    def ensure_label(self, unit, weapon):
        """Make sure the unit's antr has the weapon's label in its STAND stance.
        Returns a note, or None when nothing was needed."""
        label = self.m.weapon_label(weapon)
        bipd = dict(self.m.find_tags('bipd', unit or '-')).get(unit)
        antr = hv._ref_name(self.m, bipd, 0x38) if bipd is not None else None
        for _p, base in self.m.find_tags('antr', antr or '-'):
            stand = {l for ul, _u, _c, _w, ls in tw.walk(self.m, base) if ul == 'stand' for l in ls}
            if not label or label in stand:
                return None
            donor = next((d for d in TEACH_DONORS if d in stand), None)
            if donor is None:
                return 'no animation set to copy for %r' % label
            n = tw.teach(self.m, base, donor, label)
            return 'taught %r (from %r, %d classes)' % (label, donor, n)
        return None

    def ensure_fire_anim(self, unit, weapon):
        """`fire_anim` 'melee' (the Gravity Hammer, Armed test 9: 'they use the fire trigger now,
        but no longer swing -- the explosion happens without an animation'): the label's FIRE
        animations (weapon type slots 4 / 5) = its melee (type slot 8, else the class's slot
        39, which ensure_melee fills for a unit without one). teach() copied the label's type
        element from its donor (`pr`), so its animation list is the DONOR's: a private copy
        first, or the plasma rifle would swing too."""
        if fire_anim(weapon) != 'melee':
            return None
        bipd = dict(self.m.find_tags('bipd', unit or '-')).get(unit)
        if bipd is None:
            return None
        label = self.m.weapon_label(weapon)
        antr = hv._ref_name(self.m, bipd, 0x38)
        done = self.__dict__.setdefault('_fire_as_melee', set())
        if (antr, label) in done:
            return None
        n = 0
        for _p, base in self.m.find_tags('antr', antr or '-'):
            for _ul, _u, _cn, w, labs in tw.walk(self.m, base):
                if label not in labs:
                    continue
                t = tw._elems(self.m, w + tw.TYPES, tw.TYPE_SZ)[labs.index(label)]
                cls = tw._elems(self.m, w + CLASS_ANIMS, 2)
                typ = [_i16(self.m, e) for e in tw._elems(self.m, t + TYPE_ANIMS, 2)]
                melee = typ[TYPE_MELEE] if len(typ) > TYPE_MELEE and typ[TYPE_MELEE] >= 0 else (
                    _i16(self.m, cls[SLOT_MELEE]) if len(cls) > SLOT_MELEE else -1)
                if melee < 0:
                    continue

                def edit(els, melee=melee):
                    while len(els) < TYPE_FIRE[-1] + 1:
                        els.append(bytearray(struct.pack('<h', -1)))
                    for k in TYPE_FIRE:
                        struct.pack_into('<h', els[k], 0, melee)
                n_el = max(len(typ), TYPE_FIRE[-1] + 1)
                _own_block(self.m, t, TYPE_ANIMS, 2, edit)
                struct.pack_into('<i', self.m.data, t + TYPE_ANIMS, n_el)
                n += 1
        done.add((antr, label))
        return 'fire = melee swing in %d class(es)' % n if n else None

    def melee_blocked(self, unit, weapon):
        """Why `unit` cannot carry the melee-only `weapon`, or None. ensure_melee gives a
        biped a swing by copying a stand-in animation (STAND_IN_SLOTS) into the class's
        melee slot; a graph with neither a melee nor a stand-in in ANY class (the
        Sentinel's) gets nothing, and its carriers -- 'Cannot Use Ranged Weapons' from the
        donor -- could not attack at all (review U3 B4). Decided BEFORE a slot is spent."""
        wb = dict(self.m.find_tags('weap', weapon)).get(weapon)
        if wb is None or not self.m.u32(wb + WEAP_FLAGS) & AI_WEAPON_MELEE:
            return None
        bipd = dict(self.m.find_tags('bipd', unit or '-')).get(unit)
        antr = hv._ref_name(self.m, bipd, 0x38) if bipd is not None else None
        for _p, base in self.m.find_tags('antr', antr or '-'):
            for _ul, _u, _cn, w, _labs in tw.walk(self.m, base):
                slots = tw._elems(self.m, w + CLASS_ANIMS, 2)
                for k in (SLOT_MELEE,) + STAND_IN_SLOTS:
                    if len(slots) > k and _i16(self.m, slots[k]) >= 0:
                        return None
        return 'no melee animation for %s: it could not attack with the %s' % (
            (unit or '?').rsplit(BS, 1)[-1], weapon.rsplit(BS, 1)[-1])

    def ensure_melee(self, unit, weapon):
        """Give `unit` a melee for a melee-only `weapon` (see MELEE_FRAMES). A note, or
        None when nothing was needed."""
        wb = dict(self.m.find_tags('weap', weapon)).get(weapon)
        if wb is None or not self.m.u32(wb + WEAP_FLAGS) & AI_WEAPON_MELEE:
            return None
        bipd = dict(self.m.find_tags('bipd', unit or '-')).get(unit)
        if bipd is None:
            return None
        notes = []
        if hv._ref_name(self.m, bipd, BIPD_MELEE_DAMAGE) is None:
            ref = bytes(self.m.data[wb + WEAP_MELEE_DAMAGE:wb + WEAP_MELEE_DAMAGE + 16])
            if hv._ref_name(self.m, wb, WEAP_MELEE_DAMAGE):
                self.m.data[bipd + BIPD_MELEE_DAMAGE:bipd + BIPD_MELEE_DAMAGE + 16] = ref
                notes.append('melee damage %s' % hv._ref_name(self.m, wb, WEAP_MELEE_DAMAGE)
                             .rsplit(BS, 1)[-1])
        label = self.m.weapon_label(weapon)
        antr = hv._ref_name(self.m, bipd, 0x38)
        done = self.__dict__.setdefault('_melee_copies', {})
        for _p, base in self.m.find_tags('antr', antr or '-'):
            n = 0
            for _ul, _u, _cn, w, labs in tw.walk(self.m, base):
                if label not in labs:
                    continue
                slots = tw._elems(self.m, w + CLASS_ANIMS, 2)
                if len(slots) <= SLOT_MELEE or _i16(self.m, slots[SLOT_MELEE]) >= 0:
                    continue
                src = next((_i16(self.m, slots[k]) for k in STAND_IN_SLOTS
                            if len(slots) > k and _i16(self.m, slots[k]) >= 0), None)
                if src is None:
                    continue
                if (antr, src) not in done:
                    done[(antr, src)] = _fast_copy(self.m, base, src, MELEE_FRAMES)
                    base = dict(self.m.find_tags('antr', antr))[antr]   # block moved
                struct.pack_into('<h', self.m.data, slots[SLOT_MELEE], done[(antr, src)])
                n += 1
            if n:
                notes.append('melee animation in %d class(es)' % n)
        return ', '.join(notes) or None

    # --- clones
    def clone(self, source, weapon, index):
        """Palette index of a variant like `source` carrying `weapon`: an existing
        variant of the same biped already carrying it, else a filled slot pair.
        Returns (index, note) or (None, reason)."""
        key = (source, weapon)
        if key in self.clones:
            return self.clones[key], None
        unit = self.ref(source, hv.REF_UNIT)
        actor = self.ref(source, hv.REF_ACTOR)
        existing = [n for n, b in self.tags.items()
                    if not n.lower().startswith('characters' + BS + 'enhancer' + BS)
                    and hv._ref_name(self.m, b, hv.REF_UNIT) == unit
                    and hv._ref_name(self.m, b, hv.REF_ACTOR) == actor
                    and hv._ref_name(self.m, b, hv.REF_WEAPON) == weapon
                    and not any(k in n.lower() for k in ('wounded', 'sitting', 'cinematic'))
                    and n not in {hv._ref_name(self.m, x, hv.REF_MAJOR) for x in self.tags.values()}]
        if existing:
            existing.sort(key=lambda n: -len(self.spawns_of(self.pal_names.index(n)))
                          if n in self.pal_names else 0)
            idx = self.palette_index(existing[0])
            self.clones[key] = idx
            return idx, 'existing variant %s' % existing[0].rsplit(BS, 1)[-1]
        weref = hv._weapon_ref(self.m, weapon)
        if weref is None:
            return None, 'the level has no %s' % weapon.rsplit(BS, 1)[-1]
        major = self.ref(source, hv.REF_MAJOR)
        need = 2 if major in self.tags else 1
        blocked = self.melee_blocked(unit, weapon) or (
            self.melee_blocked(self.ref(major, hv.REF_UNIT), weapon) if need == 2 else None)
        if blocked:
            return None, blocked
        if len(self.free_slots) < need:
            return None, 'no free variant slot (%d left)' % len(self.free_slots)
        donor = donor_for(self.m, index, weapon, unit,
                          hv._floats(self.m, self.tags[source], hv.TRAITS),
                          self.forced.get(source + '||' + weapon))
        if donor:
            self.chosen[source + '||' + weapon] = donor[2].split(' + ')[0]
        dmin, dmaj = (donor[0], donor[1] or donor[0]) if donor else (None, None)
        prof = donor[3] if donor else None
        dname = donor[2] if donor else 'itself (no donor)'
        major_ref = None
        bases = []
        if need == 2:
            ms = self.free_slots.pop(0)
            bases.append(vs.fill_slot(self.m, ms, self.tags[major], weref, dmaj))
            write_profile(self.m, bases[-1], prof)
            major_ref = vs.slot_ref(self.m, ms)
            self.alias[vs.slot_path(ms)] = major + hv.CLONE_SEP + weapon.rsplit(BS, 1)[-1]
            self.log.append((ms, self.alias[vs.slot_path(ms)], dname))
        sl = self.free_slots.pop(0)
        bases.append(vs.fill_slot(self.m, sl, self.tags[source], weref, dmin, major_ref))
        write_profile(self.m, bases[-1], prof)
        famine = famine_fields(self.m, bases, self.famine)
        skill = species_skill_rule(self.m, ([(bases[0], major, dmaj)] if need == 2 else [])
                                   + [(bases[-1], source, dmin)], weapon, index)
        rule = '; '.join(x for x in (skill, grunt_rate_rule(self.m, bases, unit, weapon), famine)
                         if x) or None
        units = ([self.ref(major, hv.REF_UNIT)] if need == 2 else []) + [unit]
        swap, shield_note = jackal_shield_rule(self.m, bases, units, weapon)
        flags_note = actor_flag_rule(self.m, bases, weapon)
        self.alias[vs.slot_path(sl)] = source + hv.CLONE_SEP + weapon.rsplit(BS, 1)[-1]
        self.log.append((sl, self.alias[vs.slot_path(sl)], dname))
        # a major has a biped of its own (Jackal major), which needs the melee too
        major_unit = self.ref(major, hv.REF_UNIT) if need == 2 else None
        # a shieldless Jackal is its own biped: the melee damage ref goes on IT
        unit, major_unit = swap.get(unit, unit), swap.get(major_unit, major_unit)
        taught = '; '.join(x for x in (
            rule, shield_note, flags_note, self.ensure_label(unit, weapon), self.ensure_melee(unit, weapon),
            self.ensure_melee(major_unit, weapon) if major_unit not in (None, unit) else None,
            self.ensure_fire_anim(unit, weapon),
            self.ensure_fire_anim(major_unit, weapon) if major_unit not in (None, unit) else None)
            if x)
        idx = self.palette_index(vs.slot_path(sl))
        self.clones[key] = idx
        return idx, 'slot %02d%s, firing from %s%s' % (
            sl, ' (+major)' if need == 2 else '', short_donor(dname),
            '; ' + taught if taught else '')


# ----------------------------------------------------------------------------- passes
# ----------------------------------------------------------------------------- hands
# Armed rule (user, 2026-10-08): a GRUNT given a TWO-HANDED weapon fires at half its rate
# -- not with HEAVY support weapons -- and a JACKAL given a two-handed or heavy weapon
# loses its arm shield. Halo 1 weapons carry no such class, so it is a list (user-
# confirmed): stock weapons here, ported ones in their catalog entry's `hands`. Anything
# unlisted counts as one-handed (no change).
STOCK_HANDS = {
    BS.join(('weapons', 'pistol', 'pistol')): 'one',
    BS.join(('weapons', 'plasma pistol', 'plasma pistol')): 'one',
    BS.join(('weapons', 'needler', 'needler')): 'one',
    BS.join(('weapons', 'plasma rifle', 'plasma rifle')): 'one',
    BS.join(('weapons', 'assault rifle', 'assault rifle')): 'two',
    BS.join(('weapons', 'shotgun', 'shotgun')): 'two',
    BS.join(('weapons', 'sniper rifle', 'sniper rifle')): 'two',
    BS.join(('weapons', 'rocket launcher', 'rocket launcher')): 'heavy',
    BS.join(('weapons', 'flamethrower', 'flamethrower')): 'heavy',
}
RATE_OF_FIRE = 0x78                       # actv firing block: the AI's rounds per second
GRUNT_TWO_HANDED_RATE = 0.5


def hands(weapon):
    """'one' / 'two' / 'heavy' for a Halo 1 weapon tag path."""
    if weapon in STOCK_HANDS:
        return STOCK_HANDS[weapon]
    try:
        import weapon_ports
        port = next((p for p in weapon_ports.ports_for(GAME) if weapon_ports.weap_path(p) == weapon), None)
    except Exception:
        port = None
    return (port or {}).get('hands') or 'one'


def melee_only(weapon):
    """File-side (no map): do `weapon`'s AI carriers only melee? The energy sword and the
    ports whose trigger is a swing (fire_anim 'melee', the Gravity Hammer)."""
    return weapon in STOCK_MELEE_ONLY or fire_anim(weapon) == 'melee'


def fire_anim(weapon):
    """A port's catalog `fire_anim` ('melee': its carriers SWING on the trigger -- the Gravity
    Hammer, whose fire button is Halo 3's head slam), else None."""
    if weapon in STOCK_HANDS:
        return None
    try:
        import weapon_ports
        port = next((p for p in weapon_ports.ports_for(GAME) if weapon_ports.weap_path(p) == weapon), None)
    except Exception:
        port = None
    return (port or {}).get('fire_anim')


# A port's catalog `actor_flags` (names, as the actr tag's flags) set on the ACTOR tag of
# every filled slot carrying it: the Gravity Hammer's 'always charge in attacking mode',
# without which its carriers keep to their firing positions and never close in. The flags
# are per actor tag -- the species and rank -- so every carrier of that actor follows,
# whatever it holds (user, 2026-10-10: species-wide at patch time for now; private kit
# actor copies only if the maps have room after every port).
ACTOR_FLAG_BITS = {'always_charge_in_attacking_mode': 0x01000000,
                   'crouch_when_in_line_of_fire': 0x40000000,
                   'avoid_friends_line_of_fire': 0x80000000}
# the same for a STOCK weapon no Halo 1 character spawns with (its firing profile in
# ai_firing_profiles.json): the flamethrower closes in like the Scattershot (2026-10-23)
STOCK_ACTOR_FLAGS = {BS.join(('weapons', 'flamethrower', 'flamethrower')): ('always_charge_in_attacking_mode',)}


# A STOCK weapon whose kit tags had to be refitted for enemy hands (sprint_toolkit/
# h1_flamethrower_level.py, shipped by h1_rebuild_all): a level built before that -- stock
# maps after a Steam verify, old baselines -- would arm enemies with a gun that points at the
# sky and puts ghost flames on the player's first-person gun. Such a card is skipped there.
FLAMETHROWER = BS.join(('weapons', 'flamethrower', 'flamethrower'))
WEAP_ATTACHMENTS, ATTACHMENT = 0x140, 0x48      # obje Attachments block; element, type ref +0
MOD2_NODES, MOD2_NODE, NODE_ROTATION = 0xB8, 0x9C, 0x34


def stock_unfit(m, weapon):
    """None when the level carries the refitted weapon, else why not (the flamethrower:
    its model node levelled, no first-person-only flame attachments)."""
    if weapon != FLAMETHROWER:
        return None
    mb = dict(m.find_tags('mod2', weapon)).get(weapon)
    wb = dict(m.find_tags('weap', weapon)).get(weapon)
    if mb is None or wb is None:
        return None                        # not on the level: the caller's own skip
    nodes = tw._elems(m, mb + MOD2_NODES, MOD2_NODE)
    if nodes and struct.unpack_from('<f', m.data, nodes[0] + NODE_ROTATION + 12)[0] < 0.9999:
        return ("this level's flamethrower model is Bungie's tilted one (enemies would aim at "
                'the sky): rebuild the Halo 1 levels (h1_rebuild_all.py)')
    for a in tw._elems(m, wb + WEAP_ATTACHMENTS, ATTACHMENT):
        if 'fp_defoliant' in (hv._ref_name(m, a, 0) or ''):
            return ("this level's flamethrower still has first-person-only flames (ghost flames "
                    "at the player's gun): rebuild the Halo 1 levels (h1_rebuild_all.py)")
    return None


def port_actor_flags(weapon):
    if weapon in STOCK_HANDS:
        return sum(ACTOR_FLAG_BITS[f] for f in STOCK_ACTOR_FLAGS.get(weapon, ()))
    try:
        import weapon_ports
        port = next((p for p in weapon_ports.ports_for(GAME) if weapon_ports.weap_path(p) == weapon), None)
    except Exception:
        port = None
    bits = 0
    for f in (port or {}).get('actor_flags') or ():
        bits |= ACTOR_FLAG_BITS.get(f, f if isinstance(f, int) else 0)
    return bits


def actor_flag_rule(m, bases, weapon):
    """OR the weapon's actor flags into the actor tag each filled slot uses."""
    bits = port_actor_flags(weapon)
    if not bits:
        return None
    done = []
    for b in bases:
        actor = hv._ref_name(m, b, hv.REF_ACTOR)
        off = dict(m.find_tags('actr', actor or '-')).get(actor)
        if off is None:
            continue
        struct.pack_into('<I', m.data, off, struct.unpack_from('<I', m.data, off)[0] | bits)
        short = actor.rsplit(BS, 1)[-1]
        if short not in done:
            done.append(short)
    names = [n for n, v in ACTOR_FLAG_BITS.items() if bits & v]
    return ('%s on %s (species-wide)' % (', '.join(n.replace('_', ' ') for n in names),
                                         ', '.join(done))) if done else None


# THE SPECIES SKILL RULE (user, 2026-10-14, C1 Storm Rifle pilot; default AND balanced): a port's
# clone fires with its donor's firing block + the port's profile -- one donor for every species
# (the Storm Rifle: the Elite minor plasma rifle), so a Grunt aimed like an Elite. The SKILL
# fields are scaled per slot by the slot's OWN stock variant over the donor (Halo 1's species
# character: a Grunt minor plasma pistol has 2x the Elite minor plasma rifle's error, 0.56x its
# tracking, 5x its surprise delay; a Jackal 0.33x the error). Burst shape and rate stay the
# weapon's (the stock pairs mix tapped and automatic weapons). A delay PAIR scales by the ratio
# of its sums (min / max ratios alone could cross); tracking / leading capped at 1. Ports opt in
# with firing-profile 'species_skill' until SPECIES_SKILL_ALL (the rollout to every port).
# ROLLED OUT (user, 2026-10-14, after the Storm Rifle's Armed boot): every port with a firing
# profile; a profile's 'species_skill': False opts out. HELD until the user's go: ports still
# in progress (the B6 Plasma Launcher was held until done; wired in on the user's go, 2026-10-14).
SPECIES_SKILL = [((0x7C,), 'error'), ((0xBC,), 'tracking'), ((0xC0,), 'leading'),
                 ((0x80, 0x84), 'first burst delay'), ((0x8C,), 'surprise delay')]
SPECIES_SKILL_CAP = {0xBC: 1.0, 0xC0: 1.0}
SPECIES_SKILL_ALL = True
SPECIES_SKILL_HOLD = set()


def species_skill_rule(m, slots, weapon, index):
    """Scale the skill fields of each filled slot: slots = [(base, source variant, donor
    bytes)]. The source's STOCK values come from the donor index (patch-time card edits on the
    map's own variants must not leak in), else the map."""
    pv = profiles().get(weapon) or {}
    if not pv or weapon in SPECIES_SKILL_HOLD or not pv.get('species_skill', SPECIES_SKILL_ALL):
        return None
    notes = []
    for base, source, donor in slots:
        e = next((e for e in index if e['name'] == source), None)
        src = bytes.fromhex(e['bytes']) if e else bytes(m.data[base:base + hv.ACTV_SIZE])
        if donor is None or src == donor[:len(src)]:
            continue
        parts = []
        for offs, label in SPECIES_SKILL:
            s = sum(struct.unpack_from('<f', src, o)[0] for o in offs)
            d = sum(struct.unpack_from('<f', donor, o)[0] for o in offs)
            if s <= 0 or d <= 0 or abs(s - d) < 1e-9:
                continue
            r = s / d
            for o in offs:
                v = struct.unpack_from('<f', m.data, base + o)[0] * r
                struct.pack_into('<f', m.data, base + o, min(v, SPECIES_SKILL_CAP.get(o, v)))
            parts.append('%s x%.2f' % (label, r))
        if parts and not notes:
            notes.append('%s: %s' % (source.rsplit(BS, 1)[-1], ', '.join(parts)))
    return ('species skill (' + '; '.join(notes) + ')') if notes else None


H1_WEAP_TRIGGERS, H1_TRIGGER_RPS_UPPER = 0x4FC, 0x8      # weap Triggers; Rounds Per Second, upper


def weapon_own_rate(m, weapon):
    """A Halo 1 weapon's own held cadence in rounds a second -- its first trigger's Rounds
    Per Second (upper) -- or None (no trigger, no rate). Halo 1 triggers have neither a
    Shots Per Fire nor a Fire Recovery Time: the trigger's rate is the cadence."""
    t = dict(m.find_tags('weap', weapon)).get(weapon)
    if t is None:
        return None
    count, ptr = struct.unpack_from('<iI', m.data, t + H1_WEAP_TRIGGERS)
    if count <= 0 or count > 8:
        return None
    rps = struct.unpack_from('<f', m.data, ptr - m.magic + H1_TRIGGER_RPS_UPPER)[0]
    return rps if rps > 0 else None


def grunt_rate_rule(m, bases, unit, weapon, game=GAME):
    """Halve the filled slots' Rate Of Fire for a Grunt with a two-handed weapon.

    A stored 0 is the HELD trigger -- the weapon's own full rate (the actv tooltip: 'zero =
    continuously held down'; seen in game, reports/u5_ingame_tests.md, test 2: on an
    automatic a 0 fires the weapon's own rate, a number that many pulls a second). So a 0
    is halved like any other rate: the slot gets HALF THE WEAPON'S OWN rate, read from its
    first trigger. Until 2026-12-25 a 0 was left alone in Halo 1 ('the rule does not
    apply': user decision 2026-11-06, review U3 B5), which gave exactly the Grunts with
    the Sniper Rifle and Sentinel Beam donors the full rate; the user lifted that
    exception on 2026-12-23 ("This might still be grounded on old information").
    Where halo.json gives the field a `zero_is` for the game (halo_map.zero_is_for) that
    stands, as before; Halo 1 has none."""
    if enemy_of_unit(unit) != 'Grunt' or hands(weapon) != 'two':
        return None
    import halo_map as hm
    default = hm.zero_is_for(game, 'Rate Of Fire')
    own = None
    notes = []
    for b in bases:
        v = struct.unpack_from('<f', m.data, b + RATE_OF_FIRE)[0]
        if v:
            struct.pack_into('<f', m.data, b + RATE_OF_FIRE, v * GRUNT_TWO_HANDED_RATE)
            notes.append('two-handed: Grunt rate x%g' % GRUNT_TWO_HANDED_RATE)
        elif default:
            struct.pack_into('<f', m.data, b + RATE_OF_FIRE, default * GRUNT_TWO_HANDED_RATE)
            notes.append('two-handed: Grunt rate default %g x%g' % (default, GRUNT_TWO_HANDED_RATE))
        else:
            own = own if own is not None else (weapon_own_rate(m, weapon) or 0.0)
            if own:
                struct.pack_into('<f', m.data, b + RATE_OF_FIRE, own * GRUNT_TWO_HANDED_RATE)
                notes.append("two-handed: Grunt rate held (0) -> the weapon's own %g x%g"
                             % (own, GRUNT_TWO_HANDED_RATE))
            else:
                notes.append('continuous fire (rate 0) and the weapon has no rate of its own: '
                             'Grunt rate rule n/a')
    return '; '.join(sorted(set(notes)))


# ----------------------------------------------------------------------------- shieldless
# A Jackal given a two-handed or heavy weapon loses its arm shield (user, 2026-10-08).
# The shield is the model region 'shield' (looks base00 / ~shield_off) and the collision
# node of the coll region 'shield' (one BSP per look). Measured on b30 (2026-10-08, user):
# the normal look pointed at ~shield_off's geometry + the node's BSPs swapped = no shield,
# shots hit the body. An energy shield of 0 alone did nothing.
# Made at PATCH time, per biped, only when an armed slot needs it: '<biped> shieldless'
# with its own model and collision copies. Each copy is the tag's root plus private copies
# of just the blocks it changes; everything else stays shared with the original.
SHIELDLESS = ' shieldless'
BIPD_ROOT, MOD2_ROOT, COLL_ROOT = 0x4F4, 0xE8, 0x298
BIPD_MODEL, BIPD_COLL = 0x28, 0x70
MOD2_REGIONS, MOD2_REGION, MOD2_PERMS, MOD2_PERM, MOD2_GEOMETRY = 0xC4, 0x4C, 0x40, 0x58, 0x40
COLL_REGIONS, COLL_REGION, COLL_PERMS, COLL_PERM = 0x240, 0x54, 0x48, 0x20
COLL_NODES, COLL_NODE, NODE_REGION, NODE_BSPS, BSP = 0x28C, 0x40, 0x20, 0x34, 0x60
COLL_MAX_SHIELD = 0xCC
SHIELD_REGION, SHIELD_OFF = 'shield', '~shield_off'


def _own_block(m, owner, at, size, edit=None):
    """Give the reflexive at owner+at a private copy of its elements (edit(list of
    bytearrays) may change them). Returns the copy's element offsets."""
    els = [bytearray(m.data[e:e + size]) for e in tw._elems(m, owner + at, size)]
    if edit:
        edit(els)
    off = m.append_raw(b''.join(bytes(e) for e in els))
    struct.pack_into('<I', m.data, owner + at + 4, (off + m.magic) & 0xFFFFFFFF)
    return [off + i * size for i in range(len(els))]


def _perm_index(m, region, at, size, name):
    names = [tw._ascii(m, p) for p in tw._elems(m, region + at, size)]
    return names.index(name) if name in names else None


def _shieldless_model(m, base):
    """Model root copy with the shield region's normal look(s) on ~shield_off's geometry.
    None when the model has no such region."""
    region = next((r for r in tw._elems(m, base + MOD2_REGIONS, MOD2_REGION)
                   if tw._ascii(m, r) == SHIELD_REGION), None)
    if region is None or _perm_index(m, region, MOD2_PERMS, MOD2_PERM, SHIELD_OFF) is None:
        return None
    return bytearray(m.data[base:base + MOD2_ROOT])


def _shieldless_coll(m, base):
    if not any(tw._ascii(m, r) == SHIELD_REGION
               for r in tw._elems(m, base + COLL_REGIONS, COLL_REGION)):
        return None
    root = bytearray(m.data[base:base + COLL_ROOT])
    struct.pack_into('<f', root, COLL_MAX_SHIELD, 0.0)
    return root


def _strip_model(m, base):
    """In the (already added) model copy at `base`: private regions, private shield
    permutations, every normal look on ~shield_off's geometry."""
    for r in _own_block(m, base, MOD2_REGIONS, MOD2_REGION):
        if tw._ascii(m, r) != SHIELD_REGION:
            continue
        off = _perm_index(m, r, MOD2_PERMS, MOD2_PERM, SHIELD_OFF)

        def edit(perms):
            geo = bytes(perms[off][MOD2_GEOMETRY:MOD2_GEOMETRY + 10])
            for i, p in enumerate(perms):
                if i != off and not p[:1] == b'~':
                    p[MOD2_GEOMETRY:MOD2_GEOMETRY + 10] = geo
        _own_block(m, r, MOD2_PERMS, MOD2_PERM, edit)


def _strip_coll(m, base):
    """In the (already added) collision copy at `base`: the shield region's nodes get
    private BSP lists whose normal permutations use ~shield_off's BSP."""
    regions = tw._elems(m, base + COLL_REGIONS, COLL_REGION)
    ri = next(i for i, r in enumerate(regions) if tw._ascii(m, r) == SHIELD_REGION)
    names = [tw._ascii(m, p) for p in tw._elems(m, regions[ri] + COLL_PERMS, COLL_PERM)]
    off = names.index(SHIELD_OFF) if SHIELD_OFF in names else None
    if off is None:
        return
    for n in _own_block(m, base, COLL_NODES, COLL_NODE):
        if struct.unpack_from('<h', m.data, n + NODE_REGION)[0] != ri:
            continue

        def edit(bsps):
            if off < len(bsps):
                for i in range(len(bsps)):
                    if not names[i].startswith('~'):
                        bsps[i] = bytearray(bsps[off])
        _own_block(m, n, NODE_BSPS, BSP, edit)


def _point(m, at, key):
    struct.pack_into('<I', m.data, at + 4, m.tag_name_ptr(key))
    struct.pack_into('<I', m.data, at + 0xC, m.tag_id(key))


def shieldless_biped(m, unit, make=False):
    """'<unit> shieldless' when the map carries it, else None.

    NEVER make=True on a map for the game: adding tags to a built Halo 1 map is a fatal
    error on load (2026-10-02, and again 2026-10-08 with these very tags). The shieldless
    Jackal has to be built into the maps with the kit; `make` stays for offline tests."""
    name = unit + SHIELDLESS
    if m.tag_id(('bipd', name)) is not None:
        return name
    if not make:
        return None
    b = dict(m.find_tags('bipd', unit)).get(unit)
    if b is None:
        return None
    model, coll = hv._ref_name(m, b, BIPD_MODEL), hv._ref_name(m, b, BIPD_COLL)
    mb = dict(m.find_tags('mod2', model or '-')).get(model)
    cb = dict(m.find_tags('coll', coll or '-')).get(coll)
    if mb is None or cb is None:
        return None
    entries = []
    if m.tag_id(('mod2', model + SHIELDLESS)) is None:
        root = _shieldless_model(m, mb)
        if root is None:
            return None
        entries.append(('mod2', model + SHIELDLESS, root))
    if m.tag_id(('coll', coll + SHIELDLESS)) is None:
        root = _shieldless_coll(m, cb)
        if root is None:
            return None
        entries.append(('coll', coll + SHIELDLESS, root))
    entries.append(('bipd', name, bytearray(m.data[b:b + BIPD_ROOT])))
    added = dict(zip([(c, n) for c, n, _r in entries], hv.add_tags(m, entries)))
    if ('mod2', model + SHIELDLESS) in added:
        _strip_model(m, added[('mod2', model + SHIELDLESS)][1])
    if ('coll', coll + SHIELDLESS) in added:
        _strip_coll(m, added[('coll', coll + SHIELDLESS)][1])
    nb = added[('bipd', name)][1]
    _point(m, nb + BIPD_MODEL, ('mod2', model + SHIELDLESS))
    _point(m, nb + BIPD_COLL, ('coll', coll + SHIELDLESS))
    return name


def jackal_shield_rule(m, bases, units, weapon):
    """Point the filled slots (bases, with their units) at shieldless Jackal bipeds when
    the weapon is two-handed or heavy. Returns ({old unit: new unit}, note)."""
    if hands(weapon) not in ('two', 'heavy'):
        return {}, None
    swap = {}
    for b, u in zip(bases, units):
        if not u or enemy_of_unit(u) != 'Jackal':
            continue
        if u not in swap:
            swap[u] = shieldless_biped(m, u)
        if swap[u]:
            _point(m, b + hv.REF_UNIT, ('bipd', swap[u]))
    missing = [u for u, v in swap.items() if not v]
    swap = {k: v for k, v in swap.items() if v}
    notes = []
    if swap:
        notes.append('no arm shield (%s)' % ', '.join(v.rsplit(BS, 1)[-1] for v in swap.values()))
    if missing:
        notes.append('arm shield KEPT: the map carries no %s' % ', '.join(
            (u + SHIELDLESS).rsplit(BS, 1)[-1] for u in missing))
    return swap, '; '.join(notes) or None


def _i16(m, off):
    return struct.unpack_from('<h', m.data, off)[0]


def _fast_copy(m, antr_base, src, frames):
    """Append to the antr's Animations block a copy of animation `src` resampled to at
    most `frames` frames, with buffers of its OWN (the original keeps playing as it was:
    Grunts still throw grenades with it). Returns the copy's index."""
    import halo3_reload as hr
    el = tw._elems(m, antr_base + hr.H1_ANIM_BLK, hr.H1_ANIM_EL)[src]
    new = bytearray(m.data[el:el + hr.H1_ANIM_EL])
    fc = _i16(m, el + hr.H1_FC)
    nf = max(2, min(fc, frames))
    flags = struct.unpack_from('<H', m.data, el + 0x3A)[0]
    if nf != fc and not flags & 1:                     # compressed data: keep its length
        per = [(hr.H1_FRAME_DATA, _i16(m, el + hr.H1_FRAME_SIZE))]
        itype = _i16(m, el + hr.H1_INFO_TYPE)
        if 0 <= itype < len(hr.H1_INFO_SIZES) and hr.H1_INFO_SIZES[itype]:
            per.append((hr.H1_FRAME_INFO, hr.H1_INFO_SIZES[itype]))
        for off, size in per:
            n, at = hr._h1_dataref(m, el, off)
            have = min(fc, n // size) if at is not None and size > 0 else 0
            if have < 1:
                continue
            out = bytearray()
            for i in range(nf):
                k = int(round(i * (have - 1) / float(nf - 1)))
                if off == hr.H1_FRAME_INFO:
                    # root motion is per-frame movement: keep the total distance
                    out += _scaled_info(m.data[at + k * size:at + (k + 1) * size], fc / float(nf))
                else:
                    out += m.data[at + k * size:at + (k + 1) * size]
            na = m.append_raw(bytes(out))
            struct.pack_into('<i', new, off, len(out))
            struct.pack_into('<I', new, off + 0xC, (na + m.magic) & 0xFFFFFFFF)
        struct.pack_into('<h', new, hr.H1_FC, nf)
        mult = nf / float(fc)
        for off in hr.H1_I16_FRAMES:
            v = struct.unpack_from('<h', new, off)[0]
            struct.pack_into('<h', new, off, max(0, min(nf - 1, int(round(v * mult)))))
        for off in hr.H1_I8_FRAMES:
            if new[off] not in (0, 0xFF):
                new[off] = max(0, min(nf - 1, int(round(new[off] * mult))))
    nf = struct.unpack_from('<h', new, hr.H1_FC)[0]
    if struct.unpack_from('<h', new, 0x34)[0] <= 0:    # the hit lands at the key frame
        struct.pack_into('<h', new, 0x34, nf // 2)
    struct.pack_into('<h', new, 0x38, -1)              # no next animation
    name = tw._ascii(m, el).rsplit(' ', 1)[0] + ' melee (enhancer)'
    new[0:0x20] = name.encode('latin-1')[:0x1F].ljust(0x20, b'\0')
    count = m.u32(antr_base + hr.H1_ANIM_BLK)
    m.grow_block(antr_base, hr.H1_ANIM_BLK, hr.H1_ANIM_EL, [bytes(new)])
    return count


def _scaled_info(frame, k):
    """One Frame Info record (dx, dy[, dz][, dyaw] floats) times k."""
    vals = struct.unpack('<%df' % (len(frame) // 4), bytes(frame))
    return struct.pack('<%df' % len(vals), *(v * k for v in vals))


def _row(effect, field, ok=True, skip=False, old=None, new=None, reason=None):
    r = {'effect': effect, 'field': field, 'ok': ok, 'tag': 'scnr'}
    if skip:
        r['skip'] = True
    if old is not None:
        r['old'] = old
    if new is not None:
        r['new'] = new
    if reason:
        r['reason'] = reason
    return r


def option1(lv, index, first_weapons, enabled, fallback):
    """Replace every variant carrying a player's starting weapon."""
    out = []
    first = {w for w in first_weapons if w}
    for i in range(len(lv.pal_names)):
        enemy = lv.enemy_of_index(i)
        weapon = lv.weapon_of_index(i)
        # allies are never touched by this option -- it is about what ENEMIES drop
        if not enemy or enemy == 'Marine' or weapon not in first or not enabled.get(enemy, True):
            continue
        spawns = lv.spawns_of(i)
        if not spawns:
            continue
        src = lv.pal_names[i]
        unit = lv.ref(src, hv.REF_UNIT)
        # an existing variant of this biped with another weapon, most spawned first
        actor = lv.ref(src, hv.REF_ACTOR)
        # a stand-in must be the same KIND of actor, not just the same biped: stealth
        # Elites share the Elite biped with the sword Commanders and lost their
        # camouflage when swapped onto them
        others = [j for j in range(len(lv.pal_names)) if j != i
                  and (lv.pal_names[j] in lv.alias or not (lv.pal_names[j] or '').lower()
                       .startswith('characters' + BS + 'enhancer' + BS))   # no empty slots
                  and lv.ref(lv.pal_names[j], hv.REF_UNIT) == unit
                  and lv.ref(lv.pal_names[j], hv.REF_ACTOR) == actor
                  and lv.weapon_of_index(j) not in first and lv.weapon_of_index(j)]
        others.sort(key=lambda j: -len(lv.spawns_of(j)))
        target, note = (others[0], 'existing variant %s' % lv.pal_names[others[0]].rsplit(BS, 1)[-1]) \
            if others else (None, None)
        if target is None:
            choices = [fallback.get(enemy)] if fallback.get(enemy) else auto_fallbacks(lv, index, enemy, unit)
            choices = [w for w in choices if w and w not in first and lv.m.tag_id(('weap', w)) is not None]
            if not choices:
                out.append(_row('enemy weapons', '%s %s' % (enemy, src.rsplit(BS, 1)[-1]), skip=True,
                                reason='no other weapon available on this level'))
                continue
            target, note = lv.clone(src, choices[0], index)
            if target is None:
                out.append(_row('enemy weapons', '%s %s' % (enemy, src.rsplit(BS, 1)[-1]),
                                ok=False, reason=note))
                continue
        for sp in spawns:
            lv.move(sp, target)
        out.append(_row('enemy weapons', '%s %s' % (enemy, src.rsplit(BS, 1)[-1]),
                        old=weapon.rsplit(BS, 1)[-1],
                        new='%d spawn(s) -> %s (%s)' % (len(spawns), (lv.weapon_of_index(target) or '?').rsplit(BS, 1)[-1], note)))
    return out


def fix_promotions(lv, index, first, enabled):
    """A variant that still spawns must not PROMOTE into a starting weapon either:
    the needler Elite promotes into 'elite major plasma rifle'. Such a major gets a
    slot copy carrying the minor's own weapon (or, if that is a starting weapon too,
    the first Auto fallback), and the minor is pointed at it. Vanilla minors only --
    a filled slot's major was cloned with its new weapon already."""
    out = []
    first = {w for w in first if w}
    fixed = {}
    for i in sorted({sp[1] for sp in lv.spawns}):
        name = lv.pal_names[i]
        enemy = lv.enemy_of_index(i)
        if (not name or not enemy or enemy == 'Marine' or not enabled.get(enemy, True)
                or name.lower().startswith('characters' + BS + 'enhancer' + BS)):
            continue
        major = lv.ref(name, hv.REF_MAJOR)
        if not major or major not in lv.tags or lv.ref(major, hv.REF_WEAPON) not in first:
            continue
        own = lv.ref(name, hv.REF_WEAPON)
        weapon = own if own and own not in first else next(
            (w for w in auto_fallbacks(lv, index, enemy, lv.ref(name, hv.REF_UNIT))
             if w not in first and lv.m.tag_id(('weap', w)) is not None), None)
        if not weapon:
            continue
        key = (major, weapon)
        if key not in fixed:
            weref = hv._weapon_ref(lv.m, weapon)
            if weref is None or not lv.free_slots:
                out.append(_row('enemy weapons', '%s promotion' % name.rsplit(BS, 1)[-1], ok=False,
                                reason='no free variant slot' if weref else 'no %s here' % weapon))
                continue
            d = donor_for(lv.m, index, weapon, lv.ref(major, hv.REF_UNIT),
                          hv._floats(lv.m, lv.tags[major], hv.TRAITS),
                          lv.forced.get(major + '||' + weapon))
            if d:
                lv.chosen[major + '||' + weapon] = d[2].split(' + ')[0]
            sl = lv.free_slots.pop(0)
            pb = vs.fill_slot(lv.m, sl, lv.tags[major], weref, (d[1] or d[0]) if d else None)
            write_profile(lv.m, pb, d[3] if d else None)
            famine_fields(lv.m, [pb], lv.famine)
            lv.alias[vs.slot_path(sl)] = major + hv.CLONE_SEP + weapon.rsplit(BS, 1)[-1]
            lv.log.append((sl, lv.alias[vs.slot_path(sl)], d[2] if d else 'itself (no donor)'))
            fixed[key] = vs.slot_ref(lv.m, sl)
        b = lv.tags[name]
        lv.m.data[b + hv.REF_MAJOR:b + hv.REF_MAJOR + 16] = fixed[key]
        out.append(_row('enemy weapons', '%s promotion' % name.rsplit(BS, 1)[-1],
                        old='%s (%s)' % (major.rsplit(BS, 1)[-1], lv.ref(major, hv.REF_WEAPON).rsplit(BS, 1)[-1]),
                        new='promotes into a %s copy' % weapon.rsplit(BS, 1)[-1]))
    return out


def cards(lv, index, picks):
    """picks = {enemy: {weapon: share}}. Each enemy's spawns, per biped, move to a
    variant carrying the weapon by its share (weights above 100%), spread evenly -- onto
    one clone per KIND of actor (REF_ACTOR) inside the biped, so a stealth Elite lands on
    a stealth clone and keeps its camouflage (review U3 B6)."""
    out = []
    for enemy, shares in picks.items():
        shares = {w: float(s) for w, s in shares.items() if s and float(s) > 0}
        total = sum(shares.values())
        if total > 1.0:
            shares = {w: s / total for w, s in shares.items()}
        units = {}
        for sp in lv.spawns:
            if lv.enemy_of_index(sp[1]) == enemy:
                units.setdefault(lv.ref(lv.pal_names[sp[1]], hv.REF_UNIT)
                                 or lv.alias.get(lv.pal_names[sp[1]]), []).append(sp)
        if not units:
            continue
        # how many of each biped's spawns every weapon gets, decided TOGETHER: at a
        # full 100% (weights) the counts must add up to every spawn -- rounding each
        # on its own left a vanilla Grunt behind (largest remainder fixes it)
        wants = {}
        for unit, sps in units.items():
            raw = {w: sh * len(sps) for w, sh in shares.items()}
            got = {w: int(math.floor(v)) for w, v in raw.items()}
            target = int(round(sum(raw.values())))
            for w in sorted(raw, key=lambda w: raw[w] - got[w], reverse=True):
                if sum(got.values()) >= target:
                    break
                got[w] += 1
            wants[unit] = got
        used = used_weapons(index)
        for weapon, share in shares.items():
            # decided HERE, not when the card is drawn (user, 2026-10-06: no map reads
            # at draw time): a weapon no character spawns with has no firing to copy
            if weapon not in used:
                out.append(_row('enemy weapons', '%s +%s' % (enemy, weapon.rsplit(BS, 1)[-1]),
                                skip=True, reason='no Halo 1 character spawns with the %s, '
                                'so there is no firing pattern to copy' % weapon.rsplit(BS, 1)[-1]))
                continue
            if lv.m.tag_id(('weap', weapon)) is None:
                out.append(_row('enemy weapons', '%s +%s' % (enemy, weapon.rsplit(BS, 1)[-1]),
                                skip=True, reason='the level has no %s' % weapon.rsplit(BS, 1)[-1]))
                continue
            unfit = stock_unfit(lv.m, weapon)
            if unfit:
                out.append(_row('enemy weapons', '%s +%s' % (enemy, weapon.rsplit(BS, 1)[-1]),
                                skip=True, reason=unfit))
                continue
            moved = 0
            notes = []
            from collections import Counter
            for _unit, sps in units.items():
                want = wants[_unit][weapon]
                pool = [sp for sp in sps if sp[0] not in lv.moved and lv.weapon_of_index(sp[1]) != weapon]
                if not want or not pool:
                    continue
                if want > len(pool):
                    # the share counts EVERY spawn of the biped, the pool only those not
                    # yet carrying the weapon: past that point the whole pool moves (a
                    # step below 1 repeated indices and left part of the pool behind)
                    notes.append('asked %d, pool %d' % (want, len(pool)))
                    want = len(pool)
                # one clone per KIND of actor, not per biped (option1's rule): the stealth
                # Elites share the Elite biped with the sword Commanders, and all of them
                # moved onto a clone of the pool's majority -- stealth lost its camouflage
                # on c40 / a50 / b40, Commanders gained it on b30. The picks are split
                # over the kinds by size (largest remainder); a kind whose clone has no
                # slot left falls back onto a sibling kind's clone, and the row says so.
                groups = {}
                for sp in pool:
                    groups.setdefault(lv.actor_of_index(sp[1]), []).append(sp)
                graw = {a: want * len(g) / float(len(pool)) for a, g in groups.items()}
                gshare = {a: int(math.floor(v)) for a, v in graw.items()}
                for a in sorted(graw, key=lambda a: graw[a] - gshare[a], reverse=True):
                    if sum(gshare.values()) >= want:
                        break
                    gshare[a] += 1
                fallback = None
                for actor, gpool in groups.items():
                    gw = gshare[actor]
                    if not gw:
                        continue
                    # clone from the variant most of this kind's spawns use
                    src_idx = Counter(sp[1] for sp in gpool).most_common(1)[0][0]
                    src = lv.pal_names[src_idx]
                    if src.lower().startswith('characters' + BS + 'enhancer' + BS):
                        src = lv.alias[src].split(hv.CLONE_SEP)[0]
                    target, note = lv.clone(src, weapon, index)
                    if target is None and fallback is not None and note.startswith('no free variant slot'):
                        target, note = fallback, '%s: %s -- onto %s' % (
                            src.rsplit(BS, 1)[-1], note, lv.alias.get(lv.pal_names[fallback],
                                                                      lv.pal_names[fallback]).rsplit(BS, 1)[-1])
                    if target is None:
                        notes.append(note)
                        continue
                    notes.append(note)
                    if fallback is None:
                        fallback = target
                    step = len(gpool) / float(gw)      # >= 1, so every index is distinct
                    taken = set()
                    for k in range(gw):
                        sp = gpool[int(k * step)]
                        if sp[0] in taken:
                            continue
                        taken.add(sp[0])
                        lv.move(sp, target)
                        lv.moved.add(sp[0])
                        moved += 1                     # distinct spawns, not iterations
            total_e = sum(len(s) for s in units.values())
            out.append(_row('enemy weapons', '%s +%s' % (enemy, weapon.rsplit(BS, 1)[-1]),
                            ok=bool(moved) or not notes, skip=not moved,
                            old='%d spawn(s)' % total_e,
                            new='%d moved (%.0f%%, asked %.0f%%) -- %s' % (
                                moved, 100.0 * moved / max(1, total_e), 100.0 * share,
                                '; '.join(n for n in notes if n)) if moved else None,
                            reason=None if moved else '; '.join(n for n in notes if n) or 'nothing to move'))
    return out


def apply(m, hp, spec):
    """The whole pass. `spec` = {'levels': [level .map paths for the donor index],
    'first_weapons': [...], 'option1': bool, 'enabled': {enemy: bool},
    'fallback': {enemy: weapon path}, 'cards': {enemy: {weapon path: share}},
    'famine': the Famine skull's drop factor while it is active (else None)}."""
    # h1_species_swap runs first and leaves its Level here: same slots, same aliases
    lv = getattr(m, '_h1_level', None)
    if lv is None:
        lv = Level(m, hp)
    else:
        lv.rescan()
    lv.forced = dict(spec.get('donors') or {})
    lv.famine = spec.get('famine') or None    # halo_patch passes Famine's factor
    BALANCED.clear()
    BALANCED.update(spec.get('balanced') or ())
    if not lv.free_slots and (spec.get('option1') or spec.get('cards')):
        note = _row('enemy weapons', 'variant slots', skip=True,
                    reason='this level has no enhancer variant slots (rebuild it with '
                           'characters\\enhancer\\slot 01-20 in the Actor Palette)')
    else:
        note = None
    index = build_index(spec.get('levels') or [], hp.open_map)
    out = []
    if spec.get('option1'):
        out += option1(lv, index, spec.get('first_weapons') or [], spec.get('enabled') or {},
                       spec.get('fallback') or {})
    if spec.get('cards'):
        out += cards(lv, index, spec['cards'])
    if spec.get('option1'):
        out += fix_promotions(lv, index, spec.get('first_weapons') or [], spec.get('enabled') or {})
    # the log a co-op partner compares: what every slot became, and from which donors
    for sl, alias, donor in lv.log:
        out.append(_row('enemy weapons', 'slot %02d' % sl, old='empty',
                        new='%s -- firing from %s' % (alias.rsplit(BS, 1)[-1], short_donor(donor))))
    if lv.log:
        row = _row('enemy weapons', 'donor index', old='%d variants' % len(index),
                   # how many choices were saved before differs between the machine
                   # that made them and the co-op partner that received them, so it
                   # goes after ' -- ', which the patch code ignores
                   new='fingerprint %s; %d donor choice(s) -- %d saved before' % (
                       index_fingerprint(index), len(lv.chosen),
                       sum(1 for k in lv.chosen if k in lv.forced)))
        row['donors'] = dict(lv.chosen)        # the patcher stores these with the magnitudes
        out.append(row)
    m.actv_alias = dict(lv.alias)            # cards and colours see slots as their enemy
    if note and any(r.get('reason', '').startswith('no free variant slot') for r in out):
        out.append(note)
    return out


# ----------------------------------------------------------------------------- friendly fire
# Options -> Patching -> Halo 1 'Covenant avoid friendly fire' (user, 2026-10-09). Halo 1's
# human actors carry 'avoid friends line of fire' + 'crouch when in line of fire'; no
# Covenant actor does. Set on the Grunt / Jackal / Elite actors (the Brute Shot's Armed
# test: "not perfect, but they try"). The flags are the actor tag's first long, per
# species, so every variant and enhancer slot pointing at the actor follows.
AVOID_FRIENDS_LINE_OF_FIRE, CROUCH_IN_LINE_OF_FIRE = 0x80000000, 0x40000000
FRIENDLY_FIRE_SPECIES = ('grunt', 'jackal', 'elite')


def covenant_avoid_friendly_fire(m):
    bits = AVOID_FRIENDS_LINE_OF_FIRE | CROUCH_IN_LINE_OF_FIRE
    done = []
    for path, off in m.find_tags('actr', 'characters' + BS + '*'):
        if (path.lower().split(BS) + [''])[1] in FRIENDLY_FIRE_SPECIES:
            v = struct.unpack_from('<I', m.data, off)[0]
            struct.pack_into('<I', m.data, off, v | bits)
            done.append(path.rsplit(BS, 1)[-1])
    r = _row('Covenant avoid friendly fire', 'actor flags', ok=bool(done),
             reason=None if done else 'no Grunt / Jackal / Elite actor')
    r.update(tag='actr', new='avoid friends line of fire + crouch: ' + ', '.join(done))
    return [r]


# ----------------------------------------------------------------------------- Hunter drop
# Options -> Patching -> Halo 1 'Hunters drop a Fuel Rod' (opt-in, user 2026-10-19). The
# rebuilt maps carry `characters\hunter\effects\death` on the Hunter coll's body DEPLETED
# effect (ports_h1/fuel_rod.py 'death_effect'): a weapon part that spawns the pickable Fuel
# Rod with its 12 default rounds. CONFIRMED on b30 2026-10-18. Off = the patcher blanks that
# reference, as stock (the damaged-effect ref beside it is the empty form: 'effe', 0, 0, -1).
HUNTER_COLL = 'characters' + BS + 'hunter' + BS + 'hunter'
HUNTER_DROP = 'characters' + BS + 'hunter' + BS + 'effects' + BS + 'death'
COLL_DAMAGED_EFFECT, COLL_DEPLETED_EFFECT = 152, 168


def hunter_fuel_rod_drop(m, on):
    off = m.get_tag_meta('coll', HUNTER_COLL)
    eid = m.tag_id(('effe', HUNTER_DROP))
    if off is None or eid is None:
        if not on:
            return []
        r = _row('Hunters drop a Fuel Rod', 'body depleted effect', skip=True,
                 reason='no Hunter on this level' if off is None
                 else 'this map was not rebuilt with the drop')
        r['tag'] = 'coll'
        return [r]
    ref = off + COLL_DEPLETED_EFFECT
    hooked = struct.unpack_from('<I', m.data, ref + 12)[0] == eid
    if not on and not hooked:
        return []
    if not on:
        m.data[ref:ref + 16] = m.data[off + COLL_DAMAGED_EFFECT:off + COLL_DAMAGED_EFFECT + 16]
    r = _row('Hunters drop a Fuel Rod', 'body depleted effect', ok=hooked,
             new=('on' if on else 'off') if hooked else None,
             reason=None if hooked else 'the Hunter coll does not carry the drop')
    r['tag'] = 'coll'
    return [r]
