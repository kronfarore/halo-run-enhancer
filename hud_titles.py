# hud_titles.py -- keep the player's HUD up through chapter/cinematic titles, by
# editing the COMPILED script tree in the map. No editing kit and no rebuild.
#
# h1/h2/h3_keep_hud.py do this by editing the kit's script SOURCE and rebuilding the
# cache, which is fine for a modder and useless as a run option: the Enhancer patches
# shipped .map files in place. This does the same job the way halo3_cutscene.py does
# its work -- statements in a block are a Next-linked sibling list, so repointing a
# statement's predecessor past it orphans the statement. Nothing is deleted, the
# expression count never changes, and the Script Strings blob is untouched.
#
# THE RECORD (0x18 bytes, all three third/fourth-gen games):
#     0x00 u16 salt    0x02 u16 opcode   0x04 u16 value type   0x06 u16 flags
#     0x08 u32 next    0x0C u32 string   0x10 u32 value
#
# A call is TWO records: the function NAME has value type 2 and its `next` chains the
# ARGUMENTS, while its parent is the GROUP whose `value & 0xFFFF` points at the name.
# The group is the statement, and the group is what has a predecessor and gets skipped.
#
# ONLY THE HIDING HALF OF EACH PAIR IS REMOVED. Both verbs are called in matched
# pairs and stranding the HUD off forever is the one way this edit can ruin a level:
#
#     chud_cinematic_fade 0 <t>      hides the HUD     removed
#     chud_cinematic_fade 1 <t>      restores it       kept
#     cinematic_show_letterbox true  bars on           removed
#     cinematic_show_letterbox false bars off          kept
#
# That is the rule h3_keep_hud settled on Halo 1's c40: dropping the fade alone keeps
# the HUD but leaves the bars, and dropping the letterbox with it removes the bars
# while the title still draws. The title verbs themselves are never touched, so
# chapter titles still appear.
#
# HALO 1 AND HALO 2 ARE ALREADY DONE, by a different route. h1_keep_hud.py and
# h2_keep_hud.py edit the editing kit's script SOURCES and the rebuilt map carries the
# edit; both are applied to every deployed map today. So this module skips those two
# games on purpose -- there is nothing left to fix there, and a patch-time edit would
# be a second, conflicting copy of the same change.
#
# For the record, since it was worth establishing and is easy to get wrong: Halo 2's
# scenario IS readable by this code's layout (Script Expressions 0x238, element 0x14 --
# the same record 4 bytes narrower). What stops a name-based search is that Halo 1 and
# Halo 2 store function names as OPCODES, not strings; their string blob holds only
# literals and script names. The Halo 2 opcodes are 0x0274 hud_cinematic_fade,
# 0x0230 cinematic_show_letterbox, 0x0232 cinematic_set_title, 0x0013 sleep, identical
# across all 13 maps. Halo 1 has no expression tagblock at all -- a Script Syntax Data
# blob at 0x474 instead (56-byte header, 20-byte nodes).

import struct

# game -> (Script Expressions tagblock offset, Script Strings dataRef offset).
# Measured, not assumed: each was confirmed by checking that the strings blob parses
# and contains the verbs below.
SCRIPT_BLOCKS = {
    'Halo 3':       (0x49C, 0x3D8),
    'Halo 3: ODST': (0x4DC, 0x418),
    'Halo Reach':   (0x504, 0x41C),
    'Halo 2':       (0x238, 0x1B0),
}

# HALO 2 stores function names as OPCODES (engine-wide, identical on all 13 maps), so
# the name node's string is meaningless; these give it its verb back. The record is the
# third-gen one 4 bytes narrower (no trailing pad), every field at the same offset.
H2_OPCODES = {0x0274: 'hud_cinematic_fade', 0x0230: 'cinematic_show_letterbox',
              0x0232: 'cinematic_set_title'}
# HALO 1 has no expression tagblock: the nodes live in the Script Syntax Data blob
# (dataRef at scnr+0x474, pointer at +0xC), a 56-byte header then 32767 nodes of 0x14
# -- the Halo 2 record exactly. Opcodes read off the compiled title beats on the
# deployed maps (sleep is 0x13): the beat is letterbox 1, show_hud 0, sleep 30,
# set_title, sleep 150, show_hud 1, letterbox 0.
H1_SYNTAX, H1_HEADER, H1_NODES = 0x474, 56, 32767
H1_OPCODES = {0x0198: 'show_hud', 0x0156: 'cinematic_show_letterbox',
              0x0157: 'cinematic_set_title', 0x0151: 'cinematic_start',
              0x0152: 'cinematic_stop', 0x0186: 'player_enable_input'}
H1_HIDERS = {'show_hud': lambda v: v == 0.0,
             'cinematic_show_letterbox': lambda v: v == 1.0}
