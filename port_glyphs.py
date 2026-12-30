r"""Put the weapon ports' pickup/HUD glyphs into MCC's LIVE icon font packages -- on any
machine.

WHY: Halo 3, ODST, Reach and Halo 4 draw their weapon pictograms from loose files beside
the maps, `<game>\maps\fonts\font_package_icon[_x2|_x3|_x4].bin`. A ported weapon's lines
carry the port's own private-use character, so the packages must hold its glyph. A map
rebuild never touches them -- but a Steam update or "verify" restores the stock files,
and a co-op partner's install never had the glyphs. This puts them back.

WHAT IT CARRIES: `port_glyphs.json`, beside this file -- the finished glyph RECORDS
(already encoded), one per package, captured from the packages the port tools wrote and
proven in game. No kit, Blender, mesh or source art is needed at run time; only the
standard library and h3_font_repack.py (sprint_toolkit), which rebuilds a package around
added glyphs and rewrites its block index.

    halo3      U+E06A font 2   SAW            x1 x2 x3
    halo3odst  U+E04A font 3   SAW            x1 x2 x3
    haloreach  U+E052 font 3   SAW            x1 x2 x3
    halo4      U+E1F6 font 2   Focus Rifle    x1 x2 x3 x4
    halo2      U+E13D SAW, U+E13E Assault Rifle -- the eight English HUD fonts in
               halo2\h2_fonts (one font per FILE, no package: the _h2_* functions; the
               records carry their payloads; header +0x10 raised to the captured value)
               -- added 2026-10-21 by the H2 AR pilot; restoring stock gives the live
               fonts BYTE FOR BYTE. `--capture --game halo2` after a new H2 port glyph.

SAFETY: a package is only written when every glyph is missing or identical; a different
glyph at a port's code point is reported and left alone -- unless it is an OLDER glyph of
our own (below). Every rebuilt package must pass
the index check and read back with the added records before it replaces the live file
(written to a temp file, flushed to disk, then swapped in; a file MCC holds -- a level of
that game loaded -- is reported as a row and left alone, temp removed). The original is
copied first (backup_dir, or `<name>.port_glyphs_stock` beside it).

Measured 2026-10-03: from the stock packages, adding the stored records reproduces the
live Halo 4 packages BYTE FOR BYTE; for Halo 3 / ODST / Reach (whose glyphs were placed
by the older tools) the same glyph set and font headers, the blocks ordered differently
-- the repacked layout is the one proven in game by the growth test.

FOR THE ENHANCER (patch time, one call per game):
    import port_glyphs
    rows = port_glyphs.ensure('halo4', mcc_root())       # rows like the patcher's
A frozen build needs, in halo_enhancer.spec: pathex=['sprint_toolkit'],
hiddenimports=['h3_font_repack', 'port_glyphs'], datas += [('port_glyphs.json', '.')].

COMMAND LINE (cmd.exe):
    python port_glyphs.py                      report every game
    python port_glyphs.py --write              add the missing glyphs
    python port_glyphs.py --game halo4 --write
    python port_glyphs.py --check              validator: missing glyphs / capture not run
    python port_glyphs.py --restore [--check]  put the STOCK packages back (restore(); --check
                                               = the inventory only). 'Revert engine patches'
                                               runs the same verb.
    python port_glyphs.py --capture            DEV: re-read the glyphs from this machine's
                                               live packages against the stock backups on E:

RESTORE (review U4 F1): a package holding a port glyph goes back to its stock copy --
`<name>.port_glyphs_stock` beside it (or the dev backup on E:) -- only when that copy checks
as STOCK (its index passes, it holds no glyph at a port code point) and the live package is
that copy plus our glyphs (every other glyph identical): a copy that no longer matches the
live package is stale (the package was replaced since -- an MCC update) and is left alone,
as is a package with no copy at all (only the stock file itself, put back by hand, helps); a package
without a port glyph is already stock and, when it has no copy yet, becomes its own.

A GLYPH OF OURS REDRAWN (review R2c-u4 G1): v0.7.1 shipped another Halo 2 SAW glyph at
U+E13D than every release since; a font it wrote kept that glyph, was taken for foreign and
got none of the later ones. port_glyphs.json `replaced` = {game: {file: {code point: [digest
of each record the project has replaced]}}}. When every different glyph in a file is one of
those, the file is built again from its stock copy, under the tests of RESTORE, with all of
today's glyphs. A foreign glyph still leaves the whole file alone. `--capture` keeps the
list: it adds the digest of any record it replaces.

THE COPY FOLLOWS THE GAME (review R2c-u4 G2): a live file that is whole (_h2_sound /
_pack_sound) and holds none of our glyphs IS the stock file, whatever the copy beside it
says -- an MCC update replaced it. ensure() and restore() then make it the new copy; the old
one stays as `<copy>.replaced-<time>`. Nothing else ever becomes a copy: not a file that
holds a port glyph, not a damaged one (that one is refused, not patched).
"""
import argparse
import base64
import hashlib
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, 'sprint_toolkit'), getattr(sys, '_MEIPASS', '')):
    if _p and _p not in sys.path:
        sys.path.insert(0, _p)
import h3_font_repack as fr                                       # noqa: E402

