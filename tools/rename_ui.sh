#!/bin/bash
# Normalize UI assets in godot/assets/ui/
set -e
UI=godot/assets/ui
mkdir -p "$UI"

# char_select: user's 4-card fighter select image
if [ ! -f "$UI/char_select.jpg" ]; then
  for f in "$UI"/IMG_*.jpg "$UI"/*char*.jpg "$UI"/*select*.jpg "$UI"/*مبارز*; do
    if [ -f "$f" ]; then
      cp "$f" "$UI/char_select.jpg"
      echo "char_select <- $f"
      break
    fi
  done
fi
# Always prefer newest IMG if char_select missing content
if [ -f "$UI/IMG_20261229_134342_842.jpg" ]; then
  cp -f "$UI/IMG_20261229_134342_842.jpg" "$UI/char_select.jpg"
  echo "char_select <- IMG_20261229_134342_842.jpg"
fi

# menu.jpg from intro video frame
if [ ! -f "$UI/menu.jpg" ]; then
  MP4=""
  for f in "$UI"/menu_intro_full.mp4 "$UI"/*.mp4; do
    if [ -f "$f" ]; then MP4="$f"; break; fi
  done
  if [ -n "$MP4" ] && command -v ffmpeg >/dev/null 2>&1; then
    ffmpeg -y -i "$MP4" -ss 3 -vframes 1 -q:v 2 "$UI/menu.jpg" 2>/dev/null || \
    ffmpeg -y -i "$MP4" -ss 1 -vframes 1 -q:v 2 "$UI/menu.jpg" 2>/dev/null || true
    echo "menu.jpg from $MP4"
  fi
fi

if [ -f "$UI/menu_intro_full.mp4" ] && command -v ffmpeg >/dev/null 2>&1; then
  ffmpeg -y -i "$UI/menu_intro_full.mp4" -c:v libtheora -q:v 7 -an \
    "$UI/menu_intro.ogv" 2>/dev/null || rm -f "$UI/menu_intro.ogv"
fi

ls -la "$UI" || true
