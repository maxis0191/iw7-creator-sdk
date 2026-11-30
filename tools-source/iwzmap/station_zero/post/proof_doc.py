"""Studio document that places every Capsule Post model in one simple test room (package CP2 proof).

    python -B proof_doc.py <folder> <port dump root> [--dark]

Run from anywhere; it imports Studio from C:/studio (STUDIO_ROOT). The room is 780 x 420 x 160 inches; the models stand
on the south wall (hatch, door, needle, pointer, lamp lens, lever), the capsule on a low stand and the tubes hang on the
north side. Cameras are a player's eye (60 above the floor) unless noted. --dark: the same room with almost no light
(one dim emergency lamp), for the dark state.
"""
import math
import os
import sys

STUDIO = os.environ.get('STUDIO_ROOT', 'C:/studio')
sys.path.insert(0, STUDIO)
from studio import Map, build as B  # noqa: E402

WALL, FLOOR, CEIL = 'w/plaster_wall_01_beige', 'w/concrete_floor_polished_01', 'w/plaster_wall_01_beige'
W, D, H = 780.0, 420.0, 160.0


def rot(x, y, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x * c - y * s, x * s + y * c


def at(origin, local, yaw):
    dx, dy = rot(local[0], local[1], yaw)
    return (origin[0] + dx, origin[1] + dy, origin[2] + local[2])


def build(folder, port, dark=False):
    amb = 0.004 if dark else 0.12
    m = Map('post_models_proof', 'Capsule Post models', settings={'map': 'cp_iwz', 'ambient': [amb, amb, amb * 1.2, 0.5]})
    names = ['iwz_post_hatch_body', 'iwz_post_hatch_door', 'iwz_post_gauge_needle', 'iwz_post_dial_pointer', 'iwz_post_lamp_green',
             'iwz_post_lamp_amber', 'iwz_post_capsule', 'iwz_post_tube_256', 'iwz_post_tube_elbow', 'iwz_post_tube_window_256',
             'iwz_post_lever', 'iwz_post_lever_handle']
    m.settings['custom_models'] = names
    b = dict(m.settings.get('build') or {})
    b['kit'] = {'models': ['post:' + n for n in names], 'dumps': {'post': [port]}}
    m.settings['build'] = b
    m.use('shell')
    B.floor(m, [0, 0, W, D], 0, FLOOR, id='floor')
    B.ceiling(m, [0, 0, W, D], H, CEIL, id='ceil')
    B.box(m, [-16, -16, 0, W + 16, 0, H], WALL, id='wall_s')
    B.box(m, [-16, D, 0, W + 16, D + 16, H], WALL, id='wall_n')
    B.box(m, [-16, 0, 0, 0, D, H], WALL, id='wall_w')
    B.box(m, [W, 0, 0, W + 16, D, H], WALL, id='wall_e')
    # south wall: hatch (door closed) at x 160, a second hatch with its door swung open at x 330, lever at x 470
    hx = (160.0, 0.0, 0.0)
    B.prop(m, 'iwz_post_hatch_body', hx, yaw=90, id='hatch_a')
    B.prop(m, 'iwz_post_hatch_door', at(hx, (8.8, -24.0, 52.0), 90), yaw=90, static=False, id='door_a')
    B.prop(m, 'iwz_post_gauge_needle', at(hx, (9.2, -14.0, 91.0), 90), yaw=90, static=False, id='needle_a')
    B.prop(m, 'iwz_post_dial_pointer', at(hx, (7.8, 52.0, 62.0), 90), yaw=90, static=False, id='pointer_a')
    B.prop(m, 'iwz_post_lamp_green', at(hx, (7.6, 18.0, 91.0), 90), yaw=90, static=False, id='lamp_a')
    hb = (330.0, 0.0, 0.0)
    B.prop(m, 'iwz_post_hatch_body', hb, yaw=90, id='hatch_b')
    B.prop(m, 'iwz_post_hatch_door', at(hb, (8.8, -24.0, 52.0), 90), yaw=90 + 100, static=False, id='door_b')       # swung open
    B.prop(m, 'iwz_post_gauge_needle', at(hb, (9.2, -14.0, 91.0), 90), angles=[0, 90, 120], static=False, id='needle_b')   # roll about the face axis
    B.prop(m, 'iwz_post_lamp_amber', at(hb, (7.6, 18.0, 91.0), 90), yaw=90, static=False, id='lamp_b')
    lv = (480.0, 0.0, 0.0)
    B.prop(m, 'iwz_post_lever', lv, yaw=90, id='lever_a')
    B.prop(m, 'iwz_post_lever_handle', at(lv, (9.0, 0.0, 34.0), 90), angles=[0, 90, 35], static=False, id='lever_handle_a')
    # a low stand with the capsule (long axis along x), north side: tubes at 100 above the floor
    B.box(m, [520, 150, 0, 660, 250, 18], 'w/concrete_wall_12_lined_dirty', id='stand')
    B.prop(m, 'iwz_post_capsule', (590.0, 200.0, 38.0), yaw=0, static=False, id='capsule_a')
    B.prop(m, 'iwz_post_tube_256', (160.0, 350.0, 100.0), yaw=0, id='tube_a')
    B.prop(m, 'iwz_post_tube_window_256', (440.0, 350.0, 100.0), yaw=0, id='tube_win')
    B.prop(m, 'iwz_post_tube_elbow', (680.0, 350.0, 100.0), yaw=0, id='elbow_a')
    cams = {
        'front': ((160, 170, 60), 270, 0), 'three_q': ((50, 110, 66), 315, 4), 'gauge': ((146, 52, 91), 270, 0), 'dial': ((108, 48, 62), 270, 0),
        'door_open': ((330, 140, 60), 270, 0), 'lever': ((470, 110, 60), 270, 0),
        'capsule_out': ((470, 110, 64), 40, 8), 'capsule_in': ((600, 200, 38), 0, 0), 'tube_in': ((60, 350, 100), 0, 0),
        'tube_win': ((440, 220, 100), 270, 0), 'tube_out': ((300, 200, 70), 70, -12), 'elbow': ((640, 250, 80), 60, 0),
    }
    for k, (o, yaw, pitch) in cams.items():
        B.camera(m, 'cam_' + k, o, yaw, pitch, id='cam_' + k)
    m.use('gameplay')
    B.zone(m, 'proof', [-16, 0, -16, W + 16, D, H + 8])
    B.start(m, (30, 60, 0), id='start_1')
    B.start(m, (30, 100, 0), id='start_2')
    B.spawner(m, (W - 30, 60, 0), 180, id='spawn_1')
    B.spawner(m, (W - 30, 90, 0), 180, id='spawn_2')
    m.use('lights')
    if dark:
        B.light(m, (390, 200, 140), color=(1.0, 0.45, 0.2), radius=520.0, intensity=0.25, id='dim_1')
    else:
        for i, (x, y) in enumerate([(120, 120), (330, 120), (540, 120), (120, 320), (330, 320), (560, 320), (700, 150)]):
            B.light(m, (x, y, 140), color=(1.0, 0.86, 0.62), radius=330.0, intensity=1.7, id='light_%d' % i)
    if folder:
        m.save(folder)
    return m


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    print(build(args[0], args[1], '--dark' in sys.argv).summary())