DATA = 'port_glyphs.json'
#: every row's tag: a write into THIS machine's MCC files, not into the map -- the patch
#: signature leaves such rows out of the co-op code (halo_patch.is_machine_row, review U4 F3)
MACHINE_TAG = 'MCC files'
#: per game: block size, glyph record header size, packages
GAMES = {
    'halo3': (0xC000, 16, ('font_package_icon.bin', 'font_package_icon_x2.bin',
                           'font_package_icon_x3.bin')),
    'halo3odst': (0xC000, 16, ('font_package_icon.bin', 'font_package_icon_x2.bin',
                               'font_package_icon_x3.bin')),
    'haloreach': (0xC000, 16, ('font_package_icon.bin', 'font_package_icon_x2.bin',
                               'font_package_icon_x3.bin')),
    'halo4': (0x10000, 12, ('font_package_icon.bin', 'font_package_icon_x2.bin',
                            'font_package_icon_x3.bin', 'font_package_icon_x4.bin')),
}
#: DEV only (--capture): the stock packages backed up before any port glyph went in
STOCK = {'halo3': r'E:\HaloBackups\h3_live_fonts', 'halo3odst': r'E:\HaloBackups\odst_live_fonts',
         'haloreach': r'E:\HaloBackups\reach_live_fonts', 'halo4': r'E:\HaloBackups\h4_live_fonts'}
PORT_NAMES = {'halo3': 'SAW', 'halo3odst': 'SAW', 'haloreach': 'SAW', 'halo4': 'Focus Rifle'}


# --- HALO 2 (the AR pilot, 2026-10-21) --------------------------------------------------
# Halo 2 keeps one font per FILE in `halo2\h2_fonts\` (no package; h2_font.py decoded it):
#   0x200 header (+0x0C glyph count), 0x400 the character map -- one u32 per codepoint,
#   0x10000 of them, value = glyph index, the value that FILLS it = "nothing" (per font) --
#   0x40400 the glyph table, 16 bytes a glyph (u16 advance, size, w, h, x, y; u32 absolute
#   payload offset), then the payloads. A port adds a glyph the way h2_font_add.py does: a
#   record at the end of the table (every payload offset +16), its payload at the end of the
#   file, its codepoint's slot, the count + 1. Standard library only: a frozen enhancer needs
#   nothing new. The eight English fonts that draw HUD text carry the ports' pickup icons
#   (U+E13D the SAW, U+E13E the Assault Rifle ...; h2_port_glyph.py drew them).
H2_FONTS = ('conduit-9', 'conduit-12', 'conduit-13', 'fixedsys-9',
            'handel_gothic-11', 'handel_gothic-13', 'handel_gothic-24', 'MSLCD-14')
H2_STOCK = r'E:\HaloBackups\h2_fonts'
_H2_HEADER, _H2_CHARMAP, _H2_CODEPOINTS, _H2_RECORD = 0x200, 0x400, 0x10000, 16
_H2_GLYPHS = _H2_CHARMAP + _H2_CODEPOINTS * 4
#: header +0x10, u16: raised by `tool replace-font-char` for a big glyph (stock conduit-12 7592,
#: MSLCD-14 1480 -> 10029 in every font once the 160x62 port icons went in) -- most likely the
#: largest-glyph buffer the engine allocates. A restore raises it to the captured live value
_H2_BUFFER = _H2_HEADER + 0x10


def _h2_blank(d):
    counts = {}
    for cp in range(0, _H2_CODEPOINTS, 7):
        v = struct.unpack_from('<I', d, _H2_CHARMAP + cp * 4)[0]
        counts[v] = counts.get(v, 0) + 1
    return max(counts, key=counts.get)


def _h2_glyphs(d):
    """{codepoint: (record without its offset (12 bytes), payload)} of every mapped glyph."""
    none = _h2_blank(d)
    out = {}
    for cp in range(_H2_CODEPOINTS):
        i = struct.unpack_from('<I', d, _H2_CHARMAP + cp * 4)[0]
        if i == none:
            continue
        at = _H2_GLYPHS + i * _H2_RECORD
        rec = d[at:at + 12]
        size = struct.unpack_from('<H', d, at + 2)[0]
        off = struct.unpack_from('<I', d, at + 12)[0]
        out[cp] = (bytes(rec), bytes(d[off:off + size]))
    return out


def _h2_sound(d):
    """Is `d` a WHOLE Halo 2 font: the table fits, the payloads start where it ends and each
    lies inside the file? (_h2_glyphs reads a file cut off inside its payloads without an
    error: the slices only come out short.)"""
    if len(d) <= _H2_GLYPHS:
        return False
    count = struct.unpack_from('<I', d, _H2_HEADER + 0x0C)[0]
    end = _H2_GLYPHS + count * _H2_RECORD
    if not count or end > len(d) or struct.unpack_from('<I', d, _H2_GLYPHS + 12)[0] != end:
        return False
    for i in range(count):
        at = _H2_GLYPHS + i * _H2_RECORD
        off = struct.unpack_from('<I', d, at + 12)[0]
        if off < end or off + struct.unpack_from('<H', d, at + 2)[0] > len(d):
            return False
    return True


def _h2_add(d, cp, rec12, pay):
    """`d` with `cp` mapped to a NEW glyph (h2_font_add.add's layout, the real payload)."""
    count = struct.unpack_from('<I', d, _H2_HEADER + 0x0C)[0]
    table_end = _H2_GLYPHS + count * _H2_RECORD
    if struct.unpack_from('<I', d, _H2_GLYPHS + 12)[0] != table_end:
        raise ValueError('the payloads do not start where the table ends')
    rec = bytearray(rec12)
    struct.pack_into('<H', rec, 2, len(pay))
    out = bytearray(d[:table_end]) + rec + struct.pack('<I', len(d) + _H2_RECORD) \
        + d[table_end:] + pay
    for i in range(count):
        at = _H2_GLYPHS + i * _H2_RECORD + 12
        struct.pack_into('<I', out, at, struct.unpack_from('<I', out, at)[0] + _H2_RECORD)
    struct.pack_into('<I', out, _H2_CHARMAP + cp * 4, count)
    struct.pack_into('<I', out, _H2_HEADER + 0x0C, count + 1)
    return bytes(out)


