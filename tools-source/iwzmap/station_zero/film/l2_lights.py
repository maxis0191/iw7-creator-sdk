r"""l2_lights: the Arcade's light design, rebuilt to stock's measured design (worker L2, 28 Nov 2026; docs/station-zero/redesign/L2-LIGHTING.md).

A post-pass on the finished document (station_doc.build calls `apply(m)` after the goods and the Terminus are in): it only changes LIGHT records and adds
light records, by id or by the source of the fixture they belong to. It touches no geometry and no goods module, so a shop-interior worker's files never
meet it. Every number below is read off the stock control room (L2-LIGHTING.md section 1): stock lights a place with few strong, narrow, shadow casting
spots (29 engine spots in a 1,400 x 1,450 box, outer half angle 20 / 40 / 45, row 3,700 / 11,000 / 28,000) so the floor has pools and dark between
them and the ceiling stays dark; the Arcade had 12 wide (85 degree) baked ceiling fills of one strength that lit walls and ceiling as much as the floor.

    ceiling troffers   12 live panels: a narrow cone straight down, engine light with its bounce baked; a share casts shadows (the columns, benches,
                       the floor machine); a share is dim (a failing tube); the dead panels (hall_body) stay unlit
    shop pools         the four coloured pools outside the fronts: stock-scale strength, a soft cone (no hard-edged disc)
    shop spill         one engine light inside each shop at its opening, aimed out at the hall: the shop's own interior light spilling over the shutter line
                       (the baker treats glass as an occluder, so the baked interior lights never reach the hall)
    colonnade tubes, wall lanterns, emergency lamps   baked, weaker
Everything stays in group `emergency` (on in both light states of the lit-first base): the darkness logic is untouched.
"""
import math
import os

# --- knobs (the env names let a variant be built for a sweep without editing the file) ---
def _f(name, default):
    return float(os.environ.get(name, default))


TROF_ROW = _f('L2_TROF', 0.4)            # strength of a bright troffer, document units (x 27,000 = the engine row; stock median 0.41, 90th percentile 1.04)
TROF_RADIUS = _f('L2_TROF_R', 360.0)
TROF_CONE = (_f('L2_TROF_IN', 14.0), _f('L2_TROF_OUT', 30.0))
POOL_K = _f('L2_POOL_K', 0.5)           # the four pools' strength against what they were
POOL_CONE = (_f('L2_POOL_IN', 15.0), _f('L2_POOL_OUT', 35.0))
SPILL_I = _f('L2_SPILL', 1.2)
SPILL_RADIUS = _f('L2_SPILL_R', 520.0)
SPILL_DEPTH = _f('L2_SPILL_DEPTH', 170.0)     # R5: 70 put the light 33 from the Needle Drop window rack (E = I (100/33)^2 = 9 I): the racks' backs and the sleeves read as blown stone and white cubes
TUBE_K = _f('L2_TUBE_K', 0.1)
INT_K = _f('L2_INT_K', 0.75)
INT_CONE = (28.0, 62.0)
WASH_I = _f('R6_WASH', 0.7)                # R6: the south wall's poster washes (runtime, shadowed)
WASH_RADIUS = _f('R6_WASH_R', 260.0)
WASH_CONE = (_f('R6_WASH_IN', 14.0), _f('R6_WASH_OUT', 32.0))
FRONT_K = _f('L2_FRONT_K', 0.3)      # the wide spots under the bulkhead that throw each shop's front fixtures onto the hall floor evenly
FRONT_CONE = (22.0, 52.0)

# the live panels, in arcade_shell.LIVE order: (strength factor, shadows)   dim = a failing tube, 0.3
PANEL_PLAN = [(1.0, True), (1.0, True), (0.9, True), (0.5, False), (1.0, True), (1.0, True), (0.55, False), (1.0, True), (1.0, True)]      # LP-arcade: nine live panels (three more went dead), two failing

SHADOW_ALL = _f('L2_SHADOW_ALL', 1.0) > 0.5          # R5: stock's engine lights are 90 % shadow casting (26 of 29)
TAME = _f('R4_TAME', 0.45)             # R4: how far a saturated interior colour is mixed toward warm white (review 3: a flat saturated magenta wall)
TAME_WHITE = (1.0, 0.92, 0.85)
TAME_SAT = 0.45                        # a light whose channels spread over this share of its peak is tamed

REPORT = {}


def _lights(m):
    return [o for o in m.objects() if o.get('kind') == 'light']


def _prop_source(m, light_id):
    """the fixture kind of a fixture's light ('fixture_7_l1' -> 'ceiling_tube'), else None"""
    if light_id.startswith('fixture_') and '_l' in light_id:
        pid = light_id.rsplit('_l', 1)[0]
        if pid in m:
            return (m.get(pid).get('source') or '').replace('fixture:', '')
    return None


