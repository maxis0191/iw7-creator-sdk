"""Tests of look_variant.py: synthetic dumps (always) and the real cp_rave dump (skipped when the machine has none)."""
import contextlib
import io
import json
import os
import re
import struct
import sys
import tempfile
import unittest
import warnings

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import kit_import  # noqa: E402
import look_variant  # noqa: E402

warnings.simplefilter('ignore', ResourceWarning)     # the tests read files inline

COLOUR, NORMAL, EMISSIVE = 2695565377, 1507003663, 878789447


def bc(w, h):
    return look_variant.bc7_bytes(w, h)


def iw7image_read(path):
    return look_variant.iw7image.read_iw7image(path)


def asset(name):
    return b'\x07\x01' + name.encode() + b'\x00'


def name_tok(name):
    return b'\x06\x01' + name.encode() + b'\x00'


def tex(image, sem, h):
    return {'image': image, 'semantic': sem, 'samplerState': 19, 'firstCharacter': 99, 'lastCharacter': 112, 'typeHash': h}


def cbt_of(colour, other):
    """a compiled constant buffer: a vertex blob (colour only) and a pixel blob (colour, other), tagged `08 01 <len>`"""
    c, o = struct.pack('<4f', *colour), struct.pack('<4f', *other)
    return (b'\x03\x02\x00\x00\x00\x08\x01\x02\x00\x00\x00\x00\x00' + b'\x08\x01\x10\x00\x00\x00' + c
            + b'\x08\x01\x05\x00\x00\x00\xff\xff\xff\xff\x00'
            + b'\x08\x01\x20\x00\x00\x00' + c + o + b'\x08\x01\x05\x00\x00\x00\x10\x00\x30\x00\x00')


class LookVariantTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = self.tmp.name
        self.src = os.path.join(d, 'dump', 'zone_a')
        self.don = os.path.join(d, 'dump', 'zone_d')
        self.tsd = os.path.join(d, 'dump', 'techsets_zone_d')

        def write(root, rel, data):
            p = os.path.join(root, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'wb') as f:
                f.write(data if isinstance(data, bytes) else data.encode())
        self.write = write
        # the source model: its name (06 token), a surface, two materials (a first use is an asset token)
        self.xmb = (b'XMB' + name_tok('hero') + b'\x01\x02' + asset('hero_lod0') + asset('mopw/hero_body')
                    + asset('mopw/hero_head') + b'\x08\x00')
        write(self.src, 'xmodel/hero.xmb', self.xmb)
        write(self.src, 'xsurface/hero_lod0.xsb', b'S' * 100)
        write(self.src, 'xmodel/hero_lod.hkx', b'K' * 30)               # the model's physics LOD data
        for m in ('hero_body', 'hero_head'):
            write(self.src, 'materials/mopw/%s.json' % m, json.dumps({
                'techniqueSet->name': 'ts_lit', 'sortKey': 2, 'constantTable': [],
                'textureTable': [tex('%s_c' % m, 14, COLOUR), tex('%s_n' % m, 15, NORMAL), tex('%s_e' % m, 2, EMISSIVE)]}))
            for i in ('c', 'n', 'e'):
                write(self.src, 'images/%s_%s.iw7Image' % (m, i), b'H' * 8)
        # the donor: a translucent material with its own images, a tint constant, state and constant buffer files
        self.donor_md = {'techniqueSet->name': 'ts_ghost', 'sortKey': 30, 'cameraRegion': 3, 'stateFlags': 49,
                         'constantTable': [{'name': 'colorTint', 'nameHash': 1, 'literal': [1.0, 1.0, 1.0, 1.0]},
                                           {'name': 'detailScale', 'nameHash': 2, 'literal': [20.0, 20.0, 0.0, 0.0]}],
                         'textureTable': [tex('ghost_e', 2, EMISSIVE), tex('ghost_n', 15, NORMAL), tex('ghost_c', 14, COLOUR)]}
        write(self.don, 'materials/mopw/ghost.json', json.dumps(self.donor_md))
        for i in ('ghost_e', 'ghost_n', 'ghost_c'):
            write(self.don, 'images/%s.iw7Image' % i, b'G' * 8)
        for ext in ('stateinfo', 'statebits', 'statebitsmap'):
            write(self.don, 'techsets/state/ts_ghost/mopw/ghost.' + ext, b'state-' + ext.encode())
        self.cbt = cbt_of((1, 1, 1, 1), (20, 20, 0, 0))
        write(self.don, 'techsets/constantbuffer/ts_ghost/mopw/ghost.cbi', b'\xff' * 8)
        write(self.don, 'techsets/constantbuffer/ts_ghost/mopw/ghost.cbt', self.cbt)
        write(self.tsd, 'techsets/ts_ghost.techset', b'ts_ghost\x00tech_one\x00')
        write(self.tsd, 'techsets/tech_one.technique', b'tech_one\x000123456789abcdef\x00')
        write(self.tsd, 'techsets/vs/0123456789abcdef.cso', b'V' * 40)
        # stock runtime dumps: the shared zones
        self.runtime = os.path.join(d, 'runtime')
        for z in ('techsets_global', 'techsets_global_mp', 'techsets_global_cp'):
            write(self.runtime, '%s/%s.csv' % (z, z), 'techset,2d\n')
        write(self.runtime, 'global/global.csv', 'physicsasset,ragdoll_shared\n')
        self.spec = os.path.join(d, 'looks.json')
        self.set_spec()
        self.out = os.path.join(d, 'pack')

    def tearDown(self):
        self.tmp.cleanup()

    def set_spec(self, **over):
        v = {'name': 'paris_hero_spirit', 'zone': 'zone_a', 'model': 'hero', 'prefix': 'paris_spirit_',
             'donor': {'zone': 'zone_d', 'material': 'mopw/ghost'}, 'tint': [0.35, 0.75, 1.6, 0.55]}
        v.update(over)
        with open(self.spec, 'w') as f:
            json.dump({'variants': [v]}, f)

    def run_lv(self, *extra):
        buf, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
            code = look_variant.main([self.out, '--spec', self.spec, '--dump', 'zone_a=' + self.src,
                                      '--dump', 'zone_d=%s;%s' % (self.don, self.tsd), '--runtime-dir', self.runtime] + list(extra))
        return code, buf.getvalue() + err.getvalue()

    def tree(self):
        return os.path.join(self.out, 'zonetool', 'mod')

    def test_pack_layout_tokens_images_and_sizes(self):
        code, out = self.run_lv()
        self.assertEqual(code, 0, out)
        rows = open(os.path.join(self.out, 'zone_source', 'mod.csv')).read().split()
        self.assertEqual(rows[0], 'require,techsets_global')
        self.assertIn('xmodel,paris_hero_spirit', rows)
        t = self.tree()
        # the .xmb differs from the source only at the renamed tokens
        new = open(os.path.join(t, 'xmodel', 'paris_hero_spirit.xmb'), 'rb').read()
        self.assertNotEqual(new, self.xmb)
        matmap = {'mopw/hero_body': 'mopw/paris_spirit_hero_body', 'mopw/hero_head': 'mopw/paris_spirit_hero_head'}
        self.assertEqual(look_variant.unpatch_xmb(new, 'hero', 'paris_hero_spirit', matmap), self.xmb)
        self.assertIn(asset('mopw/paris_spirit_hero_body'), new)
        self.assertIn(name_tok('paris_hero_spirit'), new)
        self.assertIn(asset('hero_lod0'), new)                 # the surface is the source's, unchanged
        self.assertEqual(open(os.path.join(t, 'xmodel', 'paris_hero_spirit_lod.hkx'), 'rb').read(), b'K' * 30)   # renamed
        self.assertFalse(os.path.exists(os.path.join(t, 'xmodel', 'hero_lod.hkx')))
        # every material token of the new .xmb (found in the bytes, not in the report) resolves to a written material
        found = re.findall(rb'\x07\x01(m\w*/[\x21-\x7e]+)\x00', new)
        self.assertEqual(sorted(x.decode() for x in found), sorted(matmap.values()))
        for x in found:
            self.assertTrue(os.path.isfile(os.path.join(t, 'materials', *(x.decode() + '.json').split('/'))))
        # every material token resolves to a written material; every image of it is a header in the pack
        blobs = look_variant.cbt_blobs(self.cbt)
        for m in matmap.values():
            md = json.load(open(os.path.join(t, 'materials', *(m + '.json').split('/'))))
            self.assertEqual(md['techniqueSet->name'], 'ts_ghost')
            self.assertEqual(md['sortKey'], 30)
            by = {x['typeHash']: x['image'] for x in md['textureTable']}
            base = m.split('/')[-1][len('paris_spirit_'):]
            self.assertEqual(by[COLOUR], base + '_c')          # the colour map is the source's
            self.assertEqual(by[NORMAL], 'ghost_n')            # the others are the donor's (default)
            self.assertEqual(by[EMISSIVE], 'ghost_e')
            for x in md['textureTable']:
                self.assertTrue(os.path.isfile(os.path.join(t, 'images', x['image'] + '.iw7Image')), x['image'])
            self.assertEqual(md['constantTable'][0]['literal'], [0.35, 0.75, 1.6, 0.55])
            self.assertEqual(md['constantTable'][1]['literal'], [20.0, 20.0, 0.0, 0.0])   # untouched
            cbt = open(os.path.join(t, 'techsets', 'constantbuffer', 'ts_ghost', *(m + '.cbt').split('/')), 'rb').read()
            self.assertEqual(len(cbt), len(self.cbt))
            want = struct.pack('<4f', 0.35, 0.75, 1.6, 0.55)
            self.assertEqual(cbt.count(want), 2)               # the vertex and the pixel blob
            self.assertEqual(cbt.replace(want, struct.pack('<4f', 1, 1, 1, 1)), self.cbt)
            self.assertTrue(os.path.isfile(os.path.join(t, 'techsets', 'state', 'ts_ghost', *(m + '.statebits').split('/'))))
        self.assertTrue(os.path.isfile(os.path.join(t, 'xsurface', 'hero_lod0.xsb')))
        self.assertTrue(os.path.isfile(os.path.join(t, 'techsets', 'ts_ghost.techset')))   # embedded from the techsets dump
        # the report's size is the bytes of the zone source tree
        rep = json.load(open(os.path.join(self.out, 'lookvariants-report.json')))
        total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(t) for f in fs)
        self.assertEqual(rep['zoneSourceBytes'], total)
        self.assertEqual(rep['sizes']['xsurface'], 100)
        self.assertEqual([x['kind'] for x in rep['variants'][0]['tokens']], ['model', 'material', 'material'])
        self.assertEqual(rep['variants'][0]['materials'][0]['cbt']['colorTint'],
                         'patched at [%d, %d]' % (blobs[0][0], blobs[1][0]))
        self.assertFalse([n for n in os.listdir(os.path.dirname(self.out)) if n.startswith('lookvariant-')])   # no staging left

    def test_slots_normal_from_source_and_emissive_from_colour(self):
        self.set_spec(slots={'normal': 'source', 'emissive': 'colour'})
        self.assertEqual(self.run_lv()[0], 0)
        md = json.load(open(os.path.join(self.tree(), 'materials', 'mopw', 'paris_spirit_hero_head.json')))
        by = {x['typeHash']: x['image'] for x in md['textureTable']}
        self.assertEqual((by[NORMAL], by[EMISSIVE], by[COLOUR]), ('hero_head_n', 'hero_head_c', 'hero_head_c'))

    def test_dry_run_writes_nothing_but_sizes(self):
        rp = os.path.join(self.tmp.name, 'r.json')
        code, out = self.run_lv('--dry-run', '--report', rp)
        self.assertEqual(code, 0, out)
        self.assertFalse(os.path.exists(self.out))
        rep = json.load(open(rp))
        self.assertTrue(rep['dryRun'])
        self.assertGreater(rep['zoneSourceBytes'], 100)
        self.assertEqual(rep['sizes']['xsurface'], 100)

    def test_name_token_must_exist_exactly_once(self):
        self.write(self.src, 'xmodel/hero.xmb', self.xmb + name_tok('hero'))
        code, out = self.run_lv()
        self.assertEqual(code, 1)
        self.assertIn('2 times', out)
        self.assertFalse(os.path.exists(os.path.join(self.out, 'zone_source')))

    def test_material_token_twice_is_refused(self):
        self.write(self.src, 'xmodel/hero.xmb', self.xmb + asset('mopw/hero_body'))
        code, out = self.run_lv()
        self.assertEqual(code, 1)
        self.assertIn('mopw/hero_body', out)

    # ---- recolour slots
    RECOLOUR = {'recolour': 'source', 'ramp': [[0.0, [0.0, 0.0, 0.2]], [1.0, [1.0, 1.0, 0.2]]], 'contrast': 1.0, 'size': 256}

    def patch_pixels(self, rendered):
        """the synthetic images hold no pixels: sizes come from a stub, the render from `rendered`"""
        old = (look_variant.source_dims, look_variant.render_recolour, look_variant.encode_bc7, look_variant.source_header)
        look_variant.source_header = lambda path: bytes(0x70)
        look_variant.source_dims = lambda path: (1024, 512, 98)
        look_variant.render_recolour = lambda index, src, params, game=None: rendered(src, params)
        look_variant.encode_bc7 = lambda rgba: bytes(rgba.shape[0] * rgba.shape[1])      # 16 bytes per 4x4 block
        self.addCleanup(lambda: [setattr(look_variant, k, v) for k, v in zip(('source_dims', 'render_recolour', 'encode_bc7', 'source_header'), old)])

    def test_recolour_math(self):
        import numpy as np
        rgba = np.zeros((8, 8, 4), np.uint8)
        rgba[..., 3] = 200
        rgba[:, :4, :3] = 64                       # dark half, lum 0.251
        rgba[:, 4:, :3] = 192                      # bright half, lum 0.753
        ramp = [[0.0, [0.0, 0.0, 0.0]], [1.0, [1.0, 0.5, 0.0]]]
        out = look_variant.recolour_array(rgba, ramp, 1.0, 0.0)
        self.assertEqual(out[0, 0].tolist(), [64, 32, 0, 200])             # the ramp is linear, alpha kept
        self.assertEqual(out[0, 7].tolist(), [192, 96, 0, 200])
        hi = look_variant.recolour_array(rgba, ramp, 2.0, 0.0)             # contrast 2 about 0.5: 0.251 -> 0.002, 0.753 -> 1.006 clamped to 1
        self.assertLess(hi[0, 0, 0], 3)
        self.assertEqual(hi[0, 7, 0], 255)
        e = look_variant.recolour_array(rgba, ramp, 1.0, 1.0)              # edge boost: the step brightens, the flat does not
        self.assertGreater(int(e[3, 3, 0]), int(out[3, 3, 0]))
        self.assertEqual(e[3, 0].tolist(), out[3, 0].tolist())
        self.assertEqual(look_variant.out_dims(2048, 1024, 512), (512, 256))
        self.assertEqual(look_variant.out_dims(256, 256, 512), (256, 256))
        self.assertEqual(look_variant.out_dims(1024, 4096, 1000), (128, 512))

    def test_recolour_writes_a_small_embedded_image(self):
        import numpy as np
        self.set_spec(slots={'colour': self.RECOLOUR, 'emissive': dict(self.RECOLOUR, recolour='colour')})
        rp = os.path.join(self.tmp.name, 'r.json')
        self.patch_pixels(lambda src, p: np.zeros((128, 256, 4), np.uint8))
        code, out = self.run_lv('--report', rp)
        self.assertEqual(code, 0, out)
        rep = json.load(open(rp))
        self.assertEqual(rep['embeddedBytes'], 4 * bc(256, 128))
        self.assertEqual(len(rep['recolouredImages']), 4)
        names = [i['image'] for i in rep['recolouredImages']]
        self.assertIn('paris_spirit_hero_head_c_colour', names)
        self.assertIn('paris_spirit_hero_head_c_emissive', names)
        self.assertEqual(rep['recolouredImages'][0]['size'], [256, 128])
        im = iw7image_read(os.path.join(self.tree(), 'images', 'paris_spirit_hero_head_c_colour.iw7Image'))
        self.assertEqual((im['width'], im['height'], im['format'], len(im['data'])), (256, 128, 98, 256 * 128))
        md = json.load(open(os.path.join(self.tree(), 'materials', 'mopw', 'paris_spirit_hero_head.json')))
        by = {x['typeHash']: x['image'] for x in md['textureTable']}
        self.assertEqual(by[COLOUR], 'paris_spirit_hero_head_c_colour')

    def test_recolour_budget_is_refused_before_any_pixel(self):
        self.set_spec(slots={'colour': self.RECOLOUR})
        with open(self.spec) as f:
            sp = json.load(f)
        sp['embedBudget'] = 1000
        with open(self.spec, 'w') as f:
            json.dump(sp, f)
        self.patch_pixels(lambda src, p: self.fail('no pixel may be read'))
        code, out = self.run_lv()
        self.assertEqual(code, 1)
        self.assertIn('embedBudget', out)
        self.assertFalse(os.path.exists(os.path.join(self.out, 'zonetool')))

    def test_recolour_dry_run_reads_no_pixels(self):
        self.set_spec(slots={'colour': self.RECOLOUR})
        self.patch_pixels(lambda src, p: self.fail('no pixel may be read'))
        old = look_variant._assets
        look_variant._assets = lambda: self.fail('image_png / DumpIndex must not be touched')
        look_variant.source_dims = lambda path: (1024, 512, 98)
        self.addCleanup(lambda: setattr(look_variant, '_assets', old))
        rp = os.path.join(self.tmp.name, 'r.json')
        code, out = self.run_lv('--dry-run', '--report', rp)
        self.assertEqual(code, 0, out)
        rep = json.load(open(rp))
        self.assertEqual(rep['embeddedBytes'], 2 * bc(256, 128))
        self.assertFalse(os.path.exists(self.out))

    def test_slot_list_falls_back_to_the_next_candidate(self):
        # the source has no image of the `s` typeHash: ["source", "$white"] must pick $white, not the donor's image
        S = 2771134132
        self.donor_md['textureTable'].append(tex('ghost_s', 16, S))
        self.write(self.don, 'materials/mopw/ghost.json', json.dumps(self.donor_md))
        self.write(self.don, 'images/ghost_s.iw7Image', b'G' * 8)
        self.set_spec(slots={'s': ['source', '$white']})
        rp = os.path.join(self.tmp.name, 'r.json')
        code, out = self.run_lv('--report', rp)
        self.assertEqual(code, 0, out)
        md = json.load(open(os.path.join(self.tree(), 'materials', 'mopw', 'paris_spirit_hero_head.json')))
        self.assertEqual({x['typeHash']: x['image'] for x in md['textureTable']}[S], '$white')
        sl = [x for x in json.load(open(rp))['variants'][0]['materials'][0]['slots'] if x['typeHash'] == S][0]
        self.assertIn('candidate 2 of 2', sl['origin'])

    def test_pixels_are_never_embedded(self):
        os.remove(os.path.join(self.src, 'images', 'hero_head_c.iw7Image'))
        self.write(self.src, 'images/hero_head_c.dds', b'D' * 1000)
        code, out = self.run_lv()
        self.assertEqual(code, 1)
        self.assertIn('embed', out)
        self.assertFalse(os.path.exists(os.path.join(self.tree(), 'images', 'hero_head_c.dds')))

    def test_into_failure_leaves_the_earlier_pack_untouched(self):
        self.assertEqual(self.run_lv()[0], 0)
        before = open(os.path.join(self.tree(), 'materials', 'mopw', 'paris_spirit_hero_body.json')).read()
        os.remove(os.path.join(self.src, 'images', 'hero_head_c.iw7Image'))     # a later run that cannot finish
        self.write(self.src, 'images/hero_head_c.dds', b'D' * 1000)
        self.set_spec(tint=[0.1, 0.2, 0.3, 0.4])
        self.assertEqual(self.run_lv('--into')[0], 1)
        self.assertEqual(open(os.path.join(self.tree(), 'materials', 'mopw', 'paris_spirit_hero_body.json')).read(), before)
        self.assertIn('xmodel,paris_hero_spirit', open(os.path.join(self.out, 'zone_source', 'mod.csv')).read().split())

    def test_unknown_constant_is_refused(self):
        self.set_spec(constants={'noSuchConst': [1, 1, 1, 1]})
        code, out = self.run_lv()
        self.assertEqual(code, 1)
        self.assertIn('noSuchConst', out)

    def test_into_replaces_an_earlier_run(self):
        self.assertEqual(self.run_lv()[0], 0)
        self.set_spec(tint=[0.1, 0.2, 0.3, 0.4])
        code, out = self.run_lv('--into')
        self.assertEqual(code, 0, out)
        rows = open(os.path.join(self.out, 'zone_source', 'mod.csv')).read().split()
        self.assertEqual(rows.count('xmodel,paris_hero_spirit'), 1)
        md = json.load(open(os.path.join(self.tree(), 'materials', 'mopw', 'paris_spirit_hero_body.json')))
        self.assertEqual(md['constantTable'][0]['literal'], [0.1, 0.2, 0.3, 0.4])
        cbt = open(os.path.join(self.tree(), 'techsets', 'constantbuffer', 'ts_ghost', 'mopw', 'paris_spirit_hero_body.cbt'), 'rb').read()
        self.assertEqual(cbt.count(struct.pack('<4f', 0.1, 0.2, 0.3, 0.4)), 2)

    def test_a_used_folder_is_refused_without_into(self):
        self.assertEqual(self.run_lv()[0], 0)
        self.assertEqual(self.run_lv()[0], 1)

    def test_cbt_blobs_and_patch(self):
        blobs = look_variant.cbt_blobs(self.cbt)
        self.assertEqual([n for _, n in blobs], [16, 32])
        new, hits = look_variant.cbt_patch(self.cbt, [1, 1, 1, 1], [2, 3, 4, 5])
        self.assertEqual(len(hits), 2)
        self.assertEqual(look_variant.cbt_find(new, [2, 3, 4, 5]), hits)
        self.assertEqual(look_variant.cbt_find(new, [20, 20, 0, 0]), [blobs[1][0] + 16])


