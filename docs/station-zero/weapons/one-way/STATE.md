# ONE WAY: state of the work (28 Nov 2026, resumed after the owner's pause)

Branch `claude/sz-wonder-1`. The mechanic is measured in the game on a stand-in weapon; the weapon itself has not been in the game.

## Unfinished since 30 Nov 2026 about 05:40 (ACTIVE: the session stopped there; the owner did NOT pause it — owner, 5 Dec 2026)

The session stopped in the middle of the first-person hands work. Nothing below is done; resumed 5 Dec 2026 from here.

**Where it stands (offline renders and checks only; nothing of it has run in the game):**
- Right hand: done and checked on all 7 hands models (stock FTL fingers, depth 0.05-0.08 in).
- Left hand: a closed fist on a 5.25 × 1.1 in bar on the left face (posts at the box limits, rear -2.70 / front +2.55),
  the hand placed on the bar as the stock NX-2 grip does, fingers solved by `vm_wrap.py` against the whole gun
  (`vm_field.py`). Core clips (idle, fire, ads, raise, drop, melee) inside the stock wrist ranges in hold13f.
- Model r27 (`C:\studio-data\sz\weapons\one-way\model\r27`): crank moved forward and up (`crank_offset`), the bar
  post to post, the right grip's pocket smoothed. Baked clean (PROOF_OK), its look never reviewed.
- hold13f clips (`anim\hold13f`) built; its 7-model full check was stopped half way by the pause.

**Left to finish, in order:**
1. Rerun the hold13f full check on the 7 hands models (2 at a time, `docs/VM-COMPOSE.md` runbook in xzte-vmanim), patch
   the locators onto r27 (`patch_locators.py`), and render the sheet: the left hand at 2x for all 7, 3 raise and
   3 melee frames, the bar alone and the grip alone. Judge it zoomed: index wrapped? bar not visible through the fist?
   grip smooth? both posts joined to the box?
2. Reload (step 3): the door, stack_in, wp_left and crank-end poses still put the left hand 0.45-0.58 in into the gun;
   left wrist out of range at reload f59/f66, reload_empty f59/f69 and first_raise f57; the ticket stack has to sit
   between the thumb and the fingers. Use the weapon field the same way.
3. Zone build with r27 + the final clips, ONE batched joined Forge run (anim and fxprobe plans), crop the hands, an
   independent review (hands and thumbs first), then show the owner.
4. The pre-bake gate (`--check`) works but takes 170 s; target under 60 s (WIP commit 95a18f2).
5. The older list below (sound levels, the shot heard by a second player, world model, sprint, inspect, impact, the
   mechanic at 24 and about 55 alive, the review of the doors and tickets).

**Branches, all pushed at the pause:** x64-zt-extensions `claude/vm-compose` (4cbd686) and `claude/sz-oneway-model`
(95a18f2); this repository `claude/sz-wonder-1`.

## Measured in the running game (28 Nov 2026, Forge, headless server, one engine bot, compressed time, cp_zmb)

The mechanic on a stock stand-in weapon (`iw7_fhr_zm`), by the two plans of `tools-source/iwzmap/weapons/one_way/plans`
(`forge run <plan> --library-dir tools-source/iwzmap/weapons/one_way`). Both pass on the final script: core 37 of 37
expectations (`C:\studio-data\sz\weapons\one-way\runs\core-7.json`), upgraded 13 of 13 (`upgraded-7.json`). A third plan,
`sz-oneway-carry-joined.json`, passes 8 of 8 with a real client joined (`forge run --joined`, `carry-joined-4.json`).

| Rule | Measured |
|---|---|
| A ticket is a real bullet through the stock damage callback and takes no health | 12 bullets in the trunk of 12 round-10 zombies: 12 second-class tickets, health 1,045 each before the bell |
| Taken on the bell, kill paid to the owner | 12 taken on one bell; points +60 a kill (23 kills: 500 to 1,880). A first-class kill pays 60 too, not the head reward |
| Full train | 12 taken: 6 tickets to the reserve (10 to 16); 8 taken: 4. Upgraded: 12 taken: 8 |
| Flat rated damage | round 25: 4,365 to 395 on all eight (3,970 exactly); round 34 after one first-class ticket: 10,292 to 372 |
| Six cars | eight round-25 zombies, one ticket each: six carried, two stayed; all eight alive |
| Put back, the 12 s rule | all six back on the platform at the next bell, counted immune; a second ticket then takes all eight |
| First class | one bullet in the head: taken at round 33 (9,357), carried at round 34 |
| Three tickets a zombie | four bullets on one round-35 zombie: three tickets, one wasted, taken |
| Doors closing | a ticket issued with 250 ms left is not taken at that bell and is taken at the next |
| Carried over, with a real client joined | hidden alone, hidden + `notsolid`, and hidden + contents 0 each still stopped a bullet where the zombie stood (41 % of the trace, the same as a zombie on the platform; three runs). So a carried zombie leaves: no-clip physics and 400 units under its place. Then a bullet passes its place (100 %; 41 % on one that stayed), it is 399 units under, and all eight are alive and back at the next bell with 395 health. Frames of the client: `C:\studio-data\sz\weapons\one-way\runs\frames\joined4_*.png` (dark; the proof is the probes) |
| The calm | four zombies asked to sprint: 186 units a second; ticketed: 70 units a second, move mode walk |
| Arrival (upgraded) | 12 and 3 arrivals one bell after 12 and 3 taken; unbooked round-30 zombies fall from 7,030 to 3,060 (one arrival) or die (two) |

