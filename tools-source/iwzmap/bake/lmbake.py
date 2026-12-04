"""Lightmap baker for generated IW7 worlds (iwzmap).

usage: lmbake.py <source dir> <lights.json> <out dir> [--texel 8] [--rays 100] [--bounces 2] [--quick] [--denoise 1]

<source dir> is an iwzcompile source (world.bin, colmap.hkx, ...). The out dir receives a copy of it with
  world.bin          lightmap coordinates rewritten to the baked atlas (planar groups or authored UV islands)
  lightmap/          primary.dds (BC4), secondary.dds (BC6H, two halves), secondunorm.dds (R8G8): the
                     images the compiler (x64-zt iwzmap_lightmap.cpp) ships as the world lightmap
  lighting.txt       light grid relight boxes computed from the same bake (models match walls)
  bake.json          atlas, charts, light list, timings, encode error; bake.npz float images and texels
  preview_*.png      tone-mapped previews (E = irradiance seen by the flat surface normal)

Engine format (from the lit-surface pixel shaders, see bake/README.md):
  E = A + ssao * B * saturate(dot(N, D)),  diffuse = albedo * E   (no exposure constant)
  A = secondary top half, B = secondary bottom half, D = secondunorm (rotated octahedral, tangent frame:
  x tangent, y bitangent = cross(tangent, normal) for packed tangent w > 0, z normal), S = primary sun visibility.
The bake keeps lights' direct light in B along their luminance-weighted mean direction (B = E_direct / D.z so
the flat surface receives exactly E_direct) and indirect light (bounces, emissive surfaces, sky, ambient fill
with ambient occlusion) in A.

Units: lightmap values are radiance-like (the shader multiplies them by the albedo and outputs radiance).
A point light of intensity I gives E = I * (100 / d)^2 * cos(theta) * window(d / radius).

lights.json:
  {"texel": 8, "albedo": {"w/concrete_floor_polished_01": [r, g, b], ...}, "default_albedo": [0.5, 0.5, 0.5],
   "emissive": {"<material>": [r, g, b]}, "sky": [r, g, b], "ambient": {"color": [r, g, b], "ao_radius": 96},
   "sun": {"dir": [x, y, z], "color": [r, g, b]},          # optional: baked sun visibility -> primary
   "lights": [{"type": "point"|"spot", "origin": [x, y, z], "color": [r, g, b], "intensity": I,
               "radius": R, "size": s, "dir": [x, y, z], "inner": deg, "outer": deg}],
   "probe_cell": 128}
"""
import argparse, json, math, os, shutil, struct, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import iw7image, rt

PAD = 2

VD = np.dtype([('pos', '<f4', 3), ('bs', '<f4'), ('col', 'u1', 4), ('uv', '<f4', 2), ('lm', '<f4', 2), ('n', '<u4'), ('t', '<u4')])
SD = np.dtype([('mat', '<u4'), ('first', '<u4'), ('vc', '<u4'), ('base', '<u4'), ('tc', '<u4'), ('mn', '<f4', 3), ('mx', '<f4', 3)])
assert VD.itemsize == 44 and SD.itemsize == 44


# ------------------------------------------------------------------ world.bin
def read_world(path):
    b = open(path, 'rb').read()
    magic, ver = struct.unpack_from('<II', b, 0)
    if magic != 0x575A5749 or ver not in (1, 2):
        raise SystemExit('world.bin: bad magic/version')
    off = 8
    nm, = struct.unpack_from('<I', b, off); off += 4
    mats = []
    for _ in range(nm):
        l, = struct.unpack_from('<H', b, off); off += 2
        mats.append(b[off:off + l].decode()); off += l
    nv, = struct.unpack_from('<I', b, off); off += 4
    verts = np.frombuffer(b, VD, nv, off).copy(); off += nv * VD.itemsize
    ni, = struct.unpack_from('<I', b, off); off += 4
    idx = np.frombuffer(b, '<u2', ni, off).copy(); off += ni * 2
    ns, = struct.unpack_from('<I', b, off); off += 4
    # version 2: the surface record is the 44 byte one + layer_offset, layer_stride; then u32 size and the layer blob (docs/station-zero/redesign/BLEND-LAYERS.md 4.1)
    lay_off = np.zeros(ns, '<u4'); lay_stride = np.zeros(ns, '<u4'); blob = b''
    if ver == 2:
        rec = np.frombuffer(b, np.dtype([('s', SD), ('lo', '<u4'), ('ls', '<u4')]), ns, off); off += ns * rec.itemsize
        surfs = rec['s'].copy(); lay_off = rec['lo'].copy(); lay_stride = rec['ls'].copy()
        bl, = struct.unpack_from('<I', b, off); off += 4
        blob = bytes(b[off:off + bl]); off += bl
    else:
        surfs = np.frombuffer(b, SD, ns, off).copy(); off += ns * SD.itemsize
    bounds = struct.unpack_from('<6f', b, off)
    return {'materials': mats, 'verts': verts, 'indices': idx, 'surfaces': surfs, 'bounds': bounds,
            'ver': ver, 'layer': blob, 'layer_off': lay_off, 'layer_stride': lay_stride}


def write_world(w, path):
    v2 = w.get('ver', 1) == 2
    out = bytearray(struct.pack('<II', 0x575A5749, 2 if v2 else 1))
    out += struct.pack('<I', len(w['materials']))
    for m in w['materials']:
        e = m.encode(); out += struct.pack('<H', len(e)) + e
    out += struct.pack('<I', len(w['verts'])) + w['verts'].tobytes()
    out += struct.pack('<I', len(w['indices'])) + w['indices'].astype('<u2').tobytes()
    out += struct.pack('<I', len(w['surfaces']))
    if v2:
        for k in range(len(w['surfaces'])):
            out += w['surfaces'][k:k + 1].tobytes() + struct.pack('<II', int(w['layer_off'][k]), int(w['layer_stride'][k]))
        out += struct.pack('<I', len(w['layer'])) + bytes(w['layer'])
    else:
        out += w['surfaces'].tobytes()
    out += struct.pack('<6f', *w['bounds'])
    open(path, 'wb').write(out)


def unpack(q):
    q = q.astype(np.int64)
    v = np.stack([(q >> 0) & 1023, (q >> 10) & 1023, (q >> 20) & 1023], -1) / 511.5 - 1.0
    return v, ((q >> 30) & 3) / 3.0


def norm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def cross3(a, b):
    # np.cross on single 3-vectors costs ~20 us; the same products in the same order, plain arithmetic
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


def snap(v, eps=2e-3):
    a = np.abs(v)
    if a.max() > 1 - eps:
        out = np.zeros(3); k = int(np.argmax(a)); out[k] = np.sign(v[k]); return out
    return v


# ------------------------------------------------------------------ charts and atlas
def is_sky_material(name):
    """the world material of a sky box (drawn by the engine as the sky: `w/sky_*`)"""
    n = name.decode('latin1') if isinstance(name, bytes) else str(name)
    return n.startswith('w/sky_') or n.startswith('sky_')


def room_bounds(w):
    """world bounds without the surfaces of sky materials"""
    lo = np.full(3, np.inf); hi = np.full(3, -np.inf)
    pos = w['verts']['pos'].astype(np.float64)
    for s in w['surfaces']:
        if is_sky_material(w['materials'][int(s['mat'])]):
            continue
        p = pos[int(s['first']):int(s['first']) + int(s['vc'])]
        if len(p):
            lo = np.minimum(lo, p.min(0)); hi = np.maximum(hi, p.max(0))
    return tuple(float(x) for x in (*lo, *hi)) if np.isfinite(lo).all() else tuple(w['bounds'])


