r"""plat_items: the gameplay contents of bible zones 8 and 9 (Platform A West and the 23:47) that the platform document carries (worker ITEMS, 30 Nov 2026).

    called by station_doc.build after plat_dress.build:  plat_items.build(m, base)

Layers: plat_items (the sub-machine gun wall buy with its chalk mark, the ceiling spawner and its duct, the markers the zero stud module reads, the quest clock 2 marker),
party_car (car 6: streamers, mirror ball, hung speakers, forty pairs of street shoes on the seats; render only, its own layer: harmless before car 6 exists) and plat_mural
(mural 1 of the five Zero King murals, on the pit wall).

What is NOT here (it is in plat_base.py, the base rows): the perk machines (Racin' Stripes, Bon Voyages, Tuff 'Nuff), the Third Rail volume, the zero stud module's listing.
What is here but not placed at all: anything the game has no system for (Live Rail parts and fuse swap, skate-wheel trophies, the Conductor's walk, the Roller-round spawn,
the mural log): see docs/station-zero/redesign/P1-PLATFORM-A.md "Items" and the worker's report. No stand-in is placed for them.

Coordinates as plat_west: yaw 0 = +x, 90 = +y; deck z -320; the north wall is y 2400 (the shell's face y 2399.5), the pit wall (far wall) y 1200 (the shell's face y 1200.5).
Car 6 (T1, phase B): origin (3135.5, 1488, -356.31), yaw 180, floor -320.41, roof -166.31. Interior measured on the car's triangles (plat_b/train/cartris.pkl): seat tops z -296,
seats at |y - 1488| 30..48, the aisle |y - 1488| < 26, a door bay at car-local x -158..-70 on the door side (local +y).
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
import hall_body as HB  # noqa: E402

REPORT = {}
LAYERS = ('plat_items', 'party_car', 'plat_mural')
ART = r'C:\studio-data\sz\film\station\plat_b\items\art'
RUNTIME_ART = os.path.join(os.path.expanduser('~'), 'Documents', 'IW7-Runtime', 'iwz-stage2', 'art')
Z0 = -320.0
NORTH = 2399.5
MAT = {'black': 'w/metal_painted_01_black', 'steel': 'w/metal_painted_grey_03', 'vent': 'w/metal_vent_02', 'chrome': 'w/metal_chrome_trim_03', 'alu': 'w/metal_aluminum_brushed_clearcoat',
       'red': 'w/metal_painted_red_01', 'yellow': 'w/metal_painted_yellow_01', 'blue': 'w/metal_painted_dark_blue', 'white': 'w/dt_tile_ceramic_white'}

# ------------------------------------------------------------------------------------------------ the sub-machine gun (zone 9: wall weapon, sub-machine gun 1250)
SMG_X = 2060.0                      # east deck, north wall: between the pilaster at 1920 and the base spawner at (2250, 2000); the east deck's 3 other things on this wall stand at 1500 (Tuff 'Nuff) and 1300 (benches)


def chalk_png(cls='smg_1250'):
    """the wall buys' chalk mark (the SDK's art: chalk_<class>_<price>_c.tga, RGBA, alpha = the chalk) as a png beside the document: the base's own decal (layout `decals`) is a
    base row of the 19-zone generator; a document decal draws a picture file of the author's, its alpha is the coverage (studio B.decal image=)"""
    from PIL import Image
    dst = os.path.join(ART, 'chalk_%s.png' % cls)
    if not os.path.isfile(dst):
        src = os.path.join(RUNTIME_ART, 'chalk', 'chalk_%s_c.tga' % cls)
        os.makedirs(ART, exist_ok=True)
        Image.open(src).convert('RGBA').save(dst)
    return dst


