r"""west_parlour: the Parlour (bible zone 16), the Atmospheric's 1893 booking and dispatch salon (worker S-W, 1 Dec 2026; W1-WEST.md).

    called by station_doc.build:  west_parlour.build(m)

Box x -3800..-2064, y 2600..3400, floor -384, ceiling 64 (448 high). Walls: south y 2584..2600 (the Capsule Post's OLD_STATION hatch stands on it at x -2508), north 3400..3416,
west x -3816..-3800 (D10, Vayle's bronze doors, y 2654..2846; capsule No. 12 on its cradle in a framed arch north of them), east -2064..-2048 (the Breach's mouth, y 3040..3380).
Plan, west to east: the fork wall and the wheel on the north wall, the listening horn and its ring of velvet seats (-3040, 2900), the ticket desk with its brass grille on the
south wall (x -3060..-2760, a wall spawner behind it), the dispatch desk island (x -2880..-2560, y 3010..3090) with its four carrier hatches and Vayle's long-case clock behind
it, the Bon Voyages bay on the north wall (x -2250), the revolver wall buy on the south wall (x -3290). The Capsule Post's pipe crosses the room at z -73 (x -2508 north from
the hatch to y 2904, then east): iron hangers from the ceiling carry it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
from west_common import B, P, MAT, copy_get, lathe, strata_face  # noqa: E402
import north_common as NC  # noqa: E402
import hall_body as HB  # noqa: E402
import parlour_furnish as PF  # noqa: E402

K = NC.Kit('pa', None)
MAT['carpet_r'] = 'w/carpet_pattern_05_red'
MAT['carpet_g'] = 'w/carpet_pattern_03'
MAT['carpet_b'] = 'w/carpet_office_01'
MAT['copper'] = 'w/metal_bare_copper_ribbed_01'
REPORT = K.report
LAYERS = ('pa_shell', 'pa_joinery', 'pa_dress', 'pa_lights', 'pa_gameplay', 'pa_cams')

X0, X1, Y0, Y1 = -3800.0, -2064.0, 2600.0, 3400.0
F, C = -384.0, 64.0
WT = 16.0
D10 = (2654.0, 2846.0, F, F + 240.0)         # west wall y range, z range
MOUTH = (3040.0, 3380.0, F, -96.0)           # east wall y range, z range (the Breach)
D9 = (-3640.0, -3528.0, F, F + 112.0)        # S-Y: the Zero Kings' hole in the south wall (x range, z range): D9 to the Boneyard (boneyard_yard.py)
HATCH_X = -2508.0
PIL_S = [-3720.0, -3480.0, -3090.0, -2730.0, -2350.0, -2150.0]
PIL_N = [-3720.0, -3330.0, -3150.0, -2950.0, -2750.0, -2550.0, -2330.0, -2160.0]
DADO_TOP = F + 96.0
TUBE_Z = -73.0


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    B.floor(m, [X0, Y0, X1, Y1], F, MAT['parquet'], id='pa_floor')
    B.ceiling(m, [X0, Y0, X1, Y1], C, MAT['beige'], id='pa_ceiling')
    B.wall(m, [X0 - WT, Y0 - WT, F - 16.0, X1 + WT, Y0, C + 8.0], MAT['tile'], axis='x', openings=[(D9[0], D9[1], D9[2], D9[3])], mode='collision', id='pa_wall_s')
    B.floor(m, [D9[0], Y0 - WT, D9[1], Y0], F, MAT['parquet'], id='pa_floor_d9')
    B.wall(m, [X0 - WT, Y1, F - 16.0, X1 + WT, Y1 + WT, C + 8.0], MAT['tile'], axis='x', mode='collision', id='pa_wall_n')
    B.wall(m, [X0 - WT, Y0, F - 16.0, X0, Y1, C + 8.0], MAT['tile'], axis='y', openings=[(D10[0], D10[1], D10[2], D10[3])], mode='collision', id='pa_wall_w')
    B.wall(m, [X1, Y0, F - 16.0, X1 + WT, Y1, C + 8.0], MAT['tile'], axis='y', openings=[(MOUTH[0], MOUTH[1], MOUTH[2], MOUTH[3])], mode='collision', id='pa_wall_e')
    B.floor(m, [X0 - WT, D10[0], X0, D10[1]], F, MAT['parquet'], id='pa_floor_d10')
    B.floor(m, [X1, MOUTH[0], X1 + WT, MOUTH[1]], F, MAT['concrete_d'], id='pa_floor_mouth')
    # old leftovers of the base room above the cut (its slab and walls over -16) are cut here too
    B.replace(m, box=[X0, Y0 + 1.0, -20.0, X1, Y1, 140.0], what=['render', 'collision', 'nav'], id='pa_cut_old_ceiling')
    B.replace(m, box=[X0, Y0 + 1.0, -420.0, X1, Y1, -20.0], what=['render', 'collision', 'nav'], id='pa_cut_old_room')
    top = C
    bands = [(F - 20.0, DADO_TOP, MAT['green']), (DADO_TOP, DADO_TOP + 0.01, MAT['walnut']), (DADO_TOP, top, MAT['gbrick'])]
    south = P.wall_face('x', Y0 + 0.5, X0, X1, F, top, +1)
    north = P.wall_face('x', Y1 - 0.5, X0, X1, F, top, -1)
    west = P.wall_face('y', X0 + 0.5, Y0, Y1, F, top, +1, openings=[(D10[0], D10[1], D10[2], D10[3])])
    east = P.wall_face('y', X1 - 0.5, Y0, Y1, F, top, -1, openings=[(MOUTH[0], MOUTH[1], MOUTH[2], MOUTH[3])])
    # dado (green) and glazed brick (white) as separate runs: the face is cut at DADO_TOP by the rects; draw twice with z limits
    for axis, plane, a0, a1, facing, ops in (('x', Y0 + 0.5, X0, X1, +1, [D9]), ('x', Y1 - 0.5, X0, X1, -1, []), ('y', X0 + 0.5, Y0, Y1, +1, [D10]), ('y', X1 - 0.5, Y0, Y1, -1, [MOUTH])):
        K.soup.add(MAT['green'], P.wall_face(axis, plane, a0, a1, F, DADO_TOP, facing, openings=[(o[0], o[1], o[2], o[3]) for o in ops]))
        K.soup.add(MAT['gbrick'], P.wall_face(axis, plane, a0, a1, DADO_TOP + 6.0, top, facing, openings=[(o[0], o[1], o[2], o[3]) for o in ops]))
    # the 6 high wall strip between the dado and the tile: a walnut rail with a brass cap, a skirting, the cornice
    SK = [(0.2, 0.0), (2.2, 0.0), (2.2, 9.0), (1.2, 11.0), (0.2, 11.0)]
    RAIL = [(0.2, 0.0), (2.6, 0.0), (2.6, 4.0), (1.4, 6.0), (0.2, 6.0)]
    CAP = [(0.2, 6.0), (3.0, 6.0), (3.0, 8.0), (0.2, 8.0)]
    COR = [(0.2, -16.0), (2.0, -16.0), (2.0, -10.0), (6.0, -4.0), (6.0, 0.0), (0.2, 0.0)]

    def run(a, b, z):
        K.soup.add(MAT['walnut'], P.strip(a, b, [(d, zz + z) for d, zz in SK]))
        K.soup.add(MAT['walnut'], P.strip(a, b, [(d, zz + DADO_TOP) for d, zz in RAIL]))
        K.soup.add(MAT['brass'], P.strip(a, b, [(d, zz + DADO_TOP) for d, zz in CAP]))
        K.soup.add(MAT['walnut2'], P.strip(a, b, [(d, zz + top) for d, zz in COR]))
    for a, b in HB.spans(X0, X1, [(D9[0] - 6.0, D9[1] + 6.0)]):
        run((a, Y0), (b, Y0), F)
    for a, b in HB.spans(X0, X1, []):
        run((b, Y1), (a, Y1), F)
    for a, b in HB.spans(Y0, Y1, [(D10[0] - 8.0, D10[1] + 8.0)]):
        run((X0, b), (X0, a), F)
    for a, b in HB.spans(Y0, Y1, [(MOUTH[0] - 6.0, MOUTH[1] + 6.0)]):
        run((X1, a), (X1, b), F)
    # the Breach's mouth: a ragged brick reveal cut through the old wall (the 1983 hole), irregular teeth on the lintel
    for k, yy in enumerate(range(int(MOUTH[0]) - 8, int(MOUTH[1]) + 8, 28)):
        d = 4.0 + (k * 7 % 13)
        K.rbox([X1 - 1.0, yy, MOUTH[3] - 2.0 - d, X1 + WT + 1.0, yy + 26.0, MOUTH[3]], MAT['brick'], c=0.6)
    for yy in (MOUTH[0] - 10.0, MOUTH[1]):
        K.rbox([X1 - 1.0, yy, F, X1 + WT + 1.0, yy + 10.0, MOUTH[3]], MAT['brick'], c=0.6)
    # coffers: walnut beams under the plaster ceiling, a grid of 108 by 100, 8 deep; ceiling roses at the beam crossings of the chandeliers
    nx = int((X1 - X0) / 108.0)
    for i in range(nx + 1):
        x = X0 + 4.0 + i * (X1 - X0 - 8.0) / nx
        K.rbox([x - 5.0, Y0, C - 9.0, x + 5.0, Y1, C], MAT['walnut2'], c=0.6)
    for j in range(9):
        y = Y0 + 6.0 + j * (Y1 - Y0 - 12.0) / 8.0
        K.rbox([X0, y - 5.0, C - 9.0, X1, y + 5.0, C], MAT['walnut2'], c=0.6)
    # pilasters
    for xs, y0, sg in ((PIL_S, Y0, +1.0), (PIL_N, Y1, -1.0)):
        for x in xs:
            ya, yb = (y0, y0 + sg * 12.0) if sg > 0 else (y0 + sg * 12.0, y0)
            K.rbox([x - 13.0, ya, F, x + 13.0, yb, F + 6.0], MAT['walnut'], c=0.6)
            K.rbox([x - 11.0, ya, F + 6.0, x + 11.0, yb, C - 8.0], MAT['gbrick'], c=0.6)
            K.rbox([x - 12.0, ya, F + 6.0, x + 12.0, yb, DADO_TOP], MAT['green'], c=0.5)
            K.rbox([x - 14.0, ya, C - 12.0, x + 14.0, yb, C], MAT['brass'], c=0.6)
            K.clip(m, [x - 13.0, min(ya, yb), F, x + 13.0, max(ya, yb), C - 12.0], id=K.nid('pa_pil_clip'), layer='pa_joinery')
    K.layer(m, 'shell')


def hangers(m):
    """iron straps from the ceiling to the Capsule Post's pipe (z -73, 62 across): along x -2508 from the hatch to y 2904, then east along y 2904"""
    K.layer(m, 'joinery')
    n = 0
    for y in (2660.0, 2760.0, 2860.0):
        K.rbox([HATCH_X - 3.0, y - 3.0, TUBE_Z + 30.0, HATCH_X + 3.0, y + 3.0, C], MAT['steel2'], c=0.3)
        K.rbox([HATCH_X - 34.0, y - 2.0, TUBE_Z - 33.0, HATCH_X + 34.0, y + 2.0, TUBE_Z - 29.0], MAT['steel2'], c=0.3)
        n += 1
    for x in (-2420.0, -2330.0, -2240.0, -2150.0):
        K.rbox([x - 3.0, 2901.0, TUBE_Z + 30.0, x + 3.0, 2907.0, C], MAT['steel2'], c=0.3)
        K.rbox([x - 2.0, 2870.0, TUBE_Z - 33.0, x + 2.0, 2938.0, TUBE_Z - 29.0], MAT['steel2'], c=0.3)
        n += 1
    REPORT['hangers'] = n


