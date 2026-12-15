r"""species_census.py -- Phase 0 of INCURSION_ALL_GAMES.md (read-only).

For one game (or all five later games), read every campaign level's patcher BASELINE and
report what decides the Incursion work:

  * the kit roster: every .character under the Editing Kit's objects\characters
    (stimuli variants left out), grouped by species folder;
  * per level: the character palette (size, every entry, its species, its biped team, its
    Major Character), how many actors each character fields (placed squads, Normal; the
    Legendary-only extra apart; ODST / Reach shared cells x their users), enemy / ally /
    boss, the characters the cache carries outside the palette;
  * who the level allies with the player (compiled ai_allegiance);
  * residency (Halo 3 / ODST / Reach / Halo 4): in how many scenario zone sets the
    character AND its biped are resident -- zone set k counts Scenario[k], Global and the
    Designer pools its designer-zone mask switches on -- and which designer zones list it
    (scnr Designer Zones > Characters; `dz_enhancer` named);
  * the game matrix: species x level, F fielded / P in the palette, unfielded / C in the
    cache only / . absent.

Nothing is written to any map. Output: sprint_toolkit/reports/species_census_<game>.md
and .json.

    python sprint_toolkit/species_census.py --game "Halo 2"
    python sprint_toolkit/species_census.py --all
    python sprint_toolkit/species_census.py --game "Halo 3: ODST" --maps sc100,l300
"""
import argparse
import json
import os
import struct
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.dirname(HERE)
for p in (HERE, TOOL):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import halo_patch as HP       # noqa: E402
import map_vault as V         # noqa: E402
import enemy_count as ec      # noqa: E402

BS = chr(92)
KITS = r'F:\SteamLibrary\steamapps\common'
KIT = {'Halo 2': 'H2EK', 'Halo 3': 'H3EK', 'Halo 3: ODST': 'H3ODSTEK',
       'Halo Reach': 'HREK', 'Halo 4': 'H4EK'}
GAMES = ('Halo 2', 'Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4')
REPORTS = os.path.join(HERE, 'reports')

# per game: char Major Character (offset, ident at +k), scnr zone sets (block, element,
# loaded-designer-zone mask), scnr designer zones (block, element, Characters block)
CHAR_MAJOR = {'Halo 2': (0x24, 4)}
CHAR_MAJOR_DEFAULT = (0x44, 0xC)
ZONES = {
    'Halo 3': ((0x58, 0x28, 0x10), (0x6E4, 0xBC, 0xA4)),
    'Halo 3: ODST': ((0x74, 0x28, 0x10), (0x724, 0xC8, 0xB0)),
    'Halo Reach': ((0xAC, 0x13C, 0x11C), (0x740, 0xBC, 0xA4)),
    'Halo 4': ((0x100, 0x1A0, None), (0x778, 0xF4, 0xB8)),
}


def slug(game):
    return game.lower().replace(':', '').replace(' ', '_')


# ----------------------------------------------------------------------------- kit roster
def kit_roster(game):
    root = os.path.join(KITS, KIT[game], 'tags', 'objects', 'characters')
    out = {}
    for d, _dirs, files in os.walk(root):
        if BS + 'stimuli' in d or '/stimuli' in d:
            continue
        for f in files:
            if f.endswith('.character'):
                rel = os.path.relpath(os.path.join(d, f), root)[:-len('.character')]
                sp = rel.split(os.sep)[0]
                sp = sp[6:] if sp.startswith('storm_') else sp
                out.setdefault(sp, []).append(rel.replace(os.sep, BS))
    return {k: sorted(v) for k, v in sorted(out.items())}


# ----------------------------------------------------------------------------- one level
def _block(m, base, off, es):
    n = max(0, m.i32(base + off))
    b = HP._block_base(m, base + off) if n else None
    return [b + i * es for i in range(n)] if b else []


def _sid(m, s):
    try:
        return m.resolve_stringid(s)
    except Exception:
        return None


