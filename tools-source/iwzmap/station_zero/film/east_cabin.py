r"""east_cabin: the Signal Cabin (bible zone 10) as architecture, joinery, dressing, light and gameplay (worker S-E, 2 Dec 2026; docs/station-zero/redesign/E2-EAST.md).

    called by station_doc.build after north_cordon.build:  east_cabin.build(m)   (east_hall.build(m) follows it)

Replaces the base room `maint_corridor` (removed by edits/east.json). Box x 2400..3000, y 1696..2400, the floor at -160 above the platform deck (-320); the shared wall to the Converter Hall at
x 2992..3008. The platform's east end wall (x 2400..2416) is rebuilt here: tile face on the platform side, D11 (the stair gate, y 1712..1888) and the long window (y 1936..2376, z -112..-16).

Plan (x east, y north), inner faces:
    stair shaft  x 2416..2752, y 1712..1888  a steel flight of 20 treads (rise 8 run 16) from the platform deck up to -160, the stock stair construction
    landing      x 2752..2992, y 1712..1904  the cabin floor's south arm; the marksman buy (1500) on its south wall, the relay cupboard (a spawner place)
    cabin        x 2416..2992, y 1904..2384  the window along the west wall, the signalwoman's desk, the stove, the lever frame (40 levers, 8 working) on the north wall, the track diagram
                 above it, the Lodestar desk beside it, Deadeye Dewdrops on the east wall (the base's machine, moved by edits/east.json), D12 (y 2216..2376) in the east wall
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402
import east_common as EC  # noqa: E402
from east_common import MAT, ZD, ZC, ZT  # noqa: E402

K = EC.Kit('cab', None)
REPORT = K.report
LAYERS = ('cab_shell', 'cab_joinery', 'cab_dress', 'cab_lights', 'cab_gameplay', 'cab_cams')
FLOOR_MAT = MAT['floor_in']
WX0, WX1 = 2400.0, 2416.0             # the west wall (the platform's east end)
SHAFT = (2416.0, 1712.0, 2752.0, 1888.0)
D11 = (1712.0, 1888.0, ZD, -112.0)     # y range, z range
WIN = (1936.0, 2376.0, -112.0, -16.0)  # the long window: y range, z range
D12 = (2216.0, 2376.0, ZC, 0.0)        # east wall (x 2992..3008), y range, z range
LEVER_X0, LEVER_PITCH, LEVERS = 2480.0, 8.0, 40
WORKING = (2, 7, 11, 16, 21, 26, 31, 36)    # indices of the eight working levers in the frame
EGG_SLOT = 38                                     # the dead slot of lever 47 (the egg's marker egg_lever): no baked stick there
YN = 2384.0                                 # the north wall's inner face


def shell(m):
    K.layer(m, 'shell')
    for o in m.query(box=[2310.0, 1700.0, -330.0, 2400.0, 1900.0, -200.0], kind='prop'):       # the platform's litter in D11's mouth (the door gate refuses a static model in the opening)
        m.remove(o['id'])
    B.replace(m, box=[2394.0, 1690.0, -336.0, 2422.0, 2402.0, 20.0], layer='cab_shell', id='cab_cut_east_end')       # the platform's east end wall of the base: this section builds it again
    # floors: the sill under D11, the flight's foot, the cabin's two arms
    B.floor(m, [WX0, 1712.0, 2432.0, 1888.0], ZD, FLOOR_MAT, thick=16.0, id='cab_floor_sill')
    B.floor(m, [2416.0, 1904.0, 2992.0, YN], ZC, MAT['wood'], thick=16.0, id='cab_floor_a')
    B.floor(m, [2752.0, 1712.0, 2992.0, 1904.0], ZC, MAT['wood'], thick=16.0, id='cab_floor_b')
    B.ceiling(m, [2416.0, 1712.0, 2992.0, YN], ZT, MAT['slab'], id='cab_ceiling')
    # walls (render + collision)
    B.wall(m, [WX0, 1696.0, ZD - 16.0, WX1, 2400.0, ZT + 8.0], MAT['green_l'], axis='y', openings=[(D11[0], D11[1], D11[2], D11[3]), (WIN[0], WIN[1], WIN[2], WIN[3])], id='cab_wall_w')
    B.wall(m, [WX0, 1696.0, ZD - 16.0, 3008.0, 1712.0, ZT + 8.0], MAT['green_l'], axis='x', id='cab_wall_s')
    B.wall(m, [WX0, YN, ZD - 16.0, 3008.0, 2400.0, ZT + 8.0], MAT['green_l'], axis='x', id='cab_wall_n')
    B.wall(m, [SHAFT[0], 1888.0, ZD - 16.0, SHAFT[2], 1904.0, ZT + 8.0], MAT['green_l'], axis='x', id='cab_wall_shaft')
    B.wall(m, [2992.0, 1696.0, ZD - 16.0, 3008.0, 3200.0, ZT + 8.0], MAT['concrete'], axis='y', openings=[(D12[0], D12[1], D12[2], D12[3])], id='cab_wall_e')
    # the flight: stock stair construction (step solids; the exporter adds the clip ramp sheet over the nosings)
    B.stair(m, (SHAFT[0] + 16.0, (SHAFT[1] + SHAFT[3]) / 2.0, ZD), 0.0, 20, 8.0, 16.0, MAT['stair_steel'], width=SHAFT[3] - SHAFT[1], name='cab_flight', layer='cab_shell', id='cab_flight')
    # the platform side of the east end wall: tile (the platform's own grade), openings at D11 and the window; the platform's skirting, band and cap rail along it
    import plat_west as PW
    foot = {'paint': [{'type': 'foot', 'height': 30.0, 'falloff': 140.0, 'layer': 1}, {'type': 'gradient', 'axis': 'z', 'from': -68.0, 'to': -28.0, 'w0': 0.0, 'w1': 255.0, 'layer': 1}], 'base': [0.5, 0.0, 0.0], 'z0': ZD}
    tile = P.wall_face('y', 2399.5, 1600.0, 2399.5, ZD, PW.WALL_TOP, -1, openings=[(D11[0] - 8.0, D11[1] + 8.0, ZD, D11[3] + 8.0), (WIN[0] - 8.0, WIN[1] + 8.0, WIN[2] - 8.0, WIN[3] + 8.0)])
    HB.put(m, HB.WALL_FIELD, tile, 'cab_platform_tile', layer='cab_shell', blend=foot)
    SK = [(0.2, ZD), (1.5, ZD), (1.5, ZD + 8.5), (0.7, ZD + 10.0), (0.2, ZD + 10.0)]
    BAND = [(0.2, -240.0), (0.6, -240.0), (1.1, -239.5), (1.1, -229.5), (0.6, -229.0), (0.2, -229.0)]
    CAP = [(0.2, -36.0), (0.7, -36.0), (1.2, -35.5), (1.2, -28.5), (0.7, -28.0), (0.2, -28.0)]
    for a, b in HB.spans(1600.0, 2399.5, [(D11[0] - 10.0, D11[1] + 10.0)]):
        K.soup.add('w/concrete_wall_painted_01', P.strip((2400.0, b), (2400.0, a), SK))
        K.soup.add(PW.BLUE, P.strip((2400.0, b), (2400.0, a), BAND))
        K.soup.add('w/concrete_wall_painted_01', P.strip((2400.0, b), (2400.0, a), CAP))
    # steel jambs and lintels round D11 and the window, a concrete sill ledge under the window, on the platform side
    for y0, y1, z0, z1 in ((D11[0], D11[1], ZD, D11[3]), (WIN[0], WIN[1], WIN[2], WIN[3])):
        for yy in (y0 - 6.0, y1):
            K.rbox([2397.0, yy, z0, 2400.0, yy + 6.0, z1 + 6.0], MAT['steel2'], c=0.4)
        K.rbox([2397.0, y0 - 6.0, z1, 2400.0, y1 + 6.0, z1 + 6.0], MAT['steel2'], c=0.4)
    K.rbox([2394.0, WIN[0] - 8.0, WIN[2] - 6.0, 2400.0, WIN[1] + 8.0, WIN[2]], MAT['concrete'], c=0.5)
    # the cabin's courses: along the north wall, the west wall north of the window and the landing's south wall (room on the left of each run)
    EC.courses(K, [((2992.0, YN), (2416.0, YN)), ((2416.0, YN), (2416.0, 2376.0)), ((2416.0, 1936.0), (2416.0, 1904.0)), ((2752.0, 1712.0), (2992.0, 1712.0))][:2] + [((2992.0, 1712.0), (2752.0, 1712.0))], ZC, ZT)


def window(m):
    """the long window: four panes in steel mullions, a transom, and a player-only blocker (bullets pass: the cabin is the overwatch)"""
    K.layer(m, 'joinery')
    y0, y1, z0, z1 = WIN
    K.rbox([2405.0, y0, z0, 2407.0, y1, z1], MAT['glass'], c=0.2)
    n = 4
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        K.rbox([2402.0, y - 2.0, z0 - 1.0, 2410.0, y + 2.0, z1 + 1.0], MAT['steel2'], c=0.4)
    for z in (z0, (z0 + z1) / 2.0 + 18.0, z1 - 3.0):
        K.rbox([2402.0, y0 - 1.0, z, 2410.0, y1 + 1.0, z + 3.0], MAT['steel2'], c=0.4)
    B.clip(m, [2402.0, y0, z0, 2410.0, y1, z1], layer='cab_joinery', id='cab_window_players', blocks='players')
    K.rbox([2416.0, y0 - 6.0, z0 - 4.0, 2432.0, y1 + 6.0, z0], MAT['wood'], c=0.4)                   # the inside sill
    B.sign(m, text=EC.copy('cab_front', 'STATION ZERO SIGNAL BOX'), at=(2416.4, (y0 + y1) / 2.0, z1 + 14.0), normal=(1.0, 0.0, 0.0), size=(150.0, 12.0), font='bahnschrift', color=[0.92, 0.9, 0.82],
           background=[0.1, 0.18, 0.12], layer='cab_joinery', id='cab_sign_front')
    B.sign(m, text=EC.copy('cab_stair_gate', 'SIGNAL CABIN - NO ENTRY'), at=(2399.4, 1800.0, D11[3] + 14.0), normal=(-1.0, 0.0, 0.0), size=(110.0, 12.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='cab_joinery', id='cab_sign_gate')
    # the shaft's furniture: a hand rail on the north face, hazard nosing along the foot
    K.rbox([2432.0, 1884.0, ZD + 36.0, 2752.0, 1887.0, ZD + 38.0], MAT['alu'], c=0.4)
    K.rbox([2433.0, 1713.0, ZD + 2.0, 2434.0, 1887.0, ZD + 4.0], MAT['hazard'], c=0.1)


def frame(m):
    """the lever frame on the north wall: a locking bed, forty levers in colour bands, eight of them working (polished brass handles, brass plate above each), the diagram above"""
    K.layer(m, 'joinery')
    x0 = LEVER_X0 - 10.0
    x1 = LEVER_X0 + LEVER_PITCH * (LEVERS - 1) + 10.0
    K.solid(m, [x0, YN - 30.0, ZC, x1, YN - 2.0, ZC + 14.0], MAT['girder'], clip_h=ZC + 36.0, id='cab_frame_bed', layer='cab_joinery')            # the locking bed, a waist-high clip
    K.rbox([x0, YN - 3.0, ZC + 14.0, x1, YN - 1.0, ZC + 80.0], MAT['black'], c=0.3)                                                                   # the back plate
    K.rbox([x0 - 4.0, YN - 4.0, ZC + 76.0, x1 + 4.0, YN - 1.0, ZC + 82.0], MAT['girder'], c=0.5)
    bands = ('redp', 'yellow', 'black', 'bluep', 'cream')
    names = []
    for i in range(LEVERS):
        x = LEVER_X0 + LEVER_PITCH * i
        w = i in WORKING
        if i == EGG_SLOT:
            continue                  # slot 38 is lever 47's (modules/egg.gsc, Q3): the module's script model stands there, thrown over; a baked stick in the same place would overlap it
        K.rbox([x - 1.2, YN - 12.0, ZC + 14.0, x + 1.2, YN - 9.5, ZC + 64.0], MAT['steel2'], c=0.2)                                         # the stick
        K.rbox([x - 1.6, YN - 12.5, ZC + 58.0, x + 1.6, YN - 9.0, ZC + 70.0], MAT['brass'] if w else MAT[bands[(i // 4) % 5]], c=0.4)      # the handle
        if w:
            k = WORKING.index(i) + 1
            nm = EC.copy('lever_%d' % k, 'LEVER %d' % k)
            names.append({'n': k, 'name': nm, 'x': x})
            B.sign(m, text=nm, at=(x, YN - 0.7, ZC + 90.0), normal=(0.0, -1.0, 0.0), size=(15.0, 5.0), font='bahnschrift', color=[0.1, 0.06, 0.02], background=[0.78, 0.6, 0.2],
                   layer='cab_joinery', id='cab_plate_%d' % k)
            K.rbox([x - 1.0, YN - 2.4, ZC + 84.0, x + 1.0, YN - 1.2, ZC + 86.0], MAT['redp'], c=0.1)                                         # the amber lamp's housing (the quest module lights it)
    REPORT['levers'] = names
    # the illuminated diagram: a black board, a main line with a loop and sidings, nodes; three sections of the example set drawn in amber, the rest in cream
    bx0, bx1, bz0, bz1 = 2490.0, 2800.0, ZC + 100.0, ZC + 168.0
    K.rbox([bx0, YN - 2.0, bz0, bx1, YN - 0.6, bz1], MAT['black'], c=0.3)
    K.rbox([bx0 - 3.0, YN - 3.0, bz0 - 3.0, bx1 + 3.0, YN - 0.6, bz0], MAT['girder'], c=0.3)
    K.rbox([bx0 - 3.0, YN - 3.0, bz1, bx1 + 3.0, YN - 0.6, bz1 + 3.0], MAT['girder'], c=0.3)
    lines = [((bx0 + 10, bz0 + 14), (bx1 - 10, bz0 + 14), 0), ((bx0 + 10, bz0 + 22), (bx1 - 10, bz0 + 22), 0), ((bx0 + 70, bz0 + 14), (bx0 + 100, bz0 + 22), 1), ((bx0 + 110, bz0 + 22), (bx0 + 140, bz0 + 14), 1),
             ((bx0 + 30, bz0 + 22), (bx0 + 60, bz0 + 52), 0), ((bx0 + 60, bz0 + 52), (bx1 - 70, bz0 + 52), 0), ((bx1 - 70, bz0 + 52), (bx1 - 40, bz0 + 22), 1), ((bx0 + 150, bz0 + 14), (bx0 + 180, bz0 + 38), 0),
             ((bx0 + 180, bz0 + 38), (bx1 - 20, bz0 + 38), 1), ((bx1 - 60, bz0 + 14), (bx1 - 30, bz0 + 4), 0)]
    for (xa, za), (xb, zb), hot in lines:
        n = max(2, int(max(abs(xb - xa), abs(zb - za)) / 4))
        for t in range(n):
            xx, zz = xa + (xb - xa) * t / n, za + (zb - za) * t / n
            K.rbox([xx - 1.4, YN - 2.6, zz - 1.2, xx + 1.4, YN - 2.0, zz + 1.2], MAT['orange'] if hot else MAT['cream'], c=0.1)
    for xx, zz in ((bx0 + 30, bz0 + 22), (bx0 + 60, bz0 + 52), (bx0 + 180, bz0 + 38), (bx1 - 40, bz0 + 22)):
        K.rbox([xx - 3.5, YN - 3.0, zz - 3.5, xx + 3.5, YN - 2.0, zz + 3.5], MAT['redp'], c=0.5)
    B.sign(m, text=EC.copy('cab_diagram', 'ZERO LINE - TRACK DIAGRAM'), at=((bx0 + bx1) / 2.0, YN - 3.2, bz1 + 10.0), normal=(0.0, -1.0, 0.0), size=(180.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], emissive=0.25, layer='cab_joinery', id='cab_sign_diagram')


def furniture(m):
    K.layer(m, 'dress')
    # the signalwoman's desk along the window, her chair, the train register open at 23:44, the stove with a kettle, a bench
    K.place(m, 'lab_desk_02', 2452.0, 2160.0, yaw=90.0, z=ZC, id='cab_desk', clip=True)
    K.place(m, 'cp_disco_restaurant_chair_lod0', 2500.0, 2160.0, yaw=180.0, z=ZC, id='cab_chair', layer='cab_dress')
    dx, dy, dz = 2450.0, 2160.0, ZC + 35.0
    K.rbox([dx - 9.0, dy - 12.0, dz, dx + 9.0, dy + 12.0, dz + 2.2], MAT['redp'], c=0.4)                 # the register: cover
    K.rbox([dx - 8.0, dy - 11.0, dz + 2.2, dx + 8.0, dy + 11.0, dz + 3.6], MAT['white'], c=0.1)           # its pages
    B.sign(m, text='%s\n%s\n%s' % (EC.copy('cab_register_head', 'TRAIN REGISTER - 31 DEC 84'), EC.copy('cab_register_line2', '23:39 RUN 046 CLEAR EAST END'), EC.copy('cab_register_line1', '23:44 RUN 047 PASSED AT DANGER')),
           at=(dx, dy, dz + 3.8), normal=(0.0, 0.0, 1.0), size=(60.0, 24.0), font='bahnschrift', color=[0.1, 0.1, 0.4], background=[0.93, 0.9, 0.78], layer='cab_joinery', id='cab_register_text', rot=90.0)
    K.place(m, 'equipment_portable_stove_01', 2450.0, 1975.0, yaw=0.0, z=ZC, id='cab_stove', clip=True)
    kx, ky, kz = 2450.0, 1975.0, ZC + 23.0
    K.soup.add(MAT['alu'], EC.round_body(kx, ky, kz, [(0, 6.0), (7.0, 7.0), (12.0, 5.5), (14.0, 2.5)], n=10))                                                  # the kettle
    K.rbox([kx + 5.0, ky - 1.0, kz + 8.0, kx + 12.0, ky + 1.0, kz + 10.0], MAT['alu'], c=0.2)
    K.place(m, 'cp_disco_worn_subway_bench', 2600.0, 2012.0, yaw=90.0, z=ZC, id='cab_bench', clip=True)       # was y 1916: the bench's 192 long clip reached 84 into the stair shaft, an overhead solid that cut the flight's navigation to one edge cell (integ check, Forge ea_stairs 0/4)
    # Lodestar's grey control desk shoved in beside the old frame: a plain steel desk, a green screen with one line
    sx0, sx1, sy0, sy1 = 2822.0, 2902.0, 2334.0, YN
    K.solid(m, [sx0, sy0, ZC, sx1, sy1, ZC + 30.0], MAT['steel'], clip_h=ZC + 34.0, id='cab_lodestar_desk', layer='cab_joinery')
    K.rbox([sx0 + 8.0, sy1 - 26.0, ZC + 30.0, sx1 - 8.0, sy1 - 6.0, ZC + 32.0], MAT['black'], c=0.4)
    K.rbox([sx0 + 14.0, sy1 - 14.0, ZC + 32.0, sx1 - 14.0, sy1 - 8.0, ZC + 56.0], MAT['steel'], c=0.6)
    B.sign(m, text=EC.copy('cab_screen', 'ZERO ACTIVE - MANUAL LOCKED'), at=((sx0 + sx1) / 2.0, sy1 - 14.4, ZC + 44.0), normal=(0.0, -1.0, 0.0), size=(96.0, 16.0), font='bahnschrift', color=[0.2, 1.0, 0.45],
           background=[0.01, 0.06, 0.02], emissive=0.6, layer='cab_joinery', id='cab_screen_text')
    # the relay cupboard on the landing's south wall (the wall spawner comes out of it)
    K.rbox([2790.0, 1712.0, ZC, 2870.0, 1736.0, ZC + 104.0], MAT['steel2'], c=0.8)
    K.clip(m, [2790.0, 1712.0, ZC, 2870.0, 1736.0, ZC + 104.0], layer='cab_joinery', id='cab_relay_clip')
    K.rbox([2792.0, 1736.0, ZC + 4.0, 2868.0, 1737.0, ZC + 100.0], MAT['black'], c=0.2)
    K.rbox([2829.5, 1736.2, ZC + 4.0, 2830.5, 1737.4, ZC + 100.0], MAT['steel'], c=0.1)
    # filing cabinets, a bin, the evening's papers: a lived-in box
    K.place(m, 'com_filecabinetblackclosed', 2430.0, 2330.0, yaw=0.0, z=ZC, id='cab_file_a', clip=True)
    K.place(m, 'com_filecabinetblackclosed', 2430.0, 2358.0, yaw=0.0, z=ZC, id='cab_file_b', clip=True)
    K.place(m, 'fac_trash_bin', 2940.0, 1930.0, yaw=0.0, z=ZC, id='cab_bin', clip=True)
    K.place(m, 'lag_portable_radio', 2440.0, 2200.0, yaw=0.0, z=ZC + 35.0, id='cab_radio', layer='cab_dress')
    R = EC.NC.rng(1231)
    papers = [p for p in ('com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'office_paper_piece01_iw6', 'afr_paper_memo_static') if p in EC.PARTS]
    for _ in range(9):
        K.place(m, R.choice(papers), R.uniform(2440.0, 2700.0), R.uniform(1950.0, 2330.0), yaw=R.uniform(0, 360), z=ZC + 0.1, id=K.nid('cab_paper'))
    if 'sign_clock_04' in EC.PARTS:
        K.place(m, 'sign_clock_04', 2640.0, YN - 2.0, yaw=270.0, z=ZC + 150.0, id='cab_clock', layer='cab_dress')
    B.sign(m, text=EC.copy('cab_door_d12', 'GANTRY - CONVERTER HALL'), at=(2991.4, 2296.0, D12[3] + 14.0), normal=(-1.0, 0.0, 0.0), size=(110.0, 12.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='cab_joinery', id='cab_sign_d12')
    B.sign(m, text=EC.copy('cab_marksman', 'HRT SECURITY RIFLE'), at=(2880.0, 1712.7, ZC + 100.0), normal=(0.0, 1.0, 0.0), size=(60.0, 8.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='cab_joinery', id='cab_sign_marksman')
    # D12's frame (cabin side) and a ceiling vent (the ceiling spawner's mouth)
    for yy in (D12[0] - 6.0, D12[1]):
        K.rbox([2988.0, yy, ZC, 2992.0, yy + 6.0, D12[3] + 6.0], MAT['steel2'], c=0.4)
    K.rbox([2988.0, D12[0] - 6.0, D12[3], 2992.0, D12[1] + 6.0, D12[3] + 6.0], MAT['steel2'], c=0.4)
    K.rbox([2620.0, 2130.0, ZT - 3.0, 2680.0, 2170.0, ZT - 0.4], MAT['black'], c=0.4)
    for k in range(7):
        K.rbox([2623.0 + 8.0 * k, 2131.0, ZT - 3.4, 2625.0 + 8.0 * k, 2169.0, ZT - 3.0], MAT['steel2'], c=0.1)


def lights(m):
    K.layer(m, 'lights')
    for k, (x, y) in enumerate(((2540.0, 2060.0), (2540.0, 2300.0), (2700.0, 2200.0), (2860.0, 2060.0), (2860.0, 2300.0))):
        B.fixture(m, 'pendant_warm', (x, y, ZT), 0.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='signal_cabin', layer='cab_lights', id='cab_pendant_%d' % k)
    B.fixture(m, 'desk_lamp', (2450.0, 2190.0, ZC + 35.0), 0.0, kelvin=2600, intensity=1.0, radius=0.9, group='emergency', bake='baked', zone='signal_cabin', layer='cab_lights', id='cab_lamp_desk')
    B.fixture(m, 'light_box', (2645.0, YN - 3.0, ZC + 132.0), 270.0, kelvin=3000, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='signal_cabin', layer='cab_lights', id='cab_light_diagram')
    B.fixture(m, 'bulkhead', (2540.0, 1800.0, ZD + 150.0), 90.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='signal_cabin', layer='cab_lights', id='cab_bulk_shaft_a')
    B.fixture(m, 'bulkhead', (2680.0, 1800.0, ZD + 190.0), 90.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='signal_cabin', layer='cab_lights', id='cab_bulk_shaft_b')
    B.fixture(m, 'wall_lantern', (2975.0, 1990.0, ZC + 110.0), 180.0, kelvin=2700, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='signal_cabin', layer='cab_lights', id='cab_lantern_deadeye')


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'signal_cabin', [WX0, 1696.0, ZD - 16.0, 3000.0, 2400.0, ZT + 16.0], layer='cab_gameplay', id='zone_signal_cabin')
    B.door(m, 'd_platform_cabin', [WX0, D11[0], ZD, WX1, D11[1], D11[3]], 1000, zones=['platform_a', 'signal_cabin'], layer='cab_gameplay', id='door_D11')
    B.door(m, 'd_cabin_hall', [2992.0, D12[0], D12[2], 3008.0, D12[1], D12[3]], 1250, zones=['signal_cabin', 'converter_hall'], layer='cab_gameplay', id='door_D12')
    B.wallbuy(m, (2880.0, 1718.0, ZC), 'marksman', 1500, 90.0, layer='cab_gameplay', id='cab_buy_marksman')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('rifle_1500'), at=(2880.0, 1712.8, ZC + 66.0), normal=(0.0, 1.0, 0.0), size=(80.0, 40.0), layer='cab_gameplay', id='cab_chalk_marksman')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    sp = [('cab_spawn_ceiling', (2650.0, 2150.0, ZT), 270.0, 'ceiling'), ('cab_spawn_cupboard', (2830.0, 1762.0, ZC), 90.0, 'wall'), ('cab_spawn_stair', (2490.0, 1800.0, ZD + 32.0), 90.0, 'ground'),
          ('cab_spawn_north', (2600.0, 2330.0, ZC), 270.0, 'ground'), ('cab_spawn_landing', (2880.0, 1790.0, ZC), 90.0, 'ground'), ('cab_spawn_corner', (2540.0, 2290.0, ZC), 315.0, 'ground')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='cab_gameplay', id=idn)
    REPORT['spawners'] = [s[0] for s in sp]
    # Q2 minute 23:51 (docs/station-zero/zones/signal_cabin.md, modules/egg.gsc): lever 47, a ninth lever in a dead slot of the frame (slot 38 of 40, x = LEVER_X0 + 8 * 38, neither a working slot nor next to the
    # diagram's plates); the frame's own levers are drawn (render only), this marker is the floor point in front of the slot, the module's usable stands 40 above it. The film's frame carries no Q1 lever markers.
    lx = LEVER_X0 + LEVER_PITCH * EGG_SLOT
    B.marker(m, 'egg_lever', (lx, YN - 12.0, ZC), name='lever_47', yaw=270.0, layer='cab_gameplay', id='cab_marker_egg_lever47')
    REPORT['egg_lever47'] = [lx, YN - 12.0, ZC]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('east_cab_window', (2900.0, 2150.0, ZC + 62.0), 180.0, 0.0), ('east_cab_frame', (2560.0, 2000.0, ZC + 62.0), 70.0, 8.0), ('east_cab_stair', (2436.0, 1800.0, ZD + 62.0), 0.0, 4.0),
            ('east_cab_d12', (2700.0, 2290.0, ZC + 62.0), 0.0, 0.0), ('east_plat_cabin_a', (1500.0, 2020.0, ZD + 62.0), 0.0, 6.0), ('east_plat_cabin_b', (700.0, 1900.0, ZD + 62.0), 0.0, 4.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    window(m)
    frame(m)
    furniture(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='cab_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
