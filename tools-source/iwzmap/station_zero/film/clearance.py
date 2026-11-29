r"""clearance: a review camera must stand where a player can stand (worker R5, 29 Nov 2026).

    python light_measure.py clearance <doc> [--cams a,b] [--radius 16]

For each camera record of a Studio document, every blocking record whose shape comes within `radius` units of the eye in x/y while
reaching into the height band 0 .. eye z (a player's capsule) is an offender. Blocking records: box (mode clip, collision or none;
not mode render), wall, door, prop with a `clip` box (relative to its origin, turned by yaw), and render or plain meshes (per triangle).
Not blocking: floor, ceiling, room slabs, decal, sign, light, material, marker, spawner, prop without clip (its model bounds are unknown
here: a known blind spot), replace. A room counts as its four walls (`thick`); wall and room openings are cut out (side posts and lintel stay).
"""
import glob
import json
import math
import os

FLOOR_TOL = 2.0     # a record whose top is under this is a floor surface, not an obstacle


def _doc_layers(doc_dir):
    out = []
    for f in sorted(glob.glob(os.path.join(doc_dir, 'layers', '*.json'))):
        with open(f, encoding='utf-8') as fh:
            out.append((os.path.basename(f), json.load(fh).get('objects', [])))
    return out


def _box_dist(px, py, b):
    dx = max(b[0] - px, 0.0, px - b[3])
    dy = max(b[1] - py, 0.0, py - b[4])
    return math.hypot(dx, dy)


def _seg_dist(px, py, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _tri_dist(px, py, t):
    a, b, c = t
    s = [(b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0]),
         (c[0] - b[0]) * (py - b[1]) - (c[1] - b[1]) * (px - b[0]),
         (a[0] - c[0]) * (py - c[1]) - (a[1] - c[1]) * (px - c[0])]
    if all(v >= 0 for v in s) or all(v <= 0 for v in s):
        return 0.0
    return min(_seg_dist(px, py, a, b), _seg_dist(px, py, b, c), _seg_dist(px, py, c, a))


def _prop_box(r):
    c = r.get('clip')
    if not isinstance(c, (list, tuple)) or len(c) != 6:
        return None
    ox, oy, oz = r['origin']
    yaw = math.radians((r.get('angles') or [0, r.get('yaw', 0), 0])[1])
    cs, sn = math.cos(yaw), math.sin(yaw)
    pts = [(ox + x * cs - y * sn, oy + x * sn + y * cs) for x in (c[0], c[3]) for y in (c[1], c[4])]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [min(xs), min(ys), oz + c[2], max(xs), max(ys), oz + c[5]]


def _with_openings(box, axis, ops):
    """a wall box along `axis` ('x' or 'y') minus its openings [a, b, z0, z1]: the pieces left (side posts full height, lintel above)"""
    i = 0 if axis == 'x' else 1
    pieces, cur = [], box[i]
    for a, b, z0, z1 in sorted(ops):
        if a > cur:
            pieces.append(_cut(box, i, cur, a))
        pieces.append(_cut(box, i, max(a, box[i]), min(b, box[i + 3]), z0=z1))
        cur = max(cur, b)
    if cur < box[i + 3]:
        pieces.append(_cut(box, i, cur, box[i + 3]))
    return pieces


def _cut(box, i, a, b, z0=None):
    p = list(box)
    p[i], p[i + 3] = a, b
    if z0 is not None:
        p[2] = max(p[2], z0)
    return p


def _blockers(r):
    """yield ('box', [x0,y0,z0,x1,y1,z1]) or ('tris', [tri...]) for the part of a record that blocks a player"""
    k = r.get('kind')
    if k in ('box', 'wall', 'door'):
        if r.get('mode') == 'render':
            return
        if k == 'wall' and r.get('openings'):
            for b in _with_openings(r['box'], r.get('axis', 'x'), r['openings']):
                yield 'box', b
        else:
            yield 'box', r['box']
    elif k == 'room':
        x0, y0, z0, x1, y1, z1 = r['box']
        t = r.get('thick', 16)
        walls = {'s': ('x', [x0, y0, z0, x1, y0 + t, z1]), 'n': ('x', [x0, y1 - t, z0, x1, y1, z1]),
                 'w': ('y', [x0, y0, z0, x0 + t, y1, z1]), 'e': ('y', [x1 - t, y0, z0, x1, y1, z1])}
        for w, (axis, b) in walls.items():
            ops = [(o['s'][0], o['s'][1], o['z'][0], o['z'][1]) for o in r.get('openings', []) if o.get('wall') == w]
            for piece in (_with_openings(b, axis, ops) if ops else [b]):
                yield 'box', piece
    elif k == 'prop':
        b = _prop_box(r)
        if b:
            yield 'box', b
    elif k == 'mesh' and r.get('tris'):
        yield 'tris', r['tris']


def camera_clearance(doc_dir, radius=16.0, cams=None, layers=None):
    """{camera name: [offenders nearest first]} for every camera (or those in `cams`); each offender is
    {'id', 'layer', 'kind', 'dist'}; an empty list is a camera a player can stand at."""
    layers = layers if layers is not None else _doc_layers(doc_dir)
    cameras = [r for f, objs in layers for r in objs if r.get('kind') == 'camera' and (cams is None or r.get('name') in cams)]
    res = {}
    for cam in cameras:
        px, py, pz = cam['origin'][:3]
        found = {}
        for f, objs in layers:
            for r in objs:
                best = None
                for typ, g in _blockers(r):
                    if typ == 'box':
                        if g[5] <= FLOOR_TOL or g[2] >= pz:
                            continue
                        d = _box_dist(px, py, g)
                    else:
                        d = None
                        for t in g:
                            zs = (t[0][2], t[1][2], t[2][2])
                            if max(zs) <= FLOOR_TOL or min(zs) >= pz:
                                continue
                            if min(v[0] for v in t) - radius > px or max(v[0] for v in t) + radius < px \
                                    or min(v[1] for v in t) - radius > py or max(v[1] for v in t) + radius < py:
                                continue
                            dd = _tri_dist(px, py, t)
                            d = dd if d is None else min(d, dd)
                        if d is None:
                            continue
                    best = d if best is None else min(best, d)
                if best is not None and best < radius:
                    found[r['id']] = {'id': r['id'], 'layer': f, 'kind': r['kind'], 'dist': round(best, 1)}
        res[cam['name']] = sorted(found.values(), key=lambda o: o['dist'])
    return res


def report(res, top=3):
    """one line per camera that fails; empty list when all pass"""
    return ['BLOCKED %s: %s' % (n, '; '.join('%s [%s, %s] %.1f' % (o['id'], o['layer'], o['kind'], o['dist']) for o in offs[:top])
                                + (' (+%d more)' % (len(offs) - top) if len(offs) > top else ''))
            for n, offs in res.items() if offs]