def _keep_stock(keep, stock, renew=True):
    """`stock`, the bytes of a live file that IS the stock one, as the stock copy `keep`.
    A copy that differs is an older game version's: it is renamed (never overwritten) and
    replaced, unless `renew` is off. True when a copy was written. The caller answers for
    `stock` being whole and free of port glyphs, and catches what this raises."""
    if os.path.exists(keep):
        if not renew:
            return False
        with open(keep, 'rb') as f:
            if f.read() == stock:
                return False
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    fresh, old = keep + '.new', None
    try:
        _put_back(fresh, stock)
        if os.path.exists(keep):
            old = base = keep + '.replaced-' + time.strftime('%Y%m%d-%H%M%S')
            n = 1
            while os.path.exists(old):
                n += 1
                old = '%s-%d' % (base, n)
            os.replace(keep, old)
        os.replace(fresh, keep)
    except BaseException:
        if old and os.path.exists(old) and not os.path.exists(keep):
            os.replace(old, keep)
        if os.path.exists(fresh):
            os.remove(fresh)
        raise
    return True


def _not_whole(name):
    return ('%s holds no port glyph but is not a whole font file (cut off?); left alone -- put '
            'the stock %s back in its place (this one file), then patch again' % (name, name))


def _swap_in(path, out, keep, stock, renew=True):
    """The rebuilt file into place: the stock copy first (`stock` = the live bytes when they
    are the stock file, else None: _keep_stock), then a temp file
    beside the live one, flushed + fsynced, swapped in by os.replace. On ANY failure the
    temp file is removed and the live file is untouched; the error is the caller's to
    report. (Review U4 N3: the write sat outside the try, so a PermissionError -- MCC
    holds a game's fonts while one of its levels is loaded -- escaped the row loop,
    aborted the game's remaining packages, left <name>.port_glyphs_tmp beside the live
    file and made the enhancer report 'port glyphs not checked' over a check that ran.)"""
    if stock is not None:
        _keep_stock(keep, stock, renew)
    _put_back(path, out)


def _h2_digest(glyph):
    """The digest of one _h2_glyphs() value: what the comparison in _h2_ensure looks at (the
    record's size field, bytes 2-3, is the payload's own)."""
    rec, pay = glyph
    return hashlib.sha256(rec[:2] + rec[4:] + pay).hexdigest()[:32]


def _pack_digest(rec, hdr):
    """The digest of one package record, without the padding that may follow it."""
    return hashlib.sha256(rec[:hdr + len(_payload(rec, hdr)[0])]).hexdigest()[:32]


def _cp_key(cp, font=None):
    return 'U+%04X' % cp if font is None else 'U+%04X f%d' % (cp, font)


def _spec_digests(game, glyphs):
    """{code point key: digest} of one file's list in port_glyphs.json."""
    if game == 'halo2':
        return {_cp_key(g['cp']): _h2_digest((base64.b64decode(g['record']),
                                              base64.b64decode(g['payload']))) for g in glyphs}
    return {_cp_key(g['cp'], g['font']): _pack_digest(base64.b64decode(g['record']), GAMES[game][1])
            for g in glyphs}


def _note_replaced(out, game, before, after):
    """--capture: the digest of every record `after` replaces goes on out['replaced'], which
    sits beside `games` because capture() writes a game's section anew."""
    for name, glyphs in after.items():
        if name.startswith('_'):
            continue
        was = _spec_digests(game, before.get(name) or [])
        for key, now in _spec_digests(game, glyphs).items():
            old = ((out.get('replaced') or {}).get(game, {}).get(name, {}).get(key) or [])
            new = [x for x in old + ([was[key]] if was.get(key) not in [None] + old else [])
                   if x != now]
            if new != old:
                out.setdefault('replaced', {}).setdefault(game, {}).setdefault(name, {})[key] = new


def _held(name, game):
    return ('could not write: MCC holds %s while a %s level is loaded -- leave the level '
            'and patch again' % (name, {'halo2': 'Halo 2', 'halo3': 'Halo 3', 'halo3odst': 'ODST',
                                        'haloreach': 'Reach', 'halo4': 'Halo 4'}.get(game, game)))


