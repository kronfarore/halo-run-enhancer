r"""Find the `anchor` for a Halo 2 port field that still reads ZERO (read-only).

    python h2_field_anchor.py <port tag> <field> --ref <tag where that field is NOT zero>
                              [--block barrels] [--index 0] [--nth 0] [--span 8]
    (tags H2EK tags-relative or absolute, with extension)

h2_tagfield finds a field by its value, so a field that reads 0 in the port (a clone donor's zero run) cannot be
found: h2_port_numbers needs `{'anchor': (neighbour, delta)}` -- the field sits `delta` bytes from a NON-ZERO
neighbour of the same struct, and pin() proves it with a probe at write time. This measures the delta on another
tag of the same group where the field is non-zero, for every neighbour that is non-zero in the PORT, nearest first.
The Suppressor (C2, 2026-12-08) needed two, measured by hand: the shard's acceleration range (on the Concussion
Rifle's bolt: final velocity +12) and the barrel's first person offset (on the Focus Rifle: illumination recovery
time -52).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_tagfield as tf  # noqa: E402

TAGS = os.path.join(tf.H2EK, 'tags')


def _path(p):
    return p if os.path.isabs(p) else os.path.join(TAGS, p)


def _nth(rows, k):
    """How many rows of the same block element and name come before row k (h2_tagfield's `nth`)."""
    b, i, n = rows[k][0], rows[k][1], rows[k][2]
    return sum(1 for r in rows[:k] if (r[0], r[1], r[2]) == (b, i, n))


def anchors(port, field, ref, block='', index=0, nth=0, span=8):
    """[(neighbour, nth, delta, port value)] nearest first; delta = field offset - neighbour offset."""
    port, ref = _path(port), _path(ref)
    rows = tf.read_all(tf.export(port), indices=True)
    row = tf.pick(rows, field, block, index, nth)
    if any(tf._numbers(row[4])):
        print('   %s reads %s in the port: h2_tagfield finds it by its value, no anchor needed'
              % (field, row[4].splitlines()[0]))
        return []
    k = rows.index(row)
    at = tf.offset_of(ref, field, block, index, nth, verbose=False)
    out = []
    lo, hi = max(0, k - span), min(len(rows), k + span + 1)
    for j in range(lo, hi):
        r = rows[j]
        if j == k or (r[0], r[1]) != (row[0], row[1]) or r[3] not in tf.SCALARS:
            continue
        if not any(tf._numbers(r[4])):
            continue                    # zero in the port: pin() could not find it either
        try:
            o = tf.offset_of(ref, r[2], block, index, _nth(rows, j), verbose=False)
        except Exception as e:          # zero on the reference, or not unique there
            print('   %-40s (not measurable on the reference: %s)' % (r[2], str(e)[:70]))
            continue
        out.append((r[2], _nth(rows, j), at - o, r[4].splitlines()[0]))
    out.sort(key=lambda a: abs(a[2]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('port')
    ap.add_argument('field')
    ap.add_argument('--ref', required=True)
    ap.add_argument('--block', default='')
    ap.add_argument('--index', type=int, default=0)
    ap.add_argument('--nth', type=int, default=0)
    ap.add_argument('--span', type=int, default=8, help='rows either side of the field to try')
    a = ap.parse_args()
    res = anchors(a.port, a.field, a.ref, a.block, a.index, a.nth, a.span)
    for name, n, d, v in res:
        print('   %-40s nth %d  delta %+5d   (port value %s)' % (name, n, d, v))
    if res:
        name, n, d, _ = res[0]
        if n:
            print('   NOTE: the nearest anchor is nth %d -- pin() takes an anchor at nth 0; pick an nth-0 row' % n)
        print("suggested: {'anchor': (%r, %d)}" % (name, d))


if __name__ == '__main__':
    main()
