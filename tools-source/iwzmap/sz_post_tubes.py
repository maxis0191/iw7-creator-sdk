"""Station Zero Capsule Post (T3): the hatches, the bellows lever, the tube paths of the ride AND the level geometry that draws them.

The tubes are real objects of the map now (CP3, 30 Nov 2026). Each ring segment is a pipe of 62 units across that leaves its hatch backwards into the
wall (a 324 deep pocket), rises behind the wall, enters the hatch's room through a wall just under the ceiling, hangs along the ceiling, leaves through a wall,
crosses the void between rooms (plain pipe, nobody sees it), enters the next room the same way and goes down behind the destination hatch.
Two tubes meet at every hatch (the one that arrives and the one that leaves): they share the pocket and the first part of their way, so the physical network
is a set of pipes with T junctions, and every piece of it is a static model (iwz_post_tube_256, iwz_post_tube_window_256, iwz_post_tube_elbow): no entity,
no collision (they hang out of reach: bottom at least 200 above the floor).

Path = the centre line as a list of corner points from the SOURCE hatch's mouth to the DESTINATION hatch's mouth (BLOW direction, the ring order of HATCHES).
Legs are axis aligned; every interior point is an elbow. The marker of the first point after which the tube may be joined to the next one carries yaw 1 (`tail`),
the first point at which a tube may be entered from the previous one carries yaw 2 (`head`): post.gsc joins a 2 or 3 segment ride there (chain() below is the same).

    python sz_post_tubes.py check <layout.json>      the rules below against a built layout (its hatch markers, tube markers)
    python sz_post_tubes.py inject <base folder>     put the tube markers into <base>/layout.json (and the hatch table)
    python sz_post_tubes.py rows                     count the static pieces of the network
"""
import json
import math
import os
import sys

R = 31.0                # pipe radius (the models are 62 across)
STUB = 58.0             # an elbow's stubs end this far from its corner
HALF = 128.0            # a straight piece is 256 long
POCKET = 324.0          # corner of the pocket: this far behind the wall face (one straight piece between the elbow and 10 behind the face)
MOUTH_Z = 52            # the hatch's mouth is this far above the floor
BEHIND = 10.0           # a pocket pipe ends this far behind the wall face, inside the hatch body

# (id, zone, wall face point at floor level (x, y, z), yaw = the way the hatch looks, into the room). The marker is the body origin.
HATCHES = [
    ('HALL', 'fare_annex', (984, 4430, 0), 180),                  # Fare Hall, east wall, between the news stand and the palm (checked in frames)
    ('OLD_STATION', 'parlour', (-2508, 2600, -384), 90),      # south wall, between the Rat-a-Tat bay and the pilaster at -2256
    ('GENERATOR', 'converter_hall', (3372, 2216, -320), 90),     # S-E: the Converter Hall's south wall (inner face y 2216), x 3372 (2488 + 116 + 3 x 256: the lane's pieces end on the elbows); the pocket (3372, 1892) lies in the void between the cabin, the tunnel and the Car Barn
    ('SIGNALS', 'exchange', (3320, 4000, -320), 270),            # S-X: the Lodestar Exchange's north wall (inner face y 4000), x 3320; the hatch keeps its place, the room is new
]
LEVER = ('BELLOWS', 'vault', (-4250, 2400, -384), 90)           # the Bellows Vault's south wall (west section, W1-WEST.md), facing north into the hall

# the heights of the ceiling hung pipe (centre line): ceiling - 10 - R
Z_HALL, Z_PB, Z_GEN, Z_CTL, Z_HIGH = 275.0, -73.0, -9.0, -73.0, 400.0


def _mouth(h):
    return (h[2][0], h[2][1], h[2][2] + MOUTH_Z)


def _pocket(h):
    x, y, z = h[2]
    f = (math.cos(math.radians(h[3])), math.sin(math.radians(h[3])))
    return (round(x - f[0] * POCKET, 3), round(y - f[1] * POCKET, 3), z + MOUTH_Z)


H = {h[0]: h for h in HATCHES}
mh, mo, mg, ms = (_mouth(H[k]) for k in ('HALL', 'OLD_STATION', 'GENERATOR', 'SIGNALS'))
ph, po, pg, ps = (_pocket(H[k]) for k in ('HALL', 'OLD_STATION', 'GENERATOR', 'SIGNALS'))

