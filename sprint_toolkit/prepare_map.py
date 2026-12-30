r"""Prepare an ODST map for the enhancer: rebuild it, then bake in everything the
restored weapons need. One command per level.

WHAT THIS BAKES, AND WHY IT IS ONE-TIME
`apply_run` patches FROM `<map>.bak` and saves the whole buffer, so anything written
into the baseline survives every future patch -- verified by round-tripping a prepared
map through the same open/save cycle. So none of this belongs in the patcher:

  1. rebuild with the Editing Kit      (brings the tags AND their resources in)
  2. residency for every weapon        (object_new silently refuses a tag whose bit is
                                        clear in the zone tag's Required Tag Pool)
  3. HUD repoint for weapons whose     (ODST never shipped ui\chud\magnum or \smg, so
     chud ODST never shipped            they come back with a NULL HUD Interface)
  4. optional palette slots            (placements index the palette; grants do not)

A BASELINE MUST NOT CARRY A GROWN BLOCK (review U8, item E1; sprint_toolkit/
map_overlap_check.py has the reasons). Step 4 is the one step here that can grow one, so:
the three multiplayer objects of NOT_PLACEABLE get no palette slot unless --placeable
names them; an installed map that is not as the kit builds it is not prepared at all (it
would be copied over the baseline, a patch included); and when the preparation did ask
the map for room, the PREPARATION is not written: the baseline stays exactly as it was.
The live map stays as it was too with --skip-build; without it this tool has installed
the kit build first, so the live map is then the RAW kit build, unprepared (review R4a
FA7: it used to publish that raw build as the baseline as well, before the preparation,
and then say "NOTHING WRITTEN"). The baseline is written once, at the very end, from the
prepared map. Set HALO_ALLOW_GROWN_BASELINE=1 to write both all the same.
odst_prepare_baselines.py is the tool that prepares the kit builds straight into the
baseline store, with the same rules.

WHAT YOU MUST DO FIRST, ONCE PER LEVEL, IN GUERILLA
Open `tags\levels\atlas\<map>\<map>.scenario` and give each cut weapon a Player
Starting Profile whose Primary Weapon is that weapon. A placeholder row the level never
reads is fine, and adding new rows is fine. Without that, `tool` pulls the weapon's tags
in but NOT its geometry, and the map black-screens when the tag is marked resident --
which this script checks for and refuses to ship.

    python prepare_map.py sc150
    python prepare_map.py --all
    python prepare_map.py sc150 --verify-only
    python prepare_map.py sc150 --placeable battle_rifle

MCC MUST BE CLOSED: it holds the map files open and every write fails.
"""
import argparse
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import halo_patch as HP                                          # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h3_zone_pools as Z                                        # noqa: E402
import h3_raw_residency as R                                     # noqa: E402
import odst_ek_build as EK                                       # noqa: E402
import map_vault as V                                            # noqa: E402

GAME = 'Halo 3: ODST'
WEAP_HUD = 0x418                    # weap "HUD Interface" tagRef; datum at +0xC
WEAP_FIRST_PERSON = 0x40C           # block; a player weapon has an fp model here
WEAP_MAGNIFICATION = 0x32E          # int16 "Magnification Levels" -- 0 means no scope
WEAP_MODEL = 0x34                   # tagRef to the hlmt
HLMT_RENDER_MODEL = 0x0             # tagRef to the mode inside that hlmt

# Preference order when a weapon needs a borrowed HUD. Only donors with the SAME
# magnification level count are eligible, so a weapon without a scope never inherits a
# scoped HUD: the magnum and the SMG have 0 levels, while ODST's automag and
# smg_silenced have 1, and borrowing from those promised a zoom the weapon does not
# have. assault_rifle is ODST's plain human HUD and comes first for that reason.
HUD_DONORS = ('assault_rifle', 'smg_silenced', 'automag', 'battle_rifle',
              'plasma_rifle', 'plasma_pistol', 'shotgun', 'spike_rifle',
              'needler', 'brute_shot', 'sniper_rifle', 'carbine')

# ...with an explicit pick where first-match picks badly. Order alone gave the magnum
# ui\chud\assault_rifle -- an assault rifle icon and ammo readout on a pistol, on screen
# all game.
#
# These are only the FALLBACK. A chud named for the weapon itself always wins, so once
# ui\chud\magnum and ui\chud\smg are built in (copied from H3, where both exist and are
# already unscoped) the weapons move onto their real HUDs automatically. Until then the
# ODST counterparts are the closest match: right silhouette, right ammo readout. They
# are SCOPED, which a zoomless weapon should not advertise, but they cannot be stripped
# -- a stock chud is shared with the weapon it was authored for, and taking the scope
# out of ui\chud\automag would take it off the real auto magnum too.
# Override per weapon with --hud NAME=CHUD.
HUD_PREFERRED = {'magnum': 'automag', 'smg': 'smg_silenced'}

# Not given a Weapon Palette slot by default: multiplayer objects the kit builds carry
# with a first-person model, which is all `present` asks for. The enhancer never offers
# them and nothing indexes them, and their three slots were what made the palette GROW on
# every level (the nine baselines of 2026-12-17 carried the grown palette inside a live
# sound array; the user's decision of 2026-12-25 leaves them out). They are left out of
# the residency and the HUD step as well (the user, 2026-12-29, review N19: "Take them
# out, save some space."): nothing in the enhancer hands them out, so their tags need not
# be resident. `--placeable` still brings a name back, for all three steps
# (left_out_of). The verdict table (report) does not judge what was left out.
NOT_PLACEABLE = ('assault_bomb', 'ball', 'flag')


def left_out_of(placeable=()):
    """The multiplayer objects a preparation leaves out altogether -- no residency, no HUD,
    no palette slot: NOT_PLACEABLE without the names --placeable gives."""
    named = {str(p).lower() for p in (placeable or ())}
    return tuple(w for w in NOT_PLACEABLE if w not in named)


