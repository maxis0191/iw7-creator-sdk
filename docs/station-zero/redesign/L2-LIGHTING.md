# L2: the Arcade's light design, measured against stock and rebuilt (worker L2, 28 Nov 2026)

Why: REVIEW-3 scores the Arcade's lighting 5.67 against stock 7.30 ("flat, even, shadowless", "blown-out floor patch"); REVIEW-2 showed the pipeline lights a
stock room at stock level (control room 7.13 to 7.29 against stock 7.13). The fault is our light design. This page measures stock's design, then ours, then the redesign.

## Tools made for this lot (SDK `tools-source/iwzmap/station_zero/film/`)
- `light_design.py`: `lights <doc|prefab.json>` = the count, spot share, shadowed share, engine share, radius / cone / strength distribution and sources per
  million square units of any document or of the control room's stock prefab; `frames` = per set of frames the numbers that isolate LIGHT from material (below).
- `floor_map.py`: the direct light of a whole document on its floor, ceiling and walls by the baker's own formula with rays for shadows (Studio's `lightwhy`),
  offline, about 1 to 5 minutes, no game and no bake. The design loop: it has no albedo and no bounce, so it measures the DISTRIBUTION of light.
- `l2_lights.py`: the redesign, a post-pass over light records only (called by `station_doc.build` after the goods and the Terminus).

