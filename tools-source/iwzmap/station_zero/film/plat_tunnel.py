r"""plat_tunnel: Platform A's east tunnel mouth and the cess (worker TUNNEL, 1 Dec 2026; bible 02-WORLD zone 9).

    called by station_doc.build after plat_dress.build:  plat_tunnel.build(m)

The base has a dead-end throat x 2400..3000, y 1216..1584 (layout `throats[0]`: floor -384, walls to -184, rounded to a flat roof at -128), closed by a wall at x 2410 and
another at x 3000, with a rubble heap in it and no navigation (the base's `pit` region ends at x 2400). This layer:
  (a) removes both closing walls, the side walls and the roof of the old throat (render, collision, nav, clipped at the box; the pit-end wall pieces and the header above the
      mouth, at x 2400, stay: they are the portal) and the rubble heap (props);
  (b) builds the tunnel x 2400..3500 as world geometry: brick walls, a dark concrete roof rounded into them (radius 56, springing -184, flat crown -128), steel ribs every 128,
      the floor (concrete strips and a gravel track bed), collision as clip boxes (floor slab, two walls, roof, the door's back);
  (c) continues the track to x 3500: `iwz_track_256` rows (third rail as the base's rows);
  (d) the cess: a raised walkway on the south side, top -320, y 1216..1407, x 2592..3500, a kerb and a yellow edge line, four steps of 16 (the stock stair construction: step solids,
      the exporter adds the clip ramp) from the pit floor at its west end;
  (e) the roller door at x 3500 (closed, a stock shutter material, guides, hood), a signal head with a red lens at the far end;
  (f) zone `tunnel_e` (open link to platform_a), baked bulkhead lamps on the south wall (two walkway pools and two window fills), cable runs, dressing, three spawners (cess ground, track-bed ground, wall vent), cameras.
Coordinates as plat_west: yaw 0 = +x, 90 = +y; eye = floor + 62.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402

REPORT = {}
X0, X1 = 2400.0, 3500.0                  # the tunnel; x 2400 is the portal (pit-end wall pieces and the header, kept)
Y0, Y1 = 1216.0, 1584.0                  # the lining's faces
YC = (Y0 + Y1) / 2.0
FZ = -384.0                              # the floor
SPRING, CROWN, RAD = -184.0, -128.0, 56.0   # walls to -184, a quarter round of 56, a flat roof at -128
CESS_Z, CESS_Y1 = -320.0, 1407.0         # the cess: top, north edge (y 1407..1424 stays pit floor beside the track bed, 14.5 clear of the cars' y 1421.5)
STEP_X0, STEPS, RISE, RUN = 2464.0, 4, 16.0, 32.0      # treads 32 wide on the lattice (2464 = 77 x 32): one navigation cell a tread, 16 apart (the link rule is 18)
CESS_X0 = STEP_X0 + STEPS * RUN          # 2592
STEP_W = 160.0                           # the flight is 160 wide (y 1216..1376): at the full 191 the north side wall left one navigation link crossing collision (LINK_BLOCKED at x 2432..2464, y 1376..1408)
DOOR_X = 3500.0
BARN = False                             # True: the Car Barn stands behind x 3500 (barn_hall): the end wall is open at D13's doorway, the shutter is not drawn (it is the door's moving part), no solid slab behind it
DOOR_OP = (1240.0, 1560.0, -150.0)       # D13's doorway: y from, y to, lintel (the sill is the cess/landing top, -320)
RAIL_Y = 1488.0
LAND_X0 = 3392.0                         # the landing in front of the roller door: x 3392..3500 (a lattice edge: 3392 = 106 x 32; car 6 ends at 3403.5, its end is over the slab), y 1407..1584, top -320
BRICK, ROOF, STEEL, STEEL_D = 'w/frag_brick_worn', 'w/clk_concrete_bunker_dark', 'w/metal_painted_grey_03', 'w/metal_painted_02_dark'
CONC, CONC_D, CURB, GRAVEL, YELLOW = 'w/concrete_wall_painted_01', 'w/concrete_wall_12_lined_dirty', 'w/concrete_curb_dry_01', 'w/frag_gravel_chunks', 'w/metal_painted_scratched_yellow'
FLOOR_MAT, CESS_MAT = 'w/concrete_tiles_01', 'w/concrete_01'
SHUTTER, BLACK, RED = 'w/cp_disco_metal_door_rollup_01', 'w/metal_painted_01_black', 'w/metal_painted_01_red'
TRACK = 'iwz_track_256'
TRACK_X = (2976.0, 3232.0)       # tile centres (the base's rows end at 2720: tiles are centred, 256 long)
LAYERS = ('plat_tunnel', 'plat_tunnel_gameplay', 'plat_tunnel_dress')
_N = {}


def nid(p):
    _N[p] = _N.get(p, 0) + 1
    return '%s_%d' % (p, _N[p])


# ------------------------------------------------------------------------------------------------ kit
def _kit(m):
    """the track tile is a base-kit model (the `train` dump roots): not in the Store's index, so the document names it as the train agent does for the silver car"""
    s = m.settings
    cm = list(s.get('custom_models') or [])
    if TRACK not in cm:
        cm.append(TRACK)
    s['custom_models'] = cm
    b = dict(s.get('build') or {})
    kit = dict(b.get('kit') or {})
    models = list(kit.get('models') or [])
    if 'train:' + TRACK not in models:
        models.append('train:' + TRACK)
    kit['models'] = models
    b['kit'] = kit
    s['build'] = b
    m._rev += 1


# ------------------------------------------------------------------------------------------------ cross-section
def _section(lo_s=FZ, lo_n=FZ, n=8):
    """the lining's cross-section as a polyline of (y, z), south wall foot to north wall foot: the wall up to the springing, the quarter round, the flat roof, the other side"""
    pts = [(Y0, lo_s), (Y0, SPRING)]
    for i in range(1, n + 1):
        a = math.pi - (math.pi / 2.0) * i / n
        pts.append((Y0 + RAD + RAD * math.cos(a), SPRING + RAD * math.sin(a)))
    for i in range(0, n):
        a = (math.pi / 2.0) * (1.0 - i / float(n))
        pts.append((Y1 - RAD + RAD * math.cos(a), SPRING + RAD * math.sin(a)))
    pts.append((Y1, SPRING))
    pts.append((Y1, lo_n))
    out = []
    for p in pts:
        if not out or abs(out[-1][0] - p[0]) > 1e-6 or abs(out[-1][1] - p[1]) > 1e-6:
            out.append(p)
    return out


