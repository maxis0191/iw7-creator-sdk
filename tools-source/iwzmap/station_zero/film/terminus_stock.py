"""terminus_stock: the Terminus room (T3, 2 Dec 2026) in stock IW7 surfaces and props instead of drawn paper.

The panel (4.03 for the paper room) named the drawn paper itself: soft, low contrast, read as an untextured prototype. This module re-skins the same room, same
footprint and entities, in the materials the scoring zones use (platform_a, Exchange: tile dado, grey plaster, dark floor tile, girders), dresses it with static stock
props (no records, no networked entities) and lights it for contrast. Paper stays as accents only: the 23:47 column strips, the signs, the leader count, the reel.

    build(m, T)   T is the terminus module (its constants and helpers); adds layers terminus_* to the Map
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exch_common  # noqa: E402,F401  (loads every parts_*.json into north_common.PARTS)
import north_common as NC  # noqa: E402
from studio import build as B  # noqa: E402

PARTS = NC.PARTS
K = NC.Kit('terminus', None)

MAT = {
    'floor': 'w/dt_tile_ceramic_white', 'bed': 'w/concrete_wall_12_lined_dirty', 'wall': 'w/concrete_wall_12_lined_dirty', 'wall_d': 'w/plaster_wall_04_grey_dark_02',
    'dado': 'w/dt_tile_ceramic_white', 'dado_dmg': 'w/dt_tile_ceramic_white_dmg', 'stripe': 'w/metal_painted_dark_blue', 'ceil': 'w/plaster_wall_04_grey_dark_02',
    'girder': 'w/metal_painted_02_dark', 'yellow': 'w/metal_painted_scratched_yellow', 'steel': 'w/metal_painted_grey_03', 'black': 'w/metal_painted_01_black',
    'panel': 'w/plaster_wall_04_white', 'col': 'w/dt_tile_ceramic_white', 'sleeper': 'w/wood_antique_flat_trim_darkbrown_01', 'rail': 'w/metal_painted_02_dark',
    'gravel': 'w/asphalt_01', 'curb': 'w/concrete_curb_dry_01', 'rubber': 'w/rubber_trim_black', 'diffuser': 'w/iwz_lamp_cool',
}
DADO_H = 124.0
SEED = int(os.environ.get('SZ_TERMINUS_SEED', '31'))
FIX_R = float(os.environ.get('SZ_TERMINUS_FIXR3', '125'))
FIX_I = float(os.environ.get('SZ_TERMINUS_FIXI3', '2.2'))


def materials(m, T):
    mat = {'wall': MAT['panel'], 'floor': MAT['floor'], 'post': 'w/metal_painted_02_dark', 'post_top': 'w/zmb_brushed_metal_01_red', 'iron': MAT['black']}
    mat['wall_a'] = mat['wall_b'] = MAT['wall']
    mat['floor_a'] = mat['floor_b'] = MAT['floor']
    return mat


def place(m, model, cx, cy, yaw=0.0, z=0.0, clip=None, scale=1.0, id=None):
    """K.place, but never fatal: an unknown model is reported (K.report) and skipped"""
    p0 = PARTS.get(model)
    if _KEEP and z < 100.0 and any(r[0] - 26.0 <= cx <= r[2] + 26.0 and r[1] - 26.0 <= cy <= r[3] + 26.0 for r in _KEEP):
        K.report.setdefault('skipped_in_keepout', []).append(model)      # nothing stands on a Forge hull-trace point, an arrival slot or the machine's use area
        return None
    if clip and p0 and _KEEP:      # a solid prop never within 20 of a Forge hull-trace point, an arrival slot or the machine
        ext = max(max(abs(v) for v in (p0['mins'][0], p0['maxs'][0], p0['mins'][1], p0['maxs'][1])) * scale, 0.0)
        if any(r[0] - ext - 20.0 <= cx <= r[2] + ext + 20.0 and r[1] - ext - 20.0 <= cy <= r[3] + ext + 20.0 for r in _KEEP):
            clip = None
            K.report.setdefault('clip_dropped', []).append(model)
    oid = K.place(m, model, cx, cy, yaw=yaw, z=z, clip=clip, scale=scale, id=id)
    p = PARTS.get(model)
    if oid and p and p['maxs'][2] < 32.0 and z == 0.0:          # a low model: its default light point (bounds middle) is in the floor's shadow, a black blot under it
        m.update(oid, light_origin=[cx, cy, 30.0])
    return oid


def hang(m, model, cx, cy, yaw, T, drop=0.0, id=None):
    """a model whose bounds sit above its origin (a ceiling fixture): its top touches the ceiling underside (less `drop`)"""
    p = PARTS.get(model)
    if p is None:
        K.report.setdefault('unknown_models', []).append(model)
        return None
    return K.place(m, model, cx, cy, yaw=yaw, z=T.ZC - p['maxs'][2] - drop, id=id)


# ------------------------------------------------------------------------------------------------ the room: shell
def shell(m, T, mat):
    """deck, drop, walls, ceiling in stock materials (same boxes and ids as the paper shell), then the dado, the stripe, the girders, the edge, the track bed"""
    m.use('terminus_shell')
    halves = [(T.X0, T.XM, 'w'), (T.XM, T.X1, 'e')]
    for a, b, s in halves:
        B.floor(m, [a, T.YE, b, T.Y1], T.ZD, MAT['floor'], thick=T.ZD - T.ZP + 8.0, id='terminus_deck_' + s)
        B.floor(m, [a, T.Y0, b, T.YE], T.ZP, MAT['bed'], thick=T.T, id='terminus_bed_' + s)
        B.box(m, [a, T.Y0 - T.T, T.ZP - T.T, b, T.Y0, T.ZC + 8.0], MAT['wall'], id='terminus_screen_wall_' + s)
        B.box(m, [a, T.Y1, T.ZD - 8.0, b, T.Y1 + T.T, T.ZC + 8.0], MAT['wall'], id='terminus_back_wall_' + s)
        B.box(m, [a - (T.T if s == 'w' else 0.0), T.Y0 - T.T, T.ZC, b + (T.T if s == 'e' else 0.0), T.Y1 + T.T, T.ZC + 8.0], MAT['ceil'], id='terminus_ceiling_' + s)
    for x, s in ((T.X0 - T.T, 'w'), (T.X1, 'e')):
        B.box(m, [x, T.Y0 - T.T, T.ZP - T.T, x + T.T, T.Y1 + T.T, T.ZC + 8.0], MAT['wall'], id='terminus_end_wall_' + s)
    for a, b, s in halves:
        B.clip(m, [a, T.YE, T.ZD, b, T.YE + 6.0, T.ZD + 160.0], id='terminus_edge_clip_' + s)
    skin(m, T)


def _ring(m, T, z0, z1, mat_id, name, t=2.0, skip=()):
    """a render-only band of thickness t on the four walls from z0 to z1 (the soup: one mesh per material)"""
    for nm, box in (('back', [T.X0, T.Y1 - t, z0, T.X1, T.Y1, z1]), ('screen', [T.X0, T.Y0, z0, T.X1, T.Y0 + t, z1]),
                    ('w', [T.X0, T.Y0, z0, T.X0 + t, T.Y1, z1]), ('e', [T.X1 - t, T.Y0, z0, T.X1, T.Y1, z1])):
        if nm in skip:
            continue
        K.rbox(box, mat_id, c=0.3)


def skin(m, T):
    """the wall's second skin: white tile dado to 96 with a blue stripe, a dark plinth, the upper wall's grey plaster, a steel cornice; yellow edge, tactile strip"""
    S = K.soup
    # white tile dado (the deck walls: back, both ends; the far wall from the bed up) with a damaged patch here and there
    zb = T.ZD
    K.rbox([T.X0, T.Y1 - 2.0, zb, T.X1, T.Y1, zb + DADO_H], MAT['dado'], c=0.3)
    K.rbox([T.X0, T.Y1 - 3.0, zb + DADO_H, T.X1, T.Y1, zb + DADO_H + 6.0], MAT['stripe'], c=0.3)          # blue stripe
    K.rbox([T.X0, T.Y1 - 2.5, zb, T.X1, T.Y1, zb + 8.0], MAT['black'], c=0.3)                              # plinth
    rnd = random.Random(SEED)
    for k in range(7):                                                                                     # damaged tile patches
        x = rnd.uniform(T.X0 + 80.0, T.X1 - 150.0)
        K.rbox([x, T.Y1 - 2.4, zb + 8.0, x + rnd.uniform(60.0, 130.0), T.Y1, zb + DADO_H], MAT['dado_dmg'], c=0.2)
    zs = T.ZP
    K.rbox([T.X0, T.Y0, zs, T.X1, T.Y0 + 2.0, zs + 8.0], MAT['black'], c=0.3)
    K.rbox([T.X0, T.Y0, zs + 8.0, T.X1, T.Y0 + 2.0, zs + 8.0 + DADO_H + 40.0 - 8.0], MAT['dado'], c=0.3)  # the far wall's tile reaches the deck's eye line
    K.rbox([T.X0, T.Y0, zs + DADO_H + 40.0, T.X1, T.Y0 + 3.0, zs + DADO_H + 46.0], MAT['stripe'], c=0.3)
    for nm, box in (('w', [T.X0, T.YE, zb, T.X0 + 2.0, T.Y1, zb + DADO_H]), ('e', [T.X1 - 2.0, T.YE, zb, T.X1, T.Y1, zb + DADO_H])):
        K.rbox(box, MAT['dado'], c=0.3)
    # the cornice under the ceiling and the girders of the old roof across the platform every 144
    _ring(m, T, T.ZC - 10.0, T.ZC, MAT['steel'], 'cornice', t=6.0)
    for k in range(int((T.X1 - T.X0) // 144.0) + 1):
        x = T.X0 + 20.0 + 144.0 * k
        if x < T.X1 - 20.0:
            K.rbox([x - 5.0, T.Y0, T.ZC - 16.0, x + 5.0, T.Y1, T.ZC - 6.0], MAT['girder'], c=0.5)
    # yellow safety line and the tactile strip at the platform edge, a stone nosing
    K.rbox([T.X0, T.YE, T.ZD, T.X1, T.YE + 8.0, T.ZD + 0.8], MAT['curb'], c=0.2)
    K.rbox([T.X0, T.YE + 8.0, T.ZD, T.X1, T.YE + 20.0, T.ZD + 0.5], MAT['yellow'], c=0.2)
    K.rbox([T.X0, T.YE + 20.0, T.ZD, T.X1, T.YE + 36.0, T.ZD + 0.3], MAT['rubber'], c=0.1)
    # the track bed: two rails on sleepers and a gravel hump, render only (below the edge clip)
    for x in range(int(T.X0) + 14, int(T.X1), 28):
        K.rbox([x - 5.0, T.Y0 + 64.0, T.ZP, x + 5.0, T.YE - 60.0, T.ZP + 5.0], MAT['sleeper'], c=0.3)
    for y in (T.Y0 + 98.0, T.Y0 + 98.0 + 57.0):
        K.rbox([T.X0, y - 3.0, T.ZP + 5.0, T.X1, y + 3.0, T.ZP + 12.0], MAT['rail'], c=0.4)
    # panelling: steel ribs every 288 up the back and far-end walls with a grimy base, and printed timetables between them
    for x in [T.X0 + 144.0 + 288.0 * k for k in range(5)]:
        K.rbox([x - 6.0, T.Y1 - 5.0, T.ZD + DADO_H + 6.0, x + 6.0, T.Y1, T.ZC - 10.0], MAT['steel'], c=0.5)
    for y in (T.YE + 120.0, T.YE + 400.0):
        K.rbox([T.X0, y - 6.0, T.ZD + DADO_H + 6.0, T.X0 + 5.0, y + 6.0, T.ZC - 10.0], MAT['steel'], c=0.5)
    K.rbox([T.X0, T.Y1 - 3.0, T.ZD + 8.0, T.X1, T.Y1, T.ZD + 22.0], MAT['bed'], c=0.2)             # grime at the foot of the tile
    for k in range(6):
        x = T.X0 + 290.0 + 215.0 * k + (60.0 if k % 2 else 0.0)
        B.decal(m, image=T._p('paper_times_column.png'), at=(x, T.Y1 - 0.4, 222.0), normal=(0, -1, 0), size=(30.0, 72.0), id='terminus_timetable_%d' % k)
    for k, y in enumerate((T.YE + 260.0, T.YE + 540.0)):
        B.decal(m, image=T._p('paper_times_column.png'), at=(T.X0 + 0.4, y, 220.0), normal=(1, 0, 0), size=(30.0, 72.0), id='terminus_timetable_w_%d' % k)
    # ceiling: a hung sprinkler / cable run along the back, a duct along the front
    K.rbox([T.X0, T.Y1 - 40.0, T.ZC - 28.0, T.X1, T.Y1 - 14.0, T.ZC - 6.0], MAT['steel'], c=0.5)         # a duct along the back
    K.rbox([T.X0, T.Y1 - 38.0, T.ZC - 30.0, T.X1, T.Y1 - 36.0, T.ZC - 28.0], MAT['black'], c=0.2)


# ------------------------------------------------------------------------------------------------ columns, benches, props
def keepout(T):
    """boxes (x0, y0, x1, y1) where nothing solid stands: Forge hull traces, the arrival slots, the machine and its use point, the columns' bases"""
    r = [(T.MACH[0] - 70.0, T.MACH[1] - 80.0, T.MACH[0] + 70.0, T.MACH[1] + 80.0), (T.ARRIVAL[0] - 70.0, T.SLOTS[0][1] - 50.0, T.ARRIVAL[0] + 70.0, T.SLOTS[-1][1] + 50.0)]
    for x in (-10840.0, -10600.0, -10380.0, -9980.0, -9760.0, -9560.0):
        for y in (-4884.0, -4780.0, -4520.0):
            r.append((x - 30.0, y - 30.0, x + 30.0, y + 30.0))
    return r


