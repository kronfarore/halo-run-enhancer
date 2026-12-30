r"""Halo 2 'Armed: <weapon>' -- what weapons the AI carries, at patch time (H2_PORT_PLAN.md 0.5b).
The Halo 2 counterpart of h1_enemy_weapons.py, and much smaller: Halo 2 looks a character's
firing behaviour up BY WEAPON in ai\generic (parent of every species), so arming an enemy is
only a matter of the scenario's squad weapon indices. A port's ai\generic entry is in the kit
tag already (sprint_toolkit/ai_firing_profile.py --h2-port <key> -> h2_ai_firing.py) and rides
every rebuilt level; a stock infantry weapon has had one since 2004.

    apply(m, hp, spec) -> [result rows]        (halo_patch calls it; Halo 2 only)
    spec = {'cards': {'Grunt': {<weapon tag>: share, ...}, 'Marine': {...}, ...},
            'balanced': [<weapon tag>, ...]}     ports whose Balanced box is on

ARMING. Squad Initial Weapon / Initial Secondary (+0x3C / +0x3E) and each starting location's
pair (+0x22 / +0x24) index the scnr Weapon Palette (+0x98, 0x28). Every squad unit whose
character is of a carded species draws a deterministic number in [0, 1) (map name + the field's
address: both co-op machines and a re-patch agree): below the sum of its shares it takes the
weapon whose interval holds it (above 100% in total the shares count by weight, as in Halo 1),
secondary -1. Units the Thunderstorm code protects (vehicle-bound / script-loaded squads,
halo_patch._ts_units) keep theirs. A location whose own weapon is -1 inherits its squad's, so
it follows the squad's draw. A weapon not in the level's palette cannot be handed out (a port
is resident in all 13 levels -- H2_PORT_PLAN 0.1; a stock weapon may be missing): reported.

BALANCED. ai_firing_profiles.json['Halo 2'][weapon] may carry 'balanced_props' {field: value}
and 'balanced_patterns' [{field: value}, {field: value}] (Assembly Halo 2 char names); for a
weapon in spec['balanced'] they are written over the map's ai\generic entry (fixed-size field
writes: Weapons Properties +0xCC/0xCC, weapon datum +0x8; Firing Pattern Properties +0xD4/0x10,
weapon datum +0x4, patterns +0x8/0x40).
"""
import hashlib
import json
import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE_FILE = os.path.join(HERE, 'ai_firing_profiles.json')
GAME = 'Halo 2'

#: enemy type (the enhancer's names) -> character folders it covers. Bosses, Hunters (built-in
#: gun), Sentinel enforcers / constructors and the story characters are left out.
ENEMY_CHARS = {
    'Grunt': ('grunt', 'heretic_grunt'),
    'Jackal': ('jackal',),
    'Elite': ('elite', 'heretic'),
    'Brute': ('brute',),
    'Flood Combat Form': ('floodcombat_elite', 'floodcombat_human'),
    'Bugger': ('bugger',),                       # Drones: hand-held weapons in Halo 2
    # Sentinel AGGRESSORS (+ major / eliminator): a biped with no unit weapons, its beam
    # handed by the squad; its graph is 'any' in every mode, so no teach (user 2026-10-21:
    # as Halo 1's Sentinels). The enforcer is a vehicle with mounted guns: not carded.
    'Sentinel': ('sentinel_aggressor',),
    'Marine': ('marine',),                       # the Ally (Friend) twin
}
NEVER = ('brute_tartarus', 'heretic_leader', 'heretic_leader_hologram', 'marine_johnson_boss',
         'elite_councilor')
WPAL, WPAL_ES = 0x98, 0x28
PROPS, PROPS_ES, PROPS_W = 0xCC, 0xCC, 0x8          # datum of the weapon tagref (+0x4)
FPP, FPP_ES, FPP_W, FPP_PAT, PAT_ES = 0xD4, 0x10, 0x4, 0x8, 0x40
LOC_WEAP, SQUAD_WEAP, SQUAD_TEAM = 0x22, 0x3C, 0x24
ALLY_TYPES = ('Marine',)          # the Ally card's types: they arm the player's side
# Weapons only the player's enemies and the Ally card's types may carry: the hammer's AI blast is
# an ownerless players-only effect, so in an allied Elite's or Grunt's hands it hits the player and
# no enemy (user, 2026-10-31). By the squad's side on THIS level, read after the faction skulls.
NOT_FOR_ALLIES = ('objects' + chr(92) + 'weapons' + chr(92) + 'melee' + chr(92) + 'gravity_hammer_port'
                  + chr(92) + 'gravity_hammer_port',)


def side_of(m, hp, cpal, lay):
    """(teams allied with the player, each palette character's biped team)."""
    ids = [struct.unpack_from('<I', m.data, e + lay['pal_id_at'])[0] for e in cpal]
    names = [hp._tag_name_by_id(m, i) if i != 0xFFFFFFFF else None for i in ids]
    friends, char_team = hp._player_friends(m, GAME, names, ids)
    return set(friends), list(char_team)
#: a Jackal handed a two-handed weapon loses its arm shield: its STARTING LOCATION's Actor Variant
#: Name (+0x30, a string id) = 'shieldless' -- the jackal model's own variant, exactly what Bungie
#: does for one ordinary 'jackal' location on 03a (and 21 jackal_sniper ones). The character stays
#: the ordinary Jackal: test 2 switched them to jackal_sniper, and those fired but did not visibly
#: aim (the SNIPER STYLE: suppressing fire, no cover peek / investigate / surprise).
LOC_VARIANT, SHIELDLESS_VARIANT, LOC_CHAR = 0x30, 'shieldless', 0x20
#: Starting profiles a LEVEL SCRIPT hands to an armed type's units with (unit_add_equipment ...
#: <profile> true true) -- which deletes what the unit holds, the Armed weapon included. Scanned on
#: all 13 baselines (2026-12-03): The Arbiter's three hangar helper Sentinels work with the welder
#: and, once the hangar Heretics are alerted, get 'swap' (the Sentinel Beam) -- so the first
#: Sentinels met fired their own beam while every later one fired the port (user, Focus Rifle
#: boots 6 / 14). The profile follows that type's Armed card here. Left as they are: Oracle's
#: 'swap' (the welder for the scripted repair, try_to_fix), its 'dervish_*' rotation and
#: Gravemind's 'jail_*' (freed Marines take the gun lying in their cell).
SCRIPT_PROFILES = {'04a_gasgiant': {'swap': 'Sentinel'}}
PROFILES, PROFILES_ES, PROFILE_PRIMARY = 0xF8, 0x44, 0x28
_JK = 'objects' + chr(92) + 'characters' + chr(92) + 'jackal' + chr(92) + 'ai' + chr(92)
SNIPER_JACKAL = _JK + 'jackal_sniper'
SHIELDED_JACKALS = (_JK + 'jackal', _JK + 'jackal_major')    # the inverse's target, in order
# weap (Assembly Halo2MCC): flags +0x12C (bit 22 can be / 23 only dual wielded), weapon class /
# name string ids +0x288 / +0x28C, Barrels +0x2D0 (0xEC: rounds per second +0x4 bounds,
# fire recovery time +0x20)
WEAP_FLAGS, DUAL_BITS, WEAP_CLASS, WEAP_BARRELS, WEAP_BARREL_ES = 0x12C, 3 << 22, 0x288, 0x2D0, 0xEC
# jmad: Modes +0x34 (0x14; label +0x0) > Weapon Class +0x4 (0x14; label +0x0) > Weapon Type +0x4
# (0x34); Weapon List +0x54 (0x8: weapon name, weapon class) -- all 'sort' blocks
JMAD_MODES, JMAD_MODE_ES, MODE_CLASSES, CLASS_ES, CLASS_TYPES, TYPE_ES = 0x34, 0x14, 0x4, 0x14, 0x4, 0x34
JMAD_WEAPON_LIST, WL_ES = 0x54, 0x8
#: THE TEACH: per enemy type, its graph and the classes a missing class is copied from, in order
#: (heretic Grunts use the Grunt graph). Elites have every class an Armed weapon needs.
_G = 'objects' + chr(92) + 'characters' + chr(92)
TEACH = {'Grunt': (_G + 'grunt' + chr(92) + 'grunt', ('missile', 'pistol')),
         'Jackal': (_G + 'jackal' + chr(92) + 'jackal', ('pistol',)),
         'Bugger': (_G + 'bugger' + chr(92) + 'bugger', ('pistol',)),
         'Brute': (_G + 'brute' + chr(92) + 'brute', ())}
