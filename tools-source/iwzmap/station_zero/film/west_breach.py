r"""west_breach: the Breach (bible zone 15), Lodestar's 1983 excavation from the Fare Hall's west wall down into the Victorian works (worker S-W, 1 Dec 2026; W1-WEST.md).

    called by station_doc.build:  west_breach.build(m)   (west_parlour.build(m), west_vault.build(m) follow)

Box x -2048..-1216, y 3000..3400 (the zone box starts at x -2064: the Parlour's east wall holds the foot's mouth). The ramp is the stock stair construction: a foot landing 16
long at z -384, 48 treads (rise 8, run 16, 768 long: a rise of 9.6 makes the first step 19.2, over the 18 zombies climb) and a top landing 48 long at z 0, D6 in the east wall (x -1216..-1200, y 3216..3392, the Fare Hall's west wall).
Walls are cut by strata that follow absolute height: 1893 glazed brick under z -250, 1931 brick to -110, rubble fill to 40, the 1978 tile above. The ceiling is a plane 290
above the ramp (shoring frames every 96, lagging boards between), so the Capsule Post's pipe over x -1880 (z 244 up) stays above it.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
from west_common import B, P, MAT, copy_get, lathe, strata_face  # noqa: E402
import north_common as NC  # noqa: E402

K = NC.Kit('br', None)
REPORT = K.report
LAYERS = ('br_shell', 'br_joinery', 'br_dress', 'br_lights', 'br_gameplay', 'br_cams')

X0, X1, Y0, Y1 = -2048.0, -1216.0, 3000.0, 3400.0
ZB, ZT = -384.0, 0.0
FOOT = (-2048.0, -2032.0)            # foot landing (the Parlour's floor runs on to the mouth)
STAIR = (-2032.0, -1264.0)           # 48 treads
TOP = (-1264.0, -1216.0)             # top landing
STEPS, RISE, RUN = 48, 8.0, 16.0
HEAD = 290.0
D6 = (3216.0, 3392.0, 0.0, 224.0)    # east wall, y range, z range
WT = 16.0
STRATA = [(-500.0, -250.0, MAT['gbrick']), (-250.0, -110.0, MAT['brick']), (-110.0, 40.0, MAT['concrete_d']), (40.0, 400.0, MAT['tile_dmg'])]


def fz(x):
    """the ramp's floor height at x"""
    if x <= STAIR[0]:
        return ZB
    if x >= STAIR[1]:
        return ZT
    return ZB + RISE * (x - STAIR[0]) / RUN


def cz(x):
    return fz(x) + HEAD


def tz(x):
    """the top of the tread under x (the ramp is stepped; fz is its mean line)"""
    k = int(math.floor((x - STAIR[0]) / RUN))
    if k < 0:
        return ZB
    return ZB + RISE * (min(k, STEPS - 1) + 1)


