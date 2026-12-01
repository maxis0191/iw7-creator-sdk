r"""plat_west: Platform A West (bible zone 4, x -2400..0, y 1200..2400, deck z -320, track pit z -384) and the train (workers P0, P1, 30 Nov 2026).

    called by station_doc.build after esc_hall.build:  plat_west.build(m)

P0: the layer and the ten look cameras. P1: the shell (six columns, the girder line, the floor, the walls, the jack arches), the hanging tubes and the pit lamps.
The stock base is ONE room x -2400..2400: the shell is built for its whole length (a seam at x 0 would show in every long view). Everything below is render-only
except the six column clip boxes; the base's walls, deck and ceiling keep their collision and our faces stand 0.4 to 0.5 proud of them.
Camera convention: yaw 0 = +x, 90 = +y, 180 = -x, 270 = -y; pitch positive looks DOWN; eye z = floor + 62 (deck -320 -> -258, track pit -384 -> -322).
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402

REPORT = {}
CAMS = [('plat_arch', (-500.0, 2470.0, -258.0), 270.0, 6.0),          # from the Escalator Hall foot, through the widened arch, onto the platform
        ('plat_west_long', (-120.0, 2200.0, -258.0), 180.0, 3.0),     # the deck to the west end
        ('plat_east_long', (-2280.0, 1980.0, -258.0), 0.0, 3.0),      # the deck to the east, the train beyond
        ('plat_cab', (-160.0, 1700.0, -258.0), 15.0, 4.0),            # car 1's cab end
        ('plat_edge', (-600.0, 1640.0, -258.0), 190.0, 8.0),          # the edge line with the pit on the left
        ('plat_pit', (-1900.0, 1440.0, -322.0), 0.0, -2.0),           # standing in the track pit looking east to car 1
        ('plat_wall_n', (-1400.0, 1800.0, -258.0), 80.0, 0.0),        # the north wall (wall buy at (-1250, 2384))
        ('plat_perk', (-1900.0, 2120.0, -258.0), 90.0, 2.0),          # the perk machine at (-1900, 2382)
        ('plat_tunnel_w', (-1700.0, 1700.0, -258.0), 190.0, 4.0),     # the west end and the tunnel mouth
        ('plat_across', (-1000.0, 2300.0, -258.0), 270.0, 4.0),       # across the pit to the far wall (y 1200)
        ('plat_fuse', (-768.0, 1930.0, -262.0), 90.0, 5.0)]           # P1b: the Third Rail fuse box on the column at x -768 (closeup)


def cameras(m):
    m.use('plat_cams')
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in CAMS]


# ================================================================================================ P1: the shell
ART = os.environ.get('PLAT_FLOOR_ART', r'C:\studio-data\sz\film\station\plat_b\floor\art')      # B-floor: new art only here (the baseline document's masks stay in art_p1)
Z0, Z1 = -320.0, 0.0                       # deck, ceiling
XW, XE = -2399.5, 2399.5                   # the room's faces (the overlays stand 0.5 proud of the base's walls)
CY = 2000.0                                # the column line
OLD_COLS = (-1792.0, -1280.0, -768.0, -256.0, 256.0, 768.0, 1280.0, 1792.0)
NEW_COLS = ((-1920.0, 'A'), (-1280.0, 'B'), (-768.0, 'A'), (256.0, 'B'), (1024.0, 'A'), (1792.0, 'B'))
RIB_E = [-2296.0 + 256.0 * k for k in range(19)]          # the east face of each rib; a rib is 16 wide (x -2312 + 256 k .. -2296 + 256 k), z -28..0
PILASTERS = (-2240.0, -1920.0, -320.0, 320.0, 1280.0, 1600.0, 1920.0)          # 36 wide, front face y 2392
WELLS = ((-2112.0, -1904.0), (1904.0, 2112.0))             # x spans of well_w and well_e, y 1600..1760
ARCH = (-784.0, -216.0)
GIRDER_Z = (-84.0, -28.0)
WALL_TOP = -28.0
BLUE = 'w/dt_tile_ceramic_blue_01'
WHITE, WHITE_DMG = 'w/dt_tile_ceramic_white', 'w/dt_tile_ceramic_white_dmg'
BLACK, ORANGE = 'w/fac_tile_black_01', 'w/ceramic_tile_01_orange'
VAULT_MAT = 'w/plaster_wall_04_grey_dark_02'      # M3: darker (value range between facets small); 16 facets per bay
PAINT_DARK, BRICK = 'w/metal_painted_02_dark', 'w/brick_wall_14_white_painted'
CONCRETE = 'w/concrete_wall_painted_01'
PLATFORM = '*622n_89_91_282n'               # concrete_bare_patches_clean_03 + ceiling_waterstains1 + asphalt_flooring_stain_01 + water_puddle_footprints_02 (cp_disco: the station platform's own floor, z 286)
PAINTED = '*622n_280n_91_282n'              # the same concrete with metal_painted_yellow_01_rvl as layer 1: the stock painted line
HB.MSIZE[PLATFORM] = 64.0
HB.MSIZE[PAINTED] = 32.0


def up(tris, dz):
    return [[[p[0], p[1], p[2] + dz] for p in t] for t in tris]


def remove_old_columns(m):
    """the eight identical base columns leave: render, collision, nav, props. The box is x +-29 so that the slabs' triangles (centres at x +-800) stay, z -318..-2 (padded 16 by Studio)"""
    for i, x in enumerate(OLD_COLS):
        B.replace(m, box=[x - 29.0, 1970.0, -318.0, x + 29.0, 2030.0, -2.0], what=['render', 'collision', 'nav', 'props'], id='plat_old_col_%d' % i)
    REPORT['old_columns_removed'] = len(OLD_COLS)


