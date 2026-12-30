r"""The MCC data files this tool rewrites outside the maps -- `Data\UI\scoredb.xml`,
`data\careerdb\careerdb.xml` and their side files -- read and written so that the live file
is never half-written and the shipped bytes come back exactly.

    text = read_text(path)                 # utf-8, line endings kept as they are (newline='')
    write_text_atomic(path, text)          # temp file beside the target, flush + fsync, os.replace
    copy_atomic(src, dst)                  # the same for a byte-for-byte copy (a restore)

MCC parses both files once at startup, so a truncated file is what it would run with for a
whole session: an in-place `open(path, 'w')` truncates first and writes second, and a kill, a
crash or a full disk between the two leaves exactly that. The temp file sits BESIDE the target
(os.replace is atomic within one volume only), is flushed and fsynced before the replace, and is
removed again on any failure, so the live file is either the old bytes or the new ones (review
U4 B9). Line endings are kept as read -- the shipped files are CRLF -- so a scale of 1 or a
restore puts the shipped BYTES back and an 'is the live file stock' test may compare bytes
(note N7). Standard library only: scoredb_patch and careerdb_patch import this and must stay
importable without the GUI.

THE STOCK COPY IS NOT TRUSTED FOREVER (review U4 C1). Beside each `<file>.bak` sits
`<file>.bak.meta`: the sha256 of the .bak and of the bytes this tool last wrote into the live
file. `guard()` runs at the start of every write and restore: a live file equal to the .bak is
stock, one equal to the last write (or, without a reliable record, one that differs from the
.bak in values only -- `skeleton`) is ours; anything else was replaced from outside -- an MCC
update that shipped a new file, a Steam verify followed by an edit -- and is taken as the NEW
stock file: the .bak is refreshed from it (only when it passes the caller's `pristine` test,
where one exists) and the caller says so in its row. Without this, every patch and the Revert
button kept rewriting a post-update file from the pre-update copy, reported as a success.

ONLY A WHOLE FILE BECOMES THE STOCK COPY (review U8, item T1). "Anything else" used to include a
live file that an outside fault had cut short, emptied or filled with zeros: it replaced the only
good .bak (a careerdb.xml cut to 4,096 bytes became the stock copy, and a cut that left the
tool's own scaled values made THOSE the stock values). So, before a file is taken as the new
stock copy, `damage()` asks that it is a whole XML document -- it parses, so its root element is
closed -- with the stock copy's root element, and no smaller than half the stock copy; otherwise
StockError, nothing written, the .bak as it was. The old stock copy is not overwritten either: it
stays beside the new one as `<file>.bak.replaced-<date>`, and the new one is written through a
temp file. A stock copy that is itself no whole file is not written from: StockError until a
stock file is put in the live file's place, which then becomes the stock copy. (No message
advises a Steam verify: it would replace the rebuilt maps too -- review N20.) The FIRST stock
copy is tested too, by the callers before they take it (`require_whole`; review R4b FB14): with
no .bak yet `guard` does not run.

THE RECORD IS WRITTEN BEFORE THE FILE (review U8, item T2). The hash used to go on record only
AFTER a write, so a kill between the two left a file of ours that no record knew, and the
values-only test had to run always to catch it. That test cannot tell an MCC update that changed
nothing but values from an edit of ours: such an update was classed 'ours' and rolled back from
the old .bak on every patch, without a word. Now every write goes through `write_recorded` /
`copy_recorded`: the sha256 of the bytes ABOUT to be written goes on record first
(`pending_sha256`, beside the last finished write's `written_sha256`), then the file is
replaced, then the record is closed. Whichever of the two files a kill leaves is on record, so
with such a record (`record` = 2 in the meta) the values-only test is no longer needed and no
longer made: a file that is neither the .bak nor one of the two recorded writes was replaced
from outside, whatever it differs in. The record holds ONE pending hash, so `guard` closes an
intent whose write did happen -- the live file is the pending one -- before the next one is
recorded (review R4b FB13): two failed writes in a row no longer leave our own file on no
record. A meta from before this protocol has no `record` mark and
keeps the values-only test until the first write of this version closes its record; a writer
that does not record (there is none left: sprint_toolkit/metagame_test.py records too) would be
taken for an outside replacement.

    state = guard(live, bak, skeleton, pristine, 'scoredb.xml', notes)   # 'stock' | 'ours' | 'refreshed'
    record_bak(bak)                     # after seeding the .bak
    write_recorded(live, bak, text)     # every write into the live file: record, write, record
    copy_recorded(src, live, bak)       # the same for a byte-for-byte copy (a restore)
"""
import hashlib
import json
import os
import shutil
import time
import xml.etree.ElementTree as ET


class StockError(RuntimeError):
    """The live file is neither the stock copy nor this tool's own write, and fails the pristine
    test too, so it cannot be taken as a new stock file. Nothing is written."""


