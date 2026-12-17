r"""Give every ground firing position of an ODST level an AIRBORNE COPY, in the Editing Kit.

Why (INCURSION_ALL_GAMES.md, "KIT DUPLICATION PLAN"): a flyer converted onto a ground squad
(Sentinel, Drone) needs airborne firing positions in that squad's areas, and ground squads
freeze in areas that hold ONLY airborne ones (boot 5). Copying -- not converting -- keeps
every ground position. The copies must sit inside each area's run of its zone's Firing
Positions block, so the whole block is rewritten; at patch time that does not fit any ODST
map, in the kit it has no space limit.

What a copy is (measured on the kit's own airborne positions, sc120 airborne_areas_38):
  position z + LIFT (3.0 wu, the user's "a bit lower" than the test's 4.5),
  flags 0x100 (bit 8 "automatically generated" only -- no cover bits, no bit 6 "ground
  point"), bsp index -1, sector index -1; reference frame, structure bsp, posture flags,
  area, cluster index, normal and facing kept.

The block is rebuilt grouped by area (each area: its originals in their order, then its
copies) and every area's runtime starting index / count, relative mean point (the plain
average of its positions) and standard deviation (RMS distance from that mean) are
rewritten -- right whether tool recomputes them at build time or not.

Editor cap: 2048 firing positions per zone. A zone without room for every copy copies an
EVEN share of every area (error diffusion along the block: every k-th position).
Firefight zones (`*survival*`) are left out. A rerun finds the copies (an airborne twin
LIFT above a ground position of the same area, for at least half its ground positions) and
adds nothing to that zone; a capped zone is full after its first run.

    python odst_fpos_airborne.py sc120              # dry run: what it would add
    python odst_fpos_airborne.py sc120 --write      # back up to E:, then write the kit tag
    python odst_fpos_airborne.py --all              # dry run, all nine levels
"""
import argparse
import datetime
import io
import math
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h3_loosetag as H                                         # noqa: E402
from odst_dz_enhancer import LEVELS, editors_running, scenario_path   # noqa: E402

LIFT = 3.0
COPY_FLAGS = 0x100                   # automatically generated; NOT bit 6 ground point
FPOS = 40
BACKUP_ROOT = os.path.join('E:' + os.sep, 'HaloBackups', 'odst_fpos_airborne')
TWIN_EPS = 1e-3


def is_ground(fp):
    return fp.get('sector index') >= 0


#: record offsets of the kit's firing_positions_block (40 bytes; checked against the tag's
#: own layout in check_layout): position (local) 0, flags 0x10, bsp index 0x18, sector 0x1A
O_POS, O_FLAGS, O_BSP, O_SECTOR = 0x0, 0x10, 0x18, 0x1A


def check_layout(fp):
    L = fp.L
    for name, off in (('position (local)', O_POS), ('flags', O_FLAGS),
                      ('bsp index', O_BSP), ('sector index', O_SECTOR)):
        got = L.offset_of(fp.si, name)[0]
        if got != off:
            raise SystemExit('firing position %r at %#x, script expects %#x' % (name, got, off))
    if not L.is_pod(fp.si) or L.struct_size(fp.si) != FPOS:
        raise SystemExit('firing position record is not a %d-byte POD struct' % FPOS)


def _pos(raw, i):
    return struct.unpack_from('<3f', raw, i * FPOS + O_POS)


