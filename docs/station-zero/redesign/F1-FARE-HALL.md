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
