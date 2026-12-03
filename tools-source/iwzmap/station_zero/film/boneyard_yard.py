r"""boneyard_yard: the Boneyard (bible zone 18), the dead-end siding of the 1893 line where the Zero Kings made their den (worker S-Y, 1 Dec 2026; BONEYARD.md).

    called by station_doc.build:  boneyard_yard.build(m)

Replaces the base room `service_tunnel` (edits/boneyard.json `remove_room`). One zone `boneyard`, an L: the tunnel strip x -3000..-2416 (y 1216..1584, the lining as the east
tunnel's: brick to -184, a round to a flat roof at -128, ribs), the elbow x -3600..-3000 (y 1216..1584) and the camp x -3800..-3000 (y 1584..2584), both under a flat
ceiling at -40 on girders; floor -384. Portal at x -2416..-2400 (the pit's west end, D8: the Cordon crew's welded track gate, y 1392..1584), the Zero Kings' hole into the
Parlour (D9, y 2584..2600, x -3640..-3528). The dead track runs along y 1488 from the portal to a buffer stop at x -3560; a Victorian carriage stands on it (x -3516..-3144).
Camp: the paint shop in exile (trestles, drums of HRT green and cream, a colour chart, a tarpaulin spray booth), the fire circle, the bedding, the stash, murals 4 (west
wall) and 5 (north wall), Sour Grudges and the shotgun on the east wall. Coordinates: yaw 0 = +x, 90 = +y.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import boneyard_common as C  # noqa: E402
from boneyard_common import B, P, MAT, copy_get, lathe  # noqa: E402
import north_common as NC  # noqa: E402
import hall_body as HB  # noqa: E402
import plat_tunnel as PT  # noqa: E402

K = NC.Kit('by', None)
REPORT = K.report
LAYERS = ('by_shell', 'by_joinery', 'by_dress', 'by_lights', 'by_gameplay', 'by_cams', 'by_art')

F, CC, ROOF = -384.0, -40.0, PT.CROWN           # floor, camp ceiling, tunnel roof
WT = 16.0
XW, XE = -3800.0, -3000.0                       # camp west and east faces
YS, YN = 1216.0, 2584.0                         # south face (elbow, strip), north face (the Parlour's wall)
XPORT = -2416.0                                 # the portal's west face (the wall x -2416..-2400)
ELB_X0 = -3600.0                                # the elbow's west face
NOTCH_Y = 1584.0                                # the camp's south face for x -3800..-3600
TRACK_Y = 1488.0
D8 = (1392.0, 1584.0, F, -160.0)                # portal opening: y range, z range (the base's d_platform_tunnel)
D9 = (-3640.0, -3528.0, F, F + 112.0)           # the hole in the Parlour's south wall: x range, z range
CARX = -3330.0                                  # the carriage's centre x
LEN = 372.0
PAINT = {'cyan': (30, 205, 225), 'mag': (220, 40, 140), 'cream': (232, 220, 184), 'hrt': (28, 92, 62), 'yel': (245, 200, 20)}


def lining_strip(m):
    """the tunnel strip x -3000..-2416: brick to the springing, the round into a flat roof, steel ribs every 128, a header where it meets the elbow's higher ceiling"""
    S = P.Soup()
    xa, xb = XE, XPORT
    SPR = PT.SPRING
    S.add(PT.BRICK, P.wall_face('x', PT.Y0, xa, xb, F, SPR, +1))
    S.add(PT.BRICK, P.wall_face('x', PT.Y1, xa, xb, F, SPR, -1))
    ring = PT._section()
    S.add(PT.ROOF, PT._toward_axis(PT._extrude([(PT.Y0, SPR)] + [p for p in ring if p[1] > SPR + 1e-6] + [(PT.Y1, SPR)], xa, xb)))
    S.add(PT.CONC_D, PT._toward_axis(PT._extrude(PT._offset([(PT.Y0, SPR - 6.0), (PT.Y0, SPR)], 1.5), xa, xb)))
    S.add(PT.CONC_D, PT._toward_axis(PT._extrude(PT._offset([(PT.Y1, SPR), (PT.Y1, SPR - 6.0)], 1.5), xa, xb)))
    base = PT._section()
    inner = PT._offset(base, 3.0)
    ribs = [xa + 64.0 + 128.0 * k for k in range(int((xb - xa) / 128.0))]
    for x in ribs:
        x0r, x1r = x - 4.0, x + 4.0
        t = PT._toward_axis(PT._extrude(inner, x0r, x1r))
        ends = []
        for (p0, p1), (q0, q1) in zip(zip(base, base[1:]), zip(inner, inner[1:])):
            for xx, dx in ((x0r, -1.0), (x1r, 1.0)):
                ends += PT._face(P.quad((xx, p0[0], p0[1]), (xx, p1[0], p1[1]), (xx, q1[0], q1[1]), (xx, q0[0], q0[1])), (dx, 0.0, 0.0))
        S.add(PT.STEEL_D, t + ends)
    # the header at x -3000: brick from the roof's crown to the camp ceiling, facing the camp (-x)
    S.add(PT.BRICK, P.wall_face('y', xa + 0.5, PT.Y0, PT.Y1, ROOF, CC, -1))
    HB.put_soup(m, S, 'by_lining', 'by_shell')
    # collision: floor slab, two walls, roof (as the east tunnel's clips)
    B.floor(m, [xa, PT.Y0, xb, PT.Y1], F, MAT['concrete_d'], mode='collision', id='by_floor_strip')
    B.clip(m, [xa, PT.Y0 - WT, F - 8.0, xb + 4.0, PT.Y0, -100.0], layer='by_shell', id='by_wall_strip_s')
    B.clip(m, [xa, PT.Y1, F - 8.0, xb + 4.0, PT.Y1 + WT, -100.0], layer='by_shell', id='by_wall_strip_n')
    B.clip(m, [xa, PT.Y0, ROOF, xb, PT.Y1, -100.0], layer='by_shell', id='by_roof_strip')
    REPORT['strip'] = {'ribs': len(ribs), 'x': [xa, xb]}


def floors(m):
    K.layer(m, 'shell')
    S = P.Soup()
    for nm, r in (('camp', [XW, NOTCH_Y, XE, YN]), ('elbow', [ELB_X0, YS, XE, NOTCH_Y])):
        B.floor(m, r, F, MAT['concrete_d'], id='by_floor_' + nm)
    # the strip's floor is visible as two concrete strips either side of a gravel track bed (as the east tunnel's); the elbow and the camp carry a worn painted concrete
    z = F + 0.4
    for ya, yb in ((PT.Y0, 1424.0), (1552.0, PT.Y1)):
        S.add(PT.FLOOR_MAT, P.quad((XE, ya, z), (XPORT, ya, z), (XPORT, yb, z), (XE, yb, z)))
    S.add(PT.GRAVEL, P.quad((XE, 1424.0, z + 0.1), (XPORT, 1424.0, z + 0.1), (XPORT, 1552.0, z + 0.1), (XE, 1552.0, z + 0.1)))
    # the track bed continues through the elbow to the buffer stop; the camp floor: concrete tiles
    S.add(PT.GRAVEL, P.quad((-3580.0, 1424.0, z + 0.1), (XE, 1424.0, z + 0.1), (XE, 1552.0, z + 0.1), (-3580.0, 1552.0, z + 0.1)))
    S.add(PT.FLOOR_MAT, P.quad((ELB_X0, YS, z), (XE, YS, z), (XE, 1424.0, z), (ELB_X0, 1424.0, z)))
    S.add(PT.FLOOR_MAT, P.quad((ELB_X0, 1552.0, z), (XE, 1552.0, z), (XE, NOTCH_Y, z), (ELB_X0, NOTCH_Y, z)))
    S.add(MAT['conc'], P.quad((XW, NOTCH_Y, z), (XE, NOTCH_Y, z), (XE, YN, z), (XW, YN, z)))
    S.add(MAT['conc'], P.quad((XW, NOTCH_Y, z), (ELB_X0, NOTCH_Y, z), (ELB_X0, 1552.0, z), (XW, 1552.0, z)))
    HB.put_soup(m, S, 'by_floor', 'by_shell')