# chud_definition (ODSTMCC plugin): HUD Widgets 0x0/0x50, each with Bitmap Widgets
# 0x38/0x54, and both carry State Data 0x8/0x3C. A state's "Unit Zoom State" flags16 at
# +0x26 is bit0 Unzoomed, bit1 Zoom Lvl 1, bit2 Zoom Lvl 2 -- so a widget that renders
# ONLY while zoomed is the scope overlay. Verified across every ODST chud: all six
# scoped HUDs have such widgets and all six unscoped ones have exactly zero.
CHUD_WIDGETS = (0x0, 0x50)
CHUD_BITMAPS = (0x38, 0x54)
CHUD_TEXTS = (0x44, 0x48)
CHUD_STATES = (0x8, 0x3C)
CHUD_ZOOM_AT = 0x26
_ZOOM_LEVELS, _UNZOOMED = 0b110, 0b001


def _chud_block(m, base, blk):
    off, esz = blk
    n, b = m.i32(base + off), HP._block_base(m, base + off)
    return [b + i * esz for i in range(max(0, n))] if b else []


def _scope_only(m, widget):
    """True if every state this widget renders under requires zoom -- i.e. it IS the
    scope. A widget with any unzoomed state (or none at all) is ordinary HUD."""
    states = _chud_block(m, widget, CHUD_STATES)
    if not states:
        return False
    for sd in states:
        z = m.u32(sd + CHUD_ZOOM_AT) & 0xFFFF
        if not (z & _ZOOM_LEVELS) or (z & _UNZOOMED):
            return False
    return True


def strip_scope(m, chud_tag):
    """Drop the scope-only widgets from ONE chud, so a scopeless weapon pointed at it
    stops advertising a zoom it does not have.

    Only ever call this on a chud dedicated to that weapon. Every stock chud is shared
    with the weapon it was authored for -- stripping ui\\chud\\automag would take the
    real auto magnum's scope away too, which is why the magnum needs its own copy.

    Compacts the arrays in place and lowers the counts; nothing grows, so no relocation
    into partition slack is needed.
    """
    removed = 0
    for w in _chud_block(m, chud_tag['base'], CHUD_WIDGETS):
        # nested first: a kept widget may still own scope-only bitmaps (the mask)
        bms = _chud_block(m, w, CHUD_BITMAPS)
        keep = [b for b in bms if not _scope_only(m, b)]
        if len(keep) != len(bms):
            for i, src in enumerate(keep):
                dst = bms[i]
                if dst != src:
                    m.data[dst:dst + CHUD_BITMAPS[1]] = m.data[src:src + CHUD_BITMAPS[1]]
            struct.pack_into('<i', m.data, w + CHUD_BITMAPS[0], len(keep))
            removed += len(bms) - len(keep)
    ws = _chud_block(m, chud_tag['base'], CHUD_WIDGETS)
    keep = [x for x in ws if not _scope_only(m, x)]
    if len(keep) != len(ws):
        for i, src in enumerate(keep):
            dst = ws[i]
            if dst != src:
                m.data[dst:dst + CHUD_WIDGETS[1]] = m.data[src:src + CHUD_WIDGETS[1]]
        struct.pack_into('<i', m.data, chud_tag['base'] + CHUD_WIDGETS[0], len(keep))
        removed += len(ws) - len(keep)
    return removed


def _holdable(m, t):
    """True if this weap tag has a first-person model, i.e. a player can hold it."""
    blk = HP._block_base(m, t['base'] + WEAP_FIRST_PERSON)
    n = m.i32(t['base'] + WEAP_FIRST_PERSON)
    return bool(blk and n > 0 and m.u32(blk + 0xC) != 0xFFFFFFFF)


def _weap(m, base):
    """The weap tag named `base`, preferring the one a player can actually hold.

    Basenames are NOT unique. sc100 carries two weap tags called `flak_cannon` --
    `objects\\characters\\hunter\\hunter_flak_cannon\\flak_cannon` and
    `objects\\weapons\\support_high\\flak_cannon\\flak_cannon` -- and taking the first
    match found the Hunter's, which has no first-person animation, so a perfectly
    healthy weapon was reported as having no geometry.
    """
    hits = [t for t in m.tags if t.get('class') == 'weap' and t.get('name')
            and str(t['name']).rsplit('\\', 1)[-1].lower() == base.lower()]
    if not hits:
        return None
    return next((t for t in hits if _holdable(m, t)), hits[0])


def geometry(m, zone_base, base):
    """(mode chunks, jmad chunks) owned by this weapon's family.

    A weapon whose model and animation own no chunks has no geometry in the map: the
    scenario references it but `tool` never gathered it. Marking such a tag resident is
    what black-screens the game, so this is the gate everything else hangs off.
    """
    owned = Z.chunks_by_tag(m, zone_base)
    wt = _weap(m, base)

    def chunks_of(tag_id):
        return len(owned.get(tag_id & 0xFFFF, [])) if tag_id != 0xFFFFFFFF else 0

    # Follow the model reference rather than matching names. A variant reuses the base
    # weapon's model -- l300 carries rocket_launcher_vm, the Vidmaster launcher, whose
    # own folder holds no `mode` at all -- so counting models by name reports zero and
    # condemns a weapon that is perfectly fine.
    mode = 0
    if wt:
        hlmt_id = m.u32(wt['base'] + WEAP_MODEL + 0xC)
        if hlmt_id != 0xFFFFFFFF:
            ht = m.tag(hlmt_id & 0xFFFF) if hasattr(m, 'tag') else None
            if ht and ht.get('base'):
                mode += chunks_of(m.u32(ht['base'] + HLMT_RENDER_MODEL + 0xC))
        blk = HP._block_base(m, wt['base'] + WEAP_FIRST_PERSON)
        n = m.i32(wt['base'] + WEAP_FIRST_PERSON)
        for i in range(max(0, n)) if blk else []:
            mode += chunks_of(m.u32(blk + i * 0x20 + 0xC))      # First Person Model
    # Animations must be followed, not name-matched: a variant shares another weapon's
    # graph -- plasma_rifle_red animates from fp_plasma_rifle, sentinel_gun from
    # fp_sentinel_beam -- so counting jmad chunks under its own name reports zero and
    # looks broken when it is perfectly fine.
    jmad = 0
    if wt:
        blk = HP._block_base(m, wt['base'] + WEAP_FIRST_PERSON)
        n = m.i32(wt['base'] + WEAP_FIRST_PERSON)
        for i in range(max(0, n)) if blk else []:
            aid = m.u32(blk + i * 0x20 + 0x10 + 0xC)     # First Person Animations
            if aid == 0xFFFFFFFF:
                continue
            jmad += len(owned.get(aid & 0xFFFF, []))
    return mode, jmad


