r"""Write a PORTED weapon's cards into halo.json, one game per port, from its donor.

A port lands in a game where halo.json has no cards for it (the SAW's are Halo 4's).
Its donor weapon in that game (weapon_ports_catalog.json: the SAW's is the Assault
Rifle everywhere but Halo 2, where it is the SMG) already has the right cards, so each
donor card valid in that game is MERGED into the port's own entry (user, 2026-10-03:
in halo.json, not rebuilt at every load, so the cards can be tuned like any other):

  * a card the port already has: the game joins its 'game' list, its 'tag' becomes a
    per-game dict, its existing targets are pinned to their old games ('games' is
    matched LITERALLY on targets) and the donor's targets for the new game are
    appended with "games": [game] (+ ODST alongside Halo 3, which inherits its cards);
  * a card only the donor has: added to the port with the same shape.

Donor-specific tags are pointed at the port's own (ModifierDatabase._port_tag: weapon,
first-person animations, HUD, bullet / projectile / damage effect by name); shared
tags (globals melee) stay. Every resulting tag is CHECKED before writing -- Halo 1 in
the editing kit's tag files (its maps may predate the port's own bullet), the other
games in a deployed map that carries the port -- and a card with a tag that does not
exist is skipped and reported, never guessed. A game a card already covers is never
overwritten, so running it twice changes nothing.

    python port_cards.py --weapon SAW            (dry run: prints the plan)
    python port_cards.py --weapon SAW --write    (rewrites the weapon's halo.json block)
"""
import argparse
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

HALO_JSON = os.path.join(ROOT, 'halo.json')
SECTION = ('Player Modifiers', 'Specific Weapon Modifier')
# tags are checked in the EDITING KIT, so a port's cards need no built map (user, 2026-10-21:
# 'do the cards when asked, don't wait for a rebuild'); Halo 3 on still read the built map
KIT_TAGS = {'Halo 1': r'F:\SteamLibrary\steamapps\common\HCEEK\tags',
            'Halo 2': r'F:\SteamLibrary\steamapps\common\H2EK\tags'}
KIT_EXT = {'weap': 'weapon', 'proj': 'projectile', 'jpt!': 'damage_effect',
           'antr': 'model_animations', 'wphi': 'weapon_hud_interface',
           'jmad': 'model_animation_graph'}
INHERITS = {'Halo 3': ['Halo 3: ODST']}       # targets name these too ('games' is literal)
# Row keys that say WHEN a row applies, by HOW MUCH, or how it is shown -- everything but
# WHAT it writes (tag, field, block, index, nth, difficulty flavour, a named bit ...).
ROW_VALUE_KEYS = ('games', 'skip_games', 'step', 'steps', 'add_step', 'inverse_step',
                  'inverse_steps', 'inverse_floor', 'from_zero', 'min', 'max', 'zero_is',
                  'easier_when', 'harder_when', 'label', 'note', 'group', 'inverse',
                  'ask_direction')


def _games(card):
    """A card's `game` as a list (a single game may be a plain string)."""
    g = card.get('game') or []
    return [g] if isinstance(g, str) else list(g)


def _resolve(v, game, games):
    import halo_enhancer as he
    return he.resolve_gamed(v, game, games)


def _tag_parts(tag):
    """'jpt! a & b' -> [('jpt!', 'a'), ('jpt!', 'b')] (later parts inherit the class)."""
    out, cls = [], None
    for part in tag.split(' & '):
        c, _s, p = part.strip().partition(' ')
        if chr(92) in c or not p:                      # no class of its own
            out.append((cls, part.strip()))
        else:
            cls = c
            out.append((c, p))
    return out


