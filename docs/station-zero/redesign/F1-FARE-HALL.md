# F1: the Fare Hall (bible zone 2), built as the Arcade was (worker F1, 29 Nov 2026)

Branch `claude/sz-fare` (= `claude/sz-film`, the Arcade at round 9). Module `film/fare_hall.py`, its layers prefixed `fare_`, called by
`station_doc.build` after `l2_lights.apply`. Data `C:\studio-data\sz\film\station\fare`. **[m]** measured, **[b]** built, not proven, **[a]** a decision.

## 1. What the base has in this box (read first, [m] from `station\base`)

- The generator's `ticket_hall` is x -1200..400, y 3200..4400 plus a street stub (x -304..112, y 4400..4448) and a stub stair (z 16..96) up to y 4600.
  The bible box is x -1200..1000, y 3200..4600 (2200 x 1400): the base hall is 1600 x 1200 and is widened east by 600 and north by 200.
- Doors already in the base: **D3** `d_hall_stair_a` (south wall y 3200, x -696..-504, z 0..224, 750), **D6** `d_stair_b_hall` (west wall x -1200,
  y 3216..3392, 750: the Breach's door), **D4** `door_D4` (west wall, the Arcade's). **D1** (the Cordon) and **D5** (the Police Post) lead to zones
  that do not exist; a Studio `door` needs two zones, so, as the Arcade's Shelter 7 blast door, they are closed, dressed doorways with an anchor, said under "not done".
- Gameplay rows that cannot be removed by a layer (BASED.md: rows are only appended) and stay where they are: four starts y 3880 (x -700..-280);
  hall spawners (-96,4416) (-1120,4300) (320,4320) (-1100,3480) ground, wall (-1136,3480) and (336,3300), ceiling (-400,4300,320);
  perks Baker's Dozens (382,3750) and Double Takes (382,4200), the mystery wheel (380,3300), the chalk-pistol wall buy. The design is built around them.
- 21 baked omni lights of the old room (12 `lamp_cool` on a 4 x 3 grid x -1000..200, y 3400/3800/4200, z 298/314, 4 dead; 5 `hint_glow`; 3 emergency): no layer can drop them.

## 2. Layout [a]

Inner faces: west x -1200 (the Arcade's wall, shared), south y 3200 (the base's wall, D3 and D6 in it), east x 984 (wall 984..1000), north y 4584 (wall 4584..4600). Floor z 0, slab 320.

(filled in with the build)
