r"""fare_hall: the Fare Hall (bible zone 2) as architecture, joinery, dressing and light (worker F1, 29 Nov 2026; docs/station-zero/redesign/F1-FARE-HALL.md).

    called by station_doc.build after l2_lights.apply:  fare_hall.build(m, arcade_shell_module)

The hall is x -1200..1000, y 3200..4600, floor 0, slab 320 (inner faces: west -1200 shared with the Arcade, south 3200 the base's wall, east 984, north 4584).
It replaces the old generator room (box replaces below) and is built the way the Arcade is: layered stock tile faces with painted wear, bevelled courses, columns and
girders as authored meshes in stock materials, stock models from the donor kits for everything that exists, authored meshes where nothing fits.
The base's gameplay rows stay (starts, the two perk machines, the wheel, the old spawners): the architecture is built around them (three piers at x 406..480).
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
import shellgeo as G  # noqa: E402
import hall_body as HB  # noqa: E402
import hall_dress as HD  # noqa: E402
import hall_dress_r9 as R9  # noqa: E402

PARTS = dict(HD.PARTS)
PARTS.update(R9.R9)
PARTS.update(json.load(open(os.path.join(HERE, 'parts_fare.json'), encoding='utf-8')))
ART = r'C:\studio-data\sz\film\art\fare'

X0, X1, Y0, Y1, H = -1200.0, 1000.0, 3200.0, 4600.0, 320.0
WT = 16.0
XW, XE, YS, YN = X0, X1 - WT, Y0, Y1 - WT
D3 = (-696.0, -504.0, 0.0, 224.0)          # south wall, the base's door (y 3200)
D6 = (3216.0, 3392.0, 0.0, 224.0)          # west wall, the base's door to the Breach
D4 = (3804.0, 3996.0, 0.0, 224.0)          # west wall, the Arcade's door
D1 = (-304.0, 112.0, 0.0, 232.0)           # north wall: the entrance to the Cordon (closed here)
D5 = (3700.0, 3892.0, 0.0, 224.0)
AWIN = (3900.0, 4100.0, 150.0, 262.0)      # the Announcer's window through the east wall          # east wall: the Transit Police Post's counter door (closed here)
COL_X = [180.0]                                   # F4: the bible's three columns, in one line (x 180, y 3560 / 3880 / 4200), 72 square, to the raised middle bay
COL_Y = (3560.0, 3880.0, 4200.0)
BEAM = (315.0, 315.0)                              # where the fixtures hang: the underside of the panel ceiling
BAY = (-440.0, 3380.0, 400.0, 4440.0)               # the raised middle bay: x0, y0, x1, y1
RZ = 404.0                                         # its ceiling
PIERS = [(3300.0, 70.0), (3750.0, 62.0), (4200.0, 62.0)]        # y centre, half width: wheel, Baker's Dozens, Double Takes (the base's rows, x 382, front facing west)
PIER_X0, PIER_X1 = 406.0, 484.0
REPORT = {}

MAT = {
    'tile': 'w/dt_tile_ceramic_white', 'tile_dmg': 'w/dt_tile_ceramic_white_dmg', 'dark': 'w/fac_tile_black_01', 'floor': 'w/stone_marble_tile_checker_01',
    'slab': 'w/plaster_wall_04_grey_dark_02', 'chrome': 'w/metal_chrome_trim_03', 'brass': 'w/metal_chrome_trim_03', 'girder': 'w/metal_painted_02_dark',
    'trim': 'w/frag_metal_trim_gray', 'black': 'w/metal_painted_01_black', 'cream': 'w/metal_panel_painted_01_white', 'alu': 'w/metal_aluminum_brushed_clearcoat',
    'glass': 'w/glass_clear_generic_01', 'wood': 'w/wood_antique_flat_trim_darkbrown_01', 'wood2': 'w/wood_antique_panel_trim_01', 'red': 'w/plastic_wall_plain_red_01',
    'steel': 'w/metal_painted_grey_03', 'steel2': 'w/metal_painted_04', 'rubber': 'w/rubber_trim_black', 'shutter': 'w/cp_disco_metal_door_rollup_01',
    'plaster': 'w/plaster_wall_04_grey', 'cloth': 'w/plastic_wall_plain_red_01', 'white': 'w/plaster_wall_04_white', 'vent': 'w/metal_vent_02',
    'hazard': 'w/metal_painted_scratched_yellow', 'orange': 'w/ceramic_tile_01_orange', 'ceil': 'w/sz_arcade_ceiling', 'ceil_stain': 'w/sz_arcade_ceiling_stain',
    'panel_on': 'w/emissive_light_panel_white', 'panel_off': 'w/plastic_wall_panel_light_02_off', 'tbar': 'w/metal_aluminum_trim_03', 'runner': 'w/plastic_wall_plain_red_01', 'green': 'w/zmb_brushed_metal_01_blue',
}
SOUP = None
_N = {}
FLOOR_BLEND = os.environ.get('F2_FLOOR', '')         # stock layered floor of cp_disco: a glossy checkered linoleum + wet stain layer (blend_catalog: linoleum_floor_glossy_checkered_black + concrete_stain_01_dec_wet)


def nid(p):
    _N[p] = _N.get(p, 0) + 1
    return '%s_%d' % (p, _N[p])


def rbox(box, mat, c=None):
    x0, y0, z0, x1, y1, z1 = box
    t = min(x1 - x0, y1 - y0, z1 - z0)
    SOUP.add(mat, P.box(*box) if t < 2.4 else P.bevel_box(x0, y0, z0, x1, y1, z1, c=c or min(0.8, t / 3.0), top=c or min(0.8, t / 3.0)))


def solid(m, box, mat, clip_h=None, id=None, layer='fare_joinery', c=None):
    """a bevelled render solid with its own invisible collision box (the Arcade's way: a render mesh never carries collision)"""
    rbox(box, mat, c)
    B.clip(m, [box[0], box[1], box[2], box[3], box[4], clip_h or box[5]], layer=layer, id=id or nid('fclip'))


def place(m, model, cx, cy, yaw=0.0, z=0.0, scale=1.0, clip=None, id=None, layer='fare_dress', angles=None):
    """a stock model with the middle of its footprint on (cx, cy); clip True = its footprint to 72 high (or a number: that high)"""
    p = PARTS[model]
    mins, maxs = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
    dx0, dx1, dy0, dy1 = HD._rot(mins, maxs, yaw)
    c = None
    if clip:
        h = clip if isinstance(clip, (int, float)) and clip is not True else min(maxs[2], 72.0)
        c = [round(dx0, 1), round(dy0, 1), 0.0, round(dx1, 1), round(dy1, 1), round(h, 1)]
    return B.prop(m, model, (round(cx - (dx0 + dx1) / 2.0, 2), round(cy - (dy0 + dy1) / 2.0, 2), round(z, 2)), yaw=yaw, scale=scale, layer=layer, id=id or nid('f_' + model[:14]),
                  clip=c, angles=angles)


def counter(m, id, x0, x1, y0, y1, h=40.0, body='wood2', top='w/sz_arcade_counter_top'):
    """a service counter with real joinery (the Arcade's service_counter way): a recessed kick, a carcass, raised panels with a field inside each, an overhanging bevelled top
    with a brass edge, a brass foot rail on brackets; the front faces -y; collision is one clip box"""
    rbox([x0 + 1.0, y0 + 2.0, 0.0, x1 - 1.0, y1 - 1.0, 6.0], MAT['dark'])
    rbox([x0, y0, 6.0, x1, y1, h - 3.0], MAT[body])
    n = max(1, int((x1 - x0) / 44.0))
    pw = (x1 - x0) / n
    for i in range(n):
        xa, xb = x0 + i * pw + 4.0, x0 + (i + 1) * pw - 4.0
        rbox([xa, y0 - 1.0, 10.0, xb, y0 + 0.2, h - 7.0], MAT[body], c=0.6)
        rbox([xa + 5.0, y0 - 1.7, 14.0, xb - 5.0, y0 - 0.9, h - 11.0], MAT['wood'], c=0.5)
    rbox([x0 - 2.0, y0 - 3.0, h - 3.0, x1 + 2.0, y1 + 1.0, h], top, c=0.8)
    rbox([x0 - 2.3, y0 - 3.4, h - 3.4, x1 + 2.3, y0 - 2.8, h - 0.2], MAT['brass'], c=0.2)
    SOUP.add(MAT['brass'], G.cylinder((x0 + 4.0, y0 - 6.0, 9.0), (x1 - 4.0, y0 - 6.0, 9.0), 1.1, 8)[0])
    for bx in (x0 + 6.0, (x0 + x1) / 2.0, x1 - 6.0):
        rbox([bx - 0.6, y0 - 6.0, 6.0, bx + 0.6, y0 - 0.2, 9.5], MAT['brass'], c=0.2)
    B.clip(m, [x0 - 2.0, y0 - 3.0, 0.0, x1 + 2.0, y1, h + 4.0], layer='fare_joinery', id=id)


def cloth(tx, ty0, L, hw=25.0):
    """the banquet's cloth: a top slab, straight drops on all four sides to 14 above the floor with a bevelled hem band, four pleats on each long side as shallow straight bevelled ribs,
    a red runner. Our own white linen material"""
    W_ = 'w/sz_fare_linen'
    SOUP.add(W_, P.bevel_box(tx - hw, ty0 - 1.0, 40.0, tx + hw, ty0 + L + 1.0, 41.8, c=0.8, top=0.8))
    for side in (-1, 1):
        xt = tx + side * hw
        xa, xb = (xt, xt + side * 1.4) if side > 0 else (xt + side * 1.4, xt)
        SOUP.add(W_, P.bevel_box(xa, ty0, 17.0, xb, ty0 + L, 40.8, c=0.4, top=0.0))
        xa, xb = (xt, xt + side * 2.6) if side > 0 else (xt + side * 2.6, xt)
        SOUP.add(W_, P.bevel_box(xa, ty0, 13.0, xb, ty0 + L, 18.0, c=0.9, top=0.5))
        for q in range(1, 8):
            yq = ty0 + q * L / 8.0
            xa, xb = (xt, xt + side * 2.2) if side > 0 else (xt + side * 2.2, xt)
            SOUP.add(W_, P.bevel_box(xa, yq - 1.4, 18.0, xb, yq + 1.4, 40.4, c=0.6, top=0.0))
    for yy, sg in ((ty0 - 1.0, -1), (ty0 + L + 1.0, 1)):
        ya, yb = (yy, yy + 1.6) if sg > 0 else (yy - 1.6, yy)
        SOUP.add(W_, P.bevel_box(tx - hw, ya, 17.0, tx + hw, yb, 40.8, c=0.4, top=0.0))
        ya, yb = (yy, yy + 2.8) if sg > 0 else (yy - 2.8, yy)
        SOUP.add(W_, P.bevel_box(tx - hw, ya, 13.0, tx + hw, yb, 18.0, c=0.9, top=0.5))
    SOUP.add(MAT['runner'], P.bevel_box(tx - 7.0, ty0 + 6.0, 41.8, tx + 7.0, ty0 + L - 6.0, 42.4, c=0.2, top=0.2))


def mesh(m, id, mat, parts, layer='fare_joinery', mode='render'):
    tris = parts[0] if isinstance(parts, tuple) else parts
    B.mesh(m, mat, tris=tris, mode=mode, layer=layer, id=id)


def arc_tris(cx, cy, r, a0, a1, z0, z1, segs=10, th=0.8):
    """a curved pane (a cylinder wall of radius r, from angle a0 to a1 degrees, z0..z1), double sided as a thin shell"""
    tris = []
    pts = []
    for k in range(segs + 1):
        a = math.radians(a0 + (a1 - a0) * k / segs)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a), cx + (r + th) * math.cos(a), cy + (r + th) * math.sin(a)))
    for (ax, ay, bx, by), (cx2, cy2, dx, dy) in zip(pts, pts[1:]):
        tris += P.quad((ax, ay, z0), (cx2, cy2, z0), (cx2, cy2, z1), (ax, ay, z1))
        tris += P.quad((bx, by, z0), (bx, by, z1), (dx, dy, z1), (dx, dy, z0)) if False else P.quad((dx, dy, z0), (dx, dy, z1), (bx, by, z1), (bx, by, z0))
    return tris


