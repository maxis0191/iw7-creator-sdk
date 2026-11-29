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

## 1b. The base, and why it is a patch (decision of the lead, 29 Nov: "the base is ours")

`fare_base.py` writes `farease` = `stationase` with the 21 baked omni fills of zone `ticket_hall` removed from `layout.json` (`lights` 149 -> 128,
`light_groups.emergency` 149 -> 128; 17 of 18 files byte-equal, only `layout.json` differs). A regeneration was tried first (`fareegen_fare.sh`, SDK = this worktree):
it stops at `station_zero2.py:938` because the authored input `IWZ_TRAIN_PROPS` = `props_g27d.json` is lost (RESTORE.md: "lost, no copy found"). Without it the generator
runs, but its output differs from `stationase` in 10 of 18 files (`generator_room` loses its genset and fittings, `platform_b` walkcap cells), so "regeneration unchanged"
cannot be proven and a regenerated base would damage other zones. The edit made is the one a generator edit would make. The starts, the two perk machines, the wheel and
the old spawners stay where the base has them (the lead allowed it): the hall is built around them.

## 2. Layout [a]

Inner faces: west x -1200 (the Arcade's wall, shared), south y 3200 (the base's wall, D3 and D6 in it), east x 984 (wall 984..1000), north y 4584 (wall 4584..4600). Floor z 0, slab 320.

| What | Where |
|---|---|
| 14 columns, two rows y 3540 and 4180, x -912 + 288 k (k 0..6), 40 square, charcoal foot, brass ring z 96, white tile shaft, capital z 282..320; girders along each row and across at each column, underside z 262 | whole hall |
| three piers of the spine x 406..484 (y 3300 +-70, 3750 +-62, 4200 +-62): backs of the wheel and the two perk machines of the base (x 382, front west) | east of the nave |
| fare gates: six stock turnstiles y 3290 (x -850..-730, -470..-350), wide gate x -696..-504 (D3) with posts, the ribbon (red band, bow, one cut end) across it at z 64, stubs closing the vestibule x -892 and -320, header, D3's shutter housing; queue poles and ropes in front | south wall |
| the board, 236 x 72, face y 3306, z 226..298, hung on four rods from the slab, amber flap face (PIL, 30 x 7 cells), three amber washes | over the gates |
| token booths W (x -648..-388) and E (196..456), y 4384..4584: three rounded glass windows each over a counter, brass tray, lit TOKENS fascia, dark office behind with a 96 door on the outer side and a walk-in spawner; the Zero token under a dome on W's counter | either side of D1 |
| D1 (x -304..112, north wall): closed, rubble plug, boards, STATION 0 sign, two lanterns, the cold light of the stair beyond; anchor | north wall |
| Lost Property window (x -1000..-800, north wall): counter, grille frame, shelves of luggage, lit sign and lamp | north wall west |
| Announcer's Booth: wired glass window z 196..262, y 3910..4090 in the east wall, red ON AIR sign and spot, a booth cell behind with chair, microphone, desk | east wall |
| D5 (y 3700..3892, east wall): closed steel counter door with a half-lowered grille, TRANSIT POLICE sign; anchor | east wall |
| banquet: eight stock tables end to end x 700, y 3480..4048 under a cloth, 16 stock chairs (3 fallen), glasses, plates, bottles, candles, flowers, balloons, two palms | annex |
| band: a riser x 640..940, y 3240..3430, nine music stands (authored: tripod, pole, tilted desk, sheet; two fallen), chairs, snare, stool, cymbal, PA speaker, two stage spots | south-east |
| wall buys: shotgun 750 (west wall y 3600), SMG 1250 (south wall x 100); the wheel stays where the base has it (380, 3300) | |
| pay phones x4 (south-west), lockers x4, benches x6, bins, news boxes, the gala's litter | |

## 3. Numbers [m] (offline, no bake; `studio check` of the document on `fare\base`)

- `studio check`: ok true, no errors, no `ZOMBIE_STOPS`, no `SPAWN_CARRY_BLOCKED`; reach 69 sources, 0 failures; every spawner's game route clear (the first run found the annex
  floor spawner on the banquet table, `ZOMBIE_STOPS` against `fare_table_2.clip`; moved to (590, 3700)). Emit gates: 0 errors; the base's `WALKABLE_OFF_NAV` warnings of `ticket_hall` remain.
- Camera clearance (`light_measure.py clearance`, no `--allow-blocked`): 12 of 12 PASS (three cameras were moved off a column, a pier and the banquet table).
- Density (`density_measure.py`, box x -1200..984, y 3200..4584 = 3.02 M square units, 3.3 times the stock platform box): 597 props, 72 distinct models, 1.98 per 10k floor units
  against stock 3.06; floor clutter 1.22 per 10k (stock 1.89); wall dressing 0.48 per metre (stock 0.41); ceiling 0.10 per 10k (stock 0.15). The bible's budget is 640 props, which is
  2.1 per 10k: the budget itself sits under stock density because the hall is large; the prop count follows the budget, the per-10k gap to stock is reported, not hidden.