def _h2_ensure(mcc_root, write=True, backup_dir=None, data=None):
    data = data or load()
    spec = data.get('games', {}).get('halo2') or {}
    rows = []
    for name in H2_FONTS:
        want = spec.get(name) or []
        if not want:
            continue
        row = {'effect': 'port glyph', 'field': 'halo2 %s' % name, 'tag': MACHINE_TAG}
        path = os.path.join(mcc_root, 'halo2', 'h2_fonts', name)
        if not os.path.exists(path):
            rows.append(dict(row, ok=True, skip=True, reason='font not installed'))
            continue
        try:
            d = open(path, 'rb').read()
            have = _h2_glyphs(d)
        except Exception as e:
            rows.append(dict(row, ok=False, reason='unreadable font: %s' % e))
            continue
        missing, clash, older = [], [], []
        known = (data.get('replaced') or {}).get('halo2', {}).get(name, {})
        for g in want:
            rec, pay = base64.b64decode(g['record']), base64.b64decode(g['payload'])
            got = have.get(g['cp'])
            if got is None:
                missing.append((g, rec, pay))
            elif (got[0][:2] + got[0][4:], got[1]) != (rec[:2] + rec[4:], pay):
                (older if _h2_digest(got) in known.get(_cp_key(g['cp']), ()) else clash).append(g)
        if clash:
            rows.append(dict(row, ok=False, reason=_foreign(clash, [g for g, _r, _p in missing])))
            continue
        keep = (os.path.join(backup_dir, 'halo2', name) if backup_dir
                else path + '.port_glyphs_stock')
        base = None
        if older:
            cps = {g['cp'] for g in want}
            base, why = _stock_base(path, 'halo2', name, cps & set(have), have, _h2_glyphs,
                                    _h2_sound, cps, keep)
            if base is None:
                rows.append(dict(row, ok=False, reason=_no_base(older, why)))
                continue
            was = _older_text(older, missing and [g for g, _r, _p in missing])
            missing = [(g, base64.b64decode(g['record']), base64.b64decode(g['payload']))
                       for g in want]
            d, have = base, _h2_glyphs(base)
        if not missing:
            rows.append(dict(row, ok=True, skip=True, reason='glyphs present'))
            continue
        ours = len(missing) < len(want)
        if not ours and not _sound(_h2_sound, d):
            rows.append(dict(row, ok=False, reason=_not_whole(name)))
            continue
        labels = _labels(g for g, _r, _p in missing)
        try:
            out = d
            for g, rec, pay in missing:
                out = _h2_add(out, g['cp'], rec, pay)
            want_buf = (spec.get('_buffer') or {}).get(name)
            if want_buf and struct.unpack_from('<H', out, _H2_BUFFER)[0] < want_buf:
                out = bytearray(out)
                struct.pack_into('<H', out, _H2_BUFFER, want_buf)
                out = bytes(out)
            back = _h2_glyphs(out)
            ok = all(back.get(g['cp'], (b'', b''))[1] == pay for g, _r, pay in missing) and \
                all(back.get(c) == v for c, v in have.items())
        except Exception as e:
            rows.append(dict(row, ok=False, reason='could not add: %s' % e))
            continue
        if not ok:
            rows.append(dict(row, ok=False, reason='the rebuilt font failed its read-back; left alone'))
            continue
        if write:
            try:
                _swap_in(path, out, keep, d if backup_dir or not ours else None,
                         renew=not backup_dir)
            except PermissionError:
                rows.append(dict(row, ok=False, reason=_held(name, 'halo2')))
                continue
            except Exception as e:
                rows.append(dict(row, ok=False, reason='could not write: %s' % e))
                continue
        rows.append(dict(row, ok=True, old='without %s' % labels if base is None else was,
                         new='%s added%s' % (labels, '' if write else ' (dry run)')))
    return rows


def _h2_capture(mcc_root, port_names=None):
    """DEV: Halo 2's port glyphs = what the live fonts map beyond the stock backups (E:),
    in live glyph-index order. Proven: stock + the records gives the live font -- byte for
    byte, else the same glyph set with every payload equal."""
    spec, buf = {}, {}
    for name in H2_FONTS:
        live = open(os.path.join(mcc_root, 'halo2', 'h2_fonts', name), 'rb').read()
        buf[name] = struct.unpack_from('<H', live, _H2_BUFFER)[0]
        stock = open(os.path.join(H2_STOCK, name), 'rb').read()
        lg, sg = _h2_glyphs(live), _h2_glyphs(stock)
        if any(c in lg and lg[c] != sg[c] for c in sg):
            raise SystemExit('halo2 %s: a STOCK glyph differs from the backup' % name)
        none = _h2_blank(live)
        added = sorted((c for c in lg if c not in sg),
                       key=lambda c: struct.unpack_from('<I', live, _H2_CHARMAP + c * 4)[0])
        glyphs = [{'cp': c, 'port': (port_names or {}).get(c, ''),
                   'record': base64.b64encode(lg[c][0]).decode(),
                   'payload': base64.b64encode(lg[c][1]).decode()} for c in added]
        rebuilt = stock
        for c in added:
            rebuilt = _h2_add(rebuilt, c, lg[c][0], lg[c][1])
        if struct.unpack_from('<H', rebuilt, _H2_BUFFER)[0] < buf[name]:
            rebuilt = bytearray(rebuilt)
            struct.pack_into('<H', rebuilt, _H2_BUFFER, buf[name])
            rebuilt = bytes(rebuilt)
        same = _h2_glyphs(rebuilt) == lg and _h2_blank(rebuilt) == none
        print('%-10s %-26s %s  rebuilt from stock: %s%s' % (
            'halo2', name, ', '.join('U+%04X' % c for c in added) or '-',
            'same glyphs' if same else 'MISMATCH', ', byte for byte' if rebuilt == live else ''))
        if not same:
            raise SystemExit('capture refused: halo2 %s does not rebuild' % name)
        spec[name] = glyphs
    spec['_buffer'] = buf
    return spec


def _data_path():
    for d in (HERE, getattr(sys, '_MEIPASS', '')):
        p = os.path.join(d, DATA)
        if d and os.path.exists(p):
            return p
    return os.path.join(HERE, DATA)


def load():
    with open(_data_path(), encoding='utf-8') as f:
        return json.load(f)


def _payload(rec, hdr):
    """(payload, (w, h)) of a glyph record: Halo 3-family header u32 advance, u32 size,
    u16 w, u16 h, ...; Halo 4's u16 advance, u16 size, u16 w, u16 h, ..."""
    if hdr == 16:
        n = struct.unpack_from('<I', rec, 4)[0]
        w, h = struct.unpack_from('<HH', rec, 8)
    else:
        n, w, h = struct.unpack_from('<HHH', rec, 2)
    return rec[hdr:hdr + n], (w, h)