HOLES = [('n', -1700.0), ('s', -1500.0), ('n', -1990.0)]          # the breach cuts: the chute spawners' mouths
HOLE_W, HOLE_H = 96.0, 120.0
# keep-out rectangles (x0, y0, x1, y1): the spawners' arrival slots, the wall buy, D6's and the foot's thresholds, the camera lanes' spawner roof duct
KEEP = [(-1760.0, Y1 - 120.0, -1640.0, Y1), (-1560.0, Y0, -1440.0, Y0 + 120.0), (-1620.0, 3150.0, -1500.0, 3250.0), (-1900.0, 3020.0, -1800.0, 3120.0),
        (-1900.0, 3280.0, -1800.0, 3380.0), (-1280.0, 3080.0, -1190.0, 3160.0), (-1510.0, Y0, -1390.0, Y0 + 70.0)]


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    B.floor(m, [X0 - 16.0, Y0, FOOT[1], Y1], ZB, MAT['concrete_d'], id='br_floor_foot')
    B.floor(m, [TOP[0], Y0, X1, Y1], ZT, MAT['concrete_d'], id='br_floor_top')
    B.stair(m, ((FOOT[1] + 0.0), (Y0 + Y1) / 2.0, ZB), 0.0, STEPS, RISE, RUN, MAT['concrete_d'], width=Y1 - Y0, name='br_ramp', layer='br_shell', id='br_ramp')
    # side walls: collision + strata faces; the east wall carries D6
    B.wall(m, [X0 - 16.0, Y0 - WT, -420.0, X1, Y0, 320.0], MAT['brick'], axis='x', mode='collision', id='br_wall_s')
    B.wall(m, [X0 - 16.0, Y1, -420.0, X1, Y1 + WT, 320.0], MAT['brick'], axis='x', mode='collision', id='br_wall_n')
    B.wall(m, [X1, Y0 - WT, -16.0, X1 + WT, Y1 + WT, 320.0], MAT['brick'], axis='y', openings=[(D6[0], D6[1], D6[2], D6[3])], id='br_wall_e')
    # the thin floor under D6's doorway (the wall's thickness) so the door's threshold has a floor
    B.floor(m, [X1, D6[0], X1 + WT, D6[1]], ZT, MAT['concrete_d'], id='br_floor_d6')
    K.layer(m, 'shell')
    # strata faces, the room side of each wall (x from the Parlour mouth to the east wall)
    xs = X0
    for plane, facing, side in ((Y0 + 0.5, +1, 's'), (Y1 - 0.5, -1, 'n')):
        op = [(h[1] - HOLE_W / 2.0, h[1] + HOLE_W / 2.0, tz(h[1] + HOLE_W / 2.0), tz(h[1] + HOLE_W / 2.0) + HOLE_H) for h in HOLES if h[0] == side]
        for lo, hi, mat in STRATA:
            lo, hi = max(lo, ZB), min(hi, 330.0)
            if hi - lo > 0.5:
                o = [(q[0], q[1], max(q[2], lo), min(q[3], hi)) for q in op if q[2] < hi and q[3] > lo]
                K.soup.add(mat, P.wall_face('x', plane, xs, X1, lo, hi, facing, openings=o))
    east = P.wall_face('y', X1 + 0.5, Y0, Y1, ZT, 300.0, -1, openings=[D6])
    K.soup.add(MAT['brick'], east)
    # a ragged mouth in the old wall: the Parlour's side builds its own arch; here the foot's west end is closed above the arch by the Parlour's wall
    # ceiling: collision steps (a clip box over each 64), render a sloped plane
    x = X0
    k = 0
    while x < X1:
        xa, xb = x, min(x + 64.0, X1)
        top = cz(xb) if xa >= STAIR[0] - 1.0 else cz(xa)
        K.clip(m, [xa, Y0, top, xb, Y1, top + 24.0], id='br_ceil_%d' % k, layer='br_joinery')
        x += 64.0
        k += 1
    tris = []
    xs = [X0, STAIR[0]] + [STAIR[0] + 64.0 * i for i in range(1, 12)] + [STAIR[1], X1]          # strips of 64: a sloped triangle that spans a camera's height reads as a blocker to the clearance tool
    for xa, xb in zip(xs, xs[1:]):
        tris += [[t[0], t[2], t[1]] for t in P.quad((xa, Y0, cz(xa)), (xb, Y0, cz(xb)), (xb, Y1, cz(xb)), (xa, Y1, cz(xa)))]
    K.soup.add(MAT['corr'], tris)
    # the boards of the lagging: pale strips between the frames (render only)


# ------------------------------------------------------------------------------------------------ shoring, hoarding, vault ring
def shoring(m):
    K.layer(m, 'dress')
    n = 0
    for i in range(0, 8):
        x = -1904.0 + 96.0 * i
        z0a, z0b = fz(x), fz(x)
        ctop = cz(x)
        for y in (Y0 + 6.0, Y1 - 18.0):                      # posts, 12 across, hugging the walls
            K.rbox([x - 7.0, y, z0a, x + 7.0, y + 12.0, ctop], MAT['planks'], c=0.8)
        K.rbox([x - 8.0, Y0, ctop - 12.0, x + 8.0, Y1, ctop], MAT['planks'], c=0.8)        # the cap beam
        K.rbox([x - 5.0, Y0 + 12.0, ctop - 36.0, x + 5.0, Y0 + 20.0, ctop - 12.0], MAT['planks'], c=0.6)       # corner brace
        K.rbox([x - 5.0, Y1 - 20.0, ctop - 36.0, x + 5.0, Y1 - 12.0, ctop - 12.0], MAT['planks'], c=0.6)
        # wedges between post and wall, a hazard band on the post at eye height
        for y in (Y0 + 6.0, Y1 - 18.0):
            K.rbox([x - 7.2, y - 0.1, z0a + 40.0, x + 7.2, y + 12.1, z0a + 52.0], MAT['hazard'], c=0.4)
        n += 1
    REPORT['frames'] = n