class ZonePlan(object):
    def __init__(self, zone):
        self.zone = zone
        self.name = zone.get('name')
        fp, ar = zone['firing positions'], zone['areas']
        check_layout(fp)
        self.fp, self.ar = fp, ar
        self.before = len(fp)
        self.cap = fp.max_count
        self.skip = None
        self.ground = [i for i, f in enumerate(fp) if is_ground(f)]
        self.copies = []                       # indices of ground positions to copy
        if 'survival' in self.name.lower():
            self.skip = 'Firefight zone'
            return
        # a duplicated zone has a twin for every ground position (or is full at the cap);
        # a few native airborne points can sit exactly LIFT above a ground point by chance
        # (sc130 zn_lobby: 9 of 612), so a handful of twins is no proof
        if self._twins() * 2 >= len(self.ground) > 0:
            self.skip = 'already duplicated (%d twins)' % self._twins()
            return
        room = self.cap - self.before
        n = len(self.ground)
        if n == 0 or room <= 0:
            self.skip = 'no ground positions' if n == 0 else 'zone full (%d)' % self.before
            return
        frac = min(1.0, float(room) / n)
        self.frac = frac
        # walk the ground positions AREA BY AREA so the share is even in every area
        by_area = {}
        for i in self.ground:
            by_area.setdefault(fp[i].get('area'), []).append(i)
        acc = 0.0
        for a in sorted(by_area):
            for i in by_area[a]:
                acc += frac
                if acc >= 1.0 - 1e-9:
                    acc -= 1.0
                    self.copies.append(i)
        assert len(self.copies) <= room

    def _twins(self):
        """Airborne copies already present: airborne positions with COPY_FLAGS whose spot
        minus LIFT is a ground position of the same area."""
        if hasattr(self, '_tw'):
            return self._tw
        ground = {}
        for i in self.ground:
            x, y, z = _pos(self.fp.raw, i)
            ground[(self.fp[i].get('area'), round(x, 3), round(y, 3), round(z + LIFT, 3))] = i
        n = 0
        for i, f in enumerate(self.fp):
            if is_ground(f) or f.get('flags') != COPY_FLAGS:
                continue
            x, y, z = _pos(self.fp.raw, i)
            if (f.get('area'), round(x, 3), round(y, 3), round(z, 3)) in ground:
                n += 1
        self._tw = n
        return n

    @property
    def after(self):
        return self.before + len(self.copies)

    def apply(self):
        """Rebuild the zone's firing positions grouped by area, then the area runtime
        fields. Returns the number of copies written."""
        if self.skip or not self.copies:
            return 0
        fp, ar = self.fp, self.ar
        old = bytes(fp.raw)
        copy_of = {}
        for i in self.copies:
            rec = bytearray(old[i * FPOS:(i + 1) * FPOS])
            x, y, z = struct.unpack_from('<3f', rec, O_POS)
            struct.pack_into('<3f', rec, O_POS, x, y, z + LIFT)
            struct.pack_into('<H', rec, O_FLAGS, COPY_FLAGS)
            struct.pack_into('<h', rec, O_BSP, -1)
            struct.pack_into('<h', rec, O_SECTOR, -1)
            copy_of[i] = bytes(rec)

        groups = {a: [] for a in range(len(ar))}
        loose = []
        for i in range(len(fp)):
            a = fp[i].get('area')
            (groups[a] if 0 <= a < len(ar) else loose).append(i)
        new = bytearray()
        runs = {}
        for a in range(len(ar)):
            start = len(new) // FPOS
            idx = groups[a]
            for i in idx:
                new += old[i * FPOS:(i + 1) * FPOS]
            for i in idx:
                if i in copy_of:
                    new += copy_of[i]
            runs[a] = (start, len(new) // FPOS - start)
        for i in loose:
            new += old[i * FPOS:(i + 1) * FPOS]
        count = len(new) // FPOS
        if count > fp.max_count:
            raise ValueError('%s: %d > %d' % (self.name, count, fp.max_count))

        fp.raw = new
        fp.elements = [H.Struct(fp.tag, fp.si, fp.raw, k * FPOS) for k in range(count)]
        for a, (s, c) in runs.items():
            e = ar[a]
            if c == 0:
                continue
            if s > 0x7FFF or c > 0x7FFF:
                raise ValueError('%s area %d: start/count over a short' % (self.name, a))
            e.set('runtime starting index', s)
            e.set('runtime count', c)
            P = [_pos(fp.raw, k) for k in range(s, s + c)]
            m = [sum(p[k] for p in P) / c for k in range(3)]
            sd = math.sqrt(sum(sum((p[k] - m[k]) ** 2 for k in range(3)) for p in P) / c)
            off, _f = e.field('runtime relative mean point')
            struct.pack_into('<3f', e.owner_raw, e.at + off, *m)
            e.set('runtime standard deviation', sd)
        return len(self.copies)


def check_runs(tag):
    """Every area's run holds exactly its own positions; returns problems."""
    bad = []
    for z in tag.root['zones']:
        fp = z['firing positions']
        for a, e in enumerate(z['areas']):
            s, c = e.get('runtime starting index'), e.get('runtime count')
            if c and (s < 0 or s + c > len(fp)):
                bad.append('%s/%s: run %d+%d outside %d' % (z.get('name'), e.get('name'), s, c, len(fp)))
                continue
            wrong = sum(1 for k in range(s, s + c) if fp[k].get('area') != a)
            own = sum(1 for f in fp if f.get('area') == a)
            if wrong or own != c:
                bad.append('%s/%s: %d foreign in run, %d own vs count %d'
                           % (z.get('name'), e.get('name'), wrong, own, c))
    return bad


def plan_level(lvl):
    path = scenario_path(lvl)
    tag = H.LooseTag(path)
    return path, tag, [ZonePlan(z) for z in tag.root['zones']]


def report(lvl, path, plans, size_after=None):
    print('%s  (%s, %d bytes%s)' % (lvl, path, os.path.getsize(path),
                                    '' if size_after is None else ' -> %d' % size_after))
    tot_g = tot_c = 0
    for p in plans:
        g = len(p.ground)
        if p.skip:
            print('  %-22s %5d positions (%d ground)  skipped: %s' % (p.name, p.before, g, p.skip))
            continue
        tot_g += g
        tot_c += len(p.copies)
        print('  %-22s %5d -> %5d  copies %4d of %4d ground (%3.0f%%)%s'
              % (p.name, p.before, p.after, len(p.copies), g, 100.0 * len(p.copies) / g,
                 '  CAPPED' if len(p.copies) < g else ''))
    if tot_g:
        print('  total: %d copies of %d ground positions (%.0f%%), +%d bytes of records'
              % (tot_c, tot_g, 100.0 * tot_c / tot_g, tot_c * FPOS))
    return tot_c


#: MCC ODST cache layout (the ODSTMCC scnr plugin): zones block, element size, the zone's
#: firing positions / areas blocks; area runtime start / count. The cache firing position
#: record is the kit's 40 bytes, same offsets.
C_ZONES, C_ZONE, C_FPOS, C_AREAS, C_AREA, C_START, C_COUNT = 0x3C4, 0x3C, 0x24, 0x30, 0xA8, 0x38, 0x3A


def read_built(path):
    """A BUILT cache map -> per zone: name, positions, ground, airborne, LIFT twins of a
    ground position that kept sector / bsp -1, area run problems; plus the free zero runs
    (>= 4 KB) inside tag data. Read only."""
    import contextlib
    import re
    sys.path.insert(0, os.path.dirname(HERE))
    import halo_patch as hp
    with contextlib.redirect_stdout(io.StringIO()):
        m = hp.open_map(path, 'Halo 3: ODST', readonly=True)
    s = hp._scnr_base(m)
    zones = []
    for z in m.follow_all(s, [C_ZONES], [C_ZONE], 'all'):
        name = bytes(m.data[z:z + 32]).split(b'\0', 1)[0].decode('latin1')
        n, fb = m.i32(z + C_FPOS), hp._block_base(m, z + C_FPOS)
        na, ab = m.i32(z + C_AREAS), hp._block_base(m, z + C_AREAS)
        recs = [bytes(m.data[fb + i * FPOS:fb + (i + 1) * FPOS]) for i in range(n)]
        sec = [struct.unpack_from('<h', r, O_SECTOR)[0] for r in recs]
        bsp = [struct.unpack_from('<h', r, O_BSP)[0] for r in recs]
        area = [struct.unpack_from('<h', r, 0x14)[0] for r in recs]
        pos = [struct.unpack_from('<3f', r, O_POS) for r in recs]
        ground = {(area[i], round(pos[i][0], 3), round(pos[i][1], 3),
                   round(pos[i][2] + LIFT, 3)) for i in range(n) if sec[i] >= 0}
        twins = snapped = 0
        for i in range(n):
            k = (area[i], round(pos[i][0], 3), round(pos[i][1], 3), round(pos[i][2], 3))
            if k in ground:
                if sec[i] < 0 and bsp[i] < 0:
                    twins += 1
                else:
                    snapped += 1
        bad = 0
        for a in range(na):
            st, c = struct.unpack_from('<hh', m.data, ab + a * C_AREA + C_START)
            own = sum(1 for x in area if x == a)
            if own != c or any(area[k] != a for k in range(max(st, 0), min(st + c, n))):
                bad += 1
        zones.append((name, n, sum(1 for x in sec if x >= 0), sum(1 for x in sec if x < 0),
                      twins, snapped, bad))
    runs = []
    for la, psz, fb in m.partitions:
        if fb is None or not psz or fb + psz > len(m.data):
            continue
        for mo in re.finditer(rb'\x00{4096,}', bytes(m.data[fb:fb + psz])):
            if m.off2data(fb + mo.start() + 16) is not None:
                runs.append(mo.end() - mo.start())
    runs.sort(reverse=True)
    return zones, runs


GROUND_POINT = 0x40                  # firing position flag bit 6 "ground point"


def fix_built(path, out):
    """tool RE-ANALYSES every firing position at build time (pilot, sc120, 2026-12-17): it
    recomputes the cover flags and cluster, projects the position down and fills in the
    sector below it -- 3.0 wu is close enough that ~97% of the copies came out with their
    original's sector, i.e. ground positions hovering 3 wu up. ODST's own airborne points
    survive only because they sit far higher. So after the build the copies are made
    airborne again in the CACHE map: in every area run, a position exactly LIFT above a
    ground point (bit 6) of the same run, itself without bit 6, gets bsp / sector -1 and
    flags 0x100 -- the bytes the v3-v6 test maps wrote, which booted fine. No block grows.
    Writes `out` (may be `path`); returns (copies fixed, copies already airborne)."""
    import contextlib
    sys.path.insert(0, os.path.dirname(HERE))
    import halo_patch as hp
    with contextlib.redirect_stdout(io.StringIO()):
        m = hp.open_map(path, 'Halo 3: ODST')
    s = hp._scnr_base(m)
    fixed = had = 0
    for z in m.follow_all(s, [C_ZONES], [C_ZONE], 'all'):
        n, fb = m.i32(z + C_FPOS), hp._block_base(m, z + C_FPOS)
        na, ab = m.i32(z + C_AREAS), hp._block_base(m, z + C_AREAS)
        for a in range(na):
            st, c = struct.unpack_from('<hh', m.data, ab + a * C_AREA + C_START)
            if c <= 0 or st < 0 or st + c > n:
                continue
            recs = {}
            for i in range(st, st + c):
                f = fb + i * FPOS
                x, y, zz = struct.unpack_from('<3f', m.data, f + O_POS)
                recs[i] = (f, round(x, 3), round(y, 3), round(zz, 3),
                           struct.unpack_from('<H', m.data, f + O_FLAGS)[0])
            ground = {(x, y, round(zz + LIFT, 3)) for f, x, y, zz, fl in recs.values()
                      if fl & GROUND_POINT}
            for i, (f, x, y, zz, fl) in recs.items():
                if fl & GROUND_POINT or (x, y, zz) not in ground:
                    continue
                if struct.unpack_from('<hh', m.data, f + O_BSP) == (-1, -1) and fl == COPY_FLAGS:
                    had += 1
                    continue
                struct.pack_into('<H', m.data, f + O_FLAGS, COPY_FLAGS)
                struct.pack_into('<hh', m.data, f + O_BSP, -1, -1)
                fixed += 1
    m.save(out)
    return fixed, had


def report_built(paths):
    for path in paths:
        zones, runs = read_built(path)
        print('%s  (%d bytes)' % (path, os.path.getsize(path)))
        for z in zones:
            print('  %-22s %5d positions = %5d ground + %5d airborne | copies airborne %5d, '
                  'copies snapped %d | bad area runs %d (block %d KB)'
                  % (z[0], z[1], z[2], z[3], z[4], z[5], z[6], z[1] * FPOS // 1024))
        print('  free zero runs: largest %d KB, next %s KB, total >= 8 KB %d KB'
              % ((runs[0] // 1024) if runs else 0, [r // 1024 for r in runs[1:4]],
                 sum(r for r in runs if r >= 8192) // 1024))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('levels', nargs='*')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--built', nargs='+', metavar='MAP',
                    help='read BUILT cache maps instead: positions, copies, area runs, slack')
    ap.add_argument('--fix-built', nargs=2, metavar=('MAP', 'OUT'),
                    help='make the copies in a BUILT map airborne again (tool gives them a '
                         'sector); OUT may be MAP')
    a = ap.parse_args(argv)
    if a.fix_built:
        fixed, had = fix_built(*a.fix_built)
        print('%s: %d copies made airborne, %d already were -> %s'
              % (a.fix_built[0], fixed, had, a.fix_built[1]))
        report_built([a.fix_built[1]])
        return
    if a.built:
        report_built(a.built)
        return
    levels = list(LEVELS) if a.all else a.levels
    if not levels:
        ap.error('name a level or --all')
    for lvl in levels:
        if lvl not in LEVELS:
            ap.error('%s is not an ODST mission level (%s)' % (lvl, ' '.join(LEVELS)))

    if a.write:
        busy = editors_running()
        if busy:
            raise SystemExit('Kit programs running (%s): close them first -- a later save '
                             'from one of them would put the old positions back.' % ', '.join(busy))
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')

    for lvl in levels:
        path, tag, plans = plan_level(lvl)
        bad = check_runs(tag)
        if bad:
            print('%s: AREA RUNS ALREADY INCONSISTENT -- not touching it:' % lvl)
            for b in bad[:20]:
                print('   ' + b)
            continue
        if not a.write:
            report(lvl, path, plans)
            continue
        n = sum(p.apply() for p in plans)
        if not n:
            report(lvl, path, plans)
            print('  nothing to write')
            continue
        bad = check_runs(tag)
        if bad:
            raise SystemExit('%s: runs wrong after the rebuild, nothing written:\n  %s'
                             % (lvl, '\n  '.join(bad[:20])))
        dest = os.path.join(BACKUP_ROOT, stamp, lvl)
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(path, os.path.join(dest, os.path.basename(path)))
        before = os.path.getsize(path)
        tag.save(path)
        back = H.LooseTag(path)
        bad = check_runs(back)
        if bad:
            raise SystemExit('%s: written tag reads back wrong -- restore %s' % (lvl, dest))
        print('backup: %s' % dest)
        report(lvl, os.path.join(dest, os.path.basename(path)), plans, os.path.getsize(path))
        print('  written: %d -> %d bytes (+%d)' % (before, os.path.getsize(path),
                                                   os.path.getsize(path) - before))


if __name__ == '__main__':
    main()
