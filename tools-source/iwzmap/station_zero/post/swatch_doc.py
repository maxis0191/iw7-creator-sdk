"""Studio document for the stock material A/B (CP2b): one row per role (brass, copper, iron, yellow, leather, glass), four candidates
per row left to right in the order of stock_materials.CANDIDATES, each on a cube + cylinder sample (glass: a dome over a red block).

    python -B swatch_doc.py <folder> <swatch port dump root>        cameras cam_<role>, one per row"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get('STUDIO_ROOT', 'C:/studio'))
from studio import Map, build as B  # noqa: E402
from stock_materials import CANDIDATES, ZONE_DUMPS, zone_of  # noqa: E402

W, D, H = 300.0, 1200.0, 140.0
ROW = 170.0


def build(folder, port):
    m = Map('post_swatches', 'Post material A/B', settings={'map': 'cp_iwz', 'ambient': [0.14, 0.14, 0.14, 0.5]})
    names = ['iwz_post_sw_%s%d' % (r, k) for r, ns in CANDIDATES.items() for k in range(len(ns))]
    m.settings['custom_models'] = names
    b = dict(m.settings.get('build') or {})
    dumps = {'post': [port]}
    for ns in CANDIDATES.values():
        for n in ns:
            z = zone_of(n)
            if z in ZONE_DUMPS:
                dumps[z] = ZONE_DUMPS[z]
    b['kit'] = {'models': ['post:' + n for n in names], 'dumps': dumps}
    m.settings['build'] = b
    m.use('shell')
    B.floor(m, [0, 0, W, D], 0, 'w/concrete_floor_polished_01', id='floor')
    B.ceiling(m, [0, 0, W, D], H, 'w/plaster_wall_01_beige', id='ceil')
    B.box(m, [-16, -16, 0, W + 16, 0, H], 'w/plaster_wall_01_beige', id='wall_s')
    B.box(m, [-16, D, 0, W + 16, D + 16, H], 'w/plaster_wall_01_beige', id='wall_n')
    B.box(m, [-16, 0, 0, 0, D, H], 'w/plaster_wall_01_beige', id='wall_w')
    B.box(m, [W, 0, 0, W + 16, D, H], 'w/plaster_wall_01_beige', id='wall_e')
    for r, (role, ns) in enumerate(CANDIDATES.items()):
        y = 170.0 + r * ROW
        for k in range(len(ns)):
            B.prop(m, 'iwz_post_sw_%s%d' % (role, k), (60.0 + k * 60.0, y, 0.0), yaw=0, id='sw_%s%d' % (role, k))
        B.camera(m, 'cam_' + role, (150.0, y - 125.0, 45.0), 90, 8, id='cam_' + role)
        B.light(m, (150.0, y - 40.0, 120.0), color=(1.0, 0.9, 0.75), radius=330.0, intensity=1.7, id='light_%d' % r)
    m.use('gameplay')
    B.zone(m, 'proof', [-16, 0, -16, W + 16, D, H + 8])
    B.start(m, (30, 30, 0), id='start_1')
    B.start(m, (30, 60, 0), id='start_2')
    B.spawner(m, (W - 30, D - 30, 0), 180, id='spawn_1')
    B.spawner(m, (W - 30, D - 60, 0), 180, id='spawn_2')
    m.save(folder)
    return m


if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2]).summary())