def _with_block(block, fn, *a):
    """h3_font_repack works on a module-wide block size: set it for one call."""
    old = fr.BLOCK
    fr.BLOCK = block
    try:
        return fn(*a)
    finally:
        fr.BLOCK = old


def _add(d, glyphs, block, hdr):
    def go():
        out = d
        for g in glyphs:
            pay, box = _payload(g['rec'], hdr)
            out = fr.repack(out, add=[(g['cp'], g['font'], g['rec'])])
            out = fr.font_header_add(out, g['cp'], g['font'], pay, box)
        ok = fr.check_index(out)[0]
        got = {(c, f): r for c, f, r, _s in fr.entries(out)[1]}
        for g in glyphs:
            r = got.get((g['cp'], g['font']))
            if r is None or r[:len(g['rec'])] != g['rec']:
                ok = False
        return out, ok
    return _with_block(block, go)


def _present(d, block):
    return _with_block(block, lambda: {(c, f): r for c, f, r, _s in fr.entries(d)[1]})


def _pack_sound(d, block):
    """Is `d` a WHOLE package: header +0x410 is the block index's offset, +0x414 the number of
    blocks (h3_font_repack.assemble), the file is exactly that long and the index agrees.
    check_index alone passes a package cut off at any point: it compares the blocks that are
    there with the first of the index."""
    if len(d) <= block:
        return False
    at, blocks = struct.unpack_from('<II', d, 0x410)
    return (len(d) == (1 + blocks) * block and fr.index_at(d) == at
            and _with_block(block, fr.check_index, d)[0])


def _sound(fn, d, *a):
    """`fn(d)`, with a file it cannot even read counted as not whole."""
    try:
        return bool(fn(d, *a))
    except (SystemExit, Exception):
        return False


def ensure(game, mcc_root, write=True, backup_dir=None, data=None):
    """Make `game`'s live icon packages carry every port glyph. Returns patcher-style rows
    ({'effect', 'field', 'ok', 'skip', 'old', 'new', 'reason'}); never raises for a bad
    package -- it reports it and leaves the file alone."""
    data = data or load()
    if game == 'halo2':
        return _h2_ensure(mcc_root, write=write, backup_dir=backup_dir, data=data)
    if game not in GAMES or game not in data.get('games', {}):
        return []
    block, hdr, names = GAMES[game]
    spec = data['games'][game]
    rows = []
    for name in names:
        row = {'effect': 'port glyph', 'field': '%s %s' % (game, name), 'tag': MACHINE_TAG}
        want = [dict(g, rec=base64.b64decode(g['record'])) for g in spec.get(name, [])]
        if not want:
            continue
        path = os.path.join(mcc_root, game, 'maps', 'fonts', name)
        if not os.path.exists(path):
            rows.append(dict(row, ok=True, skip=True, reason='package not installed'))
            continue
        try:
            d = open(path, 'rb').read()
            have = _present(d, block)
        except (SystemExit, Exception) as e:
            rows.append(dict(row, ok=False, reason='unreadable package: %s' % e))
            continue
        missing, clash, older = [], [], []
        known = (data.get('replaced') or {}).get(game, {}).get(name, {})
        for g in want:
            r = have.get((g['cp'], g['font']))
            if r is None:
                missing.append(g)
            elif r[:len(g['rec'])] != g['rec']:
                (older if _pack_digest(r, hdr) in known.get(_cp_key(g['cp'], g['font']), ())
                 else clash).append(g)
        if clash:
            rows.append(dict(row, ok=False, reason=_foreign(clash, missing)))
            continue
        keep = (os.path.join(backup_dir, game, name) if backup_dir
                else path + '.port_glyphs_stock')
        base = None
        if older:
            keys = {(g['cp'], g['font']) for g in want}
            base, why = _stock_base(path, game, name, keys & set(have), have,
                                    lambda x: _present(x, block),
                                    lambda x: _pack_sound(x, block), keys, keep)
            if base is None:
                rows.append(dict(row, ok=False, reason=_no_base(older, why)))
                continue
            was = _older_text(older, missing)
            missing, d = list(want), base
        if not missing:
            rows.append(dict(row, ok=True, skip=True, reason='glyphs present'))
            continue
        ours = len(missing) < len(want)
        if not ours and not _sound(_pack_sound, d, block):
            rows.append(dict(row, ok=False, reason=_not_whole(name)))
            continue
        labels = _labels(missing)
        try:
            out, ok = _add(d, missing, block, hdr)
        except (SystemExit, Exception) as e:
            rows.append(dict(row, ok=False, reason='could not rebuild: %s' % e))
            continue
        if not ok:
            rows.append(dict(row, ok=False, reason='rebuilt package failed its check; left alone'))
            continue
        if write:
            try:
                _swap_in(path, out, keep, d if backup_dir or not ours else None,
                         renew=not backup_dir)
            except PermissionError:
                rows.append(dict(row, ok=False, reason=_held(name, game)))
                continue
            except Exception as e:
                rows.append(dict(row, ok=False, reason='could not write: %s' % e))
                continue
        rows.append(dict(row, ok=True, old='without %s' % labels if base is None else was,
                         new='%s added%s' % (labels, '' if write else ' (dry run)')))
    return rows


def _labels(glyphs):
    return ', '.join('U+%04X %s' % (g['cp'], g.get('port', '')) for g in glyphs)


