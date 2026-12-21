#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
mkdir -p build/deliver
export XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$root/build/.config}"
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-$root/build/.cache}"
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-0}"
cd build
python3 "$root/src/artwork.py"
inkscape "$root/src/layout/board-mikolaj.svg" --export-type=pdf \
  --export-filename="deliver/Zwierzoszachy-Lap-Mikolaja-plansza-A4.pdf"
python3 "$root/src/documents.py"
python3 "$root/src/paper_box.py" deliver/Zwierzoszachy-pudelko-A4.pdf
python3 "$root/src/pocket_board.py" deliver/Zwierzoszachy-plansza-do-pudelka-A4.pdf
python3 "$root/src/preview.py" assets deliver/podglad.png
for variant in Lap-Lwa Lap-Mikolaja Uklad-Sloneczny; do
  out="deliver/Zwierzoszachy-${variant}-kolorowanka-A4.pdf"
  inkscape "${variant}-kolorowanka.svg" --export-type=pdf --export-filename="$out"
done
for f in deliver/*.pdf; do pdfinfo "$f" | grep -Eq '^Pages: +1$'; pdfinfo "$f" | grep -q '(A4)'; done
printf '%s\n' "Sprawdzone PDF-y A4: build/deliver/"
