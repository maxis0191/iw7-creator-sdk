"""Textures of the Capsule Post models (package CP2), drawn here with numpy + Pillow. Nothing is taken from another game.

    python -B make_post_art.py <out dir> [--copy copy.json]

Writes, per material, the maps the env-model port reads (see build_models.py):
  <m>_c.png albedo (sRGB)   <m>_s.png specular F0 colour (metals only; sRGB-coded)   <m>_r.png roughness (r channel)
  <m>_n.png normal (OpenGL-style, +Y up; the port's materials.json says encoding xy)   <m>_e.png emissive (glow materials)
and two atlases that carry the words a player reads, each in its own file so the text can change without touching the
metals:  post_text_*  (plates, stencils, gauge face)   post_addr_*  (the three address name plates; PLACEHOLDER names, the
ring is renamed per map).  <out>/atlas.json holds the atlas rectangles (u0 v0 u1 v1, v up) the Blender script maps.

All the tileable maps are spectral noise (FFT-filtered white noise), so they wrap exactly.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts')

# Player-facing words. Gemini Neon was not reachable when these were made (Antigravity not running), so every line other
# than the three the spec gives is a PLACEHOLDER: replace via --copy <json> with the same keys (build_models.py --copy).
COPY = {
    'postage': 'POSTAGE',                                                   # spec 03-TRANSPORT section 5
    'inspection': 'INSPECTION CAPSULE - ONE PERSON - KEEP ARMS IN',         # spec 03-TRANSPORT section 5
    'dispatch': 'DISPATCH',                                                 # spec 03-TRANSPORT section 3
    'gauge_title': 'PNEUMATIC',                                             # PLACEHOLDER
    'gauge_unit': 'LBS/SQ IN',                                              # PLACEHOLDER
    'lamp_plate': 'READY  WAIT  CLOSED',                                    # PLACEHOLDER
    'lever_plate': 'BELLOWS  BLOW - DRAW',                                  # PLACEHOLDER
    'capsule_plate': 'LODESTAR REFIT 1984',                                 # PLACEHOLDER
    'capsule_maker': 'MAKER TO THE POST OFFICE 1893',                       # PLACEHOLDER
    'lodestar_tag': 'LODESTAR',                                             # PLACEHOLDER
    'addr': ['PLAZA', 'EXCHANGE', 'BARN'],                                  # PLACEHOLDER: the ring renames them per map
}


def font(name, size):
    for n in (name, 'arialbd.ttf', 'DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(os.path.join(FONTS, n) if os.path.isabs(FONTS) and os.path.exists(os.path.join(FONTS, n)) else n, size)
        except OSError:
            continue
    return ImageFont.load_default()


# ------------------------------------------------------------------ noise toolkit
def noise(n, beta, seed, aspect=(1.0, 1.0)):
    """Tileable noise n x n, power spectrum 1/f^beta (beta ~ 1 clouds, ~2 smooth), zero mean, unit std; aspect stretches it."""
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)
    fy, fx = np.meshgrid(f * aspect[0], f * aspect[1], indexing='ij')
    r = np.sqrt(fx * fx + fy * fy)
    r[0, 0] = 1.0
    amp = 1.0 / r ** (beta / 2.0)
    amp[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * amp).real
    z -= z.mean()
    return (z / (z.std() + 1e-9)).astype(np.float32)


def smooth01(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def gaussian(a, s):
    k = np.fft.fftfreq(a.shape[0])
    fx, fy = np.meshgrid(k, k)
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy))).real.astype(np.float32)


def normal_from_height(h, strength):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(h)         # image y runs down: +Y up = -d/dy of the image
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l, ny / l, nz / l], -1)


def png(path, a, mode=None):
    a = np.clip(a, 0, 1)
    if a.ndim == 2:
        Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'L').save(path)
    else:
        Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGB' if a.shape[2] == 3 else 'RGBA').save(path)


def save_normal(path, nrm):
    png(path, nrm * 0.5 + 0.5)


def srgb(rgb):
    return np.array(rgb, np.float32) / 255.0


def lin2srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def cracks(n, seed, cells=26, width=0.012):
    """Thin crack / craze network: distance difference to the two nearest of random points (tileable via wrapped copies)."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    pts = rng.random((cells * cells, 2))
    wrapped = np.concatenate([pts + (ox, oy) for ox in (-1, 0, 1) for oy in (-1, 0, 1)])
    tree = cKDTree(wrapped)
    g = (np.arange(n) + 0.5) / n
    X, Y = np.meshgrid(g, g)
    d, _ = tree.query(np.stack([X.ravel(), Y.ravel()], -1), k=2)
    diff = (d[:, 1] - d[:, 0]).reshape(n, n).astype(np.float32)
    return smooth01(1.0 - diff / width, 0.0, 1.0)


