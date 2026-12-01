import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import math, os

W, H = 1536, 1024
OUT = r"C:\studio-data\sz\film\station\boneyard\art"
FD = r"C:\Windows\Fonts"
GREEN = (28, 92, 62); CREAM = (232, 220, 184); CYAN = (30, 200, 220)
MAG = (220, 40, 140); YEL = (245, 200, 20); BLACK = (12, 10, 12)
RED = (200, 30, 30); BLUE = (30, 70, 190); AMBER = (240, 150, 20)


def blur(img, r):
    return img.filter(ImageFilter.GaussianBlur(r)) if r > 0 else img


def new():
    return Image.new("L", (W, H), 0)


def noise(scale, rng):
    small = (rng.random((H // scale + 2, W // scale + 2)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(small).resize((W, H), Image.BICUBIC), dtype=np.float32) / 255.0


def dilate(mask, r):
    if r <= 0:
        return mask
    return blur(mask, r / 1.29).point(lambda v: 255 if v > 25 else 0)


def roundify(mask, r=4):
    return blur(mask, r).point(lambda v: 255 if v > 118 else 0)


def shift(mask, dx, dy):
    return ImageChops.offset(mask, dx, dy)


def union(*ms):
    out = ms[0]
    for m in ms[1:]:
        out = ImageChops.lighter(out, m)
    return out


def make_drips(mask_np, dens, rng, maxn=70, minlen=15, maxlen=110):
    edge = mask_np & ~np.roll(mask_np, -1, axis=0)
    pts = np.argwhere(edge)
    dm = new()
    if len(pts) == 0 or dens <= 0:
        return dm
    n = min(maxn, max(1, int(len(pts) * dens)))
    idx = rng.choice(len(pts), size=n, replace=False)
    d = ImageDraw.Draw(dm)
    for i in idx:
        y, x = pts[i]
        ln = int(minlen + rng.exponential(30)); ln = min(ln, maxlen)
        w = int(rng.integers(3, 7))
        d.line([(x, y - 2), (x, y + ln)], fill=255, width=w)
        d.ellipse([x - w / 2 - 1, y + ln - w / 2, x + w / 2 + 1, y + ln + w], fill=255)
    return dm


class Canvas:
    def __init__(self, arr, seed):
        self.a = arr.astype(np.float32)
        self.rng = np.random.default_rng(seed)

    def layer(self, mask, color, blur_r=2.0, drip=0.0, flake=0.0, opacity=1.0, over=1.0, maxn=70):
        rng = self.rng
        m = np.asarray(mask, dtype=np.float32) / 255.0
        if drip > 0:
            dm = make_drips(m > 0.5, drip, rng, maxn=maxn)
            mask = union(mask, dm)
        mb = np.asarray(blur(mask, blur_r), dtype=np.float32) / 255.0
        halo = np.asarray(blur(mask, 9), dtype=np.float32) / 255.0
        speck = (rng.random((H, W)) < 0.10).astype(np.float32)
        ov = np.clip(halo * (1 - mb) * speck * 2.2 * over, 0, 1)
        fine = (rng.random((H, W)) < 0.04).astype(np.float32) * np.clip(halo * 3, 0, 1) * (1 - mb) * over
        alpha = np.clip(mb + ov + fine, 0, 1)
        f = 0.6 * noise(24, rng) + 0.4 * noise(6, rng)
        fl = np.clip((f - 0.68) / 0.07, 0, 1)
        alpha *= 1 - fl * 0.92 * flake
        alpha *= 0.88 + 0.12 * noise(3, rng)
        col = np.array(color, dtype=np.float32)[None, None, :] * (0.88 + 0.22 * noise(48, rng))[:, :, None]
        a = (alpha * opacity)[:, :, None]
        self.a = self.a * (1 - a) + col * a

    def img(self):
        return Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8))


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def make_wall(seed):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    ch, bw, mt = 30, 92, 4
    row = yy // ch
    off = (row % 2) * (bw // 2)
    col = (xx + off) // bw
    nr, nc = H // ch + 2, W // bw + 3
    base = np.array([128, 56, 40], dtype=np.float32)
    var = rng.normal(0, 1, (nr, nc, 3)) * np.array([16, 9, 7]) + rng.normal(0, 14, (nr, nc, 1))
    cols = base[None, None, :] + var
    img = cols[row, col].astype(np.float32)
    # per-brick shading
    lx = (xx + off) % bw; ly = yy % ch
    shade = 1 - 0.12 * smooth(np.maximum(np.abs(lx - bw / 2) / (bw / 2), np.abs(ly - ch / 2) / (ch / 2)), 0.6, 1.0)
    img *= shade[:, :, None]
    img += (noise(2, rng) - 0.5)[:, :, None] * 26 + (noise(14, rng) - 0.5)[:, :, None] * 30
    mort = ((ly < mt) | (lx < mt))
    mcol = np.array([88, 80, 72], dtype=np.float32) + (noise(2, rng) - 0.5)[:, :, None] * 20
    img = np.where(mort[:, :, None], mcol * np.ones_like(img), img)
    # efflorescence streaks
    st = (rng.random((1, W // 10 + 2)) * 255).astype(np.uint8)
    st = np.asarray(Image.fromarray(st).resize((W, H), Image.BICUBIC), dtype=np.float32) / 255
    st2 = (rng.random((H // 90 + 2, W // 18 + 2)) * 255).astype(np.uint8)
    st2 = np.asarray(Image.fromarray(st2).resize((W, H), Image.BICUBIC), dtype=np.float32) / 255
    eff = smooth(st * 0.55 + st2 * 0.45, 0.62, 0.8) * smooth(yy / H, 0.15, 0.7) * 0.33
    img = img * (1 - eff[:, :, None]) + np.array([190, 184, 168])[None, None, :] * eff[:, :, None]
    # soot
    soot = 0.38 + 0.62 * (yy / H) ** 0.9
    cx = (xx - W / 2) / (W / 2); cy = (yy - H / 2) / (H / 2)
    corner = 1 - 0.45 * smooth(np.sqrt(cx ** 2 + cy ** 2), 0.55, 1.45)
    soot = soot * corner * (0.85 + 0.3 * noise(40, rng))
    img *= soot[:, :, None]
    img *= 0.78
    return img, soot


def finish(cv, soot, seed, name, wall, glow=(0.5, 1.0)):
    a = cv.a
    rng = np.random.default_rng(seed + 99)
    painted = np.clip(np.abs(a - wall).sum(axis=2) / 70.0, 0, 1)[:, :, None]
    f = 0.55 * noise(28, rng) + 0.3 * noise(8, rng) + 0.15 * noise(3, rng)
    F = np.clip((f - 0.665) / 0.05, 0, 1)
    f2 = 0.7 * noise(60, rng) + 0.3 * noise(5, rng)
    F = np.maximum(F, np.clip((f2 - 0.72) / 0.04, 0, 1))
    F = (F * 0.9)[:, :, None] * painted
    a = a * (1 - F) + wall * F
    yy, xx = np.mgrid[0:H, 0:W]
    # extra soot over paint (integrates it)
    a *= (0.72 + 0.28 * soot)[:, :, None]
    # fire light from low centre + bulbs string along top
    gx = (xx / W - glow[0]) ; gy = (yy / H - glow[1])
    g = np.exp(-(gx ** 2 / 0.22 + gy ** 2 / 0.35))
    a *= (0.80 + 0.45 * g)[:, :, None] * np.array([1.06, 0.98, 0.88])[None, None, :]
    a += (noise(2, rng) - 0.5)[:, :, None] * 8
    img = np.clip(a, 0, 255)
    lum = (0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]).mean() / 255
    gain = 0.40 / max(lum, 1e-3)
    gain = min(max(gain, 0.75), 1.9)
    img = np.clip(img * gain, 0, 255)
    lum2 = (0.299 * img[:, :, 0] + 0.587 * img[:, :, 1] + 0.114 * img[:, :, 2]).mean() / 255
    out = Image.fromarray(img.astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
    out.save(os.path.join(OUT, name))
    print(name, "mean lum before gain %.3f gain %.2f after %.3f" % (lum, gain, lum2))


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


def text_mask(lines, fnt, cx, cys):
    m = new(); d = ImageDraw.Draw(m)
    for t, cy in zip(lines, cys):
        d.text((cx, cy), t, font=fnt, fill=255, anchor="mm")
    return m


def poly_mask(pts):
    m = new(); ImageDraw.Draw(m).polygon(pts, fill=255); return m


def crown_pts(cx, top, s):
    rel = [(-108, 170), (-100, 40), (-75, 100), (-50, 20), (-25, 100), (0, 0), (25, 100), (50, 20),
           (75, 100), (100, 40), (108, 170)]
    return [(cx + x * s, top + y * s) for x, y in rel]


def crown(cx, top, s):
    body = poly_mask(crown_pts(cx, top, s))
    d = ImageDraw.Draw(body)
    band = new(); db = ImageDraw.Draw(band)
    db.rectangle([cx - 112 * s, top + 150 * s, cx + 112 * s, top + 190 * s], fill=255)
    tips = new(); dt = ImageDraw.Draw(tips)
    for x, y in [(-100, 40), (-50, 20), (0, 0), (50, 20), (100, 40)]:
        dt.ellipse([cx + (x - 9) * s, top + (y - 12) * s, cx + (x + 9) * s, top + (y + 6) * s], fill=255)
    full = union(body, band, tips)
    # stencil bridges: black gaps cut into the cream
    gap = new(); dg = ImageDraw.Draw(gap)
    dg.line([(cx - 112 * s, top + 150 * s), (cx + 112 * s, top + 150 * s)], fill=255, width=max(3, int(6 * s)))
    for x in (-60, 0, 60):
        dg.line([(cx + x * s, top + 70 * s), (cx + x * s, top + 150 * s)], fill=255, width=max(3, int(5 * s)))
    return full, gap


def thin_crown(d, x, y, s, w):
    pts = [(x - 20 * s, y + 25 * s), (x - 22 * s, y), (x - 10 * s, y + 12 * s), (x, y - 4 * s), (x + 10 * s, y + 12 * s),
           (x + 22 * s, y), (x + 20 * s, y + 25 * s), (x - 20 * s, y + 25 * s)]
    d.line(pts, fill=255, width=w, joint="curve")


def hazard(y0, y1, cv):
    band = new(); ImageDraw.Draw(band).rectangle([0, y0, W, y1], fill=255)
    cv.layer(band, YEL, 1.8, drip=0.004, maxn=14)
    st = new(); d = ImageDraw.Draw(st)
    hh = y1 - y0
    for x in range(-60, W + 60, 54):
        d.polygon([(x, y1), (x + 26, y1), (x + 26 + hh, y0), (x + hh, y0)], fill=255)
    st = ImageChops.multiply(st, band)
    cv.layer(st, BLACK, 1.4, flake=0.5)


def scribble(rng, x0, y0, n, step, w):
    m = new(); d = ImageDraw.Draw(m)
    pts = [(x0, y0)]
    for i in range(n):
        x, y = pts[-1]
        pts.append((x + rng.normal(0, step), y + rng.normal(0, step)))
    d.line(pts, fill=255, width=w, joint="curve")
    return m


# ---------------------------------------------------------------- mural 4
def mural4():
    wall, soot = make_wall(4)
    cv = Canvas(wall, 41)
    rng = np.random.default_rng(404)

    # --- smoke puff (behind everything painted)
    sm = new(); d = ImageDraw.Draw(sm)
    for (x, y, r) in [(1130, 640, 36), (1160, 590, 48), (1210, 545, 58), (1270, 505, 52), (1175, 625, 40), (1240, 580, 46)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    cv.layer(sm, (200, 196, 182), 12, flake=0.3, opacity=0.5, over=1.0)
    sm_o = new(); d = ImageDraw.Draw(sm_o)
    for (x, y, r) in [(1160, 590, 48), (1210, 545, 58), (1270, 505, 52)]:
        d.arc([x - r, y - r, x + r, y + r], 200, 340, fill=255, width=4)
    cv.layer(sm_o, BLACK, 2, flake=0.6, opacity=0.6)

    # --- wrecked train
    body = new(); d = ImageDraw.Draw(body)
    d.rounded_rectangle([40, 740, 1500, 925], radius=22, fill=255)
    d.rounded_rectangle([1270, 685, 1500, 925], radius=22, fill=255)
    d.rectangle([1100, 650, 1150, 745], fill=255)
    d.polygon([(1088, 640), (1162, 640), (1150, 664), (1100, 664)], fill=255)
    d.polygon([(1500, 925), (1500, 960), (1470, 960), (1450, 925)], fill=255)  # cowcatcher
    cv.layer(dilate(body, 6), BLACK, 2)
    cv.layer(body, GREEN, 2.2, drip=0.0015, maxn=10)
    band = new(); db = ImageDraw.Draw(band)
    db.rectangle([40, 802, 1500, 836], fill=255)
    band = ImageChops.multiply(band, body)
    cv.layer(band, CREAM, 1.6, flake=1.0)
    line2 = new(); ImageDraw.Draw(line2).rectangle([40, 880, 1500, 888], fill=255)
    cv.layer(ImageChops.multiply(line2, body), CREAM, 1.5, opacity=0.8)
    wf = new(); ws = new(); dwf = ImageDraw.Draw(wf); dws = ImageDraw.Draw(ws)
    for i in range(6):
        x = 90 + 160 * i
        dwf.rectangle([x - 8, 748, x + 118, 800], fill=255)
        dws.rectangle([x, 756, x + 110, 792], fill=255)
    cv.layer(wf, CREAM, 1.6)
    # one window is broken / smashed
    cv.layer(ws, BLACK, 1.4, flake=0.3)
    # cab window and porthole
    cab = new(); dc = ImageDraw.Draw(cab)
    dc.rectangle([1320, 715, 1440, 775], fill=255)
    cv.layer(cab, CREAM, 1.6)
    cab2 = new(); ImageDraw.Draw(cab2).rectangle([1328, 723, 1432, 767], fill=255)
    cv.layer(cab2, BLACK, 1.4)
    # cracks / dents
    cr = new(); dcr = ImageDraw.Draw(cr)
    for (x, y) in [(300, 850), (760, 835), (1050, 860), (1250, 815)]:
        pts = [(x, y)]
        for k in range(5):
            pts.append((pts[-1][0] + rng.integers(-18, 24), pts[-1][1] + rng.integers(-14, 20)))
        dcr.line(pts, fill=255, width=4)
    cv.layer(cr, BLACK, 1.4, opacity=0.85)
    # rivets
    rv = new(); drv = ImageDraw.Draw(rv)
    for x in range(60, 1490, 40):
        drv.ellipse([x - 3, 842, x + 3, 848], fill=255)
    cv.layer(ImageChops.multiply(rv, body), (20, 50, 36), 1.0, opacity=0.8)
    # wheels
    wh = new(); hub = new(); dw = ImageDraw.Draw(wh); dh = ImageDraw.Draw(hub)
    for x in range(120, 1480, 140):
        dw.ellipse([x - 31, 938 - 31, x + 31, 938 + 31], fill=255)
        dh.ellipse([x - 12, 938 - 12, x + 12, 938 + 12], fill=255)
    cv.layer(dilate(wh, 3), BLACK, 1.8)
    cv.layer(wh, (30, 28, 30), 1.6)
    cv.layer(hub, CREAM, 1.4, opacity=0.9)
    hazard(982, 1014, cv)

    # --- spray-can soldiers
    def can(cx, by, color, flip=1, h=1.0):
        s = h
        out = new(); bd = new(); cap = new(); lab = new(); lm = new()
        do = ImageDraw.Draw(out); dbd = ImageDraw.Draw(bd); dcp = ImageDraw.Draw(cap); dl = ImageDraw.Draw(lab); dlm = ImageDraw.Draw(lm)
        top = by - 50 * s - 120 * s
        dbd.rounded_rectangle([cx - 36 * s, top, cx + 36 * s, by - 50 * s], radius=int(12 * s), fill=255)
        dcp.rounded_rectangle([cx - 26 * s, top - 22 * s, cx + 26 * s, top + 2 * s], radius=int(6 * s), fill=255)
        dcp.rectangle([cx - 7 * s, top - 34 * s, cx + 7 * s, top - 20 * s], fill=255)
        dl.rectangle([cx - 36 * s, top + 40 * s, cx + 36 * s, top + 82 * s], fill=255)
        # legs
        for sx in (-14, 14):
            dlm.line([(cx + sx * s, by - 52 * s), (cx + sx * s, by)], fill=255, width=int(7 * s))
            dlm.ellipse([cx + sx * s - 9 * s + flip * 4, by - 6 * s, cx + sx * s + 9 * s + flip * 4, by + 4 * s], fill=255)
        # arms
        dlm.line([(cx - 36 * s, top + 36 * s), (cx - 62 * s, top + 70 * s), (cx - 58 * s, top + 100 * s)], fill=255, width=int(6 * s))
        dlm.line([(cx + 36 * s, top + 36 * s), (cx + 66 * s, top + 4 * s), (cx + 74 * s, top - 22 * s)], fill=255, width=int(6 * s))
        full = union(bd, cap, lm)
        cv.layer(dilate(full, 5), BLACK, 2)
        cv.layer(bd, color, 2, drip=0.01, maxn=4)
        cv.layer(ImageChops.multiply(lab, bd), CREAM, 1.5)
        cv.layer(cap, (60, 60, 64) if color != CREAM else BLACK, 1.5)
        cv.layer(lm, BLACK, 1.3)
        eyes = new(); de = ImageDraw.Draw(eyes)
        for ex in (-14, 14):
            de.ellipse([cx + ex * s - 7 * s, top + 20 * s, cx + ex * s + 7 * s, top + 36 * s], fill=255)
        cv.layer(eyes, CREAM, 1.2)
        pup = new(); dpp = ImageDraw.Draw(pup)
        for ex in (-14, 14):
            dpp.ellipse([cx + ex * s - 3 * s + flip * 2, top + 25 * s, cx + ex * s + 3 * s + flip * 2, top + 33 * s], fill=255)
        cv.layer(pup, BLACK, 0.8)

    can(110, 742, MAG, 1, 1.05)
    can(235, 742, CYAN, 1, 0.9)
    can(1300, 742, YEL, -1, 0.9)
    can(1425, 742, RED, -1, 1.05)

    # --- crown stencil
    cr_m, gap = crown(768, 38, 1.35)
    cv.layer(dilate(cr_m, 8), BLACK, 2.2)
    cv.layer(cr_m, CREAM, 2.2, drip=0.006, maxn=14)
    cv.layer(ImageChops.multiply(gap, dilate(cr_m, 0)), BLACK, 1.4, opacity=0.9)

    # --- ZERO KINGS bubble letters
    f = font("ariblk.ttf", 238)
    tm = roundify(text_mask(["ZERO", "KINGS"], f, 768, [376, 590]), 4)
    sh = shift(dilate(tm, 20), 16, 16)
    cv.layer(sh, (8, 6, 10), 2.0, opacity=0.95)
    cv.layer(dilate(tm, 21), BLACK, 2.0)
    cv.layer(dilate(tm, 11), CYAN, 1.8, drip=0.005, maxn=30)
    cv.layer(tm, MAG, 2.4, drip=0.012, maxn=40)
    rim = ImageChops.subtract(tm, shift(tm, 9, 9))
    cv.layer(blur(rim, 2), (255, 160, 205), 2.0, opacity=0.55, flake=0.3)
    inner = ImageChops.subtract(shift(tm, -7, -7), tm)  # dark inner shade bottom/right
    shade = ImageChops.subtract(tm, shift(tm, -10, -10))
    cv.layer(shade, (120, 10, 80), 2.0, opacity=0.5, flake=0.2)

    # --- scattered small tags
    tg = new(); d = ImageDraw.Draw(tg)
    for (x, y, s) in [(400, 110, 1.6), (1130, 130, 1.4), (70, 330, 1.2), (1470, 345, 1.2)]:
        thin_crown(d, x, y, s, 4)
    cv.layer(tg, CYAN, 1.5, drip=0.01, maxn=6)
    ar = new(); d = ImageDraw.Draw(ar)
    for (x0, y0, x1, y1) in [(300, 650, 420, 700), (1230, 690, 1120, 650), (520, 90, 600, 40)]:
        d.line([(x0, y0), (x1, y1)], fill=255, width=6)
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (2.6, -2.6):
            d.line([(x1, y1), (x1 + 26 * math.cos(ang + da), y1 + 26 * math.sin(ang + da))], fill=255, width=6)
    cv.layer(ar, YEL, 1.6)
    xm = new(); d = ImageDraw.Draw(xm)
    for (x, y) in [(60, 225), (1470, 235), (380, 700), (1180, 70)]:
        d.line([(x - 22, y - 22), (x + 22, y + 22)], fill=255, width=8)
        d.line([(x - 22, y + 22), (x + 22, y - 22)], fill=255, width=8)
    cv.layer(xm, RED, 1.6, drip=0.01, maxn=6)

    # --- later tags over the art
    cv.layer(scribble(rng, 560, 360, 26, 22, 7), YEL, 1.6, opacity=0.9)
    cv.layer(scribble(rng, 980, 560, 22, 24, 6), (235, 235, 225), 1.6, opacity=0.8)
    lt = new(); d = ImageDraw.Draw(lt)
    d.text((1010, 330), "R.I.P", font=font("arialbd.ttf", 54), fill=255)
    d.line([(380, 520), (470, 470)], fill=255, width=7)
    cv.layer(lt, (20, 20, 22), 1.6, drip=0.02, maxn=8)
    lt2 = new(); d = ImageDraw.Draw(lt2)
    d.line([(150, 560), (230, 640)], fill=255, width=9); d.line([(230, 560), (150, 640)], fill=255, width=9)
    cv.layer(lt2, BLUE, 1.8, drip=0.02, maxn=5)
    finish(cv, soot, 4, "mural4.png", wall)


# ---------------------------------------------------------------- mural 5
def mural5():
    wall, soot = make_wall(5)
    cv = Canvas(wall, 51)
    rng = np.random.default_rng(505)

    # dim dripping crown
    cr_m, gap = crown(768, 30, 0.85)
    cv.layer(dilate(cr_m, 5), BLACK, 2, opacity=0.6)
    cv.layer(cr_m, CREAM, 2.4, drip=0.03, maxn=30, opacity=0.5)
    cv.layer(gap, BLACK, 1.4, opacity=0.6)

    # track
    rails = new(); sl = new(); d = ImageDraw.Draw(rails); ds = ImageDraw.Draw(sl)
    d.rectangle([0, 884, W, 896], fill=255); d.rectangle([0, 936, W, 948], fill=255)
    for x in range(-10, W + 40, 68):
        ds.rectangle([x, 874, x + 30, 958], fill=255)
    cv.layer(dilate(union(rails, sl), 4), BLACK, 1.8, opacity=0.9)
    cv.layer(sl, (120, 100, 78), 1.8, opacity=0.9, flake=1.0)
    cv.layer(rails, CREAM, 1.6, drip=0.004, maxn=10)
    cv.layer(ImageChops.multiply(rails, shift(rails, 0, 4)), (150, 140, 120), 1.0, opacity=0.4)

    # signal lamps between figures
    for lx in (384, 768, 1152):
        pole = new(); dp = ImageDraw.Draw(pole)
        dp.rectangle([lx - 6, 560, lx + 6, 884], fill=255)
        hs = new(); dh = ImageDraw.Draw(hs)
        dh.rounded_rectangle([lx - 40, 380, lx + 40, 600], radius=14, fill=255)
        cv.layer(dilate(union(pole, hs), 5), BLACK, 2)
        cv.layer(pole, (150, 142, 120), 1.6)
        cv.layer(hs, (24, 24, 28), 1.8)
        for k, (cy, c) in enumerate([(425, RED), (490, AMBER), (555, (40, 190, 80))]):
            dm = new(); ImageDraw.Draw(dm).ellipse([lx - 26, cy - 26, lx + 26, cy + 26], fill=255)
            lit = (lx == 768 and k == 0) or (lx != 768 and k == 2 and lx == 1152)
            cv.layer(dm, c, 1.6, opacity=1.0 if lit else 0.75)
            if lit:
                cv.layer(dm, c, 16, opacity=0.5, flake=0, over=0)
            hl = new(); ImageDraw.Draw(hl).ellipse([lx - 14, cy - 17, lx - 2, cy - 7], fill=255)
            cv.layer(hl, (255, 255, 235), 2, opacity=0.35, flake=0.5)

    # figures
    cols = [RED, BLUE, YEL, GREEN]
    for i, c in enumerate(cols):
        cx = 192 + i * 384
        head = new(); torso = new(); limbs = new(); neck = new()
        ImageDraw.Draw(head).ellipse([cx - 50, 238, cx + 50, 362], fill=255)
        dt = ImageDraw.Draw(torso)
        dt.polygon([(cx - 72, 372), (cx + 72, 372), (cx + 66, 660), (cx - 66, 660)], fill=255)
        dt.rounded_rectangle([cx - 98, 374, cx - 66, 668], radius=12, fill=255)
        dt.rounded_rectangle([cx + 66, 374, cx + 98, 668], radius=12, fill=255)
        dl = ImageDraw.Draw(limbs)
        dl.rectangle([cx - 62, 650, cx - 4, 884], fill=255)
        dl.rectangle([cx + 4, 650, cx + 62, 884], fill=255)
        ImageDraw.Draw(neck).rectangle([cx - 18, 350, cx + 18, 378], fill=255)
        suit = union(torso, limbs, neck)
        sil = union(suit, head)
        cv.layer(dilate(sil, 6), BLACK, 2.0)
        cv.layer(suit, c, 2.4, drip=0.003, maxn=6)
        # dark seams between arms and body, and legs
        seam = new(); ds = ImageDraw.Draw(seam)
        ds.line([(cx - 66, 384), (cx - 66, 660)], fill=255, width=4)
        ds.line([(cx + 66, 384), (cx + 66, 660)], fill=255, width=4)
        ds.line([(cx, 660), (cx, 884)], fill=255, width=4)
        ds.line([(cx - 98, 660), (cx - 66, 660)], fill=255, width=3)
        cv.layer(seam, BLACK, 1.2, opacity=0.65)
        # shoes
        sh = new(); dsh = ImageDraw.Draw(sh)
        dsh.ellipse([cx - 72, 872, cx - 2, 900], fill=255); dsh.ellipse([cx + 2, 872, cx + 72, 900], fill=255)
        cv.layer(sh, BLACK, 1.6)
        cv.layer(head, CREAM, 2.0, flake=0.6, drip=0.003, maxn=3)

    # UNDERCOAT hand block letters
    fn = font("arialbd.ttf", 40)
    um = new(); d = ImageDraw.Draw(um)
    x = 1500 - sum(d.textlength(c, font=fn) + 6 for c in "UNDERCOAT")
    for ch in "UNDERCOAT":
        jx = int(rng.integers(-2, 3)); jy = int(rng.integers(-3, 4))
        d.text((x + jx, 985 + jy), ch, font=fn, fill=255, anchor="lm")
        x += d.textlength(ch, font=fn) + 6
    cv.layer(dilate(um, 2), (20, 18, 16), 1.4, opacity=0.8)
    cv.layer(um, CREAM, 1.3, drip=0.01, maxn=5)

    # a couple of faint later tags
    cv.layer(scribble(rng, 80, 150, 20, 20, 5), (180, 180, 170), 1.6, opacity=0.35)
    xm = new(); d = ImageDraw.Draw(xm)
    d.line([(1420, 140), (1470, 190)], fill=255, width=7); d.line([(1470, 140), (1420, 190)], fill=255, width=7)
    cv.layer(xm, RED, 1.8, drip=0.02, maxn=4, opacity=0.7)
    finish(cv, soot, 5, "mural5.png", wall, glow=(0.5, 0.95))


if __name__ == "__main__":
    mural4()
    mural5()
