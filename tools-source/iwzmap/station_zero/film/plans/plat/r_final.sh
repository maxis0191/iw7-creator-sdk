#!/bin/sh
# Platform A round final (lead): base, build, check, final bake, frames, usermap, acceptance batch + section plans, sheet.  usage: sh r_final.sh <round>
R=$1
set -x
S=C:/studio-data/sz/film/station/plat
. $S/env.sh   # env.sh (not versioned): STUDIO_ROOT, STUDIO_CONFIG, IWZ_SDK = this checkout, IWZ_ZONETOOL_EXE
SDK=${IWZ_SDK}/tools-source/iwzmap
FILM=$SDK/station_zero/film
python -B $FILM/plat_base.py --src $S/post_base --out $S/base > $S/${R}_base.json 2>&1 || { echo BASE_FAILED; exit 1; }
cd /c/studio
python -B $FILM/station_doc.py --out $S/doc --base $S/base --look-section plat > $S/${R}_doc_build.json 2> $S/${R}_doc_build.err || { echo DOC_FAILED; exit 1; }
python -m studio check $S/doc > $S/${R}_check.json 2> $S/${R}_check.err || true
python -m studio live stop $S/doc > $S/${R}_live_stop.json 2>&1 || true
# compile the zone first, without the light (minutes): a build fault (the zone's volume check, a missing asset) stops the round here, not after the 22-minute final bake
python -m studio live start $S/doc --no-bake > $S/${R}_compile.json 2> $S/${R}_compile.err || { echo COMPILE_FAILED; tail -5 $S/${R}_compile.err; exit 1; }
python -m studio live stop $S/doc > $S/${R}_live_stop2.json 2>&1 || true
time python -m studio bake $S/doc --final > $S/${R}_bake_final.json 2> $S/${R}_bake_final.err || { echo BAKE_FAILED; exit 1; }
CAMS=plat_arch,plat_west_long,plat_east_long,plat_cab,plat_edge,plat_pit,plat_wall_n,plat_perk,plat_tunnel_w,plat_across,plat_kiosk,plat_clock,plat_gala,train_cab,train_side,train_in,train_head,esc_foot_up,esc_foot_lmg,esc_top,tunnel_mouth,tunnel_cess,tunnel_door,train_gangway,train_cess,party_car,plat_mural,plat_smg,plat_duct,tunnel_landing
python -B $FILM/light_measure.py shoot $S/${R}_frames $S/doc --cams $CAMS --states on --variant $S/doc_plat > $S/${R}_shoot.log 2>&1
grep -q '"start_ok": true' $S/${R}_shoot.log || { echo SHOOT_START_FAILED; tail -8 $S/${R}_shoot.log; exit 1; }
python - <<'PY'
import sys, shutil, os
sys.path.insert(0, r'C:\studio')
from studio import live as LV
k = LV.doc_key(r'C:\studio-data\sz\film\station\plat\doc')
src = os.path.join(r'C:\studio-data\live', k, 'cp_iwz')
dst = r'C:\studio-data\sz\film\station\plat\um\cp_iwz'
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst)
ff, doc = os.path.join(dst, 'cp_iwz.ff'), 'C:/studio-data/sz/film/station/plat/doc/map.json'
if os.path.getmtime(ff) < os.path.getmtime(doc):          # a usermap older than the document is the last round's: its Forge verdicts would prove nothing
    sys.exit('STALE_USERMAP: %s is older than %s' % (ff, doc))
print('usermap', src, '->', dst)
PY
[ $? -eq 0 ] || exit 1
cd $S/plans && python -B /c/forge/forge.py batch --no-cache batch_round.json > ${R}_batch.out 2> ${R}_batch.err
echo DONE
