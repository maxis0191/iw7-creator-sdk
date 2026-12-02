# T3: the Terminus, third pass (2 Dec 2026)

Worker T3, branch `claude/sz-term3` (from `claude/sz-film` 214d489). Brief: the blind panel scored the paper room 4.03 (materials 2.9, density 2.8, lighting 4.4): the drawn
paper itself reads as an untextured prototype. Decision: stop tuning the paper; stock surfaces and props. Frames `C:\studio-data\sz\film\terminus3\` (`final\`, sheet `final\sheet.jpg`
beside the concept, iterations `p1` .. `p8`). **[m]** measured, **[b]** built but not proven.

## What changed

New module `tools-source/iwzmap/station_zero/film/terminus_stock.py`, selected by `SZ_TERMINUS_STOCK` (default on; `0` builds T2's paper room). Same footprint, boxes, ids, zone, marker,
arrival slots, 23:47 clock, signs text, machine on its post and the beam onto the screen.

- **Surfaces (stock, the strings the other zones use):** floor `w/concrete_tiles_01` with nine worn patches of `w/concrete_wall_12_lined_dirty`, walls and end walls `w/plaster_wall_04_grey`
  with a `w/dt_tile_ceramic_white` dado to 96 (damaged patches `_dmg`), blue stripe `w/metal_painted_dark_blue`, black plinth, steel cornice, ceiling `w/plaster_wall_04_grey_dark_02` with steel
  girders every 144, columns of white tile with a steel capital, a yellow safety line and a rubber tactile strip at the edge, the track bed: sleepers (`w/wood_antique_flat_trim_darkbrown_01`) and two rails.
  The paper survives as accents only: the 23:47 strips on three faces of each column, the two hung signs, the leader count 8..2 on the far wall tile, the reel, the four fresh pairs at the arrival,
  loose printed sheets (floor decals).
- **Dressing (static stock props: no records):** benches (`cp_disco_worn_subway_bench`, `street_bench_long_iw6`), lockers, telephone booth, news box, mailbox, dumpster, bins, closed fare line
  (gate bars, turnstiles) at the west end, queue poles and a wet-floor sign at the edge, construction barrier and pedestrian barrier at the east end, wall pipes, corkboards, posters, exit signs,
  hanging wires, floor cables, and twelve clusters (bag + crate + can + chair by each bench, column, barrier). Collision (clip boxes) only on the large items, kept off the 18 Forge hull-trace
  points, the arrival slots and the machine use point (`keepout`).
- **Light:** ten hung stock fluorescents (`me_lightfluohang_*`, two of them dead) on a 288 pitch, each baked at radius 125 intensity 2.2 (baked light is x2.5): pools, not wash; the machine
  key as before; the beam 14 -> 10; a warm glow at the screen foot; the reel on a grey plaster panel in a dark frame (the white panel blew out); Terminus vision exposure +0.7 -> -0.4.
- **Signs:** the 047 TERMINUS board hangs apart from FARE VALIDATION (west end, toward the edge, 250 high) so both read from the arrival and the concept camera.
- `terminus.py main()` now calls `fixtures.use_kit(m)` so the other zones' models are brought into the build (the check warned `MODEL_NOT_BROUGHT` otherwise).

## Findings

- **The black smears under paper piles were not lightmap carry**: they appeared in a final bake too. They come from the paper-pile models (`com_debris_paper_*`, `newspaper_stack`,
  `office_paper_stack`, `cp_disco_trash_pile_*`); removed. Loose paper is a floor decal of printed sheets (`litter_picture()`), which has no geometry and no blot.
- **The pale squares on the walls were draft-bake texels**: gone with a final bake (`studio bake <doc> --final --force`, then `live sync --force`; `shoot_final.sh`: 191 s bake + 225 s sync).
  Draft frames (`shoot.sh`, 68 s) are good for layout only.
- A black floor (`fac_tile_black_01`) read as a void with the exposure used; the lead asked for a lighter grimy floor: `concrete_tiles_01` + worn patches.

## Not done / open

- The machine is still the stock teal body on the red post (no material override in Studio, as T2 found); the warm key lights it, it reads against the grey wall.
- No train car: `iwz_t7e_subway_car_*` models belong to the train dumps of the whole-map base; the Terminus base (`b1`) does not bring them and the screen occupies the far wall; not tried.
- The floor is still open in the middle third of the platform at eye height; the clusters sit by the walls, benches and barrier. Worn patches are flat rectangles with hard edges.
- Panel not rerun (lead's job).

## Later passes and proof (final state)

Panel on the way (lead): p8 6.63 (best), p11 5.93, p14 5.82; stock 7.75-7.80; T2 4.11. The p9..p15 passes changed: panelled lined-concrete walls with a 124 tile dado, steel ribs and
timetables; dark iron pedestal with a smooth cast flare and a red top; floor paper decals removed; 3D heaps of crates, bags, pallets and paper stacks (~3x the clutter); small ceramic tile floor;
screen picture gain 1.35 -> 0.8, beam 14 -> 6, screen glow 1.0, machine key 18 -> 9 and its head moved off the FARE board. The lead's decision: p8 stays the best look.

- **Commit matching p8 (frames `terminus3\p8`)**: `0769bca` (its sources were not edited between the p8 shot and that commit).
- **Forge on p8 state (0769bca), whole-map doc**: t1_buy FAIL 33/34 (`trace:floor_12`, the deck at (-10840,-4520) read z 26.07: the clipped `ch_crate64x64` at (-10774,-4532), footprint 69 x 70, reached the hull); t1_trip PASS 31/31. Result `terminus3\plans\fb2.json` of that run is `proof_p11\fb2.json` for the first re-run (p11 state, both PASS 34/34, 31/31, after the keep-out guard on clipped props).
- **p14 state (6a75fa3)**: t1_buy FAIL 33/34, `trace:floor_5` at (-9560,-4884) z 14.77 (`proof_final\fb2.json`): an unclipped heap item at the east end still had collision.
- **Keep-out fix (this commit)**: `terminus_stock.place()` refuses any prop whose centre is within 26 of a keep-out box (the 18 Forge hull-trace points +-30, the four arrival slots, the machine and its use area) and drops the clip of any solid prop whose extent comes within 20 of one; `_KEEP` is set in `dress()`. 54 placements were skipped (gate bars, queue poles, barrier, wet-floor sign, crates, bags, cans, chairs, pallet, trash bins at those points) and 5 clips dropped (`cp_disco_worn_subway_bench`, `p7_crate_wood_01_short`, `street_bench_long_iw6`).
- **Forge on the keep-out state, whole-map doc**: t1_buy PASS 13/13, 34/34; t1_trip PASS 27/27, 31/31; `studio check` ok, networked entities 637 whole map (487 on the Terminus doc, not raised). Result `C:\studio-data\sz\film\terminus3\proof_keepout\fb2.json`. Frames of the keep-out state were NOT shot (the Forge run closed the live session); `terminus3inal\` and its sheet hold the p14 frames (before the 54 skipped props); the p8 frames are `terminus3\p8`.