def drop_non_occluders(tri_v, tri_lm, tri_mat, materials, names):
    """the scene of the rays without the triangles of the materials in `names` (decals, glass, fences: lit like any surface, but they stop no light).
    The three arrays stay aligned with each other, so every ray hit still finds its own lightmap coordinates and material. -> (tri_v, tri_lm, tri_mat, dropped)"""
    names = set(names or ())
    if not names or not len(tri_mat):
        return tri_v, tri_lm, tri_mat, 0
    skip = np.array([m in names for m in materials], bool)
    keep = ~skip[tri_mat]
    n = int((~keep).sum())
    if not n:
        return tri_v, tri_lm, tri_mat, 0
    return [v[keep] for v in tri_v], [v[keep] for v in tri_lm], tri_mat[keep], n


def occluder_triangles(cfg):
    """cfg['occluder_tris'] ([[[x, y, z] x 3] ...]: shadow casters that draw nothing, stock caulk_shadow) as three (n, 3) arrays, or None"""
    tris = cfg.get('occluder_tris') or []
    if not tris:
        return None
    a = np.array(tris, float).reshape(-1, 3, 3)
    return [a[:, 0], a[:, 1], a[:, 2]]


def uv_islands(tris, pos, uv):
    """Connect only across a complete matching geometric and UV edge."""
    if not tris:
        return []
    used = np.unique(tris)
    corners = np.column_stack((np.rint(pos[used] * 1000), np.rint(uv[used] * 1e6))).astype(np.int64)
    keys = dict(zip(used, map(tuple, corners)))
    parent = list(range(len(tris)))
    owner = {}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, (a, b, c) in enumerate(tris):
        for v1, v2 in ((a, b), (b, c), (c, a)):
            edge = tuple(sorted((keys[v1], keys[v2])))
            other = owner.setdefault(edge, i)
            parent[root(i)] = root(other)
    groups = {}
    for i, tri in enumerate(tris):
        groups.setdefault(root(i), []).append(tri)
    return groups.values()


def uv_charts(tris, pos, uv, texel, surface, mat):
    """Bake density follows world area; UVs determine shape, seams and interpolation."""
    if not tris:
        return []
    faces = np.asarray(tris)
    delta = uv[faces[:, 1:]] - uv[faces[:, :1]]
    area_uv = np.abs(delta[:, 0, 0] * delta[:, 1, 1] - delta[:, 0, 1] * delta[:, 1, 0])
    valid = area_uv >= 1e-14
    groups = [(g, None) for g in uv_islands(faces[valid].tolist(), pos, uv)]
    for face in faces[~valid]:
        # Smart Project can collapse a thin face when it is nearly edge-on.
        # Give just that face its own local projection and keep the other islands.
        p0, p1, p2 = pos[face]
        e = norm(p1 - p0)
        n = norm(cross3(p1 - p0, p2 - p0))
        b = cross3(n, e)
        groups.append(([tuple(face)], (pos[face] - p0) @ np.stack((e, b), axis=1)))
    result = []
    for group, override in groups:
        faces = np.asarray(group)
        vs = np.unique(faces)
        pts_uv = uv[vs] if override is None else override
        mn, mx = pts_uv.min(axis=0), pts_uv.max(axis=0)
        extent = mx - mn
        uv_tri = uv[faces] if override is None else override[None]
        delta = uv_tri[:, 1:] - uv_tri[:, :1]
        area_uv = np.abs(delta[:, 0, 0] * delta[:, 1, 1] - delta[:, 0, 1] * delta[:, 1, 0]).sum()
        e1, e2 = (pos[faces[:, j]] - pos[faces[:, 0]] for j in (1, 2))
        area_vectors = np.cross(e1, e2)
        area_world = np.linalg.norm(area_vectors, axis=1).sum()
        density = math.sqrt(area_world / area_uv) / texel
        ns, nr = np.maximum(1, np.ceil(extent * density)).astype(int)
        result.append({'surface': surface, 'mat': mat, 'tris': group, 'verts': vs.tolist(),
                       'uv_min': mn, 'uv_extent': extent, 'ns': int(ns), 'nr': int(nr),
                       'n': norm(area_vectors.sum(axis=0)), 'uv_override': override})
    return result


def build_charts(w, texel, authored=False):
    """Planar triangle groups per surface. Double-sided duplicates (same corners, reversed) are baked once."""
    verts = w['verts']
    pos = verts['pos'].astype(np.float64)
    nrm, _ = unpack(verts['n']); nrm = norm(nrm)
    tan, tw = unpack(verts['t'])
    uv = verts['lm'].astype(np.float64) if authored else None
    charts, front = [], []          # front: (a, b, c, surface) baked triangles (global vertex ids)
    for si, s in enumerate(w['surfaces']):
        if is_sky_material(w['materials'][int(s['mat'])]):
            continue                  # a sky box is not a surface of the room: no chart, no occluder (the rays that reach it are the sky's)
        tri = w['indices'][s['base']:s['base'] + s['tc'] * 3].reshape(-1, 3).astype(np.int64) + s['first']
        seen = {}
        keep = []
        for a, b, c in tri:
            g = cross3(pos[b] - pos[a], pos[c] - pos[a])
            if np.linalg.norm(g) < 1e-9: continue
            key = tuple(sorted((a, b, c)))
            facing = np.dot(g, nrm[a] + nrm[b] + nrm[c]) > 0
            if key in seen:
                if facing and not seen[key][1]:
                    keep[seen[key][0]] = (a, b, c); seen[key] = (seen[key][0], True)
                continue
            seen[key] = (len(keep), facing); keep.append((a, b, c))
        if authored and len(tri) and np.all(uv[tri[0], 0] < -0.5):
            if np.any(uv[tri, 0] >= -0.5):
                raise ValueError(f'surface {si}: mixed authored and legacy lightmap UVs')
            charts.extend(uv_charts(keep, pos, uv, texel, si, int(s['mat'])))
            front.extend((*t, si) for t in keep)
            continue
        # union-find over shared corners (welded by position: generated meshes are often unindexed, one quad per
        # triangle pair), split by normal direction and plane
        parent = list(range(len(keep)))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        owner = {}
        for k, t in enumerate(keep):
            for v in t:
                # corner key: position and shading frame (corners shared by perpendicular walls stay apart)
                key = tuple(np.round(pos[v] * 8).astype(np.int64)) + tuple(np.round(nrm[v] * 64).astype(np.int64)) + \
                    tuple(np.round(tan[v] * 64).astype(np.int64)) + (int(tw[v] > 0),)
                if key in owner:
                    ra, rb = find(owner[key]), find(k)
                    q = keep[ra][0]
                    # same plane and the same shading frame (D is encoded in the frame of one chart vertex)
                    if ra != rb and np.dot(nrm[q], nrm[t[0]]) > 0.999 and np.dot(tan[q], tan[t[0]]) > 0.999 and \
                            tw[q] == tw[t[0]] and abs(np.dot(nrm[t[0]], pos[q] - pos[t[0]])) < 0.25:
                        parent[ra] = rb
                else:
                    owner[key] = k
        groups = {}
        for k in range(len(keep)): groups.setdefault(find(k), []).append(k)
        for g in groups.values():
            tris = [keep[k] for k in g]
            vs = sorted({v for t in tris for v in t})
            # layout frame from the geometry (exact plane; near-axis vectors snapped), shading frame from the
            # packed vertex normal/tangent the shader decodes (D is encoded in that frame)
            n = snap(norm(sum(cross3(pos[b] - pos[a], pos[c] - pos[a]) for a, b, c in tris)))
            t0 = tan[vs[0]] - n * np.dot(tan[vs[0]], n)
            if np.linalg.norm(t0) < 1e-6:
                t0 = cross3(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0])
            t0 = snap(norm(t0))
            sgn = -1.0 if tw[vs[0]] > 0 else 1.0       # shader: bitangent = cross(N, T) * (w > 0 ? -1 : 1)
            bt = sgn * cross3(n, t0)
            sn = norm(nrm[vs[0]]); st = norm(tan[vs[0]])
            sb = sgn * cross3(sn, st)
            P = pos[vs]
            s2 = P @ t0; r2 = P @ bt
            s0, s1, r0, r1 = s2.min(), s2.max(), r2.min(), r2.max()
            ns = max(1, int(math.ceil((s1 - s0) / texel - 1e-6))); nr = max(1, int(math.ceil((r1 - r0) / texel - 1e-6)))
            charts.append({'surface': si, 'tris': tris, 'verts': vs, 'n': n, 't': t0, 'b': bt, 'd': float((P @ n).mean()),
                           'sn': sn, 'st': st, 'sb': sb,
                           's0': s0, 'r0': r0, 'ns': ns, 'nr': nr, 'ts': (s1 - s0) / ns if s1 > s0 else texel,
                           'tr': (r1 - r0) / nr if r1 > r0 else texel, 'mat': int(s['mat'])})
            front += [(a, b, c, si) for a, b, c in tris]
    return charts, front