def columns(m):
    """six columns of the stock cp_disco profile (K1 2.4), two tile schemes; scheme A is the stock column, B the charcoal / orange line"""
    cols = {}
    for k, (x, scheme) in enumerate(NEW_COLS):
        parts = P.column_parts(x, CY)
        parts['cap'] = P.loft([(151.5, P.rect_poly(x, CY, 32.0, 32.0, 3.0)), (236.0, P.rect_poly(x, CY, 32.0, 32.0, 3.0))], cap_bottom=False, cap_top=False)
        for role, tris in parts.items():
            if scheme == 'A':
                key = {'base': 'a_base', 'shaft': 'a_shaft', 'band': 'a_band', 'upper': 'a_upper_dmg' if k == 2 else 'a_upper', 'collar': 'collar', 'cap': 'cap'}[role]
            else:
                key = {'base': 'a_base', 'shaft': 'b_shaft', 'band': 'b_band', 'upper': 'b_upper', 'collar': 'collar', 'cap': 'cap'}[role]
            cols.setdefault(key, []).extend(up(tris, Z0))
        B.clip(m, [x - 17.0, CY - 17.0, Z0, x + 17.0, CY + 17.0, Z1], layer='plat_shell', id='plat_col_%d_clip' % k)
    n = 0
    for key, mat, mid, kw in (('a_base', PAINT_DARK, 'plat_col_base', dict(size=32.0)),
                              ('a_shaft', HB.WALL_FIELD, 'plat_col_shaft_a', dict(blend={'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 44.0, 'layer': 1}], 'z0': Z0 + 12.0})),
                              ('a_band', BLUE, 'plat_col_band_a', {}), ('a_upper', WHITE, 'plat_col_upper_a', {}), ('a_upper_dmg', WHITE_DMG, 'plat_col_upper_a_dmg', {}),
                              ('b_shaft', BLACK, 'plat_col_shaft_b', dict(size=32.0)), ('b_band', ORANGE, 'plat_col_band_b', {}), ('b_upper', WHITE, 'plat_col_upper_b', {}),
                              ('collar', BLACK, 'plat_col_collar', dict(size=32.0)), ('cap', BRICK, 'plat_col_cap', dict(size=128.0))):
        HB.put(m, mat, cols[key], mid, 'plat_shell', **kw)
        n += 1
    REPORT['columns'] = {'new': len(NEW_COLS), 'scheme_A': [c[0] for c in NEW_COLS if c[1] == 'A'], 'scheme_B': [c[0] for c in NEW_COLS if c[1] == 'B'], 'clip_boxes': len(NEW_COLS)}
    return n


def girders(m):
    """the girder line on the columns along y 2000 (underside -84, top -28, under the base's ribs) and the ribs' own cladding"""
    gs = P.Soup()
    z0, z1 = GIRDER_Z
    p = P.ibeam((XW + 1.5, CY), (XE - 1.5, CY), z0, z1)
    tris = p['flange'] + p['web']
    for x, _ in NEW_COLS:                                                   # bearing plates 3 thick on both faces of the web at every column
        for yy in (CY - 4.0 - 3.0, CY + 4.0):
            gs.add('w/frag_metal_trim_gray', P.box(x - 17.0, yy, z0 + 3.0, x + 17.0, yy + 3.0, z1 - 3.0))
    HB.put(m, HB.GIRDER, tris, 'plat_girder', 'plat_shell', blend={'paint': [{'type': 'foot', 'height': 14.0, 'falloff': 46.0, 'layer': 1}], 'z0': z0})
    n = 1 + HB.put_soup(m, gs, 'plat_girder_plate', 'plat_shell')
    rib = []
    for e in RIB_E:
        rib += P.box(e - 16.5, 1200.5, -28.5, e + 0.5, 2399.5, Z1, skip=('z1', 'y0', 'y1'))
    HB.put(m, HB.GIRDER, rib, 'plat_ribs', 'plat_shell', blend={'paint': [{'type': 'foot', 'height': 40.0, 'falloff': 90.0, 'layer': 1}], 'z0': -28.5})      # M2: rust at the rib undersides
    # P1b: the Third Rail fuse box (36 wide in the base's kit clip) hangs on a 32 shaft: a steel mounting plate on the shaft's south face (y 1984) carries it, 44 x 2 x 84
    HB.put(m, 'w/metal_painted_01_black', P.box(-768.0 - 22.0, 1982.0, -312.0, -768.0 + 22.0, 1984.0, -228.0), 'plat_fuse_plate', 'plat_shell', size=32.0)
    n += 1
    REPORT['girder'] = {'x': [XW, XE], 'y': CY, 'z': list(GIRDER_Z), 'tris': len(tris), 'plates': len(NEW_COLS) * 2, 'ribs_clad': len(RIB_E)}
    return n + 1


def _mask_canvas(w, h, scale):
    from PIL import Image, ImageDraw
    im = Image.new('L', (int(w * scale), int(h * scale)), 0)
    return im, ImageDraw.Draw(im)


def _floor_mask(path, scale=0.5):
    from PIL import ImageFilter
    x0, y1 = -2398.0, 2398.0
    im, d = _mask_canvas(4796.0, 794.0, scale)
    rng = random.Random(2347)

    def px(x, y):
        return ((x - x0) * scale, (y1 - y) * scale)

    def blob(x, y, r, v, n=7):
        for _ in range(n):
            ox, oy = rng.uniform(-r, r) * 0.6, rng.uniform(-r, r) * 0.6
            rr = r * rng.uniform(0.45, 0.9)
            cx, cy = px(x + ox, y + oy)
            d.ellipse([cx - rr * scale, cy - rr * scale, cx + rr * scale, cy + rr * scale], fill=v)

    def stroke(pts, w, v):
        d.line([px(*p) for p in pts], fill=v, width=int(w * scale), joint='curve')
        for p in pts:
            blob(p[0], p[1], w * 0.55, v, 3)
    for _ in range(70):                                  # broad drifts: a mopped area, a dried spill
        blob(rng.uniform(-2300, 2300), rng.uniform(1620, 2380), rng.uniform(60, 150), rng.choice((40, 65, 90, 115)), 4)
    stroke([(-500, 2398), (-480, 2200), (-420, 2000), (-360, 1800), (-330, 1640)], 170, 150)       # the arch to the edge
    stroke([(-2398, 1642), (-1200, 1650), (0, 1640), (1200, 1648), (2398, 1642)], 80, 140)        # the walking line along the edge
    for xs in (-2008.0, 2008.0):                                                                   # the wells' approach
        stroke([(xs, 1780), (xs, 1900), (xs + 40, 2040)], 90, 150)
    for x, _ in NEW_COLS:
        blob(x, CY, 42, 125, 8)
    for x in (-2048.0, -1024.0):                                                                   # bench feet at the north wall
        blob(x, 2345, 50, 150, 6)
    stroke([(-1900, 2340), (-1900, 2250)], 90, 170)                                                # in front of the perk machine
    stroke([(-1250, 2345), (-1250, 2200)], 110, 160)                                               # the wall buy
    blob(-768, 1950, 40, 140, 5)                                                                   # the fuse box
    im = im.filter(ImageFilter.GaussianBlur(11.0))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path, (-2398.0, 1604.0, 2398.0, 2398.0)


def _noise_mask(path, seed, lo, hi, gain=1.0, scale=0.5, base=0.0, paths=None, blobs=(), slabs=()):
    """a blotchy weight map over the deck field (4796 x 794 units): fractal value noise (octaves of 600, 300, 150, 75 units) pushed through a soft threshold between lo and hi,
    plus an optional `paths` mask (0..255 gray). Deterministic"""
    import numpy as np
    from PIL import Image
    W, H = int(4796 * scale), int(794 * scale)
    rng = np.random.RandomState(seed)
    acc = np.zeros((H, W), dtype=np.float64)
    amp, tot = 1.0, 0.0
    for cell in (600.0, 300.0, 150.0, 75.0):
        gw, gh = max(2, int(4796 / cell) + 2), max(2, int(794 / cell) + 2)
        g = Image.fromarray((rng.rand(gh, gw) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)
        acc += amp * (np.asarray(g, dtype=np.float64) / 255.0)
        tot += amp
        amp *= 0.55
    acc /= tot
    t = np.clip((acc - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    t = t * t * (3.0 - 2.0 * t) * gain + base
    if paths is not None:
        p = np.asarray(Image.open(paths).convert('L'), dtype=np.float64) / 255.0
        t = np.maximum(t, p)
    if blobs:                                      # irregular patches: (x, y, rx, ry, weight 0..1) in deck coordinates, feathered, over the noise
        from PIL import ImageDraw, ImageFilter
        bm = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(bm)
        br = np.random.RandomState(seed + 1)
        for (bx, by, rx, ry, v) in blobs:
            for _ in range(5):                    # a patch is a cluster of ellipses, not one oval
                ox, oy = br.uniform(-0.5, 0.5) * rx, br.uniform(-0.5, 0.5) * ry
                ex, ey = (bx + ox + 2398.0) * scale, (2398.0 - (by + oy)) * scale
                ax, ay = rx * br.uniform(0.5, 0.9) * scale, ry * br.uniform(0.5, 0.9) * scale
                d.ellipse([ex - ax, ey - ay, ex + ax, ey + ay], fill=int(255 * v))
        bm = bm.filter(ImageFilter.GaussianBlur(9.0))
        t = np.maximum(t, np.asarray(bm, dtype=np.float64) / 255.0)
    if slabs:                                      # B-floor: tile-to-tile value variation: each slab (x0, y0, x1, y1, k, o) takes t * k + o (a cleaner or a dirtier slab)
        K = np.ones((H, W), dtype=np.float64)
        O = np.zeros((H, W), dtype=np.float64)
        for (x0, y0, x1, y1, k, o) in slabs:
            c0, c1 = int(round((x0 + 2398.0) * scale)), int(round((x1 + 2398.0) * scale))
            r0, r1 = int(round((2398.0 - y1) * scale)), int(round((2398.0 - y0) * scale))
            K[max(0, r0):max(0, r1), max(0, c0):max(0, c1)] = k
            O[max(0, r0):max(0, r1), max(0, c0):max(0, c1)] = o
        t = t * K + O
    out = Image.fromarray((np.clip(t, 0.0, 1.0) * 255).astype('uint8'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    return path


# B-floor: the deck is a constructed floor. Stock (cp_disco, frames of review 22 and the platform box): poured concrete, light and mottled, with saw-cut joints; ours was one dark
# brown plane (the stain layer covered half the deck). Slabs 191.84 x 198.5 with 2.0 joints over a dark backing, a tone per slab, coping stones with joints, a grating drain at the north wall.
SLAB_NX, SLAB_NY = 25, 4
SLAB_GAP = 3.0                      # M2: stock saw cuts read by contrast: 3 wide, near-black grout
DECK_X0, DECK_X1, DECK_Y0, DECK_Y1 = -2398.0, 2398.0, 1604.0, 2398.0
JOINT_BACK = 'w/metal_painted_01_black'
COPING = ('w/concrete_wall_painted_01',)                   # M2: one uniform pale concrete, joints only
DECK_MODE = os.environ.get('PLAT_DECK_MODE', 'G')    # M2: 'strips' lays candidates A (x<-1600), B (-1600..-800), C (-800..) ; 'A' 'B' 'C' the whole deck
DRAIN = 'w/metal_grate_expanded_panel'
# keepouts of the north wall's foot for the drain: (x0, x1): the arch, the perk machine, the wall buy, the base's bin, the two ground spawners
DRAIN_GAPS = ((-800.0, -200.0), (-1966.0, -1834.0), (-1346.0, -1154.0), (-1776.0, -1724.0), (-1664.0, -1536.0), (1536.0, 1664.0))
REPORT_FLOOR = {}


def _cut(rect, holes):
    """rect minus the holes (axis aligned rectangles) -> list of rects"""
    out = [rect]
    for h in holes:
        nxt = []
        for (a0, b0, a1, b1) in out:
            if h[2] <= a0 or h[0] >= a1 or h[3] <= b0 or h[1] >= b1:
                nxt.append((a0, b0, a1, b1))
                continue
            if h[1] > b0:
                nxt.append((a0, b0, a1, h[1]))
            if h[3] < b1:
                nxt.append((a0, h[3], a1, b1))
            m0, m1 = max(a0, h[0]), min(a1, h[2])
            yy0, yy1 = max(b0, h[1]), min(b1, h[3])
            if m0 > a0:
                nxt.append((a0, yy0, m0, yy1))
            if m1 < a1:
                nxt.append((m1, yy0, a1, yy1))
        out = [r for r in nxt if r[2] - r[0] > 0.5 and r[3] - r[1] > 0.5]
    return out


def slab_rects():
    """the deck's slabs: (x0, y0, x1, y1) inset by half a joint, wells cut out (over a well only the part north of its landing at y 1760)"""
    sx = (DECK_X1 - DECK_X0) / SLAB_NX
    sy = (DECK_Y1 - DECK_Y0) / SLAB_NY
    holes = [(w0, 1600.0, w1, 1760.0) for w0, w1 in WELLS]
    g = SLAB_GAP / 2.0
    out = []
    for i in range(SLAB_NX):
        for j in range(SLAB_NY):
            r = (DECK_X0 + i * sx + g, DECK_Y0 + j * sy + g, DECK_X0 + (i + 1) * sx - g, DECK_Y0 + (j + 1) * sy - g)
            out += _cut(r, holes)
    return out


def _slab_tones(rects, seed=71):
    """per slab (k, o): about a third cleaner (the base concrete shows), a quarter dirtier, the rest as the noise has it"""
    rng = random.Random(seed)
    tones = []
    for r in rects:
        u = rng.random()
        if u < 0.34:
            tones.append((0.35, 0.0))
        elif u < 0.74:
            tones.append((0.8, 0.0))
        elif u < 0.92:
            tones.append((1.0, 0.18))
        else:
            tones.append((1.0, 0.34))
    return tones


def coping(m, z):
    """the platform edge: coping stones y 1566..1590 as geometry, 100 segments with 1.6 joints over a dark filler, the nose bevelled, two stock concretes in turn"""
    soup = P.Soup()
    n = 100
    L = (DECK_X1 - DECK_X0) / n
    gap = 1.6
    rng = random.Random(5)
    prof = [(-0.6, -326.0), (-0.6, -321.6), (0.9, z), (23.0, z), (24.0, z - 1.0), (24.0, -326.0)]
    for k in range(n):
        a = DECK_X0 + k * L
        b = a + L - gap
        mat = COPING[0]
        soup.add(mat, P.strip((a, 1566.0), (b, 1566.0), prof))
        soup.add(JOINT_BACK, P.box(b, 1565.4, -326.0, b + gap, 1590.0, z - 0.8))
    nn = HB.put_soup(m, soup, 'plat_coping', 'plat_shell')
    REPORT_FLOOR['coping'] = {'segments': n, 'length': round(L, 2), 'joint': gap, 'materials': list(COPING)}
    return nn


def drain(m, z):
    """a grating channel along the north wall's foot (y 2377..2389), in 48-long panels, gaps where something stands"""
    soup = P.Soup()
    xs = DECK_X0
    k = 0
    step = 48.0
    while xs + step <= DECK_X1 + 0.1:
        a, b = xs + 1.0, xs + step - 1.0
        xs += step
        if any(not (b <= g0 or a >= g1) for g0, g1 in DRAIN_GAPS):
            continue
        soup.add(DRAIN, P.quad((a, 2377.0, z + 0.1), (b, 2377.0, z + 0.1), (b, 2389.0, z + 0.1), (a, 2389.0, z + 0.1)))
        k += 1
    nn = HB.put_soup(m, soup, 'plat_drain', 'plat_shell')
    bq = []                                                     # the channel's dark floor under the grating (the gaps between panels show a dark slot, not the deck)
    for a, b in HB.spans(DECK_X0, DECK_X1, DRAIN_GAPS):
        bq += P.quad((a, 2377.0, z + 0.02), (b, 2377.0, z + 0.02), (b, 2389.0, z + 0.02), (a, 2389.0, z + 0.02))
    HB.put(m, JOINT_BACK, bq, 'plat_drain_back', 'plat_shell')
    REPORT_FLOOR['drain'] = {'panels': k, 'y': [2377.0, 2389.0], 'gaps': [list(g) for g in DRAIN_GAPS]}
    return nn + 1


GRIME_MEAN = 0.12


def _grime_masks(rects, slabs, mask, blobs, leaks, low):
    """M3: a station dead since 1984 is not clean: stain layer at a mean of about 0.12, concentrated at the wall foot, column feet, the edge, bench feet and the wear paths (the paths mask at
    half strength), a high noise window (few broad drifts), the per-slab tone kept; the damp layer only under the leaks and low spots"""
    import numpy as np
    from PIL import Image
    st = _noise_mask(os.path.join(ART, 'floor_stain_g.png'), 11, 0.66, 0.92, 0.5, paths=mask, blobs=blobs, slabs=slabs)
    a = np.asarray(Image.open(st), dtype=np.float64)
    f = min(1.0, GRIME_MEAN * 255.0 / max(a.mean(), 1e-6))
    Image.fromarray(np.clip(a * f, 0, 255).astype('uint8')).save(st)
    REPORT_FLOOR['stain_mean'] = round(float((a * f).mean() / 255.0), 3)
    wa = _noise_mask(os.path.join(ART, 'floor_water_g.png'), 23, 0.9, 0.95, 0.5, blobs=leaks + low, slabs=slabs)
    return st, wa


def _deck_variants(stain, water, pud):
    """M2 candidates over the same masks: A the pale concrete alone (no stain, no water, no puddle), B light stain (x0.5, mean about 0.13) + the water and puddles, C the M1 mix.
    DECK_MODE 'strips': A for x < -1600, B for -1600..-800, C elsewhere; 'A' 'B' 'C': the whole deck"""
    import numpy as np
    from PIL import Image
    if DECK_MODE == 'C':
        return stain, water, pud
    out = []
    for path in (stain, water, pud):
        a = np.asarray(Image.open(path), dtype=np.float64)
        c = np.arange(a.shape[1])
        x = DECK_X0 + c / 0.5 / 1.0 * 1.0
        x = -2398.0 + c / 0.5
        if path == stain:
            fa, fb = 0.0, 0.5
        elif path == water:
            fa, fb = 0.0, 1.0
        else:
            fa, fb = 0.0, 1.0
        if DECK_MODE == 'A':
            f = np.full(a.shape[1], fa)
        elif DECK_MODE == 'B':
            f = np.full(a.shape[1], fb)
        else:
            f = np.where(x < -1600.0, fa, np.where(x < -800.0, fb, 1.0))
        o = os.path.splitext(path)[0] + '_' + DECK_MODE + '.png'
        Image.fromarray(np.clip(a * f[None, :], 0, 255).astype('uint8')).save(o)
        out.append(o)
    return tuple(out)


def floor(m):
    """the deck's face as a constructed floor: slabs with joints over a dark backing (render-only, 0.4 proud; the base keeps collision and nav), the coping with joints, the worn yellow line, the drain"""
    mask, rect = _floor_mask(os.path.join(ART, 'floor_wear.png'))
    # patches where water and dirt gather, at the scale of metres: under the north wall's leaks (x -1900, -400, 1500), along the lip (damp edge), at the column feet, low spots
    leaks = [(-1900.0, 2330.0, 150.0, 90.0, 0.9), (-400.0, 2330.0, 170.0, 90.0, 0.9), (1500.0, 2330.0, 150.0, 90.0, 0.8), (-800.0, 2250.0, 90.0, 60.0, 0.6)]
    lipdamp = [(x, 1640.0, 160.0, 36.0, 0.7) for x in range(-2200, 2300, 420)]
    feet = [(x, 2000.0, 70.0, 70.0, 0.8) for x in (-1920.0, -1280.0, -768.0, 256.0, 1024.0, 1792.0)]
    low = [(-1300.0, 1850.0, 220.0, 120.0, 0.8), (150.0, 1750.0, 200.0, 110.0, 0.7), (1250.0, 2100.0, 240.0, 120.0, 0.8), (-2100.0, 2050.0, 160.0, 120.0, 0.6)]
    wallfoot = [(x, 2372.0, 150.0, 30.0, 0.75) for x in range(-2300, 2400, 300)]
    benchfeet = [(x, 2335.0, 110.0, 40.0, 0.6) for x in (-2048.0, -1024.0, 64.0, 1300.0)] + [(x, y, 40.0, 60.0, 0.5) for x in (-1100.0, 640.0) for y in (1940.0, 2060.0)]
    rects = slab_rects()
    tones = _slab_tones(rects)
    slabs = [(r[0], r[1], r[2], r[3], k, o) for r, (k, o) in zip(rects, tones)]
    stain = _noise_mask(os.path.join(ART, 'floor_stain.png'), 11, 0.46, 0.80, 0.9, paths=mask, blobs=feet + lipdamp + wallfoot, slabs=slabs)      # layer 2: dirt (B-floor: pulled back from a mean of 0.51, a tone per slab)
    water = _noise_mask(os.path.join(ART, 'floor_water.png'), 23, 0.52, 0.72, 0.9, blobs=leaks + low, slabs=slabs)                      # layer 1: the damp / water stains
    pud = _noise_mask(os.path.join(ART, 'floor_puddle.png'), 37, 0.66, 0.84, 0.8, blobs=[(x, y, rx * 0.5, ry * 0.5, 0.95) for (x, y, rx, ry, v) in leaks + low])    # layer 3: the wet, reflective spots inside the damp areas
    if DECK_MODE == 'G':
        stain, water = _grime_masks(rects, slabs, mask, feet + lipdamp + wallfoot + benchfeet, leaks, low)
    else:
        stain, water, pud = _deck_variants(stain, water, pud)
    z = Z0 + 0.4
    paint = [{'type': 'mask', 'image': stain, 'rect': list(rect), 'axis': 'z', 'grid': 16.0, 'layer': 2},
             {'type': 'mask', 'image': water, 'rect': list(rect), 'axis': 'z', 'grid': 16.0, 'layer': 1},
             {'type': 'mask', 'image': pud, 'rect': list(rect), 'axis': 'z', 'grid': 16.0, 'layer': 3}]
    back = []                                                   # the joint backing: one dark face under the slabs (0.25 below their top), the wells cut as before
    for a, b in HB.spans(DECK_X0, DECK_X1, WELLS):
        back += P.quad((a, DECK_Y0, Z0 + 0.15), (b, DECK_Y0, Z0 + 0.15), (b, DECK_Y1, Z0 + 0.15), (a, DECK_Y1, Z0 + 0.15))
    for w0, w1 in WELLS:
        back += P.quad((w0, 1760.0, Z0 + 0.15), (w1, 1760.0, Z0 + 0.15), (w1, DECK_Y1, Z0 + 0.15), (w0, DECK_Y1, Z0 + 0.15))
    HB.put(m, JOINT_BACK, back, 'plat_joint_back', 'plat_shell')
    quads = []
    for (a0, b0, a1, b1) in rects:
        quads += P.quad((a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z))
    HB.put(m, PLATFORM, quads, 'plat_floor_slabs', 'plat_shell', blend={'paint': paint, 'z0': z}, size=48.0)
    nq = len(quads)
    n = 2
    n += coping(m, z)
    n += drain(m, z)
    from PIL import Image, ImageFilter                           # the yellow line: the painted concrete blend, layer 1 (the yellow paint) painted worn, beside the coping
    rng = random.Random(9)
    W, H = int(4796 * 0.5), 8
    im = Image.new('L', (W, H), 235)
    px_ = im.load()
    for _ in range(260):
        cx, r = rng.randrange(W), rng.randint(2, 14)
        v = rng.choice((60, 100, 150))
        for xx in range(max(0, cx - r), min(W, cx + r)):
            for yy in range(H):
                if rng.random() < 0.8:
                    px_[xx, yy] = min(px_[xx, yy], v)
    im = im.filter(ImageFilter.GaussianBlur(1.0))
    lp = os.path.join(ART, 'yellow_wear.png')
    im.save(lp)
    line = []
    for a, b in HB.spans(-2398.0, 2398.0, WELLS):
        line += P.quad((a, 1590.0, z + 0.05), (b, 1590.0, z + 0.05), (b, 1604.0, z + 0.05), (a, 1604.0, z + 0.05))
    for w0, w1 in WELLS:
        line += P.quad((w0, 1590.0, z + 0.05), (w1, 1590.0, z + 0.05), (w1, 1600.0, z + 0.05), (w0, 1600.0, z + 0.05))
    HB.put(m, PAINTED, line, 'plat_yellow_line', 'plat_shell', blend={'paint': [{'type': 'mask', 'image': lp, 'rect': [-2398.0, 1590.0, 2398.0, 1604.0], 'axis': 'z', 'grid': 16.0, 'layer': 1}], 'z0': z}, size=32.0)
    REPORT['floor'] = {'slabs': len(rects), 'slab_size': [round((DECK_X1 - DECK_X0) / SLAB_NX, 2), round((DECK_Y1 - DECK_Y0) / SLAB_NY, 2)], 'joint': SLAB_GAP, 'source': 'cp_disco station platform, z 286',
                       'field_tris': nq, 'line_tris': len(line), 'wells_cut': 2, 'edge_and_drain': dict(REPORT_FLOOR)}
    return n + 1


def pit_floor(m):
    """R2: the pit's own floor (the base's iwz_conc_warm, pick on plat_edge.png: the pale blue-lilac strip beside the track) re-faced in the platform's grey concrete,
    render-only, 0.4 proud: the two strips y 1201..1424 and y 1552..1599 either side of the ballast bed"""
    st = _noise_mask(os.path.join(ART, 'pit_stain.png'), 5, 0.38, 0.6, 1.0)
    rect = [-2398.0, 1200.0, 2398.0, 1994.0]
    z = -383.6
    quads = []
    for y0, y1 in ((1201.0, 1424.0), (1552.0, 1599.0)):
        quads += P.quad((-2398.0, y0, z), (2398.0, y0, z), (2398.0, y1, z), (-2398.0, y1, z))
    HB.put(m, 'w/concrete_tiles_01', quads, 'plat_pit_floor', 'plat_shell', size=96.0)      # a matte stock concrete: the blue strip appeared only at the grazing view of plat_edge (a reflection), not in plat_pit
    REPORT['pit_floor'] = {'strips': [[1201.0, 1424.0], [1552.0, 1599.0]], 'material': PLATFORM}
    return 1


def walls(m):
    """north wall, the west end wall's deck part, the far wall above the pit, the pilasters: WALL_FIELD overlays 0.5 proud, courses, pilaster cladding"""
    chalk = (-1294.0, -1206.0, -276.0, -228.0)             # the base's chalk decal marking the wall buy sits 0.1 behind the face: left open
    north = P.wall_face('x', 2399.5, XW, XE, Z0, WALL_TOP, -1, openings=[(ARCH[0], ARCH[1], Z0, -64.0), chalk])
    west = P.wall_face('y', XW, 1600.0, 2399.5, Z0, WALL_TOP, +1)
    far = P.wall_face('x', 1200.5, XW, XE, Z0, WALL_TOP, +1)
    pil = []
    for cx in PILASTERS:
        pil += P.wall_face('x', 2391.5, cx - 18.5, cx + 18.5, Z0, WALL_TOP, -1)
        pil += P.wall_face('y', cx - 18.5, 2391.5, 2399.5, Z0, WALL_TOP, -1)
        pil += P.wall_face('y', cx + 18.5, 2391.5, 2399.5, Z0, WALL_TOP, +1)
    HB.put(m, HB.WALL_FIELD, north + west + far + pil, 'plat_walls', 'plat_shell', blend={'paint': [{'type': 'foot', 'height': 30.0, 'falloff': 140.0, 'layer': 1}, {'type': 'gradient', 'axis': 'z', 'from': -68.0, 'to': -28.0, 'w0': 0.0, 'w1': 255.0, 'layer': 1}], 'base': [0.5, 0.0, 0.0], 'z0': Z0})
    n = 1
    soup = P.Soup()
    SKIRT = [(0.2, Z0), (1.5, Z0), (1.5, Z0 + 8.5), (0.7, Z0 + 10.0), (0.2, Z0 + 10.0)]
    BAND = [(0.2, -240.0), (0.6, -240.0), (1.1, -239.5), (1.1, -229.5), (0.6, -229.0), (0.2, -229.0)]
    CAP = [(0.2, -36.0), (0.7, -36.0), (1.2, -35.5), (1.2, -28.5), (0.7, -28.0), (0.2, -28.0)]
    runs = []                                                                       # (from, to, with skirting and band); the room is on the left of the run
    for a, b in HB.spans(-2399.5, 2399.5, [(ARCH[0] - 2.0, ARCH[1] + 2.0)]):
        runs.append(((b, 2400.0), (a, 2400.0), True))
    runs.append(((ARCH[1] + 2.0, 2400.0), (ARCH[0] - 2.0, 2400.0), False))        # the cap rail runs on over the arch's lintel
    for cx in PILASTERS:
        runs.append(((cx + 18.5, 2392.0), (cx - 18.5, 2392.0), True))
    runs.append(((-2400.0, 2399.5), (-2400.0, 1600.0), True))
    runs.append(((-2399.5, 1200.0), (2399.5, 1200.0), True))
    for a, b, low in runs:
        if low:
            soup.add(CONCRETE, P.strip(a, b, SKIRT))
            soup.add(BLUE, P.strip(a, b, BAND))
        soup.add(CONCRETE, P.strip(a, b, CAP))
    n += HB.put_soup(m, soup, 'plat_courses', 'plat_shell')
    REPORT['walls'] = {'north_tris': len(north), 'west_tris': len(west), 'far_tris': len(far), 'pilaster_tris': len(pil), 'pilasters': len(PILASTERS), 'chalk_opening': list(chalk), 'arch_open': list(ARCH),
                       'course_tris': soup.count()}
    return n


def vaults(m):
    """jack arches: one shallow barrel per bay between the base's ribs (springing z -28, crown z -8), axis along y; render-only plaster with the platform blend's water-stain layer"""
    from PIL import ImageFilter
    edges = [(XW, RIB_E[0] - 16.0)] + [(RIB_E[k], RIB_E[k + 1] - 16.0) for k in range(18)] + [(RIB_E[18], XE)]
    tris = []
    seg = 16
    y0, y1 = 1200.5, 2399.5
    for a, b in edges:
        xc, half = (a + b) / 2.0, (b - a) / 2.0
        pts = [(a + (b - a) * i / seg) for i in range(seg + 1)]
        zs = [-8.0 - 20.0 * ((x - xc) / half) ** 2 for x in pts]
        for i in range(seg):
            q = [(pts[i], y0, zs[i]), (pts[i + 1], y0, zs[i + 1]), (pts[i + 1], y1, zs[i + 1]), (pts[i], y1, zs[i])]
            tris += P._outward([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], (xc, 1800.0, 200.0))
    rng = random.Random(3)
    im, d = _mask_canvas(4800.0, 1200.0, 0.5)
    W, H = im.size
    for _ in range(90):
        cx, cy = rng.uniform(0, W), rng.choice((rng.uniform(0, 70), rng.uniform(H - 70, H), rng.uniform(0, H)))
        r = rng.uniform(25, 90)
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=rng.choice((90, 140, 190)))
    im = im.filter(ImageFilter.GaussianBlur(10))
    mp = os.path.join(ART, 'ceiling_water.png')
    os.makedirs(ART, exist_ok=True)
    im.save(mp)
    HB.put(m, VAULT_MAT, tris, 'plat_vaults', 'plat_shell')                  # M2: lighter plaster between the ribs (the stain blend read as a dark slab)
    n = 1
    # B-floor: the vault reads as built. A plaster springer moulding on both sides of every bay (it drops 5 under the rib's underside), a keystone band on the crown, a conduit run
    # above each tube row with clamps at the ribs and a cable drop to every tube
    soup = P.Soup()
    MOULD = [(0.0, -33.0), (7.0, -33.0), (11.0, -30.0), (11.0, -24.0), (0.0, -24.0)]
    KEY = [(0.0, -8.0), (1.5, -9.8), (12.5, -9.8), (14.0, -8.0)]
    for a, b in edges:
        xc = (a + b) / 2.0
        soup.add('w/plaster_wall_04_grey', P.strip((a, y1), (a, y0), MOULD))                    # direction -y: its left normal is +x, into the bay
        soup.add('w/plaster_wall_04_grey', P.strip((b, y0), (b, y1), MOULD))                    # direction +y: its left normal is -x, into the bay
        soup.add('w/plaster_wall_04_grey', P.strip((xc + 7.0, y0), (xc + 7.0, y1), KEY))
    for ty in TUBES:
        soup.add('w/metal_painted_grey_03', P.box(XW + 1.5, ty - 2.0, -33.0, XE - 1.5, ty + 2.0, -29.0))
        for e in RIB_E:                                                                           # clamps on the rib's underside
            soup.add('w/metal_painted_01_black', P.box(e - 9.0, ty - 3.0, -33.5, e - 4.0, ty + 3.0, -28.4))
        for k in range(18):                                                                       # a drop from the conduit to every tube (tubes x -2176 + 256 k)
            x = -2176.0 + 256.0 * k
            soup.add('w/metal_painted_01_black', P.box(x - 0.7, ty - 0.7, -62.0, x + 0.7, ty + 0.7, -33.0))
    n += HB.put_soup(m, soup, 'plat_vault_detail', 'plat_shell')
    REPORT['vaults'] = {'bays': len(edges), 'tris': len(tris), 'rise': 20.0, 'material': PLATFORM + ' (concrete, water-stain layer 1)', 'detail_tris': soup.count(), 'moulding': 'plaster, springers and crown key',
                        'conduit_rows': list(TUBES), 'drops': 36}
    return n


# ================================================================================================ P1: light
TUBES = {1660.0: ('xLxdxLxLx', 'LxLLxLdLx'), 1852.0: ('LdLLdLLLL', 'xLdxodxdL'), 2148.0: ('LxLdxoLLd', 'LxdxLdoxL')}
EDGE_ROWS = {1660.0}                               # R9: a row over the platform edge (blind review 23: the train side a black mass, the deck by the edge dark; studio light gave the
                                                   # car side 0 direct light): baked only (no runtime slot), it feeds the lightmap of the edge and the light grid the cars sample
HERO = {(1852.0, 7), (2148.0, 6), (1852.0, 10)}      # R3: a working tube with a stronger, narrower spot: the clock and the zero stud, the arch threshold, car 1's door
WARM_K = range(5, 9)                               # the gala area (x -896..-128) is lit warm (3800 K), the rest cool (5600 K)      # per row: west bays 0..8, east bays 9..17 (L live, o one bulb, d damaged, x off)
TUBE_MODEL = {'L': 'me_lightfluohang_on', 'o': 'me_lightfluohang_onebulb', 'd': 'me_lightfluohang_damaged', 'x': 'me_lightfluohang'}
TUBE_I = float(os.environ.get('P1_TUBE_I', '1.1'))
TUBE_R = float(os.environ.get('P1_TUBE_R', '420'))
TUBE_CONE = (float(os.environ.get('P1_TUBE_IN', '21')), float(os.environ.get('P1_TUBE_OUT', '47')))
TUBE_Z = -66.0
PIT_I = float(os.environ.get('P1_PIT_I', '0.5'))
UP_I = float(os.environ.get('P1_UP_I', '0.15'))
VARY = (1.0, 0.75, 1.1, 0.9, 1.0, 0.8, 1.15, 0.7, 1.0)
PIT_R = float(os.environ.get('P1_PIT_R', '2.4'))


def lights(m):
    from studio import fixtures as F
    m.use('plat_lights')
    cool = F.kelvin_rgb(5600)
    warm = F.kelvin_rgb(3800)
    rods = P.Soup()
    live = {'west': 0, 'east': 0}
    kinds = {'L': 0, 'o': 0, 'd': 0, 'x': 0}
    k_id = 0
    for y, (west, east) in sorted(TUBES.items()):
        for k, ch in enumerate(west + east):
            x = -2176.0 + 256.0 * k
            B.prop(m, TUBE_MODEL[ch], (x, y, TUBE_Z), yaw=90.0, layer='plat_lights', id='plat_tube_%d' % k_id)
            kinds[ch] += 1
            for dx in (-22.0, 22.0):                                           # two rods up to the crown of the jack arch
                rods.add('w/metal_painted_01_black', P.box(x + dx - 0.6, y - 0.6, TUBE_Z, x + dx + 0.6, y + 0.6, -8.0))
            if ch in 'Lo':
                f = 1.0 if ch == 'L' else 0.35
                hero = (y, k) in HERO and ch == 'L'
                col = warm if k in WARM_K else cool
                if y in EDGE_ROWS:
                    B.light(m, (x, y, TUBE_Z - 7.0), color=col, radius=TUBE_R, intensity=round(TUBE_I * f * VARY[k % 9], 3), group='emergency', type='spot', dir=[0.0, 0.0, -1.0],
                            inner=TUBE_CONE[0], outer=TUBE_CONE[1], zone='platform_a', layer='plat_lights', id='plat_tube_%d_l' % k_id)
                    B.light(m, (x, y, TUBE_Z + 1.0), color=col, radius=300.0, intensity=round(UP_I * f, 3), group='emergency', type='spot', dir=[0.0, 0.0, 1.0],
                            inner=40.0, outer=85.0, zone='platform_a', layer='plat_lights', id='plat_tube_%d_up' % k_id)
                    if ch == 'L':
                        live['west' if x < 0 else 'east'] += 1
                    k_id += 1
                    continue
                B.light(m, (x, y, TUBE_Z - 7.0), color=col, radius=TUBE_R * (1.15 if hero else 1.0), intensity=round(TUBE_I * f * (1.7 if hero else VARY[k % 9]), 3), group='emergency', type='spot', dir=[0.0, 0.0, -1.0],
                        inner=17.0 if hero else TUBE_CONE[0], outer=36.0 if hero else TUBE_CONE[1], runtime=True, bake='bounce', shadows=True if (hero or (k in WARM_K and ch == 'L')) else None, zone='platform_a', layer='plat_lights', id='plat_tube_%d_l' % k_id)      # R4: the heroes and the warm gala tubes cast shadows (they hang ~40 below the ribs)
                B.light(m, (x, y, TUBE_Z + 1.0), color=col, radius=300.0, intensity=round(UP_I * f, 3), group='emergency', type='spot', dir=[0.0, 0.0, 1.0],
                        inner=40.0, outer=85.0, zone='platform_a', layer='plat_lights', id='plat_tube_%d_up' % k_id)      # the tube's own glow on the vault (baked, no runtime slot)
                if ch == 'L':
                    live['west' if x < 0 else 'east'] += 1
            k_id += 1
    HB.put_soup(m, rods, 'plat_rods', 'plat_shell')
    bx = (-2200.0, -1450.0, -700.0, 500.0, 1300.0, 2000.0)
    for i, x in enumerate(bx):
        B.fixture(m, 'bulkhead', (x, 1200.5, -250.0), 90.0, kelvin=2800, intensity=PIT_I, radius=PIT_R, group='emergency', bake='baked', zone='platform_a', layer='plat_lights', id='plat_pit_lamp_%d' % i)
    REPORT['lights'] = {'tubes': k_id, 'live': dict(live), 'one_bulb': kinds['o'], 'damaged': kinds['d'], 'off': kinds['x'], 'tube_intensity': TUBE_I, 'tube_radius': TUBE_R,
                        'tube_cone': list(TUBE_CONE), 'tube_runtime_spots': live['west'] + live['east'] + kinds['o'], 'pit_lamps_baked': len(bx), 'pit_intensity': PIT_I, 'pit_radius_k': PIT_R}


def build(m, A=None):
    m.add_layer('plat_cams')
    cameras(m)
    for lay in ('plat_shell', 'plat_lights'):
        m.add_layer(lay)
    m.use('plat_shell')
    remove_old_columns(m)
    n = columns(m) + girders(m) + floor(m) + pit_floor(m) + walls(m) + vaults(m)
    lights(m)
    REPORT['authored_mesh_objects'] = n
    return {'layers': ['plat_cams', 'plat_shell', 'plat_lights'], 'report': REPORT}
