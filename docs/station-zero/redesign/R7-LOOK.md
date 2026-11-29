# R7: why the Arcade reads murky, measured (worker R7, 29 Nov 2026)

Question: three rounds of light tuning left the lighting score at about 1.0 under stock; the control room (stock cp_disco with stock lights, same pipeline)
scored at stock. What else differs? Method: one live session on the round-6 document (`station\r6\doc`, built usermap `r6\um`), a console variable
changed at runtime (`hud studio_cmd set ...` after `set sv_cheats 1`; WITHOUT sv_cheats the set is silently ignored: my first batch of sets was a false null
for that reason, and the one value that did land, `r_fog 0`, then contaminated a second batch until I found it), or a variant document synced into the same
session (the bake is reused: "reused: the remembered final bake", about 2 s sync of an unchanged document). Five cameras (`arc_east_long`, `arc_west_long`,
`arc_hole_nine_front`, `arc_copy_stop_front`, `arc_directory`), power on, `--clean`. Data: `C:\studio-data\sz\film\station\r7\ab\` (`ab.py`, `metrics.py`,
one folder per condition). Controls: `base` (first shots) and `base2` (after all the sets restored) agree to 0.1 % on every metric, so the readings are repeatable;
a null sync of an unchanged document changes nothing.

Metrics: `film/light_design.py frames` (linear): lum, ceil_over_floor, floor_lum, tile_sd, floor_contrast, contrast, all_ps (95th / 5th percentile of the
frame: how much tonal range the frame has), floor_ps; two added here: `grain_hp` (median |display luminance - 3 x 3 box mean|: grain) and `hi_ratio`
(99.5th / 50th percentile: highlights over body). Stock = `light2\stock_sub` (8 frames), the control room's stock frames = `light2\ctl_stock` (3).

## Result in one line

The Arcade's lit vision is the cause of most of the murk: its fog (opacity 0.95, density 30, start 0.001: a dense veil from the camera outward, put there by L1
to lift the blacks) divides the frame's tonal range by 4.7 (all_ps 29 against 135 with the fog off; stock 37 to 41), and cp_zmb's film grain 0.08 doubles
the high-frequency noise (grain_hp 0.0076 against stock 0.0035; the control room frames with the same vision measure 0.0074). The reflection probes,
specular scale, SSAO and the floor's gloss move nothing measurable.

## Table

| candidate | Arcade | control room | stock cp_disco | A/B result (5 cameras, x base unless said) | verdict |
|---|---|---|---|---|---|
| 1 reflection probes | 11 neutral rooms (compile.log "neutral rooms 11 of 11"); the hall's cube is 0.2250 0.2250 0.2375 (zone default `probe` 0.9 0.9 0.95 x 0.6 of `expand.py`, no `probe` on the Arcade's zone); the template's 160 captured probes are parked | 10 neutral rooms, the room's cube 0.175 0.1625 0.1375 (warm) | captured cubes (cp_disco's `reflection_probe_array`) | probe strength 0.6 -> 0.12 (variant `dv_probe`): lum 1.000, floor_lum 1.000, all_ps 0.990, contrast 1.001 | not the cause: both builds are flat-cube, and the cube's level changes no frame. Real captured probes need a compiler change (below) and cannot be A/B-tested here |
| 2 vision: fog | opacity 0.95, density 30, start 0.001, colour intensity 0.27 | stock keys (opacity 0.25, density 12000, start 250) in the `a_stock` cell | opacity 0.25, density 12000, start 250 | `r_fog 0`: lum 1.40, floor_lum 1.48, ceil_lum 1.21, contrast 1.35, all_ps **4.66**, floor_ps 2.57; thin fog by document (`dv_ft`) the same as fog off (lum 1.40, all_ps 4.61) | **the cause of the flat, hazy look**. Fog off overshoots (all_ps 135, stock 37 to 41), so a middle value is needed (below) |
| 2 vision: grain | `tonemapGrainStrength` 0.08 (cp_zmb's) | 0.08 with our vision, 0 with stock's | 0 | grain 0 (`dv_grain0`): grain_hp **0.385** (0.0076 -> 0.0029, stock 0.0035), floor_contrast 0.86, contrast 0.86 | **cause of "heavy grain"**. The old contrast numbers were partly grain |
| 2 vision: exposure and all stock keys | auto exposure adjust -1.25, adapt speed 0.3 | `r2` section 15: stock keys all in = the control `a_stock` | adjust 0, speed 0.02 | all 98 stock keys into the Arcade (`dv_stockvis`): lum 3.04, all_ps 2.72, hi_ratio 0.27 | too bright (no fog, adjust 0 with the Arcade's own lights): the control room's numbers do not transfer; only fog and grain were taken |
| 2 vision: dropped keys | `LIT_VISION` named `fogSkyMin` / `fogSkyMax`; the vision file's keys are `fogSkyMinAngle` / `fogSkyMaxAngle`, so L2's sky terms never reached the build (the Arcade still had 33 / 179.55) | n/a | 0 / 80 | names fixed in `light_rules.py` | bug fixed; sky fog is not visible underground, no frame effect expected |
| 3 SSAO (`r_ssao`) | value 2 in the cell by default; `r_ssaoStrength` 2 in our vision (stock 1) | 1 (stock) | 1 | `r_ssao 0` and `r_ssao 1`: every metric within 1 % of base (ssao0 all_ps 0.999, ssao1 0.988) | no frame effect from the dvar on this client; not the cause. (R2-PARITY 5 asked whether stock frames had it: not established, no stock session was run; the dvar changes nothing in our frames either way) |
| 4 floor specular / gloss | custom `sz_arcade_quarry`: colour picture + gloss picture 205 to 252 / 255, NO normal map (flat); under the flat 0.225 cube | stock platform floor materials (normal + stock gloss) | stock | `r_specularColorScale 0` (no specular at all): lum 1.000, floor_lum 1.000, all_ps 1.003, floor_ps 0.998 | not the cause: the glossy floor is invisible under a flat dim cube. The floor's "blotchy / flat red wash" is the lit colour, not a sheen |
| 5 other differences | `lighting.txt` ambient 1.205 1.058 0.943 and baked rooms; volumetric ambient 0.2 / spot 0.15 / air 0.02 | ambient 0.20 0.20 0.22 (unbaked emit, not comparable), air 0.3, spot 0.05, ambient 0 | air 0.3, spot 0.05, ambient 0 | `r_volumetricsA 0`: lum 1.011, floor_lum 1.019, all_ps 1.046 | small (+1 to 5 %), not the cause; the volumetric ambient 0.2 is a mild lift and is left |

## Where the frame stands against stock (medians)

| set | lum | ceil_over_floor | floor_lum | tile_sd | contrast | all_ps | floor_ps | grain_hp |
|---|---|---|---|---|---|---|---|---|
| stock subway (8) | 0.057 | 0.55 | 0.070 | 1.41 | 0.212 | 36.9 | 9.2 | 0.0035 |
| control stock frames (3) | 0.065 | 0.36 | 0.102 | 1.51 | 0.216 | 40.7 | 12.0 | 0.0032 |
| control room, our vision (3, `r2\s_v4\b1`) | 0.052 | 0.76 | 0.060 | 1.02 | 0.279 | 14.5 | 12.4 | 0.0074 |
| Arcade r6 (15) | 0.075 | 1.17 | 0.066 | 1.21 | 0.273 | 29.1 | 11.2 | 0.0077 |

The control room with OUR vision has the same low tonal range (all_ps 14.5) and the same grain (0.0074) as the Arcade, and with stock's vision its all_ps goes
to 90 (R2 section 15). So the control room "at stock" in REVIEW-2 was at stock in light level and layout, and carried the same vision fault; the vision is
shared, not Arcade-specific. The metrics that still separate the Arcade from stock after the vision is fixed are the ones the light records and the ceiling
own: ceil_over_floor (1.17 against 0.36 to 0.55: the ceiling is twice as bright as stock's relative to the floor; vision cannot change that).

## The sweep that chose the fix (variant documents, five cameras, x base is in `ab\`)

| variant | fog opacity | exposure adj | grain | lum | contrast | all_ps | floor_ps | grain_hp | hi_ratio |
|---|---|---|---|---|---|---|---|---|---|
| base (r6) | 0.95 | -1.25 | 0.08 | 0.0747 | 0.262 | 29.1 | 9.6 | 0.0076 | 24.9 |
| fog off | - | -1.25 | 0.08 | 0.1047 | 0.353 | 135.5 | 24.7 | 0.0086 | 24.4 |
| thin stock fog, no grain (`ft`) | 0.25 | -1.25 | 0 | 0.1047 | 0.326 | 133.8 | 24.4 | 0.0043 | 24.1 |
| `ft_e175` | 0.25 | -1.75 | 0 | 0.0735 | 0.321 | 135.5 | 23.4 | 0.0036 | 36.6 |
| `mid` | 0.5 | -1.5 | 0 | 0.0720 | 0.268 | 55.1 | 14.8 | 0.0032 | 31.2 |
| `m75` | 0.75 | -1.5 | 0 | 0.0659 | 0.243 | 37.6 | 11.4 | 0.0029 | 30.7 |
| `m75b` | 0.75 | -1.25 | 0 | 0.0800 | 0.246 | 37.5 | 11.8 | 0.0032 | 25.1 |
| **`m65` (taken)** | 0.65 | -1.5 | 0 | 0.0683 | 0.253 | 43.4 | 12.7 | 0.0030 | 31.0 |
| stock | 0.25 (density 12000) | 0 | 0 | 0.057 to 0.065 | 0.21 | 37 to 41 | 9 to 12 | 0.0035 | 24 to 26 |

Exposure alone (`ft` against `ft_e175`) moves lum 0.105 -> 0.0735 and leaves all_ps unchanged: the tonal range is the fog's, the level is the exposure's.

## What was changed (SDK, `film/`)
- `light_rules.LIT_VISION`: `fogMaxOpacity` 0.95 -> 0.65, `tonemapAutoExposureAdjust` -1.25 -> -1.5, `tonemapGrainStrength` 0 (new), `fogSkyMin` / `fogSkyMax` renamed to `fogSkyMinAngle` / `fogSkyMaxAngle`.
- `light_design.py frames`: `grain_hp`, `hi_ratio`.

## Not done, needs Studio or the compiler (described exactly)
1. **Captured reflection probes** (stock has them; ours are one flat colour per room): the compiler's `neutralize_reflection_probes` (x64-zt `iwzmap` compile, the `*reflection_probe_array` write, compile.log line "probes: room N box ... -> cube N rgb") would take a cube image per room from a document field (`zone.probe` today is only an rgb and strength). Studio side: `expand.py:93` passes `probe` per zone and `emit.py` writes `probes.txt`. Not worth doing for the murk: the A/B above shows the cube level changes no frame; it matters only for a floor with a visible reflection (wet tiles), which needs a normal map on `sz_arcade_quarry` first (the material has none).
2. **Studio's `live` could set console variables**: `studio live` has no `set`; the live script's `hud studio_cmd` does, but cheat-protected variables need `set sv_cheats 1` first and a failed set is silent (the result says `ok: true`). A `studio live dvar <name> <value>` that sets sv_cheats and reads the value back would have saved my first batch.
3. Ceiling vs floor (ceil_over_floor 1.17 against 0.36 to 0.55) is a light-record and ceiling-material question, left for the lighting lot.

## Final run (round 7, `station7`, SDK `claude/sz-r7`)
Rebuilt document, final bake, 15 `arc_*` frames in `r7\on`, sheet `r7\sheet_r7.png` (r6 | r7 per camera), metrics `r7\m_r7.json`. Frames: no failed or stale shot (the clearance
check of `light_measure.py shoot` passed for all 15 cameras). Acceptance batch (`forge batch batch_i1.json` on the r7 usermap): 6 of 6 passed (41.7 s).

| medians, 15 cameras | lum | ceil_over_floor | floor_lum | tile_sd | contrast | all_ps | floor_ps | grain_hp |
|---|---|---|---|---|---|---|---|---|
| r6 | 0.0747 | 1.17 | 0.066 | 1.21 | 0.273 | 29.1 | 11.2 | 0.0077 |
| **r7** | 0.0680 | 1.20 | 0.059 | 1.32 | 0.264 | **42.6** | 14.0 | **0.0029** |
| stock subway (8) | 0.057 | 0.55 | 0.070 | 1.41 | 0.212 | 36.9 | 9.2 | 0.0035 |
| control stock (3) | 0.065 | 0.36 | 0.102 | 1.51 | 0.216 | 40.7 | 12.0 | 0.0032 |

Tonal range and grain are now at stock's level. Still off: ceil_over_floor (1.20 against 0.36 to 0.55, a light and ceiling job), floor_ps and contrast a little high (lit pools on the
floor, not the vision). Not judged by eye; the blind review is the lead's.
