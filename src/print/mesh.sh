#!/bin/bash
set -euo pipefail
while read -r variant mark file back; do
  openscad --export-format binstl -o "$variant/stl/$file.stl" -D "part=\"$mark\"" -D "reverse=\"$back\"" pionek.scad >"$variant/$file.log" 2>&1 &
  if [[ $(jobs -pr | wc -l) -ge 4 ]];then wait -n;fi
  if [[ "${BUILD_TWO_COLOUR:-0}" == 1 ]]; then
    openscad --export-format binstl -o "$variant/stl/$file-ink.stl" -D "part=\"$mark\"" -D "reverse=\"$back\"" -D 'ink_only=true' pionek.scad >"$variant/$file-ink.log" 2>&1 &
    if [[ $(jobs -pr | wc -l) -ge 4 ]];then wait -n;fi
  fi
done <<'LINES'
Lap-Lwa lion lion
Lap-Lwa giraffe giraffe
Lap-Lwa elephant elephant
Lap-Lwa chick chick hen
Lap-Mikolaja santa lion
Lap-Mikolaja reindeer giraffe
Lap-Mikolaja elf elephant
Lap-Mikolaja gift chick star
Uklad-Sloneczny sun lion
Uklad-Sloneczny mercury giraffe
Uklad-Sloneczny venus elephant
Uklad-Sloneczny rocket chick moon
LINES
wait
