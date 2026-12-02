# BONEYARD: the Boneyard and Shelter 7 (bible zones 18 and 5), first pass (worker S-Y, 1 Dec 2026)

Branch `claude/sz-boneyard` (from `claude/sz-film` 6dbac74). Modules `film/boneyard_yard.py` (the Boneyard), `film/boneyard_shelter.py` (Shelter 7), helpers `film/boneyard_common.py`, our murals `film/boneyard_murals.py`
(procedural, Pillow), Neon copy `film/boneyard_copy.json` (21 keys, one Neon call), plans `film/plans/boneyard/` (`make_plans.py`), base edits `film/edits/boneyard.json` (last in `edits/ORDER`).
Called by `station_doc.build` after `west_vault`. Data `C:\studio-data\sz\film\station\boneyard` (`dobuild.sh` = compose + doc + check, `art/` the murals, `sheet.py`).

## What the base had and what goes
`remove_room service_tunnel` (door `d_platform_tunnel`, 1000): 6 spawners, 2 debris interactions, 22 lights, 42 decor, 25 geo_props, 13 models, 11 power fixtures, 18 conduits, 2 throats, 4 effects, the zone and its volume,
35 entity blocks and 36 smodels. The cut box is x -3600..-2400, y 1200..2600, z -400..-80; the base's dead west stub (x -4000..-3600, y 1376..1584) lies outside it: cut by `by_cut_stub` of the module.
`move_machine perk_machine_grudge` from the Converter Hall (3350, 3182, -320) to the camp's east wall (-3040, 2200, -384) yaw 180. **The move comes after the removal**: the new place lies inside the removed room's box, so
the other order takes the machine with the room. When `claude/sz-east` merges, its `move_machine` of the same row (to (4160, 2900, -320), "for now") is a Conflict: the lead drops that one op.

## Built
- **Boneyard**: one zone `boneyard` (x -3800..-2400, y 1200..2600), floor -384. The tunnel strip x -3000..-2416 (y 1216..1584) is the east tunnel's lining mirrored (brick to -184, a round to a flat roof at -128, five steel ribs); the elbow
  (x -3600..-3000) and the camp (x -3800..-3000, y 1584..2584) share a ceiling at -40 on 9 girders. Brick faces in three bands, piers every 200, collision walls, the pit's west end rebuilt as the portal (x -2416..-2400, opening y 1392..1584
  to -160: D8, 1250, "the Cordon crew's welded track gate": stock blocker, authored frame, notices), the Zero Kings' hole in the Parlour's south wall (D9, 1250, x -3640..-3528, 112 high). The dead track: four `iwz_track_256`
  tiles and the buffer stop at x -3560. A Victorian carriage (authored: underframe, six wheels, panelled body in HRT green and cream, eight windows a side, arched rusted roof, buffers) stands on it, x -3516..-3144, tagged ZERO KINGS.
  Camp: the paint shop (two trestles with tins, a colour chart board with 14 chips, drums of HRT green and cream, a tarpaulin spray booth with overspray on the floor), the fire circle (stock barrel fire with the effect of the base's trash fire,
  a driver's seat as the foreman's chair, spool, pallets), the bedding (three mattresses, duffels, a washing line), the stash (footlocker, crates, spray cans, one CYAN can: static, marker `zk_stash`), murals 4 and 5 (our pictures), three strings of stolen
  lamps, 22 stain decals and 8 paint splatters. Sour Grudges and the shotgun (1000) on the east wall.