def split_shared_vertices(w, charts):
    """Give every lightmap chart its own copy of a vertex that two or more charts share (R7 baker bug: the vertex kept
    only the last chart's lightmap coordinate, so the triangles of the other charts read the atlas from far away).

    The first chart (in chart order) keeps the original vertex, every later chart gets a copy appended at the end of the
    surface's vertex range (indices are relative to the surface's firstVertex, u16). Triangle counts and the index layout
    do not change; w['verts'], w['surfaces'] (first) and w['indices'] are replaced, charts are updated in place (tris,
    verts, global ids in the new numbering). A triangle that was not baked (the reversed side of a double sided pair)
    follows the chart of its twin so it reads the same texels. Returns {'added': n, 'surfaces_split': k}."""
    verts, idx, surfs = w['verts'], w['indices'], w['surfaces']
    by_surface = {}
    for ci, c in enumerate(charts):
        by_surface.setdefault(c['surface'], []).append(ci)
    pieces, new_idx, new_surfs = [], idx.copy(), surfs.copy()
    # world.bin v2: a copied vertex is an exact copy of an existing one in the same surface (nothing is created on an edge, so nothing is interpolated):
    # its colour is in the 44 byte vertex and its layer record (whatever the technique's stride and fields: planar uv floats, packed rotation bytes, per
    # the layout table of layerstream) is copied byte for byte. The blob is re-laid out per surface, 4 aligned.
    lstride = w.get('layer_stride'); lblob = np.frombuffer(w.get('layer', b''), np.uint8)
    lpieces, new_loff, lpos = [], np.zeros(len(surfs), '<u4'), 0
    total = added = split = 0
    for si, s in enumerate(surfs):
        f, vc, base, tc = int(s['first']), int(s['vc']), int(s['base']), int(s['tc'])
        cis = by_surface.get(si, [])
        owner, extra, extra_src = {}, {}, []      # extra[(chart, old global id)] -> local index in the new range
        for ci in cis:
            for v in charts[ci]['verts']:
                if v not in owner:
                    owner[v] = ci
                else:
                    extra[(ci, v)] = vc + len(extra_src); extra_src.append(v)
        if vc + len(extra_src) > 65535:
            raise SystemExit('surface %d: %d vertices after splitting the lightmap charts (u16 limit 65535); '
                             'split the surface smaller in the exporter' % (si, vc + len(extra_src)))
        new_surfs['first'][si] = total
        new_surfs['vc'][si] = vc + len(extra_src)
        pieces.append(verts[f:f + vc])
        if extra_src:
            pieces.append(verts[np.array(extra_src, np.int64)])
            split += 1; added += len(extra_src)
        if lstride is not None and int(lstride[si]):
            st, o = int(lstride[si]), int(w['layer_off'][si])
            rec = lblob[o:o + vc * st].reshape(vc, st)
            new = np.concatenate([rec, rec[np.array(extra_src, np.int64) - f]]) if extra_src else rec
            new_loff[si] = lpos; lpos += new.size; lpieces.append(new.reshape(-1))

        def loc(ci, v):                           # local index (new range) of old global vertex v as seen by chart ci
            return extra.get((ci, v), v - f)
        twin = {}                                 # sorted old corners -> chart
        for ci in cis:
            for t in charts[ci]['tris']:
                twin[tuple(sorted(t))] = ci
        old = idx[base:base + tc * 3].reshape(-1, 3).astype(np.int64) + f
        out = new_idx[base:base + tc * 3].reshape(-1, 3)
        for k, t in enumerate(old):
            ci = twin.get(tuple(sorted(int(x) for x in t)))
            out[k] = [loc(ci, int(x)) if ci is not None else int(x) - f for x in t]
        for ci in cis:
            c = charts[ci]
            c['tris'] = [tuple(total + loc(ci, v) for v in t) for t in c['tris']]
            c['verts'] = sorted({v for t in c['tris'] for v in t})
        total += vc + len(extra_src)
    w['verts'] = np.concatenate(pieces) if pieces else verts
    w['indices'], w['surfaces'] = new_idx, new_surfs
    if lstride is not None:
        w['layer'] = np.concatenate(lpieces).tobytes() if lpieces else b''
        w['layer_off'] = new_loff
    return {'added': added, 'surfaces_split': split}


def _a4(x):
    return (x + 3) & ~3


def chart_pad(n):
    """Gutter (texels, each side) of a chart axis of n texels. The chart is stored in whole 4 x 4 blocks (BC-compressed
    lightmaps: two charts never share a block), so a gutter of 2 costs nothing when it does not change the aligned size;
    when it does (tiny charts: 1 to 2 texels, 5 to 6) the gutter is 1, which still keeps one texel of bilinear border."""
    return PAD if _a4(n + 2 * PAD) == _a4(n + 2) else 1


def skyline_pack(ws, hs, W, Hmax):
    """Bottom-left skyline packing of rectangles whose sizes are multiples of 4, onto an atlas W wide and at most Hmax
    high. Returns (x, y, used height) arrays, or None when the rectangles do not fit."""
    ws = np.asarray(ws, np.int64); hs = np.asarray(hs, np.int64)
    n = len(ws)
    if n == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64), 0
    if int(ws.max()) > W:
        return None
    order = np.lexsort((-ws, -hs))                 # tallest first, then widest
    W4, H4 = W // 4, Hmax // 4
    col = np.zeros(W4, np.int64)
    xs = np.zeros(n, np.int64); ys = np.zeros(n, np.int64)
    wv = np.lib.stride_tricks.sliding_window_view
    for i in order:
        w = int(ws[i]) // 4; h = int(hs[i]) // 4
        m = wv(col, w).max(axis=1) if w > 1 else col
        x = int(m.argmin()); y = int(m[x])         # lowest, then leftmost
        if y + h > H4:
            return None
        col[x:x + w] = y + h
        xs[i] = x * 4; ys[i] = y * 4
    return xs, ys, int(col.max()) * 4


