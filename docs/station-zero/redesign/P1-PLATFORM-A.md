# P1: Platform A (bible zones 8 and 9) and the 23:47, plan (lead, 30 Nov 2026)

Branch `claude/sz-platform` (SDK, from `claude/sz-film` 457d0b6 + SDK main e0e297f/95d01a9). Modules `film/plat_west.py` (shell, columns, light,
gameplay), `film/plat_dress.py` (dressing), `film/plat_train.py` (the train), called by `station_doc.build` after `esc_hall.build`. Data
`C:\studio-data\sz\film\station\plat` (its own `env.sh`, base, doc, usermap, plans: the Fare/Escalator folder `fare` and the Capsule Post
folder `post\int2` stay untouched). **[m]** measured, **[b]** built, not proven, **[a]** decision.

## 1. What the base has [m] (`plat\P0-INVENTORY.md`, `plat\p0_topdown.png`)

One room x -2400..2400 (zone `platform_a`): deck z -320 from the edge y 1566 to the north wall y 2400; a walkable pit z -384 over
y 1200..1600 (1,310 nav cells) with the track (centre y 1488); a flat painted ceiling at z 0 with 18 transverse I-beam ribs (x -2296 + 256k);
8 identical charcoal columns 48 x 48 on y 2000 (x -1792, -1280, -768, -256 in the west half); stair wells into the pit `well_w`
(x -2112..-1904, y 1600..1760) and `well_e`; 46 light rows, most of them dead; the west tunnel mouth (debris door `pf7_auto238`, 1000)
and the east corridor door. Gameplay rows: perk `voyage` (-1900, 2382), rifle wall buy (-1250, 2384), the Third Rail fuse box on the
column at (-768, 1975), 8 spawners, magic wheel (600, 2380), Tuff 'Nuff (1100, 2370). The train: three blue `iwz_t7e_subway_car_a`
static models (x 197.5..1800.5), car 1 walkable through one door bay (aisle 32 wide), cab marker at (265.5, 1488).
The deck, ceiling and long walls are each ONE quad over the whole length: a replace cut at x 0 tears them (P0 section 6).

## 2. Decisions [a]

1. **The whole room gets one construction.** Zones 8 and 9 share the deck, walls and ceiling; a seam at x 0 would show in every long
   view and in every frame of the train. West (x < 0) carries the spec's places and the dense dressing; the east deck carries the train
   side (cordons, luggage, Tuff 'Nuff, the wheel).
2. **The Arcade's method, which scored 7.3 to 7.4:** the base's walls, floor and ceiling keep their collision; our faces are render-only
   overlays 0.5 proud in stock layered materials (`hall_body.py`: `WALL_FIELD`, the foot grime paint, the course profiles), the stock column
   of K1 2.4 (`shellparts.column_parts`) and stock girders (`shellparts.ibeam`). Stock models first; an authored mesh only where stock has
   none (columns, girders, vault, kiosk body).
3. **Columns: the eight identical become six in two tile schemes** at y 2000: x -1920 (A), -1280 (B), -768 (A, carries the fuse box:
   the trap row stays where it is), 256 (B), 1024 (A), 1792 (B). Scheme A = the stock cp_disco column (white, blue band
   `dt_tile_ceramic_blue_01` at +80..+91, black collar). Scheme B = the line's 1984 tile (charcoal `fac_tile_black_01` to +78, the orange
   band of the Fare and Escalator Halls at +84..+100, white above). A longitudinal girder line on the columns (underside +240, top
   +296, under the ribs), rust at its underside.
4. **The strip is broken** by the newspaper kiosk on the column line (x -1660..-1540, y 1960..2040), the well_w landing with its rail and
   gate, and the hanging double-faced clock over the brass **zero stud** at (-500, 1900): the clock is the first thing the arch shows.
