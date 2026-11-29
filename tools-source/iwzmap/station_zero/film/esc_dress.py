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
            sloped(xs0, xs1, E.Y_F0, E.Y_F1, 6.0, 38.0, ALU)          # the glass-and-steel panel, drawn as brushed steel
            sloped(xs0, xs1, E.Y_F0, E.Y_F1, 0.0, 6.0, ALU)           # skirt
            belt((xs0 + xs1) / 2.0, E.Y_F0, E.Y_F1, 42.0)
            pts = [(E.Y_F0, zf(E.Y_F0)), (E.Y_F1, zf(E.Y_F1)), (E.Y_F1, zf(E.Y_F1) + 44.0), (E.Y_F0, zf(E.Y_F0) + 44.0)]
            B.mesh(m, ALU, tris=E._prism(xs0, xs1, pts), mode='collision', layer='esc_dress', id=nid('e_bal_clip'))      # player and zombie clip along the whole balustrade
            for yy, d in ((E.Y_F0, -1.0), (E.Y_F1, 1.0)):
                B.clip(m, [xs0 - 1.0, yy + (-14.0 if d < 0 else 0.0), zf(yy) - 4.0, xs1 + 1.0, yy + (0.0 if d < 0 else 14.0), zf(yy) + 52.0], layer='esc_dress', id=nid('e_newel_clip'))
            for yy, d in ((E.Y_F0, -1.0), (E.Y_F1, 1.0)):            # newel: a stainless post with a black cap, flush at the comb plate
                S.add(ALU, P.bevel_box(xs0 - 1.0, yy + (-14.0 if d < 0 else 0.0), zf(yy) - 2.0, xs1 + 1.0, yy + (0.0 if d < 0 else 14.0), zf(yy) + 48.0, c=2.0, top=2.0))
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
    place('street_trashcan_metal_old_iw6_havok', E.XE - 22.0, 2440.0, z=E.Z_FOOT, clip=True, id=nid('e_bin'))
    place('sign_wet_floor', -706.0, 2446.0, yaw=20.0, z=E.Z_FOOT, clip=True, id=nid('e_wet'))
    for x, y in ((-740.0, 3140.0), (-380.0, 3142.0), (-260.0, 3120.0)):
        place('cp_disco_trash_pile_02', x, y, yaw=x, id=nid('e_litter'), scale=0.5)
    for x, y in ((-740.0, 2432.0), (-300.0, 2446.0), (-480.0, 2452.0)):
        place('food_trash_cigarettes', x, y, z=E.Z_FOOT, id=nid('e_butts'))
    place('com_janitor_bucket_mop_iw6', -430.0, 3140.0, yaw=200.0, id=nid('e_mop'))
    for x in (-600.0, -400.0):
        place('grate_catwalk_metal_02', x, 2432.0, yaw=90.0, z=E.Z_FOOT, id=nid('e_grate'))
    # ---- gameplay: the LMG at the foot, three wall vents, two floor grates (+ the base's 3 = 8)
    m.use('esc_gameplay')
    B.wallbuy(m, (E.XE - 6.0, 2432.0, E.Z_FOOT), 'lmg', 2000, 180.0, layer='esc_gameplay', id='esc_buy_lmg')
    for side, y, z in vents:
        x = E.XW + 28.0 if side == 'w' else E.XE - 28.0
        B.spawner(m, (x, y, z), 0.0 if side == 'w' else 180.0, kind='wall', layer='esc_gameplay', id=nid('esc_spawn_vent'))
    for x in (-600.0, -400.0):
        B.spawner(m, (x, 2432.0, E.Z_FOOT), 0.0, layer='esc_gameplay', id=nid('esc_spawn_grate'))
    # ---- lights: hung tubes in the soffit, the platform's cold tube at the foot
    m.use('esc_lights')
    zs = E.REPORT['soffit']
    for xl, inten in ((-720.0, 0.6), (-500.0, 0.7), (-280.0, 0.6)):      # straight down on the lane centres; the fixture's own spot (35 / 80), runtime only: no baked wall light
        for k in (1, 3, 5, 7):
            y = E.Y_F0 + 80.0 * (k - 1) + 40.0
            B.fixture(m, 'ceiling_tube', (xl, y, zs[k]), 0.0, intensity=inten, bake='runtime', layer='esc_lights', id=nid('e_tube'))
    B.fixture(m, 'ceiling_tube', (-500.0, 3150.0, 300.0), 0.0, intensity=0.7, bake='runtime', layer='esc_lights', id=nid('e_tube'))
    B.fixture(m, 'ceiling_tube_blue', (-500.0, 2430.0, zs[0]), 0.0, layer='esc_lights', id=nid('e_tube_blue'))
    E.REPORT['vents'] = [(s, round(y), round(z, 1)) for s, y, z in vents]
