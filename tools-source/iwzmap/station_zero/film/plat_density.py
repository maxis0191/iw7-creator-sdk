r"""plat_density: Platform A's story clusters (worker DENSITY, 1 Dec 2026).

    called by plat_dress.build (before the contact shadows):  plat_density.build(m, D)      D = the plat_dress module (its place(), keep(), free(), inside_deck(), FZ, nid)
    tunnel_props(m, ...)                                                                       the east tunnel's helpers, used by plat_tunnel.dressing

Why: blind review 23 measured the platform at 0.9 props per 10k square units (stock 3.06, the Fare Hall annex 3.96): "large empty dark floor", "props dropped evenly, no believable
reason". The bible's budgets are 620 props for zone 8 and 700 for zone 9. This module adds about 700 stock props in CLUSTERS with a reason (the gala stopped at 23:47 on
New Year's Eve 1984 and the crowd fled): luggage, coats and a dropped glass at each car door bay, toppled queue-pole lines, spilled champagne, drifts of papers and leaves at
the north wall's foot, bins overflowing, bags and cups at column feet and bench feet, scuffs and a dropped shoe at the edge, balloons, gifts and party hats, debris in the pit
and under the opened ceiling hatch. Stock models first; small litter has no collision, what stands (bins, crates) carries a clip box. Every cluster keeps the walk paths:
the car door bays (x c-158..c-70, y 1554..1600), the cess, the steps, the arch, the perk and wall buy fronts (plat_dress.keepouts) stay clear.
Seeded: the same document every build.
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
import hall_body as HB  # noqa: E402
import fare_hall as F  # noqa: E402

REPORT = {}
PARTS_JSON = os.path.join(HERE, 'plat_density_parts.json')
for _k, _v in json.load(open(PARTS_JSON, encoding='utf-8')).items():
    F.PARTS.setdefault(_k, _v)

FZ = -319.6
PIT_Z = -383.6
CARS = (465.5, 999.5, 1533.5, 2067.5)
BAYS = [(c - 158.0, c - 70.0) for c in CARS]                       # car-local x of each door bay -> world x (cars 1-4, yaw 0)

# ------------------------------------------------------------------------------------------------ pools (stock models with a dump: cp_zmb / cp_disco / cp_rave / cp_town)
LUG = ['misc_luxury_bag_01', 'misc_luxury_bag_02', 'misc_luxury_bag_03', 'misc_luxury_bag_01_blue', 'misc_duffelbag_01', 'misc_duffelbag_02', 'misc_duffelbag_03', 'cp_disco_equipment_duffle_bag_01']
COAT = ['clothing_jumpsuit_ground_tangled_dirty', 'p7_debris_clothing_pants_01', 'p7_debris_clothing_pants_02', 'p7_clothes_womens_crumpled_01_shirt', 'p7_clothes_womens_crumpled_01_blouse',
        'p7_clothes_womens_crumpled_01_skirt', 'p7_debris_clothing_tshirts_01', 'p7_debris_clothing_tshirts_02', 'p7_debris_clothing_tshirts_01_dirty']
GLASS = ['p7_glassware_wine_01', 'kitchen_glass01_wine', 'p7_cup_glass_tumbler', 'p7_cup_glass']
BOTTLE = ['misc_bottle_wine_01', 'p7_bottle_glass_wine_01', 'p7_bottle_glass_wine_open_01', 'rp_trash_bottle_wine_01']
SHARD = ['p7_bottle_glass_wine_broken_01', 'p7_bottle_glass_wine_broken_02', 'p7_bottle_glass_wine_broken_03', 'bottle_glass_wine_broken_01', 'bottle_glass_wine_broken_02']
CUP = ['cup_paper_open_iw6', 'ma_cup_stack', 'p7_cup_coffee_mug', 'food_trash_cup_tall2', 'food_trash_cup_short3', 'food_trash_cup_short1', 'food_trash_can_soda_01', 'food_trash_can_soda_02']
SMOKE = ['food_trash_cigarettes']
SNACK = ['food_trash_bag_chips_01', 'food_trash_bag_candy_01', 'food_trash_bag_candy_02', 'food_trash_bag_paper_01', 'food_trash_burger_box_01_open', 'food_trash_container_02_open']
PAPER = ['newspaper_single_fn_01', 'newspaper_single_fn_01', 'com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'com_debris_paper_single_brn_iw6_03', 'office_paper_piece01_iw6',
         'afr_paper_memo_static', 'zombies_clipboard_wpaper', 'vfx_debris_paper_torn_a_01', 'vfx_debris_paper_torn_a_03', 'vfx_debris_paper_torn_a_07']
NEWS = ['newspaper_stack_fn_01', 'magazines_01_newspaper_stack', 'office_paper_stack01_iw6', 'com_magazine_english_single_03_dyn', 'com_magazine_english_single_01_dyn']
LEAF = ['vfx_foli_leaf_01', 'vfx_foli_leaf_02', 'vfx_foli_leaf_03', 'vfx_foli_leaf_04', 'vfx_foli_leaf_05', 'vfx_foli_leaf_06', 'vfx_foli_leaf_07', 'vfx_foli_leaf_08',
        'p7_foliage_fallen_birch_leafs_01_green', 'p7_foliage_fallen_birch_leafs_02_green']
BALL = ['decor_balloon_a_red', 'decor_balloon_a_blue', 'decor_balloon_a_cyan', 'decor_balloon_a_pink', 'decor_balloon_a_green', 'decor_balloon_a_orange', 'decor_balloon_a_purple', 'decor_balloon_a_yellow']
GIFT = ['toy_gift_wrap_01', 'toy_gift_wrap_02']
BAG = ['com_trashbag2_black', 'com_trashbag2_green', 'trash_bag_small_empty']
BOX = ['p7_box_cardboard_a_closed', 'p7_box_cardboard_b_closed', 'p7_box_cardboard_c_closed', 'p7_box_cardboard_d_closed', 'p7_box_cardboard_c_open01', 'p7_box_cardboard_a_open01']
CRATE = ['crate_wood_iw6', 'crate_wood_closed_iw6', 'milk_crate_red_iw6', 'ch_crate24x36', 'p7_crate_wood_01_short']
RUBBLE = ['debris_concrete_rubble_sm_11', 'com_asphalt_rubble_debris_01', 'rubble_chunk_asphalt_07_ph', 'rubble_chunk_asphalt_08_ph', 'p7_brick_broken_worn_dirty_pile_01', 'prop_brick_mid_pile']
BEAM = ['building_support_wood_beam', 'building_recovery_wood_beam_02', 'cp_town_wood_plank_old_96_splintered', 'p7_zm_der_plank_wood_2x12x96']
SHOE = ['p7_54i_gear_shoes']
EDGE = SHOE + SMOKE + CUP + GLASS + PAPER + LEAF
RADIO = ['lag_portable_radio', 'com_transistor_radio', 'flashlight_off']

# ------------------------------------------------------------------------------------------------ state
D = None
m_ = None
rng = random.Random(1231)
PLACED = []                  # (x, y, r) of what stands (flat litter is not listed)
COUNT = {}


def _bounds(model, scale=1.0):
    p = F.PARTS[model]
    return [v * scale for v in p['mins']], [v * scale for v in p['maxs']]


def _radius(model, scale=1.0):
    mn, mx = _bounds(model, scale)
    return 0.4 * max(mx[0] - mn[0], mx[1] - mn[1])


def _flat(model, scale=1.0):
    mn, mx = _bounds(model, scale)
    return (mx[2] - mn[2]) < 3.0


def crowded(x, y, r):
    return any((x - a) ** 2 + (y - b) ** 2 < (r + c) ** 2 for a, b, c in PLACED)


def count(tag, n=1):
    COUNT[tag] = COUNT.get(tag, 0) + n


def put(model, x, y, yaw=None, z=None, scale=1.0, angles=None, clip=None, tag='dn', floor=FZ):
    """a stock model with the middle of its footprint on (x, y), lowest point on the floor"""
    mn, _mx = _bounds(model, scale)
    if z is None:
        z = floor - (mn[2] if mn[2] < -0.3 else 0.0)
    if yaw is None:
        yaw = rng.uniform(0.0, 360.0)
    count(tag)
    return D.place(model, x, y, yaw=yaw, z=z, scale=scale, clip=clip, tag=tag, layer='plat_dress', angles=angles)


def lie(model, x, y, yaw=None, tag='dn', floor=FZ):
    """a small round piece (bottle, glass) lying on its side: roll 90, the body along local y"""
    mn, mx = _bounds(model)
    rad = max(0.8, 0.5 * min(mx[0] - mn[0], mx[1] - mn[1]))
    count(tag)
    return B.prop(m_, model, (round(x, 2), round(y, 2), round(floor + rad + 0.1, 2)), angles=[0.0, rng.uniform(0.0, 360.0) if yaw is None else yaw, 90.0], layer='plat_dress',
                  id=D.nid('pd_' + tag))


def deck_ok(r=0.0):
    return lambda x, y: D.inside_deck(x, y, r)


def cluster(cx, cy, spec, spread=30.0, rot=0.0, stretch=1.0, ok=None, tag='dn', rfree=3.0, ring=None, floor=FZ):
    """items scattered round (cx, cy): spec = [(model or pool, n, {scale: (a, b), mode: 'lie'|'flat', clip: True, z: dz}), ...]. gauss spread, stretched along `rot`
    (degrees); ring = (r0, r1) puts them on a ring instead (column feet). Refused: off the deck, in a keep-out, on a standing piece. -> pieces placed"""
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    placed = 0
    for item in spec:
        pool, n = item[0], item[1]
        kw = item[2] if len(item) > 2 else {}
        for _ in range(n):
            model = pool if isinstance(pool, str) else rng.choice(pool)
            sc = rng.uniform(*kw.get('scale', (1.0, 1.0)))
            r = _radius(model, sc)
            flat = _flat(model, sc) or kw.get('mode') == 'lie'
            for _t in range(18):
                if ring:
                    a, rr = rng.uniform(0.0, 2.0 * math.pi), rng.uniform(*ring)
                    x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
                else:
                    lx, ly = rng.gauss(0.0, spread * stretch), rng.gauss(0.0, spread)
                    x, y = cx + lx * ca - ly * sa, cy + lx * sa + ly * ca
                if ok is not None:
                    if not ok(x, y):
                        continue
                elif not D.inside_deck(x, y, r * 0.5):
                    continue
                if not D.free(x, y, rfree):
                    continue
                if not flat and crowded(x, y, r):
                    continue
                if kw.get('mode') == 'lie':
                    lie(model, x, y, tag=tag, floor=floor)
                else:
                    put(model, x, y, scale=sc, clip=kw.get('clip'), z=None if 'z' not in kw else floor + kw['z'], tag=tag, floor=floor)
                if not flat:
                    PLACED.append((x, y, r))
                placed += 1
                break
    return placed


def spill(x, y, size, mat='w/dirt_water_stain_01'):
    """a dark stain under a spill, kept on the deck's face"""
    if D.inside_deck(x, y, size * 0.5):
        B.decal(m_, material=mat, at=(x, y, FZ), normal=(0, 0, 1), size=(size, size * rng.uniform(0.65, 1.0)), rot=rng.uniform(0.0, 360.0), layer='plat_dress', id=D.nid('pd_dec_spill'))


