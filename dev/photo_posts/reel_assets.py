#!/usr/bin/env python3
"""Layers for the 26.12 Reels: photo background, cut-out animal, sticker animals. -> build/z/r/*.jpg|png"""
import os, cv2, numpy as np
import casting as c
R = f'{c.Z}/r'; os.makedirs(R, exist_ok=True); c.H = 1920
def layers(i, s, x, y, out, hue=None, cut=True, d=25):
    c.bg(i, s, x, y, 'r/' + out, hue=hue)
    if not cut: return
    im = cv2.imread(f'{R}/{out}.jpg'); m = cv2.warpAffine(c.mask(i), np.float32([[s, 0, x], [0, s, y]]), (c.W, c.H), flags=cv2.INTER_CUBIC)
    a = np.clip((m.astype(np.float32) - 90) / 130, 0, 1); cv2.imwrite(f'{R}/{out}_f.png', np.dstack([im, (a * 255).astype(np.uint8)]))
    k = cv2.dilate((m > 20).astype(np.uint8), np.ones((d, d), np.uint8)); sm = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA); km = cv2.resize(k, (270, 480), interpolation=cv2.INTER_NEAREST)
    f = cv2.resize(cv2.GaussianBlur(cv2.inpaint(sm, km, 5, cv2.INPAINT_TELEA), (0, 0), 2), (c.W, c.H), interpolation=cv2.INTER_CUBIC); w = cv2.GaussianBlur(k.astype(np.float32), (0, 0), d / 4)[..., None]
    cv2.imwrite(f'{R}/{out}.jpg', (im * (1 - w) + f * w).astype(np.uint8), [1, 93])
def sticker(i, w, out, crop=None, t=38, keep=1, pad=60):
    im = c.clean(cv2.imread(f'{c.Z}/{i}.jpg'), t); m = c.mask(i)
    if crop: x0, y0, x1, y1 = crop; im, m = im[y0:y1, x0:x1], m[y0:y1, x0:x1]
    n, l, st, _ = cv2.connectedComponentsWithStats((m > 110).astype(np.uint8)); big = np.isin(l, 1 + np.argsort(-st[1:, 4])[:keep]); m = np.where(cv2.dilate(big.astype(np.uint8), np.ones((9, 9))) > 0, m, 0).astype(np.uint8)
    ys, xs = np.where(m > 110); a, b, d, e = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; im, m = im[d:e, a:b], m[d:e, a:b]; s = w / im.shape[1]; sz = (w, round(im.shape[0] * s)); q = cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA
    im = cv2.resize(im, sz, interpolation=q); m = cv2.resize(m, sz, interpolation=q); im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_REPLICATE); m = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    im = cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 1.6), -.4, 0); al = np.clip((m.astype(np.float32) - 90) / 130, 0, 1)
    o = cv2.dilate((m > 110).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37))); o = cv2.GaussianBlur(o, (0, 0), 5); o = np.clip((o.astype(np.float32) - 105) / 45, 0, 1); a3 = al[..., None]
    cv2.imwrite(f'{R}/{out}.png', np.dstack([im * a3 + np.float32([238, 250, 253]) * (1 - a3), np.maximum(o, al) * 255]).astype(np.uint8)); print(out, im.shape)
if __name__ == '__main__' and os.environ.get('ONE'): layers(1556, 1.35, -635, 700, 'a4', d=7)
elif __name__ == '__main__':
    layers(1920, 1.35, -347, 640, 'a1', cut=False); layers(1113, 1.2, -342, 630, 'a2', hue=(72, .8, .86, .55, 45)); layers(203, 1.2, 28, -30, 'a3'); layers(1556, 1.35, -635, 700, 'a4', d=7); layers(117, 1.45, -360, 560, 'a5'); layers(1921, 1.35, -340, 1000, 'a6')
    im = cv2.imread(f'{R}/a2.jpg').astype(np.float32); u = np.linspace(0, 1, 1080)[None, :, None]; cv2.imwrite(f'{R}/a2.jpg', np.clip(im[:, 4:44].mean(1)[:, None] * (1 - u) + im[:, -44:-4].mean(1)[:, None] * u + np.random.default_rng(0).normal(0, 1.5, (1920, 1080, 1)), 0, 255).astype(np.uint8), [1, 93])
    layers(1834, 1.5, -430, 560, 'd1', cut=False)
    for a in ((846, 1300, 's1'), (88, 980, 's2'), (89, 1000, 's3'), (64, 720, 's4'), (670, 980, 's5'), (574, 1000, 's6'), (287, 900, 's7'), (865, 980, 's8')): sticker(*a, keep=2 if a[0] == 846 else 1)
    # penguins, each on its own
    im = c.clean(cv2.imread(f'{c.Z}/1945.jpg')); m = c.mask(1945); n, l, st, _ = cv2.connectedComponentsWithStats((m > 90).astype(np.uint8)); ids = 1 + np.argsort(-st[1:, 4])[:2]
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); h[..., 1] = (h[..., 1] * .12).astype(np.uint8); im = cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
    for k, j in enumerate(sorted(ids, key=lambda j: st[j, 0]), 1):
        x, y, w, hh = st[j, :4]; mm = np.where(cv2.dilate((l == j).astype(np.uint8), np.ones((7, 7))) > 0, m, 0).astype(np.uint8)[y:y + hh, x:x + w]; a = np.clip((mm.astype(np.float32) - 100) / 120, 0, 1)
        s = 1.25; q = np.dstack([im[y:y + hh, x:x + w], (a * 255).astype(np.uint8)]); cv2.imwrite(f'{R}/p{k}.png', cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)); print('p', k, q.shape)