def smg(m):
    m.use('plat_items')
    B.wallbuy(m, (SMG_X, NORTH - 15.5, Z0), weapon_class='smg', cost=1250, yaw=0.0, layer='plat_items', id='plat_wall_smg')
    B.decal(m, image=chalk_png('smg_1250'), at=(SMG_X, NORTH, -252.0), normal=(0.0, -1.0, 0.0), size=(80.0, 40.0), layer='plat_items', id='plat_chalk_smg_1250')
    REPORT['smg'] = {'weapon_class': 'smg', 'cost': 1250, 'at': [SMG_X, NORTH - 15.5, Z0], 'chalk': 'chalk_smg_1250 (the SDK art, as a picture decal at z -252, 80 x 40)',
                     'note': 'the rifle (iw7_m4_zm, base row, (-1250, 2384, -256)) sells at the stock cost 1500 (E-shipped-map-numbers 4.2: iw7_m4_zm 1,500): the bible figure; its chalk decal chalk_rifle_1500 is a base row'}


# ------------------------------------------------------------------------------------------------ the ceiling spawner (zone 9: platform floor, ceiling)
CEIL_X, CEIL_Y = 1920.0, 2270.0     # the centre of a jack arch bay (ribs at x 1800 and 2040), clear of the hanging tubes (y 1852 and 2148), the pilaster at 1920 stands on the wall


def ceiling_spawner(m):
    """a hanging duct stub with its grille kicked open under the vault; the spawner's origin is 128 above the deck (the drop moves the body about 128 below the origin, measured:
    an origin on the floor sends the zombie out of the map). `studio check` reports ZOMBIE_STOPS for it because it does not model the drop: expected."""
    m.use('plat_items')
    S = P.Soup()
    x, y = CEIL_X, CEIL_Y
    h = 24.0
    zt, zb = -4.0, -168.0
    S.add(MAT['steel'], P.bevel_box(x - h, y - h, zb, x + h, y + h, zt, c=0.8, top=0.8))
    S.add(MAT['black'], P.bevel_box(x - h - 4.0, y - h - 4.0, zb - 3.0, x + h + 4.0, y + h + 4.0, zb + 1.0, c=0.6, top=0.6))                  # the rim of the opening
    S.add(MAT['black'], P.quad((x - h + 2.0, y - h + 2.0, zb - 3.2), (x + h - 2.0, y - h + 2.0, zb - 3.2), (x + h - 2.0, y + h - 2.0, zb - 3.2), (x - h + 2.0, y + h - 2.0, zb - 3.2)))
    S.add(MAT['black'], P.quad((x - h + 2.0, y + h - 2.0, zb - 3.3), (x + h - 2.0, y + h - 2.0, zb - 3.3), (x + h - 2.0, y - h + 2.0, zb - 3.3), (x - h + 2.0, y - h + 2.0, zb - 3.3)))
    for dx in (-h - 4.0, h + 4.0):                                                                                                         # two hinges
        S.add(MAT['steel'], P.box(x + dx - 1.5, y - h - 5.0, zb - 4.0, x + dx + 1.5, y - h - 2.0, zb + 1.0))
    # the grille, hinged on the -y edge and swung open 55 degrees (hanging from it, bent out toward -y)
    hy, hz = y - h - 3.5, zb - 3.0
    ex, ey, ez = 0.0, -22.0, -32.0
    g = [(x - h + 1.0, hy, hz), (x + h - 1.0, hy, hz), (x + h - 1.0, hy + ey, hz + ez), (x - h + 1.0, hy + ey, hz + ez)]
    S.add(MAT['vent'], P.quad(*g))
    S.add(MAT['vent'], P.quad(g[3], g[2], g[1], g[0]))
    S.add(MAT['black'], P.box(x - h + 1.0, hy + ey - 1.0, hz + ez - 1.0, x + h - 1.0, hy + ey + 1.0, hz + ez + 1.0))
    HB.put_soup(m, S, 'plat_ceiling_duct', 'plat_items')
    sid = B.spawner(m, (x, y, Z0 + 128.0), 270.0, kind='ceiling', layer='plat_items', id='plat_spawn_ceiling_east')
    REPORT['spawner'] = {'id': sid, 'kind': 'ceiling', 'origin': [x, y, Z0 + 128.0], 'duct': 'steel duct 48 wide from the vault (z -4) to z -168, grille kicked open on its -y hinge',
                         'expected_check_row': 'ZOMBIE_STOPS (the check does not model the ceiling drop)'}
    return sid


# ------------------------------------------------------------------------------------------------ markers the game scripts read
STUD = (-500.0, 1900.0, -319.6)       # plat_dress.clock_and_stud: the brass stud's top (FZ), under the hanging clock at (-500, 1900, -128)
CLOCK_MODEL = 'sign_clock_04'