def pack(charts):
    """Gives every chart its gutters (c['px'], c['py']), its size in whole 4 x 4 blocks (c['w'], c['h']) and its place
    (c['x'], c['y']); returns the atlas size (W, H), both powers of two, H <= W."""
    for c in charts:
        c['px'] = chart_pad(c['ns']); c['py'] = chart_pad(c['nr'])
        c['w'] = _a4(c['ns'] + 2 * c['px']); c['h'] = _a4(c['nr'] + 2 * c['py'])
    ws = np.array([c['w'] for c in charts], np.int64); hs = np.array([c['h'] for c in charts], np.int64)
    for W in (256, 512, 1024, 2048, 4096):
        r = skyline_pack(ws, hs, W, W)
        if r is None:
            continue
        xs, ys, used = r
        H = 4
        while H < used:
            H *= 2
        if H <= W:
            for c, x, y in zip(charts, xs.tolist(), ys.tolist()):
                c['x'], c['y'] = x, y
            return W, H
    raise SystemExit('atlas does not fit 4096 x 4096 (increase --texel)')


def raster_uv_chart(c, source_uv, pos, normal, tangent, hand):
    """Rasterize each triangle's texel bounds and interpolate its world and shading frames."""
    ns, nr = c['ns'], c['nr']
    tris = np.asarray(c['tris'])
    uv = source_uv[tris] if c['uv_override'] is None else c['uv_override'][None]
    uv = (uv - c['uv_min']) / c['uv_extent'] * [ns, nr]
    tri_ids = np.full((nr, ns), -1, dtype=np.int64)
    weights = np.zeros((nr, ns, 3))
    for k, (a, b, d) in enumerate(uv):
        lo = np.maximum(0, np.ceil(np.min((a, b, d), axis=0) - 0.50001).astype(int))
        hi = np.minimum([ns, nr], np.floor(np.max((a, b, d), axis=0) + 0.50001).astype(int))
        if np.any(hi <= lo):
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        ab, ad = b - a, d - a
        det = ab[0] * ad[1] - ab[1] * ad[0]
        if abs(det) < 1e-12:
            continue
        dx, dy = (x + .5 - a[0]), (y + .5 - a[1])
        u = (dx * ad[1] - dy * ad[0]) / det
        v = (ab[0] * dy - ab[1] * dx) / det
        inside = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        x, y = x[inside], y[inside]
        tri_ids[y, x] = k
        weights[y, x] = np.column_stack((1 - u[inside] - v[inside], u[inside], v[inside]))
    if (tri_ids < 0).all():
        # A feature smaller than one texel still needs a sample on the actual surface.
        candidate = np.cross(pos[tris[:, 1]] - pos[tris[:, 0]], pos[tris[:, 2]] - pos[tris[:, 0]])
        k = np.linalg.norm(candidate, axis=1).argmax()
        x, y = np.clip(uv[k].mean(axis=0).astype(int), [0, 0], [ns - 1, nr - 1])
        tri_ids[y, x], weights[y, x] = k, [1/3, 1/3, 1/3]
    y, x = np.where(tri_ids >= 0)
    vtx = tris[tri_ids[y, x]]
    wt = weights[y, x]
    p0, p1, p2 = pos[vtx].transpose(1, 0, 2)
    n = norm(np.cross(p1 - p0, p2 - p0))
    interp = lambda values: (values[vtx] * wt[..., None]).sum(axis=1)
    sn = norm(interp(normal))
    st = interp(tangent)
    st = norm(st - sn * (sn * st).sum(axis=1)[:, None])
    sb = np.cross(sn, st) * np.where((hand[vtx] * wt).sum(axis=1) > 0, -1, 1)[:, None]
    # Sample offsets tangent to the geometry so shadow rays do not start inside it.
    t = norm(p1 - p0)
    b = np.cross(n, t)
    q = uv[tri_ids[y, x]]
    u, v = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    inv = np.divide(.5, det, out=np.zeros_like(det), where=np.abs(det) > 1e-12)[:, None]
    tu = ((p1 - p0) * v[:, 1:2] - (p2 - p0) * u[:, 1:2]) * inv
    tv = ((p2 - p0) * u[:, 0:1] - (p1 - p0) * v[:, 0:1]) * inv
    return dict(pos=interp(pos), x=x, y=y, n=n, t=t, b=b, sn=sn, st=st, sb=sb, tu=tu, tv=tv)


def chart_texels(charts, w, W, H):
    """Texel centres, frames and coverage of every chart; vertex lightmap coordinates."""
    verts = w['verts']
    pos = verts['pos'].astype(np.float64)
    rows, parametric = [], []
    source_uv = verts['lm'].astype(np.float64)
    normal, _ = unpack(verts['n'])
    tangent, hand = unpack(verts['t'])
    for ci, c in enumerate(charts):
        if 'uv_min' in c:
            r = raster_uv_chart(c, source_uv, pos, normal, tangent, hand)
            r['x'] += c['x'] + c['px']
            r['y'] += c['y'] + c['py']
            r['chart'] = np.full(len(r['x']), ci)
            r['mat'] = np.full(len(r['x']), c['mat'])
            parametric.append(r)
            vs = c['verts'] if c['uv_override'] is None else list(c['tris'][0])
            src_uv = source_uv[vs] if c['uv_override'] is None else c['uv_override']
            coords = (src_uv - c['uv_min']) / c['uv_extent'] * [c['ns'], c['nr']]
            verts['lm'][vs] = (coords + [c['x'] + c['px'], c['y'] + c['py']]) / [W, H]
            continue
        ii, jj = np.meshgrid(np.arange(c['ns']), np.arange(c['nr']), indexing='xy')
        s = c['s0'] + (ii.ravel() + 0.5) * c['ts']; r = c['r0'] + (jj.ravel() + 0.5) * c['tr']
        p = s[:, None] * c['t'] + r[:, None] * c['b'] + c['d'] * c['n']
        # coverage: texel centre inside a chart triangle (2D), with a small tolerance
        inside = np.zeros(len(s), bool)
        for a, b, cc in c['tris']:
            P = np.array([[pos[v] @ c['t'], pos[v] @ c['b']] for v in (a, b, cc)])
            v0 = P[1] - P[0]; v1 = P[2] - P[0]
            d = v0[0] * v1[1] - v0[1] * v1[0]
            if abs(d) < 1e-9: continue
            qx = s - P[0, 0]; qy = r - P[0, 1]
            u = (qx * v1[1] - qy * v1[0]) / d; v = (v0[0] * qy - v0[1] * qx) / d
            e = 0.5 * c['ts'] / max(np.linalg.norm(v0), 1e-6)
            inside |= (u >= -e) & (v >= -e) & (u + v <= 1 + e)
        rows.append({'chart': np.full(len(s), ci), 'x': c['x'] + c['px'] + ii.ravel(), 'y': c['y'] + c['py'] + jj.ravel(), 'pos': p,
                     'inside': inside})
        for v in c['verts']:
            pv = pos[v]
            verts['lm'][v, 0] = (c['x'] + c['px'] + (pv @ c['t'] - c['s0']) / c['ts']) / W
            verts['lm'][v, 1] = (c['y'] + c['py'] + (pv @ c['b'] - c['r0']) / c['tr']) / H
    if not rows:
        return {k: np.concatenate([r[k] for r in parametric]) for k in parametric[0]}
    cat = lambda k: np.concatenate([r[k] for r in rows])
    tx = {k: cat(k) for k in ('chart', 'x', 'y', 'pos', 'inside')}
    keep = tx['inside']
    for k in tx: tx[k] = tx[k][keep]
    ch = tx['chart']
    tx['n'] = np.array([charts[i].get('n', [0, 0, 0]) for i in range(len(charts))])[ch]
    tx['t'] = np.array([charts[i].get('t', [0, 0, 0]) for i in range(len(charts))])[ch]
    tx['b'] = np.array([charts[i].get('b', [0, 0, 0]) for i in range(len(charts))])[ch]
    tx['tu'] = tx['t'] * np.array([charts[i].get('ts', 0) for i in range(len(charts))])[ch, None] * 0.5
    tx['tv'] = tx['b'] * np.array([charts[i].get('tr', 0) for i in range(len(charts))])[ch, None] * 0.5
    tx['mat'] = np.array([charts[i].get('mat', 0) for i in range(len(charts))])[ch]
    for k in ('sn', 'st', 'sb'):
        tx[k] = np.array([charts[i].get(k, [0, 0, 0]) for i in range(len(charts))])[ch]
    if parametric:
        tx = {k: np.concatenate([tx[k]] + [r[k] for r in parametric]) for k in tx}
    return tx