# ------------------------------------------------------------------ materials
def cast_iron(n, seed, soot=1.0, bright=1.0):
    """Cast iron: sand-cast pitted skin, soot in the hollows, orange rust specks, bare iron burnished on the high grain."""
    g = noise(n, 0.4, seed + 1)                                        # fine casting grain
    pit = smooth01(noise(n, 0.9, seed + 2), 1.1, 2.2)                   # pits
    hammer = noise(n, 2.2, seed + 3)                                    # broad undulation
    h = 0.55 * g + 0.9 * hammer - 1.4 * pit
    hs = smooth01(h, -1.2, 1.8)                                         # 0 hollow .. 1 high
    streak = gaussian(noise(n, 1.6, seed + 4, aspect=(0.18, 1.0)), 1.0)  # vertical soot / rain streaks
    streak = smooth01(streak / (streak.std() + 1e-6), -0.6, 1.6)
    rust = smooth01(noise(n, 1.3, seed + 5) + 0.6 * pit * 3, 1.5, 2.6)
    base = srgb((74, 72, 69)) * bright
    col = np.broadcast_to(base, (n, n, 3)).copy()
    col = mix(col, srgb((28, 26, 25)), np.clip((1 - hs) * 0.8 * soot + streak * 0.35 * soot, 0, 1))
    col = mix(col, srgb((98, 94, 90)), smooth01(hs, 0.72, 1.0) * 0.55)           # burnished high grain
    col = mix(col, srgb((118, 62, 28)), rust * 0.75)
    spec = mix(np.broadcast_to(srgb((92, 90, 88)), (n, n, 3)).copy(), srgb((170, 166, 160)), smooth01(hs, 0.7, 1.0))
    spec = mix(spec, srgb((40, 36, 32)), np.clip(streak * 0.5 + rust, 0, 1))
    rough = np.clip(0.78 - 0.30 * smooth01(hs, 0.6, 1.0) + 0.12 * streak + 0.1 * rust, 0.2, 0.95)
    return col, spec, rough, h


def brass(n, seed):
    """Brass: brushed lengthwise, honey-gold, tarnish bloom and verdigris crusted in the low places."""
    brush = noise(n, 0.5, seed + 1, aspect=(0.04, 1.0))                  # scratches along x
    brush = gaussian(brush, 0.6)
    brush /= brush.std() + 1e-6
    low = noise(n, 2.0, seed + 2)
    ver_m = smooth01(low + 0.35 * noise(n, 0.7, seed + 3) - 0.4, 1.1, 2.1) * 0.7     # verdigris patches
    tar = smooth01(noise(n, 2.0, seed + 4), 0.0, 2.2) * 0.8
    dent = noise(n, 2.6, seed + 5)
    h = 0.12 * brush + 0.4 * dent - 0.6 * ver_m
    gold_s = srgb((236, 188, 96))
    spec = np.broadcast_to(gold_s, (n, n, 3)).copy()
    spec = mix(spec, srgb((146, 98, 46)), tar * 0.7)                      # tarnish
    spec = mix(spec, srgb((120, 140, 120)), ver_m * 0.8)                   # verdigris is dielectric-ish and pale
    alb = np.broadcast_to(srgb((118, 86, 34)), (n, n, 3)).copy()        # a gold diffuse base so brass reads warm in a dim room too
    alb = mix(alb, srgb((78, 132, 112)), ver_m * 0.8)
    alb = mix(alb, srgb((52, 32, 12)), tar * 0.6 * (1 - ver_m))
    rough = np.clip(0.30 + 0.16 * brush * 0.3 + 0.4 * tar + 0.35 * ver_m, 0.12, 0.92)
    return alb, spec, rough, h


