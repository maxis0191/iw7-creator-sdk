r"""exch_stair: the Staff Stair and Dock (bible zone 18), the service stair from the Transit Police Post down to the Lodestar Exchange (worker S-X, 2 Dec 2026; X1-EXCHANGE.md).

    called by station_doc.build after east_hall.build:  exch_stair.build(m)   (exch_hall.build(m) follows it)

Box x 2200..3000, y 3700..4000, from the Post's floor (z 0) down to the Exchange's (z -320). Plan (x east, y north):
    landing  x 2184..2232  y 3770..3930  the opening in the Post's east wall (D17 of the north section, `north_post.D17_OPEN`), floor z 0
    flight   x 2232..2872  y 3794..3906  the stock stair construction: 40 treads, rise 8, run 16 (640 long for 320 of fall), 112 wide, going down eastward
    apron    x 2872..2984  y 3700..4000  the loading dock apron at z -320: the roller shutter to the freight yard in the south wall, a dock plate, bumpers, pallets and
                                         the time clock with its card rack on the end of the north mass; the cage door D17 (1500) in the east wall x 2984..3000, y 3790..3910
Solid masses north and south of the flight (clips, y 3684..3792 and 3908..4016) hide the Capsule Post's tube lane (SIGNALS>HALL: y 3940, z -73, rising at x 2436 to z 275). A sloped
soffit (render) follows the flight, 200 above the treads at the top, 288 at the foot, where the apron's flat ceiling (z -32) takes it on.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
from west_common import B, P, lathe, obox  # noqa: E402
from exch_common import MAT  # noqa: E402
import north_common as NC  # noqa: E402
import hall_body as HB  # noqa: E402
import exch_common as XC  # noqa: E402
from exch_common import copy_get  # noqa: E402

import json  # noqa: E402
for _f in ('shop_parts.json', 'plat_density_parts.json', 'barn_parts.json'):          # more stock bounds (the Sump's list): a bucket, a boot
    _p = os.path.join(HERE, _f)
    if os.path.isfile(_p):
        for _k, _v in json.load(open(_p, encoding='utf-8')).items():
            if isinstance(_v, dict) and 'mins' in _v:
                NC.PARTS.setdefault(_k, _v)

K = NC.Kit('ss', None)
REPORT = K.report
LAYERS = ('ss_shell', 'ss_joinery', 'ss_dress', 'ss_lights', 'ss_gameplay', 'ss_cams')

F = -320.0
XPOST = 2184.0           # the Post's east wall, inner face of the Post
XW = 2200.0              # inner west face of the stair hall (the Post wall is x 2184..2200)
XT = 2232.0              # the first riser's top edge: the flight runs x 2232..2872 going down eastward
XF = 2872.0              # the foot of the flight
XE = 2984.0              # the apron's east face (the Exchange's west wall is x 2984..3000)
YS, YN = 3700.0, 4000.0
YC = 3850.0              # the flight's centre line (D17 of the Post: y 3770..3930, the Exchange door: y 3790..3910)
HW = 56.0                # half width of the flight: 112
STEPS = 40
D17_EX = (3790.0, 3910.0, F, F + 224.0)       # the cage door in the east wall (y range, z range)
CEIL_APRON = -32.0
MAT = dict(MAT)
MAT.update({'stair': 'w/concrete_wall_12_lined_dirty', 'band': 'w/dt_tile_ceramic_blue_01'})     # SS1: the stock trim-sheet stair had no UVs (black blocks, a grille on the riser); the lined concrete projects by world size


def floor_z(x):
    """the tread height at x on the flight (x 2232..2872): 0 at the top, -320 at the foot"""
    return -(min(max(x, XT), XF) - XT) / 2.0


def soffit_z(x):
    """the sloped ceiling over the flight: 200 at x 2216, -32 at x 2856, flat beyond"""
    if x <= 2216.0:
        return 200.0
    if x >= 2856.0:
        return CEIL_APRON
    return 200.0 - 232.0 * (x - 2216.0) / 640.0


def _face_slope(soup, mat, plane_y, facing, x0, x1, back_y):
    """a vertical face of the flight's wall at y = plane_y, between the tread line (16 below it) and the soffit, in 64 long trapezoids; facing +1 looks to +y"""
    xs = [x0 + (x1 - x0) * i / max(1, int(round((x1 - x0) / 64.0))) for i in range(int(round((x1 - x0) / 64.0)) + 1)]
    tris = []
    for xa, xb in zip(xs, xs[1:]):
        a, b = (xa, plane_y, floor_z(xa) - 16.0), (xb, plane_y, floor_z(xb) - 16.0)
        c, d = (xb, plane_y, soffit_z(xb)), (xa, plane_y, soffit_z(xa))
        tris += [[a, b, c], [a, c, d]]
    soup.add(mat, P._outward(tris, [(x0 + x1) / 2.0, back_y, (F + 100.0)]) if True else tris)


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    # floors: the landing (z 0, the opening's width), the apron (z -320), the door's sill; the flight is B.stair
    B.floor(m, [XPOST, 3770.0, XT, 3930.0], 0.0, MAT['concrete_d'], id='ss_landing')
    B.floor(m, [XF, YS, XE, YN], F, MAT['concrete_d'], id='ss_apron')
    B.floor(m, [XE, D17_EX[0], XE + 16.0, D17_EX[1]], F, MAT['concrete_d'], id='ss_sill')
    B.stair(m, (XF, YC, F), 180.0, STEPS, 8.0, 16.0, MAT['stair'], width=2 * HW, name='ss_flight', layer='ss_shell', id='ss_flight')
    # the apron's ceiling (flat, z -32) with collision; the flight's lid is a clip above the soffit
    B.ceiling(m, [2856.0, YS, XE, YN], CEIL_APRON, MAT['concrete'], id='ss_apron_ceiling')
    K.clip(m, [XW, 3770.0, 200.0, 2872.0, 3930.0, 232.0], id='ss_lid', layer='ss_shell')
    # solid masses either side of the flight (collision only): the hall's walls and the chase of the tube lane
    K.clip(m, [XW, YS - 16.0, F - 16.0, XT, 3770.0, 232.0], id='ss_mass_s1', layer='ss_shell')
    K.clip(m, [XW, 3930.0, F - 16.0, XT, YN + 16.0, 232.0], id='ss_mass_n1', layer='ss_shell')
    K.clip(m, [XT, YS - 16.0, F - 16.0, XF, YC - HW - 2.0, 232.0], id='ss_mass_s2', layer='ss_shell')
    K.clip(m, [XT, YC + HW + 2.0, F - 16.0, XF, YN + 16.0, 232.0], id='ss_mass_n2', layer='ss_shell')
    # apron walls: south, north, the Exchange's west wall (with the cage door's opening); the west end is the mass's end
    B.wall(m, [XF, YS - 16.0, F - 16.0, XE + 16.0, YS, CEIL_APRON + 8.0], MAT['concrete_d'], axis='x', mode='collision', id='ss_wall_s')
    B.wall(m, [XF, YN, F - 16.0, XE + 16.0, YN + 16.0, CEIL_APRON + 8.0], MAT['concrete_d'], axis='x', mode='collision', id='ss_wall_n')
    B.wall(m, [XE, YS, F - 16.0, XE + 16.0, YN, CEIL_APRON + 8.0], MAT['concrete_d'], axis='y', mode='collision', openings=[(D17_EX[0], D17_EX[1], D17_EX[2], D17_EX[3])], id='ss_wall_e')
    # render faces (SS1, 3 Dec 2026): a staff stair of an old Paris metro. Stock stone plinth, glazed white bevelled tile to 1.6 m with a blue band, painted plaster above, a painted soffit with iron ribs.
    S = K.soup
    for plane, sg, back in ((YC - HW, 1.0, YC - HW - 40.0), (YC + HW, -1.0, YC + HW + 40.0)):
        for lo, hi, mat in WALL_BANDS:
            _strip(S, mat, plane, XT, XF, lo, hi, back)
    # the treads' iron nosings (render only, 1 unit proud of the tread): the stock stair draws bare steps
    for k in range(STEPS):
        xf = XF - 16.0 * k
        zt = F + 8.0 * (k + 1)
        K.rbox([xf - 3.2, YC - HW, zt - 0.1, xf + 0.3, YC + HW, zt + 0.9], MAT['girder'], c=0.2)
    # the soffit: painted plaster with iron ribs every 128, from the landing to the apron's ceiling
    xs = [XW + i * 64.0 for i in range(0, 11)] + [2856.0]
    tris = []
    for xa, xb in zip(xs, xs[1:]):
        za, zb = soffit_z(xa), soffit_z(xb)
        q = [(xa, YC - HW, za), (xb, YC - HW, zb), (xb, YC + HW, zb), (xa, YC + HW, za)]
        tris += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]
    S.add(MAT['white'], tris)
    sa_ = math.atan2(soffit_z(2300.0) - soffit_z(2200.0), 100.0)
    for x in range(2260, 2860, 128):
        z = soffit_z(float(x))
        obox(S, MAT['girder'], (float(x), YC, z - 3.0), (math.cos(sa_), 0.0, math.sin(sa_)), (0.0, 1.0, 0.0), (-math.sin(sa_), 0.0, math.cos(sa_)), 3.5, HW, 3.0)
    # the landing's end faces: the hall's west jog (x 2232 between y 3770..3794 and 3906..3930), the walls beside the landing at y 3770 and 3930 (stone plinth, tile, band, plaster)
    for lo, hi, mat in FLAT_BANDS:
        zl, zh = lo, (hi if hi is not None else 200.0)
        S.add(mat, P.wall_face('x', 3770.5, XW, XT, zl, zh, +1))
        S.add(mat, P.wall_face('x', 3929.5, XW, XT, zl, zh, -1))
        S.add(mat, P.wall_face('y', XT + 0.5, 3770.0, YC - HW, zl - 2.0 if lo == 0.0 else zl, zh, -1))
        S.add(mat, P.wall_face('y', XT + 0.5, YC + HW, 3930.0, zl - 2.0 if lo == 0.0 else zl, zh, -1))
    # the apron: south and north walls, the east wall (the Exchange's west wall) with the door's opening, the north mass's end face (the clock wall)
    bands = [(F, F + 8.0, MAT['curb']), (F + 8.0, F + 62.0, MAT['tile']), (F + 62.0, F + 68.0, MAT['band']), (F + 68.0, CEIL_APRON, MAT['beige'])]
    W.strata_face(S, 'x', YS + 0.5, XF, XE, F, CEIL_APRON, +1, bands)
    W.strata_face(S, 'x', YN - 0.5, XF, XE, F, CEIL_APRON, -1, bands)
    for lo, hi, mat in bands:
        S.add(mat, P.wall_face('y', XE - 0.5, YS, YN, lo, hi, -1, openings=[(D17_EX[0], D17_EX[1], D17_EX[2], D17_EX[3])]))
        S.add(mat, P.wall_face('y', XF + 0.5, YS, YC - HW, lo, hi, +1))
        S.add(mat, P.wall_face('y', XF + 0.5, YC + HW, YN, lo, hi, +1))
    # floor markings: yellow lane edges of the apron, the walking lane to the cage door
    for yy in (3786.0, 3914.0):
        K.rbox([XF, yy - 1.5, F, XE, yy + 1.5, F + 0.5], MAT['yellow'], c=0.1)
    # a hazard plate at the flight's foot
    K.rbox([XF - 2.0, YC - HW, F, XF + 2.0, YC + HW, F + 1.0], MAT['hazard'], c=0.2)


