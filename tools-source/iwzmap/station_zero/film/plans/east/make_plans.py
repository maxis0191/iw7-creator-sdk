r"""make_plans: writes the Forge plans of the east section (the Signal Cabin and the Converter Hall, worker S-E, 2 Dec 2026) next to this file and the batch for a usermap.

    python make_plans.py [--usermap <folder with cp_iwz>] [--libs <plans lib dir>]

Plans (schema iw7.gamelab-plan/1, compressed time, headless; run by `forge batch --no-cache`):
  ea_doors      D11 (1000), D12 (1250), D16 (1250): closed trace stops the hull, the purchase spends the price, the open trace passes, the zones are active
  ea_stairs     the cabin's flight and the hall's gantry flight walked both ways by zombies (D12 on the way: zombies from the cabin come down to a player at the hall's floor)
  ea_cab_*      the cabin's six spawner places reach a player in the cabin
  ea_hall_*     the hall's nine spawner places reach a player in the hall
  ea_buys       marksman 1500 (cabin), shotgun 1250 (hall)
  ea_power      the main power breaker used at its new place; Deadeye (cabin) and Sour Grudges (hall) sell at their prices
  ea_route      the shortest way to power: a zombie from the platform east end reaches the player at the breaker through D11, the cabin, D12 and the hall (D1 and D3 are other sections')
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = r'C:/studio-data/sz/film/station/east/plans/lib'
UM = r'C:/studio-data/sz/film/station/east/um/cp_iwz'


def plan(name, about, libs, steps):
    return {'schema': 'iw7.gamelab-plan/1', 'name': name, 'map': 'cp_iwz', 'conditions': 'quiet', 'libraries': libs, 'about': about, 'steps': steps}


def tp(x, y, z, yaw, snap=True):
    return [{'do': 'tp', 'at': [x, y, z], 'yaw': yaw, 'snap': snap}, {'do': 'wait', 's': 1}]


def door_block(tag, axis, plane, lo, hi, z, struct, price, player_in, label):
    s = []
    lanes = [lo + (hi - lo) * f for f in (0.25, 0.5, 0.75)]
    closed = [[l, plane - 40, z, l, plane + 40, z] for l in lanes] if axis == 'y' else [[plane - 40, l, z, plane + 40, l, z] for l in lanes]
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


def zone_expect(tag, zone, active=1, why=''):
    return [{'do': 'call', 'fn': 'g1_zone', 'args': ['z_' + tag, zone], 's': 1}, {'do': 'expect', 'that': 'probe:z_%s.defined' % tag, 'eq': 1, 'why': 'zone %s is a spawn volume of the map' % zone},
            {'do': 'expect', 'that': 'probe:z_%s.active' % tag, 'eq': active, 'why': why or ('zone %s active' % zone)}]


def doors():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}]
    s += door_block('d11', 'x', 2408.0, 1712.0, 1888.0, -300.0, [2338.0, 1800.0, -296.0], 1000, (2330.0, 1800.0, -319.0, 0.0), 'D11')
    s += zone_expect('cab', 'signal_cabin', 1, 'buying D11 activates the Signal Cabin')
    s += door_block('d12', 'x', 3000.0, 2216.0, 2376.0, -140.0, [2930.0, 2296.0, -136.0], 1250, (2940.0, 2296.0, -159.0, 0.0), 'D12')
    s += zone_expect('hall', 'converter_hall', 1, 'buying D12 activates the Converter Hall')
    s += door_block('d16', 'y', 3192.0, 3008.0, 3184.0, -300.0, [3096.0, 3122.0, -296.0], 1250, (3096.0, 3100.0, -319.0, 90.0), 'D16')
    s += zone_expect('ctl', 'exchange', 1, 'buying D16 activates the Exchange (S-X renamed the zone control_room)')
    return plan('ea_doors', 'EA: D11 (1000), D12 (1250) and D16 (1250): closed, the hull stops; bought, the price is spent and the hull passes; the zones are active. Struct places 70 units from the plane on the first zone side, z floor + 24.',
                ['doorprobe', 'g1probe'], s)


def walk(tag, foot, head, spawn_foot, spawn_head, s_foot, s_head, place_foot=True, place_head=True):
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
    s += walk('cab', (2440.0, 1800.0, -319.0, 0.0), (2880.0, 1790.0, -159.0, 90.0), (2490.0, 1800.0, -320.0), (2880.0, 1790.0, -160.0), 70, 70)
    # the hall's flight: foot (3096, 2760), head = D12's landing (3100, 2300, -160). Down: zombies of the cabin's north spawner walk through D12, over the landing and down; up: the hall's floor spawner climbs
    s += walk('hall', (3096.0, 2760.0, -319.0, 270.0), (3100.0, 2300.0, -159.0, 90.0), (3096.0, 3080.0, -320.0), (2600.0, 2330.0, -160.0), 55, 55, place_foot=False, place_head=False)
    return plan('ea_stairs', 'EA: the cabin flight (20 treads, rise 8 run 16, 320 long) and the hall flight (the same, along the west wall of the hall) walked both ways by zombies, doors open. The hall flight starts from the cabin: zombies of the cabin north spawner reach a player at the hall flight foot through D12, the landing and the flight (real spawners at both ends: a placed zombie takes the nearest spawner entry).',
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


def cab():
    g = [('z_ceiling', (2650.0, 2150.0, 32.0)), ('z_cupboard', (2830.0, 1742.0, -160.0)), ('z_stair', (2490.0, 1800.0, -320.0)),
         ('z_north', (2600.0, 2330.0, -160.0)), ('z_landing', (2880.0, 1790.0, -160.0)), ('z_corner', (2540.0, 2290.0, -160.0))]
    return [reach('ea_cab_a', 'EA: the Signal Cabin, part 1 of 2. A player stands at the desk (2600, 2100); two zombies from each of three spawner places reach him.', (2600.0, 2100.0, -159.0, 90.0), g[:3], 70),
            reach('ea_cab_b', 'EA: the Signal Cabin, part 2 of 2.', (2600.0, 2100.0, -159.0, 90.0), g[3:], 70)]


def hall():
    g = [('z_floor_a', (3500.0, 2420.0, -320.0)), ('z_floor_b', (4000.0, 2800.0, -320.0)), ('z_floor_c', (3850.0, 2400.0, -320.0)), ('z_trench', (3400.0, 2485.0, -320.0)),
         ('z_louvre_e', (4176.0, 2400.0, -320.0)), ('z_louvre_n', (3600.0, 2976.0, -320.0)), ('z_ceil_a', (3600.0, 2500.0, 32.0)), ('z_ceil_b', (3900.0, 2760.0, 32.0)), ('z_vest', (3096.0, 3080.0, -320.0))]
    out = []
    for k in range(3):
        out.append(reach('ea_hall_' + 'abc'[k], 'EA: the Converter Hall, part %d of 3. A player stands between the cages (3800, 2460); two zombies from each of three spawner places reach him.' % (k + 1),
                         (3800.0, 2460.0, -319.0, 90.0), g[3 * k:3 * k + 3], 70))
    return out


def buys():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 100000}, {'do': 'doors'}]
    for tag, kind, x, y, z, yaw, price, dy in (('marksman', 'iw7_m1c_zm', 2880.0, 1712.0, -160.0, 90.0, 1500, 48.0), ('shotgun', 'iw7_sonic_zmr', 3960.0, 2984.0, -320.0, 270.0, 1250, -48.0)):
        s += tp(x, y + dy, z + 1.0, yaw)
        s.append({'do': 'use', 'name': tag, 'kind': kind, 'near': [x, y + (6.0 if dy > 0 else -6.0), z + 64.0]})
        s.append({'do': 'expect', 'that': 'use:%s.found' % tag, 'eq': 1, 'why': 'the %s wall buy is a stock interaction' % tag})
        s.append({'do': 'expect', 'that': 'use:%s.spent' % tag, 'eq': price, 'why': 'the %s sells at %d' % (tag, price)})
    return plan('ea_buys', 'EA: the marksman rifle (1500, cabin landing south wall) and the shotgun (1250, hall north wall) sell at the bible prices.', ['g1probe', 'szperks'], s)


def power():
    s = [{'do': 'waves', 'on': False}, {'do': 'ignore', 'on': True}, {'do': 'doors'}, {'do': 'money', 'value': 100000}, {'do': 'call', 'fn': 'szp_setup', 'args': ['b_setup'], 's': 1}]
    s += tp(4090.0, 2290.0, -319.0, 270.0)
    s += [{'do': 'use', 'name': 'breaker', 'kind': 'generator', 'near': [4090.0, 2236.0, -270.0], 's': 3}, {'do': 'call', 'fn': 'szp_state', 'args': ['p0'], 's': 1}]
    s += tp(2900.0, 2050.0, -159.0, 0.0)
    s += [{'do': 'use', 'name': 'deadeye', 'kind': 'perk_machine_deadeye', 'near': [2968.0, 2060.0, -160.0], 's': 4}]
    s += tp(4100.0, 2900.0, -319.0, 180.0)
    s += [{'do': 'use', 'name': 'grudge', 'kind': 'perk_machine_grudge', 'near': [4160.0, 2900.0, -320.0], 's': 4}, {'do': 'call', 'fn': 'szp_state', 'args': ['p1'], 's': 1}]
    s += [{'do': 'expect', 'that': 'use:deadeye.found', 'eq': 1, 'why': 'Deadeye has a stock interaction at its new place'}, {'do': 'expect', 'that': 'use:grudge.found', 'eq': 1, 'why': 'Sour Grudges has a stock interaction at its new place'},
          {'do': 'expect', 'that': 'use:breaker.found', 'eq': 1, 'why': 'the power breaker (the generator interaction) is where the hall puts it'},
          {'do': 'expect', 'that': 'use:deadeye.spent', 'eq': 1500, 'why': 'Deadeye Dewdrops sells in the cabin at 1500 once the breaker is thrown'},
          {'do': 'expect', 'that': 'use:grudge.spent', 'eq': 2500, 'why': 'Sour Grudges sells in the hall at 2500'}]
    return plan('ea_power', 'EA: the breaker at (4090, 2236, -270) is used, then Deadeye (cabin, east wall) and Sour Grudges (hall, east wall) sell at their prices; a perk that sells proves the power is on (szp_state is logged as p0/p1).',
                ['g1probe', 'szperks'], s)


def route():
    """placed zombies die 47 to 55 s after their spawn (P1 section 10: known), so the shortest way to power is walked in legs of under 45 s each"""
    def one(name, about, player, tag, at, secs, why):
        s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}, {'do': 'doors'}]
        s += tp(*player)
        s += [{'do': 'spawn', 'tag': tag, 'at': list(at), 'count': 2, 'place': False}, {'do': 'chase', 'tag': tag, 's': secs, 'reach': 96, 'allow_partial': True},
              {'do': 'expect', 'that': 'chase:%s.reached' % tag, 'eq': 2, 'why': why}]
        return plan(name, about, ['g1probe', 'szi1'], s)
    return [one('ea_route_a', 'EA: leg 1 of the shortest way to power: zombies from the platform east end (2250, 2000) come through D11 and up the cabin flight to a player at the desk.', (2600.0, 2100.0, -159.0, 90.0),
                'z_plat', (2250.0, 2000.0, -320.0), 45, 'zombies of the platform spawner reach the player in the cabin through D11 and the flight'),
            one('ea_route_c', 'EA: leg 3: zombies from the vestibule spawner (3096, 3080) cross the hall to a player at the breaker (4090, 2290). Leg 2, the cabin to the hall foot through D12, is ea_stairs hall_down.', (4090.0, 2290.0, -319.0, 270.0),
                'z_vest', (3096.0, 3080.0, -320.0), 45, 'zombies from the vestibule reach the player at the breaker')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--usermap', default=UM)
    ap.add_argument('--libs', default=LIBS)
    a = ap.parse_args()
    names = []
    for p in [doors(), stairs()] + cab() + hall() + [buys(), power()] + route():
        json.dump(p, open(os.path.join(HERE, p['name'] + '.json'), 'w', encoding='utf-8'), indent=1)
        names.append(p['name'])
    batch = {'schema': 'iw7.gamelab-batch/1', 'runs': [{'name': n, 'plan': n + '.json', 'usermap': a.usermap, 'library_dir': a.libs} for n in names]}
    json.dump(batch, open(os.path.join(HERE, 'batch_east.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps({'plans': names}))


if __name__ == '__main__':
    main()
