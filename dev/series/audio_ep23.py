#!/usr/bin/env python3
"""Soap-opera scores for episodes 2 and 3. Our notes on FluidR3_GM, CC0 effects. python3 audio_ep23.py 2|3 -> build/epN.wav"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'photo_posts'))
import reel_audio as ra
N = int(sys.argv[1]); E = json.load(open(f'{D}/ep{N}.json')); T = [s['t'] for s in E['scenes']]; DUR = E['dur']; K, SK = ra.K, ra.SK
st, lo, br, tm, pn, pz, hit, dr, ch, wh, gt = ([] for _ in range(11))
def tre(t, d, ns, v=70):
    k = t
    while k < t + d - .05: st.append((k, .11, ns, v + (8 if int((k - t) / .125) % 4 == 0 else 0))); k += .125
def sting(t, root=36, v=120):
    hit.append((t, .5, [root + 12, root + 15, root + 18, root + 24], v)); br.append((t, 1.1, [root + 12, root + 19, root + 24, root + 27], v)); tm.append((t, .8, root, 124)); pn.append((t, 1.4, [root - 12, root], 120)); dr.append((t, .4, 49, 104))
def sneak(t, d, a=0):
    for i, n in enumerate((48, 51, 55, 54, 51, 48, 47, 48, 51, 54)[:int(d / .33)]): pz.append((t + i * .33, .2, [n + a, n + a + 12], 104)); pn.append((t + i * .33, .1, n + a - 12, 40))
def finale(t, roots=(41, 36, 43, 36)):
    sting(t, roots[0], 124)
    for i, r in enumerate(roots):
        q = t + i * 1.15; lo.append((q, 1.1, [r, r + 7], 92)); ch.append((q, 1.1, [r + 24, r + 27 + (i == 2), r + 31], 78)); tre(q, 1.1, [r + 24, r + 27 + (i == 2), r + 31], 54); tm.append((q, .4, r if r < 42 else r - 5, 84))
def march(t, d, mel, v=100, step=.2):
    """heroic: galloping drums, low brass, melody (note, eighths)"""
    k = 0
    while k * step < d - .05:
        q = t + k * step; dr.append((q, .1, 36 if k % 4 == 0 else 38 if k % 4 == 2 else 42, 104 if k % 2 == 0 else 60))
        if k % 4 == 0: lo.append((q, step * 3, [36 + (0, 3, 5, 7)[(k // 8) % 4], 43 + (0, 3, 5, 7)[(k // 8) % 4]], 100)); tm.append((q, .2, 36, 88))
        k += 1
    q = t
    for n, l in mel:
        if q >= t + d - .05: break
        br.append((q, l * step * .92, [n, n + 7, n + 12], v)); q += l * step
FX = []
fx = lambda *a, **k: FX.append((a, k)); whoosh = lambda t, g=.32: fx(t - .16, K + 'whooshes/whoosh-fast-medium.wav', g)
if N == 2:
    a = T
    lo.append((0, 3.2, [36, 43], 90)); tre(0, 3.2, [60, 63, 67], 50); sting(.42)
    for i, n in enumerate((67, 63, 60)): ch.append((1.8 + i * .4, .6, n, 84))
    fx(1.6, K + 'time/time-clock.wav', .5, cut=1.5)
    sting(a[1], 37, 122); tre(a[1] + .3, 2.2, [61, 64, 68, 73], 82); fx(a[1], K + 'cinematic-hits/cinematic-thunder-big.wav', .4, cut=2)
    # the cook walks in: a western standoff, whistle and gallop guitar
    for i, (n, l) in enumerate(((69, .15), (74, .15), (69, .15), (74, .15), (69, .9), (65, .4), (67, .4), (62, .6))):
        wh.append((a[2] + .1 + sum((.15, .15, .15, .15, .9, .4, .4)[:i]), l * .95, n + 12, 112))
    for i in range(20): gt.append((a[2] + i * .15, .12, [50, 57] if i % 4 else [38, 50, 57], 84 if i % 4 == 0 else 58))
    for i in range(5): fx(a[2] + .1 + i * .55, K + 'impacts/impact-deep-firm.wav', .5)
    lo.append((a[3], 1.0, [38], 80)); tre(a[3], 1.0, [74], 48); fx(a[3] + 1.0, SK + 'vinyl-scratch.wav', .5); hit.append((a[3] + 1.02, .4, [48, 54], 104)); sneak(a[3] + 1.35, 1.2)
    sting(a[4], 38, 116); sting(a[5], 40, 124)
    march(a[6], a[7] - a[6], [(60, 2), (63, 1), (67, 1), (72, 4), (70, 2), (67, 2), (68, 4)], 104)
    fx(a[6], K + 'cinematic-hits/cinematic-slam-big.wav', .45)
    for i, n in enumerate((60, 64, 67, 72, 76, 79, 84, 88)): ch.append((a[7] + .05 + i * .14, .9, n, 88))
    st.append((a[7], 2.4, [60, 64, 67, 72], 82)); lo.append((a[7], 2.4, [36, 43], 84)); fx(a[7], K + 'shimmers/shimmer-long-bright.wav', .5)
    st.append((a[8], 2.4, [65, 69, 72, 77], 96)); br.append((a[8], 2.3, [53, 60, 65, 69], 88)); lo.append((a[8], 2.4, [41, 48], 92)); tm.append((a[8], .5, 41, 100)); dr.append((a[8], .5, 49, 96))
    fx(a[8] + .35, K + 'celebration/celebration-applause-big.wav', .5, cut=2.1)
    fx(a[9], SK + 'vinyl-scratch.wav', .5); lo.append((a[9] + .5, 2.3, [35, 36], 104)); tre(a[9] + .6, 2.2, [71, 72], 66)
    for i in range(9): tm.append((a[9] + .7 + i * .24, .2, 36, 56 + i * 7))
    fx(a[9] + 2.2, SK + 'horn-fail-wah-wah-low.wav', .4, cut=.8); finale(a[10])
    fx(a[10] + 1.4, K + 'notifications/notification-success-chime.wav', .3)
    for i in (2, 3, 6): whoosh(a[i])
else:
    a = T
    lo.append((0, .9, [36, 37], 92)); tre(0, .9, [72, 73], 60); sting(.9, 36, 120); fx(1.0, K + 'cinematic-hits/cinematic-drum-big.wav', .5)
    lo.append((a[1], 3.2, [35, 36], 104)); tre(a[1], 3.2, [60, 63, 66], 60)
    for i in range(4): tm.append((a[1] + i * .22, .2, 36, 60 + i * 14))
    sting(a[1] + .9, 38, 124); fx(a[1] + 1.75, K + 'impacts/impact-heavy-firm.wav', .45); fx(a[1] + 2.2, K + 'foley/foley-glass-touch.wav', .4)
    fx(a[2], K + 'everyday-props/props-splash.wav', .4)
    for i, n in enumerate((72, 71, 67, 64, 65, 64, 60)): ch.append((a[2] + .1 + i * .34, .5, n, 84)); pz.append((a[2] + .1 + i * .34, .2, 48 + (i % 2) * 7, 84))
    fx(a[2] + .75, K + 'shimmers/shimmer-short-sparkle.wav', .5); fx(a[2] + 1.9, SK + 'horn-fail-wah-wah-low.wav', .55, cut=1.0)
    sneak(a[3] + .05, 2.3); fx(a[3] + .7, K + 'money/money-register.wav', .4)
    sneak(a[4] + .05, 2.6, 3); lo.append((a[4], 2.7, [39], 74)); fx(a[4], K + 'phone/phone-vibrate-hand.wav', .35, cut=.6)
    march(a[5], a[6] - a[5], [(60, 3), (60, 1), (67, 4), (65, 1), (63, 1), (65, 2), (72, 6)], 112); fx(a[5], K + 'cinematic-hits/cinematic-slam-massive.wav', .45); dr.append((a[5], .5, 49, 116))
    march(a[6], a[7] - a[6], [(63, 2), (67, 2), (70, 2), (75, 6)], 96); fx(a[6] + 1.3, K + 'shimmers/shimmer-long-sparkle.wav', .5); fx(a[6], K + 'pops/pop-medium-bubble.wav', .3)
    sneak(a[7] + .05, 1.6); fx(a[7] + 1.9, K + 'foley/foley-glass-slide.wav', .4); ch.append((a[7] + 2.0, .9, [72, 76, 79, 84], 92))
    st.append((a[8], 2.3, [65, 69, 72, 77], 96)); br.append((a[8], 1.9, [53, 60, 65, 69], 92)); lo.append((a[8], 2.3, [41, 48], 92)); dr.append((a[8], .5, 49, 96)); fx(a[8] + .1, K + 'celebration/celebration-popper.wav', .5); fx(a[8] + .3, K + 'celebration/celebration-applause-small.wav', .35, cut=1.8)
    for i in range(3): sting(a[9] + i * .34, 36 + i, 112 + i * 7); fx(a[9] + i * .34, K + 'cinematic-hits/cinematic-drum-big.wav', .55, cut=.33)
    fx(a[9] + .68, K + 'cinematic-hits/cinematic-thunder-big.wav', .5, cut=1.6); finale(a[10])
    fx(a[10] + 1.4, K + 'notifications/notification-success-chime.wav', .3)
    for i in (2, 3, 4, 7): whoosh(a[i])
x = ra.midi(f'ep{N}', 60, [(44, 100, 50, st), (43, 116, 76, lo), (61, 104, 54, br), (47, 122, 64, tm), (0, 96, 60, pn), (45, 122, 72, pz), (55, 104, 64, hit), (48, 88, 64, ch), (78, 118, 64, wh), (25, 112, 48, gt), ('drums', 92, 64, dr)], .7)
m = ra.Mix(DUR); m.music(x, 1.)
for p, k in FX: m.fx(*p, **k)
m.save(f'ep{N}', 1.3); print(f'{ra.R}/ep{N}.wav')
