r"""Prepare the ODST KIT BUILDS and ship them as the enhancer's baselines.

prepare_map.prepare()'s one-time steps -- residency for every weapon and equipment piece
with geometry, the HUD repoint for weapons ODST never shipped a chud for, and a palette
slot for every weapon -- run on `H3ODSTEK\maps\<map>.map` and the result is written to
the baseline store (E:\HaloBaselines\halo3odst\maps) and its F: copy
(F:\HaloBaselines\halo3odst\maps). The live map in halo3odst\maps is never opened or
written: the next patch writes it from the baseline. First used 2026-11-13 (from a
scratchpad), again 2026-11-26 after odst_dz_enhancer.py filled every level.

The prepared map is saved to a temp folder and checked (prepare_map.report +
equipment_report) BEFORE anything is copied, so a map that is not READY never replaces
a baseline. `--write` backs the current baselines up first (E:\HaloBackups).

A BASELINE MUST NOT CARRY A GROWN BLOCK (review U8, item E1). The nine baselines of
2026-12-17 each did: the palette step grew the Weapon Palette for assault_bomb, ball and
flag, and the old halo_patch._h3_reserve put the grown palette INSIDE a live array of the
sound gestalt (the Sound Dialogue Info of sound\dsp_effects\radio_static\radio_loop\in),
where every map patched from those baselines then started. So, since 2026-12-26:

  * the three multiplayer objects are left out of the palette step (the user's decision,
    2026-12-25: "prepare them again from the kit builds with the three multiplayer objects
    left out"). The enhancer never offers them and nothing indexes them. Since review N19
    (the user, 2026-12-29: "Take them out, save some space.") they are left out of the
    residency and the HUD step as well, and the verdict table does not judge them; the
    nine baselines carry them until they are prepared again.
  * a level on which the preparation asked for space at all is HELD: it stays in the temp
    folder and replaces no baseline. With the corrected helper such a block lies at the
    end of a partition, which is safe -- but a baseline that carries one costs every later
    patch that partition's free space (the patcher measures the free ends on the map as
    loaded). `--allow-reserve` ships it anyway, once that has been weighed.
  * the prepared map must pass the structure check (map_overlap_check: no two structures
    on the same bytes) before it replaces anything, and the copies are compared with it.

    python odst_prepare_baselines.py --compare h100 sc100      old baseline vs kit build
    python odst_prepare_baselines.py --prepare h100 sc100      prepare + check, ship NOTHING
    python odst_prepare_baselines.py --write h100 sc100 ...    prepare, check, back up, ship
    python odst_prepare_baselines.py --write --all
"""
import argparse
import contextlib
import datetime
import hashlib
import io
import os
import shutil
import sys

TK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TK)
sys.path.insert(0, os.path.dirname(TK))
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
import prepare_map as P                                    # noqa: E402

HP, Z, EK, V = P.HP, P.Z, P.EK, P.V
# F:\HaloBaselines mirrors the MCC install (<game>\maps), so each game folder can be
# copied over MCC's as it is (user, 2026-12-14); the scratch folder stays outside it
F_DIR = r'F:\HaloBaselines\halo3odst\maps'
OUT = r'F:\_odst_prepared_tmp'
BACKUP_ROOT = r'E:\HaloBackups'
LEVELS = ('h100', 'sc100', 'sc110', 'sc120', 'sc130', 'sc140', 'sc150', 'l200', 'l300')
# Not given a Weapon Palette entry (see the module docstring): multiplayer objects the kit
# builds carry with a first-person model, which is all `prepare_map.present` asks for.
# One list for both preparing tools.
NOT_PLACEABLE = P.NOT_PLACEABLE


def kit(name):
    return os.path.join(EK.EK, 'maps', name + '.map')


def baseline(name):
    return V.baseline_for(P.GAME, os.path.join(EK.GAME, name + '.map'))