def player_weapons(m):
    """Every weapon in the map a player can hold, by tag basename.

    Delegates to halo_patch so this tool and the enhancer's offer pool cannot drift
    apart on what "this level supports" means -- the enhancer can be told to build an
    ODST level's weapon pool from the prepared map, and it has to be the same answer.
    """
    return HP.odst_player_weapons(m)


def ek_weapon_universe():
    """Player-weapon basenames the Editing Kit can supply, for reporting what a level
    is missing. `objects\\weapons\\<class>\\<name>\\<name>.weapon`."""
    root = os.path.join(EK.EK, 'tags', 'objects', 'weapons')
    found = set()
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if f.lower().endswith('.weapon') and f[:-7].lower() == os.path.basename(dirpath).lower():
                found.add(f[:-7])
    return sorted(found)


def ek_equipment_universe():
    """Deployable-equipment pickups the Editing Kit can supply.

    `objects\\equipment\\<name>_equipment\\<name>_equipment.equipment` is the PICKUP --
    the thing that gets placed and collected -- while `objects\\equipment\\<name>\\<name>`
    is the deployed object it turns into. The pickup is what a level needs in order to
    offer the piece, so that is what is reported. Multiplayer and special variants
    (_mp, _hc, _permanent) are left out.
    """
    root = os.path.join(EK.EK, 'tags', 'objects', 'equipment')
    found = set()
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            if not f.lower().endswith('.equipment'):
                continue
            stem = f[:-10]
            if not stem.lower().endswith('_equipment'):
                continue
            if stem.lower().endswith(('_mp', '_hc', '_permanent')):
                continue
            found.add(stem)
    return sorted(found)


def equipment_report(m, zone_base):
    """Per deployable-equipment piece: is it here, does it have geometry, is it
    resident, is it in the equipment palette. Mirrors the weapon table so a Guerilla
    session can fix weapons and equipment in one pass.
    """
    owned = Z.chunks_by_tag(m, zone_base)
    g = [e for lab, e in Z.zonesets(m, zone_base) if lab.startswith('GLOBAL')][0]
    pool = Z._pool(m, g, Z.ZS_REQUIRED_TAG_POOL)
    lay = HP._MAP_EQUIPMENT[GAME]
    scnr = HP._scnr_base(m)
    poff, pes = lay['palette']
    pc, pbase = max(0, m.i32(scnr + poff)), HP._block_base(m, scnr + poff)
    pal = {str(HP._tag_name_by_id(m, m.u32(pbase + i * pes + lay['pal_id_at'])) or '')
           .rsplit('\\', 1)[-1].lower() for i in range(pc)}
    here = {str(t['name']).rsplit('\\', 1)[-1].lower(): t for t in m.tags
            if t.get('class') == 'eqip' and t.get('name')}

    print('    %-24s %-9s %-9s %s' % ('equipment', 'geometry', 'resident', 'palette'))
    absent, ok = [], True
    for name in ek_equipment_universe():
        t = here.get(name.lower())
        if t is None:
            absent.append(name)
            continue
        stem = name[:-len('_equipment')]
        chunks = sum(len(owned.get(x['index'], [])) for x in m.tags
                     if x['class'] == 'mode' and stem.lower() in (x.get('name') or '').lower())
        res = Z._has(pool, t['index'])
        good = bool(chunks and res)
        ok &= good
        print('    %-24s %-9s %-9s %-8s %s'
              % (name, 'm%d' % chunks, 'yes' if res else 'NO',
                 'yes' if name.lower() in pal else 'no', '' if good else '<-- check'))
    if absent:
        print('    MISSING from this map: %s' % ', '.join(absent))
        print('    -- a run that offers one of those has nothing to place, so the '
              'level is not finished')
    # Absent equipment counts against the level. It used to be reported and ignored,
    # which let sc150 pass as "ready" while four pieces the enhancer offers could never
    # appear on it.
    return (ok and not absent), absent


def present(m, zone_base):
    """Player weapons in this map, split by whether they actually have geometry."""
    ok, missing = [], []
    for w in player_weapons(m):
        mode, jmad = geometry(m, zone_base, w)
        (ok if (mode and jmad) else missing).append(w)
    return ok, missing


def magnification(m, base_weap):
    return struct.unpack_from('<h', m.data, base_weap + WEAP_MAGNIFICATION)[0]


def _icon_sprites(m, chud_base):
    """(weapon-icon sprite indices, count of dead bitmap refs) for one chud."""
    spr, dead = [], 0
    for w in _chud_block(m, chud_base, CHUD_WIDGETS):
        for b in _chud_block(m, w, CHUD_BITMAPS):
            rid = m.u32(b + 0x40 + 0xC)
            t = m.tag(rid & 0xFFFF) if rid != 0xFFFFFFFF else None
            if not t or not t.get('name'):
                dead += 1
            elif str(t['name']).rsplit('\\', 1)[-1] == 'weapon_scematics':
                spr.append(m.data[b + 0x50])
    return sorted(set(spr)), dead


CHUD_PLACEMENT = (0x14, 0x1C)
_ANCHOR_TOP_RIGHT = 1


def _widget_signature(m, w):
    """What a widget draws, as (bitmap, sprite) pairs — its identity across games.

    The `_h3` suffix is dropped so an imported sheet still matches its ODST twin: the
    sprite INDICES are the same for these weapons, it is the artwork that differs.
    """
    sig = []
    for b in _chud_block(m, w, CHUD_BITMAPS):
        rid = m.u32(b + 0x40 + 0xC)
        t = m.tag(rid & 0xFFFF) if rid != 0xFFFFFFFF else None
        nm = str(t['name']).rsplit('\\', 1)[-1] if t and t.get('name') else 'NULL'
        sig.append((nm[:-3] if nm.endswith('_h3') else nm, m.data[b + 0x50]))
    return tuple(sorted(sig))