- Lights: 44 light records of the Fare Hall (budget 46), 27 of them engine lights with their bounce baked, narrow cones (tubes 20 / 44, stage spots 14 / 34, washes 22 to 28 / 48 to 58),
  14 live hung tubes (a third failing at 0.35) and 7 dead tube models; the base's 21 fills are gone (`fare_base.py`).
- Spawners: 8 new (both booth offices, the annex floor, two east wall vents, one ceiling hatch, two floor places) + the base's 7 `ticket_hall` rows = 15 against the bible's 14.

## 4. Game proof and frames (final run, `fare\final_run.log`, 11 min 35 s: build, check, final bake, 12 shots, usermap, metrics, batch)

- Acceptance batch on the final bake's usermap: **8 of 8 PASS** (`sz8_doors`, `sz8_power_perks`, `sz8_rounds`, `t1_buy`, `t1_trip`, `i1_arcade`, and the Fare Hall's own `i1_fare_a` / `i1_fare_b`;
  the latter: a player stands on the navigation at the start, in both token booth offices, both banquet lanes, the band riser and the gate pocket, and two zombies from each of eight spawner places
  (both booths, annex floor, two east wall vents, two floor places, ceiling hatch) reach him, 8 of 8 groups; `i1_fare_a` passed on a fresh server after a used-server failure). Compressed-time headless runs.
- Frames `fare\on\fare_*.png` (12, all newer than the bake) and `fare\sheet_fare.png`; I looked at the sheet. It renders as a lit hall: dark ceiling, narrow tube pools, columns, the banquet table with
  cloth and chairs, balloons, the gates with the ribbon and the shutter doorway, token booths with TOKENS fascias, the Lost Property window with luggage, ON AIR and TRANSIT POLICE signs. Not reviewed blind (the lead does).
- Faults seen, not fixed: (1) the board reads dark and small from the entrance (emissive 0.45 too low; its amber washes do not read from far); (2) the doorway behind the gates is a bright white
  rectangle (the Escalator Hall side is unlit: that zone is not rebuilt); (3) the base's two fire effects (orange smoke at the banquet and a booth) still burn where the old room had them: `fx` rows
  of the base cannot be removed by a layer, `fare_base.py` must drop them too; (4) the Announcer's window is a plain dark rectangle (no visible interior); (5) the floor reads as small octagon tile,
  not a large checkerboard (the stock `stone_marble_tile_checker_01` repeat); (6) density 1.98 per 10k against stock 3.06.
- Not done: Lost Property buy-back and the pay phone have no gameplay (static); D1 and D5 are closed dressed doorways (their zones do not exist); the Zero token is a static prop (hook H10 unused);
  no brass instruments (only music stands, chairs, snare and a speaker); the generator regeneration (blocked, see 1b).

## 5. Rounds F2 and F3 (29 Nov), final frames `fare\on` and `fare\sheet_fare.png` (earlier sets kept as `on_f2a`, `on_f2b`)

Offline: `studio check` ok, no `ZOMBIE_STOPS`, reach 69 / 0 failures; clearance 12 of 12; density 838 props, 2.77 per 10k (wall 0.57 per metre, floor 1.80, ceiling 0.19). Acceptance batch on the final bake's usermap:
9 of 9 PASS (the six standard plans, `i1_fare_a`, `i1_fare_b`, `f2_d3_shutter`). Frames metrics (`light_design.py frames`, median of 12; stock_sub in brackets): lum 0.052 (0.057), floor_lum 0.053 (0.070),
wall_lum 0.049 (0.066), ceil_over_floor 0.89 (0.55; was 1.01), all_ps 15.1 (37), clip 0.0002. `floor_map` (floor pinned at z 0): floor pool share 0.25, dark share 0.35, ceiling / floor 0.13, wall / floor 0.29 before the wall washes.

D3: the roll shutter is the door's own moving part (7 script models `iwz_doorshutter_pf7_auto209` in `fare\base`, raised by `iwz_door_dressing_watch`); `f2_d3_shutter` proves it: closed, lowest origin z at the floor and the hull stopped;
bought, lowest origin z >= 200 and the hull walks through. Studio's base emitter writes static props only, so a layer cannot attach a moving model to a door; it is done in the derived base (`fare_base.py`).

Per point of the F3 brief, on the final frames (I looked at the sheet):
1. Black masses: the Announcer's window was a wall face with no opening (pixel_owner: `fare_wall_east` 46 %); now cut through the wall and the face, the cell behind it is lit and readable. The booth bodies were dark brown wood
   (21 % + 20 %) with dark glass (23 %) and no interior light; now cream and steel with a pendant and a lamp inside, lit through the glass. Booth interiors are still dim.
