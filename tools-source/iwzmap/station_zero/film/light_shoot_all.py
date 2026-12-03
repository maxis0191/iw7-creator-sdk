r"""light_shoot_all: every look camera of the whole station, each under the grade of its own zone (Q1, 2 Dec 2026).

    python light_shoot_all.py <frames folder> <doc folder> [--state on] [--only cam,cam] [--no-start] [--keep] [--settle-mode first|all]

One live session of <doc> (the baked build). Each section switches to its stock vision slot before its cameras are shot in a batch.
By default, the first camera per grade waits for exposure to settle. Use --settle-mode all to settle every camera.
Frames: <frames>/<zone>/<camera>.png (+ .json sidecar). One log: <frames>/shoot_all.json. A frame whose shot is stale or failed is renamed .rejected.
The cameras are the document's `camera` objects; the zone of a camera is the zone box that holds its origin (smallest box when several).
The environment: STUDIO_ROOT, STUDIO_CONFIG, IWZ_SDK, IWZ_ZONETOOL_EXE as for light_measure.py.
"""
import argparse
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
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('folder')
    parser.add_argument('doc')
    parser.add_argument('--state', choices=('on', 'off'), default='on')
    parser.add_argument('--only', type=lambda cameras: set(cameras.split(',')))
    parser.add_argument('--no-start', action='store_true')
    parser.add_argument('--keep', action='store_true')
    parser.add_argument('--plan', action='store_true')
    parser.add_argument('--settle-mode', choices=('first', 'all'), default='first')
    args = parser.parse_args(argv)
    folder, doc = args.folder, args.doc
    pl = plan(doc)
    import clearance
    allc = sorted(c for g in pl.values() for z in g.values() for c in z)
    blocked = clearance.report(clearance.camera_clearance(doc, cams=set(allc)))
    if blocked:                                                # a camera where no player can stand is reported to the lead, not shot (light_measure.py shoot refuses the same)
        for g in pl.values():
            for z in list(g):
                g[z] = [c for c in g[z] if not any(b.startswith('BLOCKED %s:' % c) for b in blocked)]
        print('BLOCKED cameras (not shot): ' + '; '.join(blocked))
    if args.plan:
        print(json.dumps(pl, indent=1))
        return
    log = {'doc': doc, 't0': time.time(), 'plan': pl,
           'settle_mode': args.settle_mode, 'power_state': args.state}
    os.makedirs(folder, exist_ok=True)
    bad = []
    try:
        if not args.no_start:
            log['start'] = LM.studio('live', 'start', doc, '--idle-min', '90')
            if not (log['start'] or {}).get('ok'):
                log['aborted'] = 'start failed'
                return 1
        jobs = []
        omitted_visions = os.environ.get('SZ_NO_VISION', '').split(',')
        pending_vision = None
        for grade, zones in pl.items():
            if grade in STOCK and grade not in omitted_visions:
                pending_vision = STOCK[grade]
            first_job = len(jobs)
            for z, cams in zones.items():
                os.makedirs(os.path.join(folder, z), exist_ok=True)
                for c in cams:
                    if args.only and c not in args.only:
                        continue
                    out = os.path.join(folder, z, c + '.png')
                    if os.path.isfile(out):
                        continue
                    jobs.append({'camera': c, 'out': out, 'group': grade, 'vision': pending_vision, 'zone': z})
            if len(jobs) > first_job:
                # With a partial selection, carry forward a vision switch from a skipped grade.
                log['vision_' + grade] = {'stock': pending_vision}
                pending_vision = None
        log['batch_t0'] = time.time()
        batch = LV.shot_batch(Map.load(doc), jobs, clean=True, allow_stale=True,
                              power_state=args.state, settle_mode=args.settle_mode, vision_settle=3.0)
        log['batch_t1'] = time.time()
        shots = batch['shots']
        if not batch['ok']:
            log['aborted'] = batch['error']
            log['failed_index'] = batch['failed_index']
            shots = shots + [{'ok': False, 'error': batch['error']}]
        for job, result in zip(jobs, shots):
            key = 'shot_%s_%s' % (job['zone'], job['camera'])
            log[key] = dict({x: result.get(x) for x in
                             ('ok', 'settled', 'error', 'stale', 'stderr', 'shot_ms', 'stale_why')},
                            zone=job['zone'], camera=job['camera'])
            if not result.get('ok') or result.get('stale'):
                bad.append(key)
                if os.path.isfile(job['out']):
                    os.replace(job['out'], job['out'] + '.rejected')
        return int(not batch['ok'] or bool(bad))
    finally:
        if not args.no_start and not args.keep:
            log['stop'] = LM.studio('live', 'stop', doc)
        log['t1'] = time.time()
        with open(os.path.join(folder, 'shoot_all.json'), 'w', encoding='utf-8') as f:
            json.dump(log, f, indent=1, default=str)
        print(json.dumps({'folder': folder, 'bad': bad, 'seconds': round(log['t1'] - log['t0'])}, indent=1))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
