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
D5 = (3700.0, 3892.0, 0.0, 224.0)          # east wall: the Transit Police Post's counter door (closed here)
COL_X = [-912.0 + 288.0 * k for k in range(7)]
COL_Y = (3540.0, 4180.0)
BEAM = (262.0, 312.0)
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
    'hazard': 'w/metal_painted_scratched_yellow', 'green': 'w/zmb_brushed_metal_01_blue',
}
SOUP = None
_N = {}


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
    B.floor(m, [X0, Y0, X1, Y1], 0.0, MAT['floor'], mode='both', id='fare_floor')
    B.ceiling(m, [X0, Y0, X1, Y1], H, MAT['slab'], id='fare_slab')
    B.wall(m, [400.0, Y0 - WT, 0.0, X1, Y0, H], MAT['tile'], axis='x', id='fare_wall_south_annex')
    B.wall(m, [XE, YS, 0.0, X1, Y1, H], MAT['tile'], axis='y', id='fare_wall_east')
    B.wall(m, [X0, YN, 0.0, X1, Y1, H], MAT['tile'], axis='x', openings=[(D1[0], D1[1], D1[2], D1[3])], id='fare_wall_north')
    # D1 closed: a rubble plug in the doorway (the Cordon's stair is that section's job), boards across it
    solid(m, [D1[0], YN, 0.0, D1[1], Y1, D1[3]], MAT['slab'], id='fare_d1_plug')
    # ---- the layered tile faces, 0.5 proud of the walls: foot grime painted
    foot = {'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 52.0, 'layer': 1}], 'z0': 0.0}
    south = P.wall_face('x', YS + 0.5, XW, XE, 0.0, H, +1, openings=[D3])
    west = P.wall_face('y', XW + 1.6, YS, YN, 0.0, H, +1, openings=[(D6[0], D6[1], D6[2], D6[3]), (D4[0], D4[1], D4[2], D4[3])])
    east = P.wall_face('y', XE - 0.5, YS, YN, 0.0, H, -1, openings=[(D5[0], D5[1], D5[2], D5[3])])
    north = P.wall_face('x', YN - 0.5, XW, XE, 0.0, H, -1, openings=[(D1[0], D1[1], D1[2], D1[3])])
    HB.put(m, HB.WALL_FIELD, south + west + east + north, 'fare_walls_render', layer='fare_shell', blend=foot)
    # ---- courses: skirting, charcoal dado with a brass cap, cornice (stock plain tile, bevelled)
    SK = [(0.2, 0.0), (2.0, 0.0), (2.0, 8.5), (1.0, 10.0), (0.2, 10.0)]
    DADO = [(0.2, 10.0), (1.8, 10.0), (1.8, 94.0), (1.2, 96.0), (0.2, 96.0)]
    BRASS = [(0.2, 96.0), (2.4, 96.0), (2.4, 101.0), (0.2, 101.0)]
    COR = [(0.2, 300.0), (2.0, 300.0), (2.0, 306.0), (5.0, 312.0), (5.0, 320.0), (0.2, 320.0)]
    D3s, D6s, D4s, D5s, D1s = [(D3[0] - 12, D3[1] + 12)], [(D6[0] - 12, D6[1] + 12), (D4[0] - 12, D4[1] + 12)], None, [(D5[0] - 12, D5[1] + 12)], [(D1[0] - 12, D1[1] + 12)]
    runs = [(((XW, YS), (XE, YS)), None)]
    for a, b in HB.spans(XW, XE, D3s):
        soup_run(m, (a, YS), (b, YS), SK, DADO, BRASS, COR)
    for a, b in HB.spans(YS, YN, D6s):
        soup_run(m, (XW, b), (XW, a), SK, DADO, BRASS, COR)
    for a, b in HB.spans(YS, YN, D5s):
        soup_run(m, (XE, a), (XE, b), SK, DADO, BRASS, COR)
    for a, b in HB.spans(XW, XE, D1s):
        soup_run(m, (b, YN), (a, YN), SK, DADO, BRASS, COR)
    # ---- the floor: relaid patches of the layered slate (the way the Arcade's floor reads as repaired), leaks and thresholds
    import random
    rr = random.Random(29)
    inlay = []
    for k, (x, y, w, d) in enumerate(((-780.0, 3330.0, 120.0, 90.0), (-420.0, 3350.0, 90.0, 70.0), (-1000.0, 4000.0, 80.0, 120.0), (-100.0, 4420.0, 180.0, 60.0), (540.0, 3860.0, 70.0, 150.0),
                                      (260.0, 3620.0, 100.0, 60.0), (-560.0, 4030.0, 130.0, 50.0), (760.0, 4400.0, 120.0, 80.0), (700.0, 3340.0, 90.0, 70.0), (-300.0, 3760.0, 60.0, 90.0))):
        cw, cd = rr.choice((0.35, 0.5)) * w, rr.choice((0.4, 0.55)) * d
        inlay += P.quad((x, y, 0.25), (x + w, y, 0.25), (x + w, y + d - cd, 0.25), (x, y + d - cd, 0.25))
        inlay += P.quad((x + cw, y + d - cd, 0.25), (x + w, y + d - cd, 0.25), (x + w, y + d, 0.25), (x + cw, y + d, 0.25))
    HB.put(m, '*763n_4', inlay, 'fare_floor_inlay', layer='fare_shell', blend={'paint': [], 'z0': 0.0}, size=64.0)
    # ---- the columns: two rows of seven, 40 square, charcoal foot, brass ring, white tile shaft, a capital under the beams
    cols = {k: [] for k in ('foot', 'low', 'ring', 'shaft', 'cap')}
    for cy in COL_Y:
        for cx in COL_X:
            cols['foot'] += P.bevel_box(cx - 23.0, cy - 23.0, 0.0, cx + 23.0, cy + 23.0, 14.0, c=2.0, top=2.0)
            cols['low'] += P.bevel_box(cx - 20.0, cy - 20.0, 14.0, cx + 20.0, cy + 20.0, 96.0, c=1.5, top=1.0)
            cols['ring'] += P.bevel_box(cx - 21.5, cy - 21.5, 96.0, cx + 21.5, cy + 21.5, 101.0, c=1.2, top=1.2)
            cols['shaft'] += P.bevel_box(cx - 20.0, cy - 20.0, 101.0, cx + 20.0, cy + 20.0, 282.0, c=1.5, top=1.0)
            cols['cap'] += P.bevel_box(cx - 29.0, cy - 29.0, 282.0, cx + 29.0, cy + 29.0, H, c=2.5, top=0.0)
            B.clip(m, [cx - 21.0, cy - 21.0, 0.0, cx + 21.0, cy + 21.0, 120.0], layer='fare_shell', id=nid('fare_col_clip'))
    HB.put(m, MAT['dark'], cols['foot'] + cols['low'], 'fare_col_dark', layer='fare_shell', size=32.0)
    HB.put(m, MAT['brass'], cols['ring'], 'fare_col_ring', layer='fare_shell')
    HB.put(m, HB.WALL_FIELD, cols['shaft'], 'fare_col_shaft', layer='fare_shell', blend={'paint': [{'type': 'foot', 'height': 10.0, 'falloff': 44.0, 'layer': 1}], 'z0': 101.0})
    HB.put(m, MAT['dark'], cols['cap'], 'fare_col_cap', layer='fare_shell', size=32.0)
    # ---- the beams: a girder along each column row and one across at every column, underside 262
    gs = P.Soup()
    for cy in COL_Y:
        p = P.ibeam((XW + 2.0, cy), (XE - 2.0, cy), BEAM[0], BEAM[1])
        gs.add(MAT['girder'], p['flange'])
        gs.add(MAT['girder'], p['web'])
    for cx in COL_X:
        p = P.ibeam((cx, YS + 2.0), (cx, YN - 2.0), BEAM[0] + 8.0, BEAM[1])
        gs.add(MAT['girder'], p['flange'])
        gs.add(MAT['girder'], p['web'])
    HB.put(m, HB.GIRDER, gs.t.pop(MAT['girder']), 'fare_girders', layer='fare_shell', blend={'paint': [{'type': 'foot', 'height': 14.0, 'falloff': 46.0, 'layer': 1}], 'z0': BEAM[0]})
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
    vent(m, XW + 2.2, 3480.0, 'x')                  # the base's wall spawner (-1136, 3480) faces east out of the west wall


def soup_run(m, a, b, SK, DADO, BRASS, COR):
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
BOARD = (-600.0, 3306.0, 226.0, 298.0)           # centre x, face y, z0, z1: six metres wide (236), hung over the gate line


def art_board():
    """the split-flap board's face: flap cells with their hairline, amber characters; every row the same night (the clocks all say 23:47)"""
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(ART, exist_ok=True)
    path = os.path.join(ART, 'board.png')
    if os.path.isfile(path):
        return path
    cols, rows = 30, 7
    cw, ch = 68, 86
    W, Hh = cols * cw + 24, rows * ch + 24
    im = Image.new('RGB', (W, Hh), (12, 11, 10))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', 'consolab.ttf'), 62)
    lines = ['TIME  TRAIN          TO          PL  ', '23:47 ZERO LINE 047  STATION 0   A   BOARDING', '23:47 ZERO LINE 047  STATION 0   A   BOARDING',
             '23:47 ZERO LINE 047  STATION 0   A   BOARDING', '23:47 ZERO LINE 047  STATION 0   A   BOARDING', '23:47 ZERO LINE 047  STATION 0   A   NOW BOARDING',
             '                                         ']
    lines[0] = 'TIME  TRAIN          TO          PL  STATUS'
    for r in range(rows):
        txt = lines[r].ljust(cols)
        for c in range(cols):
            x, y = 12 + c * cw, 12 + r * ch
            d.rounded_rectangle([x + 3, y + 4, x + cw - 3, y + ch - 4], radius=8, fill=(26, 24, 22))
            d.line([x + 3, y + ch // 2, x + cw - 3, y + ch // 2], fill=(6, 6, 6), width=3)
            ch_ = txt[c]
            if ch_ != ' ':
                col = (255, 176, 40) if r else (200, 190, 170)
                d.text((x + cw // 2, y + ch // 2 - 2), ch_, font=f, fill=col, anchor='mm')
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
        rbox([x - 0.8, fy - 8.0, z1 + 8.0, x + 0.8, fy - 6.4, H], MAT['trim'])
    B.sign(m, image=art_board(), at=(cx, fy, (z0 + z1) / 2.0), normal=(0.0, 1.0, 0.0), size=(236.0, 72.0), emissive=0.45, layer='fare_joinery', id='fare_board_face')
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
    B.wall(m, [x0, yf, 0.0, x1, yf + 12.0, 176.0], MAT['wood'], axis='x', openings=ops, id='fare_kiosk_%s_front' % tag)
    B.clip(m, [x0, yf, 0.0, x1, yf + 12.0, 140.0], layer='fare_joinery', id='fare_kiosk_%s_front_clip' % tag)
    dw = (4440.0, 4536.0)
    left, right = (x0, x0 + 12.0), (x1 - 12.0, x1)
    outer = left if k['door_x'] == x0 else right
    inner = right if outer is left else left
    B.wall(m, [inner[0], yf + 12.0, 0.0, inner[1], YN, 176.0], MAT['wood'], axis='y', id='fare_kiosk_%s_inner' % tag)
    B.wall(m, [outer[0], yf + 12.0, 0.0, outer[1], YN, 176.0], MAT['wood'], axis='y', openings=[(dw[0], dw[1], 0.0, 100.0)], id='fare_kiosk_%s_outer' % tag)
    B.ceiling(m, [x0, yf, x1, YN], 176.0, MAT['plaster'], id='fare_kiosk_%s_roof' % tag)
    B.floor(m, [x0 + 12.0, yf + 12.0, x1 - 12.0, YN], 0.3, 'w/concrete_tiles_01', mode='render', id='fare_kiosk_%s_floor' % tag)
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
    solid(m, [x0, yf - 14.0, 0.0, x1, yf, 40.0], MAT['wood'], clip_h=44.0, id='fare_kiosk_%s_counter' % tag)
    rbox([x0 - 2.0, yf - 16.0, 38.0, x1 + 2.0, yf + 1.0, 42.0], MAT['wood2'])
    rbox([x0 - 3.0, yf - 4.0, 176.0, x1 + 3.0, yf + 6.0, 206.0], MAT['black'], c=2.0)
    B.sign(m, text='TOKENS', at=((x0 + x1) / 2.0, yf - 4.2, 191.0), normal=(0.0, -1.0, 0.0), size=(150.0, 22.0), font='bahnschrift', color=[1.0, 0.78, 0.35], emissive=0.5,
           layer='fare_joinery', id='fare_kiosk_%s_sign' % tag)
    # inside: a desk, a stool, the till, a lamp, shelves with ledgers
    ix = (x0 + x1) / 2.0
    solid(m, [ix - 60.0, 4430.0, 0.0, ix + 60.0, 4462.0, 36.0], MAT['wood'], id='fare_kiosk_%s_desk' % tag)
    place(m, 'park_cash_register', ix, 4446.0, yaw=180.0, z=36.0, id='fare_kiosk_%s_till' % tag, layer='fare_joinery')
    place(m, 'cp_disco_restaurant_chair_lod0', ix + 10.0, 4478.0, yaw=200.0 if tag == 'w' else 150.0, id='fare_kiosk_%s_chair' % tag, layer='fare_joinery')
    for s in range(3):
        rbox([x0 + 14.0 + 80.0 * s, YN - 22.0, 40.0 + 36.0 * s, x0 + 90.0 + 80.0 * s, YN - 2.0, 44.0 + 36.0 * s], MAT['wood'])
    place(m, 'zombies_clipboard_wpaper', ix - 30.0, 4446.0, yaw=20.0, z=36.0, id='fare_kiosk_%s_clip' % tag, layer='fare_joinery')
    # spawner inside (walk-in), facing the door
    B.spawner(m, k['spawn'][:2] + (0.0,), k['spawn'][2], layer='fare_gameplay', id='fare_spawn_booth_%s' % tag)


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
    solid(m, [x0, 4506.0, 0.0, x1, YN, 40.0], MAT['wood'], clip_h=44.0, id='fare_lp_counter')
    rbox([x0 - 2.0, 4500.0, 38.0, x1 + 2.0, 4507.0, 42.0], MAT['wood2'])
    # the frame, the half-lowered grille, the recess shelves behind
    for nm, bx in (('l', [x0, 4506.0, 40.0, x0 + 8.0, YN, 150.0]), ('r', [x1 - 8.0, 4506.0, 40.0, x1, YN, 150.0]), ('t', [x0, 4506.0, 128.0, x1, YN, 150.0])):
        rbox(bx, MAT['cream'])
    B.clip(m, [x0, 4506.0, 40.0, x1, YN, 150.0], layer='fare_joinery', id='fare_lp_clip')
    for s, z in enumerate((44.0, 78.0)):
        rbox([x0 + 8.0, YN - 26.0, z, x1 - 8.0, YN - 2.0, z + 3.0], MAT['wood'])
    B.sign(m, text='LOST PROPERTY', at=((x0 + x1) / 2.0, 4503.0, 168.0), normal=(0.0, -1.0, 0.0), size=(150.0, 20.0), font='bahnschrift', color=[0.95, 0.9, 0.8], background=[0.1, 0.12, 0.1],
           emissive=0.35, layer='fare_joinery', id='fare_lp_sign')
    for i, (mdl, xx, zz) in enumerate((('misc_luxury_bag_01', -960.0, 47.0), ('misc_luxury_bag_02', -930.0, 47.0), ('misc_duffelbag_01', -880.0, 47.0), ('misc_luxury_bag_03', -840.0, 47.0),
                                       ('misc_luxury_bag_01', -950.0, 81.0), ('misc_luxury_bag_02', -905.0, 81.0), ('misc_luxury_bag_03', -860.0, 81.0))):
        place(m, mdl, xx, YN - 12.0, yaw=190.0 + 17.0 * i, z=zz, id='fare_lp_goods_%d' % i, layer='fare_dress')
    B.fixture(m, 'desk_lamp', (-1000.0 + 24.0, 4540.0, 44.0), 0.0, group='emergency', bake='baked', layer='fare_lights', intensity=0.6, radius=0.8, id='fare_lp_lamp')


def announcer(m):
    """the Announcer's Booth window high in the east wall (hook H4): wired glass, a red ON AIR lamp, a dark booth behind with a chair, a cardigan and a microphone"""
    m.use('fare_joinery')
    y0, y1, z0, z1 = 3910.0, 4090.0, 196.0, 262.0
    rbox([XE - 3.0, y0 - 8.0, z0 - 8.0, XE + 0.0, y1 + 8.0, z1 + 8.0], MAT['black'])
    B.clip(m, [XE - 3.0, y0, z0, XE, y1, z1], layer='fare_joinery', id='fare_ann_clip')
    rbox([XE - 2.4, y0, z0, XE - 0.6, y1, z1], MAT['glass'])
    for k in range(1, 6):
        rbox([XE - 2.6, y0 + 30.0 * k - 0.5, z0, XE - 2.2, y0 + 30.0 * k + 0.5, z1], MAT['alu'])
    for k in range(1, 3):
        rbox([XE - 2.6, y0, z0 + 22.0 * k - 0.5, XE - 2.2, y1, z0 + 22.0 * k + 0.5], MAT['alu'])
    # the room behind (outside the hall's wall, in the Police Post's box above its ceiling line: a solid cell, render only)
    rbox([XE, y0 - 8.0, z0 - 8.0, XE + 90.0, y1 + 8.0, z1 + 8.0], MAT['plaster'], c=0.6)
    B.sign(m, text='ON AIR', at=(XE - 0.5, (y0 + y1) / 2.0, z1 + 16.0), normal=(-1.0, 0.0, 0.0), size=(72.0, 18.0), font='bahnschrift', color=[1.0, 0.18, 0.12], background=[0.16, 0.02, 0.02],
           emissive=1.2, layer='fare_joinery', id='fare_ann_onair')
    place(m, 'cp_disco_restaurant_chair_lod0', XE + 40.0, 4000.0, yaw=0.0, z=z0 - 6.0, id='fare_ann_chair', layer='fare_dress')
    place(m, 'cp_disco_microphone', XE + 24.0, 4040.0, yaw=0.0, z=z0 + 8.0, id='fare_ann_mic', layer='fare_dress')
    rbox([XE + 14.0, 3990.0, z0 - 8.0, XE + 50.0, 4090.0, z0 + 2.0], MAT['wood'])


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
    B.sign(m, text='STATION 0', at=((D1[0] + D1[1]) / 2.0, YN - 0.6, 262.0), normal=(0.0, -1.0, 0.0), size=(300.0, 40.0), font='bahnschrift', color=[1.0, 0.82, 0.4], background=[0.07, 0.05, 0.03],
           emissive=0.6, layer='fare_joinery', id='fare_d1_sign')
    for k, dx in enumerate((-140.0, 0.0, 140.0)):
        place(m, 'cp_disco_street_barricade', (D1[0] + D1[1]) / 2.0 + dx, YN - 40.0, yaw=0.0 if k != 1 else 8.0, clip=40.0, id='fare_d1_barricade_%d' % k, layer='fare_joinery') if 'cp_disco_street_barricade' in PARTS else None


# ================================================================================================ the annex: banquet, band, wall buys
def banquet(m):
    m.use('fare_dress')
    tx, ty0 = 700.0, 3480.0
    for i in range(8):
        place(m, 'p7_table_oriental_wood_01', tx, ty0 + 71.0 * i + 35.0, yaw=0.0, clip=40.0, id='fare_table_%d' % i, layer='fare_joinery')
    # the white cloth with its drop (two bevelled slabs a side)
    L = 71.0 * 8
    SOUP.add(MAT['white'], P.bevel_box(tx - 23.0, ty0, 40.0, tx + 23.0, ty0 + L, 41.6, c=0.7, top=0.7))
    SOUP.add(MAT['white'], P.bevel_box(tx - 23.4, ty0 + 2.0, 20.0, tx - 22.0, ty0 + L - 2.0, 41.0, c=0.4, top=0.0))
    SOUP.add(MAT['white'], P.bevel_box(tx + 22.0, ty0 + 2.0, 20.0, tx + 23.4, ty0 + L - 2.0, 41.0, c=0.4, top=0.0))
    # chairs: most pushed in, five thrown back, three fallen
    import random
    rr = random.Random(47)
    n = 0
    for i in range(8):
        for side, sx, yaw0 in ((-1, tx - 40.0, 0.0), (1, tx + 40.0, 180.0)):
            y = ty0 + 71.0 * i + 35.0 + rr.uniform(-6, 6)
            r = rr.random()
            if (i, side) in ((2, -1), (5, 1), (6, -1)):
                place(m, 'chair_folding_iw6', sx + side * 16.0, y, yaw=yaw0 + rr.uniform(-20, 20), z=12.0, angles=[90.0 * (1 if side > 0 else -1), yaw0 + 10.0, 0.0], id='fare_chair_fallen_%d' % n, layer='fare_dress')
            elif r < 0.35:
                place(m, 'chair_folding_iw6', sx + side * 22.0, y + rr.uniform(-8, 8), yaw=yaw0 + 90.0 * side * 0 + rr.uniform(-40, 40), clip=34.0, id='fare_chair_%d' % n, layer='fare_dress')
            else:
                place(m, 'chair_folding_iw6', sx + side * 4.0, y, yaw=yaw0, clip=34.0, id='fare_chair_%d' % n, layer='fare_dress')
            n += 1
    for i in range(8):                                             # the table's goods: glasses, plates, bottles, candles, flowers
        y = ty0 + 71.0 * i + 35.0
        place(m, 'p7_glassware_wine_01', tx - 12.0, y - 10.0, z=41.6, id='fare_glass_a%d' % i, layer='fare_dress')
        place(m, 'p7_glassware_wine_01', tx + 12.0, y + 12.0, yaw=60.0, z=41.6, id='fare_glass_b%d' % i, layer='fare_dress')
        place(m, 'rp_trash_plate_03', tx - 10.0, y + 8.0, z=41.6, scale=1.4, id='fare_plate_a%d' % i, layer='fare_dress')
        place(m, 'rp_trash_plate_03', tx + 10.0, y - 6.0, z=41.6, scale=1.4, id='fare_plate_b%d' % i, layer='fare_dress')
    for i, y in enumerate((ty0 + 100.0, ty0 + 280.0, ty0 + 450.0)):
        place(m, 'p7_candle_tall', tx, y, z=41.6, id='fare_candle_%d' % i, layer='fare_dress')
    place(m, 'iw7_foliage_flower_bouquet_jar_01', tx, ty0 + 200.0, z=41.6, id='fare_bouquet_a', layer='fare_dress')
    place(m, 'iw7_foliage_flower_bouquet_jar_01', tx, ty0 + 370.0, z=41.6, id='fare_bouquet_b', layer='fare_dress')
    place(m, 'misc_bottle_wine_01', tx + 4.0, ty0 + 150.0, z=41.6, id='fare_bottle_a', layer='fare_dress')
    place(m, 'misc_bottle_wine_01', tx - 6.0, ty0 + 420.0, z=41.6, angles=[0.0, 20.0, 88.0], id='fare_bottle_b', layer='fare_dress')
    for i, (x, y, mdl) in enumerate(((660.0, ty0 - 30.0, 'balloon_on_string_1_red'), (740.0, ty0 - 24.0, 'balloon_on_string_2_yellow'), (700.0, ty0 + L + 30.0, 'balloon_on_string_3_blue'),
                                      (770.0, ty0 + L + 20.0, 'balloon_on_string_4_orange'))):
        place(m, mdl, x, y, id='fare_balloon_%d' % i, layer='fare_dress')
    place(m, 'foliage_dub_potted_palm_01', 930.0, 4540.0, clip=40.0, id='fare_palm_a', layer='fare_dress')
    place(m, 'foliage_dub_potted_palm_01', 520.0, 4540.0, clip=40.0, id='fare_palm_b', layer='fare_dress')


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
    # the bunting: three strips across the hall on wires from the beams (the Arcade's strip picture, two sided)
    for k, (xx, yy) in enumerate(((-300.0, 3700.0), (60.0, 4000.0), (480.0, 3600.0))):
        for s, tag in ((1.0, 'a'), (-1.0, 'b')):
            B.sign(m, image=os.path.join(r'C:\studio-data\sz\film\art\arcade', 'bunting_strip.png'), at=(xx, yy - s * 0.3, 270.0), normal=(0.0, -s, 0.0), size=(256.0, 24.0), layer='fare_dress',
                   id='fare_bunting_%d%s' % (k, tag))
        for j, dx in enumerate((-128.0, 128.0)):
            rbox([xx + dx - 0.2, yy - 0.2, 282.0, xx + dx + 0.2, yy + 0.2, BEAM[0]], MAT['trim'])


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
    cams = [('fare_board', (-600.0, 3900.0, 62.0), 262.0, 14.0), ('fare_entrance', (-96.0, 4560.0, 62.0), 262.0, -4.0), ('fare_gates', (-480.0, 3640.0, 62.0), 258.0, 6.0),
            ('fare_booth_w', (-400.0, 4180.0, 62.0), 120.0, 0.0), ('fare_booth_e', (-100.0, 4200.0, 62.0), 40.0, 0.0), ('fare_long_east', (-1150.0, 3900.0, 62.0), 0.0, 4.0),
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