def pole_line(x0, y0, x1, y1, n, tag='poles'):
    """a toppled queue-pole line: poles lying one by one along the line (jitter), ropes between, one pole still up"""
    placed = 0
    for k in range(n):
        t = k / float(max(1, n - 1))
        x, y = x0 + (x1 - x0) * t + rng.uniform(-14, 14), y0 + (y1 - y0) * t + rng.uniform(-9, 9)
        if not D.inside_deck(x, y, 8.0) or not D.free(x, y, 6.0):
            continue
        if k == n // 2:
            B.prop(m_, 'queue_pole_iw6', (round(x, 2), round(y, 2), FZ), clip=[-6.6, -6.6, 0.0, 6.6, 6.6, 34.0], layer='plat_dress', id=D.nid('pd_pole_up'))
            PLACED.append((x, y, 8.0))
        else:
            B.prop(m_, 'queue_pole_iw6', (round(x, 2), round(y, 2), FZ + 6.6), angles=[90.0, rng.uniform(0, 360), 0.0], layer='plat_dress', id=D.nid('pd_pole_down'))
        placed += 1
        if k % 2 == 0 and k < n - 1:
            B.prop(m_, 'queue_pole_rope_b_iw6', (round(x + rng.uniform(8, 20), 2), round(y + rng.uniform(-6, 6), 2), FZ + 0.6), angles=[0.0, rng.uniform(0, 360), 90.0], layer='plat_dress',
                   id=D.nid('pd_rope_down'))
            placed += 1
    count(tag, placed)
    return placed