def align_placement(m, dst, src):
    """Move an imported Halo 3 HUD into ODST's corner. Returns placements rewritten.

    Halo 3 anchors the weapon readout TOP RIGHT and ODST anchors it BOTTOM RIGHT, so an
    imported chud draws the right icon and the right ammo meter in the wrong corner.
    Placement is a plain field, so this is fixable on the built map -- no rebuild.

    Only TOP RIGHT widgets are moved, matched to the ODST widget drawing the same
    thing. H3 also carries a mirrored TOP LEFT copy of the ammo group for splitscreen,
    which shares its signature; anchoring on the corner ODST does not use for this HUD
    keeps that duplicate out of it instead of stacking two readouts in one corner.
    """
    srcmap = {}
    for w in _chud_block(m, src['base'], CHUD_WIDGETS):
        srcmap.setdefault(_widget_signature(m, w), w)
    moved = 0
    for w in _chud_block(m, dst['base'], CHUD_WIDGETS):
        dpl = _chud_block(m, w, CHUD_PLACEMENT)
        if not dpl or struct.unpack_from('<h', m.data, dpl[0])[0] != _ANCHOR_TOP_RIGHT:
            continue
        s = srcmap.get(_widget_signature(m, w))
        if s is None:
            continue
        spl = _chud_block(m, s, CHUD_PLACEMENT)
        for i in range(min(len(dpl), len(spl))):
            m.data[dpl[i]:dpl[i] + CHUD_PLACEMENT[1]] = \
                m.data[spl[i]:spl[i] + CHUD_PLACEMENT[1]]
            moved += 1
    return moved


def align_sprites(m, dst, src):
    """Fix sprite indices on the bitmaps that were NOT imported. Returns fixes made.

    Repointing a chud at imported `_h3` sheets fixes the icon and the ammo meter, but
    every OTHER bitmap it draws still resolves to ODST's sheet while carrying HALO 3's
    index -- and those sheets are ordered differently, so the sprite is wrong or blank.
    It cost the SMG its crosshair: H3's chud asks ui\\chud\\hud_reticles for sprite 3,
    where ODST's SMG reticle is sprite 22. The magnum only escaped because both games
    happen to put its reticles at 14 and 24.

    Indices are taken from the ODST counterpart, matched by ordinal position among the
    widgets drawing that same bitmap, so a HUD using several sprites of one sheet keeps
    them in order rather than collapsing to one value.
    """
    def occurrences(chud):
        out = {}
        for w in _chud_block(m, chud['base'], CHUD_WIDGETS):
            for b in _chud_block(m, w, CHUD_BITMAPS):
                rid = m.u32(b + 0x40 + 0xC)
                t = m.tag(rid & 0xFFFF) if rid != 0xFFFFFFFF else None
                if t and t.get('name'):
                    out.setdefault(str(t['name']).rsplit('\\', 1)[-1], []).append(b)
        return out

    d, s = occurrences(dst), occurrences(src)
    fixed = 0
    for name, dsts in d.items():
        if name.endswith('_h3'):
            continue                      # imported art: H3's own indices are correct
        srcs = s.get(name)
        for i, b in enumerate(dsts):
            if not srcs or i >= len(srcs):
                break
            want = m.data[srcs[i] + 0x50]
            if m.data[b + 0x50] != want:
                struct.pack_into('<B', m.data, b + 0x50, want)
                fixed += 1
    return fixed


def _uses_imported_art(m, chud):
    """True if this chud draws from a bitmap imported from Halo 3 (a `_h3` tag).

    Those exist only because someone deliberately repointed the kit's chud at H3's
    sprite sheets, so the tag is already authored correctly and must be left alone.
    """
    for w in _chud_block(m, chud['base'], CHUD_WIDGETS):
        for b in _chud_block(m, w, CHUD_BITMAPS):
            rid = m.u32(b + 0x40 + 0xC)
            t = m.tag(rid & 0xFFFF) if rid != 0xFFFFFFFF else None
            if t and t.get('name') and str(t['name']).rsplit('\\', 1)[-1].endswith('_h3'):
                return True
    return False


def _chud_cloned_from(m, dst, src):
    """True if `dst` already carries `src`'s widgets, so a rerun does not clone again.

    Each clone allocates fresh partition slack; re-running the preparation would leak a
    copy every time. The tell is the icon: the imported H3 tag points at a sprite index
    from H3's ordering of weapon_scematics and carries dead bitmap refs, neither of
    which survives a clone.
    """
    d_spr, d_dead = _icon_sprites(m, dst['base'])
    s_spr, _ = _icon_sprites(m, src['base'])
    if d_dead or d_spr != s_spr:
        return False
    # An earlier clone shared the source's State Data blocks. Those must be re-cloned,
    # or unzoom_states would write straight into the source weapon's HUD -- so a clone
    # only counts as done once its states are its own.
    dws, sws = (_chud_block(m, dst['base'], CHUD_WIDGETS),
                _chud_block(m, src['base'], CHUD_WIDGETS))
    soff = CHUD_STATES[0]
    for dw, sw in zip(dws, sws):
        if m.i32(dw + soff) and m.u32(dw + soff + 4) == m.u32(sw + soff + 4):
            return False
    return True