## Frame metrics, and which of them measure light
Local contrast and the 90 / 10 ratio of the raw floor band measure tile pattern, litter and props as much as light: the Arcade reads HIGHER than stock on them (floor
contrast 0.30 against 0.20, floor p90 / p10 23.5 against 9.2) although reviewers call it flat. The ones that isolate illumination:
`ceil_over_floor` (mean linear luminance of rows 0 to 30 % over rows 70 to 97 %: stock's lamps light the floor, a flat fill lights the ceiling as much),
`floor_lp_ps` (p90 / p10 of the floor band after a 41-pixel blur: texture gone, pools and shade left), `tile_sd` (standard deviation of the 16 x 9 tile grid's log2
luminance: how unevenly light falls over the frame), `wall_lum` / `floor_lum`, `clip`, `dark`. Shop-front frames of stock (`shopfronts_N`) are an outdoor street: their ceiling
band is sky, they are used for the ground and front patches only.

## 1. Stock's design, measured (the control room's 29 stock lights, `ctl_subway_east_lay/prefab.json`; the stock cp_disco east subway)
Box x -150..1260, y 1950..3400 (2.04 million square units, track and stairs included: the floor area proper is smaller, so the density below is a floor of the true one).

| measure | stock control room (29 lights) | the Arcade before (hall: 21 lights; hall + shops: 33) |
|---|---|---|
| sources per million square units | 14.2 (29 in 2.04 M) | 24.8 hall (21 in 0.85 M); 38.9 with the shops |
| spots / omnis | 29 / 0 | 20 / 1 in the hall |
| engine lights (a runtime row), shadowed | 29, 26 (90 %) | 1 (the hall), 5 with the shops; 0 shadowed |
| outer half angle, p10 / p50 / p90 | 20 / 40 / 45 degrees | 80 / 85 / 85 |
| inner half angle, p10 / p50 / p90 | 5 / 20 / 30 | 35 / 50 / 50 (panels) |
| radius, p10 / p50 / p90 | 100 / 300 / 450 | 160 / 250 / 250 (hall), 169 / 250 / 388 (all) |
| strength, baker units, p10 / p50 / p90 | 0.14 / 0.42 / 1.04 (engine row 3.7k / 11k / 28k) | 0.39 / 0.71 / 0.86 (hall), pools 5.5 to 7.0 (engine row 150k to 190k) |
| saturated colours (spread of the channels over 0.4 of the peak) | 6 of 29 | pool colours only |
| aim | straight down (beam z component 0.9 or more for 27 of 29) | straight down, but 85 degrees wide |
| height over the floor (stock z - floor) | lamps 130 to 430 over a floor at 230, radius about 1.5 x the drop | panels 238 over floor, radius 250 = 1.05 x the drop |

Read: the DENSITY is the same (14 against 25 a million squares, a dozen lit panels in a hall of 0.85 M); what differs is the SHAPE. Stock's lamps are narrow (half angle 20 to 45), shadow casting
and engine lights, so each makes a pool with an edge, the columns and rails throw shadows, and the ceiling above them is left dark. Ours were twelve 85-degree baked fills of one strength: every wall and the
ceiling got as much light as the floor (the model's ceiling-to-floor irradiance below), and the four shop pools were the only structure, at 5 to 7 times stock's hottest light (the "blown-out floor patch").
The "fewer, stronger" of the brief is not what the numbers say: stock is not hotter than our fills (0.42 against 0.71 median), it is narrower, shadowed and mostly engine lights.

## 2. The redesign (`l2_lights.py`, a post-pass over light records; `light_rules.LIT_VISION`)
What changed, by record (the document's light records: counts in section 4):
- **12 ceiling troffers** (`light_panel_0..11`, the live panels of `arcade_shell.LIVE`, positions kept): from an 85-degree baked fill to a narrow cone straight down (inner 18, outer 46: stock's
  median 20 / 40), radius 380 (1.6 x the drop of 238, stock's 1.5), an engine light with its bounce baked (`bake: bounce`, strength x 27,000 = the engine row). Seven of them shadow casting
  (`shadows: true`: the columns, the benches, the floor machine throw shadows), five not; strengths 0.27 to 0.9 (a bright one 0.9, a middle 0.72 to 0.81, a failing tube 0.27 = 0.3 of a bright one): stock's
  median 0.42, 90th percentile 1.04. The dead panels stay dead (geometry of `hall_body`, untouched).
- **The four shop pools** (`light_pool_*`): strength x 0.35 (5.5 to 7.0 down to 1.9 to 2.5, still above stock's 1.04: they are the shops' signs thrown on the floor), cone 22 / 58 instead of 25 / 45.
- **Shop spill** (`l2_spill_<shop>`, four new engine lights): inside each shop, 70 units behind the shutter line at 96 high, aimed out at the hall (pitch 7 degrees down), cone 30 / 70, radius 380,
  strength 0.8, in the shop's own colour, no shadow flag (they must reach through the glass and shutter: the baker treats glass as an occluder, so the baked interior lights never reached the hall).
- **Shops' own fills**: spots of 80 degrees or more inside a unit narrowed to 28 / 62 and x 0.85, selected by position (not by id).
- **Hall fills**: colonnade tubes, wall lanterns and emergency lamps x 0.5 (baked).
- **Vision** (map-wide, `light_rules.LIT_VISION`, exposure untouched at -1.25): fog colour = stock's `0.749 0.651 0.522`, sky terms = stock's (`fogSkyIntensity 1`, `fogSkyMin 0`, `fogSkyMax 80`,
  `r_hdrSkyIntensity 0.15`); the fog colour's intensity is 0.27, NOT stock's 0.1, so that the fog keeps the luminance L1 tuned the black lift for (0.147 x 1.25 = 0.67 x 0.27). Sun-fog keys are not set
  (no sun in an interior).
Not done: flickering panels (the `flicker` group is a runtime row with no bounce and one network record each; the dim panels are static, 0.3 of a bright one); glow and smoke cards (LIGHTING-GAP C6).
The darkness logic is untouched: every light stays in group `emergency` (on in both states of the lit-first base), no `power` or `flicker` light is added.

## 5. R4 (29 Nov): what lights the top 30 % of the frames, measured (worker R4)
Question: L2 v2 narrowed the troffers to stock's cones and `ceil_over_floor` stayed at 1.5 (stock 0.36 to 0.55). Tools made: `top_band.py` (Studio `pick` rays over a band, each ray's first hit
classed and weighted by the frame's linear luminance at that pixel, no game; 5 minutes for 15 frames), and the use of `studio bake --draft --keep` + `bake.npz` (`Edir` / `Eind` per texel) to split a surface's baked light into direct and bounced.

Evidence files: `C:\studio-data\sz\film\station\r4\`: `top_band_l2v2.json` (L2 v2 frames), `top_band_r4.json`, `fm_r4wip.json` (floor_map), `keep_wip` and `keep_ctl` (kept draft bakes of the Arcade and of the control room `control\r2\docs\v4`, same baker, 3 bounces).

| candidate | measurement | verdict |
|---|---|---|
| (a) direct light on the ceiling | floor_map, hall, L2 WIP strengths: ceiling / floor direct irradiance 0.024 (v1 0.082; stock control room 0.004) | not the cause (2 % of the ceiling's baked light is troffer light: baked direct 0.031) |
| (b) bounce on the ceiling | kept draft bake, hall: ceiling direct 0.031 + bounced 0.138 (82 % bounced); floor 0.117 + 0.083; walls 0.070 + 0.106. SAME split on stock's control room (platform): ceiling 0.498 + 0.177 (26 % bounced), floor 0.098 + 0.130, lower floor 0.165 + 0.119 | the ceiling's TOTAL irradiance is NOT excessive: Arcade ceiling / floor = 0.85, stock's 2.9 (its lamps hang at the ceiling); our bounced light on the ceiling (0.138) is below stock's (0.177), the floor's (0.083) below stock's (0.12 to 0.13). The baker's bounce count is therefore NOT changed (the lead's test: the control room shows no deficit of ours) |
| (c1) ceiling ALBEDO | effective albedo ratio (frame ceiling luminance / baked ceiling irradiance) over (floor luminance / floor irradiance): Arcade 1.56 (pale `ceiling_tile_01`), stock control room 0.11 | **the cause of the ceiling's own share**: 14 times stock's, so a ceiling lit less than the floor returned more light than the floor. Top band by class (L2 v2 frames, 15 frames): ceiling 27 % of the band's luminance, mean 0.096 against the floor's 0.073 |
| (c2) emissive signs | the band's luminance by class, L2 v2: **signs 37 %** (fascia boxes 1.4 emissive, directory, lightboxes; mean 0.14), ceiling 27 %, walls and columns 16 %, shop fronts 9 %, base 7 %, shop interiors 4 %, lamp faces 0.6 %. Per frame the signs own 42 to 76 % where a shop front fills the view | **the second cause**: stock's subway has no lit fascia at the top of its frames; the Arcade's shop signs sit there by design. The troffer faces themselves are 0.6 %: not the cause |
| (d) walls and shop fronts in long views | 16 % + 9 % of the band, wall mean 0.043 (dim) | not a cause: their luminance is low, only their area is large |
| (e) fog, exposure | ceiling pixels: mean 0.117 at 200 to 400 units, 0.087 at 400 to 600, 0.070 at 800 (falls with distance; fog would raise it) | not the cause. Note: auto exposure re-centres the frame when the ceiling goes dark, which is why a 4x darker ceiling moves the frame mean by only 3 % |

What was changed, by the table: (c1) our own ceiling tile `sz_arcade_ceiling` (and `_stain`), a dirty nicotine-grey acoustic panel of mean linear albedo 0.11 (`tiles.ceiling`), for the hall, the stained panels and Copy Stop's ceiling; (c2) fascia glow 1.4 to 1.0 and lightbox glow 1.6 to 1.2
(`arcade_shell.FASCIA_GLOW`, stock's lit sign panel is 0.8); the L2 WIP strengths are KEPT (floor_map: floor median 0.696 against v2's 0.703, p90 1.66 against 1.77, ceiling / floor direct 0.024 against 0.082: the narrower, stronger troffers move light off the ceiling and keep the floor level, no floor blow-out, clip 0.0009).
Review-3 complaint "saturated flat magenta wall": Hole Number Nine's pink and violet interior fills (1 / 0.48 / 0.72, 0.86 / 0.25 / 1) are mixed 45 % toward warm white by `l2_lights.tame` (the peak kept): the wall now reads as cream plaster with the pink band as its own colour.

Result (15 Arcade frames, medians; `m_r4.json`, `top_band_r4.json`):

| set | lum | ceil_lum | ceil_over_floor | tile_sd | floor_lp_ps | clip |
|---|---|---|---|---|---|---|
| Arcade before L2 | 0.094 | 0.105 | 1.47 | 1.17 | 11.9 | 0.0009 |
| Arcade L2 v2 | 0.077 | 0.081 | 1.51 | 1.08 | 6.9 | 0.0009 |
| **Arcade R4** | 0.075 | 0.080 | **1.08** | 1.14 | 6.8 | 0.0009 |
| stock subway | 0.057 | 0.032 | 0.55 | 1.41 | 7.5 | 0.0001 |
| stock control room | 0.065 | 0.033 | 0.36 | 1.51 | 9.9 | 0.0002 |

The ceiling itself is now at stock: its mean luminance in the band 0.096 to 0.037 (stock's whole band 0.032), ceiling-only / floor 0.47 (stock 0.36 to 0.55), and its share of the band 27 % to 12 %. The band metric stays above stock (1.08) because the signs now own 42 % of the band's luminance
(mean 0.138, unchanged: auto exposure compensated the darker ceiling): the metric as defined cannot reach stock's 0.4 to 0.6 in a frame whose top band holds lit shop fascias, and a frame-level fix would be to lower the fascia glow again or to put the fascias lower, a look decision, not a light-design fault. Not solved: tile_sd 1.14 against 1.4 to 1.5 (the floor's bounce 0.083 is as flat as stock's, the unevenness stock has comes from its direct lamps: floor cv 1.3 and 41 % dark floor against ours 0.74 and 19 %); more contrast needs fewer or narrower direct sources, a design change for a next lot.

## 6. R5 (29 Nov): the floor's pools and shade, to stock's distribution (worker R5)
Question: REVIEW-4 "floor light is flat / the pool looks like a decal" (frames' tile_sd 1.14 against stock 1.4 to 1.5; floor cv 0.74 and 19 % dark against stock 1.30 and 41 %). Offline loop: `floor_map.py --floor-z 0` on the hall (`-3000,3736,-1200,4232`, 6000 points, about 4 minutes, no game; without `--floor-z 0` the closed hall's commonest up-facing height is the ceiling and the run reports an empty floor). Variants built by env knobs of `l2_lights.py` (`C:\studio-data\sz\film\station\r5\lv`: `run.sh`, `fm_<name>.json`).

| variant | troffer cone in / out, radius | pool cone | other | floor p50 | cv | dark share | pool share (above 2.5 x median) |
|---|---|---|---|---|---|---|---|
| base (R4) | 12 / 40, 360 | 22 / 58 | tubes x 0.3, spill 0.65 | 0.705 | 0.72 | 0.196 | 0.075 |
| v1 | 6 / 24, 330 | 10 / 36 | tubes 0.2, all troffers shadow casting | 0.274 | 1.04 | 0.256 | 0.252 |
| v2 | 4 / 20, 300 | 8 / 30 | tubes 0.15, spill 0.5 | 0.196 | 1.15 | 0.247 | 0.284 |
| **v4 (shipped)** | **3 / 16, 280** | **6 / 24** | tubes 0.1, spill 0.4, fronts 0.3, all troffers shadow casting | 0.103 | **1.39** | 0.226 | 0.288 |
| v5 | 3 / 13, 270, row 2.2 | 5 / 20, pool x 0.25 | tubes 0.08, spill 0.3 | 0.072 | 1.43 | 0.215 | 0.284 |
| v6 | 3 / 15, 280, row 1.8 | 6 / 24, pool x 0.3 | tubes 0.03, spill 0.25 | 0.056 | 1.51 | 0.261 | 0.339 |
| stock control room | 20 / 40 / 45 | | | 0.087 | 1.30 | 0.410 | 0.317 |

Shipped: v4. cv 1.39 (stock 1.30), pool share 0.29 (0.32), floor median 0.10 (stock 0.087, so the level is also at stock's). NOT reached: the dark share, 0.23 against 0.41: under every variant the floor between pools keeps the pools' skirts, the shop pools and the spills, and in the game the bounce adds a floor fill (R4: 0.083 against the direct 0.117). The frame metrics (`m_r5.json`) say what the game shows.
The shop pools' cone 58 to 24 turns the glow discs in front of the shops into pools with an edge; the polisher's pale circle (a picture laid on the floor, the "flat decal glow ring") is gone, its clean circle is painted in the floor's stain mask.
