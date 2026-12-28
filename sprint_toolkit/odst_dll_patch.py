r"""Binary patches for halo3odst.dll, with verify-before-write and a backup.

Same contract as h2_dll_patch.py: every entry records the exact original bytes and
refuses to write unless it finds them, so a game update or a different install is
rejected rather than corrupted. --revert restores. MCC must be fully CLOSED to patch
and fully RESTARTED afterwards -- the dll is mapped at process start, so reloading a
level is not enough.

THE KIKOWANI STARTING-WEAPON FIX -- apply `allow-inactive-weapon`

Why the starting profile silently produced empty hands, found by disassembly rather
than by guessing at map data:

`unit_add_equipment <unit> <starting_profile> <boolean>` is the engine's own "apply a
starting profile", and the HaloScript table hands over its implementation --
0x18039C3F8. It walks the profile's two weapon slots (element size 0x58, slot stride
0x14 starting at the primary tagRef's datum, profile+0x34), and for each one does:

    object_placement_data_new(&data, ...)     0x18037C954
    handle = object_new(&data)                0x18037CF34
    if (handle == -1) continue                <-- the empty hand, no error, no log

Inside object_new, the third early bail-out is:

    mov  ecx, dword ptr [rsi]                 ; the weapon's tag datum
    call 0x18014D4C8                          ; tag_is_active(datum)
    test al, al
    je   fail                                 ; -> returns -1

and 0x18014D4C8 is a plain residency bitmap lookup:

    if (datum == -1) return false
    word = (datum >> 5) & 0x7FF
    return (table[word] >> (datum & 0x1F)) & 1     ; table at [rip+0x7E5374] + 0x2A2F8

0x800 dwords = one bit per tag row. That single bit explains every observation on
sc150 at once: assault_rifle / smg_silenced / automag are active at level start and
work; the carbine and shotgun are active only in the later zone, so they render as
world placements you walk up to but cannot be granted at the start; the rocket
launcher is never active anywhere, which is why it never appeared by any route.

`allow-inactive-weapon` NOPs the 6-byte bail-out in object_new only, leaving the
tag_is_active helper alone so nothing else in the engine changes behaviour.

IMPORTANT -- this lets the engine build an object whose resources it believed were not
resident. That is safe only for a weapon whose pages actually exist in the map. Check
first, per map:

    python h3_raw_residency.py sc150 --survey

On sc150 that clears 15 of 17 weapons; rocket_launcher and spartan_laser have no
pages at all and must never be offered there, patch or no patch.

Usage:
    python odst_dll_patch.py --list
    python odst_dll_patch.py --apply allow-inactive-weapon
    python odst_dll_patch.py --revert allow-inactive-weapon
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mcc_dll  # noqa: E402


def dll_path():
    """halo3odst.dll of the MCC in use (mcc_dll.find_dll), looked up at every call."""
    return mcc_dll.find_dll('halo3odst')


def __getattr__(name):              # `module.DLL` stays readable, and follows the folder
    if name == 'DLL':
        return dll_path()
    raise AttributeError(name)


PATCHES = {
    'allow-inactive-weapon': {
        'offset': 0x0037C380,          # VA 0x18037CF80, inside object_new
        # je fail -- taken when tag_is_active(weapon datum) says the tag is not
        # resident in the current zone set. Six bytes, so six NOPs keep every other
        # instruction at its address.
        'original': bytes.fromhex('0f84ef0c0000'),
        'patched': bytes.fromhex('909090909090'),
        'note': 'object_new stops refusing to build a tag the zone set has not '
                'marked active -- the Kikowani starting-weapon fix',
    },
    # object_new's residency gate is now known to be the ONLY one in that function --
    # the "active tags" bitmap at +0x2A2F8 is read from exactly one place besides the
    # code that builds it. So with `allow-inactive-weapon` on, object_new hands back a
    # real object and the refusal has to be downstream, in the give-weapon-to-unit
    # routine 0x18039CA58, whose two early rejects these are. When it returns false the
    # caller immediately deletes the object again (0x18039C893 -> 0x18037E4A4), which
    # looks identical to "never created": empty hands, no error.
    'weapon-handover-pending': {
        'offset': 0x0039BED8,          # VA 0x18039CAD8, in give-weapon-to-unit
        # jne reject -- taken when byte [weapon + 0x155] is non-zero. The sibling field
        # +0x154 is where the profile code ORs in bit 4, so this pair is object state;
        # +0x155 is the best candidate for "resources not ready yet".
        'original': bytes.fromhex('0f8538040000'),
        'patched': bytes.fromhex('909090909090'),
        'note': 'give-weapon-to-unit stops rejecting an object whose +0x155 is set',
    },
    'weapon-handover-flag': {
        'offset': 0x0039BECB,          # VA 0x18039CACB, same function, first reject
        # jne reject -- bit 7 of dword [weapon + 4].
        'original': bytes.fromhex('0f8545040000'),
        'patched': bytes.fromhex('909090909090'),
        'note': 'give-weapon-to-unit stops rejecting on object flag bit 7',
    },
    'tag-always-active': {
        'offset': 0x0014C8ED,          # VA 0x18014D4ED, inside tag_is_active
        # jae not_active -- the bitmap test itself. Blunter: EVERY caller in the
        # engine now believes every tag is resident. Kept as a fallback in case the
        # refusal turns out to have a second site, but prefer the surgical patch.
        'original': bytes.fromhex('7303'),
        'patched': bytes.fromhex('9090'),
        'note': 'DANGEROUS FALLBACK: tag_is_active returns true for every tag',
    },
}


def _verify(data, p):
    o, n = p['offset'], len(p['original'])
    return bytes(data[o:o + n])


def apply(name, revert=False, dll=None):
    dll = dll or dll_path()
    p = PATCHES[name]
    want = p['patched'] if revert else p['original']
    give = p['original'] if revert else p['patched']
    with open(dll, 'rb') as f:
        data = bytearray(f.read())
    found = _verify(data, p)
    if found == give:
        print('  %s: already %s' % (name, 'reverted' if revert else 'applied'))
        return True
    if found != want:
        print('  %s: REFUSING -- expected %s at 0x%08X, found %s'
              % (name, want.hex(), p['offset'], found.hex()))
        return False
    bak = dll + '.bak'
    if not os.path.exists(bak):
        shutil.copy2(dll, bak)
        print('  backed up to %s' % os.path.basename(bak))
    data[p['offset']:p['offset'] + len(give)] = give
    with open(dll, 'wb') as f:
        f.write(data)
    print('  %s: %s at 0x%08X (%s -> %s)'
          % (name, 'reverted' if revert else 'applied', p['offset'],
             want.hex(), give.hex()))
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dll', default=dll_path())
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--apply', action='append', default=[])
    ap.add_argument('--revert', action='append', default=[])
    a = ap.parse_args(argv)

    if not os.path.exists(a.dll):
        raise SystemExit('not found: %s' % a.dll)
    if a.list or not (a.apply or a.revert):
        with open(a.dll, 'rb') as f:
            data = f.read()
        print('halo3odst.dll (%d bytes)' % len(data))
        for name, p in PATCHES.items():
            found = _verify(data, p)
            state = ('APPLIED' if found == p['patched'] else
                     'clean' if found == p['original'] else 'UNKNOWN(%s)' % found.hex())
            print('  %-24s %-16s %s' % (name, state, p['note']))
        return 0
    ok = True
    for n in a.apply:
        ok &= apply(n, False, a.dll)
    for n in a.revert:
        ok &= apply(n, True, a.dll)
    print('\nMCC must be fully restarted for this to take effect.')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
