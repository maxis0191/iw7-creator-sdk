"""integ19 step 2: per-zone k delta so the pooled zone luma matches the STOCK target. Model = integ18/proof/exposure.py (sRGB + iwz_tonemap curve, light change = whole-distribution shift in stops) on integ18 frames.
Priority: p5 >= 0.045 and clip(>0.95) <= 0.5% first, then p50 nearest 0.15. Fallback when both cannot hold: clip <= 0.5% kept, p5 as high as possible, p50 capped 0.25."""
import sys, os, json
import numpy as np
sys.path.insert(0, 'C:/studio-data/sz/film/station/integ18/proof')
import exposure as E
S18 = 'C:/studio-data/sz/film/station/integ18/frames'
CUR = {'arcade': 3.75, 'boneyard': -1.25, 'breach': -3.75, 'car_barn': 2.875, 'converter_hall': -3.875, 'cordon': 1.5, 'esc_east': 0.75,
       'exchange': -1.625, 'fare_annex': 0.875, 'parlour': -5.5, 'platform_a': 0.0, 'police_post': 1.0, 'shelter7': 2.0, 'signal_cabin': 0.875,
       'staff_stair': -3.25, 'stair_a': 1.5, 'sump': 2.875, 'terminus': 0.0, 'ticket_hall': 0.75, 'tunnel_e': 0.75, 'vault': -2.625}
P5, CLIP, P50T, P50CAP = 0.045, 0.005, 0.15, 0.25
G = 0.8          # light gain: integ12 measured k_eff/k_applied median 0.69 (12 raised zones; see err12.py), shrunk to 0.8 because these are small increments; the model's effective shift = G * light delta
KMAX = 4.5       # absolute light level cap (arcade/car_barn/sump are already at +2.9..+3.75 and the integ12 response there was 0.3-0.8)
HOLD = {'platform_a': 'control: lamps in frame clip 7.7 %, k stays 0', 'none': 'no zone: no light scales'}
out = {}
for z in sorted(d for d in os.listdir(S18) if os.path.isdir(S18 + '/' + d)):
    h, n = E.hist(S18 + '/' + z); cur = E.stats(h)
    g = 1.0 if z == 'terminus' else G         # terminus: exposure adjust (a straight 2^adjust factor, tonemap line 175), no light gain
    cap = 99 if z == 'terminus' else KMAX - CUR.get(z, 0.0)
    rows = [(float(d), E.stats(h, E.shifted(g * d))) for d in np.arange(-2.5, 3.01, 0.125) if d <= cap + 1e-9]
    if z in HOLD:
        pick, why = (0.0, cur), HOLD[z]
    else:
        ok = [r for r in rows if r[1][0] >= P5 and r[1][4] <= CLIP]
        if ok:
            pick, why = min(ok, key=lambda r: (abs(r[1][1] - P50T), abs(r[0]))), 'p5 and clip met'
        else:
            cl = [r for r in rows if r[1][4] <= CLIP and r[1][1] <= P50CAP]
            pick, why = max(cl, key=lambda r: (r[1][0], -abs(r[0]))), 'p5 target NOT reachable with clip<=0.5%: highest p5 within clip'
    d, s = pick
    out[z] = {'n': n, 'k_cur': CUR.get(z, 0.0), 'delta': d, 'k_new': CUR.get(z, 0.0) + d, 'cur': cur, 'pred': s, 'why': why}
    print('%-15s k %+.3f -> %+.3f (d %+.3f) cur %s -> %s  %s' % (z, CUR.get(z, 0), CUR.get(z, 0) + d, d, ' '.join('%.3f' % v for v in cur), ' '.join('%.3f' % v for v in s), why))
json.dump(out, open('k_table19.json', 'w'), indent=1)
