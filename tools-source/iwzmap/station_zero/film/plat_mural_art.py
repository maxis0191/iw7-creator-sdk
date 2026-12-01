r"""plat_mural_art: mural 1 of the five Zero King murals (Platform A West, the pit wall), drawn in code (ITEMS, 30 Nov 2026).

    python plat_mural_art.py [out.png]      -> 1024 x 256 (4:1), no letters, no digits

Why code and not the image tool: the Codex CLI that the imagegen skill relays through is not on this machine (30 Nov 2026), so the picture is drawn procedurally. The picture:
spray paint on dirty glazed subway tile (a 16 x 8 pixel course of white and cream tiles, grout, soot, water runs); a fragment of the Capsule Post tubes drawn from memory as
a route map in the railway's colour code (HRT green, cream, oxide red, signal yellow), stations as plain circles (interchanges ringed twice, one dead end ending in a bar);
five warning figures (tall, thin, black, hollow white eyes, raised open hands; one lying down, one with a long neck); the crown stencil, twice, at the west end.
Nothing legible: player text goes through the copy process, not this file.
"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 1024, 256
GREEN, CREAM, OXIDE, YELLOW, SOOT = (38, 92, 62), (226, 214, 176), (140, 52, 36), (214, 170, 40), (22, 22, 20)


def _tiles(rng):
    im = Image.new('RGB', (W, H), (214, 212, 202))
    d = ImageDraw.Draw(im)
    TW, TH = 24, 12
    for r in range(0, H, TH):
        off = TW // 2 if (r // TH) % 2 else 0
        for c in range(-TW, W, TW):
            v = rng.randint(-16, 8)
            tint = (206 + v, 204 + v, 190 + v) if rng.random() < 0.7 else (222 + v, 214 + v, 188 + v)
            d.rectangle([c + off, r, c + off + TW - 1, r + TH - 1], fill=tint)
            d.line([(c + off + 2, r + 2), (c + off + TW - 5, r + 2)], fill=(min(255, 230 + v), min(255, 228 + v), min(255, 214 + v)))      # the glaze catching light
    g = Image.new('L', (W, H), 0)
    gd = ImageDraw.Draw(g)
    for r in range(0, H, TH):
        gd.line([(0, r), (W, r)], fill=255)
        off = TW // 2 if (r // TH) % 2 else 0
        for c in range(-TW, W, TW):
            gd.line([(c + off, r), (c + off, r + TH - 1)], fill=255)
    grout = Image.new('RGB', (W, H), (78, 74, 66))
    return Image.composite(grout, im, g.point(lambda p: 150 if p else 0))


def _grime(im, rng):
    noise = Image.effect_noise((W, H), 38).convert('L').filter(ImageFilter.GaussianBlur(1.2))
    dark = Image.new('RGB', (W, H), (60, 54, 44))
    im = Image.composite(dark, im, noise.point(lambda p: max(0, p - 120) * 3))
    st = Image.new('L', (W, H), 0)
    sd = ImageDraw.Draw(st)
    for _ in range(46):                                           # water runs down from the top and from the paint
        x, y0 = rng.randint(0, W), rng.randint(-20, H - 60)
        L = rng.randint(40, 200)
        sd.line([(x, y0), (x + rng.randint(-3, 3), y0 + L)], fill=rng.randint(40, 110), width=rng.randint(1, 4))
    st = st.filter(ImageFilter.GaussianBlur(2.2))
    return Image.composite(Image.new('RGB', (W, H), (70, 58, 40)), im, st)


class Paint:
    """one transparent layer of spray paint: soft edges, speckled overspray, drips"""

    def __init__(self, rng):
        self.rng = rng
        self.layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def _stamp(self, fn, colour, blur=1.1, spray=0.55):
        mask = Image.new('L', (W, H), 0)
        fn(ImageDraw.Draw(mask))
        soft = mask.filter(ImageFilter.GaussianBlur(blur))
        halo = mask.filter(ImageFilter.GaussianBlur(blur * 4.5)).point(lambda p: int(p * 0.28))
        speck = Image.effect_noise((W, H), 90).convert('L').point(lambda p: 255 if p > 190 else 0)
        halo = ImageChops.multiply(halo, speck).point(lambda p: min(255, p * 3))
        cover = ImageChops.lighter(soft.point(lambda p: int(p * spray + 255 * (1 - spray) * (p > 0))), halo)
        self.layer.paste(Image.new('RGBA', (W, H), colour + (255,)), (0, 0), cover)
        return mask

    def stroke(self, pts, colour, width):
        return self._stamp(lambda d: (d.line(pts, fill=255, width=width, joint='curve'), [d.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=255) for x, y in pts]), colour)

    def shape(self, fn, colour, blur=1.0):
        return self._stamp(fn, colour, blur=blur)

    def drips(self, mask, colour, n):
        px = mask.load()
        for _ in range(n):
            x = self.rng.randint(2, W - 3)
            ys = [y for y in range(8, H - 40) if px[x, y] > 200 and px[x, y + 1] < 60]
            if not ys:
                continue
            y = self.rng.choice(ys)
            L = self.rng.randint(8, 46)
            d = ImageDraw.Draw(self.layer)
            d.line([(x, y), (x + self.rng.choice((-1, 0, 0, 1)), y + L)], fill=colour + (200,), width=2)
            d.ellipse([x - 1.5, y + L - 1, x + 1.5, y + L + 2.5], fill=colour + (210,))


def _crown(d, cx, cy, s):
    """the crown stencil: a band, five points with a ball on each, stencil bridges (gaps) across the band"""
    w, h = 34 * s, 22 * s
    pts = [(cx - w / 2, cy + h / 2), (cx - w / 2, cy - h * 0.15)]
    for i in range(5):
        x = cx - w / 2 + w * i / 4.0
        pts += [(x, cy - h * 0.62 if i % 2 == 0 else cy - h * 0.12)]
        if i < 4:
            pts += [(x + w / 8.0, cy - h * 0.2)]
    pts += [(cx + w / 2, cy - h * 0.15), (cx + w / 2, cy + h / 2)]
    d.polygon(pts, fill=255)
    for i in (0, 2, 4):
        x = cx - w / 2 + w * i / 4.0
        d.ellipse([x - 2.4 * s, cy - h * 0.62 - 4.2 * s, x + 2.4 * s, cy - h * 0.62 + 0.6 * s], fill=255)
    for gx in (cx - w * 0.18, cx + w * 0.18):                      # the bridges
        d.rectangle([gx - 0.7 * s, cy - h * 0.7, gx + 0.7 * s, cy + h * 0.55], fill=0)
    d.line([(cx - w / 2, cy + h * 0.18), (cx + w / 2, cy + h * 0.18)], fill=0, width=max(1, int(s)))


def _figure(d, x, y, s, kind):
    """a warning figure: tall thin black silhouette, raised open hands; kind 'tall', 'neck', 'down'"""
    if kind == 'down':
        d.ellipse([x - 6 * s, y - 3 * s, x + 2 * s, y + 5 * s], fill=255)
        d.polygon([(x + 1 * s, y - 2 * s), (x + 34 * s, y - 4 * s), (x + 36 * s, y + 3 * s), (x + 1 * s, y + 4 * s)], fill=255)
        for k, ang in enumerate((-35, 0, 35)):
            a = math.radians(ang)
            d.line([(x + 36 * s, y), (x + 36 * s + 8 * s * math.cos(a), y + 8 * s * math.sin(a))], fill=255, width=max(1, int(1.4 * s)))
        d.ellipse([x - 3.6 * s, y - 0.4 * s, x - 1.6 * s, y + 1.6 * s], fill=0)
        return
    neck = 12 * s if kind == 'neck' else 0.0
    hy = y - 40 * s - neck
    d.rectangle([x - 1.8 * s, hy + 6 * s, x + 1.8 * s, y - 40 * s + 2 * s], fill=255) if neck else None
    d.ellipse([x - 6.5 * s, hy - 2 * s, x + 6.5 * s, hy + 11 * s], fill=255)
    d.polygon([(x - 6 * s, y - 40 * s), (x + 6 * s, y - 40 * s), (x + 4.5 * s, y), (x - 4.5 * s, y)], fill=255)
    d.rectangle([x - 4.5 * s, y - 3 * s, x - 0.8 * s, y + 6 * s], fill=255)
    d.rectangle([x + 0.8 * s, y - 3 * s, x + 4.5 * s, y + 6 * s], fill=255)
    for side in (-1, 1):
        d.line([(x + side * 5 * s, y - 36 * s), (x + side * 14 * s, y - 56 * s)], fill=255, width=max(2, int(3.4 * s)))
        for ang in (-50, -15, 20):                                 # the open hand: three fingers
            a = math.radians(ang - 90)
            d.line([(x + side * 14 * s, y - 56 * s), (x + side * 14 * s + side * 9 * s * math.cos(a), y - 56 * s + 9 * s * math.sin(a))], fill=255, width=max(2, int(1.8 * s)))
    d.ellipse([x - 4.6 * s, hy + 2.0 * s, x - 1.2 * s, hy + 6.0 * s], fill=0)                  # hollow eyes
    d.ellipse([x + 1.2 * s, hy + 2.0 * s, x + 4.6 * s, hy + 6.0 * s], fill=0)


def draw(out, seed=1985):
    rng = random.Random(seed)
    im = _grime(_tiles(rng), rng)
    p = Paint(rng)
    # the route map: four lines, 45 and 90 degree bends, in the colour code; stations are circles
    routes = [(GREEN, [(150, 118), (260, 118), (300, 158), (430, 158), (470, 118), (640, 118), (680, 80), (860, 80)], 8),
              (CREAM, [(150, 138), (240, 138), (276, 174), (420, 174), (450, 214), (700, 214), (730, 176), (900, 176)], 7),
              (OXIDE, [(300, 158), (300, 60), (380, 60), (420, 100), (560, 100), (600, 140), (600, 214)], 7),
              (YELLOW, [(640, 118), (640, 40), (780, 40), (820, 80), (960, 80), (960, 130)], 6)]
    masks = []
    for col, pts, wd in routes:
        masks.append(p.stroke(pts, col, wd))
    # dead end: a bar across the last stretch of the yellow line
    p.stroke([(948, 120), (972, 120)], SOOT, 5)
    stations = [(260, 118, 1), (430, 158, 2), (640, 118, 2), (860, 80, 1), (300, 60, 1), (380, 60, 1), (560, 100, 1), (600, 214, 1), (700, 214, 1), (780, 40, 1), (276, 174, 1), (900, 176, 1)]
    for x, y, rings in stations:
        r = 8 + 3 * (rings - 1)
        p.shape(lambda d, x=x, y=y, r=r: d.ellipse([x - r, y - r, x + r, y + r], fill=255), SOOT)
        p.shape(lambda d, x=x, y=y, r=r: d.ellipse([x - r + 3, y - r + 3, x + r - 3, y + r - 3], fill=255), CREAM)
        if rings == 2:
            p.shape(lambda d, x=x, y=y, r=r: (d.ellipse([x - r + 5, y - r + 5, x + r - 5, y + r - 5], fill=255), d.ellipse([x - r + 7, y - r + 7, x + r - 7, y + r - 7], fill=0)), SOOT)
    # the crown stencil twice at the west end (the left of the picture)
    mk = []
    mk.append(p.shape(lambda d: _crown(d, 70, 70, 1.5), GREEN, blur=0.8))
    mk.append(p.shape(lambda d: _crown(d, 70, 188, 1.3), GREEN, blur=0.8))
    # the warning figures beside the stations
    figs = [(205, 246, 1.6, 'tall'), (355, 250, 1.5, 'neck'), (520, 248, 1.55, 'tall'), (690, 168, 0.0, 'skip'), (770, 150, 2.4, 'down'), (935, 246, 1.6, 'tall')]
    for x, y, s, kind in figs:
        if kind == 'skip':
            continue
        mk.append(p.shape(lambda d, x=x, y=y, s=s, kind=kind: _figure(d, x, y, s, kind), SOOT, blur=0.9))
    for mask in masks + mk:
        p.drips(mask, GREEN if mask in masks[:1] else SOOT, 5)
    im = im.convert('RGBA')
    im.alpha_composite(p.layer)
    # faded and scuffed: wash the paint a little toward the tile, scratch it, then the soot on top of everything
    wash = Image.new('RGBA', (W, H), (190, 186, 172, 46))
    im.alpha_composite(wash)
    sc = Image.new('L', (W, H), 0)
    sd = ImageDraw.Draw(sc)
    for _ in range(140):
        x, y = rng.randint(0, W), rng.randint(0, H)
        sd.line([(x, y), (x + rng.randint(-26, 26), y + rng.randint(-6, 6))], fill=rng.randint(40, 120), width=1)
    im = Image.composite(Image.new('RGB', (W, H), (208, 204, 190)), im.convert('RGB'), sc)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    return {'out': out, 'size': [W, H], 'routes': len(routes), 'stations': len(stations), 'figures': len([f for f in figs if f[3] != 'skip']), 'crowns': 2}


if __name__ == '__main__':
    import json
    print(json.dumps(draw(sys.argv[1] if len(sys.argv) > 1 else 'mural_zero_kings.png')))
