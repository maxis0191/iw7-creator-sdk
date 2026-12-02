"""station_zero/film/conformance.py: the bible-contents check on a tiny synthetic base and document. No Studio, no game."""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'station_zero', 'film'))
sys.path.insert(0, os.path.join(HERE, '..'))
import conformance as CF  # noqa: E402

BIBLE = {
    'classes': {'smg': ['smg', 'sub-machine gun'], 'rifle': ['rifle'], 'shotgun': ['shotgun'], 'pistol': ['pistol', 'revolver']},
    'weapon_class': {'iw7_m4_zm': 'rifle', 'iw7_revolver_zm': 'pistol'},
    'perk_kinds': {'quickies': 'perk_machine_flash', 'double_takes': 'perk_machine_double'},
    'totals': {'wheel_positions': 2, 'door_points': 2000},
    'first_wheel_zone': 'hall',
    'zones': {
        'hall': {'n': 1, 'name': 'Hall', 'doc_zones': ['hall'], 'wall_buys': [{'class': 'smg', 'price': 1250}, {'class': 'shotgun', 'price': 750}], 'wheel': True, 'spawners': 2},
        'barn': {'n': 2, 'name': 'Barn', 'doc_zones': ['barn'], 'perks': ['quickies'], 'wall_buys': [{'class': 'rifle', 'price': 1500}], 'wheel': True, 'hatch': True, 'spawners': 1},
        'west': {'n': 3, 'name': 'Platform West', 'doc_zones': ['plat'], 'x_max': 0, 'perks': ['double_takes'], 'traps': ['third_rail'], 'wall_buys': []},
        'east': {'n': 4, 'name': 'Platform East', 'doc_zones': ['plat'], 'x_min': 0, 'power_breaker': True, 'wall_buys': []},
    },
    'doors': [{'id': 'D1', 'zones': ['hall', 'barn'], 'price': 1000}, {'id': 'D2', 'zones': ['west', 'east'], 'price': 1000}],
}
ENTS_WHEEL = ('{\n157 "script_struct"\n638 "spinner"\n497 "zmb_magic_wheel_spinner"\n543 "108 0 55.6"\n65 "0 0 0"\n}\n'
              '{\n157 "script_model"\n638 "out_of_order"\n497 "tag_origin"\n543 "100 0 37"\n}\n'
              '{\n157 "script_struct"\n822 "wheel_fx_spot"\n543 "108 -14 55.2"\n65 "0 0 0"\n}\n')


def layout(**kw):
    lay = {'zones': {'hall': {'box': [0, 0, -10, 500, 500, 100]}}, 'doors': [], 'spawners': [{'zone': 'hall', 'origin': [10, 10, 0]}, {'zone': 'hall', 'origin': [20, 10, 0]}],
           'interactions': [{'kind': 'magic_wheel', 'scriptable': 'pf141_auto1', 'origin': [100, 0, 0], 'yaw': 0, 'zone': 'hall'}], 'markers': [], 'quest': {}}
    lay.update(kw)
    return lay


def doc_objs():
    return [{'kind': 'zone', 'name': 'barn', 'box': [1000, 0, -10, 1500, 500, 100]}, {'kind': 'zone', 'name': 'plat', 'box': [-500, 600, -10, 500, 900, 100]},
            {'kind': 'wallbuy', 'at': [20, 20, 0], 'cost': 1250, 'weapon_class': 'smg'},
            {'kind': 'wallbuy', 'at': [30, 20, 0], 'cost': 800, 'weapon_class': 'shotgun'},
            {'kind': 'wallbuy', 'at': [1100, 20, 0], 'cost': 1500, 'weapon_class': 'rifle'},
            {'kind': 'door', 'name': 'd_hb', 'box': [500, 100, 0, 1000, 120, 100], 'cost': 1000, 'zones': ['hall', 'barn']},
            {'kind': 'spawner', 'at': [1200, 10, 0]}]