def read_text(path):
    """The file as text, utf-8, with its line endings untouched."""
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text_atomic(path, text, newline=''):
    """Write `text` so that no reader ever sees half a file and no failure leaves one.
    `newline=''` writes the text's own line endings (what read_text returned)."""
    path = str(path)
    tmp = path + '.tmp'
    try:
        with open(tmp, 'w', encoding='utf-8', newline=newline) as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def copy_atomic(src, dst):
    """`dst` = the bytes of `src` (a .bak put back), through a temp file beside `dst`."""
    dst = str(dst)
    tmp = dst + '.tmp'
    try:
        with open(src, 'rb') as f, open(tmp, 'wb') as o:
            shutil.copyfileobj(f, o)
            o.flush()
            os.fsync(o.fileno())
        os.replace(tmp, dst)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


# ---- the stock copy and what was written over it -----------------------------------------

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def meta_path(bak):
    return str(bak) + '.meta'


def read_meta(bak):
    try:
        with open(meta_path(bak), encoding='utf-8') as f:
            m = json.load(f)
        return m if isinstance(m, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_meta(bak, meta):
    write_text_atomic(meta_path(bak), json.dumps(meta, indent=1, sort_keys=True))


#: the `record` mark of a meta whose writes all went on record BEFORE they were made
RECORD = 2


def record_bak(bak):
    """Called once the .bak was seeded: remember which bytes the stock copy has. The live file
    IS the stock copy at this moment, so the record is reliable from here on."""
    meta = read_meta(bak)
    meta['bak_sha256'] = sha256(bak)
    meta.setdefault('taken', time.strftime('%Y-%m-%d'))
    meta['record'] = RECORD
    _write_meta(bak, meta)


def record_intent(bak, sha):
    """Called BEFORE a write into the live file, with the sha256 of the bytes about to be
    written: `pending_sha256`. The last finished write stays on record beside it, so the live
    file is on record whether or not the write happens."""
    meta = read_meta(bak)
    meta['pending_sha256'] = sha
    meta['record'] = RECORD
    if not meta.get('bak_sha256'):
        meta['bak_sha256'] = sha256(bak)
    _write_meta(bak, meta)


def record_write(live, bak):
    """Called after every write into the live file: remember what this tool put there, and
    close the intent that record_intent opened."""
    meta = read_meta(bak)
    meta['written_sha256'] = sha256(live)
    meta.pop('pending_sha256', None)
    if not meta.get('bak_sha256'):
        meta['bak_sha256'] = sha256(bak)
    _write_meta(bak, meta)


def write_recorded(live, bak, text):
    """The live file = `text` (its own line endings), atomically, on record before and after."""
    record_intent(bak, hashlib.sha256(text.encode('utf-8')).hexdigest())
    write_text_atomic(live, text)
    record_write(live, bak)


def copy_recorded(src, live, bak):
    """The live file = the bytes of `src` (the .bak put back, a snapshot), atomically, on
    record before and after."""
    record_intent(bak, sha256(src))
    copy_atomic(src, live)
    record_write(live, bak)


def _xml_root(path):
    """The tag of the root element of the XML file at `path`. Raises for a file that is not a whole
    document: cut short (its root is not closed), emptied, filled with zeros."""
    with open(path, 'rb') as f:
        return ET.parse(f).getroot().tag


def require_whole(live, label):
    """StockError when `live` is no whole XML document. Asked before the FIRST stock copy is
    taken from it (review R4b FB14). `guard` asks `damage` about a file it is about to take as
    the stock copy, but `guard` runs only once a .bak exists: the first patch copied whatever
    lay there, so a careerdb.xml cut short became the stock copy while the patch reported
    success. `damage` cannot be asked here -- it measures the file against the stock copy, and
    there is none yet -- so this is the parse alone: the root element is closed."""
    try:
        _xml_root(live)
    except Exception as e:                   # ParseError, a decoding error, an unreadable file
        raise StockError('%s is not a whole XML file (%s) and there is no stock copy of it yet '
                         '-- nothing written and no stock copy taken; put a whole %s in its '
                         'place (that one file), then patch again' % (label, e, label))


def damage(live, bak):
    """Why `live` cannot be a new stock file -- a sentence -- or None. It has to be a whole XML
    document (so its root element is closed) with the stock copy's root element, and at least half
    the stock copy's size: an MCC update adds or changes rows, it does not halve the file."""
    try:
        root = _xml_root(live)
    except Exception as e:                   # ParseError, a decoding error, an unreadable file
        return 'it is not a whole XML file (%s)' % e
    try:
        want = _xml_root(bak)
    except Exception:
        want = None                          # a damaged stock copy is no yardstick
    if want is not None and root != want:
        return 'its root element is <%s>, the stock copy has <%s>' % (root, want)
    size, stock = os.path.getsize(live), os.path.getsize(bak)
    if want is not None and size * 2 < stock:
        return 'it is %d bytes, less than half the stock copy (%d)' % (size, stock)
    return None


def _whole_stock(bak, label):
    """StockError when the stock copy itself is no whole XML file: nothing may be written from it."""
    try:
        _xml_root(bak)
    except Exception as e:
        raise StockError('the stock copy of %s (%s) is damaged (%s) -- nothing written; put a '
                         'stock %s in the live file\'s place (that one file), then patch again: '
                         'it becomes the stock copy'
                         % (label, os.path.basename(str(bak)), e, label))


def _keep_old(bak):
    """Copy the stock copy that is about to be replaced to `<bak>.replaced-<date>` (a free name)
    and return that path."""
    stem = '%s.replaced-%s' % (bak, time.strftime('%Y-%m-%d'))
    kept, n = stem, 1
    while os.path.exists(kept):
        n += 1
        kept = '%s-%d' % (stem, n)
    copy_atomic(bak, kept)
    return kept


def guard(live, bak, skeleton, pristine=None, label='the file', notes=None):
    """What the live file is, against its .bak: 'stock' (the .bak's bytes), 'ours' (this tool's
    last write or the one it was about to make -- or, without a reliable record, a file that
    differs from the .bak in values only, as `skeleton(text)` sees it) or 'refreshed': another
    file underneath the stock copy, taken as
    the new stock file -- the .bak is replaced by it (the old one kept beside it), the meta
    reset, and a line appended to `notes`. A replaced file that is not whole (`damage`) or that
    fails `pristine(text)` raises StockError instead: the caller must not write over something
    it cannot name, and a damaged file must not become the stock copy. StockError too when the
    stock copy itself is damaged: the caller would write the live file from it."""
    live_h, bak_h = sha256(live), sha256(bak)
    if live_h == bak_h:
        _whole_stock(bak, label)
        return 'stock'
    meta = read_meta(bak)
    if live_h == meta.get('written_sha256'):
        _whole_stock(bak, label)
        return 'ours'                     # the last finished write
    if live_h == meta.get('pending_sha256'):
        # The write that was cut off AFTER the file was replaced: the file is ours, and its
        # hash becomes the WRITTEN one here, before the caller records its next intent
        # (review R4b FB13). record_intent keeps one pending hash; written over an intent
        # that was never closed, this file was on no record once the next write failed too,
        # and the patch after that took it -- our own scaled file -- for an MCC update and
        # made it the stock copy. If this meta write fails, guard raises and no intent is
        # recorded: the pending hash survives.
        _whole_stock(bak, label)
        meta['written_sha256'] = live_h
        meta.pop('pending_sha256', None)
        _write_meta(bak, meta)
        return 'ours'
    try:
        live_t = read_text(live)
    except UnicodeError as e:
        raise StockError('%s matches neither its stock copy nor this tool\'s last write, and it '
                         'is not a whole XML file (%s) -- left alone; copy the stock copy (%s) '
                         'over it, then patch again' % (label, e, os.path.basename(str(bak))))
    try:
        bak_t = read_text(bak)
    except UnicodeError:
        bak_t = None                      # a damaged stock copy: only a whole live file helps
    if meta.get('record') != RECORD and bak_t is not None and skeleton(live_t) == skeleton(bak_t):
        # No reliable record (a .bak older than the record, or a meta from before the hash
        # went on record first): the same rows with other values are taken for an edit of
        # ours. With a reliable record they are not -- every write of ours is on it, so this
        # is a new stock file that differs in values only (review U8, T2).
        _whole_stock(bak, label)
        return 'ours'
    why = damage(live, bak)
    if why:
        raise StockError('%s matches neither its stock copy nor this tool\'s last write, and '
                         '%s -- left alone, the stock copy is untouched; copy the stock copy '
                         '(%s) over it, then patch again'
                         % (label, why, os.path.basename(str(bak))))
    if pristine is not None and not pristine(live_t):
        raise StockError('%s matches neither its stock copy nor this tool\'s last write, and '
                         'is not a stock file either -- left alone; copy the stock copy (%s) '
                         'over it, then patch again' % (label, os.path.basename(str(bak))))
    taken = meta.get('taken') or time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(bak)))
    kept = _keep_old(bak)                 # the old stock copy stays, under another name
    copy_atomic(live, bak)
    _write_meta(bak, {'bak_sha256': live_h, 'written_sha256': None, 'record': RECORD,
                      'taken': time.strftime('%Y-%m-%d'), 'replaced_copy_of': taken,
                      'replaced_copy_kept_as': os.path.basename(kept)})
    if notes is not None:
        notes.append('%s was replaced underneath the stock copy of %s (an MCC update?): the '
                     'live file is the new stock copy; the old one is kept as %s'
                     % (label, taken, os.path.basename(kept)))
    return 'refreshed'
