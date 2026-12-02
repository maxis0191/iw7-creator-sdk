r"""terminus_tiles: the Terminus's own tiling pictures (T4, 2 Dec 2026), drawn the way film/tiles.py draws the Arcade's.

The terminus of the 1978-84 metro, sealed: cream glazed wall tile in brick bond, bottle-green dado tile, a quarry / terrazzo floor of 24 unit tiles in a muted grey-sage
palette with a few dark green and oxblood tiles, a yellow tactile (truncated dome) strip, floor wear and grime decals. Every picture is a whole number of tiles
a repeat (seamless by construction), no channel under MIN_BYTE (the baked light must return a colour in its own hue: tiles.py C4).

    python terminus_tiles.py [outdir]      writes the pictures and a 3 x 3 test of each
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.environ.get('SZ_TERMINUS_DERIVED') or r'C:\studio-data\sz\film\terminus4\art', 'tiles')
MIN_BYTE = 70

CREAM = [(214, 204, 176), (208, 198, 170), (220, 210, 184), (202, 192, 164), (212, 200, 168), (206, 196, 172)]
GREEN = [(52, 112, 86), (46, 104, 80), (58, 120, 94), (42, 98, 76), (54, 116, 84), (60, 114, 92)]
ORANGE = [(150, 74, 34), (140, 66, 30), (158, 80, 38), (128, 60, 28), (146, 70, 32), (136, 72, 36)]
FLOOR = [(150, 142, 126), (160, 152, 134), (140, 134, 120), (154, 146, 132), (146, 140, 128), (166, 156, 138)]
FLOOR_DARK = [(66, 98, 82), (60, 90, 76)]
FLOOR_RED = [(128, 70, 60), (118, 64, 56)]


def _clampc(c, k):
    return tuple(max(MIN_BYTE, min(255, int(v * k))) for v in c)


def brick_tile(palette, px=512, cols=8, rows=16, seed=1, grout=(70, 64, 56), gl_tile=(232, 246), gl_grout=60, craze=0.5, stain=0.0):
    """glazed wall tile in running bond: cols x rows tiles a picture (cols even rows: half-tile offset), bevelled highlight at the top and left edge, grout, crazing
    hairlines (seamless: drawn at the nine wrapped offsets). -> (colour, gloss)"""
    rnd = random.Random(seed)
    tw, th = px // cols, px // rows
    col = Image.new('RGB', (px, px), grout)
    gl = Image.new('L', (px, px), gl_grout)
    noise = Image.effect_noise((px, px), 26).filter(ImageFilter.GaussianBlur(1.6))
    for j in range(rows):
        off = (tw // 2) if j % 2 else 0
        for i in range(-1, cols + 1):
            c = _clampc(rnd.choice(palette), rnd.uniform(0.92, 1.07))
            x0, y0 = i * tw + off + 1, j * th + 1
            x1, y1 = (i + 1) * tw + off - 1, (j + 1) * th - 1
            w, h = x1 - x0, y1 - y0
            tile = Image.new('RGB', (w, h), c)
            n = noise.crop((x0 % (px - w), y0 % (px - h), x0 % (px - w) + w, y0 % (px - h) + h)).point(lambda v: int(v * 0.35))
            tile = Image.blend(tile, Image.merge('RGB', (n, n, n)), 0.07)
            d = ImageDraw.Draw(tile)
            d.line([0, 0, w, 0], fill=tuple(min(255, v + 22) for v in c), width=1)          # glaze highlight, top and left
            d.line([0, 0, 0, h], fill=tuple(min(255, v + 12) for v in c), width=1)
            d.line([0, h - 1, w, h - 1], fill=tuple(max(MIN_BYTE, v - 20) for v in c), width=1)
            for ox in (-px, 0, px):
                col.paste(tile.convert('RGB'), (x0 + ox, y0))
                gl.paste(rnd.randint(*gl_tile), (x0 + ox, y0, x0 + ox + w, y0 + h))
    ov = Image.new('RGBA', (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for _ in range(int(px * craze)):                                                       # crazing: short dark hairlines in the glaze
        x, y = rnd.uniform(0, px), rnd.uniform(0, px)
        a = rnd.choice((0.0, math.pi / 2)) + rnd.gauss(0, 0.25)
        ln = rnd.uniform(5, 22)
        for ox in (-px, 0, px):
            for oy in (-px, 0, px):
                d.line([x + ox, y + oy, x + ox + ln * math.cos(a), y + oy + ln * math.sin(a)], fill=(50, 44, 36, 70), width=1)
    if stain:
        for _ in range(int(6 * stain)):                                                    # water runs: soft brown streaks
            x, y, w, h = rnd.uniform(0, px), rnd.uniform(0, px), rnd.uniform(10, 30), rnd.uniform(60, 200)
            sp = Image.new('L', (px, px), 0)
            ImageDraw.Draw(sp).ellipse([x - w, y - h * 0.3, x + w, y + h], fill=int(60 + 60 * stain))
            sp = sp.filter(ImageFilter.GaussianBlur(w * 0.8))
            col = Image.composite(Image.new('RGB', (px, px), (84, 62, 40)), col, sp)
    col = Image.alpha_composite(col.convert('RGBA'), ov).convert('RGB')
    return col, gl


def floor_terrazzo(px=1024, n=16, seed=1981):
    """24 unit tiles (a 384 repeat, n = 16): grey-sage with a few dark green and oxblood tiles, a mottle and flecks, dark grout, gloss 205..235 with a duller band of wear"""
    rnd = random.Random(seed)
    t = px // n
    col = Image.new('RGB', (px, px), (58, 52, 46))
    gl = Image.new('L', (px, px), 70)
    noise = Image.effect_noise((px, px), 30).filter(ImageFilter.GaussianBlur(2.4))
    big = Image.effect_noise((px // 16, px // 16), 70).filter(ImageFilter.GaussianBlur(2.0)).resize((px, px), Image.BICUBIC)
    for j in range(n):
        for i in range(n):
            r = rnd.random()
            pal = FLOOR_DARK if r < 0.07 else FLOOR_RED if r < 0.11 else FLOOR
            c = _clampc(rnd.choice(pal), rnd.uniform(0.90, 1.08))
            g = 2
            box = [i * t + g, j * t + g, (i + 1) * t - g, (j + 1) * t - g]
            tile = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), c)
            m = noise.crop(box).point(lambda v: int(v * 0.4))
            tile = Image.blend(tile, Image.merge('RGB', (m, m, m)), 0.12)
            b = big.crop(box).point(lambda v: int(v * 0.5))
            tile = Image.blend(tile, Image.merge('RGB', (b, b, b)), 0.10)
            d = ImageDraw.Draw(tile)
            for _ in range(rnd.randint(2, 6)):                                            # terrazzo flecks
                x, y = rnd.randrange(tile.width), rnd.randrange(tile.height)
                v = rnd.choice((176, 190, 96, 110))
                d.ellipse([x, y, x + rnd.randint(1, 2), y + rnd.randint(1, 2)], fill=(v, v, max(MIN_BYTE, v - 14)))
            col.paste(tile, box[:2])
            gl.paste(rnd.randint(190, 236), box)
    return col, gl


def tactile(px=256, domes=8):
    """yellow tactile paving: a grid of truncated domes (8 a 24 unit repeat is one every 3 units)"""
    col = Image.new('RGB', (px, px), (206, 166, 36))
    d = ImageDraw.Draw(col)
    step = px // domes
    r = step // 3
    for j in range(domes):
        for i in range(domes):
            cx, cy = i * step + step // 2, j * step + step // 2
            d.ellipse([cx - r, cy - r + 2, cx + r, cy + r + 2], fill=(120, 92, 18))       # the dome's shadow
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(238, 196, 52))
            d.ellipse([cx - r + 2, cy - r + 2, cx + r - 5, cy + r - 5], fill=(250, 214, 96))
    n = Image.effect_noise((px, px), 18).filter(ImageFilter.GaussianBlur(1.2))
    return Image.blend(col, Image.merge('RGB', (n, n, n)), 0.10)


def wear_decal(px=512, seed=1, kind='path'):
    """a soft dark-brown smudge of floor wear / grime, alpha = coverage: kind 'path' a long oval of scuffs, 'blot' a round grime patch, 'edge' a band that fades toward one side"""
    rnd = random.Random(seed)
    a = Image.new('L', (px, px), 0)
    d = ImageDraw.Draw(a)
    if kind == 'path':
        for _ in range(26):
            x, y = rnd.gauss(px / 2, px * 0.18), rnd.gauss(px / 2, px * 0.07)
            rx, ry = rnd.uniform(px * 0.05, px * 0.2), rnd.uniform(px * 0.02, px * 0.06)
            d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=rnd.randint(36, 90))
    elif kind == 'blot':
        for _ in range(18):
            x, y = rnd.gauss(px / 2, px * 0.12), rnd.gauss(px / 2, px * 0.12)
            r = rnd.uniform(px * 0.05, px * 0.17)
            d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(40, 100))
    else:
        for _ in range(30):
            x, y = rnd.uniform(0, px), rnd.gauss(px * 0.82, px * 0.08)
            rx, ry = rnd.uniform(px * 0.05, px * 0.2), rnd.uniform(px * 0.03, px * 0.09)
            d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=rnd.randint(40, 100))
    a = a.filter(ImageFilter.GaussianBlur(px * 0.03))
    n = Image.effect_noise((px, px), 60).filter(ImageFilter.GaussianBlur(1.0))
    a = Image.eval(Image.blend(a, n, 0.0), lambda v: v)
    # fade the border to nothing
    mask = Image.new('L', (px, px), 0)
    ImageDraw.Draw(mask).ellipse([px * 0.04, px * 0.04, px * 0.96, px * 0.96], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(px * 0.08))
    a = Image.fromarray(__import__('numpy').minimum(__import__('numpy').asarray(a), __import__('numpy').asarray(mask)).astype('uint8'))
    rgba = Image.new('RGBA', (px, px), (34, 26, 18, 0))
    rgba.putalpha(a)
    return rgba


def magazines(w=512, h=256, seed=7):
    """a newsstand's magazine rack: four shelves of covers (a coloured field, a masthead bar, a picture block), seen from the front"""
    rnd = random.Random(seed)
    im = Image.new('RGB', (w, h), (44, 34, 26))
    d = ImageDraw.Draw(im)
    cols = [(176, 52, 40), (46, 96, 150), (222, 186, 60), (60, 130, 90), (210, 210, 200), (150, 70, 120), (230, 120, 40), (30, 30, 34)]
    rows = 4
    rh = h // rows
    for j in range(rows):
        x = 6
        while x < w - 30:
            cw = rnd.randint(26, 40)
            ch = rh - 10
            c = rnd.choice(cols)
            y0 = j * rh + 4
            d.rectangle([x, y0, x + cw, y0 + ch], fill=c)
            d.rectangle([x + 2, y0 + 2, x + cw - 2, y0 + 9], fill=tuple(255 - v // 2 for v in c))
            d.rectangle([x + 4, y0 + 14, x + cw - 4, y0 + 14 + rnd.randint(14, 26)], fill=tuple(max(0, v - 50) for v in c))
            for k in range(3):
                yy = y0 + ch - 6 - k * 5
                d.line([x + 4, yy, x + cw - 4 - rnd.randint(0, 8), yy], fill=(240, 236, 224), width=1)
            x += cw + rnd.randint(2, 5)
        d.rectangle([0, (j + 1) * rh - 5, w, (j + 1) * rh - 1], fill=(88, 66, 44))             # the shelf lip
    return im


def route_map(w=1024, h=512):
    """a strip route map of the line: a long dark-green board, an orange line with a dot for every stop, the last one (047) a big ringed dot; numbers only"""
    im = Image.new('RGB', (w, h), (28, 62, 50))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, w - 11, h - 11], outline=(214, 204, 176), width=5)
    d.rectangle([22, 22, w - 23, h - 23], outline=(214, 204, 176), width=1)
    try:
        from PIL import ImageFont
        f_big = ImageFont.truetype('arialbd.ttf', 66)
        f_mid = ImageFont.truetype('arialbd.ttf', 40)
        f_sm = ImageFont.truetype('arial.ttf', 28)
    except Exception:
        f_big = f_mid = f_sm = None
    d.text((54, 40), 'HALCYON RAPID TRANSIT', fill=(232, 224, 196), font=f_big)
    d.line([54, 124, w - 54, 124], fill=(214, 120, 40), width=6)
    y = 300
    xs = [90 + k * 117 for k in range(8)]
    d.line([xs[0], y, xs[-1], y], fill=(226, 112, 36), width=22)
    d.line([xs[0], y, xs[-1], y], fill=(244, 140, 56), width=10)
    for k, x in enumerate(xs):
        last = k == len(xs) - 1
        r = 30 if last else 17
        d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 228, 204), outline=(20, 40, 32), width=5)
        if last:
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(190, 52, 40))
        lab = '%03d' % (40 + k)
        tw = d.textlength(lab, font=f_mid) if f_mid else 60
        d.text((x - tw / 2, y + (44 if k % 2 == 0 else -92)), lab, fill=(232, 224, 196), font=f_mid if not last else f_big)
    d.text((54, h - 84), '23:47', fill=(244, 170, 64), font=f_mid)
    d.text((w - 330, h - 84), 'YOU ARE HERE', fill=(232, 224, 196), font=f_sm)
    return im