def troffers(m):
    n = 0
    for k, (f, sh) in enumerate(PANEL_PLAN):
        lid = 'light_panel_%d' % k
        if lid not in m:
            continue
        kw = dict(intensity=round(TROF_ROW * f, 3), radius=TROF_RADIUS, inner=TROF_CONE[0], outer=TROF_CONE[1], runtime=True, bake='bounce')
        if sh or SHADOW_ALL:
            kw['shadows'] = True
        m.update(lid, **kw)
        n += 1
    REPORT['troffers'] = n


def pools(m):
    for nm in ('needle_drop', 'copy_stop', 'hole_nine', 'heel_key'):
        lid = 'light_pool_%s' % nm
        if lid in m:
            o = m.get(lid)
            m.update(lid, intensity=round(o['intensity'] * POOL_K, 3), inner=POOL_CONE[0], outer=POOL_CONE[1])
    REPORT['pools'] = POOL_K


def fills(m):
    """the colonnade tubes and the wall lamps: weaker baked fill"""
    n = 0
    for o in _lights(m):
        kind = _prop_source(m, o['id'])
        if kind in ('ceiling_tube', 'wall_lantern', 'emergency_wall') and o.get('group') == 'emergency' and not o.get('runtime'):
            m.update(o['id'], intensity=round(o['intensity'] * TUBE_K, 3))
            n += 1
    REPORT['fills'] = n


def interiors(m, A):
    """the shops' own fills: their wide (80 to 85 degree) spots made flat, evenly lit rooms; the cone is narrowed and a little weaker so a shop has a lit counter
    and shade at its sides. Selected by position (inside a unit, y past the shop line), not by id: a goods module's numbering is not ours"""
    n = nf = 0
    for o in _lights(m):
        if o.get('runtime') or o.get('type') != 'spot' or o.get('origin') is None:
            continue
        x, y = o['origin'][0], o['origin'][1]
        if y > A.Y1 + 4.0 and any(x0 <= x <= x1 for x0, x1 in A.UNITS.values()) and o.get('outer', 0) >= 80.0:
            m.update(o['id'], outer=INT_CONE[1], inner=min(o.get('inner', 30.0), INT_CONE[0]), intensity=round(o['intensity'] * INT_K, 3))
            n += 1
        elif A.Y1 - 40.0 < y <= A.Y1 + 4.0 and o.get('outer', 0) >= 80.0 and o.get('group') == 'emergency':
            m.update(o['id'], outer=FRONT_CONE[1], inner=min(o.get('inner', 30.0), FRONT_CONE[0]), intensity=round(o['intensity'] * FRONT_K, 3))
            nf += 1
    REPORT['interiors'] = n
    REPORT['fronts'] = nf


def tame(m, A):
    """R4: the shops' saturated interior colours (Hole Number Nine's pink 1 / 0.48 / 0.72 and violet 0.86 / 0.25 / 1 on a cream wall) made one flat saturated magenta wall in
    review 3: the shop's lit surfaces take the colour of their light, and a beige wall under a saturated light has no tone of its own left. A light inside a unit whose colour
    spreads over TAME_SAT of its peak is mixed TAME toward warm white (the peak kept, so the energy is the same); the signs and the pools outside keep their full colour"""
    n = 0
    for o in _lights(m):
        if o.get('runtime') or o.get('origin') is None or not o.get('color'):
            continue
        x, y = o['origin'][0], o['origin'][1]
        if not (y > A.Y1 + 4.0 and any(x0 <= x <= x1 for x0, x1 in A.UNITS.values())):
            continue
        c = list(o['color'])
        pk = max(c)
        if pk <= 0 or (pk - min(c)) / pk < TAME_SAT:
            continue
        m.update(o['id'], color=[round(v * (1 - TAME) + w * TAME, 4) for v, w in zip(c, TAME_WHITE)])
        n += 1
    REPORT['tamed'] = n


def spills(m, A):
    """a shop's own light over its shutter line, aimed out at the hall"""
    import sys
    sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
    from studio import build as B
    m.use('lights')
    cols = {'needle_drop': (1.0, 0.62, 0.3), 'copy_stop': (0.82, 0.92, 1.0), 'hole_nine': (1.0, 0.55, 0.78), 'heel_key': (1.0, 0.78, 0.5)}
    for nm, (x0, x1) in A.UNITS.items():
        cx = (x0 + x1) / 2
        org = (cx, A.Y1 + SPILL_DEPTH, 96.0)
        d = (0.0, -1.0, -0.12)
        ln = math.sqrt(sum(c * c for c in d))
        B.light(m, org, id='l2_spill_%s' % nm, color=cols[nm], radius=SPILL_RADIUS, intensity=SPILL_I, type='spot', dir=[round(c / ln, 4) for c in d],
                inner=30.0, outer=70.0, group='emergency', bake='bounce', layer='lights')
    REPORT['spills'] = len(A.UNITS)


