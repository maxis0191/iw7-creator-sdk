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
import hall_dress as HD  # noqa: E402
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
MIX = DIRTY + DARK + DARK + ['cup_paper_open_iw6', 'ma_cup_stack', 'food_trash_can_soda_01']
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
    place('newspaper_stack_fn_01', x0 + 60.0, y0 - 2.0, yaw=rng.uniform(-8, 8), z=ledge_z, tag='kiosk_stack', layer='plat_places')
    place('newspaper_stack_fn_01', x0 + 60.0, y0 - 2.0, yaw=rng.uniform(-8, 8), z=ledge_z + 6.0, tag='kiosk_stack', layer='plat_places')
    place('ma_cup_stack', x0 + 90.0, y0 - 5.0, z=ledge_z, tag='kiosk_cup', layer='plat_places')
    for k, xr in enumerate((x0 + 20.0, (x0 + x1) / 2.0 - 4.0, x1 - 20.0)):                   # real stock racks standing on the floor in front, loaded with magazines
        place('misc_magazine_rack_01', xr, y0 - 15.0, yaw=270.0, z=FZ, clip=True, tag='kiosk_floor_rack', layer='plat_places')
        for jj in range(2):
            place(rng.choice(MAGS), xr - 3.0 + 6.0 * jj + rng.uniform(-1, 1), y0 - 16.5, yaw=270.0 + rng.uniform(-14, 14), z=FZ + 9.0 + 9.0 * jj + rng.choice((0.0, 8.0)), tag='kiosk_floor_mag', layer='plat_places')
    for k, (bx, by) in enumerate(((x0 + 8.0, y0 - 30.0), (x0 + 22.0, y0 - 36.0), (x1 - 10.0, y0 - 28.0))):                      # bundled papers on the floor in front
        for lv in range(3 - k % 2):
            place('newspaper_stack_fn_01', bx, by, yaw=rng.uniform(-12, 12) + 90.0 * (lv % 2), z=FZ + 6.0 * lv, tag='kiosk_bundle_floor', layer='plat_places')
    B.prop(m, 'newspaper_stack_fn_01', (x0 + 66.0, y0 - 38.0, FZ), angles=[14.0, 35.0, 0.0], layer='plat_places', id=nid('pd_torn_bundle'))                     # torn open bundles
    B.prop(m, 'newspaper_stack_fn_01', (x0 + 98.0, y0 - 34.0, FZ), angles=[0.0, 80.0, 10.0], layer='plat_places', id=nid('pd_torn_bundle'))
    for k in range(6):
        place('newspaper_single_fn_01', x0 + 56.0 + 9.0 * k + rng.uniform(-5, 5), y0 - 44.0 + rng.uniform(-8, 6), yaw=rng.uniform(0, 360), z=FZ, tag='kiosk_torn', layer='plat_places')
    # an awning over the front (authored canvas, red and cream stripes, 2-sided), a blank sign board on a bracket at the west corner, a padlock on the shutter's bottom bar, posters on the sides
    A = P.Soup()
    nst = 12
    wstr = (x1 - x0 + 16.0) / nst
    for q in range(nst):
        xa = x0 - 8.0 + wstr * q
        sag0 = 3.5 * math.sin(math.pi * q / nst)                      # the front edge sags between the ribs
        sag1 = 3.5 * math.sin(math.pi * (q + 1) / nst)
        pts = [(xa, y0 - 8.0, zt + 6.0), (xa + wstr, y0 - 8.0, zt + 6.0), (xa + wstr, y0 - 26.0, zt - 8.0 - sag1), (xa, y0 - 26.0, zt - 8.0 - sag0)]
        mat = 'w/metal_painted_grey_03' if q % 2 == 0 else 'w/frag_metal_trim_gray'
        A.add(mat, P.quad(*pts))
        A.add(mat, P.quad(*pts[::-1]))
    A.add(MAT['black'], P.bevel_box(x0 - 8.0, y0 - 27.0, zt - 12.0, x1 + 8.0, y0 - 25.0, zt - 8.0, c=0.3, top=0.3))              # the awning's front bar
    A.add(MAT['black'], P.bevel_box(x0 - 14.0, y0 - 9.0, zt - 4.0, x0 - 12.0, y0 - 2.0, zt + 10.0, c=0.2, top=0.2))                  # bracket
    A.add(MAT['black'], P.bevel_box(x0 - 30.0, y0 - 8.0, zt - 4.0, x0 - 12.0, y0 - 6.0, zt + 12.0, c=0.4, top=0.4))                  # a blank board
    A.add(MAT['brass'], P.bevel_box(x0 + 48.0, y0 - 1.0, Z0 + 46.0, x0 + 53.0, y0 + 1.0, Z0 + 52.0, c=0.3, top=0.3))                   # the padlock
    A.add(MAT['brass'], P.box(x0 + 49.0, y0 - 1.0, Z0 + 52.0, x0 + 50.0, y0 + 1.0, Z0 + 55.0))
    HB.put_soup(m, A, 'plat_kiosk_awning', 'plat_places')
    B.sign(m, image='w/iwz_poster_lasttrain_c', at=(x1 - 3.0, 2016.0, Z0 + 58.0), normal=(1.0, 0.0, 0.0), size=(26.0, 38.0), layer='plat_places', id='plat_kiosk_poster_e')
    B.sign(m, image='w/iwz_art_poster_illustration_2_c', at=(x0 + 3.0, 2000.0, Z0 + 74.0), normal=(-1.0, 0.0, 0.0), size=(22.0, 28.0), layer='plat_places', id='plat_kiosk_poster_w')
    B.sign(m, image='w/iwz_poster_mindgap_c', at=((x0 + x1) / 2.0, y1 - 3.0, Z0 + 60.0), normal=(0.0, 1.0, 0.0), size=(30.0, 44.0), layer='plat_places', id='plat_kiosk_poster_n')
    for k in range(3):                                                                                                           # a few inside on the shelf
        place(rng.choice(MAGS), x0 + 24.0 + 30.0 * k, y0 + 28.0, yaw=rng.uniform(0, 360), z=Z0 + 54.0, tag='kiosk_inside', layer='plat_places')
    place('cp_disco_bar_stool_01', (x0 + x1) / 2.0 + 30.0, y0 - 24.0, yaw=35.0, z=FZ, clip=True, tag='kiosk_stool', layer='plat_places')
    # west face: two stock vending boxes (front west); east face: two racks and two bundles
    for k, yy in enumerate((1980.0, 2012.0)):
        place('cp_disco_street_news_vending_01', x0 - 15.0, yy, yaw=180.0, z=FZ, clip=True, tag='kiosk_vend', layer='plat_places')
    place('newspaper_stack_fn_01', x0 - 14.0, 2036.0, yaw=15.0, z=FZ, tag='kiosk_bundle', layer='plat_places')
    place('newspaper_stack_fn_01', x0 - 10.0, 1962.0, yaw=-20.0, z=FZ, tag='kiosk_bundle', layer='plat_places')
    for k, yy in enumerate((1990.0, 2016.0)):
        place('misc_magazine_rack_01', x1 + 2.0, yy, yaw=0.0, z=FZ, clip=True, tag='kiosk_rack', layer='plat_places')
        for j in range(2):
            place(rng.choice(MAGS), x1 + 2.5, yy - 3.0 + 6.0 * j, yaw=90.0 + rng.uniform(-12, 12), z=FZ + 14.0 + 9.0 * j + rng.choice((0.0, 6.0)), tag='kiosk_rackmag', layer='plat_places')
    keep(x0 - 34.0, y0 - 6.0, x0, y1 + 2.0)
    keep(x1, y0 - 2.0, x1 + 12.0, y1)
    keep((x0 + x1) / 2.0 + 18.0, y0 - 40.0, (x0 + x1) / 2.0 + 44.0, y0 - 10.0)
    keep(x0 - 6.0, y0 - 42.0, x1 + 6.0, y0 - 8.0)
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
        F.place(m_, 'cp_disco_worn_subway_bench', xc, CY - 20.0, yaw=90.0, z=FZ, clip=True, layer='plat_places', id=nid('plat_bench'))    # faces the edge (-y)
        F.place(m_, 'cp_disco_worn_subway_bench', xc, CY + 20.0, yaw=270.0, z=FZ, clip=True, layer='plat_places', id=nid('plat_bench'))   # faces the wall (+y)
        keep(xc - 100.0, CY - 42.0, xc + 100.0, CY + 42.0)
        shadow(m, xc, CY, 214.0, 100.0, 0.0, 'bench')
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
    """papers only in drifts against objects (no single sheets in open floor): column feet, bench feet, bins, the kiosk, the north wall's foot; dark trash mixed in; the middle of the deck
    stays clean (scuff decals only); programmes trodden on the carpet are placed by carpet()"""
    rng = random.Random(1231)
    n = 0
    for x in (-1920.0, -1280.0, -768.0, 256.0, 1024.0, 1792.0):                                   # column feet: a small drift on one side
        n += scatter(x + rng.choice((-24.0, 24.0)), CY + rng.choice((-24.0, 24.0)), 4, 10.0, MIX, rng, 'colfoot', r_free=6.0)
    for x, y in ((-2048.0, 2318.0), (-1024.0, 2318.0), (64.0, 2318.0), (1300.0, 2318.0), (-1100.0, 1938.0), (-1100.0, 2062.0), (640.0, 1938.0), (640.0, 2062.0)):   # bench feet
        n += scatter(x + rng.uniform(-50, 50), y, 3, 12.0, MIX, rng, 'benchfoot', r_free=6.0)
    for bx in (-1890.0, -1250.0, 1050.0):                                                           # at the bins
        n += scatter(bx + 16.0, 1946.0, 3, 10.0, DARK + DIRTY, rng, 'binfoot', r_free=6.0)
    for bx in (-2048.0, -1024.0, 64.0, 1300.0):
        shadow(m, bx, 2350.0, 210.0, 58.0, 0.0, 'bench')
    shadow(m, -1030.0, 2343.0, 60.0, 50.0, 0.0, 'gift')
    place('iw7_foliage_flower_bouquet_jar_01', -1052.0, 2345.0, yaw=75.0, z=FZ, tag='bouquet')       # one dropped bouquet and two gifts half under the benches at the wall
    place('toy_gift_wrap_02', -1000.0, 2342.0, yaw=20.0, z=FZ + 6.0, angles=[0.0, 20.0, 90.0], tag='gift')     # one gift lying on its side under the bench
    place('construction_hardhat', -330.0, 2380.0, yaw=30.0, z=FZ, tag='hat')
    for cx, cy in ((-2200.0, 2374.0), (-1700.0, 2378.0), (-1400.0, 2378.0), (-1090.0, 2376.0), (-880.0, 2378.0), (-60.0, 2378.0), (520.0, 2378.0), (1700.0, 2378.0)):   # the north wall's foot: drifts
        n += scatter(cx, cy, 4, 14.0, MIX, rng, 'northdrift', ok=lambda x, y: inside_deck(x, y) and y > 2352.0, stretch=0.4, r_free=8.0)
    n += scatter(-1600.0, 1920.0, 3, 16.0, DIRTY + CUPS, rng, 'kiosk_front', r_free=6.0)
    place('food_trash_bag_chips_01', -1528.0, 1950.0, yaw=40.0, z=FZ, tag='kiosk_side_bag')             # at the kiosk
    n += scatter(-1690.0, 2040.0, 3, 10.0, MIX, rng, 'kiosk_west', r_free=4.0)
    n += scatter(-1600.0, 2060.0, 3, 14.0, DIRTY + DARK, rng, 'kiosk_back', r_free=6.0)
    n += scatter(-2300.0, 2340.0, 4, 24.0, MIX, rng, 'corner', ok=lambda x, y: inside_deck(x, y) and y > 2300.0)
    n += scatter(-1850.0, 1812.0, 3, 20.0, DIRTY + DARK, rng, 'wellapproach', r_free=6.0)
    n += scatter(-2300.0, 1800.0, 3, 20.0, DIRTY + DARK, rng, 'westend', r_free=6.0)
    for mdl, x, y, yaw in (('clothing_jumpsuit_ground_tangled_dirty', -1150.0, 2020.0, 20.0), ('misc_duffelbag_01', -1055.0, 1980.0, 70.0), ('misc_luxury_bag_01', 700.0, 2020.0, 100.0)):   # a dropped coat and bags on the benches
        place(mdl, x, y, yaw=yaw, z=Z0 + 40.0, tag='bench_item')
        n += 1
    F.place(m_, 'street_trashcan_metal_old_iw6_havok', -980.0, 1985.0, yaw=30.0, z=FZ, clip=True, layer='plat_places', id=nid('plat_bin'))        # a bin at the bench's end
    keep(-1004.0, 1960.0, -956.0, 2010.0)
    n += scatter(-975.0, 1950.0, 3, 10.0, DARK + DIRTY, rng, 'binfoot2', r_free=4.0)
    F.place(m_, 'cp_disco_street_news_vending_01', -1216.0, 2034.0, yaw=90.0, z=FZ, clip=True, layer='plat_places', id=nid('plat_vend'))       # at the bench's far end
    place('clothing_jumpsuit_ground_tangled_dirty', -1100.0, 2062.0, yaw=130.0, z=FZ, scale=0.7, tag='coat_floor')
    keep(-1236.0, 2016.0, -1196.0, 2052.0)
    e = 0                                                                                          # east deck (the train side)
    for x, y, mdl in ((985.0, 1665.0, 'misc_luxury_bag_01'), (1010.0, 1650.0, 'misc_luxury_bag_02'), (1280.0, 1672.0, 'misc_luxury_bag_03'), (1560.0, 1660.0, 'p7_debris_clothing_tshirts_02')):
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
    for tag, mat, x, y, z, nrm, sz in (('kiosk_n_dirt', 'w/dirt_water_stain_01', -1600.0, 2040.0, -270.0, (0, 1, 0), (80.0, 36.0)), ('kiosk_n_rust', 'w/stain_leak_rust_01_dec', -1575.0, 2040.0, -255.0, (0, 1, 0), (28.0, 40.0)),
                                       ('kiosk_n_wet', 'w/dirt_water_stain_01', -1628.0, 2040.0, -295.0, (0, 1, 0), (50.0, 26.0)), ('kiosk_e_dirt', 'w/dirt_water_stain_01', -1540.0, 2000.0, -280.0, (1, 0, 0), (64.0, 36.0))):
        B.decal(m, material=mat, at=(x, y, z), normal=nrm, size=sz, layer='plat_dress', id=nid('pd_dec_' + tag))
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
    for k, x in enumerate((-1700.0, -1100.0, -2050.0, -500.0)):                                                  # (K1, 3 Dec 2026: ballast 3 and 4 for the bible's 14 in the west half) ballast: a heap of ballast and rubble 90 behind the spawn, against the far wall
        for dx, dy, yw, sc in ((-8.0, 1226.0, 130.0, 2.0), (22.0, 1222.0, 10.0, 1.8), (-44.0, 1234.0, 70.0, 1.5), (46.0, 1236.0, 200.0, 1.6), (6.0, 1240.0, 300.0, 1.2)):
            place('debris_concrete_rubble_sm_11', x + dx, dy, yaw=yw + 40.0 * k, z=PIT, scale=sc, tag='ballast_rubble', layer='plat_gameplay')
        ids.append(B.spawner(m, (x, 1300.0, PIT), 90.0, layer='plat_gameplay', id='plat_spawn_ballast_%d' % (k + 1)))
    # CH1 (3 Dec 2026): the pit's only climb-outs are the wells (x -2112..-1904 and 1904..2112), so the zombies of the heap at x -500 walked about 1,900 units and were culled at 45 s
    # before they reached the deck. A short flight on the pit's north wall beside that heap: from the pit ledge (z -368, y 1472) to the deck (z -320, y 1568), 6 x (8 x 16)
    B.stair(m, (-500.0, 1472.0, -368.0), 90.0, 6, 8.0, 16.0, MAT['concrete'], width=128.0, name='plat_pit_climb_4', layer='plat_gameplay', id='plat_pit_climb_4')
    # the tunnel's dark: inside platform_a just east of the tunnel's door frame (x -2400); cables hang at the frame, rubble at its foot; the dark is the tunnel itself
    for k, yy in enumerate((1466.0, 1512.0)):
        place('hanging_wires_01_multicolored', -2390.0, yy, yaw=0.0, z=-330.0, tag='tunnel_wires', layer='plat_gameplay')
    place('debris_concrete_rubble_sm_11', -2380.0, 1440.0, yaw=60.0, z=PIT, scale=1.4, tag='tunnel_rubble', layer='plat_gameplay')
    place('debris_concrete_rubble_sm_11', -2376.0, 1546.0, yaw=200.0, z=PIT, scale=1.2, tag='tunnel_rubble', layer='plat_gameplay')
    ids.append(B.spawner(m, (-2360.0, 1488.0, -368.0), 0.0, layer='plat_gameplay', id='plat_spawn_tunnel'))
    # two wall vents on the north wall: the grille on the wall, the floor point 48 out on the nav (the base benches' clip boxes are at x -2144..-1952 and -1120..-928)
    for k, x in enumerate((-2190.0, -1450.0, -2300.0, -250.0)):                                              # (K1, 3 Dec 2026: vents 3 and 4, the bible's 14)
        zb, zt = Z0 + 6.0, Z0 + 46.0
        S.add(MAT['black'], P.bevel_box(x - 34.0, NORTH - 2.4, zb - 3.0, x + 34.0, NORTH, zt + 3.0, c=0.4, top=0.4))
        S.add(MAT['vent'], P.quad((x - 30.0, NORTH - 2.6, zb), (x + 30.0, NORTH - 2.6, zb), (x + 30.0, NORTH - 2.6, zt), (x - 30.0, NORTH - 2.6, zt)))
        for xx in (x - 31.0, x + 31.0):
            S.add(MAT['steel'], P.box(xx - 1.0, NORTH - 3.2, zb - 3.0, xx + 1.0, NORTH - 2.4, zt + 3.0))
        ids.append(B.spawner(m, (x, 2352.0, Z0), 270.0, kind='wall', layer='plat_gameplay', id='plat_spawn_vent_%d' % (k + 1)))
        keep(x - 60.0, 2290.0, x + 60.0, 2400.0)
    # behind the kiosk: a floor grate (stock grate_catwalk_metal_02) with the ground spawner on it. The ceiling kind could not be shipped: the document check says ZOMBIE_STOPS at origin z -192
    # (it does not model the drop), so the fallback of the lead is shipped
    place('grate_catwalk_metal_02', -1600.0, 2120.0, yaw=90.0, z=FZ - 6.0, tag='kiosk_grate', layer='plat_gameplay')
    place('p7_debris_asphalt_and_dirt_pile', -1640.0, 2150.0, yaw=20.0, z=FZ, scale=0.5, tag='grate_dirt', layer='plat_gameplay')
    ids.append(B.spawner(m, (-1600.0, 2120.0, Z0), 270.0, layer='plat_gameplay', id='plat_spawn_kiosk_grate'))
    HB.put_soup(m, S, 'plat_spawn_src', 'plat_gameplay')
    for x in (-1700.0, -1100.0, -2050.0, -500.0):
        keep(x - 52.0, 1248.0, x + 52.0, 1352.0)
    REPORT['spawners'] = {'added': len(ids), 'ids': ids, 'vent_x_shift': 'brief x -2140 and -1000 stand inside the base benches clip boxes: grilles at -2190 and -880'}


