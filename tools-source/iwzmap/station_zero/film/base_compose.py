r"""base_compose: ONE station base from the root emitted base and every section's declared edits (T0, 1 Dec 2026).

    python base_compose.py --root <root emitted base> --out <composed base> [--edits <dir>] [--extra <edit file>]... [--post-models <port root>] [--only <section>]

Before T0 the base was a chain of per-section scripts, each starting from the previous output (fare_base -> esc_base -> sz_post_place overlay -> plat_base).
Sections built in parallel fought over that chain. Now each section owns ONE edit file `edits/<section>.json` (or `.py` with a dict `EDITS`):

    {"section": "fare", "ops": [ {"verb": "remove_box", ...}, {"verb": "move", ...}, ... ]}

`edits/ORDER` lists the sections in the fixed order they are applied (one name a line, `#` comments). The composer copies the root, applies every op of
every section in that order on an in-memory model of the base files, writes the files once and `compose_report.json` (per section: what each op removed,
moved, set or added). Pure and re-runnable: the output folder is rebuilt from the root every time.

A row another section already edited is never touched: the composer raises Conflict naming both sections (rows are known by their content, so the check
survives the Capsule Post overlay, which rewrites the files).

The verbs (selectors: `where` = a dict of tests ANDed: a field name = a value, or one of zone, box [x0,y0,z0,x1,y1,z1], box_xy [x0,y0,x1,y1],
near {at:[x|null,y|null,z|null], tol, strict}, has <field>, name_prefix, model_glob [globs], not {..}, any [{..}]):

  remove_box     rows of a table (layout.json list, ents, smodels, gsc_lines, scriptables) that match `where` and no `keep` exception; lights recount light_groups
  set            fields of rows (`table`, `where`, `fields`), or one value by `path` ("quest.trap_third_rail_volume.box[3]", "zones.platform_a.probe[0:3]")
  rezone         rows of a table whose zone is `from_zone` and whose origin lies outside `outside_box` take the zone whose box holds them
  move           rows of one table (`table`, `moves`: [{where, near, to|delta, yaw, zone, expect}]), decided on the untouched rows first (swaps are safe);
                 `target` "ents" / "scriptables" / "views" for the entity blocks, the stock scriptable rows and the lab views of the same machine
  move_machine   one perk machine (or a batch) with every row it has: interaction, lights, model, ents blocks, sign scriptables, lab views (see v_move_machine)
  add_machine    a NEW perk machine (interaction row, hint light, body model or stock sign row, ents blocks)
  add_wheel      a mystery wheel position (interaction, sign row, hint light, spinner / out_of_order / fx spot blocks); `existing` completes a wheel that lost its blocks
  set_ents       keys of entity blocks (a door's price is its interaction name)
  move_starts    the four player starts (layout + ents) and optionally the initial zone of the level script
  add_ents       entity blocks appended to ents.txt
  gsc_insert     lines inserted after a line of a script (`anchor`), or `gsc_replace` one text by another
  add_module     a module of the SDK (modules/<name>.gsc, opt-in): listed in layout.json, written with the markers, started by the level script after `after`
  set_lighting_room   the colour of the lighting.txt room row of one box
  post_overlay   the Capsule Post (sz_post_place.overlay) with its models port root
  swap_train     the base cars become the silver model and their navigation is laid (plat_train.base_rows, base_nav)
  remove_room    a whole base room: every row, entity, light, door, spawner, volume and table line of the zone, and a geometry cut (render, collision, nav, props)
                 recorded in cuts.json for station_doc.py (Studio's replace layer does the cut)
"""
import argparse
import copy
import fnmatch
import hashlib
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.abspath(os.path.join(HERE, '..', '..'))                  # tools-source/iwzmap
for _p in (HERE, SDK):
    if _p not in sys.path:
        sys.path.insert(0, _p)
if os.environ.get('STUDIO_ROOT', r'C:/studio') not in sys.path:
    sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:/studio'))

EDITS_DIR = os.path.join(HERE, 'edits')
DEFAULT_POST_MODELS = r'C:/studio-data/sz/film/post/int3/models/port'
BLK = re.compile(r'[{][^{}]*[}](?:\r?\n)?')
ENT_KEYS = {'classname': '157', 'targetname': '822', 'model': '497', 'origin': '543', 'angles': '65', 'name': '638', 'linkname': '636', 'target': '820'}
RESERVED = ('box', 'box_xy', 'near', 'has', 'name_prefix', 'not', 'any', 'model_glob')


class Conflict(Exception):
    pass


class EditError(Exception):
    pass


# ----------------------------------------------------------------------------------------------------------------------- selectors
def _inbox(o, b):
    return b[0] <= o[0] <= b[3] and b[1] <= o[1] <= b[4] and b[2] <= o[2] <= b[5]


def match(row, w):
    """does `row` (a dict) pass every test of `w`"""
    for k, v in (w or {}).items():
        if k == 'box':
            o = row.get('origin')
            ok = o is not None and _inbox(o, v)
        elif k == 'box_xy':
            o = row.get('origin')
            ok = o is not None and v[0] <= o[0] <= v[2] and v[1] <= o[1] <= v[3]
        elif k == 'near':
            o = row.get('origin')
            tol = float(v.get('tol', 1.0))
            ok = o is not None and all(a is None or ((abs(float(o[i]) - float(a)) < tol) if v.get('strict') else (abs(float(o[i]) - float(a)) <= tol)) for i, a in enumerate(v['at']))
        elif k == 'has':
            ok = bool(row.get(v))
        elif k == 'name_prefix':
            ok = str(row.get('name', '')).startswith(v)
        elif k == 'model_glob':
            ok = any(fnmatch.fnmatchcase(str(row.get('model', '')), g) for g in v)
        elif k == 'not':
            ok = not match(row, v)
        elif k == 'any':
            ok = any(match(row, s) for s in v)
        else:
            ok = row.get(k) == v
        if not ok:
            return False
    return True


def selected(row, where, keep):
    return match(row, where) and not any(match(row, k) for k in (keep or []))


