#!/bin/bash
set -e
OUT=godot/scripts/main.gd
mkdir -p godot/scripts
: > "$OUT"
for i in 0 1 2; do
  cat "tools/main_parts/part${i}.txt" >> "$OUT"
done
wc -l "$OUT"
grep -q "_play_intro_video" "$OUT" && echo OK_INTRO
