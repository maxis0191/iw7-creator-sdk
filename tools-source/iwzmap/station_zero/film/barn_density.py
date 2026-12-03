r"""barn_density: the working depot's things (worker S-B, round 2): crates and pallets stacked along the walls, drums, tool benches with tools, parts racks, cable drums and hose, gas bottles,
carts, a wheelbarrow, ladders, rags, paper, cups, bolts: stock models of the five dumps (PARTS), placed by seeded scatter with the doors' mouths, the pits and their stairs, the spare car, the
lathe, the spawners, the wheel, Quickies' and the Capsule Post hatch's places kept clear.

    barn_density.apply(m, BH)      BH = barn_hall (its place(), PARTS, constants)
Mid and large props carry a clip box and stand within 200 of a wall or in a work island; small litter has none.
"""
import random

from studio import build as B

POOLS = {
    'crate': ['ch_crate24x36', 'ch_crate32x48', 'crate_wood_closed_iw6', 'crate_wood_iw6', 'p7_crate_wood_01_short', 'p7_crate_wood_01_tall', 'milk_crate_red_iw6', 'com_pallet', 'com_pallet_2',
              'p7_box_cardboard_a_closed', 'p7_box_cardboard_b_closed', 'p7_box_cardboard_c_closed', 'p7_box_cardboard_d_closed', 'com_cardboardbox02', 'greece_plasticcrate_01'],
    'barrel': ['com_barrel_black', 'com_barrel_black_dirt_havok', 'com_barrel_green_dirt', 'com_barrel_tan_rust', 'com_barrel_fire', 'p7_barrel_keg_beer_metal', 'p7_barrel_vintage_wood', 'wine_barrel_fn_01'],
    'gas': ['tank_nitrogen_01_white', 'propane_tank_rusty_iw6', 'container_plastic_holding_tank_01', 'com_trashbin_sml', 'fac_trash_bin', 'lrg_plastic_trashcan'],
    'cable': ['cable_spool_pmars_01', 'wire_spool_02', 'cable_carriage_01'],
    'cart': ['zmb_mining_cart', 'crr_industrial_cart_sm', 'equipment_moving_dolly_01', 'com_wheelbarrow', 'com_stepladder_large', 'clt_ladder_construction_01'],
    'tool': ['equipment_industrial_toolbox_01', 'toolbox_small01_iw6', 'dns_toolbox_small_iw6', 'veh_parts_large_toolbox', 'equipment_aid_tool_bag_01', 'zmb_tool_hammer_01', 'zmb_tool_pliers_01',
             'equipment_industrial_power_drill_01_zerog', 'p7_machine_welding_small', 'ma_cup_stack', 'p7_tools_jar_glass_bolts', 'p7_tools_jar_glass_nails_screws'],
    'litter': ['com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'office_paper_piece01_iw6', 'vfx_debris_paper_torn_a_01', 'vfx_debris_paper_torn_a_03', 'newspaper_single_fn_01', 'com_magazine_english_single_01_dyn',
               'food_trash_can_soda_01', 'food_trash_cup_short1', 'food_trash_bag_chips_01', 'com_duct_tape_1', 'cup_paper_open_iw6', 'misc_ashtray', 'com_clipboard', 'p7_cup_coffee_mug',
               'debris_concrete_rubble_sm_11', 'com_asphalt_rubble_debris_01', 'cp_disco_trash_pile_01', 'com_trashbag2_black', 'rope_pile_iw6'],
}