def ent_fields(block):
    """the readable fields of an ents.txt block: classname, targetname, model, origin [x, y, z] (None when unreadable), angles, name, linkname, target + the raw numeric keys"""
    d = dict(re.findall(r'(\d+) "([^"]*)"', block))
    row = {n: d.get(k) for n, k in ENT_KEYS.items()}
    row.update(d)
    try:
        row['origin'] = [float(v) for v in d['543'].split()]
        if len(row['origin']) != 3:
            row['origin'] = None
    except (KeyError, ValueError):
        row['origin'] = None
    return row


def _canon(row):
    return json.dumps(row, sort_keys=True, separators=(',', ':'))


def _fmt3(o):
    return '%g %g %g' % tuple(o)


# ----------------------------------------------------------------------------------------------------------------------- the base
class Base:
    """a base emit folder in memory: files are read when a verb asks, written once by flush(); every row a verb edits is registered under its section"""

    def __init__(self, root, out):
        if os.path.isdir(out):
            shutil.rmtree(out)
        shutil.copytree(root, out)
        self.dir = out
        self.section = None
        self.touched = {}                  # (kind, content) -> section
        self.moved = {}                    # (kind, content after the move) -> section that moved it: a removal never takes these rows
        self.audio_watch = []              # (path in the audio spec, zone, section): lists a remove_room pruned; none may be left empty when the section ends
        self.rep = {}
        self._text = {}
        self._json = {}
        self._dirty = set()
        self.cuts = []

    # files
    def path(self, name):
        return os.path.join(self.dir, name)

    def text(self, name):
        if name not in self._text:
            with open(self.path(name), encoding='utf-8', newline='') as f:
                self._text[name] = f.read()
        return self._text[name]

    def put_text(self, name, s):
        self._text[name] = s
        self._dirty.add(name)

    def has(self, name):
        return name in self._text or os.path.isfile(self.path(name))

    def json(self, name):
        """a json file, parsed once; the caller mutates it, it is written back by flush()"""
        if name not in self._json:
            self._json[name] = json.loads(self.text(name))
        self._dirty.add(name)
        return self._json[name]

    @property
    def layout(self):
        return self.json('layout.json')

    def flush(self):
        for name in sorted(self._dirty):
            if name in self._json:
                with open(self.path(name), 'w', encoding='utf-8', newline='') as f:
                    if name in ('layout.json', 'build.json'):
                        json.dump(self._json[name], f, separators=(',', ':'))
                    else:
                        json.dump(self._json[name], f)
            else:
                with open(self.path(name), 'w', encoding='utf-8', newline='') as f:
                    f.write(self._text[name])
        self._dirty.clear()

    def reload(self):
        self._text.clear()
        self._json.clear()
        self._dirty.clear()

    # report
    def note(self, verb, **kw):
        self.rep.setdefault(self.section, []).append(dict(verb=verb, **kw))

    # the conflict check: a row is known by its content
    def claim(self, kind, content, what=''):
        key = (kind, content if isinstance(content, str) else _canon(content))
        other = self.touched.get(key)
        if other is not None and other != self.section:
            raise Conflict('sections %s and %s both edit the %s row %s' % (other, self.section, kind, key[1][:160] + (' ' + what if what else '')))
        self.touched[key] = self.section

    def mark(self, kind, content):
        key = (kind, content if isinstance(content, str) else _canon(content))
        self.touched[key] = self.section
        self.moved[key] = self.section

    def kept(self, kind, content, report=None):
        """the section that moved this row (it stays when a removal selects it), else None; the keeper is listed in `report` as 'kept: moved here by <section>'"""
        key = (kind, content if isinstance(content, str) else _canon(content))
        sec = self.moved.get(key)
        if sec is not None and report is not None:
            report.append('kept: moved here by %s: %s' % (sec, key[1][:100]))
        return sec

    def check_claimed(self, kind, content):
        key = (kind, content if isinstance(content, str) else _canon(content))
        other = self.touched.get(key)
        if other is not None and other != self.section:
            raise Conflict('sections %s and %s both edit the %s row %s' % (other, self.section, kind, key[1][:160]))

    def table(self, name):
        lay = self.layout
        return lay.get(name) if name in lay else []


def recount_groups(lay):
    g = {'emergency': 0, 'power': 0, 'flicker': 0}
    for x in lay['lights']:
        g[x.get('group', 'power')] = g.get(x.get('group', 'power'), 0) + 1
    lay['light_groups'] = g
    return g


def _explain(b, table, where):
    """why a move found nothing: rows of the table that pass `where` but belong to another section already"""
    out = []
    for r in b.table(table):
        if isinstance(r, dict) and match(r, where):
            o = b.touched.get((table, _canon(r)))
            if o and o != b.section:
                out.append('%s already edited it (section %s)' % (_canon(r)[:120], o))
    return '; '.join(out)


# ----------------------------------------------------------------------------------------------------------------------- verbs
def v_remove_box(b, op):
    t = op.get('table') or op.get('kind')
    where, keep = op.get('where') or {}, op.get('keep') or []
    gone = 0
    kept = []                                        # rows a move put here: never removed
    if t == 'ents':
        def blk(mo):
            nonlocal gone
            s = mo.group(0)
            if selected(ent_fields(s), where, keep):
                if b.kept('ents', s.strip(), kept):
                    return s
                b.claim('ents', s.strip())
                gone += 1
                return ''
            return s
        b.put_text('ents.txt', BLK.sub(blk, b.text('ents.txt')))
    elif t in ('smodels', 'scriptables'):
        name = t + '.txt'
        nl = '\r\n' if '\r\n' in b.text(name) else '\n'
        rows = b.text(name).split(nl)
        out = []
        for ln in rows:
            w = ln.split()
            r = {'model': w[0] if w else ''}
            if len(w) >= 4:
                try:
                    r['origin'] = [float(v) for v in w[1:4]] if t == 'smodels' else [float(v) for v in w[2:5]]
                except ValueError:
                    pass
            if w and selected(r, where, keep):
                if b.kept(t, ln, kept):
                    out.append(ln)
                    continue
                b.claim(t, ln)
                gone += 1
            else:
                out.append(ln)
        b.put_text(name, nl.join(out))
    elif t == 'gsc_lines':
        f = op.get('file', 'cp_iwz.gsc')
        needles = op['contains'] if isinstance(op['contains'], list) else [op['contains']]
        lines = b.text(f).split('\n')
        keepl = []
        for ln in lines:
            if any(n in ln for n in needles):
                b.claim('gsc', ln.strip())
                gone += 1
            else:
                keepl.append(ln)
        b.put_text(f, '\n'.join(keepl))
    else:
        lay = b.layout
        rows = lay.get(t)
        if rows is None:
            if op.get('optional'):
                b.note('remove_box', table=t, removed=0)
                return
            raise EditError('remove_box: layout.json has no table %r' % t)
        stay = []
        for r in rows:
            if isinstance(r, dict) and selected(r, where, keep):
                if b.kept(t, r, kept):
                    stay.append(r)
                    continue
                b.claim(t, r)
                gone += 1
            else:
                stay.append(r)
        lay[t] = stay
        if t == 'lights':
            recount_groups(lay)
    if 'expect' in op and gone != op['expect']:
        raise EditError('remove_box %s: expected %d rows, found %d (%s)' % (t, op['expect'], gone, op.get('note', '')))
    b.note('remove_box', table=t, removed=gone, **({'kept': kept} if kept else {}))