def _name(m, ident):
    if ident in (None, 0xFFFFFFFF):
        return None
    try:
        return HP._tag_name_by_id(m, ident)
    except Exception:
        return None


def _teams(game):
    if game in ('Halo Reach', 'Halo 4'):
        return ec.CELL_LAYOUT[game]['teams']
    return ec.TEAM_NAMES


def _team_name(game, t):
    names = _teams(game)
    return names[t] if t is not None and 0 <= t < len(names) else (None if t is None else str(t))


def _friends(m, game):
    """Teams the level allies with the player (compiled ai_allegiance; Halo 4: hsdt)."""
    if game == 'Halo 2':
        return ec.h2_friend_teams(m)
    t = None if game == 'Halo 4' else ec._tree(m, game)
    refs = ec.h3_script_refs(m, t, game)
    tn = _teams(game)
    names_of = {tn[k]: k for k in range(len(tn))}
    removed = {b for a, b in refs['removed'] if a == 'player'} | \
              {a for a, b in refs['removed'] if b == 'player'}
    allied = ({b for a, b in refs['allied'] if a == 'player'} |
              {a for a, b in refs['allied'] if b == 'player'}) - removed
    return {ec.TEAM_PLAYER} | {names_of[n] for n in allied if n in names_of}


def _palette(m, game):
    s = HP._scnr_base(m)
    if game == 'Halo 2':
        byidx = {x['index']: x for x in m.tags}
        out = []
        for el in m.follow_all(s, [ec.H2_PALETTE], [ec.H2_PAL_SZ], 'all'):
            ident = m.u32(el + ec.H2_PAL_ID)
            tag = byidx.get(ident & 0xFFFF) if ident != 0xFFFFFFFF else None
            out.append((tag['name'] if tag else None, ec._char_team(m, byidx, tag)))
        return out
    off = ec.H3_PALETTE if game == 'Halo 3' else ec.CELL_LAYOUT[game]['palette']
    team_at = ec.H3_BIPD_TEAM if game == 'Halo 3' else ec.CELL_LAYOUT[game]['team']
    out = []
    for el in m.follow_all(s, [off], [ec.H3_PAL_SZ], 'all'):
        nm = _name(m, m.u32(el + ec.H3_PAL_ID))
        out.append((nm, ec._h3_char_team(m, nm, team_at=team_at)))
    return out


def _char_tags(m):
    return {t.get('name'): t for t in m.tags
            if isinstance(t, dict) and t.get('class') == 'char' and t.get('name')}


def _major(m, game, tag):
    off, k = CHAR_MAJOR.get(game, CHAR_MAJOR_DEFAULT)
    b = tag.get('base')
    if b is None:
        return None
    ident = m.u32(b + off + k)
    if ident == 0xFFFFFFFF:
        return None
    if game == 'Halo 2':
        byidx = {x['index']: x for x in m.tags}
        t = byidx.get(ident & 0xFFFF)
        return t['name'] if t else None
    return _name(m, ident)


def _unit(m, game, tag):
    off, k = (ec.H2_CHAR_UNIT, 4) if game == 'Halo 2' else (ec.H3_CHAR_UNIT, 0xC)
    b = tag.get('base')
    if b is None:
        return None
    ident = m.u32(b + off + k)
    if ident == 0xFFFFFFFF:
        return None
    if game == 'Halo 2':
        byidx = {x['index']: x for x in m.tags}
        t = byidx.get(ident & 0xFFFF)
        return t['name'] if t else None
    return _name(m, ident)


