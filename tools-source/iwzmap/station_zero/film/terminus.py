"""Station Zero, the Terminus (bible zone 19; redesign PLAN decision 4; T1, 27 Nov 2026).

The station as a timetable knows it: one platform bay of green-bar printer paper, far from the map, reached only by the trip from the
cab of car 1 (modules/terminus.gsc). The stock Pack-a-Punch machine (a film projector) stands on a red-oxide validator post where a
ticket validator would, faces across the empty track and throws the next reel onto the paper wall: the projected second platform.
No sign names the machine. Target frame: C:/studio-data/sz/film/concept/terminus.png.

    build(m)   adds the section's layers (ids and layers prefixed terminus_) to a Studio Map
    main()     writes C:/studio-data/sz/film/terminus/doc: the B1 document (base_lit_nopap + its layers and settings) + this section

    STUDIO_ROOT=C:/studio python terminus.py [--out <doc folder>] [--b1 <B1 doc folder>]
"""
import argparse
import glob
import math
import os
import shutil
import sys

STUDIO_ROOT = os.environ.get('STUDIO_ROOT') or r'C:\studio'
if STUDIO_ROOT not in sys.path:
    sys.path.insert(0, STUDIO_ROOT)
from studio import Map, build as B  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terminus_paper  # noqa: E402
import terminus_prints  # noqa: E402
import terminus_stock  # noqa: E402
import terminus_arch  # noqa: E402

ART = os.environ.get('SZ_TERMINUS_ART') or r'C:\studio-data\sz\film\art\terminus'
DERIVED = os.environ.get('SZ_TERMINUS_DERIVED') or r'C:\studio-data\sz\film\terminus\art'     # pictures this file derives from ART
B1_DOC = r'C:\studio-data\sz\film\b1\doc'
OUT_DOC = r'C:\studio-data\sz\film\terminus\doc'
# the base: B1's base_lit_nopap regenerated from THIS worktree (C:\studio-data\sz\film\terminus\regen.sh <out> IWZ_LIT_FIRST=1): 19 of 20 files equal to B1's, the
# one difference modules/cp_iwz_terminus.gsc (the Terminus vision). Studio rebuilds modules/ only when the base's module equals what this SDK emits
# (studio/basegame.py), so a module change needs its regenerated base, or the build keeps the base's old module with the markers of the layers left out.
BASE = r'C:\studio-data\sz\film\terminus\base_lit_nopap'

# ------------------------------------------------------------------------------------------------ the place
# A far box: 6,300 units west and 6,400 south of the nearest base geometry (x -4004..3809, y 1199..4601) and of every zone of the bible
# (x -5000..5300, y -400..5800); inside the light grid (x -12288..6144, y -6144..6144, z -2048..4096). Nothing above or under it.
X0, X1 = -10900.0, -9500.0          # 1,400 along the platform (x)
Y0, Y1 = -5200.0, -4300.0           # 900 across: the screen wall (south, Y0) .. the back wall (north, Y1)
YE = -4944.0                        # the platform edge; the deck is YE..Y1 (644 deep), the paper "track bed" Y0..YE (256)
ZD, ZP, ZC = 0.0, -56.0, 320.0      # deck, the drop where the track would be (56), ceiling underside (bible: 320)
T = 16.0                            # wall and slab thickness
XM = (X0 + X1) / 2                  # -10200, the split of every long piece (no piece wider than 1,024)
PITCH = 288.0                       # column pitch (QUALITY-BAR rule 23, the stock station's)
COLS_X = [XM + PITCH * (k - 2) for k in range(5)]
COL_Y, COL_W = Y1 - 72.0, 48.0
BENCH_X = [(COLS_X[k] + COLS_X[k + 1]) / 2 for k in range(4)]

# the machine: the stock projector (zmb_pap_machine_animated, 121 x 44.5 x 92) on the validator post. Measured in pass 1: the relocated scriptable lays the
# model's long axis 90 degrees from the pap yaw (yaw 270 put it along x, reels east). PAP_YAW 180 lays it along y, lens end south toward the screen, and the
# user stands at its west side, as at the stock machine. blend_core.pap_offsets puts the machine 10 behind the use point: machine at USE + (10, 0).
POST_H = 40.0
PAP_YAW = 180.0
MACH = (XM, -4640.0)
USE = (MACH[0] - 10.0, MACH[1], POST_H)
LENS = (MACH[0], MACH[1] - 64.0, POST_H + 52.0)          # the lens end of the body (+X), about 52 over its feet
SCREEN = (MACH[0] - 190.0, Y0, 178.0, 576.0, 324.0)              # centre x, wall y, centre z, w, h of the projected picture

ARRIVAL = (-9700.0, -4640.0, ZD)     # the marker: the module spreads four slots 48 apart along y (-72, -24, 24, 72) and faces them west
ARRIVAL_YAW = 180.0
SLOTS = [(ARRIVAL[0], ARRIVAL[1] + k * 48.0 - 72.0) for k in range(4)]
AREA = [X0, Y0, ZP - 16.0, X1, Y1, ZC]                  # the Terminus box the module reads (pause, return): the whole room, the drop included

CREASE_X0 = float(os.environ.get('SZ_TERMINUS_CREASE', '0'))     # where the texture's sheet joints fall in world x (measured in the first T2 frames)
WALL_TILE = 256.0                    # T2: one tile = 256 units (8 bars of 32 units, two sheets of 128: terminus_paper.py); T1's was 128 with bars of 8
PAPER_GLOSS = 0.12                   # matte paper

