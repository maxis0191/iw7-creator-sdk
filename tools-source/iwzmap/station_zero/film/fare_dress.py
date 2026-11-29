r"""fare_dress: the Fare Hall's dressing and light (worker F1, 29 Nov 2026). Called by fare_hall.build; F is the fare_hall module.

Light (docs L2-LIGHTING section 1: stock lights a place with few narrow, shadow casting engine spots over a dark ceiling; pools with dark between):
  14 hung tubes over the nave and the annex, narrow cones straight down (20 / 44), engine lights with their bounce baked, a third failing, 7 dead tubes between
  the board's three amber washes, each token booth's lamp and its spill out of the glass, the cold light from the boarded entrance, the red ON AIR lamp, three red
  emergency lamps, three exit signs, two stage spots over the band, candle glow on the banquet, sconces on the west wall.
Dressing: wall furniture (fuse boxes, panels, vents, speakers, clocks, poster cases), the commuters' furniture (benches, phone booths, news boxes, bins, lockers),
the gala's litter, cables through the ceiling, all from the donor kits' stock models.
"""
import math
import os
import random
import types

from studio import build as B

import hall_dress as HD
import hall_dress_r9 as R9

AA = types.SimpleNamespace(YS=3200.0, XW=-1200.0, XE=984.0)
REPORT = {}


def key(m, ids, intensity, radius=380.0, inner=20.0, outer=44.0, d=(0.0, 0.0, -1.0), shadows=True, color=None):
    """turn the lights of a fixture into a narrow engine spot with its bounce baked (the L2 design)"""
    for lid in ids[1:]:
        kw = dict(type='spot', dir=list(d), inner=inner, outer=outer, radius=radius, intensity=round(intensity, 3), runtime=True, bake='bounce')
        if shadows:
            kw['shadows'] = True
        if color:
            kw['color'] = list(color)
        m.update(lid, **kw)


def spot(m, id, at, target, color, intensity, radius=380.0, inner=20.0, outer=44.0, shadows=True):
    d = [target[i] - at[i] for i in range(3)]
    ln = math.sqrt(sum(c * c for c in d))
    B.light(m, at, color=color, radius=radius, intensity=intensity, group='emergency', type='spot', dir=[round(c / ln, 4) for c in d], inner=inner, outer=outer, runtime=True,
            bake='bounce', shadows=True if shadows else None, layer='fare_lights', id=id)


