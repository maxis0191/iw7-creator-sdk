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
