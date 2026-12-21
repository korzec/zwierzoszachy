#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
for part in A B grid clip pin retainer; do
  QT_QPA_PLATFORM=offscreen openscad --export-format binstl -D "part=\"$part\"" -o "$part.stl" Plansza.scad
done
python3 pack.py