def hoarding(m):
    """D6's plywood hoarding on the top landing: two sheeted wings either side of the doorway, a header with the sign, Lodestar's chevrons"""
    K.layer(m, 'joinery')
    xf = X1 - 1.0
    y_lo, y_hi = D6[0], D6[1]
    B.replace(m, box=[-1300.0, y_lo, -20.0, -1100.0, y_hi, 230.0], what=['props'], layer='br_joinery', id='br_clear_d6_mouth')
    for ya, yb in ((Y0 + 2.0, y_lo - 8.0), (y_hi + 8.0, Y1 - 2.0)):
        n = max(1, int((yb - ya) / 48.0))
        w = (yb - ya) / n
        for i in range(n):
            K.rbox([xf - 3.0, ya + i * w + 0.6, 0.0, xf, ya + (i + 1) * w - 0.6, 232.0], MAT['wood2'], c=0.3)
        K.rbox([xf - 5.0, ya, 228.0, xf, yb, 240.0], MAT['planks'], c=0.5)
        K.rbox([xf - 5.0, ya, 40.0, xf, yb, 46.0], MAT['planks'], c=0.5)
        K.rbox([xf - 3.2, ya, 150.0, xf, yb, 170.0], MAT['hazardy'], c=0.2)
    for yy in (y_lo - 14.0, y_hi + 2.0):                      # the doorway's heavy posts
        K.rbox([xf - 8.0, yy, 0.0, xf, yy + 12.0, 236.0], MAT['steel2'], c=0.8)
    K.rbox([xf - 8.0, y_lo - 14.0, 224.0, xf, y_hi + 14.0, 240.0], MAT['steel2'], c=0.8)
    B.sign(m, text=copy_get('br_hoarding', 'LODESTAR' + chr(10) + 'AUTHORISED ONLY'), at=(xf - 3.4, (y_lo + y_hi) / 2.0, 200.0 if False else 232.0), normal=(-1.0, 0.0, 0.0), size=(120.0, 20.0), font='impact',
           color=[0.1, 0.1, 0.1], background=[0.95, 0.8, 0.1], layer='br_joinery', id='br_sign_hoarding')
    B.sign(m, text=copy_get('br_hoarding', 'LODESTAR' + chr(10) + 'AUTHORISED ONLY'), at=(xf - 3.4, Y0 + 70.0, 118.0), normal=(-1.0, 0.0, 0.0), size=(80.0, 40.0), font='impact',
           color=[0.1, 0.1, 0.1], background=[0.95, 0.8, 0.1], layer='br_joinery', id='br_sign_hoarding_s')
    B.sign(m, text=copy_get('br_danger', 'DANGER: UNSHORED VOID'), at=(xf - 3.4, Y1 - 70.0, 118.0), normal=(-1.0, 0.0, 0.0), size=(112.0, 30.0), font='bahnschrift',
           color=[0.95, 0.94, 0.88], background=[0.6, 0.05, 0.05], layer='br_joinery', id='br_sign_danger')
    # the brick vault ring round the doorway on the Fare Hall's side is the hall's; here a brick arch seat inside the opening's reveal
    for yy in (y_lo - 4.0, y_hi):
        K.rbox([X1, yy, 0.0, X1 + WT, yy + 4.0, 228.0], MAT['brick'], c=0.3)
    K.rbox([X1, y_lo - 4.0, 224.0, X1 + WT, y_hi + 4.0, 232.0], MAT['brick'], c=0.3)


def strand_desk(m):
    """Dr. Strand's field desk on the foot landing (z -384): desk, chair, lamp lit, notes, core boxes; the trays on the top landing"""
    K.layer(m, 'joinery')
    z = ZB
    DX, DY = -2120.0, 2960.0
    K.place(m, 'lab_desk_02', DX, DY, yaw=90.0, z=z, id='br_desk_strand', clip=True)
    K.place(m, 'p7_cai_chair_wood', DX - 34.0, DY, yaw=0.0, z=z, id='br_chair_strand', layer='br_dress')
    K.place(m, 'hjk_clipboard_wpaper', DX + 6.0, DY - 14.0, yaw=20.0, z=z + 35.0, id='br_desk_clip', layer='br_dress')
    K.place(m, 'base_book_group_01a', DX + 4.0, DY + 16.0, yaw=0.0, z=z + 35.0, id='br_desk_books', layer='br_dress')
    B.sign(m, text=copy_get('br_strand_desk', 'DR. STRAND - FIELD SURVEY 1983'), at=(DX, DY, z + 36.0), normal=(0.0, 0.0, 1.0), size=(26.0, 5.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.12, 0.12, 0.14], layer='br_joinery', id='br_strand_card')
    # a wall map of the strata: the three depths painted on the north wall beside the desk
    for k, (key, dflt, zz) in enumerate((('br_depth_a', '-6.4M (1978)', 60.0), ('br_depth_b', '-11.2M (1931)', 124.0), ('br_depth_c', '-18.0M (1893)', 188.0))):
        B.sign(m, text=copy_get(key, dflt), at=(-2076.0, 3395.0, ZB + zz), normal=(0.0, -1.0, 0.0), size=(48.0, 9.0), font='bahnschrift', color=[0.1, 0.1, 0.1], background=[0.9, 0.85, 0.5],
               layer='br_joinery', id='br_depth_%d' % k)
    
    # core sample trays on a steel rack at the top landing's south wall (z 0)
    for k, xx in enumerate((-1296.0, -1264.0, -1232.0)):
        pass
    rx0, rx1, ry = -1258.0, -1222.0, Y0 + 2.0
    K.rbox([rx0, ry, 0.0, rx1, ry + 24.0, 3.0], MAT['steel2'], c=0.3)
    for zz in (22.0, 50.0, 78.0):
        K.rbox([rx0, ry, zz, rx1, ry + 24.0, zz + 2.0], MAT['steel2'], c=0.2)
    for xx in (rx0, rx1 - 2.0):
        K.rbox([xx, ry, 0.0, xx + 2.0, ry + 24.0, 96.0], MAT['steel2'], c=0.2)
    for k, zz in enumerate((24.0, 52.0, 80.0)):
        for j in range(2):
            xc = rx0 + 9.0 + 18.0 * j
            K.rbox([xc - 7.0, ry + 3.0, zz, xc + 7.0, ry + 21.0, zz + 5.0], MAT['wood2'], c=0.4)
            for q in range(4):
                K.soup.add(MAT['concrete_d'] if (k + j + q) % 2 else MAT['brick'], lathe(xc - 6.0 + q * 4.0, ry + 12.0, zz + 5.0, [(1.8, 0.0), (1.8, 14.0)], sides=8, axis='y'))
    K.clip(m, [rx0, ry, 0.0, rx1, ry + 24.0, 96.0], id='br_rack_clip', layer='br_joinery')
    B.sign(m, text=copy_get('br_core_tray', 'BOREHOLE 07 - DEPTH 18M'), at=((rx0 + rx1) / 2.0, ry + 25.0, 100.0), normal=(0.0, 1.0, 0.0), size=(60.0, 8.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.9, 0.88, 0.8], layer='br_joinery', id='br_core_label')
    B.sign(m, text=copy_get('br_notice', 'LODESTAR SITE - BREACH RAMP'), at=(-1700.0, Y0 + 0.8, fz(-1700.0) + 118.0), normal=(0.0, 1.0, 0.0), size=(70.0, 40.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.93, 0.9, 0.78], layer='br_joinery', id='br_notice_board')


