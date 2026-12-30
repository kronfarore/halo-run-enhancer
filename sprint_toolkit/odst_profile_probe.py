r"""Settle how ODST hands starting weapons to co-op players. Needs two players, one
start, no checkpoint.

WHAT IT IS STILL FOR (review N4, 2026-12-30)
--------------------------------------------
The enhancer writes no pick into a starting profile any more: the starting weapons are
placed at the enhancer markers, and in ODST every player profile is emptied. So the
answer of this probe no longer decides what the patcher writes, and the two things it
was written to choose between are gone from the enhancer: the route that put player
1's pick into Primary and player 2's into Secondary of one profile, and the option
`odst_profiles_by_insertion` with halo_patch.odst_profile_for behind it. It is kept as
what it is, a way to SEE which profile each co-op player reads -- nobody has seen that
in the game -- and it writes its two weapons itself now, through the patcher's slot
primitive. (The call it used before, into the enhancer's profile writer, never reached
profile 1 in ODST: that writer kept profile 0 only.)

THE QUESTION
------------
Two models are consistent with everything the map files say:

  SHARED   the two co-op players read the SAME profile, Primary and Secondary. It was
           the likeliest explanation for "every profile had both weapons" while the
           enhancer still wrote both picks into one profile.

  PER-PLAYER  each player reads their OWN profile -- player i gets profile
           (insertion ordinal * 4 + i). This is what the profile NAMES imply: ONI Alpha
           Site calls its first four Player / odst02 / odst03 / odst04.

THE PROBE
---------
Writes an unmistakable pair into the two profiles of insertion point 0:

    profile 0   Primary = weapon A     Secondary = (emptied)
    profile 1   Primary = weapon B     Secondary = (emptied)

Then start the level in two-player co-op and look at what each player is HOLDING at
the very first frame, before touching anything.

    player 1 has A and player 2 has B      -> PER-PLAYER. The stride's player axis is
                                              real.
    both players have A                    -> SHARED. Profiles are not per-player.
    both players have A and B (two guns)   -> SHARED, and the secondary emptying did
                                              not take -- rerun with --keep-secondary
                                              to see which slot each weapon came from.
    player 1 has A, player 2 has nothing   -> PER-PLAYER, but profile 1's weapon did
                                              not resolve on this map; try --a/--b with
                                              two weapons this level definitely stocks.

Nothing here tests the INSERTION axis (whether the second insertion point uses
profiles 4-7). That needs playing to a checkpoint and reverting, and it only matters
once the player axis is settled -- if this probe says SHARED, the insertion axis is
moot.

SAFETY
------
Patches a copy by default and tells you where it is. `--in-place` writes the real map,
making the usual `.bak` first if there isn't one, so the Enhancer's own restore still
works. Never run it against a map while MCC is open.

Usage:
    python sprint_toolkit/odst_profile_probe.py sc100
    python sprint_toolkit/odst_profile_probe.py sc100 --in-place
    python sprint_toolkit/odst_profile_probe.py l300 --a rocket_launcher --b sniper_rifle
    python sprint_toolkit/odst_profile_probe.py sc100 --show      # read, write nothing
"""
import argparse
import json
import os
import shutil
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_TOOL = os.path.dirname(_HERE)
os.chdir(_TOOL)
sys.path.insert(0, _TOOL)

import halo_patch as hp                                          # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_vault as V                                            # noqa: E402

GAME = 'Halo 3: ODST'
SUBDIRS = ['ODSTMCC', 'ODST']
CFG = json.load(open('settings.json', encoding='utf-8'))
ROOT = CFG.get('mcc_root') or (
    r'C:\Program Files (x86)\Steam\steamapps\common\Halo The Master Chief Collection')
MAPS = os.path.join(ROOT, 'halo3odst', 'maps')

# Two weapons that look nothing alike in the HUD or in the hands, so the answer is
# readable from a screenshot rather than from a weapon name in a menu.
DEFAULT_A = 'rocket_launcher'
DEFAULT_B = 'sniper_rifle'

WEAP_DIRS = ('rifle', 'pistol', 'support_high', 'support_low', 'melee', 'multiplayer')


def find_weapon(m, short):
    """The full weap tag path for a weapon basename on this map, or None."""
    for p, _ in m.find_tags('weap', '*'):
        if p.rsplit(chr(92), 1)[-1] == short:
            return 'weap ' + p
    return None


