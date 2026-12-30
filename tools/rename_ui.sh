#!/bin/bash
# Normalize UI assets + convert intro mp4 to ogv for animated playback
set -e
UI=godot/assets/ui
mkdir -p "$UI"

if [ -f "$UI/IMG_20261229_134342_842.jpg" ]; then
  cp -f "$UI/IMG_20261229_134342_842.jpg" "$UI/char_select.jpg"
  echo "char_select <- IMG_20261229_134342_842.jpg"
elif [ ! -f "$UI/char_select.jpg" ]; then
  for f in "$UI"/IMG_*.jpg; do
    if [ -f "$f" ]; then cp "$f" "$UI/char_select.jpg"; break; fi
  done
fi

# Animated intro: prefer ogv for Godot VideoStreamPlayer
if command -v ffmpeg >/dev/null 2>&1; then
  if [ -f "$UI/menu_intro_full.mp4" ]; then
    if [ ! -f "$UI/menu_intro.ogv" ]; then
      ffmpeg -y -i "$UI/menu_intro_full.mp4" -c:v libtheora -q:v 6 -an "$UI/menu_intro.ogv" 2>/dev/null \
        || ffmpeg -y -i "$UI/menu_intro_full.mp4" -c:v libtheora -q:v 7 -an "$UI/menu_intro.ogv" 2>/dev/null || true
      echo "menu_intro.ogv from mp4"
    fi
    if [ ! -f "$UI/menu.jpg" ]; then
      ffmpeg -y -i "$UI/menu_intro_full.mp4" -ss 3 -vframes 1 -q:v 2 "$UI/menu.jpg" 2>/dev/null || true
    fi
  fi
fi

ls -la "$UI" || true
