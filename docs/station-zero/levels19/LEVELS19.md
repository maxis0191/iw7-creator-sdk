# LEVELS19 (integ19, 5 Dec 2026): light levels to the STOCK target
Why: the blind panel review_map4 ranked the darkest zones lowest; integ12's target (p50 0.11, p5 floor 0.015) is below stock.

## Stock target (10 stock anchor frames of review_map4, key origin `stock`, frames `review1/frames/*`, 1280x720, luma 0.2126R+0.7152G+0.0722B on 8-bit/255)
- POOLED (all pixels of the 10 frames): p5 0.0355 / p50 0.1568 / p95 0.5681, <0.03 2.94%, >0.95 0.137%.
- Mean of per-frame values (the lead's 0.059 / 0.152 / 0.544 are these): p5 0.059, p50 0.152. Per frame: p50 0.071-0.204, p5 0.020-0.097, <0.03 0-15%, >0.95 0-0.56%.
- Pooled p5 0.036 is a pooled-pixel value; a zone's pooled p5 >= 0.045 is a stricter bar than stock itself, chosen by the lead.
- Pass limits used from integ19 (proof/exposure.py, write_levels.py): p50 0.12-0.20, p5 >= 0.045, clip <= 0.5%.

## In force on integ18
`light_rules.ZONE_LIGHT_LEVEL` (integ18 = integ17 values), applied by Studio `Doc.expand -> expand.scale_lights_by_zone`: each light x 2^k of its zone. Terminus has k 0 and its own auto-exposure vision (`terminus.VISION_KEYS`, `tonemapAutoExposureAdjust -0.8`, an exposure factor 2^adjust, iwz_tonemap line 175). integ18's zone medians were all 0.09-0.13 by design (the old target); the panel's own 33 frames read lower (police_post 0.074).

## Method
proof/k_choose19.py: integ18's 183 frames per zone, model = integ18/proof/exposure.py (sRGB + iwz_tonemap curve, a light change = the whole luma distribution shifted by stops), search over 1/8-stop steps. Priority p5 >= 0.045 and clip(>0.95) <= 0.5%, then p50 nearest 0.15. If p5 and clip cannot both hold: clip <= 0.5% kept, highest p5, p50 <= 0.25. **Light gain 0.8**: the model's effective shift = 0.8 x the light delta (see error bar), so deltas are 1.25x the raw model. Light level capped at +4.5. platform_a stays 0 (lamps in frame, 7.7% clip), none has no lights.

## Table (integ18 measured -> k delta -> predicted, pooled per zone, p5 / p50 / p95 / <0.03 / >0.95)
| zone | k now -> new (delta) | integ18 measured | predicted integ19 | note |
|---|---|---|---|---|
| arcade | +3.750 -> +4.500 (+0.750) | 0.015 / 0.119 / 0.566 / 14.0% / 0.07% | 0.023 / 0.152 / 0.659 / 7.3% / 0.12% | p5 target NOT reachable with clip<=0.5%: highest p5 within clip |
| boneyard | -1.250 -> -1.250 (+0.000) | 0.022 / 0.108 / 0.668 / 11.8% / 0.41% | 0.022 / 0.108 / 0.668 / 11.8% / 0.41% | unchanged: model step +0.125 is noise and p5 is clip-bound |
| breach | -3.750 -> -2.750 (+1.000) | 0.028 / 0.130 / 0.785 / 6.8% / 0.00% | 0.048 / 0.178 / 0.862 / 0.9% / 0.01% | p5 and clip met |
| car_barn | +2.875 -> +4.250 (+1.375) | 0.024 / 0.095 / 0.354 / 7.3% / 0.00% | 0.050 / 0.151 / 0.512 / 2.6% / 0.23% | p5 and clip met |
| converter_hall | -3.875 -> -2.625 (+1.250) | 0.024 / 0.121 / 0.494 / 10.0% / 0.02% | 0.047 / 0.180 / 0.655 / 1.1% / 0.05% | p5 and clip met |
| cordon | +1.500 -> +2.625 (+1.125) | 0.020 / 0.094 / 0.576 / 11.6% / 0.09% | 0.038 / 0.139 / 0.710 / 2.9% / 0.48% | p5 target NOT reachable with clip<=0.5%: highest p5 within clip |
| esc_east | +0.750 -> +1.875 (+1.125) | 0.026 / 0.116 / 0.428 / 6.3% / 0.09% | 0.048 / 0.167 / 0.573 / 2.8% / 0.29% | p5 and clip met |
| exchange | -1.625 -> -0.750 (+0.875) | 0.015 / 0.129 / 0.769 / 16.6% / 0.10% | 0.025 / 0.170 / 0.841 / 8.2% / 0.46% | p5 target NOT reachable with clip<=0.5%: highest p5 within clip |
| fare_annex | +0.875 -> +2.125 (+1.250) | 0.024 / 0.109 / 0.265 / 8.8% / 0.00% | 0.047 / 0.164 / 0.374 / 1.6% / 0.01% | p5 and clip met |
| none | +0.000 -> +0.000 (+0.000) | 0.087 / 0.101 / 0.155 / 0.0% / 0.00% | 0.087 / 0.101 / 0.155 / 0.0% / 0.00% | no zone: no light scales |
| parlour | -5.500 -> -4.750 (+0.750) | 0.031 / 0.126 / 0.495 / 4.7% / 0.05% | 0.047 / 0.160 / 0.595 / 1.2% / 0.24% | p5 and clip met |
| platform_a | +0.000 -> +0.000 (+0.000) | 0.034 / 0.101 / 0.966 / 2.0% / 7.74% | 0.034 / 0.101 / 0.966 / 2.0% / 7.74% | control: lamps in frame clip 7.7 %, k stays 0 |
| police_post | +1.000 -> +2.000 (+1.000) | 0.040 / 0.108 / 0.444 / 3.0% / 0.00% | 0.064 / 0.151 / 0.574 / 1.1% / 0.09% | p5 and clip met |
| shelter7 | +2.000 -> +3.125 (+1.125) | 0.025 / 0.106 / 0.330 / 12.2% / 0.03% | 0.046 / 0.154 / 0.447 / 0.3% / 0.15% | p5 and clip met |
| signal_cabin | +0.875 -> +2.000 (+1.125) | 0.030 / 0.101 / 0.511 / 4.2% / 0.00% | 0.055 / 0.148 / 0.655 / 0.7% / 0.00% | p5 and clip met |
| staff_stair | -3.250 -> -2.125 (+1.125) | 0.024 / 0.113 / 0.342 / 9.0% / 0.03% | 0.045 / 0.163 / 0.464 / 1.4% / 0.07% | p5 and clip met |
| stair_a | +1.500 -> +2.625 (+1.125) | 0.027 / 0.103 / 0.371 / 7.5% / 0.04% | 0.049 / 0.151 / 0.502 / 1.7% / 0.08% | p5 and clip met |
| sump | +2.875 -> +2.875 (+0.000) | 0.020 / 0.105 / 0.786 / 11.4% / 0.42% | 0.020 / 0.105 / 0.786 / 11.4% / 0.42% | p5 target NOT reachable with clip<=0.5%: highest p5 within clip |
| terminus | light 0 -> 0; vision adjust -0.8 -> -3.05 (-2.25) | 0.140 / 0.467 / 0.835 / 0.0% / 0.28% | 0.047 / 0.215 / 0.536 / 2.6% / 0.01% | exposure adjust, gain 1; auto exposure may partly compensate: unmeasured |
| ticket_hall | +0.750 -> +1.625 (+0.875) | 0.029 / 0.120 / 0.526 / 5.8% / 0.10% | 0.046 / 0.160 / 0.638 / 0.7% / 0.21% | p5 and clip met |
| tunnel_e | +0.750 -> +1.875 (+1.125) | 0.038 / 0.104 / 0.519 / 1.5% / 0.06% | 0.065 / 0.152 / 0.662 / 0.2% / 0.36% | p5 and clip met |
| vault | -2.625 -> -2.125 (+0.500) | 0.041 / 0.125 / 0.661 / 2.2% / 0.10% | 0.052 / 0.147 / 0.717 / 1.0% / 0.16% | p5 and clip met |

## Error bar of the model (proof/err12.py: integ12 predicted vs measured, 19 zones with k != 0)
- p50: measured / predicted = 2^-0.30 (x0.81) on average, sd 0.26 stop, range -1.12..-0.02 stop. The model over-predicts brightness after a light raise.
- p5: mean -0.18 stop, **sd 0.65 stop**, range -1.40..+1.05: raises came out ~0.7x of predicted (shadows are ambient/emissive-fed), deep cuts came out higher than predicted (x1.1-2.1). Treat predicted p5 as +-0.65 stop (x0.64..x1.57).
- Effective shift / applied k (model stops that reproduce the measured p50): median 0.69 for the 12 raised zones (0.26 sump .. 0.94), median 1.3 for the 7 cut zones. This is why the gain 0.8 is in the table; with gain 1.0 the deltas would be 0.8x of these.
- Model ignores: LUT, bloom, per-channel clip (luma is clipped after the mix), the fixed ambient/emissive floor, flicker-group state, bake bounce interaction.
- Expected real outcome: p50 inside predicted x0.8..x1.2, p5 inside x0.64..x1.57. Predicted p5 0.045-0.065 therefore means measured 0.03-0.10.
- Arcade, car_barn, shelter7: absolute light levels +3.1..+4.5 are beyond what integ12 measured (raised zones' response fell as k grew: sump 0.26 at +2.1); expect the low end. Arcade p5 target is NOT reachable by lights alone (predicted p5 0.023): it needs fixture fill as integ14 did.
- Not reachable with clip <= 0.5%: arcade, cordon, exchange, boneyard, sump (p5 below 0.045).
- Terminus: the one zone not changed by lights; unmeasured (integ12 left it at 0).

## Commands for the lead (not run by me; build, bake and shoot are the lead's)
Data folder `C:/studio-data/sz/film/station/integ19` (env.sh points IWZ_SDK at worktree `sdk-sz-levels`, branch `claude/sz-levels-stock`; station_build.sh then builds from that SDK):
1. `sh C:/studio-data/sz/film/station/integ19/build.sh > C:/studio-data/sz/film/station/integ19/build.out 2>&1` (run_in_background; same station_build.sh --final --skip-check --keep-live --keep-going --post-models ... as integ18, ~25 min).
2. `sh C:/studio-data/sz/film/station/integ19/verify.sh > C:/studio-data/sz/film/station/integ19/verify.out 2>&1` : shoot.sh (the same 183-frame set as integ18, which contains the 33 review cameras; `light_shoot_all.py ... --settle-mode first`, then live stop), exposure.py table (integ18 vs integ19, stock limits), levels_report, write_levels (writes integ19/LEVELS.md), pack_readback, fb.sh (Forge batch plans/batch_integ19.json), egg run, cyan capture.
3. Rerun the blind panel: the 33 key frames are `integ19/frames/<zone>/<camera>.png` for the same names as in review_map4's key.json (`source` fields with integ18 -> integ19); stock and r8 anchors unchanged.
The Terminus lowering needs no extra step: `terminus.VISION_KEYS` is built into the `cp_frontend` vision by the darkness build.
