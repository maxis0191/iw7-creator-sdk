# X1: the Lodestar Exchange and the Staff Stair and Dock (bible zones 13 and 18), first pass (worker S-X, 2 Dec 2026)

Branch `claude/sz-exchange` (from `claude/sz-film` 6dbac74, merged with `claude/sz-east` 57abda0: the Converter Hall and its D16 vestibule are the Exchange's neighbour). Modules `film/exch_hall.py`, `film/exch_stair.py`, helpers `film/exch_common.py`,
stock bounds `film/exch_parts.py` (+ `parts_exch.json`), Neon copy `film/exch_copy.json` (37 lines, one batch, brief in `C:\studio-data\sz\film\station\exchange\copy`), plans `film/plans/exchange/` (`make_plans.py` writes them),
base edits `film/edits/exchange.json`. Called by `station_doc.build` after `east_hall.build`. Data `C:\studio-data\sz\film\station\exchange`. **[m]** measured, **[b]** built, not proven.

## Built
- **Order of the base edits** (`edits/ORDER`): `fare doors esc north west post plat east exchange`. `post` before `east` and `exchange`: the overlay writes the hatch markers with their new zone names; `plat` before `east`: plat's perk swap
  takes Racin' Stripes at (2630, 2900), which stands inside the generator room that `east` removes (the first compose of the merged tree stopped on it; the lead's `east` branch ran with its own copy of `edits/`).
- **Exchange** (x 3000..4200, y 3200..4000, floor -320, ceiling -32, 288 high; the box of the bible is y 3000..4000, but y 3000..3200 holds the Converter Hall's D16 vestibule, so the room starts at the vestibule's wall y 3184..3200).
  Lobby (x 3000..3279): D16 arrives at the south-west corner, the staff door D17 in the west wall (y 3790..3910, 1500); the operator's cord switchboard on the west wall (24 jacks by 4 rows, cords, lamp strip, two chairs, a radio and a phone);
  ZERO's three green-screen terminals along the north wall (desk, CRT, emissive screen with the Neon lines, stool), a sign-in lectern by D16. South strip (y 3200..3340): Baker's Dozens on the south wall at x 3300 facing north (tiled bay,
  enamel plaque `BAKERS CANTEEN - NIGHT`), the SMG wall buy at x 3440 (1500, chalk mark, plate), two riser doors in the south and north walls (x 3598..3662, wall spawners), three lifted floor tiles (cable trenches, ground spawners).
  Rack field (x 3279..3841): seven rows of authored relay racks, 22 deep, 30 wide each, 96 high (frame, six shelves, relay rows with coloured windows, brass comb, yellow head band), three states (whole, stripped with hanging cable, burnt),
  rows 0, 2, 4, 6 facing east and the others west, so aisles A, C, E are front to front and B, D, F back to back; aisles 68 clear, six aisle plates at both ends, bank tags on four rack ends, cross passes at staggered places,
  cable ladders over the two main cross passes and over every row (yellow Lodestar steel with black bundles), the north riser's yellow trunk; one rack has the empty core bay (red lacquer back, hanging cables, the tag `CORE BAY - SIGNED OUT`, an amber beacon: hook H7).
  East pass (x 3841..3930) with three doors in the wing's partition (x 3930..3946): the **supervisor's glass office** (steel-framed glass on two sides, desk, chair, lamp, telephone, CRT, filing cabinets, roster board, clock),
  the **tape library** (two authored tape units with vacuum columns and two reels each, tape shelves on two walls, a table with the cleaning kit), the **print room** (a line printer, the fan-fold stack behind it,
  the printed sheet falling in folds, and a height field of green-bar and white fan-fold paper over the whole floor, 7 to 24 deep, render only: knee-deep as the bible says).
  Capsule Post: the hatch SIGNALS keeps its place on the north wall (3320, 4000), zone `exchange`; its tube hangs along y 3940 at z -73 from x 3320 to the west wall; nothing taller than 100 stands under that band (the terminals are 56 high).
  12 spawners (3 floor trenches, 2 riser walls, tape wall, print floor, lobby, pass, 2 ceiling trays, north floor), 31 lights (power group aisle bars and tubes; emergency: exit signs, red and amber lamps, the hatch lamp), 10 cameras `ex_*`.
