r"""How far a render JMS's glow / decal material sits OFF the body: does it need h2_port_geometry `decal_lift`?

    python h2_decal_gap.py <render.jms> [--material 0] [--under 0.06]

Each vertex of the material against the nearest vertex of every OTHER material (a 1-unit grid hash), in JMS units:
p10 / p50 / p90 / max and the share under --under. C4 (the LightRifle: 0-0.5 mm off the body, z-fighting at a distance)
and C5 (the Scattershot: 0.7 mm, 47 % under 0.6 mm) both needed `decal_lift` 0.06 -- the rule since C5: lift any glow
surface that rides the body. --material takes the JMS material index or a substring of its name. Read-only.
"""
import argparse
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_jms                                                      # noqa: E402


def gaps(j, mat):
    own, other = set(), set()
    for m, (a, b, c) in j.tris:
        (own if m == mat else other).update((a, b, c))
    grid = {}
    for i in other - own:
        p = j.verts[i].pos
        grid.setdefault(tuple(int(math.floor(x)) for x in p), []).append(p)
    out = []
    for i in own:
        p = j.verts[i].pos
        k = tuple(int(math.floor(x)) for x in p)
        best = float('inf')
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        best = min(best, math.dist(p, q))
        out.append(best)
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('jms')
    ap.add_argument('--material', default='0', help='index, or a substring of the material name')
    ap.add_argument('--under', type=float, default=0.06, help='JMS units (the decal_lift the ports use)')
    a = ap.parse_args()
    j = h2_jms.read(a.jms)
    names = [getattr(m, 'name', str(m)) for m in getattr(j, 'materials', [])]
    if a.material.isdigit():
        mat = int(a.material)
    else:
        hit = [i for i, n in enumerate(names) if a.material.lower() in str(n).lower()]
        if len(hit) != 1:
            raise SystemExit('--material %r matches %s of %s' % (a.material, hit, names))
        mat = hit[0]
    ds = [d for d in gaps(j, mat) if d != float('inf')]
    if not ds:
        raise SystemExit('material %d: no vertices near another material (or none at all)' % mat)
    n = len(ds)
    print('%s  material %d %s: %d vertices; distance to the nearest other-material vertex (JMS units): '
          'p10 %.3f  p50 %.3f  p90 %.3f  max %.3f;  %.0f %% under %.3f'
          % (os.path.basename(a.jms), mat, names[mat] if mat < len(names) else '', n, ds[n // 10], ds[n // 2],
             ds[9 * n // 10], ds[-1], 100.0 * sum(1 for d in ds if d < a.under) / n, a.under))


if __name__ == '__main__':
    main()
