# T2: the Terminus, second pass (2 Dec 2026)

Worker T2, branch `claude/sz-term2` (from `claude/sz-film` 690d510). Brief: the panel's 4.00 for the Terminus (FINISH 6), the concept
`C:\studio-data\sz\film\concept\terminus.png`, T1-TERMINUS. Frames: `C:\studio-data\sz\film\terminus2\`. **[m]** measured, **[b]** built but not proven.

## Finding before the plan: which grade the panel's frames had

The panel's two Terminus frames (`station\light\frames\terminus\term_arrival.png`, `term_long.png`) were shot on the whole-map document with the
STATION's lit vision (auto exposure -2.5: mean luma about 0.13, grey-green dark). The rider in the game gets the room's own vision `term` (T1: mean 0.57).
T1's own look-copy frames (`terminus\pass5\sheet.jpg`) are much brighter than what the panel scored. Part of the 4.00 is the grade; the rest is the
room, which is what this pass fixes. The frames of this pass are shot on a look copy (lit vision = `term`), the rider's view, as T1's were.

## What the concept has that the room lacked (differences, with the frames of 2 Dec)

| # | concept | the room (T1; `station\light\frames\terminus\*`, `terminus\pass5\sheet.jpg`) | change (T2) |
|---|---|---|---|
| 1 | paper: pale cream and mint bars 30 units tall, soft, a ledger under the tint, creases with perforation, light pillowing, a mottle | 16 hard bars of 8 units, one picture on everything: "the same repeating green stripe" | `terminus_paper.py`: new colour + normal maps, bars of 32, sheets of 128 with crease lines, pillow shading, mottle; two variants (west / east halves) |
| 2 | black smears | the dot-matrix ink blocks (back wall, deck bay) T1 added to darken the machine's backdrop read as "black smear stretching artifacts" | removed (`INK` default off) |
| 3 | footprints: clean pairs about 40 long, two lengths apart, walking to the edge | 63 decals of a 96-unit sheet holding 12 tiny pairs: a carpet pattern at eye height, stretched stripes through it | `terminus_prints.py`: ten 280-unit fields composed from the 12 cut-out pairs, staggered, jittered, turned, some faded, clear of post / arrival / columns / benches |
| 4 | the light: a row of visible fluorescent fixtures running into perspective | 15 black sticks (`ceiling_tube` renders dark in the room) | housings + emissive diffusers, two rows of ten, each with its baked light |
| 5 | the machine's post | three red boxes: "the red pedestal looks like a placeholder" | turned pedestal (lathe meshes: base mouldings, rings, plate) in red oxide and iron |
| 6 | the projected second platform large, on the long wall, the numbered leader 8 .. 2 with dotted lines at the wall's foot | 384 x 216 reel; leaders 32 units on the deck edge | 576 x 324 reel, shifted west of the machine so the beam crosses the room; leaders 46 units on the far wall's plinth band with dotted leaders |
| 7 | the hung sign and the clock are big and read from far | 216 x 42 sign, clock scale 2.6 | 288 x 56 sign, 136 x 38 board, clock 3.2 |
| 8 | the concept's framing | no camera like it | `term_concept` (from behind the machine, down the platform) |

Also in the build: loose fan-fold spills on the deck (7 stacks), plinth and capital on the five columns, raised crease ridges at the sheet joints of the far wall,
back wall and ceiling (`creases`, offset `SZ_TERMINUS_CREASE`).

## Route

`terminus2\shoot.sh <out>`: regenerate the look document (`terminus.py --look`, lean: B1's old Arcade layers dropped from the look copy), `live sync` into the open
session of `terminus2\doc_look`, `live power on`, `live shot` each camera. Minutes per iteration: see "Route measured" below.