Learned in these runs: a stock bullet goes on through zombies standing together and hits the hook several times
(62 hits for 12 bullets), so the script books only the first zombie of a shot; a script `dodamage` reaches the stock
callback as a HEAD hit; round 30 health is 7,030 and round 34 is 10,292 in the game.

**Not measured yet:** that a PLAYER walks through a carried zombie's place (`playerphysicstrace` does not see agents
at all, so it proves nothing here), the calm seen on a client, real time, with 24 and with about 55 zombies alive, four players and two weapons in the game (the
logic tests cover them outside it), the specials, frame time. Nothing of the weapon itself (model, animations,
effects, sounds, its own definition) has been in the game.


| Done | Where |
|---|---|
| Design, reviewed once and corrected (the corrected version was not re-reviewed) | `DESIGN.md` |
| Owner's choice: mechanic kept, look = direction A (the conductor's machine) | `DESIGN.md` section 14; images in `C:\studio-data\sz\weapons\one-way\concept\final`, prompts and manifest in `concept/` |
| Fallback copy and names (Gemini 4 Hydrogen; Neon refused for this account) | `DESIGN.md` section 12 |
| The mechanic's game script and its test driver | `tools-source/iwzmap/weapons/one_way/cp_sz_oneway.gsc`, `szoneway_driver.gsc`: both plans pass in the game (below); 20 logic tests outside it |
| Plans | `tools-source/iwzmap/weapons/one_way/plans/sz-oneway-core.json`, `sz-oneway-upgraded.json`, with `make_gamelab.py` |
| The weapon's own skeleton as data | `skeleton.json` (20 bones; the root's name and the standard tags wait for a stock view model dump) |

## History: the game was unavailable for part of 28 Nov (restored the same day by the lead session)

The disk clean of 28 Nov removed the retained test stock (`IW7-Runtime\private-test-server`: Forge answers
"Stock root not found", class infra, `C:\studio-data\sz\weapons\one-way\runs\core-1.json`), `C:\IW7-Cache\tools`
and the stock weapon dumps. Ledger: `test-stock-root-gone`, `forge-library-dir-gsc-tool`. The lead session was asked
who restores it; this session does not touch the stock.

## Built since the resume, without the game

| Item | Where | Proven how |
|---|---|---|
| The mechanic's rules | `tools-source/iwzmap/weapons/one_way/test_oneway_logic.py` | 13 tests in 0.1 s in Forge's script interpreter (gscvm), no script error: tickets, the beat, flat sums, taken / carried / stayed, six cars, the 12 s rule, refund, arrivals, two owners. Not the game: the stock damage callback is a stand-in |
| Blender generator of direction A | x64-zt-extensions branch `claude/sz-oneway-model` (7aa3358): `tools-source/asset-bridge/t7-weapons/authored/one_way_gun.py`, `one_way.params.json` | 37,386 triangles, 148 parts, each tagged with its bone key; five preview renders per round in `C:\studio-data\sz\weapons\one-way\model\r10` read by the lead (product, left, fp). The helper's unwrap and bake ran to the end on Blender 5.2 with no game data (an earlier round, 540 s). Left: chips too heavy on the grip, the strap hidden behind the body; never exported, never in the game |
| Own-skeleton mode of the model writer | x64-zt-extensions branch `claude/own-skeleton-writer` (776320f): `tools-source/iw7-skinned-writer/skeleton.py`, `build_model.py --skeleton <spec.json>` | 34 tests of the folder pass (16 new), the old path's bytes unchanged, `skeleton.json` of this weapon loads. Unverified against stock data: the quaternion scale (32767 or 32768), the per-bone bounds, three records copied from the base |

| The two meet: the model written on its own skeleton | `C:\studio-data\sz\weapons\one-way\model\r11\dump` (`weapon_iwz_oneway_vm.xmb`, `_lod0.xsb`), built by `build_model.py --skeleton` from the generator's bake model and its own `one_way.skeleton.json` (x64-zt-extensions `claude/sz-oneway-model` 9a15fbd, which now holds the writer too) | read back by the lead: 20 bones, 20 surfaces, 37,386 triangles, every surface on its bone, positions within 2e-7 inch of the spec. The header is a SYNTHETIC base, so this file is not a game asset: the same command with a stock view model as `--base-xmodel` is the next step when dumps exist |
| The mechanic's script, after a read of the whole stock damage callback | `cp_sz_oneway.gsc` (6cee926) | 19 logic tests: the bell's damage is never left on a zombie when the callback returns early, a special that stays is not stunned, a leaving player cancels his tickets, Insta-Kill makes any ticket enough |

