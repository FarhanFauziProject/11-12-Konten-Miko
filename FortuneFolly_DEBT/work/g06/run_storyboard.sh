#!/usr/bin/env bash
# G06: bangun file shot storyboard (master G05 + tokoh L03 + properti) lalu render satu frame per panel -> preview/sb_<panel>.png
set -euo pipefail
cd "$(dirname "$0")"
B=$(python -c "import json;print(json.load(open('../../config/local.json'))['blender_executable'])")
W="$(pwd -W 2>/dev/null || pwd)"
python storyboard.py
python - <<'PY' > sb/jobs.txt
import json
for p in json.load(open('sb/panels.json', encoding='utf-8')):
    print(p['key'], p['master'], p['scene'], p['cam'], p['frame'], 1 if p['blend'] else 0)
PY
one() {
  local key=$1 master=$2 scene=$3 cam=$4 frame=$5 has=$6 src
  if [ "$has" = 1 ]; then
    "$B" -b ../g05/blend/$master --python ../g05b/place_cast.py -- sb/$key.json > sb/$key.log 2>&1
    src=blend/G06_$key.blend
  else
    src=../g05/blend/$master
  fi
  "$B" -b $src --python ../g05/render_preview.py -- $scene $cam "$W/preview/sb_$key.png" $frame >> sb/$key.log 2>&1
  echo "$key $(grep -c RENDER_OK sb/$key.log)"
}
tr -d "\r" < sb/jobs.txt > sb/jobs_lf.txt
# ONLY="OP003 OP004" -> hanya panel itu
while read -r a b c d e f; do
  if [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $a "* ]]; then continue; fi
  one $a $b $c $d $e $f
done < sb/jobs_lf.txt