def bin_overflow(x, y, yaw=0.0):
    """a stock bin at the wall with a bundle of trash on top and a spill round it"""
    b = 'lrg_plastic_trashcan'
    if not D.free(x, y, 18.0):
        return 0
    D.place(b, x, y, yaw=yaw, z=FZ, clip=True, tag='bin', layer='plat_places')
    mn, mx = _bounds(b)
    PLACED.append((x, y, 22.0))
    D.place('trash_can_garbagebin_trashbundle_static_no_logo', x, y, yaw=rng.uniform(0, 360), z=FZ + mx[2] - 6.0, tag='bin_top', layer='plat_dress')
    count('bin', 2)
    return 2 + cluster(x, y - 24.0, [(PAPER, 3), (CUP, 2), (SNACK, 2), (BAG, 1)], spread=16.0, tag='binspill', ok=lambda a, b_: D.inside_deck(a, b_, 4.0))


# ------------------------------------------------------------------------------------------------ authored: streamers and party hats on the floor
RIB_MATS = ['w/metal_painted_red_01', 'w/metal_painted_yellow_01', 'w/metal_painted_dark_blue', 'w/dt_tile_ceramic_white']


def streamers(S, cx, cy, n=4, length=150.0):
    """curling ribbons lying flat on the floor: strips 2.2 wide along a wandering path, one colour each"""
    made = 0
    for k in range(n):
        a0 = rng.uniform(0.0, 2.0 * math.pi)
        x, y = cx + rng.uniform(-30, 30), cy + rng.uniform(-30, 30)
        pts = [(x, y)]
        step = length / 14.0
        ang = a0
        for _ in range(14):
            ang += rng.uniform(-0.55, 0.55)
            x, y = x + step * math.cos(ang), y + step * math.sin(ang)
            pts.append((x, y))
        if not all(D.inside_deck(px, py, 3.0) and D.free(px, py, 0.0) for px, py in pts):
            continue
        mat = RIB_MATS[k % 4]
        for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            px, py = -(by - ay) / L * 2.2, (bx - ax) / L * 2.2
            z = FZ + 0.32
            S.add(mat, P.quad((ax, ay, z), (bx, by, z), (bx + px, by + py, z), (ax + px, ay + py, z)))
            S.add(mat, P.quad((ax + px, ay + py, z), (bx + px, by + py, z), (bx, by, z), (ax, ay, z)))
        made += 1
    return made


