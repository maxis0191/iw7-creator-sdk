r"""make_plans: writes the Forge plans of the Boneyard and Shelter 7 (worker S-Y, 1 Dec 2026) next to this file and the batch for a usermap.

    python make_plans.py [--usermap <folder with cp_iwz>] [--libs <plans lib dir>]

Plans (schema iw7.gamelab-plan/1, compressed time, headless; run by `forge batch --no-cache`), built with the west section's helpers (door_block, reach):
  by_doors    D7 (1250, Arcade to Shelter 7), D8 (1250, Platform A West to the Boneyard), D9 (1250, the Boneyard to the Parlour): closed trace stops the hull, the purchase spends the price,
              the open trace passes, the zone is active
  by_walk     zombies walk each door both ways (D8 along the dead track, D9 through the Zero Kings' hole, D7 down the stair)
  by_reach_a/b  the ten spawner places of the Boneyard reach a player (the strip and the elbow, then the camp)
  by_reach_c/d  the ten spawner places of Shelter 7 reach a player at the lobby
  by_buys     shotgun 1000 (the camp's east wall), heavy shotgun 1500 (Shelter 7's west wall), Sour Grudges found
"""
import argparse
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = r'C:/studio-data/sz/film/station/boneyard/plans/lib'
UM = r'C:/studio-data/sz/film/station/boneyard/um/cp_iwz'
Z0 = 1.0
FB = -384.0          # the Boneyard's floor
FS = -96.0           # Shelter 7's floor

_spec = importlib.util.spec_from_file_location('west_plans', os.path.join(HERE, '..', 'west', 'make_plans.py'))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)
plan, tp, door_block, reach = W.plan, W.tp, W.door_block, W.reach


def doors():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}]
    s += door_block('d8', 'x', -2408.0, 1392.0, 1584.0, [-2338.0, 1488.0, FB + 24.0], 1250, (-2330.0, 1488.0, FB + Z0, 180.0), 'D8', z=FB + 24.0)
    s += [{'do': 'call', 'fn': 'g1_zone', 'args': ['z_boneyard', 'boneyard'], 's': 1}, {'do': 'expect', 'that': 'probe:z_boneyard.defined', 'eq': 1, 'why': "the Boneyard's zone is a spawn volume of the map"},
          {'do': 'expect', 'that': 'probe:z_boneyard.active', 'eq': 1, 'why': 'buying D8 activates the Boneyard'}]
    s += door_block('d9', 'y', 2592.0, -3640.0, -3528.0, [-3584.0, 2650.0, FB + 24.0], 1250, (-3584.0, 2660.0, FB + Z0, 270.0), 'D9', z=FB + 24.0)
    s += door_block('d7', 'x', -2992.0, 3836.0, 3964.0, [-2930.0, 3900.0, 24.0], 1250, (-2925.0, 3900.0, Z0, 180.0), 'D7', z=24.0)
    s += [{'do': 'call', 'fn': 'g1_zone', 'args': ['z_shelter7', 'shelter7'], 's': 1}, {'do': 'expect', 'that': 'probe:z_shelter7.defined', 'eq': 1, 'why': "Shelter 7's zone is a spawn volume of the map"},
          {'do': 'expect', 'that': 'probe:z_shelter7.active', 'eq': 1, 'why': 'buying D7 activates Shelter 7'}]
    return plan('by_doors', 'S-Y: D7, D8 and D9 (1250 each): closed, the hull stops; bought, the price is spent and the hull passes; the zones are active.', ['doorprobe', 'g1probe'], s)


def walk():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}, {'do': 'doors'}]
    for tag, a, b, sa, sb, why in (
            ('d8', (-2290.0, 1488.0, FB + Z0, 180.0), (-2760.0, 1488.0, FB + Z0, 0.0), (-2200.0, 1488.0, FB + Z0), (-3000.0, 1300.0, FB + Z0), 'D8 (the portal)'),
            ('d9', (-3584.0, 2700.0, FB + Z0, 270.0), (-3584.0, 2450.0, FB + Z0, 90.0), (-3650.0, 2690.0, FB + Z0), (-3700.0, 2150.0, FB + Z0), 'D9 (the hole)'),
            ('d7', (-2900.0, 3900.0, Z0, 180.0), (-3350.0, 3900.0, FS + Z0, 0.0), (-2800.0, 3900.0, Z0), (-3350.0, 3800.0, FS + Z0), 'D7 (the stair)')):
        s += tp(*a)
        s.append({'do': 'spawn', 'tag': tag + '_in', 'at': list(sb[:3]), 'count': 2, 'place': False})
        s.append({'do': 'chase', 'tag': tag + '_in', 's': 45, 'reach': 96, 'allow_partial': True})
        s.append({'do': 'expect', 'that': 'chase:%s_in.reached' % tag, 'eq': 2, 'why': '%s: two zombies from the far side come through to the player' % why})
        s.append({'do': 'kill', 'tag': tag + '_in'})
        s += tp(*b)
        s.append({'do': 'spawn', 'tag': tag + '_out', 'at': list(sa[:3]), 'count': 2, 'place': False})
        s.append({'do': 'chase', 'tag': tag + '_out', 's': 45, 'reach': 96, 'allow_partial': True})
        s.append({'do': 'expect', 'that': 'chase:%s_out.reached' % tag, 'eq': 2, 'why': '%s: two zombies from the near side go through to the player' % why})
        s.append({'do': 'kill', 'tag': tag + '_out'})
    return plan('by_walk', 'S-Y: D7, D8 and D9 open; zombies walk each of them both ways (the dead track from the platform pit, the hole to the Parlour, the stair of Shelter 7).', ['g1probe', 'szi1'], s)


