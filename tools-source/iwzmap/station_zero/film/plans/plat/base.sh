set -e
S=C:/studio-data/sz/film/station/plat
. $S/env.sh   # env.sh (not versioned) sets IWZ_SDK = this checkout
SDK=${IWZ_SDK}/tools-source/iwzmap
python -B $SDK/station_zero/film/esc_base.py --src C:/studio-data/sz/film/station/fare/base --out $S/esc_base
python -B $SDK/sz_post_place.py overlay $S/esc_base $S/post_base C:/studio-data/sz/film/post/int2/models/port > $S/overlay.json
rm -rf $S/base; cp -r $S/post_base $S/base
echo BASEDONE
