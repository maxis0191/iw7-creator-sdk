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
SILVER_ROOT = '{runtime}/iwz-stage2/train/port/silver_v1'
BANZAI_ROOT = '{runtime}/iwz-stage2/train/port/banzai_v5'
RAIL_Z, Y = -356.31, 1488.0
CARS = [465.5, 999.5, 1533.5, 2067.5]            # origins; a car spans c -267 .. c +267 (the clip c -268 .. c +268), 534 apart
HALF_X, HALF_Y = 268.0, 66.5
DOOR_BAY = (-158.0, -70.0)                        # car-local x of the one open bay on the +y side
REPORT = {}
MAT = {'black': 'w/metal_painted_01_black', 'yellow': 'w/metal_painted_scratched_yellow', 'red': 'w/metal_painted_01_red', 'chrome': 'w/metal_chrome_trim_03'}
WARM = (1.0, 0.84, 0.66)                          # about 3500 K
BOTTLE = 'misc_bottle_wine_01'
FLUO = 'iwz_fluo_subway_broken'


# ------------------------------------------------------------------------------------------------------------------ the base
def base_rows(lay, smodels_lines, build_json):
    """the three base cars become the silver model: smodels lines, layout `decor` / `kit_models` / `train_spec.cars[*].model`; build.json `kit.dumps.train` gets the
    silver_v1 root right after banzai_v5 (the xmodel lives there, its surface files and the unchanged materials in banzai_v5). Inputs are not changed (deep copies)."""
    lay, lines, bj = copy.deepcopy(lay), list(smodels_lines), copy.deepcopy(build_json)
    rep = {'smodels': 0, 'decor': 0, 'train_spec': 0, 'kit_models': 0, 'dump_root_added': False}
    for i, ln in enumerate(lines):
        w = ln.split()
        if w and w[0] == OLD:
            lines[i] = ln.replace(OLD, NEW, 1)
            rep['smodels'] += 1
    for d in lay.get('decor') or []:
        if d.get('model') == OLD:
            d['model'] = NEW
            rep['decor'] += 1
    for c in (lay.get('train_spec') or {}).get('cars') or []:
        if c.get('model') == OLD:
            c['model'] = NEW
            rep['train_spec'] += 1
    km = lay.get('kit_models')
    if isinstance(km, list) and OLD in km:
        km[km.index(OLD)] = NEW
        rep['kit_models'] += 1
    dumps = bj.setdefault('kit', {}).setdefault('dumps', {})
    train = dumps.setdefault('train', [])
    if SILVER_ROOT not in train:
        at = [i for i, r in enumerate(train) if str(r).replace('\\', '/').rstrip('/').endswith('banzai_v5')]
        train.insert(at[0] + 1 if at else 0, SILVER_ROOT)
        rep['dump_root_added'] = True
    rep['train_roots'] = list(train)
    return lay, lines, bj, rep


# ------------------------------------------------------------------------------------------------------------------ the document
def _kit(m):
    """the document places two base-kit models (the silver car, the broken tube): they are not in the Store's index (not judged: custom_models) and the build brings them
    from the `train` dump roots"""
    s = m.settings
    cm = list(s.get('custom_models') or [])
    for n in (NEW, FLUO):
        if n not in cm:
            cm.append(n)
    s['custom_models'] = cm
    b = dict(s.get('build') or {})
    kit = dict(b.get('kit') or {})
    models = list(kit.get('models') or [])
    for n in (NEW, FLUO):
        if 'train:' + n not in models:
            models.append('train:' + n)
    kit['models'] = models
    d = {z: list(r) for z, r in (kit.get('dumps') or {}).items()}
    tr = d.setdefault('train', [])
    for r in (BANZAI_ROOT, SILVER_ROOT):
        if r not in tr:
            tr.append(r)
    kit['dumps'] = d
    b['kit'] = kit
    s['build'] = b
    m._rev += 1


