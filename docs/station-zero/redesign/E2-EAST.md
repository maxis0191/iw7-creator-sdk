# E2: the Signal Cabin and the Converter Hall (bible zones 10 and 12), first pass (worker S-E, 2 Dec 2026)

Branch `claude/sz-east` (from `claude/sz-film` 2144f37 + T0b). Modules `film/east_cabin.py`, `film/east_hall.py`, helpers `film/east_common.py`, stock part bounds `film/parts_east.json` (`east_parts.py` writes it), Neon copy `film/east_copy.json`
(one batch, `C:\studio-data\sz\film\station\east\copy`), plans `film/plans/east/` (`make_plans.py` writes them), base edits `film/edits/east.json` (in `edits/ORDER` after `north`). Called by `station_doc.build` after `north_cordon.build`.
Data `C:\studio-data\sz\film\station\east`. **[m]** measured, **[b]** built, not proven.

## Built

- **Signal Cabin** (x 2400..3000, y 1696..2400, floor -160, ceiling +32; replaces `maint_corridor`). The platform's east end wall (x 2400..2416) is rebuilt here (a Studio `replace` cut of the base's wall, then walls with collision): tile face with the platform's grade and courses on the platform
  side, **D11** (1000, y 1712..1888, z -320..-112) into a steel stair shaft (20 treads, rise 8 run 16, stock stair construction) up to the cabin floor, the long window (y 1936..2376, z -112..-16: render glass in steel mullions, a players-only clip so bullets pass), the lever frame (40 levers in colour bands,
  8 working with polished handles and brass plates in the Neon names, a locking bed), the illuminated track diagram, the signalwoman's desk with the register open at 23:44, a stove and kettle, the grey Lodestar desk with a one-line screen, a relay cupboard (a spawner place), D12 in the east wall,
  Deadeye Dewdrops on the east wall, the marksman rifle 1500 on the landing's south wall (`iw7_m1c_zm`, the engine's stand-in for the class), 6 spawners, 6 pendant and wall lights (emergency group), 6 cameras.
- **Converter Hall** (x 3000..4200, y 2200..3000 + the D16 vestibule y 3000..3200, floor -320, ceiling +32; replaces `generator_room`). **D12** (1250) lands on a steel plinth at -160 (nothing walkable under it) with a stock flight of 20 treads north along the west wall;
  G-2 (`iwz_g2_genset` from the `train` dump root, with its lockout tag); two wire cages with authored mercury-arc rectifiers (lofted glass bulb, pool, six arms, brass caps) and violet arc lights on the **power** group; a switchboard of eight black marble panels with brass meters and knife switches;
  the main power breaker (the base's interaction and model, moved to the south wall (4090, 2236) by the edit file); copper busbars on porcelain stand-offs, columns and girders; cable trench; transformers, drums, bench, ladder; a fuse board and green lamp; the shotgun 1250 on the north wall;
  **D14** dressed on the south wall (x 3800..3992), **D16** (1250, Studio door to `control_room` through the vestibule: the control room's south wall, which went with the old room's box, is rebuilt with D16's opening), 9 spawners, 14 lights, 6 cameras.
- **Capsule Post**: the GENERATOR hatch moved to the hall's south wall (3372, 2216) facing +y (`sz_post_tubes.HATCHES`); x 3372 is 2488 + 116 + 3 x 256, so the tube lane's pieces end on their elbows (no overlap visible in a room); its pocket (3372, 1892) is in the void between the cabin, the tunnel and the Car Barn. `sz_post_tubes.py rows` and `check <composed layout>`: ok.

## Base edits (`edits/east.json`)
`move_machine` Deadeye (3570, 3650) to the cabin (2968, 2060, -160) facing west, Sour Grudges (3350, 3182) to the hall's east wall (4160, 2900); `move`/ents ops for the power breaker's interaction, model and struct (the model keeps its pitch);
then `remove_room` `maint_corridor` and `generator_room`. **Order and Bon Voyages**: `plat.json` sends Bon Voyages to (2630, 2900) in `generator_room`; `remove_room` sweeps it and the composer refuses (`Conflict: sections plat and east both edit ...`). The west section's own move of
Bon Voyages to its Parlour must come first (`west` before `east` in ORDER) and plat's voyage half of the swap must change. The draft builds used a copy of `edits/` whose `plat.json` sends it to (-2800, 3200, -384); `edits/east.json` carries no stand-in.