def _foreign(clash, missing=()):
    """The row of a font file in which ANOTHER picture sits where one of ours belongs (another
    mod's, or a hand edit). The rule stays: the whole file is left alone (the user, 2026-12-29,
    review N20: "Keep today's rule, report it. The cure is not to verify the files"). The row
    says what the player will see, and the one way out: the stock font file put back."""
    who = _ports(clash)
    seen = ('the pickup prompt of %s shows the other picture' % who if who
            else 'the prompt that uses it shows the other picture')
    if missing:
        seen += (', and our pictures that are not in this file yet stay missing (%s)'
                 % (_ports(missing) or '%d' % len(missing)))
    return ('a different glyph already sits at %s; the file is left alone: %s. To get ours, put '
            'the stock font file back in its place (this one file) and patch again'
            % (', '.join('U+%04X' % g['cp'] for g in clash), seen))


def _ports(glyphs, most=6):
    """The weapons a list of glyphs stands for, for a sentence: 'the SAW, the DMR and 12
    more'. A glyph without a weapon's name (a scope picture) counts among the 'more'; ''
    when none has a name."""
    names, rest = [], 0
    for g in glyphs:
        n = g.get('port')
        if not n:
            rest += 1
        elif n not in names:
            names.append(n)
    if not names:
        return ''
    rest += max(0, len(names) - most)
    return ', '.join('the ' + n for n in names[:most]) + (' and %d more' % rest if rest else '')


def _older_text(older, missing):
    return ('an older glyph of ours at %s' % _labels(older)
            + (', without %s' % _labels(missing) if missing else ''))


def _no_base(older, why):
    """The row of a file that holds an older glyph of ours and cannot be built again. The one
    remedy left is the stock font file itself, put back by hand: 'Revert engine patches' asks
    the same stock copy this could not use. (No Steam verify is advised anywhere: it would
    replace the rebuilt maps as well -- review N20, the user's standing rule.)"""
    return ('an older glyph of ours sits at %s, and the file cannot be built again: %s. Put the '
            'stock font file back in its place (this one file), then patch again'
            % (', '.join('U+%04X' % g['cp'] for g in older), why))


def _absent(row):
    """What a dry row of ensure() says is not there, for problems()."""
    old = row['old']
    return 'missing ' + old[len('without '):] if old.startswith('without ') else old


def _stock_copy_for(path, game, name):
    """The stock copy to restore from: beside the live file, else the dev backup."""
    keep = path + '.port_glyphs_stock'
    if os.path.exists(keep):
        return keep
    dev = os.path.join((H2_STOCK if game == 'halo2' else STOCK.get(game, '')) or '', name)
    return dev if dev and os.path.exists(dev) else None


def _put_back(path, stock):
    """The stock bytes into the live file's place (temp + fsync + replace, no copy taken)."""
    tmp = path + '.port_glyphs_tmp'
    try:
        with open(tmp, 'wb') as f:
            f.write(stock)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def _stock_base(path, game, name, ours_live, live_glyphs, stock_glyphs_fn, index_ok_fn, want,
                src=None):
    """(the stock bytes, None) when the stock copy of `path` is whole, free of port glyphs and
    the live file is that copy plus our glyphs (`ours_live`), else (None, the reason). The
    arguments are _restore_one's; `src`: a copy to prefer when it exists."""
    src = src if src and os.path.exists(src) else _stock_copy_for(path, game, name)
    if src is None:
        return None, ('no stock copy beside the file -- only the stock font file itself, put '
                      'back in its place, helps')
    try:
        with open(src, 'rb') as f:
            stock = f.read()
        sg = stock_glyphs_fn(stock)
        if not index_ok_fn(stock):
            raise ValueError('fails the index check')
    except (SystemExit, Exception) as e:
        return None, ('the stock copy %s is not readable as a stock file (%s); '
                      'left alone' % (os.path.basename(src), e))
    if any(k in sg for k in want):
        return None, 'the stock copy %s holds a port glyph itself; left alone' % os.path.basename(src)
    rest = {k: v for k, v in live_glyphs.items() if k not in ours_live}
    unknown = sorted(set(rest) - set(sg))
    if unknown:
        # glyphs neither the stock copy nor port_glyphs.json knows: a port glyph the dev tools
        # put in before --capture ran (problems() names them); restoring would lose it
        return None, ('the live file holds %d glyph(s) port_glyphs.json does not '
                      'know (U+%s): run `port_glyphs.py --capture` first; left alone'
                      % (len(unknown), ', U+'.join('%04X' % (k[0] if isinstance(k, tuple) else k)
                                                     for k in unknown[:6])))
    if rest != sg:
        return None, ('the stock copy %s is stale: the live file is not that copy '
                      'plus our glyphs (replaced since -- an MCC update?); left alone'
                      % os.path.basename(src))
    return stock, None


