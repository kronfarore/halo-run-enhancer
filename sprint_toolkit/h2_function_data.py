r"""Every FUNCTION data block of a Halo 2 kit tag, with its block path, as hex (and floats from byte 4).

    python h2_function_data.py <tag path with extension>   (H2EK tags-relative or absolute)

Halo 2 keeps a liquid's / effect emitter's / shader's look in function `data` blocks (tool prints them as char
integers). The Focus Rifle (B7, 2026-12-02): the beam's cores, read here, became `byte_edits` rows --
thickness = type 1 (constant) + two floats (`01000404` + 0.08 + 0.08), colour = type 0x0a + B G R 0 pairs
(`0a200404` + `07265400` ...); an effect's particle size = type 4 + two floats, tint = type 4 flags 0x20 + colours.
A byte_edits row must name a run that occurs ONCE in the tag (h2_port_weapon checks). NOTE: a BUILT map stores
identical function blocks once for every tag that has them (h2_map_poke.py: a poke on one hits them all).
"""
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import h2_tagfield as tf  # noqa: E402


def blocks(xml):
    """[(path, field name before it, bytes)] for every <block name="data"> of a tool export."""
    x = xml.splitlines()
    stack, out, i = [], [], 0
    while i < len(x):
        line = x[i].strip()
        m = re.match(r'<block name="([^"]+)">', line)
        if m:
            stack.append([m.group(1), None])
            if m.group(1) == 'data':
                vals, j = [], i + 1
                while not x[j].strip().startswith('</block>'):
                    v = re.search(r'type="char integer">(-?\d+)<', x[j])
                    if v:
                        vals.append(int(v.group(1)) & 0xFF)
                    j += 1
                prev = ''
                for k in range(i - 1, max(i - 6, 0), -1):
                    pm = re.search(r'name="([^"]+)"', x[k])
                    if pm and 'Value' not in x[k] and 'data' != pm.group(1):
                        prev = pm.group(1)
                        break
                path = '/'.join('%s[%s]' % (n, e) for n, e in stack[:-1])
                out.append((path, prev, bytes(vals)))
                stack.pop()
                i = j + 1
                continue
        if line.startswith('</block>') and stack:
            stack.pop()
        m = re.match(r'<element index="(\d+)"', line)
        if m and stack:
            stack[-1][1] = m.group(1)
        i += 1
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    p = sys.argv[1]
    if not os.path.isabs(p):
        p = os.path.join(tf.H2EK, 'tags', p)
    xml = tf.export(p)
    if not xml:
        raise SystemExit('tool exported nothing for %s' % p)
    for path, prev, b in blocks(xml):
        print('%s  (%d bytes, after %s)' % (path, len(b), prev or '-'))
        print('    %s' % b.hex())
        if len(b) >= 12:
            n = min(12, (len(b) - 4) // 4)
            print('    floats@4: %s' % ', '.join('%.4g' % f for f in struct.unpack_from('<%df' % n, b, 4)))


if __name__ == '__main__':
    main()
