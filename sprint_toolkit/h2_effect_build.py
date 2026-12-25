r"""Give a cloned Halo 2 .effect PARTICLE SYSTEMS taken from other effects, with their emitter functions set.

    python h2_effect_build.py --selftest               parse every stock effect, write it back, count the identical ones
    python h2_effect_build.py --show <tag>             the systems of event 0 and their function bytes (floats)

Opt-in from h2_port_weapon.py: the config's `effect_builds` rows
    (tag, {'keep': n, 'drop_parts': bool, 'systems': [spec, ...]})
keep = how many of the clone's OWN systems stay (they come first, untouched: later byte_edits still find them); then each
spec {'from': (effect tag, system index), 'camera': 1, 'local': True, 'physics': None, 'offset': (x, y, z),
      'shape': 'implode', 'set': {'rate' / 'life' / 'velocity' / 'spin' / 'size' / 'alpha' / 'radius' / 'angle': (lo, hi),
      'tint': (r, g, b) or ((r, g, b), (r, g, b))}} is appended to event 0 (its first emitter only).
DECLARATIVE: a re-run gives the same file (only the first `keep` systems are read back).

WHY (the Incineration Cannon, C9, boot 1, 2026-12-25): Halo 4's reload pulls energy into the muzzle; Halo 2 has the shape
for it (`implode`: the Plasma Pistol's charging_bolt, the Scarab's beam_charging), but no stock effect has the right
sprites, and byte_edits can only change what a clone already holds. LAYOUT: event element 0x48 (parts count +24, systems
count +60); systems chunk 0x44 a record (class prt3, path length +8, coordinate system +20, camera mode +26, emitters count
+56); then per system: its path + NUL, an emitter chunk 0xE4 a record, and per emitter its physics path + NUL and nine
functions, each SPRP (the tint: CPRP) + PPAM + dfbt headers + data, in the order of FN. RATE is particles a TICK, VELOCITY wu/s (read off
Bungie's own effects). A sprite's own colour multiplies the tint: take a GREY one (h2_bitmap_colors.py).
Kept only if tool.exe exports the result with every kept system's rows unchanged.
"""
import argparse
import glob
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TAGS = r'F:\SteamLibrary\steamapps\common\H2EK\tags'
FN = ('rate', 'life', 'velocity', 'spin', 'size', 'tint', 'alpha', 'radius', 'angle')
SHAPES = ('sprayer', 'disc', 'globe', 'implode', 'tube', 'halo')
SYS, EMIT, EVENT, PART = 0x44, 0xE4, 0x48, 0x40
# the size field of each function in an emitter record: 16 (the physics reference) + 20 a function, `shape` before #7
SIZE_AT = [16 + 20 * i + 8 for i in range(7)] + [16 + 140 + 4 + 20 * i + 8 for i in range(2)]
SHAPE_AT, OFFSET_AT = 16 + 140, 16 + 140 + 4 + 40


def u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


def chunk(d, o, size=None):
    """(count, element size) of the block chunk at o."""
    if d[o:o + 4] != b'dfbt' or (size and u32(d, o + 12) != size):
        raise ValueError('no block chunk (%s) at 0x%X' % (size, o))
    return u32(d, o + 8), u32(d, o + 12)


def text(d, o, n):
    """A pooled path of n characters (nothing at all when empty) -> (bytes with its NUL, next offset)."""
    if not n:
        return b'', o
    if d[o + n] != 0:
        raise ValueError('no path end at 0x%X' % (o + n))
    return d[o:o + n + 1], o + n + 1


def parse(d):
    """{'event', 'parts_at', 'sys_at', 'end', 'records', 'blobs'} of event 0's particle systems."""
    ev = [i for i in range(64, len(d) - 16) if d[i:i + 4] == b'dfbt' and u32(d, i + 12) == EVENT]
    if not ev:
        raise ValueError('no events')
    e = ev[0] + 16
    n = u32(d, e + 60)
    if not n:
        raise ValueError('event 0 has no particle systems')
    at = next((i for i in range(e, len(d) - 16) if d[i:i + 4] == b'dfbt' and u32(d, i + 12) == SYS and u32(d, i + 8) == n), None)
    if at is None:
        raise ValueError('systems chunk not found')
    o = at + 16
    records = [d[o + SYS * i:o + SYS * i + SYS] for i in range(n)]
    o += SYS * n
    blobs = []
    for r in records:
        path, o = text(d, o, u32(r, 8))
        ems = []
        m = u32(r, 56)
        head = b''
        if m:
            if chunk(d, o, EMIT)[0] != m:
                raise ValueError('emitter count at 0x%X' % o)
            head = d[o:o + 16]
            recs = [d[o + 16 + EMIT * i:o + 16 + EMIT * i + EMIT] for i in range(m)]
            o += 16 + EMIT * m
            for q in recs:
                phys, o = text(d, o, u32(q, 8))
                fns = []
                for k in range(9):
                    if d[o:o + 4] not in (b'SPRP', b'CPRP') or d[o + 16:o + 20] != b'PPAM':
                        raise ValueError('function %d header at 0x%X' % (k, o))
                    size = u32(q, SIZE_AT[k])
                    if chunk(d, o + 32) != (size, 1):
                        raise ValueError('function %d size at 0x%X' % (k, o))
                    fns.append((d[o:o + 40], d[o + 48:o + 48 + size]))
                    o += 48 + size
                ems.append((q, phys, fns))
        blobs.append((path, head, ems))
    return {'event': e, 'sys_at': at, 'end': o, 'records': records, 'blobs': blobs}