def _restore_one(path, game, name, live, ours_live, live_glyphs, stock_glyphs_fn, index_ok_fn, want,
                 write, row):
    """One package / font: `live` = its bytes, `ours_live` = our code points present in it,
    `live_glyphs` = {key: record} of it, `stock_glyphs_fn(bytes)` the same for a candidate stock
    copy, `index_ok_fn(bytes)` the structural check, `want` our keys. A row like ensure()'s."""
    src = _stock_copy_for(path, game, name)
    if not ours_live:
        if not _sound(index_ok_fn, live):
            return dict(row, ok=False, reason=_not_whole(name))
        keep, note = path + '.port_glyphs_stock', ''
        if write and src in (None, keep):
            # already stock: it becomes its own stock copy for a later restore, also in place
            # of a copy an MCC update has made stale (review R2c-u4 G2)
            try:
                if _keep_stock(keep, live) and src:
                    note = '; the stock copy beside it was another version and is renewed'
            except Exception as e:
                return dict(row, ok=False, reason='already stock (no port glyph), but its stock '
                                                  'copy could not be written: %s' % e)
        return dict(row, ok=True, skip=True, reason='already stock (no port glyph)' + note)
    stock, why = _stock_base(path, game, name, ours_live, live_glyphs, stock_glyphs_fn, index_ok_fn, want)
    if stock is None:
        return dict(row, ok=False, reason=why)
    labels = ', '.join('U+%04X' % (k[0] if isinstance(k, tuple) else k) for k in sorted(ours_live))
    if write:
        try:
            _put_back(path, stock)
        except PermissionError:
            return dict(row, ok=False, reason=_held(name, game))
        except Exception as e:
            return dict(row, ok=False, reason='could not write: %s' % e)
        if open(path, 'rb').read() != stock:
            return dict(row, ok=False, reason='written, but the file does not read back as the stock copy')
    return dict(row, ok=True, old='with %s' % labels,
                new='stock%s' % ('' if write else ' (dry run)'))


def restore(game, mcc_root, write=True, data=None):
    """Put `game`'s STOCK icon font packages (Halo 2: fonts) back, undoing ensure(): rows
    like ensure()'s; `write=False` is the inventory. See RESTORE in the module docstring
    (review U4 F1). Never raises for a bad file -- it reports it and leaves it alone."""
    data = data or load()
    rows = []
    if game == 'halo2':
        spec = data.get('games', {}).get('halo2') or {}
        for name in H2_FONTS:
            want = {g['cp'] for g in (spec.get(name) or [])}
            if not want:
                continue
            row = {'effect': 'port glyph', 'field': 'halo2 %s' % name, 'tag': MACHINE_TAG}
            path = os.path.join(mcc_root, 'halo2', 'h2_fonts', name)
            if not os.path.exists(path):
                rows.append(dict(row, ok=True, skip=True, reason='font not installed'))
                continue
            try:
                live = open(path, 'rb').read()
                have = _h2_glyphs(live)
            except Exception as e:
                rows.append(dict(row, ok=False, reason='unreadable font: %s' % e))
                continue
            rows.append(_restore_one(path, 'halo2', name, live, want & set(have), have, _h2_glyphs,
                                     _h2_sound, want, write, row))
        return rows
    if game not in GAMES or game not in data.get('games', {}):
        return []
    block, _hdr, names = GAMES[game]
    spec = data['games'][game]
    for name in names:
        want = {(g['cp'], g['font']) for g in spec.get(name, [])}
        if not want:
            continue
        row = {'effect': 'port glyph', 'field': '%s %s' % (game, name), 'tag': MACHINE_TAG}
        path = os.path.join(mcc_root, game, 'maps', 'fonts', name)
        if not os.path.exists(path):
            rows.append(dict(row, ok=True, skip=True, reason='package not installed'))
            continue
        try:
            live = open(path, 'rb').read()
            have = _present(live, block)
        except (SystemExit, Exception) as e:
            rows.append(dict(row, ok=False, reason='unreadable package: %s' % e))
            continue
        rows.append(_restore_one(path, game, name, live, want & set(have), have,
                                 lambda d: _present(d, block),
                                 lambda d: _pack_sound(d, block), want, write, row))
    return rows


def problems(mcc_root, data=None):
    """Validator: what is wrong with the port glyphs on this machine, as messages.
      * every machine: a live package lacks a glyph port_glyphs.json carries (a Steam
        update / verify restored the stock file, or the patch never ran here);
      * the DEV machine (stock backups on E: present): a live package holds a port glyph
        the json lacks -- a new port's glyph that `--capture` was not run for."""
    data = data or load()
    out = []
    for r in _h2_ensure(mcc_root, write=False, data=data):
        if not r.get('ok'):
            out.append('glyph %s: %s' % (r['field'], r.get('reason')))
        elif not r.get('skip'):
            out.append('glyph %s: %s -- run `python port_glyphs.py --write` '
                       '(or patch)' % (r['field'], _absent(r)))
    if os.path.isdir(H2_STOCK):
        known = {name: {g['cp'] for g in (data.get('games', {}).get('halo2') or {}).get(name, [])}
                 for name in H2_FONTS}
        for name in H2_FONTS:
            live_p = os.path.join(mcc_root, 'halo2', 'h2_fonts', name)
            stock_p = os.path.join(H2_STOCK, name)
            if not (os.path.exists(live_p) and os.path.exists(stock_p)):
                continue
            try:
                extra = sorted(set(_h2_glyphs(open(live_p, 'rb').read()))
                               - set(_h2_glyphs(open(stock_p, 'rb').read())) - known[name])
            except Exception:
                continue
            if extra:
                out.append('glyph halo2 %s: U+%s in the live font but not in port_glyphs.json '
                           '-- run `python port_glyphs.py --capture --game halo2` and commit the json'
                           % (name, ', U+'.join('%04X' % c for c in extra)))
    for game, (block, _hdr, names) in GAMES.items():
        for r in ensure(game, mcc_root, write=False, data=data):
            if not r.get('ok'):
                out.append('glyph %s: %s' % (r['field'], r.get('reason')))
            elif not r.get('skip'):
                out.append('glyph %s: %s -- run `python port_glyphs.py --write` '
                           '(or patch)' % (r['field'], _absent(r)))
        stock_dir = STOCK.get(game)
        if not stock_dir or not os.path.isdir(stock_dir):
            continue
        spec = data.get('games', {}).get(game, {})
        for name in names:
            live_p = os.path.join(mcc_root, game, 'maps', 'fonts', name)
            stock_p = os.path.join(stock_dir, name)
            if not (os.path.exists(live_p) and os.path.exists(stock_p)):
                continue
            try:
                live = _present(open(live_p, 'rb').read(), block)
                stock = _present(open(stock_p, 'rb').read(), block)
            except (SystemExit, Exception):
                continue
            known = {(g['cp'], g['font']) for g in spec.get(name, [])}
            extra = sorted(set(live) - set(stock) - known)
            if extra:
                out.append('glyph %s %s: U+%s in the live package but not in port_glyphs.json '
                           '-- run `python port_glyphs.py --capture` and commit the json'
                           % (game, name, ', U+'.join('%04X' % c for c, _f in extra)))
    return out


