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

## Proof
(see the end of this page: filled with the numbers of the last run)

## Stand-ins and not done
Racks, tape units, printer, switchboard and terminals are authored with flat painted materials: the template zones have no relay rack, tape drive, line printer or cord switchboard model, and no blend layers were painted (K1's method
for the stock-material parts was not applied to them); the relay clicking in waves, the tape reels turning, the printer printing and the green lines scrolling are static; no Strand tapes, no printer secret, no Live Rail cable drum,
no H7 quest script; the cage door is the stock blocker (its bars are not drawn); the hatch id is still `SIGNALS` (wave 3 renames it); the Fare Hall's pier for Baker's Dozens (x 382, y 3750) is now empty; the SMG sells at 1500 like the
platform's (1250) one: the same weapon at two prices, as the bible has it; not blind reviewed; nothing here was played in real time.