def copper(n, seed):
    """Copper hull: warm red-gold with dark tarnish dapple, green oxide running down in streaks, soft dents."""
    dent = noise(n, 2.4, seed + 1)
    fine = noise(n, 0.5, seed + 2)
    tar = smooth01(noise(n, 1.4, seed + 3), 0.0, 1.6)
    st = gaussian(noise(n, 1.5, seed + 4, aspect=(0.12, 1.0)), 1.2)
    st = smooth01(st / (st.std() + 1e-6) + 0.35 * noise(n, 1.2, seed + 6), 1.2, 2.4)     # oxide streaks, vertical
    h = 0.45 * dent + 0.1 * fine - 0.35 * st
    spec = np.broadcast_to(srgb((236, 142, 112)), (n, n, 3)).copy()
    spec = mix(spec, srgb((120, 66, 46)), tar * 0.75)
    spec = mix(spec, srgb((96, 150, 126)), st * 0.9)
    alb = np.broadcast_to(srgb((104, 48, 30)), (n, n, 3)).copy()
    alb = mix(alb, srgb((46, 22, 14)), tar * 0.6)
    alb = mix(alb, srgb((88, 150, 128)), st * 0.75)
    rough = np.clip(0.26 + 0.35 * tar + 0.3 * st + 0.05 * fine, 0.12, 0.9)
    return alb, spec, rough, h


def yellow_paint(n, seed):
    """Lodestar safety yellow over steel: chips exposing dark steel with rust, scuffs, grime run-off."""
    chip_field = noise(n, 1.0, seed + 1) + 0.5 * noise(n, 0.4, seed + 2)
    chip = smooth01(chip_field, 2.1, 2.5)                                 # sparse bare patches
    scuff = smooth01(noise(n, 0.6, seed + 3, aspect=(1.0, 0.3)), 1.2, 2.2) * 0.4
    grime = smooth01(gaussian(noise(n, 1.6, seed + 4, aspect=(0.2, 1.0)), 1.0) * 3.0, 0.3, 1.5)
    orange = noise(n, 2.0, seed + 5) * 0.5
    paint = srgb((222, 168, 18))
    alb = np.broadcast_to(paint, (n, n, 3)).copy()
    alb = alb * (1 + 0.05 * orange[..., None])
    alb = mix(alb, srgb((156, 108, 10)), grime * 0.6)
    alb = mix(alb, srgb((236, 206, 130)), scuff * 0.6)
    steel = mix(np.broadcast_to(srgb((46, 42, 40)), (n, n, 3)).copy(), srgb((98, 64, 44)), smooth01(noise(n, 1.2, seed + 6), 0.9, 1.9) * 0.7)
    worn = mix(np.broadcast_to(srgb((150, 112, 22)), (n, n, 3)).copy(), srgb((96, 76, 40)), smooth01(noise(n, 1.2, seed + 6), 0.5, 1.8))
    alb = mix(alb, worn, chip)
    spec = np.broadcast_to(np.array([0.045] * 3, np.float32), (n, n, 3)).copy()
    h = -0.5 * chip + 0.1 * noise(n, 0.7, seed + 7)
    rough = np.clip(0.42 + 0.35 * grime + 0.3 * chip + 0.2 * scuff, 0.2, 0.95)
    return alb, spec, rough, h, chip


