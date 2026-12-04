"""The Capsule Post hero models (package CP2), built procedurally in headless Blender.

    blender -b --factory-startup -P post_models.py -- --art <art dir> --out <glb dir> [--renders <dir>] [--only name,name]

Writes one <name>.glb + <name>.materials.json (greyhound-materials layout, read by env-model t7_env_port.py) per model,
anchors.json (pivots, eye point, mount offsets for scripts) and stats.json (triangles per model, materials).
Units are inches, +X is forward (out of the wall), the origin of each model is documented in anchors.json.
Every winding is made by construction (no normal recalculation): sweeps run with the path direction e1 x e2.
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import bpy
from mathutils import Matrix, Vector

INCH = 0.0254
TAU = 2 * math.pi

# kind: metal (dark albedo + specular colour map), paint (albedo, dielectric), atlas (printed art), plain (a colour), glow, glass
MATS = {
    # stand-ins: the port bakes a plain colour, swap_stock.py then points them at STOCK materials (stock_materials.py)
    'iwz_post_iron': dict(kind='plain', tint=[0.05, 0.05, 0.05], rough=0.6, uv=64.0),
    'iwz_post_pipe': dict(kind='plain', tint=[0.12, 0.12, 0.12], rough=0.6, uv=64.0),         # the tubes' painted iron (CP4: its own stock swap, lighter than the hatches' iron)
    'iwz_post_inside': dict(kind='plain', tint=[0.06, 0.05, 0.045], rough=0.7, uv=64.0),
    'iwz_post_lever_metal': dict(kind='plain', tint=[0.3, 0.3, 0.3], rough=0.4, uv=64.0),
    'iwz_post_brass': dict(kind='metal', map='post_brass', uv=24.0),      # own, clean: stock brass reads black here
    'iwz_post_copper': dict(kind='metal', map='post_copper', uv=48.0),    # own, clean: stock copper reads black here
    'iwz_post_yellow': dict(kind='plain', tint=[0.7, 0.45, 0.02], rough=0.45, uv=64.0),
    'iwz_post_leather': dict(kind='plain', tint=[0.2, 0.02, 0.02], rough=0.92, uv=32.0),       # matte (CP4: no blown highlight in the rider's view)
    'iwz_post_lining': dict(kind='plain', tint=[0.07, 0.03, 0.012], rough=0.97, uv=64.0),       # matte copper-brown lining of the capsule (CP4)
    # our own graphics (kept clean): hazard chevrons, printed plates, gauge face, address plates
    'iwz_post_chevron': dict(kind='paint', map='post_chevron', uv=24.0),
    'iwz_post_text': dict(kind='paint', map='post_text', uv=0, atlas='text'),
    'iwz_post_addr': dict(kind='paint', map='post_addr', uv=0, atlas='addr'),
    'iwz_post_belt': dict(kind='plain', tint=[0.55, 0.16, 0.02], rough=0.8, uv=8.0),
    'iwz_post_needle': dict(kind='plain', tint=[0.012, 0.011, 0.01], rough=0.35),
    'iwz_post_needle_red': dict(kind='plain', tint=[0.5, 0.03, 0.02], rough=0.4),
    'iwz_post_lens_dark': dict(kind='plain', tint=[0.12, 0.05, 0.02], rough=0.12),
    'iwz_post_rubber': dict(kind='plain', tint=[0.02, 0.019, 0.018], rough=0.75),
    'iwz_post_sw_red': dict(kind='plain', tint=[0.35, 0.02, 0.02], rough=0.5, uv=32.0),
    'iwz_post_lamp_amber': dict(kind='glow', map='post_lamp_amber'),
    'iwz_post_lamp_green': dict(kind='glow', map='post_lamp_green'),
    'iwz_post_lamp_red': dict(kind='glow', map='post_lamp_red'),
    'iwz_post_zz_glass': dict(kind='glass', rough=0.05),
    # The Zero Kings' last can uses its own four materials.
    'iwz_post_can_cyan': dict(kind='paint', map='post_can_cyan', emissive=True),
    'iwz_post_can_tin': dict(kind='metal', map='post_can_tin', uv=2.0),
    'iwz_post_can_cap': dict(kind='plain', tint=[0.021, 0.023, 0.026], rough=0.85, uv=8.0),
    'iwz_post_can_nozzle': dict(kind='plain', tint=[0.95, 0.97, 0.99], rough=0.63),
}
from stock_materials import CANDIDATES  # noqa: E402
for _role, _names in CANDIDATES.items():            # one stand-in per swatch (swatch_doc.py)
    for _k in range(len(_names)):
        MATS['iwz_post_sw_%s%d' % (_role, _k)] = dict(kind='glass' if _role == 'glass' else 'plain', tint=[0.3, 0.3, 0.3], rough=0.4, uv=64.0)


class Builder:
    def __init__(self, atlas):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.verify()
        self.names = []
        self.mapped = set()
        self.atlas = atlas

    def mi(self, name):
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)

    def rect(self, key):
        grp, k = key.split('.')
        return self.atlas[grp][k]

    def _face(self, verts, mat, smooth=False):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self.mi(mat)
        f.smooth = smooth
        return f

    # ---- primitives -------------------------------------------------------------------------------------------
    def box(self, mat, x0, x1, y0, y1, z0, z1, bevel=0.0):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        for v in r['verts']:
            v.co.x = (x0 if v.co.x < 0 else x1) * INCH
            v.co.y = (y0 if v.co.y < 0 else y1) * INCH
            v.co.z = (z0 if v.co.z < 0 else z1) * INCH
        faces = list({f for v in r['verts'] for f in v.link_faces})
        for f in faces:
            f.material_index = self.mi(mat)
            f.smooth = False
        if bevel:
            bmesh.ops.bevel(self.bm, geom=list({e for f in faces for e in f.edges}), offset=bevel * INCH, segments=1,
                            affect='EDGES', material=self.mi(mat))
        return faces

    def quad(self, mat, corners, rect=None, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        """Corners counter-clockwise seen from the front: bottom-left, bottom-right, top-right, top-left (inches)."""
        vs = [self.bm.verts.new(tuple(c * INCH for c in p)) for p in corners]
        f = self._face(vs, mat)
        if f is not None and rect:
            u0, v0, u1, v1 = self.rect(rect)
            for loop, (a, b) in zip(f.loops, uvs):
                loop[self.uv].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)
            self.mapped.add(f)
        return f

    def front(self, mat, rect, x, y0, y1, z0, z1):
        """A printed face looking +X, y0 the viewer's left (the viewer stands at +X looking toward -X)."""
        return self.quad(mat, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], rect)

    def sweep(self, mat, stations, seg=24, a0=0.0, a1=TAU, smooth=True, uvd=None, edge_mat=None, flip=False):
        """Surface along a path. Each station: (centre, e1, e2, radius, s). A ring point is centre + r (cos t e1 + sin t e2),
        t from a0 to a1. Walking the stations in the order given, with the path direction e1 x e2, the faces look
        outward; walk them backwards for a surface that looks inward. A radius of 0 is a pole.
        uvd: world size of one texture tile for the cylindrical mapping; flat steps (same s) are left to the box mapping."""
        full = abs((a1 - a0) - TAU) < 1e-6
        nseg = seg if full else seg
        nver = seg if full else seg + 1
        rings = []
        for (c, e1, e2, r, s) in stations:
            if r < 1e-6:
                rings.append(None)
                continue
            rings.append([self.bm.verts.new(((Vector(c) + r * (math.cos(a0 + (a1 - a0) * k / seg) * Vector(e1) +
                                                                   math.sin(a0 + (a1 - a0) * k / seg) * Vector(e2))) * INCH)[:])
                          for k in range(nver)])
        poles = {}
        for i, (c, e1, e2, r, s) in enumerate(stations):
            if r < 1e-6:
                poles[i] = self.bm.verts.new(tuple(Vector(c) * INCH))
        mi = self.mi(mat)
        for i in range(len(stations) - 1):
            ra, rb = rings[i], rings[i + 1]
            ca, cb = stations[i], stations[i + 1]
            if ra is None and rb is None:
                continue
            lateral = abs(ca[4] - cb[4]) > 1e-6
            for k in range(seg):
                k1 = (k + 1) % nver if full else k + 1
                if ra is None:
                    vs = [poles[i], rb[k1], rb[k]]
                elif rb is None:
                    vs = [ra[k], ra[k1], poles[i + 1]]
                else:
                    vs = [ra[k], ra[k1], rb[k1], rb[k]]
                if flip:
                    vs = vs[::-1]
                f = self._face(vs, mat, smooth)
                if f is None:
                    continue
                if uvd and lateral:
                    r_mid = max(ca[3], cb[3])
                    ua, ub = (a0 + (a1 - a0) * k / seg) * r_mid / uvd, (a0 + (a1 - a0) * (k + 1) / seg) * r_mid / uvd
                    va, vb = ca[4] / uvd, cb[4] / uvd
                    pts = {}
                    if ra is None:
                        pts = {poles[i]: ((ua + ub) / 2, va), rb[k]: (ua, vb), rb[k1]: (ub, vb)}
                    elif rb is None:
                        pts = {ra[k]: (ua, va), ra[k1]: (ub, va), poles[i + 1]: ((ua + ub) / 2, vb)}
                    else:
                        pts = {ra[k]: (ua, va), ra[k1]: (ub, va), rb[k1]: (ub, vb), rb[k]: (ua, vb)}
                    for loop in f.loops:
                        loop[self.uv].uv = pts[loop.vert]
                    self.mapped.add(f)
        if not full and edge_mat is not None:
            pass
        return rings

    def shell_edges(self, mat, rings_out, rings_in, ends=(True, True)):
        """Close the cut edges of two part-circle sweeps (outer, inner) with strips, so the wall has a thickness."""
        for side in (0, 1):
            if not ends[side]:
                continue
            idx = 0 if side == 0 else -1
            for i in range(len(rings_out) - 1):
                if rings_out[i] is None or rings_out[i + 1] is None or rings_in[i] is None or rings_in[i + 1] is None:
                    continue
                a, b = rings_out[i][idx], rings_out[i + 1][idx]
                c, d = rings_in[i + 1][idx], rings_in[i][idx]
                vs = [a, b, c, d] if side == 0 else [d, c, b, a]
                self._face(vs, mat)

    def disc_x(self, mat, x, cy, cz, r, seg, rect=None, facing=1, domeh=0.0):
        """Flat (or shallow dome of height domeh) disc looking +X (facing 1) or -X, planar atlas mapping from the rect."""
        cv = self.bm.verts.new(((x + domeh) * INCH, cy * INCH, cz * INCH))
        ring = []
        for k in range(seg):
            t = TAU * k / seg
            ring.append(self.bm.verts.new((x * INCH, (cy + r * math.cos(t)) * INCH, (cz + r * math.sin(t)) * INCH)))
        for k in range(seg):
            a, b = ring[k], ring[(k + 1) % seg]
            f = self._face([cv, a, b] if facing > 0 else [cv, b, a], mat, smooth=domeh > 0)
            if f is None or not rect:
                continue
            u0, v0, u1, v1 = self.rect(rect)
            for loop in f.loops:
                p = loop.vert.co / INCH
                u = (p.y - cy + r) / (2 * r)
                if facing < 0:
                    u = 1 - u
                loop[self.uv].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * (p.z - cz + r) / (2 * r))
            self.mapped.add(f)

    def xform(self, faces_or_n0, m):
        pass

    def mark(self):
        return len(self.bm.verts)

    def rivet(self, mat, p, n, r=0.9, seg=6):
        """A domed rivet / bolt head at p pointing along n (inches): a 3-ring dome, about 2 x seg triangles."""
        n = Vector(n).normalized()
        e1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
        e2 = n.cross(e1)                              # e1 x e2 = n: the sweep runs along n, faces look outward
        h = r * 0.7
        st = [(Vector(p), e1, e2, r, 0.0), (Vector(p) + n * (h * 0.55), e1, e2, r * 0.92, 1.0),
              (Vector(p) + n * (h * 0.9), e1, e2, r * 0.55, 2.0), (Vector(p) + n * h, e1, e2, 0.0, 3.0)]
        self.sweep(mat, st, seg=seg, smooth=True)

    def hexbolt(self, mat, p, n, r=1.5, h=1.0):
        n = Vector(n).normalized()
        e1 = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
        e2 = n.cross(e1)
        st = [(Vector(p), e1, e2, r, 0.0), (Vector(p) + n * h, e1, e2, r, h), (Vector(p) + n * h, e1, e2, 0.0, h)]
        self.sweep(mat, st, seg=6, smooth=False)

    def finish(self, name):
        bm = self.bm
        bm.normal_update()
        for f in bm.faces:
            if f in self.mapped:
                continue
            d = MATS[self.names[f.material_index]].get('uv') or 24.0
            nx, ny, nz = (abs(v) for v in f.normal)
            for loop in f.loops:
                co = loop.vert.co / INCH
                u, v = ((co.y, co.z) if nx >= max(ny, nz) else (co.x, co.z) if ny >= nz else (co.x, co.y))
                loop[self.uv].uv = (u / d, v / d)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for n in self.names:
            me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        return ob


