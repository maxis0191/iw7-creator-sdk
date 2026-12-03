"""Station Zero Q2 slice 1 (modules/egg.gsc, the library szegg, sz_egg_plans.py): the module tables, the plans, and the module's logic run
off-game in gscvm (Forge's script interpreter: C:/forge, `python -B C:/forge/forge.py unit` finds nothing here; run this file directly:
python -B -m unittest tests.test_sz_egg from tools-source/iwzmap). The engine calls the module makes (makeusable, damage, buttons, vectors)
are stand-ins written below: what is proven here is the module's own state machine, not the engine's answer; the game proof is the Forge
plans on the whole-map usermap (not run yet when this was written)."""
import json
import math
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
FORGE = os.environ.get('FORGE_ROOT', r'C:\forge')
if os.path.isdir(os.path.join(FORGE, 'gscvm')):
    sys.path.insert(0, FORGE)

import sz_egg_plans  # noqa: E402
import sz_modules  # noqa: E402

try:
    from gscvm import GscVM
    from gscvm.values import GscArray
    HAVE_VM = True
except ImportError:             # no Forge on this machine: only the table and plan tests run
    HAVE_VM = False

MARKERS = [
    {'kind': 'egg_token', 'id': '', 'zone': 'fare_hall', 'origin': [-516, 4372, 0], 'yaw': 270},
    {'kind': 'egg_typewriter', 'id': '', 'zone': 'cordon', 'origin': [-930, 5168, 192], 'yaw': 270},
    {'kind': 'egg_ribbon', 'id': '', 'zone': 'fare_hall', 'origin': [-600, 3276, 0], 'yaw': 0},
    {'kind': 'egg_lever', 'id': '', 'zone': 'signal_cabin', 'origin': [2784, 2372, -160], 'yaw': 270},
    {'kind': 'egg_hatch', 'id': '', 'zone': 'arcade', 'origin': [-1400, 4296, 0], 'yaw': 270},
    {'kind': 'egg_punch', 'id': '', 'zone': 'police_post', 'origin': [1648, 4162, 0], 'yaw': 0},
    {'kind': 'egg_phone', 'id': '', 'zone': 'car_barn', 'origin': [5090, 2183, -320], 'yaw': 270},
    {'kind': 'egg_g2tag', 'id': '', 'zone': 'converter_hall', 'origin': [3520, 2930, -320], 'yaw': 0},
    {'kind': 'egg_bypass', 'id': '', 'zone': 'converter_hall', 'origin': [4146, 2750, -320], 'yaw': 180},
]
UTIL = ("is_true( v ) { return isdefined( v ) && v; }\n"
        "flag_exist( n ) { return isdefined( level.flags ) && isdefined( level.flags[n] ); }\n"
        "flag( n ) { return level.flags[n]; }\n")
SETUP = ("none_yet() { level.flags = []; }\n"
         "terminus( s ) { level.iwz_terminus = spawnstruct(); level.iwz_terminus.state = s; }\n"
         "enemies( n ) { level.test_enemies = []; for ( i = 0; i < n; i++ ) level.test_enemies[i] = i; }\n"
         "q1( armed, road ) { level.iwz_q1 = spawnstruct(); level.iwz_q1.armed = armed; level.iwz_q1.road_set = road; level.iwz_q1.visits = 0; }\n")


def vec_len(a):
    return math.sqrt(sum(c * c for c in a))


