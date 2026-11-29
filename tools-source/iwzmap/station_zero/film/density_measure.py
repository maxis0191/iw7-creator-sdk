r"""density_measure: static models and decals per floor area and per metre of wall, in stock places and in a Studio document, split the same way (R9).

    python density_measure.py [doc folder] [--json out.json] [--md out.md]

Stock places: the control room's prefab `ctl_subway_east_lay` (rooms/prefabs, relative positions + origin) cut to K1's platform box, and the world database
of cp_disco (grammar/db) for the shop boxes. The document: the layers' props, cut to the hall box and to the four shop boxes. Classes (by model name; the
order matters, the first hit wins; `ceiling` models are those that hang):
    ceiling  hanging tubes and lamps, wire bundles and hanging wires
    wall     cables, pipes, conduit, fuse boxes, speakers, signs, posters, extinguishers, clocks, emergency lights, vents, hoses, panels, cabinets on a wall
    floor    litter, bags, boxes, bins, paper, bottles, cones, debris, clothes, pallets, tools
    other    structure, furniture, vehicles, fixtures, trade goods
Units are inches. "per 10k" = per 100 x 100 units of floor (K1's unit). "per m wall" = per 39.37 units of the measuring box's perimeter (the hall's north side is its
shop line, so the perimeter counts it, as the stock box's open sides count as well). Same function for both sides: nothing is tuned to the document.
"""
import json
import math
import os
import re
import sqlite3
import sys
from collections import Counter

PREFAB = r'C:\studio-data\rooms\prefabs\ctl_subway_east_lay\prefab.json'
DB = r'C:\studio-data\grammar\db\cp_disco.sqlite'
STOCK_BOX = (50.0, 2300.0, 230.0, 1110.0, 3180.0, 505.0)        # K1's platforms box
STOCK_FLOOR_Z = 280.0                                           # platform floor level in that box (the 175 props at 280..300 stand on it)
SHOP_BOXES = {'market': (-2760, 4690, 745, -2245, 5110, 1010), 'tl_lounge': (-2245, 4690, 745, -1865, 5110, 1010), 'pinkcat': (-1865, 4690, 745, -1125, 5110, 1010),
              'pizzeria': (-1125, 4690, 745, -685, 5110, 1010), 'crankshaft': (-685, 4690, 745, -215, 5110, 1010)}
CEILING = re.compile(r'lightfluohang|ceiling_mob|hanging_wire|wires_hanging|hanging_ceiling_lamp|ceiling_lamp|ceiling_spot|ceiling_recessed|fluorescent_light|bulb_strip')
WALL = re.compile(r'wire|pipe|conduit|fuse_box|loudspeaker|speaker|exit_sign|signage|poster|extinguisher|shutoff|panel|gauge|guage|clk_|clock|emergency_light|_vent|hose|elec_|junction|wall_mounted|wall_light|'
                  r'outlet|breaker|sign_|_sign|ow_sign|stopsign|caution|cable|bracket|trim_|handrail|equipment_wall')
FLOOR_FIRST = re.compile(r'flyer|wet_floor')
FLOOR = re.compile(r'trash|garbage|bag|newspaper|paper|debris|cardboard|_box|box_|burger|cigarette|bottle|container|duffle|pallet|hardhat|cloth|shirt|pants|magazine|toolbox|sandbag|'
                   r'sleeping|junktire|barrel|dumpster|plywood|food_trash|cup_|crate|cone|tire|mat_|coir|tool_|biohazard|luggage|suitcase|rubble|brick')


def classify(model, z_rel=0.0):
    n = model.lower()
    if CEILING.search(n):
        return 'ceiling'
    if FLOOR_FIRST.search(n):
        return 'floor'
    if WALL.search(n):
        return 'wall'
    if FLOOR.search(n):
        return 'floor'
    return 'other'


def stock_hall():
    d = json.load(open(PREFAB))
    o = d['origin']
    b = STOCK_BOX
    rows = []
    for p in d['props']:
        x, y, z = p['pos'][0] + o[0], p['pos'][1] + o[1], p['pos'][2] + o[2]
        if b[0] <= x <= b[3] and b[1] <= y <= b[4] and b[2] <= z <= b[5]:
            rows.append((p['model'], x, y, z - STOCK_FLOOR_Z))
    area = (b[3] - b[0]) * (b[4] - b[1])
    perim = 2 * ((b[3] - b[0]) + (b[4] - b[1]))
    return rows, area, perim