def capture(mcc_root, games=None):
    """DEV: the port glyphs = what this machine's live packages hold beyond the stock
    backups. Also proves them: stock + records must give the live glyph set and headers.
    `games`: capture only those (the others kept as the json has them)."""
    try:
        out = load()
    except Exception:
        out = {'version': 1, 'games': {}}
    out.setdefault('games', {})
    if games is None or 'halo2' in games:
        names = {}
        try:
            sys.path.insert(0, os.path.join(HERE, 'sprint_toolkit'))
            import ports_h2
            names = {p['reservations']['glyph']: p['name'] for _k, p in ports_h2.all_ports()
                     if (p.get('reservations') or {}).get('glyph')}
        except Exception:
            pass
        before = out['games'].get('halo2') or {}
        out['games']['halo2'] = _h2_capture(mcc_root, names)
        _note_replaced(out, 'halo2', before, out['games']['halo2'])
    for game, (block, hdr, names) in GAMES.items():
        if games is not None and game not in games:
            continue
        spec = {}
        for name in names:
            live = open(os.path.join(mcc_root, game, 'maps', 'fonts', name), 'rb').read()
            stock = open(os.path.join(STOCK[game], name), 'rb').read()
            le, se = _present(live, block), _present(stock, block)
            if any(k in le and le[k] != se[k] for k in se):
                raise SystemExit('%s %s: a STOCK glyph differs from the backup' % (game, name))
            added = sorted(set(le) - set(se))
            glyphs = [{'cp': c, 'font': f, 'port': PORT_NAMES[game],
                       'record': base64.b64encode(le[(c, f)]).decode()} for c, f in added]
            rebuilt, ok = _add(stock, [dict(g, rec=le[(g['cp'], g['font'])]) for g in glyphs],
                               block, hdr)
            same = (_present(rebuilt, block) == le and
                    _with_block(block, fr.index_at, rebuilt) == _with_block(block, fr.index_at, live)
                    and rebuilt[:_with_block(block, fr.index_at, live)]
                    == live[:_with_block(block, fr.index_at, live)])
            print('%-10s %-26s %s  rebuilt from stock: %s%s' % (
                game, name, ', '.join('U+%04X f%d' % (g['cp'], g['font']) for g in glyphs) or '-',
                'same glyphs + headers' if same and ok else 'MISMATCH',
                ', byte for byte' if rebuilt == live else ''))
            if not (same and ok):
                raise SystemExit('capture refused: %s %s does not rebuild' % (game, name))
            spec[name] = glyphs
        before = out['games'].get(game) or {}
        out['games'][game] = spec
        _note_replaced(out, game, before, spec)
    with open(os.path.join(HERE, DATA), 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1)
    print('wrote', os.path.join(HERE, DATA))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--game', choices=sorted(GAMES) + ['halo2'])
    ap.add_argument('--mcc', default=os.path.dirname(HERE), help='MCC install folder')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--backup-dir')
    ap.add_argument('--capture', action='store_true')
    ap.add_argument('--check', action='store_true', help='validator: list problems, exit 1 if any '
                                                        '(with --restore: the inventory only)')
    ap.add_argument('--restore', action='store_true', help='put the STOCK packages back (see RESTORE)')
    a = ap.parse_args()
    if a.capture:
        capture(a.mcc, [a.game] if a.game else None)
        return
    if a.restore:
        for game in ([a.game] if a.game else sorted(GAMES) + ['halo2']):
            for r in restore(game, a.mcc, write=not a.check):
                state = 'skip' if r.get('skip') else ('ok' if r['ok'] else 'FAIL')
                print('%-5s %-36s %s' % (state, r['field'], r.get('reason') or
                                         '%s -> %s' % (r.get('old'), r.get('new'))))
        if a.check:
            print('(inventory only -- drop --check to restore)')
        return
    if a.check:
        found = problems(a.mcc)
        for pr in found:
            print(' ', pr)
        print('%d glyph problem(s)' % len(found))
        sys.exit(1 if found else 0)
    for game in ([a.game] if a.game else sorted(GAMES) + ['halo2']):
        for r in ensure(game, a.mcc, write=a.write, backup_dir=a.backup_dir):
            state = 'skip' if r.get('skip') else ('ok' if r['ok'] else 'FAIL')
            print('%-5s %-36s %s' % (state, r['field'], r.get('reason') or
                                     '%s -> %s' % (r.get('old'), r.get('new'))))
    if not a.write:
        print('(report only -- pass --write to add missing glyphs)')


if __name__ == '__main__':
    main()