# Halo 1 puts title beats INLINE in huge mission scripts that also hide the HUD for
# other reasons, so a hide counts only within this many statements of the title in
# the same chain, and never between a cinematic_start and its stop (9 titles sit in
# real cutscenes). h1_keep_hud.py's source rule, read off the tree.
H1_WINDOW = 4
H2_HIDERS = {'hud_cinematic_fade': lambda v: v == 0.0,
             'cinematic_show_letterbox': lambda v: v == 1.0}
EXPR_SIZE = 0x18
F_NEXT, F_STR, F_VALUE = 0x8, 0xC, 0x10
TERMINATOR = 0xFFFFFFFF
T_FUNCNAME = 2
T_BOOL, T_REAL, T_SHORT, T_LONG = 5, 6, 7, 8

# verb -> predicate on the first argument that means "this call HIDES the HUD"
HIDERS = {
    'chud_cinematic_fade': lambda v: v == 0.0,
    'cinematic_show_letterbox': lambda v: v == 1.0,
}


# THIRD-GENERATION SCOPE (Halo 3, ODST, Reach). A hide counts only inside a script that
# shows a title -- it calls cinematic_set_title, or it is named for a chapter or title
# (Reach's f_hud_chapter / cinematic_exit_into_title; Halo 3's chapter_start). Every
# other hide is cutscene machinery: cinematic_fade_to_black / snap_to_black /
# preparation, perspective_start, insertion_start, f_play_cinematic, the Gravemind HUD
# flicker. Removing those kept the HUD up INSIDE cutscenes -- Mombasa Streets' ending
# showed it, and Player 1 looked wrong on the summary screen (play session
# 2026-11-21). Measured on the baselines: h100 0 of 24 hides belong to a title (ODST's
# titles never hide the HUD), 040 / 010 0 of 12 (the rebuilt kit already dropped
# chapter_start's), Reach m10 2 of 10.
# game -> (Scripts block offset, element size, Root Expression offset, name kind)
SCRIPTS = {'Halo 3': (0x3EC, 0x34, 0x24, 'ascii'),
           'Halo 3: ODST': (0x42C, 0x34, 0x24, 'ascii'),
           'Halo Reach': (0x430, 0x18, 0x8, 'sid')}
TITLE_WORDS = ('chapter', 'title')


def _title_owned(t):
    """Expression indices reachable from a script that shows a title (see above)."""
    spec = SCRIPTS.get(t.game)
    m, scnr = t.m, getattr(t, 'scnr', None)
    if not spec or scnr is None:
        return set()
    off, es, ro, kind = spec
    n = max(0, m.i32(scnr + off))
    base = t.block_base(m, scnr + off) if n else None
    if not base:
        return set()
    sid_name = None
    if kind == 'sid':
        try:
            import player_armour as _pa
            sid_name = _pa.sid_name
        except Exception:
            sid_name = None
    out = set()
    for k in range(n):
        e = base + k * es
        if kind == 'ascii':
            name = bytes(m.data[e:e + 0x20]).split(b'\0')[0].decode('latin-1')
        else:
            try:
                name = (sid_name(m, t.game, m.u32(e)) if sid_name else '') or ''
            except Exception:
                name = ''
        body = _script_body(t, m.u32(e + ro))
        titled = any(w in name.lower() for w in TITLE_WORDS) or any(
            t.at(i)['vtype'] == T_FUNCNAME and t.at(i)['string'] == 'cinematic_set_title'
            for i in body)
        if titled:
            out |= body
    return out


def _script_body(t, root):
    """Every expression index a script reaches from its root datum."""
    body, stack = set(), ([root & 0xFFFF] if root != TERMINATOR else [])
    while stack:
        i = stack.pop()
        if i in body or not (0 <= i < t.n):
            continue
        body.add(i)
        r = t.at(i)
        if r['next'] != TERMINATOR:
            stack.append(r['next'] & 0xFFFF)
        if r['vtype'] != T_FUNCNAME and not t.primitive(i) and r['value'] != TERMINATOR:
            stack.append(r['value'] & 0xFFFF)
    return body


# HALO 4 HAD NO SCOPE (review R2c-U3, K1). Its scripts are not in the scenario (SCRIPTS has
# no row for it; do NOT add one -- _title_owned would answer an empty set for a tree
# without a scenario and every hide would be kept) but in the `hsdt` containers, so the
# rule above was never applied there: every chud_cinematic_fade 0, cinematic_show_letterbox
# 1 and screen_fade_out / _in play in every script tag counted as a title's hide. On Dawn
# that took the only HUD fade out of cinematic_enter_pre -- the script every cutscene of
# every mission enters through -- and four more cutscene hides, under a row that said
# "hide call(s) removed" for the titles. A script shows a title when it calls one of
# these two verbs: f_chapter_title and storyblurb_display call cinematic_set_title,
# f_hud_chapter calls chud_show_screen_chapter_title (the kit's script sources). By the
# VERBS, which are plain strings of the tag's own blob, not by the script's name.
H4_TITLE_VERBS = ('cinematic_set_title', 'chud_show_screen_chapter_title')


