r"""Archive the pristine campaign maps out of the game folders, per game.

Why: a modded install accumulates copies. One ODST level was costing ~1.9 GB across
five files, and the maps themselves are 3.4 GB per game before any rebuild. The vault
consolidates the ORIGINALS into one archive per game and gets them out of the loop, so
each map folder holds only what the game and the patcher actually need.

Compression is worth measuring rather than assuming, because it varies enormously:

    Halo 1 vanilla (b30)      196 MB   ->  21%   (stored uncompressed in the map)
    ODST vanilla (sc150)      225 MB   ->  89%   (raw pages already deflated)
    ODST rebuilt (sc150)      407 MB   ->  97%

So H1 deflates ~5x and H3/ODST barely move. `--pack` picks per game accordingly: the
win for H3/ODST is consolidation, not size.

THE SAFETY PROBLEM, and why nothing is packed without being asked twice.
A modified map archived as if it were pristine is the one unrecoverable mistake here --
the archive would then be the "original" everything else restores from. This tool
cannot tell a modified map from a stock one by inspection alone, so it does not try:

  * `--survey` is READ-ONLY and reports everything that bears on the question: size,
    mtime, whether a `.shipped` original was preserved, and whether the map looks
    REBUILT (an Editing Kit build has an EMPTY `play` tag, which is a structural
    marker, not a guess).
  * `--pack` takes its bytes from `<map>.shipped` by default -- that file is the
    preserved original by construction. A map with no `.shipped` is SKIPPED unless
    `--from map` is given explicitly, and then only with `--yes`.

The map list comes from halo.json `Missions[game]`, so the vault can never drift from
what the patcher actually touches.

    python map_vault.py --survey "Halo 3: ODST"
    python map_vault.py --pack "Halo 1" --yes
    python map_vault.py --verify "Halo 1"
    python map_vault.py --unpack "Halo 1" [--only b30] [--to-shipped]
    python map_vault.py --move-baselines E:\HaloBaselines [--games "Halo Reach"] --yes
"""
import argparse
import hashlib
import io
import json
import os
import shutil
import sys
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import halo_patch as HP                                          # noqa: E402

ROOT = (r"C:\Program Files (x86)\Steam\steamapps\common"
        r"\Halo The Master Chief Collection")
TOOL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT = os.path.join(TOOL, 'vault')
HALO_JSON = os.path.join(TOOL, 'halo.json')

# Same mapping the enhancer uses (CONFIG['map_game_folder']).
MAP_FOLDER = {'Halo 1': 'halo1/maps',
              'Halo 2': 'halo2/h2_maps_win64_dx11',
              'Halo 3': 'halo3/maps',
              'Halo 3: ODST': 'halo3odst/maps',
              'Halo Reach': 'haloreach/maps',
              'Halo 4': 'halo4/maps'}
# Deflate only where it pays. Measured on this install; see the module docstring.
# Reach's maps are third-gen-style already-compressed caches like Halo 3's, so it
# gets ZIP_STORED for the same reason.
COMPRESS = {'Halo 1': zipfile.ZIP_DEFLATED, 'Halo 2': zipfile.ZIP_DEFLATED,
            'Halo 3': zipfile.ZIP_STORED, 'Halo 3: ODST': zipfile.ZIP_STORED,
            'Halo Reach': zipfile.ZIP_STORED,
            'Halo 4': zipfile.ZIP_STORED}
MANIFEST = '_manifest.json'


def maps_for(game):
    """Campaign map basenames from halo.json -- the patcher's own list."""
    with open(HALO_JSON, encoding='utf-8') as f:
        missions = json.load(f)['Missions']
    if game not in missions:
        raise SystemExit('no Missions entry for %r (have: %s)'
                         % (game, ', '.join(missions)))
    return sorted(missions[game])


def baseline_root():
    """The enhancer's configured Baselines folder, or '' for the sibling .bak.

    Read straight out of settings.json rather than by importing halo_enhancer, which
    would drag in Qt for one string. Every toolkit tool that needs a pristine map
    should come through here, so there is exactly one answer per install.
    """
    p = os.path.join(TOOL, 'settings.json')
    if not os.path.exists(p):
        return ''
    try:
        with io.open(p, encoding='utf-8') as f:
            doc = json.load(f)
    except Exception as ex:
        # A missing file means "never configured"; an UNREADABLE one means we do not
        # know. Returning '' here made every toolkit writer put its baseline beside the
        # map while the patcher, once the file was repaired, read it from the Baselines
        # folder -- two stores disagreeing, silently. A CLI tool can stop and say so;
        # nothing in the GUI or halo_patch calls this.
        raise SystemExit('settings.json could not be read (%s) -- refusing to guess '
                         'where the baselines live. Fix it, or restore '
                         'settings.json.unreadable if the enhancer kept one.' % ex)
    return (doc.get('baseline_root') if isinstance(doc, dict) else None) or ''