def walls(m):
    """collision walls and the brick faces of the camp and the elbow"""
    K.layer(m, 'shell')
    top = CC + 8.0
    # collision (B.wall mode collision, faces drawn below as our own strata): west of the camp, the notch, the elbow's west and south, the camp's east, the strip's north
    B.wall(m, [XW - WT, NOTCH_Y, F - 16.0, XW, YN + WT, top], MAT['brick_r'], axis='y', mode='collision', id='by_wall_w')
    B.wall(m, [XW - WT, NOTCH_Y - WT, F - 16.0, ELB_X0, NOTCH_Y, top], MAT['brick_r'], axis='x', mode='collision', id='by_wall_notch')
    B.wall(m, [ELB_X0 - WT, YS - WT, F - 16.0, ELB_X0, NOTCH_Y, top], MAT['brick_r'], axis='y', mode='collision', id='by_wall_w2')
    B.wall(m, [ELB_X0 - WT, YS - WT, F - 16.0, XE, YS, top], MAT['brick_r'], axis='x', mode='collision', id='by_wall_s')
    B.wall(m, [XE, NOTCH_Y, F - 16.0, XE + WT, YN + WT, top], MAT['brick_r'], axis='y', mode='collision', id='by_wall_e')
    # the portal: the pit's west end, y 1200..1600, with the opening of the track's channel (D8); the render faces: the platform side and the tunnel side
    B.wall(m, [XPORT, 1200.0, F - 16.0, XPORT + WT, 2416.0, 0.0], MAT['brick_r'], axis='y', openings=[(D8[0], D8[1], D8[2], D8[3])], mode='collision', id='by_portal')
    B.replace(m, box=[-2500.0, 1392.0, -400.0, -2318.0, 1584.0, -200.0], what=['props'], layer='by_shell', id='by_clear_portal_mouth')
    B.floor(m, [XPORT, D8[0], XPORT + WT, D8[1]], F, MAT['concrete_d'], id='by_floor_portal')
    # the platform's pit floor east of the portal is 16 above the Boneyard's (-368 against -384): a body walking east stops at that face (Forge by_walk d8_in 1 of 2, hull trace blocked at x -2414: AI steps are shorter than the player's). Two 8 steps, the stock stair with its ramp sheet, run up to the face
    B.stair(m, (XPORT - 16.0, (D8[0] + D8[1]) / 2.0, F), 0.0, 2, 8.0, 16.0, MAT['concrete_d'], width=D8[1] - D8[0], name='by_portal_step', layer='by_shell', id='by_portal_step')
    # brick faces, wainscot of soot and a lime-wash band at the top; the room side of each wall
    face = [(F, F + 60.0, MAT['brick_w']), (F + 60.0, F + 250.0, MAT['brick_r']), (F + 250.0, CC, MAT['brick_w'])]
    D9s = [D9[0], D9[1]]
    for axis, plane, a0, a1, fc, ops in (('y', XW + 0.5, NOTCH_Y, YN, +1, []), ('y', XE - 0.5, NOTCH_Y, YN, -1, []), ('x', NOTCH_Y + 0.5, XW, ELB_X0, +1, []),
                                         ('y', ELB_X0 + 0.5, YS, NOTCH_Y, +1, []), ('x', YS + 0.5, ELB_X0, XE, +1, []), ('x', YN - 0.5, XW, XE, -1, [(D9[0], D9[1], D9[2], D9[3])])):
        for lo, hi, mat in face:
            lo, hi = max(lo, F), min(hi, CC)
            K.soup.add(mat, P.wall_face(axis, plane, a0, a1, lo, hi, fc, openings=ops))
    # the portal's two faces
    K.soup.add(MAT['brick_w'], P.wall_face('y', XPORT + WT + 0.5, 1200.0, 1600.0, F, 0.0, +1, openings=[(D8[0], D8[1], D8[2], D8[3])]))
    K.soup.add(MAT['brick_w'], P.wall_face('y', XPORT + 0.5, PT.Y0, PT.Y1, F, ROOF, -1, openings=[(D8[0], D8[1], D8[2], D8[3])]))
    # the portal's reveal: jambs and a steel lintel in the opening (render)
    K.rbox([XPORT - 1.0, D8[0] - 12.0, F, XPORT + WT + 1.0, D8[0], D8[3] + 14.0], MAT['steel_d'], c=1.0)
    K.rbox([XPORT - 1.0, D8[0] - 12.0, D8[3], XPORT + WT + 1.0, D8[1], D8[3] + 14.0], MAT['steel_d'], c=1.0)
    # the camp's ceiling: a slab at -40, girders every 160 across the camp (x), a longitudinal one along y -3400
    B.ceiling(m, [XW, NOTCH_Y, XE, YN], CC, MAT['slab'], id='by_ceiling_camp')
    B.ceiling(m, [ELB_X0, YS, XE, NOTCH_Y], CC, MAT['slab'], id='by_ceiling_elbow')
    gy = [1296.0 + 160.0 * k for k in range(9)]
    for y in gy:
        if y > NOTCH_Y - 40.0 and y < NOTCH_Y + 40.0:
            continue
        xa = ELB_X0 if y < NOTCH_Y else XW
        g = P.ibeam((xa, y), (XE, y), CC - 28.0, CC, flange=12.0, ft=2.0, web=2.4)
        K.soup.add(MAT['steel_d'], g['flange'])
        K.soup.add(MAT['rusted'], g['web'])
    # a pier every 200 on the long walls (render only), half-brick, with a footing
    for yy in [1700.0 + 200.0 * k for k in range(5)]:
        for xs, sg in ((XW, +1.0), (XE, -1.0)):
            if xs == XW and 1740.0 < yy < 2020.0:           # the pier at y 1900 stood in front of mural 4's middle (seen in the frame by_mural4)
                continue
            xa, xb = (xs, xs + 10.0) if sg > 0 else (xs - 10.0, xs)
            K.rbox([xa, yy - 12.0, F, xb, yy + 12.0, CC], MAT['brick_w'], c=0.8)
            K.rbox([xa - (1.0 if sg < 0 else 0.0) * 0.0, yy - 14.0, F, xb, yy + 14.0, F + 8.0], MAT['brick_w'], c=0.8) if False else None
    REPORT['walls'] = 'brick faces in three bands, piers, girders'


def hole_d9(m):
    """D9: the Zero Kings' hole through the Parlour's brickwork: ragged brick reveal, a rubble heap on the Parlour side is NOT placed (it would block the path)"""
    K.layer(m, 'joinery')
    x0, x1, z0, z1 = D9
    for k, xx in enumerate(range(int(x0) - 6, int(x1) + 6, 22)):
        d = 3.0 + (k * 5 % 11)
        K.rbox([xx, YN - 1.0, z1 - d, xx + 20.0, YN + WT + 1.0, z1 + 4.0], MAT['brick_w'], c=0.6)
    for xx in (x0 - 10.0, x1):
        K.rbox([xx, YN - 1.0, F, xx + 10.0, YN + WT + 1.0, z1 + 4.0], MAT['brick_w'], c=0.6)
    # a plank and two bricks stacked at the jamb, a crown stencil over the hole on our side
    K.rbox([x1 + 12.0, YN - 18.0, F, x1 + 24.0, YN - 3.0, F + 5.0], MAT['planks'], c=0.5)
    B.decal(m, image=C.flat_png('zk_crown', (232, 220, 184)), at=((x0 + x1) / 2.0, YN - 0.6, z1 + 26.0), normal=(0.0, -1.0, 0.0), size=(52.0, 36.0), layer='by_joinery', id='by_crown_d9') if False else None
    B.sign(m, text=copy_get('by_d9', 'THE KINGS GO THROUGH HERE'), at=((x0 + x1) / 2.0, YN - 0.4, z1 + 26.0), normal=(0.0, -1.0, 0.0), size=(118.0, 12.0), font='impact',
           color=[0.9, 0.86, 0.72], background=False, layer='by_joinery', id='by_sign_d9')


def gate_d8(m):
    """D8: the Cordon crew's welded track gate in the portal; the door itself is the stock blocker, the frame, the weld plates and the notices are authored"""
    K.layer(m, 'joinery')
    x = XPORT + WT + 0.8
    for yy in (D8[0] - 12.0, D8[1] - 8.0):
        K.rbox([x - 1.0, yy, F, x + 2.0, yy + 8.0, D8[3]], MAT['hazard'], c=0.4)
    K.rbox([x - 1.0, D8[0] - 12.0, D8[3] - 8.0, x + 2.0, D8[1], D8[3]], MAT['hazard'], c=0.4)
    B.sign(m, text=copy_get('by_gate', 'TRACK CLOSED - CORDON CREW'), at=(x + 2.4, (D8[0] + D8[1]) / 2.0, D8[3] + 22.0), normal=(1.0, 0.0, 0.0), size=(130.0, 12.0), font='bahnschrift',
           color=[0.05, 0.05, 0.05], background=[0.95, 0.78, 0.1], layer='by_joinery', id='by_sign_gate')
    # the tunnel side: the notice painted over by the Kings
    B.sign(m, text=copy_get('by_gate_k', 'ZERO KINGS - THIS SIDE'), at=(XPORT + 0.6, (D8[0] + D8[1]) / 2.0, D8[3] + 26.0), normal=(-1.0, 0.0, 0.0), size=(150.0, 18.0), font='impact',
           color=[0.9, 0.3, 0.7], background=False, layer='by_joinery', id='by_sign_gate_k')