def washes(m, A):
    """R6: stock lights its posters (a narrow shadowed spot on the wall picture): one wash per poster group of the south wall (the light boxes in pairs, the film poster,
    the notice frame), 70 off the wall at 214 high aimed at the picture's middle; engine lights with their bounce baked, shadow casting (the benches and the phones shade them)"""
    import sys
    sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
    from studio import build as B
    m.use('lights')
    y = A.YS
    n = 0
    for k, (x, z) in enumerate(((-2880.0, 100.0), (-2315.0, 112.0), (-2140.0, 112.0), (-1975.0, 112.0))):
        d = (0.0, -70.0, z - 214.0)
        ln = math.sqrt(sum(c * c for c in d))
        B.light(m, (x, y + 70.0, 214.0), id='r6_wash_%d' % k, color=(1.0, 0.88, 0.7), radius=WASH_RADIUS, intensity=WASH_I, type='spot', dir=[round(c / ln, 4) for c in d],
                inner=WASH_CONE[0], outer=WASH_CONE[1], group='emergency', bake='bounce', runtime=True, shadows=True, layer='lights')
        n += 1
    REPORT['washes'] = n


END_WALL_K = _f('R8_END_WALL_K', 0.15)      # R8: Needle Drop's west bulb strip stands 109 from the hall's west wall (it lit that wall at 0.16 of its 0.31, in 2000 K orange: "blown-out yellow", reviews 7)
END_WALL_REACH = 140.0


def end_walls(m, A):
    """a baked point light of a shop front's bulb strip within END_WALL_REACH of an end wall of the hall washes that wall in the strip's orange (the strip is a marquee for the floor and
    the fascia, not a wall wash): its energy is cut, selected by position"""
    n = 0
    for o in _lights(m):
        if o.get('runtime') or o.get('type') == 'spot' or o.get('origin') is None or o.get('group') != 'emergency':
            continue
        if _prop_source(m, o['id']) != 'bulb_strip':
            continue
        x = o['origin'][0]
        if x - A.XW < END_WALL_REACH or A.XE - x < END_WALL_REACH:
            m.update(o['id'], intensity=round(o['intensity'] * END_WALL_K, 3))
            n += 1
    REPORT['end_walls'] = n


LP_POOL = {   # shop: (x, y, z) of the pool's lamp = a lit stock model of the shop front (a bulb strip under its fascia; Needle Drop's west strip), colour, strength factor, outward side
    'needle_drop': ((-2725.0, 4286.0, 163.0), (1.0, 0.62, 0.3), 0.55),
    'copy_stop': ((-2305.0, 4264.0, 168.0), (0.9, 0.95, 1.0), 0.55),
    'hole_nine': ((-1862.0, 4264.0, 168.0), (1.0, 0.7, 0.62), 0.5),
    'heel_key': ((-1532.0, 4264.0, 168.0), (1.0, 0.72, 0.45), 0.55),
}
LP_SPILL = {  # shop: (x, y, z) at a lit model of the shop's front (its OPEN neon, a wall lamp, a pier bulkhead), aim side
    'needle_drop': ((-2740.0, 4306.0, 90.0), 0.3),
    'copy_stop': ((-2415.0, 4296.0, 160.0), 0.3),
    'hole_nine': ((-1962.0, 4290.0, 120.0), 0.4),
    'heel_key': ((-1632.0, 4290.0, 140.0), 0.4),
}


