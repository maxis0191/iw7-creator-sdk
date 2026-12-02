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
State at 2 Dec 2026 22:40 (draft stage, no frame seen yet):
- `studio check` on the whole-map doc with the new Vault: ok, 0 errors, 633 networked entities (before: 637).
- Draft frames: none yet. A whole-map draft sync ran 23 min without ending (stopped); lean look docs fail `live start` (nav LINK_BLOCKED/NAV_FLOATING when other zones' layers go, `audio_layout` when their lights go), logged in TOOL-FAULTS.md. A look-only live mode is being built by the lead; drafts resume on it.
- Final record frames, Forge plans and the texel-scale table are still to do.