# ---------------------------------------------------------------- frames along the model axes
def fx(x, y=0.0, z=0.0, r=0.0, s=None):
    """Station on an axis along +X through (y, z): ring in the (Y, Z) plane."""
    return (Vector((x, y, z)), Vector((0, 1, 0)), Vector((0, 0, 1)), r, x if s is None else s)


def fz(z, x=0.0, y=0.0, r=0.0, s=None):
    """Station on an axis along +Z through (x, y): ring in the (X, Y) plane (e1 x e2 = +Z)."""
    return (Vector((x, y, z)), Vector((1, 0, 0)), Vector((0, 1, 0)), r, z if s is None else s)


def rev_x(b, mat, prof, y=0.0, z=0.0, seg=24, uvd=None, smooth=True, a0=0.0, a1=TAU):
    """Surface of revolution about +X through (y, z); prof = [(x, r)] walked as the outer surface from low x to high x."""
    return b.sweep(mat, [fx(x, y, z, r) for x, r in prof], seg, a0, a1, smooth, uvd)


def rev_z(b, mat, prof, x=0.0, y=0.0, seg=24, uvd=None, smooth=True):
    return b.sweep(mat, [fz(z, x, y, r) for z, r in prof], seg, 0, TAU, smooth, uvd)


def rect_ring(b, mat, x, w, h, cy, cz, r, seg=32, uvd=48.0):
    """A flat plate looking +X at x: rectangle (w x h, centre cy, cz) with a round hole of radius r."""
    inner, outer = [], []
    for k in range(seg):
        t = TAU * k / seg
        c, s = math.cos(t), math.sin(t)
        sc = min((w / 2) / abs(c) if abs(c) > 1e-9 else 1e9, (h / 2) / abs(s) if abs(s) > 1e-9 else 1e9)
        inner.append(b.bm.verts.new((x * INCH, (cy + r * c) * INCH, (cz + r * s) * INCH)))
        outer.append(b.bm.verts.new((x * INCH, (cy + sc * c) * INCH, (cz + sc * s) * INCH)))
    for k in range(seg):
        k1 = (k + 1) % seg
        b._face([inner[k], outer[k], outer[k1], inner[k1]], mat)


def plate_front(b, mat, x, y0, y1, z0, z1, hy, hz, r, seg=40):
    """The plate's front face looking +X at x, a rectangle y0..y1 x z0..z1 with a round hole (centre hy, hz, radius r), and the
    four edge faces down to x 0."""
    rect_ring(b, mat, x, y1 - y0, z1 - z0, (y0 + y1) / 2, (z0 + z1) / 2, r, seg)
    # rect_ring centres the hole on the rectangle: shift it by moving the hole centre: done by building with the hole at the
    # rectangle centre; the mouth is at (hy, hz) so the plate centre must be (hy, hz) -- see hatch_body (plate is centred on the mouth)
    for (p0, p1) in (((y0, z0), (y1, z0)), ((y1, z0), (y1, z1)), ((y1, z1), (y0, z1)), ((y0, z1), (y0, z0))):
        v = [b.bm.verts.new((xx * INCH, p[0] * INCH, p[1] * INCH)) for xx, p in ((0.0, p0), (0.0, p1), (x, p1), (x, p0))]
        b._face(v, mat)