#: A class with its OWN donors, over TEACH's (the Spartan Laser's Armed test, 2026-10-30, class
#: `missile`; user: 'the Jackal holds it in a single hand', 'the Brute doesn't hold the weapon at
#: all'): the Jackal's `rifle` is its two-handed stance, the Brute graph has no `missile` -- it takes
#: the Brute Shot's set. Modes without the donor (the Jackal's flee) fall to the next one.
CLASS_DONORS = {('Jackal', 'missile'): ('rifle', 'pistol'), ('Jackal', 'support'): ('rifle', 'pistol'),
                ('Brute', 'missile'): ('support', 'rifle')}
#: NOT HELD (review U8, B1): pairs whose class the type's graph has in no mode and for which the
#: teach has no donor, so nothing can be taught and the unit refuses the weapon -- a Brute handed
#: the Energy Blade spawns unarmed (the Brute biped's own Weapons block is empty). holdable() is
#: the patch-side test, on the map; this list is the same answer for the card offer, which reads
#: no map. Read on all 13 baselines (2026-12-26): the Brute graph has any / pistol / rifle /
#: support / unarmed (+ melee on two levels) and no `sword` on any of the nine levels that carry
#: it; no other pair of a taught type fails. Teaching Brutes the blade (a donor for `sword` in
#: CLASS_DONORS, one boot) is the user's to decide: then take the pair out here.
NOT_HELD = {'Brute': ('objects' + chr(92) + 'weapons' + chr(92) + 'melee' + chr(92) + 'energy_blade'
                      + chr(92) + 'energy_blade',)}
#: THE TYPE TEACH (user, 2026-10-21): a BRUTE holds a two-handed weapon like the Brute Shot. The
#: Brute graph has the classes (rifle: any / pr / sg; support: any / bs) but its rifle 'any' set
#: is the one-handed carry, so every mode holding both gets, in the weapon's class, a weapon TYPE
#: labelled with the weapon's NAME (the type lookup is by weapon name: elite rifle br / csr / sg /
#: sr) = a copy of the support class's 'any' type -- the whole Brute Shot set (pose, moves, aim,
#: fire), children shared. A weapon whose name already has a type there (the shotgun's sg) keeps it.
TEACH_TYPE = {'Brute': (_G + 'brute' + chr(92) + 'brute', 'support', 'any'),
              # Grunts (2026-10-21): the kit Grunt graph now HAS 'rifle' (h2_graph_teach.py, the AR
              # pilot: pistol cloned, pr -> br -- allied Grunts hold the AR / BR like a plasma rifle),
              # so the class teach no longer fires for rifles. A two-handed weapon with no type of its
              # own there (the SAW's sr) gets the fuel rod's set as its type: Grunts keep holding it
              # two-handed, as the user approved in Armed test 3. br keeps the AR pilot's.
              'Grunt': (_G + 'grunt' + chr(92) + 'grunt', 'missile', 'any')}


def enemy_of(char_path):
    """The enemy type a character tag belongs to, or None."""
    if not char_path:
        return None
    parts = char_path.lower().split('\\')
    if parts[-1] in NEVER or len(parts) < 3:
        return None
    folder = parts[2]                               # objects\characters\<folder>\ai\<name>
    return next((e for e, fs in ENEMY_CHARS.items() if folder in fs), None)


def _draw(salt, addr):
    return int(hashlib.sha256(('%s|%d' % (salt, addr)).encode()).hexdigest()[:8], 16) / 2.0 ** 32


def _pick(shares, x):
    """The weapon `x` lands on, or None (keep the unit's own)."""
    total = sum(shares.values())
    if total <= 0:
        return None
    scale = 1.0 / total if total > 1.0 else 1.0
    acc = 0.0
    for w, s in sorted(shares.items()):
        acc += s * scale
        if x < acc:
            return w
    return None


def palette(m, hp, base):
    pal = m.follow_all(base, [WPAL], [WPAL_ES], 'all')
    return [hp._tag_name_by_id(m, struct.unpack_from('<I', m.data, e + 0x4)[0]) for e in pal]


def weapon_info(m, hp, weapon):
    """{'class', 'name', 'dual', 'rate', 'class_sid'} of a weapon tag in the map, or None. `rate` =
    the weapon's own held cadence in TRIGGER PULLS a second, the unit an enemy's Rate Of Fire
    counts in (seen in game, reports/u5_ingame_tests.md: a number is that many pulls, and on
    a burst weapon each pull is the whole burst): the first barrel's rounds per second
    (upper) on an automatic, 1 / its fire recovery time on a weapon that fires one round a
    pull, and on a BURST weapon (Shots Per Fire above 1) the bursts a second,
    1 / (Shots Per Fire / Rounds Per Second + Fire Recovery Time). Rounds Per Second on a
    burst weapon is the spacing INSIDE the burst: the Battle Rifle read as 15, so the Armed
    Grunt "half rate" was 7.5 pulls = about 22 rounds a second against 6.5 held."""
    t = dict(m.find_tags('weap', weapon)).get(weapon)
    if t is None:
        return None
    flags = m.u32(t + WEAP_FLAGS)
    # the one rule for every game (weapon_rate.own_rate); a charge weapon has no rate
    import weapon_rate
    rate = weapon_rate.own_rate(m, 'Halo 2', weapon)[0]
    sid = m.u32(t + WEAP_CLASS)
    return {'class': m.resolve_stringid(sid), 'class_sid': sid,
            'name': m.resolve_stringid(m.u32(t + WEAP_CLASS + 4)),
            'dual': bool(flags & DUAL_BITS), 'rate': rate}


def two_handed(info):
    """THE TWO-HANDED TEST (user rule, Halo 1 2026-10-08, carried to Halo 2 2026-10-20): not a
    pistol and not dual-wieldable (Halo 2's SMG is class 'rifle' but dual-wields)."""
    return bool(info) and info['class'] != 'pistol' and not info['dual']


def grunt_half(info):
    """Grunts fire a two-handed weapon at HALF rate -- except heavy support ('missile': the fuel
    rod, the rocket launcher)."""
    return two_handed(info) and info['class'] != 'missile'


#: THE JACKAL CROUCH RULE (user, 2026-12-23, and again 2026-12-29: "If Halo 2 is the only one
#: who does it we only apply it to H2 for 2 handed and for the later games when they wield one
#: handed weapons instead." -- "This is the correct rule."; review N15). In Halo 2 a Jackal an
#: Armed card hands a TWO-HANDED weapon crouches to shoot, the way Bungie's sniper Jackals do:
#: 'Must Crouch To Shoot', bit 1 of the Weapons Flags -- the first u32 of a Weapons Properties
#: element. ai\generic ships it on the Beam Rifle alone. Here it goes into the row of his OWN
#: that species_skill gives every Jackal character for the weapon: generic's row stays as it
#: is (every species reads it), and so does a row a Jackal character owns as shipped (the
#: Plasma Pistol, the one there is). Tried by hand on The Arbiter with the Railgun, 2026-12-23,
#: on the Jackal's and the Jackal Major's own rows: "Checked the map, works as expected."
#: No rule for a one-handed weapon in Halo 2, and none at all in Halo 1 ("so no crouch rule").
#: NOT A MELEE WEAPON -- this session's reading, not the user's word: the flag is about
#: shooting, a blade or a hammer is swung, and its wielder has to close in (close_in). By the
#: pass's test both are 'two-handed' (they cost the Jackal his shield), so they are named here.
PROPS_FLAGS, MUST_CROUCH = 0x0, 1 << 1
CROUCH_SPECIES = ('Jackal',)
MELEE_CLASSES = ('sword', 'melee')          # the Energy Blade; the Gravity Hammer port


