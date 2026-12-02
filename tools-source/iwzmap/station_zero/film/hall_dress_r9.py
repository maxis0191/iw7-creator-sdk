r"""hall_dress_r9: the Arcade's second dressing pass (worker R9, 29 Nov 2026), from the density measurement (density_measure.py, docs R9-DENSITY.md).

Round 8's hall stood at 0.21 wall-dressing props a metre against stock's 0.41, floor clutter a little under stock's and not placed with a cause. This pass adds, from the donor
kits only (models looked at with `python -m store show`, parts_r9.json holds their bounds and backs):
  wall dressing: a conduit run with its risers and junction boxes, fuse boxes, shut-off panels, vents, hazard plates, a fire-hose reel and an extinguisher a wall, the wire-and-pipe
                 cluster; on the south wall, both end walls, the six columns' faces (between the orange band and the black collar), Needle Drop's east wall and the ticket hall's side
                 of the east end;
  floor: what the gala's last night left where it would gather: trash heaps and bags in the corners, boxes and flattened cardboard along the south wall, the gala's flyers and
         glass at the shops' kerb, clothes and hard hats dropped on the way to the doors, a wet-floor sign at the spill.
Every model is static, no network record; nothing carries a collision box (litter is walked through as round 5's is); the gameplay clearances are avoided by the floor pieces.
Called by arcade_shell.build() after hall_dress.build; A is the arcade_shell module.
"""
import json
import math
import os

import hall_dress as HD
from studio import build as B

HERE = os.path.dirname(os.path.abspath(__file__))
R9 = json.load(open(os.path.join(HERE, 'parts_r9.json'), encoding='utf-8'))
LAYER = 'hall_dress'
# the back (the side that goes to the wall) of the models whose sheet could not say, read off their sheets by hand (29 Nov)
BACK = {'emergency_shutoff_sm_panel_01': '-x', 'cnd_electric_panels_vent_01_fac': '+y', 'ow_sign03': '-x', 'p7_caution_metal_sign_rusty': '-x',
        'cp_town_pipes_guage': '-x', 'mp_prison_firehose_01': '+y', 'bi_wire_pipes': '+y', 'ship_hallway_fuse_box': '-x', 'conduit_metal_outlet_box': '+y'}
NORMAL = {'+x': (1, 0), '-x': (-1, 0), '+y': (0, 1), '-y': (0, -1)}
AXIS = NORMAL


def _p(model):
    p = R9.get(model) or HD.PARTS[model]
    return p


def _yaw(model, normal):
    """the yaw that turns the model's back to a plane whose face looks along `normal` (a key of NORMAL)"""
    back = BACK.get(model) or R9.get(model, {}).get('back')
    nx, ny = NORMAL[normal]
    if back is None:                    # a round thing (an extinguisher): any yaw
        return 0.0
    for yaw in (0, 90, 180, 270):
        c, s = round(math.cos(math.radians(yaw))), round(math.sin(math.radians(yaw)))
        bx, by = AXIS[back]
        if (bx * c - by * s, bx * s + by * c) == (-nx, -ny):
            return float(yaw)
    raise ValueError('no yaw for %s on %s' % (model, normal))


def put_on(m, model, normal, px, py, id, zc=None, zb=None, scale=1.0, gap=0.5):
    """a model flat to a plane through (px, py) whose face looks along `normal`; centred on the plane point along the plane; zc = height of the middle of its bounds, zb = height of its bottom"""
    p = _p(model)
    mins, maxs = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
    yaw = _yaw(model, normal)
    dx0, dx1, dy0, dy1 = HD._rot(mins, maxs, yaw)
    if normal == '+y':
        o = [px - (dx0 + dx1) / 2.0, py - dy0 + gap]
    elif normal == '-y':
        o = [px - (dx0 + dx1) / 2.0, py - dy1 - gap]
    elif normal == '+x':
        o = [px - dx0 + gap, py - (dy0 + dy1) / 2.0]
    else:
        o = [px - dx1 - gap, py - (dy0 + dy1) / 2.0]
    z = (zb - mins[2]) if zb is not None else (zc - (mins[2] + maxs[2]) / 2.0)
    return B.prop(m, model, (round(o[0], 2), round(o[1], 2), round(z, 2)), yaw=yaw, scale=scale, layer=LAYER, id=id)