def blob_bytes(b):
    path, head, ems = b
    out = path + (head[:8] + struct.pack('<II', len(ems), EMIT) if ems else b'') + b''.join(q for q, _p, _f in ems)
    for _q, phys, fns in ems:
        out += phys
        for h, data in fns:
            out += h + struct.pack('<II', len(data), 1) + data
    return out


def rebuild(d, p, records, blobs, drop_parts=False):
    d0 = bytearray(d[:p['sys_at']])
    struct.pack_into('<I', d0, p['event'] + 60, len(records))
    if drop_parts and u32(d, p['event'] + 24):
        q = p['event'] + EVENT * chunk(d, p['event'] - 16)[0]
        chunk(d, q, PART)
        struct.pack_into('<I', d0, p['event'] + 24, 0)
        d0 = d0[:q]
    head = d[p['sys_at']:p['sys_at'] + 8] + struct.pack('<II', len(records), SYS)
    return bytes(d0) + head + b''.join(records) + b''.join(blob_bytes(b) for b in blobs) + d[p['end']:]


def constant(lo, hi):
    return bytes((1, 1 if lo != hi else 0, 0, 0)) + struct.pack('<6f', lo, hi, 0, 0, 1, 1)


def colour(c):
    two = c if isinstance(c[0], (tuple, list)) else None
    bgr = [bytes(int(round(v * 255)) for v in reversed(x)) + b'\0' for x in (two or (c, c))]
    return bytes((1, 0x21 if two else 0x20, 0, 0)) + bgr[0] + struct.pack('<fI', 1, 0) + bgr[1] + struct.pack('<ff', 1, 1)


def make(spec):
    tag, k = spec['from']
    p = parse(open(os.path.join(TAGS, tag), 'rb').read())
    r = bytearray(p['records'][k])
    path, head, ems = p['blobs'][k]
    q, phys, fns = ems[0]
    q, fns = bytearray(q), list(fns)
    struct.pack_into('<I', r, 16, 0)                              # location 0
    struct.pack_into('<H', r, 20, 1 if spec.get('local', True) else 0)
    struct.pack_into('<H', r, 26, spec.get('camera', 1))          # 1 = only in first person
    struct.pack_into('<I', r, 56, 1)
    if 'shape' in spec:
        struct.pack_into('<I', q, SHAPE_AT, SHAPES.index(spec['shape']))
    if 'offset' in spec:
        struct.pack_into('<3f', q, OFFSET_AT, *spec['offset'])
    for name, v in spec.get('set', {}).items():
        i = FN.index(name)
        data = colour(v) if name == 'tint' else constant(*v)
        fns[i] = (fns[i][0], data)
        struct.pack_into('<I', q, SIZE_AT[i], len(data))
    return bytes(r), (path, head, [(bytes(q), phys, fns)])


def rows_of(tag):
    import h2_tagfield as tf
    x = tf.export(tag)
    return tf.read_all(x) if x else None


def build(tag, spec):
    path = os.path.join(TAGS, tag)
    d = open(path, 'rb').read()
    p = parse(d)
    keep = spec.get('keep', 0)
    if len(p['records']) < keep:
        raise SystemExit('%s: %d systems, keep %d' % (tag, len(p['records']), keep))
    new = [make(s) for s in spec['systems']]
    out = rebuild(d, p, p['records'][:keep] + [r for r, _b in new], p['blobs'][:keep] + [b for _r, b in new],
                  spec.get('drop_parts', False))
    name = os.path.basename(tag)
    if out == d:
        print('   %-34s %d system(s) already built' % (name, len(new)))
        return
    kept = [blob_bytes(b) for b in p['blobs'][:keep]]
    open(path, 'wb').write(out)
    q = parse(out)
    ok = rows_of(path) and [blob_bytes(b) for b in q['blobs'][:keep]] == kept and len(q['records']) == keep + len(new)
    if not ok:
        open(path, 'wb').write(d)
        raise SystemExit('%s: the built effect does not export -- FAILED, restored' % tag)
    print('   %-34s %d own system(s) kept, %d built, tool exports it' % (name, keep, len(new)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--show')
    a = ap.parse_args()
    if a.show:
        p = parse(open(os.path.join(TAGS, a.show), 'rb').read())
        for r, (path, _h, ems) in zip(p['records'], p['blobs']):
            print(path.rstrip(b'\0').decode(), 'coords %d camera %d' % struct.unpack_from('<H4xH', r, 20))
            for q, phys, fns in ems:
                print('   shape', SHAPES[min(5, u32(q, SHAPE_AT))], 'offset', struct.unpack_from('<3f', q, OFFSET_AT),
                      phys.rstrip(b'\0').decode())
                for n, (_h2, b) in zip(FN, fns):
                    print('     %-9s t%d f%02x %s %s' % (n, b[0], b[1], b[4:].hex() if n == 'tint' else '',
                          '' if n == 'tint' else [round(x, 4) for x in struct.unpack_from('<2f', b, 4)]))
        return
    good = bad = none = 0
    for f in glob.glob(os.path.join(TAGS, 'effects', '**', '*.effect'), recursive=True):
        d = open(f, 'rb').read()
        try:
            p = parse(d)
        except ValueError as e:
            if 'no particle systems' in str(e) or 'no events' in str(e):
                none += 1
            else:
                bad += 1
                print(os.path.relpath(f, TAGS), e) if bad < 6 else None
            continue
        if rebuild(d, p, p['records'], p['blobs']) == d:
            good += 1
        else:
            bad += 1
            print(os.path.relpath(f, TAGS), 'differs') if bad < 6 else None
    print('identical %d, not parsed / different %d, without systems in event 0: %d' % (good, bad, none))


if __name__ == '__main__':
    main()