def baseline_for(game, map_path):
    """Where this map's patcher baseline lives -- the bytes apply_run rebuilds from.

    ONLY maps that sit in the game's own map folder are redirected to the baseline
    root. The root mirrors the game folders, so a map somewhere else -- an Editing Kit
    build output, a scratch copy -- has no place in it, and mapping one there by
    basename would collide with the deployed map of the same name. Those keep the
    sibling `.bak` they have always had. sprint_tune is the caller that proves it:
    batch_build hands it a map in the kit's own maps folder, not in halo1/maps.
    """
    d = os.path.normcase(os.path.abspath(os.path.dirname(str(map_path))))
    home = os.path.normcase(os.path.abspath(map_dir(game))) if game in MAP_FOLDER else None
    if home is None or d != home:
        return str(map_path) + '.bak'
    return HP.baseline_path(str(map_path), baseline_root(), MAP_FOLDER[game])


def pristine_source(game, map_path):
    """The map to READ vanilla values from: the baseline if there is one, else the map.

    The whole toolkit used to spell this `<map>.bak` inline. That name stops resolving
    the moment the baseline store moves off the game folder, and every one of those
    callers had "else the live map" as its fallback -- so they would quietly start
    reading the PATCHED map and reporting its values as vanilla. Going through here
    keeps them pointed at wherever the baseline actually is.
    """
    cand = baseline_for(game, map_path)
    return cand if os.path.exists(cand) else str(map_path)


def set_root(path):
    """Point the tool at the MCC install the enhancer patches. ROOT is the default Steam
    folder, and nothing set it from the enhancer's own MCC folder: with MCC installed
    elsewhere 'Delete .bak maps' answered "no .bak maps in C:\\..." while the backups lay
    in the folder the patcher uses (or listed an old install left on C:), and the archive
    and restore buttons looked there too (review R2b, C2). An empty `path` changes
    nothing. Returns the root in force."""
    global ROOT
    if path:
        ROOT = os.path.abspath(str(path))
    return ROOT


def map_dir(game):
    return os.path.join(ROOT, MAP_FOLDER[game].replace('/', os.sep))


def resolve(game, name):
    """The map file for a halo.json key, or None when it is not there. Halo 2 and Halo 3
    name their files `03a_oldmombasa.map` where the key is just `03a`: the level's own
    fixed name, from the patcher's table (halo_patch.MISSION_MAP_FILES) -- one rule for
    "the map file of a mission" in the patcher and here.

    This used to fall back to a prefix match that answered only when exactly ONE file
    began with `<key>_`. With a test copy beside the map (`010_jungle_armed_test.map`)
    there are two, so Sierra 117 and Crow's Nest resolved to None on this install and
    the archive and 'Restore all .bak' passed them over; and with the map gone a lone
    test copy, or another level's file, came back as the mission (review R2c-val, V7)."""
    d = map_dir(game)
    exact = os.path.join(d, name + '.map')
    if os.path.exists(exact):
        return exact
    import halo_patch
    named = halo_patch.MISSION_MAP_FILES.get(str(name))
    if named and os.path.exists(os.path.join(d, named + '.map')):
        return os.path.join(d, named + '.map')
    return None


def expected(game, name):
    """Where the map file of a halo.json key SHOULD be, whether or not it is there: the
    level's own file name for Halo 2 and Halo 3 (halo_patch.MISSION_MAP_FILES), `<key>.map`
    everywhere else -- the path `resolve` answers while the file exists, and what
    halo_patch.default_map_path answers for a map that does not.

    For a map that is GONE (a Steam update deletes modded maps in place): its preserved
    copies are named after this path (`originals`), and the enhancer's 'Restore all .bak'
    puts the best of them back here (review N18). Never a match by the start of the name
    (review R2c-val, V7: that answered with a test copy or another level's file)."""
    import halo_patch
    named = halo_patch.MISSION_MAP_FILES.get(str(name))
    return os.path.join(map_dir(game), (named or str(name)) + '.map')


