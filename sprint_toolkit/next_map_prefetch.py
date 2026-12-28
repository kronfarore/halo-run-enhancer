r"""Stop ODST / Reach / Halo 4 opening the NEXT map while you play (EXPERIMENTAL).

Halo 3's version is h3_dll_patch.py `no-next-map-prefetch` (v3), confirmed in game
2026-11-06: with it, 020 was not opened during 010, could be patched on the summary
screen, and Continue loaded it. This file carries the same patch to the other three
third-generation engines, found 2026-11-07 by matching their code against Halo 3's.

THE CHOOSER. Every frame the engine asks one routine what it should precache next.
In all four dlls it has the same shape: request `levels\shared\shared\shared`, then
`...\campaign`, then -- only once both are resident -- a branch that files the NEXT
level. Skipping that last branch is the whole patch; shared / campaign requests and
the explicit level load (which files its own request) are untouched.

  game   chooser   next-level branch                                  site (RVA)
  -----  --------  -------------------------------------------------  ----------
  H3     0x10F20C  state 0 -> 0x10F038 (MCC host, vtable +0x80);       0x10F33C
                   state 2 -> by level index                (h3_dll_patch.py)
  ODST   0x12DD10  0x10AD98 gate; state 0 -> 0x12D8F0 (the level       0x12DEBB
                   game_level_prepare named) or 0x12DADC (MCC host);
                   state 2 -> by level index
  Reach  0xAA090   state 0, campaign, game time > 800 ticks ->         0xAA282
                   0xA9E70 (next map)
  H4     0x11E66C  state flag -> 0x11E444 (MCC host, vtable +0x80)     0x11E847

THE OUTRO-SKIP GATE (second site, found 2026-11-09: with only the prefetch site, Reach
m10's ending cutscene could not be skipped). One routine per engine answers "may the
player skip this cinematic now?" (H3 0x189030, ODST 0x1BA384, Reach 0xD359C, H4
0x12D24C). A skippable cinematic that is NOT the level's ending one is skippable at
once; an ENDING one (cinematic globals +0x2E H3/ODST, +0x22 Reach, +0x32 H4) only once
the next map the MCC host names has finished precaching (state 2/3 from 0x10F748 /
0x12E478 / 0xAA7F0 / 0x11ED74). With the prefetch branch skipped that map is never
requested, so the ending cutscene never became skippable. The second site jumps over
that test: ending cutscenes are skippable like any other, and the level end loads the
next map itself. Halo 3's outro-skip site is h3_dll_patch.py `outro-skip`.

Measured: ODST (2026-11-07/09) and Reach (2026-11-09) do NOT open the next map
mid-level; both open it when the level ends, so it is locked on the summary screen.
Halo 4 UNPATCHED (2026-11-10, m10_crash -> m020): m020 is never opened, neither mid-level
nor on the summary, and an exclusive read/write open of m020 succeeds there -- Halo 4
needs NO patch; its sites stay here unapplied.
ODST's and Reach's cache slots are read by mcc_map_locks.py (ENGINES).
ODST note: its levels ALSO preload by script, `(game_level_prepare ...)` in
f_end_scene -- the enhancer's `no_level_preload` option removes that (h3_level_prepare.py).

Same contract as h3_dll_patch.py: exact original bytes AND the bytes in front of EVERY
site must match, or nothing is written; first write backs the dll up to <dll>.bak.
MCC must be CLOSED to patch (the dll is mapped) and restarted afterwards.

    python next_map_prefetch.py                    # state of every game's patch
    python next_map_prefetch.py --check            # disassemble each site, before/after
    python next_map_prefetch.py --apply odst       # odst | reach | h4 (several allowed)
    python next_map_prefetch.py --revert odst
    python next_map_prefetch.py --sync on          # the enhancer option: H3 + ODST + Reach,
                                                   # running MCC and dll files (swap by rename)
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcc_dll  # noqa: E402

PATCHES = {
    'odst': {
        'game_dir': 'halo3odst',
        'note': 'EXPERIMENTAL: ODST stops filing the next level (host or prepared)',
        'sites': [{
            'label': 'prefetch',
            'rva': 0x12DEBB,
            # `jne 0x12E070` (taken when 0x10AD98 says skip) -> `jmp 0x12E070`: both
            # next-level branches (state 0 at 0x12DEC1, state 2 at 0x12DF7B) are skipped.
            'offset': 0x0012D2BB,
            'original': bytes.fromhex('0f85af010000'),   # jne 0x12E070
            'patched': bytes.fromhex('e9b001000090'),    # jmp 0x12E070 ; nop
            'context': (0x0012D2B4, bytes.fromhex('e8dfcefdff84c0')),  # call 0x10AD98 ; test al, al
        }, {
            'label': 'outro-skip',
            'rva': 0x1BA3C1,
            'offset': 0x001B97C1,
            'original': bytes.fromhex('7448'),           # je 0x1BA40B (not an ending: skippable)
            'patched': bytes.fromhex('eb48'),            # jmp 0x1BA40B
            'context': (0x001B97B8, bytes.fromhex('80792e00bb01000000')),  # cmp [rcx+0x2E],0 ; mov ebx,1
        }],
    },
    'reach': {
        'game_dir': 'haloreach',
        'note': 'EXPERIMENTAL: Reach stops filing the next level after 800 ticks in game',
        'sites': [{
            'label': 'prefetch',
            'rva': 0xAA282,
            # `test r14b, r14b ; je 0xAA32F` -> `jmp 0xAA32F`
            'offset': 0x000A9682,
            'original': bytes.fromhex('4584f60f84a4000000'),
            'patched': bytes.fromhex('e9a800000090909090'),
            'context': (0x000A967D, bytes.fromhex('e9ad000000')),   # jmp 0xAA32F (campaign filed)
        }, {
            'label': 'outro-skip',
            'rva': 0xD35EB,
            'offset': 0x000D29EB,
            'original': bytes.fromhex('744a'),           # je 0xD3637
            'patched': bytes.fromhex('eb4a'),            # jmp 0xD3637
            'context': (0x000D29E2, bytes.fromhex('80792200bb01000000')),  # cmp [rcx+0x22],0 ; mov ebx,1
        }],
    },
    'h4': {
        'game_dir': 'halo4',
        'note': 'EXPERIMENTAL: Halo 4 stops filing the next level (MCC host)',
        'sites': [{
            'label': 'prefetch',
            'rva': 0x11E847,
            # `test r14b, r14b ; je 0x11E8DE` -> `jmp 0x11E8DE`
            'offset': 0x0011DC47,
            'original': bytes.fromhex('4584f60f848e000000'),
            'patched': bytes.fromhex('e99200000090909090'),
            'context': (0x0011DC42, bytes.fromhex('e997000000')),   # jmp 0x11E8DE (campaign filed)
        }, {
            'label': 'outro-skip',
            'rva': 0x12D2E9,
            # H4 works out the other conditions first (bl), then tests the ending flag
            'offset': 0x0012C6E9,
            'original': bytes.fromhex('747e'),           # je 0x12D369 (not an ending: keep bl)
            'patched': bytes.fromhex('eb7e'),            # jmp 0x12D369
            'context': (0x0012C6E5, bytes.fromhex('807d3200')),     # cmp byte [rbp+0x32], 0
        }],
    },
}


def _patch(name):
    """PATCHES[name] with 'dll', the file in the MCC folder in use NOW (mcc_dll)."""
    p = PATCHES[name]
    return {**p, 'dll': mcc_dll.find_dll(p['game_dir'])}


def _read(p):
    with open(p['dll'], 'rb') as f:
        return f.read()


def _context_ok(data, s):
    co, cb = s['context']
    return bytes(data[co:co + len(cb)]) == cb


def _site_state(data, s):
    if not _context_ok(data, s):
        return 'unknown'
    f = bytes(data[s['offset']:s['offset'] + len(s['original'])])
    return 'applied' if f == s['patched'] else 'clean' if f == s['original'] else 'unknown'


def site_states(name):
    p = _patch(name)
    if not os.path.exists(p['dll']):
        return None
    data = _read(p)
    return [(s['label'], _site_state(data, s)) for s in p['sites']]


def state(name):
    ss = site_states(name)
    if ss is None:
        return 'no dll'
    st = {v for _, v in ss}
    if len(st) == 1:
        return st.pop()
    if 'unknown' in st:
        return 'unknown'
    return 'partial (%s)' % ', '.join('%s %s' % kv for kv in ss)


def apply(name, revert=False):
    """All sites or none: every site is checked before any byte is written."""
    p = _patch(name)
    data = _read(p)
    todo = []
    for s in p['sites']:
        want, give = (s['patched'], s['original']) if revert else (s['original'], s['patched'])
        if not _context_ok(data, s):
            print('  %s %s: REFUSING -- the code around 0x%08X is not the build this was '
                  'made for (a game update?)' % (name, s['label'], s['offset']))
            return False
        found = bytes(data[s['offset']:s['offset'] + len(want)])
        if found == give:
            print('  %s %s: already %s' % (name, s['label'], 'reverted' if revert else 'applied'))
            continue
        if found != want:
            print('  %s %s: REFUSING -- expected %s at 0x%08X, found %s'
                  % (name, s['label'], want.hex(), s['offset'], found.hex()))
            return False
        todo.append((s, want, give))
    if not todo:
        return True
    bak = p['dll'] + '.bak'
    if not os.path.exists(bak):
        shutil.copy2(p['dll'], bak)
        print('  backed up to %s' % bak)
    try:
        with open(p['dll'], 'r+b') as f:
            for s, _, give in todo:
                f.seek(s['offset'])
                f.write(give)
    except PermissionError:
        print('  %s: the dll is in use -- close MCC completely and run this again' % name)
        return False
    for s, want, give in todo:
        print('  %s %s: %s at 0x%08X (%s -> %s)' % (name, s['label'],
              'reverted' if revert else 'applied', s['offset'], want.hex(), give.hex()))
    return True


def check():
    """Disassemble each site as it is on disk and as the patch would make it."""
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    for name in PATCHES:
        p = _patch(name)
        if not os.path.exists(p['dll']):
            print('%s: no dll' % name)
            continue
        data = _read(p)
        print('%s  %s  (%s)' % (name, os.path.basename(p['dll']), state(name)))
        for s in p['sites']:
            print('  %s  (context %s)' % (s['label'], 'ok' if _context_ok(data, s) else 'BAD'))
            co = s['context'][0]
            end = s['offset'] + len(s['original'])
            for label, body in (('now', data[co:end]),
                                ('patched', data[co:s['offset']] + s['patched'])):
                rva0 = s['rva'] - (s['offset'] - co)
                ins = ['%x %s %s' % (i.address, i.mnemonic, i.op_str)
                       for i in md.disasm(bytes(body), rva0)]
                print('   %-8s %s' % (label, ' | '.join(ins)))


# --------------------------------------------------------------------------------------
# THE ENHANCER OPTION "Disable Pre-Loading" (config key no_level_preload, 2026-11-10).
# sync(on) puts every game's sites on (or back to stock) in the running MCC AND in each
# dll on disk, like h1_melee_blocks_fire.sync: a dll MCC holds is swapped by rename and
# takes effect at MCC's next start; the live write takes effect at once. Halo 3's sites
# come from h3_dll_patch.py (no-next-map-prefetch + outro-skip). Halo 4 is left out: it
# never opens the next map (measured 2026-11-10), so it has nothing to switch.
OPTION_NAME = 'Disable Pre-Loading'
OPTION_GAMES = ('h3', 'odst', 'reach')


def _h3_patch():
    import h3_dll_patch as H3
    sites = []
    for key in ('no-next-map-prefetch', 'outro-skip'):
        p = H3.PATCHES[key]
        sites.append({'label': key, 'rva': p['rva'], 'offset': p['offset'],
                      'original': p['original'], 'patched': p['patched'],
                      'context': p['context']})
    return {'dll': H3.DLL, 'note': 'Halo 3 (h3_dll_patch.py)', 'sites': sites}


def option_patch(name):
    return _h3_patch() if name == 'h3' else _patch(name)


def _classify(read, sites, live_delta=None):
    """'on' / 'off' / 'partial' / 'unknown' through read(position, n). live_delta None:
    positions are file offsets; else rva = offset + delta per site (read by rva)."""
    states = set()
    for s in sites:
        co, cb = s['context']
        shift = 0 if live_delta is None else s['rva'] - s['offset']
        if read(co + shift, len(cb)) != cb:
            return 'unknown'
        f = read(s['offset'] + shift, len(s['original']))
        states.add('on' if f == s['patched'] else 'off' if f == s['original'] else '?')
    if '?' in states:
        return 'unknown'
    return states.pop() if len(states) == 1 else 'partial'


def _file_reader(path):
    data = open(path, 'rb').read()
    return lambda o, n: bytes(data[o:o + n])


def file_state(name, path=None):
    p = option_patch(name)
    path = path or p['dll']
    return _classify(_file_reader(path), p['sites']) if os.path.exists(path) else 'missing'


def _writes(p, state, want):
    if want and state in ('off', 'partial'):
        return [(s, s['patched']) for s in p['sites']]
    if not want and state in ('on', 'partial'):
        return [(s, s['original']) for s in p['sites']]
    return []


def _write_at_offsets(path, writes):
    with open(path, 'r+b') as f:
        for s, blob in writes:
            f.seek(s['offset'])
            f.write(blob)


def _cleanup_inuse(path):
    import glob
    for old in glob.glob(glob.escape(path) + '.inuse-*'):
        try:
            os.remove(old)
        except OSError:
            pass                                # still mapped by MCC: next time


def file_set(name, want, path=None):
    """(ok, message). In place, or swapped by rename while MCC holds the dll."""
    import time
    p = option_patch(name)
    path = path or p['dll']
    dll = os.path.basename(path)
    _cleanup_inuse(path)
    state = file_state(name, path)
    if state == 'missing':
        return False, '%s not found' % path
    if state == 'unknown':
        return False, ('%s does not hold the expected bytes -- this MCC build differs, '
                       'refusing to write' % dll)
    writes = _writes(p, state, want)
    if not writes:
        return True, 'already as wanted'
    bak = path + '.bak'
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
    try:
        _write_at_offsets(path, writes)
        return True, 'written in place'
    except PermissionError:
        pass                                    # loaded by MCC: swap instead
    new = path + '.new'
    shutil.copyfile(path, new)
    _write_at_offsets(new, writes)
    if file_state(name, new) != ('on' if want else 'off'):
        os.remove(new)
        return False, 'the patched copy did not verify'
    held = '%s.inuse-%d' % (path, int(time.time()))
    try:
        os.rename(path, held)
    except OSError as e:
        os.remove(new)
        return False, 'MCC holds %s and it could not be renamed: %s' % (dll, e)
    try:
        os.rename(new, path)
    except OSError as e:
        os.rename(held, path)
        return False, 'could not put the patched %s in place: %s' % (dll, e)
    return True, 'swapped in while MCC runs (applies at its next start)'


def _live(name, fn):
    """fn(h, base, p) on the running MCC; None when MCC or this game's dll is not there."""
    import death_penalty as dp
    p = option_patch(name)
    pid = dp.find_pid()
    if not pid:
        return None
    h = dp.k32.OpenProcess(dp.ACCESS, False, pid)
    if not h:
        return (False, 'OpenProcess failed -- run elevated')
    try:
        base = dp.module_base(pid, os.path.basename(p['dll']).encode())
        return fn(h, base, p) if base else None
    finally:
        dp.k32.CloseHandle(h)


