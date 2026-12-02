r"""base_rooms: the `remove_room` verb of base_compose (T0): a whole room of the base leaves the map.

    {"verb": "remove_room", "zone": "maint_corridor", "doors": ["d_platform_corridor"]}

What goes (everything that names the room or stands in its box and has no other room's label):
  layout.json   every row of every table whose `zone` is the room, whose `area` is the room, that targets or is named by one of its doors (doors, interactions, blockers,
                door_dress, thresholds, openings), and every unlabelled row (no `zone`) whose origin lies in the room's box; the zone, its volume (the volumes after it keep
                their order), `views[<zone>]`; light_groups recounted
  ents.txt      every block that names the room (linkname, spawner target, `<zone>|...` fixtures) or a door of it (brush models, door dressing, the two debris structs and the
                buy trigger), and every block whose origin lies in the box (dog spawners, idle spots, respawn locations); the volume entities after the room's `?IWZ<k>` are renumbered
  triggers.txt  the half extents of the room's volume (line k)
  lighting.txt, probes.txt   the room's `room` row
  smodels.txt   the props in the box, EXCEPT the Capsule Post's (`iwz_post_*`: the tubes cross rooms)
  scriptables.txt  the doors' stock debris relocation rows
  cp_iwz.gsc, iwzmap_sz2_local.gsc   the lines that name the room or its doors (door table, links, capture views, probes)
  build.json    the doors' `portal:` gap regions and the room's zone fill; the ambient effect list loses the room's lines (a copy `fx_place.txt` in the base)
  modules/      re-emitted (their tables hold the volumes and the markers)
What stays in the base files and is cut by the DOCUMENT: the room's render (world.bin), collision (colmap.hkx) and navigation (plan.json cells, navgraph.bin). The cut box is the room's box grown by the wall
thickness (16) on each side, stopped at the faces of rooms that stay (the room's own walls stand in that gap). The composer
writes `cuts.json` (id, zone, box = the cut, room_box, what) and station_doc.py adds one Studio `replace` layer per entry, the same cut the Fare Hall's own layers use.
A row another section edited is a Conflict (the check of base_compose.claim). Move a perk, wheel or switch out of the box BEFORE this verb to keep it.
"""
import json
import re

import base_compose as C

BLK = C.BLK
SKIP_VALUES = ('543', '65')


def _strict_in(o, b):
    return b[0] <= o[0] <= b[3] and b[1] <= o[1] <= b[4] and b[2] <= o[2] <= b[5]


WALL = 16.0     # the base's wall thickness (scenegen.WALL: the walls of a room stand in the gap outside its box edge)


def cut_box(box, others, wall=WALL):
    """the box of the cut: the room's box grown by the wall thickness on every side, but never past a room that stays (`others`: boxes of the zones left): on a side where a staying
    room lies closer than `wall`, the cut stops at that room's face (0 when the two share the plane, since the wall between them is also that room's)"""
    g = [wall] * 6
    for o in others:
        for ax in range(3):
            if not all(min(box[a + 3], o[a + 3]) > max(box[a], o[a]) for a in range(3) if a != ax):
                continue                                         # the staying room does not face this side
            d = o[ax] - box[ax + 3]                              # staying room above the max face
            if 0 <= d < g[ax + 3]:
                g[ax + 3] = d
            d = box[ax] - o[ax + 3]                              # below the min face
            if 0 <= d < g[ax]:
                g[ax] = d
    return [box[0] - g[0], box[1] - g[1], box[2] - g[2], box[3] + g[3], box[4] + g[4], box[5] + g[5]]


