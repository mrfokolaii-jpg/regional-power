#!/usr/bin/env python3
# Apply photoreal VFX into main.gd (matches stages/PHOTOREAL.md 12-point pack)
import os
MAIN = "godot/scripts/main.gd"
with open(MAIN, "r", encoding="utf-8") as f:
    src = f.read()

# Always refresh photoreal block if present under old marker
OLD_MARKER = "\t# World space for fighters\n\tdraw_set_transform(Vector2(-cam_x + sx, 0), 0, Vector2.ONE)"
OLD_VFX_START = "\t# Golden Hour warm light over map"

PHOTOREAL_BLOCK = '''\t# === PHOTOREAL pack (Golden Hour / AO / god rays / grade) ===\n\t# 5+12 HDRI / color grade: warm highlights + slight teal in shadows\n\tdraw_rect(Rect2(0, 0, vs.x, vs.y), Color(1.0, 0.72, 0.38, 0.10))\n\tdraw_rect(Rect2(0, vs.y * 0.55, vs.x, vs.y * 0.45), Color(0.15, 0.28, 0.32, 0.06))\n\t# Soft sky gradient (sun low left)\n\tfor gi in range(8):\n\t\tvar ga := 0.045 * (1.0 - float(gi) / 8.0)\n\t\tdraw_rect(Rect2(0, gi * 16.0, vs.x, 18), Color(1.0, 0.88, 0.55, ga))\n\t# 10 Volumetric god rays from left\n\tfor ri in range(5):\n\t\tvar rx := 40.0 + ri * 70.0\n\t\tvar ra := 0.035 - ri * 0.004\n\t\tdraw_colored_polygon(\n\t\t\tPackedVector2Array([Vector2(rx, 0), Vector2(rx + 35, 0), Vector2(rx + 120 + ri * 20, vs.y), Vector2(rx - 20, vs.y)]),\n\t\t\tColor(1.0, 0.9, 0.6, ra)\n\t\t)\n\t# 4 Ambient occlusion near ground / edges\n\tdraw_rect(Rect2(0, vs.y - 140, vs.x, 140), Color(0.05, 0.04, 0.03, 0.22))\n\tdraw_rect(Rect2(0, 0, 40, vs.y), Color(0, 0, 0, 0.12))\n\tdraw_rect(Rect2(vs.x - 40, 0, 40, vs.y), Color(0, 0, 0, 0.12))\n\t# Vignette\n\tdraw_rect(Rect2(0, 0, vs.x, 60), Color(0, 0, 0, 0.2))\n\t# 9 Dust particles (screen space, drift with time)\n\tvar tsec := Time.get_ticks_msec() * 0.001\n\tfor di in range(18):\n\t\tvar dx := fmod(di * 97.0 + tsec * (12.0 + di % 5), vs.x)\n\t\tvar dy := fmod(di * 53.0 + tsec * 8.0, vs.y * 0.7)\n\t\tdraw_circle(Vector2(dx, dy), 1.2 + (di % 3) * 0.4, Color(1, 0.95, 0.8, 0.18))\n\t# World space for trees + fighters\n\tdraw_set_transform(Vector2(-cam_x + sx, 0), 0, Vector2.ONE)\n\t# Street trees with backlit canopy\n\tfor ti in range(12):\n\t\tvar tx := 80.0 + ti * 220.0\n\t\t_draw_tree(tx, 520.0)\n'''

if OLD_VFX_START in src and "PHOTOREAL pack" not in src:
    # replace previous simple golden hour block through tree loop
    import re
    src2, n = re.subn(
        r"\t# Golden Hour warm light over map[\s\S]*?(?=\t# World space for fighters|\tfor e in enemies|\t# fighters|\tvar py)",
        PHOTOREAL_BLOCK,
        src,
        count=1,
    )
    if n:
        src = src2
        print("+ replaced old golden hour block")
    else:
        print("! could not replace old block, try marker")

