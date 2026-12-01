"""Lightmap atlas packer: skyline bottom-left packing in whole 4 x 4 blocks (BC-compressed lightmaps: two charts never share a
block), one-texel gutters for tiny charts. Run with the bake environment's python: python -B tests/test_lmbake_pack.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake'))
try:
    import numpy as np
    import lmbake
except ImportError as e:
    raise unittest.SkipTest('bake environment missing: %s' % e)


def charts_of(sizes):
    return [{'ns': a, 'nr': b} for a, b in sizes]


def check_layout(test, charts, W, H):
    grid = np.zeros((H, W), np.int32)
    for i, c in enumerate(charts):
        test.assertEqual((c['x'] % 4, c['y'] % 4, c['w'] % 4, c['h'] % 4), (0, 0, 0, 0), 'chart %d is not block aligned' % i)
        test.assertLessEqual(c['x'] + c['w'], W); test.assertLessEqual(c['y'] + c['h'], H)
        test.assertGreaterEqual(c['px'], 1); test.assertGreaterEqual(c['py'], 1)
        test.assertLessEqual(c['px'] + c['ns'] + 1, c['w']); test.assertLessEqual(c['py'] + c['nr'] + 1, c['h'])
        grid[c['y']:c['y'] + c['h'], c['x']:c['x'] + c['w']] += 1
    test.assertEqual(int(grid.max()), 1, 'two charts overlap')


class Pack(unittest.TestCase):
    def test_gutter_only_where_it_costs_nothing(self):
        self.assertEqual([lmbake.chart_pad(n) for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)], [1, 1, 2, 2, 1, 1, 2, 2, 1, 1])

    def test_single_texel_chart_is_one_block(self):
        cs = charts_of([(1, 1)])
        W, H = lmbake.pack(cs)
        self.assertEqual((cs[0]['w'], cs[0]['h']), (4, 4))
        self.assertEqual(cs[0]['px'] + 1 + 1 <= 4, True)

    def test_no_overlap_alignment_and_density(self):
        rng = np.random.default_rng(7)
        sizes = [(int(a), int(b)) for a, b in zip(rng.integers(1, 40, 4000), rng.integers(1, 40, 4000))]
        sizes += [(1, 1)] * 5000 + [(300, 20), (20, 300), (500, 500)]
        cs = charts_of(sizes)
        W, H = lmbake.pack(cs)
        check_layout(self, cs, W, H)
        area = sum(c['w'] * c['h'] for c in cs)
        self.assertGreater(area / (W * H), 0.5)
        ws = np.array([c['w'] for c in cs]); hs = np.array([c['h'] for c in cs])
        r = lmbake.skyline_pack(ws, hs, W, 4096)
        self.assertGreater(area / (W * r[2]), 0.93, 'packing density of the skyline')

    def test_atlas_limit(self):
        cs = charts_of([(60, 60)] * 4096)                  # 64 x 64 each: exactly 4096 x 4096
        self.assertEqual(lmbake.pack(cs), (4096, 4096))
        check_layout(self, cs, 4096, 4096)
        with self.assertRaises(SystemExit):
            lmbake.pack(charts_of([(60, 60)] * 4097))

    def test_tiny_charts_four_times_denser_than_a_two_texel_gutter(self):
        cs = charts_of([(1, 1)] * 200000)                  # 200000 x 16 = 3.2 M texels; with a gutter of 2 each is 8 x 8 = 12.8 M
        W, H = lmbake.pack(cs)
        check_layout(self, cs, W, H)
        self.assertLessEqual(W * H, 4096 * 1024 * 2)

    def test_deterministic(self):
        sizes = [(i % 17 + 1, (i * 7) % 23 + 1) for i in range(500)]
        a = charts_of(sizes); b = charts_of(sizes)
        self.assertEqual(lmbake.pack(a), lmbake.pack(b))
        self.assertEqual([(c['x'], c['y']) for c in a], [(c['x'], c['y']) for c in b])

    def test_too_wide_raises(self):
        with self.assertRaises(SystemExit):
            lmbake.pack(charts_of([(5000, 4)]))


class Dilate(unittest.TestCase):
    def test_gutter_takes_its_own_charts_texel(self):
        valid = np.zeros((4, 8), bool)
        valid[1, 0] = True            # chart 0 (x 0..3): its texel sits on its left edge
        valid[1, 4] = True            # chart 1 (x 4..7): its texel sits on its left edge, right next to chart 0
        rects = [(0, 0, 4, 4), (4, 0, 4, 4)]
        iy, ix = lmbake.nearest_valid(valid, rects)
        self.assertTrue((ix[:, :4] == 0).all() and (ix[:, 4:] == 4).all() and (iy == 1).all())
        gy, gx = lmbake.nearest_valid(valid)
        self.assertFalse((gx[:, :4] == 0).all(), 'the global search crosses the chart border (what the rectangles fix)')


if __name__ == '__main__':
    unittest.main()
