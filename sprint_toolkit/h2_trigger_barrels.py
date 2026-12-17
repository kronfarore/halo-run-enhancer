r"""Every Halo 2 weapon's TRIGGERS: behaviour and the primary / secondary barrel each fires (read-only, H2EK
`tool export-tag-to-xml`), plus a Halo 4 weapon's for comparison.

The LightRifle (C4, 2026-12-15): Halo 2's `latch-zoom` fires the PRIMARY barrel unzoomed and the SECONDARY barrel
zoomed (boot 1). No stock player weapon shows it (BR 0 / 0, Carbine 1 / 1); only the AI Sentinel Enforcer's rocket
(0 / 1). A Halo 4 weapon whose zoom switches the shot needs a donor with two barrels on one magazine: read both sides
here first.

    python h2_trigger_barrels.py [--all]                       latch-zoom / two-barrel triggers (--all: every weapon)
    python h2_trigger_barrels.py --h4 rifle\storm_forerunner_rifle\storm_forerunner_rifle   a Halo 4 weapon's triggers
"""
import argparse
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_tagfield as tf  # noqa: E402


def h2_triggers(path):
    x = tf.export(path) or ''
    seg = x[x.find('<block name="new triggers">'):x.find('<block name="barrels">')]
    return re.findall(r'name="behavior" type="enum">([^<]*)<.*?type="primary barrel" index="(-?\d+)".*?'
                      r'type="secondary barrel" index="(-?\d+)"', seg, re.S)


def h4_triggers(rel):
    import h4_tags
    x = open(h4_tags.export_xml('objects\\weapons\\' + rel + '.weapon'), encoding='utf-8', errors='replace').read()
    seg = x[x.find('<block name="new triggers"'):x.find('<block name="barrels"')]
    return re.findall(r'name="behavior" value="([^"]*)".*?name="primary barrel" value=",?(-?\d+)".*?'
                      r'name="secondary barrel" value=",?(-?\d+)"', seg, re.S)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--h4', action='append', default=[])
    a = ap.parse_args()
    for rel in a.h4:
        print('Halo 4 %-60s %s' % (rel, h4_triggers(rel)))
    if a.h4:
        return
    root = os.path.join(tf.H2EK, 'tags')
    for p in sorted(glob.glob(os.path.join(root, '**', '*.weapon'), recursive=True)):
        trig = h2_triggers(p)
        if not trig:
            continue
        if a.all or any('zoom' in b or s not in ('-1', p_) for b, p_, s in trig):
            print('%-80s %s' % (os.path.relpath(p, root), trig))


if __name__ == '__main__':
    main()