**Found on the model, the owner's call:** held straight in first person the six lamps line up one behind the other and
cannot be counted (`model\r11\fp_straight.png`, `fp_cant10.png`); they read only with the weapon turned toward the
player (`model\r10\fp.png`, 22 degrees). **The owner chose (28 Nov): the inclined desk.** Done the same day
(x64-zt-extensions `claude/sz-oneway-model` 67d2876): a fare desk at the rear of the top, its face at 55 degrees toward
the holder's eye, the six lamps across it (lamp 1 on the holder's left). Read by the lead on `C:\studio-data\sz\weapons\one-way\model\r13\fp_straight.png`:
six lamps side by side, each its own disc, in the same straight hold that hid them before. 37,798 triangles, 148
parts. Also left on the model: the grip is chipped almost bare (`r13\rear.png`); no world model yet.

| The model on a STOCK view model header, its own 20 bones | `C:\studio-data\sz\weapons\one-way\model\r12\dump` (`build_model.py --skeleton`, `--base-xmodel weapon_ftlpistol_vm_fallback.xmb` of the restored cp_zmb dump; x64-zt-extensions `claude/sz-oneway-model` 3fd0e59) | read back by the lead: root `j_gun`, 20 bones, 20 surfaces, 37,386 triangles, no problem reported, the three unknown counts 0. Stock conventions checked on real view models the same day (notes of the writer): quaternion scale 32767, transWeight 2.0, part class 0, the weapon joins the hands at the bone `j_gun`, and a stock wonder weapon has bones of its own (`j_dischord_wire_*`). Still a file, not in the game: it has no materials, images, definition or animations yet |

The skeleton now holds the stock hand locators too (22 bones: `tag_ik_loc_ri` mid-grip, `tag_ik_loc_le` under the
belly; first placements, to tune on the hands). The `r12` dump predates the desk and the locators: the next build
rewrites it. To reduce later: 20 surfaces (one a bone and atlas) against 5 or 6 on a stock weapon.

