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
