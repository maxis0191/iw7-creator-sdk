r"""west_common: helpers of the west section (worker S-W, 1 Dec 2026): Neon copy, lathe solids, a stratified wall face, a gauge, pipe runs.

The three modules (west_breach, west_parlour, west_vault) each own a north_common.Kit (soup of render-only triangles, ids, report). Coordinates in inches, x east, y north,
z up, yaw 0 = +x. Floors of the three: Breach ramp -384 to 0, Parlour -384, Vault -384.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402
import north_common as NC  # noqa: E402
from north_common import MAT as _MAT  # noqa: E402

for _f in ('parts_r9.json', 'parts_esc.json', 'parts_e3.json'):
    _p = os.path.join(HERE, _f)
    if os.path.isfile(_p):
        NC.PARTS.update({k: v for k, v in json.load(open(_p, encoding='utf-8')).items() if k not in NC.PARTS})

MAT = dict(_MAT)
MAT.update({'parquet': 'w/wood_tile_herringbone_glossy_01', 'walnut': 'w/wood_antique_flat_trim_darkbrown_01', 'walnut2': 'w/wood_antique_panel_trim_01', 'green': 'w/plaster_wall_04_green_light',
            'gbrick': 'w/dt_tile_ceramic_white', 'ironp': 'w/metal_painted_02_dark', 'bronze': 'w/metal_chrome_trim_03', 'rust': 'w/metal_corrugated_01', 'velvet': 'w/plastic_wall_plain_red_01',
            'planks': 'w/wood_antique_flat_trim_darkbrown_01', 'hazardy': 'w/metal_painted_scratched_yellow'})

_COPY = None


def copy_get(key, default):
    """the Neon copy (west_copy.json), else the canon placeholder"""
    global _COPY
    if _COPY is None:
        try:
            _COPY = json.load(open(os.path.join(HERE, 'west_copy.json'), encoding='utf-8'))
        except (OSError, ValueError):
            _COPY = {}
    v = _COPY.get(key)
    return v if isinstance(v, str) and v else default


def lathe(cx, cy, z0, profile, sides=16, axis='z'):
    """a solid of revolution: profile [(radius, h)] bottom to top. axis 'z': about the vertical line at (cx, cy), h up from z0. axis 'x' or 'y': h runs along that
    axis from (cx, cy), the axis at height z0. Convex profiles only."""
    rings = []
    for r, h in profile:
        pts = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            u, v = r * math.cos(a), r * math.sin(a)
            if axis == 'z':
                pts.append((cx + u, cy + v, z0 + h))
            elif axis == 'x':
                pts.append((cx + h, cy + u, z0 + v))
            else:
                pts.append((cx + u, cy + h, z0 + v))
        rings.append(pts)
    tris = []
    for k in range(len(rings) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            tris += [[rings[k][i], rings[k][j], rings[k + 1][j]], [rings[k][i], rings[k + 1][j], rings[k + 1][i]]]
    for ring in (rings[0], rings[-1]):
        c = [sum(p[q] for p in ring) / sides for q in range(3)]
        for i in range(sides):
            tris.append([c, ring[i], ring[(i + 1) % sides]])
    allp = [p for r in rings for p in r]
    return P._outward(tris, [sum(p[q] for p in allp) / len(allp) for q in range(3)])


def strata_face(soup, axis, plane, a0, a1, z0, z1, facing, bands):
    """a wall face split into horizontal bands [(zlo, zhi, material)] (absolute z); axis 'x' = the wall runs along x at y = plane"""
    for lo, hi, mat in bands:
        lo, hi = max(lo, z0), min(hi, z1)
        if hi - lo < 0.5:
            continue
        soup.add(mat, P.wall_face(axis, plane, a0, a1, lo, hi, facing))


def ring_flat(soup, cx, cy, z, r_in, r_out, h, mat, sides=28):
    """a flat ring (an inlay, a hoop) of height h"""
    tris = []
    for i in range(sides):
        a0, a1 = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides

        def p(r, a, zz):
            return (cx + r * math.cos(a), cy + r * math.sin(a), zz)
        lo = [p(r_in, a0, z), p(r_out, a0, z), p(r_out, a1, z), p(r_in, a1, z)]
        hi = [p(r_in, a0, z + h), p(r_out, a0, z + h), p(r_out, a1, z + h), p(r_in, a1, z + h)]
        tris += [[hi[0], hi[2], hi[1]], [hi[0], hi[3], hi[2]]]
        tris += [[lo[1], lo[2], hi[2]], [lo[1], hi[2], hi[1]]]              # outer wall
        tris += [[lo[3], lo[0], hi[0]], [lo[3], hi[0], hi[3]]]              # inner wall
    soup.add(mat, tris)


def gauge(K, m, x, y, z, face, r, title, unit, id):
    """a wall dial: brass bezel, white face, a needle, a title plate. face = 'x+', 'x-', 'y+', 'y-' (the way the dial looks); (x, y, z) the point on the wall"""
    ax, sg = face[0], (1.0 if face[1] == '+' else -1.0)
    ls = lambda prof: [(rr, sg * h) for rr, h in prof]
    K.soup.add(MAT['brass'], lathe(x, y, z, ls([(r, 0.0), (r, 3.0), (r * 0.9, 3.4)]), sides=20, axis=ax))
    K.soup.add(MAT['white'], lathe(x, y, z, ls([(r * 0.88, 3.5), (r * 0.88, 3.9)]), sides=20, axis=ax))
    if ax == 'x':
        a, b = sorted((x + sg * 3.9, x + sg * 4.6))
        K.rbox([a, y - 0.5, z - r * 0.1, b, y + 0.5, z + r * 0.75], MAT['black'], c=0.1)
        at, nrm = (x + sg * 4.2, y, z - r * 0.45), (sg, 0.0, 0.0)
    else:
        a, b = sorted((y + sg * 3.9, y + sg * 4.6))
        K.rbox([x - 0.5, a, z - r * 0.1, x + 0.5, b, z + r * 0.75], MAT['black'], c=0.1)
        at, nrm = (x, y + sg * 4.2, z - r * 0.45), (0.0, sg, 0.0)
    B.sign(m, text=title + chr(10) + unit, at=at, normal=nrm, size=(r * 1.3, r * 0.45), font='bahnschrift', color=[0.1, 0.1, 0.1], background=[0.95, 0.93, 0.85], layer=K.prefix + '_joinery', id=id)


def pipe_v(K, x, y, z0, z1, r, mat='brass', bands=True):
    K.soup.add(MAT[mat], lathe(x, y, z0, [(r, 0.0), (r, z1 - z0)], sides=12, axis='z'))
    if bands:
        for zz in (z0 + 6.0, (z0 + z1) / 2.0, z1 - 10.0):
            K.soup.add(MAT['bronze'], lathe(x, y, zz, [(r * 1.18, 0.0), (r * 1.18, 4.0)], sides=12, axis='z'))


def pipe_h(K, axis, a, b0, b1, z, r, mat='ironp', collars=True):
    """a horizontal pipe along `axis` ('x' or 'y') at the other plan coordinate `a`, from b0 to b1, centre height z"""
    sx = (lambda t: (t, a)) if axis == 'x' else (lambda t: (a, t))
    x0, y0 = sx(b0)
    K.soup.add(MAT[mat], lathe(x0, y0, z, [(r, 0.0), (r, b1 - b0)], sides=12, axis=axis))
    if collars:
        n = max(1, int((b1 - b0) / 96.0))
        for i in range(n + 1):
            xx, yy = sx(b0 + (b1 - b0) * i / n - (2.0 if i == n else 0.0))
            K.soup.add(MAT['bronze'], lathe(xx, yy, z, [(r * 1.15, 0.0), (r * 1.15, 4.0)], sides=12, axis=axis))


def obox(soup, mat, c, u, v, w, hu, hv, hw):
    """an oriented box: centre c, unit axes u, v, w (tuples), half extents hu, hv, hw"""
    def pt(a, b, d):
        return tuple(c[i] + u[i] * a * hu + v[i] * b * hv + w[i] * d * hw for i in range(3))
    q = {}
    for sa in (-1, 1):
        for sb in (-1, 1):
            for sd in (-1, 1):
                q[(sa, sb, sd)] = pt(sa, sb, sd)
    faces = [[(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)], [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)],
             [(-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)], [(-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)], [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]]
    tris = []
    for f in faces:
        a, b, cc, d = (q[k] for k in f)
        tris += [[a, b, cc], [a, cc, d]]
    soup.add(mat, P._outward(tris, c))
