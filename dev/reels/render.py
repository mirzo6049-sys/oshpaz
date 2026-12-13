#!/usr/bin/env python3
"""Render Oshpaz Reels: python3 render.py [name ...] [--stills t1,t2,...]
Writes build/<name>.mp4 (1080x1920, 30 fps, H.264 + AAC) and build/<name>-cover.jpg.
Needs playwright (chromium) and ffmpeg."""
import os, sys, subprocess, shutil
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
OUT = os.path.join(D, 'build')
os.makedirs(OUT, exist_ok=True)

g = os.path.join(D, 'grain.png')
if not os.path.exists(g):
    n = np.random.default_rng(3).normal(128, 40, (740, 740)).clip(0, 255).astype('uint8')
    Image.fromarray(n, 'L').save(g)

from lib import W, H, FPS  # noqa: E402
from reels import R  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    stills = None
    for a in sys.argv[1:]:
        if a.startswith('--stills='):
            stills = [float(x) for x in a.split('=')[1].split(',')]
    names = args or list(R)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={'width': W, 'height': H})
        for name in names:
            html, dur, snd, cover_t = R[name]()
            hp = os.path.join(OUT, f'{name}.html')
            open(hp, 'w').write(html)
            pg.goto('file://' + hp)
            pg.wait_for_timeout(600)
            if stills is not None:
                for t in stills:
                    pg.evaluate(f'seek({t})')
                    pg.screenshot(path=os.path.join(OUT, f'{name}-s{t:05.2f}.jpg'), type='jpeg', quality=80)
                continue
            fd = os.path.join(OUT, f'{name}-frames')
            shutil.rmtree(fd, ignore_errors=True)
            os.makedirs(fd)
            nf = int(round(dur * FPS))
            for f in range(nf):
                pg.evaluate(f'seek({f / FPS})')
                pg.screenshot(path=os.path.join(fd, f'{f:05d}.jpg'), type='jpeg', quality=92)
            pg.evaluate(f'seek({cover_t})')
            pg.screenshot(path=os.path.join(OUT, f'{name}-cover.jpg'), type='jpeg', quality=95)
            wav = os.path.join(OUT, f'{name}.wav')
            snd(wav)
            mp4 = os.path.join(OUT, f'{name}.mp4')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(fd, '%05d.jpg'),
                            '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                            '-profile:v', 'high', '-r', str(FPS),
                            '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                            '-shortest', '-movflags', '+faststart', mp4], check=True)
            shutil.rmtree(fd)
            print(name, 'ok', f'{dur:.1f}s', nf, 'frames')
        br.close()


if __name__ == '__main__':
    main()
