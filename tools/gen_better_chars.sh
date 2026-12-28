#!/bin/bash
# Better ImageMagick character cards (used when PNG not uploaded yet)
set -e
mkdir -p godot/assets/characters
gen() {
  local out="$1" bg="$2" body="$3" accent="$4" label="$5"
  convert -size 320x480 "xc:${bg}" \
    -fill "${body}" -draw "roundrectangle 90,140 230,320 18,18" \
    -fill "#e8c4a0" -draw "circle 160,110 160,55" \
    -fill "#1a1a1a" -draw "ellipse 160,70 55,28 200,340" \
    -fill "${accent}" -draw "rectangle 100,180 140,210" -draw "rectangle 180,180 220,210" \
    -fill "#222" -draw "rectangle 105,320 145,420" -draw "rectangle 175,320 215,420" \
    -fill "#111" -draw "rectangle 100,410 150,440" -draw "rectangle 170,410 220,440" \
    -fill "${accent}" -draw "circle 250,200 265,200" \
    -gravity south -fill white -pointsize 32 -annotate +0+16 "${label}" \
    "$out"
}
[ -s godot/assets/characters/iran.png ] || gen godot/assets/characters/iran.png '#0d2818' '#2d6b45' '#c9a227' 'ایران'
[ -s godot/assets/characters/russia.png ] || gen godot/assets/characters/russia.png '#0c1528' '#2a3d6b' '#d4a017' 'روسیه'
[ -s godot/assets/characters/china.png ] || gen godot/assets/characters/china.png '#2a0c0c' '#8b2020' '#ffd700' 'چین'
[ -s godot/assets/characters/korea.png ] || gen godot/assets/characters/korea.png '#1a1a22' '#e8e8f0' '#cc2030' 'کره'
echo "chars ready"
ls -la godot/assets/characters/
