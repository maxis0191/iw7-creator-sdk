r"""conformance: does the composed base (and the document the sections build on it) hold what the bible says each zone holds? (gameplay worker, 2 Dec 2026)

    python conformance.py --base <composed base> [--doc <document folder>] [--bible film/bible_contents.json] [--json <out.json>] [--strict]

`bible_contents.json` is the bible's contents per zone (perks, wall buys with class and price, wheel position, power breaker, Capsule Post hatch, spawner count), the 17 doors with prices and the
7 wheel positions, transcribed once from docs/station-zero/02-WORLD.md. The tool reads:

  <base>/layout.json   interactions (perk machines, wall buys, wheels, the power switch), doors, spawners, zones, markers (hatches), quest (the Third Rail)
  <base>/ents.txt      the three entity blocks every wheel needs (spinner, out_of_order, wheel_fx_spot)
  <base>/cp_iwz.gsc    the wheel's starting zone, the wall-price rows
  <doc>/layers/*.json  the objects the section modules place with Studio's builder (B.door, B.wallbuy, B.wheel, B.perk, B.spawner, B.zone): most doors, wall buys and wheels live here, not in the base

and prints ONE table, zone by zone, each item `ok` / `missing` / `wrong place` / `wrong price`, with the JSON beside it. An item the bible does not list is `extra` (listed after the table).
A zone is found from the item's POSITION (the smallest zone box that holds it; the base's and the document's zones), a bible zone from the document zone (Platform A's one zone is split at x 0).

Statuses: ok = there, in the right zone, with the right price. wrong price = there, in the right zone, another price (a wall buy with no price row sells at the stock price: said so). wrong place = the
item exists but in another zone (or, for a wheel's blocks, is missing from the base). missing = nothing of it anywhere.
"""
import argparse
import glob
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BIBLE = os.path.join(HERE, 'bible_contents.json')
STATUSES = ('ok', 'missing', 'wrong place', 'wrong price', 'extra')


def _vol(b):
    return max(b[3] - b[0], 1) * max(b[4] - b[1], 1) * max(b[5] - b[2], 1)


