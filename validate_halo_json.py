"""halo.json validator — run it after editing the effect database.

    python validate_halo_json.py

Two kinds of check:

  STRUCTURE  — read from halo.json alone, no maps or plugins needed. Catches the
               traps that are invisible until a specific game is played.
  RESOLUTION — for every effect, for each game it declares, resolve the tag on the
               real maps and confirm each target field exists in the plugin AND
               reads on at least one matching tag. The maps are the pristine
               BASELINES of every mission in halo.json (what a patch rebuilds from),
               and the run prints which ones it read.

Exit code is 0 only when nothing is reported.
"""
import json
import os
import struct
import sys

TOOL = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOL)
import halo_map as hm                                    # noqa: E402
import halo_patch as hp                                  # noqa: E402
# The app's own gate: ModifierDatabase._game_ok and the tables it reads (which game
# inherits another's cards, where an Options switch fields a hero). Imported, not
# copied -- the copy declared_games() used to be never learnt the ODST inheritance.
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import halo_enhancer as he                               # noqa: E402

BS = chr(92)
MCC = os.path.abspath(os.path.join(TOOL, '..'))
# Resolved rather than hardcoded: Assembly moved off the Steam drive and every
# CLI tool that had the old path baked in stopped finding it.
import assembly_plugins

PLUGINS = assembly_plugins.plugins_dir()

# The game's map folder under the MCC root (CONFIG map_game_folder). WHICH maps are read
# is not listed here any more: it is every mission of halo.json's own Missions list (see
# MAPS below), each from its pristine BASELINE.
FOLDERS = {'Halo 1': 'halo1/maps', 'Halo 2': 'halo2/h2_maps_win64_dx11',
           'Halo 3': 'halo3/maps', 'Halo 3: ODST': 'halo3odst/maps',
           'Halo Reach': 'haloreach/maps', 'Halo 4': 'halo4/maps'}
SUBDIRS = {'Halo 1': ['Halo1MCC', 'Halo1'], 'Halo 2': ['Halo2MCC', 'Halo2'],
           'Halo 3': ['Halo3MCC', 'Halo3'], 'Halo 3: ODST': ['ODSTMCC', 'ODST'],
           'Halo Reach': ['ReachMCC', 'Reach'], 'Halo 4': ['Halo4MCC', 'Halo4']}

problems = []



# Findings that have been LOOKED AT and accepted, keyed (game, label, field). Every one
# is the empty-block class: the tag resolves and the field is in the plugin, but the
# block has no elements because the tag inherits it. Suppressed by default so a clean
# run means "nothing new broke"; --all lists them with the reason.
#
# ADD TO THIS ONLY after establishing WHY, and prefer fixing: a card whose block is
# empty can often be made live with `init_defaults` + `grow`, which is how the hero
# cards reach blocks their tags do not own -- or GATED OUT of that game, which is what
# happened to the nine Halo 4 Hunter and Sentinel rows that used to sit here. Accepting
# a finding only keeps it quiet; the card goes on being offered and patched, and the
# write goes on landing nowhere. Prefer the gate.
# (Empty since review U5 V8: its two entries, the Reach Gravity Hammer's Reload / Switch
# Penalty, sat on a card that carries `"ignore": "yes"` -- never offered and never
# patched, so there is nothing to accept. An ignored card is not resolution-checked.)
ACCEPTED = {
}
_seen_accepted = []

inert = []
# Rule 12's second list: single ROWS that change nothing while their card still does
# something (another row moves, or the row moves on another difficulty). Counted, shown
# with --all, not a problem.
dead_rows = []
# Rule 12's third list (review R2c-val, V1): a PORTED weapon's card, or row, that moves only
# one of the two numbers the port catalog writes for its field -- the balanced `value`
# (Balance on, the default) or the source game's `original` (Balance off). The rule accepts
# a row that moves EITHER, so a card that is dead on the number the default settings write
# passed unlisted: the SAW's Fire Recovery Time in Halo 2, Halo 3 and ODST multiplied a
# balanced 0. Counted, shown with --all, and QUIET: the list was kept from being a problem
# while that card waited for the user, who has since withheld it in those three games
# ("Withhold.", 2026-12-29; review N17). What is left on it are single rows of cards whose
# other rows move. A WHOLE card that turns up here again is dead under one Balance setting
# and wants the same decision: offered as it is, or withheld in that game.
balance_dead = []
# Rule 16's list: rows with no `index` whose block holds SEVERAL elements on a tag the
# card names -- the patcher writes element 0 and no other. Counted, shown with --all.
# Not a verdict: for an attitude set (Evasion / Search / Pre-Search hold a Normal, a
# Timid and an Aggressive element from Halo 2 to ODST) the other two are simply missed,
# but the elements of Weapons Properties are one per WEAPON, and the first may be meant.
# A row leaves the list by SAYING which entries it means: "index": "all", a number, or
# 0 for the first on purpose. The list was gone through row by row and is empty since
# review N7 (2026-12-31); what was decided, and why, is in that commit: a weapon whose
# second barrel is another shot (the Plasma Pistol's and the Boltshot's charged one) keeps
# its normal cards on the first and has "(Charged)" cards for the second; one gun with
# two barrels for the same shot (a free and a locked rocket) takes "all"; a species'
# aim rows take "all"; and the barrel named is the one the trigger FIRES (Halo 2's
# Carbine fires its second). A row that turns up here again wants the same question.
first_only = []
# Rule 13's second list: rows of a Halo 3 card that its ODST version does not write at
# all (the card does less there). Counted, shown with --all, not a problem.
unmirrored = []
# Rule 19's second list: a Thunderstorm / Downpour skull on a level that lists its enemy,
# where every palette entry of that enemy fights FOR the player, is a boss or (Halo 1)
# never spawns. The ladder is right to leave those, and the offer rule does not deal the
# skull there (ModifierDatabase.ladder_can_move). Counted, shown with --all, not a problem.
ladder_idle = []
# Rule 20's second list: an Assassins skull on a level that lists its enemy while no squad
# of the map names a character the skull's tag matches (the character is on the map, nobody
# spawns it): the level's list is wider than the level, the skull has nobody to reach.
# Counted, shown with --all, not a problem: the list itself is rule 23's matter.
camo_idle = []
# Rule 23's second list: a level of Halo 3 or a later game that lists an enemy none of its
# squads names. In Halo 1 and Halo 2 that answer is a problem; in the later games a squad
# is fire-teams and cells, and the same answer is listed here until it has been confirmed
# level by level. Counted, shown with --all, not a problem.
list_unfielded = []
# Rule 28's second list: a balance row of weapon_ports_catalog.json whose field the game's
# plugin does not hold, LOOKED AT and accepted (PORT_ROWS_NO_FIELD): the game has no such
# field, so the port's number has nowhere to go. Counted, shown with --all, not a problem.
port_rows_known = []
# Rule 29's second list: a level that lists a KNOWN enemy family in a game in which none of
# the family's cards is offered. Nothing is dealt for it there, as for a name that does not
# exist -- but the name is right and the cards are what is missing (five earlier commits held
# such names until the cards were written). Counted, shown with --all, not a problem.
list_no_cards = []
# Rule 30's list: a card that is offered only where it finds a row to change
# (`requires_own_row`), in a game where its pick changes NOTHING on any baseline as shipped
# -- the enemy owns no such row (Halo 4's Grunts own no firing row), or the row it owns
# holds a 0 that no multiplier moves (a Halo 2 Jackal's chance to fire wildly when dying)
# -- and the card is held back there until an Armed pick gives the enemy a row the pick
# does change (ModifierDatabase._own_row_ok; review N12 and N13). The gate is what
# ACCEPTED's note above asks for in place of an accepted finding. Counted, shown with
# --all, not a problem.
own_row_wait = []


def report(msg, quiet=False):
    (inert if quiet else problems).append(msg)


_UNREAD = set()


def unread(game, mid, why):
    """A mission that could not be read is a PROBLEM -- once a run, whichever walk meets it
    first. The rules that give one verdict per mission (15 humans, 19 ladder, 20 camo, 21
    twins) do not run for it and no other map can stand in, so a printed note left the run
    at "0 problem(s)", exit 0, with a level unjudged (review R2c-val, V2 and V3)."""
    if (game, mid) not in _UNREAD:
        _UNREAD.add((game, mid))
        report(f'{game} {mid}: {why}')


# ---------------------------------------------------------------- load
with open(os.path.join(TOOL, 'halo.json'), encoding='utf-8') as f:
    DB = json.load(f)
GAMES = list(DB['Missions'].keys())
# game -> (map folder, the missions to read). Every mission the run can play, in halo.json's
# order. These used to be hand-kept samples: they named two maps no mission plays (Halo 2
# 01a_tutorial, Halo 3 005_intro -- a tag resident only there would have counted as
# resolving) and left out nine that are played (Halo 2 01b / 03b / 04a / 06b / 07a / 08a,
# ODST sc100 / sc150, Reach m70_bonus): ODST's SAW port lives on sc150 alone.
MAPS = {g: (FOLDERS[g], list(DB['Missions'][g])) for g in GAMES if g in FOLDERS}


def resolve_gamed(v, game):
    """Mirror of the app's per-game resolution: exact match, else 'default', else
    the nearest EARLIER game (a later game's value must never leak backwards)."""
    if not isinstance(v, dict):
        return v
    if game in v:
        return v[game]
    if 'default' in v:
        return v['default']
    order = [g for g in GAMES if g in v]
    if not order:
        return None
    idx = GAMES.index(game) if game in GAMES else len(GAMES)
    earlier = [g for g in order if GAMES.index(g) <= idx]
    return v[earlier[-1]] if earlier else None


def declared_games(eff):
    """Which games an effect is OFFERED in: ModifierDatabase._game_ok ITSELF, the code
    that gates a card, asked once per game.

    This used to be a hand-written copy that returned the literal `game` list, and
    `_game_ok` also admits a game whose CONFIG `game_inherits` parent is listed (ODST
    inherits Halo 3's cards). So every card ODST gets by inheritance -- 657 of them,
    more than half of what ODST offers -- was never resolution-checked there, while
    the run printed 0 problems (review U5 V1). An unknown name in `game` gates nothing
    in and is reported by structure rule 8.

    Note it does NOT infer anything from the tag dict: `_game_ok` returns True
    whenever there is no explicit `game` key, so a per-game tag dict alone does not
    restrict an effect. An effect with tag keys {H1, H2} and no `game` key is still
    offered in H3, where `resolve_gamed` silently falls back to the H2 tag."""
    parse = he.ModifierDatabase._parse_games
    mod = {'games': parse(eff.get('game')), 'skip_games': parse(eff.get('skip_games'))}
    return [g for g in GAMES if he.ModifierDatabase._game_ok(mod, g)]


def iter_effects():
    """(label, effect, weapon_or_None) for every effect in the database."""
    pm = DB.get('Player Modifiers', {})
    for n, e in (pm.get('General Modifiers') or {}).items():
        yield f'Player/{n}', e, None
    for w, effs in (pm.get('Specific Weapon Modifier') or {}).items():
        for n, e in effs.items():
            yield f'{w}/{n}', e, w
    # Equipment is a sibling top-level section, keyed like weapons.
    for q, effs in (DB.get('Equipment') or {}).items():
        for n, e in effs.items():
            yield f'{q}/{n}', e, None
    em = DB.get('Enemy modifiers', {})
    for n, e in (em.get('General modifiers') or {}).items():
        yield f'EnemyGen/{n}', e, None
    for enemy, effs in (em.get('Specific Enemy modifier') or {}).items():
        for n, e in effs.items():
            yield f'{enemy}/{n}', e, None
    for boss, effs in (em.get('Boss enemy modifier') or {}).items():
        for n, e in effs.items():
            yield f'Boss {boss}/{n}', e, None
    # Heroes are a separate section and were missed entirely -- every Brute Chieftain,
    # Elite General, Knight Commander card went unchecked.
    for hero, effs in (em.get('Hero enemy modifier') or {}).items():
        for n, e in effs.items():
            yield f'{hero}/{n}', e, None
    for n, e in (DB.get('Friend modifiers') or {}).items():
        yield f'Friend/{n}', e, None
    for n, e in (DB.get('Skull modifiers') or {}).items():
        yield f'Skull/{n}', e, None


# ------------------------------------------------------- structure checks
def check_structure():
    # Which weapons/equipment each game actually has, from the Missions lists.
    per_game = {}
    for game, missions in DB['Missions'].items():
        s = set()
        for md in missions.values():
            for key in ('weapons', 'grenades', 'equipment'):
                s |= set(md.get(key) or [])
        per_game[game] = s

    skulls = set((DB.get('Skull modifiers') or {}).keys())

    for label, eff, weapon in iter_effects():
        tag = eff.get('tag')

        # 1. The shape-dependent trap: an effect is only IMPLICITLY restricted to a
        #    game when its tag is a per-game DICT. With a plain-string tag and no
        #    "game" key nothing limits it, so a weapon that exists in only one game
        #    gets offered in the others, where its tag cannot resolve.
        if weapon and 'game' not in eff and isinstance(tag, str):
            homes = [g for g in GAMES if weapon in per_game.get(g, ())]
            if homes and len(homes) < len(GAMES):
                report(f'{label}: no "game" key and a plain-string tag, but '
                       f'{weapon} only exists in {", ".join(homes)} — add '
                       f'"game": {json.dumps(homes[0] if len(homes) == 1 else homes)}')

        # 2. affected_by_skull must name a skull that exists.
        abs_ = eff.get('affected_by_skull')
        if abs_:
            for nm in ([abs_] if isinstance(abs_, str) else list(abs_)):
                if nm not in skulls:
                    report(f'{label}: affected_by_skull names unknown skull {nm!r} '
                           f'(known: {", ".join(sorted(skulls)) or "none"})')

        # 2b. ...and a card the Eyepatch skull neutralises SAYS so. Eyepatch zeroes the aim
        #     assist of every weapon (halo_patch._apply_eyepatch: _AIM_ASSIST_FIELDS at the
        #     weap root, the same and Autoaim Stick Angle in Halo 4's Aim Assist Modes) and
        #     runs before the card ops, so a card that multiplies one of those fields does
        #     nothing while the skull is in force; `affected_by_skull` is what puts the
        #     warning on the card. 68 Magnetism / Autoaim cards carried it and the 20 of
        #     the ten weapons added later did not (review U5 part 3, the skulls reader's
        #     first note). Halo 2 names its melee lunge pair 'Magnetism Angle / Range' too:
        #     the skull zeroes the pair _AIM_ASSIST_NTH names, and only that one counts.
        eyes = {n for n, e in (DB.get('Skull modifiers') or {}).items()
                if isinstance(e, dict) and str(e.get('skull') or '').lower() == 'eyepatch'}
        named = set([abs_] if isinstance(abs_, str) else list(abs_ or ()))
        if eyes and not (named & eyes) and not card_ignored(eff):
            hit = set()
            for g in declared_games(eff):
                for t in resolve_gamed(eff.get('targets'), g) or ():
                    if not isinstance(t, dict) or not row_applies(t, g):
                        continue
                    f = resolve_gamed(t.get('field'), g)
                    blk = resolve_gamed(t.get('block'), g)
                    if blk == hp._AIM_ASSIST_BLOCK[0]:
                        zeroed = f in hp._AIM_ASSIST_BLOCK[1]
                    else:
                        zeroed = (not blk and f in hp._AIM_ASSIST_FIELDS
                                  and int(resolve_gamed(t.get('nth'), g) or 0)
                                  == hp._AIM_ASSIST_NTH.get(g, {}).get(f, 0))
                    if zeroed:
                        hit.add(f)
            if hit:
                report(f'{label}: writes {", ".join(sorted(hit))} -- the Eyepatch skull zeroes '
                       f'that, so the card does nothing while the skull is in force -- but '
                       f'carries no "affected_by_skull": {json.dumps(sorted(eyes)[0])} '
                       f'(no warning on the card)')

        # 3. A skull entry needs its "skull" key (that's what the patcher dispatches on).
        if label.startswith('Skull/') and not eff.get('skull'):
            report(f'{label}: skull entry is missing its "skull" key')

        # 4. desc_overrides must be a per-game DICT. A list of single-key dicts looks
        #    plausible but silently renders as raw Python in the card text.
        ov = eff.get('desc_overrides')
        if ov is not None and not isinstance(ov, dict):
            report(f'{label}: desc_overrides must be a dict keyed by game, got '
                   f'{type(ov).__name__} — e.g. {{"Halo 3": "..."}}')
        elif isinstance(ov, dict):
            for k in ov:
                if k not in GAMES and k != 'default':
                    report(f'{label}: desc_overrides has unknown game key {k!r}')

    # 5. Every enemy / hero / boss card names its colour-drift group (enemy_colors: an
    #    active card shifts that enemy's colours toward red, blue or green). A new card
    #    without one would silently never shift anything.
    em = DB.get('Enemy modifiers', {})
    cards = [(f'EnemyGen/{n}', e) for n, e in (em.get('General modifiers') or {}).items()]
    for sec in ('Specific Enemy modifier', 'Hero enemy modifier', 'Boss enemy modifier'):
        for who, effs in (em.get(sec) or {}).items():
            cards += [(f'{who}/{n}', e) for n, e in effs.items()]
    for label, e in cards:
        c = e.get('color') if isinstance(e, dict) else None
        if c not in COLOR_GROUPS:
            report(f'{label}: "color" must be one of {", ".join(COLOR_GROUPS)} '
                   f'(aggressive = more damage, defensive = survives longer, '
                   f'utility = everything else), got {c!r}')

    # 6. harder_when / easier_when follow the step, on the right side
    check_directions(False)

    # 7. Zoom coverage (user, 2026-10-09): every weapon gets the Zoom card -- it improves
    #    a 1-stage zoom to 2 stages, amplifies a 2-stage one, and GIVES one to a weapon
    #    without (from_zero) -- so a port must never skip it because its donor or it has
    #    no zoom. Every Zoom card has a Zoom Time twin where the field exists (Halo 3 on;
    #    Halo 1/2 weapons have no zoom time). Melee weapons are the only exceptions.
    check_zoom_coverage(per_game)

    # 8. Game names and per-game keys, and 9. a card offered in a game where it has no
    #    tag or no row (review U5 V5).
    check_games()
    check_offered()

    # 26. A dual-only card of a weapon no game lets the player hold two of.
    check_dual_only()

    # 10. A grouped row's own step is what the patcher gives it (review U5 K2).
    check_groups()

    # 11. Bounds that are numbers and the right way round, one row per write, a
    #     `constraints` entry that says something (review U5 V8).
    check_rows()

    # 14. A weapon card's row never writes ANOTHER weapon's tag (review U5 WP1).
    check_row_tags()

    # 29. Every name in a level's `enemies` list is an enemy family (review R4b FB15).
    check_enemy_names()

    # 30. `requires_own_row` is spelt right and sits on a card it can gate (review N12).
    check_own_row()


