r"""east_hall: the Converter Hall (bible zone 12) as architecture, joinery, dressing, light and gameplay (worker S-E, 2 Dec 2026; docs/station-zero/redesign/E2-EAST.md).

    called by station_doc.build after east_cabin.build:  east_hall.build(m)

Replaces the base room `generator_room` (removed by edits/east.json). Box x 3000..4200, y 2200..3000 (+ the D16 vestibule y 3000..3200), floor -320, ceiling +32 (352 high). Inner faces:
west x 3008 (the wall shared with the Signal Cabin, built by east_cabin: D12 at y 2216..2376, z -160..0), south y 2216, east x 4184, north y 2984.

    gantry       x 3008..3184, y 2216..2392  D12's landing, a steel plinth up to -160 (nothing walkable under it), then a stock stair (20 treads, rise 8 run 16) north along the west wall to the floor
    G-2          north wall, x 3222..3516      the 1984 generator (the base's model, `train:iwz_g2_genset`) with its lockout tag
    cages        (3700, 2640) and (3900, 2640)  two wire cages with the mercury-arc rectifiers (authored glass bulbs, arms, a pool), violet arc lights on the power group
    switchboard  east wall x 4160..4184, y 2300..2780  eight black marble panels, brass meters, knife switches; the Flashover trap's switch (static stand-in)
    breaker      south wall (4090, 2216)        the map's power switch (the base's interaction and model, moved by edits/east.json)
    D14          south wall x 3700..3892        the cable-way door to the Car Barn: open in the wall (D14_OPEN = True), the priced door d_barn_converter (1000) is placed by barn_hall.py
    D16          y 3184, x 3008..3184           Lodestar's keypad door to the Exchange (jammed, 1250) through a vestibule; it keeps `control_room` reachable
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
import east_common as EC  # noqa: E402
from east_common import MAT, ZD, ZC, ZT  # noqa: E402

K = EC.Kit('conv', None)


def _parts():
    """the stock models' bounds of every zone's parts files (a model any other zone places is in the Store and is safe here)"""
    d = {}
    for f in ('parts_final.json', 'parts_fare.json', 'shop_parts.json', 'parts_r9.json', 'plat_density_parts.json', 'barn_parts.json', 'parts_east.json', 'parts_north.json', 'parts_e3.json',
              'parts_exch.json', 'parts_esc.json'):
        p = os.path.join(HERE, f)
        if os.path.isfile(p):
            for k, v in json.load(open(p, encoding='utf-8')).items():
                if isinstance(v, dict) and 'mins' in v:
                    d[k] = v
    return d


XPARTS = _parts()
_NP = {}


def put(m, model, x, y, z=None, yaw=0.0, scale=1.0, clip=None, id=None):
    """a stock model with the middle of its footprint at (x, y) and its lowest point on z (default the floor), yaw about that middle; clip True = its footprint to 72 high (a number: that high); unknown models are reported and skipped"""
    p = XPARTS.get(model)
    if not p:
        REPORT.setdefault('unknown_models', []).append(model)
        return None
    z = ZD if z is None else z
    mn, mx = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    pts = [(a * c - b * s_, a * s_ + b * c) for a in (mn[0], mx[0]) for b in (mn[1], mx[1])]
    dx0, dx1, dy0, dy1 = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts), max(q[1] for q in pts)
    cl = None
    if clip:
        h = clip if isinstance(clip, (int, float)) and clip is not True else min(mx[2] - mn[2], 72.0)
        cl = [round(dx0, 1), round(dy0, 1), round(mn[2], 1), round(dx1, 1), round(dy1, 1), round(mn[2] + h, 1)]
    _NP[model] = _NP.get(model, 0) + 1
    return B.prop(m, model, (round(x - (dx0 + dx1) / 2.0, 2), round(y - (dy0 + dy1) / 2.0, 2), round(z - mn[2], 2)), yaw=yaw, scale=scale, clip=cl, layer='conv_dress',
                  id=id or 'conv_x_%s_%d' % (model, _NP[model]))
REPORT = K.report
LAYERS = ('conv_shell', 'conv_joinery', 'conv_dress', 'conv_lights', 'conv_gameplay', 'conv_cams')
FLOOR_MAT = MAT['floor_in']
HX0, HX1, HY0, HY1 = 3008.0, 4184.0, 2216.0, 2984.0
STUB = (3008.0, 2984.0, 3184.0, 3184.0)        # the D16 vestibule
D14 = (3700.0, 3892.0, ZD, -140.0)             # south wall, x range, z range
D14_OPEN = True                                # True: the opening is cut through the south wall and a priced Studio door joins `car_barn` (the Car Barn section owns the zone and its side)
D16 = (3008.0, 3184.0, ZD, -96.0)              # x range, z range, in the control room's south wall y 3184..3200
CAGES = ((3700.0, 2640.0, 'a'), (3900.0, 2640.0, 'b'))
BOARD_Y0, BOARD_PANELS, PANEL_W = 2300.0, 8, 60.0
G2 = (3340.0, 2905.0)                          # origin of `iwz_g2_genset`; its footprint is x -118..+176, y -58..+56 round it
COLS = ((3560.0, 2330.0), (3560.0, 2870.0), (3980.0, 2330.0), (3980.0, 2870.0))


def _kit(m):
    """the G-2 model is a base-kit model (the `train` dump roots, genset_v6): not in the Store's index, so the document names it as plat_tunnel does for the track"""
    s = m.settings
    cm = list(s.get('custom_models') or [])
    if 'iwz_g2_genset' not in cm:
        cm.append('iwz_g2_genset')
    s['custom_models'] = cm
    b = dict(s.get('build') or {})
    kit = dict(b.get('kit') or {})
    models = list(kit.get('models') or [])
    if 'train:iwz_g2_genset' not in models:
        models.append('train:iwz_g2_genset')
    kit['models'] = models
    b['kit'] = kit
    s['build'] = b
    m._rev += 1


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    B.floor(m, [HX0, HY0, HX1, HY1], ZD, FLOOR_MAT, thick=16.0, id='conv_floor')
    B.floor(m, [STUB[0], STUB[1], STUB[2], 3200.0], ZD, FLOOR_MAT, thick=16.0, id='conv_floor_stub')
    B.ceiling(m, [HX0, HY0, HX1, HY1], ZT, MAT['slab'], id='conv_ceiling')
    B.ceiling(m, [STUB[0], STUB[1], STUB[2], STUB[3]], ZT, MAT['slab'], id='conv_ceiling_stub')
    sopen = [(D14[0], D14[1], D14[2], D14[3])] if D14_OPEN else []
    B.wall(m, [HX0, 2200.0, ZD - 16.0, 4200.0, HY0, ZT + 8.0], MAT['concrete'], axis='x', openings=sopen, id='conv_wall_s')
    B.wall(m, [HX1, 2200.0, ZD - 16.0, 4200.0, 3000.0, ZT + 8.0], MAT['concrete'], axis='y', id='conv_wall_e')
    B.wall(m, [3184.0, HY1, ZD - 16.0, 4200.0, 3000.0, ZT + 8.0], MAT['concrete'], axis='x', id='conv_wall_n')
    B.wall(m, [3184.0, HY1, ZD - 16.0, 3200.0, 3200.0, ZT + 8.0], MAT['concrete'], axis='y', id='conv_wall_stub_e')
    # the control room's south wall (x 2600..3600, y 3184..3200) went with the old room's box: rebuilt with D16's opening in it
    B.wall(m, [2600.0, 3184.0, ZD - 16.0, 3600.0, 3200.0, ZT + 8.0], MAT['concrete_d'], axis='x', openings=[(D16[0], D16[1], D16[2], D16[3])], id='conv_wall_exchange')
    # tiled dado on the hall's walls (the station's own white tile with foot grime), courses over it
    foot = {'paint': [{'type': 'foot', 'height': 12.0, 'falloff': 60.0, 'layer': 1}], 'z0': ZD}
    top = ZD + 90.0
    faces = (P.wall_face('x', HY0 + 0.5, HX0, HX1, ZD, top, +1) + P.wall_face('y', HX1 - 0.5, HY0, HY1, ZD, top, -1) + P.wall_face('x', HY1 - 0.5, 3184.0, HX1, ZD, top, -1)
             + P.wall_face('y', HX0 + 0.5, 2392.0, HY1, ZD, top, +1))
    HB.put(m, HB.WALL_FIELD, faces, 'conv_walls_tile', layer='conv_shell', blend=foot)
    EC.courses(K, [((HX0, HY0), (HX1, HY0)), ((HX1, HY0), (HX1, HY1)), ((HX1, HY1), (3184.0, HY1)), ((HX0, HY1), (HX0, 2392.0))], ZD, ZT)
    # the gantry: a steel plinth under D12's landing, the flight down along the west wall (stock stair construction)
    K.solid(m, [HX0, HY0, ZD, 3184.0, 2392.0, ZC], MAT['catwalk'], id='conv_gantry_plinth', layer='conv_shell')
    B.stair(m, ((HX0 + 3184.0) / 2.0, 2712.0, ZD), 270.0, 20, 8.0, 16.0, MAT['stair_steel'], width=3184.0 - HX0, name='conv_flight', layer='conv_shell', id='conv_flight')
    # the landing's open east side: a rail (render) with a clip, and hazard nosing at the stair head
    K.clip(m, [3182.0, HY0, ZC, 3186.0, 2392.0, ZC + 54.0], layer='conv_joinery', id='conv_gantry_rail_clip')
    for z in (ZC + 24.0, ZC + 50.0):
        K.rbox([3181.0, HY0, z, 3186.0, 2392.0, z + 3.0], MAT['alu'], c=0.4)
    for y in (HY0 + 4.0, 2300.0, 2388.0):
        K.rbox([3181.0, y - 1.5, ZC, 3186.0, y + 1.5, ZC + 52.0], MAT['alu'], c=0.4)
    K.rbox([HX0, 2392.0, ZC, 3184.0, 2398.0, ZC + 1.0], MAT['hazard'], c=0.1)
    # the plinth's east face: riveted steel plates and a vent
    for k in range(4):
        K.rbox([3184.0, HY0 + 4.0 + 44.0 * k, ZD + 6.0, 3186.0, HY0 + 44.0 * (k + 1), ZC - 8.0], MAT['steel2'], c=0.6)
    # columns and the girders they carry under the ceiling
    for k, (x, y) in enumerate(COLS):
        K.solid(m, [x - 14.0, y - 14.0, ZD, x + 14.0, y + 14.0, ZT], MAT['girder'], id='conv_col_%d' % k, layer='conv_joinery')
        K.rbox([x - 20.0, y - 20.0, ZD, x + 20.0, y + 20.0, ZD + 8.0], MAT['black'], c=1.0)
    for y in (2330.0, 2870.0):
        g = P.ibeam((HX0, y), (HX1, y), ZT - 44.0, ZT, flange=22.0)
        K.soup.add(MAT['girder'], g['flange'] + g['web'])


