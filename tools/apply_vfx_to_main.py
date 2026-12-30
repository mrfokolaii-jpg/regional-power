#!/usr/bin/env python3
# Apply VFX into main.gd once
import os
MAIN = "godot/scripts/main.gd"
with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()
if "_draw_tree" in src:
    print("already")
    raise SystemExit(0)

old = """\t# World space for fighters\n\tdraw_set_transform(Vector2(-cam_x + sx, 0), 0, Vector2.ONE)"""
new = """\t# Golden Hour warm light over map\n\tdraw_rect(Rect2(0, 0, vs.x, vs.y), Color(1.0, 0.75, 0.4, 0.11))\n\t# Soft sky gradient light from top\n\tfor gi in range(6):\n\t\tvar ga := 0.04 * (1.0 - float(gi) / 6.0)\n\t\tdraw_rect(Rect2(0, gi * 18.0, vs.x, 20), Color(1.0, 0.85, 0.55, ga))\n\t# Edge vignette\n\tdraw_rect(Rect2(0, 0, vs.x, 70), Color(0, 0, 0, 0.22))\n\tdraw_rect(Rect2(0, vs.y - 160, vs.x, 160), Color(0, 0, 0, 0.18))\n\t# World space for trees + fighters\n\tdraw_set_transform(Vector2(-cam_x + sx, 0), 0, Vector2.ONE)\n\t# Street trees (parallax decoration)\n\tfor ti in range(12):\n\t\tvar tx := 80.0 + ti * 220.0\n\t\t_draw_tree(tx, 520.0)"""
if old not in src:
    print("marker missing")
    raise SystemExit(1)
src = src.replace(old, new, 1)

# Better hit FX
old_fx = """\tfor f in fx:\n\t\tvar a: float = clampf(f.t / 0.45, 0.0, 1.0)\n\t\tdraw_circle(Vector2(f.x, f.y), 12 + (0.45 - f.t) * 36, Color(1, 0.55 if f.kind != 2 else 0.27, 0.16, a))"""
new_fx = """\tfor f in fx:\n\t\tvar a: float = clampf(f.t / 0.45, 0.0, 1.0)\n\t\tvar rad := 14.0 + (0.45 - f.t) * 42.0\n\t\tif f.kind == 2:\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad * 1.3, Color(1, 0.45, 0.12, a * 0.55))\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad * 0.55, Color(1, 0.9, 0.4, a))\n\t\telse:\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad, Color(1, 0.55, 0.2, a * 0.7))\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad * 0.35, Color(1, 0.95, 0.7, a))"""
if old_fx in src:
    src = src.replace(old_fx, new_fx, 1)

# Soft shadow under sprite path — enhance circle shadow
src = src.replace(
    "draw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.28))",
    "# Soft elliptical ground shadow\n\t\tdraw_circle(Vector2(x + 6, y + 6), tw * 0.34, Color(0, 0, 0, 0.18))\n\t\tdraw_circle(Vector2(x, y + 4), tw * 0.26, Color(0, 0, 0, 0.32))",
)

tree_fn = '''
func _draw_tree(x: float, ground_y: float) -> void:
\t# trunk
\tdraw_rect(Rect2(x - 7, ground_y - 90, 14, 90), Color(0.28, 0.18, 0.1, 0.85))
\t# canopy layers
\tdraw_circle(Vector2(x, ground_y - 110), 38, Color(0.12, 0.32, 0.14, 0.75))
\tdraw_circle(Vector2(x - 18, ground_y - 95), 26, Color(0.15, 0.38, 0.16, 0.7))
\tdraw_circle(Vector2(x + 18, ground_y - 95), 26, Color(0.15, 0.38, 0.16, 0.7))
\tdraw_circle(Vector2(x, ground_y - 125), 22, Color(0.2, 0.45, 0.18, 0.55))
\t# soft shadow under tree
\tdraw_circle(Vector2(x + 8, ground_y + 4), 28, Color(0, 0, 0, 0.2))
'''

if "func _draw_tree" not in src:
    # insert before _draw_result
    src = src.replace("func _draw_result() -> void:", tree_fn + "\nfunc _draw_result() -> void:", 1)

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("vfx applied")
