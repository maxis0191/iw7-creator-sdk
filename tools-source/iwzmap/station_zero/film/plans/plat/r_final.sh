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
python -B $FILM/station_doc.py --out $S/doc --base $S/base > $S/${R}_doc_build.json 2> $S/${R}_doc_build.err || { echo DOC_FAILED; exit 1; }
python -m studio check $S/doc > $S/${R}_check.json 2> $S/${R}_check.err || true
python -m studio live stop $S/doc > $S/${R}_live_stop.json 2>&1 || true
time python -m studio bake $S/doc --final > $S/${R}_bake_final.json 2> $S/${R}_bake_final.err || { echo BAKE_FAILED; exit 1; }
CAMS=plat_arch,plat_west_long,plat_east_long,plat_cab,plat_edge,plat_pit,plat_wall_n,plat_perk,plat_tunnel_w,plat_across,plat_kiosk,plat_clock,plat_gala,train_cab,train_side,train_in,train_head,esc_foot_up,esc_foot_lmg,esc_top,tunnel_mouth,tunnel_cess,tunnel_door,train_gangway,train_cess
python -B $FILM/light_measure.py shoot $S/${R}_frames $S/doc --cams $CAMS --states on > $S/${R}_shoot.log 2>&1
python - <<'PY'
import sys, shutil, os
sys.path.insert(0, r'C:\studio')
from studio import live as LV
k = LV.doc_key(r'C:\studio-data\sz\film\station\plat\doc')
src = os.path.join(r'C:\studio-data\live', k, 'cp_iwz')
dst = r'C:\studio-data\sz\film\station\plat\um\cp_iwz'
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst)
print('usermap', src, '->', dst)
PY
cd $S/plans && python -B /c/forge/forge.py batch batch_round.json > ${R}_batch.out 2> ${R}_batch.err
echo DONE