def boneyard():
    ga = [('z_track_a', (-2760.0, 1488.0, FB + Z0)), ('z_strip_s', (-2960.0, 1300.0, FB + Z0)), ('z_roof', (-2900.0, 1262.0, -190.0)), ('z_car_w', (-3560.0, 1380.0, FB + Z0)),
          ('z_car_e', (-3110.0, 1500.0, FB + Z0))]
    gb = [('z_camp_a', (-3700.0, 1830.0, FB + Z0)), ('z_camp_b', (-3150.0, 2420.0, FB + Z0)), ('z_wall_w', (-3746.0, 2150.0, FB + Z0)), ('z_wall_e', (-3054.0, 2030.0, FB + Z0)),
          ('z_wall_n', (-3180.0, 2530.0, FB + Z0))]
    return [reach('by_reach_a', 'S-Y: the Boneyard, strip and elbow. A player stands at the paint shop at (-3300, 1640); two zombies from each of five spawner places reach him.', (-3300.0, 1640.0, FB + Z0, 270.0), ga, 45),
            reach('by_reach_b', 'S-Y: the Boneyard, camp. A player stands at the elbow beside the carriage at (-3300, 1330); two zombies from each of five spawner places reach him.', (-3300.0, 1330.0, FB + Z0, 90.0), gb, 45)]


def shelter():
    ga = [('z_vent_a', (-3500.0, 4150.0, 80.0)), ('z_vent_b', (-3300.0, 4450.0, 80.0)), ('z_vent_c', (-3650.0, 4560.0, 80.0)), ('z_bunk_a', (-3700.0, 4480.0, FS + Z0)), ('z_bunk_b', (-3140.0, 4300.0, FS + Z0))]
    gb = [('z_bunk_c', (-3700.0, 4060.0, FS + Z0)), ('z_bunk_d', (-3140.0, 4120.0, FS + Z0)), ('z_hatch', (-3700.0, 4590.0, FS + Z0)), ('z_wall_w', (-3746.0, 4340.0, FS + Z0)), ('z_wall_e', (-3054.0, 4540.0, FS + Z0))]
    return [reach('by_reach_c', 'S-Y: Shelter 7, part 1 of 2. A player stands in the lobby at (-3400, 3830); two zombies from each of five spawner places reach him.', (-3400.0, 3830.0, FS + Z0, 90.0), ga, 45),
            reach('by_reach_d', 'S-Y: Shelter 7, part 2 of 2. A player stands in the lobby at (-3400, 3830); two zombies from each of five spawner places reach him.', (-3400.0, 3830.0, FS + Z0, 90.0), gb, 45)]


def buys_heavy():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 100000}, {'do': 'doors'}]
    x, y, z = -3794.0, 3830.0, FS
    s += tp(x + 48.0, y, z + 1.0, 0.0)
    s.append({'do': 'use', 'name': 'heavy_shotgun', 'kind': 'iw7_sonic_zmr', 'near': [x, y, z + 64.0]})
    s.append({'do': 'expect', 'that': 'use:heavy_shotgun.found', 'eq': 1, 'why': 'the heavy shotgun wall buy is a stock interaction'})
    s.append({'do': 'expect', 'that': 'use:heavy_shotgun.spent', 'eq': 1500, 'why': 'the heavy shotgun sells at 1500'})
    return plan('by_buys_b', 'S-Y: the heavy shotgun of Shelter 7 sells at 1500 (own plan: the camp shotgun is the same stock weapon, a second buy of it is an ammo refill).', ['g1probe', 'szperks'], s)


def buys():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 100000}, {'do': 'doors'}]
    for tag, kind, x, y, z, yaw, price, dx, dy in (('shotgun', 'iw7_sonic_zmr', -3006.0, 1800.0, FB, 180.0, 1000, -48.0, 0.0),):
        s += tp(x + dx, y + dy, z + 1.0, yaw)
        s.append({'do': 'use', 'name': tag, 'kind': kind, 'near': [x, y, z + 64.0]})
        s.append({'do': 'expect', 'that': 'use:%s.found' % tag, 'eq': 1, 'why': 'the %s wall buy is a stock interaction' % tag})
        s.append({'do': 'expect', 'that': 'use:%s.spent' % tag, 'eq': price, 'why': 'the %s sells at %d' % (tag, price)})
    s += tp(-3100.0, 2200.0, FB + Z0, 180.0)
    s.append({'do': 'use', 'name': 'grudges', 'kind': 'perk_machine_grudge', 'near': [-3040.0, 2200.0, FB + 40.0]})
    s.append({'do': 'expect', 'that': 'use:grudges.found', 'eq': 1, 'why': 'Sour Grudges stands in the Boneyard camp (the machine moved from the Converter Hall)'})
    return plan('by_buys', 'S-Y: the camp shotgun sells at 1000, the heavy shotgun of Shelter 7 at 1500 (stand-in class: the stock shotgun), and the Sour Grudges machine is an interaction of the camp.',
                ['g1probe', 'szperks'], s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--usermap', default=UM)
    ap.add_argument('--libs', default=LIBS)
    a = ap.parse_args()
    names = []
    for p in [doors(), walk()] + boneyard() + shelter() + [buys(), buys_heavy()]:
        json.dump(p, open(os.path.join(HERE, p['name'] + '.json'), 'w', encoding='utf-8'), indent=1)
        names.append(p['name'])
    batch = {'schema': 'iw7.gamelab-batch/1', 'runs': [{'name': n, 'plan': n + '.json', 'usermap': a.usermap, 'library_dir': a.libs} for n in names]}
    json.dump(batch, open(os.path.join(HERE, 'batch_boneyard.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps({'plans': names}))


if __name__ == '__main__':
    main()
