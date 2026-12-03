r"""plat_train: the 23:47 on Platform A (worker T1, 30 Nov 2026): six silver unpainted cars lit from inside, the cab at the west end, an unbroken champagne bottle
on its coupler.

    base_rows(lay, smodels_lines, build_json) -> (lay, smodels_lines, build_json, report)   pure: the lead's derived base calls it
    build(m)                                  layers train_dress (car 4, its solid, cordon, bottle), train_lights (the cars' inside light), the cameras
    cameras(m)                                train_cab, train_side, train_in (also called by build)

The silver car is `iwz_t7e_subway_car_silver` (train_silver.py makes its dump root `silver_v1`: same geometry as `iwz_t7e_subway_car_a`, 7 re-coloured materials).
The three base cars (origins x 465.5 / 999.5 / 1533.5) keep their place: moving them would move baked collision whose box file is lost (T0 section 2).
Car 4 (origin x 2067.5, spans 1800.5..2334.5) is a prop of the document with a solid clip box copied from the base's blockers of cars 2 and 3
(plan.json blockers [731.5, 1421.5, 1267.5, 1554.5, -384, -322.41] and [.., -320.41, -166.31], shifted by +534): bullets, players and the navigation stop at it; it is
not walkable and has no nav inside. Coordinates: yaw 0 = +x, 90 = +y; the train runs along x at y 1488, rail top z -356.31, deck -320, door side +y.
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402

OLD, NEW = 'iwz_t7e_subway_car_a', 'iwz_t7e_subway_car_silver'
NEW2 = 'iwz_t7e_subway_car_silver_b'              # isolation round: the shell at gloss alpha 0.15 (car 1)
NEW3 = 'iwz_t7e_subway_car_silver_c'              # the grime and chip overlays fully transparent (car 2); cars 3 and 4: the R3 car, car 3 without its runtime inside omnis
SILVER_ROOT = '{runtime}/iwz-stage2/train/port/silver_v1'
SILVER2_ROOT = '{runtime}/iwz-stage2/train/port/silver_v2'
OPEN_MODELS = True                                # True: the open-end models (gangways); False: the closed silver car everywhere (validates without silver_v2)
TUNNEL_CARS = True                                # cars 5 and 6 in the east tunnel (claude/sz-platform-b-tunnel merged)
BANZAI_ROOT = '{runtime}/iwz-stage2/train/port/banzai_v5'
RAIL_Z, Y = -356.31, 1488.0
CARS_ALL = [465.5, 999.5, 1533.5, 2067.5, 2601.5, 3135.5]
YAWS = [0.0, 0.0, 0.0, 0.0, 180.0, 180.0]
CAR_MODEL = {1: 'iwz_t7e_subway_car_silver_open_e', 2: 'iwz_t7e_subway_car_silver_open', 3: 'iwz_t7e_subway_car_silver_open',
             4: 'iwz_t7e_subway_car_silver_open', 5: 'iwz_t7e_subway_car_silver_open', 6: 'iwz_t7e_subway_car_silver_open_e'}
OPEN_END = {1: 'e', 2: 'we', 3: 'we', 4: 'we', 5: 'we', 6: 'w'}      # WORLD ends that are open: w = west, e = east
CARS = CARS_ALL[:6] if TUNNEL_CARS else CARS_ALL[:4]            # origins; a car spans c -267 .. c +267 (the clip c -268 .. c +268), 534 apart
HALF_X, HALF_Y = 268.0, 66.5
DOOR_BAY = (-158.0, -70.0)
BAY_MARGIN = 24.0                                 # a door-bay nav cell centre keeps this far from each jamb (the zombie's half width 15 and a margin)
TUNNEL_X0 = 2400.0                                # the platform_a / tunnel_e volume boundary (the tunnel mouth)
HOLE_Y, HOLE_Z0, HOLE_Z1 = (1462.0, 1514.0), -320.3, -205.0      # the gangway doorway: the aisle's width, from the floor up to a lintel
SLOT_Y = (1548.0, 1566.0)                          # the sill plate on the platform side (the car's collision ends 1550.3, the deck edge 1566)
TEMPLATE = os.path.join(HERE, 'plat_car_boxes.json')                        # car-local x of the one open bay on the +y side
REPORT = {}
LIGHT_I = 1.0                                     # intensity of the five baked inside omnis a car (radius 120)
RUNTIME_INSIDE = True                             # two runtime omnis per car (lit from inside); the black outer side is NOT theirs (T1 isolation: black without them too)
LIGHT_ORIGIN = False                              # smodels `light=` on the cars: needs x64-zt 596a770 (the pinned compiler refuses the flag) and changed nothing in R9: off
MAT = {'black': 'w/metal_painted_01_black', 'yellow': 'w/metal_painted_scratched_yellow', 'red': 'w/metal_painted_01_red', 'chrome': 'w/metal_chrome_trim_03'}
K3800 = (1.0, 0.86, 0.68)                         # about 3800 K
K4500 = (1.0, 0.93, 0.84)                         # about 4500 K
K4000 = (1.0, 0.88, 0.72)                         # about 4000 K, warm white
BOTTLE = 'misc_bottle_wine_01'
FLUO = 'iwz_fluo_subway_broken'
TUNNEL_CARS_N = (5, 6)                            # LP-tunnel_e: the cars standing in the tunnel (car 5 from x 2334, car 6 the Party Car): their inside light is lights_tunnel_cars


LIGHT_Y = {True: 1640.0, False: 1330.0}            # the lighting origin of a car lies outside its body on its open (door) side: +y on the platform, -y on the cess
LIGHT_Z = -250.0                                   # window height


def light_origin(n):
    """smodels.txt `light=x,y,z` of car n (1..6): the compiler samples the light grid there instead of at the bounds mid-point, which lies inside the closed body (dark)"""
    return (CARS_ALL[n - 1], LIGHT_Y[YAWS[n - 1] == 0.0], LIGHT_Z)


# ------------------------------------------------------------------------------------------------------------------ the base
def base_rows(lay, smodels_lines, build_json):
    """the three base cars become the silver model: smodels lines, layout `decor` / `kit_models` / `train_spec.cars[*].model`; build.json `kit.dumps.train` gets the
    silver_v1 root right after banzai_v5 (the xmodel lives there, its surface files and the unchanged materials in banzai_v5). Inputs are not changed (deep copies)."""
    lay, lines, bj = copy.deepcopy(lay), list(smodels_lines), copy.deepcopy(build_json)
    rep = {'smodels': 0, 'decor': 0, 'train_spec': 0, 'kit_models': 0, 'dump_root_added': False}
    def pick(x):
        if OPEN_MODELS:
            for i, c in enumerate(CARS_ALL[:3]):
                if abs(float(x) - c) < 1.0:
                    return CAR_MODEL[i + 1]
        return NEW                                   # the R3 car (the isolation variants silver_b / silver_c stay in the dump root)
    for i, ln in enumerate(lines):
        w = ln.split()
        if w and w[0] in (OLD, NEW, NEW2, NEW3):
            lines[i] = ln.replace(w[0], pick(w[1]), 1)
            rep['smodels'] += 1
            near = [n for n in (1, 2, 3) if abs(float(w[1]) - CARS_ALL[n - 1]) < 1.0]
            if LIGHT_ORIGIN and near and not any(t.startswith('light=') for t in w[8:]):
                lines[i] += ' light=%g,%g,%g' % light_origin(near[0])
                rep['light_origin'] = rep.get('light_origin', 0) + 1
    for d in lay.get('decor') or []:
        if d.get('model') in (OLD, NEW, NEW2, NEW3):
            d['model'] = pick(d['origin'][0])
            rep['decor'] += 1
    for c in (lay.get('train_spec') or {}).get('cars') or []:
        if c.get('model') in (OLD, NEW, NEW2, NEW3):
            c['model'] = pick(c['origin'][0])
            rep['train_spec'] += 1
    km = lay.get('kit_models')
    if isinstance(km, list) and OPEN_MODELS:
        for n in sorted(set(CAR_MODEL.values())):
            if n not in km:
                km.append(n)
                rep['kit_models'] += 1
    if isinstance(km, list):
        if OLD in km:
            km[km.index(OLD)] = NEW
            rep['kit_models'] += 1
        for extra in (NEW2, NEW3):
            if NEW in km and extra not in km:
                km.insert(km.index(NEW) + 1, extra)
                rep['kit_models'] += 1
    dumps = bj.setdefault('kit', {}).setdefault('dumps', {})
    train = dumps.setdefault('train', [])
    if SILVER_ROOT not in train:
        at = [i for i, r in enumerate(train) if str(r).replace('\\', '/').rstrip('/').endswith('banzai_v5')]
        train.insert(at[0] + 1 if at else 0, SILVER_ROOT)
        rep['dump_root_added'] = True
    if OPEN_MODELS and SILVER2_ROOT not in train:
        train.insert(train.index(SILVER_ROOT) + 1, SILVER2_ROOT)
        rep['dump_root_v2_added'] = True
    rep['train_roots'] = list(train)
    return lay, lines, bj, rep


# ------------------------------------------------------------------------------------------------------------------ the document
def _kit(m):
    """the document places two base-kit models (the silver car, the broken tube): they are not in the Store's index (not judged: custom_models) and the build brings them
    from the `train` dump roots"""
    s = m.settings
    cm = list(s.get('custom_models') or [])
    names = [NEW, FLUO] + (sorted(set(CAR_MODEL.values())) if OPEN_MODELS else [])
    for n in names:
        if n not in cm:
            cm.append(n)
    s['custom_models'] = cm
    b = dict(s.get('build') or {})
    kit = dict(b.get('kit') or {})
    models = list(kit.get('models') or [])
    for n in names:
        if 'train:' + n not in models:
            models.append('train:' + n)
    kit['models'] = models
    d = {z: list(r) for z, r in (kit.get('dumps') or {}).items()}
    tr = d.setdefault('train', [])
    for r in (BANZAI_ROOT, SILVER_ROOT) + ((SILVER2_ROOT,) if OPEN_MODELS else ()):
        if r not in tr:
            tr.append(r)
    kit['dumps'] = d
    b['kit'] = kit
    s['build'] = b
    m._rev += 1


def _cut(box, hole):
    """box minus hole -> up to 6 boxes (x0, y0, z0, x1, y1, z1)"""
    if any(hole[i] >= box[i + 3] or hole[i + 3] <= box[i] for i in range(3)):
        return [tuple(box)]
    out, b = [], list(box)
    for ax in range(3):
        if hole[ax] > b[ax]:
            o = list(b)
            o[ax + 3] = hole[ax]
            out.append(tuple(o))
            b[ax] = hole[ax]
        if hole[ax + 3] < b[ax + 3]:
            o = list(b)
            o[ax] = hole[ax + 3]
            out.append(tuple(o))
            b[ax + 3] = hole[ax + 3]
    return out


def template():
    """the car's collision as boxes (car-local x, world y and z of a yaw-0 car), grouped back from the base's `col_walls` (8 wall segments a box) of car 2: derive_template"""
    import json
    return [tuple(b) for b in json.load(open(TEMPLATE, encoding='utf-8'))]


def derive_template(plan_json, out=TEMPLATE, c=999.5):
    """re-derive plat_car_boxes.json from a base's plan.json `col_walls` (car 2 of the base: origin x 999.5); the box file of the port's generator is lost"""
    import json
    cw = json.load(open(plan_json))['col_walls']

    def chunk(ch):
        es, z = {}, set()
        for w in ch:
            k = tuple(sorted([(w[0], w[1]), (w[2], w[3])]))
            es[k] = es.get(k, 0) + 1
            z.add((w[4], w[5]))
        if len(es) != 4 or any(v != 2 for v in es.values()) or len(z) != 1:
            return None
        xs = {q[0] for k in es for q in k}
        ys = {q[1] for k in es for q in k}
        if len(xs) != 2 or len(ys) != 2:
            return None
        zz = list(z)[0]
        return (min(xs), min(ys), zz[0], max(xs), max(ys), zz[1])
    i, boxes = 0, []
    while i < len(cw):
        b = chunk(cw[i:i + 8]) if i + 8 <= len(cw) else None
        if b:
            boxes.append(b)
            i += 8
        else:
            i += 1
    sel = sorted({tuple(round(v - c if k in (0, 3) else v, 1) for k, v in enumerate(b)) for b in boxes
                  if b[0] >= c - 268.5 and b[3] <= c + 268.5 and b[1] >= 1421 and b[4] <= 1555})
    json.dump([list(b) for b in sel], open(out, 'w'), separators=(',', ':'))
    return len(sel)


def _xf(b, c, yaw):
    """a car-local box -> world (yaw 0: a shift; yaw 180: a half turn about (c, Y))"""
    if yaw == 0.0:
        return (b[0] + c, b[1], b[2], b[3] + c, b[4], b[5])
    return (c - b[3], 2 * Y - b[4], b[2], c - b[0], 2 * Y - b[1], b[5])


def car_clip(m, n):
    """car n (4..6): its own clip set (the template; the open ends cut at the gangway doorway), id train_car<n>_<k>: no single solid, no invisible face in a doorway"""
    c, yaw = CARS_ALL[n - 1], YAWS[n - 1]
    holes = []
    for end in OPEN_END[n]:                           # world end -> local end (a half turned car has them swapped)
        loc = end if yaw == 0.0 else ('e' if end == 'w' else 'w')
        e = 'e' if (loc == 'e') else 'w'
        holes.append((224.0, HOLE_Y[0], HOLE_Z0, 270.0, HOLE_Y[1], HOLE_Z1) if e == 'e' else (-270.0, HOLE_Y[0], HOLE_Z0, -224.0, HOLE_Y[1], HOLE_Z1))
    k = 0
    for b in template():
        parts = [b]
        for h in holes:
            parts = [q for p in parts for q in _cut(p, h)]
        for p in parts:
            B.clip(m, _xf(p, c, yaw), layer='train_dress', id='train_car%d_%d' % (n, k))
            k += 1
    return k


def sill(m, n):
    """the visible steel sill plate of car n's door bay (render and collision): it fills the slot between the car's side and the platform edge (cars 1-4) or the cess edge (5-6)"""
    c, yaw = CARS_ALL[n - 1], YAWS[n - 1]
    if yaw == 0.0:
        x0, x1, (y0, y1) = c + DOOR_BAY[0], c + DOOR_BAY[1], SLOT_Y
    else:
        x0, x1, y0, y1 = c - DOOR_BAY[1], c - DOOR_BAY[0], 1406.0, 1428.0
    B.box(m, [x0, y0, -322.4, x1, y1, -320.4], 'w/metal_painted_grey_03', mode='both', layer='train_dress', id='train_car%d_sill' % n)
    return [x0, y0, x1, y1]


def spawner(m, n):
    c, yaw = CARS_ALL[n - 1], YAWS[n - 1]
    if yaw == 0.0:
        return B.spawner(m, (c - 114.0, 1498.0, -320.0), 90.0, layer='train_dress', id='train_spawn_c%d' % n)
    return B.spawner(m, (c + 114.0, 2 * Y - 1498.0, -320.0), 270.0, layer='train_dress', id='train_spawn_c%d' % n)


def base_nav(plan):
    """the navigation of the train, as the base generator wrote car 1's (plan.json cells of the aisle and the door bay, regions, adjacency): navgen cannot make cells in these
    cars (the floor strip between the seat boxes is 32 wide, the generator keeps 15 + 8 from every edge), so the cells are laid on the lattice here, in the derived base:
    aisle cells (row 46, z -320.41) over each car's interior and its open ends, two door-bay columns by two rows from the aisle to the sill. -> (plan, report). Pure."""
    plan = copy.deepcopy(plan)
    # the pit under a car is not walkable (the base's nav-only blocker keeps cars 1-3 clear; car 4.. stand over the track's cells): those cells go, a lattice cell holds one height
    gone = set()
    for c in CARS:
        for r in plan['cells']:
            x, y = (r[0] + 0.5) * 32, (r[1] + 0.5) * 32
            if c - 268.0 <= x <= c + 268.0 and 1421.5 <= y <= 1554.5 and r[2] < -330.0:
                gone.add((r[0], r[1]))
    plan['cells'] = [r for r in plan['cells'] if (r[0], r[1]) not in gone]
    plan['cell_corners'] = [r for r in plan['cell_corners'] if (r[0], r[1]) not in gone]
    have = {(c[0], c[1]) for c in plan['cells']}
    rep = {'pit_cells_removed': len(gone)}
    names = {r['name'] for r in plan['regions']}
    adj = {tuple(a) for a in plan['adj']}
    prev = None
    for n in range(1, 7):
        c, yaw = CARS_ALL[n - 1], YAWS[n - 1]
        if CARS_ALL[n - 1] not in CARS:
            continue
        west_open, east_open = 'w' in OPEN_END[n], 'e' in OPEN_END[n]
        lo = c - (288.0 if west_open else 216.0)             # an open end reaches into the next car: the joint's centres belong to both
        hi = c + (288.0 if east_open else 216.0)
        an, dn = 'car_aisle_%d' % (n - 1), 'car_door_%d' % (n - 1)
        rows = []
        # a region holds cells of ONE zone volume (the zone build's volume check fails a region whose cells lie in another volume): an aisle that crosses the
        # platform's end (x 2400, the tunnel_e volume beyond) is two regions, the west piece `<name>w` in platform_a
        split = lo < TUNNEL_X0 < hi
        aw = an + 'w' if split else an
        for i in range(int(lo // 32) - 1, int(hi // 32) + 2):
            if lo <= (i + 0.5) * 32 <= hi and (i, 46) not in have:
                rows.append([i, 46, -320.41, aw if (i + 0.5) * 32 < TUNNEL_X0 else an])
        bx0, bx1 = (c + DOOR_BAY[0], c + DOOR_BAY[1]) if yaw == 0.0 else (c - DOOR_BAY[1], c - DOOR_BAY[0])
        js = (47, 48) if yaw == 0.0 else (45, 44)
        # F1 (2 Dec 2026): the door-bay cells that lie within BAY_MARGIN of a jamb go (a path from the deck to such a cell cut the jamb's corner and the zombie pinned
        # at the cell edge, car 2: z_deck_c at x 832); at least the cell nearest the slot centre stays, so the path funnels through the slot's middle
        cols = [i for i in range(int(bx0 // 32) - 1, int(bx1 // 32) + 2) if bx0 <= (i + 0.5) * 32 <= bx1]
        good = [i for i in cols if bx0 + BAY_MARGIN <= (i + 0.5) * 32 <= bx1 - BAY_MARGIN]
        if not good:
            good = [min(cols, key=lambda i: abs((i + 0.5) * 32 - (bx0 + bx1) / 2))]
        rep['bay%d_cols' % n] = [(i + 0.5) * 32 for i in good]
        for i in good:
            for j in js:
                if (i, j) not in have:
                    rows.append([i, j, -320.41, dn])
        for r in rows:
            have.add((r[0], r[1]))
        plan['cells'] += rows
        if an not in names:
            zone = 'tunnel_e' if c >= TUNNEL_X0 else 'platform_a'
            if split:
                plan['regions'].append({'name': aw, 'zone': 'platform_a', 'rect': [lo, 1472, TUNNEL_X0, 1504]})
                plan['regions'].append({'name': an, 'zone': 'tunnel_e', 'rect': [TUNNEL_X0, 1472, hi, 1504]})
            else:
                plan['regions'].append({'name': an, 'zone': zone, 'rect': [lo, 1472, hi, 1504]})
            plan['regions'].append({'name': dn, 'zone': 'tunnel_e' if bx0 >= TUNNEL_X0 else 'platform_a',
                                    'rect': [bx0, 1504, bx1, 1566] if yaw == 0.0 else [bx0, 1408, bx1, 1472]})
        for pair in ((an, dn),) + (((aw, an),) if split else ()) + (((dn, 'deck_mid'),) if yaw == 0.0 else ()) + (((prev, aw),) if prev else ()):
            if tuple(pair) not in adj and pair[::-1] not in adj:
                adj.add(tuple(pair))
                plan['adj'].append(list(pair))
        rep['car%d' % n] = len(rows)
        prev = an
    return plan, rep


def cuts(m):
    """the base cars' gangways: the end bulkheads of cars 1-3 cut at the doorway (collision only; the cut leaves no top, so a steel floor plate caps each joint) and the under-body
    kept free of cells (the base's nav-only blocker, as exclusion volumes: car 4's pit cells are the base's)"""
    for k, (n1, n2) in enumerate(((1, 2), (2, 3), (3, 4))):
        x0 = CARS_ALL[n1 - 1] + 224.0
        x1 = CARS_ALL[n2 - 1] - 268.0 + 44.0 if n2 <= 3 else CARS_ALL[n1 - 1] + 270.0
        B.replace(m, box=[x0, HOLE_Y[0], HOLE_Z0, x1, HOLE_Y[1], HOLE_Z1], what=['collision'], clip=True, layer='train_dress', id='train_gangway_cut_%d' % (k + 1))
        B.box(m, [x0, HOLE_Y[0], -322.4, x1, HOLE_Y[1], -320.4], 'w/metal_painted_grey_03', mode='both', layer='train_dress', id='train_gangway_plate_%d' % (k + 1))
    # the pit under the body: cars 5 and 6 stand over the tunnel's track bed and the cess steps, where the underframe's boxes enclose pockets of pit floor (DROP_ONLY_REGION): the
    # space between rail and body is filled (z -384 .. -345, under the model's frame); the same at the 2/3 joint, where the cut bulkheads left a pocket at z -368 .. -344
    for n in (5, 6):
        if CARS_ALL[n - 1] in CARS:
            B.clip(m, [CARS_ALL[n - 1] - 268.0, 1421.5, -384.0, CARS_ALL[n - 1] + 268.0, 1554.5, -345.0], layer='train_dress', id='train_underbody_solid_%d' % n)
    B.clip(m, [1216.0, 1456.0, -384.0, 1328.0, 1552.0, -345.0], layer='train_dress', id='train_joint23_pocket')
    for c in CARS:
        B.nav_exclude(m, [c - 268.0, 1421.5, -400.0, c + 268.0, 1554.5, -345.0], layer='train_dress', id='train_underbody_%d' % int(c))


def car4(m, c=CARS_ALL[3]):
    """cars 1-4 (and 5-6 with TUNNEL_CARS): gangway cuts, navigation, own clip sets of the prop cars, sills, spawners; car 4's cordon and tubes"""
    m.use('train_dress')
    cuts(m)
    for n in range(1, 7):
        if CARS_ALL[n - 1] not in CARS:
            continue
        if n >= 4:
            B.prop(m, CAR_MODEL[n] if OPEN_MODELS else NEW, (CARS_ALL[n - 1], Y, RAIL_Z), yaw=YAWS[n - 1], layer='train_dress', id='train_car%d' % n, light_origin=light_origin(n) if LIGHT_ORIGIN else None)
            REPORT['car%d_boxes' % n] = car_clip(m, n)
        REPORT['sill%d' % n] = sill(m, n)
        spawner(m, n)
    REPORT['cars'] = [CARS_ALL.index(x) + 1 for x in CARS]
    # the cordon of car 4's door bay (the base's cars 1 to 3 have the same: two posts, a red and a chrome tape)
    x0, x1 = c + DOOR_BAY[0] - 8.0, c + DOOR_BAY[1] + 8.0
    for k, px in enumerate((x0, x1)):
        B.box(m, [px - 6.0, 1576.0, -320.0, px + 6.0, 1588.0, -318.0], MAT['black'], layer='train_dress', id='train_car4_post_base_%d' % k)
        B.box(m, [px - 2.0, 1580.0, -320.0, px + 2.0, 1584.0, -278.0], MAT['yellow'], layer='train_dress', id='train_car4_post_%d' % k)
    B.box(m, [x0, 1581.5, -285.0, x1, 1582.5, -282.0], MAT['red'], mode='render', layer='train_dress', id='train_car4_tape_red')
    B.box(m, [x0, 1581.5, -303.0, x1, 1582.5, -300.0], MAT['chrome'], mode='render', layer='train_dress', id='train_car4_tape_chrome')
    REPORT['car4'] = {'cordon_posts_x': [x0, x1]}
    for cc in [x for x in CARS if x >= c]:
        if CARS_ALL.index(cc) + 1 in TUNNEL_CARS_N:            # LP-tunnel_e: cars 5 and 6 have their own strip lights (lights_tunnel_cars), not the broken tubes
            continue
        for k, dx in enumerate((-120.0, 120.0)):
            B.prop(m, FLUO, (cc + dx, Y, -205.01), angles=[0.0, 90.0, 0.0], layer='train_dress', id='train_car%d_tube_%d' % (CARS_ALL.index(cc) + 1, k))


def bottle(m):
    m.use('train_dress')
    # the champagne bottle on the cab's west coupler (car 1's west end face is x 197.5; the coupler stands about x 190): hung on its neck, unbroken
    B.prop(m, BOTTLE, (190.5, Y, -329.0), yaw=0.0, scale=1.3, layer='train_dress', id='train_bottle')
    REPORT['bottle'] = {'model': BOTTLE, 'origin': [190.5, Y, -329.0], 'ribbon': 'none (the stock ribbons are cp_town fan flags: a second kit zone for 15 units of cloth)'}


def lights(m):
    """each car lit from inside (round 2): five warm-white (4000 K) omnis per car, every 100 units along the aisle, z -235, radius 120 (inside the car), intensity LIGHT_I, shadows=False.
    BAKED, group `emergency` (no runtime slot): a stock model (the car) is lit by the light grid, which the bake fills from baked lights, and a baked light also
    lights the platform through the windows; an engine runtime light would light the model per pixel but costs a slot per light (18 of them) and leaves no bounce.
    The base's own rows (car 1: three, cars 2 and 3: one each, 0.22..0.3) stay."""
    m.use('train_lights')
    added = []
    for ci, c in enumerate(CARS):
        if ci + 1 in TUNNEL_CARS_N:
            continue
        for tag, dx in (('a', -200.0), ('b', -100.0), ('c', 0.0), ('d', 100.0), ('e', 200.0)):      # radius 120: the baked omnis stay inside the car (the baker's occluders skip a model over 200 units: a radius 300 lit the pit wall at y 1200)
            B.light(m, (c + dx, Y, -235.0), color=K4000, radius=120.0, intensity=LIGHT_I, group='emergency', shadows=False, layer='train_lights',
                    id='train_light_c%d%s' % (ci + 1, tag))
            added.append((ci + 1, tag, c + dx))
    # R3: the car glows from inside: two RUNTIME omnis per car (unnamed: no network record; the engine lights the stock models per pixel and the light spills through the windows
    # and door bays), at car-local x +-130, z -240; bake=False so they are not also baked (the baked rows above stay: they feed the grid and the bounce)
    for ci, c in enumerate(CARS):
        if ci + 1 in TUNNEL_CARS_N:
            continue
        if not RUNTIME_INSIDE:                       # isolation round (30 Nov): with the runtime inside omnis the side shell renders black, without them dark steel with grain
            continue
        for tag, dx in (('rw', -130.0), ('re', 130.0)):
            B.light(m, (c + dx, Y, -240.0), color=K3800, radius=240.0, intensity=1.2, runtime=True, bake=False, shadows=False, layer='train_lights',
                    id='train_rt_c%d%s' % (ci + 1, tag))
    # R4: the platform spill on cars 3 and 4 (the side is lit only by the grid): two baked cool-white omnis each, on the deck beside the door side, standing for the tube rows' light
    for ci, c in ():
        for tag, dx in (('pw', -130.0), ('pe', 130.0)):
            B.light(m, (c + dx, 1600.0, -230.0), color=K4500, radius=260.0, intensity=0.8, group='emergency', shadows=False, layer='train_lights',
                    id='train_spill_c%d%s' % (ci + 1, tag))
    # the cab end has red and amber lamps on its face: a small warm omni at the coupler lights the bottle against them
    B.light(m, (184.0, Y, -318.0), color=(1.0, 0.72, 0.45), radius=60.0, intensity=0.2, group='emergency', shadows=False, layer='train_lights', id='train_light_bottle')
    REPORT['lights_added'] = added + [('bottle', 184.0)]
    REPORT['runtime_lights'] = 8 if RUNTIME_INSIDE else 0


# LP-tunnel_e (3 Dec 2026): the 23:47 stopped in the tunnel, the story light of zone tunnel_e. Cars 5 and 6 (the Party Car) are lit by their own strip lights only: the stock subway
# ceiling tube (a lit model, so every light has a visible source) in a row down the aisle, dimmed, warm, one dead (no model), one stuttering (group flicker). The five baked omnis and the
# two runtime omnis a car (cars 1 to 4 keep them) flooded the silver interior and, by bounce through the windows and door bays, the whole tunnel roof (integ9: party_car p50 0.37, tunnel roof burnt).
PARTY_TUBES = {5: ((-165.0, 'dead'), (-55.0, 'on'), (55.0, 'on'), (165.0, 'on')),
               6: ((-165.0, 'on'), (-55.0, 'flicker'), (55.0, 'dead'), (165.0, 'on'))}
TUBE_I, TUBE_R, TUBE_K = 0.56, 0.62, 3000            # catalogue intensity x, radius x, colour temperature of a strip light


def lights_tunnel_cars(m):
    m.use('train_lights')
    out = []
    for n in TUNNEL_CARS_N:
        c = CARS_ALL[n - 1]
        for k, (dx, st) in enumerate(PARTY_TUBES[n]):
            if st == 'dead':
                continue
            # Keep each pool over its own row of seats and off the gangway end walls.
            ids = B.fixture(m, 'ceiling_tube', (c + dx, Y, -205.0), 0.0, kelvin=TUBE_K, intensity=TUBE_I * (0.6 if st == 'flicker' else 1.0), radius=TUBE_R,
                            group='flicker' if st == 'flicker' else 'emergency', bake='baked', layer='train_lights', id='train_tube_c%d_%d' % (n, k))
            m.update(ids[1], inner=25.0, outer=60.0, shadows=True)
            out.append((n, c + dx, st))
    REPORT['tunnel_cars_tubes'] = out


CAMS = [('train_cab', (-60.0, 1488.0, -322.0), 0.0, 2.0),          # the cab end from the pit
        ('train_side', (1000.0, 1700.0, -258.0), 260.0, 6.0),      # from the deck, the cars side on
        ('train_in', (650.0, 1488.0, -261.0), 180.0, 2.0),
        ('train_head', (20.0, 1488.0, -322.0), 0.0, -30.0),        # the headsign over the cab door
        ('train_side_c1', (466.0, 1700.0, -258.0), 260.0, 6.0), ('train_side_c2', (1000.0, 1700.0, -258.0), 260.0, 6.0),     # isolation round: the same view at each car's door bay
        ('train_side_c3', (1534.0, 1700.0, -258.0), 260.0, 6.0), ('train_side_c4', (2068.0, 1700.0, -258.0), 260.0, 6.0),
        ('train_gangway', (1119.0, 1488.0, -262.0), 0.0, 0.0), ('train_cess', (2450.0, 1385.0, -262.0), 0.0, 0.0),
        ('train_bottle_cam', (130.0, 1496.0, -322.0), 0.0, 4.0)]       # the bottle on the coupler, close         # inside car 1, down its aisle toward the cab


def cameras(m):
    m.use('plat_cams')
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in CAMS]


def build(m, A=None):
    for ly in ('train_dress', 'train_lights'):
        m.add_layer(ly)
    _kit(m)
    car4(m)
    bottle(m)
    lights(m)
    lights_tunnel_cars(m)
    cameras(m)
    return {'layers': ['train_dress', 'train_lights'], 'report': REPORT}