class Checker:
    """Does a tag exist where the port lives in `game`?"""

    def __init__(self, db, game, weapon, wpath=None):
        self.game, self.map, self.weapon = game, None, weapon
        # Halo 1: the kit can hold port tags nothing USES -- weapons\saw\melee exists,
        # but the SAW keeps the Assault Rifle's melee (user's call). A bullet / damage
        # tag counts only if the port's weapon or one of its projectiles names it.
        self.refs = b''
        if game in KIT_TAGS and wpath:
            root = KIT_TAGS[game]
            wfile = os.path.join(root, wpath + '.weapon')
            if os.path.exists(wfile):
                self.refs = open(wfile, 'rb').read()
                # Halo 2 keeps them in a projectiles\ subfolder: walk the weapon's folder
                for d, _sub, fs in os.walk(os.path.dirname(wfile)):
                    for f in fs:
                        if f.endswith('.projectile'):
                            self.refs += open(os.path.join(d, f), 'rb').read()
        if game not in KIT_TAGS:
            for mid, g in db.mission_games.items():
                if g == game and weapon in db.ports_on_level(mid, scan=True):
                    import halo_patch
                    self.map = halo_patch.open_map(db._port_level_map(mid), game)
                    self.where = mid
                    break

    def ok(self, cls, path, exists_only=False):
        if self.game in KIT_TAGS:
            if '*' in path:
                return True                       # a pattern: resolved at patch time
            ext = KIT_EXT.get(cls)
            if not ext or not os.path.exists(os.path.join(KIT_TAGS[self.game], path + '.' + ext)):
                return False
            if cls in ('proj', 'jpt!') and self.refs and not exists_only:
                return path.encode('latin-1') in self.refs
            return True
        return self.map is not None and bool(self.map.find_tags(cls, path))

    # ---- what the port's tags HOLD (review U5 WP3) ----------------------------------
    # ok() asks whether a tag exists; nothing asked what a field holds. Six port cards
    # copied from the donor stepped fields the port ships at 0 -- the Halo 2 Assault
    # Rifle's Ramp Up and Recoil, the Spike Rifle's Recoil, the SAW's Ramp Up, the
    # Flamethrower's Rider Damage, the Halo 1 Sentinel Beam's Error Angle: a multiply on
    # 0, offered, picked, and nothing changed.
    _PLAIN = ('choice', 'set', 'derived', 'follows_choice', 'zero_is', 'from_zero', 'add_step',
              'steps', 'ladder', 'flag', 'set_bit', 'clear_bit', 'placed', 'inverse_steps')

    def _value_map(self, db):
        """A deployed map that carries the port (kit games too), or None."""
        if self.map is not None:
            return self.map
        if not hasattr(self, '_vmap'):
            self._vmap = None
            try:
                for mid, g in db.mission_games.items():
                    if g == self.game and self.weapon in db.ports_on_level(mid, scan=True):
                        import halo_patch
                        self._vmap = halo_patch.open_map(db._port_level_map(mid), self.game)
                        break
            except Exception:
                self._vmap = None
        return self._vmap

    def stored(self, db, cls, path, field, block=None, nth=0):
        """The values `field` holds on the port's tag(s): read on a deployed map that
        carries the port, else (Halo 2) from the kit tag through tool's export. None
        when neither can be read -- unknown is not zero."""
        import halo_enhancer as he
        m = self._value_map(db)
        if m is not None:
            import halo_patch
            if not hasattr(self, '_reg'):
                self._reg = halo_patch.PluginRegistry(
                    he.CONFIG.get('assembly_plugins_dir'),
                    he.CONFIG.get('plugin_subdirs_by_game', {}).get(self.game, []))
            plug = self._reg.get(cls)
            vals = []
            for _tp, tb in (m.find_tags(cls, path) if plug is not None else ()):
                # every element from Halo 2 on; Halo 1's reader has no end-of-block answer
                for i in range(1 if self.game == 'Halo 1' else 16):
                    v = (m.read_tag_field(tb, field, plug, block, i, nth) if nth
                         else m.read_tag_field(tb, field, plug, block, i))
                    if v is None:
                        break
                    vals.append(v)
            return vals or None
        if self.game == 'Halo 2' and KIT_EXT.get(cls) and '*' not in path:
            try:
                import h2_tagfield
                cache = self.__dict__.setdefault('_xml', {})
                f = os.path.join(KIT_TAGS['Halo 2'], path + '.' + KIT_EXT[cls])
                if f not in cache:
                    xml = h2_tagfield.export(f) if os.path.exists(f) else None
                    cache[f] = h2_tagfield.read_all(xml) if xml else None
                if cache[f] is None:
                    return None
                # the plugins split a bounds pair into '<name>' and '<name> Max'; the kit
                # prints it as one field with two numbers
                name, upper = field.lower(), False
                if name.endswith(' max'):
                    name, upper = name[:-4], True
                row = h2_tagfield.pick(cache[f], name, (block or '').lower())
                nums = [float(x) for x in h2_tagfield._numbers(row[4])]
                if upper:
                    nums = nums[1:2]
                elif len(nums) == 2:
                    nums = nums[:1]
                return nums or None
            except Exception:
                return None
        return None

    def dead_by_value(self, db, tag, targets):
        """Why a derived card would change nothing on the port, or None. Dead means:
        every row is a plain multiply and every value read for it is 0. One row that
        is not a plain multiply, or one field that cannot be read, and the answer is
        None -- the card is derived as before."""
        import halo_map as hm
        said = []
        for t in targets:
            op = hm.parse_operator(t.get('step')) if isinstance(t.get('step'), str) else None
            if not op or op[0] != 'mul' or any(t.get(k) for k in self._PLAIN) \
                    or not isinstance(t.get('field'), str):
                return None
            vals = []
            for cls, path in _tag_parts(t.get('tag') if isinstance(t.get('tag'), str) else tag):
                got = self.stored(db, cls, path, t['field'], t.get('block'), t.get('nth') or 0)
                if got is None:
                    return None
                vals += got
            if any(isinstance(v, (int, float)) and v != 0 for v in vals) or not vals:
                return None
            said.append('[%s] %s on 0' % (t['field'], t['step']))
        return '; '.join(said) if said else None

    def zoom(self, wpath):
        """(Magnification Levels, Magnification Range from) of the PORT's own weapon, or
        None when it cannot be read. Halo 1: the kit tag; later games: the built map."""
        if not wpath:
            return None
        if self.game in KIT_TAGS:
            if self.game == 'Halo 2':
                # the kit tag through tool export-tag-to-xml (h2_tagfield, read-only): a
                # port with NO zoom of its own reads 0 here and gets the from_zero card
                # (the Concussion Rifle, B5); else the catalog's own balance rows (their
                # 'original' is the kit's value), else the donor ladder
                return self.h2_kit_zoom(wpath) or self.catalog_zoom()
            if self.game != 'Halo 1':
                return self.catalog_zoom()
            f = os.path.join(KIT_TAGS[self.game], wpath + '.weapon')
            if not os.path.exists(f):
                return None
            import port_env  # noqa: F401  (reclaimer on the path)
            from reclaimer.hek.defs.weap import weap_def
            w = weap_def.build(filepath=f).data.tagdata.weap_attrs.aiming
            return int(w.zoom_levels), float(w.zoom_ranges[0])
        if self.map is None:
            return None
        import halo_enhancer as he
        import halo_patch
        found = self.map.find_tags('weap', wpath)
        plugin = halo_patch.PluginRegistry(
            he.CONFIG.get('assembly_plugins_dir'),
            (he.CONFIG.get('plugin_subdirs_by_game') or {}).get(self.game)).get('weap')
        if not found or plugin is None:
            return None
        levels = self.map.read_tag_field(found[0][1], 'Magnification Levels', plugin)
        rng = self.map.read_tag_field(found[0][1], 'Magnification Range', plugin)
        if levels is None or rng is None:
            return None
        return int(levels), float(rng[0] if isinstance(rng, (tuple, list)) else rng)

    def h2_kit_zoom(self, wpath):
        """(levels, range from) of a Halo 2 kit weapon tag, or None when it cannot be
        exported. Only tool's export runs; the tag is not written."""
        f = os.path.join(KIT_TAGS['Halo 2'], wpath + '.weapon')
        if not os.path.exists(f):
            return None
        import h2_tagfield
        xml = h2_tagfield.export(f)
        if not xml:
            return None
        rows = h2_tagfield.read_all(xml)
        try:
            lv = h2_tagfield.pick(rows, 'magnification levels')
            rg = h2_tagfield.pick(rows, 'magnification range')
        except KeyError:
            return None
        return int(h2_tagfield._number(lv[4])), float(h2_tagfield._number(rg[4]))

    def catalog_zoom(self):
        """(levels, range from) from the port's catalog balance rows 'Magnification
        Levels' / 'Magnification Range' -- their 'original', the value the port was
        built with -- or None when the catalog has neither (Halo 2 DMR: 1 from 3)."""
        import weapon_ports
        port = next((p for p in weapon_ports.load_catalog().get(self.game) or ()
                     if p.get('weapon') == self.weapon), None)
        rows = {r.get('field'): r for r in (port or {}).get('balance') or ()
                if r.get('block') is None}
        lv, rg = rows.get('Magnification Levels'), rows.get('Magnification Range')
        if not lv or not rg:
            return None
        pick = lambda r: r.get('original') if r.get('original') is not None else r.get('value')
        return int(round(float(pick(lv)))), float(pick(rg))


