"""Station Zero Q1/T1: the game-script module tables (sz_modules.py), the ring arithmetic and the plans and report of
sz_q1t1.py, on a synthetic layout (no game, no dump)."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import sz_modules  # noqa: E402
import sz_post_tubes  # noqa: E402
import sz_q1t1  # noqa: E402

MARKERS = [
    {'kind': 'hatch', 'id': 'PLAZA', 'zone': 'cordon', 'origin': [1900, 5500, 192], 'yaw': 0},
    {'kind': 'hatch', 'id': 'EXCHANGE', 'zone': 'exchange', 'origin': [4160, 3900, -320], 'yaw': 180},
    {'kind': 'hatch', 'id': 'BARN', 'zone': 'car_barn', 'origin': [4200, 1200, -320], 'yaw': 0},
    {'kind': 'hatch', 'id': 'PARLOUR', 'zone': 'parlour', 'origin': [-3760, 2800, -384], 'yaw': 0},
    {'kind': 'quest_clock', 'id': 'clock_1', 'zone': 'fare_hall', 'origin': [600, 3240, 0], 'yaw': 90},
    {'kind': 'quest_clock', 'id': 'clock_2', 'zone': 'platform_west', 'origin': [-1200, 2000, -320], 'yaw': 0},
    {'kind': 'quest_clock', 'id': 'clock_3', 'zone': 'car_barn', 'origin': [5100, 840, -320], 'yaw': 90},
    {'kind': 'quest_clock', 'id': 'clock_4', 'zone': 'parlour', 'origin': [-3200, 3360, -384], 'yaw': 270},
    {'kind': 'quest_cab', 'id': 'car1', 'zone': 'platform_east', 'origin': [300, 1517, -320], 'yaw': 0,
     'area': [264, 1450, -330, 798, 1584, -200]},
    {'kind': 'terminus_arrival', 'id': 'arrival', 'zone': 'terminus', 'origin': [8300, 8450, 0], 'yaw': 0,
     'area': [7992, 7992, -16, 9408, 8908, 272]},
    {'kind': 'post_lever', 'id': 'bellows_lever', 'zone': 'bellows', 'origin': [-4400, 3568, -384], 'yaw': 270},
    {'kind': 'trap', 'id': 'unplaced', 'zone': 'cordon', 'origin': None, 'yaw': None},
]
VOLS = [{'name': 'cordon', 'zone': 'cordon', 'box': [-1408, 4600, -16, 2208, 5808, 636]},
        {'name': 'platform_east_2', 'zone': 'platform_east', 'box': [2400, 1208, -400, 3500, 1592, 16]}]


class ModuleTables(unittest.TestCase):
    def test_marker_lines(self):
        lines = sz_modules.marker_lines(MARKERS)
        self.assertEqual(len(lines), len(MARKERS) - 1)          # an unplaced marker is left out
        self.assertIn('[ "hatch", "PLAZA", "cordon", ( 1900, 5500, 192 ), 0 ];', lines[0])
        car = [ln for ln in lines if '"quest_cab"' in ln][0]
        self.assertIn('( 264, 1450, -330 ), ( 798, 1584, -200 )', car)

    def test_volume_lines(self):
        self.assertEqual(sz_modules.volume_lines(VOLS)[1],
                         '    v[v.size] = [ "platform_east_2", "platform_east", ( 2400, 1208, -400 ), ( 3500, 1592, 16 ) ];')

    def test_emit_fills_every_module(self):
        with tempfile.TemporaryDirectory() as d:
            mods = sz_modules.emit(d, MARKERS, VOLS, 'cp_iwz')
            self.assertEqual(mods, ['cap', 'post', 'quest'])
            for n in mods:
                with open(os.path.join(d, 'cp_iwz_%s.gsc' % n), encoding='utf-8') as f:
                    src = f.read()
                self.assertNotIn('//@MARKERS@', src)
                self.assertNotIn('//@VOLUMES@', src)
                if n != 'cap':                                    # the cap module places nothing: no tables
                    self.assertIn('"terminus_arrival"', src)
                # self-contained: no call into another module or the level script by path
                self.assertNotIn('scripts\\cp\\maps\\', src)
            self.assertEqual(sz_modules.calls(mods, 'cp_iwz')[2], '    level thread scripts\\cp\\maps\\cp_iwz\\cp_iwz_quest::init();')


class Ring(unittest.TestCase):
    def test_segments_and_prices(self):
        # 03-TRANSPORT.md: from PLAZA on BLOW, EXCHANGE 1, BARN 2, PARLOUR 3; DRAW swaps near and far
        self.assertEqual([sz_q1t1.segs('PLAZA', b, 'BLOW') for b in ('EXCHANGE', 'BARN', 'PARLOUR')], [1, 2, 3])
        self.assertEqual([sz_q1t1.segs('PLAZA', b, 'DRAW') for b in ('EXCHANGE', 'BARN', 'PARLOUR')], [3, 2, 1])
        for a in sz_q1t1.RING:
            near = [b for b in sz_q1t1.RING if b != a and sz_q1t1.segs(a, b, 'BLOW') == 1]
            self.assertEqual(len(near), 1)
        self.assertEqual(sz_q1t1.PRICE, {1: 250, 2: 400, 3: 550})

    def test_module_matches_the_ring(self):
        with open(os.path.join(HERE, 'modules', 'post.gsc'), encoding='utf-8') as f:
            src = f.read()
        self.assertIn('s.ring = [ "PLAZA", "EXCHANGE", "BARN", "PARLOUR" ];', src)
        self.assertIn('s.price = [ 0, 250, 400, 550 ];', src)


class Plans(unittest.TestCase):
    def layout(self, d):
        lay = {'map': 'cp_iwz', 'markers': MARKERS, 'volumes': VOLS, 'zone_points': {},
               'interactions': [{'kind': 'generator', 'origin': [3900, 2976, -270]}, {'kind': 'weapon_upgrade', 'origin': [8700, 8450, 0]}]}
        json.dump(lay, open(os.path.join(d, 'layout.json'), 'w'))
        return sz_q1t1.Lay(d)

    def test_plans_without_navigation(self):
        with tempfile.TemporaryDirectory() as d:
            L = self.layout(d)
            pls = [sz_q1t1.q1_steps(L), sz_q1t1.q1_order_coop(L), sz_q1t1.q1_late_round(L), sz_q1t1.t1_routes(L), sz_q1t1.t1_rules(L), sz_q1t1.t2_zones(L)]
            names = [p['name'] for p in pls]
            self.assertEqual(names, ['cp_iwz_q1_steps', 'cp_iwz_q1_order_coop', 'cp_iwz_q1_late_round', 'cp_iwz_t1_routes', 'cp_iwz_t1_rules', 'cp_iwz_t2_zones'])
            for p in pls:
                self.assertEqual(p['libraries'][0], 'szq')
                for st in p['steps']:
                    if st.get('do') == 'use' and 'ent' in st:
                        self.assertRegex(st['ent'], r'^[a-z0-9_]{1,63}$')       # gamelab's targetname rule
                    if st.get('do') == 'expect':
                        self.assertRegex(st['that'].split(':')[-1].split('.')[-1], r'^[a-z0-9_]+$')
            routes = pls[3]
            rides = [s for s in routes['steps'] if s.get('fn') in ('szq_ride', 'szpost_ride')]
            self.assertEqual(len(rides), 24)                                      # 12 routes on each lever setting
            self.assertEqual(sz_q1t1.t2_frames(L)['libraries'], ['szaccept', 'szpost'])

    def test_report_reads_the_flight(self):
        """T2: path length, sampled length and top speed from the samples; a ride that took more than 0.4 s off its time is flagged"""
        with tempfile.TemporaryDirectory() as d:
            run = os.path.join(d, 'run1')
            os.makedirs(run)
            with open(os.path.join(run, 'client.stdout.log'), 'w') as f:
                f.write('[IWZ level] T1 LAUNCH from=PLAZA to=BARN segs=2 price=400 s=9 dir=BLOW capsule=0 by=x blowback=0 ride=1 t=1\n')
                f.write('[IWZ level] T1 PATH ride=1 points=10 len=9000 speed=1000 t=1\n')
                f.write('[IWZ level] T1 RIDE_S ride=1 ms=0 origin=(0, 0, 0) zone=cordon volume=cordon t=2\n')
                f.write('[IWZ level] T1 RIDE_S ride=1 ms=250 origin=(250, 0, 0) zone=none volume=none t=3\n')
                f.write('[IWZ level] T1 RIDE_S ride=1 ms=500 origin=(250, 100, 0) zone=none volume=none t=3\n')
                f.write('[IWZ level] T1 ARRIVE to=BARN by=x ms=9100 origin=(4200, 1240, -320) zone=car_barn volume=car_barn arrivals=1 t=4\n')
                f.write('[IWZ level] T1 LAUNCH from=BARN to=PLAZA segs=1 price=250 s=5 dir=BLOW capsule=0 by=x blowback=0 ride=2 t=5\n')
                f.write('[IWZ level] T1 PATH ride=2 points=7 len=5000 speed=1000 t=5\n')
                f.write('[IWZ level] T1 RIDE_S ride=2 ms=0 origin=(0, 0, 0) zone=none volume=none t=6\n')
                f.write('[IWZ level] T1 ARRIVE to=PLAZA by=x ms=2600 origin=(1, 2, 3) zone=cordon volume=cordon arrivals=2 t=7\n')
            r = sz_q1t1.report([d])
            self.assertEqual(r['rides'], 2)
            one = [v for v in r['per_ride'] if v['ride'] == '1'][0]
            self.assertEqual((one['path_len'], one['sampled_len'], one['max_speed_per_s']), (9000, 350, 1000))
            self.assertEqual(one['zones_flown'], ['cordon', 'none'])
            self.assertEqual(len(r['rides_bad']), 1)                                  # ride 2 took 2600 ms, not 5000
            self.assertEqual(r['rides_bad'][0]['to'], 'PLAZA')


class PostTubes(unittest.TestCase):
    """T2: the tube paths (sz_post_tubes.py) against the generator's own hatches and zone volumes, with no game"""

    @classmethod
    def setUpClass(cls):
        import ast
        src = open(os.path.join(HERE, 'station_zero2.py'), encoding='utf-8').read()
        tree = ast.parse(src)
        lit = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ('POST_HATCHES', 'ZONES'):
                lit[node.targets[0].id] = ast.literal_eval(node.value)
        cls.hatches = {i: tuple(o) for i, z, o, y in lit['POST_HATCHES']}
        cls.zones = {k: tuple(v['box']) for k, v in lit['ZONES'].items()}
        cls.order = [i for i, z, o, y in lit['POST_HATCHES']]
        cls.yaw = {i: y for i, z, o, y in lit['POST_HATCHES']}

    def test_the_table_passes_its_own_check(self):
        self.assertEqual(sz_post_tubes.check(sz_post_tubes.TUBES, self.hatches, self.zones), [])

    def test_ring_order_is_the_hatch_order(self):
        self.assertEqual(sz_post_tubes.ring(), self.order)

    def test_every_leg_is_axis_aligned(self):
        for a, b, pts in sz_post_tubes.TUBES:
            for p, q in sz_post_tubes.legs(pts):
                self.assertIn(sz_post_tubes.axis_of(p, q), (0, 1, 2), (a, b, p, q))

    def test_ends_are_the_hatch_mouths_and_leave_through_the_wall(self):
        """the first leg runs straight back from the hatch (away from the room: opposite its yaw)"""
        import math
        for a, b, pts in sz_post_tubes.TUBES:
            for end, nxt, hid in ((pts[0], pts[1], a), (pts[-1], pts[-2], b)):
                hx, hy, hz = self.hatches[hid]
                self.assertEqual(end, (hx, hy, hz + sz_post_tubes.MOUTH_Z))
                back = (-math.cos(math.radians(self.yaw[hid])), -math.sin(math.radians(self.yaw[hid])))
                d = (nxt[0] - end[0], nxt[1] - end[1])
                self.assertGreaterEqual(d[0] * back[0] + d[1] * back[1], 48, (a, b, hid))     # at least 48 units into the wall behind the hatch
                self.assertEqual(nxt[2], end[2])

    def test_cruise_is_above_every_zone_volume(self):
        top = max(b[5] for b in self.zones.values())
        self.assertGreaterEqual(sz_post_tubes.CRUISE, top + 64)
        for a, b, pts in sz_post_tubes.TUBES:
            for p, q in sz_post_tubes.legs(pts):
                if sz_post_tubes.axis_of(p, q) in (0, 1) and p[2] == q[2] == sz_post_tubes.CRUISE:
                    for zn, zb in self.zones.items():
                        self.assertFalse(sz_post_tubes.seg_in_box(p, q, zb[:3], zb[3:]), (a, b, zn))

    def test_a_bad_table_is_caught(self):
        t = [list(x) for x in sz_post_tubes.TUBES]
        t[0][2] = list(t[0][2])
        t[0][2][3] = (-2456, 4432, 300)                 # a point off the axis: the leg is no longer axis aligned
        bad = sz_post_tubes.check([tuple(x) for x in t], self.hatches, self.zones)
        self.assertTrue(any('axis aligned' in b for b in bad), bad)
        t = [list(x) for x in sz_post_tubes.TUBES]
        t[1][2] = t[1][2][:-1]                          # a path that ends short of the hatch
        self.assertTrue(sz_post_tubes.check([tuple(x) for x in t], self.hatches, self.zones))
        rooms = {'over': {'box': (-2500, 2500, 2500, 4500), 'z': (-400, 600)}}
        self.assertTrue(any('runs through the room' in b for b in sz_post_tubes.check(sz_post_tubes.TUBES, self.hatches, self.zones, rooms)))

    def test_a_ride_of_several_segments_passes_the_junction_at_the_cruise_height(self):
        two = sz_post_tubes.chain('HALL', 2)
        self.assertEqual(two[0], sz_post_tubes.TUBES[0][2][0])
        self.assertEqual(two[-1], sz_post_tubes.TUBES[1][2][-1])
        self.assertIn((-2456, 2568, 480), two)                          # the cruise point above OLD_STATION's pocket: a turn, not a stop
        self.assertNotIn((-2456, 2632, -332), two[1:-1])                # the OLD_STATION mouth is not visited on the way
        three = sz_post_tubes.chain('HALL', 3)
        self.assertEqual(three[-1], sz_post_tubes.TUBES[2][2][-1])
        for ch in (two, three, sz_post_tubes.chain('HALL', 3, draw=True), sz_post_tubes.chain('GENERATOR', 2, draw=True)):
            for p, q in sz_post_tubes.legs(ch):
                self.assertIn(sz_post_tubes.axis_of(p, q), (0, 1, 2), (p, q))       # axis aligned, no repeated point

    def test_draw_is_the_ring_the_other_way(self):
        back = sz_post_tubes.chain('OLD_STATION', 1, draw=True)
        self.assertEqual(back, list(reversed(sz_post_tubes.TUBES[0][2])))
        self.assertEqual(sz_post_tubes.chain('HALL', 3, draw=True)[-1], sz_post_tubes.TUBES[1][2][0])    # three segments back from HALL: the OLD_STATION mouth

    def test_lengths(self):
        lens = [sz_post_tubes.length(t[2]) for t in sz_post_tubes.TUBES]
        self.assertEqual([round(x) for x in lens], [5048, 7168, 3800, 5648])
        for x in lens:
            self.assertLess(x / 5, 1500)                                # the fastest 1 segment ride stays under 1,500 units a second

    def test_marker_rows_reach_the_module_table(self):
        rows = sz_post_tubes.marker_rows(zone_of={'HALL': 'ticket_hall'})
        self.assertEqual(len(rows), sum(len(t[2]) for t in sz_post_tubes.TUBES))
        with tempfile.TemporaryDirectory() as d:
            sz_modules.emit(d, rows, [], 'cp_iwz', only=['post'])
            src = open(os.path.join(d, 'cp_iwz_post.gsc'), encoding='utf-8').read()
        self.assertIn('m[m.size] = [ "post_tube", "HALL>OLD_STATION", "ticket_hall", ( -640, 4368, 52 ), 0 ];', src)
        self.assertIn('"post_tube", "SIGNALS>HALL"', src)


if __name__ == '__main__':
    unittest.main()