def clone_chud(m, dst, src):
    """Replace `dst`'s widgets with a private copy of `src`'s. Returns widgets copied.

    Importing Halo 3's ui\\chud\\magnum and \\smg gets the tag in, but not a correct
    HUD: the weapon icon is a SPRITE INDEX into ui\\chud\\bitmaps\\weapon_scematics, and
    the two games order that sheet differently (ODST 27 sprites, H3 26). H3's SMG points
    at sprite 12, which is not the SMG in ODST's sheet, so the icon does not render; the
    ammo readout is H3's layout rather than ODST's as well.

    ODST has no plain magnum or SMG sprite to point at -- it cut both weapons -- so the
    only ODST-correct source for the icon AND the ammo is the counterpart HUD. Cloning
    it into our own tag gets both right, and because the clone is private the scope can
    then be stripped from it, which is the one thing the counterpart gets wrong.

    The arrays AND every State Data block are allocated fresh, because unzoom_states
    rewrites states and a shared block would rewrite the SOURCE weapon's HUD -- an
    early version did exactly that and took the zoomed reticle off the real auto magnum
    and silenced SMG. Placement/Animation/Render stay shared: nothing ever writes them,
    and H3 addresses another tag's data through the partition table just as happily.
    """
    woff, wesz = CHUD_WIDGETS
    ws = _chud_block(m, src['base'], CHUD_WIDGETS)
    if not ws:
        return 0

    def states_size(c):
        return len(_chud_block(m, c, CHUD_STATES)) * CHUD_STATES[1]

    sizes = [len(ws) * wesz]
    for w in ws:
        kids = _chud_block(m, w, CHUD_BITMAPS) + _chud_block(m, w, CHUD_TEXTS)
        sizes += [len(_chud_block(m, w, CHUD_BITMAPS)) * CHUD_BITMAPS[1],
                  len(_chud_block(m, w, CHUD_TEXTS)) * CHUD_TEXTS[1],
                  states_size(w)] + [states_size(k) for k in kids]
    offs = HP._h3_reserve(m, [s for s in sizes if s])
    if offs is None:
        return 0
    it = iter(offs)

    def own_states(dst_c, src_c):
        """Give the copy at dst_c its own copy of src_c's State Data."""
        sts = _chud_block(m, src_c, CHUD_STATES)
        soff, sesz = CHUD_STATES
        if not sts:
            struct.pack_into('<iI', m.data, dst_c + soff, 0, 0)
            return
        arr = next(it)
        for j, s in enumerate(sts):
            m.data[arr + j * sesz:arr + (j + 1) * sesz] = m.data[s:s + sesz]
        struct.pack_into('<iI', m.data, dst_c + soff, len(sts), m.off2data(arr))

    warr = next(it)
    for i, w in enumerate(ws):
        e = warr + i * wesz
        m.data[e:e + wesz] = m.data[w:w + wesz]
        copied_kids = []
        for blk, kids in ((CHUD_BITMAPS, _chud_block(m, w, CHUD_BITMAPS)),
                          (CHUD_TEXTS, _chud_block(m, w, CHUD_TEXTS))):
            boff, besz = blk
            if not kids:
                struct.pack_into('<iI', m.data, e + boff, 0, 0)
                continue
            arr = next(it)
            for j, k in enumerate(kids):
                m.data[arr + j * besz:arr + (j + 1) * besz] = m.data[k:k + besz]
            struct.pack_into('<iI', m.data, e + boff, len(kids), m.off2data(arr))
            copied_kids += [(arr + j * besz, k) for j, k in enumerate(kids)]
        own_states(e, w)
        for dst_k, src_k in copied_kids:
            own_states(dst_k, src_k)
    struct.pack_into('<iI', m.data, dst['base'] + woff, len(ws), m.off2data(warr))
    return len(ws)


def unzoom_states(m, chud_tag):
    """Stop a scopeless weapon's HUD rendering anything in a ZOOM state.

    Removing the scope widgets is not the whole story: the reticle widget carries
    "Unit Zoom State" = Unzoomed|Zoom Lvl 1, so it is also drawn zoomed, and it is the
    scoped reticle that comes up. The counterpart weapon can zoom, so this is right for
    it; ours cannot, and the engine still enters the zoom state on the input -- you get
    the scoped crosshair with no magnification behind it.

    Only states that ALREADY render unzoomed are narrowed. A state of 0 means "no
    constraint" and must stay 0: clearing bits on a zoom-only state would turn it into
    render-always, which is the opposite of what is wanted (those widgets are removed by
    strip_scope instead). Dedicated chuds only -- a stock one is shared.
    """
    changed = 0

    def narrow(container):
        nonlocal changed
        for sd in _chud_block(m, container, CHUD_STATES):
            z = m.u32(sd + CHUD_ZOOM_AT) & 0xFFFF
            if (z & _UNZOOMED) and (z & _ZOOM_LEVELS):
                struct.pack_into('<H', m.data, sd + CHUD_ZOOM_AT, z & ~_ZOOM_LEVELS)
                changed += 1

    for w in _chud_block(m, chud_tag['base'], CHUD_WIDGETS):
        narrow(w)
        for blk in (CHUD_BITMAPS, CHUD_TEXTS):
            for k in _chud_block(m, w, blk):
                narrow(k)
    return changed


def _strip_dedicated(m, chuds, weapon, pick, want_mag):
    """Drop the scope from a chud DEDICATED to this weapon, when it has no zoom.

    Runs whether or not the HUD reference had to be repointed, because a map built with
    the weapon already pointing at its own chud never takes the repoint path. Only ever
    fires when the chud is named for the weapon, so no shared HUD is ever touched.
    Returns a note for the log line.
    """
    # Only the weapons ODST has no HUD of its own for. Every other weapon's chud is
    # named after it too, and those are its real vanilla HUD -- not ours to rewrite.
    if weapon not in HUD_PREFERRED or not pick or pick.lower() != weapon.lower():
        return ''
    ct = chuds.get(pick.lower())
    if not ct:
        return ''
    note = ''
    # Rebase the dedicated tag on ODST's own HUD first: the imported H3 one carries an
    # icon sprite index into a differently-ordered sheet and H3's ammo layout.
    #
    # ...unless the kit's chud has been repointed at imported H3 ART (see the
    # ballistic_meters_h3 / weapon_scematics_h3 recipe). Then H3's own sprite indices
    # are the CORRECT ones -- that is the whole point of the import -- and cloning ODST's
    # widgets over them would throw the meters away again.
    src = chuds.get((HUD_PREFERRED.get(weapon) or '').lower())
    if _uses_imported_art(m, ct):
        note += '  [H3 art: kept, not cloned]'
        if src:
            n = align_placement(m, ct, src)
            note += '  [moved %d placement(s) to ODST\'s corner]' % n if n else ''
            k = align_sprites(m, ct, src)
            note += '  [remapped %d sprite(s) to ODST\'s sheets]' % k if k else ''
        src = None
    if src and src['base'] != ct['base'] and not _chud_cloned_from(m, ct, src):
        n = clone_chud(m, ct, src)
        note += '  [cloned %d widget(s) from %s]' % (
            n, str(src['name']).rsplit('\\', 1)[-1]) if n else '  [clone FAILED: no slack]'
    if want_mag > 0:
        return note
    gone = strip_scope(m, ct)
    note += '  [stripped %d scope widget(s)]' % gone if gone else '  [no scope]'
    flat = unzoom_states(m, ct)
    if flat:
        note += '  [unzoomed %d state(s)]' % flat
    return note


