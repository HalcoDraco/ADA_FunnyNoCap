#!/usr/bin/env python3
"""Crumpled-paper texture of the page background: src/assets/paper.webp, a seamless tile.

Paper that was crumpled and smoothed out again is a set of small facets between sharp creases. Each facet is a cell
of a Voronoi diagram that bulges a little and has its own random tilt; light from the top left gives patches of
shade with straight edges, and three sizes of cells are added up. The tile is one warm shadow colour with a low alpha.
It is computed at 600 px and shown at 900, which softens the creases and keeps the file small. Same seed, same file.

Run in the analysis environment (numpy, scipy, Pillow):  python website/scripts/paper_texture.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

OUT = Path(__file__).resolve().parents[1] / 'src/assets/paper.webp'
SIZE = 600                                              # px; global.css shows the tile at 900
SCALES = [(46, 1.0), (170, .7), (480, .3)]              # facets per tile, strength of their shade
SHADOW, ALPHA = (96, 74, 44), 19                       # colour, strongest alpha (of 255)

rng = np.random.default_rng(5)
blur = lambda a, s: gaussian_filter(a, s, mode='wrap')
yx = np.stack(np.mgrid[0:SIZE, 0:SIZE].astype(float), -1).reshape(-1, 2)
shade = np.zeros((SIZE, SIZE))
for n, strength in SCALES:
    points = rng.uniform(0, SIZE, (n, 2))
    tree = cKDTree(points, boxsize=SIZE)                # boxsize: distances wrap around, so the tile is seamless
    (d1, d2), cell = (a.T for a in tree.query(yx, k=2))
    tilt = rng.normal(size=n)[cell[0]].reshape(SIZE, SIZE)
    away = (yx - points[cell[0]] + SIZE / 2) % SIZE - SIZE / 2      # from the middle of the facet
    bulge = (away.sum(1) / np.sqrt(SIZE * SIZE / n)).reshape(SIZE, SIZE)
    edge = np.exp(-(d2 - d1) / 2.2).reshape(SIZE, SIZE)             # a thin crease where two facets meet
    shade += strength * blur(.6 * tilt + 1.1 * bulge + .5 * edge, .7)
shade -= blur(shade, 75)                                # broad patches of shade would look like stains
alpha = np.clip((shade + 1.1 * shade.std()) / (3.4 * shade.std()), 0, 1) * ALPHA
tile = np.zeros((SIZE, SIZE, 4), np.uint8)
tile[..., :3], tile[..., 3] = SHADOW, np.round(alpha)
Image.fromarray(tile).save(OUT, 'WEBP', quality=10, alpha_quality=40, method=6, exact=True)
print(f'wrote {OUT.name}: {OUT.stat().st_size / 1024:.0f} KB')