# ------------------------------------------------------------------------------------------------ joinery
def fork_wall(m):
    """the fork wall: 144 steel tuning forks in a walnut frame on the north wall (12 rows of 12), each stamped with a class; x -3700..-3340"""
    K.layer(m, 'joinery')
    xa, xb, za, zb = -3700.0, -3340.0, F + 90.0, F + 250.0
    y = Y1
    K.rbox([xa - 8.0, y - 7.0, za - 8.0, xb + 8.0, y - 0.5, zb + 8.0], MAT['walnut'], c=1.0)
    K.rbox([xa, y - 7.5, za, xb, y - 6.5, zb], MAT['walnut2'], c=0.2)                      # the baize
    cols, rows = 12, 12
    for r in range(rows):
        for c in range(cols):
            x = xa + 15.0 + c * (xb - xa - 30.0) / (cols - 1)
            z = za + 8.0 + r * (zb - za - 16.0) / (rows - 1)
            L = 9.0 + (c + r * 3) % 5                        # the pitches differ
            K.rbox([x - 0.6, y - 9.0, z - 1.2, x + 0.6, y - 6.5, z + 1.2], MAT['alu'], c=0.1)
            K.rbox([x - 2.0, y - 9.0, z + 1.2, x - 1.0, y - 8.0, z + 1.2 + L], MAT['alu'], c=0.1)
            K.rbox([x + 1.0, y - 9.0, z + 1.2, x + 2.0, y - 8.0, z + 1.2 + L], MAT['alu'], c=0.1)
    cls = copy_get('pa_fork_classes', 'FIRST CLASS' + chr(10) + 'SECOND CLASS' + chr(10) + 'DEEP PASSAGE').split(chr(10))
    for k, t in enumerate(cls[:3]):
        B.sign(m, text=t, at=(xa + 60.0 + k * 120.0, y - 9.6, za - 4.0), normal=(0.0, -1.0, 0.0), size=(80.0, 7.0), font='bahnschrift', color=[0.15, 0.1, 0.05], background=[0.85, 0.75, 0.45],
               layer='pa_joinery', id='pa_fork_class_%d' % k)
    B.sign(m, text=copy_get('pa_forks', 'VAYLE PITCH STANDARDS - SOUND ONCE ONLY'), at=((xa + xb) / 2.0, y - 8.0, zb + 14.0), normal=(0.0, -1.0, 0.0), size=(210.0, 12.0), font='bahnschrift',
           color=[0.15, 0.1, 0.05], background=[0.85, 0.75, 0.45], layer='pa_joinery', id='pa_fork_plaque')