def put(m, model, x, y, yaw=0.0, id=None, dz=0.0, scale=1.0):
    """a stock prop on the ramp: on the tread under its low edge (it sinks into the higher tread, never floats); nothing inside a keep-out rectangle (spawners, the buy, thresholds)"""
    p = NC.PARTS.get(model)
    if p is None:
        REPORT.setdefault('unknown_models', []).append(model)
        return None
    if any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in KEEP):
        REPORT.setdefault('skipped_in_keepout', []).append(model)
        return None
    hx = max(abs(p['mins'][0]), abs(p['maxs'][0])) * scale
    z = tz(x - hx * 0.7) + dz
    oid = K.place(m, model, x, y, yaw=yaw, z=z, scale=scale, id=id or K.nid('br_prop'), layer='br_dress')
    if oid:
        m.update(oid, light_origin=[x, y, z + 26.0])          # a low prop beside a wall sampled the dark of the step under it: black blots
    return oid


def slope_box(c, hl, hw, hh, mat):
    """a box lying along the ramp's slope (render): centre c = (x, y, z), half length along the slope, half width, half thickness"""
    a = math.atan2(RISE, RUN)
    u = (math.cos(a), 0.0, math.sin(a))
    w = (-math.sin(a), 0.0, math.cos(a))
    W.obox(K.soup, mat, c, u, (0.0, 1.0, 0.0), w, hl, hw, hh)


def stairdress(m):
    """the flight as architecture: iron nosing on every tread (a yellow one at the head of each 12), a baluster rail on each wall with a bronze handrail, newel posts at each break"""
    K.layer(m, 'dress')
    ya, yb = Y0 + 24.0, Y1 - 24.0
    for k in range(STEPS):
        xk = STAIR[0] + RUN * k
        top = ZB + RISE * (k + 1)
        mat = MAT['hazardy'] if k % 12 == 11 else MAT['ironp']
        K.soup.add(mat, P.box(xk - 0.6, ya - 14.0, top - 0.2, xk + 3.6, yb + 14.0, top + 0.5))
    ang = math.atan2(RISE, RUN)
    sx0, sx1 = STAIR[0], STAIR[1]
    length = (sx1 - sx0) / math.cos(ang)
    xm = (sx0 + sx1) / 2.0
    gaps = {Y0 + 30.0: (-1580.0, -1390.0), Y1 - 30.0: (-1770.0, -1630.0)}          # the rail stops at the buy and at the breach cuts (torn ends)
    for y in (Y0 + 30.0, Y1 - 30.0):
        g0, g1 = gaps[y]
        for a0, a1 in ((sx0, g0), (g1, sx1)):
            xmid = (a0 + a1) / 2.0
            ln = (a1 - a0) / math.cos(ang)
            zl = ZB + RISE + 36.0 + 0.5 * (xmid - sx0)
            slope_box((xmid, y, zl), ln / 2.0, 1.6, 1.6, MAT['hazardy'])
            slope_box((xmid, y, zl - 20.0), ln / 2.0, 1.1, 1.1, MAT['steel2'])
            for k in range(0, STEPS, 2):
                xk = STAIR[0] + RUN * k + 8.0
                if a0 + 4.0 < xk < a1 - 4.0:
                    top = ZB + RISE * (k + 1)
                    K.rbox([xk - 1.0, y - 1.0, top, xk + 1.0, y + 1.0, top + 38.0], MAT['steel2'], c=0.3)
    for j in range(5):                                           # tube posts, a heavy post at each break
        xp = STAIR[0] + 192.0 * j - 5.0
        z0 = tz(xp)
        for y in (Y0 + 30.0, Y1 - 30.0):
            if gaps[y][0] < xp < gaps[y][1]:
                continue
            K.rbox([xp - 3.0, y - 3.0, z0, xp + 3.0, y + 3.0, z0 + 52.0], MAT['steel2'], c=0.8)