# ================================================================================================ the gala that stopped (31 Dec 1984, 23:47)
CZ = FZ + 0.5                                            # the carpet's top over P1's deck
RED, RED_DARK, BRASS = 'w/plastic_wall_plain_red_01', 'w/iwz_panel_dark_red', 'w/metal_bare_bronze_01'
CARPET = [(-436.0, 1760.0, -364.0, 2392.0), (-436.0, 1760.0, 386.0, 1830.0), (314.0, 1612.0, 386.0, 1830.0)]       # arch foot south, east along the train, south to car 1's door bay
F.PARTS.setdefault('ctl_light_spotlight_generator_on', {'mins': [-17.2, -32.1, 0.1], 'maxs': [17.1, 26.0, 121.5]})
F.PARTS.setdefault('zmb_bucket_01', {'mins': [-6.5, -6.9, 0.0], 'maxs': [6.5, 6.9, 13.1]})
F.PARTS.setdefault('cp_town_studiolight_stand', {'mins': [-15.8, -14.5, 0.0], 'maxs': [15.8, 14.4, 71.9]})
F.PARTS.setdefault('p7_table_oriental_wood_01', {'mins': [-18.0, -35.5, 0.0], 'maxs': [18.0, 35.5, 39.7]})
F.PARTS.setdefault('cp_disco_mic_stand_tall', {'mins': [-4.9, -4.9, 0.0], 'maxs': [4.9, 4.9, 65.4]})


