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
    # render faces. Bare concrete, a painted dado (dark green gloss to 96 above the treads, Lodestar's yellow stencil band over it), the soffit and the apron
    S = K.soup
    for plane, sg, back in ((YC - HW, 1.0, YC - HW - 40.0), (YC + HW, -1.0, YC + HW + 40.0)):
        _face_slope(S, MAT['concrete_d'], plane, sg, XT, XF, back)
        # dado band: a bevel box along the wall at 0..96 above the tread, in 64 long pieces
        for x in range(int(XT), int(XF), 64):
            za, zb = floor_z(x), floor_z(x + 64.0)
            tri = []
            q = [(x, plane - sg * 0.6, za), (x + 64.0, plane - sg * 0.6, zb), (x + 64.0, plane - sg * 0.6, zb + 52.0), (x, plane - sg * 0.6, za + 52.0)]
            tri += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            S.add(MAT['dado'], P._outward(tri, (x + 32.0, plane - sg * 40.0, za - 20.0)))
            q2 = [(x, plane - sg * 0.6, za + 52.0), (x + 64.0, plane - sg * 0.6, zb + 52.0), (x + 64.0, plane - sg * 0.6, zb + 60.0), (x, plane - sg * 0.6, za + 60.0)]
            S.add(MAT['yellow'], P._outward([[q2[0], q2[1], q2[2]], [q2[0], q2[2], q2[3]]], (x + 32.0, plane - sg * 40.0, za - 20.0)))
    # the soffit: a plain concrete strip from the landing to the apron's ceiling
    xs = [XW + i * 64.0 for i in range(0, 11)] + [2856.0]
    tris = []
    for xa, xb in zip(xs, xs[1:]):
        za, zb = soffit_z(xa), soffit_z(xb)
        q = [(xa, YC - HW, za), (xb, YC - HW, zb), (xb, YC + HW, zb), (xa, YC + HW, za)]
        tris += [[q[0], q[2], q[1]], [q[0], q[3], q[2]]]
    S.add(MAT['concrete'], tris)
    # the landing's end faces: the hall's west jog (x 2232 between y 3770..3794 and 3906..3930), the walls beside the landing at y 3770 and 3930
    S.add(MAT['concrete_d'], P.wall_face('x', 3770.5, XW, XT, 0.0, 200.0, +1))
    S.add(MAT['concrete_d'], P.wall_face('x', 3929.5, XW, XT, 0.0, 200.0, -1))
    S.add(MAT['concrete_d'], P.wall_face('y', XT + 0.5, 3770.0, YC - HW, -2.0, 200.0, -1))
    S.add(MAT['concrete_d'], P.wall_face('y', XT + 0.5, YC + HW, 3930.0, -2.0, 200.0, -1))
    # the apron: south and north walls, the east wall (the Exchange's west wall) with the door's opening, the north mass's end face (the clock wall)
    bands = [(F, F + 60.0, MAT['dado']), (F + 60.0, F + 66.0, MAT['yellow']), (F + 66.0, CEIL_APRON, MAT['concrete_d'])]
    W.strata_face(S, 'x', YS + 0.5, XF, XE, F, CEIL_APRON, +1, bands)
    W.strata_face(S, 'x', YN - 0.5, XF, XE, F, CEIL_APRON, -1, bands)
    for lo, hi, mat in bands:
        S.add(mat, P.wall_face('y', XE - 0.5, YS, YN, lo, hi, -1, openings=[(D17_EX[0], D17_EX[1], D17_EX[2], D17_EX[3])]))
        S.add(mat, P.wall_face('y', XF + 0.5, YS, YC - HW, lo, hi, +1))
        S.add(mat, P.wall_face('y', XF + 0.5, YC + HW, YN, lo, hi, +1))
    S.add(MAT['concrete_d'], P.wall_face('y', XF + 0.5, YS, YC - HW, F + 66.0, CEIL_APRON, +1) if False else [])
    S.add(MAT['concrete'], P.box(XF, YS, CEIL_APRON - 6.0, XE, YN, CEIL_APRON - 0.0) if False else [])
    # floor markings: yellow lane edges of the apron, the walking lane to the cage door
    for yy in (3786.0, 3914.0):
        K.rbox([XF, yy - 1.5, F, XE, yy + 1.5, F + 0.5], MAT['yellow'], c=0.1)
    # steel plates along the tread nosing? no: the stock stair draws its own treads. A dado plate at the flight's foot
    K.rbox([XF - 2.0, YC - HW, F, XF + 2.0, YC + HW, F + 1.0], MAT['hazard'], c=0.2)


