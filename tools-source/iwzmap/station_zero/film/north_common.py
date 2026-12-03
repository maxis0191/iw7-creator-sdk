r"""north_common: helpers the two north sections share (worker S-N, 1 Dec 2026): the model bounds, a render box, a solid with its clip, a stock model placed by footprint,
the stair's Studio call, the frequently used materials.

A `Kit` holds one module's soup (render-only triangles per material, flushed as mesh objects), its layer names and its id counters, so the Post and the Cordon do not
share state. Coordinates as the other sections: inches, x east, y north, z up, yaw 0 = +x, 90 = +y.
"""
import json
import math
import os
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402

def _load_parts():
    """Load stock bounds in the same precedence as the assembled Station Zero."""
    root = Path(HERE)
    parts = {}
    for name in ('parts_final.json', 'parts_fare.json', 'parts_north.json'):
        path = root / name
        if path.is_file():
            parts.update(json.loads(path.read_text(encoding='utf-8')))

    west = (root / name for name in ('parts_r9.json', 'parts_esc.json', 'parts_e3.json'))
    for path in (*west, *sorted(root.glob('parts_*.json'))):
        if path.is_file():
            for model, bounds in json.loads(path.read_text(encoding='utf-8')).items():
                parts.setdefault(model, bounds)

    # East bounds take precedence over the shared catalog; dressing catalogs only fill gaps.
    east = root / 'parts_east.json'
    if east.is_file():
        parts.update(json.loads(east.read_text(encoding='utf-8')))
    for name in ('shop_parts.json', 'plat_density_parts.json', 'barn_parts.json'):
        path = root / name
        if path.is_file():
            for model, bounds in json.loads(path.read_text(encoding='utf-8')).items():
                if isinstance(bounds, dict) and 'mins' in bounds:
                    parts.setdefault(model, bounds)
    return parts


PARTS = _load_parts()

MAT = {
    'tile': 'w/dt_tile_ceramic_white', 'tile_dmg': 'w/dt_tile_ceramic_white_dmg', 'dark': 'w/fac_tile_black_01', 'slab': 'w/plaster_wall_04_grey_dark_02',
    'brass': 'w/metal_chrome_trim_03', 'chrome': 'w/metal_chrome_trim_03', 'girder': 'w/metal_painted_02_dark', 'trim': 'w/frag_metal_trim_gray', 'black': 'w/metal_painted_01_black',
    'cream': 'w/metal_panel_painted_01_white', 'alu': 'w/metal_aluminum_brushed_clearcoat', 'glass': 'w/glass_clear_generic_01', 'wood': 'w/wood_antique_flat_trim_darkbrown_01',
    'wood2': 'w/wood_antique_panel_trim_01', 'red': 'w/plastic_wall_plain_red_01', 'steel': 'w/metal_painted_grey_03', 'steel2': 'w/metal_painted_04', 'rubber': 'w/rubber_trim_black',
    'plaster': 'w/plaster_wall_04_grey', 'beige': 'w/plaster_wall_04_beige', 'white': 'w/plaster_wall_04_white', 'blue_l': 'w/plaster_wall_04_blue_light', 'green_l': 'w/plaster_wall_04_green_light',
    'hazard': 'w/metal_painted_scratched_yellow', 'orange': 'w/ceramic_tile_01_orange', 'ceil': 'w/sz_arcade_ceiling', 'ceil_stain': 'w/sz_arcade_ceiling_stain', 'vent': 'w/metal_vent_02',
    'yellow': 'w/metal_painted_yellow_01', 'bluep': 'w/metal_painted_dark_blue', 'redp': 'w/metal_painted_red_01', 'concrete': 'w/concrete_wall_painted_01',
    'concrete_d': 'w/concrete_wall_12_lined_dirty', 'curb': 'w/concrete_curb_dry_01', 'brick': 'w/frag_brick_worn', 'asphalt': 'w/asphalt_flooring_01', 'asphalt2': 'w/asphalt_01',
    'paving': 'w/sidewalk_concrete_03_dark', 'cobble': 'w/cobblestone_round_01', 'corr': 'w/metal_corrugated_01', 'floor_in': 'w/concrete_tiles_01', 'lino': 'w/rubber_tile_bumper_car_floor',
    'tin': 'w/metal_trim_corrugated_01',
}