def hat(S, x, y, mat):
    """a paper cone party hat, standing or on its side"""
    r, h = 3.2, 8.5
    tilt = rng.choice((0.0, 0.0, 80.0))
    yaw = math.radians(rng.uniform(0, 360))
    ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def tr(px, py, pz):
        y1, z1 = py * ct - pz * st, py * st + pz * ct
        return (px * math.cos(yaw) - y1 * math.sin(yaw), px * math.sin(yaw) + y1 * math.cos(yaw), z1)
    ring = [tr(r * math.cos(2 * math.pi * i / 8), r * math.sin(2 * math.pi * i / 8), 0.0) for i in range(8)]
    apex = tr(0.0, 0.0, h)
    zmin = min(p[2] for p in ring + [apex])
    cen = (0.0, 0.0, h / 3.0)
    tris = []
    for i in range(8):
        tris.append([ring[i], ring[(i + 1) % 8], apex])
        tris.append([ring[i], ring[(i + 1) % 8], tr(0.0, 0.0, 0.0)])
    c = tr(*cen)
    tris = P._outward([[(p[0] + x, p[1] + y, p[2] - zmin + FZ + 0.1) for p in t] for t in tris], (c[0] + x, c[1] + y, c[2] - zmin + FZ + 0.1))
    S.add(mat, tris)


