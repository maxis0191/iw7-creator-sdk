"""station_zero/film/base_compose.py (T0): the verbs on a tiny synthetic base, the conflict refusal, the fixed order, purity. No Studio, no game."""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'station_zero', 'film'))
sys.path.insert(0, os.path.join(HERE, '..'))
import base_compose as C  # noqa: E402

ENTS = ('{\n157 "script_model"\n822 "iwz_power_fixture"\n497 "mp_dart_lightfluo"\n543 "10 10 50"\n65 "0 0 0"\n}\n'
        '{\n157 "script_struct"\n822 "interaction"\n638 "perk_machine_a"\n543 "100 100 0"\n65 "0 0 0"\n}\n'
        '{\n157 "script_struct"\n822 "dog_spawner"\n543 "600 600 0"\n}\n'
        '{\n157 "info_volume"\n822 "spawn_volume"\n543 "0 0 0"\n497 "?IWZ0"\n636 "hall"\n}\n'
        '{\n157 "info_volume"\n822 "spawn_volume"\n543 "600 600 0"\n497 "?IWZ1"\n636 "side"\n}\n'
        '{\n157 "info_volume"\n822 "spawn_volume"\n543 "1200 0 0"\n497 "?IWZ2"\n636 "end"\n}\n')
GSC = 'main()\n{\n    level thread scripts\\cp\\maps\\cp_iwz\\cp_iwz_terminus::init();\n    iwz_fx( "x" );\n    level.iwz_trap_max = ( 2600, 1600, -350 );\n}\n'


def layout():
    return {'map': 'cp_iwz', 'modules': [], 'markers': [], 'volumes': [{'name': 'hall', 'zone': 'hall', 'box': [0, 0, 0, 500, 500, 100]}, {'name': 'side', 'zone': 'side', 'box': [500, 500, 0, 900, 900, 100]},
                                                                           {'name': 'end', 'zone': 'end', 'box': [1100, 0, 0, 1500, 500, 100]}],
            'zones': {'hall': {'box': [0, 0, 0, 500, 500, 100]}, 'side': {'box': [500, 500, 0, 900, 900, 100]}, 'end': {'box': [1100, 0, 0, 1500, 500, 100]}},
            'doors': [{'name': 'd_hall_side', 'target': 'pf_1', 'zones': ['hall', 'side']}, {'name': 'd_side_end', 'target': 'pf_2', 'zones': ['side', 'end']}],
            'lights': [{'zone': 'hall', 'origin': [10, 10, 90], 'group': 'power'}, {'zone': 'hall', 'origin': [20, 20, 90], 'group': 'emergency', 'cue': 'perk_machine_a'},
                       {'zone': 'side', 'origin': [650, 650, 90], 'group': 'power'}, {'zone': 'end', 'origin': [1200, 100, 90], 'group': 'power'}],
            'light_groups': {'emergency': 1, 'power': 3, 'flicker': 0},
            'spawners': [{'zone': 'side', 'origin': [600, 600, 0]}],
            'interactions': [{'kind': 'perk_machine_a', 'origin': [100, 100, 0], 'yaw': 0}, {'kind': 'door', 'area': 'side', 'target': 'pf_1', 'origin': [500, 500, 0]},
                             {'kind': 'door', 'area': 'hall', 'target': 'pf_1', 'origin': [490, 500, 0]}],
            'blockers': [{'target': 'pf_1'}, {'target': 'pf_2'}],
            'models': [{'targetname': 'iwz_power_fixture', 'origin': [10, 10, 50], 'zone': None}],
            'quest': {'volume': {'box': [0, 0, 0, 100, 100, 100]}}, 'views': {'interact': [[1, 2, 3, 4, 5.5]], 'fp': [], 'side': [[1]]},
            'openings': [{'name': 'd_hall_side', 'kind': 'door', 'walls': {'hall': 1, 'side': 2}}], 'thresholds': []}


