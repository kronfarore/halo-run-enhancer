"""Write a per-pick default `"step"` into every halo.json card target (card-stacking).

A card's magnitude used to be typed by hand and raised by hand each time the card was
drawn again. From card-stacking on, a target carries the op ONE pick applies ("*1.2",
"+1") and the patcher applies it once per pick, LINEARLY: *1.2 picked 3 times is
*1.6, +1 picked 3 times is +3.

Rules (user, 2026-09-27), in priority order:
  size       general cards 10% per pick (General Modifiers, cards on ai\\generic,
             Friend cards), specific cards 20%.
  direction  player-side cards step towards EASIER, enemy-side towards HARDER, read
             from harder_when / easier_when (target, then card). Without either, the
             direction the finished run's preset moved the field; failing that a
             guess (increase), reported.
  form       multiplicative where the rule applies. Where the preset ADDED, SUBTRACTED
             or SET the field, the rule cannot apply: the step is the preset value
             divided by the number of times the card was picked in the run.
  skipped    choice / set / derived / swap / sprint / follows_choice rows, and targets
             that are per-game variant dicts.

usage: card_steps.py [--write] [--presets F:\\magnitude_presets.json] [--run F:\\Run1.run]
Existing "step" keys are never overwritten (they are the user's overrides).
"""
import collections
import io
import json
import os
import sys

TOOL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [TOOL, os.path.dirname(os.path.abspath(__file__))]
import json_spans
import halo_map as hm
import halo_patch as hp

HALO_JSON = os.path.join(TOOL, 'halo.json')
GAMES = ['Halo 1', 'Halo 2', 'Halo 3', 'Halo 3: ODST', 'Halo Reach', 'Halo 4']
SKIP_KEYS = ('choice', 'set', 'derived', 'map_swap', 'map_equip', 'sprint',
             'follows_choice', 'equip_drop', 'ignore')
PLAYER_SIDE = ('Player Modifiers', 'Equipment', 'Friend modifiers')
GENERAL_SECTIONS = ('General Modifiers', 'General modifiers')
LOWER_IS_BETTER = ('time', 'delay', 'error', 'penalty', 'cooldown', 'spread', 'noise',
                   'timeout', 'heat', 'recovery', 'deviation', 'wind', 'drain',
                   # a period is the time between two events ('Shield Boost Period');
                   # 'Spew Frequency' is one too, whatever it is called: 'Min/max time
                   # between spawning each infection form' (review U5 EN5)
                   'period', 'spew frequency',
                   # the battery a round costs ('Age Generated Per Round', 'Campaign Age
                   # Generated Per Round'): less of it helps its holder
                   'age generated')
# ... but NOT these, although they hold one of the words above: heat LOSS is the cooling
# rate ('Heat Loss Per Second', 'Overheated Heat Loss Per Second'), and more of it helps
# its holder. The user, 2026-12-29: "Heat Loss should be higher to help and Age Per Round
# lower to benefit the player." The guess by name had read 'heat' and stepped the cooling
# down, and had no word for the battery cost and stepped it up: 70 of 99 rows, turned by
# review N1 (2026-12-30).
HIGHER_IS_BETTER = ('heat loss',)


def lower_is_better(field_json):
    """The guess by NAME, for a row with no direction key and no preset to go by: does its
    holder gain when this field goes down? `field_json`: the row's field, dumped and lowered."""
    if any(w in field_json for w in HIGHER_IS_BETTER):
        return False
    return any(w in field_json for w in LOWER_IS_BETTER)


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def resolve(v, game):
    if not isinstance(v, dict):
        return v
    if game in v:
        return v[game]
    if 'default' in v:
        return v['default']
    for g in reversed(GAMES[:GAMES.index(game)]):
        if g in v:
            return v[g]
    return None


def card_games(card):
    g = card.get('game') or card.get('games')
    if isinstance(g, str):
        return [g]
    return list(g) if g else list(GAMES)


def fmt(x):
    return ('%.4f' % x).rstrip('0').rstrip('.')