class Kit:
    def __init__(self, prefix, layers):
        self.prefix = prefix
        self.layers = layers
        self.soup = P.Soup()
        self.n = {}
        self.report = {}

    def nid(self, p):
        self.n[p] = self.n.get(p, 0) + 1
        return '%s_%d' % (p, self.n[p])

    def layer(self, m, name):
        m.use(self.prefix + '_' + name)

    # ---- render and clip
    def rbox(self, box, mat, c=None):
        x0, y0, z0, x1, y1, z1 = box
        t = min(x1 - x0, y1 - y0, z1 - z0)
        self.soup.add(mat, P.box(*box) if t < 2.4 else P.bevel_box(x0, y0, z0, x1, y1, z1, c=c or min(0.8, t / 3.0), top=c or min(0.8, t / 3.0)))

    def solid(self, m, box, mat, clip_h=None, id=None, layer=None, c=None):
        """a bevelled render solid with its own invisible collision box (a render mesh never carries collision)"""
        self.rbox(box, mat, c)
        B.clip(m, [box[0], box[1], box[2], box[3], box[4], clip_h or box[5]], layer=layer or self.prefix + '_joinery', id=id or self.nid(self.prefix + '_clip'))

    def clip(self, m, box, id=None, layer=None, blocks='all'):
        return B.clip(m, list(box), layer=layer or self.prefix + '_joinery', id=id or self.nid(self.prefix + '_clip'), blocks=blocks)

    def place(self, m, model, cx, cy, yaw=0.0, z=0.0, scale=1.0, clip=None, id=None, layer=None, angles=None):
        """a stock model with the middle of its footprint on (cx, cy); clip True = its footprint to 72 high (or a number: that high); an unknown model is reported and skipped"""
        p = PARTS.get(model)
        if p is None:
            self.report.setdefault('unknown_models', []).append(model)
            return None
        mins, maxs = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        pts = [(x * c - y * s, x * s + y * c) for x in (mins[0], maxs[0]) for y in (mins[1], maxs[1])]
        dx0, dx1, dy0, dy1 = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts), max(q[1] for q in pts)
        cl = None
        if clip:
            h = clip if isinstance(clip, (int, float)) and clip is not True else min(maxs[2], 72.0)
            cl = [round(dx0, 1), round(dy0, 1), 0.0, round(dx1, 1), round(dy1, 1), round(h, 1)]
        return B.prop(m, model, (round(cx - (dx0 + dx1) / 2.0, 2), round(cy - (dy0 + dy1) / 2.0, 2), round(z, 2)), yaw=yaw, scale=scale,
                      layer=layer or self.prefix + '_dress', id=id or self.nid(self.prefix + '_' + model[:14]), clip=cl, angles=angles)

    def flush(self, m, layer=None):
        return HB.put_soup(m, self.soup, self.prefix + '_trim', layer=layer or self.prefix + '_shell')


def prism_yz(x0, x1, pts):
    """a convex profile in (y, z) extruded from x0 to x1 (outward faces)"""
    A = [(x0, p[0], p[1]) for p in pts]
    Bq = [(x1, p[0], p[1]) for p in pts]
    tris = P.quad(*A) + P.quad(*Bq)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        tris += P.quad(A[i], A[j], Bq[j], Bq[i])
    return P._outward(tris, [sum(p[k] for p in A + Bq) / (2 * n) for k in range(3)])


def prism_xz(y0, y1, pts):
    """a convex profile in (x, z) extruded from y0 to y1 (outward faces)"""
    A = [(p[0], y0, p[1]) for p in pts]
    Bq = [(p[0], y1, p[1]) for p in pts]
    tris = P.quad(*A) + P.quad(*Bq)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        tris += P.quad(A[i], A[j], Bq[j], Bq[i])
    return P._outward(tris, [sum(p[k] for p in A + Bq) / (2 * n) for k in range(3)])


def rng(seed):
    import random
    return random.Random(seed)
