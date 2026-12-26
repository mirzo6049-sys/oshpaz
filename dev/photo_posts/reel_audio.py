#!/usr/bin/env python3
"""Music for the 26.12 Reels: our own notes played by FluidR3_GM (MIT); effects are CC0 (Robj1925/free-sfx-library, wyzowl/sfx-kit).
SND=<folder with lib/ and kit/>  python3 reel_audio.py -> build/z/r/{A,B,C,D}.wav"""
import os, subprocess, sys
import mido, numpy as np, soundfile as sf
from scipy.signal import resample_poly
D = os.path.dirname(os.path.abspath(__file__)); R = f'{D}/build/z/r'; SND = os.environ.get('SND', '/home/claude/ph/snd'); SR = 48000
L = f'{SND}/lib/sounds/'; LV = L + 'lavender-cc0-sounds/'; SK = L + 'soundkit/sfx/'; K = f'{SND}/kit/sounds/'
def midi(name, bpm, tracks, gain=.6):
    """tracks: (program | 'drums', volume, pan, [(beat, length, note or notes, velocity)])"""
    m = mido.MidiFile(ticks_per_beat=480); t0 = mido.MidiTrack(); m.tracks.append(t0); t0.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))); ch = 0
    for prog, vol, pan, notes in tracks:
        c = 9 if prog == 'drums' else ch
        if prog != 'drums': ch += 1 + (ch == 8)
        t = mido.MidiTrack(); m.tracks.append(t); ev = [(0, 0, mido.Message('control_change', channel=c, control=7, value=vol)), (0, 0, mido.Message('control_change', channel=c, control=10, value=pan)), (0, 0, mido.Message('control_change', channel=c, control=91, value=40))]
        if prog != 'drums': ev.append((0, 0, mido.Message('program_change', channel=c, program=prog)))
        for b, l, ns, v in notes:
            for n in (ns if isinstance(ns, (list, tuple)) else [ns]):
                ev += [(round(b * 480), 2, mido.Message('note_on', channel=c, note=n, velocity=v)), (round((b + l) * 480), 1, mido.Message('note_off', channel=c, note=n))]
        ev.sort(key=lambda e: e[:2]); p = 0
        for tk, _, msg in ev: t.append(msg.copy(time=tk - p)); p = tk
    f = f'{R}/{name}.mid'; m.save(f); subprocess.run(['fluidsynth', '-ni', '-q', '-g', str(gain), '-r', str(SR), '-F', f'{R}/{name}_m.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return sf.read(f'{R}/{name}_m.wav', always_2d=True)[0]
class Mix:
    def __init__(s, sec): s.n = int(sec * SR); s.a = np.zeros((s.n, 2)); s.duck = np.ones(s.n)
    def music(s, x, g=1.): x = x[:s.n]; s.m = np.zeros((s.n, 2)); s.m[:len(x)] = x * g
    def fx(s, t, path, g=1., rate=1., cut=None, pan=0., duck=0.):
        x, sr = sf.read(path, always_2d=True); x = x.mean(1)
        sr = sr * rate; x = resample_poly(x, SR // 100, int(round(sr / 100))) if abs(sr - SR) > 1 else x
        i = np.argmax(np.abs(x) > .02 * np.abs(x).max()); x = x[i:]; x = x[:int(cut * SR)] if cut else x; x = x / (np.abs(x).max() + 1e-9); f = min(len(x), 960); x[-f:] *= np.linspace(1, 0, f)
        k = int(t * SR); e = min(s.n, k + len(x))
        if e > k: s.a[k:e] += x[:e - k, None] * g * np.array([1 - max(0, pan), 1 + min(0, pan)])
        if duck:
            w = np.ones(s.n); q = min(s.n, k + int(.45 * SR)); w[k:q] = 1 - duck; w = np.convolve(w, np.ones(2400) / 2400, 'same'); s.duck = np.minimum(s.duck, w)
    def save(s, name, fade=.5):
        o = s.a + s.m * s.duck[:, None]; f = int(fade * SR); o[-f:] *= np.linspace(1, 0, f)[:, None]; o = np.tanh(o / max(1e-9, np.percentile(np.abs(o), 99.7)) * .8); sf.write(f'{R}/{name}_raw.wav', o * .9, SR)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{R}/{name}_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9', '-ar', '48000', f'{R}/{name}.wav'], check=True)
def A():
    """sneaky pizzicato, 160 bpm, 8 beats = 3 s; stab on beat 6 = the stamp"""
    piz, bas, cla, st, dr = [], [], [], [], []; roots = [48, 48, 53, 55, 51, 48]; ch = [[60, 63, 67], [60, 63, 67], [60, 65, 68], [59, 62, 67], [58, 63, 67], [60, 64, 67]]
    mel = [[72, 75, 79, 80, 79, 75], [72, 74, 75, 79, 75, 72], [77, 80, 84, 80, 77, 75], [79, 77, 74, 71, 74, 79], [75, 79, 82, 79, 75, 70], [72, 76, 79, 84, 88, 91]]
    for p in range(6):
        b = p * 8; r = roots[p]; last = p == 5; n = 6
        for i in range(0, n, 2): bas.append((b + i, .8, r - 12 if i % 4 == 0 else r - 5, 100)); piz += [(b + i + 1, .4, ch[p], 78)]; dr += [(b + i + 1, .2, 42, 60), (b + i + 1.5, .2, 42, 38)]
        for i, k in enumerate(mel[p]): cla.append((b + i + (0 if i % 2 == 0 else .08), .55, k, 88)); piz.append((b + i, .3, k, 84))
        st.append((b + 6, .35 if not last else 2.6, [r - 12, r] + ch[p], 118)); dr += [(b + 6, .3, 49 if last else 37, 90), (b + 6, .3, 36, 120)]; bas.append((b + 6, .5, r - 12, 120))
        if not last and p: bas += [(b + 7, .3, r - 7, 70), (b + 7.5, .3, r - 6, 74)]
    x = midi('A', 160, [(45, 118, 74, piz), (58, 104, 54, bas), (71, 92, 84, cla), (55, 88, 64, st), ('drums', 96, 64, dr)]); m = Mix(19.6); m.music(x)
    m.fx(1.05, LV + '80-CC0-creature-SFX/barking_01.ogg', .75); m.fx(1.62, LV + '80-CC0-creature-SFX/barking_02.ogg', .7, rate=1.12)
    for i in range(1, 5):
        t = 3 * i; m.fx(t - .1, K + 'whooshes/' + sorted(os.listdir(K + 'whooshes'))[i], .35); m.fx(t + .12, K + 'foley/foley-paper-slide.wav', .4)
        for a in (.3, .75, 1.3): m.fx(t + a, LV + 'bb - Books Paper Writing (Jan 2021)/Pen Writing 2.wav', .3, cut=.38)
        m.fx(t + 2.25, K + 'impacts/impact-heavy-firm.wav', 1., duck=.35)
    m.fx(5.55, LV + 'Micro Pack - Cat Meows/Cat Meows - Food Time 3.wav', .6, cut=.8); m.fx(8.6, L + 'plinkfx/creature/dog-bark-1.wav', .5, cut=.4, rate=.8); m.fx(14.62, LV + '80-CC0-creature-SFX/cute_03.ogg', .5); m.fx(15.1, K + 'pops/pop-large-in.wav', .5); m.fx(17.25, K + 'notifications/notification-success-sparkle.wav', .4)
    m.save('A', 1.2)
def B():
    """party funk, 128 bpm, one guest per bar"""
    P = [(45, [57, 60, 64, 67]), (50, [57, 60, 62, 65]), (43, [55, 59, 62, 65]), (48, [55, 59, 60, 64])]; bas, gtr, br, key, dr = [], [], [], [], []
    for b in range(11):
        r, c = P[b % 4]; t = b * 4; end = b == 10
        if end: br.append((t, 2.5, [60, 64, 67, 72], 112)); bas.append((t, 2.5, 36, 110)); dr += [(t, .5, 49, 115), (t, .5, 36, 120)]; key.append((t, 3, [60, 64, 67, 71], 90)); continue
        for o, q, v in ((0, 0, 112), (.75, 0, 80), (1.5, 12, 98), (2.25, 10, 84), (2.5, 7, 92), (3.25, 5, 80), (3.5, 7, 90)): bas.append((t + o, .22, r - 12 + q, v))
        for o in (.5, 1.25, 1.5, 2.5, 3.25, 3.5): gtr.append((t + o, .14, [k + 12 for k in c[1:]], 76))
        key.append((t, 1.8, c, 58)); key.append((t + 2.5, .4, c, 66))
        if b % 2 == 1: br += [(t + 2.5, .2, [k + 12 for k in c[1:]], 100), (t + 3, .2, [k + 12 for k in c[1:]], 104), (t + 3.5, .3, [k + 14 for k in c[1:]], 108)]
        dr += [(t + o, .2, 36, 112) for o in (0, 1, 2, 3)] + [(t + o, .2, 39, 96) for o in (1, 3)] + [(t + o, .2, 38, 88) for o in (1, 3)] + [(t + i * .5, .1, 46 if i % 2 else 42, 84 if i % 2 else 58) for i in range(8)] + [(t + i * .25, .1, 70, 40) for i in range(16)]
    x = midi('B', 128, [(36, 112, 64, bas), (28, 84, 92, gtr), (61, 86, 48, br), (4, 84, 40, key), ('drums', 108, 64, dr)]); q = 1.875; m = Mix(10 * q + 1.6); m.music(x, .9); pops = K + 'pops/'
    for b in range(9): m.fx(b * q, pops + 'pop-large-in.wav', .4)
    m.fx(.1, SK + 'champagne-cork-pop.wav', .5); m.fx(2 * q + .5, LV + '80-CC0-creature-SFX/burp_01.ogg', .6, duck=.3); m.fx(3 * q + .5, LV + '80-CC0-creature-SFX/eat_01.ogg', .55); m.fx(4 * q + .5, LV + '80-CC0-creature-SFX/barking_02.ogg', .5); m.fx(5 * q + .45, LV + '80-CC0-creature-sfx-2/snore_02.ogg', .7, duck=.4)
    m.fx(6 * q + .5, L + 'plinkfx/creature/dog-bark-1.wav', .4, cut=.35, rate=.85); m.fx(7 * q + .3, SK + 'horn-fail-wah-wah-low.wav', .6, cut=1.5, duck=.5); m.fx(8 * q + .5, K + 'notifications/notification-success-sparkle.wav', .4); m.save('B', 1.)
def C():
    """underwater bossa, 112 bpm"""
    P = [(43, [59, 62, 66]), (40, [59, 62, 67]), (45, [60, 64, 67]), (38, [60, 66, 69])]; gt, bs, vb, dr = [], [], [], []; mel = [(0, 74), (1, 78), (1.5, 79), (2.5, 78), (4, 76), (5, 74), (5.5, 71), (8, 72), (9, 76), (9.5, 79), (10.5, 81), (12, 78), (13.5, 74)]
    for b in range(5):
        r, c = P[b % 4]; t = b * 4
        for o in (0, 1.5, 2.5): gt.append((t + o, .35, c, 74))
        for o, q in ((0, 0), (1.5, 7), (2, 7), (3.5, 0)): bs.append((t + o, .45, r - 0 + q if q else r, 98))
        dr += [(t + i * .5, .1, 70, 70 if i % 2 else 46) for i in range(8)] + [(t + o, .1, 37, 76) for o in (0, 1.5, 3)] + [(t + o, .1, 36, 70) for o in (0, 1.5, 2, 3.5)]
    for o, n in mel: vb.append((o, .9, n, 88)); vb.append((o + 16, .9, n, 88)) if o < 3 else None
    x = midi('C', 112, [(24, 104, 80, gt), (32, 112, 60, bs), (11, 100, 48, vb), ('drums', 92, 64, dr)]); m = Mix(11); m.music(x)
    m.fx(0, LV + '40-cc0-water-splash-slime-sfx/loop_bubbles_1.ogg', .22); m.fx(4.4, LV + '40-cc0-water-splash-slime-sfx/loop_bubbles_1.ogg', .16)
    for t, p in ((1.2, -.3), (3.1, .3), (5., -.3)): m.fx(t, K + 'pops/pop-medium-bubble.wav', .6, pan=p)
    m.fx(7., K + 'whooshes/' + sorted(os.listdir(K + 'whooshes'))[0], .4); m.fx(7.15, K + 'notifications/notification-success-pluck.wav', .4); m.save('C', 1.2)
def Dd():
    """lullaby with a music box, 84 bpm; alarms at 1.8 and 4.6, notice at 7.6"""
    mel = [(0, 79), (1, 76), (1.5, 79), (3, 76), (4, 74), (5, 77), (6, 74), (7, 71), (8, 72), (9, 76), (10, 79), (11, 84), (12, 83), (13, 79), (14, 77), (15, 74), (16, 76), (17, 72), (18, 67)]; ch = [[48, 55, 64], [43, 55, 65], [45, 52, 60], [43, 53, 59], [48, 55, 64]]
    x = midi('D', 84, [(10, 118, 72, [(b, 1.4, n, 86) for b, n in mel]), (46, 96, 50, [(i * 4 + k * .5, 2, c[k % 3] + (12 if k > 2 else 0), 62) for i, c in enumerate(ch) for k in range(6)]), (89, 62, 64, [(i * 4, 4, [n + 12 for n in c], 52) for i, c in enumerate(ch)])]); m = Mix(13.4); m.music(x, 2.4)
    for t in (.1, 3.3, 6.2, 9.6, 11.4): m.fx(t, LV + '80-CC0-creature-sfx-2/snore_02.ogg', .28, rate=.9)
    for t in (1.8, 4.6):
        for k in range(3): m.fx(t + k * .3, L + 'plinkfx/alert/alarm-1.wav', .2, cut=.24, duck=.6)
        m.fx(t + 1.15, K + 'swipes/' + sorted(os.listdir(K + 'swipes'))[0], .45)
    m.fx(7.6, K + 'notifications/notification-success-chime.wav', .6, duck=.3); m.save('D', 1.4)
if __name__ == '__main__':
    subprocess.run(['git', 'checkout', 'HEAD', '--', 'sounds/plinkfx/alert', 'sounds/plinkfx/creature', 'sounds/lavender-cc0-sounds/80-CC0-creature-sfx-2'], cwd=f'{SND}/lib', check=False)
    for f in (A, B, C, Dd): f()
