"""The Terminus's paper, drawn (T2, 2 Dec 2026): green-bar fan-fold at the scale of the concept picture, not a stripe.

Concept (C:/studio-data/sz/film/concept/terminus.png): pale cream and mint bars about 32 units tall, soft edged and a little mottled, sheets that join at
creases (a dark hairline with a perforation row, a pillow of light between), a faint printed ledger under the tint, nothing contrasty. T1's tile was 16 hard
bars of 8 units: the reviewers' "every surface the same repeating green stripe".

    paper_set(out_dir) -> {'wall_a': (colour, normal), 'wall_b': ..., 'floor_a': ..., 'floor_b': ..., 'times': ...}   pictures written once into out_dir

A tile is 256 x 256 units at 1024 px (4 px a unit): bars of 32 units, two sheets of 128 across. Variant b has other tints, other bar phase and a mottle of
its own, so two halves of a wall (or the floor and the benches) do not repeat each other. The floor is the wall's picture turned a quarter (the bars cross
the platform, as one sheet laid along it). Normal maps tile (periodic gradients).
"""
import os

import numpy as np
from PIL import Image

N = 1024                     # px
UNITS = 256.0                # units a tile
PPU = N / UNITS              # 4 px a unit
BAR = 32.0                   # units, one bar (cream or mint)
SHEET = 128.0                # units, one sheet between two creases
OLD_TILE = r'C:\studio-data\sz\film\art\terminus\paper_greenbar_tile.png'
OLD_TIMES = r'C:\studio-data\sz\film\art\terminus\paper_times_column.png'


