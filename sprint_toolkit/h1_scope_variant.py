r"""TEST-ONLY scope variants of a Halo 1 port: two (or more) zoom masks judged in ONE boot.

The Carbine (2026-10-08): the BR's scope settings drew it too big and too wide; variant A
(the config) on the spawn primary, variant B (this tool) on the secondary
(`h1_port_test_map.py <key> --secondary <variant weapon>`), the user picked B. A variant is
a copy of the port's weapon tag + its HUD with the mask baked at other `aspect` / `span` /
`size` values, all under `<weapon dir>\test` -- never shipped: delete it after the test.

    python h1_scope_variant.py covenant_carbine b --aspect 1.667 [--span 828] [--size 1024] [--screen b.png]
    python h1_port_test_map.py covenant_carbine --secondary "weapons\covenant carbine\test\covenant carbine b" --stage
    python h1_scope_variant.py covenant_carbine --clean        (after the test)

`--field dotted=value` (repeatable) sets a WEAPON field on the variant copy too -- the Beam
Rifle (2026-10-08) judged Halo 1's heat loss 0.3 vs 0.575 in the same boot:
    python h1_scope_variant.py beam_rifle b --aspect 1.333 --field weap_attrs.heat.loss_per_second=0.575

A polyart scope (`dark_picture`, the LightRifle 2026-12-29): `--dark-power` = how much darker its surround is; the blur is the port's.
"""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import port_env  # noqa: E402,F401
from reclaimer.hek.defs.weap import weap_def  # noqa: E402
from reclaimer.hek.defs.wphi import wphi_def  # noqa: E402
import h1_h3_scope  # noqa: E402
import ports_h1  # noqa: E402

TAGS = h1_h3_scope.TAGS
B = '\\'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('port')
    ap.add_argument('name', nargs='?', help='variant suffix, e.g. b')
    ap.add_argument('--aspect', type=float)
    ap.add_argument('--span', type=float)
    ap.add_argument('--size', type=int)
    ap.add_argument('--dark-power', type=float, help='`dark_picture` scopes: the light left outside the lens ^ this')
    ap.add_argument('--screen', help='PNG of the variant as Halo 1 draws it')
    ap.add_argument('--field', action='append', default=[], help='dotted=value on the variant weapon')
    ap.add_argument('--clean', action='store_true', help='delete every test variant of the port')
    a = ap.parse_args()
    w = ports_h1.load(a.port)['pickable']
    wdir = w['weapon'].rsplit(B, 1)[0]
    test = wdir + B + 'test'
    if a.clean:
        p = os.path.join(TAGS, test)
        if os.path.isdir(p):
            shutil.rmtree(p)
            print('deleted', p)
        else:
            print('no test variants under', p)
        return
    if not a.name:
        ap.error('a variant name (or --clean)')
    S = dict(w['hud']['scope'])
    for k in ('aspect', 'span', 'size'):
        if getattr(a, k) is not None:
            S[k] = getattr(a, k)
    if S.get('dark_picture'):
        import numpy as np
        import h1_zoom_picture
        from reclaimer.hek.defs.bitm import bitm_def
        S['dark_power'] = a.dark_power or S.get('dark_power', 1.0)
        dark = h1_zoom_picture.dark_mask(S['dark_picture'], S['size'], S['dark_power'])
        own = bitm_def.build(filepath=os.path.join(TAGS, S['out'] + '.bitmap')).data.tagdata.processed_pixel_data.data
        blur = np.frombuffer(own, np.uint8).reshape(dark.shape + (2,))[..., 1] / 255.0
    else:
        dark, blur, _used = h1_h3_scope.bake_maps(S['chud'], size=S.get('size', 512), span=S.get('span', 640.0),
                                                  aspect=S.get('aspect', 1.0), per_widget=S.get('per_widget'))
    base = w['weapon'].rsplit(B, 1)[1]
    mask = test + B + 'scope_mask_' + a.name
    print('mask', h1_h3_scope.write(dark, mask, alpha=S.get('alpha', 255), blur=blur))
    h = wphi_def.build(filepath=os.path.join(TAGS, w['hud']['out'] + '.weapon_hud_interface'))
    for se in h.data.tagdata.screen_effect.STEPTREE:
        se.mask.fullscreen_mask.filepath = se.mask.splitscreen_mask.filepath = mask
    hud = test + B + base + ' ' + a.name
    h.filepath = os.path.join(TAGS, hud + '.weapon_hud_interface')
    h.serialize(temp=False, backup=False)
    t = weap_def.build(filepath=os.path.join(TAGS, w['weapon'] + '.weapon'))
    t.data.tagdata.weap_attrs.interface.hud_interface.filepath = hud
    for f in a.field:
        dotted, v = f.split('=', 1)
        *head, last = dotted.split('.')
        node = t.data.tagdata
        for part in head:
            node = node.STEPTREE[int(part)] if part.isdigit() else getattr(node, part)
        setattr(node, last, type(getattr(node, last))(v))
        print('   field %s = %s' % (dotted, getattr(node, last)))
    t.filepath = os.path.join(TAGS, hud + '.weapon')
    t.serialize(temp=False, backup=False)
    print('variant weapon  %s  (%s)' % (hud, ', '.join('%s %.4g' % (k, S[k]) for k in ('aspect', 'span', 'size', 'dark_power') if k in S)))
    if a.screen:
        print('screen', h1_h3_scope.screen(dark, blur, a.screen))


if __name__ == '__main__':
    main()
