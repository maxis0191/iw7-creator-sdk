r"""west_breach: the Breach (bible zone 15), Lodestar's 1983 excavation from the Fare Hall's west wall down into the Victorian works (worker S-W, 1 Dec 2026; W1-WEST.md).

    called by station_doc.build:  west_breach.build(m)   (west_parlour.build(m), west_vault.build(m) follow)

Box x -2048..-1216, y 3000..3400 (the zone box starts at x -2064: the Parlour's east wall holds the foot's mouth). The ramp is the stock stair construction: a foot landing 96
long at z -384, 40 treads (rise 9.6, run 16, 640 long) and a top landing 96 long at z 0, D6 in the east wall (x -1216..-1200, y 3216..3392, the Fare Hall's west wall).
Walls are cut by strata that follow absolute height: 1893 glazed brick under z -250, 1931 brick to -110, rubble fill to 40, the 1978 tile above. The ceiling is a plane 290
above the ramp (shoring frames every 96, lagging boards between), so the Capsule Post's pipe over x -1880 (z 244 up) stays above it.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import west_common as W  # noqa: E402
from west_common import B, P, MAT, copy_get, lathe, strata_face  # noqa: E402
import north_common as NC  # noqa: E402

K = NC.Kit('br', None)
REPORT = K.report
LAYERS = ('br_shell', 'br_joinery', 'br_dress', 'br_lights', 'br_gameplay', 'br_cams')

X0, X1, Y0, Y1 = -2048.0, -1216.0, 3000.0, 3400.0
ZB, ZT = -384.0, 0.0
FOOT = (-2048.0, -1952.0)            # foot landing
STAIR = (-1952.0, -1312.0)           # 40 treads
TOP = (-1312.0, -1216.0)             # top landing
STEPS, RISE, RUN = 40, 9.6, 16.0
HEAD = 290.0
D6 = (3216.0, 3392.0, 0.0, 224.0)    # east wall, y range, z range
WT = 16.0
STRATA = [(-500.0, -250.0, MAT['gbrick']), (-250.0, -110.0, MAT['brick']), (-110.0, 40.0, MAT['concrete_d']), (40.0, 400.0, MAT['tile_dmg'])]


def fz(x):
    """the ramp's floor height at x"""
    if x <= STAIR[0]:
        return ZB
    if x >= STAIR[1]:
        return ZT
    return ZB + RISE * (x - STAIR[0]) / RUN


def cz(x):
    return fz(x) + HEAD


# ------------------------------------------------------------------------------------------------ shell
def shell(m):
    K.layer(m, 'shell')
    B.floor(m, [X0 - 16.0, Y0, FOOT[1], Y1], ZB, MAT['concrete_d'], id='br_floor_foot')
    B.floor(m, [TOP[0], Y0, X1, Y1], ZT, MAT['concrete_d'], id='br_floor_top')
    B.stair(m, ((FOOT[1] + 0.0), (Y0 + Y1) / 2.0, ZB), 0.0, STEPS, RISE, RUN, MAT['planks'], width=Y1 - Y0, name='br_ramp', layer='br_shell', id='br_ramp')
    # side walls: collision + strata faces; the east wall carries D6
    B.wall(m, [X0 - 16.0, Y0 - WT, -420.0, X1, Y0, 320.0], MAT['brick'], axis='x', mode='collision', id='br_wall_s')
    B.wall(m, [X0 - 16.0, Y1, -420.0, X1, Y1 + WT, 320.0], MAT['brick'], axis='x', mode='collision', id='br_wall_n')
    B.wall(m, [X1, Y0 - WT, -16.0, X1 + WT, Y1 + WT, 320.0], MAT['brick'], axis='y', openings=[(D6[0], D6[1], D6[2], D6[3])], id='br_wall_e')
    # the thin floor under D6's doorway (the wall's thickness) so the door's threshold has a floor
    B.floor(m, [X1, D6[0], X1 + WT, D6[1]], ZT, MAT['concrete_d'], id='br_floor_d6')
    K.layer(m, 'shell')
    # strata faces, the room side of each wall (x from the Parlour mouth to the east wall)
    xs = X0
    strata_face(K.soup, 'x', Y0 + 0.5, xs, X1, ZB, 330.0, +1, STRATA)
    strata_face(K.soup, 'x', Y1 - 0.5, xs, X1, ZB, 330.0, -1, STRATA)
    east = P.wall_face('y', X1 + 0.5, Y0, Y1, ZT, 300.0, -1, openings=[D6])
    K.soup.add(MAT['brick'], east)
    # a ragged mouth in the old wall: the Parlour's side builds its own arch; here the foot's west end is closed above the arch by the Parlour's wall
    # ceiling: collision steps (a clip box over each 64), render a sloped plane
    x = FOOT[1] - 64.0
    k = 0
    while x < X1:
        xa, xb = x, min(x + 64.0, X1)
        top = cz(xb) if xa >= STAIR[0] - 1.0 else cz(xa)
        K.clip(m, [xa, Y0, top, xb, Y1, top + 24.0], id='br_ceil_%d' % k, layer='br_joinery')
        x += 64.0
        k += 1
    K.clip(m, [FOOT[0], Y0, cz(FOOT[0]), FOOT[1] - 64.0, Y1, cz(FOOT[0]) + 24.0], id='br_ceil_foot', layer='br_joinery')
    tris = []
    xa = STAIR[0] - 96.0
    pts = [(xa, cz(xa)), (STAIR[0], cz(STAIR[0])), (STAIR[1], cz(STAIR[1])), (X1, cz(STAIR[1]))]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        tris += P.quad((xa, Y0, za), (xb, Y0, zb), (xb, Y1, zb), (xa, Y1, za))[::1]
    # flip to face down
    tris = [[t[0], t[2], t[1]] for t in tris]
    K.soup.add(MAT['walnut2'], tris)
    # the boards of the lagging: pale strips between the frames (render only)