# T3: stock surfaces and props (terminus_stock.py) instead of the drawn paper; SZ_TERMINUS_STOCK=0 builds T2's paper room
STOCK = os.environ.get('SZ_TERMINUS_STOCK', '1') != '0'
ARCH = os.environ.get('SZ_TERMINUS_ARCH', '1') != '0'        # T4: the room as architecture (terminus_arch.py, the Arcade's method); 0 builds T3's stock-prop room
LIGHT_GROUP = 'emergency'            # lit-first base: every lamp baked (PLAN decision 3)
# the machine's key (I1, 28 Nov): T1's key (3.0, baked + a runtime row at x1,000) left the body at 0.13 of the paper: the scriptable takes baked light only
# through the light grid, and a plain runtime row is about 1/27 of the baker's light (L1's calibration). Now a stock track spot hung on a rod, ABOVE-FRONT on
# the side the player arrives from and term_machine looks from (east-south), 111 units from the body's centre (the stock projection room's key), aimed
# at the body, `bake='bounce'`: the engine draws its direct light at intensity x 27,000 (studio BOUNCE_ROW_PER_UNIT), the lightmap keeps its bounce.
KEY_TOP = (MACH[0] + 30.0, MACH[1] - 130.0, 182.0)       # the head's top (where its rod meets it); at (+51, -40) it hung in front of the FARE VALIDATION
#                                                         board (y -4692..-4588) in the arrival view and hid FARE: now south of the board's edge from there
KEY_AIM = (MACH[0], MACH[1] - 6.0, POST_H + 48.0)       # the body's centre
KEY_INTENSITY = float(os.environ.get('SZ_TERMINUS_KEY', '9.0'))   # measured (station\mach, term_machine, display luma): body / paper 0.126 before,
#                                                                     0.311 at 3.0, 0.306 at 3.0 + ink, 0.456 at 7.0 + ink (no clipped pixel)
KEY_RADIUS = 230.0                                      # the body at about 0.5 of the radius: where L1 calibrated the engine row
KEY_CONE = (20.0, 38.0)
KEY_KELVIN = 2900
# the ink (I1, 28 Nov): the film's device for something darker than the machine behind and under it. A solid dot-matrix printed block on the back wall
# where term_machine's line of sight through the machine meets it, and a printed validator bay on the deck under the post; black ink, alpha = the dots'
# coverage, so the wall's own green-bar paper shows between the dots and around the ragged ends of the lines
INK = os.environ.get('SZ_TERMINUS_INK', '0') != '0'     # T2: off. The black blocks read as 'black smear stretching artifacts' in the panel
INK_WALL = (-10640.0, 156.0, 440.0, 216.0)              # centre x, centre z, w, h on the back wall (y Y1); bench backs (z 44) and strips (z 24, 296) clear
INK_BAY = (-10280.0, -4740.0, -10120.0, -4540.0)        # x0, y0, x1, y1 on the deck around the post (foot 60 x 60)
BEAM = 6.0                          # pass 3: 4.0 gave no visible warm rectangle around the picture
FIX_X = [XM + 140.0 * (k - 4.5) for k in range(10)]      # T2: ten fixtures a row, two rows (south of the deck's middle, and the north third)
FIX_Y = [-4790.0, -4470.0]
FIX_RADIUS = float(os.environ.get('SZ_TERMINUS_FIXR', '300'))
FIX_INTENSITY = float(os.environ.get('SZ_TERMINUS_FIXI', '2.4'))
FIX_GLOW = float(os.environ.get('SZ_TERMINUS_FIXG', '2.5'))


def fixture_picture():
    """the diffuser: a plain white picture (a sign needs a picture file)"""
    from PIL import Image
    out = os.path.join(DERIVED, 'fixture_white.png')
    if not os.path.isfile(out):
        Image.new('RGB', (64, 16), (255, 252, 244)).save(out)
    return out


def _p(*names):
    return os.path.join(ART, *names)


def derived_pictures():
    """the floor and ceiling paper: the same tile turned a quarter, so that the bars cross the platform (lines of constant x) as the bars of one
    fan-fold sheet laid along the platform would; written once into DERIVED"""
    from PIL import Image
    os.makedirs(DERIVED, exist_ok=True)
    out = os.path.join(DERIVED, 'paper_greenbar_tile_q.png')
    src = _p('paper_greenbar_tile.png')
    if not os.path.isfile(out) or os.path.getmtime(out) < os.path.getmtime(src):
        Image.open(src).convert('RGB').transpose(Image.Transpose.ROTATE_90).save(out)
    return {'floor': out, 'screen': screen_picture()}


def screen_picture():
    """the projected reel as light on paper, not a framed print (lead, pass 1): the art's vignetted border cropped away, the picture brightened, and an alpha
    that is the picture's own light (dark parts let the paper through) times a feather to nothing over the outer 14 % of each side"""
    import numpy as np
    from PIL import Image
    out = os.path.join(DERIVED, 'screen_second_platform_light.png')
    src = _p('screen_second_platform.png')
    if os.path.isfile(out) and os.path.getmtime(out) >= max(os.path.getmtime(src), os.path.getmtime(__file__)):
        return out
    im = Image.open(src).convert('RGB')
    w, h = im.size
    mx, my = int(w * 0.06), int(h * 0.08)
    im = im.crop((mx, my, w - mx, h - my)).resize((1024, 576), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    rgb = np.clip(a * 0.8, 0, 1)
    def ramp(n, f):
        t = np.minimum(np.arange(n) + 0.5, n - np.arange(n) - 0.5) / (n * f)
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)
    feather = ramp(576, 0.14)[:, None] * ramp(1024, 0.10)[None, :]
    alpha = np.clip(0.35 + lum * 1.4, 0, 1) * feather
    rgba = np.dstack([rgb, alpha])
    Image.fromarray((rgba * 255 + 0.5).astype('uint8'), 'RGBA').save(out)
    return out


def materials(m):
    """T2: the paper drawn at the concept's scale with normal maps (terminus_paper.py), two variants (a west half, b east half) so no two halves repeat"""
    d = derived_pictures()
    f = terminus_paper.paper_set(DERIVED)
    mat = {}
    for k in ('a', 'b'):
        mat['wall_' + k] = B.material(m, 'term_paper_wall_' + k, f['wall_' + k], normal=f['wall_%s_n' % k], gloss=PAPER_GLOSS, tile=WALL_TILE,
                                      id='terminus_mat_paper_wall_' + k)
        mat['floor_' + k] = B.material(m, 'term_paper_floor_' + k, f['floor_' + k], normal=f['floor_%s_n' % k], gloss=PAPER_GLOSS, tile=WALL_TILE,
                                       id='terminus_mat_paper_floor_' + k)
    mat['wall'], mat['floor'] = mat['wall_a'], mat['floor_a']
    mat['times'] = B.material(m, 'term_paper_times', f['times'], gloss=PAPER_GLOSS, tile=(COL_W, 192.0), id='terminus_mat_paper_times')
    mat.update({'post': 'w/metal_painted_red_01', 'iron': 'w/metal_painted_01_black', 'screen': d['screen']})
    return mat


# ------------------------------------------------------------------------------------------------ helpers
def _quad(a, b, c, d):
    return [[a, b, c], [a, c, d]]


def _fold(m, mat, p0, p1, n_in, up, size, id):
    """a 45 degree fold piece (render only) along the line p0 -> p1 where a floor meets a wall (up=+1) or a wall meets the ceiling (up=-1):
    it rises `size` from the floor `size` out from the wall. n_in is the unit (x, y) pointing from the wall into the room."""
    nx, ny = n_in
    z = p0[2]
    a = (p0[0] + nx * size, p0[1] + ny * size, z)
    b = (p1[0] + nx * size, p1[1] + ny * size, z)
    c = (p1[0], p1[1], z + up * size)
    d = (p0[0], p0[1], z + up * size)
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / WALL_TILE
    W = size * math.sqrt(2.0) / WALL_TILE
    tris = _quad(a, b, c, d)
    uvs = [[[0, 0], [L, 0], [L, W]], [[0, 0], [L, W], [0, W]]]
    # face the room: the normal of (b - a) x (c - a) must point along n_in (and up for a floor fold, down for a ceiling fold)
    ab = [b[i] - a[i] for i in range(3)]
    ac = [c[i] - a[i] for i in range(3)]
    n = (ab[1] * ac[2] - ab[2] * ac[1], ab[2] * ac[0] - ab[0] * ac[2], ab[0] * ac[1] - ab[1] * ac[0])
    if n[0] * nx + n[1] * ny + n[2] * up < 0:
        tris = [[t[0], t[2], t[1]] for t in tris]
        uvs = [[u[0], u[2], u[1]] for u in uvs]
    return B.mesh(m, mat, tris=[[list(p) for p in t] for t in tris], uvs=uvs, mode='render', id=id)