class Residency:
    """Zone-set residency of a tag (Halo 3 / ODST / Reach / Halo 4)."""

    def __init__(self, m, game):
        self.m, self.game = m, game
        self.err = None
        self.sets_live = []           # per scenario zone set: set of live pool labels
        self.dz_names, self.dz_chars = [], []
        s = HP._scnr_base(m)
        (zo, ze, mask_at), (do, de, dchars) = ZONES[game]
        zsets = _block(m, s, zo, ze)
        dzs = _block(m, s, do, de)
        if game == 'Halo 4':
            try:
                k = HP.h4_designer_zone(m)
                self.dz_enh = k.get('index') if isinstance(k, dict) else k
            except Exception:
                self.dz_enh = None
            self.dz_names = ['dz%d' % i for i in range(len(dzs))]
        else:
            self.dz_names = [_sid(m, m.u32(e)) or 'dz%d' % i for i, e in enumerate(dzs)]
            self.dz_enh = self.dz_names.index('dz_enhancer') if 'dz_enhancer' in self.dz_names else None
        self.dz_chars = [[struct.unpack_from('<h', m.data, x)[0]
                          for x in _block(m, e, dchars, 2)] for e in dzs]
        try:
            if game == 'Halo 4':
                import h4_pools as hp4
                self.zb = hp4.zone_base(m)
                self.pool_sets = hp4.zone_sets(m, self.zb)
                self.sets_live = [hp4.start_sets(m, k) for k in range(len(zsets))]
                self._hits = lambda ti: {lab for lab, _o in hp4.tag_sets(m, self.pool_sets, ti)}
            else:
                import reach_pools as rp
                rp.bind(m, game)
                self.zb = rp.zone_base(m)
                self.pool_sets = rp.zone_sets(m, self.zb)
                for k, e in enumerate(zsets):
                    mask = m.u32(e + mask_at)
                    self.sets_live.append({'Scenario[%d]' % k} | {
                        'Designer[%d]' % d for d in range(32) if mask >> d & 1})
                self._hits = lambda ti: set(rp.resident_in(m, self.pool_sets, ti))
        except BaseException as ex:          # SystemExit from a missing zone tag too
            self.err = '%s: %s' % (type(ex).__name__, ex)
        self.index = {(t.get('class'), t.get('name')): t.get('index') for t in m.tags
                      if isinstance(t, dict)}

    def sets_of(self, cls, name):
        """Indices of the scenario zone sets where tag (cls, name) is resident."""
        if self.err or not name:
            return None
        ti = self.index.get((cls, name))
        if ti is None:
            return set()
        hits = self._hits(ti)
        if any(h.startswith('Global') for h in hits):
            return set(range(len(self.sets_live)))
        return {k for k, live in enumerate(self.sets_live) if hits & live}


def _resolve(game, lvl):
    """map_vault.resolve, else the SHORTEST `<key>_*.map` (test maps such as
    010_jungle_armed_test.map sit beside 010_jungle.map)."""
    live = V.resolve(game, lvl)
    if live:
        return live
    d = V.map_dir(game)
    hits = sorted((f for f in os.listdir(d) if f.lower().startswith(lvl.lower() + '_')
                   and f.lower().endswith('.map')), key=len) if os.path.isdir(d) else []
    return os.path.join(d, hits[0]) if hits else None


