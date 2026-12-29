#!/usr/bin/env python3
"""Patch main.gd to load and draw real stage background maps."""
import os, re

MAIN = "godot/scripts/main.gd"
if not os.path.isfile(MAIN):
    print("main.gd not found")
    raise SystemExit(0)

with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()

# 1) Add bg texture vars if missing
if "var bg_street" not in src:
    src = src.replace(
        "var char_tex: Array = []",
        "var char_tex: Array = []\nvar bg_street: Texture2D = null\nvar bg_far: Texture2D = null\nvar bg_sky: Texture2D = null\nvar bg_street_w: float = 2000.0\nvar bg_far_w: float = 1200.0",
    )
    print("+ bg vars")

# 2) Load backgrounds in _start_stage
load_block = '''
\tvar street_p: String = str(s.get("street_path", ""))
\tvar far_p: String = str(s.get("far_path", ""))
\tvar sky_p: String = str(s.get("sky_path", "res://assets/stages/sky.png"))
\tbg_street = null
\tbg_far = null
\tbg_sky = null
\tbg_street_w = 2000.0
\tbg_far_w = 1200.0
\tif street_p != "" and ResourceLoader.exists(street_p):
\t\tbg_street = load(street_p) as Texture2D
\t\tif bg_street:
\t\t\tbg_street_w = float(bg_street.get_width())
\telif street_p != "" and FileAccess.file_exists(street_p):
\t\tvar img := Image.load_from_file(street_p)
\t\tif img:
\t\t\tbg_street = ImageTexture.create_from_image(img)
\t\t\tbg_street_w = float(img.get_width())
\tif far_p != "" and ResourceLoader.exists(far_p):
\t\tbg_far = load(far_p) as Texture2D
\t\tif bg_far:
\t\t\tbg_far_w = float(bg_far.get_width())
\telif far_p != "" and FileAccess.file_exists(far_p):
\t\tvar img2 := Image.load_from_file(far_p)
\t\tif img2:
\t\t\tbg_far = ImageTexture.create_from_image(img2)
\t\t\tbg_far_w = float(img2.get_width())
\tif sky_p != "" and ResourceLoader.exists(sky_p):
\t\tbg_sky = load(sky_p) as Texture2D
\telif sky_p != "" and FileAccess.file_exists(sky_p):
\t\tvar img3 := Image.load_from_file(sky_p)
\t\tif img3:
\t\t\tbg_sky = ImageTexture.create_from_image(img3)
'''

if "bg_street = null" not in src:
    # insert after city = str(...)
    marker = 'city = str(s.get("fa", "شهر"))'
    if marker in src:
        src = src.replace(marker, marker + load_block)
        print("+ load bg in _start_stage")
    else:
        print("! could not find start_stage marker")

# 3) Replace procedural background drawing with real maps
old_bg = '''\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.06, 0.1, 0.16))
\tvar sx := (randf() - 0.5) * 14.0 * shake if shake > 0.0 else 0.0
\tdraw_set_transform(Vector2(-cam_x + sx, -60), 0, Vector2.ONE)
\tdraw_rect(Rect2(cam_x - 80, 540, vs.x + 160, 200), Color(0.12, 0.14, 0.17))
\tfor i in range(28):
\t\tdraw_rect(Rect2(i * 95.0, 552, 55, 8), Color(0.2, 0.21, 0.24))
\tfor i in range(18):
\t\tvar bx := i * 150.0
\t\tvar bh := 160 + (i * 41) % 140
\t\tdraw_rect(Rect2(bx, 540 - bh, 110, bh), Color(0.07 + (i % 4) * 0.02, 0.09, 0.14))
\t\tfor wy in range(5):
\t\t\tfor wx in range(2):
\t\t\t\tdraw_rect(Rect2(bx + 18 + wx * 40, 540 - bh + 18 + wy * 28, 18, 14), Color(1, 0.82, 0.35, 0.35))'''