def station_clocks(m, base):
    """every stopped clock of the station: the document's `sign_clock_04` props (the hanging clock of Platform A's two faces count once) and the base's own rows of that model that
    no layer removes (a replace box with props). The Terminus clock runs: it is not one of them."""
    pts = []
    for o in m.objects():
        if o.get('kind') == 'prop' and o.get('model') == CLOCK_MODEL and not str(o.get('id', '')).startswith('terminus_clock'):
            pts.append((str(o['id']), tuple(float(v) for v in o['origin'])))
    boxes = [o['box'] for o in m.objects() if o.get('kind') == 'replace' and o.get('box') and 'props' in (o.get('what') or ['render', 'collision', 'nav'])]
    n_base = 0
    sp = os.path.join(base, 'smodels.txt') if base else None
    if sp and os.path.isfile(sp):
        for ln in open(sp, encoding='utf-8').read().splitlines():
            w = ln.split()
            if len(w) >= 4 and w[0] == CLOCK_MODEL:
                p = tuple(float(v) for v in w[1:4])
                if not any(b[0] <= p[0] <= b[3] and b[1] <= p[1] <= b[4] and b[2] <= p[2] <= b[5] for b in boxes):
                    pts.append(('base_%d' % n_base, p))
                    n_base += 1
    out = []
    for i, p in pts:
        if not any(math.dist(p, q) < 8.0 for _, q in out):
            out.append((i, p))
    return out, n_base


def markers(m, base):
    m.use('plat_items')
    B.marker(m, 'zero_stud', STUD, name='plat_stud', layer='plat_items', id='plat_marker_zero_stud')
    # quest clock 2 (04-PAP-QUEST, modules/quest.gsc q1_spawn_clocks): Platform A's hanging stopped clock; the module's marker is a floor point and puts its usable 88 above it
    B.marker(m, 'quest_clock', (-500.0, 1900.0, Z0), name='clock_2', layer='plat_items', id='plat_marker_quest_clock_2')
    clocks, n_base = station_clocks(m, base)
    for k, (i, p) in enumerate(clocks):
        B.marker(m, 'station_clock', p, name=i[:40], layer='plat_items', id='plat_marker_clock_%d' % k)
    REPORT['markers'] = {'zero_stud': list(STUD), 'quest_clock_2': [-500.0, 1900.0, Z0], 'station_clocks': len(clocks), 'from_base': n_base,
                         'clock_ids': [i for i, _ in clocks]}


# ------------------------------------------------------------------------------------------------ the Party Car (car 6)
CAR6 = (3135.5, 1488.0)               # world = origin - local (the car is turned 180)
SEAT_Z, ROOF_Z = -296.0, -166.31
DOOR_BAY = (-158.0, -70.0)
SHOES = 'p7_54i_gear_shoes'           # stock (cp_disco): a pair, 11.9 long x 15.9 wide x 5 high, origin at the middle of the footprint, on the ground
SPEAKER = 'zmb_rave_boom_speaker_03'  # stock (cp_disco): 33 x 48 x 24.4, origin on its bottom
N_PAIRS = 40


def car6_xy(lx, ly):
    return CAR6[0] - lx, CAR6[1] - ly


def ribbon(S, mat, pts, width):
    """a vertical ribbon (a streamer) through the points: quads, both faces"""
    for a, b in zip(pts[:-1], pts[1:]):
        q = (a, b, (b[0], b[1], b[2] - width), (a[0], a[1], a[2] - width))
        S.add(mat, P.quad(*q))
        S.add(mat, P.quad(q[3], q[2], q[1], q[0]))