def _strip(m, at, normal, length, along, id, h=16.0):
    """sprocket-hole edge strips (paper_greenbar_edge.png, 128 x 16, alpha holes) along `length` from `at` in direction `along`"""
    n = max(1, int(round(length / 128.0)))
    w = length / n
    out = []
    for k in range(n):
        c = [at[i] + along[i] * (w * (k + 0.5)) for i in range(3)]
        rot = 0.0
        if abs(normal[2]) > 0.9 and abs(along[1]) > 0.9:
            rot = 90.0
        out.append(B.decal(m, image=_p('paper_greenbar_edge.png'), at=c, normal=normal, size=(w, h), rot=rot, id='%s_%d' % (id, k)))
    return out


# ------------------------------------------------------------------------------------------------ the section
def shell(m, mat):
    """floor, drop, walls, ceiling: one paper sheet turned up at every fold; pieces no wider than 1,024 (P1: a collision triangle wider than
    that is never split)"""
    m.use('terminus_shell')
    halves = [(X0, XM, 'w'), (XM, X1, 'e')]
    for a, b, s in halves:
        k = 'a' if s == 'w' else 'b'
        W, F = mat['wall_' + k], mat['floor_' + k]
        # floors are `floor` objects, not boxes: on a lattice base (this one) only floor, room, stair and mesh objects are regions that get new
        # navigation cells (studio/based.py _nav_lattice), and the island needs its cells
        B.floor(m, [a, YE, b, Y1], ZD, F, thick=ZD - ZP + 8.0, id='terminus_deck_' + s)        # the deck; its south face is the edge (the sheet folds over it)
        B.floor(m, [a, Y0, b, YE], ZP, F, thick=T, id='terminus_bed_' + s)                     # beyond the edge: no track, only paper, 56 lower
        B.box(m, [a, Y0 - T, ZP - T, b, Y0, ZC + 8.0], W, id='terminus_screen_wall_' + s)       # the far wall, one tall sheet: the screen
        B.box(m, [a, Y1, ZD - 8.0, b, Y1 + T, ZC + 8.0], W, id='terminus_back_wall_' + s)
        B.box(m, [a - (T if s == 'w' else 0.0), Y0 - T, ZC, b + (T if s == 'e' else 0.0), Y1 + T, ZC + 8.0], F, id='terminus_ceiling_' + s)
    for x, s in ((X0 - T, 'w'), (X1, 'e')):
        B.box(m, [x, Y0 - T, ZP - T, x + T, Y1 + T, ZC + 8.0], mat['wall_' + ('a' if s == 'w' else 'b')], id='terminus_end_wall_' + s)
    # the player stays on the deck: a clip along the edge (render-free, so the bake and the beam pass)
    for a, b, s in halves:
        B.clip(m, [a, YE, ZD, b, YE + 6.0, ZD + 160.0], id='terminus_edge_clip_' + s)


def folds(m, mat):
    """the paper turns where floor meets wall and wall meets ceiling: 45 degree fold pieces of 16, and a sprocket strip on each fold"""
    m.use('terminus_folds')
    W = mat['wall']
    S = 16.0
    k = 0
    for a, b, s in ((X0, XM, 'w'), (XM, X1, 'e')):
        _fold(m, W, (a, Y1, ZD), (b, Y1, ZD), (0, -1), 1, S, 'terminus_fold_back_floor_' + s)
        _fold(m, W, (a, Y0, ZP), (b, Y0, ZP), (0, 1), 1, S, 'terminus_fold_screen_floor_' + s)
        _fold(m, W, (a, Y1, ZC), (b, Y1, ZC), (0, -1), -1, S, 'terminus_fold_back_ceiling_' + s)
        _fold(m, W, (a, Y0, ZC), (b, Y0, ZC), (0, 1), -1, S, 'terminus_fold_screen_ceiling_' + s)
    for x, n, s in ((X0, (1, 0), 'w'), (X1, (-1, 0), 'e')):
        _fold(m, W, (x, YE, ZD), (x, Y1, ZD), n, 1, S, 'terminus_fold_%s_deck' % s)
        _fold(m, W, (x, Y0, ZP), (x, YE, ZP), n, 1, S, 'terminus_fold_%s_bed' % s)
        _fold(m, W, (x, Y0, ZC), (x, Y1, ZC), n, -1, S, 'terminus_fold_%s_ceiling' % s)
        k += 1
    # sprocket strips: along the platform edge (on the deck and down its face), under each wall top, above each floor fold
    L = X1 - X0
    _strip(m, (X0, YE + 8.0, ZD), (0, 0, 1), L, (1, 0, 0), 'terminus_strip_edge_top')
    _strip(m, (X0, YE, ZD - 8.0), (0, -1, 0), L, (1, 0, 0), 'terminus_strip_edge_face')
    _strip(m, (X0, Y1, ZC - S - 8.0), (0, -1, 0), L, (1, 0, 0), 'terminus_strip_back_top')
    _strip(m, (X0, Y0, ZC - S - 8.0), (0, 1, 0), L, (1, 0, 0), 'terminus_strip_screen_top')
    _strip(m, (X0, Y1, ZD + S + 8.0), (0, -1, 0), L, (1, 0, 0), 'terminus_strip_back_base')
    _strip(m, (X0, Y0, ZP + S + 8.0), (0, 1, 0), L, (1, 0, 0), 'terminus_strip_screen_base')
    for x, n, s in ((X0, (1, 0, 0), 'w'), (X1, (-1, 0, 0), 'e')):
        _strip(m, (x, Y0, ZC - S - 8.0), n, Y1 - Y0, (0, 1, 0), 'terminus_strip_%s_top' % s)
        _strip(m, (x, YE, ZD + S + 8.0), n, Y1 - YE, (0, 1, 0), 'terminus_strip_%s_base' % s)
        _strip(m, (x, Y0, ZP + S + 8.0), n, YE - Y0, (0, 1, 0), 'terminus_strip_%s_bed' % s)