# ---------------------------------------------------------------- 1. hatch body
def hatch_body(b, own=0):
    """own: the hatch's index in the ring (PLAZA, EXCHANGE, BARN, PARLOUR); its dial shows the three OTHER addresses, nearest first on BLOW"""
    MZ = 52.0                              # mouth centre height
    # cast-iron wall plate 72 x 102 with a 20 radius opening, raised bead round the edge, bolts at the corners
    PY0, PY1, PZ0, PZ1 = -36.0, 36.0, 0.0, 104.0
    plate_front(b, 'iwz_post_iron', 3.0, PY0, PY1, PZ0, PZ1, 0.0, MZ, 20.0)
    b.box('iwz_post_iron', 3.0, 5.2, PY0 + 1, PY1 - 1, PZ0 + 1, PZ0 + 4.2, bevel=0.4)           # bead, bottom
    b.box('iwz_post_iron', 3.0, 5.2, PY0 + 1, PY1 - 1, PZ1 - 4.2, PZ1 - 1, bevel=0.4)            # top
    b.box('iwz_post_iron', 3.0, 5.2, PY0 + 1, PY0 + 4.2, PZ0 + 4.2, PZ1 - 4.2, bevel=0.4)        # left
    b.box('iwz_post_iron', 3.0, 5.2, PY1 - 4.2, PY1 - 1, PZ0 + 4.2, PZ1 - 4.2, bevel=0.4)        # right
    # bore: iron lining to a dark cap behind (15 deep); the rider's tube joins here. Walked toward -X: faces look into the bore
    b.sweep('iwz_post_inside', [fx(3.0, 0, MZ, 20.0), fx(-12.0, 0, MZ, 20.0), fx(-12.0, 0, MZ, 0.0)], 32, uvd=32.0)
    # round brass rim 20..26 with a rolled profile, rivets, hinge knuckles
    rim = [(3.0, 20.0), (3.0, 26.5), (5.5, 27.2), (8.0, 26.0), (9.0, 24.0), (9.0, 22.0), (7.0, 20.4), (4.0, 19.6), (3.0, 20.0)]
    b.sweep('iwz_post_brass', [fx(x, 0, MZ, r) for x, r in rim], 40, uvd=24.0)
    # close the rim ring (last station back to the first) is implicit: the profile ends on the bore, which is solid there
    for k in range(18):
        t = TAU * (k + 0.5) / 18
        b.rivet('iwz_post_brass', (9.0 + 0.0, 23.0 * math.cos(t), MZ + 23.0 * math.sin(t)), (1, 0, 0), 0.85, 6)
    # the plate front, with the hole: ring face at x = 5.2? the plate is 3 thick, so its face is x = 3 (hole cut by the bore)
    # gauge housing: iron boss, brass bezel, cream enamel face (printed scale), glass; 19 across at y -14, z 91
    GY, GZ = -14.0, 91.0
    rev_x(b, 'iwz_post_iron', [(3.0, 10.5), (3.0, 10.5), (7.0, 10.5), (8.0, 9.8), (8.0, 0.0)], GY, GZ, 28, 48.0)
    rev_x(b, 'iwz_post_brass', [(6.5, 10.6), (9.6, 10.6), (10.8, 9.6), (10.8, 8.1), (9.2, 8.1)], GY, GZ, 28, 24.0)
    b.disc_x('iwz_post_text', 9.1, GY, GZ, 8.1, 28, 'text.gauge')
    b.disc_x('iwz_post_zz_glass', 10.3, GY, GZ, 8.0, 28, None, 1, 0.7)
    # lamp housing at y 18, z 91: boss, brass collar, dark lens socket (the lens models sit in it), engraved plate under it
    LY, LZ = 18.0, 91.0
    rev_x(b, 'iwz_post_iron', [(3.0, 8.0), (7.0, 8.0), (8.0, 7.2), (8.0, 0.0)], LY, LZ, 24, 48.0)
    rev_x(b, 'iwz_post_brass', [(6.5, 8.1), (9.0, 8.1), (10.2, 7.2), (10.2, 5.6), (8.0, 5.6)], LY, LZ, 24, 24.0)
    b.disc_x('iwz_post_lens_dark', 7.6, LY, LZ, 5.6, 20, None, 1, 0.4)
    b.box('iwz_post_brass', 3.0, 4.2, LY + 0.5, LY + 17.5, 75.5, 81.5, bevel=0.2)
    b.front('iwz_post_text', 'text.lamp', 4.25, LY + 1.0, LY + 17.0, 76.0, 81.0)
    # pipe from the rim to the gauge
    b.sweep('iwz_post_brass', [fz(74.5, 6.0, GY, 0.9), fz(81.0, 6.0, GY, 0.9)], 8, uvd=24.0)
    # address dial: a cast boss on the wall right of the plate (y 52), brass ring, three name plates, lamp dots
    DY, DZ = 52.0, 62.0
    rev_x(b, 'iwz_post_iron', [(0.0, 16.0), (3.0, 16.0), (4.2, 15.0), (4.2, 0.0)], DY, DZ, 32, 48.0)
    b.box('iwz_post_iron', 0.0, 3.4, PY1 - 1.0, DY - 12, MZ - 5, MZ + 5, bevel=0.4)             # arm from the main plate
    b.box('iwz_post_iron', 0.0, 3.4, DY - 11, DY + 11, 22.0, 56.0, bevel=0.5)                    # plate behind the name plates
    rev_x(b, 'iwz_post_brass', [(4.0, 11.5), (6.2, 11.5), (7.2, 10.6), (7.2, 7.8), (5.0, 7.0)], DY, DZ, 36, 24.0)
    rev_x(b, 'iwz_post_brass', [(4.2, 3.0), (7.8, 3.0), (7.8, 2.4)], DY, DZ, 16, 24.0)             # hub stub for the pointer
    for k in range(3):
        zc = 48.0 - 9.0 * k
        b.box('iwz_post_brass', 3.4, 4.6, DY - 9.5, DY + 5.5, zc - 3.4, zc + 3.4, bevel=0.25)          # brass slot frame
        b.front('iwz_post_addr', 'addr.addr%d' % ((own + 1 + k) % 4), 4.7, DY - 9.0, DY + 5.0, zc - 2.7, zc + 2.7)      # enamel name plate (CP4: the other three addresses of the ring)
        for d in range(k + 1):                                                                         # distance lamps: 1, 2, 3
            b.sweep('iwz_post_brass', [fx(4.0, DY + 8.0 + d * 0.0 - 0.0, zc + (d - k / 2.0) * 2.3, 0.95), fx(4.9, DY + 8.0, zc + (d - k / 2.0) * 2.3, 0.95),
                                       fx(4.9, DY + 8.0, zc + (d - k / 2.0) * 2.3, 0.0)], 8, uvd=24.0)
    for sgn in (-1, 1):
        for dz in (28.0, 54.0):
            b.hexbolt('iwz_post_iron', (3.4, DY + sgn * 8.0, dz), (1, 0, 0), 1.3, 1.0)
    # Lodestar 1984 retrofit: yellow steel frame (5 wide, 8 deep) with chevron bars, coin slot, stencil, tag
    FY, FZ0, FZ1 = 41.0, -1.0, 107.0
    b.box('iwz_post_yellow', 0, 8.0, -FY, -FY + 5, FZ0, FZ1, bevel=0.6)
    b.box('iwz_post_yellow', 0, 8.0, FY - 5, FY, FZ0, FZ1, bevel=0.6)
    b.box('iwz_post_yellow', 0, 8.0, -FY + 5, FY - 5, FZ0, FZ0 + 5, bevel=0.6)
    b.box('iwz_post_yellow', 0, 8.0, -FY + 5, FY - 5, FZ1 - 5, FZ1, bevel=0.6)
    for (y0, y1, z0, z1) in ((-FY + 5, FY - 5, FZ0 + 0.3, FZ0 + 4.7), (-FY + 5, FY - 5, FZ1 - 4.7, FZ1 - 0.3)):
        b.quad('iwz_post_chevron', [(8.05, y0, z0), (8.05, y1, z0), (8.05, y1, z1), (8.05, y0, z1)])
    for z in (FZ0 + 2.5, FZ1 - 2.5):
        for y in (-FY + 2.5, FY - 2.5):
            b.hexbolt('iwz_post_iron', (8.0, y, z), (1, 0, 0), 1.5, 1.0)
    for z in (30.0, 52.0, 74.0, 96.0):
        for y in (-FY + 2.5, FY - 2.5):
            b.hexbolt('iwz_post_iron', (8.0, y, z), (1, 0, 0), 1.2, 0.8)
    # coin slot plate (black enamel, gilt POSTAGE) on a yellow bracket
    b.box('iwz_post_yellow', 3.0, 6.0, 3.0, 25.0, 13.5, 26.0, bevel=0.5)
    b.front('iwz_post_text', 'text.postage', 6.05, 4.5, 23.5, 15.0, 24.5)
    # stencilled plate: INSPECTION CAPSULE - ONE PERSON - KEEP ARMS IN
    b.box('iwz_post_yellow', 3.0, 4.6, -34.0, 34.0, 5.0, 13.0, bevel=0.3)
    b.front('iwz_post_text', 'text.inspection', 4.65, -33.5, 33.5, 5.4, 12.6)
    # Lodestar asset tag
    b.box('iwz_post_yellow', 3.0, 4.0, -34.0, -20.0, 15.0, 20.0, bevel=0.2)
    b.front('iwz_post_text', 'text.tag', 4.05, -33.5, -20.5, 15.5, 19.5)
    # plate bolts
    for y in (-31.0, 31.0):
        for z in (8.0, 98.0):
            b.hexbolt('iwz_post_iron', (3.0, y, z), (1, 0, 0), 1.6, 1.2)
    # brass hinge knuckles on the left of the mouth (the door's hinge axis is y -24) and the latch lug on the right
    for dz in (-10.0, 10.0):
        rev_z_prof = [(MZ + dz - 3.5, 1.7), (MZ + dz + 3.5, 1.7)]
        b.sweep('iwz_post_brass', [fz(MZ + dz - 3.5, 8.8, -24.0, 1.8), fz(MZ + dz + 3.5, 8.8, -24.0, 1.8), fz(MZ + dz + 3.5, 8.8, -24.0, 0.0)], 12, uvd=24.0)
        b.box('iwz_post_brass', 5.0, 9.0, -27.0, -23.0, MZ + dz - 3.0, MZ + dz + 3.0, bevel=0.3)
    b.box('iwz_post_brass', 6.0, 11.0, 23.0, 27.5, MZ - 3.0, MZ + 3.0, bevel=0.4)


