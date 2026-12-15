r"""Step 10 of a Halo 2 port: its OWN sounds, CLASSIC (Opus 48 kHz, as the stock classic sounds),
and every tag that names a borrowed sound repointed (generalized from h2_saw_sounds.py, the SAW
2026-10-03/04 -- its notes stand: import = `sounds-single-layer <dir> <class>` then
`reimport-sounds-to-opus <dir>`; the VOLUME MARKER (port_volume) builds each sound a hair below
its gain so it owns its gestalt entry and the enhancer's knob can shift it).

The config's `sounds` section:
    weapon, fire_fx          the port's weapon and firing effect (kit-relative, with extension)
    audio                    the folder of source wavs (<audio>\<src>\*.wav)
    audio_key                port_volume.MARKER_DB key
    foley_module             a module with mix()/count()/RATE and cue lists ('foley:<CUES>[#a-b][@stretch]': #a-b = cues a..b alone, rebased to 0)
    sounds                   {own sound: (audio folder or 'foley:CUES', sound class)}
    repoint_fx, repoint_weapon   (the sound named now, the own sound) on the effect / the weapon,
                             or a list of such pairs
    graph_sounds, graph_sound_dir   ((donor sound, own sound), ...) on both FP graphs
    h3_bank                  {audio folder: [Halo 3 bank source folders]} -- rendered into
                             <audio> first (render_h3_bank; a Halo 3 source, the AR)
    h4_bank, wwise_bank      {audio folder: [Halo 4 Wwise event specs]} + the player bank -- the same for a
                             HALO 4 source (render_h4_bank, Halo 1's h4_event; the Storm Rifle, C1)
    split                    {piece folder: (source folder, start s, end s | None)} -- every take cut into
                             the same pieces (render_split; the DMR's reloads, cued per piece)
    h1_bank                  {audio folder: (Halo 1 classic bank path | None, opt)} -- the same for
                             a HALO 1 source (render_h1_bank: loop slices, silence; the Flamethrower)
    repoint_tags             [(tag, the sound named now, own sound)] -- any other tag
    gain, boost              per sound (dB)
    backup, graph_backup     first-run backups (E:)
The sound folder is the config's `reservations['sound_dir']`, the graphs its `fp_graph`.

    python h2_port_sounds.py <key> [--write]
"""
import argparse
import glob
import importlib
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import h2_tagref                                                    # noqa: E402
import port_volume                                                  # noqa: E402
import ports_h2                                                     # noqa: E402
from saw_port_sounds import boosted                                 # noqa: E402

H2EK = r'F:\SteamLibrary\steamapps\common\H2EK'
TAGS = os.path.join(H2EK, 'tags')
B = '\\'
# set from the config by setup()
SND_DIR = WEAPON = FIRE_FX = AUDIO = AUDIO_KEY = FOLEY = BACKUP = GRAPH_BACKUP = None
SOUNDS, GAIN, BOOST, REPOINT, GRAPHS = {}, {}, {}, [], []


def setup(key):
    global SND_DIR, WEAPON, FIRE_FX, AUDIO, AUDIO_KEY, FOLEY, BACKUP, GRAPH_BACKUP
    global SOUNDS, GAIN, BOOST, REPOINT, GRAPHS
    cfg = ports_h2.load(key)
    c, r = ports_h2.get(key, 'sounds'), cfg['reservations']
    SND_DIR, WEAPON, FIRE_FX = r['sound_dir'], c['weapon'], c['fire_fx']
    AUDIO = c.get('audio') or __import__('saw_port_sounds').AUDIO
    AUDIO_KEY, FOLEY = c['audio_key'], c.get('foley_module', 'saw_port_foley')
    SOUNDS, GAIN, BOOST = dict(c['sounds']), dict(c.get('gain', {})), dict(c.get('boost', {}))
    BACKUP, GRAPH_BACKUP = c['backup'], c['graph_backup']
    GRAPHS = [B.join(['objects', 'characters', sp, 'fp', r['fp_graph'] + '.model_animation_graph'])
              for sp in ports_h2.SPECIES]
    rp = []

    def pairs(v):
        # one (sound named now, own sound) or a LIST of them (the AR: fire + its distance layer;
        # dry fire + the pickup sound)
        return [] if not v else ([tuple(x) for x in v] if isinstance(v[0], (list, tuple)) else [tuple(v)])
    for old, new in pairs(c.get('repoint_fx')):
        rp.append((FIRE_FX, old, SND_DIR + B + new))
    for old, new in pairs(c.get('repoint_weapon')):
        rp.append((WEAPON, old, SND_DIR + B + new))
    # any other tag (the Flamethrower: its reloading effect, its flame's flyby)
    rp += [(t, old, SND_DIR + B + new) for t, old, new in c.get('repoint_tags', ())]
    rp += [(g, c['graph_sound_dir'] + s, SND_DIR + B + n) for g in GRAPHS
           for s, n in c.get('graph_sounds', ())]
    REPOINT = rp