# ------------------------------------------------------------------------------------------------ shoring, hoarding, vault ring
def shoring(m):
    K.layer(m, 'dress')
    n = 0
    for i in range(0, 8):
        x = -1904.0 + 96.0 * i
        z0a, z0b = fz(x), fz(x)
        ctop = cz(x)
        for y in (Y0 + 6.0, Y1 - 18.0):                      # posts, 12 across, hugging the walls
            K.rbox([x - 7.0, y, z0a, x + 7.0, y + 12.0, ctop], MAT['planks'], c=0.8)
        K.rbox([x - 8.0, Y0, ctop - 12.0, x + 8.0, Y1, ctop], MAT['planks'], c=0.8)        # the cap beam
        K.rbox([x - 5.0, Y0 + 12.0, ctop - 36.0, x + 5.0, Y0 + 20.0, ctop - 12.0], MAT['planks'], c=0.6)       # corner brace
        K.rbox([x - 5.0, Y1 - 20.0, ctop - 36.0, x + 5.0, Y1 - 12.0, ctop - 12.0], MAT['planks'], c=0.6)
        # wedges between post and wall, a hazard band on the post at eye height
        for y in (Y0 + 6.0, Y1 - 18.0):
            K.rbox([x - 7.2, y - 0.1, z0a + 40.0, x + 7.2, y + 12.1, z0a + 52.0], MAT['hazard'], c=0.4)
        n += 1
    REPORT['frames'] = n


def hoarding(m):
    """D6's plywood hoarding on the top landing: two sheeted wings either side of the doorway, a header with the sign, Lodestar's chevrons"""
    K.layer(m, 'joinery')
    xf = X1 - 1.0
    y_lo, y_hi = D6[0], D6[1]
    for ya, yb in ((Y0 + 2.0, y_lo - 8.0), (y_hi + 8.0, Y1 - 2.0)):
        n = max(1, int((yb - ya) / 48.0))
        w = (yb - ya) / n
        for i in range(n):
            K.rbox([xf - 3.0, ya + i * w + 0.6, 0.0, xf, ya + (i + 1) * w - 0.6, 232.0], MAT['wood2'], c=0.3)
        K.rbox([xf - 5.0, ya, 228.0, xf, yb, 240.0], MAT['planks'], c=0.5)
        K.rbox([xf - 5.0, ya, 40.0, xf, yb, 46.0], MAT['planks'], c=0.5)
        K.rbox([xf - 3.2, ya, 150.0, xf, yb, 170.0], MAT['hazardy'], c=0.2)
    for yy in (y_lo - 14.0, y_hi + 2.0):                      # the doorway's heavy posts
        K.rbox([xf - 8.0, yy, 0.0, xf, yy + 12.0, 236.0], MAT['steel2'], c=0.8)
    K.rbox([xf - 8.0, y_lo - 14.0, 224.0, xf, y_hi + 14.0, 240.0], MAT['steel2'], c=0.8)
    B.sign(m, text=copy_get('br_hoarding', 'LODESTAR' + chr(10) + 'AUTHORISED ONLY'), at=(xf - 3.4, (y_lo + y_hi) / 2.0, 200.0 if False else 232.0), normal=(-1.0, 0.0, 0.0), size=(120.0, 20.0), font='impact',
           color=[0.1, 0.1, 0.1], background=[0.95, 0.8, 0.1], layer='br_joinery', id='br_sign_hoarding')
    B.sign(m, text=copy_get('br_hoarding', 'LODESTAR' + chr(10) + 'AUTHORISED ONLY'), at=(xf - 3.4, Y0 + 70.0, 118.0), normal=(-1.0, 0.0, 0.0), size=(80.0, 40.0), font='impact',
           color=[0.1, 0.1, 0.1], background=[0.95, 0.8, 0.1], layer='br_joinery', id='br_sign_hoarding_s')
    B.sign(m, text=copy_get('br_danger', 'DANGER: UNSHORED VOID'), at=(xf - 3.4, Y1 - 70.0, 118.0), normal=(-1.0, 0.0, 0.0), size=(112.0, 30.0), font='bahnschrift',
           color=[0.95, 0.94, 0.88], background=[0.6, 0.05, 0.05], layer='br_joinery', id='br_sign_danger')
    # the brick vault ring round the doorway on the Fare Hall's side is the hall's; here a brick arch seat inside the opening's reveal
    for yy in (y_lo - 4.0, y_hi):
        K.rbox([X1, yy, 0.0, X1 + WT, yy + 4.0, 228.0], MAT['brick'], c=0.3)
    K.rbox([X1, y_lo - 4.0, 224.0, X1 + WT, y_hi + 4.0, 232.0], MAT['brick'], c=0.3)