# ---------------------------------------------------------------- 2. door, 3. needle and pointer
def hatch_door(b):
    """Origin on the hinge axis (a vertical line), the door ring runs from y 0 to y 48 at the mouth height (z 0 = mouth centre),
    closed it faces +X. It turns about Z (a script rotates it). Brass frame 20.5..25.5, stock glass, rivets, hinge, handle."""
    cy = 24.0
    frame = [(0.0, 20.2), (0.0, 25.8), (2.2, 26.4), (4.4, 25.2), (5.2, 23.0), (5.2, 21.2), (3.6, 20.2), (0.0, 20.2)]
    b.sweep('iwz_post_brass', [fx(x, cy, 0.0, r) for x, r in frame], 40, uvd=24.0)
    # iron backing ring (the gasket seat) and a rubber gasket
    b.sweep('iwz_post_iron', [fx(-1.4, cy, 0.0, 19.0), fx(-1.4, cy, 0.0, 26.0), fx(0.0, cy, 0.0, 26.0), fx(0.0, cy, 0.0, 19.0)], 40, uvd=48.0)
    b.sweep('iwz_post_rubber', [fx(-1.4, cy, 0.0, 19.0), fx(-2.0, cy, 0.0, 19.0), fx(-2.0, cy, 0.0, 23.0), fx(-1.4, cy, 0.0, 23.0)], 40)
    b.disc_x('iwz_post_zz_glass', 1.2, cy, 0.0, 20.4, 40, None, 1, 0.9)                 # the glass, slightly domed
    for k in range(18):
        t = TAU * (k + 0.5) / 18
        b.rivet('iwz_post_brass', (5.0, cy + 22.1 * math.cos(t), 22.1 * math.sin(t)), (1, 0, 0), 0.8, 6)
    # hinge: two barrels on the axis, arms to the ring
    for dz in (-10.0, 10.0):
        b.sweep('iwz_post_brass', [fz(dz - 3.0, 0.0, 0.0, 1.8), fz(dz + 3.0, 0.0, 0.0, 1.8), fz(dz + 3.0, 0.0, 0.0, 0.0)], 12, uvd=24.0)
        b.box('iwz_post_brass', -1.2, 3.0, 0.0, 3.0, dz - 2.6, dz + 2.6, bevel=0.3)
    # handle: a brass bar with a knob on the free edge
    b.box('iwz_post_brass', 3.0, 5.0, 2 * cy + 2.2, 2 * cy + 5.0, -2.5, 2.5, bevel=0.3)
    b.sweep('iwz_post_brass', [fx(5.0, 2 * cy + 3.6, 0.0, 1.0), fx(9.0, 2 * cy + 3.6, 0.0, 1.0), fx(9.4, 2 * cy + 3.6, 0.0, 2.0),
                               fx(11.0, 2 * cy + 3.6, 0.0, 2.0), fx(11.8, 2 * cy + 3.6, 0.0, 1.2), fx(11.8, 2 * cy + 3.6, 0.0, 0.0)], 12, uvd=24.0)


def needle(b):
    """Pivot at the origin, axis +X (the gauge face looks +X); at rest it points +Z. 7.2 long, tail 2."""
    pts = [(-0.55, -2.0), (0.55, -2.0), (0.35, 0.0), (0.12, 7.2), (-0.12, 7.2), (-0.35, 0.0)]       # (y, z), counter-clockwise from +X
    th = 0.12
    front = [b.bm.verts.new((th * INCH, y * INCH, z * INCH)) for y, z in pts]
    back = [b.bm.verts.new((-th * INCH, y * INCH, z * INCH)) for y, z in pts]
    b._face(front, 'iwz_post_needle')
    b._face(back[::-1], 'iwz_post_needle')
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        b._face([front[i], back[i], back[j], front[j]][::-1] if False else [back[i], back[j], front[j], front[i]], 'iwz_post_needle')
    b.sweep('iwz_post_needle_red', [fx(-0.2, 0, 7.0, 0.0), fx(0.2, 0, 7.0, 0.0)], 4) if False else None
    b.sweep('iwz_post_brass', [fx(-0.4, 0, 0, 1.1), fx(0.7, 0, 0, 1.1), fx(1.0, 0, 0, 0.8), fx(1.0, 0, 0, 0.0)], 14, uvd=24.0)


def pointer(b):
    """Pivot at the origin, axis +X; an arrow-headed brass pointer, 9 long, pointing +Z at rest."""
    pts = [(-0.7, -2.2), (0.7, -2.2), (0.7, 1.0), (0.45, 6.0), (1.7, 6.0), (0.0, 9.2), (-1.7, 6.0), (-0.45, 6.0), (-0.7, 1.0)]
    # triangulate by hand: the outline is concave at the arrow root; fan from a point inside the stem for the stem, then the head
    def poly(zs, th):
        return [b.bm.verts.new((th * INCH, y * INCH, z * INCH)) for y, z in zs]
    stem = [(-0.7, -2.2), (0.7, -2.2), (0.7, 6.0), (-0.7, 6.0)]
    head = [(-1.7, 6.0), (1.7, 6.0), (0.0, 9.2)]
    for shape in (stem, head):
        fr, bk = poly(shape, 0.3), poly(shape, -0.3)
        b._face(fr, 'iwz_post_brass')
        b._face(bk[::-1], 'iwz_post_brass')
        for i in range(len(shape)):
            j = (i + 1) % len(shape)
            b._face([bk[i], bk[j], fr[j], fr[i]], 'iwz_post_brass')
    b.sweep('iwz_post_brass', [fx(-0.5, 0, 0, 2.2), fx(1.2, 0, 0, 2.2), fx(1.8, 0, 0, 1.4), fx(1.8, 0, 0, 0.0)], 16, uvd=24.0)


def lamp_lens(b, colour):
    rev_x(b, 'iwz_post_lamp_' + colour, [(0.0, 5.4), (1.0, 5.2), (2.2, 4.0), (2.9, 2.0), (3.1, 0.0)], 0, 0, 20, None, True)


