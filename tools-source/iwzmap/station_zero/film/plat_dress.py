r"""plat_dress: Platform A's places, life and wear (worker P2, 30 Nov 2026).

    called by station_doc.build after plat_train.build:  plat_dress.build(m)

Layers: plat_places (the newspaper kiosk, the hanging clock and the zero stud, benches, the north wall's frame, cases and loudspeakers, the well_e gate), plat_dress (litter,
bins, pit debris, floor decals) and plat_gameplay (six spawners with their visible sources: ballast heaps, the tunnel's dark, two wall vents, a ceiling hatch).
Everything is stock models first; the kiosk body, the clock rod, the brass stud, the vents' surrounds and the hatch are authored meshes in stock materials.
Solid things carry a clip box of their visible body (kiosk, vending boxes, benches, bins, the well_e gate); everything else is render only.
The visible deck is P1's overlay at z -319.6 (plat_west.floor): props and decals stand on it, not on the base slab at -320.
Camera convention as plat_west: yaw 0 = +x, 90 = +y, pitch positive looks DOWN, eye = floor + 62.
Model axes (store show): news vending and magazine rack front +x; sign_clock_04 and clk_emergency_light front -y (origin on the back plane); loudspeaker front -x;
zmb_poster_now_playing_07 front +x; yaw rotates local +x towards +y.
"""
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
import fare_hall as F  # noqa: E402

REPORT = {}
ART = r'C:\studio-data\sz\film\station\plat\art_p2'
Z0 = -320.0                        # the base deck
FZ = -319.6                        # the visible deck (P1's overlay): litter, decals and the stud stand on this
PIT = -384.0
CY = 2000.0
NORTH = 2399.5
# models of the doc that PARTS does not know (bounds from `store facts model`)
F.PARTS.setdefault('misc_magazine_rack_01', {'mins': [-0.661, -7.267, 0.0], 'maxs': [3.034, 7.267, 34.914]})
F.PARTS.setdefault('p7_foliage_flower_bouquet_glass_dead', {'mins': [-3.409, -2.43, 0.0], 'maxs': [2.607, 4.833, 28.557]})
F.PARTS.setdefault('cp_disco_street_trashcan_01', {'mins': [-12.211, -12.197, 0.023], 'maxs': [12.187, 12.193, 30.179]})
F.PARTS.setdefault('com_magazine_english_single_03_dyn', {'mins': [0.007, 0.009, 0.024], 'maxs': [8.997, 11.993, 0.892]})
_N = {}
KEEP = []                          # rectangles litter and decals must not cover: (x0, y0, x1, y1)
MAT = {'black': 'w/metal_painted_01_black', 'dark': 'w/fac_tile_black_01', 'green': 'w/wood_worn_painted_01_olive', 'alu': 'w/metal_aluminum_brushed_clearcoat',
       'shutter': 'w/cp_disco_metal_door_rollup_01', 'steel': 'w/metal_painted_grey_03', 'vent': 'w/metal_vent_02', 'brass': 'w/metal_bare_bronze_01',
       'chrome': 'w/metal_chrome_trim_03', 'concrete': 'w/concrete_wall_painted_01', 'wood': 'w/wood_antique_flat_trim_darkbrown_01'}
