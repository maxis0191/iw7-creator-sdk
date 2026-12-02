# B2: the Car Barn and the Sump, finished (worker S-B2, 1 to 2 Dec 2026)

Branch `claude/sz-barn` (merged with `claude/sz-film`). Modules `film/barn_hall.py`, `film/sump_hall.py`, `film/barn_density.py`, `film/barn_doc.py` (section-only document), base edits `film/edits/barn.json` (records only), plans `film/plans/barn/`. Data `C:\studio-data\sz\film\station\barn` (the whole-station build is `st/`, usermap `st/um/cp_iwz`, scripts `st1.sh`, `st2.sh`).

## Build chain

`sh film/station_build.sh <data>/st` (compose, doc, `studio check`, compile, draft bake at texel 8, usermap). No `IWZ_GATE_ALLOW`, no texel override, no `BARN_*` environment: all removed. D15 costs 1500 through `edits/doors.json`.

## What was built or changed

- **Stairs**: every change of level is the stock construction (02-WORLD section 6): risers of 8, runs of 16. Pit flights 8 steps (64 of fall, 128 long), Sump pool flights 4 steps, the D15 landing flight 8 steps. The end walls that stood over the pit stair tops are gone.
- **Pits**: edges are 8 off the navigation lattice (S y 856..1000, N y 1848..1992); the floor of the hall is cut into seamless pieces (west slab, east slab, the strip between the pits), because a floor band cut across the whole width left a seam face along every hole edge that the route walk stopped against. The pit floors, the drain channel and the culvert floor are `B.floor`, not boxes: **the navigation makes cells only inside the regions of floors and stairs**, a box floor gets no nav (the pits had none).
- **Density** (`barn_density.py`): nothing stands over the pits and the drain, nor on the stair exits, nor in the north vent's pocket (a crate wall closed it). Props with a collision box get a nav exclusion from floor + 17 (see below).
- **Spawners placed**: `barn_spawn_pit_s`, `barn_spawn_pit_n`, `barn_spawn_drain`, `barn_spawn_paint` (inside the paint store). Balloons moved out of D15's mouth. Tunnel bed spawner (`plat_tunnel.py`) faces the cess (the landing wall was 53 units ahead).
- **Water**: the planes use the stock `w/cp_disco_sewage_running_water` over the black base (see open items).

## Floating cells, the cause (measured offline on the check's own findings)

An exclusion volume (`B.nav_exclude`) holds every cell whose z is within 16 of its range (`naverode.PAD_Z`). Litter exclusions started at floor + 3, so they also cut the floor cells; cells that overlapped a prop's top by a sliver were cut to slivers that stayed, floating 12 to 59 above the floor. From floor + 17 an exclusion takes only the cells on props, with a 32 margin (a cell is 32) and 1.7 of the footprint radius (a turned box reaches 0.71 of its longest side). The same rule explains why the first exclusions "worked": they were removing the floor under the litter.

## Check (no allowances)

0 emit errors, 0 reach failures, 0 entry-rule errors in the Barn and the Sump, no ZOMBIE_STOPS in them. The Parlour `DROP_ONLY_REGION` is gone after the merge. `studio check` still exits 1 on three ceiling spawners of other sections (`plat_spawn_ceiling_east`, `cord_spawn_canopy`, `br_spawn_roof`: a checker fault, queued for a tools worker); the chain was resumed at the compile with `--resume`. Warnings left: `HOLLOW_UNDER_NAV` 30 cells at the north pit's south wall: not a trap (measured: zombies of the pit walk out), Sump pool edge, others' zones.

## Forge batch (`plans/barn/batch_barn.json`, server, compressed time)

9 of 9 pass on `st/um/cp_iwz`: `barn_d13` (1250, closed blocks hull and zombies, four spawners reach the player), `barn_d15` (1500, catwalk door and grate), `barn_sump` (the six Sump spawners reach the player at the catwalk door, 6 of 6), `barn_pit_s`, `barn_pit_n`, `barn_drain` (2 of 2 each: climb the stairs and reach the player), `barn_buys` (LMG 2000 and rifle 1500 found and held), `p1_tunnel_e`, `p1_cess_loop`. The pit plans are one plan a spawner: zombies of a later chase in the same plan die after a few seconds (ledger `gamelab-plan-spawned-zombies-die-mid-chase`), which read as "4 of 6 reached". The pit stairs were walked both ways by the player (`move`, 13 of 13 steps). Position log of the pit_n pair: they leave by the west flight (z -384 to -320 in about 8 s) and walk on.

## Open items

- Heavy wall buy (Sump, 2000): no plan yet.
- Film acceptance batch (`canon/plans/batch_canon.json`) re-pointed at this usermap and the Capsule Post routes: not run.
- Sump floor is -416, not the bible's -448: no z limit found in `navgen` (no clamp in `navgen.py` or `try_navgen`); the old comment is unproven. A -448 build is one constant (`sump_hall.FLOOR`) and one build away.
- Water: see the ledger entry `studio-water-stock-material-untested`; the stock surface water techset is `w_l_ndw_blend_i0c0s0n0p0_nocast_osn` (sortKey 30, the translucent band, no colour stream in the vertex declaration `pp.ft0t0.fnn.ftt2.f`), so a generated blended surface should draw it; `sheet_barn2.png` (15 cameras, `frames11`, draft bake): in `sump_culvert` a rippled blue translucent surface draws at the bottom of the frame, so the stock water does draw on a generated surface; in `sump_door`, `sump_pool`, `sump_pumps` the pool reads as dark floor (the cameras look level across it). Not judged by an independent reviewer. `barn_d14` is mostly black with a strip of props: check that camera first.
- Draft bake only (texel 8, draft rays): the final bake is not done.