REAL = os.environ.get('IWZ_CHARS58_DUMP') or os.path.join(
    os.path.expanduser('~'), 'Documents', 'IW7-Runtime', 'chars58', 'ztwork', 'dump')
RUNTIME = os.environ.get('IWZ_TEMPLATE_DUMP') or os.path.join(
    os.path.expanduser('~'), 'Documents', 'IW7-Runtime', 'iwz-map-ref-a', 'dump')


@unittest.skipUnless(os.path.isfile(os.path.join(REAL, 'cp_rave', 'xmodel', 'zmb_hero_k_smith.xmb'))
                     and os.path.isdir(os.path.join(RUNTIME, 'techsets_global')), 'no cp_rave dump on this machine')
class LookVariantCpRaveTest(unittest.TestCase):
    """Kevin (zmb_hero_k_smith) wearing the stock ghost zombie's translucent material (both in the cp_rave dump)."""

    def test_kevin_as_a_ghost(self):
        with tempfile.TemporaryDirectory() as d:
            spec = os.path.join(d, 'looks.json')
            with open(spec, 'w') as f:
                json.dump({'variants': [{'name': 'paris_kevin_spirit', 'zone': 'cp_rave', 'model': 'zmb_hero_k_smith',
                                         'donor': {'zone': 'cp_rave', 'material': 'mopw/zmb_zombie_ghost_body'},
                                         'prefix': 'paris_spirit_', 'tint': [0.35, 0.75, 1.6, 0.55],
                                         'slots': {'normal': 'source'}}]}, f)
            out = os.path.join(d, 'pack')
            dump = ';'.join(os.path.join(REAL, x) for x in ('cp_rave', 'techsets_cp_rave', 'patch_cp_rave'))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = look_variant.main([out, '--spec', spec, '--dump', 'cp_rave=' + dump, '--runtime-dir', RUNTIME])
            self.assertEqual(code, 0, buf.getvalue())
            rep = json.load(open(os.path.join(out, 'lookvariants-report.json')))
            tree = os.path.join(out, 'zonetool', 'mod')
            # the xmb differs from the source only at the renamed tokens
            src = open(os.path.join(REAL, 'cp_rave', 'xmodel', 'zmb_hero_k_smith.xmb'), 'rb').read()
            new = open(os.path.join(tree, 'xmodel', 'paris_kevin_spirit.xmb'), 'rb').read()
            v = rep['variants'][0]
            mm = {t['from']: t['to'] for t in v['tokens'] if t['kind'] == 'material'}
            self.assertGreaterEqual(len(mm), 10)
            # (the pack's import also drops procedural bones / the scriptable mover from its copy: apply the same to the source)
            back = look_variant.unpatch_xmb(new, 'zmb_hero_k_smith', 'paris_kevin_spirit', mm)
            for key, fn in (('droppedProceduralBones', kit_import.drop_procedural_bones), ('droppedScriptable', kit_import.drop_scriptable)):
                if v['kit'].get(key):
                    src = fn(src, v['kit'][key])
            self.assertEqual(back, src)
            # every material token resolves to a written material, every image of it is a header (or an engine image)
            rows = open(os.path.join(out, 'zone_source', 'mod.csv')).read().split()
            for old, nw in mm.items():
                self.assertIn(asset(nw), new)
                md = json.load(open(os.path.join(tree, 'materials', *(nw + '.json').split('/'))))
                tech = md['techniqueSet->name']
                self.assertEqual(tech, 'mopw_l_sm_ndw_blend_i0c0s0o0n0q0e0pa0_shn')
                for x in md['textureTable']:
                    img = x['image']
                    ok = (img.startswith('$') or os.path.isfile(os.path.join(tree, 'images', img + '.iw7Image'))
                          or 'image,,' + img in rows)
                    self.assertTrue(ok, img)
                self.assertEqual([c['literal'] for c in md['constantTable'] if c['name'] == 'colorTint'],
                                 [[0.35, 0.75, 1.6, 0.55]])
                cbt = open(os.path.join(tree, 'techsets', 'constantbuffer', tech, *(nw + '.cbt').split('/')), 'rb').read()
                self.assertEqual(cbt.count(struct.pack('<4f', 0.35, 0.75, 1.6, 0.55)), 2)
            # no pixels: no .dds anywhere; the surfaces are the zone source's bulk
            self.assertFalse([f for _, _, fs in os.walk(tree) for f in fs if f.endswith('.dds')])
            total = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(tree) for f in fs)
            self.assertEqual(rep['zoneSourceBytes'], total)
            self.assertLess(rep['sizes']['imageHeaders'], 200000)
            self.assertLess(total, 8 * 1000 * 1000)


if __name__ == '__main__':
    unittest.main()
