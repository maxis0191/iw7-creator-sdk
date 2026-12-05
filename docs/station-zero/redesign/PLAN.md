# Station Zero: the rebuild (lead decisions, 27 Nov 2026)

The owner rejected the map of 27 Nov (round 19): shops that are coloured boxes, a room with a "PACK-A-PUNCH" sign,
ugly assets, "an assembly of limited assets". This page is the lead's decisions for the rebuild. Evidence:
[INVENTORY](INVENTORY.md) (what the tools can author), [QUALITY-BAR](QUALITY-BAR.md) (25 measured rules; round 19
fails 18), [FILM-LAYER](FILM-LAYER.md) (the Wyler frame is absent from the map), [TERMINUS-AND-GAPS](TERMINUS-AND-GAPS.md).
Frames of round 19 at 73 cameras, both power states: `C:\studio-data\sz\film\base` (sheets in `sheets\`).
Art direction targets (image generator, not the game): `C:\studio-data\sz\film\concept\{poster,arcade,terminus}.png`.

## 1. What went wrong (so that it is not repeated)

- The bible (`docs/station-zero/`) describes 19 zones, each with a reason. The built map is the nine-zone generator map
  plus one Arcade layer. Rounds 1 to 19 added fill lights and procedural dressing to that; none built a place of the bible.
- The Arcade's shops are five copies of one bay (a 232 x 120 hole in a wall, shelves, cardboard boxes: the same carton
  124 times), one text band each. No authored geometry (603 boxes), no trade, no gameplay inside.
- Pack-a-Punch stands behind a shutter in a hangar under a sign that names it; the bible had already erased that room.
- The lit state (95 % of a match) has no bounced light: every power light is a direct-only runtime light, one network
  record each (167 of 695 records; the official client holds 768).

## 2. Decisions

1. **The film is canon, and it must be on the screen.** `01-LORE.md` stays canon. Accepted from FILM-LAYER section 7:
   proposals 1 (painted one-sheet), 2 (Evelyn Marsh has a face and billing), 4 (the second platform is projected at the
   Terminus), 5 (the photo booth is Copy Stop's; the two Arcade wall weapons go into shops), 6 (four reels, the fourth
   missing; the title monster is the 23:47, the Inspector its face), 7 (stock Afterlife Arcade kept), 8 (shop owners and
   their part in the night), 9 (pictogram instead of "PaP"). Held back: 3 (title theme: audio, later) and 10 (the film-set
   seam in the Car Barn).
2. **One Studio document, sections at the bible's coordinates.** Each section is one self-contained module (its own
   file, its own layers) that survives a change of base. The nine generator zones are replaced section by section;
   base gameplay that must move (Pack-a-Punch first) is removed in the generator and re-declared in a section.
3. **Lit-first lighting** (measured 27 Nov, `C:\studio-data\sz\film\allbaked`, `allbaked2`): every lamp is baked with
   bounce (`group: emergency` on this base); the pre-power state is the dark vision at a manual exposure of -5.5 EV (at -3
   the baked pools read as "dim light on", at -5.5 as darkness); records 695 -> 501. Open, later: emergency lamps as a few
   runtime lights so that they stay bright in the dark state, and three or four hero power lights per zone for the
   power-on moment (TERMINUS-AND-GAPS E, option ii).
   Base for all new work: `C:\studio-data\sz\film\base_lit` (the generator emit with every light in the baked group).
   **Revised 28 Nov ([LIGHTING-GAP](LIGHTING-GAP.md), measured on the Arcade's pass 8):** baking every lamp traded
   "runtime, no bounce" for "bounce, no runtime": a baked light gives no highlight and no coloured pool, and the stock
   maps have both. The rule is now: key lights (shop pools, sign lights, hero fixtures) are always-on runtime lights
   whose bounce is baked; fill stays baked. An unnamed runtime light takes a static template slot and no network record,
   so the count stays at 494. The dark state stays an exposure. Reflection probes are neutral today (one flat colour a
   room): a real reflection source is its own package (W4 of LIGHTING-GAP).
4. **Pack-a-Punch moves to the Terminus** (bible zone 19; target frame `concept\terminus.png`): the stock projector
   machine on a validator post in a room of green-bar printer paper, reached from the cab of the 23:47 for a timed visit.
   No sign names the machine. The alcove, the shutter, `sign_pap` and the three-relay quest leave the generator.
5. **The quality bar is QUALITY-BAR part C.** A section is done when its document counts pass the rules that apply and
   three blind reviewers prefer or cannot tell its frames from stock frames of the same kind of place.
6. **Copy** (anything a player reads) is written by Gemini 4 Neon (`aside exec -p antigravity -m gemini-4-neon`), from
   briefs in `C:\studio-data\sz\film\copy`. Until its text is in, a sign carries canon names only.

## 3. Section 4, the Underpass Arcade (the first slice)

Box x -3000..-1200, y 3500..4300, floor 0, ceiling 256; shop units on the north side, y 4300..4600; entry D4 (1000) in
the Fare Hall's west wall, x -1200, y 3804..3996. Target: `concept\arcade.png`. The entrance is at the east end, so the
shops are on the player's right.

| Unit (west to east) | x | Shop | Front | Inside | Hosts |
|---|---|---|---|---|---|
| U1 | -2960..-2640 | **Needle Drop** (Gil Amory): black and hot orange, a record whose tone arm is a clock hand | door left, window right full of sleeves; shutter a quarter down | sleeve wall, bins, cassette carousel, rental tapes, the jukebox glowing at the back: it closes the long view | jukebox (static now), spawn from the back room |
| U2+U3 | -2630..-1980 | **Copy Stop** (Ines Varga): process blue and white, a page and its copy out of register | double front, central doors open, two windows | two copiers with a bar of green-white light under the lids, blueprint machine, uncollected jobs, the photo booth in the east corner | mystery wheel position (blueprint bay), photo booth (static now), spawn from the back room |
| U4 | -1970..-1650 | **Hole Number Nine** (Dolores Kemp): pink and brown, a doughnut drawn as a 9 | serving counter open to the hall, door at the side | racks, urn, stools, a television, the gala's order bagged on the counter | sub-machine gun 1000 on the side wall, spawn from the kitchen |
| U5 | -1640..-1320 | **Heel & Key** (Tomas Brill): oxblood and cream, a key whose bow is a heel print | a stall: counter across the front, shutter half down; not entered | lasts, key carousel, pegboard of tagged shoes, the key machine, the mould of the Dead-Man's Handle | marksman rifle 1500 on the pegboard at the counter |

Rules of the build (numbers are QUALITY-BAR rules):

- Each front is its own design: full-height glazing between piers, a door or a counter, a fascia box 300 x 68 or larger
  with the shop's logo and name as a picture (rule 2), a roll shutter at a different height, a door card. No two units
  share a light row (11) or a dominant hue (12): orange, blue-white with the copier green as accent, pink, tungsten.
- The trade's own goods are at least 45 % of what stands behind the glass (5); cartons, crates and trash never lead (6).
- Hall: one row of square columns in the hall's own tile (cream with an orange band), pitch 288, on the south third;
  the north lane in front of the shops stays clear for a runner. Tile kit of five (24): wall tile, its damaged twin, the
  orange band, a dark tile, the brown and orange floor. A suspended ceiling of panels, the lit ones emissive, half dead.
- South wall: the directory board with the four logos (the landmark of the entrance, rule 25), four advertising light
  boxes, a row of pay phones, the transit notices. West end: the Shelter 7 blast door, closed (zone 5 comes later).
- The floor polisher stands in its polished circle in the middle of the hall (static until script models land).
- Light: at most 70 lights in the hall and 5 a shop (9, 14); median radius 175 or more (10); 65 % of lights on a fixture
  model (13); every light baked. Budget of network records: the round-19 layer's count, not more.
- Gameplay: zone `arcade`, door D4, 10 to 12 spawners (shop back rooms walked out of, two floor drains in the hall), the
  two wall buys and the wheel position above. Double Takes waits for the perk to exist in a section.
- Named static fallbacks for what a layer cannot do yet (INVENTORY 10): the polisher does not turn, the copier light
  does not move, the jukebox and the photo booth are not used. Each is said in the report, none is hidden.

## 4. Work packages (27 Nov)

| Id | What | Where | Closes with |
|---|---|---|---|
| P1 | Studio: `B.material` (our own tiling material: colour, normal, gloss), far-room collision sections of at most 1,024, marker `area`, Pack-a-Punch offsets for any yaw | `C:\studio`, branch `claude/film-p1` | unit tests; a frame of a wall in our own material; a hull trace grid on a far floor |
| B1 | Base without Pack-a-Punch and without the relay quest; the trip module and the prompt override | SDK `station_zero2.py`, `cp_iwz2.gsc`, `modules/terminus.gsc` | unchanged regeneration equal to the base first; then the diff; headless plans |
| A1 | Arcade art: four logos, fascias, directory, light boxes, cards, notices, bunting; Terminus paper set | `C:\studio-data\sz\film\art`, prompts and manifest in `tools-source/iwzmap/station_zero/film/art` | every picture looked at; manifest with sizes in units |
| A2 | Arcade shell: architecture, fronts, columns, ceiling, floor, lights, gameplay | `tools-source/iwzmap/station_zero/film/arcade_shell.py` | `studio check`; QUALITY-BAR counts; frames lit and unlit |
| A3 | Arcade interiors, two workers after A2: the goods of each shop | `film/arcade_shops_*.py` | rule 5 per shop; frames |
| R1 | Stock reference frames (Shaolin Shuffle's shop row and station, the projection room, Spaceland) | Forge client plans | frames in `C:\studio-data\sz\film\stockref` |
| T1 | The Terminus section | `film/terminus.py` | after P1 and B1: the trip in the game, frames against `concept\terminus.png` |

## 5. State on 28 Nov 2026 (the pause of 27 Nov ended the same night; the table below it is history)

Merged on `claude/sz-film` (SDK) and on Studio `main`, each lot read by the lead with its run data:

| Lot | Proven in the game | Open |
|---|---|---|
| Base without Pack-a-Punch, trip module (B1, I1) | doors, power and perks, rounds pass; wall-buy prices from the document (1000, 1500; the base's own 1250 kept) | the default SDK checkout (`main`) has none of this: Studio builds with it stay in the dark vision after power-on, and Studio main's `bake='bounce'` rows have no matching baker there. Landing `claude/sz-film` on SDK main (local checks) removes Pack-a-Punch from the generated base for everyone |
| Studio: own materials, island rooms, far collision, marker area, `bake='bounce'` | materials on wall, floor and mesh; a player standing in an island room; unnamed engine lights cost no record | far-collision A/B did not reproduce the old fall; gate flaky once (TOOL-FAULTS) |
| Arcade: shell, goods of four shops, lighting (A2, A3a, A3b, L1) | reach 61/61, records 480, three reviewers name every shop's trade blind | Heel & Key's rifle not buyable from the hall, D4 purchase charged nothing on a client (I1, in work); no floor reflection; hall wide |
| Terminus (T1, I1) | the trip, the purchase in the island room (5,000), the prompt without "Pack-a-Punch", the machine at 0.46 of the paper | clock static, no beam dust, reels unverified, vision of a downed rider |
| One document (I1) | 9 of 10 plans on the final bake | the tenth is the rifle |
| Blind review 1 | ours 4.61, stock 7.55; "could ship" 0 of 42 against 41 of 42 ([REVIEW-1](REVIEW-1.md)) | control experiment C1 decides assets against pipeline before any rebuild |

**PAUSED again by the owner (28 Nov 2026):** (correction, owner 5 Dec 2026: "Station Zero hasn't been paused"; the agents stopped, it was not an owner pause; the package is ACTIVE) no worker of this package is running, no `studio live` session is recorded,
every branch is pushed. The wall-buy and door follow-up of I1 is merged (rifle bought from the hall for 1500, D4 for 1000,
both on a client). The control C1 was stopped by the owner before its final pairs: its branch `claude/sz-film-control`
(eea8873, not merged) holds the builder, the draft pairs (`C:\studio-data\sz\film\control\pairs_draft`: the lifted stock
subway shows black floors and wrong tile) and the draft note `C1-CONTROL.md` with what was measured: lifting loses the
blend materials (187 of them, 32.7 % of the lifted surface area, the platform floor among them), stock decals and the 87
captured probes; SSAO is not running on the client cells, for stock or for us; props of zones other than the template
throw no baked shadow because Studio gives the baker one dump root (`studio/bake.py:116-117`: 607 of 894 static models
unknown; with the kit roots a bench's foot ratio goes 0.994 -> 0.571); a finer texel changes almost nothing. Resume: the
last diagnostic (are the black surfaces lost by the final bake?), the final pairs to three reviewers, then the method
decision of [REVIEW-1](REVIEW-1.md). First fix in any case: the baker's dump roots (Studio, a few lines).

**Resumed 28 Nov 2026, late morning.** `claude/sz-film` is on SDK `main` (8790cb4, 25 local checks). A disk clean (not
this package's) deleted the machine's working data; it was rebuilt and proven by a full build of the one document (check
ok, 39 frames at noise level against the frames of the morning, 6 of 6 plans): the kit and the list of what is lost for
good are `ops/restore` and `docs/RESTORE-RUNTIME.md` in iw7-paris-server. R2 ([R2-PARITY](R2-PARITY.md), branch
`claude/sz-film-control`) runs the control again with a narrowed scope.

**The decision rule, written before the control's frames exist.** The control does not answer "assets or pipeline": the
reviewers' own words already establish the asset fault for our boxes (REVIEW-1, causes 1, 2, 4). What it gives:

1. A ranking of the pipeline gaps (black floors, probe room, draft against final bake, prop shadows, SSAO, blend
   layers, decals) by the metric distance to stock that closing each removes on the lifted room. Gaps are fixed in that
   order; the layer-stream compiler patch is started only if blend loss ranks in the first two.
2. The lifted room's best cell against stock in front of three blind reviewers (same form as review 1):
   - lifted room within 1.0 of stock overall: the pipeline is good enough; the next round of both sections is
     construction only (stock construction pieces and materials of one donor kit, REVIEW-1's method paragraph).
   - between 1.0 and 2.0 under: construction starts on the Arcade's hall in parallel with the first two ranked gaps.
   - more than 2.0 under: no section is rebuilt until the first ranked gap is closed and the control is run again; a
     rebuild through a pipeline that loses two points on stock's own room cannot reach the bar.
3. In every case the section's bar stays REVIEW-1's last paragraph (two of three "could ship", within one point of stock).

**Amended the same day by K1 ([K1-CONSTRUCTION](K1-CONSTRUCTION.md)):** a stock station hall is not built from models:
62 % of its pixels are world surfaces in blend materials, models 17 % (a shopfront: blend 34 %, models 41 %). Our own
authored hall can therefore only reach stock if our surfaces can carry blend layers too, whatever the control's ranking
says about the lifted room. Carrying blend layers (R2-PARITY section 2, patches 1 to 5: Studio, mapgen, kit import, the
compiler's vertex layer stream) is promoted from "only if it ranks in the first two" to a job started now, beginning
with the open question it hangs on: what IW7's layered techniques read (vertex colour, layer stream, or both) and what
the stock layer bytes are per vertex (cp_disco's transient zone in the store cache). The control still ranks the other
gaps. K1's parts list (cp_disco donor kit, hall 480 clear, about 244 props, authored column and girder meshes in stock
plain materials) is the construction plan for the Arcade's next round.

Answered by BL1 ([BLEND-LAYERS](https://github.com/maxis0191/iw7-creator-sdk/blob/claude/sz-blend/docs/station-zero/redesign/BLEND-LAYERS.md), branch
`claude/sz-blend`, from bytes and shader disassembly, no frame yet): the layered lit techniques read the vertex colour
(G, B, A = the weights of layers 1, 2, 3) and a per-surface layer stream (per-layer UVs, planar projection, rotation;
8 to 56 bytes a vertex by technique). So our own surfaces can carry stock layered materials with weights we paint (98 %
of cp_disco's layered triangles). Implementation in work: steps 1-5 SDK and compiler (`claude/sz-blend`,
x64-zt `claude/zt-layers`), steps 6-8 Studio (`claude/film-blend`); the lead builds the compiler and runs the one
in-game proof (a wall of 3 x 3 weights against an all-zero frame).

**Decided 28 Nov 2026, evening ([REVIEW-2](REVIEW-2.md)):** the control room (stock's room through our whole pipeline,
after three fixes found by the control: foreign world materials brought into the zone, blend layers carried, the world
database's mesh file) scores 7.13 to 7.29 against stock's 7.13 on the same poses, blind. By the rule above, the pipeline is
good enough: the next round of the Arcade and the Terminus is construction (K1). Our Arcade, in the same review, is 1.6 to
1.8 under stock. Pipeline work continues beside it: the grade and baked light distribution, decals / glass / fences.

Not done: real reflection probes, the copy by Gemini 4 Neon (every sign text is Gemini 4 Hydrogen's or a marked
placeholder), the seventeen other zones.

### History: PAUSED by the owner (27 Nov 2026, about 22:30) (correction, owner 5 Dec 2026: "Station Zero hasn't been paused"; the agents stopped, it was not an owner pause; the package is ACTIVE)

Every worker is stopped; no `studio live` session is recorded for any document of this package; every branch below is
pushed (0 unpushed, clean worktrees). One idle Forge cell on `cp_iwz` is the daemon's own. Nothing was reviewed by the
lead yet: every line below is a worker's claim until its change and its run are read.

| Lot | Branch (repository) | State at the pause | First thing on resume |
|---|---|---|---|
| P1 | `claude/film-p1` 2796954 (iw7-studio, worktree `studio-film-p1`) | `B.material`, far-room collision sections of 1,024, marker `area`: unit tests 818/0 (805 before). No game frame, no trace. Not done: Pack-a-Punch offsets (the code is SDK `blender/blend_core.py:1249-1250`; the patch is in the worker's report) and the SDK one-liner for marker `area`. Found, not fixed: an island room added by a layer gets no navigation on a Studio-emit base (`based._nav_polygons` seeds from the base's starts only): it blocks the Terminus | read the diff; `live start` + two shots on `C:\studio-data\sz\film\p1\doc`; the hull trace plan `p1\p1_far_floor.json`; the in-game A/B on `p1\doc_based` (`IWZ_MAX_SECTION=0` against the fix); then merge |
| B1 | `claude/sz-film-b1` (iw7-creator-sdk, worktree `sdk-film-b1`); note `B1-BASE.md` | generator without the alcove, shutter, sign, relays and relay quest; lit-first switch; `modules/terminus.gsc` with its unit test; prompt override with placeholder strings. Built once (`live start b1\doc`, 164 s); **no plan ran in the game** | `cd C:\studio-data\sz\film\b1\plans && python -B C:\forge\forge.py batch batch_b1.json` (rebuild with `live start b1\doc` if the usermap was swept); read the regeneration equality table and the diff in `B1-BASE.md` |
| A1 | `claude/sz-film-art` (worktree `sdk-film-art`): prompts, PIL scripts, `manifest.json` (65 entries) | 32 Arcade pictures and 17 Terminus pictures in `C:\studio-data\sz\film\art`; the worker was stopped before its final report; no contact sheet seen by the lead | look at every picture (logos first), reject what is not one hand per brand; the manifest says what was left out |
| A2 | `claude/sz-film-shell` 6183c42 (worktree `sdk-film-shell`); note `A2-ARCADE-SHELL.md` | the whole shell is written (architecture, four fronts, 34 baked lights, 23 picture slots on A1's real files); **never run in the game, no frame**; `studio check` still answers `ok: false` (cause not read), reach 61/61, records 494 of 501 | `python -m studio check C:\studio-data\sz\film\arcade\shell\doc`, read why it is not ok, widen the two `WALKABLE_OFF_NAV` passages, then the first live frames against `concept\arcade.png` |

Copy: Gemini 4 Neon is refused for this account through the Aside CLI (`antigravity/gemini-4-neon`: "not available");
the Arcade's sign copy (`C:\studio-data\sz\film\copy\arcade_copy.json`) is Gemini 4 Hydrogen's, canon-checked, to be
rewritten by Neon when a route exists. Not started: A3 (interiors), R1 (stock reference frames), T1 (the Terminus
section), the blind review.

Then, in the bible's order and one slice at a time: Fare Hall (the board), Escalator Hall, Platform A and the six-car
train, Converter Hall (rectifiers), Lodestar Exchange, Signal Cabin, the Cordon, and the rest of `02-WORLD.md`.

**PAUSED by the owner (28 Nov 2026, night).** (correction, owner 5 Dec 2026: "Station Zero hasn't been paused"; the agents stopped, it was not an owner pause; the package is ACTIVE) State at the pause, every branch pushed:
- On main: SDK (blend layers, decals baker, world-db mesh resolver, `--argfile`), Studio (foreign world materials, blend
  layers, decals, emit memo keyed on the environment, mesh resolver), serve compiler `claude/zt-serve` 845c90e (world.bin v2
  layer stream, draw classes). Control room at stock blind ([REVIEW-2](REVIEW-2.md)).
- Arcade construction round AC1 on `claude/sz-film` 5d3dec8: [REVIEW-3](REVIEW-3.md) 6.26 vs stock 7.55 (lighting, interiors).
- Stopped mid-work, not reviewed: L2 light design (`claude/sz-l2` WIP head, frames `station\light2\on` exist for its first
  version), AC2 shop interiors (`claude/sz-ac2` adebf6f, its final bake was stopped: rebuild before any frame).
- Not merged on purpose: Studio `claude/argfile` 6d67e80 (gate 891/0): merge only when every SDK branch in use contains SDK
  main e227c56 (`--argfile`), else Studio builds fail.
- Resume: rebuild AC2 and L2, merge both onto `claude/sz-film` (they touch different files), one build, blind review 4 with
  the review-3 brief; then merge Studio `claude/argfile`.

**Resumed 28 Nov 2026, evening.** AC2 and L2 are merged on `claude/sz-r4` (one document). L2's v2 build did not move the
ceiling-to-floor ratio of the frames (1.51 against stock 0.36 to 0.55): worker R4 first measures what lights the top of the
frames, then fixes that cause, one final bake, frames and metrics; the lead then runs blind review 4 and merges onto `claude/sz-film`.

**State 29 Nov 2026, night.** The Fare Hall (F1-FARE-HALL.md) is merged on `claude/sz-film` (6b32e81) in its F6 state: stock tables and checker floor, filled booths, per-zone vision module (`modules/visions.gsc`, `zone_visions.py`), the real D3 shutter, acceptance batch 10/10. Blind reviews 12 to 15 (`film/blind_review.py`, 3 reviewers, anchors byte-identical across rounds): Fare Hall 6.4 to 6.6 against stock 7.3 to 7.9; Arcade 7.3 to 7.4. Rounds F7 to F9 (focal light, darker ceiling, litter drifts, gala banner) each scored below F6 and were reverted; lesson: a frame-metric target (ceil_over_floor, floor_ps) must be shown to move the blind score before it steers a round. The zombie bodies in every frame since this morning were the test tool killing stock zombies under zombies-off (fixed in iw7-paris-server a156401f). Next levers named by every panel and not reachable by dressing: real floor decals (Studio cannot emit them: platform task proposed) and the booths' flat panel geometry. Then the next sections of 02-WORLD (Escalator Hall, Platform A and the train, Converter Hall, Exchange, Signal Cabin, Cordon).

**State 30 Nov 2026, early morning.** The Escalator Hall (E1-ESCALATOR-HALL.md) is merged at round E7: three lanes (two escalators, one stair), Fare Hall wall treatment, lightbox rows, booth glimpse with its red lamp, LMG chalk wall buy at 2000, balustrade collision, 8 spawns. Blind reviews 16 to 18: 4.55 -> 5.22 -> 5.90 (Fare Hall 6.58, stock 7.70 in review 18). Acceptance 10/10 on the E7 usermap. Known and open: (1) one or two zombies in ten stall at a lane edge, 15 units from a balustrade collision face: the engine cannot reach nav corners that Studio calls reachable; the fix is a Studio AI-only clip or corner rule (task proposed), no player-blocking invisible wall was shipped; (2) the stair treads read black (the bake's `albedo_for` guesses albedo from material names: ledgered), faint banding left in two frames after tube shadows were turned off. Tool faults found on the way are in the ledger and in `C:\studio-data\sz\TOOL-FAULTS.md`.

**State 30 Nov 2026, afternoon: the Capsule Post (fast travel, `03-TRANSPORT.md` sections 10 to 12).** The owner chose the Capsule Post as the map's means of travel. Merged on `claude/sz-film` (819d29b), proven on the film usermap `C:\studio-data\sz\film\post\int2` (real time): t1_routes 224/224 (24 rides, 5/9/13 s), t1_rules 39/39, film acceptance 13/13, real-input plan 6/6 (tap Use turns the dial, hold sends). What exists: the rider flies inside a moving capsule along a 117-piece cast-iron tube network hung under the ceilings of the rooms it crosses (window pieces where it crosses a room's air, a lit capsule seen passing overhead); four authored hatches (13 authored models, `station_zero/post/build_models.py` in one command: gauge, lamp, porthole door, address dial with each hatch's own three addresses, resting capsule behind the glass) on real walls of the Fare Hall, platform B, the generator room and the control room; the Bellows lever; every moving part drawn (parked entities, 24 records of the map's headroom). Not done: the copy (address names and hint lines are PLACEHOLDER: Gemini Neon needs the Antigravity app running, ledger `neon-no-antigravity-2026-11-30`); no blind review of the hatch against stock interactables yet; brass without real reflection probes reads dull in places; the HALL resting capsule hard to see in its front frame; the base is an overlay of the emitted film base (the base cannot be regenerated whole: lost train inputs, `RESTORE-RUNTIME.md`). Tool fixes on the way, merged: Studio rebuilds when a base changes (Studio e980656), chained short wait loops refused (server c18b86eb), szq hatch zombies survive the zombies-off sweep (206b5e34), szq ride window 16 s (ad76ba10).

**State 1 Dec 2026, night: Platform A and the 23:47 (P1-PLATFORM-A.md).** Merged on `claude/sz-film` (3fd9d02) at round R4: the whole platform room rebuilt on the Arcade's method (render-only stock layered faces over the base's collision): six stock-profile columns in two tile schemes, a girder line and jack-arch vault, a grey stained concrete deck with wet patches and real decals, dirty white tile walls with the blue band; 36 stock hanging tubes (15 live, three hero pools and the warm gala tubes cast shadows), the platform's own grade (zone_visions `plat`, proven in game); the gala that stopped on the deck (red carpet from the arch to car 1, queue poles, chairs, buffets, work lights aimed at the cab, the band's gear, story clusters of dropped coats, a pram, a mop bucket), the newspaper kiosk, the stopped hanging clock over the brass zero stud, well_w dressed as the stair to the track; the 23:47 silver (`iwz_t7e_subway_car_silver`, the T7 car's own images re-coloured, dump root `train\port\silver_v1`), car 4 added, lit from inside, cab lamps on, the bottle on car 1's coupler; 14 spawners in platform_a. Forge 22/22 on the R4 usermap (acceptance 13, `p1_train`, one plan per new spawner, `p1_vision`), stock rounds 27/27 reach the player (on the R3 usermap). Proven again on the merged head d756548 (car 4's door bay shut with a visible door in front of its solid): SDK checks 25/25, base regenerated with `film/plans/plat/base.sh`, round R5 final: check ok, reach 80/0, Forge 22/22. **Base dependency:** `station_doc` here needs a base passed through `film/plat_base.py` (as `film/plans/plat/r_final.sh` builds it); `post\int2\rebuild.sh` does not do this and would put the old platform lamps under the new ones and blue cars beside a silver car 4. Blind review 22: platform 6.07 against the Fare Hall's 6.62 in the same panel (reviews 20 to 22: -1.10, -1.03, -0.55): **the bar is not met**; dressing and light levels are spent (R2, R3, R4 within panel noise); the next lever is the deck's construction (joints, kerb stones, a tiled or slab floor as geometry with blend layers and dense debris), and cast shadows from props. Open: cars 2 to 4 not walkable, cars 5-6 and the cess absent (no zone or track east of x 2400), the perk swap and quest items, mural 1; a runtime light inside a car darkens its outer side (ledger), plan-spawned zombies dying mid-chase in multi-group plans (killer not identified, ledger). Tool fixes on the way, merged on Studio main: 34d152b (`studio check` was blind on the Capsule Post's own kit model since CP4: no reach or game routes), 4cd750a (WinError 206 on a 201-model document), eb8710f (our own kit dump roots in the live build key). Note for the next section: the platform's base (`station\plat\base`) is the CP4 overlay of `post\int2`; regenerate it with `film/plans/plat/base.sh` on this branch to carry the Capsule Post's copy (5ca7c4a).
**State 1 Dec 2026, day: Platform A package B (P1-PLATFORM-A.md section 10).** Merged on `claude/sz-film` from `claude/sz-platform-b`: all six cars of the 23:47 walkable end to end through open gangways (open-end car variants by degenerate triangles, `train_open.py` / `xsurface_drop.py`, dump root silver_v2; aisle cells laid in the derived base; own clip sets for cars 4-6), the east tunnel mouth x 2400..3500 with the cess, the landing and the roller door (`plat_tunnel.py`, zone tunnel_e; well_e closed), the zone 8/9 contents (Racin' Stripes on Platform A, Bon Voyages in the generator room until the Parlour exists, Tuff 'Nuff by car 3, SMG 1250, Third Rail west of car 1, quest clock 2 marker, the zero stud module, mural 1, the Party Car), a built deck (slabs, joints, coping, vault) and a density pass (platform 2.23 props per 10k, tunnel 3.52). Proven in the game on round R10 (the merged head 47212ae): check ok, reach 90/0, Forge 29/29 in one batch without cache, stock rounds west 27/27 and east 27 of 32 reached (0 unexplained deaths). **The blind bar is still not met**: review 24 (matched cameras) R9 5.74 against the same cameras of R4 5.86 and the Fare Hall 6.68; six rounds of different levers sit at 5.7-6.1 (the room or the panel's sensitivity: not separated; first step of a follow-up: an early round against R9 in one panel); the lighting drop under the `plat` grade is confounded with the inside lights being off in R9. Open: the cars' outer side renders black (the unrecoloured blue car of P0 was already dark; the lighting origin changed nothing and is off on the merged head; inside lights on: interiors lit; ledger corrected). Not run: a player walking the gangways. The base dependency is now enforced: `station_doc` refuses a base that `plat_base.py` did not derive. Tools fixed: Studio 3cc5733 (nav seeds per replace region), e424976 (CELLS_OUTSIDE_ZONE in check), 3793b37 + x64-zt 596a770 (per-instance lighting origin), the round script (compile first, no stale usermap, Forge without cache).

**State 1 Dec 2026, evening: T0, one station base from every section's declared edits (FINISH.md 3, "Base edits").** `film/base_compose.py` composes the root emitted base and `film/edits/<section>.json` in the order of `edits/ORDER` (fare, esc, post, plat); the result is byte-equal to the old four-script chain for every file (layout.json, ents.txt, smodels.txt, cp_iwz.gsc, build.json, navgraph.bin, plan.json, modules/...). Verbs: remove_box, set, rezone, move, add_ents, gsc_insert/gsc_replace, add_module, set_lighting_room, post_overlay, swap_train, remove_room (render/collision/nav cut by a Studio replace layer from `cuts.json`); a row two sections edit is a Conflict. `film/station_build.sh <data>` is the whole chain (compose, doc, check, compile, bake, usermap with staleness check). Next sections add a file and a line in ORDER; the four old scripts stay as the proof reference.
