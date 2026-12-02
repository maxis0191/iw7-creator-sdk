"""terminus_tiles2: the Terminus's tile pictures, pass 2 (T4, 2 Dec 2026): 1024 px (twice the texel density), soft bevelled tile edges, per-tile tone and gloss, a normal map,
dark dirty grout, chipped corners, grime; a duller floor with only a few muted accent tiles. Seamless by wrapping.

    wall, wall_dirty, dado, dado_mid, dado_dirty, stripe, floor  ->  <name>_c.png, <name>_g.png, <name>_n.png
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import terminus_tiles as TT

MIN_BYTE = TT.MIN_BYTE


def _smooth(a):
    return a * a * (3.0 - 2.0 * a)


def tile_field(px, cols, rows, bond, pick, seed, grout, gl_tile, gl_grout, bevel, tone=0.07, chips=0.04):
    """bevelled tiles, running bond or a grid, wrapped. pick(rnd) -> (r, g, b). -> colour (px, px, 3), gloss, height"""
    rnd = random.Random(seed)
    nr = np.random.RandomState(seed)
    tw, th = px // cols, px // rows
    W2 = px + tw
    col = np.zeros((px, W2, 3), np.float32)
    gl = np.zeros((px, W2), np.float32)
    hgt = np.zeros((px, W2), np.float32)
    have = np.zeros((px, W2), bool)
    g = 1
    b = max(2, bevel)
    mott = nr.normal(0, 1, (px, W2)).astype(np.float32)
    for j in range(rows):
        off = (tw // 2) if (bond and j % 2) else 0
        for i in range(cols + 1):
            x0, y0 = i * tw + off + g, j * th + g
            w, h = tw - 2 * g, th - 2 * g
            if x0 + w > W2:
                continue
            c = np.array(pick(rnd), np.float32) * rnd.uniform(1.0 - tone, 1.0 + tone)
            yy, xx = np.mgrid[0:h, 0:w]
            dt, dl, db, dr = yy, xx, h - 1 - yy, w - 1 - xx
            d = np.minimum(np.minimum(dt, dl), np.minimum(db, dr)).astype(np.float32)
            hh = _smooth(np.clip(d / b, 0, 1))
            lit = (np.clip(1 - dt / b, 0, 1) + np.clip(1 - dl / b, 0, 1)) * 0.5 - (np.clip(1 - db / b, 0, 1) + np.clip(1 - dr / b, 0, 1)) * 0.5
            grad = rnd.uniform(-0.06, 0.06) * (xx / w - 0.5) + rnd.uniform(-0.05, 0.05) * (yy / h - 0.5)
            shade = 1.0 + 0.16 * lit + grad + 0.02 * mott[y0:y0 + h, x0:x0 + w]
            t = c[None, None, :] * shade[:, :, None]
            if rnd.random() < chips:                       # a chipped corner: the biscuit shows
                k = rnd.randint(max(2, b), 3 * b)
                cx, cy = rnd.choice((0, w - 1)), rnd.choice((0, h - 1))
                m = (np.abs(xx - cx) + np.abs(yy - cy)) < k
                t[m] = np.array((158, 146, 124), np.float32)
                hh = np.where(m, 0.4, hh)
            col[y0:y0 + h, x0:x0 + w] = t
            gl[y0:y0 + h, x0:x0 + w] = rnd.uniform(*gl_tile) * (0.85 + 0.15 * hh)
            hgt[y0:y0 + h, x0:x0 + w] = hh
            have[y0:y0 + h, x0:x0 + w] = True
    gcol = np.array(grout, np.float32)[None, None, :] * (0.8 + 0.12 * mott[:, :, None])
    col = np.where(have[:, :, None], col, gcol)
    gl = np.where(have, gl, gl_grout)
    out = []
    for a in (col, gl, hgt, have):
        f = a[:, :px].copy()
        tail = a[:, px:px + tw]
        mk = have[:, px:px + tw]
        if a.ndim == 3:
            f[:, :tw] = np.where(mk[:, :, None], tail, f[:, :tw])
        else:
            f[:, :tw] = np.where(mk, tail, f[:, :tw])
        out.append(f)
    return out[0], out[1], out[2]


def _normal(hgt, strength=1.6):
    gx = np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)
    gy = np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)
    n = np.dstack([-gx * strength, gy * strength, np.ones_like(hgt)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype('uint8'), 'RGB')


def _finish(col, gl, hgt, px, seed, craze=0.5, stain=0.0, dirt=0.0):
    """crazing hairlines, water-run stains, a low-frequency dirt mottle -> (colour, gloss, normal) PIL images"""
    rnd = random.Random(seed + 5)
    im = Image.fromarray(np.clip(col, MIN_BYTE, 255).astype('uint8'), 'RGB')
    s = px / 512.0
    ov = Image.new('RGBA', (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(int(px * craze)):
        x, y = rnd.uniform(0, px), rnd.uniform(0, px)
        a = rnd.choice((0.0, math.pi / 2)) + rnd.gauss(0, 0.25)
        ln = rnd.uniform(5, 22) * s
        for ox in (-px, 0, px):
            for oy in (-px, 0, px):
                d.line([x + ox, y + oy, x + ox + ln * math.cos(a), y + oy + ln * math.sin(a)], fill=(40, 34, 28, 80), width=1)
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    for _ in range(int(6 * stain)):
        x, y, w, h = rnd.uniform(0, px), rnd.uniform(0, px), rnd.uniform(10, 30) * s, rnd.uniform(60, 200) * s
        sp = Image.new('L', (px, px), 0)
        ImageDraw.Draw(sp).ellipse([x - w, y - h * 0.3, x + w, y + h], fill=int(60 + 60 * min(stain, 1.5)))
        sp = sp.filter(ImageFilter.GaussianBlur(w * 0.8))
        im = Image.composite(Image.new('RGB', (px, px), (70, 52, 34)), im, sp)
    if dirt:
        lo = Image.effect_noise((px // 16, px // 16), 90).filter(ImageFilter.GaussianBlur(2.0)).resize((px, px), Image.BICUBIC)
        a = np.asarray(lo).astype(np.float32) / 255.0
        mul = (1.0 - dirt) + dirt * (0.55 + 0.9 * a)
        im = Image.fromarray(np.clip(np.asarray(im).astype(np.float32) * mul[:, :, None], MIN_BYTE, 255).astype('uint8'), 'RGB')
    return im, Image.fromarray(np.clip(gl, 0, 255).astype('uint8'), 'L'), _normal(hgt)


def brick(palette, px=1024, cols=8, rows=16, seed=1, grout=(46, 40, 34), gl_tile=(200, 246), craze=0.6, stain=0.0, dirt=0.0):
    col, gl, hgt = tile_field(px, cols, rows, True, lambda r: r.choice(palette), seed, grout, gl_tile, 40, bevel=int(3 * px / 512))
    return _finish(col, gl, hgt, px, seed, craze, stain, dirt)


def floor(px=1024, n=16, seed=1981):
    """16 x 16 tiles a repeat: duller grey-sage, only a few muted dark green and oxblood tiles, bevelled, mottled, a low-frequency dirt, flecks, dark dirty grout, chips"""
    def pick(r):
        x = r.random()
        return r.choice(TT.FLOOR_DARK if x < 0.03 else TT.FLOOR_RED if x < 0.05 else TT.FLOOR)
    col, gl, hgt = tile_field(px, n, n, False, pick, seed, (40, 34, 28), (150, 225), 50, bevel=3, tone=0.12, chips=0.05)
    im, g, nm = _finish(col, gl, hgt, px, seed, craze=0.0, stain=1.2, dirt=0.5)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(260):
        x, y = rnd.randrange(px), rnd.randrange(px)
        v = rnd.choice((150, 164, 84, 96))
        d.ellipse([x, y, x + 1, y + 1], fill=(v, v, max(MIN_BYTE, v - 12)))
    return im, g, nm


def make(out, P, want):
    """writes the _c / _g / _n pictures of every tiling material into out; P gets their paths"""
    CR, GR, OR = TT.CREAM, TT.GREEN, TT.ORANGE
    cl = TT._clampc
    jobs = {
        'wall': lambda: brick(CR, seed=11, dirt=0.25),
        'wall_dirty': lambda: brick([cl(v, 0.7) for v in CR], seed=12, gl_tile=(120, 200), craze=1.2, stain=1.4, dirt=0.5),
        'dado': lambda: brick(GR, seed=13, gl_tile=(215, 250), craze=1.0, dirt=0.3),
        'dado_mid': lambda: brick([cl(v, 0.82) for v in GR], seed=15, gl_tile=(170, 235), craze=1.0, stain=0.6, dirt=0.5),
        'dado_dirty': lambda: brick([cl(v, 0.64) for v in GR], seed=16, gl_tile=(120, 200), craze=1.2, stain=1.0, dirt=0.6, grout=(34, 28, 22)),
        'stripe': lambda: brick(OR, seed=14, gl_tile=(205, 248), craze=1.2, stain=1.2, dirt=0.4),
        'floor': lambda: floor(),
    }
    for base, gen in jobs.items():
        for suf in ('_c.png', '_g.png', '_n.png'):
            P[base + suf] = os.path.join(out, base + suf)
        if want(base + '_c.png'):
            c, g, n = gen()
            c.save(P[base + '_c.png'])
            g.save(P[base + '_g.png'])
            n.save(P[base + '_n.png'])
            TT.tiletest(c, os.path.join(out, base + '_tiletest.jpg'))