PAPER = ['newspaper_single_fn_01', 'office_paper_piece01_iw6', 'afr_paper_memo_static', 'com_debris_paper_single_brn_iw6_03', 'zombies_clipboard_wpaper',
         'com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'newspaper_single_fn_01']
DIRTY = ['com_debris_paper_iw6_01', 'com_debris_paper_iw6_02', 'com_debris_paper_single_brn_iw6_03']
DARK = ['food_trash_container_02_open', 'trash_can_garbagebin_trashbundle_static_no_logo', 'com_trashbag2_black', 'food_trash_cigarettes', 'food_trash_bag_chips_01', 'food_trash_burger_box_01_open',
        'food_trash_cigarettes']
MIX = DIRTY + DIRTY + DARK + ['cup_paper_open_iw6', 'ma_cup_stack', 'food_trash_can_soda_01', 'newspaper_single_fn_01']
CUPS = ['cup_paper_open_iw6', 'ma_cup_stack', 'food_trash_can_soda_01', 'p7_cup_glass', 'p7_glassware_wine_01', 'p7_bottle_glass_wine_open_01', 'p7_bottle_glass_wine_broken_01',
        'food_trash_burger_box_01_open', 'food_trash_bag_chips_01']
GALA = ['iw7_foliage_flower_bouquet_jar_01', 'toy_gift_wrap_01', 'toy_gift_wrap_02', 'decor_balloon_single_red', 'decor_balloon_single_blue', 'balloon_on_string_1_red',
        'balloon_on_string_3_blue', 'gnv_fan_ribbon_red_01']


def nid(p):
    _N[p] = _N.get(p, 0) + 1
    return '%s_%d' % (p, _N[p])


def place(model, x, y, yaw=0.0, z=FZ, scale=1.0, clip=None, tag=None, layer='plat_dress', angles=None):
    return F.place(m_, model, x, y, yaw=yaw, z=z, scale=scale, clip=clip, layer=layer, id=nid('pd_' + (tag or model[:14])), angles=angles)


m_ = None


def keep(x0, y0, x1, y1):
    KEEP.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def free(x, y, r=0.0):
    return not any(a - r <= x <= c + r and b - r <= y <= d + r for a, b, c, d in KEEP)


def inside_deck(x, y, r=0.0):
    """on P1's overlay (y 1604..2398, x -2398..2398, minus the two wells' cuts) with a margin r: a point (r 0) or a decal's half extent"""
    if not (1606.0 + r <= y <= 2390.0 - r and -2390.0 + r <= x <= 2390.0 - r):
        return False
    return not any(w0 - 10.0 - r <= x <= w1 + 10.0 + r and y <= 1780.0 + r for w0, w1 in ((-2112.0, -1904.0), (1904.0, 2112.0)))


# ================================================================================================ places
def kiosk(m):
    """the newspaper kiosk on the column line (x -1660..-1540, y 1960..2040), front towards the edge (-y): a blank fascia, a service window with the roll shutter half down, a
    counter ledge, a dead tube over it; stock vending boxes on its west face, racks and bundles on its east face, a stool. Clip box = its body."""
    x0, x1, y0, y1 = -1660.0, -1540.0, 1960.0, 2040.0
    S = P.Soup()
    zb, zt = Z0, Z0 + 92.0
    S.add(MAT['dark'], P.bevel_box(x0 - 1.0, y0 - 1.0, Z0, x1 + 1.0, y1 + 1.0, Z0 + 8.0, c=0.6, top=0.6))                       # plinth
    S.add(MAT['green'], P.bevel_box(x0, y0 + 48.0, Z0 + 8.0, x1, y1, zt, c=0.6, top=0.6))                                        # the solid back half
    for xs in (x0, x1 - 8.0):                                                                                                    # the two side walls of the front half
        S.add(MAT['green'], P.bevel_box(xs, y0, Z0 + 8.0, xs + 8.0, y0 + 48.0, zt, c=0.6, top=0.6))
    S.add(MAT['green'], P.bevel_box(x0 + 8.0, y0, Z0 + 8.0, x1 - 8.0, y0 + 5.0, Z0 + 30.0, c=0.5, top=0.5))                      # the counter front under the window
    S.add(MAT['green'], P.bevel_box(x0 + 8.0, y0, Z0 + 80.0, x1 - 8.0, y0 + 48.0, zt, c=0.5, top=0.5))                            # the lintel
    S.add(MAT['alu'], P.bevel_box(x0 - 2.0, y0 - 8.0, Z0 + 30.0, x1 + 2.0, y0 + 48.0, Z0 + 34.0, c=0.6, top=0.6))                # the counter ledge, 8 proud
    S.add(MAT['black'], P.quad((x0 + 8.0, y0 + 48.0 - 0.3, Z0 + 34.0), (x1 - 8.0, y0 + 48.0 - 0.3, Z0 + 34.0), (x1 - 8.0, y0 + 48.0 - 0.3, Z0 + 80.0), (x0 + 8.0, y0 + 48.0 - 0.3, Z0 + 80.0)))   # the dark inside
    S.add(MAT['wood'], P.bevel_box(x0 + 8.0, y0 + 12.0, Z0 + 52.0, x1 - 8.0, y0 + 48.0, Z0 + 54.0, c=0.3, top=0.3))              # a shelf inside
    S.add(MAT['alu'], P.bevel_box(x0 - 8.0, y0 - 8.0, zt, x1 + 8.0, y1 + 8.0, zt + 6.0, c=0.8, top=0.8))                         # the roof, 8 over
    S.add(MAT['steel'], P.bevel_box(x0 - 9.0, y0 - 9.0, zt - 1.0, x1 + 9.0, y0 - 6.5, zt + 8.0, c=0.5, top=0.5))                         # a drip edge round the roof's front
    S.add(MAT['steel'], P.bevel_box(x0 - 9.0, y0 - 9.0, zt - 1.0, x0 - 6.5, y1 + 9.0, zt + 8.0, c=0.5, top=0.5))
    S.add(MAT['steel'], P.bevel_box(x1 + 6.5, y0 - 9.0, zt - 1.0, x1 + 9.0, y1 + 9.0, zt + 8.0, c=0.5, top=0.5))
    S.add(MAT['green'], P.bevel_box(x0 - 8.0, y0 - 8.6, zt + 8.0, x1 + 8.0, y0 - 8.0, zt + 20.0, c=0.2, top=0.2))                # the blank fascia (no name of ours)
    S.add(MAT['steel'], P.bevel_box(x0 + 6.0, y0 - 0.2, Z0 + 74.0, x1 - 6.0, y0 + 7.0, Z0 + 80.0, c=0.5, top=0.5))                # the shutter housing
    S.add(MAT['shutter'], P.box(x0 + 10.0, y0 + 0.6, Z0 + 52.0, x1 - 10.0, y0 + 2.4, Z0 + 74.0))                                  # the shutter, half down (the window is Z0+34..+80)
    S.add(MAT['steel'], P.bevel_box(x0 + 10.0, y0 - 0.2, Z0 + 50.0, x1 - 10.0, y0 + 3.0, Z0 + 52.0, c=0.4, top=0.4))              # its bottom bar
    for xx in (x0 + 12.0, x1 - 12.0):                                                                                            # its guides
        S.add(MAT['steel'], P.box(xx - 1.5, y0 + 0.2, Z0 + 36.0, xx + 1.5, y0 + 2.8, Z0 + 74.0))
    HB.put_soup(m, S, 'plat_kiosk', 'plat_places')
    B.clip(m, [x0 - 1.0, y0 - 1.0, Z0, x1 + 1.0, y1 + 1.0, zt], layer='plat_places', id='plat_kiosk_clip')
    B.clip(m, [x0 - 2.0, y0 - 8.0, Z0, x1 + 2.0, y0 - 1.0, Z0 + 34.0], layer='plat_places', id='plat_kiosk_ledge_clip')
    keep(x0 - 12.0, y0 - 12.0, x1 + 12.0, y1 + 12.0)
    # the dead tube over it, hung by two rods from the vault
    rods = P.Soup()
    zt_tube = Z0 + 142.0
    place_prop = B.prop(m, 'me_lightfluohang', ((x0 + x1) / 2.0, y0 - 24.0, zt_tube), yaw=90.0, layer='plat_places', id='plat_kiosk_deadtube')
    for dx in (-22.0, 22.0):
        rods.add(MAT['black'], P.box((x0 + x1) / 2.0 + dx - 0.6, y0 - 24.6, zt_tube + 4.0, (x0 + x1) / 2.0 + dx + 0.6, y0 - 23.4, -12.0))
    HB.put_soup(m, rods, 'plat_kiosk_rod', 'plat_places')
    # the papers: dated 31 December 1984 (no text of ours: the stock newspapers)
    rng = random.Random(1984)
    ledge_z = Z0 + 34.0
    for k, xr in enumerate((x0 + 16.0, x1 - 16.0)):                                                  # the papers stand in two stock racks on the ledge, not lined up on it
        place('misc_magazine_rack_01', xr, y0 - 4.0, yaw=270.0, z=ledge_z, tag='kiosk_ledge_rack', layer='plat_places')
        for j in range(4):
            place('newspaper_single_fn_01', xr - 7.0 + 4.7 * j, y0 - 4.0 - 2.0, yaw=270.0 + rng.uniform(-6, 6), z=ledge_z + 12.0 + 5.0 * (j % 2), tag='kiosk_rackpaper', layer='plat_places')
    place('newspaper_stack_fn_01', x0 + 60.0, y0 - 2.0, yaw=rng.uniform(-8, 8), z=ledge_z, tag='kiosk_stack', layer='plat_places')
    place('ma_cup_stack', x0 + 84.0, y0 - 5.0, z=ledge_z, tag='kiosk_cup', layer='plat_places')
    for k in range(3):                                                                                                           # a few inside on the shelf
        place('com_magazine_english_single_01_dyn', x0 + 24.0 + 30.0 * k, y0 + 28.0, yaw=rng.uniform(0, 360), z=Z0 + 54.0, tag='kiosk_inside', layer='plat_places')
    place('cp_disco_bar_stool_01', (x0 + x1) / 2.0 + 30.0, y0 - 24.0, yaw=35.0, z=FZ, clip=True, tag='kiosk_stool', layer='plat_places')
    # west face: two stock vending boxes (front west); east face: two racks and two bundles
    for k, yy in enumerate((1980.0, 2012.0)):
        place('cp_disco_street_news_vending_01', x0 - 15.0, yy, yaw=180.0, z=FZ, clip=True, tag='kiosk_vend', layer='plat_places')
    place('newspaper_stack_fn_01', x0 - 14.0, 2036.0, yaw=15.0, z=FZ, tag='kiosk_bundle', layer='plat_places')
    place('newspaper_stack_fn_01', x0 - 10.0, 1962.0, yaw=-20.0, z=FZ, tag='kiosk_bundle', layer='plat_places')
    for k, yy in enumerate((1990.0, 2016.0)):
        place('misc_magazine_rack_01', x1 + 2.0, yy, yaw=0.0, z=FZ, clip=True, tag='kiosk_rack', layer='plat_places')
        for j in range(3):
            place('com_magazine_english_single_03_dyn', x1 + 2.5, yy - 4.0 + 4.0 * j, yaw=90.0, z=FZ + 14.0 + 7.0 * j, tag='kiosk_rackmag', layer='plat_places')
    keep(x0 - 34.0, y0 - 6.0, x0, y1 + 2.0)
    keep(x1, y0 - 2.0, x1 + 12.0, y1)
    keep((x0 + x1) / 2.0 + 18.0, y0 - 40.0, (x0 + x1) / 2.0 + 44.0, y0 - 10.0)
    REPORT['kiosk'] = {'body': [x0, y0, x1, y1], 'models': ['cp_disco_street_news_vending_01 x2', 'misc_magazine_rack_01 x2', 'newspaper_stack_fn_01 x5', 'newspaper_single_fn_01 x7', 'cp_disco_bar_stool_01',
                                                              'me_lightfluohang (dead)'], 'clips': ['plat_kiosk_clip', 'plat_kiosk_ledge_clip', 'vending x2', 'racks x2', 'stool']}


def clock_and_stud(m):
    """the hanging double-faced clock at (-500, 1900): two stock sign_clock_04 back to back at 2.4x (44 across), the base's stopped face on each, hung on a rod from the vault
    (top -107, bottom -149); under it the brass zero stud, 12 across, and a 40 worn ring decal"""
    cx, cy, zc, sc = -500.0, 1900.0, -128.0, 2.4
    half = 9.24 * sc
    t = 3.024 * sc
    # origin on the back plane, front -y: A faces the edge (-y), B (yaw 180) faces the arch (+y)
    B.prop(m, 'sign_clock_04', (cx, cy, zc), yaw=0.0, scale=sc, layer='plat_places', id='plat_clock_a')
    B.prop(m, 'sign_clock_04', (cx, cy, zc), yaw=180.0, scale=sc, layer='plat_places', id='plat_clock_b')
    for tag, sgn in (('a', -1.0), ('b', 1.0)):
        B.sign(m, image='w/iwz_art_clock_face_stopped_c', at=(cx, cy + sgn * (t - 3.0), zc), normal=(0.0, sgn, 0.0), size=(2.0 * half * 0.96, 2.0 * half * 0.96), layer='plat_places', id='plat_clock_face_' + tag)
    S = P.Soup()
    ztop = zc + half
    S.add(MAT['black'], P.box(cx - 1.0, cy - 1.0, ztop - 1.0, cx + 1.0, cy + 1.0, -8.0))                                        # the rod, up through the vault
    S.add(MAT['black'], P.bevel_box(cx - 5.0, cy - 5.0, ztop, cx + 5.0, cy + 5.0, ztop + 4.0, c=0.8, top=0.8))                   # the collar on the clock
    S.add(MAT['steel'], P.bevel_box(cx - 7.0, cy - 7.0, -29.0, cx + 7.0, cy + 7.0, -26.0, c=0.6, top=0.6))                         # the ceiling plate under the vault (z -27 at x -500)
    S.add(MAT['black'], G.cylinder((cx, cy - t, zc - half + 0.6), (cx, cy + t, zc - half + 0.6), 1.2, 6)[0])
    HB.put_soup(m, S, 'plat_clock_rod', 'plat_places')
    # the stud
    HB.put(m, MAT['brass'], G.cylinder((cx, cy, FZ - 0.4), (cx, cy, FZ + 0.35), 6.0, 24)[0], 'plat_zero_stud', 'plat_places')
    ring = _ring_png(os.path.join(ART, 'stud_ring.png'))
    B.decal(m, image=ring, at=(cx, cy, FZ), normal=(0, 0, 1), size=(40.0, 40.0), layer='plat_places', id='plat_zero_ring')
    keep(cx - 24.0, cy - 24.0, cx + 24.0, cy + 24.0)
    REPORT['clock'] = {'origin': [cx, cy, zc], 'rod_top_z': -8.0, 'bottom_z': round(zc - half, 1), 'top_z': round(ztop, 1), 'models': ['sign_clock_04 x2 (2.4x)', 'w/iwz_art_clock_face_stopped_c x2'],
                       'stud': {'at': [cx, cy, FZ], 'material': MAT['brass'], 'diameter': 12.0, 'ring_decal': 40.0}}


def _ring_png(path):
    from PIL import Image, ImageDraw, ImageFilter
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rng = random.Random(1231)
    n = 256
    a = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(a)
    d.ellipse([20, 20, n - 20, n - 20], fill=150)
    d.ellipse([66, 66, n - 66, n - 66], fill=0)
    px = a.load()
    for _ in range(900):                                    # the wear: bites out of the ring where feet cross it
        x, y, r = rng.randrange(n), rng.randrange(n), rng.randint(2, 9)
        for xx in range(max(0, x - r), min(n, x + r)):
            for yy in range(max(0, y - r), min(n, y + r)):
                px[xx, yy] = int(px[xx, yy] * rng.uniform(0.2, 0.7))
    a = a.filter(ImageFilter.GaussianBlur(2.0))
    im = Image.new('RGBA', (n, n), (74, 60, 40, 0))
    im.putalpha(a)
    im.save(path)
    return path


def benches(m):
    """four more worn subway benches, back to back on the column line between columns (x -1100 and 640), plus (base) the benches at the north wall"""
    for xc in (-1100.0, 640.0):
        F.place(m_, 'cp_disco_worn_subway_bench', xc, CY - 20.0, yaw=90.0, z=Z0, clip=True, layer='plat_places', id=nid('plat_bench'))    # faces the edge (-y)
        F.place(m_, 'cp_disco_worn_subway_bench', xc, CY + 20.0, yaw=270.0, z=Z0, clip=True, layer='plat_places', id=nid('plat_bench'))   # faces the wall (+y)
        keep(xc - 100.0, CY - 42.0, xc + 100.0, CY + 42.0)
    REPORT['benches'] = {'new': 4, 'at': [[-1100.0, CY], [640.0, CY]], 'base_north_wall': 2}


def north_wall(m):
    """the network map re-framed (an enamel frame of black paint with a lip), four advertising cases (stock zmb_poster_now_playing_07 bodies, the gala art inside), two stock
    wall loudspeakers, two emergency lights"""
    S = P.Soup()
    mx, mz, w, h = -1536.0, -200.0, 256.0, 128.0                                                                                # the base's sign_network_map: 256 x 128 at z -200
    fw = 7.0
    y0, y1 = NORTH - 6.5, NORTH
    for bx in ([mx - w / 2 - fw, y0, mz - h / 2 - fw, mx + w / 2 + fw, y1, mz - h / 2], [mx - w / 2 - fw, y0, mz + h / 2, mx + w / 2 + fw, y1, mz + h / 2 + fw],
               [mx - w / 2 - fw, y0, mz - h / 2, mx - w / 2, y1, mz + h / 2], [mx + w / 2, y0, mz - h / 2, mx + w / 2 + fw, y1, mz + h / 2 + fw - fw]):
        S.add(MAT['black'], P.bevel_box(*bx, c=0.6, top=0.6))
    S.add(MAT['alu'], P.box(mx - w / 2 - fw, y0 - 0.3, mz + h / 2 + fw, mx + w / 2 + fw, y1, mz + h / 2 + fw + 1.4))              # a cap over the frame
    HB.put_soup(m, S, 'plat_map_frame', 'plat_places')
    pics = ['w/iwz_art_poster_station_zero_v2_c', 'w/iwz_poster_mindgap_c', 'w/iwz_poster_lasttrain_c', 'w/iwz_art_poster_illustration_2_c']
    for k, (x, pic) in enumerate(zip((-1760.0, -1360.0, -1100.0, -120.0), pics)):
        F.place(m_, 'zmb_poster_now_playing_07', x, NORTH - 3.5, yaw=270.0, z=Z0 + 22.0, layer='plat_places', id='plat_adcase_%d' % k)
        B.sign(m, image=pic, at=(x, NORTH - 7.0 + 3.0, Z0 + 22.0 + 36.5), normal=(0.0, -1.0, 0.0), size=(38.0, 57.0), layer='plat_places', id='plat_adcase_art_%d' % k)
    for k, x in enumerate((-1700.0, -60.0)):
        F.place(m_, 'misc_wall_mounted_loudspeaker_01', x, NORTH - 1.9, yaw=90.0, z=-110.0, layer='plat_places', id='plat_loud_%d' % k)
    for k, x in enumerate((-1000.0, -1900.0)):
        B.prop(m, 'clk_emergency_light', (x, NORTH, -150.0), yaw=0.0, layer='plat_places', id='plat_emerg_%d' % k)
    REPORT['north_wall'] = {'map_frame': 'authored black enamel frame 7 wide, 6.5 deep + aluminium cap', 'ad_cases': 4, 'ad_x': [-1760, -1360, -1100, -120], 'loudspeakers': 2, 'emergency_lights': 2}


def well_gate(m):
    """P2 finding: a gate across well_e's top step does NOT close the 16-cell pocket (x 2112..2336, y 1552..1600, z -384): players reach it from the pit side as well, and the gate
    cut well_e's nav (STAIR_NAV_GAP error at x 1912, a 35-cell island). So the pocket itself is sealed: a bricked-up bay: a 16-deep brick fill block at x 2112..2128 under the deck lip, with a clip box exactly its size, and the stock gate bars stand free on the deck at the well's top as a visible 'closed' sign without any collision (render only, 40 off the top step)."""
    S = P.Soup()
    S.add('w/brick_wall_14_white_painted', P.box(2112.0, 1553.0, PIT, 2128.0, 1600.0, -336.0))
    HB.put_soup(m, S, 'plat_pocket_wall', 'plat_places')
    B.clip(m, [2112.0, 1553.0, PIT, 2128.0, 1600.0, -336.0], layer='plat_places', id='plat_pocket_clip')
    REPORT['well_gate'] = {'pocket_seal': {'visible': 'plat_pocket_wall_brick_wall_14_white_painted (mesh, render, w/brick_wall_14_white_painted)', 'collision': 'plat_pocket_clip (box, clip, all)', 'box': [2112, 1553, PIT, 2128, 1600, -336]}, 'gate_on_top_step': 'tried (x 1898 and 1890 with returns): STAIR_NAV_GAP error + 35-cell island, pocket unchanged; removed'}


def bins(m):
    for x in (-1890.0, -1250.0, 1050.0):
        F.place(m_, 'street_trashcan_metal_old_iw6_havok', x, 1966.0, yaw=random.Random(int(x)).uniform(0, 360), z=FZ, clip=True, layer='plat_places', id=nid('plat_bin'))
        keep(x - 22.0, 1944.0, x + 22.0, 1988.0)
    REPORT['bins'] = 3


# ================================================================================================ life
def scatter(cx, cy, n, spread, pool, rng, tag, z=FZ, box=None, r_free=16.0, ok=inside_deck, scale=(1.0, 1.0), stretch=1.0):
    k = 0
    for _ in range(n * 4):
        if k >= n:
            break
        x = cx + rng.gauss(0.0, spread)
        y = cy + rng.gauss(0.0, spread * stretch)
        if box and not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
            continue
        if not ok(x, y) or not free(x, y, r_free):
            continue
        place(rng.choice(pool), x, y, yaw=rng.uniform(0.0, 360.0), z=z, scale=rng.uniform(*scale), tag=tag)
        k += 1
    return k


def litter(m):
    """drifts, not a sprinkle (blind review of the Escalator Hall: even paper reads fake): trash piles against walls, column feet, bench feet, the kiosk and the bins; dirty paper and dark
    trash mixed; the middle of the deck stays nearly clean (scuff decals only)"""
    rng = random.Random(1231)
    n = 0
    for x in (-1920.0, -1280.0, -768.0, 256.0, 1024.0, 1792.0):                                   # column feet: a drift on one side
        n += scatter(x + rng.choice((-26.0, 26.0)), CY + rng.choice((-26.0, 26.0)), 6, 14.0, MIX, rng, 'colfoot', r_free=6.0)
    for x, y in ((-2048.0, 2318.0), (-1024.0, 2318.0), (64.0, 2318.0), (1300.0, 2318.0), (-1100.0, 1938.0), (-1100.0, 2062.0), (640.0, 1938.0), (640.0, 2062.0)):   # bench feet
        n += scatter(x + rng.uniform(-50, 50), y, 6, 18.0, MIX, rng, 'benchfoot', r_free=6.0)
    for bx in (-1890.0, -1250.0, 1050.0):                                                           # at the bins
        n += scatter(bx + 16.0, 1946.0, 4, 12.0, DARK + DIRTY, rng, 'binfoot', r_free=6.0)
    # the arch threshold: trodden programmes and cups only; one dropped bouquet and two gifts half under the benches at the wall, out of the walkway
    n += scatter(-500.0, 2360.0, 8, 90.0, DIRTY + ['cup_paper_open_iw6', 'ma_cup_stack', 'p7_cup_glass'], rng, 'arch', stretch=0.25)
    place('iw7_foliage_flower_bouquet_jar_01', -1052.0, 2345.0, yaw=75.0, z=FZ, tag='bouquet')
    place('toy_gift_wrap_02', -1000.0, 2342.0, yaw=20.0, z=FZ, tag='gift')
    place('toy_gift_wrap_01', -2010.0, 2340.0, yaw=200.0, z=FZ, tag='gift')
    place('construction_hardhat', -330.0, 2380.0, yaw=30.0, z=FZ, tag='hat')
    pts = [(-500, 2330), (-480, 2200), (-420, 2000), (-360, 1800), (-330, 1680)]                     # the trail from the arch to the edge: a few dirty sheets only
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for i in range(2):
            t = (i + rng.random()) / 2.0
            x, y = ax + (bx - ax) * t + rng.uniform(-60, 60), ay + (by - ay) * t
            if inside_deck(x, y) and free(x, y, 14.0):
                place(rng.choice(DIRTY), x, y, yaw=rng.uniform(0, 360), z=FZ, tag='trail')
                n += 1
    for cx, cy in ((-2200.0, 2372.0), (-1980.0, 2376.0), (-1700.0, 2378.0), (-1400.0, 2378.0), (-1090.0, 2376.0), (-880.0, 2378.0), (-120.0, 2378.0), (520.0, 2378.0), (1700.0, 2378.0)):   # the north wall's foot: drifts
        n += scatter(cx, cy, 6, 22.0, MIX, rng, 'northdrift', ok=lambda x, y: inside_deck(x, y) and y > 2352.0, stretch=0.25, r_free=8.0)
    n += scatter(-1600.0, 1925.0, 5, 22.0, DARK + CUPS, rng, 'kiosk_front', r_free=6.0)             # at the kiosk
    n += scatter(-1690.0, 2040.0, 5, 12.0, MIX, rng, 'kiosk_west', r_free=4.0)
    n += scatter(-1600.0, 2060.0, 4, 18.0, DIRTY + DARK, rng, 'kiosk_back', r_free=6.0)
    n += scatter(-1000.0, 1668.0, 7, 500.0, DIRTY + CUPS, rng, 'edge', stretch=0.02, ok=lambda x, y: inside_deck(x, y) and y < 1690.0)    # the edge line, sparse
    n += scatter(-2300.0, 2340.0, 7, 36.0, MIX, rng, 'corner', ok=lambda x, y: inside_deck(x, y) and y > 2300.0)
    n += scatter(-1850.0, 1812.0, 5, 30.0, DIRTY + DARK, rng, 'wellapproach', r_free=6.0)
    n += scatter(-2300.0, 1800.0, 5, 30.0, DIRTY + DARK, rng, 'westend', r_free=6.0)
    for mdl, x, y, yaw in (('clothing_jumpsuit_ground_tangled_dirty', -1150.0, 2020.0, 20.0), ('misc_duffelbag_01', -1055.0, 1980.0, 70.0), ('misc_luxury_bag_01', 700.0, 2020.0, 100.0)):   # a dropped coat and bags on the benches
        place(mdl, x, y, yaw=yaw, z=Z0 + 40.0, tag='bench_item')
        n += 1
    F.place(m_, 'street_trashcan_metal_old_iw6_havok', -980.0, 1985.0, yaw=30.0, z=FZ, clip=True, layer='plat_places', id=nid('plat_bin'))        # a bin at the bench's end
    keep(-1004.0, 1960.0, -956.0, 2010.0)
    n += scatter(-975.0, 1950.0, 5, 14.0, DARK + DIRTY, rng, 'binfoot2', r_free=4.0)
    e = 0                                                                                          # east deck (the train side)
    e += scatter(600.0, 1625.0, 5, 450.0, DIRTY + CUPS, rng, 'east_edge', stretch=0.01, ok=lambda x, y: inside_deck(x, y) and 1620.0 <= y < 1650.0 and x > 20.0)
    for x, y, mdl in ((985.0, 1665.0, 'misc_luxury_bag_01'), (1010.0, 1650.0, 'misc_duffelbag_01'), (1280.0, 1672.0, 'misc_luxury_bag_03'), (1560.0, 1660.0, 'p7_debris_clothing_tshirts_02')):
        place(mdl, x, y, yaw=rng.uniform(0, 360), z=FZ, tag='east_drop')
        e += 1
    REPORT['litter'] = {'deck_scatter': n, 'east_scatter': e}
    return n + e


def pit(m):
    """the track pit: stock debris models by the far wall (no flat patches), dirty sheets, a cup, a hat and a programme by the rails; stains on the pit concrete"""
    rng = random.Random(1555)

    def pit_ok(x, y):
        return -2380.0 <= x <= 2380.0 and 1215.0 <= y <= 1422.0
    F.PARTS.setdefault('crate_wood_closed_iw6', {'mins': [-12.5, -8.0, 0.0], 'maxs': [12.5, 8.0, 16.0]})
    heaps = [('com_barrel_tan_rust', -2250.0, 1226.0, 0.0), ('crate_wood_iw6', -2225.0, 1232.0, 30.0), ('p7_box_cardboard_c_closed', -2200.0, 1222.0, 80.0), ('com_barrel_tan_rust', -800.0, 1226.0, 0.0),
             ('crate_wood_iw6', -770.0, 1244.0, 25.0), ('debris_concrete_rubble_sm_11', -420.0, 1236.0, 90.0), ('debris_concrete_rubble_sm_11', -400.0, 1250.0, 10.0),
             ('debris_concrete_rubble_sm_11', -2000.0, 1226.0, 80.0), ('com_barrel_tan_rust', 380.0, 1236.0, 10.0), ('crate_wood_iw6', 400.0, 1224.0, 40.0)]
    for mdl, x, y, yaw in heaps:
        place(mdl, x, y, yaw=yaw, z=PIT, scale=1.4 if 'rubble' in mdl else 1.0, tag='pit_debris')
    k = 0
    for cx in (-2100.0, -1800.0, -1400.0, -900.0, -300.0, 100.0):                                     # by the rails: dirty paper, a cup, on the ballast edge
        k += scatter(cx, 1412.0, 4, 60.0, DIRTY + ['cup_paper_open_iw6', 'food_trash_can_soda_01', 'ma_cup_stack'], rng, 'pit', z=PIT, ok=lambda x, y: pit_ok(x, y) and y > 1390.0, r_free=52.0, stretch=0.1)
    k += scatter(-600.0, 1560.0, 6, 800.0, DIRTY, rng, 'pit_lip', z=PIT, ok=lambda x, y: -2380.0 <= x <= 180.0 and 1556.0 <= y <= 1564.0 and not (-2112 <= x <= -1904), stretch=0.001)
    place('construction_hardhat', -1250.0, 1416.0, yaw=45.0, z=PIT, tag='pit_hat')
    place('office_paper_stack01_iw6', -1180.0, 1418.0, yaw=20.0, z=PIT, tag='pit_programme')
    place('iw7_foliage_flower_bouquet_jar_01', -1850.0, 1566.0, yaw=0.0, z=PIT, tag='pit_bouquet')
    for i, (x, y, mat, size) in enumerate(((-1900.0, 1330.0, 'w/dirt_water_stain_01', 110.0), (-1300.0, 1380.0, 'w/asphalt_flooring_stain_01', 120.0), (-800.0, 1290.0, 'w/dirt_water_stain_01', 130.0),
                                           (-400.0, 1400.0, 'w/sdf_decal_grunge_oil_stain_01', 90.0), (-1500.0, 1270.0, 'w/asphalt_flooring_stain_01', 90.0))):
        B.decal(m, material=mat, at=(x, y, PIT), normal=(0, 0, 1), size=(size, size), rot=rng.uniform(0, 360), layer='plat_dress', id='plat_pit_stain_%d' % i)
    REPORT['pit'] = {'litter': k, 'debris': len(heaps), 'stains': 5}
    return k + len(heaps) + 3


def decals(m):
    """real floor decals (RD1): scuff fields where people walk, stains under the leaks and bins, dirt at the column feet. at = on P1's deck (z -319.6)"""
    rng = random.Random(2347)
    n = 0

    def dec(mat, x, y, size, rot, tag):
        nonlocal n
        B.decal(m, material=mat, at=(x, y, FZ), normal=(0, 0, 1), size=size, rot=rot, layer='plat_dress', id=nid('pd_dec_' + tag))
        n += 1

    def along(pts, step, size, tag, jit=14.0, mat='w/sov_scuff_marks_01'):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L = math.hypot(bx - ax, by - ay)
            ang = math.degrees(math.atan2(by - ay, bx - ax))
            k = max(1, int(L / step))
            for i in range(k):
                t = (i + 0.5) / k
                x, y = ax + (bx - ax) * t + rng.uniform(-jit, jit), ay + (by - ay) * t + rng.uniform(-jit, jit)
                if inside_deck(x, y, max(size) / 2.0):
                    dec(mat, x, y, size, ang + rng.uniform(-8, 8), tag)
    along([(-500, 2370), (-480, 2200), (-420, 2000), (-360, 1800), (-330, 1700)], 85.0, (110.0, 60.0), 'arch')                  # arch to the edge
    along([(-440, 2360), (-400, 2150), (-350, 1950), (-300, 1740)], 150.0, (100.0, 56.0), 'arch2', jit=30.0)
    along([(-2300, 1668), (-1200, 1672), (0, 1666), (1200, 1670), (2300, 1668)], 235.0, (110.0, 44.0), 'edge', jit=6.0)           # the walking line along the edge
    along([(-2008, 1830), (-2008, 1900), (-1968, 2040)], 90.0, (100.0, 60.0), 'wellw')
    along([(2008, 1830), (2008, 1900), (2040, 2040)], 90.0, (100.0, 60.0), 'welle')
    along([(-1900, 2340), (-1900, 2250)], 80.0, (90.0, 56.0), 'perk')
    along([(-1250, 2345), (-1250, 2220)], 85.0, (90.0, 56.0), 'wallbuy')
    for x in (-1920.0, -1280.0, -768.0, 256.0, 1024.0, 1792.0):                                                                  # column feet
        dec('w/asphalt_flooring_stain_01', x + rng.uniform(-8, 8), CY - 40.0, (90.0, 90.0), rng.uniform(0, 360), 'colfoot')
    for x, y in ((-2048.0, 2306.0), (-1024.0, 2306.0), (-1100.0, 1925.0), (-1100.0, 2075.0), (640.0, 1925.0)):                     # bench feet
        dec('w/dirt_water_stain_01', x + rng.uniform(-30, 30), y, (100.0, 70.0), rng.uniform(0, 360), 'benchfoot')
    for x, y in ((-1900.0, 2290.0), (-400.0, 2290.0), (-1100.0, 1890.0), (700.0, 2100.0), (1500.0, 1780.0), (-1650.0, 2100.0)):    # under the leaks
        dec('w/dirt_water_stain_01', x, y, (rng.uniform(150.0, 190.0),) * 2, rng.uniform(0, 360), 'leak')
    for x in (-1890.0, -1250.0, 1050.0):                                                                                         # under the bins
        dec('w/asphalt_flooring_stain_01', x, 1946.0, (70.0, 70.0), rng.uniform(0, 360), 'bin')
    dec('w/dirt_water_stain_01', -1600.0, 1920.0, (130.0, 80.0), 0.0, 'kiosk')                                                    # the kiosk front
    dec('w/sov_scuff_marks_01', -1600.0, 1906.0, (140.0, 60.0), 5.0, 'kiosk')
    for tag, mat, x, z, sz in (('kiosk_rust', 'w/stain_leak_rust_01_dec', -1585.0, -300.0, (30.0, 17.0)), ('kiosk_dirt', 'w/dirt_water_stain_01', -1610.0, -306.0, (96.0, 22.0))):   # grime on the kiosk's counter front
        B.decal(m, material=mat, at=(x, 1960.0, z), normal=(0, -1, 0), size=sz, layer='plat_dress', id=nid('pd_dec_' + tag))
    dec('w/asphalt_flooring_stain_01', -520.0, 2335.0, (130.0, 100.0), 15.0, 'threshold')                                         # the arch threshold
    dec('w/sov_scuff_marks_01', -640.0, 2320.0, (120.0, 70.0), 100.0, 'threshold')
    dec('w/sov_scuff_marks_01', -380.0, 2320.0, (120.0, 70.0), 80.0, 'threshold')
    REPORT['decals_deck'] = n
    return n


# ================================================================================================ spawners
def spawners(m):
    """six document spawners (the base has 8): 2 ballast heaps in the pit, the tunnel's dark, 2 wall vents behind grilles, a ceiling hatch over the kiosk"""
    m.use('plat_gameplay')
    S = P.Soup()
    ids = []
    for k, x in enumerate((-1700.0, -1100.0)):                                                              # ballast: a heap of ballast and rubble 90 behind the spawn, against the far wall
        for dx, dy, yw, sc in ((-8.0, 1226.0, 130.0, 2.0), (22.0, 1222.0, 10.0, 1.8), (-44.0, 1234.0, 70.0, 1.5), (46.0, 1236.0, 200.0, 1.6), (6.0, 1240.0, 300.0, 1.2)):
            place('debris_concrete_rubble_sm_11', x + dx, dy, yaw=yw + 40.0 * k, z=PIT, scale=sc, tag='ballast_rubble', layer='plat_gameplay')
        ids.append(B.spawner(m, (x, 1300.0, PIT), 90.0, layer='plat_gameplay', id='plat_spawn_ballast_%d' % (k + 1)))
    # the tunnel's dark: inside platform_a just east of the tunnel's door frame (x -2400); cables hang at the frame, rubble at its foot; the dark is the tunnel itself
    for k, yy in enumerate((1466.0, 1512.0)):
        place('hanging_wires_01_multicolored', -2390.0, yy, yaw=0.0, z=-330.0, tag='tunnel_wires', layer='plat_gameplay')
    place('debris_concrete_rubble_sm_11', -2380.0, 1440.0, yaw=60.0, z=PIT, scale=1.4, tag='tunnel_rubble', layer='plat_gameplay')
    place('debris_concrete_rubble_sm_11', -2376.0, 1546.0, yaw=200.0, z=PIT, scale=1.2, tag='tunnel_rubble', layer='plat_gameplay')
    ids.append(B.spawner(m, (-2360.0, 1488.0, -368.0), 0.0, layer='plat_gameplay', id='plat_spawn_tunnel'))
    # two wall vents on the north wall: the grille on the wall, the floor point 48 out on the nav (the base benches' clip boxes are at x -2144..-1952 and -1120..-928)
    for k, x in enumerate((-2190.0, -1450.0)):
        zb, zt = Z0 + 6.0, Z0 + 46.0
        S.add(MAT['black'], P.bevel_box(x - 34.0, NORTH - 2.4, zb - 3.0, x + 34.0, NORTH, zt + 3.0, c=0.4, top=0.4))
        S.add(MAT['vent'], P.quad((x - 30.0, NORTH - 2.6, zb), (x + 30.0, NORTH - 2.6, zb), (x + 30.0, NORTH - 2.6, zt), (x - 30.0, NORTH - 2.6, zt)))
        for xx in (x - 31.0, x + 31.0):
            S.add(MAT['steel'], P.box(xx - 1.0, NORTH - 3.2, zb - 3.0, xx + 1.0, NORTH - 2.4, zt + 3.0))
        ids.append(B.spawner(m, (x, 2352.0, Z0), 270.0, kind='wall', layer='plat_gameplay', id='plat_spawn_vent_%d' % (k + 1)))
        keep(x - 60.0, 2290.0, x + 60.0, 2400.0)
    # the ceiling hatch over the kiosk's back: a louvred hatch in the vault (z -13.7 at x -1600), the point beside the kiosk's rear
    hx, hy = -1600.0, 2090.0
    S.add(MAT['black'], P.bevel_box(hx - 32.0, hy - 24.0, -25.0, hx + 32.0, hy + 24.0, -8.0, c=0.5, top=0.5))
    S.add(MAT['vent'], P.quad((hx - 28.0, hy - 20.0, -25.2), (hx - 28.0, hy + 20.0, -25.2), (hx + 28.0, hy + 20.0, -25.2), (hx + 28.0, hy - 20.0, -25.2)))
    ids.append(B.spawner(m, (hx, hy, Z0), 270.0, kind='ceiling', layer='plat_gameplay', id='plat_spawn_ceiling'))
    HB.put_soup(m, S, 'plat_spawn_src', 'plat_gameplay')
    for x in (-1700.0, -1100.0):
        keep(x - 52.0, 1248.0, x + 52.0, 1352.0)
    REPORT['spawners'] = {'added': len(ids), 'ids': ids, 'vent_x_shift': 'brief x -2140 and -1000 stand inside the base benches clip boxes: grilles at -2190 and -880'}


# ================================================================================================ cameras
CAMS = [('plat_kiosk', (-1600.0, 1830.0, -258.0), 90.0, 3.0),
        ('plat_clock', (-500.0, 2200.0, -258.0), 270.0, -10.0)]


def cameras(m):
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, layer='plat_places', id=nm)