def lights(F, m):
    m.use('fare_lights')
    g = dict(group='emergency', layer='fare_lights')
    n = 0
    live = [(-1008, 3860, 1.0), (-720, 3860, 0.35), (-432, 3860, 1.0), (-144, 3860, 0.85), (144, 3860, 1.0), (432, 3860, 0.35), 
            (-560, 3380, 1.0), (-100, 3380, 0.8), (350, 3380, 1.0), (800, 3380, 0.35), (-240, 4380, 1.0), (640, 4380, 0.8), (880, 4380, 1.0),
            (-1000, 3560, 0.9), (-720, 4010, 1.0), (-432, 4010, 0.8), (-144, 4010, 1.0), (144, 4010, 0.9), (432, 4140, 0.6), (-1008, 4180, 1.0), (-432, 3700, 1.0), (144, 3700, 0.8)]
    def inbay(x, y):
        return F.BAY[0] < x < F.BAY[2] and F.BAY[1] < y < F.BAY[3]
    live = [(x, y, f) for (x, y, f) in live if not (inbay(x, y) and False)]
    bay_tubes = [(-360, 3480, 1.0), (-100, 3480, 0.8), (150, 3480, 1.0), (-360, 3700, 0.9), (-100, 3700, 1.0), (330, 3700, 0.7), (-360, 4020, 1.0), (330, 4020, 0.9), (-100, 4020, 0.8),
                 (-360, 4340, 0.9), (-100, 4340, 1.0), (150, 4340, 0.6)]
    allt = [t for t in live if not inbay(t[0], t[1])] + bay_tubes
    for k, (x, y, f) in enumerate(allt):
        hung = inbay(x, y)
        z = 330.0 if hung else F.BEAM[0]
        ids = B.fixture(m, 'ceiling_tube', (x, y, z), 0.0 if k % 2 else 90.0, bake='baked', id='fare_tube_%d' % k, **g)
        key(m, ids, 0.36 * f)
        if hung:                                    # two rods from the tube up to the coffered ceiling
            for dx in (-40.0, 40.0):
                F.rbox([x + dx - 0.5 if k % 2 == 0 else x - 0.5, y - 0.5 if k % 2 == 0 else y + dx - 0.5, z, x + dx + 0.5 if k % 2 == 0 else x + 0.5, y + 0.5 if k % 2 == 0 else y + dx + 0.5, F.RZ], F.MAT['trim'])
        n += 1
    for k, (x, y) in enumerate([(x, y) for y in (3330, 3700, 4020, 4400) for x in (-1050, -770, -480, -190, 100, 390, 680, 960) if (x + y) % 3 != 0][:26]):        # the dead tubes
        hung = inbay(x, y)
        B.prop(m, ('me_lightfluohang_damaged', 'me_lightfluohang', 'me_lightfluohang_onebulb')[k % 3], (x, y, 330.0 if hung else F.BEAM[0] + 0.5), yaw=90.0 * (k % 2), layer='fare_lights', id='fare_deadtube_%d' % k)
    # F7 (review 12: flat, even light, no focal point): the fixtureless coffer pools and the cove spots of F5 are gone (every light has a visible source now); the light is in the places the story is:
    # the board over the gates, the booths' windows, the pendants over the banquet, the stage's footlights and lamps, between them real shade.
    # F8 (review 13: F7 lost the floor pools, floor_ps 9 -> 5.5): the 14 narrow shadowed floor pools of F5 / F6 (20 / 40 cones, 0.34) are back, each now under a visible source: a stock ceiling spotlight
    # model hung from the coffer at the pool's origin (the spot starts 18 below it)
    for k, (x, y) in enumerate(((-330.0, 3480.0), (-110.0, 3480.0), (340.0, 3480.0), (-330.0, 3700.0), (-110.0, 3700.0), (340.0, 3700.0), (-330.0, 4060.0), (-110.0, 4060.0), (340.0, 4060.0),
                                (-330.0, 4300.0), (-110.0, 4300.0), (340.0, 4300.0), (30.0, 3720.0), (30.0, 4040.0))):
        B.prop(m, 'light_interior_ceiling_spotlight_01_on', (x, y, F.RZ), yaw=90.0 * (k % 2), layer='fare_lights', id='fare_pool_lamp_%d' % k)
        spot(m, 'fare_pool_%d' % k, (x, y, F.RZ - 18.0), (x, y, 0.0), (1.0, 0.92, 0.78), 0.34, radius=520.0, inner=20.0, outer=40.0)
        n += 1
    for k, (px_, y) in enumerate(((700.0, 3520.0), (712.0, 3690.0), (750.0, 3830.0), (718.0, 4030.0))):                               # pendants over the banquet table: a lamp model on its cord and the spot under it (20 / 40, shadowed)
        B.prop(m, 'light_interior_hanging_ceiling_lamp_01_on', (px_, y, F.BEAM[0]), yaw=0.0, layer='fare_lights', id='fare_pendant_banq_%d' % k)
        spot(m, 'fare_pendant_banq_light_%d' % k, (px_, y, 266.0), (px_, y, 40.0), (1.0, 0.82, 0.55), 0.35, radius=420.0, inner=30.0, outer=60.0)
        n += 1
    # F9: F6's cove light again: warm spots on the ledge of the raised bay aimed up at the coffers (the lit strip on the ledge is their source)
    bx0, by0, bx1, by1 = F.BAY
    for k, (x, y) in enumerate(((bx0 + 40, 3700.0), (bx0 + 40, 4150.0), (bx1 - 40, 3700.0), (bx1 - 40, 4150.0), (-300.0, by0 + 40), (100.0, by0 + 40), (-300.0, by1 - 40), (100.0, by1 - 40))):
        spot(m, 'fare_cove_%d' % k, (x, y, 360.0), (x * 0.8, 3910.0 + (y - 3910.0) * 0.5, F.RZ), (1.0, 0.84, 0.6), 0.03, radius=260.0, inner=30.0, outer=65.0, shadows=False)
        n += 1
    # the board's amber wash on the gates and the floor before it
    cx, fy, z0, z1 = F.BOARD
    # F6: the amber floor wash of the board drew an orange cone in the volumetric fog seen from the entrance (the "fire" of reviews 10 and 11, found by the vision A/B frames): one weak wash, aimed down at the floor in front of the board, no cone toward the camera
    spot(m, 'fare_board_wash_0', (cx, fy - 6.0, z0 - 12.0), (cx, fy + 40.0, 0.0), (1.0, 0.7, 0.3), 0.16, radius=240.0, inner=16.0, outer=34.0, shadows=False)
    n += 1
    # the wall around the board: a warm amber wash on the tile behind it (two spots from over the board, aimed at the wall), and a wash on the gates' header
    for k, dx in enumerate((-90.0, 90.0)):
        B.prop(m, 'light_interior_ceiling_spotlight_01_on', (cx + dx, fy - 30.0, F.BEAM[0]), yaw=0.0, layer='fare_lights', id='fare_board_wall_body_%d' % k)      # F9: a body for every light seen in the frames
        spot(m, 'fare_board_wall_%d' % k, (cx + dx, fy - 30.0, z1 + 14.0), (cx + dx, F.YS + 1.0, 190.0), (1.0, 0.7, 0.32), 0.3, radius=240.0, inner=30.0, outer=62.0, shadows=False)
        n += 1
    # wall washes (F2 point 6: floor_map measured wall / floor 0.29): narrow warm spots from the beams grazing the tile, so the walls carry light and the ceiling stays dark
    for k, (x, y, tx, ty) in enumerate(((-1000.0, 3330.0, -1000.0, F.YS), (150.0, 3330.0, 150.0, F.YS), (800.0, 3330.0, 800.0, F.YS), (-820.0, 4500.0, -820.0, F.YN), (600.0, 4500.0, 600.0, F.YN),
                                        (-1120.0, 3600.0, F.XW, 3600.0), (-1120.0, 4300.0, F.XW, 4300.0), (930.0, 3400.0, F.XE, 3400.0))):
        B.prop(m, 'light_interior_ceiling_spotlight_01_on', (x, y, 313.0), yaw=90.0, layer='fare_lights', id='fare_wallwash_body_%d' % k)
        spot(m, 'fare_wallwash_%d' % k, (x, y, 296.0), (tx, ty, 150.0), (1.0, 0.86, 0.66), 0.16, radius=300.0, inner=26.0, outer=58.0, shadows=False)
        n += 1
    # token booths: the desk lamp inside, the spill out through the glass, a wash on the sign
    for tag, k in F.KIOSKS.items():
        ix = (k['x0'] + k['x1']) / 2.0
        B.fixture(m, 'desk_lamp', (((k['x1'] - 32.0) if tag == 'w' else (k['x0'] + 32.0)), 4496.0, 35.0), 0.0, bake='baked', intensity=0.7, radius=0.8, id='fare_lamp_booth_%s' % tag, **g)
        spot(m, 'fare_booth_spill_%s' % tag, (ix, 4420.0, 100.0), (ix, 4150.0, 20.0), (1.0, 0.78, 0.45), 0.9, radius=480.0, inner=24.0, outer=52.0, shadows=False)
        spot(m, 'fare_booth_sign_%s' % tag, (ix, 4330.0, 262.0), (ix, 4380.0, 192.0), (1.0, 0.8, 0.5), 0.2, radius=160.0, inner=22.0, outer=48.0, shadows=False)
        ids = B.fixture(m, 'pendant_warm', (ix, 4490.0, 176.0), 0.0, bake='baked', id='fare_pendant_booth_%s' % tag, **g)
        key(m, ids, 0.5, radius=240.0, inner=30.0, outer=70.0, shadows=False)
        n += 4
    # the boarded entrance: cold light from the stair beyond, thrown down the hall
    spot(m, 'fare_d1_cold', (-96.0, F.YN - 12.0, 230.0), (-96.0, 4150.0, 0.0), (0.72, 0.86, 1.0), 0.32, radius=620.0, inner=24.0, outer=54.0)
    B.fixture(m, 'wall_lantern', (-330.0, F.YN - 0.5, 200.0), 270.0, bake='baked', intensity=0.5, radius=0.8, id='fare_d1_lantern_w', **g)
    B.fixture(m, 'wall_lantern', (138.0, F.YN - 0.5, 200.0), 270.0, bake='baked', intensity=0.5, radius=0.8, id='fare_d1_lantern_e', **g)
    n += 3
    # ON AIR, Lost Property, the police door
    spot(m, 'fare_ann_inside', (F.XE + 70.0, 4000.0, 252.0), (F.XE + 40.0, 4000.0, 150.0), (1.0, 0.82, 0.62), 0.9, radius=180.0, inner=34.0, outer=70.0, shadows=False)
    n += 1
    spot(m, 'fare_onair_red', (F.XE - 10.0, 4000.0, 268.0), (F.XE - 200.0, 4000.0, 190.0), (1.0, 0.1, 0.05), 0.6, radius=300.0, inner=26.0, outer=58.0, shadows=False)
    spot(m, 'fare_lp_wash', (-900.0, 4470.0, 262.0), (-900.0, 4540.0, 120.0), (1.0, 0.88, 0.7), 0.1, radius=200.0, inner=34.0, outer=75.0, shadows=False)
    spot(m, 'fare_d5_wash', (F.XE - 40.0, 3796.0, 262.0), (F.XE - 4.0, 3796.0, 150.0), (1.0, 0.9, 0.75), 0.14, radius=220.0, inner=30.0, outer=66.0, shadows=False)
    n += 3
    # emergency lamps (red) and exit signs
    for k, (x, y, f) in enumerate(((-600.0, F.YS + 0.5, 0.0), (F.XW + 1.0, 3304.0, 270.0), (F.XE - 0.5, 3600.0, 90.0))):
        B.fixture(m, 'emergency_wall', (x, y, 190.0), {0: 90.0, 270: 0.0, 90: 180.0}[int(f)] if False else (90.0 if k == 0 else 0.0 if k == 1 else 180.0), bake='baked', intensity=0.8, radius=1.0, id='fare_emerg_%d' % k, **g)
        n += 1
    for k, (x, y, yaw) in enumerate(((F.XW + 0.5, 3900.0, 0.0), (F.XW + 0.5, 3304.0, 0.0), (-400.0, F.YS + 0.5, 90.0))):
        B.fixture(m, 'exit_sign', (x, y, 238.0), yaw, bake='baked', intensity=0.8, radius=1.0, id='fare_exit_%d' % k, **g)
        n += 1
    # the band's two spots, the banquet's candle glow, the west wall's sconces
    for k, x in enumerate((700.0, 860.0)):
        ids = B.fixture(m, 'track_spot', (x, 3470.0, F.BEAM[0]), 0.0, bake='baked', id='fare_stage_spot_%d' % k, **g)
        key(m, ids, 0.7, radius=360.0, inner=14.0, outer=34.0, d=(0.0, -0.45, -0.9))
        n += 1
    for k, x in enumerate((760.0, 900.0)):                                              # the stage lamps over the front edge (their models are in fare_hall.band): warm light down on the stage
        spot(m, 'fare_stage_lamp_%d' % k, (x, 3446.0, 300.0), (x, 3350.0, 14.0), (1.0, 0.78, 0.5), 0.6, radius=380.0, inner=18.0, outer=38.0)
        n += 1
    for k, x in enumerate((700.0, 790.0, 880.0)):                                       # footlights on the riser's edge: a lamp model and a low warm spot up and back over the stage
        B.prop(m, 'light_interior_ceiling_spotlight_01_on', (x, 3426.0, 18.5), yaw=90.0, layer='fare_lights', id='fare_footlamp_%d' % k)
        spot(m, 'fare_footlight_%d' % k, (x, 3424.0, 17.0), (x, 3330.0, 70.0), (1.0, 0.72, 0.4), 0.3, radius=200.0, inner=22.0, outer=46.0, shadows=False)
        n += 1
    for k, y in enumerate((3640.0, 3980.0)):
        B.light(m, (700.0, y, 52.0), color=(1.0, 0.7, 0.35), radius=150.0, intensity=0.15, group='emergency', layer='fare_lights', id='fare_candle_glow_%d' % k)
        n += 1
    for k, y in enumerate((3450.0, 3700.0, 4150.0, 4400.0)):
        B.fixture(m, 'wall_sconce', (F.XW + 1.0, y, 150.0), 0.0, bake='baked', intensity=0.5, radius=0.9, id='fare_sconce_%d' % k, **g)
        n += 1
    REPORT['lights'] = n