def _toward_axis(tris):
    """every triangle faces the tunnel's axis (the lining's inside)"""
    out = []
    for t in tris:
        n = P._cross(P._sub(t[1], t[0]), P._sub(t[2], t[0]))
        c = [(t[0][i] + t[1][i] + t[2][i]) / 3.0 for i in range(3)]
        w = (0.0, YC - c[1], -260.0 - c[2])
        if P._dot(n, w) < 0.0:
            t = [t[0], t[2], t[1]]
        out.append([[round(v, 3) for v in p] for p in t])
    return out


def _face(tris, d):
    """every triangle faces direction d (a rib's end faces)"""
    out = []
    for t in tris:
        n = P._cross(P._sub(t[1], t[0]), P._sub(t[2], t[0]))
        if P._dot(n, d) < 0.0:
            t = [t[0], t[2], t[1]]
        out.append([[round(v, 3) for v in p] for p in t])
    return out


def _extrude(pts, xa, xb):
    tris = []
    for (ya, za), (yb, zb) in zip(pts, pts[1:]):
        tris += P.quad((xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb))
    return tris


def _offset(pts, d):
    """the polyline moved inward by d along its vertex normals"""
    out = []
    for i, (y, z) in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / L, tx / L
        if nx * (YC - y) + nz * (-260.0 - z) < 0.0:
            nx, nz = -nx, -nz
        out.append((y + nx * d, z + nz * d))
    return out


def lining(m):
    S = P.Soup()
    # brick walls to the springing (the cess slab hides the south wall's foot)
    S.add(BRICK, P.wall_face('x', Y0, X0, X1, FZ, SPRING, +1))
    S.add(BRICK, P.wall_face('x', Y1, X0, X1, FZ, SPRING, -1))
    # the roof: the quarter rounds and the flat, one surface
    ring = _section()
    S.add(ROOF, _toward_axis(_extrude([(Y0, SPRING)] + [p for p in ring if p[1] > SPRING + 1e-6] + [(Y1, SPRING)], X0, X1)))
    # a concrete springing course where the brick ends, steel ribs on the section every 128
    S.add(CONC_D, _toward_axis(_extrude(_offset([(Y0, SPRING - 6.0), (Y0, SPRING)], 1.5), X0, X1)))
    S.add(CONC_D, _toward_axis(_extrude(_offset([(Y1, SPRING), (Y1, SPRING - 6.0)], 1.5), X0, X1)))
    ribs = [2464.0 + 128.0 * k for k in range(9)]
    base = _section(lo_s=CESS_Z, lo_n=FZ)
    inner = _offset(base, 3.0)
    for x in ribs:
        xa, xb = x - 4.0, x + 4.0
        t = _toward_axis(_extrude(inner, xa, xb))
        ends = []
        for (p0, p1), (q0, q1) in zip(zip(base, base[1:]), zip(inner, inner[1:])):
            for xx, dx in ((xa, -1.0), (xb, 1.0)):
                ends += _face(P.quad((xx, p0[0], p0[1]), (xx, p1[0], p1[1]), (xx, q1[0], q1[1]), (xx, q0[0], q0[1])), (dx, 0.0, 0.0))
        S.add(STEEL_D, t + ends)
    # the end wall at the door: brick below, the roof's section above, a fan from the centre of the (convex) section
    if BARN:                                  # the end wall with D13's doorway cut out: the rectangle to the crown (the corners above the round are behind the lining)
        S.add(BRICK, P.wall_face('y', DOOR_X - 0.5, Y0, Y1, FZ, CROWN, -1, openings=[(DOOR_OP[0], DOOR_OP[1], CESS_Z, DOOR_OP[2])]))
    else:
        end = []
        c = (DOOR_X - 0.5, YC, -256.0)
        full = _section()
        for a, b in zip(full, full[1:]):
            end.append([c, (DOOR_X - 0.5, a[0], a[1]), (DOOR_X - 0.5, b[0], b[1])])
        end.append([c, (DOOR_X - 0.5, full[-1][0], full[-1][1]), (DOOR_X - 0.5, full[0][0], full[0][1])])
        S.add(BRICK, _face(end, (-1.0, 0.0, 0.0)))
    n = HB.put_soup(m, S, 'tun_lining', 'plat_tunnel')
    REPORT['lining'] = {'ribs': len(ribs), 'mesh_objects': n, 'tris': S.count(), 'section_points': len(ring)}


# ------------------------------------------------------------------------------------------------ floor, collision, track
def floor_and_solids(m):
    S = P.Soup()
    z = FZ + 0.4
    for ya, yb in ((Y0, 1424.0), (1552.0, Y1)):
        S.add(FLOOR_MAT, P.quad((X0, ya, z), (X1, ya, z), (X1, yb, z), (X0, yb, z)))
    S.add(GRAVEL, P.quad((X0, 1424.0, z + 0.1), (X1, 1424.0, z + 0.1), (X1, 1552.0, z + 0.1), (X0, 1552.0, z + 0.1)))
    HB.put_soup(m, S, 'tun_floor', 'plat_tunnel')
    # collision: the floor as a clip slab (the new floor the navigation reads: the base's navigation ends at x 2400), the two walls, the roof, the door's back
    B.clip(m, [X0, Y0, FZ - 8.0, X1, Y1, FZ], layer='plat_tunnel', id='tun_floor_clip')
    B.clip(m, [X0 + 4.0, Y0 - 16.0, FZ - 8.0, DOOR_X + 8.0, Y0, -100.0], layer='plat_tunnel', id='tun_wall_s_clip')
    B.clip(m, [X0 + 4.0, Y1, FZ - 8.0, DOOR_X + 8.0, Y1 + 16.0, -100.0], layer='plat_tunnel', id='tun_wall_n_clip')
    B.clip(m, [X0 - 6.0, Y0, CROWN, DOOR_X + 8.0, Y1, -100.0], layer='plat_tunnel', id='tun_roof_clip')       # from 6 west of the mouth: the roof's collision began at x 2404 and left a 4 unit slot above the cell column at x 2400 (OPEN_NO_SKY, integ check)
    if not BARN:
        B.clip(m, [DOOR_X - 2.0, Y0 - 16.0, FZ - 8.0, DOOR_X + 12.0, Y1 + 16.0, -100.0], layer='plat_tunnel', id='tun_door_back_clip')
    for k, x in enumerate(TRACK_X):
        B.prop(m, TRACK, (x, RAIL_Y, -368.0), yaw=0.0, layer='plat_tunnel', id='tun_track_%d' % k)
    REPORT['floor'] = {'x': [X0, X1], 'track_tiles': list(TRACK_X), 'ballast': [1424.0, 1552.0], 'material': [FLOOR_MAT, GRAVEL]}