def own_row_cards():
    """{(label, game): enemy} for every card `requires_own_row` holds back in that game."""
    if _own_row_cards is None:
        out = {}
        em = DB.get('Enemy modifiers') or {}
        for enemy, effs in (em.get('Specific Enemy modifier') or {}).items():
            for n, e in (effs or {}).items():
                if not isinstance(e, dict) or card_ignored(e) or not e.get('requires_own_row'):
                    continue
                for game in declared_games(e):
                    if he.ModifierDatabase.own_row_gated(e, game):
                        out[(f'{enemy}/{n}', game)] = enemy
        globals()['_own_row_cards'] = out
    return _own_row_cards


_own_row_cards = None
_own_row_armed = {}             # (label, game) -> an Armed card gives the enemy a row this
                                # card's pick changes, on some baseline


def check_own_row():
    """30. `requires_own_row` (review N12): the card is offered only where it finds a row to
    change -- one its enemy's characters own on the level, as shipped or through an Armed
    pick (ModifierDatabase._own_row_ok). The key is `true` (every game the card is offered
    in) or a list of games; a game it names must be one the card is offered in, or the
    entry gates nothing; and only an enemy's own card can carry it -- the gate asks the
    Armed picks for the card's enemy. (Whether anything can ever give the enemy the row is
    asked on the baselines, in check_resolution.)"""
    species = set((DB.get('Enemy modifiers') or {}).get('Specific Enemy modifier') or {})
    for label, eff, _weapon in iter_effects():
        if not isinstance(eff, dict) or 'requires_own_row' not in eff:
            continue
        io = eff['requires_own_row']
        if label.split('/')[0] not in species or label.startswith(('Boss ', 'EnemyGen/')):
            report(f'{label}: "requires_own_row" is read on an enemy type\'s own cards only '
                   f'(the gate asks the Armed picks for that enemy) -- here it gates nothing')
            continue
        if io is True:
            continue
        if not isinstance(io, list) or not io or not all(isinstance(g, str) for g in io):
            report(f'{label}: "requires_own_row" must be true or a list of games, got {io!r}')
            continue
        offered = declared_games(eff)
        for g in io:
            if g not in GAMES:
                report(f'{label}: "requires_own_row" names {g!r}, which is no game')
            elif g not in offered:
                report(f'{label}: "requires_own_row" names {g!r}, where the card is not offered')


def check_own_row_armed(game, mid, m):
    """30, on the maps: for each `requires_own_row` card of this game, can an Armed card
    give its enemy a row on this baseline that the card's pick would change? The app's own
    answer (halo_patch.own_rows_view 'armed', asked with the app's own reading of the
    cards, ModifierDatabase._own_row_specs). Only asked in a game that has such a card."""
    if not any(g == game for (_label, g) in own_row_cards()):
        return
    specs = _APP._own_row_specs(game)
    sep = he.CONFIG['blacklist_label_separator']
    try:
        import types
        armed = hp.own_rows_view(m, game, types.SimpleNamespace(
            get=lambda cls, _g=game: plugin(_g, cls)), specs)['armed']
    except (Exception, SystemExit) as ex:
        unread(game, mid, f'the Armed passes could not be asked which weapons give an enemy '
                          f'a row ({type(ex).__name__}: {ex}) -- rule 30 NOT applied')
        return
    for label, enemy, _tag, _rows in specs:
        if armed.get(label):
            _own_row_armed[(f'{enemy}/{label[len(enemy) + len(sep):]}', game)] = True


def check_enemy_names():
    """29. A level's `enemies` list holds enemy FAMILIES: keys of 'Specific Enemy modifier'.
    ModifierDatabase.get_enemy_modifiers looks every listed name up there and drops one it
    does not find, without a word -- so a name that is no key ('Drone' for 'Bugger') deals
    none of the cards it was meant to bring, the Armed cards and the per-enemy skulls of that
    enemy included, and nothing else noticed: rule 23 (check_lists) judges the list against
    the level's squads, skips a name that finds no character tag -- which a wrong name never
    does -- and runs only where a map could be opened. Tried on a scratch copy by the review:
    three changed names, 0 problems, and the levels' pools lost 18, 25 and 27 cards.

    Asked of halo.json alone, for every mission of every game. A name that is no family is a
    PROBLEM. A known family listed in a game in which none of its cards is offered goes to a
    quiet list (list_no_cards): nothing is dealt for it there either, but the name is right."""
    fams = (DB.get('Enemy modifiers') or {}).get('Specific Enemy modifier') or {}
    offered = {}                        # family -> the games one of its cards is offered in
    for fam, effs in fams.items():
        games = set()
        for e in (effs or {}).values():
            if isinstance(e, dict) and not card_ignored(e):
                games.update(declared_games(e))
        offered[fam] = games
    low = {str(k).lower(): k for k in fams}
    for game, missions in (DB.get('Missions') or {}).items():
        for mid, md in (missions or {}).items():
            if not isinstance(md, dict):
                continue
            for enemy in md.get('enemies') or ():
                if enemy not in fams:
                    near = low.get(str(enemy).lower())
                    report(f'{game} {mid} ({md.get("name")}): its "enemies" list names {enemy!r}, '
                           f'which is no enemy family -- "Specific Enemy modifier" has no such '
                           f'key, so the app drops the name and deals none of that enemy\'s '
                           f'cards on the level'
                           + (f' (the key is spelt {near!r})' if near else
                              f' (the families: {", ".join(sorted(fams))})'))
                elif game not in offered[enemy]:
                    list_no_cards.append(
                        f'{game} {mid} ({md.get("name")}): lists {enemy!r}, a family without a '
                        f'card offered in {game} -- nothing is dealt for it there')


# Keys whose value is either a plain value or a dict keyed BY GAME (the app resolves
# them with resolve_gamed): on a card, on a target row, and in a `constraints` entry.
# In such a dict only game names and 'default' are read. Any other key is lost in
# silence: `"block": {"Halo 3": "Barrels", "index": 1}` resolved to 'Barrels' and the
# row wrote barrel 0 (Spartan Laser / Projectiles Per Shot, from 2026-07-20 until the
# review found it by script) while this validator printed 0 problems.
GAMED_CARD_KEYS = ('tag', 'targets', 'debug_desc', 'desc_inverted', 'harder_when',
                   'easier_when', 'requires_config', 'invertible')
GAMED_ROW_KEYS = ('field', 'block', 'negate', 'nth', 'index', 'offset', 'zero_is', 'tag',
                  'inverse_steps')
GAMED_CONSTRAINT_KEYS = ('field', 'of', 'block', 'index')

# Rows that are not a plugin field write: apply_run has a dedicated op for each
# (animation lengths, placement shares, the Brute equipment drop, ability tuning ...).
PSEUDO_ROWS = ('reload_anim', 'swap_anim', 'berserk_anim', 'sword_drain', 'morph_anim',
               'infect_anim', 'move_speed', 'squad_count', 'species_swap', 'camo',
               'damage_row', 'map_swap', 'map_equip', 'equip_drop', 'sprint',
               'function_output')


def card_ignored(eff):
    """halo_enhancer.mod_ignored itself: the card is held out of every pool and, since
    on_patch_map asks the same question, out of every patch. Only a real yes counts
    ('yes' / 'true' / '1' / true), so a typo cannot delete a card."""
    return he.mod_ignored(eff)


def row_applies(t, game):
    """halo_enhancer.target_applies: the row's own ignore / games / skip_games gates."""
    if t.get('ignore'):
        return False
    if game in (t.get('skip_games') or []):
        return False
    return not t.get('games') or game in t['games']


def _rows(eff):
    """Every target row of a card, whichever shape `targets` has: [(where, row)]."""
    ts = eff.get('targets')
    if isinstance(ts, dict):
        return [(f'targets[{g}]', t) for g, lst in ts.items()
                for t in (lst if isinstance(lst, list) else [])]
    return [('targets', t) for t in (ts if isinstance(ts, list) else [])]


def check_games():
    """8. Every game NAME must be one of the Missions keys, and a per-game dict may hold
    only game names and 'default'. A misspelt name gates the card or the row out of the
    game it meant (`_game_ok` / `target_applies` compare strings), a stray key is never
    read -- and both used to pass here without a word."""
    known = set(GAMES)

    def names(label, where, val, need_list=False):
        if val is None:
            return
        if isinstance(val, str):
            if need_list:
                # target_applies tests `game in value`: on a string that is a SUBSTRING
                # test, and 'Halo 3' is inside 'Halo 3: ODST'
                report(f'{label}: {where} must be a list of game names, got the string '
                       f'{val!r}')
            val = [val]
        if not isinstance(val, list):
            report(f'{label}: {where} must be a game name or a list of them, got '
                   f'{type(val).__name__}')
            return
        for g in val:
            if g not in known:
                report(f'{label}: {where} names unknown game {g!r} '
                       f'(known: {", ".join(GAMES)})')

    def gamed(label, where, val, strict):
        """`strict`: the key is only ever a plain value or a per-game dict. Otherwise the
        dict may be a plain spec (init_defaults, damage_row) and is judged per-game only
        when it holds at least one game key."""
        if not isinstance(val, dict):
            return
        if not strict and not any(k in known or k == 'default' for k in val):
            return
        for k in val:
            if k not in known and k != 'default':
                report(f'{label}: {where} has the key {k!r} inside a per-game entry -- '
                       f'only game names and "default" are read there, so it is lost')

    for label, eff, _weapon in iter_effects():
        if not isinstance(eff, dict):
            report(f'{label}: a card must be an object, got {type(eff).__name__}')
            continue
        names(label, '"game"', eff.get('game'))
        names(label, '"skip_games"', eff.get('skip_games'))
        # `inverted_only` (ModifierDatabase.inverted_only tests `game in value`): a list
        # of games the card is offered in, on a WEAPON card -- only a Weapon Identity
        # pair ever inverts a card by itself, and those pairs are weapon cards
        io = eff.get('inverted_only')
        if io is not None:
            names(label, '"inverted_only"', io, need_list=True)
            if not _weapon:
                report(f'{label}: "inverted_only" on a card that is not a weapon card -- '
                       f'only a Weapon Identity pair draws an inverted card, so this one '
                       f'is never offered in {io!r}')
            elif isinstance(io, list):
                gone = [g for g in io if g in known and g not in declared_games(eff)]
                if gone:
                    report(f'{label}: "inverted_only" names {", ".join(gone)}, where the '
                           f'card is not offered at all ("game" / "skip_games")')
        for k, v in eff.items():
            if k != 'desc_overrides':           # rule 4 reports that one
                gamed(label, f'"{k}"', v, k in GAMED_CARD_KEYS)
        for c in eff.get('constraints') or []:
            if isinstance(c, dict):
                for k, v in c.items():
                    gamed(label, f'constraints "{k}"', v, k in GAMED_CONSTRAINT_KEYS)
        if not isinstance(eff.get('targets'), (list, dict, type(None))):
            report(f'{label}: "targets" must be a list (or a per-game dict of lists), got '
                   f'{type(eff["targets"]).__name__}')
        if isinstance(eff.get('targets'), dict):
            for g, lst in eff['targets'].items():
                if not isinstance(lst, list):
                    report(f'{label}: targets[{g}] must be a list of rows, got '
                           f'{type(lst).__name__}')
        for where, t in _rows(eff):
            if not isinstance(t, dict):
                # the app drops such a row (on_patch_map); it is a typo all the same
                report(f'{label}: {where} holds {t!r} -- a row must be an object')
                continue
            row = f'{where} [{t.get("field") if isinstance(t.get("field"), str) else "row"}]'
            names(label, f'{row} "games"', t.get('games'), need_list=True)
            names(label, f'{row} "skip_games"', t.get('skip_games'), need_list=True)
            for k, v in t.items():
                gamed(label, f'{row} "{k}"', v, k in GAMED_ROW_KEYS)
            # 24. An enemy's Rate Of Fire -- the actor variant's own field in Halo 1, a
            # Firing Patterns element from Halo 2 on -- is trigger pulls a second, and a
            # stored 0 is the HELD trigger: the weapon's own rate (seen in game, U5 tests).
            # A multiplying step writes nothing on it, so such a row says `"zero_from":
            # "weapon"`: the patcher works the step out from the row's weapon -- Volume
            # of Fire, the rate as far as a trigger goes and the rest on the burst
            # (halo_patch._volume_of_fire, weapon_rate.volume_plan). No fixed `zero_is`
            # beside it: three rows carried 1.0 and slowed the Reach Elite's Assault
            # Rifle to an eighth. And the key belongs nowhere else.
            fields = t.get('field')
            fields = set(fields.values()) if isinstance(fields, dict) else {fields}
            enemy_rate = 'Rate Of Fire' in fields and t.get('block') in (
                None, 'Firing Pattern Properties/Firing Patterns')
            zf = t.get('zero_from')
            if enemy_rate and zf != 'weapon':
                report(f'{label}: {row} steps an enemy\'s Rate Of Fire and does not say '
                       f'"zero_from": "weapon" -- on a firing row that ships 0 (the held '
                       f'trigger) the step multiplies 0 and writes nothing')
            elif enemy_rate and t.get('zero_is') is not None:
                report(f'{label}: {row} carries both "zero_from" and a fixed "zero_is" '
                       f'{t.get("zero_is")!r} -- the 0 of an enemy\'s Rate Of Fire is the '
                       f'weapon\'s own rate, not one number')
            elif zf is not None and not enemy_rate:
                report(f'{label}: {row} "zero_from": {zf!r} on a row that is not an enemy\'s '
                       f'Rate Of Fire (the actor variant\'s field or a Firing Patterns '
                       f'element): nothing reads it there')


def check_rate_layout():
    """25. weapon_rate.py reads a weapon's pacing and an enemy's firing rows at fixed offsets
    (its LAYOUT) -- the card step, the dialog and the Armed passes' Grunt half rate all go
    through it. The offsets are held against the Assembly plugins of each game here: a
    plugin update that moves a field is reported instead of being read wrong."""
    import weapon_rate
    for game in GAMES:
        for msg in weapon_rate.check_layout(game, lambda cls, _g=game: plugin(_g, cls)):
            report('weapon_rate.LAYOUT: ' + msg)


# Rule 28's accepted rows, keyed (game, port): {(class, field)}. ADD TO THIS ONLY after
# establishing that the game has no such field under ANY name -- a row that merely uses
# another tool's name for a field the plugin does hold is the defect the rule exists for
# (the Halo 1 Railgun's 'Radius From' / 'Radius To', review R3a TR1). The eight here are the
# SAW's and the Suppressor's Halo 2 rows for settings Halo 2's weapon and projectile do not
# have (no falloff range for magnetism or autoaim, no lead time, no zoom time); the patcher
# says "N field not found in plugin" on them at every Halo 2 patch, and that is all.
PORT_ROWS_NO_FIELD = {
    ('Halo 2', 'SAW'): {('weap', 'Magnetism Falloff Range'), ('weap', 'Autoaim Falloff Range'),
                        ('proj', 'Autoaim Leading Maximum Lead Time'), ('weap', 'Weapon Zoom Time')},
    ('Halo 2', 'Suppressor'): {('weap', 'Magnetism Falloff Range'), ('weap', 'Autoaim Falloff Range'),
                               ('proj', 'Autoaim Leading Maximum Lead Time'),
                               ('weap', 'Weapon Zoom Time')},
}


def check_port_rows():
    """28. Every balance row of weapon_ports_catalog.json has to name its field by the name
    the PATCHER's plugin uses. halo_patch.apply_weapon_ports hands the row to the ordinary
    field writer, and Plugin.find matches the name exactly: a row under another name (the
    editing kit's, another game's) is never written, and the result row still reads ok --
    "11 field(s) set (2 field not found in plugin)" -- because ok only asks whether anything
    was written. So the Halo 1 Railgun kept Halo 4's blast radius (0.55 / 1.0) under a
    balance that promises 0.306 / 0.8, from 2026-10-16 to review R3a (TR1), and nothing
    resolved the catalog's rows against the plugins. A row that is LOOKED AT and known to
    have no field in its game goes on PORT_ROWS_NO_FIELD and is listed, not reported; an
    entry of that table that no longer fires is reported, so the table cannot go stale."""
    for game in GAMES:
        for name, port in sorted((_PORTS.get(game) or {}).items()):
            known = set(PORT_ROWS_NO_FIELD.get((game, name), ()))
            fired = set()
            for i, r in enumerate(port.get('balance') or ()):
                cls, field = r.get('class'), r.get('field')
                plug = plugin(game, cls)
                if plug is None:
                    report(f'PORTS: {name} [{game}]: balance row {i} is on class {cls!r}, '
                           f'which has no plugin -- the row is never written')
                    continue
                if plug.find(field, r.get('block'), r.get('nth', 0) or 0) is not None:
                    continue
                where = f' in block {r.get("block")!r}' if r.get('block') else ''
                line = (f'{name} [{game}]: balance row {i}, {cls} {field!r}{where} -- the '
                        f'{game} {cls} plugin holds no field of that name, the row is never '
                        f'written')
                if (cls, field) in known:
                    fired.add((cls, field))
                    port_rows_known.append(line + ' (accepted: the game has no such field)')
                else:
                    report('PORTS: ' + line + f' (its balanced value {r.get("value")!r} is '
                           f'not written: the field keeps what the level was built with)')
            for cls, field in sorted(known - fired):
                report(f'PORTS: {name} [{game}]: PORT_ROWS_NO_FIELD accepts a row {cls} '
                       f'{field!r} that the catalog no longer holds or the plugin now '
                       f'resolves -- take the entry out')
    for (game, name) in sorted(PORT_ROWS_NO_FIELD):
        if name not in (_PORTS.get(game) or {}):
            report(f'PORTS: PORT_ROWS_NO_FIELD names {name} [{game}], which is no port of '
                   f'that game in weapon_ports_catalog.json -- take the entry out')


def check_offered():
    """9. In every game a card is OFFERED in it needs a tag and at least one row that
    applies there. Without a tag collect_effects drops the pick (`if not tag: return`),
    without a row the patcher has nothing to write: either way the draft slot is spent
    on nothing and no report row exists anywhere. check_resolution used to `continue`
    past both. Skulls are whole-map rules with no rows of their own; an ignored card is
    offered nowhere."""
    for label, eff, _weapon in iter_effects():
        if not isinstance(eff, dict) or card_ignored(eff):
            continue
        for game in declared_games(eff):
            if game not in GAMES:
                continue                        # rule 8 names it
            quiet = is_inert(label, game)
            tag = resolve_gamed(eff.get('tag'), game)
            if not isinstance(tag, str) or not tag.strip():
                report(f'{label} [{game}]: NO TAG in a game the card is offered in -- the '
                       f'pick is dropped at patch time', quiet)
                continue
            if eff.get('skull'):
                continue
            rows = resolve_gamed(eff.get('targets'), game) or []
            live = [t for t in rows if isinstance(t, dict) and row_applies(t, game)
                    and (any(t.get(k) for k in PSEUDO_ROWS) or t.get('placed')
                         or resolve_gamed(t.get('field'), game) is not None)]
            if not live:
                report(f'{label} [{game}]: NO ROW applies in a game the card is offered '
                       f'in ({len(rows)} row(s), none for this game)', quiet)