def stock_shops():
    c = sqlite3.connect(DB)
    out = {}
    for name, b in SHOP_BOXES.items():
        rows = [(m, x, y, z) for m, x, y, z in c.execute('select model, x, y, z from smodels where x between ? and ? and y between ? and ? and z between ? and ?',
                                                         (b[0], b[3], b[1], b[4], b[2], b[5]))]
        out[name] = (rows, (b[3] - b[0]) * (b[4] - b[1]), 2 * ((b[3] - b[0]) + (b[4] - b[1])))
    return out


def doc_places(folder):
    sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
    from studio import Map
    objs = [dict(o) for o in Map.load(folder).objects()]
    props = [o for o in objs if o['kind'] == 'prop' and not str(o['id']).startswith(('t1_', 'terminus'))]
    decals = [o for o in objs if o['kind'] == 'decal']
    hx0, hx1, hy0, hy1 = -2984.0, -1216.0, 3752.0, 4232.0
    hall_box = (hx0, hy0, hx1, hy1)
    places = {'hall': (hall_box, [(o['model'], o['origin'][0], o['origin'][1], o['origin'][2]) for o in props if hx0 <= o['origin'][0] <= hx1 and hy0 <= o['origin'][1] <= hy1],
                       [d for d in decals if hx0 <= d['at'][0] <= hx1 and hy0 <= d['at'][1] <= hy1])}
    fb = (-1200.0, 3200.0, 984.0, 4584.0)                                     # F1: the Fare Hall's floor between its walls
    places['fare_hall'] = (fb, [(o['model'], o['origin'][0], o['origin'][1], o['origin'][2]) for o in props if fb[0] <= o['origin'][0] <= fb[2] and fb[1] <= o['origin'][1] <= fb[3]],
                           [d for d in decals if fb[0] <= d['at'][0] <= fb[2] and fb[1] <= d['at'][1] <= fb[3]])
    for name, (x0, x1) in {'needle_drop': (-2960.0, -2640.0), 'copy_stop': (-2630.0, -1980.0), 'hole_nine': (-1970.0, -1650.0), 'heel_key': (-1640.0, -1320.0)}.items():
        b = (x0, 4232.0, x1, 4600.0)
        places[name] = (b, [(o['model'], o['origin'][0], o['origin'][1], o['origin'][2]) for o in props if b[0] <= o['origin'][0] <= b[2] and b[1] <= o['origin'][1] <= b[3]],
                        [d for d in decals if b[0] <= d['at'][0] <= b[2] and b[1] <= d['at'][1] <= b[3]])
    return places


def row(label, rows, area, perim, decals=None):
    c = Counter(classify(m, z) for m, x, y, z in rows)
    a10 = area / 10000.0
    pm = perim / 39.37
    return {'place': label, 'floor_units2': round(area), 'wall_m': round(pm, 1), 'props': len(rows), 'distinct': len({m for m, *_ in rows}),
            'floor': c['floor'], 'wall': c['wall'], 'ceiling': c['ceiling'], 'other': c['other'],
            'props_per_10k': round(len(rows) / a10, 2), 'floor_per_10k': round(c['floor'] / a10, 2), 'wall_per_m': round(c['wall'] / pm, 2),
            'ceiling_per_10k': round(c['ceiling'] / a10, 2), 'decals': None if decals is None else len(decals)}


def main():
    folder = r'C:\studio-data\sz\film\station\r9\doc'
    out, md = None, None
    a = sys.argv[1:]
    if a and not a[0].startswith('--'):
        folder = a.pop(0)
    while a:
        k = a.pop(0)
        if k == '--json':
            out = a.pop(0)
        elif k == '--md':
            md = a.pop(0)
    res = []
    rows, area, perim = stock_hall()
    res.append(row('stock platforms (K1 box)', rows, area, perim))
    for name, (r, ar, pe) in stock_shops().items():
        res.append(row('stock shop ' + name, r, ar, pe))
    for name, (b, r, dec) in doc_places(folder).items():
        ar = (b[2] - b[0]) * (b[3] - b[1])
        pe = 2 * ((b[2] - b[0]) + (b[3] - b[1]))
        res.append(row(('Fare Hall' if name.startswith('fare') else 'Arcade ' + name), r, ar, pe, dec))
    cols = ['place', 'floor_units2', 'wall_m', 'props', 'distinct', 'floor', 'wall', 'ceiling', 'other', 'props_per_10k', 'floor_per_10k', 'wall_per_m', 'ceiling_per_10k', 'decals']
    lines = ['| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols)] + ['| ' + ' | '.join(str(r[c]) for c in cols) + ' |' for r in res]
    print('\n'.join(lines))
    if out:
        json.dump(res, open(out, 'w'), indent=1)
    if md:
        open(md, 'w').write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