# ------------------------------------------------------------------------------------------------ the dead track and the carriage
def track(m):
    K.layer(m, 'joinery')
    for k, x in enumerate((-2656.0, -2912.0, -3168.0, -3424.0)):
        B.prop(m, PT.TRACK, (x, TRACK_Y, -368.0), yaw=0.0, layer='by_joinery', id='by_track_%d' % k)
    B.prop(m, 'iwz_track_buffer_stop', (-3560.0, TRACK_Y, -368.0), yaw=0.0, layer='by_joinery', id='by_buffer_stop')
    # the signal at the foot of the portal: a post, a lamp box with a dead red lens (the base's signal row left with the room)
    K.rbox([-2627.0, 1261.0, F, -2613.0, 1279.0, F + 150.0], MAT['steel_d'], c=0.6)
    K.rbox([-2635.0, 1255.0, F + 150.0, -2605.0, 1285.0, F + 196.0], MAT['black'], c=1.2)
    K.soup.add(MAT['redp'], lathe(-2620.0, 1286.0, F + 182.0, [(8.0, 0.0), (8.0, 1.0)], sides=14, axis='y'))
    K.clip(m, [-2630.0, 1258.0, F, -2610.0, 1282.0, F + 100.0], id='by_signal_clip', layer='by_joinery')


def carriage(m):
    """the Victorian carriage on its dead rails: a wooden coach of 1893 in HRT green and cream, six wheels, a rusted arch roof, buffers, painted over by the Kings"""
    K.layer(m, 'joinery')
    cx, cy = CARX, TRACK_Y
    hl = LEN / 2.0
    zr = F + 10.0                                           # rail head
    zw = zr + 18.0                                          # wheel centre
    zf = zr + 48.0                                          # body floor
    def cb(x0, y0, z0, x1, y1, z1, mat, c=None):
        K.rbox([cx + x0, cy + y0, z0, cx + x1, cy + y1, z1], MAT[mat], c=c)
    # underframe: two sole bars, headstocks, truss rods
    cb(-hl, -42.0, zf - 14.0, hl, -36.0, zf, 'steel_d', 0.5)
    cb(-hl, 36.0, zf - 14.0, hl, 42.0, zf, 'steel_d', 0.5)
    cb(-hl, -42.0, zf - 12.0, -hl + 6.0, 42.0, zf, 'steel_d', 0.5)
    cb(hl - 6.0, -42.0, zf - 12.0, hl, 42.0, zf, 'steel_d', 0.5)
    for v in (-30.0, 30.0):
        cb(-hl + 30.0, v - 0.8, zf - 22.0, hl - 30.0, v + 0.8, zf - 20.0, 'rusted', 0.2)
        for u in (-hl + 30.0, hl - 30.0):
            cb(u - 0.8, v - 0.8, zf - 22.0, u + 0.8, v + 0.8, zf - 12.0, 'rusted', 0.2)
    for u in (-110.0, 0.0, 110.0):
        for v in (-28.25, 28.25):
            K.soup.add(MAT['rusted'], lathe(cx + u, cy + v, zw, [(18.0, -2.0), (18.0, 2.0)], sides=18, axis='y'))
            K.soup.add(MAT['steel_d'], lathe(cx + u, cy + v + (1.9 if v > 0 else -4.4), zw, [(19.6, 0.0), (19.6, 2.5)], sides=18, axis='y'))
            K.soup.add(MAT['steel_d'], lathe(cx + u, cy + v + (-1.9 if v > 0 else -1.0) * 0.0, zw, [(4.0, -3.0), (4.0, 3.0)], sides=10, axis='y'))
            cb(u - 7.0, v - 7.0 if v < 0 else v + 2.0, zw - 6.0, u + 7.0, v - 2.0 if v < 0 else v + 7.0, zw + 8.0, 'black', 0.5)       # axle box
        cb(u - 1.2, -28.0, zw - 1.2, u + 1.2, 28.0, zw + 1.2, 'steel_d', 0.2)
    # the body: green lower panels, a cream window band, a cream waist rail, a dark cornice; ends in plank
    bz0, bz1, bz2, bz3 = zf, zf + 42.0, zf + 88.0, zf + 100.0
    cb(-hl, -50.0, bz0, hl, 50.0, bz1, 'hrt_green', 1.0)
    cb(-hl, -50.0, bz1, hl, 50.0, bz2, 'cream_m', 1.0)
    cb(-hl - 1.0, -52.0, bz2, hl + 1.0, 52.0, bz3, 'wood_green', 1.0)
    cb(-hl - 3.0, -54.0, bz0 - 2.0, hl + 3.0, 54.0, bz0 + 2.0, 'steel_d', 0.6)
    # windows and doors: eight windows a side in dark glass with cream frames, some broken (a black slot); four doors a side in the lower panels
    n = 8
    pitch = (LEN - 24.0) / n
    for side, sy in ((-1.0, -50.0), (1.0, 50.0)):
        yy = sy + side * 0.6
        for i in range(n):
            u0 = -hl + 12.0 + i * pitch + 4.0
            u1 = u0 + pitch - 8.0
            cb(u0 - 2.0, min(yy, yy + side * 0.9), bz1 + 6.0, u1 + 2.0, max(yy, yy + side * 0.9), bz2 - 6.0, 'cream_m', 0.3)
            cb(u0, min(yy + side * 0.3, yy + side * 1.5), bz1 + 8.0, u1, max(yy + side * 0.3, yy + side * 1.5), bz2 - 8.0, 'black' if i % 3 else 'glass', 0.2)
        for i in range(4):
            u0 = -hl + 14.0 + i * (LEN - 28.0) / 4.0 + 6.0
            cb(u0, min(yy, yy + side * 0.9), bz0 + 4.0, u0 + 34.0, max(yy, yy + side * 0.9), bz1 - 3.0, 'cream_m', 0.3)
            cb(u0 + 28.0, min(yy + side * 0.5, yy + side * 1.6), bz0 + 20.0, u0 + 31.0, max(yy + side * 0.5, yy + side * 1.6), bz0 + 24.0, 'brass', 0.2)
    # the roof: an arched prism in rusted sheet, two vents
    zr0 = bz3
    K.soup.add(MAT['rusted'], C.prism_yz(cx - hl - 6.0, cx + hl + 6.0, [(cy - 54.0, zr0), (cy + 54.0, zr0), (cy + 48.0, zr0 + 11.0), (cy + 30.0, zr0 + 20.0), (cy, zr0 + 24.0),
                                                                          (cy - 30.0, zr0 + 20.0), (cy - 48.0, zr0 + 11.0)]))
    for u in (-100.0, 90.0):
        K.soup.add(MAT['steel_d'], lathe(cx + u, cy, zr0 + 22.0, [(7.0, 0.0), (7.0, 10.0), (9.0, 12.0), (9.0, 13.0)], sides=12, axis='z'))
    # buffers: two a side at each end
    for e in (-1.0, 1.0):
        for v in (-30.0, 30.0):
            xx = cx + e * (hl + 3.0)
            K.soup.add(MAT['steel_d'], lathe(xx, cy + v, zf - 6.0, [(7.0, 0.0), (7.0, e * 8.0 if False else 0.0)], sides=8, axis='x')) if False else None
            lo, hi = sorted((xx, xx + e * 12.0))
            K.rbox([lo, cy + v - 6.0, zf - 12.0, hi, cy + v + 6.0, zf], MAT['steel_d'], c=1.0)
            K.rbox([lo + (4.0 if e < 0 else -4.0) if False else lo, cy + v - 7.0, zf - 13.0, lo + 3.0, cy + v + 7.0, zf + 1.0], MAT['rusted'], c=0.5)
    # the collision of the whole body: one clip from the wheels' height to the roof's eave
    K.clip(m, [cx - hl - 8.0, cy - 56.0, F, cx + hl + 8.0, cy + 56.0, zr0 + 10.0], id='by_carriage_clip', layer='by_joinery')
    # the Zero Kings' paint: a crown tag and the name on the camp side (north), a stencilled number on the tunnel side (south)
    B.decal(m, text=copy_get('by_tag_name', 'ZERO KINGS'), font='impact', color=[0.93, 0.2, 0.62], at=(cx - 20.0, cy + 50.9, zf + 62.0), normal=(0.0, 1.0, 0.0), size=(150.0, 34.0), feather=0.05, layer='by_joinery', id='by_tag_name')
    B.decal(m, text=copy_get('by_tag_k', 'K'), font='impact', color=[0.12, 0.8, 0.88], at=(cx + 120.0, cy + 50.9, zf + 56.0), normal=(0.0, 1.0, 0.0), size=(30.0, 30.0), feather=0.05, layer='by_joinery', id='by_tag_k')
    B.decal(m, text=copy_get('by_tag_no', 'HRT 1893'), font='bahnschrift', color=[0.9, 0.86, 0.72], at=(cx - 90.0, cy - 50.9, zf + 20.0), normal=(0.0, -1.0, 0.0), size=(60.0, 9.0), feather=0.05, layer='by_joinery', id='by_tag_no')
    B.decal(m, text=copy_get('by_tag_s', 'UNDERCOAT'), font='impact', color=[0.3, 0.8, 0.9], at=(cx + 70.0, cy - 50.9, zf + 62.0), normal=(0.0, -1.0, 0.0), size=(110.0, 22.0), feather=0.05, layer='by_joinery', id='by_tag_s')
    REPORT['carriage'] = {'x': [cx - hl, cx + hl], 'windows': 2 * n, 'wheels': 6}