def check_dual_only():
    """26. A `dual_only` card is dealt only on the turn of a held 'Dual <weapon>'
    (ModifierDatabase.card_turns), and a Dual is offered only where the app lets the weapon
    be held two at a time: he.dual_here -- the game has dual wielding, weapon_only_in_games
    does not keep the weapon or its Dual to other games, and the weapon is in CONFIG
    one_handed_weapons or, where it is a PORT, its catalog entry says `dual_wield` (asked
    as if the port were switched on: what can be, whatever today's switches say). A
    dual-only card whose weapon is dual in NONE of the games the card is offered in can
    never be dealt. Halo 3's Mauler / Dual Weapon Damage and Spike Rifle / Dual Weapon
    Error and Dual Weapon Damage were three such cards from the day they were written
    until 2026-12-28 (neither weapon was on the list) while this validator printed
    0 problems.

    A game where the card cannot be dealt BESIDE one where it can is no fault: ODST
    inherits Halo 3's cards and has no dual wielding -- the card is drafted in Halo 3 and
    carried along."""
    for label, eff, weapon in iter_effects():
        if not weapon or not isinstance(eff, dict) or not eff.get('dual_only') \
                or card_ignored(eff):
            continue
        games = [g for g in declared_games(eff) if g in GAMES]
        if games and not any(he.dual_here(_APP, g, weapon, if_on=True) for g in games):
            report(f'{label}: a dual-only card that can NEVER BE DEALT -- {weapon} cannot be '
                   f'held two at a time in any game the card is offered in '
                   f'({", ".join(games)}): it is missing from one_handed_weapons (a port: '
                   f'its catalog entry lacks "dual_wield"), or weapon_only_in_games keeps '
                   f'its Dual to other games')


def _num(v):
    """The number a `min` / `max` holds (apply_run does float() on it), or None."""
    if isinstance(v, bool):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def check_rows():
    """11. Three things the patcher takes on trust (review U5 V8):

    * `min` / `max` must be numbers (a numeric string is one: apply_run converts) and
      min must not be above max. Brute / Shield Use Vitality carried min 1, max 0 and
      wrote 0 whatever the step.
    * One row per write. Two rows of a card that apply in the same game to the same
      field of the same tag (block, index, nth, flavour) are applied one after the
      other: each pick counts twice. Rows are compared as the game patches them.
    * A `constraints` entry needs `field`, `of` and one of `not_above` / `not_below`;
      without them _apply_constraints has nothing to hold. (That its fields exist in
      the game's plugin is checked with the plugins, in check_resolution.)
    An ignored card is offered and patched nowhere; an ignored row likewise."""
    for label, eff, _weapon in iter_effects():
        if not isinstance(eff, dict) or card_ignored(eff):
            continue
        for where, t in _rows(eff):
            if not isinstance(t, dict) or t.get('ignore'):
                continue
            name = t.get('field') if isinstance(t.get('field'), str) else 'row'
            lo, hi = t.get('min'), t.get('max')
            for key, v in (('min', lo), ('max', hi)):
                if v is not None and _num(v) is None:
                    report(f'{label}: {where} [{name}] "{key}" is {v!r} -- not a number '
                           f'(the patcher does float() on it)')
            if _num(lo) is not None and _num(hi) is not None and _num(lo) > _num(hi):
                report(f'{label}: {where} [{name}] "min" {lo!r} is above "max" {hi!r} -- '
                       f'every write lands on one of them, whatever the step')
        for n, c in enumerate(eff.get('constraints') or []):
            if (not isinstance(c, dict) or not c.get('field') or not c.get('of')
                    or not (c.get('not_above') or c.get('not_below'))):
                report(f'{label}: constraints[{n}] {c!r} needs "field", "of" and one of '
                       f'"not_above" / "not_below" -- as it is it holds nothing')
        said = {}
        for game in declared_games(eff):
            if game not in GAMES:
                continue
            seen = {}
            for t in he.resolve_targets_for_game(eff.get('targets'), game, GAMES):
                if any(t.get(k) for k in PSEUDO_ROWS) or t.get('enemy_weapon'):
                    continue                # no plugin field write: its own op
                key = (str(t.get('tag') or ''), str(t.get('field')), str(t.get('block')),
                       str(t.get('index')), str(t.get('nth') or 0),
                       bool(t.get('diff_prefix')), bool(t.get('diff_prefix_nl')),
                       bool(t.get('diff_suffix')), bool(t.get('difficulty')),
                       # a named bit is its own write: several rows may share 'Flags'
                       str(t.get('flag') or t.get('set_bit') or t.get('clear_bit') or ''),
                       bool(t.get('placed')))
                seen[key] = seen.get(key, 0) + 1
            for key, n in seen.items():
                if n > 1:
                    msg = (f'{n} rows write [{key[1]}]'
                           + (f' (block {key[2]}' + (f', index {key[3]}' if key[3] != 'None' else '')
                              + ')' if key[2] != 'None' else '')
                           + (f' on {key[0]}' if key[0] else '')
                           + ' -- each pick is applied once per row')
                    said.setdefault(msg, []).append(game)
        for msg, games in said.items():
            report(f'{label} [{", ".join(games)}]: {msg}')


def _tag_parts(tag):
    """'proj a & b' -> [('proj', 'a'), ('proj', 'b')]; [] for anything that is not a tag."""
    if not isinstance(tag, str) or not tag.strip():
        return []
    cls, _s, rest = tag.partition(' ')
    return [(cls, p.strip()) for p in rest.split(' & ') if p.strip()]


def check_row_tags():
    """14. A row may carry a `tag` of its own: the write is redirected there, which is
    how one card sets a value on a weapon AND on its projectile (Firing Noise sets
    the projectile's Impact and Detonation Noise with it). The patcher follows the
    row's tag wherever it points -- so it has to be this weapon's.

    sprint_toolkit/port_cards.py re-pointed a donor card's tag at the port and copied
    its rows as they were, row tags included: the Spartan Laser's Firing Noise (a
    Halo 2 port carded from the Rocket Launcher) set the ROCKET's noise and left the
    laser's own beam alone, the Halo 1 SAW's retuned the Assault Rifle's bullet --
    49 weapon x game cards, seven of them native Halo 4 weapons that had always
    named their model weapon's projectile (review U5 WP1).

    A row tag is a problem when no card of this weapon names it as its own tag in
    that game while a card of another weapon does (by name, or by a wildcard). A
    weapon that really fires another weapon's projectile says so on a card of its
    own -- its Projectile Range card carries that tag -- and passes."""
    own, owners = {}, {}
    for label, eff, weapon in iter_effects():
        if weapon is None or not isinstance(eff, dict) or card_ignored(eff):
            continue
        for game in declared_games(eff):
            for part in _tag_parts(resolve_gamed(eff.get('tag'), game)):
                own.setdefault((weapon, game), set()).add(part)
                owners.setdefault((game,) + part, set()).add(weapon)
    wild = {}
    for (game, cls, path), ws in owners.items():
        if '*' in path:
            wild.setdefault((game, cls), []).append((hm._wildcard_matcher(path), ws))
    for label, eff, weapon in iter_effects():
        if weapon is None or not isinstance(eff, dict) or card_ignored(eff):
            continue
        said = {}
        for game in declared_games(eff):
            if game not in GAMES:
                continue
            mine = own.get((weapon, game), set())
            for t in he.resolve_targets_for_game(eff.get('targets'), game, GAMES):
                for cls, path in _tag_parts(t.get('tag')):
                    if (cls, path) in mine:
                        continue
                    theirs = set(owners.get((game, cls, path), ())) - {weapon}
                    if not theirs and '*' not in path:
                        for match, ws in wild.get((game, cls), ()):
                            if match(path):
                                theirs |= ws - {weapon}
                    if not theirs:
                        continue
                    named = sorted(p for c, p in mine if c == cls)
                    msg = (f'[{t.get("field")}] is redirected to {cls} {path} -- '
                           f'{", ".join(sorted(theirs))}\'s, which no {weapon} card names'
                           + (f'; this weapon\'s own: {" & ".join(named)}' if named else ''))
                    said.setdefault(msg, []).append(game)
        for msg, games in said.items():
            report(f'{label} [{", ".join(games)}]: {msg}')


def check_groups():
    """10. A `group` of rows is ONE input in the patcher: the box is pre-filled from the
    group's FIRST row and every member is patched with what the box holds. So a member's
    own `step` is true only when it is the first row's step -- or, on a member marked
    `"inverse": true` (it moves AGAINST the box: the patcher mirrors the box's op for
    it, halo_map.invert_operator), that step mirrored: *0.8 under a *1.2 box.

    26 cards held a member whose step pointed the other way without `inverse`: the
    patch moved it the wrong way (Knight / Advance: Delay Timer says *0.8 and got *1.2)
    while this validator, which calls the step "the ground truth for direction" (rule
    6), printed 0 problems. Rows are compared as each game patches them
    (halo_enhancer.resolve_targets_for_game), so a per-game first row is the right one."""
    norm = hm.normalize_op_text

    def is_op(s):
        return isinstance(s, str) and hm.parse_operator(s) is not None

    for label, eff, _weapon in iter_effects():
        if not isinstance(eff, dict) or card_ignored(eff):
            continue
        said = {}                                   # message -> the games it holds in

        def say(msg, game):
            if game not in said.setdefault(msg, []):
                said[msg].append(game)

        for game in declared_games(eff):
            if game not in GAMES:
                continue                            # rule 8 names it
            groups = {}
            for t in he.resolve_targets_for_game(eff.get('targets'), game, GAMES):
                if t.get('group') and not t.get('follows_choice'):
                    groups.setdefault(str(t['group']), []).append(t)
            for gname, members in groups.items():
                first = members[0]
                box = first.get('step')
                if first.get('inverse'):
                    say(f'group {gname!r}: its first row [{first.get("field")}] is marked '
                        f'"inverse" -- the box is pre-filled from that row, it cannot move '
                        f'against itself', game)
                if not is_op(box):
                    continue
                for t in members[1:]:
                    st = t.get('step')
                    if not is_op(st):
                        continue
                    if t.get('inverse'):
                        want = hp.invert_step(box)
                        if norm(st) != norm(want):
                            say(f'group {gname!r}: [{t.get("field")}] is marked "inverse" and '
                                f'says {st}, but under the box\'s {box} (first row '
                                f'[{first.get("field")}]) the patcher gives it the mirror, '
                                f'{want} -- its step must say what it gets', game)
                    elif norm(st) != norm(box):
                        if _step_direction(st) != _step_direction(box):
                            why = (f'steps {st} AGAINST the box (first row '
                                   f'[{first.get("field")}] {box}) and is not marked '
                                   f'"inverse": true -- every member is patched with the '
                                   f'box\'s op, so it is moved the wrong way')
                        else:
                            why = (f'says {st} but is patched with the box\'s {box} (first '
                                   f'row [{first.get("field")}]) -- a grouped row\'s own step '
                                   f'never reaches the patch')
                        say(f'group {gname!r}: [{t.get("field")}] {why}', game)
        for msg, games in said.items():
            report(f'{label} [{", ".join(games)}]: {msg}')


ZOOM_EXEMPT = ('Energy Blade', 'Gravity Hammer')
ZOOM_TIME_GAMES = ('Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4')


def check_zoom_coverage(per_game):
    weapons = DB.get('Player Modifiers', {}).get('Specific Weapon Modifier') or {}
    fielded = {g: set() for g in GAMES}
    for game, missions in DB['Missions'].items():
        for md in missions.values():
            fielded[game] |= set(md.get('weapons') or [])
    try:
        import weapon_ports
        for game, ports in weapon_ports.load_catalog().items():
            fielded.setdefault(game, set()).update(p['weapon'] for p in ports or ())
    except Exception:
        pass
    # by the names the app drafts under ('Magnum' -> 'Pistol'), as is_inert asks
    fielded = {g: app_fielded(s, g) for g, s in fielded.items()}

    def has(card, game):
        # declared_games follows the ODST inheritance itself now; a card held out of
        # every pool (`ignore`) is no coverage
        return (isinstance(card, dict) and not card_ignored(card)
                and game in declared_games(card))
    for w, cards in sorted(weapons.items()):
        if w in ZOOM_EXEMPT:
            continue
        for game in GAMES:
            # a weapon whose cards are deferred in a game (Halo 1 Flamethrower) has none
            if w not in fielded.get(game, ()) or not any(has(c, game) for c in cards.values()):
                continue
            if not has(cards.get('Zoom'), game):
                report(f'{w}/Zoom: missing in {game} -- every weapon gets the Zoom card '
                       f'(it gives a zoom to one without)')
            elif game in ZOOM_TIME_GAMES and not has(cards.get('Zoom Time'), game):
                report(f'{w}/Zoom Time: missing in {game} -- every Zoom card has its '
                       f'Zoom Time twin from Halo 3 on')


COLOR_GROUPS = ('aggressive', 'defensive', 'utility')


def _step_direction(step):
    """'increased' / 'decreased' for a per-pick op, None for a set or nothing."""
    import halo_map as _hm
    parsed = _hm.parse_operator(step) if isinstance(step, str) else None
    if not parsed:
        return None
    kind, val = parsed
    if kind == 'mul':
        return 'increased' if val > 1 else ('decreased' if val < 1 else None)
    if kind in ('add', 'sub'):
        up = (val > 0) == (kind == 'add')
        return None if val == 0 else ('increased' if up else 'decreased')
    return None


def check_directions(quiet):
    """6. The STEP is the ground truth for direction (user, 2026-10-06): enemy cards
    (Enemy / Skull) say it with harder_when, player cards (Player / Equipment / Friend)
    with easier_when, and a key must point where the step points."""
    sides = {'Player Modifiers': ('easier_when', 'harder_when'),
             'Equipment': ('easier_when', 'harder_when'),
             'Friend modifiers': ('easier_when', 'harder_when'),
             'Enemy modifiers': ('harder_when', 'easier_when'),
             'Skull modifiers': ('harder_when', 'easier_when')}

    def walk(o, path, own, other):
        if isinstance(o, dict):
            if 'targets' in o or 'tag' in o:
                ts = o.get('targets')
                tl = ts if isinstance(ts, list) else (
                    [x for v in ts.values() for x in v] if isinstance(ts, dict) else [])
                for key in (other,):
                    if key in o:
                        report(f'{path}: "{key}" on a {own.split("_")[0]}-side card -- use "{own}"', quiet)
                for t in tl:
                    if not isinstance(t, dict):
                        continue
                    if other in t:
                        report(f'{path} [{t.get("field")}]: "{other}" on a '
                               f'{own.split("_")[0]}-side card -- use "{own}"', quiet)
                    st = t.get('step')
                    if st is None and isinstance(t.get('steps'), list) and t['steps']:
                        st = t['steps'][0]
                    want = _step_direction(st) if isinstance(st, str) else None
                    have = t.get(own)
                    if want and isinstance(have, str) and have != want and not t.get('ask_direction'):
                        report(f'{path} [{t.get("field")}]: {own} "{have}" but the step '
                               f'{st} points {want}', quiet)
                    # the adding twin of a step (halo_enhancer._step_variants)
                    ast_ = t.get('add_step')
                    awant = _step_direction(ast_) if isinstance(ast_, str) else None
                    if ast_ is not None and (not awant or str(ast_).strip()[:1] not in '+-'):
                        report(f'{path} [{t.get("field")}]: add_step {ast_!r} is not +n / -n', quiet)
                    elif awant and want and awant != want:
                        report(f'{path} [{t.get("field")}]: add_step {ast_} points {awant}, '
                               f'step {st} points {want}', quiet)
                return
            for k, v in o.items():
                walk(v, f'{path}/{k}' if path else k, own, other)

    for sec, (own, other) in sides.items():
        walk(DB.get(sec) or {}, sec, own, other)


# Who each game actually fields, from its own Missions lists. A card about a weapon or
# an enemy the game does not have CANNOT be drafted there, so its tag failing to resolve
# is the expected result rather than a fault -- the Flood from ODST on, Reach's
# Sentinels, Halo 4's Plasma Rifle, Brutes and Buggers. Reporting those as problems
# buried the real findings 3 to 1. They are still listed under --all, because "inert
# here" is worth being able to see on purpose.
_FIELDED = {}
for _g, _ms in DB['Missions'].items():
    _s = set()
    for _md in _ms.values():
        for _k in ('weapons', 'grenades', 'equipment', 'enemies', 'turrets'):
            _s |= set(_md.get(_k) or [])
        # The story bosses. The key is `boss` (a name or a list); this read `bosses`,
        # which no mission has, so no boss or hero owner could ever be inert -- unseen
        # only because each of them names its games outright. With ODST's inheritance
        # walked, 343 Guilty Spark's five Halo 3 cards would read as ODST faults.
        _b = _md.get('boss')
        _s |= set([_b] if isinstance(_b, str) else (_b or []))
    _FIELDED[_g] = _s
# The recurring heroes are fielded by Options switches (halo_enhancer.HERO_OPTIONS:
# switch, hero, missions). A hero counts as fielded wherever a switch CAN field it,
# whatever the switch says today: its cards are drafted there once it is on.
_MISSION_GAME = {_mid: _g for _g, _ms in DB['Missions'].items() for _mid in _ms}
for _key, _hero, _missions in he.HERO_OPTIONS:
    for _mid in _missions:
        if _mid in _MISSION_GAME:
            _FIELDED[_MISSION_GAME[_mid]].add(_hero)
# Ported weapons (weapon_ports_catalog.json) are fielded by every game they were
# ported into: the SAW's Halo 1-Reach cards are real cards, not inert ones.
_PORTS = {}
try:
    import weapon_ports as _wp
    for _g, _ps in (_wp.load_catalog() or {}).items():
        for _p in _ps or ():
            if _p.get('weapon'):
                _FIELDED.setdefault(_g, set()).add(_p['weapon'])
                _PORTS.setdefault(_g, {})[_p['weapon']] = _p
except Exception:
    pass