def ceiling_dress(m):
    """the lagging's purlins (two timbers along the slope), a ventilation trunk, cables swagged between the frames"""
    K.layer(m, 'dress')
    ang = math.atan2(RISE, RUN)
    sx0, sx1 = STAIR[0], STAIR[1]
    length = (sx1 - sx0) / math.cos(ang)
    xm = (sx0 + sx1) / 2.0
    for y in (Y0 + 135.0, Y1 - 135.0):
        slope_box((xm, y, ZB + HEAD + 0.5 * (xm - sx0) - 7.0), length / 2.0, 6.0, 7.0, MAT['planks'])
    slope_box((xm, 3285.0, ZB + HEAD + 0.5 * (xm - sx0) - 5.0), length / 2.0, 12.0, 5.0, MAT['steel'])
    for i in range(7):
        xa = -1904.0 + 96.0 * i
        for y, sag in ((Y0 + 60.0, 26.0), (Y1 - 60.0, 20.0)):
            n = 6
            for q in range(n):
                t0, t1 = q / float(n), (q + 1) / float(n)
                xs0, xs1 = xa + 96.0 * t0, xa + 96.0 * t1
                za = cz(xs0) - 14.0 - 4.0 * sag * t0 * (1.0 - t0)
                zb = cz(xs1) - 14.0 - 4.0 * sag * t1 * (1.0 - t1)
                dx, dz = xs1 - xs0, zb - za
                ln = math.hypot(dx, dz)
                W.obox(K.soup, MAT['black'], ((xs0 + xs1) / 2.0, y, (za + zb) / 2.0), (dx / ln, 0.0, dz / ln), (0.0, 1.0, 0.0), (-dz / ln, 0.0, dx / ln), ln / 2.0, 0.9, 0.9)


def holes(m):
    """the breach itself: the two cuts the chute spawners come out of, a rough recess in the old wall, broken lips, timber jambs and lintel, a spoil slope on the treads below"""
    K.layer(m, 'dress')
    R = NC.rng(1931)
    for side, xc in HOLES:
        x0, x1 = xc - HOLE_W / 2.0, xc + HOLE_W / 2.0
        zb = tz(x1)
        zt = zb + HOLE_H
        yw = Y1 if side == 'n' else Y0
        ya, yb = (yw, yw + 14.0) if side == 'n' else (yw - 14.0, yw)
        K.rbox([x0 - 5.0, ya, zb - 4.0, x1 + 5.0, yb, zt + 5.0], MAT['black'], c=0.2)
        for xa, xb in ((x0 - 5.0, x0), (x1, x1 + 5.0)):
            K.rbox([xa, ya, zb - 4.0, xb, yb, zt + 5.0], MAT['concrete_d'], c=0.3)
        for i in range(26):
            t = R.random()
            edge = R.choice('lrtb')
            if edge in 'lr':
                cx = x0 - 4.0 if edge == 'l' else x1 + 4.0
                cz_ = zb + t * HOLE_H
            else:
                cx = x0 + t * HOLE_W
                cz_ = zt + 3.0 if edge == 't' else zb - 2.0
            w, h, d = R.uniform(5.0, 13.0), R.uniform(4.0, 11.0), R.uniform(2.5, 6.0)
            yy = (yw - d) if side == 'n' else yw
            K.rbox([cx - w / 2.0, yy, cz_ - h / 2.0, cx + w / 2.0, yy + d, cz_ + h / 2.0], MAT['brick'] if i % 3 else MAT['concrete_d'], c=0.5)
        d0 = (yw - 16.0, yw - 3.0) if side == 'n' else (yw + 3.0, yw + 16.0)
        K.rbox([x0 - 14.0, d0[0], zt + 6.0, x1 + 14.0, d0[1], zt + 20.0], MAT['planks'], c=0.8)
        K.rbox([x0 - 14.0, d0[0], zb - 4.0, x0 - 2.0, d0[1], zt + 6.0], MAT['planks'], c=0.8)
        K.rbox([x1 + 2.0, d0[0], zb - 4.0, x1 + 14.0, d0[1], zt + 6.0], MAT['planks'], c=0.8)
        K.rbox([x0 + 8.0, d0[0] + 3.0, zt - 12.0, x1 - 8.0, d0[1] - 3.0, zt - 6.0], MAT['planks'], c=0.6)
        for k in range(int((x1 - x0 + 56.0) / RUN) + 1):
            xk = (x0 - 28.0) + RUN * k
            t = abs((xk + 8.0) - xc) / (HOLE_W / 2.0 + 28.0)
            h = max(0.0, 26.0 * (1.0 - t)) + R.uniform(0.0, 6.0)
            if h < 3.0:
                continue
            dep = 30.0 + 40.0 * (1.0 - t) + R.uniform(0.0, 14.0)
            top = tz(xk)
            yy = (yw - dep, yw) if side == 'n' else (yw, yw + dep)
            K.rbox([xk, yy[0], top, xk + RUN, yy[1], top + h], MAT['concrete_d'] if k % 2 else MAT['brick'], c=1.2)
        rub = ('debris_concrete_rubble_sm_11', 'com_asphalt_rubble_debris_01')
        for i in range(8):
            xx = xc + R.uniform(-60.0, 60.0)
            yy = (Y1 - R.uniform(8.0, 70.0)) if side == 'n' else (Y0 + R.uniform(8.0, 70.0))
            pass
        rubble_boxes(xc, (yw - 40.0) if side == 'n' else (yw + 40.0), 26, R, 52.0, 18.0)