def _walk(obj, path):
    """-> (container, key) of a path like quest.trap.box[3] or zones.platform_a.probe[0:3]"""
    parts = re.findall(r'[^.\[\]]+|\[[^\]]*\]', path)
    cur = obj
    for p in parts[:-1]:
        cur = cur[int(p[1:-1])] if p.startswith('[') else cur[p]
    last = parts[-1]
    if last.startswith('['):
        k = last[1:-1]
        return cur, (slice(*[int(v) if v else None for v in k.split(':')]) if ':' in k else int(k))
    return cur, last


def v_set(b, op):
    lay = b.layout
    if 'path' in op:
        try:
            cont, key = _walk(lay, op['path'])
            cur = cont[key]
        except (KeyError, IndexError, TypeError):
            if op.get('optional'):
                b.note('set', path=op['path'], set=0)
                return
            raise EditError('set: no path %s in layout.json' % op['path'])
        if op.get('optional') and not cur:
            b.note('set', path=op['path'], set=0)
            return
        b.claim('path', op['path'])
        if 'delta' in op:
            cont[key] = [v if d == 0 else v + d for v, d in zip(cur, op['delta'])]
        else:
            cont[key] = op['value']
        b.note('set', path=op['path'], set=1)
        return
    t = op['table']
    n = 0
    for r in lay.get(t) or []:
        if isinstance(r, dict) and match(r, op.get('where')):
            b.claim(t, r)
            r.update(copy.deepcopy(op['fields']))
            b.mark(t, r)
            n += 1
    if 'expect' in op and n != op['expect']:
        raise EditError('set %s: expected %d rows, found %d' % (t, op['expect'], n))
    b.note('set', table=t, rows=n)


def v_rezone(b, op):
    lay = b.layout
    n = 0
    for r in lay.get(op['table']) or []:
        if r.get('zone') == op['from_zone'] and not _inbox(r['origin'], op['outside_box']):
            for zn, zv in (lay.get('zones') or {}).items():
                bx = zv.get('box')
                if zn != op['from_zone'] and bx and _inbox(r['origin'], bx):
                    r['zone'] = zn                  # a label, not an edit: the row is not claimed (a later section may remove or move it)
                    n += 1
                    break
    b.note('rezone', table=op['table'], rows=n)


def _target(o, m):
    """the new origin of a move: `to` (nulls keep the old axis) or `delta`"""
    if 'to' in m:
        return [o[i] if m['to'][i] is None else m['to'][i] for i in range(3)]
    d = m['delta']
    return [o[i] if d[i] == 0 else o[i] + d[i] for i in range(3)]


def v_move(b, op):
    tgt = op.get('target', 'layout')
    if tgt == 'layout':
        return _move_rows(b, op)
    if tgt == 'ents':
        return _move_ents(b, op)
    if tgt == 'scriptables':
        return _move_scriptables(b, op)
    if tgt == 'views':
        return _move_views(b, op)
    raise EditError('move: unknown target %r' % tgt)


def _move_rows(b, op):
    t = op['table']
    rows = b.layout.get(t) or []
    plan = []
    for m in op['moves']:
        w = dict(m.get('where') or {})
        if 'near' in m:
            w['near'] = m['near']
        hit = [r for r in rows if isinstance(r, dict) and match(r, w)]
        exp = m.get('expect', 1)
        if len(hit) != exp:
            why = _explain(b, t, m.get('where') or {})
            raise EditError('move %s %s: expected %d rows, found %d%s' % (t, json.dumps(m.get('where')), exp, len(hit), (' (' + why + ')') if why else ''))
        plan.append((m, hit))
    seen = {}
    for m, hit in plan:                                                  # a row two moves would take is a mistake of the edit file
        for r in hit:
            if id(r) in seen:
                raise EditError('move %s: two moves match the same row %s' % (t, _canon(r)[:120]))
            seen[id(r)] = m
    n = 0
    for m, hit in plan:
        for r in hit:
            b.claim(t, r)
            r['origin'] = _target(r['origin'], m)
            if 'yaw' in m:
                r['yaw'] = m['yaw']
            if m.get('zone'):
                r['zone'] = m['zone']
            b.mark(t, r)
            n += 1
    b.note('move', table=t, rows=n)


def _move_ents(b, op):
    n = [0]
    pend = []
    text = b.text('ents.txt')

    def blk(mo):
        s = mo.group(0)
        f = ent_fields(s)
        for m in op['moves']:
            w = dict(m.get('where') or {})
            if 'near' in m:
                w['near'] = m['near']
            if f['origin'] is not None and match(f, w):
                b.claim('ents', s.strip())
                new = _target(f['origin'], m)
                s2 = s.replace('543 "%s"' % f['543'], '543 "%s"' % _fmt3(new))
                if 'yaw' in m:
                    s2 = re.sub(r'65 "[^"]*"', '65 "0 %g 0"' % m['yaw'], s2)
                b.mark('ents', s2.strip())
                n[0] += 1
                pend.append(m)
                return s2
        return s
    b.put_text('ents.txt', BLK.sub(blk, text))
    for m in op['moves']:
        exp = m.get('expect')
        if exp is not None and sum(1 for p in pend if p is m) != exp:
            raise EditError('move ents %s: expected %d blocks, found %d' % (json.dumps(m.get('where')), exp, sum(1 for p in pend if p is m)))
    b.note('move', target='ents', blocks=n[0])