def fix_huds(m, weapons, overrides=None):
    """Give a weapon with a NULL HUD Interface one borrowed from another weapon.

    ODST ships no `ui\\chud\\magnum` and no `ui\\chud\\smg` and the Editing Kit has no
    tag to build one from, so a restored magnum or SMG has no ammo counter or reticle
    and EVERY donor is some other weapon's HUD. The only choice is which way it is
    wrong:

      * their ODST counterpart (automag / smg_silenced) gets the weapon's own icon and
        ammo readout right -- the two things on screen at all times -- and only
        advertises a scope. That scope can never actually engage: zoom comes from the
        weapon's own magnification levels, of which these have none.
      * a magnification-matched donor tells the truth about scoping but shows another
        weapon's icon and ammo style, which is what put an ASSAULT RIFLE readout on
        the magnum.

    The counterpart wins, since the icon and ammo are what the player reads all game.
    `--hud NAME=CHUD` still overrides per weapon for anyone who prefers the other way.
    """
    overrides = overrides or {}
    chuds = {str(t['name']).rsplit('\\', 1)[-1].lower(): t for t in m.tags
             if t.get('class') == 'chdt' and t.get('name')}
    done = []
    for w in weapons:
        wt = _weap(m, w)
        if not wt:
            continue
        want_mag = magnification(m, wt['base'])
        # A chud named after the weapon itself wins over every fallback: that is the
        # dedicated HUD (see the ui\chud\magnum recipe in the module docstring), and it
        # gets its scope stripped below so it is honest as well as correctly labelled.
        pick = (overrides.get(w) or (w if w.lower() in chuds else None)
                or HUD_PREFERRED.get(w))
        cur = m.u32(wt['base'] + WEAP_HUD + 0xC)
        if cur != 0xFFFFFFFF:
            # Already has a HUD. Only ever REPLACE it when this weapon has a named
            # preference and is not already on it -- an earlier pass gave the magnum
            # ui\chud\assault_rifle. Without this guard a weapon carrying its own
            # correct vanilla HUD would be reassigned to a matched donor.
            cur_short = str(HP._tag_name_by_id(m, cur) or '').rsplit('\\', 1)[-1]
            if not pick or cur_short.lower() == pick.lower():
                # Nothing to repoint -- but a DEDICATED chud still has to be rebased on
                # ODST's own HUD and checked for a scope. A map built with magnum.weapon
                # already pointing at ui\chud\magnum arrives here on the first pass, and
                # returning early would leave H3's icon and ammo in place for good.
                note = _strip_dedicated(m, chuds, w, pick, want_mag)
                if note:
                    print('    HUD  %-16s ui\\chud\\%s%s' % (w, pick, note))
                    done.append(w)
                continue
            print('    HUD  %-16s had %s, replacing' % (w, cur_short))
        if not pick:
            for cand in HUD_DONORS:
                ct = chuds.get(cand)
                dt = _weap(m, cand)
                if not ct:
                    continue
                # carbine's chud is named for a weapon called covenant_carbine
                if dt is None and cand == 'carbine':
                    dt = _weap(m, 'covenant_carbine')
                if dt is None or magnification(m, dt['base']) != want_mag:
                    continue
                pick = cand
                break
        ct = chuds.get((pick or '').lower())
        if not ct:
            print('    !! no HUD donor with %d magnification level(s) for %s'
                  % (want_mag, w))
            continue
        datum = HP._h3_tag_datum(m, 'chdt', str(ct['name']))
        struct.pack_into('<I', m.data, wt['base'] + WEAP_HUD + 0xC, datum)
        note = _strip_dedicated(m, chuds, w, pick, want_mag)
        print('    HUD  %-16s -> ui\\chud\\%s   (weapon has %d magnification level(s))%s'
              % (w, pick, want_mag, note))
        done.append(w)
    return done


# Squads 0x3B8 elem 0x6C; each squad holds Designer Cells 0x54 and Templated Cells
# 0x60, both 0x84 elements. A cell's Initial Weapon / Initial Secondary are one-entry
# tagblocks holding an int16 palette INDEX at +0xC -- the SAME Weapon Palette the
# placements index.
_SQUADS = (0x3B8, 0x6C)
_CELL_BLOCKS = ((0x54, 0x84), (0x60, 0x84))
_CELL_WEAPON_FIELDS = (0x20, 0x2C)
_CELL_IDX_AT = 0xC


def palette_in_use(m):
    """Palette indices something already depends on: placements AND AI loadouts.

    Repurposing a slot an enemy squad references would silently rearm the enemies --
    the squad cells index this same palette, so "no placement uses it" is not enough
    to call a slot free.
    """
    lay = HP._MAP_WEAPONS[GAME]
    scnr = HP._scnr_base(m)
    used = set()
    woff, wes = lay['weapons']
    wn, wbase = m.i32(scnr + woff), HP._block_base(m, scnr + woff)
    for i in range(max(0, wn)) if wbase else []:
        used.add(struct.unpack_from('<h', m.data, wbase + i * wes)[0])
    soff, ses = _SQUADS
    sn, sbase = m.i32(scnr + soff), HP._block_base(m, scnr + soff)
    for i in range(max(0, sn)) if sbase else []:
        se = sbase + i * ses
        for coff, ces in _CELL_BLOCKS:
            cn, cbase = m.i32(se + coff), HP._block_base(m, se + coff)
            for c in range(max(0, cn)) if cbase else []:
                ce = cbase + c * ces
                for foff in _CELL_WEAPON_FIELDS:
                    fn, fbase = m.i32(ce + foff), HP._block_base(m, ce + foff)
                    for k in range(max(0, fn)) if fbase else []:
                        used.add(struct.unpack_from(
                            '<h', m.data, fbase + k * 0x10 + _CELL_IDX_AT)[0])
    used.discard(-1)
    return used


def grow_palette(m, datums):
    """Relocate the Weapon Palette into partition slack and append entries.

    Stealing "unused" slots cannot work: sc150 has 17 slots against 23 player weapons,
    so every steal costs another weapon its place. Growing is the only way to have them
    all, and H3 stores tagblock pointers as realVA>>2 through the partition table, so a
    grown block has to move into an existing zero run rather than extend in place --
    the same dance _append_equipment_palette does for equipment.

    Returns {datum: new index}, or None if there is no run big enough.
    """
    lay = HP._MAP_WEAPONS[GAME]
    scnr = HP._scnr_base(m)
    poff, pes = lay['palette']
    pc, pbase = max(0, m.i32(scnr + poff)), HP._block_base(m, scnr + poff)
    if not pbase or not datums:
        return {}
    got = HP._h3_reserve(m, [(pc + len(datums)) * pes])
    if got is None:
        return None
    dest = got[0]
    m.data[dest:dest + pc * pes] = m.data[pbase:pbase + pc * pes]
    tmpl = bytes(m.data[pbase:pbase + pes])          # a weap tagRef, for the group id
    out = {}
    for j, datum in enumerate(datums):
        off = dest + (pc + j) * pes
        m.data[off:off + pes] = tmpl
        struct.pack_into('<I', m.data, off + lay['pal_id_at'], datum)
        out[datum] = pc + j
    struct.pack_into('<i', m.data, scnr + poff, pc + len(datums))
    struct.pack_into('<I', m.data, scnr + poff + 4, m.off2data(dest))
    return out