class Synth(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp()
        self.root = os.path.join(self.t, 'root')
        os.makedirs(os.path.join(self.root, 'modules'))
        with open(os.path.join(self.root, 'layout.json'), 'w', newline='') as f:
            json.dump(layout(), f, indent=1)
        for n, s in (('ents.txt', ENTS), ('cp_iwz.gsc', GSC), ('triggers.txt', '28000001 1 1 1\n28000001 2 2 2\n28000001 3 3 3\n'),
                     ('smodels.txt', 'm_a 10 10 10 0 0 0 1\nm_b 600 600 10 0 0 0 1\niwz_post_tube 600 600 10 0 0 0 1\n'),
                     ('scriptables.txt', 'pf_1 0 500 500 0 0\nperk_sign 0 100 100 0 0\n'), ('lighting.txt', 'ambient 1 1 1 1\nroom -64 -64 -64 564 564 164 1 1 1 1\n'),
                     ('probes.txt', 'room -48 -48 -48 548 548 148 1 1 1 1\n'), ('build.json', '{"version":1,"submodels":{"gap_regions":["portal:d_hall_side"]}}')):
            with open(os.path.join(self.root, n), 'w', newline='') as f:
                f.write(s)
        self.ed = os.path.join(self.t, 'edits')
        os.makedirs(self.ed)

    def tearDown(self):
        shutil.rmtree(self.t, ignore_errors=True)

    def edits(self, name, ops):
        with open(os.path.join(self.ed, name + '.json'), 'w') as f:
            json.dump({'section': name, 'ops': ops}, f)

    def order(self, *names):
        with open(os.path.join(self.ed, 'ORDER'), 'w') as f:
            f.write('# order\n' + '\n'.join(names) + '\n')

    def run_compose(self, out='out', **kw):
        return C.compose(self.root, os.path.join(self.t, out), self.ed, **kw)

    def lay(self, out='out'):
        return json.load(open(os.path.join(self.t, out, 'layout.json')))

    def txt(self, name, out='out'):
        return open(os.path.join(self.t, out, name), newline='').read()

    # one test per verb
    def test_remove_box_keep_and_recount(self):
        self.edits('a', [{'verb': 'remove_box', 'table': 'lights', 'where': {'zone': 'hall'}, 'keep': [{'has': 'cue'}]},
                         {'verb': 'remove_box', 'table': 'ents', 'where': {'classname': 'script_model', 'model_glob': ['mp_dart_*'], 'box': [0, 0, 0, 50, 50, 100]}},
                         {'verb': 'remove_box', 'table': 'gsc_lines', 'contains': 'iwz_fx('}])
        self.order('a')
        rep = self.run_compose()
        lay = self.lay()
        self.assertEqual([x['origin'][0] for x in lay['lights']], [20, 650, 1200])
        self.assertEqual(lay['light_groups'], {'emergency': 1, 'power': 2, 'flicker': 0})
        self.assertNotIn('mp_dart_lightfluo', self.txt('ents.txt'))
        self.assertEqual(self.txt('ents.txt').count('{'), 5)
        self.assertNotIn('iwz_fx(', self.txt('cp_iwz.gsc'))
        self.assertEqual(rep['sections']['a'][0]['removed'], 1)

    def test_set_audio_edits_a_copy_of_the_spec(self):
        spec = os.path.join(self.t, 'spec.json')
        json.dump({'soundscape': {'power': {'at': [], 'hum': 'h'}, 'lonely': [1, 2]}}, open(spec, 'w'))
        bj = json.load(open(os.path.join(self.root, 'build.json')))
        bj['audio'] = {'layout_spec': spec.replace(chr(92), '/')}
        json.dump(bj, open(os.path.join(self.root, 'build.json'), 'w'))
        self.edits('a', [{'verb': 'set_audio', 'path': 'soundscape.power.at', 'value': [{'at': [1, 2, 3], 'zone': 'hall'}]}, {'verb': 'set_audio', 'path': 'soundscape.lonely.1', 'value': 9}])
        self.order('a')
        self.run_compose()
        out = json.load(open(os.path.join(self.t, 'out', 'audio_layout.json')))
        self.assertEqual(out['soundscape']['power']['at'], [{'at': [1, 2, 3], 'zone': 'hall'}])
        self.assertEqual(out['soundscape']['lonely'], [1, 9])
        self.assertTrue(json.load(open(os.path.join(self.t, 'out', 'build.json')))['audio']['layout_spec'].endswith('/out/audio_layout.json'))
        self.assertEqual(json.load(open(spec))['soundscape']['power']['at'], [])           # the original is never written

    def test_set_path_and_fields(self):
        self.edits('a', [{'verb': 'set', 'path': 'quest.volume.box[3]', 'value': 197.5}, {'verb': 'set', 'table': 'lights', 'where': {'zone': 'side'}, 'fields': {'zone': 'hall'}, 'expect': 1},
                         {'verb': 'set', 'path': 'zones.hall.box[0:3]', 'value': [9, 9, 9]}, {'verb': 'set', 'path': 'nothing.here', 'value': 1, 'optional': True}])
        self.order('a')
        self.run_compose()
        lay = self.lay()
        self.assertEqual(lay['quest']['volume']['box'], [0, 0, 0, 197.5, 100, 100])
        self.assertEqual(lay['zones']['hall']['box'][:3], [9, 9, 9])
        self.assertEqual(lay['lights'][2]['zone'], 'hall')

    def test_move_rows_ents_views_scriptables_atomic(self):
        self.edits('a', [{'verb': 'move', 'table': 'interactions', 'moves': [{'where': {'kind': 'perk_machine_a'}, 'near': {'at': [100, 100, 0], 'tol': 1.0}, 'to': [200, 100.0, None], 'yaw': 90}]},
                         {'verb': 'move', 'target': 'ents', 'moves': [{'where': {'name': 'perk_machine_a'}, 'near': {'at': [100, 100, 0], 'tol': 1.0}, 'to': [200, 100, 0], 'yaw': 90}]},
                         {'verb': 'move', 'target': 'scriptables', 'moves': [{'name': 'perk_sign', 'near': [100, 100, 0], 'to': [200, 100, 0], 'yaw': 90}]},
                         {'verb': 'move', 'target': 'views', 'moves': [{'from': [1, 2, 3, 4, 5.5], 'to': [9, 9, 9, 9, 9.5]}]}])
        self.order('a')
        self.run_compose()
        lay = self.lay()
        self.assertEqual(lay['interactions'][0]['origin'], [200, 100.0, 0])
        self.assertEqual(lay['interactions'][0]['yaw'], 90)
        self.assertIn('543 "200 100 0"', self.txt('ents.txt'))
        self.assertIn('perk_sign 0 200 100 0 90', self.txt('scriptables.txt'))
        self.assertEqual(lay['views']['interact'][0], [9, 9, 9, 9, 9.5])

    def test_move_swap_is_decided_on_the_untouched_rows(self):
        lay = layout()
        lay['interactions'] = [{'kind': 'a', 'origin': [0, 0, 0]}, {'kind': 'b', 'origin': [10, 0, 0]}]
        with open(os.path.join(self.root, 'layout.json'), 'w') as f:
            json.dump(lay, f)
        self.edits('a', [{'verb': 'move', 'table': 'interactions', 'moves': [{'where': {'kind': 'a'}, 'to': [10, 0, 0]}, {'where': {'kind': 'b'}, 'to': [0, 0, 0]}]}])
        self.order('a')
        self.run_compose()
        self.assertEqual([r['origin'] for r in self.lay()['interactions']], [[10, 0, 0], [0, 0, 0]])

    def test_move_expect_fails_loudly(self):
        self.edits('a', [{'verb': 'move', 'table': 'interactions', 'moves': [{'where': {'kind': 'nothing'}, 'to': [1, 1, 1]}]}])
        self.order('a')
        with self.assertRaises(C.EditError):
            self.run_compose()

    def test_add_ents_gsc_insert_replace(self):
        self.edits('a', [{'verb': 'add_ents', 'blocks': [{'classname': 'script_model', 'targetname': 'sh', 'model': 'm', 'origin': [1, 2, 3.5], 'angles': [0, 90, 0]}]},
                         {'verb': 'gsc_insert', 'anchor': '    iwz_fx( "x" );', 'lines': ['    // inserted']},
                         {'verb': 'gsc_replace', 'old': '( 2600, 1600, -350 )', 'new': '( 197.5, 1600, -350 )'}])
        self.order('a')
        self.run_compose()
        self.assertTrue(self.txt('ents.txt').endswith('{\n157 "script_model"\n822 "sh"\n497 "m"\n543 "1 2 3.5"\n65 "0 90 0"\n}\n'))
        g = self.txt('cp_iwz.gsc')
        self.assertIn('    iwz_fx( "x" );\n    // inserted\n', g)
        self.assertIn('197.5', g)

    def test_rezone_and_lighting_room(self):
        self.edits('a', [{'verb': 'rezone', 'table': 'lights', 'from_zone': 'hall', 'outside_box': [0, 0, 0, 15, 15, 100]},
                         {'verb': 'set_lighting_room', 'box': [-64, -64, -64, 564, 564, 164], 'rgb': [0.5, 0.25, 0.125]}])
        self.order('a')
        self.run_compose()
        self.assertEqual(self.lay()['lights'][1]['zone'], 'hall')
        self.assertIn('room -64 -64 -64 564 564 164 0.500 0.250 0.125 1', self.txt('lighting.txt'))

    def test_remove_room(self):
        self.edits('a', [{'verb': 'remove_room', 'zone': 'side', 'doors': ['d_hall_side', 'd_side_end']}])
        self.order('a')
        rep = self.run_compose()
        lay = self.lay()
        self.assertNotIn('side', lay['zones'])
        self.assertEqual([d['name'] for d in lay['doors']], [])
        self.assertEqual([v['name'] for v in lay['volumes']], ['hall', 'end'])
        self.assertEqual(lay['blockers'], [])
        self.assertEqual(len(lay['interactions']), 1)
        self.assertEqual(lay['views'], {'interact': [[1, 2, 3, 4, 5.5]], 'fp': []})
        e = self.txt('ents.txt')
        self.assertNotIn('dog_spawner', e)
        self.assertIn('497 "?IWZ0"', e)
        self.assertIn('497 "?IWZ1"', e)                      # the volume after the room moved down by one
        self.assertNotIn('?IWZ2', e)
        self.assertEqual(self.txt('triggers.txt'), '28000001 1 1 1\n28000001 3 3 3\n')
        self.assertEqual(self.txt('smodels.txt').split('\n')[:2], ['m_a 10 10 10 0 0 0 1', 'iwz_post_tube 600 600 10 0 0 0 1'])      # the Post's rows stay
        self.assertNotIn('pf_1', self.txt('scriptables.txt'))
        self.assertEqual(rep['cuts'][0]['room_box'], [500.0, 500.0, 0.0, 900.0, 900.0, 100.0])
        self.assertEqual(rep['cuts'][0]['box'], [484.0, 484.0, -16.0, 916.0, 916.0, 116.0])       # the room's walls stand outside its box: the cut grows by the wall thickness
        self.assertTrue(os.path.isfile(os.path.join(self.t, 'out', 'cuts.json')))
        self.assertEqual(json.load(open(os.path.join(self.t, 'out', 'build.json')))['submodels']['gap_regions'], [])

    def test_remove_room_wrong_doors_refused(self):
        self.edits('a', [{'verb': 'remove_room', 'zone': 'side', 'doors': ['d_hall_side']}])
        self.order('a')
        with self.assertRaises(C.EditError):
            self.run_compose()

    # the conflict refusal, the order, purity
    def test_two_sections_editing_one_row_conflict(self):
        self.edits('a', [{'verb': 'move', 'table': 'interactions', 'moves': [{'where': {'kind': 'perk_machine_a'}, 'to': [5, 5, 0]}]}])
        self.edits('b', [{'verb': 'set', 'table': 'interactions', 'where': {'kind': 'perk_machine_a'}, 'fields': {'yaw': 180}}])
        self.order('a', 'b')
        with self.assertRaises(C.Conflict) as cm:
            self.run_compose()
        self.assertIn('a and b', str(cm.exception).replace('sections ', ''))

    def test_remove_room_keeps_a_row_moved_into_the_box(self):
        # section a moves a door row (layout) and a machine (ents) into the box of `side`; b, a later section, removes the room: the moved rows stay and are reported
        self.edits('a', [{'verb': 'move', 'table': 'interactions', 'moves': [{'where': {'kind': 'door', 'area': 'hall'}, 'to': [650, 650, 0]}]},
                         {'verb': 'move', 'target': 'ents', 'moves': [{'where': {'name': 'perk_machine_a'}, 'near': {'at': [100, 100, 0], 'tol': 1.0}, 'to': [700, 700, 0], 'yaw': 0}]}])
        self.edits('b', [{'verb': 'remove_room', 'zone': 'side'}])
        self.order('a', 'b')
        rep = self.run_compose()
        self.assertEqual([r['origin'] for r in self.lay()['interactions'] if r['kind'] == 'door'], [[650, 650, 0]])
        self.assertIn('543 "700 700 0"', self.txt('ents.txt'))
        self.assertNotIn('dog_spawner', self.txt('ents.txt'))                 # an unmoved row of the box still goes
        kept = [x for r in rep['sections']['b'] for x in r.get('kept', [])]
        self.assertTrue(any('moved here by a' in x for x in kept), kept)
        self.assertEqual(len([x for x in kept if x.startswith('kept: moved here by a')]), 2)

    def test_remove_room_keeps_a_row_moved_in_the_same_section_and_remove_box_too(self):
        self.edits('a', [{'verb': 'move', 'target': 'ents', 'moves': [{'where': {'name': 'perk_machine_a'}, 'near': {'at': [100, 100, 0], 'tol': 1.0}, 'to': [700, 700, 0], 'yaw': 0}]},
                         {'verb': 'remove_box', 'table': 'ents', 'where': {'box': [650, 650, 0, 750, 750, 10]}, 'expect': 0},
                         {'verb': 'remove_room', 'zone': 'side'}])
        self.order('a')
        rep = self.run_compose()
        self.assertIn('543 "700 700 0"', self.txt('ents.txt'))
        self.assertTrue(any('kept: moved here by a' in x for r in rep['sections']['a'] for x in r.get('kept', [])))

    def test_cut_box_grows_by_the_wall_and_stops_at_staying_rooms(self):
        import base_rooms as R
        room = [0, 0, 0, 100, 100, 50]
        self.assertEqual(R.cut_box(room, []), [-16, -16, -16, 116, 116, 66])
        self.assertEqual(R.cut_box(room, [[100, 0, 0, 200, 100, 50]])[3], 100)                        # shares the plane x 100: no growth there
        self.assertEqual(R.cut_box(room, [[108, 0, 0, 200, 100, 50]])[3], 108)                        # a gap of 8: the cut stops at the neighbour
        self.assertEqual(R.cut_box(room, [[100, 100, 0, 200, 200, 50]]), [-16, -16, -16, 116, 116, 66])   # touching only at an edge: not a neighbour
        self.assertEqual(R.cut_box(room, [[0, 0, -20, 100, 100, 0]])[2], 0)                           # a room below

    def _audio_base(self, anchor_zone='side'):
        spec = os.path.join(self.t, 'spec.json')
        json.dump({'soundscape': {'power': {'at': [{'at': [1, 2, 3], 'zone': anchor_zone}], 'hum': 'h'}}}, open(spec, 'w'))
        bj = json.load(open(os.path.join(self.root, 'build.json')))
        bj['audio'] = {'layout_spec': spec.replace(chr(92), '/')}
        json.dump(bj, open(os.path.join(self.root, 'build.json'), 'w'))

    def test_remove_room_refuses_to_leave_an_audio_list_empty(self):
        self._audio_base()
        self.edits('a', [{'verb': 'remove_room', 'zone': 'side'}])
        self.order('a')
        with self.assertRaises(C.EditError) as cm:
            self.run_compose()
        self.assertIn('soundscape.power.at', str(cm.exception))
        self.assertIn('section a', str(cm.exception))

    def test_audio_list_named_again_by_set_audio_passes(self):
        self._audio_base()
        self.edits('a', [{'verb': 'remove_room', 'zone': 'side'}, {'verb': 'set_audio', 'path': 'soundscape.power.at', 'value': [{'at': [9, 9, 9], 'zone': 'hall'}]}])
        self.order('a')
        self.run_compose()
        self.assertEqual(json.load(open(os.path.join(self.t, 'out', 'audio_layout.json')))['soundscape']['power']['at'][0]['zone'], 'hall')

    def test_audio_list_of_another_room_untouched(self):
        self._audio_base('hall')
        self.edits('a', [{'verb': 'remove_room', 'zone': 'side'}])
        self.order('a')
        self.run_compose()

    def test_same_section_may_touch_a_row_twice(self):
        self.edits('a', [{'verb': 'set', 'table': 'interactions', 'where': {'kind': 'perk_machine_a'}, 'fields': {'yaw': 1}},
                         {'verb': 'set', 'table': 'interactions', 'where': {'kind': 'perk_machine_a'}, 'fields': {'yaw': 2}}])
        self.order('a')
        self.run_compose()
        self.assertEqual(self.lay()['interactions'][0]['yaw'], 2)

    def test_order_file_decides_and_extra_goes_last(self):
        self.edits('a', [{'verb': 'set', 'table': 'lights', 'where': {'zone': 'end'}, 'fields': {'group': 'a'}}])
        self.edits('b', [{'verb': 'set', 'table': 'spawners', 'where': {'zone': 'side'}, 'fields': {'kind': 'b'}}])
        self.order('b', 'a')
        extra = os.path.join(self.t, 'x.json')
        json.dump({'section': 'x', 'ops': [{'verb': 'remove_box', 'table': 'lights', 'where': {'zone': 'side'}}]}, open(extra, 'w'))
        rep = self.run_compose(extra=[extra])
        self.assertEqual(rep['order'], ['b', 'a', 'x'])
        self.assertEqual([x['zone'] for x in self.lay()['lights']], ['hall', 'hall', 'end'])

    def test_pure_and_rerunnable(self):
        self.edits('a', [{'verb': 'remove_box', 'table': 'lights', 'where': {'zone': 'hall'}}])
        self.order('a')
        self.run_compose('o1')
        self.run_compose('o1')
        self.run_compose('o2')
        for f in ('layout.json', 'ents.txt', 'cp_iwz.gsc'):
            self.assertEqual(self.txt(f, 'o1'), self.txt(f, 'o2'))
        self.assertIn('"zone": "hall"', open(os.path.join(self.root, 'layout.json')).read())          # the root is never written

    def test_unknown_verb(self):
        self.edits('a', [{'verb': 'nope'}])
        self.order('a')
        with self.assertRaises(C.EditError):
            self.run_compose()

    def test_selectors(self):
        row = {'zone': 'z', 'origin': [1, 2, 3], 'cue': 'x', 'name': 'hall_a', 'model': 'mp_dart_1'}
        self.assertTrue(C.match(row, {'zone': 'z', 'box': [0, 0, 0, 5, 5, 5], 'has': 'cue', 'name_prefix': 'hall_', 'model_glob': ['mp_*']}))
        self.assertFalse(C.match(row, {'near': {'at': [1, 2, 4], 'tol': 1.0, 'strict': True}}))
        self.assertTrue(C.match(row, {'near': {'at': [1, None, 4], 'tol': 1.0}}))
        self.assertTrue(C.match(row, {'any': [{'zone': 'q'}, {'cue': 'x'}], 'not': {'zone': 'q'}}))
        self.assertTrue(C.match(row, {'box_xy': [0, 0, 2, 3]}))

    # T0b: move_machine and move_starts
    def _machine_root(self):
        lay = json.load(open(os.path.join(self.root, 'layout.json')))
        lay['models'].append({'zone': None, 'model': 'iwz_perk_machine_a', 'origin': [100, 100, 0], 'yaw': 0, 'targetname': 'iwz_perk_body'})
        lay['views']['interact'] = [[210, 100, 0, 180.0, 28.6], [210, 400, 0, 180.0, 28.6], [1, 2, 3, 4, 5.5]]
        lay['starts'] = [[5, 5, 0], [15, 5, 0]]
        lay['lights'][1]['origin'] = [100, 100, 90]
        lay['interactions'][0]['parameters'] = 'requires_power'
        json.dump(lay, open(os.path.join(self.root, 'layout.json'), 'w'), indent=1)
        with open(os.path.join(self.root, 'ents.txt'), 'a', newline='') as f:
            f.write('{\n157 "script_struct"\n822 "default_player_start"\n543 "5 5 0"\n65 "0 270 0"\n}\n{\n157 "script_struct"\n822 "default_player_start"\n543 "15 5 0"\n65 "0 270 0"\n}\n')
        with open(os.path.join(self.root, 'cp_iwz.gsc'), 'w', newline='') as f:
            f.write(GSC.replace('    iwz_fx( "x" );', '    level.initial_active_volumes = [ "hall" ];'))

    def test_move_machine_moves_every_row(self):
        self._machine_root()
        op = {'verb': 'move_machine', 'kind': 'perk_machine_a', 'from': [100, 100, 0], 'to': [700.0, 600.0, 10.0], 'yaw': 90.0, 'zone': 'side', 'parameters': ''}
        self.edits('a', [op])
        self.order('a')
        rep = self.run_compose()
        lay = self.lay()
        row = lay['interactions'][0]
        self.assertEqual((row['origin'], row['yaw'], row['zone'], 'parameters' in row), ([700.0, 600.0, 10.0], 90.0, 'side', False))
        self.assertEqual(lay['lights'][1]['origin'], [700.0, 600.0, 100])           # the cue light keeps its height above the floor (+10)
        self.assertEqual((lay['models'][-1]['origin'], lay['models'][-1]['yaw']), ([700.0, 600.0, 10.0], 90.0))
        # the view looked at the machine from +x (yaw 180); the machine turned by +90, so the view turns with it about the machine: offset (110, 0) -> (0, 110)
        v = lay['views']['interact']
        self.assertEqual(v[0][:4], [700, 710, 10, 270.0])
        self.assertEqual(v[1], [210, 400, 0, 180.0, 28.6])                         # a view that does not look at the machine is left alone
        ents = self.txt('ents.txt')
        self.assertIn('543 "700 600 10"', ents)
        self.assertEqual(ents.count('perk_machine_a'), 1)
        self.assertNotIn('61049', ents)
        self.assertIn('perk_sign 0 700 600 10 90', self.txt('scriptables.txt'))
        r = rep['sections']['a'][0]
        self.assertEqual((r['interactions'], r['lights'], r['models'], r['ents'], r['scriptables'], r['views']), (1, 1, 1, 1, 1, 1))

    def test_move_machine_needs_exactly_one_interactions_row(self):
        self._machine_root()
        self.edits('a', [{'verb': 'move_machine', 'kind': 'perk_machine_a', 'from': [900, 900, 0], 'to': [1, 1, 0], 'yaw': 0.0}])
        self.order('a')
        with self.assertRaises(C.EditError):
            self.run_compose()

    def test_move_machine_batch_swaps(self):
        self._machine_root()
        lay = json.load(open(os.path.join(self.root, 'layout.json')))
        lay['interactions'].append({'kind': 'perk_machine_b', 'origin': [800, 800, 0], 'yaw': 180})
        json.dump(lay, open(os.path.join(self.root, 'layout.json'), 'w'), indent=1)
        self.edits('a', [{'verb': 'move_machine', 'machines': [{'kind': 'perk_machine_a', 'from': [100, 100, 0], 'to': [800, 800, 0], 'yaw': 180},
                                                                {'kind': 'perk_machine_b', 'from': [800, 800, 0], 'to': [100, 100, 0], 'yaw': 0}]}])
        self.order('a')
        self.run_compose()
        k = {r['kind']: r['origin'] for r in self.lay()['interactions'] if r['kind'].startswith('perk')}
        self.assertEqual(k, {'perk_machine_a': [800, 800, 0], 'perk_machine_b': [100, 100, 0]})

    def test_move_machine_conflicts_with_another_section(self):
        self._machine_root()
        self.edits('a', [{'verb': 'move_machine', 'kind': 'perk_machine_a', 'from': [100, 100, 0], 'to': [200, 200, 0], 'yaw': 0}])
        self.edits('b', [{'verb': 'move_machine', 'kind': 'perk_machine_a', 'from': [200, 200, 0], 'to': [300, 300, 0], 'yaw': 0}])
        self.order('a', 'b')
        with self.assertRaises(C.Conflict):
            self.run_compose()

    def test_move_starts(self):
        self._machine_root()
        self.edits('a', [{'verb': 'move_starts', 'from': [[5, 5, 0], [15, 5, 0]], 'to': [[300, 300, 20], [320, 300, 20]], 'yaw': 90, 'initial_zone': 'cordon'}])
        self.order('a')
        rep = self.run_compose()
        self.assertEqual(self.lay()['starts'], [[300, 300, 20], [320, 300, 20]])
        ents = self.txt('ents.txt')
        self.assertIn('543 "300 300 20"', ents)
        self.assertNotIn('543 "5 5 0"', ents)
        self.assertEqual(ents.count('65 "0 90 0"'), 2)
        self.assertIn('level.initial_active_volumes = [ "cordon" ];', self.txt('cp_iwz.gsc'))
        self.assertEqual(rep['sections']['a'][0]['ents'], 2)

    def test_move_starts_wrong_count_refused(self):
        self._machine_root()
        self.edits('a', [{'verb': 'move_starts', 'from': [[5, 5, 0], [99, 5, 0]], 'to': [[1, 1, 0], [2, 2, 0]], 'yaw': 0}])
        self.order('a')
        with self.assertRaises(C.EditError):
            self.run_compose()

    # add_machine / add_wheel / set_ents (gameplay worker, 2 Dec 2026)
    def test_add_machine_stock_sign_writes_every_part(self):
        self.edits('a', [{'verb': 'add_machine', 'kind': 'perk_machine_flash', 'at': [700, 600, 10], 'yaw': 270, 'zone': 'side', 'scriptable': 'perk_machine_quickies_sign'}])
        self.order('a')
        rep = self.run_compose()
        lay = self.lay()
        row = lay['interactions'][-1]
        self.assertEqual((row['kind'], row['origin'], row['yaw'], row['parameters'], row['zone']), ('perk_machine_flash', [700, 600, 10], 270, 'requires_power', 'side'))
        lt = lay['lights'][-1]
        self.assertEqual((lt['cue'], lt['origin'], lt['zone'], lt['group']), ('perk_machine_flash', [700, 600, 50], 'side', 'emergency'))
        self.assertEqual(lay['light_groups'], {'emergency': 2, 'power': 3, 'flicker': 0})
        ents = self.txt('ents.txt')
        self.assertIn('{\n157 "script_struct"\n822 "interaction"\n638 "perk_machine_flash"\n543 "700 600 10"\n65 "0 270 0"\n61049 "requires_power"\n}\n', ents)
        self.assertTrue(self.txt('scriptables.txt').endswith('perk_machine_quickies_sign 0 700 600 10 270\n'))
        self.assertEqual(rep['sections']['a'][0], {'verb': 'add_machine', 'kind': 'perk_machine_flash', 'interactions': 1, 'lights': 1, 'models': 0, 'ents': 1, 'scriptables': 1})

    def test_add_machine_with_a_body_model_and_powered_at_start(self):
        self.edits('a', [{'verb': 'add_machine', 'kind': 'perk_machine_new', 'at': [1, 2, 3], 'yaw': 90, 'body': 'iwz_perk_machine_new', 'parameters': ''}])
        self.order('a')
        self.run_compose()
        lay = self.lay()
        self.assertNotIn('parameters', lay['interactions'][-1])
        self.assertEqual(lay['models'][-1], {'zone': None, 'model': 'iwz_perk_machine_new', 'origin': [1, 2, 3], 'yaw': 90, 'targetname': 'iwz_perk_body'})
        ents = self.txt('ents.txt')
        self.assertIn('822 "iwz_perk_body"\n638 "perk_machine_new"\n497 "iwz_perk_machine_new"\n543 "1 2 3"', ents)
        self.assertNotIn('61049 "requires_power"\n}\n{\n157 "script_model"\n822 "iwz_perk_body"\n638 "perk_machine_new"', ents)

    def test_add_machine_refuses_an_existing_machine_or_sign(self):
        self.edits('a', [{'verb': 'add_machine', 'kind': 'perk_machine_a', 'at': [1, 2, 3], 'yaw': 0}])
        self.order('a')
        with self.assertRaises(C.EditError):
            self.run_compose()
        self.edits('a', [{'verb': 'add_machine', 'kind': 'perk_machine_b', 'at': [1, 2, 3], 'yaw': 0, 'scriptable': 'perk_sign'}])
        with self.assertRaises(C.EditError):
            self.run_compose()

    def test_add_machine_twice_by_two_sections_is_refused(self):
        self.edits('a', [{'verb': 'add_machine', 'kind': 'perk_machine_flash', 'at': [1, 2, 3], 'yaw': 0}])
        self.edits('b', [{'verb': 'add_machine', 'kind': 'perk_machine_flash', 'at': [4, 5, 6], 'yaw': 0}])
        self.order('a', 'b')
        with self.assertRaises(C.EditError):                         # the second finds the first one's row: a machine exists once
            self.run_compose()

    def test_add_wheel_picks_the_first_free_stock_scriptable_and_writes_the_blocks(self):
        with open(os.path.join(self.root, 'scriptables.txt'), 'a', newline='') as f:
            f.write('pf141_auto1 0 5 5 0 0\n')
        self.edits('a', [{'verb': 'add_wheel', 'at': [600, 2380, -320], 'yaw': 270, 'zone': 'side'}, {'verb': 'add_wheel', 'at': [10, 20, 0], 'yaw': 180, 'zone': 'hall'}])
        self.order('a')
        rep = self.run_compose()
        lay = self.lay()
        rows = [r for r in lay['interactions'] if r['kind'] == 'magic_wheel']
        self.assertEqual([(r['scriptable'], r['zone']) for r in rows], [('pf161_auto1', 'side'), ('pf162_auto1', 'hall')])
        sc = self.txt('scriptables.txt')
        self.assertIn('pf161_auto1 0 600 2380 -320 270\n', sc)
        self.assertIn('pf162_auto1 0 10 20 0 180\n', sc)
        ents = self.txt('ents.txt')
        self.assertIn('638 "spinner"\n497 "zmb_magic_wheel_spinner"\n543 "600 2372 -264.4"\n65 "0 270 0"', ents)         # the base's own platform wheel, to the digit
        self.assertIn('638 "out_of_order"\n497 "tag_origin"\n543 "600 2380 -283"', ents)
        self.assertIn('822 "wheel_fx_spot"\n543 "586 2372 -264.8"\n65 "0 270 0"', ents)
        self.assertEqual(sum(1 for r in lay['lights'] if r.get('cue') == 'magic_wheel'), 2)
        self.assertEqual(rep['sections']['a'][0]['ents'], 3)

    def test_add_wheel_existing_only_completes_what_is_missing(self):
        lay = layout()
        lay['interactions'].append({'kind': 'magic_wheel', 'scriptable': 'pf162_auto1', 'origin': [300, 300, 0], 'yaw': 180, 'zone': 'hall'})
        json.dump(lay, open(os.path.join(self.root, 'layout.json'), 'w'))
        self.edits('a', [{'verb': 'add_wheel', 'existing': True, 'at': [300, 300, 0]}, {'verb': 'add_wheel', 'existing': True, 'at': [300, 300, 0]}])
        self.order('a')
        self.run_compose()
        ents = self.txt('ents.txt')
        self.assertEqual(ents.count('638 "spinner"'), 1)                                                           # the second op of the same wheel adds nothing
        self.assertEqual(ents.count('638 "out_of_order"'), 1)
        self.assertEqual(ents.count('822 "wheel_fx_spot"'), 1)
        self.assertEqual(len([r for r in self.lay()['interactions'] if r['kind'] == 'magic_wheel']), 1)          # no second interaction row
        self.assertNotIn('pf162_auto1', self.txt('scriptables.txt'))                                              # and no sign row: the base placed it

    def test_set_ents_changes_a_key_and_expects_a_count(self):
        self.edits('a', [{'verb': 'set_ents', 'where': {'name': 'perk_machine_a'}, 'set': {'638': 'perk_machine_z'}, 'expect': 1}])
        self.order('a')
        self.run_compose()
        self.assertIn('638 "perk_machine_z"', self.txt('ents.txt'))
        self.assertNotIn('perk_machine_a', self.txt('ents.txt'))
        self.edits('a', [{'verb': 'set_ents', 'where': {'name': 'perk_machine_a'}, 'set': {'638': 'x'}, 'expect': 2}])
        with self.assertRaises(C.EditError):
            self.run_compose('out3')
        self.edits('a', [{'verb': 'set_ents', 'where': {'name': 'perk_machine_a'}, 'set': {'60666': 'x'}}])
        with self.assertRaises(C.EditError):                                                                       # a key the block does not have
            self.run_compose('out4')


if __name__ == '__main__':
    unittest.main()
