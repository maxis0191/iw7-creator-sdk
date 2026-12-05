# Station Zero: finishing the map (lead plan, 1 Dec 2026)

The owner's order of 1 Dec 2026: "Finish map". This page is the plan; `PLAN.md` keeps the state.

## 1. Where it stands (inventory of 1 Dec, bible `02-WORLD.md`)

Built and merged on `claude/sz-film` (one Studio document, sections at the bible's coordinates):

| Zone | Section doc | Last blind score (stock) |
|---|---|---|
| Fare Hall | F1-FARE-HALL.md | 6.4 to 6.7 (7.3 to 7.9) |
| Underpass Arcade | A2, A3A, A3B | 7.3 to 7.4 (7.5) |
| Escalator Hall | E1-ESCALATOR-HALL.md | 5.90 (7.70) |
| Platform A West and East, the 23:47 (six walkable cars), east tunnel mouth | P1-PLATFORM-A.md | 5.74 (7.52) |
| Terminus (Pack-a-Punch) | T1-TERMINUS.md | not reviewed |
| Capsule Post (fast travel) | 03-TRANSPORT.md sections 10-12 | not reviewed |

Not started (13 of the bible's 19 zones): the Cordon, Transit Police Post, Shelter 7, the Breach, Staff Stair and Dock, Lodestar
Exchange, Bellows Vault, the Parlour, the Boneyard, Signal Cabin, Converter Hall, Car Barn, the Sump. Five base rooms still stand in
their footprints (`stair_b` = Breach, `platform_b` = Parlour, `service_tunnel` = Boneyard, `generator_room` = Converter Hall,
`control_room` = Exchange; `maint_corridor` sits under the Signal Cabin).

## 2. Definition of done (the map, not every system of the bible)

1. All 19 zones exist at the bible's boxes and heights, joined by the 17 doors at the bible's prices, with the four loops and the
   three pockets of `02-WORLD.md` section 3; no base room of the old generator map is left visible.
2. Every zone carries its bible gameplay (perks, wall buys, wheel positions, traps that exist, power breaker in the Converter Hall,
   Capsule Post hatches at PLAZA, EXCHANGE, BARN, PARLOUR with the lever in the Bellows Vault, the Terminus trip), spawners walked out of
   believable places, navigation that zombies use (stock rounds reach the player in every zone).
3. Look: every new zone at least at the level of the built ones (blind score 6.0 or more against the same anchors), then one
   whole-map quality pass toward stock; the bar of `QUALITY-BAR.md` part C stays the target, not the gate of this pass.
4. Whole-map proof: acceptance batch of every zone, real rounds 1 to 20 through the map, a soak, the network lab with eight players,
   records and memory inside budget, then the official-client gate before any deploy (owner rule).

Not part of "the map" (own packages, some in other sessions): the Night Inspector and the Rollers, new wonder weapons, the Tab
page, emotes, voice lines (frozen by the owner), camos.

## 3. The tool first: one base from all sections (T0)

Every section so far wrote its own base script that starts from the previous one (`fare_base.py` -> `esc_base.py` -> `plat_base.py`,
then the Post's overlay). Sections built in parallel would fight over that chain, and the root base cannot be regenerated (lost train
inputs, `RESTORE-RUNTIME.md`). T0 makes it declarative: each section owns a `base_edits` file (remove light rows / power fixtures /
gameplay rows in a box, move or add a perk, wall buy, wheel, door, spawner, module, power switch) and one command composes the station
base from the root emitted base and every section's edits in a fixed order, refusing two sections that edit the same row. Proof: the
composed base equals today's `post_base`+P1 base byte for byte for every file the build reads.

### Base edits (T0, built 1 Dec 2026)

The command: `python -B tools-source/iwzmap/station_zero/film/base_compose.py --root <root emitted base> --out <composed base> [--extra <edit file>]...`
(root = `C:\studio-data\sz\film\station\base`, the emit that cannot be regenerated). Each section owns ONE file
`tools-source/iwzmap/station_zero/film/edits/<section>.json` (or `.py` with a dict `EDITS`): `{"section": "x", "ops": [ {"verb": ...}, ... ]}`.
`edits/ORDER` is the one place that lists the sections in the order they apply (today: fare, esc, post, plat; a new section is a new line and a new file).
The composer copies the root, applies every op in that order on an in-memory model of the base files, writes them once, and writes `compose_report.json` (per section, per op:
rows removed, moved, set, added). It is pure: the same root and edits give the same bytes, the root is never written.
A row that another section already edited is never touched: the composer stops with `Conflict: sections A and B both edit the <table> row {...}` (rows are known by their content,
so the check survives the Capsule Post overlay). Today's four sections compose to the SAME BYTES as the old four-script chain (`fare_base.py`, `esc_base.py`,
`sz_post_place.py overlay`, `plat_base.py`, which stay in the repository as the reference of that proof until the next section lands).

Selectors (`where`, `keep`): a field name = a value, or `zone`, `box` [x0,y0,z0,x1,y1,z1], `box_xy` [x0,y0,x1,y1], `near` {at:[x|null,y|null,z|null], tol, strict},
`has` <field>, `name_prefix`, `model_glob` [globs], `not` {..}, `any` [{..}]. For entity blocks of `ents.txt` the fields are `classname`, `targetname`, `model`, `origin`,
`name` (key 638), `linkname`, `target`.

| Verb | One example |
|---|---|
| `remove_box` | `{"verb":"remove_box","table":"lights","where":{"zone":"platform_a"},"keep":[{"has":"cue"},{"box_xy":[197.5,1421,1800.5,1555]}]}`: rows of a layout table; `table` can also be `ents`, `smodels`, `scriptables`, `gsc_lines` (`contains`). Lights recount `light_groups`. `keep` = the exceptions. |
| `set` | `{"verb":"set","table":"stairs","where":{"zone":"stair_a"},"fields":{"steps":40},"expect":1}` or `{"verb":"set","path":"quest.trap_third_rail_volume.box[3]","value":197.5}` (`delta` moves a coordinate list; `optional` skips a missing path) |
| `rezone` | `{"verb":"rezone","table":"lights","from_zone":"platform_a","outside_box":[...]}`: a kept row outside the box takes the zone whose box holds it |
| `move` | `{"verb":"move","table":"interactions","moves":[{"where":{"kind":"perk_machine_run"},"near":{"at":[2630,2900,-320],"tol":1},"to":[-1900,2382,-320],"yaw":270,"expect":1}]}`. Matching is decided on the untouched rows first (two machines can swap). `"target":"ents"` moves the entity blocks of the same machine, `"scriptables"` its stock sign row, `"views"` the lab views. A perk is moved by four ops (interaction, hint light, body model, ents block) listed together in the section's file. |
| `add_machine` | `{"verb":"add_machine","kind":"perk_machine_flash","at":[4000,2166,-320],"yaw":270,"zone":"car_barn","scriptable":"perk_machine_quickies_sign"}`: a NEW perk machine with the four parts `move` handles (interactions row + its script_struct block, hint light, the stock sign's scriptables row or a `body` model row + block, ents). `parameters:""` = powered at start. Refuses a machine that exists. The stock kind names are `scenegen.Emitter.PERK_SCRIPTABLE` (`flash` = Quickies = `perk_machine_quickies_sign`). |
| `add_wheel` | `{"verb":"add_wheel","at":[5270,1560,-320],"yaw":180,"zone":"car_barn"}`: a mystery wheel position on the first free of the nine stock wheel scriptables (interactions row, sign row, hint light, spinner / out_of_order / wheel_fx_spot blocks). `existing:true` only completes a wheel whose rows are in the base but whose blocks were lost with a removed room. |
| `set_ents` | `{"verb":"set_ents","where":{"name":"debris_750","target":"pf7_auto209"},"set":{"638":"debris_1000"},"expect":3}`: keys of entity blocks (a door's price is its interaction name). |
| `add_ents` | `{"verb":"add_ents","blocks":[{"classname":"script_model","targetname":"x","model":"m","origin":[0,0,0],"angles":[0,90,0]}]}` |
| `gsc_insert` / `gsc_replace` | `{"verb":"gsc_insert","anchor":"    print( \"...\" );","lines":["    r = 0;"]}`; `{"verb":"gsc_replace","old":"( 2600, 1600, -350 )","new":"( 197.5, 1600, -350 )"}` |
| `add_module` | `{"verb":"add_module","name":"zero_stud","after":"cp_iwz_visions::init();"}`: `modules/<name>.gsc` of the SDK written with the markers, listed in `layout.json`, started by the level script after the anchor line |
| `set_lighting_room` | `{"verb":"set_lighting_room","box":[-2464,1136,-464,2464,2464,80],"rgb":[0.86,0.9,0.88]}` |
| `post_overlay` | `{"verb":"post_overlay","models_port":"${POST_MODELS}"}`: the Capsule Post (`sz_post_place.overlay`); `${POST_MODELS}` = `--post-models` or `SZ_POST_MODELS` |
| `swap_train` | `{"verb":"swap_train"}`: the base cars become the silver model and their navigation is laid (`plat_train.base_rows`, `base_nav`) |
| `remove_room` | `{"verb":"remove_room","zone":"maint_corridor","doors":["d_platform_corridor"]}`: every row, entity block, light, door, spawner, volume (the volumes after it are renumbered, `triggers.txt` loses its line), table line, `portal:` gap region and level-script line of the room, and the props in its box except the Capsule Post's. Its render, collision and navigation are cut by the DOCUMENT: the composer writes `cuts.json` and `station_doc.py` adds one Studio `replace` layer per entry. A perk, wheel or switch still in the room goes with it: move it out first (a `move` op in an earlier section). |

Build chain: `sh tools-source/iwzmap/station_zero/film/station_build.sh <data folder> [--final] [--extra <edit file>]... [--look-section <s>]` = compose -> doc -> `studio check` ->
compile (no bake) -> bake (draft; `--final` for the release bake) -> live start (baked) -> usermap copy `<data>/um/cp_iwz` with a staleness check (the `.ff` must be newer than
the document and the base) -> live stop. It finds the SDK from its own location and writes `<data>/logs/*.json`; it replaces the first four steps of the lead's `canon.sh`.
Conformance (2 Dec 2026): `python -B tools-source/iwzmap/station_zero/film/conformance.py --base <composed base> --doc <station_doc.py folder> [--json out.json] [--strict]` prints one table, zone by zone, each perk, wall buy (class, price), wheel position, door (price), power breaker and Capsule Post hatch as `ok` / `missing` / `wrong place` / `wrong price` against `film/bible_contents.json` (the bible's contents, transcribed once). The doors, wall buys and wheels of most sections are objects of the DOCUMENT (`B.door`, `B.wallbuy`, `B.wheel`), not rows of the base: give `--doc` or the tool sees only the base. Tests: `python -B -m unittest tests.test_conformance`. `edits/gameplay.json` holds what it found.
Unit tests: `python -B -m unittest tests.test_base_compose` in `tools-source/iwzmap` (a synthetic base, every verb, the conflict refusal, the order, purity).

## 4. Sections (each: its own module files, its base edits, its acceptance plans, frames, one blind review)

| Wave | Worker | Zones | Replaces | Notes |
|---|---|---|---|---|
| 1 | S-W | the Breach, the Parlour, the Bellows Vault | `stair_b`, `platform_b` | D6 from the Fare Hall, D10; the Breach ramp to the Parlour; Bon Voyages back to the Parlour; the lever moves to the Vault (with the Post worker) |
| 1 | S-E | Signal Cabin, Converter Hall | `maint_corridor`, `generator_room` | D11, D12; the power breaker moves into the Converter Hall; cabin at -160 with its window on the platform |
| 1 | S-N | Transit Police Post, the Cordon | (new) | D1, D2, D5 open; the Cordon at +192 above the Fare Hall entrance stair |
| 2 | S-X | Lodestar Exchange, Staff Stair and Dock | `control_room` | D16, D17 |
| 2 | S-B | Car Barn, the Sump | (new) | D13 from the tunnel, D14, D15 |
| 2 | S-Y | the Boneyard, Shelter 7 | `service_tunnel` | D7, D8, D9 |
| 3 | P | Capsule Post re-placed at the bible's four hatches; tubes rerouted | | after waves 1-2 |
| 3 | Q | whole-map quality pass (light, density, decals, the train's black side) | | |
| 3 | Z | whole-map proof (section 2.4) | | |

About four workers at once. Each section worker reads first: its zones in `02-WORLD.md` section 4, `F1-FARE-HALL.md` and
`E1-ESCALATOR-HALL.md` (how a section is built and reviewed here), `QUALITY-BAR.md`, `WORKER-RULES.md` in `C:\studio-data\sz\film`.

## 5. The canonical build (the starting point of every section, 1 Dec 2026)

Lead's chain `C:\studio-data\sz\film\station\canon\canon.sh` on `claude/sz-film` 3b0c6d7: fare base -> esc base -> Capsule Post overlay
(int3 models, Neon plates) -> Platform A base -> document -> check -> compile -> final bake -> usermap -> one batch.

| Measure | Value |
|---|---|
| usermap | `C:\studio-data\sz\film\station\canon\um\cp_iwz`, `cp_iwz.ff` 306,001,300 bytes, sha1 279d48a2554724cc |
| final bake | 3,659 s on a machine shared with three workers' builds (22 min when alone, P1 R9) |
| Forge batch (no cache) | 31 of 32: film acceptance 13/13, Platform A 16/16, Capsule Post routes 224/224 and rules 39/39; `cp4_input` 4/6 (the lab client drops the second 200 ms tap after a cold boot: the server logs no trigger for it; ledger `lab-press-lost-after-capture`) |
| Capsule Post records | 24 of its budget of 24 (`T1 INIT records=24`) |

Open budgets (to be measured per section and written here): snapshot records of the whole map (headroom was 58 before the Post and
Platform A), static props per zone, bake minutes per section.

## 6. Whole-map blind panel of 2 Dec 2026 (review_map1)

First panel over every zone at once, on one whole-map draft bake (Q1, `claude/sz-light`, usermap sha1 2f1fbea3): 2 frames per zone (`C:\studio-data\sz\film\station\light\frames`),
the anchors of review 9 byte-identical (10 stock frames, 5 Arcade round-8 frames), 54 frames shuffled, 3 independent reviewers. Key `control\r2\review_map1_key`, scores
`C:\studio-data\sz\film\review_map1\score.txt`. Anchors held: stock 7.87 (7.79 in review x1), r8 7.53 (7.55).

| Zone | Mean | Shipped | Zone | Mean | Shipped |
|---|---|---|---|---|---|
| platform_a | 7.83 | 100 % | police_post | 6.33 | 0 % |
| arcade | 7.57 | 100 % | signal_cabin | 6.33 | 17 % |
| stair_a (Escalator Hall) | 7.57 | 100 % | shelter7 | 6.20 | 0 % |
| fare_annex | 7.47 | 100 % | cordon | 5.67 | 0 % |
| esc_east | 7.40 | 100 % | staff_stair | 5.67 | 0 % |
| ticket_hall (Fare Hall) | 7.33 | 83 % | parlour | 5.60 | 0 % |
| tunnel_e | 7.33 | 33 % | exchange (purple cast still in) | 5.37 | 0 % |
| boneyard | 7.10 | 50 % | sump | 5.24 | 0 % |
| car_barn | 6.67 | 17 % | converter_hall | 4.97 | 0 % |
| | | | breach | 4.73 | 0 % |
| | | | vault | 4.27 | 0 % |
| | | | terminus | 4.00 | 0 % |

**The bar from here is stock, not 6.0:** a zone is done at 7.3 or more in a panel with these anchors. Look work goes worst first, one zone at a time:
Terminus, Vault, Breach, Converter Hall (with the arc lights that cast the Exchange's and the Barn's violet: Q1 measured, deleting them gives 0.000 purple), Sump, Exchange,
Parlour, Staff Stair, Cordon, Shelter 7, Signal Cabin, Police Post, Car Barn, Boneyard. Reviewers' words for the three worst: Terminus "every surface the same repeating green
stripe, a tiny object in a huge empty room, the red pedestal a placeholder"; Vault "huge empty floor with a smeared texture"; Breach "stairs a single stretched wood slab, no
purpose". Known crash risk: the gas grade `cp_zmb_bw` (Parlour, Vault, Breach) killed the live session twice when set (Q1 report; not proven) - not in any shipped build until proven.

### 6.1 Terminus passes T2-T4 (2 Dec 2026): parked at 5.4-6.6
Blind panels (3 reviewers, stock anchors 7.4-8.0 in the same panels): T1 3.15, T2 drawn paper 4.0, T3 stock surfaces + props 6.63 / 5.93 / 5.82, T4 Arcade-method architecture 6.02 (pass 1) / 5.43 (pass 2 grime), with T3 p8 at 6.03 in T4's panel. Panel-to-panel noise on the same frames is ~0.6: compare versions only inside one panel.
Merged: T4 (c67d461), Forge t1_buy 34/34, t1_trip 31/31 on the whole map. Readability rose to 7.1-7.7; materials stayed 4.2-4.7.
Lead's reading of the remaining defect (zoom of final2): no texel pixelation; the procedural bricks are small on screen with strong per-tile tone variance, which reads as a pixel mosaic, and the gloss/normal maps do not show. Grime as flat bands and floor dirt as an overlay read pasted. Next Terminus pass (later, not now): per-tile tone variance down to ~0.02, larger glazed tiles with visible specular, grime as a vertical gradient baked into the tile picture, a train car or another large silhouette to fill the floor.
Lessons for every zone: (1) shoot on a final bake (draft leaves white squares, paper-pile models leave black blots); (2) never cut decoration without replacing its density; (3) Studio-built rooms need architecture (Arcade kit) AND calm materials: noisy procedural tone reads cheap.

### 6.2 Whole-map final bake integ7: new baseline (2 Dec 2026, lead)

Build integ7 (head c67d461, `C:\studio-data\sz\film\station\integ7`, W1.md): final bake 51 min, 5.44 M texels, 311 bake lights, voxel lights 56,143/65,535, usermap sha1 9791950c0ae8f121. Conformance 74/82 (6 spawner counts, Capsule Post hatch placed in police_post, 1 extra spawner). Purple cast gone (Exchange max 0.499 to 0.000, Car Barn 0.385 to 0.002). Forge 95/97: p1_train `chase:z_deck_c.reached` 1/2 regressed since integ6 (diagnosis running), x1_ex_a `chase:z_trench_b.reached` 1/2 as in integ6.

Blind panel review_map2 (same 39 cameras as review_map1, same 15 anchors; key `control\r2\review_map2_key`). Anchors scored 0.3-0.45 lower than in map1 (stock 7.56 vs 7.87, r8 7.08 vs 7.53), so read zone changes against that shift.

| zone | map2 | map1 |
|---|---|---|
| vault | 2.73 | 4.27 |
| breach | 4.00 | 4.73 |
| converter_hall | 4.83 | 4.97 |
| parlour | 4.83 | 5.60 |
| sump | 5.16 | 5.24 |
| staff_stair | 5.47 | 5.67 |
| exchange | 5.53 | 5.37 |
| tunnel_e | 5.77 | 7.33 |
| police_post | 5.97 | 6.33 |
| cordon | 6.13 | 5.67 |
| signal_cabin | 6.30 | 6.33 |
| terminus | 6.37 | 4.00 |
| car_barn | 6.43 | 6.67 |
| stair_a | 6.70 | 7.57 |
| esc_east | 6.73 | 7.40 |
| shelter7 | 6.73 | 6.20 |
| fare_annex | 6.80 | 7.47 |
| ticket_hall | 6.93 | 7.33 |
| boneyard | 7.16 | 7.10 |
| platform_a | 7.20 | 7.83 |
| arcade | 7.43 | 7.57 |

Order of work from this baseline: Vault (V1 rebuilding), Breach, Converter Hall, Parlour, Sump, Staff Stair, Exchange, Tunnel E (party car: rows of shoes on seats and floating ceiling debris read as odd; flat light). Density is the weakest axis in 9 of the 10 lowest zones.

### 6.3 integ8 (Vault + Breach rebuilt, door-bay nav fix): blind panel review_map3 (3 Dec 2026, lead)

Build integ8 at bcb31db (W2.md in `C:\studio-data\sz\film\station\integ8`). Panel review_map3: same cameras as map1/map2, same 15 anchors; platform_a, stair_a and ticket_hall cameras missing from the integ8 shoot (unchanged zones). Anchors scored ~0.4 higher than in map2 (stock 7.94 vs 7.56, r8 7.75 vs 7.08).

- Vault 2.73 -> 5.57 (+2.8). Reviewers: final bake reads murky, low-contrast sepia; floor still empty in door frame. Next: zone grade/contrast and key light on the final bake.
- Breach 4.00 -> 5.70 (+1.7). Reviewers: stretched, smeared texture on the stair treads (concrete_curb_dry_01 on long tread boxes); dark destination at the foot. Next: tread material scale/UV.
- Converter Hall 4.50 and Parlour 4.83: these frames are the OLD zones (sz-conv1 and sz-parlour1 merged after integ8); their rebuilds go into integ9.
- Terminus 5.60 (6.37 in map2): pixel-mosaic tile and brick textures (known, 6.1); panel-to-panel noise on a parked zone.
- Arcade 7.97 now level with stock 7.94.

### 6.4 integ18: blind panel review_map4 (5 Dec 2026)

Panel on the golden build integ18 (`C:\studio-data\sz\film\station\integ18`): the same 33 zone cameras as map3 (frames taken from `integ18\frames`, same file names), the 15 anchors byte-identical from review_map3 (10 stock, 5 r8), seed 44, 48 frames, 3 independent Sonnet reviewers (forward, reverse, second-half-first reading orders). Key `control\r2\review_map4_key`, scores `C:\studio-data\sz\film\review_map4\score.txt`. Anchors shifted down: stock 7.44 (map3 7.94, -0.50), r8 7.31 (7.75, -0.44). Panel-to-panel noise is ~0.6, so read zone changes against that shift. Only 1-2 frames per zone: treat as a ranking, not a verdict.

| zone | map4 | map3 | shipped (map4) |
|---|---|---|---|
| vault | 5.37 | 5.57 | 0 % |
| cordon | 5.40 | 5.70 | 0 % |
| breach | 5.43 | 5.70 | 0 % |
| police_post | 5.63 | 6.57 | 0 % |
| exchange | 5.70 | 5.80 | 0 % |
| shelter7 | 5.74 | 6.60 | 0 % |
| esc_east | 5.87 | 7.27 | 0 % |
| staff_stair | 6.27 | 5.27 | 0 % |
| fare_annex | 6.30 | 7.50 | 0 % |
| car_barn | 6.43 | 6.80 | 0 % |
| signal_cabin | 6.47 | 6.23 | 0 % |
| sump | 6.53 | 4.77 | 33 % |
| converter_hall | 6.63 | 4.50 | 33 % |
| terminus | 6.83 | 5.60 | 0 % |
| tunnel_e | 6.83 | 6.43 | 33 % |
| boneyard | 7.10 | 6.77 | 33 % |
| arcade | 7.23 | 7.97 | 50 % |
| parlour | 7.50 | 4.83 | 83 % |
| anchor stock | 7.44 | 7.94 | 73 % |
| anchor r8 | 7.31 | 7.75 | 73 % |

Done (7.3+ bar): none strictly; Parlour 7.50 is the only zone above it. Arcade 7.23 is within panel noise of the bar. Lighting is the weakest axis in the worst zones (Cordon 4.33, Police Post 4.17, Exchange 4.50, Shelter 7 4.67).
Worst five, reviewers' words:
- Vault 5.37: "simplistic low-poly props and uniformly flat orange floor tiles"; "flat low-poly blower and cart with flat untextured look" (materials 4.33).
- Cordon 5.40: "huge dark empty paving, taxis low-res, muddy red smear on the wall"; "nearly unlit, taxis and floor flat and hard to read"; "flat black sky".
- Breach 5.43: "huge empty repeated concrete steps with a single barrel, nothing to anchor the place"; "foreground beams are black silhouettes and the subject hall is tiny and murky".
- Police Post 5.63: "almost black room and scratchy flat floor with sparse content"; "very dark, counter looks empty".
- Exchange 5.70: "cabinets are flat dark boxes, middle is a black void"; "large bare floor and wall with heavy dark gradient and plain stucco".
Movers vs map3: Parlour +2.67 and Converter Hall +2.13 and Sump +1.76 (map3 had the old zones), Terminus +1.23; Esc East -1.40, Police Post -0.94, Fare Annex -1.20, Shelter 7 -0.86 (1-2 frames each; anchor shift -0.5 explains part).

Notes on the map3 column: the map3 rows for Parlour (4.83), Converter Hall (4.50) and Sump (4.77) scored the OLD zones (sz-conv1, sz-parlour1 merged after integ8, Sump likewise rebuilt since), so their gains are rebuild gains, not like-for-like noise. Vault and Breach were already the rebuilt versions in map3. Panel size: 48 frames (33 zone frames from `C:\studio-data\sz\film\station\integ18\frames\<zone>\`, 15 anchors).
Drops beyond the anchor shift (stock -0.50, r8 -0.44): Esc East 7.27 -> 5.87 (-1.40, about -0.9 beyond the shift; one frame, `esc_land_e`) and Fare Annex 7.50 -> 6.30 (-1.20, about -0.7 beyond; two frames, `fare_band`, `fare_banquet`). Both are real candidates for a regression in integ18 lighting (lighting 5.33 and 5.00 in map4), not yet confirmed: one or two frames and ~0.6 panel noise; a re-shoot of the same cameras on integ18 vs integ8 side by side would settle it.