def make_placeable(m, weapons):
    """Give every named weapon a Weapon Palette entry, growing the block to fit.

    A starting profile references a weapon by tagRef, but a PLACEMENT indexes the
    palette -- so a weapon missing from it can be put in the player's hands and never
    left on the ground. The palette is also what AI squad cells index, which is why
    slots are never repurposed here: an apparently free slot may be what an enemy
    carries, and 17 slots cannot hold 23 weapons anyway.
    """
    lay = HP._MAP_WEAPONS[GAME]
    scnr = HP._scnr_base(m)
    poff, pes = lay['palette']
    pc, pbase = max(0, m.i32(scnr + poff)), HP._block_base(m, scnr + poff)
    have = {str(HP._tag_name_by_id(m, m.u32(pbase + i * pes + 0xC)) or '')
            .rsplit('\\', 1)[-1].lower() for i in range(pc)}
    want, datums = [], []
    for w in weapons:
        if w.lower() in have:
            continue
        wt = _weap(m, w)
        if not wt:
            continue
        d = HP._h3_tag_datum(m, 'weap', str(wt['name']))
        if d is not None:
            want.append(w)
            datums.append(d)
    if not want:
        print('    palette: all %d weapon(s) already present' % len(weapons))
        return []
    added = grow_palette(m, datums)
    if added is None:
        print('    !! no partition slack to grow the palette; %d weapon(s) stay '
              'grant-only: %s' % (len(want), ', '.join(want)))
        return []
    print('    palette: grew %d -> %d, added %s'
          % (pc, pc + len(want), ', '.join(want)))
    return want


def report(m, zone_base, weapons):
    """The table to read before shipping a map."""
    g = [e for lab, e in Z.zonesets(m, zone_base) if lab.startswith('GLOBAL')][0]
    pool = Z._pool(m, g, Z.ZS_REQUIRED_TAG_POOL)
    lay = HP._MAP_WEAPONS[GAME]
    scnr = HP._scnr_base(m)
    poff, pes = lay['palette']
    pc, pbase = max(0, m.i32(scnr + poff)), HP._block_base(m, scnr + poff)
    pal = {str(HP._tag_name_by_id(m, m.u32(pbase + i * pes + 0xC)) or '')
           .rsplit('\\', 1)[-1].lower() for i in range(pc)}
    print('    %-16s %-9s %-9s %-16s %-8s %s'
          % ('weapon', 'geometry', 'resident', 'HUD', 'palette', 'zoom'))
    allgood = True
    for w in weapons:
        wt = _weap(m, w)
        if not wt:
            print('    %-16s ABSENT' % w)
            allgood = False
            continue
        mode, jmad = geometry(m, zone_base, w)
        res = Z._has(pool, wt['index'])
        hud_id = m.u32(wt['base'] + WEAP_HUD + 0xC)
        hud = HP._tag_name_by_id(m, hud_id) if hud_id != 0xFFFFFFFF else None
        mag = magnification(m, wt['base'])
        # A HUD borrowed from a weapon that scopes differently is the misleading case
        # -- EXCEPT where it is the deliberate pick (see HUD_PREFERRED). Both current
        # picks match magnification anyway, so this only matters for a --hud override.
        donor = _weap(m, str(hud).rsplit('\\', 1)[-1]) if hud else None
        if donor is None and hud and str(hud).endswith('carbine'):
            donor = _weap(m, 'covenant_carbine')
        chosen = HUD_PREFERRED.get(w)
        deliberate = bool(chosen and hud
                          and str(hud).rsplit('\\', 1)[-1].lower() == chosen.lower())
        mismatch = bool(donor and magnification(m, donor['base']) != mag) and not deliberate
        good = bool(mode and jmad and res and hud) and not mismatch
        allgood &= good
        print('    %-16s %-9s %-9s %-16s %-8s %dx  %s'
              % (w, 'm%d/a%d' % (mode, jmad), 'yes' if res else 'NO',
                 str(hud).rsplit('\\', 1)[-1] if hud else 'NULL',
                 'yes' if w.lower() in pal else 'no', mag,
                 '' if good else ('<-- HUD scopes differently' if mismatch else '<-- check')))
    return allgood


