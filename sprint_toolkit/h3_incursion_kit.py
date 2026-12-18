r"""Halo 3 Incursion KIT PASS, all nine levels (INCURSION_ALL_GAMES.md §5 Phase 2 step 3; user,
2026-12-18: "Prepare the maps and wait for my go on the rebuild").

What Sierra 117's tests A / B proved (h3_incursion_test.py), written into every level's kit files:
  * every CHARACTERS entry in the character palette and EVERY target's index in the designer zone
    `dz_enhancer`'s character list (every zone set loads dz_enhancer) -- so every species is
    resident in every zone set (010: 17 of 17 in 13 of 13);
  * an AIRBORNE COPY of every ground firing position (odst_fpos_airborne.ZonePlan: +3.0 wu, area runs
    rebuilt, 2048 per zone cap -> an even share). Sentinels fly on them with Movement Flags bit 15
    (patch time, not here); Drones fly on them as they are.
Both go into the scenario AND, where the level has one, its MASTER AI RESOURCE (010, 020, 030, 120:
`ai_resources\<lvl>_master.scenario_ai_resource` -- tool builds the AI data from it; a scenario-only
edit died on 010). 040 / 050 / 070 / 100 / 110 keep their AI in the scenario. Each file gets its own
copies (010's two held different firing positions).

NOTHING IS BUILT HERE. After the rebuild, tool has snapped the copies back onto the ground (ODST D0);
`h3_ship_map.py` makes them airborne again (h3_incursion_test.fix_airborne_map) as it ships a map,
and `--check-built` audits the built maps.

    python h3_incursion_kit.py                 # dry run, all nine
    python h3_incursion_kit.py 040_voi         # dry run, one level
    python h3_incursion_kit.py --write         # back up to E:, then write all nine
    python h3_incursion_kit.py --check-built   # after the rebuild: H3EK\maps (or --dir DIR)
"""
import argparse
import contextlib
import datetime
import io
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
import h3_loosetag as H                     # noqa: E402
import odst_fpos_airborne as F              # noqa: E402

BS = chr(92)
GAME = 'Halo 3'
EK = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'H3EK')
TAGS = os.path.join(EK, 'tags')
LEVELS = ('010_jungle', '020_base', '030_outskirts', '040_voi', '050_floodvoi', '070_waste',
          '100_citadel', '110_hc', '120_halo')
DZ = 'dz_enhancer'
BACKUP_ROOT = os.path.join('E:' + os.sep, 'HaloBackups', 'h3_incursion_kit')


def _c(folder, leaf=None):
    return BS.join(('objects', 'characters', folder, 'ai', leaf or folder))


#: every species' ranks the Incursion ladders draw on (INCURSION_ALL_GAMES.md §4.2), Human included.
#: Left out: bosses / story characters (chieftain armour, Johnson, Truth, Monitors, the Arbiter),
#: level-specific copies (*_no_grenade, brute_phantom, marine_pilot / wounded / no_trade_weapon),
#: never-fielded bases (floodcombat_base, flood_pureform).
CHARACTERS = (
    _c('grunt'), _c('grunt', 'grunt_major'), _c('grunt', 'grunt_heavy'), _c('grunt', 'grunt_ultra'),
    _c('jackal'), _c('jackal', 'jackal_major'), _c('jackal', 'jackal_sniper'),
    _c('brute'), _c('brute', 'brute_major'), _c('brute', 'brute_ultra'), _c('brute', 'brute_captain'),
    _c('brute', 'brute_captain_major'), _c('brute', 'brute_captain_ultra'), _c('brute', 'brute_bodyguard'),
    _c('brute', 'brute_jumppack'), _c('brute', 'brute_stalker'), _c('brute', 'brute_chieftain_weapon'),
    _c('bugger'), _c('bugger', 'bugger_major'),
    _c('hunter'),
    _c('elite'), _c('elite', 'elite_major'), _c('elite', 'elite_specops'), _c('elite', 'elite_specops_commander'),
    _c('flood_infection'), _c('floodcarrier', 'flood_carrier'), _c('floodcombat_human', 'flood_combat_human'),
    _c('floodcombat_elite'), _c('floodcombat_elite', 'floodcombat_elite_shielded'), _c('floodcombat_brute'),
    _c('flood_stalker', 'flood_pureform_stalker'), _c('flood_ranged', 'flood_pureform_ranged'),
    _c('flood_tank', 'flood_pureform_tank'),
    _c('sentinel_aggressor'), _c('sentinel_aggressor', 'sentinel_aggressor_major'),
    _c('sentinel_aggressor', 'sentinel_aggressor_captain'),
    _c('marine'), _c('marine', 'marine_female'), _c('marine', 'marine_sgt'), _c('marine', 'marine_odst'),
    _c('marine', 'marine_odst_sgt'),
)


