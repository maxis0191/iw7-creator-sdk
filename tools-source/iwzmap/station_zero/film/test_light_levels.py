"""python -B -m unittest test_light_levels   (run from this folder; needs STUDIO_ROOT with studio.expand.scale_lights_by_zone)"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import light_rules as LR
import zone_visions

try:
    sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
    from studio import expand as X
except ImportError:
    X = None


class Flat:
    def __init__(self, lights, zones):
        self.lights, self.zones = lights, zones


class LightLevels(unittest.TestCase):
    def test_table_names_are_real_zones_and_in_range(self):
        vz = {z for s in zone_visions.SECTIONS for z, _ in s['zones']}
        for z, k in LR.ZONE_LIGHT_LEVEL.items():
            self.assertTrue(-4.5 <= k <= 3.0, z)
            self.assertTrue(z in vz or z in ('tunnel_e', 'terminus'), z)
        self.assertEqual(LR.ZONE_LIGHT_LEVEL['platform_a'], 0.0)

    def test_settings_get_only_nonzero(self):
        s = {}
        zl = LR.apply_zone_levels(s)
        self.assertNotIn('platform_a', zl)
        self.assertEqual(s['light_rules']['zone_level']['arcade'], 3.0)
        self.assertEqual(zl['parlour'], -4.5)

    @unittest.skipIf(X is None, 'studio not importable')
    def test_arcade_and_parlour_lights_scaled_outside_unchanged(self):
        fl = Flat([{'origin': [-2000, 4000, 50], 'intensity': 1.0},
                   {'origin': [-3000, 3000, -350], 'intensity': 1.0},
                   {'origin': [90000, 0, 0], 'intensity': 1.0}],
                  [{'name': 'arcade', 'box': [-3000, 3736, -16, -1200, 4600, 270]},
                   {'name': 'parlour', 'box': [-3800, 2400, -400, -2050, 3600, 120]}])
        self.assertEqual(X.scale_lights_by_zone(fl, LR.ZONE_LIGHT_LEVEL), {'arcade': 1, 'parlour': 1})
        self.assertEqual(fl.lights[0]['intensity'], 8.0)
        self.assertAlmostEqual(fl.lights[1]['intensity'], 2.0 ** -4.5, places=6)
        self.assertEqual(fl.lights[2]['intensity'], 1.0)


if __name__ == '__main__':
    unittest.main()
