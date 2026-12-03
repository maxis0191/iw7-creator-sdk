r"""barn_hall: the Car Barn (bible zone 11, worker S-B, 1 Dec 2026): the metro's 1893 depot, electrified 1984.

    called by station_doc.build / barn_doc after plat_tunnel.build (with plat_tunnel.BARN = True):  barn_hall.build(m)

Box x 3500..5300, y 800..2200, walls 16 thick (inner faces x 3516..5284, y 816..2184), floor -320, roof deck underside 128 (448 high). Coordinates: yaw 0 = +x, 90 = +y.
  west wall  x 3500..3516: D13 (the roller door, y 1240..1560, 1250 points) from the tunnel's landing
  south wall y 800..816  : D15 (one door box x 3524..4220: the catwalk door x 3524..3636 at floor level, and the pit's drain grate x 4100..4220 at -384), 1500, to the Sump
  north wall y 2184..2200: D14 (the cable-way door x 3700..3892): the opening is cut in this wall and the priced door d_barn_converter (1000) fills it (2 Dec 2026, I1; the Converter Hall's wall y 2200..2216 is open at the same x): spec in D14 below
Two inspection pits (floor -384, 96 wide, stairs of four 16 risers at both ends): PIT_S under the spare car on its four jacks, PIT_N in the wheel bay.
The depot road's rails run from D13 to the pits; under the jacked car the rails are lifted out (a pit is wider than the gauge).
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import shellgeo as G  # noqa: E402
import hall_body as HB  # noqa: E402

REPORT = {}
X0, X1, Y0, Y1 = 3500.0, 5300.0, 800.0, 2200.0
WT = 16.0
IX0, IX1, IY0, IY1 = X0 + WT, X1 - WT, Y0 + WT, Y1 - WT
FZ, PZ, CZ, TOP = -320.0, -384.0, 128.0, 160.0
LAYERS = ('barn_shell', 'barn_pits', 'barn_dress', 'barn_lights', 'barn_gameplay', 'barn_cams')
D13 = (1240.0, 1560.0, -150.0)                       # y from, y to, lintel
D15_CAT = (3524.0, 3636.0, -190.0)                   # the catwalk door at floor level: x from, x to, lintel
D15_GRATE = (4096.0, 4224.0, -264.0)                 # the drain culvert: x from, x to, lintel (sill -384)
D15_PRICE_BIBLE = 1500
D15_PRICE = D15_PRICE_BIBLE                                      # 1500: edits/doors.json adds the debris_1500 and debris_2000 hooks
D14 = {'name': 'd_barn_converter', 'cost': 1000, 'wall': 'north', 'x': (3700.0, 3892.0), 'sill': FZ, 'lintel': -140.0, 'zones': ('car_barn', 'converter_hall'),
       'box': [3700.0, Y1 - WT, FZ, 3892.0, Y1, -140.0],
       'note': 'open since 2 Dec 2026 (I1): barn_wall_n has the opening, barn_sill_d14 the sill, door_D14 the priced door; the sealing slab d14_back_clip and the closed leaf are gone'}
PIT = {'S': (3936.0, 856.0, 4704.0, 1000.0), 'N': (3936.0, 1848.0, 4704.0, 1992.0)}   # x0 y0 x1 y1, floor PZ
PIT_STAIR_RUN, PIT_STAIRS, PIT_RISE = 16.0, 8, 8.0               # the stock construction (02-WORLD section 6): risers of 8, runs of 16, 64 of fall
CHANNEL = (4096.0, Y0 + WT, 4224.0, PIT['S'][1])     # the pit's drain to D15's grate
CAR = {'origin': (4300.0, 928.0, -258.0), 'yaw': 0.0, 'x': (4033.0, 4567.0), 'y': (861.5, 994.5)}     # the spare car on its four jacks (model origin = rail top)
COLS_X = [3804.0 + 288.0 * k for k in range(5)]
COLS_Y = (1092.0, 1790.0)
CRANE_X = 4800.0
RECORDS = {
    'quickies': {'at': [4000.0, 2166.0, FZ], 'yaw': 270.0, 'note': 'north wall, east of D14; base perk_machine_run moves here (edits/barn.json)'},
    'wheel': {'at': [5270.0, 1560.0, FZ], 'yaw': 180.0, 'note': 'east wall; keep clear 120 round (edits/barn.json)'},
    'capsule_hatch_BARN': {'at': [3560.0, 1900.0, FZ], 'yaw': 0.0, 'note': 'the Capsule Post worker places it; floor clear 160 x 160 at the west wall, north of D13'},
    'workbench': {'at': [5120.0, 1100.0, FZ], 'yaw': 90.0, 'note': 'static: the heavy bench where the Live Rail is built (quest package)'},
    'quest_clock_3': {'at': [5276.0, 2060.0, -170.0], 'note': 'the foreman\'s clock, office wall'},
    'fuse_box_2': {'at': [3700.0, 2178.0, -250.0]},
    'pay_phone': {'at': [3524.0, 2100.0, -250.0]},
    'live_rail_places': ['workbench drawer (5120, 1100)', 'collector shoe on the jacked car (4300, 932)'],
}
MAT = {'brick': 'w/frag_brick_worn', 'plinth': 'w/concrete_wall_12_lined_dirty', 'floor': 'w/concrete_01', 'pit': 'w/concrete_wall_painted_01', 'roof': 'w/clk_concrete_bunker_dark',
       'steel': 'w/metal_painted_grey_03', 'steel_d': 'w/metal_painted_02_dark', 'black': 'w/metal_painted_01_black', 'yellow': 'w/metal_painted_scratched_yellow', 'red': 'w/metal_painted_01_red',
       'curb': 'w/concrete_curb_dry_01', 'conc': 'w/concrete_01', 'vent': 'w/metal_vent_02', 'shutter': 'w/cp_disco_metal_door_rollup_01', 'grate': 'w/metal_grate_expanded_panel'}
_N = {}
S = None


def _spawn(m, *a, **k):
    return B.spawner(m, *a, **k)


def _box(x0, y0, z0, x1, y1, z1, **k):
    """a plain box where the first pass drew a bevelled one: a bevel makes a chart of its own on every face (lightmap atlas: 5,244 tiny charts of 6,980 in the Barn and the Sump)"""
    return P.box(x0, y0, z0, x1, y1, z1)


def nid(p):
    _N[p] = _N.get(p, 0) + 1
    return '%s_%d' % (p, _N[p])


def parts():
    d = {}
    for f in ('parts_final.json', 'parts_fare.json', 'shop_parts.json', 'parts_r9.json', 'plat_density_parts.json', 'barn_parts.json'):
        p = os.path.join(HERE, f)
        if os.path.isfile(p):
            for k, v in json.load(open(p, encoding='utf-8')).items():
                if isinstance(v, dict) and 'mins' in v:
                    d[k] = v
    return d


PARTS = parts()


def place(m, model, x, y, z=FZ, yaw=0.0, scale=1.0, clip=None, layer='barn_dress', id=None):
    """stand a stock model so that its bounds' centre is at (x, y) and its lowest point on z; yaw about that centre. Unknown models are skipped (reported)"""
    p = PARTS.get(model)
    if not p:
        REPORT.setdefault('unknown_models', []).append(model)
        return None
    import hall_dress as HD
    mn, mx = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
    dx0, dx1, dy0, dy1 = HD._rot(mn, mx, yaw)
    c = None
    if clip:
        h = clip if isinstance(clip, (int, float)) and clip is not True else min(mx[2] - mn[2], 72.0)
        c = [round(dx0, 1), round(dy0, 1), round(mn[2], 1), round(dx1, 1), round(dy1, 1), round(mn[2] + h, 1)]
    return B.prop(m, model, (round(x - (dx0 + dx1) / 2.0, 2), round(y - (dy0 + dy1) / 2.0, 2), round(z - mn[2], 2)), yaw=yaw, scale=scale, clip=c, layer=layer, id=id or nid('barn_p'))


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    m.use('barn_shell')
    B.zone(m, 'car_barn', [X0 + 20.0, Y0, -400.0, X1, Y1, TOP], probe=[0.5, 0.48, 0.44, 0.6], layer='barn_shell', id='zone_car_barn')
    # the floor: a slab with the pits and the drain cut out
    # whatever of the base stands in the room's footprint or the doorway (probe: the doorway cell column x 3488..3520 had no navigation with the base's geometry)
    B.replace(m, box=[3470.0, 1200.0, -420.0, 3540.0, 1600.0, -90.0], what=['render', 'collision', 'nav', 'props'], clip=True, id='barn_d13_base_clear')
    holes = [PIT['S'], PIT['N'], CHANNEL]
    # the floor in pieces without a seam in the open: the west and the east slab whole, the middle strip between the pits (a band cut across the whole width left a seam
    # face along every hole edge: the studio route walk of a zombie leaving a pit stopped against it)
    px0, px1 = PIT['S'][0], PIT['S'][2]
    for k, rc in enumerate(([IX0, IY0, px0, IY1], [px1, IY0, IX1, IY1], [px0, IY0, CHANNEL[0], PIT['S'][1]], [CHANNEL[2], IY0, px1, PIT['S'][1]], [px0, PIT['S'][3], px1, PIT['N'][1]], [px0, PIT['N'][3], px1, IY1])):
        B.floor(m, rc, FZ, MAT['floor'], thick=8.0, id='barn_floor' if k == 0 else 'barn_floor_%d' % k)
    # walls: collision + render faces; D13 / D15 / D14 in them
    B.wall(m, [X0, Y0, -408.0, X0 + WT, Y1, TOP], MAT['brick'], axis='y', openings=[(D13[0], D13[1], -408.0, D13[2])], id='barn_wall_w')
    B.box(m, [X0, D13[0], -408.0, X0 + WT, D13[1], FZ], MAT['conc'], id='barn_sill_d13')
    B.wall(m, [X1 - WT, Y0, -408.0, X1, Y1, TOP], MAT['brick'], axis='y', id='barn_wall_e')
    B.wall(m, [X0, Y0, -408.0, X1, Y0 + WT, TOP], MAT['brick'], axis='x', openings=[(D15_CAT[0], D15_CAT[1], -408.0, D15_CAT[2]), (D15_GRATE[0], D15_GRATE[1], -408.0, D15_GRATE[2])], id='barn_wall_s')
    B.box(m, [D15_CAT[0], Y0, -408.0, D15_CAT[1], Y0 + WT, FZ], MAT['conc'], id='barn_sill_cat')
    B.wall(m, [X0, Y1 - WT, -408.0, X1, Y1, TOP], MAT['brick'], axis='x', openings=[(D14['x'][0], D14['x'][1], -408.0, D14['lintel'])], id='barn_wall_n')           # D14: the cable-way door (priced, d_barn_converter)
    B.box(m, [D14['x'][0], Y1 - WT, -408.0, D14['x'][1], Y1, FZ], MAT['conc'], id='barn_sill_d14')
    # the roof deck over the room (collision at the ceiling, render underside); a stub over the walls
    B.ceiling(m, [IX0, IY0, IX1, IY1], CZ, MAT['roof'], thick=8.0, id='barn_roof')
    # the zone below the room's floor: the pit floors
    for k, (x0, y0, x1, y1) in PIT.items():
        B.floor(m, [x0 - 8.0, y0 - 8.0, x1 + 8.0, y1 + 8.0], PZ, MAT['conc'], thick=8.0, id='barn_pit_%s_floor' % k.lower())     # a floor, not a box: the navigation makes cells only in the regions of floors and stairs
    B.floor(m, [CHANNEL[0] - 8.0, CHANNEL[1], CHANNEL[2] + 8.0, CHANNEL[3] + 8.0], PZ, MAT['conc'], thick=8.0, id='barn_channel_floor')
    B.floor(m, [D15_GRATE[0] - 8.0, Y0, D15_GRATE[1] + 8.0, Y0 + WT], PZ, MAT['conc'], thick=8.0, id='barn_culvert_floor')
    REPORT['shell'] = {'inner': [IX0, IY0, IX1, IY1], 'floor': FZ, 'roof': CZ}


