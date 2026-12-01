"""modules/zero_stud.gsc, the zero stud (package ITEMS), run outside the game in Forge's GSC VM (C:\\forge\\gscvm, virtual time).

The module is emitted the way the generator emits it (sz_modules.emit, marker table filled) and driven: no stud marker (idle), a melee press aimed at the stud
(one tick at every clock, nearest first, one sound at the clock's own point), a held button or a press looking away or from too far or by a downed player (nothing),
the 3 s rest, a quest clock that is the same clock as a station clock (counted once), and a zone without any tick alias (the pulse is counted, no sound).
The engine builtins the VM does not model (meleebuttonpressed, geteye, anglestoforward, vectordot, soundexists, playsound) are stood in here.
Skipped when C:\\forge\\gscvm is not on this machine (FORGE_ROOT overrides the folder).
"""
import math
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import sz_modules  # noqa: E402

FORGE = os.environ.get('FORGE_ROOT', r'C:\forge')
try:
    sys.path.insert(0, FORGE)
    from gscvm import GscVM  # noqa: E402
except ImportError:      # pragma: no cover
    GscVM = None

MOD = r'scripts\cp\maps\cp_iwz\cp_iwz_zero_stud'
STUD = {'kind': 'zero_stud', 'id': 'stud', 'zone': 'platform_a', 'origin': [-500, 1900, -319.6], 'yaw': 0}
HANG = {'kind': 'station_clock', 'id': 'plat_hang', 'zone': 'platform_a', 'origin': [-500, 1900, -128], 'yaw': 0}
FAR = {'kind': 'station_clock', 'id': 'hall', 'zone': 'ticket_hall', 'origin': [-1000, 4398, 230], 'yaw': 0}
Q2 = {'kind': 'quest_clock', 'id': 'clock_2', 'zone': 'platform_a', 'origin': [-500, 1900, -320], 'yaw': 0}     # under the hanging clock (the usable at +88 stands in its column)
Q3 = {'kind': 'quest_clock', 'id': 'clock_3', 'zone': 'car_barn', 'origin': [5000, 3000, 0], 'yaw': 0}


def vec(v):
    return tuple(float(c) for c in v)


