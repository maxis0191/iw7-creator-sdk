"""reference_zone.py: own rows stay, stock rows become references, a stock-named file the build rewrote stays, `!` line for changed data content."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import reference_zone  # noqa: E402


def w(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', newline='\n').write(text)


class T(unittest.TestCase):
    def test_classify(self):
        with tempfile.TemporaryDirectory() as d:
            dumps, work, tree = (os.path.join(d, x) for x in ('dumps', 'work', 'tree'))
            w(os.path.join(dumps, 'cp_zmb', 'cp_zmb.csv'), 'material,stock_mat\nrawfile,vision/cp_zmb_x.vision\nrawfile,same.gsc\nxmodel,stock_model\n')
            w(os.path.join(dumps, 'cp_zmb', 'vision', 'cp_zmb_x.vision'), 'stock')
            w(os.path.join(dumps, 'cp_zmb', 'same.gsc'), 'same')
            w(tree + '/vision/cp_zmb_x.vision', 'changed')
            w(tree + '/same.gsc', 'same')
            w(os.path.join(work, 'zone_source', 'cp_t.csv'),
              'require,techsets_cp_zmb\nmaterial,stock_mat\nmaterial,own_mat\ngfx_map,maps/cp/cp_t.d3dbsp\nrawfile,vision/cp_zmb_x.vision\nrawfile,same.gsc\nxmodel,stock_model\n')
            out = os.path.join(d, 'um', 'cp_t.base')
            reference_zone.main([work, 'cp_t', '--dumps', dumps, '--tree', tree, '--out-base', out])
            rows = open(os.path.join(work, 'zone_source', 'cp_t.csv')).read().split()
            self.assertIn('material,own_mat', rows)
            self.assertIn('gfx_map,maps/cp/cp_t.d3dbsp', rows)
            self.assertIn('rawfile,vision/cp_zmb_x.vision', rows)      # the build wrote it under a stock name (one link)
            self.assertNotIn('material,stock_mat', rows)
            self.assertNotIn('xmodel,stock_model', rows)
            base = open(out).read().split('\n')
            self.assertEqual(base[:2], ['techsets_cp_zmb resident', 'cp_zmb resident'])
            self.assertIn('!rawfile vision/cp_zmb_x.vision', base)


if __name__ == '__main__':
    unittest.main()
