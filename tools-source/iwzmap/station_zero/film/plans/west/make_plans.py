r"""make_plans: writes the Forge plans of the west section (the Breach, the Parlour and the Bellows Vault, worker S-W, 1 Dec 2026) next to this file and the batch for a usermap.

    python make_plans.py [--usermap <folder with cp_iwz>] [--libs <plans lib dir>]

Plans (schema iw7.gamelab-plan/1, compressed time, headless; run by `forge batch --no-cache`), built with the north section's helpers (door_block, walk_both, tp, plan):
  w1_doors     D6 (1250) and D10 (1500): closed trace stops the hull, the purchase spends the price, the open trace passes, the zone is active
  w1_ramp      the Breach ramp walked both ways by zombies
  w1_breach    the six spawner places of the Breach reach a player on the ramp
  w1_parlour_a/b/c   the twelve spawner places of the Parlour reach a player at the dispatch desk
  w1_vault_a/b       the eight spawner places of the Vault reach a player at the lever
  w1_buys      carbine 750 (Breach) and revolver 1000 (Parlour) sell
"""
import argparse
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = r'C:/studio-data/sz/film/station/west/plans/lib'
UM = r'C:/studio-data/sz/film/station/west/um/cp_iwz'
Z0 = 1.0
ZP = -384.0

_spec = importlib.util.spec_from_file_location('north_plans', os.path.join(HERE, '..', 'north', 'make_plans.py'))
N = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(N)
plan, tp, walk_both = N.plan, N.tp, N.walk_both


def door_block(tag, axis, plane, lo, hi, struct, price, player_in, label, z=20.0):
    """north's door check with the trace height a parameter (the Parlour and Vault floors are at -384, north's lanes ran at z 20)"""
    s = []
    lanes = [lo + (hi - lo) * f for f in (0.25, 0.5, 0.75)]
    if axis == 'y':
        closed = [[l, plane - 40, z, l, plane + 40, z] for l in lanes]
    else:
        closed = [[plane - 40, l, z, plane + 40, l, z] for l in lanes]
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
    s += door_block('d6', 'x', -1208.0, 3216.0, 3392.0, [-1138.0, 3304.0, 24.0], 1250, (-1130.0, 3304.0, Z0, 180.0), 'D6')
    s += [{'do': 'call', 'fn': 'g1_zone', 'args': ['z_breach', 'breach'], 's': 1}, {'do': 'expect', 'that': 'probe:z_breach.defined', 'eq': 1, 'why': "the Breach's zone is a spawn volume of the map"},
          {'do': 'expect', 'that': 'probe:z_breach.active', 'eq': 1, 'why': 'buying D6 activates the Breach'}]
    s += door_block('d10', 'x', -3808.0, 2654.0, 2846.0, [-3738.0, 2750.0, ZP + 24.0], 1500, (-3730.0, 2750.0, ZP + Z0, 180.0), 'D10', z=ZP + 24.0)
    s += [{'do': 'call', 'fn': 'g1_zone', 'args': ['z_vault', 'vault'], 's': 1}, {'do': 'expect', 'that': 'probe:z_vault.defined', 'eq': 1, 'why': "the Vault's zone is a spawn volume of the map"},
          {'do': 'expect', 'that': 'probe:z_vault.active', 'eq': 1, 'why': 'buying D10 activates the Vault'}]
    return plan('w1_doors', 'W1: D6 (1250) and D10 (1500): closed, the hull stops; bought, the price is spent and the hull passes; the zones are active.', ['doorprobe', 'g1probe'], s)


