r"""esc_hall: the Escalator Hall (bible zone 3) as shell, three lanes, landings, stepped soffit (worker E1, 29 Nov 2026; docs/station-zero/redesign/E1-ESCALATOR-HALL.md).

    called by station_doc.build after fare_hall.build:  esc_hall.build(m)

Inner faces: west x -784, east x -216, top y 3184 (the base's wall with D3), foot y 2416 (Platform A's wall with the arch, widened here). Floor 0 falling to -320.
The flight is three stock stair constructions (B.stair: step solids, the exporter adds the clip ramp sheet over the nosings) at the stock escalator slope 2:3
(rise 8, run 12, 40 steps = 480): west escalator, stair, east escalator, with sloped dividers between.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import hall_body as HB  # noqa: E402

XW, XE = -784.0, -216.0          # inner faces
Y_FOOT, Y_TOP = 2400.0, 3192.0
Z_FOOT = -320.0
RISE, RUN, STEPS = 8.0, float(os.environ.get('E1_RUN', '16')), 40
Y_F0 = float(os.environ.get('E1_F0', '2480'))                    # first riser (the floor in front of it is the foot landing)
Y_F1 = Y_F0 + RUN * STEPS        # 3040: the top tread, the top landing starts
LANES = {'esc_w': (-784.0, -656.0), 'stair': (-656.0, -344.0), 'esc_e': (-344.0, -216.0)}
DIVS = {'div_w': (-662.0, -650.0), 'div_e': (-350.0, -338.0)}      # balustrades standing ON the treads between the lanes (the steps are contiguous)
REPORT = {}
MAT = {'tile': 'w/dt_tile_ceramic_white', 'tile_dmg': 'w/dt_tile_ceramic_white_dmg', 'floor': 'w/stone_marble_tile_checker_01', 'slab': 'w/plaster_wall_04_grey_dark_02', 'esc': 'w/metal_trim_ribbed_01',
       'stair': 'w/concrete_trim_stairs_01_light', 'steel': 'w/metal_painted_grey_03', 'dark': 'w/fac_tile_black_01', 'chrome': 'w/metal_chrome_trim_03',
       'orange': 'w/ceramic_tile_01_orange', 'brass': 'w/metal_chrome_trim_03', 'hazard': 'w/metal_painted_scratched_yellow', 'ceil': 'w/sz_arcade_ceiling',
       'black': 'w/metal_painted_01_black'}
SOUP = None
ALC_Y0, ALC_Y1, ALC_Z0, ALC_Z1 = 2754.0, 2834.0, -170.0, -50.0      # the opening of the locked side stair in the east wall


def zf(y):
    """the tread height of the lanes at y (the nosing line), -320 at the first riser"""
    return Z_FOOT + (y - Y_F0) * RISE / RUN


def shell(m):
    m.use('esc_shell')
    B.replace(m, box=[-810.0, 2417.0, -345.0, -390.0, 3183.0, 330.0], what=['render', 'collision', 'nav', 'props'], id='esc_old_inside')
    B.floor(m, [XW, Y_FOOT, XE, Y_F0], Z_FOOT, MAT['floor'], id='esc_floor_foot')
    B.floor(m, [XW, Y_F1, -400.0, 3184.0], 0.0, MAT['floor'], id='esc_floor_top_w')      # the base's wall (3184..3192, D3 in it) stands on the west part
    B.floor(m, [-400.0, Y_F1, XE, Y_TOP], 0.0, MAT['floor'], id='esc_floor_top_e')
    B.wall(m, [XW - 16.0, 2416.0, Z_FOOT - 8.0, XW, 3184.0, 330.0], MAT['tile'], axis='y', id='esc_wall_w')
    B.wall(m, [XE, 2416.0, Z_FOOT - 8.0, XE + 16.0, 3200.0, 330.0], MAT['tile'], axis='y', openings=[(ALC_Y0, ALC_Y1, ALC_Z0, ALC_Z1)], id='esc_wall_e')
    # the base's north wall (3184..3192, D3 in it) is not a layer solid: its collision twin lets the cell-near-solid rule see it
    B.wall(m, [XW - 16.0, 3184.0, -8.0, -400.0, 3192.0, 330.0], MAT['tile'], axis='x', openings=[(-696.0, -504.0, 0.0, 224.0)], mode='collision', id='esc_wall_n_west_clip')
    B.wall(m, [-416.0, 3192.0, -8.0, XE + 16.0, 3200.0, 330.0], MAT['tile'], axis='x', id='esc_wall_n_east')
    # Platform A's wall: the arch is widened to the hall's width (a clean cut in the stock construction)
    B.doorway(m, [XW, 2400.0, Z_FOOT, XE, 2416.0, -64.0], MAT['tile'], id='esc_foot_doorway')


def zc(y):
    """the floor under y: -320 on the foot landing, the tread line on the flight, 0 on the top landing"""
    return max(Z_FOOT, min(0.0, zf(y)))


def course(x_wall, sgn, off0, off1, mat, depth=1.8, ya=None, yb=None):
    """a wall course (render only) between two heights above the floor, following the slope: x_wall is the wall's inner face, sgn +1 (west wall) or -1 (east wall)"""
    ya = Y_FOOT + 16.0 if ya is None else ya
    yb = 3184.0 if yb is None else yb
    xa, xb = (x_wall, x_wall + depth) if sgn > 0 else (x_wall - depth, x_wall)
    cuts = [ya] + [c for c in (Y_F0, Y_F1) if ya < c < yb] + [yb]
    for a, b in zip(cuts, cuts[1:]):
        za, zb = zc(a), zc(b)
        pts = [(a, za + off0), (b, zb + off0), (b, zb + off1), (a, za + off1)]
        SOUP.add(mat, _prism(xa, xb, pts))