def _move_scriptables(b, op):
    rows = b.text('scriptables.txt').split('\n')
    n = 0
    for i, ln in enumerate(rows):
        w = ln.split()
        if len(w) != 6:
            continue
        for m in op['moves']:
            if w[0] == m['name'] and all(abs(float(w[2 + k]) - float(m['near'][k])) <= 1.0 for k in range(3)):
                b.claim('scriptables', ln)
                rows[i] = '%s %s %g %g %g %g' % (w[0], w[1], m['to'][0], m['to'][1], m['to'][2], m['yaw'])
                b.mark('scriptables', rows[i])
                n += 1
    b.put_text('scriptables.txt', '\n'.join(rows))
    b.note('move', target='scriptables', rows=n)


def _move_views(b, op):
    v = b.layout.get('views') or {}
    pend = []
    for key in ('interact', 'fp'):                                       # decided on the untouched rows first (two machines swap places)
        for row in v.get(key) or []:
            for m in op['moves']:
                if len(row) >= 5 and [float(c) for c in row[:5]] == [float(c) for c in m['from']]:
                    pend.append((row, m['to']))
    for row, new in pend:
        b.claim('view', row[:5])
        row[:5] = new
        b.mark('view', row[:5])
    b.note('move', target='views', rows=len(pend))


def _near3(o, a, tol=1.0):
    return o is not None and all(abs(float(o[i]) - float(a[i])) <= tol for i in range(3))


def _num(v):
    v = round(float(v), 6)
    return int(v) if v == int(v) else v


def v_move_machine(b, op):
    """one perk machine (or a batch `machines`: [{kind, from, to, yaw, zone?, parameters?, view_radius?}], decided on the untouched rows so machines may swap places) to a new place with
    EVERY row it has: the interactions row (exactly 1, found by kind + near `from`), the lights whose cue is the kind near from (x, y), the models whose model is iwz_<kind> or whose
    targetname is iwz_perk_body near from (0 or 1), the ents blocks named <kind> near from, every stock scriptables row within 1 unit of from (the sign), and the lab views within
    view_radius (200) of from that look at the machine (bearing within 30 degrees), turned with the machine by (yaw - its old yaw) round it. `parameters: ""` drops requires_power
    (the layout row's `parameters` and the ents block's key 61049)"""
    ms = op['machines'] if 'machines' in op else [op]
    lay = b.layout
    ents_text = b.text('ents.txt')
    scr_rows = b.text('scriptables.txt').split('\n')
    plan = []
    for m in ms:
        kind, fr = m['kind'], m['from']
        irows = [r for r in lay.get('interactions') or [] if r.get('kind') == kind and _near3(r.get('origin'), fr)]
        if len(irows) != 1:
            why = _explain(b, 'interactions', {'kind': kind})
            raise EditError('move_machine %s at %s: expected exactly 1 interactions row, found %d%s' % (kind, fr, len(irows), (' (' + why + ')') if why else ''))
        old_yaw = float(irows[0].get('yaw', 0))
        lights = [r for r in lay.get('lights') or [] if r.get('cue') == kind and r.get('origin') and abs(r['origin'][0] - fr[0]) <= 1 and abs(r['origin'][1] - fr[1]) <= 1]
        models = [r for r in lay.get('models') or [] if (r.get('model') == 'iwz_' + kind or r.get('targetname') == 'iwz_perk_body') and _near3(r.get('origin'), fr)]
        if len(models) > 1:
            raise EditError('move_machine %s: %d model rows near %s' % (kind, len(models), fr))
        sidx = []
        for i, ln in enumerate(scr_rows):
            w = ln.split()
            if len(w) == 6:
                try:
                    if _near3([float(w[2]), float(w[3]), float(w[4])], fr):
                        sidx.append(i)
                except ValueError:
                    pass
        rad = float(m.get('view_radius', 200))
        vrows = []
        for key in ('interact', 'fp'):
            for row in (lay.get('views') or {}).get(key) or []:
                if len(row) >= 5:
                    dx, dy = float(row[0]) - fr[0], float(row[1]) - fr[1]
                    if (dx * dx + dy * dy) ** 0.5 <= rad and abs(float(row[2]) - fr[2]) <= 100:
                        want = math.degrees(math.atan2(-dy, -dx))
                        if abs((float(row[3]) - want + 180) % 360 - 180) <= 30:
                            vrows.append(row)
        plan.append((m, irows[0], old_yaw, lights, models, sidx, vrows))
    seen = {}
    for m, _, _, _, _, _, vrows in plan:
        for row in vrows:
            if id(row) in seen and seen[id(row)] is not m:
                raise EditError('move_machine: one lab view looks at two machines: %s' % row[:5])
            seen[id(row)] = m
    ent_hits = {id(m): 0 for m in ms}

    def blk(mo):
        s = mo.group(0)
        f = ent_fields(s)
        for m in ms:
            if f['origin'] is not None and f.get('name') == m['kind'] and _near3(f['origin'], m['from']):
                b.claim('ents', s.strip())
                s2 = s.replace('543 "%s"' % f['543'], '543 "%s"' % _fmt3(m['to']))
                s2 = re.sub(r'65 "[^"]*"', '65 "0 %g 0"' % m['yaw'], s2)
                if m.get('parameters') == '' and f.get('classname') == 'script_struct':
                    s2 = re.sub(r'61049 "[^"]*"(?:\r?\n)?', '', s2)
                b.mark('ents', s2.strip())
                ent_hits[id(m)] += 1
                return s2
        return s
    b.put_text('ents.txt', BLK.sub(blk, ents_text))
    new_rows = list(scr_rows)
    for m, irow, old_yaw, lights, models, sidx, vrows in plan:
        fr, to, yaw = m['from'], m['to'], m['yaw']
        dyaw = (float(yaw) - old_yaw) % 360
        th = math.radians(dyaw)
        b.claim('interactions', irow)
        irow['origin'] = list(to)
        irow['yaw'] = yaw
        if m.get('zone'):
            irow['zone'] = m['zone']
        if m.get('parameters') == '':
            irow.pop('parameters', None)
        b.mark('interactions', irow)
        for r in lights:
            b.claim('lights', r)
            dz = to[2] - fr[2]
            r['origin'] = [to[0], to[1], r['origin'][2] if dz == 0 else r['origin'][2] + dz]
            if m.get('zone'):
                r['zone'] = m['zone']
            b.mark('lights', r)
        for r in models:
            b.claim('models', r)
            r['origin'] = list(to)
            r['yaw'] = yaw
            b.mark('models', r)
        for i in sidx:
            w = scr_rows[i].split()
            b.claim('scriptables', scr_rows[i])
            new_rows[i] = '%s %s %g %g %g %g' % (w[0], w[1], to[0], to[1], to[2], yaw)
            b.mark('scriptables', new_rows[i])
        for row in vrows:
            b.claim('view', row[:5])
            ox, oy = float(row[0]) - fr[0], float(row[1]) - fr[1]
            row[0] = _num(to[0] + ox * math.cos(th) - oy * math.sin(th))
            row[1] = _num(to[1] + ox * math.sin(th) + oy * math.cos(th))
            if to[2] != fr[2]:
                row[2] = _num(float(row[2]) + to[2] - fr[2])
            row[3] = float(round((float(row[3]) + dyaw) % 360, 6)) if dyaw else _num(row[3])      # a view that only slides takes the bare number (what the old hand-written moves wrote)
            b.mark('view', row[:5])
        b.note('move_machine', kind=m['kind'], interactions=1, lights=len(lights), models=len(models), ents=ent_hits[id(m)], scriptables=len(sidx), views=len(vrows))
    b.put_text('scriptables.txt', '\n'.join(new_rows))