def carpet(m):
    """the red runner: thin render-only mesh (a stock red fabric material, dark worn edges, a brass line), with trodden programmes and scuff decals on it"""
    S = P.Soup()
    for x0, y0, x1, y1 in CARPET:
        S.add(RED, P.bevel_box(x0, y0, CZ - 0.5, x1, y1, CZ, c=0.15, top=0.15))
        if x1 - x0 < y1 - y0:                                              # a long leg along y: borders along x
            for xa, xb in ((x0, x0 + 4.0), (x1 - 4.0, x1)):
                S.add(RED_DARK, P.box(xa, y0, CZ, xb, y1, CZ + 0.15))
            for xa in (x0 + 6.5, x1 - 7.7):
                S.add(BRASS, P.box(xa, y0, CZ, xa + 1.2, y1, CZ + 0.2))
        else:
            for ya, yb in ((y0, y0 + 4.0), (y1 - 4.0, y1)):
                S.add(RED_DARK, P.box(x0, ya, CZ, x1, yb, CZ + 0.15))
            for ya in (y0 + 6.5, y1 - 7.7):
                S.add(BRASS, P.box(x0, ya, CZ, x1, ya + 1.2, CZ + 0.2))
    HB.put_soup(m, S, 'plat_carpet', 'plat_places')
    rng = random.Random(1984)
    k = 0
    for i in range(9):                                                      # worn: scuff and dirt decals along the runner
        leg = CARPET[i % 3]
        along_y = leg[3] - leg[1] > leg[2] - leg[0]
        cx = (leg[0] + leg[2]) / 2.0 + (rng.uniform(-6, 6) if along_y else 0.0)
        cy = (leg[1] + leg[3]) / 2.0 + (0.0 if along_y else rng.uniform(-6, 6))
        if along_y:
            cy = rng.uniform(leg[1] + 70.0, leg[3] - 70.0)
        else:
            cx = rng.uniform(leg[0] + 70.0, leg[2] - 70.0)
        B.decal(m, material=('w/sov_scuff_marks_01', 'w/dirt_water_stain_01')[i % 2], at=(cx, cy, CZ), normal=(0, 0, 1), size=(54.0, 34.0), rot=90.0 if along_y else 0.0,
                layer='plat_dress', id=nid('pd_dec_carpet'))
        k += 1
    for i in range(14):                                                     # programmes trodden on the carpet
        leg = CARPET[i % 3]
        x, y = rng.uniform(leg[0] + 14.0, leg[2] - 14.0), rng.uniform(leg[1] + 14.0, leg[3] - 14.0)
        place(rng.choice(DIRTY), x, y, yaw=rng.uniform(0, 360), z=CZ, tag='carpet_prog')
    for x0, y0, x1, y1 in CARPET:
        keep(x0 - 2.0, y0 - 2.0, x1 + 2.0, y1 + 2.0)
    REPORT['carpet'] = {'legs': CARPET, 'material': RED, 'z': CZ, 'decals': k, 'programmes': 14}