def lp_lamps(m, A):
    """LP-arcade (3 Dec 2026): every light stands on a lit model or an emissive surface the player sees. The four pools move under their fascia's bulb strip (the strip is the marquee that
    lights the tiles in front of the shop), the four spills onto a lit lamp of the shop's front, the poster washes onto stock wall lamps, and each live ceiling panel gets its diffuser as
    an emissive box (the panels are one merged mesh, so the rule found no surface at the light)"""
    sys_path = os.environ.get('STUDIO_ROOT', r'C:\studio')
    import sys
    sys.path.insert(0, sys_path)
    from studio import build as B
    for k in range(len(PANEL_PLAN)):
        lid = 'light_panel_%d' % k
        if lid not in m:
            continue
        o = m.get(lid)['origin']
        z = A.GRID_Z - 1.0
        B.box(m, [o[0] - 21.0, o[1] - 21.0, z - 0.4, o[0] + 21.0, o[1] + 21.0, z], 'w/emissive_light_panel_white', mode='render', layer='ceiling', id='lp_lens_%d' % k)
    for nm, (org, col, k) in LP_POOL.items():
        lid = 'light_pool_%s' % nm
        if lid in m:
            o = m.get(lid)
            m.update(lid, origin=list(org), dir=[0.0, -0.8, -0.6], color=list(col), intensity=round(o['intensity'] * k, 3))
    for nm, (org, side) in LP_SPILL.items():
        lid = 'l2_spill_%s' % nm
        if lid in m:
            x0, x1 = A.UNITS[nm]
            cx = (x0 + x1) / 2
            dx = 0.35 if cx > org[0] else -0.35 if cx < org[0] else 0.0
            d = (dx, -1.0, -0.1)
            ln = math.sqrt(sum(c * c for c in d))
            m.update(lid, origin=list(org), dir=[round(c / ln, 4) for c in d], intensity=round(SPILL_I * 0.45, 3), **({'color': [1.0, 0.64, 0.66]} if nm == 'hole_nine' else {}))
    lp_sources(m, A, B)
    m.use('lights')
    y = A.YS
    for k, (x, z) in enumerate(((-2880.0, 100.0), (-2315.0, 112.0), (-2140.0, 112.0), (-1975.0, 112.0))):
        lid = 'r6_wash_%d' % k
        if lid in m:
            m.remove(lid)
        ids = A.fix(m, 'wall_led', (x, y + 0.5, 214.0), 90.0, role='hall', key=True, kelvin=3000, intensity=0.5, radius=0.7)
        for lid2 in ids[1:]:
            o = m.get(lid2)
            d = (0.0, y + 9.0 - o['origin'][1], z - o['origin'][2])
            ln = math.sqrt(sum(c * c for c in d))
            m.update(lid2, dir=[round(c / ln, 4) for c in d], inner=WASH_CONE[0], outer=WASH_CONE[1], radius=WASH_RADIUS, intensity=WASH_I, shadows=True)


def lp_sources(m, A, B):
    """the rest of LP-arcade's source rule: a light farther than 24 from its lit model is slid onto the model (a pendant's bulb sits at its shade, not 40 below it); every lit lamp model gets a
    light (the fascia bulb strips a faint warm one each, the two lit hung tubes a cool spot, the desk lamps a pool); the jukebox's glow stands on a bulb strip over its front"""
    sys_ = __import__('sys')
    sys_.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
    from studio import lightrules as LR
    m.use('lights')
    B.prop(m, 'cp_disco_bulb_strip_01', (-2772.0, 4466.0, 64.0), yaw=270.0, layer='fronts', id='lp_jukebox_marquee')
    m.update('light_nd_jukebox', origin=[-2764.0, 4460.0, 66.0], radius=170.0, intensity=0.7)
    # the pendant bulbs' own distance
    lit = [(o['model'], tuple(o['origin'])) for o in m.objects() if o.get('kind') == 'prop' and o.get('model') in LR.LIT_MODELS and o.get('origin')]
    for o in list(m.objects()):
        if o.get('kind') != 'light' or o.get('origin') is None or not (-3100 < o['origin'][0] < -1100 and 3700 < o['origin'][1] < 4620):
            continue
        p = o['origin']
        best = min(lit, key=lambda t: math.dist(p, t[1]))
        d = math.dist(p, best[1])
        if 24.0 < d <= 48.0:
            f = 20.0 / d
            m.update(o['id'], origin=[round(best[1][i] + (p[i] - best[1][i]) * f, 2) for i in range(3)])
    # lit models with no light within 48: a light each
    lights = [o for o in m.objects() if o.get('kind') == 'light' and o.get('origin') is not None]
    n = 0
    for name, q in lit:
        if not (-3100 < q[0] < -1100 and 3700 < q[1] < 4620):
            continue
        if any(math.dist(q, l['origin']) <= 40.0 for l in lights):
            continue
        n += 1
        if name == 'cp_disco_bulb_strip_01':
            B.light(m, (q[0], q[1] - 6.0, q[2] - 4.0), color=(1.0, 0.7, 0.35), radius=160.0, intensity=0.09, group='emergency', layer='lights', id='lp_strip_%d' % n)
        elif name == 'me_lightfluohang_on':
            B.light(m, (q[0], q[1], q[2] - 8.0), color=(0.85, 0.95, 1.0), radius=300.0, intensity=0.25, group='emergency', type='spot', dir=[0.0, 0.0, -1.0], inner=30.0, outer=70.0, layer='lights', id='lp_tube_%d' % n)
        else:                                                           # a desk lamp: a small warm pool on the counter
            B.light(m, (q[0], q[1], q[2] + 14.0), color=(1.0, 0.8, 0.55), radius=130.0, intensity=0.3, group='emergency', layer='lights', id='lp_desk_%d' % n)
    REPORT['lp_new_lights'] = n


def apply(m, A):
    troffers(m)
    pools(m)
    fills(m)
    interiors(m, A)
    tame(m, A)
    end_walls(m, A)
    spills(m, A)
    washes(m, A)
    lp_lamps(m, A)
    return dict(REPORT)