def _append_blocks(b, blocks):
    """entity blocks (lists of 'key "value"' lines) appended to ents.txt, each registered as touched by the section"""
    etxt = b.text('ents.txt')
    nl = '\r\n' if '\r' in etxt else '\n'
    if not etxt.endswith(nl):
        etxt += nl
    add = ''
    for lines in blocks:
        blk = nl.join(['{'] + list(lines) + ['}']) + nl
        b.mark('ents', blk.strip())
        add += blk
    b.put_text('ents.txt', etxt + add)


def _hint_light(zone, o, cue, dz=40):
    return {'zone': zone or '', 'origin': [o[0], o[1], o[2] + dz], 'type': 'omni', 'color': [1.0, 0.55, 0.2], 'radius': 72, 'intensity': 0.25, 'fixture': 'hint_glow', 'group': 'emergency', 'cue': cue}


def _add_scriptable_row(b, rowtxt):
    sc = b.text('scriptables.txt')
    nl = '\r\n' if '\r\n' in sc else '\n'
    b.mark('scriptables', rowtxt)
    b.put_text('scriptables.txt', sc + ('' if not sc or sc.endswith(nl) else nl) + rowtxt + nl)


def _placed_scriptables(b):
    return {ln.split()[0] for ln in b.text('scriptables.txt').split('\n') if ln.split()}


def v_add_machine(b, op):
    """a NEW perk machine: `kind` (the interaction name, e.g. perk_machine_flash = Quickies), `at` [x, y, z] (floor), `yaw`, `zone`, `parameters` ("requires_power" by default, "" = powered at start),
    optional `scriptable` (the stock sign scriptable the machine is, relocated to the place by a scriptables.txt row: perk_machine_quickies_sign for Quickies) and optional `body` (the model of a
    machine that has no stock scriptable: a models row + a script_model block named iwz_perk_body, as the new perks have). Writes the same four parts `move_machine` moves: the interactions
    row (+ its script_struct block), the hint light, the body (a models row + block, or the sign's scriptables.txt row) and the ents blocks. Refuses a machine that exists (same kind, or the
    same scriptable)."""
    kind, at, yaw = op['kind'], list(op['at']), op.get('yaw', 0)
    zone = op.get('zone')
    lay = b.layout
    if any(r.get('kind') == kind for r in lay.get('interactions') or []):
        raise EditError('add_machine %s: the base has this machine already (use move_machine)' % kind)
    if op.get('scriptable') and op['scriptable'] in _placed_scriptables(b):
        raise EditError('add_machine %s: the scriptable %s is placed already' % (kind, op['scriptable']))
    params = op.get('parameters', 'requires_power')
    row = {'kind': kind, 'origin': at, 'yaw': yaw}
    if params:
        row['parameters'] = params
    for k in ('zone', 'perk_new', 'scriptable', 'body'):
        if op.get(k):
            row[k] = op[k]
    lay.setdefault('interactions', []).append(row)
    b.mark('interactions', row)
    light = _hint_light(zone, at, kind)
    lay['lights'].append(light)
    recount_groups(lay)
    b.mark('lights', light)
    blocks = [['157 "script_struct"', '822 "interaction"', '638 "%s"' % kind, '543 "%s"' % _fmt3(at), '65 "0 %g 0"' % yaw] + (['61049 "%s"' % params] if params else [])]
    nmodels = 0
    if op.get('body'):
        mrow = {'zone': None, 'model': op['body'], 'origin': at, 'yaw': yaw, 'targetname': 'iwz_perk_body'}
        lay.setdefault('models', []).append(mrow)
        b.mark('models', mrow)
        blocks.append(['157 "script_model"', '822 "iwz_perk_body"', '638 "%s"' % kind, '497 "%s"' % op['body'], '543 "%s"' % _fmt3(at), '65 "0 %g 0"' % yaw])
        nmodels = 1
    nsc = 0
    if op.get('scriptable'):
        _add_scriptable_row(b, '%s 0 %g %g %g %g' % (op['scriptable'], at[0], at[1], at[2], yaw))
        nsc = 1
    _append_blocks(b, blocks)
    b.note('add_machine', kind=kind, interactions=1, lights=1, models=nmodels, ents=len(blocks), scriptables=nsc)


# scenegen.Emitter.WHEEL_SCRIPTABLES, in the order Studio hands them out
WHEEL_SCRIPTABLES = ['pf141_auto1', 'pf161_auto1', 'pf162_auto1', 'pf142_auto1', 'pf154_auto1', 'pf158_auto1', 'pf160_auto1', 'pf135_auto1', 'pf165_auto1']


