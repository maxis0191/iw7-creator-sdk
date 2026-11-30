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
SEAT_RGB = (0.52, 0.09, 0.11)          # R6: a lighter vinyl with a vertical gradient (top lighter) and a sheen
SEAT_RGB_LOW = (0.34, 0.05, 0.07)
POLE = 'mo_t7e_mtl_p7_sin_bs_train_subway_insi_dfe70beb_packed_cs'      # the 138-triangle full-height material (z 33..171): the poles
POLE_RGB = (0.74, 0.76, 0.80)
GLASS = 'mo_t7e_iwz_end_door_glass_packed_cs'
GLASS_RGB = (0.30, 0.33, 0.36)               # a dim lit interior behind the end door window (the glass is opaque: one flat 16 x 16 colour)
LINING = ['mo/t7e_mtl_p7_sin_bs_train_subway_insi_32df3046', 'mo/t7e_mtl_p7_zur_train_subway_01_interior_gray']
LAMP = ['mo/t7e_iwz_car_emergency_lamp']
NEW2 = 'iwz_t7e_subway_car_silver_b'
NEW3 = 'iwz_t7e_subway_car_silver_c'

# the 6 body materials + the seats (the SDK spec of T0, keep list = everything else of the car)
BODY = ['mo/t7e_mtl_p7_sin_bs_train_subway_meta_0902fc82', 'mo/t7e_mtl_p7_sin_bs_train_subway_meta_3119df12',
        'mo/t7e_mtl_p7_sin_bs_train_subway_meta_ed47bddf', 'mo/t7e_mtl_p7_zur_train_subway_01_exte_2bf565d9',
        'mo/t7e_mtl_p7_sin_bs_train_subway_outs_f0cfb0dc', 'mo/t7e_mtl_p7_sin_bs_train_subway_meta_00711d64',
        'mo/t7e_mtl_p7_sin_bs_train_subway_insi_68bd0385', 'mo/t7e_iwz_end_door', 'mo/t7e_mtl_p7_sin_bs_train_subway_insi_dfe70beb']


SHELL_B = [m for m in BODY if 'insi_68bd0385' not in m and 'insi_dfe70beb' not in m]      # R4: the shell set of the brighter car (the seats and the glass stay)


