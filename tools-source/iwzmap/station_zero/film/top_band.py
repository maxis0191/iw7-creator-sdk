r"""top_band: which surfaces own the luminance of a frame's top band (worker R4, 28 Nov 2026; docs/station-zero/redesign/L2-LIGHTING.md section 5).

    set STUDIO_ROOT=C:\studio  (and STUDIO_CONFIG, IWZ_SDK as the document's env.sh)
    python top_band.py <doc folder> <frames folder> [--out top_band.json] [--band 0,0.30] [--grid 96,22]

For every frame of the folder (its sidecar gives the camera) a grid of rays over the band (default rows 0 to 30 %, the band `ceil_over_floor` measures) is traced
by Studio's `pick` world (no game), each ray's first hit is put in a class, and the class is weighted by the frame's linear luminance at that pixel:
    share_geom   the share of the band's rays the class owns
    share_lum    the share of the band's luminance the class owns (what the band's metric is made of)
    mean_lum     the class's mean linear luminance (light x albedo, as the tone mapper left it)
The floor band (rows 70 to 97 %) is classed the same way, for the mean luminance of the floor against each class.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import pick as PK  # noqa: E402
from studio import doc as DOC  # noqa: E402

DIST = []      # (classes, distances, luminances, ids) of every band traced
Y709 = np.array([0.2126, 0.7152, 0.0722])


def _lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def classify(rec):
    """a label record -> a class name"""
    if rec is None:
        return 'nothing'
    i = (rec.get('id') or '').lower()
    mat = (rec.get('material') or '').lower()
    model = (rec.get('model') or '').lower()
    kind = rec.get('kind') or ''
    lay = rec.get('layer') or ''
    if any(k in model for k in ('light', 'lamp', 'tube', 'lantern', 'fluorescent')) or i.startswith(('light_panel', 'panel_', 'fixture_')) or 'troffer' in i:
        return 'lamp'
    if 'ceiling' in mat or i.startswith('ceil') or 'ceil_' in i:
        return 'ceiling'
    if kind == 'sign' or i.startswith('sign') or 'neon' in i:
        return 'sign'
    if lay.startswith('goods_') or lay == 'shops_ac2':
        return 'shop_interior'
    if lay == 'fronts':
        return 'shopfront'
    if lay in ('hall_dress',):
        return 'dressing'
    if rec.get('source') == 'base' or lay is None:
        return 'base_or_prop'
    if 'floor' in i or 'floor' in mat or 'linoleum' in mat or 'tile_floor' in mat:
        return 'floor'
    if lay in ('shell', 'south', 'hall', 'arcade_door'):
        return 'wall_column'
    return 'other_' + str(lay)


def band_rows(W, cam, y, r0, r1, gx, gy):
    h, w = y.shape
    xs = (np.arange(gx) + 0.5) * w / gx
    ys = r0 * h + (np.arange(gy) + 0.5) * (r1 - r0) * h / gy
    PX, PY = np.meshgrid(xs, ys)
    hits = W.trace(cam, PX.ravel(), PY.ravel())
    lum = y[PY.ravel().astype(int), PX.ravel().astype(int)]
    recs = [None if hh is None else PK._rec(W, hh, cam) for hh in hits]
    cls = [classify(r) for r in recs]
    DIST.append((cls, [0.0 if r is None else r['distance'] for r in recs], lum, [None if r is None else r['id'] for r in recs]))
    return cls, lum


def summarize(cls, lum):
    tot_l = float(lum.sum()) or 1.0
    out = {}
    for c in sorted(set(cls)):
        sel = np.array([k == c for k in cls])
        out[c] = {'share_geom': round(float(sel.mean()), 4), 'share_lum': round(float(lum[sel].sum() / tot_l), 4), 'mean_lum': round(float(lum[sel].mean()), 4)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('doc')
    ap.add_argument('frames')
    ap.add_argument('--out')
    ap.add_argument('--band', default='0,0.30')
    ap.add_argument('--grid', default='96,22')
    a = ap.parse_args(argv)
    r0, r1 = [float(v) for v in a.band.split(',')]
    gx, gy = [int(v) for v in a.grid.split(',')]
    m = DOC.Map.load(a.doc)
    W = PK.World(m)
    res, pool_top, pool_fl = {}, [], []
    for f in sorted(os.listdir(a.frames)):
        if not f.endswith('.png') or f.startswith(('sheet', 'diff')):
            continue
        path = os.path.join(a.frames, f)
        cam, _ = PK.frame_camera(m, path)
        y = _lin(np.asarray(Image.open(path).convert('RGB'), dtype=np.float64) / 255.0) @ Y709
        ct, lt = band_rows(W, cam, y, r0, r1, gx, gy)
        cf, lf = band_rows(W, cam, y, 0.70, 0.97, gx, gy)
        res[f] = {'top': summarize(ct, lt), 'floor': summarize(cf, lf), 'top_mean': round(float(lt.mean()), 4), 'floor_mean': round(float(lf.mean()), 4)}
        pool_top.append((ct, lt))
        pool_fl.append((cf, lf))
        print(f, {k: v['share_lum'] for k, v in sorted(res[f]['top'].items(), key=lambda kv: -kv[1]['share_lum'])[:4]}, file=sys.stderr, flush=True)
    allc = sum((c for c, _ in pool_top), [])
    alll = np.concatenate([l for _, l in pool_top])
    allfc = sum((c for c, _ in pool_fl), [])
    allfl = np.concatenate([l for _, l in pool_fl])
    # per-frame normalised pooling (each frame counts the same): the band's luminance share is averaged over the frames
    classes = sorted({k for v in res.values() for k in v['top']})
    avg = {c: {'share_lum': round(float(np.mean([v['top'].get(c, {}).get('share_lum', 0.0) for v in res.values()])), 4),
               'share_geom': round(float(np.mean([v['top'].get(c, {}).get('share_geom', 0.0) for v in res.values()])), 4)} for c in classes}
    by_dist, by_id = {}, {}
    for cl, di, lu, ids in DIST:
        for c, d, l, i in zip(cl, di, lu, ids):
            e = by_dist.setdefault(c, {}).setdefault(int(d // 200) * 200, [0, 0.0])
            e[0] += 1
            e[1] += float(l)
            e2 = by_id.setdefault(c, {}).setdefault(i, [0, 0.0])
            e2[0] += 1
            e2[1] += float(l)
    by_dist = {c: {str(b): {'n': n, 'mean_lum': round(t / n, 4)} for b, (n, t) in sorted(v.items()) if n >= 5} for c, v in by_dist.items()}
    by_id = {c: [(i, n, round(t, 2)) for i, (n, t) in sorted(v.items(), key=lambda kv: -kv[1][1])[:8]] for c, v in by_id.items()}
    out = {'by_distance_all_bands': by_dist, 'top_ids_by_class': by_id, 'band': [r0, r1], 'frames': len(res), 'top_by_class_mean_over_frames': dict(sorted(avg.items(), key=lambda kv: -kv[1]['share_lum'])),
           'pooled_top': summarize(allc, alll), 'pooled_floor': summarize(allfc, allfl), 'per_frame': res}
    if a.out:
        with open(a.out, 'w', encoding='utf-8') as fh:
            json.dump(out, fh, indent=1)
    print(json.dumps({k: out[k] for k in ('by_distance_all_bands', 'top_ids_by_class', 'band', 'frames', 'top_by_class_mean_over_frames', 'pooled_top', 'pooled_floor')}, indent=1))


if __name__ == '__main__':
    main()