def _strip(soup, mat, plane_y, x0, x1, lo_off, hi_off, back_y):
    """a strip of the flight's wall at y = plane_y from lo_off to hi_off above the riser line (hi_off None = up to the soffit), clipped to the soffit"""
    xs = [x0 + (x1 - x0) * i / 10.0 for i in range(11)]
    xs = sorted(set(xs + ([2856.0] if x0 < 2856.0 < x1 else [])))
    tris = []
    for xa, xb in zip(xs, xs[1:]):
        def zt(x):
            z = soffit_z(x)
            return z if hi_off is None else min(z, floor_z(x) + hi_off)
        a, b = (xa, plane_y, floor_z(xa) + lo_off), (xb, plane_y, floor_z(xb) + lo_off)
        c, d = (xb, plane_y, zt(xb)), (xa, plane_y, zt(xa))
        if zt(xa) - a[2] < 0.4 and zt(xb) - b[2] < 0.4:
            continue
        tris += [[a, b, c], [a, c, d]]
    if tris:
        soup.add(mat, P._outward(tris, [(x0 + x1) / 2.0, back_y, F + 100.0]))


WALL_BANDS = [(-16.0, 8.0, MAT['curb']), (8.0, 62.0, MAT['tile']), (62.0, 68.0, MAT['band']), (68.0, None, MAT['beige'])]
FLAT_BANDS = [(0.0, 8.0, MAT['curb']), (8.0, 62.0, MAT['tile']), (62.0, 68.0, MAT['band']), (68.0, None, MAT['beige'])]