def spec(keep):
    return {'variants': [{
        'name': NEW, 'zone': 'train', 'model': 'iwz_t7e_subway_car_a',
        'donor': {'zone': 'train', 'material': 'mo/t7e_mtl_p7_sin_bs_train_subway_outs_f0cfb0dc'}, 'prefix': 'sv_',
        'keep': keep, 'tint': [1.8, 1.8, 1.8, 1.0], 'tintConstant': 'colorTint',
        'slots': {'colour': {'recolour': 'source', 'ramp': [[0, [0.40, 0.40, 0.40]], [1, [0.78, 0.78, 0.78]]],
                             'contrast': 2.2, 'edge': 0.6, 'size': 512, 'alpha': 0.5},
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
    # the extra variants (each its own scratch pack, its files copied into pack A, the car's .xmb tokens renamed)
    def donors(ms):
        return {g: {'zone': 'train', 'material': g} for g in ms}
    extras = [
        ('b', GRIME, spec_grime),
        ('c', LINING, lambda keep: {'variants': [{
            'name': 'iwz_t7e_silver_tmp_c', 'zone': 'train', 'model': 'iwz_t7e_subway_car_a', 'donor': {'zone': 'train', 'material': LINING[0]},
            'donors': donors(LINING), 'prefix': 'sv_', 'keep': keep, 'tint': [1.5, 1.5, 1.5, 1.0], 'tintConstant': 'colorTint',
            # round R2: the lining and the ceiling panels a lighter warm grey (they read muddy), their own alpha kept
            'slots': {'colour': {'recolour': 'source', 'ramp': [[0, [0.58, 0.55, 0.50]], [1, [0.86, 0.83, 0.77]]], 'contrast': 1.2, 'edge': 0.2, 'size': 512}}}]}),
        ('d', LAMP, lambda keep: {'variants': [{
            'name': 'iwz_t7e_silver_tmp_d', 'zone': 'train', 'model': 'iwz_t7e_subway_car_a', 'donor': {'zone': 'train', 'material': LAMP[0]},
            'donors': donors(LAMP), 'prefix': 'sv_', 'keep': keep, 'constants': {'emissivePara': [6.0, 0.0, 0.0, 0.0]}, 'slots': {}}]}),
    ]
    WHITE = 'mo/t7e_t7_metal_heavy_painted_01_white'

    def emi(mat, rgb, emi_rgb, strength, gloss):
        return lambda keep: {'variants': [{
            'name': 'iwz_t7e_silver_tmp_' + mat[-6:], 'zone': 'train', 'model': 'iwz_t7e_subway_car_a', 'donor': {'zone': 'train', 'material': LAMP[0]},
            'prefix': 'sv_', 'keep': keep, 'constants': {'emissivePara': [strength, 0.0, 0.0, 0.0]},
            'slots': {'colour': {'recolour': 'source', 'ramp': [[0, list(rgb)], [1, list(rgb)]], 'contrast': 1.0, 'edge': 0.0, 'size': 16, 'alpha': gloss},
                      'emissive': {'recolour': 'colour', 'ramp': [[0, list(emi_rgb)], [1, list(emi_rgb)]], 'contrast': 1.0, 'edge': 0.0, 'size': 16},
                      'normal': 'source'}}]}
    extras += [
        ('g', ['mo/t7e_iwz_end_door_glass'], emi('mo/t7e_iwz_end_door_glass', (0.30, 0.33, 0.36), (0.80, 0.68, 0.45), 1.0, 0.9)),
        ('lw', ['mo/t7e_iwz_end_lamp_white'], emi('mo/t7e_iwz_end_lamp_white', (0.85, 0.85, 0.85), (1.0, 0.97, 0.9), 4.0, 0.9)),
        ('lr', ['mo/t7e_iwz_end_lamp_red'], emi('mo/t7e_iwz_end_lamp_red', (0.80, 0.45, 0.10), (1.0, 0.6, 0.12), 3.0, 0.9)),
        ('pw', [WHITE], lambda keep: {'variants': [{
            'name': 'iwz_t7e_silver_tmp_pw', 'zone': 'train', 'model': 'iwz_t7e_subway_car_a', 'donor': {'zone': 'train', 'material': WHITE},
            'donors': donors([WHITE]), 'prefix': 'sv_', 'keep': keep,
            'slots': {'colour': {'recolour': 'source', 'ramp': [[0, [0.62, 0.64, 0.68]], [1, [0.92, 0.94, 0.97]]], 'contrast': 1.2, 'edge': 0.2, 'size': 512, 'alpha': 0.85}}}]}),
    ]
    for tag, mats, fn in extras:
        keep_x = [m for m in all_materials() if m not in mats]
        spx = os.path.join(a.scratch, 'spec_%s.json' % tag)
        json.dump(fn(keep_x), open(spx, 'w'), indent=1)
        packx = os.path.join(a.scratch, 'pack_' + tag)
        rc = L.main([packx, '--spec', spx, '--dump', 'train=' + BANZAI + ';' + TECHSETS, '--report', os.path.join(a.scratch, 'report_%s.json' % tag),
                     '--preview-dir', os.path.join(a.scratch, 'preview_' + tag)])
        if rc:
            print('look_variant (%s) failed' % tag, rc)
            return rc
        ztx = os.path.join(packx, 'zonetool', 'mod')
        for p in glob.glob(os.path.join(ztx, '**', 'sv_*'), recursive=True):
            if os.path.isfile(p):
                d = os.path.join(zt, os.path.relpath(p, ztx))
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copyfile(p, d)
        xp = os.path.join(zt, 'xmodel', NEW + '.xmb')
        data, _ = L.patch_xmb(open(xp, 'rb').read(), NEW, NEW, {g: g.replace('mo/', 'mo/sv_', 1) for g in mats})
        open(xp, 'wb').write(data)
    # flat one-colour images: the seats (a luminance ramp cannot make blue into red) and the end door glass (opaque: a dim lit interior colour)
    for src_img, rgb, gloss in ((SEAT, SEAT_RGB, 0.6), (POLE, POLE_RGB, 0.9)):
        sname = 'sv_' + src_img + '_colour'
        simg = os.path.join(zt, 'images', sname + '.iw7Image')
        src = os.path.join(BANZAI, 'images', src_img + '.iw7Image')
        head = bytearray(L.source_header(src))
        w, h, fmt = L.source_dims(src)
        rgba = np.zeros((h, w, 4), np.uint8)
        rgba[..., :3] = [int(round(c * 255)) for c in rgb]
        if src_img == SEAT:                          # a vertical gradient on the 16 x 16: the top lighter (a sheen), the bottom darker
            for r in range(h):
                t = r / max(1, h - 1)
                rgba[r, :, :3] = [int(round((rgb[k] * (1 - t) + SEAT_RGB_LOW[k] * t) * 255)) for k in range(3)]
        rgba[..., 3] = int(gloss * 255)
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
    for pat in ('sv_*',):
        for p in glob.glob(os.path.join(zt, '**', pat), recursive=True):
            if os.path.isfile(p):
                put(os.path.relpath(p, zt).replace(os.sep, '/'))
    print('silver_v1: %d files in %s' % (n, a.root))
    if not a.keep_pack:
        shutil.rmtree(pack, ignore_errors=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