def must_crouch(enemy, info):
    """The Jackal crouch rule: a unit of `enemy` crouches to shoot the weapon `info` describes
    (weapon_info)."""
    return enemy in CROUCH_SPECIES and two_handed(info) and info['class'] not in MELEE_CLASSES


def find_stringid(m, text):
    """The map's string id for `text` (Halo 2: low 16 bits = string-table index, high byte =
    the length -- halo2_map.resolve_stringid read backwards), or None."""
    try:
        cnt, blob, idx = m.u32(0x30), m.u32(0x34), m.u32(0x3C)
    except Exception:
        return None
    key = text.encode('latin-1') + b'\0'
    at = blob - 1
    while True:
        at = m.data.find(key, at + 1)
        if at < 0:
            return None
        if at == blob or m.data[at - 1] == 0:
            break
    off = at - blob
    arr = memoryview(m.data)[idx:idx + cnt * 4].cast('i')
    for i in range(cnt):
        if arr[i] == off:
            return (len(text) << 24) | i
    return None


def holdable(m, hp, enemy, info):
    """False when a unit of `enemy` cannot hold the weapon `info` describes (weapon_info) and the
    class teach cannot change that: the type's graph (TEACH) has the weapon's class in NO mode
    and no mode has a donor class for it. True for a type without a TEACH entry (Elites and the
    Flood have the classes, a Sentinel's graph is `any` in every mode, Marines are the ally
    teach's), for the classes every graph serves, and when the graph is not in this map."""
    gname, donors = TEACH.get(enemy, (None, ()))
    if not gname or not info or info['class'] in ('unarmed', 'any'):
        return True
    t = dict(m.find_tags('jmad', gname)).get(gname)
    if t is None:
        return True
    serve = (info['class'],) + tuple(CLASS_DONORS.get((enemy, info['class']), donors))
    for md in m.follow_all(t, [JMAD_MODES], [JMAD_MODE_ES], 'all'):
        for c in m.follow_all(md, [MODE_CLASSES], [CLASS_ES], 'all'):
            if m.resolve_stringid(m.u32(c)) in serve:
                return True
    return False


def arm(m, hp, cards, salt=None):
    """Rewrite squad weapons by share. A JACKAL given a two-handed weapon spawns shieldless (its
    starting location's Actor Variant Name = 'shieldless'); one given a ONE-handed weapon spawns
    WITH its shield (the inverse, user 2026-10-22: the variant cleared, a jackal_sniper location
    made the ordinary Jackal). Returns (rows, {enemy: {weapon: units}})."""
    base = hp._scnr_base(m)
    wnames = palette(m, hp, base)
    widx = {(n or '').lower(): i for i, n in enumerate(wnames)}
    lay, ts = hp._BETRAYAL[GAME], hp._TS_LAYOUT[GAME]
    cpal = m.follow_all(base, [lay['palette'][0]], [lay['palette'][1]], 'all')
    cnames = [hp._tag_name_by_id(m, struct.unpack_from('<I', m.data, e + lay['pal_id_at'])[0])
              for e in cpal]
    sid = find_stringid(m, SHIELDLESS_VARIANT)
    friends, char_team = side_of(m, hp, cpal, lay)
    # the LEVEL name, not the file name: the first patch reads '<level>.map', every later one
    # '<level>.map.bak' -- salting with the file name re-drew every squad on the 2nd patch
    # (2026-10-24 co-op logs: 04a 22 -> 24 units, 06a rocket launcher -> fuel rod, new code)
    salt = salt or os.path.basename(str(getattr(m, 'path', '') or '')).split('.')[0]
    rows, missing, done = [], set(), {}
    usable, info, unheld = {}, {}, []
    for enemy, ws in (cards or {}).items():
        ok = {}
        for w, s in ws.items():
            if w and w.lower() in widx and s > 0:
                if w.lower() not in info:
                    info[w.lower()] = weapon_info(m, hp, wnames[widx[w.lower()]])
                if not holdable(m, hp, enemy, info[w.lower()]):
                    unheld.append((enemy, w.lower()))    # nobody is handed it (review U8, B1)
                    continue
                ok[w.lower()] = s
            elif w:
                missing.add(w)
        if ok:
            usable[enemy] = ok
    seen, shieldless, kept, reshielded = set(), 0, 0, 0
    squad_pick = None                   # the weapon the squad drew; its locations follow it
    lname = [(n or '').lower() for n in cnames]
    shielded = next((lname.index(x) for x in SHIELDED_JACKALS if x in lname), None)

    def unshield(loc):
        """A Jackal LOCATION spawns without the arm shield. Squads have no variant field: a
        squad's draw reaches its Jackals through its locations (the branch for inheriting ones)."""
        nonlocal shieldless, kept
        if sid is None:
            kept += 1
            return
        if m.u32(loc + LOC_VARIANT) != sid:
            struct.pack_into('<I', m.data, loc + LOC_VARIANT, sid)
            shieldless += 1

    def reshield(loc, c):
        """THE INVERSE (user, 2026-10-22, the Spike Rifle: 'a single handed weapon, so they can keep
        their shield ... both ways handled the same way'): a Jackal LOCATION handed a one-handed
        weapon spawns WITH the arm shield -- a 'shieldless' Actor Variant Name is cleared (the
        character's own variant again), and a jackal_sniper (shieldless by its character) becomes
        the ordinary Jackal at this location."""
        nonlocal reshielded
        hit = False
        if sid is not None and m.u32(loc + LOC_VARIANT) == sid:
            struct.pack_into('<I', m.data, loc + LOC_VARIANT, 0)
            hit = True
        if 0 <= c < len(lname) and lname[c] == SNIPER_JACKAL and shielded is not None:
            struct.pack_into('<h', m.data, loc + LOC_CHAR, shielded)
            struct.pack_into('<I', m.data, loc + LOC_VARIANT, 0)
            hit = True
        reshielded += hit

    def jackal_shield(loc, c, w):
        """Both directions in one place: two-handed -> shieldless, one-handed -> shielded."""
        if two_handed(info.get(w)):
            unshield(loc)
        else:
            reshield(loc, c)

    squad_team, inherited = 0, {}
    for u in hp._ts_units(m, GAME, base, lay, ts):
        c = u['char']
        enemy = enemy_of(cnames[c]) if c is not None and 0 <= c < len(cnames) else None
        if u['kind'] == 'squad':
            squad_pick = None
            squad_team = struct.unpack_from('<h', m.data, u['weap_at'][0] - SQUAD_WEAP + SQUAD_TEAM)[0]
        a0, a1 = u['weap_at']
        if u['kind'] == 'loc' and struct.unpack_from('<h', m.data, a0)[0] < 0:
            # A LOCATION WITH NO WEAPON OF ITS OWN spawns with its squad's -- whatever its own
            # character (stock mixed squads: an Elite squad's Grunt locations, 03a e1_cov_inf4_0).
            # When the squad drew a weapon, these units carry it too, so they are counted under
            # THEIR type: the teach / Grunt half rate / species skill / shieldless switch follow
            # (2026-10-21: the AR pilot's per-location test layout showed them uncounted).
            if squad_pick and enemy and a0 not in seen:
                seen.add(a0)
                if enemy == 'Jackal':
                    jackal_shield(a0 - LOC_WEAP, c, squad_pick)
                by = done.setdefault(enemy, {})
                by[squad_pick] = by.get(squad_pick, 0) + 1
                inherited[(enemy, squad_pick)] = inherited.get((enemy, squad_pick), 0) + 1
            continue
        if enemy not in usable:
            continue
        # THE SIDE (user, 2026-10-21): an enemy-type card arms EVERY unit of its type, allied ones
        # too -- the Arbiter's allied Spec Ops Elites / Grunts are covered by 'Armed: Elite' /
        # 'Armed: Grunt' -- while the Ally card stays Marines', and only friendly ones. Team = the
        # squad's, else the character's biped team; allies = halo_patch._player_friends.
        team = squad_team if squad_team > 0 else (char_team[c] if 0 <= c < len(char_team) else None)
        if enemy in ALLY_TYPES and team not in friends:
            continue
        if a0 in seen:
            continue
        seen.add(a0)
        shares = usable[enemy]
        if team in friends and enemy not in ALLY_TYPES:
            shares = {x: s for x, s in shares.items()
                      if x not in {n.lower() for n in NOT_FOR_ALLIES}}
        w = _pick(shares, _draw(salt, a0))
        if u['kind'] == 'squad':
            squad_pick = w
        if w is None:
            continue
        struct.pack_into('<h', m.data, a0, widx[w])
        struct.pack_into('<h', m.data, a1, -1)
        if enemy == 'Jackal' and u['kind'] == 'loc':
            jackal_shield(a0 - LOC_WEAP, c, w)
        by = done.setdefault(enemy, {})
        by[w] = by.get(w, 0) + 1
    # a profile the level script re-equips this type with (SCRIPT_PROFILES) carries a weapon of
    # the same card, drawn the same way, so the script's swap does not undo the Armed weapon
    wpal = m.follow_all(base, [WPAL], [WPAL_ES], 'all')
    for pe in m.follow_all(base, [PROFILES], [PROFILES_ES], 'all'):
        pname = m.data[pe:pe + 0x20].split(bytes(1))[0].decode('latin-1')
        # the level name whatever the salt carries ('04a_gasgiant', '04a_gasgiant.map': the
        # test-map tools pass the file name)
        enemy = SCRIPT_PROFILES.get(str(salt).split('.')[0], {}).get(pname)
        if enemy not in usable:
            continue
        w = _pick(usable[enemy], _draw(salt, pe))
        if w is None:
            continue
        src = wpal[widx[w]]
        m.data[pe + PROFILE_PRIMARY:pe + PROFILE_PRIMARY + 8] = m.data[src:src + 8]
        rows.append({'tag': 'scnr enemy weapons\\' + enemy, 'field': 'Script profile ' + pname,
                     'ok': True, 'new': w.split('\\')[-1],
                     'reason': 'the level script re-equips these units with it'})
    for enemy, ws in sorted(done.items()):
        for w, n in sorted(ws.items()):
            rows.append({'tag': 'scnr enemy weapons\\' + enemy, 'field': 'Armed: ' + w.split('\\')[-1],
                         'ok': True, 'reason': '%d squad units / locations%s' % (
                             n, ' (%d of them inherit the squad\'s)' % inherited[(enemy, w)]
                             if inherited.get((enemy, w)) else '')})
    if shieldless or kept:
        rows.append({'tag': 'scnr enemy weapons\\Jackal', 'field': 'Shieldless Jackals (two-handed)',
                     'ok': not kept, 'reason': '%d Jackal locations set to variant shieldless%s' % (
                         shieldless, '; %d KEPT the shield: no \'shieldless\' string id in this map'
                         % kept if kept else '')})
    if reshielded:
        rows.append({'tag': 'scnr enemy weapons\\Jackal', 'field': 'Shielded Jackals (one-handed)',
                     'ok': True, 'reason': '%d Jackal locations given their shield back (variant '
                     'cleared / jackal_sniper -> %s)' % (reshielded, cnames[shielded].rsplit(chr(92), 1)[-1]
                                                          if shielded is not None else '?')})
    for w in sorted(missing):
        rows.append({'tag': 'scnr enemy weapons', 'field': 'Armed: ' + w.split('\\')[-1], 'ok': True,
                     'skip': True, 'reason': 'not in this level\'s weapon palette'})
    for enemy, w in sorted(unheld):
        rows.append({'tag': 'scnr enemy weapons\\' + enemy, 'field': 'Armed: ' + w.split('\\')[-1],
                     'ok': True, 'skip': True,
                     'reason': 'not handed out: the %s animation graph has no \'%s\' class in any mode '
                               'and none to copy it from, so they could not hold it'
                               % (enemy, (info.get(w) or {}).get('class'))})
    return rows, done