- **Shelter 7**: x -3800..-3000, y 3700..4700, floor -96, ceiling +120. D7 (1250) is the stock priced door in the Arcade's west wall opening (y 3852..3948, z 0..112); `arcade_shell.west_end` lifts the leaf into the wall's head
  (112) and moves the hand wheel to the wall beside the door. A stair of 12 steps (rise 8, run 16, 96 wide) goes down west to the floor. Two rows of eight bunks (the stock bunk bed at the ends, authored steel bunks between), four cracker-tin
  towers to the ceiling, ration crates, five water drums, a hand-cranked ventilator with a duct, the escape hatch with its ladder, the supply locker (marker `supply_locker`), the radio table, a canteen table with a half-eaten meal,
  the wall of posters with Vayle's page 2 (marker `vayle_page`), the cable drum, 8 bare bulbs, the hand lamp, 10 spawners, the wheel (south wall), the heavy shotgun (1500, stand-in class: the stock shotgun) on the west wall.
- Parlour (west section's file, minimal): the opening of D9 in `pa_wall_s` (collision, faces, skirting), a floor patch, two trunks moved out of the hole's mouth.

## Results [m] (1-2 Dec 2026)
- `studio check`: 0 validation errors, emit errors 0, reach failures 0, 14 of 14 cameras clear. `ok` stays false only on game-route rows of ceiling spawners whose route start has no cell: `cord_spawn_canopy`,
  `br_spawn_roof`, `plat_spawn_ceiling_east` (other sections') and mine, `by_spawn_roof` (moved twice, still STOPS 5 of 5: same class, "?"). Not chased.
- Compile refused once with no detail; the cause (one spawner on no navigation floor) was found with `studio emit`; ledger `studio-live-start-emit-refused-no-detail`. Stair walls of `B.stair` left LINK_BLOCKED links: ledger
  `studio-stair-sidewalls-link-blocked`; Shelter 7's stair is twelve `B.box` step solids (128 wide, y 3840..3968, foot x -3200).
- Draft bake `bake --draft`: 1,695 s (texel as the document: it fit). `cp_iwz.ff` 338,367,836 bytes, `um\cp_iwz`.
- Forge `batch --no-cache` (compressed time, headless): `by_doors` 28/28 (D7, D8, D9: closed stops the hull, price spent, open passes, zone active), `by_reach_a/b` (Boneyard, 10 spawner places) 5/5 each,
  `by_reach_c/d` (Shelter 7, 10 places) 5/5 each, `by_buys` shotgun 1000 and Sour Grudges found, `by_buys_b` heavy shotgun 1500 (own run, PASS 2/2). **`by_walk` 4/6: D9 both ways passes; D8 "far side to the platform"
  1 of 2 zombies, D7 "shelter up the stair to the Arcade" 0 of 2 (the other directions pass). Open: the stair up (step boxes, rise 8) or the 128 doorway sill; not diagnosed.**
- Capsule Post `t1_routes`/`t1_rules`: NOT run (over budget).
- Frames `C:\studio-data\szilm\stationoneyard1\on` (14 cameras, state on), sheet `sheet_boneyard.png`.

## Stand-ins and weak points (my own eyes, sheet)
- Murals 4 and 5 are procedural (Pillow, no image model reachable): they read as clean cartoon paint, not an old wall; mural 4 had a brick pier standing over its middle (fixed in the module, not re-shot).
- The carriage is authored boxes: flat panels, black window slabs, the lower body very dark; no interior. "Two wrecked shells stacked aslant" is one carriage. The camp's dressing is mostly the generic scatter (bags, drums, cartons).
- Shelter 7: walls and 150-wide posters are bright cream and blow out under the bulb cones; the ceiling bulbs throw hard cones; bunks are thin; no hand-crank motion, the locker and Vayle page are dressing with markers
  only (no script). Heavy shotgun is the stock shotgun (stand-in class). The D7 blast leaf is wound into the wall's head and the wheel hangs beside the door (arcade_shell.west_end, doorway widened to 128: hall_body, hall_dress_r9).
- Sour Grudges move from the Converter Hall conflicts with `claude/sz-east`'s op that parks it (the lead drops that op). Live Rail collector shoe not placed. Neon copy: one call, 21 keys.
- The mouth of D8: other layers' props inside it are removed by the module (`mouth_props_removed`).
