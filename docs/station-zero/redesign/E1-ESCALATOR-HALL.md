# E1: the Escalator Hall (bible zone 3), plan (worker E1, 29 Nov 2026)

Branch `claude/sz-escalator` (from `claude/sz-film`, Fare Hall F6). Module `film/esc_hall.py` (new), called by `station_doc.build` after `fare_hall.build`.
Data `C:\studio-data\sz\film\station\fare` (env.sh points at `sdk-esc`). **[m]** measured, **[b]** built, not proven, **[a]** decision.

## 1. What the base has in this box now [m] (`station\fare\base`, layout.json)

- Zone `stair_a` box x -800..-400, y 2400..3200, z -336..304: 400 wide, the bible box is 600 wide (x -800..-200). Nothing of the base lies in x -400..-200.
- One flight, style `stock`, axis y, span y 2416..3184, z -320 -> 0, 40 steps of rise 8 and run 16 (ramp from y 2464 to 3104), side walls, 10 handrail and 2 rail-return `geo_props`.
- Door D3 `d_hall_stair_a` (plane y 3192, x -696..-504, z 0..224, 750; the Fare Hall's shutter is on it) and the arch `a_stair_a_platform` to Platform A (wall y 2400..2416, x -784..-416, z -320..-64).
- Rows a layer cannot remove: 3 spawners (ground (-600,3150), (-470,3150), ceiling (-600,3140,288)), 7 baked omni lights (4 `lamp_cool`, 2 emergency, 1 `hint_glow` on the D3 debris cue at y 3262 which is the Fare Hall side), the volume `stair_a`.
  As `fare_base.py` did for the Fare Hall, the lights of this zone are dropped from the derived base (`esc_base.py`: `lights` of zone `stair_a` except the hint glow; `light_groups` recounted); the 3 spawners stay and the design uses them.
- `studio_expand` warns: "a stair in a layer on a base gets flat navigation cells". INVENTORY: "a stair in a layer on this base: no proof found". **This is the first risk of the section**; it is answered first, by a stair-only test document and a 1-minute Forge plan (zombies from the foot reach a player at the top and back), before any dressing.

## 2. Layout [a] (inner faces west x -784, east x -216, top y 3184, foot y 2416; floor 0 falling to -320)

| What | Where |
|---|---|
| shell | replace box x -810..-390, y 2402..3199, z -340..320, all parts; new walls x -800..-784 and -216..-200, ceiling a stepped barrel soffit (stepped planes follow the slope, 6 steps of 20, tile `dt_tile_ceramic_white`), top lintel over D3 |
| top landing | y 3040..3184, z 0, full width, checker floor like the Fare Hall |
| flight | `B.stair` x 3, yaw 270 (descends toward y 2416), 40 steps rise 8 run 12 (the stock escalator slope 2:3, 480 long, y 3040 -> 2560); west escalator x -784..-656 (128), divider 16, stair x -640..-360 (280), divider 16, east escalator x -344..-216 (128). Escalator steps in the stock `metal` ribbed tread material, the stair in the stock rubber stair material |
| foot landing | y 2416..2560, z -320, full width; the base arch is widened by a cut (`B.doorway`) in the platform wall to x -784..-216 so the view down the hall is the whole platform |
| balustrades | stock `p7_escalator_01_rail_*` pieces (other zone, kit) if the preview shows a usable slope, else authored sloped box rails; collision: the stair ramps' own side clip walls |
| lit ad boxes | 6 on each side wall, the 4 existing art pictures `lightbox_{channel9,lodestar,orbit,zero_line}` (a spaced repeat); stock lightbox bodies if present, else authored frame; half lit (bible sec. 8). **Need from the lead: the perk-candy product art (Baker's Dozens, Double Takes) if the bible's "perk candies" boxes are wanted: not made, not invented by me** |
| side stair and booth glimpse | east wall, half-way (y 2800, wall floor z -160): a gated stair of 8 steps (chain gate, collision) up to a steel door with a wired-glass pane; behind it the booth's back (chair, cardigan on it, red lamp) in a closed cell; lit "ANNOUNCER" sign: the words are the Fare Hall's canon sign art if it exists, else a plain arrow plate (marked PLACEHOLDER) |
| wall weapon | LMG 2000 on the east wall at the foot (x -216, y 2480, z -320) |
| spawns | existing 3 + 3 wall vents behind ad boxes (west wall y 2960, 2700; east wall y 2620) + 2 floor grates at the foot (x -600 and -400, y 2450) = 8 |
| light | dead escalator hall: the ad boxes (own colours, half dead), 6 hung tubes in the soffit over the lanes (stock tube model + cone 20/40), the platform's cold light from below at the foot (a cold spot on the arch), a red emergency at the booth; vision: the Fare Hall's row (zone_visions) extended to `stair_a` |
| props | stock only: handrail/rail pieces, vents, grates, bins, a bench, litter at the foot; budget 180 props, 18 lights, 8 spawns |

## 3. Cameras (10)
`esc_top` (top landing, down the hall to the platform), `esc_top_west`, `esc_top_east`, `esc_mid_west` (on the west escalator looking down), `esc_mid_stair`, `esc_ad_wall` (ad boxes down the east wall), `esc_booth` (the side stair and the booth glimpse), `esc_foot_up` (view up from the foot), `esc_foot_lmg` (wall weapon, grates), `esc_platform` (the arch from the foot).

## 4. Gates
`studio check` ok, no `ZOMBIE_STOPS`, no new `WALKABLE_OFF_NAV`, reach not below 69; clearance of all 10 cameras; a Forge plan `e1_stairs` (zombie from each of the 8 spawns reaches a player at the top landing and at the foot); the acceptance batch of 10 stays 10/10.

## 5. As built (E1 final run, 30 Nov 2026) [m] = measured

- Flight: rise 8, run 16, 40 steps from y 2480 (not 2464: at 2464 `studio check` kept one STAIR_NAV_OFF_SURFACE sample, at 2480 it is clean); three lanes (escalator 128 / stair 312 / escalator 128), steps contiguous, balustrades standing on the treads. Run 12 (the stock escalator slope 2:3) was built first: navgen made no cells on the flight, so the stock `p7_escalator_01_*` pieces (other-zone kit, 2:3) were NOT used; escalator parts are authored (stainless panels, black belts, skirts, newels, comb plates, diamond-plate treads).
- Derived base `esc_base.py`: stair_a's baked lights dropped (the hint glow kept, relabelled `ticket_hall`: the audio layout refused a stair_a loop at y 3262), the base's stair record rewritten (span, c, ramp_from) because `studio check` measures the flight against it. Platform A's wall: arch widened to x -784..-216 (`B.doorway`).
- Soffit: stepped, drawn render-only; one collision ceiling at z 330 (the stair check reads upward faces under top tread + 80 as floors).
- [m] `studio check` ok, no errors, reach 74 / 0, no ZOMBIE_STOPS, only the old WALKABLE_OFF_NAV; clearance 10 of 10; acceptance batch 10 of 10 plus `e1_stairs_a` (5/5: 2 zombies from each of 2 foot grates and 3 vents climb to a player on the top landing) and `e1_stairs_b` (4/4: from the 2 base top spawners and 2 vents down to a player at the foot): 12 of 12, compressed time, on the final bake's usermap.
- Found: a vent spawner at y 2960 on the west lane stops 30 of 30 walks at the D3 threshold (`fare_floor`, (-672, 3185)); vents were placed at y 2682 / 2906 instead; the cause (route corner at the door) is not fixed.
- Not done: the booth glimpse is dark (grille, steps and door build, the red desk lamp is faint: chair and cardigan do not read in `esc_booth`); the LMG wall buy is in the base rows but not visible in `esc_foot_lmg`; the soffit tubes still paint soft arcs on the upper tile; the "Announcer" sign is a stock exit sign (no stairs pictogram found); perk-candy boxes not made (dead boxes carry darkened existing art).

## 6. Round E2 (30 Nov 2026) [m] = measured

- Lights: the 13 soffit tubes are the stock `ceiling_tube` fixtures (spot 35 / 80, body kept) on the three lane centres, intensity 0.6 to 0.7, `bake='runtime'` (engine light only, nothing baked on the walls: `bounce` is refused for a power light on this darkness base). The red booth lamp is a real runtime omni (red, radius 190) beside a stock desk lamp prop. Frames (5 of the 10: `esc_top`, `esc_land_w`, `esc_land_e`, `esc_mid_down`, `esc_foot_up`, `light_design frames`, median): clip 0.0016 (worst `esc_land_e` 0.0092), wall_lum 0.214, ceil_lum 0.316, floor_lum 0.055, hi_ratio 14.7 (`esc_land_w` 8.6, `esc_land_e` 3.7, `esc_mid_down` 43). The walls are still the brightest area (Fare Hall F6 wall_lum 0.07): **not solved**, only the baked hot arcs are gone.
- Lightboxes: 48 x 64 x 8 black frame, bottom 70 above the tread line, 112 apart, art fitted inside (38.6 x 58, aspect 2:3). Found: `B.sign` stands the picture 3.6 in front of `at`, so round E1's pictures floated 4.2 off the box face; now seated 0.6 proud. Channel 9 and Zero Line still look larger than the others in `esc_land_w`, `esc_land_e` only because they are the nearest boxes to the camera (same world size).
- Balustrades: collision prism along every panel (4) and a clip block at each newel (8); `studio check` stays ok, reach 74 / 0, no ZOMBIE_STOPS.
- Booth: the cell behind the door had no floor at the door landing's height (chair and cardigan floated); fixed, alcove 60 deep with 5 steps, window 56 x 70. `esc_booth` now shows the red cell, the desk and the lamp through the grille.
- LMG: `e2_lmg` PASS 8/8 on the final bake: the stock code hung a wall weapon (`iw7_ake_zml`, the map's price row 2000) at (-222, 2432, -256) and its interaction struct exists (the struct probe reads the kind's stock cost 1500, which price applies at purchase is not read). The weapon is still NOT visible in `esc_foot_lmg`: not understood.
- Vent at y 2960 (moved, not fixed): `nav --why` cannot answer here (logged in TOOL-FAULTS.md: "no floor under" on floors the document has). The check's route rows name it: the walk stops at (-736, 3105), the nav quad (-768..-736, 3104..3136) reaches into `esc_floor_top_w` (the landing slab edge at y 3120) and its steering corner (-736, 3136) is inside the slab. Moving the slab edge to y 3104 stops it at the edge instead (3089); a flight start at y 2496 (ends on the 32 lattice) breaks the west lane's links at its ends. Cause class: a nav quad straddling the flight's end; needs a Studio/navgen change or a flight length that ends on the lattice with the same lane links.
- Final run: 12 min 13 s; acceptance batch 10 of 10 + `e1_stairs_a` / `e1_stairs_b` + `e2_lmg` = 13 of 13 (one `e1_stairs_b` failure on a used server passed on a fresh one, as the batch rechecks).

## 7. Blind review 16 (30 Nov, night), round E2 frames

30 frames, 3 reviewers (`review16`, key `control\r2\review16_key`): Escalator Hall E2 **4.55** (sense of place 5.3, readability 5.57, density 3.47, lighting 4.2, materials 4.2; shipped 1 answer in 30), Fare Hall F6 anchor 6.93, F9 6.32, stock 8.03. Named by all three reviewers: blown-out clean cream tile with no grime; scalloped cone light pools on the stepped soffit; balustrades that read as pitch-black voids; the step texture stretched and repeated (the Fare Hall floor laid on treads), steps like low-poly slabs; almost nothing on the floors and walls (density 3.47); `esc_platform` shows the old, unrebuilt platform as a vast empty dark floor; `esc_booth` does not read as a place. Mechanics are proven (stairs both ways, LMG struct, collision); the look needs a full art pass (round E3).