def ramp():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 30000}, {'do': 'doors'}]
    s += walk_both('br', (-2040.0, 3200.0, ZP + Z0, 0.0), (-1250.0, 3200.0, Z0, 180.0), (-2040.0, 3060.0, ZP + Z0), (-1236.0, 3120.0, Z0), 80, 80)
    return plan('w1_ramp', 'W1: the Breach ramp (48 treads, rise 8 run 16) walked both ways by zombies, D6 open: from the top landing down to a player at the foot, and from the foot up to a player at the top landing.',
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


def breach():
    g = [('z_chute_n', (-1700.0, 3346.0, -190.0)), ('z_cut_s', (-1500.0, 3054.0, -90.0)), ('z_roof', (-1560.0, 3200.0, 40.0)), ('z_foot_s', (-1850.0, 3070.0, -292.0)),
         ('z_foot_n', (-1850.0, 3330.0, -292.0)), ('z_top_s', (-1236.0, 3120.0, Z0))]
    return reach('w1_breach', 'W1: the Breach. A player stands on the ramp at (-1700, 3200); two zombies from each of the six spawner places reach him.', (-1700.0, 3200.0, -190.0, 90.0), g, 60)


def parlour():
    g = [('z_parq_a', (-3650.0, 2690.0, ZP + Z0)), ('z_parq_b', (-3300.0, 3300.0, ZP + Z0)), ('z_parq_c', (-2200.0, 2700.0, ZP + Z0)), ('z_parq_d', (-3500.0, 3340.0, ZP + Z0)),
         ('z_parq_e', (-2350.0, 3300.0, ZP + Z0)), ('z_ticket', (-2640.0, 2654.0, ZP + Z0)), ('z_chase_n', (-3500.0, 3346.0, ZP + Z0)), ('z_chase_w', (-3746.0, 3330.0, ZP + Z0)),
         ('z_chase_s', (-3250.0, 2654.0, ZP + Z0)), ('z_rose_a', (-3450.0, 2900.0, 60.0)), ('z_rose_b', (-3040.0, 2900.0, 60.0)), ('z_rose_c', (-2650.0, 3060.0, 60.0))]
    out = []
    for k in range(3):
        out.append(reach('w1_parlour_' + 'abc'[k], 'W1: the Parlour, part %d of 3. A player stands by the dispatch desk at (-2950, 2840); two zombies from each of four spawner places reach him.' % (k + 1),
                         (-2950.0, 2840.0, ZP + Z0, 90.0), g[4 * k:4 * k + 4], 70))
    return out


def vault():
    g = [('z_intake', (-4620.0, 2740.0, ZP + Z0)), ('z_sw', (-4700.0, 2480.0, ZP + Z0)), ('z_ne', (-4150.0, 3380.0, ZP + Z0)), ('z_nw', (-4800.0, 3380.0, ZP + Z0)),
         ('z_chase_n', (-4700.0, 3546.0, ZP + Z0)), ('z_tube', (-4946.0, 3470.0, ZP + Z0)), ('z_chase_w', (-4946.0, 2600.0, ZP + Z0)), ('z_duct', (-4300.0, 3150.0, 250.0))]
    out = []
    for k in range(2):
        out.append(reach('w1_vault_' + 'ab'[k], 'W1: the Bellows Vault, part %d of 2. A player stands at the lever at (-4250, 2480); two zombies from each of four spawner places reach him.' % (k + 1),
                         (-4250.0, 2480.0, ZP + Z0, 90.0), g[4 * k:4 * k + 4], 70))
    return out


def buys():
    s = [{'do': 'waves', 'on': False}, {'do': 'money', 'value': 100000}, {'do': 'doors'}]
    for tag, kind, x, y, z, yaw, price in (('carbine', 'iw7_m1c_zm', -1450.0, 3000.0, -93.0, 90.0, 750), ('revolver', 'iw7_revolver_zm', -3290.0, 2600.0, ZP, 90.0, 1000)):
        s += tp(x, y + 48.0, z + 1.0, yaw)
        s.append({'do': 'use', 'name': tag, 'kind': kind, 'near': [x, y, z + 64.0]})
        s.append({'do': 'expect', 'that': 'use:%s.found' % tag, 'eq': 1, 'why': 'the %s wall buy is a stock interaction' % tag})
        s.append({'do': 'expect', 'that': 'use:%s.spent' % tag, 'eq': price, 'why': 'the %s sells at %d' % (tag, price)})
    return plan('w1_buys', 'W1: the two wall buys of the west section sell at the bible prices: carbine 750 (Breach top landing) and revolver 1000 (Parlour south wall).', ['g1probe', 'szperks'], s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--usermap', default=UM)
    ap.add_argument('--libs', default=LIBS)
    a = ap.parse_args()
    names = []
    for p in [doors(), ramp(), breach()] + parlour() + vault() + [buys()]:
        json.dump(p, open(os.path.join(HERE, p['name'] + '.json'), 'w', encoding='utf-8'), indent=1)
        names.append(p['name'])
    batch = {'schema': 'iw7.gamelab-batch/1', 'runs': [{'name': n, 'plan': n + '.json', 'usermap': a.usermap, 'library_dir': a.libs} for n in names]}
    json.dump(batch, open(os.path.join(HERE, 'batch_west.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps({'plans': names}))


if __name__ == '__main__':
    main()