# (from, to, points, tail index, head index): the tail is the point of this tube up to which a ride that goes on into the NEXT tube flies; the head is the
# point from which a ride that comes from the PREVIOUS tube flies on
TUBES = [
    ('HALL', 'OLD_STATION', [
        mh, ph, (ph[0], ph[1], Z_HALL),                         # mouth, pocket, up behind the east wall
        (1308, 4156, Z_HALL),                                   # south in the void, to the lane that crosses the east wall clear of the announcer's window
        (680, 4156, Z_HALL), (680, 4040, Z_HALL),               # west along the hall ceiling, the S bend onto the lane between the spine piers and the columns
        (-1880, 4040, Z_HALL),                                  # the whole hall, then above the arcade's ceiling
        (-1880, 2904, Z_HALL), (-1880, 2904, Z_PB),             # south over the stair, down in the void south of it
        (-2508, 2904, Z_PB),                                    # west through the east wall, along the old station's ceiling
        (po[0], 2904, Z_PB), (po[0], po[1], Z_PB),              # (same point) south along its ceiling, through the wall, behind it
        (po[0], po[1], po[2]), mo,                              # down the pocket, mouth
    ], (-1880, 2904, Z_HALL), (1308, 4156, Z_HALL)),
    ('OLD_STATION', 'GENERATOR', [
        mo, po, (po[0], po[1], Z_PB), (po[0], 2904, Z_PB),      # mouth, pocket, up, north along the ceiling
        (-1880, 2904, Z_PB), (-1880, 2904, Z_HIGH),             # east, up in the void (over the escalator hall)
        (2200, 2904, Z_HIGH), (2200, 2704, Z_HIGH),             # east over the map, the jog onto the generator lane
        (2488, 2704, Z_HIGH), (2488, 2704, Z_GEN),              # (the jog is a leg: points below are the corners) down west of the generator room
        (pg[0], 2704, Z_GEN), (pg[0], pg[1], Z_GEN),            # east through its west wall along the ceiling, south to the pocket
        (pg[0], pg[1], pg[2]), mg,
    ], (2488, 2704, Z_GEN), (-1880, 2904, Z_HIGH)),
    ('GENERATOR', 'SIGNALS', [
        mg, pg, (pg[0], pg[1], Z_GEN), (pg[0], 2704, Z_GEN),    # mouth, pocket, up, north along the lane (the pipes the other tube arrives by)
        (2488, 2704, Z_GEN), (2488, 2704, Z_HIGH),              # west through its west wall, up, S-X: north OVER the staff stair (at Z_GEN the leg crossed its flight 96 above the treads)
        (2488, ps[1], Z_HIGH), (2488, ps[1], Z_GEN),            # and down again in the void north of the Exchange
        (ps[0], ps[1], Z_GEN), (ps[0], ps[1], ps[2]), ms,       # east behind the control room, down the pocket, mouth
    ], (ps[0], ps[1], Z_GEN), (2488, 2704, Z_GEN)),
    ('SIGNALS', 'HALL', [
        ms, ps, (ps[0], ps[1], Z_CTL),                          # mouth, pocket, up to the control room's ceiling height
        (ps[0], 3940, Z_CTL), (2436, 3940, Z_CTL),              # south through the north wall, west along the control room's ceiling, through its west wall
        (2436, 3940, Z_HALL), (ph[0], 3940, Z_HALL),            # up in the void, west to behind the hall
        (ph[0], ph[1], Z_HALL), (ph[0], ph[1], ph[2]), mh,      # north to the hall's pocket, down it, mouth
    ], (ph[0], 3940, Z_HALL), (ps[0], ps[1], Z_CTL)),
]
# the S bend and the points the lists repeat are removed: consecutive duplicates and collinear points are not corners
def _clean(pts):
    out = []
    for p in pts:
        p = tuple(float(v) for v in p)
        if out and out[-1] == p:
            continue
        out.append(p)
    return out


def _fix_tubes():
    fixed = []
    for a, b, pts, tail, head in TUBES:
        tp, hp = tuple(float(v) for v in tail), tuple(float(v) for v in head)
        c = _clean(pts)
        fixed.append((a, b, c, c.index(tp), c.index(hp)))
    return fixed


