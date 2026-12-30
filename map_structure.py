# map_structure.py -- what a partition-table cache (Halo 3, ODST, Reach, Halo 4) HOLDS, byte range by
# byte range, read through the Assembly plugins. Read-only: nothing here writes a map.
#
# WHY IT EXISTS (review U8, item E1, 2026-12-26). A grown block has to be put somewhere the game does
# not already use, and "a run of zero bytes" is not that: a zero run is very often a row of zero-valued
# FIELDS of a live structure -- the zone tag's per-zone-set pools, entries of the sound gestalt, unused
# slots of a resource definition. Measured on the baselines: every zero run of 4 KB or more that is not
# the end of a partition lies inside live data (Kizingo Boulevard 51 of 51, Tsavo Highway 17 of 17, ONI
# Sword Base 1 of 1; Dawn 1,912 of 1,915, Midnight 2,078 of 2,081), and length proves nothing. The only
# space that is free by construction is the padding at the END of a data partition -- and that begins
# behind the END of the partition's last structure, not at the first zero byte: the last structure ends
# in zero-valued bytes of its own (up to 20 on the levels measured).
#
# So the patcher has to know where every structure lies. This module walks them:
#   * every tag's root          [base, base + the plugin's baseSize)
#   * every tag block           count @off, pointer @off+4, element size from the plugin; to any depth
#   * every data reference      size @off, pointer @off+0xC
#   * the tag index structures  the index header and its group / tag / global-tag / interop tables
# and answers three questions from the result:
#   tails(m)      the usable part of each data partition's trailing padding (halo_patch._h3_reserve)
#   Walk.pairs()  walked structures that share bytes: on a map as tool builds it there are none; a block
#                 that was written into live data shows up as one (sprint_toolkit/map_overlap_check.py)
#   Walk.hits()   which structure owns a byte range (the proof that a patch kept out of live data)
#
# LIMITS, to be read with every answer. The walk sees what the plugins describe. "Inside a walked
# structure" is proof of live data; "outside every one" is not proof of dead space (a class without a
# plugin, a block a plugin leaves out, the inside of raw data). That is why tails() trusts a tail only
# when the last non-zero byte in front of it is OWNED by a structure the walk knows, and why no interior
# run is ever offered.

import bisect
import os
import struct
import xml.etree.ElementTree as ET
from array import array

# Plugin folders per game, most authoritative first. ODST falls back to Halo 3's: a class the ODST
# folders lack is read with Halo 3's layout -- but never the other way round (with Halo3MCC first the
# `lens` and `cfxs` roots get wrong sizes: 87 false overlaps on Coastal Highway).
FOLDERS = {
    'Halo 3': ('Halo3MCC', 'Halo3'),
    'Halo 3: ODST': ('ODSTMCC', 'ODST', 'Halo3MCC', 'Halo3'),
    'Halo Reach': ('ReachMCC', 'Reach'),
    'Halo 4': ('Halo4MCC', 'Halo4'),
}
MAX_COUNT = 4000000                 # a "count" above this is a mis-described field, not a block
ROOT, BLOCK, DATA, INDEX = 0, 1, 2, 3
_KIND = ('root', 'block', 'data', 'index')


def game_of(m):
    """The game a map object belongs to: what halo_patch.open_map noted on it, else its class (ODST is
    a Halo3Map; its scenarios all live under levels\\atlas, the test the parser's own string-id rule
    uses)."""
    g = getattr(m, 'game', None)
    if g in FOLDERS:
        return g
    n = type(m).__name__
    if n == 'Halo4Map':
        return 'Halo 4'
    if n == 'ReachMap':
        return 'Halo Reach'
    if n == 'Halo3Map':
        return 'Halo 3: ODST' if '\\atlas\\' in (getattr(m, 'scenario_name', '') or '').lower() else 'Halo 3'
    return None


def plugins_dir():
    import assembly_plugins
    return assembly_plugins.plugins_dir()


def _plugin_name(cls):
    """A tag class as Assembly names its plugin file: padding stripped, characters a file name cannot
    hold replaced ('<fx>' is _fx_.xml, 'hsc*' is hsc_.xml). A walk that maps the names naively reads
    those classes as "no plugin" and their tags as dead space."""
    s = (cls or '').strip()
    return ''.join('_' if c in '<>:"/\\|?*' else c for c in s)


class _Node(object):
    __slots__ = ('label', 'es', 'blocks', 'datas', 'tier', 'el')

    def __init__(self, label, es, tier, el):
        self.label, self.es, self.tier, self.el = label, es, tier, el
        self.blocks, self.datas = [], []