def columns(m, T, mat):
    """five square tile columns with a dark base and a steel capital; the 23:47 timetable strip printed on three faces (the paper accent)"""
    m.use('terminus_furniture')
    for k, x in enumerate(T.COLS_X):
        B.box(m, [x - T.COL_W / 2, T.COL_Y - T.COL_W / 2, T.ZD, x + T.COL_W / 2, T.COL_Y + T.COL_W / 2, T.ZC], MAT['col'], id='terminus_column_%d' % (k + 1))
        for z0, z1, w, mt in ((T.ZD, T.ZD + 10.0, 53.0, 'black'), (T.ZD + DADO_H, T.ZD + DADO_H + 6.0, 51.0, 'stripe'), (T.ZC - 22.0, T.ZC, 56.0, 'steel')):
            K.rbox([x - w / 2, T.COL_Y - w / 2, z0, x + w / 2, T.COL_Y + w / 2, z1], MAT[mt], c=0.4)
        for nx, ny, s in ((0, -1, 's'), (1, 0, 'e'), (-1, 0, 'w')):
            at = (x + nx * (T.COL_W / 2 + 0.2), T.COL_Y + ny * (T.COL_W / 2 + 0.2), 190.0)
            B.decal(m, image=T._p('paper_times_column.png'), at=at, normal=(nx, ny, 0), size=(36.0, 150.0), id='terminus_times_%d_%s' % (k + 1, s))


