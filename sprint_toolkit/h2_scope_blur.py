r"""Step 7b of a Halo 2 port (opt-in): BLUR OUTSIDE THE LENS while zoomed (the Forerunner scopes, user 2026-12-29:
'Outside of the scope lens, everything is clearly visible. We need to toy around with blur outside of it.').

Halo 2's HUD can hold `screen effect widgets` (the Battle Rifle has one, empty), and the kit ships
`effects\screen_effects\blur` -- but that one blurs the WHOLE screen: its pass mixes blurred and sharp by one number and
no stock pass reads a mask (all 168 exported). So the port gets its own four small tags beside its HUD and one shader
source:

    <name>.shader_pass      the stock copy_texaccum_to_fb + a third texture, the mask: blurred where its alpha is set
    rasterizer\pixel_shaders_dx9\<name with _ for \>_0.psh
                            the pass's program, plain HLSL: what tool.exe compiles when a level is built (the program text
                            INSIDE the tag is unused; without this file the build drops the shader with one line in its
                            log and the HUD points at shaders\invalid: seen 2026-12-29). A blur whose radius follows the
                            mask, from the sharp frame alone (no sharp + blurred double picture at the lens's edge)
    <name>.shader_template  the stock blur's, pass 1 = the own pass
    <name>.shader           the stock blur's, on the own template
    <name>.screen_effect    the stock blur's, on the own shader; stage 2 (the mask) stretched over the viewport
    <mask bitmap>           alpha = where it blurs, 512 x 256 over the whole screen

and one `screen effect widgets` element in its HUD, with the zoom conditions of one of its own scope widgets.

The config's `scope_blur` section:
    hud          the port's HUD (kit-relative, with extension)
    name         the four tags' path without extension
    mask         the mask bitmap's path (its folder holds the other scope art)
    donor        a bitmap whose import settings the mask takes (32-bit interface)
    png          the source picture (h4_polyart_scope --cui's scope_vignette.png)
    range        (lo, hi) of the picture 0..1: below lo sharp, above hi fully blurred, smooth between
    radius       the blur's radius where the mask is full, in pixels of a 1080 line screen
    like         the bitmap widget whose [Y] / [N] unit flags the blur takes (a zoom widget)

    python h2_scope_blur.py <key> [--write]        (under kit_lock --kit h2)

Every file is rebuilt from the stock tags on each run and kept only if tool.exe exports it with the expected values.
"""
import argparse
import ctypes
import os
import re
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_tagfield  # noqa: E402
import h2_tagref  # noqa: E402
import ports_h2  # noqa: E402

H2EK = h2_tagref.H2EK
TAGS = os.path.join(H2EK, 'tags')
STOCK = r'effects\screen_effects' + '\\'
BR_HUD = r'ui\hud\battle_rifle.new_hud_definition'
MASK_SIZE = (512, 256)
TAPS = 96
PSH_DIR = os.path.join(TAGS, 'rasterizer', 'pixel_shaders_dx9')
STOCK_PSH = 'effects_screen_effects_copy_texaccum_to_fb_0.psh'


def stock(rel):
    return open(os.path.join(TAGS, rel), 'rb').read()


def u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


def chunk_at(d, nth):
    """(offset of the nth 'dfbt' header, count, element size)."""
    at = [m.start() for m in re.finditer(b'dfbt', d)][nth]
    _v, n, size = struct.unpack_from('<iii', d, at + 4)
    return at, n, size


def put(d, o, new):
    return d[:o] + new + d[o + len(new):]


def swap_path(d, ref_at, old, new):
    """A tag reference (its path length at ref_at + 8) and the NUL-ended path after its array."""
    o, n = old.encode() + b'\0', new.encode() + b'\0'
    if u32(d, ref_at + 8) != len(old) or d.count(o) != 1:
        raise SystemExit('unexpected reference layout for ' + old)
    d = put(d, ref_at + 8, struct.pack('<I', len(new)))
    return d.replace(o, n)