# ------------------------------------------------------------------------------------------------ the flight's dressing
def flight(m):
    K.layer(m, 'joinery')
    # handrails: a yellow steel tube on posts along both walls, 34 above the treads (the stock exporter adds the clip rails; these are the render of a Lodestar rail), parallel to the slope
    sl = math.atan2(-320.0, 640.0)          # the rail runs down eastward: dz/dx = -0.5
    ux, uz = math.cos(sl), math.sin(sl)
    for plane, sg in ((YC - HW + 3.0, 1.0), (YC + HW - 3.0, -1.0)):
        n = 10
        L = 640.0
        c = (XT + L / 2.0, plane, floor_z(XT + L / 2.0) + 38.0)
        obox(K.soup, MAT['yellow'], c, (ux, 0.0, uz), (0.0, 1.0, 0.0), (-uz, 0.0, ux), L / 2.0 / math.cos(sl) * math.cos(sl) + 0.0, 1.6, 1.6)
        for i in range(n + 1):
            x = XT + L * i / n
            K.rbox([x - 1.0, plane - 1.0 * sg - 1.0, floor_z(x) - 2.0, x + 1.0, plane + 1.0 * sg + 1.0, floor_z(x) + 38.0], MAT['yellow'], c=0.1)
    # stencils on the walls (Neon copy): at the top, and the level mark halfway
    B.sign(m, text=copy_get('st_top', 'HRT POST - STAFF STAIR'), at=(XT + 14.0, YC + HW, 80.0), normal=(0.0, -1.0, 0.0), size=(96.0, 12.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ss_joinery', id='ss_sign_top')
    B.sign(m, text=copy_get('st_rail', 'LOADING DOCK BELOW'), at=(2480.0, YC - HW, floor_z(2480.0) + 84.0), normal=(0.0, 1.0, 0.0), size=(80.0, 10.0), font='impact', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='ss_joinery', id='ss_sign_rail')
    # level marks painted on the north wall: -1 at the landing, -2 at the foot (stencil plates)
    for x, t in ((2260.0, 'LVL 0'), (2800.0, 'LVL -2')):
        B.sign(m, text=t, at=(x, YC + HW, floor_z(x) + 72.0), normal=(0.0, -1.0, 0.0), size=(32.0, 9.0), font='impact', color=[0.95, 0.78, 0.1], background=[0.12, 0.12, 0.12], layer='ss_joinery',
               id='ss_lvl_%d' % x)
    # conduit and a tray under the soffit along the south wall, a cable clip every 64: the stair is wired to the Exchange
    for off, mat in ((6.0, 'steel2'), (15.0, 'black')):
        for x in range(int(XT), int(XF) - 64, 64):
            za, zb = soffit_z(x), soffit_z(x + 64.0)
            c = (x + 32.0, YC - HW + off, (za + zb) / 2.0 - 8.0)
            ang = math.atan2(zb - za, 64.0)
            obox(K.soup, MAT[mat], c, (math.cos(ang), 0.0, math.sin(ang)), (0.0, 1.0, 0.0), (-math.sin(ang), 0.0, math.cos(ang)), 32.5, 1.6, 1.6)
    # a fire-bucket rack at the foot of the flight's north wall? no: a bracket with the red extinguisher mid-flight (a real stair has one)
    K.rbox([2640.0, YC - HW, floor_z(2640.0) + 40.0, 2644.0, YC - HW + 3.0, floor_z(2640.0) + 50.0], MAT['steel2'], c=0.2)
    K.soup.add(MAT['redp'], lathe(2646.0, YC - HW + 7.0, floor_z(2646.0) + 14.0, [(4.2, 0.0), (4.2, 20.0), (2.4, 24.0)], sides=10, axis='z'))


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
    for bx, by in ((sx0 - 24.0, sy + 20.0), (sx1 + 20.0, sy + 20.0), (XE - 20.0, 3792.0), (XE - 20.0, 3908.0)):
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
        B.sign(m, text=copy_get('st_clock_shift_%d' % (col + 1), ['DAY 0700', 'SWING 1500', 'NIGHT 2300'][col]), at=(cx + 4.4, yc, F + 112.0), normal=(1.0, 0.0, 0.0), size=(20.0, 8.0),
               font='impact', color=[0.08, 0.08, 0.08], background=[0.9, 0.88, 0.8], layer='ss_joinery', id='ss_shift_%d' % col)
    B.sign(m, text=copy_get('st_clock_head', 'LODESTAR TIME CARDS'), at=(cx + 4.4, 3959.0, F + 123.0), normal=(1.0, 0.0, 0.0), size=(70.0, 7.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ss_joinery', id='ss_clock_head')
    # the time recorder: a cast steel box with a dial, a slot and a lever, on its own post on the south side of the rack (x 2872 .. 2890, y 3912 .. 3924 is the mass: it hangs on the board)
    K.rbox([cx + 2.0, 3996.0 - 0.0, F + 46.0, cx + 2.0, 3996.0, F + 46.0], MAT['steel2'], c=0.1) if False else None
    tx, ty, tz = cx + 10.0, 3912.0, F + 74.0
    K.rbox([tx - 8.0, ty - 12.0, tz - 14.0, tx + 4.0, ty + 0.0, tz + 14.0], MAT['steel'], c=0.8) if False else None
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
    K.place(m, 'com_pallet_stack', 2926.0, 3750.0, yaw=0.0, z=F, id='ss_pallet_a', clip=True)
    K.place(m, 'ch_crate64x64', 2924.0, 3752.0, yaw=8.0, z=F + 33.0, id='ss_crate_a', layer='ss_dress') if False else None
    K.place(m, 'cargo_cage_64x96x48', 2938.0, 3965.0, yaw=0.0, z=F, id='ss_cage', clip=True)
    K.place(m, 'cable_spool_pmars_01', 2900.0, 3970.0, yaw=0.0, z=F, id='ss_spool', clip=True)
    K.place(m, 'equipment_moving_dolly_01', 2962.0, 3724.0, yaw=100.0, z=F, id='ss_dolly', clip=True)
    K.place(m, 'ammo_crate_01_dust', 2970.0, 3980.0, yaw=90.0, z=F, id='ss_ammo', clip=True)
    K.place(m, 'com_barrel_tan_rust', 2990.0 - 24.0, 3962.0, yaw=0.0, z=F, id='ss_barrel_a', clip=True)
    K.place(m, 'fac_trash_bin', 2884.0, 3716.0, yaw=0.0, z=F, id='ss_bin', clip=True)
    # rubbish of a shift change: paper in the bin's corner, a clipboard on the pallet's stack
    K.place(m, 'com_debris_paper_iw6_01', 2888.0, 3730.0, yaw=R.uniform(0, 360), z=F, id='ss_paper_a', layer='ss_dress')
    K.place(m, 'hjk_clipboard_wpaper', 2926.0, 3750.0, yaw=30.0, z=F + 33.0, id='ss_clipboard', layer='ss_dress')
    # a chalk board of the shift's loads leaning on the south wall between the bin and the plate: Lodestar's manifest of the day
    B.sign(m, text='MANIFEST\n23:40 EXCH RELAYS x 12\n23:44 TAPE UNITS x 2', at=(2938.0, YS - 0.0 + 0.2, F + 80.0), normal=(0.0, 1.0, 0.0), size=(0.0, 0.0), font='consolas', color=[0.9, 0.9, 0.85],
           background=[0.1, 0.12, 0.1], layer='ss_dress', id='ss_chalk') if False else None
    # on the stair: a dropped time card and a glove on the mid-flight tread
    K.place(m, 'office_paper_piece01_iw6', 2560.0, 3846.0, yaw=R.uniform(0, 360), z=floor_z(2560.0) + 0.5, id='ss_card_a', layer='ss_dress') if 'office_paper_piece01_iw6' in NC.PARTS else None


# ------------------------------------------------------------------------------------------------ lights
def lights(m):
    K.layer(m, 'lights')
    for k, x in enumerate((2300.0, 2470.0, 2640.0, 2790.0)):
        B.fixture(m, 'bare_bulb', (x, YC, soffit_z(x) + 0.0), 0.0, kelvin=2400, intensity=1.0, radius=1.1, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_bulb_%d' % k)
    B.fixture(m, 'caged_bar', (2930.0, 3850.0, CEIL_APRON), 0.0, kelvin=3300, intensity=1.0, radius=1.2, group='power', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_cage_a')
    B.fixture(m, 'caged_bar', (2930.0, 3760.0, CEIL_APRON), 90.0, kelvin=3300, intensity=0.9, radius=1.1, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_cage_b')
    B.fixture(m, 'bulkhead', (XE - 0.5, 3830.0, F + 150.0), 180.0, kelvin=3000, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_bulk_door')
    B.fixture(m, 'beacon_wall', (2938.0, YS + 1.0, F + 168.0), 90.0, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_beacon_shutter')
    B.fixture(m, 'bare_bulb', (2236.0, YC, 190.0), 0.0, kelvin=3000, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='staff_stair', layer='ss_lights', id='ss_bulb_landing')


# ------------------------------------------------------------------------------------------------ gameplay
def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'staff_stair', [XW, YS - 16.0, F - 16.0, XE, YN + 16.0, 224.0], layer='ss_gameplay', id='zone_staff_stair')
    B.link(m, 'police_post', 'staff_stair', layer='ss_gameplay', id='link_post_staff_stair')
    B.door(m, 'd_stair_exchange', [XE, D17_EX[0], D17_EX[2], XE + 16.0, D17_EX[1], D17_EX[3]], 1500, zones=['staff_stair', 'exchange'], layer='ss_gameplay', id='door_D17')
    sp = [('ss_spawn_dock', (2936.0, 3790.0, F), 90.0, 'ground'), ('ss_spawn_shutter', (2938.0, YS + 54.0, F), 90.0, 'wall'),
          ('ss_spawn_chase', (2924.0, YN - 54.0, F), 270.0, 'wall'), ('ss_spawn_soffit', (2700.0, YC, soffit_z(2700.0)), 270.0, 'ceiling')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='ss_gameplay', id=idn)
    K.rbox([2910.0, YS + 0.3, F + 4.0, 2966.0, YS + 1.4, F + 50.0], MAT['black'], c=0.3) if False else None
    K.rbox([2896.0, YN - 1.4, F + 4.0, 2952.0, YN - 0.3, F + 50.0], MAT['black'], c=0.3)                  # the grille the north wall spawner comes out of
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