def _title_owned_container(t):
    """Halo 4: expression indices reachable from a script of this hsdt container that
    shows a title. Each Scripts element enters its body from its root datum (t.roots)."""
    out = set()
    for o in getattr(t, 'roots', ()):
        body = _script_body(t, t.m.u32(o))
        if any(t.at(i)['vtype'] == T_FUNCNAME and t.at(i)['string'] in H4_TITLE_VERBS
               for i in body):
            out |= body
    return out


# HALO 4 moved compiled scripts out of the scenario into `hsdt` tags (hs_script_data,
# described by the plain Halo4 plugin set, not Halo4MCC): Expressions at +0x48, String
# Constants dataRef at +0x54. There is one for the global script container and one per
# scenario and object script, so a title beat can live in either -- Dawn keeps its 8
# chud_cinematic_fade and 6 letterbox calls in globals\global_script_container and 2
# more letterbox calls in m10_crash_scenario. Its record is 0x1C and REARRANGED:
#     0x00 u16 salt    0x02 u16 opcode   0x04 u32 next    0x08 u32 value
#     0x0C u32 string  0x10 u32 value type                0x14 u16 flags ...
# The plugin labels the value bytes MSB-first, but it is a plain little-endian u32:
# read that way all 14 call groups on Dawn point at their function name (2 do BE).
H4_BLOCKS = (0x48, 0x54)
LAYOUTS = {
    'gen3': {'size': EXPR_SIZE, 'next': F_NEXT, 'str': F_STR, 'value': F_VALUE,
             'vtype': (0x4, '<H'), 'flags': 0x6},
    'h2':   {'size': 0x14, 'next': F_NEXT, 'str': F_STR, 'value': F_VALUE,
             'vtype': (0x4, '<H'), 'flags': 0x6},
    'h4':   {'size': 0x1C, 'next': 0x4, 'str': 0xC, 'value': 0x8,
             'vtype': (0x10, '<I'), 'flags': 0x14},
}
F_PRIMITIVE = 1          # expression flags bit 0: the record is a constant, not a call group


def is_group(t, p, i):
    """Is record `p` the statement group of the call whose name is record `i`? Its value
    must be i's whole datum -- index AND salt -- and it must not be a literal. A bare
    low-word match took a short / long / real constant whose low 16 bits happened to equal
    the name's index for the statement, and _skip then cut that constant out of an
    unrelated call while the real hide stayed (review U3 D3)."""
    r, n = t.at(p), t.at(i)
    if r is None or n is None or p == i:
        return False
    if (r['value'] & 0xFFFF) != i or (r['value'] >> 16) != n['salt']:
        return False
    return not t.primitive(p)


