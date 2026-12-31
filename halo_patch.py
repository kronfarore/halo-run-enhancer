# halo_patch.py — glue between the roller's selected effects and halo_map.py.
# Collects the effects chosen during a run, resolves each to its Assembly plugin,
# and applies typed operators to the map with a per-insert success/failure report.
# No GUI dependency; safe to unit-test headless.

import base64
import fnmatch
import hashlib
import json
import math
import os
import re
import shutil
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import halo_map as hm
import map_structure


# Games that use the second-generation (Halo 2 MCC) cache format.
SECOND_GEN_GAMES = {'Halo 2'}
# Games that use the third-generation (Halo 3 MCC) cache format.
# ODST is a third-generation build and its maps parse with Halo3Map. Leaving it out
# sent open_map to the Halo 1 parser, which failed with "Tag index 'tags' magic
# missing" — every ODST patch died before it started.
THIRD_GEN_GAMES = {'Halo 3', 'Halo 3: ODST'}
# Games that use the fourth-generation (Halo: Reach MCC) cache format. Reach is close
# enough to third-gen that `reach_map.ReachMap` is a subclass of `Halo3Map` — but it
# is deliberately NOT in THIRD_GEN_GAMES, because that set also gates behaviour whose
# block offsets are Halo 3's (starting slots, cutscene removal, ident minting) and
# those have not been verified against Reach.
FOURTH_GEN_GAMES = {'Halo Reach'}
# Games on the fifth-generation (Halo 4 MCC) cache. `halo4_map.Halo4Map` subclasses
# ReachMap, and the same reasoning keeps it out of FOURTH_GEN_GAMES: that set also
# gates Reach-specific block offsets (placements, starting profiles, weapon pools)
# that have not been measured against Halo 4.
FIFTH_GEN_GAMES = {'Halo 4'}


# The Flood pure forms' transformation: the old form plays `combat:to_<form>`, the new
# one `combat:from_<form>` (Halo 3, 41-88 frames). Matched by animation NAME.
MORPH_ANIM_MATCH = ('anim:combat:to_', 'anim:combat:from_')
# The infection conversion: the HOST (marine, elite, brute) plays `any:any:any:morph`
# and the combat form it becomes plays `any:any:any:morph_arrival` (both with :var2
# variants). The prefix keeps `infection_morph_brute` -- the infection form's own
# animation -- out of it.
INFECT_ANIM_MATCH = ('anim:any:any:any:morph',)


def level_salt(m):
    """A seeded draw's salt: the LEVEL name ('03b_newmombasa'), never the file name. The first
    patch of a level reads '<level>.map', every later one its sibling '<level>.map.bak' -- a
    file-name salt re-drew everything on the second patch (2026-10-24 co-op logs)."""
    p = str(getattr(m, 'path', '') or getattr(m, 'map_path', '') or '')
    return os.path.basename(p.replace(chr(92), '/')).split('.')[0]


def open_map(map_path, game=None, readonly=False):
    """Open a map with the right parser for its game: Halo 2 -> `Halo2Map`
    (second-gen), Halo 3 -> `Halo3Map` (third-gen), Reach -> `ReachMap`
    (fourth-gen), Halo 4 -> `Halo4Map` (fifth-gen), everything else -> the Halo 1
    `HaloMap`.

    `readonly` maps the file instead of loading it (hm.load_map_bytes): for a caller
    that only looks things up. Such a map cannot be edited or saved.

    The game is noted on the map object (`m.game`): Halo 3 and ODST share one parser
    class, and the structure walk behind _h3_reserve has to read ODST's tags with
    ODST's plugins."""
    g = str(game).strip()
    if g in SECOND_GEN_GAMES:
        import halo2_map
        m = halo2_map.Halo2Map(map_path, readonly=readonly)
    elif g in THIRD_GEN_GAMES:
        import halo3_map
        m = halo3_map.Halo3Map(map_path, readonly=readonly)
    elif g in FOURTH_GEN_GAMES:
        import reach_map
        m = reach_map.ReachMap(map_path, readonly=readonly)
    elif g in FIFTH_GEN_GAMES:
        import halo4_map
        m = halo4_map.Halo4Map(map_path, readonly=readonly)
    else:
        m = hm.HaloMap(map_path, readonly=readonly)
    m.game = g if game is not None else None
    return m


class PluginRegistry:
    """Loads Assembly plugins per tag group, honoring an MCC override order
    (e.g. Halo1MCC before Halo1). Missing plugins resolve to None, not errors."""

    def __init__(self, plugins_root, subdirs):
        self.root = Path(plugins_root) if plugins_root else None
        self.subdirs = list(subdirs or [])
        self.cache = {}

    def get(self, group):
        if group in self.cache:
            return self.cache[group]
        plugin = None
        if self.root:
            for sub in self.subdirs:
                f = self.root / sub / f"{group}.xml"
                if f.is_file():
                    try:
                        plugin = hm.Plugin(f)
                    except Exception:
                        plugin = None
                    break
        self.cache[group] = plugin
        return plugin


BANE_PICKS = 3          # keep in step with halo_enhancer.BANE_PICKS
# Weapon Identity (a draw round of tied weapon-card pairs): the pair's first card is two
# picks' worth, its second card ONE pick at the inverted step -- counted as -1, so it
# cancels an ordinary pick of the same card and, past zero, applies inverted.
IDENTITY_UP_PICKS = 2
IDENTITY_DOWN_PICKS = 1


def skull_maps_left(sk, levels_done):
    """Maps a drawn skull still has, counting the one being played (1 = this is its last
    map, 0 = over), or None for a skull that lasts the rest of the run.

    A skull is stamped when its round is recorded (halo_enhancer, Options -> Skulls):
    `_skull_duration` = maps it lasts (0 = rest of the run) and `_skull_level` = how many
    levels the run had finished then (len(run_state.levels)). Only "Next level" adds to
    that list, so re-patching a map any number of times (co-op resyncs) never uses up a
    map, and two machines sharing the run always agree."""
    if not isinstance(sk, dict) or '_skull_duration' not in sk:
        return None
    dur = int(sk.get('_skull_duration') or 0)
    if dur <= 0 or levels_done is None:
        return None if dur <= 0 else dur
    return max(0, dur - (int(levels_done) - int(sk.get('_skull_level') or 0)))


def skull_active(sk, mission_id=None, levels_done=None):
    """Is a drawn skull still in force? By its map count (skull_maps_left), else the
    older one-map stamp `_skull_mission` (runs saved before durations), else always."""
    if not isinstance(sk, dict):
        return False
    if '_skull_duration' in sk:
        left = skull_maps_left(sk, levels_done)
        return left is None or left > 0
    return mission_id is None or sk.get('_skull_mission') in (None, mission_id)


# Row keys that say WHEN a row applies or how it is SHOWN, not what it writes. They are
# left out when two cards' rows are compared: by the time an effect is collected for a
# patch its row list is already that game's, so two weapons whose 'Melee Damage' rows
# differ only in their `games` lists are still the same edit.
_ROW_DISPLAY_KEYS = ('games', 'skip_games', 'easier_when', 'harder_when', 'label')


def effect_rows_id(targets):
    """A short id of WHAT a card's rows write: equal for two cards exactly when their
    rows are the same edit (fields, blocks, indexes, steps, bounds ... all of it but
    _ROW_DISPLAY_KEYS)."""
    def bare(t):
        return {k: v for k, v in t.items() if k not in _ROW_DISPLAY_KEYS} \
            if isinstance(t, dict) else t
    if isinstance(targets, dict):                 # an unresolved per-game map
        rows = {g: [bare(t) for t in (lst or [])] for g, lst in targets.items()}
    else:
        rows = [bare(t) for t in (targets or [])]
    try:
        blob = json.dumps(rows, sort_keys=True, default=str)
    except (TypeError, ValueError):
        blob = repr(rows)
    return hashlib.sha1(blob.encode('utf-8')).hexdigest()[:12]


def effect_key(tag, name, targets):
    """(tag, name, rows id): what makes two picks ONE effect.

    It used to be (tag, name) alone, on the idea that two such picks "are really one
    edit". That holds for the cards the merge was made for -- the same card drafted from
    several enemies that share ai\\generic, or the 'Melee Damage' of twenty weapons that
    share one melee damage tag -- and nothing checked it for the rest: 'Frag Grenade:
    Maximum Count' and 'Plasma Grenade: Maximum Count' are both `matg globals` and
    differ only by the row's index, so the second card's row was dropped and its pick
    stacked on the first card's (the frag cap raised twice, the plasma cap never); the
    nine equipment 'Brute Drop Chance' cards, Halo 2's Brute / Flood / Bugger firing
    cards and 'Melee Leap Chance' the same way (review U5 K4). With the rows in the key
    the same edit still folds into one effect and a different one is its own."""
    return (tag if isinstance(tag, str) else repr(sorted(tag.items())), name,
            effect_rows_id(targets))


def card_owner(mod):
    """What tells one card from another of the same name: its weapon, piece of
    equipment, boss or enemy ('' for a general card)."""
    return (mod.get('weapon') or mod.get('equipment') or mod.get('boss')
            or mod.get('enemy') or '')


# Every round slot that holds a card AS the slot's value (player1 / player2 hold theirs
# under 'mod' and 'identity'). collect_effects below reads each of them; the patcher's
# Remove walks this same tuple, so a slot added there is added here.
ROUND_MOD_SLOTS = ('enemy1', 'enemy2', 'wildcard', 'wildcard2', 'boss1', 'boss2',
                   'hero1', 'hero2', 'skull1', 'skull2', 'exhaust1', 'exhaust2')


def collect_effects(rounds, mission_id=None, valid_bosses=None, levels_done=None):
    """Unique patchable effects from a run's rounds, in first-seen order, each
    with a selection `count`, and a source `group`/`cat` (specific weapon,
    player-general, specific enemy, enemy-general, friend, boss, exhaust) for
    display. Exhausts are one-map negatives: an exhaust is only included when
    patching the mission it was rolled in (mission_id), so leaving that mission
    drops it automatically (paired with apply_run's idempotent re-patch).

    `valid_bosses` works the same way for bosses: pass the boss names the mission
    being patched can actually field, and effects for a boss that no longer turns up
    are left out instead of cluttering the list with edits that can't do anything.
    They come back on their own if a later mission fields that boss again. Omit it
    (None) to keep every boss — callers without the database in hand, such as the
    magnitude collector, shouldn't silently drop effects."""
    seen, order = {}, []

    def add(mod, group, cat, picks=None):
        if not isinstance(mod, dict) or mod.get('_game_excluded'):
            return
        tag = mod.get('tag')
        if not tag:
            return
        # A tag may still be a per-GAME dict ({'Halo 1': ..., 'Halo 3': ...}) when the
        # caller hasn't resolved it for a specific game — the patcher resolves first,
        # but the save path collects straight off the raw run. A dict can't be a dict
        # key, so flatten it for identity only; the entry keeps the original value.
        key = effect_key(tag, mod.get('name'), mod.get('targets'))
        if key not in seen:
            seen[key] = {'name': mod.get('name'), 'desc': mod.get('desc', ''),
                         'desc_overrides': mod.get('desc_overrides'),  # #7
                         # The patch dialog asks the EFFECT for these two
                         # (effect_desc(eff, inverted=...), effect_debug_desc(eff)) and
                         # they were not carried: no card showed its mechanism tooltip
                         # there, and an inverted Stable Grenades card showed the
                         # positive sentence beside a row that says "Destroyed By
                         # Explosions on" (review U5, key-contract note).
                         'desc_inverted': mod.get('desc_inverted'),
                         'debug_desc': mod.get('debug_desc'),
                         'tag': tag, 'targets': list(mod.get('targets') or []),
                         'skull': mod.get('skull'),
                         # a per-enemy skull (Assassins / Thunderstorm / Downpour) names
                         # the enemy type it acts on
                         'skull_enemy': mod.get('skull_enemy'),
                         'score_points': mod.get('score_points'),
                         'affected_by_skull': mod.get('affected_by_skull'),
                         'harder_when': mod.get('harder_when'),
                         'easier_when': mod.get('easier_when'),
                         'init_defaults': mod.get('init_defaults'),
                         'constraints': mod.get('constraints'),
                         # writes into the running MCC, not the map: the patcher warns
                         # before patching with MCC closed (true, or a short reason)
                         'requires_mcc': mod.get('requires_mcc'),
                         '_missing_in_db': mod.get('_missing_in_db'),
                         # source identity, so the patcher can remove it from the run
                         'weapon': mod.get('weapon'), 'enemy': mod.get('enemy'),
                         'equipment': mod.get('equipment'),
                         # enemy colour drift group (enemy_colors.drift_counts)
                         'color': mod.get('color'),
                         # what makes this effect itself (effect_key): the patcher keys
                         # its plan by it
                         'key': key,
                         # set by the enhancer when another weapon's / equipment's card
                         # has this tag and name but OTHER rows: the owner this card's
                         # remembered magnitudes are kept under (preset_key)
                         'namesake': mod.get('_namesake'),
                         # every card folded into this effect, (weapon, enemy, equipment,
                         # boss, name): several when the same edit was drafted from
                         # different owners
                         'members': [],
                         'group': group, 'cat': cat, 'count': 0}
            order.append(key)
        who = (mod.get('weapon'), mod.get('enemy'), mod.get('equipment'), mod.get('boss'),
               mod.get('name'))
        if who not in seen[key]['members']:
            seen[key]['members'].append(who)
        # A Bane (an enemy card drawn from the Other slot) is three picks' worth of the
        # same card: it stacks with ordinary picks of it, and the patcher blacklists it
        # afterwards (MagnitudeEditorDialog._offer_saturated_blacklist).
        if picks is not None:                         # Weapon Identity: +2 / -1
            seen[key]['count'] += picks
            seen[key]['identity'] = True
        elif mod.get('bane'):
            seen[key]['count'] += BANE_PICKS
            seen[key]['bane'] = True
        else:
            seen[key]['count'] += 1

    for rd in rounds or []:
        for pk in ('player1', 'player2'):
            mod = (rd.get(pk) or {}).get('mod')
            if isinstance(mod, dict):
                src = mod.get('weapon') or mod.get('equipment')
                add(mod, src if src else 'Player (general)', 0 if src else 1)
            ident = (rd.get(pk) or {}).get('identity')
            if isinstance(ident, dict):
                for part, picks in (('up', IDENTITY_UP_PICKS), ('down', -IDENTITY_DOWN_PICKS)):
                    m = ident.get(part)
                    if isinstance(m, dict):
                        add(m, m.get('weapon') or 'Player (general)', 0, picks)
        for k in ('enemy1', 'enemy2'):
            mod = rd.get(k)
            if isinstance(mod, dict):
                # An effect whose tag several enemies share edits all of them, so it
                # belongs under the general group even though it was drafted from one
                # enemy's card (flagged upstream, where the game is known).
                specific = mod.get('enemy') and not mod.get('_generic_target')
                add(mod, mod['enemy'] if specific else 'Enemy (general)',
                    2 if specific else 3)
        # Displayed as Ally; the round key stays `wildcard` so saved runs still load.
        add(rd.get('wildcard'), 'Friend / Ally', 4)
        add(rd.get('wildcard2'), 'Friend / Ally', 4)    # player 2's ally slot
        # Heroes are drawn from the Other slot but are boss cards in every way that
        # matters here -- same section, same category, same valid_bosses check.
        for k in ('boss1', 'boss2', 'hero1', 'hero2'):
            b = rd.get(k)
            if isinstance(b, dict) and valid_bosses is not None:
                if b.get('boss') and b['boss'] not in valid_bosses:
                    continue        # that boss doesn't appear in this mission
            # One section per boss/hero rather than a single "Boss" heap: a level
            # can field several (Reach's Pillar of Autumn fields four) and lumping
            # them together hid which character each card actually hits.
            add(b, 'Boss: %s' % b['boss'] if isinstance(b, dict) and b.get('boss')
                else 'Boss', 5)
        # Skulls carry no per-field targets; they reach the patcher through their
        # `skull` key, and they only get there by being collected here first.
        for k in ('skull1', 'skull2'):
            sk = rd.get(k)
            # a skull past its duration (Options -> Skulls) is no longer collected
            if isinstance(sk, dict) and skull_active(sk, mission_id, levels_done):
                add(sk, 'Skull', 4)
        for k in ('exhaust1', 'exhaust2'):
            ex = rd.get(k)
            if isinstance(ex, dict) and (mission_id is None
                                         or ex.get('_exhaust_mission') == mission_id):
                add(ex, 'Exhaust', 6)
    return [seen[k] for k in order]


# Bump when the MEANING of a written value changes, so codes from before and after
# don't compare equal and quietly suggest two players are in sync when they aren't.
SIGNATURE_VERSION = 3


# the tag of a row about this machine's MCC FILES outside the maps: the ports' glyphs in
# the live icon font packages and their banks in the live sound packages (port_glyphs,
# port_sounds). Written once per install, so an 'added' row appears only on the machine
# whose files lacked the data -- a fresh partner install, a bank-volume knob change --
# while the MAP is the same; in the patch code it told two players they were out of sync
# over byte-identical maps (review U4 F3). Machine rows: shown, not hashed.
MCC_FILES_TAG = 'MCC files'


def is_machine_row(r):
    """A row for THIS machine's game state, not for the map: a live MCC write ('MCC
    process'), a halo1.dll / halo2.dll option sync, or a port glyph / sound bank put into
    this install's files (MCC_FILES_TAG). The dll syncs report only what CHANGED, so the
    first patch after an option change carried rows a repeat patch did not -- a different
    code and a different Applied count for the same map (user, 2026-10-27: a10 and 04b
    patched twice); the port rows the same way, on the one machine whose files lacked
    them."""
    tag = str(r.get('tag') or '')
    return tag in ('MCC process', MCC_FILES_TAG) or tag.lower().endswith('.dll')


def is_dll_state_row(r):
    """A halo1.dll / halo2.dll option's state in the dll FILE after the patch. The
    enhancer syncs every dll option on every patch and reports each one (quiet=False),
    already-as-wanted included, so this is the dll's resulting state, the same on a
    repeat patch -- and it belongs in the patch code: two machines with different dll
    options are not playing the same patch (user, 2026-10-27). The running-MCC rows are
    left out (they exist only while MCC is open), and so are one-off clean-ups that mark
    themselves sig=False (h1_charge_latch retiring its v1)."""
    return (str(r.get('tag') or '').lower().endswith('.dll')
            and not str(r.get('field') or '').startswith('running MCC')
            and r.get('sig', True))


def patch_signature(results, map_path=None, difficulty=None):
    """A short code identifying WHAT a patch wrote, for two players to compare.

    Built from the writes that actually landed — tag, field and the resulting value —
    not from the typed magnitudes, because the same magnitude on a different starting
    value produces different gameplay, and that is the disagreement worth catching.
    Sorted, so the order effects happen to be applied in can't change it, and rounded,
    so float noise can't either. The map and difficulty are folded in as well: the same
    edits on another level or difficulty are not the same patch.

    Codes are only comparable between the same tool version, since a change to how a
    value is computed SHOULD produce a different code — hence SIGNATURE_VERSION, bumped
    whenever the way values are computed changes."""
    lines = []
    for r in results or []:
        if not (r.get('ok') and not r.get('skip')):
            continue                       # skips/failures wrote nothing
        if is_machine_row(r) and not is_dll_state_row(r):
            continue                       # live MCC writes: only while MCC is open
        new = r.get('new')
        if isinstance(new, float):
            new = f"{new:.4f}"
        elif isinstance(new, str):
            # A file row's value can carry a note on whether it was ALSO pushed into
            # the running MCC ("-- pushed live ...", "-- RESTART MCC to apply"). That
            # note depends on MCC being open, not on what was written, so patching with
            # MCC closed and then again with it running gave two different codes.
            for sep in (' -- ', ' — '):
                new = new.split(sep)[0]
        lines.append(f"{r.get('tag', '')}|{r.get('field', '')}|{new}")
    if not lines:
        return None
    head = f"{os.path.basename(str(map_path or ''))}|{difficulty or ''}|{SIGNATURE_VERSION}"
    blob = head + '\n' + '\n'.join(sorted(lines))
    digest = hashlib.sha256(blob.encode('utf-8')).digest()
    code = base64.b32encode(digest).decode('ascii').rstrip('=')[:8]
    return f"{code[:4]}-{code[4:8]}"


def _tag_variants(tag):
    """Every concrete tag string a mod's `tag` can stand for. A run holds effects
    UNRESOLVED, so the tag may still be a {game: tag} dict (see collect_effects)."""
    if isinstance(tag, str):
        return [tag]
    if isinstance(tag, dict):
        return [v for v in tag.values() if isinstance(v, str)]
    return []


def card_keys(eff):
    """{(tag, name, owner)} of the cards behind an effect, for every tag variant.

    The key that still matches between a run's RAW rounds and the same cards resolved
    for one game -- effect_key's rows id does not (resolving drops the other games'
    rows). Used for "picked this round" and "already patched", where two cards that
    share tag and name must not answer for each other (review U5 K4)."""
    members = eff.get('members') or [(eff.get('weapon'), eff.get('enemy'),
                                      eff.get('equipment'), None, eff.get('name'))]
    out = set()
    for tag in _tag_variants(eff.get('tag')):
        for w, e, q, b, _n in members:
            out.add((tag, eff.get('name'), w or q or b or e or ''))
    return out


def latest_round_keys(rounds, mission_id=None):
    """card_keys of every effect picked in the LAST round, so the patcher can
    highlight this round's picks — including ones drafted in an earlier round too,
    which carry no other visual cue and are otherwise hard to find in a long list.

    Built by running collect_effects over just that round, so it follows exactly the
    same slots (both players, enemies, wildcards, bosses, exhausts) automatically."""
    if not rounds:
        return set()
    keys = set()
    for e in collect_effects(rounds[-1:], mission_id):
        keys |= card_keys(e)
    return keys


def group_effects(effects):
    """Group effects by their source group, ordered (weapons, player, specific
    enemies, enemy-general, friend, boss), then by group name. Returns an
    ordered list of (group_name, [effects])."""
    groups = {}
    for e in effects:
        groups.setdefault(e.get('group', '?'), []).append(e)
    def key(g):
        return (min(x.get('cat', 9) for x in groups[g]), g)
    return [(g, groups[g]) for g in sorted(groups, key=key)]


def preset_key(tag, name, field, game=None, owner=None):
    """Cache key for a remembered magnitude/preset. `game` is included so the
    same effect can have different remembered values per game — most tags
    already differ by game (naturally separating the cache), but a few (e.g.
    matg-based effects) share the same tag/field in both games, and the right
    magnitude for the same field can still differ in scale between engines.

    card-stacking: a remembered magnitude is now the op ONE pick applies, and the
    patcher applies it once per pick (stack_op). Keys end in `||step` so the old
    cumulative values, typed by hand for the whole run so far, are never read as
    per-pick steps -- they would be multiplied again. They stay in the file.

    `owner`: given only for a card that shares tag AND name with another owner's
    card of other rows (an effect's `namesake`: the grenades' 'Maximum Count', the
    equipment 'Brute Drop Chance'). Its numbers are kept under 'name [owner]', so the
    frag cap's magnitude is not the plasma cap's. Every other card's key is unchanged
    (review U5 K4)."""
    base = f"{tag}||{name} [{owner}]||{field}" if owner else f"{tag}||{name}||{field}"
    return (f"{base}||{game}" if game else base) + '||step'


def stack_op(text, count, vanilla=None, from_zero=None, steps=None):
    """The op a card picked `count` times applies, from its per-pick op `text`.

    LINEAR (user, 2026-09-27): *1.2 picked 3 times is *1.6 (1 + 3 x 0.2), *0.8 three
    times is *0.4, never below 0; +1 three times is +3; a set (=n) is a set however
    often it is picked. `from_zero` is a per-pick ladder of ops used instead when the
    field's vanilla value is 0 (Zoom on a weapon that ships without one): pick k uses
    entry k, and past its end the last entry holds. Returns the op text, or '' for no
    edit. `count` below 1 is treated as 1 (a card in the list was picked at least once).
    """
    n = max(1, int(count or 1))
    if from_zero and vanilla is not None and float(vanilla) == 0.0:
        return str(from_zero[min(n, len(from_zero)) - 1])
    if steps:
        # IRREGULAR steps (user, 2026-09-28): entry k is the op for k picks, applied to
        # vanilla -- Grenade Collateral ["*0.5", "=0.1"]: halved, then 0.1 for good.
        return str(steps[min(n, len(steps)) - 1])
    parsed = hm.parse_operator(text)
    if not parsed:
        return (text or '').strip()
    op, val = parsed
    if n == 1:
        return hm.normalize_op_text(text)
    if op == 'mul':
        return '*' + _fmt_num(max(0.0, 1.0 + (val - 1.0) * n))
    if op in ('add', 'sub'):
        return ('+' if op == 'add' else '-') + _fmt_num(val * n)
    return hm.normalize_op_text(text)            # set: the same however often


ZOOM_STAGE_FIELDS = ('Magnification Range', 'Magnification Range Max')


def zoom_stage_op(field, count, levels, step_text='', first_stage=None, default_step=None):
    """The op a Zoom card's magnification row applies for `count` picks (user, 2026-11-03).

    A weapon zooms through up to two stages: `Magnification Range` is the first,
    `Magnification Range Max` the second. The card first BUILDS the missing stages, then
    grows both:
      * no zoom (levels 0): pick 1 gives one stage at 2x, pick 2 a second at 4x;
      * one stage (levels 1): pick 1 adds the second at twice the first, and the first
        stays as it is;
      * two stages: nothing to build.
    Every pick past the building ones multiplies BOTH stages by the step (*1.5 in
    halo.json), stacked linearly like every card: two extra picks are x2.
    `first_stage` is the vanilla first-stage value, needed to place the second stage of a
    one-stage weapon; without it the second stage is set from its own value (on a
    one-stage weapon the two are equal). Returns the op text ('' for no edit), or None
    when this rule does not apply (not a magnification row, levels unknown).

    `step_text` is what the BOX holds, as it is; `default_step` the card's own step for a
    box that holds no multiplier. WITH BOTH STAGES PRESENT there is nothing to build, so
    the box means what every box means (review R2a, M2): an emptied box leaves the field
    alone, a typed =n or +n / -n goes through stack_op like any other row, a multiplier
    grows the stage. Since 92fb45cc the box was read as a multiplier only -- '=8', '+1'
    and an EMPTY box all wrote *1.5 on a two-stage weapon, against the box's own
    placeholder ("-n / +n / *n / =n"). While a stage is missing the build rule stands,
    whatever the box holds.
    """
    if field not in ZOOM_STAGE_FIELDS or levels is None:
        return None
    n = max(1, int(count or 1))
    lv = max(0, int(round(float(levels))))
    build = 2 if lv == 0 else (1 if lv == 1 else 0)
    extra = max(0, n - build)
    text = (step_text or '').strip()
    parsed = hm.parse_operator(text) if text else None
    if build == 0:
        if not text:
            return ''
        if not parsed or parsed[0] != 'mul':
            return stack_op(text, n)
    if not (parsed and parsed[0] == 'mul'):
        parsed = hm.parse_operator(default_step) if default_step else None
    grow = parsed[1] if parsed and parsed[0] == 'mul' else 1.5
    m = max(0.0, 1.0 + (grow - 1.0) * extra)
    second = field == 'Magnification Range Max'
    if lv == 0:
        base = 4.0 if (second and n >= 2) else 2.0
        return '=' + _fmt_num(base * m)
    if lv == 1 and second:
        if first_stage is not None:
            return '=' + _fmt_num(2.0 * float(first_stage) * m)
        return '*' + _fmt_num(2.0 * m)
    return '' if extra == 0 else '*' + _fmt_num(m)


def invert_step(text):
    """The same per-pick step pointed the OTHER way (user, 2026-10-01), mirrored the
    way stack_op stacks: *1.1 <-> *0.9, *0.5 <-> *1.5, +n <-> -n. A set (=n) has no
    direction and comes back unchanged, as does anything unparseable. Used by the
    patcher when a card's step is inverted (the effect's `invert_step`, or the
    per-card "Invert step" override)."""
    parsed = hm.parse_operator(text) if text else None
    if not parsed:
        return text
    op, val = parsed
    if op == 'mul':
        return '*' + _fmt_num(max(0.0, 2.0 - val))
    if op in ('add', 'sub'):
        return ('-' if op == 'add' else '+') + _fmt_num(val)
    return text


def _fmt_num(x):
    return ('%.6f' % x).rstrip('0').rstrip('.') or '0'


def against_op(text):
    """The op an `inverse` row gets when its group's box applies `text`, as op text
    (hm.invert_operator): '*1.4' for a box of '*0.6'. '' for a set or anything
    unparseable -- a set has an opposite only on a 0..1 row (apply_run)."""
    parsed = hm.parse_operator(text) if text else None
    if not parsed or parsed[0] not in ('mul', 'add', 'sub'):
        return ''
    op, val = hm.invert_operator(*parsed)
    return {'mul': '*', 'add': '+', 'sub': '-'}[op] + _fmt_num(val)


def _is_fraction_row(op):
    """Is this plan op bounded 0..1 by its card (a chance, a shield fraction)?"""
    try:
        return float(op.get('min')) == 0.0 and float(op.get('max')) == 1.0
    except (TypeError, ValueError):
        return False


# Set by load_presets() when the presets file EXISTS but could not be read; the patcher
# dialog reports it once and clears it.
PRESETS_LOAD_ERROR = None


def keep_unreadable(path):
    """Copy an unreadable file aside as <path>.unreadable -- never over an earlier copy.

    The FIRST unreadable file is the one holding the user's real data; any later one is
    a rewrite of the empty fallback, and copying it over the first would destroy exactly
    what this exists to keep. Returns the copy's path, or None if it could not be made.
    """
    kept = str(path) + '.unreadable'
    if os.path.exists(kept):
        return kept
    try:
        shutil.copy2(str(path), kept)
        return kept
    except Exception:
        return None


# The whole-enemy-population cards were renamed "General <card>" (2026-10-01) so they
# read apart from the per-enemy cards of the same name. Old name -> new, for saved runs
# (halo_enhancer.effect_rename). The two "AI Base Accuracy ..." halves were MERGED into
# the Halo 2/3 cards of the same name.
# NOT for remembered magnitudes any more (review R4a FA5, 2026-12-30): load_presets used
# to copy a number stored under an old name to the new name at EVERY load, the old key
# staying in the file -- so a renamed card that was put back to its default (which drops
# the new key) got the old number back at the next start, after every reset again. The
# user, 2026-12-29: "we don't need extra code for cross version compatibility" and
# "FA5's copying code is removed. - Correct." A number that still lies under an old name
# stays in the file and is no longer read; one already copied to a new name is that
# card's own number until the player resets it.
GENERAL_RENAMES = {
    # the Marines-on-your-side Incursion card, one day under its first name (2026-10-06/07)
    'Friend Marines': 'Human Incursion',
    'AI Base I am not scared': 'General I am not scared',
    'AI Base Target Tracking': 'General Tracking & Leading',
    'AI Base Firing Range': 'General Firing Range',
    'AI Base Grenade Chance': 'General Grenade Chance',
    'AI Base Melee Timing': 'General Melee Timing',
    'AI Base Melee Chance': 'General Melee Chance',
    'Player Preference': 'General Player Preference',
    'Fight Flank Chance': 'General Fight Flank Chance',
    'Enemy damage': 'General Enemy damage',
    'Enemy Vitality': 'General Enemy Vitality',
    'Enemy Shield': 'General Enemy Shield',
    'Enemy Recharge': 'General Enemy Recharge',
    'Infection Forms': 'General Infection Forms',
    'Rate of Fire': 'General Rate of Fire',
    'Projectile Error': 'General Projectile Error',
    'Burst Error': 'General Burst Error',
    'New Target Delay': 'General New Target Delay',
    'Burst Seperation': 'General Burst Seperation',
    'Target Tracking': 'General Target Tracking',
    'Target Leading': 'General Target Leading',
    'Overcharge Chance': 'General Overcharge Chance',
    'Special Fire Delay': 'General Special Fire Delay',
    'Guidance Vs Player': 'General Guidance Vs Player',
    'Melee Delay': 'General Melee Delay',
    'Grenade Chance Scale': 'General Grenade Chance Scale',
    'Grenade Timer Scale': 'General Grenade Timer Scale',
    'Major Upgrades (Normal)': 'General Major Upgrades (Normal)',
    'Major Upgrades (Few)': 'General Major Upgrades (Few)',
    'Major Upgrades (Many)': 'General Major Upgrades (Many)',
    'Player Vehicle Ram Chance': 'General Player Vehicle Ram Chance',
    'Vision': 'General Vision',
    'Peripheral Vision': 'General Peripheral Vision',
    'Hearing Distance': 'General Hearing Distance',
    'Perception': 'General Perception',
    'Cower Time': 'General Cower Time',
    'Retreat Chance': 'General Retreat Chance',
    'Few Upgrade Chance': 'General Few Upgrade Chance',
    'Normal Upgrade Chance': 'General Normal Upgrade Chance',
    'Many Upgrade Chance': 'General Many Upgrade Chance',
    'Grenade Velocity': 'General Grenade Velocity',
    'Grenade Range': 'General Grenade Range',
    'Grenade Collateral': 'General Grenade Collateral',
    'Firing Patterns': 'General Firing Patterns',
    'Accuracy Bounds': 'General Accuracy Bounds',
    'Accuracy Time': 'General Accuracy Time',
    'Maximum Firing Distance': 'General Maximum Firing Distance',
    'AI Projectile Speed': 'General AI Projectile Speed',
    'Surprise Behavior': 'General Surprise Behavior',
    'Wildfire': 'General Wildfire',
    'Hide Behind Cover': 'General Hide Behind Cover',
    'Cover Threshold': 'General Cover Threshold',
    'Melee Reach': 'General Melee Reach',
    'Weapon Damage Modifier': 'General Weapon Damage Modifier',
    'Bursting': 'General Bursting',
    'AI Base Accuracy Bounds': 'General Accuracy Bounds',
    'AI Base Accuracy Time': 'General Accuracy Time',
    # split family of the merged AI Base accuracy pair
    'AI Base Accuracy': 'Accuracy',
}

# Each enemy's "Rate of Fire" card is "Volume of Fire" since 2026-12-28 (the user's name for
# the step that raises rate x burst length, see _volume_of_fire), and the Heretic Leader's
# hologram card with it. Old name -> new, for saved runs (halo_enhancer.effect_rename, which
# asks this FIRST for an enemy's or a boss's card: 'Rate of Fire' is also an old WEAPON card
# name and an old General one) and blacklist labels (ModifierDatabase.migrate_renamed_labels).
# Not for remembered magnitudes: see the note above GENERAL_RENAMES.
ENEMY_RENAMES = {
    'Rate of Fire': 'Volume of Fire',
    'Hologram Rate of Fire': 'Hologram Volume of Fire',
}


def load_presets(path):
    """The remembered magnitudes, {preset key: operator text}.

    A MISSING file is simply empty. An UNREADABLE one used to be treated the same way,
    and that was destructive: the patcher dialog saves its presets on every close, so a
    truncated file was replaced by whatever was typed that session and every other
    magnitude ever entered was gone, silently. The unreadable file is now kept (see
    keep_unreadable) and the reason recorded in PRESETS_LOAD_ERROR.
    """
    global PRESETS_LOAD_ERROR
    if not os.path.exists(path):
        return {}
    try:
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError('the top level is a %s, not an object' % type(data).__name__)
        return data
    except Exception as e:
        PRESETS_LOAD_ERROR = '%s: %s' % (type(e).__name__, e)
        keep_unreadable(path)
        return {}


def save_presets(path, presets):
    """Write the presets atomically: a write cut short used to leave the truncated file
    that load_presets then could not read."""
    tmp = str(path) + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(presets, f, indent=2, ensure_ascii=False)
    os.replace(tmp, str(path))


#: Mission id -> map file name, for the two games whose ids are only the START of the file
#: name. The names are fixed (they are the levels' own); every other game's id IS its file.
MISSION_MAP_FILES = {
    # Halo 2
    '01b': '01b_spacestation', '03a': '03a_oldmombasa', '03b': '03b_newmombasa',
    '04a': '04a_gasgiant', '04b': '04b_floodlab', '05a': '05a_deltaapproach',
    '05b': '05b_deltatowers', '06a': '06a_sentinelwalls', '06b': '06b_floodzone',
    '07a': '07a_highcharity', '07b': '07b_forerunnership', '08a': '08a_deltacliffs',
    '08b': '08b_deltacontrol',
    # Halo 3
    '010': '010_jungle', '020': '020_base', '030': '030_outskirts', '040': '040_voi',
    '050': '050_floodvoi', '070': '070_waste', '100': '100_citadel', '110': '110_hc',
    '120': '120_halo',
}


def default_map_path(mcc_root, map_subdir, mission_id):
    """<mcc_root>/<map_subdir>/<the mission's map file>: `<mission>.map`, or for Halo 2 and
    Halo 3 the level's own name (MISSION_MAP_FILES: '01b' is '01b_spacestation.map').
    The path is returned whether or not the file is there; the caller's is_file() test
    then gives its "map not found" stop.

    Until 2026-12-26 a missing exact file fell back to the FIRST file whose name begins
    with the id (review R2c-val, V6). Nothing between that lookup and m.save compared the
    file with the mission, so a patch could be written to a namesake: with Reach's
    m70.map gone (a Steam update deletes modded maps) the plan went into m70_a.map or
    Lone Wolf's m70_bonus.map; in Halo 2 and Halo 3, whose ids never match a file name,
    a copy that sorts before the real map ('010_jungle - Copy.map', '01b_backup.map') was
    patched instead of it, and the pool reads, the port checks and the patch log followed
    the copy. A stand-in was also copied into the Baselines folder as "pristine"."""
    if not map_subdir or not mcc_root:
        return ''
    d = Path(mcc_root).resolve() / map_subdir
    exact = d / f'{mission_id}.map'
    if exact.is_file():
        return str(exact)
    named = MISSION_MAP_FILES.get(str(mission_id))
    return str(d / f'{named}.map') if named else str(exact)


def baseline_path(map_path, baseline_root=None, map_subdir=None):
    """Where the PRISTINE copy of `map_path` lives -- the bytes every patch rebuilds from.

    Two stores, one meaning. With no `baseline_root` this is the sibling `<map>.bak`
    every game has always used. Given a root it becomes
    `<baseline_root>/<map_subdir>/<map name>`, so the originals can sit on another
    drive and the game folder holds only what MCC actually loads -- which also puts
    them out of reach of a Steam update, which deletes modded maps in place.

    `map_subdir` is carried through because one root has to hold five games whose map
    names collide: Halo 1 and Reach both use bare mission ids.

    A root that resolves back onto the live map itself is ignored rather than obeyed --
    patching would then read and write one file and the "seed the pristine copy" step
    would copy it over itself.
    """
    sibling = str(map_path) + '.bak'
    if not baseline_root:
        return sibling
    d = Path(baseline_root)
    if map_subdir:
        d = d / map_subdir
    cand = d / Path(map_path).name
    same = (os.path.normcase(os.path.abspath(str(cand)))
            == os.path.normcase(os.path.abspath(str(map_path))))
    return sibling if same else str(cand)


class BaselineUnreachable(OSError):
    """The configured baselines folder is on a drive that is not there right now."""


def existing_baseline(map_path, baseline_root=None, map_subdir=None):
    """The pristine copy to READ for `map_path`: the path that exists, or None.

    `baseline_path` answers where the baseline BELONGS, and must stay that literal --
    `map_vault.move_baselines` computes its destination with it, and a fallback there
    would hand back the source as its own destination, find the two "identical" and
    delete the only copy. Reading is a different question. With a root configured, a
    map whose baseline never moved (a game left out of --games, a conflict left alone)
    still has its pristine sibling `.bak`, and ignoring it meant patching the LIVE map
    -- possibly already patched -- as if it were pristine, then copying it into the root
    as the baseline. Silent, and permanent: every later patch rebuilt from it.

    Raises BaselineUnreachable when nothing exists here AND the root sits on a drive
    that is not mounted -- an unplugged external drive. Answering "no baseline" there
    would make the caller treat the live map as pristine.
    """
    cand = baseline_path(map_path, baseline_root, map_subdir)
    if os.path.exists(cand):
        return cand
    sibling = str(map_path) + '.bak'
    if baseline_root and os.path.exists(sibling):
        return sibling
    if baseline_root:
        drive = Path(baseline_root).anchor
        if drive and not os.path.exists(drive):
            raise BaselineUnreachable(
                'the baselines folder %s is not reachable (is its drive connected?) -- '
                'refusing to treat the live map as pristine' % baseline_root)
    return None


# Some H2 char fields (e.g. Placement Properties' Upgrade Chance family) are
# difficulty-variant by SUFFIX ("<field> (Legendary)") using different tier
# names than the matg/weap-style difficulty PREFIX ("Impossible <field>"),
# which uses the tool's own Easy/Normal/Hard/Impossible combo-box names.
DIFFICULTY_SUFFIX_MAP = {'Easy': 'Easy', 'Normal': 'Normal', 'Hard': 'Heroic', 'Impossible': 'Legendary'}


def apply_difficulty(field, op, target_difficulty):
    """Expand a field name for the run's configured difficulty, per the
    target's flavor: 'difficulty' prefixes the matg/weap-style name; 'diff_suffix'
    appends the char-plugin style "(Name)" using DIFFICULTY_SUFFIX_MAP; 'diff_prefix'
    PREPENDS that same Heroic/Legendary tier name (e.g. H2 char Accuracy fields are
    named "Legendary Accuracy Bounds"). Note there is no 'Easy' accuracy tier, so an
    Easy run simply won't resolve those and skips them."""
    if op.get('difficulty'):
        return f"{target_difficulty} {field}"
    if op.get('diff_suffix'):
        return f"{field} ({DIFFICULTY_SUFFIX_MAP.get(target_difficulty, target_difficulty)})"
    if op.get('diff_prefix'):
        # H2 char accuracy tiers are Normal/Heroic/Legendary — there is NO 'Easy'
        # tier, so an Easy run produces a field name that won't resolve and the
        # target is simply skipped (surfaced in the editor as "not defined for …").
        return f"{DIFFICULTY_SUFFIX_MAP.get(target_difficulty, target_difficulty)} {field}"
    if op.get('diff_prefix_nl'):
        # Two-tier fields that only define Normal + Legendary (e.g. H2 Body/Shield
        # Vitality): Impossible -> Legendary, every other difficulty -> Normal.
        tier = 'Legendary' if target_difficulty == 'Impossible' else 'Normal'
        return f"{tier} {field}"
    return field


# The three whole-game dials in `matg globals\globals` -> Difficulty. Each is stored
# per difficulty ("Normal Enemy Damage", "Impossible Enemy Shield", ...), which is what
# `apply_difficulty` builds, so the baseline only ever touches the tier being played.
# A fourth, 'rof' -> Rate Of Fire, was removed on the user's word (2026-12-29): only
# Halo 1 reads that scale (seen in play in Halo 2, Reach and Halo 4, which ignore it),
# and there the General Rate of Fire card steps it.
DIFFICULTY_BASELINE_FIELDS = {
    'vitality': 'Enemy Vitality',
    'shield': 'Enemy Shield',
    'damage': 'Enemy Damage',
}


def read_difficulty_baseline(m, registry, target_difficulty):
    """{key: current value} for the dials at this difficulty, or None per key."""
    plugin = registry.get('matg')
    out = {}
    for key, field in DIFFICULTY_BASELINE_FIELDS.items():
        out[key] = None
        if plugin is None:
            continue
        try:
            out[key] = m.read_first('matg', 'globals' + chr(92) + 'globals',
                                    '%s %s' % (target_difficulty, field), plugin,
                                    block='Difficulty')
        except Exception:
            pass
    return out


def name_enum_results(results, fld):
    """Annotate an enum field's results with the OPTION NAMES behind old/new.

    The raw codes are meaningless to read back ("2 -> 1") and, on any enum a game
    reordered, actively misleading -- Reach's Firing Noise 4 is Halo 3's 2. The
    numbers stay on the row for anything that computes with them; the summary and the
    patch file prefer the names.
    """
    opts = (fld or {}).get('options') or {}
    if not opts:
        return results
    byval = {v: n for n, v in opts.items()}
    for r in results:
        for key in ('old', 'new'):
            v = r.get(key)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                n = byval.get(int(v))
                if n:
                    r[key + '_name'] = n.title()
    return results


# ODST BODY RECHARGE (user, play session 2026-11-21). The Rookie's stamina (shield)
# recharges but health never does: on every campaign player model -- odst_recon, all
# nine levels' player representations 0-8 -- the body's Stun Time, Recharge Time and
# Health Recharge Velocity all ship 0 (New Damage Info, ODSTMCC hlmt). The stamina's
# own numbers show the rule: velocity = 1 / Recharge Time (5 s stun, 3 s, 0.3333).
# Both the time and the precomputed velocity are written, since which one the engine
# reads at runtime is not measured. odst_oni_op_player is written too (same values).
_ODST_PLAYER_MODELS = ('objects\\characters\\odst_recon\\odst_recon',
                       'objects\\characters\\odst_oni_op\\odst_oni_op_player')


def apply_odst_body_recharge(m, game, registry, spec):
    """spec = {'delay': s, 'time': s, 'fraction': 0..1}. Runs before the card ops, so
    a Recharge Delay card still scales the delay set here."""
    if str(game).strip() != 'Halo 3: ODST' or not spec:
        return []
    plug = registry.get('hlmt') if registry else None
    if plug is None:
        return [{'effect': 'ODST body recharge', 'ok': False, 'reason': 'no hlmt plugin'}]
    delay = max(0.0, float(spec.get('delay', 6.0)))
    rtime = max(0.1, float(spec.get('time', 10.0)))
    frac = min(1.0, max(0.05, float(spec.get('fraction', 1.0))))
    out = []
    for path in _ODST_PLAYER_MODELS:
        hits = m.find_tags('hlmt', path) or []
        if not hits:
            continue
        for t in hits:
            base = t[1] if isinstance(t, tuple) else t      # find_tags: (name, base)
            try:
                for field, val, nth in (('Stun Time', delay, 0), ('Recharge Time', rtime, 0),
                                        ('Recharge Fraction', frac, 0),
                                        ('Health Recharge Velocity', frac / rtime, 0)):
                    m.write_tag_field(base, field, val, plug, block='New Damage Info',
                                      index=0, nth=nth)
            except Exception as ex:
                out.append({'effect': 'ODST body recharge', 'tag': path, 'ok': False,
                            'reason': str(ex)})
                continue
            out.append({'effect': 'ODST body recharge', 'tag': path.rsplit(chr(92), 1)[-1],
                        'field': 'health', 'ok': True, 'old': 'never recharges',
                        'new': 'after %.1f s, full in %.1f s, up to %d%%'
                               % (delay, rtime, round(frac * 100))})
    return out or [{'effect': 'ODST body recharge', 'ok': False,
                    'reason': 'no ODST player model on this map'}]


def apply_difficulty_baseline(m, registry, target_difficulty, spec):
    """Set the whole-game enemy dials BEFORE any effect runs.

    `spec` = {'vitality'|'shield'|'damage': absolute value or None}. A None (or a
    value equal to what is already there) leaves the field alone. A key that is no dial
    is not read.

    SCALING DIFFICULTY (opt-in, user 2026-10-25): spec['scale'] = {key: percent per level}
    and spec['steps'] = levels completed in the run. A dial starts from its value (the
    baseline's, or the game's own where the baseline leaves it vanilla) and gets either
    start + pct/100 x steps (spec['additive'], user 2026-10-31: the default, the same
    step on every game's dial) or start x (1 + pct/100 x steps). Linear both ways, and
    from the .bak every patch, so it never compounds.

    These are SET, not scaled, and they run first on purpose: every enemy effect in a
    run then multiplies up from the chosen baseline rather than from Bungie's. Because
    `apply_run` always rebuilds from the pristine `.bak`, "before" means the shipped
    value every time -- the baseline never compounds across patches.
    """
    plugin = registry.get('matg')
    rows = []
    if not spec:
        return rows
    base = {'effect': 'Difficulty baseline', 'tag': 'matg globals' + chr(92) + 'globals'}
    if plugin is None:
        return [{**base, 'field': 'baseline', 'ok': False, 'reason': 'no matg plugin'}]
    scale = spec.get('scale') or {}
    steps = int(spec.get('steps') or 0)
    additive = bool(spec.get('additive'))
    shipped = (read_difficulty_baseline(m, registry, target_difficulty)
               if steps and any(scale.values()) else {})
    for key, field in DIFFICULTY_BASELINE_FIELDS.items():
        want = spec.get(key)
        pct = float(scale.get(key) or 0.0)
        if pct and steps:
            start = want if want is not None else shipped.get(key)
            if start is not None:
                if additive:
                    want = float(start) + pct / 100.0 * steps
                    note = '+%g after %d level(s) (+%g each)' % (
                        round(pct / 100.0 * steps, 4), steps, round(pct / 100.0, 4))
                else:
                    want = float(start) * (1.0 + pct / 100.0 * steps)
                    note = '+%g%% after %d level(s) (%g%% each)' % (
                        round(pct * steps, 2), steps, pct)
                # an information row; the dial's own row below carries old -> new
                rows.append({'effect': 'Difficulty scaling', 'tag': base['tag'],
                             'field': field, 'ok': True, 'old': round(float(start), 4),
                             'new': note})
        if want is None:
            continue
        name = '%s %s' % (target_difficulty, field)
        # apply_field already returns summary-shaped rows (ok/old/new, or ok=False with
        # a reason), so they are labelled and passed straight through rather than the
        # result being re-derived here.
        for r in m.apply_field('matg', 'globals' + chr(92) + 'globals', name, 'set',
                               float(want), plugin, block='Difficulty'):
            rows.append({**r, **base})
    return rows


#: Halo 1 weap Triggers (0x4FC, 0x114 an element): (time, runtime rate) offset pairs --
#: rate of fire acceleration / deceleration, error acceleration / deceleration
H1_TRIGGERS, H1_TRIGGER_SIZE = 0x4FC, 0x114
H1_TRIGGER_RATES = ((0x0C, 0xF8), (0x10, 0xFC), (0x38, 0x100), (0x3C, 0x104))


def sync_h1_trigger_rates(m):
    """Every Halo 1 trigger's four runtime rates re-derived from its times. Only rates
    that no longer match are written, so an untouched map changes nothing."""
    import struct
    rows = []
    for path, base in m.find_tags('weap', '*'):
        count, ptr = struct.unpack_from('<iI', m.data, base + H1_TRIGGERS)
        if count <= 0 or count > 8:
            continue
        first = ptr - m.magic
        for i in range(count):
            e = first + i * H1_TRIGGER_SIZE
            for t_off, r_off in H1_TRIGGER_RATES:
                t = struct.unpack_from('<f', m.data, e + t_off)[0]
                want = 1.0 / (30.0 * t) if t > 0 else 1.0
                have = struct.unpack_from('<f', m.data, e + r_off)[0]
                if abs(have - want) > 1e-5 * max(1.0, want):
                    struct.pack_into('<f', m.data, e + r_off, want)
                    rows.append({'effect': 'trigger rates follow times', 'tag': 'weap ' + path,
                                 'field': 'trigger %d rate @0x%X' % (i, r_off), 'ok': True,
                                 'old': round(have, 5), 'new': round(want, 5)})
    return rows


# ---- object functions (a `function_output` row) ------------------------------------
# A weapon's object functions (tag block `Functions`, 0x40 bytes an element in Reach)
# turn one of its own values -- heat, age, a firing state -- into another the engine
# reads by name. The Reach Plasma Repeater ships `Heat Generated Per Round` 0 and names
# the function `heat_generated_per_round` in the stringid beside it (plugin: "function
# value sets the amount of heat to add to the weapon each tick the barrel is firing"),
# so its heat per shot is that function's output and no field row can reach it (review
# U5 follow-up, item 35; user, 2026-12-22: 'worth building. Heat is an integral system
# of the weapon'). No other weapon in Reach and none in Halo 4 uses it.
#
# The function data: byte 0 the type, byte 1 flags, two unused bytes, then two floats,
# the LOWER and UPPER bound the function's shape is mapped into -- read off all 80
# weapon functions of Winter Contingency: 0 / 1 on every plain one, 0.5 / 1 on the two
# barrel-spin functions, 0.06 / 0.25 on the repeater's heat_loss, and 0.03 / 0.03 on
# heat_generated_per_round, a constant (type 1). Scaling both bounds scales the output
# whatever the shape is.
FUNCTION_GAMES = ('Halo Reach',)
_FN_EXPORT, _FN_DATA, _FN_DATA_PTR = 0x8, 0x18, 0xC


def function_outputs(m, game, cls, path, plugin, name):
    """[(tag path, lower bound, upper bound, offset of the function data)] for every
    tag matching (cls, path) that exports the object function `name`. [] where the game
    is not mapped, the map cannot resolve stringids, or no tag has the function.
    The tag is named by its FULL path: scale_function_output puts it on its result row,
    and the patch dialog matches a card's rows by the card's own tag path
    (MagnitudeEditorDialog._result_is_mine). While this returned the last part alone, the
    Reach Plasma Repeater's Heat Per Round was never recognised as used up (review R3b,
    HJ14). A caller that wants the short name cuts it off itself."""
    if (str(game).strip() not in FUNCTION_GAMES or plugin is None
            or not hasattr(m, 'resolve_stringid')):
        return []
    probe = plugin.find('Minimum Value', 'Functions', 0)
    if not probe:
        return []
    out = []
    for part in str(path).split(' & '):
        for tpath, tbase in m.find_tags(cls, part.strip()):
            for el in m.follow_all(tbase, probe['block_offsets'], probe.get('block_sizes'), 'all'):
                if m.resolve_stringid(m.u32(el + _FN_EXPORT)) != name:
                    continue
                size = m.i32(el + _FN_DATA)
                off = m.data2off(m.u32(el + _FN_DATA + _FN_DATA_PTR))
                if off is None or size < 12:
                    continue
                lo, hi = struct.unpack_from('<2f', m.data, off + 4)
                out.append((tpath, lo, hi, off))
    return out


def scale_function_output(m, game, cls, path, plugin, name, oper, val, cmin=None, cmax=None):
    """Apply an operator to both output bounds of the object function `name` on every
    tag matching (cls, path). Result rows like apply_field's: old / new are the lower
    bound (the two are equal on the one function that uses this today)."""
    ref = f"{cls} {path}"
    if str(game).strip() not in FUNCTION_GAMES:
        return [{'tag': ref, 'ok': False,
                 'reason': 'function rows are mapped for %s only' % ', '.join(FUNCTION_GAMES)}]
    rows = function_outputs(m, game, cls, path, plugin, name)
    if not rows:
        return [{'tag': ref, 'ok': False,
                 'reason': f"no object function '{name}' on this tag in this map"}]
    out, done = [], set()
    for tpath, lo, hi, off in rows:
        if off in done:
            continue                    # two tags sharing one function block
        done.add(off)
        new = []
        for v in (lo, hi):
            n = hm.OP_FUNCS[oper](v, val)
            if cmin is not None:
                n = max(n, float(cmin))
            if cmax is not None:
                n = min(n, float(cmax))
            new.append(float(n))
        struct.pack_into('<2f', m.data, off + 4, *new)
        r = {'tag': f"{cls} {tpath}", 'ok': True, 'old': lo, 'new': new[0]}
        if (new[0], new[1]) == (lo, hi):
            r.update(skip=True, reason='already at this value')
        out.append(r)
    return out


# RUNTIME TWINS. A weapon's fire-rate ramp and a character's recharge are stored twice: the
# TIME the editor shows, and a RATE the tools precompute from it when the tag is built --
# and the engine reads the rate. Seen in game (Reach, reports/u5_ingame_tests.md, tests 1
# and 9): a weapon with only the rate changed ramped differently and one with only the
# time changed did not; a shield with the time x100 recharged as before and one with the
# velocity / 100 did not recharge. So a card that steps the time alone -- the thirteen
# Ramp Up cards, the Shield and Body Recharge Time cards -- changed nothing.
# The relation is exact on every shipped tag of every baseline (the validator's rule 21
# reads them all): rate = 1 / time, Halo 1's ramp per tick (1 / (30 x time)), and one
# fixed value where the time is 0. After the card ops the patcher therefore brings every
# rate back in step with its time (sync_runtime_twins): whichever of the two a game
# reads, both say the same, and no card needs a row for it. Halo 1's rows are here for
# the validator; its patch-time pass is the older sync_h1_trigger_rates.
#   class, block {game: name; None = every other game}, time field, rate field,
#   the rate where the time is 0 {game: value}, ticks a second the rate counts in {game: n}
_RUNTIME_TWINS = (
    ('weap', {'Halo 1': 'Triggers', None: 'Barrels'}, 'Acceleration Time',
     'Rate Of Fire Acceleration Rate', {'Halo 1': 1.0, 'Halo 2': 1000.0, None: 30.0}, {'Halo 1': 30.0}),
    ('weap', {'Halo 1': 'Triggers', None: 'Barrels'}, 'Deceleration Time',
     'Rate Of Fire Deceleration Rate', {'Halo 1': 1.0, 'Halo 2': 1000.0, None: 30.0}, {'Halo 1': 30.0}),
    ('char', {None: 'Vitality Properties'}, 'Body Recharge Time',
     'Runtime Body Recharge Velocity', {None: 0.0}, {}),
    ('char', {None: 'Vitality Properties'}, 'Shield Recharge Time',
     'Runtime Shield Recharge Velocity', {None: 1000.0}, {}),
)


def runtime_twin_rate(game, twin, t):
    """The rate the tools store beside a time of `t` (one row of _RUNTIME_TWINS)."""
    _cls, _blk, _tf, _rf, zero, ticks = twin
    if t <= 0:
        return float(zero.get(game, zero.get(None)))
    return 1.0 / (float(ticks.get(game, 1.0)) * t)


def runtime_twins_off(m, game, plugin_for):
    """Every element whose runtime rate is NOT what its time gives: [(twin row, tag name,
    address of the rate, time, stored rate, the rate it should be)]. Read-only.
    `plugin_for(cls)` -> the class's plugin or None. On a shipped map the list is empty;
    after the card ops it holds exactly the elements whose time a card has moved."""
    game = str(game).strip()
    out = []
    for twin in _RUNTIME_TWINS:
        cls, blk, tf, rf, _zero, _ticks = twin
        plug = plugin_for(cls)
        if plug is None:
            continue
        block = blk.get(game, blk.get(None))
        ft, fr = plug.find(tf, block), plug.find(rf, block)
        if not ft or not fr or ft['block_offsets'] != fr['block_offsets'] \
                or ft['type'] not in hm.FLOAT_TYPES or fr['type'] not in hm.FLOAT_TYPES:
            continue                    # this game's plugin has no such pair (Halo 1 char)
        spec = ['all'] * len(ft['block_offsets'])
        for name, base in m.find_tags(cls, '*'):
            for leaf in m.follow_all(base, ft['block_offsets'], ft.get('block_sizes'), spec):
                t = struct.unpack_from('<f', m.data, leaf + ft['offset'])[0]
                r = struct.unpack_from('<f', m.data, leaf + fr['offset'])[0]
                want = runtime_twin_rate(game, twin, t)
                if abs(r - want) > 1e-3 * max(1.0, abs(want)):
                    out.append((twin, name, leaf + fr['offset'], t, r, want))
    return out


def sync_runtime_twins(m, game, registry):
    """After the card ops: write every runtime rate its time now gives (see _RUNTIME_TWINS).
    One result row per tag and rate field."""
    rows, seen = {}, set()
    for twin, name, at, t, r, want in runtime_twins_off(m, game, registry.get):
        if at in seen:                  # two tags can share one block
            continue
        seen.add(at)
        struct.pack_into('<f', m.data, at, want)
        key = (twin[0], name, twin[3])
        row = rows.get(key)
        if row is None:
            rows[key] = {'effect': 'Runtime rate', 'tag': '%s %s' % (twin[0], name),
                         'field': twin[3], 'ok': True, 'derived': True, 'old': r, 'new': want,
                         'detail': 'follows %s %s' % (twin[2], _fmt_num(t))}
        else:
            row['elements'] = row.get('elements', 1) + 1
    return list(rows.values())


def _apply_derived(m, cls, path, effect_name, op, plugin):
    """Write a derived field (the sum of its source fields' CURRENT values) into every
    tag matching (cls, path), through the parser's own per-tag read and write: every
    map class has the pair, with one signature.

    This used to answer "derived fields are Halo 2 only" for any map without `p2o`.
    The guard dates from when there were two games and was there to keep Halo 1 out,
    whose weap plugin has no 'Rounds Inventory Maximum'. It kept Halo 3, ODST, Reach
    and Halo 4 out as well, where 60 card x game rows declare 'Rounds Total Maximum =
    Rounds Inventory Maximum + Rounds Loaded Maximum' and the dialog shows the sum:
    the total stayed at its shipped figure beside the raised ceiling, and with it the
    starting weapons, which this module arms from that total after the ops (review U5
    K5). The identity is measured, not assumed: on every weap tag with a magazine on
    every baseline -- Halo 2 27 tags, Halo 3 27, ODST 26, Reach 22, Halo 4 46 -- the
    total is exactly inventory + loaded.

    The plugin decides now: a game whose plugin lacks the field or one of its sources
    (Halo 1) gets a failure row that names them, not a skip."""
    field, block = op['field'], op.get('block')
    index = op.get('index', 0) or 0
    ref = f"{cls} {path}"
    absent = [f for f in [field] + list(op['derived']) if plugin.find(f, block, 0) is None]
    if absent:
        return [{'effect': effect_name, 'tag': ref, 'field': field, 'ok': False,
                 'reason': "not in this game's plugin: " + ', '.join(absent)}]
    tags = m.find_tags(cls, path)
    if not tags:
        return [{'effect': effect_name, 'tag': ref, 'field': field,
                 'ok': False, 'reason': 'not present in this map'}]
    results = []
    for tpath, tbase in tags:
        vals = [m.read_tag_field(tbase, sf, plugin, block, index)
                for sf in op['derived']]
        r = {'effect': effect_name, 'tag': f"{cls} {tpath}", 'field': field,
             'derived': True}
        if any(v is None for v in vals):
            results.append({**r, 'ok': False, 'reason': 'source field unresolved'})
            continue
        total = sum(vals)
        old = m.write_tag_field(tbase, field, total, plugin, block, index)
        if old is None:
            results.append({**r, 'ok': False, 'reason': 'derived field unresolved'})
        else:
            # what the field HOLDS: the write is held to the field's type, and two
            # int16 sources can sum past one
            new = m.read_tag_field(tbase, field, plugin, block, index)
            results.append({**r, 'ok': True, 'old': old,
                            'new': total if new is None else new})
    return results


def _constraint_pairs(m, cls, path, constraints, plugin):
    """[(entry number, entry, tag path, tag base, field value, `of` value)] for every
    readable pair of an effect's `constraints` on every tag it names."""
    out = []
    if plugin is None:
        return out
    tags = m.find_tags(cls, path)
    for n, c in enumerate(constraints or []):
        field, other = c.get('field'), c.get('of')
        if not field or not other:
            continue
        block, index = c.get('block'), c.get('index', 0) or 0
        for tpath, tbase in tags:
            try:
                v = m.read_tag_field(tbase, field, plugin, block, index)
                ov = m.read_tag_field(tbase, other, plugin, block, index)
            except Exception:
                continue
            if v is not None and ov is not None:
                out.append((n, c, tpath, tbase, v, ov))
    return out


def _constraint_broken(c, v, ov):
    """'above' / 'below' when `v` is on the wrong side of `ov` for entry `c`, else ''."""
    if c.get('not_above') and v > ov:
        return 'above'
    if c.get('not_below') and v < ov:
        return 'below'
    return ''


def _constraint_state(m, cls, path, constraints, plugin):
    """{(tag base, entry number)} of the relations that are ALREADY broken, taken
    before an effect's ops run (see _apply_constraints)."""
    return {(tbase, n) for n, c, _tp, tbase, v, ov in
            _constraint_pairs(m, cls, path, constraints, plugin) if _constraint_broken(c, v, ov)}


def _apply_constraints(m, cls, path, effect_name, constraints, plugin, broken_before=()):
    """Hold an effect's declared relations between two of its own fields.

    Each entry: {field, block, index, not_above | not_below, of}. After the effect's
    ops have run, `field` is re-read per tag and clamped to the current value of `of`
    if it has crossed it. Per tag rather than via read_first, because one card may name
    several tags (ODST's plasma_rifle & plasma_rifle_red) whose values differ.

    CROSSED is meant literally: `broken_before` (_constraint_state, taken before the
    ops) names the pairs that were on the wrong side already, and those are left as
    they are, with a Skipped row. The clamp exists so a card cannot invert a range, not
    to correct the game: Halo 3 and ODST ship the needler shard with Timer 4.75 above
    Timer Max 4.0 on every level, and "Timer Max not below Timer" would otherwise lift
    Timer Max onto Timer with every Needle Timer pick (measured on all 59 baselines:
    the one pair the twelve constraint cards find broken in stock data).

    Reports only when it actually moves something — a clamp that fires silently would
    look like the typed magnitude was ignored.
    """
    out = []
    for n, c, tpath, tbase, v, ov in _constraint_pairs(m, cls, path, constraints, plugin):
        side = _constraint_broken(c, v, ov)
        if not side:
            continue
        field, other = c['field'], c['of']
        row = {'effect': effect_name, 'tag': f"{cls} {tpath}", 'field': field}
        if (tbase, n) in broken_before:
            out.append({**row, 'ok': True, 'skip': True,
                        'reason': '%s was %s %s before this card (now %s against %s): the '
                                  'game ships them that way, left as they are'
                                  % (field, side, other, _fmt_num(v), _fmt_num(ov))})
            continue
        m.write_tag_field(tbase, field, ov, plugin, c.get('block'), c.get('index', 0) or 0)
        out.append({**row, 'ok': True, 'old': v, 'new': ov, 'clamped': True,
                    'reason': '%s must not be %s %s' % (field, side, other)})
    return out


# --- giving an INHERITING character its own tag block -------------------------
#
# Character tags inherit through `Parent Character` (a tagRef at +0x4 in Halo 2,
# Halo 3, ODST and Reach alike). Several Hero-class enemies define nothing of their
# own -- Halo 2's elite_honor_guard and Halo 3/ODST's elite_specops_commander
# populate NO blocks at all -- so their Vitality Properties reflexive is count 0 and
# a card aimed at them patches nothing, while a card aimed at the parent buffs every
# sibling. Seeding the child its own copy is what makes such a card possible.
#
# The DATUM inside a tagRef is not at a fixed offset: Halo 2's tagRefs are 8 bytes
# with it at +0x4, everything later 16 bytes with it at +0xC -- the same split
# _STARTING_SLOTS records for weapon refs. Reading Halo 2 with the later offset picks
# a WRONG parent and seeds from garbage, which is exactly what it did before this was
# pinned down, so it is derived from the parser rather than guessed.
_PARENT_REF = 0x4
# Space for a grown block comes from the padding at the END of a data partition and
# from nowhere else (see _h3_reserve). This many bytes stay untouched behind the
# partition's last structure and in front of the partition's end.
_SLACK_MARGIN = map_structure.MARGIN


def _tagref_datum(m):
    return 0x4 if type(m).__name__ == 'Halo2Map' else 0xC


def _parent_tag(m, base, datum):
    ident = m.u32(base + _PARENT_REF + datum)
    if ident == 0xFFFFFFFF:
        return None
    t = m.tag(ident & 0xFFFF) if hasattr(m, 'tag') else None
    return t if t and t.get('base') is not None else None


def seed_ancestor(m, base, blk_off, datum=None):
    """Nearest ancestor that actually POPULATES the block.

    One hop is not enough: Halo 3's elite_specops_commander inherits from
    elite_specops, which is itself empty, and the values only appear further up at
    elite_major. The nearest populated ancestor is also the semantically right seed --
    it is what the engine resolves for that character today, so a freshly seeded child
    starts out behaving exactly as it did."""
    datum = _tagref_datum(m) if datum is None else datum
    seen, cur = set(), _parent_tag(m, base, datum)
    while cur is not None and cur['name'] not in seen:
        seen.add(cur['name'])
        if m.i32(cur['base'] + blk_off) > 0:
            return cur
        cur = _parent_tag(m, cur['base'], datum)
    return None


def _partition_of(m, off):
    for i, (la, sz, fb) in enumerate(m.partitions):
        if fb is not None and sz and fb <= off < fb + sz:
            return i
    return None


def find_slack(m, size, prefer=None):
    """`size` bytes for ONE new element: (file offset, bytes then left at that partition's
    end, partition index), or None when the map has no room.

    The space is _h3_reserve's and is handed out THROUGH it, so the region is recorded in
    m._h3_reserved like every other grown block. Until 2026-12-26 this was a second
    allocator with rules of its own -- the end of a partition, entered at end - 0x40 -
    size, and failing that the longest zero run of 0x1000 bytes or more INSIDE one --
    that kept no record. _h3_reserve knew nothing of an element seeded here and handed its
    trailing zero bytes out again (measured on Tip of the Spear, heaviest patch: a scope
    graft overwrote the last 12 bytes of the Charge Properties seeded for elite_story,
    whose Difficulty Limits block then read count 525,876), and the interior rule took
    live data for slack on the strength of its length (review U8, item E1).

    What is CONFIRMED IN GAME of the old routes: an element at the end of a partition
    (Reach m10: elite_story given his own Vitality Properties made every Elite
    unkillable) -- which is where the space still comes from. The interior route's Halo 4
    confirmation (Shutdown, 2026-09-09: storm_pawn_sniper grown and set to 1 body, every
    Crawler then died to one shot) showed that the engine honours a block placed there,
    not that those bytes were free.

    `prefer` (the partition holding the element's tag) no longer steers anything: a block
    may lie in any partition -- the tools themselves spread a tag's blocks over several --
    and a second ordering beside _h3_reserve's would only cost room.
    """
    got = _h3_reserve(m, [size])
    if not got:
        return None
    part, left = _partition_of(m, got[0]), 0
    for t in _slack_tails(m):
        if t.ok and t.part == part:
            left = _tail_free_top(m, t, getattr(m, '_h3_reserved', None) or ()) - t.lo
    return got[0], left, part


def insert_block_element(m, base, blk_off, esize, seed):
    """Give an empty reflexive one element seeded with `seed` bytes.

    Two strategies, picked by what the PARSER can do rather than by game:

      * APPEND, where the parser implements growth (Halo2Map). It relocates the block
        to end-of-image, pads to the 0x1000 segment alignment MCC demands and grows
        file_size/meta_size/tag_data_size. Strictly better than slack, so preferred.
      * SLACK, for the partition parsers (Halo3Map and its Reach subclass), which do
        not implement growth. The tag-data partition carries a long run of trailing
        zeroes -- far more than one element -- so the element is written there and the
        reflexive pointed at it. Nothing moves, so there is nothing to fix up.

    Both are confirmed in game: Reach m10 (slack) and Halo 2 Delta Halo (append) each
    made every Elite unkillable once seeded and repointed.

    Returns (file offset, strategy) or raises ValueError when there is no room."""
    if hasattr(m, 'append_block_element'):
        return m.append_block_element(base, blk_off, esize, seed), 'append'
    if not hasattr(m, 'partitions'):
        raise ValueError('parser %s can neither grow nor address slack'
                         % type(m).__name__)
    spot = find_slack(m, esize, prefer=_partition_of(m, base))
    if spot is None:
        raise ValueError('no usable slack for %d bytes' % esize)
    off, _run, _part = spot
    m.data[off:off + esize] = seed
    struct.pack_into('<i', m.data, base + blk_off, 1)
    struct.pack_into('<I', m.data, base + blk_off + 4, m.off2data(off))
    return off, 'slack'


def _apply_init_defaults(m, spec, registry):
    """One-time seeding of an enemy that lacks a field/block by default (e.g. Elite
    grenades): copy defaults from a `source` tag onto every target variant that
    isn't set yet. Runs BEFORE the effect's normal ops. `spec` (already resolved to
    the active game):
      tag           target variant wildcard (e.g. 'actv characters\\elite\\*')
      source        tag to read defaults from (e.g. Grunt Minor / base Grunt)
      block         (H2) tagblock holding the fields; grown if empty
      grow          True -> seed an EMPTY block with one element. Works in every
                    game: Halo 2 grows the image, the partition parsers use slack.
                    With no `source`, each target is seeded from its own nearest
                    populated ancestor.
      copy          (H1) list of root field names to copy from source
      set           {field: value} forced values (enum names allowed, e.g.
                    'Grenade Stimulus': 'Visible Target')
      only_if_zero  a field that must read 0/None on the target for it to be seeded
    """
    out = []
    cls, path = hm.split_tag(spec['tag'])
    plugin = registry.get(cls)
    if plugin is None:
        return [{'effect': 'init defaults', 'ok': False, 'reason': f'no plugin for {cls}'}]
    block = spec.get('block')
    # `source` is optional for a grow: without one the seed comes from the target's
    # own nearest populated ancestor, which is both more robust than naming a tag
    # (Halo 3's spec-ops commander needs a seed two hops up) and what the engine
    # already resolves for that character.
    src_base = None
    if spec.get('source'):
        scls, spath = hm.split_tag(spec['source'])
        src = m.find_tags(scls, spath)
        if not src:
            return [{'effect': 'init defaults', 'ok': False,
                     'reason': f'init source {spath} not in map'}]
        src_base = src[0][1]
    elif not spec.get('grow'):
        return [{'effect': 'init defaults', 'ok': False,
                 'reason': 'init_defaults needs a source unless it is a grow'}]

    if spec.get('grow') and block:
        bf = next((f for f in plugin.fields
                   if f['block_chain'] and f['block_chain'][-1].lower() == block.lower()), None)
        if not bf:
            return [{'effect': 'init defaults', 'ok': False, 'reason': f'block {block} not in plugin'}]
        boff, esize = bf['block_offsets'][-1], bf['block_sizes'][-1]
        shared = None
        if src_base is not None and m.i32(src_base + boff) > 0:
            leaf = m.follow(src_base, [boff], [esize], 0)
            shared = bytes(m.data[leaf:leaf + esize])
        for tpath, base in m.find_tags(cls, path):
            if m.i32(base + boff) != 0:
                continue                      # already has its own; nothing to seed
            elem = shared
            if elem is None:
                anc = seed_ancestor(m, base, boff)
                if anc is None:
                    out.append({'effect': 'init defaults', 'tag': f'{cls} {tpath}',
                                'ok': False,
                                'reason': f'no ancestor populates {block}'})
                    continue
                leaf = m.follow(anc['base'], [boff], [esize], 0)
                elem = bytes(m.data[leaf:leaf + esize])
            try:
                _off, how = insert_block_element(m, base, boff, esize, elem)
            except ValueError as e:
                out.append({'effect': 'init defaults', 'tag': f'{cls} {tpath}',
                            'ok': False, 'reason': str(e)})
                continue
            out.append({'effect': 'init defaults', 'tag': f'{cls} {tpath}', 'ok': True,
                        'old': '(empty)', 'new': f'{block} seeded ({how})'})
        return out

    copy_fields = spec.get('copy', []) or []
    set_map = spec.get('set', {}) or {}
    only_zero = spec.get('only_if_zero')
    srcvals = {f: m.read_tag_field(src_base, f, plugin, block=block) for f in copy_fields}
    for tpath, base in m.find_tags(cls, path):
        if only_zero is not None:
            cur = m.read_tag_field(base, only_zero, plugin, block=block)
            if cur not in (0, 0.0, None):
                continue
        n = 0
        for f in copy_fields:
            if srcvals.get(f) is not None and m.write_tag_field(base, f, srcvals[f], plugin, block=block) is not None:
                n += 1
        for f, val in set_map.items():
            fld = plugin.find(f, block)
            v = fld['options'].get(str(val).strip().lower()) if (fld and fld.get('options') and isinstance(val, str)) else val
            if v is not None and m.write_tag_field(base, f, v, plugin, block=block) is not None:
                n += 1
        if n:
            out.append({'effect': 'init defaults', 'tag': f'{cls} {tpath}', 'ok': True,
                        'old': '(unset)', 'new': f'{n} default(s) set'})
    return out


# scnr Player Starting Profile weapon-slot byte layout per game. A weapon tagRef is
# ['weap' magic @0][ ... ][id]; H1 is 16 bytes (ident at +0xC), H2 is 8 bytes
# (datum at +0x4). Round fields (int16) follow the ref within the profile element.
_WEAP_MAGIC = 0x77656170
_STARTING_SLOTS = {
    'Halo 1': {'ref_size': 16, 'id_at': 0xC,
               'primary':   {'ref': 0x28, 'loaded': 0x38, 'total': 0x3A},
               'secondary': {'ref': 0x3C, 'loaded': 0x4C, 'total': 0x4E}},
    'Halo 2': {'ref_size': 8, 'id_at': 0x4,
               'primary':   {'ref': 0x28, 'loaded': 0x30, 'total': 0x32},
               'secondary': {'ref': 0x34, 'loaded': 0x3C, 'total': 0x3E}},
    # H3's profile element is 0x58 (MCC) but the weapon slots sit exactly where H1
    # puts them, with the same 16-byte tagRef. Verified against all 11 campaign maps.
    'Halo 3': {'ref_size': 16, 'id_at': 0xC,
               'primary':   {'ref': 0x28, 'loaded': 0x38, 'total': 0x3A},
               'secondary': {'ref': 0x3C, 'loaded': 0x4C, 'total': 0x4E}},
    # ODST's Player Starting Profile is byte-identical to Halo 3's: same 0x58
    # element, same Primary/Secondary Weapon tagRefs at 0x28/0x3C. Checked against
    # both plugins rather than assumed, since almost every other ODST block moved.
    'Halo 3: ODST': {'ref_size': 16, 'id_at': 0xC,
                     'primary':   {'ref': 0x28, 'loaded': 0x38, 'total': 0x3A},
                     'secondary': {'ref': 0x3C, 'loaded': 0x4C, 'total': 0x4E}},
    # Reach moves the Player Starting Profile block (scnr 0x268, element 0x68) but the
    # slots inside it sit exactly where Halo 1 and Halo 3 put them. Read off the Reach
    # plugin and confirmed on all nine campaign maps: every profile carries 'weap'
    # magic at +0x28 and an ident that resolves to the weapon the level really starts
    # you with -- AR on m10/m45/m70, magnum on m50, DMR on m52/m60.
    # 'equipment' is Reach-only: the armor ability the profile spawns you holding,
    # a 16-byte eqip tagRef the earlier games have no equivalent of.
    'Halo Reach': {'ref_size': 16, 'id_at': 0xC, 'equipment': 0x54,
                   'primary':   {'ref': 0x28, 'loaded': 0x38, 'total': 0x3A},
                   'secondary': {'ref': 0x3C, 'loaded': 0x4C, 'total': 0x4E}},
    # Halo 4's Player Starting Profile is scnr 0x310, element 0x7C, and its SECONDARY
    # slot MOVED: the primary ref is followed by loaded, total AND an `Age Remaining`
    # float, which pushes the second weapon to 0x40 where every earlier game has 0x3C.
    # Read off the Halo 4 plugin and confirmed against all 43 profiles on the eight
    # campaign maps -- every one carries 'weap' magic at +0x28 and an ident that
    # resolves to the weapon the level really starts you with (AR + magnum on most,
    # BR + AR on Reclaimer, the Forerunner SMG pair on Forerunner).
    # 'equipment' is the Starting Equipment eqip ref; no shipped map fills it in.
    'Halo 4': {'ref_size': 16, 'id_at': 0xC, 'equipment': 0x60,
               'primary':   {'ref': 0x28, 'loaded': 0x38, 'total': 0x3A},
               'secondary': {'ref': 0x40, 'loaded': 0x50, 'total': 0x52}},
}

# H3 tag idents are (index + salt) << 16 | index. Sampling every tagRef in the
# starting-profile block of all 11 campaign maps gives salt 0xE176 for 159 of 160
# refs, so it's the formula — but the map is asked first (see _h3_ident_salt) and
# this is only the fallback, since one outlier shows the salt isn't truly fixed.
_H3_IDENT_SALT = 0xE176


def _h3_ident_salt(m, scnr_base, boff, esize, count):
    """Recover this map's tag-ident salt from the tagRefs already in its starting
    profiles, so we mint idents the way the map itself does. Falls back to the
    observed constant when a map has no usable reference to learn from."""
    seen = {}
    for i in range(count):
        poff = m.follow(scnr_base, [boff], [esize], i)
        if poff is None:
            continue
        for ro in (0x28, 0x3C):
            rid = struct.unpack_from('<I', m.data, poff + ro + 0xC)[0]
            if rid == 0xFFFFFFFF:
                continue
            idx = rid & 0xFFFF
            t = m.tag(idx)
            if t and t.get('class') == 'weap':
                d = ((rid >> 16) - idx) & 0xFFFF
                seen[d] = seen.get(d, 0) + 1
    return max(seen, key=seen.get) if seen else _H3_IDENT_SALT


def _h3_profile_role(index, name):
    """('chief'|'dervish'|None, is_respawn) for a Player Starting Profile.

    Names are only trustworthy on some maps: 020_base, 030_outskirts, 070_waste and
    120_halo leave the four player profiles named 'player starting profile_N' or
    blank. The index convention does hold everywhere -- 0/1 are chief initial/respawn
    and 2/3 dervish initial/respawn, confirmed by the covenant weapons 2/3 always
    carry. So trust an explicit chief/dervish name where there is one, and fall back
    to the index only for generic/unnamed profiles. Named NPC profiles (marine_*,
    barracks_*, arbiter_*, johnson_swap, elite_insertion, shotty_man...) match
    neither rule and are deliberately left alone."""
    n = (name or '').strip().lower()
    generic = (not n) or n.startswith('player starting profile')
    if 'dervish' in n:
        role = 'dervish'
    elif 'chief' in n:
        role = 'chief'
    elif 'insertion' in n and ('elite' in n or 'arbiter' in n):
        # `elite_insertion` is the opposite number of `chief_insertion` (both ship on
        # 020_base and 040_voi). Only the chief one matched, so starting from one of
        # those insertion points armed player 1 and left player 2 with the map's
        # weapons. Deliberately narrow: the other arbiter_* profiles on 070_waste and
        # 120_halo are scripted mid-level loadout swaps, not spawn points, and the
        # ODST lesson is that a loose "anything not X" rule arms NPCs.
        role = 'dervish'
    elif generic and index in (0, 1):
        role = 'chief'
    elif generic and index in (2, 3):
        role = 'dervish'
    else:
        return None, False
    return role, ('respawn' in n) or (generic and index in (1, 3))


# Reach names its Player Starting Profiles, and unlike Halo 3 the names are worth
# trusting: every one of the 49 campaign profiles says what it is. The catch is that
# the index convention the earlier games rely on is GONE. Nightfall ships
#
#     0 sp_normal_initial   1 sp_heroic_initial   2 sp_legendary_initial
#     3 sp_normal_coop_initial  4 sp_normal_coop_respawn  5 sp_heroic_coop_initial ...
#
# so the pre-H3 default of "write profiles 0 and 1" armed Normal and Heroic and left
# Legendary vanilla, and the respawn options -- which hardcode index 1 -- emptied the
# HEROIC INITIAL profile instead of a respawn one. Both are name-driven here instead.
_REACH_PROFILE_MARKERS = ('single', 'coop', 'initial', 'starting', 'respawn',
                          'default', 'player')


def _reach_profile_role(name, has_ability):
    """(is_player, is_respawn) for a Reach Player Starting Profile.

    The player test is the ARMOR ABILITY, not the name. Every profile Reach actually
    spawns a player on carries one (sprint on most, jet_pack on Exodus's
    profile_jetpack, armor_lockup on the Pillar of Autumn respawns), and across all
    ten campaign maps exactly two profiles lack one: `profile_zealot` on Tip of the
    Spear and `v_profile` on The Package. Both are scripted loadout templates, and
    both are the ones a name-marker rule alone would also have to guess about. The
    ability test is strictly the more inclusive of the two -- it keeps the per-area
    player profiles (profile_outpost, profile_spire, profile_combat, profile_jetpack,
    profile_full_health) that carry no name marker at all. Names are still consulted,
    so a profile that says what it is is trusted even if the ability ref is missing."""
    n = (name or '').strip().lower()
    is_player = bool(has_ability) or any(k in n for k in _REACH_PROFILE_MARKERS)
    return is_player, ('respawn' in n)


def _h4_profile_role(name):
    """(is_player, is_respawn) for a Halo 4 Player Starting Profile.

    Halo 4 has no NPC profiles: all 43 across the eight campaign maps arm the player
    (AR + magnum on most, the Forerunner pair on Forerunner, BR + AR on Reclaimer), and
    the only ones that do not are five on Shutdown that are deliberately weaponless
    because the mission continues the loadout you arrive with. Those are left alone by
    the same guard every game uses, not by this test. So the only question left is
    which are RESPAWN profiles, and Halo 4 says so in the name.
    """
    return True, ('respawn' in (name or '').strip().lower())


def _reach_profiles(m, game, scnr_base, boff, esize, count):
    """{index: (is_player, is_respawn)} for every Reach or Halo 4 starting profile."""
    lay = _STARTING_SLOTS.get(game) or {}
    eq = lay.get('equipment')
    roles = {}
    for i in range(count):
        poff = m.follow(scnr_base, [boff], [esize], i)
        if poff is None:
            continue
        nm = bytes(m.data[poff:poff + 0x20]).split(b'\0')[0].decode('latin1', 'replace')
        if str(game).strip() in FIFTH_GEN_GAMES:
            roles[i] = _h4_profile_role(nm)
            continue
        has = False
        if eq is not None:
            rid = struct.unpack_from('<I', m.data, poff + eq + lay['id_at'])[0]
            has = rid not in (0, 0xFFFFFFFF) and (rid & 0xFFFF) < len(getattr(m, 'tags', []))
        roles[i] = _reach_profile_role(nm, has)
    return roles


# Profiles the ability toolkit appends to a Halo 2 scenario (sprint_toolkit's
# h2_loosetag.add_sprint_profile). They exist only so the `unarmed` token tag is
# referenced by the scenario -- they are never spawned into -- and they are always
# appended AFTER the level's own profiles.
_H2_TOOL_PROFILE_PREFIX = 'ab_'
_H2_RESPAWN_NAME = 'respawn profile'      # what Bungie calls it on 03a/03b


def _profile_name(m, poff):
    return bytes(m.data[poff:poff + 0x20]).split(b'\0')[0].decode('latin1', 'replace')


def _h2_profile_names(m, scnr_base, boff, esize, count):
    out = []
    for i in range(count):
        poff = m.follow(scnr_base, [boff], [esize], i)
        out.append('' if poff is None else _profile_name(m, poff))
    return out


#: ODST profiles a level's scripts hand an AI SQUAD, not a player. Every
#: unit_add_equipment in the nine levels' scripts (H3ODSTEK, 2026-11-27): Kizingo
#: Boulevard arms sq_dutch with profile_dutch, Uplift Reserve two pod squads; all the
#: others go to (player0..3).
_ODST_AI_PROFILE_NAMES = ('profile_dutch', 'profile_pod_03_allies_01',
                          'profile_pod_04_allies_med')


def _is_odst_ai_profile(name):
    return str(name or '').strip().lower() in _ODST_AI_PROFILE_NAMES


def _odst_player_profiles(names):
    """Indices of every ODST profile a player can be handed: all of them but the ones
    a level's scripts give an AI squad. These are the profiles the placed weapons
    empty (_empty_starting_weapons).

    The trailing profiles count as players' too. Every ODST map follows its sixteen
    spawn profiles (four insertion points of four co-op players, by their names and
    their number; never confirmed in the game) with `weapon insert` and
    `insertion_profile` ones. Read from H3ODSTEK's level scripts 2026-11-27: no script
    names `weapon insert`, and `insertion_profile` IS a player's -- sc110, sc130 and
    sc140 hand it to all four players (reset TRUE) at their later insertion points.

    (Until review N4 the same list also served a route that ARMED every profile, and a
    second one, `odst_profile_for`, that picked one profile a player by a stride of
    four. Both wrote picks into profiles and are gone with every other such route.)"""
    return [i for i, n in enumerate(names) if not _is_odst_ai_profile(n)]


def _h2_own_profiles(names):
    """Indices of the LEVEL's own starting profiles, i.e. everything before the
    toolkit's appended `ab_*` ones. Emptying `ab_sprint` takes away the `unarmed`
    token the sprint ability is built on, and on 08b_deltacontrol -- the one map with
    a single profile -- `ab_sprint` sits at index 1, exactly where a fixed "profiles 0
    and 1" lands. So the emptying asks THIS list, never a fixed pair
    (_empty_starting_weapons)."""
    return [i for i, n in enumerate(names)
            if not n.strip().lower().startswith(_H2_TOOL_PROFILE_PREFIX)]


def _h2_has_respawn_profile(names):
    """True if this map already has a second profile of its own to respawn into."""
    return len(_h2_own_profiles(names)) >= 2


def _h2_add_respawn_profile(m, registry):
    """Give a Halo 2 map a second Player Starting Profile, copied from the first.

    Every Halo 2 campaign map ships two -- index 0 for the initial spawn and index 1
    for respawning, named outright as such on 03a/03b ('respawn profile') and 07b
    ('coop respawn') -- EXCEPT 08b_deltacontrol, which ships exactly one. So a co-op
    death on The Great Journey respawns you with whatever the engine falls back to,
    and the two respawn options have no profile of the level's own to act on there.

    What the copy is for (no pick is written into any profile since review N4; the
    user, 2026-12-29: "Add a respawn profile where Halo 2 lacks one - stays."): with
    "Keep coop respawn weapons vanilla" it holds the level's own weapons for a respawn;
    without that option it is emptied with the other profiles, like every level's
    respawn profile. It must be added BEFORE the emptying (apply_run), or the copy
    would be taken from a profile that is already empty. Whether the engine really takes
    index 1 for a respawn on this level is not settled by any map data.

    The new element is a verbatim copy of profile 0, so every field this code does
    not model (health/shield scales, grenade counts, the two weapon tagRefs and their
    round counts) keeps a known-good value; only the name is rewritten. It is then
    moved into position ahead of any `ab_*` toolkit profile, because the engine picks
    the respawn profile by INDEX and the toolkit's profile would otherwise sit in the
    slot the respawn profile has to occupy.

    Returns a result row. Structural (it relocates the block to end-of-image via
    grow_block, the same mechanism the H2 camo placement and the HUD passes use), so
    it is a no-op on any map that already has its own second profile.
    """
    scnr_plug = registry.get('scnr')
    scnr_base = _scnr_base(m)
    if scnr_plug is None or scnr_base is None:
        return {'effect': 'respawn profile', 'ok': False,
                'field': 'Player Starting Profile', 'reason': 'scnr plugin/tag unavailable'}
    bf = None
    for fn in ('Starting Health Damage', 'Starting Health Modifier'):
        bf = scnr_plug.find(fn, 'Player Starting Profile')
        if bf:
            break
    if not bf:
        return {'effect': 'respawn profile', 'ok': False,
                'field': 'Player Starting Profile', 'reason': 'block not in the scnr plugin'}
    boff, esize = bf['block_offsets'][-1], bf['block_sizes'][-1]
    count = m.i32(scnr_base + boff)
    if count < 1:
        return {'effect': 'respawn profile', 'ok': True, 'skip': True,
                'field': 'Player Starting Profile',
                'reason': 'this level has no starting profiles at all'}
    names = _h2_profile_names(m, scnr_base, boff, esize, count)
    if _h2_has_respawn_profile(names):
        # 12 of the 13 Halo 2 maps ship their own respawn profile; only
        # 08b_deltacontrol does not. Reporting a skip for the normal case put a row on
        # every other map that read like something had gone wrong, so say nothing and
        # let the one map that needs the work be the only one that shows up.
        return None
    src = m.follow(scnr_base, [boff], [esize], 0)
    if src is None:
        return {'effect': 'respawn profile', 'ok': False,
                'field': 'Player Starting Profile', 'reason': 'profile 0 unreadable'}
    elem = bytearray(m.data[src:src + esize])
    elem[0:0x20] = _H2_RESPAWN_NAME.encode('latin1')[:0x1F].ljust(0x20, b'\0')
    try:
        base = m.grow_block(scnr_base, boff, esize, [bytes(elem)])
    except Exception as e:
        return {'effect': 'respawn profile', 'ok': False,
                'field': 'Player Starting Profile', 'reason': str(e)}
    # grow_block appends, so the copy lands last. Rotate it into the slot right after
    # the level's own profiles, ahead of any ab_* the toolkit appended.
    want = len(_h2_own_profiles(names))
    last = count                       # index of the element just appended
    if want < last:
        blob = bytes(m.data[base:base + (count + 1) * esize])
        elems = [blob[i * esize:(i + 1) * esize] for i in range(count + 1)]
        elems.insert(want, elems.pop(last))
        m.data[base:base + (count + 1) * esize] = b''.join(elems)
    # The level's compiled scripts name starting profiles by INDEX (a constant of value
    # type 24 holds it): moving ab_sprint from 1 to 2 would make the sprint script hand out
    # the respawn copy instead of the sprint token (08b, 2026-10-25)
    shifted = _h2_shift_profile_refs(m, scnr_base, want) if want < last else 0
    return {'effect': 'respawn profile', 'ok': True,
            'field': 'Player Starting Profile',
            'old': '%d profile(s), no respawn slot' % count,
            'new': 'added %r at index %d (copied from profile 0)%s'
                   % (_H2_RESPAWN_NAME, want,
                      '; %d script reference(s) moved up' % shifted if shifted else '')}


#: Halo 2 Script Expressions (scnr +0x238, element 0x14: salt, opcode, value type +0x4,
#: flags, next, string, value +0x10) -- memory halo-script-tree-editing. Value type 24 is a
#: starting-profile constant whose value is the profile's index (08b / 03b measured).
_H2_EXPRESSIONS, _H2_EXPR_SIZE, _H2_TYPE_STARTING_PROFILE = 0x238, 0x14, 24


def _h2_shift_profile_refs(m, scnr_base, from_index):
    """Every starting-profile constant in the compiled scripts at index >= from_index
    moves up by one (a profile was inserted there). Returns how many changed."""
    n = m.i32(scnr_base + _H2_EXPRESSIONS)
    base = _block_base(m, scnr_base + _H2_EXPRESSIONS)
    if not n or not base:
        return 0
    done = 0
    for i in range(n):
        e = base + i * _H2_EXPR_SIZE
        if struct.unpack_from('<H', m.data, e + 0x4)[0] != _H2_TYPE_STARTING_PROFILE:
            continue
        idx = struct.unpack_from('<h', m.data, e + 0x10)[0]
        if idx >= from_index:
            struct.pack_into('<h', m.data, e + 0x10, idx + 1)
            done += 1
    return done


# Halo 2 scnr Squads. Offsets are from the Halo2MCC scnr plugin, checked against
# 08b_deltacontrol's 112 squads: element 0x74, name at +0x00, the two difficulty
# counts at +0x2C/+0x2E, and the Starting Locations child reflexive at +0x48 with a
# flat 0x64 element (no blocks of its own, so an element copies verbatim).
_H2_SQUAD_NORMAL_COUNT = 0x2C
_H2_SQUAD_INSANE_COUNT = 0x2E
_H2_SQUAD_STARTLOCS = 0x48
_H2_SQUAD_STARTLOC_SIZE = 0x64


def _h2_squads_block(m, registry):
    """(scnr_base, block_offset, elem_size, count) for the Squads block, or None."""
    scnr_plug = registry.get('scnr')
    scnr_base = _scnr_base(m)
    if scnr_plug is None or scnr_base is None:
        return None
    f = scnr_plug.find('Normal Difficulty Count', 'Squads')
    if not f:
        return None
    boff, esize = f['block_offsets'][-1], f['block_sizes'][-1]
    return scnr_base, boff, esize, m.i32(scnr_base + boff)


def _h2_find_squad(m, registry, name):
    """File offset of the squad element with this name, or None."""
    blk = _h2_squads_block(m, registry)
    if blk is None:
        return None
    scnr_base, boff, esize, count = blk
    want = name.strip().lower()
    for i in range(count):
        soff = m.follow(scnr_base, [boff], [esize], i)
        if soff is None:
            continue
        if _profile_name(m, soff).strip().lower() == want:
            return soff
    return None


def _h2_duplicate_squad(m, registry, squad_name, extra, spread=0.6):
    """Make a Halo 2 AI squad spawn `extra` more actors than it ships with.

    Halo 2 spawns min(difficulty count, len(Starting Locations)) actors for
    `ai_place <squad>` -- every squad on 08b has at least as many starting locations
    as its count, and the reinforcement squads carry 6-8 locations for a count of 2-4.
    So growing a squad means BOTH raising the two difficulty counts and giving it
    somewhere for the extra actors to stand.

    The new locations are verbatim copies of location 0 (a flat 0x64 struct with no
    child blocks, so a copy needs no fix-ups), nudged apart in X/Y by `spread` metres
    so two actors are not asked to occupy the same point. Anything the squad's command
    script does -- 08b sends Johnson to boss/ledge_perch -- then moves them properly.

    Returns a result row.
    """
    label = 'squad %s' % squad_name
    if extra <= 0:
        return {'effect': label, 'ok': True, 'skip': True, 'field': 'Squads',
                'reason': 'no extra actors requested'}
    soff = _h2_find_squad(m, registry, squad_name)
    if soff is None:
        return {'effect': label, 'ok': True, 'skip': True, 'field': 'Squads',
                'reason': 'no squad by that name on this level'}
    normal = struct.unpack_from('<h', m.data, soff + _H2_SQUAD_NORMAL_COUNT)[0]
    insane = struct.unpack_from('<h', m.data, soff + _H2_SQUAD_INSANE_COUNT)[0]
    nloc = m.i32(soff + _H2_SQUAD_STARTLOCS)
    if nloc < 1:
        return {'effect': label, 'ok': False, 'field': 'Squads',
                'reason': 'squad has no starting locations to copy'}
    lbase = _block_base(m, soff + _H2_SQUAD_STARTLOCS)
    if not lbase:
        return {'effect': label, 'ok': False, 'field': 'Squads',
                'reason': 'starting locations unreadable'}
    es = _H2_SQUAD_STARTLOC_SIZE
    proto = bytes(m.data[lbase:lbase + es])
    # a Halo 2 location starts with its Name string id; the position is at +0x4
    px, py, pz = struct.unpack_from('<fff', proto, 4)
    copies = []
    for k in range(extra):
        e = bytearray(proto)
        ang = 2.0 * math.pi * (k + 1) / (extra + 1)
        struct.pack_into('<fff', e, 4,
                         px + spread * math.cos(ang), py + spread * math.sin(ang), pz)
        copies.append(bytes(e))
    try:
        m.grow_block(soff, _H2_SQUAD_STARTLOCS, es, copies)
    except Exception as e:
        return {'effect': label, 'ok': False, 'field': 'Squads', 'reason': str(e)}
    struct.pack_into('<h', m.data, soff + _H2_SQUAD_NORMAL_COUNT,
                     max(1, min(32767, normal + extra)))
    struct.pack_into('<h', m.data, soff + _H2_SQUAD_INSANE_COUNT,
                     max(1, min(32767, insane + extra)))
    return {'effect': label, 'ok': True, 'field': 'Squads',
            'old': '%d actor(s), %d start location(s)' % (normal, nloc),
            'new': '%d actor(s), %d start location(s)' % (normal + extra, nloc + extra)}


def _weap_ref_id(m, name, game=None, salt=None):
    """Full tag ident (H1/H3) / datum (H2) for a weap tag by name, or None if that
    tag isn't in this map — the safety net for a picked weapon the map lacks."""
    if str(game).strip() in (THIRD_GEN_GAMES | FOURTH_GEN_GAMES
                             | FIFTH_GEN_GAMES):
        # The tag table stores a salt PER TAG, so the ident is readable rather than
        # guessable: ident = (salt << 16) | index, parsed into every tag by
        # Halo3Map._parse_index. Checked against every weapon-palette reference on the
        # Halo 3 and Reach campaign maps -- 191 refs, zero mismatches. Reach needs it:
        # its salt varies per tag, so the old fixed-salt mint would produce a ref that
        # points nowhere. The mint stays as a fallback for a map whose table is odd.
        for t in getattr(m, 'tags', []):
            if t.get('class') == 'weap' and t.get('name') == name:
                if t.get('ident'):
                    return t['ident']
                i = t['index']
                s = _H3_IDENT_SALT if salt is None else salt
                return (((i + s) & 0xFFFF) << 16) | (i & 0xFFFF)
        return None
    if isinstance(getattr(m, 'tags', None), dict):          # H1 HaloMap
        for i in range(m.tag_count):
            b = m.tag_array_off + i * 32
            if bytes(m.data[b:b + 4][::-1]).decode('latin1') != 'weap':
                continue
            try:
                if m._cstr((m.u32(b + 0x10) - m.magic) & 0xFFFFFFFF) == name:
                    return m.u32(b + 0xC)
            except Exception:
                pass
        return None
    for t in getattr(m, 'tags', []):                        # H2 Halo2Map
        if t.get('class') == 'weap' and t.get('name') == name:
            return t.get('datum')
    return None


def _weap_base(m, name):
    if isinstance(getattr(m, 'tags', None), dict):
        return m.tags.get(('weap', name))
    for t in getattr(m, 'tags', []):
        if t.get('class') == 'weap' and t.get('name') == name:
            return t.get('base')
    return None


def _own_firing_patterns(m, game, rows):
    """Give each firing row of `rows` ([(row offset, [pattern element offsets])]: the rows
    weapon_rate.volume_plan marks 'split') its OWN copy of its Firing Patterns block, so
    that a row sharing its elements with a weapon that needs another result, or with a
    character the card does not name, can be written by itself. Halo 2 grows the row's
    block at the end of the image (Halo2Map.grow_blocks,
    one region for all); from Halo 3 on the copies come from _h3_reserve in ONE request --
    refused, nothing is written, the rows keep the shared block as it is, and the result
    says so. Returns a result-row fragment, or None when there is nothing to do.

    EACH ROW ONCE: the caller hands a row offset in once. Halo 2 sets a row's count to 0
    and grows it from empty, one job a row; a second job for the same row would read the
    count the first has just written and the row would claim twice its elements.

    One request for a card's rows is enough (measured on the 49 baselines from Halo 2 on,
    2026-12-30, for every card with such a step): the most one card asks is 33 rows, 4,544
    bytes (General Firing Patterns on Halo 4's Composer), where the largest free end of a
    data partition holds 51,664 bytes or more; Halo 3 and ODST at most 14 rows, 1,792
    bytes against 32,064."""
    if not rows:
        return None
    import weapon_rate
    g = str(game).strip()
    p_off, p_es = weapon_rate.LAYOUT[g]['patterns']
    blobs = [b''.join(bytes(m.data[o:o + p_es]) for o in elems) for _row, elems in rows]
    done = '%d firing row(s) given their own patterns' % len(rows)
    if g == 'Halo 2':
        heads = [bytes(m.data[row + p_off:row + p_off + 8]) for row, _e in rows]
        try:
            for row, _e in rows:
                struct.pack_into('<i', m.data, row + p_off, 0)      # grown from empty: a fresh block
            m.grow_blocks([(row, p_off, p_es, [blob[i:i + p_es] for i in range(0, len(blob), p_es)])
                           for (row, _e), blob in zip(rows, blobs)])
        except Exception as ex:
            for (row, _e), head in zip(rows, heads):
                m.data[row + p_off:row + p_off + 8] = head
            return {'ok': False, 'reason': 'the shared firing patterns could not be copied (%s: %s): '
                    'those rows stay as they are' % (type(ex).__name__, ex)}
        return {'ok': True, 'old': 'shared', 'new': done}
    got = _h3_reserve(m, [len(b) for b in blobs])
    if not got:
        return {'ok': False, 'reason': 'no free space in the map for %d firing row(s) to get their '
                'own patterns: those rows stay as they are' % len(rows)}
    for (row, elems), blob, at in zip(rows, blobs, got):
        m.data[at:at + len(blob)] = blob
        struct.pack_into('<iI', m.data, row + p_off, len(elems), m.off2data(at))
    return {'ok': True, 'old': 'shared', 'new': done}


#: the field names a Volume of Fire step reports under
VOLUME_RATE_FIELD = 'Rate Of Fire'
VOLUME_BURST_FIELD = 'Burst Duration (in place of the rate)'


def _volume_of_fire(m, game, target_difficulty, registry, cls, path, oper, val,
                    cmin=None, cmax=None, floor_share=None):
    """An enemy's Rate Of Fire row under a card step: VOLUME OF FIRE (the user, 2026-12-28:
    where the rate is capped the burst gets longer instead, limited by "two bursts and then
    overheating", from "the live overheat time if the heat of the weapon was changed").

    The step is worked out per firing row by weapon_rate.volume_plan, from the map as it
    stands now -- this runs after every other card op, so the run's weapon cards, its burst
    cards and its difficulty dials are in it: the rate goes up as far as a trigger does (a
    number is never written above the ceiling; in Halo 1, the one game that reads the
    difficulty table's Rate of Fire scale, a number is written through that scale), what is
    left over multiplies Burst Duration
    of the same pattern element, and a weapon with heat lets its burst grow only as far as
    two bursts in a row from cold do not overheat it. A held trigger below the ceiling is
    given the weapon's real rate and stepped; at or above it, it stays held and the burst
    takes the whole step; a charge or melee weapon's row is not touched.

    Rows that hold the same pattern elements but need different results (the map builder
    stores identical blocks once) get their own copy of the block first, and so does a row
    whose elements a character OUTSIDE the card holds as well: the card steps the enemies
    it names and nobody else (review R4a FA2 -- a Flood combat form's card used to step
    ai\\generic's Needler, Plasma Rifle, Carbine and Fuel Rod rows with it, which every
    character without rows of its own reads). Refused, the rows stay as they are and a
    failed row says so. Result rows, one or two a tag: the rate, and the burst where it took
    part of the step."""
    import weapon_rate
    g = str(game).strip()
    L = weapon_rate.LAYOUT.get(g)
    tags = m.find_tags(cls, path)
    if not tags or L is None:
        return [{'tag': f"{cls} {path}", 'field': VOLUME_RATE_FIELD, 'ok': False,
                 'reason': 'not present in this map'}]

    def _name_of(ident):
        return _tag_name_by_id(m, ident)

    def _step(ref):
        want = hm.OP_FUNCS[oper](ref, val)
        if cmin is not None:
            want = max(want, float(cmin))
        if cmax is not None:
            want = min(want, float(cmax))
        if floor_share is not None and ref > 0:
            want = max(want, float(floor_share) * ref)
        return want

    bases = {b for _t, b in tags}
    rows, (k_rate, _k_pause) = weapon_rate.volume_plan(m, g, _name_of, _step, target_difficulty,
                                                       bases=bases)
    k_rate = k_rate if k_rate and k_rate > 0 else 1.0      # 1 wherever the game does not read it
    # the card's own rows: the first set of firing rows. Halo 4's set for extreme range is no
    # card's and is never stepped: a row of the card that shares a block with one gets its
    # own copy, like one that shares with another character (weapon_rate.volume_plan). On
    # the eight Halo 4 baselines no row of that set shares with a row a card steps.
    mine = [r for r in rows if r['base'] in bases and r['set'] == 0]
    out = []
    # ---- rows that share their elements with a row that needs another result, or with a
    # row that is not the card's
    split = [r for r in mine if r['split'] and r['changes']]
    refused = set()
    if split and L['tag'] != 'actv':
        # each row ONCE: two names on one tag data list a row twice (_own_firing_patterns)
        once = {}
        for r in split:
            once.setdefault(r['row'], r)
        note = _own_firing_patterns(m, g, [(row, [e['at'] for e in r['elements']])
                                           for row, r in once.items()])
        if note:
            out.append({'tag': f"{cls} {path}", 'field': VOLUME_RATE_FIELD + ' (own patterns)',
                        **note})
        if note and note.get('ok'):
            p_off, p_es = L['patterns']
            for r in split:
                for e, at in zip(r['elements'], m.follow_all(r['row'], [p_off], [p_es], 'all')):
                    shift = at - e['at']
                    e['at'] = at
                    e['burst_at'] = (e['burst_at'][0] + shift, e['burst_at'][1] + shift)
        else:
            refused = {id(r) for r in split}
    # ---- write, each field once
    written = set()
    per_tag = {}
    for r in mine:
        st = per_tag.setdefault(r['base'], {'rate': None, 'n_rate': 0, 'burst': None, 'n_burst': 0,
                                            'limited': 0, 'left': 0, 'norate': 0, 'rows': 0,
                                            'refused': 0, 'weapon': None})
        st['rows'] += 1
        if id(r) in refused:
            st['refused'] += 1
            continue
        if not r['own'] and any(e['number'] == 0 for e in r['elements']):
            st['norate'] += 1
        for e in r['elements']:
            if e['limited']:
                st['limited'] += 1
                st['weapon'] = st['weapon'] or r['weapon']
            if not e['changes'] or e['at'] in written:
                continue
            written.add(e['at'])
            if e['new'] is not None and abs(e['new'] - e['number']) > 1e-9:
                struct.pack_into('<f', m.data, e['at'], float(e['new']))
                st['n_rate'] += 1
                if st['rate'] is None:
                    # a held trigger is shown as the NUMBER that fires what it fires -- the
                    # value the step worked on (Halo 1: the weapon's rate through the
                    # difficulty table's scale, so old and new are both written numbers)
                    st['rate'] = (e['number'] if e['number'] > 0 else r['own'] / k_rate,
                                  float(e['new']))
            if abs(e['scale'] - 1.0) > 1e-9:
                lo, hi = e['burst']
                struct.pack_into('<f', m.data, e['burst_at'][0], float(lo * e['scale']))
                struct.pack_into('<f', m.data, e['burst_at'][1], float(hi * e['scale']))
                st['n_burst'] += 1
                if st['burst'] is None:
                    st['burst'] = (hi, float(hi * e['scale']), e['limited'])
            elif e['factor'] > 1.0 + 1e-9 and not e['limited']:
                st['left'] += 1             # a burst of no length: nothing to lengthen
    # ---- one or two rows a tag, in the order the tags were found
    actv = L['tag'] == 'actv'
    for tpath, tbase in tags:
        ref = f"{cls} {tpath}"
        st = per_tag.get(tbase)
        if st is None:
            has = actv or any(m.follow_all(tbase, [off], [es], 'all') for off, es in L['rows'][:1])
            out.append({'tag': ref, 'field': VOLUME_RATE_FIELD, 'ok': True, 'skip': True,
                        'reason': 'no weapon of its firing rows is on this level' if has
                        else 'inherits from base'})
            continue
        if st.get('done'):
            out.append({'tag': ref, 'field': VOLUME_RATE_FIELD, 'ok': True, 'skip': True,
                        'reason': 'shares this data with a variant already patched'})
            continue
        st['done'] = True
        if st['rate'] is not None:
            row = {'tag': ref, 'field': VOLUME_RATE_FIELD, 'ok': True,
                   'old': st['rate'][0], 'new': st['rate'][1]}
            if st['n_rate'] > 1:
                row['elements'] = st['n_rate']
            out.append(row)
        if st['burst'] is not None:
            row = {'tag': ref, 'field': VOLUME_BURST_FIELD, 'ok': True,
                   'old': st['burst'][0], 'new': st['burst'][1]}
            if st['n_burst'] > 1:
                row['elements'] = st['n_burst']
            if st['burst'][2]:
                row['clamped'] = True
                row['reason'] = 'two bursts in a row must not overheat the weapon'
            out.append(row)
        if st['rate'] is None and st['burst'] is None:
            if st['refused'] == st['rows']:
                why = 'its firing rows could not get their own patterns (see the row above)'
            elif st['limited']:
                why = ('the trigger is at its fastest and a longer burst would overheat the %s '
                       'within two bursts' % str(st['weapon'] or 'weapon').rsplit(chr(92), 1)[-1])
            elif st['norate'] == st['rows']:
                why = 'a held trigger of a charge or melee weapon: no rate to step'
            else:
                why = 'nothing to step on its firing rows'
            out.append({'tag': ref, 'field': VOLUME_RATE_FIELD, 'ok': True, 'skip': True,
                        'reason': why})
    return out


def _scnr_base(m):
    if hasattr(m, 'scenario_tag'):                          # H2
        t = m.scenario_tag()
        return t['base'] if t else None
    tags = m.find_tags('scnr', 'levels' + chr(92) + '*')    # H1
    return tags[0][1] if tags else None


def _write_starting_weapon(m, poff, slot, refid, loaded, total, game):
    """Write a weapon into one slot of a Player Starting Profile element.

    The enhancer's patch writes no pick into a profile any more (review N4; see
    _empty_starting_weapons): this, _weap_ref_id and _h3_ident_salt are kept for the
    kit's own tools, whose test maps hand the player a weapon through the profile."""
    lay = _STARTING_SLOTS[game]
    s = lay[slot]
    ro = poff + s['ref']
    struct.pack_into('<I', m.data, ro, _WEAP_MAGIC)
    if lay['ref_size'] == 16:
        struct.pack_into('<II', m.data, ro + 4, 0, 0)       # clear the H1 name-ptr words
    struct.pack_into('<I', m.data, ro + lay['id_at'], refid & 0xFFFFFFFF)
    if loaded is not None:
        struct.pack_into('<h', m.data, poff + s['loaded'], max(-32768, min(32767, int(loaded))))
    if total is not None:
        struct.pack_into('<h', m.data, poff + s['total'], max(-32768, min(32767, int(total))))


def _null_starting_weapon(m, poff, slot, game):
    """Empty a profile's weapon slot: a null tagRef (class + id both -1) and 0 rounds.
    A null secondary is common in vanilla profiles; a null primary starts the player
    empty-handed."""
    lay = _STARTING_SLOTS[game]
    s = lay[slot]
    ro = poff + s['ref']
    struct.pack_into('<I', m.data, ro, 0xFFFFFFFF)
    if lay['ref_size'] == 16:
        struct.pack_into('<II', m.data, ro + 4, 0, 0)
    struct.pack_into('<I', m.data, ro + lay['id_at'], 0xFFFFFFFF)
    struct.pack_into('<h', m.data, poff + s['loaded'], 0)
    struct.pack_into('<h', m.data, poff + s['total'], 0)


def _profile_is_empty(m, poff, game, slot='primary'):
    """True if this profile's weapon slot (Primary unless named) is a null tagRef."""
    lay = _STARTING_SLOTS[game]
    ro = poff + lay[slot]['ref'] + lay['id_at']
    return struct.unpack_from('<I', m.data, ro)[0] == 0xFFFFFFFF


# Starting grenade counts in a Player Starting Profile element: (offset, how many int8
# counts), read off each MCC scnr plugin. Halo 4 has eight grenade slots, the rest four.
_PROFILE_GRENADES = {'Halo 1': (0x50, 4), 'Halo 2': (0x40, 4), 'Halo 3': (0x50, 4),
                     'Halo 3: ODST': (0x50, 4), 'Halo Reach': (0x50, 4),
                     'Halo 4': (0x58, 8)}


# scnr Flags "Characters Use Previous Mission Weapons": (offset, width, bit), read off
# each MCC scnr plugin. With it set, the engine hands player 1 whatever they carried at
# the end of the previous mission and applies no starting profile, so the run's
# starting weapons never arrive (Halo 3 The Storm / Halo, play session 2026-11-21:
# 030, 040, 050, 110 and 120 ship with it; 050's own script re-arms the player, the
# others do not).
_PREV_MISSION_WEAPONS = {'Halo 3': (0x2, 2, 3), 'Halo 3: ODST': (0x2, 2, 5),
                         'Halo Reach': (0x2, 2, 4), 'Halo 4': (0x10, 4, 4)}


def _clear_previous_mission_weapons(m, game):
    """Clear the carry-over flag so the level's starting profiles (or the placed
    starting weapons) are what the player starts with. [] when it is not set."""
    spec = _PREV_MISSION_WEAPONS.get(str(game).strip())
    scnr = _scnr_base(m)
    if not spec or scnr is None:
        return []
    off, width, bit = spec
    fmt = '<H' if width == 2 else '<I'
    v = struct.unpack_from(fmt, m.data, scnr + off)[0]
    if not v >> bit & 1:
        return []
    struct.pack_into(fmt, m.data, scnr + off, v & ~(1 << bit))
    return [{'effect': 'starting weapons', 'field': 'Use Previous Mission Weapons',
             'ok': True, 'old': 'on', 'new': 'off (the run hands out the start)'}]


def _empty_named_profiles(m, game, registry, names):
    """Null both weapon slots and every grenade count of the starting profiles named
    `names` (h3_scripts.keep_loadout: re-arm calls whose reset was cleared must add
    nothing). Returns the indices emptied."""
    scnr_plug = registry.get('scnr') if registry else None
    scnr_base = _scnr_base(m)
    lay = _STARTING_SLOTS.get(game)
    bf = None
    for fn in ('Starting Health Damage', 'Starting Health Modifier'):
        bf = scnr_plug.find(fn, 'Player Starting Profile') if scnr_plug else None
        if bf:
            break
    if not bf or not lay or scnr_base is None:
        return None
    boff, esize = bf['block_offsets'][-1], bf['block_sizes'][-1]
    gr = _PROFILE_GRENADES.get(game)
    done = []
    for i in range(max(0, m.i32(scnr_base + boff))):
        poff = m.follow(scnr_base, [boff], [esize], i)
        if poff is None:
            continue
        nm = bytes(m.data[poff:poff + 0x20]).split(b'\0')[0].decode('latin1', 'replace')
        if nm not in names:
            continue
        for slot in ('primary', 'secondary'):
            _null_starting_weapon(m, poff, slot, game)
        if gr:
            m.data[poff + gr[0]:poff + gr[0] + gr[1]] = bytes(gr[1])
        done.append(i)
    return done


# Equipment the "remove starting equipment" option leaves in place (tag leaf names):
# Reach's Exodus hands out the jetpack through profile_jetpack for its jetpack section.
KEEP_PROFILE_EQUIPMENT = ('jet_pack',)


def _clear_profile_loadout(m, game, registry, equipment=False, grenades=False):
    """Empty what the level's OWN starting profiles hand out: the armour ability /
    equipment ref (Reach and Halo 4 are the only games whose profile has one) and the
    starting grenade counts. Every profile, respawn ones included, so the vanilla item
    does not come back on death. Runs after the starting-weapon write, which reads the
    equipment ref to tell Reach's player profiles apart."""
    game = str(game).strip()
    out = []
    scnr_plug = registry.get('scnr')
    scnr_base = _scnr_base(m)
    bf = None
    for fn in ('Starting Health Damage', 'Starting Health Modifier'):
        bf = scnr_plug.find(fn, 'Player Starting Profile') if scnr_plug else None
        if bf:
            break
    if scnr_base is None or not bf:
        return [{'effect': 'clear loadout', 'ok': False,
                 'reason': 'Player Starting Profile layout unavailable'}]
    boff, esize = bf['block_offsets'][-1], bf['block_sizes'][-1]
    count = m.i32(scnr_base + boff)
    lay = _STARTING_SLOTS.get(game) or {}
    eq = lay.get('equipment') if equipment else None
    gr = _PROFILE_GRENADES.get(game) if grenades else None
    n_eq = n_gr = kept = 0
    for i in range(count):
        poff = m.follow(scnr_base, [boff], [esize], i)
        if poff is None:
            continue
        if eq is not None:
            ro = poff + eq
            rid = struct.unpack_from('<I', m.data, ro + lay['id_at'])[0]
            et = m.tag(rid & 0xFFFF) if rid != 0xFFFFFFFF else None
            keep = bool(et) and str(et.get('name', '')).lower().rsplit(
                chr(92), 1)[-1] in KEEP_PROFILE_EQUIPMENT
            kept += keep              # Exodus's jetpack section needs its jetpack
            if rid != 0xFFFFFFFF and not keep:
                struct.pack_into('<I', m.data, ro, 0xFFFFFFFF)
                struct.pack_into('<II', m.data, ro + 4, 0, 0)
                struct.pack_into('<I', m.data, ro + lay['id_at'], 0xFFFFFFFF)
                n_eq += 1
        if gr is not None:
            at, k = gr
            if any(m.data[poff + at:poff + at + k]):
                m.data[poff + at:poff + at + k] = bytes(k)
                n_gr += 1
    if equipment:
        if 'equipment' not in lay:
            out.append({'effect': 'clear loadout', 'field': 'starting equipment',
                        'ok': True, 'skip': True,
                        'reason': "this game's starting profiles carry no equipment"})
        else:
            out.append({'effect': 'clear loadout', 'field': 'starting equipment',
                        'ok': True, 'old': 'vanilla',
                        'new': 'emptied on %d of %d profile(s)%s' % (
                            n_eq, count, ', jetpack kept on %d' % kept if kept else '')})
    if grenades:
        out.append({'effect': 'clear loadout', 'field': 'starting grenades',
                    'ok': True, 'old': 'vanilla',
                    'new': 'zeroed on %d of %d profile(s)' % (n_gr, count)})
    return out


def _empty_starting_weapons(m, game, registry, starting):
    """Empty the weapon slots of the Player Starting Profiles: the other half of PLACING
    the run's weapons at the enhancer markers, and the two respawn options.

    `starting` = {'empty': bool, 'skip_respawn': bool, 'null_respawn': bool}
      empty         the run places its starting weapons (Options -> Set starting
                    weapons): every profile a player starts or respawns on loses both
                    weapons. Leaving them would hand the player the same weapon twice,
                    once in hand and once on the floor, and the floor copy would look
                    like it had failed to work.
      skip_respawn  "Keep coop respawn weapons vanilla": the respawn profiles are left
                    as the level ships them.
      null_respawn  "Empty the coop respawn weapons": the respawn profiles are emptied,
                    whether or not the run places anything.

    NO PICK IS WRITTEN INTO A PROFILE (review N4; the user, 2026-12-29: "Starting profile
    use should be removed entirely from the enhancer and replaced with the use of the
    enhancer markers. The only relevant profile options, are the ones that clear
    them."). Until then this function was _apply_starting_equipment and also wrote the
    picks: the off position of the six "Place starting weapons" switches, Halo 3's
    "arm every Chief profile", ODST's "every starting profile" and "profile by
    insertion point", a configured profile list, and a fallback for a level without
    markers. What is left is the emptying those routes shared with placing, unchanged.
    apply_run calls it only on a level that HAS the players' markers (or for
    null_respawn, which the user ticked on purpose): a level without them keeps its own
    loadout.

    WHICH PROFILES, per game:
      Halo 3      by role (_h3_profile_role): every Chief and every Dervish profile. A
                  role's lowest-indexed profile is the one the level spawns that
                  character on and is emptied outright; the others only where a slot
                  holds something (a scripted weaponless profile reads the same either
                  way, so that only keeps the row's count honest). Respawn profiles by
                  role too, not by a fixed index 1.
      ODST        every profile a player can be handed (_odst_player_profiles), at
                  every entry, whatever the respawn options say (the user, 2026-11-27):
                  only the profiles a level's scripts give an AI squad keep their
                  weapons. The code knows no respawn profile here -- "Keep coop respawn
                  weapons vanilla" does nothing in ODST (the user, 2026-12-29: "If that
                  is the case, it can stay out.").
      Reach, H4   by name (_reach_profiles): every player profile; the respawn ones by
                  their name. An index means nothing there -- index 1 is
                  `sp_heroic_initial` on Nightfall.
      Halo 2      the LEVEL'S OWN profiles (_h2_own_profiles), the first and the second:
                  never the ability toolkit's `ab_sprint`. A fixed [0, 1] emptied it on
                  The Great Journey whenever the respawn profile was not added, and
                  "Empty the coop respawn weapons" emptied it there too (review N4).
      Halo 1      profiles 0 and 1.
    In Halo 1 and Halo 2 the second profile is the respawn one.
    """
    out = []
    scnr_plug = registry.get('scnr')
    scnr_base = _scnr_base(m)
    if scnr_plug is None or scnr_base is None:
        return [{'effect': 'starting weapons', 'ok': False,
                 'reason': 'scnr plugin/tag unavailable'}]
    bf = None
    for fn in ('Starting Health Damage', 'Starting Health Modifier'):
        bf = scnr_plug.find(fn, 'Player Starting Profile')
        if bf:
            break
    lay = _STARTING_SLOTS.get(game)
    if not bf or not lay:
        return [{'effect': 'starting weapons', 'ok': False,
                 'reason': 'Player Starting Profile layout unavailable'}]
    boff = bf['block_offsets'][-1]
    esize = bf['block_sizes'][-1]
    count = m.i32(scnr_base + boff)
    game_s = str(game).strip()
    empty = bool(starting.get('empty'))
    null_respawn = bool(starting.get('null_respawn'))
    hold_respawn = bool(starting.get('skip_respawn')) or null_respawn

    def _null_profiles(idxs, label):
        for i in idxs:
            poff = m.follow(scnr_base, [boff], [esize], i)
            if poff is None:
                continue
            for slot in ('primary', 'secondary'):
                _null_starting_weapon(m, poff, slot, game)
            out.append({'effect': 'starting weapons', 'field': label(i),
                        'ok': True, 'old': 'weapons', 'new': 'emptied (null)'})

    # A plan of (weapon slot, [profile indices], report label, guard).
    if game_s == 'Halo 3':
        roles = {}
        for i in range(count):
            poff = m.follow(scnr_base, [boff], [esize], i)
            if poff is None:
                continue
            roles[i] = _h3_profile_role(i, _profile_name(m, poff))
        # The coop options act on the respawn profiles here, not on a fixed index 1.
        if null_respawn:
            _null_profiles([i for i, (r, resp) in sorted(roles.items()) if r and resp],
                           lambda i: f'Profile {i} (respawn)')

        def _split(role):
            got = [i for i, (r, resp) in sorted(roles.items())
                   if r == role and not (hold_respawn and resp)]
            return (got[:1], got[1:]) if got else ([], [])

        plan = []
        for first, rest, who in (_split('chief') + ('Chief',), _split('dervish') + ('Dervish',)):
            for slot, label in (('primary', who + ' Weapon'), ('secondary', who + ' Second Weapon')):
                plan.append((slot, first, label, False))
                if rest:
                    plan.append((slot, rest, label + ' (other profiles)', True))
    else:
        names = _h2_profile_names(m, scnr_base, boff, esize, count)
        if game_s == 'Halo Reach' or game_s in FIFTH_GEN_GAMES:
            roles = _reach_profiles(m, game, scnr_base, boff, esize, count)
            profiles = [i for i, (pl, resp) in sorted(roles.items())
                        if pl and not (hold_respawn and resp)] or [0]
            # "Empty respawn weapons" means index 1 everywhere else. In Reach index 1
            # is `sp_heroic_initial` on Nightfall and `default_coop` on ONI Sword Base,
            # so honouring it literally emptied a profile the player STARTS on. Ask the
            # names instead, and empty every real respawn profile.
            nulls = [i for i, (pl, resp) in sorted(roles.items()) if pl and resp]
        elif game_s == 'Halo 3: ODST':
            profiles = _odst_player_profiles(names)
            nulls = [1]
        else:
            # Halo 1 and Halo 2: the initial profile and the respawn one. Halo 2's by
            # the level's own profiles, so the toolkit's `ab_sprint` is never one of
            # them (docstring); Halo 1 ships no toolkit profile.
            own = (_h2_own_profiles(names) if game_s in SECOND_GEN_GAMES
                   else list(range(count)))
            profiles = (own[:1] + ([] if hold_respawn else own[1:2])) or [0]
            nulls = own[1:2]
        _null_profiles([i for i in nulls if 0 <= i < count] if null_respawn else [],
                       lambda i: f'Profile {i}')
        plan = [('primary', profiles, 'Primary Weapon', False),
                ('secondary', profiles, 'Secondary Weapon', False)]

    if not empty:
        return out
    for slot, profiles, label, guard_empty in plan:
        n = 0
        for i in profiles:
            poff = m.follow(scnr_base, [boff], [esize], i)
            # A guarded profile is asked per SLOT: one with a null Primary but a weapon
            # in its Secondary used to be skipped whole and kept that weapon (user,
            # 2026-11-04: 010's Battle Rifle with the empty-profile option on).
            if poff is None or (guard_empty and _profile_is_empty(m, poff, game, slot)):
                continue
            _null_starting_weapon(m, poff, slot, game)
            n += 1
        if n:
            out.append({'effect': 'starting weapons', 'field': label, 'ok': True,
                        'old': 'map default', 'new': f'emptied on {n} profile(s)'})
    return out


# ---- Skulls -----------------------------------------------------------------
# "Betrayal": every human squad turns on the player. Campaign maps leave squad
# Team at Default and let the engine resolve allegiance from the character, so
# flipping sides means writing an explicit Team on the squads that are human.
#
# H1 keeps allegiance per ENCOUNTER (squads hang off the encounter); H2 and H3
# keep it per SQUAD, reaching the character through a palette -- directly in H2,
# via the Fire-Teams sub-block in H3.
# Which side the betrayed humans join, per game. Not Covenant: a third faction reads
# as its own event and keeps the Covenant fighting them too. H1's enum has no Heretic
# (slot 6 is Unused6), so Flood is the only real third option there. H3 does define
# Heretic even though the campaign has none, so its allegiances are untested —
# see the note in halo.json's Betrayal entry.
# Flood / Heretic / Heretic / Heretic. Every one of these games declares the same Team
# enum on a squad (0 Default, 1 Player, 2 Human, 3 Covenant, 4 Flood, 5 Sentinel,
# 6 Heretic, 7 Prophet, 8 Guilty), so the value carries; what differs is where the
# squad's CHARACTER reference lives, which is what _BETRAYAL below describes.
# Reach and Halo 4 renumbered the enum from 4 on (4 Brute, 5 Mule, 6 Spare, 7 Covenant
# Player; Halo 4 adds 8 Forerunner). Reach: Spare -- no campaign squad and no script uses
# it (Reach's Brutes ship on team Covenant, and Brute is Schism's lever). Halo 4: Brute --
# m80 ALLIES Spare with covenant, human and player, so Spare would change nothing there;
# Brute appears once, on a null pilot of m40. No game has a tag-side alliance table: teams
# are hostile unless a level's script allies them, so an unused team fights everyone.
_BETRAYAL_TEAM = {'Halo 1': 4, 'Halo 2': 6, 'Halo 3': 6, 'Halo 3: ODST': 6,
                  'Halo Reach': 6, 'Halo 4': 4}
_BETRAYAL = {
    'Halo 2': {'squads': (0x160, 0x74), 'team': 0x24, 'char_idx': 0x36,
               'palette': (0x178, 0x08), 'pal_id_at': 0x4, 'fireteams': None},
    'Halo 3': {'squads': (0x384, 0x40), 'team': 0x24, 'char_idx': 0x8,
               'palette': (0x3A8, 0x10), 'pal_id_at': 0xC, 'fireteams': (0x30, 0x60)},
    # ODST's squads are bigger (0x6C) and hold their characters in THREE sub-blocks
    # rather than at a fixed offset, so it cannot use the char_idx/fireteams shape at
    # all -- `cells` names those sub-blocks instead and _odst_squad_chars walks them.
    # Layout verified against sprint_toolkit/odst_squads.py, which reads the same
    # blocks to answer "which tag is this named character".
    'Halo 3: ODST': {'squads': (0x3B8, 0x6C), 'team': 0x24, 'char_idx': None,
                     'palette': (0x3E8, 0x10), 'pal_id_at': 0xC, 'fireteams': None,
                     'single_locations': (0x3C, 0x90, 0x32),
                     'cells': ((0x54, 0x84), (0x60, 0x84)), 'cell_char': (0x14, 0x10, 0xC)},
    # Reach and Halo 4 share ODST's cell shape (enemy_count.CELL_LAYOUT reads the same
    # blocks for the Spawn Count cards). Reach was once thought unwired because scnr+0x398
    # read a count of zero -- on 30_settlement, which is a MULTIPLAYER map; the campaign
    # maps carry their squads exactly where the plugin says.
    'Halo Reach': {'squads': (0x398, 0x6C), 'team': 0x24, 'char_idx': None,
                   'palette': (0x3EC, 0x10), 'pal_id_at': 0xC, 'fireteams': None,
                   'single_locations': (0x3C, 0x7C, 0x32),
                   'cells': ((0x54, 0x6C), (0x60, 0x6C)), 'cell_char': (0x14, 0x10, 0xC)},
    'Halo 4': {'squads': (0x3F0, 0x6C), 'team': 0x24, 'char_idx': None,
               'palette': (0x444, 0x10), 'pal_id_at': 0xC, 'fireteams': None,
               'single_locations': (0x3C, 0x7C, 0x2E),
               'cells': ((0x54, 0x64), (0x60, 0x64)), 'cell_char': (0xC, 0x8, 0x4)},
}


def _odst_squad_chars(m, sq, lay):
    """Character-palette indices a single ODST squad references.

    Three places carry them and all three are walked, because a squad may use any of
    them: Single Locations (one index per placed character), and the Designer and
    Templated Cells (each with a Character Type sub-block)."""
    out = []
    loff, lel, lci = lay['single_locations']
    for el in m.follow_all(sq, [loff], [lel], 'all'):
        out.append(struct.unpack_from('<h', m.data, el + lci)[0])
    coff2, cel2, cci = lay['cell_char']
    for coff, cel in lay['cells']:
        for cell in m.follow_all(sq, [coff], [cel], 'all'):
            for ct in m.follow_all(cell, [coff2], [cel2], 'all'):
                out.append(struct.unpack_from('<h', m.data, ct + cci)[0])
    return out
# Characters whose squads count as "human" for Betrayal. Matched against the last
# path component of the character/actor tag name. Keep these specific: a loose word
# like "commander" also matches `elite commander energy sword`, which flipped a
# Covenant encounter on b30 until it was removed.
_HUMAN_WORDS = ('marine', 'crewman', 'captain', 'johnson', 'miranda', 'keyes',
                'sergeant', 'pilot', 'civilian', 'odst',
                'trooper', 'spartan', 'scientist', 'fleet_officer')     # Reach, Halo 4


# Belt-and-braces: whatever _HUMAN_WORDS matches, a tag naming a Covenant/Flood/
# Sentinel species is never human. Checked against the WHOLE path, since the species
# usually shows up in a parent folder (`characters\elite\elite commander\...`).
_NONHUMAN_WORDS = ('elite', 'grunt', 'jackal', 'brute', 'hunter', 'flood', 'sentinel',
                   'drone', 'engineer', 'prophet', 'monitor', 'bugger', 'skirmisher')


# Humans that stay loyal: a squad containing one of these never flips, even though it
# classifies as human. These are the STORY characters, and the point is that flipping
# them buys nothing — they are scripted, most of them cannot be killed at all, and the
# sequences that depend on them break instead.
#
# Read off the real char tags rather than guessed, per game:
#   Halo 1   `captain`, `captain_ingame` (Keyes)
#   Halo 2   `marine_johnson*`, `miranda`, `cortana`, `dervish` (the Arbiter)
#   Halo 3   the same, plus `marine_johnson_boss` / `_halo`
#   ODST     `marine_odst_buck*`, `_dare`/`_oni_op`, `_dutch`, `_romeo`, `_mickey`,
#            and `marine_sgt_hero`
# `dervish` matters because the Arbiter is a PLAYER character in co-op.
#
# Matched as substrings against the whole tag path, so `marine_odst_buck_goo` is caught
# by `_buck` and `captain_ingame` by `captain`.
_BETRAYAL_LOYAL = (
    'johnson', 'miranda', 'cortana', 'dervish', 'captain',
    '_buck', '_dare', 'oni_op', '_dutch', '_romeo', '_mickey', 'sgt_hero',
    # Reach: Noble Team and Halsey. Halo 4: the Infinity's story cast.
    'spartan_carter', 'spartan_emile', 'spartan_jorge', 'spartan_jun', 'spartan_kat',
    'halsey', 'lasky', 'palmer', 'del_rio',
)


def _is_loyal_tag(name):
    # never a Covenant/Flood/Sentinel species: 'captain' is Keyes, not brute_captain
    low = (name or '').lower()
    return bool(name) and not any(w in low for w in _NONHUMAN_WORDS) and \
        any(w in low for w in _BETRAYAL_LOYAL)


def _is_human_tag(name):
    if not name:
        return False
    low = name.lower()
    if any(w in low for w in _NONHUMAN_WORDS):
        return False
    return any(w in low.rsplit(chr(92), 1)[-1] for w in _HUMAN_WORDS)


def h2_level_has_human_allies(map_path):
    """True when any Halo 2 squad on this (patched) map holds a human on the player's
    side -- Marines, Johnson, Miranda, an ally card's Marines. A squad's side is its own
    Team, or its character's biped team at Default, checked against the teams the level
    allies with the player (`_player_friends`, as Schism reads it), and only the player's
    or the human team counts: Quarantine Zone's Marine squads fight the Arbiter. Read from the map file, so it sees what
    the patch put there. The Halo 2 vehicle-score bugfix keys on it: with no human ally
    on the level, only an enemy can be driving a human vehicle."""
    import contextlib
    import io
    import enemy_count as ec
    lay = _BETRAYAL['Halo 2']
    with contextlib.redirect_stdout(io.StringIO()):
        m = open_map(map_path, 'Halo 2')
    scnr_base = _scnr_base(m)
    if scnr_base is None:
        raise ValueError('scenario tag unavailable')
    poff, pel = lay['palette']
    pal = m.follow_all(scnr_base, [poff], [pel], 'all')
    ids = [struct.unpack_from('<I', m.data, el + lay['pal_id_at'])[0] for el in pal]
    names = [_tag_name_by_id(m, i) if i != 0xFFFFFFFF else None for i in ids]
    friends, char_team = _player_friends(m, 'Halo 2', names, ids)
    soff, sel = lay['squads']
    for sq in m.follow_all(scnr_base, [soff], [sel], 'all'):
        i = struct.unpack_from('<h', m.data, sq + lay['char_idx'])[0]
        if not (0 <= i < len(names) and _is_human_tag(names[i])):
            continue
        team = struct.unpack_from('<h', m.data, sq + lay['team'])[0] or char_team[i]
        # the player's or the human team only: Quarantine Zone puts one Marine squad
        # (qz_ext_b_fact_scorpion) on the Covenant team, which the level allies with
        # the Arbiter, yet no Marine fights beside him there
        if team in friends and team in (ec.TEAM_PLAYER, ec.TEAM_HUMAN):
            return True
    return False


def _squad_chars(m, sq, lay):
    """The character-palette indices one squad names, by its game's shape (_BETRAYAL):
    ODST's sub-blocks, Halo 3's fire-teams, or Halo 2's one character."""
    if lay.get('cells'):
        return _odst_squad_chars(m, sq, lay)
    if lay['fireteams']:
        foff, fel = lay['fireteams']
        return [struct.unpack_from('<h', m.data, ft + lay['char_idx'])[0]
                for ft in m.follow_all(sq, [foff], [fel], 'all')]
    return [struct.unpack_from('<h', m.data, sq + lay['char_idx'])[0]]


def _squad_palette(m, game, scnr_base):
    """(names, tag ids) of the character palette of a game from Halo 2 on."""
    lay = _BETRAYAL[game]
    poff, pel = lay['palette']
    ids = [struct.unpack_from('<I', m.data, el + lay['pal_id_at'])[0]
           for el in m.follow_all(scnr_base, [poff], [pel], 'all')]
    return [_tag_name_by_id(m, i) if i != 0xFFFFFFFF else None for i in ids], ids


def _betrayal_targets(m, game, scnr_base, names=None):
    """The squads (Halo 1: the encounters) Betrayal turns on this map, in the order the pass
    writes them: [{'off', 'name', 'team', 'idxs'}] -- the element, its name, its Team as the
    map has it and the palette entries it fields (Halo 1: none listed).

    The pass's own TEST, apart from its write, so that the offer asks the very question the
    patch answers (turn_view; review N5). A squad counts as human when every character it
    names is human and none of them a loyal one; in Halo 1 only while it is still on its
    own side -- an encounter already on a hostile team (the Insurrection skull's) keeps
    it, or it would join that team's side. `names`: the palette, where the caller has
    read it (from Halo 2 on)."""
    out = []
    if game == 'Halo 1':
        # H1: allegiance is per encounter, and an encounter's squads name actors
        # from the Actor Palette. Proven in-game on a10.
        names = []
        for el in m.follow_all(scnr_base, [0x420], [0x10], 'all'):
            ident = struct.unpack_from('<I', m.data, el + 0xC)[0]
            names.append(_tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None)
        for e in m.follow_all(scnr_base, [0x42C], [0xB0], 'all'):
            kinds = set()
            for sq in m.follow_all(e, [0x80], [0xE8], 'all'):
                ati = struct.unpack_from('<h', m.data, sq + 0x20)[0]
                if 0 <= ati < len(names) and names[ati]:
                    kinds.add(names[ati])
            if not kinds:
                continue
            team = struct.unpack_from('<h', m.data, e + 0x24)[0]
            if all(_is_human_tag(k) for k in kinds) \
                    and not any(_is_loyal_tag(k) for k in kinds) and team in (0, 1, 2):
                out.append({'off': e, 'name': _cstr_at(m, e), 'team': team, 'idxs': []})
        return out
    lay = _BETRAYAL[game]
    if names is None:
        names = _squad_palette(m, game, scnr_base)[0]
    soff, sel = lay['squads']
    for sq in m.follow_all(scnr_base, [soff], [sel], 'all'):
        idxs = [i for i in _squad_chars(m, sq, lay) if 0 <= i < len(names) and names[i]]
        kinds = {names[i] for i in idxs}
        if not kinds:
            continue
        if all(_is_human_tag(k) for k in kinds) and not any(_is_loyal_tag(k) for k in kinds):
            out.append({'off': sq, 'name': _cstr_at(m, sq), 'idxs': idxs,
                        'team': struct.unpack_from('<h', m.data, sq + lay['team'])[0]})
    return out


def _apply_betrayal(m, game, registry):
    """Flip every human squad/encounter onto a hostile third faction (see
    _BETRAYAL_TEAM): Flood in Halo 1, Heretic in Halo 2 and 3. WHICH squads is
    _betrayal_targets' answer; this writes their Team."""
    scnr_base = _scnr_base(m)
    if scnr_base is None:
        return [{'effect': 'Betrayal', 'ok': False, 'reason': 'scenario tag unavailable'}]

    team = _BETRAYAL_TEAM.get(game)
    if team is None:
        return [{'effect': 'Betrayal', 'ok': False, 'reason': f'not supported in {game}'}]
    team_name = ({4: 'Brute', 6: 'Spare'} if game in ('Halo Reach', 'Halo 4')
                 else {4: 'Flood', 6: 'Heretic'}).get(team, str(team))
    if game != 'Halo 1' and not _BETRAYAL.get(game):
        return [{'effect': 'Betrayal', 'ok': False, 'reason': f'not supported in {game}'}]
    team_at = 0x24 if game == 'Halo 1' else _BETRAYAL[game]['team']
    flipped = []
    for t in _betrayal_targets(m, game, scnr_base):
        struct.pack_into('<h', m.data, t['off'] + team_at, team)
        flipped.append(t['name'])
    label = 'encounters' if game == 'Halo 1' else 'squads'
    return [{'effect': 'Betrayal', 'field': f'Squad Team ({label})', 'ok': True,
             'old': 'as the map defines', 'new': f'{len(flipped)} human {label} -> {team_name}',
             'detail': ', '.join(flipped[:12]) + ('…' if len(flipped) > 12 else '')}]


# "Eyepatch": zero every weapon's aim assist. Autoaim is the reticule's stickiness
# and Magnetism the pull that bends your aim onto a target; both exist in all three
# games (H3 additionally has the two Falloff Range fields). Deviation Angle is
# deliberately NOT included -- that's AI projectile scatter, not player aim assist.
_AIM_ASSIST_FIELDS = ('Autoaim Angle', 'Autoaim Range', 'Autoaim Falloff Range',
                      'Autoaim Near Falloff Range',
                      'Magnetism Angle', 'Magnetism Range', 'Magnetism Falloff Range',
                      'Magnetism Near Falloff Range')
# Halo 4's live aim assist is per mode (normal / zoomed): weap 'Aim Assist Modes' block
# (0x3F0, 0x44); the top-level copy is labelled DEPRECATED and differs from it. Stick
# Angle is a real pull there (Bishop / Sentinel beams).
_AIM_ASSIST_BLOCK = ('Aim Assist Modes', _AIM_ASSIST_FIELDS + ('Autoaim Stick Angle',))
# Halo 2's weap plugin has a Melee Aim Assist pair named Magnetism Angle / Range FIRST
# (0x19C/0x1A0); the weapon's own pair is the second (0x210/0x214) -- as the weapon
# Magnetism cards' `nth: 1` already says. Eyepatch zeroed the melee lunge instead.
_AIM_ASSIST_NTH = {'Halo 2': {'Magnetism Angle': 1, 'Magnetism Range': 1}}


_RED_PLASMA_TAG = ('objects' + chr(92) + 'weapons' + chr(92) + 'rifle' + chr(92)
                   + 'plasma_rifle_red' + chr(92) + 'plasma_rifle_red')


# eqip "Flags" is a flags16 at 0x1A6; bit 4 is "Never Dropped By AI". ODST sets it on
# every *_equipment PICKUP tag (11 of 37 on h100) where Halo 3 sets it on none of 27 --
# which is why Brutes drop equipment in Halo 3 and never in ODST, and why the
# "Brute Drop Chance" card has nothing to act on there.
_EQ_FLAGS_FIELD, _EQ_NEVER_DROPPED_BIT = 0x1A6, 4


def apply_equipment_ai_drops(m, game):
    """Clear "Never Dropped By AI" on every eqip tag, so AI can drop equipment again.

    ODST only. The flag is per-TAG, not per-placement, so one pass covers every piece
    the level carries and it composes with Brute Drop Chance, which tunes the relative
    weights the flag was suppressing outright.
    """
    if str(game).strip() != 'Halo 3: ODST':
        return []
    cleared = []
    for t in m.tags:
        if t.get('class') != 'eqip' or not t.get('base'):
            continue
        off = t['base'] + _EQ_FLAGS_FIELD
        fl = struct.unpack_from('<H', m.data, off)[0]
        if not fl & (1 << _EQ_NEVER_DROPPED_BIT):
            continue
        struct.pack_into('<H', m.data, off, fl & ~(1 << _EQ_NEVER_DROPPED_BIT))
        cleared.append(str(t.get('name') or '?').rsplit(chr(92), 1)[-1])
    if not cleared:
        return [{'effect': 'AI equipment drops', 'ok': True, 'skip': True,
                 'reason': 'no equipment had the flag set'}]
    return [{'effect': 'AI equipment drops', 'ok': True, 'tag': 'eqip',
             'field': 'Never Dropped By AI', 'old': 'set on %d piece(s)' % len(cleared),
             'new': 'cleared: ' + ', '.join(sorted(cleared))}]


def apply_red_plasma_as_brute(m, registry, tuning):
    """Retune ODST's red plasma rifle to Halo 2's Brute Plasma Rifle.

    ODST ships the red tag as its ordinary plasma rifle, where Halo 2 shipped the
    same weapon as a separate, stronger Brute Plasma Rifle. The differences are
    only these few fields, so the option reproduces them rather than importing a
    tag: faster fire and tighter dual-wield error.

    Applied from the map's CURRENT values by operator, so it composes with whatever
    plasma rifle effects the run also patched, and the .bak baseline model means it
    does not compound across repatches.
    """
    plugin = registry.get('weap')
    if plugin is None:
        return [{'effect': 'Brute Plasma Rifle', 'ok': False, 'reason': 'no weap plugin'}]
    if not m.find_tags('weap', _RED_PLASMA_TAG):
        return [{'effect': 'Brute Plasma Rifle', 'ok': False,
                 'reason': 'red plasma rifle not in this map'}]
    out = []
    for spec in tuning or []:
        op = {'+': 'add', '-': 'sub', '*': 'mul', '=': 'set'}.get(spec.get('op'), 'add')
        for r in m.apply_field('weap', _RED_PLASMA_TAG, spec['field'], op,
                               float(spec['value']), plugin,
                               block=spec.get('block'), nth=spec.get('nth', 0) or 0):
            r['effect'] = 'Brute Plasma Rifle'
            out.append(r)
    return out


def _apply_eyepatch(m, game, registry):
    """Zero the aim-assist fields on every weap tag in the map."""
    plugin = registry.get('weap')
    if plugin is None:
        return [{'effect': 'Eyepatch', 'ok': False, 'reason': 'no weap plugin'}]
    tags = m.find_tags('weap', '*')
    if not tags:
        return [{'effect': 'Eyepatch', 'ok': False, 'reason': 'no weapons in this map'}]
    zeroed, touched = 0, set()
    blk, bfields = _AIM_ASSIST_BLOCK
    for field in bfields:
        fld = plugin.find(field, blk)
        if not fld:
            continue
        fmt, _ = hm.TYPE_FMT[fld['type']]
        for name, base in tags:
            for leaf in m.follow_all(base, fld['block_offsets'], fld['block_sizes'],
                                     ['all'] * len(fld['block_offsets'])):
                struct.pack_into(fmt, m.data, leaf + fld['offset'], 0)
                zeroed += 1
                touched.add(name)
    for field in _AIM_ASSIST_FIELDS:
        fld = plugin.find(field, nth=_AIM_ASSIST_NTH.get(game, {}).get(field, 0))
        if not fld or fld['block_chain']:        # not in this game's plugin
            continue
        fmt, _ = hm.TYPE_FMT[fld['type']]
        for name, base in tags:
            try:
                struct.pack_into(fmt, m.data, base + fld['offset'], 0)
            except Exception:
                continue
            zeroed += 1
            touched.add(name)
    if not zeroed:
        return [{'effect': 'Eyepatch', 'ok': False, 'reason': 'no aim-assist fields resolved'}]
    return [{'effect': 'Eyepatch', 'field': 'Aim assist (autoaim + magnetism)', 'ok': True,
             'old': 'as the map defines', 'tag': 'weap *',
             'new': f'zeroed on {len(touched)} weapon(s), {zeroed} field write(s)'}]


# "Artillery" (enemies lob their shots; spec: the shared note artillery_skull_concept.md,
# FINAL CARD SPEC, user decisions 2026-12-01). AI-ONLY fields, never one the player's
# shots share (initial / final velocity, gravity), so it stacks with the projectile cards:
#  - every projectile: the flag 'AI Must Use Ballistic Aiming' (proj Flags bit 1);
#  - Halo 3 / ODST / Reach / Halo 4: the AI velocity scale (Normal / [Heroic] /
#    Legendary) -- it scales the INITIAL velocity only, the projectile then goes to its
#    final velocity over its acceleration range, and its own gravity makes the arc;
#  - Halo 2 (no AI speed field): every character's Weapons Properties Ballistic Fraction
#    Bounds 0 / 0 ("0 = high, slow"), AFTER the Armed pass (its Balanced AI rows write
#    that field). Only gravity projectiles lob there (Brute Shot, Fuel Rod, Spike Rifle).
# Halo 1 has no such lever (Super-Ballistic Range fires gravity shots straight up): skipped.
# Values are ABSOLUTE per projectile (a stored 0 means 1.0, so never 0 x k) and never
# above the stock value of that difficulty: the card only ever slows a shot.
_LOB_PROVEN = {          # tested in game 2026-12-01 (h3/reach/h4_arc_test.jsonl)
    'Halo 3': {r'objects\weapons\rifle\spike_rifle\projectiles\spike_shard\spike_shard': 0.5,
               r'objects\weapons\support_low\brute_shot\projectiles\grenade\grenade': 0.2,
               r'objects\weapons\support_high\flak_cannon\projectiles\flak_bolt\flak_bolt': 0.15},
    'Halo Reach': {
        r'objects\weapons\rifle\concussion_rifle\projectiles\concussion_rifle_grenade': 0.25,
        r'objects\weapons\rifle\spike_rifle\projectiles\spike_rifle_shard': 0.25,
        r'objects\weapons\support_high\flak_cannon\projectiles\flak_bolt': 0.15,
        r'objects\weapons\rifle\grenade_launcher\projectiles\grenade_launcher_grenade': 0.35},
    'Halo 4': {
        r'objects\weapons\support_high\storm_fuel_rod_cannon\projectiles\flak_bolt': 0.15,
        r'objects\weapons\rifle\storm_concussion_rifle\projectiles\storm_concussion_rifle_grenade': 0.25,
        r'objects\weapons\pistol\storm_sticky_detonator\projectiles\storm_sticky_detonator_grenade_pve': 0.25},
}
_LOB_PROVEN['Halo 3: ODST'] = _LOB_PROVEN['Halo 3']     # the same projectile data (unbooted)
#: the rule for every projectile not tested: with air gravity it can arc -> the proven
#: median; without, it only gets slower -> the mildest proven value (and Bungie's most
#: common stock Normal scale). Not touched: a launch speed of 0 (thrown grenades, effect
#: projectiles -- nothing to scale) or >= 1000 wu/s (beams, near-hitscan rounds and the
#: scripted capital-ship guns: slower is invisible there).
_LOB_GRAVITY, _LOB_FLAT, _LOB_MAX_SPEED = 0.25, 0.5, 1000.0
_LOB_FLAG = 'ai must use ballistic aiming'
_LOB_SCALES = ('AI Normal Velocity Scale', 'AI Heroic Velocity Scale', 'AI Legendary Velocity Scale')


def _lob_flag_field(plugin):
    for nth in range(8):
        fld = plugin.find('Flags', nth=nth)
        if not fld:
            return None
        if not fld['block_chain'] and _LOB_FLAG in (fld.get('bits') or {}):
            return fld
    return None


def _apply_lob(m, game, registry):
    ref = {'effect': 'Artillery'}
    g = str(game).strip()
    plugin = registry.get('proj')
    flag = _lob_flag_field(plugin) if plugin else None
    if flag is None:
        return [{**ref, 'ok': False, 'reason': 'no projectile Flags field with the ballistic bit'}]
    ffmt, _ = hm.TYPE_FMT[flag['type']]
    bit = 1 << flag['bits'][_LOB_FLAG]
    iv_f = plugin.find('Initial Velocity')
    grav_f = plugin.find('Air Gravity Scale')
    scales = [f for f in (plugin.find(n) for n in _LOB_SCALES) if f and not f['block_chain']]
    proven = _LOB_PROVEN.get(g, {})
    flagged = slowed = proven_hit = 0
    for name, base in m.find_tags('proj', '*'):
        iv = struct.unpack_from('<f', m.data, base + iv_f['offset'])[0] if iv_f else 0.0
        if not (0.0 < iv < _LOB_MAX_SPEED):
            continue
        cur = struct.unpack_from(ffmt, m.data, base + flag['offset'])[0]
        if not cur & bit:
            struct.pack_into(ffmt, m.data, base + flag['offset'], cur | bit)
            flagged += 1
        if not scales:                                   # Halo 2: no AI speed field
            continue
        key = name.lower()
        want = next((v for p, v in proven.items() if p.lower() == key), None)
        if want is not None:
            proven_hit += 1
        else:
            grav = struct.unpack_from('<f', m.data, base + grav_f['offset'])[0] if grav_f else 0.0
            want = _LOB_GRAVITY if grav > 0 else _LOB_FLAT
        hit = False
        for f in scales:
            stock = struct.unpack_from('<f', m.data, base + f['offset'])[0]
            stock = stock if stock > 0 else 1.0          # a stored 0 means 1.0
            if want < stock:
                struct.pack_into('<f', m.data, base + f['offset'], want)
                hit = True
        slowed += hit
    out = [{**ref, 'ok': True, 'tag': 'proj *', 'field': 'AI Must Use Ballistic Aiming',
            'old': 'as the map defines', 'new': 'on for %d more projectile(s)' % flagged}]
    if scales:
        out.append({**ref, 'ok': True, 'tag': 'proj *', 'field': 'AI velocity scale',
                    'old': 'as the map defines',
                    'new': '%d projectile(s) slowed (%d tested values, others %g with gravity '
                           '/ %g without)' % (slowed, proven_hit, _LOB_GRAVITY, _LOB_FLAT)})
    if g == 'Halo 2':
        cp = registry.get('char')
        fld = cp.find('Ballistic Fraction Bounds', 'Weapons Properties') if cp else None
        if fld is None:
            out.append({**ref, 'ok': False, 'reason': 'no char Ballistic Fraction Bounds'})
        else:
            n = 0
            for _name, base in m.find_tags('char', '*'):
                for leaf in m.follow_all(base, fld['block_offsets'], fld['block_sizes'],
                                         ['all'] * len(fld['block_offsets'])):
                    struct.pack_into('<ff', m.data, leaf + fld['offset'], 0.0, 0.0)
                    n += 1
            out.append({**ref, 'ok': True, 'tag': 'char *', 'field': 'Ballistic Fraction Bounds',
                        'old': 'as the map defines', 'new': '0 / 0 (high, slow) on %d weapon entries' % n})
    return out


# "Tilt": every damage weakness and resistance becomes more extreme. A modifier of 1 is
# neutral, above 1 a weakness, below 1 a resistance and 0 an immunity, so the skull
# pushes each one away from 1 by a factor: a weakness multiplies, a resistance divides,
# a neutral 1.0 is HALVED as well (user's rule, 2026-10-05) and only 0 stays put. NOT
# 1 + (v-1)*k, which turns an immunity negative. From Halo 2 on a matchup with NO row in
# the table is also 1.0, but the engine supplies it, so it stays neutral.
#
# Halo 1 keeps the table on every damage effect -- 33 floats, one per material, at jpt!
# 0x200-0x280 (Dirt .. Hunter Shield). From Halo 2 on it is ONE global table in matg
# (Damage Table -> Damage Groups -> Armor Modifiers -> Damage Multiplier) that each
# jpt! selects a row of by name, so a single tag covers every weapon, ported and AI ones
# included. Halo 3 onwards ship TWO table elements: [0] the normal table (every mode),
# [1] the game's own Tilt skull table -- only [0] is written (see _apply_tilt), and the
# per-game explanation is sprint_toolkit/reports/tilt_explained.md.
# Plasma vs shields, Hunter armour and the anti-Flood rows are already in these tables.
_TILT_FACTOR = 2.0
_TILT_H1_JPT = (0x200, 33)


def _tilt_value(v):
    if v > 1.0:
        return v * _TILT_FACTOR
    if 0.0 < v <= 1.0:
        # a neutral 1.0 is cut too (user, 2026-10-05): with Tilt nothing is neutral --
        # a matchup is a weakness or it is resisted
        return v / _TILT_FACTOR
    return v


def _apply_tilt(m, game, registry):
    ref = {'effect': 'Tilt'}
    changed, values = 0, 0
    if game == 'Halo 1':
        start, n = _TILT_H1_JPT
        tags = m.find_tags('jpt!', '*')
        if not tags:
            return [{**ref, 'ok': False, 'reason': 'no damage effects in this map'}]
        for _name, base in tags:
            for i in range(n):
                off = base + start + 4 * i
                v = struct.unpack_from('<f', m.data, off)[0]
                values += 1
                nv = _tilt_value(v)
                if nv != v:
                    struct.pack_into('<f', m.data, off, nv)
                    changed += 1
        where, tag = '%d damage effect(s)' % len(tags), 'jpt! *'
    else:
        plugin = registry.get('matg')
        fld = plugin.find('Damage Multiplier', block='Armor Modifiers') if plugin else None
        hits = m.find_tags('matg', 'globals' + chr(92) + 'globals')
        if fld is None or not hits:
            return [{**ref, 'ok': False, 'reason': 'matg Damage Table not resolvable'}]
        # Damage Table element [0] only: from Halo 3 on, element [1] is the game's OWN
        # Tilt skull table ("tilt skull active" in the H4EK export, armor_vs_damage_tilted
        # .csv in every kit), which the engine uses only while MCC's native Tilt is on.
        idx = [0] + ['all'] * (len(fld['block_offsets']) - 1)
        leaves = m.follow_all(hits[0][1], fld['block_offsets'], fld['block_sizes'], idx)
        for el in leaves:
            off = el + fld['offset']
            v = struct.unpack_from('<f', m.data, off)[0]
            values += 1
            nv = _tilt_value(v)
            if nv != v:
                struct.pack_into('<f', m.data, off, nv)
                changed += 1
        where, tag = 'the damage table', 'matg globals' + chr(92) + 'globals'
    if not values:
        return [{**ref, 'ok': False, 'reason': 'damage table is empty'}]
    return [{**ref, 'tag': tag, 'field': 'Damage modifiers (weakness/resistance)', 'ok': True,
             'old': 'as the map defines',
             'new': 'weaknesses x%g, the rest /%g: %d of %d modifier(s) in %s' % (
                 _TILT_FACTOR, _TILT_FACTOR, changed, values, where)}]


# "Fog": no motion tracker. Each generation hides it a different way:
#   Halo 1  hudg Motion Sensor Range -> 0.01 (no blips; not 0, the blip maths divides
#           by it) and the dial's Background/Foreground bitmaps nulled in every unhi
#           that has them (only the cyborg HUDs do; vehicle HUDs ship them null).
#   Halo 2  hudg range the same, and every nhdt bitmap widget that draws on "Motion
#           Sensor Enabled" ([Yes] bit 11) gets "Default" in its [No] flags: a widget
#           does not draw when any No flag is true, and Default always is.
#   Halo 3 / ODST  every chdt widget of Scripting Class 6 (Motion Sensor) gets Unit
#           Misc State = 2, "Motion Sensor Disabled", on every State Data element, so
#           it only draws while the engine has disabled the tracker. No vehicle chud
#           carries its own tracker, so the player's covers vehicles too.
#   Reach / Halo 4  the matg Default Player Traits sensor trait: Motion Tracker
#           Disabled / Off.
# The H3-family state arrays can be shared between widgets (see _unshare_chain), so a
# sensor widget whose array another widget also uses gets a private copy first.
_FOG_RANGE = 0.01
_FOG_H1_UNHI_BITMAPS = (0x290, 0x2F8)            # Background, Foreground tagRefs
_FOG_H2_BLANK = ('shaders' + chr(92) + 'default_bitmaps' + chr(92) + 'bitmaps' + chr(92) +
                 'color_black_alpha_black')
_FOG_H2_NHDT = {'widgets': (0x8, 0x64), 'yes': 0x8, 'no': 0x10, 'sensor_bit': 11}
_FOG_H3_MISC_AT = {'Halo 3': 0x1A}
# Halo 3 draws the BLIPS itself, from chgd `ui\chud\globals`, not from any chdt widget
# (the class-6 widget is only the dial art -- in game the Infection Forms still showed).
# HUD Globals (0x0, 0x1C8) -> Curvature Infos (+0x74, 0x64): Sensor Origin +0x18 (two
# floats), Blip Radius +0x24. Origin goes to (2000, 2000), off screen: exactly how
# Bungie removed the tracker from ODST, whose chgd ships that value. ODST itself has no
# motion tracker (its class-6 widgets are the helmet frame), so Fog is not offered there.
_FOG_H3_CHGD = {'globals': (0x0, 0x1C8), 'curv': (0x74, 0x64), 'origin': 0x18,
                'blip_radius': 0x24}
# Halo 4 ignores the sensor TRAIT for its radar (written, measured, still shown): the
# radar is the cusc `ui\hud\player_huds\shared\radar\radar`, whose expression "1-a"
# drives the blips' opacity. Expressions (+0x7C, 0x110) -> Steps (+0x104, 0xC), Real
# Value at step +4: step 0's 1.0 becomes 0.0, so every blip is transparent (the dial stays).
_FOG_H4_RADAR = 'ui' + chr(92) + 'hud' + chr(92) + 'player_huds' + chr(92) + 'shared' + \
    chr(92) + 'radar' + chr(92) + 'radar'
_FOG_H4_EXPR = {'exprs': (0x7C, 0x110), 'steps': (0x104, 0xC), 'value': 0x4}
_FOG_H3_SENSOR_CLASS, _FOG_H3_DISABLED = 6, 0x2
# (Default Player Traits block, element), (Sensor Traits block, element), enum byte,
# the value that means off.
_FOG_TRAITS = {
    'Halo Reach': ((0x420, 0x3C), (0x30, 0x4), 0x0, 1),
    'Halo 4': ((0x5B0, 0x3C), (0x30, 0x14), 0xC, 1),
}


def _short_name(name):
    return str(name).rsplit(chr(92), 1)[-1]


def _fog_hudg_range(m, registry):
    plugin = registry.get('hudg')
    fld = plugin.find('Motion Sensor Range') if plugin else None
    if fld is None or fld['block_chain']:
        return []
    out = []
    for name, base in m.find_tags('hudg', '*'):
        off = base + fld['offset']
        old = struct.unpack_from('<f', m.data, off)[0]
        struct.pack_into('<f', m.data, off, _FOG_RANGE)
        out.append({'effect': 'Fog', 'tag': 'hudg ' + str(name), 'field': 'Motion Sensor Range',
                    'ok': True, 'old': round(old, 4), 'new': _FOG_RANGE})
    return out


def _apply_fog(m, game, registry):
    ref = {'effect': 'Fog'}
    out = []
    if game == 'Halo 3: ODST':
        return [{**ref, 'ok': True, 'skip': True,
                 'reason': 'ODST has no motion tracker (its chgd draws the blips off screen)'}]
    if game in ('Halo 1', 'Halo 2'):
        out += _fog_hudg_range(m, registry)
    if game == 'Halo 3':
        L = _FOG_H3_CHGD
        moved = 0
        for t in m.tags:
            if not isinstance(t, dict) or t.get('class') != 'chgd' or not t.get('base'):
                continue
            for hg in _h3_chud_elems(m, t['base'], L['globals']):
                for cv in _h3_chud_elems(m, hg, L['curv']):
                    struct.pack_into('<ff', m.data, cv + L['origin'], 2000.0, 2000.0)
                    struct.pack_into('<f', m.data, cv + L['blip_radius'], 0.0)
                    moved += 1
        out.append({**ref, 'tag': 'chgd *', 'field': 'Sensor Origin / Blip Radius',
                    'ok': bool(moved), 'old': 'on the dial',
                    'new': 'blips off screen on %d HUD layout(s)' % moved if moved else None,
                    'reason': None if moved else 'no chgd curvature info found'})
    if game == 'Halo 4':
        L = _FOG_H4_EXPR
        hit = None
        for name, base in m.find_tags('cusc', _FOG_H4_RADAR):
            for ex in _h3_chud_elems(m, base, L['exprs']):
                if b'1-a' not in bytes(m.data[ex:ex + L['exprs'][1]]):
                    continue
                steps = _h3_chud_elems(m, ex, L['steps'])
                if steps:
                    v = struct.unpack_from('<f', m.data, steps[0] + L['value'])[0]
                    if abs(v - 1.0) < 1e-6:
                        struct.pack_into('<f', m.data, steps[0] + L['value'], 0.0)
                        hit = name
                break
        out.append({**ref, 'tag': 'cusc radar', 'field': 'blip opacity expression "1-a"',
                    'ok': bool(hit), 'old': '1 - age', 'new': '0 - age (blips invisible)' if hit else None,
                    'reason': None if hit else 'radar expression not found in this map'})
    if game == 'Halo 1':
        hidden = []
        for name, base in m.find_tags('unhi', '*'):
            hit = False
            for r in _FOG_H1_UNHI_BITMAPS:
                if struct.unpack_from('<I', m.data, base + r + 0xC)[0] != 0xFFFFFFFF:
                    struct.pack_into('<I', m.data, base + r + 0xC, 0xFFFFFFFF)
                    hit = True
            if hit:
                hidden.append(_short_name(name))
        out.append({**ref, 'tag': 'unhi *', 'field': 'Motion sensor dial bitmaps', 'ok': True,
                    'old': 'as the map defines',
                    'new': 'nulled on ' + (', '.join(hidden) if hidden else 'no HUD')})
    elif game == 'Halo 2':
        # The sweep and the blips are drawn by the ENGINE from matg Interface Tags
        # (0x110, element 0x98): Sweep Bitmap +0x38 and Blip Bitmap +0x60 (8-byte
        # tagRefs, datum +4). They point at a fully transparent bitmap present on every
        # map -- the range edit alone left the sweep running (user's H2 test).
        blank = m.find_tags('bitm', _FOG_H2_BLANK)
        swapped = 0
        if blank:
            datum = next((t['datum'] for t in m.tags if t.get('name') == blank[0][0]
                          and t.get('class') == 'bitm'), None)
            for _n, mb in m.find_tags('matg', 'globals' + chr(92) + 'globals'):
                for el in m.follow_all(mb, [0x110], [0x98], [0]):
                    for r in (0x38, 0x60):
                        if datum is not None:
                            struct.pack_into('<I', m.data, el + r + 4, datum)
                            swapped += 1
        out.append({**ref, 'tag': 'matg globals', 'field': 'Interface Tags sweep / blip bitmaps',
                    'ok': bool(swapped), 'old': 'hud_sweeper / hud_sensor_blip',
                    'new': 'transparent (%d refs)' % swapped if swapped else None,
                    'reason': None if swapped else 'transparent bitmap not in this map'})
        lay = _FOG_H2_NHDT
        hidden = []
        for name, base in m.find_tags('nhdt', '*'):
            for w in m.follow_all(base, [lay['widgets'][0]], [lay['widgets'][1]], 'all'):
                yes = struct.unpack_from('<H', m.data, w + lay['yes'])[0]
                if not yes & (1 << lay['sensor_bit']):
                    continue
                no = struct.unpack_from('<H', m.data, w + lay['no'])[0]
                struct.pack_into('<H', m.data, w + lay['no'], no | 1)
                hidden.append(_short_name(name))
        if not hidden:
            return out + [{**ref, 'ok': False, 'reason': 'no motion sensor widget found'}]
        out.append({**ref, 'tag': 'nhdt *', 'field': 'Motion sensor widget [No] Default',
                    'ok': True, 'old': 'drawn',
                    'new': 'hidden on ' + ', '.join(sorted(set(hidden)))})
    elif game in _FOG_H3_MISC_AT:
        misc = _FOG_H3_MISC_AT[game]
        lay = _H3_CHUD_STATE_LAYOUT[game]
        B = _chud_blocks(game)
        sensors, users = [], {}
        for t in m.tags:
            if not isinstance(t, dict) or t.get('class') != 'chdt' or not t.get('base'):
                continue
            for w in _h3_chud_elems(m, t['base'], B['widgets']):
                p = m.u32(w + lay['states'][0] + 4)
                if p:
                    users[p] = users.get(p, 0) + 1
                if struct.unpack_from('<H', m.data, w + 4)[0] == _FOG_H3_SENSOR_CLASS:
                    sensors.append((t['name'], w))
        hidden, failed = [], []
        for name, w in sensors:
            p = m.u32(w + lay['states'][0] + 4)
            if p and users.get(p, 0) > 1:
                if _unshare_chain(m, game, w) is None:
                    failed.append(_short_name(name))
                    continue
                users[p] -= 1
            for sd in _h3_chud_elems(m, w, lay['states']):
                struct.pack_into('<H', m.data, sd + misc, _FOG_H3_DISABLED)
            hidden.append(_short_name(name))
        if not hidden:
            # `out +`, as the Halo 2 branch does: Halo 3's Sensor Origin write above is
            # already in the map, and its row was dropped with the failure (review U5
            # part 3, the skulls reader's note)
            return out + [{**ref, 'ok': False, 'reason': 'no motion sensor widget in this map'}]
        out.append({**ref, 'tag': 'chdt *', 'field': 'Motion sensor Unit Misc State',
                    'ok': True, 'old': 'as the map defines',
                    'new': 'only while disabled: ' + ', '.join(sorted(set(hidden)))
                           + ('; NO SLACK to unshare: ' + ', '.join(failed) if failed else '')})
    elif game in _FOG_TRAITS:
        (pt, pes), (st, ses), at, off_v = _FOG_TRAITS[game]
        for name, base in m.find_tags('matg', 'globals' + chr(92) + 'globals'):
            for i, e in enumerate(_h3_chud_elems(m, base, (pt, pes))):
                for sd in _h3_chud_elems(m, e, (st, ses)):
                    old = m.data[sd + at]
                    m.data[sd + at] = off_v
                    out.append({**ref, 'tag': 'matg ' + str(name),
                                'field': 'Default Player Traits[%d] Motion Tracker' % i,
                                'ok': True, 'old': old, 'new': off_v})
        if not out:
            return [{**ref, 'ok': False, 'reason': "no sensor traits in this map's globals"}]
    else:
        return [{**ref, 'ok': False, 'reason': f'not supported in {game}'}]
    return out


# "Schism": Betrayal for everyone ELSE on your side. Every non-human squad a level allies
# with the player -- the Arbiter levels' Covenant in Halo 2, Halo 3's Elites, allied
# Sentinels and the Flood of 100, Halo 4's Sentinels -- turns on you. (Not ODST's
# Engineers, as this note and the card's text had it: no squad of ODST's campaign is a
# non-human ally, measured on the nine baselines for review N5.)
#
# No game has a tag-side alliance table: teams are hostile unless the level's script
# allies them (`ai_allegiance`), so "allied" is read from the compiled scripts with
# enemy_count's helpers, and the squad's Team is rewritten to a team no script allies
# with the player. A squad counts when every character in it is non-human, none is a
# story character (Arbiter, Monitor, the freed Engineer...) and its team -- its own, or
# its characters' biped team when the squad leaves Team at Default -- is one the player
# is allied with on this map.
#
# Target team: Halo 1 Covenant (the Unused slots' hostility is untested); Halo 2/3/ODST
# Heretic; Halo 4 Mule (no Halo 4 map uses it; Brute is Betrayal's, Spare is allied on
# m80). Halo 4's Sentinels also get the hostile-sentinels recipe, without which a hostile
# Sentinel never leaves its spawn (it is built as a flyer). Reach fields no non-human ally.
_SCHISM_TEAM = {'Halo 1': 3, 'Halo 2': 6, 'Halo 3': 6, 'Halo 3: ODST': 6, 'Halo 4': 5}


def _player_friends(m, game, names, ids, refs=None):
    """(teams the player is allied with on this map, each palette character's biped team).
    No game has a tag-side alliance table, so the allies come from the level's compiled
    `ai_allegiance` calls (minus `ai_allegiance_remove`), read by enemy_count. `refs`:
    enemy_count.h3_script_refs' answer for this map where the caller has it already (from
    Halo 3 on) -- walking the scripts is the slow part."""
    import enemy_count as ec
    if game == 'Halo 2':
        byidx = {x['index']: x for x in m.tags}
        return ec.h2_friend_teams(m), [ec._char_team(m, byidx, byidx.get(i & 0xFFFF))
                                       if i != 0xFFFFFFFF else None for i in ids]
    if refs is None:
        refs = ec.h3_script_refs(m, None if game == 'Halo 4' else ec._tree(m, game), game)
    tn = (ec.CELL_LAYOUT[game]['teams'] if game in ec.CELL_LAYOUT
          and ec.CELL_LAYOUT[game]['teams'] else ec.TEAM_NAMES)
    by_name = {tn[k]: k for k in range(len(tn))}
    removed = ({b for a, b in refs['removed'] if a == 'player'}
               | {a for a, b in refs['removed'] if b == 'player'})
    friends = {ec.TEAM_PLAYER} | {by_name[n] for n in (
        ({b for a, b in refs['allied'] if a == 'player'}
         | {a for a, b in refs['allied'] if b == 'player'}) - removed) if n in by_name}
    team_at = ec.CELL_LAYOUT[game]['team'] if game in ec.CELL_LAYOUT else ec.H3_BIPD_TEAM
    return friends, [ec._h3_char_team(m, n, team_at=team_at) for n in names]


def _schism_loyal(name):
    import enemy_count as ec
    return _is_loyal_tag(name) or ec._is_boss(name)


def _schism_targets(m, game, scnr_base, palette=None, sides=None):
    """The squads (Halo 1: the encounters) Schism turns on this map, as _betrayal_targets:
    every character in it non-human, none a story character, and its team -- its own, or
    its characters' biped team where the squad leaves Team at Default -- one the level
    allies with the player. The pass's own test, apart from its write (turn_view; review
    N5). `palette` = (names, ids) and `sides` = _player_friends' answer, where the caller
    has them (from Halo 2 on)."""
    import enemy_count as ec
    out = []
    if game == 'Halo 1':
        refs = ec.h1_script_refs(m)
        allied = ({b for a, b in refs['allegiance'] if a == 'player'}
                  | {a for a, b in refs['allegiance'] if b == 'player'})
        # Halo 1's allegiance calls are not trustworthy: c10 allies the player with the
        # Flood at startup and the removal is commented out, yet the Flood attacks. Only
        # the Sentinels (c10, c20) are real allies -- enemy_count's rule too.
        allied &= {'sentinel'}
        species = []
        for el in m.follow_all(scnr_base, [0x420], [0x10], 'all'):
            ident = struct.unpack_from('<I', m.data, el + 0xC)[0]
            name = _tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None
            found = m.find_tags('actv', name) if name else []
            u = m.u32(found[0][1] + ec.H1_ACTV_UNIT + 0xC) if found else 0xFFFFFFFF
            unit = (_tag_name_by_id(m, u) if u != 0xFFFFFFFF else None) or name
            species.append((name, unit))
        for e in m.follow_all(scnr_base, [0x42C], [0xB0], 'all'):
            kinds = set()
            for sq in m.follow_all(e, [0x80], [0xE8], 'all'):
                ati = struct.unpack_from('<h', m.data, sq + 0x20)[0]
                if 0 <= ati < len(species) and species[ati][0]:
                    kinds.add(species[ati])
            if not kinds or any(_is_human_tag(n) or ec._is_human(u) or _schism_loyal(n)
                                or _schism_loyal(u) for n, u in kinds):
                continue
            et = struct.unpack_from('<h', m.data, e + 0x24)[0]
            if et:
                on = {ec.TEAM_NAMES[et]} if et < len(ec.TEAM_NAMES) else set()
            else:
                on = {'sentinel' if ec.species(u).startswith('sentinel') else
                      'flood' if ec.species(u).startswith('flood') else 'covenant'
                      for _n, u in kinds}
            # TEAM_HUMAN: a Halo 1 faction skull keeps the allies it converts on the human
            # team -- non-human allies all the same (this loop skips any human encounter)
            if et in (ec.TEAM_PLAYER, ec.TEAM_HUMAN) or (on & allied):
                out.append({'off': e, 'name': _cstr_at(m, e), 'team': et, 'idxs': []})
        return out
    lay = _BETRAYAL[game]
    names, pal_ids = palette or _squad_palette(m, game, scnr_base)
    friends, char_team = sides or _player_friends(m, game, names, pal_ids)
    soff, sel = lay['squads']
    for sq in m.follow_all(scnr_base, [soff], [sel], 'all'):
        idxs = [i for i in _squad_chars(m, sq, lay) if 0 <= i < len(names) and names[i]]
        kinds = {names[i] for i in idxs}
        if not kinds or any(_is_human_tag(k) or ec._is_human(k) or _schism_loyal(k)
                            or ec.species(k) in ec.ALLY_SPECIES for k in kinds):
            continue
        steam = struct.unpack_from('<h', m.data, sq + lay['team'])[0]
        on = {steam} if steam else {char_team[i] for i in idxs}
        if on & friends:
            out.append({'off': sq, 'name': _cstr_at(m, sq), 'team': steam, 'idxs': idxs})
    return out


def _apply_schism(m, game, registry):
    ref = {'effect': 'Schism'}
    team = _SCHISM_TEAM.get(game)
    if team is None:
        return [{**ref, 'ok': True, 'skip': True,
                 'reason': f'{game} fields no non-human allies'}]
    scnr_base = _scnr_base(m)
    if scnr_base is None:
        return [{**ref, 'ok': False, 'reason': 'scenario tag unavailable'}]
    if game != 'Halo 1' and not _BETRAYAL.get(game):
        return [{**ref, 'ok': False, 'reason': f'not supported in {game}'}]
    out, flipped = [], []
    team_at = 0x24 if game == 'Halo 1' else _BETRAYAL[game]['team']
    for t in _schism_targets(m, game, scnr_base):
        struct.pack_into('<h', m.data, t['off'] + team_at, team)
        flipped.append(t['name'])
    label = 'encounters' if game == 'Halo 1' else 'squads'
    if game == 'Halo 4':
        out += _h4_hostile_sentinels(m, game)
    out.insert(0, {**ref, 'field': f'Squad Team ({label})', 'ok': True,
                   'old': 'as the map defines',
                   'new': f'{len(flipped)} allied {label} -> team {team}',
                   'detail': ', '.join(flipped[:12]) + ('…' if len(flipped) > 12 else '')})
    return out


# WHERE THE TWO SIDE SKULLS ARE DEALT (review N5; the user, 2026-12-29: "Betrayal and Schism
# need to be checked and only dealt, where they do something."). Both were dealt on every
# level of a game that offers them: Betrayal on The Library, which fields no human, Schism
# in all of ODST, where no squad of the campaign is a non-human ally. turn_view is the dry
# run the offer asks, as it asks ladder_view for a Thunderstorm / Downpour: the pass's own
# targets (_betrayal_targets, _schism_targets), counted where the skull changes anything
# for the player. A squad counts as TURNED when
#   * the level places it -- at its start or by a script, by the squad readers' own test
#     (enemy_count.squad_placement). Mombasa Streets' two friendly Elite squads are
#     Firefight's (`sq_sur_*`): the pass writes them, the campaign never places them;
#   * it stands on the player's side before the write. Schism's own test asks that. A
#     human squad does when its team -- its own, or its bodies' at Default -- is the
#     player's or the human team and the level allies that team with the player
#     (h2_level_has_human_allies' rule): the Marines of Sacred Icon and Quarantine Zone
#     fight the Arbiter already, and joining the Heretics changes nothing for him;
#   * the team the skull puts it on is not one the level's scripts ally with the player:
#     343 Guilty Spark allies the player with the Flood, Betrayal's team in Halo 1, so its
#     Marines stay friendly there (the skull's own text; a reading of the scripts, the
#     review's of 2026-12-15 too -- not seen in the game);
#   * no script kills it by its own name (from Halo 3 on, where the scripts carry names:
#     enemy_count.h3_script_refs 'killed'). Composer's one squad for Schism is
#     sq_hallways_two_dead -- two Jackals on the human team that the level places and
#     kills: dressing. On today's maps that is the only answer this changes.
# The pass itself is untouched by this: a skull in force writes what it wrote.
#
# WHAT THE RUN'S OTHER SKULLS AND CARDS BRING is the enhancer's to add
# (ModifierDatabase.turns_somebody), from the facts this view hands it:
#   * Halo 1 ('h1'): the placed allied encounters by kind -- humans (Betrayal's) and others
#     (Schism's) -- each split into those a faction skull LEAVES and those it CONVERTS
#     (h1_species_swap.ally_encounters). A faction skull in force turns the Marines it
#     converts into non-human allies, which are Schism's then, and Insurrection turns the
#     allied Sentinels into Marines, which are Betrayal's. The Human Incursion card puts
#     Marines on every level.
#   * Halo 4 ('schism_hs'): the squads Schism turns that hold anything but Sentinels. With
#     Options -> 'the neutral Sentinels fight you' on they are all it still changes: the
#     Sentinel squads are hostile by that option already (_h4_hostile_sentinels).
# From Halo 2 on nothing else in a run changes who is whose friend: Thunderstorm and
# Downpour keep every squad on its side (review N10), and no human is ever moved.
#
# The enhancer keeps this answer on DISK per map, like ladder_view's: bump the version
# whenever it can change for an unchanged map -- a word of the human / loyal lists, a
# skull's team, one of the three tests above.
TURN_VIEW_VERSION = 1


def turn_view(m, game):
    """{'betrayal': n, 'schism': n, ...}: how many squads (Halo 1: encounters) each of the two
    side skulls TURNS on this map as it is -- see the note above for what counts -- or None
    where the map has no scenario or the game no such skull at all. Writes nothing.

    Extra keys: 'h1' {'humans': [left, converted], 'others': [left, converted],
    'betrayal_ok', 'schism_ok'} for Halo 1; 'schism_hs' for Halo 4."""
    import sys
    import enemy_count as ec
    g = str(game).strip()
    s = _scnr_base(m)
    if s is None:
        return None
    b_team, s_team = _BETRAYAL_TEAM.get(g), _SCHISM_TEAM.get(g)
    if g == 'Halo 1':
        import h1_species_swap as sw
        refs = ec.h1_script_refs(m)
        with_player = ({b for a, b in refs['allegiance'] if a == 'player'}
                       | {a for a, b in refs['allegiance'] if b == 'player'})
        placed = ec.squad_placement(m, g, refs) or {}
        converts = sw.ally_encounters(m, sys.modules[__name__])

        def split(targets):
            live = [t for t in targets if placed.get(t['off'])]
            n = sum(1 for t in live if converts.get(t['off']))
            return [len(live) - n, n]
        humans = split(_betrayal_targets(m, g, s))
        others = split(_schism_targets(m, g, s))
        b_ok = ec.TEAM_NAMES[b_team] not in with_player
        s_ok = ec.TEAM_NAMES[s_team] not in with_player
        return {'betrayal': sum(humans) if b_ok else 0, 'schism': sum(others) if s_ok else 0,
                'h1': {'humans': humans, 'others': others,
                       'betrayal_ok': b_ok, 'schism_ok': s_ok}}
    lay = _BETRAYAL.get(g)
    if not lay:
        return None
    refs = None if g == 'Halo 2' else ec.h3_script_refs(
        m, None if g == 'Halo 4' else ec._tree(m, g), g)
    names, ids = _squad_palette(m, g, s)
    friends, char_team = _player_friends(m, g, names, ids, refs)
    placed = ec.squad_placement(m, g, refs)      # None: Halo 2 knows no unplaced squad
    dead = (refs or {}).get('killed') or ()

    def on_level(t):
        return (placed is None or bool(placed.get(t['off']))) \
            and str(t['name']).strip().lower() not in dead

    out = {'betrayal': 0, 'schism': 0}
    if b_team is not None and b_team not in friends:
        mine = (ec.TEAM_PLAYER, ec.TEAM_HUMAN)
        for t in _betrayal_targets(m, g, s, names):
            on = {t['team']} if t['team'] else {char_team[i] for i in t['idxs']}
            if on_level(t) and any(x in mine and x in friends for x in on):
                out['betrayal'] += 1
    if s_team is not None:
        slots, hs_team = set(), None
        if g == 'Halo 4':
            # the squads _h4_hostile_sentinels moves -- every squad that fields ONLY
            # Sentinels -- end on the map's enemy team, whatever Schism wrote first
            out['schism_hs'] = 0
            ch = next((x for x in m.tags if isinstance(x, dict) and x.get('class') == 'char'
                       and x.get('name') == _H4_SENTINEL_CHAR and x.get('base')), None)
            bp = next((x for x in m.tags if isinstance(x, dict) and x.get('class') == 'bipd'
                       and x.get('name') == _H4_SENTINEL_BIPD and x.get('base')), None)
            if ch and bp:
                slots = {i for i, ident in enumerate(ids) if ident & 0xFFFF == ch['index']}
                hs_team = _h4_enemy_team(m) or _H4_TEAM_FORERUNNER
        for t in _schism_targets(m, g, s, (names, ids), (friends, char_team)):
            if not on_level(t):
                continue
            used = [i for i in _odst_squad_chars(m, t['off'], lay) if i >= 0] if slots else []
            only_sentinels = bool(used) and all(i in slots for i in used)
            if (hs_team if only_sentinels else s_team) in friends:
                continue
            out['schism'] += 1
            if g == 'Halo 4' and not only_sentinels:
                out['schism_hs'] += 1
    return out


# CARDS THAT ARE OFFERED ONLY WHERE THEY FIND A ROW TO CHANGE (halo.json "requires_own_row";
# review N12 and N13; the user, 2026-12-29: "We can fix this gap then, creating cards that
# come into play only once an armed grunt can use it.", then "Not strictly behind armed
# picks, but needs to find at least one Grunt that is moved." and "Same treatment for
# Armed Jackals.").
# From Halo 2 on a character fires a weapon by the rows it OWNS for it -- an aim row
# (Weapons Properties) and a firing row (Firing Pattern Properties) -- else by the nearest
# ancestor's, else by ai\generic's. A species card writes the species' own characters and
# nobody else (the user's rule on own and inherited values), so it changes something only
# where one of them owns a row: the Grunt Ultra's Plasma Pistol, the Jackals' own weapons
# -- or a row an Armed card gives the species: the Grunts' half rate for a two-handed
# weapon, the Jackals' copies of generic's rows in Reach and Halo 4, their aim row for a
# one-handed weapon in Halo 3 and ODST (the row their crouch rule sits in), the Grunts' and
# Jackals' scaled aim rows in Halo 2. Halo 4's Grunts own no firing row as shipped.
#
# own_rows_view is what the offer asks, kept on disk per map like the two views above.
# "Finds a Grunt that is MOVED": it counts what the card's default pick would CHANGE, not
# what merely exists -- a Halo 2 Jackal's own row holds 0 for the chance to fire wildly
# when dying, and a multiplier leaves it 0, while the row an Armed Battle Rifle gives him
# holds generic's 0.2:
#   found  {card label: elements of the map as it is that the card's default pick changes}
#   armed  {card label: the weapons of the level's palette whose Armed row the pick would
#           change} -- read on the rows the Armed passes would copy (own_row_sources,
#           their own plans). A card row that writes only the first entry of a list does
#           not count here: the Armed row is appended behind the character's own.
# The enhancer adds the run: a card is offered where `found` is not 0, or the run holds an
# Armed pick for its enemy whose weapon is in the card's `armed` list
# (ModifierDatabase._own_row_ok). Bump the version when the answer can change for an
# unchanged map and unchanged cards: how a row is resolved or judged here, or what
# own_row_sources names.
# 2: judged by value, and the Armed answer per card (review N13; 1 counted elements that
#    exist and named weapons per enemy).
# 3: own_row_sources names the aim row an Armed card gives a Jackal for a one-handed weapon
#    in Halo 3 and ODST (review N15, the crouch rule).
OWN_ROWS_VIEW_VERSION = 3
_DIFFICULTIES = ('Easy', 'Normal', 'Hard', 'Impossible')


def _pick_moves(t, ftype, raw):
    """Would a row's DEFAULT pick change this stored value? `t`: the row as its game reads
    it (step or set, zero_is, min, max); `raw`: the value as stored. The arithmetic of
    HaloMap.apply_field for a plain row: a placeholder 0 stands for `zero_is`, the bounds
    hold the result, and a multiplier never lifts a 0 over a positive minimum. A row this
    cannot follow -- no step of its own, an operator that does not parse, a field that is
    no number -- counts as one that can change something."""
    if ftype not in hm.TYPE_FMT:
        return True
    step = t.get('step')
    if isinstance(step, (list, tuple)) and step:
        step = step[0]
    if t.get('set') is not None:
        op = hm.parse_operator('=%s' % t['set']) if not isinstance(t['set'], str) else None
    else:
        op = hm.parse_operator(step) if isinstance(step, str) else None
    if not op:
        return True
    old = hm.raw_to_display(ftype, raw)
    ref = old
    if t.get('zero_is') is not None and not old:
        try:
            ref = float(t['zero_is'])
        except (TypeError, ValueError):
            return True
    new = hm.OP_FUNCS[op[0]](ref, op[1])

    def num(v):
        try:
            return None if v is None or isinstance(v, bool) else float(v)
        except (TypeError, ValueError):
            return None
    lo, hi = num(t.get('min')), num(t.get('max'))
    if lo is not None and not (op[0] == 'mul' and lo > 0 and ref == 0):
        new = max(new, lo)
    if hi is not None:
        new = min(new, hi)
    if not (ftype in hm.FLOAT_TYPES or ftype in hm.ANGLE_TYPES):
        new = round(new)
    return abs(new - old) > 1e-6 * max(1.0, abs(old))


def own_rows_view(m, game, registry, specs):
    """{'found': {label: n}, 'armed': {label: [weapon tag paths]}} -- see the note above.
    `specs`: [(label, enemy, tag, [row])], each card as it reads in this game: its tag may
    name several paths joined by ' & '; a row is {'field', 'block', 'nth', 'index', 'step',
    'set', 'zero_is', 'min', 'max', 'zero_from', and the difficulty-flavour keys}. An
    element is counted once however many rows reach it and however many names its tag has
    in the map (the map builder stores identical tags once). Writes nothing."""
    import sys
    import weapon_rate
    g = str(game).strip()
    me = sys.modules[__name__]
    sources = {}
    if g == 'Halo 2':
        import h2_enemy_weapons as _ew
        sources = _ew.own_row_sources(m, me)
    elif g in ('Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4'):
        import h3_enemy_weapons as _ew
        sources = _ew.own_row_sources(m, me, g)

    def flavours(t):
        """The plugin names a row's field goes by: one, or one a difficulty."""
        if any(t.get(k) for k in ('difficulty', 'diff_suffix', 'diff_prefix', 'diff_prefix_nl')):
            return list(dict.fromkeys(apply_difficulty(t['field'], t, d) for d in _DIFFICULTIES))
        return [t['field']]

    def rate_step(t):
        """A Volume of Fire row's step as weapon_rate wants it (the validator's rule 24)."""
        op = hm.parse_operator(t.get('step')) if isinstance(t.get('step'), str) else None

        def num(v):
            try:
                return None if v is None or isinstance(v, bool) else float(v)
            except (TypeError, ValueError):
                return None
        lo, hi, fs = num(t.get('min')), num(t.get('max')), num(t.get('floor_share'))

        def step(ref):
            want = hm.OP_FUNCS[op[0]](ref, op[1]) if op else ref
            if lo is not None:
                want = max(want, lo)
            if hi is not None:
                want = min(want, hi)
            if fs is not None and ref > 0:
                want = max(want, fs * ref)
            return want
        return step

    found, armed = {}, {}
    for label, enemy, tag, rows in specs or ():
        cls, path = hm.split_tag(tag)
        plugin = registry.get(cls) if registry else None
        hit, weapons = set(), []
        if plugin is not None:
            bases = {base for part in path.split(' & ')
                     for _n, base in m.find_tags(cls, part.strip())}
            flds = [(t, fld) for t in rows for fld in (
                plugin.find(nm, t.get('block'), t.get('nth') or 0) for nm in flavours(t)) if fld]
            # ---- the map as it is
            for t, fld in flds:
                idx = t.get('index')
                idx = 0 if idx in (None, '') else idx
                for base in bases:
                    if not fld['block_offsets']:
                        leaves = [base]                 # a field of the tag itself
                    else:
                        try:
                            leaves = m.follow_all(base, fld['block_offsets'],
                                                  fld['block_sizes'], idx)
                        except Exception:               # an index spec the walk refuses
                            leaves = []
                    if not leaves:
                        continue
                    if t.get('zero_from') == 'weapon':
                        # an enemy's Rate Of Fire is a Volume of Fire step: the rate or,
                        # where the trigger is at its fastest, the burst -- judged as
                        # apply_run works it out
                        if weapon_rate.volume_moves(m, g, base,
                                                    lambda i: _tag_name_by_id(m, i), rate_step(t)):
                            hit.update(leaves)
                        continue
                    if fld['type'] not in hm.TYPE_FMT:
                        hit.update(leaves)
                        continue
                    fmt = hm.TYPE_FMT[fld['type']][0]
                    hit.update(leaf for leaf in leaves if _pick_moves(
                        t, fld['type'], struct.unpack_from(fmt, m.data, leaf + fld['offset'])[0]))
            # ---- the rows an Armed card would copy for this card's enemy
            for w, srcs in sorted((sources.get(enemy) or {}).items()):
                moves = False
                for t, fld in flds:
                    # an Armed row is appended behind the character's own rows: a card row
                    # that writes only the first entry of the list never reaches it
                    if str(t.get('index')) != 'all' or not fld['block_offsets']:
                        continue
                    src = srcs.get(fld['block_chain'][0])
                    if src is None:
                        continue
                    if t.get('zero_from') == 'weapon':
                        moves = True                    # the half rate is a number above 0
                        break
                    leaves = [src] if len(fld['block_offsets']) == 1 else m.follow_all(
                        src, fld['block_offsets'][1:], fld['block_sizes'][1:], 'all')
                    if fld['type'] not in hm.TYPE_FMT:
                        moves = bool(leaves)
                    else:
                        fmt = hm.TYPE_FMT[fld['type']][0]
                        moves = any(_pick_moves(t, fld['type'], struct.unpack_from(
                            fmt, m.data, leaf + fld['offset'])[0]) for leaf in leaves)
                    if moves:
                        break
                if moves:
                    weapons.append(w)
        found[label] = len(hit)
        armed[label] = weapons
    return {'found': found, 'armed': armed}


# "Thunderstorm" / "Downpour" (this toolkit's versions, per enemy type, user 2026-10-05):
# Thunderstorm: <enemy> promotes that enemy one SPECIES up its faction's ladder,
# Downpour: <enemy> demotes it one down (its card also carries x2 shield / vitality /
# fire-rate rows for the lower species, applied by the normal ops). Every squad entry
# moves to the nearest tier in that direction that this map's character palette holds;
# a tier with nothing in the palette is skipped.
# Halo 1 asks more of a tier: one of its variants must SPAWN on the level (the rebuilt
# maps carry every variant of the game in every palette). Where the spawning kinds hold no
# tier at all in the direction, an enemy the palette holds without spawning it is taken
# instead (review N11) -- never one of the 20 empty Armed slots.
#   Covenant  Grunt -> Jackal / Skirmisher / Drone -> Elite / Brute -> Hunter
#   Flood     Infection -> Carrier -> Combat -> Pure (Halo 3's pure forms)
# Drones are never moved (a flying swarm replaced by walkers breaks the encounters built
# for it), but other species may be promoted or demoted INTO them. Prometheans and
# Sentinels are out of the system: their movement types do not survive a swap.
# A tier with several species takes them in the ladder's order (Jackal, then Skirmisher,
# then Drone) -- and for Elite / Brute the game's own line first: Brutes in Halo 3 and
# ODST, Elites elsewhere. Within the target species the source's RANK word (minor, major,
# ultra, captain...) is kept when the palette has it, else the plain one.
#
# NO DOUBLE MOVES: the mapping is computed once from the map as shipped and every squad /
# location / spawn point / cell entry is written at most once -- the tools store
# identical arrays ONCE, so the same element is reached from several squads.
#
# THE PLAYER'S ALLIES MOVE TOO, AND EVERYBODY KEEPS THEIR SIDE (review N10; the user,
# 2026-12-29: "I would like to change allies as well and keep their side, if possible.").
# From Halo 2 on a character's team comes from its biped unless its squad names one, and
# which teams fight for the player is the level's own doing (its scripts' ai_allegiance):
# the Elites and Grunts of Uprising, Halo 3's Elites. Until this entry such a kind was out
# of the ladder altogether, as a source and as a target -- a session's design of
# 2026-10-05, so that a promoted enemy would not quietly become a friend. Now:
#   * a kind on the player's side is moved like any other, and stays on his side;
#   * a kind is moved INTO a kind of the other side only where its own side holds no tier
#     at all in that direction (_ts_moves, `side`). So an enemy still becomes an enemy
#     kind wherever the map has one -- every skull that worked before does what it did;
#   * where the new body would change a squad's side, the squad's Team takes the team its
#     old body had (_ts_keep_sides). A squad that names its Team is on that side whatever
#     it becomes, and needs nothing.
# Betrayal and Schism run after this pass and read the same Team field: a squad whose
# side was written is turned, or left alone, by the side it kept.
# Bosses, story characters and humans are never moved, and entries that spawn in a
# vehicle are left alone (a Grunt's turret seat is no Hunter's).
_TS_FAMILIES = (
    # family (the card's `enemy`), faction, tier, species words
    ('Grunt', 'covenant', 1, ('grunt',)),
    ('Jackal', 'covenant', 2, ('jackal',)),
    ('Skirmisher', 'covenant', 2, ('skirmisher',)),
    ('Bugger', 'covenant', 2, ('bugger',)),
    # Halo 2's Heretic Elites (folder `heretic`, The Arbiter and Oracle) are Elites to the
    # ladder (user, 2026-12-22): the Elite skulls' own tags name them and both levels list
    # 'Elite', but the folder matched no row, so Thunderstorm / Downpour: Elite moved
    # nobody there and a promoted Heretic Grunt had no Elite to become. `heretic_grunt`
    # still meets the Grunt row first; the Heretic Leader and his holograms are bosses.
    ('Elite', 'covenant', 3, ('elite', 'heretic')),
    ('Brute', 'covenant', 3, ('brute',)),
    ('Hunter', 'covenant', 4, ('hunter',)),
    ('Flood Infection Form', 'flood', 1, ('infection',)),
    ('Flood Carrier Form', 'flood', 2, ('carrier',)),
    ('Flood Combat Form', 'flood', 3, ('combat',)),
    ('Flood Pure Form', 'flood', 4, ('pure', 'ranged', 'tank', 'stalker')),
)
_TS_NEVER_MOVED = ('Bugger',)
# Species the ladder leaves out ON PURPOSE, by a word of the folder: Sentinels, Engineers
# and Prometheans (their movement types do not survive a swap), the Flood Juggernaut
# (cut; High Charity's palette still names it, no squad does) and Reach's wildlife. An
# ENEMY palette entry that is in no family and matches none of these is a hole in
# _TS_FAMILIES -- Halo 2's `heretic` folder was one -- and the validator's rule 19
# reports it (ladder_view 'unfiled').
_TS_OUTSIDE = ('sentinel', 'engineer', 'knight', 'pawn', 'bishop', 'juggernaut',
               'ambient_life')
# The enhancer keeps ladder_view's answer on DISK per map (ModifierDatabase.
# ladder_can_move): bump this whenever the answer can change for an unchanged map -- a row
# or word of _TS_FAMILIES, _TS_NEVER_MOVED, _TS_PREFER, the seat rules, a gate.
# 2: Halo 1's second-choice targets (review N11). 3: the player's allies move (N10).
LADDER_VIEW_VERSION = 3
_TS_PREFER = {'Halo 3': 'Brute', 'Halo 3: ODST': 'Brute'}
_TS_RANKS = ('minor', 'major', 'ultra', 'captain', 'general', 'zealot', 'ranger', 'spec_ops',
             'stealth', 'commander', 'chieftain', 'heavy', 'sniper', 'officer')
# Per game: where a squad unit names its character, its weapons and its vehicle.
_TS_LAYOUT = {
    'Halo 2': {'squad': {'char': 0x36, 'weap': (0x3C, 0x3E), 'veh': 0x34},
               'locs': ((0x48, 0x64), {'char': 0x20, 'weap': (0x22, 0x24), 'veh': 0x28})},
    'Halo 3': {'fireteams': ((0x30, 0x60), {'char': 0x8, 'weap': (0xA, 0xC), 'veh': 0x12}),
               'ft_locs': ((0x54, 0x88), {'char': 0x28, 'weap': (0x2A, 0x2C), 'veh': 0x30})},
    'Halo 3: ODST': {'spawns': ((0x3C, 0x90), {'char': 0x32, 'weap': (0x34, 0x36), 'veh': 0x3A}),
                     'cells': (((0x54, 0x84), (0x60, 0x84)), (0x14, 0x10, 0xC),
                               ((0x20, 0x10, 0xC), (0x2C, 0x10, 0xC)), 0x46)},
    'Halo Reach': {'spawns': ((0x3C, 0x7C), {'char': 0x32, 'weap': (0x34, 0x36), 'veh': 0x3A}),
                   'cells': (((0x54, 0x6C), (0x60, 0x6C)), (0x14, 0x10, 0xC),
                             ((0x20, 0x10, 0xC), (0x2C, 0x10, 0xC)), 0x46)},
    'Halo 4': {'spawns': ((0x3C, 0x7C), {'char': 0x2E, 'weap': (0x30, 0x32), 'veh': 0x36}),
               'cells': (((0x54, 0x64), (0x60, 0x64)), (0xC, 0x8, 0x4),
                         ((0x18, 0x8, 0x4), (0x24, 0x8, 0x4)), 0x3E)},
}


def _ts_family(species, name=None, game=None):
    """(family, faction, tier) of a character species, or (None, None, None). The Flood
    families only for Flood species, and only them: `floodcombat elite` is no Elite, and
    Halo 3's `brute_stalker` is no Flood stalker.

    `name` / `game`: the character's own tag name decides FIRST where the game keeps an
    enemy type under another species' folder (enemy_count.named_type). Reach's
    Skirmishers are objects\\characters\\jackal\\ai\\skirmisher*: by the folder alone the
    'Jackal' row took every one of them and the 'Skirmisher' row could never match, so
    Thunderstorm / Downpour: Skirmisher moved nobody and the two Jackal skulls moved the
    Skirmishers along (review U5 part 3, SK1)."""
    if name and game:
        import enemy_count as ec
        kind = ec.named_type(game, name)
        row = next((r for r in _TS_FAMILIES if r[0] == kind), None) if kind else None
        if row:
            return row[0], row[1], row[2]
    sp = (species or '').lower()
    flood = 'flood' in sp
    for fam, faction, tier, words in _TS_FAMILIES:
        if (faction == 'flood') == flood and any(w in sp for w in words):
            return fam, faction, tier
    return None, None, None


def _ts_rank(name):
    leaf = (name or '').lower().rsplit(chr(92), 1)[-1]
    return next((r for r in _TS_RANKS if r in leaf), None)


def _ts_moves(game, entries, up, down, allowed=None, pools=None, spare=None, side=None):
    """{palette index: palette index} from [(name, species, eligible)] -- `up` / `down`
    are the family names whose Thunderstorm / Downpour is active. `allowed(src, dst)`
    may veto a target (residency); the next tier in that direction is tried then.

    `spare` ([bool] per entry, Halo 1): entries that may be moved INTO only as a second
    choice -- where the eligible ones hold NO tier at all in the source's direction
    (review N11). Halo 1's eligible entries are the variants that spawn on the level; its
    spare ones the real enemies the palette holds without spawning them. So a tier that
    spawns always wins, however far, and only a source with nowhere to go among the
    spawning kinds reaches for a kind the level never fields: 'Thunderstorm: Elite' on
    The Pillar of Autumn, whose palette holds a Hunter no squad spawns, moved nobody.
    Simply counting the spare entries as eligible would have changed skulls that work:
    the same level's Grunts would be promoted to its unspawned Jackal instead of its
    Elites.

    `side` ([bool] per entry, Halo 2 on): True where the entry's BODY stands on the
    player's side on this map. The same two-step choice, per source (review N10): the
    kinds of the source's own side first, and a kind of the OTHER side only where its
    own holds no tier at all in that direction. An enemy thus goes on becoming an enemy
    kind wherever the map has one, as it did when allies were out of the ladder (on
    Uprising a promoted Jackal becomes a Brute, not one of the player's Elites, although
    the Elites come first in the tier), and an ally an allied kind. Whoever ends up in a
    body of the other side keeps the old side through the squad's Team
    (_ts_keep_sides)."""
    fam_of = [_ts_family(sp, _n, game) for _n, sp, _ok in entries]
    targets, second = {}, {}
    for i, ((name, sp, ok), (fam, fac, tier)) in enumerate(zip(entries, fam_of)):
        if fam and ok:
            targets.setdefault((fac, tier), []).append(i)
        elif fam and spare and spare[i]:
            second.setdefault((fac, tier), []).append(i)
    by_side = None
    if side is not None:
        by_side = {True: {}, False: {}}
        for key, lst in targets.items():
            for j in lst:
                by_side[bool(side[j])].setdefault(key, []).append(j)
    order = [f for f, *_ in _TS_FAMILIES]
    prefer = _TS_PREFER.get(game)
    out = {}
    for i, ((name, sp, ok), (fam, fac, tier)) in enumerate(zip(entries, fam_of)):
        if not fam or not ok or fam in _TS_NEVER_MOVED:
            continue
        step = 1 if fam in up else -1 if fam in down else 0
        if not step:
            continue
        choices = ((targets, second) if by_side is None
                   else (by_side[bool(side[i])], by_side[not side[i]]))
        for choice in choices:
            tiers = sorted((t for f, t in choice if f == fac and (t - tier) * step > 0),
                           key=lambda t: abs(t - tier))
            # the NEAREST tier the palette holds, or nothing: a residency veto never sends
            # a Grunt past the Jackals to the Elites (user, Halo 4 test 2026-10-05)
            for t in tiers[:1]:
                cands = [j for j in choice[(fac, t)] if allowed is None or allowed(i, j)]
                if not cands:
                    continue
                fams = sorted({fam_of[j][0] for j in cands},
                              key=lambda f: (f != prefer, order.index(f)))
                pool = [j for j in cands if fam_of[j][0] == fams[0]]
                rank = _ts_rank(name)
                same = [j for j in pool if _ts_rank(entries[j][0]) == rank]
                plain = [j for j in pool if _ts_rank(entries[j][0]) is None]
                out[i] = min(same or plain or pool, key=lambda j: len(entries[j][0]))
                if pools is not None:
                    pools[i] = pool
                break
            if tiers:
                break               # the second choice only where the first holds no tier
    return out


def _ts_h1_palette(m, scnr_base):
    """Halo 1, what the ladder reads before any write: (names, units, used, ok, seated,
    spare) -- per palette entry its actor variant, the biped that variant wears and
    whether it may move; `used` {palette index: squads / locations that spawn it};
    `seated` the squads the scripts seat; `spare` the entries that are a target only as
    a second choice (_ts_moves): a real enemy of the map that no squad spawns. ONE
    reader for the patch (_apply_ladder) and for the question "can a skull move anyone
    here" (ladder_view), so the two cannot drift apart."""
    import enemy_count as ec

    def i16(o):
        return struct.unpack_from('<h', m.data, o)[0]
    names, units = [], []
    for el in m.follow_all(scnr_base, [ec.H1_PALETTE], [ec.H1_PAL_SZ], 'all'):
        ident = m.u32(el + ec.H1_PAL_ID)
        name = _tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None
        found = m.find_tags('actv', name) if name else []
        u = m.u32(found[0][1] + ec.H1_ACTV_UNIT + 0xC) if found else 0xFFFFFFFF
        units.append((_tag_name_by_id(m, u) if u != 0xFFFFFFFF else None) or name)
        names.append(name)
    # How often each variant spawns on this level BEFORE any move: a promoted unit
    # draws its new variant by these weights (the species' real mix), and a variant
    # that never spawns is no target -- the empty Armed slots are in the palette
    # until the Armed pass, which runs after the skulls, fills them.
    # Squads the scripts seat in a vehicle or turret (vehicle_load_magic; enemy_count's
    # 'bound') are CREWS: not moved, and no weight for the target draw. Halo 1 squads
    # carry no vehicle index, so the script reference is the only crew marker, and
    # this branch never read it: on Assault on the Control Room 'Thunderstorm: Elite'
    # rewrote 17 entries in 14 of the 23 seated squads, all 11 pilots among them, into
    # Hunters, whose animation graph has no driver seat (review U5 part 3, SK2). The
    # PLAIN rule -- a seated squad never moves -- is what the card promises ("vehicle
    # crews stay"); the later games' finer rule (held only when the target species
    # cannot take the seat) would need a seat table for Halo 1.
    seated = {s['off'] for s in ec.h1_squads(m) if s['bound']}
    used = {}
    for e in m.follow_all(scnr_base, [ec.H1_ENCOUNTERS], [ec.H1_ENC_SZ], 'all'):
        for sq in m.follow_all(e, [ec.H1_SQUADS], [ec.H1_SQ_SZ], 'all'):
            if sq in seated:
                continue
            a = i16(sq + ec.H1_ACTOR)
            locs = m.follow_all(sq, [ec.H1_LOCS], [ec.H1_LOC_SZ], 'all')
            for loc in locs or [None]:
                o = i16(loc + ec.H1_LOC_ACTOR) if loc is not None else -1
                c = o if o >= 0 else a
                used[c] = used.get(c, 0) + 1
    enemy = [bool(n) and not ec._is_human(u) and not ec._is_boss(n) and not ec._is_boss(u)
             for n, u in zip(names, units)]
    ok = [e and bool(used.get(k)) for k, e in enumerate(enemy)]
    # The second choice (review N11): an enemy the level holds and never spawns -- every
    # rebuilt Halo 1 map carries all the game's variants. Never one of the 20 empty Armed
    # slots (characters\enhancer\slot NN): they wear a Grunt's biped until the Armed
    # pass, which runs after the skulls, fills them.
    slot = 'characters' + chr(92) + 'enhancer' + chr(92)
    spare = [e and not used.get(k) and not str(names[k]).lower().startswith(slot)
             for k, e in enumerate(enemy)]
    return names, units, used, ok, seated, spare


def _ts_palette(m, game, scnr_base, lay):
    """Halo 2 on, what the ladder reads before any write: (names, ok, side, char_team) --
    the character palette and, per entry: whether it may move or be moved INTO (no human,
    boss or story character); whether its BODY stands on the player's side on this map
    (`side`: its biped's team is one the level's scripts ally with the player); and that
    team. The one reader of _apply_ladder and ladder_view.

    Until review N10 `ok` also asked that the entry be an ENEMY here: an allied kind
    was neither moved nor moved into. Allies move now and everybody keeps their side
    (_ts_moves' `side`, _ts_keep_sides)."""
    import enemy_count as ec
    poff, pel = lay['palette']
    pal_els = m.follow_all(scnr_base, [poff], [pel], 'all')
    ids = [struct.unpack_from('<I', m.data, el + lay['pal_id_at'])[0] for el in pal_els]
    names = [_tag_name_by_id(m, i) if i != 0xFFFFFFFF else None for i in ids]
    friends, char_team = _player_friends(m, game, names, ids)
    ok = [bool(n) and not ec._is_human(n) and not _is_human_tag(n) and not ec._is_boss(n)
          and not _is_loyal_tag(n) for n in names]
    side = [t in friends for t in char_team]
    return names, ok, side, char_team


def _ts_keep_sides(m, lay, units, moves, side, char_team):
    """EVERYBODY KEEPS THEIR SIDE (review N10): which squads need their Team written so
    that the move `moves` changes nobody's side. Returns ([(squad offset, team)], held).
    Writes nothing; it marks the units of the squads it HOLDS as protected.

    A squad's side is its own Team; where that is Default (0) each of its characters is
    on the team of its body. So:
      * a squad that names its Team is on that side whatever its members become;
      * a squad at Default whose moving entries land in bodies of the SAME side as before
        needs nothing either -- a Grunt that becomes a Jackal on Cairo Station changes
        team (Covenant to Prophet) and not side, exactly as before this entry;
      * a squad at Default with an entry whose new body stands on the OTHER side gets the
        team that entry's old body had (the commonest, where they differ). Every member
        of the squad is on that team from then on; they were all on that side before.
      * HELD -- the squad stays as it is, nobody in it moves: its bodies stand on both
        sides (one Team value could not keep both; no shipped level has such a squad),
        or the old body has no team to write.
    `units` is _ts_units' list (each unit names its squad); only units that will really
    move count: not protected, and their character in `moves`. An entry that inherits
    its character moves with its parent, which is the unit counted."""
    def i16(o):
        return struct.unpack_from('<h', m.data, o)[0]
    by_squad = {}
    for u in units:
        by_squad.setdefault(u['squad'], []).append(u)

    def flipping(us):
        return [u for u in us if not u['protected'] and u['char'] in moves
                and side[u['char']] != side[moves[u['char']]]]
    held = set()
    while True:
        new = set()
        for sq, us in by_squad.items():
            if sq in held or i16(sq + lay['team']):
                continue
            flip = flipping(us)
            if not flip:
                continue
            before = {bool(side[u['char']]) for u in us
                      if u['char'] is not None and 0 <= u['char'] < len(side)}
            if len(before) > 1 or any(char_team[u['char']] is None for u in flip):
                new.add(sq)
        if not new:
            break
        held |= new
        # a held squad keeps every entry -- and so does any other entry that shares one of
        # its array elements (the tools store identical arrays once)
        at = {u['char_at'] for sq in new for u in by_squad[sq] if u['char_at'] is not None}
        for u in units:
            if u['squad'] in new or u['char_at'] in at:
                u['protected'] = True
                if u['kind'] == 'cell':
                    u['own'] = True
    writes = []
    for sq, us in by_squad.items():
        if sq in held or i16(sq + lay['team']):
            continue
        teams = {}
        for u in flipping(us):
            t = char_team[u['char']]
            teams[t] = teams.get(t, 0) + 1
        if teams:
            writes.append((sq, max(sorted(teams), key=lambda t: teams[t])))
    return writes, len(held)


def ladder_view(m, game, moves=True):
    """READ-ONLY: what Thunderstorm / Downpour can do on this map as it is, answered with
    the readers, gates and tables _apply_ladder itself uses. {'filed', 'present', 'up',
    'down', 'unfiled'}, sorted lists -- of family names (the cards' `enemy`), `unfiled`
    of species -- or None where the game has no ladder or the scenario cannot be read.
      filed     families any palette entry is filed under (_ts_family), movable or not
      unfiled   the species (enemy_count.species) of entries that MAY move but belong to
                no family: out of the system on purpose (Sentinels, Prometheans ...) or
                a folder no row names -- the validator's rule 19 tells the two apart
      present   families with a palette entry the ladder may move: no human, boss or
                story character (Halo 1: an enemy variant that spawns). The player's
                allies count since review N10
      up, down  families whose Thunderstorm / Downpour moves at least one squad entry
                HERE: a tier to go to in this palette (Halo 1: one that spawns, else an
                enemy the map holds without spawning it; Reach: past the residency gate)
                and an entry that is not held in its seat
    A skull that names a family outside `up` / `down` writes nothing on this level (the
    patch then logs the skip row). The offer rules ask this, so that such a skull is
    neither dealt here nor counted as having taken the enemy out of the level (review U5
    part 3, SK4), and the validator's rule 19 asks `filed` / `present` (moves=False:
    the palette alone is read, `up` / `down` are None). Nothing is written: a Reach map
    whose zone sets cannot be read raises, as it does for the patch."""
    import enemy_count as ec
    game = str(game).strip()
    scnr_base = _scnr_base(m)
    if scnr_base is None:
        return None
    every = {f for f, *_ in _TS_FAMILIES}
    out = {'filed': set(), 'present': set(), 'up': set(), 'down': set(), 'unfiled': set()}

    def done():
        return {k: (sorted(v) if moves or k not in ('up', 'down') else None)
                for k, v in out.items()}
    if game == 'Halo 1':
        names, units, used, ok, _seated, spare = _ts_h1_palette(m, scnr_base)
        entries = [(n, ec.species(u), o) for n, u, o in zip(names, units, ok)]
        fam_of = [_ts_family(sp, n, game)[0] for n, sp, _o in entries]
        out['filed'] = {f for f in fam_of if f}
        out['present'] = {f for f, e in zip(fam_of, entries) if f and e[2]}
        out['unfiled'] = {e[1] for f, e in zip(fam_of, entries) if not f and e[2]}
        for key, up, down in (('up', every, ()), ('down', (), every)) if moves else ():
            # an entry that may move spawns in a squad the scripts do not seat (`ok`
            # asks `used`), so every move of the table is written at least once
            out[key] = {fam_of[a] for a in _ts_moves(game, entries, set(up), set(down),
                                                     spare=spare)}
    else:
        lay, ts = _BETRAYAL.get(game), _TS_LAYOUT.get(game)
        if not lay or not ts:
            return None
        names, ok, side, char_team = _ts_palette(m, game, scnr_base, lay)
        entries = [(n, ec.species(n), o) for n, o in zip(names, ok)]
        fam_of = [_ts_family(sp, n, game)[0] for n, sp, _o in entries]
        out['filed'] = {f for f in fam_of if f}
        out['present'] = {f for f, e in zip(fam_of, entries) if f and e[2]}
        out['unfiled'] = {e[1] for f, e in zip(fam_of, entries) if not f and e[2]}
        if not moves:
            return done()
        allowed = _ts_resident_gate(m, game, names)
        for key, up, down in (('up', every, ()), ('down', (), every)):
            # every family at once: an entry's target depends on the palette alone, and
            # a unit's seat hold on its own move
            mv = _ts_moves(game, entries, set(up), set(down), allowed=allowed, side=side)
            if not mv:
                continue
            units = _ts_units(m, game, scnr_base, lay, ts, mv, names)
            # a squad that cannot keep its side stays as it is (nothing is written here)
            _ts_keep_sides(m, lay, units, mv, side, char_team)
            # A cell entry that shares its array with a held cell is `protected` in this
            # first read; the patch gives every moving cell private arrays next
            # (_ts_unshare_cells) and reads again, so only a cell that holds an entry
            # of its OWN (vehicle, held seat) stays. Not unshared here: nothing is
            # written. (A map with no room for the copies keeps such a cell as shipped.)
            own = {}
            for u in units:
                if u['kind'] == 'cell':
                    own[u['cell']] = own.get(u['cell'], False) or bool(u.get('own'))
            for u in units:
                c = u['char']
                if c in mv and not (own[u['cell']] if u['kind'] == 'cell'
                                    else u['protected']):
                    out[key].add(fam_of[c])
    return done()


def _apply_ladder(m, game, registry, up, down):
    """Thunderstorm (`up`) and Downpour (`down`) for the named enemy families, in one pass."""
    import enemy_count as ec
    ref = {'effect': 'Thunderstorm / Downpour'}
    scnr_base = _scnr_base(m)
    if scnr_base is None:
        return [{**ref, 'ok': False, 'reason': 'scenario tag unavailable'}]

    def i16(o):
        return struct.unpack_from('<h', m.data, o)[0]

    def put(o, v):
        struct.pack_into('<h', m.data, o, v)

    moved, done = {}, set()

    def label(name):
        # the enemy type by NAME where the game keeps it in another species' folder: a
        # moved Reach Skirmisher is reported as one, not as a 'jackal' (SK1)
        return (ec.named_type(game, name) or ec.species(name)).lower()

    def note(old, new):
        k = '%s->%s' % (label(old), label(new))
        moved[k] = moved.get(k, 0) + 1

    if game == 'Halo 1':
        names, units, used, ok, seated, spare = _ts_h1_palette(m, scnr_base)
        pools = {}
        moves = _ts_moves(game, [(n, ec.species(u), o) for n, u, o in zip(names, units, ok)],
                          up, down, pools=pools, spare=spare)
        salt = level_salt(m)

        def target(a, addr):
            # by the spawn weights of the target species. A second-choice target spawns
            # nowhere (review N11) and has no mix to draw from: every such unit takes the
            # one variant the table names -- the source's rank where the species has it
            pool = [j for j in pools.get(a, ()) if used.get(j)]
            if len(pool) < 2:
                return moves[a]
            h = int(hashlib.sha256(('%s|%s|%s' % (salt, addr, a)).encode())
                    .hexdigest()[:8], 16) % sum(used[j] for j in pool)
            for j in pool:
                if h < used[j]:
                    return j
                h -= used[j]
            return moves[a]

        def h1(addr):
            if addr in done:
                return
            done.add(addr)
            a = i16(addr)
            if a in moves:
                t = target(a, addr)
                put(addr, t)
                note(units[a], units[t])
        for e in m.follow_all(scnr_base, [ec.H1_ENCOUNTERS], [ec.H1_ENC_SZ], 'all'):
            for sq in m.follow_all(e, [ec.H1_SQUADS], [ec.H1_SQ_SZ], 'all'):
                if sq in seated:
                    continue            # a crew the scripts seat: left as it is (SK2)
                h1(sq + ec.H1_ACTOR)
                for loc in m.follow_all(sq, [ec.H1_LOCS], [ec.H1_LOC_SZ], 'all'):
                    h1(loc + ec.H1_LOC_ACTOR)
    else:
        lay = _BETRAYAL.get(game)
        ts = _TS_LAYOUT.get(game)
        if not lay or not ts:
            return [{**ref, 'ok': False, 'reason': f'not supported in {game}'}]
        names, ok, side, char_team = _ts_palette(m, game, scnr_base, lay)
        try:
            allowed = _ts_resident_gate(m, game, names)
        except (Exception, SystemExit) as e:    # reach_pools exits on a map with no zone tag
            # Moved without the gate, enemies can become a species only some zone sets
            # hold and nothing spawns (the m20 test), so the level keeps its own.
            return [{**ref, 'ok': False, 'reason': 'zone sets unreadable, no enemy moved '
                                                   '(%s: %s)' % (type(e).__name__, e)}]
        moves = _ts_moves(game, [(n, ec.species(n), o) for n, o in zip(names, ok)], up, down,
                          allowed=allowed, side=side)
        units = _ts_units(m, game, scnr_base, lay, ts, moves, names)
        weapon_for = _ts_weapon_table(units, names).bind(m)    # from the shipped arrays
        if 'cells' in ts and moves:
            # The tools store identical Character Type / Initial Weapon arrays ONCE, so a
            # Grunt cell shares them with Phantom passengers and other species: give
            # every cell that will move its own copies first, then read the units again.
            _ts_unshare_cells(m, ts, units, moves)
            units = _ts_units(m, game, scnr_base, lay, ts, moves, names)
        # Everybody keeps their side (review N10): read BEFORE any character is written,
        # the squads' Team fields written after them (below).
        keep_team, held_squads = _ts_keep_sides(m, lay, units, moves, side, char_team)

        def write_char(addr, c):
            if addr in done:                    # shared arrays: one write per field
                return False
            done.add(addr)
            put(addr, moves[c])
            note(names[c], names[moves[c]])
            return True

        def write_weap(addr, w):
            if addr not in done:
                done.add(addr)
                put(addr, w)

        # A cell weapon element is shared by every cell with the same loadout -- other
        # species' cells, protected ones. It is rewritten only when ALL its users become
        # the same new character; otherwise the promoted cells keep their weapon.
        users = {}
        for u in units:
            if u['kind'] == 'cell':
                for a_ in list(u['weap_at']) + list(u['weap2_at']):
                    users.setdefault(a_, []).append(u)

        def weap_free(a_, new):
            return all(not x['protected'] and x['char'] in moves and moves[x['char']] == new
                       for x in users.get(a_, ()))

        for u in units:
            if u['protected']:
                continue
            c = u['char']
            if c not in moves:
                continue
            if u['kind'] == 'cell':
                if not write_char(u['char_at'], c):
                    continue
                w = weapon_for(moves[c], u['char_at'])
                if w is not None:
                    for a_ in u['weap_at']:
                        if weap_free(a_, moves[c]):
                            write_weap(a_, w)
                    for a_ in u['weap2_at']:
                        if weap_free(a_, moves[c]):
                            write_weap(a_, -1)
                continue
            if not write_char(u['char_at'], c):
                continue
            w = weapon_for(moves[c], u['char_at'])
            if w is not None:
                write_weap(u['weap_at'][0], w)
                write_weap(u['weap_at'][1], -1)
                # locations that inherit this unit's character (char -1) inherit its
                # weapon too once theirs is -1 -- else a promoted Grunt fire-team's
                # locations kept their needlers
                for a_ in u.get('inherit_weap_at', ()):
                    write_weap(a_, -1)
    rows = []
    if game != 'Halo 1':
        if moved and keep_team:
            # the squads whose new bodies would have changed their side keep it
            for sq, team in keep_team:
                put(sq + lay['team'], team)
            by_team = {}
            for _sq, team in keep_team:
                by_team[team] = by_team.get(team, 0) + 1
            rows.append({**ref, 'field': 'Squad Team (everybody keeps their side)', 'ok': True,
                         'old': 'Default (the body decides)',
                         'new': ', '.join('%d squad(s) -> team %d' % (n, t)
                                          for t, n in sorted(by_team.items()))
                                + ': their new bodies stand on the other side here'})
        if held_squads:
            rows.append({**ref, 'field': 'Squad Team (everybody keeps their side)', 'ok': True,
                         'skip': True,
                         'reason': '%d squad(s) left as they are: one Team value could not '
                                   'keep the side of every member' % held_squads})
    if not moved:
        return [{**ref, 'ok': True, 'skip': True,
                 'reason': 'no picked enemy has a tier to move to in this map\'s palette'}] + rows
    return [{**ref, 'field': 'Squad characters (species ladder)', 'ok': True,
             'old': 'as the map defines',
             'new': ', '.join('%s x%d' % kv for kv in sorted(moved.items()))}] + rows


# Species that cannot take a dropship's passenger seats (their jmad lacks the seat's mode):
# a squad the scripts load into a Phantom is not moved to one. Measured on the Phantom
# seat labels: Halo 3 Jackals 26 of 42, Elites 5, Hunters 4, Drones 4; ODST Hunters 24 of
# 54 (Grunts / Jackals / Brutes 48-50). Elsewhere unmeasured: Hunters only.
# Halo 3 holds EVERY script-loaded squad: with only the non-riders held, some promoted
# Phantom passengers still never unloaded in game (user, 2026-10-05). '' matches all.
_TS_NO_RIDE = {'Halo 3': ('',)}
_TS_NO_RIDE_DEFAULT = ('hunter',)


def _ts_units(m, game, scnr_base, lay, ts, moves=None, names=None):
    """Every place a squad names a character, as dicts: kind, char (the palette index the
    entry resolves to -- a location with -1 inherits its squad's / fire-team's), char_at
    (the field to write; None when inherited), weap_at, protected, squad (the squad
    element the entry belongs to). Read entirely BEFORE
    any write. Protected: spawns in a vehicle, or belongs to a squad the scripts load
    into a vehicle when its move would seat a species that cannot ride (_TS_NO_RIDE),
    and every shared array element such an entry reaches."""
    import enemy_count as ec
    no_ride = _TS_NO_RIDE.get(game, _TS_NO_RIDE_DEFAULT)

    def i16(o):
        return struct.unpack_from('<h', m.data, o)[0]
    if game == 'Halo 2':
        bound_idx, bound_names = ec.h2_vehicle_bound(m), set()
    else:
        t = None if game == 'Halo 4' else ec._tree(m, game)
        bound_idx, bound_names = set(), set(ec.h3_script_refs(m, t, game)['bound'])
    units, guarded = [], set()
    soff, sel = lay['squads']
    for si, sq in enumerate(m.follow_all(scnr_base, [soff], [sel], 'all')):
        name = m.data[sq:sq + 0x20].split(bytes(1))[0].decode('latin-1').strip().lower()
        loaded = si in bound_idx or name in bound_names

        def held(c):
            """A script-loaded entry stays only when its move would seat a non-rider."""
            if not loaded:
                return False
            if not moves or c is None or c not in moves or not names:
                return True
            return any(w in (names[moves[c]] or '').lower() for w in no_ride)

        def add(kind, base, spec, parent=None):
            own = i16(base + spec['char'])
            veh = 'veh' in spec and i16(base + spec['veh']) >= 0
            bound = held(own if own >= 0 else parent)
            u = {'kind': kind, 'char': own if own >= 0 else parent,
                 'char_at': base + spec['char'] if own >= 0 else None,
                 'weap_at': tuple(base + w for w in spec['weap']),
                 'protected': bound or veh, 'inherit_weap_at': [], 'squad': sq}
            if u['protected']:
                guarded.add(base + spec['char'])
            units.append(u)
            return u
        if 'squad' in ts:
            top = add('squad', sq, ts['squad'])
            (lo, le), spec = ts['locs']
            for loc in m.follow_all(sq, [lo], [le], 'all'):
                u = add('loc', loc, spec, parent=top['char'])
                if u['char_at'] is None:
                    top['inherit_weap_at'].append(loc + spec['weap'][0])
        if 'fireteams' in ts:
            (fo, fe), fspec = ts['fireteams']
            (lo, le), lspec = ts['ft_locs']
            for ft in m.follow_all(sq, [fo], [fe], 'all'):
                top = add('fireteam', ft, fspec)
                for loc in m.follow_all(ft, [lo], [le], 'all'):
                    u = add('loc', loc, lspec, parent=top['char'])
                    if u['char_at'] is None:
                        top['inherit_weap_at'].append(loc + lspec['weap'][0])
        if 'spawns' in ts:
            (so, se), spec = ts['spawns']
            for sp in m.follow_all(sq, [so], [se], 'all'):
                add('spawn', sp, spec)
            cells, (co, ce, cx), weaps, veh = ts['cells']
            for off, esz in cells:
                for cell in m.follow_all(sq, [off], [esz], 'all'):
                    cveh = i16(cell + veh) >= 0
                    (wo, we, wx), (wo2, we2, wx2) = weaps
                    w1 = [el + wx for el in m.follow_all(cell, [wo], [we], 'all')]
                    w2 = [el + wx2 for el in m.follow_all(cell, [wo2], [we2], 'all')]
                    for ct in m.follow_all(cell, [co], [ce], 'all'):
                        bound = held(i16(ct + cx))
                        u = {'kind': 'cell', 'char': i16(ct + cx), 'char_at': ct + cx,
                             'weap_at': w1, 'weap2_at': w2, 'protected': bound or cveh,
                             'cell': cell, 'own': bound or cveh, 'squad': sq}
                        if u['protected']:
                            guarded.add(ct + cx)
                        units.append(u)
    # a shared element any protected entry reaches stays as it is for everyone
    for u in units:
        if u['char_at'] is None:
            u['protected'] = True               # inherited: moves with its parent
        elif u['char_at'] in guarded:
            u['protected'] = True
    return units


def _ts_unshare_cells(m, ts, units, moves):
    """Give every cell that will move private copies of its Character Type and Initial
    Weapon arrays wherever another cell shares them. A cell reached from a protected
    squad (vehicle, script-loaded) keeps the shared originals; so does any cell the map
    has no slack for (_h3_reserve -> None), which then simply stays as shipped."""
    _cells, (co, ce, _cx), weaps, _veh = ts['cells']
    fields = [(co, ce)] + [(wo, we) for wo, we, _wx in weaps]
    by_cell, refs = {}, {}
    for u in units:
        if u['kind'] == 'cell':
            by_cell.setdefault(u['cell'], []).append(u)
    for cell in by_cell:
        for fo, _fe in fields:
            p = m.u32(cell + fo + 4)
            if p and m.i32(cell + fo) > 0:
                refs.setdefault(p, set()).add(cell)
    copied = 0
    for cell, us in by_cell.items():
        if any(u.get('own') for u in us) or not any(u['char'] in moves for u in us):
            continue
        todo = []
        for fo, fe in fields:
            n, p = m.i32(cell + fo), m.u32(cell + fo + 4)
            if n > 0 and p and len(refs.get(p, ())) > 1:
                todo.append((fo, fe, n, p))
        if not todo:
            continue
        got = _h3_reserve(m, [n * fe for _fo, fe, n, _p in todo])
        if got is None:
            continue
        for (fo, fe, n, p), dst in zip(todo, got):
            src = _block_base(m, cell + fo)
            m.data[dst:dst + n * fe] = m.data[src:src + n * fe]
            struct.pack_into('<I', m.data, cell + fo + 4, m.off2data(dst))
            refs[p].discard(cell)
            copied += 1
    return copied


def _ts_weapon_table(units, names):
    """palette index -> the weapon a unit that became that character gets: the weapon
    that species most often carries in this map's own placements (read before any write).
    Hunters carry their gun in their unit: -1. A species placed nowhere: None -- the
    unit keeps its own weapon (-1 is NO weapon from Halo 2 to ODST; only Reach and Halo 4
    units carry a default, so writing -1 left H2/H3/ODST units unarmed)."""
    return _TsWeapons(units, names)


class _TsWeapons:
    def __init__(self, units, names):
        self.names = names
        self.best = {}
        self.units = units

    def bind(self, m):
        self.salt = level_salt(m)
        tally = {}
        for u in self.units:
            c = u.get('char')
            if c is None or c < 0:
                continue
            ats = u['weap_at'] if u['kind'] == 'cell' else u['weap_at'][:1]
            for a in ats:
                w = struct.unpack_from('<h', m.data, a)[0]
                if w >= 0:
                    tally.setdefault(c, {})
                    tally[c][w] = tally[c].get(w, 0) + 1
        self.best = {c: max(t, key=t.get) for c, t in tally.items()}
        # the species' whole loadout on this map, as (weapon, weight) -- a moved unit
        # draws from it, so promoted Grunts do not all carry the same gun (user test)
        self.dist = {c: sorted(t.items()) for c, t in tally.items()}
        return self

    def __call__(self, c, key=None):
        name = (self.names[c] or '').lower() if 0 <= c < len(self.names) else ''
        if 'hunter' in name:
            return -1
        dist = self.dist.get(c)
        if not dist:
            return None
        if key is None or len(dist) == 1:
            return self.best.get(c)
        # deterministic per entry: the same map patched twice (or by the co-op
        # partner) hands every unit the same weapon
        h = int(hashlib.sha256(('%s|%s|%s' % (self.salt, key, c))
                               .encode()).hexdigest()[:8], 16)
        pick = h % sum(w for _x, w in dist)
        for weap, w in dist:
            if pick < w:
                return weap
            pick -= w
        return dist[-1][0]


def _ts_resident_gate(m, game, names):
    """Reach: allowed(src, dst) -- the target's character and biped tags are
    resident in every Scenario zone set the source's are (Global covers all). Halo 3 and
    ODST pool bits cannot be read reliably, Halo 1/2 load the whole palette: no gate.
    A Reach map whose zone sets cannot be read raises, and _apply_ladder moves no one."""
    # Reach only. Halo 4 keeps residency per DESIGNER zone (Grunts in zones whose pools
    # hold no Jackal tag), so a whole-map check vetoes every move -- yet Grunt -> Jackal
    # spawned fine there in game (user, 2026-10-05). Reach's m20 test is the opposite:
    # every enemy became a Hunter that only 2 of 8 zone sets hold, and nothing spawned.
    if game != 'Halo Reach':
        return None
    import sys as _sys
    _tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprint_toolkit')
    if _tk not in _sys.path:
        _sys.path.insert(0, _tk)
    import reach_pools as rp
    rp.bind(m, game)
    sets = rp.zone_sets(m, rp.zone_base(m))

    def where(ti):
        return set(rp.resident_in(m, sets, ti))
    index = {(t.get('class'), t.get('name')): t.get('index') for t in m.tags
             if isinstance(t, dict)}
    memo = {}

    def sets_of(c):
        if c in memo:
            return memo[c]
        n = names[c] if 0 <= c < len(names) else None
        found = m.find_tags('char', n) if n else []
        tis = [index.get(('char', n))]
        if found:
            u = m.u32(found[0][1] + 0x14 + 0xC)
            un = _tag_name_by_id(m, u) if u != 0xFFFFFFFF else None
            if un:
                tis.append(index.get(('bipd', un)))
        res = None                              # None = everywhere (Global)
        for ti in tis:
            if ti is None:
                continue
            w = where(ti)
            if any(x.startswith('Global') for x in w):
                continue
            w = {x for x in w if x.startswith('Scenario')}
            res = w if res is None else res & w
        memo[c] = res
        return res

    def allowed(src, dst):
        need, have = sets_of(src), sets_of(dst)
        return have is None or (need is not None and need <= have)
    return allowed


# "Famine": weapons dropped by the AI carry half the ammo. Every character's Weapons
# Properties (Halo 1: every actor variant) holds two ranges: Drop Weapon Loaded (fraction
# of a magazine -- and the charge of an energy weapon, which has no separate battery
# field) and Drop Weapon Ammo (reserve rounds; ignored for energy weapons). Both ends of
# both ranges are halved on EVERY char tag, not just ai\generic: Grunts, Jackals and the
# Flood define their own block and would be missed (the Dropped Ammo card's gap). Halo 3
# and ODST ship Ammo 0 = "weapon default", which stays 0 -- there only the magazine
# moves. Allies' drops are halved too, as the real skull does. Two tags can resolve to one
# Weapons Properties element (Grunt + Grunt Major on Halo 3 / ODST, three pairs on Halo 4's
# m020), so a leaf is halved once however many tags reach it. A whole number of rounds
# stops at 1: from Halo 3 on a 0 there means "weapon default", the opposite of the skull.
_FAMINE_FACTOR = 0.5
_FAMINE_FIELDS = ('Drop Weapon Loaded', 'Drop Weapon Loaded Max',
                  'Drop Weapon Ammo', 'Drop Weapon Ammo Max')


def _apply_famine(m, game, registry):
    ref = {'effect': 'Famine'}
    cls = 'actv' if game == 'Halo 1' else 'char'
    plugin = registry.get(cls)
    if plugin is None:
        return [{**ref, 'ok': False, 'reason': 'no %s plugin' % cls}]
    flds = [f for f in (plugin.find(n) for n in _FAMINE_FIELDS) if f]
    if len(flds) != len(_FAMINE_FIELDS):
        return [{**ref, 'ok': False, 'reason': 'drop fields not in the %s plugin' % cls}]
    writes, touched, seen = 0, 0, set()     # seen: byte offsets; tags can share a block
    for _name, base in m.find_tags(cls, '*'):
        hit = False
        for f in flds:
            fmt, _ = hm.TYPE_FMT[f['type']]
            for el in m.follow_all(base, f['block_offsets'], f['block_sizes'], 'all'):
                off = el + f['offset']
                if off in seen:
                    continue
                seen.add(off)
                v = struct.unpack_from(fmt, m.data, off)[0]
                if not v:
                    continue
                nv = v * _FAMINE_FACTOR
                if isinstance(v, int):
                    nv = int(round(nv)) or (1 if v > 0 else -1)
                struct.pack_into(fmt, m.data, off, nv)
                writes += 1
                hit = True
        touched += hit
    if not writes:
        return [{**ref, 'ok': False, 'reason': 'no character defines drop ammo here'}]
    return [{**ref, 'tag': cls + ' *', 'field': 'Drop Weapon Loaded / Ammo (both ends)',
             'ok': True, 'old': 'as the map defines',
             'new': 'x%g on %d tag(s), %d value(s)' % (_FAMINE_FACTOR, touched, writes)}]


# "Active Camo" cards (the Assassins skull, per enemy): the matching characters spawn
# cloaked and stay cloaked. Each generation keeps camo somewhere else:
#   Halo 1  actor variant Flags bit 4 "Active Camouflage" -- how the stealth Elites ship
#           (confirmed on the shipped tags).
#   Halo 2  no character field: camo is per AI ORDER (scnr Orders 0x240/0x7C, Flags +0x24
#           bit 6), how 01b/07a's stealth squads ship. Set on the INITIAL order of every
#           squad that fields the enemy (squad char +0x36 or a starting location's
#           +0x20; Initial Order Index +0x42). Orders are shared, so another species on
#           the same order cloaks too; a script `ai_orders` or an order ending moves the
#           squad to an order without the bit and the camo drops.
#   Halo 3 on  the character's MODEL: hlmt Flags "Active Camo Always On" (bit 0), reached
#           char -> Unit (bipd) -> Model. Per model, so every rank of the species and
#           anyone else wearing that model cloaks; no shipped model sets it -- untested.
#   A SWARM character names a CREATURE in place of a unit (the Infection Form, Halo 2 to
#   ODST: char Creature, "for swarm characters ONLY"; its Unit is null, and so is
#   ai\generic's). The crea tag is an object like the biped and carries its Model at the
#   same offset, so the route is char -> Creature (crea) -> Model. 'Assassins: Infection
#   Form' found no model at all without it and skipped on every Halo 3 Flood level
#   (review U5 part 3, SK5).
#
# SEEN IN GAME (the U5 test session, 2026-12-22 to 25; reports/u5_ingame_tests.md, tests A
# and B):
#   Halo 3  the model flag is a real cloak with the usual shimmer, on a biped and on the
#           Infection Form creature. Halo 3 ships the flag itself, on four hologram models
#           (Cortana twice, Truth's hologram, the gravity throne's); no other game ships it.
#   Halo 2  the ORDER bit is the cloak, shimmer included (Grunt, Brute, Jackal). The model
#           flag ALONE draws nothing at all -- the unit is invisible without a shimmer, and
#           neither a lent camo shader nor the globals' camo look changes that. Both
#           together: the shimmer stays and the cloak outlasts an order change, so the
#           flag stays beside the bit (the user's rule). A squad WITHOUT an initial order
#           would carry the flag alone: it is given a blank order that holds only the bit,
#           which behaves like no order (seen on squads without a zone, 135 of the 153
#           order-less squads of the 13 levels).
#           NOT SEEN YET on a squad with a zone (the other 18; seven of them field a
#           species a skull cloaks: Regret's `ranger`, Delta Halo's two Phantom crews and
#           two turret crews, Oracle's `hl_hologram` and `holo_drone`). Those were left with
#           the flag alone, fully invisible, the user's condition of 2026-12-23 being "if it
#           doesn't interfere with their behavior". The user, 2026-12-29 (review N14): "give
#           them the blank order so they shimmer." They get it too; a look in the game is
#           owed: they must shimmer AND behave as before.
#           A CREATURE gets a visible cloak by neither route (the order bit does not reach
#           it, the flag hides it wholly), so the creature route is not taken in Halo 2 and
#           'Assassins: Infection Form' is not offered there (the user, 2026-12-23).
_CAMO_H1_FLAGS, _CAMO_H1_BIT = 0x0, 4
_CAMO_H2 = {'orders': (0x240, 0x7C), 'flags': 0x24, 'bit': 6, 'squads': (0x160, 0x74),
            'char': 0x36, 'locs': (0x48, 0x64), 'loc_char': 0x20, 'order': 0x42,
            'palette': (0x178, 0x8), 'pal_id': 0x4, 'zone': 0x38}
#: the order an order-less squad of a cloaked species is given: no areas, no style, no
#: forced combat status, no script, no squad to follow -- the Active Camo bit alone
_CAMO_H2_BLANK = 'enhancer_camo'
_CAMO_CHAR_UNIT, _CAMO_CHAR_PARENT = 0x14, 0x4          # H3+ char tagRefs (ident +0xC)
# char Creature tagRef, where the creature route is taken. Halo 2's characters have one
# too (0x14, 8-byte tagRefs), but the flag hides a creature wholly there: not followed.
# Reach and Halo 4 field no creature enemies.
_CAMO_CHAR_CREATURE = {'Halo 3': 0x24, 'Halo 3: ODST': 0x24}
# bipd (object) Model tagRef; the plugin loader keeps no tagRef fields, so by game (MCC
# plugins: Halo4MCC says 0x64 where the plain Halo4 plugin says 0x88).
_CAMO_BIPD_MODEL = {'Halo 2': 0x34, 'Halo 3': 0x34, 'Halo 3: ODST': 0x34, 'Halo Reach': 0x64, 'Halo 4': 0x64}


def _camo_bit_field(plugin, bit_name):
    for f in plugin.fields:
        if not f['block_chain'] and bit_name in (f.get('bits') or {}):
            return f['offset'], f['bits'][bit_name], hm.TYPE_FMT[f['type']][0]
    return None


def _apply_camo(m, game, pattern, registry, label, dry=False):
    """Assassins / Friend Active Camo: the characters matching `pattern` spawn cloaked (the
    per-game routes above). `dry`: the same row, nothing written -- the validator's rule 20
    asks on a read-only map whether the skull would act there at all."""
    ref = {'effect': label, 'field': 'Active camo'}
    if game == 'Halo 1':
        tags = m.find_tags('actv', pattern)
        for _name, base in () if dry else tags:
            f = struct.unpack_from('<I', m.data, base + _CAMO_H1_FLAGS)[0]
            struct.pack_into('<I', m.data, base + _CAMO_H1_FLAGS, f | (1 << _CAMO_H1_BIT))
        if not tags:
            return {**ref, 'ok': True, 'skip': True, 'reason': 'not in this map'}
        return {**ref, 'ok': True, 'old': 'off',
                'new': 'Active Camouflage on %d actor variant(s)' % len(tags)}
    if game == 'Halo 2':
        L = _CAMO_H2
        s = _scnr_base(m)
        want = {p for p, _o in m.find_tags('char', pattern)}
        names = []
        for el in m.follow_all(s, [L['palette'][0]], [L['palette'][1]], 'all'):
            ident = m.u32(el + L['pal_id'])
            names.append(_tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None)
        hit = {i for i, n in enumerate(names) if n in want}
        orders = m.follow_all(s, [L['orders'][0]], [L['orders'][1]], 'all')
        done, squads, fielding, bare = set(), 0, 0, []
        for sq in m.follow_all(s, [L['squads'][0]], [L['squads'][1]], 'all'):
            chars = {struct.unpack_from('<h', m.data, sq + L['char'])[0]}
            chars |= {struct.unpack_from('<h', m.data, loc + L['loc_char'])[0]
                      for loc in m.follow_all(sq, [L['locs'][0]], [L['locs'][1]], 'all')}
            o = struct.unpack_from('<h', m.data, sq + L['order'])[0]
            if not (chars & hit):
                continue
            fielding += 1
            if not 0 <= o < len(orders):
                bare.append(sq)         # no initial order to carry the bit: below
                continue
            squads += 1
            if o in done:
                continue
            done.add(o)
            a = orders[o] + L['flags']
            if not dry:
                struct.pack_into('<I', m.data, a, m.u32(a) | (1 << L['bit']))
        if not fielding:
            # the three ways a level has nobody to cloak read differently (rule 20 of the
            # validator tells a level list that names an enemy no squad fields from a
            # skull that cannot reach the enemy it meets)
            return {**ref, 'ok': True, 'skip': True,
                    'reason': 'no squad of this map fields it' if want else 'not in this map'}
        # ...and the model flag too, as from Halo 3 on: the order bit drops whenever a
        # squad moves to another order (user's H2 test), the model bit would not. No
        # shipped H2 model sets it, so untested -- the order bit stays as the fallback.
        # A squad WITHOUT an initial order has no order bit to take (Sacred Icon's two
        # Brute squads), and under the model flag alone it is invisible without a shimmer
        # (seen in game). It is given a BLANK order that carries only the bit -- one for
        # the whole map, appended to the Orders -- which behaves like no order. EVERY such
        # squad, with a zone or without (the user, 2026-12-29, review N14: "give them the
        # blank order so they shimmer"; until then only a squad without a zone, the shape
        # that had been seen). Written only under the skull: a squad nobody cloaks keeps
        # no order.
        free = list(bare)
        zoned = sum(1 for sq in free
                    if struct.unpack_from('<h', m.data, sq + L['zone'])[0] >= 0)
        blank_note = None
        if free:
            try:
                idx = next((i for i, o in enumerate(orders)
                            if bytes(m.data[o:o + 0x20]).split(bytes(1))[0]
                            == _CAMO_H2_BLANK.encode('latin-1')), None)
                if idx is None and not dry:
                    blank = bytearray(L['orders'][1])
                    blank[:len(_CAMO_H2_BLANK)] = _CAMO_H2_BLANK.encode('latin-1')
                    struct.pack_into('<h', blank, 0x20, -1)             # Style Index: none
                    struct.pack_into('<I', blank, L['flags'], 1 << L['bit'])
                    struct.pack_into('<hh', blank, 0x4C, -1, -1)        # Script, Follow Squad
                    idx = len(orders)
                    m.grow_block(s, L['orders'][0], L['orders'][1], [bytes(blank)])
                if not dry:
                    for sq in free:
                        struct.pack_into('<h', m.data, sq + L['order'], idx)
                blank_note = ('blank camo order for %d squad(s) without an initial order%s'
                              % (len(free), ' (%d of them with a zone)' % zoned if zoned else ''))
            except Exception as e:                  # a map that cannot grow: say so, go on
                blank_note = ('no blank camo order (%s: %s), %d squad(s) without an initial '
                              'order keep the model flag only (invisible, no shimmer)'
                              % (type(e).__name__, e, len(free)))
        h2_orders = '; '.join(x for x in (
            'camo order flag on %d order(s) (%d squad(s))' % (len(done), squads)
            if squads else None, blank_note) if x) or None
    else:
        h2_orders = None
    hp_ = registry.get('hlmt')
    model_at = _CAMO_BIPD_MODEL.get(game)
    flag = _camo_bit_field(hp_, 'active camo always on') if hp_ else None
    if model_at is None or not flag:
        return {**ref, 'ok': False, 'reason': 'hlmt camo flag / bipd Model unknown for ' + game}
    off, bit, fmt = flag
    # tagRef datum offsets: Halo 2 tagRefs are 8 bytes (datum +4), later ones 16 (+0xC)
    unit_id, parent_id, model_id = ((0xC + 4, 0x4 + 4, model_at + 4) if game == 'Halo 2'
                                    else (_CAMO_CHAR_UNIT + 0xC, _CAMO_CHAR_PARENT + 0xC,
                                          model_at + 0xC))

    def unit_of(name, depth=0):
        found = m.find_tags('char', name) if name else []
        if not found or depth > 6:
            return None
        u = m.u32(found[0][1] + unit_id)
        if u != 0xFFFFFFFF:
            return _tag_name_by_id(m, u)
        p = m.u32(found[0][1] + parent_id)
        return unit_of(_tag_name_by_id(m, p), depth + 1) if p != 0xFFFFFFFF else None

    crea_at = _CAMO_CHAR_CREATURE.get(game)
    crea_id = None if crea_at is None else crea_at + (4 if game == 'Halo 2' else 0xC)

    def creature_of(name, depth=0):
        """The crea tag a swarm character (or its parent) names, or None."""
        found = m.find_tags('char', name) if name and crea_id is not None else []
        if not found or depth > 6:
            return None
        c = m.u32(found[0][1] + crea_id)
        if c != 0xFFFFFFFF:
            return _tag_name_by_id(m, c)
        p = m.u32(found[0][1] + parent_id)
        return creature_of(_tag_name_by_id(m, p), depth + 1) if p != 0xFFFFFFFF else None

    models, matched = set(), 0
    for name, _b in m.find_tags('char', pattern):
        matched += 1
        u = unit_of(name)
        fb = m.find_tags('bipd', u) if u else []
        if not fb:
            # no unit anywhere up the parent chain: a swarm character's creature, whose
            # Model tagRef sits at the biped's offset (both are objects)
            c = creature_of(name)
            fb = m.find_tags('crea', c) if c else []
        if not fb:
            continue
        mid = m.u32(fb[0][1] + model_id)
        mn = _tag_name_by_id(m, mid) if mid != 0xFFFFFFFF else None
        fh = m.find_tags('hlmt', mn) if mn else []
        if fh:
            models.add((mn, fh[0][1]))
    for _mn, base in () if dry else models:
        v = struct.unpack_from(fmt, m.data, base + off)[0]
        struct.pack_into(fmt, m.data, base + off, v | (1 << bit))
    hl = ('Active Camo Always On: ' + ', '.join(sorted(_short_name(n) for n, _b in models))
          if models else None)
    if game == 'Halo 2':
        # (every squad that fields it has an order by now, its own or the blank one, so
        # h2_orders is never empty here: the branch above returned for a level without one)
        return {**ref, 'ok': True, 'old': 'off',
                'new': '; '.join(x for x in (h2_orders, hl) if x)}
    if not models:
        return {**ref, 'ok': True, 'skip': True,
                'reason': 'on this map, but no unit or creature model to flag' if matched
                else 'not in this map'}
    return {**ref, 'ok': True, 'old': 'off', 'tag': 'hlmt', 'new': hl}


def _famine_placements(m, game, registry):
    """Famine, second half: halve the ammo of every weapon PLACED on the map (scnr Weapons,
    _MAP_WEAPONS). Run by apply_run just before the tool appends its own marker weapons,
    so those are never touched, and after the card ops, so a Magazine card's new magazine
    is what a "default" placement is halved from. A placement's Rounds Left / Loaded of 0
    means "the weapon's default" (Halo 3 010 and Halo 4 m020 ship every placement at 0),
    so a 0 becomes half the default (Magazines[0] Rounds Total Initial, and the loaded
    magazine capped by it) and nothing is ever written as 0 -- 0 would mean full again.
    Battery weapons (no magazine) carry no charge field in a placement: left alone."""
    lay = _MAP_WEAPONS.get(game)
    ref = {'effect': 'Famine', 'field': 'Placed weapons: Rounds Left / Loaded'}
    plug = registry.get('weap')
    scnr = _scnr_base(m)
    if not lay or plug is None or scnr is None:
        return [{**ref, 'ok': False, 'reason': 'placements not readable in ' + game}]
    poff, pel = lay['palette']
    pal = []
    for el in m.follow_all(scnr, [poff], [pel], 'all'):
        ident = m.u32(el + lay['pal_id_at'])
        name = _tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None
        found = m.find_tags('weap', name) if name else []
        pal.append(found[0][1] if found else None)
    mags = {}

    def magazine(wb):
        if wb not in mags:
            try:
                ti = m.read_tag_field(wb, 'Rounds Total Initial', plug, block='Magazines', index=0)
                lm = m.read_tag_field(wb, 'Rounds Loaded Maximum', plug, block='Magazines', index=0)
            except Exception:
                ti = lm = None
            mags[wb] = (int(ti or 0), int(lm or 0))
        return mags[wb]
    woff, wel = lay['weapons']
    halved = skipped = 0
    for el in m.follow_all(scnr, [woff], [wel], 'all'):
        pi = struct.unpack_from('<h', m.data, el + lay['palette_index'])[0]
        wb = pal[pi] if 0 <= pi < len(pal) else None
        if wb is None:
            continue
        total, loaded_max = magazine(wb)
        if not total and not loaded_max:
            skipped += 1                       # battery weapon: no ammo in a placement
            continue
        left = struct.unpack_from('<h', m.data, el + lay['rounds_left'])[0]
        loaded = struct.unpack_from('<h', m.data, el + lay['rounds_loaded'])[0]
        left = left if left > 0 else total
        loaded = loaded if loaded > 0 else min(loaded_max or total, total or loaded_max)
        struct.pack_into('<h', m.data, el + lay['rounds_left'], max(1, left // 2))
        struct.pack_into('<h', m.data, el + lay['rounds_loaded'], max(1, loaded // 2))
        halved += 1
    if not halved:
        return [{**ref, 'ok': True, 'skip': True, 'reason': 'no magazine weapon placed here'}]
    return [{**ref, 'ok': True, 'tag': 'scnr', 'old': 'as placed (0 = weapon default)',
             'new': 'halved on %d placement(s)%s' % (
                 halved, ', %d battery weapon(s) left' % skipped if skipped else '')}]


# Bugfix: Halo 2's Fuel Rod splash group typo (Options -> Patching -> Bugfixes).
# flak_explosion's General Damage (jpt! 0x50) is the string 'explosion_largw', which no
# damage-table row carries, so the splash ignores armour. Pointed at the string id of
# 'explosion_large' (taken from the same weapon's flak_impact, which spells it right).
# Any other jpt! carrying the typo is fixed with it (03a: only flak_explosion).
_H2_JPT_GENERAL = 0x50
_H2_FLAK = ('objects' + chr(92) + 'weapons' + chr(92) + 'support_high' + chr(92) +
            'flak_cannon' + chr(92) + 'damage_effects' + chr(92))


def _fix_h2_fuel_rod_group(m, game):
    ref = {'effect': 'Bugfix: Fuel Rod splash', 'field': 'General Damage group'}
    if str(game).strip() != 'Halo 2':
        return []
    good = None
    for _n, b in m.find_tags('jpt!', _H2_FLAK + 'flak_impact'):
        sid = m.u32(b + _H2_JPT_GENERAL)
        if m.resolve_stringid(sid) == 'explosion_large':
            good = sid
    if good is None:
        return [{**ref, 'ok': True, 'skip': True,
                 'reason': "no Fuel Rod (or its 'explosion_large' id) on this map"}]
    fixed = []
    for name, b in m.find_tags('jpt!', '*'):
        if m.resolve_stringid(m.u32(b + _H2_JPT_GENERAL)) == 'explosion_largw':
            struct.pack_into('<I', m.data, b + _H2_JPT_GENERAL, good)
            fixed.append(str(name).rsplit(chr(92), 1)[-1])
    if not fixed:
        return [{**ref, 'ok': True, 'skip': True, 'reason': 'typo not present on this map'}]
    return [{**ref, 'ok': True, 'tag': 'jpt!', 'old': 'explosion_largw (no row: x1 vs all)',
             'new': 'explosion_large on ' + ', '.join(fixed)}]



# Bugfix: Halo 4 Reclaimer's dead needle grenades (Options -> Patching -> Bugfixes).
# m40_invasion places two `storm_needle_grenade` pickups (equipment #62 / #63, by the
# Forerunner weapon racks) whose eqip is NOT in globals\grenade_list -- the list the player
# picks grenades up by -- so they can never be picked up (in game 2026-11-16: re-pointed at
# the frag entry they turned into ordinary pickable frags). Of the eight campaign maps,
# only Reclaimer places them. The fix re-points every placement of a grenade-named pickup
# the grenade list lacks at the Pulse Grenade entry of the same Equipment Palette.
_H4_PULSE_EQIP = ('objects' + chr(92) + 'weapons' + chr(92) + 'grenade' + chr(92) +
                  'storm_energy_drain_grenade' + chr(92) + 'storm_energy_drain_grenade')


def _fix_h4_dead_grenades(m, game):
    ref = {'effect': 'Bugfix: dead needle grenades', 'field': 'Equipment palette index'}
    if str(game).strip() != 'Halo 4':
        return []
    listed = set()
    for _n, t in m.find_tags('gggl', 'globals' + chr(92) + 'grenade_list'):
        for e in m.follow_all(t, [0x0], [120], 'all'):        # Grenades (MP / PvE eqip)
            for off in _GRENADE_EQUIPMENT_REF['Halo 4']:
                nm = _tag_name_by_id(m, m.u32(e + off + 0xC))
                if isinstance(nm, str):
                    listed.add(nm.lower())
    E = _MAP_EQUIPMENT['Halo 4']
    sb = _scnr_base(m)
    po, pe = E['palette']
    pb = _block_base(m, sb + po)
    names = [(_tag_name_by_id(m, m.u32(pb + i * pe + E['pal_id_at'])) or '')
             for i in range(max(0, m.i32(sb + po)))] if pb else []
    dead = {i for i, n in enumerate(names)
            if n and 'grenade' in n.lower().rsplit(chr(92), 1)[-1] and n.lower() not in listed}
    if not dead:
        return [{**ref, 'ok': True, 'skip': True, 'reason': 'no dead grenade pickups on this map'}]
    pulse = next((i for i, n in enumerate(names) if n.lower() == _H4_PULSE_EQIP), None)
    if pulse is None or _H4_PULSE_EQIP not in listed:
        return [{**ref, 'ok': False,
                 'reason': 'dead grenade pickups placed, but no Pulse Grenade in the palette'}]
    io_, ie = E['items']
    ib = _block_base(m, sb + io_)
    fixed = []
    for i in range(max(0, m.i32(sb + io_))):
        e = ib + i * ie
        t = struct.unpack_from('<h', m.data, e + E['palette_index'])[0]
        if t in dead:
            struct.pack_into('<h', m.data, e + E['palette_index'], pulse)
            fixed.append((i, names[t].rsplit(chr(92), 1)[-1]))
    if not fixed:
        return [{**ref, 'ok': True, 'skip': True, 'reason': 'no dead grenade pickups on this map'}]
    return [{**ref, 'ok': True, 'tag': 'scnr',
             'old': ', '.join('#%d %s' % f for f in fixed) + ' (not in the grenade list)',
             'new': 'Pulse Grenade (%d placement%s)' % (len(fixed), '' if len(fixed) == 1 else 's')}]


# Inverted Stable Grenades (Halo 1 / 2): a `placed` flag op writes the scnr Equipment
# PLACEMENTS of one pickup, not a tag field. Measured in game: stock, placed grenade
# pickups never chain and dropped ones do; with the placement's "does accelerate (moves
# due to explosions)" bit on, placed ones chain too (Halo 1 a30 2026-11-06, Halo 2 01b
# 2026-11-08). Every shipped placement has it off. Halo 3 on has no placed/dropped split
# (everything chains stock), so there is nothing for the op to do there.
#: (offset of the placement's Equipment/Misc Flags, struct format, {flag name: bit})
_PLACED_EQUIP_FLAGS = {
    'Halo 1': (34, '<H', {'does accelerate': 2}),
    'Halo 2': (52, '<I', {'does accelerate': 2}),
}


def _apply_placed_flag(m, game, path, flag, on, base):
    g = str(game).strip()
    spec, E = _PLACED_EQUIP_FLAGS.get(g), _MAP_EQUIPMENT.get(g)
    bit = spec[2].get(str(flag).strip().lower()) if spec else None
    if spec is None or E is None or bit is None:
        return [{**base, 'ok': True, 'skip': True,
                 'reason': 'no placement flag %r in %s' % (flag, g)}]
    at, fmt = spec[0], spec[1]
    sb = _scnr_base(m)
    po, pe = E['palette']
    pb = _block_base(m, sb + po)
    want = str(path).lower()
    pal = {i for i in range(max(0, m.i32(sb + po)))
           if (_tag_name_by_id(m, m.u32(pb + i * pe + E['pal_id_at'])) or '').lower() == want}
    io_, ie = E['items']
    ib = _block_base(m, sb + io_)
    hit = changed = 0
    for i in range(max(0, m.i32(sb + io_)) if pal else 0):
        e = ib + i * ie
        if struct.unpack_from('<h', m.data, e + E['palette_index'])[0] not in pal:
            continue
        hit += 1
        cur = struct.unpack_from(fmt, m.data, e + at)[0]
        new = (cur | (1 << bit)) if on else (cur & ~(1 << bit))
        if new != cur:
            struct.pack_into(fmt, m.data, e + at, new)
            changed += 1
    state = '%s %s' % (flag, 'on' if on else 'off')
    row = {**base, 'field': 'placement flags', 'tag': 'scnr placements of ' + str(path)}
    if not hit:
        return [{**row, 'ok': True, 'skip': True, 'reason': 'not placed on this map'}]
    if not changed:
        return [{**row, 'ok': True, 'skip': True, 'reason': 'already %s (%d placements)' % (state, hit)}]
    return [{**row, 'ok': True, 'old': '%d placed' % hit,
             'new': '%s (%d placements)' % (state, changed)}]


# The Halo 2 SAW port's bullet (saw_bullet, built from the cut gpmg's h_turret_ap_bullet)
# kept the turret's General Damage group 'bullet_vehicle'. Every other SAW (the Halo 3,
# ODST, Reach and Halo 4 ones) fires 'bullet_slow', the Assault Rifle's group -- so the
# port is pointed there on every Halo 2 patch (the string id is taken from a jpt! that
# already names it). Not an option: the port is ours, not Bungie's data.
_H2_SAW_BULLET = ('objects' + chr(92) + 'weapons' + chr(92) + 'rifle' + chr(92) + 'saw' +
                  chr(92) + 'damage_effects' + chr(92) + 'saw_bullet')


def _fix_h2_saw_group(m, game):
    ref = {'effect': 'SAW port', 'field': 'General Damage group'}
    if str(game).strip() != 'Halo 2':
        return []
    saw = [b for _n, b in m.find_tags('jpt!', _H2_SAW_BULLET)]
    if not saw:
        return []                                  # no SAW port on this map
    good = None
    for _n, b in m.find_tags('jpt!', '*'):
        if m.resolve_stringid(m.u32(b + _H2_JPT_GENERAL)) == 'bullet_slow':
            good = m.u32(b + _H2_JPT_GENERAL)
            break
    if good is None:
        return [{**ref, 'ok': False, 'reason': "no 'bullet_slow' id on this map"}]
    old = m.resolve_stringid(m.u32(saw[0] + _H2_JPT_GENERAL))
    if old == 'bullet_slow':
        return [{**ref, 'ok': True, 'skip': True, 'reason': 'already bullet_slow'}]
    for b in saw:
        struct.pack_into('<I', m.data, b + _H2_JPT_GENERAL, good)
    return [{**ref, 'ok': True, 'tag': 'jpt!', 'old': str(old), 'new': 'bullet_slow (as the AR)'}]

# Brute equipment loadout: char 'Equipment Definitions' (H3), elem 0x24 —
# Equipment tagRef @0x0 (ident at +0xC), Flags @0x10, Relative Drop Chance @0x14.
_EQUIP_DEFS = {'Halo 3': {'block': 0x1B0, 'elem': 0x24, 'id_at': 0xC, 'chance': 0x14},
               # ODST moved the block (0x1B0 -> 0x1D4) and kept the element, so the
               # within-element offsets carry over. Its Brutes really do carry the
               # Halo 3 equipment: a Tayari Plaza brute_captain drops a Bubble Shield
               # at chance 1.0 with no patching at all.
               'Halo 3: ODST': {'block': 0x1D4, 'elem': 0x24, 'id_at': 0xC,
                                'chance': 0x14}}
# Only Brutes carry equipment at all, so that's the whole search space.
_EQUIP_CARRIER_TAG = 'objects' + chr(92) + 'characters' + chr(92) + 'brute' + chr(92) + '*'


# scnr equipment placements + palette, per game (mirrors _MAP_WEAPONS). Equipment
# cards are Halo 3 only today, but the other two are laid out the same way.
_MAP_EQUIPMENT = {
    'Halo 1': {'items': (0x258, 0x28), 'palette': (0x264, 0x30), 'pal_id_at': 0xC,
               'palette_index': 0x0},
    'Halo 2': {'items': (0x80, 0x38), 'palette': (0x88, 0x28), 'pal_id_at': 0x4,
               'palette_index': 0x0},
    'Halo 3': {'items': (0xFC, 0x8C), 'palette': (0x108, 0x10), 'pal_id_at': 0xC,
               'palette_index': 0x0},
    # ODST's scenario blocks all shifted; entry sizes are unchanged. Note its levels
    # stock only health packs, ammo and grenades in the equipment palette, so a swap
    # to a Halo 3 piece still reports "not in this level's palette" — correctly.
    'Halo 3: ODST': {'items': (0x118, 0x8C), 'palette': (0x124, 0x10), 'pal_id_at': 0xC,
                     'palette_index': 0x0},
    # Reach: Equipment 0x144 (entry 0xB4), palette 0x150. Verified the same way as the
    # weapons row -- every palette entry resolves to an eqip tag, and the palettes read
    # like the levels do: m30 carries health_pack, active_camouflage, hologram and jet
    # pack, m50 sprint/jet pack/armor lock/drop shield. This is what the armour
    # abilities need in order to be PLACED rather than only tuned.
    'Halo Reach': {'items': (0x144, 0xB4), 'palette': (0x150, 0x10), 'pal_id_at': 0xC,
                   'palette_index': 0x0},
    # Halo 4: Equipment 0x198 (entry 0x154), palette 0x1A4. Off Halo4MCC/scnr.xml and
    # checked on all eight campaign maps: every palette entry resolves to an eqip tag
    # and every placement's Type byte reads 3 (equipment). Without this row Map
    # Presence and starting equipment reported "scnr/layout unavailable" on Halo 4.
    'Halo 4': {'items': (0x198, 0x154), 'palette': (0x1A4, 0x10), 'pal_id_at': 0xC,
               'palette_index': 0x0},
}


def _equipment_swap_slots(m, game):
    """The equipment placements a Map Presence swap may TAKE, as indices: the ones that
    spawn (_swap_eligible) without the named markers, which are the players' own
    positions (reach_protected_slots). ONE list for the swap and for the number the
    patch window shows before it (review FB8), so the two cannot differ.

    Counting the markers made ONI Alpha Site read as '2 placements' when both were its
    markers -- the level has no equipment placement that spawns on its own."""
    lay = _MAP_EQUIPMENT.get(str(game).strip())
    scnr_base = _scnr_base(m)
    if not lay or scnr_base is None:
        return []
    ioff, ies = lay['items']
    N = m.i32(scnr_base + ioff)
    if N <= 0:
        return []
    ibase = _block_base(m, scnr_base + ioff)
    _prot = reach_protected_slots(m, game, block='equipment')
    return [i for i in _swap_eligible(m, ibase, ies, N, game) if i not in _prot]


def map_equipment_placement_count(m, game):
    """How many equipment placements an equipment Map Presence share is taken of: the
    ones the swap may take (_equipment_swap_slots), NOT every placement of the level.
    The patch window shows it before the patch; the result row names the same number
    ('N spawning placements'). 0 if the game has no known layout."""
    return len(_equipment_swap_slots(m, game))


def _append_equipment_palette(m, lay, scnr_base, datums):
    """Append entries to the scenario Equipment Palette; returns {datum: index}.

    Only the palette is relocated — swapping rewrites existing placements' indices,
    so the placement block itself does not grow. Same mechanism
    _apply_spawn_equipment uses: an H3-derived map stores block pointers as
    realVA>>2 resolved through the partition table, so a grown block has to move
    into partition slack rather than being extended in place.

    Needed for ODST, where NO Halo 3 equipment is in any level's palette even
    though every level carries the tags.
    """
    poff, pes = lay['palette']
    pc = max(0, m.i32(scnr_base + poff))
    pbase = _block_base(m, scnr_base + poff)
    if not pbase or not datums:
        return {}
    got = _h3_reserve(m, [(pc + len(datums)) * pes])
    if got is None:
        return None
    pdest = got[0]
    m.data[pdest:pdest + pc * pes] = m.data[pbase:pbase + pc * pes]
    tmpl = m.data[pbase:pbase + pes]                # an eqip tagRef, for the group id
    out = {}
    for j, datum in enumerate(datums):
        off = pdest + (pc + j) * pes
        m.data[off:off + pes] = tmpl
        struct.pack_into('<I', m.data, off + lay['pal_id_at'], datum)
        out[datum] = pc + j
    struct.pack_into('<i', m.data, scnr_base + poff, pc + len(datums))
    struct.pack_into('<I', m.data, scnr_base + poff + 4, m.off2data(pdest))
    return out


def _weigh_rates(swaps):
    """Map Presence rates that add up to MORE than 100% become weights (user,
    2026-10-02): at 100% every placement is already replaced, so past that point the
    cards only compete for the same placements -- 150% and 50% share them 3:1 rather
    than the first card taking everything and the rest being trimmed away."""
    live = {t: float(r) for t, r in (swaps or {}).items() if r and float(r) > 0}
    total = sum(live.values())
    if total > 1.0:
        live = {t: r / total for t, r in live.items()}
    return live


def _apply_equipment_swaps(m, game, swaps):
    """Replace a share of the level's EQUIPMENT placements, scattered evenly.
    `swaps` = {eqip-tag: rate 0..1}. Same idea as _apply_weapon_swaps, minus the
    ammo bookkeeping — equipment placements carry no rounds."""
    swaps = _weigh_rates(swaps)
    out = []
    lay = _MAP_EQUIPMENT.get(str(game).strip())
    scnr_base = _scnr_base(m)
    if not lay or scnr_base is None:
        return [{'effect': 'map equipment', 'ok': False, 'reason': 'scnr/layout unavailable'}]
    ioff, ies = lay['items']
    poff, pes = lay['palette']
    N = m.i32(scnr_base + ioff)
    if N <= 0:
        return [{'effect': 'map equipment', 'ok': False,
                 'reason': 'no equipment placements in this level'}]
    ibase = _block_base(m, scnr_base + ioff)
    pbase = _block_base(m, scnr_base + poff)
    pcount = m.i32(scnr_base + poff)
    pal = {i: _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
           for i in range(pcount)}

    # Pieces the level never stocks: ODST places NO Halo 3 equipment at all, so
    # without this every ODST swap would report "not in this level's palette" and do
    # nothing — even though the tags are all there and placing one works. H3-derived
    # maps only (see _apply_weapon_swaps): Halo 1 and Halo 2 fall to the SAFETY NET row.
    want = {}
    for tag, rate in ((swaps or {}).items() if hasattr(m, 'off2data') else ()):
        if not rate or rate <= 0:
            continue
        _, name = hm.split_tag(tag)
        name = _concrete_tag(m, 'eqip', name, pal.values()) or name
        if any(n == name for n in pal.values()):
            continue
        datum = _h3_tag_datum(m, 'eqip', name)
        if datum is not None:
            want.setdefault(datum, name)
    if want:
        added = _append_equipment_palette(m, lay, scnr_base, list(want))
        if added is None:
            out.append({'effect': 'map equipment', 'ok': False,
                        'reason': 'no free run to grow the equipment palette'})
        else:
            for datum, idx in added.items():
                pal[idx] = want[datum]
                out.append({'effect': 'map equipment',
                            'field': want[datum].rsplit(chr(92), 1)[-1], 'ok': True,
                            'old': 'not in this level', 'new': 'added to the palette'})

    # Only placements a swap may TAKE (the patch window counts the same list)
    elig = _equipment_swap_slots(m, game)
    NE = len(elig)
    assign = []
    for tag, rate in (swaps or {}).items():
        if not rate or rate <= 0:
            continue
        _, name = hm.split_tag(tag)
        name = _concrete_tag(m, 'eqip', name, pal.values()) or name
        short = name.rsplit(chr(92), 1)[-1]
        pi = next((i for i, n in pal.items() if n == name), None)
        if pi is None:                       # SAFETY NET: still not resolvable
            out.append({'effect': 'map equipment', 'field': short, 'ok': False,
                        'reason': "equipment not in this level's palette"})
            continue
        # at least ONE per pick (user, 2026-12-10): a share of a level with only 2-3
        # placements rounded to 0, so the pick placed nothing (Bubble Shield on ONI
        # Alpha Site, 2026-11-28 run)
        c = max(1, int(round(rate * NE))) if NE > 0 else 0
        if c <= 0:
            out.append({'effect': 'map equipment', 'field': short, 'ok': True,
                        'skip': True,
                        'reason': 'no placement on this level it could take'})
            continue
        assign.append((pi, c, short))

    while sum(a[1] for a in assign) > NE and assign:
        j = max(range(len(assign)), key=lambda k: assign[k][1])
        pi, c, s = assign[j]
        assign[j] = (pi, c - 1, s)

    # In Halo 3 a placement only renders where the swapped-in model streams, so confine
    # each piece to placements in a BSP where vanilla already puts it. H1/H2 have no
    # such per-zone streaming, so they spread across every slot as before.
    if str(game).strip() in THIRD_GEN_GAMES:
        slot_masks = [struct.unpack_from('<H', m.data, ibase + i * ies + _EQ_ATTACH)[0]
                      for i in elig]
        _spawning = set(_swap_eligible(m, ibase, ies, N, game))
        slots = _spread_slots_bsp(NE, slot_masks,
                                  [(a[0], a[1], _h3_stream_mask(m, ioff, ies, a[0], _spawning))
                                   for a in assign])
    else:
        slots = _spread_slots(NE, [(a[0], a[1]) for a in assign])
    slots = {elig[k]: v for k, v in slots.items()}
    # Same rule as the weapon swap: a MARKER is the player's own equipment position
    # and must not be scattered over. Without this the starting-equipment pass and the
    # replacement pass fight, and replacement wins because it runs second.
    for _pi in list(reach_protected_slots(m, game, block='equipment')):
        slots.pop(_pi, None)
    names = {a[0]: a[2] for a in assign}
    done = {}
    for slot, pi in slots.items():
        struct.pack_into('<h', m.data, ibase + slot * ies + lay['palette_index'], pi)
        done[pi] = done.get(pi, 0) + 1
    for pi, n in done.items():
        out.append({'effect': 'map equipment', 'field': names[pi], 'ok': True,
                    'tag': 'scnr', 'old': f'{NE} spawning placements',
                    'new': f'{n} swapped in'})
    for pi, c, short in assign:                  # streaming left a piece nowhere to go
        if pi not in done:
            out.append({'effect': 'map equipment', 'field': short, 'ok': True, 'skip': True,
                        'reason': 'no free placement in a BSP where it streams'})
    return out


def equipment_drop_chances(m, game, eq_path):
    """[(brute short name, chance)] for one piece of equipment — the vanilla display
    for a drop-chance row, so the relative weights are visible before editing."""
    lay = _EQUIP_DEFS.get(str(game).strip())
    if not lay:
        return []
    out = []
    for name, base in m.find_tags('char', _EQUIP_CARRIER_TAG):
        for el in m.follow_all(base, [lay['block']], [lay['elem']], 'all'):
            rid = struct.unpack_from('<I', m.data, el + lay['id_at'])[0]
            if rid == 0xFFFFFFFF:
                continue
            nm = _tag_name_by_id(m, rid)
            if isinstance(nm, str) and nm == eq_path:
                out.append((name.rsplit(chr(92), 1)[-1],
                            round(struct.unpack_from('<f', m.data, el + lay['chance'])[0], 3)))
    return out


def _apply_equipment_drop(m, game, eq_path, oper, val):
    """Scale how often Brutes drop one piece of equipment.

    Relative Drop Chance is a WEIGHT within each character's own equipment list, not
    a probability — a Brute picks among its entries in proportion. So raising one
    entry shifts that Brute's odds toward it rather than guaranteeing a drop, and
    entries sitting at 0 stay at 0 under a multiply (they're deliberately disabled).
    """
    lay = _EQUIP_DEFS.get(str(game).strip())
    if not lay:
        return [{'effect': 'equipment drop', 'ok': False,
                 'reason': f'not supported in {game}'}]
    short = eq_path.rsplit(chr(92), 1)[-1]
    tags = m.find_tags('char', _EQUIP_CARRIER_TAG)
    if not tags:
        return [{'effect': 'equipment drop', 'field': short, 'ok': False,
                 'reason': 'no Brutes in this map'}]
    hits, changed = 0, 0
    for name, base in tags:
        for el in m.follow_all(base, [lay['block']], [lay['elem']], 'all'):
            rid = struct.unpack_from('<I', m.data, el + lay['id_at'])[0]
            if rid == 0xFFFFFFFF:
                continue
            nm = _tag_name_by_id(m, rid)
            if not isinstance(nm, str) or nm != eq_path:
                continue
            hits += 1
            old = struct.unpack_from('<f', m.data, el + lay['chance'])[0]
            new = max(0.0, hm.OP_FUNCS[oper](old, val))
            if abs(new - old) > 1e-9:
                struct.pack_into('<f', m.data, el + lay['chance'], new)
                changed += 1
    if not hits:
        return [{'effect': 'equipment drop', 'field': short, 'ok': False,
                 'reason': 'no Brute on this map carries it'}]
    return [{'effect': 'equipment drop', 'field': short, 'ok': True,
             'skip': changed == 0, 'tag': 'char brute*',
             'old': f'{hits} carrier entr{"y" if hits == 1 else "ies"}',
             'new': (f'{changed} changed' if changed
                     else 'all entries were 0 (equipment disabled on those Brutes)')}]


def _cstr_at(m, off, limit=0x20):
    return bytes(m.data[off:off + limit]).split(b'\0')[0].decode('latin1', 'replace')


# scnr weapon-placement + palette layout per game (Weapons list, Weapon Palette).
_MAP_WEAPONS = {
    'Halo 1': {'weapons': (0x270, 0x5C), 'palette': (0x27C, 0x30), 'pal_id_at': 0xC,
               'palette_index': 0x0, 'rounds_left': 0x48, 'rounds_loaded': 0x4A},
    'Halo 2': {'weapons': (0x90, 0x54), 'palette': (0x98, 0x28), 'pal_id_at': 0x4,
               'palette_index': 0x0, 'rounds_left': 0x4C, 'rounds_loaded': 0x4E},
    # Halo 3 was missing entirely, so map weapon swapping silently did nothing there
    # — the placement block just resolved to 0 entries. Palette elements are 16-byte
    # tagRefs (ident at +0xC) like the rest of H3.
    'Halo 3': {'weapons': (0x114, 0xA8), 'palette': (0x120, 0x10), 'pal_id_at': 0xC,
               'palette_index': 0x0, 'rounds_left': 0x6C, 'rounds_loaded': 0x6E},
    # ODST moved the scenario blocks (Weapons 0x114 -> 0x130, palette 0x120 -> 0x13C)
    # while keeping the same entry sizes, so the within-entry offsets carry over.
    'Halo 3: ODST': {'weapons': (0x130, 0xA8), 'palette': (0x13C, 0x10), 'pal_id_at': 0xC,
                     'palette_index': 0x0, 'rounds_left': 0x6C, 'rounds_loaded': 0x6E},
    # Reach grows the placement entry to 0xD0 and moves the rounds fields with it.
    # Read off its scnr plugin and verified on m10/m20/m30/m35/m50/m70: every palette
    # entry resolves to a weap tag and no placement's palette index falls outside the
    # palette. Without this row, map weapon replacement silently did nothing in Reach.
    'Halo Reach': {'weapons': (0x15C, 0xD0), 'palette': (0x168, 0x10), 'pal_id_at': 0xC,
                   'palette_index': 0x0, 'rounds_left': 0x70, 'rounds_loaded': 0x72},
    # Halo 4 grows the entry again, to 0x170, and the rounds follow it to 0xB4/0xB6.
    # Every Type byte on the eight campaign maps reads 2 (weapon), and every palette
    # entry resolves to a weap tag.
    'Halo 4': {'weapons': (0x1B0, 0x170), 'palette': (0x1BC, 0x10), 'pal_id_at': 0xC,
               'palette_index': 0x0, 'rounds_left': 0xB4, 'rounds_loaded': 0xB6},
}

# ODST's Auto Magnum / Silenced SMG / red Plasma Rifle and the base weapons they
# stand in for. The bases are in the weapon palette but never placed and never
# carried -- and on the PREPARED maps the plain magnum/smg/plasma_rifle are real,
# resident tags, which is what makes pointing something at them actually work.
_ODST_VARIANT_TAGS = {
    'Auto Magnum': (r'objects\weapons\pistol\automag\automag',
                    r'objects\weapons\pistol\magnum\magnum'),
    # both SMGs live under rifle\, not smg\ -- verified against the shipped maps
    'Silenced SMG': (r'objects\weapons\rifle\smg_silenced\smg_silenced',
                     r'objects\weapons\rifle\smg\smg'),
    # ODST's only obtainable plasma rifle is the red tag (Halo 2's Brute Plasma
    # Rifle). Only downgraded when the run models it as that separate upgrade --
    # otherwise the red tag simply IS the Plasma Rifle and must stay put.
    'Brute Plasma Rifle': (r'objects\weapons\rifle\plasma_rifle_red\plasma_rifle_red',
                           r'objects\weapons\rifle\plasma_rifle\plasma_rifle'),
}

# Where an ODST scenario names a weapon, beyond the placement list:
#   Squads (0x3B8, 0x6C) -> cell blocks (0x54 / 0x60, 0x84 elements) -> the cell's
#   Initial Weapon / Initial Secondary blocks (0x20 / 0x2C), whose 0x10 elements
#   carry an int16 index into the SAME Weapon Palette at +0xC.
# Confirmed by distribution rather than assumed: across h100's 2719 cell entries the
# index histogram is exactly ODST's Covenant loadout mix (plasma pistol, needler,
# carbine, red plasma rifle, spiker, flak cannon) with nothing implausible in it.
_ODST_SQUADS = (0x3B8, 0x6C)
_ODST_CELL_BLOCKS = ((0x54, 0x84), (0x60, 0x84))
_ODST_CELL_WEAPONS = (0x20, 0x2C)
_ODST_CELL_IDX_AT = 0xC


# Halo 3 zone tag + scenario layout for the start-residency test (the same reading as
# sprint_toolkit/h3_map_audit.py's START check, which shows all nine rebuilt maps carry
# every Halo 3 weapon from the start).
_H3_ZONE_DESIGNER_SETS, _H3_ZONE_GLOBAL_SET, _H3_ZONE_SET_ELEM = 0x70, 0x7C, 0x78
_H3_ZONE_SET_NAME, _H3_ZONE_REQ_POOL, _H3_ZONE_OPT_POOL = 0x44, 0x54, 0x60
_H3_SCNR_DESIGNER_ZONES = (0x6E4, 0xBC)
_H3_SCNR_ZONE_SETS = (0x58, 0x28)
_H3_ZS_LOADED_DZ = 0x10
# per game: (designer zones, zone sets) in the scenario; ODST's from the ODSTMCC plugin
_START_ZONE_SCNR = {'Halo 3': (_H3_SCNR_DESIGNER_ZONES, _H3_SCNR_ZONE_SETS),
                    'Halo 3: ODST': ((0x724, 0xC8), (0x74, 0x28))}


def map_start_weapons(m, game, paths):
    """Which of `paths` (weap tag paths) this level can hand a player from its start.

    Halo 1 and Halo 2 load everything their cache file holds, so a weapon whose tag is
    in the map can be placed or given (Halo 2: a palette entry alone is enough). Halo 3
    streams by zone set: the tag (and a render model in its folder) must be in the zone
    tag's GLOBAL set, or in the dz_enhancer designer zone with every zone set loading
    it -- the rebuilt maps' arrangement. A Halo 3 map without a live dz_enhancer has not
    been rebuilt: None, so the caller keeps the level's own list (a stock Halo 3 map can
    hold a weapon it still refuses to spawn -- the 010 Shotgun, halo3-weapon-residency).
    Returns a set of the given paths, lower case."""
    game = str(game).strip()
    if game in ('Halo 1', 'Halo 2'):
        return {p.lower() for p in paths if m.find_tags('weap', p)}
    if game != 'Halo 3':
        return None
    return map_start_resident(m, game, 'weap', paths)


def map_start_resident(m, game, cls, paths):
    """Halo 3 / ODST: which of `paths` (tags of class `cls`) are loaded from the level
    start on a map REBUILT with dz_enhancer -- the tag and a render model in its folder in
    the zone tag's GLOBAL set, or in dz_enhancer with every zone set loading it. None for
    a map without a live dz_enhancer (or another game). Returns a set, lower case."""
    game = str(game).strip()
    if game not in _START_ZONE_SCNR:
        return None
    dz_lay, zs_lay = _START_ZONE_SCNR[game]
    rows = {}
    for t in m.tags:
        if t.get('name'):
            rows.setdefault((t.get('class'), str(t['name']).lower()), t.get('index'))
    scnr = _scnr_base(m)
    zb = next((t['base'] for t in m.tags if t.get('class') == 'zone'), None)
    if scnr is None or zb is None:
        return None
    # dz_enhancer: which designer zone it is, and does every zone set load it?
    off, es = dz_lay
    base, n = _block_base(m, scnr + off), max(0, m.i32(scnr + off))
    names = []
    for i in range(n) if base else []:
        try:
            names.append(m.resolve_stringid(m.u32(base + i * es)))
        except Exception:
            names.append(None)
    if 'dz_enhancer' not in names:
        return None
    dz = names.index('dz_enhancer')
    off, es = zs_lay
    base, n = _block_base(m, scnr + off), max(0, m.i32(scnr + off))
    if not base or not n or any(not (m.u32(base + i * es + _H3_ZS_LOADED_DZ) >> dz & 1)
                                for i in range(n)):
        return None

    def pool(elem, po):
        cnt, b = m.i32(elem + po), _block_base(m, elem + po)
        return [m.u32(b + i * 4) for i in range(cnt)] if (b and cnt > 0) else []

    sets = []                                   # (required, optional) of GLOBAL + dz
    for blk, want in ((_H3_ZONE_DESIGNER_SETS, 'dz_enhancer'), (_H3_ZONE_GLOBAL_SET, None)):
        b, cnt = _block_base(m, zb + blk), max(0, m.i32(zb + blk))
        for i in range(cnt) if b else []:
            e = b + i * _H3_ZONE_SET_ELEM
            if want is not None:
                try:
                    if m.resolve_stringid(m.u32(e + _H3_ZONE_SET_NAME)) != want:
                        continue
                except Exception:
                    continue
            sets.append((pool(e, _H3_ZONE_REQ_POOL), pool(e, _H3_ZONE_OPT_POOL)))
            break

    def resident(row):                          # required OR optional bit, either set
        if row is None:
            return False
        w, b = divmod(row, 32)
        return any(w < len(p) and (p[w] >> b) & 1 for pair in sets for p in pair)
    out = set()
    for p in paths:
        lp = p.lower()
        if not resident(rows.get((cls, lp))):
            continue
        folder = lp.rsplit(chr(92), 1)[0] + chr(92)
        models = [r for (c, nm), r in rows.items() if c == 'mode' and nm.startswith(folder)]
        if models and not any(resident(r) for r in models):
            continue
        out.add(lp)
    return out


ODST_WEAP_FIRST_PERSON = 0x40C      # block; a player weapon has an fp model here


def odst_player_weapons(m):
    """Every weapon in the map a player can hold, by tag basename.

    The test is structural: a player weapon has a first-person model in its `First
    Person` block, which is exactly what separates the real weapons from turrets and
    vehicle guns. Derived per map because levels differ in what they carry -- a fixed
    list built from one level would silently miss whatever another level is short of.

    Lives here rather than in prepare_map so the preparation tool and the enhancer's
    offer pool cannot drift apart on what "this level supports" means.
    """
    out = set()
    for t in m.tags:
        if t.get('class') != 'weap' or not t.get('name'):
            continue
        base = t['base']
        blk = _block_base(m, base + ODST_WEAP_FIRST_PERSON)
        if not blk or m.i32(base + ODST_WEAP_FIRST_PERSON) <= 0:
            continue
        if m.u32(blk + 0xC) == 0xFFFFFFFF:              # no fp model = not holdable
            continue
        out.add(str(t['name']).rsplit(chr(92), 1)[-1])
    return sorted(out)


def _odst_squad_weapon_slots(m, scnr):
    """File offsets of every int16 weapon-palette index an AI squad cell holds."""
    soff, sel = _ODST_SQUADS
    sn, sbase = m.i32(scnr + soff), _block_base(m, scnr + soff)
    for i in range(max(0, sn)) if sbase else []:
        se = sbase + i * sel
        for coff, cel in _ODST_CELL_BLOCKS:
            cn, cbase = m.i32(se + coff), _block_base(m, se + coff)
            for c in range(max(0, cn)) if cbase else []:
                ce = cbase + c * cel
                for foff in _ODST_CELL_WEAPONS:
                    fn, fbase = m.i32(ce + foff), _block_base(m, ce + foff)
                    for k in range(max(0, fn)) if fbase else []:
                        yield fbase + k * 0x10 + _ODST_CELL_IDX_AT


def apply_odst_downgrade(m, keep=()):
    """Rewrite ODST's upgraded variants to their base weapon, map-wide.

    ODST hands out the upgraded sidearm, SMG and plasma rifle everywhere, which makes
    an upgrade CARD for them meaningless -- the map grants it anyway. With this on the
    map only stocks the base weapon until a player actually drafts the upgrade, so the
    card is what grants it.

    Placements alone are not enough, and that is why this used to be a silent no-op:
    ODST barely places these at all (sc150 places none of the three). They reach the
    player through AI loadouts -- what you pick up off a corpse -- and through the
    starting profiles. All three sites are rewritten here.

    `keep` names the variants a player has drafted; those are left alone entirely.
    """
    lay = _MAP_WEAPONS['Halo 3: ODST']
    scnr = _scnr_base(m)
    if scnr is None:
        return [{'effect': 'ODST base weapons', 'ok': False, 'reason': 'no scenario tag'}]
    poff, pel = lay['palette']
    names, idents = [], []
    for el in m.follow_all(scnr, [poff], [pel], 'all'):
        ident = struct.unpack_from('<I', m.data, el + lay['pal_id_at'])[0]
        names.append(_tag_name_by_id(m, ident) if ident != 0xFFFFFFFF else None)
        idents.append(ident)

    swaps, by_ident = {}, {}
    for label, (variant, base) in _ODST_VARIANT_TAGS.items():
        if label in keep:
            continue
        try:
            vi, bi = names.index(variant), names.index(base)
        except ValueError:
            continue                      # this level stocks neither, nothing to do
        swaps[vi] = (bi, label)
        by_ident[idents[vi]] = (idents[bi], label)
    if not swaps:
        return []

    counts = {}

    def _bump(label, site):
        counts.setdefault(label, {}).setdefault(site, 0)
        counts[label][site] += 1

    def _rewrite_index(off, site):
        idx = struct.unpack_from('<h', m.data, off)[0]
        if idx in swaps:
            bi, label = swaps[idx]
            struct.pack_into('<h', m.data, off, bi)
            _bump(label, site)

    woff, wel = lay['weapons']
    for pl in m.follow_all(scnr, [woff], [wel], 'all'):
        _rewrite_index(pl + lay['palette_index'], 'placed')
    for off in _odst_squad_weapon_slots(m, scnr):
        _rewrite_index(off, 'carried')

    # Starting profiles name the weapon by tagRef, not by palette index. The run's own
    # starting-weapon picks are written before this runs; they can only collide by
    # naming a variant, and a variant the run picked is a variant a player drafted, so
    # `keep` has already excluded it.
    slots = _STARTING_SLOTS['Halo 3: ODST']
    pbase, pcount = _block_base(m, scnr + 0x274), m.i32(scnr + 0x274)
    for i in range(max(0, pcount)) if pbase else []:
        pe = pbase + i * 0x58
        for slot in ('primary', 'secondary'):
            ro = pe + slots[slot]['ref'] + slots['id_at']
            hit = by_ident.get(struct.unpack_from('<I', m.data, ro)[0])
            if hit:
                struct.pack_into('<I', m.data, ro, hit[0])
                _bump(hit[1], 'start')
    if not counts:
        return []
    return [{'effect': 'ODST base weapons', 'ok': True, 'tag': 'scnr',
             'field': 'placements / AI loadouts / starting profiles',
             'old': 'upgraded variant',
             'new': '; '.join('%s -> base (%s)' % (l, ', '.join(
                 '%d %s' % (n, s) for s, n in sorted(sites.items())))
                 for l, sites in sorted(counts.items()))}]


def _tag_name_by_id(m, rid):
    row = rid & 0xFFFF
    if hasattr(m, 'tag'):                                   # H2
        t = m.tag(row)
        return t['name'] if t else None
    b = m.tag_array_off + row * 32                          # H1
    try:
        return m._cstr((m.u32(b + 0x10) - m.magic) & 0xFFFFFFFF)
    except Exception:
        return None


def _block_base(m, off):
    """File offset of a tagblock's element array. Each generation resolves its
    pointer differently: H1 subtracts the map magic, H2 exposes p2o(), and H3 stores
    realVA>>2 which data2off() unpacks."""
    ptr = m.u32(off + 4)
    if hasattr(m, 'data2off'):                       # Halo 3
        return m.data2off(ptr)
    if hasattr(m, 'p2o'):                            # Halo 2
        return m.p2o(ptr)
    return (ptr - m.magic) & 0xFFFFFFFF              # Halo 1


# --- Halo 3 starting equipment -------------------------------------------------
# H3 has no "Starting Equipment" profile field (Reach added one; in H3 that offset is
# the Editor Folder Index). What it can do is PLACE equipment, and an item placed where
# the player starts is walked into as the level loads. That place is the player's
# ENHANCER MARKER, in every game (review N4; the user, 2026-12-29: "Markers are the way
# to go."); until then this file also placed on a Player Starting Location, or at a
# hand-picked spot near one.
#
# A placement only appears if ALL of these hold:
#   Can Attach To BSP Flags @0x50 includes the BSP that loads there,
#   Placement Flags @0x4 has Not Automatically / Never Placed clear,
#   Editor Folder Index @0x42 is -1, or the scenario script's object_destroy_folder
#     calls delete it wherever it is,
#   Position @0x8 is exact — placed equipment never settles under gravity.
_EQ_PALETTE, _EQ_NAME, _EQ_FLAGS, _EQ_POS = 0x0, 0x2, 0x4, 0x8
_EQ_NODES, _EQ_UID, _EQ_FOLDER, _EQ_ATTACH, _EQ_GAMEFLAGS = 0x24, 0x38, 0x42, 0x50, 0x5C
_PLACE_NOT_AUTO, _PLACE_NEVER = 1 << 0, 1 << 3
# Bit 8, and the same in every third-generation scnr. Without it an object is spawned
# FALLING rather than set down, so it tumbles, sinks into the floor, or ends up out of
# reach -- which reads exactly like a spawn that never happened. Anything this file
# appends should carry it.
_PLACE_AT_REST = 1 << 8
_H3_PLACE_AT_REST = 1 << 5      # Halo 3's own bit (its bit 8 is Startup)
# scnr Weapons block maximum. A Halo 3 map takes placements past it and loads, but on
# Cortana (142, two orders) only Sentinel Beam, Assault Rifle, Plasma Cannon and Missile
# Pod appeared, wherever they sat. Unknown why; the block stays within the limit.
_H3_MAX_WEAPON_PLACEMENTS = 128

# REACH MOVES THESE, and using Halo 3's offsets on a Reach element is why starting
# equipment placed nothing in game on nine of the ten Reach maps while every result
# row said ok=True. Read off each game's scnr plugin:
#
#            UID   OriginBSP  Type  BSPPolicy  Folder  ZoneFlags  MPFlags  esz
#   Halo 3   0x38  0x3C       0x3E  0x40       0x42    --         --       0x8C
#   ODST     0x38  0x3C       0x3E  0x40       0x42    0x32       0x63     0x8C
#   Reach    0x3C  0x40       0x42  0x33       0x44    0x34       --       0xB4
#
# The fatal one is Folder: Halo 3 keeps Editor Folder Index at 0x42 and Reach keeps
# **Type** there, so writing the -1 that makes a placement immune to
# object_destroy_folder set Reach's object Type to 0xFFFF -- an invalid type the
# engine will not spawn. The UID and zone-mask writes landed on the wrong fields too
# (0x38 is Reach's Light Airprobe Name), and Reach dropped Multiplayer Flags entirely,
# so that write had no legitimate target at all.
#
# Halo 3 and ODST keep the values they have always used: their starting equipment is
# shipped and confirmed in game, so this only adds a Reach row.
_EQ_OFFSETS = {
    # `attach` is Can Attach To BSP Flags -- the same gate Halo 3 keeps at 0x50, which
    # Reach moved to 0x54. Pointing it at Reach's Zone Set Flags (0x34) instead was
    # wrong twice over: the BSP-attach mask was never written, so the appended object
    # kept the TEMPLATE's mask and could not attach to the BSP it was standing in, and
    # a zone mask got written where none was wanted. Zone Set Flags is now its own
    # entry, written 0 = unrestricted.
    'Halo Reach': {'uid': 0x3C, 'folder': 0x44, 'attach': 0x54, 'gameflags': None,
                   'never_bit': 6, 'type': 0x42, 'zone': 0x34},
    # Halo 4 moves everything again (entry 0x154 equipment / 0x170 weapons, shared
    # object part identical in both) and WIDENS the two masks to 32 bits. That is not
    # academic: a level has 17-30 BSPs, and on m80_delta every one of the 97 weapon
    # and equipment placements attaches to a BSP above 15. A 16-bit write there would
    # silently drop the high half of the mask, and an object that cannot attach to
    # the BSP it stands in never spawns.
    #
    # Type is an enum8 with `Source` beside it at 0x73 (1 on every placement), so the
    # 16-bit read Reach gets away with would see 0x0103 -- `type_fmt` reads the byte.
    # The shared object part also carries blocks earlier games do not: script
    # enable/disable lists, a References block and Command Links. An appended copy
    # must not inherit its template's, so those are emptied (`clear_blocks`), and so
    # is any parent the template was attached to.
    'Halo 4': {'uid': 0x6C, 'folder': 0x78, 'attach': 0x88, 'gameflags': None,
               'never_bit': 6, 'type': 0x72, 'zone': 0x5C,
               'mask_fmt': '<I', 'type_fmt': '<b', 'parent': 0x7E,
               'clear_blocks': (0x38, 0x44, 0x50, 0x90)},
}
_EQ_DEFAULT_OFFSETS = {'uid': _EQ_UID, 'folder': _EQ_FOLDER, 'attach': _EQ_ATTACH,
                       'gameflags': _EQ_GAMEFLAGS, 'never_bit': 3, 'type': 0x3E,
                       'zone': None}


def _eq_offsets(game):
    return _EQ_OFFSETS.get(str(game).strip(), _EQ_DEFAULT_OFFSETS)


def _mask_get(m, e, game, which='attach'):
    """A placement's BSP-attach (or zone-set) mask, read at its real width."""
    eqo = _eq_offsets(game)
    return struct.unpack_from(eqo.get('mask_fmt', '<H'), m.data, e + eqo[which])[0]


def _mask_put(m, e, game, value, which='attach'):
    eqo = _eq_offsets(game)
    fmt = eqo.get('mask_fmt', '<H')
    struct.pack_into(fmt, m.data, e + eqo[which],
                     value & (0xFFFFFFFF if fmt == '<I' else 0xFFFF))


def _placement_type(m, e, game):
    """A placement's object Type, or None where the game's offset is unknown."""
    eqo = _eq_offsets(game)
    if eqo.get('type') is None:
        return None
    return struct.unpack_from(eqo.get('type_fmt', '<h'), m.data, e + eqo['type'])[0]


def _scrub_appended(m, e, game):
    """Empty what an appended placement must not inherit from its template (Halo 4:
    script lists, References, Command Links, parent). A no-op in the earlier games."""
    eqo = _eq_offsets(game)
    for b in eqo.get('clear_blocks', ()):
        struct.pack_into('<iI', m.data, e + b, 0, 0)
    if eqo.get('parent') is not None:
        struct.pack_into('<h', m.data, e + eqo['parent'], -1)


# ODST's Player Starting Locations block moved and grew, and it has NO BSP Index --
# where Halo 3 has one at 0x14, ODST has an Insertion Point Index, matching the
# cell/insertion-point structure its scenario uses throughout. Reading 0x14 as a BSP
# index there would silently produce a nonsense mask, so ODST reports BSP -1 and the
# callers treat that as "no BSP gating known".
_SPAWNS_BY_GAME = {
    # The field at 0x14 is a BSP Index in Halo 3 and an INSERTION POINT INDEX in ODST
    # — same offset, unrelated meaning, which is why ODST's 'bsp' is None. ODST's is
    # read separately by odst_player_starts() below.
    'Halo 3': {'block': (0x24C, 0x18), 'bsp': 0x14},
    'Halo 3: ODST': {'block': (0x280, 0x1C), 'bsp': None, 'insertion': 0x14},
    # Reach follows ODST rather than Halo 3: its Player Starting Locations block
    # (scnr 0x274, entry 0x1C) declares an Insertion Point Index at 0x14, not a BSP
    # Index, so 'bsp' is None here for the same reason it is for ODST -- reading that
    # field as a BSP would build a nonsense visibility mask.
    'Halo Reach': {'block': (0x274, 0x1C), 'bsp': None, 'insertion': 0x14},
    # Halo 4: scnr 0x31C, entry 0x24 -- two nav-mesh ints and a Facing sit before the
    # Insertion Point Index, which lands at 0x1C. No BSP index, as in ODST and Reach.
    'Halo 4': {'block': (0x31C, 0x24), 'bsp': None, 'insertion': 0x1C},
}


def h3_player_spawns(m, game='Halo 3'):
    """The level's Player Starting Locations as [(position, bsp_index), ...].

    Deliberately index-based, NOT filtered by Campaign Player Type: every H3 map has
    exactly four, but seven maps label them {chief, dervish, 4, 4} while Tsavo
    Highway, Floodgate and Cortana label all four as type 0. Matching on type would
    silently place nothing for player 2 on those levels. Index 0 is the solo spawn.

    No placer of this file reads these any more: the enhancer markers are the only drop
    points (review N4). Two kit tools do (reach_place.py, weapon_availability.py), and
    odst_player_starts below serves ODST's shared drops beside the markers."""
    lay = _SPAWNS_BY_GAME.get(str(game).strip(), _SPAWNS_BY_GAME['Halo 3'])
    boff, esize = lay['block']
    bsp_at = lay['bsp']
    scnr_base = _scnr_base(m)
    if scnr_base is None:
        return []
    base = _block_base(m, scnr_base + boff)
    if not base:
        return []
    out = []
    for i in range(max(0, m.i32(scnr_base + boff))):
        e = base + i * esize
        bsp = (struct.unpack_from('<h', m.data, e + bsp_at)[0]
               if bsp_at is not None else -1)
        out.append((struct.unpack_from('<fff', m.data, e), bsp))
    return out


#: ODST's mission start. Every ODST map — all nine, measured on the shipped .bak
#: baselines — declares exactly FOUR Player Starting Locations at insertion point 0,
#: and they are the four co-op players' starts, in player order, sitting 0.5 to 4
#: units apart. Every other insertion index is a mid-mission revert point: the places
#: the game moves you to as the mission progresses, which is why they outnumber the
#: starts so heavily (Data Hive has 26 of them, ONI Alpha Site 38).
ODST_START_INSERTION = 0


def odst_player_starts(m, game='Halo 3: ODST'):
    """Player Starting Locations grouped by insertion point.

    {insertion index: [(position, bsp_index), ... one per player, in player order]}.

    This is the level's own answer to "where does each player begin", which the
    equipment placer used to have to guess at by clustering every location on the map
    together — a guess that could not tell a start from a checkpoint, and merged the
    four co-op slots of one place into a single point.

    `bsp_index` is always -1: ODST locations carry an insertion index where Halo 3
    carries a BSP index, so callers derive the BSP from the position the same way the
    curated anchors do. Returned as (pos, bsp) pairs anyway, so the result drops
    straight into everything already written against h3_player_spawns.
    """
    lay = _SPAWNS_BY_GAME.get(str(game).strip())
    if not lay or lay.get('insertion') is None:
        return {}
    boff, esize = lay['block']
    iat = lay['insertion']
    scnr_base = _scnr_base(m)
    if scnr_base is None:
        return {}
    base = _block_base(m, scnr_base + boff)
    if not base:
        return {}
    out = {}
    for i in range(max(0, m.i32(scnr_base + boff))):
        e = base + i * esize
        ip = struct.unpack_from('<h', m.data, e + iat)[0]
        out.setdefault(ip, []).append((struct.unpack_from('<fff', m.data, e), -1))
    return out


# scnr script data, shared with sprint_toolkit/h3_script_dump.py: Script Expressions
# 0x4DC (0x18 elements), and the script string blob behind the dataRef at 0x418.
_SCRIPT_EXPRS = (0x4DC, 0x18)
_SCRIPT_STRINGS = 0x418
_CUTSCENE_FLAGS = (0x468, 0x1C)
_TELEPORT_FLAG_RE = re.compile(r'^fl_(\w+?)_teleport_(\d+)$')


_CAMPAIGN_METAGAME_ODST = (0x76C, 0x1C)      # ODSTMCC scnr; +0x10 Survival block (0x8)


def odst_survival_insertions(m):
    """The insertion points ODST's scenario marks as FIREFIGHT ones: Campaign Metagame
    -> Survival -> Insertion Index (ODSTMCC plugin). Every level's non-zero insertion
    points are these (Mombasa Streets' 7 and 8 too); sc150 has none."""
    scnr = _scnr_base(m)
    if scnr is None:
        return set()
    off, es = _CAMPAIGN_METAGAME_ODST
    base = _block_base(m, scnr + off)
    out = set()
    for i in range(max(0, min(8, m.i32(scnr + off)))) if base else []:
        e = base + i * es
        sb = _block_base(m, e + 0x10)
        for j in range(max(0, min(64, m.i32(e + 0x10)))) if sb else []:
            out.add(struct.unpack_from('<h', m.data, sb + j * 8)[0])
    return out


def _odst_teleport_points(m):
    """Where the HUB actually puts the player, read from its own scripts.

    Mombasa Streets does not start the player at a Player Starting Location for most of
    its entry points: `h100_reentry_cinematic` TELEPORTS them to cutscene flags named
    `fl_<scene>_teleport_<player>` depending on which mission they came back from. The
    scenario's starting locations only cover the very first entry and the two Firefight
    insertion points, so equipment placed on those left six of the eight level-select
    start points bare.

    Returns one averaged position per scene -- the four per-player flags of a set sit
    within ~3 units of each other, so a single drop reaches any of them.
    """
    scnr = _scnr_base(m)
    if scnr is None:
        return []
    n_expr = max(0, m.i32(scnr + _SCRIPT_EXPRS[0]))
    ebase = _block_base(m, scnr + _SCRIPT_EXPRS[0])
    soff = m.u32(scnr + _SCRIPT_STRINGS + 0xC)
    sbase = m.data2off(soff) if (soff and hasattr(m, 'data2off')) else None
    ssize = max(0, m.i32(scnr + _SCRIPT_STRINGS))
    nf = max(0, m.i32(scnr + _CUTSCENE_FLAGS[0]))
    fbase = _block_base(m, scnr + _CUTSCENE_FLAGS[0])
    if not (ebase and sbase and fbase):
        return []

    def _string_at(off):
        if not (0 <= off < ssize):
            return None
        end = m.data.find(b'\0', sbase + off, sbase + ssize)
        if end < 0:
            return None
        return bytes(m.data[sbase + off:end]).decode('latin1', 'replace')

    by_scene = {}
    for i in range(n_expr):
        e = ebase + i * _SCRIPT_EXPRS[1]
        s = _string_at(struct.unpack_from('<I', m.data, e + 0xC)[0])
        if not s:
            continue
        hit = _TELEPORT_FLAG_RE.match(s)
        if not hit:
            continue
        fi = struct.unpack_from('<I', m.data, e + 0x10)[0] & 0xFFFF
        if 0 <= fi < nf:
            by_scene.setdefault(hit.group(1), {})[fi] = struct.unpack_from(
                '<fff', m.data, fbase + fi * _CUTSCENE_FLAGS[1] + 0x4)
    out = []
    for scene in sorted(by_scene):
        pts = list(by_scene[scene].values())
        out.append((tuple(sum(c) / len(pts) for c in zip(*pts)), -1))
    return out


# --- room for a grown block ---------------------------------------------------------------
#
# A third-generation cache stores every block pointer as an address resolved through the
# partition table, so a block can only live where a partition maps it: appending at EOF is
# unusable, and a block that grows has to MOVE into bytes the game does not use. The only
# such bytes are the padding at the END of each data partition (header entries 1, 2, 3 and
# 5; partition sizes are multiples of 0x10000, so each ends in up to 64 KiB of fill).
#
# THE RULE (review U8, item E1; measured 2026-12-25 on baselines of Halo 3, ODST, Reach and
# Halo 4 by two checkers each, in memory):
#   * Space comes ONLY from those ends. No zero run INSIDE a partition is ever used,
#     whatever its length: every interior run of 4 KB or more that was looked at lies in
#     live data -- the zone tag's per-zone-set pools (a 0 means "not loaded here"), entries
#     of the sound gestalt, unused slots of a resource definition, compiled shader data
#     (Kizingo Boulevard 51 of 51, Tsavo Highway 17 of 17, ONI Sword Base 1 of 1; Dawn
#     1,912 of 1,915, Midnight 2,078 of 2,081). Until 2026-12-26 this helper took the FIRST
#     zero run of request + 16 bytes (in Halo 4: of 4 KB or more), and nearly every block
#     the patcher grew was written into such fields (Kizingo Boulevard, heaviest patch: 249
#     of 250 regions; Midnight: one Zoom on the Concussion Rifle set thousands of tag bits
#     in five zone sets). It also left the nine ODST baselines of 2026-12-17 with their
#     Weapon Palette inside a live sound array (sprint_toolkit/odst_prepare_baselines.py).
#   * An end is free only BEHIND THE END of the partition's last structure, which a walk of
#     the tags finds (map_structure.tails): the zero run itself begins up to 20 bytes
#     INSIDE that structure. _SLACK_MARGIN bytes stay untouched behind it and in front of
#     the partition's end.
#   * The ends are measured ONCE per map object, at the first request and so before any
#     grown block is written: an end measured again after a block went into it reads as
#     gone. Nothing but this helper's callers writes there.
#   * Space is handed out from a partition's END downwards, so the bytes next to the last
#     structure go last.
#   * The end behind the tag index header (partition 1) is used LAST, only for a request
#     no other end holds: that header's true length is not settled. It cannot be left
#     out: on both Reach levels measured the ordinary lists do not fit without it. Among
#     the other ends, the smallest that holds the request -- the large ones are kept for
#     the large one-run requests (the placement blocks, the player's armour rows).
#   * ONE bookkeeping: every region handed out is entered in m._h3_reserved, find_slack's
#     included, and the free part of an end is derived from that list.
#   * What the ends do not hold is REFUSED (None) -- never taken from anywhere else. The
#     caller says so in its rows, and slack_rows() adds one row for the whole patch.
#
# A map that is LOADED with grown blocks already at its ends (a patch that does not start
# from the baseline, a tool run twice on one file) finds next to nothing there: the old
# blocks are then the last structures. That is safe, and it is why a BASELINE must never
# carry a grown block: every later patch would find that end short.
#
# NOT settled by any map data, only by a boot: that the game accepts a block at the very
# end of a partition, behind the index header, or in partitions 2 and 3 at all. Until this
# rule most blocks went to partition 1's interior, so those ends have little boot history
# (an element at an end - 0x40 is confirmed in game on Reach, see find_slack).


def _slack_tails(m):
    """[map_structure.Tail] of the map: measured on first use, kept on the map object.
    Empty when the map cannot be walked (not a partition-table cache, no plugin folder):
    every request is then refused and m._slack_error says why."""
    tails = getattr(m, '_slack_tails', None)
    if tails is None:
        tails, why = [], None
        try:
            tails = map_structure.tails(m, plugins=getattr(m, '_plugins_root', None))
        except Exception as e:
            why = '%s: %s' % (type(e).__name__, e)
        try:
            m._slack_tails, m._slack_error = tails, why
        except AttributeError:
            pass
    return tails


def _tail_free_top(m, t, taken):
    """Where the free part of tail `t` ends now: below every region of `taken` that lies
    in it. Its free part is [t.lo, the answer)."""
    top = t.hi
    for a, b in taken:
        if a < top and b > t.lo and a < t.hi:
            top = a
    top &= ~15
    if top > t.lo:
        # Every byte of the free part is still zero -- unless something wrote into the
        # tail without asking. Then stay below what it wrote rather than hand it out.
        blob = bytes(m.data[t.lo:top])
        zeros = len(blob) - len(blob.lstrip(bytes(1)))
        if zeros < len(blob):
            top = (t.lo + zeros) & ~15
    return max(top, t.lo)


_SLACK_OWN = frozenset(('_slack_caller', '_note_refusal', '_h3_place', '_h3_reserve',
                        '_h3_free_run', '_h3_reserve_most', 'probe', 'find_slack',
                        'insert_block_element'))


def _slack_caller():
    """'module.function' of whoever asked for the space, for the refusal row."""
    f = sys._getframe(1)
    while f is not None:
        if not (f.f_globals.get('__name__') == __name__ and f.f_code.co_name in _SLACK_OWN):
            return '%s.%s' % (f.f_globals.get('__name__') or '?', f.f_code.co_name)
        f = f.f_back
    return '?'


def _note_refusal(m, sizes, total, cut=None):
    """Remember a request the map had no room for (slack_rows reports them). `cut` =
    (elements that fitted, elements wanted) for a request _h3_reserve_most shortened."""
    ref = getattr(m, '_h3_refused', None)
    if ref is None:
        ref = []
        try:
            m._h3_refused = ref
        except AttributeError:
            return
    ref.append({'who': _slack_caller(), 'sizes': list(sizes), 'bytes': total, 'cut': cut})


def _h3_place(m, sizes, note):
    sizes = list(sizes)
    if not sizes:
        return []
    total = 0
    for sz in sizes:
        total = ((total + 15) & ~15) + sz
    # Regions handed out earlier on this map: the one record of what is taken. Created at
    # the FIRST request, granted or refused, so "no such list" means nobody ever asked
    # (sprint_toolkit/odst_prepare_baselines.py holds a level back on that).
    taken = getattr(m, '_h3_reserved', None)
    if taken is None:
        taken = []
        try:
            m._h3_reserved = taken
        except AttributeError:
            pass
    best = None
    for t in _slack_tails(m):
        if not t.ok:
            continue
        top = _tail_free_top(m, t, taken)
        base = (top - total) & ~15
        if base < t.lo:
            continue
        # the end behind the tag index last; else the smallest free end that holds it
        key = (bool(t.index), top - t.lo, t.part)
        if best is None or key < best[0]:
            best = (key, base)
    offs = []
    if best is not None:
        cur = best[1]
        for sz in sizes:
            cur = (cur + 15) & ~15
            # The full round trip, not just "is there a pointer": every caller writes
            # m.off2data(offset) straight into a reflexive, and a pointer that does not
            # map back would be stored as a plausible address that resolves somewhere
            # else (ReachMap.off2data once returned a wrapped u32 for such an address).
            d = m.off2data(cur)
            if d is None or m.data2off(d) != cur:
                offs = None
                break
            offs.append(cur)
            cur += sz
    if not offs:
        if note:
            _note_refusal(m, sizes, total)
        return None
    taken.extend((o, o + s) for o, s in zip(offs, sizes))
    return offs


def _h3_reserve(m, sizes):
    """Reserve one 16-byte-aligned region per entry in `sizes`, all at the END of ONE data
    partition, each mapping back to a tag pointer. Returns the list of file offsets, or
    None when no end holds them all -- the caller must then say so and write nothing.

    The regions are zero bytes and are entered in m._h3_reserved. Where the space comes
    from, and why from nowhere else: the comment block above."""
    return _h3_place(m, sizes, True)


def _h3_free_run(m, need):
    """Single-region convenience wrapper over _h3_reserve."""
    got = _h3_reserve(m, [need])
    return got[0] if got else None


def _h3_reserve_most(m, head, unit, n, extra=()):
    """(k, offsets): reserve one run holding a block of `head` + k * `unit` bytes, plus
    the fixed `extra` regions, for the LARGEST k <= n that fits. (0, None) when not even
    one element fits.

    The placers used to ask for everything at once and place NOTHING when it did not
    fit: on Halo 4's Infinity and Shutdown a long weapon list (58 new placements) found
    no run, while 32 would have fitted (marker_placement_audit, 2026-11-27). A caller
    orders its plan most-important first and keeps the first k.

    Fits are monotonic (k fitting means k-1 fits in the same end), so this bisects.
    _h3_place records every SUCCESS in m._h3_reserved, and the free space is derived from
    that list: a probe that succeeds is released again by taking its entries back off,
    and only the final reservation stays taken."""
    regions = 1 + len(extra)
    extra = list(extra)

    def probe(k, keep):
        got = _h3_place(m, [head + k * unit] + extra, False)
        if got is not None and not keep:
            taken = getattr(m, '_h3_reserved', None)
            if taken is not None and len(taken) >= regions:
                del taken[-regions:]
        return got

    def wanted(k):
        total = 0
        for sz in [head + k * unit] + extra:
            total = ((total + 15) & ~15) + sz
        return total

    got = probe(n, True)
    if got is not None:
        return n, got
    if n <= 1 or probe(1, False) is None:
        _note_refusal(m, [head + n * unit] + extra, wanted(n), (0, n))
        return 0, None
    lo, hi = 1, n - 1                   # lo fits; find the largest that does
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if probe(mid, False) is not None:
            lo = mid
        else:
            hi = mid - 1
    got = probe(lo, True)
    if got is None:
        _note_refusal(m, [head + n * unit] + extra, wanted(n), (0, n))
        return 0, None
    _note_refusal(m, [head + n * unit] + extra, wanted(n) - wanted(lo), (lo, n))
    return lo, got


# who asked, in the words of the results dialog (anything else is named by its function)
_SLACK_WHO = {
    'halo_patch._ts_unshare_cells': 'private copies of shared squad cells (Thunderstorm / Downpour)',
    'halo_patch._append_equipment_palette': 'the equipment palette',
    'halo_patch._apply_spawn_weapons_h3': 'placed starting weapons',
    'halo_patch._apply_spawn_weapons': 'placed starting weapons',
    'halo_patch._apply_spawn_equipment': 'placed starting equipment / grenades',
    'halo_patch._h4_ground_fx': 'the ability ground glow',
    'halo_patch._h3_copy_scope': 'a scope overlay (Zoom UI)',
    'halo_patch._h4_scope_commit': 'a scope overlay (Zoom UI)',
    'halo_patch._unshare_chain': 'a private copy of shared HUD data',
    'halo_patch._unshare_top_block': 'a private copy of a shared block',
    'halo_patch._apply_init_defaults': 'a block seeded for a card',
    'player_armour.apply': 'the player\'s own armour rows',
    'enemy_colors._append_perms': 'enemy colours',
    'hunter_drop._grow': 'the Hunter fuel rod drop',
}


def slack_rows(m):
    """One failed row for the whole patch when a block could not be grown because the
    map's free space ran out (or could not be measured), naming who went without. []
    when every request was served. The callers' own rows say what each refusal cost."""
    ref = getattr(m, '_h3_refused', None)
    if not ref:
        return []
    who = {}
    for r in ref:
        label = _SLACK_WHO.get(r['who'])
        if label is None:
            label = 'Armed cards' if r['who'].startswith('h3_enemy_weapons.') else r['who']
        who[label] = who.get(label, 0) + 1
    names = ', '.join('%s%s' % (k, ' (x%d)' % c if c > 1 else '') for k, c in who.items())
    err = getattr(m, '_slack_error', None)
    tails = getattr(m, '_slack_tails', None) or []
    if err or not tails:
        return [{'effect': 'free space', 'ok': False,
                 'reason': 'the free space of this map could not be measured (%s), so no '
                           'block was grown. Went without: %s' % (err or 'no data partition', names)}]
    taken = getattr(m, '_h3_reserved', None) or ()
    usable = sum(t.usable for t in tails)
    left = sum(_tail_free_top(m, t, taken) - t.lo for t in tails if t.ok)
    # t.why of an end that is only too short is neutral wording (map_structure.Tail.short,
    # review R4a FA12): it used to read "this map was patched before" here as well.
    bad = ['partition %d (%s)' % (t.part, t.why) for t in tails if not t.ok]
    return [{'effect': 'free space', 'ok': False,
             'reason': '%d request(s) for room to grow a block were refused or cut short. '
                       'A grown block can only go into the padding at the ends of the '
                       'map\'s data partitions: {:,} bytes on this map, {:,} left, and a '
                       'request needs one end to itself. Went without: %s.%s'.format(usable, left)
                       % (len(ref), names,
                          (' Not used: ' + '; '.join(bad) + '.') if bad else '')}]


def _h3_tag_datum(m, cls, path):
    """The tag datum (salt<<16)|row for a class+path present in the map, or None.

    A palette entry references a tag by this datum, so it's what we must write to add
    a piece the level doesn't currently stock — the tag itself is already loaded (the
    equipment models ship in the map), it just isn't in the scenario's palette."""
    io = m.index_header_off
    tbl = m.va2off(m.u64(io + 0x18))                    # tag table: 8 bytes/row
    want = str(path).replace('/', '\\').lower()
    for t in m.tags:
        if t.get('class') == cls and t.get('name') \
                and str(t['name']).replace('/', '\\').lower() == want:
            row = t['index']
            salt = struct.unpack_from('<H', m.data, tbl + row * 8 + 2)[0]
            return ((salt << 16) | (row & 0xFFFF)) & 0xFFFFFFFF
    return None


def _concrete_tag(m, cls, name, prefer=()):
    """One real tag path for a halo.json tag that may be a GLOB.

    Halo 4 names its abilities by pattern -- `storm_active_camo*` covers Requiem's
    `storm_active_camo` and `storm_active_camo_m20` -- so a card patches every variant.
    A placement is ONE object, and the placement code compared the literal pattern
    against palette paths, so every Halo 4 ability swap and drop reported "not in this
    level" on maps that plainly place it. The palette's own entry wins (in palette
    order), so a swap reuses what the level already stocks; otherwise the first tag the
    map carries. Returns None when nothing matches; a plain path comes back as is.
    """
    if name is None or ('*' not in name and '?' not in name):
        return name
    pat = str(name).replace('/', '\\').lower()
    for p in prefer:
        if isinstance(p, str) and fnmatch.fnmatchcase(p.replace('/', '\\').lower(), pat):
            return p
    hits = sorted(t for t, _b in m.find_tags(cls, name))
    return hits[0] if hits else None


# (Until review N4 a table of hand-picked drop points stood here, _H3_LOADOUT_ANCHOR, for
# levels whose Player Starting Location is unusable -- Crow's Nest, The Covenant, Halo and
# Reach's ONI Sword Base -- and beside it _H3_NO_START_STREAM, which moved the Gravity Lift on
# The Storm and the Auto Turret on The Ark and The Covenant from the start to the nearest
# weapon. Both are gone with the start point placement code: every starting item goes to the
# player's enhancer marker, those three pieces included (the user, 2026-12-29: "No, remove
# the start point placement code. Markers are the way to go." and "They should also go to
# the marker now."). The second table was made on 2026-07-23, when these pieces did not load
# at the start of those levels; the rebuilt levels report all equipment as loaded from the
# start (sprint_toolkit/reports/h3_map_audit.txt). That they now APPEAR at the marker is
# inferred from that report and was not seen in the game when this was written.)


# Every object placement carries the same Can Attach To BSP Flags at 0x50 and the
# same position at 0x8, so any of them can say which BSP is live somewhere. Weapons
# alone are far too sparse: at Uplift Reserve's start the nearest is 241 units away
# and in a different BSP, and at Kikowani Station 225 — which is why equipment
# patched cleanly there and then never appeared. Scenery and crates sit within 9-39
# units on both, and on every level that already worked the nearest placement of any
# type agrees with the weapon-derived answer.
_PLACEMENT_BLOCKS = {
    'Halo 3': {'scenery': (0xB4, 0xB4), 'bipeds': (0xCC, 0x74),
               'vehicles': (0xE4, 0xA8), 'equipment': (0xFC, 0x8C),
               'weapons': (0x114, 0xA8), 'crates': (0x5BC, 0xB0)},
    'Halo 3: ODST': {'scenery': (0xD0, 0xB4), 'bipeds': (0xE8, 0x74),
                     'vehicles': (0x100, 0xA8), 'equipment': (0x118, 0x8C),
                     'weapons': (0x130, 0xA8), 'crates': (0x5FC, 0xB0)},
    # Reach was missing entirely, so _nearest_placement_mask returned None for it and
    # the dead-spawn detector could not run on a Reach map at all. Read off
    # ReachMCC/scnr.xml; the element sizes all grew, which is why every offset moved.
    'Halo Reach': {'scenery': (0xFC, 0xDC), 'bipeds': (0x114, 0x78),
                   'vehicles': (0x12C, 0xD0), 'equipment': (0x144, 0xB4),
                   'weapons': (0x15C, 0xD0), 'crates': (0x600, 0xD8)},
    'Halo 4': {'scenery': (0x150, 0x17C), 'bipeds': (0x168, 0x170),
               'vehicles': (0x180, 0x180), 'equipment': (0x198, 0x154),
               'weapons': (0x1B0, 0x170), 'crates': (0x638, 0x178)},
}
_PLACE_POS, _PLACE_ATTACH = 0x8, 0x50


def _nearest_placement_mask(m, pos, game):
    """Attach mask of the nearest placement of ANY type, or None."""
    blocks = _PLACEMENT_BLOCKS.get(str(game).strip())
    scnr = _scnr_base(m)
    if not blocks or scnr is None:
        return None
    best = None
    for off, esize in blocks.values():
        n = m.i32(scnr + off)
        base = _block_base(m, scnr + off)
        if not base or n <= 0:
            continue
        for i in range(n):
            e = base + i * esize
            att = _mask_get(m, e, game)
            if not att:
                continue
            p = struct.unpack_from('<fff', m.data, e + _PLACE_POS)
            d = sum((a - b) ** 2 for a, b in zip(p, pos))
            if best is None or d < best[0]:
                best = (d, att)
    return best[1] if best else None


def _h3_mask_at(m, pos, game='Halo 3'):
    """Attach mask of the nearest vanilla placement to `pos` — approximates which BSP
    is loaded there, so a placement dropped at pos attaches to the right BSP.

    ODST looks at every placement type; Halo 3 keeps its weapons-only behaviour, the
    answer its placed starting items were confirmed against in game. Widening it
    there would change masks on maps that already work, with no evidence of a problem
    to fix — the ODST tables are present so it can be switched over if that changes.

    This is the attach mask of every Halo 3 and ODST ENHANCER MARKER
    (_player_marker_points): the marker placements themselves ship with mask 0 in
    Halo 3. It is not start point code and stayed when that went (review N4).
    """
    # Reach joins ODST here. Scanning EVERY placement class beats scanning weapons
    # alone, and Reach needs it more than either: its starting locations sit far from
    # any gun (70.8 units on m20, 140.7 on m45), so a weapons-only scan picks whatever
    # happens to be nearest across the level and can return a BSP the drop point is
    # not in -- and a wrong Can Attach To BSP Flags means the object silently never
    # spawns. Halo 3 is left on the weapons scan deliberately: its equipment is
    # shipped and confirmed in game, and its spawns are not isolated (only 040 is).
    if str(game).strip() in ('Halo 3: ODST', 'Halo Reach', 'Halo 4'):
        got = _nearest_placement_mask(m, pos, game)
        if got:
            return got
    lay = _MAP_WEAPONS.get(str(game).strip(), _MAP_WEAPONS['Halo 3'])
    wo, we = lay['weapons']
    scnr = _scnr_base(m)
    wN, wb = max(0, m.i32(scnr + wo)), _block_base(m, scnr + wo)
    best, bestd = 1, None
    # Reach moved Can Attach To BSP Flags from 0x50 to 0x54, and the object placement
    # blocks share the field layout within a game, so the equipment offset serves the
    # weapons block too. Reading 0x50 on a Reach element returned a Connection Marker
    # stringid as if it were a BSP mask.
    for i in range(wN) if wb else []:
        e = wb + i * we
        att = _mask_get(m, e, game)
        if not att:
            continue
        wp = struct.unpack_from('<fff', m.data, e + _EQ_POS)
        dd = sum((a - b) ** 2 for a, b in zip(wp, pos))
        if bestd is None or dd < bestd:
            bestd, best = dd, att
    return best


def _h3_stream_mask(m, block_off, elem, pal_idx, spawning=None):
    """BSP mask where a palette entry is known to stream — the union of attach masks of
    every vanilla placement in the block at `block_off` (equipment or weapon) using it.
    A placement only renders where the model streams, i.e. where vanilla puts it.

    `spawning` (a set of placement indices) limits the union to placements that really
    spawn. A rebuilt Halo 3 map's hidden residency placement -- there only so tool loads
    the tag, its BSP arbitrary -- otherwise confined the piece to that BSP: Sierra 117's
    only Bubble Shield is one (BSP 0, where no equipment placement spawns), so a Bubble
    Shield Map Presence pick placed nothing (2026-12-10). No spawning placement = 0 = not
    confined, as for any piece the level never places."""
    scnr = _scnr_base(m)
    N, base = max(0, m.i32(scnr + block_off)), _block_base(m, scnr + block_off)
    mask = 0
    for i in range(N) if base else []:
        if spawning is not None and i not in spawning:
            continue
        e = base + i * elem
        if struct.unpack_from('<h', m.data, e)[0] == pal_idx:   # palette index @0x0
            mask |= struct.unpack_from('<H', m.data, e + _EQ_ATTACH)[0]
    return mask


def _spread_slots_bsp(N, slot_masks, assign):
    """Like _spread_slots, but each key is confined to placements whose BSP mask
    (slot_masks[i]) overlaps the key's own stream mask, so a swapped-in piece only lands
    where its model streams. `assign` = [(key, count, stream_mask)]. Returns {slot: key}.
    A piece whose stream BSPs have too few free slots simply gets fewer than requested."""
    # Serve the most BSP-constrained pieces FIRST: one with few eligible slots must claim
    # them before a broad piece (which has alternatives) eats them, so each piece keeps
    # its fair share whenever the slots exist. Without this, a broad piece processed
    # first can starve a narrow one even when a fair split was possible.
    def eligible(smask):
        return N if not smask else sum(1 for mm in slot_masks if mm & smask)
    order = sorted(range(len(assign)), key=lambda j: eligible(assign[j][2]))

    taken = {}
    for j in order:
        key, c, smask = assign[j]
        if c <= 0:
            continue
        # smask == 0 means the piece has no vanilla placements to learn its streaming
        # from (e.g. an enemy-carried-only weapon) — don't restrict it, since it may
        # well stream via enemy loadouts we can't see. Otherwise confine to its BSPs.
        valid = [i for i in range(N)
                 if i not in taken and (not smask or (slot_masks[i] & smask))]
        if not valid:
            continue
        c = min(c, len(valid))
        for k in range(c):                       # evenly spaced, distinct for c<=len
            taken[valid[min(len(valid) - 1, int((k + 0.5) * len(valid) / c))]] = key
    return taken


_AUTOTURRET_EQUIP = r'objects\equipment\autoturret_equipment\autoturret_equipment'
_AUTOTURRET_UNIT = r'objects\equipment\autoturret\autoturret'


def _run_grants_autoturret(spawn_equipment, equipment_swaps):
    """Does this run put an Auto Turret into the level, by either route?"""
    for g in ((spawn_equipment or {}).get('groups') or []):
        for t in (g or []):
            if _AUTOTURRET_EQUIP in str(t).lower():
                return True
    for tag, rate in (equipment_swaps or {}).items():
        if rate and rate > 0 and _AUTOTURRET_EQUIP in str(tag).lower():
            return True
    return False


def _fix_autoturret_team(m, game, registry):
    r"""Make the deployed Auto Turret read as YOURS instead of as a Guardian.

    The piece you throw is only a spawner: the `eqip` spawns
    `vehi objects\equipment\autoturret\autoturret`, and that vehicle in turn spawns the
    CHARACTER that drives it. The character is what decides allegiance, so the field
    that matters is `char objects\equipment\autoturret\autoturret` ->
    General Properties -> **Type**, which ships as `Guardian` (0x18) and wants to be
    `Marine` (0x7). Confirmed 0x18 on all eleven maps that carry the turret.

    The vehicle's own `Default Team` is set to Human alongside it, but ONLY as the
    secondary: it ships as `Sentinel` (5) and looks like the answer, and it is not --
    changing it by itself was tested in game and did nothing, because the turret's
    behaviour comes from its driver. Left in because it costs one write and makes the
    two tags agree; if this ever needs trimming, the char Type is the one to keep.

    One write per map covers every turret on it, thrown or map-placed, since they all
    come from the one tag. Idempotent, and undone by re-patching from the pristine .bak
    like everything else.
    """
    out = []

    def _one(cls, path, field, plugin, option, block=None):
        base = {'effect': 'Auto Turret', 'tag': cls + ' ' + path, 'field': field}
        if plugin is None:
            return {**base, 'ok': False, 'reason': 'no %s plugin' % cls}
        fld = plugin.find(field, block)
        want = (fld or {}).get('options', {}).get(option)
        if want is None:
            return {**base, 'ok': False,
                    'reason': '%s plugin has no %s/%s' % (cls, field, option)}
        # write_tag_field, not write(): the third-generation map classes expose the
        # base-offset form on every game, while `write` is Halo 1 only.
        olds = [m.write_tag_field(t[1] if isinstance(t, tuple) else t,
                                  field, want, plugin, block=block)
                for t in m.find_tags(cls, path)]
        olds = [o for o in olds if o is not None]
        if not olds:
            return {**base, 'ok': False, 'reason': '%s did not resolve' % field}
        return {**base, 'ok': True, 'skip': all(o == want for o in olds),
                'old': olds[0], 'new': want}

    # Whenever the run puts a turret in, this runs -- the ONLY thing that stops it is
    # the level not carrying the tags. That is a reported skip, not silence, so the
    # summary accounts for the option either way.
    if not m.find_tags('char', _AUTOTURRET_UNIT):
        return [{'effect': 'Auto Turret', 'tag': 'char ' + _AUTOTURRET_UNIT,
                 'field': 'Type', 'ok': True, 'skip': True,
                 'reason': 'the Auto Turret is not in this level'}]
    out.append(_one('char', _AUTOTURRET_UNIT, 'Type', registry.get('char'),
                    'marine', block='General Properties'))
    if m.find_tags('vehi', _AUTOTURRET_UNIT):
        out.append(_one('vehi', _AUTOTURRET_UNIT, 'Default Team', registry.get('vehi'),
                        'human'))
    return out


def _no_equipment_reason(game):
    """Why a piece could not be placed, and in Reach what to do about it.

    Reach earns the longer message: an ability the vanilla cache does not already use
    cannot be made to spawn by patching at all -- the map has to be rebuilt in the
    editing kit with that ability placed, which imports its resources. Reporting a bare
    "not present in this level" there sends the reader looking for a bug in the patcher,
    which is where several sessions went.
    """
    if str(game).strip() == 'Halo Reach':
        return ('not in this level -- Reach needs the map REBUILT in the editing kit '
                'with this ability placed (weapon_availability.py --equipment says '
                'which maps are ready)')
    if str(game).strip() == 'Halo 4':
        return ('not in this level -- the ability has to be placed in the map in Sapien '
                'first (weapon_availability.py --game "Halo 4" --equipment)')
    return 'equipment not present in this level'


#: Object Names block per game: (scnr offset, element size, name kind). Reach stores
#: the name as a stringID; Halo 3 and ODST as a 32-byte ASCII string.
_OBJECT_NAMES = {
    # Halo 1 sits one block before Scenery (0x204 + 0xC = 0x210), 0x24 an entry, the
    # name inline as ASCII like Halo 3's. Read off b30/a10/b40/c10: 119/387/458/333
    # entries, every one a name the level's own scripts use.
    'Halo 1':       (0x204, 0x24, 'ascii'),
    # Halo 2: scnr+0x48, 0x24 an entry, ASCII name + Type (+0x20) + Placement Index
    # (+0x22), off Halo2MCC/scnr.xml. Checked on the live 01b build: enhancer_marker1/2
    # are entries 370/371, type 3 (equipment), placements 49/50.
    'Halo 2':       (0x48, 0x24, 'ascii'),
    'Halo 3':       (0xA8, 0x24, 'ascii'),
    'Halo 3: ODST': (0xC4, 0x24, 'ascii'),
    'Halo Reach':   (0xF0, 0x08, 'sid'),
    # Halo 4 keeps Reach's 8-byte stringID entry, read the same way (resolve_stringid):
    # on Dawn `enhancer_marker1`/`2` are equipment placements 0 and 1, the two the user
    # placed in Sapien.
    'Halo 4':       (0x144, 0x08, 'sid'),
}
#: Games whose prepared maps carry NAMED enhancer markers, and so hand the player's
#: picks over by placement at that marker.
MARKER_GAMES = ('Halo Reach', 'Halo 4', 'Halo 1', 'Halo 2')
#: What the user names a marker in Sapien. `enhancer_marker1` is player 1's position,
#: `enhancer_marker2` player 2's.
REACH_MARKER_PREFIX = 'enhancer_marker'


def _reach_named_placements(m, game, block):
    """[(placement index, Object Names index)] for placements that HAVE a name."""
    lay = (_MAP_WEAPONS if block == 'weapons' else _MAP_EQUIPMENT).get(
        str(game).strip())
    scnr = _scnr_base(m)
    if not lay or scnr is None:
        return []
    ioff, ies = lay['weapons' if block == 'weapons' else 'items']
    n = max(0, m.i32(scnr + ioff))
    base = _block_base(m, scnr + ioff)
    out = []
    for i in range(n) if base else []:
        ni = struct.unpack_from('<h', m.data, base + i * ies + 0x2)[0]
        if ni >= 0:
            out.append((i, ni))
    return out


def reach_named_markers(m, game, prefix=REACH_MARKER_PREFIX, block='equipment'):
    """{name: placement index} for placements the LEVEL DESIGNER named.

    A named placement says which PLAYER a position belongs to, so the patcher sets that
    position's palette entry to whatever that player picked rather than guessing a spot
    or relying on block order. `enhancer_marker1` is player 1, `enhancer_marker2`
    player 2.

    Resolved from the PLACEMENT side -- placement Name index -> Object Names entry --
    and never from the entry's own Placement Index. On m10 those disagree: the entries
    naming the two equipment markers report `type=Weapon, placement=20/21`, which if
    believed sends the lookup to two vanilla rifles on the far side of the level. The
    placement's own Name index is the authoritative link.

    `block` picks which placement block to read; the same Object Names block and Name
    field serve equipment and weapons alike, so weapon markers need no new mechanism.
    """
    spec = _OBJECT_NAMES.get(str(game).strip())
    scnr = _scnr_base(m)
    if not spec or scnr is None:
        return {}
    off, esize, kind = spec
    ocount = max(0, m.i32(scnr + off))
    obase = _block_base(m, scnr + off)
    if not obase or not ocount:
        return {}
    named = _reach_named_placements(m, game, block)
    if not named:
        return {}
    if kind == 'ascii':
        # Halo 1, Halo 2, Halo 3 and ODST store the name inline.
        out = {}
        for pi, ni in named:
            if not (0 <= ni < ocount):
                continue
            e = obase + ni * esize
            nm = bytes(m.data[e:e + 0x20]).split(bytes([0]))[0].decode(
                'latin1', 'replace')
            if nm.startswith(prefix):
                out[nm] = pi
        return out
    # Reach / Halo 4: the entry is a string id, and the cache header's own table says
    # which string that is (resolve_stringid; review U6 S1). The name is READ, whole 32-bit
    # id in, never worked out from a guessed offset: until review R4a FA1 this reader cut
    # the id to 16 bits and VOTED on the distance between ids and the string table, and
    # on New Alexandria two distances explained the two marker names equally well -- the
    # first one scanned won, and the level's own rocket ammo (placement 20) was taken for
    # player 1's marker and the real marker 1 (29) for player 2's (the real pair is 29 and
    # 30). The resolver answers None for an id it does not hold; such a placement has no
    # name this reader knows and is passed over.
    resolve = getattr(m, 'resolve_stringid', None)
    if resolve is None:
        return {}
    out = {}
    for pi, ni in named:
        if not (0 <= ni < ocount):
            continue
        nm = resolve(struct.unpack_from('<I', m.data, obase + ni * esize)[0])
        if nm and nm.startswith(prefix):
            out[nm] = pi
    return out


def player_marker_slots(m, game, block='equipment'):
    """{player index (0-based): [(marker name, placement index), ...]}, main one first.

    `enhancer_marker<p>` is player p's position. A level with more than one place a
    player can begin carries more: `enhancer_marker<p><k>` is ANOTHER of player p's
    positions, and every one of them gets that player's picks. Mombasa Streets is the
    case (user, 2026-11-26): enhancer_marker1/2 at its first entry (insertion 0),
    10/20 at insertion 7 and 11/21 at insertion 8. Single digit players, so
    `enhancer_marker12` is player 1's third position, never a player twelve.
    """
    out = {}
    for nm, pi in reach_named_markers(m, game, block=block).items():
        rest = nm[len(REACH_MARKER_PREFIX):]
        if not rest.isdigit() or rest[0] == '0':
            continue
        out.setdefault(int(rest[0]) - 1, []).append((rest[1:], nm, pi))
    return {p: [(nm, pi) for _s, nm, pi in sorted(v, key=lambda x: (x[0] != '', x[0]))]
            for p, v in out.items()}


def _player_marker_points(m, game, scnr=None):
    """{player index: [(pos, attach mask, marker name), ...]} from player_marker_slots.
    The mask is the BSP at the marker's position (_h3_mask_at), not the marker's own:
    Halo 3's marker placements ship with Can Attach To BSP 0."""
    scnr = _scnr_base(m) if scnr is None else scnr
    lay = _MAP_EQUIPMENT.get(str(game).strip())
    qbase = _block_base(m, scnr + lay['items'][0]) if (lay and scnr is not None) else None
    out = {}
    for p, idxs in sorted(player_marker_slots(m, game).items()) if qbase else []:
        for nm, pi in idxs:
            pos = struct.unpack_from('<fff', m.data, qbase + pi * lay['items'][1] + _EQ_POS)
            out.setdefault(p, []).append((pos, _h3_mask_at(m, pos, game), nm))
    return out


def _odst_shared_drops(m, game, covered, all_insertions=False):
    """ODST drop points every player shares, next to their markers: [(pos, mask, label)].

    The hub's scripted re-entry teleports (and, opted in, the level's other insertion
    points) -- the places a player can begin that no marker covers. Markers replace the
    INSERTION-0 start, not these: without them a player coming back to Mombasa Streets
    from a mission found nothing where the re-entry put them. A point within 8 units of
    a marker or of another shared point is dropped as a duplicate.
    """
    tp = list(_odst_teleport_points(m))
    if all_insertions:
        # Never a Firefight insertion point. Measured 2026-11-29 on all nine levels:
        # EVERY insertion point other than 0 is one the scenario lists under Campaign
        # Metagame -> Survival (odst_survival_insertions) -- Firefight's spawn sets of
        # 16-26 locations, which campaign never starts a player at. Each became a
        # shared drop with both players' whole loadout: the duplicates seen on ONI
        # Alpha Site (four sets at its Firefight spawns) and Data Hive (eight).
        survival = odst_survival_insertions(m)
        for ip, locs in sorted(odst_player_starts(m, game).items()):
            if ip != ODST_START_INSERTION and ip not in survival:
                tp += list(locs)
    seen_pts = list(covered)
    shared = []
    for pos, _bsp in tp:
        if not any(math.dist(pos, q) < 8.0 for q in seen_pts):
            seen_pts.append(pos)
            shared.append((pos, _h3_mask_at(m, pos, game),
                           'shared drop %d' % (len(shared) + 1)))
    return shared


def reach_equipment_markers(m, game):
    """{eqip basename: [placement index, ...]} for every INERT equipment placement.

    The UNNAMED fallback. A named marker says which player a position belongs to and
    is preferred; this catches a prepared map whose markers were never named, where
    block order is all there is to go on -- the first inert placement of a piece is
    player 1's, the second player 2's.
    """
    lay = _MAP_EQUIPMENT.get(str(game).strip())
    scnr = _scnr_base(m)
    if not lay or scnr is None:
        return {}
    eqo = _eq_offsets(game)
    ioff, ies = lay['items']
    poff, pes = lay['palette']
    base = _block_base(m, scnr + ioff)
    pbase = _block_base(m, scnr + poff)
    if not base or not pbase:
        return {}
    names = {}
    for i in range(max(0, m.i32(scnr + poff))):
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if nm:
            names[i] = str(nm).replace('/', chr(92)).lower()
    out = {}
    for i in range(max(0, m.i32(scnr + ioff))):
        e = base + i * ies
        nm = names.get(struct.unpack_from('<h', m.data, e)[0])
        if not nm:
            continue
        fl = struct.unpack_from('<I', m.data, e + _EQ_FLAGS)[0]
        if fl & (_PLACE_NOT_AUTO | (1 << eqo['never_bit'])):
            out.setdefault(nm, []).append(i)
    return out


def reach_map_items(m, game, kind='weapons'):
    """Basenames of what this Reach map can actually give the player.

    The rule differs by kind because the evidence does:

      weapons    everything in the weapon PALETTE. Map replacement can repoint any
                 placement at any palette entry, and a palette entry means the level
                 ships that weapon's resources.
      equipment  only what the map PLACES -- automatically, or as an inert marker.
                 Palette membership is NOT enough here: m10 ships drop_shield in its
                 vanilla palette and it still would not spawn from a patched-in
                 placement, because the cache lacks its resources. Anything with a
                 real placement has demonstrably got them.
    """
    lay = (_MAP_WEAPONS if kind == 'weapons' else _MAP_EQUIPMENT).get(str(game).strip())
    scnr = _scnr_base(m)
    if not lay or scnr is None:
        return set()
    poff, pes = lay['palette']
    pbase = _block_base(m, scnr + poff)
    pcount = max(0, m.i32(scnr + poff))
    names = {}
    for i in range(pcount) if pbase else []:
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if nm:
            names[i] = str(nm).rsplit(chr(92), 1)[-1]
    if kind == 'weapons':
        return set(names.values())
    ioff, ies = lay['items']
    ibase = _block_base(m, scnr + ioff)
    out = set()
    for i in range(max(0, m.i32(scnr + ioff))) if ibase else []:
        nm = names.get(struct.unpack_from('<h', m.data, ibase + i * ies)[0])
        if nm:
            out.add(nm)
    return out


#: The designer zone a rebuilt Halo 4 map carries for the enhancer: the user builds it
#: in the Editing Kit to hold everything that mission should offer, and switches it on in
#: zone set 0 so all of it is resident when the mission starts.
H4_ENHANCER_ZONE = 'dz_enhancer'
_H4_DESIGNER_ZONESETS = (0x778, 0xF4)          # scnr "Designer Zonesets" (Halo4MCC scnr.xml)
_H4_DZS_PALETTE_BLOCK = {'weapons': 0x28, 'equipment': 0x34}   # int16 palette indices
_H4_ZONE_SETS = (0x100, 0x1A0)                 # scnr zone sets, element size
_H4_DESIGNER_FLAGS = 0x11C                     # authored 32-bit; 64-bit runtime flags at +4
_H4_ZONE_PREFIXES = ('dz', 'cin', 'bsp', 'zone')


def _h4_string_rows(m):
    """{string: table row} for a Halo 4 map, built once and kept on the map."""
    tbl = getattr(m, '_h4_string_rows', None)
    if tbl is None:
        tbl = {}
        if m._locate_stringids():
            for i in range(m.str_tbl_count):
                s = m._string_at(i)
                if s and s not in tbl:
                    tbl[s] = i
        m._h4_string_rows = tbl
    return tbl


def h4_designer_zone(m, name=H4_ENHANCER_ZONE):
    """Index of the scenario designer zoneset called `name`, or None.

    Zoneset names are namespace-0 stringIDs, which map to the string table through a
    per-map offset (6841 on Dawn -- see _h4_scope_sids); resolve_stringid ignores it and
    reads "campaign_film" where the map says "dz_00_cryo_room". So calibrate rather than
    assume: of the offsets that put some zoneset on `name`, take the one that lands the
    most zonesets on zone-looking names (dz_/cin_/bsp_...), and refuse unless at least
    half of them do. On Dawn that is 49 of 49.
    """
    rows = _h4_string_rows(m)
    target = rows.get(name)
    scnr = _scnr_base(m)
    if target is None or scnr is None:
        return None
    off, es = _H4_DESIGNER_ZONESETS
    b, n = _block_base(m, scnr + off), max(0, m.i32(scnr + off))
    if not b or not n:
        return None
    sids = [m.u32(b + k * es) for k in range(n)]
    # The map-wide offset first (_h4_sid_offset, voted over every weapon HUD). The
    # per-zoneset calibration below picked a coincidental offset on Forerunner: it
    # returned `cin_m31_dz` (index 10) for dz_enhancer (index 11), so a correctly
    # rebuilt map read as "dz_enhancer not switched on in zone set 0".
    want = [rows.get(x) for x in _H4_SCOPE_NAMES]
    voted = _h4_sid_offset(m, want) if None not in want else None
    if voted is not None:
        hit = next((k for k, sid in enumerate(sids)
                    if not sid >> 19 and (sid & 0xFFFFFF) + voted == target), None)
        if hit is not None:
            return hit
    name_at = {i: s for s, i in rows.items()}

    def zoneish(i):
        s = name_at.get(i)
        return bool(s) and s.split('_')[0] in _H4_ZONE_PREFIXES
    best, score = None, -1
    for sid in sids:
        if sid >> 19:           # another set (the index is 19 bits: review U6, S1)
            continue
        d = target - sid
        sc = sum(zoneish(x + d) for x in sids if not x >> 19)
        if sc > score:
            best, score = d, sc
    if best is None or score < max(1, n // 2):
        return None
    return next((k for k, sid in enumerate(sids)
                 if not sid >> 19 and sid + best == target), None)


#: Levels whose flight-skip option starts the players in a later zone set. With
#: h4_skip_flight on, Midnight begins at its crash insertion -- zone set "crash", not
#: zone set 0 -- so that is where dz_enhancer has to be switched on.
H4_SKIP_START_ZONE_SET = {'m90_sacrifice': 'crash'}


def _h4_zone_set_index(m, name):
    """Index of the scenario zone set called `name` (its ascii Name String), or None."""
    scnr = _scnr_base(m)
    zoff, zes = _H4_ZONE_SETS
    zs = _block_base(m, scnr + zoff) if scnr is not None else None
    for j in range(max(0, m.i32(scnr + zoff))) if zs else []:
        e = zs + j * zes
        if bytes(m.data[e + 4:e + 0x104]).split(b'\0')[0].decode('latin1') == name:
            return j
    return None


def h4_enhancer_items(m, game, kind='weapons', start_zone_set=None):
    """(tag paths, reason): what this Halo 4 map's dz_enhancer zone holds.

    FULL paths, not basenames: Halo 4's cards name their tags as patterns matched
    against the whole path -- Thruster Pack is `objects\\equipment\\storm_thruster_pack\\*`
    -- so a basename alone cannot say which card an item belongs to.

    The paths are None -- with the reason -- when the map cannot answer: no dz_enhancer
    (a map not rebuilt yet), or one that zone set 0 does not switch on, so nothing in it
    is loaded when the mission starts and an offer from it would not spawn. There is no
    residency fix to fall back on here: writing Halo 4 pool bits crashes the game (see
    sprint_toolkit/h4_pools.py), so the Editing Kit zone is the whole mechanism.
    """
    if str(game).strip() != 'Halo 4':
        return None, 'not a Halo 4 map'
    k = h4_designer_zone(m)
    if k is None:
        return None, 'no %s designer zone (map not rebuilt with it yet)' % H4_ENHANCER_ZONE
    scnr = _scnr_base(m)
    zoff, zes = _H4_ZONE_SETS
    zs = _block_base(m, scnr + zoff)
    # The zone set the players actually start in: 0, or the one a start option moves
    # them to (H4_SKIP_START_ZONE_SET).
    zi, label = 0, 'zone set 0'
    if start_zone_set:
        j = _h4_zone_set_index(m, start_zone_set)
        if j is None:
            return None, 'no zone set called %r on this map' % start_zone_set
        zi, label = j, 'zone set %d "%s"' % (j, start_zone_set)
    flags = 0
    if zs and m.i32(scnr + zoff) > zi:
        e = zs + zi * zes
        flags = m.u32(e + _H4_DESIGNER_FLAGS) | struct.unpack_from(
            '<Q', m.data, e + _H4_DESIGNER_FLAGS + 4)[0]
    if not flags & (1 << k):
        return None, ('%s is not switched on by %s, so nothing in it is loaded where the '
                      'players start' % (H4_ENHANCER_ZONE, label))
    lay = (_MAP_WEAPONS if kind == 'weapons' else _MAP_EQUIPMENT)['Halo 4']
    poff, pes = lay['palette']
    pbase, pn = _block_base(m, scnr + poff), max(0, m.i32(scnr + poff))
    names = {}
    for i in range(pn) if pbase else []:
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if nm:
            names[i] = str(nm)
    off, es = _H4_DESIGNER_ZONESETS
    dz = _block_base(m, scnr + off) + k * es
    boff = _H4_DZS_PALETTE_BLOCK[kind]
    ib, cnt = _block_base(m, dz + boff), max(0, m.i32(dz + boff))
    out = set()
    for i in range(cnt) if ib else []:
        nm = names.get(struct.unpack_from('<h', m.data, ib + i * 2)[0])
        if nm:
            out.add(nm)
    return out, ''


def reach_protected_slots(m, game, block='equipment'):
    """Placement indices a swap must LEAVE ALONE.

    A named marker is the player's own loadout position: the patcher puts the ability
    (later the weapon) they picked on it. Map replacement scatters picks over existing
    placements, so without this it would happily overwrite the very placement the
    starting-equipment pass just set, and the player would arrive to find something
    else there. Every game whose Object Names the patcher reads can carry markers
    (Halo 3 and ODST included), so every one of them protects its markers.
    """
    if str(game).strip() not in _OBJECT_NAMES:
        return set()
    named = reach_named_markers(m, game, block=block)
    return set(named.values())


def _reach_set_marker(m, game, index, tag_path):
    """Point a named marker at `tag_path` and switch it on. Grows the palette if the
    map does not already stock that piece."""
    lay = _MAP_EQUIPMENT[str(game).strip()]
    scnr = _scnr_base(m)
    ioff, ies = lay['items']
    poff, pes = lay['palette']
    label = str(tag_path).rsplit(chr(92), 1)[-1]
    pbase = _block_base(m, scnr + poff)
    pc = max(0, m.i32(scnr + poff))
    want = str(tag_path).replace('/', chr(92)).lower()
    pi = None
    for i in range(pc):
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if nm and str(nm).replace('/', chr(92)).lower() == want:
            pi = i
            break
    if pi is None:
        datum = _h3_tag_datum(m, 'eqip', tag_path)
        if datum is None:
            return {'effect': 'starting equipment', 'field': label, 'ok': True,
                    'skip': True, 'reason': _no_equipment_reason(game)}
        added = _append_equipment_palette(m, lay, scnr, [datum])
        if not added:
            return {'effect': 'starting equipment', 'field': label, 'ok': False,
                    'reason': 'could not grow the equipment palette'}
        pi = added[datum]
        # the palette moved; re-read the placement base before writing into it
        scnr = _scnr_base(m)
    e = _block_base(m, scnr + ioff) + index * ies
    struct.pack_into('<h', m.data, e, pi)
    pos = reach_enable_marker(m, game, index)
    return {'effect': 'starting equipment', 'field': label, 'ok': True,
            'old': 'marker', 'new': 'on marker %d at (%.0f, %.0f, %.0f)'
                                    % (index, pos[0], pos[1], pos[2])}


def reach_enable_marker(m, game, index):
    """Clear Not Automatically / Never Placed on one placement, so it spawns."""
    lay = _MAP_EQUIPMENT[str(game).strip()]
    eqo = _eq_offsets(game)
    ioff, ies = lay['items']
    e = _block_base(m, _scnr_base(m) + ioff) + index * ies
    fl = struct.unpack_from('<I', m.data, e + _EQ_FLAGS)[0]
    struct.pack_into('<I', m.data, e + _EQ_FLAGS,
                     fl & ~(_PLACE_NOT_AUTO | (1 << eqo['never_bit'])))
    return struct.unpack_from('<fff', m.data, e + _EQ_POS)


def reach_spawn_ready(m, game):
    """Does this map carry ANY placement whose name begins with enhancer_marker (Reach,
    Halo 4, Halo 1, Halo 2)? The loose test: a misspelt name passes it. Whether a
    patch may place starting items is asked of players_have_markers instead."""
    return str(game).strip() in MARKER_GAMES and bool(reach_named_markers(m, game))


def players_have_markers(m, game):
    """Can this map take PLACED starting items -- weapons, equipment, grenades? Only
    with the players' own enhancer markers, in every game (review N4; the user,
    2026-12-29: "Starting profile use should be removed entirely from the enhancer and
    replaced with the use of the enhancer markers.", and on a map without them: "leave
    the level's own loadout alone and say so in the patch report.").

    Asked of player_marker_slots, the reader the placers use: `enhancer_marker<player>`
    and a player's further positions. Not of "any name that begins with
    enhancer_marker" -- that test let a misspelt name through (enhancer_marker_1): the
    profiles were emptied and nothing was placed. Until this entry it was
    spawn_weapons_ready, asked for the WEAPONS alone, and Halo 3 passed it on its
    Player Starting Locations, which every level has."""
    return bool(player_marker_slots(m, game))


def _apply_spawn_weapons_h3(m, game, spec, registry=None):
    """Halo 3 and ODST: hand the players their weapons by PLACING them at their
    enhancer markers.

    A Starting Profile could not give every weapon. Measured on 030 (2026-09-14): a
    machinegun_turret written into the Dervish profile, 400/400 rounds and an ok row,
    never reached the player's hands. A placed weapon works for anything the level can
    load. A weapon the level's palette lacks gets a palette entry, exactly as starting
    equipment does; a tag the map does not ship at all is reported, not guessed.

    MARKERS ONLY, in both games (review N4; the user, 2026-12-29: "No, remove the start
    point placement code. Markers are the way to go."). Each player's weapons go to
    EVERY marker they own (player_marker_slots: Mombasa Streets gives each player
    three); player 2 without a marker of their own shares player 1's, as before. Until
    then Halo 3 fell from the marker to a hand-picked start anchor (Crow's Nest, The
    Covenant, Halo) and from there to the Player Starting Location. A level without
    markers is refused here, and apply_run does not come here for one: it leaves that
    level's loadout alone and says so. A player who has no marker to go to gets a row
    for each weapon, never the start point.

    The placements that only bring a weapon into the map -- Not Automatically,
    unnamed, no editor folder -- are REUSED, moved to the drop points (user,
    2026-10-31 for Cortana, whose block was full), and since 2026-11-27 FIRST, before
    the block grows: Mombasa Streets' 29 included.

    ODST adds the shared drops beside the markers (_odst_shared_drops: the hub's
    re-entry teleports), the points the starting equipment uses.
    """
    out = []
    lay = _MAP_WEAPONS.get(game)
    scnr = _scnr_base(m)
    groups = [[t for t in (g or []) if t] for g in (spec.get('groups') or [])]
    if not lay or scnr is None or not any(groups):
        return out
    # Every marker a player owns (player_marker_slots: Mombasa Streets gives each player
    # three), and on ODST the shared drops beside them -- the same points the starting
    # equipment uses, so a player finds weapons and gear together.
    markers = _player_marker_points(m, game, scnr)
    if not markers:
        return [{'effect': 'spawned weapons', 'ok': False,
                 'reason': 'no enhancer markers on this map'}]
    shared = []
    if game == 'Halo 3: ODST':
        shared = _odst_shared_drops(m, game,
                                    [q for lst in markers.values() for q, _mm, _nm in lst],
                                    bool(spec.get('all_insertions')))
    woff, wes = lay['weapons']
    poff, pes = lay['palette']
    N = max(0, m.i32(scnr + woff))
    base = _block_base(m, scnr + woff)
    pc = max(0, m.i32(scnr + poff))
    pbase = _block_base(m, scnr + poff)
    if not N or not base or not pbase:
        return [{'effect': 'spawned weapons', 'ok': False,
                 'reason': 'level has no weapon placements to extend'}]
    pal, pal_by_datum = {}, {}
    for i in range(pc):
        datum = m.u32(pbase + i * pes + lay['pal_id_at'])
        pal_by_datum.setdefault(datum, i)
        nm = _tag_name_by_id(m, datum)
        if isinstance(nm, str):
            pal[nm.replace('/', chr(92)).lower()] = i

    LIFT = 0.30
    radius = spec.get('radius')
    radius = 0.25 if radius is None else max(0.0, float(radius))
    weap_plug = registry.get('weap') if registry is not None else None
    new_pal, new_idx, plan, ring = [], {}, [], {}
    prio = []                           # (rank, point, weapon, player) per plan entry
    missing = set()
    # (rank, player, drop): every player's OWN points first, the shared ones after, so
    # a block that fills up (128 placements; Mombasa Streets already holds 80) cuts the
    # duplicates at the re-entry teleports rather than player 2's markers.
    #
    # Within a rank the players ALTERNATE (see the plan sort below), so a cut never
    # takes one player's whole share before the other's has started (2026-11-27).
    drops = []
    for gi, g in enumerate(groups):
        pts = markers.get(gi) or markers.get(0)
        if pts:
            drops += ([(0, j, gi, d) for j, d in enumerate(pts)]
                      + [(1, j, gi, d) for j, d in enumerate(shared)])
            continue
        # This player has no marker to go to, their own or player 1's (a level that
        # carries only enhancer_marker2). Said, weapon by weapon: until review N4 the
        # weapons went to the start point instead, and with that gone they would have
        # vanished without a word.
        for t in dict.fromkeys(g):
            out.append({'effect': 'spawned weapons',
                        'field': str(t).rsplit(chr(92), 1)[-1], 'ok': False,
                        'reason': 'no %s%d on this map' % (REACH_MARKER_PREFIX, gi + 1)})
    drops.sort(key=lambda d: d[:3])
    for _rank, _j, gi, ((ax, ay, az), mask, where) in drops:
        for wi, t in enumerate(groups[gi]):
            short = str(t).rsplit(chr(92), 1)[-1]
            key = str(t).replace('/', chr(92)).lower()
            pi, added = pal.get(key, new_idx.get(key)), False
            if pi is None:
                datum = _h3_tag_datum(m, 'weap', t)
                if datum is None:
                    if key not in missing:          # once, not once per drop point
                        missing.add(key)
                        out.append({'effect': 'spawned weapons', 'field': short,
                                    'ok': False,
                                    'reason': 'weapon not in this map: %s' % short})
                    continue
                if datum in pal_by_datum:
                    pi = pal_by_datum[datum]
                else:
                    pi, added = pc + len(new_pal), True
                    new_pal.append(datum)
                new_idx[key] = pi
            # the first weapon on the drop point, the rest ringed round it -- keyed by
            # the POSITION so two players sharing a marker do not stack
            rkey = (round(ax, 2), round(ay, 2), round(az, 2))
            k = ring.get(rkey, 0)
            ring[rkey] = k + 1
            wb = _weap_base(m, str(t))
            # Lift by the weapon's own size: a fixed 0.30 is less than the Bounding
            # Radius of the Sniper Rifle (0.325), the turrets, hammer, missile pod and
            # Brute Shot, so their placement could start partly inside the ground --
            # on Halo the Sniper never showed up at the marker (play session
            # 2026-11-21). Stacked objects are handled fine by the game; buried ones
            # are not (user, 2026-11-22), so the ring stays tight and only height grows.
            lift = LIFT
            if wb is not None and weap_plug is not None:
                try:
                    br = m.read_tag_field(wb, 'Bounding Radius', weap_plug)
                    if br:
                        lift = max(LIFT, float(br) + 0.1)
                except Exception:
                    pass
            if k and radius > 0:
                ang = k * 1.9
                pos = (ax + radius * math.cos(ang), ay + radius * math.sin(ang), az + lift)
            else:
                pos = (ax, ay, az + lift)
            loaded = total = None
            if wb is not None and weap_plug is not None:
                loaded = m.read_tag_field(wb, 'Rounds Loaded Maximum', weap_plug,
                                          block='Magazines', index=0)
                total = m.read_tag_field(wb, 'Rounds Total Maximum', weap_plug,
                                         block='Magazines', index=0)
            plan.append((pi, pos, mask, short, where, added,
                         0 if loaded is None else int(loaded),
                         0 if total is None else int(total)))
            prio.append((_rank, _j, wi, gi))
    if not plan:
        return out
    # Players alternate WEAPON by weapon at each point (rank, point, weapon, player):
    # Cortana has room for 11 and the first marker used to take all of them.
    plan = [plan[i] for i in sorted(range(len(plan)), key=lambda i: prio[i])]

    eqo = _eq_offsets(game)

    def _type_ok(i):
        ty = _placement_type(m, base + i * wes, game)
        return ty is None or ty >= 0

    def _is_auto(i):
        return not (struct.unpack_from('<I', m.data, base + i * wes + _EQ_FLAGS)[0]
                    & (_PLACE_NOT_AUTO | (1 << eqo['never_bit'])))

    tmpl = next((i for i in range(N) if _type_ok(i) and _is_auto(i)), None)
    if tmpl is None:
        tmpl = next((i for i in range(N) if _type_ok(i)), None)
    if tmpl is None:
        return out + [{'effect': 'spawned weapons', 'ok': False,
                       'reason': 'no weapon placement to use as a template'}]
    # The placements that exist only to bring a weapon INTO the map -- Not
    # Automatically, unnamed, no editor folder, so nothing ever creates them -- are
    # used FIRST, before the block grows (user, 2026-11-27). Mombasa Streets has 29:
    # the user's hand-made 52-79 (one per weapon, stacked in one spot) and stock 0;
    # Cortana has the user's eleven. They no longer carry the residency: the palette +
    # dz_enhancer does (odst_dz_enhancer --check-built, h3_map_audit), and tool has
    # already gathered every weapon when the map was built, so moving one costs that
    # weapon nothing -- while each one reused is a slot the 128 cap keeps.
    spare = [i for i in range(N)
             if struct.unpack_from('<I', m.data, base + i * wes + _EQ_FLAGS)[0] & _PLACE_NOT_AUTO
             and struct.unpack_from('<h', m.data, base + i * wes + 0x2)[0] == -1
             and struct.unpack_from('<h', m.data, base + i * wes + eqo['folder'])[0] == -1]
    over = list(zip(spare, plan))
    rest = plan[len(over):]
    room = max(0, _H3_MAX_WEAPON_PLACEMENTS - N)
    extra = rest[:room]
    for it in rest[room:]:
        out.append({'effect': 'spawned weapons', 'field': it[3], 'ok': False,
                    'reason': 'weapon block full (%d) and no residency placement left to '
                              'reuse, at %s' % (_H3_MAX_WEAPON_PLACEMENTS, it[4])})
    pal_sizes = [(pc + len(new_pal)) * pes] if new_pal else []
    if extra:
        # as many as the map's free space holds, in plan order (_h3_reserve_most)
        k, got = _h3_reserve_most(m, N * wes, wes, len(extra), pal_sizes)
        if got is None:
            got = _h3_reserve(m, pal_sizes) if pal_sizes else []
            if got is None:
                return out + [{'effect': 'spawned weapons', 'ok': False,
                               'reason': 'no free space to grow the weapon blocks'}]
            got = [None] + got
        for it in extra[k:]:
            out.append({'effect': 'spawned weapons', 'field': it[3], 'ok': False,
                        'reason': 'no free space to grow the weapon block for it, at %s'
                                  % it[4]})
        extra = extra[:k]
    else:
        got = _h3_reserve(m, pal_sizes) if pal_sizes else []
        if got is None:
            return out + [{'effect': 'spawned weapons', 'ok': False,
                           'reason': 'no free space to grow the weapon palette'}]
        got = [None] + got
    dest = got[0] if extra else base
    if new_pal:                          # palette first: placements reference it
        pdest = got[-1]
        m.data[pdest:pdest + pc * pes] = m.data[pbase:pbase + pc * pes]
        for j, datum in enumerate(new_pal):
            pe = pdest + (pc + j) * pes
            m.data[pe:pe + pes] = m.data[pbase:pbase + pes]   # a weap tagRef template
            struct.pack_into('<I', m.data, pe + lay['pal_id_at'], datum)
        struct.pack_into('<i', m.data, scnr + poff, pc + len(new_pal))
        struct.pack_into('<I', m.data, scnr + poff + 4, m.off2data(pdest))
    if extra:
        m.data[dest:dest + N * wes] = m.data[base:base + N * wes]
    uids = [m.u32(base + i * wes + eqo['uid']) for i in range(N)]
    salt = (uids[tmpl] >> 16) if uids else 0
    nxt = (max(u & 0xFFFF for u in uids) + 1) if uids else 1
    # plan order: the reused residency placements carry the first drops
    slots = [(dest + i * wes, it, i) for i, it in over]
    slots += [(dest + (N + k) * wes, it, None) for k, it in enumerate(extra)]
    fresh = 0
    for e, (pi, pos, mask, short, where, added, loaded, total), reused in slots:
        if reused is None:
            m.data[e:e + wes] = m.data[base + tmpl * wes: base + (tmpl + 1) * wes]
            struct.pack_into('<I', m.data, e + eqo['uid'],
                             ((salt << 16) | (nxt + fresh)) & 0xFFFFFFFF)
            fresh += 1
        struct.pack_into('<h', m.data, e, pi)
        struct.pack_into('<h', m.data, e + 0x2, -1)          # unnamed
        struct.pack_into('<I', m.data, e + _EQ_FLAGS, _H3_PLACE_AT_REST)
        struct.pack_into('<fff', m.data, e + _EQ_POS, *pos)
        _mask_put(m, e, game, mask)
        _scrub_appended(m, e, game)
        struct.pack_into('<h', m.data, e + eqo['folder'], -1)   # immune to folder deletes
        # Game Engine Flags (+0x78 here) stay the template's. eqo['gameflags'] is the
        # EQUIPMENT element's offset: on this one +0x5C is Primary Color. The bits are
        # multiplayer game types, nothing a campaign level reads: stock weapons placed
        # automatically carry 0 and 0x3FF side by side on 020, 030, 040, 070 and 110.
        struct.pack_into('<h', m.data, e + lay['rounds_left'],
                         max(-32768, min(32767, total)))
        struct.pack_into('<h', m.data, e + lay['rounds_loaded'],
                         max(-32768, min(32767, loaded)))
        out.append({'effect': 'spawned weapons', 'field': short, 'ok': True,
                    'old': where,
                    'new': 'placed at (%.1f, %.1f, %.1f), %d/%d rounds%s%s'
                           % (pos + (loaded, total, ' (+palette)' if added else '',
                                     '' if reused is None
                                     else ', residency placement %d reused' % reused))})
    if extra:
        struct.pack_into('<i', m.data, scnr + woff, N + len(extra))
        struct.pack_into('<I', m.data, scnr + woff + 4, m.off2data(dest))
    return out


def _palette_variant(tag, pal, pal_names):
    """`tag` itself when the palette stocks it, else a palette VARIANT of the same
    weapon: same folder, name starting with the requested one.

    A card names every variant of a weapon ("storm_plasma_pistol &
    storm_plasma_pistol_pve") and weap_tag_for hands over the first, but a level may
    stock only another -- Midnight carries storm_plasma_pistol_pve alone, and its
    Railgun and Sticky Detonator are _pve too -- so the placement reported "not in this
    level weapon palette" for a weapon standing right there."""
    key = str(tag).replace('/', chr(92)).lower()
    folder, _sep, base = key.rpartition(chr(92))
    if base.endswith('_pve'):
        base = base[:-4]
    family = [nm for nm in pal_names
              if nm.replace('/', chr(92)).lower().rpartition(chr(92))[0] == folder
              and nm.replace('/', chr(92)).lower().rpartition(chr(92))[2].startswith(base)]
    # The _pve variant is the campaign one and the user's preference (2026-09-15):
    # take it whenever the level stocks it, then the exact tag, then any variant.
    pve = [nm for nm in family if nm.lower().endswith('_pve')]
    if pve:
        return pve[0]
    if key in pal:
        return tag
    return family[0] if family else tag


def _apply_spawn_weapons_h1(m, game, spec, registry=None):
    """Halo 1: place the player's weapons at the enhancer marker.

    Same idea as the Reach path and a different mechanism, because Halo 1's scenario is
    first generation. A weapon placement is 0x5C bytes -- palette index, name index,
    flags, position, rotation -- with no unique id, folder, zone set or BSP attach mask,
    so the later games' writer cannot be aimed at it.

    Two Halo 1 specifics decide whether anything appears at all:
      * placement flags bit 0 is NOT AUTOMATICALLY. A placement carrying it does not
        spawn with the level, which is exactly why the b40 ring stayed invisible until
        the bit was cleared. Appended placements get flags 0.
      * the block has to GROW, and Halo 1 has no spare reflexive space, so the whole
        block is copied to appended tag data and the reflexive repointed at it.

    The marker itself is an equipment placement and is left alone; weapons are appended
    beside it, so no pickup the level meant to offer is taken over.
    """
    out = []
    lay = _MAP_WEAPONS.get('Halo 1')
    E = _MAP_EQUIPMENT.get('Halo 1')
    scnr = _scnr_base(m)
    groups = [[t for t in (g or []) if t] for g in (spec.get('groups') or [])]
    if not lay or not E or scnr is None or not any(groups):
        return out

    named = reach_named_markers(m, game)
    if not named:
        return [{'effect': 'spawned weapons', 'ok': False,
                 'reason': 'this map carries no enhancer markers'}]
    eoff, ees = E['items']
    ebase = _block_base(m, scnr + eoff)
    if not ebase:
        return [{'effect': 'spawned weapons', 'ok': False,
                 'reason': 'this map has no equipment placements'}]
    anchors = {nm: struct.unpack_from('<fff', m.data, ebase + idx * ees + _EQ_POS)
               for nm, idx in named.items()}

    woff, wes = lay['weapons']
    poff, pes = lay['palette']
    N = max(0, m.i32(scnr + woff))
    base = _block_base(m, scnr + woff)
    pbase = _block_base(m, scnr + poff)
    if not base or not pbase:
        return [{'effect': 'spawned weapons', 'ok': False,
                 'reason': 'level has no weapon placements to extend'}]
    pal, pal_names = {}, []
    for i in range(max(0, m.i32(scnr + poff))):
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if isinstance(nm, str):
            pal[nm.replace('/', chr(92)).lower()] = i
            pal_names.append(nm)
    groups = [[_concrete_tag(m, 'weap', t, pal_names) or t for t in g] for g in groups]
    groups = [[_palette_variant(t, pal, pal_names) for t in g] for g in groups]

    LIFT = 0.30
    radius = spec.get('radius')
    radius = 0.25 if radius is None else max(0.0, float(radius))
    weap_plug = registry.get('weap') if registry is not None else None
    plan = []
    for gi, g in enumerate(groups):
        key = '%s%d' % (REACH_MARKER_PREFIX, gi + 1)
        anchor = anchors.get(key)
        if anchor is None:
            for t in g:
                out.append({'effect': 'spawned weapons',
                            'field': str(t).rsplit(chr(92), 1)[-1], 'ok': False,
                            'reason': 'no %s on this map' % key})
            continue
        ax, ay, az = anchor
        placeable = [t for t in g
                     if pal.get(str(t).replace('/', chr(92)).lower()) is not None]
        n = len(placeable)
        seat = 0
        for t in g:
            short = str(t).rsplit(chr(92), 1)[-1]
            pi = pal.get(str(t).replace('/', chr(92)).lower())
            if pi is None:
                out.append({'effect': 'spawned weapons', 'field': short, 'ok': False,
                            'reason': 'not in this level weapon palette'})
                continue
            if n > 1 and radius > 0:
                ang = 2.0 * math.pi * seat / n
                pos = (ax + radius * math.cos(ang), ay + radius * math.sin(ang),
                       az + LIFT)
            else:
                pos = (ax, ay, az + LIFT)
            seat += 1
            loaded = total = None
            wb = _weap_base(m, str(t))
            if wb is not None and weap_plug is not None:
                loaded = m.read_tag_field(wb, 'Rounds Loaded Maximum', weap_plug,
                                          block='Magazines', index=0)
                total = m.read_tag_field(wb, 'Rounds Total Maximum', weap_plug,
                                         block='Magazines', index=0)
            plan.append((pi, pos, short, key,
                         0 if loaded is None else int(loaded),
                         0 if total is None else int(total)))
    if not plan:
        return out

    # Grow the block by copying it whole into appended tag data. Halo 1 reflexives are
    # a count and a magic-relative pointer, so the copy is a repoint and a new count.
    blob = bytearray(m.data[base:base + N * wes])
    tmpl = bytes(m.data[base:base + wes]) if N else bytes(wes)
    for pi, pos, short, key, loaded, total in plan:
        e = bytearray(tmpl)
        struct.pack_into('<h', e, _EQ_PALETTE, pi)
        struct.pack_into('<h', e, _EQ_NAME, -1)              # unnamed
        struct.pack_into('<I', e, _EQ_FLAGS, 0)              # clear NOT AUTOMATICALLY
        struct.pack_into('<fff', e, _EQ_POS, *pos)
        struct.pack_into('<fff', e, 0x14, 0.0, 0.0, 0.0)     # rotation
        struct.pack_into('<h', e, lay['rounds_left'],
                         max(-32768, min(32767, total)))
        struct.pack_into('<h', e, lay['rounds_loaded'],
                         max(-32768, min(32767, loaded)))
        blob += e
    new_off = m.append_raw(bytes(blob))
    struct.pack_into('<I', m.data, scnr + woff, N + len(plan))
    struct.pack_into('<I', m.data, scnr + woff + 4, (new_off + m.magic) & 0xFFFFFFFF)
    for pi, pos, short, key, loaded, total in plan:
        out.append({'effect': 'spawned weapons', 'field': short, 'ok': True,
                    'old': key,
                    'new': 'placed at (%.1f, %.1f, %.1f), %d/%d rounds'
                           % (pos[0], pos[1], pos[2], loaded, total)})
    return out


# Halo 2 scenario object blocks that carry a Unique ID at +0x28 (Halo2MCC/scnr.xml):
# scenery, bipeds, vehicles, equipment, weapons, machines, controls, light fixtures,
# sound scenery, light volumes. Unique IDs are map-wide.
_H2_OBJECT_BLOCKS = ((0x50, 0x5C), (0x60, 0x54), (0x70, 0x54), (0x80, 0x38), (0x90, 0x54),
                     (0xA8, 0x48), (0xB8, 0x44), (0xC8, 0x54), (0xD8, 0x50), (0xE8, 0x6C))
_H2_TYPE = {'weapons': 2, 'equipment': 3}         # Object Names / placement Type byte
_H2_NOT_AUTOMATICALLY = 0x1


def _h2_free_unique_ids(m, scnr, n):
    """`n` Unique IDs no placement in the map uses. They are arbitrary 32-bit values
    (01b mixes 201 different high words, and ships 48 objects at 0 plus three shared
    pairs), so new ones simply count up from above the highest in use."""
    used = set()
    for off, es in _H2_OBJECT_BLOCKS:
        base = _block_base(m, scnr + off)
        for i in range(max(0, m.i32(scnr + off)) if base else 0):
            used.add(m.u32(base + i * es + 0x28))
    used.discard(0xFFFFFFFF)
    nxt = (max(used) + 1) if used else 1
    out = []
    while len(out) < n:
        nxt &= 0xFFFFFFFF
        if nxt not in used and nxt != 0xFFFFFFFF:
            out.append(nxt)
        nxt += 1
    return out


def _h2_palette(m, scnr, lay, cls, wanted):
    """{tag path (lowercase): palette index} with every `wanted` tag the MAP carries
    added to the palette when missing (copy of entry 0, datum swapped) -- a weapon the
    level never placed can still be handed over as long as its tag is in the cache."""
    poff, pes = lay['palette']
    pbase = _block_base(m, scnr + poff)
    count = max(0, m.i32(scnr + poff))
    pal, names = {}, []
    for i in range(count if pbase else 0):
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if isinstance(nm, str):
            pal[nm.replace('/', chr(92)).lower()] = i
            names.append(nm)
    by_name = {t['name'].replace('/', chr(92)).lower(): t for t in m.tags
               if t.get('class') == cls}
    new = []
    for t in wanted:
        k = str(t).replace('/', chr(92)).lower()
        if k in pal or k not in by_name or not pbase or not count:
            continue
        e = bytearray(m.data[pbase:pbase + pes])
        struct.pack_into('<I', e, lay['pal_id_at'], by_name[k]['datum'])
        pal[k] = count + len(new)
        new.append(bytes(e))
    if new:
        m.grow_block(scnr, poff, pes, new)
    return pal, names


def _h2_place_at_markers(m, block, groups, registry=None, radius=0.25, stack=False,
                         tally=None):
    """Halo 2: APPEND placements of `groups` (group i -> enhancer_marker<i+1>) to the
    scenario's weapons or equipment block. Second-generation scenario: placements
    share Halo 1's head (palette index, name, flags, position, rotation) plus a unique
    ID (+0x28), origin BSP (+0x2C) and a Type byte (+0x2E). Each new element is a copy
    of one the map already has, so every field not modelled keeps a known-good value;
    its BSP fields come from the MARKER (so it attaches where the marker does), and the
    block grows through Halo2Map.grow_block (relocate to end of image, proven by the
    respawn profile and squad passes).

    `tally`, when a dict, counts what was placed: {(group index, index in the group):
    placements} (the grenade rows are written from it, _apply_spawn_grenades). By
    position, not by name: a tag can be placed as a palette variant of another name."""
    game = 'Halo 2'
    out = []
    eff = 'spawned weapons' if block == 'weapons' else 'starting grenades'
    lay = (_MAP_WEAPONS if block == 'weapons' else _MAP_EQUIPMENT).get(game)
    E = _MAP_EQUIPMENT.get(game)
    scnr = _scnr_base(m)
    if not lay or scnr is None or not any(groups):
        return out
    named = reach_named_markers(m, game)
    if not named:
        return [{'effect': eff, 'ok': False, 'reason': 'this map carries no enhancer markers'}]
    eoff, ees = E['items']
    ebase = _block_base(m, scnr + eoff)
    markers = {nm: ebase + idx * ees for nm, idx in named.items()}
    cls = 'weap' if block == 'weapons' else 'eqip'
    pal, pal_names = _h2_palette(m, scnr, lay, cls, [t for g in groups for t in g])
    groups = [[_palette_variant(_concrete_tag(m, cls, t, pal_names) or t, pal, pal_names)
               for t in g] for g in groups]
    pal, pal_names = _h2_palette(m, scnr, lay, cls, [t for g in groups for t in g])
    boff, bes = lay['weapons'] if block == 'weapons' else lay['items']
    N = max(0, m.i32(scnr + boff))
    base = _block_base(m, scnr + boff)
    weap_plug = registry.get('weap') if (registry is not None and block == 'weapons') else None
    LIFT = 0.30
    plan = []
    for gi, g in enumerate(groups):
        key = '%s%d' % (REACH_MARKER_PREFIX, gi + 1)
        mk = markers.get(key)
        if mk is None:
            for t in g:
                out.append({'effect': eff, 'field': str(t).rsplit(chr(92), 1)[-1],
                            'ok': False, 'reason': 'no %s on this map' % key})
            continue
        ax, ay, az = struct.unpack_from('<fff', m.data, mk + _EQ_POS)
        placeable = [t for t in g if pal.get(str(t).replace('/', chr(92)).lower()) is not None]
        n = len(placeable)
        seat = 0
        for ti, t in enumerate(g):
            short = str(t).rsplit(chr(92), 1)[-1]
            pi = pal.get(str(t).replace('/', chr(92)).lower())
            if pi is None:
                out.append({'effect': eff, 'field': short, 'ok': False,
                            'reason': 'not in this map (its tag is not in the cache)'})
                continue
            if stack or n <= 1 or radius <= 0:
                pos = (ax, ay, az + LIFT)
            else:
                ang = 2.0 * math.pi * seat / n
                pos = (ax + radius * math.cos(ang), ay + radius * math.sin(ang), az + LIFT)
            seat += 1
            loaded = total = None
            if weap_plug is not None:
                wb = _weap_base(m, str(t))
                if wb is not None:
                    loaded = m.read_tag_field(wb, 'Rounds Loaded Maximum', weap_plug,
                                              block='Magazines', index=0)
                    total = m.read_tag_field(wb, 'Rounds Total Maximum', weap_plug,
                                             block='Magazines', index=0)
            plan.append((pi, pos, short, key, mk, loaded, total, (gi, ti)))
    if not plan:
        return out
    uids = _h2_free_unique_ids(m, scnr, len(plan))
    elems = []
    for (pi, pos, short, key, mk, loaded, total, _at), uid in zip(plan, uids):
        if N and base:
            e = bytearray(m.data[base:base + bes])          # a working element of this block
        else:
            e = bytearray(bes)
            e[:0x34] = m.data[mk:mk + 0x34]                 # the shared placement head
        struct.pack_into('<hh', e, 0x0, pi, -1)             # palette, unnamed
        flags = struct.unpack_from('<I', e, 0x4)[0] & ~_H2_NOT_AUTOMATICALLY
        struct.pack_into('<I', e, 0x4, flags)               # spawns with the level
        struct.pack_into('<fff', e, _EQ_POS, *pos)
        struct.pack_into('<fff', e, 0x14, 0.0, 0.0, 0.0)    # rotation
        e[0x24:0x28] = m.data[mk + 0x24:mk + 0x28]          # transform + manual BSP flags
        struct.pack_into('<I', e, 0x28, uid)
        e[0x2C:0x2E] = m.data[mk + 0x2C:mk + 0x2E]          # origin BSP, as the marker
        e[0x2E] = _H2_TYPE[block]
        e[0x30] = m.data[mk + 0x30]                         # BSP policy
        struct.pack_into('<h', e, 0x32, -1)                 # no editor folder
        if block == 'weapons':
            struct.pack_into('<h', e, lay['rounds_left'],
                             max(-32768, min(32767, int(total or 0))))
            struct.pack_into('<h', e, lay['rounds_loaded'],
                             max(-32768, min(32767, int(loaded or 0))))
        elems.append(bytes(e))
    m.grow_block(scnr, boff, bes, elems)
    for pi, pos, short, key, mk, loaded, total, at in plan:
        new = 'placed at (%.1f, %.1f, %.1f)' % pos
        if block == 'weapons':
            new += ', %d/%d rounds' % (int(loaded or 0), int(total or 0))
        out.append({'effect': eff, 'field': short, 'ok': True, 'old': key, 'new': new})
        if tally is not None:
            tally[at] = tally.get(at, 0) + 1
    return out


def _apply_spawn_weapons_h2(m, game, spec, registry=None):
    """Halo 2: place the player's weapons at the enhancer marker (_h2_place_at_markers)."""
    groups = [[t for t in (g or []) if t] for g in (spec.get('groups') or [])]
    radius = spec.get('radius')
    return _h2_place_at_markers(m, 'weapons', groups, registry,
                                radius=0.25 if radius is None else max(0.0, float(radius)))


def _weap_in_map(m, path):
    """Does this map carry the weap tag `path` (case and slash folded)?"""
    want = str(path).replace('/', chr(92)).lower()
    tags = getattr(m, 'tags', None) or ()
    if isinstance(tags, dict):                           # Halo 1: {(class, name): base}
        return any(c == 'weap' and str(n).replace('/', chr(92)).lower() == want
                   for c, n in tags)
    return any(t.get('class') == 'weap'
               and str(t.get('name') or '').replace('/', chr(92)).lower() == want
               for t in tags)


def _spawn_fallbacks(m, game, spec):
    """(spec, rows): `spec` with every placed weapon this MAP does not carry replaced by
    the one its `fallback` names, and a skip row for each that gave way.

    The enhancer places an UPGRADED weapon in its base's place (review R2b, W3; the user,
    2026-12-28: "Treat Upgraded Weapons as full replacements IF they exist in a game"),
    and it knows the game, not the level: Halo 2's Sentinel Eliminator Beam is a Halo 2
    weapon, and its tag is in two of the thirteen maps. Placing only the upgrade would
    leave the player with nothing on the other eleven ("not in this map"), so the spec
    names the base beside it -- `fallback`: {upgrade path: base path} -- and the level
    decides. Every copy of the upgrade in a group gives way together."""
    fb = {str(k).replace('/', chr(92)).lower(): v
          for k, v in ((spec or {}).get('fallback') or {}).items() if k and v}
    if not fb:
        return spec, []
    have, rows, groups = {}, [], []
    for g in spec.get('groups') or []:
        ng = []
        for t in g or []:
            key = str(t).replace('/', chr(92)).lower() if t else None
            alt = fb.get(key)
            if alt:
                if key not in have:
                    have[key] = _weap_in_map(m, t)
                    if not have[key]:
                        rows.append({'effect': 'spawned weapons',
                                     'field': str(t).rsplit(chr(92), 1)[-1],
                                     'ok': True, 'skip': True,
                                     'reason': 'not in this map -- its base weapon, %s, is '
                                               'placed instead'
                                               % str(alt).rsplit(chr(92), 1)[-1]})
                if not have[key]:
                    t = alt
            ng.append(t)
        groups.append(ng)
    return {**spec, 'groups': groups, 'fallback': None}, rows


def _apply_spawn_weapons(m, game, spec, registry=None):
    """Hand a player their weapons by PLACING them at the marker: the one way the run's
    starting weapons reach a player, in every game (review N4).

    A placed weapon lies at the player's feet and is picked up, and a run can hand over
    several at once -- a Starting Profile has two slots, and no pick is written into
    one any more. The profiles' own weapons are emptied by the same patch
    (_empty_starting_weapons), so nothing arrives twice. This body is Reach's and Halo
    4's; the other games have placers of their own, called from here.

    `spec` = {'groups': [[weap tag path, ...], ...]}: group i belongs to player i+1 and
    goes to `enhancer_marker<i+1>`. Every tag in a group is placed, so the caller
    decides whether a group holds one weapon or all of them.

    Placements are APPENDED at the marker's coordinates rather than repointing
    anything. The marker itself is an equipment placement -- it is what the abilities
    use -- and the inert weapon placements around it are the designer's, so taking one
    over would silently delete a pickup the level meant to offer. Appending was also
    the arrangement proven in game: thirteen weapons at one marker's coordinates, all
    thirteen present.

    Weapons ring the marker at `radius` so a handful of them stay individually
    reachable, and are placed Create At Rest so they stay where they are put.

    Each carries FULL magazines read from its own weap tag: these weapons are the
    run's starting weapons, so a Magazine card already applied this run has to reach
    them too. Reading the tag rather than copying the template's counts is what makes
    that work -- the ops run before this.

    An UPGRADED weapon the level does not carry gives way to its base first
    (_spawn_fallbacks), in every game.
    """
    out = []
    game = str(game).strip()
    if (spec or {}).get('fallback'):
        spec, gave_way = _spawn_fallbacks(m, game, spec)
        return gave_way + _apply_spawn_weapons(m, game, spec, registry)
    if game in ('Halo 3', 'Halo 3: ODST'):
        # ODST's weapon placement is Halo 3's element (0xA8, same flags, same rounds
        # offsets -- checked against both kits' layouts 2026-11-26).
        return _apply_spawn_weapons_h3(m, game, spec, registry)
    if game == 'Halo 1':
        return _apply_spawn_weapons_h1(m, game, spec, registry)
    if game == 'Halo 2':
        return _apply_spawn_weapons_h2(m, game, spec, registry)
    if game not in MARKER_GAMES:
        return out
    lay = _MAP_WEAPONS.get(game)
    scnr = _scnr_base(m)
    groups = [[t for t in (g or []) if t] for g in (spec.get('groups') or [])]
    if not lay or scnr is None or not any(groups):
        return out

    named = reach_named_markers(m, game)
    if not named:
        return [{'effect': 'spawned weapons', 'ok': False,
                 'reason': 'this map carries no enhancer markers'}]
    E = _MAP_EQUIPMENT[game]
    eoff, ees = E['items']
    ebase = _block_base(m, scnr + eoff)
    anchors = {}
    for nm, idx in named.items():
        e = ebase + idx * ees
        anchors[nm] = (struct.unpack_from('<fff', m.data, e + _EQ_POS),
                       _mask_get(m, e, game))

    woff, wes = lay['weapons']
    poff, pes = lay['palette']
    N = max(0, m.i32(scnr + woff))
    base = _block_base(m, scnr + woff)
    pbase = _block_base(m, scnr + poff)
    if not N or not base or not pbase:
        return [{'effect': 'spawned weapons', 'ok': False,
                 'reason': 'level has no weapon placements to extend'}]
    pal, pal_names = {}, []
    for i in range(max(0, m.i32(scnr + poff))):
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if isinstance(nm, str):
            pal[nm.replace('/', chr(92)).lower()] = i
            pal_names.append(nm)
    groups = [[_concrete_tag(m, 'weap', t, pal_names) or t for t in g] for g in groups]
    groups = [[_palette_variant(t, pal, pal_names) for t in g] for g in groups]

    LIFT = 0.30
    radius = spec.get('radius')
    radius = 0.25 if radius is None else max(0.0, float(radius))
    weap_plug = registry.get('weap') if registry is not None else None
    plan, prio = [], []
    for gi, g in enumerate(groups):
        key = '%s%d' % (REACH_MARKER_PREFIX, gi + 1)
        anchor = anchors.get(key)
        if anchor is None:
            for t in g:
                out.append({'effect': 'spawned weapons',
                            'field': str(t).rsplit(chr(92), 1)[-1], 'ok': False,
                            'reason': 'no %s on this map' % key})
            continue
        (ax, ay, az), mask = anchor
        placeable = [t for t in g
                     if pal.get(str(t).replace('/', chr(92)).lower()) is not None]
        n = len(placeable)
        seat = 0
        for t in g:
            short = str(t).rsplit(chr(92), 1)[-1]
            pi = pal.get(str(t).replace('/', chr(92)).lower())
            if pi is None:
                out.append({'effect': 'spawned weapons', 'field': short, 'ok': False,
                            'reason': 'not in this level weapon palette'})
                continue
            # One weapon sits ON the marker; several ring it, so they are individually
            # reachable instead of one pile the player can only pick the top of.
            if n > 1 and radius > 0:
                ang = 2.0 * math.pi * seat / n
                pos = (ax + radius * math.cos(ang), ay + radius * math.sin(ang),
                       az + LIFT)
            else:
                pos = (ax, ay, az + LIFT)
            seat += 1
            # Full magazines, from the weapon's OWN tag as it stands now.
            loaded = total = None
            wb = _weap_base(m, str(t))
            if wb is not None and weap_plug is not None:
                loaded = m.read_tag_field(wb, 'Rounds Loaded Maximum', weap_plug,
                                          block='Magazines', index=0)
                total = m.read_tag_field(wb, 'Rounds Total Maximum', weap_plug,
                                         block='Magazines', index=0)
            # A battery weapon has no Magazines block; 0/0 is what vanilla stores for
            # those and means "the tag's own default", which is the full charge.
            plan.append((pi, pos, mask, short, key,
                         0 if loaded is None else int(loaded),
                         0 if total is None else int(total)))
            prio.append((seat, gi))
    if not plan:
        return out
    # Players ALTERNATE (each one's first weapon, then each one's second ...), so when
    # the free space cannot hold the whole list the cut is shared, not all player 2's.
    plan = [plan[i] for i in sorted(range(len(plan)), key=lambda i: prio[i])]

    # A template with a VALID Type, so appended elements inherit real Type / Source /
    # BSP Policy rather than guessed ones. Auto is only a tie-break -- the copy clears
    # NOT_AUTO/NEVER anyway, and a map can ship an all-zero placement whose Type is -1.
    def _type_ok(i):
        ty = _placement_type(m, base + i * wes, game)
        return ty is None or ty >= 0

    def _is_auto(i):
        return not (struct.unpack_from('<I', m.data, base + i * wes + _EQ_FLAGS)[0]
                    & (_PLACE_NOT_AUTO | (1 << _eq_offsets(game)['never_bit'])))

    tmpl = next((i for i in range(N) if _type_ok(i) and _is_auto(i)), None)
    if tmpl is None:
        tmpl = next((i for i in range(N) if _type_ok(i)), None)
    if tmpl is None:
        return out + [{'effect': 'spawned weapons', 'ok': False,
                       'reason': 'no weapon placement to use as a template'}]

    # As many as fit, not all-or-nothing: Infinity and Shutdown hold 32 new weapon
    # placements but not 58, and asking for 58 used to place none (2026-11-27).
    k, got = _h3_reserve_most(m, N * wes, wes, len(plan))
    if got is None:
        return out + [{'effect': 'spawned weapons', 'ok': False,
                       'reason': 'no free space to grow the weapon block'}]
    for it in plan[k:]:
        out.append({'effect': 'spawned weapons', 'field': it[3], 'ok': False,
                    'reason': 'no free space to grow the weapon block for it (%d of %d '
                              'fit)' % (k, len(plan))})
    plan = plan[:k]
    dest = got[0]
    m.data[dest:dest + N * wes] = m.data[base:base + N * wes]
    uids = [m.u32(base + i * wes + _eq_offsets(game)['uid']) for i in range(N)]
    salt = (uids[tmpl] >> 16) if uids else 0
    nxt = (max(u & 0xFFFF for u in uids) + 1) if uids else 1
    eqo = _eq_offsets(game)
    for k, (pi, pos, mask, short, key, loaded, total) in enumerate(plan):
        e = dest + (N + k) * wes
        m.data[e:e + wes] = m.data[base + tmpl * wes: base + (tmpl + 1) * wes]
        struct.pack_into('<h', m.data, e, pi)
        struct.pack_into('<h', m.data, e + 0x2, -1)          # unnamed
        struct.pack_into('<I', m.data, e + _EQ_FLAGS, _PLACE_AT_REST)
        struct.pack_into('<fff', m.data, e + _EQ_POS, *pos)
        _mask_put(m, e, game, 0, 'zone')                     # every zone set
        _mask_put(m, e, game, mask)                          # the marker's own BSPs
        _scrub_appended(m, e, game)
        struct.pack_into('<h', m.data, e + eqo['folder'], -1)
        struct.pack_into('<I', m.data, e + eqo['uid'],
                         ((salt << 16) | (nxt + k)) & 0xFFFFFFFF)
        struct.pack_into('<h', m.data, e + lay['rounds_left'],
                         max(-32768, min(32767, total)))
        struct.pack_into('<h', m.data, e + lay['rounds_loaded'],
                         max(-32768, min(32767, loaded)))
        out.append({'effect': 'spawned weapons', 'field': short, 'ok': True,
                    'old': key,
                    'new': 'placed at (%.1f, %.1f, %.1f), %d/%d rounds'
                           % (pos + (loaded, total))})
    struct.pack_into('<i', m.data, scnr + woff, N + len(plan))
    struct.pack_into('<I', m.data, scnr + woff + 4, m.off2data(dest))
    return out


def grenade_supply(m, game, registry, index):
    """(Maximum Count, eqip tag path) of the Grenades block element `index` -- the
    SHARED per-type maximum a player can carry, and the pickup that gives it. Halo 4
    keeps the block in globals/grenade_list (gggl) and has a PvE equipment, preferred.
    None when the game or map does not carry it."""
    game = str(game).strip()
    if game == 'Halo 4':
        cls, path = 'gggl', 'globals' + chr(92) + 'grenade_list'
    else:
        cls, path = 'matg', 'globals' + chr(92) + 'globals'
    plug = registry.get(cls) if registry is not None else None
    tags = m.find_tags(cls, path) if plug is not None else []
    if not tags:
        return None
    base = tags[0][1]
    mc = plug.find('Maximum Count', 'Grenades')
    if not mc:
        return None
    boff, esize = mc['block_offsets'][-1], mc['block_sizes'][-1]
    if not 0 <= index < m.i32(base + boff):
        return None
    e = m.follow(base, [boff], [esize], index)
    if e is None:
        return None
    count = struct.unpack_from('<h', m.data, e + mc['offset'])[0]
    tag = None
    for off in _GRENADE_EQUIPMENT_REF.get(game, ()):
        rid = m.u32(e + off + _TAGREF_DATUM_AT.get(game, 0xC))
        nm = _tag_name_by_id(m, rid) if rid != 0xFFFFFFFF else None
        if isinstance(nm, str):
            tag = nm
            break
    return (count, tag) if tag else None


# The Grenades element's Equipment tagRef (16-byte, ident at +0xC), per MCC plugin; the
# plugin lookup skips tagRefs. Halo 4's PvE equipment first.
_GRENADE_EQUIPMENT_REF = {'Halo 3': (0x14,), 'Halo 3: ODST': (0x14,),
                          # Halo 1 matg Grenades (0x128, 0x44): throwing effect 0x4,
                          # hud interface 0x14, Equipment 0x24, projectile 0x34
                          # (checked on a30: 'piqe' at 0x24 for frag and plasma)
                          'Halo 1': (0x24,),
                          'Halo Reach': (0x18,), 'Halo 4': (0x58, 0x38),
                          # Halo2MCC/matg.xml: Grenades (0x100, 0x2C) Equipment @0x1C
                          'Halo 2': (0x1C,)}
#: where a tagRef keeps its datum: 16-byte refs (class, name, length, datum) from Halo 3
#: on, Halo 2's cache refs are 8 bytes (class, datum)
_TAGREF_DATUM_AT = {'Halo 2': 0x4}


# --- Halo 4: make abilities on the ground easier to see (TEST, 2026-09-27) -------
# Halo 4's abilities carry the same attachments Reach's do -- an `equipment_icon`
# effect (the floating hologram) and two `equipment_light` cheap lights -- but the
# icon particle is small and its particle system fades out past 20 units (LOD Out
# Distance 20, feather 5), and the lights are 0.5 / 0.05 radius at intensity 1. Three
# candidate fixes, one per mode, so each can be judged on its own map:
#   'icon'       every ability's equipment_icon effect x8 Global Size Scale AND x4 on
#                each particle system's own Size Scale, visible to 300 units
#   'icon_hide'  DIAGNOSTIC: the icon effect at size 0 -- if a dropped ability looks
#                the same in game, this effect is not what is drawn at all
# Round 2 (2026-09-28, in game): x8 Global Size Scale looked no bigger, and the glow
# (gldf x6 radius / x10 intensity) lit the whole level up -- the glow mode is gone.
# First round (x3 / x3, and a 'lift' of the marker placements) was judged in game on
# 2026-09-27: not big / not bright enough, and lifting misses the real case -- an
# ability DROPPED later in the level, which no placement edit reaches.
ICON_SCALE, ICON_LOD_OUT, ICON_PSYS_SCALE = 8.0, 300.0, 4.0
_H4_PSYS_SIZE = 0x30
GLOW_RADIUS, GLOW_INTENSITY = 6.0, 10.0
_H4_EFFE_GLOBAL_SIZE, _H4_EFFE_EVENTS = 0x18, (0x34, 0x44)
_H4_EFFE_PSYS = (0x38, 0x7C)
_H4_PSYS_LOD_OUT = 0x5C
_H4_GLDF_FUNCS = {'intensity': 0x38, 'size': 0x5C}      # dataRefs; floats at +4/+8


# Round 4 (2026-09-28): the user reports Halo 4 draws NO hologram over an ability at
# all -- the equipment_icon attachment is carried but never shown, so no size change
# can help. 'ground_fx' instead ATTACHES an effect Halo 4 visibly draws on the ground:
# the Forerunner rifle's `fx\ground` glow (the light a Forerunner weapon gives off
# while lying there). On the rifle it is gated by the object function `ground`, which
# an equipment tag does not have, so the copy is ungated (a held ability is not drawn
# in Halo 4) and sits at the object origin. Added only where the effect's whole tag
# chain is loaded wherever the ability is (the scope graft's crash lesson).
_H4_OBJ_ATTACH = (0x118, 0x20)                   # weap/eqip Attachments block
_H4_GROUND_FX = ('objects\\weapons\\rifle\\storm_forerunner_rifle\\fx\\ground',
                 'objects\\weapons\\rifle\\storm_forerunner_sniper_rifle\\fx\\ground')


def _h4_closure_gap(m, owner_name, ident):
    """Zone-set pools that load `owner_name` but not every pool-loaded tag of the
    closure of `ident` (0 = safe). -1 when the pool reader cannot read the map."""
    try:
        import sys as _sys
        tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprint_toolkit')
        if tk not in _sys.path:
            _sys.path.insert(0, tk)
        import h4_pools as P
        cache = getattr(m, '_h4_zone_cache', None)
        if cache is None:
            zb = P.zone_base(m)
            cache = m._h4_zone_cache = {'sets': P.zone_sets(m, zb), 'clo': P.Closure(m, zb),
                                        'idx': {t['name']: t['index'] for t in m.tags
                                                if t.get('name')}}
        oi = cache['idx'].get(owner_name)
        if oi is None:
            return -1
        need = {lab for lab, _o in P.tag_sets(m, cache['sets'], oi)}
        tags, _p = cache['clo'].of(ident)
        missing = set()
        for t in tags:
            have = {lab for lab, _o in P.tag_sets(m, cache['sets'], t['index'])}
            if have:
                missing |= need - have
        return len(missing)
    except BaseException:
        return -1


def _h4_ground_fx(m):
    out = []
    S = chr(92)
    fx = next((t for p in _H4_GROUND_FX for t in m.tags
               if t.get('class') == 'effe' and str(t.get('name', '')).lower() == p), None)
    rifle_row = None
    if fx is not None:
        for wname, wb in m.find_tags('weap', '*'):
            n = m.i32(wb + _H4_OBJ_ATTACH[0])
            eb = _block_base(m, wb + _H4_OBJ_ATTACH[0]) if n > 0 else None
            for i in range(n if eb else 0):
                e = eb + i * _H4_OBJ_ATTACH[1]
                if (m.u32(e + 0xC) & 0xFFFF) == fx['index']:
                    rifle_row = bytes(m.data[e:e + _H4_OBJ_ATTACH[1]])
                    break
            if rifle_row:
                break
    if fx is None or rifle_row is None:
        return [{'effect': 'ability visibility', 'field': 'ground glow', 'ok': False,
                 'reason': 'this map has no Forerunner ground glow to borrow'}]
    row = bytearray(rifle_row)
    struct.pack_into('<I', row, 0x10, 0)          # marker: the object origin
    struct.pack_into('<I', row, 0x18, 0)          # primary scale: no `ground` gate
    struct.pack_into('<I', row, 0x1C, 0)
    done, gaps = 0, []
    for name, b in m.find_tags('eqip', '*'):
        nl = str(name).lower()
        if not nl.startswith('objects' + S + 'equipment' + S):
            continue
        rows = []
        n = m.i32(b + _H4_OBJ_ATTACH[0])
        eb = _block_base(m, b + _H4_OBJ_ATTACH[0]) if n > 0 else None
        for i in range(n if eb else 0):
            rows.append(bytes(m.data[eb + i * _H4_OBJ_ATTACH[1]:eb + (i + 1) * _H4_OBJ_ATTACH[1]]))
        if not rows or any((struct.unpack_from('<I', r, 0xC)[0] & 0xFFFF) == fx['index']
                           for r in rows):
            continue                 # no attachments at all (not a pickup) / already done
        gap = _h4_closure_gap(m, name, fx['ident'])
        if gap != 0:
            gaps.append('%s (%s)' % (nl.rsplit(S, 1)[-1], 'unreadable' if gap < 0 else gap))
            continue
        blob = b''.join(rows) + bytes(row)
        got = _h3_reserve(m, [len(blob)])
        if got is None:
            out.append({'effect': 'ability visibility', 'field': nl.rsplit(S, 1)[-1],
                        'ok': False, 'reason': 'no free space to grow the attachments'})
            continue
        m.data[got[0]:got[0] + len(blob)] = blob
        struct.pack_into('<iI', m.data, b + _H4_OBJ_ATTACH[0], len(rows) + 1, m.off2data(got[0]))
        done += 1
    out.append({'effect': 'ability visibility', 'field': 'ground glow', 'ok': True,
                'old': 'none', 'new': 'Forerunner ground glow on %d equipment tag(s)%s' % (
                    done, ('; skipped, not loaded everywhere the ability is: %s'
                           % ', '.join(gaps)) if gaps else '')})
    return out


# Round 5 (2026-09-28): the ground glow changed nothing either -- Halo 4 does not draw
# attachments on equipment lying on the ground. Every ability except the jet pack is
# drawn with ONE model, objects\equipment\storm_equipment_pack, so its MATERIALS are the
# lever. Only the compiled Postprocess constants exist at runtime (the authored
# parameter list is empty): the UNSC light strip (srf_char_blinn_selfillum) carries
# (0.612, 0.752, 0.752, 50) -- colour and self-illum intensity -- and the Forerunner
# lights (srf_char_constant) (1.0, 0.011, 0.0, 100). Two modes to compare:
#   'emissive'       those intensities x EMISSIVE_SCALE
#   'emissive_body'  also draw the case BODY with the light-strip material, so the
#                    whole pickup self-illuminates (a material ref swap inside the
#                    model; the material is already loaded with it, nothing grows)
# In-place edits only; both materials are shared by every ability using the pack.
EMISSIVE_SCALE = 4.0
_H4_EQ_PACK = 'objects\\equipment\\storm_equipment_pack\\'
_H4_MAT_POST, _H4_POST_FLOATS = 0x1C, 0x18
_H4_MODE_MATERIALS = (0x48, 0x2C)


def _h4_emissive(m, body=False):
    out = []
    S = chr(92)
    lights = [t for t in m.tags if t.get('class') == 'mat ' and t.get('base') is not None
              and str(t.get('name', '')).lower().startswith(_H4_EQ_PACK)
              and ('light' in str(t['name']).lower())]
    n = 0
    for t in lights:
        b = t['base']
        if m.i32(b + _H4_MAT_POST) <= 0:
            continue
        pb = _block_base(m, b + _H4_MAT_POST)
        fc = m.i32(pb + _H4_POST_FLOATS)
        fb = _block_base(m, pb + _H4_POST_FLOATS) if fc > 0 else None
        for j in range(fc if fb else 0):
            w = fb + j * 0x10 + 0xC
            v = struct.unpack_from('<f', m.data, w)[0]
            if v >= 20.0:                    # the intensity term (50 / 100 shipped)
                struct.pack_into('<f', m.data, w, v * EMISSIVE_SCALE)
                n += 1
    out.append({'effect': 'ability visibility', 'field': 'equipment pack lights',
                'ok': bool(n), 'old': 'x1', 'new': 'self-illum x%g on %d constant(s)'
                % (EMISSIVE_SCALE, n), 'reason': None if n else 'no equipment pack lights here'})
    if body:
        light = next((t for t in lights if 'unsc_light' in str(t['name']).lower()), None)
        swapped = 0
        for name, b in m.find_tags('mode', '*'):
            if not str(name).lower().startswith(_H4_EQ_PACK) or light is None:
                continue
            k = m.i32(b + _H4_MODE_MATERIALS[0])
            eb = _block_base(m, b + _H4_MODE_MATERIALS[0]) if k > 0 else None
            for i in range(k if eb else 0):
                e = eb + i * _H4_MODE_MATERIALS[1]
                cur = m.tag(m.u32(e + 0xC) & 0xFFFF) or {}
                cn = str(cur.get('name', '')).lower()
                if cur.get('class') == 'mat ' and cn.startswith(_H4_EQ_PACK) and 'light' not in cn:
                    # the tagRef keeps its class, only the ident moves to the light
                    struct.pack_into('<I', m.data, e + 0xC, light['ident'])
                    swapped += 1
        out.append({'effect': 'ability visibility', 'field': 'equipment pack body',
                    'ok': bool(swapped), 'old': 'unlit case',
                    'new': '%d material(s) drawn with the self-lit light strip' % swapped,
                    'reason': None if swapped else 'equipment pack model not found'})
    return out


def _h4_ability_visibility(m, mode):
    out = []
    S = chr(92)
    if mode in ('emissive', 'emissive_body'):
        return _h4_emissive(m, body=(mode == 'emissive_body'))
    if mode == 'ground_fx':
        return _h4_ground_fx(m)
    if mode in ('icon', 'icon_hide'):
        hide = mode == 'icon_hide'
        n = 0
        for name, b in m.find_tags('effe', '*'):
            nl = str(name).lower()
            if not (nl.startswith('objects' + S + 'equipment' + S)
                    and nl.endswith(S + 'fx' + S + 'equipment_icon')):
                continue
            struct.pack_into('<f', m.data, b + _H4_EFFE_GLOBAL_SIZE, 0.0 if hide else
                             struct.unpack_from('<f', m.data, b + _H4_EFFE_GLOBAL_SIZE)[0] * ICON_SCALE)
            for ei in range(max(0, m.i32(b + _H4_EFFE_EVENTS[0]))):
                ev = m.follow(b, [_H4_EFFE_EVENTS[0]], [_H4_EFFE_EVENTS[1]], ei)
                if ev is None:
                    continue
                for pi in range(max(0, m.i32(ev + _H4_EFFE_PSYS[0]))):
                    ps = m.follow(ev, [_H4_EFFE_PSYS[0]], [_H4_EFFE_PSYS[1]], pi)
                    if ps is not None:
                        struct.pack_into('<f', m.data, ps + _H4_PSYS_LOD_OUT, ICON_LOD_OUT)
                        cur = struct.unpack_from('<f', m.data, ps + _H4_PSYS_SIZE)[0]
                        struct.pack_into('<f', m.data, ps + _H4_PSYS_SIZE,
                                         0.0 if hide else (cur or 1.0) * ICON_PSYS_SCALE)
            n += 1
        out.append({'effect': 'ability visibility', 'field': 'equipment_icon', 'ok': bool(n),
                    'old': 'x1, fades at 20',
                    'new': ('HIDDEN (size 0) on %d effect(s)' % n) if hide else
                           'x%g global, x%g particle size, visible to %g on %d effect(s)'
                           % (ICON_SCALE, ICON_PSYS_SCALE, ICON_LOD_OUT, n),
                    'reason': None if n else 'no ability icon effects on this map'})
    elif mode == 'glow_removed':
        n = 0
        for name, b in m.find_tags('gldf', '*'):
            nl = str(name).lower()
            if not (nl.startswith('objects' + S + 'equipment' + S) and 'equipment_light' in nl):
                continue
            for which, off in _H4_GLDF_FUNCS.items():
                mult = GLOW_INTENSITY if which == 'intensity' else GLOW_RADIUS
                size, ptr = m.i32(b + off), m.u32(b + off + 0xC)
                a = m.data2off(ptr) if ptr and size >= 12 else None
                if not a:
                    continue
                for k in (4, 8):
                    struct.pack_into('<f', m.data, a + k,
                                     struct.unpack_from('<f', m.data, a + k)[0] * mult)
            n += 1
        out.append({'effect': 'ability visibility', 'field': 'equipment_light', 'ok': bool(n),
                    'old': 'x1', 'new': 'x%g radius, x%g intensity on %d light(s)'
                                        % (GLOW_RADIUS, GLOW_INTENSITY, n),
                    'reason': None if n else 'no ability lights on this map'})
    elif mode == 'lift':
        game = 'Halo 4'
        named = reach_named_markers(m, game)
        E = _MAP_EQUIPMENT[game]
        scnr = _scnr_base(m)
        ioff, ies = E['items']
        base = _block_base(m, scnr + ioff)
        cnt = max(0, m.i32(scnr + ioff))
        anchors = [struct.unpack_from('<fff', m.data, base + i * ies + _EQ_POS)
                   for i in named.values()]
        n = 0
        for i in range(cnt):
            e = base + i * ies
            q = struct.unpack_from('<fff', m.data, e + _EQ_POS)
            if anchors and any(math.dist(q, a) <= 8.0 for a in anchors):
                struct.pack_into('<f', m.data, e + _EQ_POS + 8, q[2] + 0.5)
                n += 1
        out.append({'effect': 'ability visibility', 'field': 'placements', 'ok': bool(anchors),
                    'old': 'at marker height', 'new': '%d placement(s) at the markers raised 0.5' % n,
                    'reason': None if anchors else 'this map carries no enhancer markers'})
    return out


def _apply_spawn_grenades(m, game, registry, spec):
    """Place each player's drafted grenade types at their enhancer marker, stacked
    EXACTLY on it, as many as the type's Maximum Count (a shared value, the most any
    player can carry). `spec` = {'groups': [[Grenades block index, ...] per player]}.
    The marker in every game (review N4); Halo 3 and ODST at every marker the player
    owns, ODST at the shared drops beside them as well.

    THE ROW IS WRITTEN AFTER THE PLACEMENT (review N4). It used to be written first,
    "N on the marker", whatever the placer then did: on a level without markers a
    success row stood beside the failed one, and in Reach and Halo 4 a player without
    a marker lost their grenades under a row that reported success. Now a type gets its
    row only for what the placer put down (`tally`), and what it refused is the placer's
    own failed row."""
    game = str(game).strip()
    groups = spec.get('groups') or []
    if not any(groups):
        return []
    if game not in ('Halo 1', 'Halo 2', 'Halo 3', 'Halo 3: ODST', 'Halo Reach',
                    'Halo 4'):
        return [{'effect': 'starting grenades', 'ok': True, 'skip': True,
                 'reason': 'not built for %s yet' % game}]
    rows, tag_groups = [], []   # rows: a finished row, or (group, tag, first, count)
    for gi, g in enumerate(groups):
        tg = []
        for idx in g:
            sup = grenade_supply(m, game, registry, idx)
            if not sup or sup[0] <= 0:
                rows.append({'effect': 'starting grenades', 'field': 'grenade %d' % idx,
                             'ok': True, 'skip': True,
                             'reason': 'no grenade of that type on this map'})
                continue
            count, tag = sup
            rows.append((gi, tag, len(tg), count))
            tg += [tag] * count
        tag_groups.append(tg)
    # what the placer put down: {(group, index in the group's list): placements}, and
    # {('points', group): how many drop points that player has}
    tally = {}
    if not any(tag_groups):
        placed = []
    elif game == 'Halo 2':
        # Halo 2's own placer (second-generation scenario), stacked on the marker
        placed = _h2_place_at_markers(m, 'equipment', tag_groups, stack=True, tally=tally)
    elif game == 'Halo 1':
        # Halo 1's own placer (first-generation scenario), stacked on the marker
        placed = _h1_place_equipment_at_markers(m, tag_groups, tally=tally)
    else:
        points = None
        if game in MARKER_GAMES:
            named = reach_named_markers(m, game)
            E = _MAP_EQUIPMENT[game]
            eoff, ees = E['items']
            scnr = _scnr_base(m)
            ebase = _block_base(m, scnr + eoff)
            points = []
            for gi in range(len(tag_groups)):
                idx = named.get('%s%d' % (REACH_MARKER_PREFIX, gi + 1))
                if idx is None:
                    points.append(None)
                    continue
                e = ebase + idx * ees
                points.append((struct.unpack_from('<fff', m.data, e + _EQ_POS),
                               _mask_get(m, e, game)))
        if points is not None and not any(points):
            placed = [{'effect': 'starting grenades', 'ok': False,
                       'reason': 'this map carries no enhancer markers'}]
        else:
            placed = _apply_spawn_equipment(m, game, {'groups': tag_groups,
                                                      'points': points, 'stack': True},
                                            tally=tally)
    out = []
    for r in rows:
        if isinstance(r, dict):
            out.append(r)
            continue
        gi, tag, first, count = r
        leaf = tag.rsplit(chr(92), 1)[-1]
        got = sum(tally.get((gi, ti), 0) for ti in range(first, first + count))
        want = count * max(1, tally.get(('points', gi), 1))
        if got <= 0:
            continue                    # nothing put down: the placer's row says why
        out.append({'effect': 'starting grenades', 'field': leaf, 'ok': True,
                    'old': 'none',
                    'new': ('%d on the marker (the Maximum Count)' % count if got >= want
                            else '%d of %d placed (the Maximum Count is %d a marker)'
                                 % (got, want, count))})
    # The placer's refusals, under this pass's own name (Halo 3 to Halo 4 place through
    # the equipment placer, whose rows say 'starting equipment'), each ONCE: a group
    # holds a grenade as many times as its Maximum Count, and the Halo 1 and Halo 2
    # placers answer copy by copy.
    seen = set()
    for r in placed:
        key = (r.get('field'), r.get('reason'))
        if r.get('ok') or key in seen:
            continue
        seen.add(key)
        out.append(dict(r, effect='starting grenades'))
    return out


def _h1_place_equipment_at_markers(m, groups, tally=None):
    """Halo 1: APPEND equipment placements of `groups` (eqip tag paths; group i ->
    enhancer_marker<i+1>), each stacked exactly on its marker. First-generation
    scenario, so the same shape _apply_spawn_weapons_h1 writes: palette index (0x0),
    name (0x2), flags (0x4, bit 0 NOT AUTOMATICALLY -> cleared), position (0x8),
    rotation (0x14). A type the level never placed (a30 stocks only the frag) gets a
    palette entry first -- copy of entry 0 with the tag's name pointer and id -- as long
    as its tag is in the cache, which a grenade always is (globals references it).
    Both blocks grow through HaloMap.grow_block (relocate to EOF, repoint).

    `tally`, when a dict, counts what was placed: {(group index, index in the group):
    placements}."""
    game = 'Halo 1'
    eff = 'starting grenades'
    out = []
    E = _MAP_EQUIPMENT.get(game)
    scnr = _scnr_base(m)
    groups = [[t for t in (g or []) if t] for g in (groups or [])]
    if not E or scnr is None or not any(groups):
        return out
    named = reach_named_markers(m, game)
    if not named:
        return [{'effect': eff, 'ok': False,
                 'reason': 'this map carries no enhancer markers'}]
    eoff, ees = E['items']
    poff, pes = E['palette']
    N = max(0, m.i32(scnr + eoff))
    base = _block_base(m, scnr + eoff)
    pc = max(0, m.i32(scnr + poff))
    pbase = _block_base(m, scnr + poff)
    if not base or not N or not pbase or not pc:
        return [{'effect': eff, 'ok': False,
                 'reason': 'level has no equipment placements to extend'}]

    def _k(t):
        return str(t).replace('/', chr(92)).lower()

    pal = {}
    for i in range(pc):
        nm = _tag_name_by_id(m, m.u32(pbase + i * pes + E['pal_id_at']))
        if isinstance(nm, str):
            pal.setdefault(_k(nm), i)
    by_key = {_k(p): p for (c, p) in m.tags if c == 'eqip'}
    new_pal = []
    for t in dict.fromkeys(t for g in groups for t in g):
        k = _k(t)
        if k in pal or k not in by_key:
            continue
        key = ('eqip', by_key[k])
        e = bytearray(m.data[pbase:pbase + pes])           # an eqip tagRef template
        struct.pack_into('<I', e, 0x4, m.tag_name_ptr(key))
        struct.pack_into('<I', e, E['pal_id_at'], m.tag_id(key))
        pal[k] = pc + len(new_pal)
        new_pal.append(bytes(e))
    if new_pal:
        m.grow_block(scnr, poff, pes, new_pal)

    LIFT = 0.30
    tmpl = bytes(m.data[base:base + ees])
    elems, done = [], []
    for gi, g in enumerate(groups):
        key = '%s%d' % (REACH_MARKER_PREFIX, gi + 1)
        idx = named.get(key)
        if idx is None:
            for t in g:
                out.append({'effect': eff, 'field': str(t).rsplit(chr(92), 1)[-1],
                            'ok': False, 'reason': 'no %s on this map' % key})
            continue
        ax, ay, az = struct.unpack_from('<fff', m.data, base + idx * ees + _EQ_POS)
        for ti, t in enumerate(g):
            short = str(t).rsplit(chr(92), 1)[-1]
            pi = pal.get(_k(t))
            if pi is None:
                out.append({'effect': eff, 'field': short, 'ok': False,
                            'reason': 'not in this map (its tag is not in the cache)'})
                continue
            e = bytearray(tmpl)
            struct.pack_into('<h', e, _EQ_PALETTE, pi)
            struct.pack_into('<h', e, _EQ_NAME, -1)              # unnamed
            struct.pack_into('<I', e, _EQ_FLAGS, 0)              # clear NOT AUTOMATICALLY
            struct.pack_into('<fff', e, _EQ_POS, ax, ay, az + LIFT)
            struct.pack_into('<fff', e, 0x14, 0.0, 0.0, 0.0)     # rotation
            elems.append(bytes(e))
            done.append((short, key, (ax, ay, az + LIFT), (gi, ti)))
    if elems:
        m.grow_block(scnr, eoff, ees, elems)
    for short, key, pos, at in done:
        out.append({'effect': eff, 'field': short, 'ok': True, 'old': key,
                    'new': 'placed at (%.1f, %.1f, %.1f)' % pos})
        if tally is not None:
            tally[at] = tally.get(at, 0) + 1
    return out


def _apply_spawn_equipment(m, game, spec, odst_all_insertions=False, tally=None):
    """Grant starting equipment by placing it at the players' ENHANCER MARKERS (Halo 3,
    ODST, Reach, Halo 4; the grenades of those games come through here too).

    `spec` = {'groups': [[eqip tag path, ...], ...]}. Group i is player i's items:
    group 0 -> player 1, group 1 -> player 2; the enhancer always hands both (review
    N3). `points`, when the caller has worked the drop points out itself (the grenades
    in Reach and Halo 4): [(pos, mask) or None per group]. `stack`: every item exactly
    on its point, no ring.

    MARKERS ONLY (review N4; the user, 2026-12-29: "No, remove the start point placement
    code. Markers are the way to go.", and on the scope: "Start-point code: In every
    game yes."). A group goes to its player's marker; in Halo 3 and ODST to EVERY marker
    the player owns, player 2 without one sharing player 1's, and in ODST also to the
    shared drops beside the markers. A level without markers is refused with a row
    (apply_run does not come here for one), and a player without a marker gets a row
    an item. What went:
      * the Player Starting Location, the hand-picked start anchor in its place
        (Crow's Nest, The Covenant, Halo; Reach's ONI Sword Base), and the search for a
        live pickup spot where the start is unused (ODST, Reach, Halo 4);
      * ODST's insertion-0 starts with the hub's teleport points as a SECOND route (the
        teleport points beside the markers stay: _odst_shared_drops);
      * the table that moved three Halo 3 pieces from the start to the nearest weapon
        (the Gravity Lift on The Storm, the Auto Turret on The Ark and The Covenant; the
        user: "They should also go to the marker now.");
      * and, in Reach and Halo 4, switching on an inert placement of the piece WHEREVER
        it stands on a level without named markers. That route is neither a marker nor
        a start point and was not named in the question put to the owner: that it goes
        with the rest is the review session's reading.

    Appending rather than reusing a vanilla placement is the point: relocating an
    existing one would delete that pickup from wherever the level put it.

    `tally`, when a dict, is filled with what was placed: {(group index, index in the
    group): placements} and {('points', group index): that player's drop points} (the
    grenade rows are written from it, _apply_spawn_grenades)."""
    out = []
    lay = _MAP_EQUIPMENT.get(str(game).strip())
    scnr_base = _scnr_base(m)
    groups = [[t for t in (g or []) if t] for g in (spec.get('groups') or [])]
    # Reach joins once its Equipment layout exists: same placement shape, same 16-byte
    # palette tagRef, and the ident it needs is now READ from the tag table rather than
    # minted, which is what made a Reach ref unwritable before.
    # Halo 4 takes the Reach route below: named markers first, then the append path.
    if (str(game).strip() not in ('Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4')
            or not lay or scnr_base is None or not any(groups)):
        return out
    # Halo 4 names its abilities by glob (see _concrete_tag); pin each to one real tag
    # before anything compares paths, preferring what the palette already holds.
    _pb = _block_base(m, scnr_base + lay['palette'][0])
    _pn = [_tag_name_by_id(m, m.u32(_pb + i * lay['palette'][1] + lay['pal_id_at']))
           for i in range(max(0, m.i32(scnr_base + lay['palette'][0])))] if _pb else []
    groups = [[_concrete_tag(m, 'eqip', t, _pn) or t for t in g] for g in groups]
    # REACH: prefer flipping a marker the map already carries over appending.
    # A rebuilt Reach map ships one inert placement per ability, put where the designer
    # wants it; enabling that is both more reliable than an appended copy and the
    # only route that works at all for an ability the vanilla cache cannot spawn (see
    # reach_equipment_markers). What no such placement serves is appended at the
    # player's marker below, which is also how Halo 3 and ODST place everything.
    points = spec.get('points')         # [(pos, mask) or None per group]: fixed drops
    stack = bool(spec.get('stack'))     # every item exactly ON its point, no ring
    if str(game).strip() in ('Halo 3', 'Halo 3: ODST') and not points:
        # Halo 3 and ODST: the players' markers, where the starting weapons go too
        # (_apply_spawn_weapons_h3). Not the Reach route below: Halo 3's marker
        # placements ship with Can Attach To BSP 0 and would never render if enabled,
        # so the items are APPENDED at the marker with the mask of the BSP there.
        # Player 2 without a marker of their own shares marker 1.
        # A player can own SEVERAL markers (player_marker_slots: Mombasa Streets has
        # enhancer_marker10/11 and 20/21 at its other insertion points), and every one
        # of them gets that player's whole set.
        mk = _player_marker_points(m, game, scnr_base)
        if mk:
            points = [list(mk.get(gi) or mk.get(0) or []) for gi in range(len(groups))]
            if str(game).strip() == 'Halo 3: ODST':
                shared = _odst_shared_drops(
                    m, game, [q for lst in mk.values() for q, _mm, _nm in lst],
                    odst_all_insertions)
                points = [pl + shared for pl in points]
    if str(game).strip() in MARKER_GAMES and not points:
        # A prepared Reach map ships one inert equipment placement per ability, put
        # where the designer wants it, and two of them are NAMED as the players'
        # positions. Three passes, most specific first, and each remembers what it
        # consumed so the next cannot hand out the same placement twice.
        used = set()
        # 1. `enhancer_marker1` is player 1's position and `enhancer_marker2` player
        #    2's: group i goes to marker i+1 and the position is repointed at that
        #    player's FIRST pick. No guessing a spot, no reliance on block order.
        named = reach_named_markers(m, game)
        for gi, g in enumerate(groups):
            slot = named.get('%s%d' % (REACH_MARKER_PREFIX, gi + 1))
            if slot is None or not g:
                continue
            r = _reach_set_marker(m, game, slot, g[0])
            out.append(r)
            if r.get('ok'):
                used.add(slot)
                groups[gi] = g[1:]
        if not any(groups):
            return out
        by_tag = reach_equipment_markers(m, game)
        # Spares must come from the MARKER CLUSTER, not from anywhere inert in the
        # level. A prepared map puts its ability placements together at the player's
        # position; the rest of the inert equipment is the level's own -- ammo crates
        # and script drops scattered through the mission. Repointing one of those does
        # two bad things at once: it drops the ability tens of units from the player,
        # no better than the start anchor was, and it deletes a pickup the level meant to
        # offer. Measured on m20: the first free "spare" was a rocket_launcher_ammo
        # crate 40 units away.
        anchors = []
        _ib = _block_base(m, scnr_base + lay['items'][0])
        for _mi in named.values():
            anchors.append(struct.unpack_from(
                '<fff', m.data, _ib + _mi * lay['items'][1] + _EQ_POS))

        def _near_cluster(i):
            if not anchors:
                return False
            q = struct.unpack_from('<fff', m.data,
                                   _ib + i * lay['items'][1] + _EQ_POS)
            return any(sum((q[k] - a[k]) ** 2 for k in range(3)) ** 0.5 <= 8.0
                       for a in anchors)

        spare = sorted(i for idxs in by_tag.values() for i in idxs
                       if i not in used and _near_cluster(i))
        left = []
        for g in groups:
            keep = []
            for t in g:
                key = str(t).replace('/', chr(92)).lower()
                # 2. An inert placement OF THIS PIECE, if the map still has one --
                #    then it spawns exactly where the designer put that ability.
                # Only one NEAR the markers: a rebuilt map can keep inert placements of
                # a piece anywhere, and on Midnight the ones for thruster, vision, jet
                # pack and hologram sit at the trench start, ~4400 units from the crash
                # markers -- enabled there, the pickups were simply out of reach.
                # (With no named marker at all nothing is near: until review N4 such a
                # level had the piece switched on WHEREVER it stood.)
                mine = [i for i in by_tag.get(key, [])
                        if i not in used and _near_cluster(i)]
                if mine:
                    i = mine[0]
                    used.add(i)
                    spare = [x for x in spare if x != i]
                    pos = reach_enable_marker(m, game, i)
                    out.append({'effect': 'starting equipment',
                                'field': str(t).rsplit(chr(92), 1)[-1], 'ok': True,
                                'old': 'inert marker',
                                'new': 'enabled at (%.0f, %.0f, %.0f)' % pos})
                    continue
                # 3. None left of this piece, but a spare placement of ANOTHER one can
                #    be repointed -- which is what the named markers already do. This
                #    is the case that used to fall through to the start anchor: a map
                #    ships one placement per ability, so asking for two of the same
                #    ability, or for one already spent as a named marker, exhausted it
                #    and the item landed half a level away instead of in the cluster.
                if spare:
                    i = spare.pop(0)
                    used.add(i)
                    r = _reach_set_marker(m, game, i, t)
                    out.append(r)
                    if r.get('ok'):
                        continue
                keep.append(t)
            left.append(keep)
        groups = left
        if not any(groups):
            return out
        # 4. What is still left is APPENDED -- at the player's OWN marker, ringed, the
        #    way grenades already are. It used to fall through to the Player Starting
        #    Location: with the cluster spent, player 2's pieces all landed "on spawn 1"
        #    on Halo 4 (marker_placement_audit, 2026-11-27). A player without a marker
        #    gets a row for each piece (below); the other player keeps theirs -- one
        #    missing marker used to send BOTH players' pieces to the start point.
        if named:
            pts = []
            for gi in range(len(groups)):
                slot = named.get('%s%d' % (REACH_MARKER_PREFIX, gi + 1))
                if slot is None:
                    pts.append(None)
                    continue
                e = _ib + slot * lay['items'][1]
                pts.append((struct.unpack_from('<fff', m.data, e + _EQ_POS),
                            _mask_get(m, e, game)))
            points = pts
    if not points or not any(points):
        # No marker to place at (a direct caller: apply_run asks before it comes here).
        return out + [{'effect': 'starting equipment', 'ok': False,
                       'reason': 'this map carries no enhancer markers'}]
    eqo = _eq_offsets(game)
    ioff, ies = lay['items']
    poff, pes = lay['palette']
    N = max(0, m.i32(scnr_base + ioff))
    base = _block_base(m, scnr_base + ioff)
    if not N or not base:
        return [{'effect': 'starting equipment', 'ok': False,
                 'reason': 'level has no equipment placements to extend'}]

    # A placement references the Equipment Palette by index. A piece the level never
    # uses isn't in the palette, but its tag IS loaded (the models ship in the map), so
    # we can append a palette entry pointing at it rather than giving up.
    pal = {}                        # tag path (lower) -> palette index
    pal_by_datum = {}               # tag datum -> palette index (name-independent)
    pc = max(0, m.i32(scnr_base + poff))
    pbase = _block_base(m, scnr_base + poff)
    for i in range(pc) if pbase else []:
        datum = m.u32(pbase + i * pes + lay['pal_id_at'])
        pal_by_datum.setdefault(datum, i)
        nm = _tag_name_by_id(m, datum)
        if isinstance(nm, str):
            pal[nm.replace('/', '\\').lower()] = i

    def _resolve_pi(tag, key, label):
        """Palette index for a tag (appending an entry if needed), or (None, None) with
        a skip already emitted. Second value = whether a palette entry was appended."""
        pi = pal.get(key, new_pal_idx.get(key))
        if pi is not None:
            return pi, False
        datum = _h3_tag_datum(m, 'eqip', tag)
        if datum is None:
            out.append({'effect': 'starting equipment', 'field': label, 'ok': True,
                        'skip': True, 'reason': _no_equipment_reason(game)})
            return None, None
        # duplicate guard: reuse an entry already present by datum (name-independent)
        if datum in pal_by_datum:
            new_pal_idx[key] = pal_by_datum[datum]
            return pal_by_datum[datum], False
        pi = pc + len(new_pal)
        new_pal.append(datum)
        new_pal_idx[key] = pi
        return pi, True

    plan = []                   # (pi, pos, mask, label, bkey, added, (group, index))
    prio = []                   # (target index, item index, player) per plan entry
    new_pal = []                # datums to append to the palette, in assignment order
    new_pal_idx = {}            # path key -> the palette index it will get
    ring = {}                   # base-point key -> how many items dropped there so far
    for si, items in enumerate(groups):
        if not items:
            continue
        pts = points[si] if si < len(points) else None
        if not pts:
            # This player has no marker. A row an item, never the start point: until
            # review N4 `elif points: continue` dropped the items without a word.
            for tag in dict.fromkeys(items):
                out.append({'effect': 'starting equipment',
                            'field': str(tag).rsplit(chr(92), 1)[-1], 'ok': False,
                            'reason': 'no %s%d on this map' % (REACH_MARKER_PREFIX, si + 1)})
            continue
        # One (pos, mask) drop point, or a LIST of (pos, mask, label): a player who
        # owns several markers, plus any shared drops.
        if not isinstance(pts, list):
            pts = [(pts[0], pts[1], 'enhancer marker %d' % (si + 1))]
        targets = [('point:%s' % q[2], q[0], q[1]) for q in pts]
        if tally is not None:
            tally[('points', si)] = len(targets)
        for tj, (bkey, base_pos, base_mask) in enumerate(targets):
            n0 = len(plan)
            for ti, tag in enumerate(items):
                key = str(tag).replace('/', chr(92)).lower()
                label = str(tag).rsplit(chr(92), 1)[-1]
                pi, added = _resolve_pi(tag, key, label)
                if pi is None:
                    continue
                # Tight ring around the base point so multiple items don't
                # interpenetrate. Keyed by the POSITION, not by the player: where two
                # players share a base point (player 2 at player 1's marker) a
                # per-player ring restarted at angle 0 for each of them and stacked
                # both loadouts on the same spot.
                rkey = (round(base_pos[0], 2), round(base_pos[1], 2),
                        round(base_pos[2], 2))
                kk = ring.get(rkey, 0)
                ring[rkey] = kk + 1
                ang = kk * 1.9
                # 0.8 units is too tight for Reach: a ring of six abilities at
                # that radius on m20 put five of them INSIDE the equipment cases
                # the level's guns sit in -- one was visible but stuck in a wall
                # and the rest could not be found at all. 2.0 clears that scenery.
                # Halo 3 and ODST keep 0.8, where the drops are shipped and
                # confirmed in game and a wider ring is an untested change.
                # Halo 4 takes Reach's spacing: same scale of level and the same
                # habit of putting pickups inside weapon racks and cases.
                rad = 2.0 if str(game).strip() in MARKER_GAMES else 0.8
                if stack:
                    rad = 0.0         # grenades: all exactly on the marker
                p = (base_pos[0] + rad * math.cos(ang),
                     base_pos[1] + rad * math.sin(ang), base_pos[2])
                plan.append((pi, p, base_mask, label, bkey, added, (si, ti)))
            tidx = {str(t).rsplit(chr(92), 1)[-1]: i for i, t in enumerate(items)}
            prio += [(tj, tidx.get(plan[x][3], 0), si) for x in range(n0, len(plan))]
    if not plan:
        return out
    # Players ALTERNATE, item by item at each drop point (point, item, player): if the
    # free space cannot hold everything, the cut falls on the last points of BOTH
    # players -- the shared drops -- and never on one player alone.
    plan = [plan[i] for i in sorted(range(len(plan)), key=lambda i: prio[i])]

    # A template placement that already spawns on its own, so new elements inherit
    # valid Type / Source / BSP Policy instead of guessed values.
    # A VALID Type is the first requirement, not auto-spawning. Exodus (m50) ships one
    # placement that is all zeros with Type -1, and it is the only one of its 46 that
    # is not flagged Not Automatically -- so an auto-first scan picked exactly the one
    # element that carries no usable Type, and every appended placement inherited
    # Type -1 and never spawned. Auto is still preferred among valid candidates, but
    # only as a tie-break: the copy clears NOT_AUTO/NEVER on the new element anyway.
    def _type_ok(i):
        ty = _placement_type(m, base + i * ies, game)
        return ty is None or ty >= 0

    def _is_auto(i):
        return not (struct.unpack_from('<I', m.data, base + i * ies + _EQ_FLAGS)[0]
                    & (_PLACE_NOT_AUTO | (1 << eqo['never_bit'])))

    tmpl = next((i for i in range(N) if _type_ok(i) and _is_auto(i)), None)
    if tmpl is None:
        # Mombasa Streets and ONI Alpha Site flag ALL their equipment non-auto --
        # script-spawned -- and refusing there meant no starting equipment at all on
        # two levels for no real reason. Take any placement with a usable Type.
        tmpl = next((i for i in range(N) if _type_ok(i)), None)
    if tmpl is None:
        tmpl = 0 if N else None
    if tmpl is None:
        return out + [{'effect': 'starting equipment', 'ok': False,
                       'reason': 'no equipment placement to use as a template'}]

    # Reserve slack for both grown blocks in one run so neither clobbers the other.
    # As many as fit (_h3_reserve_most), in the plan's order -- not all-or-nothing.
    pal_need = (pc + len(new_pal)) * pes
    k, got = _h3_reserve_most(m, N * ies, ies, len(plan), [pal_need] if new_pal else [])
    if got is None:
        return out + [{'effect': 'starting equipment', 'ok': False,
                       'reason': 'no free space to relocate the equipment blocks'}]
    for it in plan[k:]:
        out.append({'effect': 'starting equipment', 'field': it[3], 'ok': False,
                    'reason': 'no free space to grow the equipment block for it (%d of %d '
                              'fit)' % (k, len(plan))})
    plan = plan[:k]
    dest = got[0]

    # --- grow the palette first (placements below reference its new indices) ---
    if new_pal:
        pdest = got[1]
        m.data[pdest:pdest + pc * pes] = m.data[pbase:pbase + pc * pes]
        pal_tmpl = m.data[pbase:pbase + pes]            # an eqip tagRef, for the group id
        for j, datum in enumerate(new_pal):
            pe_off = pdest + (pc + j) * pes
            m.data[pe_off:pe_off + pes] = pal_tmpl
            struct.pack_into('<I', m.data, pe_off + lay['pal_id_at'], datum)
        struct.pack_into('<i', m.data, scnr_base + poff, pc + len(new_pal))
        struct.pack_into('<I', m.data, scnr_base + poff + 4, m.off2data(pdest))

    # --- grow the placements ---
    m.data[dest:dest + N * ies] = m.data[base:base + N * ies]
    uids = [m.u32(base + i * ies + eqo['uid']) for i in range(N)]
    nxt = max(u & 0xFFFF for u in uids) + 1
    salt = uids[tmpl] >> 16

    for k, (pi, pos, mask, label, bkey, added, at) in enumerate(plan):
        e = dest + (N + k) * ies
        m.data[e:e + ies] = m.data[base + tmpl * ies: base + (tmpl + 1) * ies]
        struct.pack_into('<h', m.data, e + _EQ_PALETTE, pi)
        struct.pack_into('<h', m.data, e + _EQ_NAME, -1)
        fl = struct.unpack_from('<I', m.data, e + _EQ_FLAGS)[0] & ~(
            _PLACE_NOT_AUTO | (1 << eqo['never_bit']))
        if str(game).strip() in ('Halo 3', 'Halo 3: ODST'):
            # AT REST, as the placed weapons already are and as the games place their
            # own grenades (0x20 on every vanilla grenade of sc100/sc140/l200/010/030).
            # The template is whatever the level offers first, and on some levels it
            # is awake (sc140's first auto pickup: flags 0): a pile of seven grenades
            # stacked on one marker then spawned inside each other and burst apart,
            # and the Pistol beside them on player 1's marker never showed up on any
            # ODST level of the 2026-11-28 run (player 2's marker, no grenades, was
            # complete).
            fl |= _H3_PLACE_AT_REST
        struct.pack_into('<I', m.data, e + _EQ_FLAGS, fl)
        struct.pack_into('<fff', m.data, e + _EQ_POS, pos[0], pos[1], pos[2])
        struct.pack_into('<ii', m.data, e + _EQ_NODES, 0, 0)     # own no Node Orientations
        struct.pack_into('<I', m.data, e + eqo['uid'],
                         ((salt << 16) | (nxt + k)) & 0xFFFFFFFF)
        struct.pack_into('<h', m.data, e + eqo['folder'], -1)    # immune to object_destroy_folder
        _mask_put(m, e, game, mask)
        _scrub_appended(m, e, game)
        if eqo.get('zone') is not None:
            # Reach's zone-set mask is a SEPARATE field from the BSP-attach one, and
            # 0 means unrestricted -- which is what Reach's own placements use
            # (22/22 on m10, 47/55 on m30). The template's mask could restrict the
            # drop to zone sets the player never enters, so it is cleared outright.
            _mask_put(m, e, game, 0, 'zone')
        if eqo['gameflags'] is not None:
            # Reach has no Multiplayer Flags on a placement at all, so there is
            # nothing to clear -- writing anyway would corrupt whatever it does keep.
            struct.pack_into('<H', m.data, e + eqo['gameflags'], 0)  # campaign, not MP-only
        # a drop point by its label: an enhancer marker (by name), a grenade marker, or
        # a shared ODST drop -- the label travels in the key
        where = 'at ' + str(bkey)[6:]
        row = {'effect': 'starting equipment', 'field': label, 'ok': True,
               'old': 'not present', 'new': where + (' (+palette)' if added else '')}
        if str(game).strip() == 'Halo 4':
            row['note'] = ('appended at the marker -- no inert placement of this piece '
                           'was left near it to switch on')
        if str(game).strip() == 'Halo Reach':
            # An APPENDED Reach placement is a guess: the map ships no inert placement
            # of the piece near the marker, and if the vanilla cache never uses that
            # ability it will not spawn here no matter how the placement reads.
            # Measured on m10: three of six spawned from a patched-in placement, all
            # six from the rebuild. Say so on the row rather than letting a silent
            # no-show look like a patcher bug.
            row['note'] = ('appended at the marker -- if it does not appear this map '
                           'needs rebuilding with the ability placed '
                           '(weapon_availability.py --equipment)')
        if tally is not None:
            tally[at] = tally.get(at, 0) + 1
        out.append(row)

    # repoint the placements last, so the map stays consistent if anything above raised
    struct.pack_into('<i', m.data, scnr_base + ioff, N + len(plan))
    struct.pack_into('<I', m.data, scnr_base + ioff + 4, m.off2data(dest))
    return out


# scnr Editor Folders (parent int32 +0x0, name ascii[256] +0x4) per game -- Halo3MCC /
# ODSTMCC plugins; a placement's Editor Folder Index is eqo['folder']
_EDITOR_FOLDERS = {'Halo 3': (0x614, 0x104), 'Halo 3: ODST': (0x654, 0x104)}
_FOLDER_CREATE_CALLS = ('object_create_folder', 'object_create_folder_anew')


def _script_created_folders(m, game):
    """Editor folder indices the level's compiled scripts create by name (any call of
    object_create_folder / object_create_folder_anew), so the Not Automatically placements
    in them do spawn. Halo 3 / ODST only; empty elsewhere or when the scripts cannot be
    read. Remembered on the map object (the folders and these calls never change)."""
    game = str(game).strip()
    cached = getattr(m, '_enh_script_folders', None)
    if cached is not None and cached[0] == game:
        return cached[1]
    out = set()
    lay = _EDITOR_FOLDERS.get(game)
    scnr = _scnr_base(m) if lay else None
    if lay and scnr is not None:
        try:
            import enemy_count as ec
            off, es = lay
            fb, fn = _block_base(m, scnr + off), max(0, min(4096, m.i32(scnr + off)))
            index = {}
            for i in range(fn) if fb else []:
                raw = bytes(m.data[fb + i * es + 4: fb + i * es + 4 + 0x100])
                index.setdefault(raw.split(b'\0', 1)[0].decode('latin1').lower(), i)
            t = ec._tree(m, game)
            for i in range(t.n):
                r = t.at(i)
                if not r or r['vtype'] != 2 or (r['string'] or '').lower() not in \
                        _FOLDER_CREATE_CALLS:
                    continue
                a = ec._args(t, r, limit=1)
                name = ((a[0].get('string') or '') if a else '').lower()
                if name in index:
                    out.add(index[name])
        except Exception:
            out = set()
    try:
        m._enh_script_folders = (game, out)
    except Exception:
        pass
    return out


def _swap_eligible(m, base, es, N, game):
    """Placement indices a Map Presence swap may land on: the ones that really spawn.

    A rebuilt map carries many hidden placements -- Not Automatically, unnamed: the
    enhancer's own residency placements (one per weapon the level is to hold), and
    Bungie's never-placed ones -- and spreading over all N put most swaps where nothing
    appears (Halo, play session 2026-11-21: 32 of 53 placements, 10 of 16 swaps). A
    NAMED Not Automatically placement stays eligible: a script creates it by name.

    PER GAME (review R2a, M1 -- until then only Halo 3 / ODST were filtered, "the others
    carry few such placements", which the rebuilt baselines disprove: every level of
    Halo 1, Halo 2 and Reach carries a run of 20 to 43 of them, read 2026-12-26):
      Halo 1, Halo 2   hidden = Not Automatically (bit 0 of the flags at +4) and no object
                       name (+2). Their scripts create objects by name only.
      Halo 3, ODST     hidden = Never Placed, or Not Automatically and unnamed -- unless a
                       script creates the placement's editor FOLDER
                       (_script_created_folders: ODST's supply caches).
      Reach            hidden = Never Placed, or Not Automatically, unnamed and in NO
                       editor folder (-1): the rebuild's residency placements, all 20 to
                       26 a level. An unnamed one IN a folder stays eligible -- which
                       folders Reach's scripts create is not read here.
      Halo 4           only Never Placed. Bit 0 does not keep a Halo 4 placement from
                       spawning: the weapons placed in Sapien on the rebuilt Dawn carry
                       0x0101 and all spawn in game (2026-09-11,
                       sprint_toolkit/weapon_availability.py), and those are the very
                       placements a bit-0 test would call hidden (slots 0 to 27).
    A placement whose object Type is invalid (-1) is out wherever the game has one."""
    g = str(game).strip()
    if not base:
        return list(range(N))
    if g in ('Halo 1', 'Halo 2'):
        # the flags are 16 bits wide in Halo 1 and 32 in Halo 2; bit 0 is in the low word
        return [i for i in range(N)
                if not (struct.unpack_from('<H', m.data, base + i * es + _EQ_FLAGS)[0] & _PLACE_NOT_AUTO
                        and struct.unpack_from('<h', m.data, base + i * es + _EQ_NAME)[0] == -1)]
    third = g in THIRD_GEN_GAMES
    if not third and g not in ('Halo Reach', 'Halo 4'):
        return list(range(N))
    eqo = _eq_offsets(game)
    never = 1 << eqo['never_bit']
    made = _script_created_folders(m, game) if third else ()
    out = []
    for i in range(N):
        e = base + i * es
        fl = struct.unpack_from('<I', m.data, e + _EQ_FLAGS)[0]
        if fl & never:
            continue
        if g != 'Halo 4' and fl & _PLACE_NOT_AUTO \
                and struct.unpack_from('<h', m.data, e + _EQ_NAME)[0] == -1:
            folder = struct.unpack_from('<h', m.data, e + eqo['folder'])[0]
            # Halo 3 / ODST: ...unless a script creates its editor FOLDER
            # (object_create_folder / _anew): ODST's supply caches are all spawned that
            # way -- ONI Alpha Site has no other equipment placement, the Mombasa Streets
            # hub no other placement at all (user, 2026-12-10). Folder -1 (the enhancer's
            # residency placements) and folders no script creates stay out.
            # Reach: only folder -1 is out (see the docstring).
            if (folder not in made) if third else (folder == -1):
                continue
        ty = _placement_type(m, e, game)
        if ty is not None and ty < 0:
            continue
        out.append(i)
    return out


def _spread_slots(N, counts):
    """Assign each (key, count) `count` placement slots EVENLY spread across [0, N)
    — evenly-spaced positions with collisions bumped to the nearest free slot, so a
    weapon's replacements are scattered through the level (not clustered up front),
    and different weapons interleave. Returns {slot_index: key}."""
    target = {}
    for key, c in counts:
        if c <= 0:
            continue
        for k in range(c):
            pos = min(int((k + 0.5) * N / c), N - 1)
            if pos not in target:
                target[pos] = key
                continue
            for d in range(1, N):
                if pos + d < N and (pos + d) not in target:
                    target[pos + d] = key
                    break
                if pos - d >= 0 and (pos - d) not in target:
                    target[pos - d] = key
                    break
            else:
                break
    return target


# --- crate weapons: gun racks, weapon cases, supply crates --------------------
# A crate's weapons are not scnr placements. They are CHILD OBJECTS of the crate's
# model: bloc -> Model (hlmt) -> Variants[] -> Objects[] -> Child Object tagref, and
# each scnr Crates placement picks its variant by name (Variant Name string id; an
# empty name takes variant 0). So a swap rewrites a child slot in the hlmt, which
# changes EVERY placement of that crate showing that variant -- a share of individual
# racks cannot be picked. The share is matched instead by choosing child slots whose
# placement-weighted total comes closest to rate x all crate-borne weapons.
# Measured 2026-10-02 (crate-borne vs loose placements): H3 010 80/28, 030 60/60,
# ODST l300 86/15, Reach m50 44/68, H4 m020 176/81. Halo 1 has no crates. Halo 2 has
# the same structure with 8-byte tagrefs (group, datum) where the later games use 16
# (group, 8 unused, datum): `rid` is the datum's offset inside a tagref, `rsz` its size,
# `pes` the Crates Palette element.
#   cr: Crates block (off, elem)   pal: Crates Palette   vn: placement Variant Name
#   model: bloc Model tagref   var: hlmt Variants (off, elem)
#   obj: Objects in a variant (off, elem, Child Object tagref offset)
_MAP_CRATES = {
    'Halo 2':       dict(cr=(0x328, 0x4C), pal=0x330, pes=0x28, vn=0x34, model=0x34,
                         var=(0x50, 0x38), obj=(0x1C, 0x10, 0x8), rid=0x4, rsz=8),
    'Halo 3':       dict(cr=(0x5BC, 0xB0), pal=0x5C8, vn=0x54, model=0x34,
                         var=(0x64, 0x30), obj=(0x20, 0x1C, 0xC)),
    'Halo 3: ODST': dict(cr=(0x5FC, 0xB0), pal=0x608, vn=0x54, model=0x34,
                         var=(0x64, 0x48), obj=(0x38, 0x1C, 0xC)),
    'Halo Reach':   dict(cr=(0x600, 0xD8), pal=0x60C, vn=0x58, model=0x64,
                         var=(0x84, 0x38), obj=(0x20, 0x20, 0xC)),
    'Halo 4':       dict(cr=(0x638, 0x178), pal=0x644, vn=0x9C, model=0x64,
                         var=(0xC4, 0x6C), obj=(0x30, 0x24, 0x10)),
}


# SCENERY carries rack weapons the same way (user, 2026-10-02: Crow's Nest's armory
# guns stayed after a 100% swap). They are 020's armory_shelf / armory_shelf_small
# SCENERY -- 116 placements, all auto-spawned -- while its only weapon-bearing crate,
# crate_h_gun_rack_2, is mostly script-created. Same hlmt variant-child walk; only the
# scnr block, palette and the object's Model offset differ. Each entry overrides the
# crate layout keys it names.
_MAP_SCENERY = {
    'Halo 2':       dict(cr=(0x50, 0x5C), pal=0x58, vn=0x34, model=0x34),
    'Halo 3':       dict(cr=(0xB4, 0xB4), pal=0xC0, vn=0x54, model=0x34),
    'Halo 3: ODST': dict(cr=(0xD0, 0xB4), pal=0xDC, vn=0x54, model=0x34),
    'Halo Reach':   dict(cr=(0xFC, 0xDC), pal=0x108, vn=0x58, model=0x64),
    'Halo 4':       dict(cr=(0x150, 0x17C), pal=0x15C, vn=0x9C, model=0x64),
}


def _crate_weapon_slots(m, game):
    """Weapon child slots of every crate AND scenery model on the level (see
    _crate_weapon_slots_in); a model used by both is counted once per placement."""
    g = str(game).strip()
    base = _MAP_CRATES.get(g)
    if not base:
        return {}
    out = {}
    layouts = [('bloc', base)]
    if g in _MAP_SCENERY:
        layouts.append(('scen', dict(base, **_MAP_SCENERY[g])))
    for group, lay in layouts:
        for r, (w, n) in _crate_weapon_slots_in(m, lay, group).items():
            out.setdefault(r, [w, 0])[1] += n
    return out


def _crate_weapon_slots_in(m, lay, group):
    """{tagref file offset: [weapon tag name, placements showing it]} for every child
    weapon slot of every crate model on this level. Grenades and ammo children are
    left out. A model shared by several crate tags is walked once (the offset is the
    key), so a slot is never counted -- or rewritten -- twice. `group` is the object
    group the palette names: 'bloc' for crates, 'scen' for scenery."""
    s = _scnr_base(m)
    if not lay or s is None:
        return {}
    blocs = dict(m.find_tags(group, '*'))
    hlmts = dict(m.find_tags('hlmt', '*'))
    pc = max(0, m.i32(s + lay['pal']))
    pb = _block_base(m, s + lay['pal']) if pc else None
    rid, pes = lay.get('rid', 0xC), lay.get('pes', 0x10)
    variants = {}                      # palette index -> {name sid: [slot offsets]}
    names = {}
    for pi in range(pc):
        b = blocs.get(_tag_name_by_id(m, m.u32(pb + pi * pes + rid)))
        hb = hlmts.get(_tag_name_by_id(m, m.u32(b + lay['model'] + rid))) if b is not None else None
        if hb is None:
            continue
        voff, vsz = lay['var']
        ooff, osz, ref = lay['obj']
        nv = max(0, m.i32(hb + voff))
        vb = _block_base(m, hb + voff) if nv else None
        table = {}
        for v in range(nv):
            ve = vb + v * vsz
            no = max(0, m.i32(ve + ooff))
            ob = _block_base(m, ve + ooff) if no else None
            slots = []
            for k in range(no):
                r = ob + k * osz + ref
                n = _tag_name_by_id(m, m.u32(r + rid))
                low = (n or '').lower()
                if (n and (chr(92) + 'weapons' + chr(92)) in chr(92) + low
                        and 'grenade' not in low and 'ammo' not in low):
                    slots.append(r)
                    names[r] = n
            table.setdefault(m.u32(ve), slots)
            if v == 0:
                table.setdefault(0, slots)          # an empty name takes variant 0
        if any(table.values()):
            variants[pi] = table
    out = {}
    co, ce = lay['cr']
    cc = max(0, m.i32(s + co))
    cb = _block_base(m, s + co) if cc else None
    for i in range(cc):
        e = cb + i * ce
        pi = struct.unpack_from('<h', m.data, e)[0]
        table = variants.get(pi)
        if not table:
            continue
        for r in table.get(m.u32(e + lay['vn']), []):   # unknown name: nothing counted
            out.setdefault(r, [names[r], 0])[1] += 1
    return out


def _apply_crate_weapon_swaps(m, game, swaps):
    """Give the picked weapons the same share of the level's CRATE-borne weapons as
    _apply_weapon_swaps gives them of the loose placements. Per pick, child slots are
    taken (largest first, then whichever brings the total nearest the target) until
    rate x total is matched as closely as the slot sizes allow. The reference written
    is the Weapon Palette's own tagref for the pick, so only a weapon the level already
    carries -- and that the loose swap could place -- ever goes on a rack."""
    swaps = _weigh_rates(swaps)
    lay = _MAP_CRATES.get(str(game).strip())
    if not lay:
        return []
    slots = _crate_weapon_slots(m, game)
    total = sum(n for _w, n in slots.values())
    if not total:
        return []
    wl = _MAP_WEAPONS.get(game)
    s = _scnr_base(m)
    poff, pes = wl['palette']
    pc = max(0, m.i32(s + poff))
    pb = _block_base(m, s + poff)
    rid, rsz = lay.get('rid', 0xC), lay.get('rsz', 16)
    # the palette's own tagref for each weapon (it starts rid bytes before the datum)
    pal = {_tag_name_by_id(m, m.u32(pb + i * pes + wl['pal_id_at'])):
           pb + i * pes + wl['pal_id_at'] - rid for i in range(pc)}
    free = dict(slots)                 # slots not yet given to a pick
    out = []
    for tag, rate in (swaps or {}).items():
        if not rate or rate <= 0:
            continue
        _, name = hm.split_tag(tag)
        name = _concrete_tag(m, 'weap', name, pal.keys()) or name
        short = name.rsplit(chr(92), 1)[-1]
        src = pal.get(name)
        if src is None:
            # a weapon this level does not carry at all (a Flamethrower carried into
            # Reach) is a quiet skip; one the map holds but the palette lacks stays a fault
            absent = not m.find_tags('weap', name)
            out.append({'effect': 'crate weapons', 'field': short, 'ok': absent,
                        'skip': absent or None,
                        'reason': ('no such weapon on this level' if absent
                                   else "weapon not in this map's palette")})
            continue
        target = min(total, rate * total)
        got, chosen = 0, []
        for r, (_w, n) in sorted(free.items(), key=lambda kv: -kv[1][1]):
            if abs(target - (got + n)) < abs(target - got):
                chosen.append(r)
                got += n
        for r in chosen:
            m.data[r:r + rsz] = m.data[src:src + rsz]
            free.pop(r)
        out.append({'effect': 'crate weapons', 'field': short, 'ok': True,
                    'skip': not chosen, 'tag': 'hlmt',
                    'old': '%d crate-borne weapons' % total,
                    'new': '%d swapped in (%.0f%%, asked %.0f%%)'
                           % (got, 100.0 * got / total, 100.0 * rate)})
    return out


def _weapon_swap_slots(m, game):
    """The weapon placements a Map Presence swap may TAKE, as indices: the ones that
    spawn (_swap_eligible), without the named weapon markers -- the players' own
    positions (reach_protected_slots) -- and without every Target Locator: an
    objective, not a normal weapon (user, 2026-12-14). ONI Sword Base and Halo 4's
    Infinity gate progress on holding one, and Infinity's script creates its Locator by
    name and hands another over -- a swapped one stops the level.

    ONE list for the swap and for the number the patch window shows before it (review
    FB8), so the two cannot differ. Read off the map as it is: a palette the swap has
    just grown changes nothing here, no placement points at the new entries yet."""
    lay = _MAP_WEAPONS.get(str(game).strip())
    scnr_base = _scnr_base(m)
    if not lay or scnr_base is None:
        return []
    woff, wes = lay['weapons']
    poff, pes = lay['palette']
    N = m.i32(scnr_base + woff)
    if N <= 0:
        return []
    wbase = _block_base(m, scnr_base + woff)
    pbase = _block_base(m, scnr_base + poff)
    _objective = set()
    for i in range(max(0, m.i32(scnr_base + poff))):
        n = _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at']))
        if n and 'target_laser' in str(n).lower():
            _objective.add(i)
    _prot = reach_protected_slots(m, game, block='weapons')
    return [i for i in _swap_eligible(m, wbase, wes, N, game) if i not in _prot
            and struct.unpack_from('<h', m.data, wbase + i * wes
                                   + lay['palette_index'])[0] not in _objective]


def map_weapon_placement_count(m, game):
    """How many weapon placements a Map Presence share is taken of: the ones the swap
    may take (_weapon_swap_slots), NOT every placement of the level -- a rebuilt map
    carries a run of hidden ones (The Silent Cartographer: 14 of 56, The Great Journey:
    5 of 30). The patch window shows it before the patch; the result row names the same
    number ('N spawning placements'). 0 if the game has no known layout."""
    return len(_weapon_swap_slots(m, game))


def _apply_weapon_swaps(m, game, registry, swaps):
    """Replace a fraction of the map's weapon placements with the players' picked
    weapons, scattered evenly. `swaps` = {weap-tag: rate 0..1}. Rounds are set to the
    weapon's VANILLA magazine values (this runs BEFORE the effect ops, so Magazine
    picks don't apply). Weapons absent from the map's Weapon Palette are skipped."""
    swaps = _weigh_rates(swaps)
    out = []
    lay = _MAP_WEAPONS.get(game)
    scnr_base = _scnr_base(m)
    if not lay or scnr_base is None:
        return [{'effect': 'map weapons', 'ok': False, 'reason': 'scnr/layout unavailable'}]
    woff, wes = lay['weapons']
    poff, pes = lay['palette']
    N = m.i32(scnr_base + woff)
    if N <= 0:
        return [{'effect': 'map weapons', 'ok': False, 'reason': 'no weapon placements in map'}]
    wbase = _block_base(m, scnr_base + woff)
    pbase = _block_base(m, scnr_base + poff)
    pcount = m.i32(scnr_base + poff)
    pal = {i: _tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at'])) for i in range(pcount)}
    weap_plug = registry.get('weap')

    # A weapon the level carries but never places loose -- the detachable Machine Gun
    # turret on all nine Halo 3 maps that field the turret (it is placed as a VEHICLE)
    # -- is added to the Weapon Palette first, the same way _apply_equipment_swaps
    # does it for ODST's equipment. The palette layouts match, so its helper is reused.
    # H3-derived maps only, the lookup as much as the append: Halo 1 and Halo 2 have no
    # tag table to read a datum from, so their pick falls to the SAFETY NET row below.
    want = {}
    for tag, rate in (swaps.items() if hasattr(m, 'off2data') else ()):
        if not rate or rate <= 0:
            continue
        _, name = hm.split_tag(tag)
        name = _concrete_tag(m, 'weap', name, pal.values()) or name
        if any(n == name for n in pal.values()):
            continue
        datum = _h3_tag_datum(m, 'weap', name)
        if datum is not None:
            want.setdefault(datum, name)
    if want:
        added = _append_equipment_palette(m, lay, scnr_base, list(want))
        if added is None:
            out.append({'effect': 'map weapons', 'ok': False,
                        'reason': 'no free run to grow the weapon palette'})
        else:
            for datum, idx in added.items():
                pal[idx] = want[datum]
                out.append({'effect': 'map weapons',
                            'field': want[datum].rsplit(chr(92), 1)[-1], 'ok': True,
                            'old': 'not in this level', 'new': 'added to the palette'})

    # only placements a swap may take: no marker, no Target Locator (the patch window
    # counts the same list)
    elig = _weapon_swap_slots(m, game)
    NE = len(elig)
    assign = []          # (palette_index, count, rounds_left, rounds_loaded, short)
    for tag, rate in swaps.items():
        if not rate or rate <= 0:
            continue
        _, name = hm.split_tag(tag)
        name = _concrete_tag(m, 'weap', name, pal.values()) or name
        short = name.rsplit(chr(92), 1)[-1]
        pi = next((i for i, n in pal.items() if n == name), None)
        if pi is None:                          # SAFETY NET: not in the map's palette
            absent = not m.find_tags('weap', name)   # the level has no such weapon at all
            out.append({'effect': 'map weapons', 'field': short, 'ok': absent,
                        'skip': absent or None,
                        'reason': ('no such weapon on this level' if absent
                                   else 'weapon not in this map\'s palette')})
            continue
        # at least ONE per pick (user, 2026-12-10): a share of a level with only 2-3
        # placements rounded to 0 (the Flamethrower on Kikowani, 2026-11-28 run)
        c = max(1, int(round(rate * NE))) if NE > 0 else 0
        if c <= 0:
            out.append({'effect': 'map weapons', 'field': short, 'ok': True, 'skip': True,
                        'reason': 'no placement on this level it could take'})
            continue
        rl = rd = -1
        wb = _weap_base(m, name)
        if wb is not None and weap_plug is not None:
            t = m.read_tag_field(wb, 'Rounds Total Maximum', weap_plug, block='Magazines', index=0)
            l = m.read_tag_field(wb, 'Rounds Loaded Maximum', weap_plug, block='Magazines', index=0)
            rl = int(t) if t is not None else -1
            rd = int(l) if l is not None else -1
        assign.append((pi, c, rl, rd, short))

    # never replace more than NE placements (UI caps the slider sum, this is a guard)
    while sum(a[1] for a in assign) > NE and assign:
        j = max(range(len(assign)), key=lambda k: assign[k][1])
        pi, c, rl, rd, s = assign[j]
        assign[j] = (pi, c - 1, rl, rd, s)

    # NOTE: no BSP/streaming filter here (unlike _apply_equipment_swaps). Weapons are
    # carried by nearly every enemy and marine, so their models stream in essentially
    # every combat zone — i.e. everywhere weapon placements sit — and the streaming gate
    # never bites. Confining to placement BSPs would only under-place a common weapon
    # whose own placements happen to cluster in a few zones.
    slots = {elig[k]: v for k, v in _spread_slots(NE, [(a[0], a[1]) for a in assign]).items()}
    # Never scatter a pick onto a MARKER. It is the player's own loadout position and
    # the starting-equipment pass has already put their choice there; overwriting it
    # would silently swap the item they picked for something else.
    for _pi in list(reach_protected_slots(m, game, block='weapons')):
        slots.pop(_pi, None)
    info = {a[0]: (a[2], a[3], a[4]) for a in assign}
    done = {}
    for slot, pi in slots.items():
        e = wbase + slot * wes
        struct.pack_into('<h', m.data, e + lay['palette_index'], pi)
        rl, rd, short = info[pi]
        if rl >= 0:
            struct.pack_into('<h', m.data, e + lay['rounds_left'], max(-32768, min(32767, rl)))
        if rd >= 0:
            struct.pack_into('<h', m.data, e + lay['rounds_loaded'], max(-32768, min(32767, rd)))
        done[short] = done.get(short, 0) + 1
    for short, n in done.items():
        out.append({'effect': 'map weapons', 'field': short, 'ok': True,
                    'old': f'{NE} spawning placements', 'new': f'{n} swapped in'})
    # a pick that survived rate-rounding but got trimmed to 0 by the N cap
    for _pi, _c, _rl, _rd, short in assign:
        if done.get(short, 0) == 0:
            out.append({'effect': 'map weapons', 'field': short, 'ok': True, 'skip': True,
                        'reason': f'trimmed to 0 (total capped at {NE} placements)'})
    return out


# --- zoom-UI copy: give a scopeless weapon a working scope overlay -----------
# The scope lives in the weapon's HUD tag (H2 nhdt / H1 wphi), reached via the weap
# tag's HUD-interface tagRef. We copy the donor's scope sub-elements into the target
# HUD by growing the relevant block(s). Elements are copied verbatim, so embedded
# tagRefs (scope masks/bitmaps) keep their map-global datums and resolve to the
# donor's art in place.
#
# H1 needs BOTH parts of the scope: the full-screen mask is a "Screen Effect" block
# element (with Mask tagRefs), and the reticle is a "Zoom Overlay" Crosshair. A HUD
# is "scoped" iff it has a Screen Effect. H2's scope is a set of zoom-gated Bitmap
# Widgets (flat), gated on the [Yes]Unit "Zoomed" flag bits. Each source block gives
# a selector (which elements are the scope) and, if its elements carry a child
# reflexive (H1 Crosshair -> Crosshair Overlays), a (child_off, child_elem) to
# relocate into the target's own tag data so the copy owns it (see _selfcontain).
_ZOOM_UI = {
    'Halo 1': {'hud_ref': 0x480, 'id_at': 0xC,
               'scoped_block': 0xAC,       # Screen Effect present => already scoped
               'donor_pref': ('sniper rifle', 'pistol'),
               'blocks': [
                   {'off': 0xAC, 'elem': 0xB8, 'sel': ('all',), 'child': None},        # scope mask
                   {'off': 0x84, 'elem': 0x68, 'sel': ('eq', 0x0, 1),                   # zoom reticle
                    'child': (0x34, 0x6C)},                                            # Crosshair Overlays
               ]},
    'Halo 2': {'hud_ref': 0x2B0, 'id_at': 0x4,
               'scoped_block': None,       # detected via the zoom-gated widget selector
               'donor_pref': ('sniper_rifle', 'beam_rifle', 'battle_rifle'),
               'blocks': [
                   {'off': 0x8, 'elem': 0x64, 'sel': ('and', 0x8, 0b11 << 7), 'child': None},
               ]},
    # H3 and ODST share the chud_definition layout, but NOT the weap layout: ODST moved
    # every late weap field on by 0x10 (HUD Interface 0x408 -> 0x418, Magazines 0x424 ->
    # 0x434, First Person 0x3FC -> 0x40C, Magnification Levels 0x31E -> 0x32E). Checked
    # against both plugins rather than assumed -- reading ODST's offset on a Halo 3 map
    # finds no HUD at all. The scope is NOT a flat block on the HUD like the earlier
    # games': it is Bitmap/Text widgets NESTED inside top-level HUD Widgets, so these use
    # the nested copier below rather than 'blocks'.
    'Halo 3': {'hud_ref': 0x408, 'id_at': 0xC, 'scoped_block': None, 'nested': True,
               'donor_pref': ('sniper_rifle', 'beam_rifle', 'battle_rifle', 'carbine',
                              'spartan_laser', 'rocket_launcher')},
    'Halo 3: ODST': {'hud_ref': 0x418, 'id_at': 0xC, 'scoped_block': None, 'nested': True,
                     'donor_pref': ('sniper_rifle', 'beam_rifle', 'battle_rifle',
                                    'carbine', 'automag', 'smg_silenced')},
    # Reach: the weap plugin names no HUD field, so 0x3C4 was found by scanning every
    # weapon struct for a datum resolving to a chdt (8/8 hit, correctly named). Its
    # chud keeps Halo 3's nested shape but at different offsets, and detects zoom
    # through a trigger rather than a bitfield -- see _CHUD_BLOCKS / _REACH_ZOOM.
    'Halo Reach': {'hud_ref': 0x3C4, 'id_at': 0xC, 'scoped_block': None, 'nested': True,
                   'donor_pref': ('sniper_rifle', 'dmr', 'needle_rifle', 'focus_rifle',
                                  'magnum')},
}

# chud_definition, per the ODSTMCC plugin. A widget's State Data carries "Unit Zoom
# State" at +0x26: bit0 Unzoomed, bit1 Zoom Lvl 1, bit2 Zoom Lvl 2. A widget whose
# every state demands zoom IS the scope. Checked against all twelve ODST weapon HUDs:
# the six scoped ones have such widgets, the six unscoped ones have exactly zero.
_H3_CHUD_WIDGETS = (0x0, 0x50)
_H3_CHUD_BITMAPS = (0x38, 0x54)
_H3_CHUD_TEXTS = (0x44, 0x48)
# Reach kept the nesting but moved and grew every block, so the three are per-game
# rather than module constants. Halo 3 and ODST genuinely share these.
_CHUD_BLOCKS = {
    'Halo 3': {'widgets': (0x0, 0x50), 'bitmaps': (0x38, 0x54), 'texts': (0x44, 0x48)},
    'Halo 3: ODST': {'widgets': (0x0, 0x50), 'bitmaps': (0x38, 0x54), 'texts': (0x44, 0x48)},
    # Reach adds a ROOT block, Compiled Widget Data: one 0x5C entry per bitmap/text
    # child, in widget order (each widget's bitmaps, then its texts), carrying that
    # child's inputs and its compiled state triggers. It is what the engine reads to
    # draw -- a child without an entry never renders. Measured on all 49 HUDs on m10:
    # entries == bitmap + text children, every time.
    'Halo Reach': {'widgets': (0x0, 0xDC), 'bitmaps': (0x98, 0x9C), 'texts': (0xA4, 0x84),
                   'compiled': (0x1C, 0x5C)},
}
# Reach's zoom test: a widget whose 'Yes' State Data carries trigger code 0x55 only
# renders while zoomed. States (0x1C, 0x38) -> 'Yes' States (0x0, 0xC) ->
# Triggers (0x0, 0x8), code in the u32 at +0x4.
_REACH_ZOOM = {'states': (0x1C, 0x38), 'yes': (0x0, 0xC), 'trig': (0x0, 0x8),
               'code_at': 0x4, 'code': 0x55}


def _chud_blocks(game):
    return _CHUD_BLOCKS.get(str(game).strip(), _CHUD_BLOCKS['Halo 3: ODST'])
# ...but State Data is NOT shared. ODST inserted Skull / Survival Round / Wave / Lives
# / Difficulty / Pda ahead of the unit fields, growing the element and pushing Unit
# Zoom State down by 0x10. Using ODST's numbers on a Halo 3 map strides the wrong
# distance and reads the wrong halfword, so no widget ever looks zoom-only and the
# donor search reports "no scoped donor weapon in this map" on every level.
_H3_CHUD_STATE_LAYOUT = {
    'Halo 3': {'states': (0x8, 0x2C), 'zoom_at': 0x16},
    'Halo 3: ODST': {'states': (0x8, 0x3C), 'zoom_at': 0x26},
}
_H3_ZOOM_LEVELS, _H3_UNZOOMED = 0b110, 0b001


def _h3_chud_elems(m, base, blk):
    """File offsets of one chud sub-block's elements."""
    off, esz = blk
    n = m.i32(base + off)
    b = _block_base(m, base + off)
    return [b + i * esz for i in range(max(0, n))] if (b and n > 0) else []


def _reach_zoom_only(m, widget):
    """Reach: does this widget's 'Yes' state demand zoom (trigger code 0x55)?

    Reach dropped Halo 3's Unit Zoom State bitfield for a trigger list, so the test is
    a membership check rather than a mask. Validated against every weapon on m10
    against the ground truth of its own Magnification Levels: 5 scoped all detected,
    22 unscoped all clean.
    """
    z = _REACH_ZOOM
    for sd in _h3_chud_elems(m, widget, z['states']):
        for y in _h3_chud_elems(m, sd, z['yes']):
            for tr in _h3_chud_elems(m, y, z['trig']):
                if m.u32(tr + z['code_at']) == z['code']:
                    return True
    return False


def _h3_zoom_only(m, widget, game='Halo 3: ODST'):
    """True if this widget only ever renders while zoomed -- i.e. it is scope."""
    if str(game).strip() == 'Halo Reach':
        return _reach_zoom_only(m, widget)
    lay = _H3_CHUD_STATE_LAYOUT.get(game) or _H3_CHUD_STATE_LAYOUT['Halo 3: ODST']
    states = _h3_chud_elems(m, widget, lay['states'])
    if not states:
        return False
    for sd in states:
        z = m.u32(sd + lay['zoom_at']) & 0xFFFF
        if not (z & _H3_ZOOM_LEVELS) or (z & _H3_UNZOOMED):
            return False
    return True


# Reach HUD inputs that read the WEAPON's own ammo/energy state (chdt Import Input
# enum: Clip/Total Ammo, Heat, Airstrike Charge, Battery, Airstrike Ammo, Charge). The
# sniper scope carries an ammo meter bound to Clip Ammo Fraction; grafted onto a
# battery weapon (Reach Plasma Rifle, user 2026-09-14) it changed how ammo showed
# while zoomed. A donor's ammo readout is the donor's -- only the overlay is copied.
_REACH_AMMO_INPUTS = frozenset({0x2F, 0x30, 0x32, 0x33, 0x34, 0x3D, 0x42})


def _reach_ammo_child(m, child):
    """Does this Reach bitmap/text widget read ammo? Import Input +0x8, Range +0xA."""
    return any(struct.unpack_from('<H', m.data, child + o)[0] in _REACH_AMMO_INPUTS
               for o in (0x8, 0xA))


def _h3_scope_parts(m, hud_base, game='Halo 3: ODST'):
    """[(widget, [scope bitmaps], [scope texts])] for every widget owning scope."""
    out = []
    B = _chud_blocks(game)
    reach = str(game).strip() == 'Halo Reach'
    for w in _h3_chud_elems(m, hud_base, B['widgets']):
        bms = [b for b in _h3_chud_elems(m, w, B['bitmaps'])
               if _h3_zoom_only(m, b, game) and not (reach and _reach_ammo_child(m, b))]
        txt = [t for t in _h3_chud_elems(m, w, B['texts'])
               if _h3_zoom_only(m, t, game) and not (reach and _reach_ammo_child(m, t))]
        # Reach also marks the OWNING widget, not just its children; Halo 3 never
        # does, so this only ever adds parts where the game really uses them.
        if not bms and not txt and _h3_zoom_only(m, w, game):
            out.append((w, [], []))
            continue
        if bms or txt:
            out.append((w, bms, txt))
    return out


def _h3_copy_scope(m, dst_hud, src_hud, game='Halo 3: ODST'):
    """Append the donor HUD's scope widgets to `dst_hud`. Returns elements copied.

    Only the ARRAYS are newly allocated: a copied element's own child blocks (State,
    Placement, Animation, Render) keep pointing at the donor's data. H3 tag data is one
    contiguous buffer addressed through the partition table, so a pointer into another
    tag resolves the same way -- unlike H1, where _selfcontain has to relocate children
    because that engine will not render a reflexive across tags.

    Each copied top-level widget keeps the donor's own state/placement so the overlay
    lands where the donor put it, but its children are filtered to the scope-only ones,
    so none of the donor's ordinary HUD (its crosshair, its ammo) comes along.
    """
    parts = _h3_scope_parts(m, src_hud, game)
    if not parts:
        return 0
    B = _chud_blocks(game)                 # Reach moved and grew every chud block
    woff, wesz = B['widgets']
    dst_n = max(0, m.i32(dst_hud + woff))
    dst_base = _block_base(m, dst_hud + woff)
    if dst_base is None:
        return 0
    # Reach: every copied child needs its Compiled Widget Data entry too, appended in
    # the same order the children land (after all existing ones), or it never draws.
    comp_new, comp_dst = [], None
    if B.get('compiled'):
        coff, cesz = B['compiled']

        def leaves(hud):
            return [k for w in _h3_chud_elems(m, hud, B['widgets'])
                    for blk in ('bitmaps', 'texts') for k in _h3_chud_elems(m, w, B[blk])]
        src_leaves, src_comp = leaves(src_hud), _h3_chud_elems(m, src_hud, B['compiled'])
        comp_dst = _h3_chud_elems(m, dst_hud, B['compiled'])
        if len(src_comp) != len(src_leaves) or len(comp_dst) != len(leaves(dst_hud)):
            raise ValueError('compiled widget data does not line up with its widgets '
                             '(donor %d/%d, target %d/%d) -- refusing to guess'
                             % (len(src_comp), len(src_leaves),
                                len(comp_dst), len(leaves(dst_hud))))
        at = {k: i for i, k in enumerate(src_leaves)}
        for _, bms, txt in parts:
            comp_new += [src_comp[at[k]] for k in bms + txt]
    sizes = [(dst_n + len(parts)) * wesz]
    for _, bms, txt in parts:
        sizes += [len(bms) * B['bitmaps'][1], len(txt) * B['texts'][1]]
    if comp_new:
        sizes.append((len(comp_dst) + len(comp_new)) * B['compiled'][1])   # reserved LAST
    offs = _h3_reserve(m, [s for s in sizes if s])
    if offs is None:
        return None                       # no slack: caller reports it, nothing written
    it = iter(offs)
    warr = next(it)
    m.data[warr:warr + dst_n * wesz] = m.data[dst_base:dst_base + dst_n * wesz]
    copied = 0
    for i, (w, bms, txt) in enumerate(parts):
        e = warr + (dst_n + i) * wesz
        m.data[e:e + wesz] = m.data[w:w + wesz]
        for (boff, besz), kids in ((B['bitmaps'], bms), (B['texts'], txt)):
            if not kids:
                struct.pack_into('<iI', m.data, e + boff, 0, 0)
                continue
            arr = next(it)
            for j, k in enumerate(kids):
                m.data[arr + j * besz:arr + (j + 1) * besz] = m.data[k:k + besz]
            struct.pack_into('<iI', m.data, e + boff, len(kids), m.off2data(arr))
            copied += len(kids)
    if comp_new:
        carr = next(it)
        coff, cesz = B['compiled']
        for i, c in enumerate(comp_dst + comp_new):
            m.data[carr + i * cesz:carr + (i + 1) * cesz] = m.data[c:c + cesz]
        struct.pack_into('<iI', m.data, dst_hud + coff,
                         len(comp_dst) + len(comp_new), m.off2data(carr))
    # repoint last, so a failure above leaves the HUD untouched
    struct.pack_into('<iI', m.data, dst_hud + woff, dst_n + len(parts), m.off2data(warr))
    return copied


def _selfcontain(m, elem, child):
    """H1: relocate an element's child reflexive block into freshly appended tag
    data and repoint it there, so the copied element owns its child instead of
    pointing into the donor tag (which the H1 engine won't render across tags).
    `child` = (child_reflexive_offset, child_elem_size); None -> element unchanged."""
    if not child:
        return elem
    coff, cesz = child
    cnt = struct.unpack_from('<I', elem, coff)[0]
    ptr = struct.unpack_from('<I', elem, coff + 4)[0]
    if cnt <= 0:
        return elem
    src = (ptr - m.magic) & 0xFFFFFFFF
    new_off = m.append_raw(bytes(m.data[src:src + cnt * cesz]))
    b = bytearray(elem)
    struct.pack_into('<I', b, coff + 4, (new_off + m.magic) & 0xFFFFFFFF)
    return bytes(b)


def _hud_base(m, game, weap_base):
    """Follow a weap tag's HUD-interface tagRef to its HUD tag's base offset."""
    z = _ZOOM_UI[game]
    rid = m.u32(weap_base + z['hud_ref'] + z['id_at'])
    if rid in (0, 0xFFFFFFFF):
        return None
    row = rid & 0xFFFF
    if hasattr(m, 'tag'):                                   # H2: datum row -> tag
        t = m.tag(row)
        return t['base'] if t else None
    b = m.tag_array_off + row * 32                          # H1: tag-array meta_ptr
    off = (m.u32(b + 0x14) - m.magic) & 0xFFFFFFFF
    return off if 0 <= off < len(m.data) else None


def _block_elems(m, hud_base, bs):
    """Elements of one HUD source block matching its selector (list of raw bytes)."""
    cnt = m.i32(hud_base + bs['off'])
    if cnt <= 0:
        return []
    off = _block_base(m, hud_base + bs['off'])
    sel = bs['sel']
    out = []
    for i in range(cnt):
        e = off + i * bs['elem']
        if sel[0] == 'all':
            hit = True
        else:
            val = struct.unpack_from('<H', m.data, e + sel[1])[0]
            hit = (val == sel[2]) if sel[0] == 'eq' else bool(val & sel[2])
        if hit:
            out.append(bytes(m.data[e:e + bs['elem']]))
    return out


def _hud_is_scoped(m, game, hud_base):
    """True if this HUD already renders a scope (so we leave it alone)."""
    z = _ZOOM_UI[game]
    if z.get('nested'):                                    # H3/ODST: a zoom-only widget
        return bool(_h3_scope_parts(m, hud_base, game))
    if z['scoped_block'] is not None:                      # H1: Screen Effect present
        return m.i32(hud_base + z['scoped_block']) > 0
    return bool(_block_elems(m, hud_base, z['blocks'][0]))  # H2: a zoom-gated widget


def _weapons_sharing_hud(m, game, hud_base):
    """Short names of every weapon in the map whose HUD is this tag."""
    if isinstance(getattr(m, 'tags', None), dict):          # H1
        weaps = [(n, off) for (c, n), off in m.tags.items() if c == 'weap']
    else:
        weaps = [(t['name'], t['base']) for t in m.tags
                 if t.get('class') == 'weap' and t.get('base') and t.get('name')]
    out = set()
    for name, wb in weaps:
        try:
            if _hud_base(m, game, wb) == hud_base:
                out.add(str(name).rsplit(chr(92), 1)[-1])
        except Exception:
            continue
    return out


def _zoom_donor(m, game, exclude_hud, prefer=None):
    """The scoped donor weapon to copy from (its HUD base + short name), or
    (None, None). If `prefer` (a weap tag path) names a weapon that is present and
    scoped on this map, it wins; otherwise the best configured/auto donor is used."""
    z = _ZOOM_UI[game]
    if prefer:
        _, pname = hm.split_tag(prefer)
        wb = _weap_base(m, pname)
        if wb is not None:
            hud = _hud_base(m, game, wb)
            if hud is not None and hud != exclude_hud and _hud_is_scoped(m, game, hud):
                return hud, pname.rsplit(chr(92), 1)[-1]
    if isinstance(getattr(m, 'tags', None), dict):          # H1
        weaps = [(n, off) for (c, n), off in m.tags.items() if c == 'weap']
    else:                                                   # H2
        weaps = [(t['name'], t['base']) for t in m.tags
                 if t.get('class') == 'weap' and t.get('base')]
    cands = []
    for name, wb in weaps:
        hud = _hud_base(m, game, wb)
        if hud is None or hud == exclude_hud or not _hud_is_scoped(m, game, hud):
            continue
        cands.append((name, hud))
    if not cands:
        return None, None
    pref = z['donor_pref']
    cands.sort(key=lambda it: (pref.index(it[0].rsplit(chr(92), 1)[-1])
                               if it[0].rsplit(chr(92), 1)[-1] in pref else len(pref)))
    name, hud = cands[0]
    return hud, name.rsplit(chr(92), 1)[-1]


# --- Halo 4: graft a scope into a scopeless weapon's HUD -------------------------
# Halo 4 draws a weapon HUD as a CUI screen (`cusc`), and a scope is not a block of
# widgets the way it is up to Reach. EVERY weapon screen carries an empty
# `scope_container`; a scoped weapon's screen also instantiates a scope TEMPLATE
# screen (battle_rifle_scope, dmr_scope, magnum_scope...) under an
# `animation_container_*` component, and wires the zoom state to it:
#
#   binding  <weapon zoom level> --(long comparison, op 5 against 0)--> zoom_decision
#   binding  zoom_decision -> zoom_on_off, which plays overlay 0's sniper_zoom_in /
#            _out / _initial animations on the container
#
# Measured identical on the BR, DMR and magnum screens on Dawn. A template compiles
# INLINE: its components are copied into the host's Components list tagged with the
# instantiation's index. So the graft copies exactly what the compiler produced for
# the donor -- one Template Instantiation, the container, the expanded template, the
# two decision components, their overlay entries and animations, the bindings and the
# comparison that drive them -- and rebuilds Component Indices, which is sorted by raw
# name stringID. The donor is on the SAME map, so every stringID and tag datum stays
# valid without resolving a single name.
_H4_HUD_REF = 0x4E0
_H4_CUSC = {'templates': (0x1C, 0x10), 'components': (0x28, 0x10),
            'indices': (0x34, 0x8), 'overlays': (0x40, 0x20),
            'bindings': (0x58, 0x14), 'longcmp': (0x64, 0x10)}
_H4_OV_COMPS, _H4_OV_ANIMS, _H4_ANIM_COMPS = (0x8, 0x58), (0x14, 0x1C), (0x10, 0x20)
#: Donor HUD screens, rifle-like first; the first one resident on the map is used.
#: magnum_scope is on all eight campaign maps, so the magnum is the reliable fallback.
_H4_SCOPE_DONORS = ('battle_rifle', 'dmr', 'carbine', 'forerunner_rifle', 'magnum',
                    'sniper_rifle', 'beam_rifle', 'rocket_launcher', 'fuel_rod')
_H4_SCOPE_NAMES = ('scope_container', 'zoom_decision', 'zoom_on_off')
_H4_COMP = struct.Struct('<IIIHh')          # type, name, parent, flags, template index


def _h4_rows(m, base, off, esz):
    """The raw elements of the tagblock at base+off, as bytes."""
    n = m.i32(base + off)
    a = m.data2off(m.u32(base + off + 4)) if n > 0 else None
    if not a:
        return []
    return [bytes(m.data[a + i * esz:a + (i + 1) * esz]) for i in range(n)]


def _h4_row_block(m, row, off, esz):
    """Elements of a tagblock embedded in an element we hold as bytes."""
    n = struct.unpack_from('<i', row, off)[0]
    a = m.data2off(struct.unpack_from('<I', row, off + 4)[0]) if n > 0 else None
    if not a:
        return []
    return [bytes(m.data[a + i * esz:a + (i + 1) * esz]) for i in range(n)]


def _h4_tag_at(m, ref_off):
    """(name, base) of the tag a Halo 4 tagRef at `ref_off` points at, or None."""
    d = m.u32(ref_off + 0xC)
    if d in (0, 0xFFFFFFFF):
        return None
    rows = getattr(m, '_h4_rows_by_index', None)
    if rows is None:
        rows = m._h4_rows_by_index = {t['index']: t for t in m.tags}
    t = rows.get(d & 0xFFFF)
    return (t['name'], t['base']) if t and t.get('base') is not None else None


def _h4_scope_sids(m, names):
    """{name: stringID} for _H4_SCOPE_NAMES, calibrated on a donor's component names.

    A namespace-0 stringID maps to the string table by a per-map offset (6841 on
    Dawn; the Reach lookup ignores it and returns nonsense). Rather than trust one
    measured value, take the offset that lands ALL three names on components the donor
    actually has -- the same calibrate-don't-assume approach as the marker names."""
    tbl = getattr(m, '_h4_string_rows', None)
    if tbl is None:
        tbl = {}
        if m._locate_stringids():
            for i in range(m.str_tbl_count):
                s = m._string_at(i)
                if s and s not in tbl:
                    tbl[s] = i
        m._h4_string_rows = tbl
    want = [tbl.get(n) for n in _H4_SCOPE_NAMES]
    if None in want:
        return None
    d = _h4_sid_offset(m, want)
    if d is not None:
        if all((w - d) in names for w in want):
            return {n: w - d for n, w in zip(_H4_SCOPE_NAMES, want)}
        return None
    for s in names:
        d = want[0] - s
        if all((w - d) in names for w in want[1:]):
            return {n: w - d for n, w in zip(_H4_SCOPE_NAMES, want)}
    return None


def _h4_sid_offset(m, want):
    """The map's stringID -> string-table offset, voted over EVERY weapon HUD screen.

    Calibrating on one screen alone is ambiguous: the sniper and DMR screens fit up to
    fourteen offsets by coincidence (Dawn), and the first fit won -- so those screens
    decoded as nonsense, read as having no donatable scope, and the donor list on the
    extended maps shrank to the battle rifle and the magnum (user, 2026-09-26). The true
    offset (6841 on every campaign map) is the one all screens share."""
    cached = getattr(m, '_h4_sid_off', False)
    if cached is not False:
        return cached
    import collections
    C, U = _H4_CUSC, _H4_COMP.unpack
    votes = collections.Counter()
    seen = set()
    for _name, b in m.find_tags('weap', '*'):
        hud = _h4_tag_at(m, b + _H4_HUD_REF)
        if not hud or hud[1] in seen:
            continue
        seen.add(hud[1])
        names = {U(r)[1] for r in _h4_rows(m, hud[1], *C['components'])
                 if not U(r)[1] >> 19}
        for d in {want[0] - s for s in names
                  if all((w - (want[0] - s)) in names for w in want[1:])}:
            votes[d] += 1
    m._h4_sid_off = votes.most_common(1)[0][0] if votes else None
    return m._h4_sid_off


def _h4_scope_plan(m, tgt, don):
    """What grafting the donor screen's scope into `tgt` appends, or a reason string.
    Reads only; _h4_scope_commit writes."""
    C, U = _H4_CUSC, _H4_COMP.unpack
    dcomp = _h4_rows(m, don, *C['components'])
    tcomp = _h4_rows(m, tgt, *C['components'])
    sid = _h4_scope_sids(m, {U(r)[1] for r in dcomp if not U(r)[1] >> 19})
    if not sid:
        return 'the donor HUD carries no zoom wiring'
    tnames = {U(r)[1] for r in tcomp}
    if sid['zoom_decision'] in tnames:
        return 'already scoped'
    if sid['scope_container'] not in tnames:
        return 'this HUD has no scope container'
    cont = [r for r in dcomp if U(r)[2] == sid['scope_container']]
    if len(cont) != 1:
        return 'the donor scope container holds %d components, not 1' % len(cont)
    kids = {U(r)[4] for r in dcomp if U(r)[2] == U(cont[0])[1]}
    dtemp = _h4_rows(m, don, *C['templates'])
    if len(kids) != 1 or not 0 <= min(kids) < len(dtemp):
        return 'the donor scope is not a template instance'
    td = kids.pop()
    tt = len(_h4_rows(m, tgt, *C['templates']))
    new = [cont[0]]
    for r in dcomp:
        t, n, p, f, ti = U(r)
        if ti == td:
            new.append(_H4_COMP.pack(t, n, p, f, tt))
    drive = {sid['zoom_decision'], sid['zoom_on_off']}
    new += [r for r in dcomp if U(r)[1] in drive]
    moved = {U(r)[1] for r in new}
    if moved & tnames:
        return 'a scope component name is already used in this HUD'
    binds = [r for r in _h4_rows(m, don, *C['bindings'])
             if struct.unpack_from('<I', r, 0xC)[0] in drive]
    for r in binds:
        if struct.unpack_from('<I', r, 4)[0] not in (tnames | moved):
            return 'a zoom binding reads a component this HUD lacks'
    cmps = [r for r in _h4_rows(m, don, *C['longcmp'])
            if struct.unpack_from('<I', r, 0)[0] in drive]
    tgt_ov = _h4_rows(m, tgt, *C['overlays'])
    tkey = {r[:8]: i for i, r in enumerate(tgt_ov)}     # (resolution, theme)
    ov = []
    for r in _h4_rows(m, don, *C['overlays']):
        oc = [x for x in _h4_row_block(m, r, *_H4_OV_COMPS)
              if struct.unpack_from('<I', x, 0)[0] in moved]
        an = [x for x in _h4_row_block(m, r, *_H4_OV_ANIMS)
              if any(struct.unpack_from('<I', c, 0)[0] in moved
                     for c in _h4_row_block(m, x, *_H4_ANIM_COMPS))]
        if not (oc or an):
            continue
        ti = tkey.get(r[:8])
        if ti is None:
            return 'the HUD has no overlay matching the donor scope'
        have = {x[:4] for x in _h4_row_block(m, tgt_ov[ti], *_H4_OV_ANIMS)}
        ov.append((ti, oc, [x for x in an if x[:4] not in have]))
    return {'template': dtemp[td], 'comps': tcomp + new, 'added': len(new),
            'binds': binds, 'cmps': cmps, 'ov': ov}


def _h4_scope_commit(m, tgt, plan):
    """Write a _h4_scope_plan into the target screen. False if there is no room."""
    C = _H4_CUSC
    comps = plan['comps']
    order = sorted((_H4_COMP.unpack(r)[1], i) for i, r in enumerate(comps))
    grows = [(C['templates'][0], _h4_rows(m, tgt, *C['templates']) + [plan['template']]),
             (C['components'][0], comps),
             (C['indices'][0], [struct.pack('<Ihh', n, i, 0) for n, i in order]),
             (C['bindings'][0], _h4_rows(m, tgt, *C['bindings']) + plan['binds'])]
    if plan['cmps']:
        grows.append((C['longcmp'][0], _h4_rows(m, tgt, *C['longcmp']) + plan['cmps']))
    grows = [(tgt + off, rows) for off, rows in grows]
    ovb = m.data2off(m.u32(tgt + C['overlays'][0] + 4))
    for ti, oc, an in plan['ov']:
        e = ovb + ti * C['overlays'][1]
        if oc:
            grows.append((e + _H4_OV_COMPS[0], _h4_rows(m, e, *_H4_OV_COMPS) + oc))
        if an:
            grows.append((e + _H4_OV_ANIMS[0], _h4_rows(m, e, *_H4_OV_ANIMS) + an))
    blobs = [b''.join(rows) for _at, rows in grows]
    got = _h3_reserve(m, [len(b) for b in blobs])
    if got is None:
        return False
    for (at, rows), blob, dest in zip(grows, blobs, got):
        m.data[dest:dest + len(blob)] = blob
        struct.pack_into('<iI', m.data, at, len(rows), m.off2data(dest))
    return True


def _h4_scope_residency_gap(m, hud_name, template_row):
    """How many zone-set pools load the target HUD but NOT every pool-loaded tag of
    the donor scope's template closure (the template screen and its art). 0 = safe.
    Zone data is read once per map. A map the pool reader cannot read returns 0, so
    the graft behaves as before rather than silently vanishing."""
    try:
        import sys as _sys
        tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprint_toolkit')
        if tk not in _sys.path:
            _sys.path.insert(0, tk)
        import h4_pools as P
        cache = getattr(m, '_h4_zone_cache', None)
        if cache is None:
            zb = P.zone_base(m)
            cache = m._h4_zone_cache = {'sets': P.zone_sets(m, zb),
                                        'clo': P.Closure(m, zb),
                                        'idx': {t['name']: t['index'] for t in m.tags
                                                if t.get('name')}}
        sets = cache['sets']
        hi = cache['idx'].get(hud_name)
        if hi is None:
            return 0
        need = {lab for lab, _o in P.tag_sets(m, sets, hi)}
        rid = struct.unpack_from('<I', template_row, 0xC)[0]
        tags, _pages = cache['clo'].of(rid)
        missing = set()
        for t in tags:
            have = {lab for lab, _o in P.tag_sets(m, sets, t['index'])}
            if have:                        # a tag in no pool is not pool-loaded
                missing |= need - have
        return len(missing)
    except SystemExit:
        return 0
    except Exception:
        return 0


def _apply_h4_scope(m, targets, prefer_donor=None, donor_huds=None):
    """Halo 4 zoom UI: give each target weapon's HUD a scope grafted from a scoped
    weapon's HUD on the same map. Rows mirror _apply_zoom_ui's."""
    out = []
    hud_of = {}
    for name, b in m.find_tags('weap', '*'):
        r = _h4_tag_at(m, b + _H4_HUD_REF)
        if r:
            hud_of[name] = r
    by_leaf = {}
    for n, b in hud_of.values():
        by_leaf.setdefault(str(n).rsplit(chr(92), 1)[-1], (n, b))
    auto = [by_leaf[d] for d in (donor_huds or _H4_SCOPE_DONORS) if d in by_leaf]
    if donor_huds is None:
        # Then any other scoped screen the map carries: an extended map may hold a
        # scoped weapon the fixed list does not name.
        for n in scoped_weapons(m, 'Halo 4'):
            if n in hud_of and hud_of[n] not in auto:
                auto.append(hud_of[n])

    def donors_for(name):
        pref = _donor_for(prefer_donor, name)
        first = []
        if pref:
            pd = str(pref).split(' ', 1)[-1] if str(pref).startswith(
                'weap ') else str(pref)
            pd = pd.split('&')[0].strip()           # a joined tag names its variants
            if pd in hud_of:
                first.append(hud_of[pd])
        return first + auto
    names = []
    for tag in targets:
        _, joined = hm.split_tag(tag)
        for part in str(joined).split(' & '):
            part = part.strip()
            if part and part not in names:
                names.append(part)
    done = {}
    for name in names:
        short = name.rsplit(chr(92), 1)[-1]
        row = {'effect': 'zoom UI', 'field': short}
        hud = hud_of.get(name)
        if hud is None:
            out.append(dict(row, ok=True, skip=True,
                            reason='not in this map' if not m.find_tags('weap', name)
                            else 'weapon has no HUD screen'))
            continue
        hudl = str(hud[0]).lower()
        if hudl.startswith(('ui' + chr(92) + 'hud' + chr(92) + 'turrets' + chr(92),
                            'ui' + chr(92) + 'hud' + chr(92) + 'vehicles' + chr(92))):
            # Turret and vehicle-gun screens (user, 2026-09-26): the grafted scope drew
            # all the time, zoomed or not, on every machine gun variant -- the zoom
            # binding the graft copies does not follow a turret's zoom. The Zoom
            # itself still works (first person, magnification); only the overlay goes.
            # HALO 4 ONLY: this is _apply_h4_scope. The other games' turrets still get
            # their scope through _apply_zoom_ui; if the overlay gets in the way there
            # as well, filter turret HUDs out in that function the same way.
            out.append(dict(row, ok=True, skip=True,
                            reason='turret HUD: zooms without a scope overlay (a '
                                   'grafted one showed while not zoomed)'))
            continue
        if hud[0] in done:
            out.append(dict(row, ok=True, skip=True,
                            reason='shares %s, already given a scope'
                                   % str(hud[0]).rsplit(chr(92), 1)[-1]))
            continue
        reason = 'no scoped weapon HUD on this map to copy from'
        unsafe = []
        for dn, db in donors_for(name):
            if db == hud[1]:
                continue
            plan = _h4_scope_plan(m, hud[1], db)
            if isinstance(plan, str):
                reason = plan
                if plan in ('already scoped', 'this HUD has no scope container'):
                    break
                continue
            gap = _h4_scope_residency_gap(m, hud[0], plan['template'])
            if gap:
                # The scope's template screen (and its art) must be loaded wherever
                # this weapon's HUD is, or building the HUD on pickup crashes Halo 4:
                # Composer loads the battle rifle scope in 5 of the 50 zone sets that
                # load the concussion rifle's HUD, and picking that rifle up crashed.
                unsafe.append('%s (%d)' % (str(dn).rsplit(chr(92), 1)[-1], gap))
                reason = ('no scoped weapon here is loaded everywhere this one is, so a '
                          'grafted scope would crash on pickup -- zooms without an '
                          'overlay. Zone sets missing: %s' % ', '.join(unsafe))
                continue
            if not _h4_scope_commit(m, hud[1], plan):
                reason = 'no free space to grow the HUD screen'
                break
            done[hud[0]] = dn
            reason = None
            out.append(dict(row, ok=True, tag='cusc ' + str(hud[0]),
                            old='no scope',
                            new='scope from %s (+%d components)'
                                % (str(dn).rsplit(chr(92), 1)[-1], plan['added'])))
            break
        if reason:
            out.append(dict(row, ok=True, skip=True, reason=reason))
    return out


# "Uses 3rd Person Camera" in the weapon's main Flags, per game (offset, bit), read off
# each MCC plugin. Every CARRIED turret from Halo 3 on sets it and ships no First
# Person block at all; mounted turrets and vehicle guns never set it -- their camera
# comes from the seat. With it set the player's view goes over the shoulder and a
# Zoom card's magnification does nothing, so turret zoom has to drop the bit.
_THIRD_PERSON_BIT = {'Halo 3': (0x18C, 15), 'Halo 3: ODST': (0x19C, 15),
                     'Halo Reach': (0x204, 15), 'Halo 4': (0x2A0, 16)}


def _turret_first_person(m, game, targets):
    """Clear "Uses 3rd Person Camera" on every target weapon (weap tag paths, `&`
    joined variants included) that sets it, so a turret given a Zoom plays in first
    person where the zoom works. Weapons without the bit -- every ordinary gun, and
    mounted turrets -- are left alone and not reported."""
    at = _THIRD_PERSON_BIT.get(str(game).strip())
    if not at:
        return []
    off, bit = at
    names = []
    for tag in targets:
        _, joined = hm.split_tag(tag)
        for part in str(joined).split(' & '):
            part = part.strip()
            if part and part not in names:
                names.append(part)
    out = []
    for name in names:
        wb = _weap_base(m, name)
        if wb is None:
            continue
        v = m.u32(wb + off)
        if not (v >> bit) & 1:
            continue
        struct.pack_into('<I', m.data, wb + off, v & ~(1 << bit) & 0xFFFFFFFF)
        out.append({'effect': 'turret zoom', 'field': name.rsplit(chr(92), 1)[-1],
                    'ok': True, 'old': 'third-person view',
                    'new': 'first-person view, so the Zoom works (the turret has no '
                           'first-person model: only the crosshair shows)'})
    out += _gunner_seats_first_person(m, str(game).strip(), set(names))
    return out


# A MOUNTED gun takes its camera from the vehicle SEAT, not the weapon: the Warthog's
# gun is a child turret vehicle whose seat is flagged Gunner + Third Person Camera, and
# so is the deployed machinegun turret (H3/ODST) and the mounted one (Reach/H4). Per
# game: vehi Weapons block (offset, element size; tagRef datum at +0xC) and Seats block
# (offset, element size; Flags at +0x0, bit 3 Gunner, bit 4 Third Person Camera), all
# read off each MCC plugin. Only GUNNER seats are touched, so drivers and passengers
# keep their view.
_VEHI_WEAPONS = {'Halo 3': (0x24C, 0x10), 'Halo 3: ODST': (0x26C, 0x10),
                 'Halo Reach': (0x42C, 0x14), 'Halo 4': (0x4F8, 0xA8)}
_VEHI_SEATS = {'Halo 3': (0x258, 0xD4), 'Halo 3: ODST': (0x278, 0xD4),
               'Halo Reach': (0x444, 0x12C), 'Halo 4': (0x510, 0x16C)}
_SEAT_GUNNER, _SEAT_THIRD_PERSON = 1 << 3, 1 << 4


def _gunner_seats_first_person(m, game, weapon_names):
    """Clear Third Person Camera on the gunner seat of every vehicle that mounts one
    of `weapon_names` (full weap paths) -- the seat half of turret zoom."""
    wb, sb = _VEHI_WEAPONS.get(game), _VEHI_SEATS.get(game)
    if not (wb and sb and weapon_names):
        return []
    by_index = {t['index']: t.get('name') for t in m.tags
                if isinstance(t, dict) and 'index' in t}
    out = []
    for t in m.tags:
        if not isinstance(t, dict) or t.get('class') != 'vehi' or not t.get('base'):
            continue
        vb = t['base']
        guns = {by_index.get(m.u32(e + 0xC) & 0xFFFF) for e in _h3_chud_elems(m, vb, wb)}
        hit = sorted(n.rsplit(chr(92), 1)[-1] for n in guns if n in weapon_names)
        if not hit:
            continue
        flipped = 0
        for s in _h3_chud_elems(m, vb, sb):
            f = m.u32(s)
            if f & _SEAT_GUNNER and f & _SEAT_THIRD_PERSON:
                struct.pack_into('<I', m.data, s, f & ~_SEAT_THIRD_PERSON)
                flipped += 1
        if flipped:
            out.append({'effect': 'turret zoom',
                        'field': str(t.get('name')).rsplit(chr(92), 1)[-1],
                        'ok': True, 'old': 'third-person gunner seat',
                        'new': 'first-person gunner seat (%d), so the Zoom on %s works'
                               % (flipped, ', '.join(hit))})
    return out


# --- Keep the reticle while zoomed ---------------------------------------------------
# A weapon that cannot zoom in vanilla hides its reticle "while zoomed" -- harmless
# until the patcher gives it a zoom, when the reticle vanishes and only the overlay is
# left. Weapons that zoom in vanilla never carry the restriction (measured: H2 BR and
# sniper, H3/ODST BR and sniper, Reach DMR/sniper/magnum/needle rifle), so lifting it
# everywhere changes exactly the weapons that GAIN a zoom. Per game:
#   Halo 1   crosshair overlay Flags +0x48 bit 6 "Don't Show When Zoomed" (aim
#            crosshairs, type 0). Unused on the maps measured; cleared if a map sets it.
#   Halo 2   crosshair-anchored bitmap widget (Anchor +0x1C == 4): drop Zoom Lvl 1/2
#            (bits 7/8) from [No] Unit Flags +0x10, or Unzoomed (bit 6) from a [Yes]
#            +0x8 that demands nothing else.
#   H3/ODST  widget collection with Scripting Class Crosshair (+0x4 == 2) whose every
#            state is Unit Zoom State "unzoomed only": add both zoom levels.
#   Reach    Special HUD Type "Crosshair and Scope" (+0x4 == 2) shown on trigger 0x54
#            alone: swap it for 0x61, the always-on code the zooming weapons' reticles
#            use -- both in the state trigger and in the widget's own list at +0xC2.
_RETICLE_REACH_UNZOOMED, _RETICLE_REACH_ALWAYS = 0x54, 0x61


def _reticle_edits(m, game, hud):
    """[(offset, struct format, new value)] that lift "hidden while zoomed" from one
    HUD's reticle -- computed from the CURRENT bytes, nothing written.

    Callers gather these for every HUD before applying any: state data can be SHARED
    between HUD tags (measured: Reach's AR shares its reticle triggers with the Falcon
    gun, H3's with the magnum). Writing as it went made every later sharer look already
    done, so Reach's per-widget list at +0xC2 was left at 0x54 while the shared trigger
    it mirrors had been flipped -- and the report named the wrong weapon."""
    ed = []
    if game == 'Halo 1':
        cn = m.i32(hud + 0x84)
        cp = (m.u32(hud + 0x88) - m.magic) & 0xFFFFFFFF
        for i in range(max(0, cn)):
            ce = cp + i * 0x68
            if struct.unpack_from('<H', m.data, ce)[0] != 0:          # aim crosshair only
                continue
            on = m.i32(ce + 0x34)
            op = (m.u32(ce + 0x38) - m.magic) & 0xFFFFFFFF
            for j in range(max(0, on)):
                f = op + j * 0x6C + 0x48
                v = m.u32(f)
                if v & 0x40:
                    ed.append((f, '<I', v & ~0x40))
        return ed
    if game == 'Halo 2':
        n = m.i32(hud + 0x8)
        b = _block_base(m, hud + 0x8) if n > 0 else None
        for i in range(max(0, n) if b else 0):
            e = b + i * 0x64
            if struct.unpack_from('<H', m.data, e + 0x1C)[0] != 4:    # Anchor: Crosshair
                continue
            yes, no = (struct.unpack_from('<H', m.data, e + o)[0] for o in (0x8, 0x10))
            if yes & 0x180:                                           # zoom-only: scope
                continue
            if no & 0x180:
                ed.append((e + 0x10, '<H', no & ~0x180))
            if yes & 0x40:
                ed.append((e + 0x8, '<H', yes & ~0x40))
        return ed
    B = _chud_blocks(game)
    for w in _h3_chud_elems(m, hud, B['widgets']):
        if game == 'Halo Reach':
            if m.data[w + 4] != 2:
                continue
            trs = [tr for sd in _h3_chud_elems(m, w, _REACH_ZOOM['states'])
                   for y in _h3_chud_elems(m, sd, _REACH_ZOOM['yes'])
                   for tr in _h3_chud_elems(m, y, _REACH_ZOOM['trig'])]
            codes = [m.u32(tr + 4) for tr in trs]
            if _RETICLE_REACH_UNZOOMED not in codes or _REACH_ZOOM['code'] in codes:
                continue
            ed += [(tr + 4, '<I', _RETICLE_REACH_ALWAYS) for tr, c in zip(trs, codes)
                   if c == _RETICLE_REACH_UNZOOMED]
            ed += [(w + o, '<H', _RETICLE_REACH_ALWAYS) for o in range(0xC2, 0xDC, 2)
                   if struct.unpack_from('<H', m.data, w + o)[0] == _RETICLE_REACH_UNZOOMED]
            continue
        if struct.unpack_from('<H', m.data, w + 4)[0] != 2:           # Scripting Class
            continue
        lay = _H3_CHUD_STATE_LAYOUT.get(game) or _H3_CHUD_STATE_LAYOUT['Halo 3: ODST']
        states = _h3_chud_elems(m, w, lay['states'])
        zs = [m.u32(sd + lay['zoom_at']) & 0xFFFF for sd in states]
        if not zs or not all((z & _H3_UNZOOMED) and not (z & _H3_ZOOM_LEVELS) for z in zs):
            continue
        ed += [(sd + lay['zoom_at'], '<H', z | _H3_ZOOM_LEVELS) for sd, z in zip(states, zs)]
    return ed


def _weap_zooms(m, wb, plugin):
    """Magnification Levels > 0 -- read AFTER the patch's value edits, so a Zoom card
    counts. None when it cannot be read."""
    if plugin is None:
        return None
    try:
        v = m.read_tag_field(wb, 'Magnification Levels', plugin)
    except Exception:
        return None
    return None if v is None else v > 0


def _reach_yes_triggers(m, w):
    z = _REACH_ZOOM
    return [tr for sd in _h3_chud_elems(m, w, z['states'])
            for y in _h3_chud_elems(m, sd, z['yes'])
            for tr in _h3_chud_elems(m, y, z['trig'])]


def _reticle_widgets(m, game, hud):
    """H3/ODST/Reach: this HUD's crosshair widgets that hide while zoomed, judged from
    the current bytes (so callers judge every HUD before writing any)."""
    B = _chud_blocks(game)
    lay = _H3_CHUD_STATE_LAYOUT.get(game) or _H3_CHUD_STATE_LAYOUT['Halo 3: ODST']
    out = []
    for w in _h3_chud_elems(m, hud, B['widgets']):
        if game == 'Halo Reach':
            if m.data[w + 4] != 2:
                continue
            codes = [m.u32(tr + 4) for tr in _reach_yes_triggers(m, w)]
            if _RETICLE_REACH_UNZOOMED in codes and _REACH_ZOOM['code'] not in codes:
                out.append(w)
            continue
        if struct.unpack_from('<H', m.data, w + 4)[0] != 2:           # Scripting Class
            continue
        zs = [m.u32(sd + lay['zoom_at']) & 0xFFFF for sd in _h3_chud_elems(m, w, lay['states'])]
        if zs and all((z & _H3_UNZOOMED) and not (z & _H3_ZOOM_LEVELS) for z in zs):
            out.append(w)
    return out


def _chud_chain_ptrs(m, game, w):
    """Array pointers under widget `w` that the reticle edit writes into: its state
    array (H3/ODST), or its state -> 'Yes' -> Triggers chain (Reach)."""
    if game == 'Halo Reach':
        z = _REACH_ZOOM
        ptrs = [m.u32(w + z['states'][0] + 4)]
        for sd in _h3_chud_elems(m, w, z['states']):
            ptrs.append(m.u32(sd + z['yes'][0] + 4))
            for y in _h3_chud_elems(m, sd, z['yes']):
                ptrs.append(m.u32(y + z['trig'][0] + 4))
        return [p for p in ptrs if p]
    lay = _H3_CHUD_STATE_LAYOUT.get(game) or _H3_CHUD_STATE_LAYOUT['Halo 3: ODST']
    p = m.u32(w + lay['states'][0] + 4)
    return [p] if p else []


def _unshare_chain(m, game, w):
    """Give widget `w` private copies of the arrays the reticle edit writes, so editing
    them cannot reach a HUD that shares them. True, or None when the map has no slack.
    Only the written branch is copied (Reach's 'Unknown'/'No' states keep pointing at
    the shared data, which nothing here changes)."""
    def arr(field):
        n = max(0, m.i32(field))
        return n, (_block_base(m, field) if n else None)
    if game != 'Halo Reach':
        lay = _H3_CHUD_STATE_LAYOUT.get(game) or _H3_CHUD_STATE_LAYOUT['Halo 3: ODST']
        off, esz = lay['states']
        n, src = arr(w + off)
        if not src:
            return True
        got = _h3_reserve(m, [n * esz])
        if got is None:
            return None
        m.data[got[0]:got[0] + n * esz] = m.data[src:src + n * esz]
        struct.pack_into('<I', m.data, w + off + 4, m.off2data(got[0]))
        return True
    z = _REACH_ZOOM
    (soff, sesz), (yoff, yesz), (toff, tesz) = z['states'], z['yes'], z['trig']
    ns, ssrc = arr(w + soff)
    if not ssrc:
        return True
    plan, sizes = [], [ns * sesz]
    for i in range(ns):
        ny, ysrc = arr(ssrc + i * sesz + yoff)
        trigs = []
        if ysrc:
            sizes.append(ny * yesz)
            for j in range(ny):
                nt, tsrc = arr(ysrc + j * yesz + toff)
                trigs.append((nt, tsrc))
                if tsrc:
                    sizes.append(nt * tesz)
        plan.append((ny, ysrc, trigs))
    got = _h3_reserve(m, sizes)
    if got is None:
        return None
    it = iter(got)
    snew = next(it)                                   # same order as `sizes`
    m.data[snew:snew + ns * sesz] = m.data[ssrc:ssrc + ns * sesz]
    for i, (ny, ysrc, trigs) in enumerate(plan):
        if not ysrc:
            continue
        ynew = next(it)
        m.data[ynew:ynew + ny * yesz] = m.data[ysrc:ysrc + ny * yesz]
        struct.pack_into('<I', m.data, snew + i * sesz + yoff + 4, m.off2data(ynew))
        for j, (nt, tsrc) in enumerate(trigs):
            if not tsrc:
                continue
            tnew = next(it)
            m.data[tnew:tnew + nt * tesz] = m.data[tsrc:tsrc + nt * tesz]
            struct.pack_into('<I', m.data, ynew + j * yesz + toff + 4, m.off2data(tnew))
    struct.pack_into('<I', m.data, w + soff + 4, m.off2data(snew))   # repoint last
    return True


def _reticle_widget_write(m, game, w):
    """Lift the zoom restriction on one (already judged) widget. Idempotent."""
    if game == 'Halo Reach':
        for tr in _reach_yes_triggers(m, w):
            if m.u32(tr + 4) == _RETICLE_REACH_UNZOOMED:
                struct.pack_into('<I', m.data, tr + 4, _RETICLE_REACH_ALWAYS)
        for o in range(0xC2, 0xDC, 2):
            if struct.unpack_from('<H', m.data, w + o)[0] == _RETICLE_REACH_UNZOOMED:
                struct.pack_into('<H', m.data, w + o, _RETICLE_REACH_ALWAYS)
        return
    lay = _H3_CHUD_STATE_LAYOUT.get(game) or _H3_CHUD_STATE_LAYOUT['Halo 3: ODST']
    for sd in _h3_chud_elems(m, w, lay['states']):
        z = m.u32(sd + lay['zoom_at']) & 0xFFFF
        struct.pack_into('<H', m.data, sd + lay['zoom_at'], z | _H3_ZOOM_LEVELS)


def _keep_reticle(m, game, weap_plugin=None):
    """Keep the reticle on screen while zoomed, alongside any scope overlay -- on the
    weapons that ACTUALLY zoom (Magnification Levels > 0, vanilla or given by a card).
    A weapon without its own zoom is left alone: in Halo 2 and Halo 3 its zoom button
    is the binoculars, and a reticle there is wrong.

    HUD state data is SHARED between HUD tags (H3's AR with the magnum, Reach's with the
    Falcon gun), so a zooming HUD whose data is also used by a non-zooming one gets its
    own copy before the edit; data shared only between zooming HUDs is edited in place.
    Every widget is judged before anything is written. Idempotent; one summary row."""
    g = str(game).strip()
    if g == 'Halo 4':
        return [{'effect': 'keep reticle', 'field': 'all weapons', 'ok': True, 'skip': True,
                 'reason': 'Halo 4 draws its HUD as CUI screens -- not supported yet'}]
    if g not in _ZOOM_UI:
        return []
    if isinstance(getattr(m, 'tags', None), dict):                      # H1
        weaps = [(n, off) for (c, n), off in m.tags.items() if c == 'weap']
    else:
        weaps = [(t['name'], t['base']) for t in m.tags
                 if t.get('class') == 'weap' and t.get('base') and t.get('name')]
    huds, zoomers, unread = {}, {}, 0          # hud -> weapon names / zooming names
    for name, wb in weaps:
        try:
            hud = _hud_base(m, g, wb)
        except Exception:
            hud = None
        if hud is None:
            continue
        short = str(name).rsplit(chr(92), 1)[-1]
        huds.setdefault(hud, set()).add(short)
        z = _weap_zooms(m, wb, weap_plugin)
        if z is None:
            unread += 1
        elif z:
            zoomers.setdefault(hud, set()).add(short)
    if not zoomers:
        why = ('could not read Magnification Levels' if unread
               else 'no weapon on this map zooms')
        return [{'effect': 'keep reticle', 'field': 'zooming weapons', 'ok': True,
                 'skip': True, 'reason': why}]
    allowed = set(zoomers)
    kept, unshared, no_room = set(), 0, []
    if g in ('Halo 1', 'Halo 2'):
        # Nothing here is shared (H2: 0 of 14 widget arrays shared on 01b), so plan and
        # write per HUD.
        plan = {h: _reticle_edits(m, g, h) for h in allowed}
        for h, ed in plan.items():
            for off, fmt, val in ed:
                struct.pack_into(fmt, m.data, off, val)
            if ed:
                kept.add(h)
    else:
        targets = {h: _reticle_widgets(m, g, h) for h in allowed}   # judged first
        B = _chud_blocks(g)
        users = {}                                  # array pointer -> chud bases using it
        for t in m.tags:
            if t.get('class') != 'chdt' or not t.get('base'):
                continue
            for w in _h3_chud_elems(m, t['base'], B['widgets']):
                for p in _chud_chain_ptrs(m, g, w):
                    users.setdefault(p, set()).add(t['base'])
        for h, ws in targets.items():
            for w in ws:
                if any(users.get(p, set()) - allowed for p in _chud_chain_ptrs(m, g, w)):
                    if _unshare_chain(m, g, w) is None:
                        no_room.append(', '.join(sorted(zoomers[h])))
                        continue
                    unshared += 1
                _reticle_widget_write(m, g, w)
                kept.add(h)
    rows = []
    if no_room:
        rows.append({'effect': 'keep reticle', 'field': 'shared HUD data', 'ok': False,
                     'reason': 'no free space in the map to give %s its own copy -- '
                               'left unchanged' % '; '.join(no_room)})
    if not kept:
        if not no_room:
            rows.append({'effect': 'keep reticle', 'field': 'zooming weapons', 'ok': True,
                         'skip': True,
                         'reason': 'no zooming weapon here hides its reticle while zoomed'})
        return rows
    names = sorted(set().union(*[zoomers[h] for h in kept]))
    tail = ' (own copy of shared HUD data for %d widget(s))' % unshared if unshared else ''
    rows.insert(0, {'effect': 'keep reticle', 'field': '%d HUD(s)' % len(kept), 'ok': True,
                    'old': 'reticle hidden while zoomed',
                    'new': 'kept while zoomed: ' + ', '.join(names) + tail})
    return rows


# SECOND ZOOM LEVEL (play session 2026-11-21: "weapons that don't have an innate level
# 2 zoom need the HUD copied over"). A Zoom card gives a one-level weapon a second
# stage, but its HUD's scope and reticle are flagged for Zoom Lvl 1 only and vanish at
# level 2. Measured on 010 / sc100: every one-level HUD carries such states (BR 4,
# rocket 8, silenced SMG 5, carbine 1, laser 2, ...); the only HUD with a deliberate
# level-2-only state is the Sniper Rifle's magnification readout, and the Beam Rifle
# has none level-1-only at all. So: on a weapon that ends with 2+ levels and whose HUD
# has NO level-2-only state, every level-1-only state also shows at level 2. Widgets
# and their bitmap / text children all keep State Data at +0x8.
# Halo 1 needs nothing: a zoom overlay (crosshair type 1) picks its sprite by zoom
# level from its bitmap sequence, and all 350 zoom overlays on the ten baselines have
# 2+ sprites (the pistol and rocket launcher share sequence 1 with the sniper rifle),
# so level 2 shows that sequence's second sprite rather than nothing.
def _h3_hud_state_elems(m, game, hud):
    """[element base] of every widget and child carrying State Data in one HUD."""
    B = _chud_blocks(game)
    out = []
    for w in _h3_chud_elems(m, hud, B['widgets']):
        out.append(w)
        for blk in (B['bitmaps'], B['texts']):
            out.extend(_h3_chud_elems(m, w, blk))
    return out


# Halo 2 (nhdt): Bitmap / Text / Screen Effect widgets, each with [Yes] Unit Flags at
# +0x8 and [No] at +0x10; bit 7 = Zoomed (Level 1), bit 8 = Zoomed (Level 2). Measured
# on 03a / 05a: the one-level HUDs (BR, carbine, rocket) have [Yes] level-1-only widgets;
# only the Sniper has a [Yes] level-2-only one. HUD widget blocks are not shared
# between tags in Halo 2 (keep-reticle: 0 of 14 on 01b), so each HUD is written alone.
_H2_HUD_WIDGET_BLOCKS = ((0x8, 0x64), (0x10, 0x54), (0x20, 0x50))
_H2_ZOOM1, _H2_ZOOM2 = 1 << 7, 1 << 8


def _second_zoom_hud_h2(m, weap_plugin):
    if weap_plugin is None:
        return []
    huds, names = {}, {}
    for t in m.tags:
        if t.get('class') != 'weap' or not t.get('base'):
            continue
        try:
            lv = m.read_tag_field(t['base'], 'Magnification Levels', weap_plugin)
            hud = _hud_base(m, 'Halo 2', t['base'])
        except Exception:
            continue
        if hud is None:
            continue
        huds[hud] = max(huds.get(hud, 0), int(lv or 0))
        names.setdefault(hud, set()).add(str(t['name']).rsplit(chr(92), 1)[-1])

    def elems(hud):
        for off, es in _H2_HUD_WIDGET_BLOCKS:
            n = m.i32(hud + off)
            b = _block_base(m, hud + off) if n > 0 else None
            for i in range(n if b else 0):
                yield b + i * es

    def flag(e, o):
        return struct.unpack_from('<H', m.data, e + o)[0]

    done = []
    for hud, lv in huds.items():
        if lv < 2:
            continue
        es = list(elems(hud))
        if any(flag(e, 0x8) & _H2_ZOOM2 and not flag(e, 0x8) & _H2_ZOOM1 for e in es):
            continue                               # designed for level 2 (the Sniper)
        hit = False
        for e in es:
            for o in (0x8, 0x10):
                v = flag(e, o)
                if v & _H2_ZOOM1 and not v & _H2_ZOOM2:
                    struct.pack_into('<H', m.data, e + o, v | _H2_ZOOM2)
                    hit = True
        if hit:
            done.append(hud)
    if not done:
        return []
    return [{'effect': 'second zoom HUD', 'field': '%d HUD(s)' % len(done), 'ok': True,
             'old': 'scope / reticle shown at zoom level 1 only',
             'new': 'also at level 2: ' + ', '.join(sorted(set().union(
                 *[names.get(h, set()) for h in done])))}]


# Reach: zoom is a CONDITION code -- 0x55 zoom level 1, 0x56 zoom level 2 (0x54
# unzoomed, 0x61 always). The engine draws from the COMPILED lists, not the source
# trigger blocks (halo-zoom-ui notes: the graft rendered only once Compiled Widget
# Data was copied too). Two places, both [groups, n1, codes.., n2, codes..]:
#   widget  count u16 at +0xBC, list u16 from +0xC2 (13 slots)
#   child   root Compiled Widget Data (+0x1C, 0x5C): u8 +0x20 = where its second
#           section starts, u8 +0x21 = total, list u16 from +0x22 (29 slots)
# Measured on m10 / m50: a one-level scope compiles to [2, 1,0x55, 1,0x61] (DMR) where the
# Focus Rifle has [2, 2,0x55,0x56, 1,0x61]; only the DMR and Needle Rifle have a group
# with 0x55 and no 0x56, and no HUD has 0x56 without 0x55. Widget arrays are never
# shared between HUD tags; 3 compiled arrays are, which is harmless here (a group gains
# level 2 only on a HUD whose weapon never reaches it unless carded too). The source
# trigger blocks keep 0x55 alone (adding there means growing them); not what draws.
_REACH_ZOOM1, _REACH_ZOOM2 = 0x55, 0x56


def _reach_add_level2(sec):
    """One [groups, n, codes..] section with 0x56 added beside every lone 0x55.
    (new section, changed); a malformed section comes back unchanged."""
    if not sec:
        return sec, False
    ng, out, i, changed = sec[0], [sec[0]], 1, False
    for _g in range(ng):
        if i >= len(sec):
            return sec, False
        k = sec[i]
        grp = list(sec[i + 1:i + 1 + k])
        if len(grp) != k:
            return sec, False
        i += 1 + k
        if _REACH_ZOOM1 in grp and _REACH_ZOOM2 not in grp:
            j = grp.index(_REACH_ZOOM1) + 1
            grp = grp[:j] + [_REACH_ZOOM2] + grp[j:]
            changed = True
        out += [len(grp)] + grp
    return out + list(sec[i:]), changed


def _second_zoom_hud_reach(m, weap_plugin):
    if weap_plugin is None:
        return []
    g = 'Halo Reach'
    B = _chud_blocks(g)
    huds, names = {}, {}
    for t in m.tags:
        if t.get('class') != 'weap' or not t.get('base'):
            continue
        try:
            lv = m.read_tag_field(t['base'], 'Magnification Levels', weap_plugin)
            hud = _hud_base(m, g, t['base'])
        except Exception:
            continue
        if hud is None:
            continue
        huds[hud] = max(huds.get(hud, 0), int(lv or 0))
        names.setdefault(hud, set()).add(str(t['name']).rsplit(chr(92), 1)[-1])

    def u16s(a, n):
        return list(struct.unpack_from('<%dH' % n, m.data, a)) if n > 0 else []

    def widget_list(w):
        n = struct.unpack_from('<H', m.data, w + 0xBC)[0]
        return u16s(w + 0xC2, n) if 0 < n <= 13 else None

    def child_lists(c):
        split, total = m.data[c + 0x20], m.data[c + 0x21]
        if not total or total > 29 or split > total:
            return None
        L = u16s(c + 0x22, total)
        return L[:split], L[split:]

    def aware(hud):
        secs = []
        for w in _h3_chud_elems(m, hud, B['widgets']):
            wl = widget_list(w)
            if wl:
                secs.append(wl)
        for c in _h3_chud_elems(m, hud, B['compiled']):
            cl = child_lists(c)
            if cl:
                secs.extend(cl)
        for sec in secs:
            i = 1
            for _g in range(sec[0] if sec else 0):
                if i >= len(sec):
                    break
                grp = sec[i + 1:i + 1 + sec[i]]
                i += 1 + sec[i]
                if _REACH_ZOOM2 in grp and _REACH_ZOOM1 not in grp:
                    return True
        return False

    plan = {}                                  # address -> ('w'|'c', new bytes)
    done = set()
    for hud, lv in huds.items():
        if lv < 2 or aware(hud):
            continue
        for w in _h3_chud_elems(m, hud, B['widgets']):
            if struct.unpack_from('<H', m.data, w + 0xBE)[0] or \
                    struct.unpack_from('<H', m.data, w + 0xC0)[0]:
                continue                       # an unmeasured layout: leave it
            wl = widget_list(w)
            if not wl:
                continue
            new, ch = _reach_add_level2(wl)
            if ch and len(new) <= 13:
                plan[w] = ('w', new)
                done.add(hud)
        for c in _h3_chud_elems(m, hud, B['compiled']):
            cl = child_lists(c)
            if not cl:
                continue
            a, ca = _reach_add_level2(cl[0])
            b, cb = _reach_add_level2(cl[1])
            if (ca or cb) and len(a) + len(b) <= 29:
                plan[c] = ('c', (a, b))
                done.add(hud)
    for addr, (kind, new) in plan.items():     # planned from untouched bytes, then written
        if kind == 'w':
            struct.pack_into('<H', m.data, addr + 0xBC, len(new))
            m.data[addr + 0xC2:addr + 0xDC] = bytes(0x1A)
            struct.pack_into('<%dH' % len(new), m.data, addr + 0xC2, *new)
        else:
            a, b = new
            m.data[addr + 0x20] = len(a)
            m.data[addr + 0x21] = len(a) + len(b)
            m.data[addr + 0x22:addr + 0x5C] = bytes(0x3A)
            struct.pack_into('<%dH' % (len(a) + len(b)), m.data, addr + 0x22, *(a + b))
    if not done:
        return []
    return [{'effect': 'second zoom HUD', 'field': '%d HUD(s)' % len(done), 'ok': True,
             'old': 'scope / reticle shown at zoom level 1 only',
             'new': 'also at level 2 (%d compiled list(s)): %s' % (len(plan), ', '.join(
                 sorted(set().union(*[names.get(h, set()) for h in done]))))}]


def _second_zoom_hud(m, game, weap_plugin=None):
    """Halo 3 / ODST: extend level-1-only HUD states to level 2 on weapons with 2+
    magnification levels (see above). One summary row; idempotent."""
    g = str(game).strip()
    if g == 'Halo 2':
        return _second_zoom_hud_h2(m, weap_plugin)
    if g == 'Halo Reach':
        return _second_zoom_hud_reach(m, weap_plugin)
    if g not in _H3_CHUD_STATE_LAYOUT or weap_plugin is None:
        return []
    lay = _H3_CHUD_STATE_LAYOUT[g]
    soff, sesz = lay['states']
    za = lay['zoom_at']
    L1, L2 = 0b010, 0b100

    def zooms(sd):
        return m.u32(sd + za) & 0xFFFF

    hud_of, names = {}, {}
    for t in m.tags:
        if t.get('class') != 'weap' or not t.get('base'):
            continue
        try:
            lv = m.read_tag_field(t['base'], 'Magnification Levels', weap_plugin)
            hud = _hud_base(m, g, t['base'])
        except Exception:
            continue
        if hud is None:
            continue
        hud_of.setdefault(hud, 0)
        hud_of[hud] = max(hud_of[hud], int(lv or 0))
        names.setdefault(hud, set()).add(str(t['name']).rsplit(chr(92), 1)[-1])
    # A HUD "uses level 2" when any state shows at level 2 only: leave it as designed.
    aware = set()
    elems = {}
    for t in m.tags:
        if t.get('class') != 'chdt' or not t.get('base'):
            continue
        es = _h3_hud_state_elems(m, g, t['base'])
        elems[t['base']] = es
        if any(zooms(sd) & L2 and not zooms(sd) & L1
               for e in es for sd in _h3_chud_elems(m, e, lay['states'])):
            aware.add(t['base'])
    targets = [h for h, lv in hud_of.items() if lv >= 2 and h not in aware and h in elems]
    # state array pointer -> HUDs using it (judged before anything is written)
    users = {}
    for h, es in elems.items():
        for e in es:
            p = m.u32(e + soff + 4)
            if p:
                users.setdefault(p, set()).add(h)
    plan = []
    for h in targets:
        for e in elems[h]:
            sds = _h3_chud_elems(m, e, lay['states'])
            if any(zooms(sd) & L1 and not zooms(sd) & L2 for sd in sds):
                plan.append((h, e))
    done, unshared, no_room = set(), 0, []
    for h, e in plan:
        p = m.u32(e + soff + 4)
        if users.get(p, set()) & aware:          # shared with a HUD that uses level 2
            if _unshare_chain(m, g, e) is None:
                no_room.append(', '.join(sorted(names.get(h, ()))))
                continue
            unshared += 1
        for sd in _h3_chud_elems(m, e, lay['states']):
            z = zooms(sd)
            if z & L1 and not z & L2:
                struct.pack_into('<H', m.data, sd + za, z | L2)
        done.add(h)
    rows = []
    if no_room:
        rows.append({'effect': 'second zoom HUD', 'field': 'shared HUD data', 'ok': False,
                     'reason': 'no free space to give %s its own copy -- left unchanged'
                               % '; '.join(no_room)})
    if done:
        tail = ' (own copy of shared HUD data for %d element(s))' % unshared if unshared else ''
        rows.insert(0, {'effect': 'second zoom HUD', 'field': '%d HUD(s)' % len(done),
                        'ok': True, 'old': 'scope / reticle shown at zoom level 1 only',
                        'new': 'also at level 2: ' + ', '.join(sorted(set().union(
                            *[names.get(h, set()) for h in done]))) + tail})
    return rows


# Whether a dying player drops the armour ability they carry is a PLAYER TRAIT: matg
# Default Player Traits -> Weapon Traits -> Equipment Drop. Every Reach and Halo 4
# campaign map ships it 1 (Disabled / False), which is why nothing falls on death;
# 2 is Enabled / True. (block offset, element), (child block, element), enum byte.
_EQUIPMENT_DROP = {
    'Halo Reach': ((0x420, 0x3C), (0xC, 0x18), 0x7),
    'Halo 4': ((0x5B0, 0x3C), (0xC, 0x80), 0x61),
}
_EQUIPMENT_DROP_NAMES = {'Halo Reach': ('Unchanged', 'Disabled', 'Enabled'),
                         'Halo 4': ('Unchanged', 'False', 'True')}
# Halo 4 also gates it per ability: eqip Flags (0x2AC) bit 9 "Is Dropped By Player",
# clear on every campaign ability. Grenades and ammo boxes are eqip too and are left
# alone. Reach's eqip has no such bit.
_H4_EQIP_FLAGS, _H4_DROPPED_BY_PLAYER = 0x2AC, 1 << 9
_H4_NOT_ABILITIES = ('grenade', 'ammo_box')


# Reach airstrike definition (`airs`, plain Reach plugin): Batteries block at +0x0,
# element 0x4C; Default Launch Count (Foundation: "Initial Launches") int32 at +0x1C.
_AIRS_BATTERIES, _AIRS_LAUNCH_COUNT = (0x0, 0x4C), 0x1C


def _airs_launch_count(m):
    """Default Launch Count of the map's first airstrike battery, or None."""
    for t in m.tags:
        if isinstance(t, dict) and t.get('class') == 'airs' and t.get('base'):
            for e in _h3_chud_elems(m, t['base'], _AIRS_BATTERIES):
                return struct.unpack_from('<i', m.data, e + _AIRS_LAUNCH_COUNT)[0]
    return None


def _drop_target_locator_gate(m):
    """ONI Sword Base: open the gatehouse without the Target Locator (user, 2026-12-14).

    `f_gatehouse_door_control` waits `(sleep_until (or (>= s_objcon_valley 20)
    (unit_has_weapon (playerN) ...target_laser) x4))` before opening the gatehouse doors,
    and the objcon branch can never come first -- holding a Target Locator is the only way
    through. Map Presence swapped the level's only one (wp_valley_targetlaser) for a Sniper
    Rifle in the 2026-12-12 run and the level could not be finished. The wait is skipped,
    so the doors open once the courtyard is defended; the Locator stays placed and blipped.
    Found by pattern (a sleep_until whose condition tests unit_has_weapon on a
    target_laser tag), so every other level finds nothing and says nothing."""
    import hud_titles as ht
    import reach_scripts as RS
    t = RS._tree(m, _block_base, _scnr_base(m))
    if t is None:
        return []
    parent, _pred = RS._index(t)

    def subtree(i, seen):
        """Every record under the expression at `i` (a call group's children, each
        sibling chain followed)."""
        out = []
        while i not in seen and 0 <= i < t.n:
            seen.add(i)
            r = t.at(i)
            if r is None:
                break
            out.append(r)
            child = r['value'] & 0xFFFF if r['value'] != 0xFFFFFFFF else None
            if child is not None and r['vtype'] != ht.T_FUNCNAME and ht.is_group(t, i, child):
                out += subtree(child, seen)
            nx = r['next']
            if nx == 0xFFFFFFFF:
                break
            i = nx & 0xFFFF
        return out

    # the Target Locator's exact tag datums (index AND salt), so no literal whose low
    # word happens to equal its index can pass for it
    locators = {d for d in (_tag_id_by_name(m, 'weap', p) for p, _b in
                            m.find_tags('weap', '*target_laser*')) if d is not None}
    if not locators:
        return []

    def tests_locator(cond):
        recs = subtree(cond['i'], set())
        return (any(r['vtype'] == ht.T_FUNCNAME and r['string'] == 'unit_has_weapon'
                    for r in recs)
                and any(r['vtype'] != ht.T_FUNCNAME and r['value'] in locators
                        for r in recs))

    def players_tested(cond):
        return sum(1 for r in subtree(cond['i'], set())
                   if r['vtype'] == ht.T_FUNCNAME and r['string'] == 'unit_has_weapon')

    # the GATE asks all four players at once; the four f_train_targetlaser_N hint
    # scripts wait on one player each and are left alone
    gates = [g for g, args in RS._calls(t, 'sleep_until', parent)
             if args and tests_locator(args[0]) and players_tested(args[0]) >= 2]
    if not gates:
        return []
    # ...and the HUD marker on the Locator (user, 2026-12-14): `(if (not (or
    # (unit_has_weapon ... target_laser) ...)) (begin (f_blip_object
    # wp_valley_targetlaser blip_ordnance)))` -- the whole if goes
    blips = [g for g, args in RS._calls(t, 'if', parent)
             if len(args) >= 2 and tests_locator(args[0])
             and any(r['vtype'] == ht.T_FUNCNAME and r['string'] == 'f_blip_object'
                     for r in subtree(args[1]['i'], set()))]
    # the wait first, the marker's if after: an orphaned if still points at the wait,
    # and _skip would then repoint the orphan instead of the live chain
    done = 0
    for g in gates:
        if t.entered(g):
            ht._skip(t, g)
        done += 0 if t.entered(g) else 1
    for g in blips:
        if t.entered(g):
            ht._skip(t, g)
    blips_off = sum(1 for g in blips if not t.entered(g))
    return [{'effect': 'Target Locator gate', 'tag': 'scnr',
             'field': 'gatehouse door (level script)', 'ok': done == len(gates),
             'old': 'opens only once a player holds a Target Locator',
             'new': ('opens once the courtyard is defended' if done == len(gates)
                     else '%d of %d waits removed' % (done, len(gates)))
                    + ('; the Locator is no longer marked' if blips_off else '')}]


def _drop_airstrike_override(m):
    """Take ONI Sword Base's strike-count override out of its level script.

    m20 ships Default Launch Count 3 but plays with 2: its script calls
    `(airstrike_set_launches 2)` four times and the script wins. Scaling those literals
    with the Airstrike card was tried first and measured wrong (user, 2026-09-15:
    Strikes 30 gave 20 on m20, the full 30 on Nightfall, which has no such call). So
    the calls are skipped instead and the airs tag governs m20 like every other map.
    A call that is the only statement of its block cannot be skipped; that one gets the
    tag's own count written in, which comes to the same thing. No other shipped
    mission calls it, so everywhere else this finds nothing and says nothing."""
    import hud_titles as ht
    import reach_scripts as RS
    t = RS._tree(m, _block_base, _scnr_base(m))
    if t is None:
        return []
    parent, _pred = RS._index(t)
    found = RS._calls(t, 'airstrike_set_launches', parent)
    if not found:
        return []
    count = _airs_launch_count(m)
    skipped = written = 0
    for _pass in range(8):                      # adjacent siblings: to a fixed point
        live = [(g, a) for g, a in found if t.entered(g)]
        if not live:
            break
        for g, _a in live:
            ht._skip(t, g)
    for g, args in found:
        if not t.entered(g):
            skipped += 1
            continue
        a = args[0] if args else None
        if count is not None and a is not None and a['vtype'] in (ht.T_SHORT, ht.T_LONG):
            t.set_value(a['i'], count if a['vtype'] == ht.T_LONG
                        else (a['value'] & 0xFFFF0000) | (count & 0xFFFF))
            written += 1
    return [{'effect': 'airstrike launches', 'tag': 'scnr',
             'field': 'airstrike_set_launches (level script)', 'ok': True,
             'old': '%d override call(s)' % len(found),
             'new': '%d removed%s -- the airstrike tag decides'
                    % (skipped, (', %d set to the tag count' % written) if written else '')}]


# Campaign par time, map side: scnr `Campaign Metagame` -> `Time Bonuses` (Time in
# minutes + Score Multiplier). Halo 1 and 2 have no such block, and Halo 4 declares it
# but ships it EMPTY on all ten maps -- for those three the par time is only MCC's
# careerdb.xml (careerdb_patch). (block offset, element), bonuses offset.
_CAMPAIGN_METAGAME = {
    'Halo 3': ((0x72C, 0x10), 0x0),
    'Halo 3: ODST': ((0x76C, 0x1C), 0x0),
    'Halo Reach': ((0x7A0, 0x10), 0x4),
    'Halo 4': ((0x7E4, 0x10), 0x4),
}


def _scale_par_time(m, game, factor):
    """Scale every Time Bonuses threshold of the scenario by `factor`."""
    spec = _CAMPAIGN_METAGAME.get(str(game).strip())
    if not spec or not factor or factor == 1:
        return []
    (blk, es), bon = spec
    scnr = _scnr_base(m)
    old, new = [], []
    for e in _h3_chud_elems(m, scnr, (blk, es)) if scnr is not None else []:
        for b in _h3_chud_elems(m, e, (bon, 0x8)):
            t = struct.unpack_from('<f', m.data, b)[0]
            struct.pack_into('<f', m.data, b, t * factor)
            old.append('%g' % t)
            new.append('%g' % round(t * factor, 3))
    if not old:
        # Silent, not a SKIP row: Halo 4 ships this block empty on every map, and the
        # row read as "the par time was not scaled" while the careerdb row (the one
        # that carries Halo 4's par time) had scaled it.
        return []
    return [{'effect': 'par time', 'tag': 'scnr', 'field': 'Time Bonuses (minutes)',
             'ok': True, 'old': ', '.join(old), 'new': ', '.join(new)}]


def _equipment_drop(m, game):
    """Make players drop their armour ability on death (Reach, Halo 4)."""
    game = str(game).strip()
    spec = _EQUIPMENT_DROP.get(game)
    if not spec:
        return []
    (pt, pt_es), (wt, wt_es), at = spec
    names = _EQUIPMENT_DROP_NAMES[game]
    out = []
    for t in m.tags:
        if not isinstance(t, dict) or t.get('class') != 'matg' or not t.get('base'):
            continue
        for i, e in enumerate(_h3_chud_elems(m, t['base'], (pt, pt_es))):
            for j, w in enumerate(_h3_chud_elems(m, e, (wt, wt_es))):
                old = m.data[w + at]
                m.data[w + at] = 2
                out.append({'effect': 'equipment drop', 'tag': 'matg ' + str(t['name']),
                            'field': 'Default Player Traits[%d] Equipment Drop' % i,
                            'ok': True, 'old': names[old] if old < 3 else old,
                            'new': names[2]})
    if game == 'Halo 4':
        n = 0
        for t in m.tags:
            if not isinstance(t, dict) or t.get('class') != 'eqip' or not t.get('base'):
                continue
            if any(s in str(t['name']).lower() for s in _H4_NOT_ABILITIES):
                continue
            f = struct.unpack_from('<I', m.data, t['base'] + _H4_EQIP_FLAGS)[0]
            if not f & _H4_DROPPED_BY_PLAYER:
                struct.pack_into('<I', m.data, t['base'] + _H4_EQIP_FLAGS,
                                 f | _H4_DROPPED_BY_PLAYER)
                n += 1
        out.append({'effect': 'equipment drop', 'field': 'eqip Is Dropped By Player',
                    'ok': True, 'old': 'clear', 'new': 'set on %d abilities' % n})
    if not out:
        return [{'effect': 'equipment drop', 'field': 'Equipment Drop', 'ok': True,
                 'skip': True, 'reason': 'no player traits in this map\'s globals'}]
    return out


# --- Halo 4: neutral Sentinels become enemies (h4_hostile_sentinels) ---------------
#: Vanilla Halo 4 builds storm_sentinel as the player's ALLY (biped Default Team Player,
#: its squads on team Player) and as a FLYER: a flying sphere body, plus AI flags that
#: only let it stand on firing positions inside nav volumes. The Covenant and ground
#: areas it would fight in have none, so a hostile Sentinel shoots from where it spawns
#: and never moves. Measured in game on Requiem (2026-09-15), the recipe that makes it
#: hunt the player is a GROUND body (biped physics Flying off) with the flying AI flags
#: off. Keep Moving must stay OFF -- it overrides combat and they only wander. The char
#: and biped are shared by every Sentinel on the map, scripted ones included.
_H4_SENTINEL_CHAR = r'objects\characters\storm_sentinel\ai\storm_sentinel'
_H4_SENTINEL_BIPD = r'objects\characters\storm_sentinel\storm_sentinel'
_H4_TEAM_FORERUNNER = 8                  # squad Team and biped Default Team share the enum
#: Which side to put them on is NOT a fixed team: Forerunner reads as neutral on a map
#: that fields no Prometheans (measured on Requiem -- every Sentinel squad went to team
#: Forerunner and they still ignored the player). So copy the side the map's OWN enemies
#: are on, by character folder.
_H4_ENEMY_LEAVES = ('storm_grunt', 'storm_elite', 'storm_jackal', 'storm_hunter',
                    'storm_knight', 'storm_pawn', 'storm_bishop')
_H4_BIPD_DEFAULT_TEAM = 0x1DC            # enum16
_H4_BIPD_PHYSICS_FLAGS, _H4_BIPD_PHYS_FLYING = 0x6D4, 4
_H4_CHAR_GENERAL, _H4_CHAR_GEN_FLYING = 0x6C, 1       # block; General Flags (u32) at +0
_H4_CHAR_MOVEMENT = 0xE4                               # block; Movement Flags (u32) at +0
#: Has Flying Mode and Only Use Aerial Firing Positions. No Override When Firing (19)
#: deliberately STAYS SET: cleared, movement wins every tie and they shoot on the
#: move erratically; set, they stop to fire and then move on (user's call, in game).
_H4_SENTINEL_MOVE_CLEAR = (7, 15)
_H4_SQUADS, _H4_CHAR_PALETTE = (0x3F0, 0x6C), (0x444, 0x10)
_H4_SPAWN_POINTS, _H4_SPAWN_CHAR, _H4_SPAWN_WEAPONS = (0x3C, 0x7C), 0x2E, (0x30, 0x32)
_H4_CELLS = ((0x54, 0x64), (0x60, 0x64))               # Designer, Templated
_H4_CELL_CHAR, _H4_CELL_WEAPONS = 0xC, (0x18, 0x24)    # 8-byte elements, index at +4
#: The AI's own combat range for the beam lives on `ai\generic`'s Weapons Properties row
#: for storm_sentinel_beam (only Sentinels carry it). Vanilla 3-10 m keeps them closing to
#: melee range; 6-14 (inside the row's 15 m maximum) makes them hold off and beam the
#: player, which reads far better in game (user, 2026-09-16).
_H4_CHAR_WEAPONS, _H4_WEAPONS_ELEM = 0x204, 0xCC   # char Weapons Properties block
_H4_WEAPONS_REF, _H4_WEAPONS_COMBAT_RANGE = 0x4, 0x1C   # tagRef; rangef Normal Combat Range
_H4_SENTINEL_BEAM = r'objects\weapons\pistol\storm_sentinel_beam\storm_sentinel_beam'
_H4_SENTINEL_COMBAT_RANGE = (6.0, 14.0)



def _h4_enemy_team(m):
    """The team the map's OWN enemies fight on: the commonest squad Team among squads
    fielding a known enemy species. None when the map fields none."""
    scnr = _scnr_base(m)
    if not scnr:
        return None
    sep = chr(92)
    idx = {t['index']: t for t in m.tags if isinstance(t, dict) and t.get('index') is not None}
    po, pes = _H4_CHAR_PALETTE
    if m.i32(scnr + po) <= 0:
        return None
    pb = _block_base(m, scnr + po)
    enemy_slots = set()
    for i in range(m.i32(scnr + po)):
        nm = str((idx.get(m.u32(pb + i * pes + 0xC) & 0xFFFF) or {}).get('name') or '')
        leaf = nm.rsplit(sep, 1)[-1]
        if any(leaf.startswith(x) for x in _H4_ENEMY_LEAVES):
            enemy_slots.add(i)
    if not enemy_slots:
        return None
    so, ses = _H4_SQUADS
    counts = {}
    for s in range(max(0, m.i32(scnr + so))):
        q = _block_base(m, scnr + so) + s * ses
        used = []
        spo, spes = _H4_SPAWN_POINTS
        for j in range(max(0, m.i32(q + spo))):
            e = _block_base(m, q + spo) + j * spes
            v = m.i16(e + _H4_SPAWN_CHAR)
            if v >= 0:
                used.append(v)
        for co, ces in _H4_CELLS:
            for j in range(max(0, m.i32(q + co))):
                cell = _block_base(m, q + co) + j * ces
                n = max(0, m.i32(cell + _H4_CELL_CHAR))
                cb = _block_base(m, cell + _H4_CELL_CHAR) if n else 0
                used += [x for x in (m.i16(cb + k * 8 + 4) for k in range(n)) if x >= 0]
        if used and all(u in enemy_slots for u in used):
            t = struct.unpack_from('<H', m.data, q + 0x24)[0]
            counts[t] = counts.get(t, 0) + 1
    counts.pop(0, None)                      # Default: inherits the biped, says nothing
    return max(counts, key=counts.get) if counts else None


def _h4_hostile_sentinels(m, game):
    """Halo 4: the map's Sentinels become enemies that move and hunt the player."""
    if str(game).strip() != 'Halo 4':
        return []

    def tag(cls, name):
        return next((t for t in m.tags if isinstance(t, dict) and t.get('class') == cls
                     and t.get('name') == name and t.get('base')), None)
    ch, bp = tag('char', _H4_SENTINEL_CHAR), tag('bipd', _H4_SENTINEL_BIPD)
    if not ch or not bp:
        return [{'effect': 'hostile sentinels', 'field': 'storm_sentinel', 'ok': True,
                 'skip': True, 'reason': 'this map carries no Sentinel'}]
    out = []

    def clear_bits(addr, bits, tagname, label):
        old = struct.unpack_from('<I', m.data, addr)[0]
        new = old
        for bit in bits:
            new &= ~(1 << bit)
        struct.pack_into('<I', m.data, addr, new)
        out.append({'effect': 'hostile sentinels', 'tag': tagname, 'field': label,
                    'ok': True, 'old': hex(old), 'new': hex(new)})

    b = bp['base']
    clear_bits(b + _H4_BIPD_PHYSICS_FLAGS, (_H4_BIPD_PHYS_FLYING,), 'bipd storm_sentinel',
               'Physics Flags (Flying off: a ground body)')
    team = _h4_enemy_team(m) or _H4_TEAM_FORERUNNER
    old = struct.unpack_from('<H', m.data, b + _H4_BIPD_DEFAULT_TEAM)[0]
    struct.pack_into('<H', m.data, b + _H4_BIPD_DEFAULT_TEAM, team)
    out.append({'effect': 'hostile sentinels', 'tag': 'bipd storm_sentinel',
                'field': 'Default Team', 'ok': True, 'old': old, 'new': team})
    c = ch['base']
    for blk, bits, label in (
            (_H4_CHAR_GENERAL, (_H4_CHAR_GEN_FLYING,), 'General Flags (Flying off)'),
            (_H4_CHAR_MOVEMENT, _H4_SENTINEL_MOVE_CLEAR,
             'Movement Flags (flying mode and aerial-only off)')):
        if m.i32(c + blk) > 0:
            clear_bits(_block_base(m, c + blk), bits, 'char storm_sentinel', label)

    # The beam's own AI combat range: the row lives on ai\generic, keyed by weapon, and
    # only Sentinels carry the beam, so nothing else is touched.
    gen = tag('char', r'ai' + chr(92) + 'generic')
    beam = tag('weap', _H4_SENTINEL_BEAM)
    if gen and beam and m.i32(gen['base'] + _H4_CHAR_WEAPONS) > 0:
        wb = _block_base(m, gen['base'] + _H4_CHAR_WEAPONS)
        for i in range(m.i32(gen['base'] + _H4_CHAR_WEAPONS)):
            e = wb + i * _H4_WEAPONS_ELEM
            if m.u32(e + _H4_WEAPONS_REF + 0xC) & 0xFFFF != beam['index']:
                continue
            old_r = struct.unpack_from('<ff', m.data, e + _H4_WEAPONS_COMBAT_RANGE)
            struct.pack_into('<ff', m.data, e + _H4_WEAPONS_COMBAT_RANGE,
                             *_H4_SENTINEL_COMBAT_RANGE)
            out.append({'effect': 'hostile sentinels', 'tag': 'char ai' + chr(92) + 'generic',
                        'field': 'Normal Combat Range [storm_sentinel_beam]', 'ok': True,
                        'old': '%g-%g' % old_r, 'new': '%g-%g' % _H4_SENTINEL_COMBAT_RANGE})
            break

    # Squads: every squad that fields ONLY Sentinels goes hostile, and its Sentinel
    # entries lose their squad weapon so they carry their own beam. A squad mixing a
    # Sentinel with anyone else is left alone -- flipping it would turn its others too.
    scnr = _scnr_base(m)
    if not scnr:
        return out
    po, pes = _H4_CHAR_PALETTE
    slots = set()
    if m.i32(scnr + po) > 0:
        pb = _block_base(m, scnr + po)
        slots = {i for i in range(m.i32(scnr + po))
                 if m.u32(pb + i * pes + 0xC) & 0xFFFF == ch['index']}
    so, ses = _H4_SQUADS
    moved = mixed = weapons = 0
    nsq = max(0, m.i32(scnr + so)) if slots else 0
    sqb = _block_base(m, scnr + so) if nsq else 0
    for s in range(nsq):
        q = sqb + s * ses
        used, sentinel_weapons = [], []
        spo, spes = _H4_SPAWN_POINTS
        for j in range(max(0, m.i32(q + spo))):
            e = _block_base(m, q + spo) + j * spes
            ci = m.i16(e + _H4_SPAWN_CHAR)
            if ci >= 0:
                used.append(ci)
                if ci in slots:
                    sentinel_weapons += [e + o for o in _H4_SPAWN_WEAPONS]
        for co, ces in _H4_CELLS:
            for j in range(max(0, m.i32(q + co))):
                cell = _block_base(m, q + co) + j * ces
                n = max(0, m.i32(cell + _H4_CELL_CHAR))
                cb0 = _block_base(m, cell + _H4_CELL_CHAR) if n else 0
                chars = [x for x in (m.i16(cb0 + k * 8 + 4) for k in range(n)) if x >= 0]
                used += chars
                if chars and all(x in slots for x in chars):
                    for wo in _H4_CELL_WEAPONS:
                        wn = max(0, m.i32(cell + wo))
                        wb = _block_base(m, cell + wo) if wn else 0
                        sentinel_weapons += [wb + k * 8 + 4 for k in range(wn)]
        if not any(x in slots for x in used):
            continue
        if not all(x in slots for x in used):
            mixed += 1
            continue
        if struct.unpack_from('<H', m.data, q + 0x24)[0] != team:
            struct.pack_into('<H', m.data, q + 0x24, team)
            moved += 1
        for w in sentinel_weapons:
            if m.i16(w) != -1:
                struct.pack_into('<h', m.data, w, -1)
                weapons += 1
    out.append({'effect': 'hostile sentinels', 'tag': 'scnr', 'field': 'Sentinel squads',
                'ok': True, 'old': 'ally / neutral',
                'new': '%d moved to team %d (the enemy side this map uses), %d squad '
                       'weapons cleared%s' % (moved, team, weapons,
                                              ', %d mixed squad(s) left alone' % mixed
                                              if mixed else '')})
    return out


def _donor_for(prefer_donor, name):
    """The donor asked for one target weapon. `prefer_donor` is a weap tag path (one
    donor for every target, the old patcher-wide choice) or a dict {target weap path:
    donor weap tag} from the per-card choice; a target the dict does not name, or maps
    to None, gets the automatic donor."""
    if isinstance(prefer_donor, dict):
        return prefer_donor.get(name)
    return prefer_donor


def scoped_weapons(m, game):
    """Weap tag paths on this map whose HUD carries a scope that the zoom UI can copy.
    It reads the map, so an extended map offers every scoped weapon it has, not just
    the ones on a fixed list."""
    game = str(game).strip()
    out = []
    if game == 'Halo 4':
        C, U = _H4_CUSC, _H4_COMP.unpack
        for name, b in m.find_tags('weap', '*'):
            hud = _h4_tag_at(m, b + _H4_HUD_REF)
            if not hud:
                continue
            comps = _h4_rows(m, hud[1], *C['components'])
            sid = _h4_scope_sids(m, {U(r)[1] for r in comps if not U(r)[1] >> 19})
            if not (sid and sid['zoom_decision'] in {U(r)[1] for r in comps}):
                continue
            # Only a screen _h4_scope_plan can copy from: ONE component under the
            # scope container, instancing ONE template. Measured on Dawn, that is the
            # battle rifle and the magnum; the other scoped screens (sniper, beam
            # rifle, carbine, DMR...) wire their scope some other way.
            cont = [r for r in comps if U(r)[2] == sid['scope_container']]
            if len(cont) != 1:
                continue
            kids = {U(r)[4] for r in comps if U(r)[2] == U(cont[0])[1]}
            if len(kids) == 1 and 0 <= min(kids) < len(_h4_rows(m, hud[1], *C['templates'])):
                out.append(name)
        return out
    if game not in _ZOOM_UI:
        return out
    if isinstance(getattr(m, 'tags', None), dict):          # H1
        weaps = [(n, off) for (c, n), off in m.tags.items() if c == 'weap']
    else:
        weaps = [(t['name'], t['base']) for t in m.tags
                 if t.get('class') == 'weap' and t.get('base')]
    for name, wb in weaps:
        hud = _hud_base(m, game, wb)
        if hud is not None and _hud_is_scoped(m, game, hud):
            out.append(name)
    return out


def _apply_zoom_ui(m, game, targets, prefer_donor=None):
    """Give each target weapon (weap tag paths) a scope if its HUD lacks one, by
    copying every scope source block from a donor weapon on the map. `prefer_donor`
    (a weap tag path) is used when present + scoped, else an auto donor. Idempotent:
    a HUD already scoped (vanilla, or shared with a weapon patched earlier this run)
    is left alone."""
    if str(game).strip() == 'Halo 4':
        # No chud in Halo 4: the HUD is a cusc screen and the scope a template
        # instance inside it, so it has its own grafter (see _apply_h4_scope).
        return _apply_h4_scope(m, targets, prefer_donor=prefer_donor)
    z = _ZOOM_UI.get(game)
    out = []
    if not z:
        return out
    grown = set()
    # A Zoom effect's tag may name SEVERAL weapons ("weap a & b") -- ODST's plasma
    # rifle is `plasma_rifle & plasma_rifle_red`, and every other consumer splits on
    # ' & '. Looking the joined string up as one tag name matched nothing, so the
    # variant tags never got a scope even though their Zoom fields were patched.
    names = []
    for tag in targets:
        _, joined = hm.split_tag(tag)
        for part in str(joined).split(' & '):
            part = part.strip()
            if part and part not in names:
                names.append(part)
    for name in names:
        short = name.rsplit(chr(92), 1)[-1]
        wb = _weap_base(m, name)
        if wb is None:
            out.append({'effect': 'zoom UI', 'field': short, 'ok': False,
                        'reason': 'weapon not in this map'})
            continue
        hud = _hud_base(m, game, wb)
        if hud is None:
            out.append({'effect': 'zoom UI', 'field': short, 'ok': False,
                        'reason': 'weapon has no HUD interface'})
            continue
        if hud in grown or _hud_is_scoped(m, game, hud):
            out.append({'effect': 'zoom UI', 'field': short, 'ok': True, 'skip': True,
                        'old': short, 'new': 'already has a scope — unchanged'})
            continue
        donor_hud, donor = _zoom_donor(m, game, exclude_hud=hud,
                                       prefer=_donor_for(prefer_donor, name))
        if donor_hud is None:
            out.append({'effect': 'zoom UI', 'field': short, 'ok': False,
                        'reason': 'no scoped donor weapon in this map'})
            continue
        if z.get('nested'):
            try:
                copied = _h3_copy_scope(m, hud, donor_hud, game)
            except ValueError as e:
                out.append({'effect': 'zoom UI', 'field': short, 'ok': False,
                            'reason': str(e)})
                continue
            if copied is None:
                out.append({'effect': 'zoom UI', 'field': short, 'ok': False,
                            'reason': 'no free space in the map to grow the HUD'})
                continue
        else:
            copied = 0
            for bs in z['blocks']:
                elems = _block_elems(m, donor_hud, bs)
                if not elems:
                    continue
                if bs['child']:            # relocate each element's child sub-block
                    elems = [_selfcontain(m, e, bs['child']) for e in elems]
                m.grow_block(hud, bs['off'], bs['elem'], elems)
                copied += len(elems)
        grown.add(hud)
        # A HUD tag is shared by every weapon that points at it, so the scope lands on
        # all of them. Say so rather than letting it surprise: in ODST the restored
        # magnum rides on the Mauler's HUD until a dedicated ui\chud\magnum exists.
        also = sorted(_weapons_sharing_hud(m, game, hud) - {short})
        shared = (' — also scopes %s (shared HUD)' % ', '.join(also)) if also else ''
        out.append({'effect': 'zoom UI', 'field': short, 'ok': True, 'old': short,
                    'new': f'scope copied from {donor} ({copied} element(s)){shared}'})
    return out


# --- Sprint (New Features / Experimental) ----------------------------------
# Tunes a map that was BUILT with the sprint mod (invisible weapon + the
# global_scripts sprint.hsc). All of it is field/byte edits, no rebuild:
#   speed%      matg Run/Sneak Forward, and every player-held weapon's Forward
#               Movement Penalty (the sprint weapon alone stays at 0, so holding
#               it = full speed). Normal movement is unchanged.
#   duration    sprint_ticks   short global   (seconds * 30)
#   cooldown    sprint_cooldown short global   (seconds * 30)
#   enabled     sprint_enabled  boolean global (the master gate)
# See halo1-sprint-from-scratch memory for the storage format.
_SPRINT_STOCK_RUN, _SPRINT_STOCK_SNEAK = 2.25, 0.9
_SPRINT_WEAP = 'weapons\\sprint\\sprint'
_SPRINT_AI_ONLY = ('weapons\\energy sword\\energy sword',
                   'weapons\\fuel rod gun\\hunter fuel rod')


def _sprint_player_held(name):
    """Weapons the player can carry on foot get the movement penalty. Vehicle
    guns and AI-only weapons must stay at 0 or they'd sprint permanently."""
    return not name.startswith('vehicles\\') and name not in _SPRINT_AI_ONLY


def set_global(m, name, value):
    """Patch a Halo 1 script-global's init value in a built map, by name, no
    rebuild. scnr Globals block (0x4A8, elem 0x5C): each global's Init Expression
    Index (@0x28) indexes the Script Syntax Data blob (dataref @0x474; 56-byte
    header, then 20-byte nodes). Value TYPE is int16 @node+0x04 (5=bool, 6=real,
    7=short, 8=long); the constant is at node+0x10 (bool=1 byte, short=int16,
    real=f32, long=i32). Returns (old, new) or None if the global is absent.

    Halo 2 keeps its globals somewhere else entirely, so those go through h2_tune."""
    if _is_h2_map(m):
        return _h2_global(m, name, value, write=True)
    scnr = next((k for k in m.tags if k[0] == 'scnr'), None)
    if scnr is None:
        return None
    meta = m.tags[scnr]
    syn = (m.u32(meta + 0x474 + 12) - m.magic) & 0xFFFFFFFF
    cnt = m.i32(meta + 0x4A8)
    ptr = (m.u32(meta + 0x4A8 + 4) - m.magic) & 0xFFFFFFFF
    for i in range(cnt):
        b = ptr + i * 0x5C
        if m._cstr(b) != name:
            continue
        node = m.u32(b + 0x28) & 0xFFFF
        nb = syn + 56 + node * 20
        vtype = struct.unpack_from('<h', m.data, nb + 0x04)[0]
        off = nb + 0x10
        if vtype == 5:                                   # boolean: 1 byte
            old = m.data[off]; m.data[off] = 1 if value else 0
            return old, m.data[off]
        if vtype == 6:                                   # real
            old = struct.unpack_from('<f', m.data, off)[0]
            struct.pack_into('<f', m.data, off, float(value)); return old, float(value)
        if vtype == 8:                                   # long
            old = struct.unpack_from('<i', m.data, off)[0]
            struct.pack_into('<i', m.data, off, int(value)); return old, int(value)
        old = struct.unpack_from('<h', m.data, off)[0]   # short (default)
        struct.pack_into('<h', m.data, off, int(value)); return old, int(value)
    return None


def read_global(m, name):
    """Read a script-global's init value by name. Same layout as set_global.
    Returns the value, or None if the global isn't in this map."""
    if _is_h2_map(m):
        return _h2_global(m, name)
    scnr = next((k for k in m.tags if k[0] == 'scnr'), None)
    if scnr is None:
        return None
    meta = m.tags[scnr]
    syn = (m.u32(meta + 0x474 + 12) - m.magic) & 0xFFFFFFFF
    cnt = m.i32(meta + 0x4A8)
    ptr = (m.u32(meta + 0x4A8 + 4) - m.magic) & 0xFFFFFFFF
    for i in range(cnt):
        b = ptr + i * 0x5C
        if m._cstr(b) != name:
            continue
        nb = syn + 56 + (m.u32(b + 0x28) & 0xFFFF) * 20
        vtype = struct.unpack_from('<h', m.data, nb + 0x04)[0]
        off = nb + 0x10
        if vtype == 5:
            return bool(m.data[off])
        if vtype == 6:
            return struct.unpack_from('<f', m.data, off)[0]
        if vtype == 8:
            return struct.unpack_from('<i', m.data, off)[0]
        return struct.unpack_from('<h', m.data, off)[0]
    return None


# Flashlight-key abilities, matching sprint.hsc's ability0/ability1 selector.
_ABILITY_IDS = {'none': 0, 'sprint': 1, 'overshield': 2, 'camo': 3, 'regeneration': 4}

# Camo's duration is not a script global: it's the Powerup Time on the camo equipment
# tag (stock 45s), mirrored into the script's camo window. Cooldown is separate and
# starts when that window ends, so a full cycle is duration + cooldown.
_CAMO_TAG = 'powerups\\active camouflage'
_CAMO_SECONDS = 5.0
_CAMO_COOLDOWN_TICKS = 900      # 30s

# --- per game ------------------------------------------------------------------
# The two games' ability scripts were written years apart and do NOT share names or
# shape. Halo 1 selects an ability PER PLAYER (ability0/ability1) and gives each its own
# cooldown; Halo 2 runs one ability for both players (ab_kind) behind a single
# ab_cooldown, and has no separate overshield duration. Only vit_max, medi_rate,
# medi_ticks, sprint_ticks, camo_ticks and the fx_* set are spelled the same.
_SPRINT_WEAP_BY_GAME = {
    'Halo 1': _SPRINT_WEAP,
    # H2 already shipped an invisible token -- the weapon melee-only characters carry.
    'Halo 2': 'objects\\weapons\\melee\\unarmed\\unarmed',
}
_CAMO_TAG_BY_GAME = {
    'Halo 1': _CAMO_TAG,
    'Halo 2': 'objects\\powerups\\active_camouflage\\active_camouflage',
}
# Halo 1 global name -> the Halo 2 script's name, or None where H2 has no counterpart
# and the write is simply dropped.
#
# Nearly identity now: the per-player rewrite (h2_genscript.py) put the H2 script on H1
# naming, so ability0/ability1, os_shield, os_ticks and the four separate cooldowns all
# exist under their H1 names. Only the two H1 bookkeeping globals have no H2 twin.
#
# Maps built BEFORE that rewrite still carry the old shared names (ab_kind, ab_shield,
# ab_cooldown). They are handled in _apply_sprint by falling back to ab_kind rather than
# by aliasing here, so a stale deployed map keeps working and just runs one ability for
# both players.
_GLOBAL_ALIASES_H2 = {
    'medi_heal': None,      # H2 heals purely from medi_rate
    'os_body': None,        # H1-only, and unused there too
}


def _is_h2_map(m):
    """Halo 2 maps get the second-gen parser, which is also how the script globals are
    laid out differently -- see _h2_global()."""
    return type(m).__name__ == 'Halo2Map'


def _h2_tune():
    """Imported lazily: h2_tune imports THIS module, so a top-level import would be
    circular."""
    import importlib
    import sys as _sys
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprint_toolkit')
    if here not in _sys.path:
        _sys.path.insert(0, here)
    return importlib.import_module('h2_tune')


def _h2_global(m, name, value=None, write=False):
    """Read or write a Halo 2 script global, going through h2_tune so the second-gen
    layout lives in exactly one place (globals at scnr+0x1C0 elem 0x28, and the syntax
    node table at scnr+0x23C -- NOT the 0x1A8 the Assembly plugin lists)."""
    name = _GLOBAL_ALIASES_H2.get(name, name)
    if name is None:
        return None
    t = _h2_tune()
    if t.read_global(m, name) is None:
        return None
    if not write:
        return t.read_global(m, name)
    old = t.read_global(m, name)
    return old, t.write_global(m, name, value)

# The engine's absolute vitality scale, measured in-game: a full body/shield is 75
# units. object_set_shield's argument is in 1/75 units (so x3 overshield = 3/75), and
# regeneration's per-tick write-back must scale the [0,1] getters by exactly this.
_VIT_MAX = 75.0
_OS_SHIELD_BASE = 1.0 / _VIT_MAX

# ...but only in Halo 1. Measured the same way in Halo 2 (no health bar there, so the
# SHIELD is the instrument: x1/x2/x3 came out at 0.01425/0.0285/0.04275, i.e. 1/70) the
# scale is 70. Close enough to 75 to look plausible and wrong enough to drift, so
# nothing measured in one game may be assumed to carry to the other.
_VIT_MAX_BY_GAME = {'Halo 1': 75.0, 'Halo 2': 70.0}

# Regeneration plays a pulsing effect so the ability is legible -- essential in H2,
# which shows no health at all, and clearer than a creeping bar in H1. The effect ids
# are per game (different tag sets entirely) and were picked by testing every
# candidate in-game; see the tables in sprint.hsc / global_scripts.hsc. Only
# self-contained effects show on a player: impact/contact and weapon effects resolve
# against a surface or their own markers and silently draw nothing.
# 'kind'/'every' drive the regeneration pulse; 'ready' is the burst fired when a
# cooldown expires, which is a different shape of cue and wanted a different effect in
# both games. All four ids were chosen by walking candidate ladders in-game.
_FX_BY_GAME = {
    'Halo 1': {'kind': 5, 'every': 10,      # cyborg shield depletion
               'ready': 30, 'ready_n': 3, 'ready_gap': 5},    # jackal shield depletion
    'Halo 2': {'kind': 8, 'every': 45,      # regret teleport
               'ready': 2, 'ready_n': 3, 'ready_gap': 10},    # elite shield recharge
}


def _vit_max(game):
    return _VIT_MAX_BY_GAME.get(str(game).strip(), _VIT_MAX)


def _sprint_null_ref(m, base, roff):
    struct.pack_into('<I', m.data, base + roff + 0, 0xFFFFFFFF)
    struct.pack_into('<I', m.data, base + roff + 12, 0xFFFFFFFF)


# --- Halo 4 sprint restore -----------------------------------------------------
# Halo 4 sprints without an ability. matg `Default Player Traits / Movement Traits /
# Sprint Usage` ships as 2 (True), and that one enum is what gives every player sprint
# from the first frame; the sprint EQUIPMENT tag survives in the cache and still
# declares a real Sprint ability, but it grants the same trait and reads the same matg
# numbers, so it owns nothing of its own except the energy meter.
#
# WHAT THIS DOES AND DELIBERATELY DOES NOT DO. Restoring sprint as an ability is partly
# level work -- placing the pickup, which is Sapien's job, not a byte patch's -- and the
# toolkit is moving off starting-profile writes towards SPAWNING equipment and weapons
# (Reach is already there). So this pass does the two things that are tag-side and
# would otherwise block that work:
#
#   1. turn innate sprint off, so an ability has something to give back;
#   2. give the sprint equipment its HUD, which it ships WITHOUT. Every Halo 4 ability
#      that displays a meter points `HUD Screen Reference` at
#      `ui\hud\equipment\shared\equipment_template`; sprint's is NULL, and so are
#      its `Energy Charged Effect` and `Unable To Activate Sound`. Nothing has to be
#      imported -- the template is already resident on all three maps that carry the
#      sprint tag, referenced by the Thruster Pack and Active Camo -- so the fix is to
#      copy those references off whichever ability on this map already has them.
_H4_TRAIT_ON, _H4_TRAIT_OFF = 2, 1          # the enum is 0 Unchanged / 1 False / 2 True
_H4_SPRINT_EQIP = ('objects' + chr(92) + 'equipment' + chr(92) + 'sprint' + chr(92)
                   + 'sprint')
# Donors for the HUD references, in preference order -- abilities that are known to
# display correctly. The DONOR is asked rather than a path being hardcoded, so a map
# that ships a different template still gets a consistent one.
_H4_HUD_DONORS = ('storm_thruster_pack_pve', 'storm_active_camo', 'storm_jet_pack',
                  'storm_forerunner_vision_pve')
# eqip root tagRefs that carry an ability's presentation. Offsets come from the plugin,
# not from here; these are the field names.
_H4_HUD_FIELDS = ('HUD Screen Reference', 'Energy Charged Effect',
                  'Unable To Activate Sound')
_H4_REF_FILL = 0xCD                         # what Halo 4 leaves in a tagRef's middle 8
# Chief's biped has a named `Hero Assist Equipment` tagRef, pointed at `hero_assist` on
# every campaign map. Pointing it at sprint was tried as a way to hand the player the
# ability and is DROPPED: in game Chief did not hold it, and hero_assist cannot be
# spawned to learn what it does. Sprint comes back through placed equipment instead.
# The two constants stay because sprint_toolkit/h4_hero_assist_icon_test.py uses them.
_H4_CHIEF_BIPD = ('objects' + chr(92) + 'characters' + chr(92) + 'storm_masterchief'
                  + chr(92) + 'storm_masterchief')
_H4_HERO_ASSIST_FIELD = 'Hero Assist Equipment'
_EQIP_MAGIC = 0x65716970                    # 'eqip', stored reversed like _WEAP_MAGIC


def _h4_tag_ident(m, cls, name):
    """The ident Halo 4 refers to a tag by. Halo 3's (index + salt) formula does NOT
    hold here -- the salt differs per tag -- but the map's own tag table carries the
    ident outright, so ask it rather than minting one."""
    for t in getattr(m, 'tags', []):
        if t.get('class') == cls and t.get('name') == name:
            return t.get('ident')
    return None


def _h4_ref_offsets(registry, group, names):
    """{field name: root offset} for tagRef fields.

    Read from the plugin XML rather than through `Plugin.find`: a tagRef has no scalar
    type, so it never lands in the flattened field list and find() returns None for
    every one of these. The plugin object still knows where its file is.
    """
    plug = registry.get(group)
    path = getattr(plug, 'path', None)
    if not path:
        return {}
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return {}
    want = {n.lower() for n in names}
    out = {}
    for ch in root:                       # ROOT-level fields only, which is where the
        nm = ch.get('name')               # presentation refs live
        if (ch.tag.lower() in ('tagref', 'tagreference') and nm
                and nm.lower() in want and ch.get('offset')):
            out[nm] = int(ch.get('offset'), 16)
    return out


def _h4_copy_ref(m, src_base, dst_base, off):
    """Copy one 16-byte tagRef between two tags of the same group. Returns the tag name
    copied, or None when the donor's own reference is null."""
    rid = struct.unpack_from('<I', m.data, src_base + off + 0xC)[0]
    if rid in (0, 0xFFFFFFFF):
        return None
    m.data[dst_base + off:dst_base + off + 16] = \
        m.data[src_base + off:src_base + off + 16]
    idx = rid & 0xFFFF
    for t in getattr(m, 'tags', []):
        if t.get('index') == idx:
            return t.get('name')
    return '0x%08X' % rid


def _apply_h4_sprint(m, game, registry, cfg):
    """Halo 4's sprint paths. Only 'restore' writes anything: the card-only modes are
    an offer-side rule and never touch the map."""
    ref = {'effect': 'Halo 4 Sprint'}
    if str(game).strip() != 'Halo 4':
        return []
    mode = str((cfg or {}).get('mode', 'off')).strip().lower()
    if mode != 'restore':
        return []
    out = []
    matg_plug = registry.get('matg')
    hits = m.find_tags('matg', 'globals' + chr(92) + 'globals')
    if matg_plug is None or not hits:
        return [{**ref, 'tag': 'matg globals' + chr(92) + 'globals',
                 'field': 'Sprint Usage', 'ok': False,
                 'reason': 'matg plugin/tag unavailable'}]
    base = hits[0][1]
    old = m.read_tag_field(base, 'Sprint Usage', matg_plug, 'Movement Traits', 0)
    if m.write_tag_field(base, 'Sprint Usage', _H4_TRAIT_OFF, matg_plug,
                         'Movement Traits', 0) is None:
        out.append({**ref, 'tag': 'matg globals' + chr(92) + 'globals',
                    'field': 'Sprint Usage', 'ok': False,
                    'reason': 'Default Player Traits / Movement Traits not writable'})
    else:
        out.append({**ref, 'tag': 'matg globals' + chr(92) + 'globals',
                    'field': 'innate sprint', 'ok': True,
                    'old': 'on' if old == _H4_TRAIT_ON else str(old), 'new': 'off'})

    # ...and give the sprint ability the HUD it never shipped with.
    eq = 'eqip ' + _H4_SPRINT_EQIP
    sprint = m.find_tags('eqip', _H4_SPRINT_EQIP)
    if not sprint:
        out.append({**ref, 'tag': eq, 'field': 'HUD Screen Reference', 'ok': True,
                    'skip': True,
                    'reason': 'the sprint tag is not resident on this map '
                              '(only Dawn, Reclaimer and Composer carry it)'})
        return out
    donor = None
    for leaf in _H4_HUD_DONORS:
        found = [h for h in m.find_tags('eqip', '*' + leaf) if h[0].endswith(leaf)]
        if found:
            donor = found[0]
            break
    offs = _h4_ref_offsets(registry, 'eqip', _H4_HUD_FIELDS)
    if donor is None or not offs:
        out.append({**ref, 'tag': eq, 'field': 'HUD Screen Reference', 'ok': False,
                    'reason': 'no ability on this map to copy a HUD reference from'
                              if donor is None else 'eqip plugin lacks the HUD fields'})
        return out
    for fname, off in offs.items():
        copied = _h4_copy_ref(m, donor[1], sprint[0][1], off)
        out.append({**ref, 'tag': eq, 'field': fname,
                    'ok': copied is not None,
                    'old': 'none',
                    'new': (copied or '').rsplit(chr(92), 1)[-1],
                    'reason': None if copied is not None
                              else '%s has no %s either'
                                   % (donor[0].rsplit(chr(92), 1)[-1], fname)})
    return out


def _apply_sprint(m, game, registry, cfg):
    """Tune the pre-built ability mod (flashlight-key abilities, one per player).

    cfg keys, all optional:
      player_abilities  {0: name, 1: name} where name is none/sprint/overshield/
                        regeneration. Falls back to enabled_players/enabled, which
                        mean sprint, so older callers keep working.
      sprint            speed_pct, duration_ticks, cooldown_ticks
      overshield        os_mult, os_duration_ticks, os_cooldown_ticks
      regeneration      medi_percent, medi_duration_ticks, medi_cooldown_ticks

    No-op with a reported skip if the map wasn't built with the toolkit."""
    ref = {'effect': 'Abilities', 'tag': 'matg globals\\globals', 'field': 'ability'}
    gname = str(game).strip()
    is_h2 = _is_h2_map(m)
    # Guard: the map must actually carry the mod. Checked BEFORE any write so a plain
    # map is never touched. Halo 1 is identified by its purpose-built sprint weapon;
    # Halo 2 reuses the stock `unarmed` token, which every map has, so the ability
    # SCRIPT is the tell there instead.
    if is_h2:
        # `ability0` is the current per-player script; `ab_kind` is the older shared one,
        # still accepted so a map deployed before the rewrite keeps working.
        if read_global(m, 'ability0') is None and read_global(m, 'ab_kind') is None:
            return [{**ref, 'ok': True, 'skip': True,
                     'reason': 'no ability script on this map (not built with the mod)'}]
    elif not m.find_tags('weap', _SPRINT_WEAP_BY_GAME.get(gname, _SPRINT_WEAP)):
        return [{**ref, 'ok': True, 'skip': True,
                 'reason': 'no sprint weapon on this map (not built with the mod)'}]
    # Per-player ability. `player_abilities` is authoritative; otherwise fall back to
    # the older enabled_players/enabled (a bool set meaning "sprint").
    pa = cfg.get('player_abilities')
    if pa is None:
        ep = cfg.get('enabled_players')
        if ep is None:
            ep = {0, 1} if cfg.get('enabled') else set()
        pa = {p: ('sprint' if p in set(ep) else 'none') for p in (0, 1)}
    pa = {int(p): (n or 'none') for p, n in pa.items()}
    active = {n for n in pa.values() if n != 'none'}

    # The sprint token must never be left on the floor for the other player. Swapping
    # onto a ground weapon mid-sprint dropped it in an online co-op test (2026-10-18), and
    # the partner picked it up -- an invisible weapon with the sprint exemption. Neither
    # game has a "cannot be dropped" flag; weapon flags bit 10, Detonates When Dropped, is
    # what made the H1 energy sword and fuel rod vanish on drop before it was cleared from
    # them. Raw offsets: the flag dword is weap +0x308 in Halo 1 and +0x12C in Halo 2.
    _flag_off = {'Halo 1': 0x308, 'Halo 2': 0x12C}.get(gname)
    _tok = m.find_tags('weap', _SPRINT_WEAP_BY_GAME.get(gname, _SPRINT_WEAP))
    if _flag_off is not None and _tok and _tok[0][1] is not None:
        _o = _tok[0][1] + _flag_off
        _f = struct.unpack_from('<I', m.data, _o)[0]
        struct.pack_into('<I', m.data, _o, _f | (1 << 10))

    # Deployed maps span several script generations, so check that this map's script
    # actually carries what each requested ability needs BEFORE writing anything --
    # enabling regeneration on a map built before vit_max existed would silently
    # ratchet health and shield to full.
    needs = {'regeneration': ('medi_rate', 'vit_max'), 'overshield': ('os_shield',),
             'camo': ('camo_ticks',)}
    camo_tag = _CAMO_TAG_BY_GAME.get(gname, _CAMO_TAG)
    if 'camo' in active and not m.find_tags('eqip', camo_tag):
        return [{**ref, 'ok': True, 'skip': True,
                 'reason': 'camo needs a map built with the camo pickup '
                           '(rebuild with the current toolkit)'}]
    for name in sorted(active):
        missing = [g for g in needs.get(name, ()) if read_global(m, g) is None]
        if missing:
            return [{**ref, 'ok': True, 'skip': True,
                     'reason': '%s needs a map built with the current toolkit '
                               '(missing %s)' % (name, ', '.join(missing))}]

    # Maps built with the multi-ability script carry ability0/ability1 -- BOTH games now.
    # A pre-rebuild map only knows sprint, gated by sprint_enabled0/1 (or one shared
    # sprint_enabled).
    #
    # Halo 2 used to run ONE ability for both players, because the script API has no
    # per-player input: H1 discriminates with unit_get_current_flashlight_state <unit>,
    # and H2 has no such verb -- every player_action_test_* takes no argument. That is
    # lifted by the `p2-vision-trigger` halo2.dll patch, which repoints the unused
    # unit_get_enterable_by_player at player 2's slot of the action bitfield (see
    # sprint_toolkit/h2_dll_patch.py). Maps rebuilt since then carry ability0/ability1
    # like H1; maps deployed before it still carry ab_kind and fall back below.
    chosen = None
    wrote = False
    for p in (0, 1):
        if set_global(m, 'ability%d' % p,
                      _ABILITY_IDS.get(pa.get(p, 'none'), 0)) is not None:
            wrote = True
    if not wrote and is_h2 and read_global(m, 'ab_kind') is not None:
        # Legacy shared-ability map: player 1's pick wins, and player 2's is reported as
        # ignored rather than silently dropped.
        chosen = pa.get(0, 'none')
        if chosen == 'none':
            chosen = pa.get(1, 'none')
        set_global(m, 'ab_kind', _ABILITY_IDS.get(chosen, 0))
        wrote = True
    if not wrote:
        s0 = 1 if pa.get(0) == 'sprint' else 0
        s1 = 1 if pa.get(1) == 'sprint' else 0
        r0 = set_global(m, 'sprint_enabled0', s0)
        r1 = set_global(m, 'sprint_enabled1', s1)
        if r0 is None and r1 is None:
            if set_global(m, 'sprint_enabled', 1 if (s0 or s1) else 0) is None:
                return [{**ref, 'ok': True, 'skip': True,
                         'reason': 'ability script globals missing '
                                   '(map not built with the mod)'}]
        if active - {'sprint'}:
            return [{**ref, 'ok': True, 'skip': True,
                     'reason': 'map predates the powerup abilities -- rebuild it to use '
                               '%s' % ', '.join(sorted(active - {'sprint'}))}]

    # --- tuning, written whenever supplied so a card can tune a shared value --------
    # Regeneration heals a fixed amount PER TICK; the division is done here because
    # dividing by a short global inside HaloScript misbehaved.
    if cfg.get('medi_duration_ticks') is not None:
        set_global(m, 'medi_ticks', max(1, int(cfg['medi_duration_ticks'])))
    if cfg.get('medi_cooldown_ticks') is not None:
        set_global(m, 'medi_cooldown', max(0, int(cfg['medi_cooldown_ticks'])))
    if cfg.get('medi_percent') is not None:
        heal = float(cfg['medi_percent']) / 100.0 * _vit_max(game)
        ticks = cfg.get('medi_duration_ticks') or read_global(m, 'medi_ticks') or 150
        set_global(m, 'medi_heal', heal)
        set_global(m, 'medi_rate', heal / float(max(1, int(ticks))))
    # The write-back scale has to match the unit's true max or regeneration ratchets.
    set_global(m, 'vit_max', _vit_max(game))

    # Regeneration pulse. Rate is user-facing (per game); the effect id falls back to
    # the tested default. Written only when the globals exist, so maps built before the
    # pulse was added still patch cleanly.
    fx = _FX_BY_GAME.get(str(game).strip(), _FX_BY_GAME['Halo 1'])
    if read_global(m, 'fx_every') is not None:
        per_game = cfg.get('regen_fx_every_by_game') or {}
        every = per_game.get(str(game).strip()) or cfg.get('regen_fx_every') or fx['every']
        set_global(m, 'fx_every', max(1, int(every)))
        set_global(m, 'fx_kind', int(cfg.get('regen_fx_kind') or fx['kind']))
        # The ready cue is pointless when the ability returns before it finishes, so
        # suppress it rather than firing into the middle of the effect.
        dur = int(cfg.get('medi_duration_ticks') or read_global(m, 'medi_ticks') or 150)
        cool = int(cfg.get('medi_cooldown_ticks') or read_global(m, 'medi_cooldown') or 0)
        if read_global(m, 'fx_ready') is not None:
            set_global(m, 'fx_ready', fx['ready'] if cool > dur else 0)
            set_global(m, 'fx_ready_n', fx['ready_n'])
            set_global(m, 'fx_ready_gap', fx['ready_gap'])

    # Camo: the real duration is the equipment tag's Powerup Time, mirrored into the
    # script window. Only written when camo is actually in play -- the tag is shared
    # with any stock camo pickups in the level, so an unused ability must not touch it.
    # Gated on camo actually being in play, never on the cfg merely carrying a value:
    # callers pass their defaults every time, and Powerup Time is a VANILLA tag shared
    # with any stock camo pickups in the level.
    if 'camo' in active:
        secs = float(cfg.get('camo_seconds') or _CAMO_SECONDS)
        eq = registry.get('eqip')
        if eq is not None and m.find_tags('eqip', camo_tag):
            m.apply_field('eqip', camo_tag, 'Powerup Time', 'set', secs, eq)
        set_global(m, 'camo_ticks', max(1, int(cfg.get('camo_duration_ticks')
                                               or round(secs * 30))))
        set_global(m, 'camo_cooldown',
                   max(0, int(cfg.get('camo_cooldown_ticks', _CAMO_COOLDOWN_TICKS))))

    if cfg.get('os_mult') is not None:
        # Per game: object_set_shield takes 1/vit_max units, and vit_max is 75 in Halo 1
        # but 70 in Halo 2. The H1 constant here left every H2 overshield ~7% short.
        set_global(m, 'os_shield', float(cfg['os_mult']) / _vit_max(game))
    if cfg.get('os_duration_ticks') is not None:
        set_global(m, 'os_ticks', max(1, int(cfg['os_duration_ticks'])))
    if cfg.get('os_cooldown_ticks') is not None:
        set_global(m, 'os_cooldown', max(0, int(cfg['os_cooldown_ticks'])))

    set_global(m, 'sprint_ticks', int(cfg.get('duration_ticks', 90)))
    set_global(m, 'sprint_cooldown', int(cfg.get('cooldown_ticks', 60)))

    # A LEGACY H2 map has a single ab_cooldown rather than one per ability, and every
    # *_cooldown above aliases onto it -- so whichever was written last would win by
    # accident. Write the ACTIVE ability's cooldown here, after them all, so it wins on
    # purpose. Rebuilt maps carry the four separate cooldowns and skip this.
    if chosen and chosen != 'none':
        cool = {'sprint': cfg.get('cooldown_ticks', 60),
                'overshield': cfg.get('os_cooldown_ticks'),
                'regeneration': cfg.get('medi_cooldown_ticks'),
                'camo': cfg.get('camo_cooldown_ticks', _CAMO_COOLDOWN_TICKS)}.get(chosen)
        if cool is not None:
            set_global(m, 'ab_cooldown', max(0, int(cool)))

    results = []
    if not active:
        # Nothing enabled: close the gates and leave the map at its vanilla baseline
        # speed (apply_run patches from the .bak baseline, so no speed edits = vanilla).
        results.append({**ref, 'ok': True, 'old': 'ability', 'new': 'off'})
    elif chosen:
        # LEGACY H2 map, built before the per-player rewrite: one selector for both
        # players, so report what actually happens rather than echoing a per-player
        # choice this map cannot honour.
        results.append({**ref, 'effect': chosen.capitalize(), 'ok': True,
                        'old': 'ability', 'new': '%s on both players' % chosen})
        other = [pa.get(p, 'none') for p in (0, 1) if pa.get(p, 'none') not in ('none', chosen)]
        if other:
            results.append({**ref, 'ok': True, 'skip': True,
                            'reason': 'this Halo 2 map predates per-player abilities, so '
                                      'one runs for both players -- %s was not applied '
                                      '(rebuild it to use both)'
                                      % ', '.join(sorted(set(other)))})
    else:
        for p in (0, 1):
            if pa.get(p, 'none') == 'none':
                continue
            results.append({**ref, 'effect': pa[p].capitalize(),
                            'ok': True, 'old': 'ability',
                            'new': '%s on P%d' % (pa[p], p + 1)})
    # The sprint SPEED mechanic is sprint-only: raising global run speed and penalising
    # every real weapon back down. Powerups must leave the baseline alone, so if nobody
    # has sprint we simply don't write it.
    if 'sprint' not in active:
        for cr in cfg.get('card_reports') or []:
            results.append({'ok': True, 'tag': cr.get('tag') or ref['tag'],
                            'effect': cr.get('effect', 'Ability'), 'field': cr.get('field', ''),
                            'old': cr.get('old'), 'new': cr.get('new')})
        return results

    mg, wp = registry.get('matg'), registry.get('weap')
    if mg is None or wp is None:
        return [{**ref, 'ok': False, 'reason': 'matg/weap plugin missing'}]

    mult = max(1.0, cfg.get('speed_pct', 150) / 100.0)
    penalty = 1.0 - (1.0 / mult) if mult > 1.0 else 0.0
    # Global run/sneak speed = sprint speed; a held real weapon penalises back to normal.
    mg_ref = ('matg', 'globals\\globals')
    m.apply_field(*mg_ref, 'Run Forward', 'set', _SPRINT_STOCK_RUN * mult, mg,
                  block='Player Information')
    m.apply_field(*mg_ref, 'Sneak Forward', 'set', _SPRINT_STOCK_SNEAK * mult, mg,
                  block='Player Information')
    for name, _ in m.read_all('weap', '*', 'Forward Movement Penalty', wp):
        if not _sprint_player_held(name):
            continue
        val = 0.0 if name == _SPRINT_WEAP else penalty
        m.apply_field('weap', name, 'Forward Movement Penalty', 'set', val, wp)
    # Sprint weapon: no fast strafing, and empty first person (null the flag FP refs).
    if m.find_tags('weap', _SPRINT_WEAP):
        m.apply_field('weap', _SPRINT_WEAP, 'Sideways Movement Penalty', 'set', 0.5, wp)
        wbase = m.find_tags('weap', _SPRINT_WEAP)[0][1]
        _sprint_null_ref(m, wbase, 0x45C)    # First Person Model
        _sprint_null_ref(m, wbase, 0x46C)    # First Person Animations
    sp = {p for p, n in pa.items() if n == 'sprint'}
    who = 'P1+P2' if sp == {0, 1} else ('P1' if sp == {0} else ('P2' if sp == {1} else '-'))
    state = 'on %s %d%%, %.1fs / %.1fs cd' % (
        who, cfg.get('speed_pct', 150), cfg.get('duration_ticks', 90) / 30.0,
        cfg.get('cooldown_ticks', 60) / 30.0)
    results = [r for r in results if r.get('effect') != 'Sprint']
    results.append({**ref, 'effect': 'Sprint', 'ok': True, 'old': 'sprint', 'new': state})
    # Each drafted tuning card (Speed/Duration/Cooldown) reports its own before→new
    # step, so it reads like a normal field edit in the summary instead of a skip.
    for cr in cfg.get('card_reports') or []:
        results.append({'ok': True, 'tag': cr.get('tag') or ref['tag'],
                        'effect': cr.get('effect', 'Sprint'), 'field': cr.get('field', ''),
                        'old': cr.get('old'), 'new': cr.get('new')})
    return results


def _tag_id_by_name(m, cls, path):
    """A tag's datum (what a tag reference stores), by group and path.

    Halo 3 and later parse their tag table up front and each entry already carries its
    `ident` -- (salt << 16) | index -- so ask that first. Only Halo 1 needs the index
    walk below, and it is the only game whose map object has `tag_count` at all: reaching
    for it on an ODST map raises AttributeError, which is what made the ammo-pickup step
    Halo-1-only without anyone noticing.

    Halo 1 index entry: group @0x00, tag id @0x0C, name pointer @0x10, meta @0x14.
    """
    if hasattr(m, 'tag_id'):                       # Halo 1: tags is {(cls, path): meta}
        tid = m.tag_id((cls, path))
        if tid is not None:
            return tid
    for t in getattr(m, 'tags', None) or ():
        # a Halo 1 map's `tags` is a dict, so iterating it yields (cls, path) TUPLES --
        # calling .get on those made every H1 patch with a weapon port fail (2026-10-02)
        if not isinstance(t, dict):
            continue
        if t.get('class') == cls and t.get('name') == path and t.get('ident') is not None:
            return t['ident']
    if not hasattr(m, 'tag_count'):
        return None
    for i in range(m.tag_count):
        b = m.tag_array_off + i * 32
        if bytes(m.data[b:b + 4][::-1]).decode('latin1') != cls:
            continue
        try:
            if m._cstr((m.u32(b + 0x10) - m.magic) & 0xFFFFFFFF) == path:
                return m.u32(b + 0x0C)
        except Exception:
            continue
    return None


def _set_port_ammo(m, registry, port, pick):
    """Point a ported weapon's magazines at an ammo pickup item -- or at nothing.

    The Assembly plugins skip tag references, so there is no field to write through:
    the catalog names a SIBLING field in the same block (`anchor_field`, Rounds) and
    the reference's offset from the block's start, and the datum goes in at +0xC of
    the reference. A null reference is datum 0xFFFFFFFF, which is what a magazine with
    no pickup item carries in a stock map.
    """
    import weapon_ports
    ammo = port.get('ammo') or {}
    if not ammo or not pick:
        return None
    plugin = registry.get(ammo.get('class')) if registry else None
    fld = plugin.find(ammo.get('anchor_field'), ammo.get('block')) if plugin else None
    res = {'effect': '%s (ported)' % (port.get('weapon') or 'port'), 'tag': 'weapon port',
           'field': 'ammo pickup', 'old': 'as built'}
    if fld is None:
        return dict(res, ok=False, reason='no %s field in the %s plugin'
                                          % (ammo.get('anchor_field'), ammo.get('class')))
    tags = m.find_tags(ammo.get('class'), ammo.get('tag'))
    if not tags:
        return dict(res, ok=True, skip=True, reason='this port is not in this map')
    none = pick == weapon_ports.NO_AMMO
    datum = 0xFFFFFFFF if none else _tag_id_by_name(m, ammo.get('item_class', 'eqip'), pick)
    fell_back = ''
    if datum is None:
        # Pickup items are per map (Halo 1's a10 carries no rocket or shotgun ammo at
        # all), so a choice that this mission does not have is not an error: the port
        # keeps the item it was built with, and the run says so.
        fell_back = ' — %s is not on this mission' % pick.rsplit(chr(92), 1)[-1]
        pick = ammo.get('default')
        datum = _tag_id_by_name(m, ammo.get('item_class', 'eqip'), pick) if pick else None
        if datum is None:
            return dict(res, ok=False, reason='%s is not in this map' % pick)
    n = 0
    for _path, meta in tags:
        for base in m.follow_all(meta, fld['block_offsets'], fld.get('block_sizes'), 'all'):
            struct.pack_into('<I', m.data, base + int(ammo['ref_offset']) + 0xC, datum)
            n += 1
    return dict(res, ok=bool(n), skip=not n,
                new='%s (%d magazine item%s)%s' % ('no ammo pickups' if none
                                                   else pick.rsplit(chr(92), 1)[-1],
                                                   n, '' if n == 1 else 's', fell_back))


# --- Ammo display follows the magazine (Halo 1) --------------------------------
# Halo 1 draws loaded ammo as a row of bullet ticks, not a number: a tick sheet whose
# pixel LUMINANCE is that tick's threshold, and the engine lights a tick while
#   threshold  <  rounds * alpha_multiplier + alpha_bias
# (strict; fitted over four in-game tests, 2026-09-19..21). The sheet is art, so its
# thresholds are fixed -- but the MULTIPLIER is a field in the map, and it is what ties
# the art to the magazine. Leave it alone after a card changes how much the weapon holds
# and the bar lies: a doubled magazine fills the bar at half full and stays there.
#
# The art's top threshold is what the weapon was drawn for: stock multiplier x stock
# magazine (the Assault Rifle's 4 x 60 = 240). To keep "full bar = full magazine" the
# multiplier simply moves the other way, top / new magazine. That needs no new art,
# which matters because a stock weapon's HUD bitmaps live in the shared bitmaps.map and
# are not ours to rewrite per map.
H1_WEAP_HUD_REF = 0x480         # weap -> weapon_hud_interface tagRef; its datum at +0xC
H1_HUD_STATE_LOADED_AMMO = 1    # State Attached To


def _h1_weapon_magazines(m, registry):
    """{weap path: rounds loaded maximum} for every weapon in the map."""
    plugin = registry.get('weap') if registry else None
    if plugin is None:
        return {}
    out = {}
    for path, _meta in m.find_tags('weap', '*'):
        try:
            v = m.read_first('weap', path, 'Rounds Loaded Maximum', plugin)
        except Exception:
            continue
        if v:
            out[path] = int(v)
    return out


def _h1_hud_for_weapon(m, path):
    """The weapon_hud_interface a weapon points at, by name."""
    meta = m.get_tag_meta('weap', path)
    if meta is None:
        return None
    datum = m.u32(meta + H1_WEAP_HUD_REF + 0xC)
    if datum == 0xFFFFFFFF:
        return None
    name = _tag_name_by_id(m, datum)
    return name if isinstance(name, str) and name else None


def apply_ammo_display(m, game, registry, before):
    """Rescale each weapon's bullet-tick meter to the magazine the run gave it.

    `before` is the snapshot from _h1_weapon_magazines taken after the structural passes
    and before the per-field ops, so this reacts to what the CARDS did (a ported weapon's
    own readout is set by its balance rows, which run earlier and are part of `before`).
    """
    if str(game).strip() != 'Halo 1' or not before or registry is None:
        return []
    wphi = registry.get('wphi')
    if wphi is None:
        return []
    mult_f = wphi.find('Alpha Multiplier', 'Meter Elements')
    state_f = wphi.find('State Attached To', 'Meter Elements')
    cutoff_f = wphi.find('Loaded Ammo Cutoff')
    if not mult_f or not state_f:
        return []
    out = []
    for path, old_mag in sorted(before.items()):
        try:
            new_mag = int(m.read_first('weap', path, 'Rounds Loaded Maximum',
                                       registry.get('weap')) or 0)
        except Exception:
            continue
        if not new_mag or new_mag == old_mag:
            continue
        hud = _h1_hud_for_weapon(m, path)
        if not hud:
            continue
        name = path.rsplit(chr(92), 1)[-1]
        for _p, meta in m.find_tags('wphi', hud):
            for base in m.follow_all(meta, state_f['block_offsets'],
                                     state_f.get('block_sizes'), 'all'):
                if struct.unpack_from('<h', m.data, base + state_f['offset'])[0] \
                        != H1_HUD_STATE_LOADED_AMMO:
                    continue
                old_mult = struct.unpack_from('<b', m.data, base + mult_f['offset'])[0]
                if old_mult <= 0:
                    continue
                top = old_mult * old_mag                  # the sheet's top threshold
                new_mult = max(1, min(127, int(round(top / float(new_mag)))))
                if new_mult == old_mult and new_mag <= top:
                    continue
                if new_mag > top:
                    # The art cannot go further: at a multiplier of 1 the last tick
                    # lights at `top` rounds, so a bigger magazine fills the bar early
                    # and holds it there. Say so rather than leaving a quiet lie.
                    out.append({'effect': 'Ammo display', 'tag': name,
                                'field': 'ticks per round', 'ok': True, 'skip': True,
                                'old': 'x%d (%d rounds)' % (old_mult, old_mag),
                                'new': 'x1, but the bar fills at %d of %d rounds '
                                       '(the readout has no more ticks)' % (top, new_mag)})
                    struct.pack_into('<b', m.data, base + mult_f['offset'], 1)
                    continue
                struct.pack_into('<b', m.data, base + mult_f['offset'], new_mult)
                full_at = int(round(top / float(new_mult)))
                out.append({'effect': 'Ammo display', 'tag': name,
                            'field': 'ticks per round', 'ok': True,
                            'old': 'x%d (%d rounds)' % (old_mult, old_mag),
                            'new': 'x%d (%d rounds)%s'
                                   % (new_mult, new_mag,
                                      '' if full_at == new_mag
                                      else ', bar full at %d' % full_at)})
        # The low-ammo flash is counted in rounds, so it moves with the magazine too.
        if cutoff_f:
            try:
                old_cut = int(m.read_first('wphi', hud, 'Loaded Ammo Cutoff', wphi) or 0)
            except Exception:
                old_cut = 0
            new_cut = int(round(old_cut * new_mag / float(old_mag)))
            if old_cut and new_cut != old_cut:
                m.apply_field('wphi', hud, 'Loaded Ammo Cutoff', 'set', new_cut, wphi)
                out.append({'effect': 'Ammo display', 'tag': name, 'field': 'low-ammo flash',
                            'ok': True, 'old': old_cut, 'new': new_cut})
    return out


def apply_port_volume(m, game, volume):
    """`volume` {weapon: dB}; 0 = as built (no call). A map built without the volume
    marker has the port's gain entry pooled with stock sounds: port_volume refuses
    (ValueError, nothing written) and that is reported as one skipped row."""
    out = []
    try:
        import port_volume
    except Exception as e:
        return [{'effect': 'port volume', 'field': 'gain', 'ok': False,
                 'reason': 'port_volume not available: %s' % e}]
    for weapon, db in (volume or {}).items():
        try:
            db = float(db or 0)
        except (TypeError, ValueError):
            continue
        if not db:
            continue
        row = {'effect': 'port volume', 'tag': weapon, 'field': 'gain %+g dB' % db}
        try:
            rows = port_volume.apply(m, game, weapon, db)
        except ValueError as e:
            out.append({**row, 'ok': True, 'skip': True,
                        'reason': 'map built without the volume marker (rebuild it): %s' % e})
            continue
        except Exception as e:
            out.append({**row, 'ok': False, 'reason': '%s: %s' % (type(e).__name__, e)})
            continue
        if not rows:
            continue                      # a game / weapon port_volume does not cover
        out.append({**row, 'ok': True,
                    'old': ', '.join('%.2f' % r[1] for r in rows),
                    'new': ', '.join('%.2f' % r[2] for r in rows) + ' dB (%d entries)' % len(rows)})
    return out


def _port_actv_carriers(m, registry, ports):
    """Halo 1: write each port's `actv` balance rows to every actor variant whose Weapon
    (+0x64) is the port's weapon -- stock carriers, filled slots and clones alike. Each
    row writes its own value, so Original puts the stock number back as well."""
    out = []
    import weapon_ports as _wp
    plug = registry.get('actv') if registry is not None else None
    if plug is None:
        return out
    for port in ports or ():
        # one write per field: the rows name each stock carrier, with the same value
        rows = list({(r.get('field'), r.get('block')): r for r in port.get('balance') or ()
                     if r.get('class') == 'actv' and r.get('value') is not None}.values())
        weap = _wp.weap_path(port)
        if not rows or not weap:
            continue
        carriers = [(name, base) for (cls, name), base in m.tags.items() if cls == 'actv'
                    and _tag_name_by_id(m, m.u32(base + 0x64 + 0xC)) == weap]
        wrote = done = 0
        for name, base in carriers:
            hit = 0
            for r in rows:
                # THIS TAG ALONE (aliases=False). An exact actv lookup also answers with
                # every enhancer slot cloned FROM the variant, whatever weapon the slot
                # holds: on Two Betrayals an Armed plasma-rifle Grunt cloned from a
                # fuel-rod one took the Flak Cannon's Rate Of Fire, 5 -> 0.75 (review U6,
                # A2). Nothing is lost: `carriers` holds every tag whose Weapon is the
                # port's -- stock variant, clone and filled slot.
                res = m.apply_field('actv', name, r['field'], 'set', r['value'], plug,
                                    r.get('block'), r.get('index', 0) or 0, aliases=False)
                hit += sum(1 for x in res if x.get('ok'))
            wrote += hit
            done += bool(hit)
        if carriers:
            out.append({'effect': '%s (ported)' % (port.get('weapon') or 'port'),
                        'tag': 'actv', 'field': 'carriers of %s' % weap.rsplit(chr(92), 1)[-1],
                        'ok': bool(wrote), 'old': '%d variant(s)' % done,
                        'new': '%d field(s) set (%s)' % (wrote, ', '.join(
                            '%s %s' % (r['field'], r['value']) for r in rows))})
    return out


def apply_weapon_ports(m, game, registry, ports):
    """Write each enabled port's balance rows and retime its animations.

    `ports` is a list of weapon_ports catalog entries, already filtered by the run's
    options: {'weapon', 'balance': [{class, tag, field, block, value}, ...],
    'anims': {'reload': mult, 'swap': mult}, 'fp_animations': tag path}. Values are in
    the plugins' units, so they go in through the ordinary field writer as a 'set'.
    """
    out = []
    import halo3_reload
    for port in ports or ():
        name = port.get('weapon') or 'port'
        wrote = missing = 0
        why = {}                      # reason -> count, so a silent 0-of-N is readable
        for row in port.get('balance') or ():
            plugin = registry.get(row.get('class')) if registry else None
            if plugin is None or row.get('value') is None:
                missing += 1
                reason = ('no %s plugin' % row.get('class')) if plugin is None else 'no value'
                why[reason] = why.get(reason, 0) + 1
                continue
            # 'set', not '=': apply_field takes the INTERNAL operator name (the signs are
            # what card text is written in, and are normalized on the way in).
            # `nth` matters from Halo 2 on: those games declare the barrel fields
            # twice (dual-wield set first), so a row without it would patch the dead
            # copy -- the same trap the cards had.
            res = m.apply_field(row['class'], row['tag'], row['field'], 'set', row['value'],
                                plugin, row.get('block'), row.get('index', 0) or 0,
                                nth=row.get('nth', 0) or 0)
            ok = [r for r in res if r.get('ok')]
            wrote += len(ok)
            missing += len(res) - len(ok)
            for r in res:
                if not r.get('ok'):
                    reason = str(r.get('reason') or 'unknown')
                    why[reason] = why.get(reason, 0) + 1
        if wrote or missing:
            # Name the reasons, not just a count: a balance that writes nothing at all
            # looks exactly like a port that is not in this map, and did once.
            detail = ', '.join('%d %s' % (n, r) for r, n in
                               sorted(why.items(), key=lambda kv: -kv[1]))
            # a port that is simply not built into this level (the Reach SAW lives on
            # ONI Sword Base only) is a quiet skip, not a failure
            absent = not wrote and bool(why) and set(why) <= {'not present in this map'}
            if absent:
                detail = 'this port is not in this map'
            out.append({'effect': '%s (ported)' % name, 'tag': 'weapon port',
                        'field': 'balance', 'ok': bool(wrote) or absent,
                        'old': 'original values',
                        'new': '%d field(s) set%s' % (wrote, ' (%s)' % detail if detail else ''),
                        'skip': not wrote,
                        'reason': detail if not wrote else None})
        # The pickup item is written whatever it is, not only when it differs from what
        # the port was built with: a re-patch of an already patched map has to be able
        # to put the default back.
        ammo = _set_port_ammo(m, registry, port, port.get('ammo_pick'))
        if ammo:
            out.append(ammo)
        anims, fp = port.get('anims') or {}, port.get('fp_animations')
        for group, match in (('reload', ('reload',)), ('swap', ('ready', 'put_away'))):
            mult = anims.get(group)
            if not fp or not mult or abs(mult - 1.0) < 1e-6:
                continue
            rep = halo3_reload.scale_reload(m, fp, float(mult), game=game, match=match)
            out.append({'effect': '%s (ported)' % name, 'tag': fp.rsplit(chr(92), 1)[-1],
                        'field': '%s animation' % group, 'ok': bool(rep.get('ok')),
                        'skip': bool(rep.get('skip')),
                        'old': 'port timing', 'new': 'x%.3f' % mult,
                        'reason': rep.get('reason')})
            # a retimed animation whose sound was stretched to match: point it at the
            # stretched one (Halo 1 SAW reload; port_sounds.retimed_anim_sound -- None
            # for any port / game without one)
            try:
                import port_sounds
                row = port_sounds.retimed_anim_sound(m, game, port, group, float(mult))
            except Exception as e:
                row = {'effect': '%s (ported)' % name, 'field': '%s sound' % group,
                       'ok': False, 'reason': 'retimed sound not set: %s' % e}
            if row:
                out.append(row)
    return out


#: games whose damage_row cards need the player's own armour rows (player_armour.py)
_DAMAGE_ROW_GAMES = ('Halo 2', 'Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4')


def _unshare_top_block(m, cls, tbase, fld):
    """Give the tag at `tbase` a PRIVATE copy of the top-level block `fld` lives in when
    another tag of the same class points at the very same element array, so a write
    reaches this tag alone (Stable Grenades: Halo 3/ODST's plasma and firebomb pickup
    models share one New Damage Info block; Halo 4's pulse model shares its Old Damage
    Info with the thrown frag grenade's).

    Only the top-level elements are copied: their child blocks keep pointing at the
    shared data, which is fine for a field that sits in the top level itself (it
    refuses anything deeper). Third-gen parsers only (slack via _h3_reserve); Halo 1/2
    answer 'n/a'. Returns 'private' (nothing shared), 'copied', 'n/a', or None when the
    map has no slack for the copy. Patching rebuilds from the baseline, so the copy is
    made afresh -- in the same place -- on every patch."""
    if not hasattr(m, 'partitions') or not hasattr(m, 'tags'):
        return 'n/a'
    offs, sizes = fld.get('block_offsets') or [], fld.get('block_sizes') or []
    if len(offs) != 1 or not sizes:
        return 'n/a'
    refl, esz = offs[0], sizes[0]
    count, ptr = m.i32(tbase + refl), m.u32(tbase + refl + 4)
    if count <= 0 or not ptr:
        return 'private'
    if not any(t['class'] == cls and t.get('base') is not None and t['base'] != tbase
               and m.u32(t['base'] + refl + 4) == ptr for t in m.tags):
        return 'private'
    got = _h3_reserve(m, [count * esz])
    if got is None:
        return None
    src = m.data2off(ptr)
    m.data[got[0]:got[0] + count * esz] = m.data[src:src + count * esz]
    struct.pack_into('<I', m.data, tbase + refl + 4, m.off2data(got[0]))
    return 'copied'


def _incursion_cards(plan, results):
    """The Halo 1 species-replacement (Incursion) cards of `plan`, as h1_species_swap.apply
    wants them: [{'name', 'species', 'share'}]. The per-item gates every other op gets
    (review U3 B8): a card no longer in halo.json (missing_in_db) is left out -- the plan
    loop reports it as skipped, and its stale snapshot must not patch -- and a blank or
    unparseable operator gets its own ok=False row instead of silently doing nothing."""
    out = []
    for item in plan:
        if item.get('missing_in_db'):
            continue
        for op in item.get('ops') or ():
            if not op.get('species_swap'):
                continue
            parsed = hm.parse_operator(op.get('op_str'))
            if parsed:
                out.append({'name': item['name'], 'species': op['species_swap'],
                            'share': hm.OP_FUNCS[parsed[0]](0.0, parsed[1])})
            else:
                results.append({'effect': item['name'],
                                'tag': item.get('tag') or 'actv characters' + chr(92) + '*',
                                'field': 'Incursion', 'ok': False,
                                'reason': 'blank/invalid operator'})
    return out


def apply_run(map_path, plan, registry, target_difficulty, backup=True, game=None,
              starting=None, weapon_swaps=None, zoom_ui=None, zoom_donor=None,
              turret_first_person=None, keep_reticle=False,
              equipment_drop=False, par_time_scale=None, from_baseline=True, remove_cutscenes=False,
              no_level_prepare=False, skulls=(),
              equipment_swaps=None, spawn_equipment=None, spawn_weapons=None,
              sprint=None, h4_sprint=None,
              difficulty_baseline=None, weapon_ports=None, port_volume=None, ammo_display=True,
              red_plasma=None, odst_downgrade=None, equipment_ai_drops=False,
              add_respawn_profile=False, extra_squads=None, tartarus=None,
              keep_title_hud=False, keep_loadout=False, skip_space=False,
              skip_flight=False, hostile_sentinels=False, enemy_colors=None,
              h4_keep_loadout=False, h3_keep_loadout=False, odst_skip_tutorial=False,
              odst_body_recharge=None,
              clear_profile_equipment=False,
              clear_profile_grenades=False, spawn_grenades=None,
              h4_ability_visibility=None, h1_enemy_weapons=None, h2_enemy_weapons=None,
              h3_enemy_weapons=None,
              h2_arbiter_flashlight=None,
              h1_covenant_avoid_ff=False, hunter_drop=False,
              camo_after_ladder=False, fix_h2_fuel_rod=False, fix_h4_dead_grenades=False,
              softlock_l300=False, softlock_m20=False,
              player_armour=False, no_immunities=False, h1_levels=None,
              baseline_root=None, map_subdir=None):
    """Apply a plan to the map. Each plan item: {tag, name, ops:[{field, block,
    difficulty, op_str}]}. `starting` optionally EMPTIES the player Starting Profiles'
    weapons (_empty_starting_weapons: the other half of the weapons that
    `spawn_weapons` places at the enhancer markers; no pick is written into a profile).
    Returns (results, backup_path). The map is only saved (and a one-time
    .bak made) if at least one write succeeds.

    Patching is idempotent: whenever a .bak (the pristine original) exists, the
    map is rebuilt FROM that baseline rather than compounded onto the live file.
    So re-patching never double-applies, and dropping an effect from the plan
    (e.g. a spent one-map Exhaust) cleanly removes it — the baseline restores the
    bytes and only the remaining effects are re-applied. Pass from_baseline=False
    to instead patch the live file in place (used by the debug single-field
    patch, which must not wipe the other already-applied effects).

    `baseline_root`/`map_subdir` move that pristine copy off the game folder entirely;
    see `baseline_path`. Unset, the baseline stays the sibling `.bak` it has always
    been, so every existing caller keeps its behaviour."""
    # Resolved ONCE: the copy read here and the copy the seed step below checks must be
    # the same file, or a sibling .bak could be read while the root got seeded from the
    # live map anyway.
    found = existing_baseline(map_path, baseline_root, map_subdir) if backup else None
    bak = Path(found or baseline_path(map_path, baseline_root, map_subdir))
    baseline = str(bak) if (from_baseline and found) else map_path
    m = open_map(baseline, game)
    # the structure walk behind _h3_reserve reads the same plugin folder as the patch
    m._plugins_root = str(registry.root) if getattr(registry, 'root', None) else None
    results = []
    # "Effective" / "Hardened" cards (damage_rows.py) scale the armour rows of the matg
    # Damage Table, which the player shares with Elites / Brutes / AI Spartans from Halo 2
    # on. Only the Patching option splits the player off; without it the cards move the
    # damage the player takes as well (user, 2026-10-08: intended).
    if player_armour and str(game).strip() in _DAMAGE_ROW_GAMES:
        # The player's own damage-table armour rows (player_armour.py). FIRST of all: from
        # Halo 3 on it grows matg's Materials array in place by MOVING neighbouring blocks
        # (Reach: snd! Extra Info), so nothing may hold offsets into them yet. Confirmed in
        # all five games (2026-10-08).
        import player_armour as _pa
        results.extend(_pa.apply(m, str(game).strip(), registry))
    if weapon_ports:
        # Ported weapons: the suggested balance becomes the port's VANILLA, so the run's
        # cards scale from it -- hence before every op, like the difficulty baseline. The
        # patcher's vanilla column applies the same table (see weapon_ports.balance_map).
        results.extend(apply_weapon_ports(m, game, registry, weapon_ports))
    if port_volume:
        # Per-port volume knob (port_volume.py): SHIFTS the port's own sound gains by
        # dB relative to the map as built -- so only ever on this fresh baseline copy.
        results.extend(apply_port_volume(m, game, port_volume))

    if difficulty_baseline:
        # FIRST of everything: the whole-game dials are the floor the run's own enemy
        # effects then scale up from, so they have to be in place before any op reads a
        # field. Nothing else in the pass depends on them, so ordering costs nothing.
        results.extend(apply_difficulty_baseline(m, registry, target_difficulty,
                                                 difficulty_baseline))
    if odst_body_recharge:
        # Before the card ops: the Recharge Delay card scales the delay set here.
        results.extend(apply_odst_body_recharge(m, game, registry, odst_body_recharge))
    # What every weapon holds BEFORE the cards run -- the yardstick apply_ammo_display
    # rescales each bullet-tick meter against once they have. Taken after the ports, so a
    # ported weapon's own readout (set by its balance rows) counts as its starting point.
    mags_before = _h1_weapon_magazines(m, registry) if ammo_display else {}

    if weapon_swaps:
        # Scatter picked weapons through the map's placements. Runs BEFORE the ops so
        # each swapped weapon gets its VANILLA rounds (Magazine picks don't apply).
        results.extend(_apply_weapon_swaps(m, game, registry, weapon_swaps))
        # ...and the weapons that come with gun racks, weapon cases and supply crates,
        # at the same rates (after the swap above, which may have added a pick to the
        # Weapon Palette -- the crate pass copies its reference from there).
        results.extend(_apply_crate_weapon_swaps(m, game, weapon_swaps))
    if fix_h4_dead_grenades:
        # Options -> Patching -> Bugfixes: Reclaimer's unpickable needle grenades become
        # Pulse Grenades. BEFORE the equipment swaps, so a Map Presence card sees them as
        # the pulse pickups they now are.
        results.extend(_fix_h4_dead_grenades(m, game))
    if equipment_swaps:
        # Same placement-scatter idea, on the equipment block.
        results.extend(_apply_equipment_swaps(m, str(game).strip(), equipment_swaps))
    # Skulls are whole-map rules, applied BEFORE the per-field ops. Order matters for
    # any skull that zeroes a field a normal effect also touches (Eyepatch vs an
    # aim-assist buff): running the skull first leaves the effect something to act on,
    # whereas running it last would flatten the effect's result to the skull's value.
    # A skull is a name ('tilt'), or a dict for a per-enemy one: {'skull', 'enemy', 'tag',
    # 'name'} (Assassins / Thunderstorm / Downpour name the enemy type they act on).
    ladder_up, ladder_down, camo_specs, sides, factions = set(), set(), [], [], []
    famine_on = lob_on = False
    for skull in (skulls or ()):
        spec = skull if isinstance(skull, dict) else {'skull': skull}
        s = str(spec.get('skull')).strip().lower()
        g = str(game).strip()
        if s in ('betrayal', 'schism'):
            # Who fights for whom is decided LAST among the "who is what" passes: after
            # Thunderstorm / Downpour and the Halo 1 species replacement cards, so the
            # Marines and allied Sentinels those bring in turn like any others.
            sides.append(s)
        elif s == 'eyepatch':
            results.extend(_apply_eyepatch(m, g, registry))
        elif s == 'tilt':
            results.extend(_apply_tilt(m, g, registry))
        elif s == 'fog':
            results.extend(_apply_fog(m, g, registry))
        elif s == 'artillery':
            lob_on = True                 # applied after the Armed passes, below
        elif s == 'famine':
            famine_on = True
            results.extend(_apply_famine(m, g, registry))
        elif s == 'assassins' and spec.get('tag'):
            if camo_after_ladder:
                camo_specs.append(spec)
            else:
                _c, cpath = hm.split_tag(spec['tag'])
                results.append({'tag': spec['tag'], **_apply_camo(
                    m, g, cpath, registry, spec.get('name') or 'Assassins')})
        elif s.startswith('faction_'):
            # Halo 1 faction skulls (The Flood, Guardians of the Galaxy, The Great
            # Journey, Insurrection): applied below, before the ladder
            factions.append(s)
        elif s == 'thunderstorm' and spec.get('enemy'):
            ladder_up.add(spec['enemy'])
        elif s == 'downpour' and spec.get('enemy'):
            ladder_down.add(spec['enemy'])
    if factions and str(game).strip() == 'Halo 1':
        # Every enemy (and allied) encounter becomes the skull's faction; several split
        # the encounters (h1_species_swap.apply_factions). FIRST of the "who is what"
        # passes, so Thunderstorm / Downpour and the Incursion cards act on the result.
        import sys as _sys
        import h1_species_swap as _sw
        results.extend(_sw.apply_factions(
            m, _sys.modules[__name__], [_sw.FACTION_SKULLS[f] for f in factions
                                        if f in _sw.FACTION_SKULLS], h1_levels))
    elif factions:
        # Halo 3, ODST, Reach (species_swap.py, INCURSION_ALL_GAMES.md "ENHANCER WIRING"):
        # every enemy and allied SQUAD becomes the skull's faction, the same place in the order
        import sys as _sys
        import species_swap as _ss
        if str(game).strip() in _ss.GAMES:
            results.extend(_ss.apply_factions(
                m, _sys.modules[__name__], str(game).strip(),
                [_ss.FACTION_SKULLS[f] for f in factions if f in _ss.FACTION_SKULLS]))
    if ladder_up or ladder_down:
        results.extend(_apply_ladder(m, str(game).strip(), registry, ladder_up, ladder_down))
    swap_cards = _incursion_cards(plan, results)
    if swap_cards and str(game).strip() == 'Halo 1':
        # Halo 1 species replacement cards (h1_species_swap.py): whole encounters turn
        # into the card's species. After the ladder, before Betrayal / Schism and the
        # enemy-weapon pass (which reuses this pass's slots and aliases).
        import sys as _sys
        import h1_species_swap as _sw
        results.extend(_sw.apply(m, _sys.modules[__name__], swap_cards, h1_levels))
    elif swap_cards:
        # Halo 3, ODST, Reach (species_swap.py): whole squads turn into the card's species and
        # take its faction's team; the replaced units keep their weapons, the species is taught
        import sys as _sys
        import species_swap as _ss
        if str(game).strip() in _ss.GAMES:
            results.extend(_ss.apply(m, _sys.modules[__name__], str(game).strip(), swap_cards))
    for s in sides:
        if s == 'betrayal':
            results.extend(_apply_betrayal(m, str(game).strip(), registry))
        else:
            results.extend(_apply_schism(m, str(game).strip(), registry))
    # Assassins runs BEFORE Thunderstorm / Downpour by default (user, 2026-10-05): what
    # was cloaked stays cloaked when it is promoted (Halo 2 carries the camo on the
    # squad's orders, so Elites promoted into Hunters are invisible Hunters). Options ->
    # Skulls 'Thunderstorm / Downpour first' (camo_after_ladder) flips it: then
    # Assassins: Elite cloaks what the level fields as Elites after the moves.
    for spec in camo_specs:
        _c, cpath = hm.split_tag(spec['tag'])
        results.append({'tag': spec['tag'], **_apply_camo(
            m, str(game).strip(), cpath, registry, spec.get('name') or 'Assassins')})
    if h1_enemy_weapons and str(game).strip() == 'Halo 1':
        # What weapons the AI carries (h1_enemy_weapons.py): the starting-weapon
        # replacement and the 'Armed: <weapon>' cards. AFTER the skulls (user,
        # 2026-10-05): Thunderstorm / Downpour decide who is what first, so Armed: Jackal
        # arms exactly its share of the Jackals the level fields, promoted ones included.
        # A slot copies its source variant whole, so a skull's actv edits carry over
        # (Assassins' camo flag) -- except the firing block, which the DONOR supplies
        # from the pristine index: Famine's halved drop fields are re-applied on every
        # filled slot from the factor passed here. Still BEFORE the effect ops, which
        # reach the filled slots through the map's actv aliases.
        import sys as _sys
        import h1_enemy_weapons as _ew
        results.extend(_ew.apply(m, _sys.modules[__name__],
                                 {**h1_enemy_weapons,
                                  'famine': _FAMINE_FACTOR if famine_on else None}))
    if h2_enemy_weapons and str(game).strip() == 'Halo 2':
        # Halo 2's 'Armed: <weapon>' cards (h2_enemy_weapons.py, H2_ARMED_HANDOFF.md):
        # squad units handed the weapon, shieldless Jackals, graph teaches, Grunt half
        # rate, species skill, Balanced AI rows. AFTER the skulls, as Halo 1.
        import sys as _sys
        import h2_enemy_weapons as _ew2
        results.extend(_ew2.apply(m, _sys.modules[__name__], h2_enemy_weapons, registry))
    if h3_enemy_weapons and str(game).strip() in ('Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4'):
        # Halo 3's and ODST's 'Armed: <weapon>' cards (h3_enemy_weapons.py, ARMED_ALL_GAMES.md):
        # fire-teams / locations (ODST: cells / spawn points) handed the weapon, species taught
        # to hold it, shieldless Jackals. AFTER the skulls, as Halo 1 and 2.
        import sys as _sys
        import h3_enemy_weapons as _ew3
        results.extend(_ew3.apply(m, _sys.modules[__name__], h3_enemy_weapons, registry,
                                  game=str(game).strip()))
    if lob_on and str(game).strip() != 'Halo 1':
        # The Artillery skull (enemies lob their shots): AFTER the Armed passes -- Halo 2's
        # Balanced AI rows write the very Ballistic Fraction Bounds it sets to 0 / 0.
        results.extend(_apply_lob(m, str(game).strip(), registry))
    if h2_arbiter_flashlight is not None and str(game).strip() == 'Halo 2':
        # Options -> Halo 2 'Arbiter flashlight': rebuilt Arbiter levels carry the Chief's
        # light + toggle on dervish.biped, built ON; OFF lowers the attachment count and
        # clears the toggle (sprint_toolkit/h2_arbiter_flashlight.py). The dll camo patches
        # keep the key from cloaking him. A map built before the kit edit says nothing.
        import sys as _sys
        _tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprint_toolkit')
        if _tk not in _sys.path:
            _sys.path.insert(0, _tk)
        ref = {'effect': 'Arbiter flashlight', 'tag': 'bipd objects\\characters\\dervish\\dervish',
               'field': 'integrated light'}
        try:
            import h2_arbiter_flashlight as _af
            line = _af.apply(m, bool(h2_arbiter_flashlight))
            if line:
                results.append({**ref, 'ok': True, 'new': line})
        except Exception as e:
            results.append({**ref, 'ok': False, 'reason': str(e)})
    if h1_covenant_avoid_ff and str(game).strip() == 'Halo 1':
        # Options -> Halo 1 'Covenant avoid friendly fire': the human actors' two
        # line-of-fire flags on the Grunt / Jackal / Elite actor tags
        import h1_enemy_weapons as _ew
        results.extend(_ew.covenant_avoid_friendly_fire(m))
    # Options -> Weapon 'Hunters drop a Fuel Rod' (opt-in; hunter_drop.py, per game). The
    # rebuilt Halo 1 and Halo 2 maps carry the drop and off blanks it, so this runs either
    # way -- on a map rebuilt from the baseline. A from_baseline=False patch leaves the live
    # map's drop alone: off would unhook it, and on would run over a map that already has
    # it, which on Reach blanks the very effect the first run moved.
    if from_baseline:
        import hunter_drop as _hd
        results.extend(_hd.apply(m, game, bool(hunter_drop)))
    if weapon_ports and str(game).strip() == 'Halo 1':
        # A port's actv balance rows (the fuel rod's AI Rate Of Fire) belong to EVERY
        # variant that carries the port's weapon, not only the stock ones the rows name:
        # a slot filled by the enemy-weapon pass copies its firing block from a donor
        # PROFILE read off the stock baselines, which still holds the AI-only values.
        results.extend(_port_actv_carriers(m, registry, weapon_ports))
    _skull_names = {str(x.get('skull') if isinstance(x, dict) else x).strip().lower()
                    for x in (skulls or ())}
    betrayed = 'betrayal' in _skull_names
    # (effect name, tag) of every card for which "not present in this map" is an
    # expected outcome rather than a failure: enemy/boss cards (that enemy doesn't
    # fight here) and the ODST escort mirrors (Data Hive has no olifaunt).
    absent_ok = set()
    for item in plan:
        if not item.get('absent_is_skip'):
            continue
        absent_ok.add((item.get('name'), item.get('tag')))
        # a target may redirect onto another tag; that row is reported under it
        for op in item.get('ops') or []:
            if op.get('tag'):
                absent_ok.add((item.get('name'), op['tag']))
    def _value_op(item, op, base, cls, path, plugin):
        # One operator row on a plugin field: the op of the card's picks applied to every
        # matching tag. A function of its own since 2026-12-28 so that an enemy's Rate Of
        # Fire can run AFTER every other card of the run (see `late_rates` below).
        parsed = hm.parse_operator(op.get('op_str'))
        if not parsed:
            results.append({**base, 'ok': False, 'reason': 'blank/invalid operator'})
            return
        oper, val = parsed
        if op.get('inverse'):
            # Grouped with a field it moves AGAINST: what arrives is the BOX's op, and
            # this row gets it mirrored (hm.invert_operator) -- its own halo.json
            # step while the box holds the default.
            if oper == 'set' and not _is_fraction_row(op):
                # A value typed for the box (=0.3 seconds of fuse) has no opposite on
                # a row of another kind (Minimum Velocity); only a 0..1 chance has a
                # complement. The field stays as it is, and the report says so.
                results.append({**base, 'ok': True, 'skip': True,
                                'reason': 'moves against its group: a set value '
                                          'has no opposite here'})
                return
            oper, val = hm.invert_operator(oper, val)
        # `negate`/`offset` describe how this game STORES the setting relative to
        # what the magnitude means: meaning = scale * stored + offset. H1 keeps a
        # modifier that is 1 when normal and rises; H2 keeps a damage that is 0
        # when normal and falls, i.e. meaning = -stored + 1. Expressing it as a
        # mapping (rather than flipping the typed number, which only ever worked
        # for + and -) is what makes '*' and '=' agree across the two games: on
        # the base-0 field, '*2' used to multiply 0 and change nothing.
        negate = bool(op.get('negate'))
        scale = -1.0 if negate else 1.0
        offset = float(op.get('offset') or 0.0)
        field = apply_difficulty(op['field'], op, target_difficulty)
        # Optional bounds from halo.json. A probability field is 0..1 whatever
        # the operator says, and a grouped row applies one magnitude to several
        # fields at once, which makes overshoot easier to reach by accident.
        cmin = op.get('min')
        cmax = op.get('max')
        zero_is = op.get('zero_is')
        if op.get('zero_from') == 'weapon':
            # An enemy's Rate Of Fire: not one field write but a step on rate x burst
            # length, worked out per firing row from the weapon it names (_volume_of_fire).
            rows_ = _volume_of_fire(m, game, target_difficulty, registry, cls, path, oper, val,
                                    cmin=cmin, cmax=cmax, floor_share=op.get('floor_share'))
        else:
            rows_ = name_enum_results(
                m.apply_field(cls, path, field, oper, val, plugin,
                              block=op.get('block'), index=op.get('index', 0) or 0,
                              nth=op.get('nth', 0) or 0,
                              scale=scale, offset=offset,
                              clamp_min=None if cmin is None else float(cmin),
                              clamp_max=None if cmax is None else float(cmax),
                              zero_is=zero_is,
                              floor_share=None if op.get('floor_share') is None
                              else float(op['floor_share'])),
                plugin.find(field, op.get('block'), op.get('nth', 0) or 0))
        for r in rows_:
            r['effect'] = item['name']
            if op.get('redirected_from'):
                # say where the write actually landed; a Starting Shield card
                # silently raising health would read as a bug
                r['inherited_from'] = op['redirected_from']
            if negate or offset:
                r['negated'] = True     # summary marks the remapped write
            if op.get('inverse'):
                r['inverted'] = True    # moved against the row's magnitude
            if r.pop('floored', None) and r.get('ok') and not r.get('skip'):
                # The row's `floor_share` decided every element that is not 0: the step
                # asked for less than that share of the value found, and every further
                # pick writes these same numbers. Marked the way a row held by the card's
                # own constraint is -- literally True, with a reason: the parsers use the
                # same key for their COUNT of values at the field's storage limit, and the
                # dialog's used-up test asks for True (review R3a, TR2).
                r['clamped'] = True
                r['reason'] = ('the card stops at %g of the value it found'
                               % float(op['floor_share']))
            if ((cmin is not None or cmax is not None)
                    and isinstance(r.get('new'), (int, float))
                    and r.get('ok')):
                # The card's own bounds, under a key of their own. They used to go
                # under 'clamped', the key the parsers use for their COUNT of values
                # that hit the field's storage limit: a non-empty tuple is always
                # truthy, so the summary printed "(held at the field's limit)" on
                # every ok row of a bounded target, and the real count was
                # overwritten (review R2a, M6).
                r['bounds'] = (cmin, cmax)
            results.append(r)

    late_rates = []         # (item, op, ...) of the enemy Rate Of Fire rows, run last
    plan_start = len(results)
    for item in plan:
        if item.get('missing_in_db'):
            # The effect was removed or renamed out of halo.json since this run was
            # drafted, so all we hold is the frozen snapshot taken when it was picked.
            # Its tag/fields may no longer mean what they did — patching from stale
            # data is worse than not patching, so report it as skipped and move on.
            results.append({'effect': item['name'], 'tag': item['tag'], 'field': '',
                            'ok': True, 'skip': True,
                            'reason': 'no longer in halo.json — skipped '
                                      '(remove it from the run, or re-add the effect)'})
            continue
        cls, path = hm.split_tag(item['tag'])
        if betrayed and str(item.get('name') or '').startswith('Friend ') and cls != 'matg'                 and not any(op.get('squad_count') or op.get('species_swap')
                            for op in item.get('ops') or ()):
            # Betrayal turned the humans these ally cards edit by tag (their animations,
            # their models): an ally card must not act on them any more (user, 2026-10-05).
            # Friend Spawn Count stays -- it counts allies by team, and the turned squads
            # are no longer on the player's side. The matg Friend dials are the engine's.
            results.append({'effect': item['name'], 'tag': item['tag'], 'field': '',
                            'ok': True, 'skip': True,
                            'reason': 'Betrayal: the allies this card acts on fight you now'})
            continue
        plugin = registry.get(cls)
        if item.get('init_defaults'):
            # Seed enemies that lack a field/block by default (e.g. Elite grenades)
            # BEFORE the normal ops, so those scale the freshly-set baseline.
            results.extend(_apply_init_defaults(m, item['init_defaults'], registry))
        item_cls, item_path, item_plugin = cls, path, plugin
        # which of the card's own relations are broken BEFORE it writes anything
        broken_before = (_constraint_state(m, cls, path, item['constraints'], plugin)
                         if item.get('constraints') else ())
        for op in item.get('ops', []):
            # A target with its own `tag` redirects only ITSELF: before this reset the
            # redirect below stuck for every later op of the item, so a Halo 2 Stable
            # Grenades card (eqip flag first, then the hlmt flag) wrote its hlmt op
            # through the eqip plugin ("no flag ... on Flags").
            cls, path, plugin = item_cls, item_path, item_plugin
            base = {'effect': item['name'], 'tag': item['tag'], 'field': op['field']}
            if op.get('species_swap'):
                continue        # done before Betrayal / Schism (h1_species_swap), logged there
            if op.get('equip_drop'):
                # Brute equipment loadout: the element to edit is picked by which
                # equipment its tagRef points at, which no index/block target can
                # express — hence a dedicated op rather than a plugin field write.
                parsed = hm.parse_operator(op.get('op_str'))
                if not parsed:
                    results.append({**base, 'ok': False, 'reason': 'blank/invalid operator'})
                    continue
                oper, val = parsed
                for r in _apply_equipment_drop(m, str(game).strip(), op['equip_drop'], oper, val):
                    r['effect'] = item['name']
                    results.append(r)
                continue
            if op.get('sword_drain'):
                # Energy sword cost per kill, hardcoded in the Halo 2/3/ODST/Reach dlls:
                # written into the RUNNING MCC (sword_energy_live), since MCC keeps every
                # game dll locked while it runs. Stock is 0.1 per normal kill.
                parsed = hm.parse_operator(op.get('op_str'))
                if not parsed:
                    results.append({**base, 'ok': False, 'reason': 'blank/invalid operator'})
                    continue
                oper, val = parsed
                import sys as _sys
                _tk = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprint_toolkit')
                if _tk not in _sys.path:
                    _sys.path.insert(0, _tk)
                import sword_energy_live as sel
                amount = hm.OP_FUNCS[oper](sel.STOCK_AMOUNT, val)
                if op.get('min') is not None:
                    amount = max(float(op['min']), amount)
                if op.get('max') is not None:
                    amount = min(float(op['max']), amount)
                res = sel.push(str(game).strip(), amount)
                if res.get('ok'):
                    results.append({**base, 'ok': True, 'tag': 'MCC process',
                                    'old': round(res['old'], 4) if res.get('old') else res.get('old'),
                                    'new': round(res['new'], 4) if res.get('new') else res.get('new')})
                else:
                    closed = 'not running' in str(res.get('reason', ''))
                    results.append({**base, 'tag': 'MCC process', 'ok': closed, 'skip': closed,
                                    'reason': (res.get('reason') + ' -- patch again with MCC '
                                               'open' if closed else res.get('reason'))})
                continue
            if op.get('move_speed'):
                # AI ground speed (Halo 1 / Halo 2): multiply the dx,dy root motion of
                # the enemy's move animations -- the card's antr/jmad pattern, or the
                # target's own `tag` (the Drone's Flight Speed card is a bipd card with
                # one root-motion row). No tag field sets it; confirmed in game on b30
                # and 03a, 2026-10-03.
                parsed = hm.parse_operator(op.get('op_str'))
                if not parsed:
                    results.append({**base, 'ok': False, 'reason': 'blank/invalid operator'})
                    continue
                oper, val = parsed
                mult = hm.OP_FUNCS[oper](1.0, val)
                mpath = path
                if op.get('tag'):
                    _c, mpath = hm.split_tag(op['tag'])
                    base = {**base, 'tag': op['tag']}
                import halo3_reload
                rep = halo3_reload.scale_move_speed(m, mpath, mult, game=game)
                r = {**base}
                if rep.get('ok'):
                    r.update(ok=True, skip=bool(rep.get('skip')), old='move root motion',
                             new=(rep.get('reason') if rep.get('skip')
                                  else f"x{mult:g} ({rep['animations']} anim, {rep['graphs']} graph)"))
                else:
                    r.update(ok=False, reason=rep.get('reason', 'movement scale failed'))
                results.append(r)
                continue
            if op.get('damage_row'):
                # Effective / Hardened cards: one damage type x one armour class
                # (damage_rows.py) -- the matg Damage Table rows from Halo 2 on, the jpt!
                # material columns in Halo 1. After the skulls, so Tilt's values are scaled.
                import damage_rows as _dr
                for r in _dr.apply_op(m, str(game).strip(), registry, op['damage_row'],
                                      op.get('op_str'), floor=op.get('row_floor')):
                    results.append({**base, **{k: v for k, v in r.items()
                                               if k not in ('effect', 'field')}})
                continue
            if op.get('camo'):
                # Active camo on the card's characters (_apply_camo): an on/off rule,
                # so any operator switches it on.
                cpath = path
                if op.get('tag'):
                    _c, cpath = hm.split_tag(op['tag'])
                    base = {**base, 'tag': op['tag']}
                results.append({**base, **_apply_camo(m, str(game).strip(), cpath,
                                                      registry, item['name'])})
                continue
            if op.get('squad_count'):
                # More enemies, or allies with side 'ally' (enemy_count.py): the operator
                # on 0 is the share of the level's matching actors -- script spawns
                # included -- added to its squads. The card's tag is a char pattern ('objects\characters\*' for
                # every enemy). Seeded per scenario and card, so co-op machines agree.
                parsed = hm.parse_operator(op.get('op_str'))
                if not parsed:
                    results.append({**base, 'ok': False, 'reason': 'blank/invalid operator'})
                    continue
                oper, val = parsed
                pct = hm.OP_FUNCS[oper](0.0, val)
                cpath = path
                if op.get('tag'):
                    _c, cpath = hm.split_tag(op['tag'])
                    base = {**base, 'tag': op['tag']}
                import enemy_count
                rep = enemy_count.scale_enemy_count(m, game, cpath, pct, seed=item['name'],
                                                    side=op.get('side') or 'enemy',
                                                    include_boss=bool(op.get('include_boss')))
                r = {**base}
                if rep.get('skip'):
                    r.update(ok=True, skip=True, reason=rep.get('reason'))
                elif rep.get('ok'):
                    r.update(ok=True, old='%d %s (%d by script)' % (
                                 rep['base'], 'allies' if op.get('side') == 'ally' else 'enemies',
                                 rep['script']),
                             new='+%d (%s +%d) in %d of %d %s, %s' % (
                                 rep['extra'],
                                 'Insane count' if str(game).strip() in SECOND_GEN_GAMES
                                 or str(game).strip() == 'Halo 1' else 'Legendary-only',
                                 rep['extra_insane'], rep['squads'], rep['of'],
                                 'fire-teams' if str(game).strip() == 'Halo 3' else
                                 'squads' if str(game).strip() in SECOND_GEN_GAMES
                                 or str(game).strip() == 'Halo 1' else 'cells',
                                 ('%d new locations' % rep['locations']
                                  + (', %d squad(s) held at %d locations (the engine'
                                     ' seats no more)' % (rep['held'], rep['cap'])
                                     if rep.get('held') else ''))
                                 if str(game).strip() in SECOND_GEN_GAMES
                                 or str(game).strip() == 'Halo 1'
                                 else 'counts only (the engine seats them)'))
                else:
                    r.update(ok=False, reason=rep.get('reason', 'enemy count failed'))
                results.append(r)
                continue
            if op.get('function_output'):
                # The output of one of the tag's own object functions (the Reach Plasma
                # Repeater's heat per shot): not a plugin field, see function_outputs.
                parsed = hm.parse_operator(op.get('op_str'))
                if not parsed:
                    results.append({**base, 'ok': False, 'reason': 'blank/invalid operator'})
                    continue
                for r in scale_function_output(m, game, cls, path, plugin, op['function_output'],
                                               parsed[0], parsed[1], op.get('min'), op.get('max')):
                    results.append({**base, **r})
                continue
            if (op.get('reload_anim') or op.get('swap_anim') or op.get('berserk_anim')
                    or op.get('morph_anim') or op.get('infect_anim')):
                # Halo 3 reload-speed: scale the first-person reload ANIMATION length
                # (these weapons carry no tag-side Reload Time). item['tag'] is the
                # jmad fp-graph pattern; the operator supplies the multiplier.
                parsed = hm.parse_operator(op.get('op_str'))
                if not parsed:
                    results.append({**base, 'ok': False, 'reason': 'blank/invalid operator'})
                    continue
                oper, val = parsed
                mult = hm.OP_FUNCS[oper](1.0, val)   # *0.5 or =0.5 -> 0.5
                import halo3_reload
                # Same machinery, different actions: the swap is `ready` + `put_away`,
                # and an enemy's berserk is its third-person `berserk` action (a straight
                # downside for the Elite, who roars in place for ~1.5s).
                match = (('ready', 'put_away') if op.get('swap_anim') else
                         ('berserk',) if op.get('berserk_anim') else
                         MORPH_ANIM_MATCH if op.get('morph_anim') else
                         INFECT_ANIM_MATCH if op.get('infect_anim') else ('reload',))
                rep = halo3_reload.scale_reload(m, path, mult, game=game, match=match)
                r = {**base}
                if rep.get('ok'):
                    # every scaled animation at the engine's frame-count ceiling: an
                    # inverted (slowing) card is saturated there and nowhere sooner
                    r['at_limit'] = bool(rep.get('animations')) and \
                        rep.get('capped', 0) >= rep['animations']
                    r.update(ok=True, skip=bool(rep.get('skip')),
                             old=('swap anim' if op.get('swap_anim') else
                                  'berserk anim' if op.get('berserk_anim') else
                                  'morph anim' if op.get('morph_anim') else
                                  'infection anim' if op.get('infect_anim') else 'reload anim'),
                             new=(rep.get('reason') if rep.get('skip')
                                  else f"x{mult:g} ({rep['animations']} anim, {rep['graphs']} graph)"))
                else:
                    r.update(ok=False, reason=rep.get('reason', 'reload scale failed'))
                results.append(r)
                continue
            if op.get('tag'):
                # This target lives on a DIFFERENT tag from the rest of the card, so
                # the write is redirected -- one card can then set a value on a weapon
                # and the same value on its projectile without being split into two
                # cards the player would have to pick separately. Everything after
                # this point is unchanged; only where it lands moves.
                cls, path = hm.split_tag(op['tag'])
                plugin = registry.get(cls)
                base = {**base, 'tag': op['tag']}
            if op.get('placed') and (op.get('set_bit') or op.get('clear_bit')):
                # The inverted Stable Grenades card (Halo 1 / 2): a bit on the scnr
                # Equipment PLACEMENTS of this pickup, not on the tag itself.
                on = bool(op.get('set_bit'))
                results.extend(_apply_placed_flag(
                    m, game, path, op['set_bit'] if on else op['clear_bit'], on,
                    {**base, 'effect': item['name']}))
                continue
            if plugin is None:
                results.append({**base, 'ok': False, 'reason': f'no plugin for {cls}'})
                continue
            if op.get('derived'):
                # Auto-computed field: value = sum of the source fields' CURRENT
                # (post-edit) values, per tag. Ordered after the normal ops, so
                # edits to the sources are already in the in-memory image.
                results.extend(_apply_derived(m, cls, path, item['name'], op, plugin))
                continue
            if op.get('set_bit') or op.get('clear_bit'):
                # Switch ONE named flag on (set_bit) or off (clear_bit) and leave the
                # field's other bits alone (Auto Turret "Turret Follows Player" rides
                # with Orbit / Chase Speed; Stable Grenades clears or sets "Destroyed
                # By Explosions" on the grenade pickups). A tag already in the wanted
                # state is a Skipped row, so a second patch writes nothing new.
                field = op['field']
                on = bool(op.get('set_bit'))
                flag = op['set_bit'] if on else op['clear_bit']
                fld = plugin.find(field, op.get('block'), op.get('nth', 0) or 0)
                bit = ((fld or {}).get('bits') or {}).get(str(flag).strip().lower())
                if bit is None:
                    results.append({**base, 'ok': False,
                                    'reason': 'no flag %r on %s' % (flag, field)})
                    continue
                tags = m.find_tags(cls, path)
                if not tags:
                    results.append({**base, 'ok': False, 'reason': 'not present in this map'})
                    continue
                for tpath, tbase in tags:
                    cur = m.read_tag_field(tbase, field, plugin, op.get('block'),
                                           op.get('index', 0) or 0,
                                           op.get('nth', 0) or 0)
                    if cur is None:
                        results.append({**base, 'tag': f"{cls} {tpath}", 'field': field,
                                        'ok': False, 'reason': 'flags unreadable'})
                        continue
                    cur = int(cur)
                    new = (cur | (1 << bit)) if on else (cur & ~(1 << bit))
                    state = '%s %s' % (flag, 'on' if on else 'off')
                    if new == cur:
                        results.append({**base, 'tag': f"{cls} {tpath}", 'field': field,
                                        'effect': item['name'], 'ok': True, 'skip': True,
                                        'old': cur, 'new': 'already %s' % state,
                                        'reason': 'already %s' % state})
                        continue
                    if op.get('unshare'):
                        # the flag must reach THIS tag only, not one sharing its block
                        u = _unshare_top_block(m, cls, tbase, fld)
                        if u is None:
                            results.append({**base, 'tag': f"{cls} {tpath}", 'field': field,
                                            'ok': False, 'reason': 'its block is shared with '
                                            'another tag and the map has no slack for a '
                                            'private copy'})
                            continue
                        if u == 'copied':
                            state += ', own copy of %s' % (fld['block_chain'][0])
                    m.write_tag_field(tbase, field, new, plugin, op.get('block'),
                                      op.get('index', 0) or 0,
                                      op.get('nth', 0) or 0)
                    results.append({**base, 'tag': f"{cls} {tpath}", 'field': field,
                                    'effect': item['name'], 'ok': True,
                                    'old': cur, 'new': '%d (%s)' % (new, state)})
                continue
            if op.get('set') is not None:
                # Fixed set: force the field to a constant regardless of magnitude
                # (e.g. an enum enabler like Special-Fire Mode -> Overcharge). The
                # value may be an enum OPTION NAME, resolved via the plugin.
                field = apply_difficulty(op['field'], op, target_difficulty)
                fld = plugin.find(field, op.get('block'), op.get('nth', 0) or 0)
                sval = op['set']
                if isinstance(sval, str):
                    sval = (fld or {}).get('options', {}).get(sval.strip().lower())
                if sval is None:
                    results.append({**base, 'ok': False,
                                    'reason': f"unknown set value {op['set']!r}"})
                    continue
                if op.get('unshare') and fld:
                    # as the flag ops do: the value must reach THIS tag only (Stable
                    # Grenades' vitality on H3/ODST's shared plasma/firebomb pickup block)
                    if any(_unshare_top_block(m, cls, tb, fld) is None
                           for _tp, tb in m.find_tags(cls, path)):
                        results.append({**base, 'ok': False, 'field': field,
                                        'reason': 'its block is shared with another tag and '
                                        'the map has no slack for a private copy'})
                        continue
                for r in name_enum_results(
                        m.apply_field(cls, path, field, 'set', float(sval), plugin,
                                      block=op.get('block'), index=op.get('index', 0) or 0,
                                      nth=op.get('nth', 0) or 0), fld):
                    r['effect'] = item['name']
                    results.append(r)
                continue
            if op.get('zero_from') == 'weapon':
                # An enemy's Rate Of Fire is worked out from the WEAPON its firing row names
                # (weapon_rate: the rate a held trigger really fires). The run's weapon cards
                # write that same tag -- More Shooting its Rounds Per Second -- so the step
                # waits until every other card op has landed and reads the weapon then.
                # Before, it read the weapon at its own turn: the result hung on the order
                # of the cards in the plan, and an answer kept on the map object from an
                # earlier op hid a later change.
                late_rates.append((item, op, base, cls, path, plugin))
                continue
            _value_op(item, op, base, cls, path, plugin)

        # Relations between two of this effect's own fields, held after every op of
        # the effect has landed (see _apply_constraints).
        if item.get('constraints'):
            # on the CARD's tag: cls / path / plugin still hold the last op's, and that
            # op may have redirected itself onto another tag
            results.extend(_apply_constraints(m, item_cls, item_path, item['name'],
                                              item['constraints'], item_plugin,
                                              broken_before))

    if late_rates:
        # the weapons as the run's cards leave them: no answer kept from before
        m.__dict__.pop('_weapon_rate_memo', None)
        for _late in late_rates:
            _value_op(*_late)

    # A card whose tag simply isn't in this map is not a broken card when the tag was
    # never guaranteed: that enemy doesn't fight on this level, or that escort isn't on
    # it. Kikowani has no Hunters, so the Hunter's fuel cannon (a weap tag under
    # objects\characters, which otherwise reads like a failed player-weapon patch) and
    # every Flood/Elite card reported as failures. Downgrade them to skips so a real
    # failure stays visible in the report.
    if absent_ok:
        for i in range(plan_start, len(results)):
            r = results[i]
            if (not r.get('ok') and r.get('reason') == 'not present in this map'
                    and (r.get('effect'), r.get('tag')) in absent_ok):
                results[i] = {**r, 'ok': True, 'skip': True,
                              'reason': 'not on this level'}

    if extra_squads and str(game).strip() in SECOND_GEN_GAMES:
        # Structural, and deliberately before the respawn profile so both grow-block
        # passes happen together. {squad name: extra actors}.
        for _sq, _n in sorted(extra_squads.items()):
            results.append(_h2_duplicate_squad(m, registry, _sq, int(_n or 0)))

    if tartarus and str(game).strip() == 'Halo 2':
        # 08b's boss script sets Tartarus's health outright every phase, so his health
        # and the cannot-die pin are edited in the compiled script (tartarus.py). Other
        # levels have no tartarus_boss_fight script and are left alone silently.
        import tartarus as _tartarus
        for _r in _tartarus.apply(m, _scnr_base(m), _block_base,
                                  hp_mult=tartarus.get('hp_mult', 1.0),
                                  killable=bool(tartarus.get('killable'))):
            if not _r.get('skip'):
                results.append(_r)

    if add_respawn_profile and str(game).strip() in SECOND_GEN_GAMES:
        # BEFORE the emptying below: the copy is taken from profile 0 as the level
        # ships it. With "Keep coop respawn weapons vanilla" it then holds the level's
        # own weapons for a respawn; without it, it is emptied with the others. Behind
        # the emptying the copy would be empty either way (the user, 2026-12-29: "Add
        # a respawn profile where Halo 2 lacks one - stays."). Structural (it relocates
        # the profile block to end-of-image), and a no-op on the 12 maps that already
        # ship a respawn profile of their own. It acts on a level without markers too.
        _rp = _h2_add_respawn_profile(m, registry)
        if _rp is not None:                 # None = the map already has one
            results.append(_rp)

    # THE MARKERS DECIDE, once, for weapons, equipment and grenades together (review N4;
    # the user, 2026-12-29: "Starting profile use should be removed entirely from the
    # enhancer and replaced with the use of the enhancer markers.", and on a map without
    # them: "Should not exist, but leave the level's own loadout alone and say so in
    # the patch report."). Before anything is emptied: without a marker there is
    # nowhere to place, and emptying the profiles all the same would leave the player
    # with nothing at all. Until then only the WEAPONS passed a gate -- and fell back to
    # writing the picks into the profile -- while equipment and grenades went to the
    # start point (Halo 3, ODST, Reach, Halo 4) or failed under a row that said they
    # had been placed.
    #
    # What still acts on such a level, as before and by the user's own choice of those
    # options: "Empty the coop respawn weapons", the clearing of "Use Previous Mission
    # Weapons" below, the two "remove the level's own ..." options, the Halo 2 respawn
    # profile above and Halo 3's "keep weapons after the Guilty Spark fight".
    if ((starting or {}).get('empty') or spawn_weapons or spawn_equipment
            or spawn_grenades) and not players_have_markers(m, game):
        if starting:
            starting = dict(starting, empty=False)
        spawn_weapons = spawn_equipment = spawn_grenades = None
        results.append({'effect': 'starting items', 'ok': False,
                        'reason': 'this map carries no enhancer marker for a player '
                                  '(%s1, %s2): its own starting loadout is left as it '
                                  'is, and nothing is placed'
                                  % (REACH_MARKER_PREFIX, REACH_MARKER_PREFIX)})

    if starting:
        results.extend(_empty_starting_weapons(m, game, registry, starting))
        results.extend(_clear_previous_mission_weapons(m, game))

    if clear_profile_equipment or clear_profile_grenades:
        # AFTER the emptying of the weapon slots: Reach tells its player profiles apart
        # by the armour ability ref this empties.
        results.extend(_clear_profile_loadout(m, game, registry,
                                              equipment=clear_profile_equipment,
                                              grenades=clear_profile_grenades))

    if fix_h2_fuel_rod:
        # Options -> Patching -> Bugfixes. Before the card ops, like any tag fix.
        results.extend(_fix_h2_fuel_rod_group(m, game))
    # The Halo 2 SAW port's bullet onto the AR's damage group (always; see the helper).
    results.extend(_fix_h2_saw_group(m, game))
    # A ramp or recharge TIME a card (or a port's balance) has moved takes its runtime
    # rate along: the engine reads the rate (see _RUNTIME_TWINS). After every value op.
    # Halo 1 has had this for its triggers since the Plasma Repeater port
    # (sync_h1_trigger_rates, below, which also covers the error ramp).
    if str(game).strip() != 'Halo 1':
        results.extend(sync_runtime_twins(m, game, registry))
    if 'famine' in _skull_names:
        # Famine's placed-weapon half: after the card ops (a Magazine card sets the
        # default it halves) and BEFORE the tool appends its own marker weapons below.
        results.extend(_famine_placements(m, str(game).strip(), registry))
    if spawn_weapons:
        results.extend(_apply_spawn_weapons(m, game, spawn_weapons, registry))
    if spawn_equipment:
        # Halo 3 starting equipment. Structural (it grows the Equipment block by
        # relocating it), so it runs after every value op — but before the zoom UI,
        # which relocates HUD blocks and would otherwise compete for the same slack.
        results.extend(_apply_spawn_equipment(
            m, game, spawn_equipment,
            odst_all_insertions=bool((spawn_equipment or {}).get('all_insertions'))))

    # The Auto Turret reaches a level by TWO routes -- granted in the loadout
    # (spawn_equipment) and scattered through the map's placements by its Map Presence
    # card (equipment_swaps) -- and its driver fights for the Guardians either way. An
    # earlier version keyed only off the loadout, which is the recurring bug in this
    # codebase: fix one path, leave the other. Both are checked here, once, after both
    # have run. Every H3 and ODST map carries the turret's tags (the rebuilds brought
    # them in everywhere), so wherever it can turn up, this can correct it.
    if spawn_grenades:
        # After the abilities: those claim the named markers' own placements first.
        results.extend(_apply_spawn_grenades(m, game, registry, spawn_grenades))

    if h4_ability_visibility and str(game).strip() == 'Halo 4':
        # After every placement pass, so 'lift' sees the abilities the run put down.
        results.extend(_h4_ability_visibility(m, h4_ability_visibility))

    if _run_grants_autoturret(spawn_equipment, equipment_swaps):
        results.extend(_fix_autoturret_team(m, game, registry))

    if turret_first_person:
        # A carried turret's third-person camera ignores magnification: drop it for
        # the turrets this patch gives a Zoom. One flag bit, no growth.
        results.extend(_turret_first_person(m, game, turret_first_person))

    if zoom_ui:
        # Structural growth LAST: copy a donor scope overlay into each scopeless
        # target weapon's HUD tag. Done after every value op so the relocated HUD
        # block can't disturb them.
        results.extend(_apply_zoom_ui(m, game, zoom_ui, prefer_donor=zoom_donor))
    # After the graft (a grafted scope is level-1-only too) and every value op (a Zoom
    # card's second stage): level-1-only HUD states also show at level 2.
    results.extend(_second_zoom_hud(m, game, registry.get('weap') if registry else None))

    if equipment_drop:
        # Reach / Halo 4: a dying player drops the armour ability (see _equipment_drop).
        results.extend(_equipment_drop(m, game))

    if hostile_sentinels:
        # Halo 4: the map's Sentinels fight the player (see _h4_hostile_sentinels).
        results.extend(_h4_hostile_sentinels(m, game))

    if str(game).strip() == 'Halo Reach':
        # m20's level script overrides the Target Locator's strike count; drop it so
        # the airstrike tag (and the Airstrike card) decides (_drop_airstrike_override).
        results.extend(_drop_airstrike_override(m))
        # ONI Sword Base's gatehouse no longer needs a Target Locator in hand (Map
        # Presence can swap the level's only one away) -- Options -> Bugfixes -> Softlocks.
        # Only on a patch FROM THE BASELINE, like the Hunter drop: the single-field debug
        # patch (from_baseline=False) passes no options, and with the old default of True
        # it wrote this edit into the live map with the option switched off (review R2a,
        # M5). The default is False now: a caller that does not ask writes nothing.
        if softlock_m20 and from_baseline:
            results.extend(_drop_target_locator_gate(m))

    if enemy_colors:
        # Per-rank colour overrides from the Enemy colours options (enemy_colors.py).
        # Visual only; the baseline rebuild means a cleared override is stock again.
        import enemy_colors as _ec
        results.extend(_ec.apply(m, game, enemy_colors))

    if par_time_scale and par_time_scale != 1:
        # Halo 3 on: the scenario's own par-time thresholds (see _scale_par_time). The
        # careerdb.xml half, which covers every game, is written by the enhancer.
        results.extend(_scale_par_time(m, game, float(par_time_scale)))

    if keep_reticle:
        # After the scope graft, so it sees the final HUDs; it never touches scope
        # widgets (they are zoom-ONLY, not hidden-on-zoom). Map-wide, idempotent.
        results.extend(_keep_reticle(m, game, registry.get('weap') if registry else None))

    if keep_title_hud:
        # Keep the HUD up through chapter/cinematic titles. An in-map script edit, so
        # unlike the h1/h2/h3_keep_hud tools it needs no editing kit and no rebuild --
        # which is what makes it usable as a run option at all. Halo 1 and Halo 2 are
        # edited by opcode (hud_titles.H1_OPCODES / H2_OPCODES); a map rebuilt with
        # h1/h2_keep_hud.py already lacks the hides and reports nothing to remove.
        import hud_titles
        rep = hud_titles.remove_title_hud_hiding(m, game, _block_base, _scnr_base(m))
        row = {'tag': 'scnr', 'field': 'chapter title HUD',
               'effect': 'Keep HUD during titles'}
        if rep.get('skip'):
            row.update(ok=True, skip=True, reason=rep.get('reason'))
        elif rep.get('ok') and rep.get('removed', 0) == 0 and not rep.get('released'):
            # a skip that is IN EFFECT: the map was built without the hide calls, so
            # the HUD already stays up (read as "skipped but applies" in the 2026-10-17
            # co-op logs)
            if str(game).strip() in hud_titles.SCRIPTS or str(game).strip() == 'Halo 4':
                # Halo 3 / ODST / Reach / Halo 4: only a title's own hides are removed;
                # the rebuilt Halo 3 kit has none left, and ODST's titles never hide
                row.update(ok=True, skip=True,
                           reason='no chapter title hides the HUD on this level; the '
                                  'cutscene fades stay (%d HUD call(s) kept)'
                                  % rep.get('kept', 0))
            else:
                row.update(ok=True, skip=True,
                           reason='already in the map: it was built without the title '
                                  'hide calls, so the HUD stays up (%d restore(s) kept)'
                                  % rep.get('kept', 0))
        elif rep.get('ok'):
            row.update(ok=True, skip=False,
                       old='hidden',
                       new='%d hide call(s) removed, %d restore(s) kept%s'
                           % (rep.get('removed', 0), rep.get('kept', 0),
                              ', %d cutscene restore(s) moved to where the player '
                              'already has control during a title' % rep['released']
                              if rep.get('released') else ''))
        else:
            row.update(ok=False, reason=rep.get('reason', 'script edit failed'))
        results.append(row)

    if (keep_loadout or skip_space) and str(game).strip() == 'Halo Reach':
        # Reach story-flow script edits (reach_scripts.py): the mid-mission loadout
        # resets on m10/m35, and Long Night of Solace's space section.
        import reach_scripts
        mission = os.path.splitext(os.path.basename(map_path))[0].lower()
        for on, fn, label in ((keep_loadout, reach_scripts.keep_loadout,
                               'Keep loadout through travel'),
                              (skip_space, reach_scripts.skip_space,
                               'Skip the space section')):
            if not on:
                continue
            rep = fn(m, mission, _block_base, _scnr_base(m))
            if rep.get('quiet'):
                continue          # a level-specific edit says nothing on other levels
            row = {'tag': 'scnr', 'field': 'level script', 'effect': label}
            if rep.get('skip'):
                row.update(ok=True, skip=True, reason=rep.get('reason'))
            elif rep.get('ok'):
                row.update(ok=True, old='vanilla',
                           new=rep.get('reason') or '%d of %d reset call(s) removed (%s)'
                           % (rep['removed'], rep['found'], ', '.join(rep['profiles'])))
            else:
                row.update(ok=False, reason=rep.get('reason', 'script edit failed'))
            results.append(row)

    if softlock_l300 and from_baseline and str(game).strip() == 'Halo 3: ODST':      # see softlock_m20
        # Coastal Highway: the final defence's two untimed waits (the group, then both
        # Hunters dead) get a time limit, so a Hunter left behind the highway doors cannot
        # stop the level (play session 2026-12-12; odst_scripts.hunter_gate_timeouts)
        import odst_scripts
        _mission = os.path.splitext(os.path.basename(map_path))[0].lower()
        _rep = odst_scripts.hunter_gate_timeouts(m, _mission, _block_base, _scnr_base(m))
        if not _rep.get('quiet'):
            _row = {'tag': 'scnr', 'field': 'final defence (level script)',
                    'effect': 'Coastal Highway wave timeouts'}
            if _rep.get('ok'):
                _row.update(ok=True, old='waits until both Hunters are dead',
                            new=_rep.get('reason'))
            else:
                _row.update(ok=bool(_rep.get('skip')), skip=bool(_rep.get('skip')),
                            reason=_rep.get('reason'))
            results.append(_row)

    if odst_skip_tutorial and str(game).strip() == 'Halo 3: ODST':
        # Mombasa Streets: skip the Rookie's tutorial, map from the pod (odst_scripts.py)
        import odst_scripts
        mission = os.path.splitext(os.path.basename(map_path))[0].lower()
        rep = odst_scripts.skip_tutorial(m, mission, _block_base, _scnr_base(m))
        if not rep.get('quiet'):
            row = {'tag': 'scnr', 'field': 'level script',
                   'effect': 'Skip the tutorial (map from the start)'}
            if rep.get('skip'):
                row.update(ok=True, skip=True, reason=rep.get('reason'))
            elif rep.get('ok'):
                row.update(ok=True, old='vanilla', new=rep.get('reason'))
            else:
                row.update(ok=False, reason=rep.get('reason', 'script edit failed'))
            results.append(row)

    if h3_keep_loadout and str(game).strip() == 'Halo 3':
        # Halo re-arms every player after the Guilty Spark fight (h3_scripts.py): the
        # call loses its reset, and the profiles it names are emptied.
        import h3_scripts
        mission = os.path.splitext(os.path.basename(map_path))[0].lower()
        rep = h3_scripts.keep_loadout(m, mission, _block_base, _scnr_base(m))
        if not rep.get('quiet'):
            row = {'tag': 'scnr', 'field': 'level script',
                   'effect': 'Keep loadout through the Guilty Spark fight'}
            if rep.get('skip'):
                row.update(ok=True, skip=True, reason=rep.get('reason'))
            elif rep.get('ok'):
                emptied = _empty_named_profiles(m, 'Halo 3', registry, rep['profiles'])
                if emptied is None:
                    row.update(ok=False, reason='reset cleared, but the starting profile '
                                                'layout is unavailable to empty %s'
                                                % ', '.join(rep['profiles']))
                else:
                    row.update(ok=True, old='vanilla',
                               new='%s; profile(s) %s emptied' % (
                                   rep['reason'], ', '.join(map(str, emptied)) or 'none'))
            else:
                row.update(ok=False, reason=rep.get('reason', 'script edit failed'))
            results.append(row)

    if h4_keep_loadout and str(game).strip() == 'Halo 4':
        # Infinity's rally teleport re-applies a starting profile (h4_scripts.py).
        import h4_scripts
        mission = os.path.splitext(os.path.basename(map_path))[0].lower()
        rep = h4_scripts.keep_loadout(m, mission, _block_base)
        if not rep.get('quiet'):
            row = {'tag': 'hsdt', 'field': 'level script',
                   'effect': 'Keep loadout through travel'}
            if rep.get('skip'):
                row.update(ok=True, skip=True, reason=rep.get('reason'))
            elif rep.get('ok'):
                row.update(ok=True, old='vanilla', new=rep.get('reason'))
            else:
                row.update(ok=False, reason=rep.get('reason', 'script edit failed'))
            results.append(row)

    if skip_flight and str(game).strip() == 'Halo 4':
        # Halo 4 story-flow script edit (h4_scripts.py): Midnight starts at the crash.
        import h4_scripts
        mission = os.path.splitext(os.path.basename(map_path))[0].lower()
        rep = h4_scripts.skip_flight(m, mission, _block_base)
        if not rep.get('quiet'):
            row = {'tag': 'hsdt', 'field': 'level script',
                   'effect': 'Skip the opening flight'}
            if rep.get('skip'):
                row.update(ok=True, skip=True, reason=rep.get('reason'))
            elif rep.get('ok'):
                row.update(ok=True, old='vanilla', new=rep.get('reason'))
            else:
                row.update(ok=False, reason=rep.get('reason', 'script edit failed'))
            results.append(row)

    if remove_cutscenes and str(game).strip() in THIRD_GEN_GAMES:
        # Halo 3 opt-in: neutralise the Cortana/Gravemind vision cutscenes on the map
        # (in-place HSC statement-skip). Runs from the pristine baseline like everything
        # else, so it's reversible by turning the option off and re-patching.
        import halo3_cutscene
        rep = halo3_cutscene.remove_cortana_flicker(m)
        r = {'tag': 'scnr', 'field': 'Cortana/Gravemind cutscenes',
             'effect': 'Remove Halo 3 cutscenes'}
        if rep.get('ok'):
            r.update(ok=True, skip=(rep['edits'] == 0),
                     old='present', new=f"removed ({rep['removed_exprs']} exprs)")
        elif rep.get('reason') == 'no cutscene recipe for this map':
            r.update(ok=True, skip=True, reason=rep['reason'])   # H3 map w/o cutscenes: N/A
        else:
            r.update(ok=False, reason=rep.get('reason', 'cutscene removal failed'))
        results.append(r)
        if str(game).strip() == 'Halo 3':
            # What the recipe leaves (h3_visions.py): the header scripts' slowdown,
            # screen effect and HUD flicker on every map, and the moments' remaining
            # effect calls. Voice lines stay.
            import h3_visions
            vrep = h3_visions.strip_visions(m, _block_base, _scnr_base(m))
            v = {'tag': 'scnr', 'field': 'vision slowdown and effects',
                 'effect': 'Remove Halo 3 cutscenes'}
            if not vrep.get('ok'):
                v.update(ok=False, reason=vrep.get('reason', 'script edit failed'))
            elif vrep.get('stuck'):
                v.update(ok=False, reason='%d call(s) removed, %d could not be '
                                          '(the only statement of their block)'
                                          % (vrep['removed'], vrep['stuck']))
            else:
                v.update(ok=True, skip=not vrep.get('removed'), old='present',
                         new='%d call(s) removed (slowdown, screen effect, briefing '
                             'camera); voices kept' % vrep.get('removed', 0),
                         reason=vrep.get('reason'))
            results.append(v)

    if no_level_prepare and str(game).strip() in THIRD_GEN_GAMES:
        # Options 'Disable Pre-Loading' (its dll half: next_map_prefetch.sync): drop the level script's
        # `game_level_prepare` (h3_level_prepare.py), so MCC does not open the next map
        # before this level ends and a patch made then still takes. ODST calls it in
        # every level; Halo 3 never does (Skipped). Fresh from the baseline each patch.
        import h3_level_prepare
        results.append(h3_level_prepare.result_row(
            h3_level_prepare.remove_level_prepare(m, game)))

    if sprint:
        # Sprint tuning (speed + duration/cooldown/enable). Whole-map, value-only,
        # so order among the structural passes doesn't matter — do it last.
        results.extend(_apply_sprint(m, game, registry, sprint))
    if h4_sprint:
        # Halo 4's own sprint. Independent of the ability mod above: it is a scenario
        # + matg edit, and only the 'restore' mode writes at all.
        results.extend(_apply_h4_sprint(m, game, registry, h4_sprint))
    if odst_downgrade is not None:
        # Placement rewrite, so it belongs with the structural passes rather than the
        # value ops. `keep` is the variants a player actually drafted.
        results.extend(apply_odst_downgrade(m, odst_downgrade))
    if equipment_ai_drops:
        # Whole-tag flag flip, independent of the value ops, so order does not matter.
        results.extend(apply_equipment_ai_drops(m, game))
    if red_plasma:
        # ODST only. After the per-field ops so it composes on top of whatever the
        # run patched onto the plasma rifle, rather than being overwritten by it.
        results.extend(apply_red_plasma_as_brute(m, registry, red_plasma))

    if no_immunities:
        # Options -> Patching 'No immunities': the ABSOLUTE minimum (user, 2026-10-08) --
        # after every skull and card, every armour row below 0.1 (0 = immune) becomes 0.1,
        # so neither Tilt nor a Hardened card can take one below it. The player's own rows
        # get it too.
        import damage_rows as _dr
        results.extend(_dr.lift_immunities(m, str(game).strip()))
    if str(game).strip() == 'Halo 1':
        # Halo 1 ramps rate of fire and error by the trigger's RUNTIME rates, which tool
        # bakes from the times at build (rate = 1/(30 x time), time 0 -> 1.0; measured on
        # every a30 trigger). A card or port row that changes a time alone does nothing in
        # game (the Plasma Repeater port, 2026-10-11), so the rates follow the times here,
        # after every value op.
        results.extend(sync_h1_trigger_rates(m))
    if mags_before:
        # LAST of the value passes: it reads the magazine every other op has finished
        # with, so anything that moves it -- a card, a skull, a port's balance -- is
        # already accounted for.
        results.extend(apply_ammo_display(m, game, registry, mags_before))
    # A block that could not be grown because the map's free space ran out: one row for
    # the whole patch, whoever was refused (some passes have no row of their own for it).
    results.extend(slack_rows(m))

    backup_path = None
    if any(r.get('ok') and not r.get('skip') for r in results):
        if backup:
            if not bak.exists():                    # keep the pristine original
                bak.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(map_path, bak)
            backup_path = str(bak)
        m.save(map_path)
    return results, backup_path