def wall_dressing(F, m):
    n0 = sum(1 for o in m.objects() if o['kind'] == 'prop')
    HD.PARTS.update({k: v for k, v in F.PARTS.items() if k not in HD.PARTS})
    models = ['ship_hallway_fuse_box', 'emergency_shutoff_sm_panel_01', 'cnd_electric_panels_vent_01_fac', 'ow_sign03', 'ship_hallway_fuse_box', 'mp_prison_firehose_01',
              'emergency_shutoff_sm_panel_01', 'cnd_electric_panels_vent_01_fac']
    zc = {'ship_hallway_fuse_box': 135.0, 'emergency_shutoff_sm_panel_01': 120.0, 'cnd_electric_panels_vent_01_fac': 214.0, 'ow_sign03': 135.0}
    k = 0

    def run(normal, plane_xy, along, avoid, prefix):
        nonlocal k
        for a in along:
            if any(lo <= a <= hi for lo, hi in avoid):
                continue
            mdl = models[k % len(models)]
            k += 1
            px, py = (a, plane_xy) if normal in ('+y', '-y') else (plane_xy, a)
            if mdl == 'mp_prison_firehose_01':
                R9.put_on(m, mdl, normal, px, py, '%s_%d' % (prefix, k), zb=44.0)
            else:
                R9.put_on(m, mdl, normal, px, py, '%s_%d' % (prefix, k), zc=zc[mdl])
    run('+y', F.YS, [x for x in range(-1170, 980, 83)], [(-740, -460), (-900, -300), (-290, 100)], 'fd_s')
    run('-y', F.YN, [x for x in range(-1170, 980, 97)], [(-340, 150), (-1010, -790), (-670, -360), (180, 480)], 'fd_n')
    run('-x', F.XE, [y for y in range(3230, 4570, 89)], [(3690, 3900), (3880, 4110)], 'fd_e')
    run('+x', F.XW + 1.6, [y for y in range(3230, 4570, 107)], [(3200, 3410), (3790, 4010), (3560, 3640), (3440, 3520)], 'fd_w')
    # fixtures of the walls: loudspeakers, stopped clocks, poster cases lit, exit lamps' housings
    for i, x in enumerate((-1000.0, -300.0, 150.0, 800.0)):
        HD.on_wall(AA, m, 'misc_wall_mounted_loudspeaker_01', 's', x, 196.0, 'fd_spk_s%d' % i)
    for i, x in enumerate((-800.0, 40.0, 700.0)):
        HD.on_wall(AA, m, 'sign_clock_04', 's', x + 7.0, 214.0, 'fd_clock_s%d' % i, scale=2.2) if x > -700 else None
    HD.on_wall(AA, m, 'sign_clock_04', 'e', 4300.0, 206.0, 'fd_clock_e', scale=2.2)
    for i, y in enumerate((3300.0, 3500.0, 4300.0, 4480.0)):
        HD.on_wall(AA, m, 'misc_wall_mounted_loudspeaker_01', 'e', y, 196.0, 'fd_spk_e%d' % i)
    for i, (w, a) in enumerate((('w', 4180.0), ('w', 4420.0), ('e', 3450.0), ('e', 4520.0), ('s', 560.0), ('s', 900.0), ('s', -1090.0))):
        HD.on_wall(AA, m, 'zmb_poster_now_playing_07', w, a, 62.0, 'fd_case_%d' % i)
    for i, (w, a) in enumerate((('s', -420.0), ('s', 330.0), ('e', 3560.0), ('w', 4300.0))):
        HD.on_wall(AA, m, 'clk_emergency_light', w, a, 176.0, 'fd_emerg_prop_%d' % i)
    # the column faces: panels and plates on the white shaft between the brass ring (101) and the capital (282), every other column
    for ci, cy in enumerate(F.COL_Y):
        for i, cx in enumerate(F.COL_X):
            mdl = ('ship_hallway_fuse_box', 'emergency_shutoff_sm_panel_01', 'ow_sign03')[(i + ci) % 3]
            R9.put_on(m, mdl, '-y', cx, cy - 37.0, 'fd_col_s%d_%d' % (ci, i), zc=150.0, gap=0.6)
            R9.put_on(m, ('emergency_shutoff_sm_panel_01', 'ship_hallway_fuse_box', 'ow_sign03')[(i + ci + 1) % 3], '+y', cx, cy + 37.0, 'fd_col_n%d_%d' % (ci, i), zc=165.0, gap=0.6)
            R9.put_on(m, 'sign_clock_04' if ci == 1 else mdl, '+x', cx + 37.0, cy, 'fd_col_e%d_%d' % (ci, i), zc=190.0 if ci == 1 else 150.0, gap=0.6, scale=2.4 if ci == 1 else 1.0)
    REPORT['wall_props'] = sum(1 for o in m.objects() if o['kind'] == 'prop') - n0


