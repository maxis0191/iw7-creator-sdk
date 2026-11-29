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
AD_WEST = ['lightbox_orbit.png', None, 'lightbox_lodestar.png', 'lightbox_channel9.png', None, 'lightbox_zero_line.png']
AD_EAST = ['lightbox_zero_line.png', 'lightbox_channel9.png', None, 'lightbox_orbit.png', 'lightbox_lodestar.png', None]
VENT_AT = {('w', 3), ('e', 1), ('w', 5)}              # ad slots with a wall vent under the box (the three wall spawners)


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
    # handrails along the tread line: both dividers and both walls, with end posts
    for xc, off in (((E.DIVS['div_w'][0] + E.DIVS['div_w'][1]) / 2.0, 41.5), ((E.DIVS['div_e'][0] + E.DIVS['div_e'][1]) / 2.0, 41.5), (E.XW + 5.0, 34.0), (E.XE - 5.0, 34.0)):
        ra, rb = (E.Y_F0 + 112.0, E.Y_F1 - 112.0) if xc in (-656.0, -344.0) else (E.Y_F0, E.Y_F1)
        rod((xc, ra, zf(ra) + off), (xc, rb, zf(rb) + off))
        for yy in (ra, rb):
            rod((xc, yy, zf(yy) + off), (xc, yy, zf(yy) + 2.0), r=1.8)
    # comb plates and out-of-service barriers on both escalators
    for tag in ('esc_w', 'esc_e'):
        x0, x1 = L[tag]
        S.add(E.MAT['dark'], P.bevel_box(x0, E.Y_F0 - 6.0, E.Z_FOOT, x1, E.Y_F0 + 2.0, E.Z_FOOT + 1.6, c=0.3, top=0.3))
        S.add(E.MAT['dark'], P.bevel_box(x0, E.Y_F1 - 2.0, 0.0, x1, E.Y_F1 + 6.0, 1.6, c=0.3, top=0.3))
        place('barrier_pedestrian_01', (x0 + x1) / 2.0, E.Y_F1 + 24.0, clip=True, id=nid('e_barrier'))
    # advertising boxes: twelve down the walls following the slope; four existing pictures lit, the unused boxes dead
    vents = []
    for side, seq in (('w', AD_WEST), ('e', AD_EAST)):
        for k, pic in enumerate(seq):
            y = E.Y_F0 + 90.0 + 100.0 * k + (40.0 if side == 'e' else 0.0)
            zc = zf(y) + 112.0
            x0, x1, nx = (E.XW, E.XW + 8.0, 1.0) if side == 'w' else (E.XE - 8.0, E.XE, -1.0)
            S.add('w/metal_aluminum_brushed_clearcoat', P.bevel_box(x0, y - 27.0, zc - 38.0, x1, y + 27.0, zc + 38.0, c=0.6, top=0.6))
            fx = x1 + 0.6 if side == 'w' else x0 - 0.6
            if pic:
                B.sign(m, image=os.path.join(ART, pic), at=(fx, y, zc), normal=(nx, 0.0, 0.0), size=(48.0, 72.0), lamp=0.3, layer='esc_dress', id=nid('e_ad'))
            else:
                q = [(fx, y - 24.0, zc - 36.0), (fx, y + 24.0, zc - 36.0), (fx, y + 24.0, zc + 36.0), (fx, y - 24.0, zc + 36.0)]
                S.add(E.MAT['dark'], P.quad(*q) if nx > 0 else P.quad(*q[::-1]))
            if (side, k) in VENT_AT:
                vx = x1 if side == 'w' else x0
                za, zb = zf(y) + 14.0, zf(y) + 54.0
                S.add(E.MAT['dark'], P.bevel_box(min(vx, vx + nx * 1.4), y - 30.0, za, max(vx, vx + nx * 1.4), y + 30.0, zb, c=0.4, top=0.4))
                q = [(vx + nx * 1.6, y - 26.0, za + 4.0), (vx + nx * 1.6, y + 26.0, za + 4.0), (vx + nx * 1.6, y + 26.0, zb - 4.0), (vx + nx * 1.6, y - 26.0, zb - 4.0)]
                S.add('w/metal_vent_02', P.quad(*q) if nx > 0 else P.quad(*q[::-1]))
                vents.append((side, y, zf(y) + 8.0))
    # ---- the locked side stair (east wall, half-way): grille, six steps, steel door with a wired pane, the booth's back behind
    y0, y1, z0, z1 = E.ALC_Y0, E.ALC_Y1, E.ALC_Z0, E.ALC_Z1
    yc = (y0 + y1) / 2.0
    xa = E.XE + 16.0
    xb = xa + 96.0
    xd = xb + 8.0
    zbase = z0 - 24.0
    B.box(m, [xa, y0 - 8.0, zbase - 16.0, xd + 90.0, y0, z1 + 40.0], E.MAT['tile'], layer='esc_dress', id=nid('e_alc_s'))
    B.box(m, [xa, y1, zbase - 16.0, xd + 90.0, y1 + 8.0, z1 + 40.0], E.MAT['tile'], layer='esc_dress', id=nid('e_alc_n'))
    B.box(m, [xa, y0, z1, xd + 90.0, y1, z1 + 8.0], E.MAT['slab'], layer='esc_dress', id=nid('e_alc_top'))
    B.box(m, [xd + 90.0, y0 - 8.0, zbase - 16.0, xd + 98.0, y1 + 8.0, z1 + 48.0], E.MAT['tile'], layer='esc_dress', id=nid('e_alc_end'))
    B.box(m, [xa, y0, zbase - 16.0, xd + 90.0, y1, zbase], E.MAT['slab'], layer='esc_dress', id=nid('e_alc_floor'))
    for k in range(6):
        B.box(m, [xa + 14.0 * k, y0, zbase, xa + 14.0 * (k + 1), y1, zbase + 10.0 * (k + 1)], E.MAT['stair'], layer='esc_dress', id=nid('e_alc_step'))
    zt = zbase + 60.0
    B.wall(m, [xb, y0, zbase, xd, y1, z1], E.MAT['steel'], axis='y', openings=[(yc - 16.0, yc + 16.0, zt + 40.0, zt + 92.0)], layer='esc_dress', id=nid('e_alc_door'))
    S.add('w/glass_clear_generic_01', P.bevel_box(xb + 2.0, yc - 16.0, zt + 40.0, xb + 4.0, yc + 16.0, zt + 92.0, c=0.2, top=0.2))
    for kk in range(1, 6):
        rod((xb - 0.6, yc - 16.0 + kk * 32.0 / 6.0, zt + 40.0), (xb - 0.6, yc - 16.0 + kk * 32.0 / 6.0, zt + 92.0), r=0.35)
    for kk in range(1, 5):
        rod((xb - 0.6, yc - 16.0, zt + 40.0 + kk * 52.0 / 5.0), (xb - 0.6, yc + 16.0, zt + 40.0 + kk * 52.0 / 5.0), r=0.35)
    gx = E.XE + 2.0
    for yy in [y0 + 4.0 + 8.0 * k for k in range(int((y1 - y0 - 8.0) / 8.0) + 1)]:
        rod((gx, yy, z0), (gx, yy, z1), r=0.8, mat=E.MAT['steel'])
    for zz in (z0 + 2.0, (z0 + z1) / 2.0, z1 - 2.0):
        rod((gx, y0, zz), (gx, y1, zz), r=1.2, mat=E.MAT['steel'])
    B.clip(m, [E.XE - 1.0, y0, z0 - 20.0, E.XE + 5.0, y1, z1 + 10.0], layer='esc_dress', id=nid('e_alc_grille_clip'))
    bx = xd + 40.0
    place('p7_cai_chair_wood', bx, yc, yaw=180.0, z=zt, id=nid('e_booth_chair'))
    place('me_hanging_clothes_sweater_brown', bx + 6.0, yc, yaw=180.0, z=zt + 18.0, id=nid('e_booth_cardigan'))
    place('lab_desk_02', bx + 40.0, yc, yaw=90.0, z=zt, id=nid('e_booth_desk'))
    m.use('esc_lights')
    B.fixture(m, 'desk_lamp', (bx + 40.0, yc + 14.0, zt + 33.0), 0.0, color=(1.0, 0.14, 0.08), layer='esc_lights', id=nid('e_booth_red'))      # the red lamp on the desk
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
    for y, zi in ((2540.0, 1), (2700.0, 3), (2860.0, 5), (3020.0, 7)):
        B.fixture(m, 'ceiling_tube', (-500.0, y, zs[zi]), 0.0, layer='esc_lights', id=nid('e_tube'))
    B.fixture(m, 'ceiling_tube', (-500.0, 3140.0, 300.0), 0.0, layer='esc_lights', id=nid('e_tube'))
    B.fixture(m, 'ceiling_tube_blue', (-500.0, 2430.0, zs[0]), 0.0, layer='esc_lights', id=nid('e_tube_blue'))
    E.REPORT['vents'] = [(s, round(y), round(z, 1)) for s, y, z in vents]
