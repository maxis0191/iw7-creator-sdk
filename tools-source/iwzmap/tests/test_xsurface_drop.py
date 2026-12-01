import os
import struct
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.dirname(HERE)
sys.path.insert(0, SDK)
sys.path.insert(0, os.path.join(SDK, 'catalog'))
sys.path.insert(0, os.path.join(SDK, 'station_zero', 'film'))
import xsurface_drop as X          # noqa: E402
import test_catalog as TC          # noqa: E402
import train_open as T             # noqa: E402


class DropTests(unittest.TestCase):
    def setUp(self):
        # two quads: one at x -10..-5, one at x 5..10
        self.verts = [(-10, 0, 0), (-5, 0, 0), (-5, 5, 0), (-10, 5, 0), (5, 0, 0), (10, 0, 0), (10, 5, 0), (5, 5, 0)]
        self.tris = [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7)]
        self.data = TC.make_xsurfs('car_lod0', self.verts, self.tris)

    def test_read_back(self):
        s = X.surfaces(self.data)
        self.assertEqual(len(s), 1)
        self.assertEqual(s[0]['tris'], self.tris)
        self.assertEqual(X.select(s[0], 'x>0'), [2, 3])
        self.assertEqual(X.select(s[0], 'x<0'), [0, 1])
        self.assertEqual(X.select(s[0], 'all'), [0, 1, 2, 3])

    def test_drop_keeps_size_and_other_triangles(self):
        out = X.drop_triangles(self.data, {0: [2, 3]})
        self.assertEqual(len(out), len(self.data))
        s = X.surfaces(out)[0]
        self.assertEqual(X.live_triangles(s), 2)
        self.assertEqual(s['tris'][:2], self.tris[:2])
        self.assertEqual(X.select(s, 'x>0'), [])
        self.assertEqual(s['verts'], [tuple(map(float, v)) for v in self.verts])

    def test_bad_where(self):
        with self.assertRaises(ValueError):
            X.select(X.surfaces(self.data)[0], 'q>1')

    def test_clip_box(self):
        lo, hi = (0, 0, 0), (1, 1, 1)
        self.assertTrue(T.in_box([(0.5, 0.5, 0.5), (2, 0.5, 0.5), (0.5, 2, 0.5)], lo, hi))
        self.assertFalse(T.in_box([(2, 2, 2), (3, 2, 2), (2, 3, 2)], lo, hi))


@unittest.skipUnless(os.path.isfile(os.path.join(T.BANZAI, 'xsurface', 'iwz_t7e_subway_car_a_lod0.xsb')), 'banzai_v5 dump not on this machine')
class CarTests(unittest.TestCase):
    def test_open_models_on_the_real_car(self):
        with tempfile.TemporaryDirectory() as d:
            T.build(d)
            self.assertTrue(T.check(d))


if __name__ == '__main__':
    unittest.main()