class Tree:
    """The compiled script tree of one scenario -- or, in Halo 4, of one hsdt tag
    (pass its base as `container`)."""

    def __init__(self, m, game, block_base, scnr_base, container=None):
        self.m = m
        self.game = str(game).strip()
        if self.game == 'Halo 1':
            self.lay, self.size, self.blob, self.roots = LAYOUTS['h2'], 0x14, b'', []
            ptr = m.u32(scnr_base + H1_SYNTAX + 0xC)
            size = max(0, m.i32(scnr_base + H1_SYNTAX))
            ok = ptr and size >= H1_HEADER + H1_NODES * 0x14
            self.base = ((ptr - m.magic) & 0xFFFFFFFF) + H1_HEADER if ok else None
            self.n = H1_NODES if ok else 0
            return
        if container is not None:
            eoff, soff = H4_BLOCKS
            owner, self.lay = container, LAYOUTS['h4']
        else:
            eoff, soff = SCRIPT_BLOCKS[self.game]
            owner = scnr_base
            self.scnr, self.block_base = scnr_base, block_base
            self.lay = LAYOUTS['h2' if self.game == 'Halo 2' else 'gen3']
        self.size = self.lay['size']
        self.n = max(0, m.i32(owner + eoff))
        self.base = block_base(m, owner + eoff)
        # Halo 2 needs no string blob (names are opcodes) and its map class has no
        # data2off, so it is not read there.
        self.blob = b''
        if self.game != 'Halo 2':
            ptr = m.u32(owner + soff + 0xC)
            sb = m.data2off(ptr) if ptr else None
            ss = max(0, m.i32(owner + soff))
            self.blob = bytes(m.data[sb:sb + ss]) if sb else b''
        # Halo 4: a script's FIRST statement is entered from its Scripts element (root
        # expression datum at +0xC of the 0x20 element, block at hsdt+0xC), not from any
        # expression. That is exactly where the chapter-title fade lives: Dawn's
        # f_hud_chapter opens with chud_cinematic_fade 0 and f_chapter_title with the
        # letterbox. The third-gen scenarios measured have no hide entered that way.
        self.roots = []
        if container is not None:
            ns = max(0, m.i32(owner + 0xC))
            rb = block_base(m, owner + 0xC) if ns else None
            self.roots = [rb + s * 0x20 + 0xC for s in range(ns)] if rb else []

    def entered(self, group):
        """Is statement `group` on a live chain -- reached from a sibling's `next`, or
        (Halo 4) from a script's root?"""
        for i in range(self.n):
            r = self.at(i)
            if r['next'] != TERMINATOR and (r['next'] & 0xFFFF) == group and i != group:
                return True
        return any(self.m.u32(o) != TERMINATOR and (self.m.u32(o) & 0xFFFF) == group
                   for o in self.roots)

    def ok(self):
        return bool(self.base) and self.n > 0 and (bool(self.blob) or self.game in ('Halo 1', 'Halo 2'))

    def string(self, off):
        if not (0 <= off < len(self.blob)):
            return None
        e = self.blob.find(b'\0', off)
        return self.blob[off:e if e >= 0 else len(self.blob)].decode('latin-1')

    def at(self, i):
        if not self.base or not (0 <= i < self.n):
            return None
        L = self.lay
        e = self.base + i * self.size
        d = self.m.data
        salt, opcode = struct.unpack_from('<HH', d, e)
        vtype = struct.unpack_from(L['vtype'][1], d, e + L['vtype'][0])[0]
        nxt = struct.unpack_from('<I', d, e + L['next'])[0]
        soff = struct.unpack_from('<I', d, e + L['str'])[0]
        val = struct.unpack_from('<I', d, e + L['value'])[0]
        if self.game == 'Halo 1' and salt == 0:
            # an unused slot of the fixed-size node pool: zeros would read as a live
            # node whose next is datum 0
            return dict(i=i, salt=0, opcode=0, vtype=0xFFFF, next=TERMINATOR,
                        string=None, value=TERMINATOR, child=0xFFFF)
        name = self.string(soff)
        if self.game in ('Halo 1', 'Halo 2') and vtype == T_FUNCNAME:
            name = (H1_OPCODES if self.game == 'Halo 1' else H2_OPCODES).get(opcode)
        return dict(i=i, salt=salt, opcode=opcode, vtype=vtype,
                    next=nxt, string=name, value=val,
                    child=val & 0xFFFF)

    def number(self, r):
        """The first argument as a float, whatever width it is stored in."""
        if r is None:
            return None
        t, v = r['vtype'], r['value']
        if t == T_BOOL:
            return 1.0 if (v & 0xFF) else 0.0
        if t == T_REAL:
            return struct.unpack('<f', struct.pack('<I', v))[0]
        if t == T_SHORT:
            return float(struct.unpack('<h', struct.pack('<H', v & 0xFFFF))[0])
        if t == T_LONG:
            return float(struct.unpack('<i', struct.pack('<I', v))[0])
        return None

    def primitive(self, i):
        """Expression flags bit 0 'Primitive': the record holds a constant."""
        fo = self.lay.get('flags')
        if fo is None or not self.base or not (0 <= i < self.n):
            return False
        return bool(struct.unpack_from('<H', self.m.data, self.base + i * self.size + fo)[0]
                    & F_PRIMITIVE)

    def set_next(self, i, datum):
        struct.pack_into('<I', self.m.data, self.base + i * self.size + self.lay['next'],
                         datum)

    def set_value(self, i, val):
        struct.pack_into('<I', self.m.data, self.base + i * self.size + self.lay['value'],
                         val)


# HALO 4 hides the HUD for a chapter title with a HUD ANIMATION, not a fade verb:
# f_chapter_title opens with  if(<param>, hud_play_global_animtion('screen_fade_out'))
# and, after the title, plays 'screen_fade_in'. Both are removed, as a pair -- playing
# the fade-in on a HUD that never faded out would blink it away and back. They do NOT
# occur only in f_chapter_title (Dawn's ins_cine and f_cryo_init play them around a
# cutscene): the title scope (_title_owned_container) decides, as for the fade verbs.
# Each call is the lone branch of an `if`, so the IF is the statement skipped (cutting
# the branch out would leave an if with no body).
HIDE_STRINGS = {'hud_play_global_animtion': ('screen_fade_out', 'screen_fade_in')}


def _lift_if(t, group, pred, child_of):
    """If `group` is the lone THEN branch of an `if`, the if statement; else `group`."""
    cond = pred.get(group)
    head = pred.get(cond) if cond is not None else None
    if head is None:
        return group
    h = t.at(head)
    if h['vtype'] != T_FUNCNAME or h['string'] != 'if' or t.at(group)['next'] != TERMINATOR:
        return group
    owners = [p for p in child_of.get(head, []) if is_group(t, p, head)]
    return owners[0] if owners else group