# ---------------------------------------------------------------- 4. capsule
def capsule(b):
    """Origin at the centre, long axis +X, 84 long and 36 across. A smooth copper hull (lower shell and the rear lid), a long
    glass canopy over the upper side from x -22 forward that reaches 25 degrees below the equator so the pad shows from the
    side, two brass end bands, a red buttoned leather pad with a bolster, a 1984 lap belt. rider_eye is inside the canopy."""
    R, T, N = 18.0, 0.9, 28
    xs = [(-42.0, 0.0), (-41.4, 7.0), (-39.8, 12.0), (-36.8, 15.6), (-32.0, 17.5), (-26.0, R), (26.0, R), (32.0, 17.5), (36.8, 15.6), (39.8, 12.0), (41.4, 7.0), (42.0, 0.0)]
    inner = [(x + (T if x < 0 else -T if x > 0 else 0), max(r - T, 0.0)) for (x, r) in xs]
    half = N // 2
    ext = math.radians(25.0)
    lo0, lo1 = math.pi + ext, TAU - ext                    # copper lower shell
    ro = rev_x(b, 'iwz_post_copper', xs, 0, 0, half, 96.0, True, lo0, lo1)
    ri = b.sweep('iwz_post_lining', [fx(x, 0, 0, r) for x, r in reversed(inner)], half, lo0, lo1, True, 96.0)
    b.shell_edges('iwz_post_lining', ro, ri[::-1])
    up0, up1 = -ext, math.pi + ext                         # the upper side: lid at the rear, glass from x -22 forward
    rear = [p for p in xs if p[0] <= -22.0 + 1e-9] + [(-22.0, R)]
    rear_in = [(x + (T if x < 0 else 0), max(r - T, 0.0)) for (x, r) in rear]
    ro2 = rev_x(b, 'iwz_post_copper', rear, 0, 0, half + 2, 96.0, True, up0, up1)
    ri2 = b.sweep('iwz_post_lining', [fx(x, 0, 0, r) for x, r in reversed(rear_in)], half + 2, up0, up1, True, 96.0)
    b.shell_edges('iwz_post_lining', ro2, ri2[::-1])
    fr = [(-22.0, R + 0.1), (26.0, R + 0.1), (32.0, 17.6), (36.8, 15.7), (39.8, 12.1), (41.4, 7.1), (42.0, 0.0)]
    b.sweep('iwz_post_zz_glass', [fx(x, 0, 0, r) for x, r in fr], half + 2, up0, up1, True)
    for x0 in (-33.0, 33.0):                                # the two end bands (brass)
        r0 = 17.4
        b.sweep('iwz_post_brass', [fx(x0 - 1.4, 0, 0, r0), fx(x0 - 1.4, 0, 0, r0 + 0.8), fx(x0 + 1.4, 0, 0, r0 + 0.8), fx(x0 + 1.4, 0, 0, r0)], N, uvd=48.0)
    # label holder on the lid (x -37 .. -25) with the address card, maker plate on the +Y side
    b.box('iwz_post_brass', -37.0, -25.0, -2.6, 2.6, R - 0.3, R + 0.8, bevel=0.3)
    b.quad('iwz_post_addr', [(-35.5, -1.2, R + 0.9), (-26.5, -1.2, R + 0.9), (-26.5, 1.2, R + 0.9), (-35.5, 1.2, R + 0.9)], 'addr.addr0')
    b.box('iwz_post_brass', -36.0, -24.0, R - 0.1, R + 0.4, 3.0, 5.2, bevel=0.15)
    b.quad('iwz_post_text', [(-24.6, R + 0.45, 3.4), (-35.4, R + 0.45, 3.4), (-35.4, R + 0.45, 4.8), (-24.6, R + 0.45, 4.8)], 'text.capsule')
    # interior: the pad shows through the glass; brass buttons in a diamond lattice, bolster, belt
    PZ = -7.0
    b.box('iwz_post_leather', -35.0, 12.0, -10.0, 10.0, -14.0, PZ, bevel=1.5)      # the seat ends behind the rider's eye (CP4)
    for ix in range(-30, 10, 8):
        for jy, yy in enumerate((-6.0, 0.0, 6.0)):
            xx = ix + (4.0 if jy % 2 else 0.0)
            b.rivet('iwz_post_brass', (xx, yy, PZ), (0, 0, 1), 0.9, 6)
    rev_x(b, 'iwz_post_leather', [(-37.5, 0.0), (-37.0, 3.0), (-35.5, 3.9), (-31.5, 3.9), (-30.0, 3.0), (-29.5, 0.0)], 0, PZ + 2.8, 16, 32.0)
    b.box('iwz_post_belt', 4.0, 8.4, -10.2, 10.2, PZ - 0.05, PZ + 0.3)
    b.box('iwz_post_brass', 5.0, 7.4, -2.8, 2.8, PZ + 0.25, PZ + 0.95, bevel=0.2)             # buckle
    b.box('iwz_post_iron', 5.4, 7.0, -1.8, 1.8, PZ + 0.95, PZ + 1.15)
    # CP4: an amber glow from inside (emissive strips, no runtime light): along the roof and along both sides of the seat, so the capsule reads when it passes a window
    b.box('iwz_post_lamp_amber', -24.0, 12.0, -2.4, 2.4, 14.4, 15.4)
    for sy in (-1, 1):
        b.box('iwz_post_lamp_amber', -30.0, 10.0, sy * 14.2 - 0.6, sy * 14.2 + 0.6, -4.5, -3.0)
    # the model's origin is the rider's eye: front of the canopy, low, looking forward along +X (the capsule flies the tube's centre line with the eye on it)
    EYE = (22.0, 0.0, 6.0)
    bmesh.ops.translate(b.bm, vec=(-EYE[0] * INCH, -EYE[1] * INCH, -EYE[2] * INCH), verts=b.bm.verts)
    return {'rider_eye': [0.0, 0.0, 0.0], 'origin_is_eye_at_capsule_xyz_in': list(EYE)}


# ---------------------------------------------------------------- 5. tubes
def flange_set(b, x, outward):
    """Bolt heads on the face of a flange at station x (axis along +X); outward = +1 for a +X facing flange."""
    for k in range(12):
        t = TAU * (k + 0.5) / 12
        b.hexbolt('iwz_post_pipe', (x, 28.6 * math.cos(t), 28.6 * math.sin(t)), (outward, 0, 0), 1.7, 1.3)


TR, TI, TF, TW = 26.0, 24.2, 31.0, 125.0     # tube outer radius, inner radius, flange radius, flange inner edge (|x|)


def tube_profile(L2=128.0, win=False):
    return [(-L2, TI), (-L2, TF), (-L2 + 3.0, TF), (-L2 + 3.0, TR)]


