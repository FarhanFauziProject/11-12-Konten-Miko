#!/usr/bin/env bash
# G04b pemeran pendukung: geometri -> rig -> render GP -> uji gerak (klip Oliver di engine L03) -> lembar -> validator.
# Jalankan dari folder ini (work/g04b). BLENDER/FFMPEG diambil dari config/local.json. Maks 2 Blender paralel (RAM 16 GB).
set -euo pipefail
cd "$(dirname "$0")"
BLENDER=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
FFMPEG=$(python -c "import json;print(json.load(open('../../config/local.json'))['ffmpeg_executable'])")
ENGINE=../../../L03_motion/rig_anim.py
GP=../../../tools/gp_from_json.py
W="$(pwd -W 2>/dev/null || pwd)"
CAST="victoria ledger june nell"
mkdir -p out/frames
for k in $CAST; do
  python cast_geo.py sheet $k out/${k}_views.json
  python cast_geo.py rig $k out/${k}_rig_40.json 40
  python cast_geo.py rig $k out/${k}_rig_90.json 90
  python cast_geo.py expr $k out/${k}_expr.json
done
python cast_geo.py lineup out/lineup.json
python cast_geo.py bodytypes out/tipe_badan_0.json 0
python cast_geo.py bodytypes out/tipe_badan_90.json 90
gp() { "$BLENDER" -b --factory-startup --python $GP -- out/$1.json "$W/out/$1.png" $2 $3 100 > out/r_$1.log 2>&1; }
walk() {
  "$BLENDER" -b --factory-startup --python $ENGINE -- out/$1_rig_90.json ../g04/clips/walk_side.py out/frames/walk_$1 > out/walk_$1.log 2>&1
  rm -f out/frames/walk_$1/walk_side.blend
}
gp lineup 3.0 3.1
gp tipe_badan_0 2.3 1.95 & gp tipe_badan_90 2.3 1.95 & wait
for pair in "victoria ledger" "june nell"; do
  set -- $pair
  gp ${1}_views 3.4 4.6 & gp ${2}_views 3.4 4.6 & wait
  gp ${1}_expr 6.5 3.4 & gp ${2}_expr 6.5 3.4 & wait
  walk $1 & walk $2 & wait
done
# klip akting khas tokoh (rig 40°): data dari make_clips_cast.py, render di engine L03
python make_clips_cast.py
act() {
  "$BLENDER" -b --factory-startup --python $ENGINE -- out/$1_rig_40.json clips/$2.py out/frames/$2 > out/act_$2.log 2>&1
  rm -f out/frames/$2/$2.blend
  python ../g04/review_clip.py clips/$2.json out/frames/$2 review "$FFMPEG" > /dev/null
}
act victoria victoria_public_wave & act ledger ledger_cuff & wait
act june june_count & act nell nell_shout & wait
for k in $CAST; do
  python ../g04/review_clip.py ../g04/clips/walk_side.json out/frames/walk_$k out/rev_$k "$FFMPEG" > /dev/null
done
python sheets_g04b.py
python validate_g04b.py