TUBES = _fix_tubes()


def length(points):
    return sum(sum((b[i] - a[i]) ** 2 for i in range(3)) ** 0.5 for a, b in zip(points, points[1:]))


def legs(points):
    return list(zip(points, points[1:]))


def axis_of(a, b):
    """0, 1, 2 for a leg along x, y, z; -1 for no length; None for a leg that is not axis aligned"""
    d = [i for i in range(3) if abs(a[i] - b[i]) > 1e-6]
    if not d:
        return -1
    return d[0] if len(d) == 1 else None


def ring(tubes=None):
    return [t[0] for t in (tubes or TUBES)]


def chain(first, count, draw=False, tubes=None):
    """the points of a ride of `count` segments from hatch `first` (BLOW; DRAW goes round the other way), joined at the junctions: the ride leaves the
    tube it flies at its tail (or head, seen from the other side) and goes on from the head (tail) of the next: no stop at the intermediate hatch"""
    tubes = tubes or TUBES
    out = []
    here = first
    for _ in range(count):
        if not draw:
            t = next(x for x in tubes if x[0] == here)
            pts, lo, hi = list(t[2]), t[3], t[4]            # keep up to `tail` of this one when it is left; start at `head` when it is entered
            here = t[1]
            enter, leave = hi, lo
        else:
            t = next(x for x in tubes if x[1] == here)
            pts = list(reversed(t[2]))
            n = len(pts)
            enter, leave = n - 1 - t[3], n - 1 - t[4]
            here = t[0]
        if out:
            tail_pts = pts[enter:]
            if tail_pts[0] == out[prev_leave]:
                tail_pts = tail_pts[1:]
            out = out[:prev_leave + 1] + tail_pts
        else:
            out = pts
        prev_leave = len(out) - (len(pts) - leave)      # the position of this tube's leave point inside `out`
    return out


def chain_ok(first, count, draw=False, tubes=None):
    pts = chain(first, count, draw, tubes)
    bad = [i for i, (a, b) in enumerate(legs(pts)) if axis_of(a, b) is None]
    return not bad, pts


# ------------------------------------------------------------------------------------------------------------- rooms (the air a pipe may not cross)
# name: (x0, y0, x1, y1, floor, ceiling, hangs): hangs False = no pipe at all (a sloped ceiling, a room nobody passes)
AIR = {
    'fare_hall': (-1200, 3200, 984, 4584, 0, 316, True),
    'arcade': (-2984, 3752, -1216, 4300, 0, 244, True),
    'platform_b': (-3800, 2600, -2064, 3400, -384, 64, True),                 # the Parlour (its ceiling is 64: the pipe hangs at z -73 on iron straps)
    'generator': (2600, 2400, 3800, 3184, -320, 32, True),
    'control': (2600, 3200, 3600, 4000, -320, -32, True),
    'escalator_hall': (-800, 2400, -200, 3200, -345, 342, False),
    # stair_b: its ceiling climbs with the steps (head 288 over the nosing): one box per 64 units of x, the ceiling of its east end
    **{'stair_b_%d' % k: (-2064 + 64 * k, 3104, -2000 + 64 * k, 3400, -400, min(288.0, -96.0 + (-2000 + 64 * k + 2032) / 2.0), False) for k in range(0, 13)},
    'stair_b_top': (-1264, 3104, -1216, 3400, -400, 288, False),
    'platform_a': (-2400, 1200, 2400, 2400, -400, 16, False),
    'corridor_a': (2416, 1680, 3200, 1920, -320, -96, False),
    'corridor_b': (2960, 1920, 3200, 2384, -320, -96, False),
    'recess': (2400, 1216, 3000, 1584, -384, -128, False),
    'tunnel_a': (-3600, 1216, -2416, 1584, -384, -96, False),
    'tunnel_b': (-3600, 1584, -3216, 2584, -384, -96, False),
}
TOP_GAP = 8.0           # the pipe's top is at least this far under the ceiling of a room it hangs in
MIN_CLEAR = 200.0       # its bottom is at least this far above the floor


def volume(a, b):
    lo = [min(a[i], b[i]) - R for i in range(3)]
    hi = [max(a[i], b[i]) + R for i in range(3)]
    return lo, hi