def originals(game, path, baseline_root=None):
    """Candidate pristine copies for a map, best first. `path` need not exist: the copies
    of a map that is gone are found all the same (`expected`).

    Conventions differ per game. H1/H3/ODST keep `<map>.bak` beside the map (and this
    toolkit adds `<map>.shipped`), while Halo 2 keeps a whole parallel directory,
    `h2_maps_win64_dx11_bak`, holding both `.map.bak` and `.map.vanilla.bak`.
    `.vanilla.bak` is the most explicit claim of all, so it wins.

    A configured `baseline_root` holds the patcher's baseline after `move_baselines`
    has walked it off the game folder. It is the same file under a different name, so
    it ranks exactly where the sibling `.bak` ranks -- behind `.vanilla.bak` and
    `.shipped`, both of which claim to be the SHIPPED map rather than merely the
    bytes the last patch was built from.
    """
    out = []
    for suffix in ('.vanilla.bak', '.shipped', '.bak'):
        cand = path + suffix
        if os.path.exists(cand):
            out.append((cand, suffix.lstrip('.')))
    if baseline_root and game in MAP_FOLDER:
        cand = HP.baseline_path(path, baseline_root, MAP_FOLDER[game])
        if cand != path + '.bak' and os.path.exists(cand):
            out.append((cand, 'bak'))
    d, base = os.path.split(path)
    alt = d + '_bak'
    if os.path.isdir(alt):
        for suffix in ('.vanilla.bak', '.bak'):
            cand = os.path.join(alt, base + suffix)
            if os.path.exists(cand):
                out.append((cand, os.path.basename(alt) + '/' + suffix.lstrip('.')))
    order = {'vanilla.bak': 0, 'shipped': 1, 'bak': 2}
    return sorted(out, key=lambda t: order.get(t[1].split('/')[-1], 9))


def bak_maps(game, root=None, folder=None):
    """Every backup MAP in a game's map folder, for the enhancer's 'Delete .bak maps'.

    A backup map is a file named `<anything>.map<...>.bak` -- `x.map.bak`,
    `x.map.vanilla.bak`, `x.map.presprint.bak` -- in the game's own map folder or, for
    Halo 2, its parallel `<folder>_bak`. `.shipped` / `.og` copies and the Baselines
    folder are not .bak maps and are never listed.

    Returns [(path, size, only)], sorted by path. `only` is '' for a spare file, else why
    it is not one:
      'patcher'  what the patcher would READ as the map's pristine copy
                 (halo_patch.existing_baseline): no copy in the Baselines folder `root`,
                 so deleting it makes the next patch take the LIVE map -- perhaps already
                 patched -- as pristine.
      'stock'    what restore and archive take as the shipped map (originals()), with no
                 equal copy outside this list: a lone .vanilla.bak, a file in Halo 2's
                 _bak folder. The patcher reads neither, so they counted as spare and
                 went without a warning (review R2b, C3). One of several is enough: the
                 first, by originals()' order, is the one kept.
    `folder` overrides the game's map folder (tests).
    """
    d = folder or map_dir(game)
    dirs = [d] + ([d + '_bak'] if game == 'Halo 2' else [])
    out = []
    for dd in dirs:
        if not os.path.isdir(dd):
            continue
        for fn in sorted(os.listdir(dd)):
            low = fn.lower()
            p = os.path.join(dd, fn)
            if not (low.endswith('.bak') and '.map' in low) or not os.path.isfile(p):
                continue
            only = ''
            if dd == d and low.endswith('.map.bak'):
                live = p[:-len('.bak')]
                try:
                    cur = HP.existing_baseline(live, root or None,
                                               MAP_FOLDER.get(game) if folder is None else None)
                except OSError:
                    cur = p          # Baselines drive missing: this IS the only copy now
                if cur is not None and _same(cur, p):
                    only = 'patcher'
            if not only and _only_stock(game, os.path.join(d, fn[:low.index('.map') + 4]), p,
                                        root if folder is None else None):
                only = 'stock'
            out.append((p, os.path.getsize(p), only))
    return out


