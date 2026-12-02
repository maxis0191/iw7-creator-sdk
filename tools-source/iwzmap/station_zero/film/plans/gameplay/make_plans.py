r"""make_plans: the Forge plans of the gameplay contents (worker G, 2 Dec 2026) and their batch, next to this file.

    python make_plans.py [--usermap <folder with cp_iwz>] [--libs <plans lib dir>]
    forge batch <this folder>/batch_gameplay.json --no-cache

gp_wheels   the wheel starts in the Fare Hall (the bible's first position), the map holds seven wheel positions, and the stock wheel moves to each of them in turn (the way the stock
            code moves it after its rolls: interaction_magicwheel _id_BC3E): the active wheel stands in that zone at that place
gp_spin     one spin works at the two new positions (Car Barn, Sump): the wheel is found, a roll costs 950, a weapon is given
gp_quickies Quickies (the NEW machine in the Car Barn) is bought once the power is on: found, 3000 spent, the perk is held and gives the fast-reload flag
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = ['g1probe', 'szi1', 'szgp']
WHEELS = [('ticket_hall', 380, 3300, 'Fare Hall'), ('arcade', -2554, 4460, 'Copy Stop'), ('shelter7', -3400, 3724, 'Shelter 7'), ('platform_a', 600, 2380, 'Platform A East'),
          ('car_barn', 5270, 1560, 'Car Barn'), ('sump', 4560, 40, 'the Sump'), ('parlour', -3250, 3382, 'the Parlour')]


def plan(name, about, steps, libs=None):
    return {'schema': 'iw7.gamelab-plan/1', 'name': name, 'map': 'cp_iwz', 'conditions': 'quiet', 'libraries': libs or LIBS, 'about': about, 'steps': steps}


def wheels():
    st = [{'do': 'waves', 'on': False}, {'do': 'ignore', 'on': True}, {'do': 'call', 'fn': 'gp_wheel', 'args': ['w0'], 's': 1},
          {'do': 'expect', 'that': 'probe:w0.active', 'eq': 'ticket_hall', 'why': 'the wheel of the first minute is in the Fare Hall (bible 02-WORLD.md section 5)'},
          {'do': 'expect', 'that': 'probe:w0.wheels', 'eq': 7, 'why': 'seven wheel positions on the map'}]
    for zone, x, y, label in WHEELS:
        n = 'to_' + zone
        st += [{'do': 'call', 'fn': 'i1_wheel_to', 'args': ['mv_' + zone, zone], 's': 5}, {'do': 'wait', 's': 6}, {'do': 'call', 'fn': 'gp_wheel', 'args': [n], 's': 1},
               {'do': 'expect', 'that': 'probe:%s.active' % n, 'eq': zone, 'why': 'the stock wheel moved to %s (%s)' % (zone, label)},
               {'do': 'expect', 'that': 'probe:%s.x' % n, 'near': x, 'tol': 40, 'why': '%s: x %d' % (label, x)},
               {'do': 'expect', 'that': 'probe:%s.y' % n, 'near': y, 'tol': 40, 'why': '%s: y %d' % (label, y)}]
    return plan('gp_wheels', 'GAMEPLAY: the wheel starts in the Fare Hall; seven positions; the stock wheel moves to each and stands at its place', st)


def spin():
    st = [{'do': 'waves', 'on': False}, {'do': 'ignore', 'on': True}, {'do': 'money', 'value': 30000}]
    for zone, x, y, yaw, stand in (('car_barn', 5270, 1560, 90, (5220, 1560, -319)), ('sump', 4560, 40, 90, (4510, 40, -383))):
        st += [{'do': 'call', 'fn': 'i1_wheel_to', 'args': ['mv_' + zone, zone], 's': 5}, {'do': 'wait', 's': 6}, {'do': 'call', 'fn': 'gp_wheel', 'args': ['to_' + zone], 's': 1},
               {'do': 'take', 'give': 'iw7_fhr_zm'}, {'do': 'money', 'value': 30000},
               {'do': 'tp', 'at': list(stand), 'yaw': 0, 'snap': True}, {'do': 'wait', 's': 1},
               {'do': 'use', 'name': 'wheel_' + zone, 'kind': 'magic_wheel', 'near': [x, y, stand[2] + 40], 's': 9, 'again': 1},
               {'do': 'expect', 'that': 'probe:to_%s.active' % zone, 'eq': zone, 'why': 'the wheel is active in ' + zone},
               {'do': 'expect', 'that': 'use:wheel_%s.found' % zone, 'eq': 1, 'why': 'the wheel is found at its place'},
               {'do': 'expect', 'that': 'use:wheel_%s.spent' % zone, 'eq': 950, 'why': 'a roll costs 950'},
               {'do': 'expect', 'that': 'use:wheel_%s.weapons1' % zone, 'gt': '@use:wheel_%s.weapons0' % zone, 'why': 'the roll gave a weapon'}]
    return plan('gp_spin', 'GAMEPLAY: one spin at each new wheel position (Car Barn, Sump)', st)


def quickies():
    st = [{'do': 'waves', 'on': False}, {'do': 'ignore', 'on': True}, {'do': 'money', 'value': 100000},
          {'do': 'call', 'fn': 'szp_setup', 'args': ['q_setup'], 's': 1},
          {'do': 'call', 'fn': 'sz_power_direct', 'args': ['power', 20], 's': 1},
          {'do': 'call', 'fn': 'gp_perk', 'args': ['q_pre', 'perk_machine_flash'], 's': 1},
          {'do': 'tp', 'at': [4000, 2116, -319], 'yaw': 90, 'snap': True}, {'do': 'wait', 's': 1},
          {'do': 'use', 'name': 'quickies', 'kind': 'perk_machine_flash', 'near': [4000, 2166, -320], 's': 4},
          {'do': 'call', 'fn': 'gp_perk', 'args': ['q_post', 'perk_machine_flash'], 's': 1},
          {'do': 'expect', 'that': 'probe:power.power', 'eq': 1, 'why': 'the power is on (Quickies is gated by it)'},
          {'do': 'expect', 'that': 'probe:q_pre.has', 'eq': 0, 'why': 'not held before the purchase'},
          {'do': 'expect', 'that': 'use:quickies.found', 'eq': 1, 'why': 'the machine is an interaction of the Car Barn'},
          {'do': 'expect', 'that': 'use:quickies.spent', 'eq': 3000, 'why': 'Quickies sells at 3000 (perks module price)'},
          {'do': 'expect', 'that': 'probe:q_post.has', 'eq': 1, 'why': 'the perk is held after the purchase'},
          {'do': 'expect', 'that': 'probe:q_post.fastreload', 'eq': 1, 'why': 'its effect: the fast-reload flag'}]
    return plan('gp_quickies', 'GAMEPLAY: Quickies (the new machine in the Car Barn) bought with the power on', st, ['g1probe', 'szperks', 'szaccept', 'szgp'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--usermap', default='C:/studio-data/sz/film/station/gameplay/st/um/cp_iwz')
    ap.add_argument('--libs', default='C:/studio-data/sz/film/station/gameplay/plans/lib')
    a = ap.parse_args()
    runs = []
    for p in (wheels(), spin(), quickies()):
        with open(os.path.join(HERE, p['name'] + '.json'), 'w') as f:
            json.dump(p, f, indent=1)
        runs.append({'name': p['name'], 'plan': p['name'] + '.json', 'usermap': a.usermap, 'library_dir': a.libs})
    with open(os.path.join(HERE, 'batch_gameplay.json'), 'w') as f:
        json.dump({'schema': 'iw7.gamelab-batch/1', 'runs': runs}, f, indent=1)
    print('wrote', [r['name'] for r in runs])


if __name__ == '__main__':
    main()