5. **Floor:** a stock layered floor over the deck (the cp_disco station platform's own blend if it is drawable, else hall_body's FLOOR)
   with painted wear (paths from the arch to the edge, column feet, bench feet), a concrete lip and a painted yellow edge line,
   and 40 to 60 real floor decals (Studio main RD1: `w/sov_scuff_marks_01`, `w/asphalt_flooring_stain_01`, `w/dirt_water_stain_01`,
   feathered `wc/` twins drawn by Studio). Litter clustered at column feet, bench feet, the kiosk, the arch threshold and the edge.
6. **Walls:** north wall and both ends: `WALL_FIELD` face with foot grime, skirting, the blue band course at the columns' band height,
   cap rail; mosaic name tablets (the existing `sign_station_zero` art in a tile frame) every 768; the enamel network map
   (`sign_network_map`) framed; advertising cases (`zmb_poster_now_playing_07` bodies with the existing gala art). The far wall across
   the pit (y 1200): the same face above the pit's concrete, the station name, and **mural 1** on the pit wall (art: placeholder
   marked until made).
7. **Ceiling:** shallow jack arches between the existing ribs (rise 20, render-only plaster with stock water-stain paint), the ribs clad in
   the rusted girder blend; dead and missing lamp housings as stock models.
8. **Light, the rule of every section:** every light has a visible stock fixture; key lights are runtime with baked bounce and
   `shadows=False` (no shadow-mapped spot under a thin slab: E7); fill is baked. Two rows of stock hanging tubes
   (`me_lightfluohang_on` / `_onebulb` / `_damaged` / `me_lightfluohang`) on y 1852 and 2148 between the ribs, about one in three live
   (stock: 14 tubes, 1 on; ours must also serve play after power), caged wall lamps on the north wall, the clock's own lamp. The train
   is lit from inside and is the brightest object of the room. The base's platform light rows leave through a derived base
   (`plat_base.py`, as `fare_base.py`): all of zone platform_a except the train's interior rows, the tunnel signal and the trash fire;
   the `mp_dart_lightfluo` power fixtures of the zone leave `ents.txt` too. At least three baked lights stay in the zone (audio layout).
9. **Spawners: 14 in platform_a** (spec): the base's 8 + 2 ballast (pit floor, x -1700 and -1100, y 1300), 1 in the west tunnel's dark
   (pit, x -2360, y 1488), 2 wall vents on the north wall (x -2240, -1000, behind vent grilles), 1 on the kiosk roof (ceiling kind).