def room_hits(lo, hi, air=None):
    out = []
    for n, (x0, y0, x1, y1, f, c, hangs) in (air or AIR).items():
        if hi[0] > x0 + 0.5 and lo[0] < x1 - 0.5 and hi[1] > y0 + 0.5 and lo[1] < y1 - 0.5 and hi[2] > f + 0.5 and lo[2] < c - 0.5:
            out.append(n)
    return out


def check(tubes, hatches, air=None):
    """the rules; returns the list of faults. hatches: {id: (x, y, z, yaw)} markers (wall face points)"""
    bad = []
    names = ring(tubes)
    if sorted(names) != sorted(hatches):
        return ['tube sources %s are not the hatches %s' % (names, sorted(hatches))]
    air = air or AIR
    for k, (a, b, pts, tail, head) in enumerate(tubes):
        tag = '%s>%s' % (a, b)
        if b != names[(k + 1) % len(names)]:
            bad.append('%s: not the next hatch of the ring' % tag)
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
            hx, hy, hz, yaw = hatches[hid]
            if abs(end[0] - hx) > 0.01 or abs(end[1] - hy) > 0.01 or abs((end[2] - hz) - MOUTH_Z) > 0.01:
                bad.append('%s: the end at %s is not the mouth (marker + 52 up) of %s at %s' % (tag, end, hid, (hx, hy, hz)))
        # the first and last leg are the pockets: straight back into the wall for POCKET units
        for (p, q), hid in ((ls[0], a), (ls[-1], b)):
            hx, hy, hz, yaw = hatches[hid]
            d = min(math.dist(p, (hx, hy, hz + MOUTH_Z)), math.dist(q, (hx, hy, hz + MOUTH_Z)))
            far = max(math.dist(p, (hx, hy, hz + MOUTH_Z)), math.dist(q, (hx, hy, hz + MOUTH_Z)))
            if abs(d) > 0.01 or abs(far - POCKET) > 0.01:
                bad.append('%s: the pocket leg of %s is %s long (want %s)' % (tag, hid, round(far, 1), POCKET))
        # the pipe against the rooms (the pocket legs end 10 behind the wall face: a leg of the pocket stays out of the room)
        for i, (p, q) in enumerate(ls):
            lo, hi = volume(p, q)
            if i in (0, len(ls) - 1):
                f = hatches[a if i == 0 else b]
                fx, fy = math.cos(math.radians(f[3])), math.sin(math.radians(f[3]))
                # the volume of a pocket leg starts BEHIND the face
                m = (f[0] - fx * BEHIND, f[1] - fy * BEHIND, f[2] + MOUTH_Z)
                far = q if i == 0 else p
                lo, hi = volume(m, far)
                ax_ = axis_of(m, far)
                if ax_ is None or ax_ < 0:
                    continue
                lo[ax_], hi[ax_] = min(m[ax_], far[ax_]), max(m[ax_], far[ax_])     # the pocket pipe ends where its piece ends
            for n in room_hits(lo, hi, air):
                x0, y0, x1, y1, fl, ce, hangs = air[n]
                if not hangs:
                    bad.append('%s: leg %s to %s runs through %s (no pipe may)' % (tag, p, q, n))
                    continue
                if hi[2] > ce - TOP_GAP + 0.01:
                    bad.append('%s: leg %s to %s in %s: top %.1f is under %s from the ceiling %s' % (tag, p, q, n, hi[2], TOP_GAP, ce))
                if lo[2] < fl + MIN_CLEAR - 0.01:
                    bad.append('%s: leg %s to %s in %s: bottom %.1f is less than %s above the floor' % (tag, p, q, n, lo[2], MIN_CLEAR))
    for hid, (x, y, z, yaw) in hatches.items():
        ok = [n for n in ('fare_hall', 'platform_b', 'generator', 'control') if False]
    for first in names:
        for count in (2, 3):
            for draw in (False, True):
                ok, pts = chain_ok(first, count, draw, tubes)
                if not ok:
                    bad.append('chain %s x%d%s is not axis aligned at a junction' % (first, count, ' draw' if draw else ''))
    return bad