def litter_picture():
    """a scatter of loose printed sheets (white, grey print lines, a faint shadow) on transparent: 256 px"""
    from PIL import Image, ImageDraw
    out = os.path.join(os.environ.get('SZ_TERMINUS_DERIVED') or r'C:\studio-data\szilm	erminusrt', 'litter_sheets.png')
    if os.path.isfile(out) and os.path.getmtime(out) > os.path.getmtime(__file__):
        return out
    r = random.Random(7)
    S = 4
    im = Image.new('RGBA', (256 * S, 256 * S), (0, 0, 0, 0))
    for _ in range(7):
        w, h = r.randint(54, 84) * S, r.randint(70, 104) * S
        sh = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
        sheet = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(sheet)
        d.rectangle([0, 0, w - 1, h - 1], fill=(r.randint(205, 232),) * 2 + (r.randint(190, 215), 255))
        for yy in range(10 * S, h - 8 * S, 6 * S):
            d.line([8 * S, yy, w - 8 * S - r.randint(0, 30) * S, yy], fill=(70, 74, 70, 255), width=max(1, S // 2))
        d.rectangle([0, 0, w - 1, h - 1], outline=(120, 120, 110, 255), width=S // 2)
        ang = r.uniform(0, 360)
        sheet = sheet.rotate(ang, expand=True, resample=Image.BICUBIC)
        shadow = Image.new('RGBA', sheet.size, (0, 0, 0, 0))
        shadow.putalpha(sheet.getchannel('A').point(lambda v: v // 3))
        x, y = r.randint(0, 256 * S - sheet.width), r.randint(0, 256 * S - sheet.height)
        im.alpha_composite(shadow, (min(x + 3 * S, 256 * S - sheet.width), min(y + 3 * S, 256 * S - sheet.height)))
        im.alpha_composite(sheet, (x, y))
    im.resize((512, 512), Image.LANCZOS).save(out)
    return out


def _slab(c4, z0, z1):
    import shellparts as P
    tris = []
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        tris += P.quad((c4[a][0], c4[a][1], z0), (c4[b][0], c4[b][1], z0), (c4[b][0], c4[b][1], z1), (c4[a][0], c4[a][1], z1))
    tris += P.quad(*[(p[0], p[1], z1) for p in c4])
    return tris


HEAP_LOW = ['p7_box_cardboard_c_closed', 'p7_box_cardboard_d_closed', 'com_cardboardbox02', 'com_trashbag2_black', 'com_trashbag2_green', 'misc_duffelbag_01', 'misc_duffelbag_02',
            'com_wooden_pallet', 'food_trash_can_soda_01', 'cup_paper_open_iw6', 'com_trashbin_sml', 'fac_trash_bin', 'chair_folding', 'p7_cai_chair_wood']
HEAP_BIG = ['crate_wood_closed_iw6', 'p7_crate_wood_01_short', 'ammo_crate_01_dust', 'com_pallet_stack', 'ch_crate64x64']


def paper_stack(T, x, y, w, d, h, yaw, z0=0.0):
    for j in range(int(h // 2.2)):
        ca, sa = math.cos(math.radians(yaw + j * 2.5)), math.sin(math.radians(yaw + j * 2.5))
        c4 = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
        K.soup.add(MAT['panel'] if j % 3 else 'w/plaster_wall_04_grey', _slab(c4, T.ZD + z0 + j * 2.2, T.ZD + z0 + j * 2.2 + 2.0))


def heap(m, T, rnd, cx, cy, n, rad, big=1):
    """a pile: `big` solid crates (some with a second crate on top), then n lower things round them, paper stacks and a loose sheet or two (render geometry); all static"""
    for k in range(big):
        a = rnd.uniform(0, 6.28)
        bx, by = cx + math.cos(a) * rad * 0.3 * k, cy + math.sin(a) * rad * 0.3 * k
        mdl = rnd.choice(HEAP_BIG)
        place(m, mdl, bx, by, yaw=rnd.uniform(0, 360), clip=True)
        p = PARTS.get(mdl)
        if p and rnd.random() < 0.5 and p['maxs'][2] < 40.0:
            place(m, rnd.choice(HEAP_BIG[:3]), bx + rnd.uniform(-4, 4), by + rnd.uniform(-4, 4), yaw=rnd.uniform(0, 360), z=round(p['maxs'][2], 1))
    for _ in range(n):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(rad * 0.35, rad)
        place(m, rnd.choice(HEAP_LOW), cx + math.cos(a) * r, cy + math.sin(a) * r, yaw=rnd.uniform(0, 360))
    if rnd.random() < 0.8:
        a, r = rnd.uniform(0, 6.28), rnd.uniform(rad * 0.3, rad)
        paper_stack(T, cx + math.cos(a) * r, cy + math.sin(a) * r, rnd.uniform(24, 34), rnd.uniform(18, 26), rnd.uniform(6, 16), rnd.uniform(0, 90))


def heaps(m, T, avoid):
    """the clutter: heaps against the back wall in front of every column and bay, at the west end beside the fare line, at the east end by the barrier, debris along the edge strip and on the
    track bed. The lane between the arrival and the machine (y -4770 .. -4530) stays clear."""
    rnd = random.Random(SEED + 9)
    Y1 = T.Y1
    for x in [T.X0 + 70.0 + 95.0 * k for k in range(14)]:                 # along the back wall (columns at y -4372: heaps stand in front of them or the bays)
        if any(abs(x - cx) < 34.0 for cx in T.COLS_X):
            heap(m, T, rnd, x, Y1 - 125.0, 4, 32.0, big=0)                  # in front of a column
        else:
            heap(m, T, rnd, x, Y1 - 60.0 - rnd.uniform(0, 10), rnd.randint(3, 6), 38.0, big=rnd.choice((0, 1, 1)))
    for y in (-4900.0, -4430.0):                                             # west end, beside the closed fare line
        heap(m, T, rnd, T.X0 + 80.0, y, 6, 50.0, big=1)
    for y in (-4900.0, -4840.0, -4440.0, -4400.0):                          # east end: the barrier's heap, the walls
        heap(m, T, rnd, T.X1 - 70.0, y, 6, 45.0, big=1)
    for k in range(9):                                                       # debris on the edge strip (the south band)
        x = T.X0 + 110.0 + k * 150.0 + rnd.uniform(-20, 20)
        heap(m, T, rnd, x, T.YE + 52.0, 2, 24.0, big=0)
    for k in range(8):                                                       # on the track bed, between and beside the rails (render only, below the edge clip)
        x = T.X0 + 90.0 + k * 170.0
        for mdl in (rnd.choice(HEAP_LOW[:7]), rnd.choice(HEAP_LOW[:7])):
            K.place(m, mdl, x + rnd.uniform(-40, 40), T.YE - 30.0 - rnd.uniform(0, 14), yaw=rnd.uniform(0, 360), z=T.ZP)
    for x, y in ((-10330.0, -4492.0), (-9820.0, -4505.0), (-10560.0, -4482.0), (-10000.0, -4470.0)):   # by the free benches
        heap(m, T, rnd, x, y, 5, 40.0, big=1)


def scatter(m, models, zone, n, seed, avoid, min_dist):
    """n props of `models` on the deck floor, seeded, clear of the avoid boxes and of each other; low models get a raised light point (see place)"""
    rnd = random.Random(seed)
    for _ in range(n):
        for _t in range(60):
            r = rnd.choice(zone)
            x, y = rnd.uniform(r[0], r[2]), rnd.uniform(r[1], r[3])
            if any(a[0] - 20.0 <= x <= a[2] + 20.0 and a[1] - 20.0 <= y <= a[3] + 20.0 for a in avoid):
                continue
            if any(math.hypot(x - q[0], y - q[1]) < min_dist for q in _PLACED):
                continue
            _PLACED.append((x, y))
            place(m, rnd.choice(models), x, y, yaw=rnd.uniform(0.0, 360.0))
            break


_PLACED = []
_KEEP = []


def dress(m, T, mat):
    """the platform's furniture and litter: static stock props only (no records)"""
    m.use('terminus_dress')
    _KEEP[:] = keepout(T)
    rnd = random.Random(SEED)
    Y1 = T.Y1
    # benches against the back wall between the columns (the stock subway bench), one bay with lockers, one with the news box and the phone
    bench_x = list(T.BENCH_X)
    for k, x in enumerate(bench_x):
        if k == 1:
            for j in range(6):
                place(m, 'cp_disco_subway_lockers_02', x - 75.0 + j * 30.0, Y1 - 10.0, yaw=270.0, clip=True)
            continue
        place(m, 'cp_disco_worn_subway_bench', x, Y1 - 24.0, yaw=270.0, clip=44.0)
    place(m, 'street_telephone_booth_old_iw6', bench_x[1] + 118.0, Y1 - 22.0, yaw=270.0, clip=True)
    place(m, 'cp_disco_street_news_vending_01', bench_x[3] + 112.0, Y1 - 22.0, yaw=270.0, clip=True)
    # a free-standing bench pair facing the edge, and bins by the columns
    place(m, 'street_bench_long_iw6', -10330.0, -4452.0, yaw=270.0, clip=True)
    place(m, 'street_bench_long_iw6', -9820.0, -4470.0, yaw=265.0, clip=True)
    place(m, 'street_bench_long_iw6', -10560.0, -4445.0, yaw=275.0, clip=True)
    place(m, 'cp_disco_street_mailbox_01', -9540.0, -4330.0, yaw=270.0, clip=True)
    place(m, 'electrical_control_box_04', -10005.0, Y1 - 15.0, yaw=270.0, clip=True)
    for k, x in enumerate(T.COLS_X):
        if k in (0, 2, 4):
            place(m, 'street_trashcan_metal_old_iw6_havok', x + 38.0, T.COL_Y - 38.0, yaw=rnd.uniform(0, 360), clip=True)
    place(m, 'dumpster_ng_closed', -10760.0, Y1 - 4.0, yaw=0.0, clip=True)
    # the closed fare line at the west end: gate bars across and turnstiles that no longer turn
    for yc in (-4785.0, -4560.0):
        place(m, 'cp_disco_2nd_subway_gate_bars_01', -10880.0, yc, yaw=0.0)
    for k in range(3):
        place(m, 'cp_disco_subway_turnstyle_missing_arm', -10850.0, -4680.0 - k * 36.0 + 36.0, yaw=0.0)
    # construction barrier and cones at the east end beside the arrival, barriers and queue poles
    place(m, 'cp_disco_subway_construction_barrier_01', -9525.0, -4500.0, yaw=0.0, clip=True)
    place(m, 'barrier_pedestrian_01', -9540.0, -4380.0, yaw=90.0, clip=True)
    for k in range(5):
        place(m, 'queue_pole_iw6', -10050.0 + k * 45.0, -4905.0, yaw=0.0)
    place(m, 'sign_wet_floor', -9880.0, -4860.0, yaw=200.0)
    place(m, 'com_janitor_bucket_mop_iw6', -10690.0, -4400.0, yaw=30.0)
    # wall dressing: pipes, a corkboard with the timetables, posters, exit sign, a fire extinguisher, the clock face of the stock wall clock
    for x in (-10890.0, -10460.0, -10005.0, -9540.0):
        place(m, 'wall_mounted_pipes_01', x, Y1 - 1.0, yaw=270.0, z=60.0)
    for x in (-10580.0, -10110.0, -9690.0):
        place(m, 'ch_bulletinpaperdecals_1', x, Y1 - 0.5, yaw=270.0, z=120.0)
    for x in (-10350.0, -9810.0, -10700.0, -9560.0):
        place(m, 'zmb_poster_now_playing_07', x, Y1 - 4.0, yaw=270.0, z=130.0)
    place(m, 'zmb_poster_now_playing_07', T.X0 + 6.0, -4640.0, yaw=0.0, z=130.0)
    place(m, 'ch_corkboard_metaltrim_4x8', T.X0 + 4.0, -4800.0, yaw=90.0, z=140.0)
    place(m, 'clk_fire_extinguisher_lrg_scaled', -10404.0, Y1 - 4.0, yaw=270.0, z=44.0)
    for x in (-10630.0, -9850.0):
        hang(m, 'signage_exit_sign_emergency', x, Y1 - 5.0, 270.0, T, drop=26.0)
    # litter: paper spills (the paper accent), bags, boxes, cans, piles; scattered on the deck clear of the keep-out boxes
    avoid = keepout(T) + [(x - 34.0, y0 - 6.0, x + 34.0, y0 + 6.0) for x in (T.COLS_X[0],) for y0 in (T.COL_Y,)]
    zone = [(T.X0 + 40.0, T.YE + 40.0, T.X1 - 40.0, T.Y1 - 30.0)]
    place(m, 'cp_disco_worn_subway_bench', -9512.0, -4640.0, yaw=0.0, clip=44.0)
    place(m, 'street_bench_long_iw6', -10450.0, -4640.0, yaw=270.0, clip=True)
    cl = [  # (centre x, y), [(model, dx, dy, clip)]: groups by a bench, a barrier, a column, the wall, the dumpster
        ((-10330.0, -4490.0), [('misc_duffelbag_01', 36, 12, False), ('food_trash_can_soda_01', 10, -30, False), ]),
        ((-9820.0, -4505.0), [('com_trashbag2_black', -40, 10, False), ('cup_paper_open_iw6', 52, -4, False)]),
        ((-10560.0, -4480.0), [('crate_wood_closed_iw6', 40, 8, True), ]),
        ((-9560.0, -4460.0), [('com_pallet_stack', -6, 30, True), ('com_cardboardbox02', 0, -8, True), ('traffic_cone_sml_01', 36, -30, False), ]),
        ((-10776.0, -4430.0), [('com_trashbin_sml', -34, 0, False), ('p7_box_cardboard_d_closed', 30, 18, True)]),
        ((-10488.0, -4440.0), [('com_trashbag2_green', 34, 0, False), ('fac_trash_bin', -34, 6, False)]),
        ((-10200.0, -4420.0), [('chair_folding', 30, 0, False), ('food_trash_burger_box_01_open', 36, -26, False)]),
        ((-9912.0, -4425.0), [('misc_duffelbag_02', -36, -4, False)]),
        ((-9640.0, -4420.0), [('p7_box_cardboard_c_closed', -32, 4, True), ('p7_crate_wood_01_short', 30, 4, True)]),
        ((-10010.0, -4890.0), [('sign_wet_floor', 0, 0, False), ('cup_paper_open_iw6', -30, 30, False)]),
        ((-9940.0, -4590.0), [('crate_wood_closed_iw6', 0, 0, True), ('misc_duffelbag_01', 30, 14, False), ('com_trashbin_sml', -30, 10, False)]),
        ((-10450.0, -4600.0), [('com_trashbag2_black', 0, 0, False), ('p7_crate_wood_01_short', 36, 0, True), ('chair_folding', -30, 8, False)]),
        ((-9530.0, -4700.0), [('com_cardboardbox02', 0, 0, True), ('traffic_cone_sml_01', -28, 20, False), ('traffic_cone_sml_01', -28, 40, False)]),
        ((-10700.0, -4580.0), [('com_pallet_stack', 0, 0, True), ('misc_duffelbag_02', 40, 20, False)]),
        ((-10500.0, -4800.0), [('misc_duffelbag_02', 0, 0, False), ('cup_paper_open_iw6', -30, 24, False)]),
        ((-10050.0, -4790.0), [('com_trashbag2_black', 0, 0, False), ('food_trash_can_soda_01', -28, -26, False)]),
        ((-9860.0, -4800.0), [('misc_duffelbag_01', 0, 0, False), ]),
        ((-10650.0, -4710.0), []),
        ((-9700.0, -4860.0), [('com_trashbag2_green', 0, 0, False), ('cup_paper_open_iw6', -26, 10, False)]),
        ((-9590.0, -4700.0), []),
        ((-10300.0, -4840.0), [('misc_duffelbag_02', 0, 0, False), ('food_trash_burger_box_01_open', -30, -14, False)]),
        ((-10650.0, -4890.0), [('food_trash_can_soda_01', 36, 30, False), ]),
    ]
    rr = random.Random(SEED + 3)
    for (cx, cy), items in cl:
        for mdl, dx, dy, clipit in items:
            x, y = cx + dx, cy + dy
            if any(a[0] - 10.0 <= x <= a[2] + 10.0 and a[1] - 10.0 <= y <= a[3] + 10.0 for a in avoid) and clipit:
                continue
            place(m, mdl, x, y, yaw=rr.uniform(0.0, 360.0), clip=True if clipit else None)
    heaps(m, T, avoid)
    # a few loose papers and cans along the walk (small, anywhere)
    scatter(m, ['food_trash_can_soda_01', 'cup_paper_open_iw6'], zone, 12, SEED, avoid, 90.0)
    # paper that stays, in 3D: stacks of fan-fold and tickets by the benches, the post and the wall foot (own geometry, no stock pile models: those drew black blots under them)
    for k, (sx_, sy_, w_, d_, h_, yaw_) in enumerate([(-10300.0, -4420.0, 30.0, 22.0, 9.0, 8.0), (-9840.0, -4430.0, 26.0, 20.0, 12.0, -14.0), (-10590.0, -4408.0, 34.0, 24.0, 7.0, 20.0),
                                                     (-10142.0, -4690.0, 28.0, 20.0, 10.0, 30.0), (-10250.0, -4712.0, 24.0, 18.0, 6.0, -10.0), (-10790.0, -4540.0, 30.0, 22.0, 14.0, 5.0),
                                                     (-9660.0, -4400.0, 28.0, 20.0, 8.0, 12.0), (-10050.0, -4388.0, 30.0, 24.0, 11.0, -6.0)]):
        for j in range(int(h_ // 2.2)):
            ca, sa = math.cos(math.radians(yaw_ + j * 2.5)), math.sin(math.radians(yaw_ + j * 2.5))
            hw, hd = w_ / 2.0, d_ / 2.0
            c4 = [(sx_ + ca * dx - sa * dy, sy_ + sa * dx + ca * dy) for dx, dy in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]
            z0 = T.ZD + j * 2.2
            K.soup.add(MAT['panel'] if j % 3 else 'w/plaster_wall_04_grey', _slab(c4, z0, z0 + 2.0))
    # (the flat worn-patch rectangles of the first passes read as pasted decals: removed, T3 lead review)
    # cables along the floor at the wall foot and hanging wires from the ceiling
    for x, y, yaw in ((-10500.0, T.Y1 - 22.0, 0.0), (-9900.0, T.Y1 - 30.0, 180.0), (-10250.0, T.YE + 60.0, 0.0)):
        place(m, 'ground_wires_01_multicolored', x, y, yaw=yaw)
    for x in (-10700.0, -10350.0, -9980.0, -9600.0):
        hang(m, 'hanging_wires_01_multicolored', x, Y1 - 100.0, rnd.uniform(0, 360), T)


# ------------------------------------------------------------------------------------------------ light
def lights(m, T, mat):
    """pools, not wash: ten fixtures on a 288 pitch in two staggered rows, radius FIX_R (baked, x2.5: ~310), two of them dead, the machine's key, the beam (the strongest light) and a
    warm glow at the screen. Models: the stock hung fluorescent over each emissive housing"""
    m.use('terminus_lights')
    dead = {3, 8}
    k = 0
    for row, y in enumerate((-4790.0, -4470.0)):
        for j in range(5):
            x = T.X0 + 72.0 + 144.0 + 288.0 * j + (144.0 if row else 0.0)
            if x > T.X1 - 60.0:
                x -= 288.0 * 5
            k += 1
            model = 'me_lightfluohang_damaged' if k in dead else ('me_lightfluohang_on' if k % 3 else 'me_lightfluohang_onebulb')
            hang(m, model, x, y, 90.0, T, id='terminus_fix_%d_model' % k)
            if k in dead:
                continue
            B.box(m, [x - 28.0, y - 6.0, T.ZC - 16.0, x + 28.0, y + 6.0, T.ZC - 15.0], MAT['diffuser'], mode='render', id='terminus_fix_%d_diffuser' % k)
            B.light(m, (x, y, T.ZC - 22.0), color=(1.0, 0.96, 0.84), radius=FIX_R, intensity=FIX_I, group=T.LIGHT_GROUP, id='terminus_fix_%d_light' % k)
    # the beam
    tx, ty, tz = T.SCREEN[0], T.SCREEN[1], T.SCREEN[2]
    d = (tx - T.LENS[0], ty - T.LENS[1], tz - T.LENS[2])
    ln = math.sqrt(sum(v * v for v in d))
    half = math.degrees(math.atan2(T.SCREEN[3] / 2, ln))
    B.light(m, T.LENS, color=(1.0, 0.74, 0.42), radius=ln * 1.5, intensity=T.BEAM, group=T.LIGHT_GROUP, type='spot',
            dir=[round(v / ln, 4) for v in d], inner=round(half * 0.85, 1), outer=round(half * 1.3, 1), id='terminus_beam')
    T.machine_key(m, mat)
    # warm glow at the foot of the screen (spills onto the edge strip) and a dim cold one at each end
    B.light(m, (tx, T.Y0 + 70.0, 30.0), color=(1.0, 0.68, 0.36), radius=130.0, intensity=1.0, group=T.LIGHT_GROUP, id='terminus_screen_glow')
    # the reel on a white panel (a projection screen with a dark frame), then the picture in front of it
    pw, ph = T.SCREEN[3] + 36.0, T.SCREEN[4] + 36.0
    K.rbox([tx - pw / 2 - 5.0, T.Y0, tz - ph / 2 - 5.0, tx + pw / 2 + 5.0, T.Y0 + 3.0, tz + ph / 2 + 5.0], MAT['black'], c=0.4)
    K.rbox([tx - pw / 2, T.Y0, tz - ph / 2, tx + pw / 2, T.Y0 + 4.0, tz + ph / 2], 'w/plaster_wall_04_grey_dark_02', c=0.2)
    B.decal(m, image=T.screen_picture(), at=(tx, T.Y0 + 4.5, tz), normal=(0, 1, 0), size=(T.SCREEN[3], T.SCREEN[4]), id='terminus_screen_picture')
    # one cold wash at the arrival end so the slots are not in the dark
    B.light(m, (T.ARRIVAL[0] + 40.0, T.ARRIVAL[1], 200.0), color=(0.86, 0.92, 1.0), radius=120.0, intensity=2.0, group=T.LIGHT_GROUP, id='terminus_arrival_light')


def build(m, T, mat):
    shell(m, T, mat)
    columns(m, T, mat)
    dress(m, T, mat)
    lights(m, T, mat)
    K.layer(m, 'shell')
    K.flush(m)
    return K.report