# ------------------------------------------------------------------------------------------------ murals
def mural_art(m):
    """murals 4 (west wall) and 5 (north wall, H9): our own pictures (boneyard_murals.py) as world materials on render quads 236 x 157"""
    K.layer(m, 'art')
    from PIL import Image
    z0, z1 = F + 50.0, F + 207.0
    for nm, png, plane, along, a0, a1, fc in (('mural4', 'mural4.png', XW + 1.0, 'y', 1762.0, 1998.0, +1), ('mural5', 'mural5.png', YN - 1.0, 'x', -3440.0, -3204.0, -1)):
        p = os.path.join(C.DATA, png)
        if not os.path.isfile(p):
            REPORT.setdefault('notes', []).append('mural picture missing: %s (python -B boneyard_murals.py)' % p)
            continue
        w, h = Image.open(p).size
        mat = B.material(m, 'sz_by_' + nm, color=p, gloss=0.25, tile=(236.0, 157.0), layer='by_art', id='by_mat_' + nm)
        if along == 'y':
            A, Bp, Cq, D = (plane, a0, z0), (plane, a1, z0), (plane, a1, z1), (plane, a0, z1)
        else:
            A, Bp, Cq, D = (a0, plane, z0), (a1, plane, z0), (a1, plane, z1), (a0, plane, z1)
        B.mesh(m, mat, tris=[[A, Bp, Cq], [A, Cq, D]], uvs=[[[0, 0], [1, 0], [1, 1]], [[0, 0], [1, 1], [0, 1]]], mode='render', layer='by_art', id='by_' + nm)
        REPORT.setdefault('murals', []).append({'id': nm, 'size': [236, 157], 'pixels': [w, h], 'picture': p})
    # a brass-less plank frame round each: four thin boards
    for (x0, y0, x1, y1) in ((XW, 1758.0, XW + 3.0, 2002.0), (-3444.0, YN - 3.0, -3200.0, YN)):
        pass