def conduit(m, x0, x1, y, z, id, s=3.0):
    """a horizontal conduit run along x on a wall at y: straight_128 pieces turned on their side (pitch 90 puts the model's up along +x), scaled to s, the last one cut to length"""
    n, x, k = 0, x0, 0
    while x < x1 - 1.0:
        sc = min(s, (x1 - x) / 128.0)
        B.prop(m, 'industrial_conduit_metal_1_straight_128', (round(x, 2), y, z), angles=[90.0, 0.0, 0.0], scale=round(sc, 3), layer=LAYER, id='%s_%d' % (id, k))
        x += 128.0 * sc
        k += 1
    return k


def build(A, m):
    HD.PARTS.update({k: v for k, v in R9.items() if k not in HD.PARTS})
    rep = A.REPORT.setdefault('dress_r9', {})
    n0 = sum(1 for o in m.objects() if o['kind'] == 'prop')
    YS, XW, XE, COLS, CY = A.YS, A.XW, A.XE, A.COLS, A.COL_Y
    w0 = sum(1 for o in m.objects() if o['kind'] == 'prop')
    # ---- the south wall (the plane y = YS, facing +y); free spans read off the document: the lightboxes z 60..164 at x -2360/-2270/-2020/-1930, the poster -2140, the lockers
    #      -2650..-2535, the phones -1805..-1675, the directory -1626..-1494, the speakers z 190, the exit signs z 200 and 214
    S = {'s': (YS, '+y')}
    for k, x in enumerate((-2478.0, -1290.0)):
        put_on(m, 'bi_wire_pipes', '+y', x, YS, 'r9_wirepipes_%d' % k, zb=8.0, scale=0.9)
    for k, x in enumerate((-2760.0, -2470.0, -1855.0, -1330.0)):
        put_on(m, 'ship_hallway_fuse_box', '+y', x, YS, 'r9_fuse_s%d' % k, zc=135.0)
    for k, x in enumerate((-2738.0, -2448.0, -1833.0, -1352.0)):
        put_on(m, 'ow_sign03', '+y', x, YS, 'r9_danger_s%d' % k, zc=135.0)
    for k, x in enumerate((-2500.0, -2205.0, -1880.0)):
        put_on(m, 'emergency_shutoff_sm_panel_01', '+y', x, YS, 'r9_panel_s%d' % k, zc=120.0)
    for k, x in enumerate((-2800.0, -2330.0, -1990.0, -1700.0)):
        put_on(m, 'cnd_electric_panels_vent_01_fac', '+y', x, YS, 'r9_vent_s%d' % k, zc=214.0)
    for k, x in enumerate((-2690.0, -1400.0)):
        put_on(m, 'mp_prison_firehose_01', '+y', x, YS, 'r9_hose_s%d' % k, zb=44.0)
    for k, x in enumerate((-2500.0, -1445.0)):
        put_on(m, 'clk_fire_extinguisher_lrg_scaled', '+y', x, YS, 'r9_ext_s%d' % k, zb=0.0, scale=1.5)
    n_run = conduit(m, XW + 4.0, XE - 4.0, YS + 3.0, 229.0, 'r9_conduit_s')                 # the run above the speakers and exit signs (z 200..222), under the grid (244)
    for k, x in enumerate((-2815.0, -2085.0, -1260.0)):                                   # risers from the run down to the sill, a junction box where they meet
        B.prop(m, 'industrial_conduit_metal_1_straight_64', (x, YS + 3.0, 36.0), scale=3.0, layer=LAYER, id='r9_riser_s%d' % k)
        put_on(m, 'conduit_metal_outlet_box', '+y', x, YS, 'r9_junction_s%d' % k, zc=229.0, scale=2.2)
    # ---- the end walls (west: x = XW facing +x; the door at y 3852..3948, posters at y 3800 / 4180, exit sign y 3900; east: x = XE facing -x; D4 at y 3804..3996, posters 4110 / 4190)
    put_on(m, 'ship_hallway_fuse_box', '+x', XW, 3785.0, 'r9_fuse_w0', zc=140.0)
    put_on(m, 'ow_sign03', '+x', XW, 3762.0, 'r9_danger_w0', zc=140.0)
    put_on(m, 'p7_caution_metal_sign_rusty', '+x', XW, 4060.0, 'r9_caution_w0', zc=100.0)
    put_on(m, 'mp_prison_firehose_01', '+x', XW, 4120.0, 'r9_hose_w0', zb=44.0)
    put_on(m, 'clk_fire_extinguisher_lrg_scaled', '+x', XW, 4150.0, 'r9_ext_w0', zb=0.0, scale=1.5)
    put_on(m, 'cnd_electric_panels_vent_01_fac', '+x', XW, 3995.0, 'r9_vent_w0', zc=212.0)
    put_on(m, 'emergency_shutoff_sm_panel_01', '+x', XW, 4005.0, 'r9_panel_w0', zc=120.0)
    put_on(m, 'ship_hallway_fuse_box', '-x', XE, 4045.0, 'r9_fuse_e0', zc=140.0)
    put_on(m, 'ow_sign03', '-x', XE, 4068.0, 'r9_danger_e0', zc=140.0)
    put_on(m, 'cnd_electric_panels_vent_01_fac', '-x', XE, 4020.0, 'r9_vent_e0', zc=212.0)
    put_on(m, 'clk_fire_extinguisher_lrg_scaled', '-x', XE, 4030.0, 'r9_ext_e0', zb=0.0, scale=1.5)
    # ---- the columns' faces: the plain white tile between the orange band (z 80..91) and the black collar (z 127..151); 34 wide
    for k, cx in enumerate(COLS):
        north = ('ship_hallway_fuse_box', 'emergency_shutoff_sm_panel_01')[k % 2]
        south = ('ow_sign03', 'cp_town_pipes_guage', 'emergency_shutoff_sm_panel_01')[k % 3]
        put_on(m, north, '+y', cx, CY + 17.0, 'r9_col_n%d' % k, zc=109.0, gap=0.6)
        if k % 3 != 0:
            put_on(m, south, '-y', cx, CY - 17.0, 'r9_col_s%d' % k, zc=109.0, gap=0.6)
    # ---- Needle Drop's east wall (the plane x -2642 facing -x, y 4240..4470; the counter stands at x -2686..-2660, y 4380..4470) and the ticket hall's side of the east end (x -1199 facing +x)
    put_on(m, 'mp_prison_firehose_01', '-x', -2642.0, 4285.0, 'r9_hose_nd', zb=44.0)
    put_on(m, 'ship_hallway_fuse_box', '-x', -2642.0, 4350.0, 'r9_fuse_nd', zc=140.0)
    put_on(m, 'ow_sign03', '-x', -2642.0, 4330.0, 'r9_danger_nd', zc=140.0)
    put_on(m, 'emergency_shutoff_sm_panel_01', '-x', -2642.0, 4375.0, 'r9_panel_nd', zc=120.0)
    put_on(m, 'cnd_electric_panels_vent_01_fac', '-x', -2642.0, 4305.0, 'r9_vent_nd', zc=205.0)
    put_on(m, 'ship_hallway_fuse_box', '+x', -1199.0, 3770.0, 'r9_fuse_th0', zc=140.0)
    put_on(m, 'emergency_shutoff_sm_panel_01', '+x', -1199.0, 3735.0, 'r9_panel_th0', zc=120.0)
    # ---- the shops' partition (the plane y 4480 facing -y): what the unit's own goods leave free (the drawings, the price board, the menu and today boards, the clocks, the speakers)
    for nm, x, mdl, zc in (('cs0', -2070.0, 'ship_hallway_fuse_box', 150.0), ('cs1', -2300.0, 'cnd_electric_panels_vent_01_fac', 205.0), ('cs2', -2215.0, 'emergency_shutoff_sm_panel_01', 122.0),
                           ('h90', -1845.0, 'ship_hallway_fuse_box', 150.0), ('h91', -1735.0, 'cnd_electric_panels_vent_01_fac', 212.0), ('h92', -1800.0, 'ow_sign03', 150.0),
                           ('hk0', -1580.0, 'ship_hallway_fuse_box', 140.0), ('hk1', -1500.0, 'emergency_shutoff_sm_panel_01', 125.0), ('hk2', -1440.0, 'cnd_electric_panels_vent_01_fac', 205.0),
                           ('hk3', -1545.0, 'ow_sign03', 140.0)):
        put_on(m, mdl, '-y', x, 4480.0, 'r9_part_' + nm, zc=zc)
    rep['wall_added'] = sum(1 for o in m.objects() if o['kind'] == 'prop') - w0
    # ---- the floor: litter with a cause (the gala's last night)
    avoid = [[x - 20.0, CY - 20.0, 0.0, x + 20.0, CY + 20.0, 20.0] for x in COLS]
    avoid += [[-1290.0, 3804.0, 0.0, -1110.0, 3996.0, 60.0], [XW - 90.0, 3836.0, 0.0, XW + 90.0, 3964.0, 60.0]]      # the door mouths (studio check DOOR_MOUTH_BLOCKED: plane +-90 deep, the opening's width)
    sp = HD.Spots(A, m, avoid)
    corners = [(XW + 26.0, YS + 26.0, 22.0), (XE - 26.0, YS + 26.0, 22.0), (XW + 26.0, 4214.0, 22.0), (XE - 26.0, 4214.0, 22.0)]
    feet = [(cx, CY - 30.0, 14.0) for cx in COLS] + [(cx, CY + 30.0, 14.0) for cx in COLS]
    kerb = [(x, 4214.0, 24.0) for x in range(-2900, -1250, 150)]
    wallfoot = [(x, YS + 24.0, 20.0) for x in range(-2900, -1250, 190)]
    doors = [(XE - 60.0, 4035.0, 26.0), (XW + 60.0, 3800.0, 26.0), (XE - 70.0, 4075.0, 26.0)]      # beside the doors, never in their mouths
    full = [XW + 10.0, YS + 6.0, XE - 10.0, 4226.0]
    south = [XW + 10.0, YS + 4.0, XE - 10.0, YS + 40.0]
    kerbr = [XW + 10.0, 4204.0, XE - 10.0, 4228.0]
    n = 0
    n += sp.put(['cp_disco_trash_pile_01', 'cp_disco_trash_pile_02'], [full], 5, 91, 'r9_heap', min_dist=60.0, pad=4.0, scale=(0.4, 0.55), clusters=corners)
    n += sp.put(['com_trashbag2_black'], [full], 6, 92, 'r9_bag', min_dist=30.0, pad=4.0, scale=(0.62, 0.78), clusters=corners + feet)
    n += sp.put(['p7_box_cardboard_b_closed', 'p7_box_cardboard_d_open01', 'com_cardboardbox02'], [south], 8, 93, 'r9_box', min_dist=36.0, pad=4.0, scale=(0.85, 1.0), clusters=wallfoot + corners)
    n += sp.put(['container_cardboard_chinese_bunch_b', 'container_cardboard_chinese_01'], [full], 7, 94, 'r9_flat', min_dist=44.0, pad=4.0, scale=(0.45, 0.6), clusters=wallfoot + kerb + feet)
    n += sp.put(['com_debris_paper_iw6_01'], [kerbr, [XW + 10.0, 4064.0, XE - 10.0, 4204.0]], 10, 95, 'r9_flyer', min_dist=40.0, pad=3.0, scale=(0.5, 0.65), z=0.3, clusters=kerb + doors)
    n += sp.put(['p7_debris_clothing_tshirts_02', 'p7_clothes_womens_crumpled_01_shirt', 'p7_debris_clothing_pants_02'], [[XW + 10.0, 3790.0, XE - 10.0, 4204.0]], 6, 96, 'r9_clothes',
                min_dist=60.0, pad=4.0, scale=(0.95, 1.1), clusters=doors)
    n += sp.put(['glass_beer_bottle_fn_01_dlc1'], [kerbr, south], 6, 97, 'r9_bottle', min_dist=30.0, pad=3.0, scale=(1.1, 1.3), angles=lambda r: [r.choice((0.0, 0.0, 88.0)), r.uniform(0, 360), 0.0], clusters=kerb + wallfoot)
    n += sp.put(['construction_hardhat'], [full], 2, 98, 'r9_hardhat', min_dist=100.0, pad=4.0, clusters=doors + feet)
    n += sp.put(['sign_wet_floor'], [[-1560.0, 3790.0, -1480.0, 3830.0]], 1, 99, 'r9_wetsign', min_dist=40.0, pad=4.0)
    rep['floor_added'] = n
    rep['props_added'] = sum(1 for o in m.objects() if o['kind'] == 'prop') - n0