def tool(*args):
    r = subprocess.run([os.path.join(H2EK, 'tool.exe')] + list(args), cwd=H2EK,
                       capture_output=True, text=True, errors='replace')
    return r.stdout + r.stderr


def read_tag(name):
    """(gain base, compression) of an own sound tag, through the kit's XML export. H2's
    export wants ABSOLUTE paths for both files (a relative output is written empty) and
    writes `<field name="gain base" type="real">-3.000000</field>`."""
    x = os.path.join(H2EK, 'temp', '_h2port_snd_%d.xml' % os.getpid())
    os.makedirs(os.path.dirname(x), exist_ok=True)
    if os.path.exists(x):
        os.remove(x)
    tool('export-tag-to-xml', os.path.join(TAGS, SND_DIR, name + '.sound'), x)
    txt = open(x, encoding='utf-8', errors='replace').read() if os.path.exists(x) else ''
    g = re.search(r'<field name="gain base"[^>]*>([^<]*)<', txt, re.I)
    c = re.findall(r'<field name="compression"[^>]*>([^<]*)<', txt, re.I)
    return (float(g.group(1)) if g else None), sorted(set(c))


def backup():
    if os.path.exists(BACKUP):
        print('backup exists: %s' % BACKUP)
        return
    for rel in (WEAPON, FIRE_FX):
        d = os.path.join(BACKUP, rel)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(os.path.join(TAGS, rel), d)
    print('backup: %s' % BACKUP)


def render_foley(name, cues_name, d):
    """One wav per variation set of the Halo 4 foley mix (48 kHz mono, as recorded)."""
    import wave
    import numpy as np
    foley = importlib.import_module(FOLEY)
    cues_name, _at, stretch = cues_name.partition('@')
    stretch = float(stretch or 1.0)
    cues_name, _h, part = cues_name.partition('#')
    cues = getattr(foley, cues_name)
    if part:
        # 'foley:RELOAD#5-6' (the SAW rework, 2026-10-23): ONE piece of a cue list -- cues a..b,
        # their frames rebased to the first -- for a graph that cues each piece at its own frame
        # (the frame then moves with a retimed animation; one whole-animation mix does not)
        a, _d, b = part.partition('-')
        piece = cues[int(a):int(b or a) + 1]
        cues = [(c[0], c[1] - piece[0][1]) + tuple(c[2:]) for c in piece]
    for k in range(foley.count(cues)):
        x = foley.mix(cues, k, stretch)
        if np.abs(x).max() > 0.95:
            x = 0.95 * np.tanh(x / 0.95)
        with wave.open(os.path.join(d, '%s_%d.wav' % (name, k + 1)), 'wb') as o:
            o.setnchannels(1)
            o.setsampwidth(2)
            o.setframerate(foley.RATE)
            o.writeframes(np.clip(np.round(x * 32767), -32768, 32767).astype(np.int16).tobytes())