def _tileable_noise(rng, size, cells, octaves=3, gain=0.5):
    """periodic value noise in [0, 1]: sums of cosine-smoothed lattices of `cells` cells a side, doubling per octave"""
    out = np.zeros((size, size), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = cells * (2 ** o)
        lat = rng.random((c, c)).astype(np.float32)
        # bilinear (cosine) upsample with wraparound
        xs = (np.arange(size) / size * c)
        i0 = np.floor(xs).astype(int) % c
        i1 = (i0 + 1) % c
        t = xs - np.floor(xs)
        t = (1 - np.cos(t * np.pi)) * 0.5
        a = lat[i0][:, i0] * (1 - t)[None, :] + lat[i0][:, i1] * t[None, :]
        b = lat[i1][:, i0] * (1 - t)[None, :] + lat[i1][:, i1] * t[None, :]
        out += amp * (a * (1 - t)[:, None] + b * t[:, None])
        tot += amp
        amp *= gain
    return out / tot


def _smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _text_mask(flip):
    """the old tile's faint ledger digits as a mask [0, 1] (its ink is darker than its bar tint), halved and tiled 2 x 2 with flips so no quarter repeats"""
    im = np.asarray(Image.open(OLD_TILE).convert('L'), np.float32) / 255.0
    # local background: the bar rows are 64 px, the digits are darker than their own row's median
    h = im.shape[0]
    rows = im.reshape(h // 64, 64, -1)
    med = np.median(rows, axis=(1, 2), keepdims=True)
    m = np.clip((med - rows) / 0.12, 0, 1).reshape(h, -1)
    m = np.asarray(Image.fromarray((m * 255).astype('uint8')).resize((N // 2, N // 2), Image.LANCZOS), np.float32) / 255.0
    top = np.concatenate([m, m[:, ::-1]], axis=1)
    bot = np.concatenate([m[::-1, :], m[::-1, ::-1]], axis=1)
    out = np.concatenate([top, bot], axis=0)
    return np.roll(out, flip, axis=(0, 1))


def _height(rng, phase):
    """paper height (units, ~0.5 at most): a pillow on each sheet, v grooves at the creases (x = 0 and 128), fibre"""
    u = (np.arange(N) / PPU)[None, :] * np.ones((N, 1), np.float32)            # x in units
    v = (np.arange(N) / PPU)[:, None] * np.ones((1, N), np.float32)
    sx = np.mod(u + phase, SHEET)                                              # position inside a sheet
    d = np.minimum(sx, SHEET - sx)                                             # distance to the nearest crease
    pillow = 0.55 * (1 - np.cos(np.minimum(d, 40.0) / 40.0 * np.pi * 0.5)) * 0.5 * 2   # rises away from the crease
    groove = -0.9 * np.exp(-(d / 1.3) ** 2)
    # a horizontal soft fold at every second bar edge: the fan-fold of the other direction (sheet height 64 = two bars)
    sy = np.mod(v + phase * 0.5, 64.0)
    dy = np.minimum(sy, 64.0 - sy)
    fold = -0.35 * np.exp(-(dy / 1.1) ** 2) + 0.18 * (1 - np.cos(np.minimum(dy, 16.0) / 16.0 * np.pi * 0.5))
    fibre = (_tileable_noise(rng, N, 128, 1) - 0.5) * 0.10
    return pillow + groove + fold + fibre


def _normal(h):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * PPU           # d height / d unit
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * PPU
    k = 1.0
    nx, ny, nz = -gx * k, -gy * k, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5
    return Image.fromarray((n * 255 + 0.5).astype('uint8'), 'RGB')


def _wall(seed, cream, mint, phase, bar_phase):
    rng = np.random.default_rng(seed)
    v = (np.arange(N) / PPU)[:, None] * np.ones((1, N), np.float32)
    u = (np.arange(N) / PPU)[None, :] * np.ones((N, 1), np.float32)
    # bars: soft square wave, 32 cream / 32 mint, edges 2.5 units wide
    b = np.mod(v + bar_phase, 2 * BAR) / BAR                                   # 0..2
    s = _smoothstep(0.0, 0.16, b) * (1 - _smoothstep(1.0, 1.16, b))   # mint where b in (0,1)
    s = np.clip(s, 0, 1)
    cream = np.array(cream, np.float32)
    mint = np.array(mint, np.float32)
    col = cream[None, None, :] * (1 - s[..., None]) + mint[None, None, :] * s[..., None]
    # sheet to sheet tone (two sheets across a tile), the lower one slightly different
    sheet = np.floor(np.mod(u + phase, UNITS) / SHEET)
    col *= (1.0 + (sheet[..., None] - 0.5) * 0.045)
    # tint mottle: a printer's uneven inking, big soft blobs, and a fine grain
    mott = _tileable_noise(rng, N, 4, 4)
    col *= (1.0 + (mott[..., None] - 0.5) * 0.10)
    col[..., :] *= (1.0 + (s[..., None]) * (mott[..., None] - 0.5) * 0.10)       # the ink is the uneven part
    grain = _tileable_noise(rng, N, 256, 1)
    col *= (1.0 + (grain[..., None] - 0.5) * 0.045)
    # pillow shading: lighter in the middle of a sheet, a little darker at the creases and fold lines
    h = _height(rng, phase)
    col *= (0.93 + 0.20 * np.clip(h + 0.3, 0, 0.9)[..., None])
    # crease hairline (dark, 0.6 units) and its perforation (a dotted row 3 units apart)
    sx = np.mod(u + phase, SHEET)
    d = np.minimum(sx, SHEET - sx)
    line = np.exp(-(d / 0.55) ** 2)
    dots = (np.mod(v, 3.0) < 1.1).astype(np.float32) * np.exp(-(d / 0.9) ** 2)
    pass      # T2: the joints are geometry (terminus.creases); no hairline in the picture
    # the ledger under the tint
    txt = _text_mask(int(rng.integers(0, 512)))
    col *= (1.0 - 0.22 * txt[..., None])
    img = Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype('uint8'), 'RGB')
    return img, _normal(h)


def times_tile():
    """one column face: 48 x 192 units, the 23:47 ledger of the old picture on bars of the new scale, both perforation margins"""
    old = np.asarray(Image.open(OLD_TIMES).convert('RGB'), np.float32) / 255.0      # 256 x 1024 px: 48 x 192 units
    h, w = old.shape[:2]
    lum = old @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    ink = (lum < 0.45).astype(np.float32)                                              # digits and the hole shadows
    ink = np.asarray(Image.fromarray((ink * 255).astype('uint8')).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(0.6)), np.float32) / 255.0
    rng = np.random.default_rng(77)
    ppu_x, ppu_y = w / 48.0, h / 192.0                                                 # 5.33 px a unit
    v = (np.arange(h) / ppu_y)[:, None] * np.ones((1, w), np.float32)
    u = (np.arange(w) / ppu_x)[None, :] * np.ones((h, 1), np.float32)
    b = np.mod(v + 8.0, 2 * 24.0) / 24.0                                               # bars of 24 units: this is a narrow face, 8 across 192
    s = _smoothstep(0.0, 0.1, b) * (1 - _smoothstep(1.0, 1.1, b))
    col = np.array((0.91, 0.89, 0.83), np.float32)[None, None, :] * (1 - s[..., None]) + np.array((0.82, 0.87, 0.80), np.float32)[None, None, :] * s[..., None]
    nz = np.asarray(Image.fromarray((_tileable_noise(rng, 256, 4, 3) * 255).astype('uint8')).resize((w, h)), np.float32) / 255.0
    col *= (1.0 + (nz[..., None] - 0.5) * 0.10)
    # margins' hole rows are in the old picture: keep them from it (light holes) by copying where the old picture is much brighter than its bars (none): use ink for both
    col = col * (1.0 - 0.88 * ink[..., None])
    # fold hairlines at the margin perforations (x = 7 and 41 units) and a crease every 96 units
    for xm in (7.5, 40.5):
        col *= (1.0 - 0.10 * np.exp(-((u - xm) / 0.5) ** 2)[..., None])
    col *= (1.0 - 0.16 * np.exp(-((np.mod(v, 96.0) - 0.0) / 0.5) ** 2)[..., None])
    return Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype('uint8'), 'RGB')


def paper_set(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    files = {}
    spec = {'a': (11, (0.91, 0.89, 0.83), (0.82, 0.87, 0.80), 0.0, 0.0),
            'b': (23, (0.92, 0.90, 0.84), (0.80, 0.86, 0.79), 40.0, 32.0)}
    for k, (seed, cream, mint, ph, bp) in spec.items():
        wc, wn = _wall(seed, cream, mint, ph, bp)
        p = {'wall_' + k: wc, 'wall_%s_n' % k: wn,
             'floor_' + k: wc.transpose(Image.Transpose.ROTATE_90), 'floor_%s_n' % k: _rot_normal(wn)}
        for name, im in p.items():
            fp = os.path.join(out_dir, 'paper_%s.png' % name)
            im.save(fp)
            files[name] = fp
    fp = os.path.join(out_dir, 'paper_times.png')
    times_tile().save(fp)
    files['times'] = fp
    return files


def _rot_normal(n):
    """the normal map turned a quarter with its picture: rotate the pixels, then rotate the tangent vector the same way (x' = -y... as ROTATE_90 maps (x, y) -> (y, -x))"""
    a = np.asarray(n.transpose(Image.Transpose.ROTATE_90), np.float32) / 255.0 * 2 - 1
    x, y = a[..., 0].copy(), a[..., 1].copy()
    # ROTATE_90 is counter-clockwise in image space: old +x (right) becomes up (image -y), old +y (down) becomes right (+x)
    a[..., 0] = y
    a[..., 1] = -x
    return Image.fromarray(((a * 0.5 + 0.5) * 255 + 0.5).astype('uint8'), 'RGB')


if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else r'C:\studio-data\sz\film\terminus2\art'
    print(paper_set(out))
