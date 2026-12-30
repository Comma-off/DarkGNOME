#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 comma
"""ColorOS-style wallpaper: flowing layered waves. Edit WAVES and re-run."""
import os
import numpy as np
from PIL import Image
from variant import LIGHT, NAME

OUT = os.environ.get('OUT', os.path.expanduser(f'~/.local/share/backgrounds/{NAME}.png'))
W, H = 3440, 1440            # GNOME crops this to fit narrower screens
SKY = ((8, 9, 13), (17, 20, 32))

# Back to front. height: where the crest sits (0 top, 1 bottom); swell: (amplitude, waves, shift)
WAVES = [
    dict(height=.60, swell=[(.20, .62, .55), (.05, 1.5, .10)], crest=(92, 74, 214), deep=(24, 22, 60)),
    dict(height=.70, swell=[(.17, .80, .05), (.04, 1.9, .60)], crest=(48, 108, 240), deep=(16, 30, 76)),
    dict(height=.81, swell=[(.12, .70, .72), (.035, 2.1, .25)], crest=(36, 168, 214), deep=(12, 40, 68)),
    dict(height=.93, swell=[(.08, 1.05, .30), (.02, 2.6, .80)], crest=(28, 52, 104), deep=(9, 14, 30)),
]

SHADOW = .35
if LIGHT:
    SKY, SHADOW = ((246, 248, 253), (220, 230, 250)), .10
    for wave, (crest, deep) in zip(WAVES, [((180, 164, 255), (224, 218, 255)), ((132, 176, 255), (206, 222, 255)),
                                           ((128, 214, 244), (210, 240, 252)), ((168, 190, 240), (228, 235, 252))]):
        wave.update(crest=crest, deep=deep)

def main():
    x = np.linspace(0, 1, W)[None, :]
    y = np.linspace(0, 1, H)[:, None]
    img = np.array(SKY[0]) + (np.array(SKY[1]) - np.array(SKY[0])) * y[..., None]
    img = np.repeat(img, W, 1)
    for wave in WAVES:
        edge = wave['height'] + sum(a * np.sin(2 * np.pi * (n * x + p)) for a, n, p in wave['swell'])
        depth = y - edge                                   # >0 below the crest
        shade = np.clip(depth / .38, 0, 1) ** .7
        colour = (np.array(wave['crest']) * (1 - shade[..., None])
                  + np.array(wave['deep']) * shade[..., None])
        # soft shadow cast upwards, then the wave itself with an anti-aliased edge
        img *= 1 - SHADOW * np.exp(-np.clip(-depth, 0, None) / .035)[..., None]
        cover = np.clip(depth * H / 1.5 + .5, 0, 1)[..., None]
        img = img * (1 - cover) + colour * cover
    img += np.random.default_rng(1).uniform(-.8, .8, (H, W, 1))     # no banding
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(OUT)
    print('wallpaper ->', OUT)

if __name__ == '__main__':
    main()