def pictures(F, m):
    """notices, posters, lit advertising boxes and transit maps on the tile (the Arcade's pictures; the map is drawn here): the wall dressing of R9's density"""
    import os
    from PIL import Image, ImageDraw, ImageFont
    art = r'C:/studio-data/sz/film/art/arcade'
    mp = os.path.join(F.ART, 'map_zero.png')
    if not os.path.isfile(mp):
        os.makedirs(F.ART, exist_ok=True)
        im = Image.new('RGB', (768, 448), (238, 232, 214))
        d = ImageDraw.Draw(im)
        fnt = ImageFont.truetype(os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', 'arialbd.ttf'), 40)
        d.rectangle([0, 0, 767, 447], outline=(30, 30, 30), width=8)
        d.rectangle([0, 0, 767, 76], fill=(20, 20, 20))
        d.text((24, 38), 'ZERO LINE', font=fnt, fill=(250, 170, 20), anchor='lm')
        d.line([60, 250, 700, 250], fill=(250, 170, 20), width=22)
        for x in (60, 190, 320, 450, 580, 700):
            d.ellipse([x - 20, 230, x + 20, 270], fill=(250, 250, 250), outline=(20, 20, 20), width=6)
        d.ellipse([360, 220, 420, 280], fill=(20, 20, 20))
        d.text((390, 340), 'STATION 0', font=fnt, fill=(20, 20, 20), anchor='mm')
        im.save(mp)
    n0 = sum(1 for o in m.objects() if o['kind'] in ('sign', 'prop'))
    S_, N_, E_, W_ = (0.0, 1.0), (0.0, -1.0), (-1.0, 0.0), (1.0, 0.0)

    def pic(file, wall, along, z, size, emis=None, id=None):
        if wall == 's':
            at, nm = (along, F.YS + 0.6, z), (0.0, 1.0, 0.0)
        elif wall == 'n':
            at, nm = (along, F.YN - 0.6, z), (0.0, -1.0, 0.0)
        elif wall == 'w':
            at, nm = (F.XW + 2.2, along, z), (1.0, 0.0, 0.0)
        else:
            at, nm = (F.XE - 0.6, along, z), (-1.0, 0.0, 0.0)
        path = file if os.path.isabs(file) else os.path.join(art, file)
        B.sign(m, image=path, at=at, normal=nm, size=size, emissive=emis, layer='fare_joinery', id=id or F.nid('fp'))
    boxes = ['lightbox_zero_line.png', 'lightbox_lodestar.png', 'lightbox_orbit.png', 'lightbox_channel9.png']
    k = 0
    for x in (-1120.0, -1040.0, 260.0, 600.0, 880.0, 940.0, 330.0):                              # south wall: lit advertising boxes and maps between the phones, lockers, speakers
        if k % 3 == 2:
            pic(mp, 's', x, 130.0, (72.0, 42.0), None)
        else:
            pic(boxes[k % 4], 's', x, 130.0, (48.0, 72.0), 0.4)
        k += 1
    for x in (-1000.0, -720.0, -440.0, 160.0, 400.0, 540.0, 820.0):                              # north wall
        if k % 3 == 0:
            pic(mp, 'n', x, 140.0, (72.0, 42.0), None)
        else:
            pic(boxes[k % 4], 'n', x, 140.0, (48.0, 72.0), 0.4)
        k += 1
    for y in (3560.0, 3700.0, 4020.0, 4250.0, 4480.0):                                         # west wall
        pic(('notice_%d.png' % (1 + k % 4)), 'w', y, 130.0 + 14.0 * (k % 3), (16.0, 22.0))
        k += 1
    pic('poster_station_zero.png', 'w', 4110.0, 140.0, (64.0, 96.0), None)
    for y in (3260.0, 3420.0, 3560.0, 3640.0, 4200.0, 4350.0, 4500.0):                         # east wall
        if y in (3260.0, 4350.0):
            pic(mp, 'e', y, 140.0, (72.0, 42.0), None)
        else:
            pic(('notice_%d.png' % (1 + k % 4)), 'e', y, 130.0 + 12.0 * (k % 3), (16.0, 22.0))
        k += 1
    for x in (-1100.0, -980.0, -860.0, 30.0, 260.0, 520.0, 700.0, 940.0):                       # notices in pairs on the south and north walls
        pic(('notice_%d.png' % (1 + k % 4)), 's', x, 112.0, (16.0, 22.0))
        pic(('notice_%d.png' % (1 + (k + 1) % 4)), 'n', x + 40.0, 118.0, (16.0, 22.0))
        k += 1
    # conduit runs and their risers (R9's run), under the cornice on the south and north walls
    import hall_dress_r9 as R9_
    for nm, x0_, x1_, y_ in (('s1', -1190.0, -740.0, F.YS + 3.0), ('s2', -480.0, -290.0, F.YS + 3.0), ('s3', 110.0, 975.0, F.YS + 3.0), ('n1', -1190.0, -330.0, F.YN - 3.0), ('n2', 130.0, 975.0, F.YN - 3.0)):
        R9_.conduit(m, x0_, x1_, y_, 290.0, 'fd_conduit_' + nm)
    for i, x in enumerate((-1000.0, -300.0, 200.0, 700.0)):
        B.prop(m, 'industrial_conduit_metal_1_straight_64', (x, F.YS + 3.0, 226.0), scale=1.0, layer='hall_dress', id='fd_riser_%d' % i)
    REPORT['pictures'] = sum(1 for o in m.objects() if o['kind'] in ('sign', 'prop')) - n0


def midsize(F, m):
    """mid-size stock pieces that break the long views: planters in lanes, long benches, a luggage dolly and wheelbarrow carts with the bags, a janitor's bucket and mop, ottomans for a waiting corner, the band's crates"""
    P = F.place
    n0 = sum(1 for o in m.objects() if o['kind'] == 'prop')
    for i, (x, y, yaw) in enumerate(((-760.0, 3590.0, 0.0), (-760.0, 4190.0, 0.0), (-400.0, 3520.0, 0.0), (330.0, 3520.0, 0.0), (560.0, 4150.0, 90.0), (880.0, 3650.0, 90.0),
                                     (-250.0, 3355.0, 90.0), (60.0, 3355.0, 90.0), (-1000.0, 4300.0, 90.0), (700.0, 4420.0, 0.0))):
        P(m, 'p7_planter_concrete_box_128x32', x, y, yaw=yaw, clip=True, id='fm_planter_%d' % i, layer='fare_joinery')
        P(m, 'foliage_dub_potted_palm_01', x, y, yaw=yaw, z=57.0, id='fm_plant_%d' % i, layer='fare_dress') if i % 2 == 0 and 'foliage_dub_potted_palm_01' in F.PARTS else None
    for i, (x, y, yaw) in enumerate(((-300.0, 3640.0, 90.0), (-200.0, 4100.0, 90.0), (540.0, 3560.0, 90.0), (-900.0, 3820.0, 0.0), (120.0, 4250.0, 0.0))):
        P(m, 'street_bench_long_iw6', x, y, yaw=yaw, clip=True, id='fm_bench_%d' % i, layer='fare_joinery')
    for i, (x, y) in enumerate(((-1100.0, 3680.0), (-1100.0, 3740.0), (-1040.0, 3710.0), (-980.0, 3690.0), (-1100.0, 3620.0))):                 # the waiting corner by the west wall
        P(m, 'couch_modern_ottoman', x, y, yaw=17.0 * i, clip=True, id='fm_ottoman_%d' % i, layer='fare_dress')
    for i, (x, y, yaw) in enumerate(((-1160.0, 4440.0, 90.0), (330.0, 3236.0, 0.0), (790.0, 4558.0, 0.0))):      # F7: luggage carts stand at the walls, not in the open floor                                     # luggage carts and their load
        P(m, 'com_wheelbarrow', x, y, yaw=yaw, clip=True, id='fm_cart_%d' % i, layer='fare_joinery')
        P(m, 'misc_luxury_bag_01' if i % 2 else 'misc_duffelbag_01', x, y, yaw=yaw + 30.0, z=26.0, id='fm_cartbag_%d' % i, layer='fare_dress')
    for i, (x, y, yaw) in enumerate(((-1170.0, 4060.0, 90.0), (936.0, 4240.0, 180.0))):
        P(m, 'equipment_moving_dolly_01', x, y, yaw=yaw, clip=True, id='fm_dolly_%d' % i, layer='fare_dress')
        P(m, 'misc_duffelbag_01', x, y, yaw=yaw, z=8.0, id='fm_dollybag_%d' % i, layer='fare_dress')
    for i, (x, y, yaw) in enumerate(((-200.0, 4440.0, 30.0), (860.0, 4480.0, 100.0))):
        P(m, 'com_janitor_bucket_mop_iw6', x, y, yaw=yaw, clip=True, id='fm_mop_%d' % i, layer='fare_dress')
        P(m, 'sign_wet_floor', x + 30.0, y - 20.0, yaw=yaw, clip=True, id='fm_wet_%d' % i, layer='fare_dress')
    for i, (x, y, yaw) in enumerate(((650.0, 3450.0, 10.0), (700.0, 3445.0, 80.0), (760.0, 3452.0, 150.0), (820.0, 3446.0, 40.0), (880.0, 3452.0, 100.0), (930.0, 3448.0, 0.0))):       # the band's crates on the riser
        P(m, 'crate_wood_closed_iw6', x, y - 14.0, yaw=yaw, z=12.0, id='fm_case_%d' % i, layer='fare_dress')
    for i, (x, y) in enumerate(((-300.0, 4040.0), (100.0, 3620.0), (-500.0, 4260.0), (400.0, 4000.0))):
        P(m, 'com_barrel_tan_rust', x, y, clip=True, id='fm_barrel_%d' % i, layer='fare_dress')
    F.REPORT['midsize'] = sum(1 for o in m.objects() if o['kind'] == 'prop') - n0


def furniture(F, m):
    n0 = sum(1 for o in m.objects() if o['kind'] == 'prop')
    P = F.place
    for i, x in enumerate((-1150.0, -1118.0, -1086.0, -1054.0)):                              # the pay phones, south-west corner
        P(m, 'street_telephone_booth_old_iw6', x, F.YS + 15.0, yaw=0.0, clip=True, id='fd_phone_%d' % i, layer='fare_joinery')
    for i, x in enumerate((-250.0, -200.0, -150.0, -100.0)):
        P(m, 'cp_disco_subway_lockers_02', x, F.YS + 15.0, yaw=90.0, clip=True, id='fd_locker_%d' % i, layer='fare_joinery')
    for i, (x, y, yaw) in enumerate(((-200.0, 3420.0, 90.0), (120.0, 3420.0, 90.0), (-1000.0, 4060.0, 0.0), (-420.0, 3700.0, 0.0), (200.0, 4340.0, 90.0), (880.0, 3640.0, 0.0))):
        P(m, 'cp_disco_worn_subway_bench', x, y, yaw=yaw, clip=True, id='fd_bench_%d' % i, layer='fare_joinery')
    for i, (x, y) in enumerate(((-1170.0, 3750.0), (-480.0, 3250.0), (30.0, 4560.0), (960.0, 3260.0), (-1000.0, 4560.0))):
        P(m, 'street_trashcan_metal_old_iw6_havok', x, y, clip=True, id='fd_bin_%d' % i, layer='fare_joinery')
    for i, (x, y, yaw) in enumerate(((-1170.0, 4160.0, 0.0), (972.0, 4160.0, 180.0))):
        P(m, 'cp_disco_street_news_vending_01', x, y, yaw=yaw, clip=True, id='fd_news_%d' % i, layer='fare_joinery')
    # the queue for the gates: poles and ropes across the lane in front of the line
    for i, x in enumerate((-880.0, -820.0, -760.0, -440.0, -380.0, -320.0)):
        P(m, 'queue_pole_iw6', x, 3380.0, id='fd_qp_%d' % i, clip=34.0, layer='fare_joinery')
    for i, (a, b) in enumerate(((-880.0, -820.0), (-820.0, -760.0), (-440.0, -380.0), (-380.0, -320.0))):
        B.prop(m, 'queue_pole_rope_b_iw6', (a + 3.0, 3380.0, 31.0), yaw=0.0, scale=round((b - a - 6.0) / 44.0, 3), layer='fare_dress', id='fd_rope_%d' % i)
    # F7 (review 12: the big octagon floor is empty): a roped queue funnel leading to the wide gate, a dropped banner and a toppled stanchion in the middle, door mats at the gates
    def rope(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy)
        ux, uy = dx / d, dy / d
        B.prop(m, 'queue_pole_rope_b_iw6', (a[0] + 3.0 * ux, a[1] + 3.0 * uy, 31.0), yaw=math.degrees(math.atan2(dy, dx)), scale=round((d - 6.0) / 44.0, 3), layer='fare_dress', id='fd_frope_%d_%d' % (a[0], a[1]))
    funnel = [[(-716.0, 3410.0), (-716.0, 3470.0), (-716.0, 3530.0), (-730.0, 3580.0)], [(-484.0, 3410.0), (-484.0, 3470.0), (-484.0, 3530.0), (-470.0, 3570.0)]]
    for side, pts in enumerate(funnel):
        for k, (x, y) in enumerate(pts):
            P(m, 'queue_pole_iw6', x, y, clip=34.0, id='fd_fpole_%d_%d' % (side, k), layer='fare_joinery')
        for a, b in zip(pts, pts[1:]):
            rope(a, b)
    B.prop(m, 'decor_ph_street_banner_flags_01_plain', (-90.0, 3560.0, 2.4), yaw=0.0, angles=[0.0, 20.0, 90.0], scale=0.9, layer='fare_dress', id='fd_banner_dropped')
    P(m, 'queue_pole_iw6', -20.0, 3592.0, yaw=0.0, z=7.0, angles=[0.0, 20.0, 80.0], id='fd_pole_down', layer='fare_dress')
    for i, x in enumerate((-850.0, -790.0, -730.0, -470.0, -410.0, -350.0)):
        P(m, 'door_mat_coir_01', x, 3318.0, yaw=90.0, scale=1.6, id='fd_mat_%d' % i, layer='fare_dress')
    # F7c: middle-ground anchors, one per long view, off the walk lines and the starts (stock models, no text of ours): the cleaner's cart and its wet-floor sign (fare_board), a luggage trolley
    # left mid-floor (fare_long_east), a loaded industrial cart (fare_long_west), a pair of toppled stanchions with their rope and a news stand (fare_entrance)
    P(m, 'com_janitor_bucket_mop_iw6', -20.0, 3690.0, yaw=200.0, clip=True, id='fd_anchor_mop', layer='fare_dress')
    P(m, 'sign_wet_floor', 16.0, 3668.0, yaw=150.0, clip=True, id='fd_anchor_wet', layer='fare_dress')
    P(m, 'com_wheelbarrow', -430.0, 3990.0, yaw=35.0, clip=True, id='fd_anchor_trolley', layer='fare_joinery')
    P(m, 'misc_duffelbag_01', -430.0, 3990.0, yaw=65.0, z=26.0, id='fd_anchor_trolley_bag', layer='fare_dress')
    P(m, 'misc_duffelbag_01', -470.0, 3970.0, yaw=10.0, id='fd_anchor_trolley_bag2', layer='fare_dress')
    P(m, 'crr_industrial_cart_sm', 270.0, 4050.0, yaw=75.0, clip=True, id='fd_anchor_cart', layer='fare_joinery')
    P(m, 'p7_box_cardboard_b_closed', 270.0, 4050.0, yaw=75.0, z=31.0, id='fd_anchor_cart_box', layer='fare_dress')
    P(m, 'queue_pole_iw6', -60.0, 4180.0, yaw=0.0, z=7.0, angles=[0.0, 30.0, 82.0], id='fd_anchor_pole_a', layer='fare_dress')
    P(m, 'queue_pole_iw6', -10.0, 4200.0, yaw=0.0, z=7.0, angles=[0.0, 200.0, 84.0], id='fd_anchor_pole_b', layer='fare_dress')
    B.prop(m, 'queue_pole_rope_b_iw6', (-50.0, 4192.0, 2.2), yaw=0.0, angles=[0.0, 12.0, 90.0], layer='fare_dress', id='fd_anchor_rope')
    P(m, 'cp_disco_street_news_vending_01', -170.0, 4010.0, yaw=60.0, clip=True, id='fd_anchor_news', layer='fare_joinery')
    # two potted palms at the entrance and the gala's welcome table (a small round table, a sign)
    for i, (x, y) in enumerate(((-420.0, 4500.0), (220.0, 4500.0))):
        P(m, 'plant_potted_palm_01_s0p8', x, y, clip=40.0, id='fd_palm_%d' % i, layer='fare_dress')
    # the ceiling: cables through the damp, hanging wires
    for i, (x, y) in enumerate(((-1000.0, 3400.0), (-200.0, 4100.0), (300.0, 3650.0), (900.0, 4200.0))):
        B.prop(m, 'ceiling_mob_wire_bundle_01', (x, y, F.BEAM[0] - 60.0), yaw=37.0 * i, scale=0.9, layer='fare_dress', id='fd_bundle_%d' % i)
        B.prop(m, 'hanging_wires_01_multicolored', (x + 10.0, y - 6.0, F.BEAM[0] + 0.5), yaw=20.0 + 90.0 * i, layer='fare_dress', id='fd_wires_%d' % i)
    REPORT['furniture'] = sum(1 for o in m.objects() if o['kind'] == 'prop') - n0


def litter(F, m):
    n0 = sum(1 for o in m.objects() if o['kind'] == 'prop')
    avoid = [[x - 46.0, y - 46.0, 0.0, x + 46.0, y + 46.0, 20.0] for y in F.COL_Y for x in F.COL_X]
    avoid += [[F.PIER_X0 - 90.0, cy - 80.0, 0.0, F.PIER_X1, cy + 80.0, 40.0] for cy, _ in F.PIERS]                       # the machines' fronts
    avoid += [[-1290.0, 3804.0, 0.0, -1110.0, 3996.0, 60.0], [-1290.0, 3216.0, 0.0, -1110.0, 3392.0, 60.0], [-696.0, 3200.0, 0.0, -504.0, 3290.0, 60.0],
              [F.XE - 90.0, 3700.0, 0.0, F.XE, 3892.0, 60.0], [-760.0, 3260.0, 0.0, -380.0, 3330.0, 60.0], [-1176.0, 3440.0, 0.0, -1100.0, 3520.0, 60.0]]
    avoid += [[k['x0'] - 90.0, 4440.0, 0.0, k['x1'] + 90.0, 4540.0, 60.0] for k in F.KIOSKS.values()]
    avoid += [[640.0, 3240.0, 0.0, 940.0, 3430.0, 40.0], [650.0, 3470.0, 0.0, 750.0, 4050.0, 60.0]]
    sp = HD.Spots(None, m, avoid)
    full = [F.XW + 12.0, F.YS + 8.0, F.XE - 12.0, F.YN - 8.0]
    lane = [F.XW + 12.0, 3700.0, F.XE - 12.0, 4100.0]
    cl = [(-1150.0, 3230.0, 40.0), (960.0, 3230.0, 40.0), (-1170.0, 4560.0, 40.0), (960.0, 4560.0, 40.0), (-96.0, 4500.0, 70.0), (-1130.0, 3900.0, 50.0), (-300.0, 3300.0, 50.0), (600.0, 3300.0, 50.0)]
    cl += [(x, y, 40.0) for y in F.COL_Y for x in F.COL_X]
    # R9's method: litter gathers where it would (the foot of the walls, the columns, the queue lines, the gate pocket, the benches' ends), a little is free on the floor
    wall_strips = [[F.XW + 8.0, F.YS + 6.0, F.XE - 8.0, F.YS + 70.0], [F.XW + 8.0, F.YN - 70.0, F.XE - 8.0, F.YN - 6.0], [F.XW + 8.0, F.YS + 6.0, F.XW + 70.0, F.YN - 6.0],
                   [F.XE - 70.0, F.YS + 6.0, F.XE - 8.0, F.YN - 6.0]]
    wallcl = [(x, F.YS + 30.0, 36.0) for x in range(-1100, 960, 130)] + [(x, F.YN - 30.0, 36.0) for x in range(-1100, 960, 150)] + [(F.XW + 30.0, y, 36.0) for y in range(3260, 4560, 130)]         + [(F.XE - 30.0, y, 36.0) for y in range(3260, 4560, 130)]
    feet = [(x + dx, y + dy, 30.0) for y in F.COL_Y for x in F.COL_X for dy in (-52.0, 52.0) for dx in (-30.0, 30.0)]
    queue = [(-760.0, 3560.0, 40.0), (-760.0, 4160.0, 40.0), (-400.0, 3490.0, 40.0), (330.0, 3490.0, 40.0), (-300.0, 3610.0, 40.0), (-200.0, 4070.0, 40.0), (480.0, 3850.0, 40.0), (-1060.0, 3700.0, 50.0)] + [(x, 3380.0, 30.0) for x in (-910.0, -850.0, -790.0, -470.0, -410.0, -350.0)] + [(-100.0, 4500.0, 60.0), (-600.0, 3345.0, 50.0), (-1130.0, 3900.0, 50.0), (-1100.0, 4060.0, 40.0)]
    wallcl += cl[:0]

    # F7 (review 12: 'sprinkled evenly'): litter now follows the walk lines of the crowd that fled (entrance -> gates, entrance -> the Arcade's door, entrance -> the booths and the banquet),
    # thick near the entrance and thinning along the way, drifts at the wall feet and in the corners, piles at the benches, columns and queue lines; no free scatter on the open floor
    walk = [[(-96, 4540), (-120, 4300), (-300, 3900), (-560, 3560), (-600, 3340)]]        # F7b: one thin trail, entrance to the gates; the open floor stays clean
    trail = []
    for pts in walk:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            L_ = math.hypot(bx - ax, by - ay)
            k_ = max(1, int(L_ / 60.0))
            for i in range(k_):
                t = (i + 0.5) / k_
                w_ = 38.0 + 22.0 * (1.0 - t)
                trail.append([ax + (bx - ax) * t - w_, ay + (by - ay) * t - w_, ax + (bx - ax) * t + w_, ay + (by - ay) * t + w_])
    benches = [(-200.0, 3420.0, 40.0), (120.0, 3420.0, 40.0), (-1000.0, 4060.0, 40.0), (-420.0, 3700.0, 40.0), (200.0, 4340.0, 40.0), (880.0, 3640.0, 40.0)]
    stage_feet = [(x, 3225.0 + 0.0, 40.0) for x in (660.0, 780.0, 900.0)] + [(x, 3450.0, 30.0) for x in (640.0, 740.0, 840.0, 940.0)] + [(700.0 + dx, 3470.0 + 71.0 * k, 36.0) for k in (1, 3, 5, 7) for dx in (-45.0, 45.0)]
    anchors = [(-20.0, 3690.0, 50.0), (-430.0, 3990.0, 50.0), (270.0, 4050.0, 50.0), (-40.0, 4190.0, 45.0), (-170.0, 4010.0, 45.0), (700.0, 3330.0, 60.0)]
    corners = [(F.XW + 30.0, F.YS + 30.0, 55.0), (F.XE - 30.0, F.YS + 30.0, 55.0), (F.XW + 30.0, F.YN - 30.0, 55.0), (F.XE - 30.0, F.YN - 30.0, 55.0)]

    def clus(models, n, seed, nm, **kw):
        n = int(n * 2.0)                                        # F8: 0.85 of F6's count (F6 had 2.4), F6's clusters plus F7's trail and the anchors, a light scatter on the open floor
        sp.put(models, wall_strips, max(1, int(n * 0.45)), seed, nm + 'w', clusters=wallcl + corners, **kw)
        sp.put(models, trail, max(1, int(n * 0.12)), seed + 1, nm + 't', **kw)
        sp.put(models, [full], max(1, int(n * 0.28)), seed + 2, nm + 'f', clusters=feet + queue + benches + stage_feet + anchors, **kw)
        sp.put(models, [full], max(1, n - int(n * 0.45) - int(n * 0.12) - int(n * 0.28)), seed + 3, nm + 'r', **kw)
    clus(['newspaper_single_fn_01'], 70, 71, 'fl_news', min_dist=24.0, pad=4.0)
    clus(['com_debris_paper_iw6_01', 'com_debris_paper_iw6_02'], 40, 72, 'fl_paper', min_dist=36.0, pad=4.0, scale=(0.8, 1.0))
    clus(['office_paper_piece01_iw6'], 100, 73, 'fl_loose', min_dist=16.0, pad=3.0)
    clus(['food_trash_cigarettes'], 44, 74, 'fl_butts', min_dist=14.0, pad=3.0)
    clus(['com_magazine_english_single_01_dyn'], 22, 75, 'fl_mag', min_dist=28.0, pad=4.0)
    clus(['newspaper_stack_fn_01'], 14, 76, 'fl_stack', min_dist=40.0, pad=6.0)
    clus(['misc_duffelbag_01', 'cp_disco_equipment_duffle_bag_01'], 10, 77, 'fl_bag', min_dist=40.0, pad=6.0)
    sp.put(['misc_luxury_bag_01', 'misc_luxury_bag_02', 'misc_luxury_bag_03'], wall_strips, 4, 83, 'fl_redbag', min_dist=120.0, pad=6.0, clusters=benches)      # F7: at most a few bright items in a view
    clus(['cp_disco_trash_pile_01', 'trash_can_garbagebin_trashbundle_static_no_logo'], 10, 78, 'fl_heap', min_dist=56.0, pad=6.0, scale=(0.4, 0.6))
    clus(['p7_debris_clothing_tshirts_02'], 6, 79, 'fl_clothes', min_dist=80.0, pad=4.0, scale=(0.9, 1.0))
    clus(['glass_beer_bottle_fn_01_dlc1', 'p7_bottle_glass_wine_broken_01'], 22, 80, 'fl_glass', min_dist=28.0, pad=3.0)
    sp.put(['p7_box_cardboard_b_closed', 'p7_box_cardboard_d_open01', 'com_cardboardbox02'], [[F.XW + 10.0, F.YS + 4.0, F.XE - 10.0, F.YS + 44.0]], 14, 82, 'fl_box', min_dist=40.0, pad=4.0)
    REPORT['litter'] = sum(1 for o in m.objects() if o['kind'] == 'prop') - n0


def build(F, m):
    lights(F, m)
    wall_dressing(F, m)
    pictures(F, m)
    furniture(F, m)
    if os.environ.get('F6_MID', '1') == '1':
        midsize(F, m)
    litter(F, m)
    F.REPORT['dress'] = REPORT