def horn(m):
    """the listening horn (a brass cone on a walnut stand, mouth east) and the ring of velvet seats round (-3040, 2900)"""
    K.layer(m, 'joinery')
    hx, hy = -3300.0, 2900.0
    K.rbox([hx - 40.0, hy - 28.0, F, hx + 36.0, hy + 28.0, F + 22.0], MAT['walnut'], c=1.2)
    K.soup.add(MAT['copper'], lathe(hx - 30.0, hy, F + 66.0, [(8.0, 0.0), (11.0, 40.0), (16.0, 80.0), (27.0, 115.0), (54.0, 160.0)], sides=20, axis='x'))
    K.soup.add(MAT['black'], lathe(hx + 130.4, hy, F + 66.0, [(30.0, 0.0), (30.0, 6.2)], sides=20, axis='x'))
    K.soup.add(MAT['bronze'], lathe(hx + 128.0, hy, F + 66.0, [(54.0, 0.0), (56.0, 4.0), (56.0, 8.0)], sides=20, axis='x'))
    for dy in (-20.0, 20.0):
        K.rbox([hx - 4.0, hy + dy - 3.0, F + 22.0, hx + 4.0, hy + dy + 3.0, F + 66.0], MAT['brass'], c=0.4)
    K.clip(m, [hx - 40.0, hy - 28.0, F, hx + 40.0, hy + 28.0, F + 100.0], id='pa_horn_clip', layer='pa_joinery')
    B.sign(m, text=copy_get('pa_horn', 'LINE MONITOR - LISTEN FOR HUM'), at=(hx - 2.0, hy - 28.5, F + 12.0), normal=(0.0, -1.0, 0.0), size=(46.0, 7.0), font='bahnschrift', color=[0.15, 0.1, 0.05],
           background=[0.85, 0.75, 0.45], layer='pa_joinery', id='pa_horn_plate')
    import math
    cx, cy, R = -3040.0, 2900.0, 118.0
    for k in range(6):
        a = math.radians(150.0 + k * 60.0 - 30.0 + 0.0)
        if k in (0, 3):
            continue
        sx, sy = cx + R * math.cos(a), cy + R * math.sin(a)
        yaw = math.degrees(a) + 180.0
        K.place(m, 'cp_disco_restaurant_chair_lod0', sx, sy, yaw=yaw, z=F, id='pa_seat_%d' % k, layer='pa_joinery', clip=True)
        K.soup.add(MAT['velvet'], P.bevel_box(sx - 14.0, sy - 14.0, F + 18.0, sx + 14.0, sy + 14.0, F + 24.0, c=4.0, top=2.0))
    # a ring of brass inlaid in the parquet round the seats
    W.ring_flat(K.soup, cx, cy, F + 0.2, 133.0, 137.0, 0.6, MAT['brass'])