def scenario_path(lvl):
    return os.path.join(TAGS, 'levels', 'solo', lvl, lvl + '.scenario')


def _ref(e):
    return e.subs['reference'].ref()[1].lower()


def editors_running():
    import odst_dz_enhancer as D
    return D.editors_running()


class Level(object):
    def __init__(self, lvl):
        self.lvl = lvl
        self.scn = H.LooseTag(scenario_path(lvl))
        r = self.scn.root
        self.res, self.res_paths, self.problems = [], [], []
        for e in r['scenario resources'][0]['ai resources'] if len(r['scenario resources']) else []:
            p = os.path.join(TAGS, e.subs['reference'].ref()[1] + '.scenario_ai_resource')
            try:
                t = H.LooseTag(p)
            except Exception as ex:            # 030's empty cinematic resource: no tgly chunk
                if os.path.exists(p):
                    self.problems.append('note: %s unreadable (%s) -- not an AI holder, left alone'
                                         % (os.path.basename(p), ex))
                continue
            if len(t.root['character palette']) or len(t.root['zones']):
                self.res.append(t)
                self.res_paths.append(p)
        pal = [_ref(e) for e in r['character palette']]
        for t, p in zip(self.res, self.res_paths):
            if [_ref(e) for e in t.root['character palette']] != pal:
                self.problems.append('PALETTE DIFFERS from the scenario: %s' % os.path.basename(p))
            if [z.get('name') for z in t.root['zones']] != [z.get('name') for z in r['zones']]:
                self.problems.append('ZONES DIFFER from the scenario: %s' % os.path.basename(p))
        names = [z.subs['name'].text() for z in r['designer zones']]
        self.di = names.index(DZ) if DZ in names else None
        if self.di is None:
            self.problems.append('PROBLEM: no designer zone %s' % DZ)
        else:
            un = [z.subs['name'].text() for z in r['zone sets'] if not z.get('required designer zones') >> self.di & 1]
            if un:
                self.problems.append('PROBLEM: %s not loaded by %s' % (DZ, ', '.join(un)))
        self.pal_before = len(pal)
        self.add = [c for c in CHARACTERS if c.lower() not in pal]
        final = pal + [c.lower() for c in self.add]
        if len(final) > r['character palette'].max_count:
            self.problems.append('PROBLEM: palette would hold %d' % len(final))
        cur = [e.get('palette index') for e in r['designer zones'][self.di].subs['character']] if self.di is not None else []
        self.dz_before = len(cur)
        self.dz_add = sorted({final.index(c.lower()) for c in CHARACTERS} - set(cur))
        self.plans = {'scenario': [F.ZonePlan(z) for z in r['zones']]}
        for t, p in zip(self.res, self.res_paths):
            self.plans[os.path.basename(p)] = [F.ZonePlan(z) for z in t.root['zones']]

    def blocking(self):
        return [p for p in self.problems if p.startswith(('PROBLEM', 'PALETTE', 'ZONES'))]

    def files(self):
        return [(self.scn, scenario_path(self.lvl))] + list(zip(self.res, self.res_paths))

    def apply(self):
        for t, _p in self.files():
            pal = t.root['character palette']
            for c in self.add:
                e = pal.append_copy(pal[0])
                e.set_ref('reference', 'char', c)
        dzc = self.scn.root['designer zones'][self.di].subs['character']
        for i in self.dz_add:
            dzc.append_new().set('palette index', i)
        copies = {k: sum(p.apply() for p in plans) for k, plans in self.plans.items()}
        for t, p in self.files():
            bad = F.check_runs(t)
            if bad:
                raise SystemExit('%s: area runs wrong after the copies -- nothing written:\n  %s'
                                 % (os.path.basename(p), '\n  '.join(bad[:10])))
        return copies

    def report(self):
        print('== %s' % self.lvl)
        print('   characters: palette %d -> %d (+%d), %s list %d -> %d'
              % (self.pal_before, self.pal_before + len(self.add), len(self.add), DZ, self.dz_before,
                 self.dz_before + len(self.dz_add)))
        print('   AI resources edited too: %s' % (', '.join(os.path.basename(p) for p in self.res_paths) or 'none (AI in the scenario)'))
        for k, plans in self.plans.items():
            c = sum(len(p.copies) for p in plans if not p.skip)
            g = sum(len(p.ground) for p in plans)
            capped = [p.name for p in plans if not p.skip and len(p.copies) < len(p.ground)]
            done = [p.name for p in plans if p.skip and 'already' in p.skip]
            print('   %-38s airborne copies %5d of %5d ground%s%s' % (
                k, c, g, ('  capped: ' + ', '.join(capped)) if capped else '',
                ('  ALREADY DONE: ' + ', '.join(done)) if done else ''))
        for p in self.problems:
            print('   %s' % p)


