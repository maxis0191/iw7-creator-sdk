#!/bin/sh
# station_build.sh: the station's whole build chain in one command (T0, 1 Dec 2026). The SDK is the one this script lives in: no worktree path is written here.
#
#   sh station_build.sh <data folder> [--final] [--resume] [--root <root emitted base>] [--extra <edit file>]... [--post-models <port root>] [--look-section <s>]... [--keep-going]
#
#   compose (base_compose.py: root base + every section's edits) -> <data>/base
#   -> doc (station_doc.py) -> <data>/doc -> studio check -> compile (live start --no-bake) -> bake (draft; --final for the release bake)
#   -> live start (the baked build) -> usermap copy <data>/um/cp_iwz with a staleness check -> live stop
# Reports: <data>/logs/*.json. A step that fails stops the chain (exit 1) and says which; `studio check` failing stops it too unless --keep-going.
# Needs: STUDIO_ROOT (default C:/studio), IWZ_ZONETOOL_EXE (the pinned compiler) in the environment, the data root of Studio (default C:/studio-data).
set -u
D="${1:?usage: station_build.sh <data folder> [--final] [...]}"
shift
HERE=$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)
SDK=$(cd "$HERE/../.." && pwd -W 2>/dev/null || pwd)            # .../tools-source/iwzmap
REPO=$(cd "$SDK/../.." && pwd -W 2>/dev/null || pwd)
FILM="$SDK/station_zero/film"
ROOT_BASE="${SZ_ROOT_BASE:-C:/studio-data/sz/film/station/base}"
STUDIO_ROOT="${STUDIO_ROOT:-C:/studio}"
DATA_ROOT="${STUDIO_DATA:-C:/studio-data}"
BAKE=--draft
KEEP=0
RESUME=0
SKIPCK=0
EXTRA=""
LOOKS=""
POST=""
while [ $# -gt 0 ]; do
  case "$1" in
    --final) BAKE=--final ;;
    --root) ROOT_BASE="$2"; shift ;;
    --extra) EXTRA="$EXTRA --extra $2"; shift ;;
    --post-models) POST="--post-models $2"; shift ;;
    --look-section) LOOKS="$LOOKS --look-section $2"; shift ;;
    --keep-going) KEEP=1 ;;
    --gate-allow) export IWZ_GATE_ALLOW="$2"; shift ;;      # CODE:zone,... the gate errors an edit breaks on purpose (a removed room): named, never a blanket
    --skip-check) SKIPCK=1 ;;        # the document's studio check was read already (a lab build of an edit that breaks gates on purpose)
    --resume) RESUME=1 ;;            # compose, doc and check were done by an earlier run of this folder (same inputs): continue at the compile
    *) echo "station_build: unknown option $1" >&2; exit 2 ;;
  esac
  shift
done
mkdir -p "$D/logs" || exit 1
D=$(cd "$D" && pwd -W 2>/dev/null || pwd)
L="$D/logs"
export STUDIO_ROOT IWZ_SDK="$REPO"
printf '{"sdk": "%s", "data": "%s", "forge": "C:/forge"}\n' "$SDK" "$DATA_ROOT" > "$D/studio.json"
export STUDIO_CONFIG="$D/studio.json"
say() { echo "[station_build] $(date +%H:%M:%S) $*"; }
fail() { echo "[station_build] FAILED at $1" >&2; exit 1; }
git -C "$REPO" rev-parse HEAD > "$L/sdk_head.txt" 2>/dev/null

if [ $RESUME -eq 0 ]; then
say "compose: $ROOT_BASE + edits -> $D/base"
python -B "$FILM/base_compose.py" --root "$ROOT_BASE" --out "$D/base" $EXTRA $POST > "$L/compose.json" 2> "$L/compose.err" || { cat "$L/compose.json" >&2; fail compose; }

cd "$STUDIO_ROOT" || fail "cd studio"
say "doc"
python -B "$FILM/station_doc.py" --out "$D/doc" --base "$D/base" $LOOKS > "$L/doc_build.json" 2> "$L/doc_build.err" || { tail -5 "$L/doc_build.err" >&2; fail doc; }

say "check"
CK=0
if [ $SKIPCK -eq 0 ]; then
  python -m studio check "$D/doc" > "$L/check.json" 2> "$L/check.err"
  CK=$?                            # (a `[ .. ] || CK=$?` line read the exit of the test, not of the check: every build failed here, 2 Dec 2026)
fi
if [ $CK -ne 0 ]; then
  say "studio check exit $CK (see $L/check.json)"
  [ $KEEP -eq 1 ] || fail check
fi

fi
cd "$STUDIO_ROOT" || fail "cd studio"
python -m studio live stop "$D/doc" > "$L/live_stop.json" 2>&1
say "compile (no bake)"
python -m studio live start "$D/doc" --no-bake > "$L/compile.json" 2> "$L/compile.err" || { tail -5 "$L/compile.err" >&2; fail compile; }
python -m studio live stop "$D/doc" > "$L/live_stop2.json" 2>&1

say "bake $BAKE"
T0=$(date +%s)
python -m studio bake "$D/doc" $BAKE > "$L/bake.json" 2> "$L/bake.err" || { tail -5 "$L/bake.err" >&2; fail bake; }
echo "bake_s $(( $(date +%s) - T0 ))" > "$L/bake_time.txt"

say "live start (baked)"
python -m studio live start "$D/doc" > "$L/live_start.json" 2> "$L/live_start.err" || { tail -5 "$L/live_start.err" >&2; fail live_start; }

say "usermap copy"
python - "$D" "$STUDIO_ROOT" <<'PY' || { python -m studio live stop "$D/doc" > "$L/live_stop3.json" 2>&1; fail usermap; }
import hashlib, os, shutil, sys
D, STUDIO = sys.argv[1], sys.argv[2]
sys.path.insert(0, STUDIO)
from studio import live as LV
src = os.path.join(os.environ.get('STUDIO_DATA', 'C:/studio-data'), 'live', LV.doc_key(os.path.join(D, 'doc')), 'cp_iwz')
dst = os.path.join(D, 'um', 'cp_iwz')
ff = os.path.join(src, 'cp_iwz.ff')
if not os.path.isfile(ff):
    sys.exit('no cp_iwz.ff in the live folder %s' % src)
newest = 0.0
for root in (os.path.join(D, 'doc'), os.path.join(D, 'base')):
    for r, _d, fs in os.walk(root):
        for f in fs:
            newest = max(newest, os.path.getmtime(os.path.join(r, f)))
if os.path.getmtime(ff) < newest:
    sys.exit('STALE usermap: %s is older than the document or the base (ff %s, newest input %s)' % (ff, os.path.getmtime(ff), newest))
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst)
print('usermap', src, '->', dst, 'ff_bytes', os.path.getsize(ff), 'sha1', hashlib.sha1(open(ff, 'rb').read()).hexdigest()[:16])
PY
python -m studio live stop "$D/doc" > "$L/live_stop3.json" 2>&1
say "DONE usermap=$D/um/cp_iwz"
