r"""north_post: the Transit Police Post (bible zone 6) as architecture, joinery, dressing, light and gameplay (worker S-N, 1 Dec 2026; docs/station-zero/redesign/N1-NORTH.md).

    called by station_doc.build after plat_tunnel.build:  north_post.build(m)   (north_cordon.build(m) follows it)

Bible box x 1000..2200, y 3600..4600, floor 0, ceiling slab 256. Inner faces: west x 1000 (the Fare Hall's east wall, 984..1000, shared; its D5 opening is cut by fare_hall.py),
south y 3616, east x 2184, north y 4584 (the Cordon's south facade). A suspended ceiling at 168 (render only; holes at the two ceiling spawners) brings the 21 foot slab down to a
room a police post has; the tubes of the Capsule Post that cross the box at z 275 (sz_post_place rows `iwz_post_tube_*`) lie above it, and the riser to the HALL hatch stands in a sealed
closet (x 1000..1345, y 4392..4584), where the tube is a pneumatic message tube nobody asks about.

Plan (x east, y north):
    lobby      x 1000..1380  public benches, boards of the missing, the network map, the pay phone; D5 from the Fare Hall (y 3700..3892 in the west wall)
    counter    x 1380..1420  a public counter with a glass screen and a lift-flap gap (y 3920..4010)
    duty room  x 1420..1900  the duty desk with the typewriter, a radio desk, filing cabinets; D2's landing north of it (x 1400..1592 in the north wall)
    armoury    x 1560..1800, y 3616..3736  caged, walk-in; rifle 1500 and shotgun 1000 on its back wall
    evidence   x 1700..1900, y 4450..4584  caged, shelves
    east wing  x 1900..2184  the staff door D17 (closed, dressed: that section is the Exchange's), lockers, the holding cell (x 1900..2184, y 4260..4584, door open)
    announcer  x 1000..1096, y 3894..4106  the back of the Announcer's Booth (the Fare Hall's window) boxed in, a locked hatch on a fixed ladder
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402
import north_common as NC  # noqa: E402
from north_common import MAT  # noqa: E402

K = NC.Kit('post', None)
REPORT = K.report

X0, X1, Y0, Y1 = 1000.0, 2200.0, 3600.0, 4600.0
XW, XE, YS, YN = 1000.0, 2184.0, 3616.0, 4584.0
H = 256.0                      # slab underside
DC = 168.0                     # suspended ceiling
D5 = (3700.0, 3892.0, 0.0, 224.0)      # west wall (the Fare Hall's), y range
D2 = (1400.0, 1592.0, 0.0, 232.0)      # north wall, x range
D17 = (3770.0, 3930.0, 0.0, 160.0)     # east wall, y range, 160 high under the suspended ceiling
D17_OPEN = True                        # S-X (2 Dec 2026): the opening is cut and the staff stair (exch_stair.py) goes down from it; False restores the closed, barred door of N1
CLOSET = (1000.0, 4392.0, 1345.0, 4584.0)
MASS = (1000.0, 3894.0, 1096.0, 4106.0)
CELL = (1900.0, 4260.0, 2184.0, 4584.0)
ARM = (1560.0, 3616.0, 1800.0, 3736.0)
EVID = (1700.0, 4450.0, 1900.0, 4584.0)
COUNTER_X = (1380.0, 1420.0)
FLAP = (3920.0, 4010.0)
COUNTER_Y = (3640.0, 4260.0)
LAYERS = ('post_shell', 'post_joinery', 'post_dress', 'post_lights', 'post_gameplay', 'post_cams')
FLOOR_MAT = MAT['lino']


def copy_get(key, default):
    """the Neon copy of this section (copy/north_copy.json), else the canon placeholder named in the brief"""
    import json
    p = os.path.join(HERE, 'north_copy.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
        v = d.get(key)
        return v if isinstance(v, str) and v else default
    except (OSError, ValueError):
        return default


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    # the floor in two pieces (the tube closet has none: nothing walkable that nothing reaches), the ceiling slab, the walls
    B.floor(m, [XW, YS, XE, 4392.0], 0.0, FLOOR_MAT, id='post_floor_a')
    B.floor(m, [1361.0, 4392.0, XE, YN], 0.0, FLOOR_MAT, id='post_floor_b')
    B.ceiling(m, [XW, YS, XE, 4392.0], H, MAT['slab'], id='post_slab_a')
    B.ceiling(m, [1361.0, 4392.0, XE, YN], H, MAT['slab'], id='post_slab_b')
    B.wall(m, [X0, Y0, 0.0, X1, YS, H + 8.0], MAT['tile'], axis='x', id='post_wall_s')
    B.wall(m, [XE, Y0, 0.0, X1, Y1, H + 8.0], MAT['tile'], axis='y', openings=[(D17[0], D17[1], D17[2], D17[3])] if D17_OPEN else [], id='post_wall_e')
    B.wall(m, [X0, YN, 0.0, X1, Y1, H + 8.0], MAT['tile'], axis='x', openings=[(D2[0], D2[1], D2[2], D2[3])], id='post_wall_n')
    B.floor(m, [D2[0], YN, D2[1], Y1], 0.0, FLOOR_MAT, id='post_floor_d2')                      # the threshold under D2's doorway (the wall's thickness)
    # the tube closet: two walls, sealed (the Capsule Post's HALL riser stands inside it)
    B.wall(m, [CLOSET[0], 4376.0, 0.0, 1361.0, CLOSET[1], H + 8.0], MAT['tile'], axis='x', id='post_closet_s')
    B.wall(m, [CLOSET[2], CLOSET[1], 0.0, 1361.0, YN, H + 8.0], MAT['tile'], axis='y', id='post_closet_e')
    # the Announcer's Booth cell (the Fare Hall's, x 984..1090, floor 142) boxed in: a plain mass with a locked hatch
    K.solid(m, [MASS[0], MASS[1], 0.0, MASS[2], MASS[3], H], MAT['beige'], id='post_mass_clip', layer='post_shell')
    # wall faces: tile to the dado, painted above; courses: skirting, dado with a brass cap, the orange band (the station's)
    foot = {'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 52.0, 'layer': 1}], 'z0': 0.0}
    top = H
    faces = {
        's': P.wall_face('x', YS + 0.5, XW, XE, 0.0, top, +1),
        'e': P.wall_face('y', XE - 0.5, YS, YN, 0.0, top, -1),
        'n': P.wall_face('x', YN - 0.5, 1361.0, XE, 0.0, top, -1, openings=[D2]),
        'w': P.wall_face('y', XW + 0.5, YS, 4376.0, 0.0, top, +1, openings=[(D5[0], D5[1], D5[2], D5[3]), (MASS[1], MASS[3], 0.0, H)]),
        'cs': P.wall_face('x', 4375.5, XW, 1361.0, 0.0, top, -1),
        'ce': P.wall_face('y', 1361.5, 4376.0, YN, 0.0, top, +1),
    }
    HB.put(m, HB.WALL_FIELD, faces['s'] + faces['e'] + faces['n'] + faces['w'] + faces['cs'] + faces['ce'], 'post_walls_tile', layer='post_shell', blend=foot)
    # the Announcer's mass: faces of the mass (south, east, north) in the same tile
    mt = P.wall_face('y', MASS[2] + 0.5, MASS[1], MASS[3], 0.0, top, +1) + P.wall_face('x', MASS[1] - 0.5, MASS[0], MASS[2], 0.0, top, -1) + P.wall_face('x', MASS[3] + 0.5, MASS[0], MASS[2], 0.0, top, +1)
    HB.put(m, HB.WALL_FIELD, mt, 'post_mass_tile', layer='post_shell', blend=foot)
    SK = [(0.2, 0.0), (2.0, 0.0), (2.0, 8.5), (1.0, 10.0), (0.2, 10.0)]
    DADO = [(0.2, 10.0), (1.8, 10.0), (1.8, 78.0), (1.2, 80.0), (0.2, 80.0)]
    BRASS = [(0.2, 80.0), (2.4, 80.0), (2.4, 84.0), (0.2, 84.0)]
    BAND = [(0.2, 84.0), (1.4, 84.0), (1.4, 100.0), (0.2, 100.0)]
    COR = [(0.2, DC - 6.0), (2.0, DC - 6.0), (2.0, DC - 2.0), (4.0, DC), (4.0, DC + 6.0), (0.2, DC + 6.0)]

    def run(a, b):
        K.soup.add(MAT['orange'], P.strip(a, b, BAND))
        K.soup.add(MAT['dark'], P.strip(a, b, SK))
        K.soup.add(MAT['dark'], P.strip(a, b, DADO))
        K.soup.add(MAT['brass'], P.strip(a, b, BRASS))
        K.soup.add(MAT['tile'], P.strip(a, b, COR))
    for a, b in HB.spans(XW, XE, []):
        run((a, YS), (b, YS))                                                    # south wall, west to east (room on the left = +y)
    for a, b in HB.spans(YS, YN, []):
        run((XE, a), (XE, b))                                                    # east wall, south to north (room on the left = -x)
    for a, b in HB.spans(1361.0, XE, [(D2[0] - 12.0, D2[1] + 12.0)]):
        run((b, YN), (a, YN))                                                    # north wall, east to west (room on the left = -y)
    for a, b in HB.spans(YS, 4376.0, [(D5[0] - 12.0, D5[1] + 12.0), (MASS[1] - 4.0, MASS[3] + 4.0)]):
        run((XW, b), (XW, a))                                                    # west wall, north to south (room on the left = +x)
    for a, b in HB.spans(XW, 1361.0, []):
        run((b, 4376.0), (a, 4376.0))                                            # the closet's south face, east to west (room on the left = -y)
    # the suspended ceiling, render only; holes at the four ceiling spawners
    holes = [[1180.0, 4130.0, 1220.0, 4170.0], [1700.0, 3880.0, 1740.0, 3920.0], [1230.0, 3940.0, 1270.0, 3980.0], [1940.0, 4080.0, 1980.0, 4120.0]]
    # (a 60 wide cove along the west wall and the D2 vestibule x 1361..1700 north of y 4376 keep the full 256: D5 and D2 are 224 and 232 high, a 168 ceiling would cut their openings)
    for k, rect in enumerate(([1060.0, YS, XE, 4376.0], [1700.0, 4376.0, XE, YN])):
        hs = [h for h in holes if rect[0] <= h[0] and h[2] <= rect[2] and rect[1] <= h[1] and h[3] <= rect[3]]
        B.ceiling(m, rect, DC, MAT['ceil'], thick=2.0, holes=hs, mode='render', id='post_dropceil_%d' % k)
    # the old room has nothing here (the base has no room in this box): no replace needed


# ------------------------------------------------------------------------------------------------ grilles (cages, cell bars)
def grille(m, axis, fixed, a0, a1, z0, z1, gaps=(), pitch=6.0, id='grille', mat='steel2', clipped=True):
    """a run of vertical bars with two rails, along x (axis 'x', at y = fixed) or along y (axis 'y', at x = fixed), from a0 to a1; `gaps` [(g0, g1)] are left open (the door);
    a thin collision box follows every closed span"""
    for s0, s1 in HB.spans(a0, a1, gaps):
        n = max(1, int((s1 - s0) / pitch))
        for i in range(n + 1):
            a = s0 + (s1 - s0) * i / n
            if axis == 'x':
                K.rbox([a - 0.8, fixed - 0.8, z0, a + 0.8, fixed + 0.8, z1], MAT[mat])
            else:
                K.rbox([fixed - 0.8, a - 0.8, z0, fixed + 0.8, a + 0.8, z1], MAT[mat])
        for zz in (z0, (z0 + z1) / 2.0, z1 - 3.0):
            if axis == 'x':
                K.rbox([s0 - 1.0, fixed - 1.4, zz, s1 + 1.0, fixed + 1.4, zz + 3.0], MAT[mat])
            else:
                K.rbox([fixed - 1.4, s0 - 1.0, zz, fixed + 1.4, s1 + 1.0, zz + 3.0], MAT[mat])
        if clipped:
            if axis == 'x':
                K.clip(m, [s0 - 1.0, fixed - 1.5, z0, s1 + 1.0, fixed + 1.5, z1], layer='post_joinery')
            else:
                K.clip(m, [fixed - 1.5, s0 - 1.0, z0, fixed + 1.5, s1 + 1.0, z1], layer='post_joinery')


# ------------------------------------------------------------------------------------------------ joinery
def counter_run(m, y0, y1, id):
    """the public counter: a panelled carcass 40 wide with a laminate top, a brass rail, the glass screen above on thin steel posts (render only), a pass-through slot above the top"""
    x0, x1 = COUNTER_X
    K.rbox([x0 + 1.0, y0, 0.0, x1 - 1.0, y1, 6.0], MAT['dark'])
    K.rbox([x0, y0, 6.0, x1, y1, 38.0], MAT['wood2'])
    n = max(1, int((y1 - y0) / 44.0))
    pw = (y1 - y0) / n
    for i in range(n):
        ya, yb = y0 + i * pw + 4.0, y0 + (i + 1) * pw - 4.0
        K.rbox([x0 - 1.2, ya, 10.0, x0 + 0.2, yb, 34.0], MAT['wood2'], c=0.6)
        K.rbox([x0 - 1.8, ya + 5.0, 14.0, x0 - 1.0, yb - 5.0, 30.0], MAT['wood'], c=0.5)
    K.rbox([x0 - 3.0, y0 - 1.0, 38.0, x1 + 3.0, y1 + 1.0, 41.0], MAT['dark'], c=0.8)
    K.rbox([x0 - 3.4, y0 - 1.4, 37.0, x0 - 2.8, y1 + 1.4, 41.2], MAT['brass'], c=0.2)
    K.clip(m, [x0 - 2.0, y0 - 1.0, 0.0, x1 + 3.0, y1 + 1.0, 46.0], layer='post_joinery', id=id)
    # glass screen: a pane from z 60 to 118 with a slot (41..60) under it; posts every 60
    cx = (x0 + x1) / 2.0
    K.rbox([cx - 0.6, y0, 60.0, cx + 0.6, y1, 118.0], MAT['glass'])
    K.rbox([cx - 1.2, y0, 118.0, cx + 1.2, y1, 121.0], MAT['alu'], c=0.3)
    K.rbox([cx - 1.2, y0, 58.0, cx + 1.2, y1, 61.0], MAT['alu'], c=0.3)
    for k in range(int((y1 - y0) / 60.0) + 1):
        yy = y0 + k * (y1 - y0) / max(1, int((y1 - y0) / 60.0))
        K.rbox([cx - 1.4, yy - 1.0, 40.0, cx + 1.4, yy + 1.0, 121.0], MAT['alu'], c=0.3)


def counter(m):
    K.layer(m, 'joinery')
    counter_run(m, COUNTER_Y[0], FLAP[0], 'post_counter_s')
    counter_run(m, FLAP[1], COUNTER_Y[1], 'post_counter_n')
    # the lift flap, up (a hinged leaf standing on edge against the south run's end) and a brass bell on the counter
    K.rbox([COUNTER_X[0], FLAP[0] - 3.0, 41.0, COUNTER_X[1], FLAP[0] - 1.0, 54.0], MAT['wood2'], c=0.3)
    K.place(m, 'lag_portable_radio', 1400.0, 4180.0, yaw=90.0, z=41.0, id='post_counter_radio')
    B.sign(m, text=copy_get('post_counter_glass', 'SPEAK INTO GRILLE' + chr(10) + 'HAVE TRANSIT ID READY' + chr(10) + 'WAIT BEHIND THE LINE'), at=(COUNTER_X[0] - 3.4, 4120.0, 92.0), normal=(-1.0, 0.0, 0.0), size=(44.0, 24.0), font='bahnschrift',
           color=[0.1, 0.1, 0.1], background=[0.93, 0.9, 0.78], layer='post_joinery', id='post_counter_card')


def hatch_and_ladder(m):
    """the back of the Announcer's Booth: a fixed steel ladder on the mass's east face up to a locked hatch at the booth's floor level (z 142)"""
    x = MASS[2]
    for yy in (4036.0, 4060.0):
        K.rbox([x, yy - 1.2, 4.0, x + 2.0, yy + 1.2, 216.0], MAT['steel2'], c=0.3)
    for k in range(18):
        K.rbox([x, 4036.0, 8.0 + 11.0 * k, x + 3.0, 4060.0, 10.0 + 11.0 * k], MAT['steel2'], c=0.2)
    K.rbox([x, 4030.0, 140.0, x + 1.6, 4066.0, 206.0], MAT['steel'], c=0.4)                    # the hatch door, 36 x 66, shut
    K.rbox([x + 1.6, 4034.0, 168.0, x + 4.0, 4040.0, 176.0], MAT['brass'], c=0.3)               # its padlock hasp
    B.sign(m, text=copy_get('post_announcer_door', 'ANNOUNCER - KEYHOLDERS'), at=(x + 1.7, 4048.0, 196.0), normal=(1.0, 0.0, 0.0), size=(34.0, 8.0), font='bahnschrift', color=[0.92, 0.9, 0.82],
           background=[0.1, 0.1, 0.12], layer='post_joinery', id='post_sign_announcer')