def _sorted_block(m, at, count, es, key):
    """Re-sort a relocated block's elements in place (Halo 2 'sort' blocks: modes, weapon
    classes and the weapon list are kept in ascending string-id order -- binary-searched)."""
    els = [bytes(m.data[at + i * es:at + (i + 1) * es]) for i in range(count)]
    els.sort(key=key)
    m.data[at:at + count * es] = b''.join(els)


def teach(m, hp, enemy, weapons, entry=None):
    """THE TEACH. A Halo 2 unit refuses a weapon whose class its graph lacks and spawns with its
    biped default (seen 2026-10-20: SAW Grunts -- the Grunt graph is any / missile / pistol /
    unarmed), and a mode without the class makes it drop the weapon there (fleeing Grunts and
    Jackals drew their backup plasma pistol: their 'flee' mode is pistol-only). Every mode of the
    enemy's graph that lacks the weapon's class but holds a donor class (TEACH: Grunts the fuel
    rod's two-handed 'missile' set first, else 'pistol'; Jackals and Drones 'pistol') gets a copy of
    the donor labelled with the weapon's class -- weapon types / actions / overlays SHARED by
    pointer, nothing duplicated -- in sorted position, and the graph's Weapon List gets the
    (type, class) pairs tool would have written. An approximation: the unit holds the rifle with
    the donor's poses."""
    rows = []
    gname, donors = entry or TEACH.get(enemy, (None, ()))
    want = {}
    for w in weapons:
        i = weapon_info(m, hp, w)
        if i and i['class'] not in ('unarmed', 'any'):
            want.setdefault(i['class_sid'], i['class'])
    if not want or not gname:
        return rows
    for gname in (gname,):
        t = dict(m.find_tags('jmad', gname)).get(gname)
        if t is None:
            continue
        modes = m.follow_all(t, [JMAD_MODES], [JMAD_MODE_ES], 'all')
        jobs, wl_new = [], []
        got, held = {}, set()           # class -> [modes that got it, donors used]; classes some mode has
        for md in modes:
            cls = m.follow_all(md, [MODE_CLASSES], [CLASS_ES], 'all')
            labels = [m.u32(c) for c in cls]
            by = {m.resolve_stringid(m.u32(c)): c for c in cls}
            new = []
            for sid in want:
                if sid in labels:
                    held.add(want[sid])
                    continue
                dname = next((d for d in CLASS_DONORS.get((enemy, want[sid]), donors) if d in by), None)
                if dname is None:
                    continue
                donor = by[dname]
                g = got.setdefault(want[sid], [0, []])
                g[0] += 1
                if dname not in g[1]:
                    g[1].append(dname)
                types = [m.u32(x) for x in m.follow_all(donor, [CLASS_TYPES], [TYPE_ES], 'all')]
                e = bytearray(m.data[donor:donor + CLASS_ES])
                struct.pack_into('<I', e, 0, sid)
                new.append(bytes(e))
                for ty in types:
                    if m.resolve_stringid(ty) != 'any':
                        wl_new.append((ty, sid))
            if new:
                jobs.append((md, MODE_CLASSES, CLASS_ES, new))
        # A class no mode has and no mode could be given: a unit holding such a weapon refuses it
        # (an Armed card is not handed out then -- holdable(); this is a unit that INHERITS the
        # weapon of another type's squad). Said, where it used to be passed over (review U8, B1).
        lost = sorted(c for c in want.values() if c not in got and c not in held)
        if lost:
            rows.append({'tag': 'jmad ' + gname, 'field': '%s teach: %s' % (enemy, '/'.join(lost)),
                         'ok': False,
                         'reason': 'no mode of this graph has the class and there is none to copy it '
                                   'from: a unit handed such a weapon cannot hold it'})
        if not jobs:
            continue
        wl = m.follow_all(t, [JMAD_WEAPON_LIST], [WL_ES], 'all')
        have = {(m.u32(e), m.u32(e + 4)) for e in wl}
        wl_add = [struct.pack('<II', a, b) for a, b in sorted(set(wl_new)) if (a, b) not in have]
        if wl_add:
            jobs.append((t, JMAD_WEAPON_LIST, WL_ES, wl_add))
        offs = m.grow_blocks(jobs)
        for (tb, bo, es, _n), off in zip(jobs, offs):
            _sorted_block(m, off, m.i32(tb + bo), es,
                          (lambda b: struct.unpack_from('<II', b, 0)) if bo == JMAD_WEAPON_LIST
                          else (lambda b: struct.unpack_from('<I', b, 0)[0]))
        # the classes ADDED and what each is a copy of -- it used to list the classes WANTED,
        # with the donors of the first of them
        rows.append({'tag': 'jmad ' + gname, 'field': '%s teach: %s' % (enemy, '/'.join(sorted(got))),
                     'ok': True, 'reason': '%s, weapon list +%d'
                     % ('; '.join('\'%s\' in %d modes (copy of %s)' % (c, n, ' / '.join(ds))
                                  for c, (n, ds) in sorted(got.items())), len(wl_add))})
    return rows