def build_pass(mask):
    d = stock(STOCK + 'copy_texaccum_to_fb.shader_pass')
    # parameters: + `mask` (a bitmap, its default = the port's mask)
    at, n, size = chunk_at(d, 1)
    if (n, size) != (2, 64):
        raise SystemExit('shader_pass: unexpected parameters block')
    first = d[at + 16:at + 16 + 64]
    el = put(first, 0, struct.pack('<I', 0x04000000 | (u32(first, 0) & 0xFFFFFF)))       # string id, 4 characters
    el = put(el, 4, struct.pack('<I', 1))                                                # an empty explanation
    el = put(el, 28 + 8, struct.pack('<I', len(mask)))                                    # default bitmap
    texts_end = d.index(b'primary\0', at) + len(b'primary\0')
    d = (d[:at + 8] + struct.pack('<i', 3) + d[at + 12:at + 16 + 128] + el + d[at + 16 + 128:texts_end]
         + b'mask' + b'\0' + mask.encode() + b'\0' + d[texts_end:])
    root = chunk_at(d, 0)[0] + 16
    if u32(d, root + 20) != 2:
        raise SystemExit('shader_pass: unexpected parameter count')
    d = put(d, root + 20, struct.pack('<I', 3))
    # implementation 0: a third texture, two more vertex constants (stage 2's transform), the program
    imp, n, size = chunk_at(d, 2)
    if (n, size) != (1, 184) or u32(d, imp + 16 + 4) != 2 or u32(d, imp + 16 + 32) != 4:
        raise SystemExit('shader_pass: unexpected implementation')
    tex, n, size = chunk_at(d, 3)
    el = d[tex + 16:tex + 16 + size]
    el = put(put(el, 0, struct.pack('<I', 0x04000000 | (u32(first, 0) & 0xFFFFFF))), 4, struct.pack('<I', 0))
    end = tex + 16 + n * size
    d = d[:tex + 8] + struct.pack('<i', n + 1) + d[tex + 12:end] + el + b'mask' + d[end:]
    d = put(d, imp + 16 + 4, struct.pack('<I', 3))
    vs, n, size = chunk_at(d, 4)
    ident = d[vs + 16:vs + 20]
    more = ident + struct.pack('<4H', 3, 1, 4, 14) + ident + struct.pack('<4H', 3, 1, 5, 15)
    end = vs + 16 + n * size
    texts = end + 4 * len(b'identity')
    if d[end:texts] != b'identity' * 4:
        raise SystemExit('shader_pass: unexpected vertex constants')
    old = d[texts:]
    d = d[:vs + 8] + struct.pack('<i', n + 2) + d[vs + 12:end] + more + b'identity' * 6 + old
    return put(d, imp + 16 + 32, struct.pack('<I', 6))


def psh_name(name):
    return name.replace('\\', '_') + '_0.psh'


def build_psh(name, radius):
    """The stock pass's source with the mask as a third texture; its frame (inputs, fog, MRT) stays as it is."""
    t = open(os.path.join(PSH_DIR, STOCK_PSH), 'rb').read().decode('ascii').replace('\r\n', '\n')

    def swap(a, b):
        nonlocal t
        if t.count(a) != 1:
            raise SystemExit('%s: %d x %r' % (STOCK_PSH, t.count(a), a))
        t = t.replace(a, b)
    swap(STOCK_PSH[:-4], psh_name(name)[:-4])
    swap('#const C1.a= $primary\n', '')
    swap('float4 c1 : register(C1);\n', '')
    swap('sampler2D s1 : register(s1);\n', 'sampler2D s1 : register(s1);\nsampler2D s2 : register(s2);\n')
    swap('Texture2D s1tex : register(t1);\n', 'Texture2D s1tex : register(t1);\nSamplerState s2 : register(s2);\n'
                                              'Texture2D s2tex : register(t2);\n')
    swap('    float4 tex2;\n', '')
    a, b = t.index('// texture stage 0 mode 0'), t.index('//fog zvalue')
    t = t[:a] + """// T0 = convolution1 (unused by DX11), T1 = texaccum (the sharp frame), T2 = mask (alpha: 1 = blurred)
#ifndef DX11
    float blur= tex2Dproj(s2, tc1).a;
    r0.rgb= saturate(lerp(tex2Dproj(s1, tc1).rgb, tex2Dproj(s0, tc0).rgb, blur));
#else
    float2 uv= tc1.xy/tc1.w;
    float blur= s2tex.SampleLevel(s2, uv, 0).a;
    float wide, high;
    s1tex.GetDimensions(wide, high);
    float2 texel= float2(1/wide, 1/high);
    float2 reach= float2(high/wide, 1) * (%.3f/1080) * blur;
    float3 sum= s1tex.SampleLevel(s1, uv, 0).rgb;
    float total= 1;
    [branch]
    if (blur > 0.004)
    {
        [loop]
        for (int i= 0; i < %d; i++)
        {
            float t= (i + 0.5)/%d;                      // a sunflower disc, weighted like a bell curve
            float g= exp(-2*t);
            float s, c;
            sincos(i*2.39996323, s, c);
            sum+= g * s1tex.SampleLevel(s1, clamp(uv + reach*sqrt(t)*float2(c, s), texel/2, 1 - texel/2), 0).rgb;
            total+= g;
        }
    }
    r0.rgb= saturate(sum/total);
#endif // DX11
    r0.a= 0;

""" % (radius, TAPS, TAPS) + t[b:]
    return t.replace('\n', '\r\n').encode('ascii')