# ------------------------------------------------------------------ encoding helpers
def oct_encode(d):
    """Tangent-space unit vectors (z >= 0) -> rotated octahedral R8G8 (the shader's decode inverted)."""
    p = d / np.maximum(np.abs(d).sum(-1, keepdims=True), 1e-12)
    a = p[..., 0] + p[..., 1]; b = p[..., 0] - p[..., 1]
    rg = np.stack([(a + 1) * 0.5, (b + 1) * 0.5], -1)
    return np.clip(np.round(rg * 255), 0, 255) / 255.0


def oct_decode(rg):
    a = rg[..., 0] * 2 - 1; b = rg[..., 1] * 2 - 1
    x = (a + b) * 0.5; y = (a - b) * 0.5; z = 1 - np.abs(x) - np.abs(y)
    return norm(np.stack([x, y, z], -1))


def nearest_valid(valid, rects=None):
    """Index of the nearest valid texel of every texel. With rects (x, y, w, h of every chart's atlas rectangle) a texel of a
    chart only takes its value from a valid texel of its own rectangle: with the tight one-texel gutters of small charts the
    nearest valid texel of the global search can lie in the neighbouring chart."""
    from scipy import ndimage
    _, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)
    if rects is None or len(rects) == 0:
        return iy, ix
    H, W = valid.shape
    rid = np.full((H, W), -1, np.int32)
    for ci, (x, y, w, h) in enumerate(rects):
        rid[y:y + h, x:x + w] = ci
    bad = (rid != rid[iy, ix]) & (rid >= 0)
    for ci in np.unique(rid[bad]):
        x, y, w, h = rects[ci]
        m = rid[y:y + h, x:x + w] == ci
        v = valid[y:y + h, x:x + w] & m
        if not v.any():
            continue
        _, (ly, lx) = ndimage.distance_transform_edt(~v, return_indices=True)
        iy[y:y + h, x:x + w][m] = (ly + y)[m]; ix[y:y + h, x:x + w][m] = (lx + x)[m]
    return iy, ix


def dilate(img, valid, rects=None):
    iy, ix = nearest_valid(valid, rects)
    return img[iy, ix]


def preview(path, rgb):
    from PIL import Image
    x = np.clip(rgb, 0, None) * 2.0
    x = x / (1 + x)
    Image.fromarray((np.power(x, 1 / 2.2) * 255).astype(np.uint8)).save(path)


# ------------------------------------------------------------------ bake
def chart_filter(val, x, y, chart, W, H, r):
    """(2r+1)^2 box filter of per-texel values restricted to texels of the same chart (no bleeding across
    charts, walls or corners)."""
    img = np.zeros((H + 2 * r, W + 2 * r, val.shape[1])); cid = np.full((H + 2 * r, W + 2 * r), -1, np.int64)
    img[y + r, x + r] = val; cid[y + r, x + r] = chart
    acc = np.zeros_like(val); cnt = np.zeros(len(val))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            m = cid[y + r + dy, x + r + dx] == chart
            acc[m] += img[y[m] + r + dy, x[m] + r + dx]; cnt[m] += 1
    return acc / np.maximum(cnt, 1)[:, None]