def remove_room(b, op):
    import sz_modules
    zone = op['zone']
    lay = b.layout
    zinfo = (lay.get('zones') or {}).get(zone)
    if not zinfo or not zinfo.get('box'):
        raise C.EditError('remove_room: layout.json has no zone %r with a box' % zone)
    box = [float(v) for v in zinfo['box']]
    doors = [d for d in lay.get('doors') or [] if zone in (d.get('zones') or [])]
    names = {d['name'] for d in doors}
    if op.get('doors') is not None and set(op['doors']) != names:
        raise C.EditError('remove_room %s: the doors of the room are %s, the edit says %s' % (zone, sorted(names), sorted(op['doors'])))
    targets = {d['target'] for d in doors}
    rep = {'zone': zone, 'box': box, 'doors': sorted(names), 'layout': {}, 'ents': {}, 'files': {}}

    def mine(t, r):
        if not isinstance(r, dict):
            return False
        if r.get('zone') == zone or r.get('area') == zone:
            return True
        if r.get('target') in targets or r.get('blockers') in targets:
            return True
        if t in ('doors', 'thresholds', 'openings') and r.get('name') in names:
            return True
        if t == 'door_dress' and r.get('door') in names:
            return True
        if t == 'openings' and zone in (r.get('walls') or {}):
            return True
        if t == 'volumes' and r.get('name') == zone:
            return True
        return not r.get('zone') and isinstance(r.get('origin'), list) and len(r['origin']) == 3 and _strict_in(r['origin'], box)

    kept_rep = []                                            # rows a move (this section or an earlier one) put into the room: they stay
    vol_k = next((i for i, v in enumerate(lay.get('volumes') or []) if v.get('zone') == zone or v.get('name') == zone), None)
    for t in list(lay):
        rows = lay[t]
        if t == 'zones' or not isinstance(rows, list) or not rows or not isinstance(rows[0], dict):
            continue
        stay, n = [], 0
        for r in rows:
            if mine(t, r):
                if b.kept(t, r, kept_rep):
                    stay.append(r)
                    continue
                b.claim(t, r)
                n += 1
            else:
                stay.append(r)
        if n:
            lay[t] = stay
            rep['layout'][t] = n
    lay['zones'].pop(zone)
    stay_boxes = [[float(v) for v in z['box']] for z in lay['zones'].values() if z.get('box')]
    if isinstance(lay.get('views'), dict) and zone in lay['views']:
        lay['views'].pop(zone)
        rep['layout']['views'] = 1
    if 'lights' in lay and 'light_groups' in lay:
        C.recount_groups(lay)

    # ents.txt
    gone, classes = [0], {}

    def blk(mo):
        s = mo.group(0)
        f = C.ent_fields(s)
        vals = [v for k, v in re.findall(r'(\d+) "([^"]*)"', s) if k not in SKIP_VALUES]
        named = any(v == zone or v.startswith(zone + '_') or v.startswith(zone + '|') or v in targets or any(t in v for t in targets) for v in vals)
        inside = f['origin'] is not None and _strict_in(f['origin'], box)
        if (named or inside) and b.kept('ents', s.strip(), kept_rep):
            return s
        if named or inside:
            b.claim('ents', s.strip())
            gone[0] += 1
            key = '%s/%s' % (f.get('classname'), f.get('targetname'))
            classes[key] = classes.get(key, 0) + 1
            return ''
        if vol_k is not None:
            mm = re.search(r'497 "\?IWZ(\d+)"', s)
            if mm and int(mm.group(1)) > vol_k:
                return s.replace(mm.group(0), '497 "?IWZ%d"' % (int(mm.group(1)) - 1))
        return s
    b.put_text('ents.txt', BLK.sub(blk, b.text('ents.txt')))
    rep['ents'] = {'removed': gone[0], 'classes': classes}

    def drop_lines(name, pred):
        if not b.has(name):
            return 0
        nl = '\r\n' if '\r\n' in b.text(name) else '\n'
        out, n = [], 0
        for ln in b.text(name).split(nl):
            if pred(ln) and name == 'scriptables.txt' and b.kept('scriptables', ln, kept_rep):
                out.append(ln)
            elif pred(ln):
                b.claim('line:' + name, ln.strip())
                n += 1
            else:
                out.append(ln)
        if n:
            b.put_text(name, nl.join(out))
        return n

    if vol_k is not None and b.has('triggers.txt'):
        nl = '\r\n' if '\r\n' in b.text('triggers.txt') else '\n'
        rows = b.text('triggers.txt').split(nl)
        if vol_k < len(rows):
            b.claim('line:triggers.txt', rows[vol_k])
            del rows[vol_k]
            b.put_text('triggers.txt', nl.join(rows))
            rep['files']['triggers.txt'] = 1

    def is_room_row(pad):
        want = [box[0] - pad, box[1] - pad, box[2] - pad, box[3] + pad, box[4] + pad, box[5] + pad]

        def pred(ln):
            w = ln.split()
            try:
                return len(w) >= 7 and w[0] == 'room' and [float(v) for v in w[1:7]] == want
            except ValueError:
                return False
        return pred
    for f, pad in (('lighting.txt', 64.0), ('probes.txt', 48.0)):
        n = drop_lines(f, is_room_row(pad))
        if n:
            rep['files'][f] = n
    names_all = [zone] + sorted(names) + sorted(targets)
    for f in ('cp_iwz.gsc', 'iwzmap_sz2_local.gsc'):
        n = drop_lines(f, lambda ln: any(x in ln for x in names_all))
        if n:
            rep['files'][f] = n
    n = drop_lines('scriptables.txt', lambda ln: ln.split()[:1] and ln.split()[0] in targets)
    if n:
        rep['files']['scriptables.txt'] = n
    keep = [{'model_glob': op.get('keep_models', ['iwz_post_*'])}]
    sub = {'table': 'smodels', 'where': {'box': box}, 'keep': keep}
    C.v_remove_box(b, sub)
    rep['files']['smodels.txt'] = b.rep[b.section][-1]['removed']
    kept_rep.extend(b.rep[b.section][-1].get('kept', []))
    b.rep[b.section].pop()
    if b.has('build.json'):
        bj = b.json('build.json')
        gr = (bj.get('submodels') or {}).get('gap_regions')
        if gr:
            bj['submodels']['gap_regions'] = [g for g in gr if g not in ['portal:' + n for n in names]]
        zf = ((bj.get('darkness') or {}).get('lights') or {}).get('zone_fill')
        if zf:
            bj['darkness']['lights']['zone_fill'] = ','.join(x for x in zf.split(',') if not x.startswith(zone + ':'))
    fxp = ((b.json('build.json').get('fx') or {}).get('place')) if b.has('build.json') else None
    if fxp:                                                      # the ambient effect list names effects by position: the room's lines leave (a copy in the base: the SDK's own list stays)
        import os
        src = fxp.replace('{sdk}', C.SDK.replace(chr(92), '/'))
        if os.path.isfile(src):
            keep_l, dropped = [], 0
            for ln in open(src, encoding='utf-8', newline='').read().split(chr(10)):
                w = ln.split()
                inside = False
                if len(w) >= 5 and not ln.lstrip().startswith('#'):
                    try:
                        inside = _strict_in([float(v) for v in w[2:5]], box)
                    except ValueError:
                        pass
                dropped += inside
                if not inside:
                    keep_l.append(ln)
            if dropped:
                with open(b.path('fx_place.txt'), 'w', encoding='utf-8', newline='') as f:
                    f.write(chr(10).join(keep_l))
                b.json('build.json')['fx']['place'] = b.path('fx_place.txt').replace(chr(92), '/')
                rep['files']['fx_place.txt'] = dropped
    asp = (((b.json('build.json').get('audio') or {}).get('layout_spec')) if b.has('build.json') else None)
    if asp:                                                      # the audio layout names zones (emitters, scatter, far sounds, PA, power banks): a pruned copy in the base
        import os
        src = asp.replace('{sdk}', C.SDK.replace(chr(92), '/'))
        if b.has('audio_layout.json') or os.path.isfile(src):
            # S-X (2 Dec 2026): read the base's own copy through the in-memory text when there is one (a `set_audio` of an earlier section holds it there and flushes it at the end, over a direct write)
            spec = json.loads(b.text('audio_layout.json')) if b.has('audio_layout.json') else json.load(open(src, encoding='utf-8'))
            n = [0]

            def prune(o, path=''):
                if isinstance(o, dict):
                    if zone in o and isinstance(o[zone], (dict, str)) and 'zone' not in o:
                        o.pop(zone)
                        n[0] += 1
                    for k in list(o):
                        o[k] = prune(o[k], path + ('.' if path else '') + k)
                    return o
                if isinstance(o, list):
                    out = []
                    for i, v in enumerate(o):
                        if v == zone or (isinstance(v, dict) and v.get('zone') == zone):
                            n[0] += 1
                            continue
                        had = isinstance(v, dict) and bool(v.get('zones'))
                        v2 = prune(v, path + ('.' if path else '') + str(i))
                        if had and not v2.get('zones'):
                            n[0] += 1
                            continue
                        out.append(v2)
                    if o and not out:                                    # an anchor list the room alone filled: the section must name an anchor again (set_audio) before it ends
                        b.audio_watch.append((path, zone, b.section))
                    return out
                return o
            spec = prune(spec)
            if n[0]:
                b.put_text('audio_layout.json', json.dumps(spec, indent=1))
                b.json('build.json')['audio']['layout_spec'] = b.path('audio_layout.json').replace(chr(92), '/')
                rep['files']['audio_layout.json'] = n[0]
    mods = [m for m in lay.get('modules') or [] if m]
    if mods:
        b.flush()
        sz_modules.emit(b.path('modules'), lay.get('markers') or [], lay.get('volumes') or [], lay.get('map', 'cp_iwz'), only=mods)
        rep['files']['modules'] = mods
    left = json.dumps(lay).count(zone)
    if kept_rep:
        rep['kept'] = kept_rep
    rep['layout_mentions_left'] = left
    cb = cut_box(box, stay_boxes)
    rep['cut_box'] = cb
    b.cuts.append({'id': 'room_' + zone, 'zone': zone, 'box': cb, 'room_box': box, 'what': ['render', 'collision', 'nav'], 'section': b.section})
    b.note('remove_room', **rep)
