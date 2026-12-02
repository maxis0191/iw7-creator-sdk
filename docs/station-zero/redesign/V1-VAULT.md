# V1: the Bellows Vault, second pass (2 Dec 2026)

Worker V1, branch `claude/sz-vault1` (from `claude/sz-film` 4c74c80). Brief: the whole-map panel scored the Vault 4.27 (FINISH 6): "huge empty floor with a smeared, blotchy stretched texture, no props or purpose".
**[m]** measured, **[b]** built but not proven. Data `C:\studio-data\sz\film\vault1\`.

## What changed (west_vault.py rewritten; ids, gameplay, markers, spawners, the lever wall, the organ, the intake and the first build's clips kept)
- Surfaces: stock IW7 only (lead's rule after the Terminus: procedural pictures scored 4.2-4.7). I first drew four tiling pictures (brick, chequer plate, iron, wall brick), the lead refused them, `vault_tiles.py` was deleted
  before any commit. Names: floor `w/concrete_tiles_01`, walls `w/brick_wall_16_red_worn` + `w/frag_brick_worn` piers, `w/plaster_wall_04_beige` upper wall, `w/concrete_curb_dry_01` stone, iron `w/metal_painted_02_dark`,
  plate `w/metal_trim_catwalk_sdf_01`, rust `w/metal_rusted_01`, ceiling `w/metal_corrugated_01`. No procedural art.
- The floor is no longer one 1184 x 1200 slab: four pieces, stock tiling floor, with chequer-plate bays (machine bay, runway from the door, control platform, lever platform), rails with sleepers and a buffer stop from D10, a drain channel with a grating (render relief of 2 units or less; the collision floor stays at -384).
- Architecture (shellparts-style solids): brick piers at a 200 pitch on the long walls (stone foot and cap, iron shoe), iron lattice trusses on the pier lines (chords, posts, diagonals) and two purlins, a stone cornice, D10 stone surround. Pier lines are symmetric about the drum (x -4450) so the duct trunk stands between two trusses.
- The drum: brick foundation (the old clip's footprint, clip unchanged) with a stone coping and an iron bedplate with bolts, two cast saddles (cheek pairs under the drum's arc) with rivets, tie rods, a wheel valve on the trunk, ducts hung under the trusses on hangers and flanged every 100, a flanged stub on the east wall where the Parlour's pipe leaves, a chain hoist (monorail, trolley, chain, hook) over the bay. Wheel, maker's plate, Lodestar graft as before.
- A control desk (cast desk, sloped panel, four levers, three gauges, clip) on a plate platform east of the lever wall.
- Dressing: oil drums (authored, clipped), a coal heap with a shovel and a brick bunker cheek, an ash heap, a tool bench with vice and a pegboard rack of hung tools, a shelf of fire buckets, a coal tub on the rails, steam risers with valves; no paper-pile model. Every solid prop passes a keep-out list (the 8 spawners, the lever use point, D10's threshold).
- Light: eight warm pendant work lamps (2300-2500 K) hung at z 150, BELOW the truss chords (the old lanterns sat above the beams, which smeared dappled shadow over the floor), a track-spot key on a rod aimed at the drum's east face (`bake='bounce'`, as the Terminus machine key), the lever beacon, the gallery bulkhead and the door sconce as before.
- Cameras: the four names kept, eye 60 over the floor (z -324), pitch 0 (were 4 to 14 degrees down: half of every frame was floor), from the door, the lever, the wheel and the SE corner.
- `vault_doc.py`: builds the whole-map look document (`--lean` only for reading: a lean copy does not pass the live-start gates, see Proof).
- Surfaces: stock IW7 materials only (`w/concrete_tiles_01`, `metal_trim_catwalk_sdf_01`, `metal_painted_02_dark`, `metal_rusted_01`, `brick_wall_16_red_worn`, `frag_brick_worn`, `plaster_wall_04_beige`, `concrete_curb_dry_01`, `metal_corrugated_01`, `asphalt_01`, `concrete_wall_12_lined_dirty`, `metal_painted_grey_03`). No procedural picture is used; stock tiles project by the material's world size, so nothing is stretched.

## Proof
Measured, 3 Dec 2026 (whole-map doc `C:\studio-data\sz\film\vault1\doc_whole`, Studio main 149ed4c):
- `studio check`: ok, 0 errors (networked entities 637 before the rebuild, 633 after; `proof/check_*_whole.json`).
- Final frames (real `bake --final --force`, 3,924 s on the whole map): `vault1\final\west_vault_{door,lever,wheel,organ}.png`. Look-only draft-bake frames: `vault1\final_look\` (the final bake does not run on the look-only doc: the gameplay gate refuses it).
- Forge on the emitted map (`vault1\um\cp_iwz`, compressed time speed 50, not real time, headless server and one bot): `w1_vault_a` PASS 13/13 steps 4/4 expects; `w1_vault_b` PASS 13/13, 4/4; `w1_doors` PASS 16/16, 20/20; `w1_buys` PASS 9/9, 4/4 (one note: a teleport snapped 6.1 units). Results: `vault1\proof\forge_vault.json`.
- Surfaces: stock only, no procedural picture. Stock tiling materials project by the material's world size; no per-surface texel table was measured.
- Not done: a per-surface texel table; a real-time or joined-client run; the lever frame is weak (the lever handle is dark on a dark wall; a yellow stock cabinet and a foreground drum sit on its left and bottom edge).
