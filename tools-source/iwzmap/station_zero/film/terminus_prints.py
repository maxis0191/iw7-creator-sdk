"""The Terminus's printed footprints, composed (T2, 2 Dec 2026).

T1 laid 63 decals of a 96-unit picture holding 12 tiny pairs each: at the player's eye it read as a carpet pattern, not as footsteps. The concept has
clean pairs, each about 34 units long, spaced two lengths apart, all walking toward the platform edge. This module cuts the 12 pairs out of
film/art `footprints_printed.png` (dotted boot soles, 12 different treads) and composes FIELDS: one picture a field of `size` units (4 px a unit), pairs
on a staggered grid with a jitter, a small turn, a fade now and then, every field its own arrangement, with rectangles left clear (the machine's post,
the arrival slots, the columns, the benches). The decals are placed toes toward the edge exactly as T1's were (rot 180, the picture's top to the south).

    fields(out_dir, nx, ny, size, origin, clear) -> [(png, (cx, cy))]
"""
import os

import numpy as np
from PIL import Image

SRC = r'C:\studio-data\sz\film\art\terminus\footprints_printed.png'
PPU = 4.0           # px a unit in a field picture
PAIR_LEN = 40.0     # units, a pair from toe to heel


def pairs_from_sheet():
    """the 12 pairs of the sheet, each an RGBA crop; found as connected blobs of the alpha after a dilation that joins the dots of a sole"""
    from scipy import ndimage as ndi
    im = Image.open(SRC).convert('RGBA')
    a = np.asarray(im)[..., 3] > 20
    blobs, n = ndi.label(ndi.binary_dilation(a, iterations=10))
    out = []
    for k in range(1, n + 1):
        ys, xs = np.where(blobs == k)
        if len(ys) < 3000:
            continue
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        crop = im.crop(box)
        m = ndi.binary_dilation(a[box[1]:box[3], box[0]:box[2]] & (blobs[box[1]:box[3], box[0]:box[2]] == k), iterations=1)
        arr = np.asarray(crop).copy()
        arr[..., 3] = np.where(blobs[box[1]:box[3], box[0]:box[2]] == k, arr[..., 3], 0)
        out.append(Image.fromarray(arr, 'RGBA'))
    return out


def fields(out_dir, nx, ny, size, origin, clear, seed=5, prefix='steps'):
    """nx * ny square fields of `size` units; field (i, j) is centred at origin + (size * (i + 0.5), size * (j + 0.5)); `clear` = [(x0, y0, x1, y1)] in world units
    where no pair is drawn. -> [(png path, (cx, cy), pair count)]"""
    os.makedirs(out_dir, exist_ok=True)
    pairs = pairs_from_sheet()
    rng = np.random.default_rng(seed)
    px = int(size * PPU)
    res = []
    for j in range(ny):
        for i in range(nx):
            cx, cy = origin[0] + size * (i + 0.5), origin[1] + size * (j + 0.5)
            PAD = 120
            canvas = Image.new('RGBA', (px + 2 * PAD, px + 2 * PAD), (0, 0, 0, 0))
            n = 0
            cols, rows = 5, 5
            sx, sy = size / cols, size / rows
            for r in range(rows):
                for c in range(cols):
                    # a staggered grid: odd rows shifted half a column, a jitter of a fifth of the cell
                    ux = (c + 0.5 + (0.5 if r % 2 else 0.0)) * sx + rng.uniform(-0.2, 0.2) * sx
                    uy = (r + 0.5) * sy + rng.uniform(-0.18, 0.18) * sy
                    if ux > size - 14.0:
                        ux -= size                      # the staggered row wraps its last pair out of the field
                        continue
                    wx, wy = cx - size / 2 + ux, cy - size / 2 + uy
                    if any(x0 - 20.0 < wx < x1 + 20.0 and y0 - 22.0 < wy < y1 + 22.0 for x0, y0, x1, y1 in clear):
                        continue
                    p = pairs[int(rng.integers(0, len(pairs)))]
                    s = PAIR_LEN * PPU / p.size[1]
                    p = p.resize((max(1, int(p.size[0] * s)), max(1, int(p.size[1] * s))), Image.LANCZOS)
                    a = np.asarray(p).copy()
                    from PIL import ImageFilter
                    al = Image.fromarray(a[..., 3]).filter(ImageFilter.MaxFilter(3))      # the dots thicken: a printed black sole, not a stipple
                    a[..., 3] = np.asarray(al)
                    a[..., :3] = (a[..., :3] * 0.6).astype('uint8')
                    p = Image.fromarray(a, 'RGBA')
                    p = p.rotate(float(rng.uniform(-9, 9)), expand=True, resample=Image.BICUBIC)
                    fade = float(rng.choice([1.0, 1.0, 1.0, 0.8, 0.6]))
                    if fade < 1.0:
                        a = np.asarray(p).copy()
                        a[..., 3] = (a[..., 3] * fade).astype('uint8')
                        p = Image.fromarray(a, 'RGBA')
                    canvas.alpha_composite(p, (int(ux * PPU - p.size[0] / 2) + PAD, int(uy * PPU - p.size[1] / 2) + PAD))
                    n += 1
            canvas = canvas.crop((PAD, PAD, PAD + px, PAD + px))
            png = os.path.join(out_dir, '%s_%d_%d.png' % (prefix, i, j))
            canvas.save(png)
            res.append((png, (cx, cy), n))
    return res
