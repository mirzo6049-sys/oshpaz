#!/usr/bin/env python3
"""Cuts the five studio portraits (p1..p5.png, flat dark green backdrop) out -> c1..c5.png, trimmed. Run where the pictures are."""
import cv2, numpy as np
for i in range(1, 6):
    a = cv2.imread(f'p{i}.png').astype(np.float32); h, w = a.shape[:2]
    # the backdrop is smooth: fit it from the empty top and the side strips, then take the distance to it
    ys = np.concatenate([np.repeat(np.arange(0, h // 5, 16), w // 16), np.tile(np.arange(0, h - 60, 16), 6)]); xs = np.concatenate([np.tile(np.arange(0, w - w % 16, 16), len(np.arange(0, h // 5, 16))), np.repeat([6, 24, 48, w - 48, w - 24, w - 6], len(np.arange(0, h - 60, 16)))])
    f = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, y * y, x * y], -1)
    P = f(xs / w, ys / h); s = cv2.GaussianBlur(a, (0, 0), 3)[ys, xs]; k = np.abs(s - np.median(s, 0)).max(1) < 40; K = np.linalg.lstsq(P[k], s[k], rcond=None)[0]
    Y, X = np.mgrid[:h, :w]; bg = (f((X / w).ravel(), (Y / h).ravel()) @ K).reshape(h, w, 3).astype(np.float32)
    d = np.abs(a - bg).max(2); lo, sp = (6, 9) if i == 4 else (14, 26)  # 4: near-black hair on a near-black backdrop
    m = np.clip((d - lo) / sp, 0, 1)
    if i == 4: m = np.where((Y < h * .73) & (X > w * .5) & (X < w * .67), m, np.clip((d - 14) / 26, 0, 1))
    hard = (m > .5).astype(np.uint8); hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, np.ones((9, 9) if i != 4 else (25, 25), np.uint8)); n, L, S, _ = cv2.connectedComponentsWithStats(hard); big = (L == 1 + S[1:, 4].argmax()).astype(np.uint8)
    # fill the holes (dark hair, shadows), keep real gaps bigger than the limit
    n, L, S, _ = cv2.connectedComponentsWithStats(1 - big)
    for j in range(1, n):
        x, y, ww, hh, ar = S[j]
        if x > 0 and y > 0 and x + ww < w and ar < 9000: big[L == j] = 1
    inner = cv2.erode(big, np.ones((7, 7), np.uint8)); al = np.maximum(inner, m * cv2.dilate(big, np.ones((3, 3), np.uint8)))
    al = cv2.GaussianBlur(al.astype(np.float32), (0, 0), .8); q = np.clip(al, .05, 1)[..., None]; fg = np.clip((a - bg * (1 - q)) / q, 0, 255)
    g = fg[..., 1]; lim = np.maximum(fg[..., 0], fg[..., 2]) + 4; e = (al < .98); fg[..., 1] = np.where(e, np.minimum(g, lim), g)  # green spill on the edge
    yy, xx = np.where(big); y0, x0, x1 = yy.min(), xx.min(), xx.max(); cv2.imwrite(f'c{i}.png', np.dstack([fg, al * 255]).astype(np.uint8)[max(0, y0 - 8):, max(0, x0 - 8):x1 + 8]); print(i, x1 - x0, h - y0)
