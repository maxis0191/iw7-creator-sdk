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
    'flight_w': (3516.0, -110.0, 3720.0, 46.0), 'flight_e': (4480.0, 306.0, 4690.0, 462.0), 'skate': (4100.0, -290.0, 4185.0, -205.0), 'flight_d15': (3636.0, 690.0, 3790.0, 800.0),
}


class Furn:
    def __init__(self, m, SH):
        self.m, self.SH, self.B = m, SH, SH.B
        self.n = {}
        self.skipped = []
        self.placed = 0
        self.unknown = []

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
    A = [('p7_zm_der_plank_wood_2x12x96', 3960, 180, 20, 1.4), ('p7_zm_der_plank_wood_2x12x96', 4005, 205, 112, 1.4), ('p7_zm_der_plank_wood_2x12x96', 3930, 235, 68, 1.3),
         ('cp_town_wood_plank_old_96_splintered', 4045, 150, 160, 1.3), ('com_junktire', 3985, 120, 0, 1.7), ('construction_hardhat', 4022, 245, 40, 1.4),
         ('decor_balloon_a_red', 3940, 140, 10, 1.3), ('decor_balloon_a_yellow', 3925, 150, 80, 1.3), ('decor_balloon_a_blue', 4075, 270, 150, 1.3), ('toy_gift_wrap_01', 3880, 260, 30, 0.6),
         ('p7_crate_wood_01_short', 4070, 215, 35, 1.3), ('com_barrel_black_dirt_havok', 3970, 285, 0, 1.5), ('p7_bottle_glass_wine_broken_03', 3900, 190, 0, 2.0)]
    B_ = [('com_wooden_pallet', 3700, 420, 5, 1.6), ('com_wooden_pallet', 3768, 440, 38, 1.6), ('com_wooden_pallet', 3720, 500, 75, 1.6), ('flat_tarp_01', 3820, 560, 12, 1.4),
          ('equipment_oil_barrel_military_01_blue_dustable', 3680, 600, 0, 1.5), ('com_trashbag2_black', 3790, 380, 40, 1.6), ('trash_bag_large_empty', 3860, 470, 10, 1.6),
          ('p7_crate_wood_01_short', 3840, 620, 60, 1.4), ('rope_pile_iw6', 3740, 330, 0, 1.4), ('zmb_bucket_01_rusty', 3700, 570, 0, 1.6), ('decor_balloon_a_green', 3900, 520, 30, 1.3),
          ('decor_balloon_a_pink', 3880, 540, 100, 1.3), ('com_barrel_tan_rust', 3980, 470, 0, 1.5), ('p7_zm_der_plank_wood_2x12x96', 3940, 600, 80, 1.4)]
    C = [('dumpster_ng_closed', 3820, -170, 25, 1.4), ('p7_zm_der_plank_wood_2x12x96', 3700, -200, 5, 1.4), ('p7_zm_der_plank_wood_2x12x96', 3730, -150, 95, 1.3), ('dns_sandbag01_singlebent_iw6', 3920, -215, 10, 1.6),
         ('dns_sandbag01_singleflat_iw6', 3950, -170, 40, 1.6), ('p7_54i_gear_shoes', 3880, -90, 20, 1.8), ('com_barrel_green_dirt', 3980, -100, 0, 1.5), ('cp_disco_street_trashcan_01', 3780, -250, 0, 1.5),
         ('com_junktire', 3690, -100, 0, 1.6), ('misc_duffelbag_03', 3860, -255, 70, 1.5)]
    D = [('mil_sandbag_desert_long', 4480, 240, 80, 1.2), ('p7_brick_broken_pile_01_med', 4440, 170, 20, 1.5), ('debris_concrete_rubble_lg_01', 4500, 110, 60, 1.4), ('com_barrel_fire', 4430, 270, 0, 1.5),
         ('com_wheelbarrow', 4520, 200, 100, 1.3), ('p7_zm_der_plank_wood_2x12x96', 4460, 130, 100, 1.4), ('decor_balloon_a_orange', 4410, 210, 0, 1.3), ('rolled_tarp', 4400, 330, 90, 1.2),
         ('com_wooden_pallet', 4440, 560, 20, 1.6), ('com_barrel_white_rust', 4500, 620, 0, 1.5), ('p7_zm_der_plank_wood_2x12x96', 4390, 600, 30, 1.4), ('com_trashbag2_green', 4520, 520, 40, 1.5),
         ('p7_crate_wood_01_short', 4420, 650, 15, 1.4), ('decor_balloon_a_cyan', 4380, 640, 90, 1.3)]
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
    g = SH.P.ibeam((3560.0, 160.0), (4460.0, 160.0), rz, rz + 14.0, flange=12.0, ft=2.5, web=3.0)
    S.add(SH.MAT['steel_d'], g['flange'])
    S.add(SH.MAT['steel_d'], g['web'])
    for x in (3700.0, 3980.0, 4260.0, 4440.0):        # hangers up to the vault
        hg, _u = SH.G.cylinder((x, 160.0, rz + 14.0), (x, 160.0, -66.0), 3.0, segs=8)
        S.add(SH.MAT['steel'], hg)
    tx = 3900.0
    S.add(SH.MAT['yellow'], SH._box(tx - 20.0, 150.0, rz - 26.0, tx + 20.0, 170.0, rz))
    tw, _u = SH.G.cylinder((tx, 140.0, rz - 14.0), (tx, 180.0, rz - 14.0), 11.0, segs=14)
    S.add(SH.MAT['steel'], tw)
    put('equipment_industrial_c12_support_chain', tx, 160.0, rz - 26.0 - 78.0 * 1.2, scale=1.2, keep=False, tag='sump_chain')
    put('p7_crate_wood_01_short', tx, 160.0, rz - 26.0 - 78.0 * 1.2 - 31.0 * 1.0, yaw=25.0, scale=1.0, keep=False, tag='sump_hoist_crate')
    # the party wires: two taut cables across the pool between drop posts on the catwalks (the bulbs sag from them)
    for wx_, y0_, y1_ in ((3860.0, -290.0, 710.0), (4480.0, -290.0, 710.0)):
        wire, _u = SH.G.cylinder((wx_, y0_, -104.0), (wx_, y1_, -104.0), 0.7, segs=6)
        S.add(SH.MAT['black'], wire)
        for py in (y0_ - 6.0, y1_ + 6.0):
            post, _u = SH.G.cylinder((wx_, py, CAT), (wx_, py, -100.0), 3.0, segs=8)
            S.add(SH.MAT['steel_d'], post)

    # ------------------------------------------------------------------ east wall: the manifold, the gauge boards and the control cabinet
    ex = IX1 - 6.0
    put('electrical_control_panel_02', ex - 12.0, 255.0, CAT, yaw=180.0, scale=1.25, clip=True, tag='sump_ctl_a')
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
        put('machinery_wall_mounted_gauge_01', bx - 7.0, by - 40.0 + 20.0 * k, CAT + 84.0, yaw=180.0, scale=3.0, keep=False, tag='sump_gauge_%d' % k)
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

    # ------------------------------------------------------------------ the Painter's way in: bent grille already built in sump_hall.props; here the party that came before him
    put('toy_gift_wrap_02', 4040.0, IY0 + 40.0, CAT, scale=1.6, tag='sump_gift_a', keep=False)
    put('decor_balloon_single_red', 3990.0, IY0 + 36.0, CAT, scale=1.4, tag='sump_bal_a', keep=False)

    # ------------------------------------------------------------------ light: pools of it on the water. A sagging string of party bulbs across the pool and work lamps at the stations
    for k, y in enumerate((-190.0, 10.0, 210.0, 410.0, 610.0)):
        B.fixture(m, 'string_bulbs', (3860.0, y, -104.0), 90.0, kelvin=2400, intensity=0.1, radius=1.2, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_party_a_%d' % k)
    for k, y in enumerate((-190.0, 10.0, 210.0, 410.0, 610.0)):
        B.fixture(m, 'string_bulbs', (4480.0, y, -104.0), 90.0, kelvin=2400, intensity=0.1, radius=1.2, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_party_b_%d' % k)
    B.fixture(m, 'lantern', (wx + 4.0, -330.0, CAT + 44.0 * 1.3), 0.0, group='flicker', bake='baked', zone='sump', layer='sump_lights', id='sump_lantern_bench')
    B.fixture(m, 'desk_lamp', (3960.0, ny + 6.0, CAT + 36.0 * 1.3), 0.0, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_lamp_table', intensity=0.4)
    B.fixture(m, 'hanging_lantern', (tx, 175.0, rz - 26.0), 0.0, group='power', bake='baked', zone='sump', layer='sump_lights', id='sump_lamp_hoist', intensity=0.2)
    SH.REPORT['furnish'] = {'placed': F.placed, 'skipped': F.skipped, 'unknown': sorted(set(F.unknown)), 'by_model': F.n}
    return F