def wall_dress(m):
    """the Fare Hall's wall treatment: stock layered tile face with its grime, a skirting, a charcoal dado with a brass cap, the orange band at shoulder height, white tile above"""
    m.use('esc_shell')
    foot = {'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 52.0, 'layer': 1}], 'z0': 0.0}
    nseg = int(round((Y_F1 - Y_F0) / 80.0))
    segs = [(Y_FOOT + 16.0, Y_F0)] + [(Y_F0 + (Y_F1 - Y_F0) / nseg * j, Y_F0 + (Y_F1 - Y_F0) / nseg * (j + 1)) for j in range(nseg)] + [(Y_F1, 3184.0)]
    k = 0
    for ya, yb in segs:
        z0 = zc(ya) - 8.0
        zp = zc(yb) + 70.0 if ya >= Y_F0 and yb <= Y_F1 else zc(ya)
        west = P.wall_face('y', XW + 0.6, ya, yb, z0, 330.0, +1)
        east = P.wall_face('y', XE - 0.6, ya, yb, z0, 330.0, -1, openings=[(max(ALC_Y0, ya), min(ALC_Y1, yb), ALC_Z0, ALC_Z1)] if (ya < ALC_Y1 and yb > ALC_Y0) else ())
        HB.put(m, HB.WALL_FIELD, west + east, 'esc_walls_render_%d' % k, layer='esc_shell', blend=dict(foot, z0=zp))
        k += 1
    north_w = P.wall_face('x', 3183.4, XW, -416.0, 0.0, 330.0, -1, openings=[(-696.0, -504.0, 0.0, 224.0)])
    north_e = P.wall_face('x', 3191.4, -416.0, XE, 0.0, 330.0, -1)
    HB.put(m, HB.WALL_FIELD, north_w + north_e, 'esc_walls_render_n', layer='esc_shell', blend=dict(foot, z0=0.0))
    for xw, sg in ((XW, 1.0), (XE, -1.0)):
        course(xw, sg, 0.0, 10.0, MAT['dark'], depth=2.0)                  # skirting
        course(xw, sg, 10.0, 78.0, MAT['dark'], depth=1.8)                 # charcoal dado
        course(xw, sg, 78.0, 82.0, MAT['brass'], depth=2.4)                # brass cap
        course(xw, sg, 84.0, 100.0, MAT['orange'], depth=1.4)              # the orange band
    for pl, a0, a1, sg in ((3183.4, XW, -416.0, 1), (3191.4, -416.0, XE, 1)):          # the top wall (D3 stays open, 12 each side)
        for lo, hi, mat, d in ((0.0, 10.0, MAT['dark'], 2.0), (10.0, 78.0, MAT['dark'], 1.8), (78.0, 82.0, MAT['brass'], 2.4), (84.0, 100.0, MAT['orange'], 1.4)):
            for ra, rb in HB.spans(a0, a1, [(-708.0, -492.0)] if a0 < -500 < a1 else []):
                SOUP.add(mat, P.bevel_box(ra, pl - d, lo, rb, pl, hi, c=0.2, top=0.2))


def flight(m):
    m.use('esc_flight')
    for tag, (x0, x1) in LANES.items():
        xc, w = (x0 + x1) / 2.0, x1 - x0
        B.stair(m, (xc, Y_F0, Z_FOOT), 90.0, STEPS, RISE, RUN, 'w/rubber_trim_black', width=w, name='esc_' + tag, id='esc_flight_' + tag)
    # treads (E4): one texture repeat of 16 x 16 per tread (explicit coordinates: the exporter's projection stretched the stripes along the run), a dark riser under each nosing
    for tag, (x0, x1) in LANES.items():
        tris, uvs = [], []
        U = (x1 - x0) / 16.0
        mat = MAT['stair'] if tag == 'stair' else MAT['esc']
        for kk in range(STEPS):
            ys = Y_F0 + RUN * kk
            zt = Z_FOOT + RISE * (kk + 1) + 0.25
            t = P.quad((x0, ys, zt), (x1, ys, zt), (x1, ys + RUN, zt), (x0, ys + RUN, zt))
            tris += t
            uvs += [[[0.0, 0.0], [U, 0.0], [U, 1.0]], [[0.0, 0.0], [U, 1.0], [0.0, 1.0]]]
            zl = Z_FOOT + RISE * kk
            for q in (P.quad((x0, ys - 0.2, zl), (x0, ys - 0.2, zt), (x1, ys - 0.2, zt), (x1, ys - 0.2, zl)), P.quad((x1, ys - 0.2, zl), (x1, ys - 0.2, zt), (x0, ys - 0.2, zt), (x0, ys - 0.2, zl))):
                SOUP.add('w/rubber_trim_black', q)
        B.mesh(m, mat, tris=tris, uvs=uvs, mode='render', layer='esc_flight', id='esc_treads_' + tag)
    # nosings: a yellow safety edge on every tread of the stair, the yellow demarcation along both sides of each escalator step (render only)
    for kk in range(STEPS):
        ys = Y_F0 + RUN * kk
        zt = Z_FOOT + RISE * (kk + 1)
        SOUP.add(MAT['hazard'], P.bevel_box(LANES['stair'][0] + 8.0, ys, zt - 0.2, LANES['stair'][1] - 8.0, ys + 2.4, zt + 0.5, c=0.2, top=0.2))
        SOUP.add(MAT['dark'], P.bevel_box(LANES['stair'][0] + 8.0, ys + 2.4, zt - 0.2, LANES['stair'][1] - 8.0, ys + 3.4, zt + 0.3, c=0.1, top=0.1))
        for tag in ('esc_w', 'esc_e'):
            x0, x1 = LANES[tag]
            for xa, xb in ((x0 + 10.0, x0 + 13.0), (x1 - 13.0, x1 - 10.0)):
                SOUP.add(MAT['hazard'], P.bevel_box(xa, ys + 0.5, zt - 0.2, xb, ys + RUN - 0.5, zt + 0.35, c=0.1, top=0.1))
    # dividers: sloped solid walls between the lanes, 40 above the tread line
    for tag in ('div_w', 'div_e'):
        x0, x1 = DIVS[tag]
        ya, yb = Y_F0 + 112.0, Y_F1 - 112.0      # shorter than the flight: the lanes meet at both ends and the route's corners stay clear of the divider
        za, zb = zf(ya) - 0.0, zf(yb)
        top = 40.0
        pts = [(ya, zf(ya) - 2.0), (yb, zf(yb) - 2.0), (yb, zb + top), (ya, za + top)]
        SOUP.add(MAT['steel'], _prism(x0, x1, pts))
        B.mesh(m, MAT['steel'], tris=_prism(x0, x1, pts), mode='collision', layer='esc_flight', id='esc_%s_clip' % tag)


def _prism(x0, x1, pts):
    """a convex profile in (y, z) extruded from x0 to x1"""
    A = [(x0, p[0], p[1]) for p in pts]
    Bq = [(x1, p[0], p[1]) for p in pts]
    tris = P.quad(*A) + P.quad(*Bq)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        tris += P.quad(A[i], A[j], Bq[j], Bq[i])
    return P._outward(tris, [sum(p[k] for p in A + Bq) / (2 * n) for k in range(3)])


def soffit(m):
    """the stepped tiled barrel: slabs following the slope, rising toward the top landing; each slab 60 thick so the risers close"""
    m.use('esc_shell')
    levels = [(Y_FOOT, Y_F0, -56.0)]
    nseg = int(round((Y_F1 - Y_F0) / 80.0))
    for j in range(nseg):
        ya = Y_F0 + (Y_F1 - Y_F0) / nseg * j
        yb = Y_F0 + (Y_F1 - Y_F0) / nseg * (j + 1)
        levels.append((ya, yb, zf(yb) + 232.0))
    levels.append((Y_F1, Y_TOP, 300.0))
    for k, (ya, yb, z) in enumerate(levels):
        B.ceiling(m, [XW, ya, XE, yb], z, MAT['tile_dmg'] if k % 3 == 1 else MAT['tile'], thick=8.0, mode='render', id='esc_soffit_%d' % k)
        if k:                                                    # the riser between two levels: a face wall hanging from the higher slab to the lower
            zl = levels[k - 1][2]
            if z > zl:
                B.box(m, [XW, ya - 4.0, zl, XE, ya + 4.0, z + 8.0], MAT['tile_dmg'], mode='render', id='esc_soffit_riser_%d' % k)
    B.ceiling(m, [XW, Y_FOOT, XE, Y_TOP], 330.0, MAT['tile'], thick=8.0, mode='collision', id='esc_ceiling_clip')
    B.ceiling(m, [XW - 16.0, Y_FOOT, XE + 16.0, Y_TOP + 8.0], 342.0, MAT['slab'], thick=8.0, mode='render', id='esc_roof_cap')      # E3: light-tight above the stepped soffit (blue bands on the walls = sky light through the soffit's ceiling material)   # the soffit is drawn only: the stair check reads upward faces under 80 above the top tread as floors
    REPORT['soffit'] = [round(l[2], 1) for l in levels]


def gameplay(m):
    m.use('esc_gameplay')
    B.zone(m, 'esc_east', [-400.0, 2400.0, -336.0, -200.0, 3200.0, 304.0], probe=[0.712, 0.700, 0.575, 0.60])      # E5: the west half's room colour (stair_a); the default (0.9, 0.9, 0.95) is a cool white
    B.link(m, 'stair_a', 'esc_east')


def cameras(m):
    m.use('esc_cams')
    cams = [('esc_top', (-500.0, 3158.0, 62.0), 270.0, 12.0), ('esc_land_w', (-600.0, 3158.0, 62.0), 248.0, 10.0), ('esc_land_e', (-400.0, 3158.0, 62.0), 292.0, 10.0),
            ('esc_mid_west', (-720.0, 2900.0, zf(2900.0) + 62.0), 270.0, 8.0), ('esc_mid_down', (-500.0, 2900.0, zf(2900.0) + 62.0), 270.0, 14.0),
            ('esc_ad_wall', (-700.0, 3000.0, zf(3000.0) + 62.0), 345.0, 4.0), ('esc_booth', (-380.0, 2794.0, zf(2794.0) + 62.0), 0.0, 0.0),
            ('esc_foot_up', (-420.0, 2434.0, -262.0), 78.0, -9.0), ('esc_foot_lmg', (-420.0, 2520.0, -262.0), 336.7, -12.0), ('esc_stair_up', (-500.0, 2780.0, zf(2780.0) + 62.0), 90.0, -8.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    global SOUP
    SOUP = P.Soup()
    for ly in ('esc_shell', 'esc_flight', 'esc_dress', 'esc_lights', 'esc_gameplay', 'esc_cams'):
        m.add_layer(ly)
    shell(m)
    flight(m)
    soffit(m)
    wall_dress(m)
    gameplay(m)
    import esc_dress
    esc_dress.build(sys.modules[__name__], m)
    cameras(m)
    REPORT['trim_meshes'] = HB.put_soup(m, SOUP, 'esc_trim', layer='esc_shell')
    return {'layers': ['esc_shell', 'esc_flight', 'esc_dress', 'esc_lights', 'esc_gameplay', 'esc_cams'], 'report': REPORT}
