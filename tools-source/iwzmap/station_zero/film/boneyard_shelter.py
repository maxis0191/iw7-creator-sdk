r"""boneyard_shelter: Shelter 7 (bible zone 5), the 1961 civil-defence fallout shelter the authority forgot (worker S-Y, 1 Dec 2026; BONEYARD.md).

    called by station_doc.build:  boneyard_shelter.build(m)

Box x -3800..-3000, y 3700..4700, floor -96, ceiling +120. West of the Underpass Arcade: the Arcade's west wall (x -3000..-2984) holds the blast door (opening y 3852..3948, z 0..112,
the leaf wound up into the wall's head by arcade_shell.west_end; D7 is the stock priced door in the opening); a stair of 12 steps (rise 8, run 16, 128 wide) goes down west from the
sill to the floor at x -3192. Plan: the lobby at the south (wheel on the south wall, the supply locker and the radio table on the west), two rows of steel bunks along y (x -3560 and
-3240, 8 a row), cracker tins stacked to the ceiling and ration crates in the north-west, a hand-cranked ventilator on the north wall, water drums in the north-east, the escape hatch
(NW corner), the instruction posters on the west wall (Vayle page 2 among them), the heavy shotgun on the west wall. Coordinates: yaw 0 = +x, 90 = +y.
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

K = NC.Kit('sh', None)
REPORT = K.report
LAYERS = ('sh_shell', 'sh_joinery', 'sh_dress', 'sh_lights', 'sh_gameplay', 'sh_cams')

F, CS = -96.0, 120.0
X0, X1, Y0, Y1 = -3800.0, -3000.0, 3700.0, 4700.0
WT = 16.0
DOOR = (3836.0, 3964.0, 0.0, 112.0)             # the Arcade wall's opening: y range, z range
STAIR_X0 = -3200.0                              # the foot of the stair (floor level); it climbs east to the sill at x -3000
ROW_X = (-3560.0, -3240.0)
BUNK_Y = [4010.0 + 84.0 * k for k in range(8)]
CAGE_I, CAGE_R = 3.42, 0.8                      # LP tunables: the caged bars (catalogue 0.405 / 154 x these)
BULK_I, BULK_R = 1.0, 1.0
KEY_I, KEY_R = 2.5, 2.0
RED_I = 0.5
POSTER_BG = 0.72                                # the posters' paper, as a share of the printed yellow (yellowed and flat, no burn)
PAPER = [round(c * POSTER_BG, 3) for c in (0.93, 0.85, 0.6)]
PAPER_V = [round(c * POSTER_BG, 3) for c in (0.9, 0.82, 0.58)]
PAINT = MAT['paint_c']
GREEN = MAT['green']


def shell(m):
    K.layer(m, 'shell')
    B.floor(m, [X0, Y0, X1, Y1], F, MAT['lino'], id='sh_floor')
    B.ceiling(m, [X0, Y0, X1, Y1], CS, MAT['conc_l'], id='sh_ceiling')
    top = CS + 8.0
    B.wall(m, [X0 - WT, Y0 - WT, F - 16.0, X1 + WT, Y0, top], MAT['paint_c'], axis='x', mode='collision', id='sh_wall_s')
    B.wall(m, [X0 - WT, Y1, F - 16.0, X1 + WT, Y1 + WT, top], MAT['paint_c'], axis='x', mode='collision', id='sh_wall_n')
    B.wall(m, [X0 - WT, Y0, F - 16.0, X0, Y1, top], MAT['paint_c'], axis='y', mode='collision', id='sh_wall_w')
    # east: the Arcade's own wall holds y 3752..4300 and the needle-drop fill the rest above the Arcade's floor; ours closes the shelter below and beside it
    B.wall(m, [X1, Y0, F - 16.0, X1 + WT, Y1, top], MAT['paint_c'], axis='y', openings=[(DOOR[0], DOOR[1], 0.0, DOOR[3])], mode='collision', id='sh_wall_e')
    B.floor(m, [X1 - 8.0, 3840.0, X1 + WT, 3968.0], 0.0, MAT['concrete_d'], id='sh_floor_door')      # the stair (12 x 16 from the lattice line -3200) ends 8 short of the wall: the patch closes it
    # the stair down from the sill: 12 treads
    # the stair: the stock stair again (I1, 2 Dec 2026: Studio's stair side walls are nav solids since 02:20, so the LINK_BLOCKED links that made this a step-box stair are gone; the box stair
    # was the open "shelter up the stair to the Arcade 0 of 2" of by_walk): 12 steps, rise 8, run 16, 128 wide, climbing east from the lattice line -3200 to the sill at -3008 (floor 0)
    B.stair(m, (STAIR_X0, 3904.0, F), 0.0, 12, 8.0, 16.0, MAT['concrete_d'], width=128.0, name='sh_stair', layer='sh_shell', id='sh_stair')
    # wall faces: pale green to 84, cream above, the two end walls and the long walls; a dark skirting, a stencilled stripe at 84
    dado = F + 84.0
    for axis, plane, a0, a1, fc, ops in (('x', Y0 + 0.5, X0, X1, +1, []), ('x', Y1 - 0.5, X0, X1, -1, []), ('y', X0 + 0.5, Y0, Y1, +1, []), ('y', X1 - 0.5, Y0, Y1, -1, [(DOOR[0], DOOR[1], 0.0, DOOR[3])])):
        K.soup.add(GREEN, P.wall_face(axis, plane, a0, a1, F, dado, fc, openings=ops))
        K.soup.add(PAINT, P.wall_face(axis, plane, a0, a1, dado + 4.0, CS, fc, openings=ops))
    for (a, b) in (((X0, Y0), (X1, Y0)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)), ((X1, Y0), (X1, Y1))):
        K.soup.add(MAT['dark'], P.strip(a, b, [(0.3, 0.0), (1.6, 0.0), (1.6, 6.0), (0.3, 6.0)]))
        K.soup.add(MAT['black'], P.strip(a, b, [(0.3, dado), (0.9, dado), (0.9, dado + 4.0), (0.3, dado + 4.0)]))
    # ceiling ribs every 100 along y (beams 6 wide, 6 deep) and two along x
    for y in [Y0 + 50.0 + 100.0 * k for k in range(10)]:
        K.rbox([X0, y - 3.0, CS - 6.0, X1, y + 3.0, CS], MAT['conc'], c=0.6)
    for x in (-3600.0, -3400.0, -3200.0):
        K.rbox([x - 4.0, Y0, CS - 8.0, x + 4.0, Y1, CS - 6.0], MAT['conc'], c=0.6)
    # the blast door's reveal on our side: a steel frame on the east wall (the sill is the Arcade's)
    for yy in (DOOR[0] - 8.0, DOOR[1]):
        K.rbox([X1 - 2.0, yy, 0.0, X1 + 1.0, yy + 8.0, DOOR[3] + 10.0], MAT['steel_d'], c=0.6)
    K.rbox([X1 - 2.0, DOOR[0] - 8.0, DOOR[3], X1 + 1.0, DOOR[1] + 8.0, DOOR[3] + 10.0], MAT['steel_d'], c=0.6)
    REPORT['shell'] = 'box %s, ceiling %s, 12 steps' % ([X0, Y0, X1, Y1], CS)


def hatch_and_vent(m):
    K.layer(m, 'joinery')
    # the hand-cranked ventilator on the north wall: a drum housing, a flywheel with a crank, a duct up through the ceiling
    vx, vy = -3400.0, Y1 - 24.0
    K.rbox([vx - 20.0, vy - 14.0, F, vx + 20.0, vy + 14.0, F + 4.0], MAT['steel_d'], c=0.6)
    K.soup.add(MAT['steel'], lathe(vx, vy, F + 30.0, [(22.0, -10.0), (24.0, -8.0), (24.0, 8.0), (22.0, 10.0)], sides=20, axis='y'))
    K.soup.add(MAT['rusted'], lathe(vx, vy - 12.0, F + 30.0, [(14.0, 0.0), (14.0, -3.0)], sides=16, axis='y'))
    K.soup.add(MAT['steel_d'], lathe(vx, vy - 17.0, F + 30.0, [(3.0, 0.0), (3.0, -8.0)], sides=10, axis='y'))
    # the crank: an arm and a handle
    K.rbox([vx - 1.2, vy - 30.0, F + 30.0, vx + 1.2, vy - 22.0, F + 52.0], MAT['steel_d'], c=0.3)
    K.rbox([vx - 1.6, vy - 40.0, F + 49.5, vx + 1.6, vy - 28.0, F + 52.5], MAT['wood'], c=0.3)
    for dx in (-22.0, 22.0):
        K.rbox([vx + dx - 1.5, vy - 14.0, F + 4.0, vx + dx + 1.5, vy + 14.0, F + 30.0], MAT['steel_d'], c=0.4)
    # the duct: a round pipe up from the housing's top into the ceiling
    K.soup.add(MAT['steel'], lathe(vx, vy + 4.0, F + 54.0, [(9.0, 0.0), (9.0, CS - (F + 54.0))], sides=14, axis='z'))
    K.soup.add(MAT['steel_d'], lathe(vx, vy + 4.0, CS - 8.0, [(12.0, 0.0), (12.0, 3.0)], sides=14, axis='z'))
    K.clip(m, [vx - 26.0, vy - 42.0, F, vx + 26.0, vy + 16.0, F + 56.0], id='sh_vent_clip', layer='sh_joinery')
    B.sign(m, text=copy_get('sh_vent', 'CRANK 40 TURNS A MINUTE - ONE MAN PER HOUR'), at=(vx, Y1 - 0.4, F + 70.0), normal=(0.0, -1.0, 0.0), size=(96.0, 24.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.9, 0.7], layer='sh_joinery', id='sh_sign_vent')
    # the escape hatch in the north-west corner: a steel ladder to a round hatch in the ceiling (closed, wheel on it)
    hx, hy = -3760.0, Y1 - 40.0
    for dx in (-8.0, 8.0):
        K.rbox([hx + dx - 0.8, hy - 0.8, F, hx + dx + 0.8, hy + 0.8, CS - 6.0], MAT['steel_d'], c=0.2)
    for k in range(9):
        K.rbox([hx - 8.0, hy - 0.6, F + 10.0 + k * 11.0, hx + 8.0, hy + 0.6, F + 11.6 + k * 11.0], MAT['steel_d'], c=0.2)
    K.soup.add(MAT['steel'], lathe(hx, hy, CS - 2.0, [(15.0, 0.0), (15.0, 2.0)], sides=18, axis='z'))
    K.soup.add(MAT['steel_d'], lathe(hx, hy, CS - 3.0, [(17.0, 0.0), (17.0, 1.2)], sides=18, axis='z'))
    W_ = C.W
    W_.ring_flat(K.soup, hx, hy, CS - 4.2, 6.0, 8.0, 1.2, MAT['redp'])
    K.clip(m, [hx - 10.0, hy - 3.0, F, hx + 10.0, hy + 3.0, F + 40.0], id='sh_ladder_clip', layer='sh_joinery')
    B.sign(m, text=copy_get('sh_hatch', 'EMERGENCY ESCAPE - TO THE STREET'), at=(hx + 14.0, Y1 - 0.4, F + 110.0), normal=(0.0, -1.0, 0.0), size=(60.0, 8.0), font='bahnschrift', color=[0.95, 0.95, 0.9],
           background=[0.1, 0.45, 0.2], layer='sh_joinery', id='sh_sign_hatch')


def bunks(m):
    """two rows of steel bunks along y: eight a row, the first and last of each row the stock bunk bed, the rest authored (the stock model is one bed)"""
    K.layer(m, 'joinery')
    n = 0
    for rx in ROW_X:
        for k, y in enumerate(BUNK_Y):
            if k == 3:                                   # the gap in each row: the side aisles join the middle one (the east aisle was a pocket the stair and the drums closed)
                continue
            if (k, rx) in ((0, ROW_X[0]), (7, ROW_X[1])):
                K.place(m, 'cp_rave_bunk_bed_01', rx, y, yaw=90.0, z=F, id='sh_stock_bunk_%d_%d' % (int(rx), k), clip=True)
            else:
                C.steel_bunk(K, m, rx, y, F, along='y')
            n += 1
    REPORT['bunks'] = n


def stores(m):
    """cracker tins stacked to the ceiling and ration crates in the north-west, water drums in the north-east, cartons along the east wall"""
    K.layer(m, 'dress')
    R = NC.rng(1961)
    # four tin towers on the north wall west of the hatch's neighbour: 12 wide, 8 deep, 6 high per tin, 34 layers = 204
    for k, x0 in enumerate((-3730.0, -3640.0, -3550.0, -3500.0)):
        nz = 31 if k < 3 else 14
        C.tin_stack(K, x0, Y1 - 18.0 - (0 if k < 3 else 10.0), 3 if k < 3 else 2, 2, nz, mat='tin', w=12.0, d=8.0, h=6.0, z=F, jitter=R)
        K.clip(m, [x0, Y1 - 36.0, F, x0 + (36.0 if k < 3 else 24.0), Y1, F + 6.0 * nz], id='sh_tins_clip_%d' % k, layer='sh_joinery')
    # ration crates: stock ammo crates and cardboard cartons stacked two high west of the ventilator
    for k, (mdl, x, y, z, yw) in enumerate((('ammo_crate_01_dust', -3600.0, Y1 - 52.0, F, 0.0), ('ammo_crate_01_dust', -3566.0, Y1 - 52.0, F, 4.0), ('ammo_crate_01_dust', -3600.0, Y1 - 52.0, F + 30.0, 2.0),
                                            ('com_cardboardbox02', -3500.0, Y1 - 50.0, F, 0.0), ('com_cardboardbox02', -3500.0, Y1 - 50.0, F + 26.0, 8.0), ('p7_box_cardboard_a_closed', -3470.0, Y1 - 52.0, F, 0.0),
                                            ('p7_crate_wood_01_short', -3200.0, Y1 - 60.0, F, 20.0), ('ch_crate64x64', -3260.0, Y1 - 52.0, F, 0.0), ('p7_crate_wood_01_short', -3200.0, Y1 - 60.0, F + 31.0, 70.0))):
        K.place(m, mdl, x, y, yaw=yw, z=z, id='sh_ration_%d' % k, clip=(z == F) or None)
    # water drums in the north-east, painted blue, with taps (authored), a cup on a hook
    for k, (x, y) in enumerate(((-3040.0, Y1 - 30.0), (-3070.0, Y1 - 58.0), (-3100.0, Y1 - 28.0), (-3040.0, Y1 - 86.0), (-3130.0, Y1 - 52.0))):
        C.drum(K, x, y, F, 'bluep', rim='steel_d', h=34.0, r=11.0)
        K.rbox([x - 2.0, y - 14.0, F + 6.0, x + 2.0, y - 10.0, F + 9.0], MAT['brass'], c=0.3)
        K.clip(m, [x - 12.0, y - 12.0, F, x + 12.0, y + 12.0, F + 34.0], id=K.nid('sh_drum_clip'), layer='sh_joinery')
    B.sign(m, text=copy_get('sh_water', 'DRINKING WATER - 2 GALLONS A PERSON A DAY'), at=(-3080.0, Y1 - 0.4, F + 60.0), normal=(0.0, -1.0, 0.0), size=(80.0, 9.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.8, 0.9, 0.95], layer='sh_joinery', id='sh_sign_water')
    # the east wall: cartons on the floor, a tin trunk, a half-eaten meal on a crate (the canteen's last shift)
    for k, (mdl, x, y, yw) in enumerate((('p7_box_cardboard_d_closed', -3030.0, 4190.0, 90.0), ('p7_box_cardboard_d_open01', -3028.0, 4230.0, 80.0), ('com_cardboardbox02', -3034.0, 4290.0, 100.0),
                                         ('crate_wood_closed_iw6', -3030.0, 4440.0, 90.0), ('p7_crate_wood_01_short', -3030.0, 4480.0, 100.0), ('p7_food_sack_potato_01', -3030.0, 4400.0, 70.0))):
        K.place(m, mdl, x, y, yaw=yw, z=F, id='sh_east_%d' % k, clip=True if mdl not in ('crate_wood_closed_iw6', 'p7_box_cardboard_d_open01') else None, layer='sh_dress')
    K.rbox([-3040.0, 4350.0, F, -3010.0, 4380.0, F + 22.0], MAT['planks_d'], c=0.8)
    K.clip(m, [-3040.0, 4350.0, F, -3010.0, 4380.0, F + 22.0], id='sh_meal_table_clip', layer='sh_joinery')
    for k, (mdl, dx, dy, dz) in enumerate((('decor_prop_empty_bowl', 8.0, 8.0, 22.0), ('p7_cup_coffee_mug', 22.0, 20.0, 22.0), ('p7_glassware_wine_01', 10.0, 24.0, 22.0), ('food_trash_can_soda_01', 24.0, 6.0, 22.0))):
        K.place(m, mdl, -3040.0 + dx, 4350.0 + dy, z=F + dz, yaw=k * 70.0, id='sh_meal_%d' % k, layer='sh_dress')


def lobby(m):
    """the lobby at the south: the supply locker (steel, hazard plate) and the radio table on the west wall, the wheel on the south wall, a hand lamp on the table"""
    K.layer(m, 'joinery')
    # the supply locker: a double steel locker with a hazard band and an ammunition roundel (stand-in for the lethal-refill hook; no script)
    lx, ly = -3790.0, 3930.0
    K.rbox([lx - 4.0, ly - 24.0, F, lx + 12.0, ly + 24.0, F + 76.0], MAT['steel'], c=0.8)
    K.rbox([lx + 11.6, ly - 22.0, F + 4.0, lx + 12.6, ly - 1.0, F + 72.0], MAT['steel_d'], c=0.4)
    K.rbox([lx + 11.6, ly + 1.0, F + 4.0, lx + 12.6, ly + 22.0, F + 72.0], MAT['steel_d'], c=0.4)
    K.rbox([lx + 11.4, ly - 24.0, F + 56.0, lx + 13.0, ly + 24.0, F + 61.0], MAT['hazard'], c=0.3)
    K.clip(m, [lx - 4.0, ly - 24.0, F, lx + 14.0, ly + 24.0, F + 76.0], id='sh_locker_clip', layer='sh_joinery')
    B.sign(m, text=copy_get('sh_locker', 'SUPPLY LOCKER - ONE ISSUE A PERSON'), at=(lx + 13.4, ly, F + 66.0), normal=(1.0, 0.0, 0.0), size=(46.0, 6.0), font='bahnschrift', color=[0.05, 0.05, 0.05],
           background=[0.95, 0.78, 0.1], layer='sh_joinery', id='sh_sign_locker')
    B.marker(m, 'supply_locker', (lx + 20.0, ly, F + 32.0), name='shelter7_locker', yaw=0.0, layer='sh_joinery', id='sh_marker_locker')
    # the radio table: a steel table, a communications set (box, dial, speaker, aerial), a stool and the hand lamp
    tx, ty = -3770.0, 3770.0
    K.rbox([tx - 20.0, ty - 30.0, F + 28.0, tx + 20.0, ty + 30.0, F + 31.0], MAT['steel'], c=0.6)
    for dx in (-17.0, 17.0):
        for dy in (-27.0, 27.0):
            K.rbox([tx + dx - 1.5, ty + dy - 1.5, F, tx + dx + 1.5, ty + dy + 1.5, F + 28.0], MAT['steel_d'], c=0.3)
    K.clip(m, [tx - 21.0, ty - 31.0, F, tx + 21.0, ty + 31.0, F + 31.0], id='sh_radio_table_clip', layer='sh_joinery')
    K.rbox([tx - 12.0, ty - 22.0, F + 31.0, tx + 12.0, ty + 2.0, F + 44.0], MAT['steel_d'], c=1.0)
    K.soup.add(MAT['white'], lathe(tx + 11.2, ty - 14.0, F + 38.0, [(4.0, 0.0), (4.0, 0.6)], sides=14, axis='x'))
    K.soup.add(MAT['steel'], lathe(tx + 11.2, ty - 4.0, F + 38.0, [(3.0, 0.0), (3.0, 0.5)], sides=12, axis='x'))
    K.rbox([tx - 0.6, ty - 18.0, F + 44.0, tx + 0.6, ty - 17.0, F + 78.0], MAT['alu'], c=0.1)
    K.place(m, 'lag_portable_radio', tx - 4.0, ty + 18.0, z=F + 31.0, yaw=90.0, id='sh_radio_small', layer='sh_dress')
    K.place(m, 'p7_cai_chair_wood', tx + 36.0, ty, yaw=180.0, z=F, id='sh_radio_chair', layer='sh_dress')
    # the warden's ledger is the egg's scripted log (modules/egg.gsc, minute 23:56: a script model on the desk top, an open page after the signing, the drawer and the core card): no baked ledger here
    B.marker(m, 'egg_log', (tx, ty, F), name='warden_log', yaw=0.0, layer='sh_gameplay', id='sh_marker_egg_log')
    K.place(m, 'characters_accessories_pencil', tx + 2.0, ty - 4.0, yaw=20.0, z=F + 31.0, id='sh_pencil', layer='sh_dress')
    B.sign(m, text=copy_get('sh_radio', 'CD NET - STANDBY - 640 AND 1240'), at=(tx + 12.4, ty - 8.0, F + 50.0), normal=(1.0, 0.0, 0.0), size=(30.0, 5.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.8, 0.9, 0.8], layer='sh_joinery', id='sh_sign_radio')


def wrap(t, n=9):
    """the same words in short lines (a 30 unit notice cannot carry a 20 character line: Studio's SIGN_TEXT_TOO_LONG)"""
    out, line = [], ''
    for w in t.split():
        if line and len(line) + 1 + len(w) > n:
            out.append(line)
            line = w
        else:
            line = (line + ' ' + w).strip()
    return chr(10).join(out + [line])


def posters(m):
    """LP-shelter7 draft 3: the civil-defence notices at their real size (about 30 x 40 units, a sheet of 60 x 90 cm scaled to the room), a few, hung crooked on the west wall (x -3800), the found-text
    notice on the east wall, one torn (its top half gone, only the last line left), the one that quotes Vayle (page 2) beside the heavy shotgun"""
    K.layer(m, 'joinery')
    ink = [0.18, 0.14, 0.05]
    for nm, d, y, z, sz, rot in (('sh_poster_a', 'ON THE SIREN - SEAL THE BLAST DOOR', 3990.0, 110.0, (30.0, 40.0), 2.0), ('sh_poster_b', 'DO NOT OPEN THE DOOR FOR ANY KNOCKING', 4152.0, 112.0, (30.0, 40.0), -3.0),
                                 ('sh_poster_c', 'FALLOUT DUST KILLS - LEAVE COATS OUTSIDE', 3762.0, 128.0, (28.0, 38.0), 1.5), ('sh_poster_d', 'KEEP SILENCE IN THE BUNKS', 4578.0, 108.0, (30.0, 40.0), -1.5)):
        B.sign(m, text=wrap(copy_get(nm, d)), at=(X0 + 0.5, y, F + z), normal=(1.0, 0.0, 0.0), size=sz, rot=rot, font='bahnschrift', color=ink, background=PAPER, layer='sh_joinery', id=nm)
    # the found text, on the east wall where the bunks look at it
    B.sign(m, text=wrap(copy_get('sh_poster_e', 'REMAIN SHELTERED UNTIL WARDEN LOGS ALL CLEAR')), at=(X1 - 0.5, 4060.0, F + 120.0), normal=(-1.0, 0.0, 0.0), size=(34.0, 46.0), rot=-2.0, font='bahnschrift', color=ink,
           background=PAPER, layer='sh_joinery', id='sh_poster_e')
    # the torn one: the last line of a notice, the top half gone
    B.sign(m, text=wrap('REMAIN BELOW 14 DAYS', 8), at=(X1 - 0.5, 4240.0, F + 112.0), normal=(-1.0, 0.0, 0.0), size=(26.0, 14.0), rot=9.0, font='bahnschrift', color=ink, background=PAPER, layer='sh_joinery', id='sh_poster_f')
    B.sign(m, text=wrap(copy_get('sh_vayle', 'PLANNERS NOTE - THE TUNNEL WAS FOUND IN 1893 - J. VAYLE'), 14), at=(X0 + 0.5, 4350.0, F + 110.0), normal=(1.0, 0.0, 0.0), size=(40.0, 30.0), rot=-1.0, font='georgia',
           color=[0.18, 0.1, 0.05], background=PAPER_V, layer='sh_joinery', id='sh_poster_vayle')
    import vayle_pages as VP
    REPORT['vayle_page_2'] = VP.place(m, 2, 'sh_joinery', B)           # the leaf the 1961 poster quotes, pinned beside it; its read point is the marker vayle_page_2
    K.place(m, 'zmb_male_female_signs_01_rusty_male_lod0', X0 + 2.0, 3830.0, yaw=0.0, z=F + 120.0, id='sh_sign_man', layer='sh_dress')
    # the capacity plate over the door: SHELTER 7, 60 persons
    B.sign(m, text=copy_get('sh_door', 'SHELTER 7 - CIVIL DEFENCE - 60 PERSONS'), at=(X1 - 0.5, 3900.0, F + 190.0), normal=(-1.0, 0.0, 0.0), size=(92.0, 12.0), font='bahnschrift', color=[0.05, 0.05, 0.05],
           background=[0.95, 0.78, 0.1], layer='sh_joinery', id='sh_sign_door')


def dressing(m):
    K.layer(m, 'dress')
    R = NC.rng(1962)
    # the canteen: a table with a half-eaten meal near the stair foot, two chairs pushed back, a kettle; cutlery as small boxes
    tx, ty = -3300.0, 3780.0
    K.rbox([tx - 36.0, ty - 22.0, F + 28.0, tx + 36.0, ty + 22.0, F + 31.0], MAT['planks_d'], c=0.6)
    for dx in (-32.0, 32.0):
        for dy in (-18.0, 18.0):
            K.rbox([tx + dx - 1.5, ty + dy - 1.5, F, tx + dx + 1.5, ty + dy + 1.5, F + 28.0], MAT['steel_d'], c=0.3)
    K.clip(m, [tx - 37.0, ty - 23.0, F, tx + 37.0, ty + 23.0, F + 31.0], id='sh_canteen_clip', layer='sh_joinery')
    for k, (mdl, dx, dy, dz, yw) in enumerate((('decor_prop_empty_bowl', -14.0, 4.0, 31.0, 0.0), ('decor_prop_empty_bowl', 14.0, -6.0, 31.0, 90.0), ('p7_cup_coffee_mug', 0.0, 10.0, 31.0, 30.0),
                                               ('rp_trash_plate_03', -2.0, -8.0, 31.0, 0.0), ('p7_glassware_wine_01', 24.0, 8.0, 31.0, 0.0), ('metal_serving_tray_01', -26.0, -8.0, 31.0, 0.0), ('misc_ashtray', 8.0, 0.0, 31.0, 0.0))):
        K.place(m, mdl, tx + dx, ty + dy, z=F + dz, yaw=yw, id='sh_canteen_%d' % k, layer='sh_dress')
    K.place(m, 'cp_disco_restaurant_chair_lod0', tx - 28.0, ty + 40.0, yaw=250.0, z=F, id='sh_canteen_chair_a', clip=True)
    K.place(m, 'cp_disco_restaurant_chair_lod0', tx + 30.0, ty - 38.0, yaw=60.0, z=F, id='sh_canteen_chair_b', clip=True)
    K.place(m, 'p7_cai_chair_wood', tx + 6.0, ty + 36.0, yaw=270.0, z=F, id='sh_canteen_chair_c', clip=True)
    # a cable drum (the Live Rail part's place: a drum on its side by the north wall's west end) and a toolbox, a first-aid cabinet on the south wall
    K.place(m, 'cable_spool_pmars_01', -3330.0, Y1 - 60.0, yaw=0.0, z=F, id='sh_cable_drum', clip=True)
    K.place(m, 'tool_cabinet_02_iw6', -3180.0, Y0 + 20.0, yaw=90.0, z=F, id='sh_tool_cabinet', clip=True)
    K.place(m, 'dns_locker_set_01', -3600.0, Y0 + 14.0, yaw=90.0, z=F, id='sh_lockers', clip=True)
    # card item 3: the black file cabinet by the stair (the ramp), stencilled on the wall over it; the cleaners' shift slips are in it
    K.place(m, 'com_filecabinetblackclosed', -3090.0, Y0 + 14.0, yaw=90.0, z=F, id='sh_filing', clip=True)
    B.decal(m, text='SHELTER 7 - 1961', font='bahnschrift', color=[0.04, 0.04, 0.04], at=(-3090.0, Y0 + 0.5, F + 66.0), normal=(0.0, 1.0, 0.0), size=(70.0, 9.0), layer='sh_dress', id='sh_stencil_filing')
    # card item 1: one lower bunk unmade, the 1985 cleaners' last shift (a tangled jumpsuit for the blanket, a pillow of shirts)
    K.place(m, 'clothing_jumpsuit_ground_tangled_dirty', ROW_X[0], BUNK_Y[1] + 6.0, yaw=20.0, z=F + 23.0, id='sh_unmade_blanket', layer='sh_dress')
    K.place(m, 'p7_debris_clothing_tshirts_01_dirty', ROW_X[0], BUNK_Y[1] - 26.0, yaw=90.0, z=F + 23.0, id='sh_unmade_pillow', layer='sh_dress')
    K.place(m, 'clk_fire_extinguisher_lrg_scaled', -3300.0, Y0 + 2.0, yaw=90.0, z=F + 40.0, id='sh_extinguisher', layer='sh_dress')
    for k, (x, y) in enumerate(((-3500.0, 3780.0), (-3400.0, 3790.0), (-3640.0, 3800.0))):
        K.place(m, 'misc_duffelbag_0%d' % (1 + k % 2), x, y, yaw=R.uniform(0, 360), z=F, id='sh_duffel_%d' % k, clip=True)
    # litter and the dust: a seeded scatter of paper and small clutter in the aisles (clear of spawners, the stair mouth and the wheel)
    pool = ['com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'office_paper_piece01_iw6', 'afr_paper_memo_static', 'newspaper_single_fn_01', 'com_trashbag2_green', 'food_trash_can_soda_01',
            'p7_debris_clothing_tshirts_01_dirty', 'p7_debris_clothing_pants_02', 'misc_duffelbag_02', 'com_cardboardbox02', 'hjk_clipboard_wpaper']
    n = 0
    for _ in range(200):
        x, y = R.uniform(X0 + 24.0, X1 - 24.0), R.uniform(Y0 + 24.0, Y1 - 24.0)
        if -3600.0 < x < -3200.0 and R.random() < 0.7:
            continue
        if any(a <= x <= c and b <= y <= d for a, b, c, d in ((-3200.0, 3820.0, -2990.0, 3980.0), (-3830.0, 3700.0, -3700.0, 3740.0), (-3450.0, 3700.0, -3350.0, 3760.0))):
            continue
        K.place(m, R.choice(pool), x, y, yaw=R.uniform(0, 360), z=F + 0.1, id=K.nid('sh_litter'), layer='sh_dress')
        n += 1
        if n >= 60:
            break
    REPORT['litter'] = n
    # pipes and cable along the ceiling: two iron runs and a conduit
    C.W.pipe_h(K, 'y', -3680.0, Y0 + 20.0, Y1 - 40.0, CS - 14.0, 3.0, mat='steel', collars=True)
    C.W.pipe_h(K, 'y', -3120.0, Y0 + 20.0, Y1 - 40.0, CS - 16.0, 2.5, mat='rust', collars=True)
    K.rbox([-3500.0, Y0 + 20.0, CS - 11.0, -3498.0, Y1 - 20.0, CS - 9.0], MAT['black'], c=0.2)
    # the wheel's stand-off: a faded chalk circle round the wheel position on the lobby floor
    C.W.ring_flat(K.soup, -3400.0, 3742.0, F + 0.3, 56.0, 58.0, 0.5, MAT['hazard'])


def decals(m):
    K.layer(m, 'dress')
    R = NC.rng(1963)
    for k in range(18):
        x, y = R.uniform(X0 + 40.0, X1 - 40.0), R.uniform(Y0 + 40.0, Y1 - 40.0)
        s_ = R.uniform(60.0, 120.0)
        B.decal(m, material=('w/dirt_water_stain_01', 'w/asphalt_flooring_stain_01', 'w/sov_scuff_marks_01')[k % 3], at=(x, y, F), normal=(0, 0, 1), size=(s_, s_ * 0.7), rot=R.uniform(0, 360), layer='sh_dress', id='sh_dec_%d' % k)
    for k, (x, z) in enumerate(((-3300.0, CS - 1.0),)):
        B.decal(m, material='w/dirt_water_stain_01', at=(x, 4200.0, z), normal=(0, 0, -1), size=(160.0, 160.0), layer='sh_dress', id='sh_dec_ceil_%d' % k)
    for k, y in enumerate((3800.0, 4150.0, 4500.0)):
        B.decal(m, material='w/dirt_water_stain_01', at=(X1 - 0.5, y, F + 120.0), normal=(-1, 0, 0), size=(80.0, 110.0), layer='sh_dress', id='sh_dec_wall_%d' % k)


def lights(m):
    """LP-shelter7 (3 Dec 2026): a 1961 civil-defence bunker woken by 1985 cleaners. The shelter has its own emergency circuit (hand-cranked set, no station power): caged ceiling bars,
    cold white, baked only (group emergency, no engine row: nothing here moves or switches), some of them dead (the cleaners' bulbs never replaced); the warden's desk lamp is the one
    warm key (stock vintage desk lamp on the radio table, bounce mode with a shadow); the red emergency lamp over the blast door; a caged bulkhead in the stair pocket."""
    K.layer(m, 'lights')
    # caged ceiling bars (underside of the x ribs at CS - 8): lit ones along the middle aisle and the side aisles, dead ones between
    lit = [(-3400.0, 3880.0), (-3400.0, 4340.0), (-3700.0, 4040.0), (-3100.0, 4200.0), (-3700.0, 4440.0), (-3100.0, 4600.0)]
    for k, (x, y) in enumerate(lit):
        B.fixture(m, 'industrial_strip', (x, y, CS - 8.0), 90.0, kelvin=3400, intensity=CAGE_I, radius=CAGE_R, group='emergency', bake='bounce', zone='shelter7', layer='sh_lights', id='sh_cage_%d' % k)
    for k in range(len(lit)):
        m.update('sh_cage_%d_l1' % k, inner=12.0, outer=34.0, shadows=True)
    for k, (mdl, x, y, dz) in enumerate((('me_lightfluohang_damaged', -3400.0, 4120.0, 0.0), ('me_lightfluohang', -3400.0, 4580.0, -13.22), ('me_lightfluohang_damaged', -3700.0, 4240.0, 0.0), ('me_lightfluohang', -3100.0, 4000.0, -13.22))):
        K.place(m, mdl, x, y, yaw=0.0, z=CS - 8.0 + dz, id='sh_dead_cage_%d' % k, layer='sh_lights')
    # dead bulkheads on the long walls (the off model of the lamp), one lit caged bulkhead in the stair pocket over the tool cabinet
    for k, (x, y, fc) in enumerate(((X0, 4290.0, 0.0), (X0, 4470.0, 0.0), (X1, 4380.0, 180.0), (-3640.0, Y1, 270.0))):
        B.prop(m, 'cs_cargoship_wall_light_off', (x, y, F + 150.0), yaw=fc + 90.0, layer='sh_lights', id='sh_dead_bulkhead_%d' % k)
    B.fixture(m, 'bulkhead', (-3130.0, Y0, F + 150.0), 90.0, kelvin=3400, intensity=BULK_I, radius=BULK_R, group='emergency', bake='baked', zone='shelter7', layer='sh_lights', id='sh_bulkhead_pocket')
    # the warden's desk lamp: the warm key. Bounce mode: the engine draws its pool and shadows (the radio, the chair, the locker), the lightmap keeps the bounce
    B.fixture(m, 'desk_lamp', (-3752.0, 3796.0, F + 31.0), 0.0, kelvin=2500, intensity=KEY_I, radius=KEY_R, group='emergency', bake='bounce', zone='shelter7', layer='sh_lights', id='sh_desk_lamp')
    for lid in ('sh_desk_lamp_l1',):
        m.update(lid, shadows=True)
    # the blast door and the hatch keep their red emergency lamps
    B.fixture(m, 'emergency_wall', (X1 - 1.0, 3815.0, F + 170.0), 180.0, group='emergency', bake='baked', zone='shelter7', layer='sh_lights', id='sh_red_door', intensity=RED_I)
    B.fixture(m, 'emergency_wall', (-3400.0, Y1 - 1.0, F + 160.0), 270.0, group='emergency', bake='baked', zone='shelter7', layer='sh_lights', id='sh_red_vent', intensity=RED_I)
    B.fixture(m, 'exit_sign', (-3760.0, Y1 - 1.0, F + 140.0), 270.0, group='emergency', bake='baked', zone='shelter7', layer='sh_lights', id='sh_exit_hatch')


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'shelter7', [X0, Y0, F - 16.0, X1, Y1, CS + 14.0], probe=[0.147, 0.132, 0.105, 0.175], layer='sh_gameplay', id='zone_shelter7')
    B.door(m, 'd_arcade_shelter', [X1, DOOR[0], 0.0, X1 + WT, DOOR[1], DOOR[3]], 1250, zones=['arcade', 'shelter7'], layer='sh_gameplay', id='door_D7')
    B.wheel(m, (-3400.0, Y0 + 24.0, F), 90.0, layer='sh_gameplay', id='wheel_shelter7')
    B.wallbuy(m, (X0 + 6.0, 3830.0, F), 'heavy_shotgun', 1500, 0.0, layer='sh_gameplay', id='sh_buy_heavy_shotgun')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('shotgun'), at=(X0 + 0.8, 3830.0, F + 66.0), normal=(1.0, 0.0, 0.0), size=(80.0, 40.0), layer='sh_gameplay', id='sh_chalk_shotgun')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    sp = [('sh_spawn_vent_a', (-3500.0, 4150.0, CS), 270.0, 'ceiling'), ('sh_spawn_vent_b', (-3300.0, 4450.0, CS), 270.0, 'ceiling'), ('sh_spawn_vent_c', (-3650.0, 4560.0, CS), 270.0, 'ceiling'),
          ('sh_spawn_bunk_a', (-3700.0, 4480.0, F), 0.0, 'ground'), ('sh_spawn_bunk_b', (-3140.0, 4300.0, F), 180.0, 'ground'), ('sh_spawn_bunk_c', (-3700.0, 4060.0, F), 0.0, 'ground'),
          ('sh_spawn_bunk_d', (-3140.0, 4120.0, F), 180.0, 'ground'), ('sh_spawn_hatch', (-3700.0, 4590.0, F), 270.0, 'ground'),
          ('sh_spawn_wall_w', (X0 + 54.0, 4340.0, F), 0.0, 'wall'), ('sh_spawn_wall_e', (X1 - 54.0, 4540.0, F), 180.0, 'wall')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='sh_gameplay', id=idn)
    for (x0, y0, x1, y1) in ((X0 + 0.3, 4320.0, X0 + 1.4, 4360.0), (X1 - 1.4, 4520.0, X1 - 0.3, 4560.0)):
        K.rbox([x0, y0, F + 4.0, x1, y1, F + 50.0], MAT['black'], c=0.3)
    for (x, y) in ((-3500.0, 4150.0), (-3300.0, 4450.0), (-3650.0, 4560.0)):
        K.rbox([x - 12.0, y - 12.0, CS - 1.0, x + 12.0, y + 12.0, CS], MAT['black'], c=0.2)
        for dx in (-9.0, -3.0, 3.0, 9.0):
            K.rbox([x + dx - 0.4, y - 12.0, CS - 1.4, x + dx + 0.4, y + 12.0, CS - 0.9], MAT['steel_d'], c=0.1)
    REPORT['spawners'] = [s[0] for s in sp]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('by_shelter_stair', (-3170.0, 3900.0, F + 62.0), 180.0, 4.0), ('by_shelter_bunks', (-3700.0, 3790.0, F + 62.0), 72.0, 2.0), ('by_shelter_vent', (-3400.0, 4000.0, F + 62.0), 90.0, 4.0),
            ('by_shelter_posters', (-3300.0, 4240.0, F + 62.0), 180.0, 3.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id='cam_' + nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    hatch_and_vent(m)
    bunks(m)
    stores(m)
    lobby(m)
    posters(m)
    dressing(m)
    decals(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='sh_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
