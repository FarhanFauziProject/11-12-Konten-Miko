#!/usr/bin/env bash
# G14 KANDIDAT: render 8 file shot v002 (G10 draf) dengan profil "final" config/render_profiles.json (1920x1080, EEVEE 64, pool 2048)
# lewat g12/render_frames.py (setelan sama dengan tools/render_in_blender.py). BUKAN antrean final: tools/render_queue.py --execute
# menolak tanpa persetujuan G10+G12. Maks 2 Blender paralel. ONLY="OP001" untuk sebagian.
set -uo pipefail
cd "$(dirname "$0")"
B=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
W="$(pwd -W 2>/dev/null || pwd)"
P=$(python -c "import json;print(json.dumps(json.load(open('../../config/render_profiles.json'))['final']))")
mkdir -p frames logs
one() {
  rm -rf frames/$1
  "$B" -b ../../blender/shots/v002/$1.blend --python ../g12/render_frames.py -- "$W/frames/$1" "$P" all > logs/$1.render.log 2>&1
  echo "$1 $(grep -o 'RENDER_OK.*' logs/$1.render.log)"
}
ids=()
for i in OP005 OP006 OP007 OP002 OP008 OP003 OP004 OP001; do
  if [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $i "* ]]; then continue; fi; ids+=($i)
done
for ((i=0; i<${#ids[@]}; i+=2)); do
  one ${ids[$i]} & if [ $((i+1)) -lt ${#ids[@]} ]; then one ${ids[$((i+1))]} & fi; wait
done