def put(m, model, x, y, z, yaw=0.0, scale=1.0, angles=None, clip=None, tag=None, layer='ss_dress'):
    """a stock model, the middle of its footprint on (x, y), its lowest point on z (the Sump's put); a footprint that touches a keep-out is refused and reported"""
    p = NC.PARTS.get(model)
    if not p:
        REPORT.setdefault('unknown_models', []).append(model)
        return None
    mn, mx = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(a * c - b * s_, a * s_ + b * c) for a in (mn[0], mx[0]) for b in (mn[1], mx[1])]
    dx0, dx1, dy0, dy1 = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts), max(q[1] for q in pts)
    ox, oy = x - (dx0 + dx1) / 2.0, y - (dy0 + dy1) / 2.0
    bx0, by0, bx1, by1 = ox + dx0, oy + dy0, ox + dx1, oy + dy1
    if clip:
        for nm, (kx0, ky0, kx1, ky1) in KEEP.items():
            if bx0 < kx1 and bx1 > kx0 and by0 < ky1 and by1 > ky0:
                REPORT.setdefault('skipped', []).append((model, round(x), round(y), nm))
                return None
    cl = None
    if clip:
        h = clip if isinstance(clip, (int, float)) and clip is not True else min(mx[2] - mn[2], 72.0)
        cl = [round(dx0, 1), round(dy0, 1), round(mn[2], 1), round(dx1, 1), round(dy1, 1), round(mn[2] + h, 1)]
    REPORT.setdefault('placed', []).append(tag or model)
    return B.prop(m, model, (round(ox, 2), round(oy, 2), round(z - mn[2], 2)), yaw=yaw, scale=scale, angles=angles, clip=cl, layer=layer, id=tag or K.nid('ss_f_' + model[:16]))


