r"""xsurface_drop: make chosen triangles of an .xsb (XModelSurfs dump) degenerate, by a byte patch.

A dropped triangle has its 3 indices rewritten to its first index, so every count, size and offset of the file stays the
same and the renderer draws nothing for it (zero area). Used to make the open-end variants of the T7 subway car
(station_zero/film/train_open.py); reusable for any dump model: select by surface index and a centroid predicate.

    surfaces(path)                       -> [{'verts': [(x,y,z)..], 'tris': [(a,b,c)..], 'tri_off': <byte offset of the index array>}]
    drop_triangles(data, picks)          -> patched bytes ; picks = {surface index: [triangle index..]}
    select(surf, where)                  -> triangle indices of a surface whose centroid satisfies `where` ('x>0', 'y<-5', 'all')
    live_triangles(surf)                 -> non-degenerate triangle count
"""
import os
import re
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'catalog'))
import ztdump  # noqa: E402


class _Recording(ztdump.Reader):
    """a Reader that remembers where each array's bytes start (offset, element size, count)"""
    spans = []

    def array(self, elem_size):
        t_pos = self.p
        n, b = super().array(elem_size)
        if n > 0:
            _Recording.spans.append((self.p - len(b), elem_size, n))
        return n, b


def surfaces(data_or_path):
    path = data_or_path if isinstance(data_or_path, str) else None
    if path is None:
        import tempfile
        fd, path = tempfile.mkstemp(suffix='.xsb')
        os.write(fd, data_or_path)
        os.close(fd)
    _Recording.spans = []
    orig = ztdump.Reader
    ztdump.Reader = _Recording
    try:
        info = ztdump.read_xsurfs(path, want_verts=True)
    finally:
        ztdump.Reader = orig
    d = open(path, 'rb').read()
    spans = list(_Recording.spans)
    if not isinstance(data_or_path, str):
        os.remove(path)
    # per surface the reader calls array(32) (vertices) then array(6) (triangles): pair them in order
    out, k = [], 0
    for si, s in enumerate(info['surfaces']):
        while k < len(spans) and spans[k][1] != 32:
            k += 1
        voff, _, vn = spans[k]
        k += 1
        toff, tsz, tn = spans[k]
        if tsz != 6 or tn != s['tris'] or vn != s['verts']:
            raise ValueError('surface %d: array layout does not match the header (%s %s)' % (si, spans[k - 1], spans[k]))
        k += 1
        tris = [struct.unpack_from('<3H', d, toff + 6 * i) for i in range(tn)]
        out.append({'verts': info['vertexLists'][si], 'tris': tris, 'tri_off': toff})
    return out


def live_triangles(surf):
    return sum(1 for a, b, c in surf['tris'] if not (a == b == c))


def centroid(surf, t):
    v = [surf['verts'][i] for i in t]
    return tuple(sum(p[k] for p in v) / 3.0 for k in range(3))


def select(surf, where='all'):
    """triangle indices (live ones only) whose centroid matches `where`: 'all' or '<x|y|z><|>[=]<number>'"""
    if where == 'all':
        test = lambda c: True
    else:
        m = re.match(r'^([xyz])\s*(<=|>=|<|>)\s*(-?[0-9.]+)$', where.strip())
        if not m:
            raise ValueError('bad where: %r' % where)
        ax, op, val = 'xyz'.index(m.group(1)), m.group(2), float(m.group(3))
        test = {'<': lambda c: c[ax] < val, '>': lambda c: c[ax] > val,
                '<=': lambda c: c[ax] <= val, '>=': lambda c: c[ax] >= val}[op]
    return [i for i, t in enumerate(surf['tris']) if not (t[0] == t[1] == t[2]) and test(centroid(surf, t))]


def drop_triangles(data, picks):
    """data: the .xsb bytes; picks: {surface index: [triangle index]} -> patched bytes (same length)"""
    surfs = surfaces(data)
    b = bytearray(data)
    for si, tis in picks.items():
        s = surfs[si]
        for ti in tis:
            a = s['tris'][ti][0]
            struct.pack_into('<3H', b, s['tri_off'] + 6 * ti, a, a, a)
    assert len(b) == len(data)
    return bytes(b)