2. Counters: joinery counters (recessed kick, raised panels, brass rail, laminate top) at the booths and Lost Property; stock `lab_desk_02`, `fixture_greece_wood_shelf_01`, `com_filecabinetblackclosed`. The banquet cloth is one drape mesh in our own linen:
   **it reads faceted, with triangular teeth along the hem and grey in shade: not good, to redo (smooth the hem, add vertex normals or a bevelled hem strip)**. The booth bodies themselves are still flat panelled walls.
3. Light: ceil_over_floor met, floor_lum and wall_lum still under stock, all_ps far under stock (flat tonal range). More and narrower pools did not lift the contrast; the next lever is the vision and the floor albedo, not more lights.
4. Floor: larger checker (repeat 128) with a stain mask; it still reads as one uniform black and white field; litter is clustered at walls, columns and queue lines but now sparse in the long views.
5. Floating props: a scan of every prop of the hall (model bounds against z) found only intentional elevations (wall fixtures, ceiling tubes, table goods, riser chairs); no prop was found hovering over the floor, so none was moved.

## 6. Round F4 (29 Nov): architecture, floor, cloth, vision A/B

Built (`fare_hall.py`, `fare_dress.py`): the 14-column grid and every girder are gone; the bible's three columns stand in one line (x 180, y 3560 / 3880 / 4200), 72 square, charcoal foot, brass ring, orange band, tile shaft, a capital under the ceiling,
with panels, plates and a clock on their faces. The ceiling over the middle of the nave (x -440..400, y 3380..4440) is raised from 316 to 404: two plaster steps, a cove ledge with a lip and a lit strip, a coffered plaster ceiling (88 unit coffers, 7 deep bevels) and eight weak warm cove spots;
the ring keeps the 316 suspended panel ceiling. Nothing in the base forbids it: the base ceiling of this room was replaced (`fare_slab` with a hole, `fare_slab_bay` at 404); the zone volume tops out at 334, which only matters for spawn volumes, not for the room. The board (236 x 72) hangs at x -96 on the entrance's axis in front of a charcoal and brass wall panel
360 wide, so it is the end of the long view from D1 and from the long cameras (frames `fare_entrance`, `fare_board`, `fare_long_*` show it readable). The floor is our own material `w/sz_fare_marble`: 16 unit tiles, cream 212/204/188 and charcoal 76/74/76 (the contrast is about 2.8 : 1, not black and white), veined, grout lines, repeat 128;
wear is 65 decals (soft scuff bands along the paths entrance to the gates, to D4, to the booths and to the banquet, stains, a stain at each column foot). The banquet cloth is straight panels with a bevelled hem band and shallow straight ribs, in our linen. Litter is clustered at wall feet, column feet, queue lines and the gate pocket (density now 3.47 props per 10k: 1050 props; floor 2.5, wall 0.55, ceiling 0.20 per 10k).

Checks: `studio check` ok, no `ZOMBIE_STOPS`, reach 69 / 0; clearance 12 of 12; acceptance batch 9 of 9 on the final bake (the first run of `i1_fare_a` fails on a used server and passes on a fresh one, as before). Frame metrics (12 frames, median): lum 0.048, floor_lum 0.040, wall_lum 0.048,
ceil_over_floor 1.18, all_ps 12.5. **The floor is dimmer (the new marble is darker than the old linoleum) and the raised ceiling's lit strip and coffers read bright: ceil_over_floor went from 0.89 to 1.18. Not met.**

Vision A/B (point 4), one live session of this document on its final bake, variant documents with other `--lit` keys synced in (R7 method), power on, 5 Fare Hall cameras (`fare_board`, `fare_entrance`, `fare_long_east`, `fare_gates`, `fare_banquet`) and 5 Arcade cameras
(`arc_east_long`, `arc_west_long`, `arc_hole_nine_front`, `arc_copy_stop_front`, `arc_directory`), medians; stock is lum 0.057, floor_lum 0.070, all_ps 37 to 41:

| variant (fog opacity / density / start / colour intensity / exposure adj) | Fare lum | Fare floor_lum | Fare all_ps | Arcade lum | Arcade floor_lum | Arcade all_ps |
|---|---|---|---|---|---|---|
| current (0.65 / 30 / 0 / 0.27 / -1.5) | 0.044 | 0.040 | 10.7 | 0.068 | 0.062 | 41.7 |
| i4 (0.6 / 100 / 20 / 0.25 / -1.4) | 0.057 | 0.044 | 18.7 | 0.080 | 0.077 | 63.6 |
| i1 (0.55 / 300 / 40 / 0.23 / -1.5) | 0.056 | 0.049 | 26.9 | 0.076 | 0.076 | 66.9 |
| i2 (0.5 / 1000 / 60 / 0.2 / -1.5) | 0.064 | 0.046 | 47.3 | 0.082 | 0.084 | 101 |
| i3 (i2 with exposure -1.35) | 0.073 | 0.053 | 46.3 | 0.092 | 0.095 | 99.8 |
| midA (0.45 / 3000 / 100 / 0.18 / -1.5) | 0.068 | 0.053 | 54.0 | 0.087 | 0.087 | 128 |
| midB (0.35 / 6000 / 180 / 0.14 / -1.5) | 0.069 | 0.058 | 59.9 | 0.088 | 0.088 | 135 |
| midB_e (midB with exposure -1.25) | 0.086 | 0.069 | 56.3 | 0.105 | 0.107 | 132 |
| stock (0.25 / 12000 / 250 / 0.1 / -1.5) | 0.069 | 0.053 | 60.4 | 0.088 | 0.088 | 137 |
| stock_e (stock with exposure -1.75) | 0.055 | 0.041 | 58.7 | 0.074 | 0.072 | 136 |

