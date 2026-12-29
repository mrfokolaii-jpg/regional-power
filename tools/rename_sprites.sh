#!/bin/bash
# Map phone-camera filenames -> walk/punch/kick/special.jpg
set -e
ROOT="godot/assets/sprites"

rename_one() {
  local dir="$1" src="$2" dst="$3"
  if [ -f "$ROOT/$dir/$src" ]; then
    mv -f "$ROOT/$dir/$src" "$ROOT/$dir/$dst"
    echo "OK $dir/$dst"
  elif [ -f "$ROOT/$dir/$dst" ]; then
    echo "skip $dir/$dst (exists)"
  else
    echo "MISSING $dir/$src"
  fi
}

# Iran
rename_one iran IMG_20261229_115931_627.jpg walk.jpg
rename_one iran IMG_20261229_115934_727.jpg punch.jpg
rename_one iran IMG_20261229_115938_521.jpg kick.jpg
rename_one iran IMG_20261229_115928_169.jpg special.jpg

# Russia (also compress if huge)
rename_one russia IMG_20261229_120107_421.jpg walk.jpg
rename_one russia IMG_20261229_120123_195.jpg punch.jpg
rename_one russia IMG_20261229_120137_214.jpg kick.jpg
rename_one russia IMG_20261229_120151_044.jpg special.jpg

# China
rename_one china IMG_20261229_120405_245.jpg walk.jpg
rename_one china IMG_20261229_120408_798.jpg punch.jpg
rename_one china IMG_20261229_120411_363.jpg kick.jpg
rename_one china IMG_20261229_120414_788.jpg special.jpg

# Korea
rename_one korea IMG_20261229_120419_029.jpg walk.jpg
rename_one korea IMG_20261229_120421_402.jpg punch.jpg
rename_one korea IMG_20261229_120424_918.jpg kick.jpg
rename_one korea IMG_20261229_120428_586.jpg special.jpg

# Compress oversized russia sheets for mobile APK size
if command -v convert >/dev/null 2>&1; then
  for a in walk punch kick special; do
    f="$ROOT/russia/$a.jpg"
    if [ -f "$f" ]; then
      sz=$(stat -c%s "$f" 2>/dev/null || stat -f%z "$f")
      if [ "$sz" -gt 200000 ]; then
        convert "$f" -resize 1280x -quality 80 "$f"
        echo "compressed russia/$a.jpg"
      fi
    fi
  done
fi

echo "=== sprites after rename ==="
ls -la "$ROOT"/*/*.jpg 2>/dev/null || true