class World:
    """what a composed base and a document hold, as flat lists with a zone found from each position"""

    def __init__(self, bible, base, doc=None):
        self.bible = bible
        self.base = base
        lay = json.load(open(os.path.join(base, 'layout.json'), encoding='utf-8'))
        self.lay = lay
        self.ents = open(os.path.join(base, 'ents.txt'), encoding='utf-8', newline='').read() if os.path.isfile(os.path.join(base, 'ents.txt')) else ''
        self.gsc = open(os.path.join(base, 'cp_iwz.gsc'), encoding='utf-8', newline='').read() if os.path.isfile(os.path.join(base, 'cp_iwz.gsc')) else ''
        self.objs = []
        if doc:
            for f in sorted(glob.glob(os.path.join(doc, 'layers', '*.json'))):
                try:
                    d = json.load(open(f, encoding='utf-8'))
                except ValueError:
                    continue
                self.objs += [dict(o, _layer=os.path.basename(f)) for o in (d.get('objects') if isinstance(d, dict) else d) or [] if isinstance(o, dict)]
        self.zones = {z: v['box'] for z, v in (lay.get('zones') or {}).items() if v.get('box')}
        for o in self.objs:
            if o.get('kind') == 'zone' and o.get('box'):
                self.zones[o['name']] = o['box']
        self.doc_zone_names = set(self.zones)

    # zones
    def doc_zone(self, p, hint=None):
        best = None
        for n, b in self.zones.items():
            if b[0] <= p[0] <= b[3] and b[1] <= p[1] <= b[4] and b[2] - 8 <= p[2] <= b[5] + 8:
                if best is None or _vol(b) < _vol(self.zones[best]):
                    best = n
        return best or hint

    def bible_zone(self, doc_zone, x=None):
        out = []
        for k, z in self.bible['zones'].items():
            if doc_zone in z['doc_zones'] and (x is None or ((z.get('x_min') is None or x >= z['x_min']) and (z.get('x_max') is None or x <= z['x_max']))):
                out.append(k)
        return out[0] if out else None

    def zone_at(self, p, hint=None):
        dz = self.doc_zone(p, hint)
        return self.bible_zone(dz, p[0]) or ('?' + str(dz)), dz

    # items
    def perks(self):
        out = []
        for r in self.lay.get('interactions') or []:
            if str(r.get('kind', '')).startswith('perk_machine_'):
                z, dz = self.zone_at(r['origin'], r.get('zone'))
                out.append({'kind': r['kind'], 'zone': z, 'at': r['origin'], 'src': 'base'})
        for o in self.objs:
            if o.get('kind') == 'perk':
                z, dz = self.zone_at(o['at'])
                out.append({'kind': 'perk_machine_' + o.get('perk', 'revive'), 'zone': z, 'at': o['at'], 'src': o['_layer']})
        return out

    def price_rows(self):
        rows = []
        for m in re.finditer(r'iwz_price\(\s*\(\s*([-\d.]+),\s*([-\d.]+),\s*([-\d.]+)\s*\),\s*"([^"]+)",\s*(\d+)\s*\)', self.gsc):
            rows.append(([float(m.group(i)) for i in (1, 2, 3)], m.group(4), int(m.group(5))))
        return rows

    def wall_buys(self):
        out = []
        prices = self.price_rows()
        wc = self.bible['weapon_class']
        for r in self.lay.get('interactions') or []:
            if r.get('groupname') == 'wall_buy':
                price = r.get('price')
                if price is None:
                    for o, w, p in prices:
                        if w == r['kind'] and math.dist(o, r['origin']) < 16:
                            price = p
                z, dz = self.zone_at(r['origin'], r.get('zone'))
                out.append({'class': r.get('class') or wc.get(r['kind'], r['kind']), 'price': price, 'zone': z, 'at': r['origin'], 'src': 'base'})
        for o in self.objs:
            if o.get('kind') == 'wallbuy':
                z, dz = self.zone_at(o['at'])
                out.append({'class': o.get('weapon_class'), 'price': o.get('cost'), 'zone': z, 'at': o['at'], 'src': o['_layer']})
        return out

    def wheels(self):
        out = []
        for r in self.lay.get('interactions') or []:
            if r.get('kind') == 'magic_wheel':
                z, dz = self.zone_at(r['origin'], r.get('zone'))
                out.append({'zone': z, 'at': r['origin'], 'scriptable': r.get('scriptable'), 'src': 'base', 'parts': self.wheel_parts(r['origin'], r.get('yaw', 0))})
        for o in self.objs:
            if o.get('kind') == 'wheel':
                z, dz = self.zone_at(o['at'])
                out.append({'zone': z, 'at': o['at'], 'src': o['_layer'], 'parts': None})
        return out

    def wheel_parts(self, at, yaw):
        """which of the three entity blocks of a wheel (the stock init needs them) stand near the wheel: the spinner, the out_of_order model, the fx spot"""
        have = {}
        for m in re.finditer(r'\{[^{}]*\}', self.ents):
            d = dict(re.findall(r'(\d+) "([^"]*)"', m.group(0)))
            name = d.get('638') if d.get('638') in ('spinner', 'out_of_order') else d.get('822') if d.get('822') == 'wheel_fx_spot' else None
            if name and '543' in d:
                o = [float(v) for v in d['543'].split()]
                if abs(o[0] - at[0]) <= 20 and abs(o[1] - at[1]) <= 20 and abs(o[2] - at[2]) <= 80:
                    have[name] = True
        return {k: bool(have.get(k)) for k in ('spinner', 'out_of_order', 'wheel_fx_spot')}

    def first_wheel_zone(self):
        m = re.search(r'set_magic_wheel_starting_location\(\s*"([^"]+)"', self.gsc)
        return (m.group(1) if m else None)

    def doors(self):
        out = []
        for d in self.lay.get('doors') or []:
            zs = d.get('zones') or []
            out.append({'name': d['name'], 'price': d.get('cost'), 'zones': zs, 'x': None, 'src': 'base', 'target': d.get('target')})
        for o in self.objs:
            if o.get('kind') == 'door':
                b = o['box']
                out.append({'name': o['name'], 'price': o.get('cost'), 'zones': o.get('zones') or [], 'x': (b[0] + b[3]) / 2.0, 'src': o['_layer'], 'box': b})
        rows = {r['name']: r for r in self.lay.get('doors') or []}
        for d in out:
            if d['x'] is None:                                       # a base door row: axis 1 = the door plane is y = plane and spans x lo..hi; axis 0 = plane x
                r = rows.get(d['name']) or {}
                d['x'] = (r['lo'] + r['hi']) / 2.0 if r.get('axis') == 1 and 'lo' in r else r.get('plane')
            d['bible'] = sorted(filter(None, (self.bible_zone(z, d['x']) for z in d['zones'])))
        return out

    def power(self):
        out = []
        for r in self.lay.get('interactions') or []:
            if r.get('kind') == 'generator':
                out.append({'zone': self.zone_at(r['origin'], r.get('zone'))[0], 'at': r['origin']})
        for o in self.objs:
            if o.get('kind') == 'power':
                out.append({'zone': self.zone_at(o['at'])[0], 'at': o['at']})
        return out

    def hatches(self):
        out = []
        for m in self.lay.get('markers') or []:
            if m.get('kind') == 'hatch':
                out.append({'id': m.get('id'), 'zone': self.zone_at(m['origin'], m.get('zone'))[0], 'at': m['origin']})
        return out

    def third_rail(self):
        f = (self.lay.get('quest') or {}).get('trap_third_rail_fusebox')
        return {'zone': self.zone_at(f['origin'], f.get('zone'))[0], 'at': f['origin']} if f and f.get('origin') else None

    def spawners(self):
        out = []
        for s in self.lay.get('spawners') or []:
            out.append(self.zone_at(s['origin'], s.get('zone'))[0])
        for o in self.objs:
            if o.get('kind') == 'spawner':
                out.append(self.zone_at(o['at'])[0])
        return out