def remove_old(m):
    m.use('plat_tunnel')
    B.replace(m, box=[X0 + 4.0, Y0 - 11.0, FZ + 8.0, 3010.0, Y1 + 11.0, -100.0], what=['render', 'collision'], clip=True, id='tun_old_throat')      # no 'nav': the base has none in the throat, and cars 5-6 carry base cells there
    # three boxes, not one: cars 5 and 6 (plat_train) stand in the tunnel and carry their own base cells (aisle, door bays, z -320.4, y 1421.5..1554.5): one box over them
    # would remove those cells. The strips beside the cars and the tunnel past car 6's end keep the region.
    B.replace(m, box=[X0, 1200.0, -400.0, X1, 1421.5, -80.0], what=['nav'], id='tun_nav_region')
    B.replace(m, box=[X0, 1554.5, -400.0, X1, 1600.0, -80.0], what=['nav'], id='tun_nav_region_n')
    B.replace(m, box=[3403.5, 1421.5, -400.0, X1, 1554.5, -80.0], what=['nav'], id='tun_nav_region_e')
    B.replace(m, box=[2840.0, 1280.0, -392.0, 2944.0, 1500.0, -376.0], what=['props'], id='tun_old_rubble')
    REPORT['removed'] = {'box': [X0 + 4.0, Y0 - 11.0, FZ + 8.0, 3010.0, Y1 + 11.0, -100.0], 'what': 'the closing walls x 2410 and x 3000, the throat walls and roof, the rubble heaps'}


def close_well_e(m):
    """well_e leads nowhere (car 4's solid leaves 11.5 to the deck lip: its foot is a dead pocket): its stair leaves (render, collision, nav, props) and the hole is filled with a
    solid deck-level slab (top -320, flush with the deck), faced with the deck's finish on top. The pit route to the cess is from well_w along the pit south of the cars."""
    m.use('plat_tunnel')
    B.replace(m, box=[1904.0, 1600.0, -392.0, 2112.0, 1760.0, -322.0], what=['render', 'collision', 'nav', 'props'], clip=True, id='tun_well_e_old')
    B.replace(m, box=[1904.0, 1600.0, -392.0, 2112.0, 1760.0, -250.0], what=['props'], id='tun_well_e_old_props')
    B.box(m, [1904.0, 1600.0, -392.0, 2112.0, 1760.0, -320.0], CONC, layer='plat_tunnel', id='tun_well_e_fill')
    # the deck lip in front of car 4's door (y 1566..1600) stood over the well's open foot: the strip had no cells, so car 4's door led nowhere (R7: tunnel zombies walked
    # past it to car 3's door). The undercut is filled under the base's lip (its top and render stay) and the strip's cells are made again from the lip
    B.box(m, [1888.0, 1566.0, -392.0, 2112.0, 1600.0, -322.0], CONC, mode='collision', layer='plat_tunnel', id='tun_well_e_lip_fill')
    B.replace(m, box=[1888.0, 1566.0, -392.0, 2112.0, 1600.0, -300.0], what=['nav'], id='tun_well_e_lip_nav')
    import plat_west as W
    z = -319.6
    HB.put(m, W.PLATFORM, P.quad((1904.0, 1600.0, z), (2112.0, 1600.0, z), (2112.0, 1760.0, z), (1904.0, 1760.0, z)), 'tun_well_e_deck', 'plat_tunnel',
           blend={'paint': [{'type': 'foot', 'height': 4.0, 'falloff': 8.0, 'layer': 2}], 'z0': z}, size=48.0)
    REPORT['well_e'] = {'closed': [1904.0, 1600.0, 2112.0, 1760.0], 'fill_top': -320.0}