def level(game, lvl):
    live = _resolve(game, lvl)
    if not live:
        return {'level': lvl, 'error': 'map not found'}
    path = V.pristine_source(game, live)
    m = HP.open_map(path, game, readonly=True)
    out = {'level': lvl, 'map': path, 'bytes': os.path.getsize(path),
           'baseline': path != live}
    pal = _palette(m, game)
    tags = _char_tags(m)
    friends = _friends(m, game)
    out['friends'] = sorted(_team_name(game, t) or '?' for t in friends)
    # fielded actors per character (placed squads; a mixed squad counts for each)
    field = {}
    for r in ec.squads(m, game) or []:
        if not r.get('placed', True):
            continue
        mult = r.get('mult', 1)
        for c in r['chars']:
            f = field.setdefault(c, {'normal': 0, 'legend_only': 0, 'enemy': 0, 'ally': 0,
                                     'boss': 0, 'vehicle': 0, 'bound': 0, 'squads': 0})
            f['normal'] += max(0, r.get('normal') or 0) * mult
            f['legend_only'] += max(0, r.get('insane') or 0) * mult \
                if game != 'Halo 2' else 0
            f['squads'] += 1
            for k in ('enemy', 'ally', 'boss', 'vehicle', 'bound'):
                f[k] += bool(r.get(k))
            if game == 'Halo 2':
                f['legend'] = f.get('legend', 0) + max(0, r.get('insane') or 0)
    res = Residency(m, game) if game in ZONES else None
    if res is not None:
        out['zone_sets'] = len(res.sets_live)
        out['designer_zones'] = len(res.dz_names)
        out['dz_enhancer'] = res.dz_enh
        if res.err:
            out['residency_error'] = res.err
    rows = []
    for i, (nm, team) in enumerate(pal):
        tag = tags.get(nm) or {}
        unit = _unit(m, game, tag) if tag else None
        row = {'i': i, 'char': nm, 'species': ec.species(nm) if nm else None,
               'team': _team_name(game, team), 'major': _major(m, game, tag) if tag else None,
               'unit': unit, 'field': field.get(nm)}
        if res is not None and nm:
            cs, bs = res.sets_of('char', nm), res.sets_of('bipd', unit)
            if cs is not None:
                both = cs & bs if bs is not None else cs
                row['resident_sets'] = len(both)
                row['resident_set0'] = 0 in both
            row['dz'] = [res.dz_names[d] for d, lst in enumerate(res.dz_chars) if i in lst]
        rows.append(row)
    out['palette'] = rows
    inpal = {r['char'] for r in rows}
    out['cache_only'] = sorted(n for n in tags if n not in inpal)
    out['majors'] = {n: _major(m, game, t) for n, t in sorted(tags.items())
                     if _major(m, game, t)}
    return out


# ----------------------------------------------------------------------------- report
def run(game, maps=None):
    lv = []
    for k in (maps or V.maps_for(game)):
        try:
            lv.append(level(game, k))
        except Exception as ex:
            lv.append({'level': k, 'error': '%s: %s' % (type(ex).__name__, ex),
                       'trace': traceback.format_exc()})
        print('  %s: %s' % (k, lv[-1].get('error') or '%d palette entries'
                            % len(lv[-1]['palette'])), flush=True)
    return {'game': game, 'kit': kit_roster(game), 'levels': lv}


def _skip(sp):
    return sp in ('null',) or sp.startswith('generic') or any(
        w in sp for w in ('cinematic', 'heads', 'faces', '.render'))