# ------------------------------------------------------------------------------------------------ the camp
def paint_shop(m):
    """the paint shop in exile: trestles with colour charts, drums of HRT green and cream, a tarpaulin spray booth in the south-west corner"""
    K.layer(m, 'dress')
    R = NC.rng(1979)
    # two trestle tables in the camp's south middle, with tins and brushes
    for k, (x, y) in enumerate(((-3470.0, 1700.0), (-3240.0, 1700.0))):
        K.rbox([x - 36.0, y - 16.0, F + 32.0, x + 36.0, y + 16.0, F + 35.0], MAT['planks_d'], c=0.5)
        for dx in (-30.0, 30.0):
            for dy in (-12.0, 12.0):
                K.rbox([x + dx - 1.5, y + dy - 1.5, F, x + dx + 1.5, y + dy + 1.5, F + 32.0], MAT['planks'], c=0.3)
        K.clip(m, [x - 38.0, y - 18.0, F, x + 38.0, y + 18.0, F + 36.0], id=K.nid('by_trestle_clip'), layer='by_joinery')
        for j in range(4):
            tx = x - 28.0 + j * 18.0 + R.uniform(-2, 2)
            col = ('hrt_green', 'cream_m', 'hrt_green', 'redp')[(j + k) % 4]
            K.soup.add(MAT['steel_d'], lathe(tx, y + R.uniform(-6, 6), F + 35.0, [(4.5, 0.0), (4.5, 7.0)], sides=12, axis='z'))
            K.soup.add(MAT[col], lathe(tx, y + R.uniform(-6, 6), F + 35.0 + 7.0, [(4.2, 0.0), (4.2, 0.6)], sides=12, axis='z'))
        # a roller tray and a brush bundle
        K.rbox([x + 12.0, y - 9.0, F + 35.0, x + 30.0, y - 1.0, F + 36.5], MAT['steel_d'], c=0.3)
        for b in range(3):
            K.rbox([x - 30.0, y + 6.0 + b * 3.0, F + 35.0, x - 12.0, y + 7.2 + b * 3.0, F + 36.2], MAT['wood'], c=0.2)
    # the colour chart: a corkboard on a frame between the trestles, a fan of paint chips (render)
    cbx, cby = -3355.0, 1766.0
    K.rbox([cbx - 52.0, cby - 1.5, F + 22.0, cbx - 49.0, cby + 1.5, F + 98.0], MAT['planks'], c=0.3)
    K.rbox([cbx + 49.0, cby - 1.5, F + 22.0, cbx + 52.0, cby + 1.5, F + 98.0], MAT['planks'], c=0.3)
    K.place(m, 'ch_corkboard_metaltrim_4x8', cbx, cby, yaw=0.0, z=F + 44.0, id='by_chart_board', layer='by_dress')
    for k in range(14):
        cx0 = cbx - 44.0 + (k % 7) * 13.0
        cz0 = F + 54.0 + (k // 7) * 22.0
        rgb = [(28, 92, 62), (232, 220, 184), (30, 130, 120), (200, 30, 30), (245, 200, 20), (30, 70, 190), (200, 120, 30)][k % 7]
        key = 'chip_%d_%d_%d' % rgb
        mm = C.own_material(m, 'by_' + key, rgb, gloss=0.2, layer='by_dress')
        K.soup.add(mm, P.box(cx0, cby - 2.2, cz0, cx0 + 10.0, cby - 1.7, cz0 + 16.0))
    B.sign(m, text=copy_get('by_chart', 'HRT COLOURS - 14 GREEN - 15 CREAM'), at=(cbx, cby - 2.6, F + 96.0), normal=(0.0, -1.0, 0.0), size=(92.0, 8.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.88, 0.84, 0.7], layer='by_dress', id='by_sign_chart')
    # drums: two stacks of HRT green and cream by the south-west corner, loose ones at the booth, rusted ones at the east wall
    for (x, y, mat, up) in ((-3548.0, 1640.0, 'hrt_green', 2), (-3524.0, 1630.0, 'cream_m', 1), (-3190.0, 1652.0, 'cream_m', 1), (-3166.0, 1664.0, 'hrt_green', 2), (-3100.0, 1620.0, 'rusted', 1),
                            (-3040.0, 1640.0, 'hrt_green', 1), (-3060.0, 2470.0, 'rusted', 1), (-3030.0, 2430.0, 'hrt_green', 2)):
        C.drum(K, x, y, F, mat)
        K.clip(m, [x - 12.0, y - 12.0, F, x + 12.0, y + 12.0, F + 34.0 * up], id=K.nid('by_drum_clip'), layer='by_joinery')
        if up == 2:
            C.drum(K, x, y, F + 34.0, mat)
    # a tarpaulin spray booth: four poles, three canvas panels (north, east, a roof sag), a bench and the overspray on the floor (a green and cream fan, render)
    bx0, by0, bx1, by1 = -3790.0, 1596.0, -3650.0, 1744.0
    for px, py in ((bx0 + 2.0, by0 + 2.0), (bx1 - 2.0, by0 + 2.0), (bx0 + 2.0, by1 - 2.0), (bx1 - 2.0, by1 - 2.0)):
        K.rbox([px - 1.5, py - 1.5, F, px + 1.5, py + 1.5, F + 104.0], MAT['steel_d'], c=0.4)
    K.rbox([bx0, by1 - 2.0, F + 6.0, bx1, by1 - 1.0, F + 100.0], MAT['canvas'], c=0.4)
    K.rbox([bx1 - 2.0, by0, F + 6.0, bx1 - 1.0, by1, F + 100.0], MAT['canvas'], c=0.4)
    K.rbox([bx0, by0, F + 100.0, bx1, by1, F + 102.0], MAT['canvas'], c=0.6)
    B.nav_exclude(m, [bx1 - 8.0, by0, F, bx1 + 6.0, by1, F + 100.0], layer='by_joinery', id='by_booth_nav_e')
    B.nav_exclude(m, [bx0, by1 - 8.0, F, bx1, by1 + 6.0, F + 100.0], layer='by_joinery', id='by_booth_nav_n')
    for k, (rgb, nm) in enumerate(((PAINT['hrt'], 'hrt'), (PAINT['cream'], 'cream'), (PAINT['mag'], 'mag'))):
        mm = C.own_material(m, 'by_over_' + nm, rgb, gloss=0.3, layer='by_dress')
        a = k * 30.0
        K.soup.add(mm, P.box(bx0 + 10.0 + a, by0 + 14.0, F + 0.6, bx0 + 50.0 + a, by0 + 70.0 + a * 0.5, F + 0.9))
    K.rbox([bx0 + 6.0, by0 + 4.0, F, bx0 + 22.0, by0 + 22.0, F + 12.0], MAT['planks'], c=0.5)       # a stool
    K.place(m, 'com_barrel_black_dirt_havok', bx0 + 40.0, by1 - 14.0, z=F, id='by_booth_barrel', clip=True)
    # a hand compressor on a trolley beside the booth
    K.place(m, 'equipment_moving_dolly_01', bx1 + 14.0, by0 + 40.0, yaw=90.0, z=F, id='by_dolly', clip=True)


def fire_circle(m):
    """the fire circle at (-3460, 2050): a barrel fire, three seats round it (a pallet stack, the foreman's driver seat, a cable spool), a cooking tin"""
    K.layer(m, 'dress')
    fx, fy = -3460.0, 2050.0
    K.place(m, 'com_barrel_fire', fx, fy, z=F, id='by_fire_barrel', clip=True)
    B.fx(m, 'vfx/iw7/core/zombie/environment/vfx_zb_trash_a_ch', (fx, fy, F + 34.0), layer='by_dress', id='by_fx_fire_a')
    # the foreman's chair: a driver's seat from a cab, on a steel pedestal, with a sack cushion (authored), facing the fire (yaw 0 = looks east... the seat faces +x here)
    sx, sy = -3560.0, 2030.0
    K.rbox([sx - 9.0, sy - 9.0, F, sx + 9.0, sy + 9.0, F + 3.0], MAT['steel_d'], c=0.5)
    K.rbox([sx - 2.0, sy - 2.0, F + 3.0, sx + 2.0, sy + 2.0, F + 18.0], MAT['steel_d'], c=0.3)
    K.rbox([sx - 11.0, sy - 12.0, F + 18.0, sx + 11.0, sy + 12.0, F + 23.0], MAT['redp'], c=1.6)
    K.rbox([sx - 13.0, sy - 12.0, F + 22.0, sx - 8.0, sy + 12.0, F + 52.0], MAT['redp'], c=1.8)
    for dy in (-12.0, 12.0):
        K.rbox([sx - 9.0, sy + dy - 1.0, F + 23.0, sx + 9.0, sy + dy + 1.0, F + 31.0], MAT['steel_d'], c=0.3)
    K.clip(m, [sx - 14.0, sy - 14.0, F, sx + 12.0, sy + 14.0, F + 40.0], id='by_foreman_clip', layer='by_joinery')
    for k, (mdl, x, y, yw) in enumerate((('com_pallet_stack', fx + 46.0, fy + 30.0, 20.0), ('cable_spool_pmars_01', fx + 8.0, fy - 52.0, 0.0), ('p7_crate_wood_01_short', fx - 30.0, fy + 48.0, 60.0),
                                         ('com_wooden_pallet', fx + 70.0, fy - 10.0, 80.0), ('cp_disco_trash_pile_01', fx + 130.0, fy + 70.0, 130.0), ('chair_folding_iw6', fx + 38.0, fy - 34.0, 200.0))):
        K.place(m, mdl, x, y, yaw=yw, z=F, id='by_fire_%d' % k, clip=True)
    # a cooking tin on three bricks beside the barrel and the dirty crockery
    K.rbox([fx + 28.0, fy - 6.0, F, fx + 34.0, fy, F + 3.0], MAT['brick_w'], c=0.4)
    K.soup.add(MAT['rusted'], lathe(fx + 20.0, fy - 20.0, F, [(6.0, 0.0), (6.5, 7.0)], sides=12, axis='z'))
    for k, (mdl, x, y) in enumerate((('food_trash_can_soda_01', fx + 60.0, fy + 16.0), ('food_trash_can_soda_01', fx + 66.0, fy + 20.0), ('rp_trash_plate_03', fx + 52.0, fy + 4.0),
                                     ('glass_beer_bottle_fn_01_dlc1', fx + 18.0, fy + 40.0), ('glass_beer_bottle_fn_01_dlc1', fx + 24.0, fy + 46.0), ('cp_disco_cash_stack', fx + 9.0, fy - 52.0))):
        K.place(m, mdl, x, y, yaw=R_yaw(k), z=F, id='by_fire_small_%d' % k, layer='by_dress')


def R_yaw(k):
    return (k * 67.0) % 360.0


def bedding(m):
    """the Kings' beds in the north-west corner: three mattresses on pallets, blankets, duffels, a line of washing; clear of the hole's mouth (x -3640..-3528, y 2480..2584)"""
    K.layer(m, 'dress')
    R = NC.rng(1984)
    for k, (x, y, yw) in enumerate(((-3722.0, 2330.0, 90.0), (-3722.0, 2420.0, 90.0), (-3722.0, 2510.0, 90.0))):
        xa, ya = x - 20.0, y - 38.0
        K.rbox([xa, ya, F, xa + 40.0, ya + 76.0, F + 4.0], MAT['planks_d'], c=0.5)
        K.rbox([xa + 1.0, ya + 1.0, F + 4.0, xa + 39.0, ya + 75.0, F + 10.0], MAT['ticking'], c=2.0)
        K.rbox([xa + 3.0, ya + 4.0, F + 10.0, xa + 37.0, ya + 24.0, F + 14.0], MAT['canvas'], c=1.5)
        K.rbox([xa + 2.0, ya + 28.0, F + 10.0, xa + 38.0, ya + 72.0, F + 12.0 + (k % 2) * 3.0], MAT[('red', 'steel', 'canvas')[k]], c=1.5)
        K.clip(m, [xa, ya, F, xa + 40.0, ya + 76.0, F + 14.0], id=K.nid('by_mattress_clip'), layer='by_joinery')
    for k, (mdl, x, y, yw) in enumerate((('misc_duffelbag_01', -3640.0, 2420.0, 20.0), ('cp_disco_equipment_duffle_bag_01', -3660.0, 2340.0, 100.0), ('p7_debris_clothing_pants_01', -3690.0, 2290.0, 40.0),
                                         ('p7_debris_clothing_tshirts_01_dirty', -3700.0, 2540.0, 10.0), ('clothing_jumpsuit_ground_tangled_dirty', -3740.0, 2565.0, 0.0), ('lag_portable_radio', -3695.0, 2478.0, 0.0),
                                         ('toy_teddy_bear_sitting_01', -3704.0, 2368.0, 250.0))):
        K.place(m, mdl, x, y, yaw=yw, z=F + (14.0 if mdl in ('lag_portable_radio', 'toy_teddy_bear_sitting_01') else 0.0), id='by_bed_%d' % k, layer='by_dress')
    # washing line: a cord from the west wall at (-3798, 2290) to a post at (-3640, 2290) with three sweaters
    for x in (-3790.0,):
        pass
    K.rbox([-3796.0, 2287.0, F + 88.0, -3642.0, 2289.0, F + 89.0], MAT['rubber'], c=0.2)
    K.rbox([-3643.0, 2286.0, F, -3639.0, 2290.0, F + 90.0], MAT['steel_d'], c=0.3)
    B.nav_exclude(m, [-3650.0, 2280.0, F, -3632.0, 2298.0, F + 60.0], layer='by_joinery', id='by_washing_post_nav')
    for k, x in enumerate((-3760.0, -3720.0, -3680.0)):
        K.place(m, 'me_hanging_clothes_sweater_brown', x, 2288.0, z=F + 38.0 + (k % 2) * 3.0, yaw=0.0, id='by_wash_%d' % k, layer='by_dress')


def stash(m):
    """the Zero Kings' stash in the north-east corner: a steel footlocker, three crates and a pile of spray cans, one CYAN (Top to Bottom's can, static)"""
    K.layer(m, 'dress')
    sx, sy = -3040.0, 2520.0
    K.rbox([sx - 28.0, sy - 14.0, F, sx + 18.0, sy + 14.0, F + 18.0], MAT['hrt_green'], c=1.0)
    K.rbox([sx - 29.0, sy - 15.0, F + 18.0, sx + 19.0, sy + 15.0, F + 21.0], MAT['steel_d'], c=0.6)
    K.rbox([sx - 4.0, sy - 15.4, F + 8.0, sx + 4.0, sy - 14.6, F + 13.0], MAT['brass'], c=0.2)
    K.clip(m, [sx - 29.0, sy - 15.0, F, sx + 19.0, sy + 15.0, F + 21.0], id='by_stash_clip', layer='by_joinery')
    cyan = C.own_material(m, 'by_cyan', PAINT['cyan'], gloss=0.5, layer='by_dress')
    mag = C.own_material(m, 'by_mag', PAINT['mag'], gloss=0.5, layer='by_dress')
    yel = C.own_material(m, 'by_yel', PAINT['yel'], gloss=0.5, layer='by_dress')
    for k, (dx, dy, mt) in enumerate(((-12.0, 0.0, cyan), (-3.0, 4.0, mag), (5.0, -4.0, yel), (12.0, 3.0, mag), (-20.0, 6.0, yel))):
        zz = F + 21.0
        K.soup.add(MT(mt), lathe(sx + dx, sy + dy, zz, [(2.1, 0.0), (2.1, 5.8), (1.4, 6.4)], sides=10, axis='z'))
        K.soup.add(MAT['alu'], lathe(sx + dx, sy + dy, zz + 6.3, [(1.0, 0.0), (1.0, 0.8)], sides=8, axis='z'))
    # the CYAN can stands alone, tall, on the locker's lid: the can the quest wants (a larger can)
    # (minute 23:57, modules/egg.gsc: the Kings' can is a script model that the players take; the baked tall can is gone. Its place is the marker egg_can, the locker lid z +21)
    B.marker(m, 'egg_can', (sx - 12.0, sy - 6.0, F), name='kings_last_can', yaw=270.0, layer='by_gameplay', id='by_marker_egg_can')
    K.place(m, 'p7_crate_wood_01_short', sx - 52.0, sy + 6.0, yaw=10.0, z=F, id='by_stash_crate_a', clip=True)
    K.place(m, 'crate_wood_closed_iw6', sx - 54.0, sy + 28.0, yaw=80.0, z=F, id='by_stash_crate_b', clip=True)
    K.place(m, 'ammo_crate_01_dust', sx - 28.0, sy + 36.0, yaw=0.0, z=F, id='by_stash_crate_c', clip=True)
    B.marker(m, 'zk_stash', (sx - 12.0, sy - 6.0, F + 30.0), name='by_cyan_can', layer='by_dress', id='by_marker_stash')


def MT(mat):
    return mat


def east_wall(m):
    """the east wall of the camp: Sour Grudges at (-3040, 2200), the shotgun buy at (-3006, 1800), pipes and the water main; cables"""
    K.layer(m, 'dress')
    # a water main along the east wall at z -300 with two valves and a drip stain
    C.W.pipe_h(K, 'y', XE - 10.0, 1600.0, 2570.0, F + 122.0, 3.0, mat='rust', collars=True)
    for y in (1700.0, 2050.0, 2420.0):
        K.soup.add(MAT['redp'], lathe(XE - 10.0, y, F + 125.0, [(4.0, 0.0), (4.0, 2.0)], sides=10, axis='z'))
    K.place(m, 'zom_machinery_generator_portable_01', XE - 22.0, 2330.0, yaw=180.0, z=F, id='by_generator', clip=True)
    K.place(m, 'p7_shelf_industrial_gray_48', XE - 22.0, 1910.0, yaw=180.0, z=F, id='by_shelf_e', clip=True)
    for k, (mdl, x, y, z) in enumerate((('container_cardboard_chinese_01', XE - 22.0, 1904.0, F + 36.0), ('p7_box_cardboard_c_closed', XE - 22.0, 1920.0, F + 36.0))):
        K.place(m, mdl, x, y, z=z, yaw=R_yaw(k), id='by_shelf_item_%d' % k, layer='by_dress')


# F1 (3 Dec 2026): the litter scatter must not depend on the shared NC.PARTS dict, which every other module grows at import (exch_stair.py's SS1 change added `bucket_plastic` and others:
# the pool then drew a different scatter, and a clipped barrel stood in z_wall_w's way: by_reach_b 5/5 in integ9, 4/5 in integ10). These are the footprints (x, y mins and maxs) the scatter
# of integ9 saw; a pool model not listed here (bucket_plastic) is drawn and skipped, as before. The scatter is the same whatever else is imported.
LITTER_PARTS = {"com_barrel_black_dirt_havok": ((-14.52, -14.52), (14.52, 14.52)), "com_barrel_tan_rust": ((-14.52, -14.52), (14.52, 14.52)), "com_barrel_white_rust": ((-14.52, -14.52), (14.52, 14.52)),
    "p7_box_cardboard_a_closed": ((-16.22, -20.94), (15.91, 20.95)), "p7_box_cardboard_d_closed": ((-10.35, -13.08), (10.35, 13.02)), "com_cardboardbox02": ((-21.751, -17.455), (21.751, 17.485)),
    "cp_disco_trash_pile_02": ((0.0, -80.0), (79.0, 80.0)), "com_trashbag2_black": ((-18.24, -15.72), (18.66, 14.84)), "com_trashbag2_green": ((-16.88, -14.7), (16.88, 14.7)),
    "p7_debris_asphalt_and_dirt_pile": ((-34.083, -30.633), (34.083, 30.633)), "com_asphalt_rubble_debris_01": ((-18.73, -20.1), (18.95, 14.83)), "misc_duffelbag_02": ((-9.55, -9.68), (9.84, 12.47)),
    "com_janitor_bucket_mop_iw6": ((-9.46, -15.69), (9.46, 11.98)), "p7_food_sack_potato_01": ((-7.583, -14.147), (7.583, 14.147)), "food_trash_bag_chips_01": ((-5.331, -3.187), (4.225, 4.415)),
    "p7_debris_plywood_4x8_cracked_white": ((-24.0, -48.0), (24.0, 48.0)), "dns_sandbag01_singlebent_iw6": ((-10.62, -7.91), (10.62, 7.91)), "ground_wires_01_multicolored": ((-254.971, -23.31), (4.538, 64.074))}


def litter_camp(m):
    """what 22 years of squatters leave: scattered stock props on a seeded scatter, clear of the lanes (the carriage's walkway y 1220..1440, x -3600..-3000, and the door mouths)"""
    K.layer(m, 'dress')
    R = NC.rng(1985)
    keep_out = [(-3640.0, 2470.0, -3520.0, 2584.0), (-3770.0, 1750.0, -3730.0, 2010.0), (XE - 90.0, 1760.0, XE, 1840.0), (XE - 90.0, 2160.0, XE, 2240.0), (XE - 150.0, 1980.0, XE, 2080.0), (-3260.0, 2440.0, -3100.0, 2584.0), (-3480.0, 2000.0, -3440.0, 2100.0)]
    pool = ['com_barrel_black_dirt_havok', 'com_barrel_tan_rust', 'com_barrel_white_rust', 'p7_box_cardboard_a_closed', 'p7_box_cardboard_d_closed', 'com_cardboardbox02', 'cp_disco_trash_pile_02',
            'com_trashbag2_black', 'com_trashbag2_green', 'p7_debris_asphalt_and_dirt_pile', 'com_asphalt_rubble_debris_01', 'misc_duffelbag_02', 'bucket_plastic', 'com_janitor_bucket_mop_iw6',
            'p7_food_sack_potato_01', 'food_trash_bag_chips_01', 'p7_debris_plywood_4x8_cracked_white', 'dns_sandbag01_singlebent_iw6', 'ground_wires_01_multicolored']
    placed = []
    n = 0
    for _ in range(400):
        x, y = R.uniform(XW + 30.0, XE - 24.0), R.uniform(1620.0, YN - 28.0)
        if any(a <= x <= c and b <= y <= d for a, b, c, d in keep_out):
            continue
        mdl = R.choice(pool)
        p = LITTER_PARTS.get(mdl)
        if not p:
            continue
        rad = max(p[1][0] - p[0][0], p[1][1] - p[0][1]) / 2.0 + 14.0
        if any((x - qx) ** 2 + (y - qy) ** 2 < (rad + qr) ** 2 for qx, qy, qr in placed + AVOID):
            continue
        if x < XW + 70.0 or x > XE - 70.0 or y > YN - 70.0 or y < 1660.0 or R.random() < 0.15:      # most of it against the walls
            pass
        else:
            if R.random() < 0.55:
                continue
        K.place(m, mdl, x, y, yaw=R.uniform(0, 360), z=F, id=K.nid('by_litter'), clip=(mdl.startswith('com_barrel') or 'crate' in mdl or 'box' in mdl) or None)
        placed.append((x, y, rad))
        n += 1
        if n >= 70:
            break
    REPORT['litter'] = n


AVOID = []        # circles (x, y, r) of what the other functions put down: filled by build()


def strip_dress(m):
    """the tunnel strip: cables along the south wall, a ballast heap and a fallen section of roof under the ceiling spawner, a drain, a hand cart, bulkheads, a dead signal"""
    K.layer(m, 'dress')
    for yy, z in ((1226.0, F + 190.0), (1233.0, F + 178.0), (1240.0, F + 200.0)):
        K.rbox([XE, yy, z, XPORT, yy + 2.2, z + 2.2], MAT['black'], c=0.2)
    for x in (-2960.0, -2860.0, -2760.0, -2660.0, -2560.0, -2470.0):
        K.rbox([x - 1.0, 1224.0, F + 170.0, x + 1.0, 1227.0, F + 204.0], MAT['steel_d'], c=0.2)
    # the roof fall under the spawner: a heap of brick and slab, the hole above (a dark box in the roof with hanging cables)
    K.place(m, 'cp_town_dirt_pile_01', -2900.0, 1262.0, yaw=20.0, z=F, id='by_fall_pile', layer='by_dress')
    K.place(m, 'debris_concrete_rubble_sm_11', -2930.0, 1250.0, yaw=60.0, z=F, id='by_fall_a', layer='by_dress')
    K.place(m, 'com_asphalt_rubble_debris_01', -2868.0, 1282.0, yaw=210.0, z=F, id='by_fall_b', layer='by_dress')
    K.rbox([-2940.0, 1236.0, ROOF - 0.5, -2860.0, 1292.0, ROOF + 0.3], MAT['black'], c=0.2)
    for k, (dx, dy) in enumerate(((-2930.0, 1246.0), (-2900.0, 1280.0), (-2870.0, 1258.0))):
        K.rbox([dx - 0.6, dy - 0.6, ROOF - 40.0 - 14.0 * k, dx + 0.6, dy + 0.6, ROOF], MAT['black'], c=0.1)
    K.place(m, 'com_wheelbarrow', -2720.0, 1260.0, yaw=70.0, z=F, id='by_barrow', layer='by_dress')
    K.place(m, 'cp_disco_trash_pile_01', -2640.0, 1560.0, yaw=0.0, z=F, id='by_strip_trash', layer='by_dress')
    K.place(m, 'cp_disco_street_barricade', -2490.0, 1300.0, yaw=90.0, z=F, id='by_strip_barricade', clip=True)
    K.place(m, 'sign_wet_floor', -2530.0, 1340.0, yaw=200.0, z=F, id='by_strip_sign', layer='by_dress')
    B.decal(m, material='w/concrete_stain_01_dec_wet', at=(-2760.0, 1228.0, F + 60.0), normal=(0.0, 1.0, 0.0), size=(120.0, 70.0), layer='by_dress', id='by_stain_s') if False else None


def decals(m):
    """stock stain decals on the floors and walls and our own paint splatters under the booth and the trestles"""
    K.layer(m, 'dress')
    R = NC.rng(1986)
    n = 0
    for k in range(22):
        x, y = R.uniform(XW + 40.0, XE - 40.0), R.uniform(1650.0, YN - 40.0)
        mat = ('w/dirt_water_stain_01', 'w/asphalt_flooring_stain_01', 'w/sov_scuff_marks_01', 'w/sdf_decal_grunge_oil_stain_01')[k % 4]
        s_ = R.uniform(70.0, 150.0)
        B.decal(m, material=mat, at=(x, y, F), normal=(0, 0, 1), size=(s_, s_ * R.uniform(0.6, 1.0)), rot=R.uniform(0, 360), layer='by_dress', id='by_dec_%d' % k)
        n += 1
    for k in range(10):
        x, y = R.uniform(XPORT + 40.0, XE - 20.0), R.uniform(1230.0, 1420.0)
        B.decal(m, material=('w/dirt_water_stain_01', 'w/asphalt_flooring_stain_01')[k % 2], at=(x, y, F), normal=(0, 0, 1), size=(90.0, 70.0), rot=R.uniform(0, 360), layer='by_dress', id='by_dec_s%d' % k)
        n += 1
    for k, (x, y, nm, rgb) in enumerate(((-3720.0, 1680.0, 'splat_hrt', (28, 92, 62)), (-3690.0, 1640.0, 'splat_cream', (232, 220, 184)), (-3760.0, 1710.0, 'splat_mag', (220, 40, 140)),
                                          (-3480.0, 1700.0, 'splat_cream', (232, 220, 184)), (-3250.0, 1708.0, 'splat_hrt', (28, 92, 62)), (-3350.0, 1740.0, 'splat_cyan', (30, 205, 225)),
                                          (-3300.0, 1630.0, 'splat_mag', (220, 40, 140)), (-3560.0, 1660.0, 'splat_cyan', (30, 205, 225)))):
        B.decal(m, image=C.splat_png(nm, rgb, seed=k + 3), at=(x, y, F), normal=(0, 0, 1), size=(50.0 + 6.0 * (k % 3), 50.0), rot=R.uniform(0, 360), layer='by_dress', id='by_splat_%d' % k)
        n += 1
    # soot over the fire circle's ceiling and drips down the walls
    B.decal(m, material='w/dirt_water_stain_01', at=(-3460.0, 2050.0, CC), normal=(0, 0, -1), size=(170.0, 170.0), rot=20.0, layer='by_dress', id='by_soot_fire')
    for k, (x, z) in enumerate(((-3200.0, F + 190.0), (-3620.0, F + 210.0), (-3050.0, F + 230.0))):
        B.decal(m, material='w/dirt_water_stain_01', at=(x, YN - 0.5, z), normal=(0, -1, 0), size=(90.0, 120.0), layer='by_dress', id='by_wallstain_%d' % k)
    REPORT['decals'] = n + 4


def lights(m):
    K.layer(m, 'lights')
    # strip: two cage bulkheads (the Cordon crew's), amber, one dead (model only)
    B.fixture(m, 'bulkhead', (-2560.0, PT.Y0 + 0.5, F + 190.0), 90.0, kelvin=2200, intensity=0.9, radius=1.2, group='emergency', bake='baked', zone='boneyard', layer='by_lights', id='by_bulkhead_a')
    B.fixture(m, 'bulkhead', (-2940.0, PT.Y0 + 0.5, F + 190.0), 90.0, kelvin=2000, intensity=0.8, radius=1.2, group='emergency', bake='baked', zone='boneyard', layer='by_lights', id='by_bulkhead_b')
    B.fixture(m, 'emergency_wall', (-2540.0, PT.Y1 - 0.5, F + 150.0), 270.0, group='emergency', bake='baked', zone='boneyard', layer='by_lights', id='by_emergency_portal')
    # the stolen lamps: three strings of bulbs: carriage to the west wall, across the fire circle, along the mural wall
    for k, (a, b, z) in enumerate((((-3500.0, 1580.0, F + 175.0), (-3150.0, 1580.0, F + 175.0), 0), ((-3780.0, 2050.0, F + 200.0), (-3200.0, 2050.0, F + 205.0), 0), ((-3790.0, 1770.0, F + 215.0), (-3790.0, 2000.0, F + 215.0), 0))):
        mid = [(a[i] + b[i]) / 2.0 for i in range(3)]
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        B.fixture(m, 'string_bulbs', mid, yaw, kelvin=2400, intensity=1.0, radius=1.1, group='power', bake='baked', zone='boneyard', layer='by_lights', id='by_string_%d' % k)
    B.fixture(m, 'string_bulbs', (-3250.0, 2320.0, F + 210.0), 0.0, kelvin=2400, intensity=1.0, radius=1.1, group='power', bake='baked', zone='boneyard', layer='by_lights', id='by_string_3')
    B.fixture(m, 'string_bulbs', (-3380.0, 2540.0, F + 200.0), 0.0, kelvin=2400, intensity=0.9, radius=1.1, group='power', bake='baked', zone='boneyard', layer='by_lights', id='by_string_4')
    # fires: the barrel in the circle, a second by the booth, a third at the stash (the fire is the light of the room before the power)
    # integ17 (3 Dec 2026): the barrel fire (k 0) 1.3 -> 1.0, the zone level back to integ15's -1.25 (light_rules.ZONE_LIGHT_LEVEL). integ16: by_east clipped 3.76 % on the
    # cable spool 52 units from this fire (its light there is about 100 times a string bulb's). integ16's p50 drop (0.1178 -> 0.0887) was one frame: by_mural4 0.296 -> 0.046,
    # shot while this light (group flicker: an unbaked runtime light that stutters) was off; the other nine frames moved as the -1/8 stop predicted (within 8 %). Model from the
    # integ15 and integ16 frames: clip 0.405 %, p50 0.116 with the fire on in by_mural4, 0.093 with it off (pass: 0.09-0.13, clip <= 0.5 %).
    FIRE_I = (1.0, 0.7, 0.7)
    for k, (x, y) in enumerate(((-3460.0, 2050.0), (-3680.0, 1700.0), (-3060.0, 2500.0))):
        B.light(m, (x, y, F + 44.0), color=(1.0, 0.52, 0.2), radius=360.0 if k == 0 else 240.0, intensity=FIRE_I[k], group='flicker' if k == 0 else 'emergency', zone='boneyard', layer='by_lights', id='by_fire_light_%d' % k)
    B.fixture(m, 'lantern', (-3355.0, 1700.0, F + 35.0), 0.0, kelvin=2200, intensity=0.9, radius=0.9, bake='baked', zone='boneyard', layer='by_lights', id='by_lantern_trestle')
    B.fixture(m, 'lantern', (-3700.0, 2470.0, F + 14.0), 0.0, kelvin=2200, intensity=0.8, radius=0.8, bake='baked', zone='boneyard', layer='by_lights', id='by_lantern_bed')
    B.fixture(m, 'emergency_beacon', (-3330.0, 1340.0, F), 0.0, group='emergency', bake='baked', zone='boneyard', layer='by_lights', id='by_beacon_elbow')
    # the murals' own light: two spots from the string poles (a fixture each)
    B.fixture(m, 'spot_can', (-3730.0, 1880.0, CC), 270.0, kelvin=3000, intensity=0.7, radius=1.0, group='power', bake='baked', zone='boneyard', layer='by_lights', id='by_spot_mural4')
    B.fixture(m, 'spot_can', (-3320.0, 2500.0, CC), 270.0, kelvin=3000, intensity=0.7, radius=1.0, group='power', bake='baked', zone='boneyard', layer='by_lights', id='by_spot_mural5')


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'boneyard', [XW, YS - 8.0, F - 16.0, -2400.0, YN + 6.0, CC + 14.0], probe=[0.52, 0.40, 0.30, 0.55], layer='by_gameplay', id='zone_boneyard')
    B.door(m, 'd_boneyard_gate', [XPORT, D8[0], F, XPORT + WT, D8[1], D8[3]], 1250, zones=['platform_a', 'boneyard'], layer='by_gameplay', id='door_D8')
    B.door(m, 'd_boneyard_parlour', [D9[0], YN, F, D9[1], YN + WT, D9[3]], 1250, zones=['boneyard', 'parlour'], layer='by_gameplay', id='door_D9')
    B.wallbuy(m, (XE - 6.0, 1800.0, F), 'shotgun', 1000, 180.0, layer='by_gameplay', id='by_buy_shotgun')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('shotgun'), at=(XE - 0.8, 1800.0, F + 66.0), normal=(-1.0, 0.0, 0.0), size=(80.0, 40.0), layer='by_gameplay', id='by_chalk_shotgun')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    sp = [('by_spawn_track_a', (-2760.0, 1488.0, F), 180.0, 'ground'), ('by_spawn_strip_s', (-2960.0, 1300.0, F), 0.0, 'ground'),
          ('by_spawn_car_w', (-3560.0, 1380.0, F), 0.0, 'ground'), ('by_spawn_car_e', (-3110.0, 1500.0, F), 0.0, 'ground'),
          ('by_spawn_camp_a', (-3700.0, 1830.0, F), 0.0, 'ground'), ('by_spawn_camp_b', (-3150.0, 2420.0, F), 270.0, 'ground'),
          ('by_spawn_wall_w', (XW + 54.0, 2150.0, F), 0.0, 'wall'), ('by_spawn_wall_e', (XE - 54.0, 2030.0, F), 180.0, 'wall'), ('by_spawn_wall_n', (-3180.0, YN - 54.0, F), 270.0, 'wall'),
          ('by_spawn_roof', (-2900.0, 1262.0, ROOF), 270.0, 'ceiling')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='by_gameplay', id=idn)
    for (x0, y0, x1, y1) in ((XW + 0.3, 2130.0, XW + 1.4, 2170.0), (XE - 1.4, 2010.0, XE - 0.3, 2050.0), (-3200.0, YN - 1.4, -3160.0, YN - 0.3)):
        K.rbox([x0, y0, F + 4.0, x1, y1, F + 50.0], MAT['black'], c=0.3)
    REPORT['spawners'] = [s[0] for s in sp]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('by_portal', (-2440.0, 1420.0, F + 62.0), 180.0, 2.0), ('by_strip', (-2480.0, 1300.0, F + 62.0), 175.0, 2.0), ('by_carriage', (-3050.0, 1300.0, F + 62.0), 168.0, 3.0),
            ('by_elbow', (-3040.0, 1240.0, F + 62.0), 130.0, 4.0), ('by_camp_s', (-3060.0, 1600.0, F + 62.0), 135.0, 4.0), ('by_fire', (-3100.0, 2500.0, F + 62.0), 235.0, 5.0),
            ('by_mural4', (-3300.0, 1880.0, F + 62.0), 180.0, 2.0), ('by_mural5', (-3320.0, 1980.0, F + 62.0), 90.0, 4.0), ('by_hole', (-3584.0, 2400.0, F + 62.0), 90.0, 2.0),
            ('by_east', (-3500.0, 2000.0, F + 62.0), 0.0, 3.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id='cam_' + nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    K.layer(m, 'shell')
    # the old west stub of the base's tunnel (x -4000..-3600, y 1376..1584) is outside the removed room's box: cut here (render, collision, navigation)
    B.replace(m, box=[-4010.0, 1370.0, -420.0, -3600.0, 1585.0, -60.0], what=['render', 'collision', 'nav'], layer='by_shell', id='by_cut_stub')
    # the platform sections' own props that stand in D8's mouth (the check's DOOR_MOUTH_BLOCKED): removed from the document, they are other layers' objects
    gone = []
    for o in m.query(box=[-2498.0, 1392.0, -400.0, -2318.0, 1584.0, -150.0], kind='prop'):
        if not m.layer_of(o['id']).startswith('by_'):
            gone.append(o['id'])
    for i in gone:
        m.remove(i)
    REPORT['mouth_props_removed'] = gone
    # what the base left of its old north-south leg (a wall near x -3600 whose triangles' centres lie outside the removed room's box): the whole camp footprint is cut
    B.replace(m, box=[-3810.0, 1560.0, -420.0, -2990.0, 2610.0, -20.0], what=['render', 'collision', 'nav'], layer='by_shell', id='by_cut_camp')
    floors(m)
    lining_strip(m)
    walls(m)
    hole_d9(m)
    gate_d8(m)
    track(m)
    carriage(m)
    mural_art(m)
    paint_shop(m)
    fire_circle(m)
    bedding(m)
    stash(m)
    east_wall(m)
    AVOID.extend([(-3330.0, 1488.0, 220.0), (-3460.0, 2050.0, 70.0), (-3355.0, 1720.0, 90.0), (-3720.0, 2420.0, 120.0), (XE - 30.0, 2200.0, 70.0), (XE - 30.0, 1800.0, 60.0), (-3584.0, 2540.0, 90.0),
                  (-3650.0, 1670.0, 100.0), (-3040.0, 2510.0, 80.0), (-3700.0, 1830.0, 40.0), (-3150.0, 2420.0, 40.0)])
    litter_camp(m)
    strip_dress(m)
    decals(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='by_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