def icosphere(r, sub=2):
    t = (1.0 + 5.0 ** 0.5) / 2.0
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
         (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    nrm = lambda p: tuple(c / math.sqrt(sum(d * d for d in p)) for c in p)
    tris = [[nrm(v[a]), nrm(v[b]), nrm(v[c])] for a, b, c in f]
    for _ in range(sub):
        nt = []
        for a, b, c in tris:
            ab, bc, ca = nrm(tuple((x + y) / 2 for x, y in zip(a, b))), nrm(tuple((x + y) / 2 for x, y in zip(b, c))), nrm(tuple((x + y) / 2 for x, y in zip(c, a)))
            nt += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
        tris = nt
    return [[tuple(c * r for c in p) for p in t] for t in tris]


def party_car(m):
    m.use('party_car')
    S = P.Soup()
    # the mirror ball over the middle of the car: a faceted sphere (flat tiles), chrome and brushed aluminium tiles alternating, hung on a rod from the roof
    cx, cy = CAR6
    zc, r = -196.0, 13.0
    tris = icosphere(r)
    for k, t in enumerate(tris):
        S.add(MAT['chrome'] if (k * 7 + k // 5) % 3 else MAT['alu'], P._outward([[(cx + p[0], cy + p[1], zc + p[2]) for p in t]], (cx, cy, zc)))
    S.add(MAT['black'], P.box(cx - 0.8, cy - 0.8, zc + r - 1.0, cx + 0.8, cy + 0.8, ROOF_Z + 1.0))
    S.add(MAT['black'], P.bevel_box(cx - 4.0, cy - 4.0, ROOF_Z - 3.0, cx + 4.0, cy + 4.0, ROOF_Z, c=0.6, top=0.6))                          # the little motor on the roof
    # streamers: ribbons zigzagged across the roof from side to side, sagging 20 in the middle; red, yellow, blue, white in turn
    cols = [MAT['red'], MAT['yellow'], MAT['blue'], MAT['white']]
    rng = random.Random(1231)
    n = 0
    for k, lx in enumerate(range(-228, 229, 38)):
        a = car6_xy(lx, -58.0)
        b = car6_xy(lx + (19 if k % 2 else -19), 58.0)
        sag = 18.0 + rng.uniform(0, 8)
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ROOF_Z - 6.0 - sag * 4.0 * t * (1.0 - t)) for t in [i / 10.0 for i in range(11)]]
        ribbon(S, cols[k % 4], pts, 3.5)
        n += 1
    # two speakers hung from the roof at the car's ends over the aisle (the sound system): 24 tall, bottom at z -196, a rod each
    hung = []
    for lx in (-205.0, 205.0):
        x, y = car6_xy(lx, 0.0)
        hung.append((x, y))
        S.add(MAT['black'], P.box(x - 0.8, y - 0.8, -196.0 + 23.0, x + 0.8, y + 0.8, ROOF_Z + 1.0))
        B.prop(m, SPEAKER, (x, y, -196.0 - 0.0), yaw=180.0 if lx < 0 else 0.0, layer='party_car', id='party_speaker_%s' % ('w' if lx < 0 else 'e'))
    HB.put_soup(m, S, 'party_deco', 'party_car')
    # forty pairs of street shoes on the seats, toes to the aisle, in a neat row; none in the door bay (local +y), none under the hung speakers is needed (they hang over the aisle)
    step = 17.0
    lxs = [-222.0 + step * i for i in range(int(444.0 / step) + 1)]
    door = [lx for lx in lxs if not (DOOR_BAY[0] - 14.0 <= lx <= DOOR_BAY[1] + 14.0)]       # the door side (local +y): every step but the door bay
    n2 = N_PAIRS - len(door)                                                                  # the other side: the rest, spread evenly along the car
    other = [-222.0 + 444.0 * i / (n2 - 1) for i in range(n2)]
    assert 444.0 / (n2 - 1) >= 16.0, 'pairs of shoes would overlap'
    pos = [(lx, 39.0) for lx in door] + [(lx, -39.0) for lx in other]
    for k, (lx, ly) in enumerate(pos):
        x, y = car6_xy(lx, ly)
        B.prop(m, SHOES, (x, y, SEAT_Z), yaw=90.0 if y < CAR6[1] else 270.0, layer='party_car', id='party_shoes_%02d' % k)
    REPORT['party_car'] = {'pairs': len(pos), 'streamers': n, 'ball': {'at': [cx, cy, zc], 'radius': r, 'tiles': len(tris)}, 'speakers_hung': hung,
                           'stock': {'shoes': SHOES + ' (cp_disco)', 'speaker': SPEAKER + ' (cp_disco)', 'mirror ball': 'none in stock: authored (faceted sphere, stock chrome)',
                                     'streamers': 'none in stock: authored ribbons in stock painted-metal colours'},
                           'assumption': 'car 6 turned 180 puts the door side (local +y) on world -y; the shoes skip the door bay there'}


# ------------------------------------------------------------------------------------------------ mural 1: the Zero Kings (pit wall)
MURAL_X = (-1395.0, -755.0)           # between the pit lamps at x -1450 and -700 (plat_west.py bx), 640 wide
MURAL_Z = (-350.0, -190.0)            # 160 tall; the deck's lip hides the wall below z -356 from the cameras on the deck
MURAL_Y = 1201.0                      # the shell's far-wall overlay is at 1200.5: 0.5 proud of it


def mural(m, png=None):
    from PIL import Image
    png = png or os.path.join(ART, 'mural_zero_kings.png')
    if not os.path.isfile(png):
        raise SystemExit('plat_items: the mural picture is missing: %s (python -B plat_items.py --art)' % png)
    w, h = Image.open(png).size
    if (w & (w - 1)) or (h & (h - 1)):
        raise SystemExit('plat_items: the mural picture sides must be powers of two (%dx%d)' % (w, h))
    m.use('plat_mural')
    mat = B.material(m, 'sz_mural_zero_kings', color=png, gloss=0.3, tile=(640.0, 160.0), layer='plat_mural', id='plat_mural_mat')
    x0, x1 = MURAL_X
    z0, z1 = MURAL_Z
    y = MURAL_Y
    A, Bp, C, D = (x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)          # viewed from +y the picture's left is +x
    B.mesh(m, mat, tris=[[A, Bp, C], [A, C, D]], uvs=[[[0, 0], [1, 0], [1, 1]], [[0, 0], [1, 1], [0, 1]]], mode='render', layer='plat_mural', id='plat_mural_zero_kings')
    # the base's electrical control box on the far wall at x -1150 (y 1201, z -300) stood on the picture: it leaves (props only); the other three boxes stay
    B.replace(m, box=[x0, y - 24.0, z0 - 60.0, x1, y + 40.0, z1 + 20.0], what=['props'], layer='plat_mural', id='plat_mural_clear')
    REPORT['mural'] = {'size': [x1 - x0, z1 - z0], 'face_y': y, 'picture': png, 'pixels': [w, h], 'material': mat, 'lit_by': 'plat_pit_lamp_2 and _3 (bulkheads at x -1450 and -700, z -250)'}


# ------------------------------------------------------------------------------------------------ cameras (worker DENSITY): where the things of this module are looked at
CAMS = [('party_car', (3345.0, 1488.0, -258.0), 180.0, 2.0),               # inside car 6 (floor -320.41) at its east end, looking west along the aisle
        ('plat_mural', (-1075.0, 1412.0, -322.0), 270.0, -4.0),            # from the pit floor strip (z -384 + 62) at the track side, to mural 1 on the far wall (y 1200)
        ('plat_smg', (2040.0, 2200.0, -258.0), 90.0, 3.0),                  # the east deck's SMG wall buy at (2060, 2384) with its chalk mark
        ('plat_duct', (1960.0, 2090.0, -258.0), 102.5, -38.0)]             # up at the east ceiling spawner's duct at (1920, 2270)


def cameras(m):
    m.use('plat_cams')
    for nm, eye, yaw, pitch in CAMS:
        B.camera(m, nm, eye, yaw, pitch=pitch, id=nm)
    REPORT['cameras'] = [c[0] for c in CAMS]


# ------------------------------------------------------------------------------------------------ build
def build(m, base=None):
    for lay in LAYERS:
        m.add_layer(lay)
    smg(m)
    ceiling_spawner(m)
    markers(m, base)
    party_car(m)
    mural(m)
    cameras(m)
    return {'layers': list(LAYERS), 'report': REPORT}


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--art', action='store_true', help='draw the mural picture (procedural) into %s' % ART)
    a = ap.parse_args(argv)
    if a.art:
        import plat_mural_art
        print(plat_mural_art.draw(os.path.join(ART, 'mural_zero_kings.png')))


if __name__ == '__main__':
    main()