def main():
    text = io.open(HALO_JSON, encoding='utf-8').read()
    doc = json.loads(text)
    presets = json.load(io.open(arg('--presets', r'F:\magnitude_presets.json'), encoding='utf-8'))
    run = json.load(io.open(arg('--run', r'F:\Run1.run'), encoding='utf-8'))
    counts = {}
    for e in hp.collect_effects(run['rounds']):
        tags = e['tag'] if isinstance(e['tag'], dict) else {'*': e['tag']}
        for v in tags.values():
            counts[(v, e['name'])] = e['count']

    def card_at(path):
        n = doc
        for k in path:
            n = n[k]
        return n

    edits, report = [], collections.Counter()
    lines = []
    for path, s, e, game_key in json_spans.target_spans_keyed(text):
        t = json.loads(text[s:e])
        card = card_at(path)
        label = ' / '.join(str(p) for p in path[1:])
        if 'field' not in t or any(t.get(k) not in (None, False) for k in SKIP_KEYS):
            report['skipped'] += 1
            continue
        if t.get('step') is None and '(negative)' in json.dumps(t['field']).lower():
            # Stored as a negative number ('Maximum Right Turn (Negative)' = -175): a
            # factor below 1 RAISES it and shrinks what it measures, so neither a
            # direction key nor the name rule can be turned into a factor blindly --
            # 'decreased' was written as *0.8 and narrowed the turn (review U5 EN5).
            report['stored negative, no step written'] += 1
            lines.append('%-6s %-9s %-11s %-62s %-40s %s' % (
                'SIGNED', '-', 'by hand', label[:62], str(t['field'])[:40],
                'a negative number: *1.2 widens it'))
            continue
        side_player = path[0] in PLAYER_SIDE
        general = (path[1] in GENERAL_SECTIONS or path[0] == 'Friend modifiers'
                   or 'ai\\generic' in json.dumps(card.get('tag')))
        pct = 0.10 if general else 0.20
        # the finished run's preset for this card+field, any game, newest first
        pre, cnt = None, 1
        for g in reversed(card_games(card)):
            tag = resolve(t.get('tag') or card.get('tag'), g)
            fld = resolve(t['field'], g)
            if not isinstance(tag, str) or not isinstance(fld, str):
                continue
            v = presets.get('%s||%s||%s||%s' % (tag, path[-1], fld, g))
            po = hm.parse_operator(v) if isinstance(v, str) and v.strip() else None
            if po and not (po[0] == 'mul' and po[1] == 1.0) and not (
                    po[0] in ('add', 'sub') and po[1] == 0):
                pre = po
                cnt = counts.get((tag, path[-1]), 1) or 1
                break
        inherited = not (t.get('harder_when') or t.get('easier_when'))
        hw = t.get('harder_when') or card.get('harder_when')
        ew = t.get('easier_when') or card.get('easier_when')
        # A per-game direction is resolved for the games THIS ROW applies in: the key
        # of the per-game `targets` entry it sits in, else its own `games`, else the
        # card's. It used to be resolved for 'Halo 4' whatever the row, which answers
        # with the nearest earlier game's entry: the Halo 1 rows of seven 'Projectile
        # Error' cards ({"Halo 1": "decreased", "Halo 2": "increased"}) got Halo 2's
        # direction and were stepped *1.2, less accurate (review U5 EN1). Where the
        # row's games disagree no step is written: the row is reported, for a person.
        if game_key and game_key != 'default':
            row_games = [game_key]
        else:
            rg = t.get('games') or card_games(card)
            row_games = [g for g in ([rg] if isinstance(rg, str) else list(rg))
                         if g not in (t.get('skip_games') or ())]

        def one_direction(v):
            if not isinstance(v, dict):
                return v
            said = {resolve(v, g) for g in row_games if g in GAMES} - {None}
            return said.pop() if len(said) == 1 else ('PER-GAME' if said else None)
        hw, ew = one_direction(hw), one_direction(ew)
        if 'PER-GAME' in (hw, ew):
            report['per-game direction, no step written'] += 1
            lines.append('%-6s %-9s %-11s %-62s %-40s %s' % (
                'PERGAME', '-', 'by hand', label[:62], str(t['field'])[:40],
                'the direction differs between ' + ', '.join(row_games)))
            continue
        how = 'direction'
        if hw in ('increased', 'decreased') or ew in ('increased', 'decreased'):
            harder_up = (hw == 'increased') if hw else (ew == 'decreased')
            up = (not harder_up) if side_player else harder_up
        elif pre:
            op, val = pre
            up = (op == 'add' and val > 0) or (op == 'sub' and val < 0) or \
                 (op == 'mul' and val > 1) or op == 'set'
            how = 'preset'
        else:
            # Lower is better for whoever holds the card on times, delays, errors,
            # penalties, cooldowns, spread and noise; higher on everything else. The
            # holder is the player on player-side cards and the enemy on enemy cards,
            # and both want the field to move the way that helps THEM.
            f = json.dumps(t['field']).lower()
            lower_better = lower_is_better(f)
            up, how = (not lower_better), 'GUESS'
        if pre and pre[0] in ('add', 'sub'):
            per = abs(pre[1]) / cnt
            step = ('+' if up else '-') + fmt(per)
            form = 'preset/%d' % cnt
        elif pre and pre[0] == 'set':
            step = '=' + fmt(pre[1])
            form = 'preset set'
        else:
            step = '*' + fmt(1 + pct if up else 1 - pct)
            form = 'rule %d%%' % round(pct * 100)
        have = t.get('step')
        if have is None:
            edits.append((s, step))
        elif have != step:
            form += ' (kept %s)' % have
        report[how] += 1
        tail = ('preset ' + ('%s %s' % pre if pre else '')) if pre else ''
        if (how == 'direction' and inherited and up and have is None
                and lower_is_better(json.dumps(t['field']).lower())):
            # One card-level key over rows of opposite meaning: the Skirmisher's 'Body
            # Recharge' said 'increased' once, for the fraction, and its delay and
            # its time were stepped up with it (review U5 EN5). The step is still
            # proposed; the line says a person has to look.
            tail = (tail + '  ' if tail else '') + \
                'CHECK: the CARD\'s direction raises a time / delay / error on its holder\'s own card'
            report['card-level direction against the field name'] += 1
        lines.append('%-6s %-9s %-11s %-62s %-40s %s' % (
            how, step, form, label[:62], str(t['field'])[:40], tail))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'card_steps_report.txt')
    io.open(out, 'w', encoding='utf-8').write(
        'counts: %s\n\n' % dict(report) + '\n'.join(sorted(lines)) + '\n')
    print(dict(report), '->', out)
    if '--write' in sys.argv:
        for s, step in sorted(edits, reverse=True):
            text = text[:s + 1] + ' "step": "%s",' % step + text[s + 1:]
        json.loads(text)                   # still valid JSON
        io.open(HALO_JSON, 'w', encoding='utf-8', newline='').write(text)
        print('wrote %d steps into halo.json' % len(edits))


if __name__ == '__main__':
    main()
