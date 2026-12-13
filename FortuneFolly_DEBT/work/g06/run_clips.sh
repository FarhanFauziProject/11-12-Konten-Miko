#!/usr/bin/env bash
# G06: render klip pose pembuka di engine L03 -> g06/src/<tokoh>_<klip>.blend (+ PNG untuk review). Maks 2 Blender paralel.
set -euo pipefail
cd "$(dirname "$0")"
B=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
FF=$(python -c "import json;print(json.load(open('../../config/local.json'))['ffmpeg_executable'])")
E=../../../L03_motion/rig_anim.py
python clips_g06.py
r() {  # rig_json clip tag
  local d=src/frames/$3
  "$B" -b --factory-startup --python $E -- $1 clips/$2.py $d > src/$3.log 2>&1
  mv -f $d/$2.blend src/$3.blend
  python ../g04/review_clip.py clips/$2.json $d preview/clip_$3 "$FF" > /dev/null
}
mkdir -p src/frames
r ../g04b/out/victoria_rig_40.json victoria_brace victoria_brace & r out/nasabah_rig_40.json nasabah_levitate nasabah_levitate & wait
r out/nasabah_rig_200.json extra_idle nasabah_punggung & r out/antre1_rig_40.json extra_idle antre1_idle & wait
r out/antre2_rig_40.json extra_idle antre2_idle & r out/antre3_rig_40.json extra_idle antre3_idle & wait
r out/antre4_rig_40.json extra_idle antre4_idle
echo DONE
