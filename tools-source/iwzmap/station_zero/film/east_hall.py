r"""east_hall: the Converter Hall (bible zone 12) as architecture, joinery, dressing, light and gameplay (worker S-E, 2 Dec 2026; docs/station-zero/redesign/E2-EAST.md).

    called by station_doc.build after east_cabin.build:  east_hall.build(m)

Replaces the base room `generator_room` (removed by edits/east.json). Box x 3000..4200, y 2200..3000 (+ the D16 vestibule y 3000..3200), floor -320, ceiling +32 (352 high). Inner faces:
west x 3008 (the wall shared with the Signal Cabin, built by east_cabin: D12 at y 2216..2376, z -160..0), south y 2216, east x 4184, north y 2984.

    gantry       x 3008..3184, y 2216..2392  D12's landing, a steel plinth up to -160 (nothing walkable under it), then a stock stair (20 treads, rise 8 run 16) north along the west wall to the floor
    G-2          north wall, x 3222..3516      the 1984 generator (the base's model, `train:iwz_g2_genset`) with its lockout tag
    cages        (3700, 2640) and (3900, 2640)  two wire cages with the mercury-arc rectifiers (authored glass bulbs, arms, a pool), violet arc lights on the power group
    switchboard  east wall x 4160..4184, y 2300..2780  eight black marble panels, brass meters, knife switches; the Flashover trap's switch (static stand-in)
    breaker      south wall (4090, 2216)        the map's power switch (the base's interaction and model, moved by edits/east.json)
    D14          south wall x 3800..3992        the cable-way door to the Car Barn: dressed, NOT opened (D14_OPEN = False: the Car Barn section opens it, see the flag)
    D16          y 3184, x 3008..3184           Lodestar's keypad door to the Exchange (jammed, 1250) through a vestibule; it keeps `control_room` reachable
"""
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
REPORT = K.report
LAYERS = ('conv_shell', 'conv_joinery', 'conv_dress', 'conv_lights', 'conv_gameplay', 'conv_cams')
FLOOR_MAT = MAT['floor_in']
HX0, HX1, HY0, HY1 = 3008.0, 4184.0, 2216.0, 2984.0
STUB = (3008.0, 2984.0, 3184.0, 3184.0)        # the D16 vestibule
D14 = (3800.0, 3992.0, ZD, -112.0)             # south wall, x range, z range
D14_OPEN = False                               # True: the opening is cut through the south wall and a priced Studio door joins `car_barn` (the Car Barn section owns the zone and its side)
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
    K.rbox([cx - 24.0, cy - 24.0, ZD + 14.0, cx + 24.0, cy + 24.0, ZD + 16.0], MAT['steel'], c=0.8)                     # the mercury pool
    K.rbox([cx - 11.0, cy - 11.0, ZD + 182.0, cx + 11.0, cy + 11.0, ZD + 196.0], MAT['brass'], c=1.0)                    # the cathode cap
    import math
    for k in range(6):
        a = math.radians(15.0 + 60.0 * k)
        ca, sa = math.cos(a), math.sin(a)
        K.soup.add(MAT['glass'], EC.rod((cx + 30.0 * ca, cy + 30.0 * sa, ZD + 120.0), (cx + 58.0 * ca, cy + 58.0 * sa, ZD + 128.0), 4.0, n=6))                # the anode arm
        K.soup.add(MAT['brass'], EC.rod((cx + 58.0 * ca, cy + 58.0 * sa, ZD + 128.0), (cx + 62.0 * ca, cy + 62.0 * sa, ZD + 129.0), 6.5, n=6))
    # the wire cage: bars round the four sides, a top frame, a door's hinge strip
    for off in (-64.0, 64.0):
        EC.grille(K, m, 'x', cy + off, cx - 64.0, cx + 64.0, ZD + 10.0, ZD + 196.0, pitch=8.0, clipped=False)
        EC.grille(K, m, 'y', cx + off, cy - 64.0, cy + 64.0, ZD + 10.0, ZD + 196.0, pitch=8.0, clipped=False)
    K.rbox([cx - 66.0, cy - 66.0, ZD + 196.0, cx + 66.0, cy + 66.0, ZD + 200.0], MAT['steel2'], c=0.8)
    # hazard marking round the foot
    for a, b in (((cx - 86.0, cy - 86.0), (cx + 86.0, cy - 86.0)), ((cx - 86.0, cy + 82.0), (cx + 86.0, cy + 82.0))):
        K.rbox([a[0], a[1], ZD + 0.3, b[0], b[1] + 4.0, ZD + 0.8], MAT['hazard'], c=0.1)
    for x in (cx - 86.0, cx + 82.0):
        K.rbox([x, cy - 86.0, ZD + 0.3, x + 4.0, cy + 86.0, ZD + 0.8], MAT['hazard'], c=0.1)
    B.sign(m, text=EC.copy('hall_cage_' + tag, 'RECTIFIER CAGE %s' % tag.upper()), at=(cx, cy - 66.0, ZD + 176.0), normal=(0.0, -1.0, 0.0), size=(70.0, 9.0), font='bahnschrift', color=[0.08, 0.08, 0.08],
           background=[0.95, 0.78, 0.1], layer='conv_joinery', id='conv_sign_cage_' + tag)
    # the cables to the busbars overhead
    K.rbox([cx - 3.0, cy - 3.0, ZD + 200.0, cx + 3.0, cy + 3.0, ZT - 30.0], MAT['black'], c=0.8)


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
            K.soup.add(MAT['brass'], EC.round_body(x1 - 27.0, yc, zz, [(-8.0, 0.1)], n=8)) if False else None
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
    B.sign(m, text=EC.copy('hall_g2_tag', 'GEN G-2 LOCKED OUT' + chr(10) + 'DO NOT RESTART'), at=(gx + 150.0, gy + 56.2, ZD + 82.0), normal=(0.0, 1.0, 0.0), size=(40.0, 24.0), font='bahnschrift', color=[0.1, 0.05, 0.05],
           background=[0.95, 0.8, 0.2], layer='conv_joinery', id='conv_sign_g2_tag') if False else None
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
    for x in [3244.0 + 8.0 * k for k in range(107)]:
        K.rbox([x, 2471.0, ZD + 1.4, x + 3.0, 2499.0, ZD + 2.0], MAT['steel2'], c=0.1)
    # cable drums, transformers on the north wall, a work bench, ladders, barrels, a trash bin: the plant's living objects
    for nm, x, y, yaw in (('cable_spool_pmars_01', 3660.0, 2310.0, 0.0), ('cable_spool_pmars_01', 3715.0, 2330.0, 40.0), ('com_electrical_transformer', 3610.0, 2952.0, 90.0),
                          ('com_electrical_transformer', 3690.0, 2952.0, 90.0), ('com_electrical_transformer', 4060.0, 2952.0, 90.0), ('mp_dart_workbench_01', 3262.0, 2330.0, 0.0),
                          ('ladder01_large_closed', 3225.0, 2975.0, 90.0), ('com_barrel_tan_rust', 4120.0, 2360.0, 0.0), ('com_barrel_black_dirt_havok', 4140.0, 2380.0, 0.0),
                          ('fac_trash_bin', 3040.0, 2960.0, 0.0), ('equipment_oxygen_tank_01', 3780.0, 2310.0, 0.0), ('ammo_crate_01_dust', 3820.0, 2970.0, 0.0), ('p7_box_cardboard_c_closed', 3050.0, 2740.0, 20.0)):
        if nm in EC.PARTS:
            K.place(m, nm, x, y, yaw=yaw, z=ZD, id=K.nid('conv_' + nm[:10]), clip=True)
    for nm, x, y, yaw in (('equipment_old_computer', 4000.0, 2252.0, 0.0), ):
        pass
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
        B.fixture(m, 'industrial_strip', (x, y, ZT), 0.0, kelvin=5000 if k % 2 else 4200, intensity=0.8, radius=1.4, group='power', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_strip_%d' % k)
    for k, (x, y) in enumerate(((3100.0, 2500.0), (3100.0, 2900.0), (3100.0, 3050.0))):
        B.fixture(m, 'caged_bar', (x, y, ZT), 0.0, kelvin=3800, intensity=0.8, radius=1.2, group='power', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_caged_%d' % k)
    for k, (x, y) in enumerate(((3120.0, 2260.0), (3980.0, 2236.0), (4160.0, 2960.0))):
        B.fixture(m, 'emergency_beacon', (x, y, ZD + 200.0), 0.0, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_beacon_%d' % k)
    B.fixture(m, 'bulkhead', (3372.0, 2218.0, ZD + 150.0), 90.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_bulk_hatch')
    B.fixture(m, 'bulkhead', (4090.0, 2218.0, ZD + 150.0), 90.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_bulk_breaker')
    B.fixture(m, 'bulkhead', (3096.0, 3170.0, ZD + 180.0), 90.0, kelvin=2800, intensity=0.9, radius=1.0, group='emergency', bake='baked', zone='converter_hall', layer='conv_lights', id='conv_bulk_stub')
    # the arc: a violet light in each cage that comes on with the power, and a faint one over the board
    for cx, cy, tag in CAGES:
        B.light(m, (cx, cy, ZD + 100.0), color=(0.62, 0.36, 1.0), radius=520.0, intensity=2.6, group='power', type='omni', name='conv_arc_' + tag)
    B.light(m, (4150.0, 2540.0, ZD + 120.0), color=(0.7, 0.5, 1.0), radius=300.0, intensity=0.8, group='power', type='omni', name='conv_arc_board')


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'converter_hall', [3000.0, 2200.0, ZD - 16.0, 4200.0, 3200.0, ZT + 16.0], layer='conv_gameplay', id='zone_converter_hall')
    B.door(m, 'd_hall_exchange', [D16[0], 3184.0, ZD, D16[1], 3200.0, D16[3]], 1250, zones=['converter_hall', 'control_room'], layer='conv_gameplay', id='door_D16')
    if D14_OPEN:
        B.door(m, 'd_hall_barn', [D14[0], 2200.0, ZD, D14[1], HY0, D14[3]], 1000, zones=['converter_hall', 'car_barn'], layer='conv_gameplay', id='door_D14')
    B.wallbuy(m, (3960.0, HY1 - 6.0, ZD), 'shotgun', 1250, 270.0, layer='conv_gameplay', id='conv_buy_shotgun')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('shotgun'), at=(3960.0, HY1 - 0.8, ZD + 66.0), normal=(0.0, -1.0, 0.0), size=(80.0, 40.0), layer='conv_gameplay', id='conv_chalk_shotgun')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    sp = [('conv_spawn_floor_a', (3500.0, 2420.0, ZD), 90.0, 'ground'), ('conv_spawn_floor_b', (4000.0, 2800.0, ZD), 180.0, 'ground'), ('conv_spawn_floor_c', (3700.0, 2340.0, ZD), 90.0, 'ground'),
          ('conv_spawn_trench', (3400.0, 2485.0, ZD), 0.0, 'ground'), ('conv_spawn_louvre_e', (4176.0, 2400.0, ZD), 180.0, 'wall'), ('conv_spawn_louvre_n', (3600.0, HY1 - 8.0, ZD), 270.0, 'wall'),
          ('conv_spawn_ceiling_a', (3600.0, 2500.0, ZT), 270.0, 'ceiling'), ('conv_spawn_ceiling_b', (3900.0, 2760.0, ZT), 270.0, 'ceiling'), ('conv_spawn_vestibule', (3096.0, 3080.0, ZD), 270.0, 'ground')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='conv_gameplay', id=idn)
    # the louvres the two wall spawners come out of, and the ceiling trays' mouths
    K.rbox([HX1 - 1.4, 2370.0, ZD + 4.0, HX1 - 0.3, 2430.0, ZD + 50.0], MAT['black'], c=0.3)
    K.rbox([3570.0, HY1 - 1.4, ZD + 4.0, 3630.0, HY1 - 0.3, ZD + 50.0], MAT['black'], c=0.3)
    for x, y in ((3600.0, 2500.0), (3900.0, 2760.0)):
        K.rbox([x - 24.0, y - 18.0, ZT - 3.0, x + 24.0, y + 18.0, ZT - 0.4], MAT['black'], c=0.4)
    REPORT['spawners'] = [s[0] for s in sp]
    REPORT['stand_ins'] = ['Flashover trap: switch, lamp and plate on switchboard panel 5, no script and no purchase', 'Live Rail GREEN fuse: a fuse board and a green lamp, static',
                           'D14: dressed closed (D14_OPEN False); the Car Barn section opens it', 'D16: jammed keypad door, the Studio door is the closed price 1250 to control_room']


def cameras(m):
    K.layer(m, 'cams')
    cams = [('east_hall_gantry', (3030.0, 2300.0, ZC + 62.0), 0.0, 6.0), ('east_hall_long', (3050.0, 2780.0, ZD + 62.0), 0.0, 2.0), ('east_hall_cages', (3640.0, 2290.0, ZD + 62.0), 90.0, 4.0),
            ('east_hall_board', (3860.0, 2560.0, ZD + 62.0), 0.0, 2.0), ('east_hall_g2', (3600.0, 2480.0, ZD + 62.0), 121.0, 4.0), ('east_hall_stub', (3096.0, 3040.0, ZD + 62.0), 90.0, 0.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    for cx, cy, tag in CAGES:
        rectifier(m, cx, cy, tag)
    switchboard(m)
    breaker(m)
    generator(m)
    busbars(m)
    dressing(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='conv_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
