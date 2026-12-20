#!/bin/bash
set -euo pipefail
while read -r variant mark file back; do
  openscad --export-format binstl -o "$variant/stl/$file.stl" -D "part=\"$mark\"" -D "reverse=\"$back\"" pionek.scad >"$variant/$file.log" 2>&1 &
  if [[ $(jobs -pr | wc -l) -ge 4 ]];then wait -n;fi
done <<'LINES'
Lap-Lwa lion lion
Lap-Lwa giraffe giraffe
Lap-Lwa elephant elephant
Lap-Lwa chick chick hen
Lap-Mikolaja santa lion
Lap-Mikolaja reindeer giraffe
Lap-Mikolaja elf elephant
Lap-Mikolaja gift chick star
LINES
wait