def _same(a, b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def _only_stock(game, live, p, root):
    """Is backup `p` the one copy of `live`'s shipped map that must stay? It is the first
    candidate of originals(), and no candidate with an equal claim survives a deletion of
    every .bak map: a .shipped beside a .vanilla.bak, a Baselines copy beside a .bak."""
    cands = originals(game, live, root or None)
    if not cands or not _same(cands[0][0], p):
        return False

    def claims_shipped(kind):
        return kind.split('/')[-1] in ('vanilla.bak', 'shipped')
    dirs = [os.path.dirname(live), os.path.dirname(live) + '_bak']
    return not any(claims_shipped(k) == claims_shipped(cands[0][1])
                   and not (c.lower().endswith('.bak')
                            and any(_same(os.path.dirname(c), x) for x in dirs))
                   for c, k in cands[1:])


def delete_bak_maps(paths):
    """Delete the given files (from bak_maps). Returns (deleted, [(path, error)])."""
    done, failed = 0, []
    for p in paths:
        try:
            os.remove(p)
            done += 1
        except OSError as e:
            failed.append((p, str(e)))
    return done, failed


def sha256(path, cap=None):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
            if cap and f.tell() >= cap:
                break
    return h.hexdigest()


def looks_rebuilt(path, game):
    """True if this is an Editing Kit build rather than a shipped map.

    A standalone build inlines what a shipped map reaches for in shared.map /
    campaign.map, and leaves the `play` tag EMPTY. That is a structural fact about the
    file, so it separates rebuilds from originals without guessing. Only meaningful
    for the third-generation games; returns None when it cannot tell.
    """
    if game not in ('Halo 3', 'Halo 3: ODST'):
        return None
    try:
        m = HP.open_map(path, game)
        play = next((t for t in m.tags if t.get('class') == 'play'), None)
        return play is not None and not play.get('base')
    except Exception:
        return None


def survey(game, do_hash=False, echo=True):
    """Read-only. Report what is in the map folder and how confident we can be.

    Returns a row per map so a caller (the enhancer's GUI) can render it itself;
    `echo=False` silences the CLI printing."""
    def say(*a):
        if echo:
            print(*a)
    d = map_dir(game)
    say('%s  ->  %s' % (game, d))
    if not os.path.isdir(d):
        say('  (folder not found)')
        return []
    rows = []
    say('  %-8s %8s %-16s %-8s  %-22s %s'
          % ('map', 'MB', 'modified', 'rebuilt?', 'original kept as', 'verdict'))
    for name in maps_for(game):
        p = resolve(game, name)
        if not p:
            say('  %-8s %8s (absent)' % (name, '-'))
            continue
        size = os.path.getsize(p)
        mtime = time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(p)))
        rebuilt = looks_rebuilt(p, game)
        origs = originals(game, p)
        src = origs[0] if origs else None
        # An "original" that is itself a rebuild is not one. That is exactly this
        # install: odst_ek_build points .bak at the rebuilt map on purpose.
        src_rebuilt = looks_rebuilt(src[0], game) if src else None
        if src and not src_rebuilt:
            verdict = 'PACK from ' + src[1]
        elif src and src_rebuilt:
            verdict = 'its .bak IS a rebuild - no original here'
        elif rebuilt:
            verdict = 'REBUILT, no original kept'
        else:
            verdict = 'no original kept - confirm before packing'
        say('  %-8s %8.1f %-16s %-8s  %-22s %s'
              % (name, size / 1048576.0, mtime,
                 {True: 'yes', False: 'no', None: '?'}[rebuilt],
                 src[1] if src else '-', verdict))
        rows.append({'map': name, 'path': p, 'size': size, 'rebuilt': rebuilt,
                     'original': src[0] if src else None,
                     'source': src[1] if src else None, 'verdict': verdict,
                     'packable': bool(src and not src_rebuilt),
                     'sha256': sha256(p) if do_hash else None})
    return rows


def plan_pack(game, source='original', only=None):
    """Archive the pristine copy of each map. Refuses to guess.

    The source is whatever `originals()` found -- `.vanilla.bak`, `.shipped` or `.bak`,
    in that order of explicitness -- and a candidate that is itself an Editing Kit
    rebuild is rejected, because that is not an original. `--from map` overrides and
    trusts the live file, which is the only way to archive a map whose original was
    never kept, and it says so loudly.

    Entries are stored under the map's REAL filename, so Halo 2's `03a_oldmombasa.map`
    round-trips even though halo.json calls it `03a`.
    """
    names = [n for n in maps_for(game) if not only or n in only]
    picked, skipped = [], []
    for n in names:
        live = resolve(game, n)
        if not live:
            skipped.append((n, 'map not found'))
            continue
        arcname = os.path.basename(live)
        if source == 'map':
            picked.append((n, live, 'THE LIVE MAP', arcname))
            continue
        chosen = None
        for cand, why in originals(game, live):
            if looks_rebuilt(cand, game):
                skipped.append((n, '%s is a rebuild, not an original' % why))
                continue
            chosen = (cand, why)
            break
        if chosen:
            picked.append((n, chosen[0], chosen[1], arcname))
        else:
            skipped.append((n, 'no original kept'))
    return picked, skipped, len(names)