# ------------------------------------------------------------------------------------------------------------- the static pieces
def _mat(pitch, yaw, roll):
    p, y, r = (math.radians(v) for v in (pitch, yaw, roll))
    sp, cp, sy, cy, sr, cr = math.sin(p), math.cos(p), math.sin(y), math.cos(y), math.sin(r), math.cos(r)
    fwd = (cp * cy, cp * sy, -sp)
    right = (-sr * sp * cy + cr * sy, -sr * sp * sy - cr * cy, -sr * cp)
    up = (cr * sp * cy + sr * sy, cr * sp * sy - sr * cy, cr * cp)
    left = tuple(-v for v in right)
    return fwd, left, up


def _near(a, b):
    return all(abs(x - y) < 1e-6 for x, y in zip(a, b))


def elbow_angles(u, v):
    """angles (pitch, yaw, roll) of an elbow whose arms point toward unit vectors u and v from its corner. The model's arms are -X and +Y"""
    for pitch in (0, 90, 180, 270):
        for yaw in (0, 90, 180, 270):
            for roll in (0, 90, 180, 270):
                f, l, up = _mat(pitch, yaw, roll)
                if _near(tuple(-c for c in f), u) and _near(l, v):
                    return pitch, yaw, roll
    raise ValueError('no elbow angles for %s %s' % (u, v))


def straight_angles(axis):
    return {0: (0, 0, 0), 1: (0, 90, 0), 2: (90, 0, 0)}[axis]


def _unit(a, b):
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(c * c for c in d))
    return tuple(round(c / n, 6) + 0.0 for c in d)


def leg_pieces(p, q, ends):
    """straight pieces of the leg p to q. ends = (kind at p, kind at q), 'elbow' (stub 58 from the corner) or 'mouth' (the pipe ends BEHIND the face: the
    leg's end point is the pocket corner, the other end is the mouth: the pipe ends BEHIND units from it). Pieces are 256 long, from the end given first
    in `ends` order of preference; the last one is shifted back to fit (it overlaps its neighbour). -> list of (centre, axis) and the overlap range"""
    ax = axis_of(p, q)
    d = [q[i] - p[i] for i in range(3)][ax]
    sgn = 1 if d > 0 else -1
    s_p = (STUB if ends[0] == 'elbow' else (BEHIND if ends[0] == 'mouth' else 0))
    s_q = (STUB if ends[1] == 'elbow' else (BEHIND if ends[1] == 'mouth' else 0))
    a0, a1 = p[ax] + sgn * s_p, q[ax] - sgn * s_q          # the straight span from a0 to a1 along the axis
    span = abs(a1 - a0)
    n = int(math.ceil(span / (2 * HALF) - 1e-6)) if span > 1e-6 else 0
    return ax, sgn, a0, a1, n


