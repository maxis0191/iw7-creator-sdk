r"""sump_hall: the Sump (bible zone 14, worker S-B, 1 Dec 2026): the pump room under the depot, a drowned Victorian brick vault.

    called by station_doc.build / barn_doc after barn_hall.build:  sump_hall.build(m)

Box x 3500..4700, y -400..800 (walls 16: inner faces x 3516..4684, y -384..800; the north wall is the Car Barn's south wall, D15 in it). Catwalk ring 96 wide at -384 round a pool
(x 3612..4588, y -288..704) whose floor is -448 under a water plane at -440 (ankle deep, no swimming). The landing inside D15's catwalk door is at -320 (x 3516..3636, y 704..800),
four 16 risers down to the north catwalk; the pit's drain culvert arrives at -384 on the north catwalk. Two flights of four 16 risers take the catwalk down into the pool.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import shellgeo as G  # noqa: E402
import hall_body as HB  # noqa: E402
import barn_hall as BH  # noqa: E402

REPORT = {}
X0, X1, Y0, Y1 = 3500.0, 4700.0, -400.0, 800.0
IX0, IX1, IY0, IY1 = 3516.0, 4684.0, -384.0, 800.0
CAT, FLOOR, WATER, LAND = -384.0, -416.0, -408.0, -320.0      # FLOOR: the bible says -448; the navigation generator drops every cell below the base's lowest floor (-424): see report
W = 96.0
POOL = (IX0 + W, IY0 + W, IX1 - W, IY1 - W)          # 3612 -288 4588 704
LAYERS = ('sump_shell', 'sump_dress', 'sump_lights', 'sump_gameplay', 'sump_cams')
SPRING, CROWN = -150.0, -60.0
RECORDS = {'wheel': {'at': [4560.0, 40.0, CAT], 'yaw': 180.0, 'note': 'east catwalk, west face; edits/barn.json'},
           'heavy_buy': {'at': [3524.0, 300.0, CAT], 'yaw': 0.0, 'cost': 2000},
           'mural_2': {'at': [4050.0, IY0 + 1.0, -330.0], 'note': 'inside the culvert mouth (south wall): the Zero Kings (art package)'},
           'live_rail_places': ['hot-stick on the valve rack (3640, 560)'], 'skate_wheel_trophy_3': {'at': [4140.0, -250.0, WATER]}}
MAT = dict(BH.MAT, water='w/cp_disco_sewage_running_water', wet='w/metal_painted_01_black', grate='w/metal_grate_expanded_panel', deck='w/metal_grate_expanded_panel')
S = None
_N = {}


def _spawn(m, *a, **k):
    return B.spawner(m, *a, **k)


def _box(x0, y0, z0, x1, y1, z1, **k):
    """a plain box where the first pass drew a bevelled one: a bevel makes a chart of its own on every face (lightmap atlas: 5,244 tiny charts of 6,980 in the Barn and the Sump)"""
    return P.box(x0, y0, z0, x1, y1, z1)


def nid(p):
    _N[p] = _N.get(p, 0) + 1
    return '%s_%d' % (p, _N[p])


def shell(m):
    m.use('sump_shell')
    B.zone(m, 'sump', [X0 + 20.0, Y0 - 16.0, -440.0, X1 + 4.0, Y1, -40.0], probe=[0.3, 0.36, 0.38, 0.6], layer='sump_shell', id='zone_sump')
    # walls: west, east, south (the north is the Barn's wall); the vault's ends close the room above
    B.wall(m, [X0, Y0, -472.0, X0 + 16.0, Y1 + 16.0, -40.0], MAT['brick'], axis='y', id='sump_wall_w')
    B.wall(m, [X1 - 16.0, Y0, -472.0, X1, Y1 + 16.0, -40.0], MAT['brick'], axis='y', id='sump_wall_e')
    B.wall(m, [X0, Y0, -472.0, X1, Y0 + 16.0, -40.0], MAT['brick'], axis='x', id='sump_wall_s')
    # catwalk ring (steel grate decks, collision + render) and the landing
    B.floor(m, [IX0, IY0, POOL[0], IY1], CAT, MAT['deck'], thick=8.0, id='sump_cat_w')
    B.floor(m, [POOL[2], IY0, IX1, IY1], CAT, MAT['deck'], thick=8.0, id='sump_cat_e')
    B.floor(m, [POOL[0], IY0, POOL[2], POOL[1]], CAT, MAT['deck'], thick=8.0, id='sump_cat_s')
    B.floor(m, [POOL[0] + 120.0, POOL[3], POOL[2], IY1], CAT, MAT['deck'], thick=8.0, id='sump_cat_n')
    B.floor(m, [IX0, 704.0, 3636.0, IY1], LAND, MAT['deck'], thick=8.0, id='sump_landing')
    B.box(m, [IX0, POOL[3] - 8.0, CAT - 64.0, 3636.0, 704.0, LAND - 8.0], MAT['steel_d'], id='sump_landing_face')
    B.floor(m, [POOL[0], POOL[1], POOL[2], POOL[3]], FLOOR, 'w/concrete_wall_12_lined_dirty', thick=8.0, id='sump_pool_floor')
    # the vault: a brick barrel along x, the ceiling's collision flat under its crown
    B.ceiling(m, [IX0, IY0, IX1, IY1], CROWN + 2.0, MAT['roof'], thick=6.0, mode='collision', id='sump_ceiling_clip')
    B.box(m, [IX0 - 16.0, IY0, SPRING, IX0, IY1, -40.0], MAT['brick'], mode='render', id='sump_gable_w')
    B.box(m, [IX1, IY0, SPRING, IX1 + 16.0, IY1, -40.0], MAT['brick'], mode='render', id='sump_gable_e')
    # pool edge: a 64 high steel-capped brick lip round the pool with a gap at each flight
    for (a, b) in (((POOL[0], POOL[1]), (POOL[2], POOL[1])),):
        pass
    gap_w = (-96.0, 32.0)     # west flight at y -80..16 (96 wide)
    gap_e = (320.0, 448.0)    # east flight
    B.box(m, [POOL[0] - 8.0, POOL[1] - 8.0, FLOOR - 8.0, POOL[2] + 8.0, POOL[1], CAT], MAT['brick'], id='sump_lip_s')
    B.box(m, [POOL[0] + 120.0 - 8.0, POOL[3], FLOOR - 8.0, POOL[2] + 8.0, POOL[3] + 8.0, CAT], MAT['brick'], id='sump_lip_n')
    for (x0, x1_, a, b, t) in ((POOL[0] - 8.0, POOL[0], POOL[1], gap_w[0], 'w1'), (POOL[0] - 8.0, POOL[0], gap_w[1], POOL[3], 'w2'),
                               (POOL[2], POOL[2] + 8.0, POOL[1], gap_e[0], 'e1'), (POOL[2], POOL[2] + 8.0, gap_e[1], POOL[3], 'e2')):
        B.box(m, [x0, a, FLOOR - 8.0, x1_, b, CAT], MAT['brick'], mode='render', id='sump_lip_' + t)
    B.box(m, [POOL[0] - 8.0, POOL[3], FLOOR - 8.0, POOL[0] + 120.0, POOL[3] + 8.0, CAT], MAT['brick'], id='sump_lip_n_w')
    # flights: the pool floor up to the catwalk (west: climbs toward -x; east: toward +x)
    B.stair(m, (POOL[0] + 4 * 16.0, (gap_w[0] + gap_w[1]) / 2.0, FLOOR), 180.0, 4, 8.0, 16.0, MAT['conc'], width=128.0, name='sump_flight_w', id='sump_flight_w')
    B.stair(m, (POOL[2] - 4 * 16.0, (gap_e[0] + gap_e[1]) / 2.0, FLOOR), 0.0, 4, 8.0, 16.0, MAT['conc'], width=128.0, name='sump_flight_e', id='sump_flight_e')
    # the cells beside the foot of each flight link into the stair's side wall across its end (LINK_BLOCKED, as the tunnel's cess flight): no walking place, no navigation there
    for k, (x0, y0) in enumerate(((3680.0, -128.0), (3680.0, 0.0), (4480.0, 288.0), (4480.0, 416.0), (3648.0, -128.0), (3648.0, 0.0), (4512.0, 288.0), (4512.0, 416.0))):
        B.nav_exclude(m, [x0, y0, FLOOR - 16.0, x0 + 32.0, y0 + 32.0, FLOOR + 24.0], layer='sump_shell', id='sump_flight_foot_excl_%d' % k)
    # NAV_FLOATING (integ check, 2 Dec 2026): the east flight's side walls erode the lattice cells at x 4576..4608 beside its top into slivers whose centre lies over the pool (x < 4588, the deck's edge) at the catwalk's z -384: air over the pool floor. They are no walking place (the lip stands there): excluded, z range holds only the cells at -384 (the pool cells at -416 stay)
    for k, (y0, y1) in enumerate(((256.0, 320.0), (448.0, 480.0))):
        B.nav_exclude(m, [4566.0, y0, CAT - 8.0, 4587.0, y1, CAT + 8.0], layer='sump_shell', id='sump_flight_e_edge_excl_%d' % k)
    # the landing's flight: from the north catwalk (-384) up to the landing (-320), climbing toward -x
    B.stair(m, (3636.0 + 8 * 16.0, 752.0, CAT), 180.0, 8, 8.0, 16.0, MAT['conc'], width=96.0, name='sump_flight_d15', id='sump_flight_d15')
    REPORT['shell'] = {'pool': list(POOL), 'catwalk': CAT, 'floor': FLOOR, 'water': WATER}


def water(m):
    """the water (S1): see sump_art. one own material over the whole pool (draft 0 tested four strips: black base+stock blend stays black, the own glossy rippled material reads)"""
    m.use('sump_dress')
    import sump_art as SA
    x0, y0, x1, y1 = POOL
    z = WATER
    mats = {}
    for nm in ('sump_water3',):
        c, g, n = SA.water(nm, 0.42)
        mats[nm] = B.material(m, nm, color=c, normal=n, gloss=g, tile=192.0, layer='sump_dress', id='mat_' + nm)
    w = (x1 - x0) / 4.0
    parts = [(mats['sump_water3'], False), (mats['sump_water3'], False), (mats['sump_water3'], False), (mats['sump_water3'], False)]
    w = (x1 - x0) / 4.0
    for k, (mat, sheen) in enumerate(parts):
        xa, xb = x0 + w * k, x0 + w * (k + 1)
        if mat:
            B.mesh(m, mat, tris=P.quad((xa, y0, z), (xb, y0, z), (xb, y1, z), (xa, y1, z)), mode='render', id='sump_water_base_%d' % k)
        sh = MAT['water'] if (sheen or mat is None) else None
        if sh:
            B.mesh(m, sh, tris=P.quad((xa, y0, z + 0.4), (xb, y0, z + 0.4), (xb, y1, z + 0.4), (xa, y1, z + 0.4)), mode='render', id='sump_water_sheen_%d' % k)
    REPORT['water'] = {'plane': [x0, y0, x1, y1, z], 'test_strips': True}


def brick_and_tide(m):
    m.use('sump_dress')
    # a stone plinth and a tide mark (dark band) round the room, ribs of the vault every 144, steel catwalk edge angles, pool lip coping
    for (xa, ya, xb, yb) in ((IX0 + 4.0, IY0, IX1 - 4.0, IY0 + 3.0), (IX0 + 4.0, IY1 - 3.0, IX1 - 4.0, IY1)):
        S.add(MAT['plinth'], _box(xa, ya, FLOOR, xb, yb, CAT + 40.0, c=0.2, top=1.0))
    for (xa, ya, xb, yb) in ((IX0, IY0 + 4.0, IX0 + 3.0, IY1 - 4.0), (IX1 - 3.0, IY0 + 4.0, IX1, IY1 - 4.0)):
        S.add(MAT['plinth'], _box(xa, ya, FLOOR, xb, yb, CAT + 40.0, c=0.2, top=1.0))
    for x in [IX0 + 72.0 + 144.0 * k for k in range(8)]:
        # a brick rib: wall pilaster to the springing, then a stepped arch course
        for y0, y1, tag in ((IY0, IY0 + 12.0, 's'), (IY1 - 12.0, IY1, 'n')):
            if tag == 'n' and (3524.0 < x < 3640.0 or 4080.0 < x < 4240.0):
                continue
            B.box(m, [x - 14.0, y0, CAT, x + 14.0, y1, SPRING], MAT['brick'], id=nid('sump_rib_' + tag))
            S.add(MAT['plinth'], _box(x - 18.0, y0 if tag == 's' else y1 - 16.0, SPRING - 8.0, x + 18.0, (y0 + 16.0) if tag == 's' else y1, SPRING, c=0.6, top=0.8))
    yc, half = (IY0 + IY1) / 2.0, (IY1 - IY0) / 2.0
    n = 18

    def arch(inset):
        return [(yc - (half - inset) * math.cos(math.pi * i / n), SPRING + (CROWN - SPRING - inset) * math.sin(math.pi * i / n)) for i in range(n + 1)]

    def barrel(xa, xb, inset, mat):
        c = ((xa + xb) / 2.0, yc, SPRING - 60.0)
        pts = arch(inset)
        for (ya, za), (yb, zb) in zip(pts, pts[1:]):
            for t in P.quad((xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)):
                nrm = P._cross(P._sub(t[1], t[0]), P._sub(t[2], t[0]))
                cen = [(t[0][i] + t[1][i] + t[2][i]) / 3.0 for i in range(3)]
                if P._dot(nrm, P._sub(c, cen)) < 0.0:
                    t = [t[0], t[2], t[1]]
                S.add(mat, [t])
    barrel(IX0, IX1, 0.0, MAT['brick'])                       # the brick barrel itself (B.vault drew nothing: the ceiling read black)
    for x in [IX0 + 72.0 + 144.0 * k for k in range(8)]:      # arch ribs: a stone course proud of the barrel
        barrel(x - 9.0, x + 9.0, 5.0, MAT['plinth'])
    # tide marks on the walls (decals) at the high-water line and a dark wet foot
    for k, x in enumerate(range(3560, 4640, 180)):
        B.decal(m, material='w/dirt_water_stain_01', at=(x, IY0 + 0.2, CAT + 30.0), normal=(0, 1, 0), size=(150.0, 70.0), rot=(k * 37) % 90 - 45, id=nid('sump_tide'))
        B.decal(m, material='w/dirt_stain_water_drips_01', at=(x + 40.0, IY1 - 0.2, CAT + 80.0), normal=(0, -1, 0), size=(100.0, 80.0), rot=0.0, id=nid('sump_drip'))
    REPORT['brick'] = 'plinth, 8 vault ribs, tide marks'


def rails_and_decks(m):
    """a handrail round the catwalk's inner edge (stock railings, with players-only clip so nobody drops by accident: the flights stay open), grate deck seams, the support girders under the decks"""
    m.use('sump_dress')
    x0, y0, x1, y1 = POOL
    # clip rails 40 high on the lip (players and zombies are not stopped on purpose: the lip is 64 high anyway); stock railings stand on it
    for xa in [x0 + 128.0 * k for k in range(int((x1 - x0) // 128))]:
        if y0 > -300:
            BH.place(m, 'ind_railing_01_128', xa + 64.0, y0 - 1.0, z=CAT, yaw=0.0, layer='sump_dress', id=nid('sump_rail_s'))
    for xa in [x0 + 120.0 + 128.0 * k for k in range(int((x1 - x0 - 120.0) // 128))]:
        BH.place(m, 'ind_railing_01_128', xa + 64.0, y1 + 3.0, z=CAT, yaw=0.0, layer='sump_dress', id=nid('sump_rail_n'))
    for ya in [y0 + 128.0 * k for k in range(int((y1 - y0) // 128))]:
        if not (-96.0 <= ya + 64.0 <= 32.0 + 64.0) and not (320.0 <= ya + 64.0 <= 448.0 + 64.0):
            BH.place(m, 'ind_railing_01_128', x0 - 3.0, ya + 64.0, z=CAT, yaw=90.0, layer='sump_dress', id=nid('sump_rail_w'))
            BH.place(m, 'ind_railing_01_128', x1 + 3.0, ya + 64.0, z=CAT, yaw=90.0, layer='sump_dress', id=nid('sump_rail_e'))
    # girders under the decks, visible from the pool: I-beams across the ring
    for x in [IX0 + 48.0 + 96.0 * k for k in range(12)]:
        g = P.ibeam((x, IY0), (x, POOL[1]), CAT - 28.0, CAT - 8.0, flange=10.0, ft=2.0, web=2.5)
        S.add(MAT['steel_d'], g['flange'])
        S.add(MAT['steel_d'], g['web'])
    # steel stringers and handrails on the three flights are stock (B.stair adds side walls and rails)
    REPORT['rails'] = 'stock ind_railing_01_128 along the lip'


def pumps(m):
    """three pumps standing in the pool's east end on concrete plinths: a motor (horizontal cylinder), a volute (round casing), a suction pipe to the water, a discharge pipe up through the vault, a valve wheel; the middle one runs (a shaking sound is not authored: static)"""
    m.use('sump_dress')
    rng = random.Random(1893)
    for k, y in enumerate((60.0, 260.0, 460.0)):
        x = 4260.0
        pz = WATER + 2.0
        S.add(MAT['plinth'], _box(x - 90.0, y - 50.0, FLOOR, x + 90.0, y + 50.0, FLOOR + 48.0, c=2.0, top=2.0))
        B.box(m, [x - 90.0, y - 50.0, FLOOR, x + 90.0, y + 50.0, FLOOR + 90.0], MAT['steel'], mode='collision', id='sump_pump_clip_%d' % k)
        zc = FLOOR + 48.0 + 26.0
        mot, _u = G.cylinder((x - 80.0, y, zc), (x + 20.0, y, zc), 24.0, segs=20)
        S.add('w/metal_rusted_01' if k != 1 else MAT['yellow'], mot)
        S.add(MAT['black'], G.cylinder((x - 80.0, y, zc), (x - 74.0, y, zc), 26.0, segs=20)[0])
        vol, _u = G.cylinder((x + 20.0, y - 22.0, zc), (x + 20.0, y + 22.0, zc), 38.0, segs=24)
        S.add(MAT['steel_d'], vol)
        dis, _u = G.cylinder((x + 20.0, y, zc + 36.0), (x + 20.0, y, CROWN + 4.0), 9.0, segs=12)        # up through the vault
        S.add(MAT['steel'], dis)
        suc, _u = G.cylinder((x + 20.0, y, zc), (x + 90.0, y, zc), 10.0, segs=12)
        S.add(MAT['steel'], suc)
        dn, _u = G.cylinder((x + 90.0, y, zc), (x + 90.0, y, WATER - 14.0), 10.0, segs=12)
        S.add(MAT['steel'], dn)
        tor, _u = G.torus((x + 20.0, y - 24.0, zc + 70.0), (0.0, 1.0, 0.0), 14.0, 1.8, segs=18)
        S.add(MAT['red'], tor)
        for fz in (zc + 34.0, ):
            fl, _u = G.cylinder((x + 20.0, y, fz), (x + 20.0, y, fz + 3.0), 14.0, segs=16)
            S.add(MAT['steel'], fl)
    REPORT['pumps'] = 3


def props(m):
    m.use('sump_dress')
    rng = random.Random(4)
    # valve wheels and the valve rack on the east catwalk wall; pipes along the east wall from the pumps' discharge into the roof; stock valves
    for k, y in enumerate((120.0, 340.0, 560.0)):
        BH.place(m, 'machinery_oxygen_generator_pipe_valve_02_bare', IX1 - 14.0, y, z=CAT + 40.0, yaw=180.0, layer='sump_dress', id=nid('sump_valve'))
        BH.place(m, 'machinery_oxygen_generator_pipe_64_bare', IX1 - 8.0, y + 40.0, z=CAT + 40.0, yaw=90.0, layer='sump_dress', id=nid('sump_pipe'))
    for k, x in enumerate((3700.0, 3900.0, 4100.0, 4300.0, 4500.0)):
        BH.place(m, 'machinery_oxygen_generator_pipe_64_bare', x, IY0 + 14.0, z=CAT + 100.0, yaw=0.0, layer='sump_dress', id=nid('sump_pipe_s'))
    # the heavy weapon's wall (west wall): a tool board, a lamp, a crate; a locker
    BH.place(m, 'tool_cabinet_02_iw6', IX0 + 20.0, 300.0 + 60.0, z=CAT, yaw=0.0, layer='sump_dress', id='sump_cab')
    BH.place(m, 'p7_crate_wood_01_tall', IX0 + 30.0, 150.0, z=CAT, yaw=20.0, layer='sump_dress', id='sump_crate_a')
    BH.place(m, 'milk_crate_red_iw6', IX0 + 28.0, 100.0, z=CAT, yaw=0.0, layer='sump_dress', id='sump_crate_b')
    BH.place(m, 'com_barrel_black', IX1 - 30.0, -330.0, z=CAT, layer='sump_dress', id='sump_barrel_a', clip=True)
    BH.place(m, 'ladder_metal_leaning', 3700.0, IY0 + 12.0, z=CAT, yaw=90.0, layer='sump_dress', id='sump_ladder')
    # the culvert mouth in the south wall: a dark arched recess with a bent grille and a rope hanging from the vault
    cx = 4050.0
    S.add(MAT['black'], P.box(cx - 50.0, IY0 - 16.0, CAT, cx + 50.0, IY0 - 15.0, CAT + 96.0, skip=('y0', 'y1')))
    S.add(MAT['curb'], P.box(cx - 58.0, IY0 - 4.0, CAT, cx - 50.0, IY0, CAT + 110.0))
    S.add(MAT['curb'], P.box(cx + 50.0, IY0 - 4.0, CAT, cx + 58.0, IY0, CAT + 110.0))
    S.add(MAT['curb'], P.box(cx - 58.0, IY0 - 4.0, CAT + 96.0, cx + 58.0, IY0, CAT + 112.0))
    for j in range(7):
        S.add(MAT['steel_d'], P.box(cx - 46.0 + 15.0 * j, IY0 - 2.5, CAT + 2.0, cx - 44.0 + 15.0 * j, IY0 - 1.0, CAT + 92.0 - (28.0 if j in (2, 3) else 0.0)))
    S.add(MAT['steel_d'], P.box(cx - 50.0, IY0 - 2.5, CAT + 40.0, cx + 50.0, IY0 - 1.0, CAT + 43.0))
    BH.place(m, 'rope_hanging', cx + 66.0, IY0 + 14.0, z=CAT + 30.0, layer='sump_dress', id='sump_rope')
    B.decal(m, material='w/dirt_water_stain_01', at=(cx, IY0 + 0.15, CAT + 60.0), normal=(0, 1, 0), size=(140.0, 100.0), id='sump_culvert_stain')
    REPORT['props'] = 'pipes, valves, floating litter, culvert mouth'


def signs(m):
    m.use('sump_dress')
    for k, y in enumerate((60.0, 260.0, 460.0)):
        BH.sign(m, 'PUMP_%d' % (k + 1), (4260.0 - 90.2, y, FLOOR + 30.0), (-1.0, 0.0, 0.0), (80.0, 10.0), layer='sump_dress')
    BH.sign(m, 'HIGH_WATER', (4200.0, IY0 + 0.2, CAT + 90.0), (0.0, 1.0, 0.0), (60.0, 14.0), layer='sump_dress')


def _aim(m, ids, target):
    """point a fixture's spot light(s) at a point (the direction only: the light stays at its model)"""
    for lid in ids[1:]:
        o = m.get(lid)['origin']
        d = [target[i] - o[i] for i in range(3)]
        n = math.sqrt(sum(c * c for c in d))
        m.update(lid, dir=[round(c / n, 4) for c in d])


def lights(m):
    m.use('sump_lights')
    # integ14: lamp 3 stood 54 off the south wall and its cone made the hot wall at the right of `sump_pool` (projected at pixel ~1080,164 of that camera; zone clip 0.41 %):
    # 40 further off the wall and 0.6 -> 0.4, so with the zone's +0.5 stop it gives 0.57 of the old 0.6
    for k, (x, y, s) in enumerate(((3700.0, 600.0, 0.6), (3900.0, 520.0, 0.6), (4300.0, 700.0, 0.6), (3700.0, -290.0, 0.4), (4200.0, -330.0, 0.6), (4560.0, 260.0, 0.6),
                                   (3560.0, 80.0, 0.6))):
        B.fixture(m, 'caged_bar', (x, y, SPRING + 24.0), 0.0, group='emergency', bake='baked', zone='sump', layer='sump_lights', id='sump_lamp_%d' % k, kelvin=4300, intensity=s)
    # Caged maintenance lamps on the dark catwalk returns and the pump-side bay.
    fills = (('west_walk', IX0, 365.0, 0.0, 0.46),
             ('east_return', IX1, -245.0, 180.0, 0.42),
             ('pump_bay', IX1, 565.0, 180.0, 0.48))
    for name, x, y, yaw, strength in fills:
        ids = B.fixture(m, 'bulkhead', (x, y, CAT + 105.0), yaw, kelvin=3650, intensity=strength, radius=1.2,
                        group='emergency', bake='baked', zone='sump', layer='sump_lights', id='sump_fill_' + name)
        m.update(ids[1], inner=26.0, outer=58.0, shadows=True)
    # integ14: the pool floor in front of `sump_pool` was a black field (31 % of the zone under 0.03). A bulkhead on the west wall over the north-west pool corner, aimed
    # down at the water: its cone clears the lip (z -322 at the lip's x 3612, lip top -384), baker reach R 465 (radius 1.3 x 0.55 x 2.5) against a 266 throw. The water bulbs and the east rim LEDs
    # (sump_furnish.py) now light the water too.
    ids = B.fixture(m, 'bulkhead', (IX0, 560.0, CAT + 96.0), 0.0, kelvin=3650, intensity=0.4, radius=1.3, group='emergency', bake='baked', zone='sump',
                    layer='sump_lights', id='sump_fill_pool_w')
    _aim(m, ids, (3760.0, 540.0, WATER))
    m.update(ids[1], inner=30.0, outer=70.0, shadows=True)
    B.fixture(m, 'emergency_beacon', (3530.0, 700.0, LAND), 0.0, group='emergency', bake='baked', zone='sump', layer='sump_lights', id='sump_beacon_landing')
    B.fixture(m, 'lantern', (4050.0, -330.0, CAT), 0.0, group='emergency', bake='baked', zone='sump', layer='sump_lights', id='sump_lantern_culvert')
    REPORT['lights'] = 10 + len(fills)


def gameplay(m):
    m.use('sump_gameplay')
    B.wallbuy(m, (IX0 + 4.0, 300.0, CAT), 'heavy', 2000, 0.0, layer='sump_gameplay', id='sump_buy_heavy')
    ids = []
    ids.append(_spawn(m, (4000.0, -340.0, CAT), 90.0, layer='sump_gameplay', id='sump_spawn_culvert'))        # walks out of the culvert mouth
    ids.append(_spawn(m, (4000.0, 120.0, FLOOR), 90.0, layer='sump_gameplay', id='sump_spawn_pool_a'))        # out of the water
    ids.append(_spawn(m, (3900.0, 520.0, FLOOR), 90.0, layer='sump_gameplay', id='sump_spawn_pool_b'))
    ids.append(_spawn(m, (4460.0, -100.0, FLOOR), 90.0, layer='sump_gameplay', id='sump_spawn_pool_c'))
    # S1 (3 Dec 2026): four more for the design conformance (10): two risers from the pool by the north lip and the east end, a third wall vent on the east wall, a ceiling hatch over the north catwalk
    ids.append(_spawn(m, (3960.0, 640.0, FLOOR), 270.0, layer='sump_gameplay', id='sump_spawn_pool_d'))
    ids.append(_spawn(m, (4440.0, 560.0, FLOOR), 180.0, layer='sump_gameplay', id='sump_spawn_pool_e'))
    ids.append(_spawn(m, (IX1 - 48.0, -120.0, CAT), 180.0, kind='wall', layer='sump_gameplay', id='sump_spawn_vent_2'))
    ids.append(_spawn(m, (4040.0, 744.0, -112.0), 270.0, kind='ceiling', layer='sump_gameplay', id='sump_spawn_hatch'))
    S.add(MAT['black'], _box(4010.0, 716.0, -118.0, 4070.0, 772.0, -111.0, c=0.4, top=0.4))                 # the hatch's dark frame in the vault
    x = IX1 - 1.0
    S.add(MAT['black'], _box(x - 4.0, -156.0, CAT + 10.0, x, -84.0, CAT + 66.0, c=0.4, top=0.4))
    S.add(MAT['vent'], P.quad((x - 4.2, -152.0, CAT + 13.0), (x - 4.2, -88.0, CAT + 13.0), (x - 4.2, -88.0, CAT + 63.0), (x - 4.2, -152.0, CAT + 13.0 + 50.0)))
    # pump housings: wall vents behind the pumps on the east wall
    for k, y in enumerate((140.0, 460.0)):
        x = IX1 - 1.0
        S.add(MAT['black'], _box(x - 4.0, y - 36.0, CAT + 10.0, x, y + 36.0, CAT + 66.0, c=0.4, top=0.4))
        S.add(MAT['vent'], P.quad((x - 4.2, y - 32.0, CAT + 13.0), (x - 4.2, y + 32.0, CAT + 13.0), (x - 4.2, y + 32.0, CAT + 63.0), (x - 4.2, y - 32.0, CAT + 63.0)))
        ids.append(_spawn(m, (IX1 - 48.0, y, CAT), 180.0, kind='wall', layer='sump_gameplay', id='sump_spawn_vent_%d' % k))
    REPORT['spawners'] = ids


CAMS = [('sump_door', (3560.0, 760.0, LAND + 62.0), 330.0, 8.0), ('sump_pool', (3700.0, 740.0, CAT + 62.0), 300.0, 4.0), ('sump_pumps', (3700.0, 200.0, CAT + 62.0), 0.0, 2.0),
        ('sump_culvert', (4480.0, 740.0, CAT + 62.0), 232.0, 2.0), ('sump_vault', (3600.0, 300.0, CAT + 62.0), 0.0, 16.0)]


def build(m, A=None):
    global S
    S = P.Soup()
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    water(m)
    brick_and_tide(m)
    rails_and_decks(m)
    pumps(m)
    props(m)
    signs(m)
    lights(m)
    gameplay(m)
    import sump_furnish as SF
    SF.furnish(m, sys.modules[__name__])
    HB.put_soup(m, S, 'sump_mesh', 'sump_dress')
    m.use('sump_cams')
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, id='cam_' + nm)
    REPORT['records'] = RECORDS
    return {'layers': list(LAYERS), 'report': REPORT}
