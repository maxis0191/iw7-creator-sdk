"""Station Zero T2 (Capsule Post): the tube paths of the ride, one per ring segment, and the check that keeps them outside the rooms.

Every path is the centre line of the tube as a list of points from the SOURCE hatch's mouth to the DESTINATION hatch's mouth (BLOW direction,
the ring order of station_zero2.POST_HATCHES). Legs are axis aligned; the elbows are the points between them. Shape of each path:

    mouth (the hatch, 52 above its marker) -> pocket (straight into the wall behind the hatch, past the wall plane)
    -> shaft up to the cruise height -> cruise legs above every room -> shaft down at the destination pocket -> mouth

post.gsc reads them as markers  [ "post_tube", "<FROM>><TO>", zone, point, 0 ]  (one marker per point, in order; sz_modules.py writes them like
any marker). A 2 or 3 segment ride is chained at the junctions: the cruise point above the intermediate hatch's pocket, which both segments
contain (the capsule flies past the hatch without going down). DRAW is the same paths reversed (post.gsc does the chaining at run time;
chain() below is the same arithmetic for the tests).

    python sz_post_tubes.py check <layout.json>      the rules below against a built layout (its hatch markers, zone volumes, rooms)
    python sz_post_tubes.py inject <base folder>     put the tube markers into <base>/layout.json (a base built before the table existed)
"""
import json
import os
import sys

CRUISE = 480            # above every zone volume (the tallest top is 336) and every room of the film document (404)
MOUTH_Z = 52            # the hatch's mouth is this far above its marker; the rider's feet hang this far under the tube's centre line

# (from, to, points): ring order HALL, OLD_STATION, GENERATOR, SIGNALS
TUBES = [
    ('HALL', 'OLD_STATION', [
        (-640, 4368, 52), (-640, 4432, 52),                 # hatch mouth, into the wall (the hall's north wall plane is y 4400)
        (-640, 4432, 480),                                  # up the shaft behind the wall
        (-2456, 4432, 480), (-2456, 2568, 480),             # west over the arcade, then south over the stairs to the old station
        (-2456, 2568, -332), (-2456, 2632, -332),           # down behind the old station's south wall (plane y 2600), out of its hatch
    ]),
    ('OLD_STATION', 'GENERATOR', [
        (-2456, 2632, -332), (-2456, 2568, -332),
        (-2456, 2568, 480),
        (2824, 2568, 480), (2824, 2368, 480),               # east over the whole platform, then to the south of the generator room's wall (plane y 2400)
        (2824, 2368, -268), (2824, 2432, -268),
    ]),
    ('GENERATOR', 'SIGNALS', [
        (2824, 2432, -268), (2824, 2368, -268),
        (2824, 2368, 480),
        (3320, 2368, 480), (3320, 4048, 480),               # east, then north over the generator and the control room
        (3320, 4048, -268), (3320, 3984, -268),             # down behind the control room's north wall (plane y 4000)
    ]),
    ('SIGNALS', 'HALL', [
        (3320, 3984, -268), (3320, 4048, -268),
        (3320, 4048, 480),
        (-640, 4048, 480), (-640, 4432, 480),               # west over everything, then north of the hall's wall
        (-640, 4432, 52), (-640, 4368, 52),
    ]),
]


def length(points):
    return sum(sum((b[i] - a[i]) ** 2 for i in range(3)) ** 0.5 for a, b in zip(points, points[1:]))


def legs(points):
    return list(zip(points, points[1:]))


def axis_of(a, b):
    """0, 1, 2 for a leg along x, y, z; -1 for no length; None for a leg that is not axis aligned"""
    d = [i for i in range(3) if a[i] != b[i]]
    if not d:
        return -1
    return d[0] if len(d) == 1 else None


def seg_in_box(a, b, lo, hi):
    """does the axis-aligned leg a-b touch the box lo..hi"""
    for i in range(3):
        if max(a[i], b[i]) < lo[i] or min(a[i], b[i]) > hi[i]:
            return False
    return True


def ring(tubes=None):
    return [t[0] for t in (tubes or TUBES)]


def chain(first, count, draw=False, tubes=None):
    """the points of a ride of `count` segments from hatch `first` (BLOW; DRAW goes round the other way), joined at the junctions: where a
    segment ends at an intermediate hatch it turns at the cruise point instead of going down to the mouth and up again"""
    tubes = tubes or TUBES
    out = []
    here = first
    for _ in range(count):
        if not draw:
            t = next(x for x in tubes if x[0] == here)
            pts = list(t[2])
            here = t[1]
        else:
            t = next(x for x in tubes if x[1] == here)
            pts = list(reversed(t[2]))
            here = t[0]
        if out:
            while len(out) > 1 and out[-1][2] != CRUISE:
                out.pop()
            while pts and pts[0][2] != CRUISE:
                pts.pop(0)
            if pts and pts[0] == out[-1]:
                pts.pop(0)
        out += pts
    return out


