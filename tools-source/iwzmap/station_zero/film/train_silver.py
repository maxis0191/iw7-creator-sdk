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
SEAT_RGB = (0.26, 0.06, 0.07)                                  # dark maroon vinyl, before the material tint

# the 6 body materials + the seats (the SDK spec of T0, keep list = everything else of the car)
BODY = ['mo/t7e_mtl_p7_sin_bs_train_subway_meta_0902fc82', 'mo/t7e_mtl_p7_sin_bs_train_subway_meta_3119df12',
        'mo/t7e_mtl_p7_sin_bs_train_subway_meta_ed47bddf', 'mo/t7e_mtl_p7_zur_train_subway_01_exte_2bf565d9',
        'mo/t7e_mtl_p7_sin_bs_train_subway_outs_f0cfb0dc', 'mo/t7e_mtl_p7_sin_bs_train_subway_meta_00711d64',
        'mo/t7e_mtl_p7_sin_bs_train_subway_insi_68bd0385', 'mo/t7e_iwz_end_door']


def spec(keep):
    return {'variants': [{
        'name': NEW, 'zone': 'train', 'model': 'iwz_t7e_subway_car_a',
        'donor': {'zone': 'train', 'material': 'mo/t7e_mtl_p7_sin_bs_train_subway_outs_f0cfb0dc'}, 'prefix': 'sv_',
        'keep': keep, 'tint': [2.5, 2.5, 2.5, 1.0], 'tintConstant': 'colorTint',
        'slots': {'colour': {'recolour': 'source', 'ramp': [[0, [0.55, 0.55, 0.55]], [1, [0.95, 0.95, 0.95]]],
                             'contrast': 1.6, 'edge': 0.3, 'size': 512, 'alpha': 0.3},
                  'normal': 'source'}}]}


GRIME = ['mo/t7e_mtl_p7_sin_bs_train_decal_grunge_rust_04', 'mo/t7e_mtl_p7_sin_bs_train_subway_chip_bd686104']     # the rust-brown side overlay and the paint chips


def spec_grime(keep):
    """round 2: the two overlays of the side that carry the brown / black cast: re-coloured to a neutral grey with THEIR OWN alpha (the cut-out / blend shape), their own
    techset (donor = itself), no tint. Made as a second variant (a scratch model name) and merged into the car's .xmb below"""
    return {'variants': [{
        'name': 'iwz_t7e_silver_tmp', 'zone': 'train', 'model': 'iwz_t7e_subway_car_a', 'donor': {'zone': 'train', 'material': GRIME[0]},
        'donors': {g: {'zone': 'train', 'material': g} for g in GRIME}, 'prefix': 'sv_', 'keep': keep,
        'slots': {'colour': {'recolour': 'source', 'ramp': [[0, [0.18, 0.18, 0.18]], [1, [0.8, 0.8, 0.8]]], 'contrast': 1.0, 'edge': 0.0, 'size': 512}}}]}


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
    # the grime overlays: variant B in its own pack, its files copied into pack A, the car's .xmb tokens renamed
    keep_b = [m for m in all_materials() if m not in GRIME]
    spb = os.path.join(a.scratch, 'spec_b.json')
    json.dump(spec_grime(keep_b), open(spb, 'w'), indent=1)
    packb = os.path.join(a.scratch, 'pack_b')
    rc = L.main([packb, '--spec', spb, '--dump', 'train=' + BANZAI + ';' + TECHSETS, '--report', os.path.join(a.scratch, 'report_b.json'),
                 '--preview-dir', os.path.join(a.scratch, 'preview_b')])
    if rc:
        print('look_variant (grime) failed', rc)
        return rc
    ztb = os.path.join(packb, 'zonetool', 'mod')
    for p in glob.glob(os.path.join(ztb, '**', 'sv_*'), recursive=True):
        if os.path.isfile(p):
            d = os.path.join(zt, os.path.relpath(p, ztb))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copyfile(p, d)
    xp = os.path.join(zt, 'xmodel', NEW + '.xmb')
    data, _ = L.patch_xmb(open(xp, 'rb').read(), NEW, NEW, {g: g.replace('mo/', 'mo/sv_', 1) for g in GRIME})
    open(xp, 'wb').write(data)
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
