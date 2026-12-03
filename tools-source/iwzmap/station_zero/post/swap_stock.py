"""Point authored stand-in materials at STOCK model materials, after t7_env_port.py (generalises swap_glass.py).

    python -B swap_stock.py <port dir> <map.json> [--env-model <env-model dir>] [--template-materials <dir>]

map.json: {"iwz_post_iron": "mo/metal_painted_01_black", ...} (stand-in short name -> stock material, which the template zone cp_zmb
defines). Every xmodel under <port>/xmodel that uses mo/t7e_<stand-in> is rewritten to the stock name; the stand-in's material file,
state files and its images (unless another material still uses them) are deleted; the stock material's definition is copied from the
template dump into <port>/materials/<stock>.json so kit_import.py shares the zone's own material (as swap_glass.py does for glass).
Writes <port>/stock_swap.json; exit 1 when nothing was swapped or a stock definition is missing."""
import argparse
import glob
import json
import os
import sys

HOME = os.path.expanduser('~')
DEFAULT_ENV = os.path.join(HOME, 'Documents', 'IW7-Products', 'x64-zt-extensions', 'tools-source', 'asset-bridge', 'env-model')
DEFAULT_TPL = os.path.join(HOME, 'Documents', 'IW7-Runtime', 'iwz-map-ref-a', 'dump', 'techsets_cp_zmb', 'materials')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('port')
    ap.add_argument('map')
    ap.add_argument('--env-model', default=DEFAULT_ENV)
    ap.add_argument('--template-materials', default=DEFAULT_TPL)
    a = ap.parse_args(argv)
    sys.path.insert(0, a.env_model)
    import iw7_xmodel_io as io
    mapping = {'mo/t7e_' + k: v for k, v in json.load(open(a.map)).items()}
    rep = {'swapped': {}, 'deleted': [], 'stock': sorted(set(mapping.values())), 'missing': []}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from stock_materials import MATERIAL_ROOTS, zone_of
    zones = {}
    for stock in rep['stock']:
        z = zone_of(stock)
        if z is None:
            rep['missing'].append(stock)
        zones[stock] = z
    rep['zones'] = zones
    if rep['missing']:
        print('stock material not in the template dump:', rep['missing'])
        return 1
    bare = {k.split('/')[-1].replace('t7e_', '') for k in mapping}
    standins = 0                    # materials that look like a stand-in under any prefix: none of them hit means the mapping's prefix is wrong
    for f in sorted(glob.glob(os.path.join(a.port, 'xmodel', '*.xmb'))):
        m = io.parse_xmodel(open(f, 'rb').read())
        standins += sum(1 for x in m['materials'] if x.split('/')[-1].replace('t7e_', '') in bare)
        hit = {x for x in m['materials'] if x in mapping}
        if not hit:
            continue
        m['materials'] = [mapping.get(x, x) for x in m['materials']]
        out = io.write_xmodel(m)
        if io.parse_xmodel(out)['materials'] != m['materials']:
            raise SystemExit('%s: read-back after the swap differs' % f)
        open(f, 'wb').write(out)
        rep['swapped'][os.path.basename(f)] = sorted(hit)
    used_elsewhere = set()
    own = {}
    for mj in glob.glob(os.path.join(a.port, 'materials', '**', '*.json'), recursive=True):
        rel = os.path.relpath(mj, os.path.join(a.port, 'materials')).replace(os.sep, '/')[:-5]
        imgs = [t['image'] for t in json.load(open(mj)).get('textureTable', [])]
        if rel in mapping:
            own[rel] = (mj, imgs)
        else:
            used_elsewhere.update(imgs)
    for rel, (mj, imgs) in own.items():
        os.remove(mj)
        rep['deleted'].append(mj)
        for img in imgs:
            p = os.path.join(a.port, 'images', img + '.dds')
            if img not in used_elsewhere and os.path.exists(p):
                os.remove(p)
                rep['deleted'].append(p)
        stem = os.path.basename(rel)
        for p in glob.glob(os.path.join(a.port, 'techsets', '**', stem + '.*'), recursive=True):
            os.remove(p)
            rep['deleted'].append(p)
    for stock in rep['stock']:
        dst = os.path.join(a.port, 'materials', stock + '.json')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(open(os.path.join(MATERIAL_ROOTS[zones[stock]], stock + '.json'), 'rb').read())
        if zones[stock] != 'cp_zmb':        # a zone the template does not carry: its state / constant buffer files go with the definition
            import shutil
            zroot = os.path.dirname(MATERIAL_ROOTS[zones[stock]])
            stem, sub = os.path.basename(stock), os.path.dirname(stock)
            for f in glob.glob(os.path.join(zroot, 'techsets', '*', '*', sub, stem + '.*')):
                rel = os.path.relpath(f, zroot)
                os.makedirs(os.path.dirname(os.path.join(a.port, rel)), exist_ok=True)
                shutil.copyfile(f, os.path.join(a.port, rel))
                rep.setdefault('copied', []).append(rel.replace(os.sep, '/'))
    json.dump(rep, open(os.path.join(a.port, 'stock_swap.json'), 'w'), indent=1)
    print('stock swap:', {k: v for k, v in rep['swapped'].items()}, '; deleted', len(rep['deleted']), 'files')
    # a port whose models use only their own materials (the egg's cyan can) swaps nothing and is fine
    return 0 if rep['swapped'] or standins == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
