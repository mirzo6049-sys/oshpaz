#!/usr/bin/env python3
"""Original sound for Oshpaz Reels: synthesized doira (frame drum), dutar-like plucks and UI sound effects.
Everything is generated here, so there are no third-party rights in the audio.
Usage: from audio import Mix; m = Mix(seconds); m.doira(...); m.save('x.wav')"""
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
import wave

SR = 48000
rng = np.random.default_rng(7)


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def bandnoise(n, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, rng.standard_normal(n))


def dum(vol=1.0):
    n = int(SR * .45)
    t = np.arange(n) / SR
    f = 62 + 70 * np.exp(-t / .03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / .16)
    skin = bandnoise(n, 120, 900) * np.exp(-t / .025) * .35
    return vol * (body + skin)


def tak(vol=.6, bright=1.0):
    n = int(SR * .18)
    t = np.arange(n) / SR
    s = bandnoise(n, 1800 * bright, 7000) * np.exp(-t / .03)
    ring = np.sin(2 * np.pi * 410 * t) * np.exp(-t / .05) * .25
    return vol * (s + ring)


def jingles(vol=.25):  # zang rings inside the doira frame
    n = int(SR * .35)
    t = np.arange(n) / SR
    s = bandnoise(n, 5000, 12000) * np.exp(-t / .09)
    return vol * s


def pluck(freq, dur=1.2, vol=.5, bright=.5):
    """Karplus-Strong string, dutar-ish."""
    n = int(SR * dur)
    N = int(SR / freq)
    x = np.zeros(n)
    burst = rng.uniform(-1, 1, N)
    sos = butter(1, 1500 + 5000 * bright, fs=SR, output='sos')
    x[:N] = sosfilt(sos, burst)
    d = .996
    a = np.zeros(N + 2)
    a[0] = 1
    a[N] = -d / 2
    a[N + 1] = -d / 2
    y = lfilter([1], a, x)
    y *= np.minimum(1, np.arange(n) / (SR * .003))
    y *= np.exp(-np.arange(n) / (SR * dur * .5))
    return vol * y / (np.max(np.abs(y)) + 1e-9)


def whoosh(dur=.45, vol=.35, up=True):
    n = int(SR * dur)
    t = np.linspace(0, 1, n)
    out = np.zeros(n)
    step = 512
    for i in range(0, n, step):
        k = t[i] if up else 1 - t[i]
        c = 400 + 4000 * k
        seg = bandnoise(min(step, n - i) + 256, c * .6, c * 1.4)[256:]
        out[i:i + len(seg)] = seg
    e = np.sin(np.pi * t) ** 2
    return vol * out * e / (np.max(np.abs(out)) + 1e-9)


def pop(vol=.4, f0=900):
    n = int(SR * .09)
    t = np.arange(n) / SR
    f = f0 * np.exp(-t / .03) + 200
    return vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .03)


def tick(vol=.3):
    n = int(SR * .03)
    t = np.arange(n) / SR
    return vol * bandnoise(n, 2500, 9000) * np.exp(-t / .006)


def ding(vol=.35, f=1318.5):
    n = int(SR * 1.2)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .1)) * np.exp(-t / .35)
    return vol * s * np.minimum(1, t / .002)


def notif(vol=.35):
    a = ding(vol, 1046.5)[:int(SR * .5)]
    b = ding(vol, 1568)
    out = np.zeros(int(SR * .1) + len(b))
    out[:len(a)] += a
    out[int(SR * .1):] += b
    return out


def typing(dur=1.0, vol=.18):
    n = int(SR * dur)
    out = np.zeros(n)
    tt = 0.0
    while tt < dur - .05:
        c = tick(vol * rng.uniform(.6, 1))
        i = int(tt * SR)
        out[i:i + len(c)] += c[:n - i]
        tt += rng.uniform(.06, .13)
    return out