def check_built(d):
    """Each built map: every CHARACTERS tag resident (character + its biped) in every live zone set,
    and the zones' airborne / bad-run counts (h3_incursion_test.zone_counts)."""
    import species_census as S
    import h3_incursion_test as T
    ok_all = True
    for lvl in LEVELS:
        path = os.path.join(d, lvl + '.map')
        if not os.path.exists(path):
            print('== %s  no map in %s' % (lvl, d))
            ok_all = False
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            m = S.HP.open_map(path, GAME, readonly=True)
        res = S.Residency(m, GAME)
        tags = S._char_tags(m)
        n = len(res.sets_live)
        bad = []
        for c in CHARACTERS:
            tag = tags.get(c) or tags.get(c.lower())
            if not tag:
                bad.append('%s NOT IN MAP' % c.rsplit(BS, 1)[-1])
                continue
            cs, bs = res.sets_of('char', c), res.sets_of('bipd', S._unit(m, GAME, tag))
            both = cs & bs if (cs is not None and bs is not None) else cs
            if both is None or len(both) < n:
                bad.append('%s %s/%d' % (c.rsplit(BS, 1)[-1], '?' if both is None else len(both), n))
        hp, mm = T._open(path, readonly=True)
        zc = T.zone_counts(mm, hp)
        runs = sum(z[4] for z in zc)
        print('== %s  %s: %d characters, %d zone sets; positions %d (%d airborne); bad area runs %d'
              % (lvl, 'OK' if not bad and not runs else 'PROBLEMS', len(CHARACTERS), n,
                 sum(z[1] for z in zc), sum(z[2] for z in zc), runs))
        for b in bad:
            print('   %s' % b)
        ok_all = ok_all and not bad and not runs
    return ok_all


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('levels', nargs='*')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--check-built', action='store_true')
    ap.add_argument('--dir', default=os.path.join(EK, 'maps'))
    a = ap.parse_args(argv)
    if a.check_built:
        raise SystemExit(0 if check_built(a.dir) else 1)
    names = a.levels or list(LEVELS)
    for n in names:
        if n not in LEVELS:
            ap.error('%s is not a Halo 3 campaign level' % n)
    levels = [Level(n) for n in names]
    for lv in levels:
        lv.report()
    blocked = [lv.lvl for lv in levels if lv.blocking()]
    if not a.write:
        print('\ndry run%s' % ('' if not blocked else ' -- BLOCKED: ' + ', '.join(blocked)))
        return
    if blocked:
        raise SystemExit('nothing written: %s' % ', '.join(blocked))
    busy = editors_running()
    if busy:
        raise SystemExit('Kit programs running (%s): close them first.' % ', '.join(busy))
    dest = os.path.join(BACKUP_ROOT, datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    for lv in levels:
        d = os.path.join(dest, lv.lvl)
        os.makedirs(d, exist_ok=True)
        for _t, p in lv.files():
            shutil.copy2(p, os.path.join(d, os.path.basename(p)))
    print('\nbackup: %s' % dest)
    for lv in levels:
        copies = lv.apply()
        for t, p in lv.files():
            t.save(p)
        again = Level(lv.lvl)
        left = [c for c in CHARACTERS if c.lower() not in [_ref(e) for e in again.scn.root['character palette']]]
        for t2, p2 in again.files():
            bad = F.check_runs(t2)
            if bad:
                raise SystemExit('%s reads back wrong -- restore %s' % (p2, dest))
        print('%s written: +%d characters, %s; read back: %s'
              % (lv.lvl, len(lv.add), ', '.join('%s %d copies' % kv for kv in copies.items()),
                 'ok' if not left and not again.blocking() and not again.dz_add else
                 'PROBLEM (%s)' % (left or again.blocking() or again.dz_add)))


if __name__ == '__main__':
    main()
