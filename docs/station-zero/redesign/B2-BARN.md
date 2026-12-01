# B2: the Car Barn and the Sump, finished (worker S-B2, 1 Dec 2026)

Branch `claude/sz-barn` (merged with `claude/sz-film`). Modules `film/barn_hall.py`, `film/sump_hall.py`, `film/barn_density.py`, `film/barn_doc.py` (section-only document), base edits `film/edits/barn.json` (records only), plans `film/plans/barn/`. Data `C:\studio-data\sz\film\station\barn`.

## What changed since S-B

- All stand-ins are gone: no `BARN_D15_PRICE` (D15 costs 1500 through `edits/doors.json`), no `BARN_TEXEL` (the lightmap packer fits the atlas at texel 8), no `BARN_NOSPAWN`, no `IWZ_GATE_ALLOW`.
- Every change of level is the stock stair construction (02-WORLD section 6): risers of 8, runs of 16. The pits' flights are 8 steps (64 of fall, 128 long), the Sump's pool flights 4 steps, the landing flight 8 steps.
- Build chain: `sh film/station_build.sh <data>` (compose, doc, check, compile, bake, usermap), the whole station with the Barn in it.

(The results, measured, are in the report of the worker; this page records the design facts.)