class Walk(object):
    """Every structure of a map the plugins describe, as sorted intervals.

    After run(): S / E (start / end file offsets, sorted by start), T (tag row, -1 for an index
    structure), N (node), `nodes`, `anomalies` [(tag row, node, text, field offset)], `noplug`
    {class: tags}, `unknown` (bases of the tags no plugin describes), `shared` (blocks reached again).
    """

    def __init__(self, m, game=None, plugins=None, folders=None):
        self.m, self.d = m, m.data
        if not hasattr(m, 'partitions'):
            raise ValueError('a %s has no partition table' % type(m).__name__)
        self.game = game or game_of(m)
        if self.game not in FOLDERS and not folders:
            raise ValueError('no plugin folders known for %r' % (self.game,))
        self.plugins = plugins or plugins_dir()
        self.folders = tuple(folders or FOLDERS[self.game])
        self.nodes = []
        self._roots = {}
        self.S, self.E, self.T, self.N = array('q'), array('q'), array('i'), array('i')
        self.anomalies, self.noplug, self.unknown = [], {}, []
        self.shared = self.fallback = 0
        self.readable = 0
        self.index = []                     # [(start, end, label)] of the index structures
        self.parts = [(i, la, sz, fb) for i, (la, sz, fb) in enumerate(m.partitions)
                      if sz and fb is not None]

    # -- plugins ------------------------------------------------------------------------------
    def _build(self, el, label, tier, es):
        node = _Node(label, es, tier, el)
        idx = len(self.nodes)
        self.nodes.append(node)
        for ch in el:
            off = ch.get('offset')
            if off is None:
                continue
            t = ch.tag.lower()
            if t in ('tagblock', 'reflexive'):
                ces = ch.get('elementSize') or ch.get('entrySize')
                ces = int(ces, 16) if ces else 0
                if ces <= 0:
                    continue
                name = ch.get('name') or '?'
                # the plugins' own "[Readable]" blocks are a second VIEW of the block before them with
                # another element size ("the entry counts will be inaccurate"): never a structure
                if '[readable]' in name.lower():
                    self.readable += 1
                    continue
                node.blocks.append((int(off, 16), self._build(ch, label + '/' + name, tier, ces)))
            elif t == 'dataref':
                kid = len(self.nodes)
                self.nodes.append(_Node(label + '/' + (ch.get('name') or '?') + '(data)', 1, tier, ch))
                node.datas.append((int(off, 16), kid))
        return idx

    def _root(self, cls):
        if cls not in self._roots:
            r = None
            for tier, f in enumerate(self.folders):
                fn = os.path.join(self.plugins, f, _plugin_name(cls) + '.xml')
                if os.path.isfile(fn):
                    try:
                        el = ET.parse(fn).getroot()
                    except Exception:
                        continue
                    r = self._build(el, '', tier, int(el.get('baseSize') or '0', 16))
                    break
            self._roots[cls] = r
        return self._roots[cls]

    # -- the walk -----------------------------------------------------------------------------
    def _part_end(self, off):
        for _i, _la, sz, fb in self.parts:
            if fb <= off < fb + sz:
                return fb + sz
        return None

    def run(self):
        m, d, nodes = self.m, self.d, self.nodes
        d2o, part_end, up = m.data2off, self._part_end, struct.unpack_from
        S, E, T, N = self.S, self.E, self.T, self.N
        seen = {}
        for row, t in enumerate(m.tags):
            base, cls = t.get('base'), t.get('class')
            if base is None or cls is None:
                continue
            ni = self._root(cls)
            if ni is None:
                self.noplug[cls] = self.noplug.get(cls, 0) + 1
                self.unknown.append(base)
                continue
            if nodes[ni].tier:
                self.fallback += 1
            S.append(base); E.append(base + nodes[ni].es); T.append(row); N.append(ni)
            stack = [(ni, base)]
            while stack:
                ni, b = stack.pop()
                nd = nodes[ni]
                for off, kid in nd.blocks:
                    n, ptr = up('<iI', d, b + off)
                    if n == 0:
                        continue
                    if n < 0 or n > MAX_COUNT:
                        self.anomalies.append((row, kid, 'count %d is no block count' % n, b + off))
                        continue
                    arr = d2o(ptr)
                    if arr is None:
                        self.anomalies.append((row, kid, 'count %d, pointer %#x resolves nowhere' % (n, ptr), b + off))
                        continue
                    es = nodes[kid].es
                    end, pe = arr + n * es, part_end(arr)
                    if pe is None or end > pe:
                        self.anomalies.append((row, kid, 'count %d x %#x from %#x runs past its partition'
                                               % (n, es, arr), b + off))
                        continue
                    key = (arr, kid)
                    if seen.get(key, 0) >= n:
                        self.shared += 1
                        continue
                    first = seen.get(key, 0)
                    seen[key] = n
                    S.append(arr); E.append(end); T.append(row); N.append(kid)
                    if nodes[kid].blocks or nodes[kid].datas:
                        for i in range(first, n):
                            stack.append((kid, arr + i * es))
                for off, kid in nd.datas:
                    n = up('<i', d, b + off)[0]
                    if n <= 0:
                        continue
                    ptr = up('<I', d, b + off + 0xC)[0]
                    arr = d2o(ptr)
                    if arr is None:
                        self.anomalies.append((row, kid, 'data size %d, pointer %#x resolves nowhere' % (n, ptr), b + off))
                        continue
                    pe = part_end(arr)
                    if pe is None or arr + n > pe:
                        self.anomalies.append((row, kid, 'data size %d from %#x runs past its partition' % (n, arr), b + off))
                        continue
                    key = (arr, kid)
                    if seen.get(key, 0) >= n:
                        self.shared += 1
                        continue
                    seen[key] = n
                    S.append(arr); E.append(arr + n); T.append(row); N.append(kid)
        self._index_structures()
        order = sorted(range(len(S)), key=lambda i: (S[i], E[i]))
        self.S = array('q', (S[i] for i in order)); self.E = array('q', (E[i] for i in order))
        self.T = array('i', (T[i] for i in order)); self.N = array('i', (N[i] for i in order))
        pm, cur = array('q'), 0
        for e in self.E:
            if e > cur:
                cur = e
            pm.append(cur)
        self.PM = pm
        return self

    def _index_structures(self):
        """The tag index: its header and the four tables the header names. They are no tag data, but
        they lie inside a data partition (partition 1 ends with the header) and are as live as any."""
        m = self.m
        io = getattr(m, 'index_header_off', None)
        if io is None:
            return
        head = getattr(m, 'TAGS_MAGIC_OFF', 0x44) + 4      # the 'tags' magic is the header's last word
        out = [(io, io + head, 'tag index header')]
        for o, es, lab in ((0x0, 0x10, 'tag group table'), (0x10, 8, 'tag table'),
                           (0x20, 8, 'global tag table'), (0x30, 8, 'tag interop table')):
            n, va = m.i32(io + o), m.u64(io + o + 8)
            if 0 < n <= MAX_COUNT and va:
                a = m.va2off(va)
                if 0 <= a and a + n * es <= len(self.d):
                    out.append((a, a + n * es, lab))
        self.index = sorted(out)
        for a, e, lab in out:
            self.S.append(a); self.E.append(e); self.T.append(-1)
            self.N.append(len(self.nodes))
            self.nodes.append(_Node(lab, e - a, 0, None))

    # -- questions ----------------------------------------------------------------------------
    def hits(self, a, e):
        """Indices of the structures that share bytes with [a, e)."""
        out = []
        S, E, PM = self.S, self.E, self.PM
        j = bisect.bisect_left(S, e) - 1
        while j >= 0 and PM[j] > a:
            if E[j] > a:
                out.append(j)
            j -= 1
        out.reverse()
        return out

    def owner(self, off):
        """The smallest structure that holds the byte at `off`, or None."""
        h = self.hits(off, off + 1)
        return min(h, key=lambda j: self.E[j] - self.S[j]) if h else None

    def last_end(self, a, e):
        """(end, index) of the structure inside [a, e) that ends last; (a, None) when there is none."""
        S, E = self.S, self.E
        best, bi = a, None
        for j in range(bisect.bisect_left(S, a), bisect.bisect_left(S, e)):
            if a < E[j] <= e and E[j] > best:
                best, bi = E[j], j
        return best, bi

    def kind(self, i):
        if self.T[i] < 0:
            return INDEX
        lab = self.nodes[self.N[i]].label
        return ROOT if not lab else (DATA if lab.endswith('(data)') else BLOCK)

    def field_at(self, i, off):
        nd = self.nodes[self.N[i]]
        if nd.el is None or nd.es <= 1:
            return None
        rel = (off - self.S[i]) % nd.es if nd.label else off - self.S[i]
        best = None
        for ch in nd.el:
            o = ch.get('offset')
            if o is None:
                continue
            o = int(o, 16)
            if o <= rel and (best is None or o >= best[0]):
                best = (o, ch.tag, ch.get('name'))
        return best

    def describe(self, i, at=None):
        nd = self.nodes[self.N[i]]
        a, e = self.S[i], self.E[i]
        if self.T[i] < 0:
            return '%s [%#x..%#x)' % (nd.label, a, e)
        t = self.m.tags[self.T[i]]
        s = '%s %s%s [%#x..%#x)' % (t.get('class'), t.get('name') or '#%d' % self.T[i], nd.label or ' (root)', a, e)
        if nd.label and nd.es > 1:
            s += ' %d x %#x' % ((e - a) // nd.es, nd.es)
        elif not nd.label:
            s += ' baseSize %#x' % nd.es
        if nd.tier:
            s += ' {fallback plugin}'
        if at is not None and nd.es:
            rel = (at - a) % nd.es if nd.label else at - a
            f = self.field_at(i, at)
            s += ' ; %#x is element %d +%#x%s' % (at, (at - a) // nd.es if nd.label else 0, rel,
                                                  (' (%s %r)' % (f[1], f[2])) if f else '')
        return s

    def pairs(self):
        """Structures that share bytes without being the same byte range: [(i, j)].

        Tool stores equal blocks once, so two tags naming ONE range is ordinary and is set aside; two
        ranges that only partly coincide, or one inside another, is two live blocks on the same bytes.
        A block that fell exactly on another structure's range would be missed (the limit of the word
        "none")."""
        out, active, last = [], [], None
        S, E = self.S, self.E
        for i in range(len(S)):
            a, e = S[i], E[i]
            if last is not None and (a, e) == last:
                continue
            last = (a, e)
            active = [j for j in active if E[j] > a]
            for j in active:
                out.append((j, i))
            active.append(i)
        return out

    def coverage(self):
        """(walked bytes, partition bytes, [(partition, start, end, non-zero bytes)]): how much of the
        tag data the walk explains, and the un-walked stretches of 64 bytes or more that hold non-zero
        bytes and do not reach their partition's end (what a relocated block leaves behind looks like
        that; so does a class without a plugin)."""
        d, S, E = self.d, self.S, self.E
        segs, ca, ce = [], None, None
        for i in range(len(S)):
            a, e = S[i], E[i]
            if ca is None:
                ca, ce = a, e
            elif a <= ce:
                ce = max(ce, e)
            else:
                segs.append((ca, ce)); ca, ce = a, e
        if ca is not None:
            segs.append((ca, ce))
        starts = [s[0] for s in segs]
        walked = total = 0
        orphans = []
        for pi, _la, psz, fb in self.parts:
            total += psz
            i = max(0, bisect.bisect_right(starts, fb) - 1)
            prev = fb
            while i < len(segs) and segs[i][0] < fb + psz:
                a, e = max(segs[i][0], fb), min(segs[i][1], fb + psz)
                if e > a:
                    if a > prev and a - prev >= 64:
                        chunk = bytes(d[prev:a])
                        nz = len(chunk) - chunk.count(0)
                        if nz:
                            orphans.append((pi, prev, a, nz))
                    walked += e - max(a, prev) if e > prev else 0
                    prev = max(prev, e)
                i += 1
        return walked, total, orphans


def walk(m, game=None, plugins=None):
    return Walk(m, game, plugins).run()


# --- the end of a partition ----------------------------------------------------------------------
MARGIN = 0x40
# The tag index header ends partition 1, and its true length is not settled: Assembly gives 0x48 bytes
# (Halo 3, ODST) and 0x4C (Reach, Halo 4), and on both Reach levels measured two more non-zero bytes
# (D0 E1) follow those. Non-zero bytes this close behind the header are taken as part of it; anything
# else that no structure owns makes a tail untrusted.
INDEX_SLOP = 16


def zero_start(d, lo, hi):
    """First byte of the zero run that ends [lo, hi) (hi itself when the last byte is not zero)."""
    step, p = 1 << 16, hi
    while p > lo:
        q = max(lo, p - step)
        c = bytes(d[q:p]).rstrip(b'\0')
        if c:
            return q + len(c)
        p = q
    return lo


class Tail(object):
    """The trailing padding of one data partition.

    part        partition index            start, end   the partition's file range
    zero        first byte of its trailing zero run
    last        end of the last structure the walk knows in the partition
    owner       what that structure is (text)
    lo, hi      the usable part, 16-aligned: [the LATER of zero and last, + margin] .. [end - margin]
    index       True when the structure in front of the tail is the tag index (its length is not
                settled, so this tail is the one to use LAST)
    ok / why    False with the reason when the tail offers nothing: its start cannot be trusted,
                or it is too short
    short       True when it is ONLY too short: the end is as the kit builds it, and `why` is a
                remark, no sign of an earlier patch (review R4a FA12)
    """
    __slots__ = ('part', 'start', 'end', 'zero', 'last', 'owner', 'lo', 'hi', 'index', 'ok', 'why',
                 'short')

    @property
    def usable(self):
        return max(0, self.hi - self.lo) if self.ok else 0

    def __repr__(self):
        return ('Tail(partition %d, zero run %#x..%#x %d bytes, last structure ends %#x (%+d), usable '
                '[%#x..%#x) %d%s)' % (self.part, self.zero, self.end, self.end - self.zero, self.last,
                                      self.last - self.zero, self.lo, self.hi, self.usable,
                                      '' if self.ok else
                                      (' NO ROOM: ' if self.short else ' NOT TRUSTED: ') + self.why))


def tails(m, game=None, plugins=None, margin=MARGIN, w=None):
    """[Tail] for every data partition of the map AS IT IS NOW: measure once, on the map as loaded,
    before any block is written (a tail measured again after a block went to its end reads as gone).

    A tail is trusted only when the last non-zero byte in front of its zero run lies inside a structure
    the walk knows (or within INDEX_SLOP bytes behind the tag index header); a tag whose class has no
    plugin and whose root lies at or behind the last known structure makes it untrusted too. An
    untrusted tail offers nothing: unknown bytes in front of free space are no bound.

    A trusted end can still be too short to hold a block (fewer than two margins and 16 bytes behind
    its last structure). That alone says nothing about the map: the kit's data simply stops close to
    the partition's end. Such a tail is `short` -- it offers nothing and is no objection to the map.
    The one short end that MAY be a patched one is named as such, with both readings (below)."""
    w = w or Walk(m, game, plugins).run()
    d = m.data
    io = getattr(m, 'index_header_off', None)
    unknown = sorted(w.unknown)
    out = []
    for pi, _la, sz, fb in w.parts:
        t = Tail()
        t.part, t.start, t.end = pi, fb, fb + sz
        t.zero = zero_start(d, fb, fb + sz)
        t.last, li = w.last_end(fb, fb + sz)
        t.owner = w.describe(li) if li is not None else 'no structure'
        t.index = li is not None and w.T[li] < 0
        t.ok, t.why, t.short = True, '', False
        first = max(t.zero, t.last)
        t.lo = (first + margin + 15) & ~15
        t.hi = (t.end - margin) & ~15
        if t.zero >= t.end:
            t.ok, t.why = False, 'the partition does not end in zero bytes'
        elif li is None:
            t.ok, t.why = False, 'no walked structure in the partition'
        elif t.zero > t.last:
            # non-zero bytes behind the last structure the walk knows
            if not (t.index and io is not None and t.zero - t.last <= INDEX_SLOP):
                t.ok, t.why = False, ('%d byte(s) behind the last known structure are not zero and belong '
                                      'to no structure the plugins describe' % (t.zero - t.last))
        if t.ok:
            k = bisect.bisect_left(unknown, w.S[li])
            if k < len(unknown) and unknown[k] < t.end:
                t.ok, t.why = False, ('a tag without a plugin has its root at %#x, at or behind the last '
                                      'known structure' % unknown[k])
        if t.ok and t.hi - t.lo < 16:
            # No room for a block. A sign of an earlier patch? Only where the last structure ends
            # as a block handed out at this end does: halo_patch._h3_place puts a request at
            # (top - total) & ~15 with top <= hi, so the block stops 0 to 15 bytes below `hi` (16 is
            # taken too) -- 64 to 80 bytes before a partition end that lies on a 16-byte boundary.
            # The kit's own data can stop there as well, so that text names both readings and the
            # end stays an objection. Every other short end is as the kit builds it (review R4a
            # FA12): until then ANY last structure within 80 bytes of the end read "this map was
            # patched before", and a freshly built level whose data stops there was refused as a
            # baseline for nothing.
            if t.hi - 16 <= t.last <= t.hi:
                t.ok, t.why = False, ('its last structure ends %d bytes before the end of the partition, '
                                      'which is where a grown block at an end stops: EITHER grown blocks '
                                      'already lie there (this map was patched before) OR the kit\'s own '
                                      'data happens to stop there' % (t.end - t.last))
            else:
                t.ok, t.short = False, True
                t.why = ('too short to offer room: %d byte(s) behind its last structure, a block needs '
                         '%d' % (t.end - first, 2 * margin + 16))
        if t.ok:
            for x in (t.lo, t.hi - 4):
                p = m.off2data(x)
                if p is None or m.data2off(p) != x:
                    t.ok, t.why = False, 'no pointer reaches %#x' % x
                    break
        out.append(t)
    return out