def zoom_ladders(levels, frm):
    """The Zoom card's inverse ladder per field for a weapon zooming `levels` stages
    from `frm` -- the shape every stock weapon's ladder has (Halo 1 Sniper, 2 stages
    from 2: levels =1,=0 / range *1,=0 / range max =2,=0). None = no innate zoom: the
    card GIVES a zoom (from_zero) and Zoom Time waits for a Zoom pick (requires_zoom)."""
    if levels <= 0:
        return None
    return {'Magnification Levels': ['=%d' % (levels - i) for i in range(1, levels + 1)],
            'Magnification Range': ['*1'] * (levels - 1) + ['=0'],
            'Magnification Range Max': ['=%g' % frm] * (levels - 1) + ['=0']}


def plan(weapon, only_cards=None, only_game=None):
    import halo_enhancer as he
    import weapon_ports
    db = he.ModifierDatabase(HALO_JSON)
    raw = json.load(open(HALO_JSON, encoding='utf-8'))
    weapons = raw[SECTION[0]][SECTION[1]]
    port_cards = copy.deepcopy(weapons.get(weapon) or {})
    report = []
    for game, ports in sorted(weapon_ports.load_catalog().items()):
        port = next((p for p in ports or () if p.get('weapon') == weapon), None)
        if not port or game in sum(INHERITS.values(), []) or (only_game and game != only_game):
            continue
        # a second donor may supply named cards (catalog 'card_donors': the Halo 1 Beam
        # Rifle aims and hits like the Sniper Rifle but heats and drains like the Plasma
        # Pistol it was built on); the main donor then skips those names
        extra = port.get('card_donors') or {}
        claimed = {n for names in extra.values() for n in names}
        for donor, only in [(port['donor'], None)] + [(d, set(n)) for d, n in extra.items()]:
            wpath = weapon_ports.weap_path(port)
            dtag = db.weap_tag_for(donor, game)
            # a donor without a weapon tag (a grenade lending its Fuse Timer) matches by
            # the catalog's explicit tag_map only
            dpath = dtag.split(' & ')[0][5:] if dtag else ''
            dfolder = dpath.rsplit(chr(92), 1)[0]
            dbase = dpath.rsplit(chr(92), 1)[-1].replace(' ', '_')
            ptags = [r.get('tag') for r in port.get('balance') or () if r.get('tag')]
            check = Checker(db, game, weapon, wpath)
            targets_games = [game] + INHERITS.get(game, [])
            for name, dcard in (weapons.get(db.resolve_weapon(donor) or donor) or {}).items():
                if not isinstance(dcard, dict):
                    continue
                if (name not in only) if only is not None else (name in claimed):
                    continue
                mod = next((m for m in db.weapon_mods.get(db.resolve_weapon(donor) or donor, [])
                            if m['name'] == name), None)
                if mod is None or not db._game_ok(mod, game) or mod.get('ignore'):
                    continue
                # dual-wield cards only for a port that can be dual wielded (catalog
                # 'dual_wield': true) -- the SAW cannot (user, 2026-10-03)
                if name.startswith('Dual ') and not port.get('dual_wield'):
                    continue
                # donor cards the port has no use for (catalog 'skip_cards': the Halo 1 fuel
                # rod has no zoom, the Rocket Launcher does)
                if name in (port.get('skip_cards') or ()):
                    continue
                # --only: just these cards this run (a partial pass; the rest stays for later)
                if only_cards and name not in only_cards:
                    continue
                # the port may file a donor card under its own name (catalog 'card_map': the
                # Halo 1 Sentinel Beam's damage is 'Beam Damage' like its other games, where
                # the Plasma Rifle says 'Bullet Damage')
                name = (port.get('card_map') or {}).get(name, name)
                card = port_cards.get(name)
                if card is not None and game in _games(card):
                    continue                                     # already covered: never overwrite
                tag = _resolve(dcard.get('tag'), game, db.games)
                if not isinstance(tag, str) or not tag:
                    continue
                tag_map = port.get('tag_map') or {}

                def map_tag(dtag):
                    """A donor tag ('cls a & b') as the PORT's own: (tag, None), or
                    (None, why not). Used for the card's tag and for a row's."""
                    mapped = []
                    for cls, path in _tag_parts(dtag):
                        # the catalog's explicit donor -> port tag map wins (names that share
                        # no word: Halo 1's rocket -> the fuel rod's 'grunt fuel rod'); it
                        # only has to EXIST -- a damage effect reached through an effect tag
                        # is not named by the weapon or its projectile, so the reference
                        # check would refuse it
                        explicit = tag_map.get('%s %s' % (cls, path))
                        m = explicit or he.ModifierDatabase._port_tag(
                            '%s %s' % (cls, path), dpath, dfolder, dbase, wpath, ptags,
                            port.get('fp_animations'))
                        if m is None:
                            return None, 'no %s counterpart for %s' % (weapon, path)
                        mc, _s, mp = m.partition(' ')
                        # an explicit map may name several tags ('jpt! a & b': the Halo 1
                        # Spartan Laser's damage is its beam's direct hit AND its splash)
                        if not all(check.ok(mc, x.strip(), exists_only=bool(explicit))
                                   for x in mp.split(' & ')):
                            return None, '%s %s does not exist in %s' % (mc, mp, game)
                        mapped.append(m)
                    # two donor parts mapped onto ONE port tag (Halo 2's strike + smash melee
                    # onto the Spike Rifle's own blade) are written once
                    mapped = list(dict.fromkeys(mapped))
                    # halo.json's form: the class once, on the first part
                    return ' & '.join([mapped[0]] + [x.partition(' ')[2] for x in mapped[1:]]), None

                tag, bad = map_tag(tag)
                if bad:
                    report.append((game, name, 'SKIPPED', bad))
                    continue
                dtargets = _resolve(dcard.get('targets'), game, db.games) or []
                new_targets = []
                for t in dtargets:
                    if not isinstance(t, dict) or not he.target_applies(t, game):
                        continue
                    t = {k: (_resolve(v, game, db.games) if isinstance(v, dict) and k != 'set' else v)
                         for k, v in t.items() if k not in ('games', 'skip_games')}
                    if isinstance(t.get('tag'), str) and t['tag'].strip():
                        # A row that redirects its write names a DONOR tag too (Firing
                        # Noise sets the projectile's Impact / Detonation Noise): it is
                        # mapped like the card's. Copied as it was, the port's card set
                        # the donor's projectile -- the Halo 2 Spartan Laser quietened
                        # the Rocket Launcher's rocket (review U5 WP1). A row that
                        # cannot be mapped takes the whole card with it: a card that
                        # writes another weapon's tag is worse than no card.
                        t['tag'], bad = map_tag(t['tag'])
                        if bad:
                            bad = 'row [%s]: %s' % (t.get('field'), bad)
                            break
                    t['games'] = list(targets_games)
                    # catalog 'trigger_index': a port whose triggers are one gun (the Halo 1
                    # Grenade Launcher's tap and charged release) gets its Triggers cards on
                    # every trigger, as its balance rows are (user, 2026-10-12)
                    if (port.get('trigger_index') is not None and t.get('index') is None
                            and t.get('block') in ('Triggers', 'Barrels')):
                        t['index'] = port['trigger_index']
                    new_targets.append(t)
                if bad:
                    report.append((game, name, 'SKIPPED', bad))
                    continue
                if not new_targets:
                    continue
                dead = check.dead_by_value(db, tag, new_targets)
                if dead:
                    report.append((game, name, 'SKIPPED', 'dead by value on the port: ' + dead))
                    continue
                if name == 'Zoom':
                    # the inverse ladder says whether the weapon zooms innately
                    # (weapon_has_zoom, which gates Zoom Time): the PORT's zoom, never the
                    # donor's (the Halo 1 Brute Shot has none, its Rocket Launcher does)
                    z = check.zoom(wpath)
                    if z is None:
                        report.append((game, name, 'WARN', 'port zoom unreadable: donor ladder kept'))
                    else:
                        lad = zoom_ladders(*z)
                        for t in new_targets:
                            if t.get('field') in ('Magnification Levels', 'Magnification Range',
                                                  'Magnification Range Max'):
                                t.pop('inverse_steps', None)
                                if lad:
                                    t['inverse_steps'] = lad[t['field']]
                        report.append((game, name, 'ZOOM', '%d stage(s) from %g' % z))
                if card is None:                                  # donor-only card
                    card = {k: copy.deepcopy(v) for k, v in dcard.items()
                            if k not in ('game', 'tag', 'targets', 'skip_games')}
                    card['game'] = [game]
                    card['tag'] = {game: tag}
                    card['targets'] = new_targets
                    port_cards[name] = card
                    report.append((game, name, 'NEW', tag))
                else:                                             # extend the port's card
                    old_games = card.get('game') or []
                    # a single game may be written as a plain string ("Halo 3"): list()
                    # would split it into letters (Spike Rifle, 2026-10-08)
                    old_games = [old_games] if isinstance(old_games, str) else list(old_games)
                    if isinstance(card.get('tag'), str):
                        card['tag'] = {g: card['tag'] for g in old_games} or {'default': card['tag']}
                    card['tag'][game] = tag
                    if isinstance(card.get('targets'), list):
                        for t in card['targets']:
                            if isinstance(t, dict) and 'games' not in t:
                                # keep them where they were -- and target 'games' are matched
                                # LITERALLY, so a game that INHERITS (ODST from Halo 3) has to
                                # be named or it silently loses the target
                                pinned = list(old_games)
                                for base, kids in INHERITS.items():
                                    if base in pinned:
                                        pinned += [k for k in kids if k not in pinned]
                                t['games'] = pinned
                        # A target the card ALREADY applies in this game (the derived
                        # Rounds Total Maximum pinned to Halo 2 + Halo 4) is not added
                        # twice. Compared by what the row WRITES, not by the whole row:
                        # a twin that differs in a step, a bound or a direction key is
                        # still a second write of the same field, and every pick would
                        # count twice -- the SAW's and the Focus Rifle's 'Projectile
                        # Lead Time' carried such twins (review U5 D8; now reported by
                        # validate_halo_json rule 11). An unknown key keeps two rows
                        # apart: the mistake a rule can catch, not a row lost in silence.
                        bare = lambda t: json.dumps({k: v for k, v in t.items()
                                                     if k not in ROW_VALUE_KEYS},
                                                    sort_keys=True, default=str)
                        have = {bare(t) for t in card['targets']
                                if isinstance(t, dict) and game in (t.get('games') or ())}
                        kept = [t for t in new_targets if bare(t) in have]
                        card['targets'] += [t for t in new_targets if bare(t) not in have]
                        if kept:
                            report.append((game, name, 'KEPT',
                                           "%d row(s) the card's own rows already write here: %s"
                                           % (len(kept), ', '.join(str(t.get('field')) for t in kept))))
                    else:
                        card.setdefault('targets', {})[game] = new_targets
                    card['game'] = old_games + [game]
                    report.append((game, name, 'EXTENDED', tag))
    return port_cards, report