def v_add_wheel(b, op):
    """a mystery wheel position: `at` [x, y, z] (floor), `yaw`, `zone`, and `scriptable` (default: the first of the nine stock wheel scriptables the base does not place; Studio's own wheels
    take the ones after the highest used). Writes what scenegen writes for a wheel: the magic_wheel interactions row, its scriptables.txt row, the hint light, the spinner struct, the
    out_of_order model and the wheel_fx_spot struct. `existing: true` is for a wheel whose interaction and scriptable rows are in the base already (a wheel moved out of a removed room
    lost its three entity blocks with the room): only the missing blocks and the hint light are added."""
    at, yaw, zone = list(op['at']), float(op.get('yaw', 0)), op.get('zone')
    lay = b.layout
    placed = _placed_scriptables(b)
    if op.get('existing'):
        rows = [r for r in lay.get('interactions') or [] if r.get('kind') == 'magic_wheel' and _near3(r.get('origin'), at)]
        if len(rows) != 1:
            raise EditError('add_wheel existing: expected exactly 1 magic_wheel row near %s, found %d' % (at, len(rows)))
        name = rows[0].get('scriptable')
        yaw = float(rows[0].get('yaw', yaw))
        zone = zone or rows[0].get('zone')
    else:
        name = op.get('scriptable') or next((n for n in WHEEL_SCRIPTABLES if n not in placed), None)
        if name is None or name in placed:
            raise EditError('add_wheel: no free stock wheel scriptable (%s)' % (name or 'all nine are placed'))
        row = {'kind': 'magic_wheel', 'scriptable': name, 'origin': at, 'yaw': yaw, 'zone': zone}
        lay.setdefault('interactions', []).append(row)
        b.mark('interactions', row)
        _add_scriptable_row(b, '%s 0 %g %g %g %g' % (name, at[0], at[1], at[2], yaw))
    nlight = 0
    if not any(r.get('cue') == 'magic_wheel' and r.get('origin') and abs(r['origin'][0] - at[0]) <= 1 and abs(r['origin'][1] - at[1]) <= 1 for r in lay['lights']):
        light = _hint_light(zone, at, 'magic_wheel')
        lay['lights'].append(light)
        recount_groups(lay)
        b.mark('lights', light)
        nlight = 1
    fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    rx, ry = math.cos(math.radians(yaw - 90)), math.sin(math.radians(yaw - 90))
    spin = (at[0] + 8 * fx, at[1] + 8 * fy, at[2] + 55.6)
    ooo = (at[0], at[1], at[2] + 37)
    fxs = (at[0] + 8 * fx + 14 * rx, at[1] + 8 * fy + 14 * ry, at[2] + 55.2)
    want = [('spinner', ['157 "script_struct"', '638 "spinner"', '497 "zmb_magic_wheel_spinner"', '543 "%s"' % _fmt3(spin), '65 "0 %g 0"' % yaw]),
            ('out_of_order', ['157 "script_model"', '638 "out_of_order"', '497 "tag_origin"', '543 "%s"' % _fmt3(ooo)]),
            ('wheel_fx_spot', ['157 "script_struct"', '822 "wheel_fx_spot"', '543 "%s"' % _fmt3(fxs), '65 "0 %g 0"' % yaw])]
    have = [ent_fields(m.group(0)) for m in BLK.finditer(b.text('ents.txt'))]
    blocks = []
    for what, lines in want:
        o = [float(v) for v in re.search(r'543 "([^"]*)"', '\n'.join(lines)).group(1).split()]
        if not any(f['origin'] is not None and (f.get('name') == what or f.get('targetname') == what) and _near3(f['origin'], o, 0.5) for f in have):
            blocks.append(lines)
    _append_blocks(b, blocks)
    b.note('add_wheel', scriptable=name, rows=0 if op.get('existing') else 1, lights=nlight, ents=len(blocks))


def v_set_ents(b, op):
    """keys of the entity blocks that pass `where` (the ents selectors: classname, targetname, name, model, origin, near, ...): `set` {"638": "debris_1000"} (numeric key -> new value; the key
    must exist in the block). `expect` = the number of blocks. A door's price is its interaction name (debris_<price>): the two hint structs and the door_buy trigger carry it."""
    n = [0]

    def blk(mo):
        s = mo.group(0)
        if not match(ent_fields(s), op.get('where')):
            return s
        b.claim('ents', s.strip())
        s2 = s
        for k, v in op['set'].items():
            rx = re.compile(r'(?m)^%s "[^"]*"' % re.escape(k))
            if not rx.search(s2):
                raise EditError('set_ents: the block has no key %s: %s' % (k, s.strip()[:120]))
            s2 = rx.sub(lambda _m: '%s "%s"' % (k, v), s2, count=1)
        b.mark('ents', s2.strip())
        n[0] += 1
        return s2
    b.put_text('ents.txt', BLK.sub(blk, b.text('ents.txt')))
    if 'expect' in op and n[0] != op['expect']:
        raise EditError('set_ents %s: expected %d blocks, found %d' % (json.dumps(op.get('where')), op['expect'], n[0]))
    b.note('set_ents', blocks=n[0])


def v_move_starts(b, op):
    """the player starts: the layout.json `starts` rows and the default_player_start ents blocks go from `from` [[x,y,z]..] to `to` (same count), facing `yaw`;
    `initial_zone` rewrites the level script's initial active volumes (//@INITIAL@ row) to that zone"""
    fr, to = op['from'], op['to']
    if len(fr) != len(to):
        raise EditError('move_starts: from and to differ in count')
    st = b.layout.get('starts') or []
    idx = []
    for f in fr:
        h = [i for i, r in enumerate(st) if _near3(r, f)]
        if len(h) != 1:
            raise EditError('move_starts: layout starts has %d rows at %s' % (len(h), f))
        idx.append(h[0])
    for i in idx:
        b.claim('starts', st[i])
    for i, t in zip(idx, to):
        st[i] = list(t)
        b.mark('starts', st[i])
    hits = [0]

    def blk(mo):
        s = mo.group(0)
        f = ent_fields(s)
        if f.get('targetname') == 'default_player_start' and f['origin'] is not None:
            for a, t in zip(fr, to):
                if _near3(f['origin'], a):
                    b.claim('ents', s.strip())
                    s2 = s.replace('543 "%s"' % f['543'], '543 "%s"' % _fmt3(t))
                    s2 = re.sub(r'65 "[^"]*"', '65 "0 %g 0"' % op['yaw'], s2)
                    b.mark('ents', s2.strip())
                    hits[0] += 1
                    return s2
        return s
    b.put_text('ents.txt', BLK.sub(blk, b.text('ents.txt')))
    if hits[0] != len(fr):
        raise EditError('move_starts: %d default_player_start blocks found for %d starts' % (hits[0], len(fr)))
    if op.get('initial_zone'):
        g = b.text('cp_iwz.gsc')
        pat = re.compile(r'^(\s*)level\.initial_active_volumes = \[ (.*) \];', re.M)
        mo = pat.search(g)
        if not mo:
            raise EditError('move_starts: no initial_active_volumes row in cp_iwz.gsc')
        b.claim('gsc', mo.group(0).strip())
        b.put_text('cp_iwz.gsc', pat.sub(lambda m2: m2.group(1) + 'level.initial_active_volumes = [ "%s" ];' % op['initial_zone'], g, count=1))
    b.note('move_starts', starts=len(fr), ents=hits[0], initial_zone=op.get('initial_zone'))