#: ALLIES HOLD EVERY WEAPON (user, 2026-10-25: 'so we can trade them to them'): the class teach
#: run on the ally graphs for every weapon in the level's palette, ports included. Marines lack
#: 'sword' and 'support' (Energy Blade, Brute Shot) -> a copy of their rifle set; allied Grunts
#: share the Grunt teach; Elites lack classes only in 'flight' -> pistol. Graphs are shared with
#: the enemy of the same species, which only matters for weapons an Armed card hands out.
ALLY_TEACH = {'Marine': (_G + 'marine' + chr(92) + 'marine', ('rifle', 'pistol')),
              'Grunt': TEACH['Grunt'],
              'Elite': (_G + 'elite' + chr(92) + 'elite', ('pistol', 'rifle'))}


def ally_teach(m, hp):
    """The class teach for every weapon in the level's palette on the ally graphs (ALLY_TEACH)."""
    base = hp._scnr_base(m)
    weapons = sorted({w for w in palette(m, hp, base) if w})
    # mounted turrets ('fixed' class) cannot be traded: leave them out
    weapons = [w for w in weapons if (weapon_info(m, hp, w) or {}).get('class') != 'fixed']
    rows = []
    for who, entry in ALLY_TEACH.items():
        for r in teach(m, hp, who, weapons, entry=entry):
            r['field'] = 'Ally ' + r['field']
            rows.append(r)
    return rows


def teach_type(m, hp, enemy, weapons):
    """The type teach (TEACH_TYPE) for the two-handed weapons handed to `enemy`."""
    rows = []
    gname, dclass, dtype = TEACH_TYPE.get(enemy, (None, None, None))
    if not gname:
        return rows
    t = dict(m.find_tags('jmad', gname)).get(gname)
    if t is None:
        return rows
    want = []
    for w in weapons:
        i = weapon_info(m, hp, w)
        if two_handed(i) and i['class'] not in ('unarmed', 'any', dclass):
            want.append((i['class_sid'], m.u32(dict(m.find_tags('weap', w))[w] + WEAP_CLASS + 4),
                         i['name']))
    if not want:
        return rows
    per_class, wl_new, modes_hit = {}, [], 0       # one grow job per class element
    for md in m.follow_all(t, [JMAD_MODES], [JMAD_MODE_ES], 'all'):
        cls = {m.u32(c): c for c in m.follow_all(md, [MODE_CLASSES], [CLASS_ES], 'all')}
        donor_cls = next((c for sid, c in cls.items() if m.resolve_stringid(sid) == dclass), None)
        if donor_cls is None:
            continue
        donor = next((x for x in m.follow_all(donor_cls, [CLASS_TYPES], [TYPE_ES], 'all')
                      if m.resolve_stringid(m.u32(x)) == dtype), None)
        if donor is None:
            continue
        hit = False
        for csid, nsid, _n in want:
            c = cls.get(csid)
            if c is None:
                continue
            if nsid in [m.u32(x) for x in m.follow_all(c, [CLASS_TYPES], [TYPE_ES], 'all')]:
                continue
            e = bytearray(m.data[donor:donor + TYPE_ES])
            struct.pack_into('<I', e, 0, nsid)
            if bytes(e) not in per_class.setdefault(c, []):
                per_class[c].append(bytes(e))
            wl_new.append((nsid, csid))
            hit = True
        modes_hit += hit
    jobs = [(c, CLASS_TYPES, TYPE_ES, els) for c, els in per_class.items()]
    if not jobs:
        return rows
    wl = m.follow_all(t, [JMAD_WEAPON_LIST], [WL_ES], 'all')
    have = {(m.u32(e), m.u32(e + 4)) for e in wl}
    wl_add = [struct.pack('<II', a, b) for a, b in sorted(set(wl_new)) if (a, b) not in have]
    if wl_add:
        jobs.append((t, JMAD_WEAPON_LIST, WL_ES, wl_add))
    offs = m.grow_blocks(jobs)
    for (tb, bo, es, _n), off in zip(jobs, offs):
        _sorted_block(m, off, m.i32(tb + bo), es,
                      (lambda b: struct.unpack_from('<II', b, 0)) if bo == JMAD_WEAPON_LIST
                      else (lambda b: struct.unpack_from('<I', b, 0)[0]))
    rows.append({'tag': 'jmad ' + gname, 'field': '%s type teach: %s' % (
        enemy, '/'.join(sorted({n for _c, _s, n in want}))), 'ok': True,
        'reason': '%d modes: the %s set (%s %s) as the weapon\'s type, weapon list +%d'
        % (modes_hit, enemy, dclass, dtype, len(wl_add))})
    return rows


#: THE ACTION TEACH (Plasma Launcher B6 Armed test 4i, 2026-12-01; user: close enemies 'refuse
#: to do anything until they die' -- no melee): the Elite graph's 'missile' class (stock Halo 2:
#: the Rocket Launcher, which no Elite carries) is a full combat set with NO 'melee' -- Elites melee
#: in pistol / rifle / support / dual. A unit without the action cannot melee. Every mode where the
#: weapon's class type 'any' lacks one of the labels gets the donor class's 'any' entry for it (the
#: support set first: the two-handed heavy stance), pointing at the donor's animation in the same
#: graph. Brutes need none (their missile IS the support copy); Grunts / Jackals / Drones melee
#: only in their 'melee' class in stock Halo 2 either.
ACTION_TEACH = {('Elite', 'missile'): (_G + 'elite' + chr(92) + 'elite', ('support', 'rifle'), ('melee',))}
TYPE_ACTIONS, ACTION_ES = 0x4, 0x8                      # Weapon Type > Actions (label sid, graph, animation)


