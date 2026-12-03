r"""parlour_furnish: the Parlour's furniture and light (P1, 3 Dec 2026): what the room IS, readable in one glance.

The Atmospheric's booking and dispatch salon, 1893: a waiting room with a ticket window and a queue, a parcel wall, a tea table, groups of tables and chairs where the passengers
waited to be tuned, luggage waiting for the Post, a telephone kiosk, palms, pictures, a notice board, rugs under every island; and over it the apocalypse: tables stacked and
planked over the ticket wicket, chairs thrown over, the Lodestar crew's sandbags, a tipped trolley. Light: motivated warm chandeliers and table lamps (pools on the floor), the
wall sconces turned down (the hard cones were painted-looking), the Vault doorway lit from inside.

STOCK models (the union of every zone's parts files) and STOCK materials only. Never paper-pile models. `put()` refuses any footprint that touches a gameplay keep-out
rectangle (doors, buys, hatch, spawners, the mouth, the capsule, the horn ring, the dispatch desk) and reports it.

    called by west_parlour.build:  parlour_furnish.furnish(m, WP)   with WP the west_parlour module (kit, materials, constants)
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

# gameplay keep-outs (x0, y0, x1, y1): nothing with a footprint touches them
KEEP = {
    'd10': (-3800.0, 2630.0, -3590.0, 2870.0), 'd9': (-3665.0, 2600.0, -3505.0, 2705.0), 'buy': (-3335.0, 2600.0, -3245.0, 2715.0), 'hatch': (-2565.0, 2600.0, -2450.0, 2715.0),
    'ticket_spawn': (-2690.0, 2600.0, -2595.0, 2725.0), 'sp_a': (-3695.0, 2645.0, -3605.0, 2735.0), 'sp_b': (-3345.0, 3255.0, -3255.0, 3345.0), 'sp_c': (-2245.0, 2655.0, -2155.0, 2745.0),
    'sp_d': (-3545.0, 3295.0, -3455.0, 3395.0), 'sp_e': (-2395.0, 3255.0, -2305.0, 3345.0), 'sp_w': (-3800.0, 3285.0, -3700.0, 3375.0), 'mouth': (-2250.0, 3025.0, -2064.0, 3395.0),
    'capsule': (-3720.0, 3020.0, -3590.0, 3320.0), 'horn': (-3345.0, 2860.0, -3165.0, 2940.0), 'ring': (-3190.0, 2750.0, -2890.0, 3050.0), 'desk': (-2890.0, 2970.0, -2550.0, 3100.0),
    'ticket': (-3070.0, 2600.0, -2750.0, 2650.0), 'forks': (-3710.0, 3380.0, -3330.0, 3400.0),
}


class Furn:
    def __init__(self, m, WP):
        self.m, self.WP, self.K, self.n = m, WP, WP.K, {}
        self.F = WP.F
        self.skipped = []
        self.placed = 0

    # ---------------------------------------------------------------- placement
    def put(self, model, x, y, z=None, yaw=0.0, scale=1.0, clip=None, keep=True, angles=None, layer='pa_dress', tag=None, w=None):
        """a stock model with the middle of its footprint at (x, y), its lowest point on z (default the floor), yaw about the middle; clip True = footprint to 72 high"""
        p = XPARTS.get(model)
        if not p:
            self.WP.REPORT.setdefault('unknown_models', []).append(model)
            return None
        z = self.F if z is None else z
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
        B = self.WP.B
        return B.prop(self.m, model, (round(ox, 2), round(oy, 2), round(z - mn[2], 2)), yaw=yaw, scale=scale, angles=angles, clip=cl, layer=layer,
                      id=tag or 'pa_f_%s_%d' % (model[:22], self.n[model]))

    def free(self, x0, y0, x1, y1):
        for nm, (kx0, ky0, kx1, ky1) in KEEP.items():
            if x0 < kx1 and x1 > kx0 and y0 < ky1 and y1 > ky0:
                return False
        return True

    def rug(self, x0, y0, x1, y1, outer='walnut', inner='carpet_r', border=7.0):
        WP, K, F = self.WP, self.K, self.F
        K.soup.add(WP.MAT[outer], WP.P.bevel_box(x0, y0, F + 0.05, x1, y1, F + 0.55, c=1.0, top=0.3))
        K.soup.add(WP.MAT[inner], WP.P.bevel_box(x0 + border, y0 + border, F + 0.5, x1 - border, y1 - border, F + 0.8, c=1.0, top=0.3))

    # ---------------------------------------------------------------- a table group
    def table_group(self, cx, cy, yaw=0.0, chairs=4, lamp=True, tea=True, tipped=(), table='p7_table_oriental_wood_01', rugsize=None, chair='p7_cai_chair_wood', tag='g'):
        """a table (long axis along y at yaw 0) with chairs facing it; `tipped` = indices of chairs thrown over; lamp and tea set on the top"""
        F = self.F
        t = self.put(table, cx, cy, yaw=yaw, clip=True, keep=True, tag='pa_%s_table' % tag)
        if t is None:
            return False
        a = math.radians(yaw)
        ux, uy = -math.sin(a), math.cos(a)            # along the table's long axis
        vx, vy = math.cos(a), math.sin(a)             # across
        spots = [(32.0, -16.0), (-32.0, 16.0), (0.0, 52.0), (0.0, -52.0), (32.0, 16.0), (-32.0, -16.0)]
        for k, (across, along) in enumerate(spots[:chairs]):
            ox, oy = vx * across + ux * along, vy * across + uy * along
            px, py = cx + ox, cy + oy
            yw = math.degrees(math.atan2(-oy, -ox))
            if k in tipped:
                self.put(chair, px + 10.0, py + 6.0, z=F + 6.0, yaw=yw + 25.0, angles=[0.0, yw + 25.0, 84.0], keep=True, tag='pa_%s_chair_%d' % (tag, k))
            else:
                self.put(chair, px, py, yaw=yw, keep=True, tag='pa_%s_chair_%d' % (tag, k))
        if lamp:
            self.put('p7_light_lamp_desk_vintage_01_on', cx + ux * 14.0, cy + uy * 14.0, z=F + 40.0, yaw=yaw, tag='pa_%s_lamp' % tag, keep=False)
        if tea:
            self.put('p7_cup_glass', cx - ux * 12.0 + vx * 5.0, cy - uy * 12.0 + vy * 5.0, z=F + 40.0, keep=False, tag='pa_%s_cup_a' % tag)
            self.put('p7_cup_coffee_mug', cx - ux * 20.0 - vx * 6.0, cy - uy * 20.0 - vy * 6.0, z=F + 40.0, keep=False, tag='pa_%s_cup_b' % tag)
        return True


def furnish(m, WP):
    B, K, P, MAT, F, R = WP.B, WP.K, WP.P, WP.MAT, WP.F, WP.NC.rng(1893)
    Y0, Y1, X0, X1 = WP.Y0, WP.Y1, WP.X0, WP.X1
    f = Furn(m, WP)
    K.layer(m, 'dress')
    put = f.put

    # ---- rugs (flat, no collision): under the horn ring, the two table groups, the queue
    f.rug(-3440.0, 2770.0, -2900.0, 3040.0)
    f.rug(-2560.0, 2760.0, -2320.0, 2940.0, inner='carpet_r')
    f.rug(-3470.0, 3090.0, -3290.0, 3260.0, inner='carpet_r')
    f.rug(-3060.0, 2662.0, -2760.0, 2760.0, outer='walnut', inner='carpet_r', border=5.0)

    # ---- table groups: the passengers' waiting islands (two tipped chairs, a tea set, a lamp on each)
    f.table_group(-2440.0, 2850.0, yaw=90.0, chairs=4, tag='g1')
    f.table_group(-2640.0, 3225.0, yaw=0.0, chairs=4, tag='g3')
    f.table_group(-3170.0, 3215.0, yaw=0.0, chairs=4, tag='g4')
    f.table_group(-2880.0, 3255.0, yaw=90.0, chairs=3, tea=True, tag='g5')
    f.table_group(-3400.0, 3180.0, yaw=0.0, chairs=3, tag='g6')
    f.table_group(-3400.0, 2790.0, yaw=90.0, chairs=4, tag='g7')

    # ---- banquettes along the south wall (walnut frame, red patterned seat and back), a frame and a sconce bay over each
    def banquette(x0, x1, y_wall, depth, face_y, tag, back_h=44.0, seat_h=17.0):
        sg = face_y
        ya, yb = (y_wall, y_wall + depth) if sg > 0 else (y_wall - depth, y_wall)
        K.rbox([x0, ya, F, x1, yb, F + 6.0], MAT['walnut'], c=0.6)
        K.rbox([x0 + 2.0, ya + 2.0, F + 6.0, x1 - 2.0, yb - 2.0, F + seat_h], MAT['carpet_r'], c=2.5)
        if sg > 0:
            K.rbox([x0, ya, F + seat_h, x1, ya + 8.0, F + back_h], MAT['walnut'], c=1.2)
            K.rbox([x0 + 4.0, ya + 8.0, F + seat_h + 4.0, x1 - 4.0, ya + 12.0, F + back_h - 5.0], MAT['carpet_r'], c=1.5)
        else:
            K.rbox([x0, yb - 8.0, F + seat_h, x1, yb, F + back_h], MAT['walnut'], c=1.2)
            K.rbox([x0 + 4.0, yb - 12.0, F + seat_h + 4.0, x1 - 4.0, yb - 8.0, F + back_h - 5.0], MAT['carpet_r'], c=1.5)
        for xx in (x0 + 2.0, x1 - 8.0):
            K.rbox([xx, ya, F, xx + 6.0, yb, F + back_h + 4.0], MAT['walnut'], c=0.8)
        K.clip(m, [x0, ya, F, x1, yb, F + seat_h + 4.0], id='pa_bq_clip_' + tag, layer='pa_joinery')
    banquette(-3470.0, -3350.0, Y0, 38.0, +1, 'sa')
    banquette(-2440.0, -2300.0, Y0, 38.0, +1, 'sb')
    banquette(-3290.0, -3110.0, Y1, 38.0, -1, 'na')

    # ---- the queue to the ticket window: brass stanchions and ropes, two toppled
    qy = 2706.0
    xs = [-3052.0 + 48.0 * k for k in range(7)]
    for k, x in enumerate(xs):
        if k == 3:
            put('queue_pole_iw6', x + 8.0, qy + 14.0, z=F + 4.0, angles=[0.0, 20.0, 82.0], keep=False, tag='pa_queue_pole_down')
            continue
        put('queue_pole_iw6', x, qy, keep=False, clip=True, tag='pa_queue_pole_%d' % k)
        if k < 6 and k != 2:
            put('queue_pole_rope_a_iw6', x + 24.0, qy, z=F + 10.0, keep=False, tag='pa_queue_rope_%d' % k)

    # ---- the ticket wicket barricaded from the room: a heap of tables, planks and chairs, Lodestar sandbags
    bx, by = -2910.0, 2680.0
    put('p7_cai_work_table_wood_01_bare', bx, by, z=F + 22.0, yaw=0.0, angles=[0.0, 0.0, 90.0], clip=False, keep=False, tag='pa_barr_table_a')
    put('p7_cai_work_table_wood_03_bare', bx - 40.0, by + 4.0, z=F, yaw=10.0, clip=True, keep=False, tag='pa_barr_table_b')
    for k in range(3):
        put('mil_sandbag_desert_long', bx + 44.0, by - 8.0 + 4.0 * k, z=F + 11.0 * k, yaw=90.0, clip=True if k == 0 else False, keep=False, tag='pa_barr_bag_%d' % k)
    put('cp_town_wood_plank_old_96_splintered', bx - 6.0, by + 18.0, z=F + 50.0, yaw=8.0, angles=[0.0, 8.0, 40.0], keep=False, tag='pa_barr_plank_a')
    put('cp_town_wood_plank_old_96_splintered', bx + 14.0, by + 22.0, z=F + 44.0, yaw=84.0, angles=[0.0, 84.0, 55.0], keep=False, tag='pa_barr_plank_b')
    for k, (ox, oy, yw, ro) in enumerate(((-96.0, 6.0, 140.0, 82.0), (-30.0, -14.0, 20.0, 88.0), (58.0, -2.0, 300.0, 78.0), (-66.0, 30.0, 250.0, 84.0))):
        put('p7_cai_chair_wood', bx + ox, by + oy, z=F + 6.0, yaw=yw, angles=[0.0, yw, ro], keep=False, tag='pa_barr_tipped_%d' % k)
    put('com_restaurantchair_1', bx - 80.0, by - 4.0, z=F + 6.0, yaw=200.0, angles=[0.0, 200.0, 80.0], keep=False, tag='pa_barr_chair')

    # ---- the parcel wall on the east wall (y 2740..2990): a walnut pigeonhole case, parcels in the cells
    cx0, cx1 = X1 - 26.0, X1 - 2.0
    cy0, ch = 2742.0, 40.0
    cols, rows = 7, 5
    cw = 36.0
    z0 = F + 8.0
    K.rbox([cx0 - 2.0, cy0 - 6.0, F, cx1, cy0 + cols * cw + 6.0, z0], MAT['walnut'], c=0.6)
    K.rbox([cx0 - 3.0, cy0 - 8.0, z0 + rows * ch, cx1 + 1.0, cy0 + cols * cw + 8.0, z0 + rows * ch + 8.0], MAT['walnut'], c=0.8)
    for r in range(rows + 1):
        K.rbox([cx0, cy0 - 4.0, z0 + r * ch, cx1, cy0 + cols * cw + 4.0, z0 + r * ch + 2.0], MAT['walnut2'], c=0.2)
    for c in range(cols + 1):
        K.rbox([cx0, cy0 + c * cw - 1.0, z0, cx1, cy0 + c * cw + 1.0, z0 + rows * ch], MAT['walnut2'], c=0.2)
    K.rbox([cx1 - 1.0, cy0 - 4.0, z0, cx1, cy0 + cols * cw + 4.0, z0 + rows * ch], MAT['walnut2'], c=0.1)
    K.clip(m, [cx0 - 3.0, cy0 - 8.0, F, cx1, cy0 + cols * cw + 8.0, F + 120.0], id='pa_parcel_clip', layer='pa_joinery')
    pk = ['p7_box_cardboard_c_closed', 'p7_box_cardboard_d_closed', 'p7_box_cardboard_b_closed', 'p7_box_cardboard_d_open01', 'p7_crate_wood_01_short', 'crate_wood_closed_iw6']
    for r in range(rows):
        for c in range(cols):
            if (r * 5 + c * 3) % 7 in (2, 5):
                continue
            put(pk[(r + c * 2) % len(pk)], cx0 + 10.0, cy0 + c * cw + cw / 2.0, z=z0 + r * ch + 2.0, yaw=R.choice((0.0, 90.0)) + R.uniform(-8, 8), keep=False, scale=0.75, tag='pa_parcel_%d_%d' % (r, c))
    B.sign(m, text=WP.copy_get('pa_parcels', 'PARCELS - WEIGH BEFORE ADDRESSING'), at=(cx0 - 3.5, cy0 + cols * cw / 2.0, z0 + rows * ch + 20.0), normal=(-1.0, 0.0, 0.0), size=(170.0, 11.0), font='bahnschrift',
           color=[0.1, 0.07, 0.03], background=[0.88, 0.78, 0.45], layer='pa_joinery', id='pa_sign_parcels')


    # ---- the central island: a round velvet banquette (the ring seat) round a brass-capped column and a palm, under its own chandelier; runner rugs on the lanes
    icx, icy, ir = -2740.0, 2830.0, 52.0
    f.rug(icx - 105.0, icy - 105.0, icx + 105.0, icy + 105.0)
    import math as _m
    segs = 14
    for k in range(segs):
        a0, a1 = 2 * _m.pi * k / segs, 2 * _m.pi * (k + 0.82) / segs
        pa = (icx + ir * _m.cos(a0), icy + ir * _m.sin(a0)); pb = (icx + ir * _m.cos(a1), icy + ir * _m.sin(a1))
        mx, my = (pa[0] + pb[0]) / 2.0, (pa[1] + pb[1]) / 2.0
        ang = _m.degrees(_m.atan2(pb[1] - pa[1], pb[0] - pa[0]))
        WP.W.obox(K.soup, MAT['walnut'], (mx, my, F + 7.0), (_m.cos(_m.radians(ang)), _m.sin(_m.radians(ang)), 0.0), (-_m.sin(_m.radians(ang)), _m.cos(_m.radians(ang)), 0.0), (0.0, 0.0, 1.0), 23.0, 15.0, 7.0)
        WP.W.obox(K.soup, MAT['carpet_r'], (mx, my, F + 19.0), (_m.cos(_m.radians(ang)), _m.sin(_m.radians(ang)), 0.0), (-_m.sin(_m.radians(ang)), _m.cos(_m.radians(ang)), 0.0), (0.0, 0.0, 1.0), 22.0, 14.0, 5.0)
    K.soup.add(MAT['walnut'], WP.lathe(icx, icy, F, [(12.0, 0.0), (10.0, 30.0), (9.0, 100.0), (14.0, 112.0)], sides=16))
    put('foliage_dub_potted_palm_01', icx, icy, z=F + 112.0 - 112.0 + 0.0, keep=False, scale=0.0001, tag='pa_island_dummy') if False else None
    K.clip(m, [icx - 70.0, icy - 70.0, F, icx + 70.0, icy + 70.0, F + 40.0], id='pa_island_clip', layer='pa_joinery')
    put('p7_light_hurricane_lamp', icx + 0.0, icy + 0.0, z=F + 112.0, keep=False, tag='pa_island_lamp')
    for ang, mdl in ((0.0, 'misc_luxury_bag_01'), (130.0, 'misc_luxury_bag_03'), (250.0, 'misc_duffelbag_02')):
        put(mdl, icx + 40.0 * _m.cos(_m.radians(ang)), icy + 40.0 * _m.sin(_m.radians(ang)), z=F + 24.0, yaw=ang + 40.0, keep=False, tag='pa_island_bag_%d' % int(ang))
    f.rug(-2290.0, 3175.0, -2064.0, 3245.0, border=5.0)                      # the runners
    f.rug(-3600.0, 2738.0, -3440.0, 2788.0, border=5.0)
    f.rug(-2560.0, 2652.0, -2456.0, 2740.0, border=5.0)
    f.rug(-3650.0, 2640.0, -3520.0, 2742.0, border=5.0)
    f.rug(-3060.0, 3112.0, -2700.0, 3150.0, border=5.0)
    # luggage on and by the benches, hat boxes, trunks, suitcases; a porter's cart by the parcel wall
    for k, (x, y, z, mdl, yw) in enumerate(((-3430.0, 2622.0, F + 17.0, 'misc_luxury_bag_01', 90.0), (-3390.0, 2622.0, F + 17.0, 'p7_box_cardboard_c_closed', 80.0), (-2400.0, 2622.0, F + 17.0, 'misc_duffelbag_01', 100.0),
                                              (-2340.0, 2622.0, F + 17.0, 'misc_luxury_bag_02', 70.0), (-3250.0, 3372.0, F + 17.0, 'misc_luxury_bag_03', 20.0), (-3170.0, 3372.0, F + 17.0, 'p7_box_cardboard_d_closed', 10.0),
                                              (-3445.0, 2668.0, F, 'p7_crate_wood_01_short', 20.0), (-3340.0, 2668.0, F, 'misc_duffelbag_03', 60.0), (-2320.0, 2668.0, F, 'p7_crate_wood_01_tall', 0.0),
                                              (-2290.0, 2672.0, F, 'misc_luxury_bag_01_blue', 30.0), (-3140.0, 3340.0, F, 'p7_crate_wood_01_short', 70.0), (-3115.0, 3350.0, F + 31.0, 'p7_box_cardboard_c_closed', 30.0),
                                              (-2200.0, 3270.0, F, 'ch_crate24x36', 15.0), (-2180.0, 3245.0, F + 24.0, 'misc_luxury_bag_02', 45.0))):
        put(mdl, x, y, z=z, yaw=yw, keep=False, clip=True if (z == F and 'crate' in mdl) else None, tag='pa_lug2_%d' % k)
    put('crr_industrial_cart_sm', -2300.0, 2995.0, yaw=0.0, clip=True, tag='pa_porter_cart')
    for k, (dx, dy, mdl, yw) in enumerate(((-18.0, -10.0, 'crate_wood_closed_iw6', 5.0), (14.0, 8.0, 'misc_duffelbag_02', 70.0), (-6.0, 14.0, 'misc_luxury_bag_01', 20.0), (20.0, -14.0, 'p7_box_cardboard_d_closed', 15.0))):
        put(mdl, -2300.0 + dx, 2995.0 + dy, z=F + 30.0, yaw=yw, keep=False, tag='pa_porter_load_%d' % k)

    # ---- luggage waiting for the Post: a flatbed trolley by the capsule, trunks, the heap at the hatch
    put('crr_industrial_cart_sm', -3700.0, 2950.0, yaw=90.0, clip=True, tag='pa_trolley')
    for k, (dx, dy, mdl, yw) in enumerate(((-12.0, -14.0, 'crate_wood_closed_iw6', 10.0), (6.0, 10.0, 'misc_duffelbag_01', 80.0), (-6.0, 20.0, 'misc_luxury_bag_02', 15.0), (12.0, -22.0, 'p7_crate_wood_01_short', 30.0))):
        put(mdl, -3700.0 + dx, 2950.0 + dy, z=F + 30.0, yaw=yw, keep=False, scale=0.9 if k != 1 else 1.0, tag='pa_trolley_load_%d' % k)
    for k, (x, y, mdl, yw) in enumerate(((-3745.0, 2905.0, 'misc_luxury_bag_01', 10.0), (-3735.0, 2985.0, 'misc_duffelbag_02', 70.0), (-3655.0, 2900.0, 'p7_crate_wood_01_tall', 25.0),
                                           (-2480.0, 2742.0, 'misc_luxury_bag_01_blue', 0.0), (-2455.0, 2748.0, 'misc_duffelbag_03', 40.0), (-2500.0, 2752.0, 'p7_crate_wood_01_short', 100.0),
                                           (-3100.0, 3392.0, 'misc_luxury_bag_03', 20.0), (-2325.0, 2625.0, 'misc_duffelbag_01', 60.0), (-3478.0, 2625.0, 'ch_crate32x48', 5.0))):
        put(mdl, x, y, yaw=yw, clip=True if 'crate' in mdl else None, tag='pa_lug_%d' % k)

    # ---- the north bay: tea service (a vendor table, an urn of stacked cups, stools), the telephone kiosk, the notice board
    put('p7_cai_table_vendor_wood', -2540.0, 3372.0, yaw=90.0, clip=True, tag='pa_tea_table')
    for k, (dx, mdl) in enumerate(((-18.0, 'ma_cup_stack'), (4.0, 'p7_cup_glass'), (14.0, 'p7_cup_coffee_mug'), (24.0, 'kitchen_glass01_wine'))):
        put(mdl, -2540.0 + dx, 3372.0, z=F + 43.0, keep=False, tag='pa_tea_%d' % k)
    put('stool_bar_padded_01_red', -2590.0, 3335.0, keep=False, tag='pa_tea_stool_a')
    put('stool_bar_padded_01_red', -2490.0, 3338.0, keep=False, tag='pa_tea_stool_b')
    put('street_telephone_booth_old_iw6', -2690.0, 3382.0, yaw=270.0, clip=True, tag='pa_kiosk')
    put('ch_corkboard_metaltrim_4x8', -2975.0, Y1 - 0.8, z=F + 108.0, yaw=0.0, keep=False, tag='pa_board_n')
    put('foliage_dub_potted_palm_01', -3318.0, 3375.0, clip=True, tag='pa_palm_n1')
    put('foliage_dub_potted_palm_01', -2330.0, 3385.0, clip=True, tag='pa_palm_n2')
    put('foliage_dub_potted_palm_01', -3765.0, 2905.0, clip=True, tag='pa_palm_w1')
    put('plant_potted_palm_01_s0p8', -2100.0, 2620.0, clip=True, tag='pa_palm_se')
    put('plant_potted_palm_01_s0p8', -3775.0, 2620.0, clip=True, tag='pa_palm_sw')

    # ---- the long waiting benches (church pews) either side of the horn ring, facing the horn
    put('church_bench_fn_01', -2740.0, 3165.0, yaw=90.0, clip=True, tag='pa_pew_n')
    put('church_bench_fn_01', -2990.0, 3160.0, yaw=90.0, clip=True, tag='pa_pew_n2')

    # ---- walls: pictures, clocks, a coat rack by the door, timetables
    for x in (-3410.0, -2380.0, -2760.0, -3180.0, -2180.0):
        put('p7_picture_frame_large_01', x, Y0 + 3.0, z=F + 130.0 + (x % 20), yaw=90.0, keep=False, tag='pa_fr_s_%d' % int(-x))
    for x in (-3560.0, -3240.0, -2960.0):
        pass
    put('p7_picture_frame_modern_02', -3250.0, Y1 - 3.0, z=F + 170.0, yaw=270.0, keep=False, tag='pa_fr_n_a')
    put('p7_picture_frame_large_01', -2770.0, Y1 - 3.0, z=F + 160.0, yaw=270.0, keep=False, tag='pa_fr_n_b')
    put('p7_picture_frame_large_01', -2420.0, Y1 - 3.0, z=F + 160.0, yaw=270.0, keep=False, tag='pa_fr_n_c')
    put('zmb_poster_now_playing_07', -2064.0 - 6.0, 2640.0, z=F + 100.0, yaw=180.0, keep=False, tag='pa_poster_e')
    put('sign_clock_04', -3600.0, Y0 + 3.0, z=F + 200.0, yaw=90.0, keep=False, tag='pa_clock_s')
    put('ac_prs_imp_com_clothing_rack_1', -3770.0, 2866.0, yaw=0.0, clip=True, keep=False, tag='pa_coatrack')
    put('equipment_wall_mounted_phone_01_yellow', X0 + 3.0, 2905.0, z=F + 100.0, yaw=0.0, keep=False, tag='pa_wallphone')

    # ---- the Lodestar crew's sandbag line against the south end of the mouth's wall, a tipped chair, a scattered ledger
    for k in range(3):
        put('mil_sandbag_desert_long', -2095.0, 2960.0 + 0.0, z=F + 11.0 * k, yaw=90.0, clip=True if k == 0 else False, keep=False, tag='pa_sandbag_%d' % k)
    put('base_book_stack_02b', -3000.0, 3392.0, z=F, keep=False, tag='pa_floorbooks')
    put('hjk_clipboard_wpaper', -2790.0, 3060.0, z=F + 39.0, yaw=20.0, keep=False, tag='pa_clipboard')

    WP.REPORT['furniture'] = {'placed': f.placed, 'skipped_keepout': f.skipped}
    return f