def _cls(bible, c):
    c = (c or '').lower()
    for k, names in bible['classes'].items():
        if c == k or c in names:
            return k
    return c


def check(bible, base, doc=None):
    """-> {'zones': {zone: {'name', 'n', 'items': [{item, expected, actual, status, detail}]}}, 'global': [..], 'extras': [..], 'summary': {...}}"""
    w = World(bible, base, doc)
    zones = {k: {'name': z['name'], 'n': z['n'], 'items': []} for k, z in bible['zones'].items()}
    glob_items = []
    extras = []

    def add(zone, item, expected, actual, status, detail=''):
        row = {'item': item, 'expected': expected, 'actual': actual, 'status': status, 'detail': detail}
        (zones[zone]['items'] if zone else glob_items).append(row)

    # perks: one machine per perk, in its zone
    perks = w.perks()
    used = set()
    want_kinds = {}
    for zk, z in bible['zones'].items():
        for pk in z.get('perks') or []:
            want_kinds[bible['perk_kinds'][pk]] = (zk, pk)
    for kind, (zk, pk) in want_kinds.items():
        hit = [i for i, p in enumerate(perks) if p['kind'] == kind]
        if not hit:
            add(zk, 'perk ' + pk, 'in %s' % zk, 'none', 'missing', kind + ' has no interactions row')
            continue
        used.update(hit)
        p = perks[hit[0]]
        if p['zone'] == zk:
            add(zk, 'perk ' + pk, 'in %s' % zk, 'in %s %s' % (p['zone'], [round(v) for v in p['at']]), 'ok')
        else:
            add(zk, 'perk ' + pk, 'in %s' % zk, 'in %s %s' % (p['zone'], [round(v) for v in p['at']]), 'wrong place')
    for i, p in enumerate(perks):
        if i not in used:
            extras.append({'item': 'perk ' + p['kind'], 'zone': p['zone'], 'at': [round(v) for v in p['at']], 'src': p['src']})

    # wall buys: (zone, class, price)
    buys = w.wall_buys()
    for b in buys:
        b['class'] = _cls(bible, b['class'])
    taken = set()
    pending = []
    for zk, z in bible['zones'].items():
        for e in z.get('wall_buys') or []:
            c = _cls(bible, e['class'])
            hit = next((i for i, b in enumerate(buys) if i not in taken and b['zone'] == zk and b['class'] == c and b['price'] == e['price']), None)
            if hit is not None:
                taken.add(hit)
                add(zk, 'wall buy %s %d' % (c, e['price']), '%s %d' % (c, e['price']), '%s %s' % (c, buys[hit]['price']), 'ok')
            else:
                pending.append((zk, c, e['price']))
    for zk, c, price in pending:                                                             # right zone, another price?
        hit = next((i for i, b in enumerate(buys) if i not in taken and b['zone'] == zk and b['class'] == c), None)
        if hit is not None:
            taken.add(hit)
            pr = buys[hit]['price']
            add(zk, 'wall buy %s %d' % (c, price), '%s %d' % (c, price), '%s %s' % (c, pr if pr is not None else 'no price row (stock price)'), 'wrong price')
            continue
        pending_left = True
        hit = next((i for i, b in enumerate(buys) if i not in taken and b['class'] == c and b['price'] == price), None)
        if hit is not None:                                                                  # the same buy stands in another zone
            taken.add(hit)
            add(zk, 'wall buy %s %d' % (c, price), '%s %d in %s' % (c, price, zk), 'in %s %s' % (buys[hit]['zone'], [round(v) for v in buys[hit]['at']]), 'wrong place')
        else:
            add(zk, 'wall buy %s %d' % (c, price), '%s %d' % (c, price), 'none', 'missing')
    for i, b in enumerate(buys):
        if i not in taken:
            extras.append({'item': 'wall buy %s %s' % (b['class'], b['price']), 'zone': b['zone'], 'at': [round(v) for v in b['at']], 'src': b['src']})

    # wheels
    wheels = w.wheels()
    wused = set()
    want = [zk for zk, z in bible['zones'].items() if z.get('wheel')]
    for zk in want:
        hit = next((i for i, x in enumerate(wheels) if x['zone'] == zk and i not in wused), None)
        if hit is None:
            add(zk, 'wheel position', 'a position in %s' % zk, 'none', 'missing')
            continue
        wused.add(hit)
        x = wheels[hit]
        gone = [k for k, v in (x['parts'] or {}).items() if not v]
        if gone:
            add(zk, 'wheel position', 'rows + spinner, out_of_order, fx spot', '%s %s: no %s' % (x.get('scriptable') or x['src'], [round(v) for v in x['at']], ', '.join(gone)), 'missing', 'the wheel has no ' + ' / '.join(gone) + ' block in ents.txt')
        else:
            add(zk, 'wheel position', 'a position in %s' % zk, '%s %s' % (x.get('scriptable') or x['src'], [round(v) for v in x['at']]), 'ok')
    for i, x in enumerate(wheels):
        if i not in wused:
            extras.append({'item': 'wheel position', 'zone': x['zone'], 'at': [round(v) for v in x['at']], 'src': x['src']})
    fw = w.first_wheel_zone()
    want_first = bible['first_wheel_zone']
    got = w.bible_zone(fw) if fw else None
    add(None, 'first wheel of the match', want_first, fw or 'none', 'ok' if got == want_first else 'wrong place', '' if got == want_first else 'set_magic_wheel_starting_location names %r' % fw)
    add(None, 'wheel positions in all', str(bible['totals']['wheel_positions']), str(len(wheels)), 'ok' if len(wheels) == bible['totals']['wheel_positions'] else ('missing' if len(wheels) < bible['totals']['wheel_positions'] else 'extra'))

    # doors
    doors = w.doors()
    dused = set()
    for d in bible['doors']:
        pair = sorted(d['zones'])
        hit = next((i for i, x in enumerate(doors) if i not in dused and x['bible'] == pair), None)
        zk = d['zones'][0]
        if hit is None:
            add(None, 'door %s %s' % (d['id'], '/'.join(d['zones'])), str(d['price']), 'none', 'missing', ('assigned to %s' % d['assigned']) if d.get('assigned') else '')
            continue
        dused.add(hit)
        x = doors[hit]
        add(None, 'door %s %s' % (d['id'], '/'.join(d['zones'])), str(d['price']), '%s %s (%s)' % (x['price'], x['name'], x['src']), 'ok' if x['price'] == d['price'] else 'wrong price')
    for i, x in enumerate(doors):
        if i not in dused:
            extras.append({'item': 'door %s' % x['name'], 'zone': '/'.join(x['bible']) or '/'.join(x['zones']), 'at': None, 'src': x['src']})
    pts = sum(x['price'] or 0 for i, x in enumerate(doors) if i in dused)
    add(None, 'door points in all', str(bible['totals']['door_points']), str(pts), 'ok' if pts == bible['totals']['door_points'] else 'wrong price')

    # power breaker, hatches, the Third Rail
    pw = w.power()
    for zk, z in bible['zones'].items():
        if z.get('power_breaker'):
            hit = [p for p in pw if p['zone'] == zk]
            if hit:
                add(zk, 'power breaker', 'in %s' % zk, 'in %s %s' % (zk, [round(v) for v in hit[0]['at']]), 'ok')
            elif pw:
                add(zk, 'power breaker', 'in %s' % zk, 'in %s' % pw[0]['zone'], 'wrong place')
            else:
                add(zk, 'power breaker', 'in %s' % zk, 'none', 'missing')
    hatches = w.hatches()
    hused = set()
    wanth = [zk for zk, z in bible['zones'].items() if z.get('hatch')]
    for zk in wanth:
        hit = next((i for i, h in enumerate(hatches) if h['zone'] == zk), None)
        if hit is not None:
            hused.add(hit)
            add(zk, 'Capsule Post hatch', 'in %s' % zk, '%s %s' % (hatches[hit]['id'], [round(v) for v in hatches[hit]['at']]), 'ok')
    for zk in wanth:
        if not any(h['zone'] == zk and i in hused for i, h in enumerate(hatches)):
            left = [h for i, h in enumerate(hatches) if i not in hused]
            if left:
                h = left.pop(0)
                hused.add(hatches.index(h))
                add(zk, 'Capsule Post hatch', 'in %s' % zk, '%s stands in %s' % (h['id'], h['zone']), 'wrong place')
            else:
                add(zk, 'Capsule Post hatch', 'in %s' % zk, 'none', 'missing')
    for i, h in enumerate(hatches):
        if i not in hused:
            extras.append({'item': 'Capsule Post hatch %s' % h['id'], 'zone': h['zone'], 'at': [round(v) for v in h['at']], 'src': 'base'})
    tr = w.third_rail()
    for zk, z in bible['zones'].items():
        for t in z.get('traps') or []:
            if t == 'third_rail':
                if tr is None:
                    add(zk, 'trap Third Rail', 'in %s' % zk, 'none', 'missing')
                else:
                    add(zk, 'trap Third Rail', 'in %s' % zk, 'fuse box in %s' % tr['zone'], 'ok' if tr['zone'] == zk else 'wrong place')

    # spawners
    sp = w.spawners()
    for zk, z in bible['zones'].items():
        if z.get('spawners') is not None:
            n = sum(1 for s in sp if s == zk)
            add(zk, 'spawners', str(z['spawners']), str(n), 'ok' if n == z['spawners'] else ('missing' if n < z['spawners'] else 'extra'), '' if n == z['spawners'] else '%+d' % (n - z['spawners']))

    summary = {s: 0 for s in STATUSES}
    for z in zones.values():
        for it in z['items']:
            summary[it['status']] += 1
    for it in glob_items:
        summary[it['status']] += 1
    summary['extra'] += len(extras)
    summary['items'] = sum(len(z['items']) for z in zones.values()) + len(glob_items)
    return {'zones': zones, 'global': glob_items, 'extras': extras, 'summary': summary, 'inputs': {'base': base, 'doc': doc, 'doc_objects': len(w.objs), 'not_checked': bible.get('not_checked', [])}}