def sizzle(dur=2.0, vol=.25):
    n = int(SR * dur)
    base = bandnoise(n, 2000, 9000) * .3
    crack = np.zeros(n)
    for _ in range(int(dur * 60)):
        i = rng.integers(0, n - 400)
        crack[i:i + 400] += rng.uniform(-1, 1) * np.exp(-np.arange(400) / 40)
    e = np.minimum(1, np.arange(n) / (SR * .2)) * np.minimum(1, (n - np.arange(n)) / (SR * .3))
    return vol * (base + crack * .6) * e


def riser(dur=1.5, vol=.25):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 200 * (8 ** (t / dur))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * .3
    noise = bandnoise(n, 1500, 8000) * (t / dur) ** 2
    return vol * (tone + noise) * (t / dur) ** 1.5


def boom(vol=.8):
    n = int(SR * 1.4)
    t = np.arange(n) / SR
    f = 45 + 60 * np.exp(-t / .05)
    return vol * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .5)


# note names -> Hz (D-based scale with a raised third for a Central Asian colour)
def hz(name):
    names = {'C': -9, 'C#': -8, 'Db': -8, 'D': -7, 'D#': -6, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'Gb': -3,
             'G': -2, 'G#': -1, 'Ab': -1, 'A': 0, 'A#': 1, 'Bb': 1, 'B': 2}
    n, o = name[:-1], int(name[-1])
    return 440 * 2 ** ((names[n] + 12 * (o - 4)) / 12)


class Mix:
    def __init__(self, seconds):
        self.n = int(SR * seconds)
        self.buf = np.zeros((self.n, 2))

    def add(self, sig, at, pan=0.0, gain=1.0):
        i = int(at * SR)
        if i >= self.n:
            return
        s = sig[:self.n - i] * gain
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        self.buf[i:i + len(s), 0] += s * l * 1.41
        self.buf[i:i + len(s), 1] += s * r * 1.41

    def doira(self, start, end, bpm=104, pattern='D.t.D.tt.tD.t.tj', gain=1.0, duck=()):
        """pattern: 16ths; D=dum, t=tak, j=jingle, '.'=rest"""
        step = 60 / bpm / 4
        tt, k = start, 0
        while tt < end:
            c = pattern[k % len(pattern)]
            g = gain
            for a, b in duck:
                if a <= tt < b:
                    g *= .25
            if c == 'D':
                self.add(dum(), tt, 0, g)
            elif c == 't':
                self.add(tak(bright=rng.uniform(.8, 1.2)), tt, rng.uniform(-.3, .3), g * rng.uniform(.7, 1))
            elif c == 'j':
                self.add(jingles(), tt, .2, g)
            tt += step
            k += 1

    def melody(self, notes, start, bpm=104, gain=.5, pan=-.2):
        """notes: list of (name or None, length in 16ths)"""
        step = 60 / bpm / 4
        tt = start
        for name, ln in notes:
            if name:
                self.add(pluck(hz(name), dur=max(.4, ln * step * 2), bright=.45), tt, pan, gain)
                self.add(pluck(hz(name) * 2.003, dur=max(.3, ln * step), bright=.3), tt + .012, -pan, gain * .25)
            tt += ln * step
        return tt

    def drone(self, start, end, note='D2', gain=.12):
        n = int((end - start) * SR)
        t = np.arange(n) / SR
        f = hz(note)
        s = (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t) + .3 * np.sin(2 * np.pi * f * 2 * t))
        s *= np.minimum(1, t / 1.5) * np.minimum(1, (end - start - t) / 1.0)
        self.add(s * gain, start)

    def save(self, path, fade_out=.6):
        b = self.buf.copy()
        fo = int(fade_out * SR)
        b[-fo:] *= np.linspace(1, 0, fo)[:, None]
        b = np.tanh(b * 1.2) / np.tanh(1.2)
        b /= max(1e-9, np.max(np.abs(b))) / .89
        pcm = (b * 32767).astype('<i2')
        with wave.open(path, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