def strand_desk(m):
    """Dr. Strand's field desk on the foot landing (z -384): desk, chair, lamp lit, notes, core boxes; the trays on the top landing"""
    K.layer(m, 'joinery')
    z = ZB
    K.place(m, 'lab_desk_02', -2004.0, Y1 - 50.0, yaw=0.0, z=z, id='br_desk_strand', clip=True)
    K.place(m, 'p7_cai_chair_wood', -1976.0, Y1 - 50.0, yaw=180.0, z=z, id='br_chair_strand', layer='br_dress')
    K.place(m, 'hjk_clipboard_wpaper', -2012.0, Y1 - 44.0, yaw=20.0, z=z + 35.0, id='br_desk_clip', layer='br_dress')
    K.place(m, 'base_book_group_01a', -1998.0, Y1 - 62.0, yaw=0.0, z=z + 35.0, id='br_desk_books', layer='br_dress')
    B.sign(m, text=copy_get('br_strand_desk', 'DR. STRAND - FIELD SURVEY 1983'), at=(-2004.0, Y1 - 69.0, z + 36.0), normal=(0.0, 0.0, 1.0), size=(26.0, 5.0), font='bahnschrift', color=[0.95, 0.94, 0.88],
           background=[0.12, 0.12, 0.14], layer='br_joinery', id='br_strand_card')
    # a wall map of the strata: the three depths painted on the north wall beside the desk
    for k, (key, dflt, zz) in enumerate((('br_depth_a', '-6.4M (1978)', 60.0), ('br_depth_b', '-11.2M (1931)', 124.0), ('br_depth_c', '-18.0M (1893)', 188.0))):
        B.sign(m, text=copy_get(key, dflt), at=(-2032.0, Y1 - 0.8, ZB + zz), normal=(0.0, -1.0, 0.0), size=(48.0, 9.0), font='bahnschrift', color=[0.1, 0.1, 0.1], background=[0.9, 0.85, 0.5],
               layer='br_joinery', id='br_depth_%d' % k)
    K.rbox([-2044.0, Y1 - 1.6, ZB + 40.0, -2020.0, Y1 - 0.6, ZB + 210.0], MAT['wood'], c=0.2)
    # core sample trays on a steel rack at the top landing's south wall (z 0)
    for k, xx in enumerate((-1296.0, -1264.0, -1232.0)):
        pass
    rx0, rx1, ry = -1300.0, -1236.0, Y0 + 2.0
    K.rbox([rx0, ry, 0.0, rx1, ry + 24.0, 3.0], MAT['steel2'], c=0.3)
    for zz in (22.0, 50.0, 78.0):
        K.rbox([rx0, ry, zz, rx1, ry + 24.0, zz + 2.0], MAT['steel2'], c=0.2)
    for xx in (rx0, rx1 - 2.0):
        K.rbox([xx, ry, 0.0, xx + 2.0, ry + 24.0, 96.0], MAT['steel2'], c=0.2)
    for k, zz in enumerate((24.0, 52.0, 80.0)):
        for j in range(3):
            xc = rx0 + 12.0 + 20.0 * j
            K.rbox([xc - 8.0, ry + 3.0, zz, xc + 8.0, ry + 21.0, zz + 5.0], MAT['wood2'], c=0.4)
            for q in range(4):
                K.soup.add(MAT['concrete_d'] if (k + j + q) % 2 else MAT['brick'], lathe(xc - 6.0 + q * 4.0, ry + 12.0, zz + 5.0, [(1.8, 0.0), (1.8, 14.0)], sides=8, axis='y'))
    K.clip(m, [rx0, ry, 0.0, rx1, ry + 24.0, 96.0], id='br_rack_clip', layer='br_joinery')
    B.sign(m, text=copy_get('br_core_tray', 'BOREHOLE 07 - DEPTH 18M'), at=((rx0 + rx1) / 2.0, ry + 25.0, 100.0), normal=(0.0, 1.0, 0.0), size=(60.0, 8.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.9, 0.88, 0.8], layer='br_joinery', id='br_core_label')
    B.sign(m, text=copy_get('br_notice', 'LODESTAR SITE - BREACH RAMP'), at=(-1380.0, Y0 + 0.8, 118.0), normal=(0.0, 1.0, 0.0), size=(70.0, 40.0), font='bahnschrift', color=[0.1, 0.1, 0.1],
           background=[0.93, 0.9, 0.78], layer='br_joinery', id='br_notice_board')


