r"""esc_dress: the Escalator Hall's rails, advertising boxes, vents, grates, locked side stair with the booth glimpse, props and lights (worker E1, 29 Nov 2026).

    called by esc_hall.build after the shell:  esc_dress.build(E, m)      (E = the esc_hall module: its constants, SOUP and helpers)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
from studio import build as B  # noqa: E402
import shellparts as P  # noqa: E402
import shellgeo as G  # noqa: E402
import fare_hall as F  # noqa: E402

F.PARTS.update(json.load(open(os.path.join(HERE, 'parts_esc.json'), encoding='utf-8')))
F.PARTS.update(json.load(open(os.path.join(HERE, 'parts_e3.json'), encoding='utf-8')))
import fare_dress as FD  # noqa: E402
import random  # noqa: E402
ART = r'C:\studio-data\sz\film\art\arcade'
IDN = {}
AD_WEST = ['lightbox_orbit.png', 'D:lightbox_lodestar.png', 'lightbox_channel9.png', 'lightbox_zero_line.png', 'D:lightbox_channel9.png']
AD_EAST = ['lightbox_lodestar.png', 'lightbox_zero_line.png', None, 'lightbox_orbit.png', 'D:lightbox_zero_line.png']
DERIVED = 'C:/studio-data/sz/film/station/fare/art_esc'
VENT_AT = {('w', 1), ('w', 3), ('e', 1)}              # ad slots with a wall vent under the box (the three wall spawners)


def dead_art(name):
    """the same picture unlit: darkened and desaturated (a derived copy of the existing art, no new text)"""
    from PIL import Image, ImageEnhance
    os.makedirs(DERIVED, exist_ok=True)
    out = os.path.join(DERIVED, 'dead_' + name)
    im = Image.open(os.path.join(ART, name)).convert('RGBA')
    rgb = ImageEnhance.Color(im.convert('RGB')).enhance(0.3)
    rgb = ImageEnhance.Brightness(rgb).enhance(0.42)
    rgb.save(out)
    return out


def nid(p):
    IDN[p] = IDN.get(p, 0) + 1
    return '%s_%d' % (p, IDN[p])


def build(E, m):
    IDN.clear()
    S = E.SOUP
    zf = E.zf

    def place(model, x, y, yaw=0.0, z=0.0, **kw):
        return F.place(m, model, x, y, yaw=yaw, z=z, layer=kw.pop('layer', 'esc_dress'), id=kw.pop('id', None) or nid('e_' + model[:14]), **kw)

    def rod(a, b, r=2.2, mat=None):
        S.add(mat or E.MAT['chrome'], G.cylinder(a, b, r, 8)[0])

    m.use('esc_dress')
    L = E.LANES
    ALU, BELT = 'w/metal_aluminum_brushed_clearcoat', 'w/rubber_trim_black'
    PANEL, GLOW = 'w/metal_painted_grey_03', 'w/emissive_light_panel_white'     # E3: the clearcoat steel read as a black void in the dark: a satin grey panel, the brushed steel only as a thin cap

    def sloped(x0, x1, ya, yb, z_lo, z_hi, mat):
        """a solid band between z_lo and z_hi above the tread line (offsets), from ya to yb, x0..x1: a render prism following the slope"""
        pts = [(ya, zf(ya) + z_lo), (yb, zf(yb) + z_lo), (yb, zf(yb) + z_hi), (ya, zf(ya) + z_hi)]
        S.add(mat, E._prism(x0, x1, pts))

    def belt(xc, ya, yb, off):
        """the moving handrail: a flat black belt on a stainless cap, with a rounded return at both ends"""
        sloped(xc - 5.0, xc + 5.0, ya, yb, off - 4.0, off - 1.0, ALU)
        S.add(BELT, G.cylinder((xc, ya, zf(ya) + off), (xc, yb, zf(yb) + off), 2.8, 10)[0])
        for yy in (ya, yb):
            S.add(BELT, G.cylinder((xc, yy - 0.0, zf(yy) + off), (xc, yy + (6.0 if yy == ya else -6.0), zf(yy) + off - 2.0), 2.8, 10)[0])

    # escalator balustrades: stainless inner deck panel, a black belt on top, stainless skirts at the tread edge; newel ends at both ends of each balustrade
    for tag, edges in (('esc_w', (E.XW + 1.0, E.DIVS['div_w'][0] - 0.2)), ('esc_e', (E.DIVS['div_e'][1] + 0.2, E.XE - 1.0))):
        for k, xe in enumerate(edges):
            inner = (k == 1) == (tag == 'esc_w') or (k == 0 and tag == 'esc_e')
            sgn = 1.0 if (xe == edges[0]) else -1.0
            xs0, xs1 = (xe, xe + 8.0) if sgn > 0 else (xe - 8.0, xe)
            sloped(xs0, xs1, E.Y_F0, E.Y_F1, 6.0, 36.0, PANEL)        # the balustrade panel: satin grey steel
            sloped(xs0, xs1, E.Y_F0, E.Y_F1, 0.0, 6.0, ALU)           # skirt
            sloped(xs0 - 0.3, xs1 + 0.3, E.Y_F0, E.Y_F1, 36.0, 38.4, ALU)   # the brushed steel cap (the inner deck of the rail) under the black belt
            lx = (xs1, xs1 + 0.5) if sgn > 0 else (xs0 - 0.5, xs0)    # the lit skirt strip on the lane-facing face of the panel
            sloped(lx[0], lx[1], E.Y_F0 + 4.0, E.Y_F1 - 4.0, 1.4, 3.6, GLOW)
            belt((xs0 + xs1) / 2.0, E.Y_F0, E.Y_F1, 42.0)
            pts = [(E.Y_F0, zf(E.Y_F0)), (E.Y_F1, zf(E.Y_F1)), (E.Y_F1, zf(E.Y_F1) + 44.0), (E.Y_F0, zf(E.Y_F0) + 44.0)]
            B.mesh(m, ALU, tris=E._prism(xs0, xs1, pts), mode='collision', layer='esc_dress', id=nid('e_bal_clip'))      # player and zombie clip along the whole balustrade
            for yy, d in ((E.Y_F0, -1.0), (E.Y_F1, 1.0)):
                B.clip(m, [xs0 - 1.0, yy + (-14.0 if d < 0 else 0.0), zf(yy) - 4.0, xs1 + 1.0, yy + (0.0 if d < 0 else 14.0), zf(yy) + 52.0], layer='esc_dress', id=nid('e_newel_clip'))
            for yy, d in ((E.Y_F0, -1.0), (E.Y_F1, 1.0)):            # newel: a stainless post with a black cap, flush at the comb plate
                S.add(PANEL, P.bevel_box(xs0 - 1.0, yy + (-14.0 if d < 0 else 0.0), zf(yy) - 2.0, xs1 + 1.0, yy + (0.0 if d < 0 else 14.0), zf(yy) + 48.0, c=2.0, top=2.0))
                S.add(BELT, P.bevel_box(xs0 - 1.2, yy + (-14.0 if d < 0 else 0.0), zf(yy) + 46.0, xs1 + 1.2, yy + (0.0 if d < 0 else 14.0), zf(yy) + 50.0, c=1.5, top=1.0))
    # the stair lane keeps its own handrails (chrome rods on the two dividers), the dividers' tops are stainless
    for xc in ((E.DIVS['div_w'][0] + E.DIVS['div_w'][1]) / 2.0, (E.DIVS['div_e'][0] + E.DIVS['div_e'][1]) / 2.0):
        ra, rb = E.Y_F0 + 112.0, E.Y_F1 - 112.0
        S.add(E.MAT['chrome'], G.cylinder((xc + (7.0 if xc < -500 else -7.0), ra, zf(ra) + 36.0), (xc + (7.0 if xc < -500 else -7.0), rb, zf(rb) + 36.0), 2.0, 8)[0])
    # comb plates (ribbed, stainless) and out-of-service barriers on both escalators
    for tag in ('esc_w', 'esc_e'):
        x0, x1 = L[tag]
        S.add(ALU, P.bevel_box(x0, E.Y_F0 - 8.0, E.Z_FOOT, x1, E.Y_F0 + 2.0, E.Z_FOOT + 1.8, c=0.3, top=0.3))
        S.add(ALU, P.bevel_box(x0, E.Y_F1 - 2.0, 0.0, x1, E.Y_F1 + 8.0, 1.8, c=0.3, top=0.3))
        for i in range(8):
            S.add(E.MAT['dark'], P.bevel_box(x0 + 4.0 + 15.5 * i, E.Y_F0 - 7.0, E.Z_FOOT + 1.8, x0 + 4.0 + 15.5 * i + 8.0, E.Y_F0 + 1.0, E.Z_FOOT + 2.4, c=0.1, top=0.1))
        place('sign_wet_floor', (x0 + x1) / 2.0 + 30.0, E.Y_F1 + 30.0, yaw=200.0, id=nid('e_oos'))      # a floor sign at the top of each dead escalator (no clip: a barrier across the exit cut the lane's route)
    # advertising boxes: ONE regular row down each wall: identical boxes (48 along the wall x 64 high x 8 deep, thin dark frame), the bottom 70 above the tread line, 112 apart,
    # so they step down parallel to the slope. Lit ones glow from inside (emissive art, no lamp); dead ones are the same art unlit, darkened and desaturated
    vents = []
    for side, seq in (('w', AD_WEST), ('e', AD_EAST)):
        for k, pic in enumerate(seq):
            if side == 'e' and k == 2:
                continue                                      # the locked side stair's opening takes this slot of the east row
            y = E.Y_F0 + 90.0 + 112.0 * k
            zc = zf(y) + 70.0 + 32.0
            x0, x1, nx = (E.XW, E.XW + 8.0, 1.0) if side == 'w' else (E.XE - 8.0, E.XE, -1.0)
            S.add('w/metal_painted_01_black', P.bevel_box(x0, y - 24.0, zc - 32.0, x1, y + 24.0, zc + 32.0, c=0.5, top=0.5))
            fx = x1 - 3.0 if side == 'w' else x0 + 3.0       # B.sign draws 3.6 in front of `at`: the picture ends 0.6 proud of the box face
            dead = pic.startswith('D:')
            name = pic[2:] if dead else pic
            B.sign(m, image=dead_art(name) if dead else os.path.join(ART, name), at=(fx, y, zc), normal=(nx, 0.0, 0.0), size=(38.6, 58.0), emissive=None if dead else 0.4, layer='esc_dress', id=nid('e_ad_dead' if dead else 'e_ad'))
            if (side, k) in VENT_AT:
                vx = x1 if side == 'w' else x0
                za, zb = zf(y) + 10.0, zf(y) + 46.0
                S.add(E.MAT['dark'], P.bevel_box(min(vx, vx + nx * 1.4), y - 30.0, za, max(vx, vx + nx * 1.4), y + 30.0, zb, c=0.4, top=0.4))
                q = [(vx + nx * 1.6, y - 26.0, za + 4.0), (vx + nx * 1.6, y + 26.0, za + 4.0), (vx + nx * 1.6, y + 26.0, zb - 4.0), (vx + nx * 1.6, y - 26.0, zb - 4.0)]
                S.add('w/metal_vent_02', P.quad(*q) if nx > 0 else P.quad(*q[::-1]))
                vents.append((side, y, zf(y) + 8.0))
    if os.environ.get('E2_DIAG'):
        vents.append(('w', 2960.0, zf(2960.0) + 8.0))             # diagnosis only: the vent that stopped 30 of 30 walks
    # ---- the locked side stair (east wall, half-way): grille, six steps, steel door with a wired pane, the booth's back behind
    y0, y1, z0, z1 = E.ALC_Y0, E.ALC_Y1, E.ALC_Z0, E.ALC_Z1
    yc = (y0 + y1) / 2.0
    xa = E.XE + 16.0
    xb = xa + 60.0
    xd = xb + 8.0
    zbase = z0 - 24.0
    B.box(m, [xa, y0 - 8.0, zbase - 16.0, xd + 90.0, y0, z1 + 40.0], E.MAT['tile'], layer='esc_dress', id=nid('e_alc_s'))
    B.box(m, [xa, y1, zbase - 16.0, xd + 90.0, y1 + 8.0, z1 + 40.0], E.MAT['tile'], layer='esc_dress', id=nid('e_alc_n'))
    B.box(m, [xa, y0, z1, xd + 90.0, y1, z1 + 8.0], E.MAT['slab'], layer='esc_dress', id=nid('e_alc_top'))
    B.box(m, [xd + 90.0, y0 - 8.0, zbase - 16.0, xd + 98.0, y1 + 8.0, z1 + 48.0], E.MAT['tile'], layer='esc_dress', id=nid('e_alc_end'))
    B.box(m, [xa, y0, zbase - 16.0, xd + 90.0, y1, zbase], E.MAT['slab'], layer='esc_dress', id=nid('e_alc_floor'))
    for k in range(5):
        B.box(m, [xa + 12.0 * k, y0, zbase, xa + 12.0 * (k + 1), y1, zbase + 10.0 * (k + 1)], E.MAT['stair'], layer='esc_dress', id=nid('e_alc_step'))
    zt = zbase + 50.0
    B.box(m, [xd, y0, zt - 16.0, xd + 90.0, y1, zt], E.MAT['slab'], layer='esc_dress', id=nid('e_booth_floor'))      # the booth cell's own floor, at the door landing's height
    B.wall(m, [xb, y0, zbase, xd, y1, z1], E.MAT['steel'], axis='y', openings=[(yc - 28.0, yc + 28.0, zt + 30.0, zt + 100.0)], layer='esc_dress', id=nid('e_alc_door'))
    S.add('w/glass_clear_generic_01', P.bevel_box(xb + 2.0, yc - 28.0, zt + 30.0, xb + 4.0, yc + 28.0, zt + 100.0, c=0.2, top=0.2))
    for kk in range(1, 6):
        rod((xb - 0.6, yc - 28.0 + kk * 56.0 / 6.0, zt + 30.0), (xb - 0.6, yc - 28.0 + kk * 56.0 / 6.0, zt + 100.0), r=0.35)
    for kk in range(1, 5):
        rod((xb - 0.6, yc - 28.0, zt + 30.0 + kk * 70.0 / 5.0), (xb - 0.6, yc + 28.0, zt + 30.0 + kk * 70.0 / 5.0), r=0.35)
    gx = E.XE + 2.0
    for yy in [y0 + 4.0 + 8.0 * k for k in range(int((y1 - y0 - 8.0) / 8.0) + 1)]:
        rod((gx, yy, z0), (gx, yy, z1), r=0.8, mat=E.MAT['steel'])
    for zz in (z0 + 2.0, (z0 + z1) / 2.0, z1 - 2.0):
        rod((gx, y0, zz), (gx, y1, zz), r=1.2, mat=E.MAT['steel'])
    B.clip(m, [E.XE - 1.0, y0, z0 - 20.0, E.XE + 5.0, y1, z1 + 10.0], layer='esc_dress', id=nid('e_alc_grille_clip'))
    bx = xd + 28.0
    place('p7_cai_chair_wood', bx, yc, yaw=180.0, z=zt, id=nid('e_booth_chair'))
    place('me_hanging_clothes_sweater_brown', bx + 6.0, yc, yaw=180.0, z=zt + 18.0, id=nid('e_booth_cardigan'))
    place('lab_desk_02', bx + 36.0, yc, yaw=90.0, z=zt, id=nid('e_booth_desk'))
    m.use('esc_lights')
    place('p7_light_lamp_desk_vintage_01_on', bx + 36.0, yc + 12.0, z=zt + 31.0, id=nid('e_booth_lamp'))
    B.light(m, (bx + 34.0, yc + 12.0, zt + 52.0), color=(1.0, 0.1, 0.05), radius=190.0, intensity=1.2, group='power', type='omni', runtime=True, bake=False, layer='esc_lights', id=nid('e_booth_red'))      # the red lamp: a real light, runtime only
    B.fixture(m, 'exit_sign', (E.XE, yc, z1 + 14.0), facing=180.0, layer='esc_lights', id=nid('e_exit'))
    m.use('esc_dress')
    # ---- floor props, litter, the two floor grates at the foot
    place('street_trashcan_metal_old_iw6_havok', E.XW + 22.0, 2430.0, z=E.Z_FOOT, clip=True, id=nid('e_bin'))
    place('sign_wet_floor', -706.0, 2446.0, yaw=20.0, z=E.Z_FOOT, clip=True, id=nid('e_wet'))
    for x, y in ((-740.0, 2432.0), (-300.0, 2446.0), (-480.0, 2452.0)):
        place('food_trash_cigarettes', x, y, z=E.Z_FOOT, id=nid('e_butts'))
    place('com_janitor_bucket_mop_iw6', -430.0, 3140.0, yaw=200.0, id=nid('e_mop'))
    for x in (-600.0, -400.0):
        place('grate_catwalk_metal_02', x, 2432.0, yaw=90.0, z=E.Z_FOOT, id=nid('e_grate'))
    # ---- gameplay: the LMG at the foot (price: the level script sets the stock cost to the place's price (2000) at every frame, the purchase reads that), three wall vents, two floor grates (+ the base's 3 = 8)
    m.use('esc_gameplay')
    S_ = E.SOUP
    S_.add('w/metal_panel_painted_01_white', P.bevel_box(E.XE - 2.6, 2406.0, E.Z_FOOT + 24.0, E.XE - 0.2, 2462.0, E.Z_FOOT + 92.0, c=0.4, top=0.4))      # a pale backing plate so the red outline of the wall weapon reads on the charcoal dado
    B.wallbuy(m, (E.XE - 6.0, 2432.0, E.Z_FOOT), 'lmg', 2000, 180.0, layer='esc_gameplay', id='esc_buy_lmg')
    for side, y, z in vents:
        x = E.XW + 28.0 if side == 'w' else E.XE - 28.0
        B.spawner(m, (x, y, z), 0.0 if side == 'w' else 180.0, kind='wall', layer='esc_gameplay', id=nid('esc_spawn_vent'))
    for x in (-600.0, -400.0):
        B.spawner(m, (x, 2432.0, E.Z_FOOT), 0.0, layer='esc_gameplay', id=nid('esc_spawn_grate'))
    # ---- lights (E3): the Fare Hall's fluorescent tubes (stock `ceiling_tube`, engine spot straight down with its bounce baked, group emergency), softer and wider,
    # lower intensity, half of the 24 places dead (the stock damaged tube bodies); no soffit spots
    m.use('esc_lights')
    zs = E.REPORT['soffit']
    live = {('s', 1), ('s', 3), ('s', 4), ('s', 6), ('s', 8), ('w', 2), ('w', 5), ('w', 7), ('e', 1), ('e', 4), ('e', 6), ('e', 8)}
    inten = {('s', 1): 1.0, ('s', 3): 0.8, ('s', 4): 1.0, ('s', 6): 0.7, ('s', 8): 0.9, ('w', 2): 0.9, ('w', 5): 0.6, ('w', 7): 1.0, ('e', 1): 0.8, ('e', 4): 0.9, ('e', 6): 1.0, ('e', 8): 0.7}
    nd = 0
    for lane, xl in (('w', -720.0), ('s', -500.0), ('e', -280.0)):
        for k in range(1, 9):
            y = E.Y_F0 + 80.0 * (k - 1) + 40.0
            if (lane, k) in live:
                ids = B.fixture(m, 'ceiling_tube', (xl, y, zs[k]), 0.0, bake='baked', group='emergency', layer='esc_lights', id=nid('e_tube'))
                FD.key(m, ids, 0.30 * inten[(lane, k)], radius=340.0, inner=22.0, outer=52.0)
            else:
                B.prop(m, ('me_lightfluohang_damaged', 'me_lightfluohang', 'me_lightfluohang_onebulb')[nd % 3], (xl, y, zs[k] + 0.5), yaw=0.0 if nd % 2 else 90.0, layer='esc_lights', id=nid('e_deadtube'))
                nd += 1
    ids = B.fixture(m, 'ceiling_tube', (-500.0, 3152.0, 300.0), 0.0, bake='baked', group='emergency', layer='esc_lights', id=nid('e_tube'))
    FD.key(m, ids, 0.30, radius=340.0, inner=22.0, outer=52.0)
    ids = B.fixture(m, 'ceiling_tube_blue', (-500.0, 2430.0, zs[0]), 0.0, bake='baked', group='emergency', layer='esc_lights', id=nid('e_tube_blue'))
    FD.key(m, ids, 0.30, radius=340.0, inner=22.0, outer=52.0)
    B.fixture(m, 'wall_sconce', (E.XE, 2432.0, E.Z_FOOT + 112.0), 180.0, bake='baked', group='emergency', intensity=0.5, radius=0.8, layer='esc_lights', id=nid('e_lmg_sconce'))      # over the wall weapon
    dressing(E, m, place)
    E.REPORT['vents'] = [(s, round(y), round(z, 1)) for s, y, z in vents]


def dressing(E, m, place):
    """E3: the gala crowd went down here at 23:30. Stock models only, render only (no collision: the proven routes stay as they are). Not evenly sprinkled: drifts at the stair's
    foot and the wall feet, a trampled trail of programmes and paper down the stair, balloons and streamers under the soffit, and a few things that tell it (a dropped bouquet,
    gift wrap, a knocked bin, the cleaner's bucket, cones, an out-of-service barrier at the head of one escalator)"""
    m.use('esc_dress')
    rng = random.Random(1984)
    n0 = sum(1 for o in m.objects() if o['kind'] == 'prop')

    def tread(y):
        """the top of the step under y on the flight, else the landing's floor"""
        if y < E.Y_F0:
            return E.Z_FOOT
        if y >= E.Y_F1:
            return 0.0
        return E.Z_FOOT + E.RISE * (int((y - E.Y_F0) // E.RUN) + 1)

    def put(model, x, y, yaw=None, z=None, scale=1.0, tag='e3'):
        place(model, x, y, yaw=rng.uniform(0.0, 360.0) if yaw is None else yaw, z=tread(y) if z is None else z, scale=scale, id=nid('e3_' + tag))

    def step_y(k, f=0.5):
        return E.Y_F0 + E.RUN * (k + f)

    PAPER = ['newspaper_single_fn_01', 'office_paper_piece01_iw6', 'afr_paper_memo_static', 'com_debris_paper_single_brn_iw6_03', 'zombies_clipboard_wpaper', 'newspaper_single_fn_01']
    LANE_S = (-642.0, -358.0)
    LANE_W = (-772.0, -672.0)
    LANE_E = (-330.0, -228.0)
    # 1. the programmes and paper trampled down the stair: denser toward the foot, bunched along the step corners
    for k in range(E.STEPS):
        w = (E.STEPS - k) / float(E.STEPS)
        n = 1 if rng.random() < 0.30 + 0.5 * w else 0
        n += 1 if rng.random() < 0.55 * w else 0
        for _ in range(n):
            xb = rng.choice((LANE_S[0] + rng.uniform(0.0, 40.0), LANE_S[1] - rng.uniform(0.0, 40.0), rng.uniform(*LANE_S)))
            put(rng.choice(PAPER), xb, step_y(k, rng.uniform(0.25, 0.75)), tag='trail')
    # 2. the escalators: a few sheets, cups and a bottle that rode up and down
    for lane, cnt in ((LANE_W, 7), (LANE_E, 9)):
        for _ in range(cnt):
            k = rng.randrange(0, E.STEPS)
            put(rng.choice(PAPER + ['cup_paper_open_iw6', 'ma_cup_stack', 'p7_bottle_glass_wine_broken_01', 'food_trash_can_soda_01']), rng.uniform(*lane), step_y(k), tag='esc')
    # 3. the foot of the stair: the crowd piled up
    for x, y in ((-560.0, 2452.0), (-500.0, 2444.0), (-440.0, 2456.0), (-520.0, 2470.0), (-470.0, 2432.0), (-600.0, 2464.0), (-400.0, 2468.0), (-380.0, 2440.0)):
        put(rng.choice(PAPER + ['com_debris_paper_iw6_01', 'com_debris_paper_iw6_02']), x + rng.uniform(-14, 14), y + rng.uniform(-8, 8), tag='foot')
    for x, y, mdl in ((-460.0, 2448.0, 'p7_debris_clothing_pants_02'), (-590.0, 2440.0, 'p7_debris_clothing_tshirts_01_dirty'), (-420.0, 2470.0, 'clothing_jumpsuit_ground_tangled_dirty'),
                      (-720.0, 2450.0, 'p7_debris_clothing_tshirts_02'), (-300.0, 2462.0, 'misc_luxury_bag_01'), (-640.0, 2462.0, 'misc_duffelbag_01'), (-530.0, 2454.0, 'misc_luxury_bag_03')):
        put(mdl, x, y, tag='drop')
    for x, y in ((-650.0, 2444.0), (-540.0, 2438.0), (-350.0, 2452.0), (-330.0, 2436.0), (-700.0, 2470.0), (-560.0, 2475.0)):
        put(rng.choice(['cup_paper_open_iw6', 'ma_cup_stack', 'food_trash_can_soda_01', 'p7_glassware_wine_01', 'p7_bottle_glass_wine_open_01', 'food_trash_burger_box_01_open']), x, y, tag='foot')
    # a bin knocked over by the crowd, its rubbish out of it
    B.prop(m, 'street_trashcan_metal_old_iw6_havok', (-728.0, 2452.0, E.Z_FOOT + 12.5), angles=[0.0, 70.0, 90.0], layer='esc_dress', id=nid('e3_bin_over'))
    for x, y, mdl in ((-704.0, 2476.0, 'com_trashbag2_black'), (-690.0, 2462.0, 'food_trash_bag_chips_01'), (-712.0, 2488.0, 'food_trash_container_02_open'), (-684.0, 2480.0, 'food_trash_burger_box_01_open')):
        put(mdl, x, y, tag='spill')
    # the cleaner's bucket and two cones at the foot; the cleaning boxes against the east wall
    put('com_janitor_bucket_mop_iw6', -352.0, 2428.0, yaw=215.0, tag='bucket')
    put('traffic_cone_sml_01', -330.0, 2452.0, yaw=0.0, tag='cone')
    put('traffic_cone_sml_01', -376.0, 2476.0, yaw=40.0, tag='cone')
    for x, y, mdl in ((-246.0, 2490.0, 'p7_box_cardboard_c_closed'), (-248.0, 2468.0, 'com_copypaper_box'), (-244.0, 2506.0, 'p7_box_cardboard_d_open01')):
        put(mdl, x, y, yaw=90.0 + rng.uniform(-12, 12), tag='box')
    # 4. the head of the stair: the out-of-service barrier across the west escalator, cones, the dropped bouquet and gift wrap, a lost hard hat, litter at the wall feet
    place('barrier_airport_security_gate_01', -720.0, E.Y_F1 + 22.0, yaw=90.0, z=0.0, id=nid('e3_barrier'))
    for x, y in ((-770.0, E.Y_F1 + 34.0), (-672.0, E.Y_F1 + 34.0), (-720.0, E.Y_F1 + 58.0)):
        put('traffic_cone_sml_01', x, y, yaw=rng.uniform(0, 90), tag='cone')
    put('iw7_foliage_flower_bouquet_jar_01', -588.0, step_y(34), yaw=20.0, tag='bouquet')
    put('iw7_foliage_flower_bouquet_jar_01', -604.0, 3098.0, yaw=200.0, tag='bouquet')
    for x, y in ((-510.0, step_y(30)), (-420.0, step_y(37)), (-470.0, 3140.0)):
        put(rng.choice(['toy_gift_wrap_02', 'toy_gift_wrap_01']), x, y, tag='gift')
    put('construction_hardhat', -380.0, 3150.0, tag='hat')
    for x, y, mdl in ((-440.0, 3136.0, 'com_janitor_bucket_mop_iw6'), (-340.0, 3158.0, 'misc_duffelbag_01'), (-560.0, 3162.0, 'misc_luxury_bag_02'), (-300.0, 3140.0, 'p7_debris_clothing_pants_02')):
        put(mdl, x, y, tag='top')
    for _ in range(12):
        put(rng.choice(PAPER + ['cup_paper_open_iw6', 'food_trash_cigarettes']), rng.uniform(-770.0, -230.0), rng.uniform(E.Y_F1 + 6.0, 3176.0), tag='toplit')
    # 5. dirt heaps at the wall feet (landings, corners): the stock dirt pile and rubble, small
    for x, y in ((-770.0, 2424.0), (-230.0, 2420.0), (-776.0, 2470.0), (-224.0, 2472.0), (-772.0, 3134.0), (-228.0, 3140.0), (-776.0, 3176.0), (-224.0, 3178.0), (-420.0, 3182.0), (-600.0, 3182.0)):
        put('p7_debris_asphalt_and_dirt_pile', x, y, scale=rng.uniform(0.32, 0.5), tag='dirt')
    for x, y in ((-740.0, 3126.0), (-262.0, 3128.0), (-696.0, 2426.0)):
        put('debris_concrete_rubble_sm_11', x, y, scale=0.8, tag='rubble')
    # 6. the locked side stair: litter on its steps
    for k in range(5):
        if rng.random() < 0.7:
            xx = E.XE + 16.0 + 12.0 * k + 6.0
            place(rng.choice(PAPER[:4] + ['cup_paper_open_iw6']), xx, 2794.0 + rng.uniform(-30.0, 30.0), yaw=rng.uniform(0, 360), z=E.ALC_Z0 - 24.0 + 10.0 * (k + 1), id=nid('e3_alc'))
    # 7. the party: balloons stuck under the soffit, streamers hanging from it, the banner across the top landing
    zs = E.REPORT['soffit']
    for k, (xb, mdl) in enumerate(((-770.0, 'balloon_on_string_1_red'), (-300.0, 'balloon_on_string_2_yellow'), (-690.0, 'balloon_on_string_3_blue'), (-230.0, 'balloon_on_string_4_orange'),
                                   (-520.0, 'balloon_on_string_1_red'), (-420.0, 'balloon_on_string_3_blue'))):
        seg = [2, 3, 5, 6, 7, 8][k]
        yb = E.Y_F0 + 80.0 * (seg - 1) + 30.0 + rng.uniform(0.0, 20.0)
        place(mdl, xb, yb, yaw=rng.uniform(0, 360), z=zs[seg] - 53.0, id=nid('e3_balloon'))
    for k, (xb, mdl) in enumerate(((-760.0, 'decor_balloon_single_red'), (-240.0, 'decor_balloon_single_blue'), (-650.0, 'decor_balloon_single_blue'), (-350.0, 'decor_balloon_single_red'),
                                   (-700.0, 'decor_balloon_single_red'), (-270.0, 'decor_balloon_single_red'), (-560.0, 'decor_balloon_single_blue'))):
        seg = [1, 2, 4, 5, 6, 7, 8][k]
        yb = E.Y_F0 + 80.0 * (seg - 1) + 66.0 + rng.uniform(0.0, 8.0)         # tucked against the riser of the next step
        place(mdl, xb, yb, yaw=0.0, z=zs[seg] - 11.0, id=nid('e3_balloon'))
    for k in range(14):
        seg = rng.randrange(1, 9)
        xx = rng.choice((rng.uniform(-770, -670), rng.uniform(-640, -360), rng.uniform(-330, -228)))
        yy = E.Y_F0 + 80.0 * (seg - 1) + rng.uniform(8.0, 70.0)
        B.prop(m, 'hanging_wires_01_multicolored', (round(xx, 1), round(yy, 1), zs[seg] + 0.5), yaw=rng.uniform(0, 360), layer='esc_dress', id=nid('e3_streamer'))
    for xb in (-784.0, -516.0):
        B.prop(m, 'decor_ph_street_banner_flags_01_plain', (xb, 3128.0, 244.0), yaw=0.0, layer='esc_dress', id=nid('e3_banner'))
    E.REPORT['e3_props'] = sum(1 for o in m.objects() if o['kind'] == 'prop') - n0