Not started: the world model, sounds (ElevenLabs has 191 credits left of 40,000 until the reset of 9 Dec 2026), effects (they are cloned from
stock emitters), animations (they need the hands' skeleton from a stock dump), the upgraded form at the machine, the quest hooks.

## In the game: ONE WAY in a player's hands (28 Nov 2026)

| Step | Where | Measured |
|---|---|---|
| View model built on its own skeleton | x64-zt-extensions `claude/sz-oneway-model` b958f38: `build_authored_weapon.py` own-skeleton mode, `one_way.recipe.json`; output `C:\studio-data\sz\weapons\one-way\model\r14` | 22 bones (root `j_gun`, `tag_flash`, `tag_ik_loc_ri`, `tag_ik_loc_le`), bind positions within 2e-7 inch of the generator's skeleton (read by the lead), 3 surfaces, 37,798 triangles, proof `PROOF_OK`; atlases 1024 px (the 512 px cap was for the BO3 ports' download size; this weapon's zone is 5.3 MB) |
| Weapon definition and mod zone | `tools-source/iwzmap/weapons/one_way/make_zone.py`, `ZONE.md`; tree `C:\studio-data\sz\weapons\one-way\zone\z1` | `iw7_szoneway_zm` from the stock `iw7_atomizer_mp` (a bullet weapon): clip 12, reserve 60, 0.4 s a shot, reload 2.4 / 2.8 s in its own anim package, flat damage range 1,500. Preflight exit 0. STAND-INS: world model, every animation (stock FTL pistol), sounds, effects, tracer, name |
| Zone build | `zt.ps1 -buildzone mod` under the Build lease, own work folder `C:\studio-data\sz\weapons\one-way\ztwork` (stock links, no disk) | `mod.ff` 5,302,784 B, compiled in 16 ms, no error |
| In the hands of a joined player | `plans/sz-oneway-held.json`, `forge run --joined --fs-game mods/szoneway --mod-ff <mod.ff>` | 2/2 expects: the player holds `iw7_szoneway_zm`, clip 12, reserve 60. Frames `C:\studio-data\sz\weapons\one-way\runs\frames\held1_*.png`: the model draws with its textures, the desk and its six lamps read |

**Wrong in those frames:** the hands do not hold it. The stock FTL pistol animations pose open hands and the gun
floats above and ahead of the right hand. Measured cause candidates: the stock pistol's `tag_ik_loc_ri` is at
(-12.58, -0.43, -4.54) in `j_gun` space and ours at (-1.33, 0, -1.5), and our body is far larger than the pistol's. Next:
measure the stock grip in `j_gun` space (its mesh) and place ours on it, then our own first-person animations
(the stand-in pose is not the feature).

## Its own view model, animations and sounds in the game (28 Nov 2026, the owner's ask: new view model, animations, life, sounds)

| Piece | Where | Measured |
|---|---|---|
| Animation composer (new tool) | x64-zt-extensions `claude/vm-compose`: `tools-source/iw7-anim/vm_compose.py`, `vm_preview.py`, `docs/VM-COMPOSE.md`; spec `authored/one_way.vm_clips.json` | 13 clips on the IW7 hands + the weapon's own bones, two-bone IK both arms, finger poses, springs and noise; offline: layout, preflight and round trip pass, reach error 0, right palm 0.154 inch from the grip mesh |
| Foley synthesizer (new tool) | x64-zt-extensions `claude/oneway-foley`: `tools-source/asset-bridge/iw7-audio/foley/`; recipes `tools-source/iwzmap/weapons/one_way/sounds/one_way_sounds.json` | 31 aliases, all synthesized (no sample, no ElevenLabs); fire levelled on the stock Atomizer's file and row; bell partials 140 cents or more from the reserved notes; 10 tests. Heard by nobody in game yet |
| Model: glowing lamps, wear, badge | x64-zt-extensions `claude/sz-oneway-model` fb9fb0c, `C:\studio-data\sz\weapons\one-way\model\r15` | emissive lamp atlas (`m2o_l_sm_replace_i0c0s0o0n0e0p0_vm`), 39,232 triangles, skeleton byte-identical |
| Zone z3 | `make_zone.py --sounds --anims`, `C:\studio-data\sz\weapons\one-way\zone\z3`, built `mod.ff` 5,691,852 B + `mod.sabl/.sabs` | preflight 0 errors; ZoneTool 15 ms, no error |
| In the game | `plans/sz-oneway-anim.json` (pause 1) and `sz-oneway-anim-nopause.json`, `--joined`, keys through CLIREQ | 3/3 both runs: a press issues one ticket (12 to 11), a reload from empty refills (12, reserve 48). Frames `runs\frames\anim3_*.png`: right hand on the grip, the lamps glow, the fire kick and the reload's left hand show. With `pause: 1` every frame showed the hold pose (ledger `forge-client-frame-pause-freezes-viewmodel`); a client cell with a mod never reached its match (ledger `forge-client-cell-mod-no-first-match`) |

**Round 2 of the hold, in game (zone z4, `anim4_*.png`, 3/3):** the weapon turned 20 degrees so its left face, top badge
and lamp desk show; the left hand in the idle near the bell, with two touches a loop; the strap swung clear of the right
hand (2.8 / 3.2 / 0.87 inch).

**The sounds heard in game (28 Nov):** `plans/sz-oneway-sound.json` through the classic network lab with the client's audio
recorded (`ops/netlab/Invoke-NetLab.ps1 -Plan -Classic -AudioCapture -FsGame mods/szoneway`, run from a private copy of the
prepared workspace with the two libraries added; PASS 2/2). Our files found in the client's recording by normalized
cross-correlation (`C:\studio-data\sz\weapons\one-way\runs\sound-2`): `ow_band_tear` 0.95, `ow_stack_out` 0.66, `ow_door_open` 0.62,
`ow_raise` 0.60, `ow_flag` 0.47, `ow_crank` 0.37, each where the reload's notes put it (about 0.4 s after the key);
`ow_issue` 0.32 / 0.27 at the first two presses only, under a broadband bed from 12 to 16 s whose source is not
identified. Open: the fire sound's level in game against that bed and against the stock fire. A plan's `call` step
`s` is not a wait: the first sound run sent every key at the same server instant.

**Wrong in the frames, round 2 under way:** the gun is seen from behind (the rear plate fills the view), the left hand is
out of sight at idle, the strap passes through the right hand. Not measured: the sounds in game (needs the network lab's
audio capture), the first raise's bell, ADS, melee.

## Effects, fire sound, name (28 Nov 2026 evening; paused by the owner mid-proof)

**Fire sound.** The masking bed was found: the fire rows were cloned from the Atomizer's `hybrid_pcm` row (head loaded,
rest streamed from `mod.sabs`). The first press started a 4.4 s broadband bed that none of our 31 files matches (NCC 0.01
to 0.09 over 11.5-17 s, `runs\sound-2`), ending at the last press. Fire rows are now `loaded` (`sounds/one_way_sounds.json`,
bank `sound\bank2`, `mod.sabs` 115 KB to 4 KB). **Not yet heard in game**: the audio twin `plans/sz-oneway-fxsound.json`
is ready, run script `netlab_fxsound.ps1` logic = Invoke-NetLab -Classic -AudioCapture from `netlab-ws` (libs copied in),
StockRoot `IW7-Runtime\private-test-server`, UpdaterData `IW7-Runtime\enginelab\native\data\cdata`.