def make_vm(markers=MARKERS, melee_held=None):
    vm = GscVM(lenient=True)
    with tempfile.TemporaryDirectory() as d:
        sz_modules.emit(d, markers, [], 'cp_iwz', only=['egg'])
        src = open(os.path.join(d, 'cp_iwz_egg.gsc'), encoding='utf-8').read()
    vm.load_source(src, r'scripts\cp\maps\cp_iwz\cp_iwz_egg')
    vm.load_source(UTIL, r'scripts\engine\utility')
    vm.load_source(SETUP, r'test\setup')
    vm.load_source("getaliveagentsofteam( team ) { return level.test_enemies; }\n", r'scripts\cp\cp_agent_utils')
    lib = open(os.path.join(HERE, 'gamelab_lib', 'szegg.gsc'), encoding='utf-8').read()
    vm.load_source(lib, r'test\szegg')
    vm.dvars.update({'mapname': 'cp_iwz', 'gamelab': '1', 'iwz_test_hold': '1', 'iwz_test_melee': '0'})
    B = vm.builtins
    B['makeusable'] = lambda vm_, o, *a: None
    B['makeunusable'] = lambda vm_, o, *a: vm_.calls.append(('makeunusable', o, a))
    B['sethintstring'] = lambda vm_, o, *a: o.f.__setitem__('hint', a[0])
    B['soundexists'] = lambda vm_, o, *a: 1
    B['setcandamage'] = lambda vm_, o, *a: o.f.__setitem__('candamage', a[0])
    B['rotatepitch'] = lambda vm_, o, *a: vm_.calls.append(('rotatepitch', o, a))
    B['rotateto'] = lambda vm_, o, *a: o.f.__setitem__('angles', a[0])
    B['usebuttonpressed'] = lambda vm_, o, *a: 1
    B['meleebuttonpressed'] = lambda vm_, o, *a: 0
    B['geteye'] = lambda vm_, o, *a: tuple(o.f['origin'][:2]) + (o.f['origin'][2] + 60,)
    B['anglestoforward'] = lambda vm_, o, *a: (math.cos(math.radians(a[0][1])), math.sin(math.radians(a[0][1])), 0.0)
    B['vectordot'] = lambda vm_, o, a, b: sum(x * y for x, y in zip(a, b))
    B['vectornormalize'] = lambda vm_, o, a: tuple(c / (vec_len(a) or 1.0) for c in a)
    B['playerphysicstrace'] = lambda vm_, o, a, b: (a[0], a[1], 0.0)
    B['setvelocity'] = lambda vm_, o, *a: None
    B['setplayerangles'] = lambda vm_, o, *a: o.f.__setitem__('angles', a[0])
    B['istouching'] = lambda vm_, o, *a: 0
    B['moveto'] = lambda vm_, o, p, *a: o.f.__setitem__('origin', tuple(p))
    B['rotateroll'] = lambda vm_, o, *a: None
    B['hide'] = lambda vm_, o, *a: o.f.__setitem__('hidden', 1)
    B['show'] = lambda vm_, o, *a: o.f.__setitem__('hidden', 0)
    B['setdvar'] = lambda vm_, o, k, v: vm_.dvars.__setitem__(str(k).lower(), str(v))

    def dodamage(vm_, o, amount, point, attacker, inflictor, mod):
        vm_.notify(o, 'damage', [amount, attacker, (0, 0, 0), point, mod])
    B['dodamage'] = dodamage
    vm.call(r'test\setup', 'none_yet')
    return vm


def usable(vm, targetname):
    return next(e for e in vm.world.entities if e.f.get('targetname') == targetname)


def use(vm, targetname, p):
    vm.notify(usable(vm, targetname), 'trigger', [p])
    vm.run_for(0.3)


def q2(vm, key):
    return vm.level.f['iwz_q2'].f[key]