def stanchions(m):
    """brass queue poles with velvet rope lining the runner, five knocked over; stock queue_pole_iw6 and queue_pole_rope_b_iw6"""
    rng = random.Random(23)
    lines = []                                              # each line: list of (x, y), ropes join neighbours
    for x in (-446.0, -354.0):
        lines.append([(x, y) for y in (2340.0, 2220.0, 2100.0, 1980.0, 1860.0)])
    lines.append([(x, 1838.0) for x in (-300.0, -180.0, -60.0, 60.0, 180.0, 300.0)])
    lines.append([(x, 1752.0) for x in (-300.0, -180.0, -60.0, 60.0, 180.0, 300.0)])
    down = {(-446.0, 1980.0), (-354.0, 2220.0), (-60.0, 1838.0), (180.0, 1752.0), (-300.0, 1752.0)}
    n = 0
    for ln in lines:
        for i, (x, y) in enumerate(ln):
            if (x, y) in down:
                B.prop(m, 'queue_pole_iw6', (x, y, FZ + 6.6), angles=[90.0, rng.uniform(0, 360), 0.0], layer='plat_places', id=nid('pd_pole_down'))
                B.prop(m, 'queue_pole_rope_b_iw6', (x + 8.0, y + 8.0, FZ + 1.0), angles=[0.0, rng.uniform(0, 360), 0.0], scale=1.0, layer='plat_places', id=nid('pd_rope_down'))
            else:
                B.prop(m, 'queue_pole_iw6', (x, y, FZ), clip=[-6.6, -6.6, 0.0, 6.6, 6.6, 34.0], layer='plat_places', id=nid('pd_pole'))
            n += 1
        for (xa, ya), (xb, yb) in zip(ln, ln[1:]):
            if (xa, ya) in down or (xb, yb) in down:
                continue
            L = math.hypot(xb - xa, yb - ya)
            if abs(xb - xa) > abs(yb - ya):
                B.prop(m, 'queue_pole_rope_b_iw6', (min(xa, xb) + 3.0, ya, FZ + 31.0), yaw=0.0, scale=round((L - 6.0) / 44.0, 3), layer='plat_places', id=nid('pd_rope'))
            else:
                B.prop(m, 'queue_pole_rope_b_iw6', (xa, min(ya, yb) + 3.0, FZ + 31.0), yaw=90.0, scale=round((L - 6.0) / 44.0, 3), layer='plat_places', id=nid('pd_rope'))
            keep(min(xa, xb) - 8.0, min(ya, yb) - 8.0, max(xa, xb) + 8.0, max(ya, yb) + 8.0)
    REPORT['stanchions'] = {'poles': n, 'knocked_over': len(down)}


def seating(m):
    """two blocks of folding chairs facing the train (south) with an aisle, several thrown back, some fallen, two with coats"""
    rng = random.Random(47)
    n = 0
    fallen = {(1, 0), (1, 3), (0, 5), (0, 2), (1, 5)}
    coats = {(1, 4), (0, 3)}
    xs = [-300.0, -262.0, -224.0, -186.0, -148.0, -110.0]
    for r, y in enumerate((1870.0, 1955.0)):
        for c, x in enumerate(xs):
            yw = 270.0 + rng.uniform(-6, 6)
            if (r, c) in fallen:
                place('chair_folding_iw6', x + rng.uniform(-6, 6), y, yaw=rng.uniform(0, 360), z=FZ + 12.0, angles=[90.0, yw + 10.0, 0.0], tag='chair_fallen', layer='plat_places')
            elif rng.random() < 0.22:
                place('chair_folding_iw6', x, y - rng.uniform(4, 14), yaw=yw + rng.uniform(-35, 35), clip=34.0, tag='chair_back', layer='plat_places')
            else:
                place('chair_folding_iw6', x, y + rng.uniform(-3, 3), yaw=yw, clip=34.0, tag='chair', layer='plat_places')
            if (r, c) in coats:
                place('clothing_jumpsuit_ground_tangled_dirty', x, y, yaw=rng.uniform(0, 360), z=FZ + 19.0, scale=0.55, tag='chair_coat', layer='plat_places')
            n += 1
    keep(-318.0, 1852.0, -92.0, 1975.0)
    for x, y, a in ((20.0, 1930.0, 40.0), (70.0, 1960.0, 200.0)):                                  # two chairs thrown clear towards the lectern
        place('chair_folding_iw6', x, y, yaw=a, z=FZ + 12.0, angles=[90.0, a, 0.0], tag='chair_fallen', layer='plat_places')
    REPORT['seating'] = {'chairs': n + 2, 'fallen': len(fallen) + 2, 'coats': len(coats)}


def buffet(m):
    """a cloth-covered table pair with champagne, glasses and an ice bucket by the north wall, east of the arch"""
    for ty in (2240.0, 2316.0):
        F.place(m_, 'p7_table_oriental_wood_01', -130.0, ty, yaw=0.0, z=FZ, clip=40.0, layer='plat_places', id=nid('pd_table'))
        F.place(m_, 'ch_russian_table_cloth3', -130.0, ty + 0.5, yaw=90.0, z=FZ + 3.5, scale=0.93, layer='plat_places', id=nid('pd_cloth'))
    rng = random.Random(1231)
    for i in range(9):
        place('p7_glassware_wine_01', -130.0 + rng.uniform(-10, 10), 2210.0 + 8.0 * i + rng.uniform(-2, 2) + (4.0 if i > 4 else 0), z=FZ + 40.4, tag='glass', layer='plat_places')
    for i, y in enumerate((2236.0, 2268.0, 2300.0)):
        place('misc_bottle_wine_01', -130.0 + rng.uniform(-8, 8), y, z=FZ + 40.4, tag='bottle', layer='plat_places')
    place('zmb_bucket_01', -122.0, 2286.0, z=FZ + 40.4, tag='icebucket', layer='plat_places')
    place('misc_bottle_wine_01', -122.0, 2286.0, z=FZ + 48.0, tag='bucketbottle', layer='plat_places')
    place('p7_bottle_glass_wine_broken_01', -136.0, 2335.0, z=FZ, tag='broken', layer='plat_places')
    keep(-170.0, 2200.0, -90.0, 2352.0)
    REPORT['buffet'] = {'tables': 2, 'glasses': 9, 'bottles': 4, 'bucket': 1}