# The names above are the RAW names of the Missions lists, and the app does not draft
# by raw name (review U5 V4):
#   * a level's 'Magnum' is the 'Pistol' cards (CONFIG weapon_aliases; an ODST variant
#     falls back to its base): ModifierDatabase.resolve_weapon, the app's own;
#   * an upgrade weapon is on no list at all and is fielded wherever its base is
#     (ModifierDatabase._fielded_weapons).
# Without this every Pistol card was "inert" in Halo 2, Halo 3, ODST, Reach and Halo 4
# -- 106 card x game pairs that ARE drafted there, on every level whose list holds a
# Magnum -- so a broken Pistol row went to the suppressed list and the run still ended
# "0 problems", exit code 0.
import contextlib                                # noqa: E402
import io                                        # noqa: E402
with contextlib.redirect_stdout(io.StringIO()):  # its load banner is the app's, not ours
    _APP = he.ModifierDatabase(os.path.join(TOOL, 'halo.json'))


def app_fielded(names, game):
    """`names` (raw list names of one game) plus what the app resolves them to and the
    upgrades their bases field."""
    out = set(names)
    out |= {_APP.resolve_weapon(n) for n in names}
    for up, base in he.weapon_upgrades().items():
        if he.upgrade_allowed_here(game, up) and (base in out
                                                  or _APP.resolve_weapon(base) in out):
            out.add(up)
    return out


for _g in list(_FIELDED):
    _FIELDED[_g] = app_fielded(_FIELDED[_g], _g)
# Owners an Options switch fields where no list names them. Like the heroes above they
# count wherever the switch CAN field them, whatever it says today -- their cards are
# drafted there once it is on:
#   * Halo 4's Sentinels fight with h4_hostile_sentinels on, on h4_sentinel_missions
#     (get_enemy_modifiers);
#   * Halo 4's Sprint cards are folded in for the players unless h4_sprint_mode is
#     'off' (get_player_modifiers_filtered);
#   * ODST's red plasma rifle is offered as the Brute Plasma Rifle with
#     odst_red_plasma_as_brute, wherever a level stocks a Plasma Rifle
#     (get_level_weapons).
for _mid in he.CONFIG.get('h4_sentinel_missions') or ():
    if _mid in _MISSION_GAME:
        _FIELDED[_MISSION_GAME[_mid]].add('Sentinel')
if 'Halo 4' in _FIELDED:
    _FIELDED['Halo 4'].add('Sprint')
if 'Plasma Rifle' in _FIELDED.get('Halo 3: ODST', ()):
    _FIELDED['Halo 3: ODST'].add('Brute Plasma Rifle')
_ANY_FIELDED = set().union(*_FIELDED.values()) if _FIELDED else set()

# A port's tag that the deployed maps lack but the EDITING KIT has is not a fault: the
# levels were built before that tag was wired in (Halo 1's SAW bullet and melee until
# a10/b30 are rebuilt). Those are listed apart, as 'awaiting a rebuild'.
# the kits and their extensions are port_cards' (Halo 1 HCEEK, Halo 2 H2EK), so a port whose
# cards were derived from the kit is checked against the same kit
sys.path.insert(0, os.path.join(TOOL, 'sprint_toolkit'))
from port_cards import KIT_TAGS, KIT_EXT          # noqa: E402
import map_vault                                  # noqa: E402  (the Baselines folder)
pending = []


def awaiting_rebuild(label, game, tag):
    """True when `label` is a ported weapon's card and every part of `tag` exists in
    that game's editing kit (the maps just predate it)."""
    owner = label.split('/')[0]
    if owner not in _PORTS.get(game, {}) or game not in KIT_TAGS or not tag:
        return False
    cls, _s, rest = tag.partition(' ')
    ext = KIT_EXT.get(cls)
    if not ext:
        return False
    import glob
    # a '*' path (Halo 2's per-character first-person graphs) counts when any match exists
    return all(glob.glob(os.path.join(KIT_TAGS[game], p.strip() + '.' + ext)) if '*' in p
               else os.path.exists(os.path.join(KIT_TAGS[game], p.strip() + '.' + ext))
               for p in rest.split(' & ') if p.strip())


def is_inert(label, game):
    """True when this card's subject is something `game` does not field."""
    owner = label.split('/')[0]
    if owner.startswith('Boss '):
        owner = owner[5:]
    if owner not in _ANY_FIELDED:
        return False                  # Player/EnemyGen/Friend/Skull have no owner
    return owner not in _FIELDED.get(game, ())


# ------------------------------------------------------ resolution checks
_plugins, _maps = {}, {}


def plugin(game, cls):
    key = (game, cls)
    if key not in _plugins:
        found = None
        for sub in SUBDIRS[game]:
            fn = os.path.join(PLUGINS, sub, cls + '.xml')
            if os.path.exists(fn):
                found = hm.Plugin(fn)
                break
        _plugins[key] = found
    return _plugins[key]


def map_paths(game):
    """The maps to read for a game, opened one at a time by the caller: [(mission, file)].

    Each mission's pristine BASELINE -- the bytes every patch rebuilds from
    (halo_patch.existing_baseline with the Baselines folder of settings.json, as
    apply_run and the sibling audits read it). This used to build
    `<MCC>/<game folder>/<name>.map`, the LIVE file the patcher writes: "the tag
    resolves" and "the block is not empty" were answered by whatever the last patch
    left there, or by an older build than the baseline (after 2026-11-13 every Halo 3
    and ODST live map was the previous build), and a map that was not there was dropped
    without a word (review U5 V7). What was read is printed; a mission with no baseline
    is read from its live map and SAID so; a mission with no file at all is named -- and
    reported as a problem where the game's other maps are read (review R2c-val, V2; a
    game of which NO map is read stays the one report check_resolution makes)."""
    subdir, missions = MAPS[game]
    root = map_vault.baseline_root()
    out, notes, missing = [], [], []
    for mid in missions:
        live = hp.default_map_path(MCC, subdir, mid)
        try:
            base = hp.existing_baseline(live, root, subdir)
        except hp.BaselineUnreachable as ex:
            report(f'{game}: {ex} -- its maps were NOT read')
            return []
        if base:
            out.append((mid, base))
        elif live and os.path.isfile(live):
            out.append((mid, live))
            notes.append(f'{mid}: no baseline, the LIVE (patched) map was read')
        else:
            notes.append(f'{mid}: MISSING (no baseline, no live map) -- not read')
            missing.append(mid)
    where = os.path.join(root, *subdir.split('/')) if root else 'the .bak beside each map'
    print(f'  {game}: {len(out)} of {len(missions)} map(s) to read ({where}): '
          f'{", ".join(m for m, _f in out) or "none"}')
    for n in notes:
        print(f'      {n}')
    if out:
        for mid in missing:
            unread(game, mid, 'no baseline and no live map -- NOT read')
    return out


def flavors(field, t):
    if t.get('diff_prefix_nl'):
        return ['Normal ' + field, 'Legendary ' + field]
    if t.get('diff_prefix'):
        return ['Legendary ' + field, 'Heroic ' + field, 'Normal ' + field]
    if t.get('diff_suffix'):
        return [f'{field} ({x})' for x in ('Legendary', 'Heroic', 'Normal', 'Easy')]
    if t.get('difficulty'):
        # the four names apply_difficulty prefixes (halo_patch: the run's internal
        # difficulty). 'Legendary' stood here in place of 'Hard': no plugin has a
        # 'Legendary <field>' dial, and the Hard one was never looked at.
        return [f'{x} {field}' for x in ('Impossible', 'Hard', 'Normal', 'Easy')]
    return [field]


def _targets_of(eff, game, cls, tpath):
    """The resolvable targets of one card in one game: (field, block, nth, class, path).

    Pseudo-field targets are skipped -- reload/swap animation lengths, map placement
    percentages, the Brute equipment drop weight and the ability tuning rows are all
    handled by dedicated ops in apply_run, not by a plugin field write, so there is no
    field name to look up. A target may also redirect to a tag of its own class, which
    is resolved against THAT class or every redirect reads as a missing field.
    """
    out = []
    for t in resolve_gamed(eff.get('targets'), game) or []:
        if not isinstance(t, dict) or any(t.get(k) for k in PSEUDO_ROWS):
            continue
        if not row_applies(t, game):        # its games / skip_games, and its own `ignore`
            continue
        field = resolve_gamed(t.get('field'), game)
        if field is None:
            continue
        use_cls, use_path = cls, tpath
        own = resolve_gamed(t.get('tag'), game)
        if isinstance(own, str) and own.strip():
            use_cls, use_path = hm.split_tag(own)
        out.append((field, resolve_gamed(t.get('block'), game),
                    resolve_gamed(t.get('nth'), game) or 0, use_cls, use_path, t))
    return out


def _layout_rows(eff, game):
    """{(class, block chain, element sizes, offset): (plugin label, row)} for the rows of
    a card that write a plugin field INSIDE A BLOCK in `game`, as that game's plugin
    resolves them. Root fields are left out: two games' tag roots differ in size."""
    tag = resolve_gamed(eff.get('tag'), game)
    cls, tpath = hm.split_tag(tag) if isinstance(tag, str) and tag.strip() else (None, None)
    out = {}
    for field, block, nth, ucls, _upath, t in _targets_of(eff, game, cls, tpath):
        plug = plugin(game, ucls) if ucls else None
        if plug is None or not isinstance(field, str):
            continue
        for name in flavors(field, t):
            fld = plug.find(name, block, nth)
            if not fld or not fld.get('block_offsets'):
                continue
            key = (ucls, tuple(str(b).lower() for b in fld['block_chain']),
                   tuple(fld['block_sizes']), fld['offset'])
            out[key] = (fld['name'], t)
    return out


def _step_shape(t):
    """How a row moves its field, for comparing two rows on the same bytes."""
    step = t.get('step')
    return (_step_direction(step) if isinstance(step, str) else None, bool(t.get('inverse')),
            _num(t.get('min')), _num(t.get('max')))


def check_layout():
    """13. A game that INHERITS another game's cards (CONFIG game_inherits: ODST takes
    Halo 3's) reads them through its OWN plugin, and the two plugins do not always
    call the same bytes the same thing (review U5 EN3). ODSTMCC/char.xml labels the
    Cover Properties block by an older layout: 'Cover Vitality Threshold' is +0x0C
    there and +0x10 in Halo3MCC/char.xml, 'Cover Chance' is called 'Cover Chance
    Time', the last float has no name at all -- while the block is the Halo 3 block
    byte for byte (0x54 an element; all 15 char tags the two games share hold
    identical bytes). So a shared row landed on another float in ODST, and a row
    written for ODST's label stepped a chance as if it were a time.

    Compared per card, in every block the two plugins give the same name and the same
    element size:
      * a row on a field the parent game's plugin labels DIFFERENTLY at that offset
        must say which field it is there, so the label was looked at and not
        trusted: either its `field` is a per-game dict whose entry for the parent
        game is that label (one row for both games: Missile Pod / Target Tracking),
        or it carries "halo3_field": "<that label>" (a row of the inheriting game's
        own);
      * where the card is offered in both games, a row of the inheriting game must
        write an offset the parent game's rows write (in a block they write at all),
        and move it the same way: same direction, same `inverse`, same min and max.
    Rows of the parent game that the inheriting game's card does not write are only
    counted (`--all` lists them): the card does less there, not something else."""
    for child, parent in (he.CONFIG.get('game_inherits') or {}).items():
        if child not in GAMES or parent not in GAMES:
            continue
        key_name = ''.join(ch for ch in parent.lower() if ch.isalnum()) + '_field'
        for label, eff, _weapon in iter_effects():
            if not isinstance(eff, dict) or card_ignored(eff):
                continue
            games = declared_games(eff)
            if child not in games:
                continue
            rc = _layout_rows(eff, child)
            rp = _layout_rows(eff, parent) if parent in games else {}
            p_blocks = {}
            for k, v in rp.items():
                p_blocks.setdefault(k[:3], {})[k[3]] = v
            for k, (name, t) in sorted(rc.items()):
                ucls, chain, sizes, off = k
                pplug, cplug = plugin(parent, ucls), plugin(child, ucls)
                if pplug is None:
                    continue
                theirs = [f for f in pplug.fields
                          if tuple(str(b).lower() for b in f['block_chain']) == chain
                          and tuple(f['block_sizes']) == sizes]
                if not theirs:
                    continue                # no such block of that size there: no comparison
                where = f'{"/".join(chain)} +{off:#x}'
                at = [f['name'] for f in theirs if f['offset'] == off]
                said = t.get(key_name)
                if said is None and isinstance(t.get('field'), dict):
                    # one row for both games: its own entry for the parent game says it
                    theirs_name = resolve_gamed(t['field'], parent)
                    if isinstance(theirs_name, str) and theirs_name.lower() in [a.lower() for a in at]:
                        said = theirs_name
                if at and name.lower() not in [a.lower() for a in at]:
                    if not isinstance(said, str) or said.lower() not in [a.lower() for a in at]:
                        report(f'{label} [{child}]: [{name}] ({where}) is what {parent}\'s plugin '
                               f'calls [{" / ".join(at)}] -- the same bytes under another label'
                               + (f'; the row says "{key_name}": {said!r}' if said is not None else '')
                               + f'. Say which with "{key_name}": "{at[0]}" and step them as '
                               f'that field is stepped')
                elif said is not None and (not at or str(said).lower() not in [a.lower() for a in at]):
                    report(f'{label} [{child}]: [{name}] ({where}) says "{key_name}": {said!r}, '
                           f'but {parent}\'s plugin '
                           + (f'calls those bytes [{" / ".join(at)}]' if at else 'has no field there'))
                mine = p_blocks.get(k[:3])
                if not mine:
                    continue                # the card writes nothing in this block in the parent game
                if off in mine:
                    pname, pt = mine[off]
                    if pt is not t and _step_shape(pt) != _step_shape(t):
                        a, b = _step_shape(t), _step_shape(pt)
                        report(f'{label} [{child}]: [{name}] ({where}) is stepped {t.get("step")!r}'
                               f' ({a[0]}, min {a[2]}, max {a[3]}{", inverse" if a[1] else ""}); in '
                               f'{parent} the card steps the same bytes ([{pname}]) '
                               f'{pt.get("step")!r} ({b[0]}, min {b[2]}, max {b[3]}'
                               f'{", inverse" if b[1] else ""})')
                else:
                    free = sorted(o for o in mine if (ucls, chain, sizes, o) not in rc)
                    hint = []
                    for o in free:
                        there = [f['name'] for f in (cplug.fields if cplug else [])
                                 if tuple(str(b).lower() for b in f['block_chain']) == chain
                                 and tuple(f['block_sizes']) == sizes and f['offset'] == o]
                        hint.append(f'+{o:#x} [{mine[o][0]}]'
                                    + (f' = {child}\'s [{there[0]}]' if there else f', which {child}\'s plugin does not name'))
                    report(f'{label} [{child}]: [{name}] is {where}, bytes the card\'s {parent} '
                           f'rows do not write'
                           + (f'; they write {"; ".join(hint)}' if hint else
                              f' (they write {", ".join("+%#x [%s]" % (o, mine[o][0]) for o in sorted(mine))})'))
            # the other way round, quietly: what the parent's card writes and this one does not
            if rp:
                cplugs = {}
                for k, (pname, pt) in sorted(rp.items()):
                    if k in rc:
                        continue
                    ucls, chain, sizes, off = k
                    cplug = cplugs.setdefault(ucls, plugin(child, ucls))
                    if cplug is None or not any(
                            tuple(str(b).lower() for b in f['block_chain']) == chain
                            and tuple(f['block_sizes']) == sizes for f in cplug.fields):
                        continue
                    there = [f['name'] for f in cplug.fields
                             if tuple(str(b).lower() for b in f['block_chain']) == chain
                             and tuple(f['block_sizes']) == sizes and f['offset'] == off]
                    unmirrored.append(
                        f'{label}: {parent} steps [{pname}] ({"/".join(chain)} +{off:#x}); the '
                        f'{child} card has no row there'
                        + (f' ({child}\'s label: [{there[0]}])' if there else f' ({child}\'s plugin names nothing there)'))


_family_parts = {}


def family_tags(game, family):
    """[(class, path)] every char / actv tag part the cards of an enemy family name in `game`."""
    key = (game, family)
    if key not in _family_parts:
        out = {}
        fam = ((DB.get('Enemy modifiers') or {}).get('Specific Enemy modifier') or {}).get(family) or {}
        for eff in fam.values():
            if not isinstance(eff, dict) or card_ignored(eff) or game not in declared_games(eff):
                continue
            tag = resolve_gamed(eff.get('tag'), game)
            for cls, path in _tag_parts(tag):
                if cls in ('char', 'actv'):
                    out[(cls, path)] = None
        _family_parts[key] = list(out)
    return _family_parts[key]


def human_family_tags(game):
    """[(class, path)] every char / actv tag part the Human family's cards name in `game`."""
    return family_tags(game, 'Human')


_squads_of = [None, None]


def map_squads(m, game):
    """enemy_count.squads of the map this pass has open -- the reader the Spawn Count cards
    use -- read once for the rules that ask (15, 20 and 23). Held by the map object itself, not
    by its id: the pass opens one map after another and an id is handed out again."""
    if _squads_of[0] is not m:
        import enemy_count
        _squads_of[:] = [m, enemy_count.squads(m, game) or ()]
    return _squads_of[1]


def check_humans(game, mid, m):
    """15. Under the Betrayal skull the Human family joins the Enemy slot of every
    mission that does not say `"humans": false` (ModifierDatabase.get_enemy_modifiers).
    No mission said it, so the family -- 57 cards, a quarter of the specific-enemy
    cards on a level -- was dealt on levels that field no human at all, where every
    pick patches nothing: Midnight, Lone Wolf, Cortana, The Library ... (review U5
    EN4). The key has to agree with the level: a squad of its scenario (enemy_count.
    squads, the reader the Spawn Count cards and the skull itself use) fields a
    character one of the family's cards names in that game. Read on the mission's
    baseline, with the map this pass has open anyway."""
    mission = (DB['Missions'].get(game) or {}).get(mid)
    if not isinstance(mission, dict):
        return
    names = set()
    for cls, path in human_family_tags(game):
        names |= {tp.lower() for tp, _b in m.find_tags(cls, path)}
    using = []
    if names:
        try:
            for sq in map_squads(m, game):
                hit = [str(c) for c in sq.get('chars') or () if str(c).lower() in names]
                if hit:
                    using.append(hit[0].rsplit(BS, 1)[-1])
        except Exception as ex:
            report(f'{game} {mid}: its squads could not be read ({type(ex).__name__}: {ex}) -- '
                   f'"humans" is not checked')
            return
    said = mission.get('humans', True)
    if said is not True and said is not False:
        report(f'{game} {mid}: "humans" is {said!r} -- true or false')
    elif bool(using) != said:
        report(f'{game} {mid} ({mission.get("name")}): "humans" is {str(said).lower()}'
               + ('' if 'humans' in mission else ' (not set)') + ', but '
               + (f'{len(using)} of its squads field a Human-family character '
                  f'({", ".join(sorted(set(using))[:4])})' if using else
                  'none of its squads fields a Human-family character'
                  + ('' if names else ' and no such tag is on the map'))
               + (' -- under Betrayal the family is dealt there and every pick patches '
                  'nothing; say "humans": false' if not using else
                  ' -- under Betrayal the family is NOT dealt there'))