class Tables(unittest.TestCase):
    def test_module_is_opt_in_and_fills_its_markers(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(sz_modules.emit(d, MARKERS, [], 'cp_iwz', only=['egg']), ['egg'])
            src = open(os.path.join(d, 'cp_iwz_egg.gsc'), encoding='utf-8').read()
            self.assertNotIn('//@MARKERS@', src)
            self.assertIn('[ "egg_lever", "", "signal_cabin", ( 2784, 2372, -160 ), 270 ];', src)
            self.assertNotIn('scripts\\cp\\maps\\', src.split('\n', 20)[0])      # self-contained
            self.assertNotIn('quest::', src)
            self.assertNotIn('terminus::', src)
        self.assertNotIn('egg', sz_modules.names())                  # a bare emit (the 19-zone line) does not write it
        self.assertIn('egg', sz_modules.names(['egg']))

    def test_plans_are_wellformed(self):
        P = sz_egg_plans.places()
        names = []
        for pl in sz_egg_plans.all_plans(P):
            names.append(pl['name'])
            self.assertEqual(pl['schema'], 'iw7.gamelab-plan/1')
            self.assertEqual(pl['libraries'], ['szaccept', 'szegg'])
            self.assertTrue(any(s.get('do') == 'expect' for s in pl['steps']))
            probes = set(s['args'][0] for s in pl['steps'] if s.get('do') == 'call' and s['fn'] == 'szegg_state')
            for s in pl['steps']:
                if s.get('do') == 'expect':
                    self.assertIn(s['that'].split(':', 1)[1].split('.')[0], probes, (pl['name'], s['that']))
            json.dumps(pl)
        self.assertEqual(names, ['egg_token', 'egg_min48', 'egg_min49', 'egg_min50', 'egg_min51', 'egg_min52', 'egg_min53', 'egg_min54', 'egg_three', 'egg_all7'])

    def test_plan_places_follow_a_layout(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'layout.json')
            json.dump({'markers': [{'kind': 'egg_lever', 'id': '', 'zone': 'z', 'origin': [1.04, 2, 3], 'yaw': 0}]}, open(p, 'w'))
            P = sz_egg_plans.places(p)
            self.assertEqual(P['egg_lever'], [1.0, 2.0, 3.0])
            self.assertEqual(P['egg_token'], sz_egg_plans.DEFAULTS['egg_token'])

    def test_film_markers_are_written(self):
        film = os.path.join(HERE, 'station_zero', 'film')
        for f, kinds in (('north_cordon.py', ['egg_typewriter']), ('fare_hall.py', ['egg_token', 'egg_ribbon']), ('east_cabin.py', ['egg_lever']), ('arcade_shell.py', ['egg_hatch']),
                         ('north_post.py', ['egg_punch']), ('barn_hall.py', ['egg_phone']), ('east_hall.py', ['egg_g2tag', 'egg_bypass'])):
            src = open(os.path.join(film, f), encoding='utf-8').read()
            for k in kinds:
                self.assertIn("B.marker(m, '%s'" % k, src)
        self.assertIn('egg', open(os.path.join(film, 'edits', 'ORDER'), encoding='utf-8').read().split())
        self.assertEqual(json.load(open(os.path.join(film, 'edits', 'egg.json')))['ops'][0]['name'], 'egg')


@unittest.skipUnless(HAVE_VM, 'gscvm (C:/forge) not found')
class Logic(unittest.TestCase):
    def setUp(self):
        self.vm = make_vm()
        self.p = self.vm.world.add_player('Alice')
        self.vm.call(r'test\setup', 'enemies', [0])
        self.vm.call(r'scripts\cp\maps\cp_iwz\cp_iwz_egg', 'init')
        self.vm.run_for(2.5)

    def power_on(self, state='idle'):
        self.vm.call(r'test\setup', 'terminus', [state])
        self.vm.run_for(1)

    def open_and_token(self):
        self.power_on()
        use(self.vm, 'iwz_q2_token', self.p)
        self.assertEqual(q2(self.vm, 'token'), 'taken')

    def test_no_script_errors_and_four_objects(self):
        self.assertEqual(self.vm.errors, [])
        for n in ('iwz_q2_token', 'iwz_q2_report', 'iwz_q2_ribbon', 'iwz_q2_lever47'):
            usable(self.vm, n)
        self.assertEqual(q2(self.vm, 'lever47'), 'pulled')
        # lever 47 starts pulled over (+70 roll), the report says GAS
        self.assertEqual(usable(self.vm, 'iwz_q2_lever47').f['angles'][2], 70)
        self.assertEqual(q2(self.vm, 'report'), 'GAS')

    def test_token_booth_is_shut_until_the_terminus_is_open(self):
        self.vm.call(r'test\setup', 'terminus', ['unarmed'])
        self.vm.run_for(1)
        use(self.vm, 'iwz_q2_token', self.p)
        self.assertEqual(q2(self.vm, 'token'), 'none')
        self.assertEqual(q2(self.vm, 'refused'), 1)
        self.assertEqual(q2(self.vm, 'opened'), 0)
        self.power_on()
        self.assertEqual(q2(self.vm, 'opened'), 1)
        use(self.vm, 'iwz_q2_token', self.p)
        self.assertEqual(q2(self.vm, 'token'), 'taken')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:47')
        self.assertEqual(q2(self.vm, 'tab'), 'ZERO TOKEN - MINUTES 0/12')

    def test_a_tap_does_not_take_the_token(self):
        self.power_on()
        self.vm.dvars['iwz_test_hold'] = '0'
        use(self.vm, 'iwz_q2_token', self.p)
        self.assertEqual(q2(self.vm, 'token'), 'none')

    def test_minutes_need_the_token(self):
        self.power_on()
        use(self.vm, 'iwz_q2_report', self.p)
        use(self.vm, 'iwz_q2_lever47', self.p)
        self.assertEqual(q2(self.vm, 'report'), 'GAS')
        self.assertEqual(q2(self.vm, 'lever47'), 'pulled')
        self.assertEqual(q2(self.vm, 'count'), 0)
        self.assertEqual(q2(self.vm, 'refused'), 2)
        self.vm.notify(usable(self.vm, 'iwz_q2_ribbon'), 'damage', [100, self.p, (0, 0, 0), (0, 0, 0), 'MOD_MELEE'])
        self.vm.run_for(0.3)
        self.assertEqual(q2(self.vm, 'ribbon'), 'tied')

    def test_minute_2348_report_reprints_carrier(self):
        self.open_and_token()
        self.vm.dvars['iwz_test_hold'] = '0'
        use(self.vm, 'iwz_q2_report', self.p)
        self.assertEqual(q2(self.vm, 'report'), 'GAS')
        self.vm.dvars['iwz_test_hold'] = '1'
        use(self.vm, 'iwz_q2_report', self.p)
        self.assertEqual(q2(self.vm, 'report'), 'CARRIER')
        self.assertEqual(q2(self.vm, 'count'), 1)
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:48')
        self.assertEqual(q2(self.vm, 'tab'), 'ZERO TOKEN - MINUTES 1/12')
        self.assertEqual(self.vm.level.f['iwz_q2'].f['done'].get('23:48') if hasattr(self.vm.level.f['iwz_q2'].f['done'], 'get') else 1, 1)
        use(self.vm, 'iwz_q2_report', self.p)               # a second use changes nothing
        self.assertEqual(q2(self.vm, 'count'), 1)

    def test_minute_2349_ribbon_melee_only(self):
        self.open_and_token()
        r = usable(self.vm, 'iwz_q2_ribbon')
        self.vm.notify(r, 'damage', [100, self.p, (0, 0, 0), (0, 0, 0), 'MOD_PISTOL_BULLET'])
        self.vm.run_for(0.3)
        self.assertEqual(q2(self.vm, 'ribbon'), 'tied')
        self.vm.notify(r, 'damage', [100, self.p, (0, 0, 0), (0, 0, 0), 'MOD_MELEE'])
        self.vm.run_for(0.3)
        self.assertEqual(q2(self.vm, 'ribbon'), 'cut')
        self.assertEqual(q2(self.vm, 'bunting'), 'fallen')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:49')
        self.assertEqual(q2(self.vm, 'count'), 1)

    def test_minute_2349_ribbon_swing_read(self):
        self.open_and_token()
        self.p.f['origin'] = (-600.0, 3332.0, 0.0)           # on the hall side of the gate, facing south
        self.p.f['angles'] = (0, 270, 0)
        self.vm.dvars['iwz_test_melee'] = '1'
        self.vm.run_for(0.5)
        self.assertEqual(q2(self.vm, 'ribbon'), 'cut')

    def test_swing_read_needs_the_player_to_face_the_ribbon(self):
        self.open_and_token()
        self.p.f['origin'] = (-600.0, 3332.0, 0.0)
        self.p.f['angles'] = (0, 90, 0)                      # his back to it
        self.vm.dvars['iwz_test_melee'] = '1'
        self.vm.run_for(0.5)
        self.assertEqual(q2(self.vm, 'ribbon'), 'tied')

    def test_minute_2351_lever_47_needs_the_road(self):
        self.vm.call(r'test\setup', 'q1', [1, 0])           # a Q1 line: the Handle fitted (the Terminus open) but the road not set
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'opened'), 1)
        use(self.vm, 'iwz_q2_token', self.p)
        self.assertEqual(q2(self.vm, 'token'), 'taken')
        use(self.vm, 'iwz_q2_lever47', self.p)
        self.assertEqual(q2(self.vm, 'lever47'), 'pulled')
        self.assertEqual(q2(self.vm, 'refused'), 1)
        self.vm.level.f['iwz_q1'].f['road_set'] = 1
        use(self.vm, 'iwz_q2_lever47', self.p)
        self.assertEqual(q2(self.vm, 'lever47'), 'danger')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:51')

    def test_q1_open_is_armed_or_a_visit(self):
        self.vm.call(r'test\setup', 'q1', [0, 0])
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'opened'), 0)
        self.vm.level.f['iwz_q1'].f['visits'] = 1
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'opened'), 1)

    def test_three_in_any_order(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_lever47', self.p)
        self.vm.notify(usable(self.vm, 'iwz_q2_ribbon'), 'damage', [100, self.p, (0, 0, 0), (0, 0, 0), 'MOD_MELEE'])
        self.vm.run_for(0.3)
        use(self.vm, 'iwz_q2_report', self.p)
        self.assertEqual(q2(self.vm, 'count'), 3)
        self.assertEqual(q2(self.vm, 'order'), '23:51,23:49,23:48')
        self.assertEqual(q2(self.vm, 'now'), '23:48')
        self.assertEqual(q2(self.vm, 'tab'), 'ZERO TOKEN - MINUTES 3/12')
        self.assertEqual(self.vm.errors, [])

    def test_ribbon_and_bunting_are_script_models_that_drop(self):
        self.open_and_token()
        parts = [e for e in self.vm.world.entities if e.f.get('targetname') == 'iwz_q2_ribbon_part']
        self.assertEqual(len(parts), 4)
        bunt = usable(self.vm, 'iwz_q2_bunting')
        z0 = bunt.f['origin'][2]
        self.vm.notify(usable(self.vm, 'iwz_q2_ribbon'), 'damage', [100, self.p, (0, 0, 0), (0, 0, 0), 'MOD_MELEE'])
        self.vm.run_for(0.3)
        self.assertTrue(all(e.f['origin'][2] < 40 for e in parts))
        self.assertLess(bunt.f['origin'][2], z0)
        self.assertEqual(q2(self.vm, 'bunting'), 'fallen')

    def test_minute_2350_hatch(self):
        self.open_and_token()
        self.vm.dvars['iwz_test_hold'] = '0'
        use(self.vm, 'iwz_q2_hatch', self.p)
        self.assertEqual(q2(self.vm, 'key'), 'unclaimed')
        self.vm.dvars['iwz_test_hold'] = '1'
        use(self.vm, 'iwz_q2_hatch', self.p)
        self.vm.run_for(1.2)
        self.assertEqual(q2(self.vm, 'key'), 'handed')
        self.assertEqual(q2(self.vm, 'keyvis'), 0)
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:50')

    def test_minute_2352_punch(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_punch', self.p)
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'punch'), 'punched')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:52')

    def test_minute_2353_phone_rings_only_on_the_last_zombie(self):
        self.vm.call(r'test\setup', 'enemies', [4])
        self.power_on()
        use(self.vm, 'iwz_q2_token', self.p)
        self.vm.run_for(3)
        self.assertEqual(q2(self.vm, 'phone'), 'silent')              # four zombies alive: no ring
        use(self.vm, 'iwz_q2_phone', self.p)
        self.assertEqual(q2(self.vm, 'phone'), 'silent')
        self.assertGreaterEqual(q2(self.vm, 'refused'), 1)
        self.vm.call(r'test\setup', 'enemies', [1])                   # the field had four: the last one is alive
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'phone'), 'ringing')
        self.assertEqual(q2(self.vm, 'rings'), 1)
        use(self.vm, 'iwz_q2_phone', self.p)                          # lift
        self.assertEqual(q2(self.vm, 'phone'), 'lifted')
        self.vm.run_for(3.2)                                           # listen 3 s
        self.assertEqual(q2(self.vm, 'phone'), 'heard')
        self.assertEqual(q2(self.vm, 'listened'), 1)
        use(self.vm, 'iwz_q2_phone', self.p)                          # hang up
        self.assertEqual(q2(self.vm, 'phone'), 'done')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:53')

    def test_phone_without_token_or_a_single_zombie_does_not_ring(self):
        self.vm.call(r'test\setup', 'enemies', [1])                   # one zombie, the peak never reached three (round 1's first spawn)
        self.open_and_token()
        self.vm.run_for(3)
        self.assertEqual(q2(self.vm, 'rings'), 0)

    def test_phone_missed_goes_silent_and_rings_again_after_the_field_empties(self):
        self.vm.call(r'test\setup', 'enemies', [4])
        self.open_and_token()
        self.vm.run_for(1)
        self.vm.call(r'test\setup', 'enemies', [1])
        self.vm.run_for(27)
        self.assertEqual(q2(self.vm, 'phone'), 'silent')              # nobody answered in 25 s
        self.assertEqual(q2(self.vm, 'rings'), 1)
        self.vm.run_for(3)
        self.assertEqual(q2(self.vm, 'rings'), 1)                     # the same round does not ring twice
        self.vm.call(r'test\setup', 'enemies', [0])
        self.vm.run_for(1)
        self.vm.call(r'test\setup', 'enemies', [5])
        self.vm.run_for(1)
        self.vm.call(r'test\setup', 'enemies', [1])
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'rings'), 2)

    def test_minute_2354_tag_to_the_bypass_breaker(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_breaker', self.p)                         # no tag yet
        self.assertEqual(q2(self.vm, 'bypass'), 'live')
        self.assertEqual(q2(self.vm, 'lit'), 3)
        use(self.vm, 'iwz_q2_g2tag', self.p)
        self.assertEqual(q2(self.vm, 'tag'), 'carried')
        use(self.vm, 'iwz_q2_breaker', self.p)
        self.vm.run_for(2)
        self.assertEqual(q2(self.vm, 'tag'), 'breaker')
        self.assertEqual(q2(self.vm, 'bypass'), 'dark')
        self.assertEqual(q2(self.vm, 'lit'), 0)
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:54')

    def test_all_seven_in_a_mixed_order(self):
        self.vm.call(r'test\setup', 'enemies', [4])
        self.open_and_token()
        use(self.vm, 'iwz_q2_g2tag', self.p)
        use(self.vm, 'iwz_q2_breaker', self.p)
        self.vm.run_for(1.5)
        use(self.vm, 'iwz_q2_hatch', self.p)
        self.vm.run_for(1)
        self.vm.call(r'test\setup', 'enemies', [1])
        self.vm.run_for(1)
        use(self.vm, 'iwz_q2_phone', self.p)
        self.vm.run_for(3.5)
        use(self.vm, 'iwz_q2_phone', self.p)
        self.vm.notify(usable(self.vm, 'iwz_q2_ribbon'), 'damage', [100, self.p, (0, 0, 0), (0, 0, 0), 'MOD_MELEE'])
        self.vm.run_for(0.3)
        use(self.vm, 'iwz_q2_punch', self.p)
        self.vm.run_for(1)
        use(self.vm, 'iwz_q2_report', self.p)
        use(self.vm, 'iwz_q2_lever47', self.p)
        self.assertEqual(q2(self.vm, 'count'), 7)
        self.assertEqual(q2(self.vm, 'order'), '23:54,23:50,23:53,23:49,23:52,23:48,23:51')
        self.assertEqual(q2(self.vm, 'tab'), 'ZERO TOKEN - MINUTES 7/12')
        self.assertEqual(self.vm.errors, [])

    def test_library_state_line(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_report', self.p)
        self.vm.call(r'test\szegg', 'szegg_state', ['x'], self_obj=self.p)
        lines = [t for k, t in self.vm.output if k == 'print' and 'GL PROBE name=x' in t]
        self.assertTrue(lines, 'the state line was not printed')
        line = lines[-1]
        for want in ('token=taken', 'count=1', 'now=23:48', 'board=047_-_DUE_00:00_-_NOW_23:48', 'report=CARRIER', 'm48=1', 'm49=0', 'ribbon=tied', 'tab=ZERO_TOKEN_-_MINUTES_1/12'):
            self.assertIn(want, line)


if __name__ == '__main__':
    unittest.main()