def car4(m, c=CARS[3]):
    m.use('train_dress')
    B.prop(m, NEW, (c, Y, RAIL_Z), yaw=0.0, layer='train_dress', id='train_car4')
    box = [c - HALF_X, Y - HALF_Y, -384.0, c + HALF_X, Y + HALF_Y - 0.0, -166.31]
    B.clip(m, box, layer='train_dress', id='train_car4_solid')
    REPORT['car4'] = {'origin': [c, Y, RAIL_Z], 'span_x': [c - 267.0, c + 267.0], 'clip': box,
                      'source': 'plan.json blockers car 2 [731.5, 1421.5, 1267.5, 1554.5, -384, -322.41] + [.., -320.41, -166.31], +534 in x (one box -384..-166.31)',
                      'east_wall_gap': 2400.0 - (c + 267.0), 'corridor_door': 'd_platform_corridor x 2400, y 1704..1896: on the deck, y > 1554.5: clear'}
    # the cordon of the door bay (the base's cars 1 to 3 have the same: two posts, a red and a chrome tape)
    x0, x1 = c + DOOR_BAY[0] - 8.0, c + DOOR_BAY[1] + 8.0
    for k, px in enumerate((x0, x1)):
        B.box(m, [px - 6.0, 1576.0, -320.0, px + 6.0, 1588.0, -318.0], MAT['black'], layer='train_dress', id='train_car4_post_base_%d' % k)
        B.box(m, [px - 2.0, 1580.0, -320.0, px + 2.0, 1584.0, -278.0], MAT['yellow'], layer='train_dress', id='train_car4_post_%d' % k)
    B.box(m, [x0, 1581.5, -285.0, x1, 1582.5, -282.0], MAT['red'], mode='render', layer='train_dress', id='train_car4_tape_red')
    B.box(m, [x0, 1581.5, -303.0, x1, 1582.5, -300.0], MAT['chrome'], mode='render', layer='train_dress', id='train_car4_tape_chrome')
    REPORT['car4']['cordon_posts_x'] = [x0, x1]
    # the visible fixtures of the cars 2 and 3: a broken tube each side of the centre
    for k, dx in enumerate((-120.0, 120.0)):
        B.prop(m, FLUO, (c + dx, Y, -205.01), angles=[0.0, 90.0, 0.0], layer='train_dress', id='train_car4_tube_%d' % k)


def bottle(m):
    m.use('train_dress')
    # the champagne bottle on the cab's west coupler (car 1's west end face is x 197.5; the coupler stands about x 190): hung on its neck, unbroken
    B.prop(m, BOTTLE, (190.5, Y, -329.0), yaw=0.0, layer='train_dress', id='train_bottle')
    REPORT['bottle'] = {'model': BOTTLE, 'origin': [190.5, Y, -329.0], 'ribbon': 'none (the stock ribbons are cp_town fan flags: a second kit zone for 15 units of cloth)'}


def lights(m):
    """each car lit from inside, warm white about 3500 K: the base keeps its rows (car 1: three, cars 2 and 3: one each, all `emergency` baked omni at z about -235);
    this adds what is missing so each car has a light at its centre and at both thirds (a row within 70 units of a spot counts as that spot)"""
    m.use('train_lights')
    have = [(345.5, -225.01), (525.5, -235.01), (425.5, -245.01), (999.5, -235.01), (1533.5, -235.01)]
    added = []
    for ci, c in enumerate(CARS):
        for tag, dx, r, i in (('w', -178.0, 220.0, 0.3), ('c', 0.0, 260.0, 0.4), ('e', 178.0, 220.0, 0.3)):
            x = c + dx
            if any(abs(hx - x) <= 70.0 for hx, _ in have):
                continue
            B.light(m, (x, Y, -235.0), color=WARM, radius=r, intensity=i, group='emergency', shadows=False, layer='train_lights',
                    id='train_light_c%d%s' % (ci + 1, tag))
            added.append((ci + 1, tag, x))
    REPORT['lights_added'] = added


CAMS = [('train_cab', (-60.0, 1488.0, -322.0), 0.0, 2.0),          # the cab end from the pit
        ('train_side', (1000.0, 1700.0, -258.0), 260.0, 6.0),      # from the deck, the cars side on
        ('train_in', (650.0, 1488.0, -261.0), 180.0, 2.0)]         # inside car 1, down its aisle toward the cab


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
    cameras(m)
    return {'layers': ['train_dress', 'train_lights'], 'report': REPORT}