def brickwork(m):
    """what makes the walls a depot's: a stone plinth, brick pilasters every 288 with caps, a corbel cornice under the deck, a kerb round the floor; girders N-S under the deck, columns"""
    m.use('barn_shell')
    # pilasters along the north and south walls (render + collision boxes 28 wide, 14 deep), the east wall's, the west wall's between the doors
    xs = [IX0 + 144.0 + 288.0 * k for k in range(int((IX1 - IX0) // 288))]
    for x in xs:
        if abs(x - 3680.0) < 150.0 or (D15_GRATE[0] - 30 < x < D15_GRATE[1] + 30):
            pass
        for (ya, yb, tag) in ((IY0, IY0 + 14.0, 's'), (IY1 - 14.0, IY1, 'n')):
            if tag == 's' and ((D15_CAT[0] - 20 < x < D15_CAT[1] + 20) or (D15_GRATE[0] - 30 < x < D15_GRATE[1] + 30)):
                continue
            if tag == 'n' and (D14['x'][0] - 20 < x < D14['x'][1] + 20):
                continue
            B.box(m, [x - 14.0, ya, FZ, x + 14.0, yb, CZ - 28.0], MAT['brick'], id=nid('barn_pil_' + tag))
            S.add(MAT['plinth'], _box(x - 18.0, ya if tag == 's' else yb - 18.0, FZ, x + 18.0, (ya + 18.0) if tag == 's' else yb, FZ + 36.0, c=0.6, top=1.5))
            S.add(MAT['plinth'], _box(x - 18.0, ya if tag == 's' else yb - 18.0, CZ - 36.0, x + 18.0, (ya + 18.0) if tag == 's' else yb, CZ - 28.0, c=0.6, top=1.0))
    for y in [IY0 + 144.0 + 288.0 * k for k in range(int((IY1 - IY0) // 288))]:
        if D13[0] - 24.0 < y < D13[1] + 24.0:
            continue
        for (xa, xb, tag) in ((IX0, IX0 + 14.0, 'w'), (IX1 - 14.0, IX1, 'e')):
            B.box(m, [xa, y - 14.0, FZ, xb, y + 14.0, CZ - 28.0], MAT['brick'], id=nid('barn_pil_' + tag))
            S.add(MAT['plinth'], _box(xa if tag == 'w' else xb - 18.0, y - 18.0, FZ, (xa + 18.0) if tag == 'w' else xb, y + 18.0, FZ + 36.0, c=0.6, top=1.5))
    # the plinth: a dark stone course 36 high along every wall, a kerb above the floor; the corbel cornice (three stepped courses) under the deck
    for (xa, ya, xb, yb) in ((IX0 + 4.0, IY0, IX1 - 4.0, IY0 + 3.0), (IX0 + 4.0, IY1 - 3.0, IX1 - 4.0, IY1)):
        S.add(MAT['plinth'], _box(xa, ya, FZ, xb, yb, FZ + 30.0, c=0.2, top=1.0))
        for k, (dz, dd) in enumerate(((CZ - 20.0, 4.0), (CZ - 12.0, 8.0), (CZ - 6.0, 12.0))):
            S.add(MAT['brick'], _box(xa, (ya if ya < 1500 else yb - dd), dz, xb, (ya + dd if ya < 1500 else yb), dz + 6.0, c=0.3, top=0.5))
    for (xa, ya, xb, yb) in ((IX0, IY0 + 4.0, IX0 + 3.0, IY1 - 4.0), (IX1 - 3.0, IY0 + 4.0, IX1, IY1 - 4.0)):
        S.add(MAT['plinth'], _box(xa, ya, FZ, xb, yb, FZ + 30.0, c=0.2, top=1.0))
    # girders N-S under the deck every 288 (I-beams 24 deep), with a cross purlin every 144 on the deck
    gx = [IX0 + 144.0 + 288.0 * k for k in range(6)]
    for x in gx:
        g = P.ibeam((x, IY0 + 8.0), (x, IY1 - 8.0), CZ - 44.0, CZ, flange=18.0, ft=3.0, web=3.0)
        S.add(MAT['steel_d'], g['flange'])
        S.add(MAT['steel_d'], g['web'])
    for y in [IY0 + 144.0 + 288.0 * k for k in range(int((IY1 - IY0) // 288))]:
        g = P.ibeam((IX0 + 8.0, y), (IX1 - 8.0, y), CZ - 16.0, CZ, flange=12.0, ft=2.0, web=3.0)
        S.add(MAT['steel_d'], g['flange'])
        S.add(MAT['steel_d'], g['web'])
    # cast-iron columns: two rows, a plinth block, a fluted shaft, a capital under the girder
    for x in COLS_X:
        for y in COLS_Y:
            B.box(m, [x - 14.0, y - 14.0, FZ, x + 14.0, y + 14.0, CZ - 44.0], MAT['black'], mode='collision', id=nid('barn_col_clip'))
            S.add(MAT['black'], _box(x - 20.0, y - 20.0, FZ, x + 20.0, y + 20.0, FZ + 10.0, c=3.0, top=3.0))
            S.add(MAT['steel'], _box(x - 11.0, y - 11.0, FZ + 10.0, x + 11.0, y + 11.0, CZ - 56.0, c=3.0, top=0.5))
            S.add(MAT['black'], _box(x - 18.0, y - 18.0, CZ - 56.0, x + 18.0, y + 18.0, CZ - 44.0, c=3.0, top=2.0))
            S.add(MAT['yellow'], _box(x - 12.0, y - 12.0, FZ + 40.0, x + 12.0, y + 12.0, FZ + 46.0, c=2.0, top=0.5))
    REPORT['columns'] = len(COLS_X) * len(COLS_Y)


# ------------------------------------------------------------------------------------------------ pits
def pits(m):
    m.use('barn_pits')
    for k, (x0, y0, x1, y1) in PIT.items():
        t = k.lower()
        # walls (collision + render), a coping with a yellow edge, stairs at both ends
        gap = (CHANNEL[0], CHANNEL[2]) if k == 'S' else None
        if gap:
            B.box(m, [x0 - 8.0, y0 - 8.0, PZ, gap[0], y0, FZ], MAT['pit'], id='barn_pit_%s_wall_a' % t)
            B.box(m, [gap[1], y0 - 8.0, PZ, x1 + 8.0, y0, FZ], MAT['pit'], id='barn_pit_%s_wall_b' % t)
        else:
            B.box(m, [x0 - 8.0, y0 - 8.0, PZ, x1 + 8.0, y0, FZ], MAT['pit'], id='barn_pit_%s_wall_s' % t)
        B.box(m, [x0 - 8.0, y1, PZ, x1 + 8.0, y1 + 8.0, FZ], MAT['pit'], id='barn_pit_%s_wall_n' % t)
        yc = (y0 + y1) / 2.0
        w = y1 - y0
        B.stair(m, (x0 + PIT_STAIRS * PIT_STAIR_RUN, yc, PZ), 180.0, PIT_STAIRS, PIT_RISE, PIT_STAIR_RUN, MAT['conc'], width=w, name='barn_pit_%s_w' % t, id='barn_pit_%s_stair_w' % t)
        B.stair(m, (x1 - PIT_STAIRS * PIT_STAIR_RUN, yc, PZ), 0.0, PIT_STAIRS, PIT_RISE, PIT_STAIR_RUN, MAT['conc'], width=w, name='barn_pit_%s_e' % t, id='barn_pit_%s_stair_e' % t)
        # coping: a steel angle and yellow edge on the lips
        for (xa, ya, xb, yb) in ((x0 - 8.0, y0 - 8.0, x1 + 8.0, y0), (x0 - 8.0, y1, x1 + 8.0, y1 + 8.0)):
            S.add(MAT['steel'], _box(xa, ya, FZ, xb, yb, FZ + 2.0, c=0.3, top=0.5))
            S.add(MAT['yellow'], P.quad((xa, ya + (1.0 if ya < y0 else 5.0), FZ + 2.3), (xb, ya + (1.0 if ya < y0 else 5.0), FZ + 2.3), (xb, ya + (4.0 if ya < y0 else 8.0), FZ + 2.3), (xa, ya + (4.0 if ya < y0 else 8.0), FZ + 2.3)))
        # the pit wall's tiles: a worn dark band, drips (decals), a work lamp socket row (lights below)
        for j, xx in enumerate((x0 + 200.0, x0 + 420.0, x0 + 620.0)):
            B.decal(m, material='w/dirt_stain_water_drips_01', at=(xx, y1 - 0.2, PZ + 20.0), normal=(0, -1, 0), size=(60.0, 44.0), rot=0.0, id=nid('barn_pit_drip'))
    # the cell beside the north pit's west flight links across its side wall (LINK_BLOCKED); cells over crate tops float (NAV_FLOATING): no walking place there
    # the drain channel between pit S and the south wall, with a lip at the wall and the culvert
    B.box(m, [CHANNEL[0] - 8.0, CHANNEL[1], PZ, CHANNEL[0], CHANNEL[3], FZ], MAT['pit'], id='barn_chan_w')
    B.box(m, [CHANNEL[2], CHANNEL[1], PZ, CHANNEL[2] + 8.0, CHANNEL[3], FZ], MAT['pit'], id='barn_chan_e')
    # the culvert: side jambs in the south wall's thickness at the grate's opening, steel grate bars (render) across the mouth: it opens with D15
    x0, x1 = D15_GRATE[0], D15_GRATE[1]
    S.add(MAT['curb'], P.box(x0 - 8.0, Y0, PZ, x0, Y0 + WT, D15_GRATE[2] + 8.0, skip=('x1',)))
    S.add(MAT['curb'], P.box(x1, Y0, PZ, x1 + 8.0, Y0 + WT, D15_GRATE[2] + 8.0, skip=('x0',)))
    S.add(MAT['steel_d'], P.box(x0 - 8.0, Y0 + 2.0, D15_GRATE[2], x1 + 8.0, Y0 + 10.0, D15_GRATE[2] + 8.0))
    REPORT['pits'] = {k: list(v) for k, v in PIT.items()}


# ------------------------------------------------------------------------------------------------ doors
def doors(m):
    m.use('barn_shell')
    # D13: the roller door's hood and guides inside; the door purchase box in the doorway
    m.use('barn_gameplay')
    if os.environ.get('BARN_NODOOR'):
        zones_only = True
    else:
      B.door(m, 'd_tunnel_barn', [X0, D13[0], FZ, X0 + WT, D13[1], D13[2]], 1250, zones=['tunnel_e', 'car_barn'], id='door_D13')
    # D15: one purchase for the catwalk door and the pit grate (one box over both openings, the pier between is solid wall)
    if not os.environ.get('BARN_NODOOR'):
      B.door(m, 'd_barn_sump', [D15_CAT[0], Y0, PZ, D15_GRATE[1], Y0 + WT, D15_CAT[2]], D15_PRICE, zones=['car_barn', 'sump'], id='door_D15')
      B.door(m, D14['name'], D14['box'], D14['cost'], zones=list(D14['zones']), id='door_D14')
    m.use('barn_shell')
    # D13 surround inside: jambs, a lintel, the hood with the rolled shutter drum
    for (ya, yb) in ((D13[0] - 14.0, D13[0]), (D13[1], D13[1] + 14.0)):
        S.add(MAT['steel'], P.box(X0 + WT, ya, FZ, X0 + WT + 6.0, yb, D13[2] + 14.0))
    S.add(MAT['steel_d'], _box(X0 + WT, D13[0] - 14.0, D13[2], X0 + WT + 20.0, D13[1] + 14.0, D13[2] + 38.0, c=1.0, top=1.0))
    cyl, _u = G.cylinder((X0 + WT + 10.0, D13[0], D13[2] + 20.0), (X0 + WT + 10.0, D13[1], D13[2] + 20.0), 14.0, segs=16)
    S.add(MAT['shutter'], cyl)
    S.add(MAT['yellow'], P.box(X0 + WT, D13[0], FZ, X0 + WT + 3.0, D13[1], FZ + 3.0, skip=('x0',)))
    # D14: the cable-way door's steel frame (the opening is cut in the wall, the priced door fills it)
    x0, x1 = D14['x']
    yn = Y1 - WT
    S.add(MAT['steel'], P.box(x0 - 10.0, yn - 10.0, FZ, x0, yn, D14['lintel'] + 10.0))
    S.add(MAT['steel'], P.box(x1, yn - 10.0, FZ, x1 + 10.0, yn, D14['lintel'] + 10.0))
    S.add(MAT['steel'], P.box(x0 - 10.0, yn - 10.0, D14['lintel'], x1 + 10.0, yn, D14['lintel'] + 10.0))
    REPORT['doors'] = {'D13': {'box': [X0, D13[0], FZ, X0 + WT, D13[1], D13[2]], 'cost': 1250}, 'D15': {'cost': D15_PRICE, 'cost_bible': D15_PRICE_BIBLE, 'catwalk_door': D15_CAT, 'grate': D15_GRATE}, 'D14': D14}


# ------------------------------------------------------------------------------------------------ the jacked car, the crane, the wheel bay
def car_and_jacks(m):
    m.use('barn_dress')
    c = CAR['origin']
    B.prop(m, 'iwz_t7e_subway_car_silver', c, yaw=0.0, layer='barn_dress', id='barn_spare_car')
    # the car is a solid above its wheels: a clip box (the underside stays open over the pit)
    B.clip(m, [CAR['x'][0], CAR['y'][0], c[2] - 4.0, CAR['x'][1], CAR['y'][1], c[2] + 190.0], layer='barn_dress', id='barn_spare_car_clip')
    # four jack stands: base plate, screw column, saddle under the underframe, at the body's corners, standing on the floor beside the pit
    for k, (jx, jy) in enumerate(((4070.0, 852.0), (4530.0, 852.0), (4070.0, 1004.0), (4530.0, 1004.0))):
        top = c[2] + 30.0
        S.add(MAT['black'], _box(jx - 18.0, jy - 14.0, FZ, jx + 18.0, jy + 14.0, FZ + 4.0, c=2.0, top=1.0))
        S.add(MAT['yellow'], _box(jx - 7.0, jy - 7.0, FZ + 4.0, jx + 7.0, jy + 7.0, top - 12.0, c=2.0, top=1.0))
        S.add(MAT['steel_d'], _box(jx - 5.0, jy - 5.0, top - 14.0, jx + 5.0, jy + 5.0, top - 2.0, c=1.0, top=0.5))
        S.add(MAT['black'], _box(jx - 14.0, jy - 8.0, top - 2.0, jx + 14.0, jy + 8.0, top + 4.0, c=1.5, top=1.0))
        B.box(m, [jx - 8.0, jy - 8.0, FZ, jx + 8.0, jy + 8.0, FZ + 60.0], MAT['yellow'], mode='collision', id='barn_jack_clip_%d' % k)
    # the gala being fitted to the spare car: bunting along both sides on wires, balloons tied to a jack, a scaffold frame and trestle at the door side, a ladder, paint cans
    for k, x in enumerate((4130.0, 4400.0)):
        place(m, 'decor_ph_street_banner_flags_01_plain', x, 1022.0, z=-140.0, yaw=0.0, id='barn_bunting_%d' % k)
    for k, (mdl, x, y) in enumerate((('decor_balloon_a_red', 4004.0, 940.0), ('decor_balloon_a_yellow', 4012.0, 950.0), ('decor_balloon_a_cyan', 3998.0, 956.0))):   # beside the jack, clear of D15's mouth (y 718..898)
        place(m, mdl, x, y, z=-200.0 + 10.0 * k, id='barn_balloon_%d' % k)
    place(m, 'p7_cai_work_table_wood_01_bare', 4300.0, 1060.0, yaw=0.0, id='barn_trestle_a', clip=True)
    place(m, 'p7_cai_work_table_wood_01_bare', 4400.0, 1060.0, yaw=0.0, id='barn_trestle_b', clip=True)
    place(m, 'zmb_bucket_01_rusty', 4350.0, 1062.0, z=FZ + 36.0, id='barn_paintcan_a')
    place(m, 'ladder_metal_leaning' if 'ladder_metal_leaning' in PARTS else 'com_stepladder_large', 4220.0, 1030.0, yaw=90.0, id='barn_car_ladder')
    B.decal(m, material='w/dirt_stain_water_drips_01', at=(4300.0, 877.4, -220.0), normal=(0, -1, 0), size=(120.0, 60.0), id='barn_car_stain_a')
    REPORT['car'] = {'origin': list(c), 'clip': [CAR['x'][0], CAR['y'][0], CAR['x'][1], CAR['y'][1]], 'note': 'bogies stay on the model (no bogie model exists)'}


def crane(m):
    """the overhead crane: runway beams along the north and south walls on corbels, the bridge N-S at CRANE_X, a trolley with a hoist and chain, a wheelset hanging from the hook"""
    m.use('barn_dress')
    zr = 52.0
    for y in (IY0 + 40.0, IY1 - 40.0):
        g = P.ibeam((IX0 + 16.0, y), (IX1 - 16.0, y), zr, zr + 26.0, flange=16.0, ft=3.0, web=4.0)
        S.add(MAT['steel_d'], g['flange'])
        S.add(MAT['steel_d'], g['web'])
        for x in [IX0 + 144.0 + 288.0 * k for k in range(6)]:
            S.add(MAT['steel'], P.box(x - 10.0, y - 20.0 if y < 1500 else y + 8.0, zr - 12.0, x + 10.0, y - 8.0 if y < 1500 else y + 20.0, zr, skip=()))
    x = CRANE_X
    for dx in (-10.0, 10.0):
        g = P.ibeam((x + dx, IY0 + 40.0), (x + dx, IY1 - 40.0), zr + 26.0, zr + 62.0, flange=14.0, ft=3.0, web=3.0)
        S.add(MAT['yellow'], g['flange'])
        S.add(MAT['yellow'], g['web'])
    for y in (IY0 + 40.0, IY1 - 40.0):
        S.add(MAT['black'], _box(x - 22.0, y - 14.0, zr + 18.0, x + 22.0, y + 14.0, zr + 34.0, c=2.0, top=1.0))
    ty = 1440.0
    S.add(MAT['steel_d'], _box(x - 26.0, ty - 22.0, zr + 62.0, x + 26.0, ty + 22.0, zr + 76.0, c=2.0, top=1.5))
    S.add(MAT['red'], _box(x - 18.0, ty - 16.0, zr + 76.0, x + 18.0, ty + 16.0, zr + 100.0, c=3.0, top=2.0))
    hz = 10.0
    S.add(MAT['black'], P.box(x - 1.0, ty - 1.0, hz, x + 1.0, ty + 1.0, zr + 62.0, skip=('z0', 'z1')))
    S.add(MAT['yellow'], _box(x - 8.0, ty - 12.0, hz - 18.0, x + 8.0, ty + 12.0, hz, c=2.0, top=1.0))
    # the wheelset on its sling: two wheels (cylinders) on an axle, slings to the hook
    wz = -92.0
    for dy in (-28.0, 28.0):
        t, _u = G.cylinder((x - 5.0, ty + dy, wz), (x + 5.0, ty + dy, wz), 0.0, segs=4) if False else G.cylinder((x, ty + dy - 3.0, wz), (x, ty + dy + 3.0, wz), 22.0, segs=24)
        # axis along y; wheel discs: flip by building along y
        S.add(MAT['steel_d'], t)
    ax, _u = G.cylinder((x, ty - 40.0, wz), (x, ty + 40.0, wz), 4.0, segs=10)
    S.add(MAT['steel'], ax)
    for dy in (-28.0, 28.0):
        sl, _u = G.cylinder((x, ty + dy, wz), (x, ty, hz - 18.0), 0.9, segs=5)
        S.add(MAT['black'], sl)
    REPORT['crane'] = {'bridge_x': CRANE_X, 'hook': [x, ty, hz], 'wheelset': [x, ty, wz]}


def wheel_bay(m):
    """the north pit's bay: the wheelsets the spare car rolled out (authored: wheels on axles standing on rail stubs), a wheel lathe (bed, two headstocks, a tool post), a rack of tyres"""
    m.use('barn_dress')
    rng = random.Random(1893)
    yc = (PIT['N'][1] + PIT['N'][3]) / 2.0
    # rail stubs outside the pit's ends (the depot road's rails run from D13 to the pits; the pits are wider than the gauge)
    for yr in (1490.0 - 28.0, 1490.0 + 28.0):
        pass
    for k, x in enumerate((4120.0, 4300.0, 4480.0)):
        y = 1990.0 + 20.0
        for dy in (-26.0, 26.0):
            t, _u = G.cylinder((x, y + dy - 4.0, FZ + 22.0), (x, y + dy + 4.0, FZ + 22.0), 22.0, segs=24)
            S.add(MAT['steel_d'], t)
            t, _u = G.cylinder((x, y + dy - 5.0, FZ + 22.0), (x, y + dy - 3.9, FZ + 22.0), 20.0, segs=24)
            S.add(MAT['yellow'], t)
        ax, _u = G.cylinder((x, y - 40.0, FZ + 22.0), (x, y + 40.0, FZ + 22.0), 5.0, segs=10)
        S.add(MAT['steel'], ax)
        S.add(MAT['black'], P.box(x - 30.0, y - 46.0, FZ, x + 30.0, y - 42.0, FZ + 3.0))
    # the lathe: a long bed on legs over the north pit's west end, two headstocks, a carriage and a tool post
    lx0, lx1, ly = 3560.0, 3900.0, 1920.0
    S.add(MAT['steel_d'], _box(lx0, ly - 34.0, FZ + 30.0, lx1, ly + 34.0, FZ + 44.0, c=2.0, top=2.0))
    for x in (lx0 + 16.0, (lx0 + lx1) / 2.0, lx1 - 16.0):
        S.add(MAT['black'], P.box(x - 14.0, ly - 28.0, FZ, x + 14.0, ly + 28.0, FZ + 30.0))
    for x, w in ((lx0 + 10.0, 60.0), (lx1 - 70.0, 60.0)):
        S.add(MAT['red'], _box(x, ly - 30.0, FZ + 44.0, x + w, ly + 30.0, FZ + 100.0, c=3.0, top=2.0))
    S.add(MAT['yellow'], _box((lx0 + lx1) / 2.0 - 30.0, ly - 24.0, FZ + 44.0, (lx0 + lx1) / 2.0 + 30.0, ly + 24.0, FZ + 64.0, c=2.0, top=1.5))
    t, _u = G.cylinder((lx0 + 80.0, ly, FZ + 76.0), (lx1 - 80.0, ly, FZ + 76.0), 16.0, segs=18)
    S.add(MAT['steel'], t)
    B.box(m, [lx0, ly - 34.0, FZ, lx1, ly + 34.0, FZ + 100.0], MAT['steel_d'], mode='collision', id='barn_lathe_clip')
    REPORT['wheel_bay'] = {'wheelsets': 3, 'lathe': [lx0, ly - 34.0, lx1, ly + 34.0]}


# ------------------------------------------------------------------------------------------------ east: office, paint store, racks, benches, tool wall
def east_end(m):
    m.use('barn_dress')
    # the foreman's glass office, NE corner: x 4980..5284, y 1960..2184, walls to z -160, a glass front toward the shed, a door on the south side, a clock
    ox0, oy0 = 4980.0, 1960.0
    B.wall(m, [ox0, oy0, FZ, ox0 + 6.0, IY1, FZ + 170.0], MAT['steel'], axis='y', id='barn_office_w')
    B.wall(m, [ox0, oy0, FZ, IX1, oy0 + 6.0, FZ + 170.0], MAT['steel'], axis='x', openings=[(5020.0, 5120.0, FZ, FZ + 110.0)], id='barn_office_s')
    B.ceiling(m, [ox0, oy0, IX1, IY1], FZ + 176.0, MAT['steel_d'], thick=6.0, id='barn_office_roof')
    S.add('w/metal_painted_grey_03', P.box(ox0 + 6.0, oy0 + 6.0, FZ + 170.0, IX1, IY1, FZ + 176.0))
    for yy in (oy0 + 100.0, oy0 + 200.0):
        pass
    place(m, 'cp_town_misc_work_desk_03', 5180.0, 2090.0, yaw=0.0, id='barn_office_desk')
    place(m, 'chair_folding', 5140.0, 2090.0, yaw=180.0, id='barn_office_chair')
    place(m, 'furniture_filing_cabinet', 5262.0, 2000.0, yaw=180.0, id='barn_office_cab_a')
    place(m, 'com_filecabinetblackclosed', 5262.0, 2040.0, yaw=180.0, id='barn_office_cab_b')
    place(m, 'zmb_tv_crt_01', 5190.0, 2092.0, z=FZ + 36.0, yaw=270.0, id='barn_office_crt')
    B.fixture(m, 'desk_lamp', (5160.0, 2100.0, FZ + 36.0), 0.0, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_office_lamp')
    place(m, 'sign_clock_04', 5278.0, 2062.0, z=FZ + 150.0, yaw=180.0, id='barn_office_clock')
    # the paint store, SE corner: a brick-walled bay x 5084..5284, y 816..1000, drums and a trestle, a roller shutter half down
    px0, py1 = 5084.0, 1000.0
    B.wall(m, [px0, IY0, FZ, px0 + 8.0, py1, CZ - 90.0], MAT['brick'], axis='y', openings=[], id='barn_paint_w')
    B.wall(m, [px0, py1, FZ, IX1, py1 + 8.0, CZ - 90.0], MAT['brick'], axis='x', openings=[(5150.0, 5230.0, FZ, FZ + 120.0)], id='barn_paint_n')
    B.ceiling(m, [px0, IY0, IX1, py1], CZ - 90.0, MAT['roof'], thick=6.0, id='barn_paint_roof')
    for k, (x, y) in enumerate(((5110.0, 840.0), (5140.0, 836.0), (5200.0, 842.0), (5250.0, 850.0), (5120.0, 900.0), (5250.0, 920.0))):
        place(m, ('com_barrel_green_dirt', 'com_barrel_tan_rust', 'com_barrel_black')[k % 3], x, y, id='barn_paint_drum_%d' % k, clip=True)
    place(m, 'p7_cai_work_table_wood_01_bare', 5140.0, 880.0, yaw=90.0, id='barn_paint_trestle')
    place(m, 'zmb_bucket_01_rusty', 5140.0, 880.0, z=FZ + 36.0, id='barn_paint_bucket')
    place(m, 'misc_paint_brush_01', 5140.0, 890.0, z=FZ + 36.0, yaw=40.0, id='barn_paint_brush')
    B.fixture(m, 'caged_bar', (5170.0, 880.0, CZ - 92.0), 0.0, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_paint_light')
    # parts racks along the north wall: stock shelving of crates and boxes, x 4230..4900 (clear of D14's x and Quickies' place)
    for k in range(5):
        x = 4260.0 + 112.0 * k
        place(m, 'p7_shelf_industrial_gray_48' if k % 2 == 0 else 'cp_town_store_shelves_96_01', x, IY1 - 34.0, yaw=90.0, id='barn_rack_%d' % k, clip=True)
    # the tool wall on the south wall east of the pits: shadow boards (render boxes with outlines are the shadow board), cabinets, a bench with a vise
    for k in range(4):
        place(m, ('tool_cabinet_02_iw6', 'veh_parts_large_toolbox')[k % 2], 4780.0 + 70.0 * k, IY0 + 22.0, yaw=270.0, id='barn_toolcab_%d' % k, clip=True)
    for k in range(3):
        x = 4800.0 + 100.0 * k
        S.add(MAT['black'], P.box(x, IY0 + 1.0, FZ + 70.0, x + 92.0, IY0 + 2.5, FZ + 130.0, skip=('y0',)))
        S.add(MAT['yellow'], P.box(x + 6.0, IY0 + 2.5, FZ + 76.0, x + 86.0, IY0 + 3.2, FZ + 124.0, skip=('y0',)))
    # workbenches: the heavy bench (static: the Live Rail is built here) and two lighter ones
    place(m, 'mp_dart_workbench_01', 5120.0, 1100.0, yaw=90.0, id='barn_workbench_a', clip=True)
    place(m, 'p7_machine_welding_small', 5120.0, 1100.0, z=FZ + 44.0, id='barn_welder')
    place(m, 'equipment_industrial_toolbox_01', 5120.0, 1200.0, z=FZ + 44.0, id='barn_bench_toolbox')
    # the depot road's rails: two rails from the tunnel landing to the pits' stairs, in the floor, with a steel bumper after the pit's end
    for y in (1490.0 - 28.0 - 90.0, 1490.0 + 28.0 - 90.0):
        pass
    REPORT['east'] = {'office': [ox0, oy0, IX1, IY1], 'paint_store': [px0, IY0, IX1, py1]}


def rails(m):
    m.use('barn_dress')
    rng = random.Random(4)
    for yc in (928.0, 1920.0, 1400.0):
        for ya in (yc - 28.0, yc + 28.0):
            xs = [(IX0, 3940.0), (4700.0, 4960.0)] if yc != 1400.0 else [(IX0, 4960.0)]
            for xa, xb in xs:
                S.add(MAT['steel'], _box(xa, ya - 2.5, FZ, xb, ya + 2.5, FZ + 4.5, c=0.6, top=0.8))
                S.add(MAT['steel_d'], _box(xa, ya - 6.0, FZ, xb, ya + 6.0, FZ + 0.6, c=0.5, top=0.2))
    # buffer stop at the east end of the road's rails
    for y in (1372.0, 1428.0):
        S.add(MAT['black'], _box(4950.0, y - 8.0, FZ, 4974.0, y + 8.0, FZ + 26.0, c=2.0, top=1.5))
    REPORT['rails'] = 'three lines of flush rails; the road (y 1400) runs D13 to a buffer stop at x 4960'


def floor_wear(m):
    """oil, water and scuff decals on the concrete (stock decal materials), thick on the road and round the pits, the way a depot's floor reads"""
    m.use('barn_dress')
    rng = random.Random(1984)
    mats = ('w/sdf_decal_grunge_oil_stain_01', 'w/dirt_water_stain_01', 'w/asphalt_flooring_stain_01', 'w/sov_scuff_marks_01', 'w/dirt_stain_water_drips_01')
    for k in range(70):
        x, y = rng.uniform(IX0 + 40.0, IX1 - 40.0), rng.uniform(IY0 + 40.0, IY1 - 40.0)
        if any(p[0] - 14 < x < p[2] + 14 and p[1] - 14 < y < p[3] + 14 for p in PIT.values()):
            continue
        if x > 4980.0 and y > 1950.0:
            continue
        B.decal(m, material=rng.choice(mats), at=(x, y, FZ + 0.1), normal=(0, 0, 1), size=(rng.uniform(60.0, 160.0), rng.uniform(50.0, 130.0)), rot=rng.uniform(0, 360), id='barn_wear_%d' % k)
    for k, x in enumerate(range(int(IX0) + 100, 4960, 110)):                  # the road's wheel tracks: dark bands along y 1372 and 1428
        B.decal(m, material='w/sov_scuff_marks_01', at=(float(x), 1400.0, FZ + 0.12), normal=(0, 0, 1), size=(120.0, 90.0), rot=0.0, id='barn_track_%d' % k)


# ------------------------------------------------------------------------------------------------ signs (words by Gemini Neon: station/barn/copy/reply.md)
COPY = {'BARN_ROAD': 'HRT ROAD 1 CLEARANCE 14FT', 'PIT_1': 'INSPECTION PIT NO. 1', 'PIT_2': 'INSPECTION PIT NO. 2', 'WHEEL_BAY': 'WHEEL AND AXLE BAY', 'PAINT_STORE': 'PAINT STORE NO NAKED FLAME',
        'FOREMAN': 'HRT DEPOT FOREMAN', 'KEEP_CLEAR': 'KEEP CLEAR AT ALL TIMES', 'NO_SMOKING': 'NO SMOKING BY HRT ORDER', 'CABLE_WAY': 'DANGER HIGH VOLTAGE CABLE WAY',
        'SUMP_ENTRY': 'DRAINAGE SUMP AUTHORISED PERSONNEL ONLY', 'PUMP_1': 'SUMP PUMP 1 MAIN DUTY', 'PUMP_2': 'SUMP PUMP 2 AUXILIARY', 'PUMP_3': 'SUMP PUMP 3 FLOOD STANDBY',
        'HIGH_WATER': 'HIGH WATER MARK 1953', 'JACKS': 'SWL 15 TONS PER STAND'}
WHITE, YEL, RED_ = [0.86, 0.84, 0.76], [0.95, 0.78, 0.2], [0.8, 0.12, 0.1]


def sign(m, key, at, normal, size, color=WHITE, font='bahnschrift', rot=0.0, layer='barn_dress'):
    return B.sign(m, text=COPY[key], at=at, normal=normal, size=size, font=font, color=color, background=False, rot=rot, layer=layer, id='sign_' + key.lower())


def signs(m):
    m.use('barn_dress')
    sign(m, 'BARN_ROAD', (IX0, 1400.0, -92.0), (1.0, 0.0, 0.0), (210.0, 20.0), YEL)
    sign(m, 'PIT_1', (4320.0, PIT['S'][3], PZ + 42.0), (0.0, -1.0, 0.0), (90.0, 11.0))
    sign(m, 'PIT_2', (4320.0, PIT['N'][3], PZ + 42.0), (0.0, -1.0, 0.0), (90.0, 11.0))
    sign(m, 'WHEEL_BAY', (4100.0, IY1, -150.0), (0.0, -1.0, 0.0), (150.0, 16.0))
    sign(m, 'PAINT_STORE', (5190.0, 1008.1, -196.0), (0.0, 1.0, 0.0), (150.0, 14.0), YEL)
    sign(m, 'NO_SMOKING', (5084.0, 900.0, -225.0), (-1.0, 0.0, 0.0), (100.0, 12.0), RED_)
    sign(m, 'FOREMAN', (5070.0, 1959.8, -196.0), (0.0, -1.0, 0.0), (96.0, 12.0))
    sign(m, 'KEEP_CLEAR', (4800.0, 1220.0, FZ + 0.4), (0.0, 0.0, 1.0), (200.0, 14.0), YEL, rot=0.0)
    sign(m, 'CABLE_WAY', (3796.0, IY1 - 5.2, -236.0), (0.0, -1.0, 0.0), (150.0, 16.0), RED_)
    sign(m, 'SUMP_ENTRY', (3580.0, IY0 + 0.2, -166.0), (0.0, 1.0, 0.0), (112.0, 11.0))
    sign(m, 'JACKS', (4070.0, 852.0 - 14.2, FZ + 30.0), (0.0, -1.0, 0.0), (36.0, 5.0))


# ------------------------------------------------------------------------------------------------ lights
def lights(m):
    m.use('barn_lights')
    rng = random.Random(5)
    # work lights over the two bays and the pits; the road is lit by one string; most of the shed is dark (the depot after the power)
    zs = CZ - 46.0
    lit = [(3804.0, 960.0), (4092.0, 960.0), (4380.0, 960.0), (4668.0, 960.0), (4092.0, 1930.0), (4380.0, 1930.0), (4668.0, 1930.0), (4380.0, 1400.0), (4956.0, 1500.0), (3804.0, 1400.0), (5100.0, 880.0), (3948.0, 1930.0), (4300.0, 1180.0), (4300.0, 1620.0), (3804.0, 1180.0), (3804.0, 1640.0), (4800.0, 1180.0), (4800.0, 1700.0), (5100.0, 1400.0), (4540.0, 1000.0)]
    dead = [(3804.0, 1930.0), (4956.0, 960.0), (4956.0, 1930.0), (4092.0, 1400.0), (4668.0, 1400.0), (3660.0, 1100.0), (3660.0, 1700.0)]
    for k, (x, y) in enumerate(lit):
        B.fixture(m, 'industrial_strip' if k % 2 == 0 else 'caged_bar', (x, y, zs), 0.0 if k % 2 == 0 else 90.0, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_light_%d' % k)
    for k, (x, y) in enumerate(dead):
        B.prop(m, 'light_interior_ceiling_industrial_lamp_01_mounted_off' if False else 'light_interior_ceiling_industrial_lamp_01_base', (x, y, zs - 36.0), yaw=0.0, layer='barn_lights', id='barn_light_dead_%d' % k) if 'light_interior_ceiling_industrial_lamp_01_base' in PARTS else None
    # pit work lamps: a caged bulb on a hook in each pit wall, a lantern in the drain
    for t, (x0, y0, x1, y1) in PIT.items():
        for k, x in enumerate((x0 + 190.0, x0 + 380.0, x0 + 570.0)):
            B.fixture(m, 'bulkhead', (x, y1 + 0.5, PZ + 58.0), 270.0, kelvin=2700, intensity=0.5, radius=1.4, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_pitlamp_%s_%d' % (t.lower(), k))
    B.fixture(m, 'lantern', (4160.0, 930.0, PZ + 1.0), 0.0, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_lantern_drain')
    # rolling stock lamps: red and amber markers at the car's ends, the signal at D13
    B.fixture(m, 'beacon_wall', (IX0 + 0.5, 1600.0, -180.0), 0.0, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_beacon_w')
    B.fixture(m, 'beacon_wall', (IX1 - 0.5, 1700.0, -180.0), 180.0, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_beacon_e')
    B.fixture(m, 'exit_sign', (D14['x'][0] - 24.0, IY1 - 0.5, -120.0), 270.0, group='emergency', bake='baked', zone='car_barn', layer='barn_lights', id='barn_exit_d14')
    REPORT['lights'] = {'lit': len(lit), 'dead': len(dead), 'pit_lamps': 6}


# ------------------------------------------------------------------------------------------------ gameplay
# the pits' and the paint store's spawners: placed (S-B2: the pit stairs are the stock construction, rise 8 run 16)


def gameplay(m):
    m.use('barn_gameplay')
    B.wallbuy(m, (IX1 - 4.0, 1300.0, FZ), 'lmg', 2000, 180.0, layer='barn_gameplay', id='barn_buy_lmg')
    B.wallbuy(m, (4560.0, IY1 - 4.0, FZ), 'rifle', 1500, 270.0, layer='barn_gameplay', id='barn_buy_rifle')
    ids = []
    ids.append(_spawn(m, (5240.0, 2060.0, FZ), 180.0, layer='barn_gameplay', id='barn_spawn_office'))                # the foreman's office
    ids.append(_spawn(m, (5000.0, 1600.0, FZ), 180.0, layer='barn_gameplay', id='barn_spawn_road'))
    ids.append(_spawn(m, (4560.0, 1500.0, FZ), 0.0, layer='barn_gameplay', id='barn_spawn_floor'))
    ids.append(_spawn(m, (3950.0, 1550.0, FZ), 0.0, layer='barn_gameplay', id='barn_spawn_floor_w'))                  # conformance (K1, 3 Dec 2026): the roller door's dark, the wheel bay's open west floor (bible 14)
    ids.append(_spawn(m, (4400.0, 928.0, PZ), 0.0, layer='barn_gameplay', id='barn_spawn_pit_s'))                  # out of the south inspection pit
    ids.append(_spawn(m, (4400.0, 1920.0, PZ), 0.0, layer='barn_gameplay', id='barn_spawn_pit_n'))                 # out of the north pit
    ids.append(_spawn(m, (4160.0, 840.0, PZ), 90.0, layer='barn_gameplay', id='barn_spawn_drain'))                 # up the drain channel into the south pit
    ids.append(_spawn(m, (5190.0, 905.0, FZ), 90.0, layer='barn_gameplay', id='barn_spawn_paint'))                 # inside the paint store, out of its door
    # wall vents (kind wall): east wall and north wall, a louvre frame each
    for k, (x, y, yaw, fx, fy) in enumerate(((IX1 - 1.0, 1620.0, 180.0, IX1 - 48.0, 1620.0), (4880.0, IY1 - 1.0, 270.0, 4880.0, IY1 - 48.0), (3800.0, IY0 + 1.0, 90.0, 3800.0, IY0 + 48.0))):
        zb, zt = FZ + 10.0, FZ + 62.0
        if yaw == 180.0:
            S.add(MAT['black'], _box(x - 4.0, y - 36.0, zb - 3.0, x, y + 36.0, zt + 3.0, c=0.4, top=0.4))
            S.add(MAT['vent'], P.quad((x - 4.2, y - 32.0, zb), (x - 4.2, y + 32.0, zb), (x - 4.2, y + 32.0, zt), (x - 4.2, y - 32.0, zt)))
        else:
            sg = -1.0 if yaw == 270.0 else 1.0
            S.add(MAT['black'], _box(x - 36.0, y if sg < 0 else y, zb - 3.0, x + 36.0, y + sg * 4.0, zt + 3.0, c=0.4, top=0.4))
            S.add(MAT['vent'], P.quad((x - 32.0, y + sg * 4.2, zb), (x + 32.0, y + sg * 4.2, zb), (x + 32.0, y + sg * 4.2, zt), (x - 32.0, y + sg * 4.2, zt)))
        ids.append(_spawn(m, (fx, fy, FZ), yaw, kind='wall', layer='barn_gameplay', id='barn_spawn_vent_%d' % k))
    # ceiling hatch: a duct stub from the deck (the drop moves the body about 128 below the origin)
    for k, (x, y) in enumerate(((4540.0, 1400.0), (4956.0, 1300.0), (4250.0, 1650.0))):                       # the third roof light (K1, 3 Dec 2026, bible 14) over the open floor between the pits
        h = 22.0
        S.add(MAT['steel'], _box(x - h, y - h, -180.0, x + h, y + h, CZ, c=0.8, top=0.8))
        S.add(MAT['black'], _box(x - h - 4.0, y - h - 4.0, -184.0, x + h + 4.0, y + h + 4.0, -178.0, c=0.6, top=0.6))
        ids.append(_spawn(m, (x, y, FZ + 128.0), 270.0, kind='ceiling', layer='barn_gameplay', id='barn_spawn_ceiling_%d' % k))
    REPORT['spawners'] = ids
    # Q3 minute 23:53 (docs/station-zero/zones/car_barn.md, modules/egg.gsc): the foreman's pay phone. The card's (3640, 2100) is the tunnel end; the glass office is the NE corner (x 4980..5284, y 1960..2184):
    # the phone is on the office's north wall (inner face y 2184), x 5090, west of the desk (5180, 2090) and clear of the door in the south wall. The module stands the stock wall phone 58 above the marker, flush to the wall.
    # (RECORDS['pay_phone'] at the west wall is the quest package's reservation; the card wins for this minute.)
    B.marker(m, 'egg_phone', (5090.0, 2183.0, FZ), name='foreman_phone', yaw=270.0, layer='barn_gameplay', id='barn_marker_egg_phone')
    REPORT['egg_phone'] = [5090.0, 2183.0, FZ]


CAMS = [('barn_door', (3540.0, 1400.0, -258.0), 0.0, 0.0), ('barn_long', (3560.0, 1100.0, -258.0), 12.0, 1.0), ('barn_pit', (4000.0, 1040.0, -258.0), 60.0, -14.0),
        ('barn_car', (4300.0, 1250.0, -258.0), 270.0, 4.0), ('barn_crane', (4560.0, 1700.0, -258.0), 330.0, 12.0), ('barn_lathe', (4200.0, 1750.0, -258.0), 190.0, 2.0),
        ('barn_office', (4700.0, 1800.0, -258.0), 40.0, 2.0), ('barn_paint', (4950.0, 1150.0, -258.0), 320.0, 0.0), ('barn_racks', (4000.0, 1900.0, -258.0), 0.0, 4.0),
        ('barn_d14', (3800.0, 1900.0, -258.0), 90.0, 0.0)]


def build(m, A=None):
    global S
    S = P.Soup()
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    brickwork(m)
    pits(m)
    doors(m)
    car_and_jacks(m)
    crane(m)
    wheel_bay(m)
    east_end(m)
    import barn_density
    barn_density.apply(m, sys.modules[__name__])
    rails(m)
    lights(m)
    floor_wear(m)
    gameplay(m)
    signs(m)
    HB.put_soup(m, S, 'barn_mesh', 'barn_dress')
    m.use('barn_cams')
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, id='cam_' + nm)
    REPORT['records'] = RECORDS
    return {'layers': list(LAYERS), 'report': REPORT}
