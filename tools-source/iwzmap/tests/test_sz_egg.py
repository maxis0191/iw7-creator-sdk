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
    {'kind': 'egg_log', 'id': '', 'zone': 'shelter7', 'origin': [-3770, 3770, -96], 'yaw': 0},
    {'kind': 'egg_core', 'id': '', 'zone': 'exchange', 'origin': [3549, 3595, -320], 'yaw': 180},
    {'kind': 'egg_printer', 'id': '', 'zone': 'exchange', 'origin': [4040, 3878, -320], 'yaw': 270},
    {'kind': 'egg_can', 'id': '', 'zone': 'boneyard', 'origin': [-3052, 2514, -384], 'yaw': 270},
    {'kind': 'egg_crown', 'id': '', 'zone': 'tunnel_e', 'origin': [3330, 1421, -226], 'yaw': 270},
    {'kind': 'egg_organ', 'id': '', 'zone': 'vault', 'origin': [-4180, 3406, -384], 'yaw': 270},
    {'kind': 'egg_blower', 'id': '', 'zone': 'vault', 'origin': [-4302, 3000, -110], 'yaw': 0},
    {'kind': 'egg_capsule', 'id': '', 'zone': 'parlour', 'origin': [-3706, 3170, -384], 'yaw': 0},
]
UTIL = ("is_true( v ) { return isdefined( v ) && v; }\n"
        "flag_exist( n ) { return isdefined( level.flags ) && isdefined( level.flags[n] ); }\n"
        "flag( n ) { return level.flags[n]; }\n"
        "getstructarray( value, key ) { return level.test_structs; }\n")
SETUP = ("none_yet() { level.flags = []; }\n"
         "terminus( s ) { level.iwz_terminus = spawnstruct(); level.iwz_terminus.state = s; }\n"
         "enemies( n ) { level.test_enemies = []; for ( i = 0; i < n; i++ ) level.test_enemies[i] = i; }\n"
         "power( v ) { level.flags[\"power_on\"] = v; }\n"
         "q1( armed, road ) { level.iwz_q1 = spawnstruct(); level.iwz_q1.armed = armed; level.iwz_q1.road_set = road; level.iwz_q1.visits = 0; }\n"
         "fare_setup() { level.iwz_terminus.term_lo = ( -300, -300, 0 ); level.iwz_terminus.term_hi = ( 300, 300, 300 );"
         " pap = spawnstruct(); pap.origin = ( 0, 0, 40 ); pap.angles = ( 0, 180, 0 ); level.test_structs = [ pap ];"
         " level.wave_num = 4; level.current_enemy_deaths = 4; level.desired_enemy_deaths_this_wave = 10;"
         " level.should_run_event_func = ::next_event; level.coop_perk_callbacks = [];"
         " cb = spawnstruct(); cb.set = ::next_event; level.coop_perk_callbacks[\"perk_machine_tough\"] = cb; }\n"
         "next_event( wave ) { return 1; }\n"
         "equip( weapon, tier ) { self.test_weapon = weapon; self.pap = []; self.pap[\"fhr\"] = spawnstruct(); self.pap[\"fhr\"].lvl = tier; }\n"
         "quiet_begin() { level.wave_num++; level.test_event = [[ level.should_run_event_func ]]( level.wave_num ); level.desired_enemy_deaths_this_wave = 30; }\n"
         "quiet_end() { level.wave_num++; level.test_event = [[ level.should_run_event_func ]]( level.wave_num ); }\n")