def podium_and_press(m):
    """an authored lectern (stock wood material) with a microphone, a stock mic stand, the film light on its stand aimed at the cab, luggage on a stock dolly and cases"""
    S = P.Soup()
    lx, ly = 130.0, 1900.0
    S.add('w/wood_antique_panel_trim_01', P.bevel_box(lx - 11.0, ly - 8.0, FZ, lx + 11.0, ly + 8.0, FZ + 34.0, c=0.5, top=0.5))
    S.add('w/wood_antique_flat_trim_darkbrown_01', P.bevel_box(lx - 13.0, ly - 10.0, FZ + 34.0, lx + 13.0, ly + 10.0, FZ + 37.0, c=0.6, top=0.6))
    S.add(BRASS, P.box(lx - 8.0, ly - 10.2, FZ + 18.0, lx + 8.0, ly - 9.8, FZ + 26.0))
    HB.put_soup(m, S, 'plat_lectern', 'plat_places')
    B.clip(m, [lx - 13.0, ly - 10.0, FZ, lx + 13.0, ly + 10.0, FZ + 37.0], layer='plat_places', id='plat_lectern_clip')
    place('cp_disco_microphone', lx, ly - 2.0, z=FZ + 41.0, yaw=270.0, tag='lectern_mic', layer='plat_places')
    place('cp_disco_mic_stand_tall', lx + 30.0, ly + 6.0, z=FZ, yaw=250.0, tag='mic_stand', layer='plat_places')
    keep(lx - 18.0, ly - 14.0, lx + 38.0, ly + 14.0)
    place('ctl_light_spotlight_generator_on', 10.0, 1862.0, yaw=24.0, z=FZ, clip=True, tag='film_light', layer='plat_places')          # a stock work-light tower with its generator, lamps facing -y turned to the cab
    place('ctl_light_spotlight_generator_on', 80.0, 1866.0, yaw=18.0, z=FZ, clip=True, tag='film_light', layer='plat_places')
    keep(-12.0, 1836.0, 100.0, 1890.0)
    F.place(m_, 'equipment_moving_dolly_01', 300.0, 1874.0, yaw=200.0, z=FZ, clip=True, layer='plat_places', id=nid('pd_dolly'))
    for dz, mdl, dx in ((8.0, 'misc_luxury_bag_02', -2.0), (30.0, 'misc_luxury_bag_01', 1.0), (50.0, 'misc_luxury_bag_03', 0.0)):
        place(mdl, 300.0 + dx, 1874.0, yaw=190.0, z=FZ + dz - 6.0, tag='dolly_bag', layer='plat_places')
    for x, y, mdl in ((372.0, 1920.0, 'misc_luxury_bag_01'), (352.0, 1930.0, 'misc_luxury_bag_02'), (300.0, 1935.0, 'cp_disco_equipment_duffle_bag_01'), (388.0, 1895.0, 'misc_luxury_bag_02')):
        place(mdl, x, y, yaw=random.Random(int(x)).uniform(0, 360), z=FZ, tag='cases', layer='plat_places')
    keep(270.0, 1855.0, 400.0, 1945.0)
    REPORT['press'] = {'lectern': [lx, ly], 'film_light': 'cp_town_studiolight_stand at (40, 1850)', 'dolly': 'equipment_moving_dolly_01 (330, 1900) + 3 bags + 4 cases'}


def east_run(m):
    """more mid-size pieces along the carpet's east run to car 1: a second buffet table pair, two coat racks, a stack of chairs, crates of champagne"""
    rng = random.Random(1984)
    for ty in (1975.0, 2050.0):
        F.place(m_, 'p7_table_oriental_wood_01', 205.0, ty, yaw=0.0, z=FZ, clip=40.0, layer='plat_places', id=nid('pd_table'))
        F.place(m_, 'ch_russian_table_cloth3', 205.0, ty + 0.5, yaw=90.0, z=FZ + 3.5, scale=0.93, layer='plat_places', id=nid('pd_cloth'))
    for i in range(10):
        place('p7_glassware_wine_01', 205.0 + rng.uniform(-9, 9), 1945.0 + 14.0 * i + rng.uniform(-3, 3), z=FZ + 40.4, tag='glass', layer='plat_places')
    for y in (1962.0, 2030.0, 2072.0):
        place('misc_bottle_wine_01', 205.0 + rng.uniform(-8, 8), y, z=FZ + 40.4, tag='bottle', layer='plat_places')
    place('zmb_bucket_01', 212.0, 2008.0, z=FZ + 40.4, tag='icebucket', layer='plat_places')
    keep(180.0, 1935.0, 232.0, 2090.0)
    S = P.Soup()
    for k, rx in enumerate((335.0, 372.0)):                                                      # coat racks: a pole on a cross base with arms, coats on two
        ry = 1985.0
        S.add('w/wood_antique_flat_trim_darkbrown_01', G.cylinder((rx, ry, FZ), (rx, ry, FZ + 66.0), 1.4, 8)[0])
        S.add('w/wood_antique_flat_trim_darkbrown_01', P.bevel_box(rx - 11.0, ry - 1.5, FZ, rx + 11.0, ry + 1.5, FZ + 2.0, c=0.3, top=0.3))
        S.add('w/wood_antique_flat_trim_darkbrown_01', P.bevel_box(rx - 1.5, ry - 11.0, FZ, rx + 1.5, ry + 11.0, FZ + 2.0, c=0.3, top=0.3))
        for ax, ay in ((-6.0, 0.0), (6.0, 0.0), (0.0, -6.0), (0.0, 6.0)):
            S.add(MAT['brass'], P.box(rx + ax - 0.5, ry + ay - 0.5, FZ + 62.0, rx + ax + 0.5, ry + ay + 0.5, FZ + 66.0))
        B.clip(m, [rx - 5.0, ry - 5.0, FZ, rx + 5.0, ry + 5.0, FZ + 66.0], layer='plat_places', id=nid('pd_rack_clip'))
        for j, (dx, yw) in enumerate(((-6.0, 90.0), (6.0, 90.0))):
            B.prop(m, 'me_hanging_clothes_sweater_brown', (rx + dx, ry, FZ + 12.0), yaw=yw + 90.0 * (j % 2), layer='plat_places', id=nid('pd_rack_coat'))
    HB.put_soup(m, S, 'plat_coatracks', 'plat_places')
    keep(318.0, 1968.0, 392.0, 2004.0)
    for lv in range(4):                                                                          # a stack of folding chairs (one on another)
        place('chair_folding_iw6', -40.0, 1905.0, yaw=270.0 + 6.0 * lv, z=FZ + 5.5 * lv, tag='chair_stack', layer='plat_places')
    B.clip(m, [-52.0, 1894.0, FZ, -28.0, 1916.0, FZ + 37.0], layer='plat_places', id='plat_chairstack_clip')
    keep(-56.0, 1890.0, -24.0, 1920.0)
    for k, (cx, cy) in enumerate(((120.0, 2030.0), (150.0, 2034.0))):                              # crates of champagne with bottles on top
        for lv in range(2 - k):
            place('crate_wood_iw6', cx, cy, yaw=rng.uniform(-8, 8), z=FZ + 16.0 * lv, tag='crate', layer='plat_places')
        for jj in range(3):
            place('misc_bottle_wine_01', cx - 6.0 + 6.0 * jj, cy, z=FZ + 16.0 * (2 - k) + 0.2, tag='crate_bottle', layer='plat_places')
    B.clip(m, [107.0, 2022.0, FZ, 163.0, 2044.0, FZ + 32.0], layer='plat_places', id='plat_crates_clip')
    keep(100.0, 2015.0, 170.0, 2050.0)
    REPORT['east_run'] = {'tables': 2, 'coat_racks': 2, 'chair_stack': 4, 'crates': 3}


