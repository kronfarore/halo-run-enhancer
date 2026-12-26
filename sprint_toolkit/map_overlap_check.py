r"""Does a map hold two live blocks on the same bytes -- and where does each data partition end?

Read-only (the map is mapped, never loaded whole, never written); a few seconds a map. For Halo 3,
ODST, Reach and Halo 4.

    python map_overlap_check.py "Halo 3: ODST" E:\HaloBaselines\halo3odst\maps\sc120.map [more maps]
    python map_overlap_check.py --baselines "Halo 3: ODST"        every baseline of the game
    python map_overlap_check.py --baselines all                   all four games

It prints, per map:

  PAIRS n     walked structures that share bytes without being the same byte range. A map as tool
              builds it has NONE. A block that some tool wrote into live data shows up as one: the
              nine ODST baselines of 2026-12-17 each read `PAIRS 1`, the scenario's Weapon Palette
              inside a Sound Dialogue Info array of the sound gestalt, put there by the old
              halo_patch._h3_reserve when the baselines were prepared (review U8, item E1).
  TAILS       per data partition: its trailing zero run, where the last structure really ends, and
              the usable part halo_patch._h3_reserve may hand out (map_structure.tails).
  ORPHANS     with --orphans: un-walked stretches of 64 bytes or more that hold non-zero bytes. On
              Halo 3 and ODST a clean map lists one (a 108-byte <fx> tag the ODSTMCC folder has no
              plugin for); the copy a relocated block leaves behind looks like this too. On Reach
              and Halo 4 the list runs to hundreds and thousands and is no sign of anything.

What it can and cannot say (map_structure.py): a pair is proof of a write into live data; no pair is
not proof of none -- a block that landed in bytes no plugin describes, or exactly on another block's
byte range, makes no pair. Run it on every map that becomes a BASELINE after any tool grew a block
in it. Exit code 1 when any map has a pair.
"""
import argparse
import contextlib
import io
import os
import sys

TK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TK)
sys.path.insert(0, os.path.dirname(TK))
import halo_patch as HP                                    # noqa: E402
import map_structure as MS                                 # noqa: E402

GAMES = ('Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4')
BASELINES = {'Halo 3': r'E:\HaloBaselines\halo3\maps', 'Halo 3: ODST': r'E:\HaloBaselines\halo3odst\maps',
             'Halo Reach': r'E:\HaloBaselines\haloreach\maps', 'Halo 4': r'E:\HaloBaselines\halo4\maps'}


def check(path, game, plugins=None):
    """{'walk', 'pairs', 'tails', 'stat'} for one map, opened read-only."""
    st = os.stat(path)
    with contextlib.redirect_stdout(io.StringIO()):
        m = HP.open_map(path, game, readonly=True)
    w = MS.Walk(m, game, plugins).run()
    return {'m': m, 'walk': w, 'pairs': w.pairs(), 'tails': MS.tails(m, game, w=w),
            'stat': (st.st_size, st.st_mtime_ns)}


def report(path, game, orphans=False, limit=20, out=print):
    r = check(path, game)
    w, m = r['walk'], r['m']
    walked, total, orph = w.coverage()
    out('%s  (%d bytes): %d tags, %d walked structures covering %.2f%% of the tag data; %d anomalies; '
        'no plugin for %s' % (path, r['stat'][0], len(m.tags), len(w.S), 100.0 * walked / max(1, total),
                              len(w.anomalies), dict(sorted(w.noplug.items())) or 'no class'))
    out('   PAIRS %d' % len(r['pairs']))
    for i, j in r['pairs'][:limit]:
        lo, hi = max(w.S[i], w.S[j]), min(w.E[i], w.E[j])
        out('      [%#x..%#x) %d bytes' % (lo, hi, hi - lo))
        out('         %s' % w.describe(i, lo))
        out('         %s' % w.describe(j, lo))
    out('   TAILS  usable %d bytes' % sum(t.usable for t in r['tails']))
    for t in r['tails']:
        out('      partition %d [%#x..%#x): zero run from %#x (%d bytes), last structure ends %#x (%+d), '
            'usable [%#x..%#x) %d%s' % (t.part, t.start, t.end, t.zero, t.end - t.zero, t.last,
                                        t.last - t.zero, t.lo, t.hi, t.usable,
                                        ' -- used last (tag index)' if t.index and t.ok else
                                        ('' if t.ok else ' -- NOT TRUSTED: ' + t.why)))
        out('         last structure: %s' % t.owner[:200])
    if orphans:
        out('   ORPHANS %d' % len(orph))
        for pi, a, e, nz in orph[:limit]:
            out('      partition %d [%#x..%#x) %d bytes, %d non-zero; first 16: %s'
                % (pi, a, e, e - a, nz, bytes(m.data[a:a + 16]).hex(' ', 4)))
    st = os.stat(path)
    out('   file unchanged: %s' % ((st.st_size, st.st_mtime_ns) == r['stat']))
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('game', help='one of %s; with --baselines also "all"' % ', '.join(repr(g) for g in GAMES))
    ap.add_argument('maps', nargs='*')
    ap.add_argument('--baselines', action='store_true', help='every .map of the game\'s baseline folder')
    ap.add_argument('--orphans', action='store_true')
    a = ap.parse_args(argv)
    jobs = []
    if a.baselines:
        for g in (GAMES if a.game == 'all' else (a.game,)):
            d = BASELINES[g]
            jobs += [(g, os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.lower().endswith('.map')]
    else:
        if a.game not in GAMES:
            ap.error('unknown game %r' % a.game)
        jobs = [(a.game, p) for p in a.maps]
    if not jobs:
        ap.error('name at least one map, or pass --baselines')
    bad = 0
    for g, p in jobs:
        r = report(p, g, a.orphans)
        bad += bool(r['pairs'])
    print('%d map(s), %d with a pair' % (len(jobs), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