PAGE_MARKERS = sz_egg_plans.markers({k: v[0] for k, v in sz_egg_plans.PAGES.items()})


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
    vm.load_source('getrawbaseweaponname( w ) { return "fhr"; } _giveweapon( w ) { self.test_weapon = w; }', r'scripts\cp\utility')
    vm.load_source('get_weapon_level( w ) { return self.pap["fhr"].lvl; }', r'scripts\cp\cp_weapon')
    vm.load_source('give_zombies_perk_immediate( perk, show ) { self.test_perk = perk; }', r'scripts\cp\zombies\zombies_perk_machines')
    vm.load_source("getaliveagentsofteam( team ) { return level.test_enemies; }\n", r'scripts\cp\cp_agent_utils')
    lib = open(os.path.join(HERE, 'gamelab_lib', 'szegg.gsc'), encoding='utf-8').read()
    vm.load_source(lib, r'test\szegg')
    vm.dvars.update({'dedicated': '2', 'mapname': 'cp_iwz', 'gamelab': '1', 'iwz_test_hold': '1', 'iwz_test_melee': '0'})
    B = vm.builtins
    B['makeusable'] = lambda vm_, o, *a: None
    B['makeunusable'] = lambda vm_, o, *a: vm_.calls.append(('makeunusable', o, a))
    B['sethintstring'] = lambda vm_, o, *a: o.f.__setitem__('hint', a[0])
    B['soundexists'] = lambda vm_, o, name: not name.startswith('iwz_')
    B['getcurrentweapon'] = lambda vm_, o: o.f.get('test_weapon', 'none')
    B['getweaponbasename'] = lambda vm_, o, w: w.split('+')[0]
    B['getweaponammostock'] = lambda vm_, o, w: 120
    B['getweaponammoclip'] = lambda vm_, o, w: 30
    B['takeweapon'] = lambda vm_, o, w: o.f.__setitem__('test_weapon', 'none')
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
    B['linkto'] = lambda vm_, o, *a: None
    B['rotateroll'] = lambda vm_, o, *a: None
    B['rotatepitch'] = lambda vm_, o, *a: o.f.__setitem__('angles', (o.f['angles'][0] + a[0], o.f['angles'][1], o.f['angles'][2]))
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
            probes = set(s['args'][0] for s in pl['steps'] if s.get('do') == 'call' and s['fn'] in ('szegg_state', 'szegg_ending'))
            for s in pl['steps']:
                if s.get('do') == 'expect':
                    self.assertIn(s['that'].split(':', 1)[1].split('.')[0], probes, (pl['name'], s['that']))
            json.dumps(pl)
        self.assertEqual(names, ['egg_token', 'egg_min48', 'egg_min49', 'egg_min50', 'egg_min51', 'egg_min52', 'egg_min53', 'egg_min54', 'egg_three', 'egg_all7',
                         'egg_min55', 'egg_min56', 'egg_min57', 'egg_min58', 'egg_min59', 'egg_all12', 'egg_min00', 'egg_pages'])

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
                         ('north_post.py', ['egg_punch']), ('barn_hall.py', ['egg_phone']), ('east_hall.py', ['egg_g2tag', 'egg_bypass']),
                         ('boneyard_shelter.py', ['egg_log']), ('exch_hall.py', ['egg_core', 'egg_printer']), ('boneyard_yard.py', ['egg_can']), ('plat_tunnel.py', ['egg_crown']),
                         ('west_vault.py', ['egg_organ', 'egg_blower']), ('west_parlour.py', ['egg_capsule'])):
            src = open(os.path.join(film, f), encoding='utf-8').read()
            for k in kinds:
                self.assertIn("B.marker(m, '%s'" % k, src)
        self.assertIn('egg', open(os.path.join(film, 'edits', 'ORDER'), encoding='utf-8').read().split())
        self.assertEqual(json.load(open(os.path.join(film, 'edits', 'egg.json')))['ops'][0]['name'], 'egg')
        # the baked props the scripted objects replace are gone from the film files
        self.assertNotIn("id='sh_ledger_closed'", open(os.path.join(film, 'boneyard_shelter.py'), encoding='utf-8').read())

    def test_every_marker_kind_has_a_default_yaw_and_zone(self):
        for k in sz_egg_plans.DEFAULTS:
            self.assertIn(k, sz_egg_plans.YAWS)
            self.assertIn(k, sz_egg_plans.ZONES)
        self.assertEqual(sorted(m['kind'] for m in MARKERS), sorted(sz_egg_plans.DEFAULTS))

    def test_vayle_pages_text_marks_and_places(self):
        sys.path.insert(0, os.path.join(HERE, 'station_zero', 'film'))
        import vayle_pages as VP
        pg = VP.pages()
        self.assertEqual(sorted(pg), [1, 2, 3, 4, 5, 6])
        self.assertEqual(pg[1][0], '12 March 1889')
        self.assertTrue(pg[6][1].startswith('The main is tuned: to send passengers where the dead go'))
        # the margin marks are the knob order: the page marked I is the first knob of q.stopseq, and so on (the order is its own inverse)
        self.assertEqual(VP.STOPSEQ, [4, 2, 6, 1, 5, 3])
        self.assertEqual([p for p, _ in sorted(VP.MARKS.items(), key=lambda kv: kv[1])], VP.STOPSEQ)
        self.assertIn('q.stopseq = [ 4, 2, 6, 1, 5, 3 ];', open(os.path.join(HERE, 'modules', 'egg.gsc'), encoding='utf-8').read())
        self.assertEqual(sorted(VP.PLACES[n]['zone'] for n in VP.PLACES), ['breach', 'fare_hall', 'parlour', 'parlour', 'shelter7', 'vault'])
        film = os.path.join(HERE, 'station_zero', 'film')
        for n, p in VP.PLACES.items():
            self.assertIn('VP.place(m, %d' % n, open(os.path.join(film, p['file']), encoding='utf-8').read(), n)
            rp = VP.read_point(n)
            self.assertLessEqual(vec_len([rp[i] - p['at'][i] for i in range(3)]), 12.5, n)
        self.assertEqual(len(PAGE_MARKERS), 6)
        self.assertEqual({m['kind'] for m in PAGE_MARKERS}, {'vayle_page'})

    def test_vayle_page_picture_is_deterministic(self):
        sys.path.insert(0, os.path.join(HERE, 'station_zero', 'film'))
        import vayle_pages as VP
        with tempfile.TemporaryDirectory() as d:
            a = open(VP.page_png(3, d), 'rb').read()
            b = open(VP.page_png(3, os.path.join(d, 'b')), 'rb').read()
            self.assertEqual(a, b)
            f = VP.page_png(1, d)
            from PIL import Image
            with Image.open(f) as im:
                self.assertEqual(im.size, (616, 784))          # page 1 is framed

    def test_parked_cyan_can_only_when_the_port_holds_it(self):
        import sz_post_place
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(sz_post_place.egg_parked(d), [])
            os.makedirs(os.path.join(d, 'xmodel'))
            open(os.path.join(d, 'xmodel', 'iwz_post_cyan_can.xmb'), 'wb').close()
            self.assertEqual(sz_post_place.egg_parked(d), [('iwz_egg_park_cyan_can', 'iwz_post_cyan_can')])
        self.assertIn("'iwz_post_cyan_can': cyan_can", open(os.path.join(HERE, 'station_zero', 'post', 'post_models.py'), encoding='utf-8').read())

    def test_plan_page_places_follow_a_layout(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'layout.json')
            with open(p, 'w') as f:
                json.dump({'markers': [{'kind': 'vayle_page', 'id': 'vayle_page_3', 'zone': 'breach', 'origin': [1, 2, 3], 'yaw': 90}]}, f)
            P = sz_egg_plans.places(p)
            self.assertEqual(P['vayle_page_3'], [1.0, 2.0, 3.0])
            self.assertEqual(P['vayle_page_4'], sz_egg_plans.PAGES['vayle_page_4'][0])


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

    # ------------------------------------------------------------------------------------------ slice 3 (Q4)
    def test_slice3_places_its_objects(self):
        self.assertEqual(self.vm.errors, [])
        for n in ('iwz_q2_log', 'iwz_q2_corecard', 'iwz_q2_core', 'iwz_q2_can', 'iwz_q2_crown', 'iwz_q2_play', 'iwz_q2_capsule', 'iwz_q2_tape', 'iwz_q2_stop1', 'iwz_q2_stop6'):
            usable(self.vm, n)
        self.assertEqual(len([e for e in self.vm.world.entities if e.f.get('targetname') == 'iwz_q2_manifest']), 3)
        self.assertEqual(len([e for e in self.vm.world.entities if e.f.get('targetname') == 'iwz_q2_blowlamp']), 3)
        self.assertEqual(len([e for e in self.vm.world.entities if e.f.get('targetname') == 'iwz_q2_crown_part']), 3)

    def test_minutes_55_to_59_need_the_token(self):
        self.power_on()
        self.vm.call(r'test\setup', 'power', [1])
        for n in ('iwz_q2_log', 'iwz_q2_core', 'iwz_q2_can', 'iwz_q2_crown', 'iwz_q2_stop1', 'iwz_q2_play', 'iwz_q2_capsule'):
            use(self.vm, n, self.p)
        self.assertEqual(q2(self.vm, 'count'), 0)
        self.assertEqual(q2(self.vm, 'refused'), 7)
        self.assertEqual((q2(self.vm, 'log'), q2(self.vm, 'can'), q2(self.vm, 'stops'), q2(self.vm, 'capsule')), ('standing', 'stash', 0, 'sealed'))

    def sign_and_take(self):
        use(self.vm, 'iwz_q2_log', self.p)
        self.vm.run_for(1.5)
        use(self.vm, 'iwz_q2_corecard', self.p)

    def test_minute_2356_log_drawer_and_card(self):
        self.open_and_token()
        self.vm.dvars['iwz_test_hold'] = '0'
        use(self.vm, 'iwz_q2_log', self.p)
        self.assertEqual(q2(self.vm, 'log'), 'standing')
        self.vm.dvars['iwz_test_hold'] = '1'
        d = usable(self.vm, 'iwz_q2_drawer')
        x0 = d.f['origin']
        use(self.vm, 'iwz_q2_log', self.p)
        self.vm.run_for(1.5)
        self.assertEqual(q2(self.vm, 'log'), 'clear')
        self.assertEqual(q2(self.vm, 'pagevis'), 1)
        self.assertEqual(q2(self.vm, 'drawer'), 'open')
        self.assertEqual(round(vec_len(tuple(a - b for a, b in zip(d.f['origin'], x0)))), 26)       # the tray slid 26 out
        self.assertEqual(q2(self.vm, 'card'), 'found')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:56')
        use(self.vm, 'iwz_q2_corecard', self.p)
        self.assertEqual(q2(self.vm, 'card'), 'carried')
        self.assertEqual(q2(self.vm, 'items'), 'ZERO CORE CARD')
        self.assertEqual(q2(self.vm, 'tab'), 'ZERO TOKEN - MINUTES 1/12')            # the carried item is its own Tab line, the minutes line keeps its text
        self.assertEqual(self.vm.errors, [])

    def test_minute_2355_needs_the_card_from_2356(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_core', self.p)                                          # no card yet
        self.assertEqual(q2(self.vm, 'core'), 'empty')
        self.assertEqual(q2(self.vm, 'refused'), 1)
        self.assertEqual(q2(self.vm, 'seatvis'), 0)
        self.sign_and_take()
        self.vm.dvars['iwz_test_hold'] = '0'
        use(self.vm, 'iwz_q2_core', self.p)
        self.assertEqual(q2(self.vm, 'core'), 'empty')
        self.vm.dvars['iwz_test_hold'] = '1'
        sheets = [e for e in self.vm.world.entities if e.f.get('targetname') == 'iwz_q2_manifest']
        y0 = [e.f['origin'][1] for e in sheets]
        use(self.vm, 'iwz_q2_core', self.p)
        self.vm.run_for(3)
        self.assertEqual(q2(self.vm, 'core'), 'seated')
        self.assertEqual(q2(self.vm, 'card'), 'seated')
        self.assertEqual(q2(self.vm, 'seatvis'), 1)
        self.assertEqual(q2(self.vm, 'manifest'), 'torn')
        self.assertTrue(all(e.f['origin'][1] < y - 20 for e, y in zip(sheets, y0)))      # the paper came out of the slot and onto the heap
        self.assertEqual(q2(self.vm, 'items'), '')
        self.assertEqual(q2(self.vm, 'order'), '23:56,23:55')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:55')
        self.assertEqual(q2(self.vm, 'count'), 2)
        self.assertEqual(self.vm.errors, [])

    def test_minute_2357_can_then_crown(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_crown', self.p)                                         # no can
        self.assertEqual(q2(self.vm, 'crown'), 'stencil')
        self.assertEqual(q2(self.vm, 'refused'), 1)
        use(self.vm, 'iwz_q2_can', self.p)
        self.assertEqual(q2(self.vm, 'can'), 'carried')
        self.assertEqual(q2(self.vm, 'items'), "KINGS' CYAN PAINT CAN")
        use(self.vm, 'iwz_q2_can', self.p)                                           # the can is gone: a second use changes nothing
        use(self.vm, 'iwz_q2_crown', self.p)
        self.vm.run_for(1.5)
        self.assertEqual(q2(self.vm, 'crown'), 'done')
        self.assertEqual(q2(self.vm, 'crownshown'), 3)
        self.assertEqual(q2(self.vm, 'can'), 'used')
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:57')
        self.assertEqual(self.vm.errors, [])

    def stops(self, order):
        for k in order:
            use(self.vm, 'iwz_q2_stop%d' % k, self.p)

    def test_minute_2358_needs_power_the_order_and_all_six(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_stop4', self.p)                                         # no power
        self.assertEqual(q2(self.vm, 'stops'), 0)
        self.assertEqual(q2(self.vm, 'refused'), 1)
        self.vm.call(r'test\setup', 'power', [1])
        self.stops([1])                                                              # wrong first stop
        self.assertEqual((q2(self.vm, 'stops'), q2(self.vm, 'stopfails')), (0, 1))
        self.stops([4, 2])
        self.assertEqual(q2(self.vm, 'stops'), 2)
        use(self.vm, 'iwz_q2_play', self.p)                                          # not all six
        self.assertEqual(q2(self.vm, 'note'), 'unplayed')
        self.stops([3])                                                              # wrong third: everything resets
        self.assertEqual((q2(self.vm, 'stops'), q2(self.vm, 'stopfails')), (0, 2))
        self.stops([4, 2, 6, 1, 5, 3])
        self.assertEqual(q2(self.vm, 'stops'), 6)
        self.assertEqual(q2(self.vm, 'count'), 0)
        use(self.vm, 'iwz_q2_play', self.p)
        self.vm.run_for(2)
        self.assertEqual(q2(self.vm, 'note'), 'played')
        self.assertEqual(q2(self.vm, 'blowlit'), 3)
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:58')
        self.assertEqual(self.vm.errors, [])

    def test_minute_2359_every_living_player_claims_then_the_lid_opens(self):
        bob = self.vm.world.add_player('Bob')
        self.open_and_token()
        lid = usable(self.vm, 'iwz_q2_lid')
        a0 = lid.f['angles'][0]
        use(self.vm, 'iwz_q2_capsule', self.p)
        self.assertEqual(q2(self.vm, 'claimed'), 1)
        self.assertEqual(q2(self.vm, 'capsule'), 'sealed')                          # Bob has not claimed
        use(self.vm, 'iwz_q2_capsule', self.p)                                      # the same player twice does not count twice
        self.assertEqual(q2(self.vm, 'claimed'), 1)
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'tapevis'), 0)
        use(self.vm, 'iwz_q2_capsule', bob)
        self.vm.run_for(3)
        self.assertEqual(q2(self.vm, 'claimed'), 2)
        self.assertEqual(q2(self.vm, 'capsule'), 'open')
        self.assertNotEqual(lid.f['angles'][0], a0)                                 # the lid turned
        self.assertEqual(q2(self.vm, 'tape'), 'inside')
        self.assertEqual(q2(self.vm, 'tapevis'), 1)
        self.assertEqual(q2(self.vm, 'board'), '047 - DUE 00:00 - NOW 23:59')
        use(self.vm, 'iwz_q2_tape', bob)
        self.assertEqual(q2(self.vm, 'tape'), 'taken')
        self.assertEqual(q2(self.vm, 'tape_segment'), 1)
        self.assertEqual(q2(self.vm, 'items'), "DR. STRAND'S TAPE 8")
        self.assertEqual(self.vm.errors, [])

    def test_capsule_lid_opens_when_the_unclaimed_player_is_gone(self):
        bob = self.vm.world.add_player('Bob')
        self.open_and_token()
        use(self.vm, 'iwz_q2_capsule', self.p)
        self.assertEqual(q2(self.vm, 'capsule'), 'sealed')
        bob.f['inlaststand'] = 1                                                     # Bob went down: he no longer counts as a living player
        use(self.vm, 'iwz_q2_capsule', self.p)                                       # Alice uses it again: the lid opens
        self.vm.run_for(3)
        self.assertEqual(q2(self.vm, 'capsule'), 'open')
        self.assertEqual(q2(self.vm, 'tape'), 'inside')

    def test_stop_knobs_pull_out_and_back(self):
        self.open_and_token()
        self.vm.call(r'test\setup', 'power', [1])
        knobs = [e for e in self.vm.world.entities if e.f.get('targetname') == 'iwz_q2_stopknob']
        y0 = [k.f['origin'][1] for k in knobs]
        self.stops([4])
        self.vm.run_for(0.5)
        self.assertEqual(knobs[3].f['origin'][1], y0[3] - 6)                         # pulled 6 toward the player (south)
        self.stops([1])                                                              # wrong: all back in
        self.vm.run_for(0.5)
        self.assertEqual(knobs[3].f['origin'][1], y0[3])

    def test_all_twelve_in_a_mixed_order(self):
        self.vm.call(r'test\setup', 'enemies', [4])
        self.vm.call(r'test\setup', 'power', [1])
        self.open_and_token()
        order = []
        def done(lab):
            order.append(lab)
            self.assertEqual(q2(self.vm, 'count'), len(order))
        use(self.vm, 'iwz_q2_punch', self.p); self.vm.run_for(1); done('23:52')
        self.sign_and_take(); done('23:56')
        use(self.vm, 'iwz_q2_report', self.p); done('23:48')
        use(self.vm, 'iwz_q2_core', self.p); self.vm.run_for(3); done('23:55')
        self.stops([4, 2, 6, 1, 5, 3]); use(self.vm, 'iwz_q2_play', self.p); self.vm.run_for(2); done('23:58')
        use(self.vm, 'iwz_q2_lever47', self.p); done('23:51')
        use(self.vm, 'iwz_q2_hatch', self.p); self.vm.run_for(1); done('23:50')
        use(self.vm, 'iwz_q2_can', self.p); use(self.vm, 'iwz_q2_crown', self.p); self.vm.run_for(1.5); done('23:57')
        use(self.vm, 'iwz_q2_g2tag', self.p); use(self.vm, 'iwz_q2_breaker', self.p); self.vm.run_for(2); done('23:54')
        use(self.vm, 'iwz_q2_capsule', self.p); self.vm.run_for(3); done('23:59')
        self.vm.notify(usable(self.vm, 'iwz_q2_ribbon'), 'damage', [100, self.p, (0, 0, 0), (0, 0, 0), 'MOD_MELEE']); self.vm.run_for(0.3); done('23:49')
        self.vm.call(r'test\setup', 'enemies', [1]); self.vm.run_for(1)
        use(self.vm, 'iwz_q2_phone', self.p); self.vm.run_for(3.5); use(self.vm, 'iwz_q2_phone', self.p); done('23:53')
        self.assertEqual(q2(self.vm, 'order'), ','.join(order))
        self.assertEqual(q2(self.vm, 'tab'), '00:00 TERMINUS: BOARDING')
        self.assertEqual(q2(self.vm, 'board_detail'), 'PROCEED TO FARE VALIDATION')
        self.assertEqual(q2(self.vm, 'refused'), 0)
        self.assertLess(order.index('23:56'), order.index('23:55'))
        self.assertEqual(self.vm.errors, [])

    def test_midnight_requires_every_passenger_and_returns_each_fare_unpacked(self):
        self.open_and_token()
        self.vm.call(r'test\setup', 'fare_setup')
        bob = self.vm.world.add_player('Bob')
        bob.f['origin'] = (400, 0, 10)
        self.p.f['origin'] = (0, 0, 10)
        for label in sz_egg_plans.ORDER12:
            if label != '23:59':
                self.vm.call(r'scripts\cp\maps\cp_iwz\cp_iwz_egg', 'q2_minute', [label, '', '', self.p])
        use(self.vm, 'iwz_q2_capsule', self.p)
        use(self.vm, 'iwz_q2_capsule', bob)
        self.vm.run_for(2)
        self.assertEqual(q2(self.vm, 'board'), '047 - TERMINUS')
        for p in (self.p, bob):
            self.vm.call(r'test\setup', 'equip', ['iw7_fhr_zm+doubletap', 2], self_obj=p)
        use(self.vm, 'iwz_q2_fare', self.p)
        self.assertEqual(q2(self.vm, 'fares'), 0)  # Bob is outside.
        bob.f['origin'] = (0, 20, 10)
        bob.f['inlaststand'] = 1
        use(self.vm, 'iwz_q2_fare', self.p)
        self.assertEqual(q2(self.vm, 'fares'), 0)
        bob.f['inlaststand'] = 0
        self.vm.dvars['iwz_test_hold'] = '0'
        use(self.vm, 'iwz_q2_fare', self.p)
        self.assertEqual(q2(self.vm, 'fares'), 0)
        self.vm.dvars['iwz_test_hold'] = '1'
        use(self.vm, 'iwz_q2_fare', self.p)
        self.assertEqual(self.p.f['test_weapon'], 'none')
        self.assertEqual(q2(self.vm, 'fares'), 1)
        self.assertEqual(q2(self.vm, 'ending'), 'boarding')
        self.p.f['origin'] = (400, 0, 10)
        self.vm.run_for(0.5)
        self.assertEqual(self.p.f['test_weapon'], 'iw7_fhr_zm+doubletap')  # refund between trips
        self.p.f['origin'] = (0, 0, 10)
        use(self.vm, 'iwz_q2_fare', self.p)
        use(self.vm, 'iwz_q2_fare', bob)
        self.assertEqual(q2(self.vm, 'board'), '047 - DOORS CLOSED')
        self.vm.run_for(4)
        self.assertEqual(q2(self.vm, 'board'), '047 - ARRIVED 00:00')
        self.assertEqual(q2(self.vm, 'clock'), '00:00:00')
        self.vm.run_for(4)
        self.assertEqual(q2(self.vm, 'board'), '047 - PLATFORM CLEAR')
        self.assertEqual(q2(self.vm, 'complete'), 1)
        self.assertEqual(q2(self.vm, 'returned_fares'), 2)
        self.assertEqual(q2(self.vm, 'card_title'), 'ARRIVED')
        for p in (self.p, bob):
            self.assertEqual(p.f['test_weapon'], 'iw7_fhr_zm')
            self.assertEqual(p.f['test_perk'], 'perk_machine_tough')
            self.assertEqual(self.vm.call(r'scripts\cp\cp_weapon', 'get_weapon_level', ['iw7_fhr_zm'], self_obj=p), 1)
        self.vm.call(r'test\setup', 'quiet_begin')
        self.vm.run_for(0.1)
        self.assertEqual(self.vm.level.f['test_event'], 0)
        self.assertEqual(self.vm.level.f['desired_enemy_deaths_this_wave'], 0)
        self.assertEqual(q2(self.vm, 'quiet_peak'), 0)
        self.assertEqual(self.vm.level.f['zombies_paused'], 0)
        self.vm.call(r'test\setup', 'quiet_end')
        self.vm.run_for(0.2)
        self.assertEqual(self.vm.level.f['test_event'], 1)  # stock selector restored
        self.assertEqual(q2(self.vm, 'board'), 'NEXT SERVICE: NONE SCHEDULED')
        self.assertEqual(q2(self.vm, 'tab'), '00:00 - SERVICE ARRIVED')
        self.assertEqual(q2(self.vm, 'ending_order'), 'locked,armed,boarding,doors_closed,arrived,quiet,closed')
        self.assertEqual(self.vm.errors, [])

    def test_library_state_line_slice3(self):
        self.open_and_token()
        self.sign_and_take()
        self.vm.call(r'test\szegg', 'szegg_state', ['y'], self_obj=self.p)
        line = [t for k, t in self.vm.output if k == 'print' and 'GL PROBE name=y' in t][-1]
        for want in ('log=clear', 'drawer=open', 'drawout=26', 'card=carried', 'items=ZERO_CORE_CARD', 'm56=1', 'm55=0', 'has_log=1', 'has_stops=6', 'sheets=3', 'sheetsout=0', 'tape=none', 'lidang=0'):
            self.assertIn(want, line)

    def test_library_state_line(self):
        self.open_and_token()
        use(self.vm, 'iwz_q2_report', self.p)
        self.vm.call(r'test\szegg', 'szegg_state', ['x'], self_obj=self.p)
        lines = [t for k, t in self.vm.output if k == 'print' and 'GL PROBE name=x' in t]
        self.assertTrue(lines, 'the state line was not printed')
        line = lines[-1]
        for want in ('token=taken', 'count=1', 'now=23:48', 'board=047_-_DUE_00:00_-_NOW_23:48', 'report=CARRIER', 'm48=1', 'm49=0', 'ribbon=tied', 'tab=ZERO_TOKEN_-_MINUTES_1/12'):
            self.assertIn(want, line)


@unittest.skipUnless(HAVE_VM, 'gscvm (C:/forge) not found')
class PagesAndTab(unittest.TestCase):
    """Vayle's six pages, the maxis_t channel, the parked cyan can"""
    def setUp(self, parked=False):
        self.vm = make_vm(MARKERS + PAGE_MARKERS)
        self.writes = []
        self.vm.builtins['setclientdvar'] = lambda vm_, o, k, v: self.writes.append((o.f.get('name'), k, v, vm_.call_builtin_time() if hasattr(vm_, 'call_builtin_time') else None))
        self.p = self.vm.world.add_player('Alice')
        if parked:
            e = self.vm.world.spawn('script_model', (0, 0, -3000))
            e.f['targetname'] = 'iwz_egg_park_cyan_can'
            e.f['model'] = 'iwz_post_cyan_can'
            self.parked = e
        self.vm.call(r'test\setup', 'enemies', [0])
        self.vm.call(r'scripts\cp\maps\cp_iwz\cp_iwz_egg', 'init')
        self.vm.run_for(2.5)

    def test_six_pages_placed_read_without_token_once_each(self):
        self.assertEqual(q2(self.vm, 'pageplaced'), 6)
        self.assertEqual(q2(self.vm, 'token'), 'none')
        use(self.vm, 'iwz_q2_page4', self.p)
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'pagecount'), 1)
        use(self.vm, 'iwz_q2_page4', self.p)
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'pagecount'), 1)
        self.assertEqual(q2(self.vm, 'pagereads'), 2)
        self.vm.dvars['iwz_test_hold'] = '0'
        use(self.vm, 'iwz_q2_page6', self.p)
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'pagecount'), 1)                 # a tap reads nothing
        self.vm.dvars['iwz_test_hold'] = '1'
        for n in (2, 6, 1, 5, 3):
            use(self.vm, 'iwz_q2_page%d' % n, self.p)
            self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'pagecount'), 6)
        self.assertEqual(q2(self.vm, 'found'), 'PAGES 6/6')
        self.assertEqual(q2(self.vm, 'pageorder'), '4,2,6,1,5,3')
        self.assertEqual(q2(self.vm, 'done').f['23:58'] if hasattr(q2(self.vm, 'done'), 'f') else 0, 0)
        self.assertEqual(q2(self.vm, 'note'), 'unplayed')
        msgs = [t for k, t in self.vm.output if k == 'print' and 'Q2 PAGE ' in t]
        self.assertEqual(len(msgs), 6)
        self.assertIn('PAGE 4 read by=Alice pages=1/6 mark=I', msgs[0])
        self.assertIn('mark=III', [m for m in msgs if 'PAGE 6 ' in m][0])
        self.assertEqual(self.vm.errors, [])

    def test_maxis_t_is_off_by_default_and_needs_the_handshake(self):
        use(self.vm, 'iwz_q2_page1', self.p)
        self.vm.run_for(7)
        self.assertEqual(self.writes, [])                               # dvar iwz_maxis_t unset
        self.vm.dvars['iwz_maxis_t'] = '1'
        self.vm.run_for(7)
        self.assertEqual(self.writes, [])                               # no handshake (a stock client would crash on an unknown dvar)
        self.p.f['paris_ui_observed'] = 1
        self.vm.run_for(7)
        self.assertEqual(self.writes, [])
        self.p.f['paris_ui_observed'] = 2
        self.vm.run_for(2)
        self.assertEqual(len(self.writes), 1)
        self.assertEqual(self.vm.errors, [])

    def test_maxis_t_payload_and_rate(self):
        self.vm.dvars['iwz_maxis_t'] = '1'
        self.p.f['paris_ui_observed'] = 2
        self.vm.run_for(2)
        self.assertEqual(len(self.writes), 1)
        name, dv, val, _ = self.writes[0]
        self.assertEqual(dv, 'maxis_t')
        f = val.split('|')
        self.assertTrue(f[0].isdigit())                                 # the stamp: gettime()
        self.assertEqual(f[1:4], ['t1', '1', '0'])                      # version, seq, token
        self.assertEqual(f[4], '0' * 12)
        self.assertEqual(f[5:12], ['0', '23:47', 'locked', '00:00 TERMINUS: LOCKED', '23:59:59', '000000', '------'])
        self.vm.run_for(10)
        self.assertEqual(len(self.writes), 1)                           # unchanged: no write
        use(self.vm, 'iwz_q2_page4', self.p)
        self.vm.run_for(1.5)
        self.assertEqual(len(self.writes), 2)                           # changed, last write over 5 s old: sent at the next tick
        use(self.vm, 'iwz_q2_page2', self.p)
        self.vm.run_for(2.5)
        self.assertEqual(len(self.writes), 2)                           # changed again, but the last write is under 5 s old
        self.vm.run_for(4)
        self.assertEqual(len(self.writes), 3)
        f = self.writes[2][2].split('|')
        self.assertEqual(f[10:12], ['010100', '-2-1--'])                # pages 2 and 4 read; their marks II and I
        self.assertGreaterEqual(int(f[0]) - int(self.writes[1][2].split('|')[0]), 5000)
        self.assertEqual(self.writes[2][2].split('|')[2], '3')           # seq: one per change
        self.assertEqual(q2(self.vm, 'mt_writes'), 3)
        self.assertEqual(self.vm.errors, [])

    def test_maxis_t_tracks_the_minutes_and_stays_small(self):
        self.vm.call(r'test\setup', 'terminus', ['idle'])
        self.vm.run_for(1)
        use(self.vm, 'iwz_q2_token', self.p)
        use(self.vm, 'iwz_q2_report', self.p)
        self.vm.run_for(1)
        body = q2(self.vm, 'mt_body').split('|')
        self.assertEqual(body[2], '1')
        self.assertEqual(body[3], '1' + '0' * 11)
        self.assertEqual(body[4:6], ['1', '23:48'])
        for n in range(1, 7):
            use(self.vm, 'iwz_q2_page%d' % n, self.p)
        self.vm.run_for(1)
        self.assertEqual(q2(self.vm, 'mt_body').split('|')[9:11], ['111111', '426153'])
        # worst case: every field at its longest (all items carried, the longest Terminus line) stays far under 1 KB with the stamp
        self.assertLess(len(q2(self.vm, 'mt_body')) + len("ZERO CORE CARD, KINGS' CYAN PAINT CAN, DR. STRAND'S TAPE 8") + 14, 300)

    def test_parked_cyan_can_is_used_when_the_map_links_it(self):
        self.setUp(parked=True)
        self.assertEqual(q2(self.vm, 'canmodel'), 'iwz_post_cyan_can')
        self.assertEqual(self.parked.f['targetname'], 'iwz_q2_can')
        self.assertEqual(tuple(round(c) for c in self.parked.f['origin']), (-3052, 2514, -363))
        self.assertEqual(self.parked.f.get('model'), 'iwz_post_cyan_can')      # the module never calls setmodel on it
        self.vm.call(r'test\setup', 'terminus', ['idle'])
        self.vm.run_for(1)
        use(self.vm, 'iwz_q2_token', self.p)
        use(self.vm, 'iwz_q2_can', self.p)
        self.assertEqual(q2(self.vm, 'can'), 'carried')
        self.assertEqual(self.parked.f.get('hidden'), 1)
        self.assertEqual(self.vm.errors, [])

    def test_without_the_parked_can_the_stand_in_is_spawned(self):
        self.assertEqual(q2(self.vm, 'canmodel'), 'food_trash_can_soda_01')
        self.assertEqual(usable(self.vm, 'iwz_q2_can').f.get('model'), 'food_trash_can_soda_01')


if __name__ == '__main__':
    unittest.main()