def desks(m):
    """the duty desk with the report still in the typewriter, the radio desk, filing cabinets, the coat stand"""
    K.layer(m, 'joinery')
    # duty desk (a stock lab desk turned across, chair behind it)
    K.place(m, 'lab_desk_02', 1640.0, 4130.0, yaw=0.0, id='post_desk_duty', clip=True)
    K.place(m, 'cp_disco_restaurant_chair_lod0', 1690.0, 4128.0, yaw=180.0, id='post_chair_duty', layer='post_dress')
    K.place(m, 'cp_disco_restaurant_chair_lod0', 1590.0, 4080.0, yaw=60.0, id='post_chair_visitor', layer='post_dress')
    # the typewriter: authored (no stock one): base, carriage, keyboard, platen, a sheet standing in it
    tx, ty, tz = 1646.0, 4130.0, 35.0
    K.rbox([tx - 7.0, ty - 8.0, tz, tx + 7.0, ty + 8.0, tz + 3.0], MAT['black'], c=0.5)
    K.rbox([tx - 6.0, ty - 7.5, tz + 3.0, tx + 4.0, ty + 7.5, tz + 5.5], MAT['steel2'], c=0.4)
    K.rbox([tx + 1.0, ty - 8.5, tz + 5.0, tx + 5.0, ty + 8.5, tz + 8.0], MAT['black'], c=0.6)
    K.rbox([tx + 2.0, ty - 5.0, tz + 8.0, tx + 2.6, ty + 5.0, tz + 17.0], MAT['white'], c=0.1)                 # the report, a page up in the platen
    K.rbox([tx - 4.0, ty - 5.0, tz + 5.5, tx + 0.5, ty + 5.0, tz + 6.2], MAT['alu'], c=0.2)
    K.place(m, 'hjk_clipboard_wpaper', 1630.0, 4150.0, yaw=15.0, z=35.0, id='post_desk_clip', layer='post_dress')
    B.sign(m, text=copy_get('post_duty_sign', 'DUTY SERGEANT - POST 0'), at=(1640.0, 4105.0, 36.0), normal=(0.0, 0.0, 1.0), size=(24.0, 5.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.12, 0.12, 0.14], layer='post_joinery', id='post_duty_card')
    # radio desk + radio
    K.place(m, 'lab_desk_02', 1500.0, 3790.0, yaw=90.0, id='post_desk_radio', clip=True)
    K.place(m, 'lag_portable_radio', 1500.0, 3770.0, yaw=0.0, z=35.0, id='post_radio', layer='post_dress')
    K.place(m, 'cp_disco_restaurant_chair_lod0', 1530.0, 3790.0, yaw=180.0, id='post_chair_radio', layer='post_dress')
    # filing cabinets along the south wall of the duty room and by the duty desk
    for k, x in enumerate((1442.0, 1470.0, 1498.0)):
        K.place(m, 'com_filecabinetblackclosed', x, YS + 9.0, yaw=90.0, id='post_file_%d' % k, clip=True)
    K.place(m, 'furniture_filing_cabinet', 1470.0, 4300.0, yaw=0.0, id='post_file_n0', clip=True)
    # the duty roster board and a wall clock on the duty room's wall beside D2
    B.sign(m, text=copy_get('post_roster', 'DUTY ROSTER 31 DEC'), at=(1632.0, YN - 0.7, 112.0), normal=(0.0, -1.0, 0.0), size=(60.0, 14.0), font='bahnschrift', color=[0.12, 0.12, 0.1],
           background=[0.86, 0.84, 0.74], layer='post_joinery', id='post_roster_head')
    K.rbox([1602.0, YN - 0.9, 60.0, 1662.0, YN - 0.3, 104.0], MAT['wood'], c=0.2)
    B.sign(m, image='w/iwz_art_poster_missing_c_c', at=(1632.0, YN - 1.0, 82.0), normal=(0.0, -1.0, 0.0), size=(52.0, 36.0), layer='post_joinery', id='post_roster_card')
    K.place(m, 'sign_clock_04', 1720.0, YN - 2.0, yaw=270.0, z=120.0, id='post_clock', layer='post_dress')


