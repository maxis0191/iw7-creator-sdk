r"""tiles: the Arcade's own tiling pictures, drawn procedurally (seamless by construction: the pattern is a whole number of tiles a repeat).

    python tiles.py            writes C:\studio-data\sz\film\art\arcade\tiles\*.png and a 3 x 3 tile test of each

- floor_quarry: 1978 quarry tiles, 32 x 32 tiles a 1024 picture (tile=384 units -> one tile = 12 units), each tile one of a brown / burnt
  orange / rust / dark chocolate palette with a soft mottle, dark grout; gloss: tiles glossy, grout matte.
- pegboard: brown hardboard with a 1-inch grid of holes (16 holes a 512 picture, tile=32 units: a hole every 2 units).
Why ours (pass 2 frames): the stock `linoleum_floor_tiles_orange_01` read as large plain orange squares, the target's floor is small mottled
brown tiles; the stock perforated panel read cyan.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFilter

OUT = r'C:\studio-data\sz\film\art\arcade\tiles'
PALETTE = [(112, 58, 34), (138, 72, 38), (160, 84, 40), (96, 48, 30), (124, 52, 30), (70, 40, 28), (150, 96, 56), (118, 66, 44)]


def floor(px=1024, n=32, seed=1978):
    rnd = random.Random(seed)
    t = px // n
    col = Image.new('RGB', (px, px), (40, 28, 22))
    gl = Image.new('L', (px, px), 50)
    noise = Image.effect_noise((px, px), 28).filter(ImageFilter.GaussianBlur(2.2))
    for j in range(n):
        for i in range(n):
            c = rnd.choice(PALETTE)
            k = rnd.uniform(0.86, 1.12)
            c = tuple(max(0, min(255, int(v * k))) for v in c)
            g = 2
            box = [i * t + g, j * t + g, (i + 1) * t - g, (j + 1) * t - g]
            tile = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), c)
            m = noise.crop(box).point(lambda v: int(v * 0.35))
            tile = Image.blend(tile, Image.merge('RGB', (m, m, m)), 0.12)
            col.paste(tile, box[:2])
            gl.paste(rnd.randint(236, 252), box)      # pass 3: 150..190 -> 205..235; 28 Nov: 236..252 (the lead: gloss but no reflection of the fronts)
    return col, gl


PALETTE2 = [(150, 114, 98), (164, 126, 108), (138, 106, 92), (126, 100, 88), (172, 134, 112), (118, 96, 86), (146, 106, 96), (132, 112, 100)]
MIN_BYTE = 74          # (74 / 255) ** 2 = 0.084: no channel under 0.08 once the shader squares it (LIGHTING-GAP C4)


def _sat(c):
    return (max(c) - min(c)) / max(1, max(c))


def floor2(px=1024, n=32, seed=1978):
    """L1 (28 Nov, LIGHTING-GAP C4): the same quarry layout in muted browns, saturation at most 0.35 and no channel under MIN_BYTE, so that a
    shop's coloured light is returned in its own hue (pass 8's palette squared to 0.115 / 0.037 / 0.016: blue came back 7 times weaker than red).
    Gloss: tiles 205..225 (dry) with wet patches 245..252 (low-frequency blobs over about a third of the floor), grout matte."""
    rnd = random.Random(seed)
    t = px // n
    col = Image.new('RGB', (px, px), (92, 82, 76))
    gl = Image.new('L', (px, px), 60)
    noise = Image.effect_noise((px, px), 28).filter(ImageFilter.GaussianBlur(2.2))
    wet = Image.effect_noise((px // 16, px // 16), 64).filter(ImageFilter.GaussianBlur(2.5)).resize((px, px), Image.BICUBIC)
    wet_cut = sorted(wet.getdata())[int(0.67 * px * px)]            # the wettest third
    for j in range(n):
        for i in range(n):
            c = rnd.choice(PALETTE2)
            k = rnd.uniform(0.92, 1.08)
            c = tuple(max(MIN_BYTE, min(255, int(v * k))) for v in c)
            g = 2
            box = [i * t + g, j * t + g, (i + 1) * t - g, (j + 1) * t - g]
            tile = Image.new('RGB', (box[2] - box[0], box[3] - box[1]), c)
            m = noise.crop(box).point(lambda v: int(v * 0.35))
            tile = Image.blend(tile, Image.merge('RGB', (m, m, m)), 0.08)
            tile = tile.point(lambda v: max(MIN_BYTE, v))
            col.paste(tile, box[:2])
            w = wet.getpixel(((box[0] + box[2]) // 2, (box[1] + box[3]) // 2))
            gl.paste(rnd.randint(245, 252) if w > wet_cut else rnd.randint(205, 225), box)
    return col, gl


def pegboard(px=512, holes=16):
    col = Image.new('RGB', (px, px), (122, 86, 52))
    noise = Image.effect_noise((px, px), 16).filter(ImageFilter.GaussianBlur(1.5))
    col = Image.blend(col, Image.merge('RGB', (noise, noise, noise)), 0.08)
    d = ImageDraw.Draw(col)
    step = px // holes
    r = max(3, step // 7)
    for j in range(holes):
        for i in range(holes):
            cx, cy = i * step + step // 2, j * step + step // 2
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(26, 18, 12))
    return col


def counter_top(px=512, seed=1984):
    """R9: the Copy Stop's service counter top, a blue laminate that forty years of forearms have worn (seamless: every mark is drawn at the nine wrapped offsets):
    a soft mottle, a wiped haze, worn-through pale patches where the laminate lost its gloss, fine hairline scratches (most of them along the counter), coffee rings,
    two cigarette burns at the edge of a patch, grit. Isotropic by necessity (a tiling material repeats every 192 units)."""
    import math
    rnd = random.Random(seed)
    base = (104, 160, 196)
    col = Image.new('RGB', (px, px), base)
    mot = Image.effect_noise((px, px), 22).filter(ImageFilter.GaussianBlur(9.0))
    col = Image.blend(col, Image.merge('RGB', (mot, mot, mot)), 0.10)
    ov = Image.new('RGBA', (px, px), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    def wrapped(fn):
        for ox in (-px, 0, px):
            for oy in (-px, 0, px):
                fn(ox, oy)
    for _ in range(9):                                        # worn-through patches: pale, soft
        cx, cy, rx, ry = rnd.uniform(0, px), rnd.uniform(0, px), rnd.uniform(26, 70), rnd.uniform(14, 38)
        wrapped(lambda ox, oy: d.ellipse([cx + ox - rx, cy + oy - ry, cx + ox + rx, cy + oy + ry], fill=(196, 214, 224, rnd.randint(40, 80))))
    ov = ov.filter(ImageFilter.GaussianBlur(7.0))
    d = ImageDraw.Draw(ov)
    for _ in range(420):                                      # hairline scratches, mostly along the counter (the u axis), a few across
        x, y = rnd.uniform(0, px), rnd.uniform(0, px)
        a = rnd.gauss(0.0, 0.18) if rnd.random() < 0.8 else rnd.uniform(0, math.pi)
        ln = rnd.uniform(8, 60)
        c = rnd.choice(((226, 236, 242, 120), (236, 242, 246, 90), (60, 96, 124, 90)))
        wrapped(lambda ox, oy: d.line([x + ox, y + oy, x + ox + ln * math.cos(a), y + oy + ln * math.sin(a)], fill=c, width=1))
    for _ in range(4):                                        # coffee rings: a thin brown ring, a pale centre
        cx, cy, r = rnd.uniform(0, px), rnd.uniform(0, px), rnd.uniform(11, 15)
        wrapped(lambda ox, oy: (d.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], outline=(66, 70, 62, 130), width=2),
                                d.ellipse([cx + ox - r + 3, cy + oy - r + 3, cx + ox + r - 3, cy + oy + r - 3], fill=(120, 150, 170, 34))))
    for _ in range(2):                                        # cigarette burns
        cx, cy = rnd.uniform(0, px), rnd.uniform(0, px)
        wrapped(lambda ox, oy: (d.ellipse([cx + ox - 5, cy + oy - 3, cx + ox + 5, cy + oy + 3], fill=(30, 22, 18, 220)),
                                d.ellipse([cx + ox - 8, cy + oy - 5, cx + ox + 8, cy + oy + 5], outline=(70, 56, 44, 120), width=2)))
    for _ in range(2600):                                     # grit
        x, y = rnd.randrange(px), rnd.randrange(px)
        v = rnd.choice((30, 40, 220, 235))
        d.point((x, y), fill=(v, v, v, 70))
    col = Image.alpha_composite(col.convert('RGBA'), ov).convert('RGB')
    return col


def tiletest(im, path):
    w, h = im.size
    s = Image.new(im.mode, (w * 3, h * 3))
    for j in range(3):
        for i in range(3):
            s.paste(im, (i * w, j * h))
    s.resize((min(1536, w * 3), min(1536, h * 3))).save(path)


def ceiling(px=512, stain=False, seed=1985):
    """R4 (28 Nov): a suspended-ceiling panel, 96 units a repeat (two 48-unit modules a side), nicotine-grey and dirty. Why: the stock `ceiling_tile_01` is a pale tile:
    the Arcade's baked light on the ceiling is no stronger than stock's (R4-measured: the ceiling's irradiance is 0.85 of the floor's against the control room's 3.0), but a pale
    ceiling returns it 4 to 14 times more than stock's dark ones, so the top band of every frame read as lit as the floor. Mean linear albedo about 0.12 (sRGB 98 to 108),
    fissure and pin-hole texture, stains (`stain`: a big brown water blotch)."""
    rnd = random.Random(seed + (7 if stain else 0))
    base = (104, 96, 84) if not stain else (88, 76, 62)
    col = Image.new('RGB', (px, px), base)
    n1 = Image.effect_noise((px, px), 40).filter(ImageFilter.GaussianBlur(1.1))
    n2 = Image.effect_noise((px // 8, px // 8), 60).filter(ImageFilter.GaussianBlur(2.0)).resize((px, px), Image.BICUBIC)
    lum = Image.blend(n1, n2, 0.5).point(lambda v: int(60 + v * 0.4))          # a mid grey mottle
    col = Image.blend(col, Image.merge('RGB', (lum, lum, lum)), 0.22)
    d = ImageDraw.Draw(col)
    for _ in range(px * 3):                                                     # pin-holes and fissures: short dark dashes
        x, y = rnd.randrange(px), rnd.randrange(px)
        l = rnd.choice((1, 1, 2, 3))
        c = rnd.randint(52, 70)
        d.line([x, y, x + l, y + rnd.choice((0, 1))], fill=(c, c - 4, c - 10))
    for _ in range(14 if not stain else 30):                                   # water stains: soft brown blotches
        x, y, r = rnd.randrange(px), rnd.randrange(px), rnd.randint(px // 24, px // 6)
        sp = Image.new('L', (px, px), 0)
        ImageDraw.Draw(sp).ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(40, 90) if not stain else rnd.randint(80, 150))
        sp = sp.filter(ImageFilter.GaussianBlur(r * 0.45))
        col = Image.composite(Image.new('RGB', (px, px), (62, 46, 30)), col, sp)
        d = ImageDraw.Draw(col)
    half = px // 2                                                             # the 48-unit module's edge: a faint darker seam
    for k in (0, half):
        d.line([k, 0, k, px], fill=(70, 64, 56), width=2)
        d.line([0, k, px, k], fill=(70, 64, 56), width=2)
    return col


def main():
    os.makedirs(OUT, exist_ok=True)
    c, g = floor()
    c.save(os.path.join(OUT, 'floor_quarry_c.png'))
    g.save(os.path.join(OUT, 'floor_quarry_g.png'))
    tiletest(c, os.path.join(OUT, 'floor_quarry_tiletest.jpg'))
    c2, g2 = floor2()
    c2.save(os.path.join(OUT, 'floor_quarry2_c.png'))
    g2.save(os.path.join(OUT, 'floor_quarry2_g.png'))
    tiletest(c2, os.path.join(OUT, 'floor_quarry2_tiletest.jpg'))
    tiletest(g2, os.path.join(OUT, 'floor_quarry2_gloss_tiletest.jpg'))
    p = pegboard()
    p.save(os.path.join(OUT, 'pegboard_c.png'))
    tiletest(p, os.path.join(OUT, 'pegboard_tiletest.jpg'))
    for nm, st in (('ceiling_c', False), ('ceiling_stain_c', True)):
        c3 = ceiling(stain=st)
        c3.save(os.path.join(OUT, nm + '.png'))
        tiletest(c3, os.path.join(OUT, nm + '_tiletest.jpg'))
    print(OUT)


if __name__ == '__main__':
    import sys
    if sys.argv[1:] == ['counter']:           # R9: only the counter top (the other tiles' noise is not seeded: main() would redraw them)
        os.makedirs(OUT, exist_ok=True)
        ct = counter_top()
        ct.save(os.path.join(OUT, 'counter_top_c.png'))
        tiletest(ct, os.path.join(OUT, 'counter_top_tiletest.jpg'))
        print(OUT)
    else:
        main()