**Effects (built, in zone z5/z6).** `make_fx.py`: nine particle systems of ours (issue v/ADS/world: card dust, chips, press
spark, 30 ms warm light; cards on the booked 2/1/upgraded; door, full-train door; cards of the taken), tracer
`szoneway_ticket`, package `iw7_szoneway_zm_vfxpackage`; `make_zone.py --fx`. Script: card per ticket (playfxontag,
cleared at the bell), a door at each taken/carried/put back (max 12 a bell), `ow_taken` cards, the bell at each holder,
full-train stroke, lamp ticks (`ow_lamps`, holder only).

**In game, `plans/sz-oneway-fx.json` (joined, z5): PASS 9/9**: the real press issues (12 to 11), 6 booked, 10 tickets
(3 first class), bell: 6 taken and 6 doors counted, then 3 carried (3 doors) and put back alive (3 doors). Frames
`runs\frames\fx1_*.png`: the card-dust puff at the press shows (`fx1_issue_b`). **The doors did not show**, and the
cause is measured (`runs\fxprobe-1.json`): `loadfx` called after the level has loaded returns nothing (defined=0), so
the test's `owt_start -> ow_init` loaded no effect. The map module calls `ow_init()` at load and is not affected. For
tests: plans now precache the six effects with GameLab `fx` steps and `owt_fxmap` hands their ids to the mechanic.
Also measured: the ADS key `speed_throw` does nothing; the client binds MOUSE2 to `+toggleads_throw` (plans changed).
ZoneTool was once killed mid-build (exit 0xC000013A, no log line), the rebuild succeeded.

**Name.** `make_zone.py --name "ALLER SIMPLE"`: localize `WEAPON_SZONEWAY` (`localizedstrings/szoneway.json`), zone z6
built (ZoneTool parsed it); not seen in game yet.

## Resumed 28 Nov night: the joined runs, the effects' sizes, the name, ADS, melee