# ------------------------------------------------------------------------------------------------ the cess
def cess(m):
    m.use('plat_tunnel')
    B.stair(m, (STEP_X0, Y0 + STEP_W / 2.0, FZ), 0.0, STEPS, RISE, RUN, CESS_MAT, width=STEP_W, name='tunnel_cess_steps', layer='plat_tunnel', id='tun_cess_steps')
    B.box(m, [CESS_X0, Y0, FZ, X1, CESS_Y1, CESS_Z], CESS_MAT, layer='plat_tunnel', id='tun_cess_slab')
    # the landing: the cess widens in front of the roller door over the old track bed past car 6's end (car 6 ends x 3403.5): a solid slab, top flush with the cess. Nothing walks out
    # of a pit there (the bed east of the cars had no way up); the track tile that ran here (centre 3488) is gone with it, the tunnel's dark is the spawn behind the door
    B.box(m, [LAND_X0, CESS_Y1, FZ, X1, Y1, CESS_Z], CESS_MAT, layer='plat_tunnel', id='tun_landing')
    # the north wall thickened over the cars' length: the strip between the cars' north side (y 1554.5) and the wall was a pocket (its only way west is the 11.5 gap between car 4
    # and the deck lip, narrower than a player), so it is filled: a solid pier x 2400..3392, y 1556..1584 (1.5 clear of the cars), floor to the crown, in the lining's brick; its end
    # at x 3392 stands over the landing with a low kerb at its foot
    B.box(m, [X0, 1556.0, FZ, LAND_X0, Y1, CROWN], BRICK, layer='plat_tunnel', id='tun_north_pier')
    S = P.Soup()
    S.add(CURB, P.bevel_box(LAND_X0, 1556.0, CESS_Z, LAND_X0 + 5.0, Y1, CESS_Z + 4.0, c=0.4, top=0.6))
    HB.put_soup(m, S, 'tun_pier_kerb', 'plat_tunnel')
    # the pit foot cell beside the flight's north side wall (x 2432..2464, y 1344..1376) links into the first riser across the wall's end: LINK_BLOCKED. It is no walking place (the other rows' foot cells serve the flight): no navigation there
    B.nav_exclude(m, [2432.0, 1344.0, FZ - 8.0, 2464.0, 1376.0, FZ + 8.0], layer='plat_tunnel', id='tun_steps_foot_excl')
    S = P.Soup()
    # the kerb: a bevelled nosing along the north edge, 0.4 proud of the top; the edge's face in curb concrete; a worn yellow line 12 in from the edge
    S.add(CURB, P.bevel_box(CESS_X0, CESS_Y1 - 7.0, CESS_Z - 3.0, LAND_X0, CESS_Y1 + 0.4, CESS_Z + 0.4, c=0.2, top=0.6))
    S.add(CURB, P.box(CESS_X0, CESS_Y1, FZ + 0.5, LAND_X0, CESS_Y1 + 0.5, CESS_Z - 3.0, skip=('x0', 'x1', 'y0', 'z0', 'z1')))
    S.add(YELLOW, P.quad((CESS_X0, CESS_Y1 - 22.0, CESS_Z + 0.5), (X1, CESS_Y1 - 22.0, CESS_Z + 0.5), (X1, CESS_Y1 - 17.0, CESS_Z + 0.5), (CESS_X0, CESS_Y1 - 17.0, CESS_Z + 0.5)))
    # the step nosings in yellow: the first and last tread of the flight
    for k in (0, STEPS - 1):
        x = STEP_X0 + RUN * k
        S.add(YELLOW, P.quad((x, Y0, FZ + RISE * (k + 1) + 0.5), (x + 3.0, Y0, FZ + RISE * (k + 1) + 0.5), (x + 3.0, CESS_Y1, FZ + RISE * (k + 1) + 0.5), (x, CESS_Y1, FZ + RISE * (k + 1) + 0.5)))
    HB.put_soup(m, S, 'tun_cess_trim', 'plat_tunnel')
    REPORT['cess'] = {'top': CESS_Z, 'y': [Y0, CESS_Y1], 'x': [CESS_X0, X1], 'steps': {'at': [STEP_X0, Y0 + STEP_W / 2.0, FZ], 'width': STEP_W, 'n': STEPS, 'rise': RISE, 'run': RUN}}


# ------------------------------------------------------------------------------------------------ the roller door and the signal
def door(m):
    S = P.Soup()
    dx = DOOR_X
    op0, op1, top = DOOR_OP
    # the surround: concrete jambs and a lintel
    S.add(CONC, P.box(dx - 16.0, Y0, FZ, dx, op0, -128.0, skip=('x1',)))
    S.add(CONC, P.box(dx - 16.0, op1, FZ, dx, Y1, -128.0, skip=('x1',)))
    S.add(CONC, P.box(dx - 16.0, op0, top, dx, op1, -128.0, skip=('x1',)))
    if not BARN:
        # the shutter, in its guides: the panel, slats every 8, the bottom bar, the hood
        S.add(SHUTTER, P.box(dx - 7.0, op0, FZ, dx - 4.0, op1, top, skip=('x1', 'z0', 'z1', 'y0', 'y1')))
        z = FZ + 14.0
        while z < top - 4.0:
            S.add(STEEL_D, P.box(dx - 7.6, op0 + 1.0, z, dx - 7.0, op1 - 1.0, z + 1.4, skip=('x1', 'y0', 'y1')))
            z += 8.0
        S.add(YELLOW, P.box(dx - 8.5, op0, FZ, dx - 4.0, op1, FZ + 7.0, skip=('x1', 'z0', 'y0', 'y1')))
        S.add(BLACK, P.box(dx - 8.0, 1396.0, -296.0, dx - 7.0, 1404.0, -288.0, skip=('x1',)))                    # a padlock hasp on the bar
    S.add(STEEL, P.box(dx - 14.0, op0 - 9.0, FZ, dx - 7.0, op0, top, skip=('x1', 'z0')))
    S.add(STEEL, P.box(dx - 14.0, op1, FZ, dx - 7.0, op1 + 9.0, top, skip=('x1', 'z0')))
    S.add(STEEL_D, P.bevel_box(dx - 19.0, op0 - 9.0, top - 1.0, dx - 5.0, op1 + 9.0, top + 21.0, c=1.0, top=1.0))
    # the signal head on the north wall: a post plate, the head, a hood over the lens
    S.add(STEEL_D, P.box(3468.0, 1558.0, -270.0, 3492.0, Y1, -206.0, skip=('y1',)))
    S.add(BLACK, P.box(3463.0, 1560.0, -262.0, 3468.0, 1582.0, -214.0, skip=('x0',)))
    S.add(BLACK, P.box(3458.0, 1558.0, -216.0, 3468.0, 1584.0, -212.0))
    HB.put_soup(m, S, 'tun_door', 'plat_tunnel')
    B.fixture(m, 'emergency_wall', (3463.0, 1571.0, -238.0), 180.0, intensity=1.0, radius=1.0, group='emergency', bake='baked', zone='tunnel_e', layer='plat_tunnel', id='tun_signal_red')
    REPORT['door'] = {'x': dx, 'opening': [op0, op1, FZ, top], 'material': SHUTTER, 'back': 'the Car Barn (D13, barn_hall)' if BARN else 'a solid slab behind it (the depot is not built)',
                      'signal': {'origin': [3463.0, 1571.0, -238.0], 'lens': 'clk_emergency_light_solo_on (red) + its baked light'}}


