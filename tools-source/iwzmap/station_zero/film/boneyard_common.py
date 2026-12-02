r"""boneyard_common: helpers of the Boneyard and Shelter 7 modules (worker S-Y, 1 Dec 2026): the copy file, flat colour pictures for our own materials,
stock models measured on demand, drums, stacks, a bunk, a lamp cage.

Coordinates in inches, x east, y north, z up, yaw 0 = +x (as the west section).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import west_common as W  # noqa: E402
from west_common import B, P, lathe, obox  # noqa: E402
import north_common as NC  # noqa: E402

DATA = os.environ.get('SZ_BONEYARD_ART', r'C:\studio-data\sz\film\station\boneyard\art')

MAT = dict(W.MAT)
MAT.update({
    'brick_r': 'w/brick_wall_16_red_worn', 'brick_w': 'w/frag_brick_worn', 'gravel': 'w/frag_gravel_chunks', 'canvas': 'w/cloth_canvas_01', 'rusted': 'w/metal_rusted_01',
    'rustc': 'w/metal_rusty_corrugated_01', 'planks': 'w/wood_planks_01', 'planks_d': 'w/wood_fine_planks_dark_01', 'hrt_green': 'w/metal_painted_wall_panel_01_green',
    'wood_green': 'w/wood_worn_painted_01_green', 'cream_m': 'w/metal_panel_painted_01_white', 'steel_d': 'w/metal_painted_02_dark', 'bunker': 'w/clk_concrete_bunker_dark',
    'ticking': 'w/fabric_padded_01_white', 'lino': 'w/linoleum_floor_tiles_noline_01', 'paint_c': 'w/concrete_wall_painted_01', 'paint_b': 'w/concrete_wall_painted_01_blue',
    'paint_r': 'w/concrete_wall_painted_red_01', 'conc': 'w/concrete_wall_01_stained', 'conc_l': 'w/concrete_wall_01_stained_light', 'sack': 'w/cloth_canvas_01',
})

_COPY = None


def copy_get(key, default):
    """the Neon copy (boneyard_copy.json), else the canon placeholder written here"""
    global _COPY
    if _COPY is None:
        try:
            _COPY = json.load(open(os.path.join(HERE, 'boneyard_copy.json'), encoding='utf-8'))
        except (OSError, ValueError):
            _COPY = {}
    v = _COPY.get(key)
    return v if isinstance(v, str) and v else default


def flat_png(name, rgb, noise=10, size=64):
    """a small colour picture of our own (a world material through B.material): `rgb` 0..255 with a little noise; written once"""
    from PIL import Image
    import random
    os.makedirs(DATA, exist_ok=True)
    p = os.path.join(DATA, name + '.png')
    if not os.path.isfile(p):
        R = random.Random(sum(rgb) + size)
        im = Image.new('RGB', (size, size))
        px = im.load()
        for y in range(size):
            for x in range(size):
                n = R.randint(-noise, noise)
                px[x, y] = tuple(max(0, min(255, c + n)) for c in rgb)
        im.save(p)
    return p


def own_material(m, name, rgb, gloss=0.35, layer=None, noise=10):
    if ('mat_' + name) in m:
        return 'w/' + name
    return B.material(m, name, color=flat_png(name, rgb, noise), gloss=gloss, tile=64.0, layer=layer, id='mat_' + name)


def tris_move(tris, dx, dy, dz):
    return [[[p[0] + dx, p[1] + dy, p[2] + dz] for p in t] for t in tris]


def drum(K, x, y, z, mat, rim='steel_d', h=34.0, r=11.0):
    """a 200 litre steel drum: a lathe with two rolled rings (render) and a clip"""
    K.soup.add(MAT[mat], lathe(x, y, z, [(r - 0.6, 0.0), (r, 1.0), (r, h - 1.0), (r - 0.6, h)], sides=16, axis='z'))
    for hh in (h * 0.28, h * 0.72):
        K.soup.add(MAT[rim], lathe(x, y, z + hh, [(r + 0.6, -0.9), (r + 0.6, 0.9)], sides=16, axis='z'))
    K.soup.add(MAT[rim], lathe(x, y, z + h, [(r - 1.0, 0.0), (r - 1.0, 0.8)], sides=16, axis='z'))


def tin_stack(K, x0, y0, nx, ny, nz, mat='tin', w=12.0, d=8.0, h=6.0, z=0.0, jitter=None):
    """cracker tins: a stack of small boxes with a lid rim; (x0, y0) the south-west corner, nz layers"""
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                dx = jitter.uniform(-0.3, 0.3) if jitter else 0.0
                K.rbox([x0 + i * w + dx, y0 + j * d, z + k * h, x0 + (i + 1) * w - 0.4 + dx, y0 + (j + 1) * d - 0.4, z + (k + 1) * h - 0.3], MAT[mat], c=0.3)


def steel_bunk(K, m, x, y, z, along='y', mat_frame='steel_d', n=1, tag='b'):
    """a two-high steel bunk: four posts, two rails a side, two ticking mattresses with a folded blanket; 36 wide, 78 long, 66 high; `along` the long axis; collision as one clip"""
    w, L, hh = 36.0, 78.0, 66.0
    if along == 'y':
        bx0, by0, bx1, by1 = x - w / 2.0, y - L / 2.0, x + w / 2.0, y + L / 2.0
    else:
        bx0, by0, bx1, by1 = x - L / 2.0, y - w / 2.0, x + L / 2.0, y + w / 2.0
    for px in (bx0, bx1 - 2.0):
        for py in (by0, by1 - 2.0):
            K.rbox([px, py, z, px + 2.0, py + 2.0, z + hh], MAT[mat_frame], c=0.3)
    for lvl in (14.0, 42.0):
        K.rbox([bx0, by0, z + lvl, bx1, by0 + 1.6, z + lvl + 3.0], MAT[mat_frame], c=0.3)
        K.rbox([bx0, by1 - 1.6, z + lvl, bx1, by1, z + lvl + 3.0], MAT[mat_frame], c=0.3)
        K.rbox([bx0 + 1.0, by0 + 1.0, z + lvl + 3.0, bx1 - 1.0, by1 - 1.0, z + lvl + 7.0], MAT['ticking'], c=1.2)
        if along == 'y':
            K.rbox([bx0 + 2.0, by0 + 3.0, z + lvl + 7.0, bx1 - 2.0, by0 + 22.0, z + lvl + 9.0], MAT['canvas'], c=0.8)
        else:
            K.rbox([bx0 + 3.0, by0 + 2.0, z + lvl + 7.0, bx0 + 22.0, by1 - 2.0, z + lvl + 9.0], MAT['canvas'], c=0.8)
    K.clip(m, [bx0, by0, z, bx1, by1, z + hh], id=K.nid(K.prefix + '_bunk_clip'), layer=K.prefix + '_joinery')


def caged_lamp(K, x, y, z, facing, mat='steel_d'):
    """a wall cage over a bulb: a small box with bars (render only); facing = the yaw of the room direction"""
    c, s = math.cos(math.radians(facing)), math.sin(math.radians(facing))
    pts = [(x + c * 3.0, y + s * 3.0)]
    K.rbox([x - 4.0 + c * 3.0 - abs(s) * 3.0, y - 4.0 + s * 3.0 - abs(c) * 3.0, z - 4.0, x + 4.0 + c * 3.0 + abs(s) * 3.0, y + 4.0 + s * 3.0 + abs(c) * 3.0, z + 4.0], MAT[mat], c=0.4)
    return pts


def prism_yz(x0, x1, pts):
    """a convex polygon [(y, z)] extruded along x from x0 to x1 (any number of points; fan caps), outward faces"""
    A = [(x0, p[0], p[1]) for p in pts]
    Bq = [(x1, p[0], p[1]) for p in pts]
    n = len(pts)
    cA = tuple(sum(p[k] for p in A) / n for k in range(3))
    cB = tuple(sum(p[k] for p in Bq) / n for k in range(3))
    tris = []
    for i in range(n):
        j = (i + 1) % n
        tris.append([cA, A[i], A[j]])
        tris.append([cB, Bq[i], Bq[j]])
        tris += P.quad(A[i], A[j], Bq[j], Bq[i])
    return P._outward(tris, [(x0 + x1) / 2.0, sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n])


def splat_png(name, rgb, seed=1, size=128):
    """a paint splatter picture with alpha (a big drop, spatter and runs), our own: B.decal(image=...)"""
    from PIL import Image, ImageDraw, ImageFilter
    import random
    os.makedirs(DATA, exist_ok=True)
    p = os.path.join(DATA, name + '.png')
    if os.path.isfile(p):
        return p
    R = random.Random(seed)
    im = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(im)
    c = size / 2.0
    d.ellipse([c - 26, c - 22, c + 26, c + 22], fill=255)
    for _ in range(26):
        a = R.uniform(0, 6.283)
        r = R.uniform(20, 56)
        rr = R.uniform(1.5, 6.0)
        x, y = c + r * math.cos(a), c + r * math.sin(a)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
    for _ in range(3):
        x = c + R.uniform(-18, 18)
        d.rectangle([x - 1.5, c, x + 1.5, c + R.uniform(30, 58)], fill=255)
    im = im.filter(ImageFilter.GaussianBlur(1.1)).point(lambda v: 255 if v > 150 else int(v * 1.6))
    out = Image.new('RGBA', (size, size), tuple(rgb) + (0,))
    out.putalpha(im)
    out.save(p)
    return p