def pieces(tubes, air=None):
    """the static rows of the whole network: [(model, (x, y, z), (pitch, yaw, roll), tube tag)], deduplicated; plus the faults found while laying them"""
    air = air or AIR
    rows, seen, faults = [], set(), []
    stat = {'plain': 0, 'window': 0, 'elbow': 0}
    for a, b, pts, tail, head in tubes:
        tag = '%s>%s' % (a, b)
        for i in range(1, len(pts) - 1):                    # elbows
            u, v = _unit(pts[i], pts[i - 1]), _unit(pts[i], pts[i + 1])
            ang = elbow_angles(u, v)
            key = ('e', tuple(round(c, 1) for c in pts[i]), ang)
            if key not in seen:
                seen.add(key)
                rows.append(('iwz_post_tube_elbow', pts[i], ang, tag))
                stat['elbow'] += 1
        ls = legs(pts)
        for i, (p, q) in enumerate(ls):
            ends = ['elbow', 'elbow']
            if i == 0:
                ends[0] = 'mouth'
            if i == len(ls) - 1:
                ends[1] = 'mouth'
            # a pocket leg: the mouth end is the face point itself, the pipe starts BEHIND the face (BEHIND units further along the leg)
            best = None
            for order in (0, 1):
                pp, qq, ee = (p, q, ends) if order == 0 else (q, p, ends[::-1])
                ax, sgn, a0, a1, n = leg_pieces(pp, qq, ee)
                if n == 0:
                    best = (order, [], None)
                    break
                cs = []
                for k in range(n):
                    start = a0 + sgn * (HALF * 2) * k
                    if k == n - 1 and abs(a1 - start) < 2 * HALF - 1e-6:
                        start = a1 - sgn * 2 * HALF                 # the last piece is shifted back: it overlaps its neighbour
                    cs.append(start + sgn * HALF)
                over = None
                if n > 1:
                    last_lo, last_hi = sorted((cs[-1] - HALF, cs[-1] + HALF))
                    prev_lo, prev_hi = sorted((cs[-2] - HALF, cs[-2] + HALF))
                    lo_o, hi_o = max(last_lo, prev_lo), min(last_hi, prev_hi)
                    if hi_o - lo_o > 0.5:
                        over = (lo_o, hi_o)
                hidden = True
                if over:
                    c0 = list(pp)
                    c0[ax] = over[0]
                    c1 = list(pp)
                    c1[ax] = over[1]
                    lo, hi = volume(c0, c1)
                    lo[ax], hi[ax] = over[0], over[1]               # along the axis the pipe ends where its piece ends
                    hidden = not room_hits(lo, hi, air)
                cand = (order, [(c, ax) for c in cs], over)
                if hidden:
                    best = cand
                    break
                best = best or cand
                faults.append('%s: leg %s to %s overlaps its pieces in a room' % (tag, p, q)) if order == 1 else None
            order, cl, over = best
            pp = p if order == 0 else q
            if order == 1 and over is None:
                pass
            for c, ax in cl:
                pos = list(pp)
                pos[ax] = c
                lo, hi = volume(pos, pos)
                lo[ax], hi[ax] = c - HALF, c + HALF
                inroom = room_hits(lo, hi, air)
                model = 'iwz_post_tube_window_256' if inroom else 'iwz_post_tube_256'
                ang = straight_angles(ax)
                if inroom and ax in (0, 1):
                    ang = (ang[0], ang[1], -90)           # CP4: the window on the underside, so a rider's capsule is seen from the room's floor (the +Y side of the model turns down)
                key = (model, tuple(round(v, 1) for v in pos), ang)
                if key not in seen:
                    seen.add(key)
                    rows.append((model, tuple(pos), ang, tag))
                    stat['window' if inroom else 'plain'] += 1
    return rows, stat, faults


def hatch_rows():
    return list(HATCHES)


# ------------------------------------------------------------------------------------------------------------- markers and the layout
def marker_rows(tubes=None, zone_of=None):
    rows = []
    for a, b, pts, tail, head in (tubes or TUBES):
        for i, p in enumerate(pts):
            rows.append({'kind': 'post_tube', 'id': '%s>%s' % (a, b), 'zone': (zone_of or {}).get(a, ''), 'origin': list(p),
                         'yaw': 1 if i == tail else (2 if i == head else 0)})
    return rows


def hatches_of(layout):
    return {m['id']: tuple(m['origin']) + (m['yaw'],) for m in layout['markers'] if m['kind'] == 'hatch'}


def hatch_markers():
    return [{'kind': 'hatch', 'id': i_, 'zone': z_, 'origin': list(o_), 'yaw': y_} for i_, z_, o_, y_ in HATCHES] + \
           [{'kind': 'post_lever', 'id': LEVER[0], 'zone': LEVER[1], 'origin': list(LEVER[2]), 'yaw': LEVER[3]}]


def main(argv):
    if len(argv) < 2 or argv[1] not in ('check', 'inject', 'rows'):
        print(__doc__)
        return 2
    if argv[1] == 'rows':
        rows, stat, faults = pieces(TUBES)
        print(stat, 'rows', len(rows), 'lengths', [round(length(t[2])) for t in TUBES])
        for f in faults:
            print('FAULT', f)
        return 1 if faults else 0
    path = argv[2]
    if argv[1] == 'inject':
        path = os.path.join(path, 'layout.json')
    lay = json.load(open(path))
    hs = hatches_of(lay)
    bad = check(TUBES, hs)
    for b in bad:
        print('FAULT', b)
    if bad:
        return 1
    if argv[1] == 'inject':
        zone_of = {m['id']: m['zone'] for m in lay['markers'] if m['kind'] == 'hatch'}
        lay['markers'] = [m for m in lay['markers'] if m['kind'] != 'post_tube'] + marker_rows(TUBES, zone_of)
        json.dump(lay, open(path, 'w'), indent=1)
        print('injected into %s' % path)
    else:
        print('ok: %d tubes, lengths %s' % (len(TUBES), [round(length(t[2])) for t in TUBES]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