def gala(m):
    east_run(m)
    carpet(m)
    stanchions(m)
    seating(m)
    buffet(m)
    podium_and_press(m)


# ================================================================================================ R3: where people dropped things when the night stopped
# integ check MODEL_NOT_BROUGHT (2 Dec 2026): the stroller (mp_fallen) and the wheelchair (mp_frontier) are in no kit dump, the compiler skipped them; stock cp_town models stand in
F.PARTS.setdefault('cp_town_chair_onwheels', {'mins': [-16.3, -13.8, 0.0], 'maxs': [13.8, 13.8, 43.8]})
F.PARTS.setdefault('shopping_cart_iw6', {'mins': [-18.5, -12.9, 0.07], 'maxs': [19.6, 12.9, 42.8]})
F.PARTS.setdefault('barrier_yellow_post_01', {'mins': [-3.6, -3.6, 0.0], 'maxs': [3.6, 3.6, 42.7]})
F.PARTS.setdefault('park_standing_light_on_white', {'mins': [-10.8, -10.8, 0.0], 'maxs': [10.8, 10.8, 115.9]})
F.PARTS.setdefault('com_janitor_bucket_mop_iw6', {'mins': [-9.5, -15.7, 0.02], 'maxs': [9.5, 12.0, 55.2]})
MAGS = ['com_magazine_english_single_03_dyn', 'com_magazine_english_single_01_dyn', 'com_office_book_red_flat', 'base_book_group_01a', 'newspaper_single_fn_01']


def shadow(m, x, y, sx, sy, rot=0.0, tag='shadow'):
    """a dark contact decal under a piece so that it does not hover on the dark floor"""
    if inside_deck(x, y, max(sx, sy) / 2.0):
        B.decal(m, material='w/asphalt_flooring_stain_01', at=(x, y, FZ), normal=(0, 0, 1), size=(sx, sy), rot=rot, layer='plat_dress', id=nid('pd_dec_' + tag))


def story(m):
    """story clusters of mid-size stock pieces at the places the camera frames showed bare floor; outside the edge walking line (y 1610..1700); small clips only on what stands"""
    rng = random.Random(4711)
    S = {}

    def put(model, x, y, yaw=None, z=FZ, scale=1.0, angles=None, clip=None, tag='story'):
        return place(model, x, y, yaw=rng.uniform(0, 360) if yaw is None else yaw, z=z, scale=scale, angles=angles, clip=clip, tag=tag, layer='plat_places')

    # C1 coats and handbags by the edge, column side (x -760, y 1750)
    put('clothing_jumpsuit_ground_tangled_dirty', -770.0, 1752.0, scale=0.7, tag='c1')
    put('misc_luxury_bag_01', -745.0, 1745.0, tag='c1')
    put('misc_luxury_bag_02', -792.0, 1762.0, tag='c1')
    put('misc_luxury_bag_02', -762.0, 1728.0, tag='c1')
    put('misc_luxury_bag_03', -730.0, 1768.0, tag='c1')
    put('p7_debris_clothing_pants_02', -800.0, 1738.0, tag='c1')
    put('p7_clothes_womens_crumpled_01_shirt', -750.0, 1770.0, tag='c1')
    put('construction_hardhat', -718.0, 1738.0, tag='c1_hat')
    for k in range(3):
        put(rng.choice(DIRTY), -760.0 + rng.uniform(-45, 45), 1750.0 + rng.uniform(-18, 22), tag='c1_prog')
    shadow(m, -765.0, 1750.0, 120.0, 70.0, 20.0)
    keep(-815.0, 1715.0, -705.0, 1785.0)
    # C2 an overturned stanchion line with its rope on the floor (x -1100, y 1745)
    for k, (x, y, a) in enumerate(((-1140.0, 1742.0, 80.0), (-1100.0, 1750.0, 100.0), (-1060.0, 1738.0, 70.0))):
        B.prop(m, 'queue_pole_iw6', (x, y, FZ + 6.6), angles=[90.0, a, 0.0], layer='plat_places', id=nid('pd_c2_pole'))
    for k, (x, y, a) in enumerate(((-1128.0, 1752.0, 10.0), (-1082.0, 1744.0, 350.0))):
        B.prop(m, 'queue_pole_rope_b_iw6', (x, y, FZ + 0.6), angles=[0.0, a, 90.0], layer='plat_places', id=nid('pd_c2_rope'))
    B.prop(m, 'queue_pole_iw6', (-1020.0, 1748.0, FZ), clip=[-6.6, -6.6, 0.0, 6.6, 6.6, 34.0], layer='plat_places', id=nid('pd_c2_pole_up'))
    put('cup_paper_open_iw6', -1110.0, 1762.0, tag='c2')
    put(rng.choice(DIRTY), -1090.0, 1735.0, tag='c2')
    shadow(m, -1100.0, 1746.0, 150.0, 40.0, 5.0)
    keep(-1160.0, 1725.0, -1000.0, 1775.0)
    # C3 the cleaner's bucket and mop with a wet-floor sign (no text of ours) and a spill (x -1450, y 1765)
    put('com_janitor_bucket_mop_iw6', -1452.0, 1766.0, yaw=210.0, clip=True, tag='c3')
    put('sign_wet_floor', -1420.0, 1752.0, yaw=15.0, clip=True, tag='c3_sign')
    put('zmb_bucket_01', -1480.0, 1778.0, tag='c3')
    B.decal(m, material='w/dirt_water_stain_01', at=(-1440.0, 1760.0, FZ), normal=(0, 0, 1), size=(110.0, 80.0), rot=30.0, layer='plat_dress', id=nid('pd_dec_c3'))
    keep(-1500.0, 1735.0, -1395.0, 1795.0)
    # C4 the band's gear at the arch (x -690, y 2300): drum kit, flight cases, crates, mic stand
    put('cp_disco_punk_drum_01', -700.0, 2296.0, yaw=270.0, tag='c4_drum')
    put('cp_disco_punk_drum_stool_01', -700.0, 2268.0, tag='c4')
    put('cp_disco_punk_drum_cymbol_01', -722.0, 2312.0, tag='c4')
    put('tool_cabinet_02_iw6', -750.0, 2336.0, yaw=0.0, clip=True, tag='c4_case')
    put('tool_cabinet_02_iw6', -690.0, 2350.0, yaw=0.0, clip=True, tag='c4_case')
    put('crate_wood_closed_iw6', -640.0, 2344.0, yaw=10.0, clip=True, tag='c4_crate')
    put('crate_wood_closed_iw6', -640.0, 2344.0, yaw=0.0, z=FZ + 16.0, tag='c4_crate')
    put('cp_disco_mic_stand_tall', -660.0, 2290.0, yaw=0.0, tag='c4')
    put('cp_disco_microphone', -600.0, 2300.0, tag='c4')
    shadow(m, -700.0, 2300.0, 160.0, 90.0, 0.0)
    keep(-775.0, 2255.0, -625.0, 2365.0)
    # C5 a pram and coats at the carpet's foot (x -300, y 2230)
    put('shopping_cart_iw6', -296.0, 2236.0, yaw=130.0, tag='c5_pram')
    put('clothing_jumpsuit_ground_tangled_dirty', -330.0, 2215.0, scale=0.7, tag='c5')
    put('misc_luxury_bag_01', -266.0, 2212.0, tag='c5')
    put('misc_luxury_bag_02', -300.0, 2262.0, tag='c5')
    for k in range(3):
        put(rng.choice(DIRTY), -300.0 + rng.uniform(-40, 40), 2235.0 + rng.uniform(-25, 25), tag='c5_prog')
    shadow(m, -298.0, 2236.0, 100.0, 70.0, 130.0)
    keep(-340.0, 2195.0, -255.0, 2275.0)
    # C6 luggage and a wheelchair on the east run's west end (x -680, y 1815)
    put('cp_town_chair_onwheels', -650.0, 1812.0, yaw=200.0, tag='c6_wheelchair')
    put('misc_luxury_bag_01', -700.0, 1800.0, tag='c6')
    put('misc_luxury_bag_03', -690.0, 1830.0, tag='c6')
    put('misc_luxury_bag_02', -610.0, 1840.0, tag='c6')
    put('p7_debris_clothing_tshirts_02', -668.0, 1790.0, tag='c6')
    shadow(m, -665.0, 1815.0, 140.0, 80.0, 0.0)
    keep(-720.0, 1780.0, -590.0, 1855.0)
    # C7 the west end: flight cases and crates by the tunnel frame, a hat
    put('crate_wood_closed_iw6', -2290.0, 1722.0, yaw=5.0, clip=True, tag='c7_crate')
    put('crate_wood_closed_iw6', -2262.0, 1718.0, yaw=350.0, clip=True, tag='c7_crate')
    put('crate_wood_closed_iw6', -2276.0, 1720.0, yaw=0.0, z=FZ + 16.0, tag='c7_crate')
    put('tool_cabinet_02_iw6', -2330.0, 1760.0, yaw=90.0, clip=True, tag='c7_case')
    put('construction_hardhat', -2240.0, 1745.0, tag='c7_hat')
    for k in range(3):
        put(rng.choice(DIRTY), -2270.0 + rng.uniform(-40, 40), 1735.0 + rng.uniform(-15, 25), tag='c7_prog')
    shadow(m, -2290.0, 1730.0, 150.0, 70.0, 0.0)
    keep(-2350.0, 1700.0, -2230.0, 1785.0)
    # C8 in front of the column-line bench (plat_across): coats, bags, a knocked bin with its spill (x -950, y 2190)
    put('clothing_jumpsuit_ground_tangled_dirty', -960.0, 2190.0, scale=0.7, tag='c8')
    put('misc_luxury_bag_02', -930.0, 2200.0, tag='c8')
    put('misc_luxury_bag_02', -985.0, 2176.0, tag='c8')
    B.prop(m, 'street_trashcan_metal_old_iw6_havok', (-905.0, 2172.0, FZ + 12.5), angles=[0.0, 70.0, 90.0], layer='plat_places', id=nid('pd_c8_bin'))
    for x, y, mdl in ((-880.0, 2190.0, 'food_trash_container_02_open'), (-870.0, 2165.0, 'food_trash_burger_box_01_open'), (-888.0, 2150.0, 'com_trashbag2_black')):
        put(mdl, x, y, tag='c8_spill')
    for k in range(3):
        put(rng.choice(DIRTY), -940.0 + rng.uniform(-50, 50), 2185.0 + rng.uniform(-20, 20), tag='c8_prog')
    shadow(m, -945.0, 2188.0, 120.0, 70.0, 0.0)
    keep(-1010.0, 2140.0, -855.0, 2225.0)
    # C9 more programmes and a hat at the stud's side
    put('construction_hardhat', -610.0, 1925.0, tag='c9_hat')
    for k in range(3):
        put(rng.choice(DIRTY), -610.0 + rng.uniform(-24, 24), 1935.0 + rng.uniform(-24, 24), tag='c9_prog')
    keep(-640.0, 1900.0, -575.0, 1965.0)
    REPORT['story'] = {'clusters': 9, 'pieces': ['coats/handbags', 'overturned stanchions + rope', 'mop bucket + wet-floor sign + spill', 'band gear (drum kit, cases, crates)', 'pram', 'wheelchair + luggage',
                                                 'west-end crates', 'knocked bin + coats', 'hats + programmes']}