def cages(m):
    K.layer(m, 'joinery')
    # armoury cage: bars on the north face (gap = the door) and both sides; the rifle and shotgun racks on its back (the south wall)
    x0, y0, x1, y1 = ARM
    grille(m, 'x', y1, x0, x1, 0.0, DC - 8.0, gaps=[(1640.0, 1730.0)], id='post_arm_n')
    grille(m, 'y', x0, y0, y1, 0.0, DC - 8.0, id='post_arm_w')
    grille(m, 'y', x1, y0, y1, 0.0, DC - 8.0, id='post_arm_e')
    for xx in (1620.0, 1740.0):
        K.rbox([xx - 30.0, y0 + 0.6, 44.0, xx + 30.0, y0 + 3.4, 90.0], MAT['wood'], c=0.5)                     # a pegboard rack for each weapon
        K.rbox([xx - 27.0, y0 + 3.4, 58.0, xx + 27.0, y0 + 5.2, 61.0], MAT['steel2'], c=0.3)
        K.rbox([xx - 27.0, y0 + 3.4, 74.0, xx + 27.0, y0 + 5.2, 77.0], MAT['steel2'], c=0.3)
    B.sign(m, text=copy_get('post_armoury', 'ARMOURY - AUTHORISED ONLY'), at=(1685.0, y1 + 1.0, DC - 28.0), normal=(0.0, 1.0, 0.0), size=(88.0, 12.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.5, 0.05, 0.05], layer='post_joinery', id='post_sign_armoury')
    # evidence cage: bars on the south face (door gap) and the west side; shelves of tagged boxes inside against the north wall
    x0, y0, x1, y1 = EVID
    grille(m, 'x', y0, x0, x1, 0.0, DC - 8.0, gaps=[(1760.0, 1840.0)], id='post_evid_s')
    grille(m, 'y', x0, y0, y1, 0.0, DC - 8.0, id='post_evid_w')
    for k, xx in enumerate((1740.0, 1800.0, 1860.0)):
        K.place(m, 'p7_shelf_industrial_gray_48', xx, YN - 20.0, yaw=270.0, id='post_evid_shelf_%d' % k, clip=True) if 'p7_shelf_industrial_gray_48' in NC.PARTS else None
    for k, (xx, zz) in enumerate(((1730.0, 22.0), (1790.0, 48.0), (1830.0, 22.0), (1870.0, 46.0))):
        K.place(m, 'p7_box_cardboard_c_closed', xx, YN - 20.0, yaw=270.0, z=zz, id='post_evid_box_%d' % k, layer='post_dress')
    B.sign(m, text=copy_get('post_evidence', 'EVIDENCE - SIGN IN / OUT'), at=(1800.0, y0 + 1.0, DC - 28.0), normal=(0.0, -1.0, 0.0), size=(88.0, 12.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.12, 0.2, 0.3], layer='post_joinery', id='post_sign_evidence')
    # holding cell: bars on the south (door gap, the leaf swung open) and the west; steel bunk, bucket, scratches
    x0, y0, x1, y1 = CELL
    grille(m, 'x', y0, x0, x1, 0.0, DC - 8.0, gaps=[(2000.0, 2084.0)], id='post_cell_s')
    grille(m, 'y', x0, y0, y1, 0.0, DC - 8.0, id='post_cell_w')
    # the open door leaf, swung back against the bars (a row of bars across the gap's end)
    leaf_y = [y0 + 2.0 + 6.0 * i for i in range(11)]
    for yy in leaf_y:
        K.rbox([2084.0, yy - 0.8, 0.0, 2086.0, yy + 0.8, DC - 8.0], MAT['steel2'])
    K.rbox([2083.0, y0, 0.0, 2087.0, y0 + 66.0, 4.0], MAT['steel2'], c=0.3)
    K.rbox([2083.0, y0, DC - 11.0, 2087.0, y0 + 66.0, DC - 8.0], MAT['steel2'], c=0.3)
    K.place(m, 'cp_rave_bunk_bed_01', 2110.0, 4550.0, yaw=90.0, id='post_cell_bunk', clip=True)
    K.place(m, 'com_barrel_tan_rust', 1970.0, 4540.0, yaw=0.0, scale=0.55, id='post_cell_bucket', clip=22.0)
    B.sign(m, text=copy_get('post_cell', 'HOLDING CELL'), at=(2042.0, y0 + 1.0, DC - 28.0), normal=(0.0, -1.0, 0.0), size=(70.0, 12.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.15, 0.15, 0.17], layer='post_joinery', id='post_sign_cell')
    B.sign(m, text=copy_get('post_cell_scratch', '|||| |||| ZERO'), at=(XE - 0.8, 4470.0, 70.0), normal=(-1.0, 0.0, 0.0), size=(46.0, 10.0), font='bahnschrift', color=[0.78, 0.76, 0.7],
           background=[0.2, 0.2, 0.2], layer='post_joinery', id='post_cell_scratch_text')


