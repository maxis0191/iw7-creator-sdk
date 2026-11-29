# R9: density measured the way stock has it, and the gap closed (29 Nov 2026)

Tool: `film/density_measure.py` (reads the control room's stock prefab `ctl_subway_east_lay`, the cp_disco world database for the shop boxes, and a Studio document's layers; no game).
Same function on both sides, nothing tuned to the document. Units are inches; "per 10k" = per 100 x 100 units of floor (K1's unit; 0.1 per 1,000); "per m wall" = per 39.37 units of the
measuring box's perimeter. Classes are by model name, first hit wins: **ceiling** (hanging tubes and lamps, wire bundles, hanging wires), **wall** (cables, pipes, conduit, fuse boxes, panels,
vents, speakers, signs, posters, clocks, emergency lights, hoses, extinguishers), **floor** (litter, bags, boxes, bins, paper, bottles, flyers, clothes, pallets, tools), **other** (structure,
furniture, vehicles, trade goods). Stock place = K1's platforms box (50..1110 x 2300..3180, floor level 280), 285 static models (K1's count, reproduced). Arcade hall = the floor between the
walls (x -2984..-1216, y 3752..4232); shops = each unit's x range, y 4232..4600. Decals: stock's wear is world-surface blend and decal area (K1 m1: decal materials 0.48 % of the platforms'
surface area, plus the blend layers); the Arcade hall has 0 decal records (its wear is layered tile), unchanged in R9: wear decals are not part of this pass.

## Before (round 8)

| place | floor_units2 | wall_m | props | distinct | floor | wall | ceiling | other | props_per_10k | floor_per_10k | wall_per_m | ceiling_per_10k | decals |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stock platforms (K1 box) | 932800 | 98.6 | 285 | 82 | 176 | 40 | 14 | 55 | 3.06 | 1.89 | 0.41 | 0.15 | None |
| Arcade hall | 848640 | 114.2 | 242 | 53 | 153 | 24 | 33 | 32 | 2.85 | 1.8 | 0.21 | 0.39 | 0 |
| Arcade needle_drop | 117760 | 35.0 | 46 | 26 | 5 | 8 | 5 | 28 | 3.91 | 0.42 | 0.23 | 0.42 | 83 |
| Arcade copy_stop | 239200 | 51.7 | 62 | 25 | 15 | 4 | 8 | 35 | 2.59 | 0.63 | 0.08 | 0.33 | 17 |
| Arcade hole_nine | 117760 | 35.0 | 135 | 25 | 17 | 3 | 5 | 110 | 11.46 | 1.44 | 0.09 | 0.42 | 0 |
| Arcade heel_key | 117760 | 35.0 | 82 | 25 | 7 | 4 | 4 | 67 | 6.96 | 0.59 | 0.11 | 0.34 | 14 |

Stock shops (K1's boxes, mostly facades and the market's goods) for reference, same measure:

| place | floor_units2 | wall_m | props | distinct | floor | wall | ceiling | other | props_per_10k | floor_per_10k | wall_per_m | ceiling_per_10k | decals |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stock shop market | 216300 | 47.5 | 670 | 31 | 628 | 3 | 0 | 39 | 30.98 | 29.03 | 0.06 | 0.0 | None |
| stock shop tl_lounge | 159600 | 40.6 | 136 | 37 | 22 | 19 | 0 | 95 | 8.52 | 1.38 | 0.47 | 0.0 | None |
| stock shop pinkcat | 310800 | 58.9 | 203 | 60 | 48 | 4 | 4 | 147 | 6.53 | 1.54 | 0.07 | 0.13 | None |
| stock shop pizzeria | 184800 | 43.7 | 51 | 18 | 0 | 10 | 0 | 41 | 2.76 | 0.0 | 0.23 | 0.0 | None |
| stock shop crankshaft | 197400 | 45.2 | 18 | 13 | 4 | 8 | 0 | 6 | 0.91 | 0.2 | 0.18 | 0.0 | None |

## After (round 9)

| place | floor_units2 | wall_m | props | distinct | floor | wall | ceiling | other | props_per_10k | floor_per_10k | wall_per_m | ceiling_per_10k | decals |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stock platforms (K1 box) | 932800 | 98.6 | 285 | 82 | 176 | 40 | 14 | 55 | 3.06 | 1.89 | 0.41 | 0.15 | None |
| Arcade hall | 848640 | 114.2 | 330 | 74 | 190 | 75 | 33 | 32 | 3.89 | 2.24 | 0.66 | 0.39 | 0 |
| Arcade needle_drop | 117760 | 35.0 | 51 | 31 | 5 | 13 | 5 | 28 | 4.33 | 0.42 | 0.37 | 0.42 | 83 |
| Arcade copy_stop | 239200 | 51.7 | 71 | 32 | 19 | 7 | 8 | 37 | 2.97 | 0.79 | 0.14 | 0.33 | 17 |
| Arcade hole_nine | 117760 | 35.0 | 138 | 28 | 17 | 6 | 5 | 110 | 11.72 | 1.44 | 0.17 | 0.42 | 0 |
| Arcade heel_key | 117760 | 35.0 | 86 | 29 | 7 | 8 | 4 | 67 | 7.3 | 0.59 | 0.23 | 0.34 | 14 |

