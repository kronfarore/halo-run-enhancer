r"""A Halo 4 `.material` at a glance: its shader, every parameter (bitmap / colour / real) and every FUNCTION decoded
-- the input it reads and its two colours or values. Read-only (h4_tags.export_xml).

C1 Storm Rifle, Halo 2 boot 1 (2026-12-04): Halo 4 drives shader colours by OBJECT FUNCTIONS (`heat`, `overheated`,
...). The Storm Rifle's on-gun display tints EVERY layer by heat (base teal -> orange, wire teal -> red, stages yellow ->
red); a port built from the constants alone 'did not fully light up like Halo 4's'. Read the functions before choosing a
Halo 2 shader (Halo 2 has a `heat` input on the PR gauge, none for `overheated`).

    python h4_material_dump.py <material tag under H4EK\tags, with or without h4:> [...]
    python h4_material_dump.py --dir objects\weapons\rifle\storm_assault_carbine\shaders\storm_assault_carbine_default

THE FUNCTION DATA (`function_definition_data`, base64; decoded on the Storm Rifle's materials): byte 0 = the function
type (1 constant, 2 transition by the input ...), byte 2 = 2 for a COLOUR function; colour functions carry colour 0 at
+4 and colour 1 at +16 as B G R A bytes; value functions carry two floats at +4 / +8 (value 0, value 1). Printed as read
-- a curve after +32 is not decoded (the Storm Rifle's were linear).
"""
import argparse
import base64
import glob
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h4_tags  # noqa: E402

H4EK_TAGS = os.path.join('F:' + os.sep, 'SteamLibrary', 'steamapps', 'common', 'H4EK', 'tags')


def decode(data, colour):
    """A function_definition_data blob -> a short text (type, colours or values)."""
    if not data:
        return ''
    b = base64.b64decode(data + '=' * (-len(data) % 4))
    if len(b) < 20:
        return 'raw %s' % b.hex()
    kind = b[0]
    if colour:
        c0 = (b[6], b[5], b[4])
        c1 = (b[18], b[17], b[16])
        return 'type %d  colour %s -> %s' % (kind, c0, c1) if kind != 1 else 'type 1  colour %s' % (c0,)
    v0, v1 = struct.unpack('<2f', b[4:12])
    return 'type %d  value %g -> %g' % (kind, v0, v1) if kind != 1 else 'type 1  value %g' % v0


def dump(rel):
    rel = rel if h4_tags.is_h4(rel) else 'h4:' + rel
    if not rel.endswith('.material'):
        rel += '.material'
    s = open(h4_tags.export_xml(rel), encoding='utf-8', errors='replace').read()
    sh = re.search(r'name="material shader" value="([^"]*)"', s)
    print('== %s  (%s)' % (rel[3:], sh.group(1).split('\\')[-1].split(',')[0] if sh else '?'))
    for name, body in re.findall(r'<element index="\d+" name="([^"]*)">(.*?)\n        </element>', s, re.S):
        f = dict(re.findall(r'<field name="([^"]*)" value="([^"]*)"', body))
        t = f.get('parameter type')
        if t == 'bitmap':
            v = f.get('bitmap', '').split('\\')[-1].split(',')[0]
        elif t in ('color', 'argb color'):
            v = f.get('color')
        elif t == 'real':
            v = f.get('real')
        else:
            v = 'int/bool %s' % f.get('int/bool')
        print('   %-28s %-8s %s' % (name, t, v))
        fp = body[body.find('function parameters'):]
        for fb in re.split(r'<element index="\d+"', fp)[1:]:
            ff = dict(re.findall(r'<field name="([^"]*)" value="([^"]*)"', fb))
            data = (ff.get('data') or '').split(',', 1)[-1]
            inp = ff.get('input name') or ''
            txt = decode(data, ff.get('type') == 'color')
            if inp or (txt and 'type 1' not in txt):
                print('        function %-6s input %-12s %s' % (ff.get('type', ''), inp or '-', txt))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('materials', nargs='*')
    ap.add_argument('--dir', help='every .material under this H4EK tags folder')
    a = ap.parse_args()
    rels = list(a.materials)
    if a.dir:
        rels += [os.path.relpath(p, H4EK_TAGS) for p in sorted(glob.glob(os.path.join(H4EK_TAGS, a.dir, '*.material')))]
    for r in rels:
        dump(r)


if __name__ == '__main__':
    main()
