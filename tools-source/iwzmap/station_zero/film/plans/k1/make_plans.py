"""K1 (3 Dec 2026): one chase plan per spawner added for the design conformance (82/82), one spawner place per plan (ledger gamelab-plan-spawned-zombies-die-mid-chase).
Run: python make_plans.py <out_dir>. Each plan: waves off, a player on the nav of the zone, two zombies from the new spawner, they must reach him.
Coordinates are the document's (conf1 build, 3 Dec 2026): spawner (x, y, z) at floor + 1 (ceiling spawners: their own z)."""
import json, os, sys

out = sys.argv[1]
# name, zone note, player (x, y, z, yaw), spawner (x, y, z), chase seconds, opening steps ('doors' when the zone is behind a door), extra libs
P = [
    ('k1_post_hatch_lockers', 'Transit Police Post: ceiling tile over the locker aisle', (1560, 4020, 1, 180), (1960, 4100, 256), 60, ['doors']),
    ('k1_post_hatch_counter', 'Transit Police Post: ceiling tile over the lobby', (1560, 4020, 1, 180), (1250, 3960, 256), 60, ['doors']),
    ('k1_post_vent_w', 'Transit Police Post: the lobby west wall vent', (1560, 4020, 1, 180), (1054, 4250, 1), 60, ['doors']),
    ('k1_post_vent_s2', 'Transit Police Post: the second south wall vent', (1560, 4020, 1, 180), (2040, 3670, 1), 60, ['doors']),
    ('k1_arcade_panel_1', 'Underpass Arcade: ceiling panel spawner (-1472, 4064)', (-2100, 3960, 1, 0), (-1472, 4064, 244), 70, ['doors', 'arcade']),
    ('k1_arcade_panel_2', 'Underpass Arcade: ceiling panel spawner (-2720, 4064)', (-2100, 3960, 1, 180), (-2720, 4064, 244), 70, ['doors', 'arcade']),
    ('k1_conv_trench_b', 'Converter Hall: the trench\'s east mouth', (3800, 2460, -319, 90), (3990, 2485, -320), 70, ['doors']),
    ('k1_barn_floor_w', 'Car Barn: the wheel bay floor', (4700, 1500, -319, 180), (3950, 1550, -320), 70, ['doors']),
    ('k1_barn_ceiling_2', 'Car Barn: the third roof light', (4700, 1500, -319, 180), (4250, 1650, -192), 70, ['doors']),
    ('k1_plat_ballast_3', 'Platform A West: pit ballast heap x -2050 to the deck above well_w', (-1700, 1850, -319, 90), (-2050, 1300, -383), 80, []),
    ('k1_plat_ballast_4', 'Platform A West: pit ballast heap x -2200 to the deck above well_w', (-1700, 1850, -319, 90), (-2200, 1300, -383), 80, []),
    ('k1_plat_vent_3', 'Platform A West: north wall vent x -2300', (-500, 2380, -319, 90), (-2300, 2352, -319), 80, []),
    ('k1_plat_vent_4', 'Platform A West: north wall vent x -250', (-1700, 2250, -319, 0), (-250, 2352, -319), 80, []),
]
for name, about, (px, py, pz, yaw), (sx, sy, sz), s, pre in P:
    tag = 'z_' + name[3:]
    steps = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}]
    if 'doors' in pre:
        steps.append({'do': 'doors'})
    steps += [{'do': 'tp', 'at': [px, py, pz], 'yaw': yaw}, {'do': 'wait', 's': 1}, {'do': 'tp', 'at': [px, py, pz], 'yaw': yaw, 'snap': True}, {'do': 'wait', 's': 1},
              {'do': 'spawn', 'tag': tag, 'at': [sx, sy, sz], 'count': 2, 'place': False}, {'do': 'chase', 'tag': tag, 's': s, 'reach': 96, 'allow_partial': True},
              {'do': 'expect', 'that': 'chase:%s.reached' % tag, 'why': 'zombies from the new spawner reach the player (%s)' % about, 'eq': 2}]
    p = {'schema': 'iw7.gamelab-plan/1', 'name': name, 'map': 'cp_iwz', 'conditions': 'quiet', 'libraries': ['g1probe', 'szi1'], 'about': 'K1 conformance: ' + about, 'steps': steps}
    json.dump(p, open(os.path.join(out, name + '.json'), 'w'))
print(' '.join(x[0] for x in P))
