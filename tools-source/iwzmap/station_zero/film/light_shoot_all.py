r"""light_shoot_all: every look camera of the whole station, each under the grade of its own zone (Q1, 2 Dec 2026).

    python light_shoot_all.py <frames folder> <doc folder> [--state on] [--only cam,cam] [--no-start] [--keep]

One live session of <doc> (the baked build). The document's lit vision is the default grade; the section grades (zone_visions.SECTIONS) are the documents
<doc>_<section> that `station_doc.py --look-section` writes beside it and the Terminus's is <doc>_look (`--look`): each is synced into the session, then the
cameras of its zones are shot (the camera of `live shot` is no rider, so the grade has to be the lit vision itself: zone_visions.look_copy).
Frames: <frames>/<zone>/<camera>.png (+ .json sidecar). One log: <frames>/shoot_all.json. A frame whose shot is stale or failed is renamed .rejected.
The cameras are the document's `camera` objects; the zone of a camera is the zone box that holds its origin (smallest box when several).
The environment: STUDIO_ROOT, STUDIO_CONFIG, IWZ_SDK, IWZ_ZONETOOL_EXE as for light_measure.py.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
import light_measure as LM  # noqa: E402
import zone_visions  # noqa: E402
from studio import Map  # noqa: E402
from studio import live as LV  # noqa: E402


# grade -> the spare stock vision name the document writes it under (zone_visions.SECTIONS, terminus.VISION_NAME)
STOCK = {sec['name']: sec['stock'] for sec in zone_visions.SECTIONS}
STOCK['look'] = 'cp_frontend'


def zone_of(zones, p):
    best = None
    for z in zones:
        b = z['box']
        if b[0] <= p[0] <= b[3] and b[1] <= p[1] <= b[4] and b[2] <= p[2] <= b[5]:
            v = (b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2])
            if best is None or v < best[0]:
                best = (v, z['name'])
    return best[1] if best else 'none'


def plan(doc):
    """-> {grade name: {zone: [cameras]}} and the zone of each camera; the grade of a zone is its section's, else 'default'"""
    m = Map.load(doc)
    objs = list(m.objects())
    zones = [o for o in objs if o['kind'] == 'zone']
    base = os.environ.get('SZ_LIGHT_BASE')                       # the composed base folder: its layout.json holds the three base zones (ticket_hall, stair_a, platform_a)
    if base:
        for n, z in (json.load(open(os.path.join(base, 'layout.json'))).get('zones') or {}).items():
            if z.get('box') and not any(x['name'] == n for x in zones):
                zones.append({'name': n, 'box': z['box']})
    grade_of = {}
    for sec in zone_visions.SECTIONS:
        for z, _ in sec['zones']:
            grade_of[z] = sec['name']
    grade_of['terminus'] = 'look'
    grade_of.update({'ticket_hall': 'fare', 'stair_a': 'fare', 'platform_a': 'plat'})
    out = {}
    for o in objs:
        if o['kind'] != 'camera':
            continue
        org = o.get('origin') or o.get('at') or o.get('pos')
        z = zone_of(zones, org) if org else 'none'
        out.setdefault(grade_of.get(z, 'default'), {}).setdefault(z, []).append(o['name'])
    return out


def main(argv):
    pos = [a for a in argv if not a.startswith('--')]
    folder, doc = pos[0], pos[1]
    state = 'on'
    only = None
    start = '--no-start' not in argv
    for i, a in enumerate(argv):
        if a == '--state':
            state = argv[i + 1]
        if a == '--only':
            only = set(argv[i + 1].split(','))
    pl = plan(doc)
    import clearance
    allc = sorted(c for g in pl.values() for z in g.values() for c in z)
    blocked = clearance.report(clearance.camera_clearance(doc, cams=set(allc)))
    if blocked:                                                # a camera where no player can stand is reported to the lead, not shot (light_measure.py shoot refuses the same)
        for g in pl.values():
            for z in list(g):
                g[z] = [c for c in g[z] if not any(b.startswith('BLOCKED %s:' % c) for b in blocked)]
        print('BLOCKED cameras (not shot): ' + '; '.join(blocked))
    if '--plan' in argv:
        print(json.dumps(pl, indent=1))
        return
    sys.path.insert(0, os.environ.get('STUDIO_ROOT', r'C:\studio'))
    sess = LV.session_name(doc)
    log = {'doc': doc, 't0': time.time(), 'plan': pl}
    os.makedirs(folder, exist_ok=True)
    try:
        if start:
            log['start'] = LM.studio('live', 'start', doc, '--idle-min', '90')
            if not (log['start'] or {}).get('ok'):
                log['aborted'] = 'start failed'
                return
        for grade, zones in pl.items():
            stock = STOCK.get(grade)
            d = doc                                                    # one document, one baked build: the grade is the vision the zone carries, set by script (`hud studio_vision`), no sync
            if grade != 'default' and grade not in os.environ.get('SZ_NO_VISION', '').split(','):          # SZ_NO_VISION=gas: that grade is not set (the frames stay under the lit default; the log says so)
                t = time.time()
                res = LV._send(LV.attach(Map.load(doc)), ['hud %s %s 0' % (LV.VISION_OP, stock)], timeout=15.0)
                log['vision_' + grade] = {'stock': stock, 'answer': str(res)[:200], 's': round(time.time() - t, 1)}
                time.sleep(3)
            elif not log.get('powered'):
                pass
            if not log.get('powered'):
                log['power'] = LM.studio('live', 'power', d, state)
                log['powered'] = True
                time.sleep(10)
            sa = []
            for z, cams in zones.items():
                os.makedirs(os.path.join(folder, z), exist_ok=True)
                for c in cams:
                    if only and c not in only:
                        continue
                    if os.path.isfile(os.path.join(folder, z, c + '.png')):          # resumed: a frame that is there is not shot again
                        continue
                    r = LM.studio('live', 'shot', d, '--clean', '--camera', c, '--out', os.path.join(folder, z, c + '.png'), '--allow-stale', *sa)
                    log['shot_%s_%s' % (z, c)] = dict({x: r.get(x) for x in ('ok', 'settled', 'error', 'stale', 'stderr')}, zone=z, camera=c)
    finally:
        if start and '--keep' not in argv:
            log['stop'] = LM.studio('live', 'stop', doc)
        log['t1'] = time.time()
        json.dump(log, open(os.path.join(folder, 'shoot_all.json'), 'w', encoding='utf-8'), indent=1, default=str)
        bad = [k for k, v in log.items() if k.startswith('shot_') and isinstance(v, dict) and (not v.get('ok') or v.get('stale'))]
        for k in bad:
            p = os.path.join(folder, log[k]['zone'], log[k]['camera'] + '.png')
            if os.path.isfile(p):
                os.replace(p, p + '.rejected')
        print(json.dumps({'folder': folder, 'bad': bad, 'seconds': round(log['t1'] - log['t0'])}, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
