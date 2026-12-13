#!/usr/bin/env bash
# G10: periksa 8 file shot v002 tanpa menyimpan -> g10/inspect/<OP>.json. Satu Blender sekaligus.
set -uo pipefail
cd "$(dirname "$0")"
B=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
W="$(pwd -W 2>/dev/null || pwd)"
mkdir -p inspect
for i in OP001 OP002 OP003 OP004 OP005 OP006 OP007 OP008; do
  "$B" -b ../../blender/shots/v002/$i.blend --python inspect_blend.py -- "$W/inspect/$i.json" > inspect/$i.log 2>&1
  echo "$i $(grep -c INSPECT_OK inspect/$i.log)"
done