def dressing(m):
    K.layer(m, 'dress')
    R = NC.rng(1983)
    # spoil heaps against both walls of the ramp, props set on the slope
    rubble = [p for p in ('debris_concrete_rubble_sm_11', 'com_asphalt_rubble_debris_01', 'p7_debris_asphalt_and_dirt_pile', 'cp_disco_trash_pile_02') if p in NC.PARTS]
    for k in range(11):
        x = R.uniform(FOOT[1] + 30.0, STAIR[1] - 30.0)
        side = Y0 + R.uniform(22.0, 46.0) if k % 2 else Y1 - R.uniform(28.0, 52.0)
        if rubble:
            K.place(m, R.choice(rubble), x, side, yaw=R.uniform(0.0, 360.0), z=fz(x) + 2.0, id=K.nid('br_spoil'))
    # cable drums, barrels, a wheelbarrow, cones, barricades on the landings
    K.place(m, 'cable_spool_pmars_01', -1280.0, Y1 - 40.0, yaw=20.0, z=ZT, id='br_spool', clip=True)
    K.place(m, 'com_barrel_tan_rust', -1240.0, Y1 - 90.0, yaw=0.0, z=ZT, id='br_barrel_a', clip=True)
    K.place(m, 'com_barrel_white_rust', -1262.0, Y1 - 96.0, yaw=0.0, z=ZT, id='br_barrel_b', clip=True)
    K.place(m, 'com_wheelbarrow', -1990.0, Y0 + 40.0, yaw=60.0, z=ZB, id='br_wheelbarrow', clip=True)
    K.place(m, 'cp_disco_street_barricade_light', -1982.0, 3130.0, yaw=90.0, z=ZB, id='br_barricade_foot', clip=True)
    K.place(m, 'traffic_cone_sml_01', -1930.0, 3150.0, z=ZB, id='br_cone_a', layer='br_dress')
    K.place(m, 'traffic_cone_sml_01', -1900.0, 3145.0, z=fz(-1900.0), id='br_cone_b', layer='br_dress')
    K.place(m, 'ctl_light_spotlight_generator_on', -1290.0, 3040.0, yaw=270.0, z=ZT, id='br_floodlight', clip=True)
    K.place(m, 'zom_machinery_generator_portable_01', -1262.0, 3060.0, yaw=270.0, z=ZT, id='br_genset', clip=True)
    K.place(m, 'crate_wood_closed_iw6', -1296.0, 3350.0, yaw=0.0, z=ZT, id='br_crate_a', clip=True)
    K.place(m, 'p7_crate_wood_01_short', -1266.0, 3330.0, yaw=30.0, z=ZT, id='br_crate_b', clip=True)
    for k in range(5):
        K.place(m, 'p7_debris_plywood_4x8_cracked_white', R.uniform(-1300.0, -1240.0), R.uniform(3250.0, 3300.0), yaw=R.uniform(0, 360), z=ZT + 0.5 + k * 0.6, id=K.nid('br_ply')) if False else None
    # a cable run and a conduit along the north wall, stapled to the shoring
    for i in range(6):
        x = -1930.0 + 120.0 * i
        K.rbox([x - 40.0, Y1 - 3.0, fz(x) + 140.0, x + 40.0, Y1 - 1.0, fz(x) + 146.0], MAT['black'], c=0.3)
    W.pipe_h(K, 'x', Y1 - 6.0, -1990.0, -1230.0, ZB + 276.0 if False else ZT + 150.0, 3.0, mat='steel2', collars=True) if False else None