**Why fxprobe-2 never reached its match (read from Forge's code, no blind rerun).** A plan `fx` step needs a client
(`gamelab.py steps`: "an effect is only seen by a client"), and `forge run --joined` is then silently dropped: engine.py
822-831 compiles the plan for a plain client cell (the client hosts its own match), whose error is the one we saw
(clientcell.py:199; a joined cell says "did not join and play"). That plain client with the mod never reached its match;
its logs are gone because a failed start removes the cell folder. Ledger: `forge-joined-flag-dropped-for-client-steps`,
`forge-failed-start-keeps-no-log`. **Fix:** no `fx` steps; `boot/szoneway_fxboot.gsc`, sent with
`--file boot/szoneway_fxboot.gsc=iw7-mod/custom_scripts/cp/szoneway_fxboot.gsc`, loads the effects in its `init()` (at
load, like GameLab's `gl_precache`) into `level.owb_fx`; `owt_fxmap` and `owt_fx` use them. Every plan below ran joined.

**Measured (Forge, joined client, cp_zmb, real time):**
- fxprobe-3 (z6) PASS 9/9: the six effects mapped, the four probes loaded; ADS by `toggleads_throw` 0 then 1, the machine
  at the eye (`runs\frames\fp3_mv_ads.png`); **the name ALLER SIMPLE shows on the HUD** at the raise (`fp3_mv_raise_b.png`).
- **Sizes.** The door leaf drew as a dot (1 unit) and the card not at all. Data: with a SIZE_GRAPH the drawn half-size is
  curve value x curve scale, times the attribute size only when `m_useNonUniformInterpolationForSize` is false; the
  oriented paper (identity orientation) lies flat and is never seen. `make_fx.py` now sets sizes 1.0 where the graph sizes
  (`graph_sized`), `resize` scales the graph, the card is the camera-facing paper. Door leaves 40 x 76 now show
  (`fp4_pr_door.png`); three doors read as doors of light (`fx4_fx_carry.png`), six at a bell washed the frame: leaves
  dimmed through their colour (the glow adds light, alpha does little), now x 0.2, light 150 / 0.8.
- **Melee is the character's, not ours** (`plans/sz-oneway-melee.json`, melee-1): at the key the game switches to
  `iw7_knife_zm_rapper` (the character's knife, a fist swing) and back to ONE WAY by 0.2 s; `vm_szoneway_melee` is never
  played. Every zombies gun does this; giving ONE WAY its bell-strike melee needs the engine or script rule that swaps to
  the knife (not found yet: no decompiled cp scripts on this machine).
- The frame a plan names is taken a few tenths of a second late: fx-2's `fx_tickets` (before the bell) already shows the
  doors opening (thin leaves).
- z10 (`fx\f6`, built 28 Nov night): fx-5 PASS 10/10 and ticket-4 PASS 3/3. Six doors at a bell read as warm doors of
  light without washing the frame (`fx5_fx_doors_a.png`, `_b`, contact sheet `runs\frames\z10_sheet.png`); a ticket is the
  camera-facing card with a faint glow of its colour, seen in the world and among the taken (`ticket4_tk_world.png`).
  Not judged by an independent reviewer yet; the cards on a walking zombie's chest are still hard to see in these frames.
- **Heard in game** (z10, `plans/sz-oneway-fxsound.json` through the classic network lab with audio capture, joined
  client, PASS 10/10; `runs\fxsound-3\client-audio.wav`, 48.4 s; scratchpad `match.py`, normalized cross-correlation):
  the press (forwarded at 15.7 s) plays our fire alias at 15.84 s (0.40-0.49); no broadband bed after it (high band -38.5
  dB over 16.5-20 s against -32.7 before the press: the `loaded` fire rows fixed it); the bell at 28.36 s (0.57); the lamp
  ticks 1 to 6 exactly one second apart, twice (34.44-39.44 s and 40.44-45.44 s, up to 0.88), the double at 39.44 s
  (0.56). Weak or not found: the door engine at the bell (0.21), `ow_taken` (0.06): too quiet or masked, to level next.
  (The lab script now takes Forge's current workspace from `C:\forge\forge.json`; the old `ws-eafd7018` was gone.)
- fx-2, fx-3, fx-4 (z7, z8, z9): `sz-oneway-fx.json` PASS 10/10 each (press 12 to 11, 6 booked, 9 tickets, bell 6 doors,
  6 taken, 3 carried and put back alive, 3 + 3 doors).

### 29 Nov: independent review, card axis, sound levels, the melee (lead's order)

- **Independent review** (Sonnet, fresh context, frames of z10): doors read as sunburst flares (no two-leaf shape), the
  cards invisible on chests and an orb in the world, the shot a faint grey haze, white leftovers after the bell. Taken
  as the verdict; z11/z12 changed materials (UI square card, god-ray leaf) and cleared cards with `killfxontag`. Result
  (z12, fx-7, ticket-6): the god-ray leaves vanish at a bell (the material feathers by depth, `z40`), the UI square is a
  thin outline (reads as a HUD marker), the cards of the taken lie flat on the ground as large outlines, tickets still
  float after the bell. **Stock materials are the limit**: a worker is making our own particle materials on our own
  images (`make_fx_materials.py`: an unlit printed ticket card, an additive carriage-door leaf, after the map studio's
  `fxvariants` recipe). Not good-looking yet: no visual claim stands.
- **Card axis, measured** (ticket-5, `owt_axes`): `j_spine4` faces out of the chest along (x - y)/sqrt 2 of its own
  frame (x.facing 0.70, right.facing 0.70, z 0.11), 8.5 units ahead of the zombie's origin, 46 high. The card is offset
  3 units along it (`make_fx.py`); the card is seen on the chest (ticket-5 `tk_zombie_a`).
- **Sound levels, measured** (`plans/sz-oneway-sndlevels.json`, network lab audio, each sound alone 4.5 s apart,
  loudest 100 ms): bell -23.3 dB, door engine at 150 / 330 units -27.0 / -24.3, taken -20.4 / -22.6, full train -16.7,
  lamp tick -21.3. Door and taken are not too quiet: at a bell they start in the same frame as the bell and six of them
  overlap (masking). `ow_issue_npc` through `playsoundatpos` was silent (-50.5): its row is the Atomizer's third-person
  fire row (`weap_npc` channel, context `atmosphere`), meant for the engine's weapon path; it needs a second shooter to
  be judged.
- **The melee, measured.** The knife comes from the engine's melee slot (weapon field `slot` 3; the knives are slot 3,
  `meleeOnly`; zombies_loadout.gsc gives `currentmeleeweapon`). Our own melee-slot weapon `iw7_szoneway_melee_zm`
  (`make_melee.py`: the knife's melee definition on ONE WAY's view model, package and sounds) is swapped in while ONE
  WAY is held (`ow_melee_watch`: takeweapon knife, giveweapon + `assignweaponmeleeslot` ours; back on switching away).
  melee-2 (given only) and melee-3 (also assigned): the knife no longer comes, **but neither does ours**: `ismeleeing()`
  is 1 for about 0.1 s, the current weapon stays ONE WAY, the frames show a short dip of the machine (not our 0.7 s
  clip), a zombie 42 units ahead keeps 150 health. Next: the engine's choice of the melee weapon, read from the code
  (assignweaponmeleeslot 0x140B04AC0, ismeleeing 0x140B07960; a worker decompiles them with the RE lab's Ghidra project).

### 29 Nov: ONE WAY's own melee works (engine path read, measured in game)

- **The engine's rule, read from the code** (RE lab engine database, retail image; worker report): the quick-melee
  handler `FUN_1407227e0` takes the first weapon of the player's list with `inventoryType` 0 and list slot 3 (set at
  give from `WeaponDef.slot`); if there is one and the held weapon is not `meleeOnly` / a ball / weapType 7-8, it
  switches to it (`FUN_140719af0`), else the held gun does a short melee of its own (`FUN_14071f270`).
- **Why ours did not take it, measured** (`plans/sz-oneway-meleeswap.json`): a stock knife swapped in mid-game takes the
  key; ours had `hasweapon` 1 but was **absent from `getweaponslistall()`**: a weapon given only by script must be
  precached at load. Fixed: `precacheitem("iw7_szoneway_melee_zm")` (test boot script; the map calls `ow_precache()` at
  load). Then the key takes `iw7_szoneway_melee_zm` from a stock pistol and from ONE WAY.
- **Its own package** (`make_melee.py`): the knife's package (melee timing; the knife uses the ALT_MELEE clips too),
  every MELEE and ALT_MELEE slot `vm_szoneway_melee`, the other slots ONE WAY's clips, melee times 700 ms.
- **Proof** (`plans/sz-oneway-meleehit.json`, network lab with audio capture, z17, PASS 3/3): a zombie set 32 units
  ahead, twice: the key takes our melee weapon (`ismeleeing` through 0.45 s) and the zombie dies (150 to dead); the
  character's knife as control kills too. **The clip plays**: its note `ow_melee_bell` (0.28 s into the clip) is found in
  the client's recording 0.39 s and 0.33 s after the two ONE WAY keys (NCC 0.32, 0.19) and not after the knife's.
  While ONE WAY is held the knife is taken (module `ow_melee_watch`), and given back with any other gun (slot_away).
- Not yet: frames of the strike (the frames show the raise; their timing is a few tenths late), the strike's own damage
  value (the knife's 150 is kept), a review of how the swing looks.

### 29 Nov: our own particle materials

`make_fx_materials.py` (after the map studio's `fxvariants` recipe: a stock donor material's techset, state and
constant-buffer copies under our names, our own BC7 images): `eq/iwz_ow_card` (a printed 1986 ticket, unlit alpha
blend, no depth feather) and `eq/iwz_ow_door` (a carriage-door leaf of light, additive). Measured since (z13-z17): the
tickets read as printed cards (second review: texture 7/10); **the cards no longer linger** once they are infinite-life
(burst + `INFINITE_PARTICLE_LIFE`, like the stock eye glow that follows its bone) and killed at the bell; `make_fx.py`
recomputes the state flags of modules it drops (the card claimed a rotation init and velocity curves it no longer had);
taken zombies leave no body (`nocorpse`, the stock disintegrators' way). The doors are still being balanced (a door
opening beside the player washed the frame at x 0.5, z17).

### 29 Nov night: where the look stands (fourth independent review, z19 + door push, fx-15 PASS 10/10)

Fixed and measured since the third review: the tickets follow their bone (the stock eye glow's `INIT_RELATIVE_VELOCITY`,
velocity type 3 with bolt info) and are killed at the bell (no leftovers); the door leaf draws tall (two leaves 115 x 245
px with a 45 px gap at 200 units, the intended 1:1.9); a door never opens within 96 units of a player (one beside the
player flooded the view). Fourth review (Sonnet, fresh context): world ticket card **reads as intended 8/10**, shot
puff reads 6/10; **door: visible but wrong** (flat ochre leaves, no glow, no light spill, pairs lost when six overlap:
4/10); **ticket on a zombie: still wrong** (a 25-40 px white speck near hip or collarbone, about 4x smaller than the
same card in the world: 2/10); bodies or a silhouette still under some doors (taken use `nocorpse`; carried / put-back
zombies are a different case, and note the stock `nocorpse` return also skips `process_kill_rewards`: the taken
zombies' points need a check).

**Next, in order:** (1) the door as light: an emissive/HDR level above 1 in the material (a constant of the techset or a
brighter image with the particle colour over 1), a warm floor pool from the omni light tied to the leaves, a visible
open/shut (frames inside the 0.25 s and 1.0 s marks); (2) the ticket on a zombie: why the same card is 4x smaller on a
bone (the bone's scale, or the size graph's time on an infinite-life particle) and the chest axis in a close frame;
(3) bodies at the doors and the taken zombies' points (`nocorpse` skips the stock rewards); (4) the third-person shot
heard by a second player; (5) world model, sprint, inspect, the impact row; (6) the mechanic at 24 and about 55 alive.

### 29 Nov day: doors, tickets, the hands (owner: "both hands look absolutely heinous")

**Effects, measured (Forge, joined client, cp_zmb, z20-z24):**
- An effect whose name has capitals (`ow_probe_dA`) loads on the server (`defined=1`) and draws nothing on the client
  (look-2); every lowercase effect draws. `make_fx.py` refuses capitals.
- Effects cloned from the continuous kickup dust kept spawning one particle a second for ever (the floor pool stayed lit
  after every door, look-3; the taken cards piled up). `one_shot` sets the emitter's burst flag 0x2 (look-4: the floor is
  back to its base level after each door).
- Ticket on a zombie: the card was centred about 4 units out of `j_spine4`, inside the torso (depth-tested: a speck).
  At 10 units out along the bone's -y it reads as a whole printed card on the chest (look-2, fx-16, look-6).
  `setorigin` on a zombie flings its bone-following cards away (relative velocity), so probes no longer re-place zombies.
- Doors: v4 (bright rim, dim body) read as "two thin glowing wireframe rectangles" (fifth review, 3-5/10). v5 fills the
  leaf (body 0.55-0.72, rim and pane 1.0) and reads as doors of light (look-5). Six additive doors at a bell washed into
  one overexposed wall (fx-16): the leaves are now alpha-blended (`eq/iwz_ow_doorb`, alpha 0.65), with an additive halo,
  a floor pool (a flat oriented sprite) and a 3.5 light. Not judged by an independent reviewer since v5.
- The taken zombies' points: `nocorpse` does not skip them. The cp_zmb zombies die through `onzombiekilled`
  (gametype_zombie.gsc), which has no such return; the money after a bell is 860 with and without `nocorpse` (fx-5, fx-15).

**The hands (the owner's verdict, rightly; I had looked at those frames for effects and let them pass):**
- The old check (`vm_compose build --contacts`) only measured finger segments, never the arm and sleeve mesh. The new
  `vm_compose check` (x64-zt-extensions `claude/vm-compose`) skins the full hands mesh of 7 hands models (base and the
  six cp_zmb characters) against the weapon mesh, and judges a hold by enclosure: the grip's axis must pass through the
  closed hand's hull (the stock FTL pistol hold passes 9/9). The old hold: right arm 1.44 inch inside the box, left
  hand 2.5 inches off the machine.
- The model changed (x64-zt-extensions `claude/sz-oneway-model`, r16/r17, PROOF_OK): a 1.25-inch neck under the grip
  (the box overhung the hand: 3.8 inches of grip for a 3.4-inch hand), and a brass side handle on the left face for the
  left hand (192 support placements under the box all hit the bell, the striker or the hinges).
- hold3 places our grip on the stock pistol's grip frame with the stock right hand. Both hands enclose their grips
  (9/9), right depth 0.18 (base hands) to 0.55 (character hands). In game (z25, hands-1 PASS 3/3, hands-2 PASS 9/9).
  **Independent review: 3/10.** The right hand is cut off at the bottom of the screen, the left hand hides behind the
  box at idle, the machine is seen flat from behind (too big, too central: "a lunchbox held out"), the strap stands out
  like a blade, a detached object in melee, a smear in reload. No visual claim stands.
- Next: hold4 (strap clear of the hand, fit on the worst of the 7 hands models, left hand out of the bar), then a
  framing step: rigid placements of the hand-and-machine assembly compared by measures (both hands on screen, the left
  face toward the camera, lower right, angled, screen share) and by eye on one sheet, then in game and an independent
  review of the hands.

**Older list:** (1) an independent look at the z10 frames (doors, cards) before calling the look done, and the card on
a walking zombie's chest (the axis probe `ow_probe_axes` on `j_spine4` showed red/green/magenta cards beside the body:
read which axis faces out from a closer frame, then offset the card along it); (2) level `ow_door_engine` and `ow_taken`
up against the bell and re-hear; (3) the melee: find the rule that swaps any zombies gun to the character's knife
(cp scripts decompiled, or the engine's melee path) so ONE WAY plays its own bell strike; (4) world model, sprint,
inspect, impact row (still the Atomizer's 16, shared with the AKe); (5) the mechanic at 24 and about 55 alive.
## The exact next steps

1. Next proofs of the mechanic: a player walking through a carried zombie's place; 24 and about 55 alive; the stock specials; real time. (Old note, kept for the command) When `--library-dir` fails for a missing tool cache: `python -B make_gamelab.py --server <iw7-paris-server checkout> --out C:\studio-data\sz\weapons\one-way\gamelab`,
   then `python -B C:\forge\forge.py run plans\sz-oneway-core.json --gamelab C:\studio-data\sz\weapons\one-way\gamelab\ops\gamelab --json`
   in the background, then the upgraded plan. Read the probes against the expectations; fix the script.
2. The model: lighter chips on the grip, the strap where it can be seen; then its export on its own skeleton (needs a stock view model as the header template).
3. Dumps and compilers are back (28 Nov, the lead session's `C:\studio-data\sz\film\restore\RESTORE.md`). Next: the authored chain (`build_authored_weapon.py`) with `--skeleton` for materials and images, a weapon definition and a donor animation package as a marked stand-in, a mod zone under the Build lease, the weapon in the hands at fixed camera frames. Then the hands' skeleton
   for the animation rig; then, in the order of `DESIGN.md` section 11, the moving-bone measure on a Black Ops 3 port,
   the model on its own skeleton in the game, the first authored first-person clip.

Open, for the lead session or the owner: who restores the test stock; who runs zone builds (the Coordinator rule).
Hook facts and the engine's state: the shared notes file `wonder-weapon-one-way.md`.