def keepouts():
    # what stands on the deck already (base and P1): columns, base benches, bins, the wells, the perk machine, the wall buy, the fuse box, the spawners' squares, the arch lane's door
    for x in (-1920.0, -1280.0, -768.0, 256.0, 1024.0, 1792.0):
        keep(x - 22.0, CY - 22.0, x + 22.0, CY + 22.0)
    for x in (-2048.0, -1024.0, 64.0, 1300.0):
        keep(x - 100.0, 2326.0, x + 100.0, 2374.0)
    keep(-1950.0, 2340.0, -1850.0, 2400.0)           # perk machine
    keep(-1330.0, 2340.0, -1170.0, 2400.0)           # wall buy
    for x, y in ((-2250.0, 2000.0), (-1600.0, 2352.0), (-1300.0, 1700.0), (-500.0, 1700.0), (800.0, 2200.0), (1150.0, 1700.0), (1600.0, 2352.0), (2250.0, 2000.0)):    # the base's spawners
        keep(x - 52.0, y - 52.0, x + 52.0, y + 52.0)
    keep(-1760.0, 2350.0, -1740.0, 2390.0)           # the base's bin at the north wall
    keep(-420.0, 2356.0, -380.0, 2400.0)


def build(m):
    global m_
    m_ = m
    for lay in ('plat_places', 'plat_dress', 'plat_gameplay'):
        m.add_layer(lay)
    m.use('plat_places')
    keepouts()
    kiosk(m)
    clock_and_stud(m)
    benches(m)
    north_wall(m)
    well_gate(m)
    bins(m)
    cameras(m)
    spawners(m)
    m.use('plat_dress')
    nl = litter(m)
    npit = pit(m)
    nd = decals(m)
    kinds = {}
    for o in m.objects():
        if str(o.get('id', '')).startswith(('plat_kiosk', 'plat_clock', 'plat_zero', 'plat_bench', 'plat_map', 'plat_adcase', 'plat_loud', 'plat_emerg', 'plat_wellgate', 'plat_bin',
                                              'plat_spawn', 'plat_pit', 'pd_', 'plat_kiosk', 'plat_clock', 'plat_rods')):
            kinds[o['kind']] = kinds.get(o['kind'], 0) + 1
    REPORT['counts'] = kinds
    return {'layers': ['plat_places', 'plat_dress', 'plat_gameplay'], 'report': REPORT}