if "PHOTOREAL pack" not in src:
    if OLD_MARKER in src:
        src = src.replace(OLD_MARKER, PHOTOREAL_BLOCK, 1)
        print("+ inserted PHOTOREAL block")
    else:
        print("marker missing — skip screen overlay")
else:
    print("PHOTOREAL already present")

# Better hit FX
old_fx = """\tfor f in fx:\n\t\tvar a: float = clampf(f.t / 0.45, 0.0, 1.0)\n\t\tdraw_circle(Vector2(f.x, f.y), 12 + (0.45 - f.t) * 36, Color(1, 0.55 if f.kind != 2 else 0.27, 0.16, a))"""
new_fx = """\tfor f in fx:\n\t\tvar a: float = clampf(f.t / 0.45, 0.0, 1.0)\n\t\tvar rad := 14.0 + (0.45 - f.t) * 42.0\n\t\tif f.kind == 2:\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad * 1.3, Color(1, 0.45, 0.12, a * 0.55))\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad * 0.55, Color(1, 0.9, 0.4, a))\n\t\telse:\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad, Color(1, 0.55, 0.2, a * 0.7))\n\t\t\tdraw_circle(Vector2(f.x, f.y), rad * 0.35, Color(1, 0.95, 0.7, a))"""
if old_fx in src:
    src = src.replace(old_fx, new_fx, 1)

# Soft shadow under fighters
src = src.replace(
    "draw_circle(Vector2(x, y + 4), tw * 0.28, Color(0, 0, 0, 0.28))",
    "# Soft elliptical ground shadow (AO contact)\n\t\tdraw_circle(Vector2(x + 8, y + 8), tw * 0.36, Color(0, 0, 0, 0.14))\n\t\tdraw_circle(Vector2(x + 3, y + 5), tw * 0.28, Color(0, 0, 0, 0.22))\n\t\tdraw_circle(Vector2(x, y + 4), tw * 0.22, Color(0, 0, 0, 0.30))",
)

tree_fn = '''
func _draw_tree(x: float, ground_y: float) -> void:
\t# trunk
\tdraw_rect(Rect2(x - 7, ground_y - 90, 14, 90), Color(0.28, 0.18, 0.1, 0.85))
\t# canopy — backlit leaves (warm rim)
\tdraw_circle(Vector2(x, ground_y - 110), 40, Color(0.10, 0.28, 0.12, 0.72))
\tdraw_circle(Vector2(x - 18, ground_y - 95), 28, Color(0.12, 0.34, 0.14, 0.68))
\tdraw_circle(Vector2(x + 18, ground_y - 95), 28, Color(0.12, 0.34, 0.14, 0.68))
\tdraw_circle(Vector2(x - 8, ground_y - 128), 20, Color(0.35, 0.55, 0.18, 0.45))
\tdraw_circle(Vector2(x + 10, ground_y - 122), 18, Color(0.55, 0.7, 0.25, 0.35))
\t# soft shadow under tree (sun from left -> shadow right)
\tdraw_circle(Vector2(x + 14, ground_y + 4), 32, Color(0, 0, 0, 0.16))
\tdraw_circle(Vector2(x + 6, ground_y + 2), 22, Color(0, 0, 0, 0.2))
'''

if "func _draw_tree" not in src:
    src = src.replace("func _draw_result() -> void:", tree_fn + "\nfunc _draw_result() -> void:", 1)
elif "backlit" not in src and "warm rim" not in src:
    # upgrade tree function
    import re
    src2, n = re.subn(
        r"func _draw_tree\(x: float, ground_y: float\) -> void:[\s\S]*?(?=\nfunc )",
        tree_fn + "\n",
        src,
        count=1,
    )
    if n:
        src = src2
        print("+ upgraded _draw_tree")

with open(MAIN, "w", encoding="utf-8") as f:
    f.write(src)
print("vfx applied (photoreal pack)")