# ------------------------------------------------------------------------------------------------ the clusters
def door_bays():
    """at each car door bay of cars 1-4: luggage, coats and a dropped glass to the SIDES of the bay and a few small things in front (the bay itself, y 1554..1600, stays clear)"""
    n = 0
    for (b0, b1) in BAYS:
        for side, bx in ((-1, b0 - 46.0), (1, b1 + 46.0)):
            n += cluster(bx, 1655.0, [(LUG, 2), (COAT, 2, {'scale': (0.6, 0.8)}), (GLASS, 1), (BOTTLE, 1, {'mode': 'lie'}), (SHARD, 1), (PAPER, 3), (CUP, 1), (SMOKE, 2), (SHOE, 1)],
                         spread=22.0, stretch=1.5, tag='bay')
        n += cluster((b0 + b1) / 2.0, 1648.0, [(PAPER, 2), (SMOKE, 1), (SHOE, 1), (CUP, 1), (LEAF, 2)], spread=22.0, stretch=1.6, tag='bayfront')
    D.REPORT['dn_bays'] = n
    return n


def queue_lines():
    n = 0
    for (x0, y0, x1, y1, k) in ((560.0, 1704.0, 840.0, 1738.0, 6), (1680.0, 1700.0, 1900.0, 1745.0, 5), (1030.0, 2180.0, 1260.0, 2140.0, 6), (-1560.0, 1800.0, -1400.0, 1860.0, 5), (-120.0, 2110.0, -40.0, 2210.0, 4)):
        n += pole_line(x0, y0, x1, y1, k)
        n += cluster((x0 + x1) / 2.0, (y0 + y1) / 2.0, [(PAPER, 3), (CUP, 1), (COAT, 1, {'scale': (0.6, 0.8)})], spread=40.0, rot=math.degrees(math.atan2(y1 - y0, x1 - x0)), stretch=1.8, tag='poles_lit')
    return n


def spills():
    """champagne that was not drunk: bottles lying and standing, glasses, shards, cups, a stain"""
    n = 0
    for (x, y) in ((540.0, 2232.0), (905.0, 2095.0), (1180.0, 1790.0), (1465.0, 2215.0), (1720.0, 1810.0), (1960.0, 2150.0), (2230.0, 1760.0), (640.0, 2310.0), (1330.0, 1950.0), (-1380.0, 2120.0),
                   (-860.0, 1840.0), (-1800.0, 2260.0), (-2150.0, 2020.0)):
        spill(x, y, rng.uniform(40, 70), 'w/dirt_water_stain_01')
        n += cluster(x, y, [(BOTTLE, 2, {'mode': 'lie'}), (BOTTLE, 1), (GLASS, 3), (GLASS, 2, {'mode': 'lie'}), (SHARD, 3), (CUP, 1), (PAPER, 2), (SMOKE, 1)], spread=18.0, tag='spill')
    return n


def column_feet():
    """at the feet of the six columns: bags, cups, ends, a bottle, a shoe, papers on a ring 30..54 round the column"""
    n = 0
    for x in (-1920.0, -1280.0, -768.0, 256.0, 1024.0, 1792.0):
        n += cluster(x, 2000.0, [(LUG, 1), (CUP, 2), (SMOKE, 2), (BOTTLE, 1, {'mode': 'lie'}), (SHOE, 1), (PAPER, 3), (LEAF, 2), (SNACK, 1)], ring=(30.0, 56.0), tag='colfoot')
    return n


def bench_feet():
    n = 0
    for bx in (-2048.0, -1024.0, 64.0, 1300.0):
        n += cluster(bx, 2312.0, [(LUG, 1), (CUP, 2), (SMOKE, 2), (SNACK, 2), (BOTTLE, 1, {'mode': 'lie'}), (PAPER, 2), (GLASS, 1)], spread=34.0, stretch=2.4, tag='benchfoot',
                     ok=lambda x, y: D.inside_deck(x, y, 4.0) and y < 2326.0)
    for (x, y) in ((-1100.0, 1930.0), (-1100.0, 2070.0), (640.0, 1930.0), (640.0, 2070.0)):             # the column-line benches
        n += cluster(x, y, [(LUG, 1), (CUP, 1), (SMOKE, 2), (COAT, 1, {'scale': (0.6, 0.8)}), (PAPER, 2), (SHOE, 1)], spread=30.0, stretch=2.0, tag='benchfoot2')
    return n


