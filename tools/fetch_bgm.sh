#!/bin/bash
# Download CC0 action loop for menu/game BGM (NOT Sega Streets of Rage)
set -e
DIR=godot/assets/audio
mkdir -p "$DIR"
OUT="$DIR/bgm_action.ogg"
if [ -f "$OUT" ] && [ -s "$OUT" ]; then
  echo "bgm exists"
  ls -la "$OUT"
  exit 0
fi
# Psycho Punch — CC0 on OpenGameArt (KiluaBoy)
URL="https://opengameart.org/sites/default/files/Psycho%20Punch.ogg"
if command -v curl >/dev/null 2>&1; then
  curl -fsSL -o "$OUT" "$URL" || rm -f "$OUT"
elif command -v wget >/dev/null 2>&1; then
  wget -q -O "$OUT" "$URL" || rm -f "$OUT"
fi
if [ -f "$OUT" ]; then
  ls -la "$OUT"
else
  echo "BGM download failed — game will run silent"
fi
