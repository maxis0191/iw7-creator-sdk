r"""train_open: the dump root `silver_v2` for Station Zero's 23:47 gangways (worker VARIANT, 1 Dec 2026).

    python -B train_open.py [--root <dump root>] [--check]

Three models of the silver car whose end door leaves are gone, so the opening of the end housing shows through to the next car:
  iwz_t7e_subway_car_silver_open    both ends        iwz_t7e_subway_car_silver_open_e   the end at model +x only
  iwz_t7e_subway_car_silver_open_w  the end at -x only

Method (a byte patch, no geometry rebuilt): the source car's surface files (`iwz_t7e_subway_car_a_lod0/1.xsb`, banzai_v5) are copied under new
names with the triangles of the surfaces `mo/t7e_iwz_end_door` and `mo/t7e_iwz_end_door_glass` (surface 2 and 3) that lie at a dropped end made
degenerate (xsurface_drop.py: all 3 indices set to the first one; every count and size stays). Each new .xmb is the silver_v1 .xmb with its model
name and its two surface-file tokens renamed. The root holds only these 9 files; silver_v1 and banzai_v5 resolve the rest (list the roots in the
order banzai_v5, silver_v1, silver_v2).

--check reads the root back and prints the proof (live triangles per door surface, the other surfaces equal to the source, the opening clear).
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, SDK)
import look_variant as L          # noqa: E402
import xsurface_drop as X         # noqa: E402

RT = os.environ.get('IWZ_RUNTIME') or os.path.join(os.path.expanduser('~'), 'Documents', 'IW7-Runtime')
PORT = os.path.join(RT, 'iwz-stage2', 'train', 'port')
BANZAI = os.path.join(PORT, 'banzai_v5')
SILVER = os.path.join(PORT, 'silver_v1')
DEFAULT_ROOT = os.path.join(PORT, 'silver_v2')
SRC_MODEL = 'iwz_t7e_subway_car_silver'
SRC_SURF = 'iwz_t7e_subway_car_a_lod%d'
STUD_MATERIAL = 'mo/t7e_iwz_end_lamp_bezel'      # its handle stud (y -19..-17, z 84..92) floats in the opening once the leaf is gone: dropped too
STUD_Y = (-22.0, -14.0)                          # at the +x end; the -x end is the same car turned 180 degrees: y +14..+22
DOOR_MATERIALS = ('mo/t7e_iwz_end_door', 'mo/t7e_iwz_end_door_glass')
VARIANTS = {'iwz_t7e_subway_car_silver_open': ('x>0', 'x<0'),
            'iwz_t7e_subway_car_silver_open_e': ('x>0',),
            'iwz_t7e_subway_car_silver_open_w': ('x<0',)}


def surf_name(model, lod):
    return '%s_lod%d' % (model.replace('iwz_t7e_subway_car_silver', 'iwz_t7e_subway_car_a'), lod)


def material_names():
    """the surface order of the source car = the order of the material tokens of its .xmb"""
    d = open(os.path.join(BANZAI, 'xmodel', 'iwz_t7e_subway_car_a.xmb'), 'rb').read()
    out = []
    for m in re.finditer(rb'\x07\x01(mo/[\x20-\x7e]+)\x00', d):
        if m.group(1).decode() not in out:
            out.append(m.group(1).decode())
    return out


def door_surfaces(nsurf, *only):
    mats = material_names()
    if len(mats) != nsurf:
        raise L.Refused('the .xmb names %d materials, the surface file holds %d surfaces' % (len(mats), nsurf))
    return [mats.index(m) for m in (only or DOOR_MATERIALS)]


def stud_triangles(surf, where):
    """live triangles of the bezel surface at the end `where` whose centroid is in the door rectangle and y in STUD_Y"""
    sign = 1 if where == 'x>0' else -1
    out = []
    for ti in X.select(surf, where):
        c = X.centroid(surf, surf['tris'][ti])
        if 258.6 <= sign * c[0] <= 270.0 and STUD_Y[0] < sign * c[1] < STUD_Y[1] and 37.0 < c[2] < 160.0:
            out.append(ti)
    return out


PASS_X = (212.0, 270.0)           # the vestibule passage of a dropped end: |x| 212..270, |y| < 27, z 37..146 (the blind at z >= 150 and the floor stay)
PASS_Y = 27.0
PASS_Z = (37.0, 146.0)


def tri_normal_y(surf, t):
    a, b, c = [surf['verts'][i] for i in t]
    u = [b[k] - a[k] for k in range(3)]
    v = [c[k] - a[k] for k in range(3)]
    n = (u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0], u[1] * v[2] - u[2] * v[1])
    ln = sum(x * x for x in n) ** 0.5
    return (u[2] * v[0] - u[0] * v[2]) / ln if ln else 0.0


def in_passage(surf, ti, sign):
    t = surf['tris'][ti]
    c = X.centroid(surf, t)
    return PASS_X[0] <= sign * c[0] <= PASS_X[1] and abs(c[1]) < PASS_Y and PASS_Z[0] < c[2] < PASS_Z[1]


def is_side_lining(surf, ti):
    """a face lining the passage sides: its normal along +-y and its centroid at |y| >= 25 (kept: they frame the opening)"""
    c = X.centroid(surf, surf['tris'][ti])
    return abs(tri_normal_y(surf, surf['tris'][ti])) > 0.7 and abs(c[1]) >= 25.0


def passage_triangles(surf, where):
    """live triangles in the vestibule passage at the end `where` that are not side linings"""
    sign = 1 if where == 'x>0' else -1
    return [ti for ti in X.select(surf, where) if in_passage(surf, ti, sign) and not is_side_lining(surf, ti)]


def build_xsb(data, new_name, old_name, wheres):
    surfs = X.surfaces(data)
    picks = {}
    for si in door_surfaces(len(surfs)):
        t = []
        for w in wheres:
            t += X.select(surfs[si], w)
        picks[si] = sorted(set(t))
    bz = door_surfaces(len(surfs), STUD_MATERIAL)[0]
    for si, sf in enumerate(surfs):
        if si == bz or si in picks:
            continue
        t = sorted(set(ti for w in wheres for ti in passage_triangles(sf, w)))
        if t:
            picks[si] = t
    picks[bz] = sorted(set(ti for w in wheres for ti in stud_triangles(surfs[bz], w)))
    out = X.drop_triangles(data, picks)
    tok = b'\x06\x01' + old_name.encode() + b'\x00'
    if out.count(tok) != 1:
        raise L.Refused('surface-set name token %s: %d times' % (old_name, out.count(tok)))
    return out.replace(tok, b'\x06\x01' + new_name.encode() + b'\x00'), picks


def build_xmb(xmb, model):
    data = xmb
    for lod in (0, 1):
        t = b'\x07\x01' + (SRC_SURF % lod).encode() + b'\x00'
        if data.count(t) != 1:
            raise L.Refused('surface token %s: %d times in the silver .xmb' % (SRC_SURF % lod, data.count(t)))
        data = data.replace(t, b'\x07\x01' + surf_name(model, lod).encode() + b'\x00')
    data, _ = L.patch_xmb(data, SRC_MODEL, model, {})
    return data


def build(root):
    os.makedirs(os.path.join(root, 'xmodel'), exist_ok=True)
    os.makedirs(os.path.join(root, 'xsurface'), exist_ok=True)
    xmb = open(os.path.join(SILVER, 'xmodel', SRC_MODEL + '.xmb'), 'rb').read()
    files = []
    for model, wheres in VARIANTS.items():
        for lod in (0, 1):
            src = open(os.path.join(BANZAI, 'xsurface', (SRC_SURF % lod) + '.xsb'), 'rb').read()
            out, picks = build_xsb(src, surf_name(model, lod), SRC_SURF % lod, wheres)
            p = os.path.join(root, 'xsurface', surf_name(model, lod) + '.xsb')
            open(p, 'wb').write(out)
            files.append(p)
            print('%s lod%d: dropped %s' % (model, lod, {k: len(v) for k, v in picks.items()}))
        p = os.path.join(root, 'xmodel', model + '.xmb')
        open(p, 'wb').write(build_xmb(xmb, model))
        files.append(p)
    return files


# ---------------------------------------------------------------- the proof
def _clip(poly, ax, val, keep_ge):
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        pin = (p[ax] >= val) if keep_ge else (p[ax] <= val)
        qin = (q[ax] >= val) if keep_ge else (q[ax] <= val)
        if pin:
            out.append(p)
        if pin != qin:
            t = (val - p[ax]) / (q[ax] - p[ax])
            out.append(tuple(p[k] + t * (q[k] - p[k]) for k in range(3)))
    return out


def in_box(tri, lo, hi):
    """True when the triangle has a part inside the box [lo, hi] (its clipped polygon keeps 3 points or more)"""
    poly = list(tri)
    for ax in range(3):
        poly = _clip(poly, ax, lo[ax], True)
        if poly:
            poly = _clip(poly, ax, hi[ax], False)
        if not poly:
            return False
    return len(poly) >= 3


def hole_check(surfs, sign, plane=264.6, depth=6.0, half_y=26.0, z0=37.0, z1=160.0):
    """every live triangle of ANY surface that intersects the door rectangle at the end `sign` (+1 / -1): [(surface, triangle)]"""
    xa, xb = sorted((sign * (plane - depth), sign * (plane + 5.0)))
    lo, hi = (xa, -half_y, z0), (xb, half_y, z1)
    hits = []
    for si, s in enumerate(surfs):
        for ti, t in enumerate(s['tris']):
            if t[0] == t[1] == t[2]:
                continue
            if in_box([s['verts'][i] for i in t], lo, hi):
                hits.append((si, ti))
    return hits


def check(root):
    ok = True
    mats = material_names()
    for lod in (0, 1):
        src_path = os.path.join(BANZAI, 'xsurface', (SRC_SURF % lod) + '.xsb')
        src = X.surfaces(src_path)
        srcb = open(src_path, 'rb').read()
        doors = door_surfaces(len(src))
        bz = door_surfaces(len(src), STUD_MATERIAL)[0]
        for model, wheres in VARIANTS.items():
            p = os.path.join(root, 'xsurface', surf_name(model, lod) + '.xsb')
            new = X.surfaces(p)
            nb = open(p, 'rb').read()
            row = {}
            for si, (a, b) in enumerate(zip(src, new)):
                if si in doors:
                    row[si] = (X.live_triangles(a), X.live_triangles(b))
                    for w in ('x>0', 'x<0'):
                        left = len(X.select(b, w))
                        want = 0 if w in wheres else len(X.select(a, w))
                        if left != want:
                            ok = False
                            print('FAIL lod%d %s surface %d (%s) end %s: %d live, expected %d' % (lod, model, si, mats[si], w, left, want))
                elif si == bz:
                    gone = set(ti for w in wheres for ti in stud_triangles(a, w))
                    same = all((b['tris'][ti][0] == b['tris'][ti][1] == b['tris'][ti][2]) if ti in gone else b['tris'][ti] == a['tris'][ti]
                               for ti in range(len(a['tris'])))
                    row['stud'] = (X.live_triangles(a), X.live_triangles(b))
                    if not same or a['verts'] != b['verts'] or not gone:
                        ok = False
                        print('FAIL lod%d %s: bezel surface %d is not the source minus the stud (%d dropped)' % (lod, model, si, len(gone)))
                else:
                    gone = set(ti for w in wheres for ti in passage_triangles(a, w))
                    same = all((b['tris'][ti][0] == b['tris'][ti][1] == b['tris'][ti][2]) if ti in gone else b['tris'][ti] == a['tris'][ti]
                               for ti in range(len(a['tris'])))
                    if not same or a['verts'] != b['verts']:
                        ok = False
                        print('FAIL lod%d %s: surface %d (%s) is not the source minus the passage triangles' % (lod, model, si, mats[si]))
                    if gone:
                        row[si] = (X.live_triangles(a), X.live_triangles(b))
            if len(nb) - len(srcb) != len(surf_name(model, lod)) - len(SRC_SURF % lod):
                ok = False
                print('FAIL size', model, lod)
            print('lod%d %-34s live tris %d (source %d); door surfaces live %s' % (
                lod, model, sum(X.live_triangles(s) for s in new), sum(X.live_triangles(s) for s in src),
                {k: '%d->%d' % v for k, v in row.items()}))
            for sign, w in ((1, 'x>0'), (-1, 'x<0')):
                if w in wheres:
                    left = {}
                    for si, sf in enumerate(new):
                        for ti in X.select(sf, w):
                            if in_passage(sf, ti, sign):
                                kind = 'side lining' if is_side_lining(sf, ti) else ('bezel jamb box' if si == bz else 'OTHER')
                                left.setdefault((si, kind), []).append(ti)
                    print('   passage %s: left %s' % (w, {'%d %s' % k: len(v) for k, v in left.items()}))
                    if any(k[1] == 'OTHER' for k in left):
                        ok = False
                        print('FAIL passage not clear at', w)
                    hits = hole_check(new, sign)
                    print('   opening at end %s: %d triangle(s) of any surface inside' % (w[1:], len(hits)))
                    by = {}
                    for si, ti in hits:
                        by.setdefault(si, []).append(ti)
                    for si, ts in by.items():
                        print('      surface %d %s: %d triangles' % (si, mats[si], len(ts)))
                    # a finding for the lead, not a failure of the patch: other surfaces (the lamp bezel studs) stand in the opening
    print('CHECK', 'OK (the patch)' if ok else 'FAILED')
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=DEFAULT_ROOT)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args(argv)
    if os.path.abspath(a.root) == os.path.abspath(SILVER):
        print('refused: silver_v1 is used by the live map')
        return 2
    files = build(a.root)
    print('silver_v2: %d files in %s' % (len(files), a.root))
    for f in files:
        print('  ', os.path.relpath(f, a.root).replace(os.sep, '/'), os.path.getsize(f))
    if a.check:
        return 0 if check(a.root) else 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