def lights(m):
    K.layer(m, 'lights')
    for i in range(0, 8):
        x = -1904.0 + 96.0 * i
        warm = 2300 + 260 * i
        B.fixture(m, 'bare_bulb', (x, (Y0 + Y1) / 2.0 + (-90.0 if i % 2 else 90.0), cz(x) - 12.0), 0.0, kelvin=warm, intensity=1.15, radius=1.15, group='emergency', bake='baked', zone='breach',
                  layer='br_lights', id='br_bulb_%d' % i)
    B.fixture(m, 'caged_bar', (-1264.0, 3200.0, cz(-1264.0)), 0.0, kelvin=4300, intensity=0.9, radius=1.2, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_bar_top')
    B.fixture(m, 'desk_lamp', (-2004.0, Y1 - 50.0, ZB + 35.0), 0.0, kelvin=2700, intensity=1.0, radius=0.9, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_lamp_strand')
    B.fixture(m, 'beacon_wall', (-1240.0, Y0 + 1.0, 130.0), 90.0, group='emergency', bake='baked', zone='breach', layer='br_lights', id='br_beacon_top')


def gameplay(m):
    K.layer(m, 'gameplay')
    B.zone(m, 'breach', [X0 - 16.0, Y0, ZB - 16.0, X1, Y1, 304.0], layer='br_gameplay', id='zone_breach')
    # D6: Lodestar's hoarding door (the base's id; the base door is removed with stair_b and rebuilt here at 1250)
    B.door(m, 'd_stair_b_hall', [X1, D6[0], 0.0, X1 + WT, D6[1], D6[3]], 1250, zones=['ticket_hall', 'breach'], layer='br_gameplay', id='door_D6')
    B.wallbuy(m, (-1264.0, Y0 + 6.0, ZT), 'carbine', 750, 90.0, layer='br_gameplay', id='br_buy_carbine')
    try:
        import plat_items
        B.decal(m, image=plat_items.chalk_png('rifle'), at=(-1264.0, Y0 + 0.8, 66.0), normal=(0.0, 1.0, 0.0), size=(80.0, 40.0), layer='br_gameplay', id='br_chalk_carbine')
    except Exception as e:
        REPORT.setdefault('notes', []).append('chalk decal skipped: %s' % e)
    sp = [('br_spawn_chute_n', (-1700.0, Y1, fz(-1700.0)), 270.0, 'wall'), ('br_spawn_cut_s', (-1500.0, Y0, fz(-1500.0)), 90.0, 'wall'),
          ('br_spawn_roof', (-1560.0, 3200.0, cz(-1560.0)), 270.0, 'ceiling'), ('br_spawn_foot_s', (-2000.0, 3060.0, ZB), 0.0, 'ground'),
          ('br_spawn_foot_n', (-1990.0, 3290.0, ZB), 180.0, 'ground'), ('br_spawn_top_s', (-1250.0, 3040.0, ZT), 180.0, 'ground')]
    for idn, at, yaw, kind in sp:
        B.spawner(m, at, yaw, kind=kind, layer='br_gameplay', id=idn)
    K.rbox([-1710.0, Y1 - 1.4, fz(-1700.0) + 4.0, -1650.0, Y1 - 0.3, fz(-1700.0) + 50.0], MAT['black'], c=0.3)
    K.rbox([-1530.0, Y0 + 0.3, fz(-1500.0) + 4.0, -1470.0, Y0 + 1.4, fz(-1500.0) + 50.0], MAT['black'], c=0.3)
    REPORT['spawners'] = [s[0] for s in sp]


def cameras(m):
    K.layer(m, 'cams')
    cams = [('west_breach_top', (-1240.0, 3200.0, 62.0), 180.0, -14.0), ('west_breach_foot', (-2030.0, 3200.0, ZB + 62.0), 0.0, 12.0), ('west_breach_mid', (-1700.0, 3040.0, fz(-1700.0) + 62.0), 70.0, 4.0),
            ('west_breach_hoarding', (-1480.0, 3200.0, fz(-1480.0) + 62.0), 5.0, 2.0)]
    for nm, eye, yaw, pitch in cams:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in cams]


def build(m, A=None):
    for ly in LAYERS:
        m.add_layer(ly)
    shell(m)
    shoring(m)
    hoarding(m)
    strand_desk(m)
    dressing(m)
    lights(m)
    gameplay(m)
    cameras(m)
    REPORT['trim_meshes'] = K.flush(m, layer='br_shell')
    return {'layers': list(LAYERS), 'report': REPORT}