def departures(w=768, h=384):
    """a lit departures board: amber lines on black, times and the one line that runs"""
    im = Image.new('RGB', (w, h), (14, 14, 12))
    d = ImageDraw.Draw(im)
    try:
        from PIL import ImageFont
        f1 = ImageFont.truetype('consolab.ttf', 56)
        f2 = ImageFont.truetype('consolab.ttf', 46)
    except Exception:
        f1 = f2 = None
    d.rectangle([6, 6, w - 7, h - 7], outline=(120, 96, 40), width=4)
    d.text((36, 22), 'DEPARTURES', fill=(244, 196, 84), font=f1)
    d.line([30, 92, w - 30, 92], fill=(120, 96, 40), width=3)
    rows = [('23:47', '047', 'TERMINUS', True), ('--:--', '---', '--------', False), ('--:--', '---', '--------', False), ('--:--', '---', '--------', False)]
    for k, (t, n, dest, on) in enumerate(rows):
        c = (252, 206, 90) if on else (84, 70, 36)
        y = 110 + k * 66
        d.text((36, y), t, fill=c, font=f2)
        d.text((250, y), n, fill=c, font=f2)
        d.text((400, y), dest, fill=c, font=f2)
    return im


def tiletest(im, path):
    w, h = im.size
    s = Image.new(im.mode, (w * 3, h * 3))
    for j in range(3):
        for i in range(3):
            s.paste(im, (i * w, j * h))
    s.resize((min(1536, w * 3), min(1536, h * 3))).save(path)


