#!/usr/bin/env python3
"""Soap-opera score for "Ошпазовы", episode 1. Our notes on FluidR3_GM, CC0 effects. SND=... python3 audio_ep1.py -> ep1.m4a"""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'photo_posts'))
import reel_audio as ra
from cuts import CUTS, DUR
K, SK, LV = ra.K, ra.SK, ra.LV; c = dict((n, t) for n, t in CUTS)
st, lo, br, tm, pn, pz, hit, dr, ch = [], [], [], [], [], [], [], [], []
def tre(t, d, ns, v=70):
    k = t
    while k < t + d - .05: st.append((k, .11, ns, v + (8 if int((k - t) / .125) % 4 == 0 else 0))); k += .125
def sting(t, root=36, v=120):
    hit.append((t, .5, [root + 12, root + 15, root + 18, root + 24], v)); br.append((t, 1.1, [root + 12, root + 19, root + 24, root + 27], v)); tm.append((t, .8, root, 124)); pn.append((t, 1.4, [root - 12, root], 120)); dr.append((t, .4, 49, 104))
# 1 night, title
tre(0, c['father'], [60, 63, 67], 58); lo += [(0, 2.6, [36, 43], 92)]; tm += [(i * .5, .3, 36, 60 + i * 9) for i in range(5)]; sting(.45); ch.append((0, 2.8, [60, 67, 72, 75], 70))
# 2 proud father: pompous brass march
for i, n in enumerate((60, 60, 67, 67, 72, 67)): br.append((c['father'] + .1 + i * .4, .32, [n, n + 4 if i > 3 else n + 7], 92)); tm.append((c['father'] + .1 + i * .4, .2, 36 if i % 2 == 0 else 43, 84))
# 3 son: one held high note
tre(c['son'], 2.6, [72, 73], 62); lo.append((c['son'], 2.6, [35, 36], 84))
# 4 three zooms
for i in range(3): sting(c['shock'] + i * .62, 36 + i, 112 + i * 7)
lo.append((c['shock'] + 1.9, .8, [38, 39], 100))
# 5 guests: silence and a clock; 6 mother-in-law: sly pizzicato + bassoon
for i, n in enumerate((48, 51, 55, 54, 51, 48, 47, 48)): pz.append((c['mil'] + .05 + i * .33, .2, [n, n + 12], 100)); pn.append((c['mil'] + .05 + i * .33, .1, n - 12, 40))
# 7 son-in-law by the cauldron: tremolo rising
for i in range(6): tre(c['zyat'] + i * .5, .5, [60 + i, 63 + i, 66 + i], 60 + i * 6)
tm += [(c['zyat'] + i * .25, .2, 36, 60 + i * 5) for i in range(12)]
# 8 the egg: innocent music box, then a flat trombone
for i, n in enumerate((72, 76, 79, 84, 79)): ch.append((c['egg'] + .1 + i * .26, .5, n, 92))
# 9 call, 10 end card
sting(c['call'], 36, 124); tre(c['call'] + .3, 2.1, [60, 63, 67, 72], 84); lo.append((c['call'], 2.4, [36, 43], 110)); sting(c['end'], 41, 124)
for i, r in enumerate((41, 36, 43, 36)):
    t = c['end'] + i * 1.15; lo.append((t, 1.1, [r, r + 7], 92)); ch.append((t, 1.1, [r + 24, r + 27 + (i == 2), r + 31], 78)); tre(t, 1.1, [r + 24, r + 27 + (i == 2), r + 31], 54); tm.append((t, .4, r if r < 42 else r - 5, 84))
x = ra.midi('ep1', 60, [(44, 100, 50, st), (43, 116, 76, lo), (61, 104, 54, br), (47, 122, 64, tm), (0, 96, 60, pn), (45, 122, 72, pz), (55, 104, 64, hit), (48, 88, 64, ch), ('drums', 92, 64, dr)], .7)
m = ra.Mix(DUR); m.music(x, 1.)
m.fx(c['son'] + .05, K + 'phone/phone-vibrate-table.wav', .3, cut=.5)
for i in range(3): m.fx(c['shock'] + i * .62, K + 'cinematic-hits/cinematic-drum-big.wav', .55, cut=.6)
m.fx(c['guests'] + .1, SK + 'vinyl-scratch.wav', .45); m.fx(c['guests'] + .35, K + 'time/time-clock.wav', .7, cut=1.9); m.fx(c['guests'] + 1.5, K + 'impacts/impact-light-firm.wav', .5)
m.fx(c['zyat'] + 2.75, K + 'impacts/impact-heavy-soft.wav', .5); m.fx(c['egg'] + .05, K + 'shimmers/' + sorted(os.listdir(K + 'shimmers'))[0], .4); m.fx(c['egg'] + 1.45, SK + 'horn-fail-wah-wah-low.wav', .75, cut=1.4)
m.fx(c['call'], K + 'cinematic-hits/cinematic-thunder-big.wav', .5, cut=2.2); m.fx(c['end'] + 1.6, K + 'notifications/notification-success-chime.wav', .3); m.save('ep1', 1.3)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{ra.R}/ep1.wav', '-af', 'alimiter=limit=0.8:level=false', '-c:a', 'aac', '-b:a', '160k', f'{D}/ep1.m4a'], check=True)