def tread_top(x):
    """the top of the tread under x (x 2232..2872): the stepped surface, 8 above the riser base at its front edge"""
    k = min(STEPS - 1, max(0, int((XF - x) // 16.0)))
    return F + 8.0 * (k + 1)


# keep-outs (x0, y0, x1, y1): spawners (radius 40), D17's threshold, the walking lane of the apron, the flight's walking width; a SOLID prop (clip) may touch none of them
KEEP = {'sp_dock': (2884.0, 3796.0, 2964.0, 3876.0), 'sp_shutter': (2898.0, YS + 40.0, 2978.0, YS + 120.0), 'sp_chase': (2910.0, YN - 94.0, 2990.0, YN - 14.0),
        'door': (XE - 40.0, 3786.0, XE + 16.0, 3914.0), 'flight': (XT, YC - HW, XF, YC + HW), 'landing': (XPOST, 3770.0, XT, 3930.0)}



# ------------------------------------------------------------------------------------------------ the flight's dressing
def flight(m):
    K.layer(m, 'joinery')
    S = K.soup
    # iron handrails on wall brackets, parallel to the slope: a round-ish iron bar 42 above the riser line, 6 off the wall, a bracket (backplate and arm) every 64
    sl = math.atan2(-320.0, 640.0)
    ux, uz = math.cos(sl), math.sin(sl)
    L = 640.0
    for plane, sg in ((YC - HW, 1.0), (YC + HW, -1.0)):
        yr = plane + sg * 6.0
        obox(S, MAT['girder'], (XT + L / 2.0, yr, floor_z(XT + L / 2.0) + 42.0), (ux, 0.0, uz), (0.0, 1.0, 0.0), (-uz, 0.0, ux), L / 2.0 / math.cos(sl), 1.3, 1.3)
        for x in range(int(XT) + 32, int(XF) - 16, 64):
            zr = floor_z(x) + 42.0
            K.rbox([x - 1.5, min(plane, plane + sg * 6.0), zr - 3.0, x + 1.5, max(plane, plane + sg * 6.0), zr - 0.8], MAT['girder'], c=0.1)        # the arm
            K.rbox([x - 2.2, min(plane, plane + sg * 0.8), zr - 5.0, x + 2.2, max(plane, plane + sg * 0.8), zr + 3.0], MAT['girder'], c=0.1)       # the backplate
    # signs: cream enamel plates (the first draft's dark plates read as black holes)
    B.sign(m, text=copy_get('st_top', 'HRT POST - STAFF STAIR'), at=(XT + 14.0, YC + HW, 96.0), normal=(0.0, -1.0, 0.0), size=(72.0, 10.0), font='bahnschrift', color=[0.1, 0.1, 0.12],
           background=[0.93, 0.92, 0.86], layer='ss_joinery', id='ss_sign_top')
    B.sign(m, text=copy_get('st_rail', 'LOADING DOCK BELOW'), at=(2480.0, YC - HW, floor_z(2480.0) + 84.0), normal=(0.0, 1.0, 0.0), size=(64.0, 9.0), font='impact', color=[0.1, 0.1, 0.12],
           background=[0.93, 0.92, 0.86], layer='ss_joinery', id='ss_sign_rail')
    for x, t in ((2276.0, 'LVL 0'), (2800.0, 'LVL -2')):
        B.sign(m, text=t, at=(x, YC + HW, floor_z(x) + 88.0), normal=(0.0, -1.0, 0.0), size=(26.0, 8.0), font='impact', color=[0.1, 0.1, 0.12], background=[0.93, 0.92, 0.86], layer='ss_joinery',
               id='ss_lvl_%d' % x)
    # ceiling: two conduits and a cable tray along the south and north soffit, a clip every 64
    for off, mat, wall in ((8.0, 'steel2', 0), (17.0, 'black', 0), (-12.0, 'steel', 1)):
        for x in range(int(XT), int(XF) - 64, 64):
            za, zb = soffit_z(x), soffit_z(x + 64.0)
            yy = (YC - HW + off) if wall == 0 else (YC + HW + off)
            hz = 1.7 if wall == 0 else 1.0
            ang = math.atan2(zb - za, 64.0)
            obox(S, MAT[mat], (x + 32.0, yy, (za + zb) / 2.0 - 10.0), (math.cos(ang), 0.0, math.sin(ang)), (0.0, 1.0, 0.0), (-math.sin(ang), 0.0, math.cos(ang)), 32.5, 1.7 if wall == 0 else 7.0, hz)
    for x in range(int(XT) + 16, int(XF) - 64, 64):
        K.rbox([x, YC - HW + 4.0, soffit_z(x) - 12.0, x + 2.0, YC - HW + 20.0, soffit_z(x) - 8.0], MAT['steel2'], c=0.2)
    # the fuse cabinets: a stock sorting-machine fuse set on the south wall and a control box on the north wall (above the tile band)
    put(m, 'fac_sort_machine_fuse_box_set_01', 2410.0, YC - HW, floor_z(2410.0) + 52.0, yaw=0.0, scale=0.9, tag='ss_fuse_s')
    put(m, 'electrical_control_box_03', 2720.0, YC + HW - 7.0, floor_z(2720.0) + 60.0, yaw=270.0, scale=1.0, tag='ss_ctl_n')
    put(m, 'electrical_control_box_01', 2330.0, YC + HW - 7.0, floor_z(2330.0) + 66.0, yaw=270.0, scale=0.9, tag='ss_ctl_n2')
    # the staff notice board with pinned notices (north wall), a fire-bucket rack on a sloped shelf (south wall)
    bx = 2610.0
    put(m, 'ch_corkboard_metaltrim_4x8', bx, YC + HW - 0.5, floor_z(bx) + 98.0, yaw=0.0, scale=0.9, tag='ss_board')
    R = NC.rng(33)
    for k in range(5):
        px = bx - 30.0 + k * 14.0 + R.uniform(-2, 2)
        K.rbox([px, YC + HW - 2.2, floor_z(bx) + 104.0 + R.uniform(-2, 8), px + 8.0, YC + HW - 1.9, floor_z(bx) + 118.0 + R.uniform(-2, 6)], MAT['cream'] if k != 2 else MAT['yellow'], c=0.05)
    ra = math.atan2(-0.5, 1.0)
    rx = 2570.0
    obox(S, MAT['redp'], (rx, YC - HW + 5.0, floor_z(rx) + 74.0), (math.cos(ra), 0.0, math.sin(ra)), (0.0, 1.0, 0.0), (-math.sin(ra), 0.0, math.cos(ra)), 28.0, 5.0, 1.2)
    K.rbox([rx - 30.0, YC - HW, floor_z(rx) + 74.0, rx - 28.0, YC - HW + 8.0, floor_z(rx) + 96.0], MAT['redp'], c=0.1)
    for k, bx_ in enumerate((rx - 18.0, rx, rx + 18.0)):
        put(m, 'zmb_bucket_01_rusty', bx_, YC - HW + 6.0, floor_z(bx_) + 75.0, tag='ss_bucket_%d' % k)


# ------------------------------------------------------------------------------------------------ the dock apron
def dock(m):
    K.layer(m, 'joinery')
    # the roller shutter in the south wall (a freight-yard door, down): a steel box frame, corrugated curtain, a hood, hazard posts, bumpers, a plate
    sx0, sx1 = 2900.0, 2976.0
    sy = YS
    K.rbox([sx0 - 6.0, sy, F, sx0, sy + 7.0, F + 132.0], MAT['hazard'], c=0.5)
    K.rbox([sx1, sy, F, sx1 + 6.0, sy + 7.0, F + 132.0], MAT['hazard'], c=0.5)
    K.rbox([sx0 - 6.0, sy, F + 132.0, sx1 + 6.0, sy + 12.0, F + 150.0], MAT['steel2'], c=0.8)
    K.rbox([sx0, sy + 0.5, F, sx1, sy + 3.0, F + 132.0], MAT['corr'], c=0.3)
    for k in range(1, 13):
        K.rbox([sx0, sy + 3.0, F + 10.0 * k, sx1, sy + 3.8, F + 10.0 * k + 1.2], MAT['steel'], c=0.1)
    K.rbox([sx0 + 28.0, sy + 3.0, F + 2.0, sx0 + 48.0, sy + 6.0, F + 8.0], MAT['black'], c=0.4)           # the bottom bar's handle
    K.clip(m, [sx0 - 6.0, sy, F, sx1 + 6.0, sy + 8.0, F + 150.0], id='ss_shutter_clip', layer='ss_joinery')
    B.sign(m, text=copy_get('st_dock_bay', 'BAY 02 - FREIGHT'), at=((sx0 + sx1) / 2.0, sy + 12.4, F + 146.0), normal=(0.0, 1.0, 0.0), size=(72.0, 9.0), font='impact', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='ss_joinery', id='ss_sign_bay')
    B.sign(m, text=copy_get('st_dock_notice', 'LOCK SHUTTER AFTER 2300\nLOG ALL LOADS WITH HRT'), at=(sx1 + 30.0, sy, F + 100.0), normal=(0.0, 1.0, 0.0), size=(34.0, 18.0), font='bahnschrift',
           color=[0.1, 0.1, 0.1], background=[0.95, 0.94, 0.88], layer='ss_joinery', id='ss_sign_dock_notice')
    for dx in (sx0 + 4.0, sx1 - 20.0):
        K.rbox([dx, sy + 0.5, F + 6.0, dx + 16.0, sy + 8.0, F + 34.0], MAT['rubber'], c=0.8)                # dock bumpers
    # the dock plate: a steel apron in front of the shutter with hazard edges and a chevron band
    K.rbox([sx0 - 4.0, sy + 8.0, F, sx1 + 4.0, sy + 64.0, F + 2.4], MAT['steel'], c=0.4)
    K.rbox([sx0 - 4.0, sy + 62.0, F, sx1 + 4.0, sy + 66.0, F + 2.8], MAT['hazard'], c=0.3)
    # bollards of Lodestar yellow at the shutter's corners and the lane's end
    for bx, by in ((sx0 - 24.0, sy + 20.0), (sx1 + 20.0, sy + 20.0), (XE - 20.0, 3778.0), (XE - 20.0, 3922.0)):
        K.soup.add(MAT['yellow'], lathe(bx, by, F, [(5.0, 0.0), (5.0, 34.0), (5.8, 36.0), (0.5, 38.0)], sides=10, axis='z'))
        K.rbox([bx - 1.4, by - 1.4, F + 34.0, bx + 1.4, by + 1.4, F + 35.0], MAT['hazard'], c=0.1)
        K.clip(m, [bx - 5.0, by - 5.0, F, bx + 5.0, by + 5.0, F + 36.0], id=K.nid('ss_bollard_clip'), layer='ss_joinery')
    # the cage door D17 (the Exchange's west wall): a steel frame round the opening on the apron side, hazard chevrons on the jambs, the notice. The door itself is the stock blocker.
    y0, y1, z0, z1 = D17_EX
    for yy in (y0 - 8.0, y1):
        K.rbox([XE - 5.0, yy, F, XE - 0.5, yy + 8.0, z1 + 8.0], MAT['hazard'], c=0.6)
    K.rbox([XE - 5.0, y0 - 8.0, z1, XE - 0.5, y1 + 8.0, z1 + 8.0], MAT['steel2'], c=0.6)
    B.sign(m, text=copy_get('st_d17_cage', 'DOOR D-17 - EXCHANGE\nBUZZ SUPERVISOR TO ENTER'), at=(XE - 5.4, (y0 + y1) / 2.0, z1 + 24.0), normal=(-1.0, 0.0, 0.0), size=(96.0, 22.0), font='bahnschrift',
           color=[0.1, 0.1, 0.1], background=[0.95, 0.78, 0.1], layer='ss_joinery', id='ss_sign_cage')
    # the intercom: a grille and a buzzer on the north jamb's wall
    K.rbox([XE - 4.0, y1 + 12.0, F + 48.0, XE - 0.6, y1 + 26.0, F + 70.0], MAT['steel2'], c=0.3)
    K.rbox([XE - 4.4, y1 + 15.0, F + 60.0, XE - 4.0, y1 + 23.0, F + 66.0], MAT['black'], c=0.1)
    K.soup.add(MAT['redp'], lathe(XE - 4.4, y1 + 19.0, F + 53.0, [(2.4, 0.0), (2.4, -1.4)], sides=10, axis='x'))
    # floor stencil
    B.decal(m, text=copy_get('st_floor', 'KEEP APRON CLEAR'), at=(2928.0, 3830.0, F + 0.4), normal=(0.0, 0.0, 1.0), size=(110.0, 18.0), font='impact', color=[0.95, 0.78, 0.1], rot=90.0,
            layer='ss_dress', id='ss_floor_stencil')
    # the clock wall: the time clock and the card rack on the end face of the north mass (x 2872, facing east), a bench under
    cx = XF + 0.5
    K.rbox([cx, 3922.0, F + 46.0, cx + 2.0, 3996.0, F + 130.0], MAT['wood'], c=0.5)                       # the board
    K.rbox([cx + 2.0, 3922.0, F + 46.0, cx + 4.0, 3996.0, F + 49.0], MAT['steel2'], c=0.3)
    K.rbox([cx + 2.0, 3922.0, F + 127.0, cx + 4.0, 3996.0, F + 130.0], MAT['steel2'], c=0.3)
    # the rack: three columns of slots (day, swing, night), eight cards each, some missing; the card edges are cream, a slot is a dark gap
    R = NC.rng(1984)
    for col in range(3):
        yc = 3934.0 + col * 24.0
        K.rbox([cx + 2.0, yc - 8.0, F + 52.0, cx + 9.0, yc + 8.0, F + 100.0], MAT['steel2'], c=0.3)
        for k in range(8):
            if R.random() < 0.28:
                continue
            zz = F + 55.0 + k * 5.6
            K.rbox([cx + 6.0, yc - 6.5, zz, cx + 10.5, yc + 6.5, zz + 3.6], MAT['cream'], c=0.1)
    K.rbox([cx + 4.0, 3911.0, F + 56.0, cx + 20.0, 3921.0, F + 92.0], MAT['girder'], c=1.0)
    K.soup.add(MAT['white'], lathe(cx + 20.1, 3916.0, F + 80.0, [(5.6, 0.0), (5.6, 0.8)], sides=20, axis='x'))
    K.soup.add(MAT['brass'], lathe(cx + 19.9, 3916.0, F + 80.0, [(6.6, 0.0), (6.6, 0.4)], sides=20, axis='x'))
    K.rbox([cx + 20.0, 3914.0, F + 79.4, cx + 20.5, 3916.0, F + 85.0], MAT['black'], c=0.05)               # the hands
    K.rbox([cx + 20.0, 3912.0, F + 62.0, cx + 21.5, 3920.0, F + 68.0], MAT['black'], c=0.2)                # the card slot
    K.rbox([cx + 17.0, 3921.0, F + 58.0, cx + 20.0, 3923.0, F + 74.0], MAT['redp'], c=0.2)                 # the lever
    K.clip(m, [cx, 3911.0, F, cx + 22.0, 3921.0, F + 94.0], id='ss_clock_clip', layer='ss_joinery')


def dressing(m):
    K.layer(m, 'dress')
    R = NC.rng(1984 + 2)
    K.place(m, 'com_pallet_stack', 2862.0, 3750.0, yaw=0.0, z=F, id='ss_pallet_a', clip=True)
    # the spool and the barrel stand west of the north wall grille's pocket (x 2900..2984): in front of the grille they closed it (the chase spawner was a navigation island, integ check)
    K.place(m, 'cable_spool_pmars_01', 2840.0, 3968.0, yaw=0.0, z=F, id='ss_spool', clip=True)
    K.place(m, 'equipment_moving_dolly_01', 2972.0, 3735.0, yaw=100.0, z=F, id='ss_dolly', clip=True)
    K.place(m, 'com_barrel_tan_rust', 2790.0, 3980.0, yaw=0.0, z=F, id='ss_barrel_a', clip=True)
    K.place(m, 'fac_trash_bin', 2888.0, 3772.0, yaw=0.0, z=F, id='ss_bin', clip=True)
    K.place(m, 'hjk_clipboard_wpaper', 2862.0, 3750.0, yaw=30.0, z=F + 33.0, id='ss_clipboard', layer='ss_dress')
    # the flight, render only (no collision, nothing solid on the treads): staff fled down here. A cap, a boot, a clipboard, a dropped lantern with its light, scuffs
    put(m, 'construction_hardhat', 2528.0, YC + 14.0, tread_top(2528.0), yaw=40.0, scale=1.2, tag='ss_cap')
    put(m, 'boots_civ_miner_01_static', 2432.0, YC - 20.0, tread_top(2432.0), yaw=-30.0, scale=1.0, tag='ss_boot')
    put(m, 'hjk_clipboard_wpaper', 2696.0, YC + 8.0, tread_top(2696.0), yaw=65.0, tag='ss_card')
    put(m, 'zmb_bucket_01', 2760.0, YC + 38.0, tread_top(2760.0) + 7.0, angles=[0.0, 20.0, 90.0], tag='ss_bucket_spilt')
    B.fixture(m, 'lantern', (2300.0, YC - HW + 12.0, tread_top(2300.0)), 0.0, group='flicker', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_lantern_dropped', intensity=0.8, radius=0.7)
    for k, (x, dy, rot) in enumerate(((2268.0, -6.0, 10.0), (2380.0, 12.0, 70.0), (2490.0, -22.0, 120.0), (2574.0, 14.0, 20.0), (2664.0, -10.0, 150.0), (2744.0, 26.0, 60.0), (2820.0, -14.0, 100.0))):
        B.decal(m, material='w/dirt_water_stain_01', at=(XF - 16.0 * int((XF - x) // 16.0) - 8.0, YC + dy, tread_top(x) + 0.4), normal=(0.0, 0.0, 1.0), size=(10.0, 12.0), rot=rot, id='ss_scuff_%d' % k)
    # the dock: a toppled chair near the south wall, a wedge jammed under the cage door
    put(m, 'p7_cai_chair_wood', 2935.0, 3752.0, F + 11.0, angles=[0.0, 40.0, 90.0], tag='ss_chair_toppled')
    wedge = NC.prism_xz(3846.0, 3866.0, [(XE - 19.0, F), (XE - 1.0, F), (XE - 1.0, F + 3.2), (XE - 18.6, F + 0.3)])
    K.soup.add(MAT['wood'], wedge)


# ------------------------------------------------------------------------------------------------ lights
def lights(m):
    K.layer(m, 'lights')
    # caged bulkhead lamps on the walls (cool and warm pools down the flight, darker between): south wall, north wall, south wall; one on the landing
    for k, (x, wall, kel) in enumerate(((2330.0, 0, 2700), (2490.0, 1, 4300), (2800.0, 0, 2800))):
        y = YC - HW if wall == 0 else YC + HW
        B.fixture(m, 'bulkhead', (x, y, floor_z(x) + 120.0), 90.0 if wall == 0 else 270.0, kelvin=kel, intensity=1.1, radius=0.9, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights',
                  id='ss_bulkhead_%d' % k)
    B.fixture(m, 'bulkhead', (2216.0, 3770.5, 120.0), 90.0, kelvin=3000, intensity=0.7, radius=0.8, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_bulkhead_landing')
    B.fixture(m, 'caged_bar', (2880.0, 3740.0, CEIL_APRON), 0.0, kelvin=3300, intensity=1.0, radius=1.2, group='power', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_cage_a')
    B.fixture(m, 'caged_bar', (2930.0, 3760.0, CEIL_APRON), 90.0, kelvin=3300, intensity=0.9, radius=1.1, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_cage_b')
    B.fixture(m, 'bulkhead', (XE - 0.5, 3770.0, F + 150.0), 180.0, kelvin=3000, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_bulk_door')
    B.fixture(m, 'beacon_wall', (2938.0, YS + 1.0, F + 168.0), 90.0, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_beacon_shutter')


# ------------------------------------------------------------------------------------------------ gameplay
def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'staff_stair', [XW, YS - 16.0, F - 16.0, XE + 16.0, YN + 16.0, 224.0], layer='ss_gameplay', id='zone_staff_stair')
    B.link(m, 'police_post', 'staff_stair', layer='ss_gameplay', id='link_post_staff_stair')
    B.door(m, 'd_stair_exchange', [XE, D17_EX[0], D17_EX[2], XE + 16.0, D17_EX[1], D17_EX[3]], 1500, zones=['staff_stair', 'exchange'], layer='ss_gameplay', id='door_D17')
    sp = [('ss_spawn_dock', (2924.0, 3836.0, F), 90.0, 'ground'), ('ss_spawn_shutter', (2938.0, YS + 80.0, F), 90.0, 'wall'),
          ('ss_spawn_chase', (2950.0, YN - 54.0, F), 270.0, 'wall'), ('ss_spawn_soffit', (2700.0, YC, soffit_z(2700.0)), 270.0, 'ceiling')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='ss_gameplay', id=idn)
    K.rbox([2922.0, YN - 1.4, F + 4.0, 2978.0, YN - 0.3, F + 50.0], MAT['black'], c=0.3)                  # the grille the north wall spawner comes out of
    REPORT['spawners'] = [s[0] for s in sp]
    REPORT['door'] = {'D17': {'price': 1500, 'zones': ['staff_stair', 'exchange'], 'box': [XE, D17_EX[0], D17_EX[2], XE + 16.0, D17_EX[1], D17_EX[3]]}}


def cameras(m):
    K.layer(m, 'cams')
    cams = [('ex_stair_top', (2204.0, 3850.0, 62.0), 0.0, 14.0), ('ex_stair_foot', (2900.0, 3850.0, F + 62.0), 180.0, 6.0), ('ex_dock', (2890.0, 3730.0, F + 62.0), 30.0, 4.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    flight(m)
    dock(m)
    dressing(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='ss_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
