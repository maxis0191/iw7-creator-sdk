# Blind review 4: the Arcade after round 4 (29 Nov 2026, night)

Same method as reviews 2 and 3 (three Sonnet 5.5 reviewers, brief `C:\studio-data\sz\film\review4\BRIEF.md`, three reading
orders, key outside their folder: `control\r2\review4_key\key.json`, seed 202611294). 30 frames: the 15 Arcade cameras after
round 4 (`station\r4\on`, SDK `claude/sz-r4`: AC2 shop interiors + L2 light design + R4's ceiling and sign fixes), 5 of the
same cameras after AC1 (`station\construct1\on`), the 10 stock frames of review 3.

## Result: the gap to stock halved

| set | place | readab. | density | lighting | materials | overall | could ship |
|---|---|---|---|---|---|---|---|
| Arcade round 4 | 7.09 | 7.47 | 6.78 | 6.09 | 6.58 | **6.80** | 10 of 45 |
| Arcade after AC1 (anchor) | 6.40 | 6.80 | 6.47 | 5.33 | 5.87 | **6.17** | 2 of 15 |
| stock | 7.83 | 7.27 | 7.30 | 7.30 | 7.40 | **7.42** | 17 of 30 |

The AC1 anchor scores as in review 3 (6.17 here, 6.26 there): the scales agree. Gap to stock 0.62 (review 3: 1.29).
Per reviewer, r4 / stock: 6.71 / 7.24, 6.39 / 7.46, 7.31 / 7.56. Twelve of fifteen r4 cameras score 7.0 to 7.6; one reviewer
would ship all twelve.

## What is left, in the reviewers' words

1. **Floor light is flat** (on most frames): "flat even light", "light pool on the floor looks like a flat decal", "nothing
   sells the lighting". R4 measured it: the frames' tile spread is 1.14 against stock's 1.4 to 1.5, the floor has no pools
   and shade (stock floor cv 1.3 and 41 % dark, ours 0.74 and 19 %).
2. **Construction bugs of AC2 in the shop interiors** (the three worst frames, 4.93 to 6.07): Copy Stop's door pulls are
   giant, a wood panel floats at the top left; Needle Drop's racks carry the wrong (stone) material, white untextured cubes,
   magenta pixels (a missing texture); the Hole Number Nine banner is clipped ("NEW YEAR 985"); a black blob in front.
3. **Single pieces**: the directory's black wall slab, the cyan wall-buy board ("placeholder"), plain balloons, plain benches.
4. **Floor tile repeats**, floor inlays read as flat rectangles, litter evenly spread.

## Decision

Round 4 is merged onto `claude/sz-film`. Round 5: the AC2 bugs and single pieces first (they are faults, not taste), then
the floor light distribution to stock (pools and shade), then floor variety.