def _chain_head(i, pred):
    seen = set()
    while i is not None and i in pred and i not in seen:
        seen.add(i)
        i = pred[i]
    return i


def _title_chains(t, pred, child_of):
    """Heads of the statement chains that contain a cinematic_set_title call.

    Halo 2 only. Its title beats are short dormant scripts -- fade 0, letterbox on,
    sleep, set_title, sleep, fade 1, letterbox off -- all siblings in one block, and
    real cutscenes hide the HUD the same way with no title among them. h2_keep_hud.py
    scoped its source edit to exactly these scripts; this is the same scope read off
    the compiled tree. Measured on vanilla 03a: 2 of 6 fades and 2 of 2 letterbox-ons
    fall inside, which is exactly what the source edit removed."""
    heads = set()
    for i in range(t.n):
        r = t.at(i)
        if r['vtype'] != T_FUNCNAME or r['string'] != 'cinematic_set_title':
            continue
        groups = [p for p in child_of.get(i, []) if is_group(t, p, i)]
        if groups:
            heads.add(_chain_head(groups[0], pred))
    return heads


def _verb(t, group):
    g = t.at(group)
    c = t.at(g['child']) if g else None
    return c['string'] if c and c['vtype'] == T_FUNCNAME else None


def _h1_title_hides(t, heads):
    """Halo 1: the hide statements that belong to a title beat (see H1_WINDOW)."""
    out = set()
    for h in heads:
        chain, x = [], h
        while x is not None and len(chain) < 4096:
            chain.append(x)
            r = t.at(x)
            x = None if r['next'] == TERMINATOR else r['next'] & 0xFFFF
        verbs = [_verb(t, g) for g in chain]
        depth, open_at = 0, []
        for v in verbs:
            depth += (v == 'cinematic_start') - (v == 'cinematic_stop')
            open_at.append(depth > 0)
        titles = [k for k, v in enumerate(verbs) if v == 'cinematic_set_title']
        for k, v in enumerate(verbs):
            if (v in H1_HIDERS and not open_at[k]
                    and any(abs(k - j) <= H1_WINDOW for j in titles)):
                out.add(chain[k])
    return out


def survey(t):
    """[(verb, name index, group index, first arg, is_hide)] for every call site."""
    child_of, pred = {}, {}
    for i in range(t.n):
        r = t.at(i)
        child_of.setdefault(r['child'], []).append(i)
        if r['next'] != TERMINATOR:
            pred.setdefault(r['next'] & 0xFFFF, i)
    hiders = {'Halo 1': H1_HIDERS, 'Halo 2': H2_HIDERS}.get(t.game, HIDERS)
    # Halo 2's scope is decided ONCE, on the untouched tree: skipping a statement
    # changes who precedes whom, so a chain head read in a later pass can be wrong.
    old = t.game in ('Halo 1', 'Halo 2')
    h4 = t.game == 'Halo 4'
    gen3 = t.game in SCRIPTS or h4               # a hide counts only in a title's script
    if gen3 and not hasattr(t, 'title_scope'):
        # once, on the untouched tree (_skip moves a script's root on when its first
        # statement goes)
        t.title_scope = _title_owned_container(t) if h4 else _title_owned(t)
    first = old and not hasattr(t, 'h2_scope')
    if first:
        t.h2_scope, titled = set(), _title_chains(t, pred, child_of)
        if t.game == 'Halo 1':
            t.h2_scope = _h1_title_hides(t, titled)
    out = []
    for i in range(t.n):
        r = t.at(i)
        if r['vtype'] != T_FUNCNAME or (r['string'] not in hiders
                                        and r['string'] not in HIDE_STRINGS):
            continue
        parents = [p for p in child_of.get(i, []) if is_group(t, p, i)]
        group = parents[0] if parents else None
        a = t.at(r['next'] & 0xFFFF) if r['next'] != TERMINATOR else None
        if r['string'] in HIDE_STRINGS:
            arg = a['string'] if a else None
            hide = arg in HIDE_STRINGS[r['string']]
            if hide and gen3:
                hide = group in t.title_scope
            if hide and group is not None:
                group = _lift_if(t, group, pred, child_of)
            out.append((r['string'], i, group, arg, hide))
            continue
        arg = t.number(a)
        hide = arg is not None and hiders[r['string']](arg)
        if hide and gen3:
            hide = group in t.title_scope    # else a cutscene's hide, not a title beat
        if hide and old:
            if first and t.game == 'Halo 2' and _chain_head(group, pred) in titled:
                t.h2_scope.add(group)
            hide = group in t.h2_scope   # else a real cutscene's hide, not a title beat
        out.append((r['string'], i, group, arg, hide))
    return out