# ------------------------------------------------------------------------------------------------ light
def lights(m):
    m.use('plat_tunnel')
    xs = [2520.0 + 240.0 * k for k in range(5)]
    walkway_lamps = (1, 4)
    window_lamps = (0, 2)
    for k, x in enumerate(xs):
        if k in walkway_lamps:
            B.fixture(m, 'bulkhead', (x, Y0, -258.0), 90.0, kelvin=2700, intensity=0.45, radius=1.6, group='emergency', bake='baked', zone='tunnel_e', layer='plat_tunnel', id='tun_lamp_%d' % k)
        elif k in window_lamps:
            # Faint cross-light from the cess wall catches the glazing and frames of cars 5 and 6.
            ids = B.fixture(m, 'bulkhead', (x, Y0, -240.0), 90.0, kelvin=3400, intensity=0.28, radius=1.55,
                            group='emergency', bake='baked', zone='tunnel_e', layer='plat_tunnel', id='tun_window_fill_%d' % k)
            m.update(ids[1], dir=[0.0, 0.9988, -0.05], inner=16.0, outer=40.0, shadows=True)
        else:
            B.prop(m, 'cs_cargoship_wall_light_off', (x, Y0, -258.0), yaw=180.0, layer='plat_tunnel', id='tun_lamp_%d_off' % k)
    REPORT['lights'] = {'lamps_x': xs, 'lit': [x for k, x in enumerate(xs) if k in walkway_lamps + window_lamps],
                        'kind': 'baked bulkheads: 2700 K walkway pools, 3400 K shadowed window fill', 'signal_lens': 'red, baked at the lens'}


# ------------------------------------------------------------------------------------------------ dressing
def dressing(m):
    m.use('plat_tunnel_dress')
    S = P.Soup()
    # cable runs on the south wall: a steel tray with four cables on straps, over the lamps
    S.add(STEEL, P.box(X0 + 6.0, Y0, -222.0, X1 - 24.0, Y0 + 3.5, -216.0, skip=('y0', 'x0', 'x1')))
    for k, (zz, mat) in enumerate(((-221.0, BLACK), (-219.2, BLACK), (-217.4, RED), (-215.8, STEEL_D))):
        S.add(mat, P.box(X0 + 6.0, Y0 + 3.5, zz - 0.7, X1 - 24.0, Y0 + 5.1, zz + 0.7, skip=('y0', 'x0', 'x1')))
    x = X0 + 30.0
    while x < X1 - 30.0:
        S.add(STEEL_D, P.box(x - 1.5, Y0, -226.0, x + 1.5, Y0 + 6.2, -211.0, skip=('y0',)))
        x += 64.0
    # a second, thin run on the north wall at the springing: signal cable in conduit
    S.add(STEEL_D, P.box(X0 + 6.0, Y1 - 3.0, -196.0, X1 - 24.0, Y1, -192.0, skip=('y1', 'x0', 'x1')))
    S.add(BLACK, P.box(X0 + 6.0, Y1 - 4.4, -195.0, X1 - 24.0, Y1 - 3.0, -193.0, skip=('y1', 'x0', 'x1')))
    HB.put_soup(m, S, 'tun_cables', 'plat_tunnel_dress')
    for k in range(8):                                                                   # the stock hose run on the north wall, 128 a piece
        B.prop(m, 'beacon_hose_straight_128_gray', (X0 + 76.0 + 128.0 * k, Y1 - 7.0, -218.0), yaw=0.0, layer='plat_tunnel_dress', id='tun_hose_%d' % k)
    for k, wx in enumerate((2660.0, 3180.0)):                                            # cables hang from the tray
        B.prop(m, 'hanging_wires_01_multicolored', (wx, Y0 + 8.0, -216.0), yaw=0.0, layer='plat_tunnel_dress', id='tun_wires_%d' % k)
    # on the cess: a tool box with a lantern on it, a hard hat, cones at the steps, a bucket
    B.prop(m, 'equipment_industrial_toolbox_01', (3330.0, 1238.0, CESS_Z + 0.003), yaw=90.0, layer='plat_tunnel_dress', id='tun_toolbox')
    B.fixture(m, 'lantern', (3330.0, 1238.0, CESS_Z + 11.94), 0.0, group='emergency', bake='baked', zone='tunnel_e', layer='plat_tunnel_dress', id='tun_lantern')
    B.prop(m, 'construction_hardhat', (3288.0, 1252.0, CESS_Z), yaw=30.0, layer='plat_tunnel_dress', id='tun_hardhat')
    B.prop(m, 'traffic_cone_sml_01', (2618.0, 1228.0, CESS_Z), layer='plat_tunnel_dress', id='tun_cone_0')
    B.prop(m, 'traffic_cone_sml_01', (2618.0, 1392.0, CESS_Z), layer='plat_tunnel_dress', id='tun_cone_1')
    B.prop(m, 'bucket_plastic', (3112.0, 1396.0, CESS_Z), layer='plat_tunnel_dress', id='tun_bucket')
    # track debris: rubble on the track bed's edges, a tyre, a bag (stock heaps), clear of the car footprints' lines only by being at the bed's rim
    rub = ((2470.0, 1430.0, 20.0), (2478.0, 1546.0, 100.0), (2958.0, 1431.0, 60.0), (3004.0, 1548.0, 150.0), (3412.0, 1432.0, 10.0))
    for k, (x, y, yw) in enumerate(rub):
        B.prop(m, 'debris_concrete_rubble_sm_11', (x, y, FZ + 7.6 * 1.3), yaw=yw, scale=1.3, layer='plat_tunnel_dress', id='tun_rubble_%d' % k)
    B.prop(m, 'com_junktire', (3040.0, 1560.0, FZ + 12.06), angles=[0.0, 30.0, 90.0], layer='plat_tunnel_dress', id='tun_tyre')
    # puddles and stains in the ballast and on the cess (stock decals)
    for k, (mat, x, y, z, size) in enumerate((('w/dirt_stain_water_drips_01', 2620.0, 1450.0, FZ, 90.0), ('w/dirt_water_stain_01', 2780.0, 1520.0, FZ, 120.0), ('w/dirt_water_stain_01', 3120.0, 1470.0, FZ, 100.0),
                                              ('w/asphalt_flooring_stain_01', 3300.0, 1520.0, FZ, 130.0), ('w/sdf_decal_grunge_oil_stain_01', 2700.0, 1300.0, CESS_Z, 70.0),
                                              ('w/dirt_water_stain_01', 3050.0, 1330.0, CESS_Z, 110.0), ('w/sov_scuff_marks_01', 2880.0, 1350.0, CESS_Z, 120.0), ('w/dirt_water_stain_01', 2480.0, 1280.0, FZ, 100.0))):
        B.decal(m, material=mat, at=(x, y, z), normal=(0, 0, 1), size=(size, size), rot=37.0 * k, layer='plat_tunnel_dress', id='tun_stain_%d' % k)
    REPORT['dress'] = {'cable_tray': True, 'hose_run': 8, 'rubble': len(rub), 'decals': 8}



