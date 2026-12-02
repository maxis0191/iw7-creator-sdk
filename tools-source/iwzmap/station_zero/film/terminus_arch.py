"""terminus_arch: the Terminus room (T4, 2 Dec 2026) built as architecture, the way the Underpass Arcade is (arcade_shell.py).

T3 re-skinned a flat shell with stock surfaces and scattered stock props: the panels' every line was 'large flat empty floor, flat grey walls, props placed'. The Arcade scores
7.57 because it is authored: bevelled convex solids (shellparts), its own tile pictures (tiles.py), a colonnade at a pitch, cornices, dado bands, and strong identity (fronts,
signs, colour). This module does that for the end-of-line terminus of the same 1978-84 metro, sealed:

  - two colonnades at the 288 pitch (the back row against the wall, a front row near the platform edge) with plinth, green tile shaft, orange route band, cream shaft, flared capital,
    carried by beams and cross-beams: a coffered ceiling whose bays hold the light panels
  - walls: cream glazed tile in running bond (our picture), a bottle-green dado with a bullnose cap and the orange route stripe, pilasters at every column, a stepped cornice
  - floor: our terrazzo / quarry picture with grout, a yellow tactile strip (domes) and coping at the edge, wear and grime decals along the walks
  - identity as architecture: a ticket office (counter, grille, hood, sign), a news kiosk (counter, magazine rack, striped awning), a framed route map, a lit departures board,
    station name tablets, a sealed exit portal with a roll shutter on the west end wall
  - stock props only where they fit (benches, gates, bins, a few heaps), through terminus_stock.place (the keep-out guard of T3 stays)

    build(m, T, mat)   T is the terminus module
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import terminus_stock as TS  # noqa: E402
import terminus_tiles as TT  # noqa: E402
import shellparts as P  # noqa: E402
from studio import build as B  # noqa: E402

K = TS.K
ARCADE_TILES = r'C:\studio-data\sz\film\art\arcade\tiles'

MAT = {
    'wall': 'w/sz_term_wall', 'wall_dirty': 'w/sz_term_wall_dirty', 'dado_mid': 'w/sz_term_dado_mid', 'dado_dirty': 'w/sz_term_dado_dirty', 'dado': 'w/sz_term_dado', 'floor': 'w/sz_term_floor', 'tactile': 'w/sz_term_tactile',
    'ceil': 'w/sz_term_ceiling', 'plaster': 'w/plaster_wall_04_beige', 'stripe': 'w/sz_term_stripe', 'black': 'w/metal_painted_01_black', 'stone': 'w/concrete_curb_dry_01',
    'yellow': 'w/metal_painted_scratched_yellow', 'steel': 'w/metal_painted_grey_03', 'girder': 'w/metal_painted_02_dark', 'bed': 'w/concrete_wall_12_lined_dirty',
    'sleeper': 'w/wood_antique_flat_trim_darkbrown_01', 'rail': 'w/metal_painted_02_dark', 'wood': 'w/wood_antique_panel_trim_01', 'alu': 'w/metal_aluminum_trim_03',
    'red': 'w/plastic_wall_plain_red_01', 'white': 'w/plaster_wall_04_white', 'panel_on': 'w/emissive_light_panel_white', 'panel_off': 'w/plastic_wall_panel_light_02_off',
    'shutter': 'w/cp_disco_metal_door_rollup_01', 'housing': 'w/metal_painted_wall_panel_04', 'rubber': 'w/rubber_trim_black', 'brass': 'w/metal_chrome_trim_03',
}
DADO_TOP, STRIPE_TOP = 104.0, 122.0
CH = 4.0                      # chamfer of a column's corners


def materials(m, T):
    """the document's own tiling materials (B.material, as the Arcade's): the Terminus palette is cream tile, a bottle-green dado, an orange route stripe"""
    P_ = TT.make_all()
    m.use('terminus_materials')
    for nm, tl in (('wall', 64.0), ('wall_dirty', 64.0), ('dado', 64.0), ('dado_mid', 64.0), ('dado_dirty', 64.0), ('stripe', 64.0), ('floor', 256.0)):
        B.material(m, 'sz_term_' + nm, P_[nm + '_c.png'], normal=P_[nm + '_n.png'], gloss=P_[nm + '_g.png'], tile=tl, id='terminus_mat_' + nm)
    B.material(m, 'sz_term_tactile', P_['tactile_c.png'], gloss=0.35, tile=24.0, id='terminus_mat_tactile')
    B.material(m, 'sz_term_ceiling', os.path.join(ARCADE_TILES, 'ceiling_c.png'), gloss=0.12, tile=96.0, id='terminus_mat_ceiling')
    mat = TS.materials(m, T)
    mat['post_top'] = 'w/metal_painted_red_01'          # the post's top plate: a red oxide paint that takes the key, not the dark brushed metal that read as a black hole
    return mat


rb = K.rbox


def ring(T, z0, z1, mat, t, skip=(), far_below=False):
    """a render skin of thickness t on the walls from z0 to z1 (deck walls from z 0; the track end walls and the far wall below the deck get their own)"""
    z0 = max(z0, T.ZD)
    if 'back' not in skip:
        rb([T.X0, T.Y1 - t, z0, T.X1, T.Y1, z1], mat, c=0.3)
    if 'far' not in skip:
        rb([T.X0, T.Y0, z0, T.X1, T.Y0 + t, z1], mat, c=0.3)
    if 'w' not in skip:
        rb([T.X0, T.YE, z0, T.X0 + t, T.Y1, z1], mat, c=0.3)
    if 'e' not in skip:
        rb([T.X1 - t, T.YE, z0, T.X1, T.Y1, z1], mat, c=0.3)


def structure(m, T):
    """collision and the render slabs (same ids and footprint as T3's shell): deck in our floor, walls and ceiling in plaster, the edge clip"""
    m.use('terminus_shell')
    halves = [(T.X0, T.XM, 'w'), (T.XM, T.X1, 'e')]
    for a, b, s in halves:
        B.floor(m, [a, T.YE, b, T.Y1], T.ZD, MAT['floor'], thick=T.ZD - T.ZP + 8.0, id='terminus_deck_' + s)
        B.floor(m, [a, T.Y0, b, T.YE], T.ZP, MAT['bed'], thick=T.T, id='terminus_bed_' + s)
        B.box(m, [a, T.Y0 - T.T, T.ZP - T.T, b, T.Y0, T.ZC + 8.0], MAT['plaster'], id='terminus_screen_wall_' + s)
        B.box(m, [a, T.Y1, T.ZD - 8.0, b, T.Y1 + T.T, T.ZC + 8.0], MAT['plaster'], id='terminus_back_wall_' + s)
        B.box(m, [a - (T.T if s == 'w' else 0.0), T.Y0 - T.T, T.ZC, b + (T.T if s == 'e' else 0.0), T.Y1 + T.T, T.ZC + 8.0], MAT['ceil'], id='terminus_ceiling_' + s)
    for x, s in ((T.X0 - T.T, 'w'), (T.X1, 'e')):
        B.box(m, [x, T.Y0 - T.T, T.ZP - T.T, x + T.T, T.Y1 + T.T, T.ZC + 8.0], MAT['plaster'], id='terminus_end_wall_' + s)
    for a, b, s in halves:
        B.clip(m, [a, T.YE, T.ZD, b, T.YE + 6.0, T.ZD + 160.0], id='terminus_edge_clip_' + s)
    # a ceiling skin of dirty suspended-ceiling tile under the plaster slab (the coffers' soffit); the beams hang below it
    K.rbox([T.X0, T.Y0, T.ZC - 3.0, T.X1, T.Y1, T.ZC - 0.5], MAT['ceil'], c=0.2)


def wall_skin(T):
    """cream tile on every wall, the green dado with its bullnose cap and the orange route stripe, skirting, grimy patches, the stepped cornice"""
    ring(T, T.ZD, T.ZC, MAT['wall'], 2.0)
    # the track side: the far wall below the deck, the end walls over the track bed and the platform's fascia in cream tile
    rb([T.X0, T.Y0, T.ZP, T.X1, T.Y0 + 2.0, T.ZD], MAT['wall'], c=0.3)
    rb([T.X0, T.Y0, T.ZP, T.X0 + 2.0, T.YE, T.ZD], MAT['wall'], c=0.3)
    rb([T.X1 - 2.0, T.Y0, T.ZP, T.X1, T.YE, T.ZD], MAT['wall'], c=0.3)
    rb([T.X0, T.YE - 2.0, T.ZP, T.X1, T.YE, T.ZD - 1.0], MAT['wall'], c=0.3)                    # the platform's fascia
    rb([T.X0, T.YE - 3.0, T.ZD - 8.0, T.X1, T.YE + 8.0, T.ZD], MAT['stone'], c=0.8)                 # the coping: a stone nosing over the fascia
    ring(T, 10.0, DADO_TOP, MAT['dado'], 3.0, skip=('far',))
    ring(T, 26.0, 46.0, MAT['dado_mid'], 3.25, skip=('far',))                                      # grime at the wall foot: two bands, darker toward the floor
    ring(T, 10.0, 26.0, MAT['dado_dirty'], 3.5, skip=('far',))          # the track side's far wall stays cream: the green read black there (no light reaches it)
    ring(T, 0.0, 10.0, MAT['black'], 3.4)                                                          # skirting
    ring(T, DADO_TOP, DADO_TOP + 6.0, MAT['plaster'], 4.2)                                         # bullnose cap
    ring(T, DADO_TOP + 6.0, STRIPE_TOP, MAT['stripe'], 3.0)                                        # the route stripe
    # stained patches of the glaze in the upper field (a leak, a pipe's run), seeded
    rnd = random.Random(TS.SEED + 41)
    for k in range(9):
        w = rnd.uniform(50.0, 110.0)
        x = rnd.uniform(T.X0 + 160.0, T.X1 - 160.0)
        z0 = rnd.uniform(130.0, 190.0)
        rb([x, T.Y1 - 2.3, z0, x + w, T.Y1, z0 + rnd.uniform(70.0, 140.0)], MAT['wall_dirty'], c=0.2)
    # the cornice: a stepped cream plaster cove all round under the ceiling
    prof = [(0.0, T.ZC - 26.0), (6.0, T.ZC - 20.0), (14.0, T.ZC - 8.0), (14.0, T.ZC), (0.0, T.ZC)]
    for a, b in (((T.X1, T.Y1), (T.X0, T.Y1)), ((T.X0, T.Y0), (T.X1, T.Y0)), ((T.X0, T.Y1), (T.X0, T.Y0)), ((T.X1, T.Y0), (T.X1, T.Y1))):
        K.soup.add(MAT['plaster'], P.strip(a, b, prof))


def _column(T, x, y, w, c=CH):
    """one column's solids by material: plinth, green tile shaft, bullnose, orange band, cream shaft, flared capital"""
    zc = T.ZC - 30.0
    secs = [('dado', 0.0, 14.0, 4.0), ('dado', 14.0, DADO_TOP, 0.0), ('dado_mid', 30.0, 50.0, 0.4), ('dado_dirty', 14.0, 30.0, 0.7), ('plaster', DADO_TOP, DADO_TOP + 6.0, 2.0), ('stripe', DADO_TOP + 6.0, STRIPE_TOP, 1.0), ('wall', STRIPE_TOP, 268.0, 0.0)]
    for mk, z0, z1, e in secs:
        if mk == 'stripe':            # a glazed band with bevelled edges
            rings = [(z0, w + 2 * e - 3.0), (z0 + 1.6, w + 2 * e), (z1 - 1.6, w + 2 * e), (z1, w + 2 * e - 3.0)]
            K.soup.add(MAT[mk], P.loft([(z, P.rect_poly(x, y, ww, ww, c)) for z, ww in rings]))
            continue
        K.soup.add(MAT[mk], P.loft([(z0, P.rect_poly(x, y, w + 2 * e, w + 2 * e, c)), (z1, P.rect_poly(x, y, w + 2 * e, w + 2 * e, c))]))
    K.soup.add(MAT['plaster'], P.loft([(268.0, P.rect_poly(x, y, w + 4, w + 4, c)), (276.0, P.rect_poly(x, y, w + 4, w + 4, c)),
                                       (zc, P.rect_poly(x, y, w + 20, w + 20, c)), (T.ZC, P.rect_poly(x, y, w + 24, w + 24, c))]))


def colonnades(m, T):
    """the back row (y COL_Y, 48 wide, against the wall) and a front row at the platform edge (y -4832, 40 wide, between the Forge hull-trace rows -4884 and -4780), the 288 pitch;
    long beams along both rows and a cross-beam at every column x from the far wall to the back wall"""
    m.use('terminus_furniture')
    FRONT_Y = -4832.0
    for k, x in enumerate(T.COLS_X):
        _column(T, x, T.COL_Y, T.COL_W)
        B.clip(m, [x - T.COL_W / 2, T.COL_Y - T.COL_W / 2, T.ZD, x + T.COL_W / 2, T.COL_Y + T.COL_W / 2, T.ZC], id='terminus_column_%d' % (k + 1))
        if k < 4:                  # no front column at the east end: term_long stands there, along the edge
            _column(T, x, FRONT_Y, 40.0)
            B.clip(m, [x - 20.0, FRONT_Y - 20.0, T.ZD, x + 20.0, FRONT_Y + 20.0, T.ZC], id='terminus_column_f%d' % (k + 1))
        for nx, ny, s in ((0, -1, 's'), (1, 0, 'e'), (-1, 0, 'w')):          # the 23:47 timetable strip stays on the back row's faces (the paper accent)
            at = (x + nx * (T.COL_W / 2 + 4.2), T.COL_Y + ny * (T.COL_W / 2 + 4.2), 190.0) if s == 's' else (x + nx * (T.COL_W / 2 + 0.2), T.COL_Y, 190.0)
            B.decal(m, image=T._p('paper_times_column.png'), at=at, normal=(nx, ny, 0), size=(30.0, 120.0), id='terminus_times_%d_%s' % (k + 1, s))
        # a pilaster on the wall behind each back column (the wall carries the same order)
        for mk, z0, z1, e in (('dado', 0.0, 14.0, 4.0), ('dado', 14.0, DADO_TOP, 0.0), ('plaster', DADO_TOP, DADO_TOP + 6.0, 2.0), ('stripe', DADO_TOP + 6.0, STRIPE_TOP, 1.0), ('wall', STRIPE_TOP, T.ZC - 26.0, 0.0)):
            w = 44.0 + 2 * e
            rb([x - w / 2, T.Y1 - 12.0 - e, z0, x + w / 2, T.Y1, z1], MAT[mk], c=1.2)
    # the beams: an architrave on each row and a cross-beam over every column line
    for y, w in ((T.COL_Y, 52.0), (FRONT_Y, 44.0)):
        rb([T.X0, y - w / 2, T.ZC - 38.0, T.X1, y + w / 2, T.ZC - 3.0], MAT['plaster'], c=1.4)
        rb([T.X0, y - w / 2 - 1.0, T.ZC - 42.0, T.X1, y + w / 2 + 1.0, T.ZC - 38.0], MAT['dado'], c=0.4)       # a green fillet under the architrave
    for x in T.COLS_X:
        rb([x - 14.0, T.Y0, T.ZC - 32.0, x + 14.0, T.Y1, T.ZC - 3.0], MAT['plaster'], c=1.2)
    # the old roof's steel girders over the track side, every 144, as in T3 (over the bed only)
    for k in range(int((T.X1 - T.X0) // 144.0) + 1):
        x = T.X0 + 20.0 + 144.0 * k
        if x < T.X1 - 20.0:
            rb([x - 5.0, T.Y0, T.ZC - 16.0, x + 5.0, T.YE - 4.0, T.ZC - 6.0], MAT['girder'], c=0.5)


def edge_and_track(m, T):
    """the platform edge: yellow line, the tactile strip (domes), the coping already in wall_skin; the track bed with sleepers and two rails"""
    rb([T.X0, T.YE + 8.0, T.ZD, T.X1, T.YE + 14.0, T.ZD + 0.5], MAT['yellow'], c=0.1)
    rb([T.X0, T.YE + 14.0, T.ZD, T.X1, T.YE + 40.0, T.ZD + 0.6], MAT['tactile'], c=0.1)
    for x in range(int(T.X0) + 14, int(T.X1), 28):
        rb([x - 5.0, T.Y0 + 64.0, T.ZP, x + 5.0, T.YE - 60.0, T.ZP + 5.0], MAT['sleeper'], c=0.3)
    for y in (T.Y0 + 98.0, T.Y0 + 98.0 + 57.0):
        rb([T.X0, y - 3.0, T.ZP + 5.0, T.X1, y + 3.0, T.ZP + 12.0], MAT['rail'], c=0.4)


def ticket_office(m, T):
    """bay 1 (centre -10632): a booth against the back wall: tile apron, counter slab, a window with a brass grille and a warm lit interior, a hood with the TICKETS sign"""
    cx, y0, y1 = T.COLS_X[0] + 144.0, -4390.0, T.Y1
    x0, x1 = cx - 100.0, cx + 100.0
    B.clip(m, [x0, y0, T.ZD, x1, y1 - 2.0, 268.0], id='terminus_office_clip')
    rb([x0, y0 - 4.0, 0.0, x1, y0, 96.0], MAT['dado'], c=1.0)                                                # apron
    rb([x0 - 1.0, y0 - 4.6, 0.0, x1 + 1.0, y0, 9.0], MAT['black'], c=0.6)
    rb([x0 - 4.0, y0 - 24.0, 94.0, x1 + 4.0, y0 + 2.0, 102.0], MAT['stone'], c=1.5)                          # the counter slab
    rb([x0, y0 - 4.0, 102.0, x0 + 34.0, y0, 214.0], MAT['wall'], c=1.0)                                       # piers
    rb([x1 - 34.0, y0 - 4.0, 102.0, x1, y0, 214.0], MAT['wall'], c=1.0)
    rb([x0, y0 - 4.0, 196.0, x1, y0, 240.0], MAT['wall'], c=1.0)                                               # lintel
    rb([x0 - 5.0, y0 - 10.0, 238.0, x1 + 5.0, y0 + 2.0, 250.0], MAT['plaster'], c=2.0)                         # the hood
    rb([x0 - 3.0, y0 - 5.0, 196.0, x1 + 3.0, y0 + 1.0, 200.0], MAT['stripe'], c=0.6)
    wx0, wx1 = x0 + 34.0, x1 - 34.0
    rb([wx0, y0 + 6.0, 102.0, wx1, y0 + 8.0, 196.0], MAT['wood'], c=0.2)                                      # the interior's back
    rb([wx0 + 8.0, y0 + 8.0, 104.0, wx1 - 8.0, y0 + 20.0, 110.0], MAT['wood'], c=0.5)                          # a shelf inside
    n = int((wx1 - wx0) // 8.0)
    for k in range(n + 1):
        xx = wx0 + 4.0 + k * ((wx1 - wx0 - 8.0) / float(n))
        rb([xx - 1.0, y0 - 2.6, 102.0, xx + 1.0, y0 - 0.6, 196.0], MAT['brass'], c=0.3)                          # grille bars
    for z in (118.0, 150.0, 192.0):
        rb([wx0, y0 - 3.0, z, wx1, y0 - 0.2, z + 2.6], MAT['brass'], c=0.3)
    B.sign(m, text='TICKETS', font='bahnschrift', color=(0.93, 0.89, 0.74), background=(0.10, 0.28, 0.22), at=(cx, y0 - 4.0, 218.0), normal=(0, -1, 0), size=(124.0, 28.0),
           emissive=0.5, id='terminus_office_sign')
    B.light(m, (cx, y0 + 30.0, 160.0), color=(1.0, 0.72, 0.36), radius=130.0, intensity=2.6, group=T.LIGHT_GROUP, id='terminus_office_light')
    B.light(m, (cx, y0 - 60.0, 120.0), color=(1.0, 0.8, 0.5), radius=90.0, intensity=1.2, group=T.LIGHT_GROUP, id='terminus_office_pool')


def news_kiosk(m, T):
    """bay 2 (centre -10344): a kiosk against the back wall: tile apron, counter slab, the magazine rack, a roof and a red and cream striped awning, the NEWS sign"""
    cx, y0, y1 = T.COLS_X[1] + 144.0, -4392.0, T.Y1 - 4.0
    x0, x1 = cx - 62.0, cx + 62.0
    B.clip(m, [x0, y0, T.ZD, x1, y1, 186.0], id='terminus_kiosk_clip')
    rb([x0, y0 - 3.0, 0.0, x1, y0, 90.0], MAT['dado'], c=0.8)
    rb([x0 - 1.0, y0 - 3.6, 0.0, x1 + 1.0, y0, 8.0], MAT['black'], c=0.6)
    rb([x0 - 3.0, y0 - 14.0, 88.0, x1 + 3.0, y0 + 2.0, 95.0], MAT['stone'], c=1.5)
    for xx in (x0, x1 - 8.0):
        rb([xx, y0 - 3.0, 95.0, xx + 8.0, y0, 178.0], MAT['wall'], c=0.8)
    rb([x0 + 8.0, y0 + 8.0, 95.0, x1 - 8.0, y0 + 10.0, 178.0], MAT['wood'], c=0.2)
    B.sign(m, image=TT.make_all()['magazines.png'], at=(cx, y0 + 10.0, 136.0), normal=(0, -1, 0), size=(104.0, 72.0), id='terminus_kiosk_rack')
    rb([x0 - 4.0, y0 - 8.0, 178.0, x1 + 4.0, y0 + 2.0, 190.0], MAT['plaster'], c=2.0)                          # the roof's edge
    rb([x0 - 3.0, y0 - 5.0, 190.0, x1 + 3.0, y0 - 1.0, 212.0], MAT['dado'], c=0.8)                            # the fascia
    stripes = int((x1 - x0 + 8.0) // 13.0)
    for k in range(stripes):
        xa = x0 - 4.0 + k * 13.0
        prof = [(0.0, 178.0), (34.0, 160.0), (34.0, 154.0), (0.0, 172.0)]
        K.soup.add(MAT['red'] if k % 2 == 0 else MAT['white'], P.strip((xa + 13.0, y0 - 6.0), (xa, y0 - 6.0), prof))
    B.sign(m, text='NEWS', font='impact', color=(0.95, 0.90, 0.76), background=(0.62, 0.16, 0.12), at=(cx, y0 - 5.2, 201.0), normal=(0, -1, 0), size=(96.0, 18.0), emissive=0.5,
           id='terminus_kiosk_sign')
    B.light(m, (cx, y0 - 30.0, 150.0), color=(1.0, 0.62, 0.42), radius=120.0, intensity=2.2, group=T.LIGHT_GROUP, id='terminus_kiosk_light')


def wall_pieces(m, T):
    """bays 3 and 4: the framed route map over a bench and the lit departures board; station name tablets on the back wall and on the far wall; timetables in frames"""
    y = T.Y1 - 2.0
    cx3, cx4 = T.COLS_X[2] + 144.0, T.COLS_X[3] + 144.0
    P_ = TT.make_all()
    for cx, w, h, zc, img, nm, em in ((cx3, 226.0, 113.0, 170.0, P_['route_map.png'], 'map', None), (cx4, 150.0, 75.0, 182.0, P_['departures.png'], 'board', 0.9)):
        rb([cx - w / 2 - 6.0, y - 4.0, zc - h / 2 - 6.0, cx + w / 2 + 6.0, y, zc - h / 2], MAT['dado'], c=0.6)      # a frame: four bars
        rb([cx - w / 2 - 6.0, y - 4.0, zc + h / 2, cx + w / 2 + 6.0, y, zc + h / 2 + 6.0], MAT['dado'], c=0.6)
        rb([cx - w / 2 - 6.0, y - 4.0, zc - h / 2, cx - w / 2, y, zc + h / 2], MAT['dado'], c=0.6)
        rb([cx + w / 2, y - 4.0, zc - h / 2, cx + w / 2 + 6.0, y, zc + h / 2], MAT['dado'], c=0.6)
        B.sign(m, image=img, at=(cx, y - 0.4, zc), normal=(0, -1, 0), size=(w, h), emissive=em, id='terminus_' + nm)
        # the name tablet over it
        B.sign(m, text='047 \u00b7 TERMINUS', font='bahnschrift', color=(0.93, 0.89, 0.74), background=(0.10, 0.28, 0.22), at=(cx, y - 0.4, zc + h / 2 + 34.0), normal=(0, -1, 0),
               size=(176.0, 26.0), emissive=0.4, id='terminus_tablet_' + nm)
    # the big name tablet on the far wall, east of the projected screen, and a pair on the end walls
    B.sign(m, text='047 \u00b7 TERMINUS', font='bahnschrift', color=(0.93, 0.89, 0.74), background=(0.10, 0.28, 0.22), at=(-9800.0, T.Y0 + 2.0, 190.0), normal=(0, 1, 0), size=(290.0, 46.0),
           emissive=0.5, id='terminus_tablet_far')
    B.sign(m, text='047 \u00b7 TERMINUS', font='bahnschrift', color=(0.93, 0.89, 0.74), background=(0.10, 0.28, 0.22), at=(T.X1 - 2.0, -4640.0, 212.0), normal=(-1, 0, 0), size=(200.0, 32.0),
           emissive=0.4, id='terminus_tablet_east')
    # timetables in dado-green frames between the bays' pieces
    for k, x in enumerate((T.COLS_X[0] - 70.0, T.COLS_X[4] + 70.0)):
        rb([x - 18.0, y - 3.0, 128.0, x + 18.0, y, 214.0], MAT['dado'], c=0.5)
        B.decal(m, image=T._p('paper_times_column.png'), at=(x, y - 0.4, 171.0), normal=(0, -1, 0), size=(30.0, 72.0), id='terminus_timetable_%d' % k)


def west_portal(m, T):
    """the sealed street exit in the west end wall (the view's end from the arrival): green tile piers with a cream lintel and the route stripe, a roll shutter, its housing, an EXIT sign"""
    yc = (T.YE + T.Y1) / 2.0
    x = T.X0 + 2.0
    y0, y1 = yc - 84.0, yc + 84.0
    rb([x, y0 - 30.0, 0.0, x + 8.0, y0, 232.0], MAT['dado'], c=1.0)
    rb([x, y1, 0.0, x + 8.0, y1 + 30.0, 232.0], MAT['dado'], c=1.0)
    rb([x, y0 - 30.0, 232.0, x + 8.0, y1 + 30.0, 252.0], MAT['wall'], c=1.0)
    rb([x, y0 - 34.0, 226.0, x + 10.0, y1 + 34.0, 234.0], MAT['stripe'], c=1.0)
    rb([x, y0 - 36.0, 252.0, x + 12.0, y1 + 36.0, 262.0], MAT['plaster'], c=2.0)
    rb([x, y0, 0.0, x + 4.0, y1, 204.0], MAT['shutter'], c=0.4)                                              # the shutter, down
    rb([x, y0, 204.0, x + 9.0, y1, 230.0], MAT['housing'], c=1.0)
    rb([x, y0, 0.0, x + 5.0, y1, 6.0], MAT['black'], c=0.5)
    B.sign(m, text='EXIT', font='bahnschrift', color=(0.93, 0.89, 0.74), background=(0.10, 0.28, 0.22), at=(x + 12.0, yc, 242.0), normal=(1, 0, 0), size=(70.0, 18.0), emissive=0.5,
           id='terminus_exit_sign')
    B.light(m, (T.X0 + 70.0, yc, 210.0), color=(0.78, 0.9, 0.82), radius=150.0, intensity=1.8, group=T.LIGHT_GROUP, id='terminus_exit_light')


def wear(m, T):
    """grime and wear decals (our pictures, soft alpha): scuffed paths along the walks, grime at the wall foot, round blots at the columns"""
    m.use('terminus_print')
    P_ = TT.make_all()
    rnd = random.Random(TS.SEED + 7)
    n = 0
    for k in range(7):                                                                                     # the walk from the arrival to the machine and on to the west
        x = T.ARRIVAL[0] - 60.0 - k * 150.0
        B.decal(m, image=P_['wear_path_%d.png' % (k % 2)], at=(x, -4640.0 + rnd.uniform(-20, 20), T.ZD), normal=(0, 0, 1), size=(320.0, 150.0), rot=rnd.uniform(-8, 8), id='terminus_wear_path_%d' % n)
        n += 1
    for k in range(5):                                                                                     # the walk along the back wall's benches
        B.decal(m, image=P_['wear_path_%d.png' % (k % 2)], at=(T.X0 + 220.0 + k * 250.0, T.Y1 - 120.0, T.ZD), normal=(0, 0, 1), size=(300.0, 120.0), rot=rnd.uniform(-5, 5), id='terminus_wear_path_%d' % n)
        n += 1
    for k in range(6):                                                                                     # the walk along the edge
        B.decal(m, image=P_['wear_path_%d.png' % (k % 2)], at=(T.X0 + 160.0 + k * 230.0, T.YE + 84.0, T.ZD), normal=(0, 0, 1), size=(300.0, 90.0), rot=rnd.uniform(-4, 4), id='terminus_wear_path_%d' % n)
        n += 1
    for k in range(11):                                                                                    # grime at the wall foot
        B.decal(m, image=P_['wear_edge_%d.png' % (k % 2)], at=(T.X0 + 80.0 + k * 130.0, T.Y1 - 28.0, T.ZD), normal=(0, 0, 1), size=(180.0, 100.0), rot=180.0, id='terminus_wear_edge_%d' % k)
    for k, x in enumerate(T.COLS_X):                                                                       # grime round the column feet
        B.decal(m, image=P_['wear_blot_%d.png' % (k % 2)], at=(x, T.COL_Y - 30.0, T.ZD), normal=(0, 0, 1), size=(150.0, 150.0), rot=rnd.uniform(0, 360), id='terminus_wear_col_%d' % k)
        if k < 4:
            B.decal(m, image=P_['wear_blot_%d.png' % ((k + 1) % 2)], at=(x, -4832.0, T.ZD), normal=(0, 0, 1), size=(130.0, 130.0), rot=rnd.uniform(0, 360), id='terminus_wear_colf_%d' % k)
    for k in range(5):                                                                                     # blots in the open (a spill, a dropped crate)
        B.decal(m, image=P_['wear_blot_%d.png' % (k % 2)], at=(rnd.uniform(T.X0 + 200.0, T.X1 - 200.0), rnd.uniform(-4800.0, -4450.0), T.ZD), normal=(0, 0, 1), size=(170.0, 170.0),
                rot=rnd.uniform(0, 360), id='terminus_wear_blot_%d' % k)


def dress(m, T):
    """stock props where they fit the architecture: benches under the map and the board, the news's neighbour, lockers and a phone in the end bay, the fare line, queue poles, bins, a few heaps"""
    m.use('terminus_dress')
    TS._KEEP[:] = TS.keepout(T)
    place = TS.place
    Y1 = T.Y1
    cx3, cx4 = T.COLS_X[2] + 144.0, T.COLS_X[3] + 144.0
    for cx in (cx3, cx4):
        place(m, 'cp_disco_worn_subway_bench', cx, Y1 - 24.0, yaw=270.0, clip=44.0)
    place(m, 'street_telephone_booth_old_iw6', T.COLS_X[4] + 80.0, Y1 - 22.0, yaw=270.0, clip=True)
    place(m, 'cp_disco_street_mailbox_01', T.X1 - 40.0, Y1 - 24.0, yaw=270.0, clip=True)
    place(m, 'electrical_control_box_04', T.COLS_X[0] - 70.0, Y1 - 15.0, yaw=270.0, clip=True)             # west bay
    for j in range(4):
        place(m, 'cp_disco_subway_lockers_02', T.X0 + 40.0 + j * 30.0, Y1 - 10.0, yaw=270.0, clip=True)
    for k, x in enumerate(T.COLS_X):                                                                       # a bin at the foot of the back columns, alternate
        if k in (1, 3):
            place(m, 'street_trashcan_metal_old_iw6_havok', x + 38.0, T.COL_Y - 38.0, yaw=random.Random(k).uniform(0, 360), clip=True)
    place(m, 'dumpster_ng_closed', T.X0 + 130.0, Y1 - 4.0, yaw=0.0, clip=True)
    for yc in (-4785.0, -4560.0):                                                                          # the closed fare line beside the exit portal
        place(m, 'cp_disco_2nd_subway_gate_bars_01', -10880.0, yc, yaw=0.0)
    for k in range(3):
        place(m, 'cp_disco_subway_turnstyle_missing_arm', -10850.0, -4680.0 - k * 36.0 + 36.0, yaw=0.0)
    place(m, 'cp_disco_subway_construction_barrier_01', -9525.0, -4500.0, yaw=0.0, clip=True)
    place(m, 'barrier_pedestrian_01', -9540.0, -4380.0, yaw=90.0, clip=True)
    for k in range(5):
        place(m, 'queue_pole_iw6', -10050.0 + k * 45.0, -4905.0, yaw=0.0)
    place(m, 'sign_wet_floor', -9880.0, -4860.0, yaw=200.0)
    place(m, 'com_janitor_bucket_mop_iw6', T.X0 + 240.0, -4420.0, yaw=30.0)
    for x in (T.COLS_X[1] - 70.0, T.COLS_X[3] + 70.0):
        TS.hang(m, 'signage_exit_sign_emergency', x, Y1 - 5.0, 270.0, T, drop=40.0)
    rnd = random.Random(TS.SEED + 9)
    for cx, cy, nn, rad, big in ((T.X0 + 90.0, -4430.0, 5, 44.0, 1), (T.X1 - 70.0, -4900.0, 5, 44.0, 1), (T.X1 - 70.0, -4420.0, 4, 40.0, 1), (cx3 + 120.0, -4440.0, 4, 34.0, 1),
                                 (T.COLS_X[2] - 20.0, -4460.0, 3, 30.0, 0), (-10010.0, -4888.0, 2, 24.0, 0)):
        TS.heap(m, T, rnd, cx, cy, nn, rad, big=big)
    for x, y, yaw in ((-10500.0, T.Y1 - 22.0, 0.0), (-9900.0, T.Y1 - 30.0, 180.0), (-10250.0, T.YE + 60.0, 0.0)):
        place(m, 'ground_wires_01_multicolored', x, y, yaw=yaw)


def lights(m, T, mat):
    """the Arcade's approach: panels in the coffers of the ceiling grid, pools not wash, warm against cool; the beam is the strongest light; two panels dead"""
    m.use('terminus_lights')
    bays = [T.COLS_X[k] + 144.0 for k in range(4)]
    dead = {(0, 1), (2, 0), (3, 2)}
    rows = (-4790.0, -4470.0)
    track_rows = (-5070.0,)
    n = 0
    for j, x in enumerate(bays):
        for r, y in enumerate(rows + track_rows):
            n += 1
            on = (j, r) not in dead
            B.box(m, [x - 40.0, y - 15.0, T.ZC - 5.0, x + 40.0, y + 15.0, T.ZC - 3.0], MAT['panel_on'] if on else MAT['panel_off'], mode='render', id='terminus_panel_%d' % n)
            if not on:
                continue
            if r == 2:
                B.light(m, (x, y, T.ZC - 14.0), color=(0.9, 0.95, 1.0), radius=170.0, intensity=2.0, group=T.LIGHT_GROUP, id='terminus_panel_%d_light' % n)
            else:
                B.light(m, (x, y, T.ZC - 14.0), color=(1.0, 0.97, 0.9), radius=102.0, intensity=TS.FIX_I * 1.35, group=T.LIGHT_GROUP, id='terminus_panel_%d_light' % n)
    # the beam, the machine's key, the glow, the reel's frame (as T3)
    tx, ty, tz = T.SCREEN[0], T.SCREEN[1], T.SCREEN[2]
    d = (tx - T.LENS[0], ty - T.LENS[1], tz - T.LENS[2])
    ln = math.sqrt(sum(v * v for v in d))
    half = math.degrees(math.atan2(T.SCREEN[3] / 2, ln))
    B.light(m, T.LENS, color=(1.0, 0.74, 0.42), radius=ln * 1.5, intensity=T.BEAM, group=T.LIGHT_GROUP, type='spot', dir=[round(v / ln, 4) for v in d], inner=round(half * 0.85, 1),
            outer=round(half * 1.3, 1), id='terminus_beam')
    T.machine_key(m, mat)
    B.light(m, (T.MACH[0] - 70.0, T.MACH[1] + 20.0, 120.0), color=(0.55, 0.82, 1.0), radius=110.0, intensity=4.0, group=T.LIGHT_GROUP, id='terminus_machine_rim')     # the projector's own cool rim, against the warm beam
    mx, my = T.MACH
    for bx in ((mx - 22.0, my - 44.0, mx + 22.0, my - 42.4), (mx - 22.0, my + 42.4, mx + 22.0, my + 44.0), (mx - 22.0, my - 44.0, mx - 20.4, my + 44.0), (mx + 20.4, my - 44.0, mx + 22.0, my + 44.0)):
        K.rbox([bx[0], bx[1], 40.0, bx[2], bx[3], 41.4], MAT['brass'], c=0.3)               # a brass rim on the post's top plate
    B.light(m, (tx, T.Y0 + 70.0, 30.0), color=(1.0, 0.68, 0.36), radius=130.0, intensity=1.0, group=T.LIGHT_GROUP, id='terminus_screen_glow')
    pw, ph = T.SCREEN[3] + 36.0, T.SCREEN[4] + 36.0
    K.rbox([tx - pw / 2 - 5.0, T.Y0, tz - ph / 2 - 5.0, tx + pw / 2 + 5.0, T.Y0 + 3.0, tz + ph / 2 + 5.0], MAT['black'], c=0.4)
    K.rbox([tx - pw / 2, T.Y0, tz - ph / 2, tx + pw / 2, T.Y0 + 4.0, tz + ph / 2], 'w/plaster_wall_04_grey_dark_02', c=0.2)
    B.decal(m, image=T.screen_picture(), at=(tx, T.Y0 + 4.5, tz), normal=(0, 1, 0), size=(T.SCREEN[3], T.SCREEN[4]), id='terminus_screen_picture')
    B.light(m, (T.ARRIVAL[0] + 40.0, T.ARRIVAL[1], 200.0), color=(0.86, 0.92, 1.0), radius=120.0, intensity=2.0, group=T.LIGHT_GROUP, id='terminus_arrival_light')


def build(m, T, mat):
    structure(m, T)
    wall_skin(T)
    colonnades(m, T)
    edge_and_track(m, T)
    m.use('terminus_furniture')
    ticket_office(m, T)
    news_kiosk(m, T)
    wall_pieces(m, T)
    west_portal(m, T)
    wear(m, T)
    dress(m, T)
    lights(m, T, mat)
    K.layer(m, 'shell')
    K.flush(m)
    return K.report
