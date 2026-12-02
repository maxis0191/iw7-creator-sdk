r"""make_plans: writes the Forge plans of the Exchange section (the Lodestar Exchange and the Staff Stair and Dock, worker S-X, 2 Dec 2026) next to this file and the batch for a usermap.

    python make_plans.py [--usermap <folder with cp_iwz>] [--libs <plans lib dir>]

Plans (schema iw7.gamelab-plan/1, compressed time, headless; run by `forge batch --no-cache`):
  x1_doors      D17 (1500, the cage door between the stair's apron and the Exchange) and D16 (1250, from the Converter Hall): closed trace stops the hull, the purchase spends the price,
                the open trace passes, the zones are active
  x1_stairs     the staff stair walked both ways by zombies (a Post spawner to the player at the foot, the dock spawner to the player at the head), D17 open
  x1_stair_zone the four spawner places of the stair and dock reach a player on the apron
  x1_ex_a..d    the twelve spawner places of the Exchange reach a player in the south strip (three each)
  x1_buys       the SMG wall buy sells at 1500; Baker's Dozens sells once the power is on
  x1_route      the great east loop, both ways: a zombie from the Post's locker spawner reaches a player at the breaker (stair, D17, Exchange, D16, hall); a zombie from the
                Platform A east end reaches a player at the stair's head (D11, cabin, D12, hall, D16, Exchange, D17, stair)
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = r'C:/studio-data/sz/film/station/exchange/plans/lib'
UM = r'C:/studio-data/sz/film/station/exchange/um/cp_iwz'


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
    # D17: the Exchange's west wall x 2984..3000, y 3790..3910; the purchase struct on the apron side (70 from the plane), z floor + 24
    s += door_block('d17', 'x', 2992.0, 3790.0, 3910.0, -300.0, [2922.0, 3850.0, -296.0], 1500, (2930.0, 3850.0, -319.0, 0.0), 'D17')
    s += zone_expect('ex', 'exchange', 1, 'buying D17 activates the Exchange')
    # D16: from the Converter Hall's vestibule (y 3184..3200, x 3008..3184)
    s += door_block('d16', 'y', 3192.0, 3008.0, 3184.0, -300.0, [3096.0, 3122.0, -296.0], 1250, (3096.0, 3100.0, -319.0, 90.0), 'D16')
    s += zone_expect('ex2', 'exchange', 1, 'buying D16 activates the Exchange')
    return plan('x1_doors', 'X1: D17 (1500) and D16 (1250): closed, the hull stops; bought, the price is spent and the hull passes; the Exchange is active.', ['doorprobe', 'g1probe'], s)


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
    s += walk('ss', (2900.0, 3850.0, -319.0, 180.0), (2210.0, 3850.0, 1.0, 0.0), (2924.0, 3836.0, -320.0), (2110.0, 4220.0, 0.0), 80, 80, place_foot=False, place_head=False)
    return plan('x1_stairs', 'X1: the staff stair (40 treads, rise 8 run 16, 640 long for 320 of fall) walked both ways by zombies, doors open: down from the Post locker spawner (2110, 4220) to the player at the foot (2900, 3850); up from the dock spawner (2936, 3790) to the player at the head (2210, 3850).',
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


def stair_zone():
    g = [('z_dock', (2924.0, 3836.0, -320.0)), ('z_shutter', (2938.0, 3780.0, -320.0)), ('z_chase', (2950.0, 3946.0, -320.0)), ('z_soffit', (2700.0, 3850.0, 24.0))]
    return reach('x1_stair_zone', 'X1: the stair and dock, four spawner places (dock floor, shutter, north chase, soffit). A player stands on the apron (2930, 3850); two zombies from each reach him.', (2930.0, 3850.0, -319.0, 0.0), g, 60)


def exchange():
    g = [('z_trench_a', (3425.0, 3612.0, -320.0)), ('z_trench_b', (3695.0, 3376.0, -320.0)), ('z_trench_c', (3500.0, 3302.0, -320.0)), ('z_riser_s', (3695.0, 3254.0, -320.0)),
         ('z_riser_n', (3695.0, 3946.0, -320.0)), ('z_tape', (4146.0, 3700.0, -320.0)), ('z_print', (4140.0, 3940.0, -320.0)), ('z_lobby', (3100.0, 3700.0, -320.0)),
         ('z_pass', (3885.0, 3600.0, -320.0)), ('z_tray_a', (3515.0, 3720.0, -32.0)), ('z_tray_b', (3785.0, 3440.0, -32.0)), ('z_north', (3460.0, 3950.0, -320.0))]
    out = []
    for k in range(4):
        out.append(reach('x1_ex_' + 'abcd'[k], "X1: the Lodestar Exchange, part %d of 4. A player stands in the south strip by Baker's Dozens (3340, 3290); two zombies from each of three spawner places reach him." % (k + 1),
                         (3340.0, 3290.0, -319.0, 90.0), g[3 * k:3 * k + 3], 80))
    return out


def buys():
    s = [{'do': 'waves', 'on': False}, {'do': 'ignore', 'on': True}, {'do': 'doors'}, {'do': 'money', 'value': 100000}, {'do': 'call', 'fn': 'szp_setup', 'args': ['b_setup'], 's': 1}]
    s += tp(3440.0, 3254.0, -319.0, 90.0)
    s += [{'do': 'use', 'name': 'smg', 'kind': 'iw7_ump45_zml', 'near': [3440.0, 3206.0, -256.0]},
          {'do': 'expect', 'that': 'use:smg.found', 'eq': 1, 'why': 'the SMG wall buy is a stock interaction'}, {'do': 'expect', 'that': 'use:smg.spent', 'eq': 1500, 'why': 'the SMG sells at 1500'}]
    s += tp(4090.0, 2290.0, -319.0, 270.0)
    s += [{'do': 'use', 'name': 'breaker', 'kind': 'generator', 'near': [4090.0, 2236.0, -270.0], 's': 3}, {'do': 'call', 'fn': 'szp_state', 'args': ['p0'], 's': 1}]
    s += tp(3300.0, 3290.0, -319.0, 90.0)
    s += [{'do': 'use', 'name': 'bakers', 'kind': 'perk_machine_bakers', 'near': [3300.0, 3232.0, -320.0], 's': 4}, {'do': 'call', 'fn': 'szp_state', 'args': ['p1'], 's': 1},
          {'do': 'expect', 'that': 'use:bakers.found', 'eq': 1, 'why': "Baker's Dozens is where the Exchange puts it (the interaction moved with the machine)"},
          {'do': 'expect', 'that': 'use:bakers.spent', 'gt': 0, 'why': "Baker's Dozens sells once the breaker is thrown (price logged)"}]
    return plan('x1_buys', "X1: the SMG wall buy (1500) in the Exchange's south wall and Baker's Dozens (moved from the Fare Hall) sell; the power breaker is thrown first (the hall's, east section).", ['g1probe', 'szperks'], s)


def route():
    """the great east loop between the Post and Platform A, each way one whole walk (one plan each: a plan holds 600 s)"""
    f = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}, {'do': 'doors'}]
    f += tp(4090.0, 2290.0, -319.0, 270.0)
    f += [{'do': 'spawn', 'tag': 'z_post', 'at': [2110.0, 4220.0, 0.0], 'count': 2, 'place': False}, {'do': 'chase', 'tag': 'z_post', 's': 200, 'reach': 96, 'allow_partial': True},
          {'do': 'expect', 'that': 'chase:z_post.reached', 'eq': 2, 'why': 'zombies of the Post locker spawner walk the stair, D17, the Exchange, D16 and the hall to the player at the breaker (the great east loop, one way)'}]
    # the other way: Platform A east end to the player at the Post door (about 3,300 units, 90 s or more). Probe data of 2 Dec: a zombie of this walk was removed (attacker set, no damage type) at 45 s mid-flight on the
    # hall's gantry stair and the pair of a second run at 5.5 s, with their health and the navigation under them fine (nav_off under 11) and no kill volume of the map at either place; the forward walk survived 94 s. The stock
    # zombie cleanup is the suspect, so the plan marks its zombies dont_cleanup (library szx), as the boss scripts do for theirs
    r = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}, {'do': 'doors'}]
    r += tp(2210.0, 3850.0, 1.0, 0.0)
    r += [{'do': 'spawn', 'tag': 'z_plat', 'at': [2250.0, 2000.0, -320.0], 'count': 2, 'place': False}, {'do': 'call', 'fn': 'szx_nocleanup', 'args': ['z_plat'], 's': 1},
          {'do': 'chase', 'tag': 'z_plat', 's': 300, 'reach': 96, 'allow_partial': True},
          {'do': 'expect', 'that': 'chase:z_plat.reached', 'eq': 2, 'why': 'zombies of the Platform A east spawner walk D11, the cabin, D12, the hall, D16, the Exchange, D17 and up the stair to the player at the Post door (the loop, the other way, one walk)'}]
    return [plan('x1_route_fwd', 'X1: the great east loop, Post to the breaker, doors open.', ['g1probe', 'szi1'], f), plan('x1_route_rev', 'X1: the great east loop, Platform A to the Post door, one walk, zombies marked dont_cleanup.', ['g1probe', 'szi1', 'szx'], r)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--usermap', default=UM)
    ap.add_argument('--libs', default=LIBS)
    a = ap.parse_args()
    names = []
    for p in [doors(), stairs(), stair_zone()] + exchange() + [buys()] + route():
        json.dump(p, open(os.path.join(HERE, p['name'] + '.json'), 'w', encoding='utf-8'), indent=1)
        names.append(p['name'])
    batch = {'schema': 'iw7.gamelab-batch/1', 'runs': [{'name': n, 'plan': n + '.json', 'usermap': a.usermap, 'library_dir': a.libs} for n in names]}
    json.dump(batch, open(os.path.join(HERE, 'batch_exchange.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps({'plans': names}))


if __name__ == '__main__':
    main()
