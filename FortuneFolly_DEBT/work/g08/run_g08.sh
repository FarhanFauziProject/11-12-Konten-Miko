#!/usr/bin/env bash
# G08: spesifikasi -> blender/shots/v002/<OP>.blend (dari master G05) -> render tiap frame (50%) -> pasca/MP4.
# ONLY="OP001 OP004" untuk sebagian. Maks 2 Blender paralel (RAM 16 GB).
set -euo pipefail
cd "$(dirname "$0")"
B=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
W="$(pwd -W 2>/dev/null || pwd)"
python shots_g08.py
python -c "
import json
for j in json.load(open('shots/jobs.json')): print(j['id'], j['master'])" | tr -d '\r' > shots/jobs.txt
mkdir -p frames logs
one() {
  local id=$1 m=$2
  "$B" -b ../g05/blend/$m --python build_shot.py -- shots/$id.json > logs/$id.build.log 2>&1
  rm -rf frames/$id
  "$B" -b ../../blender/shots/v002/$id.blend --python ../g07/render_anim.py -- "$W/frames/$id" ${STEP:-1} ${PCT:-50} ${SMP:-16} > logs/$id.render.log 2>&1
  echo "$id build=$(grep -c SAVED logs/$id.build.log) render=$(grep -o 'RENDER_OK.*' logs/$id.render.log)"
}
ids=(); ms=()
while read -r a b; do
  if [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $a "* ]]; then continue; fi
  ids+=("$a"); ms+=("$b")
done < shots/jobs.txt
for ((i=0; i<${#ids[@]}; i+=2)); do
  one ${ids[$i]} ${ms[$i]} &
  if [ $((i+1)) -lt ${#ids[@]} ]; then one ${ids[$((i+1))]} ${ms[$((i+1))]} & fi
  wait
done
