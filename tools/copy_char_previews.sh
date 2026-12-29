#!/bin/bash
# Copy first available sprite frame to assets/characters/{country}.jpg for menu/char select
set -e
SPR="godot/assets/sprites"
DST="godot/assets/characters"
mkdir -p "$DST"

copy_one() {
  local name="$1"
  local out="$DST/${name}.jpg"
  for f in walk.jpg special.jpg punch.jpg kick.jpg; do
    if [ -f "$SPR/$name/$f" ]; then
      cp -f "$SPR/$name/$f" "$out"
      echo "OK $out from $f"
      return 0
    fi
  done
  # any jpg left
  local any
  any=$(ls "$SPR/$name"/*.jpg 2>/dev/null | head -1 || true)
  if [ -n "$any" ]; then
    cp -f "$any" "$out"
    echo "OK $out from $any"
    return 0
  fi
  echo "MISSING sprites for $name"
  return 1
}

for c in iran russia china korea; do
  copy_one "$c" || true
done

# Prefer png if convert available
if command -v convert >/dev/null 2>&1; then
  for c in iran russia china korea; do
    if [ -f "$DST/$c.jpg" ]; then
      convert "$DST/$c.jpg" -resize 512x512\> "$DST/$c.png" || true
      echo "png $c"
    fi
  done
fi

ls -la "$DST" || true
