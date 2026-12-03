r"""north_cordon: the Cordon (bible zone 1), the sunken plaza in front of the station, sealed by Lodestar and HRT on the night of 31 December 1984 (worker S-N, 1 Dec 2026;
docs/station-zero/redesign/N1-NORTH.md).

    called by station_doc.build after north_post.build:  north_cordon.build(m)

Bible box x -1400..2200, y 4600..5800, floor +192, open to the night sky (the map's cp_zmb sky, moon; see `lighting`). Plan (x east, y north; the station's facade is the south edge):

    y 4600       the station's facade: the Fare Hall (x -1200..1000) and the Post (x 1000..2200) rise to 456, 264 above the plaza; its windows are dark glass
    y 4600..5056 D1's entrance flight (x -304..112) and D2's hoist flight (x 1400..1592) go down in trenches; flat foot landing 72, then 24 treads of rise 8, run 16 (384 long, 192 of
                 fall), the stock stair construction as E1's; the canopy "STATION 0" shelters D1's head; Lodestar's hoist gantry stands over D2's
    y 5056..5430 the plaza: gala cars left in a row, two decontamination tents (the stock cp_town CDC tents), the stopped clock, the floodlight towers, the hoarding with the film's poster
    y 5430..5470 the cordon line: chain-link fences and HRT barrier slabs in three runs, gaps = a footpath gate, the vehicle gate, a torn run
    y 5470..5784 the street outside: asphalt, street lamps, the Channel 9 van at the gate with its mast up, the dark where the dead come from
The walls W, E and N are the city's: blind brick facades with a few lit windows, 560 high.
"""
import math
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
import north_post as NP  # noqa: E402

K = NC.Kit('cord', None)
REPORT = K.report
ART = r'C:\studio-data\sz\film\art\arcade'

CX0, CX1, CY0, CY1 = -1400.0, 2200.0, 4600.0, 5800.0
Z = 192.0                       # the plaza floor
FAC_TOP = 456.0                 # the facade's top, z
WT = 16.0
D1 = (-304.0, 112.0)            # x range of D1's opening / trench
D2 = (1400.0, 1592.0)           # x range of D2's opening / trench
DOOR_Z1 = 232.0
FLIGHT_Y0, STEPS, RISE, RUN = 4672.0, 24, 8.0, 16.0          # landing 4600..4672 at z 0, then 24 treads to y 5056 (z 192)
FLIGHT_Y1 = FLIGHT_Y0 + STEPS * RUN
FENCE_Y = 5440.0
LAYERS = ('cord_shell', 'cord_joinery', 'cord_dress', 'cord_lights', 'cord_gameplay', 'cord_cams')
GATES = ((-700.0, -560.0), (360.0, 560.0), (1500.0, 1620.0))          # footpath gate, vehicle gate, torn run (x ranges open in the cordon line)


