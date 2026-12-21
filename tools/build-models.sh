#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
mkdir -p build
export XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$root/build/.config}"
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-$root/build/.cache}"
cd build
python3 "$root/src/artwork.py"
python3 "$root/src/print/contours.py"
cp "$root/src/print/pionek.scad" .
for v in Lap-Lwa Lap-Mikolaja Uklad-Sloneczny; do mkdir -p "$v/stl"; done
BUILD_TWO_COLOUR=1 bash "$root/src/print/mesh.sh"
if grep -H 'ERROR:' {Lap-*,Uklad-Sloneczny}/*.log; then exit 1; fi
python3 "$root/src/print/check-geometry.py"
for v in Lap-Lwa Lap-Mikolaja Uklad-Sloneczny; do
  python3 "$root/tools/pack-3mf.py" "$v" "$v/stl" "deliver/Zwierzoszachy-$v-A1.3mf"
  python3 "$root/tools/pack-3mf.py" "$v" "$v/stl" "deliver/Zwierzoszachy-$v-A1-2-kolory.3mf" --two-colour
done