class ZeroStud(unittest.TestCase):
    def vm(self, markers, alias=True):
        with tempfile.TemporaryDirectory() as d:
            done = sz_modules.emit(d, markers, [], 'cp_iwz', only=['zero_stud'])
            self.assertEqual(done, ['zero_stud'])
            with open(os.path.join(d, 'cp_iwz_zero_stud.gsc'), encoding='utf-8') as f:
                src = f.read()
        self.assertNotIn('//@MARKERS@', src)
        vm = GscVM(lenient=False)
        vm.dvars['mapname'] = 'cp_iwz'
        vm.load_source(src, MOD)
        b = vm.builtins
        self.played = []
        b['soundexists'] = lambda vm_, obj, n: bool(alias) and n == 'zmb_wheel_spin_tick'
        b['meleebuttonpressed'] = lambda vm_, obj: 1 if obj.f.get('melee') else 0
        b['geteye'] = lambda vm_, obj: (obj.f['origin'][0], obj.f['origin'][1], obj.f['origin'][2] + 60.0)
        b['getplayerangles'] = lambda vm_, obj: obj.f.get('angles', (0.0, 0.0, 0.0))
        b['anglestoforward'] = lambda vm_, obj, a: (math.cos(math.radians(a[0])) * math.cos(math.radians(a[1])),
                                                math.cos(math.radians(a[0])) * math.sin(math.radians(a[1])), -math.sin(math.radians(a[0])))
        b['vectordot'] = lambda vm_, obj, a, c: sum(x * y for x, y in zip(a, c))
        b['playsound'] = lambda vm_, obj, alias_, *a: self.played.append((vec(obj.f['origin']), alias_, 0))
        self.addCleanup(vm.close)
        return vm

    def player(self, vm, at=(-540, 1900, -320), pitch=55.0, yaw=0.0):
        p = vm.world.add_player('A')
        p.f['origin'] = vec(at)
        p.f['angles'] = (pitch, yaw, 0.0)
        return p

    def knife(self, vm, p):
        p.f['melee'] = 1
        vm.run_for(0.1)
        p.f['melee'] = 0
        vm.run_for(0.1)

    def st(self, vm):
        return vm.level.f['iwz_zstud']

    def test_without_stud_marker_nothing_runs(self):
        vm = self.vm([HANG])
        vm.call(MOD, 'init')
        p = self.player(vm)
        self.knife(vm, p)
        vm.run_for(2)
        self.assertEqual(self.st(vm).f['knifes'], 0)
        self.assertEqual(self.played, [])
        self.assertEqual(vm.errors, [])

    def test_knife_ticks_every_clock_nearest_first(self):
        vm = self.vm([STUD, HANG, FAR, Q2, Q3])
        vm.call(MOD, 'init')
        s = self.st(vm)
        self.assertEqual(s.f['alias'], 'zmb_wheel_spin_tick')
        self.assertEqual(len(s.f['clocks'].d), 3)          # hang, far, quest 3; quest 2 stands under the hanging clock (the same clock: not counted twice)
        p = self.player(vm)
        vm.run_for(0.5)
        self.knife(vm, p)
        vm.run_for(6)
        self.assertEqual(s.f['knifes'], 1)
        self.assertEqual(s.f['ticks'], 3)
        self.assertEqual(len(self.played), 3)
        self.assertTrue(all(a == 'zmb_wheel_spin_tick' for _, a, _t in self.played))
        origins = [o for o, _, _t in self.played]
        self.assertIn((-500.0, 1900.0, -128.0), origins)
        self.assertIn((-1000.0, 4398.0, 230.0), origins)
        d = [math.dist(o, (-500, 1900, -319.6)) for o in origins]
        self.assertEqual(d, sorted(d), 'nearest first')
        self.assertEqual(vm.errors, [])

    def test_a_quest_clock_that_is_a_station_clock_counts_once(self):
        near = dict(Q2, origin=[-500, 1900, -208])          # its usable stands at z -120: 8 from the hanging clock
        vm = self.vm([STUD, HANG, near])
        vm.call(MOD, 'init')
        self.assertEqual(len(self.st(vm).f['clocks'].d), 1)

    def test_not_a_knife(self):
        vm = self.vm([STUD, HANG])
        vm.call(MOD, 'init')
        s = self.st(vm)
        p = self.player(vm)
        vm.run_for(0.5)
        p.f['melee'] = 1                                    # held from before: no new press
        s.f['knifes'] = 0
        self.knife(vm, p)                                   # a real press (0 -> 1) counts
        self.assertEqual(s.f['knifes'], 1)
        vm.run_for(3.5)
        q = self.player(vm, at=(-300, 1900, -320))           # too far from the stud
        self.knife(vm, q)
        r = self.player(vm, pitch=-10.0)                     # looking up, away from the floor
        self.knife(vm, r)
        d = self.player(vm)
        d.f['inlaststand'] = 1                               # downed
        self.knife(vm, d)
        self.assertEqual(s.f['knifes'], 1)
        # the 3 s rest: a second knife at 1 s is refused, one at 3.1 s is not
        vm.run_for(0.5)
        self.knife(vm, p)
        self.assertEqual(s.f['knifes'], 2)
        vm.run_for(1.0)
        self.knife(vm, p)
        self.assertEqual(s.f['knifes'], 2)
        vm.run_for(2.5)
        self.knife(vm, p)
        self.assertEqual(s.f['knifes'], 3)
        self.assertEqual(vm.errors, [])

    def test_zone_without_a_tick_alias_counts_the_pulse_but_plays_nothing(self):
        vm = self.vm([STUD, HANG], alias=False)
        vm.call(MOD, 'init')
        s = self.st(vm)
        self.assertEqual(s.f['alias'], '')
        p = self.player(vm)
        vm.run_for(0.5)
        self.knife(vm, p)
        vm.run_for(3)
        self.assertEqual(s.f['ticks'], 1)
        self.assertEqual(self.played, [])
        self.assertEqual(vm.errors, [])


if __name__ == '__main__':
    unittest.main()