def zc(x, y):
    return Z


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    holes = [[D1[0], CY0, D1[1], FLIGHT_Y1 + 0.0], [D2[0], CY0, D2[1], FLIGHT_Y1 + 0.0]]
    # the plaza (apron paving) and the street (asphalt) beyond the cordon line; the trenches are holes in the plaza
    B.floor(m, [CX0, CY0, CX1, 5380.0], Z, MAT['paving'], holes=holes, id='cord_floor_plaza')
    B.floor(m, [CX0, 5380.0, CX1, CY1], Z, MAT['asphalt2'], id='cord_floor_street')
    # perimeter: the city's facades, collision to 560 above the plaza (open to the sky above: a lid is not needed, the walls out-run any jump)
    B.wall(m, [CX0, CY0, Z - 8.0, CX0 + WT, CY1, Z + 560.0], MAT['brick'], axis='y', id='cord_wall_w')
    B.wall(m, [CX1 - WT, CY0, Z - 8.0, CX1, CY1, Z + 560.0], MAT['brick'], axis='y', id='cord_wall_e')
    B.wall(m, [CX0, CY1 - WT, Z - 8.0, CX1, CY1, Z + 560.0], MAT['brick'], axis='x', id='cord_wall_n')
    # the station's frontage west of the Fare Hall (x -1400..-1200): the same facade, standing on the plaza
    B.wall(m, [CX0, CY0, Z - 8.0, -1200.0, CY0 + WT, FAC_TOP], MAT['concrete'], axis='x', id='cord_wall_s_west')
    # the facade above the base's walls (the Fare Hall to 320, the Post to 264): collision is not needed up there (nobody reaches it), render is
    # trenches: retaining walls on both sides of each flight, a parapet of 40 above the plaza
    for (xa, xb), tag in ((D1, 'd1'), (D2, 'd2')):
        B.wall(m, [xa - WT, CY0, 0.0, xa, FLIGHT_Y1, Z + 40.0], MAT['concrete'], axis='y', id='cord_%s_wall_w' % tag)
        B.wall(m, [xb, CY0, 0.0, xb + WT, FLIGHT_Y1, Z + 40.0], MAT['concrete'], axis='y', id='cord_%s_wall_e' % tag)
        # the foot landing (z 0), 72 deep, in front of the door
        B.floor(m, [xa, CY0, xb, FLIGHT_Y0], 0.0, MAT['paving'], id='cord_%s_landing' % tag)
    # the stairs: stock construction (step solids, the exporter adds the clip ramp sheet over the nosings)
    for (xa, xb), tag in ((D1, 'd1'), (D2, 'd2')):
        B.stair(m, ((xa + xb) / 2.0, FLIGHT_Y0, 0.0), 90.0, STEPS, RISE, RUN, 'w/concrete_trim_stairs_01_light', width=xb - xa, name='cord_%s_flight' % tag, layer='cord_shell', id='cord_%s_flight' % tag)
    # the facade's render faces, 0.5 proud, on the plaza side of y 4600: pilastered concrete with a band of dark windows
    foot = {'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 40.0, 'layer': 1}], 'z0': Z}
    spans = [(CX0, D1[0] - WT), (D1[1] + WT, D2[0] - WT), (D2[1] + WT, CX1 - WT)]
    # a face at y 4600.5 for the base's walls; the x -1400..-1200 wall stands at 4600..4616 (its face at 4616.5)
    fac = P.wall_face('x', CY0 + 0.5, -1200.0, D1[0] - WT, Z, FAC_TOP, +1) + P.wall_face('x', CY0 + WT + 0.5, CX0, -1200.0, Z, FAC_TOP, +1) \
        + P.wall_face('x', CY0 + 0.5, D1[1] + WT, D2[0] - WT, Z, FAC_TOP, +1) + P.wall_face('x', CY0 + 0.5, D2[1] + WT, CX1 - WT, Z, FAC_TOP, +1)
    HB.put(m, MAT['concrete'], fac, 'cord_facade_face', layer='cord_shell', size=96.0)
    # the lintels over the two doorways (z 232..456) and the trench heads' faces
    lin = P.wall_face('x', CY0 + 0.5, D1[0] - WT, D1[1] + WT, DOOR_Z1, FAC_TOP, +1) + P.wall_face('x', CY0 + 0.5, D2[0] - WT, D2[1] + WT, DOOR_Z1, FAC_TOP, +1)
    HB.put(m, MAT['concrete'], lin, 'cord_facade_lintel', layer='cord_shell', size=96.0)
    # the trenches' inner faces: concrete walls, a lit stripe at the foot
    for (xa, xb), tag in ((D1, 'd1'), (D2, 'd2')):
        w1 = P.wall_face('y', xa + 0.5, CY0 + 0.5, FLIGHT_Y1, 0.0, Z + 40.0, +1)
        w2 = P.wall_face('y', xb - 0.5, CY0 + 0.5, FLIGHT_Y1, 0.0, Z + 40.0, -1)
        HB.put(m, MAT['concrete_d'], w1 + w2, 'cord_%s_trench_faces' % tag, layer='cord_shell', size=96.0)
        K.rbox([xa - WT - 2.0, CY0, Z + 36.0, xa + 1.0, FLIGHT_Y1 + 4.0, Z + 44.0], MAT['curb'], c=0.6)
        K.rbox([xb - 1.0, CY0, Z + 36.0, xb + WT + 2.0, FLIGHT_Y1 + 4.0, Z + 44.0], MAT['curb'], c=0.6)
    # the facade's pilasters every 192, a cornice and a plinth; windows in a band
    k = 0
    for x in [CX0 + 96.0 + 192.0 * i for i in range(int((CX1 - CX0) / 192.0))]:
        if D1[0] - 40.0 <= x <= D1[1] + 40.0 or D2[0] - 40.0 <= x <= D2[1] + 40.0:
            continue
        yface = CY0 + (WT if x < -1200.0 else 0.0) + 0.5
        K.rbox([x - 10.0, yface, Z, x + 10.0, yface + 6.0, FAC_TOP - 12.0], MAT['concrete'], c=0.6)
        for dx in (-62.0, 62.0):                                                           # two dark windows between pilasters
            if D1[0] - 40.0 <= x + dx <= D1[1] + 40.0 or D2[0] - 40.0 <= x + dx <= D2[1] + 40.0:
                continue
            K.rbox([x + dx - 34.0, yface, 330.0, x + dx + 34.0, yface + 1.6, 392.0], MAT['glass'], c=0.3)
            K.rbox([x + dx - 37.0, yface, 327.0, x + dx + 37.0, yface + 3.0, 330.0], MAT['steel'], c=0.4)
            K.rbox([x + dx - 37.0, yface, 392.0, x + dx + 37.0, yface + 3.0, 395.0], MAT['steel'], c=0.4)
        k += 1
    for a, b in spans:
        yface = CY0 + 0.5 if a != CX0 else CY0 + WT + 0.5
        K.rbox([a, yface, FAC_TOP - 12.0, b, yface + 10.0, FAC_TOP], MAT['concrete'], c=0.8)
        K.rbox([a, yface, Z, b, yface + 4.0, Z + 18.0], MAT['dark'], c=0.6)
    # the city's walls: brick faces with a few lit windows and pilasters (render only; the base walls are collision)
    for axis, plane, a0, a1, facing in (('y', CX0 + WT + 0.5, CY0 + WT, CY1 - WT, +1), ('y', CX1 - WT - 0.5, CY0 + WT, CY1 - WT, -1), ('x', CY1 - WT - 0.5, CX0 + WT, CX1 - WT, -1)):
        HB.put(m, MAT['brick'], P.wall_face(axis, plane, a0, a1, Z, Z + 560.0, facing), 'cord_city_%s%d' % (axis, int(plane)), layer='cord_shell', size=96.0)
    rr = NC.rng(31)
    for k2 in range(34):                                                                  # windows of the blind facades: most dark, a few lit
        side = k2 % 3
        lit = rr.random() < 0.18
        zz = Z + 150.0 + 90.0 * (k2 % 4)
        if side == 0:
            y = 4720.0 + (k2 // 3) * 96.0
            K.rbox([CX0 + WT, y, zz, CX0 + WT + 1.4, y + 44.0, zz + 60.0], MAT['cream'] if lit else MAT['black'], c=0.3)
        elif side == 1:
            y = 4720.0 + (k2 // 3) * 96.0
            K.rbox([CX1 - WT - 1.4, y, zz, CX1 - WT, y + 44.0, zz + 60.0], MAT['cream'] if lit else MAT['black'], c=0.3)
        else:
            x = CX0 + 120.0 + (k2 // 3) * 300.0
            K.rbox([x, CY1 - WT - 1.4, zz, x + 44.0, CY1 - WT, zz + 60.0], MAT['cream'] if lit else MAT['black'], c=0.3)
    # the kerb along the cordon line's street side and the plaza's apron edge (render only: the floor under it is flat)
    K.rbox([CX0 + WT, 5378.0, Z, CX1 - WT, 5386.0, Z + 6.0], MAT['curb'], c=0.6)


# ------------------------------------------------------------------------------------------------ the entrance canopy over D1's head and the hoist gantry over D2's
def canopy(m):
    K.layer(m, 'joinery')
    xa, xb = D1[0] - 40.0, D1[1] + 40.0
    y0, y1 = CY0 + 0.0, FLIGHT_Y1 + 40.0
    zr = 352.0
    K.rbox([xa, y0 + 8.0, zr, xb, y1, zr + 8.0], MAT['steel'], c=0.8)                              # the roof slab (render; the clip below is the roof's underside against jumpers)
    K.clip(m, [xa, y0 + 8.0, zr, xb, y1, zr + 8.0], layer='cord_joinery', id='cord_canopy_clip')
    K.rbox([xa - 2.0, y1 - 6.0, zr - 4.0, xb + 2.0, y1 + 2.0, zr + 44.0], MAT['steel2'], c=0.8)    # the fascia
    for xx in (xa + 8.0, xb - 8.0):
        K.solid(m, [xx - 5.0, y1 - 14.0, Z, xx + 5.0, y1 - 4.0, zr], MAT['steel2'], id=K.nid('cord_post'), layer='cord_joinery')
    # the canopy's glass strip and the lit sign
    for i in range(7):
        xx = xa + 20.0 + i * (xb - xa - 40.0) / 6.0
        K.rbox([xx - 1.0, y0 + 8.0, zr - 3.0, xx + 1.0, y1, zr], MAT['steel2'], c=0.2)
    B.sign(m, text='STATION 0', at=((xa + xb) / 2.0, y1 + 2.4, zr + 20.0), normal=(0.0, 1.0, 0.0), size=(300.0, 40.0), font='bahnschrift', color=[1.0, 0.82, 0.4], background=[0.07, 0.05, 0.03],
           emissive=1.2, layer='cord_joinery', id='cord_sign_station0')
    # the entrance side plate and the cordon notice on the trench wall
    B.sign(m, text=NP.copy_get('entrance_side', 'STATION 0 - ENTRANCE'), at=(D1[0] - WT - 0.4, 5040.0, Z + 20.0), normal=(-1.0, 0.0, 0.0), size=(64.0, 12.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.08, 0.1, 0.2], layer='cord_joinery', id='cord_plate_entrance')
    # D1's doorway on the trench side: the frame in steel and the blast of cold light of the hall (the hall's own lights)
    # D2: Lodestar's hoist gantry over the head of the flight
    xa, xb = D2
    for xx in (xa - 6.0, xb + 6.0):
        K.solid(m, [xx - 5.0, FLIGHT_Y1 + 6.0, Z, xx + 5.0, FLIGHT_Y1 + 16.0, Z + 160.0], MAT['yellow'], id=K.nid('cord_gantry'), layer='cord_joinery')
        K.rbox([xx - 6.0, FLIGHT_Y1 + 5.0, Z + 6.0, xx + 6.0, FLIGHT_Y1 + 17.0, Z + 12.0], MAT['hazard'], c=0.3)
    K.rbox([xa - 14.0, FLIGHT_Y1 + 6.0, Z + 156.0, xb + 14.0, FLIGHT_Y1 + 16.0, Z + 166.0], MAT['yellow'], c=0.6)                # the beam
    K.rbox([xa - 14.0, FLIGHT_Y1 + 11.0, Z + 160.0, xb + 14.0, FLIGHT_Y1 + 13.0, Z + 168.0], MAT['hazard'], c=0.2)
    K.rbox([(xa + xb) / 2.0 - 7.0, FLIGHT_Y1 + 5.0, Z + 138.0, (xa + xb) / 2.0 + 7.0, FLIGHT_Y1 + 17.0, Z + 156.0], MAT['steel2'], c=0.6)        # the trolley
    K.rbox([(xa + xb) / 2.0 - 0.6, FLIGHT_Y1 + 10.0, Z + 82.0, (xa + xb) / 2.0 + 0.6, FLIGHT_Y1 + 12.0, Z + 138.0], MAT['steel2'], c=0.1)   # the chain
    K.rbox([(xa + xb) / 2.0 - 4.0, FLIGHT_Y1 + 8.0, Z + 70.0, (xa + xb) / 2.0 + 4.0, FLIGHT_Y1 + 14.0, Z + 82.0], MAT['steel'], c=0.5)    # the hook block
    B.sign(m, text=NP.copy_get('hoist_head', 'LODESTAR HOIST - STAND CLEAR'), at=((xa + xb) / 2.0, FLIGHT_Y1 + 17.2, Z + 118.0), normal=(0.0, 1.0, 0.0), size=(150.0, 18.0), font='bahnschrift',
           color=[0.08, 0.08, 0.08], background=[0.95, 0.78, 0.1], layer='cord_joinery', id='cord_sign_hoist')
    for k, xx in enumerate((xa - 30.0, xb + 30.0)):
        K.place(m, 'traffic_cone_sml_01', xx, FLIGHT_Y1 + 40.0, id='cord_cone_hoist_%d' % k, clip=True)
    K.place(m, 'cp_disco_street_barricade', (xa + xb) / 2.0, FLIGHT_Y1 + 70.0, yaw=90.0, clip=76.0, id='cord_hoist_barricade')
    # the inner foot of D2: the post's own sign (copy)


# ------------------------------------------------------------------------------------------------ the cordon line: fences and barrier slabs
def fence_run(m, x0, x1, y, tag):
    """a run of chain-link panels along x between x0 and x1 at y, 164 each (the last one overlaps), on concrete feet; collision = the panel's footprint to its height"""
    n = max(1, int(math.ceil((x1 - x0) / 164.0)))
    pitch = (x1 - x0) / n
    for i in range(n):
        xc = x0 + pitch * (i + 0.5)
        sc = pitch / 164.0
        if 'cp_disco_chainlink_fence' in NC.PARTS:
            K.place(m, 'cp_disco_chainlink_fence', xc, y, yaw=90.0, scale=1.0, clip=118.0, id='cord_fence_%s_%d' % (tag, i))
            K.rbox([xc - 70.0, y - 3.0, 0.0 + Z, xc + 70.0, y + 3.0, Z + 4.0], MAT['concrete'], c=0.5)
    # posts every panel
    for i in range(n + 1):
        xp = x0 + pitch * i
        K.rbox([xp - 1.6, y - 1.6, Z, xp + 1.6, y + 1.6, Z + 124.0], MAT['steel'], c=0.3)


def barrier_line(m):
    K.layer(m, 'dress')
    runs = []
    edges = [CX0 + WT] + [v for g in GATES for v in g] + [CX1 - WT]
    for a, b in zip(edges[0::2], edges[1::2]):
        runs.append((a, b))
    for k, (a, b) in enumerate(runs):
        fence_run(m, a, b, FENCE_Y, 'r%d' % k)
        # the HRT barrier slabs doubled behind the fence on the plaza side, a stencil on each
        n = max(1, int((b - a) / 98.0))
        p2 = (b - a) / n
        for i in range(n):
            xc = a + p2 * (i + 0.5)
            if 'cp_disco_street_barricade' in NC.PARTS and i % 3 == 0:
                K.place(m, 'cp_disco_street_barricade', xc, FENCE_Y - 34.0, yaw=90.0, z=Z, clip=76.0, id='cord_slab_%d_%d' % (k, i))
            if i % 3 == 0:
                B.sign(m, text=NP.copy_get('barrier_stencil', 'CORDON - HRT'), at=(xc, FENCE_Y - 34.0 - 30.0, Z + 46.0), normal=(0.0, -1.0, 0.0), size=(40.0, 7.0), font='bahnschrift',
                       color=[0.95, 0.9, 0.75], background=[0.5, 0.06, 0.04], layer='cord_dress', id='cord_slab_stencil_%d_%d' % (k, i))
    # the gates: the footpath gate has its leaf standing open; the vehicle gate two leaves swung back; the torn run is a gap with a fence panel flat on the ground
    gx0, gx1 = GATES[0]
    K.place(m, 'p7_spl_entrance_fence_chainlink_gate_01_left', gx0 + 8.0, FENCE_Y + 20.0, yaw=70.0, clip=118.0, id='cord_gate_leaf_a') if 'p7_spl_entrance_fence_chainlink_gate_01_left' in NC.PARTS else None
    gx0, gx1 = GATES[1]
    K.place(m, 'cp_disco_chainlink_fence', gx0 - 20.0, FENCE_Y + 70.0, yaw=0.0, clip=118.0, id='cord_gate_leaf_b0') if 'cp_disco_chainlink_fence' in NC.PARTS else None
    K.place(m, 'cp_disco_chainlink_fence', gx1 + 20.0, FENCE_Y + 70.0, yaw=0.0, clip=118.0, id='cord_gate_leaf_b1') if 'cp_disco_chainlink_fence' in NC.PARTS else None
    gx0, gx1 = GATES[2]
    B.sign(m, text=NP.copy_get('cordon_gate', 'GATE - CLOSED BY ORDER'), at=(GATES[1][0] - 70.0, FENCE_Y - 6.0, Z + 92.0), normal=(0.0, -1.0, 0.0), size=(80.0, 16.0), font='bahnschrift',
           color=[0.1, 0.1, 0.1], background=[0.95, 0.9, 0.7], layer='cord_dress', id='cord_sign_gate')
    n = NP.copy_get('cordon_notice', 'NO ENTRY\nBEYOND THIS LINE\nBY ORDER - HRT')
    B.sign(m, text=n, at=(-1000.0, FENCE_Y - 5.0, Z + 80.0), normal=(0.0, -1.0, 0.0), size=(64.0, 34.0), font='bahnschrift', color=[0.1, 0.1, 0.1], background=[0.95, 0.88, 0.2],
           layer='cord_dress', id='cord_sign_notice_a')
    B.sign(m, text=n, at=(900.0, FENCE_Y - 5.0, Z + 80.0), normal=(0.0, -1.0, 0.0), size=(64.0, 34.0), font='bahnschrift', color=[0.1, 0.1, 0.1], background=[0.95, 0.88, 0.2],
           layer='cord_dress', id='cord_sign_notice_b')
    REPORT['cordon_line'] = {'runs': runs, 'gates': list(GATES)}


# ------------------------------------------------------------------------------------------------ tents, cars, van, clock, hoarding, flowers
def tents(m):
    K.layer(m, 'dress')
    # tent 1: the big CDC canvas tent, closed (a solid mass), with a generator and cable spools; tent 2: the corridor tent, walk-through (the Decon Foam stand-in)
    t1x, t1y = 960.0, 5050.0
    if 'cp_town_cdc_tent_01_01' in NC.PARTS:
        K.place(m, 'cp_town_cdc_tent_01_01', t1x, t1y, yaw=0.0, z=Z, id='cord_tent_a')
        r = 230.0
        for k in range(8):                                                                    # octagon walls as eight clip boxes, the front (+x side) open to a flap
            a0, a1 = math.radians(22.5 + 45.0 * k), math.radians(22.5 + 45.0 * (k + 1))
            if k in (7, 0):
                continue
            xa, ya, xb, yb = t1x + r * math.cos(a0), t1y + r * math.sin(a0), t1x + r * math.cos(a1), t1y + r * math.sin(a1)
            K.clip(m, [min(xa, xb) - 4.0, min(ya, yb) - 4.0, Z, max(xa, xb) + 4.0, max(ya, yb) + 4.0, Z + 130.0], layer='cord_joinery', id='cord_tent_a_clip_%d' % k)
    K.place(m, 'ctl_light_spotlight_generator_on', t1x - 330.0, t1y - 90.0, yaw=0.0, z=Z, clip=True, id='cord_gen_a') if 'ctl_light_spotlight_generator_on' in NC.PARTS else None
    K.place(m, 'cable_spool_pmars_01', t1x - 290.0, t1y - 150.0, yaw=30.0, z=Z, clip=True, id='cord_spool_a') if 'cable_spool_pmars_01' in NC.PARTS else None
    B.sign(m, text=NP.copy_get('tent_a', 'LODESTAR DECON - A'), at=(t1x - 268.0, t1y + 40.0, Z + 110.0), normal=(-1.0, 0.0, 0.0), size=(110.0, 16.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.2, 0.22, 0.2], layer='cord_dress', id='cord_sign_tent_a')
    t2x, t2y = -850.0, 5130.0
    if 'cp_town_cdc_tent_03_02' in NC.PARTS:
        K.place(m, 'cp_town_cdc_tent_03_02', t2x, t2y, yaw=90.0, z=Z, id='cord_tent_b')
    # the corridor's walls (clip): two straight runs along x, 120 apart, open at both ends: the foam corridor
    for yy in (t2y - 62.0, t2y + 62.0):
        K.clip(m, [t2x - 300.0, yy - 4.0, Z, t2x + 300.0, yy + 4.0, Z + 120.0], layer='cord_joinery', id=K.nid('cord_tent_b_wall'))
    B.sign(m, text=NP.copy_get('tent_b_corridor', 'DECON FOAM\nKEEP CLEAR'), at=(t2x + 296.0, t2y - 3.0, Z + 80.0), normal=(1.0, 0.0, 0.0), size=(70.0, 34.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.95, 0.88, 0.2], layer='cord_dress', id='cord_sign_tent_b')
    # the foam control box on the corridor's mouth: the trap's position (stand-in: static), a pipe along the corridor roof with nozzles
    K.solid(m, [t2x + 316.0, t2y + 84.0, Z, t2x + 340.0, t2y + 108.0, Z + 54.0], MAT['redp'], id='cord_foam_box', layer='cord_joinery')
    B.sign(m, text=NP.copy_get('tent_b_trap', 'FOAM - AUTHORISED ONLY'), at=(t2x + 316.0 - 0.4, t2y + 96.0, Z + 40.0), normal=(-1.0, 0.0, 0.0), size=(44.0, 7.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.35, 0.05, 0.05], layer='cord_dress', id='cord_sign_foam')
    K.rbox([t2x - 290.0, t2y - 3.0, Z + 128.0, t2x + 290.0, t2y + 3.0, Z + 134.0], MAT['steel2'], c=0.4)
    for k in range(9):
        K.rbox([t2x - 270.0 + 66.0 * k, t2y - 5.0, Z + 118.0, t2x - 262.0 + 66.0 * k, t2y + 5.0, Z + 128.0], MAT['alu'], c=0.4)
    # the Decon Foam's pooled foam dressing (render-only, soft white drift near the mouth) is a stand-in: the trap is not scripted
    for k, dx in enumerate((-40.0, 22.0, 70.0)):
        K.rbox([t2x + 250.0 + dx, t2y - 40.0 + 30.0 * k, Z, t2x + 276.0 + dx, t2y - 18.0 + 30.0 * k, Z + 3.0], MAT['white'], c=1.0)
    REPORT['tents'] = {'a': [t1x, t1y], 'b_corridor': [t2x, t2y], 'decon_foam': 'static stand-in: nozzle pipe, control box, sign; no trap script'}


HOIST = (1905.0, 4890.0)          # P3: Lodestar's third decontamination tent, against the Post's facade: the Capsule Post's PLAZA hatch stands on the facade inside it (sz_post_tubes.HATCHES, x 1905)


def hoist_tent(m):
    """the PLAZA hatch's tent (bible 03-TRANSPORT section 3: inside Lodestar's decontamination tent): the stock CDC canvas tent, its flap to the plaza (north), its south side the station's facade
    where the hatch stands (x 1905, face y 4600, mouth 52 up); clip walls on the other facets, a hazard floor mark in front of the hatch, the tent's lantern"""
    K.layer(m, 'dress')
    tx, ty = HOIST
    if 'cp_town_cdc_tent_01_01' in NC.PARTS:
        K.place(m, 'cp_town_cdc_tent_01_01', tx, ty, yaw=90.0, z=Z, id='cord_tent_c')
    r = 230.0
    for k in range(8):                                                                    # facets 1 and 2 (north, north-west) are the flap, facet 5 (south) is the facade
        if k in (1, 2, 5):
            continue
        a0, a1 = math.radians(22.5 + 45.0 * k), math.radians(22.5 + 45.0 * (k + 1))
        xa, ya, xb, yb = tx + r * math.cos(a0), ty + r * math.sin(a0), tx + r * math.cos(a1), ty + r * math.sin(a1)
        K.clip(m, [min(xa, xb) - 4.0, min(ya, yb) - 4.0, Z, max(xa, xb) + 4.0, max(yb, ya) + 4.0, Z + 130.0], layer='cord_joinery', id='cord_tent_c_clip_%d' % k)
    K.rbox([tx - 62.0, CY0 + 1.0, Z, tx + 62.0, CY0 + 70.0, Z + 0.6], MAT['hazard'], c=0.3)           # the floor mark in front of the hatch
    B.light(m, (tx, ty - 120.0, Z + 110.0), color=(0.78, 1.0, 0.8), radius=380.0, intensity=1.3, group='emergency', type='omni', zone='cordon', layer='cord_lights', id='cord_lamp_tent_c')
    REPORT['hoist_tent'] = {'at': [tx, ty], 'hatch': [tx, CY0, Z]}


def vehicles(m):
    K.layer(m, 'dress')
    rows = [('veh_civ_lnd_70s_taxi', 330.0, 5110.0, 4.0), ('veh_civ_lnd_70s_taxi', 470.0, 5170.0, -20.0), ('veh_civ_lnd_70s_police_sedan', -580.0, 4790.0, 100.0),
            ('veh_civ_lnd_70s_taxi_destroyed', 1700.0, 5330.0, 70.0), ('veh_civ_lnd_70s_bus', -250.0, 5330.0, 2.0)]
    for k, (mdl, x, y, yaw) in enumerate(rows):
        if mdl in NC.PARTS:
            K.place(m, mdl, x, y, yaw=yaw, z=Z, clip=True, id='cord_car_%d' % k)
    # the Channel 9 van at the gate outside the cordon, its mast up, side door open
    vx, vy = 460.0, 5630.0
    if 'cp_disco_van' in NC.PARTS:
        K.place(m, 'cp_disco_van', vx, vy, yaw=0.0, z=Z, clip=True, id='cord_van')
    K.rbox([vx - 1.6, vy + 20.0, Z + 98.0, vx + 1.6, vy + 24.0, Z + 380.0], MAT['alu'], c=0.4)                 # the mast
    K.rbox([vx - 14.0, vy + 18.0, Z + 380.0, vx + 14.0, vy + 26.0, Z + 384.0], MAT['alu'], c=0.3)                 # the dish
    K.rbox([vx - 3.0, vy + 20.0, Z + 380.0, vx + 3.0, vy + 24.0, Z + 392.0], MAT['redp'], c=0.4)                  # the beacon
    B.sign(m, image=os.path.join(ART, 'lightbox_channel9.png'), at=(vx, vy - 54.4, Z + 54.0), normal=(0.0, -1.0, 0.0), size=(54.0, 28.0), layer='cord_dress', id='cord_van_plate')
    # a camera tripod and cables on the asphalt (stock cable spool, a dolly); the crew left in a hurry
    K.place(m, 'equipment_moving_dolly_01', vx + 130.0, vy - 20.0, yaw=20.0, z=Z, clip=True, id='cord_van_dolly') if 'equipment_moving_dolly_01' in NC.PARTS else None
    K.place(m, 'cable_spool_pmars_01', vx - 120.0, vy - 40.0, yaw=0.0, z=Z, clip=True, id='cord_van_spool') if 'cable_spool_pmars_01' in NC.PARTS else None


def street_furniture(m):
    K.layer(m, 'dress')
    # the stopped street clock on a post in the plaza's middle: two faces of the base's stopped clock art
    cx, cy = 150.0, 5330.0
    K.solid(m, [cx - 5.0, cy - 5.0, Z, cx + 5.0, cy + 5.0, Z + 250.0], MAT['girder'], id='cord_clock_post', layer='cord_joinery')
    K.rbox([cx - 26.0, cy - 6.0, Z + 250.0, cx + 26.0, cy + 6.0, Z + 302.0], MAT['steel2'], c=2.0)
    for sg in (-1.0, 1.0):
        B.sign(m, image='w/iwz_art_clock_face_stopped_c', at=(cx, cy + sg * 6.4, Z + 276.0), normal=(0.0, sg, 0.0), size=(46.0, 46.0), layer='cord_dress', id='cord_clock_face_%d' % int(sg))
    B.sign(m, text=NP.copy_get('clock_plate', 'HALCYON PLAZA'), at=(cx + 5.4, cy, Z + 120.0), normal=(1.0, 0.0, 0.0), size=(40.0, 8.0), font='bahnschrift', color=[0.92, 0.9, 0.8],
           background=[0.1, 0.1, 0.14], layer='cord_dress', id='cord_clock_plate')
    # the hoarding with the film's poster at the east wall: a wooden frame, the base's poster art on it, a lamp
    hx = CX1 - WT - 8.0
    K.rbox([hx - 6.0, 5240.0, Z, hx + 2.0, 5520.0, Z + 330.0], MAT['wood'], c=0.8)
    B.sign(m, image='w/iwz_poster_station_zero_c', at=(hx - 6.4, 5380.0, Z + 170.0), normal=(-1.0, 0.0, 0.0), size=(210.0, 300.0), layer='cord_dress', id='cord_hoarding_poster')
    K.clip(m, [hx - 8.0, 5240.0, Z, hx + 2.0, 5520.0, Z + 330.0], layer='cord_joinery', id='cord_hoarding_clip')
    # flowers and candles at the footpath gate: left by the families, a card
    R = NC.rng(1231)
    pool = [p for p in ('iw7_foliage_flower_bouquet_jar_01', 'p7_foliage_flower_bouquet_jar_dead', 'p7_candle_01', 'p7_candle_02', 'p7_candle_sml', 'p7_candle_tall', 'toy_teddy_bear_sitting_01',
                        'foliage_flower_potted_01', 'dub_flower_vase_set_02') if p in NC.PARTS]
    gx = (GATES[0][0] + GATES[0][1]) / 2.0
    for i in range(24):
        if pool:
            K.place(m, R.choice(pool), gx + R.uniform(-120.0, 120.0), FENCE_Y - 66.0 - R.uniform(0.0, 36.0), yaw=R.uniform(0, 360), z=Z, id=K.nid('cord_tribute'))
    B.sign(m, text=NP.copy_get('candles_card', 'FOR THE NIGHT STAFF - WE WAITED'), at=(gx, FENCE_Y - 100.0, Z + 1.0), normal=(0.0, 0.0, 1.0), size=(70.0, 8.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.9, 0.88, 0.8], layer='cord_dress', id='cord_tribute_card')
    # street furniture on the street side: mailbox, hydrant, a news stand, a bus bench, trash, a phone booth
    for k, (mdl, x, y, yaw) in enumerate((('cp_disco_street_mailbox_01', -1330.0, 5660.0, 90.0), ('cp_disco_fire_hydrant_01', 1000.0, 5420.0, 0.0), ('cp_disco_street_news_vending_01', -800.0, 5720.0, 0.0),
                                          ('cp_disco_bus_bench', 1400.0, 5700.0, 90.0), ('cp_disco_street_telephone_booth', -400.0, 5740.0, 90.0), ('dumpster_ng_closed', 1900.0, 5740.0, 0.0),
                                          ('fac_trash_bin', 700.0, 5440.0, 0.0), ('com_trashbag2_black', 1950.0, 5720.0, 25.0))):
        if mdl in NC.PARTS:
            K.place(m, mdl, x, y, yaw=yaw, z=Z, clip=True, id='cord_street_%d' % k)
    # the perk bay of Up 'N Atoms (the machine is a base row, moved here by edits/north.json): two barrier slabs, a work-light tower with its generator, a cable run
    px, py = 900.0, 4640.0
    for dx in (-70.0, 70.0):
        K.place(m, 'cp_disco_street_barricade', px + dx, py + 40.0, yaw=0.0, z=Z, clip=76.0, id=K.nid('cord_bay'))
    K.place(m, 'ctl_light_spotlight_generator_on', px + 130.0, py + 70.0, yaw=200.0, z=Z, clip=True, id='cord_gen_bay') if 'ctl_light_spotlight_generator_on' in NC.PARTS else None
    K.rbox([px - 40.0, 4601.0, Z, px + 40.0, 4640.0, Z + 3.0], MAT['hazard'], c=0.3)               # the floor mark under the machine


# ------------------------------------------------------------------------------------------------ light
def lights(m):
    K.layer(m, 'lights')
    # sodium floodlight towers: the stock work-light tower with its generator, a spot aimed at the plaza from its head
    towers = [(-900.0, 5480.0, 90.0), (-100.0, 5500.0, 80.0), (700.0, 5490.0, 100.0), (1300.0, 5470.0, 95.0), (1980.0, 5480.0, 120.0), (-1280.0, 5000.0, 25.0), (2110.0, 5240.0, 160.0)]
    for k, (x, y, yaw) in enumerate(towers):
        if 'ctl_light_spotlight_generator_on' in NC.PARTS:
            K.place(m, 'ctl_light_spotlight_generator_on', x, y, yaw=yaw, z=Z, clip=True, id='cord_tower_%d' % k)
        tgt = (x + 40.0 * math.cos(math.radians(yaw + 180.0)), y + 40.0 * math.sin(math.radians(yaw + 180.0)))
        d = [-math.cos(math.radians(yaw)) * 0.5, -math.sin(math.radians(yaw)) * 0.5, -0.75]
        n = math.sqrt(sum(v * v for v in d))
        B.light(m, (x, y, Z + 112.0), color=(1.0, 0.74, 0.42), radius=900.0, intensity=2.4, group='emergency', type='spot', dir=[v / n for v in d], inner=18.0, outer=46.0, runtime=True,
                bake='bounce', zone='cordon', layer='cord_lights', id='cord_flood_%d' % k)
    # street lamps on the street side: a pole, an arm, the stock cobra head with its sodium light
    for k, x in enumerate((-1100.0, -300.0, 500.0, 1300.0, 1950.0)):
        y = 5640.0
        K.solid(m, [x - 3.0, y - 3.0, Z, x + 3.0, y + 3.0, Z + 300.0], MAT['girder'], id='cord_lamp_post_%d' % k, layer='cord_joinery')
        K.rbox([x - 3.0, y - 3.0, Z + 296.0, x + 3.0, y - 52.0, Z + 302.0], MAT['girder'], c=0.5)
        B.fixture(m, 'cobra_head', (x, y - 50.0, Z + 296.0), 0.0, kelvin=2100, intensity=1.0, radius=1.4, group='emergency', bake='baked', zone='cordon', layer='cord_lights', id='cord_lamp_%d' % k)
    # the canopy's downlights and the stairhead's lamps
    for k, x in enumerate((-250.0, -96.0, 60.0)):
        B.fixture(m, 'downlight', (x, 4900.0, 352.0), 0.0, kelvin=3000, intensity=1.0, radius=1.3, group='emergency', bake='baked', zone='cordon', layer='cord_lights', id='cord_canopy_light_%d' % k)
    # the hoist gantry's work lamp (hazard yellow), the tents' own lanterns, the perk bay's floodlight, the van's beacon glow
    B.light(m, (1496.0, FLIGHT_Y1 + 30.0, Z + 150.0), color=(1.0, 0.82, 0.3), radius=360.0, intensity=1.6, group='emergency', type='omni', zone='cordon', layer='cord_lights', id='cord_lamp_hoist')
    B.light(m, (960.0, 5050.0, Z + 120.0), color=(0.78, 1.0, 0.8), radius=420.0, intensity=1.4, group='emergency', type='omni', zone='cordon', layer='cord_lights', id='cord_lamp_tent_a')
    B.light(m, (-850.0, 5130.0, Z + 100.0), color=(0.78, 1.0, 0.8), radius=380.0, intensity=1.2, group='emergency', type='omni', zone='cordon', layer='cord_lights', id='cord_lamp_tent_b')
    B.light(m, (900.0, 4700.0, Z + 160.0), color=(0.7, 0.9, 1.0), radius=400.0, intensity=1.5, group='emergency', type='omni', zone='cordon', layer='cord_lights', id='cord_lamp_bay')
    B.light(m, (460.0, 5634.0, Z + 372.0), color=(1.0, 0.1, 0.05), radius=200.0, intensity=1.0, group='emergency', type='omni', zone='cordon', layer='cord_lights', id='cord_lamp_van_beacon')
    B.light(m, (150.0, 5330.0, Z + 276.0), color=(1.0, 0.9, 0.7), radius=300.0, intensity=0.9, group='emergency', type='omni', zone='cordon', layer='cord_lights', id='cord_lamp_clock')


# ------------------------------------------------------------------------------------------------ gameplay
def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'cordon', [CX0, CY0, -16.0, CX1, CY1, Z + 700.0], probe=[0.30, 0.34, 0.46, 0.6], layer='cord_gameplay', id='zone_cordon')
    B.door(m, 'd_cordon_hall', [D1[0], CY0 - WT, 0.0, D1[1], CY0, DOOR_Z1], 750, zones=['ticket_hall', 'cordon'], layer='cord_gameplay', id='door_D1')
    B.door(m, 'd_cordon_post', [D2[0], CY0 - WT, 0.0, D2[1], CY0, DOOR_Z1], 750, zones=['cordon', 'police_post'], layer='cord_gameplay', id='door_D2')
    B.wallbuy(m, (-760.0, CY0 + 6.0, Z), 'pistol', 500, 90.0, layer='cord_gameplay', id='cord_buy_pistol')
    B.wallbuy(m, (620.0, CY0 + 6.0, Z), 'carbine', 500, 90.0, layer='cord_gameplay', id='cord_buy_carbine')
    try:
        import plat_items
        for cls, xx in (('pistol_500', -760.0), ('rifle_500', 620.0)):
            B.decal(m, image=plat_items.chalk_png(cls), at=(xx, CY0 + 0.8, Z + 66.0), normal=(0.0, 1.0, 0.0), size=(80.0, 40.0), layer='cord_gameplay', id='cord_chalk_' + cls)
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decals skipped: %s' % e)
    sp = [('cord_spawn_slab_w', (-1150.0, 5500.0, Z), 0.0, 'ground'), ('cord_spawn_slab_m', (150.0, 5520.0, Z), 0.0, 'ground'), ('cord_spawn_slab_e', (1750.0, 5510.0, Z), 180.0, 'ground'),
          ('cord_spawn_grate_a', (-300.0, 5700.0, Z), 0.0, 'ground'), ('cord_spawn_grate_b', (1300.0, 5720.0, Z), 180.0, 'ground'), ('cord_spawn_tent_b', (-1130.0, 5130.0, Z), 0.0, 'ground'),
          ('cord_spawn_tent_a', (1290.0, 5300.0, Z), 180.0, 'ground'), ('cord_spawn_canopy', (-96.0, 5040.0, 352.0), 270.0, 'ceiling'), ('cord_spawn_van', (640.0, 5690.0, Z), 270.0, 'ground'),
          ('cord_spawn_hoarding', (2000.0, 5600.0, Z), 180.0, 'ground'), ('cord_spawn_vent_w', (-1330.0, 5200.0, Z), 0.0, 'wall'), ('cord_spawn_vent_n', (900.0, 5730.0, Z), 270.0, 'wall')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='cord_gameplay', id=idn)
    for x, y in ((-300.0, 5700.0), (1300.0, 5720.0)):                                       # the two storm gratings the floor spawners come out of
        B.prop(m, 'grate_industrial_64_64_02', (x - 16.0, y - 16.0, Z + 0.3), yaw=0.0, scale=0.5, layer='cord_dress', id='cord_grate_%d' % int(x)) if 'grate_industrial_64_64_02' in NC.PARTS else None
    REPORT['spawners'] = [s[0] for s in sp]
    # Q2 minute 23:48 (docs/station-zero/zones/cordon.md, modules/egg.gsc): the Transit Cop's report in the typewriter, on a desk against the north wall of tent 2's foam corridor (the walls are at
    # y 5068 and 5192; the desk, 96 along x by 32 deep, leaves 80 of walkway). The marker is the floor point under the desk; the module's usable stands 36 above it, on the desktop.
    # The typewriter is a stand-in (no stock typewriter model exists in the dumps): the module spawns the stock tape recorder there.
    K.place(m, 'lab_desk_02', -930.0, 5168.0, yaw=90.0, z=Z, clip=True, id='cord_desk_report', layer='cord_dress')
    B.marker(m, 'egg_typewriter', (-930.0, 5168.0, Z), name='report', yaw=270.0, layer='cord_gameplay', id='cord_marker_egg_typewriter')
    REPORT['egg_typewriter'] = [-930.0, 5168.0, Z]


def cameras(m):
    K.layer(m, 'cams')
    e = Z + 62.0
    cams = [('north_cord_plaza', (-560.0, 5620.0, e), 340.0, 3.0), ('north_cord_entrance', (60.0, 5230.0, e), 245.0, 6.0), ('north_cord_stair', (-96.0, FLIGHT_Y1 - 8.0, Z + 62.0), 270.0, 14.0),
            ('north_cord_hoist', (1496.0, 5250.0, e), 270.0, 6.0), ('north_cord_tent', (-380.0, 5130.0, e), 180.0, 2.0), ('north_cord_van', (120.0, 5230.0, e), 70.0, 4.0),
            ('north_cord_cars', (180.0, 4760.0, e), 67.0, 4.0), ('north_cord_east', (2050.0, 5300.0, e), 250.0, 4.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def clear_d1_mouth(m):
    """the Fare Hall's litter and bins stand in D1's mouth (DOOR_MOUTH_BLOCKED): props of any layer inside the 90 deep mouth on the hall side leave the document"""
    n = 0
    for o in list(m.objects()):
        if o.get('kind') == 'prop' and D1[0] - 20.0 <= o['origin'][0] <= D1[1] + 20.0 and 4490.0 <= o['origin'][1] <= 4592.0 and o['origin'][2] < 100.0:
            m.remove(o['id'])
            n += 1
    REPORT['d1_mouth_props_removed'] = n


def build(m, A=None):
    clear_d1_mouth(m)
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    canopy(m)
    barrier_line(m)
    tents(m)
    hoist_tent(m)
    vehicles(m)
    street_furniture(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='cord_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
