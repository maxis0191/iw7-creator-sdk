"""python -B -m unittest test_clearance   (run from this folder; synthetic one-camera document)"""
import json
import os
import tempfile
import unittest

import clearance as C


def make_doc(box_x):
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, 'layers'))
    objs = [{'id': 'cam1', 'kind': 'camera', 'name': 'c', 'origin': [0, 0, 60]},
            {'id': 'bin', 'kind': 'box', 'mode': 'clip', 'box': [box_x, -20, 0, box_x + 20, 20, 30]},
            {'id': 'poster', 'kind': 'decal', 'at': [2, 0, 40], 'size': [10, 10]},
            {'id': 'floor', 'kind': 'floor', 'rect': [-100, -100, 100, 100], 'z': 0, 'thick': 8}]
    with open(os.path.join(d, 'layers', 'a.json'), 'w') as f:
        json.dump({'schema': 'studio.layer/1', 'objects': objs}, f)
    return d


class T(unittest.TestCase):
    def test_near_fails(self):
        r = C.camera_clearance(make_doc(4))
        self.assertEqual([o['id'] for o in r['c']], ['bin'])
        self.assertEqual(r['c'][0]['dist'], 4.0)
        self.assertTrue(C.report(r))

    def test_far_passes(self):
        r = C.camera_clearance(make_doc(30))
        self.assertEqual(r['c'], [])
        self.assertFalse(C.report(r))

    def test_mesh_blocks_roof_does_not(self):
        d = make_doc(300)
        tris = [{'id': 'm', 'kind': 'mesh', 'mode': 'render', 'tris': [[[5, -5, 0], [5, 5, 0], [5, 0, 50]]]},
                {'id': 'roof', 'kind': 'mesh', 'tris': [[[5, -5, 70], [5, 5, 70], [5, 0, 80]]]}]
        with open(os.path.join(d, 'layers', 'b.json'), 'w') as f:
            json.dump({'objects': tris}, f)
        self.assertEqual([o['id'] for o in C.camera_clearance(d)['c']], ['m'])


if __name__ == '__main__':
    unittest.main()
