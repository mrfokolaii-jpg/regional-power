#!/usr/bin/env python3
"""Photoreal / Golden Hour visual enhancements for 2D stage maps."""
import os

MAIN = "godot/scripts/main.gd"
if not os.path.isfile(MAIN):
    print("main.gd missing")
    raise SystemExit(0)

with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()

# --- Add lighting vars ---
if "var golden_hour" not in src:
    src = src.replace(
        "var bg_far_w: float = 1200.0",
        "var bg_far_w: float = 1200.0\nvar golden_hour: bool = true\nvar ambient_tint := Color(1.08, 0.92, 0.72, 1.0)\nvar shadow_col := Color(0.05, 0.04, 0.08, 0.45)",
    )
    # if vars not present yet (patch order), insert near bg_street
    if "var golden_hour" not in src:
        src = src.replace(
            "var char_tex: Array = []",
            "var char_tex: Array = []\nvar bg_street: Texture2D = null\nvar bg_far: Texture2D = null\nvar bg_sky: Texture2D = null\nvar bg_street_w: float = 2000.0\nvar bg_far_w: float = 1200.0\nvar golden_hour: bool = true\nvar ambient_tint := Color(1.08, 0.92, 0.72, 1.0)\nvar shadow_col := Color(0.05, 0.04, 0.08, 0.45)",
        )
    print("+ golden hour vars")

# --- Enhance fighter drawing with ground shadow ---
old_shadow = "draw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.25))"
new_shadow = """# Soft elliptical ground shadow (photoreal contact shadow)
\t\tvar sh_w := tw * 0.38
\t\tvar sh_h := 10.0 * s
\t\tdraw_set_transform(Vector2(x, y + 6), 0, Vector2(1.0, 0.35))
\t\tdraw_circle(Vector2.ZERO, sh_w, shadow_col)
\t\tdraw_set_transform(Vector2.ZERO, 0, Vector2.ONE)"""

if old_shadow in src:
    src = src.replace(old_shadow, new_shadow)
    print("+ soft character shadows")
elif "draw_circle(Vector2(x, y + 6), 22 * s, Color(0, 0, 0, 0.22))" in src:
    src = src.replace(
        "draw_circle(Vector2(x, y + 6), 22 * s, Color(0, 0, 0, 0.22))",
        "draw_set_transform(Vector2(x, y + 8), 0, Vector2(1.0, 0.32))\n\tdraw_circle(Vector2.ZERO, 26 * s, shadow_col)\n\tdraw_set_transform(Vector2.ZERO, 0, Vector2.ONE)",
    )
    print("+ fallback fighter shadow")

# --- Add golden hour overlay at end of _draw_play HUD section ---
overlay_marker = 'draw_string(ThemeDB.fallback_font, Vector2(100, 52), story'
if "golden_hour_overlay" not in src and overlay_marker in src:
    # Insert atmospheric overlay before HUD (we add after controls draw end of play)
    # Better: inject right after mode PLAY draw starts ambient
    pass

# Inject golden hour color grade as final overlay in _draw_play
if "# GOLDEN_HOUR_OVERLAY" not in src:
    # Find end of _draw_play - before _draw_result
    if "func _draw_result()" in src:
        insert = '''
\t# GOLDEN_HOUR_OVERLAY — warm photoreal grade + subtle vignette
\tif golden_hour and mode == Mode.PLAY:
\t\tvar vs2 := get_viewport_rect().size
\t\t# warm wash (golden hour)
\t\tdraw_rect(Rect2(Vector2.ZERO, vs2), Color(1.0, 0.72, 0.35, 0.08))
\t\t# top cool sky bias
\t\tdraw_rect(Rect2(0, 0, vs2.x, vs2.y * 0.22), Color(0.35, 0.55, 0.85, 0.06))
\t\t# bottom warm ground bounce
\t\tdraw_rect(Rect2(0, vs2.y * 0.72, vs2.x, vs2.y * 0.28), Color(0.9, 0.55, 0.25, 0.07))
\t\t# soft vignette
\t\tdraw_rect(Rect2(0, 0, vs2.x * 0.08, vs2.y), Color(0.02, 0.02, 0.05, 0.18))
\t\tdraw_rect(Rect2(vs2.x * 0.92, 0, vs2.x * 0.08, vs2.y), Color(0.02, 0.02, 0.05, 0.18))
\n'''
        src = src.replace("func _draw_result()", insert + "func _draw_result()")
        print("+ golden hour overlay")

# Tint street textures slightly warm when drawing - patch texture draw if present
if "draw_texture_rect(bg_street" in src and "modulate" not in src.split("draw_texture_rect(bg_street")[1][:80]:
    # Godot CanvasItem draw_texture_rect doesn't take modulate in older API easily;
    # overlay handles grade instead
    print("= street draw present (grade via overlay)")

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("patch_photoreal.py done")