- **Staff Stair and Dock** (x 2200..3000, y 3700..4000): from the Post's east wall (the opening D17 of the north section, `north_post.D17_OPEN = True`, steel frame left round it) a landing at z 0, then the stock flight:
  40 treads rise 8 run 16, 112 wide, 640 long for 320 of fall, going down eastward along the centre line y 3850; solid masses north and south of it hide the Capsule Post's tube lane (SIGNALS>HALL: y 3940, rising at x 2436 to z 275);
  a sloped soffit follows the flight (200 over the treads at the top, 288 at the foot); a dado of green gloss with Lodestar's yellow stencil band, a yellow handrail, conduit and a tray under the soffit, an extinguisher,
  level marks, caged bulbs; at the foot the **dock apron** (x 2872..2984 at -320): the roller shutter in the south wall (BAY 02), dock plate, bumpers, bollards, a pallet stack with its clipboard, a hand truck, a cable spool, a barrel,
  the time clock and the card rack (three shifts, eight slots each, some cards missing) on the end of the north mass, the cage door D17 (1500, zones `staff_stair`/`exchange`, hazard jambs, buzzer, notice) in the Exchange's west wall.
  The Post and the stair are one zone chain by `B.link police_post staff_stair` (no door: the staff stair is free from the Post, the price is the cage door at its foot). 4 spawners (dock floor, shutter wall, north chase wall, soffit ceiling), 8 lights, 3 cameras.
