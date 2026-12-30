r"""Reach: is dz_enhancer required, and NOT forbidden, in every zone set of every level? (HREK source tags)

Each Reach zone set carries two designer-zone flag lists, `required designer zones` and
`forbidden designer zones`. Guerilla shows only the first in the place one looks; a zone that
was RENAMED dz_enhancer (m35 `empty`, m45 `dz_cov_elite_specops`, m60 `jetpack_elite`, m70
`dz_engineer`: those four levels hold 32 zones, the mask's limit) keeps its old forbidden bits.
2026-12-30 they were set in every zone set but the zone's original one; this cleared them.
m20's dz_enhancer, the tested one, is required in all and forbidden in none.

    blender --background --python reach_dz_zone_sets.py              # report
    blender --background --python reach_dz_zone_sets.py -- --write   # clear forbidden bits (backs up to E:)

Run it again before a Reach rebuild. Refuses while Sapien / Guerilla / tool run.
"""
import sys, os, shutil, datetime
WRITE = '--write' in sys.argv
sys.argv = [sys.argv[0], '--kit', 'reach']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h4_dz_add as D
if D.busy():
    raise SystemExit('busy: %s' % D.busy())
mb, T = D.bind()
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for lv in D.REACH_MAPS:
    p = os.path.join(D.TAGS, 'levels', 'solo', lv, lv + '.scenario')
    if WRITE:
        dst = os.path.join(r'E:\HaloBackups\reach_dz_forbidden', stamp, lv + '.scenario')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(p, dst)
    with T(path=p) as t:
        f = t.tag.Fields
        dzs = D._block(f, 'designer zones')
        names = [D._sid(next(s for s in dzs.Elements[i].Fields if s.FieldName == 'name')) for i in range(dzs.Elements.Count)]
        if 'dz_enhancer' not in names:
            print('==', lv, 'NO dz_enhancer (%d zones)' % len(names)); continue
        k = names.index('dz_enhancer')
        zs = D._block(f, 'zone sets')
        noreq, forb = [], []
        for i in range(zs.Elements.Count):
            e = zs.Elements[i]
            req = next(s for s in e.Fields if s.FieldName == 'required designer zones')
            fb = next(s for s in e.Fields if s.FieldName == 'forbidden designer zones')
            if not (int(req.Value) >> k & 1):
                noreq.append(i)
            v = int(fb.Value)
            if v >> k & 1:
                forb.append(i)
                if WRITE:
                    nv = v & ~(1 << k)
                    try:
                        fb.Value = nv
                    except Exception:
                        fb.Value = nv - (1 << 32) if nv >= 1 << 31 else nv
        print('== %s dz_enhancer %d: %d zone sets, not required in %s, forbidden in %d %s' % (
            lv, k, zs.Elements.Count, noreq or 'none', len(forb), 'CLEARED' if WRITE and forb else ''))
        if WRITE and forb:
            t.tag.Save()
            t.tag_has_changes = False
if WRITE:
    print('backup', os.path.join(r'E:\HaloBackups\reach_dz_forbidden', stamp))
