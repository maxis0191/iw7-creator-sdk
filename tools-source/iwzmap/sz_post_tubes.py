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
# P3 (2 Dec 2026): the bible's four hatches (03-TRANSPORT section 3), ring order on BLOW PLAZA, EXCHANGE, BARN, PARLOUR; positions and reasons in redesign/P3-POST.md
HATCHES = [
    ('PLAZA', 'cordon', (1905, 4600, 192), 90),                  # the Cordon: the Police Post's facade (outer face y 4600) east of D2's hoist, inside Lodestar's third decontamination tent (north_cordon.hoist_tent); pocket back through the facade into the post's roof void (above its drop ceiling 168)
    ('EXCHANGE', 'exchange', (3320, 4000, -320), 270),           # Lodestar Exchange: the north wall at the end of relay aisle A, between racks 0 and 1 (x 3320, where S-X put it); pocket north in the void
    ('BARN', 'car_barn', (3516, 1700, -320), 0),                 # Car Barn: the west wall (inner face x 3516), the bay between D13 (y 1240..1560) and the brick pier at y 1810, clear of the lathe bay (y 1886..1954); pocket west in the void north of the tunnel
    ('PARLOUR', 'parlour', (-2508, 2600, -384), 90),             # the Parlour: the south wall at x -2508, where S-W dressed it (beacon, hangers), facing the dispatch desk island across the room; pocket south in the void east of the Boneyard camp
]
LEVER = ('BELLOWS', 'vault', (-4250, 2400, -384), 90)           # the Bellows Vault's south wall (west section, W1-WEST.md), facing north into the hall

ZD = -464.0             # the deep lane: under every floor of the map (the lowest wall footing outside the Sump is -408; the Sump's own footprint is never crossed)


def _mouth(h):
    return (h[2][0], h[2][1], h[2][2] + MOUTH_Z)


def _pocket(h):
    x, y, z = h[2]
    f = (math.cos(math.radians(h[3])), math.sin(math.radians(h[3])))
    return (round(x - f[0] * POCKET, 3), round(y - f[1] * POCKET, 3), z + MOUTH_Z)


H = {h[0]: h for h in HATCHES}
mp, me, mb, mr = (_mouth(H[k]) for k in ('PLAZA', 'EXCHANGE', 'BARN', 'PARLOUR'))
pp, pe, pb, pr = (_pocket(H[k]) for k in ('PLAZA', 'EXCHANGE', 'BARN', 'PARLOUR'))
Z_PL = pp[2]            # the Plaza pocket's height (244): the tube lies in the Police Post's roof void, over its drop ceiling
X_E = 2300.0            # the lane east of the Police Post (its east wall is x 2184..2200) and north of the staff stair
X_N = 3576.0            # the deep lane north-south under the Exchange, the Converter Hall and the Car Barn

# (from, to, points, tail point, head point): the tail is the point of this tube up to which a ride that goes on into the NEXT tube flies; the head is the
# point from which a ride that comes from the PREVIOUS tube flies on. Every pipe of every tube is hidden: in the void behind walls, over a drop ceiling, or
# under every floor of the map (the deep lane ZD). The rooms they may never touch are AIR below (checked at generation and by the tests).
TUBES = [
    ('PLAZA', 'EXCHANGE', [
        mp, pp, (X_E, pp[1], Z_PL),                             # mouth, pocket (back through the facade into the post's roof void), east through the post's east wall
        (X_E, 4500.0, Z_PL), (pe[0], 4500.0, Z_PL),             # north in the void, east to the Exchange's lane
        (pe[0], pe[1], Z_PL), pe, me,                          # south, down to the pocket, mouth
    ], pe, (X_E, pp[1], Z_PL)),
    ('EXCHANGE', 'BARN', [
        me, pe, (pe[0], pe[1], ZD),                             # mouth, pocket, down to the deep lane
        (X_N, pe[1], ZD), (X_N, pb[1], ZD),                     # east, south under the Exchange, the Converter Hall and the Car Barn
        (pb[0], pb[1], ZD), pb, mb,                             # west under the void north of the tunnel, up to the pocket, mouth
    ], (pb[0], pb[1], ZD), pe),
    ('BARN', 'PARLOUR', [
        mb, pb, (pb[0], pb[1], ZD),                             # mouth, pocket, down
        (pr[0], pb[1], ZD), (pr[0], pr[1], ZD),                 # the whole way west under platform A, then north
        pr, mr,                                                 # up the pocket, mouth
    ], (pr[0], pr[1], ZD), (pb[0], pb[1], ZD)),
    ('PARLOUR', 'PLAZA', [
        mr, pr, (pr[0], pr[1], ZD),                             # mouth, pocket, down
        (X_E, pr[1], ZD), (X_E, pp[1], ZD),                     # east under platform A and the cabin, north under the staff stair
        (X_E, pp[1], Z_PL), pp, mp,                             # up in the void east of the Police Post, west through its east wall, mouth
    ], (X_E, pp[1], Z_PL), (pr[0], pr[1], ZD)),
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
# name: (x0, y0, x1, y1, floor, ceiling, hangs). P3: every pipe is hidden, so hangs is False everywhere: a pipe that touches the air of any room is a fault.
# The boxes are the rooms' inner air from the section modules (redesign/P3-POST.md lists the source of each), walls included on the outside only.
# A room with a drop ceiling (the Police Post) counts only up to the drop ceiling: the roof void over it is where the Plaza pocket lies.
AIR = {
    'fare_hall': (-1200, 3200, 1000, 4584, 0, 340, False),                    # Fare Hall and annex
    'arcade': (-3000, 3736, -1200, 4600, -16, 270, False),                    # Underpass Arcade with its five shop bays
    'shelter7': (-3800, 3700, -3000, 4700, -112, 134, False),
    'police_post': (1000, 3600, 2200, 4584, 0, 168, False),                   # up to the drop ceiling (168)
    'police_vestibule': (1361, 4392, 1700, 4584, 0, 256, False),              # D2's vestibule keeps the full 256
    'cordon': (-1400, 4600, 2200, 5800, 192, 900, False),                     # the plaza and the street, open to the sky (the ground under it is solid)
    'cordon_d1': (-304, 4600, 112, 5056, 0, 192, False),                      # the entrance stair's trench
    'cordon_d2': (1400, 4600, 1592, 5056, 0, 192, False),                     # the hoist stair's trench
    'escalator_hall': (-800, 2400, -200, 3200, -345, 342, False),
    'breach': (-2064, 3000, -1216, 3400, -400, 304, False),
    'parlour': (-3800, 2600, -2064, 3400, -384, 64, False),
    'vault': (-5000, 2400, -3800, 3600, -400, 270, False),
    'boneyard_camp': (-3800, 1584, -3000, 2584, -384, -40, False),
    'boneyard_elbow': (-3600, 1216, -3000, 1584, -384, -40, False),
    'boneyard_strip': (-3000, 1216, -2416, 1584, -384, -100, False),
    'platform_a': (-2400, 1200, 2400, 2400, -400, 16, False),
    'tunnel_e': (2400, 1200, 3520, 1600, -400, -80, False),
    'signal_cabin': (2400, 1696, 3000, 2400, -336, 48, False),
    'converter_hall': (3008, 2216, 4200, 3184, -336, 48, False),
    'exchange': (3000, 3200, 4200, 4000, -336, -18, False),
    'staff_stair': (2200, 3684, 3000, 4000, -336, 224, False),
    'car_barn': (3516, 816, 5284, 2184, -408, 160, False),
    'sump': (3500, -416, 4704, 816, -472, -40, False),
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