# ================================================================================================ the shell
def shell(m):
    m.use('fare_shell')
    # what of the old room goes: its inside, the east and north walls, the street stub with its stair (the south and west walls stay: doors D3, D6, D4 are in them)
    B.replace(m, box=[-1199.0, 3201.0, -20.0, 399.0, 4399.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_inside')
    B.replace(m, box=[397.0, 3190.0, -20.0, 420.0, 4410.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_east_wall')
    B.replace(m, box=[-1201.0, 4397.0, -20.0, 401.0, 4420.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_north_wall')
    B.replace(m, box=[-370.0, 4398.0, -20.0, 170.0, 4606.0, 340.0], what=['render', 'collision', 'nav', 'props'], id='fare_old_street')
    B.floor(m, [X0, Y0, X1, Y1], 0.0, MAT['floor'], mode='collision', id='fare_floor')
    fl = P.quad((XW, YS, 0.0), (XE, YS, 0.0), (XE, YN, 0.0), (XW, YN, 0.0)) + P.quad((XE, YS, 0.0), (X1, YS, 0.0), (X1, YN, 0.0), (XE, YN, 0.0))
    if FLOOR_BLEND:
        HB.put(m, FLOOR_BLEND, fl, 'fare_floor_render', layer='fare_shell', size=float(os.environ.get('F3_FLOOR_SIZE', '128')), blend={'paint': [{'type': 'mask', 'image': fare_mask(os.path.join(ART, 'floor_wear.png')), 'rect': [XW, YS, XE, YN],
                                                                                            'axis': 'z', 'grid': 24.0, 'layer': 1}], 'z0': 0.0})
    else:
        if os.environ.get('F6_OWNFLOOR') == '1':
            B.material(m, 'sz_fare_marble', color=art_marble(), gloss=0.5, tile=128.0, layer='fare_shell')
            B.floor(m, [X0, Y0, X1, Y1], 0.0, 'w/sz_fare_marble', mode='render', id='fare_floor_render')
        else:
            B.floor(m, [X0, Y0, X1, Y1], 0.0, MAT['floor'], mode='render', id='fare_floor_render')       # the stock checker, native scale
        if os.environ.get('F6_WEAR', '0') == '1':
            floor_wear(m)                                         # off: stock material decals are world geometry in this emit (emitcheck OPEN_EDGE_TO_VOID), picture decals glow orange (sign material)
    B.ceiling(m, [X0, Y0, X1, Y1], H, MAT['slab'], holes=[list(BAY)], id='fare_slab')
    B.ceiling(m, list(BAY), RZ, MAT['slab'], id='fare_slab_bay')
    B.wall(m, [400.0, Y0 - WT, 0.0, X1, Y0, H], MAT['tile'], axis='x', id='fare_wall_south_annex')
    B.wall(m, [XE, YS, 0.0, X1, Y1, H], MAT['tile'], axis='y', openings=[AWIN], id='fare_wall_east')
    B.wall(m, [X0, YN, 0.0, X1, Y1, H], MAT['tile'], axis='x', openings=[(D1[0], D1[1], D1[2], D1[3])], id='fare_wall_north')
    # D1 closed: a rubble plug in the doorway (the Cordon's stair is that section's job), boards across it
    solid(m, [D1[0], YN, 0.0, D1[1], Y1, D1[3]], MAT['slab'], id='fare_d1_plug')
    # ---- the layered tile faces, 0.5 proud of the walls: foot grime painted
    foot = {'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 52.0, 'layer': 1}], 'z0': 0.0}
    south = P.wall_face('x', YS + 0.5, XW, XE, 0.0, H, +1, openings=[D3])
    west = P.wall_face('y', XW + 1.6, YS, YN, 0.0, H, +1, openings=[(D6[0], D6[1], D6[2], D6[3]), (D4[0], D4[1], D4[2], D4[3])])
    east = P.wall_face('y', XE - 0.5, YS, YN, 0.0, H, -1, openings=[(D5[0], D5[1], D5[2], D5[3]), AWIN])
    north = P.wall_face('x', YN - 0.5, XW, XE, 0.0, H, -1, openings=[(D1[0], D1[1], D1[2], D1[3])])
    HB.put(m, HB.WALL_FIELD, south + west + east + north, 'fare_walls_render', layer='fare_shell', blend=foot)
    # ---- courses: skirting, charcoal dado with a brass cap, cornice (stock plain tile, bevelled)
    SK = [(0.2, 0.0), (2.0, 0.0), (2.0, 8.5), (1.0, 10.0), (0.2, 10.0)]
    DADO = [(0.2, 10.0), (1.8, 10.0), (1.8, 78.0), (1.2, 80.0), (0.2, 80.0)]
    BRASS = [(0.2, 80.0), (2.4, 80.0), (2.4, 84.0), (0.2, 84.0)]
    BAND = [(0.2, 84.0), (1.4, 84.0), (1.4, 100.0), (0.2, 100.0)]
    BAND2 = [(0.2, 268.0), (1.2, 268.0), (1.2, 278.0), (0.2, 278.0)]
    COR = [(0.2, 300.0), (2.0, 300.0), (2.0, 306.0), (5.0, 312.0), (5.0, 320.0), (0.2, 320.0)]
    D3s, D6s, D4s, D5s, D1s = [(D3[0] - 12, D3[1] + 12)], [(D6[0] - 12, D6[1] + 12), (D4[0] - 12, D4[1] + 12)], None, [(D5[0] - 12, D5[1] + 12)], [(D1[0] - 12, D1[1] + 12)]
    runs = [(((XW, YS), (XE, YS)), None)]
    for a, b in HB.spans(XW, XE, D3s):
        soup_run(m, (a, YS), (b, YS), SK, DADO, BRASS, COR, BAND, BAND2)
    for a, b in HB.spans(YS, YN, D6s):
        soup_run(m, (XW, b), (XW, a), SK, DADO, BRASS, COR, BAND, BAND2)
    for a, b in HB.spans(YS, YN, D5s):
        soup_run(m, (XE, a), (XE, b), SK, DADO, BRASS, COR, BAND, BAND2)
    for a, b in HB.spans(XW, XE, D1s):
        soup_run(m, (b, YN), (a, YN), SK, DADO, BRASS, COR, BAND, BAND2)
    # ---- the three landmark columns: 72 square, a charcoal foot, a brass ring and the orange band, white tile above, a capital under the raised ceiling
    cols = {k: [] for k in ('foot', 'low', 'ring', 'band', 'shaft', 'cap')}
    for cy in COL_Y:
        for cx in COL_X:
            cols['foot'] += P.bevel_box(cx - 42.0, cy - 42.0, 0.0, cx + 42.0, cy + 42.0, 18.0, c=3.0, top=3.0)
            cols['low'] += P.bevel_box(cx - 37.0, cy - 37.0, 18.0, cx + 37.0, cy + 37.0, 80.0, c=2.0, top=1.5)
            cols['ring'] += P.bevel_box(cx - 39.0, cy - 39.0, 80.0, cx + 39.0, cy + 39.0, 85.0, c=1.5, top=1.5)
            cols['band'] += P.bevel_box(cx - 38.0, cy - 38.0, 85.0, cx + 38.0, cy + 38.0, 101.0, c=1.5, top=1.5)
            cols['shaft'] += P.bevel_box(cx - 37.0, cy - 37.0, 101.0, cx + 37.0, cy + 37.0, RZ - 40.0, c=2.0, top=1.5)
            cols['cap'] += P.bevel_box(cx - 50.0, cy - 50.0, RZ - 40.0, cx + 50.0, cy + 50.0, RZ, c=3.0, top=0.0)
            B.clip(m, [cx - 38.0, cy - 38.0, 0.0, cx + 38.0, cy + 38.0, 140.0], layer='fare_shell', id=nid('fare_col_clip'))
    HB.put(m, MAT['dark'], cols['foot'] + cols['low'], 'fare_col_dark', layer='fare_shell', size=32.0)
    HB.put(m, MAT['brass'], cols['ring'], 'fare_col_ring', layer='fare_shell')
    HB.put(m, MAT['orange'], cols['band'], 'fare_col_band', layer='fare_shell')
    HB.put(m, HB.WALL_FIELD, cols['shaft'], 'fare_col_shaft', layer='fare_shell', blend={'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 44.0, 'layer': 1}], 'z0': 101.0})
    HB.put(m, MAT['dark'], cols['cap'], 'fare_col_cap', layer='fare_shell', size=32.0)
    # ---- the three piers of the spine: the wheel's and the two perk machines' backs (the base's rows stand at x 382, front to the west)
    pt, ptd = [], []
    for k, (cy, hw) in enumerate(PIERS):
        box = [PIER_X0, cy - hw, 0.0, PIER_X1, cy + hw, H]
        pt += P.bevel_box(box[0], box[1], 14.0, box[3], box[4], 282.0, c=1.5, top=1.0)
        ptd += P.bevel_box(box[0] - 2.0, box[1] - 2.0, 0.0, box[3] + 2.0, box[4] + 2.0, 14.0, c=2.0, top=2.0) + P.bevel_box(box[0] - 2.0, box[1] - 2.0, 282.0, box[3] + 2.0, box[4] + 2.0, H, c=2.5, top=0.0)
        B.clip(m, [box[0] - 1.0, box[1] - 1.0, 0.0, box[3] + 1.0, box[4] + 1.0, 120.0], layer='fare_shell', id='fare_pier_clip_%d' % k)
        # a wall vent on the wheel's pier (the base's wall spawner at (336, 3300) faces west out of it) and a lit niche sign over each machine
        if k == 0:
            vent(m, PIER_X0 - 0.4, cy, 'x')
    HB.put(m, HB.WALL_FIELD, pt, 'fare_piers', layer='fare_shell', blend={'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 44.0, 'layer': 1}], 'z0': 14.0})
    HB.put(m, MAT['dark'], ptd, 'fare_piers_dark', layer='fare_shell', size=32.0)
    ceiling(m)
    vent(m, XW + 2.2, 3480.0, 'x')                  # the base's wall spawner (-1136, 3480) faces east out of the west wall


def fare_mask(path):
    """the floor's stain weight (gray = layer 1): the walking paths from the entrance to the gates, the Arcade door, the booths and the banquet, the feet of the columns, damp patches"""
    import random
    from PIL import Image, ImageDraw, ImageFilter
    sc = 0.5
    W, Hh = int((XE - XW) * sc), int((YN - YS) * sc)
    im = Image.new('L', (W, Hh), 0)
    d = ImageDraw.Draw(im)
    rng = random.Random(1986)

    def px(x, y):
        return ((x - XW) * sc, (YN - y) * sc)

    def blob(x, y, r, v, n=6):
        for _ in range(n):
            rr = r * rng.uniform(0.45, 0.9)
            cx, cy = px(x + rng.uniform(-r, r) * 0.6, y + rng.uniform(-r, r) * 0.6)
            d.ellipse([cx - rr * sc, cy - rr * sc, cx + rr * sc, cy + rr * sc], fill=v)

    def stroke(pts, w, v):
        d.line([px(*p) for p in pts], fill=v, width=int(w * sc), joint='curve')
        for p in pts:
            blob(p[0], p[1], w * 0.55, v, 3)
    for _ in range(60):
        blob(rng.uniform(XW + 60, XE - 60), rng.uniform(YS + 60, YN - 60), rng.uniform(50, 140), rng.choice((40, 70, 100, 130)), 4)
    stroke([(-96, 4540), (-120, 4300), (-300, 3900), (-560, 3560), (-600, 3340)], 110, 170)
    stroke([(-96, 4400), (-600, 4060), (-1100, 3930), (-1190, 3900)], 90, 150)
    stroke([(-96, 4400), (300, 4180), (560, 3900), (600, 3700)], 90, 150)
    stroke([(-560, 4380), (-560, 4300), (-420, 4250)], 70, 175)
    stroke([(380, 4380), (380, 4300), (250, 4250)], 70, 175)
    stroke([(-1100, 3600), (-1190, 3300)], 80, 150)
    for cy in COL_Y:
        for cx in COL_X:
            blob(cx, cy, 40, 120, 6)
    for cy, hw in PIERS:
        blob(PIER_X0 - 40, cy, 70, 150, 6)
    for k in range(8):
        blob(rng.uniform(XW + 100, XE - 100), rng.uniform(YS + 100, YN - 100), 40, 235, 6)
    im = im.filter(ImageFilter.GaussianBlur(4.0 * sc + 1.0))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


CEIL_Z = 316.0
MOD = 48.0


def _panel(soup, mat, x0, y0, x1, y1, z, bevel):
    """one recessed ceiling panel seen from below (normals down): a bevel from the grid level up to the flat"""
    ix0, iy0, ix1, iy1 = x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8
    r = min(bevel, (ix1 - ix0) / 2.0 - 0.1, (iy1 - iy0) / 2.0 - 0.1)
    zo, zi = z - 0.3, z + (0.6 if bevel < 4.0 else 5.0)
    outer = [(ix0, iy0, zo), (ix1, iy0, zo), (ix1, iy1, zo), (ix0, iy1, zo)]
    inner = [(ix0 + r, iy0 + r, zi), (ix1 - r, iy0 + r, zi), (ix1 - r, iy1 - r, zi), (ix0 + r, iy1 - r, zi)]
    t = []
    for k in range(4):
        k2 = (k + 1) % 4
        t += [[outer[k], outer[k2], inner[k2]], [outer[k], inner[k2], inner[k]]]
    t += [[inner[0], inner[1], inner[2]], [inner[0], inner[2], inner[3]]]
    soup.add(mat, P._outward(t, ((ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0, z + 40.0)))


def ceiling(m):
    """the ceilings: a suspended panel ceiling over the ring at 316 (48 modules, recessed panels, T-bars, dead / stained / lit / missing panels), and over the raised middle bay
    (BAY, RZ 404) a coffered plaster ceiling in 88 unit modules with deep bevels, its walls in two steps with a cove ledge that carries the cove light"""
    import random
    rng = random.Random(1987)
    soup = P.Soup()
    bx0, by0, bx1, by1 = BAY
    ni, nj = int(math.ceil((XE - XW) / MOD)), int(math.ceil((YN - YS) / MOD))
    inbay = lambda x0, y0, x1, y1: bx0 - 1.0 <= (x0 + x1) / 2.0 <= bx1 + 1.0 and by0 - 1.0 <= (y0 + y1) / 2.0 <= by1 + 1.0     # noqa: E731
    live7 = {(rng.randrange(ni), rng.randrange(nj)) for _ in range(7)}
    live = set(sorted(live7)[:3])                      # F7: three lit panels (a darker ceiling), the rng sequence and the dead / hole / stain sets are as before
    dead = {(rng.randrange(ni), rng.randrange(nj)) for _ in range(40)} - live7
    holes = {(rng.randrange(2, ni - 2), rng.randrange(2, nj - 2)) for _ in range(10)} - live7 - dead
    stains = {(rng.randrange(ni), rng.randrange(nj)) for _ in range(60)} - live7 - dead - holes
    G_ = CEIL_Z
    for j in range(nj):
        for i in range(ni):
            x0, y0 = XW + i * MOD, YS + j * MOD
            x1, y1 = min(x0 + MOD, XE), min(y0 + MOD, YN)
            if x1 - x0 < 2.0 or y1 - y0 < 2.0 or inbay(x0, y0, x1, y1):
                continue
            key = (i, j)
            if key in holes:
                ix0, iy0, ix1, iy1 = x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8
                soup.add(MAT['girder'], HB._cavity(ix0, iy0, ix1, iy1, G_ - 0.3, G_ + 3.0, 'sides'))
                soup.add(MAT['slab'], HB._cavity(ix0, iy0, ix1, iy1, G_ - 0.3, G_ + 3.0, 'top'))
                soup.add(MAT['ceil'], HB._hanging_tile(ix0, iy0, ix1, iy1, G_ - 0.3, 38.0 + 9.0 * ((i + j) % 3), (i + 2 * j) % 4))
                continue
            _panel(soup, MAT['panel_on'] if key in live else MAT['panel_off'] if key in dead else MAT['ceil_stain'] if key in stains else MAT['ceil'], x0, y0, x1, y1, G_, 3.0)
    tb = [(-1.5, G_ - 0.5), (1.5, G_ - 0.5), (1.5, G_), (-1.5, G_)]
    for i in range(1, ni):
        x = XW + i * MOD
        if x < XE - 1:
            for a_, b_ in HB.spans(YS, YN, [(by0 - 2.0, by1 + 2.0)] if bx0 < x < bx1 else []):
                soup.add(MAT['tbar'], P.strip((x, a_), (x, b_), tb))
    for j in range(1, nj):
        y = YS + j * MOD
        if y < YN - 1:
            for a_, b_ in HB.spans(XW, XE, [(bx0 - 2.0, bx1 + 2.0)] if by0 < y < by1 else []):
                soup.add(MAT['tbar'], P.strip((a_, y), (b_, y), tb))
    # ---- the raised bay: two steps (the ring at 316 -> a ledge at 352 -> the coffers at 404, inset 36), plaster faces, the cove ledge with its lip and its lit strip
    LED = 352.0
    ins = 36.0
    faces = []
    for ax, plane, a0, a1, facing in (('x', by0, bx0, bx1, +1), ('x', by1, bx0, bx1, -1), ('y', bx0, by0, by1, +1), ('y', bx1, by0, by1, -1)):
        faces += P.wall_face(ax, plane, a0, a1, 316.0, LED, facing)
    cx0, cy0, cx1, cy1 = bx0 + ins, by0 + ins, bx1 - ins, by1 - ins
    for ax, plane, a0, a1, facing in (('x', cy0, cx0, cx1, +1), ('x', cy1, cx0, cx1, -1), ('y', cx0, cy0, cy1, +1), ('y', cx1, cy0, cy1, -1)):
        faces += P.wall_face(ax, plane, a0, a1, LED, RZ, facing)
    soup.add(MAT['slab'], faces)
    ledge = (P.quad((bx0, by0, LED), (cx0, cy0, LED), (cx0, cy1, LED), (bx0, by1, LED)) + P.quad((bx1, by1, LED), (cx1, cy1, LED), (cx1, cy0, LED), (bx1, by0, LED))
             + P.quad((bx1, by0, LED), (cx1, cy0, LED), (cx0, cy0, LED), (bx0, by0, LED)) + P.quad((bx0, by1, LED), (cx0, cy1, LED), (cx1, cy1, LED), (bx1, by1, LED)))
    soup.add(MAT['slab'], ledge)
    for a_, b_ in (((cx0, cy0), (cx1, cy0)), ((cx1, cy1), (cx0, cy1)), ((cx0, cy1), (cx0, cy0)), ((cx1, cy0), (cx1, cy1))):      # the lip on the ledge's inner edge
        soup.add(MAT['slab'], P.strip(a_, b_, [(0.0, LED), (3.0, LED), (3.0, LED + 12.0), (0.0, LED + 12.0)]))
    for a_, b_ in (((bx0 + 10.0, by0 + 10.0), (bx1 - 10.0, by0 + 10.0)), ((bx1 - 10.0, by1 - 10.0), (bx0 + 10.0, by1 - 10.0)), ((bx0 + 10.0, by1 - 10.0), (bx0 + 10.0, by0 + 10.0)),
                   ((bx1 - 10.0, by0 + 10.0), (bx1 - 10.0, by1 - 10.0))):     # the lit strip on the ledge (emissive, faces up)
        soup.add(MAT['slab'], P.strip(a_, b_, [(-0.8, LED + 0.4), (0.8, LED + 0.4), (0.8, LED + 0.9), (-0.8, LED + 0.9)]))      # F7: the cove strip is unlit (the ceiling must read darker than the floor)
    W_, D_ = cx1 - cx0, cy1 - cy0
    nx, ny = int(round(W_ / 88.0)), int(round(D_ / 88.0))
    mx, my = W_ / nx, D_ / ny
    for j in range(ny):
        for i in range(nx):
            x0, y0 = cx0 + i * mx, cy0 + j * my
            _panel(soup, MAT['ceil_stain'] if (i * 7 + j * 3) % 11 == 0 else MAT['ceil'], x0, y0, x0 + mx, y0 + my, RZ, 7.0)
    for i in range(1, nx):
        soup.add(MAT['slab'], P.strip((cx0 + i * mx, cy0), (cx0 + i * mx, cy1), [(-2.5, RZ - 0.6), (2.5, RZ - 0.6), (2.5, RZ), (-2.5, RZ)]))
    for j in range(1, ny):
        soup.add(MAT['slab'], P.strip((cx0, cy0 + j * my), (cx1, cy0 + j * my), [(-2.5, RZ - 0.6), (2.5, RZ - 0.6), (2.5, RZ), (-2.5, RZ)]))
    REPORT['ceiling_meshes'] = HB.put_soup(m, soup, 'fare_ceil', layer='fare_shell')
    REPORT['ceiling_tris'] = soup.count()


def art_marble():
    """our own floor material in the stock marble's manner: 16 unit tiles of cream and charcoal marble (8 x 8 tiles to the 128 unit picture), veined, each tile its own tone, a dark grout line, a lower contrast than black and white"""
    import numpy as np
    from PIL import Image, ImageFilter
    path = os.path.join(ART, 'marble2_c.png')
    if os.path.isfile(path):
        return path
    os.makedirs(ART, exist_ok=True)
    rng = np.random.RandomState(14)
    S = 512
    T = S // 8
    cream, char = np.array([232.0, 224.0, 206.0]), np.array([104.0, 102.0, 104.0])
    img = np.zeros((S, S, 3))
    yy, xx = np.mgrid[0:S, 0:S]
    n1 = np.array(Image.fromarray((rng.rand(S // 16, S // 16) * 255).astype('uint8')).resize((S, S), Image.BICUBIC)).astype(float) / 255.0
    n2 = np.array(Image.fromarray((rng.rand(S // 4, S // 4) * 255).astype('uint8')).resize((S, S), Image.BICUBIC)).astype(float) / 255.0
    vein = np.abs(np.sin((xx * 0.021 + yy * 0.013) * 6.28 + n1 * 9.0)) ** 14
    for ty in range(8):
        for tx in range(8):
            base = cream if (tx + ty) % 2 == 0 else char
            tone = 1.0 + rng.uniform(-0.07, 0.07)
            sl = (slice(ty * T, (ty + 1) * T), slice(tx * T, (tx + 1) * T))
            img[sl] = base * tone * (0.93 + 0.14 * n2[sl][..., None]) * (1.0 - 0.22 * vein[sl][..., None])
    for k in range(8):
        img[k * T:k * T + 2, :, :] *= 0.45
        img[:, k * T:k * T + 2, :] *= 0.45
    Image.fromarray(np.clip(img, 0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.5)).save(path)
    return path


def floor_wear(m):
    """traffic and stains on the stock floor by STOCK decal materials (sov_scuff_marks_01, asphalt_flooring_stain_01, dirt_water_stain_01): scuff bands along the walking paths, stains at the column feet and by the doors"""
    import random
    rng = random.Random(33)
    paths = [[(-96, 4540), (-120, 4300), (-300, 3900), (-560, 3560), (-600, 3340)], [(-96, 4400), (-600, 4060), (-1100, 3930), (-1190, 3900)], [(-96, 4400), (300, 4180), (560, 3900), (600, 3700)],
             [(-560, 4380), (-420, 4250), (-300, 4200)], [(380, 4380), (250, 4250), (200, 4200)], [(-96, 4300), (-96, 3400)]]
    k = 0
    for pts in paths:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            n = max(1, int(L / 90.0))
            ang = math.degrees(math.atan2(by - ay, bx - ax))
            for i in range(n):
                t = (i + 0.5) / n
                B.decal(m, material='w/sov_scuff_marks_01', at=(ax + (bx - ax) * t + rng.uniform(-18, 18), ay + (by - ay) * t + rng.uniform(-18, 18), 0.3), normal=(0, 0, 1),
                        size=(110.0, 70.0), rot=ang + rng.uniform(-10, 10), layer='fare_shell', id='fare_wear_%d' % k)
                k += 1
    for cy in COL_Y:
        B.decal(m, material='w/asphalt_flooring_stain_01', at=(180.0, cy, 0.3), normal=(0, 0, 1), size=(130.0, 130.0), rot=rng.uniform(0, 360), layer='fare_shell', id='fare_stain_col_%d' % int(cy))
    for j in range(14):
        B.decal(m, material=('w/dirt_water_stain_01', 'w/asphalt_flooring_stain_01')[j % 2], at=(rng.uniform(XW + 60, XE - 60), rng.uniform(YS + 60, YN - 60), 0.3), normal=(0, 0, 1),
                size=(rng.uniform(70, 120),) * 2, rot=rng.uniform(0, 360), layer='fare_shell', id='fare_stain_%d' % j)


def linen_material(m):
    """our own white table linen (a picture: weave, soft folds and a few stains): the stock plain whites read grey under the hall's light"""
    import random
    from PIL import Image, ImageDraw, ImageFilter
    path = os.path.join(ART, 'linen_c.png')
    if not os.path.isfile(path):
        os.makedirs(ART, exist_ok=True)
        rng = random.Random(5)
        im = Image.new('RGB', (256, 256), (246, 243, 236))
        d = ImageDraw.Draw(im)
        for i in range(0, 256, 4):
            d.line([i, 0, i, 255], fill=(240, 237, 229), width=1)
            d.line([0, i, 255, i], fill=(241, 238, 231), width=1)
        for _ in range(5):
            x = rng.randrange(256)
            d.line([x, 0, x + rng.randrange(-20, 20), 255], fill=(228, 224, 216), width=3)
        for _ in range(3):
            x, y = rng.randrange(40, 216), rng.randrange(40, 216)
            d.ellipse([x - 7, y - 5, x + 7, y + 5], fill=(214, 196, 176))
        im.filter(ImageFilter.GaussianBlur(0.6)).save(path)
    B.material(m, 'sz_fare_linen', color=path, gloss=0.08, tile=48.0, layer='fare_shell')


def ceiling_material(m):
    """F7: our dirty ceiling tile at 55 % (the Arcade's ceiling_c.png and its stain, darkened): review 12 and ceil_over_floor 1.13 (stock 0.55)"""
    from PIL import Image
    import numpy as np
    src = 'C:/studio-data/sz/film/art/arcade/tiles'
    os.makedirs(ART, exist_ok=True)
    for nm in ('ceiling_c', 'ceiling_stain_c'):
        path = os.path.join(ART, nm.replace('_c', '') + '_dark_c.png')
        if not os.path.isfile(path):
            a = np.asarray(Image.open(os.path.join(src, nm + '.png')).convert('RGB'), dtype=np.float64) * 0.55
            Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(path)
    B.material(m, 'sz_fare_ceiling', color=os.path.join(ART, 'ceiling_dark_c.png'), gloss=0.12, tile=96.0, layer='fare_shell')
    B.material(m, 'sz_fare_ceiling_stain', color=os.path.join(ART, 'ceiling_stain_dark_c.png'), gloss=0.12, tile=96.0, layer='fare_shell')
    MAT['ceil'], MAT['ceil_stain'] = 'w/sz_fare_ceiling', 'w/sz_fare_ceiling_stain'


def soup_run(m, a, b, SK, DADO, BRASS, COR, BAND, BAND2):
    SOUP.add(MAT['orange'], P.strip(a, b, BAND))
    SOUP.add(MAT['orange'], P.strip(a, b, BAND2))
    SOUP.add(MAT['dark'], P.strip(a, b, SK))
    SOUP.add(MAT['dark'], P.strip(a, b, DADO))
    SOUP.add(MAT['brass'], P.strip(a, b, BRASS))
    SOUP.add(MAT['tile'], P.strip(a, b, COR))


def vent(m, x, y, axis):
    """a low wall vent quad (the base's wall spawners' vents were part of the room that went): frame, grille"""
    if axis == 'x':
        SOUP.add(MAT['black'], P.bevel_box(x - 0.3, y - 30.0, 2.0, x + 1.4, y + 30.0, 46.0, c=0.6, top=0.6))
        SOUP.add(MAT['vent'], P.quad((x + 1.6, y - 26.0, 6.0), (x + 1.6, y + 26.0, 6.0), (x + 1.6, y + 26.0, 42.0), (x + 1.6, y - 26.0, 42.0)))
        SOUP.add(MAT['vent'], P.quad((x - 1.6 + 0.2, y + 26.0, 6.0), (x - 1.6 + 0.2, y - 26.0, 6.0), (x - 1.6 + 0.2, y - 26.0, 42.0), (x - 1.6 + 0.2, y + 26.0, 42.0)))
    else:
        SOUP.add(MAT['black'], P.bevel_box(x - 30.0, y - 0.3, 2.0, x + 30.0, y + 1.4, 46.0, c=0.6, top=0.6))
        SOUP.add(MAT['vent'], P.quad((x + 26.0, y + 1.6, 6.0), (x - 26.0, y + 1.6, 6.0), (x - 26.0, y + 1.6, 42.0), (x + 26.0, y + 1.6, 42.0)))


# ================================================================================================ the fare gates, the ribbon and the board
BOARD = (-96.0, 3306.0, 226.0, 298.0)           # centre x, face y, z0, z1: six metres wide (236), hung at the end of the entrance's axis


def art_board():
    """the split-flap board's face: 22 x 5 flap cells with their hairline, big amber characters on lit grey flaps; every row the same night (the clocks all say 23:47)"""
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(ART, exist_ok=True)
    path = os.path.join(ART, 'board2.png')
    if os.path.isfile(path):
        return path
    cols, rows = 22, 5
    cw, ch = 92, 118
    W, Hh = cols * cw + 24, rows * ch + 24
    im = Image.new('RGB', (W, Hh), (30, 26, 20))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', 'consolab.ttf'), 104)
    lines = ['ZERO LINE      23:47  ', '047 STATION 0       A  ', 'HALCYON PLAZA      ', 'NOW BOARDING   23:47', 'BOARDING       23:47']
    for r in range(rows):
        txt = lines[r].ljust(cols)
        for c in range(cols):
            x, y = 12 + c * cw, 12 + r * ch
            d.rounded_rectangle([x + 2, y + 3, x + cw - 2, y + ch - 3], radius=8, fill=(58, 52, 44))
            ch_ = txt[c]
            if ch_ != ' ':
                d.text((x + cw // 2, y + ch // 2 - 2), ch_, font=f, fill=(255, 190, 70) if r else (255, 236, 200), anchor='mm')
            d.line([x + 2, y + ch // 2, x + cw - 2, y + ch // 2], fill=(10, 9, 8), width=4)
    im.save(path)
    return path


def gates(m):
    m.use('fare_joinery')
    gy = 3290.0
    xs = (-850.0, -790.0, -730.0, -470.0, -410.0, -350.0)
    for k, x in enumerate(xs):
        place(m, 'cp_disco_subway_turnstyle_missing_arm' if k == 4 else 'cp_disco_subway_turnstyle_animated', x, gy, yaw=90.0, clip=46.0, id='fare_turnstile_%d' % k, layer='fare_joinery')
    # the stubs that close the gate line to the south wall (the vestibule of the Escalator Hall), tile faced, and the header over the line
    for k, (a, b) in enumerate(((-892.0, -880.0), (-320.0, -308.0))):
        solid(m, [a, YS, 0.0, b, gy + 24.0, 224.0], MAT['tile'], id='fare_stub_%d' % k)
    rbox([-880.0, gy + 12.0, 150.0, -320.0, gy + 20.0, 224.0], MAT['cream'])
    B.clip(m, [-880.0, gy + 12.0, 150.0, -320.0, gy + 20.0, 224.0], layer='fare_joinery', id='fare_header_clip')
    for k, x in enumerate((-696.0, -504.0)):                                  # the wide gate's posts
        solid(m, [x - 6.0, gy - 8.0, 0.0, x + 6.0, gy + 8.0, 92.0], MAT['alu'], clip_h=92.0, id='fare_post_%d' % k)
    # D3's roll shutter, rolled up in its housing over the doorway (the door itself is the base's debris)
    place(m, 'roll_up_door_top_02', -600.0, YS + 20.0, yaw=90.0, z=224.0, scale=0.67, id='fare_shutter_housing', layer='fare_joinery')
    # D3's roll shutter is NOT drawn here: it is the door's own moving part (script models iwz_doorshutter_pf7_auto209 of the base, fare_base.py; raised when the door is bought)
    # the ribbon across the wide gate: sagging red band, a bow, one cut end hanging
    rib = []
    n = 14
    for i in range(n + 1):
        t = i / float(n)
        x = -696.0 + 192.0 * t
        rib.append((x, gy - 14.0, 64.0 - 9.0 * math.sin(math.pi * t) + (0 if i < n else -30.0)))
    for (ax, ay, az), (bx, by, bz) in zip(rib, rib[1:]):
        SOUP.add(MAT['cloth'], P.quad((ax, ay, az), (bx, by, bz), (bx, by, bz + 6.0), (ax, ay, az + 6.0)))
        SOUP.add(MAT['cloth'], P.quad((ax, ay, az + 6.0), (bx, by, bz + 6.0), (bx, by, bz), (ax, ay, az)))
    bow = G.merge(G.torus((-640.0, gy - 14.0, 66.0), (0.0, 1.0, 0.0), 7.0, 1.6, 14, 6), G.torus((-624.0, gy - 14.0, 66.0), (0.0, 1.0, 0.0), 7.0, 1.6, 14, 6),
                  G.cylinder((-633.0, gy - 14.0, 62.0), (-633.0, gy - 14.0, 70.0), 2.6, 8))
    mesh(m, 'fare_ribbon_bow', MAT['cloth'], bow)
    # ---- the board: housing, rods, face
    cx, fy, z0, z1 = BOARD
    rbox([cx - 119.0, fy - 14.0, z0 - 4.0, cx + 119.0, fy, z1 + 4.0], MAT['black'], c=2.5)
    rbox([cx - 122.0, fy - 16.0, z1 + 2.0, cx + 122.0, fy + 1.0, z1 + 8.0], MAT['steel'], c=1.5)
    rbox([cx - 122.0, fy - 16.0, z0 - 8.0, cx + 122.0, fy + 1.0, z0 - 2.0], MAT['steel'], c=1.5)
    for x in (cx - 100.0, cx - 34.0, cx + 34.0, cx + 100.0):
        rbox([x - 0.8, fy - 8.0, z1 + 8.0, x + 0.8, fy - 6.4, CEIL_Z], MAT['trim'])
    # the board's wall: a charcoal panel framed in brass with an orange band, 360 wide, behind the board, the end of the main axis
    rbox([cx - 180.0, YS + 0.8, 8.0, cx + 180.0, YS + 3.0, 312.0], MAT['dark'], c=1.0)
    rbox([cx - 184.0, YS + 0.6, 8.0, cx - 180.0, YS + 4.0, 316.0], MAT['brass'], c=0.4)
    rbox([cx + 180.0, YS + 0.6, 8.0, cx + 184.0, YS + 4.0, 316.0], MAT['brass'], c=0.4)
    rbox([cx - 184.0, YS + 0.6, 308.0, cx + 184.0, YS + 4.0, 316.0], MAT['brass'], c=0.4)
    rbox([cx - 180.0, YS + 3.0, 150.0, cx + 180.0, YS + 4.4, 164.0], MAT['orange'], c=0.4)
    B.sign(m, image=art_board(), at=(cx, fy, (z0 + z1) / 2.0), normal=(0.0, 1.0, 0.0), size=(236.0, 72.0), emissive=1.0, layer='fare_joinery', id='fare_board_face')
    B.clip(m, [cx - 119.0, fy - 14.0, z0 - 4.0, cx + 119.0, fy, z1 + 4.0], layer='fare_joinery', id='fare_board_clip')
    # queue poles with a rope across the lane to the gates, two clocks stopped at 23:47
    for k, x in enumerate((-980.0, -940.0)):
        place(m, 'queue_pole_iw6', x, 3420.0, id='fare_qpole_%d' % k, clip=34.0)
    place(m, 'sign_clock_04', -940.0, YS + 0.2, yaw=90.0, z=200.0, scale=2.0, id='fare_clock_south', layer='fare_joinery')


# ================================================================================================ the token booths, Lost Property, Announcer's Booth, D5
KIOSKS = {'w': dict(x0=-648.0, x1=-388.0, door_x=-648.0, spawn=(-560.0, 4488.0, 180.0)),
          'e': dict(x0=196.0, x1=456.0, door_x=456.0, spawn=(380.0, 4488.0, 0.0))}


def kiosk(m, tag, k):
    """a token booth: a front of three rounded glass windows over a counter, a dark office behind with a door at the outer side and a walk-in spawner"""
    m.use('fare_joinery')
    x0, x1, yf, yb = k['x0'], k['x1'], 4384.0, YN
    ops = []
    wins = []
    for i in range(3):
        a = x0 + 28.0 + i * 76.0
        wins.append((a, a + 60.0))
        ops.append((a, a + 60.0, 44.0, 122.0))
    B.wall(m, [x0, yf, 0.0, x1, yf + 12.0, 176.0], MAT['cream'], axis='x', openings=ops, id='fare_kiosk_%s_front' % tag)
    B.clip(m, [x0, yf, 0.0, x1, yf + 12.0, 140.0], layer='fare_joinery', id='fare_kiosk_%s_front_clip' % tag)
    dw = (4440.0, 4536.0)
    left, right = (x0, x0 + 12.0), (x1 - 12.0, x1)
    outer = left if k['door_x'] == x0 else right
    inner = right if outer is left else left
    B.wall(m, [inner[0], yf + 12.0, 0.0, inner[1], YN, 176.0], MAT['cream'], axis='y', id='fare_kiosk_%s_inner' % tag)
    B.wall(m, [outer[0], yf + 12.0, 0.0, outer[1], YN, 176.0], MAT['cream'], axis='y', openings=[(dw[0], dw[1], 0.0, 100.0)], id='fare_kiosk_%s_outer' % tag)
    B.ceiling(m, [x0, yf, x1, YN], 176.0, MAT['plaster'], id='fare_kiosk_%s_roof' % tag)
    B.floor(m, [x0 + 12.0, yf + 12.0, x1 - 12.0, YN], 0.3, 'w/concrete_tiles_01', mode='render', id='fare_kiosk_%s_floor' % tag)
    for pxx in (x0 + 12.0, x0 + 12.0 + 76.0 * 3):
        pass
    kiosk_trim(m, tag, k)
    # frame, brass sill, the curved glass bulging south of each window
    for i, (a, b) in enumerate(wins):
        rbox([a - 3.0, yf - 2.0, 40.0, b + 3.0, yf + 3.0, 44.0], MAT['brass'])
        rbox([a - 3.0, yf - 2.0, 122.0, b + 3.0, yf + 3.0, 126.0], MAT['alu'])
        cxm, r = (a + b) / 2.0, 30.0
        tris = arc_tris(cxm, yf + 2.0 + 0.0, r, 215.0, 325.0, 46.0, 120.0, segs=10)
        mesh(m, 'fare_kiosk_%s_glass_%d' % (tag, i), MAT['glass'], tris)
        for aa in (215.0, 325.0):
            ar = math.radians(aa)
            rbox([cxm + r * math.cos(ar) - 1.2, yf + 2.0 + r * math.sin(ar) - 1.2, 44.0, cxm + r * math.cos(ar) + 1.2, yf + 2.0 + r * math.sin(ar) + 1.2, 122.0], MAT['alu'])
        rbox([cxm - 16.0, yf - 8.0, 42.0, cxm + 16.0, yf - 4.0, 44.0], MAT['brass'])          # the token tray
    # counter shelf on the public side, fascia with the lit sign
    counter(m, 'fare_kiosk_%s_counter' % tag, x0, x1, yf - 14.0, yf)
    rbox([x0 - 3.0, yf - 4.0, 176.0, x1 + 3.0, yf + 6.0, 206.0], MAT['black'], c=2.0)
    B.sign(m, text='TOKENS', at=((x0 + x1) / 2.0, yf - 4.2, 191.0), normal=(0.0, -1.0, 0.0), size=(150.0, 22.0), font='bahnschrift', color=[1.0, 0.78, 0.35], emissive=0.5,
           layer='fare_joinery', id='fare_kiosk_%s_sign' % tag)
    # inside: a desk, a stool, the till, a lamp, shelves with ledgers
    ix = (x0 + x1) / 2.0
    dxp = (x1 - 12.0 - 20.0) if tag == 'w' else (x0 + 12.0 + 20.0)            # the desk stands against the inner side wall, the spawner's way to the door stays clear
    side = -1.0 if tag == 'w' else 1.0
    place(m, 'lab_desk_02', dxp, 4470.0, yaw=0.0, clip=35.0, id='fare_kiosk_%s_desk' % tag, layer='fare_joinery')
    place(m, 'park_cash_register', dxp, 4452.0, yaw=0.0 if tag == 'e' else 180.0, z=35.0, id='fare_kiosk_%s_till' % tag, layer='fare_joinery')
    place(m, 'cp_disco_restaurant_chair_lod0', dxp + side * 34.0, 4470.0, yaw=180.0 if tag == 'e' else 0.0, id='fare_kiosk_%s_chair' % tag, layer='fare_joinery')
    place(m, 'zombies_clipboard_wpaper', dxp, 4492.0, yaw=20.0, z=35.0, id='fare_kiosk_%s_clip' % tag, layer='fare_joinery')
    for s_ in range(3):
        for z_ in (70.0, 106.0):
            place(m, 'fixture_greece_wood_shelf_01', x0 + 40.0 + 80.0 * s_, YN - 9.0, yaw=0.0, z=z_, id=nid('fare_kshelf'), layer='fare_joinery')
    for s_ in range(3):                                                  # the shelves are full: ledgers, book groups, a crate
        for z_ in (70.0, 106.0):
            xx = x0 + 40.0 + 80.0 * s_
            for j, mdl in enumerate((('base_book_group_03a', 'base_book_group_03b', 'decor_book_large_02', 'com_office_book_red_flat') if (s_ + int(z_)) % 2 else ('base_book_group_01a', 'base_book_stack_02b', 'com_office_book_red_flat', 'base_book_group_03a'))[:3]):
                place(m, mdl, xx - 12.0 + 12.0 * j, YN - 9.0, yaw=0.0, z=z_ + 6.1, id=nid('fare_kbook'), layer='fare_dress')
    place(m, 'crate_wood_closed_iw6', x0 + 40.0, YN - 14.0, yaw=0.0, z=0.0, clip=16.0, id='fare_kiosk_%s_crate' % tag, layer='fare_dress')
    for i, (a_, b_) in enumerate(wins):                                  # tokens on each brass tray: a stack of three and two flat
        cxm = (a_ + b_) / 2.0
        for zc in (44.1, 45.2, 46.3):
            place(m, 'cp_disco_peep_show_coin', cxm - 8.0, yf - 6.0, yaw=0.0, z=zc, id=nid('fare_coin'), layer='fare_dress')
        place(m, 'cp_disco_peep_show_coin', cxm + 6.0, yf - 6.0, yaw=0.0, z=44.1, id=nid('fare_coin'), layer='fare_dress')
        place(m, 'cp_disco_peep_show_coin', cxm + 9.0, yf - 10.0, yaw=0.0, z=44.1, id=nid('fare_coin'), layer='fare_dress')
    for i, dxr in enumerate((-30.0, 0.0, 30.0)):                         # ticket forms racks and a cash stack on the desk
        place(m, 'furniture_rack_forms_iw6', dxp + dxr * 0.0, 4440.0 + dxr, yaw=0.0 if tag == 'e' else 180.0, z=35.0, id=nid('fare_rack'), layer='fare_dress')
    place(m, 'cp_disco_cash_stack', dxp - side * 4.0, 4500.0, yaw=90.0, z=35.0, id=nid('fare_cash'), layer='fare_dress')
    wallx = (x1 - 12.5) if tag == 'w' else (x0 + 12.5)                    # a cork board on the inner side wall with the notices on it
    place(m, 'ch_corkboard_metaltrim_4x8', wallx, 4500.0, yaw=(180.0 if tag == 'w' else 0.0), z=96.0, id=nid('fare_cork'), layer='fare_dress')
    for j in range(3):
        B.sign(m, image=r'C:/studio-data/sz/film/art/arcade/notice_%d.png' % (1 + (j + (0 if tag == 'w' else 1)) % 4), at=(wallx + (-0.9 if tag == 'w' else 0.9), 4468.0 + 30.0 * j, 120.0 + 8.0 * (j % 2)),
               normal=(-1.0 if tag == 'w' else 1.0, 0.0, 0.0), size=(14.0, 19.0), layer='fare_dress', id=nid('fare_cnote'))
    B.sign(m, image=r'C:/studio-data/sz/film/art/arcade/poster_station_zero.png', at=((x0 - 0.9) if tag == 'e' else (x0 - 0.9), 4540.0 if False else 4420.0, 100.0), normal=(-1.0, 0.0, 0.0), size=(40.0, 60.0),
           layer='fare_dress', id='fare_kposter_%s' % tag) if k['door_x'] != x0 else None
    place(m, 'com_filecabinetblackclosed', (x0 + 30.0) if tag == 'w' else (x1 - 30.0), 4552.0, yaw=0.0, clip=50.0, id='fare_kiosk_%s_files' % tag, layer='fare_joinery')
    # spawner inside (walk-in), facing the door
    B.spawner(m, k['spawn'][:2] + (0.0,), k['spawn'][2], layer='fare_gameplay', id='fare_spawn_booth_%s' % tag)


def kiosk_trim(m, tag, k):
    """the booth body as a 1978 kiosk: a plinth round the foot, pilasters with a base and a capital between the windows and at the ends, raised panel fields over each window,
    a stepped cornice under the fascia, raised panels on the side faces (door on the outer one)"""
    x0, x1, yf = k['x0'], k['x1'], 4384.0
    cut = [(x0 + 28.0 + 76.0 * i, x0 + 88.0 + 76.0 * i) for i in range(3)]
    gaps = [(x0, cut[0][0]), (cut[0][1], cut[1][0]), (cut[1][1], cut[2][0]), (cut[2][1], x1)]
    yp = yf - 3.0                                                       # the pilasters stand 3 proud of the front face (the counter is below z 40)
    for a, b in gaps:
        rbox([a + 1.0, yp, 44.0, b - 1.0, yf, 170.0], MAT['cream'], c=0.8)               # the shaft
        rbox([a - 1.0, yp - 1.5, 40.0, b + 1.0, yf, 48.0], MAT['cream'], c=1.0)          # the base
        rbox([a - 1.5, yp - 2.0, 166.0, b + 1.5, yf, 174.0], MAT['cream'], c=1.2)        # the capital
        rbox([a + 4.0, yp - 0.4, 58.0, b - 4.0, yp, 156.0], MAT['steel'], c=0.3)         # a recessed field in the shaft
    for i, (a, b) in enumerate(cut):                                    # the fields over each window
        rbox([a + 1.0, yf - 1.4, 128.0, b - 1.0, yf, 166.0], MAT['cream'], c=0.6)
        rbox([a + 5.0, yf - 2.0, 132.0, b - 5.0, yf - 1.4, 162.0], MAT['steel'], c=0.4)
    # F7 (review 12: 'flat grey panels above the windows'): each field carries a brass framed picture, the fare table / zone map and two timetable notices
    art = r'C:/studio-data/sz/film/art/arcade'
    mp = os.path.join(ART, 'map_zero.png')
    for i, (a_, b_) in enumerate(cut):
        cxm = (a_ + b_) / 2.0
        if i == 1:
            for j, dx in enumerate((-12.5, 12.5)):
                B.sign(m, image=os.path.join(art, 'notice_%d.png' % (1 + (i + j + (tag == 'e')) % 4)), at=(cxm + dx, yf - 2.4, 147.0), normal=(0.0, -1.0, 0.0), size=(21.0, 28.0), layer='fare_joinery', id='fare_kiosk_%s_note_%d' % (tag, j))
        else:
            B.sign(m, image=mp, at=(cxm, yf - 2.4, 147.0), normal=(0.0, -1.0, 0.0), size=(44.0, 25.7), layer='fare_joinery', id='fare_kiosk_%s_map_%d' % (tag, i))
        for bx in ([cxm - 25.0, yf - 3.0, 132.0, cxm + 25.0, yf - 2.2, 133.4], [cxm - 25.0, yf - 3.0, 160.6, cxm + 25.0, yf - 2.2, 162.0], [cxm - 25.0, yf - 3.0, 132.0, cxm - 23.6, yf - 2.2, 162.0], [cxm + 23.6, yf - 3.0, 132.0, cxm + 25.0, yf - 2.2, 162.0]):
            rbox(bx, MAT['brass'], c=0.2)
    rbox([x0 - 3.0, yf - 6.0, 174.0, x1 + 3.0, yf + 1.0, 177.0], MAT['cream'], c=0.8)       # the cornice, two steps under the fascia
    rbox([x0 - 5.0, yf - 9.0, 176.5, x1 + 5.0, yf + 1.0, 179.5], MAT['cream'], c=0.8)
    # plinth: a charcoal skirt round the foot of the body on the sides and the front's ends
    for a, b in ((x0 - 1.5, x0 + 28.0), (x1 - 28.0, x1 + 1.5)):
        rbox([a, yf - 4.5, 0.0, b, yf + 12.0, 14.0], MAT['dark'], c=1.2)
    for xs in (x0, x1):
        sg = -1.0 if xs == x0 else 1.0
        xa, xb = (xs - 1.4, xs) if sg < 0 else (xs, xs + 1.4)
        rbox([xa - (1.0 if sg < 0 else 0), yf + 12.0, 0.0, xb + (1.0 if sg > 0 else 0), YN, 14.0], MAT['dark'], c=0.8)
        yy = yf + 18.0
        while yy + 40.0 < YN - 6.0:                                       # raised panel fields on the side faces, the door's opening (y 4440..4536) on the outer face left clear
            outer = (xs == x0) == (k['door_x'] == x0)
            if not (outer and yy + 40.0 > 4434.0 and yy < 4542.0):
                rbox([xa, yy, 24.0, xb, yy + 40.0, 150.0], MAT['cream'], c=0.5)
                rbox([xa - (0.6 if sg < 0 else 0), yy + 5.0, 32.0, xb + (0.6 if sg > 0 else 0), yy + 35.0, 142.0], MAT['steel'], c=0.3)
            yy += 48.0


def zero_token(m):
    """the Zero token on display on the west booth's counter (hook H10): a gold disc under a glass dome, a plinth"""
    cx, cy = -516.0, 4372.0
    plinth = P.bevel_box(cx - 8.0, cy - 8.0, 40.0, cx + 8.0, cy + 8.0, 48.0, c=1.0, top=1.0)
    SOUP.add(MAT['wood2'], plinth)
    mesh(m, 'fare_token', MAT['brass'], G.cylinder((cx, cy, 48.0), (cx, cy, 49.4), 4.4, 20), layer='fare_dress')
    rings = [(54.0, 8.0), (60.0, 7.2), (66.0, 5.2), (69.0, 2.4)]
    dome = G.merge(*[G.cylinder((cx, cy, z0), (cx, cy, z1), r, 16, caps=False) for (z0, r), (z1, _) in zip(rings, rings[1:])]) if False else G.cylinder((cx, cy, 48.0), (cx, cy, 66.0), 7.0, 16, caps=False)
    mesh(m, 'fare_token_dome', MAT['glass'], dome, layer='fare_dress')


def lost_property(m):
    """the Lost Property window in the north wall, west of the west booth: a counter window into a lit recess with shelves of luggage"""
    m.use('fare_joinery')
    x0, x1 = -1000.0, -800.0
    counter(m, 'fare_lp_counter', x0, x1, 4506.0, YN)
    # the frame, the half-lowered grille, the recess shelves behind
    for nm, bx in (('l', [x0, 4506.0, 40.0, x0 + 8.0, YN, 150.0]), ('r', [x1 - 8.0, 4506.0, 40.0, x1, YN, 150.0]), ('t', [x0, 4506.0, 128.0, x1, YN, 150.0])):
        rbox(bx, MAT['cream'])
    B.clip(m, [x0, 4506.0, 40.0, x1, YN, 150.0], layer='fare_joinery', id='fare_lp_clip')
    for s_, z in enumerate((44.0, 78.0)):
        for xx in (x0 + 36.0, x0 + 90.0, x0 + 144.0):
            place(m, 'fixture_greece_wood_shelf_01', xx, YN - 9.0, yaw=0.0, z=z, id=nid('fare_lpshelf'), layer='fare_joinery')
    B.sign(m, text='LOST PROPERTY', at=((x0 + x1) / 2.0, 4503.0, 168.0), normal=(0.0, -1.0, 0.0), size=(150.0, 20.0), font='bahnschrift', color=[0.95, 0.9, 0.8], background=[0.1, 0.12, 0.1],
           emissive=0.35, layer='fare_joinery', id='fare_lp_sign')
    for i, (mdl, xx, zz) in enumerate((('misc_luxury_bag_01', -960.0, 47.0), ('misc_luxury_bag_02', -930.0, 47.0), ('misc_duffelbag_01', -880.0, 47.0), ('misc_luxury_bag_03', -840.0, 47.0),
                                       ('misc_luxury_bag_01', -950.0, 81.0), ('misc_luxury_bag_02', -905.0, 81.0), ('misc_luxury_bag_03', -860.0, 81.0))):
        place(m, mdl, xx, YN - 12.0, yaw=190.0 + 17.0 * i, z=zz, id='fare_lp_goods_%d' % i, layer='fare_dress')
    B.fixture(m, 'desk_lamp', (-1000.0 + 24.0, 4540.0, 44.0), 0.0, group='emergency', bake='baked', layer='fare_lights', intensity=0.6, radius=0.8, id='fare_lp_lamp')


def announcer(m):
    """the Announcer's Booth window high in the east wall (hook H4): wired glass over a hollow cell with its floor at z 142: a desk, a chair with a cardigan on it, a microphone and a red lamp"""
    m.use('fare_joinery')
    y0, y1, z0, z1 = AWIN
    rbox([XE - 3.0, y0 - 8.0, z0 - 8.0, XE + 0.0, y0, z1 + 8.0], MAT['black'])         # the frame round the opening, on the hall's face
    rbox([XE - 3.0, y1, z0 - 8.0, XE + 0.0, y1 + 8.0, z1 + 8.0], MAT['black'])
    rbox([XE - 3.0, y0 - 8.0, z0 - 8.0, XE + 0.0, y1 + 8.0, z0], MAT['black'])
    rbox([XE - 3.0, y0 - 8.0, z1, XE + 0.0, y1 + 8.0, z1 + 8.0], MAT['black'])
    B.clip(m, [XE + 5.0, y0, z0, XE + 7.0, y1, z1], layer='fare_joinery', id='fare_ann_clip')
    rbox([XE + 5.4, y0, z0, XE + 6.6, y1, z1], MAT['glass'])
    for k in range(1, 6):
        rbox([XE + 4.8, y0 + 33.0 * k - 0.5, z0, XE + 5.3, y0 + 33.0 * k + 0.5, z1], MAT['alu'])
    for k in range(1, 4):
        rbox([XE + 4.8, y0, z0 + 28.0 * k - 0.5, XE + 5.3, y1, z0 + 28.0 * k + 0.5], MAT['alu'])
    # the cell: floor, ceiling, back and side walls in cream painted plaster, a wall of acoustic tile behind the desk
    fz = z0 - 8.0
    rbox([XE, y0 - 6.0, fz - 6.0, XE + 100.0, y1 + 6.0, fz], MAT['wood2'])
    rbox([XE, y0, z0 - 8.0, XE + 16.0, y1, z0], MAT['cream'])           # the sill and the reveals through the wall's thickness
    rbox([XE, y0, z1, XE + 16.0, y1, z1 + 0.5], MAT['cream'])
    rbox([XE, y0 - 6.0, z1, XE + 100.0, y1 + 6.0, z1 + 6.0], MAT['plaster'])
    rbox([XE + 98.0, y0 - 6.0, fz, XE + 104.0, y1 + 6.0, z1 + 6.0], MAT['cream'])
    rbox([XE, y0 - 6.0, fz, XE + 100.0, y0, z1 + 6.0], MAT['cream'])
    rbox([XE, y1, fz, XE + 100.0, y1 + 6.0, z1 + 6.0], MAT['cream'])
    rbox([XE + 94.0, y0 + 6.0, fz + 30.0, XE + 98.0, y1 - 6.0, z1 - 10.0], MAT['cream'])
    B.sign(m, text='ON AIR', at=(XE - 0.5, (y0 + y1) / 2.0, z1 + 18.0), normal=(-1.0, 0.0, 0.0), size=(80.0, 20.0), font='bahnschrift', color=[1.0, 0.18, 0.12], background=[0.16, 0.02, 0.02],
           emissive=1.4, layer='fare_joinery', id='fare_ann_onair')
    place(m, 'lab_desk_02', XE + 34.0, (y0 + y1) / 2.0, yaw=0.0, z=fz, id='fare_ann_desk', layer='fare_joinery')            # the desk
    place(m, 'cp_disco_restaurant_chair_lod0', XE + 76.0, (y0 + y1) / 2.0, yaw=180.0, z=fz, id='fare_ann_chair', layer='fare_dress')
    place(m, 'p7_clothes_womens_crumpled_01_blouse', XE + 80.0, (y0 + y1) / 2.0, yaw=90.0, z=fz + 18.0, id='fare_ann_cardigan', layer='fare_dress')
    place(m, 'cp_disco_microphone', XE + 26.0, (y0 + y1) / 2.0, yaw=0.0, z=fz + 35.0 + 5.2, id='fare_ann_mic', layer='fare_dress')
    place(m, 'lag_portable_radio', XE + 30.0, y0 + 56.0, yaw=60.0, z=fz + 35.0, id='fare_ann_radio', layer='fare_dress')
    place(m, 'hjk_clipboard_wpaper', XE + 36.0, y1 - 60.0, yaw=20.0, z=fz + 35.0, id='fare_ann_papers', layer='fare_dress')
    B.fixture(m, 'desk_lamp', (XE + 24.0, y1 - 48.0, fz + 28.0), 180.0, color=(1.0, 0.12, 0.05), bake='baked', intensity=1.2, radius=0.8, group='emergency', layer='fare_lights', id='fare_ann_redlamp')


def door_d5(m):
    m.use('fare_joinery')
    y0, y1 = D5[0], D5[1]
    # a steel counter door set in the east wall's thickness: frame, leaf, the shutter half down over a counter hatch, the sign over it
    rbox([XE - 0.2, y0 - 6.0, 0.0, X1 - 4.0, y0, D5[3] + 6.0], MAT['steel2'])
    rbox([XE - 0.2, y1, 0.0, X1 - 4.0, y1 + 6.0, D5[3] + 6.0], MAT['steel2'])
    rbox([XE - 0.2, y0, D5[3], X1 - 4.0, y1, D5[3] + 6.0], MAT['steel2'])
    rbox([X1 - 8.0, y0, 0.0, X1 - 4.0, y1, D5[3]], MAT['steel'], c=0.8)
    B.clip(m, [X1 - 8.0, y0, 0.0, X1 - 4.0, y1, D5[3]], layer='fare_joinery', id='fare_d5_clip')
    for k in range(5):
        rbox([X1 - 9.0, y0 + 8.0, 20.0 + 40.0 * k, X1 - 7.8, y1 - 8.0, 26.0 + 40.0 * k], MAT['steel2'])
    solid(m, [XE - 18.0, y0 + 12.0, 0.0, XE, y0 + 52.0, 42.0], MAT['wood'], clip_h=44.0, id='fare_d5_bench') if False else None
    B.sign(m, text='TRANSIT POLICE', at=(XE - 0.8, (y0 + y1) / 2.0, D5[3] + 20.0), normal=(-1.0, 0.0, 0.0), size=(150.0, 20.0), font='bahnschrift', color=[0.9, 0.93, 1.0],
           background=[0.05, 0.1, 0.25], emissive=0.35, layer='fare_joinery', id='fare_d5_sign')
    # D1: boards across the plug, the canopy sign over it
    for k, (z, tilt) in enumerate(((52.0, 4.0), (118.0, -3.0), (178.0, 5.0))):
        rbox([D1[0] - 10.0, YN - 3.0 - k * 0.3, z, D1[1] + 10.0, YN - 1.0 - k * 0.3, z + 14.0], MAT['wood2'])
    place(m, 'me_corrugated_metal8x8_holes', -200.0, YN - 3.0, yaw=0.0, z=48.0, scale=1.0, id='fare_d1_sheet_a', layer='fare_joinery')     # the plug's corrugated cover (these two models are also D3's shutter: the kit carries them)
    place(m, 'arch_rollup_door_bottom_dmg', -96.0, YN - 8.0, yaw=90.0, z=0.0, scale=1.0, id='fare_d1_bar', layer='fare_joinery')
    B.sign(m, text='STATION 0', at=((D1[0] + D1[1]) / 2.0, YN - 0.6, 262.0), normal=(0.0, -1.0, 0.0), size=(300.0, 40.0), font='bahnschrift', color=[1.0, 0.82, 0.4], background=[0.07, 0.05, 0.03],
           emissive=0.6, layer='fare_joinery', id='fare_d1_sign')
    for k, dx in enumerate((-140.0, 0.0, 140.0)):
        place(m, 'cp_disco_street_barricade', (D1[0] + D1[1]) / 2.0 + dx, YN - 40.0, yaw=0.0 if k != 1 else 8.0, clip=40.0, id='fare_d1_barricade_%d' % k, layer='fare_joinery') if 'cp_disco_street_barricade' in PARTS else None


# ================================================================================================ the annex: banquet, band, wall buys
def banquet(m):
    """F7 (review 12: 'a straight row of table and chairs with no context'): the gala left in a hurry. The tables are the stock tables but not a ruled line: two are turned and pushed aside, the cloths follow,
    chairs are thrown back at angles, five are over, platters, a punch bowl, a trophy, programmes, a podium with a microphone near the gates, banners tied from the stage to the columns."""
    m.use('fare_dress')
    tx, ty0 = 700.0, 3480.0
    TB = [(0.0, 0.0, 0.0), (4.0, 0.0, 4.0), (-6.0, 0.0, -5.0), (14.0, 2.0, 9.0), (52.0, 14.0, 26.0), (18.0, 0.0, -10.0), (-12.0, -2.0, -14.0), (-28.0, -6.0, -20.0)]       # F7b: table 4 pulled out at 26 degrees
    cen = []
    for i, (dx, dy, yw) in enumerate(TB):
        cx_, cy_ = tx + dx, ty0 + 71.0 * i + 35.0 + dy
        cen.append((cx_, cy_, yw))
        place(m, 'p7_table_oriental_wood_01', cx_, cy_, yaw=yw, clip=40.0, id='fare_table_%d' % i, layer='fare_joinery')
        place(m, 'ch_russian_table_cloth3', cx_, cy_ + 0.5, yaw=90.0 + yw, z=3.5, scale=0.93, id='fare_cloth_%d' % i, layer='fare_dress')
    L = 71.0 * 8
    import random
    rr = random.Random(61)
    n = 0
    fallen_set = {(2, -1), (5, 1), (6, -1), (3, 1), (7, 1)}
    for i in range(8):
        cx_, cy_, yw = cen[i]
        for side, sx, yaw0 in ((-1, -40.0, 0.0), (1, 40.0, 180.0)):
            ca_, sa_ = math.cos(math.radians(yw)), math.sin(math.radians(yw))
            y = cy_ + sx * sa_ + rr.uniform(-12, 12)
            x = cx_ + sx * ca_
            r = rr.random()
            if (i, side) in fallen_set:
                place(m, 'chair_folding_iw6', x + side * rr.uniform(20.0, 60.0), y + rr.uniform(-25, 25), yaw=yaw0 + rr.uniform(-70, 70), z=12.0, angles=[90.0 * (1 if side > 0 else -1), yaw0 + 10.0, 0.0], id='fare_chair_fallen_%d' % n, layer='fare_dress')
            elif r < 0.55:                          # pushed back, turned
                place(m, 'chair_folding_iw6', x + side * rr.uniform(14.0, 50.0), y + rr.uniform(-22, 22), yaw=yaw0 + rr.uniform(-80, 80), clip=34.0, id='fare_chair_%d' % n, layer='fare_dress')
            elif r < 0.7:                           # left square to the table, one missing from its place
                continue
            else:
                place(m, 'chair_folding_iw6', x + side * 4.0, y, yaw=yaw0 + rr.uniform(-8, 8), clip=34.0, id='fare_chair_%d' % n, layer='fare_dress')
            n += 1
    for i in range(8):                                             # place settings: glasses, plates, a few bottles
        cx_, cy_, yw = cen[i]
        for j, (ox, oy, mdl, sc) in enumerate(((-12.0, -10.0, 'p7_glassware_wine_01', 1.0), (12.0, 12.0, 'p7_glassware_wine_01', 1.0), (-10.0, 8.0, 'rp_trash_plate_03', 1.4), (10.0, -6.0, 'rp_trash_plate_03', 1.4))):
            if rr.random() < 0.18:
                continue
            ca, sa = math.cos(math.radians(yw)), math.sin(math.radians(yw))
            place(m, mdl, cx_ + ox * ca - oy * sa, cy_ + ox * sa + oy * ca, yaw=rr.uniform(0, 360), z=40.4, scale=sc, id='fare_set_%d_%d' % (i, j), layer='fare_dress')
    for i, k in enumerate((1, 4, 6)):                              # platters of what was left, a punch bowl, a trophy for the gala's winner
        cx_, cy_, yw = cen[k]
        place(m, 'metal_serving_tray_01', cx_, cy_ - 8.0, yaw=yw + 90.0, z=40.4, scale=1.5, id='fare_platter_%d' % i, layer='fare_dress')
        place(m, 'decor_prop_empty_bowl', cx_ + 4.0, cy_ + 16.0, z=40.4, scale=1.0 + 0.5 * (i == 1), id='fare_bowl_%d' % i, layer='fare_dress')
    place(m, 'cp_disco_trophy', cen[3][0], cen[3][1], z=40.4, scale=1.6, id='fare_trophy', layer='fare_dress')
    for i, k in enumerate((0, 2, 5, 7)):
        cx_, cy_, yw = cen[k]
        place(m, 'hjk_clipboard_wpaper', cx_ + 6.0, cy_ + 20.0, yaw=rr.uniform(0, 360), z=40.4, scale=1.3, id='fare_programme_%d' % i, layer='fare_dress')
    for i, k in enumerate((1, 3, 6)):
        cx_, cy_, yw = cen[k]
        place(m, 'p7_candle_tall', cx_, cy_ - 22.0, z=40.4, id='fare_candle_%d' % i, layer='fare_dress')
    place(m, 'iw7_foliage_flower_bouquet_jar_01', cen[2][0], cen[2][1] + 4.0, z=40.4, id='fare_bouquet_a', layer='fare_dress')
    place(m, 'iw7_foliage_flower_bouquet_jar_01', cen[5][0], cen[5][1] - 6.0, z=40.4, id='fare_bouquet_b', layer='fare_dress')
    place(m, 'misc_bottle_wine_01', cen[1][0] + 4.0, cen[1][1] + 10.0, z=40.4, id='fare_bottle_a', layer='fare_dress')
    place(m, 'misc_bottle_wine_01', cen[6][0] - 6.0, cen[6][1] + 10.0, z=40.4, angles=[0.0, 20.0, 88.0], id='fare_bottle_b', layer='fare_dress')
    for i, (x, y, mdl) in enumerate(((660.0, ty0 - 30.0, 'balloon_on_string_1_red'), (770.0, ty0 - 24.0, 'balloon_on_string_2_yellow'), (700.0, ty0 + L + 30.0, 'balloon_on_string_3_blue'),
                                      (790.0, ty0 + L + 20.0, 'balloon_on_string_4_orange'))):
        place(m, mdl, x, y, id='fare_balloon_%d' % i, layer='fare_dress')
    place(m, 'foliage_dub_potted_palm_01', 930.0, 4540.0, clip=40.0, id='fare_palm_a', layer='fare_dress')
    place(m, 'foliage_dub_potted_palm_01', 520.0, 4540.0, clip=40.0, id='fare_palm_b', layer='fare_dress')
    # the podium and its microphone near the gates (the opening speech before the ribbon was cut)
    place(m, 'ctl_furniture_side_table_fancy', -230.0, 3350.0, yaw=0.0, clip=True, id='fare_podium', layer='fare_joinery')
    place(m, 'cp_disco_microphone', -230.0, 3350.0, z=49.0, id='fare_podium_mic', layer='fare_dress')
    place(m, 'cp_disco_mic_stand_tall', -190.0, 3358.0, yaw=200.0, clip=True, id='fare_podium_stand', layer='fare_dress')
    place(m, 'cp_disco_trophy', -218.0, 3350.0, z=49.0, id='fare_podium_cup', layer='fare_dress')
    # F8 (review 13: the gala must be legible): the Arcade's banner over the banquet and the stage, two sided, on wires to the ceiling, bunting strips from its ends to the first two columns
    art = r'C:/studio-data/sz/film/art/arcade'
    bx_, byc, bz = 700.0, 3880.0, 135.0              # on the table line's axis, low enough to be in the frame of the banquet, announcer and long west cameras (the first F8 try at x 560, z 235 was out of every frame)
    for sg, tag in ((1.0, 'a'), (-1.0, 'b')):
        B.sign(m, image=art + '/banner_new_year.png', at=(bx_ - sg * 3.3, byc, bz), normal=(sg, 0.0, 0.0), size=(320.0, 48.0), layer='fare_dress', id='fare_banner_ny_%s' % tag)
    for k, yy in enumerate((byc - 160.0, byc + 160.0)):
        rbox([bx_ - 0.2, yy - 0.2, bz + 24.0, bx_ + 0.2, yy + 0.2, CEIL_Z], MAT['tbar'])
        ex, ey, cx2, cy2 = bx_, yy, 216.0, 3880.0                   # a strip from the banner's end to the face of the middle column
        dx, dy = cx2 - ex, cy2 - ey
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        for sg, tag in ((1.0, 'a'), (-1.0, 'b')):
            B.sign(m, image=art + '/bunting_strip.png', at=((ex + cx2) / 2.0 - sg * nx * 0.3, (ey + cy2) / 2.0 - sg * ny * 0.3, bz + 1.0), normal=(sg * nx, sg * ny, 0.0), size=(ln, ln / 10.67), layer='fare_dress', id='fare_bunt_ny_%d%s' % (k, tag))
    for k, (ax, ay, bx2, by2, z_) in enumerate(((216.0, 3598.0, 216.0, 3842.0, 258.0), (216.0, 3918.0, 216.0, 4162.0, 258.0))):
        ln = math.hypot(bx2 - ax, by2 - ay)
        B.prop(m, 'decor_ph_street_banner_flags_01_plain', (ax, ay, z_), yaw=math.degrees(math.atan2(by2 - ay, bx2 - ax)), scale=round(ln / 268.9, 3), layer='fare_dress', id='fare_banner_%d' % (k + 1))


def stand(m, x, y, yaw, tag, fallen=False):
    """a music stand: three-leg foot, a pole, the desk tilted back with its lip and a sheet on it (authored: no stock stand exists)"""
    a = math.radians(yaw)
    ca, sa = math.cos(a), math.sin(a)

    def T(parts):
        return (G.yaw_points(parts[0], (x, y, 0.0), yaw), parts[1])
    legs = G.merge(*[G.cylinder((0.0, 0.0, 4.0), (11.0 * math.cos(t), 11.0 * math.sin(t), 0.8), 0.5, 6) for t in (0.0, 2.094, 4.189)])
    pole = G.cylinder((0.0, 0.0, 4.0), (0.0, 0.0, 44.0), 0.55, 8)
    desk = G.merge(G.cylinder((-7.0, -9.0, 44.0), (-7.0, 9.0, 44.0), 0.7, 6), G.cylinder((-7.0, -9.0, 44.0), (-12.0, -9.0, 58.0), 0.6, 6), G.cylinder((-7.0, 9.0, 44.0), (-12.0, 9.0, 58.0), 0.6, 6),
                   G.cylinder((-12.0, -9.0, 58.0), (-12.0, 9.0, 58.0), 0.6, 6), G.cylinder((-7.0, -9.0, 44.0), (-7.0, 9.0, 44.0), 0.9, 6))
    if fallen:
        pts = G.merge(legs, pole, desk)
        # tipped over: rotate about the y axis by 82 degrees
        t = math.radians(82.0)
        q = []
        for tri in pts[0]:
            q.append([(p[0] * math.cos(t) + p[2] * math.sin(t), p[1], -p[0] * math.sin(t) + p[2] * math.cos(t) + 9.0) for p in tri])
        mesh(m, 'fare_stand_%s' % tag, MAT['black'], (G.yaw_points(q, (x, y, 0.0), yaw), pts[1]), layer='fare_dress')
        return
    mesh(m, 'fare_stand_%s' % tag, MAT['black'], T(G.merge(legs, pole, desk)), layer='fare_dress')
    sheet = P.bevel_box(-13.0, -8.0, 47.0, -11.0, 8.0, 56.0, c=0.2, top=0.2)
    SOUP.add(MAT['white'], [[(p[0] * ca - p[1] * sa + x, p[0] * sa + p[1] * ca + y, p[2]) for p in tri] for tri in sheet])
    B.clip(m, [x - 10.0, y - 10.0, 0.0, x + 10.0, y + 10.0, 40.0], layer='fare_dress', id='fare_stand_clip_%s' % tag) if False else None


def band(m):
    m.use('fare_dress')
    bx0, bx1, by0, by1 = 640.0, 940.0, 3240.0, 3430.0
    solid(m, [bx0, by0, 0.0, bx1, by1, 12.0], MAT['wood'], clip_h=12.0, id='fare_riser', c=1.5)
    rbox([bx0 - 2.0, by1 - 1.0, 11.0, bx1 + 2.0, by1 + 2.0, 12.5], MAT['brass'])
    k = 0
    for row, y in enumerate((3290.0, 3345.0, 3400.0)):
        for col in range(3):
            x = 690.0 + 80.0 * col + (15.0 if row % 2 else 0.0)
            yaw = 270.0 + (row - 1) * 8.0
            fallen = (row, col) in ((1, 1), (2, 0))
            stand(m, x, y, yaw, 's%d' % k, fallen=fallen)
            if not fallen:
                place(m, 'chair_folding_iw6', x + 24.0, y, yaw=90.0 + 5.0 * row, z=12.0, id='fare_bandchair_%d' % k, layer='fare_dress')
            k += 1
    place(m, 'cp_disco_punk_drum_01', 900.0, 3280.0, yaw=270.0, z=12.0, clip=34.0, id='fare_snare', layer='fare_dress')
    place(m, 'cp_disco_punk_drum_stool_01', 868.0, 3280.0, yaw=0.0, z=12.0, id='fare_drumstool', layer='fare_dress')
    place(m, 'cp_disco_punk_drum_cymbol_01', 912.0, 3330.0, yaw=0.0, z=12.0, id='fare_cymbal', layer='fare_dress')
    place(m, 'zmb_rave_boom_speaker_01', 930.0, 3390.0, yaw=250.0, z=12.0, clip=40.0, id='fare_pa_speaker', layer='fare_dress')
    # F7 (review 12: 'a plain black block'): the riser becomes a stage. A red skirt with pleats under the brass edge, two steps, mic stands (one knocked over), a second drum, a second speaker
    # on the other wing, instrument cases and bags, stage lights hung over the front (their light is in fare_dress)
    rbox([bx0 - 2.0, by1 - 0.5, 0.0, bx1 + 2.0, by1 + 2.5, 11.0], MAT['red'], c=0.5)
    for q in range(int((bx1 - bx0) / 18.0) + 1):
        rbox([bx0 + 18.0 * q - 1.0, by1 + 2.4, 0.5, bx0 + 18.0 * q + 1.0, by1 + 3.3, 10.5], MAT['wood'], c=0.2)
    for k2, (sx0, sx1) in enumerate(((676.0, 736.0), (836.0, 886.0))):
        solid(m, [sx0, by1 + 2.5, 0.0, sx1, by1 + 20.0, 6.0], MAT['wood'], clip_h=6.0, id='fare_stage_step_%d' % k2, c=0.8)
        rbox([sx0, by1 + 2.5, 6.0, sx1, by1 + 8.0, 6.6], MAT['rubber'])
    place(m, 'cp_disco_mic_stand_boom', 770.0, 3412.0, yaw=70.0, z=12.0, id='fare_mic_boom', layer='fare_dress')
    place(m, 'cp_disco_mic_stand_tall', 820.0, 3405.0, yaw=0.0, z=12.0, id='fare_mic_tall', layer='fare_dress')
    place(m, 'cp_disco_mic_stand_short', 722.0, 3402.0, yaw=0.0, z=12.0 + 3.0, angles=[0.0, 40.0, 85.0], id='fare_mic_fallen', layer='fare_dress')
    place(m, 'cp_disco_punk_drum_02', 880.0, 3312.0, yaw=200.0, z=12.0, clip=34.0, id='fare_drum2', layer='fare_dress')
    place(m, 'zmb_rave_boom_speaker_01', 655.0, 3392.0, yaw=290.0, z=12.0, clip=40.0, id='fare_pa_speaker_w', layer='fare_dress')
    for k2, (x, y, yw) in enumerate(((650.0, 3262.0, 15.0), (672.0, 3258.0, 80.0), (932.0, 3330.0, 100.0))):
        place(m, 'cp_disco_equipment_duffle_bag_01', x, y, yaw=yw, z=12.0 + 5.2, id='fare_instr_bag_%d' % k2, layer='fare_dress')
    for k2, x in enumerate((760.0, 900.0)):                                   # stage lights on the ceiling over the front edge
        place(m, 'light_interior_ceiling_spotlight_01_on', x, 3452.0, yaw=90.0, z=BEAM[0], id='fare_stagelamp_%d' % k2, layer='fare_dress')
    # the bunting: three strips across the hall on wires from the beams (the Arcade's strip picture, two sided)
    for k, (xx, yy) in enumerate(((-300.0, 3700.0), (60.0, 4000.0), (480.0, 3600.0))):
        for s, tag in ((1.0, 'a'), (-1.0, 'b')):
            B.sign(m, image=os.path.join(r'C:\studio-data\sz\film\art\arcade', 'bunting_strip.png'), at=(xx, yy - s * 0.3, 270.0), normal=(0.0, -s, 0.0), size=(256.0, 24.0), layer='fare_dress',
                   id='fare_bunting_%d%s' % (k, tag))
        for j, dx in enumerate((-128.0, 128.0)):
            rbox([xx + dx - 0.2, yy - 0.2, 290.0, xx + dx + 0.2, yy + 0.2, RZ if (BAY[0] < xx < BAY[2] and BAY[1] < yy < BAY[3]) else BEAM[0]], MAT['trim'])


def gameplay(m):
    m.use('fare_gameplay')
    B.zone(m, 'fare_annex', [400.0, Y0, -16.0, X1, Y1, H + 14.0])
    B.link(m, 'ticket_hall', 'fare_annex')
    B.wallbuy(m, (XW + 6.0, 3600.0, 0.0), 'shotgun', 750, 0.0, layer='fare_gameplay', id='fare_buy_shotgun')
    B.wallbuy(m, (100.0, YS + 6.0, 0.0), 'smg', 1250, 90.0, layer='fare_gameplay', id='fare_buy_smg')
    B.spawner(m, (590.0, 3700.0, 0.0), 180.0, id='fare_spawn_annex_floor')
    B.spawner(m, (930.0, 3500.0, 0.0), 180.0, kind='wall', id='fare_spawn_vent_e1')
    B.spawner(m, (920.0, 4320.0, 0.0), 180.0, kind='wall', id='fare_spawn_vent_e2')
    B.spawner(m, (560.0, 3600.0, 320.0), 270.0, kind='ceiling', id='fare_spawn_hatch')
    B.spawner(m, (620.0, 4300.0, 0.0), 180.0, id='fare_spawn_floor_ne')
    B.spawner(m, (-300.0, 4340.0, 0.0), 270.0, id='fare_spawn_floor_booth')
    vent(m, XE - 1.6, 3500.0, 'x') if False else None
    for y in (3500.0, 4320.0):                                       # the east wall's vents (the wall spawners above face west out of them)
        SOUP.add(MAT['black'], P.bevel_box(XE - 1.4, y - 30.0, 2.0, XE - 0.3 + 0.0, y + 30.0, 46.0, c=0.4, top=0.4))
        SOUP.add(MAT['vent'], P.quad((XE - 1.6, y + 26.0, 6.0), (XE - 1.6, y - 26.0, 6.0), (XE - 1.6, y - 26.0, 42.0), (XE - 1.6, y + 26.0, 42.0)))


def cameras(m):
    m.use('fare_cams')
    cams = [('fare_board', (-96.0, 3900.0, 62.0), 270.0, 14.0), ('fare_entrance', (-96.0, 4560.0, 62.0), 270.0, -4.0), ('fare_gates', (-480.0, 3640.0, 62.0), 258.0, 6.0),
            ('fare_booth_w', (-400.0, 4180.0, 64.0), 120.0, -6.0), ('fare_booth_e', (-100.0, 4200.0, 62.0), 40.0, 0.0), ('fare_long_east', (-1150.0, 3900.0, 62.0), 0.0, 4.0),
            ('fare_long_west', (900.0, 3880.0, 62.0), 180.0, 4.0), ('fare_banquet', (420.0, 3900.0, 62.0), 5.0, 2.0), ('fare_band', (590.0, 3600.0, 62.0), 307.0, 0.0),
            ('fare_announcer', (590.0, 3790.0, 62.0), 27.0, 16.0), ('fare_arcade_door', (-1130.0, 3900.0, 62.0), 355.0, 0.0), ('fare_lost_property', (-880.0, 4300.0, 62.0), 90.0, 0.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    global SOUP
    SOUP = P.Soup()
    _N.clear()
    for ly in ('fare_shell', 'fare_joinery', 'fare_dress', 'fare_lights', 'fare_gameplay', 'fare_cams'):
        m.add_layer(ly)
    linen_material(m)
    ceiling_material(m)
    shell(m)
    gates(m)
    for tag, k in KIOSKS.items():
        kiosk(m, tag, k)
    zero_token(m)
    lost_property(m)
    announcer(m)
    door_d5(m)
    banquet(m)
    band(m)
    gameplay(m)
    try:
        import fare_dress
        fare_dress.build(sys.modules[__name__], m)
    except ImportError:
        pass
    cameras(m)
    REPORT['trim_meshes'] = HB.put_soup(m, SOUP, 'fare_trim', layer='fare_shell')
    return {'layers': ['fare_shell', 'fare_joinery', 'fare_dress', 'fare_lights', 'fare_gameplay', 'fare_cams'], 'report': REPORT}
