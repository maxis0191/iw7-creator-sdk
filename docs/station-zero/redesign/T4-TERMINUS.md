# T4: the Terminus, fourth pass (2 Dec 2026)

Worker T4, branch `claude/sz-term4` (from `claude/sz-film` 5624288). Brief: rebuild the room with the Arcade's method (authored architecture, own tile pictures, colonnade, identity).
**[m]** measured, **[b]** built but not proven.

## What changed
- `film/terminus_arch.py` (default, `SZ_TERMINUS_ARCH=0` builds T3's room): same footprint, ids, marker, arrival slots, machine, screen and beam, 23:47 clock, keep-out guard (`terminus_stock.place`).
  Reuses `shellparts` (loft, bevel_box, strip, Soup) through the Kit of `north_common` and `terminus_stock` helpers by import; no shared function changed.
- Colonnades at the 288 pitch: back row (48 wide, with a wall pilaster behind each) and a front row at y -4832 (40 wide, between the Forge hull-trace rows, none at the east end where term_long stands);
  plinth, green tile shaft, bullnose, route band, cream shaft, flared capital; architraves and a cross-beam at every column line: a coffered ceiling whose bays hold emissive light panels with baked lights.
- Walls: cream glazed tile, bottle-green dado with a bullnose cap and a glazed oxblood route band, grime bands at the foot, stepped cornice, stains. Far wall stays cream (green read black there).
- Floor: terrazzo/quarry picture (16-unit tiles), yellow tactile strip with domes, stone coping and a tiled platform fascia, wear/grime decals along the walks.
- Identity: ticket office (counter, brass grille, hood, TICKETS), news kiosk (striped awning, magazine rack), framed route map, lit departures board, "047 · TERMINUS" tablets, a sealed west exit portal with roll shutter and EXIT.
- Pictures: `film/terminus_tiles.py` (decals, signs) and `film/terminus_tiles2.py` (pass 2: 1024 px wall/dado/band/floor tiles, bevelled edges, normal maps, per-tile tone and gloss, dirty grout, chips, dirt mottle).
- Pass 2 light: pools radius 102 at 1.35x intensity, vision exposure -0.4 -> -0.8, the projector's own cool rim light, a red-oxide post top with a brass rim. `term_long` moved to y YE+50 (it stood inside a column line).

## Proof
- Frames (forced final bake `bake --final --force`, 239 s + sync 284 s, then `shoot_final.sh`): `C:\studio-data\sz\film\terminus4\final2\` (pass 2, final); `terminus4\final\` is the pass-1 final; draft iterations `p1`..`p5`.
- `studio check` ok on the Terminus doc: networked entities **487** (not raised). Whole-map doc (`terminus4\st\doc`): check ok, 637 networked.
- Forge on the whole-map doc, state p4 (before the pass-2 materials/light; no prop, clip or entity near a hull point changed after it, so not re-run): **t1_buy PASS 13/13 steps, 34/34; t1_trip PASS 27/27, 31/31**. `terminus4\proof\fb2_t1buy_t1trip_p4state.json`.
- Shot before Forge, as T3 found Forge closes the live session.

## Not done / limits
- The 047 hung sign (x -10632, y -4900, z 165) is partly behind a column in term_concept and arrival; fully read in term_long and term_machine.
- Dado grime bands are hard-edged rectangles on columns (two bands, no gradient).
- Pass-2 frames were not panel-reviewed by the worker; Forge not re-run on the pass-2 state.
- The paper-pile models are not used; stock heaps are only 6 places.