def render(rep):
    lines = []
    w = max([len(i['item']) for z in rep['zones'].values() for i in z['items']] + [len(i['item']) for i in rep['global']] + [10])
    for zk, z in sorted(rep['zones'].items(), key=lambda kv: kv[1]['n']):
        if not z['items']:
            continue
        lines.append('%2d %s' % (z['n'], z['name']))
        for it in z['items']:
            lines.append('     %-*s  %-12s %-34s %s%s' % (w, it['item'], it['status'].upper() if it['status'] != 'ok' else 'ok', it['expected'][:34], it['actual'][:60], ('  [' + it['detail'] + ']') if it['detail'] else ''))
    lines.append('GLOBAL')
    for it in rep['global']:
        lines.append('     %-*s  %-12s %-34s %s%s' % (w, it['item'], it['status'].upper() if it['status'] != 'ok' else 'ok', it['expected'][:34], it['actual'][:60], ('  [' + it['detail'] + ']') if it['detail'] else ''))
    if rep['extras']:
        lines.append('EXTRA (not in the bible)')
        for e in rep['extras']:
            lines.append('     %-*s  in %s %s (%s)' % (w, e['item'], e['zone'], e['at'] or '', e['src']))
    s = rep['summary']
    lines.append('SUMMARY  %d items: %d ok, %d missing, %d wrong place, %d wrong price; %d extra' % (s['items'], s['ok'], s['missing'], s['wrong place'], s['wrong price'], s['extra']))
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--base', required=True, help='a composed base folder (base_compose.py --out)')
    ap.add_argument('--doc', default=None, help='the document folder (station_doc.py --out): the doors, wall buys and wheels the section modules place')
    ap.add_argument('--bible', default=BIBLE)
    ap.add_argument('--json', default=None)
    ap.add_argument('--strict', action='store_true', help='exit 1 when anything is not ok')
    a = ap.parse_args(argv)
    bible = json.load(open(a.bible, encoding='utf-8'))
    rep = check(bible, a.base, a.doc)
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as f:
            json.dump(rep, f, indent=1)
    print(render(rep))
    s = rep['summary']
    return 1 if a.strict and (s['missing'] or s['wrong place'] or s['wrong price']) else 0


if __name__ == '__main__':
    sys.exit(main())