**No single map-wide vision keeps both zones in stock's range.** The two zones' `all_ps` move together but 2 to 3 times apart: the Arcade is in range (30 to 45) only at the current vision, where the Fare Hall is flat (10.7); the Fare Hall reaches 30 to 45 only at about i2 / i3, where the Arcade is at 100
(its dark pixels lose the veil). Fog that builds with distance is the cause: the hall is 3.3 times the stock box, the Arcade's hall is 480 deep. Per-zone vision is needed (a script job: the vision keys of a zone set when the player enters it); for the Fare Hall alone the best row is i3 (all_ps 46, floor_lum 0.053, lum 0.073)
or midB_e for floor_lum 0.069. I left `light_rules.LIT_VISION` unchanged (the Arcade stays in range); the lead decides.

## 7. Round F5 (29 Nov): per-zone vision, light, booth bodies

**Per-zone vision (general, one table).** `film/zone_visions.py` holds the table: a section is a row {name, spare stock vision name, key overrides of `light_rules.LIT_VISION`, zones with a point in each}. `apply(m)` (called by `station_doc.build`) writes the variant and its alias into
`settings.build.darkness.args` (`--variants`, `--alias`: custom vision names do not apply in game, darkness NOTES dk4 / dk6) and one `zone_vision` marker per zone. `modules/visions.gsc` (an opt-in SDK module, like `terminus.gsc`) reads the marker rows, and four times a second sets
`visionsetnakedforplayer(<stock name>, 1.0)` when the spawn volume a player touches changes (the map's lit vision when he leaves it). It does nothing while the darkness module holds the dark vision (`level.vision_set_override`), so power off is the dark state in every zone with the same -5.5 EV as before; at power on the
zone vision applies at once; a Terminus rider keeps his own. The base side (`fare_base.py`): the module file written through `sz_modules.emit`, `visions` added to the layout's `modules`, one call line after the Terminus's in `cp_iwz.gsc`. The `fare` row is F4's i3 (opacity 0.5, density 1000, start 60, colour intensity 0.2, exposure -1.35) on `cp_zmb_alien`
for zones `ticket_hall` and `fare_annex`; the built `cp_zmb_alien.vision` carries those keys (checked in the work folder). The next section adds a row.
Proof (Forge, compressed time, `f5_vision`, 20 of 20 steps, 6 of 6 expects): power off, the module has applied nothing (code -1); power on: the Arcade reads the lit vision, the Fare Hall and the annex the `fare` vision, the Arcade lit again, the Fare Hall `fare` again. What is read is the name the module last sent to the player
(`p.iwz_zvision`, server side: the engine's own current vision is not readable by script), so it proves the switch calls, not the client's render state; the frames below show the effect.

**Light.** Brighter marble (cream 232/224/206, charcoal 104/102/104), dimmer cove (spots 0.08 -> 0.03, a 1.6 wide strip), the bay's steps and coffer ribs in the dark plaster, 14 narrow shadowed floor pools (20 / 40 cones, 0.34, radius 520) from the coffers. Measured on the 12 frames (median, under the `fare` vision, which the module also applies to the camera's player;
stock_sub in brackets): lum 0.077 (0.057), floor_lum 0.081 (0.070), wall_lum 0.071 (0.066), ceil_lum 0.062 (0.032), ceil_over_floor 0.67 (0.55; was 1.18), all_ps 55 (37 to 41), floor_ps 30 (9), tile_sd 1.24 (1.41), clip 0.0009. Floor and ceiling met; all_ps is above the 30 to 45 band (the floor pools raised the contrast), tile_sd a little under.
Frames `fare\on` (the final run's) and `fare\on_fare` / `fare\sheet_fare_vision.png` (the same cameras on the `fare` variant document). Acceptance batch 10 of 10 PASS (the six standard plans, `i1_fare_a`, `i1_fare_b`, `f2_d3_shutter`, `f5_vision`); `studio check` ok, no `ZOMBIE_STOPS`; clearance 12 of 12; 1,050 props (3.47 per 10k).

**Booth bodies.** `kiosk_trim`: pilasters with a base, a capital and a recessed field between the windows and at the ends, raised panel fields over each window, a two-step cornice under the fascia, a charcoal plinth round the foot, raised panels on the side faces (the door's opening left clear). In the booth frames they read as panelled
cream kiosks with a cornice.

**Seen on the frames, not fixed:** (1) a red fire-like glow on the floor in `fare_entrance` and `fare_booth_e`: the base's fire effect was dropped (`fare_base.py`), so it is probably the live session's player or a zombie at the start point (-100, 3880) after power on, not map content; not verified; (2) all_ps 55 above the band; (3) the banquet cloth's lower
edge and the counters still read plain grey in shade; (4) the Arcade's frames under the module were not re-measured this round (the F4 A/B 'current' row, all_ps 41.7, is the last measure).

## 8. Round F6 (29 Nov): stock pieces in, authored pieces out; what is left

Done: the banquet is the stock tables with the stock gingham table cloth model `ch_russian_table_cloth3` (no authored cloth); the floor is the stock checker `w/stone_marble_tile_checker_01` at its native scale (no procedural texture); the booths are filled (books and ledgers on the shelves, `furniture_rack_forms_iw6`
racks, `cp_disco_peep_show_coin` tokens on the trays, a cork board with notices, posters); mid-size stock pieces break the long views (`p7_planter_concrete_box_128x32` planters, `street_bench_long_iw6` benches, ottomans, `com_wheelbarrow` and `equipment_moving_dolly_01` luggage carts with bags, a janitor's bucket and mop,
the band's crates, barrels); litter is clustered at wall feet, column feet, queue lines and the new pieces; `fare_booth_w` looks 6 degrees up (no player legs). The floor wear is NOT done: the stock decal materials are world geometry in this emit (emitcheck `OPEN_EDGE_TO_VOID`, `NAV_FLOATING`) and picture decals draw with the sign
material, which glows orange; `floor_wear` is kept behind `F6_WEAR=1`. A patch of mine cut the walls out of `fare_hall.py` once (found by the lead's diff: `OPEN_EDGE_TO_VOID` at the annex's south and east and the hall's north strip); restored from the committed version.
Base (`fare_base.py`): also drops the old room's `hall_motes`, `hall_glitter`, `hall_cone` ambient fx rows from the level script (the orange glow in `fare_long_east`) and five old ceiling lamp models (`mp_dart_lightfluo`, z 303) from `ents.txt`.

Measured (final run, then the 12-camera shoot on the `fare` vision, all 12 cameras True): `studio check` ok, no `ZOMBIE_STOPS`; clearance 12 of 12; 1,168 props (3.86 per 10k); acceptance batch 10 of 10 PASS on the usermap of this build (six standard plans, `i1_fare_a`, `i1_fare_b`, `f2_d3_shutter`, `f5_vision`). Frames median:
lum 0.068, floor_lum 0.061, wall_lum 0.074, ceil_lum 0.069, ceil_over_floor 1.14, all_ps 34.8, floor_ps 9.0, tile_sd 1.08. Floor and `all_ps` are in the targets; the ceiling is brighter than the floor.

**Open: the bodies and the orange glow near the entrance.** Zombie bodies on dark patches and a fire-like glow appear in `fare_entrance` (and, fainter, `fare_booth_e` and the banquet frame) in every frame since F2 (11:31). Checked and excluded: base `ents.txt`, scriptables, the compiled entity list, the usermap script, our props, script models of the whole hall (the `f6_world` probe),
corpse and AI counts in the headless plan (0 and 0), the old ambient fx rows (removed). `pixel_owner` has no geometry at the pixels. The lead's hypothesis, which I could not confirm because the live cell's console log of the shoot was gone (cells are recycled): `gamelab_rt.gsc` `gl_cond_watch` kills stray stock zombies every 0.25 s under conditions quiet, and a zombie
rising at the ground spawner (-96, 4416) leaves a ragdoll and blood in the live client. The headless cells' `GL COND` lines show `zombies=off ... stop=1 ... paused=1` at start and end. Platform lane.

**Closed by the lead (29 Nov, evening): the bodies were the test tool's.** Under conditions quiet, `gl_cond_watch` killed every stock zombie the round loop still spawned (38 in 94 s on this usermap after power on), so the one rising at the entrance spawner died there and stayed in the live client. Fixed in iw7-paris-server main a156401f (zombies off now holds the stock spawning shut at its gate every frame: 0 killed); the re-shoot of the same build shows no body, blood or glow in any frame.

## 9. Blind review 12 (29 Nov, evening), F6 frames after the fix

Set built with `film/blind_review.py` (new: `build` shuffles sets and copies anchors byte-identical from an earlier review's frames, `score` scores by origin; it reproduces review 11's 5.71 / 7.44). 30 frames, 3 Sonnet reviewers, three reading orders; key in `control\r2\review12_key`.

| origin | frames | mean of 5 axes | shipped | review 11 |
|---|---|---|---|---|
| stock | 10 | 7.75 | 90 % | 7.44 |
| Arcade (r9, anchor) | 4 | 7.41 | 75 % | 7.07 |
| Fare Hall F6 | 12 | 6.41 | 17 % | 5.71 (F5) |
| Fare Hall F2 (anchor) | 4 | 5.37 | 0 % | 5.00 |

The gap to stock fell from 1.73 to 1.34 (anchors moved +0.3 to +0.37 with this panel, so the real gain is about +0.4). Axes for F6: readability 7.19, sense of place 6.67, materials 6.22, density 6.06, lighting 5.92. What the three reviewers name, by weight:
1. Lighting flat and even, "muddy brown", no focal point; the ceiling is brighter than the floor (ceil_over_floor 1.13 against stock 0.55).
2. The large octagon floor is empty and repeats; litter, red bags and paper look sprinkled evenly, the wheelbarrow with a duffel reads placed for the camera (twice).
3. The banquet reads as a set in an empty hall: a straight row of table and chairs with no context; the band stage is a plain black block.
4. Booth faces: flat grey panels above the windows; the lost-property kiosk's blue light shaft is hard.

## 10. Round F7 (29 Nov, worker F7): focal light, gala story, litter drifts, booth panels

Built (`fare_hall.py`, `fare_dress.py`, `parts_fare.json` +12 stock models): **Light.** The 14 fixtureless coffer pools and the 8 cove spots of F5 are gone; the cove strip is unlit, three ceiling panels are lit (7 before), the ceiling is our own tile at 55 % (`sz_fare_ceiling`, darkened copy of the Arcade's), tubes 0.36 -> 0.30. Light now comes from sources: four stock pendant lamps with a 20/40 shadowed spot each over the banquet (following the tables), the stage (two track spots 0.7, two stage lamps over the front edge, three footlights on the riser), the board (floor wash 0.07 -> 0.16, narrower), booth spill 0.55 -> 0.9, the Lost Property and police washes made warm, soft and wide (the hard blue shaft). **Gala.** Tables turned and pushed (table 4 pulled out 26 degrees, a gap), chairs thrown back at angles (rotated with their table), five over, platters, punch bowls, a trophy, programmes, candles; a podium (stock side table) with microphone and stand near the gates; stock banner flags tied from the stage corner to the columns and between them; the stage has a red pleated skirt, two steps, boom/tall/fallen mic stands, a second drum and speaker, instrument bags. **Floor.** Litter: 0.6 of F6's count, 55 % drifts at the wall feet and corners, one thin trail entrance -> gates, piles at benches, column feet, queue lines, the stage and the tables; no free scatter; red luxury bags only 4, at walls. Carts and dollies moved from the open floor to the walls. New floor objects: a roped queue funnel to the wide gate (stock poles and ropes), a dropped banner and a toppled pole in the middle, door mats at the six turnstiles. **Booths.** Brass framed fare table / zone map and timetable notices on the fields above the windows.

Measured: `studio check` ok, no errors, no `ZOMBIE_STOPS`, reach 69 / 0, routes clear, WALKABLE_OFF_NAV only the two old ones (a first F7b seed made a 16 cell pocket between the pulled table and its chairs: reseeded); clearance 12 of 12 (a funnel pole on `fare_gates` moved); 711 props (2.35 per 10k: the litter cut lowers density, stock 3.06), 112 distinct models. Acceptance batch **10 of 10 PASS** on the final bake of build F7a (`plans/batch1.out`); F7b's dressing (litter, tables) was only checked offline and in the shoot, the batch was not rerun.
Frames: final bake of F7a, default vision (`on`): lum 0.079, floor_lum 0.075, ceil_over_floor 0.87 (was 1.14), all_ps 49, floor_ps 11.6. The `fare` vision shoot of F7b (`on_fare`, `sheet_fare_vision.png`) ran on a DRAFT bake (the pendants moved after the final bake, so the live start re-baked in draft): lum 0.073, floor_lum 0.069, ceil_over_floor 1.21, all_ps 41.9, floor_ps 5.4. **Targets missed: ceil_over_floor (0.75 target) and floor_ps (20+).** The ceil metric is the top 30 % of the frame, which includes the walls' upper tile; the draft bake carries less bounce on the floor. Not measured on a final bake of F7b: a final run of the F7b build is the next step. Looked at the sheet: clean marble floor with sparse drifts, tables visibly skewed in `fare_banquet` / `fare_announcer`, pendants warm on the banquet, fare table pictures on the booths, red queue ropes at the gates.

**F7c (second final run, the final bake of the last build).** Mid-floor anchors for the long views, stock models, off the walk lines: the cleaner's bucket and mop with a wet-floor sign (`fare_board`), a luggage trolley with bags mid-floor and a news stand (`fare_entrance`, `fare_long_east`), a loaded industrial cart (`fare_long_west`), two toppled stanchions with a rope lying beside them. No paper added.
Measured on this build: `studio check` ok, no errors, no `ZOMBIE_STOPS`, reach 69 / 0, WALKABLE_OFF_NAV only the two old ones; clearance 12 of 12; 722 props (2.39 per 10k); acceptance batch **10 of 10 PASS** (`plans/batch1.out`, usermap of this build). Frames, median of 12, final bake:
`fare` vision (`on_fare`, `sheet_fare_vision.png`): lum 0.073, floor_lum 0.071, wall_lum 0.066, ceil_lum 0.068, **ceil_over_floor 1.22 (target 0.75, miss)**, all_ps 40.7 (in 30 to 45), **floor_ps 5.5 (target 20+, miss)**, tile_sd 1.16. Default vision (`on`): lum 0.077, floor_lum 0.070, ceil_over_floor 1.19, all_ps 43, floor_ps 5.5. floor_lum and all_ps are in range; the ceiling is not darker than the floor in the metric. The earlier F7a reading of 0.87 (ceil) and 11.6 (floor_ps) did not survive F7b/F7c: the pendants moved and the litter was cut, and the litter was part of the floor's local contrast (floor_ps counts pixel spread, clean marble is smooth). Cause not isolated: the ceil metric is the top 30 % of the frame (it includes the upper tile and the lit tube bodies), and the floor pools are few and broad. Next levers, not done: darker upper wall tile, dimmer emissive tube models, and a larger pool-to-shade ratio on the floor (fewer tubes at higher intensity). Looked at the sheet: anchors read in `fare_board` (mop, sign), `fare_entrance` (news stand, trolley, stanchions in the middle ground); in `fare_long_east` / `fare_long_west` they are small and far, the floor still reads wide.
Note: the first shoot after this final run lost its live session (a 90 s reload while other sessions held the machine); the one queued retry worked.

## 11. Round F8 (29 Nov, worker F7 again): pools back under sources, litter, the New Year banner

**Blind review 13 (same panel; lead's reading):** F7 5.89, F6 anchor 6.62, stock 7.29: F7 regressed. Lighting 5.39 (F6 6.33), density 5.44 (5.92). "Flat lighting over a huge empty repeated floor" (`fare_board` 4.8 to 5.2); "party tables out of place in a transit hall, no logic". Sharpness measured equal to F6 (ignore "low-res"). Cause of the light drop: F7 removed the fixtureless coffer pools and floor_ps went 9 -> 5.5.

Built: (1) the 14 narrow shadowed floor pools of F5 / F6 (20 / 40, 0.34, radius 520) are back, each under a visible source: a stock ceiling spotlight model (`light_interior_ceiling_spotlight_01_on`) hung from the coffer at the pool's origin, the spot starting 18 under it; the darker ceiling tile, banquet pendants, stage lights, board wash and booth spill stay. (2) Litter 2.0 x the F7 base = 0.85 of F6's count: 45 % wall-foot drifts and corners, 12 % the entrance -> gates trail, 28 % clusters (column feet, queue lines, benches, stage feet, the five anchors), the rest a light scatter on the open floor; the five anchors stay. (3) The gala is legible: the Arcade's `banner_new_year.png` ("HAPPY NEW YEAR 1985", our existing picture, no new text) hangs two-sided, 320 x 48, on the banquet's axis (x 700, y 3880, z 135) on wires to the ceiling, with bunting strips from its ends to the middle column's face; stock flag banners between the columns. First try (x 560, z 235) was out of every camera's frame in the shoot (found by looking); moved lower on the axis and re-shot (dressing only, the final bake carried).

Measured: `studio check` ok, no errors, no `ZOMBIE_STOPS`, reach 69 / 0, WALKABLE_OFF_NAV only the two old ones; clearance 12 of 12; 1,139 props (3.77 per 10k, F6 3.86); acceptance batch **10 of 10 PASS** (`plans/batch1.out`, usermap of the F8a build; the banner move that followed is render-only dressing and was not re-batched).
Frames median of 12 under the `fare` vision, final bake carried (`on_fare`, `sheet_fare_vision.png`; the first shoot, banner out of frame, is `on_fare_f8a`, `m_fare_vision_f8a.json`):

| | F6 | F8 first shoot | F8 final (banner moved) |
|---|---|---|---|
| lum | 0.068 | 0.073 | 0.070 |
| floor_lum | 0.061 | 0.075 | 0.083 |
| ceil_over_floor | 1.14 | 0.84 | **0.70** (target 0.75: met) |
| all_ps | 34.8 | 45.6 | 39.9 (30 to 45: met) |
| floor_ps | 9.0 | 5.6 | **5.8 (F6 9.0 / target 20+: not met)** |

Looked at the sheet: the banner reads in `fare_long_west` and `fare_banquet` (large, red on cream, bunting to the columns); not in `fare_announcer` (it hangs behind the camera's view). Floor has a light scatter with drifts again; the anchors show in `fare_board` (mop, sign), `fare_entrance` (news stand, trolley, stanchions). floor_lum 0.083 is above the 0.075 ceiling of the band. **floor_ps did NOT come back with the pools** (5.8 against F6's 9.0): the pools are in the frames (spotlight models visible on the coffers) but the metric, the 90th / 10th percentile of the blurred floor band, stays flat; F6's 9.0 had a darker ceiling bounce and a heavier litter. Cause not isolated; the pool-to-shade ratio on the floor (fewer wider-spaced pools, less fill from tubes and wall washes) is the next lever, not done.

## 12. Round F9 (29 Nov): F6's light layout back, bodies for every light, the banner inside the frames

**Blind review 14 (same panel; lead's reading):** stock 7.92, F6 6.52, F8 6.14, F7 5.87. F8 recovered part of F7's loss, F6 still wins and lighting is the gap (F6 6.0, F8 5.44): "dim, flat, muddy", "blobby harsh shadows", "floor yellow and washed" under the banquet pendants, "ceiling lights float with no fixtures". **Lesson:** the `ceil_over_floor` target (0.75, from the stock ratio 0.55) did not predict the reviewers. F7 and F8 met or approached it by darkening the ceiling tile, cutting the lit panels (7 -> 3) and the lit cove strip with its spots, and the hall read murkier; F6's brighter ceiling scored better. A single frame ratio measured against stock is not a design target; the blind score of the frames is the judge, and a metric target is kept only after a review confirms it moves the score.

Built (F9): F6's layout exactly again: the original ceiling tile (`ceiling_material` no longer called), seven lit ceiling panels, the lit cove strip and its eight cove spots, tubes at 0.36. Kept from F7 / F8: the 14 floor pools under visible stock spotlight models, the stage lights and footlights, the board wash, the booth spill, the booth pictures, queue funnel, anchors, banquet skew, litter 0.85 of F6, bunting. New: a stock spotlight body for each of the 8 wall washes and the 2 board wall washes (the spots that floated), the banquet pendants halved (0.7 -> 0.35) with a wider cone (20 / 40 -> 30 / 60) against the washed yellow floor. The banner is 240 x 36 at z 100 on the banquet axis (was 320 x 48 at z 135), wires and bunting to the middle column as before.

Measured: `studio check` ok, no errors, no `ZOMBIE_STOPS`, reach 69 / 0, WALKABLE_OFF_NAV only the two old ones; clearance 12 of 12; 1,145 props (3.79 per 10k); acceptance batch **10 of 10 PASS** on this build (`plans/batch1.out`). Frames median of 12, `fare` vision, final bake (`on_fare`, `sheet_fare_vision.png`; F8 kept as `on_fare_f8`, `m_fare_vision_f8.json`):

| | F6 | F8 | F9 |
|---|---|---|---|
| lum | 0.068 | 0.070 | 0.066 |
| floor_lum | 0.061 | 0.083 | 0.063 |
| ceil_over_floor | 1.14 | 0.70 | 0.90 |
| all_ps | 34.8 | 39.9 | 38.1 |
| floor_ps | 9.0 | 5.8 | 5.0 |

Looked at the sheet: the banner is fully inside `fare_long_west` and `fare_banquet` (red lettering on cream, bunting beneath), a strip of it at the top of `fare_announcer`'s neighbour `fare_arcade_door` frame edge; the pendants' floor under the banquet is still warm but less blown; the ceiling reads as F6's again with the lit panels and cove. floor_ps stays at 5.0 (F6 9.0) although the pools are in; whether the pools or the litter drive F6's 9.0 is not isolated. No new blind review of F9.

## 13. Lead decision (29 Nov, night): the Fare Hall goes back to F6

Blind reviews 13, 14 and 15 each put the F6 frames (4 byte-identical anchors) above the newer round: review 13 F6 6.62 / F7 5.89; review 14 F6 6.52 / F8 6.14; review 15 F6 6.54 / F9 6.14 (stock 7.29 to 7.92 in the same panels). Three rounds of light and dressing changes (focal lights, darker ceiling, litter drifts, gala banner, mid-floor anchors, visible spot bodies) did not beat F6, and no single change was isolated. So `fare_hall.py` and `fare_dress.py` are restored to F6 (commit 4b12302); F7 to F9 stay in the history (sections 10 to 12) as measured dead ends. What the reviewers keep naming in F6 and later rounds is not light or dressing: the large repeating floor tile with no wear (needs real decals, which Studio cannot emit yet: platform task), and the booths' blocky flat panels (geometry). Those are the next levers.

Final run on the restored F6 head fa2f77b (worker F7, 29 Nov): `studio check` ok, no errors, reach 69 / 0, clearance 12 of 12, acceptance batch 10 of 10 PASS; `fare` vision, median of 12: lum 0.066, floor_lum 0.060, ceil_over_floor 1.10, all_ps 37.1, floor_ps 6.1 (F6 as first measured: 0.068, 0.061, 1.14, 34.8, 9.0); the frames match F6 (wheelbarrows, red bags, straight banquet row) with no body, blood or glow; sheet `fare\sheet_fare_vision.png`.
Lead note on `floor_ps` (6.1 now against F6's first 9.0): F6's first frames still carried the zombie bodies, their blood and the spawn glow on the floor (the test tool's, closed in section 8); that local contrast inflated `floor_ps`. Clean frames of the same hall read about 5 to 6, so 9.0 was never a real F6 value and the F7-F9 "floor_ps target" chased an artifact.