def check(tubes, hatches, zones, rooms=None):
    """the rules; returns the list of faults. hatches: {id: (x, y, z)} markers; zones: {name: (x0, y0, z0, x1, y1, z1)}; rooms: {space: {'box': (x0, y0, x1, y1), 'z': (floor, ceiling)}}"""
    bad = []
    top = max(b[5] for b in zones.values())
    names = ring(tubes)
    if sorted(names) != sorted(hatches):
        bad.append('tube sources %s are not the hatches %s' % (names, sorted(hatches)))
        return bad
    for k, (a, b, pts) in enumerate(tubes):
        tag = '%s>%s' % (a, b)
        if b != names[(k + 1) % len(names)]:
            bad.append('%s: not the next hatch of the ring' % tag)
        if len(pts) < 5:
            bad.append('%s: fewer than 5 points' % tag)
            continue
        ls = legs(pts)
        for i, (p, q) in enumerate(ls):
            ax = axis_of(p, q)
            if ax is None:
                bad.append('%s: leg %d (%s to %s) is not axis aligned' % (tag, i, p, q))
            elif ax == -1:
                bad.append('%s: leg %d has no length' % (tag, i))
        for i in range(1, len(pts) - 1):
            if axis_of(pts[i - 1], pts[i]) == axis_of(pts[i], pts[i + 1]):
                bad.append('%s: point %d is not an elbow' % (tag, i))
        for end, hid in ((pts[0], a), (pts[-1], b)):
            hx, hy, hz = hatches[hid]
            if end[0] != hx or end[1] != hy or abs((end[2] - hz) - MOUTH_Z) > 0.01:
                bad.append('%s: the end at %s is not the mouth (marker + 52) of %s at %s' % (tag, end, hid, (hx, hy, hz)))
        if CRUISE < top + 64:
            bad.append('%s: cruise height %s is not 64 above the tallest zone volume (%s)' % (tag, CRUISE, top))
        if sum(1 for p in pts if p[2] == CRUISE) < 2:
            bad.append('%s: no cruise leg' % tag)
        for i, (p, q) in enumerate(ls):
            ax = axis_of(p, q)
            if ax == 2:
                near = [h for h in (a, b) if abs(p[0] - hatches[h][0]) <= 96 and abs(p[1] - hatches[h][1]) <= 96]
                if not near:
                    bad.append('%s: the shaft at %s is not at a hatch pocket' % (tag, (p[0], p[1])))
            if ax in (0, 1) and p[2] == CRUISE and q[2] == CRUISE:
                for zn, zb in zones.items():
                    if seg_in_box(p, q, zb[:3], zb[3:]):
                        bad.append('%s: the cruise leg %s to %s runs through the zone volume %s' % (tag, p, q, zn))
            if rooms and 0 < i < len(ls) - 1:
                # the mouth leg (into the wall) and the last one start inside the hatch's own room by definition: from the pocket on, no leg touches a room
                for sp, r in rooms.items():
                    x0, y0, x1, y1 = r['box']
                    if seg_in_box(p, q, (x0, y0, r['z'][0]), (x1, y1, r['z'][1])):
                        bad.append('%s: leg %s to %s runs through the room %s' % (tag, p, q, sp))
    return bad


def hatches_of(layout):
    return {m['id']: tuple(m['origin']) for m in layout['markers'] if m['kind'] == 'hatch'}


def marker_rows(tubes=None, zone_of=None):
    rows = []
    for a, b, pts in (tubes or TUBES):
        for p in pts:
            rows.append({'kind': 'post_tube', 'id': '%s>%s' % (a, b), 'zone': (zone_of or {}).get(a, ''), 'origin': list(p), 'yaw': 0})
    return rows


def main(argv):
    if len(argv) < 3 or argv[1] not in ('check', 'inject'):
        print(__doc__)
        return 2
    path = argv[2]
    if argv[1] == 'inject':
        path = os.path.join(path, 'layout.json')
    lay = json.load(open(path))
    zones = {k: tuple(v['box']) for k, v in lay['zones'].items()}
    bad = check(TUBES, hatches_of(lay), zones, lay.get('rooms'))
    for b in bad:
        print('FAULT', b)
    if bad:
        return 1
    if argv[1] == 'inject':
        zone_of = {m['id']: m['zone'] for m in lay['markers'] if m['kind'] == 'hatch'}
        lay['markers'] = [m for m in lay['markers'] if m['kind'] != 'post_tube'] + marker_rows(TUBES, zone_of)
        json.dump(lay, open(path, 'w'), indent=1)
        print('injected %d tube markers into %s' % (sum(len(t[2]) for t in TUBES), path))
    else:
        print('ok: %d tubes, lengths %s' % (len(TUBES), [round(length(t[2])) for t in TUBES]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
