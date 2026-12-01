"""Charts nobody can see: usage python lm_hidden.py <emit folder> <out.json>. A ray from every chart along its normal: buried = hits the back
face of another chart (the face looks into solid material), covered = hits a front face within 8 units, void = hits nothing,
open = the rest. Counts charts, texels and padded atlas texels, by material and by 1600-unit cell. Measurement only."""
import sys, json, collections, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import lmbake as L, rt
emit = sys.argv[1]; out = sys.argv[2]
w = L.read_world(emit + '/world.bin')
charts, front = L.build_charts(w, 8.0)
pos = w['verts']['pos'].astype(np.float64)
tri = [(a, b, c) for ch in charts for a, b, c in ch['tris']]
owner = np.array([ci for ci, ch in enumerate(charts) for _ in ch['tris']])
tri = np.array(tri)
v0, v1, v2 = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
sc = rt.Scene(v0, v1, v2); A = sc.args()
n_t = np.cross(v1 - v0, v2 - v0); n_t /= np.maximum(np.linalg.norm(n_t, axis=1, keepdims=True), 1e-12)
first = {}
for k, ci in enumerate(owner): first.setdefault(ci, k)
cat = []
for ci, ch in enumerate(charts):
    k = first[ci]
    c = (v0[k] + v1[k] + v2[k]) / 3
    nrm = ch['n'] / np.linalg.norm(ch['n'])
    best = None
    # chart normal orientation vs triangle winding
    sgn = 1.0 if n_t[k] @ nrm >= 0 else -1.0
    o = c + nrm * 0.5
    t, ti, u, v = rt.trace(o, nrm, 1e6, False, *A)
    if ti < 0: cat.append('void')
    else:
        hn = n_t[ti] * (1.0 if n_t[ti] @ nrm <= 0 else -1.0)
        back = (n_t[ti] @ nrm) > 0 and True
        # ray travelling along nrm hits a triangle: if the triangle faces away from us (its geometric normal along ray) it is a back face
        # but winding may be flipped per chart: use the hit chart's own normal
        hc = charts[owner[ti]]['n']; front_hit = (hc @ nrm) < 0
        cat.append('buried' if (not front_hit) else ('covered' if t < 8 else 'open'))
cat = np.array(cat)
texels = np.array([ch['ns'] * ch['nr'] for ch in charts])
a4 = lambda x: (x + 3) & ~3
def cp(ch):
    p = lambda n: 2 if a4(n + 4) == a4(n + 2) else 1
    return a4(ch['ns'] + 2 * p(ch['ns'])) * a4(ch['nr'] + 2 * p(ch['nr']))
pad = np.array([cp(ch) for ch in charts])
res = {'emit': emit, 'charts': len(charts), 'padded': int(pad.sum()), 'texels': int(texels.sum())}
for k in ('buried', 'covered', 'open', 'void'):
    m = cat == k
    res[k] = {'charts': int(m.sum()), 'texels': int(texels[m].sum()), 'padded': int(pad[m].sum())}
mats = w['materials']
bym = collections.defaultdict(lambda: [0, 0])
byz = collections.defaultdict(lambda: [0, 0])
for ci, ch in enumerate(charts):
    if cat[ci] in ('buried', 'covered', 'void'):
        m = mats[ch['mat']]; bym[(cat[ci], m)][0] += 1; bym[(cat[ci], m)][1] += int(pad[ci])
        P = pos[ch['verts']].mean(0); cell = (int(P[0] // 1600), int(P[1] // 1600))
        byz[(cat[ci], cell)][0] += 1; byz[(cat[ci], cell)][1] += int(pad[ci])
res['by_material_top'] = [[list(k), v] for k, v in sorted(bym.items(), key=lambda kv: -kv[1][1])[:15]]
res['by_cell1600_top'] = [[list(k), v] for k, v in sorted(byz.items(), key=lambda kv: -kv[1][1])[:15]]
# orientation split of void charts: normal z
nz = np.array([ch['n'][2] for ch in charts])
for name, m in (('void_up', (cat == 'void') & (nz > 0.7)), ('void_down', (cat == 'void') & (nz < -0.7)), ('void_side', (cat == 'void') & (abs(nz) <= 0.7)),
                ('buried_up', (cat == 'buried') & (nz > 0.7)), ('buried_down', (cat == 'buried') & (nz < -0.7)), ('buried_side', (cat == 'buried') & (abs(nz) <= 0.7))):
    res[name] = {'charts': int(m.sum()), 'padded': int(pad[m].sum())}
json.dump(res, open(out, 'w'), indent=1, default=str)
print(json.dumps({k: res[k] for k in res if not k.startswith('by_')}, default=str))