def sawhorse(x, y, yaw=0.0):
    """a timber sawhorse barrier (render): two A frames, a rail, a painted board"""
    z = tz(x - 6.0)
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def at(u, v):
        return x + u * c - v * sn, y + u * sn + v * c
    for v in (-30.0, 30.0):
        for u in (-6.0, 6.0):
            px, py = at(u, v)
            K.rbox([px - 1.5, py - 1.5, z, px + 1.5, py + 1.5, z + 32.0], MAT['planks'], c=0.4)
    for zz, mt in ((31.0, MAT['planks']), (20.0, MAT['hazardy'])):
        if abs(c) > 0.5:
            K.rbox([x - 1.5, y - 36.0, z + zz, x + 1.5, y + 36.0, z + zz + (5.0 if zz > 25.0 else 7.0)], mt, c=0.3)
        else:
            K.rbox([x - 36.0, y - 1.5, z + zz, x + 36.0, y + 1.5, z + zz + (5.0 if zz > 25.0 else 7.0)], mt, c=0.3)


def rubble_boxes(x, y, n, R, spread=26.0, big=14.0):
    """loose broken stone as bevelled boxes in the lit stock surfaces (the stock rubble and dirt-pile models bake black), each on the tread under it"""
    for i in range(n):
        xx = x + R.uniform(-spread, spread)
        yy = y + R.uniform(-spread * 0.7, spread * 0.7)
        w, d, h = R.uniform(5.0, big), R.uniform(5.0, big), R.uniform(3.0, big * 0.7)
        z0 = tz(xx - w / 2.0)
        K.rbox([xx - w / 2.0, yy - d / 2.0, z0, xx + w / 2.0, yy + d / 2.0, z0 + h], (MAT['brick'], MAT['concrete_d'], MAT['curb'])[i % 3], c=min(1.2, h / 3.0))