# ------------------------------------------------------------------------------------------------ the rectifiers
def rectifier(m, cx, cy, tag):
    K.solid(m, [cx - 72.0, cy - 72.0, ZD, cx + 72.0, cy + 72.0, ZD + 10.0], MAT['girder'], clip_h=ZD + 200.0, id='conv_cage_%s_clip' % tag, layer='conv_joinery')
    K.rbox([cx - 30.0, cy - 30.0, ZD + 10.0, cx + 30.0, cy + 30.0, ZD + 14.0], MAT['black'], c=1.0)
    K.soup.add(MAT['glass'], EC.round_body(cx, cy, ZD + 14.0, [(0, 22.0), (6.0, 30.0), (30.0, 36.0), (70.0, 40.0), (110.0, 36.0), (135.0, 22.0), (152.0, 12.0), (170.0, 10.0)], n=14))
    K.rbox([cx - 24.0, cy - 24.0, ZD + 14.0, cx + 24.0, cy + 24.0, ZD + 16.0], MAT['black'], c=0.8)                     # the mercury pool (dark: the white slab lit up under the arc)
    for ix, iy in ((-50.0, -50.0), (50.0, -50.0), (-50.0, 50.0), (50.0, 50.0)):
        put(m, 'electric_insulator_01', cx + ix, cy + iy, z=ZD + 10.0)                                                  # the porcelain stand-offs of the anode busbars
    put(m, 'electrical_control_box_04', cx, cy + 56.0, z=ZD + 10.0, yaw=270.0)                                          # the control cabinet on the cage's back
    for sx in ((-1.0,) if cx < 3800.0 else (1.0,)):
        put(m, 'com_electrical_transformer', cx + sx * 104.0, cy, yaw=90.0, clip=True)                               # a rectifier transformer each side, outside the bars
        K.soup.add(MAT['black'], EC.rod((cx + sx * 80.0, cy, ZD + 52.0), (cx + sx * 56.0, cy, ZD + 120.0), 2.2, n=6))  # the lead through the bars
    K.rbox([cx - 11.0, cy - 11.0, ZD + 182.0, cx + 11.0, cy + 11.0, ZD + 196.0], MAT['brass'], c=1.0)                    # the cathode cap
    import math
    for k in range(6):
        a = math.radians(15.0 + 60.0 * k)
        ca, sa = math.cos(a), math.sin(a)
        K.soup.add(MAT['glass'], EC.rod((cx + 30.0 * ca, cy + 30.0 * sa, ZD + 120.0), (cx + 58.0 * ca, cy + 58.0 * sa, ZD + 128.0), 4.0, n=6))                # the anode arm
        K.soup.add(MAT['brass'], EC.rod((cx + 58.0 * ca, cy + 58.0 * sa, ZD + 128.0), (cx + 62.0 * ca, cy + 62.0 * sa, ZD + 129.0), 6.5, n=6))
    # the cage: dark painted iron bars in a heavy frame (corner posts, three rails, a roof plate), a hinged door strip on the south face
    for off in (-64.0, 64.0):
        EC.grille(K, m, 'x', cy + off, cx - 64.0, cx + 64.0, ZD + 10.0, ZD + 196.0, pitch=9.0, clipped=False, mat='black')
        EC.grille(K, m, 'y', cx + off, cy - 64.0, cy + 64.0, ZD + 10.0, ZD + 196.0, pitch=9.0, clipped=False, mat='black')
    for px in (cx - 66.0, cx + 62.0):
        for py in (cy - 66.0, cy + 62.0):
            K.rbox([px, py, ZD + 10.0, px + 4.0, py + 4.0, ZD + 198.0], MAT['girder'], c=0.5)
    K.rbox([cx - 66.0, cy - 66.0, ZD + 196.0, cx + 66.0, cy + 66.0, ZD + 202.0], MAT['girder'], c=0.8)
    K.rbox([cx - 20.0, cy - 67.5, ZD + 80.0, cx + 20.0, cy - 66.0, ZD + 84.0], MAT['hazard'], c=0.1)               # the door's lock rail
    # hazard marking round the foot
    for a, b in (((cx - 86.0, cy - 86.0), (cx + 86.0, cy - 86.0)), ((cx - 86.0, cy + 82.0), (cx + 86.0, cy + 82.0))):
        K.rbox([a[0], a[1], ZD + 0.3, b[0], b[1] + 4.0, ZD + 0.8], MAT['hazard'], c=0.1)
    for x in (cx - 86.0, cx + 82.0):
        K.rbox([x, cy - 86.0, ZD + 0.3, x + 4.0, cy + 86.0, ZD + 0.8], MAT['hazard'], c=0.1)
    B.sign(m, text=EC.copy('hall_cage_' + tag, 'RECTIFIER CAGE %s' % tag.upper()), at=(cx, cy - 66.0, ZD + 176.0), normal=(0.0, -1.0, 0.0), size=(70.0, 9.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='conv_joinery', id='conv_sign_cage_' + tag)
    # the cables to the busbars overhead
    K.rbox([cx - 3.0, cy - 3.0, ZD + 200.0, cx + 3.0, cy + 3.0, ZT - 30.0], MAT['black'], c=0.8)


# ------------------------------------------------------------------------------------------------ machines, upper walls
def crane(m):
    """an overhead travelling crane: two runway beams along the long walls on hangers, the bridge across at x 3800, a trolley, a hoist with its chain and hook; hangs between the girders, over nothing walkable"""
    K.layer(m, 'joinery')
    zr = ZT - 70.0
    for y in (HY0 + 16.0, HY1 - 16.0):
        g = P.ibeam((3230.0, y), (4160.0, y), zr, zr + 24.0, flange=14.0, ft=3.0, web=4.0)
        K.soup.add(MAT['girder'], g['flange'] + g['web'])
        for x in [3260.0 + 150.0 * k for k in range(7)]:
            K.rbox([x - 8.0, y - 6.0, zr + 24.0, x + 8.0, y + 6.0, ZT], MAT['steel2'], c=0.5)                    # a hanger to the slab
    x = 3800.0
    zb = zr - 28.0
    for dx in (-9.0, 9.0):
        g = P.ibeam((x + dx, HY0 + 12.0), (x + dx, HY1 - 12.0), zb, zb + 28.0, flange=12.0, ft=3.0, web=3.0)
        K.soup.add(MAT['yellow'], g['flange'] + g['web'])
    for y in (HY0 + 16.0, HY1 - 16.0):
        K.rbox([x - 22.0, y - 16.0, zr - 14.0, x + 22.0, y + 16.0, zr + 2.0], MAT['black'], c=2.0)               # the end trucks on the runway
    ty = 2640.0
    K.rbox([x - 24.0, ty - 22.0, zb - 14.0, x + 24.0, ty + 22.0, zb], MAT['girder'], c=2.0)                       # the trolley
    K.rbox([x - 16.0, ty - 14.0, zb - 40.0, x + 16.0, ty + 14.0, zb - 14.0], MAT['redp'], c=3.0)                  # the hoist
    K.soup.add(MAT['black'], EC.rod((x, ty, zb - 40.0), (x, ty, ZD + 190.0), 1.4, n=5))                           # the chain
    K.rbox([x - 7.0, ty - 10.0, ZD + 176.0, x + 7.0, ty + 10.0, ZD + 190.0], MAT['yellow'], c=1.5)               # the hook block
    B.sign(m, text=EC.copy('hall_crane', 'CRANE 5 TON'), at=(x - 9.6, ty + 60.0, zb + 14.0), normal=(-1.0, 0.0, 0.0), size=(30.0, 8.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='conv_joinery', id='conv_sign_crane')


def density(m):
    """the plant's stock fittings: cable trays and wires along the walls and the roof, pipes, control boxes, racks, drums, crates and spools, floor cables; every gameplay lane stays open
    (D14 lane x 3640..4020 on the south, the stair y 2392..2712, the stub, the wall buy x 3900..4020 on the north)"""
    K.layer(m, 'dress')
    R = EC.NC.rng(1931)
    for y in (HY0 + 10.0, HY1 - 10.0):
        for k in range(11):
            put(m, 'cable_tray_wires_straight', 3110.0 + 80.0 * k, y, z=ZT - 24.0, yaw=90.0)
    for k in range(10):
        put(m, 'cable_tray_wires_straight', 3390.0 + 80.0 * k, 2490.0, z=ZT - 30.0, yaw=90.0)
    for x, y in ((3300.0, 2300.0), (3480.0, 2300.0), (3600.0, 2500.0), (3980.0, 2500.0), (3700.0, 2920.0), (3300.0, 2700.0)):
        put(m, 'hanging_wires_01_multicolored', x, y, z=ZT - 60.0, yaw=R.uniform(0, 360))
    for x in (3260.0, 3400.0, 3540.0, 3680.0):
        put(m, 'ceiling_mob_wire_bundle_01', x, 2940.0, z=ZT - 116.0)
    for x, y in ((3030.0, 2230.0), (4170.0, 2230.0), (4170.0, 2960.0), (4150.0, 2960.0), (4170.0, 2840.0)):
        put(m, 'greece_pipes_02', x, y)
    put(m, 'ind_pipe_metal_hp_12_valve_01', 4160.0, 2900.0, z=ZD + 60.0, yaw=90.0)
    put(m, 'com_gas_pipes02', 4170.0, 2880.0)
    put(m, 'electrical_control_box_04', 3600.0, HY1 - 14.0, yaw=270.0, clip=True)
    put(m, 'electrical_control_panel_01', 4120.0, HY1 - 24.0, yaw=270.0, clip=True)
    put(m, 'electrical_control_panel_02', 4150.0, HY1 - 24.0, yaw=270.0, clip=True)
    put(m, 'fac_sort_machine_fuse_box_set_01', 4100.0, HY0 + 12.0, yaw=90.0, clip=True)
    put(m, 'electrical_control_box_03', 3040.0, 2230.0, z=ZD + 40.0)
    put(m, 'mp_dart_workbench_01', 3626.0, HY0 + 22.0, yaw=90.0, clip=True)
    put(m, 'tool_cabinet_02_iw6', 3590.0, HY0 + 18.0, yaw=270.0, clip=True)
    put(m, 'equipment_industrial_toolbox_01', 3610.0, HY0 + 18.0, z=ZD + 44.0)
    put(m, 'tool_cabinet_02_iw6', 3945.0, HY0 + 18.0, yaw=270.0, clip=True)
    put(m, 'p7_shelf_industrial_gray_48', 3990.0, HY0 + 28.0, yaw=270.0, clip=True)
    put(m, 'veh_parts_large_toolbox', 3965.0, HY0 + 20.0, z=ZD + 42.0)
    for k, (x, y) in enumerate(((3918.0, 2250.0), (3976.0, 2262.0))):
        put(m, 'cable_spool_pmars_01', x, y, yaw=20.0 * k, clip=True)
    for k in range(3):
        put(m, 'p7_shelf_industrial_gray_48', 3560.0 + 36.0 * k, HY1 - 28.0, yaw=90.0, clip=True)
    for k, nm in enumerate(('p7_crate_wood_01_tall', 'ch_crate32x48', 'ammo_crate_01_dust')):
        put(m, nm, 3830.0 + 40.0 * k, HY1 - 30.0, yaw=R.choice((0.0, 90.0)), clip=True)
    put(m, 'com_pallet_stack', 3640.0, 2940.0, clip=True)
    for x, y, nm in ((3290.0, 2760.0, 'equipment_oil_barrel_military_01_blue_dustable'), (3320.0, 2775.0, 'com_barrel_black'), (3300.0, 2800.0, 'com_barrel_green_dirt'),
                     (4070.0, 2245.0, 'com_barrel_fire'), (4166.0, 2250.0, 'com_barrel_black_dirt_havok'), (3050.0, 2770.0, 'com_barrel_white_rust')):
        put(m, nm, x, y, yaw=R.uniform(0, 360), clip=True)
    put(m, 'p7_shelf_industrial_gray_48', 3030.0, 2800.0, clip=True)
    put(m, 'ch_crate24x36', 3048.0, 2850.0, clip=True)
    for x, y, yaw in ((3330.0, 2390.0, 0.0), (3640.0, 2540.0, 90.0), (3800.0, 2700.0, 0.0), (3450.0, 2790.0, 0.0)):
        put(m, 'ground_wires_01_multicolored', x, y, z=ZD + 0.2, yaw=yaw)
    K.rbox([HX1 - 90.0, BOARD_Y0 - 10.0, ZD + 0.2, HX1 - 32.0, BOARD_Y0 + BOARD_PANELS * PANEL_W + 10.0, ZD + 1.0], MAT['rubber'], c=0.2)             # the insulating mat
    K.rbox([HX1 - 92.0, BOARD_Y0 - 10.0, ZD + 0.3, HX1 - 90.0, BOARD_Y0 + BOARD_PANELS * PANEL_W + 10.0, ZD + 0.9], MAT['hazard'], c=0.1)
    put(m, 'p7_caution_metal_sign_rusty', 3470.0, HY1 - 0.6, z=ZD + 120.0, yaw=270.0)
    put(m, 'p7_caution_metal_sign_rusty', 3980.0, HY0 + 0.6, z=ZD + 120.0, yaw=90.0)
    B.sign(m, text=EC.copy('hall_hv', 'HIGH VOLTAGE'), at=(3780.0, HY1 - 0.6, ZD + 170.0), normal=(0.0, -1.0, 0.0), size=(64.0, 14.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.6, 0.05, 0.05], layer='conv_joinery', id='conv_sign_hv')
    B.sign(m, text=EC.copy('hall_noentry', 'AUTHORISED STAFF ONLY'), at=(3300.0, HY0 + 0.6, ZD + 190.0), normal=(0.0, 1.0, 0.0), size=(90.0, 12.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='conv_joinery', id='conv_sign_staff')


def floor_run(m, a, b, z, mat, r=2.2, n=6):
    K.soup.add(MAT[mat], EC.rod((a[0], a[1], z), (b[0], b[1], z), r, n=n))


def density2(m):
    """second density pass (C1 draft 2): switchgear cabinets on the long walls, conduit and cable runs at three heights, floor clusters off the lanes, rubber mats under the machines"""
    K.layer(m, 'dress')
    # air ducts along both long walls over the cable runs, wall fans, shut-off panels
    for wy, yaw in ((HY0 + 16.0, 0.0), (HY1 - 16.0, 0.0)):
        for k in range(7):
            put(m, 'duct_metal_rectangle_straight_128', 3280.0 + 128.0 * k + 64.0, wy, z=ZT - 112.0, yaw=yaw)
    put(m, 'misc_wall_mounted_fan_01', 3600.0, HY0 + 14.0, z=ZD + 150.0, yaw=90.0)
    put(m, 'emergency_shutoff_sm_panel_01', 4000.0, HY0 + 2.0, z=ZD + 120.0, yaw=90.0)
    put(m, 'wall_mounted_pipes_01', 3060.0, HY1 - 10.0, z=ZD + 100.0, yaw=270.0)
    # conduit and cable runs along the long walls: three heights, dark and one copper pair, with brackets
    for wy, sgn in ((HY0, 1.0), (HY1, -1.0)):
        for zz, mat, r in ((ZD + 128.0, 'girder', 2.0), (ZD + 136.0, 'girder', 2.0), (ZD + 214.0, 'copper', 2.6), (ZD + 222.0, 'copper', 2.6)):
            floor_run(m, (3210.0 if wy == HY0 else 3530.0, wy + sgn * 4.0), (4030.0, wy + sgn * 4.0), zz, mat, r=r)
        for x in [3260.0 + 120.0 * k for k in range(7)]:
            K.rbox([x - 3.0, wy + (0.0 if sgn > 0 else -8.0), ZD + 120.0, x + 3.0, wy + (8.0 if sgn > 0 else 0.0), ZD + 230.0], MAT['steel2'], c=0.3)
    # east wall: conduits down from the roof to the board
    for y in (2790.0, 2810.0, 2830.0, 2850.0):
        floor_run(m, (4176.0, y), (4176.0, y), ZD + 4.0, 'girder')
    # rubber mats under the converters and before the cages
    for cx in (3400.0,):
        K.rbox([cx - 150.0, 2240.0 + 112.0, ZD + 0.2, cx + 150.0, 2240.0 + 162.0, ZD + 0.8], MAT['rubber'], c=0.2)
    for cx, cy, _ in CAGES:
        K.rbox([cx - 90.0, cy - 90.0, ZD + 0.2, cx + 90.0, cy + 90.0, ZD + 0.7], MAT['rubber'], c=0.2)
    # floor clusters off the lanes: NE (spare insulators, a trolley), SE, the stair foot
    put(m, 'crr_industrial_cart_sm', 3720.0, 2810.0, yaw=0.0, clip=True)
    put(m, 'electric_insulator_01', 3680.0, 2840.0, clip=True)
    put(m, 'electric_insulator_01', 3720.0, 2850.0, clip=True)
    put(m, 'com_pallet_stack', 3790.0, 2830.0, yaw=90.0, clip=True)
    put(m, 'com_wooden_pallet', 4090.0, 2420.0, clip=True)
    put(m, 'com_barrel_black', 4085.0, 2420.0, z=ZD + 7.0)
    put(m, 'com_barrel_tan_rust', 4100.0, 2440.0, z=ZD + 7.0)
    put(m, 'p7_crate_wood_01_short', 4140.0, 2420.0, clip=True)
    put(m, 'p7_crate_wood_01_tall', 4140.0, 2455.0, clip=True)
    put(m, 'machinery_generator_portable_01', 4110.0, 2380.0, yaw=90.0, clip=True)
    # floor: cable runs in trays from the converters to the cages and the board, warning stands, a parts trolley, oil drums, a second bench
    for k in range(5):
        put(m, 'cable_tray_wires_straight', 3390.0 + 80.0 * k, 2395.0, z=ZD + 4.0, yaw=90.0)      # the tray from converter B toward the trench
    for k in range(3):
        put(m, 'cable_tray_wires_straight', 3640.0, 2560.0 + 80.0 * k - 20.0, z=ZD + 4.0, yaw=0.0)
    for x, y, yaw in ((3590.0, 2560.0, 90.0), (3764.0, 2740.0, 0.0), (3990.0, 2560.0, 0.0), (3340.0, 2410.0, 0.0)):
        put(m, 'barrier_pedestrian_01', x, y, yaw=yaw)
    put(m, 'cp_disco_street_barricade', 3960.0, 2380.0, yaw=0.0, clip=True)
    put(m, 'crr_industrial_cart_sm', 3560.0, 2610.0, yaw=90.0, clip=True)
    put(m, 'com_barrel_black_dirt_havok', 3420.0, 2625.0, clip=True)
    put(m, 'equipment_oil_barrel_military_01_blue_dustable', 3440.0, 2640.0, clip=True)
    put(m, 'com_barrel_green_dirt', 3410.0, 2650.0, clip=True)
    put(m, 'ctl_light_spotlight_generator_on', 4075.0, 2335.0, yaw=0.0, clip=True)
    put(m, 'p7_cai_work_table_metal_03_red', 3250.0, 2430.0, yaw=0.0, clip=True)
    put(m, 'veh_parts_large_toolbox', 3250.0, 2420.0, z=ZD + 36.0)
    put(m, 'equipment_industrial_toolbox_01', 3250.0, 2445.0, z=ZD + 36.0)


def machines(m):
    """the south wall's converter: a second G-2 class set (the stock `iwz_g2_genset`, turned to face the hall) on its own base, cables and an exhaust to the roof, a plate; replaces the procedural rotary converters (lead d3: flat grey boxes)"""
    K.layer(m, 'joinery')
    _kit(m)
    gx, gy = 3400.0, 2290.0
    B.prop(m, 'iwz_g2_genset', (gx, gy, ZD), yaw=180.0, clip=[-176.0, -58.0, 0.0, 118.0, 56.0, 100.0], layer='conv_dress', id='conv_g2_south')
    K.soup.add(MAT['steel2'], EC.rod((gx + 48.0, gy, -219.0), (gx + 48.0, gy, ZT), 9.0, n=8))
    K.rbox([gx + 36.0, gy - 12.0, -224.0, gx + 60.0, gy + 12.0, -214.0], MAT['girder'], c=0.8)
    for dy in (-12.0, 0.0, 12.0):
        K.soup.add(MAT['black'], EC.rod((gx - 60.0, gy + dy, ZD + 120.0), (gx - 60.0, gy + dy, ZT - 26.0), 2.5, n=6))
    B.sign(m, text=EC.copy('hall_conv_a', 'CONVERTER 1'), at=(gx, gy + 59.5, ZD + 30.0), normal=(0.0, 1.0, 0.0), size=(40.0, 8.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='conv_joinery', id='conv_sign_rot_a')
    # the stair's open east side: a sloped panelled cladding with a handrail so the stepped block reads as a built stair (z along the slope: 8 per 16)
    pts = [(2392.0, ZD), (2712.0, ZD), (2712.0, ZD + 0.5), (2392.0, ZC)]
    K.soup.add(MAT['girder'], EC.NC.prism_yz(3184.0, 3188.0, pts))
    K.clip(m, [3184.0, 2392.0, ZD, 3188.0, 2712.0, ZC], layer='conv_joinery', id='conv_stair_clad_clip')
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        y = 2392.0 + 320.0 * t
        K.soup.add(MAT['girder'], EC.rod((3186.0, y, ZC - 160.0 * t), (3186.0, y, ZC - 160.0 * t + 40.0), 1.6, n=6))
    K.soup.add(MAT['steel2'], EC.rod((3186.0, 2392.0, ZC + 40.0), (3186.0, 2712.0, ZD + 40.0), 1.8, n=6))
    K.soup.add(MAT['steel2'], EC.rod((3186.0, 2392.0, ZC + 20.0), (3186.0, 2712.0, ZD + 20.0), 1.4, n=6))


def upper(m):
    """the upper wall layer over the conduits: a painted frieze band, framed instruction boards, wall clocks, cable racks"""
    K.layer(m, 'dress')
    z0 = ZD + 292.0
    band = [(0.2, z0), (1.0, z0), (1.0, z0 + 16.0), (0.2, z0 + 16.0)]
    line = [(0.2, z0 + 16.0), (1.6, z0 + 16.0), (1.6, z0 + 19.0), (0.2, z0 + 19.0)]
    for a, b in (((HX0, HY0), (HX1, HY0)), ((HX1, HY0), (HX1, HY1)), ((HX1, HY1), (3184.0, HY1)), ((HX0, HY1), (HX0, 2392.0))):
        K.soup.add(MAT['bluep'], P.strip(a, b, band))
        K.soup.add(MAT['brass'], P.strip(a, b, line))
    for wy in (HY0 + 14.0, HY1 - 14.0):
        for k in range(10):
            put(m, 'cable_tray_wires_straight', 3270.0 + 80.0 * k, wy, z=ZD + 268.0, yaw=90.0)
    boards = ((3640.0, HY0, 90.0, 'hall_board_a', 'LOAD SHEDDING'+chr(10)+'RULES'), (3970.0, HY0, 90.0, 'hall_board_b', 'RESTART'+chr(10)+'PROCEDURE'),
              (3600.0, HY1, 270.0, 'hall_board_c', 'EARTHING'+chr(10)+'AND TESTING'), (3300.0, HY1, 270.0, 'hall_board_d', 'SHIFT'+chr(10)+'LOG'))
    for x, wy, yaw, key, default in boards:
        nrm = (0.0, 1.0, 0.0) if wy == HY0 else (0.0, -1.0, 0.0)
        wy2 = wy + 0.6 * nrm[1]
        K.rbox([x - 42.0, wy2 - (0.0 if nrm[1] > 0 else 3.0), ZD + 160.0, x + 42.0, wy2 + (3.0 if nrm[1] > 0 else 0.0), ZD + 210.0], MAT['wood'], c=0.5)
        B.sign(m, text=EC.copy(key, default), at=(x, wy2 + 3.2 * nrm[1], ZD + 183.0), normal=nrm, size=(76.0, 44.0), font='georgia', color=[0.1, 0.08, 0.06],
               background=[0.88, 0.84, 0.7], layer='conv_joinery', id='conv_sign_' + key)
    put(m, 'decor_wall_clock_02', 3017.0 + 0.0, 2870.0, z=ZD + 258.0 - 8.564 * 3, yaw=0.0, scale=3.0)
    put(m, 'decor_wall_clock_02', 4175.0, 2880.0, z=ZD + 258.0 - 8.564 * 3, yaw=180.0, scale=3.0)


def switchboard(m):
    """eight black marble panels on the east wall: brass meters, knife switches on porcelain; the fifth panel is the Flashover trap's (static stand-in: its switch, lamp and plate, no script)"""
    K.layer(m, 'joinery')
    x1 = HX1
    y0, y1 = BOARD_Y0, BOARD_Y0 + BOARD_PANELS * PANEL_W
    K.clip(m, [x1 - 28.0, y0 - 4.0, ZD, x1, y1 + 4.0, ZD + 200.0], layer='conv_joinery', id='conv_board_clip')
    K.rbox([x1 - 30.0, y0 - 6.0, ZD, x1 - 2.0, y1 + 6.0, ZD + 12.0], MAT['girder'], c=1.0)                              # the plinth
    K.rbox([x1 - 30.0, y0 - 6.0, ZD + 196.0, x1 - 2.0, y1 + 6.0, ZD + 206.0], MAT['girder'], c=1.0)                     # the cornice
    for i in range(BOARD_PANELS):
        ya, yb = y0 + PANEL_W * i + 1.0, y0 + PANEL_W * (i + 1) - 1.0
        yc = (ya + yb) / 2.0
        K.rbox([x1 - 26.0, ya, ZD + 12.0, x1 - 2.0, yb, ZD + 196.0], MAT['marble_b'], c=0.6)
        K.rbox([x1 - 27.0, ya + 2.0, ZD + 150.0, x1 - 26.0, yb - 2.0, ZD + 190.0], MAT['black'], c=0.2)                  # the meter band
        for zz in (ZD + 170.0,):
            K.rbox([x1 - 30.0, yc - 8.0, zz - 8.0, x1 - 27.0, yc + 8.0, zz + 8.0], MAT['brass'], c=1.5)                  # a brass meter, its glass dark
            K.rbox([x1 - 30.6, yc - 6.0, zz - 6.0, x1 - 30.0, yc + 6.0, zz + 6.0], MAT['cream'], c=0.3)
            K.rbox([x1 - 30.9, yc - 0.4, zz - 5.0, x1 - 30.6, yc + 0.4, zz + 1.0], MAT['black'], c=0.1)                  # the needle
        hot = i == 4
        for j in range(3):
            yy = ya + 10.0 + 20.0 * j
            K.rbox([x1 - 30.0, yy - 3.0, ZD + 64.0, x1 - 26.0, yy + 3.0, ZD + 110.0], MAT['cream'], c=0.6)              # the porcelain base
            K.rbox([x1 - 33.0, yy - 0.8, ZD + 70.0 + (14.0 if hot else 0.0), x1 - 30.0, yy + 0.8, ZD + 106.0], MAT['brass'], c=0.2)  # the blade
            K.rbox([x1 - 34.0, yy - 2.0, ZD + 100.0, x1 - 31.0, yy + 2.0, ZD + 112.0], MAT['redp'] if hot else MAT['black'], c=0.5)  # the handle
        K.rbox([x1 - 27.0, ya + 10.0, ZD + 124.0, x1 - 25.5, yb - 10.0, ZD + 128.0], MAT['brass'], c=0.1)               # a name rail
    yh = y0 + PANEL_W * 4 + PANEL_W / 2.0
    B.sign(m, text=EC.copy('hall_flashover', 'FLASHOVER - ARC DISCHARGE'), at=(x1 - 34.5, yh, ZD + 132.0), normal=(-1.0, 0.0, 0.0), size=(50.0, 8.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.6, 0.05, 0.05], layer='conv_joinery', id='conv_sign_flashover')
    B.sign(m, text=' ', at=(x1 - 34.5, yh, ZD + 190.0), normal=(-1.0, 0.0, 0.0), size=(8.0, 8.0), font='bahnschrift', color=[1, 0.2, 0.2], background=[0.9, 0.05, 0.05], emissive=0.8, layer='conv_joinery', id='conv_lamp_flashover')
    B.sign(m, text=EC.copy('hall_board', 'LODESTAR DC SWITCHBOARD'), at=(x1 - 30.6, (y0 + y1) / 2.0, ZD + 208.0), normal=(-1.0, 0.0, 0.0), size=(150.0, 12.0), font='bahnschrift', color=[0.95, 0.9, 0.7],
           background=[0.1, 0.1, 0.1], layer='conv_joinery', id='conv_sign_board')


def breaker(m):
    """the main power breaker: the base's interaction and model sit at (4090, 2236 / 2220, -270); a cabinet and conduits round it, its plate"""
    K.layer(m, 'joinery')
    K.rbox([4036.0, HY0, ZD + 10.0, 4144.0, HY0 + 1.8, ZD + 128.0], MAT['steel2'], c=0.8)
    K.rbox([4032.0, HY0, ZD + 126.0, 4148.0, HY0 + 5.0, ZD + 132.0], MAT['girder'], c=0.6)
    K.rbox([4032.0, HY0, ZD, 4148.0, HY0 + 5.0, ZD + 10.0], MAT['girder'], c=0.6)
    for x in (4040.0, 4140.0):
        K.soup.add(MAT['steel2'], EC.rod((x, HY0 + 4.0, ZD + 132.0), (x, HY0 + 4.0, ZT), 4.0, n=6))                      # the conduits up to the busbars
    B.sign(m, text=EC.copy('hall_breaker', 'MAIN TRACTION BREAKER'), at=(4090.0, HY0 + 1.9, ZD + 118.0), normal=(0.0, 1.0, 0.0), size=(90.0, 9.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.5, 0.05, 0.05], layer='conv_joinery', id='conv_sign_breaker')
    B.sign(m, text=EC.copy('hall_danger', 'DANGER - 750V LIVE BUSBARS'), at=(HX1 - 0.6, 2540.0, ZD + 224.0), normal=(-1.0, 0.0, 0.0), size=(120.0, 12.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='conv_joinery', id='conv_sign_danger')


def generator(m):
    K.layer(m, 'joinery')
    _kit(m)
    gx, gy = G2
    B.prop(m, 'iwz_g2_genset', (gx, gy, ZD), yaw=0.0, clip=[-118.0, -58.0, 0.0, 176.0, 56.0, 100.0], layer='conv_dress', id='conv_g2')
    K.soup.add(MAT['steel2'], EC.rod((gx - 48.0, gy, -219.0), (gx - 48.0, gy, ZT), 9.0, n=8))                     # the exhaust to the roof
    K.rbox([gx - 60.0, gy - 12.0, -224.0, gx - 36.0, gy + 12.0, -214.0], MAT['girder'], c=0.8)
    B.sign(m, text=EC.copy('hall_g2_tag', 'GEN G-2 LOCKED OUT' + chr(10) + 'DO NOT RESTART'), at=(3490.0, HY1 - 0.7, ZD + 84.0), normal=(0.0, -1.0, 0.0), size=(46.0, 28.0), font='bahnschrift', color=[0.1, 0.05, 0.05],
           background=[0.95, 0.8, 0.2], layer='conv_joinery', id='conv_sign_g2_tag')


def busbars(m):
    """three copper bars along the hall on porcelain stand-offs under the roof, drops to the cages and a girder crossing; the hall's overhead"""
    K.layer(m, 'joinery')
    for yy in (2600.0, 2640.0, 2680.0):
        K.rbox([3240.0, yy - 3.0, ZT - 38.0, 4150.0, yy + 3.0, ZT - 32.0], MAT['brass'], c=0.8)
        for x in [3260.0 + 130.0 * k for k in range(8)]:
            K.rbox([x - 3.0, yy - 3.0, ZT - 32.0, x + 3.0, yy + 3.0, ZT], MAT['cream'], c=0.6)
    for cx, cy, _ in CAGES:
        K.rbox([cx - 3.0, 2600.0, ZT - 40.0, cx + 3.0, 2682.0, ZT - 36.0], MAT['brass'], c=0.5)
    # a cable tray along the west wall north of the stair and a drop to the board
    K.rbox([HX0 + 4.0, 2740.0, ZT - 26.0, HX0 + 30.0, HY1 - 10.0, ZT - 18.0], MAT['steel2'], c=0.6)
    K.rbox([4100.0, 2300.0, ZT - 26.0, 4170.0, 2780.0, ZT - 18.0], MAT['steel2'], c=0.6)


def dressing(m):
    K.layer(m, 'dress')
    R = EC.NC.rng(1912)
    # the cable trench with its grating, along x between the stair foot and the board
    K.rbox([3240.0, 2470.0, ZD + 0.2, 4100.0, 2500.0, ZD + 1.4], MAT['black'], c=0.2)
    for x in [3244.0 + 16.0 * k for k in range(54)]:
        K.rbox([x, 2471.0, ZD + 1.4, x + 5.0, 2499.0, ZD + 2.0], MAT['steel2'], c=0.1)
    # (the two drums stood at x 3660..3715 in front of D14's old mouth; D14 is x 3700..3892 now and a zombie needs the mouth: Forge barn_d14, 2 of 4 came through; they stand 250 west of it)
    # cable drums, transformers on the north wall, a work bench, ladders, barrels, a trash bin: the plant's living objects
    for nm, x, y, yaw in (('com_electrical_transformer', 3680.0, 2952.0, 90.0),
                          ('com_electrical_transformer', 3760.0, 2952.0, 90.0), ('com_electrical_transformer', 4060.0, 2952.0, 90.0), ('ladder01_large_closed', 3225.0, 2975.0, 90.0), ('com_barrel_tan_rust', 3060.0, 2900.0, 0.0), ('com_barrel_black_dirt_havok', 3085.0, 2930.0, 0.0),
                          ('fac_trash_bin', 3040.0, 2960.0, 0.0), ('equipment_oxygen_tank_01', 3780.0, 2310.0, 0.0), ('ammo_crate_01_dust', 3820.0, 2970.0, 0.0), ('p7_box_cardboard_c_closed', 3050.0, 2740.0, 20.0)):
        if nm in EC.PARTS:
            K.place(m, nm, x, y, yaw=yaw, z=ZD, id=K.nid('conv_' + nm[:10]), clip=True)
    papers = [p for p in ('com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'office_paper_piece01_iw6', 'afr_paper_memo_static') if p in EC.PARTS]
    for _ in range(10):
        K.place(m, R.choice(papers), R.uniform(3300.0, 4100.0), R.uniform(2250.0, 2950.0), yaw=R.uniform(0, 360), z=ZD + 0.1, id=K.nid('conv_paper'))
    # the fuse board (Live Rail GREEN fuse: static) on the north wall, the shotgun rack beside it
    fx0, fx1 = 3800.0, 3880.0
    K.rbox([fx0, HY1 - 12.0, ZD + 60.0, fx1, HY1, ZD + 168.0], MAT['steel2'], c=0.8)
    K.rbox([fx0 + 4.0, HY1 - 13.0, ZD + 66.0, fx1 - 4.0, HY1 - 12.0, ZD + 162.0], MAT['black'], c=0.3)
    for k in range(6):
        K.rbox([fx0 + 8.0 + 11.0 * k, HY1 - 15.0, ZD + 110.0, fx0 + 14.0 + 11.0 * k, HY1 - 13.0, ZD + 140.0], MAT['cream'], c=0.4)
    K.clip(m, [fx0, HY1 - 12.0, ZD, fx1, HY1, ZD + 168.0], layer='conv_joinery', id='conv_fuse_clip')
    B.sign(m, text=EC.copy('hall_fuse', 'AUXILIARY FUSE BOARD'), at=((fx0 + fx1) / 2.0, HY1 - 15.2, ZD + 154.0), normal=(0.0, -1.0, 0.0), size=(68.0, 8.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='conv_joinery', id='conv_sign_fuse')
    B.sign(m, text=' ', at=(fx1 - 10.0, HY1 - 15.4, ZD + 124.0), normal=(0.0, -1.0, 0.0), size=(7.0, 7.0), font='bahnschrift', color=[0.1, 1, 0.3], background=[0.1, 0.9, 0.25], emissive=0.8,
           layer='conv_joinery', id='conv_lamp_green')
    K.rbox([3935.0, HY1 - 4.0, ZD + 44.0, 3985.0, HY1 - 0.6, ZD + 100.0], MAT['wood'], c=0.5)                                        # the rack board
    B.sign(m, text=EC.copy('hall_shotgun', 'HRT GUARD SHOTGUN'), at=(3960.0, HY1 - 4.2, ZD + 112.0), normal=(0.0, -1.0, 0.0), size=(52.0, 7.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='conv_joinery', id='conv_sign_shotgun')
    B.sign(m, text=EC.copy('hall_front', 'TRACTION CONVERTER HALL'), at=(HX0 + 0.6, 2860.0, ZD + 260.0), normal=(1.0, 0.0, 0.0), size=(170.0, 18.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='conv_joinery', id='conv_sign_front')
    # D14 on the south wall: a frame, a recessed steel door with hazard chevrons, a cable tray through it; NOT an opening (D14_OPEN)
    x0, x1 = D14[0], D14[1]
    for xx in (x0 - 8.0, x1):
        K.rbox([xx, HY0, ZD, xx + 8.0, HY0 + 4.0, D14[3] + 8.0], MAT['steel2'], c=0.5)
    K.rbox([x0 - 8.0, HY0, D14[3], x1 + 8.0, HY0 + 4.0, D14[3] + 8.0], MAT['steel2'], c=0.5)
    if not D14_OPEN:
        K.rbox([x0, HY0, ZD, x1, HY0 + 2.0, D14[3]], MAT['hazard'], c=0.4)
        for k in range(8):
            K.rbox([x0 + 24.0 * k, HY0 + 2.0, ZD, x0 + 24.0 * k + 8.0, HY0 + 2.6, D14[3]], MAT['black'], c=0.1)
    B.sign(m, text=EC.copy('hall_d14', 'CABLE-WAY TO CAR BARN'), at=((x0 + x1) / 2.0, HY0 + 4.2, D14[3] + 18.0), normal=(0.0, 1.0, 0.0), size=(120.0, 10.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='conv_joinery', id='conv_sign_d14')
    # D16's vestibule: a keypad on the jamb with a dead red lamp, the notice on the wall, steel jambs round the opening
    for xx in (D16[0], D16[1] - 6.0):
        K.rbox([xx, 3178.0, ZD, xx + 6.0, 3184.0, D16[3] + 6.0], MAT['steel2'], c=0.4)
    K.rbox([3008.0, 3178.0, D16[3], 3184.0, 3184.0, D16[3] + 6.0], MAT['steel2'], c=0.4)
    K.rbox([3176.0, 3140.0, ZD + 44.0, 3184.0, 3156.0, ZD + 64.0], MAT['black'], c=0.5)
    B.sign(m, text=' ', at=(3175.8, 3148.0, ZD + 60.0), normal=(-1.0, 0.0, 0.0), size=(4.0, 4.0), font='bahnschrift', color=[1, 0.2, 0.2], background=[0.9, 0.05, 0.05], emissive=0.8, layer='conv_joinery', id='conv_lamp_keypad')
    B.sign(m, text=EC.copy('hall_d16', 'LODESTAR EXCHANGE' + chr(10) + 'KEYPAD FAULT - SEALED'), at=(3183.4, 3100.0, ZD + 110.0), normal=(-1.0, 0.0, 0.0), size=(60.0, 22.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.1, 0.1, 0.12], layer='conv_joinery', id='conv_sign_d16')


def lights(m):
    K.layer(m, 'lights')
    for k, (x, y) in enumerate(((3300.0, 2330.0), (3600.0, 2330.0), (3900.0, 2330.0), (3300.0, 2600.0), (3500.0, 2760.0), (3600.0, 2800.0), (3900.0, 2800.0), (3300.0, 2780.0), (4100.0, 2600.0))):
        B.fixture(m, 'industrial_strip', (x, y, ZT), 0.0, kelvin=3300 if k % 2 else 3000, intensity=0.8, radius=1.4, group='power', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_strip_%d' % k)
    for k, (x, y) in enumerate(((3100.0, 2500.0), (3100.0, 2900.0), (3100.0, 3050.0))):
        B.fixture(m, 'caged_bar', (x, y, ZT), 0.0, kelvin=3800, intensity=0.8, radius=1.2, group='power', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_caged_%d' % k)
    for k, (x, y) in enumerate(((3120.0, 2260.0), (3980.0, 2236.0), (4160.0, 2960.0))):
        B.fixture(m, 'emergency_beacon', (x, y, ZD + 200.0), 0.0, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_beacon_%d' % k)
    B.fixture(m, 'bulkhead', (3372.0, 2218.0, ZD + 150.0), 90.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_bulk_hatch')
    B.fixture(m, 'bulkhead', (4090.0, 2218.0, ZD + 150.0), 90.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_bulk_breaker')
    B.fixture(m, 'bulkhead', (3010.0, 3050.0, ZD + 180.0), 0.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_bulk_stub')
    for k, (x, y) in enumerate(((3300.0, 2420.0), (3480.0, 2420.0), (3640.0, 2640.0), (3800.0, 2540.0), (3980.0, 2700.0), (3460.0, 2760.0))):
        B.fixture(m, 'pendant_warm', (x, y, ZT), 0.0, kelvin=2800, intensity=1.0, radius=1.2, group='power', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_pendant_%d' % k)
    # the arc: ONLY a small cold blue-white glow inside each cage (the lilac 0.62/0.36/1.0 light at radius 220 and intensity 1.6 flooded the whole hall violet, panel c1: purple pixels 0.18 to 0.78 of the lit frame)
    for cx, cy, tag in CAGES:
        B.light(m, (cx, cy, ZD + 96.0), color=(0.78, 0.88, 1.0), radius=78.0, intensity=0.5, group='power', type='omni', name='conv_arc_' + tag)
    # the switchboard's meters and a pair of caged bulkheads over it (warm), no arc light on the marble
    for k, y in enumerate((2380.0, 2540.0, 2700.0)):
        B.fixture(m, 'bulkhead', (HX1 - 0.5, y, ZD + 205.0), 180.0, kelvin=2700, intensity=1.0, radius=1.1, group='power', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_bulk_board_%d' % k)


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'converter_hall', [3000.0, 2200.0, ZD - 16.0, 4200.0, 3200.0, ZT + 16.0], layer='conv_gameplay', id='zone_converter_hall')
    B.door(m, 'd_hall_exchange', [D16[0], 3184.0, ZD, D16[1], 3200.0, D16[3]], 1250, zones=['converter_hall', 'exchange'], layer='conv_gameplay', id='door_D16')
    # D14's priced door (d_barn_converter, 1000) is placed by the Car Barn (barn_hall.py): this wall only has the opening
    B.wallbuy(m, (3960.0, HY1 - 6.0, ZD), 'shotgun', 1250, 270.0, layer='conv_gameplay', id='conv_buy_shotgun')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('shotgun'), at=(3960.0, HY1 - 0.8, ZD + 66.0), normal=(0.0, -1.0, 0.0), size=(80.0, 40.0), layer='conv_gameplay', id='conv_chalk_shotgun')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    # conformance (K1, 3 Dec 2026): the bible's 10 (02-WORLD zone 12: cable trenches, louvres, ceiling): a second trench mouth at the trench's east end, facing west along the grating (x 3240..4100, y 2470..2500)
    sp = [('conv_spawn_floor_a', (3500.0, 2420.0, ZD), 90.0, 'ground'), ('conv_spawn_floor_b', (4000.0, 2800.0, ZD), 180.0, 'ground'), ('conv_spawn_floor_c', (3850.0, 2400.0, ZD), 90.0, 'ground'),
          ('conv_spawn_trench', (3400.0, 2485.0, ZD), 0.0, 'ground'), ('conv_spawn_trench_b', (3990.0, 2485.0, ZD), 180.0, 'ground'), ('conv_spawn_louvre_e', (HX1 - 24.0, 2880.0, ZD), 180.0, 'wall'), ('conv_spawn_louvre_n', (3600.0, HY1 - 24.0, ZD), 270.0, 'wall'),
          ('conv_spawn_ceiling_a', (3600.0, 2500.0, ZT), 270.0, 'ceiling'), ('conv_spawn_ceiling_b', (3900.0, 2760.0, ZT), 270.0, 'ceiling'), ('conv_spawn_vestibule', (3096.0, 3080.0, ZD), 270.0, 'ground')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='conv_gameplay', id=idn)
    # Q3 minute 23:54 (docs/station-zero/zones/converter_hall.md, modules/egg.gsc): the card's north-wall switchboard is the east wall's (x 4156..4184, eight panels y 2300..2780): the bypass feed is panel 8
    # (y 2720..2780, centre 2750), its knife switch handle at x about 4150; the marker is the floor point in front of it (the module stands the breaker handle 88 above it, three bypass lamps above the cornice).
    # G-2's tag: the baked plate (conv_sign_g2_tag) stays on the north wall; the DO NOT RESTART tag itself is a script model at G-2's east end (clip ends x 3516), wired to the frame, the module moves it.
    B.marker(m, 'egg_bypass', (4146.0, 2750.0, ZD), name='bypass_breaker', yaw=180.0, layer='conv_gameplay', id='conv_marker_egg_bypass')
    B.marker(m, 'egg_g2tag', (3520.0, 2930.0, ZD), name='g2_tag', yaw=0.0, layer='conv_gameplay', id='conv_marker_egg_g2tag')
    # the louvres the two wall spawners come out of, and the ceiling trays' mouths
    K.rbox([HX1 - 1.4, 2850.0, ZD + 4.0, HX1 - 0.3, 2910.0, ZD + 50.0], MAT['black'], c=0.3)
    K.rbox([3570.0, HY1 - 1.4, ZD + 4.0, 3630.0, HY1 - 0.3, ZD + 50.0], MAT['black'], c=0.3)
    for x, y in ((3600.0, 2500.0), (3900.0, 2760.0)):
        K.rbox([x - 24.0, y - 18.0, ZT - 3.0, x + 24.0, y + 18.0, ZT - 0.4], MAT['black'], c=0.4)
    REPORT['spawners'] = [s[0] for s in sp]
    REPORT['stand_ins'] = ['Flashover trap: switch, lamp and plate on switchboard panel 5, no script and no purchase', 'Live Rail GREEN fuse: a fuse board and a green lamp, static',
                           'D14: dressed closed (D14_OPEN False); the Car Barn section opens it', 'D16: jammed keypad door, the Studio door is the closed price 1250 to exchange']


def cameras(m):
    K.layer(m, 'cams')
    cams = [('east_hall_gantry', (3030.0, 2300.0, ZC + 62.0), 0.0, 6.0), ('east_hall_long', (3050.0, 2780.0, ZD + 62.0), 0.0, 2.0), ('east_hall_cages', (3560.0, 2420.0, ZD + 62.0), 60.0, 4.0),
            ('east_hall_board', (3850.0, 2400.0, ZD + 62.0), 20.0, -10.0), ('east_hall_g2', (3600.0, 2480.0, ZD + 62.0), 121.0, 4.0), ('east_hall_stub', (3096.0, 3040.0, ZD + 62.0), 90.0, 0.0),
            ('east_hall_conv', (3650.0, 2500.0, ZD + 62.0), 213.0, 2.0), ('east_hall_crane', (3400.0, 2800.0, ZD + 62.0), 15.0, 14.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    for cx, cy, tag in CAGES:
        rectifier(m, cx, cy, tag)
    machines(m)
    crane(m)
    switchboard(m)
    breaker(m)
    generator(m)
    busbars(m)
    dressing(m)
    density(m)
    density2(m)
    upper(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='conv_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
