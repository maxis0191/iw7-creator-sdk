r"""west_vault: the Bellows Vault (bible zone 17), Vayle's blower hall that drives the Capsule Post's tubes (worker S-W, 1 Dec 2026; W1-WEST.md).

    called by station_doc.build:  west_vault.build(m)

Box x -5000..-3800, y 2400..3600, floor -384, ceiling 256 (640 high); the dividing wall to the Parlour (x -3816..-3800) is the Parlour's, D10 in it (y 2654..2846).
The blower: an iron drum 260 long, 190 radius, axis along x at (-4450, 3000), on a plinth, a spoked wheel on its east face looking at the door, a maker's plate; ducts rise to
the ceiling and run east and west; an organ console on the north side with 16 pipes on the west wall; the grated intake (160 square, in the floor at (-4620, 2740)) with the
Bellows trap's circle (radius 296) inlaid round it and a control pedestal (the trap is a static stand-in: no script, no buy); Lodestar's yellow switchgear and motor on the
south wall east of the lever; the BLOW/DRAW lever at the south wall (x -4250, the marker of sz_post_tubes.LEVER) with a row of six gauges; the gallery (z -128) along the north
wall, x -4900..-4340, reached by a stair from the east along the same wall.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
from west_common import B, P, MAT, copy_get, lathe, obox, strata_face  # noqa: E402
import north_common as NC  # noqa: E402
import hall_body as HB  # noqa: E402

K = NC.Kit('bv', None)
REPORT = K.report
LAYERS = ('bv_shell', 'bv_joinery', 'bv_dress', 'bv_lights', 'bv_gameplay', 'bv_cams')

X0, X1, Y0, Y1 = -5000.0, -3816.0, 2400.0, 3600.0
F, C = -384.0, 256.0
WT = 16.0
D10 = (2654.0, 2846.0, F, F + 240.0)
DRUM = (-4450.0, 3000.0, -124.0)          # centre of the blower drum (x, y, z), axis along x
INTAKE = (-4620.0, 2740.0)
LEVER_X = -4250.0
GAL_Z = -128.0
GAL = (-4900.0, 3490.0, -4340.0, 3590.0)
STAIR_X = (-4340.0, -3836.0)
SPOKE_FACE = -4308.0


def shell(m):
    K.layer(m, 'shell')
    B.floor(m, [X0, Y0, X1, Y1], F, MAT['concrete_d'], id='bv_floor')
    B.ceiling(m, [X0, Y0, X1, Y1], C, MAT['concrete'], id='bv_ceiling')
    B.wall(m, [X0 - WT, Y0 - WT, F - 16.0, X1, Y0, C + 8.0], MAT['brick'], axis='x', mode='collision', id='bv_wall_s')
    B.wall(m, [X0 - WT, Y1, F - 16.0, X1, Y1 + WT, C + 8.0], MAT['brick'], axis='x', mode='collision', id='bv_wall_n')
    B.wall(m, [X0 - WT, Y0, F - 16.0, X0, Y1, C + 8.0], MAT['brick'], axis='y', mode='collision', id='bv_wall_w')
    B.wall(m, [X1, Y0 - WT, F - 16.0, X1 + WT, 2600.0, C + 8.0], MAT['brick'], axis='y', mode='collision', id='bv_wall_e_s')       # the east wall beyond the Parlour's (y 2600..3400 is the Parlour's west wall)
    B.wall(m, [X1, 3400.0, F - 16.0, X1 + WT, Y1 + WT, C + 8.0], MAT['brick'], axis='y', mode='collision', id='bv_wall_e_n')
    # strata of the faces: glazed brick below, riveted iron band, plaster above
    bands = [(F - 20.0, F + 150.0, MAT['brick']), (F + 150.0, F + 164.0, MAT['ironp']), (F + 164.0, C, MAT['concrete_d'])]
    strata_face(K.soup, 'x', Y0 + 0.5, X0, X1, F, C, +1, bands)
    strata_face(K.soup, 'x', Y1 - 0.5, X0, X1, F, C, -1, bands)
    strata_face(K.soup, 'y', X0 + 0.5, Y0, Y1, F, C, +1, bands)
    K.soup.add(MAT['brick'], P.wall_face('y', X1 - 0.5, Y0, Y1, F, C, -1, openings=[(D10[0], D10[1], D10[2], D10[3])]))
    # iron ribs (buttresses) on the long walls every 200, a heavy cornice
    for x in range(-4900, -3850, 200):
        for y0, sg in ((Y0, 1.0), (Y1, -1.0)):
            a, b = (y0, y0 + sg * 14.0) if sg > 0 else (y0 - 14.0, y0)
            if abs(x - LEVER_X) < 80 and sg > 0:
                continue
            K.rbox([x - 7.0, a, F, x + 7.0, b, C - 6.0], MAT['ironp'], c=0.8)
            K.rbox([x - 9.0, a, F + 148.0, x + 9.0, b, F + 166.0], MAT['bronze'], c=0.6)
    K.rbox([X0, Y0, C - 12.0, X1, Y0 + 8.0, C], MAT['ironp'], c=1.0)
    K.rbox([X0, Y1 - 8.0, C - 12.0, X1, Y1, C], MAT['ironp'], c=1.0)
    K.rbox([X0, Y0, C - 12.0, X0 + 8.0, Y1, C], MAT['ironp'], c=1.0)
    # ceiling trusses: iron I-beams across every 150
    for x in range(-4925, -3840, 150):
        K.rbox([x - 4.0, Y0, C - 26.0, x + 4.0, Y1, C - 6.0], MAT['girder'], c=0.6)
        K.rbox([x - 12.0, Y0, C - 8.0, x + 12.0, Y1, C - 6.0], MAT['girder'], c=0.4)


def blower(m):
    K.layer(m, 'joinery')
    cx, cy, cz = DRUM
    # plinth, drum (a 24-sided lathe along x), end rings, a hub, the spoked wheel on the east face
    K.rbox([cx - 190.0, cy - 210.0, F, cx + 140.0, cy + 210.0, F + 62.0], MAT['concrete'], c=2.0)
    K.soup.add(MAT['ironp'], lathe(cx - 130.0, cy, cz, [(176.0, 0.0), (190.0, 10.0), (190.0, 250.0), (176.0, 260.0)], sides=28, axis='x'))
    for dx in (-110.0, 0.0, 110.0):
        K.soup.add(MAT['bronze'], lathe(cx + dx - 3.0, cy, cz, [(193.0, 0.0), (193.0, 6.0)], sides=28, axis='x'))
    K.clip(m, [cx - 175.0, cy - 205.0, F, cx + 135.0, cy + 205.0, cz + 190.0], id='bv_drum_clip', layer='bv_joinery')
    # wheel
    wx = SPOKE_FACE
    K.soup.add(MAT['girder'], lathe(wx - 6.0, cy, cz, [(22.0, 0.0), (22.0, 20.0)], sides=16, axis='x'))
    W.ring_flat  # (kept for the import)
    for i in range(14):
        a = 2 * math.pi * i / 14
        v = (0.0, math.cos(a), math.sin(a))
        c = (wx + 2.0, cy + v[1] * 94.0, cz + v[2] * 94.0)
        obox(K.soup, MAT['ironp'], c, (1.0, 0.0, 0.0), v, (0.0, -v[2], v[1]), 3.0, 78.0, 5.0)
    K.soup.add(MAT['ironp'], _rim(wx, cy, cz, 170.0, 180.0, 14.0))
    for i in range(24):
        a = 2 * math.pi * (i + 0.5) / 24
        K.soup.add(MAT['bronze'], lathe(wx + 8.0, cy + 175.0 * math.cos(a), cz + 175.0 * math.sin(a), [(2.2, 0.0), (2.2, 3.0)], sides=6, axis='x'))
    B.sign(m, text=copy_get('bv_maker', 'THE ATMOSPHERIC' + chr(10) + 'BLOWER NO. 1 - 1893'), at=(cx + 134.0, cy, cz - 118.0), normal=(1.0, 0.0, 0.0), size=(110.0, 30.0), font='bahnschrift',
           color=[0.1, 0.07, 0.03], background=[0.88, 0.78, 0.45], layer='bv_joinery', id='bv_maker_plate')
    # ducts: a square trunk from the drum's top to the ceiling, then east to the Parlour wall and west to the wall (flanged every 128)
    K.rbox([cx - 50.0, cy - 50.0, cz + 190.0, cx + 50.0, cy + 50.0, C - 26.0], MAT['ironp'], c=1.5)
    for xa, xb in ((cx + 50.0, X1 - 4.0), (X0 + 4.0, cx - 50.0)):
        K.rbox([xa, cy - 44.0, C - 130.0, xb, cy + 44.0, C - 34.0], MAT['ironp'], c=1.5)
        n = int(abs(xb - xa) / 128.0)
        for i in range(n + 1):
            x = xa + (xb - xa) * i / max(1, n)
            K.rbox([x - 3.0, cy - 49.0, C - 135.0, x + 3.0, cy + 49.0, C - 29.0], MAT['bronze'], c=0.4)
    K.rbox([cx - 56.0, cy - 56.0, cz + 186.0, cx + 56.0, cy + 56.0, cz + 194.0], MAT['bronze'], c=0.8)
    # the Lodestar graft: yellow motor cage and a coupling on the drum's west end
    K.soup.add(MAT['yellow'], lathe(cx - 160.0, cy, cz, [(60.0, 0.0), (60.0, -80.0)], sides=16, axis='x'))
    K.rbox([cx - 242.0, cy - 70.0, F + 62.0, cx - 150.0, cy + 70.0, F + 80.0], MAT['hazardy'], c=1.0)


def _rim(x, cy, cz, r0, r1, w):
    tris = []
    n = 28
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n

        def pt(r, a, dx):
            return (x + dx, cy + r * math.cos(a), cz + r * math.sin(a))
        o0, o1, i0, i1 = pt(r1, a0, 0.0), pt(r1, a1, 0.0), pt(r0, a0, 0.0), pt(r0, a1, 0.0)
        p0, p1, q0, q1 = pt(r1, a0, w), pt(r1, a1, w), pt(r0, a0, w), pt(r0, a1, w)
        seg = [[o0, o1, p1], [o0, p1, p0], [i0, q0, q1], [i0, q1, i1], [o0, i0, i1], [o0, i1, o1], [p0, p1, q1], [p0, q1, q0]]
        mid = [(o0[k] + o1[k] + i0[k] + i1[k] + p0[k] + p1[k] + q0[k] + q1[k]) / 8.0 for k in range(3)]
        tris += P._outward(seg, mid)
    return tris


def organ(m):
    """the organ console on the north side of the drum and its pipes fanning up the west wall"""
    K.layer(m, 'joinery')
    cx, cy = -4180.0, 3440.0
    K.rbox([cx - 50.0, cy - 24.0, F, cx + 50.0, cy + 24.0, F + 54.0], MAT['walnut'], c=1.5)
    K.rbox([cx - 50.0, cy - 30.0, F + 54.0, cx + 50.0, cy - 6.0, F + 62.0], MAT['walnut2'], c=1.0)
    for k in range(18):
        K.rbox([cx - 44.0 + k * 5.0, cy - 29.0, F + 62.0, cx - 40.0 + k * 5.0, cy - 12.0, F + 64.0], MAT['white'] if k % 3 else MAT['black'], c=0.1)
    for k in range(8):
        K.soup.add(MAT['brass'], lathe(cx - 40.0 + k * 11.0, cy + 8.0, F + 62.0, [(2.4, 0.0), (2.4, 28.0)], sides=8, axis='z'))
    K.rbox([cx - 50.0, cy + 10.0, F + 62.0, cx + 50.0, cy + 24.0, F + 130.0], MAT['walnut'], c=1.5)
    K.clip(m, [cx - 52.0, cy - 32.0, F, cx + 52.0, cy + 26.0, F + 130.0], id='bv_organ_clip', layer='bv_joinery')
    K.place(m, 'cp_disco_bar_stool_01', cx, cy - 44.0, yaw=90.0, z=F, id='bv_organ_stool', layer='bv_dress')
    # the pipes: 16, graded in height and radius, along the west wall (y 2540..3380), the last three bent into the ceiling
    for k in range(16):
        y = 2560.0 + k * 52.0
        h = 150.0 + 180.0 * math.sin(math.pi * k / 15.0)
        r = 7.0 + 4.0 * math.sin(math.pi * k / 15.0)
        W.pipe_v(K, X0 + 22.0, y, F + 4.0, F + h, r, mat='brass')
        K.soup.add(MAT['brass'], lathe(X0 + 22.0, y, F + h, [(r, 0.0), (r * 1.7, 12.0)], sides=12, axis='z'))
        K.rbox([X0 + 0.6, y - 2.0, F + 90.0, X0 + 22.0 - r + 1.0, y + 2.0, F + 94.0], MAT['ironp'], c=0.3)
    K.rbox([X0 + 0.5, 2530.0, F + 4.0, X0 + 40.0, 3400.0, F + 10.0], MAT['ironp'], c=1.0)
    K.clip(m, [X0 - 2.0, 2530.0, F, X0 + 36.0, 3400.0, F + 100.0], id='bv_pipes_clip', layer='bv_joinery')       # flush to the wall: the 8 unit slot between them was a standing place no body fits (WALKABLE_OFF_NAV, integ check)
    # the tube mouth on the north-west wall: an iron ring in the wall, a dark bore (a spawner comes out of it)
    K.soup.add(MAT['ironp'], lathe(X0 + 0.5, 3470.0, F + 70.0, [(48.0, 0.0), (48.0, 8.0)], sides=20, axis='x'))
    K.soup.add(MAT['black'], lathe(X0 + 8.4, 3470.0, F + 70.0, [(38.0, 0.0), (38.0, 0.4)], sides=20, axis='x'))
    B.sign(m, text=copy_get('bv_mural', 'ZERO KINGS HEAR THE HUM'), at=(X0 + 0.8, 3200.0, F + 190.0), normal=(1.0, 0.0, 0.0), size=(150.0, 36.0), font='impact', color=[0.2, 0.95, 0.9], background=[0.05, 0.08, 0.1],
           layer='bv_joinery', id='bv_mural_text')


def intake(m):
    K.layer(m, 'joinery')
    ix, iy = INTAKE
    z = F + 0.6
    K.rbox([ix - 80.0, iy - 80.0, F, ix + 80.0, iy + 80.0, z], MAT['black'], c=0.2)
    for k in range(17):
        d = -76.0 + k * 9.5
        K.rbox([ix + d - 1.6, iy - 78.0, z, ix + d + 1.6, iy + 78.0, z + 2.6], MAT['ironp'], c=0.3)
    for zz in (-78.0, -39.0, 0.0, 39.0, 76.0):
        K.rbox([ix - 80.0, iy + zz - 2.0, z, ix + 80.0, iy + zz + 2.0, z + 3.4], MAT['ironp'], c=0.3)
    K.rbox([ix - 84.0, iy - 84.0, F, ix + 84.0, iy - 80.0, z + 4.0], MAT['bronze'], c=0.4)
    K.rbox([ix - 84.0, iy + 80.0, F, ix + 84.0, iy + 84.0, z + 4.0], MAT['bronze'], c=0.4)
    K.rbox([ix - 84.0, iy - 80.0, F, ix - 80.0, iy + 80.0, z + 4.0], MAT['bronze'], c=0.4)
    K.rbox([ix + 80.0, iy - 80.0, F, ix + 84.0, iy + 80.0, z + 4.0], MAT['bronze'], c=0.4)
    W.ring_flat(K.soup, ix, iy, F + 0.1, 292.0, 300.0, 0.7, MAT['yellow'])           # the circle of the Bellows trap (radius 296), a hazard inlay
    W.ring_flat(K.soup, ix, iy, F + 0.1, 100.0, 104.0, 0.7, MAT['brass'])
    B.sign(m, text=copy_get('bv_intake', 'DANGER: SUCTION INTAKE'), at=(ix, iy - 106.0, F + 0.9), normal=(0.0, 0.0, 1.0), size=(70.0, 10.0), font='impact', color=[0.1, 0.1, 0.1], background=[0.95, 0.8, 0.1],
           layer='bv_joinery', id='bv_sign_intake')
    # the Bellows trap's control pedestal (static stand-in: no script, no purchase), on the south wall at the circle's edge
    px, py = -4420.0, Y0 + 20.0
    K.rbox([px - 18.0, py - 14.0, F, px + 18.0, py + 14.0, F + 48.0], MAT['ironp'], c=1.0)
    K.rbox([px - 20.0, py - 16.0, F + 48.0, px + 20.0, py + 12.0, F + 54.0], MAT['bronze'], c=0.8)
    K.soup.add(MAT['redp'], lathe(px, py - 4.0, F + 54.0, [(7.0, 0.0), (7.0, 8.0), (5.0, 11.0)], sides=12, axis='z'))
    K.clip(m, [px - 20.0, py - 16.0, F, px + 20.0, py + 14.0, F + 56.0], id='bv_trap_clip', layer='bv_joinery')
    B.sign(m, text=copy_get('bv_trap', 'INTAKE OVERRIDE - STAND CLEAR'), at=(px, py - 16.4, F + 38.0), normal=(0.0, -1.0, 0.0), size=(44.0, 8.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.5, 0.05, 0.05], layer='bv_joinery', id='bv_trap_plate')


def lever_wall(m):
    """the lever's wall: a wide cast panel, six gauges, BLOW and DRAW plates, a lamp; the lever and its handle are the Capsule Post's own (marker BELLOWS)"""
    K.layer(m, 'joinery')
    K.rbox([LEVER_X - 96.0, Y0, F + 20.0, LEVER_X + 96.0, Y0 + 5.0, F + 170.0], MAT['ironp'], c=1.0)
    for x in (LEVER_X - 96.0, LEVER_X + 90.0):
        K.rbox([x, Y0, F, x + 6.0, Y0 + 7.0, F + 176.0], MAT['bronze'], c=0.8)
    K.rbox([LEVER_X - 96.0, Y0, F + 170.0, LEVER_X + 96.0, Y0 + 7.0, F + 178.0], MAT['bronze'], c=0.8)
    for k in range(6):
        x = LEVER_X - 80.0 + k * 32.0
        W.gauge(K, m, x, Y0 + 5.0, F + 150.0 if k % 2 else F + 128.0, 'y+', 11.0, copy_get('bv_gauge_title', 'PRESSURE'), copy_get('bv_gauge_unit', 'IN. HG'), 'bv_gauge_%d' % k)
    B.sign(m, text=copy_get('bv_lever', 'MAIN AIRFLOW REVERSER'), at=(LEVER_X, Y0 + 5.4, F + 183.0 - 4.0), normal=(0.0, 1.0, 0.0), size=(160.0, 9.0), font='bahnschrift', color=[0.1, 0.07, 0.03],
           background=[0.88, 0.78, 0.45], layer='bv_joinery', id='bv_lever_plate')
    B.sign(m, text=copy_get('bv_blow', 'BLOW'), at=(LEVER_X - 62.0, Y0 + 5.4, F + 56.0), normal=(0.0, 1.0, 0.0), size=(30.0, 9.0), font='impact', color=[0.95, 0.94, 0.88], background=[0.1, 0.35, 0.15],
           layer='bv_joinery', id='bv_blow_plate')
    B.sign(m, text=copy_get('bv_draw', 'DRAW'), at=(LEVER_X + 62.0, Y0 + 5.4, F + 56.0), normal=(0.0, 1.0, 0.0), size=(30.0, 9.0), font='impact', color=[0.95, 0.94, 0.88], background=[0.5, 0.1, 0.05],
           layer='bv_joinery', id='bv_draw_plate')
    # Lodestar's switchgear grafted onto the same wall, east of the lever: three yellow cabinets, a cable ladder, a floor hazard strip
    for k in range(3):
        x = -4120.0 + k * 66.0
        K.rbox([x, Y0 + 3.0, F, x + 58.0, Y0 + 40.0, F + 112.0], MAT['hazardy'], c=1.2)
        K.rbox([x + 4.0, Y0 + 40.0, F + 70.0, x + 54.0, Y0 + 41.0, F + 104.0], MAT['black'], c=0.2)
        K.soup.add(MAT['redp'], lathe(x + 29.0, Y0 + 41.0, F + 40.0, [(5.0, 0.0), (5.0, 2.0)], sides=10, axis='y'))
    K.clip(m, [-4120.0, Y0, F, -3924.0, Y0 + 42.0, F + 112.0], id='bv_switch_clip', layer='bv_joinery')
    B.sign(m, text=copy_get('bv_switchgear', 'LODESTAR AUX POWER - 415V'), at=(-4022.0, Y0 + 42.0, F + 124.0), normal=(0.0, 1.0, 0.0), size=(140.0, 12.0), font='impact', color=[0.1, 0.1, 0.1],
           background=[0.95, 0.8, 0.1], layer='bv_joinery', id='bv_sign_switch')
    K.rbox([-4130.0, Y0 + 3.0, F + 150.0, -3830.0, Y0 + 11.0, F + 158.0], MAT['steel2'], c=0.5)
    K.place(m, 'cable_tray_wires_straight', -3980.0, Y0 + 8.0, yaw=0.0, z=F + 160.0, id='bv_cabletray', layer='bv_dress')
    K.rbox([-4130.0, Y0 + 44.0, F, -3830.0, Y0 + 48.0, F + 0.8], MAT['hazard'], c=0.1)


def gallery(m):
    """the gallery along the north wall at z -128 and its stair (from the east, along the wall): deck, side rail, posts; the stair is the stock construction"""
    K.layer(m, 'joinery')
    x0, y0, x1, y1 = GAL
    B.floor(m, [x0, y0, x1, y1], GAL_Z, MAT['steel'], id='bv_gallery_deck')
    steps = int((GAL_Z - F) / 8.0)
    B.stair(m, (STAIR_X[1], 3550.0, F), 180.0, steps, 8.0, 16.0, MAT['steel'], width=80.0, name='bv_gallery_stair', layer='bv_shell', id='bv_gallery_stair')
    # the stair climbs west from x -3836 for steps*16 = 512 units: it meets the deck at x -4348
    K.rbox([x0, y0 - 2.0, GAL_Z - 14.0, x1, y0, GAL_Z], MAT['ironp'], c=0.4)
    for x in range(int(x0), int(x1) + 1, 90):
        K.rbox([x - 2.0, y0 - 4.0, F, x + 2.0, y0, GAL_Z], MAT['ironp'], c=0.4)
        K.rbox([x - 1.2, y0 - 2.0, GAL_Z, x + 1.2, y0 + 0.8, GAL_Z + 40.0], MAT['steel2'], c=0.2)
    K.rbox([x0, y0 - 2.0, GAL_Z + 38.0, x1, y0 - 0.2, GAL_Z + 41.0], MAT['steel2'], c=0.3)
    K.clip(m, [x0, y0 - 3.0, GAL_Z, x1, y0 - 1.0, GAL_Z + 44.0], id='bv_gallery_rail_clip', layer='bv_joinery')
    xs0 = STAIR_X[1] - steps * 16.0
    K.rbox([xs0, 3510.0, GAL_Z + 36.0, STAIR_X[1], 3512.0, GAL_Z + 40.0], MAT['steel2'], c=0.2) if False else None
    K.clip(m, [xs0, 3588.0, F, STAIR_X[1], 3600.0, GAL_Z], id='bv_gallery_stair_gap_clip', layer='bv_joinery')       # the 10 unit slot between the stair's side wall (y 3590) and the north wall: not a standing place (WALKABLE_OFF_NAV)
    B.sign(m, text=copy_get('bv_gallery', 'GALLERY - MIND THE WHEEL'), at=(-3840.0, 3556.0, F + 68.0), normal=(-1.0, 0.0, 0.0), size=(70.0, 9.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='bv_joinery', id='bv_sign_gallery')
    K.place(m, 'com_barrel_black_dirt_havok', -4700.0, 3550.0, z=GAL_Z, id='bv_gal_barrel', clip=True)


def dressing(m):
    K.layer(m, 'dress')
    R = NC.rng(1983)
    for k in range(5):
        K.place(m, R.choice(['com_barrel_tan_rust', 'com_barrel_white_rust', 'com_barrel_black_dirt_havok']), R.uniform(-4950.0, -4800.0), R.uniform(2440.0, 2520.0) + k * 10.0, yaw=R.uniform(0, 360), z=F,
                id=K.nid('bv_barrel'), clip=True)
    K.place(m, 'cable_spool_pmars_01', -3880.0, 3300.0, yaw=90.0, z=F, id='bv_spool', clip=True)
    K.place(m, 'crate_wood_closed_iw6', -3870.0, 3380.0, yaw=0.0, z=F, id='bv_crate', clip=True)
    K.place(m, 'p7_crate_wood_01_short', -3875.0, 3430.0, yaw=15.0, z=F, id='bv_crate_b', clip=True)
    K.place(m, 'electrical_fuse_box_cables_dangle', -4060.0, Y0 + 4.0, yaw=90.0, z=F + 130.0, id='bv_fusebox', layer='bv_dress')
    K.place(m, 'com_electrical_pipe', -4800.0, Y1 - 4.0, yaw=0.0, z=F + 20.0, id='bv_conduit', layer='bv_dress') if False else None
    K.place(m, 'p7_cai_ceiling_fan_metal_blades', -4020.0, 3000.0, z=C - 30.0, id='bv_fan', layer='bv_dress')
    for k, (x, y) in enumerate(((-3900.0, 2480.0), (-3900.0, 3500.0), (-4950.0, 3550.0))):
        K.place(m, 'com_asphalt_rubble_debris_01', x, y, yaw=R.uniform(0, 360), z=F, id='bv_rubble_%d' % k, layer='bv_dress')
    # steam-pipe runs along the south wall's ceiling, two mains of the 1893 plant
    W.pipe_h(K, 'x', Y0 + 22.0, X0 + 10.0, X1 - 4.0, C - 40.0, 9.0, mat='ironp')
    W.pipe_h(K, 'x', Y1 - 22.0, X0 + 10.0, X1 - 4.0, C - 40.0, 7.0, mat='brass')


def lights(m):
    K.layer(m, 'lights')
    for k, (x, y) in enumerate(((-4850.0, 2600.0), (-4650.0, 3300.0), (-4300.0, 2560.0), (-4150.0, 3300.0), (-3950.0, 2900.0))):
        B.fixture(m, 'hanging_lantern', (x, y, C - 20.0), 0.0, kelvin=2300 + 80 * k, intensity=1.1, radius=1.3, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_lantern_%d' % k)
    for k, (x, y) in enumerate(((-4450.0, 3250.0), (-4450.0, 2750.0))):
        B.fixture(m, 'industrial_strip', (x, y, C - 6.0), 0.0, kelvin=3600, intensity=0.9, radius=1.3, group='power', bake='baked', zone='vault', layer='bv_lights', id='bv_strip_%d' % k)
    B.fixture(m, 'ceiling_tube_blue', (-4020.0, 2520.0, C - 8.0), 0.0, intensity=0.9, radius=1.1, group='power', bake='baked', zone='vault', layer='bv_lights', id='bv_tube_switchgear')
    B.fixture(m, 'beacon_wall', (LEVER_X + 110.0, Y0 + 1.0, F + 120.0), 90.0, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_beacon_lever')
    B.fixture(m, 'bulkhead', (-4700.0, Y1 - 1.0, GAL_Z + 120.0), 270.0, kelvin=3200, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_bulk_gallery')
    B.fixture(m, 'caged_bar', (-4620.0, 2740.0, C - 6.0), 0.0, kelvin=3000, intensity=0.9, radius=1.1, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_bar_intake')
    B.fixture(m, 'wall_sconce', (X1 - 1.0, 2960.0, F + 150.0), 270.0, kelvin=2500, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_sconce_door')


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'vault', [X0, Y0, F - 16.0, X1 + WT, Y1, C + 14.0], layer='bv_gameplay', id='zone_vault')
    sp = [('bv_spawn_intake', (INTAKE[0], INTAKE[1], F), 0.0, 'ground'), ('bv_spawn_sw', (-4700.0, 2480.0, F), 90.0, 'ground'), ('bv_spawn_ne', (-4150.0, 3380.0, F), 270.0, 'ground'),
          ('bv_spawn_nw', (-4800.0, 3380.0, F), 270.0, 'ground'), ('bv_spawn_chase_n', (-4700.0, Y1 - 54.0, F), 270.0, 'wall'), ('bv_spawn_tube', (X0 + 54.0, 3470.0, F), 0.0, 'wall'),
          ('bv_spawn_chase_w', (X0 + 54.0, 2600.0, F), 0.0, 'wall'), ('bv_spawn_duct', (-4300.0, 3150.0, C), 270.0, 'ceiling')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='bv_gameplay', id=idn)
    K.rbox([-4760.0, Y1 - 1.4, F + 4.0, -4700.0, Y1 - 0.3, F + 50.0], MAT['black'], c=0.3)
    K.rbox([X0 + 0.3, 2570.0, F + 4.0, X0 + 1.4, 2630.0, F + 50.0], MAT['black'], c=0.3)
    REPORT['spawners'] = [s[0] for s in sp]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('west_vault_door', (-3840.0, 2750.0, F + 62.0), 160.0, 6.0), ('west_vault_lever', (-4250.0, 2600.0, F + 62.0), 270.0, 4.0), ('west_vault_wheel', (-3860.0, 3050.0, F + 62.0), 180.0, 10.0),
            ('west_vault_organ', (-4000.0, 3300.0, F + 62.0), 200.0, 14.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    blower(m)
    organ(m)
    intake(m)
    lever_wall(m)
    gallery(m)
    dressing(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='bv_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