## Reading

- Hall, all props: 2.85 -> 3.89 per 10k (stock 3.06). Floor clutter 1.80 -> 2.24 (stock 1.89). Wall dressing 0.21 -> 0.66 per m (stock 0.41): round 8's gap was the wall, by half; the floor was
  near stock by count but not placed with a cause. Ceiling dressing was already above stock (0.39 against 0.15) and is untouched.
- The hall now sits above stock on wall dressing on purpose: stock carries much of its wall detail in world geometry and blend decals that a model count does not see (pipes, ducts and panels as
  brushes); the reviewers' words were "bare wall", "large plain wall planes", "empty floor", "sparse litter".
- Shops (the Arcade's, per unit): wall dressing Copy Stop 0.08 -> 0.14, Hole Nine 0.09 -> 0.17, Heel & Key 0.11 -> 0.20, Needle Drop 0.23 -> 0.34 per m (stock's shop boxes 0.06 to 0.47).
  The shops' goods density was already above stock's facades (Hole Nine 11.7, Heel & Key 7.3 per 10k).

## What was placed (`film/hall_dress_r9.py`, `parts_r9.json` holds the bounds and backs read off `python -m store show` sheets)

Wall (52 hall props, 7 more in shops partitions and Needle Drop; all static, no collision):
south wall: conduit run `industrial_conduit_metal_1_straight_128` x5 (pitch 90, scale 3) at z 229 above the speakers with three `_straight_64` risers and three `conduit_metal_outlet_box`
junctions; `ship_hallway_fuse_box` x4, `ow_sign03` (hazardous voltage plate) x4, `emergency_shutoff_sm_panel_01` x3, `cnd_electric_panels_vent_01_fac` x4, `mp_prison_firehose_01` x2,
`clk_fire_extinguisher_lrg_scaled` x2, `bi_wire_pipes` x2. West and east end walls: fuse box, hazard plate, vent, extinguisher, shut-off panel, fire-hose reel, rusty caution plate
(`p7_caution_metal_sign_rusty`). Column faces (the white tile between the orange band and the black collar): fuse boxes and shut-off panels on the north faces, hazard plates, `cp_town_pipes_guage`
and panels on the south faces. Ticket hall side of the east end: fuse box, panel. Needle Drop east wall: hose reel, fuse box, plate, panel, vent. Shop partitions (Copy Stop, Hole Nine, Heel & Key): ten
fuse boxes, vents, panels and plates between the units' own boards.
Floor (about 40): `cp_disco_trash_pile_01/02` heaps and `com_trashbag2_black` in the corners and at column feet, `p7_box_cardboard_*`/`com_cardboardbox02` boxes and
`container_cardboard_chinese_*` flattened cardboard along the south wall foot, the gala's `cp_disco_birthday_flyer` at the shops' kerb, `p7_debris_clothing_*` and hard hats on the way to the doors,
`glass_beer_bottle_fn_01_dlc1` at the kerb and the wall foot, one `sign_wet_floor` at the spill. Placed by clusters (corners, column feet, wall foot, kerb, doors), out of the gameplay clearances.

## Copy Stop inside view (arc_copy_stop_inside)

Counter top: own tiling material `sz_arcade_counter_top` (`tiles.counter_top`, 512 px, 192 units a repeat, seamless): blue laminate with a worn-through patch mottle, hairline scratches, coffee rings,
two cigarette burns and grit. Programme stacks: `sheaf()` (loose printed sheets, each a thin slab knocked out of square, the top sheet printed, its far corner curled) instead of one box. Stapler: base,
foot, anvil, hinge, lifted arm and slot instead of two slabs. Added on the staff-side strip of the counter's west end (the lens's foreground): `p7_cup_coffee_mug`, `misc_ashtray` with three
`food_trash_cigarettes` stubs, `characters_accessories_pencil`. The till (`cp_town_cash_register`), phone (`cp_town_desk_phone_01_black`) and order book stay as stock models. No stock stapler, paper tray
or lamp model fits the counter's remaining width (the counter is 26 deep and full from x -2210 to -2085).