def dressing(m):
    K.layer(m, 'dress')
    R = NC.rng(1983)
    for k in range(9):
        x = R.uniform(FOOT[1] + 30.0, -1380.0)
        side = Y0 + R.uniform(36.0, 70.0) if k % 2 else Y1 - R.uniform(40.0, 74.0)
        if not any(r[0] <= x <= r[2] and r[1] <= side <= r[3] for r in KEEP):
            rubble_boxes(x, side, 9, R, 24.0)
    S, N = Y0 + 60.0, Y1 - 60.0
    put(m, 'p7_crate_wood_01_short', -2000.0, S + 8.0, 10.0)
    put(m, 'p7_crate_wood_01_short', -2000.0, S + 8.0, 35.0, dz=31.0)
    put(m, 'com_barrel_black_dirt_havok', -1960.0, N + 2.0, 0.0)
    put(m, 'com_barrel_tan_rust', -1935.0, N + 6.0, 0.0)
    put(m, 'crr_industrial_cart_sm', -1950.0, S - 20.0, 0.0)
    put(m, 'p7_crate_wood_01_short', -1642.0, S + 4.0, 20.0)
    put(m, 'com_barrel_tan_rust', -1790.0, N + 8.0, 0.0)
    put(m, 'com_barrel_white_rust', -1330.0, S + 8.0, 0.0)
    put(m, 'cable_spool_pmars_01', -1775.0, S + 6.0, 0.0)
    put(m, 'com_pallet_stack', -1740.0, S + 4.0, 0.0)
    put(m, 'ch_crate64x64', -1670.0, S + 14.0, 8.0)
    put(m, 'com_barrel_fire', -1600.0, N + 6.0, 0.0)
    put(m, 'barricade_construction_sign_old_iw6', -1560.0, N + 14.0, 250.0)
    put(m, 'ammo_crate_01_dust', -1620.0, S + 4.0, 90.0)
    put(m, 'com_janitor_bucket_mop_iw6', -1605.0, S + 8.0, 0.0)
    put(m, 'com_wooden_pallet', -1400.0, N + 8.0, 0.0)
    put(m, 'p7_crate_wood_01_short', -1360.0, N + 2.0, 30.0)
    put(m, 'construction_hardhat', -1480.0, 3290.0, 60.0)
    put(m, 'construction_hardhat', -1935.0, 3125.0, 140.0)
    sawhorse(-1620.0, 3085.0)
    K.place(m, 'cp_disco_street_barricade_light', -2090.0, 3020.0, yaw=0.0, z=ZB, id='br_barricade_foot', clip=True)
    K.rbox([-2005.5, 3199.3, ZB + 168.0, -2004.5, 3200.7, cz(-2005.0) - 1.0], MAT['black'], c=0.1)
    K.place(m, 'ctl_light_spotlight_generator_on', -2030.0, 3290.0, yaw=90.0, z=ZB, id='br_foot_flood', layer='br_dress')
    K.place(m, 'traffic_cone_sml_01', -2040.0, 3060.0, z=ZB, id='br_cone_a', layer='br_dress')
    K.place(m, 'traffic_cone_sml_01', -1900.0, 3040.0, z=tz(-1900.0), id='br_cone_b', layer='br_dress')
    K.place(m, 'ctl_light_spotlight_generator_on', -1290.0, 3036.0, yaw=270.0, z=ZT, id='br_floodlight', clip=True)
    K.place(m, 'zom_machinery_generator_portable_01', -1262.0, 3060.0, yaw=270.0, z=ZT, id='br_genset', clip=True)
    for i in range(10):
        x = -1930.0 + 66.0 * i
        K.rbox([x - 33.0, Y1 - 3.0, tz(x) + 138.0 + 0.5 * 33.0, x + 33.0, Y1 - 1.0, tz(x) + 144.0 + 0.5 * 33.0], MAT['black'], c=0.3)
    put(m, 'electrical_fuse_box_cables_dangle', -1500.0, Y1 - 6.0, 270.0, dz=150.0)