def v_add_ents(b, op):
    etxt = b.text('ents.txt')
    nl = '\r\n' if '\r' in etxt else '\n'
    blocks = ''
    for e in op['blocks']:
        lines = ['{', '157 "%s"' % e['classname']]
        if e.get('targetname'):
            lines.append('822 "%s"' % e['targetname'])
        lines += ['497 "%s"' % e['model'], '543 "%s"' % _fmt3(e['origin']), '65 "%s"' % _fmt3(e.get('angles', [0, 0, 0])), '}']
        blocks += nl.join(lines) + nl
    if not etxt.endswith(nl):
        etxt += nl
    for e in op['blocks']:
        b.mark('ents', '{' + nl + '157 "%s"' % e['classname'])
    b.put_text('ents.txt', etxt + blocks)
    b.note('add_ents', blocks=len(op['blocks']))


def v_gsc_insert(b, op):
    f = op.get('file', 'cp_iwz.gsc')
    g = b.text(f)
    nl = '\r\n' if '\r' in g else '\n'
    anchor = op['anchor']
    if anchor + nl not in g:
        raise EditError('gsc_insert: the line %r is not in %s' % (anchor, f))
    add = nl.join(op['lines']) + nl
    b.claim('gsc', anchor.strip())
    b.put_text(f, g.replace(anchor + nl, anchor + nl + add, 1))
    b.note('gsc_insert', file=f, lines=len(op['lines']))


def v_gsc_replace(b, op):
    f = op.get('file', 'cp_iwz.gsc')
    g = b.text(f)
    if op['old'] not in g:
        raise EditError('gsc_replace: the text is not in %s: %s' % (f, op['old']))
    b.claim('gsc', op['old'].strip())
    b.put_text(f, g.replace(op['old'], op['new'], 1))
    b.note('gsc_replace', file=f)


def v_add_module(b, op):
    import sz_modules
    lay = b.layout
    name = op['name']
    if name not in (lay.get('modules') or []):
        lay['modules'] = list(lay.get('modules') or []) + [name]
    b.flush()
    done = sz_modules.emit(b.path('modules'), lay.get('markers') or [], lay.get('volumes') or [], lay.get('map', 'cp_iwz'), only=[name])
    g = b.text('cp_iwz.gsc')
    nl = '\r\n' if '\r' in g else '\n'
    call = sz_modules.calls([name], lay.get('map', 'cp_iwz'))[0]
    if call.strip() not in g:
        if op['after'] not in g:
            raise EditError('add_module %s: the anchor %r is not in the level script' % (name, op['after']))
        i = g.index(op['after'])
        j = g.index('\n', i)
        g = g[:j + 1] + call + nl + g[j + 1:]
        b.put_text('cp_iwz.gsc', g)
    b.note('add_module', module=name, written=done)


def v_set_audio(b, op):
    """set one value of the audio layout spec (the base's pruned copy `audio_layout.json`, else a copy of the SDK's spec named by build.json audio.layout_spec): `path` a dotted path
    (`soundscape.power.at`), `value` the new JSON. A `remove_room` that took the room a soundscape anchor named leaves the anchor list empty (the generated script then holds `( )`
    and does not compile): the section that replaces the room names the anchor again here."""
    name = 'audio_layout.json'
    if b.has(name):
        spec = json.loads(b.text(name))
    else:
        asp = (b.json('build.json').get('audio') or {}).get('layout_spec')
        src = (asp or '').replace('{sdk}', SDK.replace(chr(92), '/'))
        if not src or not os.path.isfile(src):
            raise EditError('set_audio: no audio layout spec to edit')
        spec = json.load(open(src, encoding='utf-8'))
    cur = spec
    keys = op['path'].split('.')
    for k in keys[:-1]:
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    last = keys[-1]
    if isinstance(cur, list):
        cur[int(last)] = op['value']
    else:
        cur[last] = op['value']
    b.claim('audio', op['path'])
    b.put_text(name, json.dumps(spec, indent=1))
    b.json('build.json')['audio']['layout_spec'] = b.path(name).replace(chr(92), '/')
    b.note('set_audio', path=op['path'])


def v_set_lighting_room(b, op):
    rows = b.text('lighting.txt').split('\n')
    hit = None
    for i, r in enumerate(rows):
        w = r.split()
        if len(w) == 11 and w[0] == 'room' and [float(v) for v in w[1:7]] == [float(v) for v in op['box']]:
            rows[i] = ' '.join(w[:7] + ['%.3f' % v for v in op['rgb']] + w[10:])
            hit = rows[i]
    if hit is None and not op.get('optional'):
        raise EditError('set_lighting_room: no room row for %s' % op['box'])
    b.put_text('lighting.txt', '\n'.join(rows))
    b.note('set_lighting_room', row=hit)


def v_post_overlay(b, op):
    import sz_post_place
    b.flush()
    port = op['models_port']
    for m in b.layout['markers']:
        if m.get('kind') in ('hatch', 'post_lever', 'post_tube'):
            b.check_claimed('markers', m)
    tmp = b.dir.rstrip('/\\') + '__overlay'
    rep = sz_post_place.overlay(b.dir, tmp, port)
    shutil.rmtree(b.dir)
    os.replace(tmp, b.dir)
    b.reload()
    for m in b.layout['markers']:
        if m.get('kind') in ('hatch', 'post_lever', 'post_tube'):
            b.mark('markers', m)
    b.layout.setdefault('modules', [])
    b.note('post_overlay', static_rows=rep['static_rows'], parked=len(rep['parked']))