def apply(m, BH):
    FZ, PIT = BH.FZ, BH.PIT
    rng = random.Random(1893)
    P = BH.PARTS
    pools = {k: [x for x in v if x in P] for k, v in POOLS.items()}
    # rectangles kept clear: x0 y0 x1 y1
    clear = [(p[0] - 30.0, p[1] - 30.0, p[2] + 30.0, p[3] + 30.0) for p in PIT.values()]
    clear += [(BH.IX0, 1210.0, 3790.0, 1590.0),                              # D13's mouth and the road in
              (BH.D15_CAT[0] - 20.0, BH.IY0, BH.D15_GRATE[1] + 20.0, BH.IY0 + 110.0),   # D15's mouths
              (BH.D14['x'][0] - 40.0, BH.IY1 - 120.0, BH.D14['x'][1] + 40.0, BH.IY1),   # D14
              (3930.0, 2040.0, 4080.0, BH.IY1),                              # Quickies' place
              (BH.IX0, 1800.0, 3720.0, 2000.0),                              # the Capsule Post hatch BARN's first reserve (P3 placed it at y 1700)
              (BH.IX0, 1600.0, 3680.0, 1800.0),                              # the Capsule Post hatch BARN (P3): west wall, x 3516, plate y 1664..1768, front 160 deep
              (5130.0, 1480.0, BH.IX1, 1640.0),                              # the wheel
              (4960.0, 1950.0, BH.IX1, BH.IY1), (5070.0, BH.IY0, BH.IX1, 1010.0),   # office, paint store
              (3540.0, 1870.0, 3920.0, 1970.0),                              # the lathe
              (BH.CAR['x'][0] - 40.0, BH.CAR['y'][0] - 40.0, BH.CAR['x'][1] + 40.0, BH.CAR['y'][1] + 40.0),
              (4720.0, 1360.0, 4880.0, 1520.0),
              (BH.IX0, 1300.0, 5000.0, 1500.0),                              # the road, D13 to the buffer stop
              (5100.0, 1000.0, 5280.0, 1110.0), (4990.0, 1890.0, 5170.0, 1995.0),      # the paint store's and the office's doors
              (BH.IX0, 1600.0, BH.IX1, 1860.0)]                              # the north half's crossing: the lane between the road and the wheel bay                              # under the crane's hook
    spawn_pts = [(4160.0, 840.0), (3800.0, 864.0), (5190.0, 905.0), (5200.0, 1130.0), (5240.0, 2060.0), (5000.0, 1600.0), (4560.0, 1500.0), (5236.0, 1620.0), (4880.0, 2136.0), (4540.0, 1400.0), (4956.0, 1300.0), (3950.0, 1550.0), (4250.0, 1650.0)]
    # fixed things standing already: columns, racks, benches (their boxes)
    for x in BH.COLS_X:
        for y in BH.COLS_Y:
            clear.append((x - 36.0, y - 36.0, x + 36.0, y + 36.0))
    clear += [(4780.0, 1960.0, 4990.0, BH.IY1),                                   # the north vent's pocket and its way out (a crate wall closed it)
              (3810.0, 850.0, 3944.0, 1006.0), (4696.0, 850.0, 4840.0, 1006.0), (4130.0, 1990.0, 4290.0, 2104.0),
              (3920.0, 840.0, 4720.0, 1016.0), (3920.0, 1832.0, 4720.0, 2008.0), (4070.0, 800.0, 4250.0, 860.0),      # the pits and the drain: nothing stands over them
                     # the pits' stair exits (props on them stopped the climb)
              (3810.0, 1842.0, 3944.0, 1998.0), (4696.0, 1842.0, 4840.0, 1998.0)]
    clear += [(4250.0, BH.IY1 - 80.0, 4880.0, BH.IY1), (4760.0, BH.IY0, 5080.0, BH.IY0 + 70.0), (5070.0, 1060.0, 5190.0, 1250.0)]
    placed = []
    n = [0, 0, 0]

    def free(x, y, r):
        if not (BH.IX0 + r + 6.0 <= x <= BH.IX1 - r - 6.0 and BH.IY0 + r + 6.0 <= y <= BH.IY1 - r - 6.0):
            return False
        if any(a - r < x < c + r and b - r < y < d + r for a, b, c, d in clear):
            return False
        if any((x - sx) ** 2 + (y - sy) ** 2 < (r + 90.0) ** 2 for sx, sy in spawn_pts):
            return False
        return not any((x - a) ** 2 + (y - b) ** 2 < (r + c) ** 2 for a, b, c in placed)

    def put(model, x, y, big, z=FZ, yaw=None):
        p = P[model]
        r = 0.42 * max(p['maxs'][0] - p['mins'][0], p['maxs'][1] - p['mins'][1])
        if r > 70.0 or not free(x, y, r):
            return False
        BH.place(m, model, x, y, z=z, yaw=rng.uniform(0, 360) if yaw is None else yaw, clip=True if (big and p['maxs'][2] - p['mins'][2] > 14.0) else None, id=BH.nid('barn_dn'))
        placed.append((x, y, r))
        if big and p['maxs'][2] - p['mins'][2] > 14.0:       # the prop has a collision box (clip): the navigation makes cells on its top, floating over the floor (NAV_FLOATING). An exclusion
            # volume holds a cell whose z is within 16 of its range (naverode.PAD_Z): from FZ + 17 it holds the cells ON props and never the floor cells (z = FZ). 32 wide margin: a cell is 32,
            # a cell that overlaps the top by a little is cut to a sliver that stays; a box turned 45 degrees reaches 0.71 of its longest side (r is 0.42 of it)
            h = r * 1.7 + 32.0
            B.nav_exclude(m, [x - h, y - h, FZ + 17.0, x + h, y + h, FZ + 140.0], layer='barn_dress', id=BH.nid('barn_dn_nx'))
        n[0 if big else 1] += 1
        return True

    def band(pool, k, big=True):
        for _ in range(k):
            for _t in range(30):
                side = rng.random()
                if side < 0.4:
                    x, y = rng.uniform(BH.IX0 + 40, BH.IX1 - 40), BH.IY0 + rng.uniform(30, 190)
                elif side < 0.8:
                    x, y = rng.uniform(BH.IX0 + 40, BH.IX1 - 40), BH.IY1 - rng.uniform(30, 190)
                elif side < 0.9:
                    x, y = BH.IX1 - rng.uniform(30, 190), rng.uniform(BH.IY0 + 40, BH.IY1 - 40)
                else:
                    x, y = BH.IX0 + rng.uniform(30, 190), rng.uniform(BH.IY0 + 40, BH.IY1 - 40)
                if put(rng.choice(pools[pool]), x, y, big):
                    break

    band('crate', 60)
    band('barrel', 34)
    band('gas', 14)
    band('cable', 10)
    band('cart', 12)
    # work islands round the pits' stairs, the lathe, the crane's foot, the columns: tools, litter, drums
    for (cx, cy, s, k) in ((3910.0, 1050.0, 90.0, 14), (4740.0, 1050.0, 90.0, 14), (3910.0, 1800.0, 90.0, 14), (4740.0, 1800.0, 90.0, 14), (4300.0, 1130.0, 70.0, 8)):
        for _ in range(k):
            for _t in range(14):
                if put(rng.choice(pools['tool'] + pools['crate'][:5] + pools['barrel'][:3]), cx + rng.gauss(0, s), cy + rng.gauss(0, s * 0.8), True):
                    break
    # the small litter: everywhere on the floor, thicker near the pits
    for _ in range(520):
        for _t in range(8):
            x, y = rng.uniform(BH.IX0 + 30, BH.IX1 - 30), rng.uniform(BH.IY0 + 30, BH.IY1 - 30)
            if put(rng.choice(pools['litter']), x, y, False):
                break
    BH.REPORT['density'] = {'large_mid': n[0], 'small': n[1], 'per_10k': round((n[0] + n[1]) / ((BH.IX1 - BH.IX0) * (BH.IY1 - BH.IY0) / 10000.0), 2)}
    return n