def render_h3_bank(c):
    """`h3_bank` {sound folder under AUDIO: [Halo 3 bank folders]} (the AR, wave-A pilot,
    2026-10-20): every permutation of a HALO 3 sound decoded from MCC's halo3 sfx.fsb by its
    source folder (h1_port_sounds.h3_index / decode, Halo 1 wave A's), resampled to 48 kHz
    mono at its NATIVE level (peaks soft-limited at 0.95), one wav each -- several folders
    mixed permutation k with permutation k. Written fresh every run."""
    import wave
    import numpy as np
    import h1_port_sounds as P
    import h1_saw_tone as tone
    P.use_bank({'bank': c.get('bank')})     # `bank`: another MCC game's sfx.fsb (haloreach, the DMR)
    idx = P.h3_index()
    for name, folders in c['h3_bank'].items():
        sets = []
        for f in folders:
            subs = idx.get(f.lower().rstrip('\\') + '\\')
            if not subs:
                raise SystemExit('%s: no %s in Halo 3\'s bank' % (name, f))
            takes = [tone.resample(*P.decode(s), 48000) for s in subs]
            # a source subsong that decodes SILENT (the Focus Rifle, B7 boot 1: Reach's 1p firing loop `loop`,
            # 0.5 s at peak 0.0001 -- 'a start sound, no loop'; the Plasma Launcher's charge loop before it)
            pk = max((float(np.abs(t).max()) if len(t) else 0.0) for t in takes)
            if pk < 1e-3:
                print('   WARNING %s: %s decodes SILENT (peak %.5f over %d subsong(s)) -- use another source'
                      % (name, f, pk, len(takes)))
            sets.append(takes)
        if not folders:
            sets = [[np.zeros(int(0.05 * 48000))]]    # no folder: a short silence (the Spartan Laser's vent loop)
        d = os.path.join(AUDIO, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        for k in range(max(len(s) for s in sets)):
            parts = [s[k % len(s)] for s in sets]
            x = np.zeros(max(len(p) for p in parts))
            for p in parts:
                x[:len(p)] += p
            if np.abs(x).max() > 0.95:
                x = 0.95 * np.tanh(x / 0.95)
            with wave.open(os.path.join(d, '%s_%d.wav' % (name, k + 1)), 'wb') as o:
                o.setnchannels(1)
                o.setsampwidth(2)
                o.setframerate(48000)
                o.writeframes(np.clip(np.round(x * 32767), -32768, 32767).astype(np.int16).tobytes())
        print('   %-14s %d permutation(s) from %s' % (name, max(len(s) for s in sets),
                                                    ', '.join(f.split('\\')[-1] for f in folders)))


def render_h4_bank(c):
    """`h4_bank` {sound folder under AUDIO: [Halo 4 event specs]} + `wwise_bank` (the Storm Rifle, wave C's
    pilot, 2026-12-03): every permutation of a HALO 4 sound from MCC's Wwise packages through Halo 1's
    reader (h1_port_sounds.h4_event: `<event>` = every sound the event plays, `<event>:k,..` those alone,
    `<event>@<bank>` another bank's -- the flyby / impact banks; Halo 1's C1), laid out as `h3_bank`:
    48 kHz mono at the NATIVE level, several specs mixed permutation k with permutation k (a spec's
    sounds are its permutations: Halo 4's fire = a random crack x body x tail layers). A silent source
    is warned of (B7). A spec ending `~<seconds>` (opt-in; the LightRifle, C4: its Carbine seed graph has 6 sound
    slots for 8 cues) starts that layer so many seconds late -- two cues of one animation folded into ONE sound at
    frame 0 (the SAW's foley fold: posing part 2 at frame 60 = `...part_2~2.0`)."""
    import wave
    import numpy as np
    import h1_port_sounds as P
    import h1_saw_tone as tone
    w = {'wwise_bank': c['wwise_bank']}
    for name, specs in c['h4_bank'].items():
        sets = []
        for spec in specs:
            spec, _t, delay = spec.partition('~')
            takes = [tone.resample(x, r, 48000) for x, r in P.h4_event(w, spec)]
            if delay:
                takes = [np.concatenate([np.zeros(int(round(float(delay) * 48000))), t]) for t in takes]
            pk = max((float(np.abs(t).max()) if len(t) else 0.0) for t in takes)
            if pk < 1e-3:
                print('   WARNING %s: %s decodes SILENT (peak %.5f over %d sound(s)) -- use another source'
                      % (name, spec, pk, len(takes)))
            sets.append(takes)
        d = os.path.join(AUDIO, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        n = max(len(s) for s in sets)
        for k in range(n):
            parts = [s[k % len(s)] for s in sets]
            x = np.zeros(max(len(p) for p in parts))
            for p in parts:
                x[:len(p)] += p
            if np.abs(x).max() > 0.95:
                x = 0.95 * np.tanh(x / 0.95)
            with wave.open(os.path.join(d, '%s_%d.wav' % (name, k + 1)), 'wb') as o:
                o.setnchannels(1)
                o.setsampwidth(2)
                o.setframerate(48000)
                o.writeframes(np.clip(np.round(x * 32767), -32768, 32767).astype(np.int16).tobytes())
        print('   %-14s %d permutation(s) from %s' % (name, n, ', '.join(specs)))


def render_split(c):
    """`split` {piece folder under AUDIO: (source folder, start s, end s | None)} (the DMR, B1 Arbiter boot:
    'reload sound not in sync' on Balanced): Reach's reload is ONE recording cued at frame 0, so a reload
    retimed shorter (reload_mult) runs ahead of its sound. Each take of the source is cut into pieces in its
    quiet gaps -- every take, the same cut times -- for the graph to cue each at its own frame, which then
    moves with the retimed animation (the SAW's 'foley:LIST#a-b' finding, for a source with no cue list)."""
    import wave
    import numpy as np
    for name, (src, t0, t1) in c['split'].items():
        d = os.path.join(AUDIO, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        takes = sorted(glob.glob(os.path.join(AUDIO, src, '*.wav')))
        if not takes:
            raise SystemExit('%s: no takes in %s' % (name, src))
        for k, w in enumerate(takes):
            with wave.open(w) as f:
                rate = f.getframerate()
                x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64)
            a, b = int(t0 * rate), (len(x) if t1 is None else min(len(x), int(t1 * rate)))
            y = x[a:b].copy()
            n = int(0.005 * rate)                 # 5 ms fades: no click at a cut
            if a > 0:
                y[:n] *= np.linspace(0.0, 1.0, n)
            if b < len(x):
                y[-n:] *= np.linspace(1.0, 0.0, n)
            with wave.open(os.path.join(d, '%s_%d.wav' % (name, k + 1)), 'wb') as o:
                o.setnchannels(1)
                o.setsampwidth(2)
                o.setframerate(rate)
                o.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes())
        print('   %-14s %d takes of %s, %.2f-%s s' % (name, len(takes), src, t0, '%.2f' % t1 if t1 else 'end'))


def render_h1_bank(c):
    """`h1_bank` {audio folder: (Halo 1 bank path | None, opt)} (the Flamethrower, S1, 2026-10-21):
    every permutation of a HALO 1 sound decoded from MCC's CLASSIC bank (halo1\\sound\\pc\\
    sounds_adpcm.fsb, 22 kHz XBOX IMA, found through its .lst index -- memory h1-fmod-bank-sounds;
    vgmstream), resampled to 48 kHz mono, one wav each. opt: {'slices': n, 'seconds': s, 'fade': f}
    cuts a LOOP into n per-shot permutations of s seconds with raised-cosine ends of f seconds
    (Halo 2 fires a sound per shot; slices one shot interval + f long sum to a steady loop); a
    None path = one short SILENT permutation (a slot Halo 1 leaves quiet: the flame's flyby).
    Written fresh every run."""
    import wave
    import numpy as np
    import h1_fsb
    import h1_port_sounds as P
    import h1_saw_tone as tone
    pc = os.path.join(P.MCC, 'halo1', 'sound', 'pc')
    _v, ents = h1_fsb.read_lst(os.path.join(pc, 'lst', 'sounds_adpcm.lst.bin'))
    index = {str(p).lower(): (first, count) for p, first, count in ents}
    P.BANK = os.path.join(pc, 'sounds_adpcm.fsb')
    for name, (path, opt) in c['h1_bank'].items():
        if path is None:
            perms = [np.zeros(int(0.05 * 48000))]
        else:
            if path.lower() not in index:
                raise SystemExit('%s: no %s in Halo 1\'s classic bank index' % (name, path))
            first, count = index[path.lower()]
            perms = [tone.resample(*P.decode(first + k), 48000) for k in range(count)]
        if opt.get('slices'):
            x, n = perms[0], opt['slices']
            ln, f = int(opt['seconds'] * 48000), int(opt['fade'] * 48000)
            ramp = 0.5 - 0.5 * np.cos(np.linspace(0.0, np.pi, f))
            starts = np.linspace(0, max(0, len(x) - ln), n).astype(int)
            perms = []
            for s in starts:
                y = x[s:s + ln].copy()
                y[:f] *= ramp
                y[-f:] *= ramp[::-1]
                perms.append(y)
        d = os.path.join(AUDIO, name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        for k, x in enumerate(perms):
            if np.abs(x).max() > 0.95:
                x = 0.95 * np.tanh(x / 0.95)
            with wave.open(os.path.join(d, '%s_%d.wav' % (name, k + 1)), 'wb') as o:
                o.setnchannels(1)
                o.setsampwidth(2)
                o.setframerate(48000)
                o.writeframes(np.clip(np.round(x * 32767), -32768, 32767).astype(np.int16).tobytes())
        print('   %-14s %d permutation(s) from %s' % (name, len(perms), path or '(silence)'))


def backup_graphs():
    for g in GRAPHS:
        keep = os.path.join(GRAPH_BACKUP, g)
        if not os.path.exists(keep):
            os.makedirs(os.path.dirname(keep), exist_ok=True)
            shutil.copyfile(os.path.join(TAGS, g), keep)


def import_sounds():
    shutil.rmtree(os.path.join(TAGS, SND_DIR), ignore_errors=True)
    shutil.rmtree(os.path.join(H2EK, 'data', SND_DIR), ignore_errors=True)
    for name, (src, cls) in SOUNDS.items():
        d = os.path.join(H2EK, 'data', SND_DIR, name)
        os.makedirs(d)
        if src.startswith('foley:'):
            render_foley(name, src.split(':', 1)[1], d)
        for w in sorted(glob.glob(os.path.join(AUDIO, src, '*.wav'))) if ':' not in src else ():
            dst = os.path.join(d, os.path.basename(w))
            if BOOST.get(name):
                boosted(w, dst, BOOST[name])
            else:
                shutil.copyfile(w, dst)
        out = tool('sounds-single-layer', SND_DIR + B + name, cls)
        ok = os.path.exists(os.path.join(TAGS, SND_DIR, name + '.sound'))
        print('   %-12s %-12s %d wav -> %s' % (name, cls, len(os.listdir(d)), 'ok' if ok else 'FAILED'))
        if not ok:
            print(out[-1500:])
            raise SystemExit('import failed')
    out = tool('reimport-sounds-to-opus', SND_DIR)
    for name in SOUNDS:
        _g, comp = read_tag(name)
        print('   %-12s compression %s' % (name, comp))
        if not any('opus' in c.lower() for c in comp):
            print(out[-1500:])
            raise SystemExit('%s is not Opus after the reimport' % name)


def set_gain():
    marker = port_volume.MARKER_DB[AUDIO_KEY]
    for name in SOUNDS:
        want = GAIN.get(name, -3.0) - marker
        tool('process-sounds', SND_DIR, name, 'gain=', str(want))
        got, _c = read_tag(name)
        print('   %-12s gain base %s dB (want %+.2f)' % (name, got, want))
        if got is None or abs(got - want) > 0.005:
            raise SystemExit('%s: gain base %s, wanted %s' % (name, got, want))


def repoint():
    for rel, old, new in REPOINT:
        path = os.path.join(TAGS, rel)
        have = h2_tagref.references(path)
        if ('snd!', new) in have and ('snd!', old) not in have:
            print('   %-16s already names %s' % (os.path.basename(rel), new))
            continue
        n = have.count(('snd!', old))
        if n <= 1:
            h2_tagref.set_reference(path, 'snd!', old, new)
        else:
            # a sound named SEVERAL times (the Spike Rifle's impact material effects: flesh x7):
            # every copy, else one at a time -- and kept only when tool's export reads every
            # field row as before (an nth pairing can pass the reference check and still break
            # the tag: the Flamethrower's HUD finding)
            import h2_tagfield as tf
            original = open(path, 'rb').read()
            rows = tf.read_all(tf.export(path))
            try:
                h2_tagref.set_reference(path, 'snd!', old, new, every=True)
            except ValueError:
                for _k in range(n):
                    h2_tagref.set_reference(path, 'snd!', old, new, nth=0)
            x = tf.export(path)
            if not x or tf.read_all(x) != rows:
                open(path, 'wb').write(original)
                raise SystemExit('%s: moving %s x%d changed other rows -- restored' % (rel, old, n))
        print('   %-16s %s -> %s' % (os.path.basename(rel), old, new))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('key')
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args(argv)
    setup(a.key)
    c = ports_h2.get(a.key, 'sounds')
    if c.get('h3_bank') and a.write:
        print('the Halo 3 sounds, from MCC\'s halo3 bank:')
        render_h3_bank(c)
    if c.get('h4_bank') and a.write:
        print('the Halo 4 sounds, from MCC\'s Wwise packages:')
        render_h4_bank(c)
    if c.get('split') and a.write:
        print('the split pieces:')
        render_split(c)
    if c.get('h1_bank') and a.write:
        print('the Halo 1 sounds, from MCC\'s classic halo1 bank:')
        render_h1_bank(c)
    plain =[src for src, _c in SOUNDS.values() if ':' not in src]
    if plain and not glob.glob(os.path.join(AUDIO, plain[0], '*.wav')):
        raise SystemExit('no source audio in %s -- extract it first' % os.path.join(AUDIO, plain[0]))
    if not a.write:
        for rel, old, new in REPOINT:
            print('would repoint %s: %s -> %s' % (rel, old, new))
        print('(dry run -- pass --write)')
        return
    backup()
    backup_graphs()
    import_sounds()
    set_gain()
    repoint()
    print('done -- rebuild the levels that carry the port')


if __name__ == '__main__':
    main()