def _skip(t, group):
    """Orphan the statement at `group`; returns a description or None."""
    g = t.at(group)
    for i in range(t.n):
        r = t.at(i)
        if r['next'] != TERMINATOR and (r['next'] & 0xFFFF) == group and i != group:
            t.set_next(i, g['next'])
            return 'expr %d -> past %d' % (i, group)
    # first statement of a SCRIPT (Halo 4): the script's root moves on instead
    for o in getattr(t, 'roots', ()):
        v = t.m.u32(o)
        if v != TERMINATOR and (v & 0xFFFF) == group:
            if g['next'] == TERMINATOR:
                return None              # the script's only statement; leave it
            struct.pack_into('<I', t.m.data, o, g['next'])
            return 'script root -> %d' % (g['next'] & 0xFFFF)
    # first statement of its block: the PARENT's child pointer moves on instead
    for i in range(t.n):
        r = t.at(i)
        if (r['child'] == group and i != group and r['vtype'] != T_FUNCNAME
                and (r['value'] >> 16) == g['salt'] and not t.primitive(i)):
            if g['next'] == TERMINATOR:
                return None          # the only statement in the block; leave it
            t.set_value(i, (r['value'] & 0xFFFF0000) | (g['next'] & 0xFFFF))
            return 'parent %d enters at %d' % (i, g['next'] & 0xFFFF)
    return None


def build_time_state(game):
    """What h1/h2_keep_hud have actually done, as one line -- or None if it cannot be
    determined (no editing kit on this machine, say).

    Halo 1 and Halo 2 get this edit at BUILD time, so the patch report should say what
    the state of that edit IS rather than just "skipped". The three things worth
    distinguishing are: the source is vanilla (nothing was ever applied), the source is
    marked and the map was rebuilt after it (working), and the source is marked but the
    deployed map is OLDER than the edit (a rebuild is owed and the game will not show
    it). The last one is the failure this reporting exists to catch -- it is invisible
    in game and looks exactly like the feature not working.
    """
    import os
    import sys as _sys
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sprint_toolkit')
    if here not in _sys.path:
        _sys.path.insert(0, here)
    try:
        mod = __import__('h1_keep_hud' if str(game).strip() == 'Halo 1'
                         else 'h2_keep_hud')
        srcs = mod.sources()
    except Exception:
        return None
    if not srcs:
        return None
    not_built = set(getattr(mod, 'NOT_BUILT', ()) or ())
    applied = stale = vanilla = 0
    for p in srcs:
        try:
            with open(p, 'r', encoding='latin-1') as f:
                text = f.read()
        except Exception:
            continue
        lvl = os.path.basename(os.path.dirname(os.path.dirname(p)))
        if lvl in not_built:
            continue
        marked = mod.MARK in text
        # only the scripts that carry these beats are interesting; a level script with
        # no title beat is neither applied nor missing
        if not marked and not any(v in text for v in
                                  ('hud_cinematic_fade', 'show_hud', 'cinematic_set_title')):
            continue
        if not marked:
            vanilla += 1
            continue
        mp = os.path.join(getattr(mod, 'DEPLOYED', ''), lvl + '.map')
        try:
            if os.path.exists(mp) and os.path.getmtime(mp) >= os.path.getmtime(p):
                applied += 1
            else:
                stale += 1
        except Exception:
            stale += 1
    tool = 'h1_keep_hud' if str(game).strip() == 'Halo 1' else 'h2_keep_hud'
    if stale:
        return ('%s applies this at build time: %d script(s) edited but the deployed '
                'map is OLDER -- rebuild needed' % (tool, stale))
    if applied:
        return ('already applied at build time by %s (%d script(s) live in the '
                'deployed maps)' % (tool, applied))
    if vanilla:
        return ('%s has not been run: sources are vanilla, so titles still hide the '
                'HUD here' % tool)
    return None


def _strip_tree(t):
    """Orphan every live hide call in one tree. (removed, kept, failed, sites, passes)."""
    rows = survey(t)
    kept = sum(1 for r in rows if not r[4])
    # ITERATE TO A FIXED POINT. Two hide statements can be adjacent siblings: skipping
    # the first repoints its predecessor onto the second, which puts the second back on
    # the live chain after it was already dealt with. One pass left exactly one call
    # still reachable on every Halo 3 and ODST map; re-surveying and repeating clears
    # it. The loop is bounded because each pass either unlinks something or stops.
    done, failed, passes = set(), 0, 0
    while passes < 8:
        passes += 1
        live = []
        for _verb, _name, group, _arg, is_hide in survey(t):
            if not is_hide or group is None:
                continue
            if t.entered(group):
                live.append(group)
        if not live:
            break
        moved = 0
        for group in live:
            if _skip(t, group):
                done.add(group)      # a statement re-skipped in a later pass counts once
                moved += 1
        if not moved:
            failed = len(live)
            break
    return len(done), kept, failed, len(rows), passes


