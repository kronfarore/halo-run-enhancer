r"""Narrowed proof for a change to h2_port_fp_anims.py (kind 'h1' / 'h4' FP builds), IN MEMORY.

h2_port_tool_proof.py's `animations` step runs h2_port_animations.py, which exits 1 on a kind 'h4' port, so a
change to h2_port_fp_anims proved there proves nothing (the Railgun's rg3 / rg3b: '0 changed' with every command
exiting 1). This runs build_h1(key, species, write=True) of the OLD module (h2_port_fp_anims.py at --rev, via git
show) and of the NEW (the working copy), with `write_jma` replaced by a SHA-1 of what it would write and
shutil.rmtree disabled -- nothing on disk changes -- and compares every source animation.

    python h2_fp_anims_proof.py --rev HEAD --keys storm_rifle,scattershot,binary_rifle[,railgun]

Prints the animations compared and the ones that differ (expected: only the ports that opt in to the change).
Written for the Railgun's `overlay_resolve` (C7, 2026-12-23: 104 animations of three ports byte-identical).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(which, path, keys):
    """One side in a fresh interpreter (the two modules must not share state): {key:species|file: sha1}."""
    code = r'''
import sys, os, json, hashlib, importlib.util
sys.path.insert(0, %r)
spec = importlib.util.spec_from_file_location('fpmod', %r)
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
res, cur = {}, []
def cap(path, nodes, names, frames, scales=None):
    res['%%s|%%s' %% (cur[0], os.path.basename(path))] = hashlib.sha1(
        json.dumps([nodes, names, frames, scales], default=str).encode()).hexdigest()
M.write_jma = cap
M.shutil.rmtree = lambda *a, **k: None
for key in %r:
    for sp in M.ports_h2.get(key, 'fp_anims')['species']:
        cur[:] = ['%%s:%%s' %% (key, sp)]
        M.build_h1(key, sp, None, write=True)
print(json.dumps(res))
''' % (HERE, path, keys)
    out = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, cwd=HERE)
    if out.returncode:
        raise SystemExit('%s side failed:\n%s' % (which, out.stderr[-2000:]))
    return json.loads(out.stdout.strip().splitlines()[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rev', required=True, help='the commit before the change (HEAD for an uncommitted one)')
    ap.add_argument('--keys', required=True, help='kind h1 / h4 port keys, comma separated')
    a = ap.parse_args()
    keys = [k for k in a.keys.split(',') if k]
    old_src = subprocess.run(['git', 'show', '%s:sprint_toolkit/h2_port_fp_anims.py' % a.rev],
                             capture_output=True, cwd=HERE)
    if old_src.returncode:
        raise SystemExit(old_src.stderr.decode(errors='replace'))
    with tempfile.TemporaryDirectory() as tmp:
        old_path = os.path.join(tmp, 'h2_port_fp_anims.py')
        open(old_path, 'wb').write(old_src.stdout)
        old = run('old', old_path, keys)
    new = run('new', os.path.join(HERE, 'h2_port_fp_anims.py'), keys)
    changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    per = {}
    for k in old:
        per[k.split('|')[0]] = per.get(k.split('|')[0], 0) + 1
    print('compared %d / %d animations: %s' % (len(old), len(new), ', '.join('%s %d' % kv for kv in sorted(per.items()))))
    print('changed (%d):' % len(changed))
    for k in changed:
        print('   ' + k)


if __name__ == '__main__':
    main()
