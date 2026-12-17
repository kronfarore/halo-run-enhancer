r"""The HIRC container tree under one Wwise object of a Halo 4 bank (read-only): each node's id, type (2 sound, 5
random / sequence, 6 switch, 7 actor-mixer, 9 blend) and children, by the same parent link h4_wwise.extract_object
walks -- so the ids printed are the `obj_<hex id>` specs h2_port_sounds / h1_port_sounds `h4_bank` take.

The LightRifle (C4, 2026-12-15): its fire event's real sounds sit behind a SWITCH of two blends (Halo 1's finding);
the tree gave blend 0x286f00ae's four layers (0x02cce38e / 0x290abf0d / 0x33255688 + 0x3dcef1e9) = the scoped shot.

    python h4_wwise_tree.py homing_rifle_player 0x286f00ae [0x016f8196 ...]
"""
import struct
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h4_wwise as W  # noqa: E402


def tree(bank_name):
    p = W.read_pck(W.BANKS)
    b = W.bank_bytes(W.BANKS, p['banks'][W.fnv(bank_name)])
    objs = W.hirc(b)
    byid = {o: (t, d) for t, o, d in objs}
    containers = {o for t, o, _d in objs if t in (5, 6, 7, 9)}
    kids = {}
    for t, o, d in objs:
        if t in (2, 5, 6, 9):
            for i in range(len(d) - 3):
                v = struct.unpack_from('<I', d, i)[0]
                if v in containers and v != o:
                    kids.setdefault(v, []).append(o)
                    break
    return byid, kids


def show(byid, kids, o, depth=0):
    print('%s%08x type %s, %d child(ren)' % ('  ' * depth, o, byid.get(o, (None,))[0], len(kids.get(o, ()))))
    for v in kids.get(o, ()):
        show(byid, kids, v, depth + 1)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    byid, kids = tree(sys.argv[1])
    for oid in sys.argv[2:]:
        show(byid, kids, int(oid, 16))
        print()
