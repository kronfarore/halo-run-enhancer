r"""Halo Reach INCURSION kit pass (INCURSION_ALL_GAMES.md §4.4; tests A-D on ONI Sword Base, 2026-12-29):
every Reach species on every level -- the 34 enemy and Human characters below go into each level's
character palette and its `dz_enhancer` designer zone, through `h4_dz_add.py --kit reach`
(ManagedBlam in Blender, bound to HREK; h3_loosetag cannot read Reach scenarios).

    python reach_incursion_kit.py                      # dry run, all ten levels
    python reach_incursion_kit.py m20 m30 --write      # write (h4_dz_add backs every scenario up on E:)
    python reach_incursion_kit.py --check-built [--dir F:\...\HREK\maps]   # residency in built maps

THE USER'S PART, as for ODST (their decision 2026-11-26): the `dz_enhancer` designer zone, the
enhancer_marker1/2 placements and the dz_enhancer tick in every zone set are made by hand in the
editing kit; this script fills the zone. A level without the zone is skipped and reported. On
2026-12-29 only m20 has one.

REBUILD: not before the weekend (user, 2026-12-29: "Reach won't need to be rebuild until the
weekend."). Each changed level then builds with HREK tool (`levels\solo\<lvl>\<lvl>`), and
`--check-built` must show every character resident in every zone set before the build becomes a
baseline (map_overlap_check.py first, as for Halo 4).

What the tests showed and what patch time still owes (not this script): kept weapons a species'
graph refuses must be TAUGHT (h3_enemy_weapons.teach -- unarmed Brutes in test A); Engineers only
use airborne firing positions (Movement Flags bit 17) and Sword Base's courtyard has one -- test B's
half-lift moved them; teams that fight the Covenant: mule 5, spare 6 (Insurrection), covenant_player
7; team Brute 4 is allied with it.
"""
import argparse
import contextlib
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
BS = chr(92)
GAME = 'Halo Reach'
HREK = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'HREK')
BLENDER = os.path.join('F:' + os.sep, 'Tools', 'blender-5.2.2-windows-x64', 'blender.exe')
LEVELS = ('m10', 'm20', 'm30', 'm35', 'm45', 'm50', 'm52', 'm60', 'm70', 'm70_bonus')

#: folder -> character leaves (§4.4 species and draft ladders; story, pilot, named and cinematic
#: characters left out)
SPECIES = (
    ('grunt', ('grunt', 'grunt_major', 'grunt_heavy', 'grunt_specops', 'grunt_ultra')),
    ('jackal', ('jackal', 'jackal_major', 'jackal_sniper', 'skirmisher', 'skirmisher_major',
                'skirmisher_commando', 'skirmisher_champion', 'skirmisher_murmillone')),
    ('elite', ('elite', 'elite_officer', 'elite_specops', 'elite_ultra', 'elite_general', 'elite_jetpack')),
    ('brute', ('brute', 'brute_captain', 'brute_chieftain_armor', 'brute_chieftain_weapon')),
    ('bugger', ('bugger', 'bugger_major', 'bugger_captain', 'bugger_captain_major', 'bugger_ultra')),
    ('hunter', ('hunter',)),
    ('engineer', ('engineer',)),
    ('marine', ('trooper', 'trooper_sgt', 'trooper_odst', 'trooper_odst_jetpack')),
)
CHARACTERS = tuple(BS.join(('objects', 'characters', f, 'ai', leaf)) for f, ls in SPECIES for leaf in ls)


def dz_add(levels, write):
    """h4_dz_add over `levels`; returns its output (its report also goes to reports/h4_dz_add.txt)."""
    args = [BLENDER, '--background', '--python', os.path.join(HERE, 'h4_dz_add.py'), '--',
            '--kit', 'reach', '--kind', 'character', '--maps', ','.join(levels),
            '--tags', ','.join(c + '.character' for c in CHARACTERS)] + (['--write'] if write else [])
    r = subprocess.run(args, capture_output=True, text=True, cwd=HERE)
    return r.returncode, r.stdout + r.stderr


def summarise(out, levels):
    """Per level: skipped (no zone) or what each character needs."""
    per = {lvl: {'skip': None, 'add': 0, 'held': 0} for lvl in levels}
    for line in out.splitlines():
        parts = line.split(None, 1)
        if len(parts) < 2 or parts[0] not in per:
            continue
        lvl, rest = parts
        if rest.startswith('SKIP'):
            per[lvl]['skip'] = rest
        elif 'already holds' in rest:
            per[lvl]['held'] += 1
        elif 'would add' in rest or 'adding' in rest:
            per[lvl]['add'] += 1
    for lvl in levels:
        p = per[lvl]
        if p['skip']:
            print('%-10s %s -- the zone, the markers and the ticks are the user\'s part' % (lvl, p['skip']))
        else:
            print('%-10s %d of %d characters to add, %d held already' % (lvl, p['add'], len(CHARACTERS), p['held']))
    return per


def check_built(d):
    import species_census as S
    bad = 0
    for lvl in LEVELS:
        path = os.path.join(d, lvl + '.map')
        if not os.path.exists(path):
            print('%-10s no map in %s' % (lvl, d))
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            m = S.HP.open_map(path, GAME, readonly=True)
        res, tags = S.Residency(m, GAME), S._char_tags(m)
        n = len(res.sets_live)
        short = []
        for c in CHARACTERS:
            tag = tags.get(c) or tags.get(c.lower())
            if not tag:
                short.append('%s not in map' % c.rsplit(BS, 1)[-1])
                continue
            cs, bs = res.sets_of('char', c), res.sets_of('bipd', S._unit(m, GAME, tag))
            both = cs & bs if (cs is not None and bs is not None) else cs
            if both is None or len(both) < n:
                short.append('%s %s/%d' % (c.rsplit(BS, 1)[-1], '?' if both is None else len(both), n))
        bad += bool(short)
        print('%-10s %s' % (lvl, 'ALL %d resident in all %d zone sets' % (len(CHARACTERS), n) if not short
                            else 'SHORT: ' + ', '.join(short)))
    print('ALL OK' if not bad else '%d level(s) short' % bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('levels', nargs='*')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--check-built', action='store_true')
    ap.add_argument('--dir', default=os.path.join(HREK, 'maps'))
    a = ap.parse_args()
    if a.check_built:
        check_built(a.dir)
        return
    levels = a.levels or list(LEVELS)
    unknown = [lvl for lvl in levels if lvl not in LEVELS]
    if unknown:
        raise SystemExit('unknown level(s): %s' % ', '.join(unknown))
    code, out = dz_add(levels, a.write)
    if code or 'Traceback' in out:
        print(out[-4000:])
        raise SystemExit('h4_dz_add failed (exit %s)' % code)
    print('%s: %d characters, %s' % ('WRITE' if a.write else 'dry run', len(CHARACTERS), ', '.join(levels)))
    summarise(out, levels)


if __name__ == '__main__':
    main()
