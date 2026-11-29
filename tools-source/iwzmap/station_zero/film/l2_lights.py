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


TROF_ROW = _f('L2_TROF', 0.15)            # strength of a bright troffer, document units (x 27,000 = the engine row; stock median 0.41, 90th percentile 1.04)
TROF_RADIUS = _f('L2_TROF_R', 360.0)
TROF_CONE = (_f('L2_TROF_IN', 20.0), _f('L2_TROF_OUT', 40.0))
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
PANEL_PLAN = [(1.0, True), (0.3, False), (1.0, True), (0.8, False), (1.0, True), (0.3, False),
              (0.9, True), (1.0, False), (0.3, False), (1.0, True), (0.8, False), (1.0, True)]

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


def apply(m, A):
    troffers(m)
    pools(m)
    fills(m)
    interiors(m, A)
    tame(m, A)
    end_walls(m, A)
    spills(m, A)
    washes(m, A)
    return dict(REPORT)