def remove_title_hud_hiding(m, game, block_base, scnr_base):
    """Orphan every call that hides the HUD for a title. Returns a result dict."""
    g = str(game).strip()
    if g == 'Halo 4':
        tot = {'removed': 0, 'kept': 0, 'failed': 0, 'sites': 0, 'passes': 0, 'tags': 0}
        for tag in m.tags:
            if not isinstance(tag, dict) or tag.get('class') != 'hsdt' or not tag.get('base'):
                continue
            t = Tree(m, g, block_base, None, container=tag['base'])
            if not t.ok():
                continue
            removed, kept, failed, sites, passes = _strip_tree(t)
            if not sites:
                continue
            tot['tags'] += 1
            for k, v in (('removed', removed), ('kept', kept), ('failed', failed),
                         ('sites', sites)):
                tot[k] += v
            tot['passes'] = max(tot['passes'], passes)
        if not tot['tags']:
            return {'ok': True, 'skip': True,
                    'reason': 'no chapter-title HUD calls in any script tag'}
        return {'ok': True, **tot}
    if g not in SCRIPT_BLOCKS and g != 'Halo 1':
        state = build_time_state(g)
        if state:
            return {'ok': True, 'skip': True, 'reason': state}
        # NOT a missing feature. Halo 1 and Halo 2 already have this, applied at BUILD
        # time by sprint_toolkit/h1_keep_hud.py and h2_keep_hud.py -- they edit the
        # editing kit's script sources and the rebuilt map carries the edit. Both are
        # currently applied to every deployed map (`--status` says "edit is in the
        # deployed map" on all 10 H1 levels and all 13 H2 missions), so there is
        # nothing for a patch-time edit to do here and doing one anyway would be a
        # second, conflicting copy of the same change.
        return {'ok': True, 'skip': True,
                'reason': '%s gets this at build time from %s_keep_hud.py; already '
                          'in the deployed maps' % (g, 'h1' if g == 'Halo 1' else 'h2')}
    if scnr_base is None:
        return {'ok': False, 'reason': 'no scnr'}
    t = Tree(m, g, block_base, scnr_base)
    if not t.ok():
        return {'ok': False, 'reason': 'script block unreadable'}
    rows = survey(t)
    kept = sum(1 for r in rows if not r[4])
    # ITERATE TO A FIXED POINT. Two hide statements can be adjacent siblings: skipping
    # the first repoints its predecessor onto the second, which puts the second back on
    # the live chain after it was already dealt with. One pass left exactly one call
    # still reachable on every Halo 3 and ODST map; re-surveying and repeating clears
    # it. The loop is bounded because each pass either unlinks something or stops.
    done, failed, passes = set(), 0, 0
    while passes < 8:
        passes += 1
        live = []
        for _verb, _name, group, _arg, is_hide in survey(t):
            if not is_hide or group is None:
                continue
            if t.entered(group):
                live.append(group)
        if not live:
            break
        moved = 0
        for group in live:
            if _skip(t, group):
                done.add(group)      # a statement re-skipped in a later pass counts once
                moved += 1
        if not moved:
            failed = len(live)
            break
    released = (_h1_release_titles(t) if g == 'Halo 1'
                else _h3_release_titles(t) if g == 'Halo 3' else 0)
    return {'ok': True, 'removed': len(done), 'kept': kept, 'failed': failed,
            'sites': len(rows), 'passes': passes, 'released': released}


# The restores that END a cutscene (Halo 1). Moved, never removed.
H1_RESTORES = {'show_hud': 1.0, 'cinematic_stop': None, 'cinematic_show_letterbox': 0.0}


