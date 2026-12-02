# B1: the Breach, look rebuild (2 Dec 2026)

Worker B1, branch `claude/sz-breach1` (from `claude/sz-film` 38c4c00). Panel baseline 4.00 (integ7): "flat mud-brown stairs, no detail or props", "mostly ceiling, no context of place".
Data `C:\studio-data\sz\film\breach1\`. Method as V1: `breach_doc.py --lean` (look-only doc), `studio live start --look-only`, `shoot_draft.sh`.

## What the Breach is
Lodestar's 1983 excavation: the site stair Lodestar built for its excavation (stone treads, steel tube site rails, hazard paint), cut through three eras of wall (1893 glazed brick, 1931 brick, rubble, 1978 tile), shored with timber and lit by work lamps.
- Treads: stock stone (`concrete_curb_dry_01`) instead of the walnut planks; iron nosing on every tread, Lodestar yellow nosing at the head of each 12 (four flights).
- Balustrade: hazard-yellow handrail, steel tube rail, balusters and tube posts along both walls on the slope, broken at the buy and at the cuts.
- Roof: corrugated lagging (`metal_corrugated_01`) under the shoring frames, two timber purlins and a vent trunk along the slope, cables swagged between frames.
- The two breach cuts (where the chute spawners come out): opened in the wall face, dark recess, broken brick lips, timber lintel and jambs, spoil slope and rubble on the treads below.
- Work camp on the treads near the walls (crates, sandbags, barrels, wheelbarrow, spool, pallets, tarp, hard hats, cones, signs), keep-out list for spawners, the buy and thresholds; middle of the ramp stays open.
- Light: eight work lamps hung low on cables (pools on the treads), four caged bulkheads on the walls, a lantern, the cold caged bar at the head.
- Cameras: `west_breach_top` now looks down the flight from the head (pitch +9; it looked up at the ceiling), `foot` up the flight, `mid` at the north breach cut.

Code: `west_breach.py` (`tz`, `put`, `stairdress`, `ceiling_dress`, `holes`, `dressing`, `lights`, `cameras`), `breach_doc.py`.
Proof: see the commit log; drafts are look-only, not final bakes.
