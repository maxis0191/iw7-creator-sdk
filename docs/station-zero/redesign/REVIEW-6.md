# Blind review 6: the Arcade after round 6 (29 Nov 2026, early morning)

Method as before (three Sonnet 5.5 reviewers, brief `C:\studio-data\sz\film\review6\BRIEF.md`, key
`control\r2\review6_key\key.json`, seed 202611296): the 15 cameras of round 6 (`station\r6\on`, SDK `claude/sz-r5` 613ac01),
5 cameras of round 4 as anchors, the 10 stock frames.

| set | place | readab. | density | lighting | materials | overall | could ship |
|---|---|---|---|---|---|---|---|
| Arcade round 6 | 7.24 | 7.22 | 6.24 | 5.64 | 6.24 | **6.52** | 1 of 45 |
| Arcade round 4 (anchor) | 7.27 | 7.27 | 6.27 | 5.60 | 6.27 | **6.53** | 0 of 15 |
| stock | 7.97 | 7.07 | 7.07 | 6.57 | 7.07 | **7.15** | 8 of 30 |

A harsher panel (stock 7.15). On the five shared cameras round 6 scores 6.61 against round 4's 6.53: round 6 undoes round
5's regression and keeps its fixes (interior faults, black door gap, south wall posters lit, camera clearance check), so
rounds 5 and 6 are merged onto `claude/sz-film`. The gap to stock stays about 0.6, lighting about 1.0 under stock.

Three rounds of light tuning (L2, R5, R6) have not moved the lighting score. The words stay the same: "murky", "muddy",
"flat dim light", "low contrast", "blotchy floor", "heavy grain". The frame mean luminance stays at 0.075 in every round (auto
exposure re-centres it), so moving lights moves the ratio a little and the look not at all. The control room, built through
the same pipeline with stock's lights, scored at stock: what the Arcade lacks is not in the light records alone. Next:
measure the candidates that differ between the control room and the Arcade and that tuning cannot reach: reflection probes
(the floor's specular sheen), the vision (grain, tonemap, exposure), SSAO, and the floor material's specular response; A/B
each on the cheapest tier. Also named again: the inside views' crude foreground pieces (Copy Stop booth, Needle Drop racks),
the cyan wall-buy glow (the engine's stock script draws it; changing it is a script job in our mod).