def _ridge(m, mat, p0, p1, nrm, side, depth, half, id):
    """a raised crease: a triangular prism along p0 -> p1 (a line on a surface), `half` wide each side, `depth` out along the unit normal `nrm` (into the room), render only;
    `side` is the unit vector across the line in the surface; two faces"""
    a0 = [p0[i] - side[i] * half for i in range(3)]
    a1 = [p1[i] - side[i] * half for i in range(3)]
    b0 = [p0[i] + side[i] * half for i in range(3)]
    b1 = [p1[i] + side[i] * half for i in range(3)]
    t0 = [p0[i] + nrm[i] * depth for i in range(3)]
    t1 = [p1[i] + nrm[i] * depth for i in range(3)]
    tris, uvs = [], []
    L = math.dist(p0, p1) / WALL_TILE
    for q in ((a0, a1, t1, t0), (t0, t1, b1, b0)):
        e1 = [q[1][i] - q[0][i] for i in range(3)]
        e2 = [q[2][i] - q[0][i] for i in range(3)]
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        flip = sum(n[i] * nrm[i] for i in range(3)) < 0
        for t, u in (((q[0], q[1], q[2]), ((0, 0), (L, 0), (L, 0.02))), ((q[0], q[2], q[3]), ((0, 0), (L, 0.02), (0, 0.02)))):
            if flip:
                t, u = (t[0], t[2], t[1]), (u[0], u[2], u[1])
            tris.append([list(p) for p in t])
            uvs.append([list(c) for c in u])
    return B.mesh(m, mat, tris=tris, uvs=uvs, mode='render', id=id)


def creases(m, mat):
    """T2: the sheet joints have relief: a 3.5 unit raised crease at every sheet joint of the far wall, the back wall and the ceiling (the baker gives them a lit and a shaded
    side), where the texture draws its hairline. The texture's joints sit at x = CREASE_X0 + 128 k"""
    m.use('terminus_folds')
    W = mat['wall_a']
    xs = [x for x in (CREASE_X0 + 128.0 * k for k in range(-100, 100)) if X0 + 40.0 < x < X1 - 40.0]
    for n, x in enumerate(xs):
        _ridge(m, W, (x, Y1, ZD + 24.0), (x, Y1, ZC - 24.0), (0, -1, 0), (1, 0, 0), 2.2, 3.0, 'terminus_crease_back_%d' % n)
        _ridge(m, W, (x, Y0, ZP + 24.0), (x, Y0, ZC - 24.0), (0, 1, 0), (1, 0, 0), 2.2, 3.0, 'terminus_crease_screen_%d' % n)
        _ridge(m, W, (x, Y0 + 24.0, ZC), (x, Y1 - 24.0, ZC), (0, 0, -1), (1, 0, 0), 2.2, 3.0, 'terminus_crease_ceiling_%d' % n)


def furniture(m, mat):
    """columns of times at the station's pitch, four folded paper benches between them against the back wall"""
    m.use('terminus_furniture')
    for k, x in enumerate(COLS_X):
        B.box(m, [x - COL_W / 2, COL_Y - COL_W / 2, ZD, x + COL_W / 2, COL_Y + COL_W / 2, ZC], mat['times'],
              uv={'*': {'tile': [COL_W, 192.0]}}, id='terminus_column_%d' % (k + 1))
    for k, x in enumerate(COLS_X):                                  # T2: a plinth and a capital with a collar on each column, a pilaster of folded paper
        for z0, z1, w, nm in ((ZD, ZD + 14.0, 58.0, 'base'), (ZD + 14.0, ZD + 20.0, 53.0, 'base2'), (ZC - 20.0, ZC - 14.0, 53.0, 'cap2'), (ZC - 14.0, ZC, 60.0, 'cap')):
            B.box(m, [x - w / 2, COL_Y - w / 2, z0, x + w / 2, COL_Y + w / 2, z1], mat['wall_b'], id='terminus_column_%d_%s' % (k + 1, nm))
    for k, x in enumerate(BENCH_X):
        a, b = x - 100.0, x + 100.0
        B.box(m, [a, Y1 - 40.0, ZD, b, Y1, ZD + 10.0], mat['floor'], id='terminus_bench_%d_step' % (k + 1))      # the stepped fold profile
        B.box(m, [a + 4.0, Y1 - 34.0, ZD + 10.0, b - 4.0, Y1, ZD + 18.0], mat['floor'], id='terminus_bench_%d_seat' % (k + 1))
        B.box(m, [a + 4.0, Y1 - 10.0, ZD + 18.0, b - 4.0, Y1, ZD + 44.0], mat['wall'], id='terminus_bench_%d_back' % (k + 1))


def _spill(m, mat, c, yaw, n, step, h, depth, id):
    """a fan-fold spill on the deck: a zigzag of `n` folds `step` apart along the direction `yaw` from c, peaks `h` high, `depth` across; render only (loose paper the
    player walks through), both windings"""
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def P(a, b, z):
        return [c[0] + ca * a - sa * b, c[1] + sa * a + ca * b, ZD + z]
    tris, uvs = [], []
    for k in range(n):
        a0, a1 = k * step, (k + 1) * step
        z0, z1 = (h if k % 2 else 0.4), (0.4 if k % 2 else h)
        q = (P(a0, 0.0, z0), P(a1, 0.0, z1), P(a1, depth, z1), P(a0, depth, z0))
        for t, u in (((q[0], q[1], q[2]), ((0, 0), (0.05, 0), (0.05, 0.15))), ((q[0], q[2], q[3]), ((0, 0), (0.05, 0.15), (0, 0.15)))):
            tris.append([list(p) for p in t])
            uvs.append([list(x) for x in u])
    return B.mesh(m, mat, tris=tris, uvs=uvs, mode='render', id=id)


def spills(m, mat):
    """T2: loose fan-fold against the walls and under the benches, so the room is not an empty box: seven stacks, each its own length and turn"""
    m.use('terminus_furniture')
    rng = [(-10780.0, Y1 - 70.0, 12.0, 8, 25.0), (-10510.0, Y1 - 52.0, -8.0, 10, 8.0), (-9930.0, Y1 - 60.0, 4.0, 9, 15.0), (-9640.0, Y1 - 76.0, -14.0, 7, 5.0),
           ]
    for k, (x, y, yaw, n, h) in enumerate(rng):
        _spill(m, mat['floor_a' if k % 2 else 'floor_b'], (x, y), yaw, n, 12.0 + (k % 3) * 2.0, 7.0 + (k % 4) * 2.0, 22.0 + (k % 3) * 6.0, 'terminus_spill_%d' % (k + 1))


FIELD = 280.0                       # units a footprint field: 5 across the platform, 2 deep (terminus_prints.py)