def live_state(h, base, p):
    import death_penalty as dp
    return _classify(lambda rva, n: dp.read(h, base + rva, n), p['sites'], live_delta=True)


def live_set(h, base, p, want):
    import death_penalty as dp
    state = live_state(h, base, p)
    if state == 'unknown':
        return False, ('the running %s does not hold the expected bytes -- this MCC build '
                       'differs, refusing to write' % os.path.basename(p['dll']))
    for s, blob in _writes(p, state, want):
        ok, err = dp.write(h, base + s['rva'], blob)
        if not ok:
            return False, '+0x%X: %s' % (s['rva'], err)
    return True, None


def sync(on, quiet=True, games=OPTION_GAMES):
    """One call for the enhancer: every game's sites on (or back to stock) in the running
    MCC and in its dll file. Result rows (tag = the dll); never raises. sig=False keeps
    them out of the patch code: the option changes when maps load, not the gameplay."""
    target = 'on' if on else 'off'
    out = []
    for name in games:
        p = option_patch(name)
        dll = os.path.basename(p['dll'])
        row = {'tag': dll, 'effect': OPTION_NAME, 'sig': False}

        def add(field, ok, old, msg):
            if quiet and ok and old == target:
                return
            out.append({**row, 'field': field, 'ok': ok, 'old': old,
                        'new': target if ok else None,
                        'reason': None if ok else msg, **({'note': msg} if ok and msg else {})})

        def live(h, base, p):
            old = live_state(h, base, p)
            ok, err = live_set(h, base, p, on)
            add('running MCC', ok, old, err)
        try:
            r = _live(name, live)
            if isinstance(r, tuple):
                add('running MCC', False, None, r[1])
        except Exception as e:                  # never fatal to a map patch
            add('running MCC', False, None, str(e))
        if not os.path.exists(p['dll']):
            # that game is not installed here: a normal state, so a skip, but a said one
            # (it was a bare `continue`, which also hid a wrong folder; review R2b, C1)
            if on or not quiet:
                out.append({**row, 'field': '%s file' % dll, 'ok': True, 'skip': True,
                            'reason': '%s not found -- not installed there, nothing to '
                                      'switch' % p['dll']})
            continue
        try:
            old = file_state(name)
            ok, msg = file_set(name, on)
            add('%s file' % dll, ok, old, msg)
        except Exception as e:
            add('%s file' % dll, False, None, str(e))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--apply', nargs='+', default=[], choices=sorted(PATCHES))
    ap.add_argument('--revert', nargs='+', default=[], choices=sorted(PATCHES))
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--sync', choices=('on', 'off'),
                    help='what the enhancer option does: Halo 3 + ODST + Reach, live and file')
    a = ap.parse_args(argv)
    if a.check:
        check()
        return 0
    if a.sync:
        for r in sync(a.sync == 'on', quiet=False):
            print('  %-16s %-18s %s %s' % (r['tag'], r['field'],
                                           'SKIP' if r.get('skip') else
                                           'OK  ' if r['ok'] else 'FAIL',
                                           r.get('note') or r.get('reason') or r.get('new')))
        return 0
    ok = True
    for n in a.apply:
        ok &= apply(n)
    for n in a.revert:
        ok &= apply(n, revert=True)
    for name, p in PATCHES.items():
        print('  %-6s %-8s %s' % (name, state(name).upper(), p['note']))
    if a.apply or a.revert:
        print('\nMCC must be fully restarted for this to take effect.')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