ZOOM_FIELDS = ('Magnification Levels', 'Magnification Range', 'Magnification Range Max')


def refresh_zoom(weapon):
    """Re-set the inverse ladders on the port's EXISTING Zoom card, per game, from the
    port's own zoom (plan() never overwrites a card; this is the one rewrite it allows).
    Only targets pinned to that game ('games') are touched."""
    import halo_enhancer as he
    import weapon_ports
    db = he.ModifierDatabase(HALO_JSON)
    raw = json.load(open(HALO_JSON, encoding='utf-8'))
    cards = copy.deepcopy(raw[SECTION[0]][SECTION[1]].get(weapon) or {})
    zoom, report = cards.get('Zoom'), []
    if not isinstance(zoom, dict) or not isinstance(zoom.get('targets'), list):
        return cards, [('-', 'Zoom', 'SKIPPED', 'no Zoom card with a target list')]
    for game, ports in sorted(weapon_ports.load_catalog().items()):
        port = next((p for p in ports or () if p.get('weapon') == weapon), None)
        if not port or game in sum(INHERITS.values(), []) or game not in _games(zoom):
            continue
        wpath = weapon_ports.weap_path(port)
        z = Checker(db, game, weapon, wpath).zoom(wpath)
        if z is None:
            report.append((game, 'Zoom', 'WARN', 'port zoom unreadable: left as it is'))
            continue
        lad = zoom_ladders(*z)
        for t in zoom['targets']:
            if t.get('field') in ZOOM_FIELDS and game in (t.get('games') or ()):
                old = t.pop('inverse_steps', None)
                if lad:
                    t['inverse_steps'] = lad[t['field']]
                if old != t.get('inverse_steps'):
                    report.append((game, 'Zoom', 'LADDER', '%s %s -> %s' % (
                        t['field'], json.dumps(old), json.dumps(t.get('inverse_steps')))))
        report.append((game, 'Zoom', 'ZOOM', '%d stage(s) from %g' % z))
    return cards, report