def teach_actions(m, hp, enemy, weapons):
    """The action teach (ACTION_TEACH) for the weapons handed to `enemy`."""
    rows = []
    for w in weapons:
        i = weapon_info(m, hp, w)
        if not i:
            continue
        spec = ACTION_TEACH.get((enemy, i['class']))
        if not spec or any(r.get('_class') == i['class'] for r in rows):
            continue
        gname, donors, labels = spec
        t = dict(m.find_tags('jmad', gname)).get(gname)
        if t is None:
            continue
        jobs, added = [], set()
        for md in m.follow_all(t, [JMAD_MODES], [JMAD_MODE_ES], 'all'):
            cls = {m.resolve_stringid(m.u32(c)): c for c in m.follow_all(md, [MODE_CLASSES], [CLASS_ES], 'all')}

            def any_type(c):
                return next((x for x in m.follow_all(c, [CLASS_TYPES], [TYPE_ES], 'all')
                             if m.resolve_stringid(m.u32(x)) == 'any'), None)
            target = any_type(cls[i['class']]) if i['class'] in cls else None
            if target is None:
                continue
            have = {m.resolve_stringid(m.u32(a)) for a in m.follow_all(target, [TYPE_ACTIONS], [ACTION_ES], 'all')}
            new = []
            for lab in labels:
                if lab in have:
                    continue
                for d in donors:
                    dt = any_type(cls[d]) if d in cls else None
                    src = next((a for a in (m.follow_all(dt, [TYPE_ACTIONS], [ACTION_ES], 'all') if dt else ())
                                if m.resolve_stringid(m.u32(a)) == lab), None)
                    if src is not None:
                        new.append(bytes(m.data[src:src + ACTION_ES]))
                        added.add('%s:%s<-%s' % (m.resolve_stringid(m.u32(md)), lab, d))
                        break
            if new:
                jobs.append((target, TYPE_ACTIONS, ACTION_ES, new))
        if not jobs:
            continue
        offs = m.grow_blocks(jobs)
        for (tb, bo, es, _n), off in zip(jobs, offs):
            _sorted_block(m, off, m.i32(tb + bo), es, lambda b: struct.unpack_from('<I', b, 0)[0])
        rows.append({'tag': 'jmad ' + gname, 'field': '%s action teach: %s' % (enemy, i['class']),
                     'ok': True, '_class': i['class'],
                     'reason': '%d modes: %s' % (len(jobs), ', '.join(sorted(added)))})
    for r in rows:
        r.pop('_class', None)
    return rows


def _grunt_halves(m, hp, w, i):
    """(ai\\generic's Firing Pattern Properties element for `w`, its patterns at HALF rate, why
    not) -- what grunt_rates copies onto the Grunt characters, or the reason there is nothing
    to copy. `i`: weapon_info of `w`. Shared with own_row_sources (review N12)."""
    _pe, pats, fe = entry(m, hp, w, with_fpp=True)
    if fe is None or not pats:
        return None, [], 'no ai\\generic firing patterns in this map'
    halves = []
    for p in pats:
        r = struct.unpack_from('<f', m.data, p)[0] or (i['rate'] or 0.0)
        e = bytearray(m.data[p:p + PAT_ES])
        struct.pack_into('<f', e, 0, r / 2.0)
        halves.append(bytes(e))
    if not halves or not struct.unpack_from('<f', halves[0], 0)[0]:
        return None, [], 'no rate to halve'
    return fe, halves, None


def grunt_rates(m, hp, weapons):
    """THE GRUNT HALF RATE (user rule): every Grunt character in the map gets its OWN Firing
    Pattern Properties entry for each two-handed, non-heavy weapon handed to Grunts -- ai\\generic's
    two patterns with Rate Of Fire = half (the pattern's own rate, or the weapon's barrel rate
    where the pattern says 0 = 'the weapon's own'). Halo 2 resolves firing data per weapon up the
    parent chain (stock Grunts carry needlers with only a plasma-pistol entry of their own), so
    the other weapons keep ai\\generic's."""
    rows = []
    grunts =[(n, t) for n, t in m.find_tags('char', 'objects\\characters\\*')
              if enemy_of(n) == 'Grunt']
    for w in weapons:
        i = weapon_info(m, hp, w)
        if not grunt_half(i):
            continue
        fe, halves, why = _grunt_halves(m, hp, w, i)
        if why:
            rows.append({'tag': 'char grunt', 'field': 'Grunt half rate: ' + w.split('\\')[-1],
                         'ok': False, 'reason': why})
            continue
        n = 0
        for cname, ct in grunts:
            own = m.follow_all(ct, [FPP], [FPP_ES], 'all')
            hit = next((e for e in own if (hp._tag_name_by_id(m, m.u32(e + FPP_W)) or '').lower()
                        == w.lower()), None)
            if hit is not None:
                for k, p in enumerate(m.follow_all(hit, [FPP_PAT], [PAT_ES], 'all')[:len(halves)]):
                    m.data[p:p + PAT_ES] = halves[k]
                n += 1
                continue
            el = bytearray(m.data[fe:fe + FPP_ES])
            struct.pack_into('<iI', el, FPP_PAT, 0, 0)      # patterns: grown below
            count = m.i32(ct + FPP)
            off = m.grow_block(ct, FPP, FPP_ES, [bytes(el)])
            m.grow_block(off + count * FPP_ES, FPP_PAT, PAT_ES, halves)
            n += 1
        rows.append({'tag': 'char grunt*', 'field': 'Grunt half rate: ' + w.split('\\')[-1],
                     'ok': True, 'reason': '%d Grunt characters, rate %s' % (
                         n, ' / '.join('%.3g' % struct.unpack_from('<f', h, 0)[0] for h in halves))})
    return rows


def own_row_sources(m, hp):
    """{enemy: {weapon tag path (lower case): {block name: the row an Armed card copies}}}
    for Halo 2 -- see h3_enemy_weapons.own_row_sources for what asks and for the shape.
    Reads only. Asked about the weapons the Armed cards hand out at all (eligible_weapons)
    that the species can hold (holdable, NOT_HELD).

    'Weapons Properties', the aim row: species_skill gives every Grunt and Jackal character
    without a row for the weapon ai\\generic's, scaled -- where the species has a signature
    to scale by (skill_ratios) and generic holds the weapon. A Jackal gets it for a weapon
    he crouches to shoot (must_crouch) with or without a signature (review N15).
    'Firing Pattern Properties', the firing row, Grunts only: grunt_rates gives every Grunt
    character one at half rate, for a two-handed weapon that is no heavy support
    (grunt_half), where generic has patterns to copy and a rate to halve (_grunt_halves).
    Both only once a unit of the species has really been handed the weapon, which is a
    share of the level's units and not known here. Nothing on a map without a character of
    the species (Quarantine Zone and The Great Journey hold no Grunt)."""
    base = hp._scnr_base(m)
    can = {w.lower() for w in eligible_weapons()}
    chars = {e: [(n, t) for n, t in m.find_tags('char', _C + '*') if enemy_of(n) == e]
             for e in SKILL_SPECIES}
    ratios = {e: (skill_ratios(m, hp, e) if chars[e] else {}) for e in SKILL_SPECIES}
    out = {}
    for w in palette(m, hp, base):
        if not w or w.lower() not in can:
            continue
        i = weapon_info(m, hp, w)
        for enemy in sorted(SKILL_SPECIES):
            if not (ratios[enemy] or must_crouch(enemy, i)) \
                    or w.lower() in NOT_HELD.get(enemy, ()) or not holdable(m, hp, enemy, i):
                continue
            gen_pe, _p = entry(m, hp, w)
            if gen_pe is not None and any(_own_props(m, hp, ct, w) is None
                                          for _n, ct in chars[enemy]):
                out.setdefault(enemy, {}).setdefault(w.lower(), {})['Weapons Properties'] = gen_pe
        if chars['Grunt'] and grunt_half(i) and w.lower() not in NOT_HELD.get('Grunt', ()) \
                and holdable(m, hp, 'Grunt', i):
            fe, _halves, why = _grunt_halves(m, hp, w, i)
            if not why:
                out.setdefault('Grunt', {}).setdefault(w.lower(), {})['Firing Pattern Properties'] = fe
    return out


def profiles():
    try:
        with open(PROFILE_FILE, encoding='utf-8') as fh:
            return json.load(fh).get(GAME) or {}
    except (OSError, ValueError):
        return {}