def make_all(out=OUT):
    """writes every picture (once; later calls reuse the files newer than this module) -> dict of paths"""
    os.makedirs(out, exist_ok=True)
    P = {}

    def want(name):
        p = os.path.join(out, name)
        P[name] = p
        return not (os.path.isfile(p) and os.path.getmtime(p) > os.path.getmtime(__file__))
    if want('wall_c.png'):
        c, g = brick_tile(CREAM, seed=11)
        c.save(P['wall_c.png'])
        g.save(os.path.join(out, 'wall_g.png'))
        tiletest(c, os.path.join(out, 'wall_tiletest.jpg'))
    P['wall_g.png'] = os.path.join(out, 'wall_g.png')
    if want('wall_dirty_c.png'):
        c, g = brick_tile([_clampc(v, 0.74) for v in CREAM], seed=12, gl_tile=(150, 210), craze=1.0, stain=1.0)
        c.save(P['wall_dirty_c.png'])
        g.save(os.path.join(out, 'wall_dirty_g.png'))
    P['wall_dirty_g.png'] = os.path.join(out, 'wall_dirty_g.png')
    if want('dado_c.png'):
        c, g = brick_tile(GREEN, seed=13, gl_tile=(236, 250), craze=0.9)
        c.save(P['dado_c.png'])
        g.save(os.path.join(out, 'dado_g.png'))
        tiletest(c, os.path.join(out, 'dado_tiletest.jpg'))
    P['dado_g.png'] = os.path.join(out, 'dado_g.png')
    if want('stripe_c.png'):
        c, g = brick_tile(ORANGE, seed=14, gl_tile=(225, 248), craze=1.2, stain=1.6)
        c.save(P['stripe_c.png'])
        g.save(os.path.join(out, 'stripe_g.png'))
    P['stripe_g.png'] = os.path.join(out, 'stripe_g.png')
    if want('floor_c.png'):
        c, g = floor_terrazzo()
        c.save(P['floor_c.png'])
        g.save(os.path.join(out, 'floor_g.png'))
        tiletest(c, os.path.join(out, 'floor_tiletest.jpg'))
    P['floor_g.png'] = os.path.join(out, 'floor_g.png')
    if want('tactile_c.png'):
        tactile().save(P['tactile_c.png'])
    for k, kind in enumerate(('path', 'blot', 'edge')):
        for s in range(2):
            nm = 'wear_%s_%d.png' % (kind, s)
            if want(nm):
                wear_decal(seed=100 + k * 10 + s, kind=kind).save(P[nm])
    if want('magazines.png'):
        magazines().save(P['magazines.png'])
    if want('route_map.png'):
        route_map().save(P['route_map.png'])
    if want('departures.png'):
        departures().save(P['departures.png'])
    return P


if __name__ == '__main__':
    print(make_all(sys.argv[1] if len(sys.argv) > 1 else OUT))