# ---------------------------------------------------------------- house-style writer
def _inline(v):
    if isinstance(v, dict):
        return '{ ' + ', '.join('%s: %s' % (json.dumps(k), _inline(x)) for k, x in v.items()) + ' }'
    if isinstance(v, list):
        return '[' + ', '.join(_inline(x) for x in v) + ']'
    return json.dumps(v, ensure_ascii=False)


def _card_text(name, card, ind):
    t = '\t' * ind
    lines = ['%s%s: {' % (t, json.dumps(name, ensure_ascii=False))]
    keys = list(card)
    for i, k in enumerate(keys):
        v = card[k]
        end = ',' if i < len(keys) - 1 else ''
        if k == 'targets' and isinstance(v, list):
            lines.append('%s\t"targets": [' % t)
            for j, x in enumerate(v):
                lines.append('%s\t\t%s%s' % (t, _inline(x), ',' if j < len(v) - 1 else ''))
            lines.append('%s\t]%s' % (t, end))
        elif k == 'targets' and isinstance(v, dict):
            lines.append('%s\t"targets": {' % t)
            gk = list(v)
            for j, g in enumerate(gk):
                lines.append('%s\t\t%s: [' % (t, json.dumps(g)))
                for jj, x in enumerate(v[g]):
                    lines.append('%s\t\t\t%s%s' % (t, _inline(x), ',' if jj < len(v[g]) - 1 else ''))
                lines.append('%s\t\t]%s' % (t, ',' if j < len(gk) - 1 else ''))
            lines.append('%s\t}%s' % (t, end))
        else:
            lines.append('%s\t%s: %s%s' % (t, json.dumps(k), _inline(v), end))
    lines.append('%s}' % t)
    return lines