def archive_path(game, dest=None):
    return os.path.join(dest or VAULT,
                        game.replace(':', '').replace(' ', '_') + '.zip')


def pack(game, dest=None, source='original', only=None, yes=False, echo=True):
    """Write the archive. `dest` is the destination folder -- on a play machine the
    tool folder does not exist, and an archive on the same disk as the maps protects
    against nothing, so the caller chooses."""
    def say(*a):
        if echo:
            print(*a)
    picked, skipped, total_names = plan_pack(game, source, only)
    out = archive_path(game, dest)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    say('%s -> %s' % (game, out))
    for n, p_, why, _arc in picked:
        say('  will pack %-8s from %-24s %7.1f MB'
            % (n, why, os.path.getsize(p_) / 1048576.0))
    for n, why in skipped:
        say('  SKIP      %-8s %s' % (n, why))
    if not picked:
        raise SystemExit('nothing to pack')
    total = sum(os.path.getsize(p_) for _, p_, _, _ in picked)
    say('  %d of %d map(s), %.1f MB in' % (len(picked), total_names, total / 1048576.0))
    if not yes:
        say('')
        say('  dry run -- nothing written. Re-run with --yes.')
        return None
    if source == 'map':
        say('  NOTE: archiving LIVE maps as originals. If any is modified, the '
            'archive is wrong and there is no second copy to fall back on.')
    man = {'game': game, 'created': time.strftime('%Y-%m-%d %H:%M:%S'), 'entries': {}}
    comp = COMPRESS.get(game, zipfile.ZIP_STORED)
    with zipfile.ZipFile(out, 'w', compression=comp, allowZip64=True) as z:
        for n, p_, why, arc in picked:
            digest = sha256(p_)
            man['entries'][n] = {'sha256': digest, 'size': os.path.getsize(p_),
                                 'source': why, 'filename': arc}
            z.write(p_, arc)
            say('  packed %-8s %s' % (n, digest[:16]))
        z.writestr(MANIFEST, json.dumps(man, indent=2))
    say('  wrote %.1f MB (%s)' % (os.path.getsize(out) / 1048576.0,
                                  'deflated' if comp == zipfile.ZIP_DEFLATED else 'stored'))
    return out


def _open(game, dest=None):
    out = archive_path(game, dest)
    if not os.path.exists(out):
        raise SystemExit('no vault at %s' % out)
    return out


def verify(game, dest=None):
    out = _open(game, dest)
    with zipfile.ZipFile(out) as z:
        man = json.loads(z.read(MANIFEST))
        print('%s  created %s' % (out, man['created']))
        bad = 0
        for n, meta in sorted(man['entries'].items()):
            h = hashlib.sha256()
            with z.open(meta.get('filename', n + '.map')) as f:
                for chunk in iter(lambda: f.read(1 << 20), b''):
                    h.update(chunk)
            ok = h.hexdigest() == meta['sha256']
            bad += not ok
            print('  %-10s %s' % (n, 'ok' if ok else 'CORRUPT'))
        print('  %d entr(ies), %d corrupt' % (len(man['entries']), bad))
        return bad == 0


def unpack(game, only=None, to_shipped=False, dest=None):
    out, d = _open(game, dest), map_dir(game)
    with zipfile.ZipFile(out) as z:
        man = json.loads(z.read(MANIFEST))
        for n in sorted(man['entries']):
            if only and n not in only:
                continue
            arc = man['entries'][n].get('filename', n + '.map')
            dst = os.path.join(d, arc + ('.shipped' if to_shipped else ''))
            with z.open(arc) as f, open(dst, 'wb') as g:
                while True:
                    b = f.read(1 << 20)
                    if not b:
                        break
                    g.write(b)
            print('  restored %s -> %s' % (n, os.path.basename(dst)))