# ------------------------------------------------------------------------------------------------ density (worker DENSITY): the maintenance crew's things, the dumped crates at the door
def density(m):
    """the tunnel's stock dressing: cable drums, tool boxes, a trolley, sleepers stacked, ballast heaps, a signal cable trough along the south wall's foot, a lamp on the cess, puddles,
    and the landing in front of the roller door with dumped crates. The cess lane (y 1268..1380) and the spawners' squares stay free; stock models with a dump, small litter without collision"""
    import random
    import plat_density as PD
    import fare_hall as F
    import hall_dress as HD
    rng = random.Random(1984)
    m.use('plat_tunnel_dress')
    n = [0]
    placed = []

    def at(model, x, y, z=CESS_Z, yaw=None, scale=1.0, clip=False):
        p = F.PARTS[model]
        mn, mx = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
        r = 0.4 * max(mx[0] - mn[0], mx[1] - mn[1])
        yw = rng.uniform(0, 360) if yaw is None else yaw
        zz = z - (mn[2] if mn[2] < -0.3 else 0.0)
        dx0, dx1, dy0, dy1 = HD._rot(mn, mx, yw)
        c = None                                                      # no collision on the tunnel's dressing: r2 with clip boxes raised DROP_ONLY_REGION (error) on the cess
        n[0] += 1
        placed.append((x, y, r))
        return B.prop(m, model, (round(x - (dx0 + dx1) / 2.0, 2), round(y - (dy0 + dy1) / 2.0, 2), round(zz, 2)), yaw=yw, scale=scale, clip=c, layer='plat_tunnel_dress', id=nid('tun_dn'))

    def free(x, y, r):
        return not any((x - a) ** 2 + (y - b) ** 2 < (r + c) ** 2 for a, b, c in placed)

    def drop(pool, x, y, spread, k, z=CESS_Z, box=None, **kw):
        for _ in range(k):
            for _t in range(14):
                px, py = x + rng.gauss(0, spread), y + rng.gauss(0, spread * 0.6)
                if box and not (box[0] <= px <= box[2] and box[1] <= py <= box[3]):
                    continue
                mdl = pool if isinstance(pool, str) else rng.choice(pool)
                p = F.PARTS[mdl]
                r = 0.4 * max(p['maxs'][0] - p['mins'][0], p['maxs'][1] - p['mins'][1])
                if free(px, py, r * 0.7):
                    at(mdl, px, py, z=z, **kw)
                    break
    cess_box = (CESS_X0 + 8.0, Y0 + 6.0, X1 - 30.0, 1262.0)         # the south wall's foot band of the cess, clear of the walk lane (y 1268..1380)
    for k in range(5):                                               # the signal cable trough: stock hose lengths along the wall's foot, 128 each
        at('beacon_hose_straight_128_gray', 2680.0 + 128.0 * k + rng.uniform(-6, 6), 1224.0 + rng.uniform(-2, 3), z=CESS_Z + 0.2, yaw=rng.uniform(-3, 3))
    for x in (3000.0, 3290.0):                                       # lengths left loose at the lane's edge
        at('beacon_hose_straight_128_gray', x, 1254.0, z=CESS_Z + 0.2, yaw=rng.uniform(-14, 14))
    for x, y in ((2652.0, 1236.0), (2996.0, 1236.0), (3200.0, 1240.0)):  # cable drums
        at('cable_spool_pmars_01', x, y, yaw=rng.uniform(0, 360), clip=True)
    for x, y in ((2790.0, 1244.0), (3120.0, 1244.0)):
        at('wire_spool_02', x, y, yaw=rng.uniform(0, 360), clip=True)
    for mdl, x, y in (('equipment_industrial_toolbox_01', 2742.0, 1236.0), ('toolbox_small01_iw6', 3066.0, 1232.0), ('dns_toolbox_small_iw6', 2858.0, 1230.0), ('toolbox_small01_iw6', 3262.0, 1234.0)):
        at(mdl, x, y, yaw=rng.uniform(0, 360))
    at('crr_industrial_cart_sm', 2950.0, 1246.0, yaw=88.0, clip=True)           # a trolley left on the cess
    at('equipment_moving_dolly_01', 3200.0, 1296.0, yaw=200.0)
    for sx, sy in ((2610.0, 1238.0), (3320.0, 1236.0)):              # sleepers stacked: 3 layers of 3, two stacks against the wall
        for lv in range(3):
            for j in range(3 - (lv == 2)):
                at('building_support_wood_beam', sx + rng.uniform(-3, 3), sy - 16.0 + 15.0 * j + rng.uniform(-1, 1), z=CESS_Z + 13.0 * lv, yaw=rng.uniform(-3, 3) + (0.0 if lv % 2 == 0 else 2.0))
        placed.append((sx, sy, 56.0))
    drop(PD.RUBBLE, 2760.0, 1226.0, 90.0, 9, box=cess_box)           # ballast heaps and spilt chunks, tools and litter the crew left
    drop(PD.RUBBLE, 3160.0, 1226.0, 90.0, 8, box=cess_box)
    drop(PD.BEAM, 2900.0, 1232.0, 160.0, 4, box=cess_box)
    drop(PD.CUP + PD.SMOKE + PD.SNACK, 3000.0, 1250.0, 120.0, 9, box=(CESS_X0, Y0 + 6.0, X1 - 30.0, 1300.0))
    drop(PD.PAPER, 2900.0, 1280.0, 170.0, 8, box=(CESS_X0, 1230.0, X1 - 30.0, 1380.0))
    drop(['equipment_aid_tool_bag_01', 'zmb_bucket_01_rusty', 'bucket_plastic'], 3050.0, 1244.0, 160.0, 4, box=cess_box)
    for x, y in ((2590.0, 1380.0), (2700.0, 1384.0), (3380.0, 1384.0)):    # cones at the kerb
        at('traffic_cone_sml_01', x, y, yaw=0.0)
    at('zmb_lantern', 2812.0, 1262.0, yaw=0.0)                         # a lamp on the cess: a stock lantern, lit (baked, as the one by the door)
    B.fixture(m, 'lantern', (2812.0, 1262.0, CESS_Z + 11.94), 0.0, group='emergency', bake='baked', zone='tunnel_e', layer='plat_tunnel_dress', id='tun_lantern_2')
    for x in range(2480, 3380, 90):                                  # the track bed's rim: debris spilt by the cars (clear of the cars' footprints)
        y = rng.choice((1427.0, 1427.0, 1551.0))
        drop(PD.RUBBLE + PD.PAPER, x + rng.uniform(-20, 20), y, 8.0, 1, z=FZ + 0.4, box=(2420.0, 1424.0, 3390.0, 1432.0) if y < 1500.0 else (2420.0, 1547.0, 3390.0, 1556.0))
    for k, (mat, x, y, z, size) in enumerate((('w/dirt_stain_water_drips_01', 2840.0, 1320.0, CESS_Z, 80.0), ('w/dirt_water_stain_01', 3190.0, 1340.0, CESS_Z, 90.0), ('w/sdf_decal_grunge_oil_stain_01', 2960.0, 1290.0, CESS_Z, 60.0),
                                              ('w/dirt_water_stain_01', 2700.0, 1330.0, CESS_Z, 110.0), ('w/dirt_water_stain_01', 3330.0, 1290.0, CESS_Z, 70.0), ('w/dirt_water_stain_01', 3440.0, 1390.0, CESS_Z, 80.0))):
        B.decal(m, material=mat, at=(x, y, z), normal=(0, 0, 1), size=(size, size * 0.8), rot=53.0 * k, layer='plat_tunnel_dress', id='tun_puddle_%d' % k)
    # the landing: dumped crates, pallets, barrels and boxes in front of the roller door; the spawners' squares and the lane to the door stay free
    for (bx, by, spr, k) in ((3425.0, 1566.0, 18.0, 9), (3452.0, 1412.0, 14.0, 7), (3470.0, 1232.0, 18.0, 8), (3418.0, 1424.0, 12.0, 4)):
        for _ in range(k):
            for _t in range(16):
                px, py = bx + rng.gauss(0, spr), by + rng.gauss(0, spr)
                mdl = rng.choice(PD.CRATE + PD.BOX + ['com_pallet', 'com_barrel_black', 'com_barrel_tan_rust', 'p7_crate_wood_01_tall', 'com_pallet_2'])
                p = F.PARTS[mdl]
                r = 0.4 * max(p['maxs'][0] - p['mins'][0], p['maxs'][1] - p['mins'][1])
                if not (LAND_X0 + 10.0 <= px <= DOOR_X - 24.0 and 1222.0 <= py <= Y1 - 6.0):
                    continue
                if (px - 3455.0) ** 2 + (py - 1500.0) ** 2 < 115.0 ** 2 or (px - 3440.0) ** 2 + (py - 1290.0) ** 2 < 90.0 ** 2 or (1262.0 < py < 1320.0 and px > 3400.0) or (BARN and 1230.0 < py < 1570.0 and px > 3390.0):
                    continue
                if free(px, py, r * 0.8):
                    at(mdl, px, py, clip=p['maxs'][2] > 14.0)
                    break
    drop(PD.PAPER + PD.CUP, 3440.0, 1560.0, 30.0, 4, box=(3400.0, 1562.0 if BARN else 1540.0, 3486.0, 1580.0))
    REPORT['density'] = {'props': n[0], 'lamp': 'tun_lantern_2 (baked) + zmb_lantern at (2812, 1262)'}


