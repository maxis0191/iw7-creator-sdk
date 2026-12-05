"""integ19: stock target from the 10 stock anchor frames of review_map4 (key origin 'stock'): pooled and per-frame luma stats (0.2126R+0.7152G+0.0722B, 8-bit /255)."""
import sys, json
sys.path.insert(0, 'C:/studio-data/sz/film/station/integ18/proof')
import numpy as np
from PIL import Image
import exposure as E
K = json.load(open('C:/studio-data/sz/film/control/r2/review_map4_key/key.json'))
base = 'C:/studio-data/sz/film/'
fr = [(f, base + v['source']) for f, v in sorted(K.items()) if v['origin'] == 'stock']
h = np.zeros(E.NB + 1); per = {}
for f, p in fr:
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float64) / 255
    y = a @ E.W
    hh = np.bincount(np.rint(y.ravel() * E.NB).astype(int), minlength=E.NB + 1)
    h += hh; per[f] = (a.shape[:2], E.stats(hh))
for f, (sh, s) in per.items(): print(f, sh, ' '.join('%.4f' % v for v in s))
pool = E.stats(h)
print('POOLED p5 %.4f p50 %.4f p95 %.4f <0.03 %.2f%% >0.95 %.3f%%' % (pool[0], pool[1], pool[2], pool[3] * 100, pool[4] * 100))
p5 = [s[0] for _, s in per.values()]; p50 = [s[1] for _, s in per.values()]
print('per-frame p50 range %.3f-%.3f p5 range %.3f-%.3f' % (min(p50), max(p50), min(p5), max(p5)))
np.save('stock_hist.npy', h)
json.dump({'pooled': pool, 'per': {f: s for f, (_, s) in per.items()}}, open('stock_target.json', 'w'), indent=1)