def north_wall():
    """drifts of leaves and papers at the north wall's foot, a spilled bin here and there"""
    n = 0
    okn = lambda x, y: D.inside_deck(x, y, 4.0) and y > 2336.0
    for x in (420.0, 760.0, 1160.0, 1700.0, 1960.0, 2200.0, 2370.0, -1620.0, -1000.0, -280.0, -2330.0, -1480.0):
        n += cluster(x, 2378.0, [(LEAF, 5), (PAPER, 3), (NEWS, 1), (CUP, 2), (SNACK, 1), (BAG, 1), (SMOKE, 1), (GLASS, 1)], spread=26.0, stretch=2.8, ok=okn, tag='northdrift')
    for x in (560.0, 1010.0, 1420.0, 1840.0, 2290.0, -1560.0, -830.0, -2000.0):
        n += bin_overflow(x, 2372.0)
    return n


def edge():
    """the platform edge: a dropped shoe, scuffs, a cup, a hat, a glass, cigarette ends where the crowd pushed to the train"""
    n = 0
    xs = [-2330.0 + 175.0 * k for k in range(28)]
    for x in xs:
        if rng.random() < 0.7:
            n += cluster(x + rng.uniform(-40, 40), 1618.0, [(EDGE, 1 + int(rng.random() < 0.5)), (SMOKE, 1)], spread=18.0, stretch=1.8, tag='edge')
        if D.inside_deck(x, 1616.0, 22.0):
            B.decal(m_, material='w/sov_scuff_marks_01', at=(x + rng.uniform(-30, 30), 1616.0 + rng.uniform(-3, 8), FZ), normal=(0, 0, 1), size=(rng.uniform(36, 70), rng.uniform(14, 26)),
                    rot=rng.uniform(-12, 12), layer='plat_dress', id=D.nid('pd_dec_scuff'))
    return n


def party():
    """what the party left on the floor: balloons, gifts, a bouquet, glasses, hats and ribbons"""
    n = 0
    S = P.Soup()
    for (x, y) in ((470.0, 2090.0), (860.0, 1900.0), (1260.0, 2290.0), (1580.0, 1880.0), (2050.0, 1950.0), (2310.0, 2200.0), (-1250.0, 1700.0), (-1620.0, 1700.0), (-700.0, 2250.0), (-1780.0, 2070.0)):
        n += cluster(x, y, [(BALL, 3, {'scale': (0.9, 1.1)}), (GIFT, 1), (GLASS, 2), (SHARD, 1), (PAPER, 2), (CUP, 1)], spread=26.0, tag='party')
        streamers(S, x, y, n=3, length=140.0)
        for k in range(4):
            hx, hy = x + rng.gauss(0, 30), y + rng.gauss(0, 30)
            if D.inside_deck(hx, hy, 6.0) and D.free(hx, hy, 2.0):
                hat(S, hx, hy, RIB_MATS[k % 4])
    n += cluster(1500.0, 2250.0, [('iw7_foliage_flower_bouquet_jar_01', 1), (GIFT, 2)], spread=20.0, tag='party')
    HB.put_soup(m_, S, 'plat_party_floor', 'plat_dress')
    return n


def coats():
    """coats and bags that fell where people ran"""
    n = 0
    for (x, y) in ((760.0, 1980.0), (1450.0, 1760.0), (1850.0, 1700.0), (2150.0, 2090.0), (610.0, 1800.0), (-1500.0, 1700.0), (-380.0, 2000.0), (-2020.0, 2160.0), (-1270.0, 2200.0)):
        n += cluster(x, y, [(COAT, 3, {'scale': (0.6, 0.85)}), (LUG, 2), (SHOE, 1), (PAPER, 2), (GLASS, 1), (SMOKE, 1)], spread=24.0, tag='coats')
    return n