def ticket_desk(m):
    """the ticket desk with its brass grille on the south wall x -3060..-2760: counter, grille, a bell, two plates; the door behind is the wall spawner's"""
    K.layer(m, 'joinery')
    x0, x1, y = -3060.0, -2760.0, Y0 + 40.0
    K.rbox([x0, Y0 + 4.0, F, x1, y, F + 6.0], MAT['dark'], c=0.6)
    K.rbox([x0, Y0 + 4.0, F + 6.0, x1, y, F + 40.0], MAT['walnut2'], c=1.0)
    for i in range(int((x1 - x0) / 50.0)):
        xa = x0 + 4.0 + i * 50.0
        K.rbox([xa, y - 1.4, F + 10.0, xa + 42.0, y + 0.4, F + 36.0], MAT['walnut'], c=0.5)
    K.rbox([x0 - 2.0, Y0 + 2.0, F + 40.0, x1 + 2.0, y + 4.0, F + 43.0], MAT['walnut'], c=0.8)
    K.clip(m, [x0, Y0 + 2.0, F, x1, y + 4.0, F + 46.0], id='pa_ticket_clip', layer='pa_joinery')
    # the grille above: brass bars from 43 to 100 with a wicket gap of 36
    gz0, gz1 = F + 62.0, F + 112.0
    for i in range(int((x1 - x0) / 6.0)):
        xa = x0 + 3.0 + i * 6.0
        if -2930.0 < xa < -2894.0:
            continue
        K.rbox([xa - 0.7, y - 2.0, gz0, xa + 0.7, y - 0.6, gz1], MAT['brass'], c=0.1)
    for zz in (gz0 - 2.0, gz1):
        K.rbox([x0, y - 2.4, zz, x1, y - 0.2, zz + 3.0], MAT['brass'], c=0.4)
    K.rbox([x0, y - 2.4, F + 43.0, x1, y - 0.2, gz0 - 2.0], MAT['walnut'], c=0.4)
    B.sign(m, text=copy_get('pa_salon', 'THE ATMOSPHERIC - BOOKINGS'), at=((x0 + x1) / 2.0, y - 2.8, gz1 + 18.0), normal=(0.0, -1.0, 0.0), size=(150.0, 18.0), font='bahnschrift', color=[0.1, 0.07, 0.03],
           background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_sign_salon')
    B.sign(m, text=copy_get('pa_ticket_a', 'PASSAGE & TUNING'), at=(x0 + 60.0, y - 2.8, F + 52.0), normal=(0.0, -1.0, 0.0), size=(38.0, 6.0), font='bahnschrift', color=[0.1, 0.07, 0.03], background=[0.88, 0.78, 0.45],
           layer='pa_joinery', id='pa_ticket_a')
    B.sign(m, text=copy_get('pa_ticket_b', 'NO RETURN FARES'), at=(x1 - 60.0, y - 2.8, F + 52.0), normal=(0.0, -1.0, 0.0), size=(38.0, 6.0), font='bahnschrift', color=[0.1, 0.07, 0.03], background=[0.88, 0.78, 0.45],
           layer='pa_joinery', id='pa_ticket_b')
    K.place(m, 'p7_light_lamp_desk_vintage_01_on', -3020.0, y - 14.0, yaw=0.0, z=F + 43.0, id='pa_ticket_lamp', layer='pa_dress')
    # the back door: a walnut door in the wall behind the counter, ajar (dark leaf), the vent of the wall spawner
    K.rbox([-2924.0, Y0 + 0.1, F, -2884.0, Y0 + 0.6, F + 100.0], MAT['black'], c=0.2)


def dispatch_desk(m):
    """the dispatch desk: a walnut island 320 x 80, green leather top, four brass carrier hatches on its north edge, an engraved strip, lamps; Vayle's clock behind it"""
    K.layer(m, 'joinery')
    x0, x1, y0, y1 = -2880.0, -2560.0, 3010.0, 3090.0
    K.rbox([x0 + 4.0, y0 + 4.0, F, x1 - 4.0, y1 - 4.0, F + 6.0], MAT['dark'], c=0.6)
    K.rbox([x0 + 6.0, y0 + 6.0, F + 6.0, x1 - 6.0, y1 - 6.0, F + 34.0], MAT['walnut2'], c=1.2)
    K.rbox([x0, y0, F + 34.0, x1, y1, F + 38.0], MAT['walnut'], c=1.4)
    K.rbox([x0 + 8.0, y0 + 8.0, F + 38.0, x1 - 8.0, y1 - 8.0, F + 39.0], MAT['green'], c=0.3)
    K.clip(m, [x0, y0, F, x1, y1, F + 40.0], id='pa_dispatch_clip', layer='pa_joinery')
    for k in range(4):
        hx = x0 + 40.0 + k * 80.0
        K.rbox([hx - 22.0, y1 - 8.0, F + 39.0, hx + 22.0, y1 - 2.0, F + 62.0], MAT['brass'], c=1.0)
        K.rbox([hx - 15.0, y1 - 9.0, F + 42.0, hx + 15.0, y1 - 7.0, F + 56.0], MAT['black'], c=1.0)
        K.soup.add(MAT['bronze'], lathe(hx, y1 - 9.0, F + 49.0, [(10.0, 0.0), (10.0, -4.0)], sides=12, axis='y')) if False else None
        B.sign(m, text=copy_get('pa_hatch_%d' % (k + 1), 'LINE %d' % (k + 1)), at=(hx, y1 - 1.9, F + 66.0), normal=(0.0, 1.0, 0.0), size=(34.0, 5.0), font='bahnschrift', color=[0.1, 0.07, 0.03],
               background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_hatch_label_%d' % (k + 1))
    B.sign(m, text=copy_get('pa_dispatch', 'VERIFY PITCH BEFORE TUBE DISPATCH'), at=((x0 + x1) / 2.0, y0 - 0.2, F + 22.0), normal=(0.0, -1.0, 0.0), size=(200.0, 7.0), font='bahnschrift', color=[0.1, 0.07, 0.03],
           background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_dispatch_strip')
    K.place(m, 'p7_light_lamp_desk_vintage_01_on', x0 + 50.0, y0 + 24.0, yaw=0.0, z=F + 39.0, id='pa_dispatch_lamp_a', layer='pa_dress')
    K.place(m, 'p7_light_lamp_desk_vintage_01_on', x1 - 50.0, y0 + 24.0, yaw=0.0, z=F + 39.0, id='pa_dispatch_lamp_b', layer='pa_dress')
    K.place(m, 'p7_cai_chair_wood', (x0 + x1) / 2.0, y0 - 28.0, yaw=90.0, z=F, id='pa_dispatch_chair', layer='pa_dress')
    K.place(m, 'base_book_stack_02b', (x0 + x1) / 2.0 + 20.0, y0 + 40.0, yaw=10.0, z=F + 39.0, id='pa_dispatch_books', layer='pa_dress')
    # the long-case clock, standing against the north wall behind the desk (x -2850)
    cx, cy = -2850.0, Y1 - 10.0
    K.rbox([cx - 13.0, cy - 8.0, F, cx + 13.0, cy + 8.0, F + 14.0], MAT['walnut'], c=1.0)
    K.rbox([cx - 11.0, cy - 7.0, F + 14.0, cx + 11.0, cy + 7.0, F + 56.0], MAT['walnut2'], c=0.8)
    K.rbox([cx - 12.5, cy - 8.0, F + 56.0, cx + 12.5, cy + 8.0, F + 90.0], MAT['walnut'], c=1.0)
    K.soup.add(MAT['white'], lathe(cx, cy - 8.2, F + 72.0, [(8.0, 0.0), (8.0, -0.6)], sides=20, axis='y'))
    K.rbox([cx - 0.4, cy - 8.8, F + 72.0, cx + 0.4, cy - 8.3, F + 79.0], MAT['black'], c=0.1)
    K.rbox([cx - 0.4, cy - 8.8, F + 72.0, cx + 5.0, cy - 8.3, F + 72.8], MAT['black'], c=0.1)
    K.soup.add(MAT['brass'], lathe(cx, cy - 7.0, F + 36.0, [(4.0, 0.0), (4.0, -1.0)], sides=12, axis='y'))
    K.clip(m, [cx - 13.0, cy - 8.0, F, cx + 13.0, cy + 8.0, F + 90.0], id='pa_clock_clip', layer='pa_joinery')
    B.sign(m, text=copy_get('pa_clock', 'VAYLE STANDARD TIME'), at=(cx, cy - 8.6, F + 84.0), normal=(0.0, -1.0, 0.0), size=(20.0, 3.5), font='bahnschrift', color=[0.1, 0.07, 0.03], background=[0.88, 0.78, 0.45],
           layer='pa_joinery', id='pa_clock_text')


def capsule_arch(m):
    """capsule No. 12 on a brass cradle before a framed arch in the west wall (y 3040..3300), Vayle's portrait with the eyes cut out above the desk end (north wall x -3000)"""
    K.layer(m, 'joinery')
    import math
    yc, zc = 3170.0, F + 56.0
    # arch frame on the wall: two walnut piers and a segmental head, a recessed dark panel
    for yy in (3030.0, 3296.0):
        K.rbox([X0, yy, F, X0 + 10.0, yy + 14.0, F + 160.0], MAT['walnut'], c=1.0)
    K.rbox([X0, 3030.0, F + 150.0, X0 + 10.0, 3310.0, F + 168.0], MAT['walnut'], c=1.0)
    K.rbox([X0 + 0.3, 3044.0, F, X0 + 2.0, 3296.0, F + 150.0], MAT['black'], c=0.2)
    K.soup.add(MAT['brass'], lathe(X0 + 22.0, yc, zc, [(30.0, 0.0), (30.0, 30.0), (24.0, 120.0), (22.0, 140.0)], sides=20, axis='x')) if False else None
    # the capsule: a copper pill along y, 150 long, 56 across, a window on the east side; two cradle saddles
    K.soup.add(MAT['brass'], lathe(X0 + 62.0, yc - 76.0, zc, [(6.0, 0.0), (22.0, 10.0), (28.0, 30.0), (28.0, 122.0), (22.0, 142.0), (6.0, 152.0)], sides=20, axis='y'))
    K.soup.add(MAT['glass'], lathe(X0 + 90.5, yc - 12.0, zc, [(10.0, 0.0), (10.0, 0.8)], sides=16, axis='x')) if False else None
    K.rbox([X0 + 88.0, yc - 14.0, zc - 10.0, X0 + 90.0, yc + 14.0, zc + 12.0], MAT['glass'], c=0.5)
    for dy in (-40.0, 40.0):
        K.rbox([X0 + 40.0, yc + dy - 4.0, F, X0 + 84.0, yc + dy + 4.0, zc - 24.0], MAT['brass'], c=0.8)
        K.rbox([X0 + 40.0, yc + dy - 4.0, zc - 28.0, X0 + 84.0, yc + dy + 4.0, zc - 22.0], MAT['brass'], c=1.2)
    B.marker(m, 'egg_capsule', (X0 + 94.0, yc, F), name='capsule_12', yaw=0.0, layer='pa_gameplay', id='pa_marker_egg_capsule')       # minute 23:59 (modules/egg.gsc): the pill's room side; the lid and the tape are script models
    K.clip(m, [X0, yc - 82.0, F, X0 + 92.0, yc + 82.0, zc + 30.0], id='pa_capsule_clip', layer='pa_joinery')       # flush to the wall: the 36 unit slot behind the capsule held a player and no zombie (WALKABLE_OFF_NAV, integ check)
    B.sign(m, text=copy_get('pa_capsule12', 'CAPSULE NO. 12 - CONDEMNED'), at=(X0 + 92.2, yc, zc - 36.0), normal=(1.0, 0.0, 0.0), size=(52.0, 7.0), font='bahnschrift', color=[0.1, 0.07, 0.03],
           background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_capsule_plate')
    # the portrait: frame, a sepia canvas, the eyes cut out (two black slots), a brass nameplate; on the north wall between pilasters (-2950..-2750 holds the clock; the portrait hangs left of it)
    px, pz = -3050.0, F + 170.0
    K.rbox([px - 30.0, Y1 - 5.0, pz - 40.0, px + 30.0, Y1 - 0.5, pz + 40.0], MAT['walnut'], c=1.2)
    K.rbox([px - 24.0, Y1 - 5.4, pz - 34.0, px + 24.0, Y1 - 4.9, pz + 34.0], MAT['rust'], c=0.2)
    K.rbox([px - 14.0, Y1 - 5.6, pz + 8.0, px - 4.0, Y1 - 5.0, pz + 12.0], MAT['black'], c=0.1)
    K.rbox([px + 4.0, Y1 - 5.6, pz + 8.0, px + 14.0, Y1 - 5.0, pz + 12.0], MAT['black'], c=0.1)
    B.sign(m, text=copy_get('pa_portrait', 'JOSIAH VAYLE - FOUNDER, 1893'), at=(px, Y1 - 5.3, pz - 38.0), normal=(0.0, -1.0, 0.0), size=(44.0, 5.0), font='bahnschrift', color=[0.1, 0.07, 0.03],
           background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_portrait_plate')


def doors(m):
    """D10: Vayle's bronze double doors in the west wall (the door itself is the debris blocker; the frame, the lintel plate and two bronze leaves swung open into the wall are authored)"""
    K.layer(m, 'joinery')
    y0, y1 = D10[0], D10[1]
    for yy in (y0 - 12.0, y1):
        K.rbox([X0 - 4.0, yy, F, X0 + 8.0, yy + 12.0, D10[3] + 20.0], MAT['bronze'], c=1.0)
    K.rbox([X0 - 4.0, y0 - 12.0, D10[3], X0 + 8.0, y1 + 12.0, D10[3] + 20.0], MAT['bronze'], c=1.0)
    B.sign(m, text=copy_get('pa_door_d10', 'BELLOWS VAULT - KEEP CLOSED'), at=(X0 + 8.4, (y0 + y1) / 2.0, D10[3] + 10.0), normal=(1.0, 0.0, 0.0), size=(140.0, 12.0), font='bahnschrift',
           color=[0.1, 0.07, 0.03], background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_sign_d10')
    # gas fitting converted to electric: sconces on the pilasters beside the doors, the plates
    B.sign(m, text=copy_get('pa_gas_plate', 'LODESTAR 240V - LIVE'), at=(X0 + 0.6, y1 + 40.0, F + 120.0), normal=(1.0, 0.0, 0.0), size=(34.0, 6.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='pa_joinery', id='pa_sign_gas')


def voyage_bay(m):
    """the Bon Voyages bay on the north wall (machine at x -2250, y 3362): a walnut surround with a brass plate; the machine itself is the base's, moved by the edit file west_voyage.json"""
    K.layer(m, 'joinery')
    x = -2250.0
    for dx in (-52.0, 40.0):
        K.rbox([x + dx - 6.0, Y1 - 10.0, F, x + dx + 6.0, Y1, F + 150.0], MAT['walnut'], c=1.0)
    K.rbox([x - 58.0, Y1 - 10.0, F + 150.0, x + 46.0, Y1, F + 164.0], MAT['walnut'], c=1.0)
    B.sign(m, text=copy_get('pa_voyage_bay', 'DEPARTURE REFRESHMENTS'), at=(x - 6.0, Y1 - 0.6, F + 157.0), normal=(0.0, -1.0, 0.0), size=(100.0, 10.0), font='bahnschrift', color=[0.1, 0.07, 0.03],
           background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_sign_voyage')
    K.rbox([x - 50.0, Y1 - 3.0, F, x + 38.0, Y1, F + 2.0], MAT['brass'], c=0.2)


def dressing(m):
    """P1: the furnished salon (parlour_furnish.py)"""
    PF.furnish(m, sys.modules[__name__])
    K.layer(m, 'dress')


# ------------------------------------------------------------------------------------------------ light
def lights(m):
    """P1: motivated warm light. Chandeliers (omni) over every island, a lamp on every table (pools on the floor), the wall sconces turned down (the hard cones read painted),
    a spill into the Vault doorway so the far end is not a black void, a soft wash on the fork wall and the parcel wall."""
    K.layer(m, 'lights')
    ch = ((-3450.0, 2900.0), (-3040.0, 2900.0), (-2650.0, 3060.0), (-3660.0, 3170.0), (-3620.0, 2790.0), (-3640.0, 2980.0), (-2130.0, 2900.0), (-2150.0, 2700.0), (-2910.0, 2730.0), (-2740.0, 2830.0), (-3200.0, 2640.0), (-2330.0, 3000.0), (-3250.0, 3250.0), (-2850.0, 3230.0), (-2430.0, 2860.0), (-2200.0, 3180.0), (-3300.0, 2730.0))
    for k, (x, y) in enumerate(ch):
        B.fixture(m, 'chandelier', (x, y, C), 0.0, kelvin=2700, intensity=0.95, radius=1.25, group='power', bake='baked', zone='parlour', layer='pa_lights', id='pa_chandelier_%d' % k)
    for k, (x, y, face) in enumerate(((-3720.0, Y0 + 12.0, 90.0), (-3090.0, Y0 + 12.0, 90.0), (-2350.0, Y0 + 12.0, 90.0), (-3330.0, Y1 - 12.0, 270.0), (-2950.0, Y1 - 12.0, 270.0), (-2550.0, Y1 - 12.0, 270.0))):
        B.fixture(m, 'wall_sconce', (x, y, F + 150.0), face, kelvin=2500 + 100 * k, intensity=0.4, radius=0.8, group='power' if k % 2 == 0 else 'emergency', bake='baked', zone='parlour',
                  layer='pa_lights', id='pa_sconce_%d' % k)
    # table lamps: the lamp model stands on each table (parlour_furnish); the pool is an omni at the lamp, low and warm
    for k, (x, y) in enumerate(((-2440.0, 2850.0), (-2640.0, 3225.0), (-3170.0, 3215.0), (-2880.0, 3255.0), (-3400.0, 3180.0), (-3400.0, 2790.0), (-3020.0, Y0 + 26.0), (-2830.0, 3034.0), (-2610.0, 3034.0))):
        B.light(m, (x, y, F + 70.0), color=(1.0, 0.78, 0.5), radius=210.0, intensity=0.55, group='power', type='omni', name='pa_lamp_pool_%d' % k, zone='parlour', layer='pa_lights', id='pa_lamp_light_%d' % k)
    B.fixture(m, 'lantern', (X0 + 84.0, 3170.0, F + 2.0), 0.0, kelvin=2200, intensity=0.8, radius=0.8, bake='baked', zone='parlour', layer='pa_lights', id='pa_lantern_capsule')
    B.fixture(m, 'hanging_lantern', (-2150.0, 3200.0, C), 0.0, kelvin=2600, intensity=0.8, radius=1.0, group='emergency', bake='baked', zone='parlour', layer='pa_lights', id='pa_hang_mouth')
    B.fixture(m, 'beacon_wall', (-2510.0, Y0 + 1.0, F + 130.0), 90.0, group='emergency', bake='baked', zone='parlour', layer='pa_lights', id='pa_beacon_hatch')
    # the far end: the Vault's doorway lit from inside (a warm omni just beyond the bronze doors), the fork wall and the parcel wall washed softly
    B.light(m, (X0 - 70.0, 2750.0, F + 130.0), color=(1.0, 0.74, 0.42), radius=420.0, intensity=2.0, group='power', type='omni', name='pa_vault_glow', zone='parlour', layer='pa_lights', id='pa_vault_glow')
    B.light(m, (X0 - 160.0, 2750.0, F + 250.0), color=(1.0, 0.74, 0.42), radius=420.0, intensity=1.6, group='power', type='omni', name='pa_vault_glow2', zone='parlour', layer='pa_lights', id='pa_vault_glow2')
    B.light(m, (-3740.0, 2960.0, F + 260.0), color=(1.0, 0.8, 0.52), radius=300.0, intensity=0.9, group='power', type='omni', name='pa_west_wash', zone='parlour', layer='pa_lights', id='pa_west_wash')
    B.light(m, (X1 + 70.0, 3210.0, F + 110.0), color=(1.0, 0.78, 0.5), radius=420.0, intensity=1.8, group='power', type='omni', name='pa_mouth_glow', zone='parlour', layer='pa_lights', id='pa_mouth_glow')
    B.light(m, (-2910.0, 2700.0, F + 120.0), color=(1.0, 0.8, 0.52), radius=200.0, intensity=0.8, group='power', type='omni', name='pa_ticket_wash', zone='parlour', layer='pa_lights', id='pa_ticket_wash')
    B.light(m, (-3250.0, 2860.0, F + 140.0), color=(1.0, 0.8, 0.52), radius=200.0, intensity=0.9, group='power', type='omni', name='pa_horn_light', zone='parlour', layer='pa_lights', id='pa_horn_light')
    B.light(m, (-3520.0, 3340.0, F + 240.0), color=(1.0, 0.8, 0.52), radius=170.0, intensity=0.55, group='power', type='omni', name='pa_fork_wash', zone='parlour', layer='pa_lights', id='pa_fork_wash')
    B.light(m, (-2125.0, 2780.0, F + 235.0), color=(1.0, 0.8, 0.5), radius=230.0, intensity=1.0, group='power', type='omni', name='pa_parcel_top_a', zone='parlour', layer='pa_lights', id='pa_parcel_top_a')
    B.light(m, (-2125.0, 2960.0, F + 235.0), color=(1.0, 0.8, 0.5), radius=230.0, intensity=1.0, group='power', type='omni', name='pa_parcel_top_b', zone='parlour', layer='pa_lights', id='pa_parcel_top_b')
    B.light(m, (-2100.0, 2865.0, F + 200.0), color=(1.0, 0.8, 0.52), radius=190.0, intensity=0.55, group='power', type='omni', name='pa_parcel_wash', zone='parlour', layer='pa_lights', id='pa_parcel_wash')


# ------------------------------------------------------------------------------------------------ gameplay
def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'parlour', [X0, Y0, F - 16.0, X1, Y1, C + 14.0], layer='pa_gameplay', id='zone_parlour')
    B.link(m, 'breach', 'parlour', layer='pa_gameplay', id='link_breach_parlour')
    B.door(m, 'd_parlour_vault', [X0 - WT, D10[0], F, X0, D10[1], D10[3]], 1500, zones=['parlour', 'vault'], layer='pa_gameplay', id='door_D10')
    B.wallbuy(m, (-3290.0, Y0 + 6.0, F), 'pistol', 1000, 90.0, layer='pa_gameplay', id='pa_buy_revolver')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('pistol'), at=(-3290.0, Y0 + 0.8, F + 66.0), normal=(0.0, 1.0, 0.0), size=(80.0, 40.0), layer='pa_gameplay', id='pa_chalk_revolver')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    sp = [('pa_spawn_parquet_a', (-3650.0, 2690.0, F), 45.0, 'ground'), ('pa_spawn_parquet_b', (-3300.0, 3300.0, F), 270.0, 'ground'), ('pa_spawn_parquet_c', (-2200.0, 2700.0, F), 135.0, 'ground'),
          ('pa_spawn_parquet_d', (-3500.0, 3340.0, F), 270.0, 'ground'), ('pa_spawn_parquet_e', (-2350.0, 3300.0, F), 270.0, 'ground'),
          ('pa_spawn_ticket_a', (-2640.0, Y0 + 54.0, F), 90.0, 'wall'), ('pa_spawn_chase_n', (-3500.0, Y1 - 54.0, F), 270.0, 'wall'), ('pa_spawn_chase_w', (X0 + 54.0, 3330.0, F), 0.0, 'wall'),
          ('pa_spawn_chase_s', (-3250.0, Y0 + 54.0, F), 90.0, 'wall'),
          ('pa_spawn_rose_a', (-3450.0, 2900.0, C), 270.0, 'ceiling'), ('pa_spawn_rose_b', (-3040.0, 2900.0, C), 270.0, 'ceiling'), ('pa_spawn_rose_c', (-2650.0, 2900.0, C), 270.0, 'ceiling')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='pa_gameplay', id=idn)
    for x0, y0, x1, y1 in ((-3530.0, Y1 - 1.4, -3470.0, Y1 - 0.3), (X0 + 0.3, 3300.0, X0 + 1.4, 3360.0), (-3280.0, Y0 + 0.3, -3220.0, Y0 + 1.4), (-2670.0, Y0 + 0.3, -2610.0, Y0 + 1.4)):
        K.rbox([x0, y0, F + 4.0, x1, y1, F + 50.0], MAT['black'], c=0.3)
    REPORT['spawners'] = [s[0] for s in sp]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('west_parlour_breach', (-2090.0, 3200.0, F + 62.0), 180.0, 2.0), ('west_parlour_desk', (-3450.0, 3300.0, F + 62.0), 345.0, 4.0), ('west_parlour_horn', (-2700.0, 2680.0, F + 62.0), 160.0, 3.0),
            ('west_parlour_forks', (-3520.0, 2700.0, F + 62.0), 85.0, 6.0), ('west_parlour_hatch', (-2508.0, 3260.0, F + 62.0), 270.0, 6.0), ('west_parlour_d10', (-3000.0, 2780.0, F + 62.0), 190.0, 2.0),
            ('west_parlour_wide', (-3740.0, 2700.0, F + 62.0), 12.0, 2.0), ('west_parlour_parcel', (-2760.0, 2780.0, F + 62.0), 12.0, 3.0), ('west_parlour_ticket', (-3000.0, 2930.0, F + 62.0), 262.0, 4.0), ('west_parlour_tables', (-2100.0, 2660.0, F + 62.0), 155.0, 3.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    # P3: the Capsule Post's tube no longer crosses the room (it leaves behind the south wall), so no hangers: hangers(m)
    fork_wall(m)
    horn(m)
    ticket_desk(m)
    dispatch_desk(m)
    import vayle_pages as VP
    REPORT['vayle_pages'] = [VP.place(m, 4, 'pa_joinery', B), VP.place(m, 5, 'pa_joinery', B)]     # page 4 on the dispatch desk, page 5 by the clock
    capsule_arch(m)
    doors(m)
    voyage_bay(m)
    dressing(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='pa_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
