r"""make_plans: writes the Forge plans of the north section (the Transit Police Post and the Cordon, worker S-N, 1 Dec 2026) next to this file and the batch for a usermap.

    python make_plans.py [--usermap <folder with cp_iwz>] [--libs <plans lib dir>]

Plans (schema iw7.gamelab-plan/1, compressed time, headless; run by `forge batch --no-cache`):
  n1_doors     D1, D2, D5: closed trace stops the hull, the purchase spends the price (750, 750, 1000), the open trace passes, the zone is active
  n1_stairs    D1's and D2's flights walked both ways by zombies (player at the foot, zombies at the head; player at the head, zombies at the foot) with the doors open
  n1_post      the Post's spawners reach a player in the Post (cell vent, south vent, two ceiling hatches, locker end, lobby drain)
  n1_cordon    the Cordon's twelve spawners reach a player on the plaza
  n1_buys      the four wall buys sell at their prices: pistol 500, carbine 500 (Cordon), rifle 1500, shotgun 1000 (Post)
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = r'C:/studio-data/sz/film/station/north/plans/lib'
UM = r'C:/studio-data/sz/film/station/north/um/cp_iwz'
Z0 = 1.0


def plan(name, about, libs, steps):
    return {'schema': 'iw7.gamelab-plan/1', 'name': name, 'map': 'cp_iwz', 'conditions': 'quiet', 'libraries': libs, 'about': about, 'steps': steps}


def tp(x, y, z, yaw, snap=True):
    return [{'do': 'tp', 'at': [x, y, z], 'yaw': yaw, 'snap': snap}, {'do': 'wait', 's': 1}]


def door_block(tag, axis, plane, lo, hi, struct, price, player_in, label):
    """a door check: closed trace across the plane at three lanes, the purchase, the open trace"""
    s = []
    lanes = [lo + (hi - lo) * f for f in (0.25, 0.5, 0.75)]
    if axis == 'y':
        closed = [[l, plane - 40, 20, l, plane + 40, 20] for l in lanes]
    else:
        closed = [[plane - 40, l, 20, plane + 40, l, 20] for l in lanes]
    s += tp(*player_in)
    s.append({'do': 'trace', 'name': '%s_closed' % tag, 'hull': True, 'points': closed})
    for i in range(3):
        s.append({'do': 'expect', 'that': 'trace:%s_closed_%d.hit' % (tag, i), 'eq': 1, 'why': 'closed %s stops the hull (lane %d)' % (label, i)})
    s.append({'do': 'use', 'name': '%s_buy' % tag, 'kind': 'debris_%d' % price, 'near': struct})
    s.append({'do': 'expect', 'that': 'use:%s_buy.found' % tag, 'eq': 1, 'why': '%s has a purchase struct' % label})
    s.append({'do': 'expect', 'that': 'use:%s_buy.spent' % tag, 'eq': price, 'why': '%s costs %d' % (label, price)})
    s.append({'do': 'wait', 's': 1})
    s.append({'do': 'trace', 'name': '%s_open' % tag, 'hull': True, 'points': closed})
    for i in range(3):
        s.append({'do': 'expect', 'that': 'trace:%s_open_%d.hit' % (tag, i), 'eq': 0, 'why': 'bought %s lets the hull through (lane %d)' % (label, i)})
    return s


def doors():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}]
    # D5: the Fare Hall's annex <-> the Post (west wall x 984..1000 at y 3700..3892)
    s += door_block('d5', 'x', 992.0, 3700.0, 3892.0, [922.0, 3796.0, 24.0], 1000, (930.0, 3796.0, Z0, 0.0), 'D5')
    s += [{'do': 'call', 'fn': 'g1_zone', 'args': ['z_post', 'police_post'], 's': 1}, {'do': 'expect', 'that': 'probe:z_post.defined', 'eq': 1, 'why': "the Post's zone is a spawn volume of the map"},
          {'do': 'expect', 'that': 'probe:z_post.active', 'eq': 1, 'why': 'buying D5 activates the Post'}]
    # D1: Fare Hall <-> Cordon (north wall y 4584..4600 at x -304..112); D2: Cordon <-> Post (x 1400..1592)
    s += door_block('d1', 'y', 4592.0, -304.0, 112.0, [-96.0, 4522.0, 24.0], 750, (-96.0, 4500.0, Z0, 90.0), 'D1')
    s += door_block('d2', 'y', 4592.0, 1400.0, 1592.0, [1496.0, 4522.0, 24.0], 750, (1496.0, 4500.0, Z0, 90.0), 'D2')
    s += [{'do': 'call', 'fn': 'g1_zone', 'args': ['z_cord', 'cordon'], 's': 1}, {'do': 'expect', 'that': 'probe:z_cord.defined', 'eq': 1, 'why': "the Cordon's zone is a spawn volume of the map"},
          {'do': 'expect', 'that': 'probe:z_cord.active', 'eq': 1, 'why': 'buying D1 and D2 activates the Cordon'}]
    return plan('n1_doors', 'N1: D5 (1000), D1 (750) and D2 (750): closed, the hull stops; bought, the price is spent and the hull passes; the zones are active. '
                'Struct places are 70 units either side of the plane at z 24.', ['doorprobe', 'g1probe'], s)


def walk_both(tag, foot, head, spawn_foot, spawn_head, s_foot, s_head, place_foot=True, place_head=True):
    """zombies at the head come down to a player at the foot, then zombies at the foot climb up to a player at the head"""
    s = []
    s += tp(*foot)
    s.append({'do': 'spawn', 'tag': tag + '_down', 'at': list(spawn_head), 'count': 2, 'place': place_head})
    s.append({'do': 'chase', 'tag': tag + '_down', 's': s_head, 'reach': 96, 'allow_partial': True})
    s.append({'do': 'expect', 'that': 'chase:%s_down.reached' % tag, 'eq': 2, 'why': '%s: two zombies from the head come down the flight to the player at the foot' % tag})
    s.append({'do': 'kill', 'tag': tag + '_down'})
    s += tp(*head)
    s.append({'do': 'spawn', 'tag': tag + '_up', 'at': list(spawn_foot), 'count': 2, 'place': place_foot})
    s.append({'do': 'chase', 'tag': tag + '_up', 's': s_foot, 'reach': 96, 'allow_partial': True})
    s.append({'do': 'expect', 'that': 'chase:%s_up.reached' % tag, 'eq': 2, 'why': '%s: two zombies from the foot climb the flight to the player at the head' % tag})
    s.append({'do': 'kill', 'tag': tag + '_up'})
    return s


def stairs():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}, {'do': 'doors'}]
    s += walk_both('d1', (-96.0, 4540.0, Z0, 90.0), (-96.0, 5090.0, 193.0, 270.0), (-96.0, 4620.0, Z0), (150.0, 5520.0, 193.0), 70, 90, place_head=False)
    s += walk_both('d2', (1496.0, 4540.0, Z0, 90.0), (1496.0, 5090.0, 193.0, 270.0), (1090.0, 3760.0, Z0), (1496.0, 5110.0, 193.0), 90, 70, place_foot=False)
    return plan('n1_stairs', 'N1: the two flights (24 treads, rise 8 run 16, 384 long for 192 of fall) walked both ways by zombies, doors open (head side: D1 from the plaza spawner at (150, 5520), D2 from the Post lobby spawner through D2; a placed zombie takes the entry animation, the canopy and hatch ceiling spawners drop it through the floor, so those two flights use real spawners): D1 (x -304..112) and D2 (x 1400..1592).',
                ['g1probe', 'szi1'], s)


def reach(name, about, player, groups, secs=70):
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}, {'do': 'doors'}]
    s += tp(*player)
    for tag, at in groups:
        s.append({'do': 'spawn', 'tag': tag, 'at': list(at), 'count': 2, 'place': False})
        s.append({'do': 'chase', 'tag': tag, 's': secs, 'reach': 96, 'allow_partial': True})
    for tag, at in groups:
        s.append({'do': 'expect', 'that': 'chase:%s.reached' % tag, 'eq': 2, 'why': 'zombies from %s reach the player' % tag})
    return plan(name, about, ['g1probe', 'szi1'], s)


def post():
    g = [('z_cell', (2130.0, 4400.0, Z0)), ('z_vent_s', (1880.0, 3670.0, Z0)), ('z_hatch_lobby', (1200.0, 4150.0, 256.0)), ('z_hatch_duty', (1720.0, 3900.0, 256.0)),
         ('z_locker', (2110.0, 4220.0, Z0)), ('z_drain', (1090.0, 3760.0, Z0))]
    return reach('n1_post', 'N1: the Post. A player stands in the duty room at (1560, 4020); two zombies from each of the six spawner places reach him.', (1560.0, 4020.0, Z0, 180.0), g, 60)


def cordon():
    g = [('z_slab_w', (-1150.0, 5500.0, 193.0)), ('z_slab_m', (150.0, 5520.0, 193.0)), ('z_slab_e', (1750.0, 5510.0, 193.0)), ('z_grate_a', (-300.0, 5700.0, 193.0)),
         ('z_grate_b', (1300.0, 5720.0, 193.0)), ('z_tent_b', (-1130.0, 5130.0, 193.0)), ('z_tent_a', (1290.0, 5300.0, 193.0)), ('z_canopy', (-96.0, 5040.0, 352.0)),
         ('z_van', (640.0, 5690.0, 193.0)), ('z_hoarding', (2000.0, 5600.0, 193.0)), ('z_vent_w', (-1330.0, 5200.0, 193.0)), ('z_vent_n', (900.0, 5730.0, 193.0))]
    out = []
    for k in range(3):
        out.append(reach('n1_cordon_' + 'abc'[k], 'N1: the Cordon, part %d of 3 (a plan holds 600 s). A player stands on the plaza at (300, 5250); two zombies from each of four spawner places reach him.' % (k + 1),
                         (300.0, 5250.0, 193.0, 90.0), g[4 * k:4 * k + 4], 70))
    return out


def buys():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 100000}, {'do': 'doors'}]
    for tag, kind, x, y, z, yaw, price in (('pistol', 'iw7_revolver_zm', -760.0, 4606.0, 192.0, 270.0, 500), ('carbine', 'iw7_m1c_zm', 620.0, 4606.0, 192.0, 270.0, 500),
                                           ('rifle', 'iw7_m4_zm', 1620.0, 3622.0, 0.0, 90.0, 1500), ('shotgun', 'iw7_sonic_zmr', 1740.0, 3622.0, 0.0, 90.0, 1000)):
        s += tp(x, y + 48.0, z + 1.0, yaw)
        s.append({'do': 'use', 'name': tag, 'kind': kind, 'near': [x, y, z + 64.0]})
        s.append({'do': 'expect', 'that': 'use:%s.found' % tag, 'eq': 1, 'why': 'the %s wall buy is a stock interaction' % tag})
        s.append({'do': 'expect', 'that': 'use:%s.spent' % tag, 'eq': price, 'why': 'the %s sells at %d' % (tag, price)})
    return plan('n1_buys', 'N1: the four wall buys of the north section sell at the bible prices: pistol 500 and carbine 500 on the Cordon facade, rifle 1500 and shotgun 1000 in the Post armoury.',
                ['g1probe', 'szperks'], s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--usermap', default=UM)
    ap.add_argument('--libs', default=LIBS)
    a = ap.parse_args()
    names = []
    for p in [doors(), stairs(), post()] + cordon() + [buys()]:
        json.dump(p, open(os.path.join(HERE, p['name'] + '.json'), 'w', encoding='utf-8'), indent=1)
        names.append(p['name'])
    batch = {'schema': 'iw7.gamelab-batch/1', 'runs': [{'name': n, 'plan': n + '.json', 'usermap': a.usermap, 'library_dir': a.libs} for n in names]}
    json.dump(batch, open(os.path.join(HERE, 'batch_north.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps({'plans': names}))


if __name__ == '__main__':
    main()