#: stock infantry weapons with BOTH ai\generic entries in Halo 2 (H2EK generic.character,
#: 2026-10-20; the disintegrator has Weapons Properties only, vehicle / Sentinel guns are no cards)
STOCK = tuple('objects\\weapons\\' + w for w in (
    'rifle\\battle_rifle\\battle_rifle', 'rifle\\shotgun\\shotgun', 'rifle\\smg\\smg',
    'rifle\\beam_rifle\\beam_rifle', 'support_high\\flak_cannon\\flak_cannon',
    'pistol\\plasma_pistol\\plasma_pistol', 'pistol\\needler\\needler', 'pistol\\magnum\\magnum',
    'support_high\\rocket_launcher\\rocket_launcher', 'support_low\\brute_shot\\brute_shot',
    'melee\\energy_blade\\energy_blade', 'rifle\\brute_plasma_rifle\\brute_plasma_rifle',
    'rifle\\covenant_carbine\\covenant_carbine', 'rifle\\sniper_rifle\\sniper_rifle',
    'rifle\\plasma_rifle\\plasma_rifle'))


def eligible_weapons():
    """Weapon tags an Armed card may hand out in Halo 2: firing data exists for them (stock, or
    a port whose entry h2_ai_firing wrote -- recorded in ai_firing_profiles.json['Halo 2'])."""
    return list(STOCK) + sorted(w for w in profiles() if w not in STOCK)


def entry(m, hp, weapon, char='ai\\generic', with_fpp=False):
    """(props element, [pattern elements]) of `weapon` in the map's ai\\generic, or (None, []);
    with_fpp: (props, patterns, its Firing Pattern Properties element)."""
    hit = dict(m.find_tags('char', char)).get(char)
    if hit is None:
        return (None, [], None) if with_fpp else (None, [])
    want = weapon.lower()
    pe = None
    for e in m.follow_all(hit, [PROPS], [PROPS_ES], 'all'):
        if (hp._tag_name_by_id(m, m.u32(e + PROPS_W)) or '').lower() == want:
            pe = e
            break
    pats, fe = [], None
    for e in m.follow_all(hit, [FPP], [FPP_ES], 'all'):
        if (hp._tag_name_by_id(m, m.u32(e + FPP_W)) or '').lower() == want:
            pats, fe = m.follow_all(e, [FPP_PAT], [PAT_ES], 'all'), e
            break
    return (pe, pats, fe) if with_fpp else (pe, pats)


def balance(m, hp, registry, weapons):
    """Write the Balanced AI rows of each weapon in `weapons` into the map's ai\\generic."""
    rows = []
    plugin = registry.get('char') if registry else None
    profs = profiles()
    for w in weapons or ():
        prof = profs.get(w)
        if not prof or not (prof.get('balanced_props') or prof.get('balanced_patterns')):
            continue
        pe, pats = entry(m, hp, w)
        if pe is None or not pats or plugin is None:
            rows.append({'tag': 'char ai\\generic', 'field': 'Balanced AI: ' + w.split('\\')[-1],
                         'ok': False, 'reason': 'no ai\\generic entry in this map'})
            continue
        fields = {(tuple(f['block_chain']), f['name']): f for f in plugin.fields}
        n = 0
        for name, v in (prof.get('balanced_props') or {}).items():
            f = fields[(('Weapons Properties',), name)]
            _put(m, pe + f['offset'], f['type'], v)
            n += 1
        for k, row in enumerate(prof.get('balanced_patterns') or ()):
            for name, v in (row or {}).items():
                f = fields[(('Firing Pattern Properties', 'Firing Patterns'), name)]
                for p in (pats[k:k + 1] if k < len(pats) else ()):
                    _put(m, p + f['offset'], f['type'], v)
                    n += 1
        rows.append({'tag': 'char ai\\generic', 'field': 'Balanced AI: ' + w.split('\\')[-1],
                     'ok': True, 'reason': '%d fields' % n})
    return rows


def _put(m, at, ftype, v):
    fmt = {'float32': '<f', 'degree': '<f', 'int16': '<h', 'enum16': '<H'}[ftype]
    struct.pack_into(fmt, m.data, at, int(round(v)) if fmt in ('<h', '<H') else v)


#: THE SPECIES SKILL RULE in Halo 2 (user, Halo 1 2026-10-14; Halo 2 2026-10-20). Halo 2 has no
#: per-species aim block: a species' skill is its OWN Weapons Properties entry for its signature
#: weapon, beside ai\generic's for the same weapon -- the Grunt's plasma pistol aims at about half
#: generic's accuracy bounds (Legendary 0.2-0.5 vs 0.6-1.0), takes 3-6x the accuracy time and waits
#: 3 s to surprise-fire (generic 1); the Jackal's equals generic's but waits 2 s. Each field below =
#: ai\generic's entry for the weapon handed out x (species' own / generic) for the signature
#: weapon, where generic's is not 0; bounds capped at 1. (cache offsets in the 0xCC element)
SKILL_FIELDS = (('First Burst Delay Time', 0x48), ('First Burst Delay Time Max', 0x4C),
                ('Surprise Delay Time', 0x50), ('Surprise Fire-Wildly Time', 0x54),
                ('Normal Accuracy Bounds', 0x98), ('Normal Accuracy Bounds Max', 0x9C),
                ('Normal Accuracy Time', 0xA0), ('Heroic Accuracy Bounds', 0xA4),
                ('Heroic Accuracy Bounds Max', 0xA8), ('Heroic Accuracy Time', 0xAC),
                ('Legendary Accuracy Bounds', 0xB0), ('Legendary Accuracy Bounds Max', 0xB4),
                ('Legendary Accuracy Time', 0xB8))
BOUNDS = (0x98, 0x9C, 0xA4, 0xA8, 0xB0, 0xB4)
_C = 'objects' + chr(92) + 'characters' + chr(92)
SKILL_SPECIES = {'Grunt': (_C + 'grunt' + chr(92) + 'ai' + chr(92) + 'grunt',
                           'objects' + chr(92) + 'weapons' + chr(92) + 'pistol' + chr(92) +
                           'plasma_pistol' + chr(92) + 'plasma_pistol'),
                 'Jackal': (_C + 'jackal' + chr(92) + 'ai' + chr(92) + 'jackal',
                            'objects' + chr(92) + 'weapons' + chr(92) + 'pistol' + chr(92) +
                            'plasma_pistol' + chr(92) + 'plasma_pistol')}


def _own_props(m, hp, ct, weapon):
    for e in m.follow_all(ct, [PROPS], [PROPS_ES], 'all'):
        if (hp._tag_name_by_id(m, m.u32(e + PROPS_W)) or '').lower() == weapon.lower():
            return e
    return None


def skill_ratios(m, hp, enemy):
    """{offset: ratio} of a species' signature entry over ai\\generic's, or {} (no signature)."""
    base, sig = SKILL_SPECIES.get(enemy, (None, None))
    ct = dict(m.find_tags('char', base)).get(base) if base else None
    gen_pe, _p = entry(m, hp, sig) if sig else (None, [])
    own = _own_props(m, hp, ct, sig) if ct is not None else None
    if own is None or gen_pe is None:
        return {}
    out = {}
    for _n, off in SKILL_FIELDS:
        g = struct.unpack_from('<f', m.data, gen_pe + off)[0]
        o = struct.unpack_from('<f', m.data, own + off)[0]
        # the species writing 0 (the Grunt's first-burst delay) is no skill data: skipped
        if g > 0 and o > 0 and abs(o - g) > 1e-6:
            out[off] = o / g
    return out