def under_duct_and_smg():
    """under the opened ceiling hatch (plat_items.ceiling_spawner at (1920, 2270)): plaster and dust that came down; at the SMG's chalk mark: papers, a dropped glass"""
    n = cluster(1920.0, 2262.0, [(RUBBLE, 4), ('com_debris_paper_iw6_01', 1), (PAPER, 3), (LEAF, 3)], spread=34.0, tag='duct')
    n += cluster(1700.0, 2300.0, [(PAPER, 2), (CUP, 1), (GLASS, 1), (SMOKE, 1)], spread=24.0, tag='smg_front', ok=lambda x, y: D.inside_deck(x, y, 3.0) and not (2000.0 < x < 2120.0 and y > 2300.0))
    n += cluster(2200.0, 2330.0, [(PAPER, 2), (SMOKE, 1), (LUG, 1), (CUP, 1)], spread=24.0, tag='smg_side', ok=lambda x, y: D.inside_deck(x, y, 3.0) and not (2000.0 < x < 2120.0 and y > 2300.0))
    return n


def west_gaps():
    n = 0
    for (x, y) in ((-2270.0, 1880.0), (-2230.0, 2230.0), (-1700.0, 1960.0), (-1560.0, 2300.0), (-1170.0, 2210.0), (-980.0, 1760.0), (-560.0, 1680.0), (-250.0, 1740.0), (-1880.0, 2330.0),
                   (-720.0, 2320.0)):
        n += cluster(x, y, [(LUG, 1), (COAT, 2, {'scale': (0.6, 0.8)}), (BOTTLE, 1, {'mode': 'lie'}), (GLASS, 2), (SHARD, 1), (PAPER, 3), (CUP, 2), (SMOKE, 1), (LEAF, 1), (BALL, 1)], spread=26.0, tag='west')
    return n


def pit():
    """the track pit: the wall foot and the strip beside the track bed (x -2300..2380, y 1204..1420): spilt ballast, sleeper ends, a tossed bottle, papers, a bag; clear of the ballast
    spawners' squares (plat_dress.keep) and under the mural only below 40"""
    ok = lambda x, y: -2300.0 < x < 2380.0 and 1206.0 < y < 1418.0
    n = 0
    for x in range(-2200, 2400, 190):
        x += rng.uniform(-40, 40)
        y = rng.choice((1226.0, 1252.0, 1290.0, 1350.0, 1398.0))
        n += cluster(x, y, [(RUBBLE, 2), (BEAM, 1), (BOTTLE, 1, {'mode': 'lie'}), (PAPER, 2), (CUP, 1), (LUG, 1 if rng.random() < 0.3 else 0), (SMOKE, 1), (SHARD, 1)], spread=22.0, stretch=1.8,
                     ok=ok, tag='pit', floor=PIT_Z)
    return n


# ------------------------------------------------------------------------------------------------ build
def build(m, D_):
    global D, m_
    D, m_ = D_, m
    # what stands already (props of the layers built before) must not be built over
    for o in m.objects():
        if o.get('kind') != 'prop' or o.get('model') not in F.PARTS:
            continue
        ox, oy, oz = o['origin']
        if -2600.0 <= ox <= 2600.0 and 1200.0 <= oy <= 2400.0 and not _flat(o['model'], o.get('scale') or 1.0):
            mn, mx = _bounds(o['model'], o.get('scale') or 1.0)
            PLACED.append((ox + (mn[0] + mx[0]) / 2.0, oy + (mn[1] + mx[1]) / 2.0, _radius(o['model'], o.get('scale') or 1.0)))
    for (b0, b1) in BAYS:                                                           # a door bay's walk-in lane stays free of anything that stands
        D.keep(b0 - 4.0, 1554.0, b1 + 4.0, 1604.0)
    steps = [door_bays, queue_lines, spills, column_feet, bench_feet, north_wall, edge, party, coats, under_duct_and_smg, west_gaps, pit]
    rows = {}
    for fn in steps:
        rows[fn.__name__] = fn()
    REPORT['clusters'] = rows
    REPORT['props_by_tag'] = dict(sorted(COUNT.items()))
    REPORT['props_total'] = sum(COUNT.values())
    return REPORT
