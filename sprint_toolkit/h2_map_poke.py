r"""Find and poke float triples in a BUILT Halo 2 map, in place -- a test without a rebuild.

The Focus Rifle (B7, boots 10-12, 2026-12-03): the beam start was 'moved' through the barrel's first-person
offset for eight boots with no visible change. Three pokes on the staged Sacred Icon map in ONE boot settled what
draws it: the WORLD model's primary_trigger up, the FIRST-PERSON model's left, the haze arc's colour green as the
control that the edit reached the game ('green, and moved to the left of the gun' = the FP marker). Then the FP
marker was calibrated by poke (+0.03 = 'the exact position') before the kit change and the one rebuild.

    python h2_map_poke.py <map> --find 0.371055,0.00355,0.038802      every hit (+-2e-6), with the tag that holds it
    python h2_map_poke.py <map> --at 0x29915CB4 --expect x,y,z --set x,y,z   [--write]
    python h2_map_poke.py <map> --at 0x299136E8 --expect-hex 0a2004048c192800 --set-hex 0a20040400ff0000 [--write]
    python h2_map_poke.py <map> --checksum                             stored vs computed header checksum

Notes:
* MCC re-reads the map when the LEVEL starts (leave the level, not MCC: memory halo-mcc-only-blocks-dlls); a level
  running in MCC locks the file.
* MCC does not check the header checksum (a stale one loaded, boot 10); --write refreshes it anyway (XOR of every
  u32 after the 0x380 header, as halo2_map.update_checksum, numpy-fast).
* A staged test map is a copy (h2_port_test_map --stage); --restore puts the live map back. Never poke a live map
  that has no backup.
* Floats print to 6 places in tool's XML: --find matches within 2e-6, so pass the XML's values.
"""
import argparse
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import halo2_map  # noqa: E402

HDR = halo2_map.Halo2Map.HEADER_SIZE        # 0x380


def checksum(f):
    f.seek(HDR)
    body = f.read()
    whole = len(body) - len(body) % 4
    cs = int(np.bitwise_xor.reduce(np.frombuffer(body[:whole], dtype='<u4')))
    if len(body) % 4:
        cs ^= int.from_bytes(body[whole:].ljust(4, b'\0'), 'little')
    return cs


def floats(s):
    return tuple(float(v) for v in s.split(','))


def find(path, want, tol=2e-6):
    m = halo2_map.Halo2Map(path, readonly=True)
    spans = sorted((t['base'], t['base'] + max(t['size'], 0), t['class'], t['name'])
                   for t in m.tags if t['base'] is not None)

    def owner(off):
        for b, e, c, n in spans:
            if b <= off < e:
                return '%s %s +0x%X' % (c, n, off - b)
        return '(no tag)'
    buf = memoryview(m.data)
    k = len(want)
    hits = []
    for al in range(4):
        n = (len(buf) - al) // 4
        a = np.frombuffer(buf[al:al + n * 4], dtype='<f4')
        with np.errstate(invalid='ignore'):
            ok = np.ones(n - k + 1, bool)
            for j, w in enumerate(want):
                ok &= np.abs(a[j:n - k + 1 + j] - w) < tol
        for i in np.nonzero(ok)[0]:
            off = al + int(i) * 4
            hits.append((off, tuple(float(v) for v in a[i:i + k]), owner(off)))
    return sorted(hits)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('map')
    ap.add_argument('--find')
    ap.add_argument('--tol', type=float, default=2e-6, help='--find match per float (the Scattershot, C5: a marker '
                    'z of 0.0544 sat at 0.0544000007 and x at 0.357612 -- 1e-3 finds a value read off a tool)')
    ap.add_argument('--at')
    ap.add_argument('--expect')
    ap.add_argument('--set')
    ap.add_argument('--expect-hex')
    ap.add_argument('--set-hex')
    ap.add_argument('--checksum', action='store_true')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args()
    if a.find:
        for off, vals, own in find(a.map, floats(a.find), a.tol):
            print('0x%08X  %s  %s' % (off, ','.join('%.9g' % v for v in vals), own))   # 9 digits: pass back to --expect
        return
    if a.checksum:
        with open(a.map, 'rb') as f:
            f.seek(0x2F8)
            print('stored 0x%08X computed 0x%08X' % (struct.unpack('<I', f.read(4))[0], checksum(f)))
        return
    if not a.at:
        raise SystemExit(__doc__)
    at = int(a.at, 0)
    if a.set:
        old = struct.pack('<%df' % len(floats(a.expect)), *floats(a.expect)) if a.expect else None
        new = struct.pack('<%df' % len(floats(a.set)), *floats(a.set))
    else:
        old = bytes.fromhex(a.expect_hex) if a.expect_hex else None
        new = bytes.fromhex(a.set_hex)
    with open(a.map, 'r+b' if a.write else 'rb') as f:
        f.seek(at)
        cur = f.read(len(new))
        if cur == new:
            print('0x%08X already %s' % (at, new.hex()))
            return
        if old is not None and cur != old:
            raise SystemExit('0x%08X holds %s, not the expected %s -- nothing written' % (at, cur.hex(), old.hex()))
        if not a.write:
            print('0x%08X %s -> %s (dry run; --write)' % (at, cur.hex(), new.hex()))
            return
        f.seek(at)
        f.write(new)
        cs = checksum(f)
        f.seek(0x2F8)
        f.write(struct.pack('<I', cs))
        print('0x%08X %s -> %s, checksum 0x%08X' % (at, cur.hex(), new.hex(), cs))


if __name__ == '__main__':
    main()
