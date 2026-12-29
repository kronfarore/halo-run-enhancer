r"""What a Halo 4 effect's particle EMITTERS do, and what a Halo 4 light's functions hold (H4EK, read-only).

    python h4_effect_emitters.py "objects\...\fx\fr_incin_reload.effect" [--event energy_suck_1p ...]
        per event, per particle system: the particle, its location and per emitter every set property -- count, rate, lifespan,
        velocity, size, scale, tint, alpha, offsets -- with its function: type, flags, lo / hi, input and range variable, the
        curve's numbers, its colours (R/G/B). h4_effect_particles.py lists the systems with their bounding radius only.
    python h4_effect_emitters.py --light "objects\...\fx\parts\muzzle_flash_1p.cheap_light" ...
        a light's plain fields that are not zero, and each function's colours (R/G/B), lo / hi and curve.

Written for the Incineration Cannon's Halo 2 port (C9): the reload's 'energy suck' (h2_effect_build's numbers in
ports_h2/incineration_cannon.py) and Halo 4's own light colour (H4_LIGHT there). A step-4b audit reads neither
effects nor lights. Paths under H4EK\tags, with the extension; the export is cached (h4_tags.export_xml).
"""
import argparse
import base64
import io
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h4_tags  # noqa: E402

KEEP = ('translational offset', 'relative direction', 'emission radius', 'emission angle', 'particle starting count',
        'particle max count', 'particle emission rate', 'particle lifespan', 'particle self-acceleration',
        'particle initial velocity', 'particle size', 'particle scale', 'particle scale x', 'particle scale y',
        'particle tint', 'particle alpha', 'particle rotation', 'particle initial rotation rate')


def fields(rel):
    """(path of block names and element indices, field name, value, type) of every field of a tag, in order."""
    stack = []
    for line in io.open(h4_tags.export_xml('h4:' + rel), encoding='utf-8', errors='replace'):
        ind, s = len(line) - len(line.lstrip()), line.strip()
        while stack and stack[-1][0] >= ind:
            stack.pop()
        m = re.match(r'<block name="([^"]+)"', s)
        if m:
            stack.append((ind, m.group(1).lower()))
            continue
        m = re.match(r'<element index="(\d+)"', s)
        if m:
            stack.append((ind, int(m.group(1))))
            continue
        m = re.match(r'<field name="([^"]+)" value="(.*?)" type="([^"]+)"', s)
        if m:
            yield [x[1] for x in stack], m.group(1).lower(), m.group(2), m.group(3)


def function(value):
    """A mapping function's bytes: type, flags, lo / hi (or its colours), the curve's numbers; None when empty."""
    raw = value.split(',', 1)[-1].strip()
    b = base64.b64decode(raw + '=' * (-len(raw) % 4)) if raw else b''
    if len(b) < 20:
        return None
    lo, hi = struct.unpack_from('<ff', b, 4)
    rest = [round(struct.unpack_from('<f', b, o)[0], 3) for o in range(20, len(b) - 3, 4)]
    colours = ['%d/%d/%d' % (b[o + 2], b[o + 1], b[o]) for o in range(4, 20, 4)] if b[2] else None
    return {'type': b[0], 'flags': b[1], 'lo': lo, 'hi': hi, 'colours': colours, 'curve': rest[:14], 'head': b[:20].hex()}


def show_function(f):
    vals = 'colours ' + ' '.join(f['colours']) if f['colours'] else 'lo %.4g hi %.4g' % (f['lo'], f['hi'])
    return 't%d f%02x %s curve %s' % (f['type'], f['flags'], vals, f['curve'])


def effect(rel, wanted):
    print('== %s' % rel)
    event = prop = inp = rng = None
    for path, name, value, typ in fields(rel):
        if not path or path[0] != 'events':
            continue
        if name == 'event name':
            event = value
            if not wanted or event in wanted:
                print('\n#### event %s %s' % (path[1], event))
        if wanted and event not in wanted:
            continue
        if typ == 'tag reference' and name in ('particle', 'type'):
            print('  == %s %s' % (name, value.split('\\')[-1]))
        elif name == 'location' and 'particle systems' in path:
            print('     location', value)
        elif name == 'emitter name':
            print('     -- emitter', value)
        elif typ == 'struct' and name != 'mapping':
            prop = name
        elif name == 'input variable':
            inp = value
        elif name == 'range variable':
            rng = value
        elif name.startswith(('starting inter', 'ending inter')) and prop in KEEP and value != '0,0,0':
            print('        ', prop, name, value)
        elif typ == 'data' and name == 'data' and prop in KEEP:
            f = function(value)
            if f:
                print('         %-28s %s  (in %s, range %s)' % (prop, show_function(f), inp, rng))


def light(rel):
    print('== %s' % rel)
    prop = None
    for _path, name, value, typ in fields(rel):
        if typ == 'struct' and name != 'mapping':
            prop = name
        elif typ == 'data':
            f = function(value)
            if f:
                print('  %-28s %s  bytes %s' % (prop, show_function(f), f['head']))
        elif value not in ('', '0', ' ', '0,0,0', '0,0'):
            print('  %-28s %s' % (name, value[:110]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('tag', nargs='+')
    ap.add_argument('--event', nargs='*', default=[])
    ap.add_argument('--light', action='store_true')
    a = ap.parse_args()
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    for rel in a.tag:
        light(rel) if a.light else effect(rel, a.event)


if __name__ == '__main__':
    main()
