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
            self.assertTrue(-5.5 <= k <= 4.5, z)
            self.assertTrue(z in vz or z in ('tunnel_e', 'terminus'), z)
        self.assertEqual(LR.ZONE_LIGHT_LEVEL['platform_a'], 0.0)

    def test_settings_get_only_nonzero(self):
        s = {}
        zl = LR.apply_zone_levels(s)
        self.assertNotIn('platform_a', zl)
        self.assertEqual(s['light_rules']['zone_level']['arcade'], 4.5)
        self.assertEqual(zl['parlour'], -4.75)

    @unittest.skipIf(X is None, 'studio not importable')
    def test_arcade_and_parlour_lights_scaled_outside_unchanged(self):
        fl = Flat([{'origin': [-2000, 4000, 50], 'intensity': 1.0},
                   {'origin': [-3000, 3000, -350], 'intensity': 1.0},
                   {'origin': [90000, 0, 0], 'intensity': 1.0}],
                  [{'name': 'arcade', 'box': [-3000, 3736, -16, -1200, 4600, 270]},
                   {'name': 'parlour', 'box': [-3800, 2400, -400, -2050, 3600, 120]}])
        self.assertEqual(X.scale_lights_by_zone(fl, LR.ZONE_LIGHT_LEVEL), {'arcade': 1, 'parlour': 1})
        self.assertAlmostEqual(fl.lights[0]['intensity'], 2.0 ** 4.5, places=5)
        self.assertAlmostEqual(fl.lights[1]['intensity'], 2.0 ** -4.75, places=6)
        self.assertEqual(fl.lights[2]['intensity'], 1.0)

    def test_integ19_stock_target_levels(self):
        # integ18 passed 20/22 at p50 0.11; integ19 raises every zone to the stock distribution (p50 ~0.15, p5 >= 0.045), except boneyard, sump, platform_a, terminus (light k).
        integ18 = {'arcade': 3.75, 'boneyard': -1.25, 'breach': -3.75, 'car_barn': 2.875, 'converter_hall': -3.875, 'cordon': 1.5, 'esc_east': 0.75,
                   'exchange': -1.625, 'fare_annex': 0.875, 'parlour': -5.5, 'platform_a': 0.0, 'police_post': 1.0, 'shelter7': 2.0, 'signal_cabin': 0.875,
                   'staff_stair': -3.25, 'stair_a': 1.5, 'sump': 2.875, 'terminus': 0.0, 'ticket_hall': 0.75, 'tunnel_e': 0.75, 'vault': -2.625}
        self.assertEqual(set(LR.ZONE_LIGHT_LEVEL), set(integ18))
        for z in ('boneyard', 'sump', 'platform_a', 'terminus'):
            self.assertEqual(LR.ZONE_LIGHT_LEVEL[z], integ18[z], z)
        for z, k in LR.ZONE_LIGHT_LEVEL.items():
            if z not in ('boneyard', 'sump', 'platform_a', 'terminus'):
                self.assertTrue(0.5 <= k - integ18[z] <= 1.4, z)

    def test_terminus_vision_lowered(self):
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'terminus.py'), encoding='utf-8').read()
        self.assertIn('tonemapAutoExposureAdjust=-3.05', src)

    def test_boneyard_fires_dimmed_at_the_source(self):
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boneyard_yard.py'), encoding='utf-8').read()
        self.assertIn('FIRE_I = (1.0, 0.7, 0.7)', src)
        self.assertIn('intensity=FIRE_I[k]', src)

    def test_bake_bounces_go_to_the_build_recipe(self):
        s = {'build': {'bake': {'texel': 10.0}}}
        bk = LR.apply_bake_bounces(s)
        self.assertEqual(LR.BAKE_BOUNCES, 4)
        self.assertEqual(LR.BAKE_RAYS, 512)
        self.assertEqual(s['build']['bake'], {'texel': 10.0, 'bounces': 4, 'rays': 512})
        self.assertIs(bk, s['build']['bake'])
        s2 = {}
        LR.apply_bake_bounces(s2)
        self.assertEqual(s2, {'build': {'bake': {'bounces': 4, 'rays': 512}}})

    @unittest.skipIf(X is None, 'studio not importable')
    def test_bounces_survive_the_recipe_merge_over_the_base(self):
        try:
            from compile import recipe as R
        except ImportError:
            self.skipTest('studio compile.recipe not importable')
        base = {'version': R.VERSION, 'bake': {'lights': 'dark', 'rays': 256, 'bounces': 3, 'denoise': 1}}
        s = {}
        LR.apply_bake_bounces(s)
        out = R.merge(base, dict({'version': R.VERSION}, **s['build']))
        self.assertEqual(out['bake'], {'lights': 'dark', 'rays': 512, 'bounces': 4, 'denoise': 1})


if __name__ == '__main__':
    unittest.main()
