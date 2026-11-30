r"""train_silver: the dump root `silver_v1` for Station Zero's 23:47 (worker T1, 30 Nov 2026).

    python -B train_silver.py [--root <dump root>] [--scratch <folder>] [--keep-pack]

Makes `iwz_t7e_subway_car_silver`: the T7 subway car `iwz_t7e_subway_car_a` of the `train` kit dump (banzai_v5) with its 6 blue / teal /
dark-grey body materials re-coloured to unpainted stainless steel (the source's own colour images through a grey ramp: look_variant.py,
same techset family, same UVs) and its blue seats (`insi_68bd0385`) to a dark maroon vinyl. Same geometry: the .xmb only renames the model
and the 7 materials; its surface files (`iwz_t7e_subway_car_a_lod0/1`) are the source's and resolve from banzai_v5.

Output (same layout as banzai_v5, only what is new; the kit loaders search the roots of one dump key in order, so list this root AFTER banzai_v5):
  xmodel/iwz_t7e_subway_car_silver.xmb
  materials/mo/sv_t7e_*.json (7), techsets/{state,constantbuffer}/<techset>/mo/sv_t7e_* (7 each), images/sv_mo_*_colour.iw7Image (6, embedded)
"""
import argparse
import glob
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.dirname(os.path.dirname(HERE))                    # .../tools-source/iwzmap
sys.path.insert(0, SDK)
RT = os.environ.get('IWZ_RUNTIME') or os.path.join(os.path.expanduser('~'), 'Documents', 'IW7-Runtime')
BANZAI = os.path.join(RT, 'iwz-stage2', 'train', 'port', 'banzai_v5')
TECHSETS = os.path.join(RT, 'iwz-stage2', 'kitimport', 'ztwork', 'dump', 'techsets_cp_disco')
DEFAULT_ROOT = os.path.join(RT, 'iwz-stage2', 'train', 'port', 'silver_v1')
NEW = 'iwz_t7e_subway_car_silver'
SEAT = 'mo_t7e_mtl_p7_sin_bs_train_subway_insi_68bd0385_packed_cs'
SEAT_RGB = (0.26, 0.075, 0.085)                                  # dark maroon vinyl, before the material tint

# the 6 body materials + the seats (the SDK spec of T0, keep list = everything else of the car)
BODY = ['mo/t7e_mtl_p7_sin_bs_train_subway_meta_0902fc82', 'mo/t7e_mtl_p7_sin_bs_train_subway_meta_3119df12',
        'mo/t7e_mtl_p7_sin_bs_train_subway_meta_ed47bddf', 'mo/t7e_mtl_p7_zur_train_subway_01_exte_2bf565d9',
        'mo/t7e_mtl_p7_sin_bs_train_subway_outs_f0cfb0dc', 'mo/t7e_mtl_p7_sin_bs_train_subway_meta_00711d64',
        'mo/t7e_mtl_p7_sin_bs_train_subway_insi_68bd0385']


def spec(keep):
    return {'variants': [{
        'name': NEW, 'zone': 'train', 'model': 'iwz_t7e_subway_car_a',
        'donor': {'zone': 'train', 'material': 'mo/t7e_mtl_p7_sin_bs_train_subway_outs_f0cfb0dc'}, 'prefix': 'sv_',
        'keep': keep, 'tint': [1.6, 1.6, 1.6, 1.0], 'tintConstant': 'colorTint',
        'slots': {'colour': {'recolour': 'source', 'ramp': [[0, [0.30, 0.305, 0.31]], [1, [0.80, 0.81, 0.82]]],
                             'contrast': 1.6, 'edge': 0.3, 'size': 512, 'alpha': 0.9},
                  'normal': 'source'}}]}


def all_materials():
    """the car's material tokens, from the source .xmb (the look_variant rule: `07 01 <name> 00`)"""
    import re
    d = open(os.path.join(BANZAI, 'xmodel', 'iwz_t7e_subway_car_a.xmb'), 'rb').read()
    out = []
    for m in re.finditer(rb'\x07\x01(mo/[\x20-\x7e]+)\x00', d):
        n = m.group(1).decode()
        if n not in out and os.path.isfile(os.path.join(BANZAI, 'materials', n + '.json')):
            out.append(n)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=DEFAULT_ROOT)
    ap.add_argument('--scratch', default=r'C:\studio-data\sz\film\station\plat_t1\build')
    ap.add_argument('--keep-pack', action='store_true')
    a = ap.parse_args(argv)
    import numpy as np
    import look_variant as L
    from PIL import Image
    sys.path.insert(0, os.path.join(SDK, 'bake'))
    import iw7image
    shutil.rmtree(a.scratch, ignore_errors=True)
    os.makedirs(a.scratch)
    keep = [m for m in all_materials() if m not in BODY]
    sp = os.path.join(a.scratch, 'spec.json')
    json.dump(spec(keep), open(sp, 'w'), indent=1)
    pack = os.path.join(a.scratch, 'pack')
    prev = os.path.join(a.scratch, 'preview')
    rc = L.main([pack, '--spec', sp, '--dump', 'train=' + BANZAI + ';' + TECHSETS, '--report', os.path.join(a.scratch, 'report.json'),
                 '--preview-dir', prev])
    if rc:
        print('look_variant failed', rc)
        return rc
    zt = os.path.join(pack, 'zonetool', 'mod')
    # the seats: a flat dark maroon (the 16 x 16 source is one colour; a luminance ramp cannot make blue into red)
    sname = 'sv_' + SEAT + '_colour'
    simg = os.path.join(zt, 'images', sname + '.iw7Image')
    src = os.path.join(BANZAI, 'images', SEAT + '.iw7Image')
    head = bytearray(L.source_header(src))
    w, h, fmt = L.source_dims(src)
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., :3] = [int(round(c * 255)) for c in SEAT_RGB]
    rgba[..., 3] = int(0.9 * 255)
    iw7image.write_iw7image(simg, head, sname, 98 if fmt in (98, 72, 75, 78, 81, 84, 99) else fmt, w, h, L.encode_bc7(rgba), embedded=True)
    Image.fromarray(rgba[..., :3], 'RGB').save(os.path.join(prev, sname + '.png'))
    # assemble the dump root: only the new files
    shutil.rmtree(a.root, ignore_errors=True)
    n = 0
    def put(rel):
        nonlocal n
        d = os.path.join(a.root, *rel.split('/'))
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(os.path.join(zt, *rel.split('/')), d)
        n += 1
    put('xmodel/%s.xmb' % NEW)
    for p in glob.glob(os.path.join(zt, '**', 'sv_*'), recursive=True):
        if os.path.isfile(p):
            put(os.path.relpath(p, zt).replace(os.sep, '/'))
    print('silver_v1: %d files in %s' % (n, a.root))
    if not a.keep_pack:
        shutil.rmtree(pack, ignore_errors=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