def _h1_release_titles(t):
    """Halo 1 titles shown INSIDE a cutscene after the player already has control.

    b30's 'override' beat (user, 2026-10-02): camera_control off, player_enable_input 1,
    cinematic_set_title, sleep 150, show_hud 1, cinematic_stop -- the player plays the
    whole title with the cutscene's HUD hidden. Titles inside a REAL cutscene (no input
    yet, b30's Pelican insertion) are left alone. Where input is back before the title,
    the restores after it (show_hud 1, cinematic_stop, letterbox 0, within H1_WINDOW
    statements) are relinked to just BEFORE the title, so the cutscene ends when the
    player gets control. Same Next-link surgery as everything else here: nothing is
    deleted, the title still draws. Returns the number of statements moved."""
    child_of, pred = {}, {}
    for i in range(t.n):
        r = t.at(i)
        child_of.setdefault(r['child'], []).append(i)
        if r['next'] != TERMINATOR:
            pred.setdefault(r['next'] & 0xFFFF, i)
    moved = 0
    for head in _title_chains(t, pred, child_of):
        chain, x = [], head
        while x is not None and len(chain) < 4096:
            chain.append(x)
            r = t.at(x)
            x = None if r['next'] == TERMINATOR else r['next'] & 0xFFFF
        verbs = [_verb(t, g) for g in chain]
        for k, v in enumerate(verbs):
            if v != 'cinematic_set_title' or k == 0:
                continue
            # still inside a cutscene here?
            depth = sum((w == 'cinematic_start') - (w == 'cinematic_stop') for w in verbs[:k])
            if depth <= 0:
                continue
            last_start = max(i for i in range(k) if verbs[i] == 'cinematic_start')
            if not any(verbs[i] == 'player_enable_input' and _arg(t, chain[i]) == 1.0
                       for i in range(last_start, k)):
                continue                       # a real cutscene: no control yet
            grab = []
            for i in range(k + 1, min(len(chain), k + 1 + H1_WINDOW + 2)):
                want = H1_RESTORES.get(verbs[i], 'no')
                if want == 'no':
                    continue
                if want is None or _arg(t, chain[i]) == want:
                    grab.append(i)
                if verbs[i] == 'cinematic_stop':
                    break
            if not grab:
                continue
            # unlink each grabbed statement from where it is (back to front keeps the
            # indices valid), then chain them in front of the title
            order = list(chain)
            for i in sorted(grab, reverse=True):
                prev, me = order[i - 1], order[i]
                t.set_next(prev, t.at(me)['next'])
                order.pop(i)
            title_pos = order.index(chain[k])
            before = order[title_pos - 1]
            seq = [chain[i] for i in grab]
            dat = lambda i: (t.at(i)['salt'] << 16) | i      # a link is a full datum
            t.set_next(before, dat(seq[0]))
            for a, b in zip(seq, seq[1:]):
                t.set_next(a, dat(b))
            t.set_next(seq[-1], dat(chain[k]))
            moved += len(seq)
            break                              # one title per chain is enough
    return moved


def _h3_release_titles(t):
    """Halo 3 titles after a cutscene: give the HUD back when the player gets control.

    cinematic_title_to_gameplay (global) and The Storm's cinematic_title_to_gameplay_loc
    run while the title shows: they hand input back (player_enable_input TRUE) about
    1.4 s in, but restore the letterbox and the HUD only ~4 s later, at their end. The
    HUD was hidden by the cutscene (cinematic_snap_to_black), and that hide is kept (it
    belongs to the cutscene), so the restores are relinked to right after the input
    returns -- the same release Halo 1 gets. Returns the number of statements moved;
    0 again on a map already done."""
    spec = SCRIPTS.get(t.game)
    m, scnr = t.m, getattr(t, 'scnr', None)
    if t.game != 'Halo 3' or not spec or scnr is None:
        return 0
    off, es, ro, _kind = spec
    n = max(0, m.i32(scnr + off))
    base = t.block_base(m, scnr + off) if n else None
    moved = 0
    dat = lambda i: (t.at(i)['salt'] << 16) | i
    for k in range(n if base else 0):
        e = base + k * es
        name = bytes(m.data[e:e + 0x20]).split(b'\0')[0].decode('latin-1')
        if not name.startswith('cinematic_title_to_gameplay'):
            continue
        root = m.u32(e + ro)
        g = t.at(root & 0xFFFF) if root != TERMINATOR else None
        head = t.at(g['child']) if g else None          # the 'begin' name
        if not head or head['vtype'] != T_FUNCNAME or head['next'] == TERMINATOR:
            continue
        chain, x = [], head['next'] & 0xFFFF
        while x is not None and len(chain) < 512:
            chain.append(x)
            r = t.at(x)
            x = None if r['next'] == TERMINATOR else r['next'] & 0xFFFF
        verbs = [_verb(t, c) for c in chain]
        try:
            i = next(j for j, v in enumerate(verbs)
                     if v == 'player_enable_input' and _arg(t, chain[j]) == 1.0)
        except StopIteration:
            continue
        grab = [j for j in range(i + 1, len(chain))
                if (verbs[j] == 'cinematic_show_letterbox' and _arg(t, chain[j]) == 0.0)
                or (verbs[j] == 'chud_cinematic_fade' and _arg(t, chain[j]) == 1.0)]
        if not grab or grab == list(range(i + 1, i + 1 + len(grab))):
            continue                     # nothing to move, or already right after input
        order = list(chain)
        for j in sorted(grab, reverse=True):
            t.set_next(order[j - 1], t.at(order[j])['next'])
            order.pop(j)
        seq = [chain[j] for j in grab]
        after = t.at(chain[i])['next']
        t.set_next(chain[i], dat(seq[0]))
        for a, b in zip(seq, seq[1:]):
            t.set_next(a, dat(b))
        t.set_next(seq[-1], after)
        moved += len(seq)
    return moved


def _arg(t, group):
    g = t.at(group)
    name = t.at(g['child']) if g else None
    if not name or name['next'] == TERMINATOR:
        return None
    return t.number(t.at(name['next'] & 0xFFFF))