def compile_check(source):
    """Compile the source the way tool.exe does (ps_5_0) in every variant its #ifs name; any error stops."""
    dll = ctypes.WinDLL('d3dcompiler_47')
    text = re.sub(rb'(?m)^(;|#const).*$', b'', source)

    class Macro(ctypes.Structure):
        _fields_ = [('name', ctypes.c_char_p), ('value', ctypes.c_char_p)]
    for target, names in ((b'ps_5_0', ('DX11',)), (b'ps_5_0', ('DX11', 'MRT')), (b'ps_5_0', ('DX11', 'ZPRIME')),
                          (b'ps_3_0', ()), (b'ps_3_0', ('MRT',))):
        macros = (Macro * (len(names) + 1))(*[Macro(n.encode(), b'1') for n in names], Macro(None, None))
        code, errors = ctypes.c_void_p(), ctypes.c_void_p()
        hr = dll.D3DCompile(text, ctypes.c_size_t(len(text)), None, macros, None, b'main', target,
                            0x1000, 0, ctypes.byref(code), ctypes.byref(errors))
        if hr:
            said = ''
            if errors.value:
                table = ctypes.cast(ctypes.cast(errors, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
                said = ctypes.string_at(ctypes.WINFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p)(table[3])(errors)).decode()
            raise SystemExit('the blur shader does not compile (%s %s): %s' % (target.decode(), names, said))


def write_psh(name, data):
    compile_check(data)
    path = os.path.join(PSH_DIR, psh_name(name))
    if os.path.exists(path) and open(path, 'rb').read() == data:
        print('   %-62s already' % psh_name(name))
        return
    open(path, 'wb').write(data)
    print('   %-62s written, compiles in 5 variants' % psh_name(name))


def build_template(own_pass):
    d = stock(STOCK + 'blur.shader_template')
    at, _n, _s = chunk_at(d, 2)
    return swap_path(d, at + 16 + 32 + 4, STOCK + 'copy_texaccum_to_fb', own_pass)


def build_shader(own_template):
    d = stock(STOCK + 'blur.shader')
    return swap_path(d, chunk_at(d, 0)[0] + 16, STOCK + 'blur', own_template)


def build_effect(own_shader):
    d = stock(STOCK + 'blur.screen_effect')
    d = swap_path(d, chunk_at(d, 0)[0] + 16 + 64, STOCK + 'blur', own_shader)
    at, n, size = chunk_at(d, 1)
    modes = at + 16 + size + 23 * 4                                  # pass 1: four stage modes (shorts)
    if (n, size) != (2, 192) or d[modes:modes + 8] != struct.pack('<4H', 1, 1, 0, 0):
        raise SystemExit('screen_effect: unexpected stage modes %s' % d[modes:modes + 8].hex())
    return put(d, modes, struct.pack('<4H', 1, 1, 1, 0))


def hud_with_blur(hud, effect, mask, unit_yes, unit_no):
    """The HUD's bytes with ONE screen effect widget (the last block of the tag), the Battle Rifle's element refilled."""
    d = open(os.path.join(TAGS, hud), 'rb').read()
    root = chunk_at(d, 0)[0] + 16
    count = root + 48
    br = stock(BR_HUD)
    at = br.rindex(b'dfbt')
    own = br[at:]
    if struct.unpack_from('<iii', own, 4) != (0, 1, 112) or u32(br, chunk_at(br, 0)[0] + 16 + 48) != 1:
        raise SystemExit('the Battle Rifle HUD has no single screen effect widget at its end')
    if u32(d, count) > 1:
        raise SystemExit('%s holds more than one screen effect widget' % hud)
    if u32(d, count) == 1:                                           # a re-run, or a donor's empty one
        d = d[:d.rindex(b'dfbt')]
    el = own[16:16 + 112]
    old = own[own.index(b'ui\\hud', 16 + 112):own.index(b'sbes')]
    el = put(el, 8, struct.pack('<H', unit_yes))
    el = put(el, 16, struct.pack('<H', unit_no))
    if el[32:36] != b'mtib' or el[48:52] != b'\xff' * 4 or el[64:68] != b'roge' or u32(el, 40) + 1 != len(old):
        raise SystemExit('screen effect widget: unexpected element')
    el = put(el, 40, struct.pack('<I', len(mask)))
    el = put(put(el, 48, b'roge'), 56, struct.pack('<I', len(effect)))       # the empty slot holds no class either
    tail = own[16 + 112:].replace(old, mask.encode() + b'\0' + effect.encode() + b'\0')
    d = put(d, count, struct.pack('<I', 1) + br[chunk_at(br, 0)[0] + 16 + 52:chunk_at(br, 0)[0] + 16 + 56])
    return d + own[:16] + el + tail


def write_checked(rel, data, want):
    """Write a tag; keep it only if tool.exe exports it with every `want` text, else the old file (or none) comes back."""
    path = os.path.join(TAGS, rel)
    before = open(path, 'rb').read() if os.path.exists(path) else None
    if before == data:
        print('   %-62s already' % rel)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)
    try:
        x = ' '.join(h2_tagfield.export(path).split())
        missing = [w for w in want if w not in x]
    except Exception as e:                                           # noqa: BLE001 -- any export failure = not a tag
        missing = ['no export: %s' % e]
    if missing:
        if before is None:
            os.remove(path)
        else:
            open(path, 'wb').write(before)
        raise SystemExit('%s NOT kept: %s' % (rel, missing))
    print('   %-62s written, %d values read back' % (rel, len(want)))