def species_skill(m, hp, done):
    """Every Grunt / Jackal character in the map gets its own Weapons Properties entry for each
    weapon handed to that species (none of its own yet): ai\\generic's, skill fields scaled.

    A JACKAL's entry for a two-handed weapon also carries 'Must Crouch To Shoot' (must_crouch,
    review N15). `done` counts a unit under ITS OWN type, a Jackal location that takes its
    squad's weapon included, so every Jackal the pass arms is covered. And the entry does
    not hang on the skill data: where the species has no signature to scale by (skill_ratios
    empty -- no level as shipped: every one with a Jackal character holds the Jackal's own
    Plasma Pistol entry) the Jackal still gets ai\\generic's entry, unscaled, for the flag to
    sit in. Left without one: a weapon ai\\generic has no entry for (no Armed card hands one
    out: eligible_weapons)."""
    rows = []
    for enemy in sorted(SKILL_SPECIES):
        weapons = sorted((done or {}).get(enemy) or ())
        ratios = skill_ratios(m, hp, enemy) if weapons else {}
        crouch = {w: enemy in CROUCH_SPECIES and must_crouch(enemy, weapon_info(m, hp, w))
                  for w in weapons}
        if not ratios and not any(crouch.values()):
            continue
        chars = [(n, t) for n, t in m.find_tags('char', _C + '*') if enemy_of(n) == enemy]
        for w in weapons:
            if not ratios and not crouch[w]:
                continue
            gen_pe, _p = entry(m, hp, w)
            if gen_pe is None:
                continue
            el = bytearray(m.data[gen_pe:gen_pe + PROPS_ES])
            for off, r in ratios.items():
                v = struct.unpack_from('<f', el, off)[0] * r
                struct.pack_into('<f', el, off, min(v, 1.0) if off in BOUNDS else v)
            if crouch[w]:
                struct.pack_into('<I', el, PROPS_FLAGS,
                                 struct.unpack_from('<I', el, PROPS_FLAGS)[0] | MUST_CROUCH)
            n = 0
            for _cn, ct in chars:
                if _own_props(m, hp, ct, w) is not None:
                    continue                 # the species' own data for this weapon wins
                m.grow_block(ct, PROPS, PROPS_ES, [bytes(el)])
                n += 1
            names = {off: nm for nm, off in SKILL_FIELDS}
            said = ['%s x%.2f' % (names[o].replace('Accuracy ', 'acc ').replace(' Bounds', ''), r)
                    for o, r in sorted(ratios.items())]
            if crouch[w]:
                said.append('crouches to shoot (two-handed)')
            rows.append({'tag': 'char ' + enemy.lower() + '*', 'field': 'Species skill: ' + w.split(chr(92))[-1],
                         'ok': True, 'reason': '%d %s characters; %s' % (n, enemy, ', '.join(said))})
    return rows



# Melee weapons need their wielders to close in: without this hammer AI stands off and swings
# at air. Species-wide fields, so a species only takes them on a level where this patch handed
# it the weapon (2026-10-31; values from the Gravity Hammer's Armed tests, the Marine's user-tuned).
CLOSE_IN = ('objects' + chr(92) + 'weapons' + chr(92) + 'melee' + chr(92) + 'gravity_hammer_port'
            + chr(92) + 'gravity_hammer_port',)
CHARGE = (0x7C, 0x40)                                  # character Charge Properties
CHARGE_FIELDS = (('Consider', 0x4), ('Chance', 0x8), ('Attack', 0xC), ('Abort', 0x10),
                 ('Timeout', 0x14), ('Delay', 0x18))
CHARGE_VALUES = {'Consider': 8.0, 'Chance': 1.0, 'Attack': 1.5, 'Abort': 12.0, 'Timeout': 8.0}
MARINE_CHARGE = {'Consider': 15.0, 'Chance': 1.0, 'Attack': 1.5, 'Abort': 20.0, 'Timeout': 15.0,
                 'Delay': 0.5}
STYLE_ATTITUDE, STYLE_ENGAGE, MELEE_CHARGE = 0x24, 0x28, (0x38, 16)
MELEE_CHARGE_STYLES = {'Grunt': 'grunt', 'Jackal': 'jackal', 'Bugger': 'bugger', 'Marine': 'marine'}
GENERIC = 'ai' + chr(92) + 'generic'


def close_in(m, hp, done):
    """Give every species handed a CLOSE_IN weapon the charge rule. A species whose characters own
    no Charge Properties (Grunts, Jackals, Drones) reads ai\\generic's, so that goes too, and with
    it every other character without its own -- never brute_tartarus, who is left out of NEVER's
    types by enemy_of, and whose own rows stay his."""
    rows = []
    armed = sorted(e for e, w in done.items()
                   if {x.lower() for x in w} & {c.lower() for c in CLOSE_IN})
    if not armed:
        return rows
    chars = list(m.tags_of_class('char'))
    written, generic = set(), False
    for enemy in armed:
        values = MARINE_CHARGE if enemy == 'Marine' else CHARGE_VALUES
        for t in chars:
            if enemy_of(t['name']) != enemy:
                continue
            own = m.follow_all(t['base'], [CHARGE[0]], [CHARGE[1]], 'all')
            generic = generic or not own
            for e in own:
                for field, off in CHARGE_FIELDS:
                    if field in values:
                        struct.pack_into('<f', m.data, e + off, values[field])
            if own:
                written.add(t['name'].rsplit(chr(92), 1)[-1])
    if generic:
        for t in chars:
            if t['name'] == GENERIC:
                for e in m.follow_all(t['base'], [CHARGE[0]], [CHARGE[1]], 'all'):
                    for field, off in CHARGE_FIELDS:
                        if field in CHARGE_VALUES:
                            struct.pack_into('<f', m.data, e + off, CHARGE_VALUES[field])
                written.add('ai' + chr(92) + 'generic')
    styles = [MELEE_CHARGE_STYLES[e] for e in armed if e in MELEE_CHARGE_STYLES]
    off, bit = MELEE_CHARGE
    for t in m.tags_of_class('styl'):
        name = t['name'] or ''
        if any(s in name for s in styles):
            v = struct.unpack_from('<I', m.data, t['base'] + off)[0]
            struct.pack_into('<I', m.data, t['base'] + off, v | (1 << bit))
        if 'Marine' in armed and 'marine' in name:
            struct.pack_into('<H', m.data, t['base'] + STYLE_ATTITUDE, 2)
            m.data[t['base'] + STYLE_ENGAGE] = 3                    # an enum8
    rows.append({'field': 'melee charge', 'ok': True, 'old': ', '.join(armed),
                 'new': 'charge rule on ' + ', '.join(sorted(written))})
    return rows


def apply(m, hp, spec, registry=None, salt=None):
    """The patch pass: Armed cards (Jackals shieldless with two-handed weapons), the Grunt teach
    and half rate for what Grunts were handed, the species skill (Grunt / Jackal own entries;
    the Jackal's for a two-handed weapon makes him crouch to shoot),
    then the Balanced AI rows of switched-on ports
    (before the Grunt copies, so the Grunt entries carry the balanced values too)."""
    rows, done = arm(m, hp, (spec or {}).get('cards') or {}, salt=salt)
    if (spec or {}).get('cards'):
        rows += balance(m, hp, registry, (spec or {}).get('balanced'))
    for enemy in sorted(TEACH):
        if done.get(enemy):
            rows += teach(m, hp, enemy, sorted(done[enemy]))
    # MARINES have no TEACH entry: their graph gets `support` and `sword` (Brute Shot, Energy
    # Blade) only from the ally teach below, which is an OPTION ('Allies can hold every weapon').
    # With it off, the Ally card handed them a weapon no mode of their graph holds, under an ok
    # row. So what the card handed out is taught here whatever the option says -- those weapons
    # only: the option's own teach covers the whole palette, which is the trading feature and
    # stays the user's switch (review U8, B2).
    if done.get('Marine') and not (spec or {}).get('allies'):
        rows += teach(m, hp, 'Marine', sorted(done['Marine']), entry=ALLY_TEACH['Marine'])
    for enemy in sorted(TEACH_TYPE):
        if done.get(enemy):
            rows += teach_type(m, hp, enemy, sorted(done[enemy]))
    for enemy in sorted({e for e, _c in ACTION_TEACH}):
        if done.get(enemy):
            rows += teach_actions(m, hp, enemy, sorted(done[enemy]))
    if done.get('Grunt'):
        rows += grunt_rates(m, hp, sorted(done['Grunt']))
    rows += species_skill(m, hp, done)
    rows += close_in(m, hp, done)
    if (spec or {}).get('allies'):
        rows += ally_teach(m, hp)
    for r in rows:              # the patch log's results view names every row by its effect
        r.setdefault('effect', 'enemy weapons')
    return rows