#: Games whose squads name their characters directly (a squad and its starting locations
#: each hold one palette index): there "no squad names one" is exact, and a problem.
LIST_EXACT = ('Halo 1', 'Halo 2')


def check_lists(game, mid, m):
    """23. A level's `enemies` list decides which families' cards are dealt there
    (ModifierDatabase.get_enemy_modifiers; the Armed cards and the per-enemy skulls read
    it too). It is written by hand, and it has to agree with the level: some squad of its
    scenario names a character one of the family's cards names in that game -- on any
    side, placed or not. Where none does, the level never places that enemy and every
    card dealt for it there changes nobody: Keyes listed Jackals (23 of the 216 cards of
    its enemy pool) and Uprising Hunters (19 of 213), both with the character on the map
    and not one squad using it. An enemy that only an Incursion card or a faction skull
    puts on the level does not belong in the list: its cards come with the pick
    (ModifierDatabase.swapped_in_enemies). The reader is enemy_count.squads, as for rule
    15, on the map this pass has open. A problem in Halo 1 and Halo 2 (LIST_EXACT); the
    same answer in a later game goes to the quiet list."""
    mission = (DB['Missions'].get(game) or {}).get(mid)
    if not isinstance(mission, dict):
        return
    fielded = None
    for enemy in mission.get('enemies') or ():
        parts = family_tags(game, enemy)
        if not parts:
            continue            # the family's cards name no character here: not judged by squads
        names = set()
        for cls, path in parts:
            names |= {tp.lower() for tp, _b in m.find_tags(cls, path)}
        if fielded is None:
            try:
                fielded = {str(c).lower() for sq in map_squads(m, game)
                           for c in sq.get('chars') or ()}
            except Exception as ex:
                report(f'{game} {mid}: its squads could not be read ({type(ex).__name__}: {ex}) -- '
                       f'its "enemies" list is not checked')
                return
        if names & fielded:
            continue
        line = (f'{game} {mid} ({mission.get("name")}): lists {enemy!r}, but none of its squads '
                f'names a character of that family ('
                + (f'{len(names)} such tag(s) on the map' if names else 'no such tag on the map')
                + ') -- the level never places it and its cards are dealt there for nobody')
        if game in LIST_EXACT:
            report(line + f'; take {enemy!r} off the level\'s "enemies"')
        else:
            list_unfielded.append(line)


# ---- rule 27: the Dual offer against the game's own flag ------------------------------
DUAL_BIT = 'can be dual wielded'        # the weap flag, as the plugins name it
_dual_bit, _dual_tags, _dual_seen = {}, {}, {}


def dual_flag_bit(game):
    """(offset, bit index, struct format) of the weap flag 'can be dual wielded' in the
    game's plugin, or None: a game whose weapon tag has no such bit has nothing to hold
    the offer against."""
    if game not in _dual_bit:
        hit, plug = None, plugin(game, 'weap')
        for f in (plug.fields if plug is not None else ()):
            if not f['block_chain'] and DUAL_BIT in (f.get('bits') or {}):
                hit = (f['offset'], f['bits'][DUAL_BIT], hm.TYPE_FMT[f['type']][0])
                break
        _dual_bit[game] = hit
    return _dual_bit[game]


def dual_weapon_tags(game):
    """{weapon: (its weap tag path in `game`, is it a port)} for every weapon the game can
    field, by the name a player holds: a port's own tag from the catalog (whatever its
    switch says), any other weapon's from the app (weap_tag_for)."""
    if game not in _dual_tags:
        out = {}
        for name, port in (_PORTS.get(game) or {}).items():
            path = _wp.weap_path(port)
            if path:
                out[name] = (path, True)
        for raw in sorted(_FIELDED.get(game) or ()):
            name = _APP.resolve_weapon(raw) or raw
            if name in out:
                continue
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    tag = _APP.weap_tag_for(name, game)
            except Exception:
                tag = None
            if isinstance(tag, str) and tag.startswith('weap '):
                out[name] = (tag[5:].split(' & ')[0].strip(), False)
        _dual_tags[game] = out
    return _dual_tags[game]


def check_dual_flag(game, mid, m):
    """27, per map: where each weapon's tag carries 'can be dual wielded' and where it
    does not. Judged once every map is read (judge_dual_flags)."""
    if not he.dual_wield_allowed(_APP, game):
        return
    bit = dual_flag_bit(game)
    if bit is None:
        return
    off, idx, fmt = bit
    for name, (path, _is_port) in dual_weapon_tags(game).items():
        want = path.lower()
        hit = [b for tp, b in m.find_tags('weap', path) if str(tp).lower() == want]
        if not hit:
            continue
        on = bool(struct.unpack_from(fmt, m.data, hit[0] + off)[0] & (1 << idx))
        _dual_seen.setdefault((game, name), {True: [], False: []})[on].append(mid)


def judge_dual_flags():
    """27. In a game with dual wielding the Dual offer has to agree with the game's own
    data: the weap tag's 'can be dual wielded' bit, read on every baseline that carries
    the weapon. The offer is he.dual_here, asked as if a port were switched on.

      * flag set, no Dual offered: a weapon the player can hold two of and is never
        given two of. Halo 3's Mauler and Spike Rifle until b14cc1e0 (missing from
        one_handed_weapons), Halo 2's Spike Rifle and Mauler PORTS until the commit after
        it (no `dual_wield` in the catalog; the user, 2026-12-28: "any ported weapon dual
        wieldable should have that offer") -- four weapons, and this validator printed
        0 problems.
      * Dual offered, flag clear: the game will not let the player hold the second one.

    A weapon on no baseline (a port awaiting its rebuild) is not judged: nothing can be
    read, and nothing can be held."""
    for (game, name), seen in sorted(_dual_seen.items()):
        offered = he.dual_here(_APP, game, name, if_on=True)
        is_port = dual_weapon_tags(game)[name][1]
        if seen[True] and not offered:
            report(f'{name} [{game}]: the game lets it be held two at a time ("{DUAL_BIT}" '
                   f'is set on its weap tag: {", ".join(seen[True])}) but no Dual of it is '
                   f'ever offered -- '
                   + ('mark its port "dual_wield": true in weapon_ports_catalog.json'
                      if is_port else 'add it to one_handed_weapons (and see '
                                      'weapon_only_in_games)'))
        elif offered and seen[False]:
            report(f'{name} [{game}]: a Dual of it is offered, but its weap tag does not '
                   f'carry "{DUAL_BIT}" on {", ".join(seen[False])} -- the game will not '
                   f'let the player hold two')


_ladder_cards = {}


def ladder_skulls(game):
    """[(card name, its `enemy`)]: the per-enemy Thunderstorm / Downpour skulls offered in `game`."""
    if game not in _ladder_cards:
        _ladder_cards[game] = [
            (n, e['enemy']) for n, e in (DB.get('Skull modifiers') or {}).items()
            if isinstance(e, dict) and not card_ignored(e) and e.get('enemy')
            and str(e.get('skull') or '').lower() in ('thunderstorm', 'downpour')
            and game in declared_games(e)]
    return _ladder_cards[game]


def check_ladder(game, mid, m):
    """19. A Thunderstorm / Downpour skull moves the squad entries the species ladder files
    under the card's `enemy` (halo_patch._ts_family: by the folder after characters\\, or
    by the tag's own name where a game keeps an enemy type in another species' folder).
    The skull is dealt on every level that LISTS that enemy, so the two must agree: for
    every such skull, offered game and mission that lists its enemy, the baseline's
    character palette holds an entry the ladder files under that enemy. Where it holds
    none, the skull moves nobody there while its points are paid and the enemy's cards
    leave the pool: Reach's Skirmishers sat in the Jackals' folder (review U5 part 3,
    SK1). And the other way round: an ENEMY entry of the palette that the ladder files
    under no family at all, of a species it does not leave out on purpose (halo_patch.
    _TS_OUTSIDE), can never be moved or moved into -- Halo 2's Heretic Elites, in a
    folder no row named. Asked of halo_patch.ladder_view -- the patch's own palette
    reader and gates -- on the map this pass has open. A level whose entries of a listed
    enemy are all bosses or story characters, or (Halo 1) never spawn, goes to the quiet
    list: there the ladder is right and the skull is not dealt. (The player's ALLIES were
    such entries until review N10: they move now, so a level that lists only allied
    Elites is no longer on that list. Whether a skull finds a tier to move them to is
    not this rule's question; the offers ask ladder_view's `up` / `down` for that.)"""
    mission = (DB['Missions'].get(game) or {}).get(mid)
    cards = ladder_skulls(game)
    if not isinstance(mission, dict) or not cards:
        return
    listed = set(mission.get('enemies') or ())
    want = sorted({e for _n, e in cards if e in listed})
    try:
        view = hp.ladder_view(m, game, moves=False)
    except (Exception, SystemExit) as ex:
        report(f'{game} {mid}: the species ladder could not read its palette '
               f'({type(ex).__name__}: {ex}) -- the ladder skulls are not checked')
        return
    if view is None:
        report(f'{game} {mid}: the species ladder has no layout for this game, but '
               f'{", ".join(n for n, _e in cards[:3])} ... are offered in it')
        return
    where = f'{game} {mid} ({mission.get("name")})'
    for sp in view['unfiled']:
        if not any(w in sp for w in hp._TS_OUTSIDE):
            report(f'{where}: the species ladder files the enemy species {sp!r} of its character '
                   f'palette under NO family (halo_patch._TS_FAMILIES) and does not leave it out on '
                   f'purpose (_TS_OUTSIDE) -- no skull moves it, nothing is moved into it')
    for enemy in want:
        names = ', '.join(repr(n) for n, e in cards if e == enemy)
        if enemy not in view['filed']:
            report(f'{where}: lists {enemy!r} and deals {names}, but the species ladder files '
                   f'NO entry of its character palette under {enemy!r} (halo_patch._ts_family) '
                   f'-- the skull moves nobody there')
        elif enemy not in view['present']:
            ladder_idle.append(
                f'{where}: lists {enemy!r}, but every palette entry of it is a boss, a story '
                f'character or never spawns -- {names} move(s) nobody and is not dealt there')


_camo_cards = {}


def camo_skulls(game):
    """[(card name, its `enemy`, the game's tag)]: the Assassins skulls offered in `game`."""
    if game not in _camo_cards:
        out = []
        for n, e in (DB.get('Skull modifiers') or {}).items():
            if not (isinstance(e, dict) and not card_ignored(e) and e.get('enemy')
                    and str(e.get('skull') or '').lower() == 'assassins'
                    and game in declared_games(e)):
                continue
            tag = resolve_gamed(e.get('tag'), game)
            if isinstance(tag, str) and tag.strip():
                out.append((n, e['enemy'], tag))
        _camo_cards[game] = out
    return _camo_cards[game]


def check_camo(game, mid, m):
    """20. An Assassins skull is dealt on every level that lists its enemy, holds the
    Other slot for its maps and pays its points. The patch's own handler must find
    someone to cloak there: an actor variant (Halo 1), a squad that fields the character
    (Halo 2), a model (Halo 3 on). halo_patch._apply_camo is asked DRY -- the same row,
    nothing written -- on the map this pass has open; a skip row is a skull that does
    nothing on that level. 'Assassins: Infection Form' was one on Halo 3's four Flood
    levels: its character names a creature, the handler only followed the unit (review U5
    part 3, SK5); in Halo 2 the same skull on Gravemind and High Charity and 'Assassins:
    Brute' on Sacred Icon, whose squads carry no initial order for the camo flag. One case
    is the level LIST's matter and goes to the quiet list: a level that lists an enemy no
    squad fields. Only the Halo 2 handler looks at squads; elsewhere it succeeds on any
    matching variant or model, and a baseline carries many that no squad uses, so after a
    good row the squad reader of rules 15 and 23 is asked in every game (review R2c-val,
    V4: Engineer on three Reach levels, Drone on Lone Wolf, Hunter on Forerunner). Rule 23
    judges by all the family's cards, this by the skull's own tag."""
    mission = (DB['Missions'].get(game) or {}).get(mid)
    if not isinstance(mission, dict):
        return
    listed = set(mission.get('enemies') or ())
    reg = None
    for name, enemy, tag in camo_skulls(game):
        if enemy not in listed:
            continue
        if reg is None:
            reg = {'hlmt': plugin(game, 'hlmt')}
        try:
            _cls, path = hm.split_tag(tag)
            row = hp._apply_camo(m, game, path, reg, name, dry=True)
        except Exception as ex:
            report(f'{game} {mid}: {name!r} could not be tried on the map '
                   f'({type(ex).__name__}: {ex})')
            continue
        if row.get('skip') or not row.get('ok'):
            line = (f'{game} {mid} ({mission.get("name")}): lists {enemy!r} and deals {name!r}, '
                    f'but the skull cloaks nobody there -- {row.get("reason") or "no row"} '
                    f'(tag {tag!r})')
            if row.get('reason') == 'no squad of this map fields it':
                camo_idle.append(line)
            else:
                report(line)
            continue
        names = {tp.lower() for c, p in _tag_parts(tag) for tp, _b in m.find_tags(c, p)}
        try:
            fielded = any(str(c).lower() in names for sq in map_squads(m, game)
                          for c in sq.get('chars') or ())
        except Exception as ex:
            report(f'{game} {mid}: its squads could not be read ({type(ex).__name__}: {ex}) -- '
                   f'{name!r} is not checked')
            return
        if not fielded:
            camo_idle.append(f'{game} {mid} ({mission.get("name")}): lists {enemy!r} and deals '
                             f'{name!r}, but none of its squads names a character of the skull '
                             f'({len(names)} on the map; tag {tag!r})')


def check_twins(game, mid, m):
    """21. A weapon's ramp and a character's recharge are stored as a time and as the
    runtime rate the tools precompute from it, and the engine reads the rate (seen in game,
    U5 tests 1 and 9). The patcher keeps the rate in step after the card ops by a fixed
    relation (halo_patch._RUNTIME_TWINS: 1 / time, Halo 1's ramp per tick, one value where
    the time is 0). That is only right while the relation is EXACT on what ships: on a
    baseline where an element's rate is anything else, the pass would rewrite a value no
    card touched. So every element of every baseline is read; a miss is a problem (a new
    game build, a kit that does not compute the runtime fields, a wrong table row)."""
    try:
        off = hp.runtime_twins_off(m, game, lambda cls: plugin(game, cls))
    except Exception as ex:
        report(f'{game} {mid}: the runtime rates could not be read ({type(ex).__name__}: {ex})')
        return
    by = {}
    for twin, name, _at, t, r, want in off:
        by.setdefault((twin[0], twin[2], twin[3]), []).append((name.rsplit(BS, 1)[-1], t, r, want))
    for (cls, tf, rf), hits in sorted(by.items()):
        ex = '; '.join('%s: %s %g, rate %g, expected %g' % (n, tf, t, r, w) for n, t, r, w in hits[:3])
        report(f'{game} {mid}: {len(hits)} {cls} element(s) ship a {rf!r} that is not what '
               f'halo_patch._RUNTIME_TWINS gives for their {tf!r} -- the patcher would rewrite '
               f'them on every patch ({ex})')


def _check_placed(label, game, field, t, quiet):
    """A `placed` target (the inverted Stable Grenades, Halo 1 / 2) is a bit on the
    pickup's scnr Equipment PLACEMENTS, written by halo_patch._apply_placed_flag from
    its own offset table -- not a field of the target's eqip tag. So it is looked up in
    the scnr plugin's Equipment block, and the plugin's offset, element and bit must
    agree with the patcher's table (_PLACED_EQUIP_FLAGS / _MAP_EQUIPMENT)."""
    spec, E = hp._PLACED_EQUIP_FLAGS.get(game), hp._MAP_EQUIPMENT.get(game)
    if spec is None or E is None:
        report(f'{label} [{game}]: placed target, but the patcher has no placement '
               f'flags for {game}', quiet)
        return
    sp = plugin(game, 'scnr')
    fld = sp.find(field, 'Equipment', 0) if sp else None
    if not fld:
        report(f'{label} [{game}]: FIELD not in scnr plugin: {field!r} '
               f'(block Equipment)', quiet)
        return
    want = str(t.get('flag') or '').strip().lower()
    pbit = next((b for nm, b in (fld.get('bits') or {}).items()
                 if nm == want or nm.startswith(want + ' (')), None)
    if (fld['offset'] != spec[0] or fld.get('block_offsets') != [E['items'][0]]
            or fld.get('block_sizes') != [E['items'][1]]
            or pbit is None or pbit != spec[2].get(want)):
        report(f'{label} [{game}]: placed {field!r} / {t.get("flag")!r}: plugin '
               f'@{fld["offset"]} bit {pbit} in block {fld.get("block_offsets")} x '
               f'{fld.get("block_sizes")}, patcher @{spec[0]} bit {spec[2].get(want)} '
               f'in {E["items"]}', quiet)


STEP_KEYS = ('step', 'steps', 'add_step', 'inverse_step', 'inverse_steps', 'from_zero')