def prepare(name, do_build=True, placeable=(), verify_only=False,
            hud_overrides=None):
    path = os.path.join(EK.GAME, name + '.map')
    if not verify_only and do_build:
        print('  building %s (this takes ~4 minutes and is quiet for long '
              'stretches)' % name)
        if not EK.build(name):
            print('  !! build failed; leaving %s alone' % name)
            return False
        # The LIVE map only. The baseline is published at the end, from the prepared map:
        # published here it was the raw kit build, and a stop further down left that
        # unprepared build as the baseline every later patch starts from, with no copy
        # of the earlier one (review R4a FA7). The kit's build output is kept until then
        # (EK.prune below).
        EK.install(name, baseline=False)

    m = HP.open_map(path, GAME)
    zb = Z._zone_tag(m)['base']
    ok, missing = present(m, zb)
    print('  player weapons in this map: %d with geometry, %d without'
          % (len(ok), len(missing)))
    for w in missing:
        print('    !! %s has NO geometry -- its scenario profile is missing, so it '
              'would black-screen if marked resident' % w)
    absent = [w for w in ek_weapon_universe()
              if w not in ok and w not in missing and not _weap(m, w)]
    if absent:
        print('  not in this map at all (add a starting profile in Guerilla to restore '
              'any you want): %s' % ', '.join(absent))
    # the multiplayer objects this run leaves out of every step (and of the verdict)
    skip = left_out_of(placeable)
    kept = [w for w in ok if w.lower() not in skip]
    if verify_only:
        w_ok = report(m, zb, [w for w in ok + missing if w.lower() not in skip])
        eq_ok, _absent = equipment_report(m, zb)
        return w_ok and eq_ok and not missing

    # What is prepared here is copied over the baseline below. With --skip-build that is
    # the installed map AS IT IS: one the enhancer has patched, or one a tool grew a block
    # in, would take that into every later patch.
    import map_overlap_check as OV
    why = OV.baseline_objections(path, GAME)
    if why and not OV.allowed():
        print('  !! NOT prepared: the installed %s.map is not a map as the kit builds it, '
              'and it would become the baseline' % name)
        OV.explain(why)
        print('  Run this without --skip-build (it installs the kit build first).')
        return False

    # Residency: every palette weapon, plus the restored ones (which are not in the
    # palette). --only-resolved is what keeps a tag with a dead chunk out of the pool.
    lay = HP._MAP_WEAPONS[GAME]
    scnr = HP._scnr_base(m)
    poff, pes = lay['palette']
    pc, pbase = max(0, m.i32(scnr + poff)), HP._block_base(m, scnr + poff)
    wanted = [str(HP._tag_name_by_id(m, m.u32(pbase + i * pes + 0xC)) or '')
              .rsplit('\\', 1)[-1] for i in range(pc)]
    # (both parts without the objects left out: the map's own palette may name them too)
    wanted = [w for w in wanted if w and w.lower() not in skip] + kept
    added = 0
    for w in wanted:
        r = Z.load_always(m, zb, w, only_resolved=True)
        added += r.get('tags_added', 0) if r.get('ok') else 0
    # Equipment is refused by object_new for exactly the same reason weapons were:
    # only the grenades ship resident, so a prepared map would place grenades and
    # nothing else. Every eqip tag whose model has geometry gets the same treatment.
    owned = Z.chunks_by_tag(m, zb)
    eqip = []
    for t in m.tags:
        if t.get('class') != 'eqip' or not t.get('name'):
            continue
        base = str(t['name']).rsplit('\\', 1)[-1]
        stem = base[:-10] if base.endswith('_equipment') else base
        models = [x for x in m.tags if x['class'] == 'mode'
                  and stem.lower() in (x.get('name') or '').lower()]
        if any(owned.get(x['index']) for x in models):
            eqip.append(base)
    for e in sorted(set(eqip)):
        r = Z.load_always(m, zb, e, only_resolved=True, cls='eqip')
        added += r.get('tags_added', 0) if r.get('ok') else 0
    print('    residency: %d weapon(s), %d equipment, %d tag bit(s) added'
          % (len(wanted), len(set(eqip)), added))

    fix_huds(m, kept, hud_overrides)
    # Every weapon should be placeable, not just grantable: a starting profile
    # uses a tagRef but a placement indexes the palette, so a weapon missing from
    # it can be handed to the player but never left on the ground.
    left_out = [w for w in ok if w.lower() in skip]
    make_placeable(m, [w for w in (placeable or kept) if w in kept])
    if left_out:
        print('    left out on purpose (no residency, no HUD, no palette slot): %s (name '
              'them with --placeable to add them)' % ', '.join(left_out))

    # Did any step ask the map for room (grow_palette, clone_chud)? Then the map now
    # holds a grown block, and the baseline below would carry it for good.
    regions, size = OV.grown(m)
    if regions and not OV.allowed():
        print('  !! NOT PREPARED: the preparation grew %d block(s) (%d bytes) at the end '
              'of a data partition, and the baseline would carry them' % (regions, size))
        OV.explain(['%d block(s), %d bytes, grown by this preparation' % (regions, size)])
        if do_build:
            # say what is true: the kit build was installed above
            print('  The live %s.map is the RAW kit build this run installed, without the '
                  'preparation. The baseline is untouched: %s' % (name, V.baseline_for(GAME, path)))
            print('  Prepare it again with --skip-build and without what asked for room.')
        else:
            print('  Nothing was written: neither the live map nor the baseline.')
        return False

    m.save(path)
    # The baseline must carry the same preparation, or the first patch rebuilds
    # without it. Resolved rather than assumed to be a sibling: the store moves.
    import shutil
    bak = V.baseline_for(GAME, path)
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    shutil.copy2(path, bak)
    print('    saved, and the baseline updated to match (%s)' % bak)
    if do_build:
        # now the map and the baseline both hold this build: the kit's output and the
        # redundant copies can go (EK.install left them, because it published nothing)
        EK.prune(name)

    m2 = HP.open_map(path, GAME)
    zb2 = Z._zone_tag(m2)['base']
    good = report(m2, zb2, kept)
    eq_ok, _eq_absent = equipment_report(m2, zb2)
    good = good and eq_ok
    print('  %s: %s' % (name, 'READY' if good and not missing else 'NEEDS ATTENTION'))
    return good and not missing


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('maps', nargs='*', help='map basenames, e.g. sc150')
    ap.add_argument('--all', action='store_true', help='every ODST level in halo.json')
    ap.add_argument('--skip-build', action='store_true',
                    help='the map is already built and installed')
    ap.add_argument('--verify-only', action='store_true', help='report, change nothing')
    ap.add_argument('--placeable', help='comma list to limit which weapons get a '
                                        'palette slot; default is every one that can')
    ap.add_argument('--hud', metavar='WEAPON=CHUD', action='append', default=[],
                    help='force a HUD donor instead of the magnification-matched pick')
    a = ap.parse_args(argv)
    names = V.maps_for(GAME) if a.all else a.maps
    if not names:
        ap.error('name at least one map, or pass --all')
    placeable = [w.strip() for w in a.placeable.split(',')] if a.placeable else []
    huds = dict(x.split('=', 1) for x in a.hud) if a.hud else {}
    results = {}
    for n in names:
        print('\n=== %s ===' % n)
        try:
            results[n] = prepare(n, not a.skip_build, placeable, a.verify_only,
                                 huds)
        except PermissionError as e:
            # Almost always MCC holding the map open -- it locks whichever level is
            # loaded, so this hits one map and lets the rest through, which reads as a
            # puzzling one-map failure rather than "the game is running".
            print('  !! %s' % e)
            print('  !! CLOSE MCC and run this map again — it locks the level it has '
                  'loaded, so nothing was written and the map is unchanged.')
            results[n] = False
        except Exception as e:
            print('  !! %s' % e)
            results[n] = False
    print('\nsummary')
    for n, good in results.items():
        print('  %-8s %s' % (n, 'ready' if good else 'needs attention'))
    return 0 if all(results.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