def bake(src, lights_path, out, texel=None, nrays=100, bounces=None, quick=False, pattern=None, denoise=1):
    t_start = time.time(); timing = {}
    cfg = json.load(open(lights_path))
    texel = texel or cfg.get('texel', 8)
    bounces = bounces if bounces is not None else int(cfg.get('bounces', 2))
    w = read_world(os.path.join(src, 'world.bin'))
    w['bounds'] = room_bounds(w)                 # the room, not its sky box (the light grid is cut over these bounds)
    charts, front = build_charts(w, texel, authored=cfg.get('authored_charts', False))
    nv0 = len(w['verts'])
    sp = split_shared_vertices(w, charts)
    front = [(a, b, c, ch['surface']) for ch in charts for a, b, c in ch['tris']]
    print('lightmap charts own their vertices: %d vertices added (%d -> %d) on %d surfaces' % (sp['added'], nv0, len(w['verts']), sp['surfaces_split']))
    W, H = pack(charts)
    tx = chart_texels(charts, w, W, H)
    n = len(tx['x'])
    print('charts %d, atlas %d x %d, texels %d (texel %.1f units), triangles %d' % (len(charts), W, H, n, texel, len(front)))
    print('authored lightmap charts:', sum('uv_min' in c for c in charts))
    timing['charts'] = time.time() - t_start

    # scene: baked triangles (+ occluder boxes)
    pos = w['verts']['pos'].astype(np.float64)
    F = np.array([(a, b, c) for a, b, c, _ in front], np.int64)
    tri_v = [pos[F[:, 0]], pos[F[:, 1]], pos[F[:, 2]]]
    lm = w['verts']['lm'].astype(np.float64)
    tri_lm = [lm[F[:, 0]], lm[F[:, 1]], lm[F[:, 2]]]
    tri_mat = np.array([int(w['surfaces'][si]['mat']) for *_, si in front])
    tri_v, tri_lm, tri_mat, n_nonocc = drop_non_occluders(tri_v, tri_lm, tri_mat, w['materials'], cfg.get('non_occluding'))
    if n_nonocc:
        print('%d triangles of %d materials are baked but stop no light (decals, glass, fences)' % (n_nonocc, len(cfg.get('non_occluding') or [])))
    occ = cfg.get('occluders', [])
    occ_v = [[], [], []]; occ_e = []                 # occ_e: emitter index of every occluder triangle (-1: none)
    emitters = []                                    # radiance (r, g, b) of the emissive boxes (a prop declared emissive)
    for o in occ:                                   # boxes that only block light (decor): {min, max} axis aligned or {corners} (8 points, oriented)
        if 'corners' in o:
            c = np.array(o['corners'], float)
        else:
            mn, mx = np.array(o['min'], float), np.array(o['max'], float)
            c = np.array([[mn[0], mn[1], mn[2]], [mx[0], mn[1], mn[2]], [mx[0], mx[1], mn[2]], [mn[0], mx[1], mn[2]],
                          [mn[0], mn[1], mx[2]], [mx[0], mn[1], mx[2]], [mx[0], mx[1], mx[2]], [mn[0], mx[1], mx[2]]])
        quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        ei = -1
        if o.get('emissive') and max(o['emissive']) > 0:
            ei = len(emitters); emitters.append([float(x) for x in o['emissive']])
        for q in quads:
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                for k in range(3): occ_v[k].append(c[t[k]])
                occ_e.append(ei)
    shadow_tris = occluder_triangles(cfg)            # shadow casters that draw nothing (caulk_shadow): triangles, not boxes
    if shadow_tris is not None:
        for k in range(3):
            occ_v[k].extend(list(shadow_tris[k]))
        occ_e.extend([-1] * len(shadow_tris[0]))
        print('%d shadow caster triangles' % len(shadow_tris[0]))
    grid_world = [tri_v[k] for k in range(3)], [tri_lm[k] for k in range(3)], tri_mat      # the light grid sees the world only (below)
    if occ_v[0]:                                    # one concatenation, not one per triangle
        n_occ = len(occ_v[0])
        tri_v = [np.vstack([tri_v[k], np.array(occ_v[k])]) for k in range(3)]
        tri_lm = [np.vstack([tri_lm[k], np.full((n_occ, 2), -1.0)]) for k in range(3)]
        tri_mat = np.concatenate([tri_mat, np.full(n_occ, -1)])
    tri_emit = np.concatenate([np.full(len(tri_mat) - len(occ_e), -1), np.array(occ_e, int)]).astype(np.int64)
    scene = rt.Scene(*tri_v)
    S_args = scene.args()
    # the light grid lights models that stand in the gaps of the props (zombies, the gun): a prop's solid box must not darken it (Arcade quick
    # bake: mean c0 2.56 -> 1.79 with the boxes in its rays), so its rays see the walls, floors and render boxes only, as before the boxes
    grid_scene = rt.Scene(*grid_world[0]) if occ_v[0] else scene

    # material properties
    mats = w['materials']
    alb = np.array([cfg.get('albedo', {}).get(m, cfg.get('default_albedo', [0.5, 0.5, 0.5])) for m in mats], np.float32)
    emi = np.array([cfg.get('emissive', {}).get(m, [0, 0, 0]) for m in mats], np.float32)

    # lights
    L = []
    for l in cfg.get('lights', []):
        d = norm(np.array(l.get('dir', [0, 0, -1]), float))
        ci = math.cos(math.radians(l.get('inner', 30))); co = math.cos(math.radians(l.get('outer', 45)))
        L.append(list(l['origin']) + list(l['color']) + [l['intensity'], l['radius'], l.get('size', 4.0)] + list(d) +
                 [ci, co, 1.0 if l.get('type') == 'spot' else 0.0, 0.0])
    L = np.array(L, float).reshape(-1, 16)
    # a light with "direct": false is a runtime light whose bounce is baked (Studio `bake='bounce'`): the engine draws its direct term (highlights,
    # coloured pools), so its direct light feeds the gather below but is not stored (B, the direction image, the light grid's delta term)
    bounce_only = np.array([l.get('direct', True) is False for l in cfg.get('lights', [])], bool)
    Lb = L[bounce_only]
    L = L[~bounce_only]
    p, nn = np.ascontiguousarray(tx['pos']), np.ascontiguousarray(tx['n'])
    tu, tv = np.ascontiguousarray(tx['tu']), np.ascontiguousarray(tx['tv'])
    t0 = time.time()
    Edir, Wdir = rt.direct_light(p, nn, tu, tv, 1 if quick else 3, L, 1, *S_args)
    Ebounce = np.zeros_like(Edir)
    if len(Lb):
        Ebounce, _ = rt.direct_light(p, nn, tu, tv, 1 if quick else 3, np.ascontiguousarray(Lb), 1, *S_args)
    timing['direct'] = time.time() - t0
    print('direct light: %d lights (+%d runtime lights with baked bounce: direct not stored), %.1f s' % (len(L), len(Lb), timing['direct']))

    # indirect: one set of cosine rays per texel, reused by every bounce
    t0 = time.time()
    nr_ = 16 if quick else nrays
    tid = np.full((H, W), -1, np.int64)
    tid[tx['y'], tx['x']] = np.arange(n)
    tid = dilate(tid, tid >= 0)

    def hit_texels(tri, u, v, side):
        out = np.empty(tri.shape, np.int32)
        for r0 in range(0, len(tri), 8192):           # chunked: (texels, rays, 2) float arrays get large
            t, uu, vv, sd = tri[r0:r0 + 8192], u[r0:r0 + 8192], v[r0:r0 + 8192], side[r0:r0 + 8192]
            a, b, c = (tri_lm[k][np.maximum(t, 0)] for k in range(3))
            uvh = (1 - uu - vv)[..., None] * a + uu[..., None] * b + vv[..., None] * c
            xi = np.clip((uvh[..., 0] * W).astype(np.int64), 0, W - 1); yi = np.clip((uvh[..., 1] * H).astype(np.int64), 0, H - 1)
            h = tid[yi, xi]
            tm = tri_mat[np.maximum(t, 0)]; em = tri_emit[np.maximum(t, 0)]
            out[r0:r0 + 8192] = np.where(t < 0, -1, np.where((tm < 0) & (em >= 0) & (sd > 0), -3 - em,
                                                              np.where((sd < 0) | (tm < 0), -2, h)))
        return out

    sky = cfg.get('sky', [0, 0, 0])
    amb = cfg.get('ambient', {})
    fill = np.array(amb.get('color', [0, 0, 0]), float)
    # rays traced in texel chunks and reduced at once to hit texel ids (int32: n x rays x 4 bytes is what stays)
    idx = np.empty((n, nr_), np.int32) if bounces > 0 else None
    ao = np.empty(n)
    for c0 in range(0, n, 65536):
        c1 = min(n, c0 + 65536)
        htri, hu, hv, hdist, hside = rt.gather_rays(p[c0:c1], nn[c0:c1], tu[c0:c1], tv[c0:c1], nr_, 7 + c0, *S_args)
        if idx is not None:
            hits = hit_texels(htri, hu, hv, hside)    # -1 sky, -2 back face/occluder (black)
            np.subtract(n - 1, hits, out=hits, where=hits <= -3)
            np.copyto(hits, n, where=hits == -1)
            np.copyto(hits, n + 1, where=hits == -2)
            idx[c0:c1] = hits
            del hits
        ao[c0:c1] = (hdist > amb.get('ao_radius', 96)).mean(1)
        del htri, hu, hv, hdist, hside
    timing['gather_rays'] = time.time() - t0
    a_tex = alb[tx['mat']]; e_tex = emi[tx['mat']]
    Eind = np.zeros((n, 3), np.float32)
    Lout = np.empty((n + 2 + len(emitters), 3), np.float32)
    Lout[n] = sky
    Lout[n + 1] = 0
    Lout[n + 2:] = np.asarray(emitters, np.float32).reshape(-1, 3)
    surface_rad = Lout[:n]
    incident = np.add(Edir, Ebounce, dtype=np.float32)
    del Ebounce
    # The sun. Its own light on a surface is the engine's at run time (the primary light x the baked visibility S), so it is not stored as direct light. What the sunlit
    # surfaces throw back is baked light like any other bounce: without it a roofed room beside a sunlit yard gets the sky's light only (measured in the game, S7: the
    # floor under a roof at 0.2 of the sky value beside a floor lit 20 times stronger). "sun_bounce": false in the config leaves it out.
    S = np.zeros(n)
    if cfg.get('sun'):
        sd = norm(np.array(cfg['sun']['dir'], float))
        far = p + nn * 0.5 - sd[None] * 1e5
        cosn = np.dot(nn, -sd)
        S = rt.visible(p + nn * 0.5, far, *S_args).astype(float) * (cosn > 0)
        if cfg.get('sun_bounce', True) and cfg['sun'].get('color'):
            incident += (S * np.maximum(cosn, 0.0))[:, None] * np.asarray(cfg['sun']['color'], np.float32)
    for _ in range(bounces):
        np.add(incident, Eind, out=surface_rad)
        surface_rad *= a_tex
        surface_rad += e_tex
        Eind = rt.gather_radiance_mean(Lout, idx)
    del idx
    timing['indirect'] = time.time() - t0
    print('indirect: %d rays/texel, %d bounces, %.1f s; mean AO %.3f' % (nr_, bounces, timing['indirect'], ao.mean()))

    # light grid samples (lighting.txt): SH order 1 (constant + vertical) of the radiance around each cell centre
    t0 = time.time()
    # Reuse the radiance table: the grid sees ambient fill and runtime lights'
    # bounced energy as well as baked direct light.
    A = Eind + fill * ao[:, None]
    np.add(incident, A, out=surface_rad)
    surface_rad *= a_tex
    surface_rad += e_tex
    light_lines, grid = light_grid(cfg, w, Lout, n, grid_scene, grid_world[1], grid_world[2], tid, W, H, L, quick)
    del Lout, surface_rad, incident, a_tex, e_tex
    timing['light_grid'] = time.time() - t0

    # encode: B along the dominant direction of the direct light, A the rest
    dirw = Wdir.copy()
    weak = np.linalg.norm(dirw, axis=1) < 1e-9
    dirw[weak] = nn[weak]
    D = norm(dirw)
    Dt = np.stack([(D * tx['st']).sum(1), (D * tx['sb']).sum(1), (D * tx['sn']).sum(1)], 1)
    Dt[:, 2] = np.maximum(Dt[:, 2], 0.05)
    Dt = norm(Dt)
    rg = oct_encode(Dt)
    zq = np.maximum(oct_decode(rg)[:, 2], 0.05)
    B = Edir / zq[:, None]
    if denoise > 0:                                  # indirect light is low frequency: chart-local box filter
        A = chart_filter(A, tx['x'], tx['y'], tx['chart'], W, H, denoise)
    # calibration patches (controlled engine experiments): texels inside a box get chosen A, B and direction
    for pt in (pattern or []):
        lo, hi = np.array(pt['box'][:3], float), np.array(pt['box'][3:], float)
        sel = np.all((p >= lo) & (p <= hi), 1) & ((nn @ np.array(pt.get('normal', [0, 0, 1]), float)) > 0.99)
        dz = float(pt.get('Dz', 1.0)); dx = math.sqrt(max(0.0, 1 - dz * dz))
        drg = oct_encode(np.array([[dx * pt.get('Dsign', 1.0), 0.0, dz]]))[0]
        rg[sel] = drg; A[sel] = pt.get('A', [0, 0, 0]); B[sel] = pt.get('B', [0, 0, 0])
        Edir[sel] = 0; Eind[sel] = A[sel]
        print('pattern %s: %d texels A %s B %s Dz %.3f (encoded %.3f)' % (pt.get('name', ''), sel.sum(), pt.get('A'), pt.get('B'),
                                                                         dz, oct_decode(drg)[2]))
    for pt in (pattern or []):                       # calibration patches may also force the sun visibility
        if 'S' in pt:
            lo, hi = np.array(pt['box'][:3], float), np.array(pt['box'][3:], float)
            S[np.all((p >= lo) & (p <= hi), 1) & ((nn @ np.array(pt.get('normal', [0, 0, 1]), float)) > 0.99)] = pt['S']

    imgA = np.zeros((H, W, 3), np.float32); imgB = np.zeros((H, W, 3), np.float32)
    imgD = np.zeros((H, W, 2), np.float32); imgS = np.zeros((H, W), np.float32)
    valid = np.zeros((H, W), bool)
    y, x = tx['y'], tx['x']
    imgA[y, x] = A; imgB[y, x] = B; imgD[y, x] = rg; imgS[y, x] = S; valid[y, x] = True
    imgD[~valid] = oct_encode(np.array([0.0, 0.0, 1.0]))
    rects = [(c['x'], c['y'], c['w'], c['h']) for c in charts]
    iy, ix = nearest_valid(valid, rects)
    imgA, imgB, imgD, imgS = imgA[iy, ix], imgB[iy, ix], imgD[iy, ix], imgS[iy, ix]

    os.makedirs(out, exist_ok=True)
    # the baked source is the whole source: files and folders (modules/ holds the game-script modules the level
    # script starts; a copy without it builds a map whose level script fails to link: ShutdownGame at load, W2 build b)
    for f in os.listdir(src):
        fp = os.path.join(src, f)
        if os.path.abspath(src) == os.path.abspath(out) or f in ('lightmap', 'bake_tmp'):
            continue
        if os.path.isfile(fp):
            shutil.copyfile(fp, os.path.join(out, f))
        elif os.path.isdir(fp):
            shutil.copytree(fp, os.path.join(out, f), dirs_exist_ok=True)
    lmdir = os.path.join(out, 'lightmap'); os.makedirs(lmdir, exist_ok=True)
    work = os.path.join(out, 'bake_tmp')
    t0 = time.time()
    sec = np.concatenate([imgA, imgB], 0)
    sec_bc = iw7image.encode(sec, 'BC6H_UF16', work)
    iw7image.write_dds(os.path.join(lmdir, 'secondary.dds'), 95, W, 2 * H, sec_bc)
    iw7image.write_dds(os.path.join(lmdir, 'primary.dds'), 80, W, H, iw7image.encode(imgS[..., None], 'BC4_UNORM', work))
    iw7image.write_dds(os.path.join(lmdir, 'secondunorm.dds'), 49, W, H, iw7image.encode(imgD, 'R8G8_UNORM'))
    timing['encode'] = time.time() - t0
    dec = iw7image.decode(95, W, 2 * H, sec_bc, work)[..., :3]
    rel = np.abs(dec - sec)[np.concatenate([valid, valid])] / (np.abs(sec)[np.concatenate([valid, valid])] + 0.01)
    enc_err = {'bc6h_rel_err_mean': float(rel.mean()), 'bc6h_rel_err_p99': float(np.percentile(rel, 99)),
               'bc6h_rel_err_max': float(rel.max())}
    print('encode %.1f s: BC6H relative error mean %.4f p99 %.4f' % (timing['encode'], rel.mean(), np.percentile(rel, 99)))
    shutil.rmtree(work, ignore_errors=True)

    write_world(w, os.path.join(out, 'world.bin'))
    open(os.path.join(out, 'lighting.txt'), 'w', newline='\n').write('\n'.join(light_lines) + '\n')
    E_flat = imgA + imgB * oct_decode(imgD)[..., 2:3]
    preview(os.path.join(out, 'preview_E.png'), E_flat)
    preview(os.path.join(out, 'preview_A.png'), imgA)
    preview(os.path.join(out, 'preview_B.png'), imgB)
    np.savez_compressed(os.path.join(out, 'bake.npz'), A=imgA, B=imgB, D=imgD, S=imgS, valid=valid,
                        tx_pos=p, tx_n=nn, tx_x=x, tx_y=y, tx_mat=tx['mat'], tx_chart=tx['chart'], Edir=Edir, Eind=Eind, ao=ao,
                        grid=grid)
    rep = {'schema': 'iwzmap.lightbake/1', 'atlas': [W, H], 'texel': texel, 'texels': n, 'charts': len(charts),
           'triangles': len(front), 'authored_charts': sum('uv_min' in c for c in charts), 'occluder_boxes': len(occ), 'emissive_boxes': len(emitters), 'bounces_used': bounces, 'lights': len(L), 'bounce_only_lights': int(len(Lb)), 'rays_per_texel': nr_, 'bounces': bounces,
           'mean': {'A': imgA[valid].mean(0).tolist(), 'B': imgB[valid].mean(0).tolist(), 'E': E_flat[valid].mean(0).tolist(),
                    'ao': float(ao.mean())},
           'encode': enc_err, 'timing_s': {k: round(v, 2) for k, v in timing.items()}, 'total_s': round(time.time() - t_start, 1),
           'chart_list': [{'surface': c['surface'], 'material': mats[c['mat']], 'rect': [c['x'], c['y'], c['w'], c['h']],
                           'texels': [c['ns'], c['nr']], 'normal': [round(float(v), 3) for v in c['n']]} for c in charts]}
    json.dump(rep, open(os.path.join(out, 'bake.json'), 'w'), indent=1)
    print('bake done in %.1f s -> %s' % (time.time() - t_start, out))
    return rep


