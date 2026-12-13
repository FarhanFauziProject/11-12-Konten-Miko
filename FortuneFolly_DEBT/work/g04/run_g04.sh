#!/usr/bin/env bash
# G04 Oliver: geometri -> rig -> klip -> prop -> review. Jalankan dari folder ini (work/g04).
# BLENDER/FFMPEG diambil dari config/local.json.
set -euo pipefail
cd "$(dirname "$0")"
BLENDER=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
FFMPEG=$(python -c "import json;print(json.load(open('../../config/local.json'))['ffmpeg_executable'])")
ENGINE=../../../L03_motion/rig_anim.py
python oliver_geo.py sheet out/oliver_views.json
python oliver_geo.py rig out/oliver_rig_40.json 40
python oliver_geo.py rig out/oliver_rig_90.json 90
python oliver_geo.py expr out/oliver_expr.json
python make_clips.py
python roster.py
"$BLENDER" -b --factory-startup --python ../../../tools/gp_from_json.py -- out/oliver_views.json "$(pwd -W 2>/dev/null || pwd)/out/oliver_views_4k.png" 3.6 5.0 200 > out/sheet.log 2>&1
"$BLENDER" -b --factory-startup --python ../../../tools/gp_from_json.py -- out/oliver_expr.json "$(pwd -W 2>/dev/null || pwd)/out/oliver_expr.png" 6.5 2.2 200 >> out/sheet.log 2>&1
"$BLENDER" -b --factory-startup --python roster_render.py -- out/roster_busts.json out/roster_busts.png >> out/sheet.log 2>&1
python sheets.py
CLIPS=${*:-"walk_side walk_3q pickup_mop freeze_hands gravity_hold sit_stand"}
for c in $CLIPS; do
  th=$(python -c "import json;print(json.load(open('clips/$c.json'))['rig'])")
  "$BLENDER" -b --factory-startup --python "$ENGINE" -- out/oliver_rig_$th.json clips/$c.py out/frames/$c > out/frames_$c.log 2>&1 || { tail -20 out/frames_$c.log; exit 1; }
  if true; then  # pass G04 selalu jalan (skala jas + prop)
    "$BLENDER" -b out/frames/$c/$c.blend --python g04_props.py -- clips/$c.json out/frames/$c > out/props_$c.log 2>&1 || { tail -20 out/props_$c.log; exit 1; }
  fi
  python review_clip.py clips/$c.json out/frames/$c review "$FFMPEG"
  rm -f out/frames/$c/$c.blend   # .blend antara (engine); yang disimpan: <klip>_props.blend
done
python validate_g04.py
