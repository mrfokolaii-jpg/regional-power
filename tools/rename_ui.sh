#!/bin/bash
# Normalize UI assets in godot/assets/ui/
set -e
UI=godot/assets/ui
mkdir -p "$UI"

# char_select from any IMG_*.jpg or *char*
if [ ! -f "$UI/char_select.jpg" ]; then
  for f in "$UI"/IMG_*.jpg "$UI"/*char*.jpg "$UI"/*select*.jpg; do
    if [ -f "$f" ]; then
      cp "$f" "$UI/char_select.jpg"
      echo "char_select <- $f"
      break
    fi
  done
fi

# menu from mp4 (extract frame) or jpg
if [ ! -f "$UI/menu.jpg" ]; then
  # prefer mp4 intro
  MP4=""
  for f in "$UI"/*.mp4 "$UI"/*menu* "$UI"/*intro*; do
    if [ -f "$f" ] && echo "$f" | grep -qi '\.mp4$'; then
      MP4="$f"
      break
    fi
  done
  if [ -n "$MP4" ]; then
    if command -v ffmpeg >/dev/null 2>&1; then
      ffmpeg -y -i "$MP4" -ss 4 -vframes 1 -q:v 3 "$UI/menu.jpg" 2>/dev/null || \
      ffmpeg -y -i "$MP4" -ss 2 -vframes 1 -q:v 3 "$UI/menu.jpg" 2>/dev/null || true
      echo "menu.jpg from $MP4 via ffmpeg"
    elif command -v convert >/dev/null 2>&1; then
      convert "${MP4}[40]" "$UI/menu.jpg" 2>/dev/null || true
      echo "menu.jpg from $MP4 via convert"
    fi
  fi
  # fallback any large jpg as menu if still missing
  if [ ! -f "$UI/menu.jpg" ]; then
    for f in "$UI"/*.jpg; do
      if [ -f "$f" ] && [ "$(basename "$f")" != "char_select.jpg" ]; then
        cp "$f" "$UI/menu.jpg"
        echo "menu.jpg <- $f"
        break
      fi
    done
  fi# intro video for Godot (Theora/Vorbis)
if [ -f "$UI/menu_intro_full.mp4" ] && command -v ffmpeg >/dev/null 2>&1; then
  ffmpeg -y -i "$UI/menu_intro_full.mp4" \
    -c:v libtheora -q:v 7 -c:a libvorbis -q:a 5 \
    "$UI/menu_intro.ogv" || { rm -f "$UI/menu_intro.ogv"; echo "ogv failed"; }
fi
fi

ls -la "$UI" || true
