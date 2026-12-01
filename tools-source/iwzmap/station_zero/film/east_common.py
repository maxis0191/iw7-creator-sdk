r"""east_common: helpers of the two east sections, the Signal Cabin and the Converter Hall (worker S-E, 2 Dec 2026): the Neon copy, the stock parts with their bounds,
a bar grille, a prism along a plan segment, a lofted round body, the two modules' kits (north_common.Kit: soup, ids, placed stock models).

Coordinates as everywhere: inches, x east, y north, z up, yaw 0 = +x. The hall's and the cabin's inner faces (walls 16 thick):
    cabin   x 2416..2992 (west wall 2400..2416 is the platform's east end), y 1712..2384, shaft y 1712..1888, floor -160 (shaft floor -320), ceiling +32
    shared  wall x 2992..3008, y 1696..3200 (D12 at y 2216..2376, z -160..0)
    hall    x 3008..4184, y 2216..2984, floor -320, ceiling +32; the D16 vestibule x 3008..3184, y 2984..3184
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import north_common as NC  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402
from north_common import MAT, Kit as _Kit  # noqa: E402

_p = os.path.join(HERE, 'parts_east.json')
if os.path.isfile(_p):
    NC.PARTS.update(json.load(open(_p, encoding='utf-8')))
PARTS = NC.PARTS

MAT = dict(MAT)
MAT.update({'marble_b': 'w/fah_marble_floor_01_black', 'marble_w': 'w/fah_marble_floor_01', 'grate': 'w/metal_bare_catwalk_grate_02', 'catwalk': 'w/metal_trim_catwalk_sdf_01',
            'copper': 'w/t7_metal_copper_oxidized_roof_green_01', 'stair_steel': 'w/metal_painted_grey_03'})

ZD, ZC, ZT = -320.0, -160.0, 32.0           # platform / hall deck, cabin floor, the ceilings' underside


def copy(key, default):
    """the Neon copy of these sections (east_copy.json), else the canon placeholder"""
    try:
        d = json.load(open(os.path.join(HERE, 'east_copy.json'), encoding='utf-8'))
        v = d.get(key)
        return v if isinstance(v, str) and v else default
    except (OSError, ValueError):
        return default


def circle(n, r, cx=0.0, cy=0.0, phase=0.0):
    return [(cx + r * math.cos(phase + 2 * math.pi * i / n), cy + r * math.sin(phase + 2 * math.pi * i / n)) for i in range(n)]


def round_body(cx, cy, z0, profile, n=14):
    """a lofted body of revolution about the vertical axis at (cx, cy): profile [(z above z0, radius)] bottom to top"""
    return P.loft([(z0 + z, circle(n, r, cx, cy)) for z, r in profile])


def rod(a, b, r, n=6):
    """a thin round rod along the 3D segment a -> b as a prism of n sides (axis aligned or not: built from the plan strip when horizontal, a loft when vertical)"""
    (ax, ay, az), (bx, by, bz) = a, b
    if abs(az - bz) > 1e-6 and abs(ax - bx) < 1e-6 and abs(ay - by) < 1e-6:
        return P.loft([(az, circle(n, r, ax, ay)), (bz, circle(n, r, ax, ay))])
    prof = [(r * math.cos(2 * math.pi * i / n), az + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return P.strip((ax, ay), (bx, by), prof)


def grille(K, m, axis, fixed, a0, a1, z0, z1, gaps=(), pitch=6.0, id='grille', mat='steel2', clipped=True, layer=None):
    """a run of vertical bars with three rails along x (axis 'x', at y = fixed) or along y (axis 'y', at x = fixed); `gaps` left open; a thin collision box follows every closed span"""
    for s0, s1 in HB.spans(a0, a1, gaps):
        n = max(1, int((s1 - s0) / pitch))
        for i in range(n + 1):
            a = s0 + (s1 - s0) * i / n
            if axis == 'x':
                K.rbox([a - 0.8, fixed - 0.8, z0, a + 0.8, fixed + 0.8, z1], MAT[mat])
            else:
                K.rbox([fixed - 0.8, a - 0.8, z0, fixed + 0.8, a + 0.8, z1], MAT[mat])
        for zz in (z0, (z0 + z1) / 2.0, z1 - 3.0):
            if axis == 'x':
                K.rbox([s0 - 1.0, fixed - 1.4, zz, s1 + 1.0, fixed + 1.4, zz + 3.0], MAT[mat])
            else:
                K.rbox([fixed - 1.4, s0 - 1.0, zz, fixed + 1.4, s1 + 1.0, zz + 3.0], MAT[mat])
        if clipped:
            if axis == 'x':
                K.clip(m, [s0 - 1.0, fixed - 1.5, z0, s1 + 1.0, fixed + 1.5, z1], layer=layer)
            else:
                K.clip(m, [fixed - 1.5, s0 - 1.0, z0, fixed + 1.5, s1 + 1.0, z1], layer=layer)


def courses(K, runs, z_floor, ceil_z, dado=78.0):
    """skirting, a dado rail with a brass cap and a cream band, a cornice: render strips along the runs [(a, b)] ((x, y) pairs, the room on the left of a -> b)"""
    SK = [(0.2, z_floor), (2.0, z_floor), (2.0, z_floor + 8.5), (1.0, z_floor + 10.0), (0.2, z_floor + 10.0)]
    DADO = [(0.2, z_floor + 10.0), (1.8, z_floor + 10.0), (1.8, z_floor + dado), (1.2, z_floor + dado + 2.0), (0.2, z_floor + dado + 2.0)]
    BRASS = [(0.2, z_floor + dado + 2.0), (2.4, z_floor + dado + 2.0), (2.4, z_floor + dado + 6.0), (0.2, z_floor + dado + 6.0)]
    COR = [(0.2, ceil_z - 6.0), (2.0, ceil_z - 6.0), (2.0, ceil_z - 2.0), (4.0, ceil_z), (4.0, ceil_z + 6.0), (0.2, ceil_z + 6.0)]
    for a, b in runs:
        K.soup.add(MAT['dark'], P.strip(a, b, SK))
        K.soup.add(MAT['dark'], P.strip(a, b, DADO))
        K.soup.add(MAT['brass'], P.strip(a, b, BRASS))
        K.soup.add(MAT['tile'], P.strip(a, b, COR))



class Kit(_Kit):
    """north_common.Kit whose render boxes are plain 6-face boxes unless every side is 10 or more: the lightmap gives every face of a render mesh its own chart and the map's atlas (4096 x 4096) is nearly full
    (the first east bake: 62,294 added vertices on 363 surfaces, `atlas does not fit`); a bevelled 2 unit bar is 26 faces where a plain one is 6"""

    def rbox(self, box, mat, c=None):
        x0, y0, z0, x1, y1, z1 = box
        t = min(x1 - x0, y1 - y0, z1 - z0)
        self.soup.add(mat, P.box(*box) if t < 10.0 else P.bevel_box(x0, y0, z0, x1, y1, z1, c=c or min(0.8, t / 3.0), top=c or min(0.8, t / 3.0)))