class Conf(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp()
        self.base = os.path.join(self.t, 'base')
        self.doc = os.path.join(self.t, 'doc')
        os.makedirs(self.base)
        os.makedirs(os.path.join(self.doc, 'layers'))

    def tearDown(self):
        shutil.rmtree(self.t, ignore_errors=True)

    def put(self, lay, ents=ENTS_WHEEL, gsc='level thread x;\n    set_magic_wheel_starting_location( "hall" );\n', objs=None):
        with open(os.path.join(self.base, 'layout.json'), 'w') as f:
            json.dump(lay, f)
        with open(os.path.join(self.base, 'ents.txt'), 'w', newline='') as f:
            f.write(ents)
        with open(os.path.join(self.base, 'cp_iwz.gsc'), 'w', newline='') as f:
            f.write(gsc)
        with open(os.path.join(self.doc, 'layers', 'a.json'), 'w') as f:
            json.dump({'schema': 'studio.layer/1', 'objects': doc_objs() if objs is None else objs}, f)

    def run_check(self):
        return CF.check(BIBLE, self.base, self.doc)

    def rows(self, rep, zone=None):
        src = rep['zones'][zone]['items'] if zone else rep['global']
        return {r['item']: r for r in src}

    def test_statuses_per_item(self):
        self.put(layout())
        rep = self.run_check()
        hall = self.rows(rep, 'hall')
        self.assertEqual(hall['wall buy smg 1250']['status'], 'ok')
        self.assertEqual(hall['wall buy shotgun 750']['status'], 'wrong price')                   # the document sells it at 800
        self.assertIn('800', hall['wall buy shotgun 750']['actual'])
        self.assertEqual(hall['wheel position']['status'], 'ok')
        self.assertEqual(hall['spawners']['status'], 'ok')
        barn = self.rows(rep, 'barn')
        self.assertEqual(barn['perk quickies']['status'], 'missing')
        self.assertEqual(barn['wall buy rifle 1500']['status'], 'ok')                              # a document wall buy, placed in the barn's box
        self.assertEqual(barn['wheel position']['status'], 'missing')
        self.assertEqual(barn['Capsule Post hatch']['status'], 'missing')
        g = self.rows(rep)
        self.assertEqual(g['door D1 hall/barn']['status'], 'ok')
        self.assertEqual(g['door D2 west/east']['status'], 'missing')
        self.assertEqual(g['first wheel of the match']['status'], 'ok')
        self.assertEqual(g['wheel positions in all']['status'], 'missing')
        s = rep['summary']
        self.assertEqual(s['wrong price'], 2)                                                      # the shotgun and the door points (1000 of 2000)
        self.assertGreater(s['missing'], 4)

    def test_wrong_place_when_the_item_stands_in_another_zone(self):
        lay = layout(interactions=[{'kind': 'magic_wheel', 'scriptable': 'pf141_auto1', 'origin': [100, 0, 0], 'yaw': 0},
                                   {'kind': 'perk_machine_double', 'origin': [0, 700, 0], 'yaw': 0, 'parameters': 'requires_power'},
                                   {'kind': 'perk_machine_flash', 'origin': [20, 50, 0], 'yaw': 0}],
                     markers=[{'kind': 'hatch', 'id': 'X', 'origin': [10, 10, 0]}], quest={'trap_third_rail_fusebox': {'origin': [300, 700, 0]}})
        self.put(lay)
        rep = self.run_check()
        self.assertEqual(self.rows(rep, 'barn')['perk quickies']['status'], 'wrong place')         # Quickies stands in the hall
        self.assertEqual(self.rows(rep, 'barn')['Capsule Post hatch']['status'], 'wrong place')    # the one hatch stands in the hall
        self.assertEqual(self.rows(rep, 'west')['perk double_takes']['status'], 'ok')              # x 0 is the split of Platform A: x <= 0 is west
        self.assertEqual(self.rows(rep, 'west')['trap Third Rail']['status'], 'wrong place')       # the fuse box stands at x 300 = east

    def test_a_wheel_missing_its_blocks_is_missing_and_the_first_wheel_zone_is_read(self):
        self.put(layout(), ents='', gsc='    set_magic_wheel_starting_location( "barn" );\n')
        rep = self.run_check()
        w = self.rows(rep, 'hall')['wheel position']
        self.assertEqual(w['status'], 'missing')
        self.assertIn('spinner', w['detail'])
        self.assertEqual(self.rows(rep)['first wheel of the match']['status'], 'wrong place')

    def test_extras_and_unpriced_base_wall_buy(self):
        lay = layout()
        lay['interactions'] += [{'kind': 'iw7_m4_zm', 'origin': [1300, 50, 64], 'yaw': 0, 'groupname': 'wall_buy'}, {'kind': 'iw7_revolver_zm', 'origin': [50, 50, 64], 'groupname': 'wall_buy'}]
        self.put(lay, objs=[o for o in doc_objs() if o['kind'] != 'wallbuy' or o['cost'] != 1500])
        gsc = 'set_magic_wheel_starting_location( "hall" )\n    table[table.size] = iwz_price( ( 1300, 50, 64 ), "iw7_m4_zm", 1500 );\n'
        self.put(lay, objs=[o for o in doc_objs() if o['kind'] != 'wallbuy' or o['cost'] != 1500], gsc=gsc)
        rep = self.run_check()
        self.assertEqual(self.rows(rep, 'barn')['wall buy rifle 1500']['status'], 'ok')           # the base's rifle, priced by a row of the level script
        self.assertEqual([e['item'] for e in rep['extras'] if e['item'].startswith('wall buy')], ['wall buy pistol None'])
        self.put(lay, objs=[o for o in doc_objs() if o['kind'] != 'wallbuy' or o['cost'] != 1500])
        rep = self.run_check()
        self.assertEqual(self.rows(rep, 'barn')['wall buy rifle 1500']['status'], 'wrong price')   # no price row: it sells at the stock price, and the table says so
        self.assertIn('stock', self.rows(rep, 'barn')['wall buy rifle 1500']['actual'])

    def test_cli_writes_json_and_strict_exit(self):
        self.put(layout())
        bp = os.path.join(self.t, 'bible.json')
        json.dump(BIBLE, open(bp, 'w'))
        out = os.path.join(self.t, 'o.json')
        self.assertEqual(CF.main(['--base', self.base, '--doc', self.doc, '--bible', bp, '--json', out]), 0)
        self.assertEqual(json.load(open(out))['summary']['items'], len(sum([z['items'] for z in json.load(open(out))['zones'].values()], [])) + len(json.load(open(out))['global']))
        self.assertEqual(CF.main(['--base', self.base, '--doc', self.doc, '--bible', bp, '--strict']), 1)


if __name__ == '__main__':
    unittest.main()
