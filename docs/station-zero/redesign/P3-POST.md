# P3: the Capsule Post at the bible's four hatches (2 Dec 2026)

Branch `claude/sz-post2` (from `claude/sz-film` 1840953, merged with `origin/claude/sz-integ` 9716dbd for the Sump gate fix). Data `C:\studio-data\sz\film\station\post2`. Code: `sz_post_tubes.py` (HATCHES, TUBES, AIR), `sz_post_place.py`, `modules/post.gsc`, `sz_q1t1.py`, `station_zero/film/north_cordon.py` (`hoist_tent`), `post_cams.py`, `west_parlour.py`, `barn_density.py`. **[m]** measured in game, **[b]** built, not measured.

## 1. Positions (marker = wall face point at floor level, yaw = the way the hatch looks; the plate spans -36..+68 to the hatch's left, 12 deep)

| Hatch | Zone | Face point, yaw | Why here |
|---|---|---|---|
| PLAZA | cordon | (1905, 4600, 192), 90 | The Cordon has no wall of its own with a hidden space behind it except the Police Post facade. East of D2's trench (x 1624) and west of the east wall (2184), clear of wall buys (-760, 620) and spawners. Inside a new third decontamination tent (`hoist_tent`, stock tent 01_01 at (1905, 4890), flap north, south side the facade). Pocket: back through the facade into the post's roof void over its 168 drop ceiling (pipe z 213..275). |
| EXCHANGE | exchange | (3320, 4000, -320), 270 | S-X's place: north wall, the end of relay aisle A between racks 0 and 1 (plate x 3284..3388). Pocket north in the void (y 4324). |
| BARN | car_barn | (3516, 1700, -320), 0 | West wall bay between D13 (y 1240..1560) and the brick pier (y 1810); plate y 1664..1768, 160 clear in front. The section's reserve at (3560, 1900) is under the lathe bay (collision y 1886..1954), so it moved 200 south. Pocket west (x 3192) in the void north of the tunnel. |
| PARLOUR | parlour | (-2508, 2600, -384), 90 | Kept: the dispatch desk is a free island (y 3010..3090) with no wall to back a pocket; the hatch is on the south wall facing it, dressed by S-W (beacon). Pocket south (y 2276) in the void east of the Boneyard camp. |

Ring on BLOW: PLAZA, EXCHANGE, BARN, PARLOUR. Lever unchanged: Bellows Vault (-4250, 2400, -384). Names on the plates (Gemini Neon, one call, `post2\copy\reply_addr.md`): THE CORDON, EXCHANGE, CAR BARN, THE PARLOUR; models rebuilt (`post2\models\port`, 19/19).

## 2. Tubes: all hidden
Lengths 2975, 4304, 7252, 8691 (longest 1-segment ride 1740 units/s average). Lanes: Post roof void and the void east of the Post (x 2300) for PLAZA; deep lane z -464 under every floor (lowest footing outside the Sump is -408) for the long hauls; pockets in voids. `AIR` lists every room's inner air; a pipe touching any is a fault (0 found, 0 window pieces, 109 pipe pieces). Hangers in the Parlour removed. The CP3/CP4 pass-by frame plans are no longer generated.

## 3. Results
Build: `station_build.sh` (draft bake 2,313 s), `studio check` ok, 0 errors after the sz-integ Sump fix, reach 170 sources / 0 failures (no Post fault). Usermap `post2\st\um\cp_iwz`, `cp_iwz.ff` 350,542,700 bytes.

**[m] Forge, compressed time, `--no-cache`, one batch:**
- `t1_routes` PASS 62/62 steps, 224/224 expectations (every hatch to every hatch, 12 routes on BLOW and 12 on DRAW, 5 / 9 / 13 s rides, the rider's zone at arrival).
- `t1_rules` PASS 62/62 steps, 39/39 expectations (as on the old hatches).
- `cp4_input` (real keys, client): 3/6 in the batch (the first tap of Use was lost; the same lost-tap fault as the canon run, ledger `lab-press-lost-after-capture`), **6/6 on one re-run** alone.
- `T1 INIT hatches=4 lever=1 dir=BLOW records=24 max=24`.

**[m] Frames** `post2\f\on\post_*.png`, `post2\sheet_post2.png` (draft bake, one camera 110 in front of each hatch and one at the lever). Looked at the sheet: EXCHANGE is lit and its dial plates read CAR BARN, THE PARLOUR, THE CORDON. PLAZA, BARN and PARLOUR hatch bodies are nearly black (no light near them; the Exchange has the S-X hatch lamp). The Plaza frame does not show the tent from outside; the tent's look is not judged. The lever is readable (DRAW / BLOW plates, handle).

**Not done / open:** a lamp for the Plaza, Barn and Parlour hatches (needs a rebuild and re-bake); wide frames of the tent and of each hatch's room; no blind review; no real-time or networked ride (the longest ride, 1,740 units/s, passed `t1_routes` in compressed time); `03-TRANSPORT.md` sections 10 to 12 still describe the old tubes.