def well_w(m):
    """well_w as a real stair into the track: hazard-striped lip (yellow/black stock paint), yellow barrier posts, a stock work lamp at the foot, debris on the steps. Render-only: its nav stays open."""
    Sp = P.Soup()
    Y, K = 'w/metal_painted_scratched_yellow', 'w/metal_painted_01_black'
    z = FZ + 0.08
    n = 0
    for k in range(26):                                                                       # the north lip, x -2112..-1904, 8 deep
        xa = -2112.0 + 8.0 * k
        Sp.add(Y if k % 2 == 0 else K, P.quad((xa, 1762.0, z), (xa + 8.0, 1762.0, z), (xa + 8.0, 1770.0, z), (xa, 1770.0, z)))
        n += 1
    for k in range(19):                                                                       # the top edge, y 1604..1760, 8 wide, on the deck next to the first step
        ya = 1608.0 + 8.0 * k
        Sp.add(Y if k % 2 == 0 else K, P.quad((-1904.0, ya, z), (-1896.0, ya, z), (-1896.0, ya + 8.0, z), (-1904.0, ya + 8.0, z)))
        n += 1
    HB.put_soup(m, Sp, 'plat_wellw_hazard', 'plat_places')
    for x in (-2090.0, -2010.0, -1930.0):
        B.prop(m, 'barrier_yellow_post_01', (x, 1780.0, FZ), layer='plat_places', id=nid('pd_wellw_post'))
    B.prop(m, 'park_standing_light_on_white', (-2130.0, 1588.0, PIT), layer='plat_places', id=nid('pd_wellw_lamp'))
    rng = random.Random(88)
    for k, mdl in ((0, 'debris_concrete_rubble_sm_11'), (1, 'com_debris_paper_iw6_01'), (2, 'cup_paper_open_iw6'), (3, 'com_debris_paper_iw6_02'), (4, 'food_trash_cigarettes'), (5, 'com_debris_paper_single_brn_iw6_03')):
        ztop = PIT + 10.667 * (k + 1) + 0.1                                                  # step k: x -2048 + 24 k .. + 24
        x = -2048.0 + 24.0 * k + 12.0 + rng.uniform(-3, 3)
        y = 1612.0 + rng.uniform(10.0, 130.0)
        place(mdl, x, y, yaw=rng.uniform(0, 360), z=ztop, tag='wellw_step', layer='plat_places')
    place('construction_hardhat', -2060.0, 1650.0, yaw=60.0, z=PIT + 0.1, tag='wellw_hat', layer='plat_places')
    place('debris_concrete_rubble_sm_11', -2090.0, 1690.0, yaw=200.0, z=PIT + 0.1, scale=0.8, tag='wellw_rubble', layer='plat_places')
    REPORT['well_w'] = {'hazard_segments': n, 'posts': 3, 'lamp': 'park_standing_light_on_white at (-2130, 1588, pit)', 'steps_debris': 6, 'nav': 'untouched (render only)'}


# ================================================================================================ cameras
CAMS = [('plat_kiosk', (-1600.0, 1830.0, -258.0), 90.0, 3.0),
        ('plat_clock', (-500.0, 2280.0, -258.0), 270.0, -5.0),
        ('plat_gala', (-800.0, 1800.0, -258.0), 352.0, 2.0)]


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