def mask_bitmap(c):
    import numpy as np
    from PIL import Image
    folder, name = c['mask'].rsplit('\\', 1)
    data = os.path.join(H2EK, 'data', folder)
    os.makedirs(data, exist_ok=True)
    lo, hi = c.get('range', (0.0, 1.0))
    v = np.asarray(Image.open(c['png']).convert('L').resize(MASK_SIZE, Image.BOX)).astype(float) / 255.0
    v = np.clip((v - lo) / (hi - lo), 0, 1)
    v = v * v * (3 - 2 * v)
    px = np.zeros(v.shape + (4,), np.uint8)
    px[..., 3] = np.round(v * 255).astype(np.uint8)
    Image.fromarray(px, 'RGBA').save(os.path.join(data, name + '.tif'), compression=None)
    dest = os.path.join(TAGS, c['mask'] + '.bitmap')
    if not os.path.exists(dest):
        shutil.copy(os.path.join(TAGS, c['donor'] + '.bitmap'), dest)
    p = subprocess.run([os.path.join(H2EK, 'tool.exe'), 'bitmaps', folder], cwd=H2EK, capture_output=True, text=True)
    x = h2_tagfield.export(dest)
    ok = re.search(r'name="width"[^>]*>%d<' % MASK_SIZE[0], x) and re.search(r'name="height"[^>]*>%d<' % MASK_SIZE[1], x)
    if not ok:
        raise SystemExit('the mask bitmap was not built:\n' + (p.stdout or '')[-600:])
    print('   %-62s %d x %d, %.0f %% of the screen fully blurred, %.0f %% sharp' % (
        (c['mask'],) + MASK_SIZE + (100 * (v > 0.98).mean(), 100 * (v < 0.02).mean())))


def unit_flags(hud, widget):
    """([Y] unit flags, [N] unit flags) of a bitmap widget."""
    x = h2_tagfield.export(os.path.join(TAGS, hud))
    seg = x[x.index('<block name="bitmap widgets"'):]
    m = re.search(r'name="name" type="string id">%s<(.*?)<tag_reference' % re.escape(widget), seg, re.S)
    if not m:
        raise SystemExit('no bitmap widget %s in %s' % (widget, hud))
    return tuple(int(re.search(r'name="\[%s\] unit flags"[^>]*>\s*(\d+)' % k, m.group(1)).group(1)) for k in 'YN')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args(argv)
    c = ports_h2.get(a.key, 'scope_blur')
    yes, no = unit_flags(c['hud'], c['like'])
    radius = float(c['radius'])
    print('%s: blur radius %g px (of 1080) where %s; [Y] %d [N] %d like %s' % (
        a.key, radius, c['mask'].rsplit('\\', 1)[-1], yes, no, c['like']))
    name = c['name']
    psh = build_psh(name, radius)
    jobs = [(name + '.shader_pass', build_pass(c['mask']), ['type="bitm">%s<' % c['mask'], '>mask<', '3,stage 2']),
            (name + '.shader_template', build_template(name), ['>%s<' % name]),
            (name + '.shader', build_shader(name), ['type="stem">%s<' % name]),
            (name + '.screen_effect', build_effect(name),
             ['type="shad">%s<' % name, '"stage 2 mode" type="enum">1,viewport normalized']),
            (c['hud'], hud_with_blur(c['hud'], name, c['mask'], yes, no),
             ['"fullscreen screen effect" type="egor">%s<' % name, 'name="bitmap" type="bitm">%s<' % c['mask']])]
    if not a.write:
        compile_check(psh)
        for rel, data, _w in jobs:
            print('   would write %-50s %d bytes' % (rel, len(data)))
        print('(dry run -- pass --write)')
        return
    mask_bitmap(c)
    write_psh(name, psh)
    for rel, data, want in jobs:
        write_checked(rel, data, want)


if __name__ == '__main__':
    main()