def v_swap_train(b, op):
    import plat_train
    import mapgen
    lay = b.layout
    sraw = b.text('smodels.txt')
    nl = '\r\n' if '\r' in sraw else '\n'
    lay2, slines, bj, trep = plat_train.base_rows(lay, sraw.split(nl), b.json('build.json'))
    lay.clear()
    lay.update(lay2)
    b.put_text('smodels.txt', nl.join(slines))
    bjo = b.json('build.json')
    bjo.clear()
    bjo.update(bj)
    plan, nrep = plat_train.base_nav(b.json('plan.json'))
    cells = {(c[0], c[1]): c[2] for c in plan['cells']}
    corners = {(c[0], c[1]): tuple(c[2]) for c in plan['cell_corners']}
    with open(b.path('navgraph.bin'), 'wb') as f:
        f.write(mapgen.nav_graph(cells, 32, None, corners)[0])
    pj = b.json('plan.json')
    pj.clear()
    pj.update(plan)
    b.mark('train', 'cars')
    b.note('swap_train', train_base_rows=trep, train_nav_cells=nrep)


def v_remove_room(b, op):
    import base_rooms
    base_rooms.remove_room(b, op)


VERBS = {'add_machine': v_add_machine, 'add_wheel': v_add_wheel, 'set_ents': v_set_ents, 'remove_box': v_remove_box, 'set': v_set, 'rezone': v_rezone, 'move': v_move, 'move_machine': v_move_machine, 'move_starts': v_move_starts, 'add_ents': v_add_ents, 'gsc_insert': v_gsc_insert, 'gsc_replace': v_gsc_replace,
         'add_module': v_add_module, 'set_lighting_room': v_set_lighting_room, 'set_audio': v_set_audio, 'post_overlay': v_post_overlay, 'swap_train': v_swap_train, 'remove_room': v_remove_room}


# ----------------------------------------------------------------------------------------------------------------------- the composition
def expand(o, env):
    if isinstance(o, str):
        return re.sub(r'\$\{(\w+)\}', lambda m: env.get(m.group(1), m.group(0)), o)
    if isinstance(o, list):
        return [expand(v, env) for v in o]
    if isinstance(o, dict):
        return {k: expand(v, env) for k, v in o.items()}
    return o


def load_edits(path):
    if path.endswith('.py'):
        import runpy
        return runpy.run_path(path)['EDITS']
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def order_of(edits_dir):
    out = []
    with open(os.path.join(edits_dir, 'ORDER'), encoding='utf-8') as f:
        for ln in f:
            ln = ln.split('#')[0].strip()
            if ln:
                out.append(ln)
    return out


def find_edit(edits_dir, name):
    for ext in ('.json', '.py'):
        p = os.path.join(edits_dir, name + ext)
        if os.path.isfile(p):
            return p
    raise EditError('no edit file for section %r in %s' % (name, edits_dir))


def check_audio_lists(b, section):
    """after a section: no audio anchor list a remove_room of THIS section emptied may still be empty (the generated script would hold `( )` and not compile)"""
    mine = [w for w in b.audio_watch if w[2] == section]
    if not mine or not b.has('audio_layout.json'):
        return
    spec = json.loads(b.text('audio_layout.json'))
    for path, zone, sec in mine:
        cur = spec
        try:
            for k in path.split('.'):
                cur = cur[int(k)] if isinstance(cur, list) else cur[k]
        except (KeyError, IndexError, ValueError, TypeError):
            continue
        if cur == []:
            raise EditError('section %s: remove_room %s left the audio layout list %r EMPTY (the generated script would not compile); name an anchor again with set_audio path %r' % (sec, zone, path, path))
    b.audio_watch = [w for w in b.audio_watch if w[2] != section]


def compose(root, out, edits_dir=EDITS_DIR, extra=(), env=None, only=None):
    env = dict(env or {})
    env.setdefault('POST_MODELS', os.environ.get('SZ_POST_MODELS', DEFAULT_POST_MODELS))
    sections = [(n, find_edit(edits_dir, n)) for n in order_of(edits_dir)]
    if only:
        sections = sections[:[n for n, _ in sections].index(only) + 1]
    sections += [(None, p) for p in extra]
    b = Base(root, out)
    ran = []
    for name, p in sections:
        ed = expand(load_edits(p), env)
        b.section = ed.get('section') or name
        ran.append(b.section)
        for op in ed['ops']:
            v = VERBS.get(op['verb'])
            if v is None:
                raise EditError('section %s: unknown verb %r' % (b.section, op['verb']))
            v(b, op)
        check_audio_lists(b, b.section)
    b.flush()
    if b.cuts:
        with open(b.path('cuts.json'), 'w', encoding='utf-8') as f:
            json.dump({'cuts': b.cuts}, f, indent=1)
    rep = {'root': root, 'out': out, 'order': ran, 'sections': b.rep, 'cuts': b.cuts}
    with open(os.path.join(out, 'compose_report.json'), 'w', encoding='utf-8') as f:
        json.dump(rep, f, indent=1)
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--root', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--edits', default=EDITS_DIR)
    ap.add_argument('--extra', action='append', default=[], help='an edit file applied after the ORDER sections (repeatable)')
    ap.add_argument('--post-models', default=None)
    ap.add_argument('--only', default=None, help='stop after this section')
    a = ap.parse_args(argv)
    # paths written into the base (fx.place, audio.layout_spec) are taken from these: always absolute (1 Dec 2026: a relative --out made a
    # base the compile refused)
    a.root, a.out = os.path.abspath(a.root), os.path.abspath(a.out)
    a.post_models = os.path.abspath(a.post_models) if a.post_models else None
    env = {'POST_MODELS': a.post_models} if a.post_models else {}
    try:
        rep = compose(a.root, a.out, a.edits, a.extra, env, a.only)
    except (Conflict, EditError) as e:
        print(json.dumps({'ok': False, 'error': type(e).__name__, 'message': str(e)}))
        return 1
    print(json.dumps({'ok': True, 'out': a.out, 'order': rep['order'], 'ops': {k: len(v) for k, v in rep['sections'].items()}}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