def chevron(n, seed):
    """Hazard chevrons (45 deg stripes, 3 in wide stripes: the tile is 24 in), worn through to steel."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    period = 1.0 / 4.0
    ph = ((x + y) % period) / period
    stripe = smooth01(np.abs(ph - 0.5), 0.245, 0.255) * 0 + (ph < 0.5).astype(np.float32)
    stripe = gaussian(stripe, 0.6)
    alb, spec, rough, h, chip = yellow_paint(n, seed)
    blk = mix(np.broadcast_to(srgb((22, 21, 20)), (n, n, 3)).copy(), srgb((70, 66, 62)), smooth01(noise(n, 0.7, seed + 9), 1.2, 2.4))
    out = mix(blk, alb, stripe)
    sp = mix(np.full((n, n, 3), 0.04, np.float32), spec, stripe)
    return out, sp, np.where(stripe > 0.5, rough, np.clip(rough + 0.1, 0, 1)), h * stripe


def enamel_cream(n, seed):
    """Cream enamel: yellowed, crazed, chipped to black iron at the places a thumb works."""
    cr = cracks(n, seed + 1, cells=9, width=0.006) * 0.6
    cr2 = cracks(n, seed + 2, cells=30, width=0.004) * 0.35
    yel = smooth01(noise(n, 1.8, seed + 3), -0.5, 1.8)
    chip = smooth01(noise(n, 1.0, seed + 4) + 0.5 * noise(n, 0.4, seed + 5), 2.1, 2.5)
    alb = np.broadcast_to(srgb((236, 226, 198)), (n, n, 3)).copy()
    alb = mix(alb, srgb((200, 168, 98)), yel * 0.5)
    alb = mix(alb, srgb((90, 78, 60)), np.clip(np.maximum(cr, cr2) * 0.5, 0, 1))
    alb = mix(alb, srgb((26, 24, 22)), chip)
    h = -0.3 * np.maximum(cr, cr2) - 0.6 * chip + 0.05 * noise(n, 0.6, seed + 6)
    rough = np.clip(0.22 + 0.4 * yel * 0.3 + 0.4 * chip, 0.12, 0.9)
    return alb, rough, h


def leather(n, seed):
    """Buttoned red leather, 1893 upholstery: a diamond lattice (3 x 3 diamonds across the 24 in tile) of pillows, a deep
    button at every lattice point, creases between, cracked grain and polished wear on the crowns."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    k = 3.0
    u = (x + y) * k
    v = (x - y) * k
    fu, fv = np.abs(u - np.round(u)), np.abs(v - np.round(v))              # distance to the lattice lines (0 on the crease)
    pillow = np.sqrt(np.clip(1 - (1 - 2 * fu) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (1 - 2 * fv) ** 2, 0, 1))
    pillow = np.clip(pillow, 0, 1) ** 0.8
    px, py = (u - np.round(u)), (v - np.round(v))
    bd = np.hypot(px, py) / k * 1.0
    # lattice points of the diamond grid are where both u and v are integers
    button = np.exp(-((np.hypot(px, py)) / 0.11) ** 2)
    grain = noise(n, 0.35, seed + 1)
    crack = smooth01(noise(n, 0.8, seed + 2) + 0.5 * grain, 1.6, 2.4)
    wear = smooth01(noise(n, 1.6, seed + 3), 0.4, 1.6) * pillow
    h = 1.0 * pillow - 1.6 * button + 0.07 * grain - 0.15 * crack
    red = srgb((104, 14, 14))
    alb = np.broadcast_to(red, (n, n, 3)).copy()
    alb = mix(alb, srgb((58, 8, 10)), np.clip(1 - pillow, 0, 1) * 0.85)           # creases darker
    alb = mix(alb, srgb((146, 52, 34)), wear * 0.55)
    alb = mix(alb, srgb((54, 8, 8)), crack * 0.6)
    rough = np.clip(0.55 - 0.28 * wear + 0.2 * crack, 0.2, 0.9)
    return alb, rough, h


