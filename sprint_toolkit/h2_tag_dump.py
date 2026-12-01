r"""Dump kit tags to flat text files, one `path = value` line per field (ttk_common.flatten).

    python h2_tag_dump.py <out_dir> <tag path with extension> [...]       KIT=H2EK (default) / HREK / ...

The B6 rule (H2_PORT_PLAN "B6: what the Plasma Launcher taught", point 4): dump the field from the kit before calling a
boot ready -- h2_port_test_map builds the kit as it is, so a config edit not yet applied by h2_port_numbers /
ai_firing_profile is not in the test map. Read-only; promoted from the session scratchpad at the B6 close-out.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttk_common as tc


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    kit = os.environ.get('KIT', 'H2EK')
    for p in sys.argv[2:]:
        v = tc.flatten(kit, p)
        fn = os.path.join(out, p.split('\\')[-1] + '.txt')
        with open(fn, 'w', encoding='utf-8') as f:
            for k, x in v.items():
                f.write('%s = %s\n' % (k, x[1] if isinstance(x, tuple) else x))
        print(fn, len(v))


if __name__ == '__main__':
    main()