def f_copy(name):
    """The F: copy, matched case-insensitively (F: holds `L200.map`)."""
    want = os.path.basename(baseline(name)).lower()
    if os.path.isdir(F_DIR):
        for fn in os.listdir(F_DIR):
            if fn.lower() == want:
                return os.path.join(F_DIR, fn)
    return os.path.join(F_DIR, os.path.basename(baseline(name)))


def summary(path):
    with contextlib.redirect_stdout(io.StringIO()):
        m = HP.open_map(path, P.GAME)
    zb = Z._zone_tag(m)['base']
    ok, missing = P.present(m, zb)
    return m, zb, sorted(ok), sorted(missing)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 24), b''):
            h.update(chunk)
    return h.hexdigest()


def prepare(name, allow_reserve=False):
    """prepare_map.prepare()'s steps on the kit build -> (temp path, READY?).

    READY also needs: no space was asked of halo_patch._h3_reserve (unless
    `allow_reserve`), and the saved map holds no two structures on the same bytes."""
    m, zb, ok, missing = summary(kit(name))
    print('  kit build: %d weapons with geometry, %d without %s'
          % (len(ok), len(missing), missing))
    lay = HP._MAP_WEAPONS[P.GAME]
    scnr = HP._scnr_base(m)
    poff, pes = lay['palette']
    pc, pbase = max(0, m.i32(scnr + poff)), HP._block_base(m, scnr + poff)
    wanted = [str(HP._tag_name_by_id(m, m.u32(pbase + i * pes + 0xC)) or '')
              .rsplit('\\', 1)[-1] for i in range(pc)]
    # the three multiplayer objects are left out of every step (prepare_map.NOT_PLACEABLE;
    # the user, 2026-12-29, review N19): both parts of the residency list, the HUD step,
    # the palette -- and the verdict table below does not judge them
    kept = [w for w in ok if w.lower() not in NOT_PLACEABLE]
    wanted = [w for w in wanted if w and w.lower() not in NOT_PLACEABLE] + kept
    added = 0
    for w in wanted:
        r = Z.load_always(m, zb, w, only_resolved=True)
        added += r.get('tags_added', 0) if r.get('ok') else 0
    owned = Z.chunks_by_tag(m, zb)
    eqip = []
    for t in m.tags:
        if t.get('class') != 'eqip' or not t.get('name'):
            continue
        base = str(t['name']).rsplit('\\', 1)[-1]
        stem = base[:-10] if base.endswith('_equipment') else base
        models = [x for x in m.tags if x['class'] == 'mode'
                  and stem.lower() in (x.get('name') or '').lower()]
        if any(owned.get(x['index']) for x in models):
            eqip.append(base)
    for e in sorted(set(eqip)):
        r = Z.load_always(m, zb, e, only_resolved=True, cls='eqip')
        added += r.get('tags_added', 0) if r.get('ok') else 0
    print('  residency: %d weapon(s), %d equipment, %d tag bit(s) added'
          % (len(wanted), len(set(eqip)), added))
    P.fix_huds(m, kept, None)
    left_out = [w for w in ok if w.lower() in NOT_PLACEABLE]
    P.make_placeable(m, kept)
    if left_out:
        print('    left out on purpose (no residency, no HUD, no palette slot): %s'
              % ', '.join(left_out))
    # _h3_reserve creates this list at its FIRST call, granted or refused: None means that
    # neither reserving path of the preparation (clone_chud, grow_palette) asked for space
    reserved = getattr(m, '_h3_reserved', None)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, name + '.map')
    m.save(out)
    # airborne copies of the firing positions (odst_fpos_airborne.py): tool gives them the
    # sector below them at build time, so they are made airborne again here; a level
    # without copies is left as it is
    import odst_fpos_airborne as FA
    fixed, had = FA.fix_built(out, out)
    print('  airborne firing-position copies: %d made airborne, %d already were' % (fixed, had))
    m2, zb2, ok2, miss2 = summary(out)
    good = P.report(m2, zb2, [w for w in ok2 if w.lower() not in NOT_PLACEABLE])
    eq_ok, _ = P.equipment_report(m2, zb2)
    good = good and eq_ok and not miss2
    if reserved is not None:
        print('  !! the preparation asked for space to grow a block (%d region(s) handed out: '
              '%s): %s' % (len(reserved), ', '.join('%#x..%#x' % r for r in reserved) or 'none',
                           'shipped all the same (--allow-reserve)' if allow_reserve else
                           'HELD, see the module docstring'))
        good = good and allow_reserve
    import map_overlap_check as OC
    chk = OC.check(out, P.GAME)
    w = chk['walk']
    print('  structure check: %d walked structures, %d sharing bytes with another'
          % (len(w.S), len(chk['pairs'])))
    for i, j in chk['pairs'][:8]:
        lo = max(w.S[i], w.S[j])
        print('    !! %s' % w.describe(i, lo))
        print('       %s' % w.describe(j, lo))
    good = good and not chk['pairs']
    del chk, w
    print('  %s: %s' % (name, 'READY' if good else 'NEEDS ATTENTION'))
    return out, good


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--compare', action='store_true')
    g.add_argument('--prepare', action='store_true',
                   help='prepare and check into %s; ship nothing' % OUT)
    g.add_argument('--write', action='store_true')
    ap.add_argument('maps', nargs='*')
    ap.add_argument('--all', action='store_true', help='all nine levels')
    ap.add_argument('--allow-reserve', action='store_true',
                    help='ship a level although its preparation grew a block (it then '
                         'carries that block at the end of a partition for good)')
    a = ap.parse_args(argv)
    names = list(LEVELS) if a.all else a.maps
    if not names:
        ap.error('name at least one map, or pass --all')
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bdir = os.path.join(BACKUP_ROOT, 'odst_baselines_before_%s' % stamp)
    results = {}
    for n in names:
        print('=== %s ===' % n)
        if a.compare:
            _, _, ok_old, miss_old = summary(baseline(n))
            _, _, ok_new, miss_new = summary(kit(n))
            print('  old baseline: %d with geometry; kit build: %d'
                  % (len(ok_old), len(ok_new)))
            print('  only in old:', sorted(set(ok_old) - set(ok_new)))
            print('  only in kit:', sorted(set(ok_new) - set(ok_old)))
            print('  missing geometry (old / kit):', miss_old, miss_new)
            results[n] = True
            continue
        out, good = prepare(n, a.allow_reserve)
        results[n] = good
        if not good:
            print('  NOT written to the baselines (left at %s)' % out)
            continue
        if a.prepare:
            print('  prepared and checked; left at %s' % out)
            continue
        dst, fdst = baseline(n), f_copy(n)
        for src, sub in ((dst, 'E'), (fdst, 'F')):
            if os.path.exists(src):
                os.makedirs(os.path.join(bdir, sub), exist_ok=True)
                shutil.copy2(src, os.path.join(bdir, sub, os.path.basename(src)))
        shutil.copy2(out, dst)
        print('  baseline ->', dst)
        os.makedirs(F_DIR, exist_ok=True)
        shutil.copy2(out, fdst)
        print('  F: copy  ->', fdst)
        want = sha256(out)
        wrong = [p for p in (dst, fdst) if sha256(p) != want]
        if wrong:
            print('  !! NOT the prepared map after the copy: %s (the prepared map stays at %s, '
                  'the old files are in %s)' % (', '.join(wrong), out, bdir))
            results[n] = False
            continue
        print('  both copies are the prepared map (sha256 %s)' % want[:16])
        os.remove(out)
    if a.write:
        print('\nold baselines backed up to %s' % bdir)
    print('summary: ' + ', '.join('%s %s' % (n, 'ready' if g else 'NEEDS ATTENTION')
                                  for n, g in results.items()))
    return 0 if all(results.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