def type_problems(t, fld, ladder=()):
    """What is wrong between a row's OPERATOR and the plugin field's TYPE, as sentences
    (review U5 V2). The plugin lookup only ever asked whether the field exists, so a
    multiplier on an enum passed: ten Halo 4 'Distribution Function' cards carried
    `"step": "*1.2"` on enum16 {point, horizontal fan, ...}; 0 x 1.2 is 0, the row
    reported ok and the fan the card promises never engaged.

      flag / set_bit   a flags field, and a bit the plugin names
      choice           an enum, and every `ladder` name one of its options; a
                       `follows_choice` row takes the chosen NAME, so it needs them too
      set              a name needs an enum that has it; a number on an enum must be
                       one of its values
      step ...         never on an enum or a flags field
    """
    out = []
    ftype = str(fld.get('type') or '?')
    enum, flags = ftype.startswith('enum'), ftype.startswith('flags')
    opts, bits = fld.get('options') or {}, fld.get('bits') or {}

    def low(x):
        return str(x).strip().lower()

    bit = next((t[k] for k in ('flag', 'set_bit', 'clear_bit') if t.get(k) is not None), None)
    if bit is not None:
        if not flags:
            out.append(f'the flag {bit!r} is set on a {ftype} field, not a flags field')
        elif low(bit) not in bits:
            out.append(f'the flags field has no bit {bit!r} (it has: '
                       f'{", ".join(sorted(bits)) or "none named"})')
        return out                      # such a row's `set` is its display text
    if t.get('choice') or t.get('follows_choice'):
        if not enum:
            out.append(f'a choice needs an enum, the field is {ftype}')
        else:
            names = (t.get('ladder') or []) if t.get('choice') else ladder
            miss = [n for n in names if low(n) not in opts]
            if miss:
                out.append(f'the enum has no option {", ".join(map(repr, miss))} (it has: '
                           f'{", ".join(sorted(opts))})')
    sv = t.get('set')
    if isinstance(sv, str):
        if not enum:
            out.append(f'"set": {sv!r} names an option, the field is {ftype}')
        elif low(sv) not in opts:
            out.append(f'"set": {sv!r} is not an option of the enum (it has: '
                       f'{", ".join(sorted(opts))})')
    elif isinstance(sv, (int, float)) and not isinstance(sv, bool) and enum and opts \
            and sv not in opts.values():
        out.append(f'"set": {sv!r} is not a value of the enum {sorted(opts.values())}')
    if (enum or flags) and sv is None and not t.get('choice') and not t.get('follows_choice'):
        stepped = [k for k in STEP_KEYS if t.get(k) is not None]
        if stepped:
            out.append(f'"{stepped[0]}": {t[stepped[0]]!r} is an operator, the field is '
                       f'{ftype} -- a multiplier or an addition does not select an '
                       f'option; use "set" (or "choice" / "flag")')
    return out


def value_op(t, fld, init_fields=()):
    """Rule 12: the (operator, value) a card's DEFAULT pick applies to this row, or None
    when the row is not judged -- it can always change something, or what it writes is
    not a number this pass can follow:
      a choice and its followers, a named bit, a derived total, a placement bit;
      a Zoom ladder (`from_zero`), a placeholder zero (`zero_is`: an operator works on
      what the 0 stands for), an adding twin (`add_step`), a direction asked at draft
      time; a `steps` ladder with a set or an addition on it; a field the card's own
      init_defaults seeds; a row with no default step (its magnitude is typed)."""
    if (t.get('choice') or t.get('follows_choice') or t.get('flag') or t.get('set_bit')
            or t.get('clear_bit') or t.get('derived') or t.get('placed')
            or t.get('from_zero') or t.get('zero_is') is not None or t.get('add_step')
            or t.get('ask_direction')):
        return None
    if fld.get('type') not in hm.TYPE_FMT:
        return None
    if str(t.get('field') or '').lower() in init_fields:
        return None
    if t.get('set') is not None:
        sval = t['set']
        if isinstance(sval, str):
            sval = (fld.get('options') or {}).get(sval.strip().lower())
        return None if _num(sval) is None else ('set', _num(sval))
    lad = t.get('steps')
    st = t.get('step')
    if isinstance(lad, list) and lad:
        ops = [hm.parse_operator(s) if isinstance(s, str) else None for s in lad]
        if any(o is None or o[0] != 'mul' for o in ops):
            return None
        st = st if isinstance(st, str) else lad[0]
    return hm.parse_operator(st) if isinstance(st, str) else None


def inverted_op(t, zop, game):
    """Rule 12 for an `inverted_only` card: (operator, value, text) of what the row applies
    in the one way the card is ever used there -- INVERTED, as the down half of a Weapon
    Identity pair. The same order MagnitudeEditorDialog._stacked_op takes for one pick:
    the row's own `inverse_step`, else the first entry of its `inverse_steps` ladder,
    else the default step mirrored (halo_patch.invert_step)."""
    inv = t.get('inverse_step')
    if isinstance(inv, str) and hm.parse_operator(inv):
        return hm.parse_operator(inv) + (inv,)
    lad = resolve_gamed(t.get('inverse_steps'), game)
    if isinstance(lad, list) and lad and isinstance(lad[0], str) and hm.parse_operator(lad[0]):
        return hm.parse_operator(lad[0]) + (lad[0],)
    oper, val = zop
    if oper in ('mul', 'add', 'sub'):
        txt = hp.invert_step({'mul': '*', 'add': '+', 'sub': '-'}[oper] + ('%.6f' % val).rstrip('0').rstrip('.'))
        if hm.parse_operator(txt):
            return hm.parse_operator(txt) + (txt,)
    return zop + ('',)


def port_values(label, game, ucls, upath, field, block, nth, idx):
    """What a ported weapon's field holds when its cards run, or None when the catalog
    does not write it. The port's balance rows are written first on every patch
    (weapon_ports.active_ports): `value` with Balance on, `original` -- the source
    game's number -- with it off. So for such a field the baseline's bytes are not what
    the card multiplies, and a card is dead only if it moves NEITHER number. Returns the
    two apart, ([values], [originals]): a row that moves only one of them is listed
    (balance_dead)."""
    import fnmatch
    port = _PORTS.get(game, {}).get(label.split('/')[0])
    if not port:
        return None
    parts = [x.strip().lower() for x in str(upath).split(' & ')]
    out = ([], [])                          # (balanced values, originals)
    for r in port.get('balance') or ():
        if (r.get('class') != ucls or r.get('field') != field
                or (r.get('block') or None) != (block or None)
                or (r.get('nth') or 0) != (nth or 0)):
            continue
        if idx != 'all' and (r.get('index') or 0) != (idx or 0):
            continue
        tag = str(r.get('tag') or '').lower()
        if not any(tag == x or ('*' in x and fnmatch.fnmatch(tag, x)) for x in parts):
            continue
        for k, key in ((0, 'value'), (1, 'original')):
            v = _num(r.get(key))
            if v is not None:
                out[k].append(v)
    return out if (out[0] or out[1]) else None


def moves(old, zop, t, ftype):
    """Would the parsers' field writer (apply_tag_field in halo_map / halo2_map /
    halo3_map) store something else than `old` for this row's default pick? The same
    steps: the meaning mapping (negate / offset), the operator, the row's bounds (a
    multiplier never lifts a zero onto a floor), the whole-number rule and the type's
    own range."""
    oper, val = zop
    scale = -1.0 if t.get('negate') else 1.0
    offset = float(t.get('offset') or 0.0)
    lo, hi = _num(t.get('min')), _num(t.get('max'))
    meaning = hm.OP_FUNCS[oper](scale * old + offset, val)
    if lo is not None and not (oper == 'mul' and lo > 0 and scale * old + offset == 0):
        meaning = max(meaning, lo)
    if hi is not None:
        meaning = min(meaning, hi)
    new = (meaning - offset) / scale
    if ftype in hm.FLOAT_TYPES or ftype in hm.ANGLE_TYPES:
        return abs(new - old) > max(1e-9, 1e-6 * abs(old))
    new = hm.round_count(new, old, oper, scale, offset, lo, hi)
    new, _was = hm.clamp_to_type(ftype, new)
    return new != old


def check_resolution():
    """Per game: build the work list, then walk the maps ONE AT A TIME.

    A card is only reported when every sampled map of its game agrees -- the tag is on
    none of them, or the field's block is empty on all of them. Whether a tag is
    resident and whether a character defines a block both vary by level, so a
    single-map verdict is a guaranteed false positive (the Halo 2 Elites carry their
    Grenades block on 9 of the 13 levels that field them).
    """
    work = {}                       # game -> [(label, cls, path, [targets])]
    _constraints = {label: [c for c in (eff.get('constraints') or []) if isinstance(c, dict)]
                    for label, eff, _w in iter_effects() if isinstance(eff, dict)}
    for game in GAMES:
        if game not in MAPS:        # a game added to Missions without a sample list
            report(f'{game}: no sampled maps (MAPS) -- none of its cards is '
                   f'resolution-checked')
    for label, eff, _weapon in iter_effects():
        if not isinstance(eff, dict) or card_ignored(eff):
            # held out of every pool AND every patch (on_patch_map asks mod_ignored):
            # there is nothing of it to resolve. 126 cards; the two findings that used
            # to be ACCEPTED sat on one of them.
            continue
        for game in declared_games(eff):
            if game not in MAPS:
                continue            # an unknown name: structure rule 8 reports it
            if eff.get('skull') and not _targets_of(eff, game, None, None):
                # A whole-map rule applied in code: its `tag` is a class or 'MCC
                # process', not a path, and there is nothing to resolve. The eight
                # Downpour skulls are different -- they carry field rows the patcher
                # applies as ordinary ops, so those go through like any card. (Every
                # skull used to be skipped here, and every matg card below: 153 cards
                # with 311 field rows nobody looked up; Stun Penalty and Stun Time were
                # offered in Halo 4, whose matg has none of their fields. Review U5 V3.)
                continue
            tag = resolve_gamed(eff.get('tag'), game)
            if not isinstance(tag, str) or not tag.strip():
                continue            # no tag in an offered game: structure rule 9
            cls, tpath = hm.split_tag(tag)
            init = eff.get('init_defaults')
            # `init_defaults` is a PLAIN dict on most cards and a per-game one on a
            # few, and resolve_gamed treats any dict as game-keyed -- so resolving
            # unconditionally turned every plain seeder into None and the rule never
            # fired. Only resolve when the keys really are game names.
            if isinstance(init, dict) and any(k in GAMES for k in init):
                # as on_patch_map resolves it: this game's own recipe or 'default',
                # never an earlier game's (halo_enhancer.resolve_gamed_exact)
                init = he.resolve_gamed_exact(init, game)
            seeds = (str(init.get('block')).lower()
                     if isinstance(init, dict) and init.get('block') else None)
            # fields a Halo 1 style recipe copies or sets by name (rule 12: their rows
            # are not judged by the shipped value)
            init_fields = (set(str(k).lower() for k in (init.get('set') or {}))
                           | set(str(k).lower() for k in (init.get('copy') or []))
                           if isinstance(init, dict) else set())
            # `inverted_only` here: the card is only ever applied INVERTED in this game
            # (the down half of a Weapon Identity pair), so rule 12 judges that step
            inv_only = bool(he.ModifierDatabase.inverted_only(eff, game))
            work.setdefault(game, []).append(
                (label, tag, cls, tpath, _targets_of(eff, game, cls, tpath), seeds,
                 init_fields, inv_only))

    for game, items in work.items():
        # The plugin half needs no map at all, so it is settled first and the field is
        # dropped from the map walk once it is known to be missing.
        live = []
        for label, tag, cls, tpath, targets, seeds, init_fields, inv_only in items:
            p = plugin(game, cls)
            quiet = is_inert(label, game)
            if p is None:
                report(f'{label} [{game}]: no {cls} plugin', quiet)
                continue
            # a `constraints` entry holds two fields of the CARD's tag against each
            # other (halo_patch._apply_constraints): both must be fields of this game
            for c in _constraints.get(label) or ():
                cb = resolve_gamed(c.get('block'), game)
                for k in ('field', 'of'):
                    cf = resolve_gamed(c.get(k), game)
                    if isinstance(cf, str) and not p.find(cf, cb, 0):
                        report(f'{label} [{game}]: constraints "{k}" {cf!r} is not in the '
                               f'{cls} plugin (block {cb!r}) -- the relation is never held',
                               quiet)
            keep = []
            ladder = [x for _f, _b, _n, _c, _p, tt in targets if tt.get('choice')
                      for x in (tt.get('ladder') or [])]
            for field, block, nth, ucls, upath, t in targets:
                if t.get('placed'):
                    _check_placed(label, game, field, t, quiet)
                    continue
                tp = plugin(game, ucls)
                if tp is None:
                    report(f'{label} [{game}]: no {ucls} plugin', quiet)
                    continue
                # every difficulty flavour the plugin has; `fld` = the first
                flds = [f for f in (tp.find(nm, block, nth) for nm in flavors(field, t))
                        if f]
                fld = flds[0] if flds else None
                if not fld:
                    report(f'{label} [{game}]: FIELD not in plugin: {field!r} '
                           f'(block {block!r})', quiet)
                    continue
                # a `derived` row is the sum of its sources (halo_patch._apply_derived):
                # each of them has to be a field of this game too (Halo 1's weap has no
                # 'Rounds Inventory Maximum')
                for src in t.get('derived') or ():
                    if not tp.find(src, block, 0):
                        report(f'{label} [{game}]: {field!r} is derived from {src!r}, '
                               f'which is not in the plugin (block {block!r})', quiet)
                # the operator against the field's type (an enum is not multiplied)
                for why in type_problems(t, fld, ladder):
                    report(f'{label} [{game}]: {field!r} (block {block!r}): {why}', quiet)
                # A card that SEEDS the block it edits is not broken when that block
                # reads empty -- being empty is the whole reason it seeds, and the
                # patcher grows or copies it before writing. Same comparison
                # halo_enhancer makes at _seeded_default and deadcards at its own loop;
                # without it every hero card with init_defaults reads as a fault, which
                # is exactly what the newly-walked Hero section produced.
                # the element the patcher asks for: apply_run passes the row's own
                # `index` (0 when the row names none; 'all' = every element)
                idx = resolve_gamed(t.get('index'), game)
                idx = 0 if idx in (None, '') else idx
                # the row as THIS game reads it (negate / offset / zero_is may be per-game)
                tg = dict(t, field=field, **{k: resolve_gamed(t.get(k), game)
                                             for k in ('negate', 'offset', 'zero_is')})
                zop = value_op(tg, fld, init_fields)
                if inv_only and zop is not None:
                    io = inverted_op(tg, zop, game)
                    zop = io[:2]
                    tg['_inverted'] = io[2] or 'the step'
                pv = (port_values(label, game, ucls, upath, field, block, nth, idx)
                      if zop is not None else None)
                keep.append((field, block, nth, idx, ucls, upath, fld,
                             bool(seeds and block and str(block).lower() == seeds),
                             tg, flds, zop, pv))
            live.append((label, tag, cls, tpath, keep))

        found = {}                  # label -> tag resolved on some map
        tfound = {}                 # (cls, path) -> a TARGET's own tag resolved
        # One verdict per ROW: (label, field, block, nth, index, class, path). It was
        # (label, field, path), and the element asked for was always 'all'. So a row
        # whose own block is empty on every map passed whenever another row of the card
        # with the same field NAME read somewhere -- Halo 4's 'Magnetism Angle' sits at
        # the weap root and again in 'Aim Assist Modes', and the root row always reads;
        # an eqip and an hlmt row of one grenade shared a key (one path string, two
        # classes); and a row asking for element 1 passed on a block that holds one
        # element everywhere, where the patcher answers 'empty block in this tag'
        # (review U5 V6).
        filled = {}                 # row key -> its own element read somewhere
        some = {}                   # row key -> the block had ANY element somewhere
        # Rule 12, dead by value (review U5, section G Z1). Rule "filled" asks whether a
        # row's element EXISTS; nothing asked what it holds. A multiply on a stored 0 is
        # 0, a step at its bound stays there, a `set` to what is stored changes nothing:
        # the patch row says ok, the pick is spent, and with score scaling on the card
        # still raises the multiplier. Per judged row (value_op) and difficulty flavour:
        # did the default pick change ANY element of any matching tag on any baseline?
        moved = {}                  # (row key, flavour field name) -> True
        stock = {}                  # (row key, flavour field name) -> sample of values
        onesided = {}               # (row key, flavour) -> ('on' | 'off', the numbers it cannot move)
        several = {}                # rule 16: row key -> (elements, tag leaf, map)
        n_read = 0
        for mn, fn in map_paths(game):
            try:
                # read-only: mapped, not loaded -- the baselines are 41 GB
                m = hp.open_map(fn, game, readonly=True)
            except Exception as ex:
                print(f'  (could not open {mn}: {ex})')
                unread(game, mn, f'the map could not be opened ({ex}) -- NOT read')
                continue
            n_read += 1
            check_humans(game, mn, m)       # rule 15
            check_ladder(game, mn, m)       # rule 19
            check_camo(game, mn, m)         # rule 20
            check_twins(game, mn, m)        # rule 21
            check_lists(game, mn, m)        # rule 23
            check_dual_flag(game, mn, m)    # rule 27
            check_own_row_armed(game, mn, m)    # rule 30
            hits = {}

            def tags_for(cls, path):
                key = (cls, path)
                if key not in hits:
                    h = []
                    for part in path.split(' & '):
                        h += m.find_tags(cls, part.strip())
                    hits[key] = h
                return hits[key]

            walked = {}

            def elements(b, f, idx):
                # the elements a row's field lives in, walked once per map: the rows
                # of a card (and the cards of a tag) mostly share one block
                k = (b, tuple(f['block_offsets']), repr(idx))
                if k not in walked:
                    try:
                        walked[k] = m.follow_all(b, f['block_offsets'],
                                                 f.get('block_sizes'), idx)
                    except Exception:       # an index spec the parser refuses
                        walked[k] = None
                return walked[k]

            for label, tag, cls, tpath, keep in live:
                if tags_for(cls, tpath):
                    found[label] = True
                for field, block, nth, idx, ucls, upath, fld, _seeded, t, flds, zop, pv in keep:
                    key = (label, field, block, nth, repr(idx), ucls, upath)
                    if tags_for(ucls, upath):
                        tfound[(ucls, upath)] = True
                    if not filled.get(key):
                        for _tp, b in tags_for(ucls, upath):
                            if elements(b, fld, idx):
                                filled[key] = True
                                break
                            if idx != 'all' and not some.get(key) and elements(b, fld, 'all'):
                                some[key] = True
                    if 'index' not in t and fld.get('block_offsets') and key not in several:
                        for _tp, b in tags_for(ucls, upath):    # rule 16
                            lv = elements(b, fld, 'all')
                            if lv and len(lv) > 1:
                                several[key] = (len(lv), _tp.rsplit(BS, 1)[-1], mn)
                                break
                    if zop is None:
                        continue
                    for f2 in flds:             # rule 12, per difficulty flavour
                        fk = (key, f2['name'])
                        if moved.get(fk):
                            continue
                        if pv is not None:      # a port's field: the catalog's numbers
                            on = any(moves(v, zop, t, f2['type']) for v in pv[0])
                            off = any(moves(v, zop, t, f2['type']) for v in pv[1])
                            if on or off:
                                moved[fk] = True
                            else:
                                stock[fk] = sorted(set(pv[0] + pv[1]))[:3]
                            # dead under ONE Balance setting only (V1)
                            if pv[0] and off and not on:
                                onesided[fk] = ('on', sorted(set(pv[0]))[:3])
                            elif pv[1] and on and not off:
                                onesided[fk] = ('off', sorted(set(pv[1]))[:3])
                            continue
                        fmt = hm.TYPE_FMT[f2['type']][0]
                        for _tp, b in tags_for(ucls, upath):
                            leaves = elements(b, f2, idx)
                            if not leaves:
                                if _seeded:     # the patcher grows the block first:
                                    moved[fk] = True    # an ancestor's values arrive
                                continue
                            if t.get('zero_from') == 'weapon':
                                # an enemy's Rate Of Fire is a Volume of Fire step (rule 24):
                                # the rate or, where the trigger is at its fastest, the burst.
                                # Read as apply_run works it out, on any difficulty.
                                import weapon_rate
                                _lo, _hi, _fs = _num(t.get('min')), _num(t.get('max')), \
                                    _num(t.get('floor_share'))

                                def _step(ref, _z=zop, _lo=_lo, _hi=_hi, _fs=_fs):
                                    want = hm.OP_FUNCS[_z[0]](ref, _z[1])
                                    if _lo is not None:
                                        want = max(want, _lo)
                                    if _hi is not None:
                                        want = min(want, _hi)
                                    if _fs is not None and ref > 0:
                                        want = max(want, _fs * ref)
                                    return want
                                if weapon_rate.volume_moves(
                                        m, game, b, lambda i: hp._tag_name_by_id(m, i), _step):
                                    moved[fk] = True
                                    break
                                seen = stock.setdefault(fk, [])
                                for leaf in leaves[:3]:
                                    old = hm.raw_to_display(f2['type'], struct.unpack_from(
                                        fmt, m.data, leaf + f2['offset'])[0])
                                    if len(seen) < 3 and old not in seen:
                                        seen.append(old)
                                continue
                            for leaf in leaves:
                                old = hm.raw_to_display(f2['type'], struct.unpack_from(
                                    fmt, m.data, leaf + f2['offset'])[0])
                                if moves(old, zop, t, f2['type']):
                                    moved[fk] = True
                                    break
                                seen = stock.setdefault(fk, [])
                                if len(seen) < 3 and old not in seen:
                                    seen.append(old)
                            if moved.get(fk):
                                break
            del m                   # one map at a time: Halo 4's eight are 5.5 GB

        if not n_read:
            # Not one map of this game could be read. Every card would come out "tag
            # resolves on 0 maps": loud, but blaming the cards for a missing folder.
            report(f'{game}: NO MAP could be read -- the {len(live)} card(s) offered '
                   f'there were not resolution-checked on a map')
            continue
        for label, tag, cls, tpath, keep in live:
            quiet = is_inert(label, game)
            if not found.get(label):
                if awaiting_rebuild(label, game, tag):
                    pending.append(f'{label} [{game}]: {tag}')
                else:
                    report(f'{label} [{game}]: tag resolves on 0 maps  ({tag})', quiet)
                continue
            # 16. no `index` on a block of several elements: listed, not judged
            if not quiet:
                for row in keep:
                    hit = several.get((label, row[0], row[1], row[2], repr(row[3]), row[4], row[5]))
                    if hit:
                        first_only.append(
                            f'{label} [{game}]: [{row[0]}] (block {row[1]}) has no `index` -- '
                            f'element 1 of {hit[0]} is written ({hit[1]} on {hit[2]})')
            # 12. dead by value: every row judged, every flavour of every row read on
            #     some baseline, none moved -> the card is a problem. A single dead row
            #     (or flavour) beside live ones goes to the dead_rows list.
            verdicts = []               # (row, [dead flavour names], [live ones])
            for row in keep:
                field, block, nth, idx, ucls, upath, _fld, _seeded, t, flds, zop, _pv = row
                key = (label, field, block, nth, repr(idx), ucls, upath)
                if zop is None:
                    verdicts.append((row, None, None))
                    continue
                dead = [f2['name'] for f2 in flds
                        if (key, f2['name']) in stock and not moved.get((key, f2['name']))]
                alive = [f2['name'] for f2 in flds if moved.get((key, f2['name']))]
                verdicts.append((row, dead, alive))

            def said(row, names):
                t = row[8]
                op = ('inverted %s' % t['_inverted'] if t.get('_inverted')
                      else 'set %r' % (t['set'],) if t.get('set') is not None
                      else str(t.get('step') or (t.get('steps') or ['?'])[0]))
                key = (label, row[0], row[1], row[2], repr(row[3]), row[4], row[5])
                vals = sorted({round(v, 4) if isinstance(v, float) else v
                               for n in names for v in stock.get((key, n), [])})
                which = '' if names == [row[0]] else ' (%s)' % ', '.join(
                    n.replace(row[0], '').strip(' ()') or n for n in names)
                return '[%s]%s %s on %s' % (row[0], which, op,
                                            ' / '.join(str(v) for v in vals) or '?')

            if verdicts and all(d and not a for _r, d, a in verdicts):
                if own_row_cards().get((label, game)) and _own_row_armed.get((label, game)):
                    # 30. held back until an Armed pick gives its enemy a row the pick
                    #     changes: on the levels as shipped the card is not offered at all
                    own_row_wait.append(
                        f'{label} [{game}]: the default pick changes no byte on any baseline '
                        f'as shipped ({"; ".join(said(r, d) for r, d, _a in verdicts[:4])}) '
                        f'-- offered once an Armed card gives this enemy a row it changes')
                else:
                    report(f'{label} [{game}]: DEAD BY VALUE -- the default pick changes no '
                           f'byte on any baseline: '
                           + '; '.join(said(r, d) for r, d, _a in verdicts[:4])
                           + (' ...' if len(verdicts) > 4 else ''), quiet)
            else:
                for r, d, a in verdicts:
                    if d:
                        dead_rows.append(f'{label} [{game}]: {said(r, d)}'
                                         + (' -- live on the other difficulties'
                                            if a else ''))
                # A ported weapon's card under ONE Balance setting (V1). The whole card:
                # every flavour of every row is dead outright or dead under that setting,
                # and at least one is the latter. Else its single such rows.
                for mode, word in (('on', 'on (the default)'), ('off', 'OFF')):
                    whole, rows_ = bool(verdicts), []
                    for row, _d, _a in verdicts:
                        field, block, nth, idx, ucls, upath = row[:6]
                        key = (label, field, block, nth, repr(idx), ucls, upath)
                        if row[10] is None:
                            whole = False
                            continue
                        for f2 in row[9]:
                            fk = (key, f2['name'])
                            one = onesided.get(fk)
                            if one and one[0] == mode:
                                rows_.append('[%s] on %s' % (f2['name'], ' / '.join(
                                    '%g' % v for v in one[1])))
                            elif not (fk in stock and not moved.get(fk)):
                                whole = False
                    if not rows_:
                        continue
                    if whole:
                        balance_dead.append(
                            f'{label} [{game}]: the whole card does nothing with Balance '
                            f'{word}: ' + '; '.join(rows_[:4]))
                    else:
                        for x in rows_:
                            balance_dead.append(
                                f'{label} [{game}]: one row does nothing with Balance '
                                f'{word}: {x}')
            for field, block, nth, idx, ucls, upath, _fld, seeded, _t, _flds, _zop, _pv in keep:
                key = (label, field, block, nth, repr(idx), ucls, upath)
                if seeded or filled.get(key):
                    continue
                # A target may name a tag of its own -- the Firing Noise cards carry
                # the projectile's Impact and Detonation Noise alongside the weapon's.
                # When THAT tag is the thing missing, saying the field is empty points
                # at the wrong half of the card.
                if not tfound.get((ucls, upath)):
                    report(f'{label} [{game}]: TARGET tag resolves on 0 maps '
                           f'({ucls} {upath})', quiet)
                else:
                    why = ACCEPTED.get((game, label, field))
                    if why is not None:
                        _seen_accepted.append((game, label, field, why))
                        continue
                    waits = own_row_cards().get((label, game))
                    if waits and not some.get(key):
                        # 30. the card is held back until an Armed pick gives its enemy
                        #     the row -- if an Armed card can do that anywhere in the game
                        if _own_row_armed.get((label, game)):
                            own_row_wait.append(
                                f'{label} [{game}]: {field!r}'
                                + (f' (block {block!r})' if block else '')
                                + f' -- no baseline holds it; offered once an Armed card '
                                  f'gives this enemy ({waits}) a row of its own')
                        else:
                            report(f'{label} [{game}]: "requires_own_row", but no baseline '
                                   f'holds {field!r}' + (f' (block {block!r})' if block else '')
                                   + f' and no Armed card could give this enemy ({waits}) such '
                                     f'a row on any of them -- the card is never offered in {game}',
                                   quiet)
                        continue
                    if some.get(key):
                        # the block is there, the element the row names is not
                        report(f'{label} [{game}]: element {idx!r} of block {block!r} is '
                               f'on NO sampled map (the block has other elements): '
                               f'{field!r} -- the patcher answers "empty block in this '
                               f'tag"', quiet)
                        continue
                    report(f'{label} [{game}]: field EMPTY on every sampled map: '
                           f'{field!r}' + (f' (block {block!r})' if block else ''), quiet)


