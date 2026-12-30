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

  AS A BASELINE   whether anything speaks against making this file the patcher's baseline: a pair,
              or a partition end that is not as tool builds it (baseline_objections). A partition
              end that is as tool builds it and only too short to hold a grown block is a REMARK
              there, not an objection (remarks).

What it can and cannot say (map_structure.py): a pair is proof of a write into live data; no pair is
not proof of none -- a block that landed in bytes no plugin describes, or exactly on another block's
byte range, makes no pair. Run it on every map that becomes a BASELINE after any tool grew a block
in it. Exit code 1 when any map has a pair or is unfit as a baseline.

THE GUARD FOR TOOLS THAT WRITE A BASELINE (review U8, item E1, step 5)
A baseline is what every patch starts from. Two things must never get into one:
  * a GROWN block. halo_patch._h3_reserve hands out the padding at the ends of the data partitions
    and measures it on the map as loaded: a baseline that already holds a block there leaves every
    later patch of that level short of room -- for good, since the patch starts from it each time;
  * a PATCH. The live map is the baseline plus the run's cards; copied back over the baseline, the
    cards never go away.
`grown(m)` answers the first for a map object a tool has just changed; `baseline_objections(path)`
answers both for a file, as far as map data can: it sees a grown block (its partition end is no
longer as tool builds it, or two structures share bytes) and NOT a patch that only changed values in
place. A partition end with too little room for a block is no objection by itself (review R4a
FA12): the kit's data can stop close to a 64 KiB boundary. It is printed as a remark, because
one thing looks the same: a block the allocator of before 2026-12-26 wrote upwards from the start
of a zero run can end anywhere in an end (its writes into LIVE data are what the pairs catch).
odst_ek_build / reach_ek_build `publish_baseline`, prepare_map.prepare, odst_dualwield and
odst_prepare_baselines hold back on them; HALO_ALLOW_GROWN_BASELINE=1 in the environment lets one
command write the baseline all the same.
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


ALLOW_ENV = 'HALO_ALLOW_GROWN_BASELINE'


def allowed():
    """True when the environment says a grown or patched map may become a baseline all the same."""
    return os.environ.get(ALLOW_ENV, '').strip() not in ('', '0')


def grown(m):
    """(regions, bytes) halo_patch._h3_reserve handed out on this map object since it was opened."""
    took = getattr(m, '_h3_reserved', None) or ()
    return len(took), sum(b - a for a, b in took)


def objections(r):
    """What speaks against making the map of this check() result a baseline: [sentence], [] = nothing.

    A map as tool builds it has no two structures on the same bytes and every data partition ends in
    its own last structure and then zeros; all 36 baselines read so (2026-12-26). A block that was
    grown in the map shows as one of: a pair; a structure that ends where _h3_reserve hands space
    out; bytes behind the last known structure. A patch that grew nothing is not seen.

    An end that is as tool builds it and only too short to hold a block is NOT one of them: it is
    a remark (remarks), and the map is fit."""
    w, out = r['walk'], []
    if r['pairs']:
        i, j = r['pairs'][0]
        at = max(w.S[i], w.S[j])
        out.append('%d pair(s) of its structures share bytes, so a block was written into live data '
                   '(the first: %s  /  %s)' % (len(r['pairs']), w.describe(i, at)[:160], w.describe(j, at)[:160]))
    for t in r['tails']:
        if not t.ok and not t.short:
            out.append('the end of data partition %d is not as tool builds it: %s' % (t.part, t.why))
    return out


def remarks(r):
    """What is worth a line about the map of this check() result and is NO objection: [sentence].

    A partition end that is as tool builds it and too short to hold a grown block
    (map_structure.Tail.short). Nothing is wrong with such a map: that end simply gives the patcher
    no room. It stays in the output because it is all that is left to see of one case the rules of
    today do not tell apart -- a block of the old allocator (before 2026-12-26) that ends there."""
    return ['the end of data partition %d has no room for a grown block (%s); no sign of a patch by '
            'itself' % (t.part, t.why) for t in r['tails'] if not t.ok and t.short]


def baseline_objections(path, game, plugins=None, out=print):
    """objections() for a map FILE, opened read-only. A file that cannot be checked is an objection.

    The remarks() of the file are printed through `out` (None = not at all), so that every tool
    that asks this question shows them without a line of its own."""
    try:
        r = check(path, game, plugins)
        why = objections(r)
        if out is not None:
            for s in remarks(r):
                out('  remark, no objection: %s' % s)
        return why
    except Exception as e:
        return ['it could not be checked (%s: %s)' % (type(e).__name__, e)]


def explain(why, out=print, indent='  '):
    """Print the objections and the way round them: one wording for every tool that holds back."""
    for s in why:
        out('%s  - %s' % (indent, s))
    out('%sA baseline is what every patch starts from: a block grown into it takes that room from '
        'every later patch of the level, and a patch copied into it never goes away.' % indent)
    out('%sTo write it all the same, set %s=1 for this one command.' % (indent, ALLOW_ENV))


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
                                        ('' if t.ok else
                                         (' -- NO ROOM: ' if t.short else ' -- NOT TRUSTED: ') + t.why)))
        out('         last structure: %s' % t.owner[:200])
    if orphans:
        out('   ORPHANS %d' % len(orph))
        for pi, a, e, nz in orph[:limit]:
            out('      partition %d [%#x..%#x) %d bytes, %d non-zero; first 16: %s'
                % (pi, a, e, e - a, nz, bytes(m.data[a:a + 16]).hex(' ', 4)))
    r['objections'], r['remarks'] = objections(r), remarks(r)
    out('   AS A BASELINE: %s' % ('nothing speaks against it' if not r['objections'] else 'NO'))
    for s in r['objections']:
        out('      - %s' % s)
    for s in r['remarks']:
        out('      remark, no objection: %s' % s)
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
    bad = unfit = 0
    for g, p in jobs:
        r = report(p, g, a.orphans)
        bad += bool(r['pairs'])
        unfit += bool(r['objections'])
    print('%d map(s), %d with a pair, %d unfit as a baseline' % (len(jobs), bad, unfit))
    return 1 if bad or unfit else 0


if __name__ == '__main__':
    raise SystemExit(main())
