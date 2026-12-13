#!/usr/bin/env bash
# G12: benchmark look final per shot (frame awal/tengah/akhir) pada beberapa profil. Maks 2 Blender paralel.
set -uo pipefail
cd "$(dirname "$0")"
B=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
W="$(pwd -W 2>/dev/null || pwd)"
mkdir -p bench logs
run() {  # id frames profname profjson
  "$B" -b ../../blender/shots/v002/$1.blend --python render_frames.py -- "$W/bench/$3/$1" "$4" "$2" > logs/bench_$3_$1.log 2>&1
  echo "$1 $3 $(grep -o 'RENDER_OK.*' logs/bench_$3_$1.log)"
}
for prof in ${PROFS:-final final_pool4096 smp32}; do
  case $prof in
    final) J='{"width":1920,"height":1080,"fps":24,"samples":64,"shadow_pool_size":"2048"}';;
    final_pool4096) J='{"width":1920,"height":1080,"fps":24,"samples":64,"shadow_pool_size":"4096"}';;
    smp32) J='{"width":1920,"height":1080,"fps":24,"samples":32,"shadow_pool_size":"2048"}';;
  esac
  ids=(OP001 OP002 OP003 OP004 OP005 OP006 OP007 OP008)
  for ((i=0;i<8;i+=2)); do
    a=${ids[$i]}; b=${ids[$((i+1))]}
    fa=$(python -c "import json;print('1,48,'+str(json.load(open('../g08/shots/$a.json'))['frames'][1]))" | tr -d '\r')
    fb=$(python -c "import json;print('1,48,'+str(json.load(open('../g08/shots/$b.json'))['frames'][1]))" | tr -d '\r')
    run $a $fa $prof "$J" & run $b $fb $prof "$J" & wait
  done
done