- **Edits to other sections' files (named)**: `north_post.py` (D17 opening, flag `D17_OPEN`), `east_hall.py` (D16's zone `control_room` -> `exchange`), `plans/east/make_plans.py` and `ea_doors.json` (the same zone), `sz_post_tubes.py`
  (SIGNALS hatch zone; the GENERATOR>SIGNALS lane at x 2488 goes over the stair at Z_HIGH instead of 96 above its treads at Z_GEN: +4 pieces, 124 rows), `base_rooms.py` (the composer: `remove_room` prunes the audio layout through the in-memory copy;
  before, an earlier section's `set_audio` held the file in memory and flushed it over the prune, so `control_room` stayed in the audio layout 20 times).

## Proof [m] (compressed time, headless, `forge batch --no-cache`; nothing played in real time)
- Last build (`station_build.sh`, 2 Dec, doc rebuilt from the composed base): `studio check` has no error of ours; the only entry-rule finding is the lead's canonical Arcade `SPAWN_CARRY_BLOCKED (3455, 1500)`, which stops `station_build.sh` at its check step, so compile and bake ran with the named allowance `--gate-allow SPAWN_CARRY_BLOCKED:arcade` (nothing else allowed; the earlier `LINK_BLOCKED` was the old room's east wall, now cut by two `B.replace` layers over the old footprint). Draft bake at the default texel (no `SZ_BAKE_TEXEL`): 2,126 s on a shared machine; usermap `C:\studio-data\sz\film\station\exchange\um\cp_iwz`, 330,857,564 bytes.
- Forge, `film/plans/exchange/batch_exchange.json`: **10 of 10**. `x1_doors` 20/20 (D17 1500 and D16 1250: closed, price spent, open, Exchange active), `x1_stairs` 2/2 (both ways), `x1_stair_zone` 4/4, `x1_ex_a..d` 3/3 each (all 12 Exchange spawner places reach a player in the south strip), `x1_buys` 4/4 (SMG 1500; Baker's Dozens sells after the breaker), `x1_route_fwd` 1/1 (Post to the breaker through the stair, D17, the Exchange and D16), `x1_route_rev` 1/1 (Platform A east end to the player at the Post door, one walk of 111 s).
- Capsule Post: `t1_routes` **224/224**, `t1_rules` **39/39** (plans generated from the composed base).
- Frames: 13 cameras `ex_*`, `C:\studio-data\sz\film\station\exchange\f1\on`, sheet `C:\studio-data\sz\film\station\exchange\sheet_exchange.png` (first pass in `f1_pass1`).
- **Blind review** (`blind_review.py`, `C:\studio-data\sz\film\review_x1`, 3 independent reviewers, the anchors of review 9: 5 Arcade round-8 frames and the 10 stock frames, 28 frames shuffled): **Exchange and Staff Stair 4.62** (sense of place 4.85, readability 5.87, density 4.15, lighting 4.10, materials 4.15; shipped 0 %), Arcade round 8 anchor 7.55, stock 7.79. Below the 6.0 bar of FINISH.md. What all three name: a saturated PURPLE cast on the rack sides, ceilings and floors (ex_aisle_a, ex_aisle_d, ex_cross, ex_d16, ex_perk); blank dark rack backs as slabs; oversized stucco wall texture; the paper floor of the print room (3.0, the worst frame); bare stair walls.

## Open items (for the whole-map integration)
1. **Purple cast: not solved.** I changed the rack frames from `w/metal_painted_02_dark` to `w/metal_painted_04` and the aisle bars from 4200 K to 3300 K, rebuilt and re-shot: the reviewers still see the same purple. So it is not the metal and not the bar colour. Suspects, not measured: the old `control_room` lighting row went with `remove_room`, so the room may take the map default, and the `exchange` and `staff_stair` zones have no `zone_visions` row; or the red emergency lamps plus the blue tape-room tubes bouncing in the baked light. Next step: `light_measure.py` on one frame and a `zone_visions` row for the two zones.
2. **Zombies removed 5.5 s after the spawn on Platform A (data, not explained).** Run `C:\forge-run\runs\20261202-004412-0602-x1_route\run1`, second chase (`z_plat`, started at game time 729,500 ms right after the player's teleport to the Post door (2210, 3850)): both zombies were removed at 735,000 and 735,050 ms (5.5 s and 5.75 s into the chase), at (2208.9, 1968.2, -319.9) and (2190.7, 1991.3, -319.9), 40 to 60 units west and south of their spawner (2250, 2000, -319), still on the platform deck, speed 38 to 59, navigation offset 0.125 (on the floor), health full; the game log reads `attacker` set, `mod=none`. That place lies in the zone `platform_a` (box x -2400..2400, y 1200..2400); the zone had no player in it and was probably inactive after the teleport (not read from the game: the run has no `g1_zone` probe). No kill volume of the layout covers either point. They walked west, away from D11 (x 2408), for those 5.5 s. A second case at 45.25 s in `x1_probe_b` (positions (3056, 2557, -230) and (3063, 2599, -251), the hall's gantry stair, player 1,550 away) fits the stock distance cleanup the lead names. `x1_route_rev` marks its zombies `dont_cleanup` (library `szx`, `plans/exchange/lib/szx.gsc`) and passes: the walk is proven with the cleanup off; the 5.5 s removal is not proven to be the same thing.

## Stand-ins and not done
Racks, tape units, printer, switchboard and terminals are authored with flat painted materials: the template zones have no relay rack, tape drive, line printer or cord switchboard model, and no blend layers were painted (K1's method
for the stock-material parts was not applied to them); the relay clicking in waves, the tape reels turning, the printer printing and the green lines scrolling are static; no Strand tapes, no printer secret, no Live Rail cable drum,
no H7 quest script; the cage door is the stock blocker (its bars are not drawn); the hatch id is still `SIGNALS` (wave 3 renames it); the Fare Hall's pier for Baker's Dozens (x 382, y 3750) is now empty; the SMG sells at 1500 like the
platform's (1250) one: the same weapon at two prices, as the bible has it; not blind reviewed; nothing here was played in real time.

## Purple cast: measured by Q1 (2 Dec 2026), not solved

Purple pixel share (`film/cast_measure.py`; R and B above G by more than 8, B within 25 % of R) on `ex_aisle_a / ex_cross / ex_perk / ex_super`, one live session each, same cameras:

| Variant | aisle_a | cross | perk | super |
|---|---|---|---|---|
| as built (draft bake) | 0.43 | 0.64 | 0.20 | 0.21 |
| zone ambient room 0.9/0.9/0.95, warm 0.72/0.62/0.45, grey 0.62 | same to 3 digits | | | |
| the three violet lights `light_1..3` (Converter Hall arcs) removed | 0.00 | 0.00 | 0.00 | 0.00 |
| those lights engine-only (bake False), fresh whole-map bake | 0.43 | 0.52 | 0.19 | |
| the same with shadows=True | 0.43 | 0.52 | 0.19 | |
| trim `w/metal_painted_04` -> `w/metal_painted_grey_03` | 0.36 | 0.53 | 0.19 | |

Frames: `C:\studio-data\sz\film\station\light\exp\{f,g,h}` (`f\{on,warm,grey}`, `g\{on,nov,sh}`, `h\{on,arcsh,mgrey}`). Reading: the room colour is not the cause; the arc lights are necessary for the purple (deleting them removes it);
making them engine-only, shadowed, or changing the trim material does not remove it. What is not measured: how the arcs reach the racks (radius 520 against 560 or more of distance), and whether the lilac needs light and
material together. Next probe: arcs deleted in the head, then re-added one at a time; `studio light --at <rack end-panel point> --normal` for the per-light share.
