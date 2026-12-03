r"""west_vault: the Bellows Vault (bible zone 17), Vayle's blower engine room that drives the Capsule Post's tubes (worker S-W, 1 Dec 2026; rebuilt by V1, 2 Dec 2026: V1-VAULT.md).

    called by station_doc.build:  west_vault.build(m)

Box x -5000..-3800, y 2400..3600, floor -384, ceiling 256 (640 high); the dividing wall to the Parlour (x -3816..-3800) is the Parlour's, D10 in it (y 2654..2846).
V1: stock IW7 surfaces only (no picture of ours), the Arcade's method (shellparts solids): brick piers at a 200 pitch carrying iron lattice trusses, a stone cornice, iron plate
bays and a drain channel and rails in a paved floor, the drum on a riveted cast-iron cradle on a brick foundation, ducts hung under the trusses, a chain hoist, a control desk with levers,
engine-room clusters (drums, coal, ash, tool bench, fire buckets), warm work lamps in pools and a key on the drum. Gameplay, markers, ids of the entities and the clips of the first build stay.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
from west_common import B, P, MAT, copy_get, lathe, obox, strata_face  # noqa: E402
import north_common as NC  # noqa: E402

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
PIERS = [-4950.0 + 200.0 * k for k in range(6)]        # symmetric about the drum's x: the trunk (-4500..-4400) stands between two trusses

# stock surfaces (names the other zones use); nothing here is a picture of ours
S = {'floor': 'w/concrete_tiles_01', 'plate': 'w/metal_trim_catwalk_sdf_01', 'iron': 'w/metal_painted_02_dark', 'rust': 'w/metal_rusted_01', 'brick': 'w/brick_wall_16_red_worn',
     'brick2': 'w/frag_brick_worn', 'plaster': 'w/plaster_wall_04_beige', 'stone': 'w/concrete_curb_dry_01', 'conc': 'w/concrete_wall_painted_01', 'ceil': 'w/metal_corrugated_01',
     'grate': 'w/metal_bare_catwalk_grate_02', 'coal': 'w/asphalt_01', 'ash': 'w/concrete_wall_12_lined_dirty', 'steel': 'w/metal_painted_grey_03'}

# keep-out (x, y, radius): the spawners, the lever's use point, the door's threshold: nothing solid of the dressing stands within r of them
KEEP = [(-4620.0, 2740.0, 60.0), (-4700.0, 2480.0, 60.0), (-4150.0, 3380.0, 60.0), (-4800.0, 3380.0, 60.0), (-4700.0, 3546.0, 60.0), (-4946.0, 3470.0, 60.0), (-4946.0, 2600.0, 60.0),
        (-4250.0, 2480.0, 70.0), (-3830.0, 2750.0, 70.0), (-4300.0, 3150.0, 60.0)]


def keep_ok(x, y, r=0.0):
    return all(math.hypot(x - kx, y - ky) > kr + r for kx, ky, kr in KEEP)


def rod(p0, p1, hw, mat):
    """a square-section bar from p0 to p1"""
    d = [p1[i] - p0[i] for i in range(3)]
    L = math.sqrt(sum(v * v for v in d)) or 1.0
    u = tuple(v / L for v in d)
    ref = (0.0, 0.0, 1.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)
    v = (u[1] * ref[2] - u[2] * ref[1], u[2] * ref[0] - u[0] * ref[2], u[0] * ref[1] - u[1] * ref[0])
    n = math.sqrt(sum(a * a for a in v)) or 1.0
    v = tuple(a / n for a in v)
    w = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    obox(K.soup, mat, tuple((p0[i] + p1[i]) / 2.0 for i in range(3)), u, v, w, L / 2.0, hw, hw)


def prism_yz(x0, x1, pts):
    """a convex (y, z) profile of any number of points extruded from x0 to x1"""
    A = [(x0, p[0], p[1]) for p in pts]
    Bq = [(x1, p[0], p[1]) for p in pts]
    n = len(pts)
    tris = []
    for ring in (A, Bq):
        c = tuple(sum(q[k] for q in ring) / n for k in range(3))
        tris += [[c, ring[i], ring[(i + 1) % n]] for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        tris += P.quad(A[i], A[j], Bq[j], Bq[i])
    return P._outward(tris, [sum(q[k] for q in A + Bq) / (2 * n) for k in range(3)])


def shell(m):
    K.layer(m, 'shell')
    for k, (xa, xb) in enumerate(((X0, -4408.0), (-4408.0, X1))):
        for j, (ya, yb) in enumerate(((Y0, 3000.0), (3000.0, Y1))):
            B.floor(m, [xa, ya, xb, yb], F, S['floor'], id='bv_floor_%s%s' % ('ab'[k], 'ns'[j]))
    B.ceiling(m, [X0, Y0, X1, Y1], C, S['ceil'], id='bv_ceiling')
    B.wall(m, [X0 - WT, Y0 - WT, F - 16.0, X1, Y0, C + 8.0], S['brick'], axis='x', mode='collision', id='bv_wall_s')
    B.wall(m, [X0 - WT, Y1, F - 16.0, X1, Y1 + WT, C + 8.0], S['brick'], axis='x', mode='collision', id='bv_wall_n')
    B.wall(m, [X0 - WT, Y0, F - 16.0, X0, Y1, C + 8.0], S['brick'], axis='y', mode='collision', id='bv_wall_w')
    B.wall(m, [X1, Y0 - WT, F - 16.0, X1 + WT, 2600.0, C + 8.0], S['brick'], axis='y', mode='collision', id='bv_wall_e_s')
    B.wall(m, [X1, 3400.0, F - 16.0, X1 + WT, Y1 + WT, C + 8.0], S['brick'], axis='y', mode='collision', id='bv_wall_e_n')
    # faces in bands: stone plinth, brick, an iron string course, plaster, an iron frieze under the cornice
    bands = [(F - 20.0, F + 22.0, S['stone']), (F + 22.0, F + 176.0, S['brick']), (F + 176.0, F + 188.0, S['iron']), (F + 188.0, C - 34.0, S['plaster']), (C - 34.0, C, S['iron'])]
    strata_face(K.soup, 'x', Y0 + 0.5, X0, X1, F, C, +1, bands)
    strata_face(K.soup, 'x', Y1 - 0.5, X0, X1, F, C, -1, bands)
    strata_face(K.soup, 'y', X0 + 0.5, Y0, Y1, F, C, +1, bands)
    for lo, hi, mat in bands:                                          # the east face keeps the D10 opening
        lo, hi = max(lo, F), min(hi, C)
        K.soup.add(mat, P.wall_face('y', X1 - 0.5, Y0, Y1, lo, hi, -1, openings=[(D10[0], D10[1], D10[2], D10[3])]))
    # D10's surround: stone pilasters and an architrave
    for y in (D10[0] - 22.0, D10[1] + 2.0):
        K.rbox([X1 - 12.0, y, F, X1 - 0.5, y + 20.0, D10[3] + 6.0], S['stone'], c=0.8)
    K.rbox([X1 - 12.0, D10[0] - 22.0, D10[3], X1 - 0.5, D10[1] + 22.0, D10[3] + 24.0], S['stone'], c=1.0)
    # brick piers at the 200 pitch on the long walls: stone foot, brick shaft, stone cap, an iron shoe that carries the truss
    for x in PIERS:
        for y0, sg in ((Y0, 1.0), (Y1, -1.0)):
            if sg > 0 and (abs(x - LEVER_X) < 110 or -4140.0 < x < -3900.0):
                continue
            a, b, a2, b2 = (y0, y0 + 16.0, y0, y0 + 20.0) if sg > 0 else (y0 - 16.0, y0, y0 - 20.0, y0)
            K.rbox([x - 17.0, a, F + 22.0, x + 17.0, b, C - 44.0], S['brick2'], c=0.8)
            K.rbox([x - 20.0, a2, F, x + 20.0, b2, F + 26.0], S['stone'], c=1.2)
            K.rbox([x - 21.0, a2, C - 44.0, x + 21.0, b2, C - 34.0], S['stone'], c=1.2)
            K.rbox([x - 12.0, y0 - (0 if sg > 0 else 24.0), C - 34.0, x + 12.0, y0 + (24.0 if sg > 0 else 0), C - 8.0], S['iron'], c=0.8)
    # a stone cornice on three walls (the east wall is the Parlour's)
    prof = [(0.0, C - 34.0), (5.0, C - 30.0), (13.0, C - 18.0), (13.0, C), (0.0, C)]
    for a, b in (((X1, Y1), (X0, Y1)), ((X0, Y0), (X1, Y0)), ((X0, Y1), (X0, Y0))):
        K.soup.add(S['stone'], P.strip(a, b, prof))
    # iron lattice trusses across the room on the pier lines: chords, posts every 75, diagonals
    ya, yb = Y0 + 24.0, Y1 - 24.0
    n = int(round((yb - ya) / 75.0))
    for x in PIERS:
        K.rbox([x - 4.0, ya, C - 14.0, x + 4.0, yb, C - 8.0], S['iron'], c=0.4)
        K.rbox([x - 4.0, ya, C - 64.0, x + 4.0, yb, C - 58.0], S['iron'], c=0.4)
        for i in range(n + 1):
            y = ya + (yb - ya) * i / n
            K.rbox([x - 2.0, y - 2.0, C - 58.0, x + 2.0, y + 2.0, C - 14.0], S['iron'], c=0.3)
            if i < n:
                y2 = ya + (yb - ya) * (i + 1) / n
                if i % 2 == 0:
                    rod((x, y, C - 61.0), (x, y2, C - 11.0), 1.6, S['iron'])
                else:
                    rod((x, y, C - 11.0), (x, y2, C - 61.0), 1.6, S['iron'])
    for y in (2700.0, 3300.0):                                          # two long purlins tie the trusses together
        K.rbox([X0 + 30.0, y - 3.0, C - 70.0, X1 - 10.0, y + 3.0, C - 64.0], S['iron'], c=0.4)


def floor_work(m):
    """render relief of 2 units or less on the paved floor (the collision floor stays at F): plate bays, rails and sleepers, a drain channel with a grating"""
    K.layer(m, 'joinery')
    z = F + 2.0

    def plate(x0, y0, x1, y1):
        K.rbox([x0, y0, F, x1, y1, z], S['plate'], c=0.6)
        for (ax, ay, bx, by) in ((x0, y0, x1, y0 + 5.0), (x0, y1 - 5.0, x1, y1), (x0, y0, x0 + 5.0, y1), (x1 - 5.0, y0, x1, y1)):
            K.rbox([ax, ay, F, bx, by, z + 1.6], S['iron'], c=0.5)
    plate(-4720.0, 2770.0, -4260.0, 3230.0)        # the machine bay
    plate(-4260.0, 2764.0, -3830.0, 2868.0)        # the runway from the door
    plate(-4110.0, 2446.0, -3880.0, 2566.0)        # the control platform
    plate(-4350.0, 2402.0, -4150.0, 2490.0)        # the lever platform
    for y in (2700.0, 2744.0):                     # rails from the door to the bay (gauge 44) with sleepers
        K.rbox([-4330.0, y - 2.0, F, -3830.0, y + 2.0, F + 3.6], S['steel'], c=0.4)
    for x in range(-4320, -3830, 34):
        K.rbox([x - 5.0, 2690.0, F, x + 5.0, 2754.0, F + 1.6], S['rust'], c=0.3)
    K.rbox([-4338.0, 2692.0, F, -4330.0, 2752.0, F + 20.0], S['iron'], c=0.6)       # the buffer stop
    xa, xb = -4990.0, -4690.0                      # the drain channel west of the intake: a grating over a dark slot
    K.rbox([xa, 2734.0, F, xb, 2746.0, F + 0.4], MAT['black'], c=0.1)
    for x in range(int(xa) + 6, int(xb), 12):
        K.rbox([x - 1.2, 2733.0, F, x + 1.2, 2747.0, F + 1.6], S['iron'], c=0.2)
    K.rbox([xa, 2731.0, F, xb, 2734.0, F + 1.8], S['steel'], c=0.3)
    K.rbox([xa, 2746.0, F, xb, 2749.0, F + 1.8], S['steel'], c=0.3)


def blower(m):
    K.layer(m, 'joinery')
    cx, cy, cz = DRUM
    # the foundation (the old clip's footprint): brick, a stone coping, an iron bedplate bolted down
    K.rbox([cx - 175.0, cy - 205.0, F, cx + 135.0, cy + 205.0, F + 26.0], S['brick2'], c=1.5)
    K.rbox([cx - 177.0, cy - 207.0, F + 26.0, cx + 137.0, cy + 207.0, F + 34.0], S['stone'], c=1.5)
    K.rbox([cx - 165.0, cy - 195.0, F + 34.0, cx + 125.0, cy + 195.0, F + 40.0], S['iron'], c=0.8)
    for xx in (cx - 155.0, cx + 115.0):
        for yy in (cy - 185.0, cy - 95.0, cy, cy + 95.0, cy + 185.0):
            K.soup.add(MAT['bronze'], lathe(xx, yy, F + 40.0, [(5.5, 0.0), (5.5, 4.0), (3.5, 6.0)], sides=6, axis='z'))
    # two cast saddles (a cheek each side of the drum, its chord under the drum's arc), tie rods between the cheeks
    for xa, xb in ((cx - 100.0, cx - 56.0), (cx + 24.0, cx + 68.0)):
        for sg in (-1.0, 1.0):
            pts = [(cy + sg * 70.0, F + 40.0), (cy + sg * 192.0, F + 40.0), (cy + sg * 192.0, F + 150.0), (cy + sg * 150.0, F + 150.0), (cy + sg * 70.0, F + 74.0)]
            K.soup.add(S['iron'], prism_yz(xa, xb, pts))
            for k in range(4):
                K.soup.add(MAT['bronze'], lathe(xa + 8.0 + k * 10.0, cy + sg * 192.0, F + 120.0, [(3.4, 0.0), (3.4, sg * 1.6), (2.4, sg * 2.6)], sides=6, axis='y'))
    for sg in (-1.0, 1.0):
        K.soup.add(MAT['bronze'], lathe(cx - 100.0, cy + sg * 160.0, F + 82.0, [(3.0, 0.0), (3.0, 168.0)], sides=8, axis='x'))
    # the drum itself (28 sides along x), bronze hoops, end rings
    K.soup.add(S['iron'], lathe(cx - 130.0, cy, cz, [(176.0, 0.0), (190.0, 10.0), (190.0, 250.0), (176.0, 260.0)], sides=28, axis='x'))
    for dx in (-110.0, 0.0, 110.0):
        K.soup.add(MAT['bronze'], lathe(cx + dx - 3.0, cy, cz, [(193.0, 0.0), (193.0, 6.0)], sides=28, axis='x'))
    K.clip(m, [cx - 175.0, cy - 205.0, F, cx + 135.0, cy + 205.0, cz + 190.0], id='bv_drum_clip', layer='bv_joinery')
    # the wheel (as the first build): hub, 14 spokes, rim, 24 studs
    wx = SPOKE_FACE
    K.soup.add(S['iron'], lathe(wx - 6.0, cy, cz, [(22.0, 0.0), (22.0, 20.0)], sides=16, axis='x'))
    for i in range(14):
        a = 2 * math.pi * i / 14
        v = (0.0, math.cos(a), math.sin(a))
        c = (wx + 2.0, cy + v[1] * 94.0, cz + v[2] * 94.0)
        obox(K.soup, S['iron'], c, (1.0, 0.0, 0.0), v, (0.0, -v[2], v[1]), 3.0, 78.0, 5.0)
    K.soup.add(S['iron'], _rim(wx, cy, cz, 170.0, 180.0, 14.0))
    for i in range(24):
        a = 2 * math.pi * (i + 0.5) / 24
        K.soup.add(MAT['bronze'], lathe(wx + 8.0, cy + 175.0 * math.cos(a), cz + 175.0 * math.sin(a), [(2.2, 0.0), (2.2, 3.0)], sides=6, axis='x'))
    B.sign(m, text=copy_get('bv_maker', 'THE ATMOSPHERIC' + chr(10) + 'BLOWER NO. 1 - 1893'), at=(cx + 138.5, cy, F + 13.0), normal=(1.0, 0.0, 0.0), size=(104.0, 22.0), font='bahnschrift',
           color=[0.1, 0.07, 0.03], background=[0.88, 0.78, 0.45], layer='bv_joinery', id='bv_maker_plate')
    # ducts: the trunk from the drum's top to the ceiling with flanges; the branches east and west hang under the trusses
    K.rbox([cx - 50.0, cy - 50.0, cz + 190.0, cx + 50.0, cy + 50.0, C - 26.0], S['iron'], c=1.5)
    for zz in (cz + 196.0, cz + 250.0, C - 40.0):
        K.rbox([cx - 56.0, cy - 56.0, zz - 4.0, cx + 56.0, cy + 56.0, zz + 4.0], MAT['bronze'], c=0.8)
    zb0, zb1 = C - 170.0, C - 82.0
    for xa, xb in ((cx + 50.0, X1 - 4.0), (X0 + 4.0, cx - 50.0)):
        K.rbox([xa, cy - 44.0, zb0, xb, cy + 44.0, zb1], S['iron'], c=1.5)
        n = int(abs(xb - xa) / 100.0)
        for i in range(n + 1):
            x = xa + (xb - xa) * i / max(1, n)
            K.rbox([x - 3.0, cy - 49.0, zb0 - 5.0, x + 3.0, cy + 49.0, zb1 + 5.0], MAT['bronze'], c=0.4)
            if 0 < i < n and i % 2 == 0:
                for sx in (-1.0, 1.0):                            # hangers to the truss chord
                    rod((x, cy + sx * 40.0, zb1 + 5.0), (x, cy + sx * 40.0, C - 58.0), 1.4, S['iron'])
    vx, vy, vz = cx, cy - 50.0, cz + 150.0                         # a wheel valve on the trunk's south face
    K.soup.add(MAT['bronze'], lathe(vx, vy, vz, [(11.0, 0.0), (11.0, -14.0)], sides=12, axis='y'))
    K.soup.add(S['iron'], lathe(vx, vy - 14.0, vz, [(20.0, 0.0), (20.0, -3.0)], sides=16, axis='y'))
    for i in range(4):
        a = math.pi * i / 4
        obox(K.soup, S['iron'], (vx, vy - 17.0, vz), (math.cos(a), 0.0, math.sin(a)), (0.0, 1.0, 0.0), (-math.sin(a), 0.0, math.cos(a)), 20.0, 1.2, 1.2)
    # the pipe to the Capsule Post: a flanged stub on the east wall at the Parlour pipe's height (z -73)
    K.soup.add(S['iron'], lathe(X1 - 52.0, cy + 120.0, -73.0, [(15.0, 0.0), (15.0, 50.0)], sides=14, axis='x'))
    K.soup.add(MAT['bronze'], lathe(X1 - 4.0, cy + 120.0, -73.0, [(21.0, 0.0), (21.0, 3.5)], sides=14, axis='x'))
    K.rbox([X1 - 60.0, cy + 120.0 - 18.0, F, X1 - 44.0, cy + 120.0 + 18.0, -87.0], S['iron'], c=0.8)
    # the Lodestar graft: a yellow motor cage and a coupling on the drum's west end
    K.soup.add(MAT['yellow'], lathe(cx - 160.0, cy, cz, [(60.0, 0.0), (60.0, -80.0)], sides=16, axis='x'))
    K.rbox([cx - 242.0, cy - 70.0, F + 40.0, cx - 150.0, cy + 70.0, F + 58.0], MAT['hazardy'], c=1.0)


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


def hoist(m):
    """a monorail between two trusses over the east side of the bay, a trolley and a chain with a hook (render only, over head height)"""
    K.layer(m, 'joinery')
    y, za, zb = 2890.0, C - 90.0, C - 74.0
    K.rbox([-4550.0, y - 12.0, zb - 3.0, -4150.0, y + 12.0, zb], S['iron'], c=0.3)
    K.rbox([-4550.0, y - 2.0, za + 3.0, -4150.0, y + 2.0, zb - 3.0], S['iron'], c=0.2)
    K.rbox([-4550.0, y - 12.0, za, -4150.0, y + 12.0, za + 3.0], S['iron'], c=0.3)
    for x in (-4550.0, -4150.0):
        for sy in (-8.0, 8.0):
            rod((x, y + sy, zb), (x, y + sy, C - 58.0), 1.6, S['iron'])
    tx = -4235.0
    K.rbox([tx - 14.0, y - 14.0, za - 22.0, tx + 14.0, y + 14.0, za + 2.0], S['iron'], c=1.0)
    z = za - 22.0
    k = 0
    while z > -235.0:
        a = (1.0, 0.0, 0.0) if k % 2 == 0 else (0.0, 1.0, 0.0)
        b = (0.0, 1.0, 0.0) if k % 2 == 0 else (1.0, 0.0, 0.0)
        obox(K.soup, S['steel'], (tx, y, z - 4.0), a, b, (0.0, 0.0, 1.0), 2.6, 4.2, 5.5)
        z -= 8.0
        k += 1
    K.rbox([tx - 6.0, y - 6.0, z - 14.0, tx + 6.0, y + 6.0, z], S['iron'], c=1.0)
    K.soup.add(S['iron'], lathe(tx, y, z - 30.0, [(2.5, 0.0), (7.0, 8.0), (9.0, 22.0), (5.0, 30.0)], sides=10, axis='z'))


def desk(m):
    """the control desk: a cast desk with a sloped panel, four reversing levers on it, a gauge row behind, on the control platform"""
    K.layer(m, 'joinery')
    x0, x1, y0, y1 = -4062.0, -3958.0, 2470.0, 2532.0
    pts = [(y0, F + 2.0), (y1, F + 2.0), (y1, F + 34.0), (y0, F + 52.0)]
    K.soup.add(S['iron'], prism_yz(x0, x1, pts))
    K.rbox([x0 - 2.0, y0 - 2.0, F + 2.0, x1 + 2.0, y1 + 2.0, F + 8.0], S['steel'], c=0.8)
    for k in range(4):
        x = x0 + 14.0 + k * 25.0
        yy = y0 + 28.0
        zz = F + 44.0 - (yy - y0) * 18.0 / 62.0
        K.soup.add(MAT['bronze'], lathe(x, yy, zz, [(5.0, 0.0), (5.0, 2.0)], sides=8, axis='z'))
        lean = -10.0 if k % 2 else 12.0
        rod((x, yy, zz + 2.0), (x, yy + lean, zz + 30.0), 1.4, S['steel'])
        K.soup.add(MAT['redp'] if k % 2 else MAT['yellow'], lathe(x, yy + lean, zz + 30.0, [(3.4, 0.0), (3.4, 4.0), (2.0, 6.5)], sides=8, axis='z'))
    K.rbox([x0 + 4.0, y0 - 1.0, F + 52.0, x1 - 4.0, y0 + 5.0, F + 100.0], S['iron'], c=0.8)
    for k in range(3):
        W.gauge(K, m, x0 + 22.0 + k * 30.0, y0 + 5.0, F + 78.0, 'y+', 11.0, copy_get('bv_gauge_title', 'PRESSURE'), copy_get('bv_gauge_unit', 'IN. HG'), 'bv_dgauge_%d' % k)
    K.clip(m, [x0 - 2.0, y0 - 2.0, F, x1 + 2.0, y1 + 2.0, F + 52.0], id='bv_desk_clip', layer='bv_joinery')


def organ(m):
    """the organ console on the north side of the drum and its pipes fanning up the west wall"""
    K.layer(m, 'joinery')
    cx, cy = -4180.0, 3440.0
    K.rbox([cx - 50.0, cy - 24.0, F, cx + 50.0, cy + 24.0, F + 54.0], S['steel'], c=1.5)
    K.rbox([cx - 50.0, cy - 30.0, F + 54.0, cx + 50.0, cy - 6.0, F + 62.0], S['iron'], c=1.0)
    for k in range(18):
        K.rbox([cx - 44.0 + k * 5.0, cy - 29.0, F + 62.0, cx - 40.0 + k * 5.0, cy - 12.0, F + 64.0], MAT['white'] if k % 3 else MAT['black'], c=0.1)
    for k in range(8):
        K.soup.add(MAT['brass'], lathe(cx - 40.0 + k * 11.0, cy + 8.0, F + 62.0, [(2.4, 0.0), (2.4, 28.0)], sides=8, axis='z'))
    K.rbox([cx - 50.0, cy + 10.0, F + 62.0, cx + 50.0, cy + 24.0, F + 130.0], S['steel'], c=1.5)
    K.clip(m, [cx - 52.0, cy - 32.0, F, cx + 52.0, cy + 26.0, F + 130.0], id='bv_organ_clip', layer='bv_joinery')
    K.place(m, 'cp_disco_bar_stool_01', cx, cy - 44.0, yaw=90.0, z=F, id='bv_organ_stool', layer='bv_dress')
    for k in range(16):
        y = 2560.0 + k * 52.0
        h = 150.0 + 180.0 * math.sin(math.pi * k / 15.0)
        r = 7.0 + 4.0 * math.sin(math.pi * k / 15.0)
        W.pipe_v(K, X0 + 22.0, y, F + 4.0, F + h, r, mat='brass')
        K.soup.add(MAT['brass'], lathe(X0 + 22.0, y, F + h, [(r, 0.0), (r * 1.7, 12.0)], sides=12, axis='z'))
        K.rbox([X0 + 0.6, y - 2.0, F + 90.0, X0 + 22.0 - r + 1.0, y + 2.0, F + 94.0], S['iron'], c=0.3)
    K.rbox([X0 + 0.5, 2530.0, F + 4.0, X0 + 40.0, 3400.0, F + 10.0], S['iron'], c=1.0)
    K.clip(m, [X0 - 2.0, 2530.0, F, X0 + 36.0, 3400.0, F + 100.0], id='bv_pipes_clip', layer='bv_joinery')
    K.soup.add(S['iron'], lathe(X0 + 0.5, 3470.0, F + 70.0, [(48.0, 0.0), (48.0, 8.0)], sides=20, axis='x'))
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
        K.rbox([ix + d - 1.6, iy - 78.0, z, ix + d + 1.6, iy + 78.0, z + 2.6], S['iron'], c=0.3)
    for zz in (-78.0, -39.0, 0.0, 39.0, 76.0):
        K.rbox([ix - 80.0, iy + zz - 2.0, z, ix + 80.0, iy + zz + 2.0, z + 3.4], S['iron'], c=0.3)
    for (a, b, c2, d) in ((-84.0, -84.0, 84.0, -80.0), (-84.0, 80.0, 84.0, 84.0), (-84.0, -80.0, -80.0, 80.0), (80.0, -80.0, 84.0, 80.0)):
        K.rbox([ix + a, iy + b, F, ix + c2, iy + d, z + 4.0], MAT['bronze'], c=0.4)
    W.ring_flat(K.soup, ix, iy, F + 0.1, 292.0, 300.0, 0.7, MAT['yellow'])
    W.ring_flat(K.soup, ix, iy, F + 0.1, 100.0, 104.0, 0.7, MAT['brass'])
    B.sign(m, text=copy_get('bv_intake', 'DANGER: SUCTION INTAKE'), at=(ix, iy - 106.0, F + 0.9), normal=(0.0, 0.0, 1.0), size=(70.0, 10.0), font='impact', color=[0.1, 0.1, 0.1], background=[0.95, 0.8, 0.1],
           layer='bv_joinery', id='bv_sign_intake')
    px, py = -4420.0, Y0 + 20.0
    K.rbox([px - 18.0, py - 14.0, F, px + 18.0, py + 14.0, F + 48.0], S['iron'], c=1.0)
    K.rbox([px - 20.0, py - 16.0, F + 48.0, px + 20.0, py + 12.0, F + 54.0], MAT['bronze'], c=0.8)
    K.soup.add(MAT['redp'], lathe(px, py - 4.0, F + 54.0, [(7.0, 0.0), (7.0, 8.0), (5.0, 11.0)], sides=12, axis='z'))
    K.clip(m, [px - 20.0, py - 16.0, F, px + 20.0, py + 14.0, F + 56.0], id='bv_trap_clip', layer='bv_joinery')
    B.sign(m, text=copy_get('bv_trap', 'INTAKE OVERRIDE - STAND CLEAR'), at=(px, py - 16.4, F + 38.0), normal=(0.0, -1.0, 0.0), size=(44.0, 8.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.5, 0.05, 0.05], layer='bv_joinery', id='bv_trap_plate')


def lever_wall(m):
    K.layer(m, 'joinery')
    K.rbox([LEVER_X - 96.0, Y0, F + 20.0, LEVER_X + 96.0, Y0 + 5.0, F + 170.0], S['iron'], c=1.0)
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
    for k in range(3):
        x = -4120.0 + k * 66.0
        K.rbox([x, Y0 + 3.0, F, x + 58.0, Y0 + 40.0, F + 112.0], MAT['hazardy'], c=1.2)
        K.rbox([x + 4.0, Y0 + 40.0, F + 70.0, x + 54.0, Y0 + 41.0, F + 104.0], MAT['black'], c=0.2)
        K.soup.add(MAT['redp'], lathe(x + 29.0, Y0 + 41.0, F + 40.0, [(5.0, 0.0), (5.0, 2.0)], sides=10, axis='y'))
    K.clip(m, [-4120.0, Y0, F, -3924.0, Y0 + 42.0, F + 112.0], id='bv_switch_clip', layer='bv_joinery')
    B.sign(m, text=copy_get('bv_switchgear', 'LODESTAR AUX POWER - 415V'), at=(-4022.0, Y0 + 42.0, F + 124.0), normal=(0.0, 1.0, 0.0), size=(140.0, 12.0), font='impact', color=[0.1, 0.1, 0.1],
           background=[0.95, 0.8, 0.1], layer='bv_joinery', id='bv_sign_switch')
    K.rbox([-4130.0, Y0 + 3.0, F + 150.0, -3830.0, Y0 + 11.0, F + 158.0], S['steel'], c=0.5)
    K.place(m, 'cable_tray_wires_straight', -3980.0, Y0 + 8.0, yaw=0.0, z=F + 160.0, id='bv_cabletray', layer='bv_dress')


def gallery(m):
    """the gallery along the north wall at z -128 and its stair (from the east, along the wall): plate deck, braced legs, a handrail on the stair; the stair is the stock construction"""
    K.layer(m, 'joinery')
    x0, y0, x1, y1 = GAL
    B.floor(m, [x0, y0, x1, y1], GAL_Z, S['plate'], id='bv_gallery_deck')
    steps = int((GAL_Z - F) / 8.0)
    B.stair(m, (STAIR_X[1], 3550.0, F), 180.0, steps, 8.0, 16.0, S['plate'], width=80.0, name='bv_gallery_stair', layer='bv_shell', id='bv_gallery_stair')
    K.rbox([x0, y0 - 2.0, GAL_Z - 14.0, x1, y0, GAL_Z], S['iron'], c=0.4)
    for x in range(int(x0), int(x1) + 1, 90):
        K.rbox([x - 2.0, y0 - 4.0, F, x + 2.0, y0, GAL_Z], S['iron'], c=0.4)
        K.rbox([x - 1.2, y0 - 2.0, GAL_Z, x + 1.2, y0 + 0.8, GAL_Z + 40.0], S['steel'], c=0.2)
        if x + 90 <= x1:
            rod((x, y0 - 3.0, F + 6.0), (x + 90, y0 - 3.0, GAL_Z - 6.0), 1.2, S['iron'])
    K.rbox([x0, y0 - 2.0, GAL_Z + 38.0, x1, y0 - 0.2, GAL_Z + 41.0], S['steel'], c=0.3)
    K.clip(m, [x0, y0 - 3.0, GAL_Z, x1, y0 - 1.0, GAL_Z + 44.0], id='bv_gallery_rail_clip', layer='bv_joinery')
    xs0 = STAIR_X[1] - steps * 16.0
    K.clip(m, [xs0, 3588.0, F, STAIR_X[1], 3600.0, GAL_Z], id='bv_gallery_stair_gap_clip', layer='bv_joinery')
    ys = 3510.0
    rod((STAIR_X[1], ys, F + 8.0 + 36.0), (xs0, ys, GAL_Z + 36.0), 1.6, S['steel'])
    for k in range(0, steps, 4):
        x = STAIR_X[1] - 16.0 * k - 8.0
        zt = F + 8.0 * (k + 1)
        rod((x, ys, zt), (x, ys, zt + 36.0), 1.2, S['steel'])
    B.sign(m, text=copy_get('bv_gallery', 'GALLERY - MIND THE WHEEL'), at=(-3840.0, 3556.0, F + 68.0), normal=(-1.0, 0.0, 0.0), size=(70.0, 9.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='bv_joinery', id='bv_sign_gallery')
    K.place(m, 'com_barrel_black_dirt_havok', -4700.0, 3550.0, z=GAL_Z, id='bv_gal_barrel', clip=True)


def _drum(m, x, y, mat, n):
    """an oil drum: body, two rolling hoops and a lid; clipped, and only where the keep-out is clear"""
    if not keep_ok(x, y, 18.0):
        return
    K.soup.add(mat, lathe(x, y, F, [(13.0, 0.0), (14.5, 2.0), (14.5, 34.0), (13.0, 36.0)], sides=14, axis='z'))
    for zz in (10.0, 24.0):
        K.soup.add(S['iron'], lathe(x, y, F + zz, [(15.2, 0.0), (15.2, 1.6)], sides=14, axis='z'))
    K.soup.add(S['steel'], lathe(x, y, F + 35.6, [(11.0, 0.0), (11.0, 0.8)], sides=14, axis='z'))
    K.clip(m, [x - 14.5, y - 14.5, F, x + 14.5, y + 14.5, F + 36.0], id='bv_drumclip_%d' % n, layer='bv_dress')


def _mound(x, y, r, h, mat, seed, n=10):
    R = NC.rng(seed)
    R2 = [R.uniform(0.85, 1.1) for _ in range(n)]

    def ring(k):
        return [(x + r * k * R2[i] * math.cos(2 * math.pi * i / n), y + r * k * R2[i] * math.sin(2 * math.pi * i / n)) for i in range(n)]
    K.soup.add(mat, P.loft([(F, ring(1.0)), (F + h * 0.45, ring(0.72)), (F + h * 0.8, ring(0.38)), (F + h, ring(0.12))]))


def dressing(m):
    K.layer(m, 'dress')
    R = NC.rng(1983)
    # the east wall's north strip: oil drums, a coal heap with a shovel, a tool bench with its rack, fire buckets
    cols = [MAT['redp'], MAT['bluep'], S['steel'], MAT['yellow'], MAT['redp'], S['rust']]
    for i, (x, y) in enumerate(((-3850.0, 2915.0), (-3850.0, 2950.0), (-3883.0, 2932.0), (-3850.0, 3330.0), (-3884.0, 3338.0))):
        _drum(m, x, y, cols[i % len(cols)], i)
    _mound(-3860.0, 3040.0, 58.0, 40.0, S['coal'], 7)
    rod((-3880.0, 3010.0, F + 40.0), (-3850.0, 3000.0, F + 4.0), 1.6, S['steel'])                      # a shovel leaning on the heap
    K.rbox([-3856.0, 2994.0, F + 1.0, -3844.0, 3010.0, F + 3.0], S['steel'], c=0.3)
    K.rbox([-3875.0, 3092.0, F, -3820.0, 3098.0, F + 36.0], S['brick2'], c=0.6)                          # the bunker's low brick cheek
    bx0, bx1, by0, by1 = -3880.0, -3822.0, 3130.0, 3260.0                                                # tool bench: top, legs, a vice, a pegboard rack with hung tools
    K.rbox([bx0, by0, F + 32.0, bx1, by1, F + 36.0], S['steel'], c=0.6)
    for (x, y) in ((bx0 + 3.0, by0 + 3.0), (bx0 + 3.0, by1 - 3.0), (bx1 - 3.0, by0 + 3.0), (bx1 - 3.0, by1 - 3.0)):
        K.rbox([x - 2.0, y - 2.0, F, x + 2.0, y + 2.0, F + 32.0], S['iron'], c=0.3)
    K.rbox([bx0 + 6.0, by0 + 14.0, F + 36.0, bx0 + 16.0, by0 + 26.0, F + 46.0], S['iron'], c=0.8)
    K.rbox([X1 - 3.0, by0 + 4.0, F + 60.0, X1 - 0.5, by1 - 4.0, F + 118.0], S['iron'], c=0.3)
    for k in range(9):
        y = by0 + 14.0 + k * 13.0
        h = 18.0 + (k * 7) % 16
        K.rbox([X1 - 5.0, y - 1.2, F + 112.0 - h, X1 - 3.0, y + 1.2, F + 112.0], S['steel'], c=0.2)
        K.rbox([X1 - 6.0, y - 3.0, F + 112.0 - h - 4.0, X1 - 3.0, y + 3.0, F + 112.0 - h], MAT['black'], c=0.3)
    K.clip(m, [bx0, by0, F, bx1, by1, F + 36.0], id='bv_bench_clip', layer='bv_dress')
    K.rbox([X1 - 18.0, 3276.0, F + 44.0, X1 - 0.5, 3330.0, F + 47.0], S['iron'], c=0.3)                  # a shelf of fire buckets
    for k in range(3):
        K.soup.add(MAT['redp'], lathe(X1 - 10.0, 3286.0 + k * 18.0, F + 47.0, [(5.0, 0.0), (6.4, 10.0), (6.8, 12.0)], sides=10, axis='z'))
    for k in range(5):                                                                                     # south-west: barrels as before
        x, y = R.uniform(-4950.0, -4800.0), R.uniform(2440.0, 2520.0) + k * 10.0
        if keep_ok(x, y, 18.0):
            K.place(m, R.choice(['com_barrel_tan_rust', 'com_barrel_white_rust', 'com_barrel_black_dirt_havok']), x, y, yaw=R.uniform(0, 360), z=F, id=K.nid('bv_barrel'), clip=True)
    if keep_ok(-4880.0, 3320.0, 50.0):
        _mound(-4880.0, 3320.0, 50.0, 28.0, S['ash'], 12)
    K.place(m, 'cable_spool_pmars_01', -3880.0, 3420.0, yaw=90.0, z=F, id='bv_spool', clip=True)
    K.place(m, 'electrical_fuse_box_cables_dangle', -4060.0, Y0 + 4.0, yaw=90.0, z=F + 130.0, id='bv_fusebox', layer='bv_dress')
    for k, (x, y) in enumerate(((-3900.0, 2480.0), (-4950.0, 3550.0))):
        if keep_ok(x, y, 20.0):
            K.place(m, 'com_asphalt_rubble_debris_01', x, y, yaw=R.uniform(0, 360), z=F, id='bv_rubble_%d' % k, layer='bv_dress')
    # a coal tub on the rails (clipped), heaped with coal
    tx, ty = -4090.0, 2722.0
    pts = [(ty - 28.0, F + 14.0), (ty + 28.0, F + 14.0), (ty + 34.0, F + 56.0), (ty - 34.0, F + 56.0)]
    K.soup.add(S['rust'], prism_yz(tx - 40.0, tx + 40.0, pts))
    K.rbox([tx - 42.0, ty - 36.0, F + 52.0, tx + 42.0, ty + 36.0, F + 58.0], S['iron'], c=0.8)
    for sx in (-26.0, 26.0):
        for sy in (-22.0, 22.0):
            K.soup.add(S['iron'], lathe(tx + sx, ty + sy, F + 9.0, [(9.0, 0.0), (9.0, 3.0)], sides=12, axis='y'))
    K.soup.add(S['coal'], P.loft([(F + 56.0, P.rect_poly(tx, ty, 74.0, 62.0, 6.0)), (F + 68.0, P.rect_poly(tx, ty, 54.0, 42.0, 8.0)), (F + 74.0, P.rect_poly(tx, ty, 26.0, 20.0, 5.0))]))
    K.clip(m, [tx - 42.0, ty - 36.0, F, tx + 42.0, ty + 36.0, F + 58.0], id='bv_tub_clip', layer='bv_dress')
    # steam-pipe runs: two mains at the ceiling, a riser pair at the north wall with valves
    W.pipe_h(K, 'x', Y0 + 22.0, X0 + 10.0, X1 - 4.0, C - 36.0, 9.0, mat='ironp')
    W.pipe_h(K, 'x', Y1 - 22.0, X0 + 10.0, X1 - 4.0, C - 36.0, 7.0, mat='brass')
    for x in (-4560.0, -4340.0):
        W.pipe_v(K, x, Y1 - 28.0, F, C - 36.0, 8.0, mat='ironp')
        K.soup.add(MAT['bronze'], lathe(x, Y1 - 28.0, F + 90.0, [(12.0, 0.0), (12.0, 10.0)], sides=12, axis='z'))
        K.soup.add(MAT['redp'], lathe(x, Y1 - 28.0, F + 100.0, [(3.0, 0.0), (3.0, 10.0), (11.0, 12.0)], sides=12, axis='z'))


def pipework(m):
    """steam mains along the north and west walls, risers to the ceiling, brackets and flanges; iron-framed clerestory windows in the upper bays (V1 draft 2: the upper wall was a bare plane)"""
    K.layer(m, 'dress')
    # west wall main (along y) at z 40 with brackets, three risers to the ceiling mains
    W.pipe_h(K, 'y', X0 + 34.0, Y0 + 40.0, Y1 - 40.0, 40.0, 14.0, mat='ironp')
    for y in [Y0 + 60.0 + k * 110.0 for k in range(10)]:
        K.rbox([X0 + 2.0, y - 4.0, 32.0, X0 + 34.0, y + 4.0, 38.0], S['iron'], c=0.3)
        K.rbox([X0 + 2.0, y - 4.0, 42.0, X0 + 34.0, y + 4.0, 48.0], S['iron'], c=0.3)
    for y in (2700.0, 3000.0, 3300.0):
        W.pipe_v(K, X0 + 34.0, y, 40.0, C - 36.0, 9.0, mat='ironp')
        W.pipe_h(K, 'x', y, X0 + 34.0, X0 + 70.0, 40.0, 9.0, mat='ironp', collars=False)
        # a valve on the branch: bonnet, stem and handwheel
        K.soup.add(S['iron'], lathe(X0 + 60.0, y, 40.0, [(12.0, 0.0), (12.0, 14.0), (6.0, 18.0)], sides=10, axis='z'))
        K.rbox([X0 + 58.0, y - 1.5, 58.0, X0 + 62.0, y + 1.5, 76.0], S['steel'], c=0.2)
        W.ring_flat(K.soup, X0 + 60.0, y, 76.0, 10.0, 12.5, 2.5, MAT['bronze'], sides=18)
    # north wall main (along x) at z 90 with brackets, a drop to the floor valve at each end
    W.pipe_h(K, 'x', Y1 - 40.0, X0 + 60.0, X1 - 60.0, 90.0, 12.0, mat='ironp')
    for x in [X0 + 90.0 + k * 100.0 for k in range(11)]:
        K.rbox([x - 4.0, Y1 - 40.0, 80.0, x + 4.0, Y1 - 1.0, 84.0], S['iron'], c=0.3)
        K.rbox([x - 4.0, Y1 - 40.0, 96.0, x + 4.0, Y1 - 1.0, 100.0], S['iron'], c=0.3)
    # clerestory windows: iron frames with a dark pane and mullions in every bay between the piers (north and west walls)
    for xc in [P_ + 100.0 for P_ in PIERS[:-1]]:
        K.rbox([xc - 66.0, Y1 - 5.0, 110.0, xc + 66.0, Y1 - 1.0, 236.0], S['iron'], c=0.6)
        K.rbox([xc - 58.0, Y1 - 6.5, 118.0, xc + 58.0, Y1 - 4.5, 228.0], MAT['black'], c=0.2)
        for mx in (xc - 29.0, xc, xc + 29.0):
            K.rbox([mx - 1.8, Y1 - 7.5, 118.0, mx + 1.8, Y1 - 4.0, 228.0], S['iron'], c=0.2)
        K.rbox([xc - 58.0, Y1 - 7.5, 171.0, xc + 58.0, Y1 - 4.0, 175.0], S['iron'], c=0.2)
    for yc in (2500.0, 2700.0, 2900.0, 3100.0, 3300.0, 3500.0):
        K.rbox([X0 + 1.0, yc - 66.0, 110.0, X0 + 5.0, yc + 66.0, 236.0], S['iron'], c=0.6)
        K.rbox([X0 + 4.5, yc - 58.0, 118.0, X0 + 6.5, yc + 58.0, 228.0], MAT['black'], c=0.2)
        for my in (yc - 29.0, yc, yc + 29.0):
            K.rbox([X0 + 4.0, my - 1.8, 118.0, X0 + 7.5, my + 1.8, 228.0], S['iron'], c=0.2)
        K.rbox([X0 + 4.0, yc - 58.0, 171.0, X0 + 7.5, yc + 58.0, 175.0], S['iron'], c=0.2)


def machines(m):
    """the floor between the camera and the drum: two feed-pump foundations (brick plinth, cylinder, crosshead, flywheel), a crate-and-rack cluster, a drum cluster"""
    K.layer(m, 'dress')
    for k, (px, py) in enumerate(((-4000.0, 3330.0), (-4430.0, 2620.0), (-4350.0, 3250.0))):
        if not keep_ok(px, py, 80.0):
            continue
        K.rbox([px - 60.0, py - 38.0, F, px + 60.0, py + 38.0, F + 28.0], S['brick2'], c=1.0)
        K.rbox([px - 62.0, py - 40.0, F + 28.0, px + 62.0, py + 40.0, F + 33.0], S['stone'], c=0.8)
        K.soup.add(S['iron'], lathe(px - 50.0, py, F + 33.0 + 22.0, [(18.0, 0.0), (18.0, 70.0), (13.0, 76.0)], sides=14, axis='x'))
        K.rbox([px + 22.0, py - 10.0, F + 33.0, px + 36.0, py + 10.0, F + 62.0], S['iron'], c=0.5)
        K.rbox([px + 20.0, py - 4.0, F + 52.0, px + 50.0, py + 4.0, F + 60.0], S['steel'], c=0.3)
        K.soup.add(S['iron'], lathe(px + 30.0, py + 30.0, F + 33.0 + 40.0, [(36.0, 0.0), (36.0, 6.0), (6.0, 6.0), (6.0, 14.0)], sides=22, axis='y'))
        K.rbox([px - 2.0, py + 28.0, F + 33.0, px + 4.0, py + 34.0, F + 33.0 + 40.0], S['iron'], c=0.3)
        K.clip(m, [px - 62.0, py - 40.0, F, px + 62.0, py + 40.0, F + 80.0], id='bv_pump_clip_%d' % k, layer='bv_dress')
        W.pipe_h(K, 'x', py - 28.0, px - 130.0, px - 60.0, F + 40.0, 6.0, mat='ironp', collars=False)
    # a standing cluster of oil drums by the pumps
    R = NC.rng(77)
    for k, (x, y) in enumerate(((-4220.0, 2570.0), (-4245.0, 2595.0), (-4210.0, 2600.0), (-4470.0, 2570.0), (-4492.0, 2592.0), (-3990.0, 3235.0), (-4014.0, 3258.0), (-3975.0, 3262.0), (-4120.0, 3330.0), (-4146.0, 3350.0), (-4060.0, 3150.0), (-4086.0, 3168.0), (-4040.0, 3180.0))):
        if keep_ok(x, y, 20.0):
            _drum(m, x, y, [MAT['redp'], S['steel'], MAT['bluep'], S['rust']][k % 4], 20 + k)
    if keep_ok(-4210.0, 3150.0, 45.0):
        _mound(-4210.0, 3150.0, 46.0, 30.0, S['coal'], 31)


def wheel_floor(m):
    """the floor in front of the plinth (wheel camera): a rope-and-post barrier along the plinth front, a tool cart with spare parts, a coiled hose and chain, oil stains and floor grates"""
    K.layer(m, 'dress')
    bx = -4290.0
    ys = [2800.0, 2870.0, 2935.0, 3065.0, 3130.0, 3200.0]
    for y in ys:                                                                   # iron posts with turned caps
        K.rbox([bx - 3.0, y - 3.0, F, bx + 3.0, y + 3.0, F + 40.0], S['iron'], c=0.4)
        K.soup.add(MAT['bronze'], lathe(bx, y, F + 40.0, [(4.5, 0.0), (4.5, 3.0), (2.5, 6.0)], sides=10, axis='z'))
    for a, b in zip(ys[:-1], ys[1:]):                                              # a rope hung between each pair, sagging to the middle
        ym = (a + b) / 2.0
        K.rbox([bx - 1.0, a, F + 34.0, bx + 1.0, ym, F + 37.0], MAT['redp'], c=0.2)
        K.rbox([bx - 1.0, ym, F + 33.0, bx + 1.0, b, F + 36.0], MAT['redp'], c=0.2)
    # a tool cart with spare parts (clipped), beside the lane
    tx, ty = -4130.0, 3125.0
    if keep_ok(tx, ty, 50.0):
        K.rbox([tx - 38.0, ty - 18.0, F + 14.0, tx + 38.0, ty + 18.0, F + 18.0], S['iron'], c=0.5)
        K.rbox([tx - 38.0, ty - 18.0, F + 18.0, tx + 38.0, ty - 15.0, F + 30.0], S['iron'], c=0.3)
        K.rbox([tx - 38.0, ty + 15.0, F + 18.0, tx + 38.0, ty + 18.0, F + 30.0], S['iron'], c=0.3)
        for wx_, wy_ in ((tx - 30.0, ty - 14.0), (tx + 30.0, ty - 14.0), (tx - 30.0, ty + 14.0), (tx + 30.0, ty + 14.0)):
            K.soup.add(MAT['black'], lathe(wx_, wy_ - 2.0, F + 7.0, [(7.0, 0.0), (7.0, 4.0)], sides=12, axis='y'))
        rod((tx - 40.0, ty - 14.0, F + 18.0), (tx - 52.0, ty - 14.0, F + 48.0), 1.2, S['iron'])
        rod((tx - 40.0, ty + 14.0, F + 18.0), (tx - 52.0, ty + 14.0, F + 48.0), 1.2, S['iron'])
        rod((tx - 52.0, ty - 14.0, F + 48.0), (tx - 52.0, ty + 14.0, F + 48.0), 1.2, S['iron'])
        K.soup.add(S['steel'], lathe(tx - 20.0, ty, F + 20.0, [(5.0, 0.0), (5.0, 26.0)], sides=10, axis='x'))
        K.soup.add(S['rust'], lathe(tx + 10.0, ty - 6.0, F + 20.0, [(6.0, 0.0), (6.0, 14.0)], sides=10, axis='z'))
        K.rbox([tx + 16.0, ty + 2.0, F + 18.0, tx + 34.0, ty + 12.0, F + 28.0], S['steel'], c=0.5)
        K.clip(m, [tx - 55.0, ty - 20.0, F, tx + 40.0, ty + 20.0, F + 50.0], id='bv_cart_clip', layer='bv_dress')
    # a coil of hose and a coil of chain on the floor
    for i, (r0, r1) in enumerate(((10.0, 15.0), (15.0, 20.0), (20.0, 25.0))):
        W.ring_flat(K.soup, -4000.0, 3125.0, F + i * 5.0, r0, r1, 5.0, S['iron'], sides=20)
    for i, (r0, r1) in enumerate(((6.0, 10.0), (10.0, 14.0), (14.0, 18.0), (6.0, 10.0))):
        W.ring_flat(K.soup, -4215.0, 3175.0, F + i * 3.5, r0, r1, 3.5, S['steel'], sides=16)
    # oil stains (flat dark patches) and two floor grates
    for (x, y, a, b) in ((-4160.0, 2900.0, 34.0, 20.0), (-4050.0, 3030.0, 26.0, 16.0), (-4230.0, 3070.0, 40.0, 22.0)):
        K.rbox([x - a, y - b, F + 0.3, x + a, y + b, F + 0.6], MAT['black'], c=0.1)
    for (x, y) in ((-4150.0, 2870.0), (-4040.0, 3195.0)):
        K.rbox([x - 36.0, y - 20.0, F, x + 36.0, y + 20.0, F + 1.4], S['grate'], c=0.2)
        K.rbox([x - 38.0, y - 22.0, F, x + 38.0, y - 20.0, F + 1.8], S['iron'], c=0.2)
        K.rbox([x - 38.0, y + 20.0, F, x + 38.0, y + 22.0, F + 1.8], S['iron'], c=0.2)


def lights(m):
    """warm work lamps in pools (hung below the truss line so the beams do not smear the floor), a key on the drum"""
    K.layer(m, 'lights')
    pools = [(-4010.0, 2500.0, 2300, 1.3, 1.3, 'bv_lamp_desk'), (-4600.0, 3120.0, 2400, 2.0, 1.6, 'bv_lamp_bay_w'),
             (-3990.0, 2800.0, 2300, 2.2, 1.6, 'bv_lamp_door'), (-4180.0, 3380.0, 2500, 1.2, 1.3, 'bv_lamp_organ'), (-3900.0, 3150.0, 2300, 1.9, 1.5, 'bv_lamp_bench'),
             (-4800.0, 2600.0, 2400, 1.0, 1.3, 'bv_lamp_sw'), (-4750.0, 3250.0, 2400, 1.0, 1.3, 'bv_lamp_nw')]
    for x, y, kelvin, inten, rad, idn in pools:
        B.fixture(m, 'pendant_warm', (x, y, 150.0), 0.0, kelvin=kelvin, intensity=inten, radius=rad, group='emergency', bake='baked', zone='vault', layer='bv_lights', id=idn)
        rod((x, y, 150.0), (x, y, C - 58.0), 0.9, S['iron'])
    B.fixture(m, 'caged_bar', (-4620.0, 2740.0, C - 66.0), 0.0, kelvin=3000, intensity=0.8, radius=1.1, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_bar_intake')
    B.fixture(m, 'beacon_wall', (LEVER_X + 110.0, Y0 + 1.0, F + 120.0), 90.0, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_beacon_lever')
    B.fixture(m, 'bulkhead', (-4700.0, Y1 - 1.0, GAL_Z + 120.0), 270.0, kelvin=3200, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_bulk_gallery')
    B.fixture(m, 'wall_sconce', (X1 - 1.0, 2960.0, F + 150.0), 270.0, kelvin=2500, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_sconce_door')
    # A bracket-mounted service spot rakes across the reverser handle and its brass frame.
    lever_mount = (LEVER_X - 62.0, Y0 + 92.0, F + 225.0)
    lever_target = (LEVER_X, Y0 + 12.0, F + 76.0)
    d = [v - a for v, a in zip(lever_target, lever_mount)]
    yaw = math.degrees(math.atan2(d[1], d[0]))
    tilt = math.degrees(math.atan2(math.hypot(d[0], d[1]), -d[2]))
    ids = B.fixture(m, 'track_spot', lever_mount, facing=yaw, kelvin=3000, intensity=2.2, radius=1.35,
                    group='emergency', bake='baked', zone='vault', layer='bv_lights', id='bv_lever_key')
    m.update(ids[0], angles=[-round(tilt, 1), round(yaw, 1), 0.0])
    dx = [v - a for v, a in zip(lever_target, m.get(ids[1])['origin'])]
    ln = math.sqrt(sum(v * v for v in dx))
    m.update(ids[1], dir=[round(v / ln, 4) for v in dx], inner=18.0, outer=33.0, shadows=True)
    rod((lever_mount[0], Y0, lever_mount[2]), lever_mount, 1.25, S['iron'])
    # the key: a track spot on a rod above the door lane, aimed at the drum's east face (as the Terminus' machine key, bake 'bounce')
    top = (-4090.0, 2900.0, 170.0)
    aim = (SPOKE_FACE, DRUM[1], DRUM[2] - 20.0)
    d = [aim[i] - top[i] for i in range(3)]
    ln = math.sqrt(sum(v * v for v in d))
    yaw = math.degrees(math.atan2(d[1], d[0]))
    tilt = math.degrees(math.atan2(math.hypot(d[0], d[1]), -d[2]))
    ids = B.fixture(m, 'track_spot', top, facing=yaw, kelvin=2800, intensity=1.0, group='emergency', bake='bounce', zone='vault', layer='bv_lights', id='bv_drum_key')
    m.update(ids[0], angles=[-round(tilt, 1), round(yaw, 1), 0.0])
    m.update(ids[1], dir=[round(v / ln, 4) for v in d], intensity=float(os.environ.get('SZ_VAULT_KEY', '36.0')), radius=330.0, inner=22.0, outer=44.0)
    rod((top[0], top[1], top[2]), (top[0], top[1], C - 58.0), 0.9, S['iron'])


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'vault', [X0, Y0, F - 16.0, X1 + WT, Y1, C + 14.0], layer='bv_gameplay', id='zone_vault')
    # minute 23:58 (modules/egg.gsc): the organ console's keyboard front (the console stands at -4180, 3440; its clip face is y 3408 and its keyboard y 3410..3434: the use points stand 2 in front of the clip, the players face north) and the blower drum's east face (the lamps)
    B.marker(m, 'egg_organ', (-4180.0, 3406.0, F), name='organ_console', yaw=270.0, layer='bv_gameplay', id='bv_marker_egg_organ')
    B.marker(m, 'egg_blower', (SPOKE_FACE + 6.0, DRUM[1], DRUM[2] + 14.0), name='blower_lamps', yaw=0.0, layer='bv_gameplay', id='bv_marker_egg_blower')
    sp = [('bv_spawn_intake', (INTAKE[0], INTAKE[1], F), 0.0, 'ground'), ('bv_spawn_sw', (-4700.0, 2480.0, F), 90.0, 'ground'), ('bv_spawn_ne', (-4150.0, 3380.0, F), 270.0, 'ground'),
          ('bv_spawn_nw', (-4800.0, 3380.0, F), 270.0, 'ground'), ('bv_spawn_chase_n', (-4700.0, Y1 - 54.0, F), 270.0, 'wall'), ('bv_spawn_tube', (X0 + 54.0, 3470.0, F), 0.0, 'wall'),
          ('bv_spawn_chase_w', (X0 + 54.0, 2600.0, F), 0.0, 'wall'), ('bv_spawn_duct', (-4300.0, 3150.0, C), 270.0, 'ceiling')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='bv_gameplay', id=idn)
    K.rbox([-4760.0, Y1 - 1.4, F + 4.0, -4700.0, Y1 - 0.3, F + 50.0], MAT['black'], c=0.3)
    K.rbox([X0 + 0.3, 2570.0, F + 4.0, X0 + 1.4, 2630.0, F + 50.0], MAT['black'], c=0.3)
    REPORT['spawners'] = [s[0] for s in sp]


def cameras(m):
    """look cameras at eye height (60 over the floor), level (pitch 0), from the long diagonals"""
    K.layer(m, 'cams')
    eye = F + 60.0
    cams = [('west_vault_door', (-3840.0, 2690.0, eye), 166.0), ('west_vault_lever', (-4250.0, 2640.0, eye), 270.0), ('west_vault_wheel', (-3860.0, 3060.0, eye), 180.0),
            ('west_vault_organ', (-3860.0, 2520.0, eye), 135.0)]
    for nm, at, yaw in cams:
        B.camera(m, nm, at, yaw, pitch=0.0, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    floor_work(m)
    blower(m)
    hoist(m)
    desk(m)
    organ(m)
    import vayle_pages as VP
    REPORT['vayle_page_6'] = VP.place(m, 6, 'bv_joinery', B)           # on the organ console's east panel
    intake(m)
    lever_wall(m)
    gallery(m)
    dressing(m)
    pipework(m)
    machines(m)
    wheel_floor(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='bv_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