def party_spill(m):
    """LP-tunnel_e: the Rollers got off in a hurry at the door bay of car 6 (the bay faces the cess, x 3205..3293): a gala stanchion pair at the cess edge and street shoes shed on the cess
    (card plat_east: stanchions before car 6 beside the shoes). Render only, nothing on the walking line."""
    m.use('plat_tunnel_dress')
    for k, x in enumerate((3196.0, 3302.0)):
        B.prop(m, 'queue_pole_iw6', (x, 1398.0, CESS_Z), layer='plat_tunnel_dress', id='tun_party_pole_%d' % k)
    B.prop(m, 'queue_pole_rope_b_iw6', (3199.0, 1398.0, CESS_Z + 31.0), yaw=0.0, scale=round((3302.0 - 3196.0 - 6.0) / 44.0, 3), layer='plat_tunnel_dress', id='tun_party_rope')
    for k, (x, y, yw) in enumerate(((3224.0, 1380.0, 70.0), (3232.0, 1366.0, 255.0), (3262.0, 1372.0, 110.0), (3270.0, 1352.0, 20.0), (3250.0, 1330.0, 200.0), (3288.0, 1384.0, 310.0))):
        B.prop(m, 'p7_54i_gear_shoes', (x, y, CESS_Z), yaw=yw, layer='plat_tunnel_dress', id='tun_party_shoes_%d' % k)