new_bg = '''\tvar sx := (randf() - 0.5) * 14.0 * shake if shake > 0.0 else 0.0
\t# --- Real stage maps ---
\tvar ground_y := 540.0
\tif bg_sky != null:
\t\tvar sky_h := float(bg_sky.get_height())
\t\tvar sky_scale := vs.y / maxf(1.0, sky_h)
\t\tvar sky_w := float(bg_sky.get_width()) * sky_scale
\t\tvar sky_off := fmod(-cam_x * 0.08 + sx, sky_w)
\t\tif sky_off > 0: sky_off -= sky_w
\t\tvar sx_pos := sky_off
\t\twhile sx_pos < vs.x + sky_w:
\t\t\tdraw_texture_rect(bg_sky, Rect2(sx_pos, 0, sky_w, vs.y), false)
\t\t\tsx_pos += sky_w
\telse:
\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.15, 0.35, 0.55))
\tif bg_far != null:
\t\tvar far_h := float(bg_far.get_height())
\t\tvar far_scale := (vs.y * 0.55) / maxf(1.0, far_h)
\t\tvar far_draw_w := bg_far_w * far_scale
\t\tvar far_draw_h := far_h * far_scale
\t\tvar far_y := ground_y - far_draw_h + 20.0
\t\tvar far_off := fmod(-cam_x * 0.3 + sx, far_draw_w)
\t\tif far_off > 0: far_off -= far_draw_w
\t\tvar fx_pos := far_off
\t\twhile fx_pos < vs.x + far_draw_w:
\t\t\tdraw_texture_rect(bg_far, Rect2(fx_pos, far_y, far_draw_w, far_draw_h), false)
\t\t\tfx_pos += far_draw_w
\tif bg_street != null:
\t\tvar st_h := float(bg_street.get_height())
\t\tvar st_scale := (vs.y - 80.0) / maxf(1.0, st_h)
\t\tvar st_draw_w := bg_street_w * st_scale
\t\tvar st_draw_h := st_h * st_scale
\t\tvar st_y := vs.y - st_draw_h
\t\t# Single wide scrollable street (no tile if very wide)
\t\tvar street_x := -cam_x + sx
\t\tdraw_texture_rect(bg_street, Rect2(street_x, st_y, st_draw_w, st_draw_h), false)
\t\t# Extend with solid ground if street shorter than world
\t\tif street_x + st_draw_w < vs.x:
\t\t\tdraw_rect(Rect2(street_x + st_draw_w, ground_y, vs.x - (street_x + st_draw_w) + 100, vs.y - ground_y), Color(0.12, 0.14, 0.17))
\telse:
\t\t# Fallback procedural if no map loaded
\t\tdraw_rect(Rect2(Vector2.ZERO, vs), Color(0.06, 0.1, 0.16))
\t\tdraw_set_transform(Vector2(-cam_x + sx, -60), 0, Vector2.ONE)
\t\tdraw_rect(Rect2(cam_x - 80, 540, vs.x + 160, 200), Color(0.12, 0.14, 0.17))
\t\tfor i in range(18):
\t\t\tvar bx := i * 150.0
\t\t\tvar bh := 160 + (i * 41) % 140
\t\t\tdraw_rect(Rect2(bx, 540 - bh, 110, bh), Color(0.07 + (i % 4) * 0.02, 0.09, 0.14))
\t\tdraw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
\t# World-space transform for fighters (after bg drawn in screen space)
\tdraw_set_transform(Vector2(-cam_x + sx, 0), 0, Vector2.ONE)'''

if old_bg in src:
    src = src.replace(old_bg, new_bg)
    print("+ replaced procedural bg with real maps")
else:
    # Try a shorter unique marker
    if "for i in range(18):" in src and "bh := 160" in src:
        # more aggressive replace from draw_rect background to before phase==0
        pattern = r"draw_rect\(Rect2\(Vector2\.ZERO, vs\), Color\(0\.06, 0\.1, 0\.16\)\).*?draw_rect\(Rect2\(bx \+ 18 \+ wx \* 40, 540 - bh \+ 18 \+ wy \* 28, 18, 14\), Color\(1, 0\.82, 0\.35, 0\.35\)\)"
        src2, n = re.subn(pattern, new_bg.strip(), src, count=1, flags=re.DOTALL)
        if n:
            src = src2
            print("+ replaced bg via regex")
        else:
            print("! bg block not matched exactly")
    else:
        print("! old bg pattern not found")

# Fix: after fighters we already had draw_set_transform ZERO — keep that
# Ensure we don't double-set transform incorrectly
if "draw_set_transform(Vector2(-cam_x + sx, 0), 0, Vector2.ONE)" in src and "draw_set_transform(Vector2(-cam_x + sx, -60)" in src:
    # remove the old one if still present
    src = src.replace("draw_set_transform(Vector2(-cam_x + sx, -60), 0, Vector2.ONE)\n", "")

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("patch_stage_bg.py done")