def tube_256(b, window=False):
    """Axis +X, origin at the centre, 256 long, 52 across (outer), flanges at both ends with 12 bolts each, a collar every
    64 inches. Inside (the rider's view) is the dark iron material. With window=True the +Y side has a 48 x 100 degree
    opening with a brass bezel and a glass pane (the inspection window)."""
    L2, N = 128.0, 32
    seg_out = [(-L2, TI), (-L2, TF), (-L2 + 3.0, TF), (-L2 + 3.0, TR), (-L2 + 3.0, TR)]
    if not window:
        outer = [(-L2, TI), (-L2, TF), (-L2 + 3.0, TF), (-L2 + 3.0, TR), (-64 - 1.5, TR), (-64 - 1.5, TR + 1.4), (-64 + 1.5, TR + 1.4), (-64 + 1.5, TR),
                 (64 - 1.5, TR), (64 - 1.5, TR + 1.4), (64 + 1.5, TR + 1.4), (64 + 1.5, TR), (L2 - 3.0, TR), (L2 - 3.0, TF), (L2, TF), (L2, TI)]
        b.sweep('iwz_post_pipe', [fx(x, 0, 0, r) for x, r in outer], N, uvd=48.0)
        b.sweep('iwz_post_inside', [fx(x, 0, 0, TI) for x in (L2, -L2)], N, uvd=32.0)
    else:
        hw = math.radians(50.0)                      # window half width in angle, centred on +Y (t = 0)
        wl = 26.0                                    # window half length along x
        outer_l = [(-L2, TI), (-L2, TF), (-L2 + 3.0, TF), (-L2 + 3.0, TR), (-wl, TR)]
        outer_r = [(wl, TR), (L2 - 3.0, TR), (L2 - 3.0, TF), (L2, TF), (L2, TI)]
        b.sweep('iwz_post_pipe', [fx(x, 0, 0, r) for x, r in outer_l], N, uvd=48.0)
        b.sweep('iwz_post_pipe', [fx(x, 0, 0, r) for x, r in outer_r], N, uvd=48.0)
        b.sweep('iwz_post_inside', [fx(x, 0, 0, TI) for x in (-wl, -L2)], N, uvd=32.0)             # inner, left of the window
        b.sweep('iwz_post_inside', [fx(x, 0, 0, TI) for x in (L2, wl)], N, uvd=32.0)
        # middle section, the 310 degrees outside the window: outer, inner, and the cut edges
        a0, a1 = hw, TAU - hw
        nm = int(N * (a1 - a0) / TAU) + 1
        ro = b.sweep('iwz_post_pipe', [fx(-wl, 0, 0, TR), fx(wl, 0, 0, TR)], nm, a0, a1, True, 48.0)
        ri = b.sweep('iwz_post_inside', [fx(wl, 0, 0, TI), fx(-wl, 0, 0, TI)], nm, a0, a1, True, 32.0)
        b.shell_edges('iwz_post_pipe', ro, ri[::-1])
        # the window frame faces at x = +-wl (annular segments of the wall's end) and the long cut edges are closed by the bezel
        for s_, sign in ((-wl, -1), (wl, 1)):
            st = [fx(s_, 0, 0, TI), fx(s_, 0, 0, TR)] if sign < 0 else [fx(s_, 0, 0, TR), fx(s_, 0, 0, TI)]
            b.sweep('iwz_post_pipe', st, nm // 2 + 1, -hw, hw, False) if False else None
        # brass bezel: two arc strips at x = +-wl (width 2.2, proud 1.2) and two bars along the cut edges
        for sx in (-wl - 1.1, wl - 1.1):
            b.sweep('iwz_post_brass', [fx(sx, 0, 0, TR - 0.4), fx(sx, 0, 0, TR + 1.2), fx(sx + 2.2, 0, 0, TR + 1.2), fx(sx + 2.2, 0, 0, TR - 0.4)],
                    16, -hw, hw, False, 24.0)
        for sgn in (-1, 1):
            ta = sgn * hw
            cy, cz = (TR + 0.4) * math.cos(ta), (TR + 0.4) * math.sin(ta)
            b.box('iwz_post_brass', -wl - 1.1, wl + 1.1, min(cy, cy + 0.0) - 1.0, cy + 1.0, cz - 1.2, cz + 1.2, bevel=0.2) if False else None
            b.sweep('iwz_post_brass', [fx(-wl - 1.1, 0, 0, 0)] * 0 + [fx(-wl - 1.1, 0, 0, TR), fx(wl + 1.1, 0, 0, TR)], 2, ta - 0.03, ta + 0.03, False) if False else None
        # glass pane: curved, a hair outside the wall
        b.sweep('iwz_post_zz_glass', [fx(-wl + 0.2, 0, 0, TR + 0.3), fx(wl - 0.2, 0, 0, TR + 0.3)], 14, -hw + 0.03, hw - 0.03, True)
        # bezel side bars (brass boxes along x at the two window edges, rotated to the tube surface by building them on the sweep)
        for sgn in (-1, 1):
            ta = sgn * hw
            u = Vector((0, math.cos(ta), math.sin(ta)))
            w = Vector((0, -math.sin(ta), math.cos(ta)))
            c = u * (TR + 0.4)
            pts = [c - w * 1.2, c + w * 1.2, c + w * 1.2 + u * 0.9, c - w * 1.2 + u * 0.9]
            for x0, x1 in ((-wl - 1.1, wl + 1.1),):
                vs0 = [b.bm.verts.new(((x0, p.y, p.z)[0] * INCH, p.y * INCH, p.z * INCH)) for p in pts]
                vs1 = [b.bm.verts.new((x1 * INCH, p.y * INCH, p.z * INCH)) for p in pts]
                for i in range(4):
                    j = (i + 1) % 4
                    b._face([vs0[i], vs1[i], vs1[j], vs0[j]] if sgn > 0 else [vs0[j], vs1[j], vs1[i], vs0[i]], 'iwz_post_brass')
                b._face(vs0 if sgn > 0 else vs0[::-1], 'iwz_post_brass')
                b._face(vs1[::-1] if sgn > 0 else vs1, 'iwz_post_brass')
        for k in range(8):
            for sx in (-wl - 0.0, wl):
                pass
        for sx in (-wl, wl):
            for t in (-hw + 0.12, 0.0, hw - 0.12):
                b.rivet('iwz_post_brass', (sx + (-1.1 + 1.1) , (TR + 1.2) * math.cos(t), (TR + 1.2) * math.sin(t)), (0, math.cos(t), math.sin(t)), 0.7, 6)
        # collars outside the window zone only
        for x0 in (-64.0, 64.0):
            b.sweep('iwz_post_pipe', [fx(x0 - 1.5, 0, 0, TR), fx(x0 - 1.5, 0, 0, TR + 1.4), fx(x0 + 1.5, 0, 0, TR + 1.4), fx(x0 + 1.5, 0, 0, TR)], N, uvd=48.0)
    flange_set(b, -L2, -1)
    flange_set(b, L2, 1)
    return {}


def tube_elbow(b):
    """90 degree bend. The virtual corner of the two straight runs is the origin: it enters along +X from x < 0 and leaves
    along +Y (the bend runs in the XY plane). Centre-line radius 44, stubs 14 long, flanges as on the straight tube."""
    RB, S, N, M = 44.0, 14.0, 24, 8
    stations = []
    # straight stub from (-RB-S, 0) to (-RB, 0)
    def frame_line(px, py, dx, dy, r, s):
        t = Vector((dx, dy, 0))
        e1 = Vector((-dy, dx, 0))                 # in-plane normal (left of the path)
        e2 = Vector((0, 0, 1))
        # e1 x e2 must equal t:  (-dy, dx, 0) x (0, 0, 1) = (dx, dy, 0)  ok
        return (Vector((px, py, 0)), e1, e2, r, s)
    out_prof = [(0.0, TI), (0.0, TF), (3.0, TF), (3.0, TR), (S, TR)]            # (distance along the path from the end face, radius)
    in_prof = [(S, TI), (0.0, TI)]
    # path: A end at s=0 (x = -RB-S), straight S, arc, straight S, B end
    def station(sd, r, kind='out'):
        # sd = distance along the path from the A end face
        if sd <= S:
            return frame_line(-RB - S + sd, 0.0, 1, 0, r, sd)
        arc = math.pi / 2 * RB
        if sd <= S + arc:
            ph = (sd - S) / RB                      # 0 .. pi/2
            cx, cy = -RB, RB                          # arc centre
            px, py = cx + RB * math.sin(ph), cy - RB * math.cos(ph)
            return frame_line(px, py, math.cos(ph), math.sin(ph), r, sd)
        return frame_line(0.0, RB + (sd - S - arc), 0, 1, r, sd)
    total = S + math.pi / 2 * RB + S
    # outer wall from A to B (with steps for the flanges), then back inside
    outs = [(0.0, TI), (0.0, TF), (3.0, TF), (3.0, TR)]
    sds = [S] + [S + math.pi / 2 * RB * i / M for i in range(1, M + 1)] + [total - 3.0]
    for sd in sds:
        outs.append((sd, TR))
    outs += [(total - 3.0, TF), (total, TF), (total, TI)]
    st = [station(sd, r) for sd, r in outs]
    b.sweep('iwz_post_pipe', st, N, uvd=48.0)
    ins = [station(sd, TI) for sd in [total] + sds[::-1] + [0.0]]
    # fix: inner wall walked backwards from B to A
    ins = [station(total, TI)] + [station(sd, TI) for sd in sds[::-1]] + [station(0.0, TI)]
    b.sweep('iwz_post_inside', ins, N, uvd=32.0)
    # collar at mid bend
    mid = S + math.pi / 4 * RB
    for off, rr in ((-1.5, TR), (-1.5, TR + 1.4), (1.5, TR + 1.4), (1.5, TR)):
        pass
    b.sweep('iwz_post_pipe', [station(mid - 1.5, TR), station(mid - 1.5, TR + 1.4), station(mid + 1.5, TR + 1.4), station(mid + 1.5, TR)], N, uvd=48.0)
    # bolts on both flange faces
    for sd, sign in ((0.0, -1), (total, 1)):
        c = station(sd, 0.0)
        e1, e2 = c[1], c[2]
        t = e1.cross(e2)
        for k in range(12):
            a = TAU * (k + 0.5) / 12
            p = c[0] + 28.6 * (math.cos(a) * e1 + math.sin(a) * e2) + t * (0.0 if sign < 0 else 0.0)
            b.hexbolt('iwz_post_pipe', (p.x, p.y, p.z), tuple(t * sign), 1.7, 1.3)
    return {}


# ---------------------------------------------------------------- 6. lever
def prism(b, mat, poly, x0, x1, bevel=False):
    """Extrude a (y, z) polygon, counter-clockwise seen from +X, between x0 and x1 (inches)."""
    f0 = [b.bm.verts.new((x0 * INCH, y * INCH, z * INCH)) for y, z in poly]
    f1 = [b.bm.verts.new((x1 * INCH, y * INCH, z * INCH)) for y, z in poly]
    b._face(f1, mat)
    b._face(f0[::-1], mat)
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        b._face([f0[i], f0[j], f1[j], f1[i]], mat)


def lever_base(b):
    """Origin on the wall face (x 0), y 0, z 0 = floor. A cast-iron mounting plate, a notched quadrant (BLOW | DRAW), a
    pivot boss at (x 9, y 0, z 34) and an engraved plate. The handle (iwz_post_lever_handle) has its origin on the pivot."""
    PZ = 34.0
    b.box('iwz_post_lever_metal', 0.0, 2.4, -14.0, 14.0, 14.0, 60.0, bevel=0.5)
    for y in (-10.0, 10.0):
        for z in (18.0, 56.0):
            b.hexbolt('iwz_post_lever_metal', (2.4, y, z), (1, 0, 0), 1.5, 1.1)
    poly = [(0.0, PZ)]
    arc = [math.radians(a) for a in range(-60, 61, 6)]
    for a in arc:
        poly.append((22.0 * math.sin(a), PZ + 22.0 * math.cos(a)))
    # counter-clockwise seen from +X: viewer looks toward -X, y to the viewer's left is +Y; our (y, z) list goes
    # pivot -> left? -> reorder to be safe by signed area
    area = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    if area < 0:
        poly = poly[::-1]
    prism(b, 'iwz_post_lever_metal', poly, 2.4, 5.4)
    for a_deg in (-45, 0, 45):                                     # detent notches: iron lugs on the arc
        a = math.radians(a_deg)
        b.rivet('iwz_post_brass', (5.4, 20.0 * math.sin(a), PZ + 20.0 * math.cos(a)), (1, 0, 0), 1.0, 6)
    rev_x(b, 'iwz_post_lever_metal', [(5.4, 0.0), (5.4, 4.2), (9.0, 4.2), (9.0, 0.0)], 0, PZ, 20, 48.0)
    rev_x(b, 'iwz_post_brass', [(9.0, 0.0), (9.0, 3.0), (9.9, 2.6), (10.2, 0.0)], 0, PZ, 16, 24.0)
    b.box('iwz_post_brass', 2.4, 3.4, -12.0, 12.0, 20.0, 25.0, bevel=0.2)
    b.front('iwz_post_text', 'text.lever', 3.45, -11.4, 11.4, 20.6, 24.4)
    return {'pivot': [9.0, 0.0, PZ]}


def lever_handle(b):
    """Origin on the pivot, rotates about X (the quadrant swings y -+ 45 degrees). 40 long above the pivot, iron arm, a brass
    cap grip from 27 to 40."""
    rev_x(b, 'iwz_post_lever_metal', [(-2.5, 0.0), (-2.5, 3.4), (2.5, 3.4), (2.5, 0.0)], 0, 0, 20, 48.0)
    b.sweep('iwz_post_lever_metal', [fz(0.0, 0, 0, 2.3), fz(26.0, 0, 0, 1.5), fz(27.0, 0, 0, 2.6), fz(27.0, 0, 0, 0.0)], 16, uvd=48.0)
    b.sweep('iwz_post_brass', [fz(26.6, 0, 0, 2.6), fz(27.2, 0, 0, 2.4), fz(36.0, 0, 0, 2.0), fz(39.0, 0, 0, 1.8), fz(40.0, 0, 0, 1.0), fz(40.4, 0, 0, 0.0)], 18, uvd=24.0)
    for z in (30.0, 34.0):
        b.sweep('iwz_post_brass', [fz(z - 0.5, 0, 0, 2.15), fz(z - 0.5, 0, 0, 2.45), fz(z + 0.5, 0, 0, 2.45), fz(z + 0.5, 0, 0, 2.15)], 18, uvd=24.0)
    b.hexbolt('iwz_post_lever_metal', (2.5, 0.0, 0.0), (1, 0, 0), 1.6, 1.0)
    return {}


def swatch(b, name, glass=False):
    """A sample shape for the material A/B: a 24 cube with a 9 radius, 20 high cylinder on top (box and cylinder UVs as on the models).
    Glass: a half-cylinder dome over a red block."""
    if glass:
        b.box('iwz_post_sw_red', -10.0, 10.0, -10.0, 10.0, 0.0, 14.0, bevel=0.5)
        b.sweep(name, [fx(-12.0, 0, 14.0, 14.0), fx(12.0, 0, 14.0, 14.0)], 16, 0.0, math.pi, True)
        b.sweep(name, [fx(-12.0, 0, 14.0, 0.0), fx(-12.0, 0, 14.0, 14.0)], 16, 0.0, math.pi, True)
        b.sweep(name, [fx(12.0, 0, 14.0, 14.0), fx(12.0, 0, 14.0, 0.0)], 16, 0.0, math.pi, True)
        return
    b.box(name, -12.0, 12.0, -12.0, 12.0, 0.0, 24.0, bevel=1.0)
    b.sweep(name, [fz(24.0, 0, 0, 9.0), fz(44.0, 0, 0, 9.0), fz(44.0, 0, 0, 0.0)], 24, uvd=64.0)


def swatch_models():
    out = {}
    for role, names in CANDIDATES.items():
        for k in range(len(names)):
            nm = 'iwz_post_sw_%s%d' % (role, k)
            out[nm] = (lambda n=nm, g=(role == 'glass'): (lambda b: swatch(b, n, g)))()
    return out


def cyan_can(b):
    """The Zero Kings' aerosol, 7.95 inches tall, origin at the centre of its foot."""
    radius, bottom, shoulder = 1.5, 0.45, 5.9
    rev_z(b, 'iwz_post_can_tin', [(0.0, 0.0), (0.0, 1.35), (0.15, radius), (bottom, radius)], seg=24, uvd=2.0)
    circumference = TAU * radius
    b.sweep('iwz_post_can_cyan', [fz(bottom, r=radius, s=0), fz(shoulder, r=radius, s=circumference)],
            seg=24, uvd=circumference)
    rev_z(b, 'iwz_post_can_tin', [(shoulder, radius), (6.25, 1.42), (6.7, 1.05), (6.9, 0.62)], seg=24, uvd=2.0)
    rev_z(b, 'iwz_post_can_cap', [(6.9, 0.62), (6.9, 0.98), (7.75, 0.98), (7.95, 0.8), (7.95, 0.0)], seg=20, uvd=8.0)
    b.box('iwz_post_can_nozzle', -0.3, 0.3, 0.5, 1.12, 7.25, 7.6, bevel=0.05)
    for face in b.box('iwz_post_can_cyan', -0.16, 0.16, 1.48, 1.56, 3.6, shoulder):
        for loop in face.loops:
            x, y, z = (c / INCH for c in loop.vert.co)
            # Keep the dried run registered to the print on the cylinder.
            loop[b.uv].uv = (math.atan2(y, x) / TAU,
                             min(1.0, (z - bottom) / (shoulder - bottom)) + (y - radius) * 0.04)
        b.mapped.add(face)
    return {'foot': [0.0, 0.0, 0.0], 'height': 7.95, 'radius': radius}


MODELS = {
    'iwz_post_cyan_can': cyan_can,
    'iwz_post_hatch_hall': lambda b: hatch_body(b, 0),
    'iwz_post_hatch_old': lambda b: hatch_body(b, 1),
    'iwz_post_hatch_gen': lambda b: hatch_body(b, 2),
    'iwz_post_hatch_sig': lambda b: hatch_body(b, 3),
    'iwz_post_hatch_door': hatch_door,
    'iwz_post_gauge_needle': needle,
    'iwz_post_dial_pointer': pointer,
    'iwz_post_lamp_amber': lambda b: lamp_lens(b, 'amber'),
    'iwz_post_lamp_green': lambda b: lamp_lens(b, 'green'),
    'iwz_post_lamp_red': lambda b: lamp_lens(b, 'red'),
    'iwz_post_capsule': capsule,
    'iwz_post_tube_256': tube_256,
    'iwz_post_tube_elbow': tube_elbow,
    'iwz_post_tube_window_256': lambda b: tube_256(b, window=True),
    'iwz_post_lever': lever_base,
    'iwz_post_lever_handle': lever_handle,
}


def _ab(k):
    def f(b):
        r = tube_256(b)
        b.names[b.names.index('iwz_post_pipe')] = 'iwz_post_sw_iron%d' % k
        return r
    return f


for _k in range(3):         # CP4 A/B: the tube in three candidate stocks (placed in the hall by sz_post_place.py overlay --ab)
    MODELS['iwz_post_tube_ab%d' % _k] = _ab(_k)


# ---------------------------------------------------------------- materials.json and the Blender render materials
def materials_json(names, art, out):
    rel = os.path.relpath(art, out).replace(os.sep, '/')
    mats = []
    for n in names:
        d = MATS[n]
        e = {'name': n, 'alpha': 'blend' if d['kind'] == 'glass' else 'opaque', 'techset': 'authored'}
        k = d['kind']
        if k == 'metal':
            e['albedo'] = {'path': '%s/%s_c.png' % (rel, d['map'])}
            e['specular'] = {'path': '%s/%s_s.png' % (rel, d['map'])}
            e['roughness'] = {'path': '%s/%s_r.png' % (rel, d['map']), 'channel': 'r'}
            e['normal'] = {'path': '%s/%s_n.png' % (rel, d['map']), 'encoding': 'xy'}
        elif k in ('paint', 'atlas'):
            e['albedo'] = {'path': '%s/%s_c.png' % (rel, d['map'])}
            e['roughness'] = {'path': '%s/%s_r.png' % (rel, d['map']), 'channel': 'r'}
            e['normal'] = {'path': '%s/%s_n.png' % (rel, d['map']), 'encoding': 'xy'}
        elif k == 'plain':
            e['color_tint'] = {'color': d['tint']}
            e['roughness_value'] = d['rough']
        elif k == 'glow':
            e['albedo'] = {'path': '%s/%s_c.png' % (rel, d['map'])}
            e['emissive'] = {'path': '%s/%s_e.png' % (rel, d['map'])}
            e['roughness_value'] = 0.2
        elif k == 'glass':
            e['color_tint'] = {'color': [1, 1, 1]}
            e['roughness_value'] = d['rough']
        if d.get('emissive'):
            e['emissive'] = {'path': '%s/%s_e.png' % (rel, d['map'])}
        mats.append(e)
    return {'adapter': 'authored', 'format': 'greyhound-materials', 'materials': mats}


def render_material(name, art):
    d = MATS[name]
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(p.outputs[0], out.inputs[0])

    def img(fn, colour=True):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.join(art, fn), check_existing=True)
        n.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        return n
    k = d['kind']
    if k == 'glass':
        p.inputs['Transmission Weight'].default_value = 1.0
        p.inputs['IOR'].default_value = 1.05
        p.inputs['Roughness'].default_value = 0.02
        return m
    if k == 'plain':
        p.inputs['Base Color'].default_value = tuple(d['tint']) + (1,)
        p.inputs['Roughness'].default_value = d['rough']
        return m
    base = d['map']
    if k == 'metal' and name not in ('iwz_post_yellow', 'iwz_post_chevron'):       # paint: dielectric, the colour is the albedo
        nt.links.new(img(base + '_s.png').outputs[0], p.inputs['Base Color'])
        p.inputs['Metallic'].default_value = 0.85
    else:
        nt.links.new(img(base + '_c.png').outputs[0], p.inputs['Base Color'])
    if k == 'glow':
        nt.links.new(img(base + '_e.png').outputs[0], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = 6.0
        return m
    if d.get('emissive'):
        nt.links.new(img(base + '_e.png').outputs[0], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = 3.0
    nt.links.new(img(base + '_r.png', False).outputs[0], p.inputs['Roughness'])
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value = 1.0
    nt.links.new(img(base + '_n.png', False).outputs[0], nm.inputs['Color'])
    nt.links.new(nm.outputs[0], p.inputs['Normal'])
    return m


def tri_count(ob):
    me = ob.data
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def render_views(ob, path, art, size=(720, 540), az=-35.0, el=18.0, dist_mul=1.9):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 24
    sc.cycles.device = 'CPU'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    sc.world = w
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
        bpy.data.objects.remove(o)
    corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    hi = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    ctr = (lo + hi) / 2
    rad = (hi - lo).length / 2
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.scene.collection.objects.link(cam)
    cam.data.lens = 40
    a, e = math.radians(az), math.radians(el)
    d = rad * dist_mul * 1.6
    cam.location = ctr + Vector((d * math.cos(e) * math.cos(a), d * math.cos(e) * math.sin(a), d * math.sin(e)))
    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    for name, off, energy, col in (('key', Vector((1.5, -1.2, 2.0)), 900 * rad, (1.0, 0.82, 0.6)), ('fill', Vector((0.6, 1.8, 0.8)), 260 * rad, (0.6, 0.7, 1.0))):
        L = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA'))
        L.data.energy = energy
        L.data.size = rad * 2
        L.data.color = col
        L.location = ctr + off * rad * 3
        L.rotation_euler = (ctr - L.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(L)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--art', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--renders')
    ap.add_argument('--only')
    ap.add_argument('--swatches', action='store_true')
    a = ap.parse_args(argv)
    atlas = json.load(open(os.path.join(a.art, 'atlas.json')))['atlas']
    os.makedirs(a.out, exist_ok=True)
    only = set(a.only.split(',')) if a.only else None
    stats, anchors = {}, {}
    for name, fn in (swatch_models() if a.swatches else MODELS).items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        b = Builder(atlas)
        extra = fn(b) or {}
        ob = b.finish(name)
        for m_ in ob.data.materials:
            render_material(m_.name, a.art)
        path = os.path.join(a.out, name + '.glb')
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_materials='EXPORT')
        used = list(b.names)
        json.dump(materials_json(used, a.art, a.out), open(os.path.join(a.out, name + '.materials.json'), 'w'), indent=1)
        stats[name] = {'tris': tri_count(ob), 'materials': used, 'bounds_in': [[round(min(v.co[i] for v in ob.data.vertices) / INCH, 2) for i in range(3)],
                                                                                [round(max(v.co[i] for v in ob.data.vertices) / INCH, 2) for i in range(3)]]}
        anchors[name] = extra
        if a.renders:
            os.makedirs(a.renders, exist_ok=True)
            az = 35.0 if name.startswith('iwz_post_hatch_') or name == 'iwz_post_lever' else -35.0
            render_views(ob, os.path.join(a.renders, name + '.png'), a.art, az=az if name.startswith('iwz_post_hatch_') and name not in ('iwz_post_hatch_door',) else 35.0)
        print('MODEL', name, stats[name]['tris'], 'tris', used)
    json.dump(stats, open(os.path.join(a.out, 'stats.json'), 'w'), indent=1)
    anchors['_layout'] = {
        'note': 'inches; +X out of the wall; hatch body origin: wall face, y 0 = mouth centre, z 0 = floor',
        'hatch_mouth_centre': [0, 0, 52], 'gauge_needle_pivot': [9.2, -14.0, 91.0], 'dial_pointer_pivot': [7.8, 52.0, 62.0],
        'door_origin': [8.8, -24.0, 52.0], 'lamp_lens_origin': [7.6, 18.0, 91.0],
        'capsule_rider_eye': [10, 0, -2], 'tube_256': 'origin at the centre, axis X, flanges at x +-128',
        'tube_elbow': 'origin at the virtual corner: enters along +X from x < 0, leaves along +Y, stubs end at x -58 and y 58',
        'lever_pivot_world': [9.0, 0.0, 34.0]}
    json.dump(anchors, open(os.path.join(a.out, 'anchors.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