# ------------------------------------------------------------------------------------------------ gameplay
def spawners(m):
    m.use('plat_tunnel_gameplay')
    S = P.Soup()
    ids = []
    # the cess spawn: rubble and cut cable at the door's foot, the dark of the depot behind it
    if not BARN:      # in the doorway of D13 once the Barn stands behind it
        B.prop(m, 'debris_concrete_rubble_sm_11', (3472.0, 1262.0, CESS_Z + 7.6 * 1.6), yaw=70.0, scale=1.6, layer='plat_tunnel_gameplay', id='tun_spawn_cess_rubble_0')
    if not BARN:      # in the doorway of D13 once the Barn stands behind it
        B.prop(m, 'debris_concrete_rubble_sm_11', (3480.0, 1318.0, CESS_Z + 7.6 * 1.3), yaw=190.0, scale=1.3, layer='plat_tunnel_gameplay', id='tun_spawn_cess_rubble_1')
    if not BARN:      # in the doorway of D13 once the Barn stands behind it
        B.prop(m, 'hanging_wires_01_multicolored', (3484.0, 1290.0, -150.0), yaw=0.0, layer='plat_tunnel_gameplay', id='tun_spawn_cess_wires')
    ids.append(B.spawner(m, (3440.0, 1290.0, CESS_Z), 180.0, layer='plat_tunnel_gameplay', id='tun_spawn_cess'))
    # the track-bed spawn: ballast heaps and a torn bag against the door
    if not BARN:      # in the doorway of D13 once the Barn stands behind it
        B.prop(m, 'debris_concrete_rubble_sm_11', (3476.0, 1452.0, CESS_Z + 7.6 * 1.8), yaw=20.0, scale=1.8, layer='plat_tunnel_gameplay', id='tun_spawn_bed_rubble_0')
    if not BARN:      # in the doorway of D13 once the Barn stands behind it
        B.prop(m, 'debris_concrete_rubble_sm_11', (3478.0, 1524.0, CESS_Z + 7.6 * 1.6), yaw=250.0, scale=1.6, layer='plat_tunnel_gameplay', id='tun_spawn_bed_rubble_1')
    if not BARN:      # in the doorway of D13 once the Barn stands behind it
        B.prop(m, 'com_trashbag2_black', (3470.0, 1560.0, CESS_Z), yaw=40.0, layer='plat_tunnel_gameplay', id='tun_spawn_bed_bag')
    if not BARN:      # in the doorway of D13 once the Barn stands behind it
        B.prop(m, 'hanging_wires_01_multicolored', (3484.0, 1488.0, -150.0), yaw=0.0, layer='plat_tunnel_gameplay', id='tun_spawn_bed_wires')
    ids.append(B.spawner(m, (3455.0, 1500.0, CESS_Z), 270.0, layer='plat_tunnel_gameplay', id='tun_spawn_bed'))
    # the wall vent on the cess wall at x 2900: a black frame, the stock vent grille, two bars; the floor point 48 out on the cess
    x, zb, zt = 2900.0, CESS_Z + 6.0, CESS_Z + 46.0
    S.add(BLACK, P.bevel_box(x - 34.0, Y0, zb - 3.0, x + 34.0, Y0 + 2.4, zt + 3.0, c=0.4, top=0.4))
    S.add('w/metal_vent_02', P.quad((x - 30.0, Y0 + 2.6, zb), (x + 30.0, Y0 + 2.6, zb), (x + 30.0, Y0 + 2.6, zt), (x - 30.0, Y0 + 2.6, zt)))
    for xx in (x - 31.0, x + 31.0):
        S.add(STEEL, P.box(xx - 1.0, Y0 + 2.4, zb - 3.0, xx + 1.0, Y0 + 3.2, zt + 3.0))
    HB.put_soup(m, S, 'tun_vent_src', 'plat_tunnel_gameplay')
    ids.append(B.spawner(m, (x, Y0 + 48.0, CESS_Z), 90.0, kind='wall', layer='plat_tunnel_gameplay', id='tun_spawn_vent'))
    REPORT['spawners'] = {'ids': ids, 'cess': [3440.0, 1290.0, CESS_Z], 'bed': [3455.0, 1500.0, CESS_Z], 'vent': [x, Y0 + 48.0, CESS_Z]}


CAMS = [('tunnel_mouth', (2200.0, 1300.0, -322.0), 0.0, 0.0),          # from the pit, eye height, into the tunnel
        ('tunnel_cess', (2610.0, 1311.0, -258.0), 0.0, 1.0),           # on the cess at its steps, looking east
        ('tunnel_door', (3040.0, 1250.0, -258.0), 14.0, 3.0),          # stepped back, 15 degrees off the axis: the landing, the cess edge and car 6's end
        ('tunnel_landing', (2640.0, 1335.0, -258.0), 4.0, 2.0)]        # on the cess at x 2700, looking east to the landing


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    _kit(m)
    m.use('plat_tunnel')
    remove_old(m)
    close_well_e(m)
    B.zone(m, 'tunnel_e', [X0, 1200.0, -400.0, X1 + (20.0 if BARN else 0.0), 1600.0, -80.0], probe=[0.34, 0.36, 0.35, 0.6], layer='plat_tunnel', id='zone_tunnel_e')
    B.link(m, 'platform_a', 'tunnel_e', layer='plat_tunnel', id='link_platform_a_tunnel_e')
    B.marker(m, 'zone_vision', (3000.0, 1300.0, -380.0), name='cp_zmb_ghost_path', layer='plat_tunnel', id='zone_vision_plat_tunnel_e')       # the `plat` section vision (zone_visions.SECTIONS)
    # minute 23:57 (modules/egg.gsc): the crown stencil on car 6 (the Party Car, origin x 3135.5), door side (south, y 1421 = 1488 - 66.5 - 0.5), beside the door bay (car-local x -158..-70)
    B.marker(m, 'egg_crown', (3330.0, 1421.0, -226.0), name='car6_crown', yaw=270.0, layer='plat_tunnel', id='plat_marker_egg_crown')
    lining(m)
    floor_and_solids(m)
    cess(m)
    door(m)
    lights(m)
    dressing(m)
    density(m)
    party_spill(m)
    spawners(m)
    m.use('plat_cams')
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in CAMS]
    return {'layers': list(LAYERS), 'report': REPORT}
