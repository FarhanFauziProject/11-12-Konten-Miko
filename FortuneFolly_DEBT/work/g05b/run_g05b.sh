#!/usr/bin/env bash
# G05b: pemeran G04b ditempatkan di set G05 -> file shot baru (master tidak diubah) -> preview PNG + lembar kontak.
# Jalankan dari mana saja. Butuh g05b/src/<klip>.blend (dari L03 rig_anim.py, lihat G05B_NOTES.md).
set -euo pipefail
cd "$(dirname "$0")/.."
B=$(python -c "import json;print(json.load(open('../config/local.json'))['blender_executable'])")
W="$(cd .. && (pwd -W 2>/dev/null || pwd))"
python g05b/make_shots.py
build() {  # shot master scene frames...
  local s=$1 m=$2 sc=$3; shift 3
  "$B" -b g05/blend/$m --python g05b/place_cast.py -- g05b/$s.json > g05b/preview/$s.log 2>&1
  local out; out=$(python -c "import json;print(json.load(open('g05b/$s.json'))['out'])")
  for f in "$@"; do
    "$B" -b "$out" --python g05/render_preview.py -- $sc cam_${s%%_*} "$W/work/g05b/preview/${s}_f$(printf %03d $f).png" $f >> g05b/preview/$s.log 2>&1
  done
  python g05b/kontak.py $s "$@"
}
build OP002_victoria G05_viaduk_master_v001.blend G05_viaduk 25 61 77 96
build S09a_nell G05_viaduk_master_v001.blend G05_viaduk 1 13 33 81
build S09b_june G05_viaduk_master_v001.blend G05_viaduk 1 21 81 97
build S08x_ledger G05_lobby_master_v003.blend G05_lobby 1 31 45 81