10. **[superseded 1 Dec: section 10 built the perk swap, clock 2, mural 1, cars 5-6 and the cess]** Not in this package, reported open: the perk swap (the base places Bon Voyages at -1900 where the bible puts Racin' Stripes), quest
    clock 2's mechanics, the Live Rail part and fuse box 1's swap, cars 5 and 6 and the cess (the track channel ends at x 2840 and the
    throat at 3000: the tunnel mouth of 1,100 units is zone 9's next package), and walkable interiors beyond what section 4 proves.

## 3. The train [m] T0 (`C:\studio-data\sz\film\station\plat_t0\T0-TRAIN.md`), [a] lead

- [m] The car `iwz_t7e_subway_car_a` (dump root `train\port\banzai_v5`): 533 x 128 x 184, 50,970 triangles at lod 0 (lod 1 31,226: no cheap
  far lod), 44 materials, one opaque techset family, colour in the images: the big shell is dark grey, three panel materials blue, one teal,
  seats blue. Interior present (lining, seats, floor, emissive lamp strip), one open door bay of 88 on the platform side, the track side closed.
  Collision is baked per car (about 2,740 wall segments each); the source box file is lost. Only car 1 has nav (aisle 32 wide, one door
  region, sill plate on the 14-unit gap); cars 2 and 3 are solid blockers. Cars 4 to 6 do not exist; nothing exists east of x 2400.
- [m] cp_disco's car is 180 wide: at the track centre it spans y 1398..1578 and crosses the platform edge (1566); scaled to fit, its doors
  are 70 high. Rejected.
- [a] **Silver = the T7 car with its own images re-coloured** (`look_variant.py`'s recolour path, dry run proven by T0; a stock stainless
  material would put a tiling image on the car's atlas UVs): `iwz_t7e_subway_car_silver` in a new dump root `train\port\silver_v1`,
  6 body materials to brushed steel, seats to dark vinyl. The three cars keep their positions (x 197.5..1800.5; the spec's 264 is 66
  further east, a move of baked collision whose source is lost: not worth it). **Car 4** is added at x 2067.5 (1800.5..2334.5) with
  car 2's blocker collision shifted: four cars stand at the platform as the spec says. Each car lit from inside (warm omnis, its own
  lamp strip as the fixture): the train is the room's brightest object. The champagne bottle on car 1's west coupler; "RUN 047" and
  "23:47" stay on car 1's west face.
- **[superseded 1 Dec: section 10 made all six cars walkable]** Not done in this package (engine work, measured): walkable interiors of cars 2 to 4 (each needs nav cells, a door region and a sill
  plate the base builds for the hero car only, `station_zero2.py` about 1957..1975, and its clip re-derived from `plan.json` col_walls),
  and cars 5 and 6 (the tunnel mouth zone, track and nav east of x 2400 do not exist; 32 units from the tunnel wall they could only be
  spawn cars). They belong to zone 9's gameplay package.

## 5. Cameras (10 + the Escalator Hall's foot)

`plat_arch` (from the Escalator foot through the arch), `plat_west_long`, `plat_east_long`, `plat_cab`, `plat_edge`, `plat_pit`,
`plat_wall_n`, `plat_perk`, `plat_tunnel_w`, `plat_across`; re-shot each round: `esc_foot_up`, `esc_foot_lmg`, `esc_top` (they see the
platform). Kiosk and clock cameras are added with the dressing.

## 6. Gates (each round)

`studio check` ok (the 6 `iwz_post_tube_window_256` unknown-model errors are the Capsule Post's, pre-existing), no `ZOMBIE_STOPS`, no new
`WALKABLE_OFF_NAV`, reach not below the baseline, no new `DECAL_*` warning; camera clearance 10 of 10; the acceptance batch of 13
(`plat\plans\batch_acc.json`) plus the section's plans: `p1_pit` (zombies from the ballast and tunnel spawners climb out by the wells
to a player at the zero stud; zombies from the deck spawners reach a player in the pit), `p1_deck` (vents and kiosk roof to a player at
the arch foot), `p1_train` (the train's walkable parts, section 4). Fresh runs only; a cached verdict is not evidence.
Blind review: 3 reviewers, `film/blind_review.py`, the platform's frames with byte-identical anchors (Fare Hall F6 and stock from review 18,
plus the cp_disco subway frames as a second stock origin). Bar: at or above the Fare Hall (about 6.6).

## 7. Round R1 (30 Nov 2026, evening) [m]

Built: P1 shell and light (six columns in two schemes, girder line, jack arches, layered floor with wear, wall faces and courses, 36 stock
hanging tubes of which 20 live as runtime spots 1.1 / 21..47 without shadow maps, 6 baked caged pit lamps), P2 dressing (kiosk, hanging
stopped clock over the brass zero stud, 6 more benches, framed network map, 4 ad cases, litter drifts, 61 real decals, a visible brick seal
of the pit pocket behind car 4, 6 spawners: 14 in platform_a), T1 the silver 23:47 (`iwz_t7e_subway_car_silver`, own images re-coloured,
dump root `train\port\silver_v1`), car 4 with its solid and cordon, warm inside light, the bottle on car 1's coupler.
Tools fixed on the way (Studio main): 34d152b `studio check` stopped at validation on the Capsule Post's own kit model since CP4 (no
reach, no game routes for every Station Zero build); 4cd750a the live build died on WinError 206 (the key's argument list over the
Windows command line) for a 201-model document.
Final run (20 min): `studio check` ok, reach 80 / 0, no ZOMBIE_STOPS; acceptance 13 / 13 plus `p1_train` (car 1 still walkable after the
silver swap); `p1_pit` and `p1_deck` FAIL: west-deck zombies die mid-chase and one fell through the floor at (-1600, 2090) (investigator D1).
Blind review 19 (3 reviewers, 34 frames, anchors byte-identical from review 18 plus six cp_disco subway frames): platform **5.37**
(place 5.9, readability 6.55, density 4.40, lighting 4.69, materials 5.29; shipped 0 of 42), Fare Hall F6 6.72, stock 7.53, cp_disco 7.58.
Named by all three: a huge empty floor, flat brown blurry floor, muddy low-contrast light, paper that reads as copied decals, the kiosk
a bare box with floating shelves, the train's end a flat white slab, a muddy car interior, `plat_clock` half empty ceiling.
Round R2: the gala that stopped on the deck (carpet to car 1, stanchions, chairs, a podium, a buffet table, luggage: mid-size pieces), a grey
floor and the platform's own grade, contrast, the train's steel toned down.

## 8. Round R2 (30 Nov 2026, night) [m]

Built: the gala that stopped on the deck (red carpet from the arch to car 1's door bay, 22 stock queue poles with ropes, chairs, two buffet
tables, coat racks, crates, the luggage cart, two stock work-light towers aimed at the cab), drifts instead of sprinkled paper, an aged
kiosk; a grey stained concrete floor (`*622n_89_91_282n`, wear on the stain layers only: R2's first floor painted the yellow layer),
the platform's own grade (`zone_visions` row `plat`), stronger pools (20 live tube spots 1.1 / 21..47, pool share 15 %), dirtier walls;
the train's steel toned down, maroon seats, the end door in steel.
Measured: the runtime omnis inside a car turn the car's outer side black (isolation round, one variable per car: side luminance 0.093
without them against 0.074 with; gloss and grime overlays made no difference): shipped without runtime inside light; why the engine does
this is not known (open). Kiosk ceiling spawner: a ceiling-kind spawn drops the body about 128 below its origin; with the origin on the
floor the zombie fell out of the map (D1); shipped as a floor grate. Studio: eb8710f puts our own kit dump roots in the live build key.
Final run: check ok, reach 80 / 0, no ZOMBIE_STOPS; Forge 21 / 21 on the R2 usermap: acceptance 13, `p1_train`, and one plan per new
spawner (`p1_ballast_w`, `p1_ballast_e` (player on the deck above well_w: plan-spawned zombies that had not reached the stud,
about 60 s of walking from the heaps, died at 47 s; the killer is not identified, see section 9), `p1_tunnel`, `p1_vent_w`, `p1_vent_e`, `p1_kiosk`, `p1_deck_pit`).
Blind review 20 (40 frames, R1 anchors): platform R2 **6.22** (place 6.98, readability 7.29, density 5.33, lighting 5.62, materials 5.87;
shipped 1 of 45), R1 anchor 5.79, Fare Hall F6 7.32, stock 7.58, cp_disco 7.57. Named: large empty dark floors (edge, across, arch,
clock, tunnel), a repeating floor texture with no light variation, the kiosk too clean, the train end flat.

## 9. Rounds R3 and R4, the state merged (1 Dec 2026, night) [m]

R3: story clusters on the empty floors (the band's gear at the arch, a pram, a mop bucket and wet-floor sign, coats and bags, an overturned
queue line), well_w dressed as a stair to the track (hazard edge, posts, a work lamp), contact shadows under benches, the kiosk varied and
grimed; the floor's puddle and water layers in patches, warm 3800 K tubes over the gala, three hero pools (clock and stud, arch threshold,
car 1's door), vault uplight; the train's cab lamps lit (white headlamp, amber marker), the end door glass a soft glow. Blind review 21
(harsh panel): R3 **5.55**, R2 anchor 5.51, Fare Hall 6.58, stock 7.93: no gain from dressing and intensities.
Checked before the next round: the platform grade is in the game (Forge `p1_vision`: `cp_zmb_ghost_path` on Platform A, `cp_zmb_alien` in the
Fare Hall, switching both ways).
R4, two variables on different cameras: shadow maps on the three hero tubes and the warm gala tubes (no bands seen in `p1e` or the final
frames), and the train lit from inside again (8 runtime omnis, `RUNTIME_INSIDE`). Final run: check ok, reach 80 / 0, no ZOMBIE_STOPS;
Forge **22 / 22** on the R4 usermap (acceptance 13, `p1_train`, the seven spawner plans, `p1_vision`). Stock rounds (D2, `d2_rounds`:
waves on, player at the zero stud, 3 rounds): 27 of 27 zombies reached the player, 5 of them from the new spawners, none vanished.
Blind review 22 (45 frames): R4 **6.07** (place 6.53, readability 6.89, density 5.31, lighting 5.49, materials 6.11), R2 anchors 6.20,
R3 anchors 5.79, Fare Hall F6 6.62, stock 7.43, cp_disco 7.41. The lit train moved `train_in` from about 5.5 to 6.5.

**Score against the bar: NOT met.** In the same panel the platform stays under the Fare Hall: R2 -1.10 (review 20), R3 -1.03 (21),
R4 -0.55 (22, R2 anchors -0.42). Panels vary by up to 0.7 for the same frames, so R2, R3 and R4 are within noise of each other: light
levels and dressing are spent. What every panel names that is still there: the deck reads as a flat dark plane (the floor's material at
eye level: one layered concrete, no tile or joint pattern, no specular break-up), the ceiling plain and dark, the train's end flat. The next
lever is the floor's construction, not its lighting: stock platforms are a tiled or slab floor with joints and kerb stones as geometry,
blend layers and dense decal debris (K1: 64 % blend, 32 % loose trash in the floor band); and cast shadows from props (no SSAO on our cells).

Open (measured, not fixed): the runtime omni inside a car darkens the car's outer side (ledger `engine-runtime-light-blackens-static-model-
faces`); script-spawned plan zombies on the west deck died mid-chase in multi-group plans, killer not identified (ledger
`gamelab-plan-spawned-zombies-die-mid-chase`; stock rounds deliver); cars 2 to 4 not walkable, cars 5 and 6 and the cess absent (section 3);
the perk swap and the platform's quest and Live Rail items (section 2.10); mural 1 not made; the blue-grey cast of the pit floor under the lip
at grazing views (reduced, not gone).
The section's plans and round scripts are versioned in `film/plans/plat/` (the data folder `C:\studio-data\sz\film\station\plat`
holds the runs, frames and the not-versioned `env.sh`).

## 10. Package B (1 Dec 2026, day): the 23:47 walkable, the east tunnel, the contents, the deck and density [m]

Branch `claude/sz-platform-b` (workers on `claude/sz-platform-b-*`, merged), final round R9 (`film/plans/plat/r_final.sh r9`), data `C:\studio-data\sz\film\station\plat`.

**Built and proven in the game (R9 usermap, Forge without cache):**
- **All six cars walkable end to end.** Open-end models (`film/train_open.py` + `xsurface_drop.py`: end door leaves and the whole vestibule passage removed by degenerate triangles, dump root `train\port\silver_v2`); base cars 1-3: gangway collision cut, aisle and door cells laid in the derived base (`plat_train.base_nav`, as the generator did for car 1: navgen leaves no cell in the 32-wide aisle); cars 4-6 with their own clip sets (670 boxes from car 2's `col_walls`, `plat_car_boxes.json`), visible sills, a spawner per car. Proof: `p1_cars_walk`, `p1_car_doors`, stock rounds east (car spawners 2, 3, 4, 5 deliver); tunnel zombies walked car 6 to car 3 through the gangways.
- **The east tunnel mouth (`plat_tunnel.py`, zone `tunnel_e`, x 2400..3500).** Lining, track to the roller door, the cess (steps 32-wide treads, slab top -320), the landing over the bed east of car 6, a brick pier closing the strip north of cars 5-6, signal, bulkhead lamps, three spawners. `well_e` closed (car 4 made it a dead pocket) and the lip in front of car 4's door filled so its door joins the deck. Proof: `p1_tunnel_e`, `p1_cess_loop` (player by car 4's door), stock rounds east.
- **Contents (`plat_items.py`, `plat_base.py`).** Racin' Stripes on Platform A West, Bon Voyages to the generator room until the Parlour exists, Tuff 'Nuff by car 3 (`p1_items`, `sz8_power_perks`); SMG wall buy 1250 with its chalk; the Third Rail volume ends at x 197.5 (`p1_trap`: 750 charged, west pit killed, the pit south of the cars spared); quest clock 2 marker; the zero stud module (`modules/zero_stud.gsc`, `p1_zstud`: one knife, 15 clocks tick); mural 1 (image tool, no text); the Party Car (mirror ball, streamers, speakers, 40 pairs of shoes); an east ceiling spawner (delivered in stock rounds).
- **Deck and vault (`plat_west.py`, `plat_dress.py`).** Pale concrete slabs with 3-wide joints and 12 % grime, stone coping, drain channel, contact shadows, 16-facet vault with conduits, a baked tube row over the edge (y 1660).
- **Density (`plat_density.py`).** Platform 0.96 -> 2.23 props per 10k, tunnel 1.93 -> 3.52 (about 1,440 props against the bible's 1,320 for zones 8 + 9: over by 9 %, kept for the review, to trim if the budget is held).
- Final proof on the merged head (round R10, `claude/sz-film` 47212ae): `studio check` ok, reach 90 / 0; Forge 29 / 29 in one batch without cache (acceptance 13, the section's 16); stock rounds west 27 spawned / 27 reached, east 32 spawned / 27 reached, 1 alive at the end, 0 unexplained deaths. Not run: a player walking the gangways (zombies walked car 6 to car 3; the plans have no walk step); the light count against the bible's 44 + 48 was not measured.

**Score: NOT met.** Blind review 24 (matched cameras, 3 reviewers): R9 under the platform's grade 5.74 (density 5.40, lighting 4.80), the same ten cameras of R4 5.86, Fare Hall 6.68, stock 7.52. Six rounds with different levers (dressing, light levels, deck construction, density x 2.3, grade) all sit at 5.7-6.1 on the same cameras, and 6 of 13 matched cameras scored identically across visibly different frames: either the room itself (long, low, uniform) or the panel's sensitivity limits the score; not separated. First step of any follow-up: an early round (`p1_frames`) against R9 on the same cameras in one panel. The lighting axis fell 0.57 with the `plat` grade (exposure -1.45) and the train's inside lights off in R9: the two are confounded (`r9_frames/on` and `doc_plat/on` are one shoot: compare them with `light_measure`). Next levers, not done: the grade's exposure; the room's architecture (the long low uniform box: mid-platform structures, a ceiling that changes height, strong pools with real darkness between them, as stock stations).

**Open, measured:** the cars' outer side renders black (R10, inside lights on: pure black; R9, off: dark grey; the unrecoloured blue car of P0 was already dark): not the recolour, not only the inside lights; the lighting origin (smodels `light=`, x64-zt 596a770, Studio `B.prop(light_origin=...)`) changed nothing in R9 and is OFF on the merged head (`plat_train.LIGHT_ORIGIN`: the pinned compiler refuses the flag). The lining and the shell take the same grid sample yet one reads grey and one black, which points away from the light grid: next look at the shell's material (metal against the neutral reflection probe) (ledger `engine-runtime-light-blackens-static-model-faces`, corrected). On the merged head the inside lights are ON (`RUNTIME_INSIDE`): interiors lit (`train_in`, the Party Car), sides black. Plan-spawned zombies still die 47-55 s after their spawn (plans keep the player close). The east half's foreground floor is still bare in `plat_east_long`.

**Tools fixed on the way (merged):** Studio 3cc5733 (nav seeds per replace region: the tunnel floors were dropped), Studio e424976 (`CELLS_OUTSIDE_ZONE` in check: the compile's volume check refused R6 after a 22-minute bake), the round script (compile first, stop on a failed start or a stale usermap, Forge without cache: R6 had tested the R5 map), `station_doc --look-section` (frames under a section's own grade, as the Fare Hall's), Studio 3793b37 + x64-zt 596a770 (per-instance lighting origin).
