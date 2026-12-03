r"""sump_furnish: the Sump's gear, litter and light (S1, 3 Dec 2026): a Victorian pump house the Atmospheric's drowned, kept running by a crew who left in a hurry.

Story in the room, readable in one glance: three pumps still bolted to their plinths and a manifold of valves, gauges and a control cabinet on the east wall; a workbench with a lantern and
lockers on the west; a hoist rail across the vault with a chain and a crate over the pool; a ladder down into the black water; pipes entering it; planks, drums, a tyre, pallets, a tarp,
sandbags and a half-sunk dumpster floating in eddies; and the Painter's way in: a rope and a bent grille on the south wall, party balloons and gift wrap caught on the scum, a string of
party bulbs sagging across the pool (the lights that pool on the water).

STOCK models and STOCK materials only. Never paper-pile models. `put()` refuses any footprint that touches a gameplay keep-out (doors, buy, wheel, vents, flights, the culvert, the drain, the
landing, the pumps) and reports it in REPORT['furnish']['skipped'].

    called by sump_hall.build:  sump_furnish.furnish(m, SH)    with SH the sump_hall module
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_FILES = ('parts_final.json', 'parts_fare.json', 'shop_parts.json', 'parts_r9.json', 'plat_density_parts.json', 'barn_parts.json', 'parts_east.json', 'parts_north.json', 'parts_e3.json',
          'parts_exch.json', 'parts_esc.json')


def _parts():
    d = {}
    for f in _FILES:
        p = os.path.join(HERE, f)
        if os.path.isfile(p):
            for k, v in json.load(open(p, encoding='utf-8')).items():
                if isinstance(v, dict) and 'mins' in v:
                    d.setdefault(k, v)
    return d


XPARTS = _parts()

# keep-outs (x0, y0, x1, y1): nothing with a footprint touches them
KEEP = {
    'landing': (3516.0, 690.0, 3790.0, 800.0), 'buy': (3516.0, 225.0, 3600.0, 385.0), 'wheel': (4530.0, -10.0, 4690.0, 90.0), 'vent_a': (4590.0, 90.0, 4690.0, 195.0),
    'vent_b': (4590.0, 410.0, 4690.0, 515.0), 'culvert': (3975.0, -390.0, 4125.0, -296.0), 'drain': (4085.0, 690.0, 4235.0, 800.0), 'pumps': (4160.0, -10.0, 4372.0, 530.0),
    'flight_w': (3516.0, -110.0, 3720.0, 46.0), 'flight_e': (4480.0, 306.0, 4690.0, 462.0), 'skate': (4100.0, -290.0, 4185.0, -205.0), 'vent_c': (4590.0, -190.0, 4690.0, -50.0), 'hatch': (4000.0, 700.0, 4080.0, 800.0), 'riser_d': (3920.0, 600.0, 4000.0, 680.0), 'riser_e': (4400.0, 520.0, 4480.0, 600.0), 'flight_d15': (3636.0, 690.0, 3790.0, 800.0),
}


CLIP_DEEP = 28.0          # catwalk props: the solid is at most this deep against the wall (see Furn._catwalk_clip)


class Furn:
    def __init__(self, m, SH):
        self.m, self.SH, self.B = m, SH, SH.B
        self.n = {}
        self.skipped = []
        self.placed = 0
        self.unknown = []

    def _catwalk_clip(self, cl, ox, oy):
        """a clip on the catwalk ring (96 wide) is cut to the outer CLIP_DEEP units against its wall: the walkway keeps 68 free. Navigation is a 32 lattice eroded by the agent radius 16, so a
        gap under 64 closes it (S1 integ9, 3 Dec 2026: crates, barrels and the ammo box left 27 to 56 units and the whole Sump lost its navigation: 1285 cells to 83, SPAWNER_NO_NAV_FLOOR on 6).
        The model keeps its look; only the solid is shallower"""
        SH = self.SH
        x0, y0, x1, y1 = ox + cl[0], oy + cl[1], ox + cl[3], oy + cl[4]
        px0, py0, px1, py1 = SH.POOL
        if x1 <= px0 + 1.0:                                   # west strip: wall at IX0
            x0, x1 = max(x0, SH.IX0), min(x1, SH.IX0 + CLIP_DEEP)
        elif x0 >= px1 - 1.0:                                 # east strip: wall at IX1
            x0, x1 = max(x0, SH.IX1 - CLIP_DEEP), min(x1, SH.IX1)
        elif y0 >= py1 - 1.0:                                 # north strip: wall at IY1
            y0, y1 = max(y0, SH.IY1 - CLIP_DEEP), min(y1, SH.IY1)
        elif y1 <= py0 + 1.0:                                 # south strip: wall at IY0
            y0, y1 = max(y0, SH.IY0), min(y1, SH.IY0 + CLIP_DEEP)
        if x1 <= x0 or y1 <= y0:
            return [0.0, 0.0, cl[2], 0.1, 0.1, cl[2] + 0.1]
        return [round(x0 - ox, 1), round(y0 - oy, 1), cl[2], round(x1 - ox, 1), round(y1 - oy, 1), cl[5]]

    def put(self, model, x, y, z, yaw=0.0, scale=1.0, clip=None, keep=True, angles=None, layer='sump_dress', tag=None):
        """a stock model with the middle of its footprint at (x, y), its lowest point on z (before any tilt), yaw about the middle; clip True = footprint to 72 high"""
        p = XPARTS.get(model)
        if not p:
            self.unknown.append(model)
            return None
        mn, mx = [v * scale for v in p['mins']], [v * scale for v in p['maxs']]
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        pts = [(a * c - b * s_, a * s_ + b * c) for a in (mn[0], mx[0]) for b in (mn[1], mx[1])]
        dx0, dx1, dy0, dy1 = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts), max(q[1] for q in pts)
        ox, oy = x - (dx0 + dx1) / 2.0, y - (dy0 + dy1) / 2.0
        if keep:
            bx0, by0, bx1, by1 = ox + dx0, oy + dy0, ox + dx1, oy + dy1
            for nm, (kx0, ky0, kx1, ky1) in KEEP.items():
                if bx0 < kx1 and bx1 > kx0 and by0 < ky1 and by1 > ky0:
                    self.skipped.append((model, round(x), round(y), nm))
                    return None
        cl = None
        if clip:
            h = clip if isinstance(clip, (int, float)) and clip is not True else min(mx[2] - mn[2], 72.0)
            cl = [round(dx0, 1), round(dy0, 1), round(mn[2], 1), round(dx1, 1), round(dy1, 1), round(mn[2] + h, 1)]
            if abs(z - self.SH.CAT) < 1.0:
                cl = self._catwalk_clip(cl, ox, oy)
        self.n[model] = self.n.get(model, 0) + 1
        self.placed += 1
        ang = angles
        return self.B.prop(self.m, model, (round(ox, 2), round(oy, 2), round(z - mn[2], 2)), yaw=yaw, scale=scale, angles=ang, clip=cl, layer=layer,
                           id=tag or 'sump_f_%s_%d' % (model[:22], self.n[model]))


def furnish(m, SH):
    F = Furn(m, SH)
    B, P, S = SH.B, SH.P, SH.S
    CAT, FLOOR, WATER = SH.CAT, SH.FLOOR, SH.WATER
    IX0, IX1, IY0, IY1 = SH.IX0, SH.IX1, SH.IY0, SH.IY1
    SPRING, CROWN = SH.SPRING, SH.CROWN
    put = F.put
    ZW = WATER - 1.5          # things afloat sit a little in the water

    # ------------------------------------------------------------------ the water: eddies of litter (no collision: the pool is a walking place for the dead)
    A = [('p7_zm_der_plank_wood_2x12x96', 4128, 150, 15, 1.4), ('com_junktire', 4140, 185, 0, 1.7), ('com_barrel_black_dirt_havok', 4118, 130, 0, 1.5), ('p7_zm_der_plank_wood_2x12x96', 4100, 170, 100, 1.2)]
    B_ = [('p7_crate_wood_01_short', 4140, 360, 30, 1.4), ('p7_zm_der_plank_wood_2x12x96', 4120, 390, 70, 1.4), ('com_barrel_tan_rust', 4135, 335, 0, 1.5), ('construction_hardhat', 4100, 365, 40, 1.4)]
    C = [('dumpster_ng_closed', 3740, -225, 25, 1.3), ('p7_zm_der_plank_wood_2x12x96', 3690, -250, 5, 1.4), ('dns_sandbag01_singlebent_iw6', 3790, -255, 10, 1.6), ('p7_zm_der_plank_wood_2x12x96', 3700, -200, 95, 1.2)]
    D = []
    for cl in (A, B_, C, D):
        for k, (mdl, x, y, yaw, sc) in enumerate(cl):
            sink = {'com_barrel_black_dirt_havok': 16.0, 'com_barrel_tan_rust': 15.0, 'com_barrel_green_dirt': 16.0, 'com_barrel_fire': 17.0, 'com_barrel_white_rust': 15.0,
                    'equipment_oil_barrel_military_01_blue_dustable': 16.0, 'dumpster_ng_closed': 26.0, 'debris_concrete_rubble_lg_01': 6.0, 'com_wheelbarrow': 8.0, 'p7_brick_broken_pile_01_med': 4.0}.get(mdl, 0.0)
            tilt = {'dumpster_ng_closed': [7.0, yaw, 9.0], 'com_wheelbarrow': [0.0, yaw, 24.0]}.get(mdl)
            put(mdl, x, y, ZW - sink, yaw=yaw, scale=sc, angles=tilt)

    # ------------------------------------------------------------------ the pool's edge: a ladder down, pipes entering the water, scum at the water line
    put('sdf_interior_ladder_01_96', 4010, 700.5, FLOOR, yaw=270.0, layer='sump_dress', tag='sump_ladder_n', keep=False)      # against the north lip's pool face, climbs to the catwalk
    put('sdf_interior_ladder_01_96', 3790, -284.5, FLOOR, yaw=90.0, layer='sump_dress', tag='sump_ladder_s', keep=False)
    for k, (x, y, nx) in enumerate(((3619.0, 520.0, 1.0), (3619.0, -150.0, 1.0), (4581.0, 580.0, -1.0), (4581.0, -120.0, -1.0))):
        # a drop pipe from the catwalk's edge down into the water, with a collar at the rail and a scum stain round its foot
        col, _u = SH.G.cylinder((x, y, WATER - 14.0), (x, y, CAT + 70.0), 6.0, segs=12)
        S.add(SH.MAT['steel_d'], col)
        for cz in (CAT + 60.0, CAT + 8.0):
            ring, _u = SH.G.cylinder((x, y, cz), (x, y, cz + 5.0), 8.5, segs=12)
            S.add(SH.MAT['steel'], ring)
        B.decal(m, material='w/dirt_water_stain_01', at=(x - nx * 6.5, y, WATER + 2.0), normal=(nx, 0, 0), size=(70.0, 50.0), rot=0.0, id='sump_drop_stain_%d' % k)
    for k, y in enumerate(range(-250, 700, 120)):
        B.decal(m, material='w/dirt_water_stain_01', at=(3612.2, float(y), WATER + 4.0), normal=(1, 0, 0), size=(130.0, 34.0), rot=(k * 41) % 30 - 15, id='sump_scum_w_%d' % k)
        B.decal(m, material='w/dirt_water_stain_01', at=(4587.8, float(y) + 40.0, WATER + 4.0), normal=(-1, 0, 0), size=(130.0, 34.0), rot=(k * 23) % 30 - 15, id='sump_scum_e_%d' % k)
    for k, x in enumerate(range(3680, 4540, 140)):
        B.decal(m, material='w/dirt_water_stain_01', at=(float(x), -287.8, WATER + 4.0), normal=(0, 1, 0), size=(130.0, 34.0), rot=(k * 17) % 24 - 12, id='sump_scum_s_%d' % k)
        B.decal(m, material='w/dirt_water_stain_01', at=(float(x), 703.8, WATER + 4.0), normal=(0, -1, 0), size=(130.0, 34.0), rot=(k * 29) % 24 - 12, id='sump_scum_n_%d' % k)

    # ------------------------------------------------------------------ the hoist: a monorail across the vault, a trolley, a chain and a crate over the pool
    rz = -140.0
    g = SH.P.ibeam((3560.0, -150.0), (4460.0, -150.0), rz, rz + 14.0, flange=12.0, ft=2.5, web=3.0)
    S.add(SH.MAT['steel_d'], g['flange'])
    S.add(SH.MAT['steel_d'], g['web'])
    for x in (3700.0, 3980.0, 4260.0, 4440.0):        # hangers up to the vault
        hg, _u = SH.G.cylinder((x, -150.0, rz + 14.0), (x, -150.0, -66.0), 3.0, segs=8)
        S.add(SH.MAT['steel'], hg)
    tx = 3900.0
    S.add(SH.MAT['yellow'], SH._box(tx - 20.0, -160.0, rz - 26.0, tx + 20.0, -140.0, rz))
    tw, _u = SH.G.cylinder((tx, -190.0, rz - 14.0), (tx, -110.0, rz - 14.0), 11.0, segs=14)
    S.add(SH.MAT['steel'], tw)
    put('equipment_industrial_c12_support_chain', tx, -150.0, rz - 26.0 - 78.0 * 1.2, scale=1.2, keep=False, tag='sump_chain')
    put('p7_crate_wood_01_short', tx, -150.0, rz - 26.0 - 78.0 * 1.2 - 31.0 * 1.0, yaw=25.0, scale=1.0, keep=False, tag='sump_hoist_crate')
    # ------------------------------------------------------------------ east wall: the manifold, the gauge boards and the control cabinet
    ex = IX1 - 6.0
    put('electrical_fuse_box_cables_dangle', ex - 8.0, 255.0, CAT, yaw=180.0, scale=1.5, clip=True, tag='sump_ctl_a')
    put('fac_sort_machine_fuse_box_set_01', ex - 8.0, 395.0, CAT, yaw=180.0, scale=1.3, clip=True, tag='sump_fuse_a')
    put('electrical_fuse_box_cables_dangle', ex - 4.0, 30.0, CAT + 8.0, yaw=180.0, scale=1.4, tag='sump_fuse_b')
    put('machinery_reciever_tank_pipe_topper_01', ex - 20.0, 600.0, CAT, yaw=0.0, scale=1.5, clip=True, tag='sump_receiver')
    put('tank_nitrogen_01_white', ex - 16.0, 650.0, CAT, scale=1.6, clip=True, tag='sump_tank_a')
    put('propane_tank_rusty_iw6', ex - 16.0, 680.0, CAT, scale=1.6, clip=True, tag='sump_tank_b')
    for k, y in enumerate((-250.0, -330.0)):
        put('wall_mounted_pipes_01', ex - 4.0, y, CAT + 20.0, yaw=180.0, scale=1.0, tag='sump_wpipes_%d' % k)
    # a gauge board: a plank panel with six gauges (stock, scaled) and a red valve wheel under each, in the gap between the vents
    bx, by = ex - 3.0, 300.0
    S.add(SH.MAT['plinth'], SH._box(bx - 5.0, by - 52.0, CAT + 56.0, bx, by + 52.0, CAT + 118.0, c=0.3, top=0.3))
    for k in range(5):
        put('cp_town_pipes_guage', bx - 7.0, by - 40.0 + 20.0 * k, CAT + 84.0, yaw=180.0, scale=3.0, keep=False, tag='sump_gauge_%d' % k)
        put('cp_town_pipes_guage', bx - 6.0, by - 40.0 + 20.0 * k, CAT + 62.0, yaw=180.0, scale=2.0, keep=False, tag='sump_gauge2_%d' % k)
    # the pumps' manifold: a header pipe along the east wall at 96 high with a stock valve every 110 (the three discharge risers come down into it)
    for y in range(-300, 700, 64):
        if any(k0[0] < ex and k0[1] - 8 < y < k0[3] + 8 and k0[2] > ex - 40 for k0 in (KEEP['vent_a'], KEEP['vent_b'])):
            continue
        put('machinery_oxygen_generator_pipe_64_bare', ex + 0.0, float(y) + 32.0, CAT + 100.0, yaw=90.0, keep=False, tag='sump_header_%d' % y)

    # ------------------------------------------------------------------ west wall: workbench, lockers, a lantern (the crew's corner)
    wx = IX0 + 20.0
    put('mp_dart_workbench_01', wx + 4.0, -340.0, CAT, yaw=0.0, scale=1.3, clip=True, tag='sump_bench')
    put('toolbox_small01_iw6', wx + 2.0, -355.0, CAT + 44.0 * 1.3, yaw=10.0, scale=1.3, keep=False, tag='sump_toolbox')
    put('zmb_tool_hammer_01', wx + 4.0, -320.0, CAT + 44.0 * 1.3, yaw=70.0, scale=1.4, keep=False, tag='sump_hammer')
    put('equipment_aid_tool_bag_01', wx + 6.0, -310.0, CAT + 44.0 * 1.3, yaw=20.0, scale=1.3, keep=False, tag='sump_toolbag')
    for k, y in enumerate((-250.0, -212.0, -174.0)):
        put('lockers_tall01_2x1_iw6', wx - 6.0, y, CAT, yaw=0.0, scale=1.25, clip=True, tag='sump_locker_%d' % k)
    put('dns_locker_set_01', wx - 4.0, -120.0, CAT, yaw=0.0, scale=1.2, clip=True, tag='sump_lockers_set')
    put('com_filecabinetblackopen', wx - 2.0, 60.0, CAT, yaw=0.0, scale=1.2, clip=True, tag='sump_files')
    put('ammo_crate_01_dust', wx + 4.0, 560.0, CAT, yaw=90.0, scale=1.5, clip=True, tag='sump_ammo')
    put('com_stepladder_large', wx + 10.0, 640.0, CAT, yaw=0.0, scale=1.1, clip=True, tag='sump_stepladder')
    put('p7_crate_wood_01_short', wx + 6.0, 480.0, CAT, yaw=10.0, scale=1.3, clip=True, tag='sump_crate_c')
    put('p7_crate_wood_01_short', wx + 6.0, 480.0, CAT + 31.0 * 1.3, yaw=-14.0, scale=1.1, clip=False, tag='sump_crate_d')
    put('com_barrel_black', wx + 12.0, 430.0, CAT, scale=1.3, clip=True, tag='sump_barrel_w1')
    put('com_barrel_tan_rust', wx + 14.0, 410.0, CAT, scale=1.3, clip=True, tag='sump_barrel_w2')

    # ------------------------------------------------------------------ south wall: hose reel, spool, planks, sandbags and drums either side of the culvert
    sy = IY0 + 20.0
    put('cable_spool_pmars_01', 3700.0, sy + 6.0, CAT, scale=1.4, clip=True, tag='sump_spool')
    put('mp_prison_firehose_01', 3780.0, sy + 6.0, CAT, yaw=0.0, scale=1.5, clip=False, tag='sump_hose')
    put('p7_zm_der_plank_wood_2x12x96', 3860.0, sy - 8.0, CAT + 2.0, yaw=0.0, scale=1.3, tag='sump_plank_s1')
    put('p7_zm_der_plank_wood_2x12x96', 3870.0, sy - 8.0, CAT + 6.0, yaw=0.0, scale=1.3, tag='sump_plank_s2')
    put('dns_sandbag01_singlebent_iw6', 3920.0, sy, CAT, yaw=12.0, scale=1.6, tag='sump_sb_1')
    put('dns_sandbag01_singlebent_iw6', 3945.0, sy + 2.0, CAT, yaw=-8.0, scale=1.6, tag='sump_sb_2')
    put('com_barrel_green_dirt', 4160.0, sy, CAT, scale=1.4, clip=True, tag='sump_barrel_s1')
    put('equipment_oil_barrel_military_01_blue_dustable', 4195.0, sy, CAT, scale=1.4, clip=True, tag='sump_barrel_s2')
    put('com_wheelbarrow', 4270.0, sy + 4.0, CAT, yaw=0.0, scale=1.4, clip=True, tag='sump_wheelbarrow')
    put('cp_disco_subway_lockers_02', 4380.0, sy - 2.0, CAT, yaw=0.0, scale=1.3, clip=True, tag='sump_lockers_s')
    put('com_trashbin_sml', 4440.0, sy, CAT, scale=1.5, clip=True, tag='sump_bin')
    put('p7_zm_der_plank_wood_2x12x96', 4520.0, sy - 6.0, CAT + 2.0, yaw=0.0, scale=1.3, tag='sump_plank_s3')
    put('crr_industrial_cart_sm', 4590.0, sy + 6.0, CAT, yaw=0.0, scale=1.2, clip=True, tag='sump_cart')
    put('ladder_metal_leaning', 3612.0, sy - 4.0, CAT, yaw=90.0, scale=1.0, tag='sump_ladder_lean')

    # ------------------------------------------------------------------ north wall: a generator and its hose, drums, a work table with a lamp
    ny = IY1 - 22.0
    put('machinery_generator_portable_01', 3860.0, ny, CAT, yaw=180.0, scale=1.6, clip=True, tag='sump_gen')
    put('p7_cai_work_table_wood_01_bare', 3960.0, ny + 6.0, CAT, yaw=90.0, scale=1.3, clip=True, tag='sump_table')
    put('p7_light_hurricane_lamp', 3955.0, ny + 6.0, CAT + 36.0 * 1.3, scale=1.4, keep=False, tag='sump_lamp_prop')
    put('com_barrel_black_dirt_havok', 4290.0, ny, CAT, scale=1.4, clip=True, tag='sump_barrel_n1')
    put('com_barrel_fire', 4325.0, ny, CAT, scale=1.4, clip=True, tag='sump_barrel_n2')
    put('p7_crate_wood_01_tall', 4400.0, ny, CAT, yaw=5.0, scale=1.3, clip=True, tag='sump_crate_n1')
    put('p7_crate_wood_01_short', 4450.0, ny, CAT, yaw=-12.0, scale=1.3, clip=True, tag='sump_crate_n2')
    put('p7_crate_wood_01_short', 4500.0, ny, CAT, yaw=8.0, scale=1.3, clip=True, tag='sump_crate_n3')
    put('misc_duffelbag_01', 4560.0, ny, CAT, yaw=60.0, scale=1.3, tag='sump_duffel')
    put('com_trashbag2_black', 4620.0, ny, CAT, scale=1.4, tag='sump_bag_n')

    # ------------------------------------------------------------------ light: pools of it on the water. A sagging string of party bulbs across the pool and work lamps at the stations
    # pools on the water: three work lamps hung low over the pool on chains, and one rim light on the back (east) wall
    for k, (lx, ly) in enumerate(((3960.0, 430.0), (3960.0, -80.0))):  # lead 3 Dec: third bulb dropped, bulbs lower and tighter so they pool on the water, not a disc on the vault
        # integ14: the baker's reach is the document radius x 2.5 (layout_lights) with window (1 - (d/R)^4)^2. At radius 0.7 (R 221 after the catalogue's 0.55) the water
        # 168 below got 0.44 of the light under the bulb and nothing past 144 to the side: a small dim pool. 1.25 (R 395): 0.94 under the bulb, the pool reaches 357 to the side
        B.fixture(m, 'bare_bulb', (lx, ly, -240.0), 0.0, kelvin=3200, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_water_lamp_%d' % k, intensity=0.9, radius=1.25)
        ch, _u = SH.G.cylinder((lx, ly, -240.0), (lx, ly, -66.0), 1.2, segs=6)
        S.add(SH.MAT['black'], ch)
    for k, ry in enumerate((140.0, 300.0, 460.0)):
        # integ14: the rim LEDs' axis fell 1 in 4 and met the water about 470 away, past their baker reach (R 289): their beams lit the far walls, not the water. Aimed down
        # at the water's east strip (266 away) with radius 1.1 (R 454)
        ids = B.fixture(m, 'wall_led', (ex, ry, -290.0), 180.0, kelvin=3000, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_rim_east_%d' % k, intensity=0.3, radius=1.1)
        for lid in ids[1:]:
            o = m.get(lid)['origin']
            d = [4440.0 - o[0], ry - o[1], SH.WATER - o[2]]
            n = math.sqrt(sum(c * c for c in d))
            m.update(lid, dir=[round(c / n, 4) for c in d])
    # integ14: the integ13 clip of the Sump (0.41 %, limit 0.5 %) sits in two frames. `sump_pool` 1.19 %: its hot core (x 1120-1280, y 160-400) is the bench lantern
    # (2200 K omni 24 off the west wall, projected at 1250,294): 1.0 -> 0.35 and a shorter reach, with the zone's +0.5 stop 0.49 of before (-1 stop).
    # `sump_door` 0.60 %: the work table under the desk lamp (projected at 145,400; hot x 80-320, y 400-560): 0.4 -> 0.18, with the zone's +0.5 stop 0.64 of before (-0.65 stop)
    # integ15: bring down the right-wall pool and the vault oval visible in sump_pool.
    B.fixture(m, 'lantern', (wx + 4.0, -330.0, CAT + 44.0 * 1.3), 0.0, group='flicker', bake='baked', zone='sump', layer='sump_lights', id='sump_lantern_bench', intensity=0.12, radius=0.7)
    B.fixture(m, 'desk_lamp', (3960.0, ny + 6.0, CAT + 36.0 * 1.3), 0.0, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_lamp_table', intensity=0.18)
    B.fixture(m, 'hanging_lantern', (tx, -150.0, rz - 26.0), 0.0, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_lamp_hoist', intensity=0.075)
    SH.REPORT['furnish'] = {'placed': F.placed, 'skipped': F.skipped, 'unknown': sorted(set(F.unknown)), 'by_model': F.n}
    return F