Y00 = 0.282095
Y1 = 0.488603


def light_grid(cfg, w, Lfinal, n, scene, tri_lm, tri_mat, tid, W, H, L, quick):
    """Order-1 SH (constant and vertical terms, the compiler's relight format) at cell centres of a regular grid
    over the world. Cells inside solid or outside the world (most rays hit back faces or escape) are skipped.
    Units: c0 = sqrt(4 pi) x the mean over normals of the irradiance (baker units); the indirect term (4 pi Y00 x radiance) and the direct term
    (pi Y00 x e) are the same convention (tests/test_lmbake_grid_units.py). Radiance includes the surfaces' albedo, so c0 x 0.886 is about albedo x pi x E."""
    cell = cfg.get('probe_cell', 128)
    mn = np.array(w['bounds'][:3]); mx = np.array(w['bounds'][3:])
    xs = np.arange(mn[0] + cell / 2, mx[0], cell); ys = np.arange(mn[1] + cell / 2, mx[1], cell)
    zs = np.arange(mn[2] + min(cell / 2, 48), mx[2], cell)
    P = np.array(np.meshgrid(xs, ys, zs, indexing='ij')).reshape(3, -1).T
    nrays = 64 if quick else 256
    dirs, tri, bu, bv, side = rt.sphere_rays(np.ascontiguousarray(P), nrays, 3, *scene.args())
    a, b, c = (tri_lm[k][np.maximum(tri, 0)] for k in range(3))
    uvh = (1 - bu - bv)[..., None] * a + bu[..., None] * b + bv[..., None] * c
    xi = np.clip((uvh[..., 0] * W).astype(np.int64), 0, W - 1); yi = np.clip((uvh[..., 1] * H).astype(np.int64), 0, H - 1)
    h = tid[yi, xi]
    occ_hit = (tri >= 0) & (tri_mat[np.maximum(tri, 0)] < 0)          # a prop's box (it absorbs, but a cell beside a shelf is still a room cell)
    bad = (side < 0) | (tri < 0) | occ_hit
    keep = ((tri < 0) | ((side < 0) & ~occ_hit)).mean(1) < 0.25
    idx = np.where(tri < 0, n, np.where(bad, n + 1, h))
    rad = Lfinal[idx]                                       # (cells, rays, 3)
    c0 = rad.mean(1) * 4 * math.pi * Y00
    c10 = (rad * dirs[None, :, 2:3]).mean(1) * 4 * math.pi * Y1
    # direct light (delta lights): c_lm += pi * E_peak * Y_lm(l)
    for l in L:
        d = l[:3][None] - P
        dist = np.linalg.norm(d, axis=1); ld = d / np.maximum(dist, 1e-6)[:, None]
        q = (dist / l[7]) ** 4; win = np.maximum(0, 1 - q) ** 2
        e = l[6] * (100.0 ** 2) / np.maximum(dist ** 2, 256.0) * win
        if l[14] > 0.5:
            cd = -(ld @ l[9:12]); t = np.clip((cd - l[13]) / max(l[12] - l[13], 1e-4), 0, 1); e *= t * t * (3 - 2 * t)
        vis = rt.visible(np.ascontiguousarray(P), np.ascontiguousarray(np.repeat(l[None, :3], len(P), 0)), *scene.args())
        e = e * vis * (dist < l[7])
        c0 += math.pi * e[:, None] * l[3:6][None] * Y00
        c10 += math.pi * e[:, None] * l[3:6][None] * Y1 * ld[:, 2:3]
    up = np.clip((c10.sum(1)) / np.maximum(c0.sum(1), 1e-6), -1, 1)
    lines = []
    if keep.any():
        g = c0[keep].mean(0)
        lines.append('ambient %.4f %.4f %.4f %.2f' % (g[0], g[1], g[2], float(np.clip(up[keep].mean(), -1, 1))))
    # cells grown by one cell first (probes in and behind the walls), then the exact cells (inside the rooms)
    for grow in (cell, 0):
        for k in np.nonzero(keep)[0]:
            x0, y0, z0 = P[k] - cell / 2 - grow
            x1, y1, z1 = P[k] + cell / 2 + grow
            lines.append('room %d %d %d %d %d %d %.4f %.4f %.4f %.2f' % (x0, y0, z0, x1, y1, z1, c0[k, 0], c0[k, 1], c0[k, 2], up[k]))
    print('light grid: %d of %d cells kept, mean c0 %s' % (keep.sum(), len(P), c0[keep].mean(0).round(3) if keep.any() else '-'))
    return lines, np.hstack([P, c0, up[:, None], keep[:, None]])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('lights'); ap.add_argument('out')
    ap.add_argument('--texel', type=float); ap.add_argument('--rays', type=int, default=100)
    ap.add_argument('--bounces', type=int, default=None, help='indirect bounces (default: lights.json "bounces", else 2)'); ap.add_argument('--quick', action='store_true')
    ap.add_argument('--denoise', type=int, default=1, help='chart-local box filter radius of the indirect term (0 = off)')
    ap.add_argument('--pattern', help='json list of calibration patches {box, normal, A, B, Dz, name}')
    a = ap.parse_args()
    bake(a.src, a.lights, a.out, a.texel, a.rays, a.bounces, a.quick, json.load(open(a.pattern)) if a.pattern else None,
         a.denoise)