def check_glyphs():
    """GLYPHS -- the ported weapons' pictograms in MCC's live icon font packages (Halo 3,
    ODST, Reach, Halo 4): missing on this machine, or a new port glyph that
    `port_glyphs.py --capture` was not run for. Logic in port_glyphs.problems()."""
    try:
        import port_glyphs
    except Exception as e:                       # the module or its json is missing
        report(f'GLYPHS: port_glyphs could not be loaded ({e})')
        return
    for pr in port_glyphs.problems(MCC):
        report('GLYPHS: ' + pr)
    # the ports' own Halo 4 sound banks in the live sfxbank.pck (port_sounds.py)
    try:
        import port_sounds
    except Exception as e:
        report(f'SOUNDS: port_sounds could not be loaded ({e})')
        return
    # the volume knob (settings.json weapon_port_volume): a bank turned on purpose is
    # not stale. Per game -- the Focus Rifle is a port in Halo 1 AND Halo 4, so the
    # flat merge this used to do let one game's knob shadow the other's (review U4 B2)
    for pr in port_sounds.problems(MCC, volume=port_sounds.volume_knobs()):
        report('SOUNDS: ' + pr)


def check_slow():
    """17. `requires_slow` (Projectile Lead Time): the speed gate's numbers, against the
    baselines. A card records, per game, its projectile's stock speed -- the faster of
    Initial and Final Velocity, on the slowest projectile its tag names -- and the app
    offers it only while that speed, after the run's Projectile Velocity picks, is below
    he.SLOW_PROJECTILE_BELOW[game] (ModifierDatabase._slow_ok). Reported here:
      * a record that is not {game: number}, or names a game the card is not offered in;
      * a game where the card's projectile is on a baseline and no speed is recorded
        (the card could never be offered there), or the recorded speed is not the one
        the baseline holds;
      * a game with such cards and no limit; a limit that is not the slowest recorded
        speed among the reference weapons (he.SLOW_REFERENCE_WEAPONS);
      * a Projectile Velocity card whose step is not the one the gate stacks."""
    cards = [(label, eff, w) for label, eff, w in iter_effects()
             if isinstance(eff, dict) and eff.get('requires_slow') is not None
             and not card_ignored(eff)]
    if not cards:
        return
    want = {}                               # game -> [(label, eff, weapon, tag)]
    for label, eff, w in cards:
        rec = eff['requires_slow']
        if not isinstance(rec, dict) or any(
                isinstance(v, bool) or not isinstance(v, (int, float)) for v in rec.values()):
            report(f'{label}: "requires_slow" must be {{game: speed}}, got {rec!r}')
            continue
        offered = declared_games(eff)
        for g in rec:
            if g not in offered:
                report(f'{label}: "requires_slow" names {g!r}, where the card is not offered')
        for g in offered:
            tag = resolve_gamed(eff.get('tag'), g)
            if isinstance(tag, str) and tag.strip() and g in MAPS:
                want.setdefault(g, []).append((label, eff, w, tag))
    measured = {}                           # (label, game) -> speed on a baseline
    for g, items in want.items():
        tp = plugin(g, 'proj')
        fi = tp.find('Initial Velocity', None, 0) if tp else None
        ff = tp.find('Final Velocity', None, 0) if tp else None
        if not (fi and ff):
            continue
        todo = [it for it in items if hm.split_tag(it[3])[0] == 'proj']
        # EVERY map of the game: the slowest projectile a card's tag names may exist on
        # one level only. The walk used to stop at the first map that had any of the
        # card's tags, so Halo 3's Sentinel Beam was recorded at 4000 (sentinel_gun_beam,
        # nine maps) while sentinel_aggressor_welder flies at 1200 on The Ark alone
        # (review R2c-val, V5).
        for _mn, fn in map_paths(g):
            if not todo:
                break
            try:
                m = hp.open_map(fn, g, readonly=True)
            except Exception as ex:
                unread(g, _mn, f'the map could not be opened ({ex}) -- NOT read')
                continue
            for it in todo:
                hits = []
                for part in hm.split_tag(it[3])[1].split(' & '):
                    hits += m.find_tags('proj', part.strip())
                speeds = []
                for _tp, b in hits:
                    a, z = (m.read_tag_field(b, 'Initial Velocity', tp),
                            m.read_tag_field(b, 'Final Velocity', tp))
                    if a is not None and z is not None:
                        speeds.append(max(a, z))
                if speeds:
                    k = (it[0], g)
                    measured[k] = min(measured.get(k, speeds[0]), min(speeds))
            del m
    for label, eff, w in cards:
        rec = eff['requires_slow'] if isinstance(eff['requires_slow'], dict) else {}
        for g in declared_games(eff):
            got = measured.get((label, g))
            if got is None:
                continue                    # the projectile is on no baseline of that game
            if g not in rec:
                report(f'{label} [{g}]: "requires_slow" has no speed for this game (the '
                       f'baseline holds {got:g}) -- the card can never be offered there')
            elif abs(rec[g] - got) > 1e-3 * max(1.0, abs(got)):
                report(f'{label} [{g}]: "requires_slow" says {rec[g]:g}, the baseline holds '
                       f'{got:g}')
    limits = he.SLOW_PROJECTILE_BELOW
    for g in sorted({g for label, eff, w in cards for g in (eff['requires_slow'] or {})
                     if isinstance(eff['requires_slow'], dict)}, key=GAMES.index):
        ref = [eff['requires_slow'][g] for label, eff, w in cards
               if w in he.SLOW_REFERENCE_WEAPONS and isinstance(eff['requires_slow'], dict)
               and g in eff['requires_slow'] and g in declared_games(eff)]
        if g not in limits:
            report(f'{g}: cards carry "requires_slow" and halo_enhancer.SLOW_PROJECTILE_BELOW '
                   f'has no limit for this game -- none of them can be offered')
        elif not ref:
            report(f'{g}: no reference weapon ({", ".join(he.SLOW_REFERENCE_WEAPONS)}) records '
                   f'a speed, so the limit {limits[g]:g} cannot be checked')
        elif abs(limits[g] - min(ref)) > 1e-3 * max(1.0, min(ref)):
            report(f'{g}: SLOW_PROJECTILE_BELOW is {limits[g]:g}, the slowest reference weapon '
                   f'flies at {min(ref):g}')
    for label, eff, w in iter_effects():
        if not (w and isinstance(eff, dict) and label.endswith('/' + he.SLOW_SPEED_CARD)):
            continue
        steps = {t.get('step') for _where, t in _rows(eff) if isinstance(t, dict)
                 and t.get('field') in ('Initial Velocity', 'Final Velocity')}
        if steps - {he.SLOW_SPEED_STEP}:
            report(f'{label}: velocity step {sorted(map(str, steps))} is not '
                   f'{he.SLOW_SPEED_STEP}, the step the "requires_slow" gate stacks '
                   f'(halo_enhancer.SLOW_SPEED_STEP)')


def _lead_dead_pick(row, lead, flight):
    """Rule 22, for a row that RAISES the lead cap: the first pick that changes nothing,
    as a sentence -- or None. The picks are worked out from the row itself: pick k takes
    the cap from what k - 1 picks left to what k picks leave, each being the shipped cap
    under halo_patch.stack_op(the row's step, k) and the row's own min and max. A pick
    that STARTS at or above the flight time is dead, and so is every later one; the last
    pick may start below it and end above it; where k picks leave what k - 1 left, the
    cap sits on its max and the card is used up, so there is no pick k to judge.
    The test this replaces asked for a max, took 0.5 for the step whatever the row said
    and ignored the shipped cap, so a row without a max, a step of another size and a max
    less than a whole 0.5 above the flight time all passed with dead picks (review R3a,
    TR4). `lead` is below `flight` here: check_lead reports the other case itself."""
    step = row.get('step')
    lo, hi = _num(row.get('min')), _num(row.get('max'))

    def after(k):
        op = hm.parse_operator(hp.stack_op(str(step), k)) if step not in (None, '') else None
        if not op:
            return None
        val = hm.OP_FUNCS[op[0]](lead, op[1])
        if lo is not None:
            val = max(val, lo)
        if hi is not None:
            val = min(val, hi)
        return val
    first = after(1)
    if first is None:
        return (f'the row\'s step {step!r} cannot be read as an operator, so its picks '
                f'cannot be worked out')
    if not first > lead + 1e-9:
        return (f'the row\'s step {step!r} does not raise the shipped cap ({lead:g} -> '
                f'{first:g}), so the picks of a raising card cannot be worked out from it')
    prev = lead
    for k in range(1, 1001):
        cur = after(k)
        if cur is None or not cur > prev + 1e-9:
            return None                     # no pick k: the cap sits on its max
        if k > 1 and prev >= flight - 1e-3:
            if hi is None:
                return (f'the row has no max: pick {k} starts at {prev:g}, at or above it, '
                        f'and changes nothing, and so does every pick after it, without end')
            return (f'pick {k} starts at {prev:g}, at or above it, and changes nothing, like '
                    f'every pick after it (step {step}, max {hi:g}): lower the max')
        prev = cur
    return 'the row has no max and its picks never end' if hi is None else None