def webbing(n, seed):
    """1984 lap-belt webbing: orange nylon twill, faded and oil-stained."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    twill = 0.5 + 0.5 * np.sin(2 * math.pi * (x * 64 + y * 16))
    weft = 0.5 + 0.5 * np.sin(2 * math.pi * y * 96)
    stain = smooth01(noise(n, 1.8, seed + 1), 0.6, 1.8)
    fade = smooth01(noise(n, 2.0, seed + 2), -0.5, 1.5)
    alb = np.broadcast_to(srgb((214, 96, 22)), (n, n, 3)).copy()
    alb = mix(alb, srgb((178, 118, 62)), fade * 0.5)
    alb = alb * (0.82 + 0.18 * twill[..., None]) * (0.92 + 0.08 * weft[..., None])
    alb = mix(alb, srgb((34, 28, 22)), stain * 0.6)
    h = 0.5 * twill + 0.3 * weft
    return alb, np.full((n, n), 0.82, np.float32), h


def inside(n, seed):
    """Tube interior: oily iron, sooty brown, a faint ring of corrosion every few inches, never black."""
    base_alb, spec, rough, h = cast_iron(n, seed + 31, soot=1.2, bright=1.0)
    y = np.mgrid[0:n, 0:n][0].astype(np.float32) / n
    ring = smooth01(np.abs(((y * 6) % 1.0) - 0.5), 0.46, 0.5)
    alb = mix(base_alb, srgb((86, 58, 36)), ring * 0.3)
    return alb, spec * 0.6, np.clip(rough + 0.05, 0, 0.95), h + 0.6 * ring


def metal_set(out, name, alb, spec, rough, h, nstrength, n):
    png(os.path.join(out, name + '_c.png'), alb)
    if spec is not None:
        png(os.path.join(out, name + '_s.png'), spec)
    png(os.path.join(out, name + '_r.png'), rough)
    save_normal(os.path.join(out, name + '_n.png'), normal_from_height(h, nstrength))


def paint_set(out, name, alb, rough, h, nstrength):
    png(os.path.join(out, name + '_c.png'), alb)
    png(os.path.join(out, name + '_r.png'), rough)
    save_normal(os.path.join(out, name + '_n.png'), normal_from_height(h, nstrength))


# ------------------------------------------------------------------ the text atlases
def stencil_text(draw, box, text, fnt, fill, bridge_col, bridge=3):
    x0, y0, x1, y1 = box
    tw = draw.textbbox((0, 0), text, font=fnt)
    w, h = tw[2] - tw[0], tw[3] - tw[1]
    x, y = x0 + (x1 - x0 - w) / 2 - tw[0], y0 + (y1 - y0 - h) / 2 - tw[1]
    draw.text((x, y), text, font=fnt, fill=fill)
    return x, y, w, h


def make_text_atlas(out, copy, seed):
    """1024 x 1024 atlas of everything printed on the hatch, capsule and lever: albedo, roughness, normal, emissive (gauge face
    lamp-less: none). Rects (px, top-left origin): see RECTS."""
    S = 1024
    rects = {                                   # name: (x0, y0, x1, y1) in px
        'postage': (0, 0, 384, 192),            # coin slot plate: black enamel, gilt POSTAGE
        'inspection': (0, 192, 1024, 320),      # yellow stencil panel
        'gauge': (0, 320, 512, 832),            # gauge face, 512 square
        'lamp': (512, 320, 1024, 448),          # lamp plate engraved
        'lever': (512, 448, 1024, 576),
        'capsule': (512, 576, 1024, 704),
        'dispatch': (512, 704, 1024, 832),
        'tag': (384, 0, 768, 96),
        'stencil_id': (768, 0, 1024, 96),       # small black stencil on grey: asset number, no words
        'blank_brass': (384, 96, 1024, 192),
    }
    alb = np.zeros((S, S, 3), np.float32)
    rough = np.full((S, S), 0.5, np.float32)
    hgt = np.zeros((S, S), np.float32)
    nz = noise(S, 0.8, seed + 7)
    im = Image.new('RGB', (S, S), (0, 0, 0))
    d = ImageDraw.Draw(im)
    f_big = font('impact.ttf', 96)
    # --- coin slot plate: black enamel, thin gilt border, POSTAGE in gilt, a slot
    x0, y0, x1, y1 = rects['postage']
    d.rectangle(rects['postage'], fill=(18, 17, 16))
    d.rectangle((x0 + 8, y0 + 8, x1 - 9, y1 - 9), outline=(176, 138, 58), width=4)
    f = font('georgiab.ttf', 62)
    bb = d.textbbox((0, 0), copy['postage'], font=f)
    d.text((x0 + (384 - (bb[2] - bb[0])) / 2 - bb[0], y0 + 28 - bb[1]), copy['postage'], font=f, fill=(196, 156, 66))
    d.rounded_rectangle((x0 + 112, y0 + 128, x0 + 272, y0 + 150), 10, fill=(4, 4, 4), outline=(120, 96, 44), width=3)
    # --- inspection stencil on yellow
    x0, y0, x1, y1 = rects['inspection']
    d.rectangle(rects['inspection'], fill=(226, 170, 20))
    txt = copy['inspection']
    sz = 64
    f = font('bahnschrift.ttf', sz)
    while d.textlength(txt, font=f) > 960 and sz > 16:
        sz -= 2
        f = font('bahnschrift.ttf', sz)
    stencil_text(d, (x0 + 12, y0, x1 - 12, y1), txt, f, (22, 21, 20), None)
    # stencil bridges: re-paint thin yellow bars through the letters
    tw = d.textlength(txt, font=f)
    tx = x0 + (1024 - tw) / 2
    cx = tx
    rng = np.random.default_rng(seed + 11)
    for ch in txt:
        w = d.textlength(ch, font=f)
        if ch != ' ' and ch in 'ABDEGOPQRS0689':
            my = y0 + 64
            d.rectangle((cx + w * 0.1, my - 2, cx + w * 0.9, my + 2), fill=(226, 170, 20))
        cx += w
    # --- gauge face (512 px): cream enamel, outer ring scale 0..10 over 270 degrees, red zone, words
    x0, y0, x1, y1 = rects['gauge']
    d.rectangle(rects['gauge'], fill=(232, 222, 194))
    cx_, cy_ = x0 + 256, y0 + 256
    d.ellipse((cx_ - 244, cy_ - 244, cx_ + 244, cy_ + 244), outline=(30, 28, 26), width=5)
    for i in range(0, 51):
        a = math.radians(225 - 270 * i / 50)
        major = i % 5 == 0
        r0, r1 = (176 if major else 196), 226
        d.line((cx_ + r0 * math.cos(a), cy_ - r0 * math.sin(a), cx_ + r1 * math.cos(a), cy_ - r1 * math.sin(a)),
               fill=(26, 24, 22), width=7 if major else 3)
        if major:
            lab = str(i // 5)
            ff = font('georgiab.ttf', 40)
            bb = d.textbbox((0, 0), lab, font=ff)
            rr = 140
            d.text((cx_ + rr * math.cos(a) - (bb[2] - bb[0]) / 2 - bb[0], cy_ - rr * math.sin(a) - (bb[3] - bb[1]) / 2 - bb[1]), lab, font=ff, fill=(26, 24, 22))
    for i in range(40, 51):                                             # red zone
        a0, a1 = math.radians(225 - 270 * i / 50), math.radians(225 - 270 * (i + 1) / 50)
        d.polygon([(cx_ + 232 * math.cos(a0), cy_ - 232 * math.sin(a0)), (cx_ + 240 * math.cos(a0), cy_ - 240 * math.sin(a0)),
                   (cx_ + 240 * math.cos(a1), cy_ - 240 * math.sin(a1)), (cx_ + 232 * math.cos(a1), cy_ - 232 * math.sin(a1))], fill=(170, 28, 22))
    for txt_, yy, sz in ((copy['gauge_title'], cy_ - 78, 34), (copy['gauge_unit'], cy_ + 40, 26)):
        ff = font('georgiab.ttf', sz)
        bb = d.textbbox((0, 0), txt_, font=ff)
        d.text((cx_ - (bb[2] - bb[0]) / 2 - bb[0], yy - bb[1]), txt_, font=ff, fill=(26, 24, 22))
    d.ellipse((cx_ - 12, cy_ - 12, cx_ + 12, cy_ + 12), fill=(26, 24, 22))
    # --- engraved plates: dark brass ground, light engraved letters
    def plate(key, text, fnt_name, sz, ground, ink):
        px0, py0, px1, py1 = rects[key]
        d.rectangle(rects[key], fill=ground)
        d.rectangle((px0 + 6, py0 + 6, px1 - 7, py1 - 7), outline=ink, width=3)
        ff = font(fnt_name, sz)
        bb = d.textbbox((0, 0), text, font=ff)
        while bb[2] - bb[0] > (px1 - px0) - 36 and sz > 14:
            sz -= 2
            ff = font(fnt_name, sz)
            bb = d.textbbox((0, 0), text, font=ff)
        d.text((px0 + ((px1 - px0) - (bb[2] - bb[0])) / 2 - bb[0], py0 + ((py1 - py0) - (bb[3] - bb[1])) / 2 - bb[1]), text, font=ff, fill=ink)
    plate('lamp', copy['lamp_plate'], 'georgiab.ttf', 44, (28, 24, 18), (206, 170, 84))
    plate('lever', copy['lever_plate'], 'georgiab.ttf', 44, (28, 24, 18), (206, 170, 84))
    plate('capsule', copy['capsule_plate'], 'georgiab.ttf', 44, (36, 26, 14), (214, 176, 90))
    plate('dispatch', copy['dispatch'], 'georgiab.ttf', 92, (30, 22, 14), (214, 176, 80))
    plate('tag', copy['lodestar_tag'], 'bahnschrift.ttf', 56, (222, 168, 20), (24, 22, 20))
    # stencil id: black stencil digits on iron grey (no words)
    px0, py0, px1, py1 = rects['stencil_id']
    d.rectangle(rects['stencil_id'], fill=(78, 76, 72))
    ff = font('bahnschrift.ttf', 64)
    d.text((px0 + 20, py0 + 8), '04-C', font=ff, fill=(20, 19, 18))
    d.rectangle(rects['blank_brass'], fill=(150, 112, 50))
    arr = np.asarray(im).astype(np.float32) / 255.0
    # worn print: dirt, scratches and chips from the noise field, per region type
    dirt = smooth01(nz, 0.2, 2.0)[..., None]
    arr = arr * (1 - 0.22 * dirt) + 0.0
    chipm = smooth01(noise(S, 0.9, seed + 8) + 0.5 * noise(S, 0.4, seed + 9), 2.0, 2.4)
    arr = mix(arr, arr * 0.35 + np.array([0.05, 0.04, 0.035], np.float32), chipm * 0.8)
    arr = np.clip(arr, 0, 1)
    # roughness: enamel regions smooth, plates a little rougher, chips rough
    r = np.full((S, S), 0.35, np.float32) + 0.35 * chipm + 0.15 * dirt[..., 0]
    h = -0.5 * chipm + 0.05 * noise(S, 0.5, seed + 10)
    # engraved text: a little relief on the plates (letters raised by luminance)
    lum = arr.mean(-1)
    h = h + 0.25 * gaussian(lum, 0.8)
    png(os.path.join(out, 'post_text_c.png'), arr)
    png(os.path.join(out, 'post_text_r.png'), np.clip(r, 0.1, 0.95))
    save_normal(os.path.join(out, 'post_text_n.png'), normal_from_height(h, 5.0))
    return {k: [v[0] / S, 1 - v[3] / S, v[2] / S, 1 - v[1] / S] for k, v in rects.items()}


def make_addr_atlas(out, copy, seed):
    """Three enamel name plates (cream, black serif capitals, brass edge). Placeholder names: the ring is renamed per map."""
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (12, 11, 10))
    d = ImageDraw.Draw(im)
    rects = {}
    for i, name in enumerate(copy['addr'][:3]):
        y0 = i * 168
        rects['addr%d' % i] = (0, y0, W, y0 + 160)
        d.rectangle((0, y0, W - 1, y0 + 159), fill=(234, 224, 196))
        d.rectangle((6, y0 + 6, W - 7, y0 + 153), outline=(20, 18, 16), width=5)
        sz = 118
        ff = font('georgiab.ttf', sz)
        bb = d.textbbox((0, 0), name, font=ff)
        while bb[2] - bb[0] > W - 70:
            sz -= 4
            ff = font('georgiab.ttf', sz)
            bb = d.textbbox((0, 0), name, font=ff)
        d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y0 + (160 - (bb[3] - bb[1])) / 2 - bb[1]), name, font=ff, fill=(22, 20, 18))
    arr = np.asarray(im).astype(np.float32) / 255.0
    n = noise(W, 0.9, seed + 3)[:H, :]
    yel = smooth01(noise(W, 1.8, seed + 4)[:H, :], -0.3, 1.6)[..., None]
    arr = arr * (1 - 0.18 * yel) + np.array([0.04, 0.02, 0.0], np.float32) * yel
    cr = cracks(W, seed + 5, cells=30, width=0.008)[:H, :]
    arr = arr * (1 - 0.3 * cr[..., None])
    png(os.path.join(out, 'post_addr_c.png'), np.clip(arr, 0, 1))
    png(os.path.join(out, 'post_addr_r.png'), np.clip(0.26 + 0.2 * yel[..., 0], 0, 1))
    h = -0.5 * cr + 0.05 * n
    save_normal(os.path.join(out, 'post_addr_n.png'), normal_from_height(h, 4.0))
    return {k: [v[0] / W, 1 - v[3] / H, v[2] / W, 1 - v[1] / H] for k, v in rects.items()}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--copy', help='json with the COPY keys (player-facing lines) to replace the placeholders')
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    copy = dict(COPY)
    if a.copy:
        copy.update(json.load(open(a.copy)))
    N = 1024
    alb, spec, rough, h = cast_iron(N, 100)
    metal_set(a.out, 'post_iron', alb, spec, rough, h, 3.0, N)
    alb, spec, rough, h = inside(N // 2, 200)
    metal_set(a.out, 'post_inside', alb, spec, rough, h, 2.2, N // 2)
    alb, spec, rough, h = brass(N, 300)
    metal_set(a.out, 'post_brass', alb, spec, rough, h, 2.2, N)
    alb, spec, rough, h = copper(N, 400)
    metal_set(a.out, 'post_copper', alb, spec, rough, h, 2.0, N)
    alb, spec, rough, h, _ = yellow_paint(N, 500)
    metal_set(a.out, 'post_yellow', alb, spec, rough, h, 2.5, N)
    alb, spec, rough, h = chevron(N // 2, 600)
    metal_set(a.out, 'post_chevron', alb, spec, rough, h, 2.0, N // 2)
    alb, rough, h = enamel_cream(N // 2, 700)
    paint_set(a.out, 'post_enamel', alb, rough, h, 2.0)
    alb, rough, h = leather(N, 800)
    paint_set(a.out, 'post_leather', alb, rough, h, 6.0)
    alb, rough, h = webbing(N // 2, 900)
    paint_set(a.out, 'post_belt', alb, rough, h, 3.0)
    atlas = {'text': make_text_atlas(a.out, copy, 1000), 'addr': make_addr_atlas(a.out, copy, 1100)}
    json.dump({'atlas': atlas, 'copy': copy, 'neon': 'not reachable (Antigravity not running): every line except POSTAGE / '
               'INSPECTION CAPSULE / DISPATCH is a placeholder'}, open(os.path.join(a.out, 'atlas.json'), 'w'), indent=1)
    # lamp lens glow maps (flat colours: the emissive template reads the image)
    for nme, col in (('amber', (255, 150, 20)), ('green', (40, 255, 70)), ('red', (255, 30, 20))):
        png(os.path.join(a.out, 'post_lamp_%s_e.png' % nme), np.full((16, 16, 3), np.array(col, np.float32) / 255.0, np.float32))
        png(os.path.join(a.out, 'post_lamp_%s_c.png' % nme), np.full((16, 16, 3), np.array(col, np.float32) / 255.0 * 0.5, np.float32))
    print('art ->', a.out)


if __name__ == '__main__':
    main()