def markdown(doc):
    g = doc['game']
    L = [('# Species census: %s' % g), '',
         'Read-only (`species_census.py`), from the patcher baselines. Plan: '
         '`INCURSION_ALL_GAMES.md` phase 0.', '']
    levels = [x for x in doc['levels'] if not x.get('error')]
    for x in doc['levels']:
        if x.get('error'):
            L += ['**%s: ERROR** %s' % (x['level'], x['error']), '']
    # matrix
    species = set(doc['kit'])
    for x in levels:
        species |= {r['species'] for r in x['palette'] if r['species']}
        species |= {ec.species(n) for n in x['cache_only']}
    species = sorted(s for s in species if s and not _skip(s))
    L += ['## Species x level', '',
          'F fielded (actors on Normal) / P palette, unfielded / C in the cache only / . absent', '',
          '| species | kit | ' + ' | '.join(x['level'] for x in levels) + ' |',
          '|---|---|' + '---|' * len(levels)]
    for sp in species:
        cells = []
        for x in levels:
            pr = [r for r in x['palette'] if r['species'] == sp]
            n = sum((r['field'] or {}).get('normal', 0) for r in pr)
            if pr and any(r['field'] for r in pr):
                cells.append('F%d' % n)
            elif pr:
                cells.append('P')
            elif any(ec.species(c) == sp for c in x['cache_only']):
                cells.append('C')
            else:
                cells.append('.')
        L.append('| %s | %d | %s |' % (sp, len(doc['kit'].get(sp, [])), ' | '.join(cells)))
    L.append('')
    # never fielded anywhere
    # fielded, or reached by promotion (Major Character of a fielded one, followed on)
    fielded = set()
    for x in levels:
        todo = [r['char'] for r in x['palette'] if r['field'] and r['char']]
        while todo:
            c = todo.pop()
            if c not in fielded:
                fielded.add(c)
                if x['majors'].get(c):
                    todo.append(x['majors'][c])
    L += ['## Kit characters no level fields (nor promotes into)', '']
    for sp, chars in doc['kit'].items():
        if _skip(sp):
            continue
        miss = [c for c in chars if not any(f and f.lower().endswith(c.lower().replace(BS, BS))
                                             for f in fielded)]
        if miss:
            L.append('- **%s**: %s' % (sp, ', '.join(c.rsplit(BS, 1)[-1] for c in miss)))
    L.append('')
    # per level
    for x in levels:
        L += ['## %s' % x['level'], '',
              '- map %s, %.1f MB%s' % (os.path.basename(x['map']), x['bytes'] / 1048576.0,
                                       '' if x['baseline'] else ' (LIVE map: no baseline)'),
              '- character palette: %d entries' % len(x['palette']),
              '- allied with the player: %s' % ', '.join(x['friends'])]
        if 'zone_sets' in x:
            L.append('- zone sets %d, designer zones %d, dz_enhancer %s%s' % (
                x['zone_sets'], x['designer_zones'],
                'index %s' % x['dz_enhancer'] if x['dz_enhancer'] is not None else 'NONE',
                ('; residency unreadable: ' + x['residency_error']) if x.get('residency_error') else ''))
        L += ['', '| # | character | team | Normal | Legendary%s | side |' % (' (all)' if g == 'Halo 2' else ' (extra)') + ' resident sets | designer zones | major |',
              '|---|---|---|---|---|---|---|---|---|']
        for r in x['palette']:
            f = r['field'] or {}
            side = '/'.join(k for k in ('enemy', 'ally', 'boss', 'vehicle', 'bound') if f.get(k)) or '-'
            rs = r.get('resident_sets')
            L.append('| %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                r['i'], (r['char'] or '-').replace('objects' + BS + 'characters' + BS, ''),
                r['team'] or '-', f.get('normal', '') if f else '',
                (f.get('legend', f.get('legend_only', '')) or '') if f else '', side,
                '' if rs is None else '%d/%d%s' % (rs, x.get('zone_sets', 0),
                                                   '' if r.get('resident_set0') else ' (not in set 0)'),
                ', '.join(r.get('dz') or []) or ('-' if 'dz' in r else ''),
                (r['major'] or '').rsplit(BS, 1)[-1]))
        if x['cache_only']:
            L += ['', 'In the cache, not in the palette: ' + ', '.join(
                c.rsplit(BS, 1)[-1] for c in x['cache_only'])]
        L.append('')
    return '\n'.join(L) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--game')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--maps', help='comma list of halo.json level keys')
    a = ap.parse_args(argv)
    games = GAMES if a.all else [a.game]
    if not games or games == [None]:
        ap.error('--game or --all')
    os.makedirs(REPORTS, exist_ok=True)
    for g in games:
        print('== %s' % g, flush=True)
        doc = run(g, a.maps.split(',') if a.maps else None)
        base = os.path.join(REPORTS, 'species_census_%s' % slug(g))
        with open(base + '.json', 'w', encoding='utf-8') as f:
            json.dump(doc, f, indent=1, default=sorted)
        with open(base + '.md', 'w', encoding='utf-8') as f:
            f.write(markdown(doc))
        print('wrote', base + '.md', flush=True)


if __name__ == '__main__':
    main()