def move_baselines(root, games=None, only=None, write=False, keep=False):
    """Move each map's patcher baseline into one root, off the game folders.

    The patcher's baseline is the sibling `<map>.map.bak`: the bytes apply_run rebuilds
    every run from. Leaving it beside the map has two costs -- it doubles each game's
    map folder on the system drive, and a Steam update deletes modded maps in place,
    taking the only pristine copy with them. This walks each `.bak` to
    `<root>/<game folder>/<map name>`, which is exactly where `halo_patch.baseline_path`
    looks once the root is configured, so the two can never disagree about the layout.

    Nothing is deleted that has not been read back and hashed first. A destination that
    already exists is compared, never overwritten: an identical one means an earlier run
    got that far and the source is safe to drop, and a DIFFERENT one is left completely
    alone and reported, because only the user knows which of the two is the real
    original.

    Halo 2's parallel `h2_maps_win64_dx11_bak` folder is deliberately untouched. That is
    a separate vanilla archive that `originals()` still finds; only the patcher's own
    sibling baseline moves.
    """
    if not root:
        raise SystemExit('--move-baselines needs a destination folder')
    picked = [g for g in MAP_FOLDER if not games or g in games]
    moved = skipped = conflicts = 0
    freed = 0
    for game in picked:
        try:
            names = maps_for(game)
        except SystemExit as ex:
            print('%-14s skipped (%s)' % (game, ex))
            continue
        print('%s' % game)
        for name in names:
            if only and name not in only:
                continue
            live = resolve(game, name)
            if not live:
                continue
            src = live + '.bak'
            dst = HP.baseline_path(live, root, MAP_FOLDER[game])
            short = os.path.basename(live)
            if not os.path.exists(src):
                continue
            if os.path.exists(dst):
                if sha256(src) == sha256(dst):
                    print('  %-28s already at the root, identical' % short)
                    if write and not keep:
                        os.remove(src)
                        freed += os.path.getsize(dst)
                        moved += 1
                    continue
                print('  %-28s CONFLICT: a DIFFERENT file is already at the root; '
                      'left alone' % short)
                conflicts += 1
                continue
            size = os.path.getsize(src)
            if not write:
                print('  %-28s would move %d bytes' % (short, size))
                skipped += 1
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            if sha256(src) != sha256(dst):
                os.remove(dst)
                print('  %-28s COPY VERIFY FAILED; source kept, destination removed'
                      % short)
                conflicts += 1
                continue
            if not keep:
                os.remove(src)
                freed += size
            moved += 1
            print('  %-28s moved %d bytes' % (short, size))
    print()
    if write:
        print('%d baseline(s) at the root, %.1f GB freed beside the maps%s'
              % (moved, freed / (1 << 30),
                 (', %d conflict(s) left alone' % conflicts) if conflicts else ''))
        print('Set the Baselines folder to %s (Options -> Patching) so the patcher '
              'reads from there.' % root)
    else:
        print('dry run: %d baseline(s) would move%s. Pass --yes to do it.'
              % (skipped, (', %d conflict(s)' % conflicts) if conflicts else ''))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--survey', metavar='GAME')
    ap.add_argument('--pack', metavar='GAME')
    ap.add_argument('--verify', metavar='GAME')
    ap.add_argument('--unpack', metavar='GAME')
    ap.add_argument('--from', dest='source', default='original',
                    choices=('original', 'map'),
                    help='where a pack takes its bytes; "map" trusts the live file')
    ap.add_argument('--only', help='comma list of map basenames')
    ap.add_argument('--to-shipped', action='store_true',
                    help='unpack to <map>.shipped instead of over the live map')
    ap.add_argument('--hash', action='store_true', help='survey also hashes each map')
    ap.add_argument('--dest', help='destination folder for the archive')
    ap.add_argument('--yes', action='store_true', help='actually write the archive')
    ap.add_argument('--move-baselines', metavar='ROOT', dest='move_baselines',
                    help='move every <map>.map.bak into ROOT, off the game folders')
    ap.add_argument('--games', help='comma list of games for --move-baselines')
    ap.add_argument('--keep-source', action='store_true',
                    help='copy baselines to ROOT without deleting the originals')
    a = ap.parse_args(argv)
    only = set(a.only.split(',')) if a.only else None
    if a.survey:
        survey(a.survey, a.hash)
    if a.pack:
        pack(a.pack, a.dest, a.source, only, a.yes)
    if a.verify:
        verify(a.verify, a.dest)
    if a.unpack:
        unpack(a.unpack, only, a.to_shipped, a.dest)
    if a.move_baselines:
        move_baselines(a.move_baselines,
                       set(x.strip() for x in a.games.split(',')) if a.games else None,
                       only, a.yes, a.keep_source)
    if not any((a.survey, a.pack, a.verify, a.unpack, a.move_baselines)):
        ap.print_help()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
