r"""exch_hall: the Lodestar Exchange (bible zone 13), where ZERO lives: Lodestar's 1984 relay exchange inside the station (worker S-X, 2 Dec 2026; X1-EXCHANGE.md).

    called by station_doc.build after exch_stair.build:  exch_hall.build(m)

Box x 3000..4200, y 3200..4000 (the old control room's footprint and more), floor -320, ceiling -32 (288 high). The south wall (y 3184..3200, x 2600..3600) is the Converter Hall's
(east_hall: D16 in it, x 3008..3184, 1250); this module walls x 3600..4216 beside it and draws the interior face of the whole wall. The west wall (x 2984..3000) carries the cage door
D17 (y 3790..3910, 1500) to the staff stair's apron (exch_stair). The Capsule Post's hatch SIGNALS stands on the north wall at x 3320 (marker row of sz_post_tubes.HATCHES, zone `exchange`),
its tube hangs along y 3940 at z -73 from x 3320 to the west wall: nothing taller than 100 stands under that band.
Plan (x east, y north):
    lobby       x 3000..3286   D16 and D17 arrive here; the operator's cord switchboard on the west wall, ZERO's three green-screen terminals along the north wall
    south strip y 3200..3340   Baker's Dozens (south wall, x 3300, facing north), the SMG wall buy (x 3440, 1500), the cable riser door (x 3665..3725) and the aisle plates
    rack field  x 3279..3841   seven rows of relay racks (pitch 90, 30 wide in y, 22 deep), six aisles (A to F), cross passes at staggered places; fronts of rows 0, 2, 4, 6 face east
    east pass   x 3841..3930   the corridor to the three rooms of the east wing
    east wing   x 3930..4200   the supervisor's glass office (y 3200..3430), the tape library (3446..3770) with two tape drives, the print room (3786..4000) knee-deep in fan-fold paper
Racks are authored (frame, shelves, relay rows with windows, three states: whole, stripped, burnt); one has the empty core bay (hook H7).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
from west_common import B, P, lathe, obox  # noqa: E402
from exch_common import MAT, copy_get  # noqa: E402
import north_common as NC  # noqa: E402
import hall_body as HB  # noqa: E402
import exch_stair as ES  # noqa: E402

K = NC.Kit('ex', None)
REPORT = K.report
LAYERS = ('ex_shell', 'ex_joinery', 'ex_racks', 'ex_dress', 'ex_lights', 'ex_gameplay', 'ex_cams')

X0, X1, Y0, Y1 = 3000.0, 4200.0, 3200.0, 4000.0
F, C = -320.0, -32.0
WT = 16.0
D16 = (3008.0, 3184.0, F, -96.0)
D17 = ES.D17_EX                                  # (y0, y1, z0, z1) in the west wall
HATCH = (3320.0, 4000.0)
WING_X = 3930.0                                  # the east wing's west partition (x 3930..3946)
OFFICE_Y1 = 3430.0                               # the office's north partition y 3430..3446
PRINT_Y0 = 3778.0                                # the print room's south partition y 3778..3794
DOORS_WING = {'office': (3296.0, 3376.0), 'tape': (3590.0, 3670.0), 'print': (3836.0, 3916.0)}
DOOR_H = 90.0
ROW_X = [3290.0 + 90.0 * k for k in range(7)]    # centre of each rack row (pitch 90: aisles 68 clear between the fronts)
RACK_D, RACK_W, RACK_H = 22.0, 30.0, 96.0
ROW_SEGS = [[(3340, 3490), (3550, 3700), (3760, 3880)], [(3340, 3430), (3490, 3640), (3700, 3880)], [(3340, 3520), (3580, 3730), (3790, 3880)], [(3340, 3460), (3520, 3670), (3730, 3880)],
            [(3340, 3550), (3610, 3760), (3820, 3880)], [(3340, 3430), (3490, 3700), (3760, 3880)], [(3340, 3490), (3550, 3640), (3700, 3880)]]
CORE = (3, 1)                                    # row 3, segment 1: the rack with the empty core bay
AISLE_X = [3335.0 + 90.0 * k for k in range(6)]
# trench b's ground spawner stands in aisle E: it was at y 3436, 6 units from the cross pass of row 5 (y 3430..3490), and its zombies walked east into the pass's rack corner and pinned
# (Forge x1_ex_a, 2 Dec 2026: chase 1 of 2); y 3376 is the middle of the aisle's cell row 105, 54 from the pass, so the path runs south down the aisle
# the real cause (W2 trace, 3 Dec 2026, integ8 run 20261203-032053-0502-x1_ex_a): a ground spawner's zombie climbs out walking along the spawner's yaw (trench a and c, yaw 90, walk +y at
# speed 23..53); b had yaw 0, so it walked +x out of the aisle (nav x 3680..3712) into the rack of row 5 at x 3729 and pinned. The nav is whole (BFS: spawner cell reaches the player's cell). Yaw 270 = south, down the aisle.
TRENCH_B_Y = 3376.0


def _faces(S, axis, plane, a0, a1, facing, openings=(), z0=F, z1=C, bands=None):
    """a wall face in bands (dado, wainscot, plaster) with openings (s0, s1, zlo, zhi)"""
    bands = bands or WALL_BANDS
    for lo, hi, mat in bands:
        lo, hi = max(lo, z0), min(hi, z1)
        if hi - lo > 0.4:
            S.add(mat, P.wall_face(axis, plane, a0, a1, lo, hi, facing, openings=list(openings)))


WALL_BANDS = [(F, F + 30.0, MAT['black']), (F + 30.0, F + 96.0, MAT['dado']), (F + 96.0, F + 102.0, MAT['yellow']), (F + 102.0, C, MAT['beige'])]


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    S = K.soup
    # the old control room's walls and slab can outlive remove_room's box cut (its east wall stood at x 3584..3616): cut the whole old footprint and a strip past its east face, west section's way (west_parlour)
    B.replace(m, box=[2600.0, Y0 + 1.0, -420.0, 3640.0, 4160.0, -20.0], what=['render', 'collision', 'nav'], layer='ex_shell', id='ex_cut_old_room')
    B.replace(m, box=[2600.0, Y0 + 1.0, -20.0, 3640.0, 4160.0, 140.0], what=['render', 'collision', 'nav'], layer='ex_shell', id='ex_cut_old_ceiling')
    B.floor(m, [X0, Y0, X1, Y1], F, MAT['tile_f'], id='ex_floor')
    B.ceiling(m, [X0, Y0, X1, Y1], C, MAT['ceil'], id='ex_ceiling')
    B.wall(m, [3600.0, Y0 - WT, F - 16.0, X1 + WT, Y0, C + 8.0], MAT['concrete_d'], axis='x', mode='collision', id='ex_wall_s')
    B.wall(m, [X0 - WT, Y1, F - 16.0, X1 + WT, Y1 + WT, C + 8.0], MAT['concrete_d'], axis='x', mode='collision', id='ex_wall_n')
    B.wall(m, [X1, Y0 - WT, F - 16.0, X1 + WT, Y1 + WT, C + 8.0], MAT['concrete_d'], axis='y', mode='collision', id='ex_wall_e')
    B.wall(m, [X0 - WT, Y0 - WT, F - 16.0, X0, 3700.0 - 16.0, C + 8.0], MAT['concrete_d'], axis='y', mode='collision', id='ex_wall_w')
    # the stair apron's walls and the cage door's wall piece are exch_stair's (x 2984..3000, y 3684..4016)
    _faces(S, 'x', Y0 + 0.5, X0, X1, +1, openings=[(D16[0], D16[1], D16[2], D16[3])])
    _faces(S, 'x', Y1 - 0.5, X0, X1, -1)
    _faces(S, 'y', X1 - 0.5, Y0, Y1, -1)
    _faces(S, 'y', X0 + 0.5, Y0, Y1, +1, openings=[(D17[0], D17[1], D17[2], D17[3])])
    # the sill of D16 (the vestibule's floor is east_hall's) and the corners: steel angle at every inner corner
    for (cx, cy) in ((X0 + 3.0, Y0 + 3.0), (X1 - 3.0, Y0 + 3.0), (X0 + 3.0, Y1 - 3.0), (X1 - 3.0, Y1 - 3.0)):
        K.rbox([cx - 3.0, cy - 3.0, F, cx + 3.0, cy + 3.0, C], MAT['girder'], c=0.5)
    # ceiling: a suspended tile grid (the material), a cove of steel along the walls, and the girders of 1931 across every 200 (the old station's)
    for x in range(int(X0) + 100, int(X1), 200):
        K.rbox([x - 5.0, Y0, C - 14.0, x + 5.0, Y1, C - 1.0], MAT['girder'], c=0.5)
    K.rbox([X0, Y0, C - 6.0, X1, Y0 + 6.0, C], MAT['girder'], c=0.4)
    K.rbox([X0, Y1 - 6.0, C - 6.0, X1, Y1, C], MAT['girder'], c=0.4)
    # east wing partitions
    wx0, wx1 = WING_X, WING_X + 16.0
    B.wall(m, [wx0, Y0, F, wx1, OFFICE_Y1 + 16.0, C], MAT['plaster'], axis='y', mode='collision', openings=[(DOORS_WING['office'][0], DOORS_WING['office'][1], F, F + DOOR_H)], id='ex_part_office_w')
    B.wall(m, [wx0, OFFICE_Y1 + 16.0, F, wx1, Y1, C], MAT['plaster'], axis='y', mode='collision',
           openings=[(DOORS_WING['tape'][0], DOORS_WING['tape'][1], F, F + DOOR_H), (DOORS_WING['print'][0], DOORS_WING['print'][1], F, F + DOOR_H)], id='ex_part_w')
    B.wall(m, [wx1, OFFICE_Y1, F, X1, OFFICE_Y1 + 16.0, C], MAT['plaster'], axis='x', mode='collision', id='ex_part_office_n')
    B.wall(m, [wx1, PRINT_Y0, F, X1, PRINT_Y0 + 16.0, C], MAT['plaster'], axis='x', mode='collision', id='ex_part_print_s')
    # the west partition's render, east pass side (looking west into the pass: facing -x) and room sides (facing +x)
    for lo, hi, mat in WALL_BANDS:
        S.add(mat, P.wall_face('y', wx0 - 0.5, OFFICE_Y1 + 16.0, Y1, lo, hi, -1, openings=[(DOORS_WING['tape'][0], DOORS_WING['tape'][1], F, F + DOOR_H), (DOORS_WING['print'][0], DOORS_WING['print'][1], F, F + DOOR_H)]))
        S.add(mat, P.wall_face('y', wx1 + 0.5, OFFICE_Y1 + 16.0, Y1, lo, hi, +1, openings=[(DOORS_WING['tape'][0], DOORS_WING['tape'][1], F, F + DOOR_H), (DOORS_WING['print'][0], DOORS_WING['print'][1], F, F + DOOR_H)]))
        S.add(mat, P.wall_face('x', OFFICE_Y1 + 16.5, wx1, X1, lo, hi, +1))
        S.add(mat, P.wall_face('x', PRINT_Y0 + 16.5, wx1, X1, lo, hi, +1))
        S.add(mat, P.wall_face('x', PRINT_Y0 - 0.5, wx1, X1, lo, hi, -1))
    # the tape room is cold blue grey: the wall of its north face is re-skinned plaster (above)
    # the head of every wing door: a steel frame
    for nm, (a, b) in DOORS_WING.items():
        for yy in (a - 4.0, b):
            K.rbox([wx0 - 1.0, yy, F, wx1 + 1.0, yy + 4.0, F + DOOR_H + 4.0], MAT['steel2'], c=0.4)
        K.rbox([wx0 - 1.0, a - 4.0, F + DOOR_H, wx1 + 1.0, b + 4.0, F + DOOR_H + 4.0], MAT['steel2'], c=0.4)


# ------------------------------------------------------------------------------------------------ relay racks
def rack(S, cx, cy, sg, state, R, core=False):
    """one rack: footprint 22 (x) by 30 (y), 96 high, front toward sg (+1 east, -1 west). state 0 whole, 1 stripped (empty bays, hanging cable), 2 burnt (black windows, soot)"""
    d0, d1 = -RACK_D / 2.0, RACK_D / 2.0
    xr = lambda d: cx + sg * d

    def bx(a, b, y0, y1, z0, z1, mat, c=0.2):
        xa, xb = sorted((xr(a), xr(b)))
        K.rbox([xa, cy + y0, F + z0, xb, cy + y1, F + z1], MAT[mat], c=c)
    bx(d0, d1, -15.0, 15.0, 0.0, 4.0, 'steel2')                    # plinth (w/metal_painted_04: the dark painted metal of the first pass, w/metal_painted_02_dark, read purple under the cool lights)
    bx(d0, d1, -15.0, -13.2, 4.0, RACK_H, 'steel2', 0.15)          # uprights
    bx(d0, d1, 13.2, 15.0, 4.0, RACK_H, 'steel2', 0.15)
    bx(d0, d1, -15.0, 15.0, RACK_H - 2.0, RACK_H, 'steel2', 0.15)  # head
    bx(d0, d0 + 1.2, -13.2, 13.2, 4.0, RACK_H - 2.0, 'steel', 0.1)   # back plate
    nb = 6
    pitch = (RACK_H - 12.0) / nb
    xf = xr(d1)
    bay_state = []
    for b in range(nb):
        z0 = 6.0 + b * pitch
        gone = (state == 1 and R.random() < 0.38) or (core and b in (2, 3))
        bay_state.append(gone)
        bx(d0 + 1.2, d1 - 1.0, -13.2, 13.2, z0, z0 + 1.0, 'steel', 0.1)                # shelf
        if gone:
            if core:
                bx(d0 + 1.2, d0 + 2.0, -13.2, 13.2, z0 + 1.0, z0 + pitch - 1.0, 'redp', 0.05)    # the back of the bay shows red lacquer: the part was taken from here
            # cables hang out of an empty bay
            for k in range(4):
                yy = -9.0 + k * 6.0 + R.uniform(-1.0, 1.0)
                bx(d1 - 3.0, d1 - 1.4, yy, yy + 1.4, z0 - (4.0 if state == 1 else 12.0) + R.uniform(-2.0, 2.0), z0 + pitch - 2.0, 'black', 0.05)
            continue
        bx(d0 + 1.4, d1 - 2.2, -13.0, 13.0, z0 + 1.0, z0 + pitch - 3.0, 'relay', 0.3)     # the relay row
        bx(d1 - 2.2, d1 - 1.4, -13.0, 13.0, z0 + 1.0, z0 + 3.6, 'brass', 0.05)           # the contact comb
        wm = 'black' if state == 2 else ('glass' if (b + int(cy / 30.0)) % 3 == 0 else ('cream' if (b + int(cy / 30.0)) % 3 == 1 else 'brass'))
        for k in range(7):
            ya = -12.0 + k * 3.6
            if state == 2 and R.random() < 0.5:
                continue
            S.add(MAT[wm], P.wall_face('y', xr(d1 - 2.1), cy + ya, cy + ya + 2.6, F + z0 + 4.0, F + z0 + pitch - 4.0, sg))
    # the head plate (a stencil band) and the rack's number plate
    S.add(MAT['yellow'], P.wall_face('y', xr(d1) + 0.35 * sg, cy - 12.0, cy + 12.0, F + RACK_H - 6.0, F + RACK_H - 3.0, sg))
    return bay_state


def racks(m):
    K.layer(m, 'racks')
    R = NC.rng(1984)
    S = K.soup
    n = 0
    clips = 0
    for row, xc in enumerate(ROW_X):
        sg = 1 if row % 2 == 0 else -1
        for si, (ya, yb) in enumerate(ROW_SEGS[row]):
            cnt = int((yb - ya) / RACK_W)
            for i in range(cnt):
                cy = ya + RACK_W * (i + 0.5)
                state = 0 if R.random() < 0.7 else (1 if R.random() < 0.7 else 2)
                core = (row, si) == CORE and i == cnt // 2
                if core:
                    state = 0
                rack(S, xc, cy, sg, state, R, core=core)
                n += 1
                if core:
                    REPORT['core_rack'] = [xc, cy]
            K.clip(m, [xc - RACK_D / 2.0, ya, F, xc + RACK_D / 2.0, ya + cnt * RACK_W, F + RACK_H], id='ex_rackclip_%d_%d' % (row, si), layer='ex_racks')
            clips += 1
            # tags on the front of the first rack of the segment (Neon): the bank numbers; the core tag on the empty bay
            if si == 0 and row in (0, 1, 2, 3, 4, 5, 6) and row % 2 == 0 and row // 2 < 4:
                B.sign(m, text=copy_get('ex_bank_%d' % (row // 2 + 1), 'RELAY BANK'), at=(xc + sg * (RACK_D / 2.0 + 0.4), ya + 15.0, F + RACK_H - 12.0), normal=(float(sg), 0.0, 0.0), size=(26.0, 6.0),
                       font='bahnschrift', color=[0.08, 0.08, 0.08], background=[0.9, 0.88, 0.8], layer='ex_racks', id='ex_bank_tag_%d' % row)
    REPORT['racks'] = n
    REPORT['rack_clips'] = clips
    cr = REPORT.get('core_rack')
    if cr:
        xc, cy = cr
        sg = 1 if CORE[0] % 2 == 0 else -1
        B.sign(m, text=copy_get('ex_core_tag', 'CORE BAY - SIGNED OUT\nNO RETURN - 31 DEC 84'), at=(xc + sg * (RACK_D / 2.0 + 0.5), cy, F + 48.0), normal=(float(sg), 0.0, 0.0), size=(28.0, 20.0),
               font='impact', color=[0.95, 0.9, 0.7], background=[0.55, 0.06, 0.06], layer='ex_racks', id='ex_core_tag')
        B.fixture(m, 'beacon_wall', (xc + sg * (RACK_D / 2.0 + 0.5), cy + 13.0, F + 78.0), 0.0 if sg > 0 else 180.0, group='emergency', bake='baked', zone='exchange', layer='ex_lights', id='ex_core_beacon')
        # minute 23:55 (modules/egg.gsc): the empty ZERO CORE bay's front, on the floor, facing the aisle (the bay is the middle of the rack, z +34..+62)
        B.marker(m, 'egg_core', (xc + sg * (RACK_D / 2.0), cy, F), name='zero_core_bay', yaw=0.0 if sg > 0 else 180.0, layer='ex_gameplay', id='ex_marker_egg_core')
    # floor lines: a yellow safety line along both sides of each rack segment, 4 wide, 2 in front of the plinth
    for row, xc in enumerate(ROW_X):
        for si, (ya, yb) in enumerate(ROW_SEGS[row]):
            for sg in (-1.0, 1.0):
                xa = xc + sg * (RACK_D / 2.0 + 4.0)
                K.rbox([min(xa, xa + sg * 3.0), ya, F, max(xa, xa + sg * 3.0), yb, F + 0.4], MAT['hazard'], c=0.05)
    # aisle plates on both end walls
    for k, x in enumerate(AISLE_X):
        t = copy_get('ex_aisle_' + 'abcdef'[k], 'AISLE ' + 'ABCDEF'[k])
        B.sign(m, text=t, at=(x, Y0 + 0.5, F + 150.0), normal=(0.0, 1.0, 0.0), size=(46.0, 9.0), font='impact', color=[0.08, 0.08, 0.08], background=[0.95, 0.78, 0.1], layer='ex_joinery', id='ex_aisle_s_%d' % k)
        B.sign(m, text=t, at=(x, Y1 - 0.5, F + 150.0), normal=(0.0, -1.0, 0.0), size=(46.0, 9.0), font='impact', color=[0.08, 0.08, 0.08], background=[0.95, 0.78, 0.1], layer='ex_joinery', id='ex_aisle_n_%d' % k)


def overhead(m):
    """cable ladders: east-west over the two main cross passes, north-south over each row; yellow Lodestar steel, black bundles laid in them. Nothing near y 3909..3971 (the tube)"""
    K.layer(m, 'joinery')
    S = K.soup
    zt = C - 22.0
    for yc in (3520.0, 3716.0):
        K.rbox([3280.0, yc - 12.0, zt, 3845.0, yc - 10.0, zt + 5.0], MAT['yellow'], c=0.1)
        K.rbox([3280.0, yc + 10.0, zt, 3845.0, yc + 12.0, zt + 5.0], MAT['yellow'], c=0.1)
        for x in range(3284, 3845, 18):
            K.rbox([x, yc - 10.0, zt, x + 1.6, yc + 10.0, zt + 1.6], MAT['steel2'], c=0.05)
        for k, dy in enumerate((-6.0, -1.0, 4.0)):
            K.rbox([3282.0, yc + dy, zt + 1.6, 3843.0, yc + dy + 3.0, zt + 4.4], MAT['black'], c=0.4)
        for x in (3320.0, 3560.0, 3820.0):                    # hangers
            K.rbox([x, yc - 12.0, zt + 5.0, x + 2.0, yc - 10.0, C], MAT['steel2'], c=0.05)
            K.rbox([x, yc + 10.0, zt + 5.0, x + 2.0, yc + 12.0, C], MAT['steel2'], c=0.05)
    for xc in ROW_X:
        zt2 = C - 34.0
        K.rbox([xc - 11.0, 3335.0, zt2, xc - 9.0, 3890.0, zt2 + 5.0], MAT['yellow'], c=0.1)
        K.rbox([xc + 9.0, 3335.0, zt2, xc + 11.0, 3890.0, zt2 + 5.0], MAT['yellow'], c=0.1)
        for y in range(3340, 3890, 20):
            K.rbox([xc - 10.0, y, zt2, xc + 10.0, y + 1.6, zt2 + 1.6], MAT['steel2'], c=0.05)
        K.rbox([xc - 7.0, 3338.0, zt2 + 1.6, xc + 7.0, 3888.0, zt2 + 4.4], MAT['black'], c=0.4)
        for y in (3360.0, 3620.0, 3860.0):
            K.rbox([xc - 11.0, y, zt2 + 5.0, xc - 9.0, y + 2.0, C], MAT['steel2'], c=0.05)
            K.rbox([xc + 9.0, y, zt2 + 5.0, xc + 11.0, y + 2.0, C], MAT['steel2'], c=0.05)
    # trunk: a fat bundle from the north wall riser (x 3665..3725) down to the first cross ladder, a Lodestar yellow cover
    K.rbox([3612.0, 3780.0, zt - 8.0, 3648.0, 4000.0, zt + 10.0], MAT['yellow'], c=0.8)


# ------------------------------------------------------------------------------------------------ the lobby
def phone(x, y, z, yaw):
    """a black desk telephone (authored: no stock desk phone is in the template zone): a base with a dial disc, a cradle, the handset across it. yaw 0 = the dial faces +x"""
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ax = (c, sn, 0.0)
    ay = (-sn, c, 0.0)
    az = (0.0, 0.0, 1.0)
    pos = lambda a, b, d: (x + ax[0] * a + ay[0] * b, y + ax[1] * a + ay[1] * b, z + d)
    obox(K.soup, MAT['black'], pos(0.0, 0.0, 2.2), ax, ay, az, 5.0, 4.0, 2.2)
    obox(K.soup, MAT['black'], pos(-1.0, 0.0, 5.4), ax, ay, az, 2.4, 3.4, 1.4)
    obox(K.soup, MAT['black'], pos(-1.0, 0.0, 7.4), ax, ay, az, 2.2, 6.4, 0.8)                  # the handset
    for sy in (-6.0, 6.0):
        obox(K.soup, MAT['black'], pos(-1.0, sy, 7.0), ax, ay, az, 2.6, 1.6, 1.4)
    K.soup.add(MAT['white'], lathe(*pos(3.0, 0.0, 4.5)[:2], pos(3.0, 0.0, 4.5)[2], [(2.2, 0.0), (2.2, 0.4)], sides=12, axis='z'))


def lobby(m):
    K.layer(m, 'joinery')
    S = K.soup
    # the operator's cord switchboard: a walnut desk-front, a slanted jack panel (here vertical, 46 high), rows of jacks and cords, a lamp strip, two operator chairs
    x0, y0, y1 = X0 + 0.5, 3480.0, 3680.0
    K.rbox([x0, y0, F, x0 + 40.0, y1, F + 34.0], MAT['walnut'], c=1.0)
    K.rbox([x0, y0 - 4.0, F + 34.0, x0 + 44.0, y1 + 4.0, F + 38.0], MAT['walnut2'], c=0.8)
    K.rbox([x0, y0, F + 38.0, x0 + 10.0, y1, F + 104.0], MAT['black'], c=0.8)
    for row in range(4):
        z = F + 48.0 + row * 12.0
        for k in range(24):
            yy = y0 + 8.0 + k * 8.0
            K.soup.add(MAT['brass'], lathe(x0 + 10.0, yy, z, [(1.6, 0.0), (1.6, 0.5)], sides=6, axis='x'))
            K.soup.add(MAT['black'], lathe(x0 + 10.0, yy, z, [(0.7, 0.4), (0.7, 0.9)], sides=6, axis='x'))
    for k in range(24):                                                             # the lamp strip: one lit window per jack column, the odd ones out
        yy = y0 + 8.0 + k * 8.0
        S.add(MAT['cream'] if k % 5 else MAT['redp'], P.wall_face('y', x0 + 10.4, yy - 2.0, yy + 2.0, F + 96.0, F + 100.0, +1))
    # cords lying from the jacks to the shelf: black thin runs
    R = NC.rng(33)
    for k in range(14):
        yy = y0 + 12.0 + k * 13.0
        K.rbox([x0 + 10.4, yy, F + 48.0 + R.choice((0, 12, 24)), x0 + 20.0 + R.uniform(0.0, 8.0), yy + 1.6, F + 51.0 + R.choice((0, 12, 24))], MAT['black'], c=0.05)
        K.rbox([x0 + 20.0, yy, F + 38.0, x0 + 26.0 + R.uniform(0.0, 8.0), yy + 1.6, F + 40.0], MAT['black'], c=0.05)
    K.clip(m, [x0, y0 - 4.0, F, x0 + 44.0, y1 + 4.0, F + 104.0], id='ex_switchboard_clip', layer='ex_joinery')
    K.place(m, 'cp_disco_restaurant_chair_lod0', X0 + 78.0, 3540.0, yaw=180.0, z=F, id='ex_op_chair_a', clip=True)
    K.place(m, 'cp_disco_restaurant_chair_lod0', X0 + 80.0, 3624.0, yaw=190.0, z=F, id='ex_op_chair_b', clip=True)
    K.place(m, 'lag_portable_radio', X0 + 30.0, 3580.0, yaw=90.0, z=F + 38.0, id='ex_op_radio', layer='ex_dress')
    phone(X0 + 28.0, 3650.0, F + 38.0, 180.0)
    B.sign(m, text=copy_get('ex_notice_hold', 'HOLD LINE UNTIL ZERO CLEARS'), at=(X0 + 0.8, 3580.0, F + 126.0), normal=(1.0, 0.0, 0.0), size=(78.0, 10.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='ex_joinery', id='ex_sign_hold')
    # ZERO's terminals along the north wall: three desks, a CRT each with a green line, a stool; the lamp over the middle one
    for k, x in enumerate((3060.0, 3140.0, 3220.0)):
        K.rbox([x - 30.0, 3962.0, F, x + 30.0, 3998.0, F + 30.0], MAT['steel'], c=0.6)
        K.rbox([x - 32.0, 3960.0, F + 30.0, x + 32.0, 3999.0, F + 32.0], MAT['girder'], c=0.5)
        K.place(m, 'zmb_tv_crt_01', x, 3984.0, yaw=270.0, z=F + 32.0, id='ex_crt_%d' % k, clip=False, layer='ex_dress')
        B.sign(m, text=copy_get('ex_screen_%d' % (k + 1), 'RUN 047 HELD').replace(' - ', chr(10)), at=(x, 3984.0 - 12.4, F + 44.0), normal=(0.0, -1.0, 0.0), size=(19.0, 13.0), font='consolas', color=[0.35, 1.0, 0.45],
               background=[0.02, 0.07, 0.03], emissive=1.3, layer='ex_dress', id='ex_screen_%d' % k)
        K.rbox([x - 12.0, 3958.0, F + 32.0, x + 12.0, 3968.0, F + 34.0], MAT['black'], c=0.4)           # keyboard
        K.place(m, 'cp_disco_restaurant_chair_lod0', x, 3932.0, yaw=90.0, z=F, id='ex_term_chair_%d' % k, clip=True)
    K.clip(m, [3026.0, 3958.0, F, 3254.0, 3999.0, F + 36.0], id='ex_terms_clip', layer='ex_joinery')
    B.sign(m, text=copy_get('ex_notice_hum', 'RELAY HUM CONSTANT - NORMAL'), at=(3140.0, Y1 - 0.8, F + 126.0), normal=(0.0, -1.0, 0.0), size=(90.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ex_joinery', id='ex_sign_hum')
    # the entrance wall: LODESTAR over D16 and the fire notice, the exit sign over D17; the compass-star badge as a brass disc
    B.sign(m, text=copy_get('ex_front', 'LODESTAR SIGNAL EXCHANGE'), at=(3096.0, Y0 + 0.8, F + 262.0), normal=(0.0, 1.0, 0.0), size=(170.0, 18.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='ex_joinery', id='ex_sign_front')
    B.sign(m, text=copy_get('ex_front_sub', 'SIGNAL & TELEPHONE - ZERO'), at=(3096.0, Y0 + 0.8, F + 240.0), normal=(0.0, 1.0, 0.0), size=(150.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ex_joinery', id='ex_sign_front_sub')
    K.soup.add(MAT['brass'], lathe(3226.0, Y0 + 0.5, F + 252.0, [(14.0, 0.0), (14.0, 1.0)], sides=16, axis='y'))
    for a in range(8):
        ang = math.pi / 4.0 * a
        obox(K.soup, MAT['black'], (3226.0 + 10.0 * math.cos(ang), Y0 + 1.6, F + 252.0 + 10.0 * math.sin(ang)), (math.cos(ang), 0.0, math.sin(ang)), (0.0, 1.0, 0.0), (-math.sin(ang), 0.0, math.cos(ang)), 6.0, 0.4, 1.2)
    B.sign(m, text=copy_get('ex_d17', 'DOOR D-17 - STAFF & DOCK'), at=(X0 + 0.8, 3850.0, D17[3] + 22.0), normal=(1.0, 0.0, 0.0), size=(110.0, 12.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ex_joinery', id='ex_sign_d17')
    for yy in (D17[0] - 8.0, D17[1]):                                               # D17's jambs on this side
        K.rbox([X0 + 0.5, yy, F, X0 + 5.0, yy + 8.0, D17[3] + 8.0], MAT['hazard'], c=0.6)
    K.rbox([X0 + 0.5, D17[0] - 8.0, D17[3], X0 + 5.0, D17[1] + 8.0, D17[3] + 8.0], MAT['steel2'], c=0.6)
    B.fixture(m, 'exit_sign', (X0 + 1.0, 3768.0, D17[3] + 44.0), 0.0, group='emergency', bake='baked', zone='exchange', layer='ex_lights', id='ex_exit_d17')
    B.fixture(m, 'exit_sign', (3256.0, Y0 + 1.0, F + 200.0), 90.0, group='emergency', bake='baked', zone='exchange', layer='ex_lights', id='ex_exit_d16')
    # the sign-in desk and bench by D16: a visitors' book on a lectern, a bench, the stencilled rules
    K.rbox([3200.0, 3226.0, F, 3236.0, 3262.0, F + 40.0], MAT['wood'], c=0.8)
    K.rbox([3198.0, 3224.0, F + 40.0, 3238.0, 3264.0, F + 43.0], MAT['girder'], c=0.5)
    K.place(m, 'hjk_clipboard_wpaper', 3218.0, 3244.0, yaw=45.0, z=F + 43.0, id='ex_book', layer='ex_dress')
    K.clip(m, [3198.0, 3224.0, F, 3238.0, 3264.0, F + 44.0], id='ex_lectern_clip', layer='ex_joinery')


# ------------------------------------------------------------------------------------------------ the south strip: Baker's Dozens, the SMG, the risers
def south(m):
    K.layer(m, 'joinery')
    S = K.soup
    # Baker's Dozens stands on the south wall at x 3300 facing north (the base's perk row, moved by edits/exchange.json): a tiled bay behind it, an enamel plaque, a bench
    K.rbox([3262.0, Y0 + 0.5, F, 3338.0, Y0 + 2.0, F + 110.0], MAT['tile'], c=0.2)
    K.rbox([3258.0, Y0, F, 3262.0, Y0 + 8.0, F + 112.0], MAT['girder'], c=0.4)
    K.rbox([3338.0, Y0, F, 3342.0, Y0 + 8.0, F + 112.0], MAT['girder'], c=0.4)
    B.sign(m, text=copy_get('ex_perk_wall', 'BAKERS CANTEEN - NIGHT'), at=(3300.0, Y0 + 2.6, F + 128.0), normal=(0.0, 1.0, 0.0), size=(70.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.35, 0.12, 0.1], layer='ex_joinery', id='ex_sign_perk')
    K.place(m, 'fac_trash_bin', 3372.0, 3214.0, yaw=0.0, z=F, id='ex_perk_bin', clip=True)
    # the SMG on the south wall at x 3440 (1500), its chalk mark and the plate
    B.wallbuy(m, (3440.0, Y0 + 6.0, F), weapon_class='smg', cost=1500, yaw=90.0, layer='ex_gameplay', id='ex_buy_smg')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('smg'), at=(3440.0, Y0 + 0.8, F + 66.0), normal=(0.0, 1.0, 0.0), size=(80.0, 40.0), layer='ex_gameplay', id='ex_chalk_smg')
    except Exception as e:                                     # the chalk is dressing: its art lives in the SDK's runtime folder
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    B.sign(m, text=copy_get('ex_smg', 'HRT ARMS RACK - D17'), at=(3440.0, Y0 + 1.0, F + 104.0), normal=(0.0, 1.0, 0.0), size=(54.0, 8.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ex_joinery', id='ex_sign_smg')
    # cable riser doors: a steel cabinet door in the south wall (x 3665..3725) and the north wall (x 3665..3725); the wall spawners come out of them
    for yy, nrm, wy in ((Y0 + 0.5, +1.0, Y0), (Y1 - 0.5, -1.0, Y1)):
        a, b = sorted((yy, yy + nrm * 5.0))
        K.rbox([3663.0, a, F, 3667.0, b, F + 124.0], MAT['yellow'], c=0.2)
        K.rbox([3723.0, a, F, 3727.0, b, F + 124.0], MAT['yellow'], c=0.2)
        K.rbox([3663.0, a, F + 120.0, 3727.0, b, F + 124.0], MAT['yellow'], c=0.2)
        a2, b2 = sorted((yy, yy + nrm * 2.0))
        K.rbox([3667.0, a2, F + 4.0, 3723.0, b2, F + 120.0], MAT['steel2'], c=0.2)
        K.rbox([3691.0, min(yy + nrm * 2.0, yy + nrm * 4.0), F + 50.0, 3695.0, max(yy + nrm * 2.0, yy + nrm * 4.0), F + 70.0], MAT['brass'], c=0.1)
    B.sign(m, text='RISER 2', at=(3695.0, Y0 + 5.6, F + 108.0), normal=(0.0, 1.0, 0.0), size=(28.0, 6.0), font='impact', color=[0.08, 0.08, 0.08], background=[0.95, 0.78, 0.1], layer='ex_joinery', id='ex_riser_s_plate')
    B.sign(m, text='RISER 1', at=(3695.0, Y1 - 5.6, F + 108.0), normal=(0.0, -1.0, 0.0), size=(28.0, 6.0), font='impact', color=[0.08, 0.08, 0.08], background=[0.95, 0.78, 0.1], layer='ex_joinery', id='ex_riser_n_plate')
    # the hatch: its mouth is the Capsule Post's; a yellow-and-black floor box in front keeps the place clear, a plate over it
    K.rbox([HATCH[0] - 34.0, 3946.0, F, HATCH[0] + 34.0, 3950.0, F + 0.4], MAT['hazard'], c=0.05)
    # a cable trench: two lifted floor tiles (black pit with its cables) in the south strip and in aisle B; ground spawners come out of them
    R = NC.rng(7)
    for tid, (tx, ty) in enumerate(((3425.0, 3612.0), (3695.0, TRENCH_B_Y), (3500.0, 3302.0))):
        K.rbox([tx - 14.0, ty - 14.0, F, tx + 14.0, ty + 14.0, F + 0.5], MAT['black'], c=0.05)
        for k in range(5):
            K.rbox([tx - 12.0 + k * 5.0, ty - 13.0, F + 0.5, tx - 10.0 + k * 5.0, ty + 13.0, F + 2.0], MAT['wire'], c=0.2)
        K.rbox([tx + 16.0, ty - 14.0, F, tx + (34.0 if tx == 3695.0 else 46.0), ty + 14.0, F + 1.2], MAT['tile_f'], c=0.2)             # the lifted tile on the floor beside it


# ------------------------------------------------------------------------------------------------ the east wing
def office(m):
    K.layer(m, 'joinery')
    S = K.soup
    x0, x1, y0, y1 = WING_X + 16.0, X1, Y0, OFFICE_Y1
    # the glass walls: the west one (x 3880) with the door at y 3300..3364 and the north one (y 3430): sill panel to 34, glass to 120, a transom to the ceiling, steel mullions every 60
    glass_z0, glass_z1 = F + 34.0, F + 122.0
    for yy0, yy1 in ((Y0 + 8.0, DOORS_WING['office'][0] - 4.0), (DOORS_WING['office'][1] + 4.0, OFFICE_Y1)):
        S.add(MAT['glass'], P.wall_face('y', WING_X + 8.0, yy0, yy1, glass_z0, glass_z1, -1))
        S.add(MAT['glass'], P.wall_face('y', WING_X + 8.0, yy0, yy1, glass_z0, glass_z1, +1))
        K.rbox([WING_X + 2.0, yy0, F, WING_X + 14.0, yy1, glass_z0], MAT['plaster'], c=0.4)
        K.rbox([WING_X + 2.0, yy0, glass_z1, WING_X + 14.0, yy1, C], MAT['plaster'], c=0.4)
        K.rbox([WING_X + 2.0, yy0, glass_z0 - 2.0, WING_X + 14.0, yy1, glass_z0], MAT['steel2'], c=0.2)
        K.rbox([WING_X + 2.0, yy0, glass_z1, WING_X + 14.0, yy1, glass_z1 + 2.0], MAT['steel2'], c=0.2)
        n = max(1, int((yy1 - yy0) / 60.0))
        for i in range(n + 1):
            yy = yy0 + (yy1 - yy0) * i / n
            K.rbox([WING_X + 3.0, yy - 1.5, F, WING_X + 13.0, yy + 1.5, C], MAT['steel2'], c=0.2)
    for xx0, xx1 in ((x0 + 6.0, x1 - 6.0),):
        S.add(MAT['glass'], P.wall_face('x', OFFICE_Y1 + 8.0, xx0, xx1, glass_z0, glass_z1, -1))
        S.add(MAT['glass'], P.wall_face('x', OFFICE_Y1 + 8.0, xx0, xx1, glass_z0, glass_z1, +1))
        K.rbox([xx0, OFFICE_Y1 + 2.0, F, xx1, OFFICE_Y1 + 14.0, glass_z0], MAT['plaster'], c=0.4)
        K.rbox([xx0, OFFICE_Y1 + 2.0, glass_z1, xx1, OFFICE_Y1 + 14.0, C], MAT['plaster'], c=0.4)
        n = int((xx1 - xx0) / 60.0)
        for i in range(n + 1):
            xx = xx0 + (xx1 - xx0) * i / n
            K.rbox([xx - 1.5, OFFICE_Y1 + 3.0, F, xx + 1.5, OFFICE_Y1 + 13.0, C], MAT['steel2'], c=0.2)
    B.sign(m, text=copy_get('ex_super', 'SHIFT SUPERVISOR'), at=(WING_X - 0.6, 3332.0, F + 106.0), normal=(-1.0, 0.0, 0.0), size=(56.0, 9.0), font='bahnschrift', color=[0.08, 0.08, 0.08], background=[0.9, 0.88, 0.8],
           layer='ex_joinery', id='ex_sign_super')
    # the room: a desk with the lamp, the chair, a telephone, a CRT, two filing cabinets, the roster board and the clock on the east wall, a coat stand, the kettle table
    K.place(m, 'lab_desk_02', 4040.0, 3330.0, yaw=90.0, z=F, id='ex_super_desk', clip=True)
    K.place(m, 'cp_disco_restaurant_chair_lod0', 4040.0, 3374.0, yaw=270.0, z=F, id='ex_super_chair', clip=True)
    phone(4020.0, 3322.0, F + 35.0, 0.0)
    K.place(m, 'zmb_tv_crt_01', 4060.0, 3330.0, yaw=90.0, z=F + 35.0, id='ex_super_crt', layer='ex_dress')
    B.sign(m, text=copy_get('ex_screen_2', 'CORE ABSENT - STILL LIVE').replace(' - ', chr(10)), at=(4060.0, 3330.0 + 12.4, F + 47.0), normal=(0.0, 1.0, 0.0), size=(19.0, 13.0), font='consolas', color=[0.35, 1.0, 0.45],
           background=[0.02, 0.07, 0.03], emissive=1.3, layer='ex_dress', id='ex_screen_super')
    K.place(m, 'hjk_clipboard_wpaper', 4040.0, 3342.0, yaw=20.0, z=F + 35.0, id='ex_super_clip', layer='ex_dress')
    K.place(m, 'com_filecabinetblackclosed', 4180.0, 3230.0, yaw=180.0, z=F, id='ex_super_fc1', clip=True)
    K.place(m, 'com_filecabinetblackclosed', 4180.0, 3260.0, yaw=180.0, z=F, id='ex_super_fc2', clip=True)
    K.rbox([4192.0, 3300.0, F + 56.0, 4198.0, 3410.0, F + 112.0], MAT['wood'], c=0.5)                      # the roster board
    for k in range(7):
        K.rbox([4189.5, 3306.0 + k * 15.0, F + 62.0 + (k % 3) * 14.0, 4192.0, 3316.0 + k * 15.0, F + 72.0 + (k % 3) * 14.0], MAT['cream'], c=0.05)
    B.sign(m, text=copy_get('ex_roster', 'EXCHANGE DUTY ROSTER'), at=(4189.0, 3355.0, F + 120.0), normal=(-1.0, 0.0, 0.0), size=(92.0, 9.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ex_joinery', id='ex_sign_roster')
    K.place(m, 'sign_clock_04', 4100.0, OFFICE_Y1 - 2.0, yaw=270.0, z=F + 130.0, id='ex_super_clock', layer='ex_dress')
    K.rbox([3910.0, 3400.0, F, 3926.0, 3416.0, F + 60.0], MAT['girder'], c=0.5)                           # a coat stand / pigeon-hole stack
    K.rbox([3908.0, 3398.0, F + 60.0, 3928.0, 3418.0, F + 62.0], MAT['girder'], c=0.5)
    K.clip(m, [3908.0, 3398.0, F, 3928.0, 3418.0, F + 62.0], id='ex_super_coat_clip', layer='ex_joinery')
    K.place(m, 'p7_shelf_industrial_gray_48', 4150.0, 3408.0, yaw=90.0, z=F, id='ex_super_shelf', clip=True)


def tape_library(m):
    K.layer(m, 'joinery')
    S = K.soup
    x0, x1, y0, y1 = WING_X + 16.0, X1, OFFICE_Y1 + 16.0, PRINT_Y0
    B.sign(m, text=copy_get('ex_tape_door', 'MAGNETIC TAPE LIBRARY'), at=(WING_X - 0.6, 3622.0, F + 118.0), normal=(-1.0, 0.0, 0.0), size=(100.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ex_joinery', id='ex_sign_tape')
    # two tape units against the east wall, fronts to the west: a cabinet, a window with two reels and the vacuum columns, the lamp panel
    for k, yc in enumerate((3540.0, 3640.0)):
        xf = X1 - 40.0
        K.rbox([xf - 2.0, yc - 24.0, F, X1 - 0.5, yc + 24.0, F + 76.0], MAT['girder'], c=1.0)
        K.rbox([xf - 3.0, yc - 22.0, F + 34.0, xf - 2.0, yc + 22.0, F + 70.0], MAT['black'], c=0.2)     # the upper window
        K.rbox([xf - 3.0, yc - 22.0, F + 2.0, xf - 2.0, yc + 22.0, F + 30.0], MAT['steel'], c=0.2)      # the lower panel
        for dy in (-11.0, 11.0):                                                                           # the reels, a hub and a flange, a rim of tape
            K.soup.add(MAT['alu'], lathe(xf - 3.0, yc + dy, F + 56.0, [(9.6, 0.0), (9.6, -1.4)], sides=20, axis='x'))
            K.soup.add(MAT['brown'] if 'brown' in MAT else MAT['black'], lathe(xf - 4.2, yc + dy, F + 56.0, [(7.6, 0.0), (7.6, -2.0)], sides=20, axis='x'))
            K.soup.add(MAT['brass'], lathe(xf - 6.0, yc + dy, F + 56.0, [(2.2, 0.0), (2.2, -1.0)], sides=10, axis='x'))
        K.rbox([xf - 4.0, yc - 3.0, F + 36.0, xf - 3.0, yc + 3.0, F + 66.0], MAT['steel2'], c=0.1)       # the vacuum column
        for j in range(8):
            S.add(MAT['redp'] if (j + k) % 3 == 0 else MAT['cream'], P.wall_face('y', xf - 2.4, yc - 20.0 + j * 5.0, yc - 17.0 + j * 5.0, F + 14.0, F + 18.0, -1))
        K.clip(m, [xf - 6.0, yc - 24.0, F, X1, yc + 24.0, F + 76.0], id='ex_tape_clip_%d' % k, layer='ex_joinery')
        B.sign(m, text=copy_get('ex_tape_drive', 'ZERO TAPE UNIT 01').replace('01', '0%d' % (k + 1)), at=(xf - 2.6, yc, F + 24.0), normal=(-1.0, 0.0, 0.0), size=(34.0, 6.0), font='bahnschrift',
               color=[0.1, 0.1, 0.1], background=[0.88, 0.78, 0.45], layer='ex_joinery', id='ex_tape_plate_%d' % k)
    # tape shelves along the south and north walls of the room: uprights, five shelves, canisters on edge, labels
    R = NC.rng(55)
    for wall_y, sg, label in ((y0 + 1.0, +1.0, 'S'), (y1 - 1.0, -1.0, 'N')):
        for bx0 in (3960.0, 4050.0):
            bw = 82.0
            ya, yb = sorted((wall_y, wall_y + sg * 14.0))
            for xx in (bx0, bx0 + bw):
                K.rbox([xx - 1.0, ya, F, xx + 1.0, yb, F + 88.0], MAT['girder'], c=0.1)
            for s in range(6):
                zz = F + 4.0 + s * 16.0
                K.rbox([bx0, ya, zz, bx0 + bw, yb, zz + 1.2], MAT['steel'], c=0.1)
                if s == 5:
                    continue
                x = bx0 + 3.0
                while x < bx0 + bw - 8.0:
                    w = R.choice((3.0, 3.0, 4.0, 5.0))
                    h = 12.0 if R.random() < 0.9 else 8.0
                    K.rbox([x, ya + (1.0 if sg > 0 else 3.0), zz + 1.2, x + w, yb - (3.0 if sg > 0 else 1.0), zz + 1.2 + h], MAT['black'] if R.random() < 0.7 else MAT['cream'], c=0.1)
                    x += w + 0.6
            if label == 'S':
                K.clip(m, [bx0 - 1.0, y0, F, bx0 + bw + 1.0, y0 + 16.0, F + 88.0], id=K.nid('ex_tape_shelf_clip'), layer='ex_joinery')
            else:
                K.clip(m, [bx0 - 1.0, y1 - 16.0, F, bx0 + bw + 1.0, y1, F + 88.0], id=K.nid('ex_tape_shelf_clip'), layer='ex_joinery')
    # a table with the cleaning kit and two loose reels in the middle; a dropped canister
    K.rbox([4020.0, 3590.0, F, 4080.0, 3640.0, F + 30.0], MAT['wood'], c=0.8)
    K.clip(m, [4020.0, 3590.0, F, 4080.0, 3640.0, F + 32.0], id='ex_tape_table_clip', layer='ex_joinery')
    K.place(m, 'cp_disco_film_reel_case', 4040.0, 3610.0, yaw=20.0, z=F + 30.0, id='ex_tape_case', layer='ex_dress')
    K.place(m, 'cp_town_tape_recorder', 4060.0, 3620.0, yaw=200.0, z=F + 30.0, id='ex_tape_recorder', layer='ex_dress')


def print_room(m):
    K.layer(m, 'joinery')
    S = K.soup
    x0, x1, y0, y1 = WING_X + 16.0, X1, PRINT_Y0 + 16.0, Y1
    B.sign(m, text=copy_get('ex_print_door', 'DISPATCH PRINT ROOM'), at=(WING_X - 0.6, 3872.0, F + 118.0), normal=(-1.0, 0.0, 0.0), size=(100.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='ex_joinery', id='ex_sign_print')
    B.sign(m, text=copy_get('ex_print_notice', 'DO NOT STOP LINE FEED\nCLEAR FLOOR EVERY SHIFT'), at=(x0 + 0.5, 3890.0, F + 100.0), normal=(1.0, 0.0, 0.0), size=(62.0, 20.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.95, 0.78, 0.1], layer='ex_joinery', id='ex_sign_print_notice')
    # the line printer: a stand of steel with a cabinet (the mechanism behind a tinted cover), the output slot at the bottom, the input stack behind, a yellow Lodestar ID band
    px, py = 4040.0, 3900.0
    K.rbox([px - 40.0, py - 22.0, F, px + 40.0, py + 22.0, F + 30.0], MAT['girder'], c=1.0)
    K.rbox([px - 38.0, py - 20.0, F + 30.0, px + 38.0, py + 20.0, F + 52.0], MAT['steel'], c=1.2)
    K.rbox([px - 34.0, py - 21.0, F + 33.0, px + 34.0, py - 20.0, F + 49.0], MAT['glass'], c=0.1)       # the cover (facing south)
    K.rbox([px - 30.0, py - 18.0, F + 52.0, px + 30.0, py + 18.0, F + 56.0], MAT['black'], c=0.6)
    K.rbox([px - 40.0, py - 22.0, F + 26.0, px + 40.0, py - 21.0, F + 30.0], MAT['yellow'], c=0.1)
    K.rbox([px - 24.0, py + 22.0, F + 36.0, px + 24.0, py + 40.0, F + 76.0], MAT['cream'], c=0.8)       # the fan-fold stack feeding it, from behind
    for k in range(8):
        K.rbox([px - 24.0, py + 22.0, F + 38.0 + k * 5.0, px + 24.0, py + 40.0, F + 38.4 + k * 5.0], MAT['greenbar'], c=0.01)
    # the printed sheet comes out of the front slot and drops in folds to the floor
    for k in range(9):
        zk = F + 28.0 - k * 3.0
        K.rbox([px - 26.0, py - 22.0 - 5.0 - k * 4.0, max(F + 1.0, zk - 0.5), px + 26.0, py - 22.0 - 1.0 - k * 4.0, max(F + 1.6, zk)], MAT['paper'] if k % 2 else MAT['greenbar'], c=0.01)
    K.clip(m, [px - 42.0, py - 24.0, F, px + 42.0, py + 24.0, F + 58.0], id='ex_printer_clip', layer='ex_joinery')
    B.marker(m, 'egg_printer', (px, py - 22.0, F), name='line_printer_slot', yaw=270.0, layer='ex_gameplay', id='ex_marker_egg_printer')       # minute 23:55: the output slot's floor point (the manifest tears off here)
    B.sign(m, text='LINE PRINTER\nZERO / 132 COL', at=(px - 20.0, py - 21.6, F + 22.0), normal=(0.0, -1.0, 0.0), size=(34.0, 8.0), font='bahnschrift', color=[0.1, 0.1, 0.1], background=[0.88, 0.78, 0.45],
           layer='ex_joinery', id='ex_printer_plate')
    # the paper: a height field over the whole room, fan-fold ridges and green-bar stripes, 8 at the walls to 24 deep near the printer (knee-deep at 20), render only
    R = NC.rng(1984 + 5)
    step = 12.0
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)

    def hgt(ix, iy):
        x, y = x0 + ix * step, y0 + iy * step
        d = math.hypot(x - px, (y - py + 24.0) * 1.2)
        base = 7.0 + 17.0 * math.exp(-(d / 110.0) ** 2)
        door = max(0.0, 1.0 - math.hypot(x - x0, (y - 3872.0) * 0.8) / 70.0)                     # the doorway is kept low
        ridge = 2.2 * math.sin(iy * 1.9) + 1.2 * math.sin(ix * 2.3 + iy * 0.7) + R.uniform(-0.8, 0.8)
        return max(1.0, (base + ridge) * (1.0 - 0.45 * door))
    H = [[hgt(i, j) for j in range(ny + 1)] for i in range(nx + 1)]
    mats = (MAT['paper'], MAT['greenbar'])
    bufs = {mats[0]: [], mats[1]: []}
    for i in range(nx):
        for j in range(ny):
            a = (x0 + i * step, y0 + j * step, F + H[i][j])
            b = (x0 + (i + 1) * step, y0 + j * step, F + H[i + 1][j])
            c = (x0 + (i + 1) * step, y0 + (j + 1) * step, F + H[i + 1][j + 1])
            d = (x0 + i * step, y0 + (j + 1) * step, F + H[i][j + 1])
            if (px - 40.0 < a[0] < px + 40.0) and (py - 24.0 < a[1] < py + 24.0):
                continue
            bufs[mats[(j // 2) % 2]] += [[a, b, c], [a, c, d]]
    for mat, tr in bufs.items():
        S.add(mat, tr)
    REPORT['paper_cells'] = nx * ny
    # a box of fresh fan-fold on the door side and a bin of spoiled sheets
    K.place(m, 'p7_box_cardboard_a_closed', 3920.0, 3990.0, yaw=0.0, z=F + 8.0, id='ex_pbox_a', layer='ex_dress') if 'p7_box_cardboard_a_closed' in NC.PARTS else None
    K.place(m, 'p7_box_cardboard_c_closed', 3950.0, 3986.0, yaw=12.0, z=F + 8.0, id='ex_pbox_c', layer='ex_dress') if 'p7_box_cardboard_c_closed' in NC.PARTS else None


# ------------------------------------------------------------------------------------------------ light
def lights(m):
    K.layer(m, 'lights')
    z = 'exchange'
    for k, x in enumerate(AISLE_X):
        for j, y in enumerate((3420.0, 3620.0, 3820.0)):
            if (k + j) % 2 == 0:
                B.fixture(m, 'caged_bar', (x, y, C), 90.0, kelvin=3300, intensity=0.9, radius=1.0, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_bar_%d_%d' % (k, j))
    for k, (x, y) in enumerate(((3100.0, 3300.0), (3180.0, 3560.0), (3120.0, 3790.0), (3240.0, 3860.0))):
        B.fixture(m, 'ceiling_tube', (x, y, C), 0.0, kelvin=3300, intensity=0.9, radius=1.1, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_tube_lobby_%d' % k)
    B.fixture(m, 'ceiling_dome', (4040.0, 3320.0, C), 0.0, kelvin=3000, intensity=1.0, radius=1.1, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_dome_office')
    B.fixture(m, 'desk_lamp', (4050.0, 3330.0, F + 35.0), 0.0, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_lamp_office')
    B.fixture(m, 'ceiling_tube_blue', (4040.0, 3560.0, C), 0.0, intensity=0.9, radius=1.1, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_tube_tape_a')
    B.fixture(m, 'ceiling_tube_blue', (3990.0, 3700.0, C), 90.0, intensity=0.8, radius=1.0, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_tube_tape_b')
    B.fixture(m, 'industrial_strip', (4040.0, 3880.0, C), 0.0, kelvin=3300, intensity=1.0, radius=1.2, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_strip_print')
    B.fixture(m, 'caged_bar', (3885.0, 3500.0, C), 90.0, kelvin=3300, intensity=0.8, radius=1.0, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_bar_pass_a')
    B.fixture(m, 'caged_bar', (3885.0, 3740.0, C), 90.0, kelvin=3300, intensity=0.8, radius=1.0, group='power', bake='baked', zone=z, layer='ex_lights', id='ex_bar_pass_b')
    # emergency (always on): red lamps over the doors and two amber beacons at the aisles' ends
    B.fixture(m, 'emergency_wall', (3222.0, Y0 + 1.0, F + 190.0), 90.0, group='emergency', bake='baked', zone=z, layer='ex_lights', id='ex_em_d16')
    B.fixture(m, 'emergency_wall', (X1 - 1.0, 3800.0, F + 150.0), 180.0, group='emergency', bake='baked', zone=z, layer='ex_lights', id='ex_em_east')
    B.fixture(m, 'beacon_wall', (3740.0, Y0 + 1.0, F + 120.0), 90.0, group='emergency', bake='baked', zone=z, layer='ex_lights', id='ex_beacon_south')
    B.fixture(m, 'beacon_wall', (3420.0, Y1 - 1.0, F + 120.0), 270.0, group='emergency', bake='baked', zone=z, layer='ex_lights', id='ex_beacon_north')
    B.fixture(m, 'wall_led', (HATCH[0] + 70.0, Y1 - 1.0, F + 110.0), 270.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone=z, layer='ex_lights', id='ex_led_hatch')


# ------------------------------------------------------------------------------------------------ gameplay
def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'exchange', [X0, Y0, F - 16.0, X1 + WT, Y1 + WT, C + 14.0], layer='ex_gameplay', id='zone_exchange')
    sp = [('ex_spawn_trench_a', (3425.0, 3612.0, F), 90.0, 'ground'), ('ex_spawn_trench_b', (3695.0, TRENCH_B_Y, F), 270.0, 'ground'), ('ex_spawn_trench_c', (3500.0, 3302.0, F), 90.0, 'ground'),
          ('ex_spawn_riser_s', (3695.0, Y0 + 54.0, F), 90.0, 'wall'), ('ex_spawn_riser_n', (3695.0, Y1 - 54.0, F), 270.0, 'wall'), ('ex_spawn_tape', (X1 - 54.0, 3700.0, F), 180.0, 'wall'),
          ('ex_spawn_print', (4140.0, 3940.0, F), 180.0, 'ground'), ('ex_spawn_lobby', (3100.0, 3700.0, F), 0.0, 'ground'), ('ex_spawn_pass', (3885.0, 3600.0, F), 270.0, 'ground'),
          ('ex_spawn_tray_a', (3515.0, 3720.0, C), 270.0, 'ceiling'), ('ex_spawn_tray_b', (3785.0, 3440.0, C), 270.0, 'ceiling'), ('ex_spawn_north', (3460.0, 3950.0, F), 270.0, 'ground')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='ex_gameplay', id=idn)
    # the tray gaps the ceiling spawners drop from: a dark opening in the ceiling grid with a cable fan
    for tx, ty in ((3515.0, 3720.0), (3785.0, 3440.0)):
        K.rbox([tx - 20.0, ty - 20.0, C - 1.2, tx + 20.0, ty + 20.0, C - 0.2], MAT['black'], c=0.05)
    # the wall spawners' openings: the east wall of the tape room (a ventilation louvre) 
    K.rbox([X1 - 1.4, 3670.0, F + 4.0, X1 - 0.3, 3730.0, F + 50.0], MAT['black'], c=0.3)
    REPORT['spawners'] = [s[0] for s in sp]
    REPORT['doors'] = {'D16': 'east_hall (1250, zones converter_hall/exchange)', 'D17': 'exch_stair (1500, zones staff_stair/exchange)'}


def cameras(m):
    K.layer(m, 'cams')
    cams = [('ex_d16', (3090.0, 3226.0, F + 62.0), 50.0, 3.0), ('ex_lobby', (3250.0, 3270.0, F + 62.0), 118.0, 4.0), ('ex_aisle_a', (3335.0, 3224.0, F + 62.0), 90.0, 2.0),
            ('ex_aisle_d', (3605.0, 3972.0, F + 62.0), 270.0, 2.0), ('ex_cross', (3700.0, 3330.0, F + 62.0), 100.0, 4.0), ('ex_hatch', (3470.0, 3930.0, F + 62.0), 168.0, 5.0),
            ('ex_super', (3896.0, 3336.0, F + 62.0), 5.0, 6.0), ('ex_tape', (3975.0, 3625.0, F + 62.0), 0.0, 4.0), ('ex_print', (3900.0, 3876.0, F + 62.0), 358.0, 8.0),
            ('ex_perk', (3300.0, 3322.0, F + 62.0), 270.0, 6.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    racks(m)
    overhead(m)
    lobby(m)
    south(m)
    office(m)
    tape_library(m)
    print_room(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='ex_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