FLOORART = os.environ.get('PLAT_FLOOR_ART', r'C:\studio-data\sz\film\station\plat_b\floor\art')


def _blob_png(path, size=128):
    """a soft contact shadow: black, alpha 0.62 at the middle falling to 0 at the border (a squared cosine), shared by every contact decal"""
    from PIL import Image
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    px = im.load()
    c = (size - 1) / 2.0
    for y in range(size):
        for x in range(size):
            r = math.hypot(x - c, y - c) / c
            a = 0.0 if r >= 1.0 else (0.5 * (1.0 + math.cos(math.pi * r))) ** 1.4
            px[x, y] = (0, 0, 0, int(255 * 0.62 * a))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    return path


def contact(m):
    """B-floor: every prop that stands on the deck gets a soft dark contact decal under its footprint (the footprint from PARTS, rotated by its yaw), one shared picture.
    Skips what sits on something (z above the deck + 25), what hangs, what is flat (under 6 high) or tiny (under 9 across), the pit and the carpet's own wear."""
    img = _blob_png(os.path.join(FLOORART, 'contact_blob.png'))
    n = 0
    skipped = {'unknown_model': 0, 'not_on_deck': 0, 'small_or_flat': 0}
    done = set()
    for o in list(m.objects()):
        if o.get('kind') != 'prop':
            continue
        model = o.get('model')
        p = F.PARTS.get(model)
        if not p:
            skipped['unknown_model'] += 1
            continue
        ox, oy, oz = o['origin']
        if not (Z0 - 3.0 <= oz <= FZ + 8.0) or not (1604.0 <= oy <= 2398.0 and -2398.0 <= ox <= 2398.0):
            skipped['not_on_deck'] += 1
            continue
        sc = o.get('scale') or 1.0
        mins, maxs = [v * sc for v in p['mins']], [v * sc for v in p['maxs']]
        yaw = (o.get('angles') or [0.0, 0.0, 0.0])[1]
        dx0, dx1, dy0, dy1 = HD._rot(mins, maxs, yaw)
        w, d = dx1 - dx0, dy1 - dy0
        if maxs[2] - mins[2] < 6.0 or max(w, d) < 9.0 or max(w, d) > 400.0:
            skipped['small_or_flat'] += 1
            continue
        cx, cy = ox + (dx0 + dx1) / 2.0, oy + (dy0 + dy1) / 2.0
        key = (round(cx / 3.0), round(cy / 3.0), round(w / 3.0))
        if key in done:
            continue
        done.add(key)
        sw, sd = w * 1.45 + 8.0, d * 1.45 + 8.0
        while max(sw, sd) > 14.0 and not inside_deck(cx, cy, max(sw, sd) * 0.71):      # the blob must stay on the deck's face (DECAL_OVERHANG): shrink it, else drop it
            sw, sd = sw * 0.85, sd * 0.85
        if max(sw, sd) <= 14.0 and not inside_deck(cx, cy, max(sw, sd) * 0.71):
            skipped['not_on_deck'] += 1
            continue
        B.decal(m, image=img, at=(cx, cy, FZ), normal=(0, 0, 1), size=(sw, sd), layer='plat_dress', id=nid('pd_cs'), feather=0)
        n += 1
    REPORT['contact_shadows'] = {'decals': n, 'picture': 'contact_blob.png (shared)', 'skipped': skipped}
    return n


def floor_life(m):
    """B-floor: the floor band as stock has it (K1: 64 % blend, 32 % loose trash): grit and stain spots of 6 to 24 units, dense at the walls, the column feet, the coping and where
    people walk, plus small litter clusters in the same places. Decals carry the bulk (the platform's prop budget is 620; it stood at 487)."""
    rng = random.Random(8821)
    n = 0
    mats = ('w/asphalt_flooring_stain_01', 'w/asphalt_flooring_stain_01', 'w/dirt_water_stain_01', 'w/sov_scuff_marks_01')

    def spot(x, y, lo=7.0, hi=24.0, tag='grit'):
        nonlocal n
        s = rng.uniform(lo, hi)
        if not inside_deck(x, y, s / 2.0) or not free(x, y, 4.0):
            return
        B.decal(m, material=rng.choice(mats), at=(x, y, FZ), normal=(0, 0, 1), size=(s, s * rng.uniform(0.6, 1.0)), rot=rng.uniform(0, 360), layer='plat_dress', id=nid('pd_dec_' + tag))
        n += 1
    for _ in range(90):                                                         # the coping's dirt line: grit along y 1606..1650
        spot(rng.uniform(-2380, 2380), rng.uniform(1608.0, 1650.0), tag='kerbgrit')
    for _ in range(80):                                                         # the north wall's foot
        spot(rng.uniform(-2380, 2380), rng.uniform(2330.0, 2392.0), 8.0, 30.0, 'wallgrit')
    for x in (-1920.0, -1280.0, -768.0, 256.0, 1024.0, 1792.0):                 # the column feet
        for _ in range(9):
            spot(x + rng.gauss(0, 34), CY + rng.gauss(0, 34), 8.0, 26.0, 'colgrit')
    for _ in range(110):                                                        # the open floor: a speckle, thicker along the walking lines
        if rng.random() < 0.5:
            spot(rng.uniform(-2380, 2380), rng.uniform(1700.0, 2330.0), 6.0, 16.0, 'speck')
        else:
            t = rng.random()
            spot(-500.0 + 170.0 * t + rng.gauss(0, 60), 2380.0 - 700.0 * t + rng.gauss(0, 30), 6.0, 18.0, 'speck')
    k = 0
    for cx, cy, sp in ((-2300.0, 1700.0, 40.0), (-1500.0, 1650.0, 30.0), (-300.0, 1640.0, 30.0), (600.0, 1650.0, 40.0), (1500.0, 1640.0, 40.0), (2300.0, 1700.0, 40.0),
                       (-2300.0, 2300.0, 30.0), (-900.0, 2370.0, 30.0), (400.0, 2370.0, 30.0), (1200.0, 2370.0, 40.0), (2300.0, 2250.0, 30.0), (-1100.0, 1800.0, 40.0), (900.0, 1800.0, 40.0),
                       (1800.0, 1950.0, 30.0), (-1700.0, 2150.0, 40.0), (0.0, 2050.0, 40.0)):
        k += scatter(cx, cy, 4, sp, MIX + DIRTY, rng, 'floorlitter', r_free=6.0)
    REPORT['floor_life'] = {'grit_decals': n, 'litter_props': k}
    return n + k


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
    gala(m)
    story(m)
    well_w(m)
    m.use('plat_dress')
    nl = litter(m)
    npit = pit(m)
    nd = decals(m)
    floor_life(m)
    import plat_density
    REPORT['density'] = plat_density.build(m, sys.modules[__name__])
    contact(m)
    kinds = {}
    for o in m.objects():
        if str(o.get('id', '')).startswith(('plat_kiosk', 'plat_clock', 'plat_zero', 'plat_bench', 'plat_map', 'plat_adcase', 'plat_loud', 'plat_emerg', 'plat_wellgate', 'plat_bin',
                                              'plat_spawn', 'plat_pit', 'pd_', 'plat_kiosk', 'plat_clock', 'plat_rods')):
            kinds[o['kind']] = kinds.get(o['kind'], 0) + 1
    REPORT['counts'] = kinds
    return {'layers': ['plat_places', 'plat_dress', 'plat_gameplay'], 'report': REPORT}