def write_primary(m, registry, slots, idx, tag, empty_secondary):
    """Weapon `tag` ('weap <path>') into the Primary slot of profile `idx`, with the
    weapon's own full magazines; the Secondary emptied when asked. None, or why not.

    Through halo_patch's slot primitives: the enhancer's own patch has no function
    that writes a weapon into a profile any more (review N4)."""
    base, boff, esize, count = slots
    name = tag.split(' ', 1)[1] if tag.startswith('weap ') else tag
    poff = m.follow(base, [boff], [esize], idx) if 0 <= idx < count else None
    if poff is None:
        return 'profile %d is not in this map' % idx
    refid = hp._weap_ref_id(m, name, GAME)
    if refid is None:
        return 'weapon not in this map: %s' % name.rsplit(chr(92), 1)[-1]
    loaded = total = None
    wb, plug = hp._weap_base(m, name), registry.get('weap')
    if wb is not None and plug is not None:
        loaded = m.read_tag_field(wb, 'Rounds Loaded Maximum', plug, block='Magazines', index=0)
        total = m.read_tag_field(wb, 'Rounds Total Maximum', plug, block='Magazines', index=0)
    hp._write_starting_weapon(m, poff, 'primary', refid, loaded or 0, total or 0, GAME)
    if empty_secondary:
        hp._null_starting_weapon(m, poff, 'secondary', GAME)
    return None


def profile_slots(m, registry):
    """(scnr_base, block offset, element size, count) for Player Starting Profile."""
    plug = registry.get('scnr')
    base = hp._scnr_base(m)
    if plug is None or base is None:
        return None
    f = None
    for fn in ('Starting Health Damage', 'Starting Health Modifier'):
        f = plug.find(fn, 'Player Starting Profile')
        if f:
            break
    if not f:
        return None
    boff = f['block_offsets'][-1]
    esize = f['block_sizes'][-1]
    return base, boff, esize, m.i32(base + boff)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mission', help='ODST mission id, e.g. sc100')
    ap.add_argument('--a', default=DEFAULT_A, help='weapon basename for profile 0')
    ap.add_argument('--b', default=DEFAULT_B, help='weapon basename for profile 1')
    ap.add_argument('--in-place', action='store_true',
                    help='patch the real map (makes a .bak first if none exists)')
    ap.add_argument('--keep-secondary', action='store_true',
                    help='leave the secondary slots alone instead of emptying them')
    ap.add_argument('--show', action='store_true', help='report only, write nothing')
    args = ap.parse_args()

    real = os.path.join(MAPS, args.mission + '.map')
    src = V.pristine_source('Halo 3: ODST', real)
    if not os.path.exists(src):
        print('no such map: %s' % real); return 1

    if args.show:
        target = src
    elif args.in_place:
        if not os.path.exists(bak):
            shutil.copy(real, bak)
            print('made baseline %s' % os.path.basename(bak))
        shutil.copy(bak, real)                  # always start from pristine
        target = real
    else:
        target = os.path.join(_TOOL, 'patches', args.mission + '.probe.map')
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy(src, target)

    reg = hp.PluginRegistry(CFG['assembly_plugins_dir'], SUBDIRS)
    m = hp.open_map(target, GAME)
    slots = profile_slots(m, reg)
    if not slots:
        print('could not locate Player Starting Profile'); return 1
    base, boff, esize, count = slots

    starts = hp.odst_player_starts(m, GAME)
    n0 = len(starts.get(hp.ODST_START_INSERTION, []))
    print('%s: %d profiles, %d location(s) at insertion point 0'
          % (args.mission, count, n0))
    for i in range(min(count, 8)):
        poff = m.follow(base, [boff], [esize], i)
        nm = hp._profile_name(m, poff) if poff is not None else '?'
        print('    profile %-2d %s' % (i, nm))
    if args.show:
        return 0

    tag_a, tag_b = find_weapon(m, args.a), find_weapon(m, args.b)
    for lbl, short, tag in (('A', args.a, tag_a), ('B', args.b, tag_b)):
        if not tag:
            print('weapon %s (%s) is not in this map — pick another with --%s'
                  % (lbl, short, lbl.lower()))
            return 1

    for idx, tag, lbl in ((0, tag_a, 'A ' + args.a), (1, tag_b, 'B ' + args.b)):
        why = write_primary(m, reg, slots, idx, tag, not args.keep_secondary)
        print('  profile %d <- %-28s %s' % (idx, lbl, 'written' if why is None else 'FAILED'))
        if why:
            print('      %s' % why)
    m.save()

    print()
    print('wrote %s' % target)
    if not args.in_place:
        print('copy it over %s when you want to play it' % os.path.basename(real))
    print()
    print('Start two-player co-op and read what each player HOLDS on the first frame:')
    print('  P1 %-22s P2 %-22s -> PER-PLAYER profiles' % (args.a, args.b))
    print('  P1 %-22s P2 %-22s -> SHARED profile' % (args.a, args.a))
    return 0


if __name__ == '__main__':
    sys.exit(main())