def _clear_rects():
    """where no print is drawn: the post, the arrival slots, the columns, the benches, the leader strip at the edge"""
    r = [(MACH[0] - 52.0, MACH[1] - 56.0, MACH[0] + 52.0, MACH[1] + 56.0)]
    r.append((ARRIVAL[0] - 50.0, SLOTS[0][1] - 36.0, ARRIVAL[0] + 50.0, SLOTS[-1][1] + 36.0))
    for x in COLS_X:
        r.append((x - COL_W / 2 - 6.0, COL_Y - COL_W / 2 - 6.0, x + COL_W / 2 + 6.0, COL_Y + COL_W / 2 + 6.0))
    for x in BENCH_X:
        r.append((x - 100.0, Y1 - 44.0, x + 100.0, Y1))
    return r


def printed(m):
    """what is printed on the sheet: ten fields of clean boot-print pairs walking to the edge (T2), four fresh pairs at the arrival, the leader count 8 to 2 on the far wall"""
    m.use('terminus_print')
    fl = terminus_prints.fields(os.path.join(DERIVED, 'steps'), 5, 2, FIELD, (X0, YE + 24.0), _clear_rects())
    pairs = 0
    for png, (cx, cy), n in fl:
        B.decal(m, image=png, at=(cx, cy, ZD), normal=(0, 0, 1), size=(FIELD, FIELD), rot=180.0,
                id='terminus_steps_%d_%d' % (int((cx - X0) // FIELD), int((cy - YE) // FIELD)))
        pairs += n
    m.settings.setdefault('_t2', {})['pairs'] = pairs
    for k, (x, y) in enumerate(SLOTS):
        B.decal(m, image=_p('footprints_fresh.png'), at=(x - 20.0, y, ZD), normal=(0, 0, 1), size=(28.0, 28.0), rot=180.0,
                id='terminus_steps_fresh_%d' % (k + 1))
    # the leader count on the far wall's plinth band, as the concept has it: a numbered circle every 190 units, 8 at the east end, dotted leaders between; never a 1
    dots = leader_dots()
    for k, num in enumerate(range(8, 1, -1)):
        x = X1 - 120.0 - k * 190.0
        B.decal(m, image=_p('leader_%d.png' % num), at=(x, Y0, ZP + 54.0), normal=(0, 1, 0), size=(46.0, 46.0), id='terminus_leader_%d' % num)
        if num > 2:
            B.decal(m, image=dots, at=(x - 95.0, Y0, ZP + 54.0), normal=(0, 1, 0), size=(100.0, 8.0), id='terminus_leader_dots_%d' % num)


def printed_stock(m):
    """T3: the paper that stays: four fresh pairs at the arrival, the leader count 8 to 2 on the far wall's tile (in front of the 2 unit tile skin)"""
    m.use('terminus_print')
    for k, (x, y) in enumerate(SLOTS):
        B.decal(m, image=_p('footprints_fresh.png'), at=(x - 20.0, y, ZD), normal=(0, 0, 1), size=(28.0, 28.0), rot=180.0, id='terminus_steps_fresh_%d' % (k + 1))
    dots = leader_dots()
    for k, num in enumerate(range(8, 1, -1)):
        x = X1 - 120.0 - k * 190.0
        B.decal(m, image=_p('leader_%d.png' % num), at=(x, Y0 + 2.4, ZP + 54.0), normal=(0, 1, 0), size=(46.0, 46.0), id='terminus_leader_%d' % num)
        if num > 2:
            B.decal(m, image=dots, at=(x - 95.0, Y0 + 2.4, ZP + 54.0), normal=(0, 1, 0), size=(100.0, 8.0), id='terminus_leader_dots_%d' % num)


def leader_dots():
    """a row of round ink dots (the leader between two numbers): 100 x 8 units, 4 px a unit"""
    from PIL import Image, ImageDraw
    out = os.path.join(DERIVED, 'leader_dots.png')
    if not os.path.isfile(out):
        im = Image.new('RGBA', (400, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for k in range(14):
            r = 3.4 if k % 4 else 5.0
            cx = 14 + k * 28
            d.ellipse([cx - r, 16 - r, cx + r, 16 + r], fill=(14, 14, 16, 235))
        im.save(out)
    return out


def _hung_board(m, mat, id, c, along, w, h, rods_to=ZC):
    """a paper board hung from the ceiling on two iron rods: c its centre, `along` 'x' or 'y' (the board's long side), thickness 4"""
    x, y, z = c
    if along == 'y':
        box = [x - 2.0, y - w / 2, z - h / 2, x + 2.0, y + w / 2, z + h / 2]
        rods = [(x, y - w / 2 + 12.0), (x, y + w / 2 - 12.0)]
    else:
        box = [x - w / 2, y - 2.0, z - h / 2, x + w / 2, y + 2.0, z + h / 2]
        rods = [(x - w / 2 + 12.0, y), (x + w / 2 - 12.0, y)]
    B.box(m, box, mat['wall'], mode='render', id=id + '_board')
    for k, (rx, ry) in enumerate(rods):
        B.box(m, [rx - 0.75, ry - 0.75, z + h / 2, rx + 0.75, ry + 0.75, rods_to], mat['iron'], mode='render', id='%s_rod_%d' % (id, k + 1))
    return box


def signs_and_clock(m, mat):
    m.use('terminus_signs')
    # "047 . TERMINUS", hung across the platform near the arrival, read from both ends of the platform
    sx, sy, sz = (-10632.0, -4900.0, 165.0) if ARCH else (-10790.0, -4850.0, 250.0)              # pass 3: at -9900 it hung above the arrival view; here it is the far landmark of it
    bx = _hung_board(m, mat, 'terminus_sign_main', (sx, sy, sz), 'y', 300.0, 62.0)
    for nx, s in ((1, 'e'), (-1, 'w')):
        B.sign(m, image=_p('sign_terminus.png'), at=(sx + nx * 2.0 - nx * 3.4, sy, sz), normal=(nx, 0, 0), size=(288.0, 56.3), id='terminus_sign_main_' + s)
    # "FARE VALIDATION" hung over the machine, read along the platform
    fx, fy, fz = MACH[0], MACH[1], 200.0
    _hung_board(m, mat, 'terminus_sign_fare', (fx, fy, fz), 'y', 136.0, 38.0)
    for nx, s in ((1, 'e'), (-1, 'w')):
        B.sign(m, image=_p('sign_fare_validation.png'), at=(fx + nx * 2.0 - nx * 3.4, fy, fz), normal=(nx, 0, 0), size=(128.0, 32.0), id='terminus_sign_fare_' + s)
    # the station clock, hung between the two signs; double faced (two stock clock faces back to back). It does not run.
    cx, cy, cz = -10050.0, -4620.0, 236.0
    for yaw, s in ((90.0, 'e'), (270.0, 'w')):
        B.prop(m, 'sign_clock_04', (cx, cy, cz), yaw=yaw, scale=3.2, id='terminus_clock_' + s)
    B.light(m, (cx + 40.0, cy, cz - 6.0), color=(1.0, 0.95, 0.85), radius=120.0, intensity=2.5, group=LIGHT_GROUP, id='terminus_clock_light_e')
    B.light(m, (cx - 40.0, cy, cz - 6.0), color=(1.0, 0.95, 0.85), radius=120.0, intensity=2.5, group=LIGHT_GROUP, id='terminus_clock_light_w')
    B.box(m, [cx - 1.2, cy - 1.2, cz + 30.0, cx + 1.2, cy + 1.2, ZC], mat['iron'], mode='render', id='terminus_clock_rod')


def _lathe(m, mat, id, c, prof, seg=36, uvscale=64.0):
    """a body of revolution about the vertical axis through c = (x, y, z0): prof = [(radius, height), ...] from the bottom up, `seg` facets (render + collision, the
    pedestal is a solid you cannot walk through). UVs: around by arc length, up by height, in repeats of `uvscale` units"""
    tris, uvs = [], []
    for i in range(len(prof) - 1):
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        for k in range(seg):
            a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
            p00 = (c[0] + r0 * math.cos(a0), c[1] + r0 * math.sin(a0), c[2] + z0)
            p10 = (c[0] + r0 * math.cos(a1), c[1] + r0 * math.sin(a1), c[2] + z0)
            p01 = (c[0] + r1 * math.cos(a0), c[1] + r1 * math.sin(a0), c[2] + z1)
            p11 = (c[0] + r1 * math.cos(a1), c[1] + r1 * math.sin(a1), c[2] + z1)
            u0, u1 = a0 * max(r0, r1) / uvscale, a1 * max(r0, r1) / uvscale
            v0, v1 = z0 / uvscale, z1 / uvscale
            tris += [[p00, p10, p11], [p00, p11, p01]]
            uvs += [[[u0, v0], [u1, v0], [u1, v1]], [[u0, v0], [u1, v1], [u0, v1]]]
    # outward normals: counter clockwise seen from outside for a profile going up (a0 -> a1 is counter clockwise from above: (p00, p10, p11) faces outward)
    return B.mesh(m, mat, tris=[[list(p) for p in t] for t in tris], uvs=uvs, id=id)


def machine(m, mat):
    """the validator post (T2: a cast pedestal, turned: plinth, ogee, fluted-looking shaft, collar rings, a top plate; red oxide, the only saturated colour with the beam)
    and the stock machine on it; the use point is in front of its lens end"""
    m.use('terminus_machine')
    mx, my = MACH
    P, I = mat['post'], mat['iron']
    # plinth: a square iron foot with a bevel, then the turned body
    B.box(m, [mx - 34.0, my - 34.0, ZD, mx + 34.0, my + 34.0, ZD + 3.0], I, id='terminus_post_foot')
    B.box(m, [mx - 28.0, my - 28.0, ZD + 3.0, mx + 28.0, my + 28.0, ZD + 6.0], I, id='terminus_post_foot2')
    prof = [(24.0, 6.0), (24.0, 9.0), (20.0, 11.0), (17.0, 14.0), (14.5, 18.0), (13.0, 24.0), (12.5, 30.0), (13.0, 34.0)]            # base mouldings
    if STOCK:       # T3: a smooth cast flare (T3 panel: 'flat low-poly plastic'), 1.5 unit steps
        prof = [(24.0, 6.0), (24.0, 9.0)] + [(12.5 + 10.5 * math.exp(-(z - 9.0) / 5.0), z) for z in [9.0 + 1.5 * k for k in range(1, 17)]] + [(13.0, 34.0)]
    _lathe(m, P, 'terminus_post_base', (mx, my, ZD), prof)
    B.box(m, [mx - 22.0, my - 44.0, POST_H - 6.0, mx + 22.0, my + 44.0, POST_H], mat.get('post_top', P), id='terminus_post_top')
    B.box(m, [mx - 25.0, my - 47.0, POST_H - 7.5, mx + 25.0, my + 47.0, POST_H - 6.0], I, id='terminus_post_plate')
    _lathe(m, I, 'terminus_post_ring', (mx, my, ZD), [(15.0, 28.0), (17.0, 29.0), (17.0, 31.0), (15.0, 32.0)])
    # the wordless pictogram (a ticket into a slot, out striped), once: on the post's face toward the user
    B.decal(m, image=_p('pictogram_validate.png'), at=(mx - 13.5, my, ZD + 20.0), normal=(-1, 0, 0), size=(20.0, 20.0), id='terminus_pictogram')
    B.pap(m, USE, PAP_YAW, id='terminus_pap')


def light(m, mat):
    """flat, even, shadowless office fluorescent over the paper (ceiling tubes, all baked), and the beam: the only warm light, the room's key"""
    m.use('terminus_lights')
    # T2: visible fixtures, not 15 black sticks: a paper-white housing hung under the ceiling with an emissive diffuser, two rows down the platform (the concept's
    # row runs into perspective), each with its baked light
    k = 0
    for y in FIX_Y:
        for x in FIX_X:
            k += 1
            B.box(m, [x - 58.0, y - 13.0, ZC - 7.0, x + 58.0, y + 13.0, ZC], mat['wall_b'], mode='render', id='terminus_fix_%d_housing' % k)
            B.box(m, [x - 60.0, y - 15.0, ZC - 9.0, x + 60.0, y - 13.0, ZC - 7.0], mat['iron'], mode='render', id='terminus_fix_%d_lip_s' % k)
            B.box(m, [x - 60.0, y + 13.0, ZC - 9.0, x + 60.0, y + 15.0, ZC - 7.0], mat['iron'], mode='render', id='terminus_fix_%d_lip_n' % k)
            B.box(m, [x - 54.0, y - 11.0, ZC - 9.0, x + 54.0, y + 11.0, ZC - 7.0], 'w/iwz_lamp_cool', mode='render', id='terminus_fix_%d_diffuser' % k)
            B.light(m, (x, y, ZC - 24.0), color=(1.0, 0.96, 0.86), radius=FIX_RADIUS, intensity=FIX_INTENSITY, group=LIGHT_GROUP, id='terminus_fix_%d_light' % k)
    # the beam: from the lens to the middle of the projected picture
    tx, ty, tz = SCREEN[0], SCREEN[1], SCREEN[2]
    d = (tx - LENS[0], ty - LENS[1], tz - LENS[2])
    ln = math.sqrt(sum(v * v for v in d))
    half = math.degrees(math.atan2(SCREEN[3] / 2, ln))
    B.light(m, LENS, color=(1.0, 0.74, 0.42), radius=ln * 1.5, intensity=BEAM, group=LIGHT_GROUP, type='spot',
            dir=[round(v / ln, 4) for v in d], inner=round(half * 0.85, 1), outer=round(half * 1.3, 1), id='terminus_beam')
    machine_key(m, mat)
    # the next reel on the paper: the second platform, emissive, inside the lit rectangle
    # pass 3: the emissive route ignores the picture's alpha (its feathered border drew black), so the reel is a printed-light decal on the paper: alpha
    # blended (the paper's bars show through its dark parts and its feathered edge) and lit by the beam, as light thrown on paper is
    B.decal(m, image=screen_picture(), at=(tx, ty, tz), normal=(0, 1, 0), size=(SCREEN[3], SCREEN[4]), id='terminus_screen_picture')


def machine_key(m, mat):
    """the key: a stock track spot on an iron rod from the ceiling, its head tilted toward the body and its light aimed there (bake='bounce')"""
    d = [KEY_AIM[i] - KEY_TOP[i] for i in range(3)]
    ln = math.sqrt(sum(v * v for v in d))
    yaw = math.degrees(math.atan2(d[1], d[0]))
    tilt = math.degrees(math.atan2(math.hypot(d[0], d[1]), -d[2]))      # from straight down toward the body
    ids = B.fixture(m, 'track_spot', KEY_TOP, facing=yaw, kelvin=KEY_KELVIN, intensity=1.0, group=LIGHT_GROUP, bake='bounce',
                    id='terminus_machine_key')
    m.update(ids[0], angles=[-round(tilt, 1), round(yaw, 1), 0.0])        # nose (+x) toward the body: the head's down axis turns toward it
    m.update(ids[1], dir=[round(v / ln, 4) for v in d], intensity=KEY_INTENSITY, radius=KEY_RADIUS, inner=KEY_CONE[0], outer=KEY_CONE[1])
    B.box(m, [KEY_TOP[0] - 0.75, KEY_TOP[1] - 0.75, KEY_TOP[2], KEY_TOP[0] + 0.75, KEY_TOP[1] + 0.75, ZC], mat['iron'], mode='render',
          id='terminus_machine_key_rod')
    return ids


def ink_pictures():
    """the two ink pictures in the paper set's hand (dotmatrix.py: round ink dots): lines of overstruck dots, as a line printer prints a black bar, that
    merge into solid black bars; ragged line ends, an occasional skipped line and dropped dots let the paper through. RGB ink, alpha = coverage. 4 px a
    unit. -> {'wall': png, 'bay': png}"""
    import random
    from PIL import Image, ImageDraw
    os.makedirs(DERIVED, exist_ok=True)
    out = {'wall': os.path.join(DERIVED, 'ink_block_wall.png'), 'bay': os.path.join(DERIVED, 'ink_validator_bay.png')}
    if all(os.path.isfile(p) and os.path.getmtime(p) >= os.path.getmtime(__file__) for p in out.values()):
        return out
    PX, SS = 4, 3                                   # px a unit, supersampling
    LINE = 8.0 / 3.0                                # three print lines a green bar (a bar is 8 units)
    PITCH, R = 1.1, 1.45                            # dot pitch along a line and dot radius, in units: overstruck, the dots of neighbouring lines overlap
    #                                                 (radius 0.78 left a hair of paper between all lines: coverage 0.47, a grey hatching, not a black block)

    def block(w, h, vertical, seed):
        rnd = random.Random(seed)
        W, H = int(w * PX * SS), int(h * PX * SS)
        im = Image.new('L', (W, H), 0)
        dr = ImageDraw.Draw(im)
        along, across = (h, w) if vertical else (w, h)
        n = int(across // LINE)
        for k in range(n):
            if rnd.random() < 0.08:                 # a skipped line: a hair of paper through the bar
                continue
            a0 = rnd.uniform(0.0, 3.0) if rnd.random() < 0.3 else 0.0
            a1 = along - (rnd.uniform(0.0, along * 0.12) if rnd.random() < 0.55 else rnd.uniform(0.0, 2.0))
            c = (k + 0.5) * LINE + rnd.uniform(-0.12, 0.12)
            t = a0 + R
            while t < a1 - R:
                if rnd.random() > 0.025:            # dropped dots
                    x, y = (c, t) if vertical else (t, c)
                    x, y, r = x * PX * SS, y * PX * SS, R * PX * SS * rnd.uniform(0.9, 1.08)
                    dr.ellipse([x - r, y - r, x + r, y + r], fill=255)
                t += PITCH
        a = im.resize((int(w * PX), int(h * PX)), Image.LANCZOS)
        ink = Image.new('RGB', a.size, (10, 10, 12))
        ink.putalpha(a.point(lambda v: int(v * 0.96)))
        return ink

    block(INK_WALL[2], INK_WALL[3], False, 4701).save(out['wall'])
    block(INK_BAY[2] - INK_BAY[0], INK_BAY[3] - INK_BAY[1], True, 4702).save(out['bay'])  # floor: lines of constant x, as the floor's bars run
    return out


def ink(m):
    """the printed block on the back wall behind the machine (as term_machine sees it) and the validator bay under the post"""
    if not INK:
        return
    m.use('terminus_print')
    p = ink_pictures()
    cx, cz, w, h = INK_WALL
    B.decal(m, image=p['wall'], at=(cx, Y1, cz), normal=(0, -1, 0), size=(w, h), id='terminus_ink_wall')
    x0, y0, x1, y1 = INK_BAY
    B.decal(m, image=p['bay'], at=((x0 + x1) / 2, (y0 + y1) / 2, ZD), normal=(0, 0, 1), size=(x1 - x0, y1 - y0), id='terminus_ink_bay')


def backdrop_picture():
    """the reel picture at 45 % coverage: a print on the paper, not a second projection"""
    from PIL import Image
    import numpy as np
    out = os.path.join(DERIVED, 'backdrop_second_platform.png')
    src = screen_picture()
    if not os.path.isfile(out) or os.path.getmtime(out) < os.path.getmtime(src):
        a = np.asarray(Image.open(src).convert('RGBA')).copy()
        a[..., 3] = (a[..., 3] * 0.7).astype('uint8')
        a[..., :3] = (a[..., :3] * 0.8).astype('uint8')
        Image.fromarray(a, 'RGBA').save(out)
    return out


def backdrop(m):
    """T2: the far (west) end of the platform is not a blank wall: the second platform is printed there too, faint, as the bible's paper carries it (the reel picture, a
    smaller copy, with a dotted frame)"""
    m.use('terminus_print')
    B.decal(m, image=backdrop_picture(), at=(X0, (YE + Y1) / 2, 150.0), normal=(1, 0, 0), size=(420.0, 236.0), rot=0.0, id='terminus_backdrop_west')


def gameplay(m):
    m.use('terminus_gameplay')
    B.zone(m, 'terminus', [X0, Y0, ZP - 16.0, X1, Y1, ZC], island=True, id='terminus_zone')
    B.marker(m, 'terminus_arrival', ARRIVAL, name='terminus', yaw=ARRIVAL_YAW, area=AREA, id='terminus_arrival')


def cameras(m):
    m.use('terminus_cams')
    B.camera(m, 'term_arrival', (ARRIVAL[0], ARRIVAL[1], 64.0), ARRIVAL_YAW, pitch=4.0, id='term_arrival')
    B.camera(m, 'term_long', (X1 - 40.0, (YE + 50.0) if ARCH else (YE + 120.0), 150.0), 183.0 if ARCH else 186.0, pitch=10.0, id='term_long')
    B.camera(m, 'term_machine', (MACH[0] + 190.0, MACH[1] - 150.0, 110.0), round(math.degrees(math.atan2(150.0, -190.0)), 1), pitch=6.0, id='term_machine')
    B.camera(m, 'term_screen', (MACH[0] + 150.0, YE + 30.0, 90.0), round(math.degrees(math.atan2(Y0 - YE - 30.0, -150.0)) % 360.0, 1), pitch=-10.0,
             id='term_screen')
    B.camera(m, 'term_concept', (X1 - 110.0, YE + 215.0, 82.0), 179.0, pitch=3.0, id='term_concept')       # the concept's framing: from behind the machine down the platform, the screen wall on the left
    B.camera(m, 'term_edge', (X1 - 30.0, YE + 70.0, 60.0), 182.0, pitch=12.0, id='term_edge')


# the Terminus's own vision: the lit keys of the station without its -2.5 EV bias, fog and veil off. Written by the darkness build as a variant under the spare stock
# vision name cp_frontend (only the frontend map uses it), which modules/terminus.gsc applies to each rider on arrival and takes off on the return.
LEAN = os.environ.get('SZ_TERMINUS_LEAN', '1') != '0'
VISION_NAME, VISION_VARIANT = 'cp_frontend', 'term'
VISION_KEYS = os.environ.get('SZ_TERMINUS_VISION') or ('fogMaxOpacity=0;volumetricSpotBrightness=0;volumetricAmbientBrightness=0;veilStrength=0;'
                                                       'tonemapAdaptSpeed=0.3;tonemapAutoExposureAdjust=-3.05')    # pass 3 at -0.8: mean 0.45, bars p90 0.66 (p50 0.467 in integ18, over stock's 0.157); integ19: -2.25 stops (model p50 0.215, p5 0.047), LEVELS19.md


def _dark_args(m):
    return m.settings.setdefault('build', {}).setdefault('darkness', {}).setdefault('args', [])


def vision(m):
    """adds (or replaces) the Terminus variant and its alias in settings.build.darkness.args"""
    a = _dark_args(m)
    def put(flag, sep, item, key):
        if flag not in a:
            a.extend([flag, item])
            return
        i = a.index(flag) + 1
        parts = [p for p in a[i].split(sep) if p and not key(p)]
        a[i] = sep.join(parts + [item])
    put('--variants', '|', '%s:%s' % (VISION_VARIANT, VISION_KEYS), lambda p: p.split(':', 1)[0] == VISION_VARIANT)
    put('--alias', ',', '%s=%s' % (VISION_NAME, VISION_VARIANT), lambda p: p.split('=', 1)[0] == VISION_NAME)


def look_copy(m):
    """a copy of the document for the room's own frames only: the camera of `live shot` is no rider, so the lit vision itself takes the Terminus keys"""
    a = _dark_args(m)
    a[a.index('--lit') + 1] = VISION_KEYS
    m.name = m.name + '_look'
    if LEAN:                                  # T2: frames only need the room; B1's old Arcade layers (1,800 objects, their lights) only cost bake time
        for n in [n for n in m.order if not n.startswith('terminus_')]:
            m.remove_layer(n)


def build(m):
    """adds the Terminus section to the Studio Map m (layers terminus_*) and its vision variant; returns the layer names"""
    vision(m)
    mat = None
    m.use('terminus_materials')
    if STOCK:
        mat = (terminus_arch if ARCH else terminus_stock).materials(m, sys.modules[__name__])
        printed_stock(m)
        signs_and_clock(m, mat)
        machine(m, mat)
        gameplay(m)
        cameras(m)
        rep = (terminus_arch if ARCH else terminus_stock).build(m, sys.modules[__name__], mat)
        m.settings.setdefault('_t3', {})['report'] = rep
        return [n for n in m.order if n.startswith('terminus_')]
    mat = materials(m)
    shell(m, mat)
    folds(m, mat)
    creases(m, mat)
    furniture(m, mat)
    spills(m, mat)
    printed(m)
    backdrop(m)
    ink(m)
    signs_and_clock(m, mat)
    machine(m, mat)
    light(m, mat)
    gameplay(m)
    cameras(m)
    return [n for n in m.order if n.startswith('terminus_')]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=OUT_DOC)
    ap.add_argument('--b1', default=B1_DOC, help='the B1 document (base_lit_nopap, its layers and build settings) the section goes on')
    ap.add_argument('--look', action='store_true', help='write the look copy (the lit vision = the Terminus vision) into <out>_look as well')
    ap.add_argument('--base', default=BASE, help='the base emit (default: base_lit_nopap regenerated from this worktree)')
    a = ap.parse_args(argv)
    m = Map.load(a.b1)
    m.base = {'kind': 'emit', 'path': a.base}
    m.name, m.title = 'sz_terminus', 'Station Zero: the Terminus on the lit-first base without Pack-a-Punch (T1)'
    for n in [n for n in m.order if n.startswith('terminus_')]:
        m.remove_layer(n)
    build(m)
    from studio import fixtures as FX
    miss = FX.use_kit(m)                       # T3: the stock props' models come from other zones' dumps: name them in the kit
    if miss:
        print('MODELS NO DUMP HOLDS:', miss)
    os.makedirs(a.out, exist_ok=True)
    for f in glob.glob(os.path.join(a.b1, '*.png')):          # the B1 layers' own pictures, beside map.json
        dst = os.path.join(a.out, os.path.basename(f))
        if not os.path.isfile(dst) or os.path.getsize(dst) != os.path.getsize(f):
            shutil.copy2(f, dst)
    m.save(a.out)
    print(a.out)
    if a.look:
        lk = a.out.rstrip('\\/') + '_look'
        look_copy(m)
        os.makedirs(lk, exist_ok=True)
        for f in glob.glob(os.path.join(a.out, '*.png')):
            dst = os.path.join(lk, os.path.basename(f))
            if not os.path.isfile(dst) or os.path.getsize(dst) != os.path.getsize(f):
                shutil.copy2(f, dst)
        m.path = None
        m.save(lk)
        print(lk)


if __name__ == '__main__':
    main()