def write_block(text, weapon, cards):
    """Replace the weapon's block inside the Specific Weapon Modifier section."""
    nl = '\r\n' if '\r\n' in text else '\n'
    head = '\t\t\t%s: {' % json.dumps(weapon)
    sec = text.index('"%s"' % SECTION[1])
    a = text.index(head, sec)
    depth, i = 0, a + len(head) - 1
    while True:
        c = text[i]
        if c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == '\\' else 1
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                break
        i += 1
    body = [head]
    names = list(cards)
    for k, n in enumerate(names):
        lines = _card_text(n, cards[n], 4)
        if k < len(names) - 1:
            lines[-1] += ','
        body += lines
    body.append('\t\t\t}')
    return text[:a] + nl.join(body) + text[i + 1:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--weapon', required=True)
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--only', help='comma-separated card names: derive just these')
    ap.add_argument('--game', help='derive for this game only')
    ap.add_argument('--refresh-zoom', action='store_true',
                    help="re-set the existing Zoom card's ladders from the port's own zoom")
    ap.add_argument('--file', default=HALO_JSON, help='halo.json to rewrite (default: the live one)')
    a = ap.parse_args()
    if a.refresh_zoom:
        cards, report = refresh_zoom(a.weapon)
    else:
        cards, report = plan(a.weapon, [c.strip() for c in a.only.split(',')] if a.only else None, a.game)
    for game, name, what, info in report:
        print('%-12s %-26s %-8s %s' % (game, name, what, info))
    if a.write:
        text = open(a.file, encoding='utf-8', newline='').read()
        new = write_block(text, a.weapon, cards)
        json.loads(new)                                   # still valid JSON
        open(a.file, 'w', encoding='utf-8', newline='').write(new)
        print('written', a.file)


if __name__ == '__main__':
    main()