def lights(m):
    K.layer(m, 'lights')
    for i in range(0, 8):
        x = -1904.0 + 96.0 * i
        y = (Y0 + Y1) / 2.0 + (-110.0 if i % 2 else 110.0)
        zl = tz(x) + 175.0
        K.rbox([x - 0.7, y - 0.7, zl, x + 0.7, y + 0.7, cz(x) - 1.0], MAT['black'], c=0.2)
        B.fixture(m, 'bare_bulb', (x, y, zl + 8.0), 0.0, kelvin=2300 + 160 * i, intensity=2.1, radius=1.05, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_bulb_%d' % i)
    for j, (x, side) in enumerate(((-1850.0, 'n'), (-1660.0, 's'), (-1470.0, 'n'), (-1300.0, 's'))):
        y = Y1 - 2.0 if side == 'n' else Y0 + 2.0
        B.fixture(m, 'bulkhead', (x, y, tz(x) + 120.0), 270.0 if side == 'n' else 90.0, kelvin=3000, intensity=1.0, radius=1.0, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_bulkhead_%d' % j)
    B.fixture(m, 'bare_bulb', (-2005.0, 3200.0, ZB + 168.0), 0.0, kelvin=2300, intensity=3.6, radius=1.2, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_bulb_foot')
    for q, (bx, by) in enumerate(((-2010.0, 3330.0), (-2010.0, 3075.0))):
        B.fixture(m, 'bare_bulb', (bx, by, ZB + 150.0), 0.0, kelvin=2500, intensity=3.0, radius=1.0, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_bulb_foot_%d' % q)
        K.rbox([bx - 0.7, by - 0.7, ZB + 150.0, bx + 0.7, by + 0.7, cz(bx) - 1.0], MAT['black'], c=0.1)
    B.fixture(m, 'lantern', (-2025.0, 3260.0, ZB), 0.0, kelvin=2400, intensity=1.2, radius=0.9, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_lantern_foot')
    B.fixture(m, 'lantern', (-1930.0, Y1 - 56.0, tz(-1930.0)), 0.0, kelvin=2400, intensity=1.0, radius=0.9, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_lantern_a')
    B.fixture(m, 'caged_bar', (-1264.0, 3200.0, cz(-1264.0)), 0.0, kelvin=4800, intensity=1.1, radius=1.2, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_bar_top')
    B.fixture(m, 'desk_lamp', (-2120.0, 2960.0, ZB + 35.0), 0.0, kelvin=2700, intensity=1.0, radius=0.9, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_lamp_strand')
    B.fixture(m, 'beacon_wall', (-1240.0, Y0 + 1.0, 130.0), 90.0, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_beacon_top')


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'breach', [X0 - 16.0, Y0, ZB - 16.0, X1, Y1, 304.0], layer='br_gameplay', id='zone_breach')
    # D6: Lodestar's hoarding door (the base's id; the base door is removed with stair_b and rebuilt here at 1250)
    B.door(m, 'd_stair_b_hall', [X1, D6[0], 0.0, X1 + WT, D6[1], D6[3]], 1250, zones=['ticket_hall', 'breach'], layer='br_gameplay', id='door_D6')
    B.wallbuy(m, (-1450.0, Y0 + 6.0, fz(-1450.0)), 'carbine', 750, 90.0, layer='br_gameplay', id='br_buy_carbine')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('rifle'), at=(-1450.0, Y0 + 0.8, fz(-1450.0) + 66.0), normal=(0.0, 1.0, 0.0), size=(80.0, 40.0), layer='br_gameplay', id='br_chalk_carbine')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    sp = [('br_spawn_chute_n', (-1700.0, Y1 - 54.0, fz(-1700.0)), 270.0, 'wall'), ('br_spawn_cut_s', (-1500.0, Y0 + 54.0, fz(-1500.0)), 90.0, 'wall'),
          ('br_spawn_roof', (-1560.0, 3200.0, fz(-1560.0) + 140.0), 270.0, 'ceiling'), ('br_spawn_foot_s', (-1850.0, 3070.0, fz(-1850.0)), 90.0, 'ground'),
          ('br_spawn_foot_n', (-1850.0, 3330.0, fz(-1850.0)), 270.0, 'ground'), ('br_spawn_top_s', (-1236.0, 3120.0, ZT), 90.0, 'ground')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='br_gameplay', id=idn)
    # the roof spawner (integ check: it dropped 277 from the ramp's ceiling, too far for a believable ceiling drop): the body comes out of a steel duct that hangs from the ceiling down to 140 above the treads (render only; the mouth is the spawner's origin)
    xr, yr = -1560.0, 3200.0
    cr = cz(xr)
    slope_box((xr, yr, cr - 1.0), 32.0, 32.0, 0.6, MAT['black'])          # the hatch's dark: a hole broken through the lagging
    for dx, dy, hl, hw in ((0.0, -35.0, 38.0, 3.0), (0.0, 35.0, 38.0, 3.0), (-35.0, 0.0, 3.0, 38.0), (35.0, 0.0, 3.0, 38.0)):
        slope_box((xr + dx, yr + dy, cr + 0.5 * dx - 5.0), hl, hw, 4.0, MAT['planks'])
    for q in range(4):                                       # snapped boards hanging into the stair
        bx = xr - 22.0 + 15.0 * q
        K.rbox([bx, yr - 20.0 + 11.0 * (q % 3), cr - 44.0 + 4.0 * q + 0.5 * (bx - xr), bx + 3.0, yr - 15.0 + 11.0 * (q % 3), cr - 4.0 + 0.5 * (bx - xr)], MAT['planks'], c=0.4)
    for k in range(7):                                      # the fall's spoil on the treads below
        xk = xr - 56.0 + RUN * k
        t = abs(xk + 8.0 - xr) / 60.0
        h = max(3.0, 22.0 * (1.0 - t))
        K.rbox([xk, yr - 40.0 + 6.0 * (k % 2), tz(xk), xk + RUN, yr + 40.0 - 6.0 * (k % 3), tz(xk) + h], MAT['concrete_d'] if k % 2 else MAT['brick'], c=1.2)
    REPORT['spawners'] = [s[0] for s in sp]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('west_breach_top', (-1250.0, 3310.0, 62.0), 192.0, 9.0), ('west_breach_foot', (-2040.0, 3200.0, ZB + 62.0), 0.0, -5.0),
            ('west_breach_mid', (-1800.0, 3090.0, tz(-1800.0) + 60.0), 62.0, 2.0), ('west_breach_hoarding', (-1560.0, 3170.0, fz(-1560.0) + 62.0), 5.0, 2.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    shoring(m)
    stairdress(m)
    ceiling_dress(m)
    holes(m)
    hoarding(m)
    strand_desk(m)
    import vayle_pages as VP
    REPORT['vayle_page_3'] = VP.place(m, 3, 'br_joinery', B)           # pinned by Strand on the glazed brick at the stair foot
    dressing(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='br_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
