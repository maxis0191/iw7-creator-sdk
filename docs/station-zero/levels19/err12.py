"""integ19: error bar of the model from integ12: predicted (k applied on integ11 frames) vs measured integ12; and effective stops (k_eff giving the measured p50) / applied k per zone."""
import sys, json, numpy as np
sys.path.insert(0, 'C:/studio-data/sz/film/station/integ18/proof')
import exposure as E
J = json.load(open('C:/studio-data/sz/film/station/integ12/proof/exposure_integ12.json'))
rows = []
for z, r in J.items():
    k = r['applied_k']
    if abs(k) < 1e-9: continue
    h, _ = E.hist('C:/studio-data/sz/film/station/integ11/frames/' + z)
    pred = E.stats(h, E.shifted(k)); m = r['s12']
    ks = np.arange(-6, 6, 0.0625); st = [E.stats(h, E.shifted(x)) for x in ks]
    keff = ks[int(np.argmin([abs(s[1] - m[1]) for s in st]))]
    rows.append((z, k, pred, m, keff))
    print('%-15s k %+.3f  p50 pred %.3f meas %.3f (x%.2f)  p5 pred %.3f meas %.3f (x%.2f)  k_eff(p50) %+.2f ratio %.2f' % (z, k, pred[1], m[1], m[1]/pred[1], pred[0], m[0], m[0]/max(pred[0],1e-6), keff, keff/k))
l50 = np.array([np.log2(m[1]/p[1]) for _, _, p, m, _ in rows]); l5 = np.array([np.log2(max(m[0],1e-4)/max(p[0],1e-4)) for _, _, p, m, _ in rows])
rt = np.array([ke/k for _, k, _, _, ke in rows])
print('log2(meas/pred) p50: mean %+.2f sd %.2f range %+.2f..%+.2f | p5: mean %+.2f sd %.2f range %+.2f..%+.2f' % (l50.mean(), l50.std(), l50.min(), l50.max(), l5.mean(), l5.std(), l5.min(), l5.max()))
print('k_eff/k_applied: mean %.2f median %.2f min %.2f max %.2f' % (rt.mean(), np.median(rt), rt.min(), rt.max()))