def lockers(m):
    """six lockers along the east wall north of the staff door, a bench; and the staff door D17 itself (closed, dressed: the Exchange's section opens it)"""
    K.layer(m, 'joinery')
    for k in range(5):
        y = 3992.0 + 29.2 * k
        K.place(m, 'lockers_tall01_2x1_iw6', XE - 9.4, y + 14.6, yaw=180.0, id='post_locker_%d' % k, clip=True) if 'lockers_tall01_2x1_iw6' in NC.PARTS else None
    B.sign(m, text=copy_get('post_lockers', 'DUTY LOCKERS'), at=(XE - 1.0, 4062.0, 112.0), normal=(-1.0, 0.0, 0.0), size=(60.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.15, 0.2, 0.15], layer='post_joinery', id='post_sign_lockers')
    # D17: a steel cage door in a plain frame, padlocked, "NO ENTRY" (a recess over the wall's face)
    y0, y1 = D17[0], D17[1]
    for yy in (y0 - 6.0, y1):
        K.rbox([XE - 3.0, yy, 0.0, XE, yy + 6.0, D17[3] + 6.0], MAT['steel2'], c=0.4)
    K.rbox([XE - 3.0, y0, D17[3], XE, y1, D17[3] + 6.0], MAT['steel2'], c=0.4)
    if D17_OPEN:                                    # the steel frame stays round the opening; no bars, no padlock, no sign (the stair's own sign is on its landing)
        return
    grille(m, 'y', XE - 2.0, y0, y1, 0.0, D17[3], pitch=8.0, id='post_d17_bars', clipped=False)
    K.rbox([XE - 4.5, y1 - 24.0, 40.0, XE - 2.0, y1 - 16.0, 48.0], MAT['brass'], c=0.3)
    B.sign(m, text=copy_get('post_staff_door', 'STAFF STAIR - HRT / LODESTAR'), at=(XE - 2.6, (y0 + y1) / 2.0, D17[3] - 24.0), normal=(-1.0, 0.0, 0.0), size=(92.0, 12.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='post_joinery', id='post_sign_staff')


def public(m):
    """the lobby: benches, boards of the missing, the network map, a pay phone, a bin; D5's jamb and the sign to the counter"""
    K.layer(m, 'joinery')
    K.place(m, 'cp_disco_worn_subway_bench', 1140.0, YS + 22.0, yaw=90.0, id='post_bench_a', clip=True)
    K.place(m, 'cp_disco_worn_subway_bench', 1280.0, YS + 22.0, yaw=90.0, id='post_bench_b', clip=True)
    K.place(m, 'fac_trash_bin', 1340.0, YS + 12.0, yaw=0.0, id='post_bin', clip=True)
    # boards of the missing and wanted: three of the base's missing posters on a cork-and-wood board
    ys = 4120.0
    K.rbox([XW + 0.6, 4126.0, 50.0, XW + 2.2, 4252.0, 158.0], MAT['wood2'], c=0.3)
    for k, (nm, yy) in enumerate((('a', 4147.0), ('b', 4187.0), ('c', 4227.0))):
        B.sign(m, image='w/iwz_art_poster_missing_%s_c' % nm, at=(XW + 2.4, yy, 106.0), normal=(1.0, 0.0, 0.0), size=(34.0, 52.0), layer='post_joinery', id='post_missing_%s' % nm)
    B.sign(m, text=copy_get('post_wanted', 'MISSING - REPORT HERE'), at=(XW + 2.4, 4189.0, 150.0), normal=(1.0, 0.0, 0.0), size=(110.0, 11.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.85, 0.82, 0.7], layer='post_joinery', id='post_wanted_head')
    # the network map: the base's sign_network_map in a wooden frame, one station blacked out (a marker label beside it)
    K.rbox([XW + 0.6, 4276.0, 56.0, XW + 2.0, 4372.0, 126.0], MAT['wood'], c=0.4)
    B.sign(m, image='w/iwz_sign_network_map_c', at=(XW + 2.2, 4324.0, 91.0), normal=(1.0, 0.0, 0.0), size=(90.0, 64.0), layer='post_joinery', id='post_netmap')
    B.sign(m, text=copy_get('post_map_label', 'ZERO - SEALED'), at=(XW + 2.4, 4324.0, 132.0), normal=(1.0, 0.0, 0.0), size=(60.0, 8.0), font='bahnschrift', color=[0.7, 0.05, 0.05],
           background=[0.8, 0.78, 0.7], layer='post_joinery', id='post_map_label')
    # the pay phone on the south wall: a steel box with a coin slot and a handset on its hook, with its plate
    px, pz = 1200.0, 54.0
    K.rbox([px - 6.0, YS + 0.5, pz, px + 6.0, YS + 6.0, pz + 16.0], MAT['steel2'], c=0.6)
    K.rbox([px - 2.0, YS + 6.0, pz + 4.0, px + 2.0, YS + 8.0, pz + 11.0], MAT['black'], c=0.4)
    K.rbox([px - 9.0, YS + 5.0, pz + 7.0, px - 6.0, YS + 8.0, pz + 17.0], MAT['black'], c=0.5)
    B.sign(m, text=copy_get('post_phone', 'PUBLIC TELEPHONE'), at=(px, YS + 0.7, pz + 26.0), normal=(0.0, 1.0, 0.0), size=(34.0, 7.0), font='bahnschrift', color=[0.92, 0.92, 0.9],
           background=[0.06, 0.1, 0.25], layer='post_joinery', id='post_phone_plate')
    B.sign(m, text=copy_get('post_front', 'TRANSIT POLICE'), at=(1400.0, 4100.0, DC - 26.0), normal=(-1.0, 0.0, 0.0), size=(120.0, 18.0), font='bahnschrift', color=[0.92, 0.94, 1.0],
           background=[0.05, 0.1, 0.25], emissive=0.3, layer='post_joinery', id='post_sign_front')


def soffit(m):
    """the duct of the Capsule Post's tube along y 3940 is above the suspended ceiling; nothing to build. The closet carries the riser (sealed)"""
    pass


# ------------------------------------------------------------------------------------------------ dressing (stock litter and goods, clustered)
def dressing(m):
    K.layer(m, 'dress')
    R = NC.rng(1984)
    paper = [p for p in ('com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'office_paper_piece01_iw6', 'afr_paper_memo_static', 'newspaper_single_fn_01') if p in NC.PARTS]
    cups = [p for p in ('cup_paper_open_iw6', 'food_trash_can_soda_01', 'food_trash_cigarettes') if p in NC.PARTS]
    boxes = [p for p in ('p7_box_cardboard_a_closed', 'p7_box_cardboard_b_closed', 'p7_box_cardboard_c_closed', 'p7_box_cardboard_d_closed') if p in NC.PARTS]

    def drift(cx, cy, n, spread, pool, z=0.0):
        for _ in range(n):
            x, y = cx + R.uniform(-spread, spread), cy + R.uniform(-spread, spread)
            if pool:
                K.place(m, R.choice(pool), x, y, yaw=R.uniform(0, 360), z=z, id=K.nid('post_lit'))
    drift(1060.0, 3650.0, 5, 40.0, paper)               # by D5's south jamb: the crowd's papers
    drift(1250.0, 3960.0, 6, 90.0, paper + cups)        # lobby floor
    drift(1355.0, 4290.0, 4, 30.0, paper)               # the counter's end
    drift(1550.0, 4200.0, 5, 60.0, paper)               # under the duty desk
    drift(2090.0, 4010.0, 5, 40.0, paper + cups)        # locker aisle
    drift(1950.0, 4390.0, 4, 36.0, paper)               # the cell's floor
    for k, (x, y) in enumerate(((1100.0, 4380.0), (1520.0, 4440.0), (2160.0, 3640.0))):
        if boxes:
            K.place(m, boxes[k % len(boxes)], x, y, yaw=R.uniform(0, 360), id=K.nid('post_box'), clip=True)
    # a tipped chair in the lobby and a coat on the lobby bench: the evening left in a hurry
    # the D5 reveal: a frame round the opening on the lobby side
    for yy in (D5[0] - 6.0, D5[1]):
        K.rbox([XW, yy, 0.0, XW + 3.0, yy + 6.0, D5[3] + 6.0], MAT['steel2'], c=0.4)
    K.rbox([XW, D5[0], D5[3], XW + 3.0, D5[1], D5[3] + 6.0], MAT['steel2'], c=0.4)


# ------------------------------------------------------------------------------------------------ light
def lights(m):
    K.layer(m, 'lights')

    def tube(x, y, idn, kelvin=4000, intensity=0.8, radius=1.4):
        B.fixture(m, 'industrial_strip', (x, y, DC), 0.0, kelvin=kelvin, intensity=intensity, radius=radius, group='emergency', bake='baked', zone='police_post', layer='post_lights', id=idn)
    for k, (x, y) in enumerate(((1100.0, 3760.0), (1250.0, 3760.0), (1100.0, 4000.0), (1250.0, 4000.0), (1100.0, 4230.0), (1250.0, 4230.0),
                                (1480.0, 3700.0), (1640.0, 3960.0), (1560.0, 4200.0), (1720.0, 3820.0), (1480.0, 4000.0), (2040.0, 3860.0), (2040.0, 4060.0), (1520.0, 4500.0))):
        if k in (3, 6, 11):
            B.prop(m, 'me_lightfluohang_damaged', (x, y, DC - 0.2), yaw=0.0, layer='post_lights', id='post_tube_dead_%d' % k) if 'me_lightfluohang_damaged' in NC.PARTS else None
            continue
        zt = H if (y > 4376.0 and x < 1700.0) else DC                       # the D2 vestibule has no suspended ceiling
        B.fixture(m, 'industrial_strip', (x, y, zt), 0.0, kelvin=3800 if k % 3 else 4300, intensity=0.8 if k % 2 else 0.65, radius=1.4, group='emergency', bake='baked', zone='police_post',
                  layer='post_lights', id='post_tube_%d' % k)
    # the armoury's and the cell's own bulbs, the counter's desk lamp, a red lamp on the radio desk
    B.fixture(m, 'bare_bulb', (1680.0, 3680.0, DC), 0.0, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='police_post', layer='post_lights', id='post_bulb_armoury')
    B.fixture(m, 'bare_bulb', (2042.0, 4430.0, DC), 0.0, kelvin=2400, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='police_post', layer='post_lights', id='post_bulb_cell')
    B.fixture(m, 'caged_bar', (1800.0, 4520.0, DC), 0.0, intensity=0.8, radius=1.0, group='emergency', bake='baked', zone='police_post', layer='post_lights', id='post_bar_evidence')
    B.fixture(m, 'desk_lamp', (1620.0, 4108.0, 35.0), 0.0, kelvin=2700, intensity=1.0, radius=0.9, group='emergency', bake='baked', zone='police_post', layer='post_lights', id='post_lamp_duty')
    B.sign(m, text=copy_get('hoist_post', 'SERVICE HOIST - PLAZA'), at=(1496.0, YN - 0.7, 200.0), normal=(0.0, -1.0, 0.0), size=(100.0, 12.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='post_joinery', id='post_sign_hoist_foot')
    B.fixture(m, 'wall_lantern', (1450.0, YN - 0.5, 150.0), 270.0, kelvin=3000, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='police_post', layer='post_lights', id='post_lamp_d2')


# ------------------------------------------------------------------------------------------------ gameplay
def gameplay(m):
    K.layer(m, 'gameplay')
    # K1 (3 Dec 2026): the box ends 1 short of the facade's outer face (y 4600), the plane the Cordon's box starts on: the PLAZA hatch on that face is the Cordon's (the equal boxes tied and the smaller, this one, took it)
    B.zone(m, 'police_post', [X0, Y0, -16.0, X1, Y1 - 1.0, H + 14.0], layer='post_gameplay', id='zone_police_post')
    # D5: the public counter's door in the Fare Hall's east wall (fare_annex <-> the post)
    B.door(m, 'd_annex_post', [984.0, D5[0], 0.0, 1000.0, D5[1], D5[3]], 1000, zones=['fare_annex', 'police_post'], layer='post_gameplay', id='door_D5')
    B.wallbuy(m, (1620.0, ARM[1] + 6.0, 0.0), 'rifle', 1500, 90.0, layer='post_gameplay', id='post_buy_rifle')
    B.wallbuy(m, (1740.0, ARM[1] + 6.0, 0.0), 'shotgun', 1000, 90.0, layer='post_gameplay', id='post_buy_shotgun')
    try:
        import plat_items
        for cls, xx, z in (('rifle_1500', 1620.0, 66.0), ('shotgun', 1740.0, 66.0)):
            B.decal(m, image=plat_items.chalk_png(cls), at=(xx, ARM[1] + 0.8, z), normal=(0.0, 1.0, 0.0), size=(80.0, 40.0), layer='post_gameplay', id='post_chalk_' + cls)
    except Exception as e:                                                   # the chalk is dressing: its art lives in the SDK's runtime folder
        REPORT.setdefault('notes', []).append('chalk decals skipped: %s' % e)
    sp = [('post_spawn_cell', (2130.0, 4400.0, 0.0), 180.0, 'wall'), ('post_spawn_vent_s', (1880.0, 3670.0, 0.0), 90.0, 'wall'),
          ('post_spawn_hatch_lobby', (1200.0, 4150.0, H), 270.0, 'ceiling'), ('post_spawn_hatch_duty', (1720.0, 3900.0, H), 270.0, 'ceiling'),
          ('post_spawn_locker', (2110.0, 4220.0, 0.0), 180.0, 'ground'), ('post_spawn_drain', (1090.0, 3760.0, 0.0), 0.0, 'ground'),
          # conformance (K1, 3 Dec 2026): the bible's 10 (02-WORLD zone 6): two more ceiling tiles, a wall vent in the lobby's west wall, a second south vent east of the armoury
          ('post_spawn_hatch_lockers', (1960.0, 4100.0, H), 270.0, 'ceiling'), ('post_spawn_hatch_counter', (1250.0, 3960.0, H), 270.0, 'ceiling'),
          ('post_spawn_vent_w', (1054.0, 4250.0, 0.0), 0.0, 'wall'), ('post_spawn_vent_s2', (2040.0, 3670.0, 0.0), 90.0, 'wall')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='post_gameplay', id=idn)
    # the vent grilles the four wall spawners come out of
    K.rbox([XE - 1.4, 4370.0, 4.0, XE - 0.3, 4430.0, 50.0], MAT['black'], c=0.3)
    K.rbox([1850.0, YS + 0.3, 4.0, 1910.0, YS + 1.4, 50.0], MAT['black'], c=0.3)
    K.rbox([XW + 0.3, 4220.0, 4.0, XW + 1.4, 4280.0, 50.0], MAT['black'], c=0.3)                        # the lobby's west wall vent (post_spawn_vent_w)
    K.rbox([2010.0, YS + 0.3, 4.0, 2070.0, YS + 1.4, 50.0], MAT['black'], c=0.3)                       # the second south vent (post_spawn_vent_s2)
    REPORT['spawners'] = [s[0] for s in sp]
    # Q3 minute 23:52 (docs/station-zero/zones/police_post.md, modules/egg.gsc): Pell's brass punch on the duty desk (x 1624..1656, y 4082..4178, top 35), at its north end clear of the typewriter (1646, 4130), the
    # clipboard (1630, 4150) and the lamp; the card's (1650, 4120) is the typewriter's place. STAND-IN: the Night Inspector (boss) does not exist yet, so the punch lies on the desk; the module spawns it (stock pliers).
    B.marker(m, 'egg_punch', (1648.0, 4162.0, 0.0), name='pell_punch', yaw=0.0, layer='post_gameplay', id='post_marker_egg_punch')
    REPORT['egg_punch'] = [1648.0, 4162.0, 0.0]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('north_post_lobby', (1020.0, 3796.0, 62.0), 5.0, 2.0), ('north_post_counter', (1250.0, 4210.0, 62.0), 340.0, 0.0), ('north_post_duty', (1450.0, 4500.0, 62.0), 320.0, 4.0),
            ('north_post_cell', (1920.0, 4300.0, 62.0), 45.0, 0.0), ('north_post_armoury', (1700.0, 3960.0, 62.0), 265.0, 0.0), ('north_post_d2', (1496.0, 4540.0, 62.0), 90.0, 4.0),
            ('north_post_east', (1450.0, 3980.0, 62.0), 0.0, 2.0), ('north_post_ladder', (1300.0, 4060.0, 62.0), 180.0, 18.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    counter(m)
    hatch_and_ladder(m)
    desks(m)
    cages(m)
    lockers(m)
    public(m)
    dressing(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='post_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