def check_lead():
    """22. Projectile Lead Time against what the game reads (seen in game, U5 test 6): the
    field is the PLAYER's cap on the autoaim lead, and an autoaimed shot leads by its
    flight time at most. So nothing changes above the flight time to the edge of the
    weapon's autoaim range -- Autoaim Range / the projectile's speed, both read on the
    baselines. For every offered card that passes the speed gate:
      * a card that steps the cap UP must ship below that flight time (else every pick
        is dead), and none of its picks may START at or above it (else that pick and
        every later one is dead). The picks are worked out from the row itself --
        the shipped cap, the row's own step stacked as the patcher stacks it, its min
        and max (_lead_dead_pick): a last pick that starts below the flight time and
        ends above it is accepted, a row without a max is reported;
      * a card that is offered only as the inverted half must land BELOW it with its
        `inverse_step` (else the one pick it gets changes nothing).
    Before any of that the PAIR itself is checked (review R3a, TR5): the weapon the player
    gets (weap_tag_for) has to FIRE a projectile the card names. The rule used to take the
    weapon and the projectile each on its own, so it judged ODST's red Plasma Rifle against
    the blue rifle's bolt -- the card's Halo 3 tag, which the red rifle does not fire -- and
    passed the pair while every pick of the card changed nothing in the player's hands. A
    card's tag may join several projectiles: the weapon has to fire ANY of them, and the cap
    and the speed are then read from the one it fires (of several, the slowest: the gate's
    own choice, rule 17). The pair is checked whether or not the stock speed passes the
    gate, since a Projectile Velocity pick can open it.
    A pair OUTSIDE the gate at stock speed is judged too, at the speed one reversed
    Projectile Velocity pick leaves (review R3a, TR3): the app's gate goes by the speed
    after the run's velocity picks (ModifierDatabase._slow_ok), and the reversed half of a
    Weapon Identity pair slows the shot on purpose, so a pair that sits AT the limit comes
    into the offers with one such pick. It is judged at stock x the reversed step if that
    passes the gate and the weapon's velocity card can be the reversed half in that game.
    One reversed pick is as far as this goes: a pair that a second one lets in is not
    judged, and a max set to the flight time after one pick is a little low once a second
    has slowed the shot further (accepted by the user, 2026-12-29)."""
    cards = [(label, eff, w) for label, eff, w in iter_effects()
             if w and isinstance(eff, dict) and isinstance(eff.get('requires_slow'), dict)
             and not card_ignored(eff)]
    if not cards or _APP is None:
        return
    opened = {}

    def first(g, cls, path):
        if g not in opened:
            opened[g] = []
            for _mn, fn in map_paths(g):
                try:
                    opened[g].append(hp.open_map(fn, g, readonly=True))
                except Exception as ex:
                    unread(g, _mn, f'the map could not be opened ({ex}) -- NOT read')
        for m in opened[g]:
            for part in path.split(' & '):
                hit = m.find_tags(cls, part.strip())
                if hit:
                    return m, hit[0][1]
        return None, None
    by_index = {}                           # id(map) -> {tag index: tag}

    def fired(m, g, wb):
        """{tag path: base} of the proj tags the barrels of the weapon at `wb` reference
        (Projectile, Optional Secondary Projectile, Crate Projectile). Read off the barrel
        elements' own tag references -- class, 8 unused bytes, datum -- because the plugin
        reader keeps no tag reference fields."""
        f = plugin(g, 'weap').find('Rounds Per Second', 'Barrels')
        if not f:
            return {}
        tags = by_index.setdefault(id(m), {t['index']: t for t in m.tags})
        bases = dict(m.find_tags('proj', '*'))
        out = {}
        for leaf in m.follow_all(wb, f['block_offsets'], f['block_sizes'], 'all'):
            for o in range(0, f['block_sizes'][-1] - 15, 4):
                if bytes(m.data[leaf + o:leaf + o + 4]) != b'jorp':
                    continue
                datum = struct.unpack_from('<I', m.data, leaf + o + 12)[0]
                t = tags.get(datum & 0xFFFF)
                if datum != 0xFFFFFFFF and t and t.get('class') == 'proj' and t.get('name') in bases:
                    out[t['name']] = bases[t['name']]
        return out
    limits = he.SLOW_PROJECTILE_BELOW
    leaf_of = lambda x: str(x).rsplit(BS, 1)[-1]
    # what ONE reversed Projectile Velocity pick does to the speed (x0.8)
    _rev = hm.parse_operator(hp.invert_step(he.SLOW_SPEED_STEP))
    slow_k = _rev[1] if _rev and _rev[0] == 'mul' else None

    def reversible(weapon, g):
        """Can this weapon's Projectile Velocity card be the reversed half of a Weapon
        Identity pair in `g`? Asked as generate_identity_pairs asks for its `downs`."""
        return any(m.get('name') == he.SLOW_SPEED_CARD and _APP._game_ok(m, g)
                   and not he.mod_ignored(m) and _APP.identity_invertible(m, g)
                   for m in _APP.weapon_mods.get(weapon, ()))
    for label, eff, w in cards:
        for g in declared_games(eff):
            speed = eff['requires_slow'].get(g)
            if speed is None or g not in limits or g not in MAPS:
                continue
            tag = resolve_gamed(eff.get('tag'), g)
            wtag = _APP.weap_tag_for(w, g)
            if not (isinstance(tag, str) and isinstance(wtag, str)):
                continue
            wm, wb = first(g, *hm.split_tag(wtag))
            if wm is None:
                continue                    # the weapon is on no baseline: nothing to read
            pcls, ppath = hm.split_tag(tag)
            shots = fired(wm, g, wb)
            named = {}
            for part in ppath.split(' & '):
                named.update(wm.find_tags(pcls, part.strip()))
            tp = plugin(g, 'proj')
            both = []                       # (speed, path, base) of what is named AND fired
            for tpath in named:
                if tpath in shots:
                    a, z = (wm.read_tag_field(named[tpath], 'Initial Velocity', tp),
                            wm.read_tag_field(named[tpath], 'Final Velocity', tp))
                    both.append((max(a, z) if a is not None and z is not None else speed,
                                 tpath, named[tpath]))
            if not both:
                report(f'{label} [{g}]: the weapon a player gets there ({leaf_of(wtag)}) fires '
                       f'{sorted(leaf_of(x) for x in shots) or "no projectile"}, and the card '
                       f'names {sorted(leaf_of(x.strip()) for x in ppath.split(" & "))} -- '
                       f'every pick of the card changes a shot this weapon does not fire')
                continue
            stock, slowed = speed, False
            if speed >= limits[g]:
                # too fast for the gate at stock speed: judged only if ONE reversed
                # velocity pick brings it in (see the docstring)
                if not (slow_k and speed * slow_k < limits[g] and reversible(w, g)):
                    continue
                slowed = True
            fspeed, _fpath, pb = min(both)
            pm = wm
            if fspeed and fspeed > 0:
                speed = fspeed              # the flight time is the FIRED projectile's
            if slowed:
                speed *= slow_k
            lead = pm.read_tag_field(pb, 'Autoaim Leading Maximum Lead Time', plugin(g, 'proj'))
            wp = plugin(g, 'weap')
            rng = wm.read_tag_field(wb, 'Autoaim Range', wp)
            if g == 'Halo 4':                   # the live copy is per aim-assist mode there
                rng = wm.read_tag_field(wb, 'Autoaim Range', wp, 'Aim Assist Modes', 0) or rng
            row = next((t for t in resolve_gamed(eff.get('targets'), g) or ()
                        if isinstance(t, dict) and row_applies(t, g)
                        and t.get('field') == 'Autoaim Leading Maximum Lead Time'), None)
            if lead is None or not rng or row is None:
                continue
            flight = rng / speed
            only_inv = g in (he.ModifierDatabase._parse_games(eff.get('inverted_only')) or ())
            what = (f'{label} [{g}]: the shot needs {flight:.3f} s to the edge of the autoaim '
                    f'range ({rng:g} wu at {speed:g} wu/s'
                    + (f', after one reversed {he.SLOW_SPEED_CARD} pick -- at its stock '
                       f'{stock:g} wu/s the card is not offered' if slowed else '')
                    + f') and ships a lead cap of {lead:g}')
            if only_inv:
                inv = hm.parse_operator(str(row.get('inverse_step') or ''))
                if not inv or inv[0] != 'set' or not inv[1] < flight:
                    report(f'{what} -- the card is the inverted half only, and its inverse_step '
                           f'{row.get("inverse_step")!r} does not set the cap below that: the '
                           f'pick changes nothing')
            elif lead >= flight - 1e-6:
                report(f'{what} -- raising the cap changes nothing; gate the card out')
            else:
                dead = _lead_dead_pick(row, lead, flight)
                if dead:
                    report(f'{what} -- {dead}')
    opened.clear()
    by_index.clear()


def check_functions():
    """18. A `function_output` row scales the output of one of the tag's own object
    functions (halo_patch.function_outputs), which no plugin field names. Reported: a
    game the row applies in and the patcher has no function layout for; a tag that is
    on a baseline without that function; and a function whose two output bounds are
    both 0 under a multiplier -- the same dead pick rule 12 finds on a field."""
    for label, eff, _w in iter_effects():
        if not isinstance(eff, dict) or card_ignored(eff):
            continue
        for _where, t in _rows(eff):
            name = t.get('function_output') if isinstance(t, dict) else None
            if not name:
                continue
            for g in declared_games(eff):
                if not row_applies(t, g) or g not in MAPS:
                    continue
                if g not in hp.FUNCTION_GAMES:
                    report(f'{label} [{g}]: a "function_output" row applies here, and the '
                           f'patcher maps object functions for '
                           f'{", ".join(hp.FUNCTION_GAMES)} only')
                    continue
                tag = resolve_gamed(t.get('tag'), g) or resolve_gamed(eff.get('tag'), g)
                if not isinstance(tag, str):
                    continue
                cls, tpath = hm.split_tag(tag)
                tp = plugin(g, cls)
                seen_tag, rows = False, []
                for _mn, fn in map_paths(g):
                    try:
                        m = hp.open_map(fn, g, readonly=True)
                    except Exception as ex:
                        unread(g, _mn, f'the map could not be opened ({ex}) -- NOT read')
                        continue
                    if any(m.find_tags(cls, part.strip()) for part in tpath.split(' & ')):
                        seen_tag = True
                        rows = hp.function_outputs(m, g, cls, tpath, tp, name)
                    del m
                    if seen_tag:
                        break
                if not seen_tag:
                    continue                # the tag is on no baseline: rule "0 maps"
                if not rows:
                    report(f'{label} [{g}]: no object function {name!r} on {tag}')
                    continue
                st = hm.parse_operator(t.get('step')) if isinstance(t.get('step'), str) else None
                if st and st[0] == 'mul' and all(lo == 0 and hi == 0 for _l, lo, hi, _o in rows):
                    report(f'{label} [{g}]: DEAD BY VALUE -- function {name!r} puts out '
                           f'0 .. 0 and the row multiplies it')


def check_scores():
    """SCORES -- the metagame score rescale (scoredb_patch): every offered enemy-effect name
    of the four enemy groups must fall in a score category (weight > 0), and every Boss /
    Hero group must have a scoredb bucket. A name this misses scores ZERO in silence at
    patch time -- 185 did until 2026-11-07 (review U4 B8), under a comment promising this
    very test. The per-name table is reports/score_categories.md."""
    try:
        import scoredb_patch
    except Exception as e:
        report(f'SCORES: scoredb_patch could not be loaded ({e})')
        return
    em = DB.get('Enemy modifiers') or {}
    for grp in ('General modifiers', 'Specific Enemy modifier', 'Boss enemy modifier',
                'Hero enemy modifier'):
        g = em.get(grp) or {}
        items = ([(n, x, None) for n, x in g.items()] if grp == 'General modifiers'
                 else [(n, x, e) for e, effs in g.items() for n, x in (effs or {}).items()])
        for n, x, e in items:
            if isinstance(x, dict) and not x.get('ignore') and not scoredb_patch.weight_of(n):
                report(f'SCORES: {grp}{" / " + e if e else ""}: {n!r} has no score category '
                       f'(scoredb_patch.CATEGORIES) -- it scores zero')
    for grp in ('Boss enemy modifier', 'Hero enemy modifier'):
        for who in (em.get(grp) or {}):
            if who not in scoredb_patch.BOSS_TO_BUCKET:
                report(f'SCORES: {grp}: {who!r} has no scoredb bucket (scoredb_patch.BOSS_TO_BUCKET)')


if __name__ == '__main__':
    check_structure()
    n_struct = len(problems)
    print(f'structure checks: {n_struct} problem(s)')
    check_glyphs()
    print(f'port glyph/sound checks: {len(problems) - n_struct} problem(s)')
    n_before = len(problems)
    check_scores()
    print(f'score category checks: {len(problems) - n_before} problem(s)')
    skipped = not os.path.isdir(PLUGINS)
    if not skipped:
        n_before = len(problems)
        check_layout()
        print(f'inherited layout checks: {len(problems) - n_before} problem(s)')
        check_resolution()
        check_slow()
        check_lead()
        check_rate_layout()             # rule 25
        check_port_rows()               # rule 28
        check_functions()
        judge_dual_flags()              # rule 27
    else:
        print(f'  (skipping resolution checks — plugins not found at {PLUGINS})')
    print(f'\n===== {len(problems)} problem(s) =====')
    for pr in problems:
        print(' ', pr)
    if _seen_accepted:
        if '--all' in sys.argv:
            print(f'\n----- {len(_seen_accepted)} accepted finding(s) -----')
            for g, lab, f, why in _seen_accepted:
                print(f'  {lab} [{g}]: {f!r}')
                print(f'        accepted: {why}')
        else:
            print(f'({len(_seen_accepted)} accepted finding(s) suppressed -- known '
                  f'empty blocks; --all lists them with reasons)')
    # An entry that never fires is a card that was fixed, or a label that drifted.
    _fired = {(g, lab, f) for g, lab, f, _w in _seen_accepted}
    _stale = [k for k in ACCEPTED if k not in _fired]
    if _stale:
        print(f'{len(_stale)} accepted entr(y/ies) did NOT fire -- fixed, or the label '
              f'drifted:')
        for g, lab, f in _stale:
            print(f'   {lab} [{g}]: {f!r}')
    if pending:
        print(f'({len(pending)} ported-weapon card(s) awaiting a rebuild -- the tag is in '
              f'the editing kit but not yet in the deployed maps; --all lists them)')
        if '--all' in sys.argv:
            for pr in pending:
                print(' ', pr)
    if balance_dead:
        _whole = sum(1 for x in balance_dead if 'the whole card' in x)
        if '--all' in sys.argv:
            print(f'\n----- {len(balance_dead)} ported-weapon card(s) / row(s) that move only '
                  f'one of the catalog\'s two numbers -----')
            for pr in balance_dead:
                print(' ', pr)
        else:
            print(f'({len(balance_dead)} ported-weapon line(s), {_whole} of them a whole card, '
                  f'do nothing under one Balance setting -- the step cannot move the number '
                  f'the catalog writes; --all lists them)')
    if dead_rows:
        if '--all' in sys.argv:
            print(f'\n----- {len(dead_rows)} row(s) that change nothing in a card whose '
                  f'other rows (or other difficulties) do -----')
            for pr in dead_rows:
                print(' ', pr)
        else:
            print(f'({len(dead_rows)} row(s) change nothing in a card whose other rows do '
                  f'-- a multiply on a stored 0, a value at its bound; --all lists them)')
    if first_only:
        if '--all' in sys.argv:
            print(f'\n----- {len(first_only)} row(s) with no `index` on a block that holds several '
                  f'elements: only the first is written -----')
            for pr in first_only:
                print(' ', pr)
        else:
            print(f'({len(first_only)} row(s) have no `index` on a block of several elements '
                  f'-- only the first is written; --all lists them)')
    if unmirrored:
        if '--all' in sys.argv:
            print(f'\n----- {len(unmirrored)} row(s) a card steps in the game its cards are '
                  f'inherited from and not in the inheriting game -----')
            for pr in unmirrored:
                print(' ', pr)
        else:
            print(f'({len(unmirrored)} row(s) of a Halo 3 card are not written by its ODST '
                  f'version -- the card does less there; --all lists them)')
    if ladder_idle:
        if '--all' in sys.argv:
            print(f'\n----- {len(ladder_idle)} ladder skull(s) on a level whose listed enemy '
                  f'the ladder does not move -----')
            for pr in ladder_idle:
                print(' ', pr)
        else:
            print(f'({len(ladder_idle)} Thunderstorm / Downpour skull(s) are not dealt on a '
                  f'level that lists their enemy -- allies, bosses, never spawns; --all '
                  f'lists them)')
    if camo_idle:
        if '--all' in sys.argv:
            print(f'\n----- {len(camo_idle)} Assassins skull(s) on a level that lists an '
                  f'enemy no squad fields -----')
            for pr in camo_idle:
                print(' ', pr)
        else:
            print(f'({len(camo_idle)} Assassins skull(s) are dealt on a level that lists an '
                  f'enemy no squad fields; --all lists them)')
    if list_unfielded:
        if '--all' in sys.argv:
            print(f'\n----- {len(list_unfielded)} listed enemy(ies) of a Halo 3 or later level '
                  f'that none of its squads names (not confirmed level by level) -----')
            for pr in list_unfielded:
                print(' ', pr)
        else:
            print(f'({len(list_unfielded)} listed enemy(ies) of a Halo 3 or later level are named '
                  f'by none of its squads -- not confirmed level by level; --all lists them)')
    if list_no_cards:
        if '--all' in sys.argv:
            print(f'\n----- {len(list_no_cards)} listed enemy(ies) whose family has no card '
                  f'offered in that game -----')
            for pr in list_no_cards:
                print(' ', pr)
        else:
            print(f'({len(list_no_cards)} listed enemy(ies) belong to a family without a card '
                  f'offered in that game; --all lists them)')
    if own_row_wait:
        if '--all' in sys.argv:
            print(f'\n----- {len(own_row_wait)} line(s) of cards that wait for an Armed pick: '
                  f'the pick changes nothing on any baseline as shipped, and the card is not '
                  f'offered until an Armed card gives its enemy a row it changes -----')
            for pr in own_row_wait:
                print(' ', pr)
        else:
            print(f'({len(own_row_wait)} line(s) belong to cards that are offered only once an '
                  f'Armed pick gives their enemy a row they change; --all lists them)')
    if port_rows_known:
        if '--all' in sys.argv:
            print(f'\n----- {len(port_rows_known)} balance row(s) of a ported weapon whose '
                  f'field the game does not have (accepted) -----')
            for pr in port_rows_known:
                print(' ', pr)
        else:
            print(f'({len(port_rows_known)} balance row(s) of a ported weapon name a field '
                  f'their game does not have -- accepted, never written; --all lists them)')
    if inert:
        if '--all' in sys.argv:
            print(f'\n----- {len(inert)} inert card(s): the game does not field this '
                  f'weapon or enemy, so the card cannot be drafted there -----')
            for pr in inert:
                print(' ', pr)
        else:
            print(f'({len(inert)} inert card(s) suppressed -- a weapon or enemy the '
                  f'game does not field; --all lists them)')
    if skipped:
        # The notice above is enough for a person reading the output, but not for
        # anything that chains on the exit code: "0 problem(s)" with exit 0 after
        # skipping the resolution pass was exactly the silent clean bill of health
        # assembly_plugins was written to prevent. A distinct code says "not checked".
        print('RESOLUTION NOT CHECKED: plugins not found at %s -- a structure-only '
              'result, not a clean one (exit 2).' % PLUGINS)
    sys.exit(1 if problems else (2 if skipped else 0))
